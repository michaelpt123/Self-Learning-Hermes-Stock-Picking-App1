"""Static safety tests for the bounded MRIE SSD candidate-root finish."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/phase3b_new_internal_ssd_candidate_root_finish.ps1"


def _source() -> str:
    return SCRIPT.read_text(encoding="utf-8")


def _powershell_ast() -> dict[str, object]:
    environment = os.environ.copy()
    environment["MRIE_CANDIDATE_FINISH_SCRIPT"] = str(SCRIPT)
    scanner = r"""
$tokens = $null
$errors = $null
$ast = [System.Management.Automation.Language.Parser]::ParseFile(
    $env:MRIE_CANDIDATE_FINISH_SCRIPT,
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


def test_script_parses_and_only_exposes_filesystem_security_mutators() -> None:
    ast = _powershell_ast()
    assert ast["errors"] == []
    commands = set(ast["commands"])
    assert {"New-Item", "Set-Acl"} <= commands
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
            "Disable-BitLocker",
            "Enable-BitLocker",
            "New-StoragePool",
            "New-VirtualDisk",
            "Remove-Item",
            "Move-Item",
            "Rename-Item",
        }
    )
    assert not ({"Delete", "Move", "Replace"} & set(ast["methods"]))


def test_exact_disk_partition_and_volume_identity_is_frozen() -> None:
    source = _source()
    for exact_value in (
        "Samsung SSD 990 PRO 1TB",
        "8B2QJXD7",
        "0025_3845_6141_9547.",
        "eui.0025384561419547",
        "1000204886016",
        "{95efed31-6b17-4f6c-b270-d16290a97db1}",
        "{f26c9e13-2b4b-4ec3-ab8f-d57eb0ae658c}",
        "17408",
        "16759808",
        "{73d9852e-d279-4337-8375-6da66d762103}",
        "16777216",
        "1000187363328",
        "1000187359232",
        "\\\\?\\Volume{73d9852e-d279-4337-8375-6da66d762103}\\",
        "S-1-5-21-4231702041-3234388728-2310396672-1004",
        "TY251022A1E0255",
        "017E19C250C0",
    ):
        assert exact_value in source


def test_both_prior_runtime_results_are_hash_and_semantically_bound() -> None:
    source = _source()
    required = (
        "phase3b_new_internal_ssd_provisioning_runtime_result.json",
        "$ExpectedInitialRuntimeLength = [UInt64]7279",
        "82FB19582647F40605EEA844F904304DC724B2C27B9D2C47E39AFEA2A44FC7A6",
        "phase3b_new_internal_ssd_provisioning_continuation_runtime_result.json",
        "$ExpectedContinuationRuntimeLength = [UInt64]9495",
        "CB0A0DB42E9FBB68FC29E10E59DB54A86B6C8E2E97CD8AA55D9C61183FF731DF",
        "The initial result mutation-attempt ledger drifted.",
        "The continuation mutation-attempt ledger drifted.",
        "The continuation completed-mutation ledger drifted.",
        "Path cannot be the empty string or all whitespace.*",
    )
    for value in required:
        assert value in source
    assert source.count("Get-FrozenPriorResults") >= 3


def test_precheck_reconciles_layout_roles_alias_acl_and_collisions() -> None:
    source = _source()
    required_guards = (
        "The target resolved to the Windows system disk.",
        "The target resolved to removable USB media.",
        "The Samsung does not report exactly two partitions.",
        "The Samsung is not fully allocated.",
        "The exact Microsoft Reserved partition did not reconcile.",
        "The Microsoft Reserved partition acquired a drive letter.",
        "The exact Samsung Basic Data partition did not reconcile.",
        "The exact Samsung data partition does not own M:.",
        "The Samsung volume unique ID drifted.",
        "The Samsung volume object ID drifted.",
        "M: resolves to a different volume unique ID.",
        "M: resolves to a different volume object ID.",
        "The Samsung volume allocation unit is not 4096 bytes.",
        "PowerShell PSDrive M is redirected away from the operating-system M:\\ root.",
        "PowerShell provider resolution redirects M:\\ away from the operating-system volume.",
        "The Samsung belongs to a configured storage pool.",
        "A storage job is active.",
        "The M: and canonical volume-root ACL evidence differ.",
        "The immutable finish runtime-result name already exists in the reports namespace.",
        "A directory collides with the immutable finish runtime-result path.",
        "The candidate name exists in the canonical volume-root namespace.",
        "The candidate name exists in the M: volume-root namespace.",
    )
    for guard in required_guards:
        assert guard in source


def test_plan_and_verify_paths_exit_before_mutation_branch() -> None:
    source = _source()
    verify_branch = source.index("if ($Mode -eq 'Verify')")
    plan_branch = source.index("if ($Mode -eq 'Plan')")
    non_elevated_gate = source.index("Run mode must remain non-elevated.")
    first_creation = source.index(
        "New-Item -ItemType Directory -Path $CandidateRootAlias"
    )
    assert verify_branch < plan_branch < non_elevated_gate < first_creation
    assert "READY_TO_FINISH_CANDIDATE_ROOT" in source[plan_branch:non_elevated_gate]
    assert "exit 0" in source[plan_branch:non_elevated_gate]


