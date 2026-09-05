"""Offline tests for the minimal R4 outer-bootstrap native reader."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "scripts/phase3b_r4_root_residue_remediation.bootstrap_native.cs"
DLL = ROOT / "scripts/phase3b_r4_root_residue_remediation.bootstrap_native.dll"
LAUNCHER = ROOT / "scripts/phase3b_r4_root_residue_remediation_launcher.ps1"
WINDOWS_POWERSHELL = Path(r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe")

SOURCE_SIZE = 26_258
SOURCE_SHA256 = "9CEA9BE67338D029BAD3FFBF7D898E56DFD7018199A939102D169806E89509C7"
DLL_SIZE = 17_408
DLL_SHA256 = "81AE717C7A95D0ABACDB925CA0604211F3559FA44C036BBA5160F3037D0C7520"
DLL_FULL_NAME = (
    "phase3b_r4_root_residue_remediation.bootstrap_native, Version=0.0.0.0, "
    "Culture=neutral, PublicKeyToken=null"
)
DLL_MVID = "F8D3AB6D-E0E1-4ED4-84B5-43BDDAAA3E40"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def _powershell_environment(**extra: str) -> dict[str, str]:
    allowed = (
        "SYSTEMROOT",
        "WINDIR",
        "SYSTEMDRIVE",
        "COMSPEC",
        "PATH",
        "PATHEXT",
        "PSMODULEPATH",
    )
    environment = {name: os.environ[name] for name in allowed if name in os.environ}
    environment.update(extra)
    return environment


def _run_powershell(script: str, **extra_environment: str) -> dict[str, object]:
    completed = subprocess.run(
        [
            str(WINDOWS_POWERSHELL),
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-Command",
            script,
        ],
        check=True,
        capture_output=True,
        text=True,
        env=_powershell_environment(**extra_environment),
        timeout=30,
    )
    assert completed.stderr == ""
    assert completed.stdout.count("\n") == 1
    return json.loads(completed.stdout)


def test_bootstrap_native_source_and_dll_are_frozen() -> None:
    assert SOURCE.stat().st_size == SOURCE_SIZE
    assert _sha256(SOURCE) == SOURCE_SHA256
    assert DLL.stat().st_size == DLL_SIZE
    assert _sha256(DLL) == DLL_SHA256


def test_bootstrap_native_source_has_only_the_narrow_reader_surface() -> None:
    source = SOURCE.read_text(encoding="utf-8")
    lowered = source.lower()
    assert source.count("[DllImport(") == 7
    assert '"kernel32.dll"' in source
    assert '"ntdll.dll"' in source
    for prohibited in (
        "advapi32",
        "enumeratedirectory",
        "ntquerydirectoryfile",
        "createRelativeNoFollow",
        "deletefile",
        "filedisposition",
        "openprocess",
        "setfileinformation",
        "token",
    ):
        assert prohibited.lower() not in lowered


def test_bootstrap_native_memory_identity_abi_and_exports() -> None:
    script = r"""
$ErrorActionPreference = 'Stop'
$bytes = [IO.File]::ReadAllBytes($env:MRIE_BOOTSTRAP_NATIVE_DLL)
$assembly = [Reflection.Assembly]::Load($bytes)
$type = $assembly.GetType('Mrie.Phase3BR4R.Bootstrap.Native', $true, $false)
$type.GetMethod('AssertNativeBehaviorContract').Invoke($null, @())
$exports = @(
    $type.GetMethods([Reflection.BindingFlags]'Public, Static') |
        ForEach-Object { $_.Name } |
        Sort-Object
)
[ordered]@{
    size = [UInt64]$bytes.Length
    full_name = [string]$assembly.FullName
    mvid = $assembly.ManifestModule.ModuleVersionId.ToString('D').ToUpperInvariant()
    location = [string]$assembly.Location
    exports = $exports
} | ConvertTo-Json -Depth 3 -Compress
"""
    result = _run_powershell(script, MRIE_BOOTSTRAP_NATIVE_DLL=str(DLL))
    assert result == {
        "size": DLL_SIZE,
        "full_name": DLL_FULL_NAME,
        "mvid": DLL_MVID,
        "location": "",
        "exports": [
            "AssertNativeBehaviorContract",
            "CloseChecked",
            "InspectFile",
            "OpenNoFollow",
            "OpenRelativeNoFollow",
            "ReadExactBytes",
        ],
    }


def test_bootstrap_native_retained_chain_exact_read_bounds_and_checked_close() -> None:
    script = r"""
