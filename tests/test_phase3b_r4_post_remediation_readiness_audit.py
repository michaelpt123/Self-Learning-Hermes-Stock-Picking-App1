"""Offline/static tests for the PowerShell-only Phase 3B R4 audit package."""

from __future__ import annotations

import hashlib
import json
import os
import re
import struct
import subprocess
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "scripts" / "phase3b_r4_post_remediation_readiness_audit.ps1"
HELPER = ROOT / "scripts" / "phase3b_r4_storage_observation.ps1"
NATIVE_SOURCE = ROOT / "scripts" / "phase3b_r4_post_remediation_readiness_audit.cs"
NATIVE_DLL = ROOT / "scripts" / "phase3b_r4_post_remediation_readiness_audit.native.dll"
OBSOLETE_PYTHON_AUDIT = ROOT / "scripts" / "phase3b_r4_post_remediation_readiness_audit.py"
ENUMERATOR_FIXTURE = ROOT / "tests" / "fixtures" / "phase3b_r4_directory_enumerator"
NATIVE_PROBE = ROOT / "tests" / "fixtures" / "phase3b_r4_native_probe.ps1"
SYSTEM32_POWERSHELL = (
    Path(os.environ.get("SYSTEMROOT", r"C:\Windows"))
    / "System32"
    / "WindowsPowerShell"
    / "v1.0"
    / "powershell.exe"
)

