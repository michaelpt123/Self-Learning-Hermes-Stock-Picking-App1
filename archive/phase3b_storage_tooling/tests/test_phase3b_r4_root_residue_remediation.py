"""Static safety tests for the one-shot Phase 3B R4 residue remediation."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/phase3b_r4_root_residue_remediation.ps1"
NATIVE_SOURCE = ROOT / "scripts/phase3b_r4_root_residue_remediation.native.cs"
NATIVE_DLL = ROOT / "scripts/phase3b_r4_root_residue_remediation.native.dll"
R4_AUDIT = ROOT / "scripts/phase3b_r4_post_remediation_readiness_audit.ps1"
R4_HELPER = ROOT / "scripts/phase3b_r4_storage_observation.ps1"
R4_NATIVE_DLL = ROOT / "scripts/phase3b_r4_post_remediation_readiness_audit.native.dll"


def _controller_source() -> str:
    return SCRIPT.read_text(encoding="utf-8")


def _source() -> str:
    return _controller_source() + "\n" + NATIVE_SOURCE.read_text(encoding="utf-8")


def _powershell_environment() -> dict[str, str]:
    allowed = ("SYSTEMROOT", "WINDIR", "PATH", "TEMP", "TMP")
    return {name: os.environ[name] for name in allowed if name in os.environ}


def _powershell_ast() -> dict[str, object]:
    environment = _powershell_environment()
    environment["MRIE_R4R_SCRIPT"] = str(SCRIPT)
    scanner = r"""
$tokens = $null
$errors = $null
$ast = [System.Management.Automation.Language.Parser]::ParseFile(
    $env:MRIE_R4R_SCRIPT,
    [ref]$tokens,
    [ref]$errors
)
$commands = @(
    $ast.FindAll(
        { param($node) $node -is [System.Management.Automation.Language.CommandAst] },
        $true
    ) | ForEach-Object { $_.GetCommandName() }
)
$methods = @(
    $ast.FindAll(
        { param($node) $node -is [System.Management.Automation.Language.InvokeMemberExpressionAst] },
        $true
    ) | ForEach-Object { $_.Member.Value }
)
[ordered]@{
    errors = @($errors | ForEach-Object { $_.Message })
    commands = @($commands | Sort-Object -Unique)
    methods = @($methods | Sort-Object -Unique)
} | ConvertTo-Json -Depth 4 -Compress
"""
    completed = subprocess.run(
        [
            "powershell.exe",
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            scanner,
        ],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
        timeout=30,
    )
    return json.loads(completed.stdout)


def _compile_native_only() -> str:
    environment = _powershell_environment()
    environment["MRIE_R4R_NATIVE_SOURCE"] = str(NATIVE_SOURCE)
    compiler = r"""
Add-Type -Path $env:MRIE_R4R_NATIVE_SOURCE -ErrorAction Stop
[Mrie.Phase3BR4R.Native]::AssertNativeBehaviorContract()
[Mrie.Phase3BR4R.Native]::ExpectedRootSecurity(
    'S-1-5-21-4231702041-3234388728-2310396672-1004'
).Aces.Count
"""
    completed = subprocess.run(
        [
            "powershell.exe",
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            compiler,
        ],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
        timeout=30,
    )
    return completed.stdout.strip()


def _precompiled_native_identity() -> dict[str, object]:
    environment = _powershell_environment()
    environment["MRIE_R4R_NATIVE_DLL"] = str(NATIVE_DLL)
    loader = r"""
$bytes = [IO.File]::ReadAllBytes($env:MRIE_R4R_NATIVE_DLL)
$assembly = [Reflection.Assembly]::Load($bytes)
$type = $assembly.GetType('Mrie.Phase3BR4R.Native', $true, $false)
$type.GetMethod('AssertNativeBehaviorContract').Invoke($null, @())
[ordered]@{
    size = [UInt64]$bytes.Length
    full_name = [string]$assembly.FullName
    mvid = $assembly.ManifestModule.ModuleVersionId.ToString('D').ToUpperInvariant()
    location = [string]$assembly.Location
} | ConvertTo-Json -Compress
"""
    completed = subprocess.run(
        [
            "powershell.exe",
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            loader,
        ],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
        timeout=30,
    )
    return json.loads(completed.stdout)


def _native_handle_read_contract() -> dict[str, object]:
    environment = _powershell_environment()
    environment["MRIE_R4R_NATIVE_DLL"] = str(NATIVE_DLL)
    environment["MRIE_R4R_NATIVE_SOURCE"] = str(NATIVE_SOURCE)
    reader = r"""
$assembly = [Reflection.Assembly]::Load(
    [IO.File]::ReadAllBytes($env:MRIE_R4R_NATIVE_DLL)
)
$type = $assembly.GetType('Mrie.Phase3BR4R.Native', $true, $false)
$type.GetMethod('AssertNativeBehaviorContract').Invoke($null, @())
$handle = $type.GetMethod('OpenNoFollow').Invoke(
    $null,
    @($env:MRIE_R4R_NATIVE_SOURCE, [UInt32]0x00020081, [UInt32]0x00000007)
)
try {
    $before = $type.GetMethod('InspectFile').Invoke($null, @($handle))
    [byte[]]$bytes = $type.GetMethod('ReadExactBytes').Invoke(
        $null,
        @($handle, [int]1048576)
    )
    $after = $type.GetMethod('InspectFile').Invoke($null, @($handle))
    $smallBoundRejected = $false
    try {
        [void]$type.GetMethod('ReadExactBytes').Invoke(
            $null,
            @($handle, [int]($before.Length - 1))
        )
    }
    catch { $smallBoundRejected = $true }
    $zeroBoundRejected = $false
    try {
        [void]$type.GetMethod('ReadExactBytes').Invoke($null, @($handle, [int]0))
    }
    catch { $zeroBoundRejected = $true }
    $sha = [Security.Cryptography.SHA256]::Create()
    try {
        $readHash = ([BitConverter]::ToString($sha.ComputeHash($bytes))).Replace('-', '')
    }
    finally { $sha.Dispose() }
    [ordered]@{
        length = [UInt64]$bytes.Length
        reported_length_before = [Int64]$before.Length
        reported_length_after = [Int64]$after.Length
        file_id_before = [string]$before.FileIdHex
        file_id_after = [string]$after.FileIdHex
        read_sha256 = $readHash
        small_bound_rejected = $smallBoundRejected
        zero_bound_rejected = $zeroBoundRejected
        handle_still_open = (-not $handle.IsClosed -and -not $handle.IsInvalid)
    } | ConvertTo-Json -Compress
}
finally { $handle.Dispose() }
"""
    completed = subprocess.run(
        [
            "powershell.exe",
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            reader,
        ],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
        timeout=30,
    )
    return json.loads(completed.stdout)


def _initialize_native_with_preload(preload: str) -> dict[str, object]:
    environment = _powershell_environment()
    environment["MRIE_R4R_SCRIPT"] = str(SCRIPT)
    environment["MRIE_R4R_NATIVE_DLL"] = str(NATIVE_DLL)
    environment["MRIE_R4R_PRELOAD"] = preload
    loader = r"""
if ($env:MRIE_R4R_PRELOAD -ceq 'exact_memory') {
    [void][Reflection.Assembly]::Load(
        [IO.File]::ReadAllBytes($env:MRIE_R4R_NATIVE_DLL)
    )
}
elseif ($env:MRIE_R4R_PRELOAD -ceq 'exact_disk') {
    [void][Reflection.Assembly]::LoadFrom($env:MRIE_R4R_NATIVE_DLL)
}
elseif ($env:MRIE_R4R_PRELOAD -ceq 'mismatch_memory') {
    Add-Type -TypeDefinition @'
namespace Mrie.Phase3BR4R
{
    public static class Native
    {
        public static int Marker { get { return 1; } }
    }
}
'@
}
. $env:MRIE_R4R_SCRIPT -DefineOnly
try {
    $evidence = Initialize-NativeInterop -RequirePreloaded
    [ordered]@{
        status = 'PASS'
        assembly_preloaded = [bool]$evidence.assembly_preloaded
        full_name = [string]$evidence.assembly_full_name
        mvid = [string]$evidence.module_version_id
        behavior = [bool]$evidence.native_behavior_contract_asserted
    } | ConvertTo-Json -Compress
}
catch {
    [ordered]@{
        status = 'REJECTED'
        error = [string]$_.Exception.Message
    } | ConvertTo-Json -Compress
}
"""
    completed = subprocess.run(
        [
            "powershell.exe",
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            loader,
        ],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
        timeout=30,
    )
    return json.loads(completed.stdout)


def _controller_start_attestation(valid_key: bool) -> tuple[dict[str, object], bytes]:
    environment = _powershell_environment()
    environment["MRIE_R4R_SCRIPT"] = str(SCRIPT)
    environment["MRIE_R4R_KEY_LENGTH"] = "32" if valid_key else "31"
    writer = r"""