$ErrorActionPreference = 'Stop'
$assembly = [Reflection.Assembly]::Load(
    [IO.File]::ReadAllBytes($env:MRIE_BOOTSTRAP_NATIVE_DLL)
)
$type = $assembly.GetType('Mrie.Phase3BR4R.Bootstrap.Native', $true, $false)
$type.GetMethod('AssertNativeBehaviorContract').Invoke($null, @())
$open = $type.GetMethod('OpenNoFollow')
$relative = $type.GetMethod('OpenRelativeNoFollow')
$inspect = $type.GetMethod('InspectFile')
$read = $type.GetMethod('ReadExactBytes')
$close = $type.GetMethod('CloseChecked')
$root = $null
$scripts = $null
$launcher = $null
try {
    $root = $open.Invoke(
        $null,
        @($env:MRIE_ROOT, [UInt32]0x00020081, [UInt32]7)
    )
    $rootEvidence = $inspect.Invoke($null, @($root))
    $scripts = $relative.Invoke(
        $null,
        @($root, 'scripts', [UInt32]0x00020081, [UInt32]7, $true)
    )
    $scriptsEvidence = $inspect.Invoke($null, @($scripts))
    $launcher = $relative.Invoke(
        $null,
        @(
            $scripts,
            'phase3b_r4_root_residue_remediation_launcher.ps1',
            [UInt32]0x00020081,
            [UInt32]1,
            $false
        )
    )
    $before = $inspect.Invoke($null, @($launcher))
    [byte[]]$bytes = $read.Invoke($null, @($launcher, [int]2097152))
    $after = $inspect.Invoke($null, @($launcher))
    $smallBoundRejected = $false
    try {
        [void]$read.Invoke($null, @($launcher, [int]($before.Length - 1)))
    }
    catch { $smallBoundRejected = $true }
    $zeroBoundRejected = $false
    try { [void]$read.Invoke($null, @($launcher, [int]0)) }
    catch { $zeroBoundRejected = $true }
    $largeBoundRejected = $false
    try { [void]$read.Invoke($null, @($launcher, [int]2097153)) }
    catch { $largeBoundRejected = $true }
    $leafBroadShareRejected = $false
    try {
        $unexpected = $relative.Invoke(
            $null,
            @(
                $scripts,
                'phase3b_r4_root_residue_remediation_launcher.ps1',
                [UInt32]0x00020081,
                [UInt32]7,
                $false
            )
        )
        [void]$close.Invoke($null, @($unexpected))
    }
    catch { $leafBroadShareRejected = $true }
    $algorithm = [Security.Cryptography.SHA256]::Create()
    try {
        $hash = ([BitConverter]::ToString($algorithm.ComputeHash($bytes))).Replace('-', '')
    }
    finally { $algorithm.Dispose() }
    $payload = [ordered]@{
        root_final_path = [string]$rootEvidence.FinalPath
        root_reparse_tag = [UInt32]$rootEvidence.ReparseTag
        scripts_final_path = [string]$scriptsEvidence.FinalPath
        scripts_reparse_tag = [UInt32]$scriptsEvidence.ReparseTag
        launcher_final_path = [string]$before.FinalPath
        launcher_reparse_tag_before = [UInt32]$before.ReparseTag
        launcher_reparse_tag_after = [UInt32]$after.ReparseTag
        launcher_file_id_stable = ([string]$before.FileIdHex -ceq [string]$after.FileIdHex)
        launcher_volume_stable = (
            [UInt64]$before.VolumeSerialNumber -eq [UInt64]$after.VolumeSerialNumber
        )
        launcher_length = [Int64]$before.Length
        read_length = [Int64]$bytes.Length
        read_sha256 = $hash
        small_bound_rejected = $smallBoundRejected
        zero_bound_rejected = $zeroBoundRejected
        large_bound_rejected = $largeBoundRejected
        leaf_broad_share_rejected = $leafBroadShareRejected
    }
}
finally {
    foreach ($handle in @($launcher, $scripts, $root)) {
        if ($null -ne $handle -and -not $handle.IsClosed) {
            [void]$close.Invoke($null, @($handle))
        }
    }
}
$payload.launcher_closed = [bool]$launcher.IsClosed
$payload.scripts_closed = [bool]$scripts.IsClosed
$payload.root_closed = [bool]$root.IsClosed
$payload | ConvertTo-Json -Depth 3 -Compress
"""
    result = _run_powershell(
        script,
        MRIE_BOOTSTRAP_NATIVE_DLL=str(DLL),
        MRIE_ROOT=str(ROOT),
    )
    guid_prefix = r"\\?\Volume{"
    assert str(result["root_final_path"]).startswith(guid_prefix)
    assert (
        str(result["root_final_path"])
        .lower()
        .endswith(r"\projects\market rotation intelligence engine")
    )
    assert str(result["scripts_final_path"]).lower() == (
        str(result["root_final_path"]).lower() + r"\scripts"
    )
    assert str(result["launcher_final_path"]).lower() == (
        str(result["scripts_final_path"]).lower()
        + r"\phase3b_r4_root_residue_remediation_launcher.ps1"
    )
    assert result["root_reparse_tag"] == 0
    assert result["scripts_reparse_tag"] == 0
    assert result["launcher_reparse_tag_before"] == 0
    assert result["launcher_reparse_tag_after"] == 0
    assert result["launcher_file_id_stable"] is True
    assert result["launcher_volume_stable"] is True
    assert result["launcher_length"] == LAUNCHER.stat().st_size
    assert result["read_length"] == LAUNCHER.stat().st_size
    assert result["read_sha256"] == _sha256(LAUNCHER)
    assert result["small_bound_rejected"] is True
    assert result["zero_bound_rejected"] is True
    assert result["large_bound_rejected"] is True
    assert result["leaf_broad_share_rejected"] is True
    assert result["launcher_closed"] is True
    assert result["scripts_closed"] is True
    assert result["root_closed"] is True


def test_bootstrap_native_opens_but_does_not_traverse_a_reparse_child() -> None:
    scratch = ROOT / f".phase3b-r4-bootstrap-native-{uuid.uuid4().hex}"
    assert scratch.parent == ROOT
    assert not scratch.exists()
    script = r"""