MAX_AUDIT_BYTES = 1_048_576
MAX_HELPER_BYTES = 262_144
MAX_NATIVE_DLL_BYTES = 524_288
EXPECTED_NATIVE_FULL_NAME = (
    "phase3b_r4_post_remediation_readiness_audit.native, "
    "Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
)
EXPECTED_CHECK_IDS = {
    "R4-TOKEN-01",
    "R4-CONTROLLER-RECONCILIATION-01",
    "R4-TRUSTED-RUNTIME-01",
    "ROOT-VOLUME-DISK-01",
    "ROOT-VOLUME-PARTITIONS-01",
    "ROOT-VOLUME-01",
    "ROOT-VOLUME-CORROBORATION-01",
    "ROOT-VOLUME-STABILITY-01",
    "ROOT-IDENTITY-01",
    "ROOT-SHARE-BARRIER-01",
    "ROOT-ACL-01-R4",
    "ROOT-VOLUME-CHILDREN-01",
    "ROOT-VOLUME-CHILD-STABILITY-01",
    "ROOT-ALIAS-01",
    "ROOT-ALIAS-STABILITY-01",
    "ROOT-NONAUTH-01",
    "ROOT-STATE-01",
}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def _run_offline_mode(mode: str) -> tuple[dict[str, Any], subprocess.CompletedProcess[str]]:
    completed = subprocess.run(
        [
            str(SYSTEM32_POWERSHELL),
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(AUDIT),
            "-Mode",
            mode,
        ],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert completed.returncode == 0, completed.stderr or completed.stdout
    assert completed.stderr == ""
    lines = [line for line in completed.stdout.splitlines() if line.strip()]
    assert len(lines) == 1
    return json.loads(lines[0]), completed


def _run_native_probe(
    mode: str,
    *,
    fixture_path: Path | None = None,
    expected_names: str | None = None,
    timeout: int = 30,
) -> subprocess.CompletedProcess[str]:
    preserved_environment_names = (
        "SystemRoot",
        "WINDIR",
        "TEMP",
        "TMP",
        "PATH",
        "PATHEXT",
        "ComSpec",
        "PROCESSOR_ARCHITECTURE",
        "NUMBER_OF_PROCESSORS",
    )
    environment = {
        name: os.environ[name] for name in preserved_environment_names if name in os.environ
    }
    arguments = [
        str(SYSTEM32_POWERSHELL),
        "-NoLogo",
        "-NoProfile",
        "-NonInteractive",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        str(NATIVE_PROBE),
        "-Mode",
        mode,
        "-NativeDllPath",
        str(NATIVE_DLL),
    ]
    if fixture_path is not None:
        arguments.extend(["-FixturePath", str(fixture_path)])
    if expected_names is not None:
        arguments.extend(["-ExpectedNames", expected_names])
    return subprocess.run(
        arguments,
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
        env=environment,
        timeout=timeout,
    )


@pytest.fixture(scope="module")
def audit_text() -> str:
    return AUDIT.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def helper_text() -> str:
    return HELPER.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def native_text() -> str:
    return NATIVE_SOURCE.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def validation() -> dict[str, Any]:
    return _run_offline_mode("Validate")[0]


@pytest.fixture(scope="module")
def self_test() -> dict[str, Any]:
    return _run_offline_mode("SelfTest")[0]


def _function_body(source: str, name: str, next_name: str) -> str:
    start = source.index(f"function {name}")
    end = source.index(f"function {next_name}", start)
    return source[start:end]


def test_required_artifacts_replace_python_audit() -> None:
    assert AUDIT.is_file()
    assert HELPER.is_file()
    assert NATIVE_SOURCE.is_file()
    assert NATIVE_DLL.is_file()
    assert NATIVE_PROBE.is_file()
    assert ENUMERATOR_FIXTURE.is_dir()
    assert not OBSOLETE_PYTHON_AUDIT.exists()


def test_artifacts_fit_four_frame_caps() -> None:
    assert 0 < AUDIT.stat().st_size <= MAX_AUDIT_BYTES
    assert 0 < HELPER.stat().st_size <= MAX_HELPER_BYTES
    assert 0 < NATIVE_DLL.stat().st_size <= MAX_NATIVE_DLL_BYTES


def test_powershell_ast_parses_without_errors() -> None:
    scanner = r"""
$bad = @()
foreach ($path in @($env:MRIE_R4_AUDIT, $env:MRIE_R4_HELPER)) {
    $tokens = $null
    $errors = $null
    [void][Management.Automation.Language.Parser]::ParseFile(
        $path,
        [ref]$tokens,
        [ref]$errors
    )
    foreach ($errorRecord in @($errors)) {
        $bad += $path + ':' + $errorRecord.Message
    }
}
if ($bad.Count -ne 0) {
    $bad
    exit 1
}
"""
    environment = os.environ.copy()
    environment["MRIE_R4_AUDIT"] = str(AUDIT)
    environment["MRIE_R4_HELPER"] = str(HELPER)
    completed = subprocess.run(
        [
            str(SYSTEM32_POWERSHELL),
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            scanner,
        ],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
        env=environment,
        timeout=30,
    )
    assert completed.returncode == 0, completed.stderr or completed.stdout


def test_validate_is_offline_and_records_exact_assembly(validation: dict[str, Any]) -> None:
    assert validation["status"] == "PASS"
    assert validation["mode"] == "NON_MUTATING_VALIDATE"
    assert validation["powerShellRuntime"] == "Windows PowerShell 5.1 x64 / System32"
    assert validation["nativeAssemblySha256"] == _sha256(NATIVE_DLL)
    assert validation["nativeAssemblyBytes"] == NATIVE_DLL.stat().st_size
    assert validation["nativeAssemblyFullName"] == EXPECTED_NATIVE_FULL_NAME
    assert re.fullmatch(
        r"[A-F0-9]{8}(?:-[A-F0-9]{4}){3}-[A-F0-9]{12}",
        validation["nativeAssemblyModuleVersionId"],
    )
    assert validation["liveCompilation"] is False
    assert validation["threeIndependentMarkerReadsRequired"] is True
    assert validation["retainedCanonicalShareReadBarrierRequired"] is True
    assert validation["nativeAbi"] == {
        "pointerBits": 64,
        "fileStandardInfoSize": 24,
        "fileStandardDeletePendingOffset": 20,
        "fileStandardDirectoryOffset": 21,
        "fileIdBothFileNameOffset": 104,
        "directoryInformationClass": 37,
        "directoryQueryBufferBytes": 4096,
        "directoryEntryLimit": 1024,
        "directoryNoMoreFilesStatus": "80000006",
        "directoryBooleanMarshal": "U1",
        "nativeLibraries": [
            r"C:\Windows\System32\kernel32.dll",
            r"C:\Windows\System32\advapi32.dll",
            r"C:\Windows\System32\ntdll.dll",
            r"C:\Windows\System32\mpr.dll",
            r"C:\Windows\System32\rstrtmgr.dll",
        ],
    }
    assert validation["destinationWrite"] is False
    assert validation["network"] is False
    assert validation["uac"] is False


def test_self_test_exercises_regressions_without_host_query(
    self_test: dict[str, Any],
) -> None:
    assert self_test["status"] == "PASS"
    assert self_test["safeElevationTypes"] == [1, 3]
    assert self_test["safeElevationTypesExercised"] is True
    assert self_test["unsafeElevationTypeRejected"] is True
    assert self_test["controllerElevationMismatchRejected"] is True
    assert self_test["closeFailureRetainedUntilRetry"] is True
    assert self_test["sameLengthMarkerRewriteDetected"] is True
    assert self_test["threeReadStableSequenceAccepted"] is True
    assert self_test["markerAbaSequenceRejected"] is True
    assert self_test["directoryStatusClassificationPassed"] is True
    assert self_test["strictJsonDuplicateKeysRejected"] is True
    assert self_test["helperErrorEvidencePreservedBeforeRejection"] is True
    assert self_test["helperErrorReasonPreserved"] == "SYNTHETIC_HELPER_ERROR"
    assert self_test["nativeAssemblyLoadedFromRetainedBytes"] is True
    assert self_test["hostQuery"] is False
    assert self_test["destinationWrite"] is False


def test_live_audit_has_no_dynamic_compilation_or_python_dependency(
    audit_text: str,
) -> None:
    lowered = audit_text.casefold()
    assert "add-type" not in lowered
    assert "codedom" not in lowered
    assert "csc.exe" not in lowered
    assert "python.exe" not in lowered
    assert ".py'" not in lowered
    assert "[reflection.assembly]::load($assemblybytes)" in lowered
    assert "loadfrom(" not in lowered
    assert "loadfile(" not in lowered


def test_four_frame_parameter_contract_is_exact(audit_text: str) -> None:
    parameter_positions = [
        audit_text.index("[byte[]]$ExecutedAuditBytes"),
        audit_text.index("[byte[]]$StorageHelperBytes"),
        audit_text.index("[byte[]]$NativeAssemblyBytes"),
        audit_text.index("[byte[]]$ControllerEnvelopeBytes"),
    ]
    assert parameter_positions == sorted(parameter_positions)
    assert "$script:MaximumAuditBytes = [UInt64]1048576" in audit_text
    assert "$script:MaximumHelperBytes = [UInt64]262144" in audit_text
    assert "$script:MaximumNativeAssemblyBytes = [UInt64]524288" in audit_text
    assert "$script:MaximumEnvelopeBytes = [UInt64]65536" in audit_text


def test_controller_envelope_binds_all_four_inputs(audit_text: str) -> None:
    for field in (
        "audit_source_path",
        "audit_source_sha256",
        "audit_source_size",
        "storage_helper_sha256",
        "storage_helper_size",
        "native_assembly_path",
        "native_assembly_sha256",
        "native_assembly_size",
    ):
        assert f"'{field}'" in audit_text
    assert "CONTROLLER_ENVELOPE_NATIVE_ASSEMBLY_PATH_MISMATCH" in audit_text
    assert "CONTROLLER_ENVELOPE_NATIVE_ASSEMBLY_HASH_MISMATCH" in audit_text


def test_success_and_error_results_have_mandatory_provenance(audit_text: str) -> None:
    for field in (
        "executedSourceSha256",
        "storageHelperSha256",
        "nativeAssemblySha256",
        "executedSourceBytes",
        "storageHelperBytes",
        "nativeAssemblyBytes",
        "nativeAssemblyFullName",
        "nativeAssemblyModuleVersionId",
        "powerShellRuntime",
        "controllerHandoffSha256",
    ):
        assert audit_text.count(f"{field} =") >= 2


def test_conditional_run_never_reopens_source_or_assembly_paths(audit_text: str) -> None:
    offline = _function_body(
        audit_text,
        "Get-R4OfflineNativeAssemblyBytes",
        "Get-R4ValidationResult",
    )
    assert offline.index("if ($Mode -ceq 'ConditionalRun')") < offline.index("[IO.File]::Exists")
    conditional = _function_body(
        audit_text,
        "Invoke-R4ConditionalAudit",
        "Get-R4FailureDetails",
    )
    assert "[IO.File]::" not in conditional
    assert "Get-Content" not in conditional
    assert "ExpectedAuditPath" not in conditional
    assert "ExpectedHelperPath" not in conditional
    assert "ExpectedNativeAssemblyPath" not in conditional


def test_r4_query_order_is_frozen(audit_text: str) -> None:
    conditional = _function_body(
        audit_text,
        "Invoke-R4ConditionalAudit",
        "Get-R4FailureDetails",
    )
    anchors = [
        "Initialize-R4TrustedRuntime -AssemblyBytes $NativeAssemblyBytes",
        "$script:RuntimeLedger.stage = 'CONTROLLER_ENVELOPE'",
        "$tokenContext = Get-R4TokenContext",
        "$script:RuntimeLedger.stage = 'STORAGE_FIRST'",
        "$script:RuntimeLedger.stage = 'CANONICAL_FIRST'",
        "$script:RuntimeLedger.stage = 'ALIAS_PREFLIGHT_AND_FIRST'",
        "$script:RuntimeLedger.stage = 'MARKER_READ_FIRST'",
        "$script:RuntimeLedger.stage = 'CANONICAL_REOPEN_WHILE_FIRST_RETAINED'",
        "$script:RuntimeLedger.stage = 'MARKER_READ_SECOND'",
        "$script:RuntimeLedger.stage = 'FINAL_RECONCILIATION_WHILE_CHAINS_RETAINED'",
        "$script:RuntimeLedger.stage = 'CLOSE_ALL_CHAINS_AND_TOKEN'",
        "$script:RuntimeLedger.stage = 'STORAGE_SECOND'",
        "$script:RuntimeLedger.stage = 'ALIAS_FINAL'",
        "$script:RuntimeLedger.stage = 'SCOPED_RESTART_MANAGER'",
    ]
    positions = [conditional.index(anchor) for anchor in anchors]
    assert positions == sorted(positions)


def test_marker_is_read_three_times_with_retained_ancestor_barrier(
    audit_text: str,
) -> None:
    conditional = _function_body(
        audit_text,
        "Invoke-R4ConditionalAudit",
        "Get-R4FailureDetails",
    )
    assert conditional.count("Read-R4Marker -Chain") == 3
    assert conditional.index("$markerFirst = Read-R4Marker") < conditional.index(
        "$reopenedChain = Open-R4Chain"
    )
    assert conditional.index("$markerThird = Read-R4Marker") < conditional.index(
        "Close-R4AllHandles -DestinationOnly"
    )
    assert "retainedCanonicalShareBarrierHeldThroughThirdRead = $true" in conditional
    marker = _function_body(
        audit_text,
        "ConvertTo-R4MarkerEvidence",
        "Test-R4MarkerEvidence",
    )
    assert marker.count("[Convert]::ToBase64String([byte[]]") == 3
    assert marker.count("readThroughIdentityReconciledNoFollowHandle") >= 3
    assert "[Parameter(Mandatory)]$ThirdRead" in marker
    assert "exactBytesEqual" in marker


def test_every_destination_open_is_share_read_only(audit_text: str, native_text: str) -> None:
    open_chain = _function_body(audit_text, "Open-R4Chain", "Get-R4ChildSnapshot")
    assert "[UInt32]$shareMode = $script:FileShareRead" in open_chain
    assert open_chain.count("$shareMode") >= 10
    assert "$script:FileShareRead = [UInt32]0x00000001" in audit_text
    assert "public static IntPtr OpenDirect(" in native_text
    assert "uint shareAccess" in native_text
    assert "access |= SYNCHRONIZE;" in native_text
    assert "FILE_SYNCHRONOUS_IO_NONALERT" in native_text


def test_close_ledger_retries_and_never_clears_failed_records(audit_text: str) -> None:
    close_all = _function_body(
        audit_text,
        "Close-R4AllHandles",
        "Get-R4TokenContext",
    )
    assert close_all.count("foreach ($record in $records)") == 2
    assert "ONE_OR_MORE_AUDIT_HANDLES_FAILED_TO_CLOSE" in close_all
    assert "$Record.closed = $true" in audit_text
    assert "$Record.handle = [IntPtr]::Zero" in audit_text
    assert ".Clear()" not in close_all


def test_token_observation_precedes_gate_and_accepts_only_types_1_or_3(
    audit_text: str,
) -> None:
    token_observation = _function_body(
        audit_text,
        "Get-R4TokenContext",
        "Assert-R4TokenGate",
    )
    assert token_observation.index("$script:PartialEvidence.token = $record") < (
        token_observation.index("TOKEN_PRIVILEGE_OBSERVATION_INVALID")
    )
    gate = _function_body(
        audit_text,
        "Assert-R4TokenGate",
        "Copy-R4ByteRange",
    )
    assert "[int]$record.elevationType -in @(1, 3)" in gate
    assert ("[int]$Controller['controller_elevation_type'] -eq [int]$record.elevationType") in gate


def test_helper_error_is_saved_before_adjudication(audit_text: str) -> None:
    wrapper = _function_body(
        audit_text,
        "Invoke-R4StorageHelper",
        "Test-R4ScalarArrayEqual",
    )
    saved = wrapper.index("$script:PartialEvidence[$EvidenceSlot] = $record")
    assert saved < wrapper.index("STORAGE_HELPER_SCHEMA_INVALID")
    assert saved < wrapper.index("STORAGE_HELPER_GATE_ECHO_MISMATCH")
    assert saved < wrapper.index("if ([string]$record.status -ceq 'ERROR')")


def test_all_required_r4_check_ids_are_present(audit_text: str) -> None:
    for check_id in EXPECTED_CHECK_IDS:
        assert f"'{check_id}'" in audit_text


def test_alias_namespace_barrier_precedes_any_alias_path_open(audit_text: str) -> None:
    conditional = _function_body(
        audit_text,
        "Invoke-R4ConditionalAudit",
        "Get-R4FailureDetails",
    )
    assert conditional.index("$aliasesFirst = Get-R4AliasObservation") < conditional.index(
        "$aliasChain = Open-R4Chain"
    )
    open_chain = _function_body(audit_text, "Open-R4Chain", "Get-R4ChildSnapshot")
    assert open_chain.index("Test-R4AliasObservationMatches") < open_chain.index("::OpenDirect(")


def test_native_dll_imports_are_absolute_system32_origins(native_text: str) -> None:
    expected_origins = {
        "Kernel32": r"C:\Windows\System32\kernel32.dll",
        "Advapi32": r"C:\Windows\System32\advapi32.dll",
        "Ntdll": r"C:\Windows\System32\ntdll.dll",
        "Mpr": r"C:\Windows\System32\mpr.dll",
        "RestartManager": r"C:\Windows\System32\rstrtmgr.dll",
    }
    for constant, path in expected_origins.items():
        assert f'private const string {constant} = @"{path}";' in native_text
    imported_constants = set(re.findall(r"\[DllImport\((\w+)", native_text))
    assert imported_constants == set(expected_origins)


def test_native_surface_has_no_filesystem_or_security_mutators(native_text: str) -> None:
    forbidden = (
        "DeleteFile",
        "RemoveDirectory",
        "MoveFile",
        "CopyFile",
        "CreateDirectory",
        "SetFileInformation",
        "SetFileSecurity",
        "SetSecurityInfo",
        "AdjustTokenPrivileges",
        "DeviceIoControl",
        "WriteFile",
        "FormatVolume",
    )
    for symbol in forbidden:
        assert symbol not in native_text


def test_native_abi_is_explicit_and_correct(native_text: str) -> None:
    required = (
        "AssertSize(typeof(FILE_ID_INFO), 24);",
        'AssertOffset(typeof(FILE_ID_INFO), "FileId", 8);',
        "AssertSize(typeof(FILE_STANDARD_INFO), 24);",
        'AssertOffset(typeof(FILE_STANDARD_INFO), "DeletePending", 20);',
        'AssertOffset(typeof(FILE_STANDARD_INFO), "Directory", 21);',
        "AssertSize(typeof(UNICODE_STRING), 16);",
        'AssertOffset(typeof(UNICODE_STRING), "Buffer", 8);',
        "AssertSize(typeof(OBJECT_ATTRIBUTES), 48);",
        "AssertSize(typeof(IO_STATUS_BLOCK), 16);",
        "AssertSize(typeof(SID_AND_ATTRIBUTES), 16);",
        "AssertSize(typeof(TOKEN_STATISTICS), 56);",
        "private const int DIRECTORY_RECORD_FILE_NAME_OFFSET = 104;",
        "private const int DIRECTORY_QUERY_BUFFER_SIZE = 4096;",
        "private const int STATUS_NO_MORE_FILES = unchecked((int)0x80000006);",
        "FileIdBothDirectoryInformation = 37",
        "private static extern int NtQueryDirectoryFile(",
        "[MarshalAs(UnmanagedType.U1)] bool returnSingleEntry",
        "[MarshalAs(UnmanagedType.U1)] bool restartScan",
        "public static DirectoryEntryObservation[] EnumerateDirectory(IntPtr handle)",
        "long allocationSize = Marshal.ReadInt64(buffer, 48);",
        "uint eaSize = unchecked((uint)Marshal.ReadInt32(buffer, 64));",
    )
    for declaration in required:
        assert declaration in native_text
    assert "public byte DeletePending;" in native_text
    assert "public byte Directory;" in native_text
    assert "FileIdBothDirectoryInfo =" not in native_text
    assert "FileIdBothDirectoryRestartInfo =" not in native_text


def test_native_dll_is_x64_pe() -> None:
    binary = NATIVE_DLL.read_bytes()
    assert binary[:2] == b"MZ"
    pe_offset = struct.unpack_from("<I", binary, 0x3C)[0]
    assert binary[pe_offset : pe_offset + 4] == b"PE\0\0"
    machine = struct.unpack_from("<H", binary, pe_offset + 4)[0]
    assert machine == 0x8664


def test_ntquery_directory_status_and_record_bounds_are_fail_closed() -> None:
    completed = _run_native_probe("Bounds")
    assert completed.returncode == 0, completed.stderr or completed.stdout
    assert completed.stderr == ""
    assert completed.stdout.strip() == "PASS"


def test_ntquery_directory_enumerator_survives_repeated_isolated_processes() -> None:
    expected = "alpha.txt,beta.txt,child"
    assert ENUMERATOR_FIXTURE.is_dir()
    assert sorted(path.name for path in ENUMERATOR_FIXTURE.iterdir()) == [
        "alpha.txt",
        "beta.txt",
        "child",
    ]
    for _ in range(20):
        completed = _run_native_probe(
            "Enumerate",
            fixture_path=ENUMERATOR_FIXTURE,
            expected_names=expected,
        )
        assert completed.returncode == 0, completed.stderr or completed.stdout
        assert completed.stderr == ""
        assert completed.stdout.strip() == "PASS"


def test_share_read_barrier_rejects_write_delete_and_survives_three_reads() -> None:
    fixture_file = ENUMERATOR_FIXTURE / "alpha.txt"
    before = fixture_file.read_bytes()
    completed = _run_native_probe(
        "ShareBarrier",
        fixture_path=fixture_file,
    )
    assert completed.returncode == 0, completed.stderr or completed.stdout
    assert completed.stderr == ""
    assert completed.stdout.strip() == "PASS"
    assert fixture_file.read_bytes() == before


def test_helper_is_in_memory_return_only(helper_text: str) -> None:
    assert "[Collections.IDictionary]$InvocationGate" in helper_text
    assert (
        "Assert-Exact ([string]::IsNullOrEmpty([string]$PSCommandPath)) "
        "'INVOCATION_GATE_DIRECT_FILE_EXECUTION_REJECTED'"
    ) in helper_text
    assert "ConvertTo-Json" not in helper_text
    assert re.search(r"(?im)^\s*exit(?:\s|$)", helper_text) is None
    assert "$ExpectedPowerShellExe = $ExpectedPowerShellHome + '\\powershell.exe'" in helper_text
    assert "[Diagnostics.Process]::GetCurrentProcess().MainModule.FileName" in helper_text
    assert "POWERSHELL_PROCESS_PATH_DRIFT" in helper_text
    assert "POWERSHELL_LANGUAGE_MODE_DRIFT" in helper_text


def test_helper_uses_only_exact_read_only_storage_commands(helper_text: str) -> None:
    expected = {
        "Storage\\Get-Disk",
        "Storage\\Get-Partition",
        "Storage\\Get-Volume",
        "Storage\\Get-PhysicalDisk",
        "Storage\\Get-StoragePool",
        "Storage\\Get-VirtualDisk",
        "PnpDevice\\Get-PnpDevice",
        "CimCmdlets\\Get-CimInstance",
    }
    for command in expected:
        assert command in helper_text
    forbidden = (
        "Initialize-Disk",
        "Set-Disk",
        "Clear-Disk",
        "New-Partition",
        "Remove-Partition",
        "Format-Volume",
        "Set-Partition",
        "Remove-Item",
        "Get-Content",
        "Invoke-WebRequest",
        "Invoke-RestMethod",
        "Start-Process",
    )
    for command in forbidden:
        assert command not in helper_text


def test_helper_records_scope_false_in_success_and_error(helper_text: str) -> None:
    for field in (
        "marker_content_read",
        "destination_namespace_enumeration",
        "recursive_enumeration",
        "mutation",
        "network",
        "uac",
        "privilege_enablement",
    ):
        assert helper_text.count(f"{field} = $false") == 2


def test_exact_device_and_volume_are_frozen_in_audit_and_helper(
    audit_text: str,
    helper_text: str,
) -> None:
    identities = (
        "Samsung SSD 990 PRO 1TB",
        "8B2QJXD7",
        "0025_3845_6141_9547.",
        "eui.0025384561419547",
        "{95efed31-6b17-4f6c-b270-d16290a97db1}",
        "{73d9852e-d279-4337-8375-6da66d762103}",
        "MRIE_SECURE",
    )
    for identity in identities:
        assert identity in audit_text
        assert identity in helper_text


def test_source_and_binary_hashes_are_well_formed() -> None:
    for path in (AUDIT, HELPER, NATIVE_SOURCE, NATIVE_DLL):
        assert re.fullmatch(r"[A-F0-9]{64}", _sha256(path))
