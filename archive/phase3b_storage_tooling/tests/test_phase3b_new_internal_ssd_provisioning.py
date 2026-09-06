"""Static safety tests for guarded continuation of dedicated MRIE SSD provisioning."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/phase3b_new_internal_ssd_provision_and_secure.ps1"


def _source() -> str:
    return SCRIPT.read_text(encoding="utf-8")


def _powershell_ast() -> dict[str, object]:
    environment = os.environ.copy()
    environment["MRIE_PROVISIONING_SCRIPT"] = str(SCRIPT)
    scanner = r"""
$tokens = $null
$errors = $null
$ast = [System.Management.Automation.Language.Parser]::ParseFile(
    $env:MRIE_PROVISIONING_SCRIPT,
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
        ["powershell.exe", "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", scanner],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
        timeout=30,
    )
    return json.loads(completed.stdout)


def test_script_parses_and_has_only_expected_mutation_cmdlets() -> None:
    ast = _powershell_ast()
    assert ast["errors"] == []
    commands = set(ast["commands"])
    expected_mutators = {
        "New-Partition",
        "Format-Volume",
        "Set-Partition",
        "Set-Acl",
        "New-Item",
    }
    assert expected_mutators <= commands
    assert "Initialize-Disk" not in commands
    assert not (
        commands
        & {
            "Clear-Disk",
            "Remove-Disk",
            "Remove-Partition",
            "Remove-Item",
            "Resize-Partition",
            "Set-Disk",
            "Repair-Volume",
            "Optimize-Volume",
            "Disable-BitLocker",
            "Enable-BitLocker",
            "New-StoragePool",
            "New-VirtualDisk",
        }
    )


def test_frozen_target_uses_stable_identity_not_disk_number() -> None:
    source = _source()
    for exact_value in (
        "Samsung SSD 990 PRO 1TB",
        "8B2QJXD7",
        "0025_3845_6141_9547.",
        "eui.0025384561419547",
        "1000204886016",
        "{95efed31-6b17-4f6c-b270-d16290a97db1}",
        "{f26c9e13-2b4b-4ec3-ab8f-d57eb0ae658c}",
        "16759808",
        "17522688",
        "82FB19582647F40605EEA844F904304DC724B2C27B9D2C47E39AFEA2A44FC7A6",
        "SCSI\\DISK&VEN_NVME&PROD_SAMSUNG_SSD_990\\5&E9E4346&0&000000",
        "TY251022A1E0255",
        "017E19C250C0",
    ):
        assert exact_value in source
    assert "New-Partition -DiskId $ExpectedUniqueId" in source
    assert "Set-Partition -InputObject $Binding.Partition" in source
    assert "Initialize-Disk -Number" not in source
    assert "New-Partition -DiskNumber" not in source
    assert "Set-Partition -DiskNumber" not in source


def test_pre_mutation_guards_cover_layout_roles_management_and_collisions() -> None:
    source = _source()
    required_guards = (
        "The recovery target is not GPT.",
        "The recovery target does not report exactly one partition.",
        "The recovery target allocated size drifted.",
        "The exact Windows-created Microsoft Reserved partition did not reconcile.",
        "The Microsoft Reserved partition acquired a drive letter.",
        "The Microsoft Reserved partition acquired a mount path.",
        "The Microsoft Reserved partition unexpectedly resolves to a volume.",
        "The target resolved to the Windows system disk.",
        "The target resolved to removable USB media.",
        "The target belongs to a configured/non-primordial storage pool.",
        "A storage job is active.",
        "Drive letter M is already assigned to a volume.",
        "A filesystem PSDrive already uses M:.",
        "An SMB mapping already uses M:.",
        "The MRIE_SECURE label already exists.",
    )
    for guard in required_guards:
        assert guard in source


def test_final_barrier_precedes_every_storage_mutation() -> None:
    source = _source()
    barrier = source.index("$State.stage = 'FINAL_IDENTITY_BARRIER'")
    partition = source.index("New-Partition -DiskId $ExpectedUniqueId")
    formatting = source.index("Format-Volume -Partition $BoundPartition")
    letter = source.index("Set-Partition -InputObject $Binding.Partition")
    assert barrier < partition < formatting < letter
    assert source.count("Assert-TargetStillExact $TargetNumber") >= 2


def test_plan_mode_exits_before_mutation_branch() -> None:
    source = _source()
    plan_branch = source.index("if ($Mode -eq 'Plan')")
    administrator_gate = source.index("Run mode requires an elevated Administrator token.")
    partition = source.index("New-Partition -DiskId $ExpectedUniqueId")
    assert plan_branch < administrator_gate < partition
    plan_block = source[plan_branch:administrator_gate]
    assert "READY_TO_CONTINUE_AFTER_INITIALIZE" in plan_block
    assert "exit 0" in plan_block


def test_security_descriptor_is_protected_and_narrow() -> None:
    source = _source()
    assert "$Acl.SetAccessRuleProtection($true, $false)" in source
    assert "$Acl.SetOwner($CustodianSid)" in source
    assert "S-1-5-18" in source
    assert "S-1-5-32-544" in source
    assert "@($CustodianSid, $SystemSid, $AdministratorsSid)" in source
    assert "The explicit ACL on $LiteralPath does not contain exactly three rules." in source
    assert "Everyone" not in source
    assert "Authenticated Users" not in source