$ErrorActionPreference = 'Stop'
$scratch = [IO.Path]::GetFullPath($env:MRIE_SCRATCH)
$expectedParent = [IO.Path]::GetFullPath($env:MRIE_ROOT).TrimEnd('\')
if (
    -not [string]::Equals(
        [IO.Directory]::GetParent($scratch).FullName.TrimEnd('\'),
        $expectedParent,
        [StringComparison]::OrdinalIgnoreCase
    ) -or
    [IO.Directory]::Exists($scratch) -or
    [IO.File]::Exists($scratch)
) {
    throw 'Unsafe or pre-existing scratch path.'
}
$target = [IO.Path]::Combine($scratch, 'target')
$junctionPath = [IO.Path]::Combine($scratch, 'junction')
$payloadPath = [IO.Path]::Combine($target, 'payload.txt')
$result = $null
$operationFailure = $null
try {
    [void][IO.Directory]::CreateDirectory($scratch)
    [void][IO.Directory]::CreateDirectory($target)
    [IO.File]::WriteAllBytes(
        $payloadPath,
        [Text.Encoding]::ASCII.GetBytes("synthetic bootstrap-native reparse test\r\n")
    )
    [void](New-Item -ItemType Junction -Path $junctionPath -Target $target)
$assembly = [Reflection.Assembly]::Load(
    [IO.File]::ReadAllBytes($env:MRIE_BOOTSTRAP_NATIVE_DLL)
)
$type = $assembly.GetType('Mrie.Phase3BR4R.Bootstrap.Native', $true, $false)
$open = $type.GetMethod('OpenNoFollow')
$relative = $type.GetMethod('OpenRelativeNoFollow')
$inspect = $type.GetMethod('InspectFile')
$read = $type.GetMethod('ReadExactBytes')
$close = $type.GetMethod('CloseChecked')
$root = $null
$junction = $null
$unexpected = $null
try {
    $root = $open.Invoke(
        $null,
        @($env:MRIE_SCRATCH, [UInt32]0x00020081, [UInt32]7)
    )
    $junction = $relative.Invoke(
        $null,
        @($root, 'junction', [UInt32]0x00020081, [UInt32]7, $true)
    )
    $evidence = $inspect.Invoke($null, @($junction))
    $traversalRejected = $false
    try {
        $unexpected = $relative.Invoke(
            $null,
            @(
                $junction,
                'payload.txt',
                [UInt32]0x00020081,
                [UInt32]1,
                $false
            )
        )
    }
    catch { $traversalRejected = $true }
    $readRejected = $false
    try { [void]$read.Invoke($null, @($junction, [int]2097152)) }
    catch { $readRejected = $true }
    $result = [ordered]@{
        attributes = [UInt32]$evidence.Attributes
        reparse_tag = [UInt32]$evidence.ReparseTag
        traversal_rejected = $traversalRejected
        read_rejected = $readRejected
    }
}
finally {
    $handleCloseFailure = $null
    foreach ($handle in @($unexpected, $junction, $root)) {
        if ($null -ne $handle -and -not $handle.IsClosed) {
            try { [void]$close.Invoke($null, @($handle)) }
            catch {
                if ($null -eq $handleCloseFailure) {
                    $handleCloseFailure = $_
                }
            }
        }
    }
    if ($null -ne $handleCloseFailure) {
        throw $handleCloseFailure
    }
}
}
catch {
    $operationFailure = $_
}
finally {
    # Exact leaf-first, non-recursive cleanup inside the same PowerShell process.
    $cleanupFailure = $null
    if ([IO.Directory]::Exists($junctionPath)) {
        try { [IO.Directory]::Delete($junctionPath, $false) }
        catch { $cleanupFailure = $_ }
    }
    if ([IO.File]::Exists($payloadPath)) {
        try { [IO.File]::Delete($payloadPath) }
        catch { if ($null -eq $cleanupFailure) { $cleanupFailure = $_ } }
    }
    if ([IO.Directory]::Exists($target)) {
        try { [IO.Directory]::Delete($target, $false) }
        catch { if ($null -eq $cleanupFailure) { $cleanupFailure = $_ } }
    }
    if ([IO.Directory]::Exists($scratch)) {
        try { [IO.Directory]::Delete($scratch, $false) }
        catch { if ($null -eq $cleanupFailure) { $cleanupFailure = $_ } }
    }
}
if (
    [IO.Directory]::Exists($junctionPath) -or
    [IO.File]::Exists($payloadPath) -or
    [IO.Directory]::Exists($target) -or
    [IO.Directory]::Exists($scratch)
) {
    throw 'Synthetic reparse fixture cleanup was incomplete.'
}
if ($null -ne $cleanupFailure) {
    throw $cleanupFailure
}
if ($null -ne $operationFailure) {
    throw $operationFailure
}
$result | ConvertTo-Json -Compress
"""
    result = _run_powershell(
        script,
        MRIE_BOOTSTRAP_NATIVE_DLL=str(DLL),
        MRIE_ROOT=str(ROOT),
        MRIE_SCRATCH=str(scratch),
    )
    assert int(result["attributes"]) & 0x400
    assert int(result["reparse_tag"]) != 0
    assert result["traversal_rejected"] is True
    assert result["read_rejected"] is True
    assert not scratch.exists()
