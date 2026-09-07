[CmdletBinding()]
param(
    [switch]$RequireClean,
    [switch]$AllowReproductionBackup,
    [switch]$IrI1OfflineVerification
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$expectedRoot = "C:\Projects\Market Rotation Intelligence Engine"
$expectedLockHash = "7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E"
$projectRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$venvRoot = Join-Path $projectRoot ".venv"
$venvPython = Join-Path $projectRoot ".venv\Scripts\python.exe"
$venvSitePackages = Join-Path $projectRoot ".venv\Lib\site-packages"
$sourceRoot = Join-Path $projectRoot "src"
$reproductionBackup = Join-Path $projectRoot ".venv.phase1d-previous"
$guardHandles = @()
$doctorBoundaryArgs = @("doctor", "--json")
if ($IrI1OfflineVerification) {
    $doctorBoundaryArgs += "--offline-no-protected-data"
}

function New-PythonInvocationEnvelopeBase64 {
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$ProgramBase64,

        [Parameter(Mandatory = $true)]
        [AllowEmptyString()]
        [string]$StandardInput,

        [Parameter(Mandatory = $true)]
        [AllowEmptyCollection()]
        [string[]]$InvocationArguments
    )

    $envelopeJson = ConvertTo-Json -Compress -Depth 3 -InputObject ([ordered]@{
        schema = "mrie.security_python_invocation.v1"
        program_base64 = $ProgramBase64
        stdin_text = $StandardInput
        argv = @($InvocationArguments)
    })
    return [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($envelopeJson))
}