. $env:MRIE_R4R_SCRIPT -DefineOnly
$script:FrozenR4AttemptId = '0123456789abcdef0123456789abcdef'
[byte[]]$key = 0..([int]$env:MRIE_R4R_KEY_LENGTH - 1)
[byte[]]$nonce = 32..63
try {
    $evidence = Write-ControllerStartAttestation `
        -LauncherSha256 ('A' * 64) `
        -ControllerSha256 ('B' * 64) `
        -Key $key `
        -Nonce $nonce
    [ordered]@{
        status = 'PASS'
        evidence = $evidence
        key_is_zero = @($key | Where-Object { $_ -ne 0 }).Count -eq 0
    } | ConvertTo-Json -Depth 5 -Compress
}
catch {
    [ordered]@{
        status = 'REJECTED'
        error = [string]$_.Exception.Message
        key_is_zero = @($key | Where-Object { $_ -ne 0 }).Count -eq 0
    } | ConvertTo-Json -Compress
}
"""
    completed = subprocess.run(
        [
            "powershell.exe",
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            writer,
        ],
        check=True,
        capture_output=True,
        text=False,
        env=environment,
        timeout=30,
    )
    return json.loads(completed.stdout.decode("utf-8")), completed.stderr


def _retained_r4_source_binding() -> dict[str, object]:
    environment = _powershell_environment()
    environment["MRIE_R4R_SCRIPT"] = str(SCRIPT)
    environment["MRIE_R4R_NATIVE_DLL"] = str(NATIVE_DLL)
    binder = r"""
