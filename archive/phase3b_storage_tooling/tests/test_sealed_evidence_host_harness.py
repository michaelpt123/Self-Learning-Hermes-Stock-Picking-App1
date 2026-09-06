"""Non-mutating contract tests for the ADR 0010 synthetic Windows harness."""

from __future__ import annotations

import ctypes
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import cast

import pytest

ROOT = Path(__file__).resolve().parents[1]
V1 = ROOT / "scripts/prototypes/phase3b_vhdx_host_prototype.ps1"
V2 = ROOT / "scripts/prototypes/phase3b_vhdx_host_recovery_prototype.ps1"
V1_SHA256 = "E7208980BB9D701CABECD1642C7979D7850A5BD433E34412619D7BA7AE1E0BBE"


def _run_mode(mode: str) -> dict[str, object]:
    pwsh = shutil.which("pwsh")
    if pwsh is None:
        pytest.skip("PowerShell 7 is unavailable")
    completed = subprocess.run(
        [
            pwsh,
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(V2),
            "-Mode",
            mode,
        ],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8-sig",
        timeout=30,
    )
    assert completed.returncode == 0, completed.stderr
    parsed: object = json.loads(completed.stdout)
    assert isinstance(parsed, dict)
    return cast(dict[str, object], parsed)


def test_consumed_v1_harness_remains_byte_for_byte_unchanged() -> None:
    assert hashlib.sha256(V1.read_bytes()).hexdigest().upper() == V1_SHA256


def test_v2_validate_mode_is_non_mutating_and_exactly_scoped() -> None:
    result = _run_mode("Validate")
    assert result["schema"] == "mrie.sealed-evidence-host-validation.v1"
    assert result["status"] == "PASS"
    assert result["mode"] == "NON_MUTATING_VALIDATE"
    assert result["syntheticOnly"] is True
    assert result["historicalRawAccess"] is False
    assert result["networkAccess"] is False
    assert result["checkpointCandidate"] is False
    assert result["reboot"] is False
    assert result["modeRunAuthority"] == {
        "schema": "mrie.sealed-evidence-host-authority-preflight.v1",
        "status": "BLOCKED",
        "modeRunEligible": False,
        "hostContainment": "NOT_PROVEN",
        "recoveryProof": "NOT_PROVEN",
        "reason": "READER_CONTROLS_PREEXISTING_PATHNAME_ANCESTORS",
        "facts": [
            "Windows directory share flags did not exclude a same-account mutation handle.",
            "Windows directory share flags did not prevent same-account namespace rename.",
            "Atomic protected child creation cannot revoke parent DELETE_CHILD or rename authority.",
            "DiskPart and the VHD/mount stack re-resolve pathnames outside retained object handles.",
        ],
        "requiredFutureAuthority": [
            "A protected Custodian-owned namespace root established before Reader access.",
            "Control of every relevant parent ACL and absence of surviving Reader mutation handles.",
            "Proof that every privileged pathname consumer remains within that immutable namespace.",
        ],
        "historicalRawAccess": False,
        "networkAccess": False,
        "checkpointCandidate": False,
    }
    trusted_host = cast(dict[str, object], result["trustedPowerShellHost"])
    assert str(trusted_host["path"]).casefold().endswith(r"\pwsh.exe")
    assert trusted_host["signatureStatus"] == "Valid"
    assert "Microsoft Corporation" in str(trusted_host["signerSubject"])
    assert len(str(trusted_host["sha256"])) == 64
    assert len(str(trusted_host["signerThumbprint"])) > 0
    assert result["nativeDirectoryGuard"] == {
        "status": "PASS",
        "identityKind": "BY_HANDLE_FILE_INFORMATION_VOLUME_AND_64_BIT_FILE_INDEX",
        "shareMode": "SHARE_READ_ONLY_IDENTITY_OBSERVATION_ONLY",
        "openMode": "OPEN_REPARSE_POINT",
        "reparse": False,
    }
    assert str(result["dataRoot"]).endswith(r"data\quarantine\sealed-storage-synthetic")
    assert str(result["reportRoot"]).endswith(r"reports\prototypes\phase3b-sealed-storage")


def test_v2_state_and_recovery_self_test_is_pure_and_idempotent() -> None:
    result = _run_mode("SelfTest")
    assert result == {
        "schema": "mrie.sealed-evidence-host-self-test.v1",
        "status": "PASS",
        "syntheticOnly": True,
        "historicalRawAccess": False,
        "networkAccess": False,
        "checkpointCandidate": False,
        "startupMutationCount": 0,
        "idempotentRecovery": True,
        "modeRunAuthority": {
            "schema": "mrie.sealed-evidence-host-authority-preflight.v1",
            "status": "BLOCKED",
            "modeRunEligible": False,
            "hostContainment": "NOT_PROVEN",
            "recoveryProof": "NOT_PROVEN",
            "reason": "READER_CONTROLS_PREEXISTING_PATHNAME_ANCESTORS",
            "facts": [
                "Windows directory share flags did not exclude a same-account mutation handle.",
                "Windows directory share flags did not prevent same-account namespace rename.",
                "Atomic protected child creation cannot revoke parent DELETE_CHILD or rename authority.",
                "DiskPart and the VHD/mount stack re-resolve pathnames outside retained object handles.",
            ],
            "requiredFutureAuthority": [
                "A protected Custodian-owned namespace root established before Reader access.",
                "Control of every relevant parent ACL and absence of surviving Reader mutation handles.",
                "Proof that every privileged pathname consumer remains within that immutable namespace.",
            ],
            "historicalRawAccess": False,
            "networkAccess": False,
            "checkpointCandidate": False,
        },
        "exactAxes": [
            "lifecycle",
            "crashState",
            "runtimeResidue",
            "artifactRetention",
            "eligibility",
        ],
    }


