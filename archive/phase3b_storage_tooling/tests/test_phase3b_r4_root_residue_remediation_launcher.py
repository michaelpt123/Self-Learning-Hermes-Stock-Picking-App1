"""Offline safety tests for the one-shot Phase 3B R4 remediation launcher."""

from __future__ import annotations

import base64
import gzip
import hashlib
import json
import re
import struct
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "scripts/phase3b_r4_root_residue_remediation_launcher.ps1"
OUTER_STAGE2 = ROOT / "scripts/phase3b_r4_root_residue_remediation_outer_stage2.ps1"
OUTER_INVOCATION = ROOT / "scripts/phase3b_r4_root_residue_remediation_outer_invocation.json"
NATIVE_DLL = ROOT / "scripts/phase3b_r4_root_residue_remediation.native.dll"
BOOTSTRAP_NATIVE_SOURCE = ROOT / "scripts/phase3b_r4_root_residue_remediation.bootstrap_native.cs"
BOOTSTRAP_NATIVE_DLL = ROOT / "scripts/phase3b_r4_root_residue_remediation.bootstrap_native.dll"
WINDOWS_POWERSHELL = Path(r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe")
NATIVE_SIZE = 51_200
NATIVE_SHA256 = "50F9F812431AA3397339C4F0043C14A7102FEF9FED8FA48AD9439E796666A862"
NATIVE_FULL_NAME = (
    "phase3b_r4_root_residue_remediation.native, Version=0.0.0.0, "
    "Culture=neutral, PublicKeyToken=null"
)
NATIVE_MVID = "11694045-B72E-4554-B735-9314595F343A"
BOOTSTRAP_NATIVE_SIZE = 17_408
BOOTSTRAP_NATIVE_SHA256 = "81AE717C7A95D0ABACDB925CA0604211F3559FA44C036BBA5160F3037D0C7520"
BOOTSTRAP_NATIVE_FULL_NAME = (
    "phase3b_r4_root_residue_remediation.bootstrap_native, Version=0.0.0.0, "
    "Culture=neutral, PublicKeyToken=null"
)
BOOTSTRAP_NATIVE_MVID = "F8D3AB6D-E0E1-4ED4-84B5-43BDDAAA3E40"
ATTEMPT_ID = "942560f44ffa4187ba8d5feff5fef278"
CONTROLLER_SIZE = 168_509
CONTROLLER_SHA256 = "180661C09EFFED390872C4C79FC3DC014363D3C29A40E285A2373FBFA10C85DE"
CONTROLLER_PATH = ROOT / "scripts/phase3b_r4_root_residue_remediation.ps1"
RUNTIME_RESULT_PATH = (
    ROOT / "reports" / f"phase3b_r4_root_residue_remediation_{ATTEMPT_ID}_runtime_result.json"
)


def _source_bytes() -> bytes:
    return LAUNCHER.read_bytes()


def _source() -> str:
    return _source_bytes().decode("utf-8")


def _powershell_environment() -> dict[str, str]:
    """Return an allowlisted environment without inheriting user secrets."""
    system_root = r"C:\Windows"
    return {
        "SystemRoot": system_root,
        "WINDIR": system_root,
        "SystemDrive": "C:",
        "COMSPEC": rf"{system_root}\System32\cmd.exe",
        "PATH": (
            rf"{system_root}\System32;{system_root};"
            rf"{system_root}\System32\Wbem;"
            rf"{system_root}\System32\WindowsPowerShell\v1.0"
        ),
        "PATHEXT": ".COM;.EXE;.BAT;.CMD",
        "PSModulePath": rf"{system_root}\System32\WindowsPowerShell\v1.0\Modules",
    }


def _powershell_ast() -> dict[str, object]:
    environment = _powershell_environment()
    environment["MRIE_R4_LAUNCHER"] = str(LAUNCHER)
    scanner = r"""
$tokens = $null
$errors = $null
$ast = [System.Management.Automation.Language.Parser]::ParseFile(
    $env:MRIE_R4_LAUNCHER,
    [ref]$tokens,
    [ref]$errors
)
$commands = @(
    $ast.FindAll(
        { param($node) $node -is [System.Management.Automation.Language.CommandAst] },
        $true
    ) | ForEach-Object { $_.GetCommandName() }
)
[ordered]@{
    errors = @($errors | ForEach-Object { $_.Message })
    commands = @($commands | Sort-Object -Unique)
} | ConvertTo-Json -Depth 4 -Compress
"""
    completed = subprocess.run(
        [
            str(WINDOWS_POWERSHELL),
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            scanner,
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=environment,
        timeout=30,
    )
    return json.loads(completed.stdout)


def _validate() -> dict[str, object]:
    completed = subprocess.run(
        [
            str(WINDOWS_POWERSHELL),
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(LAUNCHER),
            "-Mode",
            "Validate",
        ],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=_powershell_environment(),
        timeout=30,
    )
    assert completed.returncode == 0, completed.stderr
    assert completed.stderr == ""
    assert completed.stdout.count("\n") == 1
    return json.loads(completed.stdout)


def _embedded_native_bytes() -> bytes:
    match = re.search(
        r"^\$EmbeddedNativeAssemblyBase64 = '([A-Za-z0-9+/]+={0,2})'$",
        _source(),
        re.MULTILINE,
    )
    assert match is not None
    return base64.b64decode(match.group(1), validate=True)


def _fixed_controller_bootstrap() -> str:
    source = _source()
    start = source.index("$FixedBootstrap = @'") + len("$FixedBootstrap = @'\n")
    finish = source.index("\n'@", start)
    return source[start:finish]


def _run_controller_bootstrap(payload: bytes) -> subprocess.CompletedProcess[bytes]:
    encoded = base64.b64encode(_fixed_controller_bootstrap().encode("utf-16-le")).decode()
    return subprocess.run(
        [
            str(WINDOWS_POWERSHELL),
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-EncodedCommand",
            encoded,
        ],
        check=False,
        capture_output=True,
        input=payload,
        env=_powershell_environment(),
        timeout=30,
    )


def _guarded_invocation_stage_two(mode: str) -> bytes:
    assert mode in {"Validate", "Run"}
    launcher_bytes = _source_bytes()
    launcher_hash = hashlib.sha256(launcher_bytes).hexdigest().upper()
    native_b64 = base64.b64encode(BOOTSTRAP_NATIVE_DLL.read_bytes()).decode()
    template = r"""
$ErrorActionPreference = "Stop"
$r = $null
$s = $null
$l = $null
$rr = $null
$rs = $null
$rl = $null
try {
    if ([Environment]::OSVersion.Platform -ne [PlatformID]::Win32NT -or -not [Environment]::Is64BitProcess -or [IntPtr]::Size -ne 8) { throw "HOST" }
    if ([string]$PSVersionTable.PSEdition -cne "Desktop" -or $PSVersionTable.PSVersion.Major -ne 5 -or $PSVersionTable.PSVersion.Minor -ne 1) { throw "HOST" }
    $p = [Diagnostics.Process]::GetCurrentProcess()
    try { $x = [IO.Path]::GetFullPath([string]$p.MainModule.FileName) } finally { $p.Dispose() }
    if (-not [string]::Equals($x, "C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe", [StringComparison]::OrdinalIgnoreCase)) { throw "HOST" }
    [byte[]]$b = [Convert]::FromBase64String("__NATIVE_BASE64__")
    if ($b.Length -ne 17408) { throw "NATIVE" }
    $h = [Security.Cryptography.SHA256]::Create()
    try { $bh = [BitConverter]::ToString($h.ComputeHash($b)).Replace("-", "") } finally { $h.Dispose() }
    if ($bh -cne "__NATIVE_SHA256__") { throw "NATIVE" }
    $a = [Reflection.Assembly]::Load($b)
    if ([string]$a.FullName -cne "__NATIVE_FULL_NAME__" -or -not [string]::IsNullOrEmpty([string]$a.Location) -or $a.ManifestModule.ModuleVersionId.ToString("D").ToUpperInvariant() -cne "__NATIVE_MVID__") { throw "NATIVE" }
    $t = $a.GetType("Mrie.Phase3BR4R.Bootstrap.Native", $true, $false)
    if ($null -eq $t -or -not [object]::ReferenceEquals($t.Assembly, $a)) { throw "NATIVE" }
    $ab = $t.GetMethod("AssertNativeBehaviorContract", [Reflection.BindingFlags]"Public, Static")
    [void]$ab.Invoke($null, [object[]]@())
    $o = $t.GetMethod("OpenNoFollow", [Reflection.BindingFlags]"Public, Static")
    $q = $t.GetMethod("OpenRelativeNoFollow", [Reflection.BindingFlags]"Public, Static")
    $i = $t.GetMethod("InspectFile", [Reflection.BindingFlags]"Public, Static")
    $d = $t.GetMethod("ReadExactBytes", [Reflection.BindingFlags]"Public, Static")
    $k = $t.GetMethod("CloseChecked", [Reflection.BindingFlags]"Public, Static")
    if (@($o, $q, $i, $d, $k).Where({ $null -eq $_ }).Count -ne 0) { throw "API" }
    $g = '^\\\\\?\\Volume\{[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}\}\\'
    $r = $o.Invoke($null, [object[]]@("C:\Projects\Market Rotation Intelligence Engine", [UInt32]0x00020081, [UInt32]7))
    $rb = $i.Invoke($null, [object[]]@($r))
    if (-not [bool]$rb.IsDirectory -or [bool]$rb.DeletePending -or [UInt32]$rb.ReparseTag -ne 0 -or (([UInt32]$rb.Attributes -band [UInt32]0x400) -ne 0) -or [string]$rb.FinalPath -cnotmatch $g -or -not ([string]$rb.FinalPath).EndsWith("\Projects\Market Rotation Intelligence Engine", [StringComparison]::OrdinalIgnoreCase)) { throw "ROOT" }
    $s = $q.Invoke($null, [object[]]@($r, "scripts", [UInt32]0x00020081, [UInt32]7, $true))
    $sb = $i.Invoke($null, [object[]]@($s))
    if (-not [bool]$sb.IsDirectory -or [bool]$sb.DeletePending -or [UInt32]$sb.ReparseTag -ne 0 -or (([UInt32]$sb.Attributes -band [UInt32]0x400) -ne 0) -or [UInt64]$sb.VolumeSerialNumber -ne [UInt64]$rb.VolumeSerialNumber -or -not [string]::Equals([string]$sb.FinalPath, ([string]$rb.FinalPath).TrimEnd("\") + "\scripts", [StringComparison]::OrdinalIgnoreCase)) { throw "SCRIPTS" }
    $l = $q.Invoke($null, [object[]]@($s, "phase3b_r4_root_residue_remediation_launcher.ps1", [UInt32]0x00020081, [UInt32]1, $false))
    $lb = $i.Invoke($null, [object[]]@($l))
    if ([bool]$lb.IsDirectory -or [UInt32]$lb.ReparseTag -ne 0 -or (([UInt32]$lb.Attributes -band [UInt32]0x400) -ne 0) -or [UInt32]$lb.LinkCount -ne 1 -or [bool]$lb.DeletePending -or [UInt64]$lb.VolumeSerialNumber -ne [UInt64]$sb.VolumeSerialNumber -or -not [string]::Equals([string]$lb.FinalPath, ([string]$sb.FinalPath).TrimEnd("\") + "\phase3b_r4_root_residue_remediation_launcher.ps1", [StringComparison]::OrdinalIgnoreCase)) { throw "LEAF" }
    [byte[]]$z = $d.Invoke($null, [object[]]@($l, 2097152))
    $la = $i.Invoke($null, [object[]]@($l))
    if ([UInt64]$lb.VolumeSerialNumber -ne [UInt64]$la.VolumeSerialNumber -or [string]$lb.FileIdHex -cne [string]$la.FileIdHex -or -not [string]::Equals([string]$lb.FinalPath, [string]$la.FinalPath, [StringComparison]::OrdinalIgnoreCase) -or [Int64]$lb.Length -ne [Int64]$la.Length -or [Int64]$lb.AllocationSize -ne [Int64]$la.AllocationSize -or [UInt32]$la.LinkCount -ne 1 -or [bool]$la.DeletePending -or [UInt32]$la.ReparseTag -ne 0 -or (([UInt32]$la.Attributes -band [UInt32]0x400) -ne 0)) { throw "READ_DRIFT" }
    if ($z.Length -ne __LAUNCHER_SIZE__) { throw "SIZE" }
    $h = [Security.Cryptography.SHA256]::Create()
    try { $zh = [BitConverter]::ToString($h.ComputeHash($z)).Replace("-", "") } finally { $h.Dispose() }
    if ($zh -cne "__LAUNCHER_SHA256__") { throw "HASH" }
    $rr = $o.Invoke($null, [object[]]@("C:\Projects\Market Rotation Intelligence Engine", [UInt32]0x00020081, [UInt32]7))
    $rs = $q.Invoke($null, [object[]]@($rr, "scripts", [UInt32]0x00020081, [UInt32]7, $true))
    $rl = $q.Invoke($null, [object[]]@($rs, "phase3b_r4_root_residue_remediation_launcher.ps1", [UInt32]0x00020081, [UInt32]1, $false))
    foreach ($pair in @(@($rb, $i.Invoke($null, [object[]]@($rr))), @($sb, $i.Invoke($null, [object[]]@($rs))), @($lb, $i.Invoke($null, [object[]]@($rl))))) {
        if ([UInt64]$pair[0].VolumeSerialNumber -ne [UInt64]$pair[1].VolumeSerialNumber -or [string]$pair[0].FileIdHex -cne [string]$pair[1].FileIdHex -or -not [string]::Equals([string]$pair[0].FinalPath, [string]$pair[1].FinalPath, [StringComparison]::OrdinalIgnoreCase) -or [bool]$pair[1].DeletePending -or [UInt32]$pair[1].ReparseTag -ne 0 -or (([UInt32]$pair[1].Attributes -band [UInt32]0x400) -ne 0) -or (-not [bool]$pair[1].IsDirectory -and [UInt32]$pair[1].LinkCount -ne 1)) { throw "REBIND" }
    }
    $u = [Text.UTF8Encoding]::new($false, $true)
    $c = [ScriptBlock]::Create($u.GetString($z))
    & $c -Mode __MODE__ -LauncherSourceSha256 $zh
}
finally {
    $closeFailure = $null
    foreach ($handle in @($rl, $rs, $rr, $l, $s, $r)) {
        if ($null -ne $handle) {
            try { [void]$k.Invoke($null, [object[]]@($handle)) }
            catch { if ($null -eq $closeFailure) { $closeFailure = $_.Exception } }
        }
    }
    if ($null -ne $closeFailure) { throw $closeFailure }
}
"""
    replacements = {
        "__NATIVE_BASE64__": native_b64,
        "__NATIVE_SHA256__": BOOTSTRAP_NATIVE_SHA256,
        "__NATIVE_FULL_NAME__": BOOTSTRAP_NATIVE_FULL_NAME,
        "__NATIVE_MVID__": BOOTSTRAP_NATIVE_MVID,
        "__LAUNCHER_SIZE__": str(len(launcher_bytes)),
        "__LAUNCHER_SHA256__": launcher_hash,
        "__MODE__": mode,
    }
    for key, value in replacements.items():
        template = template.replace(key, value)
    return (template.strip() + "\n").encode("utf-8")


def _self_contained_invocation(mode: str) -> tuple[list[str], bytes]:
    stage_two = _guarded_invocation_stage_two(mode)
    compressed = gzip.compress(stage_two, compresslevel=9, mtime=0)
    payload = base64.b64encode(compressed).decode()
    stage_two_hash = hashlib.sha256(stage_two).hexdigest().upper()
    stage_one = (
        f'$b=[Convert]::FromBase64String("{payload}");'
        "$i=[IO.MemoryStream]::new($b,$false);"
        "$g=[IO.Compression.GZipStream]::new($i,[IO.Compression.CompressionMode]::Decompress);"
        "$o=[IO.MemoryStream]::new();$g.CopyTo($o);$g.Dispose();$i.Dispose();"
        "$s=$o.ToArray();$o.Dispose();"
        f"if($s.Length-ne{len(stage_two)}){{exit 71}};"
        "$h=[Security.Cryptography.SHA256]::Create();"
        'try{$x=[BitConverter]::ToString($h.ComputeHash($s)).Replace("-","")}'
        "finally{$h.Dispose()};"
        f'if($x-cne"{stage_two_hash}"){{exit 72}};'
        "$u=[Text.UTF8Encoding]::new($false,$true);"
        "$t=$u.GetString($s);&([ScriptBlock]::Create($t))"
    )
    arguments = [
        str(WINDOWS_POWERSHELL),
        "-NoLogo",
        "-NoProfile",
        "-NonInteractive",
        "-ExecutionPolicy",
        "Bypass",
        "-Command",
        stage_one,
    ]
    return arguments, stage_two


def _outer_invocation_descriptor() -> dict[str, object]:
    arguments, stage_two = _self_contained_invocation("Run")
    compressed = gzip.compress(stage_two, compresslevel=9, mtime=0)
    command_line = subprocess.list2cmdline(arguments)
    stage_one_bytes = arguments[-1].encode("utf-8")
    command_line_utf16 = command_line.encode("utf-16-le")
    return {
        "schema": "mrie.phase3b.dropbox-remediation.outer-invocation.v1",
        "attempt_id": ATTEMPT_ID,
        "mode": "Run",
        "executable": arguments[0],
        "arguments": arguments[1:],
        "windows_command_line_character_count": len(command_line),
        "windows_command_line_utf16le_size_bytes": len(command_line_utf16),
        "windows_command_line_utf16le_sha256": hashlib.sha256(command_line_utf16)
        .hexdigest()
        .upper(),
        "stage1_command_utf8_size_bytes": len(stage_one_bytes),
        "stage1_command_utf8_sha256": hashlib.sha256(stage_one_bytes).hexdigest().upper(),
        "stage2_source_path_for_review_only": str(OUTER_STAGE2),
        "stage2_source_utf8_size_bytes": len(stage_two),
        "stage2_source_utf8_sha256": hashlib.sha256(stage_two).hexdigest().upper(),
        "stage2_gzip_size_bytes": len(compressed),
        "stage2_gzip_sha256": hashlib.sha256(compressed).hexdigest().upper(),
        "stage2_embedded_in_stage1": True,
        "stage2_runtime_file_read_required": False,
        "bootstrap_native": {
            "size_bytes": BOOTSTRAP_NATIVE_SIZE,
            "sha256": BOOTSTRAP_NATIVE_SHA256,
            "full_name": BOOTSTRAP_NATIVE_FULL_NAME,
            "mvid": BOOTSTRAP_NATIVE_MVID,
            "embedded_in_stage2": True,
        },
        "launcher": {
            "path": str(LAUNCHER),
            "size_bytes": LAUNCHER.stat().st_size,
            "sha256": hashlib.sha256(LAUNCHER.read_bytes()).hexdigest().upper(),
            "read_via_retained_no_follow_handle": True,
        },
        "controller": {
            "path": str(CONTROLLER_PATH),
            "size_bytes": CONTROLLER_SIZE,
            "sha256": CONTROLLER_SHA256,
        },
        "runtime_result_path": str(RUNTIME_RESULT_PATH),
    }


def _outer_invocation_descriptor_bytes() -> bytes:
    return (
        json.dumps(
            _outer_invocation_descriptor(),
            ensure_ascii=True,
            indent=2,
            sort_keys=True,
        )
        + "\n"
    ).encode("utf-8")


def test_launcher_parses_without_errors_or_module_commands() -> None:
    ast = _powershell_ast()
    assert ast["errors"] == []
    commands = {name for name in ast["commands"] if name is not None}
    prohibited = {
        "ConvertFrom-Json",
        "ConvertTo-Json",
        "Get-Content",
        "Get-FileHash",
        "Get-Item",
        "Import-Module",
        "Invoke-Command",
        "Remove-Item",
        "Start-Process",
        "Stop-Process",
        "Wait-Process",
    }
    assert not commands & prohibited
    assert commands <= {
        "Assert-ExactWindowsPowerShellHost",
        "Assert-ExpectedFinalPath",
        "Assert-FileIdentityEqual",
        "Assert-FileReadStable",
        "Assert-GuidFinalPathShape",
        "Assert-ParentEntryIdentity",
        "Assert-RetainedNamespaceBinding",
        "ConvertTo-JsonDocument",
        "Get-ExactEntryCount",
        "Get-ExactPublicStaticMethod",
        "Get-RequiredJsonString",
        "Get-SafeFailureCode",
        "Get-UpperSha256",
        "Initialize-EmbeddedNativeApi",
        "Initialize-JsonSerializer",
        "Invoke-NativeEnumerateDirectory",
        "Invoke-NativeInspectFile",
        "Invoke-NativeOpenRelative",
        "Invoke-NativeOpenRoot",
        "Invoke-NativeReadExactBytes",
        "New-Failure",
        "Test-ControllerStartAttestation",
        "Test-ExactBytesPlusTerminalCrLf",
        "Write-UInt64BigEndian",
    }


def test_embedded_native_dll_identity_and_validate_contract() -> None:
    source = _source()
    native = _embedded_native_bytes()
    assert native == NATIVE_DLL.read_bytes()
    assert len(native) == NATIVE_SIZE
    assert hashlib.sha256(native).hexdigest().upper() == NATIVE_SHA256
    top_size = re.search(
        r"^\$FrozenNativeAssemblySize = \[UInt64\](\d+)$",
        source,
        re.MULTILINE,
    )
    top_hash = re.search(
        r"^\$FrozenNativeAssemblySha256 = '([0-9A-F]{64})'$",
        source,
        re.MULTILINE,
    )
    top_full_name = re.search(
        r"^\$FrozenNativeAssemblyFullName = '([^']+)'$",
        source,
        re.MULTILINE,
    )
    top_mvid = re.search(
        r"^\$FrozenNativeAssemblyMvid = '([0-9A-F-]{36})'$",
        source,
        re.MULTILINE,
    )
    assert top_size is not None and int(top_size.group(1)) == NATIVE_SIZE
    assert top_hash is not None and top_hash.group(1) == NATIVE_SHA256
    assert top_full_name is not None and top_full_name.group(1) == NATIVE_FULL_NAME
    assert top_mvid is not None and top_mvid.group(1) == NATIVE_MVID
    bootstrap = _fixed_controller_bootstrap()
    assert f"$NativeLength -ne {NATIVE_SIZE}" in bootstrap
    assert NATIVE_SHA256 in bootstrap
    assert NATIVE_FULL_NAME in bootstrap
    assert NATIVE_MVID in bootstrap
    result = _validate()
    assert result["native_assembly"] == {
        "size_bytes": NATIVE_SIZE,
        "sha256": NATIVE_SHA256,
        "full_name": NATIVE_FULL_NAME,
        "mvid": NATIVE_MVID,
        "location_empty": True,
        "behavior_contract_validated": True,
    }


def test_default_validate_mode_and_exact_freeze_bindings() -> None:
    source = _source()
    assert "[ValidateSet('Validate', 'Run')]" in source
    assert "[string]$Mode = 'Validate'" in source
    for placeholder in (
        "__FROZEN_R4_ATTEMPT_ID_REQUIRED__",
        "__FROZEN_R4_CONTROLLER_PATH_REQUIRED__",
        "__FROZEN_R4_CONTROLLER_SHA256_REQUIRED__",
        "__FROZEN_R4_RUNTIME_RESULT_PATH_REQUIRED__",
    ):
        assert source.count(placeholder) == 1
    assert f"$FrozenAttemptId = '{ATTEMPT_ID}'" in source
    assert f"$FrozenControllerPath = '{CONTROLLER_PATH}'" in source
    assert f"$FrozenControllerSha256 = '{CONTROLLER_SHA256}'" in source
    assert f"$FrozenControllerSize = [UInt64]{CONTROLLER_SIZE}" in source
    assert f"$FrozenRuntimeResultPath = '{RUNTIME_RESULT_PATH}'" in source
    assert CONTROLLER_PATH.stat().st_size == CONTROLLER_SIZE
    assert hashlib.sha256(CONTROLLER_PATH.read_bytes()).hexdigest().upper() == (CONTROLLER_SHA256)
    result = _validate()
    placeholders = result["placeholders"]
    assert all(isinstance(value, bool) for value in placeholders.values())
    assert not any(placeholders.values())
    assert result["freeze_ready"] is True
    for field in (
        "controller_opened",
        "controller_content_read",
        "runtime_result_read",
        "child_started",
        "live_storage_query",
        "source_query",
        "fixture_created",
        "mutation",
        "network",
        "elevation",
    ):
        assert result[field] is False


def test_controller_and_result_reads_are_relative_no_follow_and_identity_bound() -> None:
    source = _source()
    assert "OpenRelativeNoFollow" in source
    assert "ReadExactBytes" in source
    assert "$ParentShareMode = [UInt32]0x00000007" in source
    assert "$RestrictiveLeafShareMode = [UInt32]0x00000001" in source
    controller_open = source.index("$ControllerHandle = Invoke-NativeOpenRelative")
    controller_read = source.index("$ControllerBytes = Invoke-NativeReadExactBytes")
    child_start = source.index("if (-not $Child.Start())")
    child_exit = source.index("$Child.WaitForExit()")
    result_open = source.index("$RuntimeResultHandle = Invoke-NativeOpenRelative")
    result_read = source.index("[byte[]]$RuntimeResultBytes = Invoke-NativeReadExactBytes")
    assert controller_open < controller_read < child_start < child_exit < result_open < result_read
    controller_section = source[controller_open:controller_read]
    assert "-ParentHandle $ScriptsHandle" in controller_section
    assert "-ChildName $ControllerLeafName" in controller_section
    assert "-ShareMode $RestrictiveLeafShareMode" in controller_section
    result_section = source[result_open:result_read]
    assert "-ParentHandle $ReportsHandle" in result_section
    assert "-ChildName $RuntimeResultLeafName" in result_section
    assert "-ShareMode $RestrictiveLeafShareMode" in result_section
    assert source.count("[byte[]]$RuntimeResultBytes = Invoke-NativeReadExactBytes") == 1
    assert "Assert-FileReadStable" in source
    assert source.count("Assert-RetainedNamespaceBinding") >= 4
    assert "Assert-ParentEntryIdentity" in source
    assert "Get-ExactEntryCount" in source
    assert "FinalPath" in source
    assert "VolumeSerialNumber" in source
    assert "FileIdHex" in source
    assert "ReparseTag" in source
    rebind = source[
        source.index("function Assert-RetainedNamespaceBinding") : source.index(
            "function Test-ExactBytesPlusTerminalCrLf"
        )
    ]
    assert rebind.count("-ParentHandle $ReboundRoot") == 2
    assert "-ParentHandle $ReboundScripts" in rebind


def test_no_lexical_or_path_following_controller_or_result_content_read_exists() -> None:
    source = _source()
    for forbidden in (
        "[IO.FileStream]",
        "[IO.File]::ReadAllBytes",
        "[IO.File]::ReadAllText",
        "Get-Content",
        "Get-FileHash",
        "Read-ExactRuntimeResultOnce",
        "Read-ExactStreamBytes",
        "[IO.File]::Exists(",
        "[IO.Directory]::Exists(",
    ):
        assert forbidden not in source
    assert (
        "$FrozenControllerPath"
        not in source[
            source.index("$ControllerHandle = Invoke-NativeOpenRelative") : source.index(
                "$ControllerBytes = Invoke-NativeReadExactBytes"
            )
        ]
    )
    assert (
        "$FrozenRuntimeResultPath"
        not in source[
            source.index("$RuntimeResultHandle = Invoke-NativeOpenRelative") : source.index(
                "[byte[]]$RuntimeResultBytes = Invoke-NativeReadExactBytes"
            )
        ]
    )
    assert "alternate_result_path_read = $false" in source


def test_child_is_exact_fresh_system32_ps51_with_seven_variable_environment() -> None:
    source = _source()
    assert "$StartInfo.FileName = $ExpectedWindowsPowerShellPath" in source
    assert "-NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -EncodedCommand" in source
    assert "$StartInfo.UseShellExecute = $false" in source
    assert "$StartInfo.CreateNoWindow = $true" in source
    assert "$StartInfo.LoadUserProfile = $false" in source
    assert "$StartInfo.EnvironmentVariables.Clear()" in source
    result = _validate()
    assert result["protected_child_environment_names"] == [
        "SystemRoot",
        "WINDIR",
        "SystemDrive",
        "COMSPEC",
        "PATH",
        "PATHEXT",
        "PSModulePath",
    ]
    assert result["temp_tmp_userprofile_omitted"] is True
    environment_block = source[
        source.index("$ProtectedChildEnvironment = [ordered]@{") : source.index(
            "foreach ($EnvironmentName in $ProtectedChildEnvironment.Keys)"
        )
    ]
    for omitted in ("TEMP", "TMP", "USERPROFILE"):
        assert re.search(rf"^\s*{omitted}\s*=", environment_block, re.MULTILINE) is None
    assert "$env:" not in source


def test_fixed_bootstrap_loads_native_and_passes_authenticated_start_parameters() -> None:
    source = _source()
    bootstrap = _fixed_controller_bootstrap()
    assert "[Console]::OpenStandardInput()" in bootstrap
    assert "$NativeLength -ne 51200" in bootstrap
    assert NATIVE_SHA256 in bootstrap
    assert NATIVE_FULL_NAME in bootstrap
    assert NATIVE_MVID in bootstrap
    assert "AssertNativeBehaviorContract" in bootstrap
    assert "[ScriptBlock]::Create($ExecutedControllerText)" in bootstrap
    for parameter in (
        "-LauncherSourceSha256 $LauncherSourceSha256",
        "-ControllerSourceSha256 $ExecutedControllerSha256",
        "-StartupAttestationKey $StartupAttestationKey",
        "-StartupAttestationNonce $StartupAttestationNonce",
    ):
        assert parameter in bootstrap
    assert "MRIE_PHASE3B_R4_CONTROLLER_START_V1" not in bootstrap
    assert "[IO.File]" not in bootstrap
    assert "[IO.FileStream]" not in bootstrap
    assert "ControllerPath" not in bootstrap
    assert "-File" not in bootstrap
    assert "$RawInput.ReadByte() -ne -1" in bootstrap
    assert "$InputStream.Write($NativeApi.Bytes" in source
    assert "$InputStream.Write($ControllerBytes" in source
    assert "$InputStream.Write($StartupAttestationKey" in source
    assert "$InputStream.Write($StartupAttestationNonce" in source


def test_bootstrap_failures_before_controller_start_emit_no_attestation() -> None:
    native = _embedded_native_bytes()
    cases = (
        (b"", 81),
        (struct.pack(">Q", 0), 82),
        (struct.pack(">Q", NATIVE_SIZE) + bytes(NATIVE_SIZE), 83),
        (struct.pack(">Q", NATIVE_SIZE) + native + struct.pack(">Q", 0), 85),
    )
    for payload, expected_exit in cases:
        completed = _run_controller_bootstrap(payload)
        assert completed.returncode == expected_exit
        assert completed.stdout == b""
        assert b"MRIE_PHASE3B_R4_CONTROLLER_START_V1" not in completed.stderr


def test_controller_start_attestation_gates_executed_in_memory() -> None:
    source = _source()
    attestation = source[
        source.index("function Test-ControllerStartAttestation") : source.index(
            "function Write-UInt64BigEndian"
        )
    ]
    for required in (
        "MRIE_PHASE3B_R4_CONTROLLER_START_V1",
        "$FrozenNativeAssemblySha256",
        "HMACSHA256",
        "$ChildProcessId",
        "$AttemptId",
        "$LauncherSha256",
        "$ControllerSha256",
        "$NonceHex",
        '"`r`n"',
    ):
        assert required in attestation
    assignment = source.index("$LauncherResult.controller.executed_in_memory = $true")
    guard = source.rindex("if ($AttestationValid)", 0, assignment)
    assert guard < assignment
    assert source.count("$LauncherResult.controller.executed_in_memory = $true") == 1
    assert "CONTROLLER_START_NOT_ATTESTED" in source
    assert "startup_attestation_valid" in source


def test_child_output_is_concurrent_and_has_no_process_control() -> None:
    source = _source()
    stdout_task = source.index(
        "$StdoutTask = $Child.StandardOutput.BaseStream.CopyToAsync($StdoutMemory)"
    )
    stderr_task = source.index(
        "$StderrTask = $Child.StandardError.BaseStream.CopyToAsync($StderrMemory)"
    )
    input_write = source.index("$InputStream.Write($NativeApi.Bytes")
    natural_wait = source.index("$Child.WaitForExit()")
    child_start = source.index("if (-not $Child.Start())")
    stdout_sink = source.index("$StdoutMemory = [IO.MemoryStream]::new()")
    stderr_sink = source.index("$StderrMemory = [IO.MemoryStream]::new()")
    transport_try = source.index("    try {", child_start)
    assert stdout_sink < child_start
    assert stderr_sink < child_start
    assert child_start < transport_try < stdout_task
    assert stdout_task < input_write < natural_wait
    assert stderr_task < input_write < natural_wait
    for forbidden in (
        ".Kill(",
        "Stop-Process",
        "CloseMainWindow",
        "TerminateProcess",
        "CancellationToken",
    ):
        assert forbidden not in source
    assert "$Child.WaitForExit()" in source
    assert re.search(r"\$Child\.WaitForExit\([^)]", source) is None


def test_result_json_console_and_exit_status_are_strictly_verified() -> None:
    source = _source()
    for required in (
        "Test-ExactBytesPlusTerminalCrLf",
        "$ConsoleBytes[$FileBytes.Length] -eq 13",
        "$ConsoleBytes[$FileBytes.Length + 1] -eq 10",
        "DeserializeObject($RuntimeResultText)",
        "mrie.phase3b.dropbox-remediation.integrated-result.v1",
        "$ObservedAttemptId -cne $FrozenAttemptId",
        "$ObservedRuntimePath -cne $FrozenRuntimeResultPath",
        "$ObservedMode -cne 'Run'",
        "CHILD_EXIT_CODE_RESULT_MISMATCH",
        "CONTROLLER_RESULT_VERIFIED",
        "runtime_result.size_bytes",
        "runtime_result.sha256",
        "runtime_result.controller_status",
        "child.exit_code",
    ):
        assert required in source


def test_self_contained_outer_invocation_fits_and_validate_variant_runs() -> None:
    run_arguments, run_stage_two = _self_contained_invocation("Run")
    command_line = subprocess.list2cmdline(run_arguments)
    assert len(command_line) < 32_767
    assert str(LAUNCHER) not in run_arguments[-1]
    assert "ReadAllBytes" not in run_arguments[-1]
    assert "ReadAllText" not in run_arguments[-1]
    assert "Get-Content" not in run_arguments[-1]
    assert "ScriptBlock]::Create" in run_arguments[-1]
    assert b"OpenRelativeNoFollow" in run_stage_two
    assert b"ReadExactBytes" in run_stage_two
    assert b"CloseChecked" in run_stage_two
    assert BOOTSTRAP_NATIVE_SHA256.encode() in run_stage_two
    assert BOOTSTRAP_NATIVE_FULL_NAME.encode() in run_stage_two
    assert BOOTSTRAP_NATIVE_MVID.encode() in run_stage_two
    assert base64.b64encode(BOOTSTRAP_NATIVE_DLL.read_bytes()) in run_stage_two
    assert base64.b64encode(NATIVE_DLL.read_bytes()) not in run_stage_two
    assert b"Mrie.Phase3BR4R.Bootstrap.Native" in run_stage_two
    assert b"EnumerateDirectory" not in run_stage_two
    assert b'@($rr, "scripts", [UInt32]0x00020081, [UInt32]7, $true)' in run_stage_two
    assert (
        b'@($rs, "phase3b_r4_root_residue_remediation_launcher.ps1", '
        b"[UInt32]0x00020081, [UInt32]1, $false)" in run_stage_two
    )
    assert b"phase3b_r4_root_residue_remediation_launcher.ps1" in run_stage_two
    assert b"-Mode Run -LauncherSourceSha256" in run_stage_two
    assert OUTER_STAGE2.read_bytes() == run_stage_two
    assert OUTER_INVOCATION.read_bytes() == _outer_invocation_descriptor_bytes()
    descriptor = json.loads(OUTER_INVOCATION.read_text(encoding="utf-8"))
    assert descriptor == _outer_invocation_descriptor()
    assert descriptor["attempt_id"] == ATTEMPT_ID
    assert descriptor["mode"] == "Run"
    assert descriptor["executable"] == run_arguments[0]
    assert descriptor["arguments"] == run_arguments[1:]
    assert descriptor["runtime_result_path"] == str(RUNTIME_RESULT_PATH)
    assert descriptor["controller"] == {
        "path": str(CONTROLLER_PATH),
        "size_bytes": CONTROLLER_SIZE,
        "sha256": CONTROLLER_SHA256,
    }
    assert descriptor["launcher"] == {
        "path": str(LAUNCHER),
        "size_bytes": LAUNCHER.stat().st_size,
        "sha256": hashlib.sha256(LAUNCHER.read_bytes()).hexdigest().upper(),
        "read_via_retained_no_follow_handle": True,
    }
    assert descriptor["stage2_source_utf8_size_bytes"] == len(run_stage_two)
    assert (
        descriptor["stage2_source_utf8_sha256"] == hashlib.sha256(run_stage_two).hexdigest().upper()
    )
    assert descriptor["stage2_embedded_in_stage1"] is True
    assert descriptor["stage2_runtime_file_read_required"] is False
    assert str(OUTER_STAGE2) not in run_arguments[-1]

    validate_arguments, _ = _self_contained_invocation("Validate")
    completed = subprocess.run(
        validate_arguments,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=_powershell_environment(),
        timeout=30,
    )
    assert completed.returncode == 0, completed.stderr
    result = json.loads(completed.stdout)
    assert result["status"] == "PASS"
    assert result["mode"] == "NON_MUTATING_VALIDATE"


def test_launcher_has_no_live_target_or_out_of_scope_capability() -> None:
    source = _source()
    assert "M:\\" not in source
    assert ".dropbox.device" not in source
    assert "Dropbox" not in source
    assert "Get-Disk" not in source
    assert "Get-Volume" not in source
    assert "Get-Partition" not in source
    assert "Get-Process" not in source
    assert "Get-Service" not in source
    assert "RunAs" not in source
    assert "Invoke-WebRequest" not in source
    assert "Invoke-RestMethod" not in source
    assert "HttpClient" not in source
    assert "WebClient" not in source
    assert r"C:\Projects\Scout" not in source
    assert "Acquisition Intelligence Platform" not in source
    assert "[IO.FileMode]::Create" not in source
    assert "[IO.File]::Delete" not in source
    assert "Remove-Item" not in source
    assert "Move-Item" not in source
    assert "Rename-Item" not in source