if ($projectRoot -cne $expectedRoot) {
    throw "MRIE root mismatch. Expected '$expectedRoot'; resolved '$projectRoot'."
}
Push-Location -LiteralPath $projectRoot
try {
    $pathGuardSource = @'
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using Microsoft.Win32.SafeHandles;

public sealed class MrieGuardedPath
{
    public string Path { get; private set; }
    public bool IsDirectory { get; private set; }

    public MrieGuardedPath(string path, bool isDirectory)
    {
        Path = path;
        IsDirectory = isDirectory;
    }
}

public sealed class MrieGuardTreeResult
{
    public List<SafeFileHandle> Handles { get; private set; }
    public List<MrieGuardedPath> Entries { get; private set; }

    public MrieGuardTreeResult()
    {
        Handles = new List<SafeFileHandle>();
        Entries = new List<MrieGuardedPath>();
    }
}

public static class MriePathGuard
{
    private const uint GenericRead = 0x80000000;
    private const uint ShareRead = 0x00000001;
    private const uint OpenExisting = 3;
    private const uint AttributeDirectory = 0x00000010;
    private const uint AttributeReparsePoint = 0x00000400;
    private const uint BackupSemantics = 0x02000000;
    private const uint OpenReparsePoint = 0x00200000;

    [StructLayout(LayoutKind.Sequential)]
    private struct ByHandleFileInformation
    {
        public uint FileAttributes;
        public System.Runtime.InteropServices.ComTypes.FILETIME CreationTime;
        public System.Runtime.InteropServices.ComTypes.FILETIME LastAccessTime;
        public System.Runtime.InteropServices.ComTypes.FILETIME LastWriteTime;
        public uint VolumeSerialNumber;
        public uint FileSizeHigh;
        public uint FileSizeLow;
        public uint NumberOfLinks;
        public uint FileIndexHigh;
        public uint FileIndexLow;
    }

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern SafeFileHandle CreateFile(
        string fileName,
        uint desiredAccess,
        uint shareMode,
        IntPtr securityAttributes,
        uint creationDisposition,
        uint flagsAndAttributes,
        IntPtr templateFile);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool GetFileInformationByHandle(
        SafeFileHandle handle,
        out ByHandleFileInformation information);

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern uint GetFinalPathNameByHandle(
        SafeFileHandle handle,
        StringBuilder path,
        uint capacity,
        uint flags);

    private static string NormalizeHandlePath(string value)
    {
        if (value.StartsWith(@"\\?\UNC\", StringComparison.OrdinalIgnoreCase))
            value = @"\\" + value.Substring(8);
        else if (value.StartsWith(@"\\?\", StringComparison.OrdinalIgnoreCase))
            value = value.Substring(4);
        return Path.GetFullPath(value).TrimEnd(Path.DirectorySeparatorChar);
    }

    public static SafeFileHandle OpenAndValidate(string path, bool directory)
    {
        uint desiredAccess = GenericRead;
        uint shareMode = ShareRead;
        uint flags = OpenReparsePoint | (directory ? BackupSemantics : 0);
        SafeFileHandle handle = CreateFile(
            path,
            desiredAccess,
            shareMode,
            IntPtr.Zero,
            OpenExisting,
            flags,
            IntPtr.Zero);
        if (handle.IsInvalid)
            throw new Win32Exception(Marshal.GetLastWin32Error());
        try
        {
            ByHandleFileInformation information;
            if (!GetFileInformationByHandle(handle, out information))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            bool actualDirectory = (information.FileAttributes & AttributeDirectory) != 0;
            if ((information.FileAttributes & AttributeReparsePoint) != 0 || actualDirectory != directory)
                throw new InvalidOperationException("Guarded path is linked or has the wrong type.");
            if (!actualDirectory && information.NumberOfLinks != 1)
                throw new InvalidOperationException("Guarded file has more than one filesystem name.");

            StringBuilder buffer = new StringBuilder(32768);
            uint length = GetFinalPathNameByHandle(handle, buffer, (uint)buffer.Capacity, 0);
            if (length == 0 || length >= buffer.Capacity)
                throw new Win32Exception(Marshal.GetLastWin32Error());
            string expected = Path.GetFullPath(path).TrimEnd(Path.DirectorySeparatorChar);
            string opened = NormalizeHandlePath(buffer.ToString());
            if (!String.Equals(expected, opened, StringComparison.OrdinalIgnoreCase))
                throw new InvalidOperationException("Guarded path changed identity or location.");
            return handle;
        }
        catch
        {
            handle.Dispose();
            throw;
        }
    }

    public static List<SafeFileHandle> GuardTree(string root)
    {
        var handles = new List<SafeFileHandle>();
        var pending = new Stack<string>();
        pending.Push(root);
        try
        {
            while (pending.Count != 0)
            {
                string path = pending.Pop();
                FileAttributes attributes = File.GetAttributes(path);
                bool directory = (attributes & FileAttributes.Directory) != 0;
                SafeFileHandle handle = OpenAndValidate(path, directory);
                handles.Add(handle);
                if (directory)
                {
                    foreach (string entry in Directory.EnumerateFileSystemEntries(path))
                        pending.Push(entry);
                }
            }
            return handles;
        }
        catch
        {
            foreach (SafeFileHandle handle in handles)
                handle.Dispose();
            throw;
        }
    }

    public static MrieGuardTreeResult GuardTreeWithInventory(string root)
    {
        var result = new MrieGuardTreeResult();
        var pending = new Stack<string>();
        pending.Push(root);
        try
        {
            while (pending.Count != 0)
            {
                string path = pending.Pop();
                FileAttributes attributes = File.GetAttributes(path);
                bool directory = (attributes & FileAttributes.Directory) != 0;
                SafeFileHandle handle = OpenAndValidate(path, directory);
                result.Handles.Add(handle);
                result.Entries.Add(new MrieGuardedPath(Path.GetFullPath(path), directory));
                if (directory)
                {
                    foreach (string entry in Directory.EnumerateFileSystemEntries(path))
                        pending.Push(entry);
                }
            }
            return result;
        }
        catch
        {
            foreach (SafeFileHandle handle in result.Handles)
                handle.Dispose();
            throw;
        }
    }
}
'@
    if (-not ("MriePathGuard" -as [type])) {
        Add-Type -TypeDefinition $pathGuardSource -Language CSharp
    }

    # Keep exact, non-reparse, unique-file read locks on the authorized root,
    # source tree, and virtual environment for every Python invocation. The
    # read-only sharing mode permits imports while denying replacement/writes.
    $guardHandles += [MriePathGuard]::OpenAndValidate($projectRoot, $true)
    $venvGuard = [MriePathGuard]::GuardTreeWithInventory($venvRoot)
    $guardHandles += @($venvGuard.Handles)
    $sourceGuard = [MriePathGuard]::GuardTreeWithInventory($sourceRoot)
    $guardHandles += @($sourceGuard.Handles)
    if (-not (Test-Path -LiteralPath $venvPython -PathType Leaf)) {
        throw "MRIE virtual environment is unavailable."
    }
    if (-not (Test-Path -LiteralPath $venvSitePackages -PathType Container)) {
        throw "MRIE virtual-environment packages are unavailable."
    }
    $pthFiles = @([System.IO.Directory]::EnumerateFiles(
        (Join-Path $venvRoot "Scripts"),
        "*._pth",
        [System.IO.SearchOption]::TopDirectoryOnly
    ))
    if ($pthFiles.Count -ne 0) {
        throw "Python path-override files are prohibited in the MRIE virtual environment."
    }

    $status = @(& git status --porcelain=v1)
    if ($LASTEXITCODE -ne 0) { throw "Git status could not be read." }
    if ($RequireClean -and $status.Count -ne 0) {
        throw "Security verification requires a clean worktree."
    }

    $branch = (& git branch --show-current).Trim()
    if ($LASTEXITCODE -ne 0 -or $branch -cne "main") {
        throw "Security verification requires the main branch."
    }
    $remotes = @(& git remote)
    if ($LASTEXITCODE -ne 0 -or $remotes.Count -ne 0) {
        throw "Security verification requires no Git remote."
    }
    if (Test-Path -LiteralPath (Join-Path $projectRoot ".gitmodules")) {
        throw "Git submodules are prohibited."
    }

    $worktreeOutput = @(& git worktree list --porcelain)
    if ($LASTEXITCODE -ne 0) { throw "Git worktree topology could not be read." }
    $worktreeCount = @($worktreeOutput | Where-Object { $_ -like "worktree *" }).Count
    if ($worktreeCount -ne 1) { throw "Exactly one MRIE worktree is required." }

    if (Test-Path -LiteralPath $reproductionBackup) {
        $backupItem = Get-Item -LiteralPath $reproductionBackup -Force
        if (-not $AllowReproductionBackup -or -not $backupItem.PSIsContainer -or $backupItem.LinkType) {
            throw "Unexpected Phase 1D reproduction backup exists."
        }
    }

    $trackedFiles = @(& git ls-files)
    if ($LASTEXITCODE -ne 0 -or $trackedFiles.Count -eq 0) {
        throw "Tracked-file inventory is unavailable."
    }
    $forbiddenTracked = @(
        $trackedFiles | Where-Object {
            $normalized = $_.Replace("\", "/")
            ($normalized -match "(^|/)\.env($|\.)" -and $normalized -cne ".env.example") -or
            $normalized -match "(?i)\.(duckdb|wal|parquet|arrow|feather|pem|key|pfx|p12|bak|backup)$" -or
            (
                $normalized -match "^data/(cache|raw|silver|gold|quarantine)/" -and
                $normalized -notmatch "/\.gitkeep$"
            )
        }
    )
    if ($forbiddenTracked.Count -ne 0) {
        throw "Forbidden tracked artifact(s): $($forbiddenTracked -join ', ')."
    }

    $trackedRuntimeSources = @(
        $trackedFiles | Where-Object {
            $_.Replace("\", "/") -match "^src/mrie/.*\.py$"
        } | ForEach-Object { $_.Replace("\", "/") } | Sort-Object -CaseSensitive
    )
    if ($trackedRuntimeSources.Count -eq 0) {
        throw "Tracked runtime-source inventory is unavailable."
    }
    $sourceRootPrefix = $sourceRoot.TrimEnd("\") + "\"
    $guardedRuntimeSources = @(
        @(
            foreach ($entry in $sourceGuard.Entries) {
                if ([bool]$entry.IsDirectory) { continue }
                $entryPath = [string]$entry.Path
                if (-not $entryPath.StartsWith(
                    $sourceRootPrefix,
                    [StringComparison]::OrdinalIgnoreCase
                )) {
                    throw "Guarded runtime-source entry escaped the source root."
                }
                $relativePath = "src/" + $entryPath.Substring(
                    $sourceRootPrefix.Length
                ).Replace("\", "/")
                if ($relativePath -cmatch "^src/mrie/.*\.py$") {
                    $relativePath
                }
            }
        ) | Sort-Object -CaseSensitive
    )
    if ($guardedRuntimeSources.Count -eq 0) {
        throw "Guarded runtime-source inventory is unavailable."
    }
    if ($guardedRuntimeSources.Count -ne $trackedRuntimeSources.Count) {
        throw "Guarded MRIE runtime-source inventory does not match Git."
    }
    for ($index = 0; $index -lt $trackedRuntimeSources.Count; $index++) {
        if (-not [String]::Equals(
            $guardedRuntimeSources[$index],
            $trackedRuntimeSources[$index],
            [StringComparison]::Ordinal
        )) {
            throw "Guarded MRIE runtime-source inventory does not match Git."
        }
    }
    $runtimeSources = @($guardedRuntimeSources)
    $sitePackagesPrefix = $venvSitePackages.TrimEnd("\") + "\"
    $sitePackageEntries = @(
        foreach ($entry in $venvGuard.Entries) {
            $entryPath = [string]$entry.Path
            if ($entryPath.StartsWith(
                $sitePackagesPrefix,
                [StringComparison]::OrdinalIgnoreCase
            )) {
                [ordered]@{
                    path = $entryPath.Substring($sitePackagesPrefix.Length).Replace("\", "/")
                    directory = [bool]$entry.IsDirectory
                }
            }
        }
    )
    if ($sitePackageEntries.Count -eq 0) {
        throw "Virtual-environment import inventory is unavailable."
    }
    $importInventoryJson = ConvertTo-Json -Compress -Depth 3 -InputObject ([ordered]@{
        mrie = @($runtimeSources)
        tracked_mrie = @($trackedRuntimeSources)
        site_packages = @($sitePackageEntries)
        tracked_files = @($trackedFiles)
    })

    & git check-ignore --quiet --no-index -- .env
    if ($LASTEXITCODE -ne 0) { throw "The project-root .env is not ignored." }
    & git check-ignore --quiet --no-index -- data/warehouse/mrie.duckdb
    if ($LASTEXITCODE -ne 0) { throw "The governed DuckDB file is not ignored." }

    $exactMrieImportBootstrap = @'
from __future__ import annotations

import importlib.abc
import importlib.machinery
import importlib.util
import json
import sys
from pathlib import Path, PurePosixPath


class _SourceOnlyLoader(importlib.machinery.SourceFileLoader):
    def get_code(self, fullname: str) -> object:
        if fullname != self.name:
            raise ImportError("Fixed source binding does not match the requested module.")
        source = self.get_data(self.path)
        return self.source_to_code(source, self.path)


class _ExactMrieFinder(importlib.abc.MetaPathFinder):
    def __init__(
        self,
        root: Path,
        guarded_paths: object,
        tracked_paths: object,
    ) -> None:
        if not isinstance(guarded_paths, list) or not all(
            isinstance(path, str) for path in guarded_paths
        ):
            raise SystemExit("MRIE runtime-source inventory is invalid.")
        if not isinstance(tracked_paths, list) or not all(
            isinstance(path, str) for path in tracked_paths
        ):
            raise SystemExit("MRIE runtime-source inventory is invalid.")

        guarded_inventory = [path.replace("\\", "/") for path in guarded_paths]
        tracked_inventory = [path.replace("\\", "/") for path in tracked_paths]
        if (
            len(set(guarded_inventory)) != len(guarded_inventory)
            or len(set(tracked_inventory)) != len(tracked_inventory)
        ):
            raise SystemExit("MRIE runtime-source inventory is invalid.")
        if sorted(guarded_inventory) != sorted(tracked_inventory):
            raise SystemExit("Guarded MRIE runtime-source inventory does not match Git.")

        modules: dict[str, tuple[Path, bool]] = {}
        for normalized in guarded_inventory:
            if not normalized.startswith("src/mrie/") or not normalized.endswith(".py"):
                raise SystemExit("MRIE runtime-source inventory is invalid.")
            relative_path = PurePosixPath(normalized)
            if (
                relative_path.is_absolute()
                or ".." in relative_path.parts
                or relative_path.as_posix() != normalized
            ):
                raise SystemExit("MRIE runtime-source inventory is invalid.")
            module_parts = list(relative_path.parts[2:])
            if not module_parts or any(
                not part.isidentifier()
                for part in (*module_parts[:-1], module_parts[-1][:-3])
                if part != "__init__"
            ):
                raise SystemExit("MRIE runtime-source inventory is invalid.")

            is_package = module_parts[-1] == "__init__.py"
            if is_package:
                name_parts = module_parts[:-1]
            else:
                name_parts = [*module_parts[:-1], module_parts[-1][:-3]]
            fullname = ".".join(["mrie", *name_parts])
            source_path = root.joinpath(*relative_path.parts)
            if fullname in modules:
                raise SystemExit("MRIE runtime-source inventory is ambiguous.")
            modules[fullname] = (source_path, is_package)

        if modules.get("mrie") != (root / "src/mrie/__init__.py", True):
            raise SystemExit("MRIE package identity is absent from the runtime inventory.")
        self.modules = modules

    def find_spec(
        self,
        fullname: str,
        path: object = None,
        target: object = None,
    ) -> importlib.machinery.ModuleSpec | None:
        if fullname != "mrie" and not fullname.startswith("mrie."):
            return None
        binding = self.modules.get(fullname)
        if binding is None:
            raise ModuleNotFoundError("Unapproved MRIE module is outside the fixed inventory.")
        source_path, is_package = binding
        loader = _SourceOnlyLoader(fullname, str(source_path))
        return importlib.util.spec_from_file_location(
            fullname,
            source_path,
            loader=loader,
            submodule_search_locations=[str(source_path.parent)] if is_package else None,
        )


def _trusted_system_roots(project_root: Path, site_root: Path) -> set[str]:
    trusted_search_path: list[str] = []
    normalized_project_root = project_root.resolve(strict=False)
    normalized_site_root = site_root.resolve(strict=False)
    for raw_path in sys.path:
        if not raw_path:
            continue
        candidate = Path(raw_path).resolve(strict=False)
        if (
            candidate == normalized_project_root
            or normalized_project_root in candidate.parents
            or candidate == normalized_site_root
            or normalized_site_root in candidate.parents
            or any(
                part.casefold() in {"site-packages", "dist-packages"}
                for part in candidate.parts
            )
        ):
            continue
        trusted_search_path.append(str(candidate))

    trusted_roots: set[str] = set()
    candidate_roots = set(sys.stdlib_module_names) | set(sys.builtin_module_names)
    for root_name in candidate_roots:
        if not root_name.isidentifier():
            continue
        try:
            is_available = (
                importlib.machinery.BuiltinImporter.find_spec(root_name) is not None
                or importlib.machinery.FrozenImporter.find_spec(root_name) is not None
                or importlib.machinery.PathFinder.find_spec(
                    root_name, trusted_search_path
                )
                is not None
            )
        except (AttributeError, ImportError, OSError, ValueError):
            is_available = False
        if is_available:
            trusted_roots.add(root_name)
    return trusted_roots


class _ExactSitePackagesFinder(importlib.abc.MetaPathFinder):
    def __init__(self, project_root: Path, site_root: Path, entries: object) -> None:
        if not isinstance(entries, list):
            raise SystemExit("Virtual-environment import inventory is invalid.")

        candidates: dict[str, tuple[int, Path, bool, str]] = {}

        def add_candidate(
            fullname: str,
            priority: int,
            source_path: Path,
            is_package: bool,
            loader_kind: str,
        ) -> None:
            current = candidates.get(fullname)
            candidate = (priority, source_path, is_package, loader_kind)
            if current is None or priority < current[0]:
                candidates[fullname] = candidate
            elif priority == current[0] and candidate != current:
                raise SystemExit("Virtual-environment import inventory is ambiguous.")

        validated_entries: list[tuple[PurePosixPath, bool]] = []
        seen_paths: set[PurePosixPath] = set()
        for entry in entries:
            if not isinstance(entry, dict) or set(entry) != {"path", "directory"}:
                raise SystemExit("Virtual-environment import inventory is invalid.")
            raw_path = entry["path"]
            is_directory = entry["directory"]
            if not isinstance(raw_path, str) or not isinstance(is_directory, bool):
                raise SystemExit("Virtual-environment import inventory is invalid.")
            if "\\" in raw_path:
                raise SystemExit("Virtual-environment import inventory is invalid.")
            relative_path = PurePosixPath(raw_path)
            if (
                relative_path.is_absolute()
                or not relative_path.parts
                or ".." in relative_path.parts
                or relative_path in seen_paths
            ):
                raise SystemExit("Virtual-environment import inventory is invalid.")
            seen_paths.add(relative_path)
            validated_entries.append((relative_path, is_directory))

        extension_suffixes = tuple(importlib.machinery.EXTENSION_SUFFIXES)
        for relative_path, is_directory in validated_entries:
            if is_directory:
                continue
            parent_parts = relative_path.parts[:-1]
            if any(not part.isidentifier() or part == "__pycache__" for part in parent_parts):
                continue
            filename = relative_path.name
            loader_kind: str
            if filename.endswith(".py"):
                module_part = filename[:-3]
                loader_kind = "source"
                suffix_priority = 1
            else:
                matching_suffix = next(
                    (suffix for suffix in extension_suffixes if filename.endswith(suffix)),
                    None,
                )
                if matching_suffix is None:
                    continue
                module_part = filename[: -len(matching_suffix)]
                loader_kind = "extension"
                suffix_priority = 0
            if not module_part.isidentifier():
                continue

            is_package = module_part == "__init__"
            name_parts = parent_parts if is_package else (*parent_parts, module_part)
            if not name_parts:
                continue
            fullname = ".".join(name_parts)
            priority = suffix_priority if is_package else suffix_priority + 2
            add_candidate(
                fullname,
                priority,
                site_root.joinpath(*relative_path.parts),
                is_package,
                loader_kind,
            )

        for relative_path, is_directory in validated_entries:
            if not is_directory or any(
                not part.isidentifier() or part == "__pycache__"
                for part in relative_path.parts
            ):
                continue
            add_candidate(
                ".".join(relative_path.parts),
                4,
                site_root.joinpath(*relative_path.parts),
                True,
                "namespace",
            )

        self.allowed_system_roots = _trusted_system_roots(
            project_root, site_root
        ) | {"mrie"}
        excluded_roots = self.allowed_system_roots
        self.modules = {
            fullname: binding
            for fullname, binding in candidates.items()
            if fullname.partition(".")[0] not in excluded_roots
        }
        self.restricted_roots = {
            fullname.partition(".")[0] for fullname in self.modules
        }
        if not self.restricted_roots:
            raise SystemExit("Virtual-environment import inventory has no importable modules.")

    def find_spec(
        self,
        fullname: str,
        path: object = None,
        target: object = None,
    ) -> importlib.machinery.ModuleSpec | None:
        root_name = fullname.partition(".")[0]
        if root_name in self.allowed_system_roots:
            return None
        if root_name not in self.restricted_roots:
            raise ModuleNotFoundError(
                "Unapproved top-level dependency is outside the fixed inventory."
            )
        binding = self.modules.get(fullname)
        if binding is None:
            raise ModuleNotFoundError(
                "Unapproved project dependency module is outside the fixed inventory."
            )
        _, source_path, is_package, loader_kind = binding
        if loader_kind == "namespace":
            spec = importlib.machinery.ModuleSpec(fullname, loader=None, is_package=True)
            spec.submodule_search_locations = [str(source_path)]
            return spec
        if loader_kind == "extension":
            loader: importlib.abc.Loader = importlib.machinery.ExtensionFileLoader(
                fullname, str(source_path)
            )
        else:
            loader = _SourceOnlyLoader(fullname, str(source_path))
        return importlib.util.spec_from_file_location(
            fullname,
            source_path,
            loader=loader,
            submodule_search_locations=[str(source_path.parent)] if is_package else None,
        )


try:
    _import_inventory = json.loads(sys.stdin.read())
    _mrie_inventory = _import_inventory["mrie"]
    _tracked_mrie_inventory = _import_inventory["tracked_mrie"]
    _site_packages_inventory = _import_inventory["site_packages"]
except (AttributeError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
    raise SystemExit("Fixed import inventory could not be decoded.") from exc
_project_root = Path(sys.argv[1])
_exact_mrie_finder = _ExactMrieFinder(
    _project_root, _mrie_inventory, _tracked_mrie_inventory
)
_exact_site_packages_finder = _ExactSitePackagesFinder(
    _project_root,
    _project_root / ".venv/Lib/site-packages",
    _site_packages_inventory,
)
sys.meta_path.insert(0, _exact_site_packages_finder)
sys.meta_path.insert(0, _exact_mrie_finder)
'@
    $trackedContentScannerBody = @'
import hashlib
import re
from pathlib import Path

root = Path(sys.argv[1])
from mrie.errors import GovernedFileError
from mrie.paths import safe_read_bytes

expected_lock_hash = sys.argv[2]
try:
    tracked_paths = _import_inventory["tracked_files"]
except (KeyError, TypeError) as exc:
    raise SystemExit("Tracked-file inventory could not be decoded.") from exc
if (
    not isinstance(tracked_paths, list)
    or not tracked_paths
    or not all(isinstance(path, str) and path for path in tracked_paths)
    or len(set(tracked_paths)) != len(tracked_paths)
):
    raise SystemExit("Tracked-file inventory is invalid.")
signatures = (
    ("private key", "-----BEGIN " + r"(RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    ("AWS access key", r"\b" + r"AKIA[0-9A-Z]{16}\b"),
    ("GitHub token", r"\b" + r"gh[pousr]_[A-Za-z0-9]{30,}\b"),
    ("provider API key", r"\b" + r"sk-[A-Za-z0-9_-]{20,}\b"),
    ("Slack token", r"\b" + r"xox[baprs]-[A-Za-z0-9-]{20,}\b"),
)
failed = False
for raw_path in tracked_paths:
    try:
        payload = safe_read_bytes(raw_path, root)
        content = payload.decode("utf-8")
    except (GovernedFileError, UnicodeError) as exc:
        print(
            f"Tracked-file safe read failed for {raw_path} ({type(exc).__name__}).",
            file=sys.stderr,
        )
        failed = True
        continue
    if raw_path.replace("\\", "/") == "requirements.lock":
        lock_hash = hashlib.sha256(payload).hexdigest().upper()
        if lock_hash != expected_lock_hash:
            print("Dependency lock hash does not match the accepted contract.", file=sys.stderr)
            failed = True
    for name, pattern in signatures:
        if re.search(pattern, content):
            print(f"Potential {name} signature in tracked file '{raw_path}'.", file=sys.stderr)
            failed = True

raise SystemExit(1 if failed else 0)
'@
    $trackedContentScanner = $exactMrieImportBootstrap + "`n" + $trackedContentScannerBody
    $pythonEnvelopeBootstrap = @'
import base64
import binascii
import io
import json
import sys


def _reject_duplicate_json_members(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate invocation envelope member")
        result[key] = value
    return result


try:
    envelope_base64 = sys.stdin.read().rstrip("\r\n")
    if not envelope_base64:
        raise ValueError("empty invocation envelope")
    envelope_bytes = base64.b64decode(envelope_base64, validate=True)
    envelope = json.loads(
        envelope_bytes.decode("utf-8"),
        object_pairs_hook=_reject_duplicate_json_members,
    )
except (
    binascii.Error,
    OSError,
    TypeError,
    UnicodeError,
    ValueError,
    json.JSONDecodeError,
) as exc:
    raise SystemExit("Security Python invocation envelope could not be decoded.") from exc
if (
    not isinstance(envelope, dict)
    or set(envelope) != {"schema", "program_base64", "stdin_text", "argv"}
    or envelope.get("schema") != "mrie.security_python_invocation.v1"
    or not isinstance(envelope.get("program_base64"), str)
    or not envelope["program_base64"]
    or not isinstance(envelope.get("stdin_text"), str)
    or not isinstance(envelope.get("argv"), list)
    or not all(
        isinstance(argument, str) and "\x00" not in argument
        for argument in envelope["argv"]
    )
):
    raise SystemExit("Security Python invocation envelope is invalid.")
try:
    program = base64.b64decode(envelope["program_base64"], validate=True)
except (binascii.Error, ValueError) as exc:
    raise SystemExit("Security Python invocation program is invalid.") from exc
if not program:
    raise SystemExit("Security Python invocation program is invalid.")

sys.stdin = io.StringIO(envelope["stdin_text"])
sys.argv = ["mrie-security-check", *envelope["argv"]]
exec(compile(program, "<mrie-security-check>", "exec"), {"__name__": "__main__"})
'@
    $trackedScannerBase64 = [Convert]::ToBase64String(
        [Text.Encoding]::UTF8.GetBytes($trackedContentScanner)
    )
    $trackedInvocationBase64 = New-PythonInvocationEnvelopeBase64 `
        -ProgramBase64 $trackedScannerBase64 `
        -StandardInput $importInventoryJson `
        -InvocationArguments @($projectRoot, $expectedLockHash)
    $trackedInvocationBase64 | & $venvPython -I -S -B -c $pythonEnvelopeBootstrap
    if ($LASTEXITCODE -ne 0) {
        throw "Tracked-file containment, lock, or secret verification failed."
    }

    $signatureDefinitions = @(
        @{ Name = "private key"; Pattern = "-----BEGIN " + "(RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----" },
        @{ Name = "AWS access key"; Pattern = "\b" + "AKIA[0-9A-Z]{16}\b" },
        @{ Name = "GitHub token"; Pattern = "\b" + "gh[pousr]_[A-Za-z0-9]{30,}\b" },
        @{ Name = "provider API key"; Pattern = "\b" + "sk-[A-Za-z0-9_-]{20,}\b" },
        @{ Name = "Slack token"; Pattern = "\b" + "xox[baprs]-[A-Za-z0-9-]{20,}\b" }
    )
    $historyText = (& git log --all --format=fuller --patch --no-ext-diff --text | Out-String)
    if ($LASTEXITCODE -ne 0) { throw "Git history could not be scanned." }
    foreach ($signature in $signatureDefinitions) {
        if ([regex]::IsMatch($historyText, [string]$signature.Pattern)) {
            throw "Potential $($signature.Name) signature exists in Git history."
        }
    }

    $networkImportScannerBody = @'
import ast
from pathlib import Path

FORBIDDEN_MODULES = frozenset(
    {
        "aiohttp",
        "alpaca",
        "curl_cffi",
        "ftplib",
        "http",
        "httpx",
        "ib_insync",
        "imaplib",
        "nntplib",
        "openai",
        "poplib",
        "requests",
        "smtplib",
        "socket",
        "socketserver",
        "ssl",
        "telnetlib",
        "urllib.request",
        "urllib.robotparser",
        "urllib3",
        "websocket",
        "websockets",
        "xmlrpc.client",
        "yfinance",
    }
)


def is_forbidden(module: str) -> bool:
    normalized = module.casefold().lstrip(".")
    return any(
        normalized == forbidden or normalized.startswith(f"{forbidden}.")
        for forbidden in FORBIDDEN_MODULES
    )


def is_allowed_static_import(path: Path, module: str, root: Path) -> bool:
    candidate = path if path.is_absolute() else root / path
    try:
        relative = candidate.resolve(strict=True).relative_to(
            root.resolve(strict=True)
        ).as_posix()
    except (OSError, RuntimeError, ValueError):
        return False
    normalized = module.casefold().lstrip(".")
    top_level = normalized.partition(".")[0]
    return (
        relative == "src/mrie/sources/yfinance_live.py"
        and top_level in {"curl_cffi", "yfinance"}
    )


def dynamic_module_name(call: ast.Call) -> str | None:
    argument: ast.expr | None = call.args[0] if call.args else None
    if argument is None:
        argument = next(
            (keyword.value for keyword in call.keywords if keyword.arg == "name"),
            None,
        )
    if isinstance(argument, ast.Constant) and isinstance(argument.value, str):
        return argument.value
    return None


project_root = Path(sys.argv[1])
root = Path(sys.argv[2])
from mrie.errors import GovernedFileError
from mrie.paths import safe_read_text

failed = False
for raw_path in sys.argv[3:]:
    path = Path(raw_path)
    try:
        tree = ast.parse(safe_read_text(path, root), filename=str(path))
    except (GovernedFileError, SyntaxError, UnicodeError) as exc:
        print(
            f"Network-import scan could not parse {path.name} ({type(exc).__name__}).",
            file=sys.stderr,
        )
        failed = True
        continue

    dynamic_import_aliases = {"__import__"}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "importlib":
            for alias in node.names:
                if alias.name == "import_module":
                    dynamic_import_aliases.add(alias.asname or alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module == "builtins":
            for alias in node.names:
                if alias.name == "__import__":
                    dynamic_import_aliases.add(alias.asname or alias.name)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            value = node.value
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            dynamic_value = (
                isinstance(value, ast.Name) and value.id in dynamic_import_aliases
            ) or (
                isinstance(value, ast.Attribute)
                and value.attr in {"__import__", "import_module"}
            )
            if (
                isinstance(value, ast.Call)
                and isinstance(value.func, ast.Name)
                and value.func.id == "getattr"
                and len(value.args) >= 2
                and isinstance(value.args[1], ast.Constant)
                and value.args[1].value in {"__import__", "import_module"}
            ):
                dynamic_value = True
            if dynamic_value:
                dynamic_import_aliases.update(
                    target.id for target in targets if isinstance(target, ast.Name)
                )

    findings: set[tuple[int, str]] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if is_forbidden(alias.name) and not is_allowed_static_import(
                    path, alias.name, root
                ):
                    findings.add((node.lineno, alias.name))
        elif isinstance(node, ast.ImportFrom) and node.module is not None:
            candidates = {node.module, *(f"{node.module}.{alias.name}" for alias in node.names)}
            for candidate in candidates:
                if is_forbidden(candidate) and not is_allowed_static_import(
                    path, candidate, root
                ):
                    findings.add((node.lineno, candidate))
        elif isinstance(node, ast.Call):
            dynamic_call = False
            if isinstance(node.func, ast.Name):
                dynamic_call = node.func.id in dynamic_import_aliases
                if (
                    node.func.id == "getattr"
                    and len(node.args) >= 2
                    and isinstance(node.args[1], ast.Constant)
                    and node.args[1].value in {"__import__", "import_module"}
                ):
                    dynamic_call = True
            elif (
                isinstance(node.func, ast.Attribute)
                and node.func.attr in {"__import__", "import_module"}
            ):
                dynamic_call = True
            if dynamic_call:
                dynamic_name = dynamic_module_name(node)
                if dynamic_name is None:
                    findings.add((node.lineno, "<unresolved dynamic import>"))
                elif is_forbidden(dynamic_name):
                    findings.add((node.lineno, dynamic_name))

    for line_number, module in sorted(findings):
        print(
            f"Unauthorized runtime import in {path.name}:{line_number}: {module}",
            file=sys.stderr,
        )
        failed = True

raise SystemExit(1 if failed else 0)
'@
    $networkImportScanner = $exactMrieImportBootstrap + "`n" + $networkImportScannerBody
    $networkScannerBase64 = [Convert]::ToBase64String(
        [Text.Encoding]::UTF8.GetBytes($networkImportScanner)
    )
    $networkInvocationArguments = @($projectRoot, $projectRoot) + @($runtimeSources)
    $networkInvocationBase64 = New-PythonInvocationEnvelopeBase64 `
        -ProgramBase64 $networkScannerBase64 `
        -StandardInput $importInventoryJson `
        -InvocationArguments $networkInvocationArguments
    $networkInvocationBase64 | & $venvPython -I -S -B -c $pythonEnvelopeBootstrap
    if ($LASTEXITCODE -ne 0) {
        throw "An unauthorized external-network or brokerage import exists in runtime source."
    }

    $isolatedModuleRunnerBody = @'
import runpy
from pathlib import Path

root = Path(sys.argv[1])
sys.path.append(str(root / ".venv/Lib/site-packages"))
sys.argv = ["mrie", *sys.argv[2:]]
runpy.run_module("mrie.__main__", run_name="__main__")
'@
    $isolatedModuleRunner = $exactMrieImportBootstrap + "`n" + $isolatedModuleRunnerBody
    $moduleRunnerBase64 = [Convert]::ToBase64String(
        [Text.Encoding]::UTF8.GetBytes($isolatedModuleRunner)
    )

    $warehouseInvocationBase64 = New-PythonInvocationEnvelopeBase64 `
        -ProgramBase64 $moduleRunnerBase64 `
        -StandardInput $importInventoryJson `
        -InvocationArguments @($projectRoot, "warehouse", "status", "--json")
    $warehouseJson = $warehouseInvocationBase64 | & $venvPython -I -S -B -c $pythonEnvelopeBootstrap
    if ($LASTEXITCODE -ne 0) { throw "Warehouse status failed during security verification." }
    $warehouse = $warehouseJson | ConvertFrom-Json
    if (-not $warehouse.is_current -or $warehouse.current_version -ne 1) {
        throw "Warehouse migration state is not the accepted version."
    }

    $doctorInvocationArguments = @($projectRoot) + @($doctorBoundaryArgs)
    $doctorInvocationBase64 = New-PythonInvocationEnvelopeBase64 `
        -ProgramBase64 $moduleRunnerBase64 `
        -StandardInput $importInventoryJson `
        -InvocationArguments $doctorInvocationArguments
    $doctorJson = $doctorInvocationBase64 | & $venvPython -I -S -B -c $pythonEnvelopeBootstrap
    if ($LASTEXITCODE -ne 0) { throw "Doctor failed during security verification." }
    $doctor = $doctorJson | ConvertFrom-Json
    if ($doctor.counts.FAIL -ne 0) { throw "Doctor reported a failed security check." }

    Write-Host "MRIE security and secret checks passed."
    Write-Host "Tracked files: $($trackedFiles.Count); Git history signatures: clear."
}
finally {
    foreach ($handle in $guardHandles) {
        if ($null -ne $handle) { $handle.Dispose() }
    }
    Pop-Location
}