def test_v2_mutating_mode_remains_explicit_and_reports_blocking_gaps() -> None:
    source = V2.read_text(encoding="utf-8")
    assert "[ValidateSet('Validate', 'SelfTest', 'Run', 'Elevated')]" in source
    assert "NON_REBOOT_SYNTHETIC_HOST_RECOVERY_PARTIAL" in source
    assert "checkpointCandidate = $false" in source
    assert "historicalRawAccess = $false" in source
    assert "networkAccess = $false" in source
    assert "rebootExecuted = $false" in source
    assert "Distinct authenticated authority principals are not proved." in source
    assert "Direct volume/device denial for a real Reader is not proved." in source
    assert "Storage dependency and VHD Set exclusion are not fully proved." in source
    assert "Reboot, power-loss, and durable service-start recovery are not tested." in source
    assert "Remove-Item -Recurse" not in source
    assert "New-VerifiedElevationBootstrap" in source
    assert "Get-TrustedPowerShellExecutable" in source
    assert "powerShellHost = $trustedPowerShell" in source
    assert "Start-Process -FilePath $trustedPowerShell.path" in source
    assert "Elevated worker PowerShell host does not match" in source
    assert "-EncodedCommand" in source
    assert "GetNamedPipeClientProcessId" in source
    assert "PipeClientProcessId" in source
    assert "ExpectedStartTime" in source
    assert "workerTokenAdministrator = Test-IsAdministrator" in source
    assert "mrie.sealed-evidence-result-pipe.v1" in source
    assert "Open-RetainedDirectoryGuard" in source
    assert "SHARE_READ_WRITE_IDENTITY_OBSERVATION_ONLY" in source
    assert "SHARE_READ_ONLY_IDENTITY_OBSERVATION_ONLY" in source
    assert "FILE_FLAG_OPEN_REPARSE_POINT" in source
    assert "Add-WorkerCheck -Id 'PATH-GUARD-01' -Status NOT_PROVEN" in source
    assert "pathname containment for DiskPart and VHD/mount consumers NOT_PROVEN" in source
    assert "SetKernelObjectSecurity" in source
    assert "CreateProtectedDirectoryRelative" in source
    assert "NTCREATEFILE_PARENT_HANDLE_RELATIVE_ATOMIC_PROTECTED_SD" in source
    assert "RootDirectory = parent.DangerousGetHandle()" in source
    assert "ValidateProtectedDirectorySecurity" in source
    assert "GET_KERNEL_OBJECT_SECURITY_RETAINED_HANDLE" in source
    assert "O:BAG:BAD:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;FRFX;;;{0})" in source
    assert "SAME_HANDLE_PROTECTED_CREATE_ONCE" in source
    assert "& (Get-SystemExecutablePath -Name 'diskpart.exe') /s $evidence.path" in source
    assert "$env:SystemRoot" not in source
    assert "Retained DiskPart command evidence changed during child execution." in source
    assert "ReadMountPointSubstituteName" in source
    assert "Assert-RetainedMountPointTarget" in source
    assert "HANDLE_RELATIVE_ATOMIC_ADMINISTRATORS_OWNED_PROTECTED_DACL" in source
    assert "Replace-RetainedDirectoryGuard" in source
    initialize_block = source.split("function Assert-ControllerAnchorDirectories", maxsplit=1)[
        1
    ].split("function Invoke-Controller", maxsplit=1)[0]
    assert "$Paths.BuildMount" not in initialize_block
    assert "$Paths.ReadOnlyMount" not in initialize_block
    assert "CreateDirectory" not in initialize_block
    assert "IN_MEMORY_CANONICAL_JSON_BOUND_BY_ELEVATION_BOOTSTRAP" in source
    assert "-RequestBase64 '$requestBase64'" in source
    assert "READER_CONTROLS_PREEXISTING_PATHNAME_ANCESTORS" in source
    assert "modeRunEligible = $false" in source
    assert "Mode Run is fail-closed" in source
    build_lock = source.index("$buildTraversalGuard = Replace-RetainedDirectoryGuard")
    build_traversal = source.index("$buildVolumeRootProtection = Protect-SyntheticCustody")
    build_write = source.index("$payloadOneWrite = Write-NewBytes")
    assert build_lock < build_traversal < build_write
    read_lock = source.index("$readTraversalGuard = Replace-RetainedDirectoryGuard")
    read_traversal = source.index("$readVolumeRootAcl = Get-Acl")
    assert read_lock < read_traversal
    assert "allRequiredChecksPassed" not in source
    assert "allExecutedChecksPassed = $true" in source
    assert "missingProofMatrixSha256" in source
    assert "canonicalActivationChainValidated = $false" in source
    assert "Add-WorkerCheck -Id 'CRASH-01' -Status NOT_PROVEN" in source
    assert "Add-WorkerCheck -Id 'CRASH-FILE-INTERRUPTION-01' -Status NOT_EXECUTED" in source
    assert "Stop-Process" not in source
    assert "Invoke-CrashScenario" not in source
    assert "unexpected or missing directory, including an empty directory" in source
    assert "Synthetic inner directory contains a named stream" in source
    assert "@($MountRoot) + @($directories.FullName)" in source
    assert "Get-InnerFileRecord -Path $GenerationManifestPath" in source
    assert "ConvertTo-InnerWriteRecord -WriteEvidence $manifestIdentity" in source
    assert "Add-WorkerCheck -Id 'CLEANUP-01' -Status NOT_EXECUTED" in source
    assert "artifactDeletionAttempted = $false" in source
    assert "AUTHORIZED_PASSIVE_SYNTHETIC_PRESERVATION_NOT_PROVEN" in source
    assert "passiveSyntheticArtifactPreservation = 'NOT_PROVEN'" in source
    assert "artifactPreservation = 'NOT_PROVEN'" in source
    assert "pathnameBinding = 'NOT_PROVEN'" in source
    assert "exit ([int]$controllerOutcome.exitCode)" in source
    assert "Worker exit code and authenticated final-result status disagree." in source
    assert "ReadAllBytes($Paths.FinalResult)" not in source
    assert "-File $quotedScript" not in source
    residue_inventory = source.split("function Get-SyntheticResidueInventory", maxsplit=1)[1].split(
        "function Invoke-SelfTest", maxsplit=1
    )[0]
    assert "Get-ChildItem" not in residue_inventory
    assert "Get-FileIdentityDiagnostic" not in residue_inventory
    assert "PASSIVE_CHILD_ENUMERATION_REQUIRES_RETAINED_HANDLE_PROOF" in (residue_inventory)
    assert "RUN_ROOT_OR_ANCESTOR_REPARSE_OR_IDENTITY_AMBIGUITY" in (residue_inventory)
    assert "data\\raw\\yahoo" not in source.casefold()
    assert "yfinance" not in source.casefold()