[void][Reflection.Assembly]::Load(
    [IO.File]::ReadAllBytes($env:MRIE_R4R_NATIVE_DLL)
)
. $env:MRIE_R4R_SCRIPT -DefineOnly
[void](Initialize-NativeInterop -RequirePreloaded)
$rootHandle = $null
$scriptsHandle = $null
try {
    $rootHandle = [Mrie.Phase3BR4R.Native]::OpenNoFollow(
        $AuthoritativeRoot,
        $DirectoryEnumerationDesiredAccess,
        $MetadataShareMode
    )
    $rootEvidence = [Mrie.Phase3BR4R.Native]::InspectFile($rootHandle)
    $scriptsHandle = [Mrie.Phase3BR4R.Native]::OpenRelativeNoFollow(
        $rootHandle,
        'scripts',
        $DirectoryEnumerationDesiredAccess,
        $MetadataShareMode,
        $true
    )
    $scriptsEvidence = [Mrie.Phase3BR4R.Native]::InspectFile($scriptsHandle)
    $result = Read-FrozenProjectLeaf `
        -ParentHandle $scriptsHandle `
        -ParentEvidence $scriptsEvidence `
        -Name ([IO.Path]::GetFileName($FrozenR4AuditPath)) `
        -ExpectedSize $FrozenR4AuditSize `
        -MaximumSize $MaxFrozenR4AuditBytes `
        -ExpectedSha256 $FrozenR4AuditSha256 `
        -Label 'focused R4 audit source'
    for ($index = 0; $index -lt 50; $index++) {
        $rootEntries = [Mrie.Phase3BR4R.Native]::EnumerateDirectory($rootHandle)
        $scriptsEntries = [Mrie.Phase3BR4R.Native]::EnumerateDirectory($scriptsHandle)
    }
    [ordered]@{
        hash = [string]$result.Hash
        length = [UInt64]$result.Bytes.Length
        before_file_id = [string]$result.Evidence.before.file_id
        after_file_id = [string]$result.Evidence.after.file_id
        before_final_path = [string]$result.Evidence.before.final_path
        root_final_path = [string]$rootEvidence.FinalPath
        scripts_final_path = [string]$scriptsEvidence.FinalPath
        relative = [bool]$result.Evidence.opened_relative_to_retained_scripts_parent
        share = [string]$result.Evidence.restrictive_share_mode
        enumeration_rounds = 50
        root_entry_count = @($rootEntries).Count
        scripts_entry_count = @($scriptsEntries).Count
    } | ConvertTo-Json -Compress
}
finally {
    if ($null -ne $scriptsHandle) { $scriptsHandle.Dispose() }
    if ($null -ne $rootHandle) { $rootHandle.Dispose() }
}
"""
    completed = subprocess.run(
        [
            "powershell.exe",
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            binder,
        ],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
        timeout=30,
    )
    return json.loads(completed.stdout)


def _retained_relative_substitution_and_reparse_contract(
    test_root: Path,
) -> dict[str, object]:
    environment = _powershell_environment()
    environment["MRIE_R4R_SCRIPT"] = str(SCRIPT)
    environment["MRIE_R4R_NATIVE_DLL"] = str(NATIVE_DLL)
    environment["MRIE_R4R_TEST_ROOT"] = str(test_root)
    probe = r"""
[void][Reflection.Assembly]::Load(
    [IO.File]::ReadAllBytes($env:MRIE_R4R_NATIVE_DLL)
)
. $env:MRIE_R4R_SCRIPT -DefineOnly
[void](Initialize-NativeInterop -RequirePreloaded)
$anchor = Join-Path $env:MRIE_R4R_TEST_ROOT 'anchor'
$moved = Join-Path $env:MRIE_R4R_TEST_ROOT 'moved'
$reparseTarget = Join-Path $env:MRIE_R4R_TEST_ROOT 'reparse_target'
$reparseLink = Join-Path $env:MRIE_R4R_TEST_ROOT 'reparse_link'
[void](Microsoft.PowerShell.Management\New-Item `
    -ItemType Junction `
    -Path $reparseLink `
    -Target $reparseTarget `
    -ErrorAction Stop)
$anchorHandle = $null
$originalHandle = $null
$retainedHandle = $null
$lexicalHandle = $null
$testRootHandle = $null
$reparseHandle = $null
$targetHandle = $null
try {
    $anchorHandle = [Mrie.Phase3BR4R.Native]::OpenNoFollow(
        $anchor,
        $DirectoryEnumerationDesiredAccess,
        $MetadataShareMode
    )
    $originalHandle = [Mrie.Phase3BR4R.Native]::OpenRelativeNoFollow(
        $anchorHandle,
        'probe.bin',
        $MetadataDesiredAccess,
        $MetadataShareMode,
        $false
    )
    $originalEvidence = [Mrie.Phase3BR4R.Native]::InspectFile($originalHandle)
    $originalHandle.Dispose()
    $originalHandle = $null

    [IO.Directory]::Move($anchor, $moved)
    [void][IO.Directory]::CreateDirectory($anchor)
    [IO.File]::WriteAllBytes(
        (Join-Path $anchor 'probe.bin'),
        [Text.Encoding]::UTF8.GetBytes('decoy')
    )

    $relativeError = [Mrie.Phase3BR4R.Native]::TryOpenRelativeErrorCode(
        $anchorHandle,
        'probe.bin',
        $MetadataDesiredAccess,
        $MetadataShareMode,
        $false
    )
    $retainedHandle = [Mrie.Phase3BR4R.Native]::OpenRelativeNoFollow(
        $anchorHandle,
        'probe.bin',
        $MetadataDesiredAccess,
        $MetadataShareMode,
        $false
    )
    $retainedEvidence = [Mrie.Phase3BR4R.Native]::InspectFile($retainedHandle)
    $lexicalHandle = [Mrie.Phase3BR4R.Native]::OpenNoFollow(
        (Join-Path $anchor 'probe.bin'),
        $MetadataDesiredAccess,
        $MetadataShareMode
    )
    $lexicalEvidence = [Mrie.Phase3BR4R.Native]::InspectFile($lexicalHandle)

    $traversalRejected = $false
    try {
        [void][Mrie.Phase3BR4R.Native]::TryOpenRelativeErrorCode(
            $anchorHandle,
            '..',
            $MetadataDesiredAccess,
            $MetadataShareMode,
            $true
        )
    }
    catch { $traversalRejected = $true }

    $testRootHandle = [Mrie.Phase3BR4R.Native]::OpenNoFollow(
        $env:MRIE_R4R_TEST_ROOT,
        $DirectoryEnumerationDesiredAccess,
        $MetadataShareMode
    )
    $reparseHandle = [Mrie.Phase3BR4R.Native]::OpenRelativeNoFollow(
        $testRootHandle,
        'reparse_link',
        $MetadataDesiredAccess,
        $MetadataShareMode,
        $true
    )
    $reparseEvidence = [Mrie.Phase3BR4R.Native]::InspectFile($reparseHandle)
    $targetHandle = [Mrie.Phase3BR4R.Native]::OpenRelativeNoFollow(
        $testRootHandle,
        'reparse_target',
        $MetadataDesiredAccess,
        $MetadataShareMode,
        $true
    )
    $targetEvidence = [Mrie.Phase3BR4R.Native]::InspectFile($targetHandle)

    [ordered]@{
        relative_error = [int]$relativeError
        original_file_id = [string]$originalEvidence.FileIdHex
        retained_file_id = [string]$retainedEvidence.FileIdHex
        lexical_file_id = [string]$lexicalEvidence.FileIdHex
        retained_final_path = [string]$retainedEvidence.FinalPath
        traversal_rejected = $traversalRejected
        reparse_tag = [UInt32]$reparseEvidence.ReparseTag
        reparse_file_id = [string]$reparseEvidence.FileIdHex
        target_reparse_tag = [UInt32]$targetEvidence.ReparseTag
        target_file_id = [string]$targetEvidence.FileIdHex
    } | ConvertTo-Json -Compress
}
finally {
    foreach ($handle in @(
        $targetHandle,
        $reparseHandle,
        $testRootHandle,
        $lexicalHandle,
        $retainedHandle,
        $originalHandle,
        $anchorHandle
    )) {
        if ($null -ne $handle) { $handle.Dispose() }
    }
}
"""
    completed = subprocess.run(
        [
            "powershell.exe",
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            probe,
        ],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
        timeout=30,
    )
    return json.loads(completed.stdout)


def _bootstrap_ast_errors() -> list[str]:
    source = _source().replace("\r\n", "\n")
    start_marker = "$Bootstrap = @'\n"
    start = source.index(start_marker) + len(start_marker)
    finish = source.index("\n'@", start)
    environment = _powershell_environment()
    environment["MRIE_R4R_BOOTSTRAP"] = source[start:finish]
    scanner = r"""
$tokens = $null
$errors = $null
[void][System.Management.Automation.Language.Parser]::ParseInput(
    $env:MRIE_R4R_BOOTSTRAP,
    [ref]$tokens,
    [ref]$errors
)
@($errors | ForEach-Object { $_.Message }) | ConvertTo-Json -Compress
"""
    completed = subprocess.run(
        [
            "powershell.exe",
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            scanner,
        ],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
        timeout=30,
    )
    output = completed.stdout.strip()
    if not output:
        return []
    parsed = json.loads(output)
    return parsed if isinstance(parsed, list) else [parsed]


def _function_body(source: str, name: str, next_name: str) -> str:
    start = source.index(f"function {name} {{")
    finish = source.index(f"function {next_name} {{", start)
    return source[start:finish]


def test_script_bootstrap_and_separate_native_source_parse_and_compile() -> None:
    ast = _powershell_ast()
    assert ast["errors"] == []
    assert _compile_native_only() == "3"
    assert _bootstrap_ast_errors() == []


def test_precompiled_controller_native_dll_is_exact_and_loaded_from_bytes() -> None:
    controller = _controller_source()
    identity = _precompiled_native_identity()
    digest = hashlib.sha256(NATIVE_DLL.read_bytes()).hexdigest().upper()
    assert identity == {
        "size": 51200,
        "full_name": (
            "phase3b_r4_root_residue_remediation.native, Version=0.0.0.0, "
            "Culture=neutral, PublicKeyToken=null"
        ),
        "mvid": "11694045-B72E-4554-B735-9314595F343A",
        "location": "",
    }
    assert digest == "50F9F812431AA3397339C4F0043C14A7102FEF9FED8FA48AD9439E796666A862"
    assert controller.count("[IO.File]::ReadAllBytes($FrozenControllerNativePath)") == 1
    assert "$Assembly = [Reflection.Assembly]::Load($NativeBytes)" in controller
    assert "loaded_from_retained_bytes = $true" in controller
    assert "assembly_preloaded = [bool]$AssemblyPreloaded" in controller
    assert "native_behavior_contract_asserted = $true" in controller
    assert "live_compilation = $false" in controller
    for forbidden in ("Add-Type", "CodeDom", "$NativeSource"):
        assert forbidden not in controller


def test_final_r4_audit_helper_and_native_identities_are_exactly_bound() -> None:
    controller = _controller_source()
    expected = (
        (
            R4_AUDIT,
            144460,
            "DE187D9DE76C064AC938EF768D1FF00E1E3DB824E700FC8AB1B15E05BE7F6C04",
        ),
        (
            R4_HELPER,
            26236,
            "0F84CC7DA0BF610B861FD44E96ACC62725872411837DF0205FD00E16FE6014FF",
        ),
        (
            R4_NATIVE_DLL,
            43520,
            "5B6058BA903BE220445C68B39C4063D30D982AE66A836A4162D34201A211AEFE",
        ),
    )
    for path, size, digest in expected:
        content = path.read_bytes()
        assert len(content) == size
        assert hashlib.sha256(content).hexdigest().upper() == digest
        assert digest in controller
        assert f"[UInt64]{size}" in controller
    assert (
        "phase3b_r4_post_remediation_readiness_audit.native, Version=1.0.0.0, "
        "Culture=neutral, PublicKeyToken=null"
    ) in controller
    assert "071298B9-6F7D-482B-85A7-01C09EF74C64" in controller


def test_r4_audit_source_is_read_through_retained_nonreparse_parents() -> None:
    evidence = _retained_r4_source_binding()
    assert evidence["hash"] == ("DE187D9DE76C064AC938EF768D1FF00E1E3DB824E700FC8AB1B15E05BE7F6C04")
    assert evidence["length"] == 144460
    assert evidence["before_file_id"] == evidence["after_file_id"]
    assert (
        evidence["scripts_final_path"].lower()
        == (evidence["root_final_path"].rstrip("\\") + "\\scripts").lower()
    )
    assert (
        evidence["before_final_path"].lower()
        == (
            evidence["scripts_final_path"].rstrip("\\")
            + "\\phase3b_r4_post_remediation_readiness_audit.ps1"
        ).lower()
    )
    assert evidence["relative"] is True
    assert evidence["share"] == "0x00000001"
    assert evidence["enumeration_rounds"] == 50
    assert evidence["root_entry_count"] > 0
    assert evidence["scripts_entry_count"] > 0


def test_native_exact_handle_reader_is_bounded_strict_and_leaves_handle_open() -> None:
    evidence = _native_handle_read_contract()
    source_bytes = NATIVE_SOURCE.read_bytes()
    assert evidence["length"] == len(source_bytes)
    assert evidence["reported_length_before"] == len(source_bytes)
    assert evidence["reported_length_after"] == len(source_bytes)
    assert evidence["file_id_before"] == evidence["file_id_after"]
    assert evidence["read_sha256"] == hashlib.sha256(source_bytes).hexdigest().upper()
    assert evidence["small_bound_rejected"] is True
    assert evidence["zero_bound_rejected"] is True
    assert evidence["handle_still_open"] is True


def test_controller_accepts_only_exact_in_memory_preloaded_native_assembly() -> None:
    accepted = _initialize_native_with_preload("exact_memory")
    assert accepted == {
        "status": "PASS",
        "assembly_preloaded": True,
        "full_name": (
            "phase3b_r4_root_residue_remediation.native, Version=0.0.0.0, "
            "Culture=neutral, PublicKeyToken=null"
        ),
        "mvid": "11694045-B72E-4554-B735-9314595F343A",
        "behavior": True,
    }

    disk_loaded = _initialize_native_with_preload("exact_disk")
    assert disk_loaded["status"] == "REJECTED"
    assert "not loaded from retained bytes only" in disk_loaded["error"]

    mismatched = _initialize_native_with_preload("mismatch_memory")
    assert mismatched["status"] == "REJECTED"
    assert "assembly full name drifted" in mismatched["error"]

    absent = _initialize_native_with_preload("none")
    assert absent["status"] == "REJECTED"
    assert "requires the launcher to preload" in absent["error"]


def test_controller_start_attestation_is_exact_authenticated_and_clears_key() -> None:
    controller = _controller_source()
    entry = controller[controller.index("$ExitCode = 0") :]
    assert (
        controller.count("$State.controller_start_attestation = Write-ControllerStartAttestation")
        == 1
    )
    assert entry.index("Assert-ExactExecutionHost") < entry.index(
        "Initialize-NativeInterop -RequirePreloaded"
    )
    assert entry.index("Initialize-NativeInterop -RequirePreloaded") < entry.index(
        "$State.controller_start_attestation = Write-ControllerStartAttestation"
    )
    assert entry.index(
        "$State.controller_start_attestation = Write-ControllerStartAttestation"
    ) < entry.index("$RuntimeResultPath =")

    result, stderr = _controller_start_attestation(valid_key=True)
    assert result["status"] == "PASS"
    assert result["key_is_zero"] is True
    evidence = result["evidence"]
    schema = "MRIE_PHASE3B_R4_CONTROLLER_START_V1"
    attempt = "0123456789abcdef0123456789abcdef"
    launcher_hash = "A" * 64
    controller_hash = "B" * 64
    native_hash = "50F9F812431AA3397339C4F0043C14A7102FEF9FED8FA48AD9439E796666A862"
    nonce_hex = bytes(range(32, 64)).hex().upper()
    pid = str(evidence["process_id"])
    canonical = "\n".join(
        (
            schema,
            attempt,
            launcher_hash,
            controller_hash,
            native_hash,
            pid,
            nonce_hex,
        )
    ).encode("ascii")
    mac = hmac.digest(bytes(range(32)), canonical, "sha256").hex().upper()
    expected_frame = (
        "|".join(
            (
                schema,
                attempt,
                launcher_hash,
                controller_hash,
                native_hash,
                pid,
                nonce_hex,
                mac,
            )
        ).encode("utf-8")
        + b"\r\n"
    )
    assert stderr == expected_frame
    assert evidence["hmac_sha256"] == mac
    assert evidence["frame_encoding"] == "UTF-8"
    assert evidence["frame_terminator"] == "CRLF"

    rejected, rejected_stderr = _controller_start_attestation(valid_key=False)
    assert rejected["status"] == "REJECTED"
    assert "exactly 32 bytes" in rejected["error"]
    assert rejected_stderr == b""


def test_native_boolean_widths_and_x64_abi_contract_are_runtime_asserted() -> None:
    source = _source()
    standard = source[
        source.index("private struct FILE_STANDARD_INFO") : source.index(
            "private struct FILE_ATTRIBUTE_TAG_INFO"
        )
    ]
    disposition = source[
        source.index("private struct FILE_DISPOSITION_INFO") : source.index(
            "private struct UNICODE_STRING"
        )
    ]
    restart_manager = source[
        source.index("private struct RM_PROCESS_INFO") : source.index(
            "private struct GENERIC_MAPPING"
        )
    ]
    directory_import = source[
        source.index("private static extern int NtQueryDirectoryFile") : source.index(
            '[DllImport("advapi32.dll"',
            source.index("private static extern int NtQueryDirectoryFile"),
        )
    ]
    assert standard.count("UnmanagedType.U1") == 2
    assert "UnmanagedType.Bool" not in standard
    assert "UnmanagedType.U1" in disposition
    assert "UnmanagedType.Bool" in restart_manager
    assert directory_import.count("UnmanagedType.U1") == 2
    assert "UnmanagedType.Bool" not in directory_import
    for exact in (
        "AssertAbiSize<FILE_STANDARD_INFO>(24)",
        'AssertAbiOffset<FILE_STANDARD_INFO>("DeletePending", 20)',
        'AssertAbiOffset<FILE_STANDARD_INFO>("Directory", 21)',
        "AssertAbiSize<FILE_DISPOSITION_INFO>(1)",
        "AssertAbiSize<OBJECT_ATTRIBUTES>(48)",
        "AssertAbiSize<IO_STATUS_BLOCK>(16)",
        "AssertAbiSize<TOKEN_STATISTICS>(56)",
        "AssertAbiSize<PROCESS_HANDLE_TABLE_ENTRY_INFO>(40)",
        "AssertAbiSize<RM_PROCESS_INFO>(668)",
        "public static void AssertNativeBehaviorContract()",
        "$ContractMethod.Invoke($null, @())",
        '"NtQueryDirectoryFile"',
        "AssertU1Parameter(directoryQuery, 8)",
        "AssertU1Parameter(directoryQuery, 10)",
        "FILE_SYNCHRONOUS_IO_NONALERT",
        "desiredAccess | SYNCHRONIZE",
        "NT_FILE_INFORMATION_CLASS.FileIdBothDirectoryInformation",
        "returnedBytes < fileNameOffset",
    ):
        assert exact in source


def test_public_surface_is_safe_validate_or_one_integrated_run_only() -> None:
    source = _source()
    assert "[ValidateSet('Validate', 'Run')]" in source
    assert "[string]$Mode = 'Validate'" in source
    assert "[ValidateSet('Plan', 'Run', 'Verify', 'Fixture')]" not in source
    assert "if ($DefineOnly) { return }" in source
    validate = source[
        source.index("if ($Mode -ceq 'Validate')") : source.index("$State = [ordered]@{")
    ]
    for forbidden in (
        "Resolve-ExactProvisionedBinding",
        "Invoke-NonPropagationFixture",
        "Get-SourceSnapshot",
        "SetRootPreventionDacl",
        "SetDeleteDisposition",
        "M:\\",
    ):
        assert forbidden not in validate
    assert "live_storage_query = $false" in validate
    assert "source_query = $false" in validate
    assert "fixture_created = $false" in validate


def test_exact_device_partition_volume_target_and_principal_are_frozen() -> None:
    source = _source()
    for exact in (
        "Samsung SSD 990 PRO 1TB",
        "8B2QJXD7",
        "0025_3845_6141_9547.",
        "eui.0025384561419547",
        "1000204886016",
        "{95efed31-6b17-4f6c-b270-d16290a97db1}",
        "{f26c9e13-2b4b-4ec3-ab8f-d57eb0ae658c}",
        "{73d9852e-d279-4337-8375-6da66d762103}",
        "\\\\?\\Volume{73d9852e-d279-4337-8375-6da66d762103}\\",
        "{1}\\\\WINDOWS-QOMNG6Q\\root/Microsoft/Windows/Storage/Providers_v2",
        "S-1-5-21-4231702041-3234388728-2310396672-1004",
        "$ExpectedTargetLength = [Int64]56",
        "$ExpectedTargetAttributes = [UInt32]0x26",
        "$ExpectedMarkerLength = [Int64]1133",
        "$TargetName = '.dropbox.device'",
    ):
        assert exact in source


def test_storage_queries_are_exactly_bound_and_never_mutating() -> None:
    source = _source()
    commands = set(_powershell_ast()["commands"])
    assert "Get-Disk -UniqueId $ExpectedUniqueId" in source
    assert "Get-PhysicalDisk -UniqueId $ExpectedUniqueId" in source
    assert "Get-PnpDevice -InstanceId $ExpectedPnpId -PresentOnly" in source
    assert "Get-Partition -Disk $Target" in source
    assert "Get-Volume -Partition $Data" in source
    assert "Get-Volume -DriveLetter $DriveLetter" in source
    assert not (
        commands
        & {
            "Initialize-Disk",
            "Clear-Disk",
            "Set-Disk",
            "New-Partition",
            "Remove-Partition",
            "Resize-Partition",
            "Set-Partition",
            "Format-Volume",
            "Repair-Volume",
            "Optimize-Volume",
            "Enable-BitLocker",
            "Disable-BitLocker",
            "New-StoragePool",
            "New-VirtualDisk",
        }
    )


def test_target_content_is_never_read_and_only_retained_identity_is_deleted() -> None:
    source = _source()
    target_section = source[source.index("function Assert-TargetEvidence") :]
    for forbidden in (
        "Get-Content",
        "ReadAllText($TargetPath",
        "ReadAllBytes($TargetPath",
        "OpenRead($TargetPath",
        "Get-FileHash -LiteralPath $TargetPath",
        "DeleteFileW",
        "Remove-Item -LiteralPath $TargetPath",
        "[IO.File]::Delete($TargetPath)",
    ):
        assert forbidden not in target_section
    assert "$TargetBarrierDesiredAccess = [UInt32]0x00030080" in source
    assert "FileDispositionInfo" in source
    assert "SetDeleteDisposition($script:TargetHandle)" in source
    assert source.count("SetDeleteDisposition($script:TargetHandle)") == 1
    assert "target_content_read = $false" in source


def test_root_dacl_is_dacl_only_protected_exact_and_non_inheritable() -> None:
    source = _source()
    native_root = source[
        source.index("public static void SetRootPreventionDacl(") : source.index(
            "public static void SetFixtureDacl("
        )
    ]
    assert '"D:P(A;;0x001F01FF;;;SY)(A;;0x001F01FF;;;BA)(A;;0x001200A9;;;{0})"' in source
    assert "DACL_SECURITY_INFORMATION | PROTECTED_DACL_SECURITY_INFORMATION" in source
    assert "SetKernelObjectSecurity(" in native_root
    assert "SetSecurityInfo(" not in native_root
    assert "SetNamedSecurityInfo" not in source
    assert "owner, primary group, and SACL" not in source  # no unverifiable prose claim
    assert "sacl_read_or_hashed = $false" in source
    assert "[int]$Ace.AceFlags -eq 0" in source
    assert "[UInt32]$Ace.Mask -eq [UInt32]$Masks[[string]$Ace.Sid]" in source


def test_kernel_share_barriers_are_explicit_and_fixture_challenged() -> None:
    source = _source()
    for exact in (
        "$RootBarrierDesiredAccessPlan = [UInt32]0x00020081",
        "$RootBarrierDesiredAccessRun = [UInt32]0x00060081",
        "$FixtureCleanupDesiredAccess = [UInt32]0x00070081",
        "$TargetBarrierDesiredAccess = [UInt32]0x00030080",
        "$RestrictiveShareMode = [UInt32]0x00000001",
        "$MetadataShareMode = [UInt32]0x00000007",
        "root_add_file_handle_error",
        "root_add_directory_handle_error",
        "root_delete_child_share_conflict_not_claimed = $true",
        "target_write_handle_error",
        "target_delete_handle_error",
        "ERROR_SHARING_VIOLATION (32)",
    ):
        assert exact in source
    assert "TryOpenErrorCode($FrozenFixture, [UInt32]0x00000002" in source
    assert "TryOpenErrorCode($FrozenFixture, [UInt32]0x00000004" in source
    assert "TryOpenErrorCode($BarrierTarget, [UInt32]0x00010000" in source
    assert "TryOpenErrorCode($FrozenFixture, [UInt32]0x00000040" not in source
    assert "TryOpenErrorCode($ExpectedVolumeUniqueId, [UInt32]0x00000040" not in source


def test_fixture_is_exact_local_positive_and_independent_negative_control() -> None:
    source = _source()
    fixture = _function_body(source, "Invoke-NonPropagationFixture", "Write-UInt64BigEndian")
    assert (
        "$FixtureRoot = 'C:\\Projects\\Market Rotation Intelligence Engine"
        "\\reports\\phase3b_r4_root_residue_fixture'"
    ) in source
    for exact in (
        "positive_protected_child",
        "positive_inheriting_child",
        "negative_control_parent",
        "inheriting_child",
        "SetRootPreventionDacl($RootHandle, $ExpectedCustodianSid)",
        "Assert-SecurityEqual $ProtectedBefore.Security $ProtectedAfter.Security",
        "Assert-SecurityEqual $InheritingBefore.Security $InheritingAfter.Security",
        "The independent propagating negative control did not change",
        "Remove-ExactFixtureTreeLeafFirst",
    ):
        assert exact in fixture
    assert "Assert-ExactFixturePath" in fixture
    assert "M:\\" not in fixture


def test_fixture_creation_is_atomic_relative_no_follow_and_handle_bound() -> None:
    source = _source()
    fixture = _function_body(source, "Invoke-NonPropagationFixture", "Get-FrozenR4ExecutionBundle")
    native = source[
        source.index("private static SafeFileHandle NtOpenOrCreateRelativeNoFollow") : source.index(
            "public static bool ExistsNoFollow"
        )
    ]
    assert "NtCreateFile(" in source
    assert "RootDirectory = parent.DangerousGetHandle()" in native
    assert "0x00200000" in native  # FILE_OPEN_REPARSE_POINT
    assert "CreateRelativeNoFollow(" in native
    assert "disposition," in native
    assert "new UIntPtr(2)" in native  # FILE_CREATED
    assert "name.IndexOf('\\\\')" in source
    assert "name.IndexOf('/')" in source
    assert "OpenRelativeNoFollow($AuthoritativeRootHandle, 'reports'" in fixture
    for name in (
        "phase3b_r4_root_residue_fixture",
        "positive_protected_child",
        "positive_inheriting_child",
        "negative_control_parent",
        "inheriting_child",
        "barrier_target.bin",
    ):
        assert f"'{name}'" in fixture
    assert "[IO.Directory]::CreateDirectory" not in fixture
    assert "[IO.File]::Open($BarrierTarget" not in fixture
    assert "Set-Acl" not in fixture
    assert "Set-FixtureDirectorySecurity -Handle" in fixture
    assert "Assert-FixtureParentEntryIdentity" in fixture
    assert "Get-ExactFixtureChildEntry -ParentHandle" in fixture
    assert "ReparseTag -eq 0" in fixture


def test_fixture_outer_ledger_preserves_primary_cleanup_and_residual_evidence() -> None:
    source = _source()
    fixture = _function_body(source, "Invoke-NonPropagationFixture", "Get-FrozenR4ExecutionBundle")
    for object_name in (
        "fixture_root",
        "positive_protected_child",
        "positive_inheriting_child",
        "barrier_target",
        "negative_control_parent",
        "negative_inheriting_child",
    ):
        assert f"{object_name} = [ordered]@{{" in fixture
    for exact in (
        "attempted = $false",
        "completed = $false",
        "primary_error = $null",
        "cleanup_error = $null",
        "residual_state = $null",
        "$State.fixture = $Evidence",
        "$Evidence.primary_error = [ordered]@{",
        "$Evidence.cleanup_error = [ordered]@{",
        "$Evidence.residual_state = $Residual",
        "reports_fixture_entry",
        "fixture_root_children",
        "negative_parent_children",
    ):
        assert exact in source


def test_negative_control_uses_known_handle_bound_propagating_operation() -> None:
    source = _source()
    native_propagating = source[
        source.index("public static void SetFixturePropagatingDacl(") : source.index(
            "public static void SetDeleteDisposition("
        )
    ]
    fixture = _function_body(source, "Invoke-NonPropagationFixture", "Write-UInt64BigEndian")
    assert "SetSecurityInfo(" in native_propagating
    assert "SE_OBJECT_TYPE.SE_FILE_OBJECT" in native_propagating
    assert "DACL_SECURITY_INFORMATION | UNPROTECTED_DACL_SECURITY_INFORMATION" in native_propagating
    assert "IntPtr.Zero" in native_propagating
    assert "SetNamedSecurityInfo" not in source
    assert "SetFixturePropagatingDacl(" in fixture
    assert (
        "SetFixtureDacl("
        not in fixture[fixture.index("$NegativeAfter =") - 500 : fixture.index("$NegativeAfter =")]
    )
    retained = fixture.index("Retained negative parent cleanup identity")
    propagate = fixture.index("SetFixturePropagatingDacl(")
    compare = fixture.index("$NegativeAfter = Get-FixtureNativeState $NegativeChild")
    assert retained < propagate < compare


def test_fixture_cleanup_is_identity_gated_leaf_first_and_non_recursive() -> None:
    source = _source()
    gate = _function_body(
        source,
        "Assert-ExactFixtureTreeForCleanup",
        "Remove-ExactFixtureDirectoryNonRecursive",
    )
    remove_one = _function_body(
        source,
        "Remove-ExactFixtureDirectoryNonRecursive",
        "Remove-ExactFixtureTreeLeafFirst",
    )
    cleanup = _function_body(
        source, "Remove-ExactFixtureTreeLeafFirst", "Invoke-NonPropagationFixture"
    )
    assert "The fixture identity ledger is incomplete; cleanup is forbidden." in gate
    assert "The fixture root contains an unexpected or missing entry" in gate
    assert "negative-control parent contains an unexpected or missing entry" in gate
    assert "A fixture leaf directory is nonempty; cleanup is forbidden." in gate
    assert "Assert-FileIdentityEqual $FrozenIdentities[$Label].File" in gate
    assert "Assert-FixtureParentEntryIdentity" in gate
    assert "SetFixtureDacl(" in remove_one
    assert "SetDeleteDisposition($RetainedHandle)" in remove_one
    assert (
        "Fixture directory became nonempty immediately before retained-handle deletion."
        in remove_one
    )
    assert "[bool]$Current.IsDirectory" in remove_one
    assert "[UInt32]$Current.ReparseTag -eq 0" in remove_one
    assert cleanup.index("Assert-ExactFixtureTreeForCleanup") < cleanup.index(
        "Remove-ExactFixtureFile"
    )
    deletion_order = (
        "-Name 'barrier_target.bin'",
        "-Name 'inheriting_child'",
        "-Name 'negative_control_parent'",
        "-Name 'positive_inheriting_child'",
        "-Name 'positive_protected_child'",
        "-Name 'phase3b_r4_root_residue_fixture'",
    )
    positions = [cleanup.index(value) for value in deletion_order]
    assert positions == sorted(positions)
    assert "[IO.Directory]::Delete(" not in source
    assert "Set-FixtureDirectorySecurity" not in cleanup
    assert "Remove-Item" not in source
    assert "-Recurse" not in cleanup


def test_fixture_tracks_every_identity_before_retained_handle_cleanup() -> None:
    source = _source()
    fixture = _function_body(source, "Invoke-NonPropagationFixture", "Write-UInt64BigEndian")
    tracked_objects = (
        "fixture_root = Get-FixtureNativeState $RootHandle",
        "positive_protected_child = Get-FixtureNativeState $PositiveProtectedHandle",
        "positive_inheriting_child = Get-FixtureNativeState $PositiveInheritingHandle",
        "negative_control_parent = Get-FixtureNativeState $NegativeParentHandle",
        "negative_inheriting_child = Get-FixtureNativeState $NegativeChildHandle",
        "barrier_target = Get-FixtureNativeState $TargetHandle",
    )
    for tracked in tracked_objects:
        assert f"$FrozenIdentities.{tracked}" in fixture
    ready = fixture.index("$FixtureReadyForCleanup = $true")
    for label in (
        "Retained fixture root barrier identity",
        "Retained fixture target barrier identity",
        "Retained positive protected cleanup identity",
        "Retained positive inheriting cleanup identity",
        "Retained negative parent cleanup identity",
        "Retained negative child cleanup identity",
    ):
        assert fixture.index(label) < ready
    assert "-RootBarrierHandle $RootHandle" in fixture
    assert "-TargetBarrierHandle $TargetHandle" in fixture
    assert "-NegativeChildHandle $NegativeChildHandle" in fixture


def test_root_and_fixture_enumeration_is_native_nonrecursive_and_never_opens_children() -> None:
    source = _source()
    immediate = _function_body(source, "Get-ImmediateRootEntries", "Assert-RootEntrySet")
    fixture_children = _function_body(
        source, "Get-ExactFixtureChildren", "Assert-ExactFixtureTreeForCleanup"
    )
    assert "FileIdBothDirectoryInfo" in source
    assert "FileIdBothDirectoryRestartInfo" in source
    assert "EnumerateDirectory($RootHandle)" in immediate
    assert "OpenNoFollow" not in immediate
    assert "file_id = [string]$Evidence.FileIdHex" in immediate
    assert "EnumerateDirectory($Handle)" in fixture_children
    assert "EnumerateFileSystemEntries" not in source
    assert "namespace identity drifted" in source
    assert "OpenNoFollow($Path" not in immediate


def test_fixture_is_inseparable_and_precedes_every_live_storage_or_source_query() -> None:
    source = _source()
    run = source[source.index("function Invoke-IntegratedRun") : source.index("if ($DefineOnly)")]
    fixture = run.index("$Fixture = Invoke-NonPropagationFixture")
    storage = run.index("$BindingBefore = Resolve-ExactProvisionedBinding")
    handles = run.index("$script:RootHandle = [Mrie.Phase3BR4R.Native]::OpenNoFollow")
    source_scan = run.index("$SourceBefore = Get-SourceSnapshot")
    assert fixture < storage < handles < source_scan
    assert (
        "Invoke-NonPropagationFixture"
        not in source[
            source.index("if ($Mode -ceq 'Validate')") : source.index("$State = [ordered]@{")
        ]
    )


def test_root_share_claim_is_limited_to_second_handles_on_the_exact_object() -> None:
    source = _source()
    assert "share_barrier_claim = 'SECOND_HANDLE_TO_EXACT_ROOT_OR_TARGET_OBJECT_ONLY'" in source
    assert "path_based_child_creation_blocked_by_share_claim = $false" in source
    assert "path_based_child_creation_governed_by_post_dacl_accesscheck = $true" in source
    assert "TryCreateEmptyFile" not in source
    assert "TryCreateAndRemoveDirectory" not in source
    assert source.index("share_barriers_proved = $true") < source.index(
        "SetRootPreventionDacl($RootHandle"
    )
    assert "HasCurrentAccess($script:RootHandle, [UInt32]0x00000002)" in source
    assert "HasCurrentAccess($script:RootHandle, [UInt32]0x00000004)" in source
    assert "HasCurrentAccess($script:RootHandle, [UInt32]0x00000040)" in source
    assert "root_delete_child_share_conflict_not_claimed = $true" in source


def test_candidate_and_marker_restrictive_handles_survive_both_source_scans() -> None:
    source = _source()
    run = source[source.index("function Invoke-IntegratedRun") : source.index("if ($DefineOnly)")]
    assert (
        "OpenRelativeNoFollow($script:RootHandle, $CandidateName, "
        "$MetadataDesiredAccess, $RestrictiveShareMode, $true)"
    ) in run
    assert (
        "OpenRelativeNoFollow($script:CandidateHandle, $MarkerName, "
        "$MetadataDesiredAccess, $RestrictiveShareMode, $false)"
    ) in run
    first_scan = run.index("$SourceBefore = Get-SourceSnapshot")
    second_scan = run.index("$SourceAfter = Get-SourceSnapshot")
    candidate_close = run.index("$script:CandidateHandle.Dispose()")
    marker_close = run.index("$script:MarkerHandle.Dispose()")
    assert first_scan < second_scan < candidate_close
    assert first_scan < second_scan < marker_close
    assert (
        "TryOpenRelativeErrorCode($script:RootHandle, $CandidateName, [UInt32]0x00000002"
    ) in run
    assert (
        "TryOpenRelativeErrorCode($script:RootHandle, $CandidateName, [UInt32]0x00000004"
    ) in run
    assert ("TryOpenRelativeErrorCode($script:RootHandle, $TargetName, [UInt32]0x00000002") in run
    assert ("TryOpenRelativeErrorCode($script:RootHandle, $TargetName, [UInt32]0x00010000") in run
    assert (
        "TryOpenRelativeErrorCode($script:CandidateHandle, $MarkerName, [UInt32]0x00000002"
    ) in run
    assert (
        "TryOpenRelativeErrorCode($script:CandidateHandle, $MarkerName, [UInt32]0x00010000"
    ) in run


def test_live_child_opens_are_retained_relative_and_identity_reconciled() -> None:
    source = _source()
    native = NATIVE_SOURCE.read_text(encoding="utf-8")
    run = source[source.index("function Invoke-IntegratedRun") : source.index("if ($DefineOnly)")]

    for forbidden in (
        "OpenNoFollow($TargetPath",
        "OpenNoFollow($CandidatePath",
        "OpenNoFollow($MarkerPath",
        "TryOpenErrorCode($TargetPath",
        "TryOpenErrorCode($CandidatePath",
        "TryOpenErrorCode($MarkerPath",
    ):
        assert forbidden not in run

    assert "public static int TryOpenRelativeErrorCode(" in native
    assert '"TryOpenRelativeErrorCode"' in native
    assert "return NtOpenOrCreateRelativeNoFollow(" in native
    assert "0x00200000 | FILE_SYNCHRONOUS_IO_NONALERT" in native
    assert "ValidateRelativeName(name);" in native

    for exact in (
        "Assert-FileIdentityEqual $CandidateFileBefore $CandidateMetadataFileBefore",
        "$CandidateParentEntryBefore[0].file_id -ceq "
        "[string]$CandidateMetadataFileBefore.FileIdHex",
        "$CandidateParentEntryBefore[0].reparse_tag -ceq '0x00000000'",
        "Assert-FileIdentityEqual $CandidateMetadataFileBefore $CandidateMetadataFileAfter",
        "$CandidateParentEntryAfter[0].file_id -ceq [string]$CandidateMetadataFileAfter.FileIdHex",
        "$CandidateParentEntryAfter[0].reparse_tag -ceq '0x00000000'",
    ):
        assert exact in run


def test_retained_relative_open_resists_ancestor_substitution_and_exposes_reparse() -> None:
    reports = ROOT / "reports"
    with tempfile.TemporaryDirectory(prefix="phase3b_r4_relative_probe_", dir=reports) as temporary:
        test_root = Path(temporary)
        anchor = test_root / "anchor"
        anchor.mkdir()
        (anchor / "probe.bin").write_bytes(b"original")
        reparse_target = test_root / "reparse_target"
        reparse_target.mkdir()

        evidence = _retained_relative_substitution_and_reparse_contract(test_root)

    assert evidence["relative_error"] == 0
    assert evidence["original_file_id"] == evidence["retained_file_id"]
    assert evidence["retained_file_id"] != evidence["lexical_file_id"]
    assert str(evidence["retained_final_path"]).lower().endswith("\\moved\\probe.bin")
    assert evidence["traversal_rejected"] is True
    assert evidence["reparse_tag"] != 0
    assert evidence["target_reparse_tag"] == 0
    assert evidence["reparse_file_id"] != evidence["target_file_id"]


def test_source_selectors_tokens_services_and_restart_manager_are_narrow() -> None:
    source = _source()
    source_scan = _function_body(source, "Get-SourceSnapshot", "Assert-SourceSnapshotReady")
    for exact in (
        "'Dropbox.exe'",
        "'DropboxUpdate.exe'",
        "'DropboxInstaller.exe'",
        "'DropboxService.exe'",
        "'DbxSvc.exe'",
        "@('dbxsvc', 'DropboxUpdate', 'DropboxUpdater')",
        "TokenElevationType",
        "TokenIntegrityLevel",
        "AdministratorsDenyOnly",
        "RelevantPrivileges",
        "LogonLuid",
        "ProcessCreationTime",
        "GetRestartManagerProcesses",
        "SCOPED_HANDLE_PROCESS_OUTSIDE_FROZEN_SELECTORS",
        "SCOPED_HANDLE_NATIVE_RECONCILIATION_UNAVAILABLE",
        "ENABLED_SERVICE_ACCOUNT_NOT_GOVERNED_BY_PREVENTION",
        "TokenMandatoryPolicy",
        "mandatory_policy",
    ):
        assert exact in source
    assert "Name = '$EscapedName'" in source
    assert "Name = '$EscapedServiceName'" in source
    for forbidden in (
        "CommandLine",
        "EnvironmentVariables",
        'Win32_Process -Filter "Name LIKE',
        "*Dropbox*",
        "[Security.Principal.NTAccount]",
        ".Translate(",
    ):
        assert forbidden not in source_scan
    assert "GetRestartManagerProcesses(@($TargetPath, $MarkerPath))" in source
    assert "$ExpectedVolumeUniqueId, $CandidatePath, $TargetPath" not in source


def test_every_service_state_except_exact_stopped_requires_full_inspection() -> None:
    source = _source()
    source_scan = _function_body(source, "Get-SourceSnapshot", "Assert-SourceSnapshotReady")
    assert "$ServiceActive = [string]$Service.State -cne 'Stopped'" in source_scan
    assert "if ($ServiceActive)" in source_scan
    assert "ACTIVE_SERVICE_PID_INVALID" in source_scan
    assert "ACTIVE_SERVICE_TOKEN_NOT_GOVERNED" in source_scan
    assert "InspectProcessToken($ServicePid)" in source_scan
    assert "InspectProcessMutationHandles(" in source_scan
    assert "SERVICE_HANDLE_SNAPSHOT_UNAVAILABLE" in source_scan
    assert "STOPPED_SERVICE_PID_NOT_ZERO" in source_scan
    assert "active = [bool]$ServiceActive" in source_scan
    assert "Where-Object { [bool]$_.active }" in source_scan
    assert "State -ceq 'Running'" not in source_scan


def test_per_selected_pid_native_handle_proof_is_bounded_exact_and_non_vacuous() -> None:
    source = _source()
    fixture = _function_body(source, "Invoke-NonPropagationFixture", "Write-UInt64BigEndian")
    source_scan = _function_body(source, "Get-SourceSnapshot", "Assert-SourceSnapshotReady")
    for exact in (
        "PROCESS_HANDLE_INFORMATION = 51",
        "NtQueryInformationProcess(",
        "PROCESS_HANDLE_SNAPSHOT_INFORMATION_HEADER",
        "PROCESS_HANDLE_TABLE_ENTRY_INFO",
        "MAX_PROCESS_HANDLE_SNAPSHOT_BYTES = 16777216",
        "MUTATION_CAPABLE_FILE_ACCESS = 0x530D0156",
        "PROCESS_DUP_HANDLE",
        "DuplicateHandle(",
        "GetCurrentProcessFileObjectTypeIndex",
        "entry.ObjectTypeIndex != fileObjectTypeIndex",
        "FILE_ID_INFO id = QueryStruct<FILE_ID_INFO>",
    ):
        assert exact in source
    assert "NtQuerySystemInformation" not in source
    assert "ObjectNameInformation" not in source
    assert "unrelated_handle_names_or_paths_emitted = $false" in source
    assert "InspectProcessMutationHandles(" in source_scan
    assert "MUTATION_CAPABLE_PROTECTED_HANDLE" in source_scan
    assert "PROCESS_HANDLE_SNAPSHOT_INCOMPLETE" in source_scan
    assert "mutation_capable_source_handle_count = [int]$MutationCapableHandleCount" in source_scan
    assert "unknown_or_uninspectable_source_handle_count = [int]$UnknownHandleCount" in source_scan
    assert "GetCurrentProcessFileObjectTypeIndex(" in fixture
    assert "per_pid_handle_inspector_proved = $true" in fixture
    assert "MatchingHandles).Count -eq 2" in fixture
    assert "MutationAccess -eq [UInt32]0x00050006" in fixture
    assert "MutationAccess -eq [UInt32]0x00010000" in fixture
    assert fixture.index("per_pid_handle_inspector_proved = $true") < fixture.index(
        "$FixtureReadyForCleanup = $true"
    )


def test_file_type_corroboration_clears_and_checks_last_error_after_file_index_filter() -> None:
    source = _source()
    inspector_start = source.index(
        "public static ProcessHandleSnapshotEvidence InspectProcessMutationHandles"
    )
    inspector_end = source.index("public static RestartManagerEvidence[]", inspector_start)
    inspector = source[inspector_start:inspector_end]
    object_filter = inspector.index("entry.ObjectTypeIndex != fileObjectTypeIndex")
    clear_error = inspector.index("SetLastError(0)")
    get_type = inspector.index("GetFileType(duplicate)")
    check_error = inspector.index("fileType == 0 && fileTypeError != 0")
    assert object_filter < clear_error < get_type < check_error
    assert 'Stage = "GET_FILE_TYPE"' in inspector


def test_reconciliation_hash_excludes_unrelated_handle_churn_diagnostics() -> None:
    source = _source()
    source_scan = _function_body(source, "Get-SourceSnapshot", "Assert-SourceSnapshotReady")
    fingerprint = source_scan[source_scan.index("$FingerprintObject = [ordered]@{") :]
    assert "processes = $ProcessReconciliation" in fingerprint
    assert "services = $ServiceReconciliation" in fingerprint
    for excluded in (
        "snapshot_handle_count",
        "mutation_access_candidate_count",
        "duplicated_candidate_count",
        "non_disk_candidate_count",
    ):
        assert excluded not in fingerprint
    assert "exact_mutation_handle_matches" in source_scan
    assert "handle_inspection_failures" in source_scan


def test_source_scan_drift_stops_after_dacl_and_before_delete() -> None:
    source = _source()
    run = source[source.index("function Invoke-IntegratedRun") : source.index("if ($DefineOnly)")]
    first_scan = run.index("$SourceBefore = Get-SourceSnapshot")
    dacl_ledger = run.index("$State.mutation_attempts.Add('SET_EXACT_ROOT_DACL')")
    dacl_call = run.index("SetRootPreventionDacl($script:RootHandle")
    second_scan = run.index("$SourceAfter = Get-SourceSnapshot")
    compare = run.index("Assert-SourceSnapshotsEqual $SourceBefore $SourceAfter")
    delete_ledger = run.index("$State.mutation_attempts.Add('DELETE_EXACT_RETAINED_TARGET')")
    delete_call = run.index("SetDeleteDisposition($script:TargetHandle)")
    assert (
        first_scan < dacl_ledger < dacl_call < second_scan < compare < delete_ledger < delete_call
    )
    assert "PARTIAL_MUTATION_REQUIRES_REVIEW" in source
    assert "MUTATION_RESULT_UNKNOWN_REQUIRES_REVIEW" in source
    attempted = run.index("$State.dacl_mutation_attempted = $true")
    completed = run.index("$State.dacl_mutation_completed = $true")
    assert attempted < dacl_ledger < dacl_call < completed
    assert "STOPPED_FAIL_CLOSED_BEFORE_LIVE_MUTATION" in source


def test_exact_postchecks_precede_handle_close_and_conditional_fresh_r4() -> None:
    source = _source()
    run = source[source.index("function Invoke-IntegratedRun") : source.index("if ($DefineOnly)")]
    deletion = run.index("SetDeleteDisposition($script:TargetHandle)")
    absent = run.index("$TargetEntryCountAfterDelete -eq 0", deletion)
    root_set = run.index("-Entries $RootEntriesAfter", absent)
    access = run.index("The postcheck token can create a top-level file.")
    held = run.index("$State.restrictive_root_barrier_held_through_postcheck = $true")
    marker_close = run.index("$script:MarkerHandle.Dispose()")
    candidate_close = run.index("$script:CandidateHandle.Dispose()")
    root_close = run.index("$script:RootHandle.Dispose()")
    zero_handles = run.index("$ControllerDestinationHandleCount -eq 0")
    audit = run.index("Invoke-FrozenConditionalR4Audit")
    assert (
        deletion
        < absent
        < root_set
        < access
        < held
        < marker_close
        < candidate_close
        < root_close
        < zero_handles
        < audit
    )
    assert "controller_destination_handles_closed_before_r4 = $true" in run
    assert "controller_destination_handle_count_before_r4" in run


def test_audit_is_one_read_hash_verified_in_memory_and_not_path_executed() -> None:
    source = _source()
    exact_reader = _function_body(source, "Read-FrozenProjectLeaf", "Get-FrozenR4ExecutionBundle")
    prebind = _function_body(source, "Get-FrozenR4ExecutionBundle", "Write-UInt64BigEndian")
    audit = _function_body(source, "Invoke-FrozenConditionalR4Audit", "Invoke-IntegratedRun")
    for path_read in (
        "[IO.File]::ReadAllBytes($FrozenR4AuditPath)",
        "[IO.File]::ReadAllBytes($FrozenR4StorageHelperPath)",
        "[IO.File]::ReadAllBytes($FrozenR4NativePath)",
    ):
        assert path_read not in source
    assert prebind.count("Read-FrozenProjectLeaf `") == 3
    assert "OpenRelativeNoFollow(" in exact_reader
    assert "$RestrictiveShareMode" in exact_reader
    assert exact_reader.count("::ReadExactBytes(") == 1
    assert "Assert-RetainedProjectChildBinding" in exact_reader
    assert "Assert-FileIdentityEqual $Before $After" in exact_reader
    assert "$Hash = ConvertTo-UpperSha256 $Bytes" in exact_reader
    assert "AuditEvidence = $Audit.Evidence" in prebind
    assert "HelperEvidence = $Helper.Evidence" in prebind
    assert "R4NativeEvidence = $R4Native.Evidence" in prebind
    assert "ReadAllBytes" not in audit
    assert "$InputStream.Write($AuditBytes, 0, $AuditBytes.Length)" in audit
    assert "$InputStream.Write($HelperBytes, 0, $HelperBytes.Length)" in audit
    assert "$InputStream.Write($R4NativeBytes, 0, $R4NativeBytes.Length)" in audit
    assert "$InputStream.Write($EnvelopeBytes, 0, $EnvelopeBytes.Length)" in audit
    assert "python.exe" not in source.lower()
    assert "$StartInfo.FileName = $ExpectedWindowsPowerShellPath" in audit
    assert "-NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -EncodedCommand" in audit
    assert "[ScriptBlock]::Create($AuditText)" in audit
    assert "-ExecutedAuditBytes $AuditBytes" in audit
    assert "-StorageHelperBytes $HelperBytes" in audit
    assert "-NativeAssemblyBytes $NativeBytes" in audit
    assert "-ControllerEnvelopeBytes $EnvelopeBytes" in audit
    assert "audit_source_path = $FrozenR4AuditPath" in audit
    assert "FileName = $FrozenR4AuditPath" not in audit
    assert "ArgumentList.Add($FrozenR4AuditPath" not in audit
    assert "fresh_r4 = Invoke-FrozenConditionalR4Audit" in source
    assert "$Child.WaitForExit()" in audit
    assert ".Kill()" not in audit
    assert "WaitForExit(300000)" not in audit


def test_r4_child_environment_is_cleared_and_rebuilt_from_reviewed_safe_names() -> None:
    source = _source()
    audit = _function_body(source, "Invoke-FrozenConditionalR4Audit", "Invoke-IntegratedRun")
    assert "$StartInfo.EnvironmentVariables.Clear()" in audit
    for name in (
        "SystemRoot",
        "WINDIR",
        "SystemDrive",
        "COMSPEC",
        "PATH",
        "PATHEXT",
        "PSModulePath",
    ):
        assert f"{name} =" in audit
    assert "$SystemRootValue = 'C:\\Windows'" in audit
    for forbidden in (
        "GetEnvironmentVariables(",
        "GetEnvironmentVariable(",
        "EnvironmentVariables =",
        "os.environ",
        "API_KEY",
        "TOKEN",
        "SECRET",
        "PASSWORD",
        "TEMP =",
        "TMP =",
    ):
        assert forbidden not in audit


def test_controller_envelope_matches_exact_fresh_r4_handoff_schema() -> None:
    source = _source()
    for key in (
        "controller_source_sha256",
        "controller_user_sid",
        "controller_authentication_id",
        "controller_integrity_rid",
        "controller_mandatory_policy",
        "controller_elevated",
        "controller_elevation_type",
        "controller_effective_admin",
        "controller_destination_handle_count",
        "audit_source_path",
        "audit_source_size",
        "storage_helper_size",
        "native_assembly_path",
        "native_assembly_sha256",
        "native_assembly_size",
        "fixture_nonpropagation_proved",
        "fixture_negative_control_detected",
        "fixture_share_barriers_proved",
        "final_reconciliation_complete",
        "mutation_capable_source_handle_count",
        "unknown_or_uninspectable_source_handle_count",
        "final_reconciliation_sha256",
        "restrictive_root_barrier_held_through_postcheck",
    ):
        assert f"{key} =" in source
    assert "mrie.phase3b.dropbox-remediation.r4-handoff.v1" in source
    assert "other_deletion = $false" in source
    assert "candidate_content_read = $false" in source
    assert "migration = $false" in source
    assert "cutover = $false" in source


def test_run_requires_exact_64_bit_windows_powershell_51_before_fixture() -> None:
    source = _source()
    host_gate = _function_body(source, "Assert-ExactExecutionHost", "Get-DiskSummary")
    run = source[source.index("function Invoke-IntegratedRun") : source.index("if ($DefineOnly)")]
    entry = source[source.index("$ExitCode = 0") :]
    assert (
        "$ExpectedWindowsPowerShellPath = 'C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe'"
        in source
    )
    assert "PSEdition -ceq 'Desktop'" in host_gate
    assert "PSVersion.Major -eq 5" in host_gate
    assert "PSVersion.Minor -eq 1" in host_gate
    assert "[Environment]::Is64BitProcess" in host_gate
    assert "[IntPtr]::Size -eq 8" in host_gate
    assert "MainModule.FileName" in host_gate
    assert entry.index("$State.execution_host = Assert-ExactExecutionHost") < entry.index(
        "$RuntimeResultPath ="
    )
    assert entry.index("$RuntimeResultPath =") < entry.index("$Disposition = Invoke-IntegratedRun")
    assert run.index("$null -ne $State.execution_host") < run.index(
        "$Fixture = Invoke-NonPropagationFixture"
    )


def test_trusted_system32_modules_and_exact_command_origins_precede_fixture() -> None:
    source = _source()
    trusted = _function_body(source, "Initialize-TrustedPowerShellRuntime", "Get-DiskSummary")
    run = source[source.index("function Invoke-IntegratedRun") : source.index("if ($DefineOnly)")]
    for exact in (
        "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\Modules",
        "Storage\\Storage.psd1",
        "CimCmdlets\\CimCmdlets.psd1",
        "PnpDevice\\PnpDevice.psd1",
    ):
        assert exact in source
    for exact in (
        "$env:PSModulePath = $TrustedModuleRoot",
        "$script:PSModuleAutoloadingPreference = 'None'",
        "Microsoft.PowerShell.Core\\Import-Module -Name $ManifestPath",
        "Microsoft.PowerShell.Core\\Get-Command -Name $QualifiedName",
        "Microsoft.PowerShell.Management\\Get-PSDrive",
    ):
        assert exact in trusted
    for command in (
        "Storage\\Get-Disk",
        "Storage\\Get-PhysicalDisk",
        "Storage\\Get-Partition",
        "Storage\\Get-Volume",
        "CimCmdlets\\Get-CimInstance",
        "PnpDevice\\Get-PnpDevice",
    ):
        assert command in source
    assert run.index("Initialize-TrustedPowerShellRuntime") < run.index(
        "$Fixture = Invoke-NonPropagationFixture"
    )


def test_r4_sources_and_runtime_are_prebound_before_fixture_and_live_mutation() -> None:
    source = _source()
    prebind = _function_body(source, "Get-FrozenR4ExecutionBundle", "Write-UInt64BigEndian")
    run = source[source.index("function Invoke-IntegratedRun") : source.index("if ($DefineOnly)")]
    assert "$MaxFrozenR4AuditBytes = [UInt64]1048576" in source
    assert "$MaxFrozenR4StorageHelperBytes = [UInt64]262144" in source
    assert "$MaxFrozenR4NativeBytes = [UInt64]524288" in source
    assert "$MaxFrozenR4EnvelopeBytes = [UInt64]65536" in source
    assert "RuntimeBarrierHandle" in prebind
    assert "OpenNoFollow(" in prebind
    assert "RestrictiveShareMode" in prebind
    assert "retained_before_fixture_and_live_mutation = $true" in run
    prebind_call = run.index("$ExecutionBundle = Get-FrozenR4ExecutionBundle")
    fixture_call = run.index("$Fixture = Invoke-NonPropagationFixture")
    live_binding = run.index("$BindingBefore = Resolve-ExactProvisionedBinding")
    assert prebind_call < fixture_call < live_binding


def test_powershell_r4_frames_and_mandatory_result_provenance_are_exact() -> None:
    source = _source()
    audit = _function_body(source, "Invoke-FrozenConditionalR4Audit", "Invoke-IntegratedRun")
    run = source[source.index("function Invoke-IntegratedRun") : source.index("if ($DefineOnly)")]
    assert audit.count("Write-UInt64BigEndian -Stream $InputStream") == 4
    assert "$AuditLength -gt 1048576" in audit
    assert "$HelperLength -gt 262144" in audit
    assert "$NativeLength -gt 524288" in audit
    assert "$EnvelopeLength -gt 65536" in audit
    assert "$Raw.ReadByte() -ne -1" in audit
    for exact in (
        "executedSourceSha256 = $FrozenR4AuditSha256",
        "storageHelperSha256 = $FrozenR4StorageHelperSha256",
        "nativeAssemblySha256 = $FrozenR4NativeSha256",
        "nativeAssemblyFullName = $FrozenR4NativeFullName",
        "nativeAssemblyModuleVersionId = $FrozenR4NativeModuleVersionId",
        "powerShellRuntime = 'Windows PowerShell 5.1 x64 / System32'",
        "controllerHandoffSha256 = (ConvertTo-UpperSha256 $EnvelopeBytes)",
        "executedSourceBytes = [UInt64]$FrozenR4AuditSize",
        "storageHelperBytes = [UInt64]$FrozenR4StorageHelperSize",
        "nativeAssemblyBytes = [UInt64]$FrozenR4NativeSize",
        "The fresh R4 child omitted mandatory scalar",
    ):
        assert exact in audit
    assert "if ($null -ne $AuditResult.PSObject.Properties['executedSourceSha256'])" not in audit
    assert "if ($null -ne $AuditResult.PSObject.Properties['storageHelperSha256'])" not in audit
    assert "controller_elevation_type" in audit
    assert "elevation_type = [string]$ControllerToken.ElevationType" in run


def test_no_network_process_control_elevation_or_broader_filesystem_actions() -> None:
    source = _source()
    commands = set(_powershell_ast()["commands"])
    assert not (
        commands
        & {
            "Invoke-WebRequest",
            "Invoke-RestMethod",
            "Start-BitsTransfer",
            "curl",
            "wget",
            "git",
            "Stop-Process",
            "Start-Process",
            "Restart-Service",
            "Stop-Service",
            "Start-Service",
            "Set-Service",
            "Suspend-Process",
            "Move-Item",
            "Rename-Item",
            "Copy-Item",
            "Remove-Item",
            "Start-Job",
        }
    )
    for forbidden in (
        "Verb = 'RunAs'",
        'Verb = "RunAs"',
        "runas.exe",
        "RegWrite",
        "Set-ItemProperty",
        "New-ScheduledTask",
    ):
        assert forbidden not in source


def test_controller_reserves_validates_and_emits_one_immutable_runtime_result() -> None:
    source = _source()
    reservation = _function_body(
        source, "New-RuntimeResultReservation", "Get-FrozenR4ExecutionBundle"
    )
    ast = _powershell_ast()
    commands = set(ast["commands"])
    assert not ({"Set-Content", "Out-File", "Export-Clixml", "Tee-Object"} & commands)
    assert "WriteAllText" not in source
    assert "WriteAllBytes" not in source
    assert source.count("$State | ConvertTo-Json -Depth 18 -Compress") == 1
    assert "[IO.File]::Exists($RuntimeResultPath)" not in source
    assert "[IO.Directory]::Exists($AuthoritativeRoot + '\\reports')" not in source
    assert "[IO.FileMode]::CreateNew" not in source
    assert "CreateRelativeNoFollow(" in reservation
    assert "The exact attempt-specific runtime-result entry already exists." in reservation
    assert "Assert-RetainedProjectChildBinding" in reservation
    assert "$RestrictiveShareMode" in reservation
    assert "runtime_result_absent_before_reservation = $true" in source
    assert "created_relative_to_retained_reports_parent = $true" in source
    assert "atomic_fail_if_exists = $true" in source
    assert "New-RuntimeResultReservation -Name $RuntimeResultName" in source
    assert "$RuntimeResultStream.Flush($true)" in source
    assert "$RuntimeResultStream.Length" in source
    assert "$RuntimeResultStream.Position = 0" in source
    assert "ConvertTo-UpperSha256 $PersistedResultBytes" in source
    assert "ConvertTo-UpperSha256 $FinalJsonBytes" in source
    assert "Assert-FileIdentityEqual $RuntimeResultCreatedEvidence" in source
    assert "Assert-RetainedProjectChildBinding -ParentHandle $RuntimeResultReportsHandle" in source
    assert (
        source.index("$RuntimeResultStream.Flush($true)")
        < source.index("ConvertTo-UpperSha256 $PersistedResultBytes")
        < source.index("[Console]::Out.WriteLine($FinalJson)")
    )
    assert "[Console]::Out.WriteLine($FinalJson)" in source


def test_scope_is_isolated_to_mrie_and_exact_fixture_cleanup() -> None:
    source = _source()
    assert "C:\\Projects\\Market Rotation Intelligence Engine" in source
    assert "C:\\Projects\\Scout" not in source
    assert "Acquisition Intelligence Platform" not in source
    assert "Remove-ExactFixtureTreeLeafFirst" in source
    assert "Remove-ExactFixtureDirectoryNonRecursive" in source
    assert "[IO.Directory]::Delete($AuthoritativeRoot" not in source
    assert "[IO.Directory]::Delete($ExpectedVolumeUniqueId" not in source