def test_exact_provisioning_shape_and_non_authoritative_marker() -> None:
    source = _source()
    assert "Initialize-Disk" not in set(_powershell_ast()["commands"])
    assert "-UseMaximumSize" in source
    assert "-GptType $BasicDataGuid" in source
    assert "-FileSystem NTFS" in source
    assert "-AllocationUnitSize 4096" in source
    assert "-NewFileSystemLabel $VolumeLabel" in source
    assert "-NewDriveLetter $DriveLetter" in source
    assert "M:\\Market Rotation Intelligence Engine" in source
    assert "NONAUTHORITATIVE_CANDIDATE" in source
    assert "migration_authorized = $false" in source
    assert "cutover_authorized = $false" in source


def test_stable_partition_volume_binding_controls_alias_and_security() -> None:
    source = _source()
    required = (
        "Get-Partition -Disk $BoundDisk -ErrorAction Stop",
        "Get-Volume -Partition $BoundPartition -ErrorAction Stop",
        "Resolve-ProvisionedBinding",
        "-PartitionGuid $CreatedPartitionGuid",
        "-VolumeUniqueId $FormattedVolumeUniqueId",
        "-VolumeObjectId $FormattedVolumeObjectId",
        "-RequireDriveLetter",
        "M: resolves to a different volume unique ID.",
        "M: resolves to a different volume object ID.",
        "New-ProtectedAcl $Binding.Paths.volume_root",
        "New-ProtectedAcl $Binding.Paths.candidate_root",
    )
    for value in required:
        assert value in source
    assert "New-ProtectedAcl $VolumeRoot" not in source
    assert "New-ProtectedAcl $CandidateRoot" not in source


def test_collision_fail_and_no_replace_filesystem_creation() -> None:
    source = _source()
    assert "[IO.Directory]::CreateDirectory" not in source
    assert (
        "New-Item -ItemType Directory -Path $Binding.Paths.candidate_root -ErrorAction Stop"
    ) in source
    assert "New-Item -ItemType Directory -Path $Binding.Paths.candidate_root -Force" not in source
    assert "[IO.FileMode]::CreateNew" in source
    assert "Assert-ChildNameAbsent" in source
    assert "The created candidate root is a reparse point." in source


def test_attempt_ledger_precedes_each_mutation_surface() -> None:
    source = _source()
    ordered_pairs = (
        (
            "Register-MutationAttempt 'CREATE_DATA_PARTITION'",
            "New-Partition -DiskId $ExpectedUniqueId",
        ),
        (
            "Register-MutationAttempt 'FORMAT_NTFS_4096_MRIE_SECURE'",
            "Format-Volume -Partition $BoundPartition",
        ),
        (
            "Register-MutationAttempt 'PROTECT_VOLUME_ROOT_ACL'",
            "New-ProtectedAcl $Binding.Paths.volume_root",
        ),
        (
            "Register-MutationAttempt 'ASSIGN_M'",
            "Set-Partition -InputObject $Binding.Partition",
        ),
        (
            "Register-MutationAttempt 'CREATE_CANDIDATE_ROOT'",
            "New-Item -ItemType Directory -Path $Binding.Paths.candidate_root",
        ),
        (
            "Register-MutationAttempt 'PROTECT_CANDIDATE_ROOT_ACL'",
            "New-ProtectedAcl $Binding.Paths.candidate_root",
        ),
        (
            "Register-MutationAttempt 'WRITE_NONAUTHORITATIVE_CANDIDATE_MARKER'",
            "$MarkerStream = [IO.File]::Open(",
        ),
    )
    for ledger, mutation in ordered_pairs:
        assert source.index(ledger) < source.index(mutation)
    assert (
        "$State.status = if ($State.mutation_attempted) { 'PARTIAL_MUTATION_REQUIRES_REVIEW' }"
    ) in source


def test_continuation_requires_exact_prior_result_and_recovery_layout() -> None:
    source = _source()
    required = (
        "Get-PriorPartialResultEvidence",
        "$ExpectedPriorRuntimeLength = [UInt64]7279",
        "$ExpectedPriorRuntimeHash =",
        "phase3b_new_internal_ssd_provisioning_runtime_result.json",
        "phase3b_new_internal_ssd_provisioning_continuation_runtime_result.json",
        "The prior mutation-attempt ledger is unexpected.",
        "The prior completed-mutation ledger is unexpected.",
        "Get-FrozenMsrPartition -BoundDisk $FinalTarget -RequireOnlyPartition",
        "Test-PartitionHasNoDriveLetter $BoundPartition",
        "[int][char]$Value[0] -eq 0",
    )
    for value in required:
        assert value in source
    assert "[IO.File]::WriteAllText($PriorRuntimeResultPath" not in source


def test_provider_failures_and_result_publication_fail_closed() -> None:
    source = _source()
    assert "-ErrorAction SilentlyContinue" not in source
    assert "$State.runtime_result_write_error = $_.Exception.Message" in source
    assert source.index("[IO.File]::WriteAllText($RuntimeResultPath") < source.index(
        "Write-Output $Json"
    )


def test_no_network_or_external_project_surface() -> None:
    source = _source()
    ast = _powershell_ast()
    assert not (
        set(ast["commands"])
        & {
            "Invoke-WebRequest",
            "Invoke-RestMethod",
            "Start-BitsTransfer",
            "curl",
            "wget",
            "git",
        }
    )
    assert "C:\\Projects\\Market Rotation Intelligence Engine" in source
    assert "C:\\Projects\\Scout" not in source
    assert "Acquisition Intelligence Platform" not in source