@pytest.mark.skipif(sys.platform != "win32", reason="Windows share-mode semantics")
def test_directory_share_guard_does_not_overclaim_namespace_rename_exclusion(
    tmp_path: Path,
) -> None:
    directory = tmp_path / "mount-object"
    directory.mkdir()
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    create_file = kernel32.CreateFileW
    create_file.argtypes = [
        ctypes.c_wchar_p,
        ctypes.c_uint32,
        ctypes.c_uint32,
        ctypes.c_void_p,
        ctypes.c_uint32,
        ctypes.c_uint32,
        ctypes.c_void_p,
    ]
    create_file.restype = ctypes.c_void_p
    close_handle = kernel32.CloseHandle
    close_handle.argtypes = [ctypes.c_void_p]
    close_handle.restype = ctypes.c_int
    move_file = kernel32.MoveFileExW
    move_file.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_uint32]
    move_file.restype = ctypes.c_int

    invalid = ctypes.c_void_p(-1).value
    share_all = 0x00000001 | 0x00000002 | 0x00000004
    open_existing = 3
    backup_semantics = 0x02000000
    open_reparse_point = 0x00200000
    security_control = 0x00040000 | 0x00080000
    read_attributes = 0x00000080
    flags = backup_semantics | open_reparse_point

    security_handle = create_file(
        str(directory), security_control, share_all, None, open_existing, flags, None
    )
    assert security_handle != invalid
    guard = create_file(
        str(directory), read_attributes, 0x00000001, None, open_existing, flags, None
    )
    assert guard != invalid
    renamed = directory.with_name("mount-object-renamed")
    try:
        ctypes.set_last_error(0)
        assert move_file(str(directory), str(renamed), 0) != 0
        assert move_file(str(renamed), str(directory), 0) != 0
    finally:
        assert close_handle(guard) != 0
        assert close_handle(security_handle) != 0


def test_v2_run_mode_fails_before_creating_any_synthetic_namespace() -> None:
    pwsh = shutil.which("pwsh")
    if pwsh is None:
        pytest.skip("PowerShell 7 is unavailable")
    data_root = ROOT / "data/quarantine/sealed-storage-synthetic"
    report_root = ROOT / "reports/prototypes/phase3b-sealed-storage"
    before = (data_root.exists(), report_root.exists())
    completed = subprocess.run(
        [
            pwsh,
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(V2),
            "-Mode",
            "Run",
        ],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8-sig",
        timeout=30,
    )
    assert completed.returncode != 0
    assert "READER_CONTROLS_PREEXISTING_PATHNAME_ANCESTORS" in (completed.stdout + completed.stderr)
    assert (data_root.exists(), report_root.exists()) == before