def test_directory_creation_uses_only_verified_m_alias_without_force() -> None:
    source = _source()
    creation = "New-Item -ItemType Directory -Path $CandidateRootAlias -ErrorAction Stop"
    assert source.count(creation) == 1
    assert "New-Item -ItemType Directory -Path $Binding.Paths.candidate_root" not in source
    assert "New-Item -ItemType Directory -LiteralPath $Binding.Paths.candidate_root" not in source
    assert "New-Item -ItemType Directory -Path $CandidateRootAlias -Force" not in source
    assert "[IO.Directory]::CreateDirectory" not in source
    assert source.count("Resolve-ExactProvisionedBinding") >= 8
    assert "Get-RealCandidateDirectory $Binding" in source
    assert "The canonical candidate is a reparse point." in source
    assert "The M: candidate is a reparse point." in source


def test_powershell_m_namespace_is_bound_before_alias_creation() -> None:
    source = _source()
    required = (
        "Get-PSDrive -Name $DriveLetter -PSProvider FileSystem -ErrorAction Stop",
        "[string]$PsDriveMatches[0].Provider.Name -ceq 'FileSystem'",
        "[string]$PsDriveMatches[0].Root -ceq 'M:\\'",
        "[string]::IsNullOrWhiteSpace([string]$PsDriveMatches[0].DisplayRoot)",
        "$ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath('M:\\')",
    )
    for value in required:
        assert value in source
    final_binding = source.index("$State.stage = 'CREATE_CANDIDATE_ROOT'")
    binding_call = source.index("$Binding = Resolve-ExactProvisionedBinding", final_binding)
    creation = source.index(
        "New-Item -ItemType Directory -Path $CandidateRootAlias", binding_call
    )
    assert final_binding < binding_call < creation


def test_candidate_acl_is_protected_exact_and_never_targets_volume_root() -> None:
    source = _source()
    assert "$Acl.SetAccessRuleProtection($true, $false)" in source
    assert "$Acl.SetOwner($CustodianSid)" in source
    assert "@($CustodianSid, $SystemSid, $AdministratorsSid)" in source
    assert "The ACL on $LiteralPath does not contain exactly three access rules." in source
    assert "An inherited access rule exists on $LiteralPath." in source
    assert "A trustee has unexpected inheritance flags on $LiteralPath." in source
    assert (
        "New-ProtectedCandidateAcl -CanonicalCandidatePath $Binding.Paths.candidate_root"
        in source
    )
    assert "New-ProtectedCandidateAcl -CanonicalCandidatePath $Binding.Paths.volume_root" not in source
    assert "Everyone" not in source
    assert "Authenticated Users" not in source


def test_marker_is_non_authoritative_and_created_without_replace() -> None:
    source = _source()
    required = (
        "NONAUTHORITATIVE_CANDIDATE",
        "mrie.non_authoritative_candidate.v1",
        "authoritative_root = $AuthoritativeRoot",
        "candidate_is_authoritative = $false",
        "migration_authorized = $false",
        "cutover_authorized = $false",
        "Write-TextFileCreateNew -LiteralPath $CandidateMarkerAlias",
        "The canonical candidate marker is a reparse point.",
        "The M: candidate marker is a reparse point.",
        "The canonical and M: marker hashes differ.",
    )
    for value in required:
        assert value in source
    assert "[IO.FileMode]::CreateNew" in source
    assert "[IO.FileMode]::Create" not in source.replace("[IO.FileMode]::CreateNew", "")


def test_attempt_ledger_precedes_every_authorized_target_mutation() -> None:
    source = _source()
    ordered_pairs = (
        (
            "Register-MutationAttempt 'CREATE_CANDIDATE_ROOT'",
            "New-Item -ItemType Directory -Path $CandidateRootAlias",
        ),
        (
            "Register-MutationAttempt 'PROTECT_CANDIDATE_ROOT_ACL'",
            "New-ProtectedCandidateAcl -CanonicalCandidatePath $Binding.Paths.candidate_root",
        ),
        (
            "Register-MutationAttempt 'WRITE_NONAUTHORITATIVE_CANDIDATE_MARKER'",
            "Write-TextFileCreateNew -LiteralPath $CandidateMarkerAlias",
        ),
    )
    for ledger, mutation in ordered_pairs:
        assert source.index(ledger) < source.index(mutation)
    assert (
        "$State.status = if ($State.mutation_attempted) { 'PARTIAL_MUTATION_REQUIRES_REVIEW' }"
        in source
    )


def test_runtime_result_is_separate_immutable_and_published_first() -> None:
    source = _source()
    assert "phase3b_new_internal_ssd_candidate_root_finish_runtime_result.json" in source
    assert "Write-TextFileCreateNew -LiteralPath $RuntimeResultPath -Text $Json" in source
    assert source.index(
        "Write-TextFileCreateNew -LiteralPath $RuntimeResultPath -Text $Json"
    ) < source.index("Write-Output $Json")
    assert "[IO.File]::WriteAllText" not in source
    assert "Set-Content" not in set(_powershell_ast()["commands"])
    assert "Out-File" not in set(_powershell_ast()["commands"])
    assert "[IO.File]::WriteAllText($InitialRuntimeResultPath" not in source
    assert "[IO.File]::WriteAllText($ContinuationRuntimeResultPath" not in source
    assert "Assert-RuntimeResultNameAbsent" in source
    assert "Get-ChildItem -LiteralPath $RuntimeResultDirectory -Force" in source
    assert "[string]$_.Name -ieq $RuntimeResultName" in source


def test_no_network_migration_cutover_or_external_project_surface() -> None:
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
            "robocopy",
            "Copy-Item",
        }
    )
    assert "C:\\Projects\\Market Rotation Intelligence Engine" in source
    assert "C:\\Projects\\Scout" not in source
    assert "Acquisition Intelligence Platform" not in source
