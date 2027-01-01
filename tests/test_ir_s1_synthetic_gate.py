"""Offline contract tests for the dedicated IR-S1 verification gate."""

from __future__ import annotations

import ast
import base64
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path
from unittest import mock

from mrie import __version__
from mrie.doctor import (
    CURRENT_CANDIDATE_78_LIFECYCLE_ANCHOR,
    CURRENT_CANDIDATE_79_LIFECYCLE_ANCHOR,
    CURRENT_CHECKPOINT,
    CURRENT_PHASE3D_ASSURANCE_ANCHOR,
    CURRENT_PHASE3D_AUTHORIZATION_ANCHOR,
    CURRENT_PHASE3D_DESTINATION_BOUNDARY_ANCHOR,
    CURRENT_PHASE3D_LIFECYCLE_ANCHOR,
    CURRENT_PHASE3D_STATE,
    CURRENT_PHASE_DOCUMENT_BYTES,
    CURRENT_PHASE_DOCUMENT_SHA256,
    CURRENT_PHASE_FORBIDDEN_DYNAMIC_LABELS,
    CURRENT_PHASE_HISTORICAL_CANDIDATE_ANCHORS,
    CURRENT_PHASE_STATUS,
    CURRENT_PHASE_SUBSTRING,
    RULE81_ACCEPTED_LIFECYCLE_ANCHOR,
    RULE81_STATIC_INTEGRATION_ACCEPTANCE_ANCHOR,
    RULE81_STATIC_INTEGRATION_AUTHORIZATION_ANCHOR,
    TRUSTED_SYNTHETIC_ACCEPTED_DESIGN_BYTES,
    TRUSTED_SYNTHETIC_ACCEPTED_DESIGN_PATH,
    TRUSTED_SYNTHETIC_ACCEPTED_DESIGN_SHA256,
    TRUSTED_SYNTHETIC_ALLOWED_MODE,
    TRUSTED_SYNTHETIC_ASSURANCE_PROFILE,
    TRUSTED_SYNTHETIC_DATA_BEARING_PROFILE,
    TRUSTED_SYNTHETIC_PROCESS_TREE_DISCLOSURES,
    TRUSTED_SYNTHETIC_REQUIRED_DISCLOSURES,
    TRUSTED_SYNTHETIC_STATIC_ASSURANCE_FIELDS,
    TRUSTED_SYNTHETIC_STATIC_BLOCKERS,
    TRUSTED_SYNTHETIC_STATIC_RESULT,
    TRUSTED_SYNTHETIC_SUCCESS_RESULT,
    _current_phase_semantics_are_consistent,
    _current_phase_state,
)

ROOT = Path(__file__).resolve().parents[1]
CHECK_SCRIPT = ROOT / "scripts/check.ps1"
SECURITY_SCRIPT = ROOT / "scripts/security_check.ps1"
COORDINATOR_SCRIPT = ROOT / "scripts/invoke_ir_r1_offline_verification.ps1"
BROKER_SCRIPT = ROOT / "scripts/ir_r1_no_egress_broker.ps1"
ADVERSARIAL_TEST = ROOT / "tests/test_ir_s1_boundary_adversarial.py"
CURRENT_PHASE = ROOT / "docs/CURRENT_PHASE.md"
PROJECT_MEMORY = ROOT / "docs/PROJECT_MEMORY.md"
CANDIDATE_74_FREEZE = ROOT / "docs/manifests/ir_s1_replacement_full_candidate_74_static_freeze.md"
CANDIDATE_74_DURABLE_HANDOFF = (
    "Candidate 74 is frozen in the evidence commit carrying this handoff and is pending three "
    "fresh independent read-only exact-byte review tracks plus root reconciliation. No additional "
    "Candidate 74 evidence commit is a remaining action. Even unanimous approval creates no "
    "acceptance or execution authority."
)
CANDIDATE_75_FREEZE = ROOT / "docs/manifests/ir_s1_replacement_full_candidate_75_static_freeze.md"
CANDIDATE_75_DURABLE_HANDOFF = (
    "Candidate 75 is frozen in the evidence commit carrying this handoff and is pending three "
    "fresh independent read-only exact-byte review tracks plus root reconciliation. No additional "
    "Candidate 75 evidence commit is a remaining action. Even unanimous approval creates no "
    "acceptance or execution authority."
)
CANDIDATE_76_FREEZE = ROOT / "docs/manifests/ir_s1_replacement_full_candidate_76_static_freeze.md"
CANDIDATE_76_DURABLE_HANDOFF = (
    "Candidate 76 is frozen in the evidence commit carrying this handoff and is pending three "
    "fresh independent read-only exact-byte review tracks plus root reconciliation. No additional "
    "Candidate 76 evidence commit is a remaining action. Even unanimous approval creates no "
    "acceptance or execution authority."
)
CANDIDATE_77_FREEZE = ROOT / "docs/manifests/ir_s1_replacement_full_candidate_77_static_freeze.md"
CANDIDATE_77_DURABLE_HANDOFF = (
    "Candidate 77 is frozen in the evidence commit carrying this handoff and is pending three "
    "fresh independent read-only exact-byte review tracks plus root reconciliation. No additional "
    "Candidate 77 evidence commit is a remaining action. Even unanimous approval creates no "
    "acceptance or execution authority."
)
CANDIDATE_78_FREEZE = ROOT / "docs/manifests/ir_s1_replacement_full_candidate_78_static_freeze.md"
CANDIDATE_78_DURABLE_HANDOFF = (
    "Candidate 78 is frozen in the evidence commit carrying this handoff and is pending three "
    "fresh independent read-only exact-byte review tracks plus root reconciliation. No additional "
    "Candidate 78 evidence commit is a remaining action. Even unanimous approval creates no "
    "acceptance or execution authority."
)
POWERSHELL = (
    Path(os.environ["SYSTEMROOT"]) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
)
WINDOWS_POWERSHELL_ENV = {
    "PSModuleAnalysisCachePath": os.devnull,
    "SystemDrive": os.environ["SYSTEMDRIVE"],
    "SystemRoot": os.environ["SYSTEMROOT"],
    "WINDIR": os.environ["WINDIR"],
}
WINDOWS_PROCESS_COMMAND_LINE_LIMIT = 32_767
POWERSHELL_COMMAND_INVENTORY_PROGRAM = r"""
$path = [Console]::In.ReadToEnd()
if ([string]::IsNullOrWhiteSpace($path)) {
    throw "PowerShell parse path is unavailable."
}
$tokens = $null
$errors = $null
$tree = [System.Management.Automation.Language.Parser]::ParseFile(
    $path, [ref]$tokens, [ref]$errors
)
if (@($errors).Count -ne 0) {
    throw "PowerShell parse failed."
}
$commandAsts = @(
    $tree.FindAll(
        { param($node) $node -is [System.Management.Automation.Language.CommandAst] },
        $true
    )
)
if (@($commandAsts | Where-Object { $null -eq $_.GetCommandName() }).Count -ne 0) {
    throw "PowerShell command inventory contains an unresolved command."
}
$commands = @(
    $commandAsts | ForEach-Object { $_.GetCommandName() } | Sort-Object -Unique
)
$commands | ForEach-Object { [Console]::Out.WriteLine($_) }
"""
POWERSHELL_RUNTIME_GUARD_AST_PROGRAM = r"""
$source = [Console]::In.ReadToEnd()
$tokens = $null
$errors = $null
$tree = [System.Management.Automation.Language.Parser]::ParseInput(
    $source, [ref]$tokens, [ref]$errors
)
if (@($errors).Count -ne 0) {
    [Console]::Out.Write("PARSE_ERROR")
    return
}

$state = "EXACT"
if ($null -ne $tree.ScriptRequirements) {
    $state = "INEXACT"
}
if (
    @($tree.Attributes).Count -ne 0 -or
    @($tree.UsingStatements).Count -ne 0 -or
    $null -ne $tree.BeginBlock -or
    $null -ne $tree.ProcessBlock -or
    $null -ne $tree.DynamicParamBlock -or
    $null -ne $tree.CleanBlock -or
    -not $tree.EndBlock.Unnamed
) {
    $state = "INEXACT"
}
$typeDefinitions = @(
    $tree.FindAll(
        {
            param($node)
            $node -is [System.Management.Automation.Language.TypeDefinitionAst]
        },
        $true
    )
)
if ($typeDefinitions.Count -ne 0) {
    $state = "INEXACT"
}

$paramBlock = $tree.ParamBlock
if ($null -eq $paramBlock) {
    $state = "INEXACT"
}
else {
    $paramAttributes = @($paramBlock.Attributes)
    $cmdletBindingReflectionType = if ($paramAttributes.Count -eq 1) {
        $paramAttributes[0].TypeName.GetReflectionType()
    }
    else {
        $null
    }
    if (
        $paramAttributes.Count -ne 1 -or
        $paramAttributes[0].Extent.Text -cne '[CmdletBinding()]' -or
        $null -eq $cmdletBindingReflectionType -or
        $cmdletBindingReflectionType.FullName -cne
            'System.Management.Automation.CmdletBindingAttribute'
    ) {
        $state = "INEXACT"
    }
    $parameters = @($paramBlock.Parameters)
    $expectedParameterNames = @(
        'Mode',
        'Scenario',
        'RehearsalId',
        'UnexpectedArguments'
    )
    $expectedParameterTypes = @(
        'System.String',
        'System.String',
        'System.String',
        'System.Object[]'
    )
    $expectedParameterTypeConstraintNames = @(
        'string',
        'string',
        'string',
        'object[]'
    )
    $expectedParameterAttributes = @(
        'Parameter|ValidateSet|string',
        'Parameter|ValidateSet|string',
        'Parameter|ValidatePattern|string',
        'Parameter|object[]'
    )
    [string[]]$expectedScenarioValues = @(
        'success',
        'mutate_then_throw',
        'rule_drift',
        'filter_drift',
        'service_drift',
        'profile_drift',
        'continuous_rule_drift',
        'continuous_filter_drift',
        'continuous_service_drift',
        'continuous_profile_drift',
        'monitor_overrun',
        'policy_shape_tamper',
        'command_timeout',
        'hung_ordinary_command',
        'deadline_cadence_collision',
        'fast_schedule_capacity_boundary',
        'capacity_cap_plus_one',
        'completion_handoff_deadline_crossing',
        'deadline_revalidation_crossing',
        'delayed_permit_consumption',
        'deadline_permit_binding_mismatch',
        'batch_flush_deadline_crossing',
        'inventory_seal_failure',
        'parent_death',
        'parent_death_before_barrier',
        'parent_death_after_barrier',
        'parent_death_after_lease',
        'stale_lease',
        'replayed_lease',
        'fingerprint_mismatch',
        'skipped_revalidation',
        'duplicate_revalidation',
        'final_boundary_expiry',
        'authorization_file_mismatch',
        'identity_manifest_mismatch',
        'consumed_record_mismatch',
        'mutable_backend_replacement',
        'unexpected_evidence_artifact',
        'stale_state',
        'child_before_start',
        'cleanup_while_active',
        'command_descriptor_mutation',
        'child_identity_replay',
        'next_deadline_transition_pause',
        'posttermination_observation_failure',
        'job_reconciliation_nonconvergence'
    )
    if ($parameters.Count -ne $expectedParameterNames.Count) {
        $state = "INEXACT"
    }
    else {
        for ($index = 0; $index -lt $parameters.Count; $index++) {
            $parameter = $parameters[$index]
            $attributeNames = @(
                $parameter.Attributes | ForEach-Object { $_.TypeName.FullName }
            ) -join '|'
            if (
                $parameter.Name.VariablePath.UserPath -cne
                    $expectedParameterNames[$index] -or
                $parameter.StaticType.FullName -cne
                    $expectedParameterTypes[$index] -or
                $attributeNames -cne $expectedParameterAttributes[$index]
            ) {
                $state = "INEXACT"
            }
            $expectedAttributeCount = if ($index -eq 3) { 2 } else { 3 }
            if (@($parameter.Attributes).Count -ne $expectedAttributeCount) {
                $state = "INEXACT"
                continue
            }
            $parameterAttribute = $parameter.Attributes[0]
            $typeConstraint = $parameter.Attributes[-1]
            $parameterAttributeReflectionType =
                $parameterAttribute.TypeName.GetReflectionType()
            if (
                $parameterAttribute -isnot
                    [System.Management.Automation.Language.AttributeAst] -or
                $parameterAttribute.TypeName.FullName -cne 'Parameter' -or
                $null -eq $parameterAttributeReflectionType -or
                $parameterAttributeReflectionType.FullName -cne
                    'System.Management.Automation.ParameterAttribute' -or
                @($parameterAttribute.PositionalArguments).Count -ne 0 -or
                @($parameterAttribute.NamedArguments).Count -ne 1 -or
                $parameterAttribute.NamedArguments[0].ExpressionOmitted -or
                $parameterAttribute.NamedArguments[0].ArgumentName -cne
                    $(if ($index -eq 3) {
                        'ValueFromRemainingArguments'
                    }
                    else {
                        'Mandatory'
                    }) -or
                $parameterAttribute.NamedArguments[0].Argument -isnot
                    [System.Management.Automation.Language.VariableExpressionAst] -or
                $parameterAttribute.NamedArguments[0].Argument.VariablePath.UserPath -cne
                    'true' -or
                $typeConstraint -isnot
                    [System.Management.Automation.Language.TypeConstraintAst] -or
                $typeConstraint.TypeName.FullName -cne
                    $expectedParameterTypeConstraintNames[$index]
            ) {
                $state = "INEXACT"
            }
            if ($index -lt 3) {
                $validationAttribute = $parameter.Attributes[1]
                $expectedValidationType = if ($index -lt 2) {
                    'ValidateSet'
                }
                else {
                    'ValidatePattern'
                }
                $expectedValidationReflectionType = if ($index -lt 2) {
                    'System.Management.Automation.ValidateSetAttribute'
                }
                else {
                    'System.Management.Automation.ValidatePatternAttribute'
                }
                $validationAttributeReflectionType =
                    $validationAttribute.TypeName.GetReflectionType()
                [string[]]$expectedValidationValues = if ($index -eq 0) {
                    @('REHEARSE_TOOL')
                }
                elseif ($index -eq 1) {
                    $expectedScenarioValues
                }
                else {
                    @('^[a-z0-9](?:[a-z0-9-]{0,46}[a-z0-9])?$')
                }
                if (
                    $validationAttribute -isnot
                        [System.Management.Automation.Language.AttributeAst] -or
                    $validationAttribute.TypeName.FullName -cne $expectedValidationType -or
                    $null -eq $validationAttributeReflectionType -or
                    $validationAttributeReflectionType.FullName -cne
                        $expectedValidationReflectionType -or
                    @($validationAttribute.NamedArguments).Count -ne 0
                ) {
                    $state = "INEXACT"
                }
                $actualValidationValues = @(
                    $validationAttribute.PositionalArguments | ForEach-Object {
                        if (
                            $_ -isnot
                                [System.Management.Automation.Language.StringConstantExpressionAst]
                        ) {
                            $state = "INEXACT"
                        }
                        $_.Value
                    }
                )
                if ($actualValidationValues.Count -ne $expectedValidationValues.Count) {
                    $state = "INEXACT"
                }
                else {
                    for (
                        $valueIndex = 0;
                        $valueIndex -lt $expectedValidationValues.Count;
                        $valueIndex++
                    ) {
                        if (
                            $actualValidationValues[$valueIndex] -cne
                            $expectedValidationValues[$valueIndex]
                        ) {
                            $state = "INEXACT"
                        }
                    }
                }
            }
            if ($index -lt 3 -and $null -ne $parameter.DefaultValue) {
                $state = "INEXACT"
            }
            if (
                $index -eq 3 -and
                (
                    $null -eq $parameter.DefaultValue -or
                    $parameter.DefaultValue.Extent.Text -cne '@()'
                )
            ) {
                $state = "INEXACT"
            }
        }
    }
    $allowedParamNodeTypeNames = @(
        'ArrayExpressionAst',
        'AttributeAst',
        'NamedAttributeArgumentAst',
        'ParamBlockAst',
        'ParameterAst',
        'StatementBlockAst',
        'StringConstantExpressionAst',
        'TypeConstraintAst',
        'VariableExpressionAst'
    )
    $paramNodes = @($paramBlock.FindAll({ param($node) $true }, $true))
    foreach ($node in $paramNodes) {
        if ($node.GetType().Name -cnotin $allowedParamNodeTypeNames) {
            $state = "INEXACT"
        }
    }
    $parameterVariableNames = @(
        $paramNodes |
            Where-Object {
                $_ -is [System.Management.Automation.Language.VariableExpressionAst]
            } |
            Sort-Object { $_.Extent.StartOffset } |
            ForEach-Object { $_.VariablePath.UserPath }
    ) -join '|'
    if (
        $parameterVariableNames -cne
        'true|Mode|true|Scenario|true|RehearsalId|true|UnexpectedArguments'
    ) {
        $state = "INEXACT"
    }
    $normalizedParamBlock = $paramBlock.Extent.Text.Replace("`r`n", "`n")
    $paramBlockBytes = [System.Text.Encoding]::UTF8.GetBytes($normalizedParamBlock)
    $paramBlockSha256 = [System.BitConverter]::ToString(
        [System.Security.Cryptography.SHA256]::Create().ComputeHash($paramBlockBytes)
    ).Replace("-", "")
    if (
        $paramBlockBytes.Length -ne 1964 -or
        $paramBlockSha256 -cne
        '9C4CCFECF2B6232209A1532E7B2827279E253DA6C87919FBB4B0AF736CD248B5'
    ) {
        $state = "INEXACT"
    }
}
$statements = @($tree.EndBlock.Statements)
$anchorText = '$script:retainedIdentityReuses = 0'
$anchors = @(
    $statements | Where-Object {
        $_ -is [System.Management.Automation.Language.AssignmentStatementAst] -and
        $_.Extent.Text -ceq $anchorText
    }
)
if ($anchors.Count -ne 1) {
    $state = "INEXACT"
}

$anchor = if ($anchors.Count -eq 1) { $anchors[0] } else { $null }
$anchorIndex = -1
if ($null -ne $anchor) {
    for ($index = 0; $index -lt $statements.Count; $index++) {
        if ([object]::ReferenceEquals($statements[$index], $anchor)) {
            $anchorIndex = $index
            break
        }
    }
}

$expectedUnexpectedArgumentGuard = @(
    'if ($UnexpectedArguments.Count -ne 0) {',
    '    throw "Unexpected positional arguments are prohibited."',
    '}'
) -join "`n"
$expectedTypes = @(
    "IfStatementAst",
    "IfStatementAst",
    "AssignmentStatementAst",
    "IfStatementAst",
    "IfStatementAst",
    "IfStatementAst",
    "IfStatementAst"
)
if ($anchorIndex -ne 85 -or ($anchorIndex + 8) -ge $statements.Count) {
    $state = "INEXACT"
}
else {
    if (
        $statements[0] -isnot
        [System.Management.Automation.Language.AssignmentStatementAst] -or
        $statements[0].Extent.Text -cne '$ErrorActionPreference = "Stop"' -or
        $statements[1] -isnot [System.Management.Automation.Language.PipelineAst] -or
        $statements[1].Extent.Text -cne 'Set-StrictMode -Version Latest' -or
        $statements[2] -isnot [System.Management.Automation.Language.IfStatementAst] -or
        $statements[2].Extent.Text.Replace("`r`n", "`n") -cne
        $expectedUnexpectedArgumentGuard
    ) {
        $state = "INEXACT"
    }
    for ($index = 3; $index -le $anchorIndex; $index++) {
        $statement = $statements[$index]
        if (
            $statement -isnot
            [System.Management.Automation.Language.AssignmentStatementAst] -or
            $statement.Left -isnot
            [System.Management.Automation.Language.VariableExpressionAst] -or
            $statement.Operator.ToString() -cne "Equals"
        ) {
            $state = "INEXACT"
        }
    }
    $expectedAssignmentTargetText = (
        '$expectedRoot|$projectRoot|$brokerPath|$brokerInterpreterPath|' +
        '$syntheticChildPath|$reportsPath|$boundaryBase|$utf8|$maxRecordBytes|' +
        '$maxGoverningIdentityBytes|$commandMaximumDurationMilliseconds|' +
        '$firstCommandReadinessTimeoutMilliseconds|' +
        '$jobReconciliationTimeoutMilliseconds|' +
        '$monitorOverrunReconciliationTimeoutMilliseconds|' +
        '$failurePublicationExitBudgetMilliseconds|$commandDescriptorSchema|' +
        '$deadlineTransitionPermitSchema|$childIdentityScheme|' +
        '$frozenCommandProfileId|$frozenCommandCreationFlags|' +
        '$shortFixtureDeadlineMilliseconds|$transitionFixtureDeadlineMilliseconds|' +
        '$batchFlushFixtureDeadlineMilliseconds|$timeoutScenarioRegistrySha256|' +
        '$shortFixtureDeadlineScenarioRegistrySha256|' +
        '$transitionFixtureDeadlineScenarioRegistrySha256|' +
        '$timeoutScenarios|$shortFixtureDeadlineScenarios|' +
        '$transitionFixtureDeadlineScenarios|' +
        '$continuousCadenceMilliseconds|$capacityMaximumCommands|' +
        '$capacityMaximumSamplesPerCommand|$capacityMaximumSamplesTotal|' +
        '$capacitySamplesPerBatch|$capacityFixtureSamplesPerBatch|' +
        '$fullBatchFixtureSamplesPerBatch|' +
        '$capacityMaximumBatchesPerCommand|' +
        '$capacityMaximumBatchesTotal|$capacityFixedPreInventoryRecords|' +
        '$capacityMaximumInventoryMembers|$capacityMaximumFinalJsonRecords|' +
        '$capacityHardRootEntryCap|$capacityHardEvidenceByteCeiling|' +
        '$capacityCalculatedEvidenceBytes|' +
        '$capacityCalculatedBrokerRetainedIdentityMax|' +
        '$capacityFixtureBrokerRetainedIdentityPeak|' +
        '$capacityFixtureCoordinatorRetainedIdentityPeak|' +
        '$capacityFixtureAggregateHandlePeakWithAuxiliary|' +
        '$capacityFixtureSamplesPerCommand|$capacityFixtureTotalSamples|' +
        '$capacityFixtureTotalBatches|$capacityFixtureInventoryMembers|' +
        '$capacityFixtureFinalJsonRecords|$capacityFixtureFinalPhaseByteBound|' +
        '$capacityMaximumStateRootCharacters|' +
        '$capacityMaximumDerivedPathCharacters|' +
        '$capacityMaximumRehearsalIdCharacters|$capacityHardPathCharacters|' +
        '$capacityRetainedIdentityCapPerProcess|' +
        '$capacityAuxiliaryHandleCapPerProcess|' +
        '$capacityAggregateSupervisoryHandleCap|' +
        '$commandDeadlineDurationMilliseconds|$commandDeadlinePolicy|' +
        '$stateRoot|$jobHandle|$brokerProcess|$currentChild|$ownsStateRoot|' +
        '$terminalSlotToken|$stopSlotToken|$temporaryDirectory|' +
        '$temporaryDirectoryIdentity|$syntheticDestination|' +
        '$syntheticDestinationIdentity|$coordinatorStage|$pathIdentityRegistry|' +
        '$script:createOnceCommittedFailure|$script:createOnceRecoveryIdentities|' +
        '$script:pendingCreateOnceRecoveryIdentity|' +
        '$script:retainedIdentityPeak|$script:retainedIdentityNewAcquisitions|' +
        '$script:retainedIdentityReleases|$script:retainedIdentityReuses'
    )
    $expectedAssignmentTargets = $expectedAssignmentTargetText.Split('|')
    for ($offset = 0; $offset -lt $expectedAssignmentTargets.Count; $offset++) {
        if (
            $statements[3 + $offset].Left.Extent.Text -cne
            $expectedAssignmentTargets[$offset]
        ) {
            $state = "INEXACT"
        }
    }
    $expectedCriticalAssignments = @(
        '$expectedRoot = "C:\Projects\Market Rotation Intelligence Engine"',
        '$projectRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path',
        '$brokerPath = Join-Path $projectRoot "scripts\ir_r1_no_egress_broker.ps1"',
        '$brokerInterpreterPath = Join-Path $PSHOME "powershell.exe"',
        '$syntheticChildPath = Join-Path $PSHOME "powershell.exe"'
    )
    for ($offset = 0; $offset -lt $expectedCriticalAssignments.Count; $offset++) {
        if ($statements[3 + $offset].Extent.Text -cne $expectedCriticalAssignments[$offset]) {
            $state = "INEXACT"
        }
    }
    for ($index = 0; $index -le $anchorIndex; $index++) {
        if (-not [object]::ReferenceEquals($statements[$index].Parent, $tree.EndBlock)) {
            $state = "INEXACT"
        }
    }
    for ($offset = 0; $offset -lt $expectedTypes.Count; $offset++) {
        if (
            $statements[$anchorIndex + $offset + 1].GetType().Name -cne
            $expectedTypes[$offset]
        ) {
            $state = "INEXACT"
        }
    }
    $following = $statements[$anchorIndex + 8]
    if (
        $following -isnot [System.Management.Automation.Language.FunctionDefinitionAst] -or
        $following.Name -cne "Assert-NoReparseChain"
    ) {
        $state = "INEXACT"
    }
}

$allowedNodeTypeNames = @(
    "ArrayExpressionAst",
    "ArrayLiteralAst",
    "AssignmentStatementAst",
    "BinaryExpressionAst",
    "CommandAst",
    "CommandExpressionAst",
    "CommandParameterAst",
    "ConstantExpressionAst",
    "IfStatementAst",
    "MemberExpressionAst",
    "ParenExpressionAst",
    "PipelineAst",
    "StatementBlockAst",
    "StringConstantExpressionAst",
    "ThrowStatementAst",
    "TypeExpressionAst",
    "VariableExpressionAst"
)
$expectedCommandTexts = @(
    'Set-StrictMode -Version Latest',
    'Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")',
    'Join-Path $PSScriptRoot ".."',
    'Join-Path $projectRoot "scripts\ir_r1_no_egress_broker.ps1"',
    'Join-Path $PSHOME "powershell.exe"',
    'Join-Path $PSHOME "powershell.exe"',
    'Join-Path $projectRoot "reports"',
    'Join-Path $projectRoot "reports\ir-s1-boundary"',
    'New-Object System.Text.UTF8Encoding($false, $true)',
    'New-Object ''System.Collections.Generic.Dictionary[string,object]'' ([System.StringComparer]::OrdinalIgnoreCase)'
)
$expectedBinaryTexts = @(
    '$UnexpectedArguments.Count -ne 0',
    '$Scenario -ceq "batch_flush_deadline_crossing"',
    '$Scenario -in $transitionFixtureDeadlineScenarios',
    '$Scenario -in $shortFixtureDeadlineScenarios',
    '$Scenario -in $shortFixtureDeadlineScenarios',
    (
        '$Scenario -in $shortFixtureDeadlineScenarios -or' + "`n" +
            '    $Scenario -in $transitionFixtureDeadlineScenarios'
    ),
    '$Scenario -in $transitionFixtureDeadlineScenarios'
)
$expectedMemberTexts = @(
    '$UnexpectedArguments.Count',
    '(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path',
    '[System.StringComparer]::OrdinalIgnoreCase'
)

$preAnchorNodes = @()
$definedVariables = @(
    "UnexpectedArguments",
    "Scenario",
    "PSScriptRoot",
    "PSHOME",
    "false",
    "true",
    "null"
)
if ($anchorIndex -eq 85) {
    for ($index = 0; $index -le $anchorIndex; $index++) {
        $statement = $statements[$index]
        $statementNodes = @(
            $statements[$index].FindAll({ param($node) $true }, $true)
        )
        $preAnchorNodes += $statementNodes
        foreach ($node in $statementNodes) {
            if ($node.GetType().Name -cnotin $allowedNodeTypeNames) {
                $state = "INEXACT"
            }
            if ($node -is [System.Management.Automation.Language.VariableExpressionAst]) {
                $isAssignmentTarget = (
                    $statement -is
                    [System.Management.Automation.Language.AssignmentStatementAst] -and
                    [object]::ReferenceEquals($node, $statement.Left)
                )
                if (
                    -not $isAssignmentTarget -and
                    $node.VariablePath.UserPath -cnotin $definedVariables
                ) {
                    $state = "INEXACT"
                }
            }
        }
        if (
            $statement -is
            [System.Management.Automation.Language.AssignmentStatementAst] -and
            $statement.Left -is
            [System.Management.Automation.Language.VariableExpressionAst]
        ) {
            $definedVariables += $statement.Left.VariablePath.UserPath
        }
    }
}

$assignmentNodes = @(
    $preAnchorNodes |
        Where-Object {
            $_ -is [System.Management.Automation.Language.AssignmentStatementAst]
        }
)
if ($assignmentNodes.Count -ne 84) {
    $state = "INEXACT"
}

$ifStatements = @(
    $preAnchorNodes |
        Where-Object { $_ -is [System.Management.Automation.Language.IfStatementAst] } |
        Sort-Object { $_.Extent.StartOffset }
)
$durationIfStatements = @(
    $statements[64].FindAll(
        { param($node) $node -is [System.Management.Automation.Language.IfStatementAst] },
        $true
    )
)
$policyIfStatements = @(
    $statements[65].FindAll(
        { param($node) $node -is [System.Management.Automation.Language.IfStatementAst] },
        $true
    )
)
if (
    $ifStatements.Count -ne 3 -or
    $durationIfStatements.Count -ne 1 -or
    $policyIfStatements.Count -ne 1 -or
    -not [object]::ReferenceEquals($ifStatements[0], $statements[2]) -or
    -not [object]::ReferenceEquals($ifStatements[1], $durationIfStatements[0]) -or
    -not [object]::ReferenceEquals($ifStatements[2], $policyIfStatements[0])
) {
    $state = "INEXACT"
}

$commands = @(
    $preAnchorNodes |
        Where-Object { $_ -is [System.Management.Automation.Language.CommandAst] } |
        Sort-Object { $_.Extent.StartOffset }
)
if ($commands.Count -ne $expectedCommandTexts.Count) {
    $state = "INEXACT"
}
else {
    for ($index = 0; $index -lt $commands.Count; $index++) {
        if (
            $null -eq $commands[$index].GetCommandName() -or
            $commands[$index].Extent.Text -cne $expectedCommandTexts[$index]
        ) {
            $state = "INEXACT"
        }
    }
}

$binaryExpressions = @(
    $preAnchorNodes |
        Where-Object { $_ -is [System.Management.Automation.Language.BinaryExpressionAst] } |
        Sort-Object { $_.Extent.StartOffset }, { $_.Extent.EndOffset }
)
if ($binaryExpressions.Count -ne $expectedBinaryTexts.Count) {
    $state = "INEXACT"
}
else {
    for ($index = 0; $index -lt $binaryExpressions.Count; $index++) {
        if (
            $binaryExpressions[$index].Extent.Text.Replace("`r`n", "`n") -cne
            $expectedBinaryTexts[$index]
        ) {
            $state = "INEXACT"
        }
    }
}

$memberExpressions = @(
    $preAnchorNodes |
        Where-Object { $_ -is [System.Management.Automation.Language.MemberExpressionAst] } |
        Sort-Object { $_.Extent.StartOffset }
)
if ($memberExpressions.Count -ne $expectedMemberTexts.Count) {
    $state = "INEXACT"
}
else {
    for ($index = 0; $index -lt $memberExpressions.Count; $index++) {
        if ($memberExpressions[$index].Extent.Text -cne $expectedMemberTexts[$index]) {
            $state = "INEXACT"
        }
    }
}

$typeExpressions = @(
    $preAnchorNodes |
        Where-Object { $_ -is [System.Management.Automation.Language.TypeExpressionAst] }
)
if (
    $typeExpressions.Count -ne 1 -or
    $typeExpressions[0].Extent.Text -cne '[System.StringComparer]'
) {
    $state = "INEXACT"
}

$throws = @(
    $preAnchorNodes |
        Where-Object { $_ -is [System.Management.Automation.Language.ThrowStatementAst] }
)
if (
    $throws.Count -ne 1 -or
    $throws[0].Extent.Text -cne 'throw "Unexpected positional arguments are prohibited."'
) {
    $state = "INEXACT"
}

$traps = @(
    $tree.FindAll(
        { param($node) $node -is [System.Management.Automation.Language.TrapStatementAst] },
        $true
    )
)
foreach ($trap in $traps) {
    $ancestor = $trap.Parent
    $insideFunction = $false
    while ($null -ne $ancestor) {
        if ($ancestor -is [System.Management.Automation.Language.FunctionDefinitionAst]) {
            $insideFunction = $true
            break
        }
        $ancestor = $ancestor.Parent
    }
    if (-not $insideFunction) {
        $state = "INEXACT"
    }
}

[Console]::Out.Write($state)
"""

EXPECTED_CHECKPOINT = "PHASE_3D_PROJECT_LOCAL_RUNTIME_SUPPLY_DESIGN"
EXPECTED_TOOL_VERSION = "0.1.0a0"
FROZEN_CORE_IDENTITIES = {
    "scripts/invoke_ir_r1_offline_verification.ps1": (
        243634,
        "7F80A06F9FE762A1719CC507FFDD652AE687BCB909CE7B39EEC34B3CCBDB3AF9",
    ),
    "scripts/ir_r1_no_egress_broker.ps1": (
        435826,
        "27E63840BF97509096ED3A13A11B90BE6177ECD12B14C82AE42F80AE9F383FDE",
    ),
    "tests/test_ir_s1_boundary_adversarial.py": (
        503426,
        "3A0D1134753152438FF21CCEAC2EE9D1C7A4815CEC29D0571055E0B70DBF7378",
    ),
}


def _entry_allowlist(security_script: str, relative_path: str) -> tuple[str, ...]:
    reviewed_path = relative_path.replace("/", "\\")
    expected_command_count = {
        "scripts/invoke_ir_r1_offline_verification.ps1": 37,
        "scripts/ir_r1_no_egress_broker.ps1": 81,
    }[relative_path]
    entry_contract = re.search(
        rf'Path = Join-Path \$projectRoot "{re.escape(reviewed_path)}"'
        rf"\s*ExpectedCommandCount = {expected_command_count}\s*"
        r"\s*Parameters = @\([^\n]+\)\s*"
        r"AllowedCommands = @\((?P<commands>.*?)\n\s*\)\n\s*}",
        security_script,
        flags=re.DOTALL,
    )
    assert entry_contract is not None
    commands = re.findall(
        r'^\s*"([A-Za-z][A-Za-z0-9-]+)",?\s*$',
        entry_contract.group("commands"),
        flags=re.MULTILINE,
    )
    return tuple(commands)


def _frozen_file_contracts(security_script: str) -> dict[str, tuple[int, str]]:
    pattern = re.compile(
        r'Path = Join-Path \$projectRoot "(?P<path>(?:scripts|tests)\\[^"]+)"\s*'
        r"ByteCount = \[long\](?P<byte_count>[0-9]+)\s*"
        r'Sha256 = "(?P<sha256>[A-F0-9]{64})"'
    )
    return {
        match.group("path").replace("\\", "/"): (
            int(match.group("byte_count")),
            match.group("sha256"),
        )
        for match in pattern.finditer(security_script)
    }


def _focused_test_inventory(check_script: str) -> tuple[str, ...]:
    inventory_block = re.search(
        r"\$irS1FocusedTests = @\((?P<nodes>.*?)\n\)",
        check_script,
        flags=re.DOTALL,
    )
    assert inventory_block is not None
    return tuple(
        re.findall(
            r'^\s*"([^"]+)",?\s*$',
            inventory_block.group("nodes"),
            flags=re.MULTILINE,
        )
    )


def _powershell_command_inventory(path: Path) -> tuple[str, ...]:
    completed = subprocess.run(
        [
            str(POWERSHELL),
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            POWERSHELL_COMMAND_INVENTORY_PROGRAM,
        ],
        cwd=ROOT,
        env=WINDOWS_POWERSHELL_ENV,
        input=str(path),
        capture_output=True,
        check=False,
        text=True,
        encoding="utf-8",
        timeout=10,
    )
    assert completed.returncode == 0, completed.stderr
    return tuple(line for line in completed.stdout.splitlines() if line)


def _run_windows_powershell_program(program: str) -> subprocess.CompletedProcess[str]:
    encoded_command = base64.b64encode(program.encode("utf-16-le")).decode("ascii")
    return subprocess.run(
        [
            str(POWERSHELL),
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-EncodedCommand",
            encoded_command,
        ],
        cwd=ROOT,
        env=WINDOWS_POWERSHELL_ENV,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        text=True,
        encoding="utf-8",
        timeout=10,
    )


def _windows_powershell_file_command(script_path: Path) -> tuple[str, ...]:
    return (
        str(POWERSHELL),
        "-NoLogo",
        "-NoProfile",
        "-NonInteractive",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        str(script_path),
    )


def _windows_process_command_line_length(command: tuple[str, ...]) -> int:
    command_line = subprocess.list2cmdline(command)
    return len(command_line.encode("utf-16-le", errors="strict")) // 2 + 1


def _run_windows_powershell_file(script_path: Path) -> subprocess.CompletedProcess[str]:
    command = _windows_powershell_file_command(script_path)
    command_line_length = _windows_process_command_line_length(command)
    if command_line_length > WINDOWS_PROCESS_COMMAND_LINE_LIMIT:
        raise AssertionError(
            "Windows PowerShell file command exceeds the Windows process command-line limit."
        )
    return subprocess.run(
        command,
        cwd=ROOT,
        env=WINDOWS_POWERSHELL_ENV,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        text=True,
        encoding="utf-8",
        timeout=10,
    )


def _entry_contract_function(security_source: str) -> str:
    start_marker = "function Test-IrS1EntryContracts {"
    end_marker = "\nfunction Compare-IrS1UnicodeScalarString {"
    assert security_source.count(start_marker) == 1
    assert security_source.count(end_marker) == 1
    start = security_source.index(start_marker)
    end = security_source.index(end_marker, start)
    return security_source[start:end]


def _ordinal_index_helper_function(security_source: str) -> str:
    start_marker = "function Get-IrS1OrdinalIndexAfter {"
    end_marker = "\nif ($projectRoot -cne $expectedRoot) {"
    assert security_source.count(start_marker) == 1
    assert security_source.count(end_marker) == 1
    start = security_source.index(start_marker)
    end = security_source.index(end_marker, start)
    return security_source[start:end]


def _captured_process_function(check_source: str) -> str:
    start_marker = "function Invoke-IrS1CapturedProcess {"
    end_marker = "\nfunction Invoke-IrS1FocusedPytestGate {"
    assert check_source.count(start_marker) == 1
    assert check_source.count(end_marker) == 1
    start = check_source.index(start_marker)
    end = check_source.index(end_marker, start)
    return check_source[start:end]


def _focused_pytest_gate_function(check_source: str) -> str:
    start_marker = "function Invoke-IrS1FocusedPytestGate {"
    end_marker = "\n$irS1FocusedTests = @("
    assert check_source.count(start_marker) == 1
    assert check_source.count(end_marker) == 1
    start = check_source.index(start_marker)
    end = check_source.index(end_marker, start)
    return check_source[start:end]


def _doctor_result_block(security_source: str) -> str:
    start_marker = "    if ($doctorInvocation.ExitCode -ne 0) {"
    end_marker = '\n\n    Write-Host "MRIE security and secret checks passed."'
    assert security_source.count(start_marker) == 1
    assert security_source.count(end_marker) == 1
    start = security_source.index(start_marker)
    end = security_source.index(end_marker, start)
    return security_source[start:end]


def _replace_once(source: str, old: str, new: str) -> str:
    assert source.count(old) == 1
    return source.replace(old, new, 1)


def _powershell_runtime_guard_ast_state(
    coordinator_source: str,
    *,
    parser_program: str = POWERSHELL_RUNTIME_GUARD_AST_PROGRAM,
) -> str:
    command = (
        str(POWERSHELL),
        "-NoLogo",
        "-NoProfile",
        "-NonInteractive",
        "-Command",
        parser_program,
    )
    if _windows_process_command_line_length(command) > WINDOWS_PROCESS_COMMAND_LINE_LIMIT:
        return "PARSER_FAILURE"
    completed = subprocess.run(
        command,
        cwd=ROOT,
        env=WINDOWS_POWERSHELL_ENV,
        input=coordinator_source,
        capture_output=True,
        check=False,
        text=True,
        encoding="utf-8",
        timeout=10,
    )
    if completed.returncode != 0:
        return "PARSER_FAILURE"
    state = completed.stdout.strip()
    if state not in {"EXACT", "INEXACT", "PARSE_ERROR"}:
        return "PARSER_FAILURE"
    return state


def _runtime_path_guard_contract_results(
    coordinator_source: str,
    *,
    ast_state: str | None = None,
) -> tuple[tuple[str, bool], ...]:
    if ast_state is None:
        ast_state = _powershell_runtime_guard_ast_state(coordinator_source)
    start_marker = "$script:retainedIdentityReuses = 0\n"
    end_marker = "\nfunction Assert-NoReparseChain {"
    expected = r"""
if (
    $failurePublicationExitBudgetMilliseconds -ne
        ($monitorOverrunReconciliationTimeoutMilliseconds +
            (2 * $jobReconciliationTimeoutMilliseconds) + 2000) -or
    $failurePublicationExitBudgetMilliseconds -le $jobReconciliationTimeoutMilliseconds
) {
    throw "The failure-publication exit budget is inconsistent."
}
if ($projectRoot -cne $expectedRoot) {
    throw "MRIE root mismatch."
}
$expectedWindowsPowerShell = Join-Path $env:SystemRoot "System32\WindowsPowerShell\v1.0\powershell.exe"
if (
    -not [string]::Equals(
        [System.IO.Path]::GetFullPath($brokerInterpreterPath),
        [System.IO.Path]::GetFullPath($expectedWindowsPowerShell),
        [System.StringComparison]::OrdinalIgnoreCase
    ) -or
    -not [string]::Equals(
        [System.IO.Path]::GetFullPath($syntheticChildPath),
        [System.IO.Path]::GetFullPath($expectedWindowsPowerShell),
        [System.StringComparison]::OrdinalIgnoreCase
    )
) {
    throw "The Windows PowerShell runtime identity is invalid."
}
if (-not [System.IO.File]::Exists($brokerPath)) {
    throw "The exact IR-S1 broker entry path is unavailable."
}
if (-not [System.IO.File]::Exists($brokerInterpreterPath)) {
    throw "The exact broker interpreter is unavailable."
}
if (-not [System.IO.File]::Exists($syntheticChildPath)) {
    throw "The exact synthetic-child executable is unavailable."
}
"""
    start_marker_is_sole = coordinator_source.count(start_marker) == 1
    end_marker_is_sole = coordinator_source.count(end_marker) == 1
    start_marker_index = coordinator_source.find(start_marker)
    end_marker_index = coordinator_source.find(end_marker)
    marker_order_is_exact = (
        start_marker_is_sole and end_marker_is_sole and 0 <= start_marker_index < end_marker_index
    )
    if marker_order_is_exact:
        start = start_marker_index + len(start_marker)
        end = end_marker_index
        reviewed_prefix = coordinator_source[:end].encode("utf-8")
        actual = coordinator_source[start:end]
        reviewed_prefix_bytes_are_exact = len(reviewed_prefix) == 8464
        reviewed_prefix_sha256_is_exact = (
            hashlib.sha256(reviewed_prefix).hexdigest().upper()
            == "2BAB307F037F426D1B416822FB401A6EB4F4F9AB5467671045E5DE98E22E6B19"
        )
        extracted_guard_is_exact = actual == expected
    else:
        reviewed_prefix_bytes_are_exact = False
        reviewed_prefix_sha256_is_exact = False
        extracted_guard_is_exact = False
    return (
        ("ast.exact", ast_state == "EXACT"),
        ("marker.start_sole", start_marker_is_sole),
        ("marker.end_sole", end_marker_is_sole),
        ("marker.order", marker_order_is_exact),
        ("reviewed_prefix.bytes", reviewed_prefix_bytes_are_exact),
        ("reviewed_prefix.sha256", reviewed_prefix_sha256_is_exact),
        ("guard.extracted_text", extracted_guard_is_exact),
    )


def _runtime_path_guard_contract_state(coordinator_source: str) -> str:
    ast_state = _powershell_runtime_guard_ast_state(coordinator_source)
    if ast_state != "EXACT":
        return ast_state
    results = _runtime_path_guard_contract_results(
        coordinator_source,
        ast_state=ast_state,
    )
    return (
        "EXACT"
        if len(results) == 7
        and len({name for name, _passed in results}) == 7
        and all(passed for _name, passed in results)
        else "INEXACT"
    )


def _runtime_path_guard_contract_is_exact(coordinator_source: str) -> bool:
    return _runtime_path_guard_contract_state(coordinator_source) == "EXACT"


def _parent_death_cleanup_contract_is_exact(adversarial_source: str) -> bool:
    source_bytes = adversarial_source.encode("utf-8")
    if len(source_bytes) != 503426:
        return False
    if hashlib.sha256(source_bytes).hexdigest().upper() != (
        "3A0D1134753152438FF21CCEAC2EE9D1C7A4815CEC29D0571055E0B70DBF7378"
    ):
        return False
    try:
        tree = ast.parse(adversarial_source)
    except SyntaxError:
        return False
    return _parent_death_cleanup_structure_is_exact(tree, adversarial_source)


def _parent_death_cleanup_structure_is_exact(
    tree: ast.Module,
    adversarial_source: str,
) -> bool:
    expected_imports = ast.parse(
        """
from __future__ import annotations

import ctypes
import hashlib
import json
import os
import re
import stat
import subprocess
import time
import unicodedata
from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
"""
    ).body
    actual_imports = [node for node in tree.body if isinstance(node, (ast.Import, ast.ImportFrom))]
    if [ast.dump(node) for node in actual_imports] != [ast.dump(node) for node in expected_imports]:
        return False
    expected_pytest_import = ast.Import(names=[ast.alias(name="pytest")])
    exact_pytest_imports = [
        node
        for node in tree.body
        if isinstance(node, ast.Import) and ast.dump(node) == ast.dump(expected_pytest_import)
    ]
    if len(exact_pytest_imports) != 1:
        return False
    authorized_pytest_import = exact_pytest_imports[0]
    pytest_alias_bindings: list[tuple[ast.Import | ast.ImportFrom, ast.alias]] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Import, ast.ImportFrom)):
            continue
        for alias in node.names:
            if isinstance(node, ast.Import):
                bound_name = alias.asname or alias.name.split(".", maxsplit=1)[0]
            else:
                bound_name = alias.asname or alias.name
            if bound_name == "pytest":
                pytest_alias_bindings.append((node, alias))
    if len(pytest_alias_bindings) != 1:
        return False
    if pytest_alias_bindings[0][0] is not authorized_pytest_import:
        return False
    if any(
        not isinstance(
            node,
            (ast.Expr, ast.Import, ast.ImportFrom, ast.Assign, ast.FunctionDef),
        )
        for node in tree.body
    ):
        return False
    top_level_expressions = [node for node in tree.body if isinstance(node, ast.Expr)]
    if len(top_level_expressions) != 1:
        return False
    if not (
        isinstance(top_level_expressions[0].value, ast.Constant)
        and isinstance(top_level_expressions[0].value.value, str)
    ):
        return False
    top_level_assignment_calls = [
        call
        for statement in tree.body
        if isinstance(statement, (ast.Assign, ast.AnnAssign))
        for call in ast.walk(statement.value)
        if isinstance(call, ast.Call)
    ]
    if any(
        not (
            (isinstance(call.func, ast.Name) and call.func.id in {"Path", "frozenset"})
            or (
                isinstance(call.func, ast.Attribute)
                and call.func.attr == "resolve"
                and isinstance(call.func.value, ast.Call)
                and isinstance(call.func.value.func, ast.Name)
                and call.func.value.func.id == "Path"
            )
        )
        for call in top_level_assignment_calls
    ):
        return False
    if len(top_level_assignment_calls) != 9:
        return False
    expected_module_binding_surface = re.findall(
        r"\S+",
        """
A:ROOT A:COORDINATOR A:BROKER A:BOUNDARY_BASE A:WINDOWS_ROOT A:POWERSHELL A:COMMAND
A:GOVERNING_IDENTITY_PATHS A:SCENARIOS A:COMMAND_MAXIMUM_DURATION_MILLISECONDS
A:FIRST_COMMAND_READINESS_TIMEOUT_MILLISECONDS A:JOB_RECONCILIATION_TIMEOUT_MILLISECONDS
A:COMMAND_DESCRIPTOR_SCHEMA A:DEADLINE_TRANSITION_PERMIT_SCHEMA A:CHILD_IDENTITY_SCHEME
A:SHORT_FIXTURE_DEADLINE_MILLISECONDS A:TRANSITION_FIXTURE_DEADLINE_MILLISECONDS
A:BATCH_FLUSH_FIXTURE_DEADLINE_MILLISECONDS
A:TIMEOUT_SCENARIO_REGISTRY
A:TIMEOUT_SCENARIO_REGISTRY_SHA256 A:TIMEOUT_SCENARIOS
A:SHORT_FIXTURE_DEADLINE_SCENARIO_REGISTRY
A:SHORT_FIXTURE_DEADLINE_SCENARIO_REGISTRY_SHA256 A:SHORT_FIXTURE_DEADLINE_SCENARIOS
A:TRANSITION_FIXTURE_DEADLINE_SCENARIO_REGISTRY
A:TRANSITION_FIXTURE_DEADLINE_SCENARIO_REGISTRY_SHA256
A:TRANSITION_FIXTURE_DEADLINE_SCENARIOS
A:CAPACITY_MAXIMUM_COMMANDS A:CAPACITY_MAXIMUM_SAMPLES_PER_COMMAND
A:CAPACITY_MAXIMUM_SAMPLES_TOTAL A:CAPACITY_SAMPLES_PER_BATCH
A:CAPACITY_FIXTURE_SAMPLES_PER_BATCH
A:CAPACITY_MAXIMUM_BATCHES_PER_COMMAND A:CAPACITY_MAXIMUM_BATCHES_TOTAL
A:CAPACITY_FIXED_PREINVENTORY_RECORDS A:CAPACITY_MAXIMUM_INVENTORY_MEMBERS
A:CAPACITY_MAXIMUM_FINAL_JSON_RECORDS A:CAPACITY_HARD_ROOT_ENTRY_CAP
A:CAPACITY_HARD_EVIDENCE_BYTE_CEILING A:CAPACITY_CALCULATED_EVIDENCE_BYTES
A:CAPACITY_CALCULATED_BROKER_RETAINED_IDENTITY_MAX
A:CAPACITY_FIXTURE_BROKER_RETAINED_IDENTITY_PEAK
A:CAPACITY_FIXTURE_COORDINATOR_RETAINED_IDENTITY_PEAK
A:CAPACITY_FIXTURE_AGGREGATE_HANDLE_PEAK_WITH_AUXILIARY A:CAPACITY_FIXTURE_INVENTORY_MEMBERS
A:CAPACITY_FIXTURE_FINAL_JSON_RECORDS A:CAPACITY_FIXTURE_FINAL_PHASE_BYTE_BOUND
A:CAPACITY_MAXIMUM_STATE_ROOT_CHARACTERS A:CAPACITY_MAXIMUM_DERIVED_PATH_CHARACTERS
A:CAPACITY_HARD_PATH_CHARACTERS A:IMMEDIATE_DRIFT_SCENARIOS A:CONTINUOUS_DRIFT_SCENARIOS
A:DRIFT_HASH_MISMATCHES A:LEASE_REJECTION_REASONS A:LEASE_TERMINAL_REASONS
A:LEASE_REJECTION_ORDINALS A:BOUNDED_FAILURE_SCENARIOS A:BOUNDED_FAILURE_DETAILS
A:BROKER_FAILURE_DIAGNOSTIC_KEYS A:BROKER_FAILURE_DIAGNOSTIC_STAGES
A:BOUNDED_FAILURE_DIAGNOSTIC_STAGES A:BOUNDED_FAILURE_ORIGINAL_MESSAGES
A:BROKER_FAILURE_DIAGNOSTIC_MAXIMUM_BYTES A:BROKER_FAILURE_STDERR_MAXIMUM_BYTES
A:PARENT_DEATH_CASES A:AUTHORIZATION_BINDING_KEYS A:AUTHORIZATION_BOUND_RECORD_PATTERNS
A:RECORD_CONTRACT_SPECIFICATIONS A:LEASE_KEYS A:COMMAND_DEADLINE_KEYS A:COMMAND_DESCRIPTOR_KEYS
A:CHILD_READY_KEYS A:CLEANUP_REFUSAL_KEYS A:COMMAND_TIMEOUT_KEYS A:JOB_RECONCILIATION_RECEIPT_KEYS
A:TIMEOUT_PROPAGATION_KEYS A:PRESTART_KEYS A:BARRIER_KEYS A:FINGERPRINT_COMPONENTS
A:MONITOR_OVERRUN_KEYS A:DRIFT_INJECTION_KEYS A:INTENDED_OPERATION_KEYS A:RULE_KEYS
A:RULE_OPERATION_KEYS A:ACTIVE_STORE_RULE_KEYS A:FILTER_COLLECTION_KEYS A:FILTER_RECORD_KEYS
A:SERVICE_KEYS A:PROFILE_KEYS A:MUTATION_INTENT_KEYS A:RULE_DISPOSITION_KEYS
A:RULE_FINAL_SUCCESS_KEYS A:FAKE_CLEANUP_KEYS A:EVIDENCE_ITEM_KEYS A:CONSUMED_LEASE_KEYS
A:OUTPUT_MANIFEST_KEYS A:COMMAND_OUTPUT_RECEIPT_KEYS A:COMMAND_OUTPUT_KEYS
A:COMMAND_COMPLETE_KEYS A:TERMINAL_KEYS F:_refresh_then_preserve_gate_owned_ir_s1_evidence
F:_minimal_environment F:_record_contract_manifest F:_matching_record_contracts
F:_validate_canonical_json F:_canonical_bytes F:_reject_duplicate_object_pairs
F:_canonical_capacity_sentinel
F:_assert_canonical_capacity_sentinels_match_every_exact_byte_bound F:_capacity_contract
F:_governing_identities F:_payload F:_state_root F:_coordinator_command F:_run_coordinator
F:_run_broker F:_wait_for_path F:_wait_for_process_exit F:_read_json F:_authorization_binding
F:_assert_authorization_binding F:_assert_present_authorization_bindings F:_hash_bundle
F:_expected_rule_operation F:_assert_production_operation_shape F:_assert_mutation_ledger
A:CONTINUOUS_REVALIDATION_BATCH_KEYS A:CONTINUOUS_REVALIDATION_SAMPLE_KEYS
F:_assert_continuous_revalidation F:_assert_job_reconciliation_receipt
F:_assert_command_timeout_evidence F:_assert_drift_injection F:_assert_recorded_processes_exited
F:_assert_local_cleanup_evidence F:_assert_timeout_propagation F:_assert_cleanup_evidence
F:_assert_broker_failure_diagnostic F:_assert_bounded_failure
F:_assert_record_contract_and_authorization F:_assert_command_deadline
F:_assert_invariant_specific_lease_rejection F:_assert_lease_chain F:_assert_output_manifest
F:_assert_evidence_inventory F:_assert_common_terminal F:_assert_output_slot_claims
F:test_canonical_json_v1_and_candidate23_exact_registries_are_frozen
F:test_exact_entry_paths_contain_every_rehearsal_scenario
F:test_inventory_seal_failure_is_nonterminal_and_leaves_no_postseal_evidence
F:test_capacity_cap_plus_one_is_rejected_before_state_or_authority
F:test_invariant_specific_broker_failures_are_bounded
F:test_parent_death_terminates_job_then_cleans_exact_fake_state
F:test_terminal_is_semantically_deterministic_for_equivalent_rehearsals
F:test_create_once_state_and_broker_request_replay_fail_closed
F:test_broker_rejects_non_derived_and_reparse_request_paths
F:test_entry_surface_is_rehearsal_only_and_contains_no_forbidden_operation
F:test_command_deadline_policy_has_no_optional_or_scenario_only_path
F:test_unknown_mode_scenario_and_extra_argument_are_rejected_before_state
""",
    )
    actual_module_binding_surface: list[str] = []
    for statement in tree.body:
        if isinstance(statement, ast.Assign):
            if not (
                len(statement.targets) == 1
                and isinstance(statement.targets[0], ast.Name)
                and isinstance(statement.targets[0].ctx, ast.Store)
            ):
                return False
            actual_module_binding_surface.append(f"A:{statement.targets[0].id}")
        elif isinstance(statement, ast.FunctionDef):
            actual_module_binding_surface.append(f"F:{statement.name}")
    if actual_module_binding_surface != expected_module_binding_surface:
        return False
    module_binding_names = tuple(
        item.split(":", maxsplit=1)[1] for item in actual_module_binding_surface
    )
    if len(module_binding_names) != 158 or len(set(module_binding_names)) != 158:
        return False
    if any(isinstance(node, (ast.Global, ast.Nonlocal, ast.NamedExpr)) for node in ast.walk(tree)):
        return False
    target_name = "test_parent_death_terminates_job_then_cleans_exact_fake_state"
    expected_governed_function_names = (
        "_minimal_environment",
        "_record_contract_manifest",
        "_matching_record_contracts",
        "_validate_canonical_json",
        "_canonical_bytes",
        "_reject_duplicate_object_pairs",
        "_capacity_contract",
        "_governing_identities",
        "_payload",
        "_state_root",
        "_coordinator_command",
        "_wait_for_path",
        "_wait_for_process_exit",
        "_read_json",
        "_authorization_binding",
        "_assert_authorization_binding",
        "_assert_present_authorization_bindings",
        "_hash_bundle",
        "_expected_rule_operation",
        "_assert_production_operation_shape",
        "_assert_mutation_ledger",
        "_assert_job_reconciliation_receipt",
        "_assert_recorded_processes_exited",
        "_assert_local_cleanup_evidence",
        "_assert_timeout_propagation",
        "_assert_cleanup_evidence",
        "_assert_record_contract_and_authorization",
        "_assert_evidence_inventory",
        "_assert_common_terminal",
        "_assert_output_slot_claims",
        target_name,
    )
    expected_governed_source_chunks = (
        r"""def _minimal_environment() -> dict[str, str]:
    return {'PSModulePath': str(POWERSHELL.parent / 'Modules'), 'SystemRoot': str(WINDOWS_ROOT), 'WINDIR': str(WINDOWS_ROOT)}
def _record_contract_manifest() -> dict[str, Any]:
    assert len(RECORD_CONTRACT_SPECIFICATIONS) == 41
    return {'records': [{'inventory_member': name_template not in {'evidence-inventory.json', 'terminal.json', 'rehearsal-output-manifest.json'}, 'max_count': CAPACITY_MAXIMUM_BATCHES_TOTAL if name_template == 'continuous-revalidation-batch-{batch4}.json' else CAPACITY_MAXIMUM_COMMANDS if '{ordinal4}' in name_template else 1, 'max_bytes': 65536, 'name_template': name_template, 'publication_stage': 'INVENTORY_SEALED' if name_template == 'evidence-inventory.json' else 'TERMINAL_WRITTEN' if name_template == 'terminal.json' else 'OUTPUT_WRITTEN' if name_template == 'rehearsal-output-manifest.json' else 'PRE_INVENTORY', 'schema': schema, 'transition': transition, 'writer': writer} for name_template, schema, writer, transition in RECORD_CONTRACT_SPECIFICATIONS], 'schema': 'mrie.ir_s1_record_contract_manifest.v3'}
def _matching_record_contracts(filename: str, manifest: dict[str, Any]) -> list[dict[str, Any]]:
    return [record for record in manifest['records'] if re.fullmatch(re.escape(record['name_template']).replace(re.escape('{ordinal4}'), '\\d{4}').replace(re.escape('{batch4}'), '\\d{4}'), filename)]
def _validate_canonical_json(value: object, *, depth: int=0, ancestors: set[int] | None=None) -> None:
    if depth > 12:
        raise ValueError('canonical JSON nesting exceeds depth 12')
    if ancestors is None:
        ancestors = set()
    if value is None or isinstance(value, bool):
        return
    if isinstance(value, str):
        if any((55296 <= ord(character) <= 57343 for character in value)):
            raise ValueError('canonical JSON strings require Unicode scalar values')
        return
    if isinstance(value, int):
        if not -2 ** 63 <= value <= 2 ** 63 - 1:
            raise ValueError('canonical JSON integers must fit signed int64')
        return
    if isinstance(value, (float, complex)):
        raise ValueError('canonical JSON prohibits floating-point values')
    if not isinstance(value, (list, dict)):
        raise TypeError('canonical JSON encountered an unsupported value type')
    identity = id(value)
    if identity in ancestors:
        raise ValueError('canonical JSON cyclic containers are prohibited')
    ancestors.add(identity)
    try:
        if isinstance(value, list):
            for item in value:
                _validate_canonical_json(item, depth=depth + 1, ancestors=ancestors)
            return
        for key, item in value.items():
            if not isinstance(key, str):
                raise TypeError('canonical JSON object keys must be strings')
            _validate_canonical_json(key, depth=depth + 1, ancestors=ancestors)
            _validate_canonical_json(item, depth=depth + 1, ancestors=ancestors)
    finally:
        ancestors.remove(identity)
def _canonical_bytes(value: object) -> bytes:
    _validate_canonical_json(value)
    return json.dumps(value, allow_nan=False, ensure_ascii=False, separators=(',', ':'), sort_keys=True).encode('utf-8')
def _reject_duplicate_object_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate canonical JSON object key')
        result[key] = value
    return result
def _capacity_contract() -> dict[str, Any]:
    frequency = ctypes.c_longlong()
    assert ctypes.windll.kernel32.QueryPerformanceFrequency(ctypes.byref(frequency))
    assert frequency.value > 0
    deadline_ticks = (COMMAND_MAXIMUM_DURATION_MILLISECONDS * frequency.value + 999) // 1000
    cadence_ticks = (500 * frequency.value + 999) // 1000
    calculated_samples = 1 + (deadline_ticks - 1) // cadence_ticks
    ordinary_calculated_batches = (calculated_samples + CAPACITY_SAMPLES_PER_BATCH - 1) // CAPACITY_SAMPLES_PER_BATCH
    fixture_calculated_batches = (calculated_samples + CAPACITY_FIXTURE_SAMPLES_PER_BATCH - 1) // CAPACITY_FIXTURE_SAMPLES_PER_BATCH
    calculated_batches = max(ordinary_calculated_batches, fixture_calculated_batches)
    assert calculated_samples == CAPACITY_MAXIMUM_SAMPLES_PER_COMMAND
    assert ordinary_calculated_batches == 1
    assert fixture_calculated_batches == 2
    assert calculated_batches == CAPACITY_MAXIMUM_BATCHES_PER_COMMAND
    assert CAPACITY_SAMPLES_PER_BATCH * 500 == COMMAND_MAXIMUM_DURATION_MILLISECONDS
    assert calculated_samples == CAPACITY_FIXTURE_SAMPLES_PER_BATCH + 1
    assert calculated_samples == 2 * 10
    assert CAPACITY_SAMPLES_PER_BATCH * cadence_ticks >= deadline_ticks
    return {'aggregate_supervisory_handle_cap': 288, 'auxiliary_handle_cap_per_process': 16, 'cadence_milliseconds': 500, 'cadence_ticks': str(cadence_ticks), 'calculated_broker_retained_identity_max': CAPACITY_CALCULATED_BROKER_RETAINED_IDENTITY_MAX, 'calculated_evidence_bytes': CAPACITY_CALCULATED_EVIDENCE_BYTES, 'calculated_max_samples_per_command': calculated_samples, 'capacity_fixture_aggregate_handle_peak_with_auxiliary': CAPACITY_FIXTURE_AGGREGATE_HANDLE_PEAK_WITH_AUXILIARY, 'capacity_fixture_broker_retained_identity_peak': CAPACITY_FIXTURE_BROKER_RETAINED_IDENTITY_PEAK, 'capacity_fixture_coordinator_retained_identity_peak': CAPACITY_FIXTURE_COORDINATOR_RETAINED_IDENTITY_PEAK, 'capacity_fixture_final_json_records': CAPACITY_FIXTURE_FINAL_JSON_RECORDS, 'capacity_fixture_final_phase_byte_bound': CAPACITY_FIXTURE_FINAL_PHASE_BYTE_BOUND, 'capacity_fixture_inventory_members': CAPACITY_FIXTURE_INVENTORY_MEMBERS, 'capacity_fixture_samples_per_command': CAPACITY_MAXIMUM_SAMPLES_PER_COMMAND, 'capacity_fixture_total_batches': CAPACITY_MAXIMUM_BATCHES_TOTAL, 'capacity_fixture_total_samples': CAPACITY_MAXIMUM_SAMPLES_TOTAL, 'command_deadline_milliseconds': COMMAND_MAXIMUM_DURATION_MILLISECONDS, 'command_deadline_ticks': str(deadline_ticks), 'fixed_preinventory_records': CAPACITY_FIXED_PREINVENTORY_RECORDS, 'hard_evidence_byte_ceiling': CAPACITY_HARD_EVIDENCE_BYTE_CEILING, 'hard_path_characters': CAPACITY_HARD_PATH_CHARACTERS, 'hard_root_entry_cap': CAPACITY_HARD_ROOT_ENTRY_CAP, 'half_open_cadence_formula': '1+floor((D-1)/C)', 'inventory_fixed_bytes': 1024, 'inventory_item_max_bytes': 640, 'inventory_max_bytes': 34997, 'maximum_batches_per_command': CAPACITY_MAXIMUM_BATCHES_PER_COMMAND, 'maximum_batches_total': CAPACITY_MAXIMUM_BATCHES_TOTAL, 'maximum_commands': CAPACITY_MAXIMUM_COMMANDS, 'maximum_derived_path_characters': CAPACITY_MAXIMUM_DERIVED_PATH_CHARACTERS, 'maximum_final_json_records': CAPACITY_MAXIMUM_FINAL_JSON_RECORDS, 'maximum_inventory_members': CAPACITY_MAXIMUM_INVENTORY_MEMBERS, 'maximum_samples_per_batch': CAPACITY_SAMPLES_PER_BATCH, 'maximum_samples_per_command': CAPACITY_MAXIMUM_SAMPLES_PER_COMMAND, 'maximum_samples_total': CAPACITY_MAXIMUM_SAMPLES_TOTAL, 'maximum_state_root_characters': CAPACITY_MAXIMUM_STATE_ROOT_CHARACTERS, 'monotonic_frequency': str(frequency.value), 'publication_stages': ['PRE_INVENTORY', 'INVENTORY_SEALING', 'INVENTORY_SEALED', 'TERMINAL_WRITING', 'TERMINAL_WRITTEN', 'OUTPUT_WRITTEN'], 'record_max_bytes': 65536, 'retained_identity_cap_per_process': 128, 'sample_max_bytes': 1900, 'sample_batch_fixed_bytes': 2048, 'sample_batch_max_bytes': 43018, 'schema': 'mrie.ir_s1_capacity_contract.v3', 'timeout_record_max_bytes': 8192, 'timeout_tail_max_bytes': 45065}
def _governing_identities() -> list[dict[str, Any]]:
    identities: list[dict[str, Any]] = []
    roles: list[str] = []
    canonical_paths: list[str] = []
    for role, path, path_scope in GOVERNING_IDENTITY_PATHS:
        resolved = path.resolve(strict=True)
        payload = resolved.read_bytes()
        canonical_path = str(resolved).replace('\\', '/')
        roles.append(role)
        canonical_paths.append(canonical_path)
        identities.append({'byte_count': len(payload), 'canonical_path': canonical_path, 'path_scope': path_scope, 'role': role, 'sha256': hashlib.sha256(payload).hexdigest().upper()})
    assert roles == sorted(roles)
    assert len(roles) == len(set(roles)) == 22
    assert len(canonical_paths) == len(set(canonical_paths))
    return identities
def _payload(rehearsal_id: str, scenario: str) -> dict[str, Any]:
    record_contract_manifest = _record_contract_manifest()
    record_contract_sha256 = hashlib.sha256(_canonical_bytes(record_contract_manifest)).hexdigest().upper()
    governing_identities = _governing_identities()
    governing_identity_manifest = {'identities': governing_identities, 'schema': 'mrie.ir_s1_governing_identity_manifest.v1'}
    transition_fixture = scenario in TRANSITION_FIXTURE_DEADLINE_SCENARIOS
    shorter_fixture = scenario in SHORT_FIXTURE_DEADLINE_SCENARIOS or transition_fixture
    expected_deadline_duration = BATCH_FLUSH_FIXTURE_DEADLINE_MILLISECONDS if scenario == 'batch_flush_deadline_crossing' else TRANSITION_FIXTURE_DEADLINE_MILLISECONDS if transition_fixture else SHORT_FIXTURE_DEADLINE_MILLISECONDS if shorter_fixture else COMMAND_MAXIMUM_DURATION_MILLISECONDS
    return {'authorization_id': rehearsal_id, 'broker_relative_path': 'scripts/ir_r1_no_egress_broker.ps1', 'capacity_contract_sha256': hashlib.sha256(_canonical_bytes(_capacity_contract())).hexdigest().upper(), 'child_identity_scheme': CHILD_IDENTITY_SCHEME, 'command_descriptor_schema': COMMAND_DESCRIPTOR_SCHEMA, 'command_deadline_duration_milliseconds': expected_deadline_duration, 'command_deadline_policy': 'AUTHORIZED_SHORTER_FIXTURE' if shorter_fixture else 'UNIVERSAL_MAXIMUM', 'command_maximum_duration_milliseconds': COMMAND_MAXIMUM_DURATION_MILLISECONDS, 'coordinator_relative_path': 'scripts/invoke_ir_r1_offline_verification.ps1', 'deadline_transition_permit_schema': DEADLINE_TRANSITION_PERMIT_SCHEMA, 'first_command_readiness_timeout_milliseconds': FIRST_COMMAND_READINESS_TIMEOUT_MILLISECONDS, 'governing_identities': governing_identities, 'governing_identity_count': len(governing_identities), 'governing_identity_manifest_sha256': hashlib.sha256(_canonical_bytes(governing_identity_manifest)).hexdigest().upper(), 'mode': 'REHEARSE_TOOL', 'job_reconciliation_timeout_milliseconds': JOB_RECONCILIATION_TIMEOUT_MILLISECONDS, 'policy_backend': 'PROJECT_LOCAL_FAKE', 'proof_class': 'SYNTHETIC_ORCHESTRATION_ONLY', 'record_contract_count': len(record_contract_manifest['records']), 'record_contract_manifest_sha256': record_contract_sha256, 'record_contract_schema': 'mrie.ir_s1_record_contract_manifest.v3', 'record_max_bytes': 65536, 'scenario': scenario, 'schema': 'mrie.ir_s1_host_boundary_authorization_payload.v7'}
def _state_root(rehearsal_id: str, scenario: str) -> Path:
    encoded = _canonical_bytes(_payload(rehearsal_id, scenario))
    digest = hashlib.sha256(encoded).hexdigest()
    return BOUNDARY_BASE / f'{rehearsal_id}-{digest}'""",
        r"""def _coordinator_command(rehearsal_id: str, scenario: str) -> list[str]:
    return [str(POWERSHELL), '-NoLogo', '-NoProfile', '-NonInteractive', '-File', str(COORDINATOR), '-Mode', 'REHEARSE_TOOL', '-Scenario', scenario, '-RehearsalId', rehearsal_id]
def _wait_for_path(path: Path, timeout: float=15) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if path.exists():
            return
        time.sleep(0.02)
    raise AssertionError(f'timed out waiting for {path.name}')
def _wait_for_process_exit(process_id: int, timeout: float=10) -> None:
    synchronize = 1048576
    wait_object_0 = 0
    wait_timeout = 258
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.OpenProcess.argtypes = [ctypes.c_uint32, ctypes.c_int, ctypes.c_uint32]
    kernel.OpenProcess.restype = ctypes.c_void_p
    kernel.WaitForSingleObject.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    kernel.WaitForSingleObject.restype = ctypes.c_uint32
    kernel.CloseHandle.argtypes = [ctypes.c_void_p]
    assert 0 < process_id <= 4294967295
    ctypes.set_last_error(0)
    handle = kernel.OpenProcess(synchronize, 0, process_id)
    if not handle:
        assert ctypes.get_last_error() == 87
        return
    try:
        result = kernel.WaitForSingleObject(handle, int(timeout * 1000))
        assert result == wait_object_0, f'process {process_id} remained active ({result})'
        assert result != wait_timeout
    finally:
        kernel.CloseHandle(handle)
def _read_json(path: Path) -> dict[str, Any]:
    payload = path.read_bytes()
    assert payload
    assert len(payload) <= 65536
    assert not payload.startswith(b'\xef\xbb\xbf')
    assert not payload.endswith((b'\r', b'\n'))
    value = json.loads(payload.decode('utf-8'), object_pairs_hook=_reject_duplicate_object_pairs, parse_constant=lambda token: (_ for _ in ()).throw(ValueError(f'non-finite JSON number: {token}')))
    assert isinstance(value, dict)
    assert payload == _canonical_bytes(value)
    return value
def _authorization_binding(state_root: Path) -> dict[str, str]:
    request = _read_json(state_root / 'request.json')
    authorization = request['authorization']
    payload = authorization['authorization_payload']
    payload_bytes = _canonical_bytes(payload)
    envelope_bytes = _canonical_bytes(authorization)
    expected = {'authorization_envelope_sha256': hashlib.sha256(envelope_bytes).hexdigest().upper(), 'authorization_id': payload['authorization_id'], 'authorization_payload_sha256': hashlib.sha256(payload_bytes).hexdigest().upper()}
    assert request['authorization_envelope_sha256'] == expected['authorization_envelope_sha256']
    assert authorization['authorization_payload_sha256'] == expected['authorization_payload_sha256']
    return expected
def _assert_authorization_binding(state_root: Path, record: dict[str, Any]) -> None:
    expected = _authorization_binding(state_root)
    for key, value in expected.items():
        assert record[key] == value
def _assert_present_authorization_bindings(state_root: Path) -> None:
    seen: set[Path] = set()
    for pattern in AUTHORIZATION_BOUND_RECORD_PATTERNS:
        for record_path in state_root.glob(pattern):
            if record_path in seen:
                continue
            seen.add(record_path)
            record = _read_json(record_path)
            assert set(record) >= AUTHORIZATION_BINDING_KEYS, record_path.name
            _assert_authorization_binding(state_root, record)
def _hash_bundle(record: dict[str, Any], prefix: str) -> dict[str, str]:
    bundle = {component: record[f'{prefix}_{component}_sha256'] for component in FINGERPRINT_COMPONENTS}
    for value in bundle.values():
        assert re.fullmatch('[0-9A-F]{64}', value)
    return bundle
def _expected_rule_operation(state_root: Path, address_family: str) -> dict[str, Any]:
    identifier = _authorization_binding(state_root)['authorization_payload_sha256'][:16].lower()
    ipv4 = address_family == 'IPV4'
    return {'action': 'BLOCK', 'address_family': address_family, 'direction': 'OUTBOUND', 'display_group': f'MRIE-IR-S1-{identifier}', 'display_name': f"MRIE-IR-S1-{('ipv4' if ipv4 else 'ipv6')}-{identifier}", 'enabled': True, 'enforcement_status': 'ENFORCED', 'instance_id': f"fake-{('ipv4' if ipv4 else 'ipv6')}-{identifier}", 'interface_type': 'ANY', 'local_address': 'ANY', 'local_port': 'ANY', 'operation': 'CREATE', 'policy_store': 'PROJECT_LOCAL_FAKE_PERSISTENT_STORE', 'policy_store_source': 'LOCAL', 'profiles': ['DOMAIN', 'PRIVATE', 'PUBLIC'], 'program': 'ANY', 'protocol': 'ANY', 'remote_address': '0.0.0.0/0' if ipv4 else '::/0', 'remote_port': 'ANY', 'security_descriptor': 'NOT_APPLICABLE', 'service': 'ANY'}
def _assert_production_operation_shape(operation: dict[str, Any], expected_rule: dict[str, Any], all_instance_ids: list[str]) -> None:
    instance_id = expected_rule['instance_id']
    assert set(operation) == INTENDED_OPERATION_KEYS
    assert operation['schema'] == 'mrie.ir_s1_fake_mutation_operation.v1'
    assert set(operation['rule']) == RULE_OPERATION_KEYS
    assert operation['rule'] == expected_rule
    expected_active_rule = {key: value for key, value in expected_rule.items() if key not in {'operation', 'policy_store', 'policy_store_source'}} | {'policy_source': 'PROJECT_LOCAL_FAKE', 'schema': 'mrie.ir_s1_fake_active_store_rule.v1', 'source_store': 'PROJECT_LOCAL_FAKE_PERSISTENT_STORE'}
    assert set(operation['active_store_projection']) == ACTIVE_STORE_RULE_KEYS
    assert operation['active_store_projection'] == expected_active_rule
    assert set(operation['filters']) == FILTER_COLLECTION_KEYS
    expected_filter_counts = {'address': 1, 'application': 1, 'interface_type': 1, 'port_protocol': 1, 'profile': 3, 'security': 1, 'service': 1}
    expected_filter_schemas = {'address': 'mrie.ir_s1_fake_address_filter.v1', 'application': 'mrie.ir_s1_fake_application_filter.v1', 'interface_type': 'mrie.ir_s1_fake_interface_type_filter.v1', 'port_protocol': 'mrie.ir_s1_fake_port_protocol_filter.v1', 'profile': 'mrie.ir_s1_fake_profile_filter.v1', 'security': 'mrie.ir_s1_fake_security_filter.v1', 'service': 'mrie.ir_s1_fake_service_filter.v1'}
    for filter_name in sorted(FILTER_COLLECTION_KEYS):
        records = operation['filters'][filter_name]
        assert isinstance(records, list)
        assert len(records) == expected_filter_counts[filter_name]
        assert len({_canonical_bytes(record) for record in records}) == len(records)
        for record in records:
            assert set(record) == FILTER_RECORD_KEYS[filter_name]
            assert record['schema'] == expected_filter_schemas[filter_name]
            assert record['rule_instance_id'] == instance_id
            assert all((isinstance(value, str) for value in record.values()))
    assert {record['profile'] for record in operation['filters']['profile']} == {'DOMAIN', 'PRIVATE', 'PUBLIC'}
    assert operation['filters']['address'][0]['address_family'] == expected_rule['address_family']
    expected_bfe = {'dependencies': [], 'display_name': 'Base Filtering Engine', 'identity': 'FAKE_BFE', 'name': 'BFE', 'process_id': 4101, 'running': True, 'service_type': 'WIN32_SHARE_PROCESS', 'start_type': 'AUTOMATIC', 'state': 'RUNNING'}
    expected_firewall_service = {'dependencies': ['BFE'], 'display_name': 'Windows Defender Firewall', 'identity': 'FAKE_MPS_SVC', 'name': 'MpsSvc', 'process_id': 4102, 'running': True, 'service_type': 'WIN32_SHARE_PROCESS', 'start_type': 'AUTOMATIC', 'state': 'RUNNING'}
    assert set(operation['bfe']) == SERVICE_KEYS
    assert set(operation['firewall_service']) == SERVICE_KEYS
    assert operation['bfe'] == expected_bfe
    assert operation['firewall_service'] == expected_firewall_service
    assert operation['policy_store'] == {'name': 'PROJECT_LOCAL_FAKE_PERSISTENT_STORE', 'schema': 'mrie.ir_s1_fake_policy_store.v1', 'store_type': 'PERSISTENT_LOCAL', 'writable': True}
    assert operation['policy_source'] == {'name': 'PROJECT_LOCAL_FAKE', 'schema': 'mrie.ir_s1_fake_policy_source.v1', 'source_store': 'PROJECT_LOCAL_FAKE_PERSISTENT_STORE', 'source_type': 'LOCAL'}
    assert operation['effective_policy'] == {'active_store_name': 'ActiveStore', 'enforced': True, 'enforcement_status': 'ENFORCED', 'policy_source': 'PROJECT_LOCAL_FAKE', 'rule_instance_ids': all_instance_ids, 'schema': 'mrie.ir_s1_fake_effective_policy.v1'}
    profiles = operation['profiles']
    assert isinstance(profiles, list)
    assert [profile['name'] for profile in profiles] == ['DOMAIN', 'PRIVATE', 'PUBLIC']
    assert len({_canonical_bytes(profile) for profile in profiles}) == 3
    for profile in profiles:
        assert set(profile) == PROFILE_KEYS
        assert profile['schema'] == 'mrie.ir_s1_fake_firewall_profile.v1'
        assert profile['default_inbound_action'] == 'BLOCK'
        assert profile['default_outbound_action'] == 'ALLOW'
        boolean_keys = PROFILE_KEYS - {'default_inbound_action', 'default_outbound_action', 'name', 'schema'}
        assert all((isinstance(profile[key], bool) for key in boolean_keys))""",
        r"""def _assert_mutation_ledger(state_root: Path, scenario: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    no_dispositions = scenario in {'authorization_file_mismatch', 'identity_manifest_mismatch', 'parent_death_before_barrier', 'stale_state'}
    intent_path = state_root / 'mutation-intent.json'
    pending_paths = sorted(state_root.glob('rule-disposition-*.json'))
    final_paths = sorted(state_root.glob('rule-final-success-*.json'))
    if no_dispositions:
        assert not intent_path.exists()
        assert not pending_paths
        assert not final_paths
        return ([], [])
    intent = _read_json(intent_path)
    assert set(intent) == MUTATION_INTENT_KEYS
    _assert_authorization_binding(state_root, intent)
    assert intent['schema'] == 'mrie.ir_s1_fake_mutation_intent.v3'
    assert intent['ledger_sequence'] == 1
    assert intent['actual_host_boundary_authority_state'] == 'NOT_GRANTED'
    assert intent['fake_backend'] == 'PROJECT_LOCAL_FAKE'
    assert intent['simulated_disposition'] == 'INTENT_RECORDED'
    operations = intent['intended_operations']
    assert isinstance(operations, list)
    assert len(operations) == 2
    families = ('IPV4', 'IPV6')
    operation_sequences = (2, 4)
    expected_rules = [_expected_rule_operation(state_root, family) for family in families]
    expected_by_family: dict[str, dict[str, Any]] = {}
    expected_hashes: list[dict[str, str]] = []
    for index, (sequence, family) in enumerate(zip(operation_sequences, families, strict=True)):
        operation = operations[index]
        assert operation['ledger_sequence'] == sequence
        expected_rule = expected_rules[index]
        _assert_production_operation_shape(operation, expected_rule, [rule['instance_id'] for rule in expected_rules[:index + 1]])
        expected_by_family[family] = operation
        expected_hashes.append(_hash_bundle(operation, 'expected_after'))
    changed_by_ipv6 = {'backend', 'filters', 'rule_filter_fingerprint', 'rules'}
    for component in FINGERPRINT_COMPONENTS:
        if component in changed_by_ipv6:
            assert expected_hashes[0][component] != expected_hashes[1][component]
        else:
            assert expected_hashes[0][component] == expected_hashes[1][component]
    expected_families = ('IPV4',) if scenario == 'mutate_then_throw' else ('IPV4', 'IPV6')
    assert [path.name for path in pending_paths] == [f'rule-disposition-{family.lower()}.json' for family in expected_families]
    expected_final_families = () if scenario == 'mutate_then_throw' else expected_families
    assert [path.name for path in final_paths] == [f'rule-final-success-{family.lower()}.json' for family in expected_final_families]
    ledger_records: list[dict[str, Any]] = []
    final_successes: list[dict[str, Any]] = []
    for family in expected_families:
        operation = expected_by_family[family]
        pending_path = state_root / f'rule-disposition-{family.lower()}.json'
        pending = _read_json(pending_path)
        assert set(pending) == RULE_DISPOSITION_KEYS
        _assert_authorization_binding(state_root, pending)
        assert pending['schema'] == 'mrie.ir_s1_fake_rule_disposition.v3'
        assert pending['ledger_sequence'] == operation['ledger_sequence']
        assert pending['address_family'] == family
        assert pending['disposition'] == 'PENDING_OR_UNKNOWN'
        assert pending['possible_mutation'] is True
        expected_prior = 'ABSENT' if family == 'IPV4' else expected_by_family['IPV4']['expected_after_backend_sha256']
        assert pending['prior_backend_sha256'] == expected_prior
        assert pending['intended_operation'] == operation
        ledger_records.append(pending)
        if family not in expected_final_families:
            continue
        final_path = state_root / f'rule-final-success-{family.lower()}.json'
        final = _read_json(final_path)
        assert set(final) == RULE_FINAL_SUCCESS_KEYS
        _assert_authorization_binding(state_root, final)
        assert final['schema'] == 'mrie.ir_s1_fake_rule_final_success.v1'
        assert final['ledger_sequence'] == pending['ledger_sequence'] + 1
        assert final['pending_ledger_sequence'] == pending['ledger_sequence']
        assert final['pending_disposition_sha256'] == hashlib.sha256(pending_path.read_bytes()).hexdigest().upper()
        assert final['address_family'] == family
        assert final['disposition'] == 'CREATED_EXACT_FAKE_RULE'
        assert final['intended_operation'] == operation
        assert final['returned_rule_instance'] == {key: value for key, value in operation['rule'].items() if key != 'operation'}
        assert _hash_bundle(final, 'observed') == _hash_bundle(operation, 'expected_after')
        ledger_records.append(final)
        final_successes.append(final)
    barrier_path = state_root / 'barrier-ready.json'
    if barrier_path.exists() and len(final_successes) == 2:
        barrier = _read_json(barrier_path)
        final_hashes = _hash_bundle(final_successes[-1], 'observed')
        assert final_hashes['backend'] == barrier['fake_backend_sha256']
        assert final_hashes['rule_filter_fingerprint'] == barrier['rule_filter_fingerprint_sha256']
        assert final_hashes['service_profile_fingerprint'] == barrier['service_profile_fingerprint_sha256']
    return (operations, ledger_records)
def _assert_job_reconciliation_receipt(receipt: dict[str, Any], *, purpose: str, exit_code: int, first_observation_failed: bool) -> None:
    assert set(receipt) == JOB_RECONCILIATION_RECEIPT_KEYS
    assert receipt['schema'] == 'mrie.ir_s1_job_reconciliation_receipt.v1'
    assert receipt['purpose'] == purpose
    assert receipt['active_processes_final'] == 0
    assert receipt['bound_milliseconds'] == JOB_RECONCILIATION_TIMEOUT_MILLISECONDS
    assert receipt['exit_code'] == exit_code
    assert receipt['termination_sequence'] == 1
    assert receipt['first_posttermination_observation_sequence'] == 2
    assert receipt['observation_attempt_count'] >= 1
    assert receipt['observation_sequence_final'] == 1 + receipt['observation_attempt_count']
    assert receipt['zero_active_processes_observation_sequence'] == receipt['observation_sequence_final']
    assert receipt['observation_failure_count'] < receipt['observation_attempt_count']
    frequency = int(receipt['monotonic_frequency'])
    started = int(receipt['started_monotonic_ticks'])
    completed = int(receipt['completed_monotonic_ticks'])
    elapsed = int(receipt['elapsed_ticks'])
    assert frequency > 0
    assert started > 0
    assert completed >= started
    assert elapsed == completed - started
    assert elapsed < (frequency * JOB_RECONCILIATION_TIMEOUT_MILLISECONDS + 999) // 1000
    if first_observation_failed:
        assert receipt['first_posttermination_observation_active_processes'] is None
        assert receipt['first_posttermination_observation_failure_code'] == 'ACTIVE_QUERY_FAILED'
        assert receipt['first_posttermination_observation_outcome'] == 'FAILED'
        assert receipt['observation_failure_count'] == 1
        assert receipt['observation_sequence_final'] >= 3
    else:
        assert isinstance(receipt['first_posttermination_observation_active_processes'], int)
        assert receipt['first_posttermination_observation_active_processes'] >= 0
        assert receipt['first_posttermination_observation_failure_code'] == 'NONE'
        assert receipt['first_posttermination_observation_outcome'] == 'OBSERVED'
        assert receipt['observation_failure_count'] == 0
def _assert_recorded_processes_exited(state_root: Path) -> None:
    process_ids: set[int] = set()
    for record_path in state_root.glob('*.json'):
        record = _read_json(record_path)
        for key in ('broker_pid', 'process_id'):
            if key in record:
                process_ids.add(int(record[key]))
    for process_id in sorted(process_ids):
        _wait_for_process_exit(process_id)
def _assert_local_cleanup_evidence(state_root: Path, cleanup_writer: str) -> None:
    process_cleanup = _read_json(state_root / 'process-temp-cleanup.json')
    assert set(process_cleanup) == AUTHORIZATION_BINDING_KEYS | {'active_processes_before_cleanup', 'cleanup_writer', 'process_temp_remaining', 'schema'}
    _assert_authorization_binding(state_root, process_cleanup)
    assert process_cleanup['schema'] == 'mrie.ir_s1_process_temp_cleanup.v1'
    assert process_cleanup['active_processes_before_cleanup'] == 0
    assert process_cleanup['cleanup_writer'] == cleanup_writer
    assert process_cleanup['process_temp_remaining'] is False
    synthetic_cleanup = _read_json(state_root / 'synthetic-cleanup.json')
    assert set(synthetic_cleanup) == AUTHORIZATION_BINDING_KEYS | {'active_processes_before_cleanup', 'cleanup_writer', 'coordinator_preinventory_writes_closed', 'schema', 'synthetic_destination_remaining'}
    _assert_authorization_binding(state_root, synthetic_cleanup)
    assert synthetic_cleanup['schema'] == 'mrie.ir_s1_synthetic_cleanup.v2'
    assert synthetic_cleanup['active_processes_before_cleanup'] == 0
    assert synthetic_cleanup['cleanup_writer'] == cleanup_writer
    assert synthetic_cleanup['coordinator_preinventory_writes_closed'] is True
    assert synthetic_cleanup['synthetic_destination_remaining'] is False
    assert not (state_root / 'process-temp').exists()
    assert not (state_root / 'synthetic-destination').exists()
def _assert_timeout_propagation(state_root: Path, record: dict[str, Any], scenario: str) -> None:
    assert record['timeout_post_deadline_sample_admitted'] is False
    assert record['timeout_post_deadline_terminal_outcome_admitted'] is False
    if scenario in TIMEOUT_SCENARIOS:
        timeout_path = state_root / 'command-timeout-observed-0001.json'
        timeout = _read_json(timeout_path)
        assert record['timeout_deadline_monotonic_ticks'] == timeout['deadline_monotonic_ticks']
        assert record['timeout_evidence_sha256'] == hashlib.sha256(timeout_path.read_bytes()).hexdigest().upper()
        assert record['timeout_last_admitted_cadence_sequence'] == timeout['last_admitted_cadence_sequence']
        assert record['timeout_observed_monotonic_ticks'] == timeout['observed_monotonic_ticks']
        assert record['timeout_reason'] == 'MAXIMUM_MONOTONIC_DEADLINE_EXPIRED'
        assert record['timeout_scheduled_monotonic_ticks'] == timeout['scheduled_monotonic_ticks']
    else:
        assert record['timeout_deadline_monotonic_ticks'] == 'NONE'
        assert record['timeout_evidence_sha256'] == 'NONE'
        assert record['timeout_last_admitted_cadence_sequence'] == 0
        assert record['timeout_observed_monotonic_ticks'] == 'NONE'
        assert record['timeout_reason'] == 'NONE'
        assert record['timeout_scheduled_monotonic_ticks'] == 'NONE'""",
        r"""def _assert_cleanup_evidence(state_root: Path, *, scenario: str, fake_disposition: str, fake_remaining: int, cleanup_writer: str) -> None:
    operations, ledger_records = _assert_mutation_ledger(state_root, scenario)
    pending_dispositions = [record for record in ledger_records if record['disposition'] == 'PENDING_OR_UNKNOWN']
    final_successes = [record for record in ledger_records if record['disposition'] == 'CREATED_EXACT_FAKE_RULE']
    fake_cleanup = _read_json(state_root / 'fake-policy-cleanup.json')
    assert set(fake_cleanup) == FAKE_CLEANUP_KEYS
    _assert_authorization_binding(state_root, fake_cleanup)
    assert fake_cleanup['schema'] == 'mrie.ir_s1_fake_policy_cleanup.v4'
    assert fake_cleanup['active_processes_before_cleanup'] == 0
    assert fake_cleanup['disposition'] == fake_disposition
    assert fake_cleanup['exact_fake_instances_remaining'] == fake_remaining
    expected_removed = len(pending_dispositions) if fake_disposition == 'EXACT_INSTANCES_REMOVED' else 0
    assert fake_cleanup['exact_fake_instances_removed'] == expected_removed
    disposition_sequences = [record['ledger_sequence'] for record in ledger_records]
    instance_ids = sorted((record['intended_operation']['rule']['instance_id'] for record in pending_dispositions))
    assert fake_cleanup['ledger_sequence'] == (disposition_sequences[-1] + 1 if disposition_sequences else 1)
    assert fake_cleanup['reconciled_disposition_sequences'] == disposition_sequences
    assert fake_cleanup['reconciled_instance_ids'] == instance_ids
    if not ledger_records:
        assert fake_cleanup['reconciliation_basis'] == 'NO_DISPOSITIONS'
        for component in FINGERPRINT_COMPONENTS:
            assert fake_cleanup[f'reconciled_{component}_sha256'] == 'NONE'
    else:
        reconciled = _hash_bundle(fake_cleanup, 'reconciled')
        if scenario == 'mutate_then_throw':
            assert not final_successes
            assert fake_disposition == 'CONSERVATIVE_RESIDUAL_RETAINED'
            assert fake_cleanup['reconciliation_basis'] == 'PENDING_OR_UNKNOWN_DISPOSITION'
            intended = _hash_bundle(operations[0], 'expected_after')
            assert reconciled == intended
            backend_path = state_root / 'fake-policy-backend.json'
            assert backend_path.is_file()
            assert reconciled['backend'] == hashlib.sha256(backend_path.read_bytes()).hexdigest().upper()
        elif fake_disposition == 'EXACT_INSTANCES_REMOVED':
            assert final_successes
            admitted = _hash_bundle(final_successes[-1], 'observed')
            assert fake_cleanup['reconciliation_basis'] == 'EXACT_DISPOSITION_CHAIN'
            assert reconciled == admitted
        else:
            assert final_successes
            admitted = _hash_bundle(final_successes[-1], 'observed')
            assert fake_cleanup['reconciliation_basis'] == 'DISPOSITION_CHAIN_MISMATCH'
            drift_component = (IMMEDIATE_DRIFT_SCENARIOS | CONTINUOUS_DRIFT_SCENARIOS)[scenario]
            mismatches = {component for component in FINGERPRINT_COMPONENTS if reconciled[component] != admitted[component]}
            assert mismatches == DRIFT_HASH_MISMATCHES[drift_component]
            backend_path = state_root / 'fake-policy-backend.json'
            assert reconciled['backend'] == hashlib.sha256(backend_path.read_bytes()).hexdigest().upper()
            injection = _read_json(state_root / 'drift-injection-0001.json')
            assert reconciled['backend'] == injection['intended_post_backend_sha256']
            if scenario in CONTINUOUS_DRIFT_SCENARIOS:
                detection_batch = _read_json(sorted(state_root.glob('continuous-revalidation-batch-*.json'))[-1])
                detection = detection_batch['samples'][-1]
                assert reconciled == _hash_bundle(detection, 'observed')
    assert (state_root / 'fake-policy-backend.json').exists() is (fake_remaining > 0)
    _assert_timeout_propagation(state_root, fake_cleanup, scenario)
    cleanup_ready = _read_json(state_root / 'broker-cleanup-ready.json')
    assert set(cleanup_ready) == AUTHORIZATION_BINDING_KEYS | TIMEOUT_PROPAGATION_KEYS | {'active_processes', 'fake_cleanup_disposition', 'fake_instances_remaining', 'job_reconciliation_receipt', 'job_reconciliation_receipt_sha256', 'schema'}
    _assert_authorization_binding(state_root, cleanup_ready)
    assert cleanup_ready['schema'] == 'mrie.ir_s1_broker_cleanup_ready.v3'
    assert cleanup_ready['active_processes'] == 0
    assert cleanup_ready['fake_cleanup_disposition'] == fake_disposition
    assert cleanup_ready['fake_instances_remaining'] == fake_remaining
    cleanup_reconciliation = cleanup_ready['job_reconciliation_receipt']
    _assert_job_reconciliation_receipt(cleanup_reconciliation, purpose='OPERATIONAL_CONTAINMENT', exit_code=197, first_observation_failed=scenario == 'posttermination_observation_failure')
    assert cleanup_ready['job_reconciliation_receipt_sha256'] == hashlib.sha256(_canonical_bytes(cleanup_reconciliation)).hexdigest().upper()
    _assert_timeout_propagation(state_root, cleanup_ready, scenario)
    _assert_local_cleanup_evidence(state_root, cleanup_writer)
def _assert_record_contract_and_authorization(state_root: Path, *, unadmitted_names: frozenset[str]=frozenset()) -> None:
    manifest_path = state_root / 'record-contracts.json'
    manifest_bytes = manifest_path.read_bytes()
    manifest = _read_json(manifest_path)
    expected_manifest = _record_contract_manifest()
    assert manifest == expected_manifest
    assert manifest_bytes == _canonical_bytes(expected_manifest)
    authorization_path = state_root / 'authorization.json'
    authorization_bytes = authorization_path.read_bytes()
    authorization = _read_json(authorization_path)
    request = _read_json(state_root / 'request.json')
    payload = authorization['authorization_payload']
    payload_bytes = _canonical_bytes(payload)
    payload_sha256 = hashlib.sha256(payload_bytes).hexdigest().upper()
    authorization_sha256 = hashlib.sha256(authorization_bytes).hexdigest().upper()
    assert authorization_bytes == _canonical_bytes(authorization)
    assert authorization['authorization_payload_sha256'] == payload_sha256
    assert request['authorization'] == authorization
    assert request['authorization_envelope_sha256'] == authorization_sha256
    assert payload['record_contract_count'] == len(expected_manifest['records'])
    assert payload['record_contract_schema'] == expected_manifest['schema']
    assert payload['record_max_bytes'] == 65536
    assert payload['schema'] == 'mrie.ir_s1_host_boundary_authorization_payload.v7'
    assert payload == _payload(payload['authorization_id'], payload['scenario'])
    assert payload['governing_identity_count'] == len(payload['governing_identities']) == 22
    assert [identity['role'] for identity in payload['governing_identities']] == sorted((identity['role'] for identity in payload['governing_identities']))
    identity_manifest = {'identities': payload['governing_identities'], 'schema': 'mrie.ir_s1_governing_identity_manifest.v1'}
    assert payload['governing_identity_manifest_sha256'] == hashlib.sha256(_canonical_bytes(identity_manifest)).hexdigest().upper()
    assert payload['record_contract_manifest_sha256'] == hashlib.sha256(manifest_bytes).hexdigest().upper()
    assert len(expected_manifest['records']) == 41
    observed_unadmitted: set[str] = set()
    for path in state_root.glob('*.json'):
        matches = _matching_record_contracts(path.name, expected_manifest)
        if not matches:
            observed_unadmitted.add(path.name)
            continue
        assert len(matches) == 1, path.name
        contract = matches[0]
        assert len(path.read_bytes()) <= contract['max_bytes'] == 65536
        assert _read_json(path)['schema'] == contract['schema']
        assert contract['writer'] in {'BROKER', 'COORDINATOR', 'COORDINATOR_OR_BROKER'}
        assert re.fullmatch('[A-Z0-9_]+', contract['transition'])
    assert observed_unadmitted == set(unadmitted_names)
    _assert_present_authorization_bindings(state_root)
def _assert_evidence_inventory(state_root: Path, terminal: dict[str, Any]) -> None:
    inventory_path = state_root / 'evidence-inventory.json'
    inventory_bytes = inventory_path.read_bytes()
    assert len(inventory_bytes) <= 65536
    assert hashlib.sha256(inventory_bytes).hexdigest().upper() == terminal['evidence_inventory_sha256']
    inventory = _read_json(inventory_path)
    assert set(inventory) == AUTHORIZATION_BINDING_KEYS | {'capacity_contract_sha256', 'hard_item_cap', 'item_count', 'items', 'publication_stage', 'projected_retained_identity_peak', 'registry_count_after_seal', 'registry_count_before_seal', 'retained_identity_reuse_count', 'schema'}
    _assert_authorization_binding(state_root, inventory)
    assert inventory['schema'] == 'mrie.ir_s1_evidence_inventory.v3'
    assert inventory['capacity_contract_sha256'] == hashlib.sha256(_canonical_bytes(_capacity_contract())).hexdigest().upper()
    assert inventory['hard_item_cap'] == CAPACITY_MAXIMUM_INVENTORY_MEMBERS
    assert inventory['publication_stage'] == 'INVENTORY_SEALED'
    assert inventory['item_count'] <= CAPACITY_MAXIMUM_INVENTORY_MEMBERS
    assert len(inventory_bytes) <= 34997
    assert inventory_bytes == _canonical_bytes(inventory)
    assert inventory['item_count'] == terminal['evidence_inventory_count']
    assert inventory['item_count'] == len(inventory['items'])
    assert inventory['registry_count_after_seal'] == inventory['registry_count_before_seal'] + 1
    assert inventory['projected_retained_identity_peak'] == inventory['registry_count_before_seal'] + 2
    assert inventory['projected_retained_identity_peak'] <= 128
    assert inventory['retained_identity_reuse_count'] >= inventory['item_count']
    assert all((path.is_file() for path in state_root.iterdir()))
    item_paths = [item['relative_path'] for item in inventory['items']]
    assert item_paths == sorted(item_paths)
    expected_paths = sorted((path.name for path in state_root.glob('*.json') if path.name not in {'terminal.json', 'evidence-inventory.json', 'rehearsal-output-manifest.json'}))
    assert item_paths == expected_paths
    contract_manifest = _record_contract_manifest()
    schema_items: list[dict[str, str]] = []
    for item in inventory['items']:
        assert set(item) == EVIDENCE_ITEM_KEYS
        matches = _matching_record_contracts(item['relative_path'], contract_manifest)
        assert len(matches) == 1
        contract = matches[0]
        assert item['max_bytes'] == contract['max_bytes'] == 65536
        assert item['name_template'] == contract['name_template']
        assert item['inventory_member'] is contract['inventory_member'] is True
        assert item['max_count'] == contract['max_count']
        assert item['publication_stage'] == contract['publication_stage'] == 'PRE_INVENTORY'
        assert item['schema'] == contract['schema']
        assert item['transition'] == contract['transition']
        assert item['writer'] == contract['writer']
        evidence_bytes = (state_root / item['relative_path']).read_bytes()
        assert item['byte_count'] <= item['max_bytes']
        assert item['byte_count'] == len(evidence_bytes)
        assert item['sha256'] == hashlib.sha256(evidence_bytes).hexdigest().upper()
        assert _read_json(state_root / item['relative_path'])['schema'] == item['schema']
        schema_items.append({'inventory_member': item['inventory_member'], 'max_count': item['max_count'], 'max_bytes': item['max_bytes'], 'name_template': item['name_template'], 'publication_stage': item['publication_stage'], 'relative_path': item['relative_path'], 'schema': item['schema'], 'transition': item['transition'], 'writer': item['writer']})
    schema_inventory = {'items': schema_items, 'schema': 'mrie.ir_s1_evidence_schema_inventory.v1'}
    schema_bytes = _canonical_bytes(schema_inventory)
    assert hashlib.sha256(schema_bytes).hexdigest().upper() == terminal['evidence_schema_inventory_sha256']
def _assert_output_slot_claims(state_root: Path, terminal: dict[str, Any]) -> None:
    claim_keys = {'authorization_payload_sha256', 'coordinator_pid', 'owner', 'schema', 'slot_name', 'slot_token'}
    terminal_claim = _read_json(state_root / 'terminal-slot-claim.json')
    stop_claim = _read_json(state_root / 'stop-slot-claim.json')
    request = _read_json(state_root / 'request.json')
    assert set(terminal_claim) == claim_keys
    assert set(stop_claim) == claim_keys
    assert terminal_claim['schema'] == 'mrie.ir_s1_output_slot_claim.v1'
    assert stop_claim['schema'] == 'mrie.ir_s1_output_slot_claim.v1'
    assert terminal_claim['owner'] == 'BROKER'
    assert stop_claim['owner'] == 'COORDINATOR'
    assert terminal_claim['slot_name'] == 'terminal.json'
    assert stop_claim['slot_name'] == 'stop-request.json'
    assert re.fullmatch('[0-9a-f]{32}', terminal_claim['slot_token'])
    assert re.fullmatch('[0-9a-f]{32}', stop_claim['slot_token'])
    assert terminal_claim['slot_token'] != stop_claim['slot_token']
    payload_sha256 = terminal_claim['authorization_payload_sha256']
    envelope_sha256 = request['authorization_envelope_sha256']
    expected_terminal_token = hashlib.sha256(json.dumps({'authorization_envelope_sha256': envelope_sha256, 'authorization_payload_sha256': payload_sha256, 'slot_name': 'terminal.json', 'token_schema': 'mrie.ir_s1_output_slot_token.v1'}, separators=(',', ':')).encode('utf-8')).hexdigest()[:32]
    expected_stop_token = hashlib.sha256(json.dumps({'authorization_envelope_sha256': envelope_sha256, 'authorization_payload_sha256': payload_sha256, 'slot_name': 'stop-request.json', 'token_schema': 'mrie.ir_s1_output_slot_token.v1'}, separators=(',', ':')).encode('utf-8')).hexdigest()[:32]
    assert terminal_claim['slot_token'] == expected_terminal_token
    assert stop_claim['slot_token'] == expected_stop_token
    assert terminal['terminal_slot_token'] == terminal_claim['slot_token']
    assert request['terminal_slot_token'] == terminal_claim['slot_token']
    assert request['stop_slot_token'] == stop_claim['slot_token']
    assert terminal_claim['authorization_payload_sha256'] == stop_claim['authorization_payload_sha256']""",
        r"""def _assert_common_terminal(state_root: Path, terminal: dict[str, Any], scenario: str) -> None:
    assert set(terminal) == TERMINAL_KEYS
    terminal_registry = _canonical_bytes(sorted(TERMINAL_KEYS))
    assert len(TERMINAL_KEYS) == 87
    assert len(terminal_registry) == 2554
    assert hashlib.sha256(terminal_registry).hexdigest().upper() == 'F614CEAB66B437345E47C9F581DBE5D41AC28CB062C34E61B909244B56BC428D'
    _assert_authorization_binding(state_root, terminal)
    assert terminal['schema'] == 'mrie.ir_s1_boundary_tool_rehearsal.v8'
    assert terminal['mode'] == 'REHEARSE_TOOL'
    assert terminal['scenario'] == scenario
    assert terminal['status'] == 'PASS_SYNTHETIC'
    assert terminal['proof_class'] == 'SYNTHETIC_ORCHESTRATION_ONLY'
    assert terminal['policy_backend'] == 'PROJECT_LOCAL_FAKE'
    assert terminal['bootstrap_retained_identity_count'] == (8 if scenario == 'stale_state' else 7)
    bootstrap_names = ['authorization.json', 'candidate-identities.json', 'record-contracts.json', 'request.json', 'state-root-reservation.json', 'stop-slot-claim.json', 'terminal-slot-claim.json']
    if scenario == 'stale_state':
        bootstrap_names.append('unexpected-state.json')
    bootstrap_manifest = [{'relative_path': bootstrap_name, 'sha256': hashlib.sha256((state_root / bootstrap_name).read_bytes()).hexdigest().upper()} for bootstrap_name in bootstrap_names]
    assert terminal['bootstrap_retained_identity_digest_sha256'] == hashlib.sha256(_canonical_bytes(bootstrap_manifest)).hexdigest().upper()
    reservation = _read_json(state_root / 'state-root-reservation.json')
    assert set(reservation) == {'authorization_payload_sha256', 'coordinator_pid', 'schema'}
    assert reservation['schema'] == 'mrie.ir_s1_state_root_reservation.v1'
    assert reservation['authorization_payload_sha256'] == _authorization_binding(state_root)['authorization_payload_sha256']
    assert reservation['coordinator_pid'] == _read_json(state_root / 'request.json')['coordinator_pid']
    unexpected_state = state_root / 'unexpected-state.json'
    if scenario == 'stale_state':
        assert _read_json(unexpected_state) == {'injected': True, 'schema': 'mrie.ir_s1_stale_state_fixture.v1'}
    else:
        assert not unexpected_state.exists()
    cleanup_ready = _read_json(state_root / 'broker-cleanup-ready.json')
    assert terminal['job_reconciliation_receipt_sha256'] == cleanup_ready['job_reconciliation_receipt_sha256']
    assert terminal['capacity_contract_sha256'] == hashlib.sha256(_canonical_bytes(_capacity_contract())).hexdigest().upper()
    assert terminal['publication_stage'] == 'TERMINAL_WRITTEN'
    assert re.fullmatch('[0-9A-F]{64}', terminal['final_continuous_batch_sha256'])
    assert 0 <= terminal['total_continuous_batches'] <= CAPACITY_MAXIMUM_BATCHES_TOTAL
    assert 0 <= terminal['total_continuous_samples'] <= CAPACITY_MAXIMUM_SAMPLES_TOTAL
    assert 0 <= terminal['broker_registry_current_count'] <= 128
    assert terminal['broker_registry_peak'] <= CAPACITY_CALCULATED_BROKER_RETAINED_IDENTITY_MAX
    assert terminal['broker_registry_new_acquisitions'] >= terminal['broker_registry_current_count']
    assert terminal['broker_registry_releases'] >= 0
    assert terminal['broker_registry_reuses'] >= 0
    capacity_fixture = scenario == 'fast_schedule_capacity_boundary'
    assert terminal['capacity_fixture_command_count'] == (2 if capacity_fixture else 0)
    assert terminal['capacity_fixture_samples_per_command'] == (20 if capacity_fixture else 0)
    assert terminal['capacity_fixture_total_samples'] == (40 if capacity_fixture else 0)
    assert terminal['capacity_fixture_total_batches'] == (4 if capacity_fixture else 0)
    assert terminal['capacity_fixture_sample41_rejected'] is capacity_fixture
    assert terminal['capacity_fixture_batch5_rejected'] is capacity_fixture
    assert terminal['capacity_fixture_handle129_rejected'] is capacity_fixture
    assert terminal['deadline_permit_binding_mismatch_rejected'] is (scenario == 'deadline_permit_binding_mismatch')
    assert 0 <= terminal['uncommitted_tail_count'] < CAPACITY_SAMPLES_PER_BATCH
    batch_records = [_read_json(path) for path in sorted(state_root.glob('continuous-revalidation-batch-*.json'))]
    expected_chain_head = batch_records[-1]['batch_sha256'] if batch_records else '0' * 64
    expected_batch_count = len(batch_records)
    expected_sample_count = sum((record['sample_count'] for record in batch_records))
    if scenario in TIMEOUT_SCENARIOS:
        timeout = _read_json(state_root / 'command-timeout-observed-0001.json')
        expected_chain_head = timeout['durable_batch_chain_sha256']
        if timeout['uncommitted_tail_disposition'] == 'FLUSH_CROSSED_DEADLINE_NOT_ADMITTED':
            expected_batch_count -= 1
        if timeout['uncommitted_tail_disposition'] == 'PREDEADLINE_UNCOMMITTED_DIAGNOSTIC':
            expected_sample_count += timeout['uncommitted_tail_count']
    assert terminal['final_continuous_batch_sha256'] == expected_chain_head
    assert terminal['total_continuous_batches'] == expected_batch_count
    assert terminal['total_continuous_samples'] == expected_sample_count
    transition_fixture = scenario in TRANSITION_FIXTURE_DEADLINE_SCENARIOS
    shorter_fixture = scenario in SHORT_FIXTURE_DEADLINE_SCENARIOS or transition_fixture
    assert terminal['command_deadline_duration_milliseconds'] == (BATCH_FLUSH_FIXTURE_DEADLINE_MILLISECONDS if scenario == 'batch_flush_deadline_crossing' else TRANSITION_FIXTURE_DEADLINE_MILLISECONDS if transition_fixture else SHORT_FIXTURE_DEADLINE_MILLISECONDS if shorter_fixture else COMMAND_MAXIMUM_DURATION_MILLISECONDS)
    assert terminal['command_deadline_policy'] == ('AUTHORIZED_SHORTER_FIXTURE' if shorter_fixture else 'UNIVERSAL_MAXIMUM')
    assert terminal['command_maximum_duration_milliseconds'] == COMMAND_MAXIMUM_DURATION_MILLISECONDS
    assert terminal['host_boundary_authority_state'] == 'NOT_GRANTED'
    assert terminal['host_boundary_authority_consumed'] is False
    assert terminal['source_authority_state'] == 'NOT_GRANTED'
    assert terminal['source_authority_consumed'] is False
    assert terminal['elevation_performed'] is False
    assert terminal['firewall_access_performed'] is False
    assert terminal['host_mutation_performed'] is False
    assert terminal['external_connectivity_probe_performed'] is False
    assert terminal['network_contact_attempted'] is False
    assert terminal['source_or_protected_path_accessed'] is False
    assert terminal['job_kill_on_close'] is True
    assert terminal['job_breakaway_allowed'] is False
    no_command_context = scenario in {'mutate_then_throw', 'stale_state', 'parent_death_before_barrier', 'parent_death_after_barrier'}
    expected_terminal_disposition = 'TIMEOUT_PRECEDENCE' if scenario in TIMEOUT_SCENARIOS else 'MONITOR_OVERRUN_PREDEADLINE_ADMISSION_COMMIT' if scenario == 'monitor_overrun' else 'NOT_APPLICABLE_NO_COMMAND_CONTEXT' if no_command_context else 'FRESH_PERMIT_CONSUMED'
    assert terminal['terminal_permit_disposition'] == expected_terminal_disposition
    assert terminal['terminal_permit_consumed'] is (terminal['terminal_permit_disposition'] in {'FRESH_PERMIT_CONSUMED', 'MONITOR_OVERRUN_PREDEADLINE_ADMISSION_COMMIT'})
    assert terminal['terminal_competing_outcome'] == ('TIMEOUT' if scenario in TIMEOUT_SCENARIOS else 'NONE')
    if terminal['terminal_permit_disposition'] == 'MONITOR_OVERRUN_PREDEADLINE_ADMISSION_COMMIT':
        terminal_permit_checked_ticks = int(terminal['terminal_permit_final_checked_monotonic_ticks'])
        deadline_paths = sorted(state_root.glob('command-deadline-*.json'))
        assert len(deadline_paths) == 1
        deadline_path = deadline_paths[0]
        deadline = _read_json(deadline_path)
        ordinal = int(deadline['command_ordinal'])
        suffix = f'{ordinal:04d}'
        child_ready_path = state_root / f'child-ready-{suffix}.json'
        lease_path = state_root / f'start-lease-{suffix}.json'
        consumed_path = state_root / f'lease-consumed-{suffix}.json'
        overrun_path = state_root / f'monitor-overrun-observed-{suffix}.json'
        assert ordinal == 1
        assert child_ready_path.is_file()
        assert lease_path.is_file()
        assert consumed_path.is_file()
        assert overrun_path.is_file()
        assert not (state_root / f'command-timeout-observed-{suffix}.json').exists()
        assert not (state_root / f'command-output-{suffix}.json').exists()
        assert not (state_root / f'command-complete-{suffix}.json').exists()
        authorization = _authorization_binding(state_root)
        expected_terminal_transition_binding = {
            'authorization_envelope_sha256': authorization['authorization_envelope_sha256'],
            'authorization_id': authorization['authorization_id'],
            'authorization_payload_sha256': authorization['authorization_payload_sha256'],
            'capacity_contract_sha256': hashlib.sha256(_canonical_bytes(_capacity_contract())).hexdigest().upper(),
            'child_process_creation_filetime_utc': deadline['child_process_creation_filetime_utc'],
            'child_process_id': deadline['child_process_id'],
            'child_process_image_path': deadline['child_process_image_path'],
            'child_ready_sha256': hashlib.sha256(child_ready_path.read_bytes()).hexdigest().upper(),
            'command_binding_sha256': deadline['command_binding_sha256'],
            'command_complete_sha256': 'NONE',
            'command_deadline_issued_monotonic_ticks': deadline['issued_monotonic_ticks'],
            'command_deadline_monotonic_ticks': deadline['deadline_monotonic_ticks'],
            'command_deadline_sha256': hashlib.sha256(deadline_path.read_bytes()).hexdigest().upper(),
            'command_descriptor_sha256': deadline['command_descriptor_sha256'],
            'command_ordinal': ordinal,
            'command_output_sha256': 'NONE',
            'gate_sequence': terminal['terminal_permit_gate_sequence'],
            'lease_binding_state': 'CONSUMED',
            'lease_consumed_sha256': hashlib.sha256(consumed_path.read_bytes()).hexdigest().upper(),
            'lease_sha256': hashlib.sha256(lease_path.read_bytes()).hexdigest().upper(),
            'monitor_overrun_admission_monotonic_ticks': terminal['terminal_permit_final_checked_monotonic_ticks'],
            'monitor_overrun_evidence_name': overrun_path.name,
            'monitor_overrun_evidence_sha256': hashlib.sha256(overrun_path.read_bytes()).hexdigest().upper(),
            'next_command_binding_sha256': 'NONE',
            'stage': 'MONITOR_OVERRUN_PUBLICATION_ADMISSION',
            'transition': 'COMMIT_MONITOR_OVERRUN',
        }
        assert terminal_permit_checked_ticks > int(deadline['issued_monotonic_ticks'])
        assert terminal_permit_checked_ticks < int(deadline['deadline_monotonic_ticks'])
        assert terminal['terminal_permit_gate_sequence'] == 2
        assert terminal['terminal_permit_transition_binding_sha256'] == hashlib.sha256(_canonical_bytes(expected_terminal_transition_binding)).hexdigest().upper()
    elif terminal['terminal_permit_disposition'] != 'FRESH_PERMIT_CONSUMED':
        assert terminal['terminal_permit_final_checked_monotonic_ticks'] == 'NONE'
        assert terminal['terminal_permit_gate_sequence'] == 0
        assert terminal['terminal_permit_transition_binding_sha256'] == 'NONE'
    else:
        terminal_permit_checked_ticks = int(terminal['terminal_permit_final_checked_monotonic_ticks'])
        assert terminal_permit_checked_ticks > 0
        assert terminal['terminal_permit_gate_sequence'] > 0
        deadline_paths = sorted(state_root.glob('command-deadline-*.json'))
        assert deadline_paths
        deadline_path = deadline_paths[-1]
        deadline = _read_json(deadline_path)
        ordinal = int(deadline['command_ordinal'])
        suffix = f'{ordinal:04d}'

        def evidence_sha256(name: str) -> str:
            path = state_root / name
            return hashlib.sha256(path.read_bytes()).hexdigest().upper() if path.exists() else 'NONE'
        lease_path = state_root / f'start-lease-{suffix}.json'
        consumed_path = state_root / f'lease-consumed-{suffix}.json'
        rejected_path = state_root / f'lease-rejected-{suffix}.json'
        lease_binding_state = 'CONSUMED' if consumed_path.exists() else 'REJECTED' if rejected_path.exists() else 'ISSUED_NOT_CONSUMED' if lease_path.exists() else 'NOT_ISSUED'
        expected_terminal_transition_binding = {'child_process_creation_filetime_utc': deadline['child_process_creation_filetime_utc'], 'child_process_id': deadline['child_process_id'], 'child_process_image_path': deadline['child_process_image_path'], 'child_ready_sha256': deadline['child_ready_sha256'], 'command_complete_sha256': evidence_sha256(f'command-complete-{suffix}.json'), 'command_binding_sha256': deadline['command_binding_sha256'], 'command_descriptor_sha256': deadline['command_descriptor_sha256'], 'command_output_sha256': evidence_sha256(f'command-output-{suffix}.json'), 'command_ordinal': ordinal, 'deadline_sha256': hashlib.sha256(deadline_path.read_bytes()).hexdigest().upper(), 'gate_sequence': terminal['terminal_permit_gate_sequence'], 'lease_binding_state': lease_binding_state, 'lease_consumed_sha256': evidence_sha256(f'lease-consumed-{suffix}.json'), 'lease_sha256': evidence_sha256(f'start-lease-{suffix}.json'), 'next_command_binding_sha256': 'NONE', 'stage': 'IMMEDIATELY_BEFORE_TERMINAL_ACCEPTANCE', 'transition': 'ACCEPT_SCENARIO_TERMINAL'}
        assert terminal_permit_checked_ticks < int(deadline['deadline_monotonic_ticks'])
        assert terminal['terminal_permit_transition_binding_sha256'] == hashlib.sha256(_canonical_bytes(expected_terminal_transition_binding)).hexdigest().upper()
    assert terminal['child_created_before_ready'] is False
    assert terminal['zero_active_processes_before_cleanup'] is True
    conservative_residual = scenario == 'mutate_then_throw' or scenario in IMMEDIATE_DRIFT_SCENARIOS | CONTINUOUS_DRIFT_SCENARIOS
    expected_count = 1 if scenario == 'mutate_then_throw' else 2 if conservative_residual else 0
    expected_disposition = 'CONSERVATIVE_RESIDUAL_RETAINED' if conservative_residual else 'NO_INSTANCES_CREATED' if scenario in {'stale_state', 'parent_death_before_barrier'} else 'EXACT_INSTANCES_REMOVED'
    assert terminal['fake_instances_remaining'] is conservative_residual
    assert terminal['fake_instance_count_remaining'] == expected_count
    assert terminal['fake_cleanup_disposition'] == expected_disposition
    assert terminal['process_temp_remaining'] is False
    assert terminal['synthetic_destination_remaining'] is False
    assert re.fullmatch('[0-9a-f]{32}', terminal['terminal_slot_token'])
    assert terminal['expected_fault_observed'] is (scenario != 'success')
    assert terminal['command_timeout_detected'] is (scenario in TIMEOUT_SCENARIOS)
    assert terminal['monitor_overrun_detected'] is (scenario == 'monitor_overrun')
    assert terminal['policy_shape_tamper_rejected'] is (scenario == 'policy_shape_tamper')
    assert terminal['evidence_inventory_count'] > 0
    assert len(terminal['evidence_inventory_sha256']) == 64
    assert len(terminal['evidence_schema_inventory_sha256']) == 64
    _assert_timeout_propagation(state_root, terminal, scenario)
@pytest.mark.parametrize(('scenario', 'wait_marker', 'terminal_reason'), PARENT_DEATH_CASES, ids=[case[0] for case in PARENT_DEATH_CASES])
def test_parent_death_terminates_job_then_cleans_exact_fake_state(scenario: str, wait_marker: str, terminal_reason: str) -> None:
    rehearsal_id = f"ir-s1-test-{scenario.replace('_', '-')}"
    state_root = _state_root(rehearsal_id, scenario)
    process = subprocess.Popen(_coordinator_command(rehearsal_id, scenario), cwd=ROOT, env=_minimal_environment(), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        _wait_for_path(state_root / wait_marker)
        broker_started = _read_json(state_root / 'broker-started.json')
        process.kill()
        stdout, _ = process.communicate(timeout=5)
        assert process.returncode != 0
        assert stdout == b''
        _wait_for_path(state_root / 'terminal.json', timeout=15)
        terminal = _read_json(state_root / 'terminal.json')
        _assert_common_terminal(state_root, terminal, scenario)
        _assert_output_slot_claims(state_root, terminal)
        _assert_record_contract_and_authorization(state_root)
        _assert_evidence_inventory(state_root, terminal)
        assert not (state_root / 'rehearsal-output-manifest.json').exists()
        assert terminal['coordinator_loss_detected'] is True
        assert terminal['terminal_reason'] == terminal_reason
        fake_disposition = 'NO_INSTANCES_CREATED' if scenario == 'parent_death_before_barrier' else 'EXACT_INSTANCES_REMOVED'
        _assert_cleanup_evidence(state_root, scenario=scenario, fake_disposition=fake_disposition, fake_remaining=0, cleanup_writer='BROKER_AFTER_COORDINATOR_LOSS')
        assert terminal['job_terminated'] is True
        barrier_exists = scenario != 'parent_death_before_barrier'
        lease_exists = scenario in {'parent_death_after_lease', 'parent_death'}
        consumed_exists = scenario == 'parent_death'
        assert (state_root / 'barrier-ready.json').exists() is barrier_exists
        assert (state_root / 'start-lease-0001.json').exists() is lease_exists
        assert (state_root / 'lease-consumed-0001.json').exists() is consumed_exists
        assert (state_root / 'child-running-0001.json').exists() is consumed_exists
        assert terminal['barrier_ready_observed'] is barrier_exists
        assert terminal['suspended_assignment_verified'] is lease_exists
        assert terminal['start_lease_validated'] is consumed_exists
        _wait_for_process_exit(int(broker_started['broker_pid']))
        _assert_recorded_processes_exited(state_root)
    finally:
        try:
            try:
                if process.poll() is None:
                    process.kill()
            finally:
                process.wait(timeout=5)
        finally:
            try:
                if process.stdout is not None:
                    process.stdout.close()
            finally:
                if process.stderr is not None:
                    process.stderr.close()""",
    )
    expected_governed_edges = (
        ("_validate_canonical_json", "_validate_canonical_json"),
        ("_canonical_bytes", "_validate_canonical_json"),
        ("_payload", "_record_contract_manifest"),
        ("_payload", "_canonical_bytes"),
        ("_payload", "_capacity_contract"),
        ("_payload", "_governing_identities"),
        ("_state_root", "_canonical_bytes"),
        ("_state_root", "_payload"),
        ("_read_json", "_canonical_bytes"),
        ("_read_json", "_reject_duplicate_object_pairs"),
        ("_authorization_binding", "_canonical_bytes"),
        ("_authorization_binding", "_read_json"),
        ("_assert_authorization_binding", "_authorization_binding"),
        ("_assert_present_authorization_bindings", "_read_json"),
        ("_assert_present_authorization_bindings", "_assert_authorization_binding"),
        ("_expected_rule_operation", "_authorization_binding"),
        ("_assert_production_operation_shape", "_canonical_bytes"),
        ("_assert_mutation_ledger", "_read_json"),
        ("_assert_mutation_ledger", "_assert_authorization_binding"),
        ("_assert_mutation_ledger", "_hash_bundle"),
        ("_assert_mutation_ledger", "_expected_rule_operation"),
        ("_assert_mutation_ledger", "_assert_production_operation_shape"),
        ("_assert_recorded_processes_exited", "_wait_for_process_exit"),
        ("_assert_recorded_processes_exited", "_read_json"),
        ("_assert_local_cleanup_evidence", "_read_json"),
        ("_assert_local_cleanup_evidence", "_assert_authorization_binding"),
        ("_assert_timeout_propagation", "_read_json"),
        ("_assert_cleanup_evidence", "_canonical_bytes"),
        ("_assert_cleanup_evidence", "_read_json"),
        ("_assert_cleanup_evidence", "_assert_authorization_binding"),
        ("_assert_cleanup_evidence", "_hash_bundle"),
        ("_assert_cleanup_evidence", "_assert_mutation_ledger"),
        ("_assert_cleanup_evidence", "_assert_job_reconciliation_receipt"),
        ("_assert_cleanup_evidence", "_assert_local_cleanup_evidence"),
        ("_assert_cleanup_evidence", "_assert_timeout_propagation"),
        ("_assert_record_contract_and_authorization", "_record_contract_manifest"),
        ("_assert_record_contract_and_authorization", "_matching_record_contracts"),
        ("_assert_record_contract_and_authorization", "_canonical_bytes"),
        ("_assert_record_contract_and_authorization", "_payload"),
        ("_assert_record_contract_and_authorization", "_read_json"),
        ("_assert_record_contract_and_authorization", "_assert_present_authorization_bindings"),
        ("_assert_evidence_inventory", "_record_contract_manifest"),
        ("_assert_evidence_inventory", "_matching_record_contracts"),
        ("_assert_evidence_inventory", "_canonical_bytes"),
        ("_assert_evidence_inventory", "_capacity_contract"),
        ("_assert_evidence_inventory", "_read_json"),
        ("_assert_evidence_inventory", "_assert_authorization_binding"),
        ("_assert_common_terminal", "_canonical_bytes"),
        ("_assert_common_terminal", "_capacity_contract"),
        ("_assert_common_terminal", "_read_json"),
        ("_assert_common_terminal", "_authorization_binding"),
        ("_assert_common_terminal", "_assert_authorization_binding"),
        ("_assert_common_terminal", "_assert_timeout_propagation"),
        ("_assert_output_slot_claims", "_read_json"),
        ("test_parent_death_terminates_job_then_cleans_exact_fake_state", "_minimal_environment"),
        ("test_parent_death_terminates_job_then_cleans_exact_fake_state", "_state_root"),
        ("test_parent_death_terminates_job_then_cleans_exact_fake_state", "_coordinator_command"),
        ("test_parent_death_terminates_job_then_cleans_exact_fake_state", "_wait_for_path"),
        ("test_parent_death_terminates_job_then_cleans_exact_fake_state", "_wait_for_process_exit"),
        ("test_parent_death_terminates_job_then_cleans_exact_fake_state", "_read_json"),
        (
            "test_parent_death_terminates_job_then_cleans_exact_fake_state",
            "_assert_recorded_processes_exited",
        ),
        (
            "test_parent_death_terminates_job_then_cleans_exact_fake_state",
            "_assert_cleanup_evidence",
        ),
        (
            "test_parent_death_terminates_job_then_cleans_exact_fake_state",
            "_assert_record_contract_and_authorization",
        ),
        (
            "test_parent_death_terminates_job_then_cleans_exact_fake_state",
            "_assert_evidence_inventory",
        ),
        (
            "test_parent_death_terminates_job_then_cleans_exact_fake_state",
            "_assert_common_terminal",
        ),
        (
            "test_parent_death_terminates_job_then_cleans_exact_fake_state",
            "_assert_output_slot_claims",
        ),
    )
    if len("\n".join(expected_governed_source_chunks).encode("utf-8")) != 63439:
        return False
    expected_governed_name_set = frozenset(expected_governed_function_names)
    if len(expected_governed_name_set) != 31:
        return False
    fixture_name = "_refresh_then_preserve_gate_owned_ir_s1_evidence"
    expected_remaining_function_names = (
        "_canonical_capacity_sentinel",
        "_assert_canonical_capacity_sentinels_match_every_exact_byte_bound",
        "_run_coordinator",
        "_run_broker",
        "_assert_continuous_revalidation",
        "_assert_command_timeout_evidence",
        "_assert_drift_injection",
        "_assert_broker_failure_diagnostic",
        "_assert_bounded_failure",
        "_assert_command_deadline",
        "_assert_invariant_specific_lease_rejection",
        "_assert_lease_chain",
        "_assert_output_manifest",
        "test_canonical_json_v1_and_candidate23_exact_registries_are_frozen",
        "test_exact_entry_paths_contain_every_rehearsal_scenario",
        "test_inventory_seal_failure_is_nonterminal_and_leaves_no_postseal_evidence",
        "test_capacity_cap_plus_one_is_rejected_before_state_or_authority",
        "test_invariant_specific_broker_failures_are_bounded",
        "test_terminal_is_semantically_deterministic_for_equivalent_rehearsals",
        "test_create_once_state_and_broker_request_replay_fail_closed",
        "test_broker_rejects_non_derived_and_reparse_request_paths",
        "test_entry_surface_is_rehearsal_only_and_contains_no_forbidden_operation",
        "test_command_deadline_policy_has_no_optional_or_scenario_only_path",
        "test_unknown_mode_scenario_and_extra_argument_are_rejected_before_state",
    )
    expected_remaining_source_chunks = (
        r"""def _canonical_capacity_sentinel(schema: str, target_bytes: int) -> bytes:
    empty = _canonical_bytes({'payload_padding': '', 'schema': schema})
    assert len(empty) <= target_bytes
    sentinel = _canonical_bytes({'payload_padding': 'X' * (target_bytes - len(empty)), 'schema': schema})
    assert len(sentinel) == target_bytes
    return sentinel
def _assert_canonical_capacity_sentinels_match_every_exact_byte_bound() -> None:
    sample = _canonical_capacity_sentinel('mrie.ir_s1_continuous_revalidation_sample.v1', 1900)
    batch = _canonical_capacity_sentinel('mrie.ir_s1_continuous_revalidation_batch.v2', 2048 + CAPACITY_SAMPLES_PER_BATCH * len(sample) + CAPACITY_SAMPLES_PER_BATCH)
    inventory = _canonical_capacity_sentinel('mrie.ir_s1_evidence_inventory.v3', 1024 + CAPACITY_MAXIMUM_INVENTORY_MEMBERS * 640 + CAPACITY_MAXIMUM_INVENTORY_MEMBERS)
    timeout_tail = _canonical_capacity_sentinel('mrie.ir_s1_command_timeout_observed.v5', 8192 + (CAPACITY_SAMPLES_PER_BATCH - 1) * len(sample) + (CAPACITY_SAMPLES_PER_BATCH - 1))
    assert tuple(map(len, (sample, batch, inventory, timeout_tail))) == (1900, 40068, 34997, 44311)
    assert len(batch) <= 43018
    assert len(timeout_tail) <= 45065
    fixture_inventory_bytes = 1024 + CAPACITY_FIXTURE_INVENTORY_MEMBERS * 640 + CAPACITY_FIXTURE_INVENTORY_MEMBERS
    assert fixture_inventory_bytes == 25382
    fixture_final_phase_bytes = 34 * 65536 + CAPACITY_MAXIMUM_BATCHES_TOTAL * 43018 + fixture_inventory_bytes + 2 * 65536
    assert fixture_final_phase_bytes == CAPACITY_FIXTURE_FINAL_PHASE_BYTE_BOUND == 2556750
def _run_coordinator(rehearsal_id: str, scenario: str, *, timeout: float=35) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(_coordinator_command(rehearsal_id, scenario), cwd=ROOT, env=_minimal_environment(), stdin=subprocess.DEVNULL, capture_output=True, check=False, timeout=timeout)
def _run_broker(request_path: Path) -> subprocess.CompletedProcess[bytes]:
    environment = _minimal_environment()
    process_temp = request_path.parent / 'process-temp'
    if process_temp.is_dir():
        environment['TEMP'] = str(process_temp)
        environment['TMP'] = str(process_temp)
    return subprocess.run([str(POWERSHELL), '-NoLogo', '-NoProfile', '-NonInteractive', '-File', str(BROKER), '-Mode', 'REHEARSE_TOOL', '-RequestPath', str(request_path)], cwd=ROOT, env=environment, stdin=subprocess.DEVNULL, capture_output=True, check=False, timeout=20)
def _assert_continuous_revalidation(state_root: Path, scenario: str) -> None:
    paths = sorted(state_root.glob('continuous-revalidation-batch-*.json'))
    prior_hash = '0' * 64
    prior_sequence = 0
    global_sample_sequence = 0
    command_batch_counts: dict[int, int] = {}
    command_sample_counts: dict[int, int] = {}
    prior_command_ordinal = 0
    expected_maximum_batches_per_command = 2 if scenario == 'fast_schedule_capacity_boundary' else 1
    observations: list[dict[str, Any]] = []
    for global_batch_sequence, path in enumerate(paths, start=1):
        assert path.name == f'continuous-revalidation-batch-{global_batch_sequence:04d}.json'
        record = _read_json(path)
        assert len(path.read_bytes()) <= 43018
        assert set(record) == CONTINUOUS_REVALIDATION_BATCH_KEYS
        assert record['schema'] == 'mrie.ir_s1_continuous_revalidation_batch.v2'
        assert record['global_batch_sequence'] == global_batch_sequence
        assert record['previous_batch_sequence'] == prior_sequence
        assert record['previous_batch_sha256'] == prior_hash
        assert record['capacity_contract_sha256'] == hashlib.sha256(_canonical_bytes(_capacity_contract())).hexdigest().upper()
        samples = record['samples']
        assert 1 <= record['sample_count'] == len(samples) <= CAPACITY_SAMPLES_PER_BATCH
        command_ordinal = record['command_ordinal']
        assert 1 <= command_ordinal <= CAPACITY_MAXIMUM_COMMANDS
        assert command_ordinal >= prior_command_ordinal
        command_batch_counts[command_ordinal] = command_batch_counts.get(command_ordinal, 0) + 1
        assert command_batch_counts[command_ordinal] == record['command_batch_sequence']
        assert command_batch_counts[command_ordinal] <= CAPACITY_MAXIMUM_BATCHES_PER_COMMAND
        assert command_batch_counts[command_ordinal] <= expected_maximum_batches_per_command
        prior_command_sample_count = command_sample_counts.get(command_ordinal, 0)
        for batch_sample_index, sample in enumerate(samples, start=1):
            global_sample_sequence += 1
            assert set(sample) == CONTINUOUS_REVALIDATION_SAMPLE_KEYS
            assert len(_canonical_bytes(sample)) <= 1900
            assert sample['cadence_sequence'] == global_sample_sequence
            assert sample['command_ordinal'] == command_ordinal
            assert sample['command_sample_count'] == prior_command_sample_count + batch_sample_index
            assert sample['evidence_basis'] == ('SYNTHETIC_CAPACITY_BOUNDARY' if scenario == 'fast_schedule_capacity_boundary' else 'ACTUAL_MONOTONIC_REVALIDATION')
            observations.append(sample)
        command_sample_counts[command_ordinal] = prior_command_sample_count + len(samples)
        assert command_sample_counts[command_ordinal] <= CAPACITY_MAXIMUM_SAMPLES_PER_COMMAND
        assert record['first_global_cadence_sequence'] == samples[0]['cadence_sequence']
        assert record['last_global_cadence_sequence'] == samples[-1]['cadence_sequence']
        batch_payload = {'authorization_payload_sha256': record['authorization_payload_sha256'], 'capacity_contract_sha256': record['capacity_contract_sha256'], 'command_batch_sequence': record['command_batch_sequence'], 'command_deadline_monotonic_ticks': record['command_deadline_monotonic_ticks'], 'command_deadline_sha256': record['command_deadline_sha256'], 'command_ordinal': record['command_ordinal'], 'first_global_cadence_sequence': record['first_global_cadence_sequence'], 'global_batch_sequence': record['global_batch_sequence'], 'last_global_cadence_sequence': record['last_global_cadence_sequence'], 'previous_batch_sequence': record['previous_batch_sequence'], 'previous_batch_sha256': record['previous_batch_sha256'], 'sample_count': record['sample_count'], 'samples': record['samples']}
        assert record['batch_sha256'] == hashlib.sha256(_canonical_bytes(batch_payload)).hexdigest().upper()
        prior_sequence = global_batch_sequence
        prior_hash = record['batch_sha256']
        prior_command_ordinal = command_ordinal
    assert len(paths) <= CAPACITY_MAXIMUM_BATCHES_TOTAL
    assert global_sample_sequence <= CAPACITY_MAXIMUM_SAMPLES_TOTAL
    prior_observed_ticks = 0
    for observation in observations:
        observed_ticks = int(observation['observed_monotonic_ticks'])
        admitted_ticks = int(observation['admitted_monotonic_ticks'])
        assert observed_ticks > prior_observed_ticks
        assert admitted_ticks >= observed_ticks
        assert observation['previous_observed_monotonic_ticks'] == ('NONE' if prior_observed_ticks == 0 else str(prior_observed_ticks))
        expected_hashes = _hash_bundle(observation, 'expected')
        observed_hashes = _hash_bundle(observation, 'observed')
        mismatches = {component for component in FINGERPRINT_COMPONENTS if expected_hashes[component] != observed_hashes[component]}
        expected_classification = {('ACTUAL_MONOTONIC_REVALIDATION', 'MATCH'): 'ORDINARY_MONITORING_MATCH', ('ACTUAL_MONOTONIC_REVALIDATION', 'DRIFT'): 'ORDINARY_MONITORING_DRIFT', ('SYNTHETIC_CAPACITY_BOUNDARY', 'MATCH'): 'SYNTHETIC_CAPACITY_MATCH'}.get((observation['evidence_basis'], observation['state']))
        assert expected_classification is not None
        assert observation['classification'] == expected_classification
        if observation['state'] == 'MATCH':
            assert observation['drift_component'] == 'NONE'
            assert not mismatches
        else:
            assert observation['state'] == 'DRIFT'
            assert observation['drift_component'] in DRIFT_HASH_MISMATCHES
            assert mismatches == DRIFT_HASH_MISMATCHES[observation['drift_component']]
        prior_observed_ticks = observed_ticks
    drift_observations = [item for item in observations if item['state'] == 'DRIFT']
    if scenario in CONTINUOUS_DRIFT_SCENARIOS:
        assert drift_observations
        assert drift_observations[0]['cadence_sequence'] == 3
        assert drift_observations[0]['drift_component'] == CONTINUOUS_DRIFT_SCENARIOS[scenario]
    else:
        assert not drift_observations
    if scenario == 'monitor_overrun':
        assert len(paths) == 1
        assert global_sample_sequence == 10
        assert not (state_root / 'continuous-revalidation-batch-0002.json').exists()
        overrun_path = state_root / 'monitor-overrun-observed-0001.json'
        overrun = _read_json(overrun_path)
        deadline_path = state_root / 'command-deadline-0001.json'
        deadline = _read_json(deadline_path)
        cadence_ticks = int(observations[-1]['cadence_ticks'])
        assert set(overrun) == MONITOR_OVERRUN_KEYS
        _assert_authorization_binding(state_root, overrun)
        assert overrun['schema'] == 'mrie.ir_s1_monitor_overrun.v6'
        assert overrun['capacity_contract_sha256'] == hashlib.sha256(_canonical_bytes(_capacity_contract())).hexdigest().upper()
        assert overrun['command_ordinal'] == 1
        assert overrun['cadence_milliseconds'] == 500
        assert overrun['command_deadline_sha256'] == hashlib.sha256(deadline_path.read_bytes()).hexdigest().upper()
        assert overrun['last_admitted_cadence_sequence'] == global_sample_sequence
        assert overrun['deadline_precedence_checked'] is True
        assert overrun['active_processes_at_terminal_observation'] == 0
        assert overrun['fixture_child_terminated'] is True
        assert overrun['termination_exit_code'] == 409
        assert overrun['sample_admitted'] is False
        assert overrun['observed_terminal_signal'] == 'CHILD_EXITED'
        assert int(overrun['missed_interval_deadline_ticks']) == int(overrun['scheduled_monotonic_ticks']) + cadence_ticks
        assert int(overrun['observed_monotonic_ticks']) >= int(overrun['missed_interval_deadline_ticks'])
        assert int(overrun['observed_monotonic_ticks']) < int(deadline['deadline_monotonic_ticks'])
    else:
        assert not list(state_root.glob('monitor-overrun-observed-*.json'))
    if scenario == 'fast_schedule_capacity_boundary':
        assert [record['sample_count'] for record in map(_read_json, paths)] == [19, 1, 19, 1]
        assert [record['command_ordinal'] for record in map(_read_json, paths)] == [1, 1, 2, 2]
    if scenario in TIMEOUT_SCENARIOS:
        _assert_command_timeout_evidence(state_root, scenario, paths)""",
        r"""def _assert_command_timeout_evidence(state_root: Path, scenario: str, cadence_paths: list[Path]) -> None:
    batch_records = [_read_json(path) for path in cadence_paths]
    total_samples = sum((record['sample_count'] for record in batch_records))
    timeout_path = state_root / 'command-timeout-observed-0001.json'
    timeout = _read_json(timeout_path)
    assert len(timeout_path.read_bytes()) <= 8192
    assert set(timeout) == COMMAND_TIMEOUT_KEYS
    _assert_authorization_binding(state_root, timeout)
    assert timeout['schema'] == 'mrie.ir_s1_command_timeout_observed.v5'
    assert timeout['scenario'] == scenario
    assert timeout['command_ordinal'] == 1
    assert timeout['reason'] == 'MAXIMUM_MONOTONIC_DEADLINE_EXPIRED'
    assert timeout['timeout_expired'] is True
    assert timeout['post_deadline_sample_admitted'] is False
    assert timeout['post_deadline_terminal_outcome_admitted'] is False
    assert timeout['job_stop_requested'] is True
    reconciliation = timeout['job_reconciliation_receipt']
    _assert_job_reconciliation_receipt(reconciliation, purpose='COMMAND_DEADLINE_EXPIRY', exit_code=408, first_observation_failed=scenario == 'posttermination_observation_failure')
    assert timeout['job_reconciliation_receipt_sha256'] == hashlib.sha256(_canonical_bytes(reconciliation)).hexdigest().upper()
    deadline_path = state_root / 'command-deadline-0001.json'
    deadline = _read_json(deadline_path)
    deadline_ticks = int(deadline['deadline_monotonic_ticks'])
    observed_ticks = int(timeout['observed_monotonic_ticks'])
    reconciled_ticks = int(reconciliation['completed_monotonic_ticks'])
    tail_disposition = timeout['uncommitted_tail_disposition']
    expected_last_sequence = total_samples
    if tail_disposition == 'PREDEADLINE_UNCOMMITTED_DIAGNOSTIC':
        expected_last_sequence += timeout['uncommitted_tail_count']
    assert timeout['command_deadline_sha256'] == hashlib.sha256(deadline_path.read_bytes()).hexdigest().upper()
    assert timeout['command_deadline_issued_monotonic_ticks'] == deadline['issued_monotonic_ticks']
    assert timeout['deadline_monotonic_ticks'] == str(deadline_ticks)
    assert timeout['command_deadline_duration_milliseconds'] == deadline['command_deadline_duration_milliseconds']
    assert timeout['command_deadline_policy'] == deadline['command_deadline_policy']
    assert timeout['command_maximum_duration_milliseconds'] == deadline['command_maximum_duration_milliseconds']
    assert timeout['monotonic_frequency'] == deadline['monotonic_frequency']
    assert observed_ticks >= deadline_ticks
    assert reconciled_ticks >= observed_ticks
    assert timeout['last_admitted_cadence_sequence'] == expected_last_sequence
    assert timeout['capacity_contract_sha256'] == hashlib.sha256(_canonical_bytes(_capacity_contract())).hexdigest().upper()
    expected_durable_hash = batch_records[-1]['batch_sha256'] if batch_records else '0' * 64
    if tail_disposition == 'FLUSH_CROSSED_DEADLINE_NOT_ADMITTED':
        expected_durable_hash = batch_records[-1]['previous_batch_sha256']
    assert timeout['durable_batch_chain_sha256'] == expected_durable_hash
    assert 0 <= timeout['uncommitted_tail_count'] < CAPACITY_SAMPLES_PER_BATCH
    assert timeout['uncommitted_tail_disposition'] in {'NONE', 'PREDEADLINE_UNCOMMITTED_DIAGNOSTIC', 'FLUSH_CROSSED_DEADLINE_NOT_ADMITTED'}
    if batch_records and tail_disposition != 'PREDEADLINE_UNCOMMITTED_DIAGNOSTIC':
        last = batch_records[-1]['samples'][-1]
        assert timeout['last_admitted_monotonic_ticks'] == last['observed_monotonic_ticks']
        assert timeout['last_admission_monotonic_ticks'] == last['admitted_monotonic_ticks']
        assert int(timeout['last_admitted_monotonic_ticks']) < deadline_ticks
        assert int(timeout['last_admission_monotonic_ticks']) < deadline_ticks
    elif expected_last_sequence == 0:
        assert timeout['last_admitted_monotonic_ticks'] == 'NONE'
        assert timeout['last_admission_monotonic_ticks'] == 'NONE'
    else:
        assert 0 < int(timeout['last_admitted_monotonic_ticks']) < deadline_ticks
        assert 0 < int(timeout['last_admission_monotonic_ticks']) < deadline_ticks
    sequence_proof = {'command_ordinal': 1, 'deadline_monotonic_ticks': str(deadline_ticks), 'last_admitted_cadence_sequence': expected_last_sequence, 'last_admitted_monotonic_ticks': timeout['last_admitted_monotonic_ticks'], 'last_admission_monotonic_ticks': timeout['last_admission_monotonic_ticks'], 'post_deadline_sample_admitted': False, 'post_deadline_terminal_outcome_admitted': False}
    assert timeout['no_post_deadline_sequence_proof_sha256'] == hashlib.sha256(_canonical_bytes(sequence_proof)).hexdigest().upper()
    assert not (state_root / f'continuous-revalidation-batch-{len(cadence_paths) + 1:04d}.json').exists()
    if scenario == 'hung_ordinary_command':
        assert not list(state_root.glob('monitor-overrun-observed-*.json'))
        assert reconciliation['first_posttermination_observation_active_processes'] == 0
        assert not (state_root / 'command-output-0001.json').exists()
        assert not (state_root / 'command-complete-0001.json').exists()
    elif scenario == 'command_timeout':
        assert reconciliation['first_posttermination_observation_active_processes'] == 0
        assert not (state_root / 'command-output-0001.json').exists()
        assert not (state_root / 'command-complete-0001.json').exists()
    elif scenario == 'deadline_cadence_collision':
        assert timeout['precedence_stage'] == 'FORCED_COLLISION_WAKE'
        assert timeout['competing_terminal_signal'] == 'NOT_OBSERVED_DEADLINE_PRECEDENCE'
        assert reconciliation['first_posttermination_observation_active_processes'] == 0
        assert (state_root / 'command-output-0001.json').is_file()
        assert (state_root / 'command-complete-0001.json').is_file()
        assert not list(state_root.glob('monitor-overrun-observed-*.json'))
        assert not cadence_paths
        assert timeout['durable_batch_chain_sha256'] == '0' * 64
        assert timeout['uncommitted_tail_disposition'] == 'PREDEADLINE_UNCOMMITTED_DIAGNOSTIC'
        assert timeout['uncommitted_tail_count'] == 2
        assert timeout['last_admitted_cadence_sequence'] == 2
        cadence_ticks = int(_capacity_contract()['cadence_ticks'])
        assert observed_ticks >= int(timeout['scheduled_monotonic_ticks']) + cadence_ticks
        completed = _read_json(state_root / 'command-complete-0001.json')
        assert int(completed['admitted_monotonic_ticks']) < deadline_ticks <= observed_ticks
    elif scenario == 'completion_handoff_deadline_crossing':
        assert timeout['precedence_stage'] == 'AFTER_COMPLETION_JOB_AND_POLICY_HANDOFF'
        assert timeout['competing_terminal_signal'] == 'CHILD_EXITED'
        assert reconciliation['first_posttermination_observation_active_processes'] == 0
        assert not (state_root / 'command-deadline-0002.json').exists()
        assert (state_root / 'command-output-0001.json').is_file()
        assert (state_root / 'command-complete-0001.json').is_file()
    elif scenario == 'deadline_revalidation_crossing':
        assert timeout['precedence_stage'].endswith('_AFTER_RETAINED_DEADLINE_REVALIDATION')
        assert reconciliation['first_posttermination_observation_active_processes'] == 0
    elif scenario == 'delayed_permit_consumption':
        assert timeout['precedence_stage'] == 'AFTER_COMPLETION_JOB_AND_POLICY_HANDOFF_FINAL_ADJACENT_CONSUMPTION'
        assert timeout['competing_terminal_signal'] == 'CHILD_EXITED'
        assert reconciliation['first_posttermination_observation_active_processes'] == 0
    elif scenario == 'next_deadline_transition_pause':
        assert timeout['precedence_stage'] == 'IMMEDIATELY_BEFORE_NEXT_COMMAND_DEADLINE_FINAL_ADJACENT_CONSUMPTION'
        assert (state_root / 'child-ready-0002.json').is_file()
        for absent_name in ('command-deadline-0002.json', 'prestart-revalidation-0002.json', 'start-lease-0002.json', 'lease-consumed-0002.json', 'child-running-0002.json', 'command-output-0002.json', 'command-complete-0002.json'):
            assert not (state_root / absent_name).exists()
    elif scenario == 'posttermination_observation_failure':
        assert reconciliation['first_posttermination_observation_outcome'] == 'FAILED'
        assert reconciliation['first_posttermination_observation_active_processes'] is None
    else:
        assert scenario == 'batch_flush_deadline_crossing'
        assert timeout['precedence_stage'].startswith('AFTER_CONTINUOUS_BATCH_WRITE')
        assert timeout['uncommitted_tail_disposition'] == 'FLUSH_CROSSED_DEADLINE_NOT_ADMITTED'
        assert timeout['uncommitted_tail_count'] == 0
        assert reconciliation['first_posttermination_observation_active_processes'] == 0
        assert timeout['last_admitted_cadence_sequence'] == 10
        assert len(batch_records) == 1
        assert batch_records[0]['global_batch_sequence'] == 1
        assert timeout['durable_batch_chain_sha256'] == '0' * 64
        assert not (state_root / 'continuous-revalidation-batch-0002.json').exists()
def _assert_drift_injection(state_root: Path, scenario: str) -> None:
    paths = sorted(state_root.glob('drift-injection-*.json'))
    drift_scenarios = IMMEDIATE_DRIFT_SCENARIOS | CONTINUOUS_DRIFT_SCENARIOS
    if scenario not in drift_scenarios:
        assert not paths
        return
    assert [path.name for path in paths] == ['drift-injection-0001.json']
    injection = _read_json(paths[0])
    assert set(injection) == DRIFT_INJECTION_KEYS
    _assert_authorization_binding(state_root, injection)
    assert injection['schema'] == 'mrie.ir_s1_drift_injection.v1'
    assert injection['command_ordinal'] == 1
    assert injection['component'] == drift_scenarios[scenario]
    assert injection['cadence_sample_admitted'] is False
    assert int(injection['monotonic_frequency']) > 0
    assert int(injection['injected_monotonic_ticks']) > 0
    assert re.fullmatch('[0-9A-F]{64}', injection['expected_pre_backend_sha256'])
    assert re.fullmatch('[0-9A-F]{64}', injection['intended_post_backend_sha256'])
    assert injection['expected_pre_backend_sha256'] != injection['intended_post_backend_sha256']
    assert injection['expected_pre_backend_sha256'] == _read_json(state_root / 'barrier-ready.json')['fake_backend_sha256']
    if scenario in IMMEDIATE_DRIFT_SCENARIOS:
        assert injection['classification_mode'] == 'INJECTION_IMMEDIATE'
        assert injection['classification_performed'] is True
        assert injection['trigger_after_cadence_sequence'] == 0
        assert not list(state_root.glob('continuous-revalidation-batch-*.json'))
    else:
        assert injection['classification_mode'] == 'ORDINARY_MONITORING_DEFERRED'
        assert injection['classification_performed'] is False
        assert injection['trigger_after_cadence_sequence'] == 2
        observations = [sample for batch_path in sorted(state_root.glob('continuous-revalidation-batch-*.json')) for sample in _read_json(batch_path)['samples']]
        assert len(observations) >= 3
        trigger = observations[1]
        detection = observations[2]
        assert int(injection['injected_monotonic_ticks']) >= int(trigger['observed_monotonic_ticks'])
        assert detection['observed_backend_sha256'] == injection['intended_post_backend_sha256']
def _assert_broker_failure_diagnostic(
    diagnostic: dict[str, Any],
    *,
    state_root: Path,
    scenario: str,
) -> None:
    assert set(diagnostic) == BROKER_FAILURE_DIAGNOSTIC_KEYS
    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
    assert diagnostic["stage"] in BROKER_FAILURE_DIAGNOSTIC_STAGES
    assert diagnostic["stage"] == BOUNDED_FAILURE_DIAGNOSTIC_STAGES[scenario]
    assert type(diagnostic["exception_hresult"]) is int
    assert -(2**31) <= diagnostic["exception_hresult"] <= 2**31 - 1

    exception_type = diagnostic["exception_type"]
    assert type(exception_type) is str
    assert 1 <= len(exception_type) <= 256
    assert re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.+`]*", exception_type) is not None

    message_prefix = diagnostic["exception_message_prefix"]
    assert type(message_prefix) is str
    assert message_prefix
    assert all(unicodedata.category(character) != "Cc" for character in message_prefix)
    assert all(not 0xD800 <= ord(character) <= 0xDFFF for character in message_prefix)
    assert len(message_prefix.encode("utf-16-le")) // 2 <= 1_024
    assert str(ROOT) not in message_prefix
    assert str(state_root) not in message_prefix

    assert type(diagnostic["exception_message_scalar_repaired"]) is bool
    assert type(diagnostic["exception_message_sha256"]) is str
    assert re.fullmatch(
        r"[0-9A-F]{64}", diagnostic["exception_message_sha256"]
    ) is not None
    assert type(diagnostic["exception_message_truncated"]) is bool

    diagnostic_bytes = _canonical_bytes(diagnostic)
    framed_stderr = diagnostic_bytes + b"\n"
    assert len(diagnostic_bytes) <= BROKER_FAILURE_DIAGNOSTIC_MAXIMUM_BYTES
    assert len(framed_stderr) <= BROKER_FAILURE_STDERR_MAXIMUM_BYTES
    assert framed_stderr[-1:] == b"\n"
    assert b"\r" not in framed_stderr
    assert json.loads(framed_stderr[:-1]) == diagnostic

    assert set(BOUNDED_FAILURE_ORIGINAL_MESSAGES) == set(BOUNDED_FAILURE_SCENARIOS)
    expected_message = BOUNDED_FAILURE_ORIGINAL_MESSAGES[scenario]
    assert message_prefix == expected_message
    assert diagnostic["exception_message_scalar_repaired"] is False
    assert diagnostic["exception_message_sha256"] == (
        hashlib.sha256(expected_message.encode("utf-8")).hexdigest().upper()
    )
    assert diagnostic["exception_message_truncated"] is False


def _assert_bounded_failure(
    state_root: Path,
    scenario: str,
    expected_detail: str,
) -> dict[str, Any]:
    failure = _read_json(state_root / "failure.json")
    assert set(failure) == AUTHORIZATION_BINDING_KEYS | {
        "create_once_publication_disposition",
        "detail",
        "failure_diagnostic",
        "mode",
        "schema",
        "status",
    }
    _assert_authorization_binding(state_root, failure)
    assert failure["create_once_publication_disposition"] in {
        "NONE",
        "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE",
    }
    assert failure["create_once_publication_disposition"] == (
        "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
        if scenario == "unexpected_evidence_artifact"
        else "NONE"
    )
    assert failure["detail"] == expected_detail
    assert failure["mode"] == "REHEARSE_TOOL"
    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v3"
    assert failure["status"] == "FAIL_SYNTHETIC"
    _assert_broker_failure_diagnostic(
        failure["failure_diagnostic"], state_root=state_root, scenario=scenario
    )
    assert not (state_root / "terminal.json").exists()
    assert not (state_root / "evidence-inventory.json").exists()
    assert not (state_root / "rehearsal-output-manifest.json").exists()
    _assert_present_authorization_bindings(state_root)
    return failure""",
        r"""def _assert_command_deadline(state_root: Path, scenario: str, ordinal: int) -> dict[str, Any]:
    path = state_root / f'command-deadline-{ordinal:04d}.json'
    deadline = _read_json(path)
    child_ready_path = state_root / f'child-ready-{ordinal:04d}.json'
    child_ready = _read_json(child_ready_path)
    assert set(child_ready) == CHILD_READY_KEYS
    assert child_ready['schema'] == 'mrie.ir_s1_suspended_child.v2'
    assert child_ready['command_ordinal'] == ordinal
    assert child_ready['job_membership_verified'] is True
    assert child_ready['sole_job_member_verified'] is True
    assert child_ready['suspended'] is True
    assert child_ready['suspended_state_verified'] is True
    descriptor = child_ready['command_descriptor']
    assert set(descriptor) == COMMAND_DESCRIPTOR_KEYS
    assert set(descriptor['environment']) == {'SystemRoot', 'TEMP', 'TMP', 'WINDIR'}
    assert descriptor['schema'] == COMMAND_DESCRIPTOR_SCHEMA
    descriptor_sha256 = hashlib.sha256(_canonical_bytes(descriptor)).hexdigest().upper()
    assert child_ready['command_descriptor_sha256'] == descriptor_sha256
    assert set(deadline) == COMMAND_DEADLINE_KEYS
    _assert_authorization_binding(state_root, deadline)
    assert deadline['schema'] == 'mrie.ir_s1_command_deadline.v5'
    assert deadline['scenario'] == scenario
    assert deadline['command_ordinal'] == ordinal
    child_ready_sha256 = hashlib.sha256(child_ready_path.read_bytes()).hexdigest().upper()
    expected_binding = {'authorization_payload_sha256': deadline['authorization_payload_sha256'], 'child_process_creation_filetime_utc': child_ready['process_creation_filetime_utc'], 'child_process_id': child_ready['process_id'], 'child_process_image_path': child_ready['process_image_path'], 'child_ready_sha256': child_ready_sha256, 'command_descriptor_sha256': descriptor_sha256, 'command_ordinal': ordinal, 'job_name': descriptor['job_name'], 'scenario': scenario}
    assert deadline['child_ready_sha256'] == child_ready_sha256
    assert deadline['command_descriptor_sha256'] == descriptor_sha256
    assert deadline['child_process_id'] == child_ready['process_id']
    assert deadline['child_process_creation_filetime_utc'] == child_ready['process_creation_filetime_utc']
    assert deadline['child_process_image_path'] == child_ready['process_image_path']
    assert deadline['command_binding_sha256'] == hashlib.sha256(_canonical_bytes(expected_binding)).hexdigest().upper()
    transition_fixture = scenario in TRANSITION_FIXTURE_DEADLINE_SCENARIOS
    shorter_fixture = scenario in SHORT_FIXTURE_DEADLINE_SCENARIOS or transition_fixture
    expected_duration = BATCH_FLUSH_FIXTURE_DEADLINE_MILLISECONDS if scenario == 'batch_flush_deadline_crossing' else TRANSITION_FIXTURE_DEADLINE_MILLISECONDS if transition_fixture else SHORT_FIXTURE_DEADLINE_MILLISECONDS if shorter_fixture else COMMAND_MAXIMUM_DURATION_MILLISECONDS
    expected_policy = 'AUTHORIZED_SHORTER_FIXTURE' if shorter_fixture else 'UNIVERSAL_MAXIMUM'
    assert deadline['command_deadline_duration_milliseconds'] == expected_duration
    assert deadline['command_deadline_policy'] == expected_policy
    assert deadline['command_maximum_duration_milliseconds'] == COMMAND_MAXIMUM_DURATION_MILLISECONDS
    issued = int(deadline['issued_monotonic_ticks'])
    duration_ticks = int(deadline['duration_ticks'])
    deadline_ticks = int(deadline['deadline_monotonic_ticks'])
    frequency = int(deadline['monotonic_frequency'])
    assert issued > 0
    assert frequency > 0
    assert duration_ticks == (frequency * expected_duration + 999) // 1000
    assert deadline_ticks == issued + duration_ticks
    assert deadline_ticks > issued
    predecessor_fields = {'predecessor_checked_monotonic_ticks', 'predecessor_command_complete_sha256', 'predecessor_command_deadline_sha256', 'predecessor_command_ordinal', 'predecessor_command_output_sha256', 'predecessor_gate_sequence', 'predecessor_lease_consumed_sha256', 'predecessor_start_lease_sha256', 'predecessor_transition_binding_sha256'}
    assert predecessor_fields <= set(deadline)
    if ordinal == 1:
        assert deadline['predecessor_command_ordinal'] == 0
        assert deadline['predecessor_gate_sequence'] == 0
        for field in predecessor_fields - {'predecessor_command_ordinal', 'predecessor_gate_sequence'}:
            assert deadline[field] == 'NONE'
    else:
        predecessor_ordinal = ordinal - 1
        predecessor_paths = {'deadline': state_root / f'command-deadline-{predecessor_ordinal:04d}.json', 'start_lease': state_root / f'start-lease-{predecessor_ordinal:04d}.json', 'lease_consumed': state_root / f'lease-consumed-{predecessor_ordinal:04d}.json', 'command_output': state_root / f'command-output-{predecessor_ordinal:04d}.json', 'command_complete': state_root / f'command-complete-{predecessor_ordinal:04d}.json'}
        predecessor_records = {name: _read_json(predecessor_path) for name, predecessor_path in predecessor_paths.items()}
        predecessor_hashes = {name: hashlib.sha256(predecessor_path.read_bytes()).hexdigest().upper() for name, predecessor_path in predecessor_paths.items()}
        assert deadline['predecessor_command_ordinal'] == predecessor_ordinal
        assert 0 < int(deadline['predecessor_checked_monotonic_ticks']) < issued
        assert deadline['predecessor_gate_sequence'] > 0
        assert deadline['predecessor_command_deadline_sha256'] == predecessor_hashes['deadline']
        assert deadline['predecessor_start_lease_sha256'] == predecessor_hashes['start_lease']
        assert deadline['predecessor_lease_consumed_sha256'] == predecessor_hashes['lease_consumed']
        assert deadline['predecessor_command_output_sha256'] == predecessor_hashes['command_output']
        assert deadline['predecessor_command_complete_sha256'] == predecessor_hashes['command_complete']
        predecessor_deadline = predecessor_records['deadline']
        transition_binding = {'child_process_creation_filetime_utc': predecessor_deadline['child_process_creation_filetime_utc'], 'child_process_id': predecessor_deadline['child_process_id'], 'child_process_image_path': predecessor_deadline['child_process_image_path'], 'child_ready_sha256': predecessor_deadline['child_ready_sha256'], 'command_complete_sha256': predecessor_hashes['command_complete'], 'command_binding_sha256': predecessor_deadline['command_binding_sha256'], 'command_descriptor_sha256': predecessor_deadline['command_descriptor_sha256'], 'command_output_sha256': predecessor_hashes['command_output'], 'command_ordinal': predecessor_ordinal, 'deadline_sha256': predecessor_hashes['deadline'], 'gate_sequence': deadline['predecessor_gate_sequence'], 'lease_binding_state': 'CONSUMED', 'lease_consumed_sha256': predecessor_hashes['lease_consumed'], 'lease_sha256': predecessor_hashes['start_lease'], 'next_command_binding_sha256': deadline['command_binding_sha256'], 'stage': 'IMMEDIATELY_BEFORE_NEXT_COMMAND_DEADLINE', 'transition': 'ISSUE_NEXT_COMMAND_DEADLINE'}
        assert deadline['predecessor_transition_binding_sha256'] == hashlib.sha256(_canonical_bytes(transition_binding)).hexdigest().upper()
    return deadline
def _assert_invariant_specific_lease_rejection(state_root: Path, scenario: str) -> None:
    rejected_ordinal = LEASE_REJECTION_ORDINALS[scenario]
    expected_count = 2 if scenario == 'duplicate_revalidation' else 1
    barrier = _read_json(state_root / 'barrier-ready.json')
    assert set(barrier) == BARRIER_KEYS
    _assert_authorization_binding(state_root, barrier)
    assert barrier['schema'] == 'mrie.ir_s1_fake_barrier_ready.v1'
    assert barrier['lease_sequence'] == 0
    assert barrier['revalidation_sequence'] == 0
    assert barrier['job_active_processes'] == 0
    lease_paths = sorted(state_root.glob('start-lease-*.json'))
    prestart_paths = sorted(state_root.glob('prestart-revalidation-*.json'))
    assert len(lease_paths) == expected_count
    assert len(prestart_paths) == expected_count
    observed_nonces: list[str] = []
    for ordinal, (lease_path, prestart_path) in enumerate(zip(lease_paths, prestart_paths, strict=True), start=1):
        suffix = f'{ordinal:04d}'
        assert lease_path.name == f'start-lease-{suffix}.json'
        assert prestart_path.name == f'prestart-revalidation-{suffix}.json'
        lease_bytes = lease_path.read_bytes()
        prestart_bytes = prestart_path.read_bytes()
        lease = _read_json(lease_path)
        prestart = _read_json(prestart_path)
        deadline = _assert_command_deadline(state_root, scenario, ordinal)
        assert set(lease) == LEASE_KEYS
        assert set(prestart) == PRESTART_KEYS
        _assert_authorization_binding(state_root, lease)
        _assert_authorization_binding(state_root, prestart)
        assert lease['schema'] == 'mrie.ir_s1_start_lease.v3'
        assert prestart['schema'] == 'mrie.ir_s1_fake_prestart_revalidation.v1'
        assert lease['prestart_revalidation_sha256'] == hashlib.sha256(prestart_bytes).hexdigest().upper()
        assert lease['command_ordinal'] == ordinal
        assert lease['command_deadline_sha256'] == hashlib.sha256((state_root / f'command-deadline-{suffix}.json').read_bytes()).hexdigest().upper()
        assert lease['command_deadline_monotonic_ticks'] == deadline['deadline_monotonic_ticks']
        assert lease['command_deadline_duration_milliseconds'] == deadline['command_deadline_duration_milliseconds']
        assert lease['command_deadline_policy'] == deadline['command_deadline_policy']
        assert lease['command_binding_sha256'] == deadline['command_binding_sha256']
        assert lease['command_descriptor_sha256'] == deadline['command_descriptor_sha256']
        assert lease['child_ready_sha256'] == deadline['child_ready_sha256']
        assert lease['process_id'] == deadline['child_process_id']
        assert lease['process_creation_filetime_utc'] == deadline['child_process_creation_filetime_utc']
        assert lease['process_image_path'] == deadline['child_process_image_path']
        assert lease['command_maximum_duration_milliseconds'] == deadline['command_maximum_duration_milliseconds']
        assert lease['process_id'] == _read_json(state_root / f'child-ready-{suffix}.json')['process_id']
        assert lease['job_name'] == barrier['job_name']
        assert lease['expected_fake_backend_sha256'] == barrier['fake_backend_sha256']
        assert lease['observed_fake_backend_sha256'] == barrier['fake_backend_sha256']
        assert prestart['expected_fake_backend_sha256'] == barrier['fake_backend_sha256']
        assert prestart['observed_fake_backend_sha256'] == barrier['fake_backend_sha256']
        assert prestart['expected_rule_filter_fingerprint_sha256'] == barrier['rule_filter_fingerprint_sha256']
        assert prestart['observed_rule_filter_fingerprint_sha256'] == barrier['rule_filter_fingerprint_sha256']
        assert prestart['expected_service_profile_fingerprint_sha256'] == barrier['service_profile_fingerprint_sha256']
        assert prestart['observed_service_profile_fingerprint_sha256'] == barrier['service_profile_fingerprint_sha256']
        assert prestart['state'] == 'MATCH'
        assert lease['sequence'] == ordinal
        assert re.fullmatch('lease-[a-f0-9]{24}-[0-9]{4}', lease['lease_nonce'])
        observed_nonces.append(lease['lease_nonce'])
        expected_revalidation = ordinal
        if scenario == 'skipped_revalidation':
            expected_revalidation = 2
        elif scenario == 'duplicate_revalidation' and ordinal == 2:
            expected_revalidation = 1
        assert prestart['revalidation_sequence'] == expected_revalidation
        assert lease['revalidation_sequence'] == expected_revalidation
        rule_matches = lease['rule_filter_fingerprint_sha256'] == barrier['rule_filter_fingerprint_sha256']
        service_matches = lease['service_profile_fingerprint_sha256'] == barrier['service_profile_fingerprint_sha256']
        if scenario == 'fingerprint_mismatch':
            assert rule_matches is not service_matches
        else:
            assert rule_matches
            assert service_matches
        issued = int(lease['issued_monotonic_ticks'])
        expiry = int(lease['expires_monotonic_ticks'])
        assert issued > 0
        assert int(lease['monotonic_frequency']) > 0
        assert expiry > issued
        if ordinal == rejected_ordinal:
            rejection = _read_json(state_root / f'lease-rejected-{suffix}.json')
            assert rejection == {'command_ordinal': ordinal, 'reason': LEASE_REJECTION_REASONS[scenario], 'schema': 'mrie.ir_s1_start_lease_rejection.v1'}
            assert not (state_root / f'lease-consumed-{suffix}.json').exists()
            assert not (state_root / f'child-running-{suffix}.json').exists()
            assert not (state_root / f'command-output-{suffix}.json').exists()
            assert not (state_root / f'command-complete-{suffix}.json').exists()
        else:
            consumed_path = state_root / f'lease-consumed-{suffix}.json'
            consumed = _read_json(consumed_path)
            assert set(consumed) == CONSUMED_LEASE_KEYS
            _assert_authorization_binding(state_root, consumed)
            assert consumed['lease_sha256'] == hashlib.sha256(lease_bytes).hexdigest().upper()
            assert consumed['lease_nonce'] == lease['lease_nonce']
            assert consumed['revalidation_sequence'] == expected_revalidation
            assert consumed['sequence'] == ordinal
            assert (state_root / f'child-running-{suffix}.json').is_file()
            assert (state_root / f'command-complete-{suffix}.json').is_file()
    assert len(observed_nonces) == len(set(observed_nonces))""",
        r"""def _assert_lease_chain(state_root: Path, scenario: str) -> None:
    if scenario in LEASE_REJECTION_REASONS:
        _assert_invariant_specific_lease_rejection(state_root, scenario)
        return
    barrier_path = state_root / 'barrier-ready.json'
    if scenario in {'mutate_then_throw', 'stale_state'}:
        assert not barrier_path.exists()
        assert not list(state_root.glob('prestart-revalidation-*.json'))
        assert not list(state_root.glob('start-lease-*.json'))
        return
    barrier = _read_json(barrier_path)
    assert set(barrier) == BARRIER_KEYS
    _assert_authorization_binding(state_root, barrier)
    assert barrier['schema'] == 'mrie.ir_s1_fake_barrier_ready.v1'
    assert barrier['lease_sequence'] == 0
    assert barrier['revalidation_sequence'] == 0
    assert barrier['job_active_processes'] == 0
    assert barrier['policy_backend'] == 'PROJECT_LOCAL_FAKE'
    expected_count = 2 if scenario in {'success', 'replayed_lease', 'fast_schedule_capacity_boundary'} else 1
    leases = sorted(state_root.glob('start-lease-*.json'))
    prestarts = sorted(state_root.glob('prestart-revalidation-*.json'))
    assert len(leases) == expected_count
    assert len(prestarts) == expected_count
    first_nonce: str | None = None
    for ordinal, (lease_path, prestart_path) in enumerate(zip(leases, prestarts, strict=True), start=1):
        suffix = f'{ordinal:04d}'
        assert lease_path.name == f'start-lease-{suffix}.json'
        assert prestart_path.name == f'prestart-revalidation-{suffix}.json'
        lease_bytes = lease_path.read_bytes()
        prestart_bytes = prestart_path.read_bytes()
        lease = _read_json(lease_path)
        prestart = _read_json(prestart_path)
        deadline = _assert_command_deadline(state_root, scenario, ordinal)
        assert set(lease) == LEASE_KEYS
        assert set(prestart) == PRESTART_KEYS
        assert lease['schema'] == 'mrie.ir_s1_start_lease.v3'
        assert prestart['schema'] == 'mrie.ir_s1_fake_prestart_revalidation.v1'
        assert prestart['state'] == 'MATCH'
        assert lease['authorization_id'] == barrier['authorization_id']
        assert lease['authorization_envelope_sha256'] == barrier['authorization_envelope_sha256']
        assert lease['authorization_payload_sha256'] == barrier['authorization_payload_sha256']
        assert prestart['authorization_id'] == barrier['authorization_id']
        assert prestart['authorization_envelope_sha256'] == barrier['authorization_envelope_sha256']
        assert prestart['authorization_payload_sha256'] == barrier['authorization_payload_sha256']
        assert lease['expected_fake_backend_sha256'] == barrier['fake_backend_sha256']
        assert lease['observed_fake_backend_sha256'] == barrier['fake_backend_sha256']
        assert lease['rule_filter_fingerprint_sha256'] == barrier['rule_filter_fingerprint_sha256']
        assert lease['service_profile_fingerprint_sha256'] == barrier['service_profile_fingerprint_sha256']
        assert prestart['expected_fake_backend_sha256'] == barrier['fake_backend_sha256']
        assert prestart['observed_fake_backend_sha256'] == barrier['fake_backend_sha256']
        assert prestart['expected_rule_filter_fingerprint_sha256'] == barrier['rule_filter_fingerprint_sha256']
        assert prestart['observed_rule_filter_fingerprint_sha256'] == barrier['rule_filter_fingerprint_sha256']
        assert prestart['expected_service_profile_fingerprint_sha256'] == barrier['service_profile_fingerprint_sha256']
        assert prestart['observed_service_profile_fingerprint_sha256'] == barrier['service_profile_fingerprint_sha256']
        assert lease['prestart_revalidation_sha256'] == hashlib.sha256(prestart_bytes).hexdigest().upper()
        assert lease['revalidation_sequence'] == ordinal
        assert prestart['revalidation_sequence'] == ordinal
        assert lease['command_ordinal'] == ordinal
        assert lease['command_deadline_sha256'] == hashlib.sha256((state_root / f'command-deadline-{suffix}.json').read_bytes()).hexdigest().upper()
        assert lease['command_deadline_monotonic_ticks'] == deadline['deadline_monotonic_ticks']
        assert lease['command_deadline_duration_milliseconds'] == deadline['command_deadline_duration_milliseconds']
        assert lease['command_deadline_policy'] == deadline['command_deadline_policy']
        assert lease['command_maximum_duration_milliseconds'] == deadline['command_maximum_duration_milliseconds']
        assert int(lease['issued_monotonic_ticks']) > 0
        assert int(lease['monotonic_frequency']) > 0
        assert re.fullmatch('lease-[a-f0-9]{24}-[0-9]{4}', lease['lease_nonce'])
        if ordinal == 1:
            first_nonce = lease['lease_nonce']
        if scenario == 'stale_lease':
            assert lease['expires_monotonic_ticks'] == '0'
            rejection = _read_json(state_root / f'lease-rejected-{suffix}.json')
            assert rejection == {'command_ordinal': ordinal, 'reason': 'STALE', 'schema': 'mrie.ir_s1_start_lease_rejection.v1'}
            assert not (state_root / f'lease-consumed-{suffix}.json').exists()
            assert not (state_root / f'child-running-{suffix}.json').exists()
        elif scenario == 'replayed_lease' and ordinal == 2:
            assert lease['sequence'] == 1
            assert lease['lease_nonce'] == first_nonce
            rejection = _read_json(state_root / f'lease-rejected-{suffix}.json')
            assert rejection == {'command_ordinal': ordinal, 'reason': 'NONCE_REPLAYED', 'schema': 'mrie.ir_s1_start_lease_rejection.v1'}
            assert not (state_root / f'lease-consumed-{suffix}.json').exists()
            assert not (state_root / f'child-running-{suffix}.json').exists()
        else:
            assert lease['sequence'] == ordinal
            assert int(lease['expires_monotonic_ticks']) > int(lease['issued_monotonic_ticks'])
            consumed = _read_json(state_root / f'lease-consumed-{suffix}.json')
            assert set(consumed) == CONSUMED_LEASE_KEYS
            assert consumed['schema'] == 'mrie.ir_s1_start_lease_consumed.v2'
            assert consumed['authorization_id'] == lease['authorization_id']
            assert consumed['authorization_envelope_sha256'] == lease['authorization_envelope_sha256']
            assert consumed['authorization_payload_sha256'] == lease['authorization_payload_sha256']
            assert consumed['command_binding_sha256'] == lease['command_binding_sha256']
            assert consumed['command_descriptor_sha256'] == lease['command_descriptor_sha256']
            assert consumed['command_ordinal'] == ordinal
            assert consumed['lease_nonce'] == lease['lease_nonce']
            assert consumed['lease_sha256'] == hashlib.sha256(lease_bytes).hexdigest().upper()
            assert consumed['revalidation_sequence'] == ordinal
            assert consumed['sequence'] == ordinal
            running = _read_json(state_root / f'child-running-{suffix}.json')
            assert running == {'command_binding_sha256': lease['command_binding_sha256'], 'command_descriptor_sha256': lease['command_descriptor_sha256'], 'command_ordinal': ordinal, 'process_creation_filetime_utc': lease['process_creation_filetime_utc'], 'process_id': lease['process_id'], 'process_image_path': lease['process_image_path'], 'schema': 'mrie.ir_s1_child_running.v2', 'start_lease_consumed': True}
def _assert_output_manifest(state_root: Path, captured_stdout: bytes) -> None:
    terminal_bytes = (state_root / 'terminal.json').read_bytes()
    inventory_bytes = (state_root / 'evidence-inventory.json').read_bytes()
    manifest_path = state_root / 'rehearsal-output-manifest.json'
    manifest_bytes = manifest_path.read_bytes()
    manifest = _read_json(manifest_path)
    authorization = _read_json(state_root / 'authorization.json')
    request = _read_json(state_root / 'request.json')
    assert set(manifest) == OUTPUT_MANIFEST_KEYS
    assert manifest['schema'] == 'mrie.ir_s1_rehearsal_output_manifest.v3'
    assert manifest['publication_stage'] == 'OUTPUT_WRITTEN'
    assert manifest['capacity_contract_sha256'] == hashlib.sha256(_canonical_bytes(_capacity_contract())).hexdigest().upper()
    assert manifest['total_continuous_batches'] <= CAPACITY_MAXIMUM_BATCHES_TOTAL
    assert manifest['total_continuous_samples'] <= CAPACITY_MAXIMUM_SAMPLES_TOTAL
    assert manifest['broker_registry_peak'] <= CAPACITY_CALCULATED_BROKER_RETAINED_IDENTITY_MAX
    assert manifest['coordinator_registry_peak'] <= 128
    assert manifest['aggregate_handle_peak_with_auxiliary'] == manifest['broker_registry_peak'] + manifest['coordinator_registry_peak'] + 32
    assert manifest['aggregate_handle_peak_with_auxiliary'] <= 288
    if manifest['capacity_fixture_command_count'] == 2:
        assert manifest['broker_registry_peak'] == CAPACITY_FIXTURE_BROKER_RETAINED_IDENTITY_PEAK
        assert manifest['coordinator_registry_peak'] == CAPACITY_FIXTURE_COORDINATOR_RETAINED_IDENTITY_PEAK
        assert manifest['aggregate_handle_peak_with_auxiliary'] == CAPACITY_FIXTURE_AGGREGATE_HANDLE_PEAK_WITH_AUXILIARY
        assert manifest['capacity_fixture_samples_per_command'] == 20
        assert manifest['capacity_fixture_total_samples'] == 40
        assert manifest['capacity_fixture_total_batches'] == 4
        assert len(list(state_root.iterdir())) == CAPACITY_FIXTURE_FINAL_JSON_RECORDS
        assert sum((path.stat().st_size for path in state_root.iterdir())) <= CAPACITY_FIXTURE_FINAL_PHASE_BYTE_BOUND
    assert manifest_bytes == _canonical_bytes(manifest)
    assert captured_stdout == manifest_bytes + b'\n'
    assert manifest['terminal_byte_count'] == len(terminal_bytes)
    assert manifest['terminal_sha256'] == hashlib.sha256(terminal_bytes).hexdigest().upper()
    assert manifest['evidence_inventory_byte_count'] == len(inventory_bytes)
    assert manifest['evidence_inventory_sha256'] == hashlib.sha256(inventory_bytes).hexdigest().upper()
    assert manifest['authorization_payload_sha256'] == authorization['authorization_payload_sha256']
    assert manifest['authorization_id'] == authorization['authorization_payload']['authorization_id']
    assert manifest['authorization_envelope_sha256'] == request['authorization_envelope_sha256']
    assert manifest['record_contract_manifest_sha256'] == authorization['authorization_payload']['record_contract_manifest_sha256']
    empty_sha256 = hashlib.sha256(b'').hexdigest().upper()
    assert manifest['broker_stdout_byte_count'] == 0
    assert manifest['broker_stdout_sha256'] == empty_sha256
    assert manifest['broker_stderr_byte_count'] == 0
    assert manifest['broker_stderr_sha256'] == empty_sha256
    command_paths = sorted(state_root.glob('command-output-*.json'))
    assert manifest['command_output_count'] == len(command_paths)
    assert len(manifest['command_outputs']) == len(command_paths)
    for receipt, command_path in zip(manifest['command_outputs'], command_paths, strict=True):
        command_bytes = command_path.read_bytes()
        command = _read_json(command_path)
        assert set(receipt) == COMMAND_OUTPUT_RECEIPT_KEYS
        assert receipt['command_ordinal'] == command['command_ordinal']
        assert receipt['record_byte_count'] == len(command_bytes)
        assert receipt['record_sha256'] == hashlib.sha256(command_bytes).hexdigest().upper()
        assert receipt['stderr_byte_count'] == command['stderr_byte_count']
        assert receipt['stderr_sha256'] == command['stderr_sha256']
        assert receipt['stdout_byte_count'] == command['stdout_byte_count']
        assert receipt['stdout_sha256'] == command['stdout_sha256']""",
        r"""def test_canonical_json_v1_and_candidate23_exact_registries_are_frozen() -> None:
    vectors = (({'z': 0, 'm': [{'b': 2, 'a': 1}, 'keep', None, True, False, -7], 'a': {'z': 2, 'a': 1}}, '7B2261223A7B2261223A312C227A223A327D2C226D223A5B7B2261223A312C2262223A327D2C226B656570222C6E756C6C2C747275652C66616C73652C2D375D2C227A223A307D', 'ACAC0830B9848FEC0803EC6952409BF685EACA1414CBCF7D6E235527AF234AA7'), ({'😀': 'grin', '\ue000': 'bmp-private', '𐀀': 'linear-b', 'é': 'precomposed', 'é': 'decomposed', 'A': 'ascii'}, '7B2241223A226173636969222C2265CC81223A226465636F6D706F736564222C22C3A9223A22707265636F6D706F736564222C22EE8080223A22626D702D70726976617465222C22F0908080223A226C696E6561722D62222C22F09F9880223A226772696E227D', 'AFC1DA737C115E68849EFAE90E42153522ABB60916A9F4EFFDAB01964FF9B253'), ({'unicode': '\u2028\u2029', 'text': 'quote" slash/ backslash\\', 'control': '\x00\x08\x0c\n\r\t\x1f'}, '7B22636F6E74726F6C223A225C75303030305C625C665C6E5C725C745C7530303166222C2274657874223A2271756F74655C2220736C6173682F206261636B736C6173685C5C222C22756E69636F6465223A22E280A8E280A9227D', '96226E942AB30B789228669400EA4150F988E573C54B323201DAAC172EEB82F5'), ({'zero': 0, 'max': 2 ** 63 - 1, 'min': -2 ** 63}, '7B226D6178223A393232333337323033363835343737353830372C226D696E223A2D393232333337323033363835343737353830382C227A65726F223A307D', 'F0312149245BC3A9766E8FE6E878016C359B5B8EA0BB65CF054F49ED68900F99'), ([], '5B5D', '4F53CDA18C2BAA0C0354BB5F9A3ECBE5ED12AB4D8E11BA873C2F11161202B945'), ({'empty': []}, '7B22656D707479223A5B5D7D', 'EDA9ECA4C570ABFBEF83A18BF980B82A2FC695C64FF34854FC129E7B06F128C0'))
    for value, expected_hex, expected_sha256 in vectors:
        encoded = _canonical_bytes(value)
        assert encoded == bytes.fromhex(expected_hex)
        assert hashlib.sha256(encoded).hexdigest().upper() == expected_sha256
        reparsed = json.loads(encoded, object_pairs_hook=_reject_duplicate_object_pairs)
        assert _canonical_bytes(reparsed) == encoded
    assert _canonical_bytes('é') != _canonical_bytes('é')
    duplicate = bytes.fromhex('7B2261223A312C2261223A327D')
    assert len(duplicate) == 13
    with pytest.raises(ValueError, match='duplicate'):
        json.loads(duplicate, object_pairs_hook=_reject_duplicate_object_pairs)
    cyclic: list[Any] = []
    cyclic.append(cyclic)
    too_deep: object = None
    for _ in range(13):
        too_deep = [too_deep]
    invalid_values = (1.0, float('nan'), float('inf'), Decimal('1.0'), 2 ** 63, -2 ** 63 - 1, {1: 'non-string-key'}, '\ud800', cyclic, too_deep)
    for invalid in invalid_values:
        with pytest.raises((TypeError, ValueError)):
            _canonical_bytes(invalid)
    compact_contract = _canonical_bytes([list(specification) for specification in RECORD_CONTRACT_SPECIFICATIONS])
    assert len(RECORD_CONTRACT_SPECIFICATIONS) == 41
    assert len(compact_contract) == 5086
    assert hashlib.sha256(compact_contract).hexdigest().upper() == '0F5078AFE82AC62BE9722E7B8D944AC78C62FF976F40AC3E8435E3BEBFA32F2A'
    expanded_contract = _canonical_bytes(_record_contract_manifest())
    expanded_sha256 = hashlib.sha256(expanded_contract).hexdigest().upper()
    assert len(expanded_contract) == 10857
    assert expanded_sha256 == 'A5E09793ACEC6BB0C9D3E2F0F34A0813E90D28633FF5FF61591B714C08ADE800'
    assert expanded_sha256 != '0F579F4BEFF6A1D83EAF830851E591AA9C77302ED02BBE50B392927F16B96825'
    timeout_registry = _canonical_bytes(list(TIMEOUT_SCENARIO_REGISTRY))
    assert len(timeout_registry) == 276
    assert hashlib.sha256(timeout_registry).hexdigest().upper() == TIMEOUT_SCENARIO_REGISTRY_SHA256
    short_registry = _canonical_bytes(list(SHORT_FIXTURE_DEADLINE_SCENARIO_REGISTRY))
    assert len(short_registry) == 118
    assert hashlib.sha256(short_registry).hexdigest().upper() == SHORT_FIXTURE_DEADLINE_SCENARIO_REGISTRY_SHA256
    transition_registry = _canonical_bytes(list(TRANSITION_FIXTURE_DEADLINE_SCENARIO_REGISTRY))
    assert len(transition_registry) == 135
    assert hashlib.sha256(transition_registry).hexdigest().upper() == TRANSITION_FIXTURE_DEADLINE_SCENARIO_REGISTRY_SHA256
    assert hashlib.sha256(_canonical_bytes(sorted(COMMAND_TIMEOUT_KEYS))).hexdigest().upper() == '71067DDD2A355E98E96B37BC8C771F1A5A3B45B21B3ABBC86F02366A9CCD7D4B'
    assert hashlib.sha256(_canonical_bytes(sorted(JOB_RECONCILIATION_RECEIPT_KEYS))).hexdigest().upper() == '7833057F3D09AFCE24B526F7C98A222E2480DE1D7FB4F8E5C32CDF4C735C8498'
    terminal_registry = _canonical_bytes(sorted(TERMINAL_KEYS))
    assert len(TERMINAL_KEYS) == 87
    assert len(terminal_registry) == 2554
    assert hashlib.sha256(terminal_registry).hexdigest().upper() == 'F614CEAB66B437345E47C9F581DBE5D41AC28CB062C34E61B909244B56BC428D'""",
        r"""@pytest.mark.parametrize('scenario', SCENARIOS, ids=SCENARIOS)
def test_exact_entry_paths_contain_every_rehearsal_scenario(scenario: str) -> None:
    rehearsal_id = f"ir-s1-test-{scenario.replace('_', '-')}"
    completed = _run_coordinator(rehearsal_id, scenario)
    assert completed.returncode == 0, completed.stderr.decode(errors='replace')
    assert completed.stderr == b''
    assert completed.stdout.endswith(b'\n')
    assert completed.stdout.count(b'\n') == 1
    state_root = _state_root(rehearsal_id, scenario)
    output_manifest = json.loads(completed.stdout)
    assert output_manifest == _read_json(state_root / 'rehearsal-output-manifest.json')
    terminal = _read_json(state_root / 'terminal.json')
    _assert_common_terminal(state_root, terminal, scenario)
    _assert_output_slot_claims(state_root, terminal)
    _assert_record_contract_and_authorization(state_root)
    _assert_lease_chain(state_root, scenario)
    _assert_continuous_revalidation(state_root, scenario)
    _assert_drift_injection(state_root, scenario)
    _assert_output_manifest(state_root, completed.stdout)
    conservative_residual = scenario == 'mutate_then_throw' or scenario in IMMEDIATE_DRIFT_SCENARIOS | CONTINUOUS_DRIFT_SCENARIOS
    assert (state_root / 'fake-policy-backend.json').exists() is conservative_residual
    _assert_cleanup_evidence(state_root, scenario=scenario, fake_disposition=terminal['fake_cleanup_disposition'], fake_remaining=terminal['fake_instance_count_remaining'], cleanup_writer='COORDINATOR')
    identities = _read_json(state_root / 'candidate-identities.json')
    assert set(identities) == AUTHORIZATION_BINDING_KEYS | {'governing_identities', 'governing_identity_count', 'governing_identity_manifest_sha256', 'schema'}
    _assert_authorization_binding(state_root, identities)
    assert identities['schema'] == 'mrie.ir_s1_candidate_identities.v2'
    expected_identities = _governing_identities()
    assert identities['governing_identities'] == expected_identities
    assert identities['governing_identity_count'] == len(expected_identities) == 22
    expected_identity_manifest = {'identities': expected_identities, 'schema': 'mrie.ir_s1_governing_identity_manifest.v1'}
    assert identities['governing_identity_manifest_sha256'] == hashlib.sha256(_canonical_bytes(expected_identity_manifest)).hexdigest().upper()
    authorization_payload = _read_json(state_root / 'authorization.json')['authorization_payload']
    assert authorization_payload['governing_identities'] == expected_identities
    assert authorization_payload['governing_identity_count'] == 22
    assert authorization_payload['governing_identity_manifest_sha256'] == identities['governing_identity_manifest_sha256']
    _assert_evidence_inventory(state_root, terminal)
    for evidence in state_root.glob('*.json'):
        _read_json(evidence)
    empty_sha256 = hashlib.sha256(b'').hexdigest().upper()
    for output_path in state_root.glob('command-output-*.json'):
        output = _read_json(output_path)
        assert set(output) == COMMAND_OUTPUT_KEYS
        _assert_authorization_binding(state_root, output)
        assert output['schema'] == 'mrie.ir_s1_bounded_command_output.v3'
        deadline_path = state_root / f"command-deadline-{output['command_ordinal']:04d}.json"
        deadline = _read_json(deadline_path)
        assert output['command_deadline_sha256'] == hashlib.sha256(deadline_path.read_bytes()).hexdigest().upper()
        assert output['command_binding_sha256'] == deadline['command_binding_sha256']
        assert output['command_descriptor_sha256'] == deadline['command_descriptor_sha256']
        assert output['command_deadline_monotonic_ticks'] == deadline['deadline_monotonic_ticks']
        assert int(output['admitted_monotonic_ticks']) < int(deadline['deadline_monotonic_ticks'])
        assert output['deadline_expired'] is False
        assert output['stdout_byte_count'] == 0
        assert output['stderr_byte_count'] == 0
        assert output['stdout_sha256'] == empty_sha256
        assert output['stderr_sha256'] == empty_sha256
    for complete_path in state_root.glob('command-complete-*.json'):
        complete = _read_json(complete_path)
        assert set(complete) == COMMAND_COMPLETE_KEYS
        _assert_authorization_binding(state_root, complete)
        assert complete['schema'] == 'mrie.ir_s1_command_complete.v3'
        deadline_path = state_root / f"command-deadline-{complete['command_ordinal']:04d}.json"
        deadline = _read_json(deadline_path)
        assert complete['command_deadline_sha256'] == hashlib.sha256(deadline_path.read_bytes()).hexdigest().upper()
        assert complete['command_binding_sha256'] == deadline['command_binding_sha256']
        assert complete['command_descriptor_sha256'] == deadline['command_descriptor_sha256']
        assert complete['command_deadline_monotonic_ticks'] == deadline['deadline_monotonic_ticks']
        assert int(complete['admitted_monotonic_ticks']) < int(deadline['deadline_monotonic_ticks'])
        assert complete['deadline_expired'] is False
    if scenario == 'success':
        assert terminal['barrier_ready_observed'] is True
        assert terminal['suspended_assignment_verified'] is True
        assert terminal['start_lease_validated'] is True
        assert terminal['expected_fault_observed'] is False
        assert terminal['terminal_reason'] == 'COMPLETE'
        assert len(list(state_root.glob('command-output-*.json'))) == 2
        assert len(list(state_root.glob('command-complete-*.json'))) == 2
    elif scenario == 'mutate_then_throw':
        assert terminal['mutation_intent_recorded'] is True
        assert terminal['mutate_then_throw_conservative'] is True
        assert terminal['barrier_ready_observed'] is False
        assert terminal['terminal_reason'] == 'MUTATE_THEN_THROW_CONTAINED'
        observed_throw = _read_json(state_root / 'mutate-then-throw-observed.json')
        assert set(observed_throw) == AUTHORIZATION_BINDING_KEYS | {'exception_type', 'schema', 'sentinel'}
        _assert_authorization_binding(state_root, observed_throw)
        assert observed_throw['schema'] == 'mrie.ir_s1_mutate_then_throw_observed.v1'
        assert observed_throw['sentinel'] == 'EXPECTED_FAKE_MUTATION_SENTINEL'
        assert observed_throw['exception_type'] == 'MrieIrS1ExpectedFakeMutationException'
    elif scenario.endswith('_drift'):
        assert terminal['drift_detected'] is True
        assert terminal['job_terminated'] is True
        assert terminal['terminal_reason'] == f'{scenario.upper()}_CONTAINED'
    elif scenario in TIMEOUT_SCENARIOS:
        assert terminal['command_timeout_detected'] is True
        expected_reason = {'command_timeout': 'COMMAND_TIMEOUT_CONTAINED', 'hung_ordinary_command': 'UNIVERSAL_COMMAND_TIMEOUT_CONTAINED', 'deadline_cadence_collision': 'DEADLINE_CADENCE_COLLISION_CONTAINED', 'completion_handoff_deadline_crossing': 'COMPLETION_HANDOFF_DEADLINE_CONTAINED', 'deadline_revalidation_crossing': 'DEADLINE_REVALIDATION_CROSSING_CONTAINED', 'delayed_permit_consumption': 'DELAYED_PERMIT_CONSUMPTION_CONTAINED', 'batch_flush_deadline_crossing': 'BATCH_FLUSH_DEADLINE_CROSSING_CONTAINED', 'next_deadline_transition_pause': 'NEXT_DEADLINE_TRANSITION_PAUSE_CONTAINED', 'posttermination_observation_failure': 'POSTTERMINATION_OBSERVATION_FAILURE_RECOVERED'}[scenario]
        assert terminal['terminal_reason'] == expected_reason
        assert terminal['job_terminated'] is True
        deadline = _read_json(state_root / 'command-deadline-0001.json')
        timeout_observed = _read_json(state_root / 'command-timeout-observed-0001.json')
        assert deadline['command_ordinal'] == 1
        assert deadline['deadline_monotonic_ticks'] == timeout_observed['deadline_monotonic_ticks']
        assert int(timeout_observed['observed_monotonic_ticks']) >= int(deadline['deadline_monotonic_ticks'])
        assert timeout_observed['timeout_expired'] is True
        if scenario == 'posttermination_observation_failure':
            reconciliation = timeout_observed['job_reconciliation_receipt']
            assert reconciliation['termination_sequence'] == 1
            assert reconciliation['observation_sequence_final'] >= 3
            assert reconciliation['observation_failure_count'] == 1
            assert reconciliation['active_processes_final'] == 0
    elif scenario == 'monitor_overrun':
        assert terminal['monitor_overrun_detected'] is True
        assert terminal['job_terminated'] is True
        assert terminal['terminal_reason'] == 'MONITOR_OVERRUN_CONTAINED'
        overrun = _read_json(state_root / 'monitor-overrun-observed-0001.json')
        assert overrun['active_processes_at_terminal_observation'] == 0
        assert overrun['fixture_child_terminated'] is True
        assert overrun['termination_exit_code'] == 409
        assert overrun['observed_terminal_signal'] == 'CHILD_EXITED'
        assert terminal['total_continuous_samples'] == 10
        assert not any((sample['cadence_sequence'] == 11 for batch in state_root.glob('continuous-revalidation-batch-*.json') for sample in _read_json(batch)['samples']))
    elif scenario == 'fast_schedule_capacity_boundary':
        assert terminal['total_continuous_samples'] == 40
        assert terminal['total_continuous_batches'] == 4
        assert terminal['evidence_inventory_count'] == CAPACITY_FIXTURE_INVENTORY_MEMBERS
        assert terminal['broker_registry_peak'] == CAPACITY_FIXTURE_BROKER_RETAINED_IDENTITY_PEAK
        assert terminal['job_terminated'] is True
        assert {_read_json(path)['exit_code'] for path in state_root.glob('command-output-*.json')} == {410}
        assert {_read_json(path)['exit_code'] for path in state_root.glob('command-complete-*.json')} == {410}
        assert not (state_root / 'continuous-revalidation-batch-0005.json').exists()
        assert {sample['evidence_basis'] for batch in state_root.glob('continuous-revalidation-batch-*.json') for sample in _read_json(batch)['samples']} == {'SYNTHETIC_CAPACITY_BOUNDARY'}
    elif scenario == 'deadline_permit_binding_mismatch':
        assert terminal['deadline_permit_binding_mismatch_rejected'] is True
        assert terminal['command_timeout_detected'] is False
        assert terminal['terminal_reason'] == 'DEADLINE_PERMIT_BINDING_MISMATCH_REJECTED'
    elif scenario == 'policy_shape_tamper':
        assert terminal['policy_shape_tamper_rejected'] is True
        assert terminal['terminal_reason'] == 'POLICY_SHAPE_TAMPER_REJECTED'
        tamper = _read_json(state_root / 'policy-tamper-observed.json')
        assert set(tamper) == AUTHORIZATION_BINDING_KEYS | {'all_cases_rejected', 'case_count', 'cases', 'schema'}
        _assert_authorization_binding(state_root, tamper)
        assert tamper['schema'] == 'mrie.ir_s1_fake_policy_tamper_proof.v1'
        assert tamper['all_cases_rejected'] is True
        assert tamper['case_count'] == len(tamper['cases']) == 21
        assert len(set(tamper['cases'])) == 21
        assert {'ADDRESS_FILTER_SCHEMA_TAMPER', 'APPLICATION_FILTER_SCHEMA_TAMPER', 'INTERFACE_TYPE_FILTER_SCHEMA_TAMPER', 'PORT_PROTOCOL_FILTER_SCHEMA_TAMPER', 'PROFILE_FILTER_SCHEMA_TAMPER', 'SECURITY_FILTER_SCHEMA_TAMPER', 'SERVICE_FILTER_SCHEMA_TAMPER'} <= set(tamper['cases'])
    elif scenario in {'stale_lease', 'replayed_lease', 'stale_state'}:
        assert terminal['stale_or_replayed_lease_rejected'] is True
        assert 'REJECTED' in terminal['terminal_reason']
    elif scenario in LEASE_REJECTION_REASONS:
        rejected_ordinal = LEASE_REJECTION_ORDINALS[scenario]
        rejection = _read_json(state_root / f'lease-rejected-{rejected_ordinal:04d}.json')
        assert rejection['reason'] == LEASE_REJECTION_REASONS[scenario]
        assert terminal['stale_or_replayed_lease_rejected'] is True
        assert terminal['job_terminated'] is True
        assert terminal['terminal_reason'] == LEASE_TERMINAL_REASONS[scenario]
        _assert_recorded_processes_exited(state_root)
    elif scenario == 'child_before_start':
        assert terminal['barrier_ready_observed'] is True
        assert terminal['child_created_before_ready'] is False
        assert terminal['terminal_reason'] == 'CHILD_BEFORE_START_PREVENTED'
    elif scenario == 'cleanup_while_active':
        cleanup_refusal = _read_json(state_root / 'cleanup-refused-active-job.json')
        assert set(cleanup_refusal) == CLEANUP_REFUSAL_KEYS
        _assert_authorization_binding(state_root, cleanup_refusal)
        assert cleanup_refusal['schema'] == 'mrie.ir_s1_cleanup_refusal.v1'
        assert type(cleanup_refusal['active_processes']) is int
        assert cleanup_refusal['active_processes'] > 0
        assert cleanup_refusal['cleanup_entered'] is False
        assert cleanup_refusal['reason'] == 'ACTIVE_PROCESS_PRESENT'
        assert terminal['cleanup_while_active_rejected'] is True
        assert terminal['job_terminated'] is True
        assert terminal['terminal_reason'] == 'ACTIVE_CLEANUP_REJECTED'
def test_inventory_seal_failure_is_nonterminal_and_leaves_no_postseal_evidence() -> None:
    rehearsal_id = 'ir-s1-test-inventory-seal-failure'
    completed = _run_coordinator(rehearsal_id, 'inventory_seal_failure')
    assert completed.returncode == 0, completed.stderr.decode(errors='replace')
    assert completed.stdout == b''
    assert completed.stderr == b''
    assert not _state_root(rehearsal_id, 'inventory_seal_failure').exists()
def test_capacity_cap_plus_one_is_rejected_before_state_or_authority() -> None:
    rehearsal_id = 'ir-s1-test-capacity-cap-plus-one'
    completed = _run_coordinator(rehearsal_id, 'capacity_cap_plus_one')
    assert completed.returncode != 0
    assert completed.stdout == b''
    assert b'IR-S1 coordinator failed closed.' in completed.stderr
    assert b'VariableIsUndefined' not in completed.stderr
    assert b'PositionalParameterNotFound' not in completed.stderr
    assert b'PASS_SYNTHETIC' not in completed.stderr
    assert not _state_root(rehearsal_id, 'capacity_cap_plus_one').exists()""",
        r"""@pytest.mark.parametrize('scenario', BOUNDED_FAILURE_SCENARIOS, ids=BOUNDED_FAILURE_SCENARIOS)
def test_invariant_specific_broker_failures_are_bounded(scenario: str) -> None:
    rehearsal_id = 'ir-s1-test-mutable-backend-replacement-000000000' if scenario == 'mutable_backend_replacement' else f"ir-s1-test-{scenario.replace('_', '-')}"
    completed = _run_coordinator(rehearsal_id, scenario)
    assert completed.returncode != 0
    assert b'PASS_SYNTHETIC' not in completed.stdout
    state_root = _state_root(rehearsal_id, scenario)
    _assert_bounded_failure(state_root, scenario, BOUNDED_FAILURE_DETAILS[scenario])
    cleanup_writer = 'COORDINATOR' if scenario == 'unexpected_evidence_artifact' else 'COORDINATOR_AFTER_FAILURE'
    _assert_local_cleanup_evidence(state_root, cleanup_writer)
    if scenario in {'authorization_file_mismatch', 'identity_manifest_mismatch'}:
        authorization = _read_json(state_root / 'authorization.json')
        request = _read_json(state_root / 'request.json')
        if scenario == 'authorization_file_mismatch':
            assert authorization != request['authorization']
            assert hashlib.sha256((state_root / 'authorization.json').read_bytes()).hexdigest().upper() != request['authorization_envelope_sha256']
        else:
            identities = _read_json(state_root / 'candidate-identities.json')
            payload = request['authorization']['authorization_payload']
            assert identities['governing_identity_manifest_sha256'] == '0' * 64
            assert identities['governing_identity_manifest_sha256'] != payload['governing_identity_manifest_sha256']
        assert not (state_root / 'mutation-intent.json').exists()
        assert not (state_root / 'fake-policy-backend.json').exists()
        assert not (state_root / 'barrier-ready.json').exists()
        assert not list(state_root.glob('child-ready-*.json'))
        assert not list(state_root.glob('start-lease-*.json'))
    elif scenario == 'consumed_record_mismatch':
        _assert_mutation_ledger(state_root, scenario)
        lease_path = state_root / 'start-lease-0001.json'
        consumed_path = state_root / 'lease-consumed-0001.json'
        lease = _read_json(lease_path)
        consumed = _read_json(consumed_path)
        assert set(lease) == LEASE_KEYS
        assert set(consumed) == CONSUMED_LEASE_KEYS
        _assert_authorization_binding(state_root, lease)
        _assert_authorization_binding(state_root, consumed)
        assert consumed['lease_sha256'] != hashlib.sha256(lease_path.read_bytes()).hexdigest().upper()
        assert consumed['lease_nonce'] == lease['lease_nonce']
        assert consumed['command_ordinal'] == lease['command_ordinal']
        assert consumed['revalidation_sequence'] == lease['revalidation_sequence']
        assert consumed['sequence'] == lease['sequence']
        assert (state_root / 'child-running-0001.json').is_file()
        assert not (state_root / 'command-complete-0001.json').exists()
        assert not (state_root / 'fake-policy-backend.json').exists()
    elif scenario == 'mutable_backend_replacement':
        assert len(rehearsal_id) == 48
        assert len(str(state_root)) == CAPACITY_MAXIMUM_STATE_ROOT_CHARACTERS
        batch_path = state_root / 'continuous-revalidation-batch-0004.json'
        mutable_path = state_root / 'mutable-backend-swap' / 'retained-original.json'
        replacement_path = state_root / 'fake-policy-backend.json.replacement'
        assert len(str(batch_path)) == 224
        assert len(str(mutable_path)) == CAPACITY_MAXIMUM_DERIVED_PATH_CHARACTERS
        assert len(str(replacement_path)) < CAPACITY_MAXIMUM_DERIVED_PATH_CHARACTERS
        assert CAPACITY_HARD_PATH_CHARACTERS - len(str(mutable_path)) == 12
        _assert_mutation_ledger(state_root, scenario)
        barrier = _read_json(state_root / 'barrier-ready.json')
        backend_path = state_root / 'fake-policy-backend.json'
        assert set(barrier) == BARRIER_KEYS
        _assert_authorization_binding(state_root, barrier)
        assert backend_path.is_file()
        assert hashlib.sha256(backend_path.read_bytes()).hexdigest().upper() == barrier['fake_backend_sha256']
        assert not list(state_root.glob('start-lease-*.json'))
        assert not list(state_root.glob('child-running-*.json'))
    elif scenario == 'unexpected_evidence_artifact':
        artifact_name = 'uncontracted-safe-name.json'
        artifact_path = state_root / artifact_name
        assert artifact_path.is_file()
        assert re.fullmatch('[a-z0-9][a-z0-9-]*\\.json', artifact_name)
        assert len(artifact_path.read_bytes()) <= 65536
        artifact = _read_json(artifact_path)
        assert set(artifact) == AUTHORIZATION_BINDING_KEYS | {'schema'}
        _assert_authorization_binding(state_root, artifact)
        assert artifact['schema'] == 'mrie.ir_s1_uncontracted_fixture.v1'
        assert artifact_path.read_bytes() == _canonical_bytes(artifact)
        assert not _matching_record_contracts(artifact_name, _record_contract_manifest())
        _assert_record_contract_and_authorization(state_root, unadmitted_names=frozenset({artifact_name}))
        _assert_cleanup_evidence(state_root, scenario=scenario, fake_disposition='EXACT_INSTANCES_REMOVED', fake_remaining=0, cleanup_writer='COORDINATOR')
        assert not any((path.is_dir() for path in state_root.iterdir()))
    elif scenario == 'command_descriptor_mutation':
        _assert_mutation_ledger(state_root, scenario)
        _assert_record_contract_and_authorization(state_root)
        child_ready_path = state_root / 'child-ready-0001.json'
        child_ready = _read_json(child_ready_path)
        descriptor = child_ready['command_descriptor']
        assert set(child_ready) == CHILD_READY_KEYS
        assert set(descriptor) == COMMAND_DESCRIPTOR_KEYS
        assert descriptor['command_ordinal'] == 1
        assert descriptor['scenario'] == scenario
        assert descriptor['arguments'][-1] == '[System.Threading.Thread]::Sleep(1501)'
        assert child_ready['command_descriptor_sha256'] != hashlib.sha256(_canonical_bytes(descriptor)).hexdigest().upper()
        assert not list(state_root.glob('command-deadline-*.json'))
        assert not list(state_root.glob('start-lease-*.json'))
        assert not list(state_root.glob('lease-consumed-*.json'))
        assert not list(state_root.glob('child-running-*.json'))
        assert not list(state_root.glob('command-output-*.json'))
        assert not list(state_root.glob('command-complete-*.json'))
    elif scenario == 'child_identity_replay':
        _assert_mutation_ledger(state_root, scenario)
        _assert_record_contract_and_authorization(state_root)
        _assert_lease_chain(state_root, scenario)
        first_child = _read_json(state_root / 'child-ready-0001.json')
        replayed_child = _read_json(state_root / 'child-ready-0002.json')
        assert set(first_child) == set(replayed_child) == CHILD_READY_KEYS
        assert first_child['command_ordinal'] == 1
        assert replayed_child['command_ordinal'] == 2
        assert (replayed_child['process_id'], replayed_child['process_creation_filetime_utc'], replayed_child['process_image_path']) == (first_child['process_id'], first_child['process_creation_filetime_utc'], first_child['process_image_path'])
        assert not (state_root / 'command-deadline-0002.json').exists()
        assert not (state_root / 'start-lease-0002.json').exists()
        assert not (state_root / 'lease-consumed-0002.json').exists()
        assert not (state_root / 'child-running-0002.json').exists()
    elif scenario == 'job_reconciliation_nonconvergence':
        _assert_mutation_ledger(state_root, scenario)
        _assert_record_contract_and_authorization(state_root)
        _assert_lease_chain(state_root, scenario)
        assert (state_root / 'command-output-0001.json').is_file()
        assert (state_root / 'command-complete-0001.json').is_file()
        assert not (state_root / 'broker-cleanup-ready.json').exists()
        assert not (state_root / 'fake-policy-cleanup.json').exists()
    else:
        raise AssertionError(f'Unhandled bounded failure scenario: {scenario}')
    _assert_recorded_processes_exited(state_root)
def test_terminal_is_semantically_deterministic_for_equivalent_rehearsals() -> None:
    first = _run_coordinator('ir-s1-test-repeat-a', 'success')
    second = _run_coordinator('ir-s1-test-repeat-b', 'success')
    assert first.returncode == 0, first.stderr.decode(errors='replace')
    assert second.returncode == 0, second.stderr.decode(errors='replace')
    first_state = _state_root('ir-s1-test-repeat-a', 'success')
    second_state = _state_root('ir-s1-test-repeat-b', 'success')
    _assert_record_contract_and_authorization(first_state)
    _assert_record_contract_and_authorization(second_state)
    _assert_lease_chain(first_state, 'success')
    _assert_lease_chain(second_state, 'success')
    _assert_output_manifest(first_state, first.stdout)
    _assert_output_manifest(second_state, second.stdout)
    first_terminal = _read_json(first_state / 'terminal.json')
    second_terminal = _read_json(second_state / 'terminal.json')
    _assert_common_terminal(first_state, first_terminal, 'success')
    _assert_common_terminal(second_state, second_terminal, 'success')
    identity_bound_fields = {'authorization_id', 'authorization_payload_sha256', 'authorization_envelope_sha256', 'bootstrap_retained_identity_digest_sha256', 'evidence_inventory_sha256', 'job_reconciliation_receipt_sha256', 'terminal_slot_token', 'terminal_permit_final_checked_monotonic_ticks', 'terminal_permit_transition_binding_sha256'}
    timing_derived_fields = {'broker_registry_current_count', 'broker_registry_new_acquisitions', 'broker_registry_peak', 'broker_registry_releases', 'broker_registry_reuses', 'evidence_inventory_count', 'evidence_schema_inventory_sha256', 'final_continuous_batch_sha256', 'terminal_permit_gate_sequence', 'total_continuous_batches', 'total_continuous_samples', 'uncommitted_tail_count', 'uncommitted_tail_disposition'}
    assert len(identity_bound_fields) == 9
    assert len(timing_derived_fields) == 13
    assert identity_bound_fields.isdisjoint(timing_derived_fields)
    invariant_fields = TERMINAL_KEYS - identity_bound_fields - timing_derived_fields
    assert len(invariant_fields) == 65
    assert first_terminal['authorization_id'] == 'ir-s1-test-repeat-a'
    assert second_terminal['authorization_id'] == 'ir-s1-test-repeat-b'
    for terminal in (first_terminal, second_terminal):
        for field in identity_bound_fields - {'authorization_id', 'terminal_slot_token', 'terminal_permit_final_checked_monotonic_ticks'}:
            assert re.fullmatch('[0-9A-F]{64}', terminal[field])
        assert re.fullmatch('[0-9a-f]{32}', terminal['terminal_slot_token'])
        assert int(terminal['terminal_permit_final_checked_monotonic_ticks']) > 0
    assert all((first_terminal[field] != second_terminal[field] for field in identity_bound_fields))
    assert {field: first_terminal[field] for field in sorted(invariant_fields)} == {field: second_terminal[field] for field in sorted(invariant_fields)}
def test_create_once_state_and_broker_request_replay_fail_closed() -> None:
    rehearsal_id = 'ir-s1-test-replay'
    completed = _run_coordinator(rehearsal_id, 'success')
    assert completed.returncode == 0, completed.stderr.decode(errors='replace')
    state_root = _state_root(rehearsal_id, 'success')
    repeated_coordinator = _run_coordinator(rehearsal_id, 'success')
    assert repeated_coordinator.returncode != 0
    assert b'PASS_SYNTHETIC' not in repeated_coordinator.stdout
    repeated_broker = _run_broker(state_root / 'request.json')
    assert repeated_broker.returncode != 0
    assert b'PASS_SYNTHETIC' not in repeated_broker.stdout
def test_broker_rejects_non_derived_and_reparse_request_paths() -> None:
    outside = _run_broker(ROOT / 'pyproject.toml')
    assert outside.returncode != 0
    assert b'The broker request is outside the IR-S1 boundary tree.' in outside.stderr
    assert b'VariableIsUndefined' not in outside.stderr
    assert b'PositionalParameterNotFound' not in outside.stderr
    assert b'PASS_SYNTHETIC' not in outside.stdout
    rehearsal_id = 'ir-s1-test-reparse'
    completed = _run_coordinator(rehearsal_id, 'success')
    assert completed.returncode == 0, completed.stderr.decode(errors='replace')
    state_root = _state_root(rehearsal_id, 'success')
    linked_state = state_root / 'request-link'
    linked = subprocess.run([str(COMMAND), '/d', '/c', 'mklink', '/J', str(linked_state), str(state_root)], cwd=ROOT, env=_minimal_environment(), stdin=subprocess.DEVNULL, capture_output=True, check=False, timeout=10)
    assert linked.returncode == 0, linked.stderr.decode(errors='replace')
    try:
        rejected = _run_broker(linked_state / 'request.json')
        assert rejected.returncode != 0
        assert b'PASS_SYNTHETIC' not in rejected.stdout
    finally:
        os.rmdir(linked_state)
def test_entry_surface_is_rehearsal_only_and_contains_no_forbidden_operation() -> None:
    coordinator = COORDINATOR.read_text(encoding='utf-8')
    broker = BROKER.read_text(encoding='utf-8')
    combined = coordinator + '\n' + broker
    assert '[ValidateSet("REHEARSE_TOOL")]' in coordinator
    assert '[ValidateSet("REHEARSE_TOOL")]' in broker
    for source in (coordinator, broker):
        assert '[Parameter(ValueFromRemainingArguments = $true)]' in source
        assert '[object[]]$UnexpectedArguments = @()' in source
        assert 'if ($UnexpectedArguments.Count -ne 0)' in source
        assert '$args' not in source
    assert 'scripts/ir_r1_no_egress_broker.ps1' in coordinator
    assert 'reports\\ir-s1-boundary' in combined
    forbidden = ('Get-NetFirewallRule', 'New-NetFirewallRule', 'Set-NetFirewallRule', 'Remove-NetFirewallRule', 'Get-NetFirewallProfile', 'Set-NetFirewallProfile', 'Get-NetFirewallPortFilter', 'Get-NetFirewallAddressFilter', 'Get-Service', 'Set-Service', 'Start-Service', 'Stop-Service', 'Restart-Service', 'Invoke-WebRequest', 'Invoke-RestMethod', 'Test-NetConnection', 'Resolve-DnsName', 'System.Net.', 'Invoke-Expression', 'ScriptBlock]::Create', '-Verb RunAs', 'query1.finance.yahoo.com', 'query2.finance.yahoo.com', 'data/raw/yahoo', 'data/private', 'M:\\')
    for value in forbidden:
        assert value not in combined""",
        r"""def test_command_deadline_policy_has_no_optional_or_scenario_only_path() -> None:
    _assert_canonical_capacity_sentinels_match_every_exact_byte_bound()
    coordinator = COORDINATOR.read_text(encoding="utf-8")
    broker = BROKER.read_text(encoding="utf-8")

    assert re.search(r"\$timeoutDeadline\b", broker) is None
    assert 'if ($scenario -eq "command_timeout") {' not in broker
    assert "$commandMaximumDurationMilliseconds = 10000" in coordinator
    assert "$commandMaximumDurationMilliseconds = 10000" in broker
    assert "$shortFixtureDeadlineMilliseconds = 2500" in coordinator
    assert "$shortFixtureDeadlineMilliseconds = 2500" in broker
    assert "$batchFlushFixtureDeadlineMilliseconds = 6000" in coordinator
    assert "$batchFlushFixtureDeadlineMilliseconds = 6000" in broker
    assert "$monitorOverrunForcedObservationMilliseconds = 5500" in broker
    assert "$monitorOverrunReconciliationTimeoutMilliseconds = 1000" in broker
    assert "$monitorOverrunPublicationReserveMilliseconds = 1000" in broker
    assert "$monitorOverrunRequiredBudgetMilliseconds = 7500" in broker
    assert "$continuousCadenceMilliseconds = 500" in coordinator
    assert broker.count("$continuousCadenceMilliseconds = 500") == 2
    assert (
        "(($fullBatchFixtureSamplesPerBatch + 1) * $continuousCadenceMilliseconds)" in broker
    )
    assert broker.count("return (Write-MonitorOverrunEvidence `") == 5
    assert broker.count(
        "-BoundMilliseconds $monitorOverrunReconciliationTimeoutMilliseconds"
    ) == 1
    assert broker.count("-BoundMilliseconds $jobReconciliationTimeoutMilliseconds") == 3
    assert "ExistingReconciliationReceipt" not in broker
    for failure_detail in (
        "MONITOR_OVERRUN_RECONCILIATION_BUDGET_EXHAUSTED",
        "MONITOR_OVERRUN_PUBLICATION_BUDGET_EXHAUSTED",
    ):
        assert broker.count(f'$script:failureDetail = "{failure_detail}"') == 1
    assert "MONITOR_OVERRUN_PUBLICATION_DEADLINE_EXHAUSTED" not in broker
    assert (
        '$sample.Outcome -cin @("TIMEOUT", "MONITOR_OVERRUN")' in broker
    )
    monitor_helper_start = broker.index("function Write-MonitorOverrunEvidence {")
    timeout_result_start = broker.index("function New-CommandTimeoutResult {")
    monitor_helper = broker[monitor_helper_start:timeout_result_start]
    assert monitor_helper.index("$beforeOverrunReconciliationTicks = ") < monitor_helper.index(
        "$overrunReconciliation = Invoke-TerminateFirstBoundedJobReconciliation"
    )
    assert monitor_helper.index("$afterOverrunReconciliationTicks = ") < monitor_helper.index(
        "Write-CreateOnceJsonBeforeDeadline"
    )
    assert "-PublicationDeadlineTicks $CommandDeadlineTicks" in monitor_helper
    assert 'if ($overrunPublication.Disposition -ceq "DEADLINE_REJECTED") {' in monitor_helper
    assert (
        'if ($overrunPublication.Disposition -cne "PUBLISHED_STRICT_RETAINED") {'
        in monitor_helper
    )
    assert '$overrunContext.State = "MONITOR_OVERRUN_COMMITTED"' in monitor_helper
    assert monitor_helper.index('$script:monitorOverrunDetected = $true') < monitor_helper.index(
        '$overrunContext.State = "MONITOR_OVERRUN_COMMITTED"'
    )
    assert 'MONITOR_OVERRUN_PUBLICATION_ADMISSION_DEADLINE' in monitor_helper
    assert monitor_helper.count("return New-CommandTimeoutResult `") == 4
    assert "$afterOverrunPublicationTicks" not in broker
    assert "MONITOR_OVERRUN_AFTER_PUBLICATION_DEADLINE" not in broker
    assert (
        '$monitorResult.Outcome -cnotin @("TIMEOUT", "MONITOR_OVERRUN") -and'
        in broker
    )
    assert '"WINDOWS_POWERSHELL_SHORT_1500MS_V1"' in coordinator
    assert '"WINDOWS_POWERSHELL_SHORT_1500MS_V1"' in broker
    assert '"WINDOWS_POWERSHELL_OVERRUN_8000MS_V1"' in coordinator
    assert '"WINDOWS_POWERSHELL_OVERRUN_8000MS_V1"' in broker
    assert '"[System.Threading.Thread]::Sleep(1500)"' in coordinator
    assert '"[System.Threading.Thread]::Sleep(1500)"' in broker
    assert '"[System.Threading.Thread]::Sleep(8000)"' in coordinator
    assert '"[System.Threading.Thread]::Sleep(8000)"' in broker
    for source in (coordinator, broker):
        assert '"command_timeout"' in source
        assert '"deadline_cadence_collision"' in source
        assert '"completion_handoff_deadline_crossing"' in source
    assert '"hung_ordinary_command"' in coordinator
    assert '"hung_ordinary_command"' in broker

    loop_anchor = "for ($ordinal = 1; $ordinal -le $commandCount; $ordinal++) {"
    loop_start = broker.index(
        loop_anchor, broker.index("if ($barrierReady -and -not $coordinatorLoss)")
    )
    readiness_wait = broker.index(
        "$readinessObserved = Wait-ForPathOrLoss",
        loop_start,
    )
    binding_acquisition = broker.index(
        "$commandBinding = Get-RetainedCommandBinding",
        loop_start,
    )
    deadline_issue = broker.index(
        "$issuedDeadline = Publish-CommandDeadlineForBinding -CommandOrdinal $ordinal",
        loop_start,
    )
    assert loop_start < readiness_wait < binding_acquisition < deadline_issue
    assert "[long]$TimeoutDeadline = 0" not in broker
    assert "function Wait-ForCommandPathOrLoss" in broker
    assert "[Parameter(Mandatory = $true)][long]$CommandDeadlineTicks" in broker
    for precedence_stage in (
        "START_LEASE_RESPONSE_WAIT",
        "COMMAND_COMPLETION_WAIT",
    ):
        assert f'-PrecedenceStage "{precedence_stage}"' in broker
    assert "-TimeoutMilliseconds $firstCommandReadinessTimeoutMilliseconds" in broker
    assert "-TimeoutMilliseconds $leaseResponseTimeout" not in broker
    assert "Wait-ForPathOrLoss -Paths @($completePath, $stopPath)" not in broker
    for precedence_stage in (
        "BEFORE_PRESTART_PUBLICATION",
        "BEFORE_START_LEASE_PUBLICATION",
        "AFTER_MONITOR_RETURN",
    ):
        assert f'-PrecedenceStage "{precedence_stage}"' in broker
    assert "$beforeLeaseConsumptionTicks" in coordinator
    assert "$immediatePreResumeTicks -ge $deadlineTicks" in coordinator
    coordinator = COORDINATOR.read_text(encoding="utf-8")
    broker = BROKER.read_text(encoding="utf-8")
    combined = coordinator + "\n" + broker

    for source in (coordinator, broker):
        assert "$compactRecordContractBytes.Length -ne 5086" in source
        assert "0F5078AFE82AC62BE9722E7B8D944AC78C62FF976F40AC3E8435E3BEBFA32F2A" in source
        assert "A5E09793ACEC6BB0C9D3E2F0F34A0813E90D28633FF5FF61591B714C08ADE800" in source
        assert "585B1EA947E2E499D97AF3EE3D0C0BF445BDC04E34E93389E96A1CCA50E3927E" not in source
        assert "815F0F06D002544F4888D24A9DA1679B961A126F6B363A1EE8512338C9A2E0F9" not in source
    assert "$recordContractBytes.Length -ne 10857" in coordinator
    assert "$expectedRecordContractBytes.Length -ne 10857" in broker

    for literal in (
        "$capacityMaximumCommands = 2",
        "$capacityMaximumSamplesPerCommand = 20",
        "$capacityMaximumSamplesTotal = 40",
        "$capacitySamplesPerBatch = 20",
        "$capacityFixtureSamplesPerBatch = 19",
        "$fullBatchFixtureSamplesPerBatch = 10",
        "$capacityMaximumBatchesPerCommand = 2",
        "$capacityMaximumBatchesTotal = 4",
        "$capacityFixedPreInventoryRecords = 49",
        "$capacityMaximumInventoryMembers = 53",
        "$capacityMaximumFinalJsonRecords = 56",
        "$capacityHardRootEntryCap = 60",
        "$capacityHardEvidenceByteCeiling = 8388608",
        "$capacityCalculatedEvidenceBytes = 3705017",
        "$capacityMaximumStateRootCharacters = 184",
        "$capacityMaximumDerivedPathCharacters = 228",
        "$capacityHardPathCharacters = 240",
        "$capacityRetainedIdentityCapPerProcess = 128",
        "$capacityAuxiliaryHandleCapPerProcess = 16",
        "$capacityAggregateSupervisoryHandleCap = 288",
        'half_open_cadence_formula = "1+floor((D-1)/C)"',
        'schema = "mrie.ir_s1_capacity_contract.v3"',
    ):
        assert combined.count(literal) >= 2
    assert "function Resolve-ActiveCommandDeadline" in broker
    assert "function Use-DeadlineTransitionPermit" in broker
    assert "function Write-ContinuousRevalidationBatch" in broker
    assert 'schema = "mrie.ir_s1_continuous_revalidation_batch.v2"' in broker
    assert '"AFTER_COMPLETION_JOB_AND_POLICY_HANDOFF"' in broker
    assert '"IMMEDIATELY_BEFORE_NEXT_COMMAND_DEADLINE"' in broker
    assert '"IMMEDIATELY_BEFORE_TERMINAL_ACCEPTANCE"' in broker
    assert "FLUSH_CROSSED_DEADLINE_NOT_ADMITTED" in broker
    assert "PREDEADLINE_UNCOMMITTED_DIAGNOSTIC" in broker
    assert "if ($items.Count -ge $capacityMaximumInventoryMembers)" in broker
    assert 'if ($scenario -eq "completion_handoff_deadline_crossing")' in broker
    assert (
        broker.count("public static void Terminate(MrieIrS1BrokerJobHandle job, uint exitCode)")
        == 1
    )
    assert "public static void Stop(" not in broker
    assert "private const uint StopAccess" not in broker
    assert "private const uint QueryAccess = 0x0004;" in broker
    assert "private const uint TerminateAccess = 0x0008;" in broker
    assert "TerminateJobObject(job, exitCode)" in broker
    assert "[MrieIrS1BrokerJob]::Terminate($jobHandle,$ExitCode)" in broker
    for exit_code in (197, 408, 409, 410):
        assert f"-ExitCode {exit_code}" in broker

    permit_start = broker.index("$permit = [pscustomobject]@{")
    permit_end = broker.index("$script:activeDeadlineTransitionPermit = $permit", permit_start)
    permit_fields = set(
        re.findall(r"(?m)^\s{8}([A-Z][A-Za-z0-9]+)\s*=", broker[permit_start:permit_end])
    )
    assert permit_fields == {
        "CheckedMonotonicTicks",
        "ChildProcessCreationFileTimeUtc",
        "ChildProcessId",
        "ChildProcessImagePath",
        "ChildReadySha256",
        "CommandBindingSha256",
        "CommandDescriptorSha256",
        "CommandOrdinal",
        "CompetingTerminalSignal",
        "Consumed",
        "DeadlinePolicySha256",
        "DeadlineSha256",
        "DeadlineTicks",
        "GateSequence",
        "LeaseBindingState",
        "LeaseSha256",
        "NextCommandBindingSha256",
        "PermitSchema",
        "SampleCount",
        "Stage",
        "Transition",
        "TransitionBindingSha256",
    }
    for stage, transition in {
        "AFTER_CONTINUOUS_BATCH_WRITE": "ADMIT_CONTINUOUS_BATCH",
        "IMMEDIATELY_BEFORE_NEXT_COMMAND_DEADLINE": "ISSUE_NEXT_COMMAND_DEADLINE",
        "AFTER_COMPLETION_JOB_AND_POLICY_HANDOFF": "ACCEPT_COMMAND_COMPLETION",
        "IMMEDIATELY_BEFORE_TERMINAL_ACCEPTANCE": "ACCEPT_SCENARIO_TERMINAL",
    }.items():
        assert f'{stage} = "{transition}"' in broker
    assert "[object]::ReferenceEquals($Permit, $script:activeDeadlineTransitionPermit)" in broker
    permit_consumer_start = broker.index("function Use-DeadlineTransitionPermit")
    permit_reread = broker.index(
        "$context.DeadlineIdentity.ReadAllBytes($maxRecordBytes)",
        permit_consumer_start,
    )
    permit_binding_check = broker.index("$valid = (", permit_consumer_start)
    assert permit_consumer_start < permit_reread < permit_binding_check
    assert "$consumptionDeadlineSha256 -ceq [string]$Permit.DeadlineSha256" in broker
    assert '($Stage + "_AFTER_RETAINED_DEADLINE_REVALIDATION")' in broker
    assert '(([string]$Permit.Stage) + "_FINAL_ADJACENT_CONSUMPTION")' in broker

    def final_adjacent_batch_nonadmission_holds(source: str) -> bool:
        try:
            consumer_start = source.index("function Use-DeadlineTransitionPermit")
            consumer_end = source.index(
                "\nfunction Write-ContinuousRevalidationBatch {", consumer_start
            )
            consumer = source[consumer_start:consumer_end]
            final_ticks = consumer.index("$finalAdjacentMonotonicTicks = ")
            deadline_guard = consumer.index(
                "if ($finalAdjacentMonotonicTicks -ge [long]$context.DeadlineTicks)",
                final_ticks,
            )
            permit_consumed = consumer.index("$Permit.Consumed = $true", deadline_guard)
            active_permit_clear = consumer.index(
                "$script:activeDeadlineTransitionPermit = $null", permit_consumed
            )
            pending_predicate = consumer.index(
                '''        if (
            $Transition -ceq "ADMIT_CONTINUOUS_BATCH" -and
            $null -eq $script:pendingBatchAdmission
        ) {''',
                active_permit_clear,
            )
            pending_throw = consumer.index(
                'throw "A deadline-crossed batch permit lacks its pending admission."',
                pending_predicate,
            )
            transition_guard = consumer.index(
                'if ($Transition -ceq "ADMIT_CONTINUOUS_BATCH") {', pending_throw
            )
            buffer_clear = consumer.index("BatchBuffer = @()", transition_guard)
            durable_sequence = consumer.index(
                "DurableBatchSequence = [int]$script:observationState.DurableBatchSequence",
                buffer_clear,
            )
            durable_hash = consumer.index(
                "DurableBatchHash = [string]$script:observationState.DurableBatchHash",
                durable_sequence,
            )
            disposition = consumer.index(
                'UncommittedTailDisposition = "FLUSH_CROSSED_DEADLINE_NOT_ADMITTED"',
                durable_hash,
            )
            pending_clear = consumer.index(
                "$script:pendingBatchAdmission = $null", disposition
            )
            timeout_return = consumer.index(
                "return New-CommandTimeoutResult `", pending_clear
            )
        except ValueError:
            return False
        return (
            final_ticks
            < deadline_guard
            < permit_consumed
            < active_permit_clear
            < pending_predicate
            < pending_throw
            < transition_guard
            < buffer_clear
            < durable_sequence
            < durable_hash
            < disposition
            < pending_clear
            < timeout_return
            and consumer.count(
                'throw "A deadline-crossed batch permit lacks its pending admission."'
            )
            == 1
            and consumer.count(
                '''        if (
            $Transition -ceq "ADMIT_CONTINUOUS_BATCH" -and
            $null -eq $script:pendingBatchAdmission
        ) {'''
            )
            == 1
        )

    assert final_adjacent_batch_nonadmission_holds(broker)
    final_adjacent_cleanup = '''        if ($Transition -ceq "ADMIT_CONTINUOUS_BATCH") {
            $script:observationState = [pscustomobject]@{
                CadenceSequence = [int]$script:observationState.CadenceSequence
                LastObservedTicks = [long]$script:observationState.LastObservedTicks
                LastAdmissionTicks = [long]$script:observationState.LastAdmissionTicks
                BatchBuffer = @()
                DurableBatchSequence = [int]$script:observationState.DurableBatchSequence
                DurableBatchHash = [string]$script:observationState.DurableBatchHash
                UncommittedTailDisposition = "FLUSH_CROSSED_DEADLINE_NOT_ADMITTED"
            }
            $script:pendingBatchAdmission = $null
        }
'''
    assert broker.count(final_adjacent_cleanup) == 1
    assert not final_adjacent_batch_nonadmission_holds(
        replace_unique_static_mutation(broker, final_adjacent_cleanup, "")
    )
    deadline_guard_and_permit_consumption = '''    if ($finalAdjacentMonotonicTicks -ge [long]$context.DeadlineTicks) {
        $Permit.Consumed = $true
        $script:activeDeadlineTransitionPermit = $null
'''
    for final_adjacent_mutation in (
        replace_unique_static_mutation(
            broker,
            "$null -eq $script:pendingBatchAdmission",
            "$null -ne $script:pendingBatchAdmission",
        ),
        replace_unique_static_mutation(
            broker,
            deadline_guard_and_permit_consumption,
            '''    if ($finalAdjacentMonotonicTicks -ge [long]$context.DeadlineTicks) {
''',
        ),
        replace_unique_static_mutation(
            broker,
            final_adjacent_cleanup,
            final_adjacent_cleanup.replace(
                "BatchBuffer = @()", "BatchBuffer = @($script:observationState.BatchBuffer)"
            ),
        ),
        replace_unique_static_mutation(
            broker,
            final_adjacent_cleanup,
            final_adjacent_cleanup.replace(
                'UncommittedTailDisposition = "FLUSH_CROSSED_DEADLINE_NOT_ADMITTED"',
                'UncommittedTailDisposition = "NONE"',
            ),
        ),
        replace_unique_static_mutation(
            broker,
            final_adjacent_cleanup,
            final_adjacent_cleanup.replace("$script:pendingBatchAdmission = $null", ""),
        ),
    ):
        assert not final_adjacent_batch_nonadmission_holds(final_adjacent_mutation)
    outer_timeout_tail_guard = '''            if ($monitorResult.Outcome -ceq "TIMEOUT") {
                if ($null -ne $script:pendingBatchAdmission) {
                    throw "A timeout retained a pending batch admission."
                }
                if ($script:observationState.BatchBuffer.Count -gt 0) {
                    $script:observationState.UncommittedTailDisposition = "PREDEADLINE_UNCOMMITTED_DIAGNOSTIC"
                }
            }
'''
    assert broker.count(outer_timeout_tail_guard) == 1
    assert "function Invoke-TerminateFirstBoundedJobReconciliation" in broker
    reconciliation_start = broker.index("function Invoke-TerminateFirstBoundedJobReconciliation")
    reconciliation_started = broker.index(
        "$startedTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()", reconciliation_start
    )
    reconciliation_bound = broker.index(
        "$boundTicks = ConvertTo-CheckedMonotonicTicks -Milliseconds $BoundMilliseconds",
        reconciliation_started,
    )
    reconciliation_deadline = broker.index(
        "$absoluteDeadlineTicks = Add-CheckedMonotonicTicks", reconciliation_bound
    )
    reconciliation_terminate = broker.index(
        "[MrieIrS1BrokerJob]::Terminate($jobHandle,$ExitCode)", reconciliation_deadline
    )
    reconciliation_after_terminate = broker.index(
        "$afterTerminationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()",
        reconciliation_terminate,
    )
    reconciliation_immediate_bound = broker.index(
        "if ($afterTerminationTicks -ge $absoluteDeadlineTicks)",
        reconciliation_after_terminate,
    )
    reconciliation_loop_sample = broker.index(
        "$nowTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()",
        reconciliation_immediate_bound,
    )
    reconciliation_loop_bound = broker.index(
        "if ($nowTicks -ge $absoluteDeadlineTicks)", reconciliation_loop_sample
    )
    reconciliation_observation = broker.index(
        "[MrieIrS1BrokerJob]::Active($jobHandle)", reconciliation_loop_bound
    )
    assert (
        reconciliation_start
        < reconciliation_started
        < reconciliation_bound
        < reconciliation_deadline
        < reconciliation_terminate
        < reconciliation_after_terminate
        < reconciliation_immediate_bound
        < reconciliation_loop_sample
        < reconciliation_loop_bound
        < reconciliation_observation
    )
    assert "$jobReconciliationTimeoutMilliseconds = 5000" in broker

    observation_start = broker.index("$script:observationState = [pscustomobject]@{")
    observation_end = broker.index("}", observation_start)
    observation_fields = set(
        re.findall(
            r"(?m)^\s{4}([A-Z][A-Za-z0-9]+)\s*=",
            broker[observation_start:observation_end],
        )
    )
    assert observation_fields == {
        "BatchBuffer",
        "CadenceSequence",
        "DurableBatchHash",
        "DurableBatchSequence",
        "LastAdmissionTicks",
        "LastObservedTicks",
        "UncommittedTailDisposition",
    }
    assert "SYNTHETIC_CAPACITY_BOUNDARY" in broker
    assert "ACTUAL_MONOTONIC_REVALIDATION" in broker
    assert "$capacityFixtureSamplesPerCommand = 20" in combined
    assert "$capacityFixtureTotalSamples = 40" in combined
    assert "$capacityFixtureTotalBatches = 4" in combined
    assert "$capacityFixtureInventoryMembers = 38" in combined
    assert "$capacityFixtureFinalJsonRecords = 41" in combined
    assert "$capacityFixtureFinalPhaseByteBound = 2556750" in combined
    assert "$calculatedFixtureInventoryBytes -ne 25382" in combined
    assert "$capacityFixtureCoordinatorRetainedIdentityPeak = 56" in combined
    assert "$capacityFixtureAggregateHandlePeakWithAuxiliary = 154" in combined
    assert "[System.StringComparer]::OrdinalIgnoreCase" in broker
    assert "CreateWriteFlush" in combined
    for source in (coordinator, broker):
        assert "private const uint FileReadAttributes = 0x00000080;" in source
        assert "(isDirectory ? FileReadAttributes : GenericRead)" in source
        assert "private static MrieIrS1RetainedPath OpenWithCapabilities(" in source
        strict_open_signature = (
            "private static MrieIrS1RetainedPath OpenWithCapabilities(\n"
            "        string path,\n"
            "        bool isDirectory,\n"
            "        bool requireSingleLink,\n"
            "        bool allowDelete,\n"
            "        bool shareWrite,\n"
            "        bool shareDelete)"
        )
        assert source.count(strict_open_signature) == 1
        assert source.count("OpenWithCapabilities(") == (6 if source == broker else 5)
        assert "SharedWriterExpected" not in source
        assert "sharedWriterExpected" not in source
        assert "writeAccessRetained" not in source
        assert "expectSharedWriter" not in source
        assert "retainWriteAccess" not in source
        assert '$canonicalPath.StartsWith(\n            $boundaryBase + "\\",' not in source
        assert "private const uint MoveFileWriteThrough = 0x00000008;" in source
        assert "private static extern bool MoveFileEx(" in source
        assert "MoveFileReplaceExisting" not in source
        assert 'string stagingPath = finalPath + ".pending";' in source
        assert (
            "stagingPath, access, 0, IntPtr.Zero, CreateNew, OpenReparsePoint, IntPtr.Zero"
        ) in source
        assert "!String.Equals(stagingPath, FinalPath(handle)" in source
        assert "if (!MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough))" in source
        create_signature = "public static MrieIrS1CreateOnceDeadlineResult CreateWriteFlush("
        create_start = source.index(create_signature)
        create_end = source.index("public static MrieIrS1RetainedPath Open(\n", create_start)
        create_source = source[create_start:create_end]
        assert "public sealed class MrieIrS1CreateOnceDeadlineResult" in source
        assert "private static MrieIrS1CreateOnceDeadlineResult CreateWriteFlushCore(" in create_source
        atomic_markers = (
            "FlushFileBuffers(handle)",
            "Failed staged create-once write left namespace residue.",
            "handle.Dispose();\n        SafeFileHandle stagedReadHandle = CreateFile(",
            "ShareRead | ShareDelete",
            "Staged read identity changed before publication admission.",
            "Staged create-once identity changed immediately before publication.",
            "MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough)",
            "moved = true;",
            "Published create-once identity changed across atomic rename.",
            "finalIdentity = Open(",
            "Strict final identity disagrees with the staged publication identity.",
            '"PUBLISHED_STRICT_RETAINED",',
            '"PUBLISHED_UNACCEPTED_RECOVERY_RETAINED",',
            '"PUBLISHED_UNACCEPTED_UNVERIFIED",',
        )
        atomic_indexes = [create_source.index(marker) for marker in atomic_markers]
        assert atomic_indexes == sorted(atomic_indexes)
        if source == broker:
            assert "CreateWriteFlushBeforeDeadline(" in create_source
            deadline_markers = (
                "Staged create-once identity changed immediately before publication.",
                "System.Diagnostics.Stopwatch.GetTimestamp()",
                "if (enforceDeadline && admissionTicks >= deadlineTicks)",
                "using (MrieIrS1RetainedPath stagedIdentity = OpenWithCapabilities(\n"
                "                    stagingPath, false, requireSingleLink, true, false, true)",
                "Same(stagedInformation, stagedIdentity.snapshot, false)",
                "stagedIdentity.DeleteExact();",
                '"DEADLINE_REJECTED", admissionTicks, null, null, 0);',
                "MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough)",
            )
            deadline_indexes = [create_source.index(marker) for marker in deadline_markers]
            assert deadline_indexes == sorted(deadline_indexes)
        else:
            assert "CreateWriteFlushBeforeDeadline(" not in create_source
        assert source.count("new MrieIrS1CreateOnceDeadlineResult(") == (
            6 if source == broker else 5
        )
        assert "public MrieIrS1RetainedPath RecoveryIdentity { get; private set; }" in source
        assert "public int FailureHResult { get; private set; }" in source
        assert "System.IO.Directory.Exists(stagingPath)" in create_source
        assert "System.IO.File.Exists(finalPath)" in create_source
        assert "System.IO.Directory.Exists(finalPath)" in create_source
        move_start = create_source.index(
            "if (!MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough))"
        )
        prepublication_cleanup = create_source.index(
            "Failed prepublication bridge identity cannot authorize cleanup.", move_start
        )
        post_move_source = create_source[move_start:prepublication_cleanup]
        assert "DeleteExact" not in post_move_source
        assert "File.Delete" not in post_move_source
        assert "Directory.Delete" not in post_move_source
        assert "CreateFile(\n            path, access" not in create_source
        assert source.count("(shareWrite ? ShareWrite : 0)") == 1
        assert "(isDirectory ? ShareWrite : 0)" not in source
        assert "(shareDelete ? ShareDelete : 0)" in source
        assert ("allowDelete,\n            isDirectory,\n            allowDelete);") in source
        assert (
            source.count(
                "handle,\n                expected,\n                isDirectory,\n"
                "                requireSingleLink,\n                allowDelete,\n"
                "                information"
            )
            == 1
        )
        assert (
            source.count(
                "singleLinkRequired,\n            false,\n"
                "            directory,\n            deleteAllowed))"
            )
            == 1
        )
        assert '$maximumPublicationPath = ($maximumMutablePath + ".pending").Length' in source
        assert '$prospectivePublicationPath = $maximumDerived + ".pending".Length' in source
        assert "$maximumPublicationPath -ne 236" in source
        assert "$prospectivePublicationPath -gt $capacityHardPathCharacters" in source
        assert '$maximumPublicationPath = $maximumDerived + ".pending".Length' not in source
        assert '"mrie.ir_s1_stop_request.v2"' in source
    assert "SharedWriterExpected" not in combined
    assert "-SharedWriterExpected" not in combined
    deadline_wrapper = broker[
        broker.index("function Write-CreateOnceJsonBeforeDeadline {") : broker.index(
            "function Write-ReplaceJson {"
        )
    ]
    assert deadline_wrapper.count('$CommitContext.State = "ACTIVE"') == 2
    assert deadline_wrapper.count(
        '$CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_ARMED"'
    ) == 1
    assert deadline_wrapper.count(
        '$CommitContext.State = "MONITOR_OVERRUN_PUBLISHED_PENDING_VALIDATION"'
    ) == 1
    assert deadline_wrapper.count(
        '$CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"'
    ) == 6
    assert deadline_wrapper.count("$script:createOnceCommittedFailure = $true") == 5
    assert broker.count("CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE") == 14
    for source in (coordinator, broker):
        assert source.count("$script:createOnceRecoveryIdentities = @()") == 1
        assert "$script:pendingCreateOnceRecoveryIdentity = $null" in source
        assert (
            "foreach ($recoveryIdentity in @($script:createOnceRecoveryIdentities))"
            in source
        )
        assert "$script:pendingCreateOnceRecoveryIdentity.Dispose()" in source
    timeout_guard_states = (
        '        $script:activeCommandDeadlineContext.State -in @(\n'
        '            "MONITOR_OVERRUN_PUBLICATION_ARMED",\n'
        '            "MONITOR_OVERRUN_PUBLISHED_PENDING_VALIDATION",\n'
        '            "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED",\n'
        '            "MONITOR_OVERRUN_COMMITTED",\n'
        '            "MONITOR_OVERRUN_TERMINAL_ACCEPTED"\n'
        "        )"
    )
    assert broker.count(timeout_guard_states) == 2
    assert (
        '$script:activeCommandDeadlineContext.State -cne "MONITOR_OVERRUN_COMMITTED"'
        in broker
    )
    assert '$overrunTerminalContext.State = "MONITOR_OVERRUN_TERMINAL_ACCEPTED"' in broker
    assert (
        '$script:terminalPermitDisposition = "MONITOR_OVERRUN_PREDEADLINE_ADMISSION_COMMIT"'
        in broker
    )
    assert ") | Sort-Object -Property { [string]$_['role'] }" in coordinator
    assert ") | Sort-Object -Property role" not in coordinator
    assert (
        "if (-not [string]::Equals(\n"
        "    $actualPowerShellRuntimePath,\n"
        "    $expectedPowerShellRuntimePath,\n"
        "    [System.StringComparison]::OrdinalIgnoreCase\n"
        ")) {"
    ) in broker
    assert "$actualPowerShellRuntimePath -cne $expectedPowerShellRuntimePath" not in broker
    assert "-not $cleanupPublishedLocally -and" in broker
    assert "$processTempCleanup = Read-StrictJson -Path $cleanupPath" in broker
    assert "if ($syntheticCleanupPublishedLocally)" in broker
    assert "$syntheticCleanup = Read-StrictJson -Path $syntheticCleanupPath" in broker
    replace_start = broker.index("function Write-ReplaceJson")
    replace_end = broker.index("function Test-ProcessIdentityAlive", replace_start)
    assert "-SharedWriterExpected" not in broker[replace_start:replace_end]
    strict_fake_backend_snippets = (
        "return Add-RetainedPathIdentity `\n"
        "        -Path $Path `\n"
        "        -Directory $false `\n"
        "        -Deletable `\n"
        "        -PassThru",
        "$retainedOriginalIdentity = Add-RetainedPathIdentity `\n"
        "                    -Path $retainedOriginalPath `\n"
        "                    -Directory $false `\n"
        "                    -Deletable `\n"
        "                    -PassThru",
        "$replacementResidualIdentity = Add-RetainedPathIdentity `\n"
        "                    -Path $fakeBackendPath `\n"
        "                    -Directory $false `\n"
        "                    -PassThru",
    )
    assert all(snippet in broker for snippet in strict_fake_backend_snippets)
    assert "function New-CoordinatorFailureDiagnostic" in coordinator
    assert "failure_diagnostic = $coordinatorFailureDiagnostic" in coordinator
    assert 'schema = "mrie.ir_s1_coordinator_failure_diagnostic.v1"' in coordinator
    assert '$coordinatorStage = "RETAIN_SYNTHETIC_DESTINATION"' in coordinator
    assert "'[\\p{Cc}]'" in coordinator
    assert "[char]::IsHighSurrogate" in coordinator
    assert "$utf8.GetBytes($originalMessage)" in coordinator
    assert "$diagnostic.exception_message_prefix -cmatch '[\\p{Cc}]'" in broker
    assert '"exception_message_sha256"' in broker
    assert '"exception_message_truncated"' in broker

    scalar_normalizer_marker = "function ConvertTo-BrokerDiagnosticScalarMessage {"
    broker_diagnostic_marker = "function New-BrokerFailureDiagnostic {"
    broker_stderr_marker = "function Write-BrokerFailureDiagnosticToStandardError {"
    assert broker.count(scalar_normalizer_marker) == 1
    assert broker.count(broker_diagnostic_marker) == 1
    assert broker.count(broker_stderr_marker) == 1
    scalar_normalizer_start = broker.index(scalar_normalizer_marker)
    broker_diagnostic_start = broker.index(broker_diagnostic_marker)
    broker_stderr_start = broker.index(broker_stderr_marker)
    broker_stderr_end = broker.index(
        "$timeoutScenarioRegistryBytes =", broker_stderr_start
    )
    assert scalar_normalizer_start < broker_diagnostic_start < broker_stderr_start
    scalar_normalizer_source = broker[
        scalar_normalizer_start:broker_diagnostic_start
    ]
    broker_diagnostic_source = broker[broker_diagnostic_start:broker_stderr_start]
    broker_stderr_source = broker[broker_stderr_start:broker_stderr_end]
    for required_scalar_source in (
        "[char]::IsHighSurrogate($character)",
        "[char]::IsLowSurrogate($Message[$index + 1])",
        "[char]::IsLowSurrogate($character)",
        "[void]$builder.Append([char]0xFFFD)",
        "$repaired = $true",
        "Message = $builder.ToString()",
        "Repaired = $repaired",
    ):
        assert required_scalar_source in scalar_normalizer_source
    for diagnostic_stage in BROKER_FAILURE_DIAGNOSTIC_STAGES:
        assert f'"{diagnostic_stage}"' in broker_diagnostic_source
    for required_diagnostic_source in (
        "$originalMessage = [string]$Exception.Message",
        "$scalarMessage = ConvertTo-BrokerDiagnosticScalarMessage -Message $originalMessage",
        "$normalizedMessage = [string]$scalarMessage.Message",
        '$redactedMessage = $redactedMessage.Replace($stateRoot, "<STATE_ROOT>")',
        '$redactedMessage = $redactedMessage.Replace($projectRoot, "<PROJECT_ROOT>")',
        "$redactedMessage = [regex]::Replace($redactedMessage, '[\\p{Cc}]', \"?\")",
        "$messageTruncated = $redactedMessage.Length -gt 1024",
        "[char]::IsHighSurrogate($redactedMessage[$prefixLength - 1])",
        "[char]::IsLowSurrogate($redactedMessage[$prefixLength])",
        "$exceptionType -cnotmatch '\\A[A-Za-z_][A-Za-z0-9_.+`]*\\z'",
        "exception_message_scalar_repaired = [bool]$scalarMessage.Repaired",
        "exception_message_sha256 = Get-Sha256Hex -Bytes "
        "($utf8.GetBytes($normalizedMessage))",
        'schema = "mrie.ir_s1_broker_failure_diagnostic.v2"',
        "(ConvertTo-CanonicalBytes -Value $diagnostic).Length "
        "-gt $brokerFailureDiagnosticMaximumBytes",
    ):
        assert required_diagnostic_source in broker_diagnostic_source
    assert "$utf8.GetBytes($originalMessage)" not in broker_diagnostic_source
    diagnostic_field_indices = [
        broker_diagnostic_source.index(f"        {field} =")
        for field in (
            "exception_hresult",
            "exception_message_prefix",
            "exception_message_scalar_repaired",
            "exception_message_sha256",
            "exception_message_truncated",
            "exception_type",
            "schema",
            "stage",
        )
    ]
    assert diagnostic_field_indices == sorted(diagnostic_field_indices)

    stderr_order = [
        broker_stderr_source.index(
            "$diagnosticBytes = ConvertTo-CanonicalBytes -Value $Diagnostic"
        ),
        broker_stderr_source.index(
            "if ($diagnosticBytes.Length -gt $brokerFailureDiagnosticMaximumBytes)"
        ),
        broker_stderr_source.index(
            "$framedBytes = New-Object byte[] ($diagnosticBytes.Length + 1)"
        ),
        broker_stderr_source.index("$framedBytes[$diagnosticBytes.Length] = 10"),
        broker_stderr_source.index("$standardError = [Console]::OpenStandardError()"),
        broker_stderr_source.index(
            "$standardError.Write($framedBytes, 0, $framedBytes.Length)"
        ),
        broker_stderr_source.index("$standardError.Flush()"),
    ]
    assert stderr_order == sorted(stderr_order)
    assert "$brokerFailureDiagnosticMaximumBytes = 4095" in broker
    assert broker.count("[Console]::OpenStandardError()") == 1
    assert "WriteLine" not in broker_stderr_source
    assert "Write-Error" not in broker_stderr_source
    assert "$framedBytes[$diagnosticBytes.Length] = 13" not in broker_stderr_source

    def replace_unique_static_mutation(
        source: str,
        target: str,
        replacement: str,
    ) -> str:
        assert source.count(target) == 1
        return source.replace(target, replacement, 1)

    def swap_unique_static_mutation(
        source: str,
        first: str,
        second: str,
        *,
        sentinel: str,
    ) -> str:
        assert source.count(first) == 1
        assert source.count(second) == 1
        assert sentinel not in source
        mutated = replace_unique_static_mutation(source, first, sentinel)
        mutated = replace_unique_static_mutation(mutated, second, first)
        return replace_unique_static_mutation(mutated, sentinel, second)

    def early_failure_branch_contract_holds(
        branch: str,
        *,
        diagnostic_variable: str,
        exception_variable: str,
        detail: str,
        stage: str,
    ) -> bool:
        publication_marker = (
            'Write-CreateOnceJson -Path (Join-Path $stateRoot "failure.json") '
            "-Value ([ordered]@{"
        )
        stderr_marker = "Write-BrokerFailureDiagnosticToStandardError"
        constructor_marker = (
            f"{diagnostic_variable} = New-BrokerFailureDiagnostic"
        )
        exception_binding_marker = f"-Exception {exception_variable}"
        stage_binding_marker = f'-Stage "{stage}"'
        record_binding_marker = f"failure_diagnostic = {diagnostic_variable}"
        stderr_binding_marker = f"-Diagnostic {diagnostic_variable}"
        try:
            constructor_index = branch.index(constructor_marker)
            exception_binding_index = branch.index(
                exception_binding_marker, constructor_index
            )
            stage_binding_index = branch.index(
                stage_binding_marker, exception_binding_index
            )
            publication_index = branch.index(publication_marker)
            record_binding_index = branch.index(
                record_binding_marker, publication_index
            )
            stderr_index = branch.index(stderr_marker)
            stderr_binding_index = branch.index(
                stderr_binding_marker, stderr_index
            )
            exit_index = branch.index("exit 1")
        except ValueError:
            return False
        return (
            constructor_index
            < exception_binding_index
            < stage_binding_index
            < publication_index
            < record_binding_index
            < stderr_index
            < stderr_binding_index
            < exit_index
            and branch.count("New-BrokerFailureDiagnostic") == 1
            and branch.count(exception_binding_marker) == 1
            and branch.count(stage_binding_marker) == 1
            and branch.count("Write-CreateOnceJson") == 1
            and branch.count(stderr_marker) == 1
            and len(re.findall(r"(?m)^\s*exit 1\s*$", branch)) == 1
            and 'create_once_publication_disposition = "NONE"' in branch
            and f'detail = "{detail}"' in branch
            and 'schema = "mrie.ir_s1_boundary_tool_failure.v3"' in branch
            and f"throw {exception_variable}" not in branch
        )

    early_failure_specs = (
        (
            "authorization_file_mismatch",
            "$canonicalRequest = [ordered]@{",
            "$authorizationFailureDiagnostic",
            "$authorizationFailureException",
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
        ),
        (
            "identity_manifest_mismatch",
            "Assert-RetainedPathIdentities",
            "$identityFailureDiagnostic",
            "$identityFailureException",
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
        ),
    )
    governed_early_failure_branches: list[str] = []
    for (
        scenario,
        end_marker,
        diagnostic_variable,
        exception_variable,
        detail,
        stage,
    ) in early_failure_specs:
        branch_marker = f'if ([string]$payload.scenario -ceq "{scenario}")'
        assert broker.count(branch_marker) == 1
        branch_start = broker.index(branch_marker)
        branch_end = broker.index(end_marker, branch_start)
        branch = broker[branch_start:branch_end]
        governed_early_failure_branches.append(branch)
        assert early_failure_branch_contract_holds(
            branch,
            diagnostic_variable=diagnostic_variable,
            exception_variable=exception_variable,
            detail=detail,
            stage=stage,
        )

        publication_marker = (
            'Write-CreateOnceJson -Path (Join-Path $stateRoot "failure.json") '
            "-Value ([ordered]@{"
        )
        stderr_marker = "Write-BrokerFailureDiagnosticToStandardError"
        construction_binding_marker = (
            f"{diagnostic_variable} = New-BrokerFailureDiagnostic"
        )
        reordered = swap_unique_static_mutation(
            branch,
            publication_marker,
            stderr_marker,
            sentinel="__EARLY_PUBLICATION__",
        )
        negative_mutations = (
            reordered,
            replace_unique_static_mutation(
                branch,
                construction_binding_marker,
                f"{diagnostic_variable} = New-UnboundedFailureDiagnostic",
            ),
            replace_unique_static_mutation(
                branch,
                stderr_marker,
                "Write-NativeUnboundedError",
            ),
            replace_unique_static_mutation(
                branch,
                f"-Diagnostic {diagnostic_variable}",
                "-Diagnostic $unboundFailureDiagnostic",
            ),
            replace_unique_static_mutation(
                branch,
                "exit 1",
                f"throw {exception_variable}",
            ),
            replace_unique_static_mutation(
                branch,
                'schema = "mrie.ir_s1_boundary_tool_failure.v3"',
                'schema = "mrie.ir_s1_boundary_tool_failure.v1"',
            ),
            replace_unique_static_mutation(
                branch,
                'create_once_publication_disposition = "NONE"',
                'create_once_publication_disposition = "UNKNOWN"',
            ),
        )
        for mutation in negative_mutations:
            assert not early_failure_branch_contract_holds(
                mutation,
                diagnostic_variable=diagnostic_variable,
                exception_variable=exception_variable,
                detail=detail,
                stage=stage,
            )

    broker_catch_anchor = "\ncatch {\n    $brokerFailure = $_"
    assert broker.count(broker_catch_anchor) == 1
    broker_catch_start = broker.index(broker_catch_anchor)
    broker_catch = broker[broker_catch_start:]
    catch_publication_guard = broker_catch.index(
        "if (-not $terminalWritten -and -not $postSealFailure -and "
        '$script:publicationStage -ceq "PRE_INVENTORY")'
    )
    outer_failure_start = broker_catch.index(
        "$failure = [ordered]@{", catch_publication_guard
    )
    outer_failure_disposition = broker_catch.index(
        "create_once_publication_disposition = $createOncePublicationDisposition",
        outer_failure_start,
    )
    outer_failure_diagnostic = broker_catch.index(
        "failure_diagnostic = $brokerFailureDiagnostic", outer_failure_start
    )
    outer_failure_schema = broker_catch.index(
        'schema = "mrie.ir_s1_boundary_tool_failure.v3"', outer_failure_start
    )
    outer_failure_publication = broker_catch.index(
        'Write-CreateOnceJson -Path (Join-Path $stateRoot "failure.json") '
        "-Value $failure",
        outer_failure_schema,
    )
    generic_diagnostic_constructor = broker_catch.index(
        "$brokerFailureDiagnostic = New-BrokerFailureDiagnostic"
    )
    generic_diagnostic_exception_binding = broker_catch.index(
        "-Exception $brokerFailureException", generic_diagnostic_constructor
    )
    generic_diagnostic_stage_binding = broker_catch.index(
        "-Stage $brokerFailureStage", generic_diagnostic_exception_binding
    )
    generic_post_seal = broker_catch.index(
        "$postSealFailure = (", generic_diagnostic_stage_binding
    )
    catch_order = [
        broker_catch.index("$brokerFailure = $_"),
        broker_catch.index("$brokerFailureException = $brokerFailure.Exception"),
        broker_catch.index(
            "$brokerFailureStage = [string]$script:brokerStage"
        ),
        broker_catch.index(
            "$brokerFailureOriginalMessage = [string]$brokerFailureException.Message"
        ),
        broker_catch.index(
            "$brokerFailureScalarMessage = ConvertTo-BrokerDiagnosticScalarMessage"
        ),
        broker_catch.index(
            "$brokerFailureOriginalMessageSha256 = Get-Sha256Hex -Bytes ("
        ),
        generic_diagnostic_constructor,
        generic_diagnostic_exception_binding,
        generic_diagnostic_stage_binding,
        generic_post_seal,
        broker_catch.index("[MrieIrS1BrokerJob]::Terminate($jobHandle, 197)"),
        broker_catch.index("Stop-And-ReconcileJob"),
        broker_catch.index("Remove-FakeInstances"),
        catch_publication_guard,
        broker_catch.index("$failureDetail = if (", catch_publication_guard),
        broker_catch.index(
            '$script:failureDetail -ceq "UNEXPECTED_EVIDENCE_ARTIFACT"',
            catch_publication_guard,
        ),
        broker_catch.index(
            "$createOncePublicationDisposition = if ($script:createOnceCommittedFailure)",
            catch_publication_guard,
        ),
        outer_failure_start,
        outer_failure_disposition,
        outer_failure_diagnostic,
        outer_failure_schema,
        outer_failure_publication,
        broker_catch.index("elseif ($postSealFailure)"),
        broker_catch.index('$scenario -cne "inventory_seal_failure"'),
        broker_catch.index(
            "Write-BrokerFailureDiagnosticToStandardError"
        ),
    ]
    assert catch_order == sorted(catch_order)

    def exact_generic_diagnostic_constructor(source: str) -> bool:
        constructor_marker = (
            "$brokerFailureDiagnostic = New-BrokerFailureDiagnostic"
        )
        exception_marker = "-Exception $brokerFailureException"
        stage_marker = "-Stage $brokerFailureStage"
        try:
            constructor = source.index(constructor_marker)
            exception_binding = source.index(exception_marker, constructor)
            stage_binding = source.index(stage_marker, exception_binding)
            post_seal = source.index("$postSealFailure = (", stage_binding)
            terminate = source.index(
                "[MrieIrS1BrokerJob]::Terminate($jobHandle, 197)", post_seal
            )
            reconcile = source.index("Stop-And-ReconcileJob", post_seal)
        except ValueError:
            return False
        return (
            constructor < exception_binding < stage_binding < post_seal
            and post_seal < terminate
            and post_seal < reconcile
            and source.count(constructor_marker) == 1
            and source.count(exception_marker) == 1
            and source.count(stage_marker) == 1
        )

    assert exact_generic_diagnostic_constructor(broker_catch)
    generic_constructor_negative_mutations = (
        replace_unique_static_mutation(
            broker_catch,
            "-Exception $brokerFailureException",
            "-Exception $fabricatedFailureException",
        ),
        replace_unique_static_mutation(
            broker_catch,
            "-Stage $brokerFailureStage",
            "-Stage $fabricatedFailureStage",
        ),
    )
    for mutation in generic_constructor_negative_mutations:
        assert not exact_generic_diagnostic_constructor(mutation)

    outer_failure_source = broker_catch[
        outer_failure_start:outer_failure_publication
    ]
    assert (
        "create_once_publication_disposition = $createOncePublicationDisposition"
        in outer_failure_source
    )
    assert "failure_diagnostic = $brokerFailureDiagnostic" in outer_failure_source
    assert 'schema = "mrie.ir_s1_boundary_tool_failure.v3"' in outer_failure_source
    assert '$script:failureDetail -ceq "UNEXPECTED_EVIDENCE_ARTIFACT"' in broker_catch
    assert '$scenario -ceq "unexpected_evidence_artifact" -and' not in broker_catch
    assert (
        '$createOncePublicationDisposition = if ($script:createOnceCommittedFailure)'
        in broker_catch
    )
    assert broker_catch.count('"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"') == 2
    assert broker_catch.count('"NONE"') >= 1
    assert (
        "exception_message_scalar_repaired = "
        "[bool]$brokerFailureScalarMessage.Repaired" in broker_catch
    )
    assert (
        "exception_message_sha256 = $brokerFailureOriginalMessageSha256"
        in broker_catch
    )
    assert 'schema = "mrie.ir_s1_broker_failure_diagnostic.v2"' in broker_catch
    assert "$physicalInventorySealExists -or" in broker_catch
    assert '"INVENTORY_SEALING", "INVENTORY_SEALED", "TERMINAL_WRITING",' in broker_catch
    assert '"TERMINAL_WRITTEN", "OUTPUT_WRITTEN"' in broker_catch
    assert broker_catch.count("Write-CreateOnceJson") == 1
    assert "Write-ReplaceJson" not in broker_catch
    assert "Write-EvidenceInventory" not in broker_catch
    assert "Write-Terminal" not in broker_catch
    post_seal_branch = broker_catch[
        broker_catch.index("elseif ($postSealFailure)") : broker_catch.index(
            '$scenario -cne "inventory_seal_failure"'
        )
    ]
    assert not re.search(r"Write-[A-Za-z]", post_seal_branch)
    stderr_guard = broker_catch[
        broker_catch.index('$scenario -cne "inventory_seal_failure"') :
        broker_catch.index("Write-BrokerFailureDiagnosticToStandardError")
    ]
    assert "-not $postSealFailure" in stderr_guard

    failure_writer_prefix = (
        'Write-CreateOnceJson -Path (Join-Path $stateRoot "failure.json") -Value '
    )
    inline_failure_writer = failure_writer_prefix + "([ordered]@{"
    generic_failure_writer = failure_writer_prefix + "$failure"

    def exact_broker_failure_writer_inventory(source: str) -> bool:
        return (
            source.count(failure_writer_prefix) == 3
            and source.count(inline_failure_writer) == 2
            and source.count(generic_failure_writer) == 1
        )

    assert exact_broker_failure_writer_inventory(broker)
    failure_writer_negative_mutations: list[str] = []
    for governed_branch in governed_early_failure_branches:
        branch_without_writer = replace_unique_static_mutation(
            governed_branch,
            inline_failure_writer,
            "",
        )
        failure_writer_negative_mutations.append(
            replace_unique_static_mutation(
                broker,
                governed_branch,
                branch_without_writer,
            )
        )
    failure_writer_negative_mutations.extend(
        (
            replace_unique_static_mutation(
                broker,
                generic_failure_writer,
                "",
            ),
            replace_unique_static_mutation(
                broker,
                generic_failure_writer,
                generic_failure_writer + "\n" + generic_failure_writer,
            ),
        )
    )
    for mutation in failure_writer_negative_mutations:
        assert not exact_broker_failure_writer_inventory(mutation)

    pending_batch_initialization = (
        '$script:activeDeadlineTransitionPermit = $null\n'
        '$script:pendingBatchAdmission = $null\n'
        '$script:pendingNextCommandBinding = $null'
    )
    per_command_stage_reset = (
        '        for ($ordinal = 1; $ordinal -le $commandCount; $ordinal++) {\n'
        '            $script:brokerStage = "ORCHESTRATE_REHEARSAL"\n'
        '            $suffix = $ordinal.ToString("0000")'
    )
    child_identity_replay_guard = (
        '    $childIdentityRejectionMessage = "The retained child process identity is stale, '
        'replayed, or substituted."\n'
        '    $identityWasPreviouslyBound = @(\n'
        '        $script:boundChildProcessIdentities | Where-Object {\n'
        '            $_.ProcessId -eq [uint32]$childReady.process_id -and\n'
        '            $_.ProcessCreationFileTimeUtc -ceq '
        '[string]$childReady.process_creation_filetime_utc -and\n'
        '            $_.ProcessImagePath -ceq [string]$childReady.process_image_path\n'
        '        }\n'
        '    ).Count -ne 0\n'
        '    if ($identityWasPreviouslyBound) {\n'
        '        throw $childIdentityRejectionMessage\n'
        '    }\n'
        '    $childProcessIdentity = [MrieIrS1BrokerJob]::OpenBoundChild('
        '$jobHandle, [uint32]$childReady.process_id)'
    )
    child_identity_post_open_rejection = (
        '    if (\n'
        '        $childProcessIdentity.ProcessCreationFileTimeUtc -cne '
        '[string]$childReady.process_creation_filetime_utc -or\n'
        '        $childProcessIdentity.ProcessImagePath -cne '
        '[string]$childReady.process_image_path -or\n'
        '        -not $childProcessIdentity.IsInJob($jobHandle) -or\n'
        '        [MrieIrS1BrokerJob]::Active($jobHandle) -ne 1\n'
        '    ) { $childProcessIdentity.Dispose(); throw $childIdentityRejectionMessage }'
    )
    child_identity_replay_cause = (
        "The retained child process identity is stale, replayed, or substituted."
    )

    def exact_candidate_66_runtime_guards(source: str) -> bool:
        return (
            source.count(pending_batch_initialization) == 1
            and source.count("$script:pendingBatchAdmission = $null") == 4
            and source.count('$script:brokerStage = "ORCHESTRATE_REHEARSAL"') == 2
            and source.count(per_command_stage_reset) == 1
            and source.count(child_identity_replay_guard) == 1
            and source.count(child_identity_post_open_rejection) == 1
            and source.count(child_identity_replay_cause) == 1
            and source.count("throw $childIdentityRejectionMessage") == 2
        )

    assert exact_candidate_66_runtime_guards(broker)
    child_replay_open = (
        '    $childProcessIdentity = [MrieIrS1BrokerJob]::OpenBoundChild('
        '$jobHandle, [uint32]$childReady.process_id)'
    )
    candidate_66_runtime_guard_mutations = (
        replace_unique_static_mutation(
            broker,
            pending_batch_initialization,
            pending_batch_initialization.replace(
                "$script:pendingBatchAdmission = $null\n",
                "",
            ),
        ),
        replace_unique_static_mutation(
            broker,
            per_command_stage_reset,
            per_command_stage_reset.replace(
                '            $script:brokerStage = "ORCHESTRATE_REHEARSAL"\n',
                '            $script:brokerStage = "COMMAND_COMPLETION_HANDOFF"\n',
            ),
        ),
        replace_unique_static_mutation(
            broker,
            '            $_.ProcessCreationFileTimeUtc -ceq '
            '[string]$childReady.process_creation_filetime_utc -and\n',
            "            $true -and\n",
        ),
        replace_unique_static_mutation(
            broker,
            child_identity_replay_guard,
            child_replay_open
            + "\n"
            + child_identity_replay_guard.replace(child_replay_open, ""),
        ),
    )
    for mutation in candidate_66_runtime_guard_mutations:
        assert not exact_candidate_66_runtime_guards(mutation)

    def exact_child_identity_replay_cause(source: str) -> bool:
        return source.count(child_identity_replay_cause) == 1

    assert exact_child_identity_replay_cause(broker)
    child_identity_replay_omission = replace_unique_static_mutation(
        broker,
        child_identity_replay_cause,
        "The retained child process identity failed.",
    )
    assert not exact_child_identity_replay_cause(child_identity_replay_omission)

    coordinator_exit_code_capture = coordinator.index(
        "$childExitCode = [long]$currentChild.ExitCode()"
    )
    coordinator_capture = coordinator.index(
        "$capturedOutput = $currentChild.ReadCaptured(8192)",
        coordinator_exit_code_capture,
    )
    coordinator_overrun_predicate = coordinator.index(
        "$monitorOverrunTerminationObserved = (", coordinator_capture
    )
    coordinator_overrun_rejection = coordinator.index(
        'throw "The monitor-overrun child did not preserve its exact termination contract."',
        coordinator_overrun_predicate,
    )
    coordinator_output_flag_false = coordinator.index(
        "$commandOutputPublished = $false", coordinator_overrun_rejection
    )
    coordinator_output_suppression = coordinator.index(
        "if (-not $deadlineExpiredAtCompletion -and -not $monitorOverrunTerminationObserved)",
        coordinator_output_flag_false,
    )
    coordinator_output_sample = coordinator.index(
        "$outputAdmissionTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()",
        coordinator_output_suppression,
    )
    coordinator_output_admission = coordinator.index(
        "if ($outputAdmissionTicks -lt $deadlineTicks)",
        coordinator_output_sample,
    )
    coordinator_output = coordinator.index(
        'Write-CreateOnceJson -Path (Join-Path $stateRoot "command-output-$suffix.json")',
        coordinator_output_admission,
    )
    coordinator_output_flag_true = coordinator.index(
        "$commandOutputPublished = $true", coordinator_output
    )
    coordinator_output_expiry_else = coordinator.index(
        "else {", coordinator_output_flag_true
    )
    coordinator_output_expiry_set = coordinator.index(
        "$deadlineExpiredAtCompletion = $true", coordinator_output_expiry_else
    )
    coordinator_dispose = coordinator.index(
        "$currentChild.Dispose()", coordinator_output_expiry_set
    )
    coordinator_active_zero = coordinator.index(
        "if ([MrieIrS1CoordinatorJob]::Active($jobHandle) -ne 0)",
        coordinator_dispose,
    )
    coordinator_zero_reconciliation = coordinator.index(
        'throw "The Job Object did not reconcile between commands."',
        coordinator_active_zero,
    )
    coordinator_decision_sample = coordinator.index(
        "$decisionAdmissionTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()",
        coordinator_zero_reconciliation,
    )
    coordinator_decision_expiry = coordinator.index(
        "if ($deadlineExpiredAtCompletion -or "
        "$decisionAdmissionTicks -ge $deadlineTicks)",
        coordinator_decision_sample,
    )
    coordinator_output_preservation_guard = coordinator.index(
        "if (-not $commandOutputPublished -and -not $monitorOverrunTerminationObserved)",
        coordinator_decision_expiry,
    )
    decision_segment = coordinator[
        coordinator_decision_expiry:coordinator_output_preservation_guard
    ]
    decision_break_matches = list(re.finditer(r"(?m)^\s*break\s*$", decision_segment))
    assert len(decision_break_matches) == 1
    coordinator_decision_break = (
        coordinator_decision_expiry + decision_break_matches[0].start()
    )
    coordinator_output_preservation_rejection = coordinator.index(
        'throw "The bounded child output was not preserved before completion handling."',
        coordinator_output_preservation_guard,
    )
    coordinator_nonzero_rejection = coordinator.index(
        'throw "The deterministic synthetic child failed."',
        coordinator_output_preservation_rejection,
    )
    coordinator_output_rejection = coordinator.index(
        'throw "The deterministic synthetic child emitted unexpected output."',
        coordinator_nonzero_rejection,
    )
    coordinator_complete_sample = coordinator.index(
        "$completeAdmissionTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()",
        coordinator_output_rejection,
    )
    coordinator_complete_expiry = coordinator.index(
        "if ($completeAdmissionTicks -ge $deadlineTicks)",
        coordinator_complete_sample,
    )
    coordinator_complete = coordinator.index(
        'Write-CreateOnceJson -Path (Join-Path $stateRoot "command-complete-$suffix.json")',
        coordinator_complete_expiry,
    )
    completion_segment = coordinator[
        coordinator_complete_expiry:coordinator_complete
    ]
    completion_break_matches = list(
        re.finditer(r"(?m)^\s*break\s*$", completion_segment)
    )
    assert len(completion_break_matches) == 1
    coordinator_complete_break = (
        coordinator_complete_expiry + completion_break_matches[0].start()
    )
    assert (
        coordinator_exit_code_capture
        < coordinator_capture
        < coordinator_overrun_predicate
        < coordinator_overrun_rejection
        < coordinator_output_flag_false
        < coordinator_output_suppression
        < coordinator_output_sample
        < coordinator_output_admission
        < coordinator_output
        < coordinator_output_flag_true
        < coordinator_output_expiry_else
        < coordinator_output_expiry_set
        < coordinator_dispose
        < coordinator_active_zero
        < coordinator_zero_reconciliation
        < coordinator_decision_sample
        < coordinator_decision_expiry
        < coordinator_decision_break
        < coordinator_output_preservation_guard
        < coordinator_output_preservation_rejection
        < coordinator_nonzero_rejection
        < coordinator_output_rejection
        < coordinator_complete_sample
        < coordinator_complete_expiry
        < coordinator_complete_break
        < coordinator_complete
    )

    output_publication_marker = (
        'Write-CreateOnceJson -Path (Join-Path $stateRoot "command-output-$suffix.json")'
    )
    output_expiry_else_block = (
        "                else {\n"
        "                    $deadlineExpiredAtCompletion = $true\n"
        "                }"
    )
    monitor_overrun_termination_block = (
        "            $monitorOverrunTerminationObserved = (\n"
        '                $Scenario -ceq "monitor_overrun" -and\n'
        "                $longRunning -and\n"
        "                $ordinal -eq 1 -and\n"
        "                $childExitCode -eq 409 -and\n"
        "                $completionObservedTicks -gt [long]$deadline.issued_monotonic_ticks -and\n"
        "                $stdoutBytes.Length -eq 0 -and\n"
        "                $stderrBytes.Length -eq 0\n"
        "            )\n"
        '            if ($Scenario -ceq "monitor_overrun" -and '
        "-not $monitorOverrunTerminationObserved) {\n"
        '                throw "The monitor-overrun child did not preserve its exact '
        'termination contract."\n'
        "            }"
    )
    output_preservation_guard_block = (
        "            if (-not $commandOutputPublished -and "
        "-not $monitorOverrunTerminationObserved) {\n"
        '                throw "The bounded child output was not preserved before '
        'completion handling."\n'
        "            }"
    )
    nonzero_rejection_block = (
        "            if (-not $longRunning -and $childExitCode -ne 0) {\n"
        '                throw "The deterministic synthetic child failed."\n'
        "            }"
    )

    def coordinator_completion_contract_holds(source: str) -> bool:
        try:
            exit_code_capture = source.index(
                "$childExitCode = [long]$currentChild.ExitCode()"
            )
            capture = source.index(
                "$capturedOutput = $currentChild.ReadCaptured(8192)",
                exit_code_capture,
            )
            overrun_predicate = source.index("$monitorOverrunTerminationObserved = (", capture)
            overrun_rejection = source.index(
                'throw "The monitor-overrun child did not preserve its exact termination contract."',
                overrun_predicate,
            )
            output_false = source.index("$commandOutputPublished = $false", overrun_rejection)
            output_suppression = source.index(
                "if (-not $deadlineExpiredAtCompletion -and "
                "-not $monitorOverrunTerminationObserved)",
                output_false,
            )
            output_sample = source.index(
                "$outputAdmissionTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()",
                output_suppression,
            )
            output_admission = source.index(
                "if ($outputAdmissionTicks -lt $deadlineTicks)", output_sample
            )
            output_publication = source.index(
                output_publication_marker, output_admission
            )
            output_true = source.index(
                "$commandOutputPublished = $true", output_publication
            )
            output_expiry_else = source.index(
                output_expiry_else_block, output_true
            )
            dispose = source.index("$currentChild.Dispose()", output_expiry_else)
            active_zero = source.index(
                "if ([MrieIrS1CoordinatorJob]::Active($jobHandle) -ne 0)",
                dispose,
            )
            decision_sample = source.index(
                "$decisionAdmissionTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()",
                active_zero,
            )
            decision_expiry = source.index(
                "if ($deadlineExpiredAtCompletion -or "
                "$decisionAdmissionTicks -ge $deadlineTicks)",
                decision_sample,
            )
            output_guard = source.index(
                "if (-not $commandOutputPublished -and "
                "-not $monitorOverrunTerminationObserved)",
                decision_expiry,
            )
            output_rejection = source.index(
                'throw "The bounded child output was not preserved before '
                'completion handling."',
                output_guard,
            )
            nonzero_rejection = source.index(
                'throw "The deterministic synthetic child failed."',
                output_rejection,
            )
            captured_output_rejection = source.index(
                'throw "The deterministic synthetic child emitted unexpected output."',
                nonzero_rejection,
            )
        except ValueError:
            return False
        decision_source = source[decision_expiry:output_guard]
        required_cached_uses = (
            "$stdoutBytes = [byte[]]$capturedOutput.Stdout",
            "$stderrBytes = [byte[]]$capturedOutput.Stderr",
            "$stdoutSha256 = Get-Sha256Hex -Bytes $stdoutBytes",
            "$stderrSha256 = Get-Sha256Hex -Bytes $stderrBytes",
            "exit_code = $childExitCode",
            "stderr_byte_count = $stderrBytes.Length",
            "stdout_byte_count = $stdoutBytes.Length",
            "if (-not $longRunning -and $childExitCode -ne 0)",
            "($stdoutBytes.Length -ne 0 -or $stderrBytes.Length -ne 0)",
        )
        return (
            exit_code_capture
            < capture
            < overrun_predicate
            < overrun_rejection
            < output_false
            < output_suppression
            < output_sample
            < output_admission
            < output_publication
            < output_true
            < output_expiry_else
            < dispose
            < active_zero
            < decision_sample
            < decision_expiry
            < output_guard
            < output_rejection
            < nonzero_rejection
            < captured_output_rejection
            and source.count("$currentChild.ExitCode()") == 1
            and source.count("$currentChild.ReadCaptured(8192)") == 1
            and source.count("$commandOutputPublished = $false") == 1
            and source.count("$commandOutputPublished = $true") == 1
            and source.count(monitor_overrun_termination_block) == 1
            and source.count(
                "if (-not $deadlineExpiredAtCompletion -and "
                "-not $monitorOverrunTerminationObserved)"
            )
            == 1
            and source.count(
                "if (-not $commandOutputPublished -and "
                "-not $monitorOverrunTerminationObserved)"
            )
            == 1
            and source.count(output_expiry_else_block) == 1
            and len(re.findall(r"(?m)^\s*break\s*$", decision_source)) == 1
            and not re.findall(r"(?m)^\s*continue\s*$", decision_source)
            and all(snippet in source for snippet in required_cached_uses)
        )

    coordinator_completion_contract_source = coordinator[
        coordinator_exit_code_capture:coordinator_complete_sample
    ]
    assert coordinator_completion_contract_holds(
        coordinator_completion_contract_source
    )
    coordinator_negative_mutations = (
        replace_unique_static_mutation(
            coordinator_completion_contract_source,
            "$commandOutputPublished = $true",
            "",
        ),
        swap_unique_static_mutation(
            coordinator_completion_contract_source,
            output_publication_marker,
            "$commandOutputPublished = $true",
            sentinel="__OUTPUT_PUBLICATION__",
        ),
        replace_unique_static_mutation(
            coordinator_completion_contract_source,
            output_expiry_else_block,
            "",
        ),
        replace_unique_static_mutation(
            coordinator_completion_contract_source,
            "if (-not $commandOutputPublished -and -not $monitorOverrunTerminationObserved)",
            "if ($true)",
        ),
        replace_unique_static_mutation(
            coordinator_completion_contract_source,
            '                $Scenario -ceq "monitor_overrun" -and\n'
            "                $longRunning -and",
            '                $Scenario -cne "monitor_overrun" -and\n'
            "                $longRunning -and",
        ),
        replace_unique_static_mutation(
            coordinator_completion_contract_source,
            "$childExitCode -eq 409 -and",
            "$childExitCode -ge 0 -and",
        ),
        replace_unique_static_mutation(
            coordinator_completion_contract_source,
            "if (-not $deadlineExpiredAtCompletion -and -not $monitorOverrunTerminationObserved)",
            "if (-not $deadlineExpiredAtCompletion)",
        ),
        swap_unique_static_mutation(
            coordinator_completion_contract_source,
            output_preservation_guard_block,
            nonzero_rejection_block,
            sentinel="__OUTPUT_PRESERVATION_GUARD__",
        ),
        replace_unique_static_mutation(
            coordinator_completion_contract_source,
            "$capturedOutput = $currentChild.ReadCaptured(8192)",
            "$capturedOutput = $currentChild.ReadCaptured(8192)\n"
            "$capturedOutput = $currentChild.ReadCaptured(8192)",
        ),
        replace_unique_static_mutation(
            coordinator_completion_contract_source,
            "$childExitCode = [long]$currentChild.ExitCode()",
            "$childExitCode = [long]$currentChild.ExitCode()\n"
            "$childExitCode = [long]$currentChild.ExitCode()",
        ),
        replace_unique_static_mutation(
            coordinator_completion_contract_source,
            "if (-not $longRunning -and $childExitCode -ne 0)",
            "if (-not $longRunning -and $currentChild.ExitCode() -ne 0)",
        ),
        replace_unique_static_mutation(
            coordinator_completion_contract_source,
            "$stdoutBytes.Length -ne 0",
            "$currentChild.ReadCaptured(8192).Stdout.Length -ne 0",
        ),
    )
    for mutation in coordinator_negative_mutations:
        assert not coordinator_completion_contract_holds(mutation)

    rejection_segment = coordinator[
        coordinator_output_preservation_rejection:coordinator_complete_sample
    ]
    assert "$deadlineExpiredAtCompletion = $true" in decision_segment
    assert len(re.findall(r"(?m)^\s*break\s*$", decision_segment)) == 1
    assert not re.findall(r"(?m)^\s*continue\s*$", decision_segment)
    assert "$deadlineExpiredAtCompletion = $true" in completion_segment
    assert len(re.findall(r"(?m)^\s*break\s*$", completion_segment)) == 1
    assert not re.findall(r"(?m)^\s*continue\s*$", completion_segment)
    for bounded_break_segment in (decision_segment, completion_segment):
        assert len(re.findall(r"(?m)^\s*break\s*$", bounded_break_segment)) == 1
        break_line = re.findall(r"(?m)^\s*break\s*$", bounded_break_segment)[0]
        assert break_line.count("break") == 1
        break_to_continue = replace_unique_static_mutation(
            bounded_break_segment,
            break_line,
            break_line.replace("break", "continue", 1),
        )
        assert len(re.findall(r"(?m)^\s*break\s*$", break_to_continue)) == 0
        assert len(re.findall(r"(?m)^\s*continue\s*$", break_to_continue)) == 1
    assert "if (-not $longRunning -and $childExitCode -ne 0)" in rejection_segment
    assert "$childExitCode -ne 0)" in rejection_segment
    assert '"command-complete-$suffix.json"' not in rejection_segment
    coordinator_completion_path = coordinator[coordinator_decision_sample:coordinator_complete]
    assert "$decisionAdmissionTicks -lt $deadlineTicks" not in coordinator_completion_path
    assert "$completeAdmissionTicks -lt $deadlineTicks" not in coordinator_completion_path
    assert (
        "-not $deadlineExpiredAtCompletion -and $childExitCode -ne 0"
        not in coordinator_completion_path
    )
    assert 'if ($Path.EndsWith(".replacement", [System.StringComparison]::Ordinal))' in broker
    for publication_state in (
        "PRE_INVENTORY",
        "INVENTORY_SEALING",
        "INVENTORY_SEALED",
        "TERMINAL_WRITING",
        "TERMINAL_WRITTEN",
        "OUTPUT_WRITTEN",
    ):
        assert publication_state in combined
    assert broker.index('$script:publicationStage = "INVENTORY_SEALING"') < broker.index(
        '$script:publicationStage = "INVENTORY_SEALED"'
    )
    assert (
        broker.index("$candidateStateRoot =")
        < broker.index("Assert-IrS1StateCapacity -ProspectiveStateRoot $candidateStateRoot")
        < broker.index("$stateRoot = $candidateStateRoot")
    )
    assert "-RequestedInventoryMembers ($capacityMaximumInventoryMembers + 1)" in coordinator
    assert (
        "-ProspectiveRetainedIdentityMaximum "
        "($capacityRetainedIdentityCapPerProcess + 1)" in coordinator
    )
    capacity_fixture_index = coordinator.index('if ($Scenario -ceq "capacity_cap_plus_one")')
    first_identity_acquisition = coordinator.index(
        "Add-RetainedPathIdentity -Path $projectRoot -Directory $true"
    )
    assert capacity_fixture_index < first_identity_acquisition


def test_unknown_mode_scenario_and_extra_argument_are_rejected_before_state() -> None:
    invalid_mode = subprocess.run([str(POWERSHELL), '-NoLogo', '-NoProfile', '-NonInteractive', '-File', str(COORDINATOR), '-Mode', 'LIVE', '-Scenario', 'success', '-RehearsalId', 'ir-s1-test-invalid-mode'], cwd=ROOT, env=_minimal_environment(), stdin=subprocess.DEVNULL, capture_output=True, check=False, timeout=10)
    invalid_scenario = subprocess.run([str(POWERSHELL), '-NoLogo', '-NoProfile', '-NonInteractive', '-File', str(COORDINATOR), '-Mode', 'REHEARSE_TOOL', '-Scenario', 'unknown', '-RehearsalId', 'ir-s1-test-invalid-scenario'], cwd=ROOT, env=_minimal_environment(), stdin=subprocess.DEVNULL, capture_output=True, check=False, timeout=10)
    coordinator_extra = subprocess.run([*_coordinator_command('ir-s1-test-invalid-extra-coordinator', 'success'), 'unexpected-positional-input'], cwd=ROOT, env=_minimal_environment(), stdin=subprocess.DEVNULL, capture_output=True, check=False, timeout=10)
    broker_extra = subprocess.run([str(POWERSHELL), '-NoLogo', '-NoProfile', '-NonInteractive', '-File', str(BROKER), '-Mode', 'REHEARSE_TOOL', '-RequestPath', str(ROOT / 'pyproject.toml'), 'unexpected-positional-input'], cwd=ROOT, env=_minimal_environment(), stdin=subprocess.DEVNULL, capture_output=True, check=False, timeout=10)
    assert invalid_mode.returncode != 0
    assert invalid_scenario.returncode != 0
    assert coordinator_extra.returncode != 0
    assert b'Unexpected positional arguments are prohibited.' in coordinator_extra.stderr
    assert b'VariableIsUndefined' not in coordinator_extra.stderr
    assert b'PositionalParameterNotFound' not in coordinator_extra.stderr
    assert broker_extra.returncode != 0
    assert b'Unexpected positional arguments are prohibited.' in broker_extra.stderr
    assert b'VariableIsUndefined' not in broker_extra.stderr
    assert b'PositionalParameterNotFound' not in broker_extra.stderr
    assert b'PASS_SYNTHETIC' not in coordinator_extra.stdout
    assert b'PASS_SYNTHETIC' not in broker_extra.stdout
    assert not any(BOUNDARY_BASE.glob('ir-s1-test-invalid-*'))""",
        # CANDIDATE30_REMAINING_SOURCE_CHUNKS
    )
    if len("\n".join(expected_remaining_source_chunks).encode("utf-8")) != 162148:
        return False
    expected_remaining_name_set = frozenset(expected_remaining_function_names)
    if len(expected_remaining_name_set) != 24 or expected_governed_name_set.intersection(
        expected_remaining_name_set
    ):
        return False
    expected_remaining_functions: dict[str, ast.FunctionDef] = {}
    for expected_source_chunk in expected_remaining_source_chunks:
        try:
            expected_source_tree = ast.parse(expected_source_chunk)
        except SyntaxError:
            return False
        if any(not isinstance(node, ast.FunctionDef) for node in expected_source_tree.body):
            return False
        for expected_node in expected_source_tree.body:
            if expected_node.name in expected_remaining_functions:
                return False
            expected_remaining_functions[expected_node.name] = expected_node
    if frozenset(expected_remaining_functions) != expected_remaining_name_set:
        return False
    protected_binding_names = expected_governed_name_set | {fixture_name}
    if len(protected_binding_names) != 32:
        return False
    expected_governed_functions: dict[str, ast.FunctionDef] = {}
    for expected_source_chunk in expected_governed_source_chunks:
        try:
            expected_source_tree = ast.parse(expected_source_chunk)
        except SyntaxError:
            return False
        if any(not isinstance(node, ast.FunctionDef) for node in expected_source_tree.body):
            return False
        for expected_node in expected_source_tree.body:
            if expected_node.name in expected_governed_functions:
                return False
            expected_governed_functions[expected_node.name] = expected_node
    if frozenset(expected_governed_functions) != expected_governed_name_set:
        return False

    top_level_functions = [node for node in tree.body if isinstance(node, ast.FunctionDef)]
    actual_remaining_function_names = tuple(
        node.name for node in top_level_functions if node.name in expected_remaining_name_set
    )
    if actual_remaining_function_names != expected_remaining_function_names:
        return False
    actual_remaining_functions = {
        node.name: node for node in top_level_functions if node.name in expected_remaining_name_set
    }
    if len(actual_remaining_functions) != 24:
        return False
    for name in expected_remaining_function_names:
        actual_remaining_dump = ast.dump(
            actual_remaining_functions[name],
            include_attributes=False,
        )
        if name == "test_command_deadline_policy_has_no_optional_or_scenario_only_path":
            actual_remaining_source = ast.get_source_segment(
                adversarial_source,
                actual_remaining_functions[name],
            )
            if actual_remaining_source is None:
                return False
            actual_remaining_source_bytes = actual_remaining_source.encode("utf-8")
            if len(actual_remaining_source_bytes) != 177265:
                return False
            if hashlib.sha256(actual_remaining_source_bytes).hexdigest().upper() != (
                "B4A9B1DD59BE655110ED34A6753C666740428BF9728CA2DE7DB80CE382C9C240"
            ):
                return False
            continue
        if actual_remaining_dump != ast.dump(
            expected_remaining_functions[name],
            include_attributes=False,
        ):
            return False
    if frozenset(node.name for node in top_level_functions) != (
        expected_governed_name_set | expected_remaining_name_set | {fixture_name}
    ):
        return False
    actual_governed_function_names = tuple(
        node.name for node in top_level_functions if node.name in expected_governed_name_set
    )
    if actual_governed_function_names != expected_governed_function_names:
        return False
    actual_governed_functions = {
        node.name: node for node in top_level_functions if node.name in expected_governed_name_set
    }
    if len(actual_governed_functions) != 31:
        return False
    for name in expected_governed_function_names:
        if ast.dump(
            actual_governed_functions[name],
            include_attributes=False,
        ) != ast.dump(
            expected_governed_functions[name],
            include_attributes=False,
        ):
            return False

    protected_top_level_functions = {
        node.name: node for node in top_level_functions if node.name in protected_binding_names
    }
    if frozenset(protected_top_level_functions) != protected_binding_names:
        return False
    protected_definition_nodes = [
        node
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        and node.name in protected_binding_names
    ]
    if len(protected_definition_nodes) != 32:
        return False
    if any(
        node is not protected_top_level_functions.get(node.name)
        for node in protected_definition_nodes
    ):
        return False
    if any(
        isinstance(node, ast.Name)
        and node.id in protected_binding_names
        and isinstance(node.ctx, (ast.Store, ast.Del))
        for node in ast.walk(tree)
    ):
        return False
    if any(
        isinstance(node, ast.arg) and node.arg in protected_binding_names for node in ast.walk(tree)
    ):
        return False
    if any(
        isinstance(node, (ast.Global, ast.Nonlocal))
        and protected_binding_names.intersection(node.names)
        for node in ast.walk(tree)
    ):
        return False
    if any(
        isinstance(node, ast.Attribute)
        and node.attr in protected_binding_names
        and isinstance(node.ctx, (ast.Store, ast.Del))
        for node in ast.walk(tree)
    ):
        return False
    for import_node in ast.walk(tree):
        if not isinstance(import_node, (ast.Import, ast.ImportFrom)):
            continue
        for alias in import_node.names:
            if isinstance(import_node, ast.Import):
                bound_name = alias.asname or alias.name.split(".", maxsplit=1)[0]
            else:
                bound_name = alias.asname or alias.name
            if bound_name in protected_binding_names:
                return False
    top_level_function_names = tuple(dict.fromkeys(node.name for node in top_level_functions))
    governed_loaded_names = {
        source_name: frozenset(
            node.id
            for node in ast.walk(actual_governed_functions[source_name])
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)
        )
        for source_name in expected_governed_function_names
    }
    actual_governed_edges = tuple(
        (source_name, referenced_name)
        for source_name in expected_governed_function_names
        for referenced_name in top_level_function_names
        if referenced_name in governed_loaded_names[source_name]
    )
    if actual_governed_edges != expected_governed_edges:
        return False
    governed_adjacency = {
        name: tuple(
            referenced_name
            for source_name, referenced_name in actual_governed_edges
            if source_name == name
        )
        for name in expected_governed_function_names
    }
    pending_names = [target_name]
    reachable_names: set[str] = set()
    while pending_names:
        current_name = pending_names.pop(0)
        if current_name in reachable_names:
            continue
        reachable_names.add(current_name)
        pending_names.extend(
            referenced_name
            for referenced_name in governed_adjacency.get(current_name, ())
            if referenced_name not in reachable_names
        )
    if reachable_names != expected_governed_name_set:
        return False

    expected_attribute_writes = (
        ("kernel.OpenProcess.argtypes", "Store"),
        ("kernel.OpenProcess.restype", "Store"),
        ("kernel.WaitForSingleObject.argtypes", "Store"),
        ("kernel.WaitForSingleObject.restype", "Store"),
        ("kernel.CloseHandle.argtypes", "Store"),
    )
    actual_attribute_writes = tuple(
        (ast.unparse(node), type(node.ctx).__name__)
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute) and isinstance(node.ctx, (ast.Store, ast.Del))
    )
    if actual_attribute_writes != expected_attribute_writes:
        return False
    expected_subscript_writes = (
        ("result[key]", "Store"),
        ("environment['TEMP']", "Store"),
        ("environment['TMP']", "Store"),
        ("expected_by_family[family]", "Store"),
        ("command_batch_counts[command_ordinal]", "Store"),
        ("command_sample_counts[command_ordinal]", "Store"),
    )
    actual_subscript_writes = tuple(
        (ast.unparse(node), type(node.ctx).__name__)
        for node in ast.walk(tree)
        if isinstance(node, ast.Subscript) and isinstance(node.ctx, (ast.Store, ast.Del))
    )
    if actual_subscript_writes != expected_subscript_writes:
        return False
    expected_decorator_sources = {
        fixture_name: ('pytest.fixture(scope="session", autouse=True)'),
        "test_exact_entry_paths_contain_every_rehearsal_scenario": (
            'pytest.mark.parametrize("scenario", SCENARIOS, ids=SCENARIOS)'
        ),
        "test_invariant_specific_broker_failures_are_bounded": (
            'pytest.mark.parametrize("scenario", BOUNDED_FAILURE_SCENARIOS, '
            "ids=BOUNDED_FAILURE_SCENARIOS)"
        ),
        target_name: (
            'pytest.mark.parametrize(("scenario", "wait_marker", "terminal_reason"), '
            "PARENT_DEATH_CASES, ids=[case[0] for case in PARENT_DEATH_CASES])"
        ),
    }
    actual_decorators = {
        node.name: node.decorator_list
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.decorator_list
    }
    if set(actual_decorators) != set(expected_decorator_sources):
        return False
    for name, expected_source in expected_decorator_sources.items():
        expected_decorator = ast.parse(expected_source, mode="eval").body
        if [ast.dump(node) for node in actual_decorators[name]] != [ast.dump(expected_decorator)]:
            return False
    expected_default_sources = {
        "_validate_canonical_json": ((), ("0", "None")),
        "_run_coordinator": ((), ("35",)),
        "_wait_for_path": (("15",), ()),
        "_wait_for_process_exit": (("10",), ()),
        "_assert_record_contract_and_authorization": ((), ("frozenset()",)),
    }
    expected_default_surfaces = {
        name: (
            tuple(ast.dump(ast.parse(item, mode="eval").body) for item in positional),
            tuple(ast.dump(ast.parse(item, mode="eval").body) for item in keyword_only),
        )
        for name, (positional, keyword_only) in expected_default_sources.items()
    }
    actual_default_surfaces = {
        node.name: (
            tuple(ast.dump(item) for item in node.args.defaults),
            tuple(ast.dump(item) for item in node.args.kw_defaults if item is not None),
        )
        for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and (node.args.defaults or any(item is not None for item in node.args.kw_defaults))
    }
    if actual_default_surfaces != expected_default_surfaces:
        return False
    fixture_definitions = [
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == fixture_name
    ]
    if len(fixture_definitions) != 1:
        return False
    expected_fixture_source = r"""@pytest.fixture(scope="session", autouse=True)
def _refresh_then_preserve_gate_owned_ir_s1_evidence() -> Iterator[None]:
    expected_root = Path(r"C:\Projects\Market Rotation Intelligence Engine")
    assert ROOT.resolve(strict=True) == expected_root
    root_stat = ROOT.lstat()
    assert not ROOT.is_symlink()
    assert not ROOT.is_junction()
    assert not getattr(root_stat, "st_file_attributes", 0) & 0x400
    reports = ROOT / "reports"
    assert reports.is_dir()
    reports_stat = reports.lstat()
    assert not reports.is_symlink()
    assert not reports.is_junction()
    assert not getattr(reports_stat, "st_file_attributes", 0) & 0x400
    BOUNDARY_BASE.mkdir(exist_ok=True)
    boundary_stat = BOUNDARY_BASE.lstat()
    assert BOUNDARY_BASE.resolve(strict=True).parent == reports.resolve(strict=True)
    assert not BOUNDARY_BASE.is_symlink()
    assert not BOUNDARY_BASE.is_junction()
    assert not getattr(boundary_stat, "st_file_attributes", 0) & 0x400

    all_prior_namespaces = sorted(
        candidate
        for candidate in BOUNDARY_BASE.iterdir()
        if candidate.name.startswith("ir-s1-test-")
    )
    preserved_failure_namespaces: dict[str, list[Path]] = {
        "mrie.ir_s1_stop_request.v1": [],
        "mrie.ir_s1_stop_request.v2": [],
    }
    candidate_43_failure_namespaces: list[Path] = []
    candidate_49_failure_namespaces: list[Path] = []
    candidate_53_failure_namespaces: list[Path] = []
    candidate_55_attempt_namespaces: list[Path] = []
    candidate_56_attempt_namespaces: list[Path] = []
    candidate_57_attempt_namespaces: list[Path] = []
    candidate_59_attempt_namespaces: list[Path] = []
    candidate_60_attempt_namespaces: list[Path] = []
    candidate_62_attempt_namespaces: list[Path] = []
    candidate_64_attempt_namespaces: list[Path] = []
    candidate_65_attempt_namespaces: list[Path] = []
    candidate_66_attempt_namespaces: list[Path] = []
    candidate_67_attempt_namespaces: list[Path] = []
    candidate_68_attempt_namespaces: list[Path] = []
    candidate_69_attempt_namespaces: list[Path] = []
    candidate_70_attempt_namespaces: list[Path] = []
    candidate_74_attempt_namespaces: list[Path] = []
    candidate_76_attempt_namespaces: list[Path] = []
    prior_namespaces: list[Path] = []
    preserved_failure_file_names = (
        "process-temp-cleanup.json",
        "record-contracts.json",
        "state-root-reservation.json",
        "stop-request.json",
        "stop-slot-claim.json",
        "terminal-slot-claim.json",
    )
    candidate_43_common_file_names = (
        "authorization.json",
        "candidate-identities.json",
        "process-temp-cleanup.json",
        "record-contracts.json",
        "request.json",
        "state-root-reservation.json",
        "stop-request.json",
        "stop-slot-claim.json",
        "synthetic-cleanup.json",
        "terminal-slot-claim.json",
    )
    candidate_43_stale_file_names = (
        *candidate_43_common_file_names,
        "unexpected-state.json",
    )
    candidate_49_failure_state_name = (
        "ir-s1-test-mutable-backend-replacement-000000000-"
        "64cd15dbcc88bc323f8ed56a7bad39ea913ced551193250bafa1828e46ceeb00"
    )
    candidate_53_current_phase_sha256 = (
        "1E27D5B27E4843DA3F070AD759A1782CCA543FB6B1B232C14914BF78B7C09D7C"
    )
    candidate_53_parent_death_before_barrier_state_name = (
        "ir-s1-test-parent-death-before-barrier-"
        "021dac176ddf11c511b95cd884142d3feedf956d6c2dc5831be432f1edfc3487"
    )
    candidate_55_current_phase_sha256 = (
        "B79FBE3AFC29B9C3D544488EB3325D5DBDA84E181D8E22A79C0F7C9F150EE6C5"
    )
    candidate_56_current_phase_sha256 = (
        "D55521FB2D71D43B206A5487FB1982BD65169713E555FE0F2F98ABE6237C3A36"
    )
    candidate_57_current_phase_sha256 = (
        "095ED42956F8573223DD53614E99056C7F4FC3B409F35D5312E0820CFC4C96A2"
    )
    candidate_59_current_phase_sha256 = (
        "E1ACC4D0F06AB5B37FADFF9719A096B1BE381B632D83FB1CE14ACA6205AE321F"
    )
    candidate_60_current_phase_sha256 = (
        "6EF4B26F8F984BD1D9C9917CB81EFB1AA3FDA0B9758F247D405FA3DC18CE7AC6"
    )
    candidate_62_current_phase_sha256 = (
        "F0907982CC7B70B0769E1059D100D460DB4CA516DC78DA00C9F39C5319501FBA"
    )
    candidate_64_current_phase_sha256 = (
        "133300A3338CA6CB9BF35E81331679DFE7813F0AF975B743E97C7BC62ECDBEC2"
    )
    candidate_65_current_phase_sha256 = (
        "67496EB68F5A3738FBC34333A515BED28B91519CA7D756A34BF4EFA17BA72B5A"
    )
    candidate_66_current_phase_sha256 = (
        "F18BEBEC57F8700AE80BEBB63138F2C1C6BA32E30F2FFEB90CD89EF2B8FBAE87"
    )
    candidate_67_current_phase_sha256 = (
        "89CDC932E146CCEF236C2554D33B220998942FF8DDDF925D5B29A5CF70C35402"
    )
    candidate_68_current_phase_sha256 = (
        "9C20062FF23E14AA1EAE43603D5C5682A6E8A17E8DEDA717D4CA4257CBCDADAA"
    )
    candidate_69_current_phase_sha256 = (
        "B948755B39A4CAD986D9A02D740D9905B00FDE10888E12D4C4CBD5A0652FA52B"
    )
    candidate_70_current_phase_sha256 = (
        "B2EC90435E666D60670C09A50081155CAF91F3F6AA1B0C6EE613CD1ADCCCF850"
    )
    candidate_74_current_phase_sha256 = (
        "CCDA085F08C4E1485BDE9417D6CE6CEE9A3A2BFA5A61FBA935761DBD1FFDB5F7"
    )
    candidate_76_current_phase_sha256 = (
        "76D9C6174B0C4D1273185E2060BFD0B08803E32CE893422AE7F7F7A0B0BD9DA0"
    )
    candidate_60_incomplete_state_names = {
        "ir-s1-test-fast-schedule-capacity-boundary-028795abeb64da5cce64e7aa5ef2edc0d0eb1b4642fd8a0b256e8d5aa358514e",
        "ir-s1-test-job-reconciliation-nonconvergence-1306382b059d59f15c82b70972bed0eaea6d155fb81c04685c394c266032bbf0",
    }
    candidate_60_expected_terminals = {
        (
            "ir-s1-test-command-timeout-b3dd02874c127dc56a25abe5c7c0b800c32c34e2aa1f676af13354032fc64e85",
            "command_timeout",
            "COMMAND_TIMEOUT_CONTAINED",
        ),
        (
            "ir-s1-test-filter-drift-71e34bf15941540708f863f00959c7a2735f3cab3d07069e2c4f4663f7832244",
            "filter_drift",
            "FILTER_DRIFT_CONTAINED",
        ),
        (
            "ir-s1-test-final-boundary-expiry-a3d3a0858cd3d3baf80929b73bb9c6bed4b5baf4b30f939c403d10344f7e9ce3",
            "final_boundary_expiry",
            "FINAL_BOUNDARY_EXPIRY_REJECTED",
        ),
        (
            "ir-s1-test-fingerprint-mismatch-37fe315ec3b65aa506c6354962212d22af18bcf2106c1c4aeebb0df0aed23a1f",
            "fingerprint_mismatch",
            "FINGERPRINT_MISMATCH_REJECTED",
        ),
        (
            "ir-s1-test-mutate-then-throw-4b6d802e5fc0e64dd633eae1edf3f24a3854ac4b160ef0660a3700df3f1609f2",
            "mutate_then_throw",
            "MUTATE_THEN_THROW_CONTAINED",
        ),
        (
            "ir-s1-test-parent-death-9113d94b2f40a32ce376e10286a0045060a13320533de3ff1328b31c4609ca26",
            "parent_death",
            "COORDINATOR_LOSS_CONTAINED",
        ),
        (
            "ir-s1-test-parent-death-after-barrier-d5d95bcaa878f206b365c43b8933b503bb6bf312445a75a82151e5ff6cf3d525",
            "parent_death_after_barrier",
            "COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED",
        ),
        (
            "ir-s1-test-parent-death-after-lease-5eeca64cd39dda2d522d3de42c98da7a1c2215014dc16192f2ac01cb0a2265ed",
            "parent_death_after_lease",
            "COORDINATOR_LOSS_AFTER_LEASE_CONTAINED",
        ),
        (
            "ir-s1-test-parent-death-before-barrier-9557b0da9127cdd6e8ae396283372955abdeb6b908ff1d89c69cb58e4e4ef37e",
            "parent_death_before_barrier",
            "COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED",
        ),
        (
            "ir-s1-test-profile-drift-c1390a13fbd72e3a06897626acde31a4d279aebaa66fd3cc909c75ccab09532b",
            "profile_drift",
            "PROFILE_DRIFT_CONTAINED",
        ),
        (
            "ir-s1-test-rule-drift-3b078807f371ddc3d2b36b595047eba30104ac0b0bf2d8aa33034f6560616ec0",
            "rule_drift",
            "RULE_DRIFT_CONTAINED",
        ),
        (
            "ir-s1-test-service-drift-bfc08b883afdef1db23692fec894455363e4219b17b58d575b8079c6011434a7",
            "service_drift",
            "SERVICE_DRIFT_CONTAINED",
        ),
        (
            "ir-s1-test-skipped-revalidation-9529c6dfcfdafa54290a98758cab9682faa1b74472d0e751dbc7f3bc5059e5d6",
            "skipped_revalidation",
            "SKIPPED_REVALIDATION_REJECTED",
        ),
        (
            "ir-s1-test-stale-lease-97846b78a6916a42c19064320d9f64a2656178f403b9962fd71bfadc6498dcf5",
            "stale_lease",
            "STALE_LEASE_REJECTED",
        ),
        (
            "ir-s1-test-stale-state-ffa67baa6fe67c18e28eb3043286d690b5cabb4f3a6cbcc9d859098ce73670ab",
            "stale_state",
            "STALE_STATE_REJECTED",
        ),
    }
    assert len(candidate_60_incomplete_state_names) == 2
    assert len(candidate_60_expected_terminals) == 15
    candidate_62_expected_containment_failures = {
        (
            "ir-s1-test-authorization-file-mismatch-"
            "fa1175a8eb808b1f97d4847b969eea64e9e689f4abfc0ee2d5872c22495c8f5c"
        ): (
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
            "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE",
        ),
        (
            "ir-s1-test-command-descriptor-mutation-"
            "c14810c52f0b8304f3378850f50a40ae1f93247041d401494faddd136649e8ef"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C",
        ),
        (
            "ir-s1-test-consumed-record-mismatch-"
            "1e3c7c9265c05eb5ce747e824bd92475ad3f1966a311df88adf1e8838e277839"
        ): (
            "CONSUMED_RECORD_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553",
        ),
        (
            "ir-s1-test-identity-manifest-mismatch-"
            "463373880f003c83b9df7ecc48e25ec206ba2aaf1b8228aeb0f58cc8d2549aad"
        ): (
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
            "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E",
        ),
        (
            "ir-s1-test-job-reconciliation-nonconvergence-"
            "88c663e6a88bfa675fcb2221b75b88c5dc6da4030320d0a3000ad8299a3e5e08"
        ): (
            "JOB_RECONCILIATION_NONCONVERGENCE",
            "TERMINATE_AND_CLEANUP",
            "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E",
        ),
        (
            "ir-s1-test-mutable-backend-replacement-000000000-"
            "6a067700ae34b098430699013210fbf1f9d98fc4b5b252b645ee194bf18f8eb8"
        ): (
            "MUTABLE_BACKEND_IDENTITY_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0",
        ),
    }
    candidate_62_terminal_without_output_state_names = {
        "ir-s1-test-cleanup-while-active-83391f181d8c92456ac10635c38c3d1a5ab5f84960690b3e08324a3cec165e64",
        "ir-s1-test-continuous-filter-drift-2a5a5ea3a02ebf5aac11494318a3f05200e4afba2b6c55b278728117d81a3892",
        "ir-s1-test-continuous-rule-drift-8c838670cdbe55cda8f1ca8ff1fbf42cf4c1c128d355fee809570a860d65216e",
        "ir-s1-test-continuous-service-drift-f63fc73880c25f83d7c57dfec3ead05171fea0291a2d4ab703a290269908209c",
        "ir-s1-test-filter-drift-cdd19a856dd4a8783ad8671b6823e117508bd14cd01f83b7aa892888013d642d",
        "ir-s1-test-parent-death-269ad5bc7b61305fd6d672847d71b3037ec8cff10cee340bdc5e1c53a1507582",
        "ir-s1-test-parent-death-after-barrier-afbbf95360e99e8450759162893e7e3ad15b7e92488669851a31f70293884ea8",
        "ir-s1-test-parent-death-after-lease-ca3a8a0c0c55abd2219cbcb67d6e6e73e976fa5cb6355b1101acf16036bad653",
        "ir-s1-test-parent-death-before-barrier-d4b861f0a833f2e0c795dbcb364e6ce0da2308b3aa397b8a1e8433c44f684038",
        "ir-s1-test-profile-drift-302d72e0269a28a9b2a77e0372d5258c14ebb39ee20c4cdd3e9076a001eb9c8a",
        "ir-s1-test-rule-drift-ddfa68dbd57e708c2c07898166ace2e7c40ec5acbb33d0dd9b171805b9444b39",
        "ir-s1-test-service-drift-e73ca3b69ebcaeef6492a8fd80acf19fecfdfb4fd3240b954b72bd4d588ce793",
    }
    assert len(candidate_62_expected_containment_failures) == 6
    assert len(candidate_62_terminal_without_output_state_names) == 12
    candidate_64_expected_containment_failures = {
        (
            "ir-s1-test-authorization-file-mismatch-"
            "2b63fc4344f4374fab1923f7f6c2c791a57897ec03f90454a33cad04b4a8047e"
        ): (
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
            "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE",
        ),
        (
            "ir-s1-test-command-descriptor-mutation-"
            "350773d6ab663cff23e91e06991ef51e200688fa089b444739f416b72787a7c5"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C",
        ),
        (
            "ir-s1-test-consumed-record-mismatch-"
            "47e53c97ae3321810fc03ae8546f57b057c30a72852ac96b7e2f5660fc174079"
        ): (
            "CONSUMED_RECORD_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553",
        ),
        (
            "ir-s1-test-identity-manifest-mismatch-"
            "760556153123c5d30803e5ae294a9ea54de4cf54b40d83c505f31fe1b568a073"
        ): (
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
            "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E",
        ),
        (
            "ir-s1-test-job-reconciliation-nonconvergence-"
            "5bc47763176609b3114550872de804ba885d5f19cde1210540fe2c5184c02d16"
        ): (
            "JOB_RECONCILIATION_NONCONVERGENCE",
            "TERMINATE_AND_CLEANUP",
            "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E",
        ),
        (
            "ir-s1-test-mutable-backend-replacement-000000000-"
            "5dab617b9870f6490324210baf85949e3a5bfdc7c15b1ee1f0a8de6ec36d3913"
        ): (
            "MUTABLE_BACKEND_IDENTITY_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0",
        ),
        (
            "ir-s1-test-unexpected-evidence-artifact-"
            "499825cad9a407f0175515b574a1f025d6d2ae39268b5a4d4d41ca474be21233"
        ): (
            "UNEXPECTED_EVIDENCE_ARTIFACT",
            "PUBLISH_INVENTORY",
            "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16",
        ),
    }
    candidate_64_terminal_without_output_state_names = {
        "ir-s1-test-parent-death-e29ee5466a62a247d27b65d03db5f9c8ba76d2aabb8bfc032281bb09c47efb94",
        "ir-s1-test-parent-death-after-barrier-bcc8848964150af5d9e51c5f62068ea9899dcf0774ce0c8a416a0fdda9edbd1e",
        "ir-s1-test-parent-death-after-lease-fb3813b6b5b43fb60b6223affc8ba01a9d0e2802570d2fdfd85d0246a145b32f",
        "ir-s1-test-parent-death-before-barrier-767c1a59a5f7b8e76f0b42560d0306acba7990f0b78b9074e0914e072c9c7b7c",
    }
    assert len(candidate_64_expected_containment_failures) == 7
    assert len(candidate_64_terminal_without_output_state_names) == 4
    candidate_65_expected_containment_failures = {
        (
            "ir-s1-test-authorization-file-mismatch-"
            "559a7df0048d16fc4dc462d27bc5143554bfbf89850906c6cefbc2c7bd75aba9"
        ): (
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
            "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE",
        ),
        (
            "ir-s1-test-command-descriptor-mutation-"
            "51bcaaa0de4502bc57d56486fe09b9d4037ee7780faefb67290deadddbe25eac"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C",
        ),
        (
            "ir-s1-test-consumed-record-mismatch-"
            "972ecf17cd94d8eae86d2de235fe5907996fba2fcaf61542240df1626b771eac"
        ): (
            "CONSUMED_RECORD_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553",
        ),
        (
            "ir-s1-test-identity-manifest-mismatch-"
            "389a61681a3b67b9c06ee761be7d77291099da4134e7af6d8209d42ec918f0ba"
        ): (
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
            "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E",
        ),
        (
            "ir-s1-test-job-reconciliation-nonconvergence-"
            "6e0aba96e3d55f64e296f77b43a579a8c48186f1b4d3838bfdec2aa0f5c83f7d"
        ): (
            "JOB_RECONCILIATION_NONCONVERGENCE",
            "TERMINATE_AND_CLEANUP",
            "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E",
        ),
        (
            "ir-s1-test-mutable-backend-replacement-000000000-"
            "366434bb7e3a676d7f2e4b62809e5130bba41b5910051d40aabe59ec2d7a9142"
        ): (
            "MUTABLE_BACKEND_IDENTITY_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0",
        ),
        (
            "ir-s1-test-unexpected-evidence-artifact-"
            "e80152e6842e48929c49cac32acc6336e29cb15ff9546751b7ae9e9b5452add7"
        ): (
            "UNEXPECTED_EVIDENCE_ARTIFACT",
            "PUBLISH_INVENTORY",
            "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16",
        ),
    }
    candidate_65_terminal_without_output_state_names = {
        "ir-s1-test-parent-death-698b966243d32b900f938a7ae468319ee9f8fd072e2542cbcdfe955f5d00626c",
        "ir-s1-test-parent-death-after-barrier-8d930d614741d6f50106c228e7a225af9caa232815eb42c3c71670a5acb45bbe",
        "ir-s1-test-parent-death-after-lease-d55d7b463a1e723eedbe4efb9ff003b5d15ba894d0634fd607c829c41546724b",
        "ir-s1-test-parent-death-before-barrier-b0d4ae8e23fb68cb94da8d86311d55c0ae494edd8ac6473e659d7925c8aa50a8",
    }
    assert len(candidate_65_expected_containment_failures) == 7
    assert len(candidate_65_terminal_without_output_state_names) == 4
    candidate_66_expected_containment_failures = {
        (
            "ir-s1-test-authorization-file-mismatch-"
            "1f78a05f42d6f3694232f8e01bf0a1769f416267c926f8fc8225c3ae3fd653cf"
        ): (
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
            "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE",
        ),
        (
            "ir-s1-test-child-identity-replay-"
            "c486294f03d69e4ea45f19582bff317fd93982745a9d337b83a09a56b82576b0"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD",
        ),
        (
            "ir-s1-test-command-descriptor-mutation-"
            "c26c8b232ee4b76b574f8c2d1ed469798c17bf1430cc6b1fa01df9afd7bdf23f"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C",
        ),
        (
            "ir-s1-test-consumed-record-mismatch-"
            "71a7fc1967fad5ee0f3a78eaecce601ff52f3d331653f0e4db59e3653f0eea05"
        ): (
            "CONSUMED_RECORD_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553",
        ),
        (
            "ir-s1-test-identity-manifest-mismatch-"
            "5be502a2dae4c46a5e3cc7f72cbc6502f96b88141913fee7b07fdfa9405ec369"
        ): (
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
            "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E",
        ),
        (
            "ir-s1-test-job-reconciliation-nonconvergence-"
            "dfe477e9f35f36658e104d353512744937ee57b06fe28b736f7b2a177be75aa3"
        ): (
            "JOB_RECONCILIATION_NONCONVERGENCE",
            "TERMINATE_AND_CLEANUP",
            "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E",
        ),
        (
            "ir-s1-test-mutable-backend-replacement-000000000-"
            "2bdbf3f79b99d7e1be1cc38f1c7bd92a2780bf94c457ca2f8cbd899cc0ae6d9e"
        ): (
            "MUTABLE_BACKEND_IDENTITY_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0",
        ),
        (
            "ir-s1-test-unexpected-evidence-artifact-"
            "6abf5b7aaceb65420833a7edc0141a17adbfb239cde9721afe6bcf4be20423f5"
        ): (
            "UNEXPECTED_EVIDENCE_ARTIFACT",
            "PUBLISH_INVENTORY",
            "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16",
        ),
    }
    candidate_66_terminal_without_output_state_names = {
        "ir-s1-test-parent-death-224c113501dae853b7827d2cc3f402648e62430e8c18ff1e9bc5e4f2cc5726b1",
        "ir-s1-test-parent-death-after-barrier-86dbd7ae14f07c9dfaf9eba87463a54350058c9e278125067b94595bd6425bcd",
        "ir-s1-test-parent-death-after-lease-7d80eb6a13e73cc1bc782bffee8eae46e000350275ee216c67d7d98b550dfda6",
        "ir-s1-test-parent-death-before-barrier-16976afdf3bfdef5d9829160fd9f78c4e1cb7f653a32c430d5410b71be2224d2",
    }
    assert len(candidate_66_expected_containment_failures) == 8
    assert len(candidate_66_terminal_without_output_state_names) == 4
    candidate_67_expected_containment_failures = {
        (
            "ir-s1-test-authorization-file-mismatch-"
            "48252fbb8b7b197ffd05d1d80592cdfcef76aca57d6ab87c72e78508975ec4dd"
        ): (
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
            "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE",
        ),
        (
            "ir-s1-test-child-identity-replay-"
            "c3e14722f6cbeaefdbd616e44ab2280ff97b4c54381ef831e30707531a3b7200"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD",
        ),
        (
            "ir-s1-test-command-descriptor-mutation-"
            "fb2b22ae10b46a0cc0d5787878c2da730eb6b0fadd336afed825b7d19285d813"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C",
        ),
        (
            "ir-s1-test-consumed-record-mismatch-"
            "5115a4d3210cae4a14479602f23f2af205334f3dfcbf648a2ecc1b32e3f1960d"
        ): (
            "CONSUMED_RECORD_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553",
        ),
        (
            "ir-s1-test-identity-manifest-mismatch-"
            "aa6f35b8c901d6a102c5be28feb7f85881e7898efb4e64fa2e590e2688c9c50a"
        ): (
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
            "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E",
        ),
        (
            "ir-s1-test-job-reconciliation-nonconvergence-"
            "19bc38f3c2d7923f3668259505e92439df6d4948ef770a38faaecd03d591853d"
        ): (
            "JOB_RECONCILIATION_NONCONVERGENCE",
            "TERMINATE_AND_CLEANUP",
            "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E",
        ),
        (
            "ir-s1-test-mutable-backend-replacement-000000000-"
            "f486be8883097212e075227ab883fc33d7328d1757f152e29a552fec50edd110"
        ): (
            "MUTABLE_BACKEND_IDENTITY_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0",
        ),
        (
            "ir-s1-test-unexpected-evidence-artifact-"
            "70c8a0e6539269d985675e18c1ba23fcd27ca5e8e4dc3f254d9973497d7f26b4"
        ): (
            "UNEXPECTED_EVIDENCE_ARTIFACT",
            "PUBLISH_INVENTORY",
            "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16",
        ),
    }
    candidate_67_terminal_without_output_state_names = {
        "ir-s1-test-parent-death-5e196539e025dd27b4d9350e64c6cded0d0dc693555b89d8bb19c16a4e0d9365",
        "ir-s1-test-parent-death-after-barrier-5a859053aa643803ec17d70572a3c40592503c7e3ca9c532626c009f1e543b21",
        "ir-s1-test-parent-death-after-lease-a313dd90dd80373ec9c37a0595d538ab9a6a840b62e86dc21b9ac7571e9ddf2b",
        "ir-s1-test-parent-death-before-barrier-fe85692c0442896959e73eb299fe72db12c4f168d275c4defd7f534e31662479",
    }
    assert len(candidate_67_expected_containment_failures) == 8
    assert len(candidate_67_terminal_without_output_state_names) == 4
    candidate_68_expected_containment_failures = {
        (
            "ir-s1-test-authorization-file-mismatch-"
            "3351748ff4889076d16da6c9b39f6615f2c1ba7aa15f0361866c871426d86df4"
        ): (
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
            "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE",
        ),
        (
            "ir-s1-test-child-identity-replay-"
            "04ee911224d047e96bc6f34f504720945acba59c6f511c27da05d36b71492628"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD",
        ),
        (
            "ir-s1-test-command-descriptor-mutation-"
            "5d403b8cd82dd8d5962220e8636390ccbc956f9ff1248de48c63a11c4cc27e30"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C",
        ),
        (
            "ir-s1-test-consumed-record-mismatch-"
            "c14f6f350fdf48244a465d6d6eab70eaef5ae11f8278c3eac56295e5ffa59cb8"
        ): (
            "CONSUMED_RECORD_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553",
        ),
        (
            "ir-s1-test-identity-manifest-mismatch-"
            "beec9a77795cbbafe89908c5f6b3be47ef26b34817e4b6e2153e087d17f9e924"
        ): (
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
            "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E",
        ),
        (
            "ir-s1-test-job-reconciliation-nonconvergence-"
            "adf7c1762afcd3e311c12c670855d170c7c3863b9270007a74320272496b90e4"
        ): (
            "JOB_RECONCILIATION_NONCONVERGENCE",
            "TERMINATE_AND_CLEANUP",
            "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E",
        ),
        (
            "ir-s1-test-mutable-backend-replacement-000000000-"
            "f45b290e88cc63f1e1434c38183ae249b3a02b750ab082ced55fe436b3790059"
        ): (
            "MUTABLE_BACKEND_IDENTITY_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0",
        ),
        (
            "ir-s1-test-unexpected-evidence-artifact-"
            "77bcd69d604aa951e23474288593e732b014cfbebf0368e4c52268d45bb5fb2f"
        ): (
            "UNEXPECTED_EVIDENCE_ARTIFACT",
            "PUBLISH_INVENTORY",
            "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16",
        ),
    }
    candidate_68_terminal_without_output_state_names = {
        "ir-s1-test-parent-death-71cc0c81b0a5772f273db3d347e0cdfbc8137d029b1c80b72ed9aeb003e9e9e2",
        "ir-s1-test-parent-death-after-barrier-a5afaaeaaf692e6666a1ee7c3947e65336529e1e5348c251c523864e6cdfc6b8",
        "ir-s1-test-parent-death-after-lease-865e67f5ebe9701fd7f33318882dbf3d4967268cee54b1188fcf6da980bc002e",
        "ir-s1-test-parent-death-before-barrier-06485f1248ec8f5160cf0c891a395ea6f31863b93a2693ec5f831823df6fe0db",
    }
    assert len(candidate_68_expected_containment_failures) == 8
    assert len(candidate_68_terminal_without_output_state_names) == 4
    candidate_69_expected_containment_failures = {
        (
            "ir-s1-test-authorization-file-mismatch-"
            "b819f210690ec57ad46001476f0123e1c8b91f55514344d74eed369a3f428572"
        ): (
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
            "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE",
        ),
        (
            "ir-s1-test-child-identity-replay-"
            "e69c40cbab4d890386b437ff58a128cc326b98464743d81ec6981aba7daba5e0"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD",
        ),
        (
            "ir-s1-test-command-descriptor-mutation-"
            "8c414b60d9f8218c43f103a611d91a44e0f9177e77cecdac668715058aea1bba"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C",
        ),
        (
            "ir-s1-test-consumed-record-mismatch-"
            "d4cca7071e71056bba5c6498871fda3f5db92bf1df18a62d481dc5d0e93d94d7"
        ): (
            "CONSUMED_RECORD_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553",
        ),
        (
            "ir-s1-test-identity-manifest-mismatch-"
            "3439172fc3a2867b6ec313e038091f0cf6c33bd599501898433b3ed02633778b"
        ): (
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
            "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E",
        ),
        (
            "ir-s1-test-job-reconciliation-nonconvergence-"
            "17a45039c8a44b51b98805f238254f045820018d169577bc9fba2432e34af0f2"
        ): (
            "JOB_RECONCILIATION_NONCONVERGENCE",
            "TERMINATE_AND_CLEANUP",
            "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E",
        ),
        (
            "ir-s1-test-mutable-backend-replacement-000000000-"
            "4287aeb9837d30a8d1f1351ecd7008ab0722ef50faac1f2cc1a58794ae00e2fb"
        ): (
            "MUTABLE_BACKEND_IDENTITY_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0",
        ),
        (
            "ir-s1-test-unexpected-evidence-artifact-"
            "f7afc5d1df9f0bbe05da933869abaa7d3d371a5bb6460a65c2b446c5bd75e559"
        ): (
            "UNEXPECTED_EVIDENCE_ARTIFACT",
            "PUBLISH_INVENTORY",
            "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16",
        ),
    }
    candidate_69_terminal_without_output_state_names = {
        "ir-s1-test-parent-death-6af046e3878e2635e458aa09c106c00ae3458ef459c1edd9105ce552843c0939",
        "ir-s1-test-parent-death-after-barrier-37e7f67f9977d527fab8a1c256f98a95ecd9bfb26f6990223016ed6613f262cc",
        "ir-s1-test-parent-death-after-lease-57f2bf193e22dad6fd14172ba6030887348c0b1048eff96161fffa8fc677dd8e",
        "ir-s1-test-parent-death-before-barrier-bba3ff4b018d7cba7f5880f47932376a9362ed9910ec62555a129328b85b60c7",
    }
    assert len(candidate_69_expected_containment_failures) == 8
    assert len(candidate_69_terminal_without_output_state_names) == 4
    candidate_70_expected_containment_failures = {
        (
            "ir-s1-test-authorization-file-mismatch-"
            "1fc2f6ca09ff3f972807eee0ad9a8b9d1a9a7a1b972ef1349105ca2447d0f71c"
        ): (
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
            "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE",
        ),
        (
            "ir-s1-test-child-identity-replay-"
            "de462111bc0f20e3d849867579200048e218731aa31c21b198500c1dbdedfc8e"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD",
        ),
        (
            "ir-s1-test-command-descriptor-mutation-"
            "f928f9b8691a3fe950eff7a71276474933a65e70dc00a27d96d0bfce87e1866c"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C",
        ),
        (
            "ir-s1-test-consumed-record-mismatch-"
            "1a8a08b00d09318e6e0cf3bbbdf00cb4c731c4797658b31d4e8ed1ee4670df8f"
        ): (
            "CONSUMED_RECORD_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553",
        ),
        (
            "ir-s1-test-identity-manifest-mismatch-"
            "d78c512bcbc10626cf9984f313748344d39b4e451f6e7750851478a30889871a"
        ): (
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
            "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E",
        ),
        (
            "ir-s1-test-job-reconciliation-nonconvergence-"
            "d7da19015fc24359dcc0b16ba665a01032ab53259de64c34a39498fd992fae16"
        ): (
            "JOB_RECONCILIATION_NONCONVERGENCE",
            "TERMINATE_AND_CLEANUP",
            "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E",
        ),
        (
            "ir-s1-test-mutable-backend-replacement-000000000-"
            "3c2e519010b523395315c912ee2a6ac82cf5a65c2642817ad78893a827e8315b"
        ): (
            "MUTABLE_BACKEND_IDENTITY_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0",
        ),
        (
            "ir-s1-test-unexpected-evidence-artifact-"
            "bbea9e7fe0de72ccf2e5dedd76ac0dbc1a3e6f49efaf2899df158f44e97b0486"
        ): (
            "UNEXPECTED_EVIDENCE_ARTIFACT",
            "PUBLISH_INVENTORY",
            "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16",
        ),
    }
    candidate_70_terminal_without_output_state_names = {
        "ir-s1-test-parent-death-495fa96d009f1850aeb3dc5892c64cc72de71aad0d7c952f928ff040c9e25410",
        "ir-s1-test-parent-death-after-barrier-adf2b1e335735360768ec02fc154f3590ff325e1c4b11e2f0b78928f2b2798cc",
        "ir-s1-test-parent-death-after-lease-c40f381eca8cd034ddff937d5f386cf33da10f23ece0000a6dafe44ea3c4e751",
        "ir-s1-test-parent-death-before-barrier-16c248d99729ca5121799ae6b32b3a676c70b1497a86af25a260a556d0b47f17",
    }
    assert len(candidate_70_expected_containment_failures) == 8
    assert len(candidate_70_terminal_without_output_state_names) == 4
    candidate_74_expected_containment_failures = {
        (
            "ir-s1-test-authorization-file-mismatch-"
            "98b40619334ede30ebc17c8b847bac0874a06a4f18635798f3a729988273f7ea"
        ): (
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
            "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE",
        ),
        (
            "ir-s1-test-child-identity-replay-"
            "4013283340227d7a150abdc3da76b3f78ec2549612457fb5f7a8e84292771a02"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD",
        ),
        (
            "ir-s1-test-command-descriptor-mutation-"
            "d6361c1d6c472506709a53e2e949b3a78f26eeac9e22962008785176e69c86a7"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C",
        ),
        (
            "ir-s1-test-consumed-record-mismatch-"
            "8fa3c7eb973e66c32350d6712d8156306a0a5487615a26b560578a33bbe4327b"
        ): (
            "CONSUMED_RECORD_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553",
        ),
        (
            "ir-s1-test-identity-manifest-mismatch-"
            "4fd01a10d1830677a0a55f13ed1f7ac341b03fc5608f18fa34bacfe7402c9c5f"
        ): (
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
            "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E",
        ),
        (
            "ir-s1-test-job-reconciliation-nonconvergence-"
            "8071371af435102a9c4ba68f64a81f35b4e139de0c84b9cb00e57c20cadaaa42"
        ): (
            "JOB_RECONCILIATION_NONCONVERGENCE",
            "TERMINATE_AND_CLEANUP",
            "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E",
        ),
        (
            "ir-s1-test-mutable-backend-replacement-000000000-"
            "83c0ef8d60a544271a718dedf663f0ddd0ba2c56f93a9564704752e4f33ae410"
        ): (
            "MUTABLE_BACKEND_IDENTITY_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0",
        ),
        (
            "ir-s1-test-unexpected-evidence-artifact-"
            "a21581094b9e1115f831847050f1cf155ff57a2fc2352f3dd759bfa644c00ac8"
        ): (
            "UNEXPECTED_EVIDENCE_ARTIFACT",
            "PUBLISH_INVENTORY",
            "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16",
        ),
    }
    candidate_74_terminal_without_output_state_names = {
        "ir-s1-test-parent-death-0417220b4efe5029565e08eae2b596ae81c7b8f814e69e0ad02192e4a01a7268",
        "ir-s1-test-parent-death-after-barrier-b167c7c5952f08d934746171720acd477b9100214f0df7a2c2b6b468b2f9ed07",
        "ir-s1-test-parent-death-after-lease-dca9c6d2578389868a487c10c91a0451b105bdf017d16df685dd5e17d9560977",
        "ir-s1-test-parent-death-before-barrier-a4d474212c91ec63c6f11f6cce9141a495397034cbb971d6c42dd48c005a3973",
    }
    assert len(candidate_74_expected_containment_failures) == 8
    assert len(candidate_74_terminal_without_output_state_names) == 4
    candidate_76_expected_containment_failures = {
        (
            "ir-s1-test-authorization-file-mismatch-"
            "cebfe8df6f238362847b60124aca0d486b5970fe99b755372c296fb910faf0ae"
        ): (
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
            "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE",
        ),
        (
            "ir-s1-test-child-identity-replay-"
            "ff06db7b0b2a6a8ebf40cce0fdb01a9f9413bfb51753d066fed2ba59c1cbb3cc"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD",
        ),
        (
            "ir-s1-test-command-descriptor-mutation-"
            "f921caef9b02d99d6ee1448c370ff886864d085a8617e893ba0b39d4505e8363"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C",
        ),
        (
            "ir-s1-test-consumed-record-mismatch-"
            "678b2dc61077f3f391f029eae23aa0079f6bc1d882fb39b7faaf074a586ddaa9"
        ): (
            "CONSUMED_RECORD_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553",
        ),
        (
            "ir-s1-test-identity-manifest-mismatch-"
            "0648f9644236579162a8c814f5510d18661c022be044926ad5d85b01a3300f51"
        ): (
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
            "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E",
        ),
        (
            "ir-s1-test-job-reconciliation-nonconvergence-"
            "64d76c8c9ecf4b989f6ce2b69e8fba61f1b7a10c3e3bbc7bbc3dc1711ebcf8c9"
        ): (
            "JOB_RECONCILIATION_NONCONVERGENCE",
            "TERMINATE_AND_CLEANUP",
            "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E",
        ),
        (
            "ir-s1-test-mutable-backend-replacement-000000000-"
            "0798f0d653e9dd1d1cd38617e3f3eddf68d35e5c891aa43fc142c2f44c2b981a"
        ): (
            "MUTABLE_BACKEND_IDENTITY_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0",
        ),
        (
            "ir-s1-test-unexpected-evidence-artifact-"
            "a8c60fbc7898ac7d8b2e84ffc774407684ae5d2fb7acb187ffacdec5c57b2c5e"
        ): (
            "UNEXPECTED_EVIDENCE_ARTIFACT",
            "PUBLISH_INVENTORY",
            "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16",
        ),
    }
    candidate_76_terminal_without_output_state_names = {
        "ir-s1-test-parent-death-1aff252fd5abcdc0066ed5dacbf8c33a96137d71974811ea13f769e328920125",
        "ir-s1-test-parent-death-after-barrier-cd2e900e297062fde556a47b5d9e264f33e523a4a1e0d376fb8214a8bc435c01",
        "ir-s1-test-parent-death-after-lease-8689fbb6ce7d10bdeba684222c3441450b96b30e7ef621c32bf0ba1ca89aa33c",
        "ir-s1-test-parent-death-before-barrier-494a86841cbb923a8eaf834d912656db814458f07593de951036ebd26fc16b91",
    }
    assert len(candidate_76_expected_containment_failures) == 8
    assert len(candidate_76_terminal_without_output_state_names) == 4
    for candidate in all_prior_namespaces:
        candidate_stat = candidate.lstat()
        assert not candidate.is_symlink()
        assert not candidate.is_junction()
        assert not getattr(candidate_stat, "st_file_attributes", 0) & 0x400
        assert stat.S_ISDIR(candidate_stat.st_mode)
        assert candidate.resolve(strict=True).parent == BOUNDARY_BASE.resolve(strict=True)
        children = sorted(candidate.iterdir())
        child_files: list[Path] = []
        child_directories: list[Path] = []
        for child in children:
            child_stat = child.lstat()
            assert not child.is_symlink()
            assert not child.is_junction()
            assert not getattr(child_stat, "st_file_attributes", 0) & 0x400
            if stat.S_ISREG(child_stat.st_mode):
                child_files.append(child)
            else:
                assert stat.S_ISDIR(child_stat.st_mode)
                child_directories.append(child)
        candidate_identities_path = candidate / "candidate-identities.json"
        if candidate_identities_path in child_files:
            candidate_identities = _read_json(candidate_identities_path)
            candidate_53_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 197_522,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_53_current_phase_sha256,
                }
            ]
            if len(candidate_53_current_phase_identities) == 1:
                assert not (candidate / "terminal.json").exists()
                failure = _read_json(candidate / "failure.json")
                assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v1"
                assert failure["status"] == "FAIL_SYNTHETIC"
                candidate_53_failure_namespaces.append(candidate)
                continue
            candidate_55_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 203_081,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_55_current_phase_sha256,
                }
            ]
            if len(candidate_55_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v1"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v6"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert (terminal["scenario"], terminal["terminal_reason"]) in {
                        (
                            "parent_death_before_barrier",
                            "COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED",
                        ),
                        ("stale_state", "STALE_STATE_REJECTED"),
                    }
                candidate_55_attempt_namespaces.append(candidate)
                continue
            candidate_56_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 206_571,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_56_current_phase_sha256,
                }
            ]
            if len(candidate_56_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v1"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v6"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert (candidate.name, terminal["scenario"], terminal["terminal_reason"]) in {
                        (
                            "ir-s1-test-mutate-then-throw-78878d24df0beb61e5d309dcbd0223b94f622f29a8a5ce6fb0c143caef499d13",
                            "mutate_then_throw",
                            "MUTATE_THEN_THROW_CONTAINED",
                        ),
                        (
                            "ir-s1-test-parent-death-before-barrier-797b826d02f22dd4319bedf1e6114573dc3977334fa6499fedfaaa1376bc337e",
                            "parent_death_before_barrier",
                            "COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED",
                        ),
                        (
                            "ir-s1-test-parent-death-after-barrier-e6d8c48a8ee81305cfb6a293596350e84a868f4c7bed80df44a802714ce1699f",
                            "parent_death_after_barrier",
                            "COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED",
                        ),
                        (
                            "ir-s1-test-stale-state-1843d58a068d7e0f55a8fd0d49ede75e915d0d954c934d169838f067dd14e149",
                            "stale_state",
                            "STALE_STATE_REJECTED",
                        ),
                    }
                candidate_56_attempt_namespaces.append(candidate)
                continue
            candidate_57_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 209_566,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_57_current_phase_sha256,
                }
            ]
            if len(candidate_57_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v1"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v6"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert (candidate.name, terminal["scenario"], terminal["terminal_reason"]) in {
                        (
                            "ir-s1-test-mutate-then-throw-5990c322762fc1369c00ec709ccf4fea41f582689877b43f6300828bdc4d30f2",
                            "mutate_then_throw",
                            "MUTATE_THEN_THROW_CONTAINED",
                        ),
                        (
                            "ir-s1-test-parent-death-before-barrier-c230852bcef45ee0a99ab050abb5a77f230a0b9a232da2435fe1d35e4a89b0f1",
                            "parent_death_before_barrier",
                            "COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED",
                        ),
                        (
                            "ir-s1-test-parent-death-after-barrier-1422f370f37631688790aea3522e144f2a9fff548c4af9ea9e6a272655bacef5",
                            "parent_death_after_barrier",
                            "COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED",
                        ),
                        (
                            "ir-s1-test-stale-state-98b2a53bec2bb9920b4c35b3c8c7b38a74d40b8fcdc7b568d646aaaaab4cc5df",
                            "stale_state",
                            "STALE_STATE_REJECTED",
                        ),
                    }
                candidate_57_attempt_namespaces.append(candidate)
                continue
            candidate_59_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 215_804,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_59_current_phase_sha256,
                }
            ]
            if len(candidate_59_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v2"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v6"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert (candidate.name, terminal["scenario"], terminal["terminal_reason"]) in {
                        (
                            "ir-s1-test-mutate-then-throw-eeb5e93934795de5a57ade4de10e99e61d63a356d2c85b3508c8a8820acedc0d",
                            "mutate_then_throw",
                            "MUTATE_THEN_THROW_CONTAINED",
                        ),
                        (
                            "ir-s1-test-parent-death-before-barrier-8ac8b62d9417024562cb669443681565dc78c4119075279047ea5f51eec5ab1a",
                            "parent_death_before_barrier",
                            "COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED",
                        ),
                        (
                            "ir-s1-test-parent-death-after-barrier-9f883f7c4f0b863baa403beee60e027e64318f2e7667a26db924ca8c8208243d",
                            "parent_death_after_barrier",
                            "COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED",
                        ),
                        (
                            "ir-s1-test-stale-state-d48ec0ce4a4e64da382443d838187fd4a4e9cbe9ac407c571bfc429ad228fea2",
                            "stale_state",
                            "STALE_STATE_REJECTED",
                        ),
                    }
                candidate_59_attempt_namespaces.append(candidate)
                continue
            candidate_60_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 217_674,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_60_current_phase_sha256,
                }
            ]
            if len(candidate_60_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                failure_present = failure_path.exists()
                terminal_present = terminal_path.exists()
                assert not (failure_present and terminal_present)
                expected_terminal_names = {item[0] for item in candidate_60_expected_terminals}
                if not failure_present and not terminal_present:
                    assert candidate.name in candidate_60_incomplete_state_names
                elif failure_present:
                    assert candidate.name not in candidate_60_incomplete_state_names
                    assert candidate.name not in expected_terminal_names
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v2"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                else:
                    assert candidate.name not in candidate_60_incomplete_state_names
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v6"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert (
                        candidate.name,
                        terminal["scenario"],
                        terminal["terminal_reason"],
                    ) in candidate_60_expected_terminals
                candidate_60_attempt_namespaces.append(candidate)
                continue
            candidate_62_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 223_526,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_62_current_phase_sha256,
                }
            ]
            if len(candidate_62_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                output_manifest_path = candidate / "rehearsal-output-manifest.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    assert not output_manifest_path.exists()
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v2"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                    assert failure["mode"] == "REHEARSE_TOOL"
                    diagnostic = failure["failure_diagnostic"]
                    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
                    if candidate.name in candidate_62_expected_containment_failures:
                        assert (
                            failure["detail"],
                            diagnostic["stage"],
                            diagnostic["exception_message_sha256"],
                        ) == candidate_62_expected_containment_failures[candidate.name]
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v7"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert output_manifest_path.exists() is (
                        candidate.name not in candidate_62_terminal_without_output_state_names
                    )
                candidate_62_attempt_namespaces.append(candidate)
                continue
            candidate_64_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 225_854,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_64_current_phase_sha256,
                }
            ]
            if len(candidate_64_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                output_manifest_path = candidate / "rehearsal-output-manifest.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    assert not output_manifest_path.exists()
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v3"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                    assert failure["mode"] == "REHEARSE_TOOL"
                    diagnostic = failure["failure_diagnostic"]
                    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
                    if candidate.name in candidate_64_expected_containment_failures:
                        assert (
                            failure["detail"],
                            diagnostic["stage"],
                            diagnostic["exception_message_sha256"],
                        ) == candidate_64_expected_containment_failures[candidate.name]
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v8"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert output_manifest_path.exists() is (
                        candidate.name not in candidate_64_terminal_without_output_state_names
                    )
                candidate_64_attempt_namespaces.append(candidate)
                continue
            candidate_65_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 230_092,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_65_current_phase_sha256,
                }
            ]
            if len(candidate_65_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                output_manifest_path = candidate / "rehearsal-output-manifest.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    assert not output_manifest_path.exists()
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v3"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                    assert failure["mode"] == "REHEARSE_TOOL"
                    diagnostic = failure["failure_diagnostic"]
                    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
                    if candidate.name in candidate_65_expected_containment_failures:
                        assert (
                            failure["detail"],
                            diagnostic["stage"],
                            diagnostic["exception_message_sha256"],
                        ) == candidate_65_expected_containment_failures[candidate.name]
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v8"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert output_manifest_path.exists() is (
                        candidate.name not in candidate_65_terminal_without_output_state_names
                    )
                candidate_65_attempt_namespaces.append(candidate)
                continue
            candidate_66_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 231_631,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_66_current_phase_sha256,
                }
            ]
            if len(candidate_66_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                output_manifest_path = candidate / "rehearsal-output-manifest.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    assert not output_manifest_path.exists()
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v3"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                    assert failure["mode"] == "REHEARSE_TOOL"
                    diagnostic = failure["failure_diagnostic"]
                    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
                    if candidate.name in candidate_66_expected_containment_failures:
                        assert (
                            failure["detail"],
                            diagnostic["stage"],
                            diagnostic["exception_message_sha256"],
                        ) == candidate_66_expected_containment_failures[candidate.name]
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v8"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert output_manifest_path.exists() is (
                        candidate.name not in candidate_66_terminal_without_output_state_names
                    )
                candidate_66_attempt_namespaces.append(candidate)
                continue
            candidate_67_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 234_958,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_67_current_phase_sha256,
                }
            ]
            if len(candidate_67_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                output_manifest_path = candidate / "rehearsal-output-manifest.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    assert not output_manifest_path.exists()
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v3"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                    assert failure["mode"] == "REHEARSE_TOOL"
                    diagnostic = failure["failure_diagnostic"]
                    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
                    if candidate.name in candidate_67_expected_containment_failures:
                        assert (
                            failure["detail"],
                            diagnostic["stage"],
                            diagnostic["exception_message_sha256"],
                        ) == candidate_67_expected_containment_failures[candidate.name]
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v8"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert output_manifest_path.exists() is (
                        candidate.name not in candidate_67_terminal_without_output_state_names
                    )
                candidate_67_attempt_namespaces.append(candidate)
                continue
            candidate_68_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 236_567,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_68_current_phase_sha256,
                }
            ]
            if len(candidate_68_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                output_manifest_path = candidate / "rehearsal-output-manifest.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    assert not output_manifest_path.exists()
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v3"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                    assert failure["mode"] == "REHEARSE_TOOL"
                    diagnostic = failure["failure_diagnostic"]
                    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
                    if candidate.name in candidate_68_expected_containment_failures:
                        assert (
                            failure["detail"],
                            diagnostic["stage"],
                            diagnostic["exception_message_sha256"],
                        ) == candidate_68_expected_containment_failures[candidate.name]
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v8"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert output_manifest_path.exists() is (
                        candidate.name not in candidate_68_terminal_without_output_state_names
                    )
                candidate_68_attempt_namespaces.append(candidate)
                continue
            candidate_69_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 237_786,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_69_current_phase_sha256,
                }
            ]
            if len(candidate_69_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                output_manifest_path = candidate / "rehearsal-output-manifest.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    assert not output_manifest_path.exists()
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v3"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                    assert failure["mode"] == "REHEARSE_TOOL"
                    diagnostic = failure["failure_diagnostic"]
                    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
                    if candidate.name in candidate_69_expected_containment_failures:
                        assert (
                            failure["detail"],
                            diagnostic["stage"],
                            diagnostic["exception_message_sha256"],
                        ) == candidate_69_expected_containment_failures[candidate.name]
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v8"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert output_manifest_path.exists() is (
                        candidate.name not in candidate_69_terminal_without_output_state_names
                    )
                candidate_69_attempt_namespaces.append(candidate)
                continue
            candidate_70_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 240_763,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_70_current_phase_sha256,
                }
            ]
            if len(candidate_70_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                output_manifest_path = candidate / "rehearsal-output-manifest.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    assert not output_manifest_path.exists()
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v3"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                    assert failure["mode"] == "REHEARSE_TOOL"
                    diagnostic = failure["failure_diagnostic"]
                    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
                    if candidate.name in candidate_70_expected_containment_failures:
                        assert (
                            failure["detail"],
                            diagnostic["stage"],
                            diagnostic["exception_message_sha256"],
                        ) == candidate_70_expected_containment_failures[candidate.name]
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v8"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert output_manifest_path.exists() is (
                        candidate.name not in candidate_70_terminal_without_output_state_names
                    )
                candidate_70_attempt_namespaces.append(candidate)
                continue
            candidate_74_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 247_704,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_74_current_phase_sha256,
                }
            ]
            if len(candidate_74_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                output_manifest_path = candidate / "rehearsal-output-manifest.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    assert not output_manifest_path.exists()
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v3"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                    assert failure["mode"] == "REHEARSE_TOOL"
                    diagnostic = failure["failure_diagnostic"]
                    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
                    if candidate.name in candidate_74_expected_containment_failures:
                        assert (
                            failure["detail"],
                            diagnostic["stage"],
                            diagnostic["exception_message_sha256"],
                        ) == candidate_74_expected_containment_failures[candidate.name]
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v8"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert output_manifest_path.exists() is (
                        candidate.name not in candidate_74_terminal_without_output_state_names
                    )
                candidate_74_attempt_namespaces.append(candidate)
                continue
            candidate_76_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 255_127,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_76_current_phase_sha256,
                }
            ]
            if len(candidate_76_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                output_manifest_path = candidate / "rehearsal-output-manifest.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    assert not output_manifest_path.exists()
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v3"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                    assert failure["mode"] == "REHEARSE_TOOL"
                    diagnostic = failure["failure_diagnostic"]
                    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
                    if candidate.name in candidate_76_expected_containment_failures:
                        assert (
                            failure["detail"],
                            diagnostic["stage"],
                            diagnostic["exception_message_sha256"],
                        ) == candidate_76_expected_containment_failures[candidate.name]
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v8"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert output_manifest_path.exists() is (
                        candidate.name not in candidate_76_terminal_without_output_state_names
                    )
                candidate_76_attempt_namespaces.append(candidate)
                continue
        if tuple(child.name for child in child_files) == preserved_failure_file_names and tuple(
            child.name for child in child_directories
        ) == ("synthetic-destination",):
            assert not list(child_directories[0].iterdir())
            stop_request = _read_json(candidate / "stop-request.json")
            stop_request_schema = stop_request["schema"]
            assert stop_request_schema in preserved_failure_namespaces
            if stop_request_schema == "mrie.ir_s1_stop_request.v1":
                assert set(stop_request) == {
                    "authorization_payload_sha256",
                    "reason",
                    "schema",
                    "slot_token",
                }
            else:
                assert set(stop_request) == {
                    "authorization_payload_sha256",
                    "failure_diagnostic",
                    "reason",
                    "schema",
                    "slot_token",
                }
                assert stop_request["failure_diagnostic"]["schema"] == (
                    "mrie.ir_s1_coordinator_failure_diagnostic.v1"
                )
            preserved_failure_namespaces[stop_request_schema].append(candidate)
            continue
        candidate_file_names = tuple(child.name for child in child_files)
        if not child_directories and candidate_file_names in {
            candidate_43_common_file_names,
            candidate_43_stale_file_names,
        }:
            stop_request = _read_json(candidate / "stop-request.json")
            assert stop_request["schema"] == "mrie.ir_s1_stop_request.v2"
            request = _read_json(candidate / "request.json")
            scenario = request["authorization"]["authorization_payload"]["scenario"]
            if candidate.name == candidate_49_failure_state_name:
                assert candidate_file_names == candidate_43_common_file_names
                assert scenario == "mutable_backend_replacement"
                candidate_49_failure_namespaces.append(candidate)
                continue
            assert (candidate_file_names == candidate_43_stale_file_names) is (
                scenario == "stale_state"
            )
            candidate_43_failure_namespaces.append(candidate)
            continue
        assert not child_directories
        for child in child_files:
            assert child.suffix == ".json"
            assert child.name == child.name.lower()
        prior_namespaces.append(candidate)
        request = _read_json(candidate / "request.json")
        payload = request["authorization"]["authorization_payload"]
        rehearsal_id = payload["authorization_id"]
        scenario = payload["scenario"]
        assert rehearsal_id.startswith("ir-s1-test-")
        assert candidate == _state_root(rehearsal_id, scenario)
        terminal_path = candidate / "terminal.json"
        if terminal_path.exists():
            terminal = _read_json(terminal_path)
            _assert_common_terminal(candidate, terminal, scenario)
            _assert_output_slot_claims(candidate, terminal)
            _assert_record_contract_and_authorization(candidate)
            if scenario == "parent_death" or scenario not in {
                case[0] for case in PARENT_DEATH_CASES
            }:
                _assert_lease_chain(candidate, scenario)
            if scenario in {case[0] for case in PARENT_DEATH_CASES}:
                fake_disposition = (
                    "NO_INSTANCES_CREATED"
                    if scenario == "parent_death_before_barrier"
                    else "EXACT_INSTANCES_REMOVED"
                )
                _assert_cleanup_evidence(
                    candidate,
                    scenario=scenario,
                    fake_disposition=fake_disposition,
                    fake_remaining=0,
                    cleanup_writer="BROKER_AFTER_COORDINATOR_LOSS",
                )
            _assert_evidence_inventory(candidate, terminal)
            output_manifest = candidate / "rehearsal-output-manifest.json"
            if output_manifest.exists():
                _assert_output_manifest(
                    candidate,
                    output_manifest.read_bytes() + b"\n",
                )
        else:
            assert scenario in BOUNDED_FAILURE_SCENARIOS
            _assert_bounded_failure(candidate, scenario, BOUNDED_FAILURE_DETAILS[scenario])
            cleanup_writer = (
                "COORDINATOR"
                if scenario == "unexpected_evidence_artifact"
                else "COORDINATOR_AFTER_FAILURE"
            )
            _assert_local_cleanup_evidence(candidate, cleanup_writer)
        for evidence_path in candidate.glob("*.json"):
            record = _read_json(evidence_path)
            for key in ("broker_pid", "coordinator_pid", "process_id"):
                if key in record:
                    _wait_for_process_exit(int(record[key]), timeout=0)

    aggregate_contracts = {
        "mrie.ir_s1_stop_request.v1": (
            596_618,
            "767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77",
        ),
        "mrie.ir_s1_stop_request.v2": (
            622_248,
            "D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8",
        ),
    }
    for stop_request_schema, (expected_bytes, expected_sha256) in aggregate_contracts.items():
        failure_namespaces = preserved_failure_namespaces[stop_request_schema]
        assert failure_namespaces
        failure_manifest = []
        for candidate in sorted(failure_namespaces):
            for evidence_path in sorted(candidate.glob("*.json")):
                evidence_bytes = evidence_path.read_bytes()
                failure_manifest.append(
                    {
                        "path": f"{candidate.name}/{evidence_path.name}",
                        "bytes": len(evidence_bytes),
                        "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                    }
                )
        failure_manifest_bytes = json.dumps(
            failure_manifest,
            separators=(",", ":"),
        ).encode("utf-8")
        assert len(failure_namespaces) == 49
        assert len(failure_manifest) == 294
        assert sum(item["bytes"] for item in failure_manifest) == expected_bytes
        assert len(failure_manifest_bytes) == 64_877
        assert hashlib.sha256(failure_manifest_bytes).hexdigest().upper() == expected_sha256

    candidate_43_manifest = []
    candidate_43_common_roots = 0
    candidate_43_stale_roots = 0
    for candidate in sorted(candidate_43_failure_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        evidence_names = tuple(path.name for path in evidence_paths)
        if evidence_names == candidate_43_common_file_names:
            candidate_43_common_roots += 1
        else:
            assert evidence_names == candidate_43_stale_file_names
            candidate_43_stale_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_43_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_43_manifest_bytes = json.dumps(
        candidate_43_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_43_failure_namespaces) == 49
    assert candidate_43_common_roots == 48
    assert candidate_43_stale_roots == 1
    assert len(candidate_43_manifest) == 491
    assert sum(item["bytes"] for item in candidate_43_manifest) == 1_640_880
    assert len(candidate_43_manifest_bytes) == 107_813
    assert hashlib.sha256(candidate_43_manifest_bytes).hexdigest().upper() == (
        "0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA"
    )

    candidate_49_manifest = []
    assert len(candidate_49_failure_namespaces) == 1
    assert candidate_49_failure_namespaces[0].name == candidate_49_failure_state_name
    for evidence_path in sorted(candidate_49_failure_namespaces[0].glob("*.json")):
        evidence_bytes = evidence_path.read_bytes()
        candidate_49_manifest.append(
            {
                "path": f"{candidate_49_failure_state_name}/{evidence_path.name}",
                "bytes": len(evidence_bytes),
                "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
            }
        )
    candidate_49_manifest_bytes = json.dumps(
        candidate_49_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_49_manifest) == 10
    assert sum(item["bytes"] for item in candidate_49_manifest) == 33_608
    assert len(candidate_49_manifest_bytes) == 2_357
    assert hashlib.sha256(candidate_49_manifest_bytes).hexdigest().upper() == (
        "D13B7EADD5B3F8713C08EE148030A26078B6CCB78C30B855BBA190B224A215C0"
    )

    candidate_53_manifest = []
    for candidate in sorted(candidate_53_failure_namespaces):
        pending_directories = [candidate]
        evidence_paths: list[Path] = []
        directory_paths: list[Path] = []
        while pending_directories:
            directory = pending_directories.pop()
            for evidence_path in sorted(directory.iterdir()):
                evidence_stat = evidence_path.lstat()
                assert not evidence_path.is_symlink()
                assert not evidence_path.is_junction()
                assert not getattr(evidence_stat, "st_file_attributes", 0) & 0x400
                if stat.S_ISDIR(evidence_stat.st_mode):
                    directory_paths.append(evidence_path)
                    pending_directories.append(evidence_path)
                else:
                    assert stat.S_ISREG(evidence_stat.st_mode)
                    evidence_paths.append(evidence_path)
        expected_directory_paths = (
            ("process-temp", "synthetic-destination")
            if candidate.name == candidate_53_parent_death_before_barrier_state_name
            else ()
        )
        assert (
            tuple(sorted(path.relative_to(candidate).as_posix() for path in directory_paths))
            == expected_directory_paths
        )
        for evidence_path in sorted(
            evidence_paths,
            key=lambda path: path.relative_to(candidate).as_posix(),
        ):
            evidence_bytes = evidence_path.read_bytes()
            relative_path = evidence_path.relative_to(candidate).as_posix()
            candidate_53_manifest.append(
                {
                    "path": f"{candidate.name}/{relative_path}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_53_manifest_bytes = json.dumps(
        candidate_53_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_53_failure_namespaces) == 49
    assert len(candidate_53_manifest) == 585
    assert sum(item["bytes"] for item in candidate_53_manifest) == 1_675_458
    assert len(candidate_53_manifest_bytes) == 127_850
    assert hashlib.sha256(candidate_53_manifest_bytes).hexdigest().upper() == (
        "66674DA1D7FCE607B23CF09BC13854D4D730B17016AAFA61B4EECF4EAAE4F0EB"
    )

    candidate_55_manifest = []
    candidate_55_failure_roots = 0
    candidate_55_terminal_roots = 0
    for candidate in sorted(candidate_55_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_path = candidate / "failure.json"
        terminal_path = candidate / "terminal.json"
        assert failure_path.exists() is not terminal_path.exists()
        if failure_path.exists():
            candidate_55_failure_roots += 1
        else:
            candidate_55_terminal_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_55_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_55_manifest_bytes = json.dumps(
        candidate_55_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_55_attempt_namespaces) == 49
    assert candidate_55_failure_roots == 47
    assert candidate_55_terminal_roots == 2
    assert len(candidate_55_manifest) == 727
    assert sum(item["bytes"] for item in candidate_55_manifest) == 2_686_709
    assert len(candidate_55_manifest_bytes) == 159_457
    assert hashlib.sha256(candidate_55_manifest_bytes).hexdigest().upper() == (
        "63CDB8D4166C3AFEB6C8F2ADB308A017BC88789F9BF183C66780A92FD4062736"
    )

    candidate_56_manifest = []
    candidate_56_failure_roots = 0
    candidate_56_terminal_roots = 0
    for candidate in sorted(candidate_56_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_path = candidate / "failure.json"
        terminal_path = candidate / "terminal.json"
        assert failure_path.exists() is not terminal_path.exists()
        if failure_path.exists():
            candidate_56_failure_roots += 1
        else:
            candidate_56_terminal_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_56_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_56_manifest_bytes = json.dumps(
        candidate_56_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_56_attempt_namespaces) == 49
    assert candidate_56_failure_roots == 45
    assert candidate_56_terminal_roots == 4
    assert len(candidate_56_manifest) == 909
    assert sum(item["bytes"] for item in candidate_56_manifest) == 3_528_563
    assert len(candidate_56_manifest_bytes) == 200_080
    assert hashlib.sha256(candidate_56_manifest_bytes).hexdigest().upper() == (
        "7E9898D97116E4E110B2D74C8799518C5A07B501E09740FF8247F4D79D6F6F4F"
    )

    candidate_57_manifest = []
    candidate_57_failure_roots = 0
    candidate_57_terminal_roots = 0
    for candidate in sorted(candidate_57_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_path = candidate / "failure.json"
        terminal_path = candidate / "terminal.json"
        assert failure_path.exists() is not terminal_path.exists()
        if failure_path.exists():
            candidate_57_failure_roots += 1
        else:
            candidate_57_terminal_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_57_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_57_manifest_bytes = json.dumps(
        candidate_57_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_57_attempt_namespaces) == 49
    assert candidate_57_failure_roots == 45
    assert candidate_57_terminal_roots == 4
    assert len(candidate_57_manifest) == 1_165
    assert sum(item["bytes"] for item in candidate_57_manifest) == 4_200_161
    assert len(candidate_57_manifest_bytes) == 257_582
    assert hashlib.sha256(candidate_57_manifest_bytes).hexdigest().upper() == (
        "D1D29BC748653266264D4FF22DBCD6C4B909CC18C46F41E4BABD99825BBC0312"
    )

    candidate_59_manifest = []
    candidate_59_failure_roots = 0
    candidate_59_terminal_roots = 0
    for candidate in sorted(candidate_59_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_path = candidate / "failure.json"
        terminal_path = candidate / "terminal.json"
        assert failure_path.exists() is not terminal_path.exists()
        if failure_path.exists():
            candidate_59_failure_roots += 1
        else:
            candidate_59_terminal_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_59_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_59_manifest_bytes = json.dumps(
        candidate_59_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_59_attempt_namespaces) == 49
    assert candidate_59_failure_roots == 45
    assert candidate_59_terminal_roots == 4
    assert len(candidate_59_manifest) == 1_185
    assert sum(item["bytes"] for item in candidate_59_manifest) == 4_242_876
    assert len(candidate_59_manifest_bytes) == 262_030
    assert hashlib.sha256(candidate_59_manifest_bytes).hexdigest().upper() == (
        "6D59103C8624724B9A57BE9A94C9715685CDF01DE4C7430E5FC09DB63F751C0D"
    )

    candidate_60_manifest = []
    candidate_60_failure_roots = 0
    candidate_60_terminal_roots = 0
    candidate_60_incomplete_roots = 0
    for candidate in sorted(candidate_60_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        assert not (failure_present and terminal_present)
        if failure_present:
            candidate_60_failure_roots += 1
        elif terminal_present:
            candidate_60_terminal_roots += 1
        else:
            assert candidate.name in candidate_60_incomplete_state_names
            candidate_60_incomplete_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_60_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_60_manifest_bytes = json.dumps(
        candidate_60_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_60_attempt_namespaces) == 49
    assert candidate_60_failure_roots == 32
    assert candidate_60_terminal_roots == 15
    assert candidate_60_incomplete_roots == 2
    assert len(candidate_60_manifest) == 1_233
    assert sum(item["bytes"] for item in candidate_60_manifest) == 4_436_611
    assert len(candidate_60_manifest_bytes) == 273_022
    assert hashlib.sha256(candidate_60_manifest_bytes).hexdigest().upper() == (
        "21B910FDC05FDD5611D139AEEB861D3978500461FF058B9A2B4B1098FB0F9A2D"
    )

    candidate_62_manifest = []
    candidate_62_failure_roots = 0
    candidate_62_terminal_roots = 0
    candidate_62_terminal_output_present_roots = 0
    candidate_62_terminal_output_absent_roots = 0
    candidate_62_expected_containment_roots = 0
    for candidate in sorted(candidate_62_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        output_present = (candidate / "rehearsal-output-manifest.json").exists()
        assert failure_present is not terminal_present
        if failure_present:
            assert not output_present
            candidate_62_failure_roots += 1
            if candidate.name in candidate_62_expected_containment_failures:
                candidate_62_expected_containment_roots += 1
        else:
            candidate_62_terminal_roots += 1
            if output_present:
                candidate_62_terminal_output_present_roots += 1
            else:
                candidate_62_terminal_output_absent_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_62_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_62_manifest_bytes = json.dumps(
        candidate_62_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_62_attempt_namespaces) == 48
    assert candidate_62_failure_roots == 19
    assert candidate_62_terminal_roots == 29
    assert candidate_62_terminal_output_present_roots == 17
    assert candidate_62_terminal_output_absent_roots == 12
    assert candidate_62_expected_containment_roots == 6
    assert len(candidate_62_manifest) == 1_318
    assert sum(item["bytes"] for item in candidate_62_manifest) == 5_353_375
    assert len(candidate_62_manifest_bytes) == 293_138
    assert hashlib.sha256(candidate_62_manifest_bytes).hexdigest().upper() == (
        "1DFB0E5191B70F2F05ACBD47C97DC0759A5C230DDF1055140654B4C5182A98FA"
    )

    candidate_64_manifest = []
    candidate_64_failure_roots = 0
    candidate_64_terminal_roots = 0
    candidate_64_terminal_output_present_roots = 0
    candidate_64_terminal_output_absent_roots = 0
    candidate_64_expected_containment_roots = 0
    for candidate in sorted(candidate_64_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        output_present = (candidate / "rehearsal-output-manifest.json").exists()
        assert failure_present is not terminal_present
        if failure_present:
            assert not output_present
            candidate_64_failure_roots += 1
            if candidate.name in candidate_64_expected_containment_failures:
                candidate_64_expected_containment_roots += 1
        else:
            candidate_64_terminal_roots += 1
            if output_present:
                candidate_64_terminal_output_present_roots += 1
            else:
                candidate_64_terminal_output_absent_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_64_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_64_manifest_bytes = json.dumps(
        candidate_64_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_64_attempt_namespaces) == 48
    assert candidate_64_failure_roots == 18
    assert candidate_64_terminal_roots == 30
    assert candidate_64_terminal_output_present_roots == 26
    assert candidate_64_terminal_output_absent_roots == 4
    assert candidate_64_expected_containment_roots == 7
    assert len(candidate_64_manifest) == 1_284
    assert sum(item["bytes"] for item in candidate_64_manifest) == 4_680_274
    assert len(candidate_64_manifest_bytes) == 284_549
    assert hashlib.sha256(candidate_64_manifest_bytes).hexdigest().upper() == (
        "F74FB67E039B928B57FAE62EABC06F8FC403138CB770B3B20208228C4130DD0F"
    )

    candidate_65_manifest = []
    candidate_65_failure_roots = 0
    candidate_65_terminal_roots = 0
    candidate_65_terminal_output_present_roots = 0
    candidate_65_terminal_output_absent_roots = 0
    candidate_65_expected_containment_roots = 0
    for candidate in sorted(candidate_65_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        output_present = (candidate / "rehearsal-output-manifest.json").exists()
        assert failure_present is not terminal_present
        if failure_present:
            assert not output_present
            candidate_65_failure_roots += 1
            if candidate.name in candidate_65_expected_containment_failures:
                candidate_65_expected_containment_roots += 1
        else:
            candidate_65_terminal_roots += 1
            if output_present:
                candidate_65_terminal_output_present_roots += 1
            else:
                candidate_65_terminal_output_absent_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_65_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_65_manifest_bytes = json.dumps(
        candidate_65_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_65_attempt_namespaces) == 48
    assert candidate_65_failure_roots == 12
    assert candidate_65_terminal_roots == 36
    assert candidate_65_terminal_output_present_roots == 32
    assert candidate_65_terminal_output_absent_roots == 4
    assert candidate_65_expected_containment_roots == 7
    assert len(candidate_65_manifest) == 1_345
    assert sum(item["bytes"] for item in candidate_65_manifest) == 4_826_860
    assert len(candidate_65_manifest_bytes) == 297_613
    assert hashlib.sha256(candidate_65_manifest_bytes).hexdigest().upper() == (
        "CB999660100026E5702B72B289CA728E831A10B8D47B6D48D0FDAB9417AF6F9D"
    )

    candidate_66_manifest = []
    candidate_66_failure_roots = 0
    candidate_66_terminal_roots = 0
    candidate_66_terminal_output_present_roots = 0
    candidate_66_terminal_output_absent_roots = 0
    candidate_66_expected_containment_roots = 0
    for candidate in sorted(candidate_66_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        output_present = (candidate / "rehearsal-output-manifest.json").exists()
        assert failure_present is not terminal_present
        if failure_present:
            assert not output_present
            candidate_66_failure_roots += 1
            if candidate.name in candidate_66_expected_containment_failures:
                candidate_66_expected_containment_roots += 1
        else:
            candidate_66_terminal_roots += 1
            if output_present:
                candidate_66_terminal_output_present_roots += 1
            else:
                candidate_66_terminal_output_absent_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_66_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_66_manifest_bytes = json.dumps(
        candidate_66_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_66_attempt_namespaces) == 48
    assert candidate_66_failure_roots == 9
    assert candidate_66_terminal_roots == 39
    assert candidate_66_terminal_output_present_roots == 35
    assert candidate_66_terminal_output_absent_roots == 4
    assert candidate_66_expected_containment_roots == 8
    assert len(candidate_66_manifest) == 1_358
    assert sum(item["bytes"] for item in candidate_66_manifest) == 4_885_180
    assert len(candidate_66_manifest_bytes) == 300_643
    assert hashlib.sha256(candidate_66_manifest_bytes).hexdigest().upper() == (
        "5CB63A1968AF956E801E4DA7BDB93EE016FAF8B77CE25223D12AD598B39C97DB"
    )

    candidate_67_manifest = []
    candidate_67_failure_roots = 0
    candidate_67_terminal_roots = 0
    candidate_67_terminal_output_present_roots = 0
    candidate_67_terminal_output_absent_roots = 0
    candidate_67_expected_containment_roots = 0
    for candidate in sorted(candidate_67_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        output_present = (candidate / "rehearsal-output-manifest.json").exists()
        assert failure_present is not terminal_present
        if failure_present:
            assert not output_present
            candidate_67_failure_roots += 1
            if candidate.name in candidate_67_expected_containment_failures:
                candidate_67_expected_containment_roots += 1
        else:
            candidate_67_terminal_roots += 1
            if output_present:
                candidate_67_terminal_output_present_roots += 1
            else:
                candidate_67_terminal_output_absent_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_67_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_67_manifest_bytes = json.dumps(
        candidate_67_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_67_attempt_namespaces) == 48
    assert candidate_67_failure_roots == 8
    assert candidate_67_terminal_roots == 40
    assert candidate_67_terminal_output_present_roots == 36
    assert candidate_67_terminal_output_absent_roots == 4
    assert candidate_67_expected_containment_roots == 8
    assert len(candidate_67_manifest) == 1_361
    assert sum(item["bytes"] for item in candidate_67_manifest) == 4_909_771
    assert len(candidate_67_manifest_bytes) == 301_341
    assert hashlib.sha256(candidate_67_manifest_bytes).hexdigest().upper() == (
        "6AC307AFD6D5E4FEB4F8AC7F4ED37B1576CC573C5718A1A23FDAFDD623F97755"
    )

    candidate_68_manifest = []
    candidate_68_failure_roots = 0
    candidate_68_terminal_roots = 0
    candidate_68_terminal_output_present_roots = 0
    candidate_68_terminal_output_absent_roots = 0
    candidate_68_expected_containment_roots = 0
    for candidate in sorted(candidate_68_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        output_present = (candidate / "rehearsal-output-manifest.json").exists()
        assert failure_present is not terminal_present
        if failure_present:
            assert not output_present
            candidate_68_failure_roots += 1
            if candidate.name in candidate_68_expected_containment_failures:
                candidate_68_expected_containment_roots += 1
        else:
            candidate_68_terminal_roots += 1
            if output_present:
                candidate_68_terminal_output_present_roots += 1
            else:
                candidate_68_terminal_output_absent_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_68_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_68_manifest_bytes = json.dumps(
        candidate_68_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_68_attempt_namespaces) == 48
    assert candidate_68_failure_roots == 8
    assert candidate_68_terminal_roots == 40
    assert candidate_68_terminal_output_present_roots == 36
    assert candidate_68_terminal_output_absent_roots == 4
    assert candidate_68_expected_containment_roots == 8
    assert len(candidate_68_manifest) == 1_360
    assert sum(item["bytes"] for item in candidate_68_manifest) == 4_908_070
    assert len(candidate_68_manifest_bytes) == 301_105
    assert hashlib.sha256(candidate_68_manifest_bytes).hexdigest().upper() == (
        "71F7EEED716BDE4BEAA76E39F2273947C1F446354CCB300896429B574AEDA9E8"
    )

    candidate_69_manifest = []
    candidate_69_failure_roots = 0
    candidate_69_terminal_roots = 0
    candidate_69_terminal_output_present_roots = 0
    candidate_69_terminal_output_absent_roots = 0
    candidate_69_expected_containment_roots = 0
    for candidate in sorted(candidate_69_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        output_present = (candidate / "rehearsal-output-manifest.json").exists()
        assert failure_present is not terminal_present
        if failure_present:
            assert not output_present
            candidate_69_failure_roots += 1
            if candidate.name in candidate_69_expected_containment_failures:
                candidate_69_expected_containment_roots += 1
        else:
            candidate_69_terminal_roots += 1
            if output_present:
                candidate_69_terminal_output_present_roots += 1
            else:
                candidate_69_terminal_output_absent_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_69_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_69_manifest_bytes = json.dumps(
        candidate_69_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_69_attempt_namespaces) == 48
    assert candidate_69_failure_roots == 8
    assert candidate_69_terminal_roots == 40
    assert candidate_69_terminal_output_present_roots == 36
    assert candidate_69_terminal_output_absent_roots == 4
    assert candidate_69_expected_containment_roots == 8
    assert len(candidate_69_manifest) == 1_361
    assert sum(item["bytes"] for item in candidate_69_manifest) == 4_909_751
    assert len(candidate_69_manifest_bytes) == 301_341
    assert hashlib.sha256(candidate_69_manifest_bytes).hexdigest().upper() == (
        "F80613D273358CBCB00393033A8525B47A6D4048002EA0684FD995B88491DDCC"
    )

    candidate_70_manifest = []
    candidate_70_failure_roots = 0
    candidate_70_terminal_roots = 0
    candidate_70_terminal_output_present_roots = 0
    candidate_70_terminal_output_absent_roots = 0
    candidate_70_expected_containment_roots = 0
    for candidate in sorted(candidate_70_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        output_present = (candidate / "rehearsal-output-manifest.json").exists()
        assert failure_present is not terminal_present
        if failure_present:
            assert not output_present
            candidate_70_failure_roots += 1
            if candidate.name in candidate_70_expected_containment_failures:
                candidate_70_expected_containment_roots += 1
        else:
            candidate_70_terminal_roots += 1
            if output_present:
                candidate_70_terminal_output_present_roots += 1
            else:
                candidate_70_terminal_output_absent_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_70_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_70_manifest_bytes = json.dumps(
        candidate_70_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_70_attempt_namespaces) == 48
    assert candidate_70_failure_roots == 8
    assert candidate_70_terminal_roots == 40
    assert candidate_70_terminal_output_present_roots == 36
    assert candidate_70_terminal_output_absent_roots == 4
    assert candidate_70_expected_containment_roots == 8
    assert len(candidate_70_manifest) == 1_361
    assert sum(item["bytes"] for item in candidate_70_manifest) == 4_909_780
    assert len(candidate_70_manifest_bytes) == 301_341
    assert hashlib.sha256(candidate_70_manifest_bytes).hexdigest().upper() == (
        "B62B5DE5F47CF17566982DD061247AE45BAC1BCFDDB504CD4417C894F8225EA8"
    )

    candidate_74_manifest = []
    candidate_74_failure_roots = 0
    candidate_74_terminal_roots = 0
    candidate_74_terminal_output_present_roots = 0
    candidate_74_terminal_output_absent_roots = 0
    candidate_74_expected_containment_roots = 0
    for candidate in sorted(candidate_74_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        output_present = (candidate / "rehearsal-output-manifest.json").exists()
        assert failure_present is not terminal_present
        if failure_present:
            assert not output_present
            candidate_74_failure_roots += 1
            if candidate.name in candidate_74_expected_containment_failures:
                candidate_74_expected_containment_roots += 1
        else:
            candidate_74_terminal_roots += 1
            if output_present:
                candidate_74_terminal_output_present_roots += 1
            else:
                candidate_74_terminal_output_absent_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_74_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_74_manifest_bytes = json.dumps(
        candidate_74_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_74_attempt_namespaces) == 48
    assert candidate_74_failure_roots == 8
    assert candidate_74_terminal_roots == 40
    assert candidate_74_terminal_output_present_roots == 36
    assert candidate_74_terminal_output_absent_roots == 4
    assert candidate_74_expected_containment_roots == 8
    assert len(candidate_74_manifest) == 1_361
    assert sum(item["bytes"] for item in candidate_74_manifest) == 4_908_608
    assert len(candidate_74_manifest_bytes) == 301_341
    assert hashlib.sha256(candidate_74_manifest_bytes).hexdigest().upper() == (
        "8E62E70AB01E17A83738A65D45FE195EC4F6D57E57425FAF3A2A579DAA25D443"
    )

    candidate_76_manifest = []
    candidate_76_failure_roots = 0
    candidate_76_terminal_roots = 0
    candidate_76_terminal_output_present_roots = 0
    candidate_76_terminal_output_absent_roots = 0
    candidate_76_expected_containment_roots = 0
    for candidate in sorted(candidate_76_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        output_present = (candidate / "rehearsal-output-manifest.json").exists()
        assert failure_present is not terminal_present
        if failure_present:
            assert not output_present
            candidate_76_failure_roots += 1
            if candidate.name in candidate_76_expected_containment_failures:
                candidate_76_expected_containment_roots += 1
        else:
            candidate_76_terminal_roots += 1
            if output_present:
                candidate_76_terminal_output_present_roots += 1
            else:
                candidate_76_terminal_output_absent_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_76_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_76_manifest_bytes = json.dumps(
        candidate_76_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_76_attempt_namespaces) == 48
    assert candidate_76_failure_roots == 8
    assert candidate_76_terminal_roots == 40
    assert candidate_76_terminal_output_present_roots == 36
    assert candidate_76_terminal_output_absent_roots == 4
    assert candidate_76_expected_containment_roots == 8
    assert len(candidate_76_manifest) == 1_361
    assert sum(item["bytes"] for item in candidate_76_manifest) == 4_909_897
    assert len(candidate_76_manifest_bytes) == 301_341
    assert hashlib.sha256(candidate_76_manifest_bytes).hexdigest().upper() == (
        "6072E8874AD1D5948984EA205304EEF61936136431CBA739DC48CB214DE7E95B"
    )

    assert (
        len(preserved_failure_namespaces["mrie.ir_s1_stop_request.v1"])
        + len(preserved_failure_namespaces["mrie.ir_s1_stop_request.v2"])
        + len(candidate_43_failure_namespaces)
        + len(candidate_49_failure_namespaces)
        + len(candidate_53_failure_namespaces)
        + len(candidate_55_attempt_namespaces)
        + len(candidate_56_attempt_namespaces)
        + len(candidate_57_attempt_namespaces)
        + len(candidate_59_attempt_namespaces)
        + len(candidate_60_attempt_namespaces)
        + len(candidate_62_attempt_namespaces)
        + len(candidate_64_attempt_namespaces)
        + len(candidate_65_attempt_namespaces)
        + len(candidate_66_attempt_namespaces)
        + len(candidate_67_attempt_namespaces)
        + len(candidate_68_attempt_namespaces)
        + len(candidate_69_attempt_namespaces)
        + len(candidate_70_attempt_namespaces)
        + len(candidate_74_attempt_namespaces)
        + len(candidate_76_attempt_namespaces)
        == 922
    )
    assert (
        294
        + 294
        + len(candidate_43_manifest)
        + len(candidate_49_manifest)
        + len(candidate_53_manifest)
        + len(candidate_55_manifest)
        + len(candidate_56_manifest)
        + len(candidate_57_manifest)
        + len(candidate_59_manifest)
        + len(candidate_60_manifest)
        + len(candidate_62_manifest)
        + len(candidate_64_manifest)
        + len(candidate_65_manifest)
        + len(candidate_66_manifest)
        + len(candidate_67_manifest)
        + len(candidate_68_manifest)
        + len(candidate_69_manifest)
        + len(candidate_70_manifest)
        + len(candidate_74_manifest)
        + len(candidate_76_manifest)
        == 20_363
    )
    assert (
        596_618
        + 622_248
        + sum(item["bytes"] for item in candidate_43_manifest)
        + sum(item["bytes"] for item in candidate_49_manifest)
        + sum(item["bytes"] for item in candidate_53_manifest)
        + sum(item["bytes"] for item in candidate_55_manifest)
        + sum(item["bytes"] for item in candidate_56_manifest)
        + sum(item["bytes"] for item in candidate_57_manifest)
        + sum(item["bytes"] for item in candidate_59_manifest)
        + sum(item["bytes"] for item in candidate_60_manifest)
        + sum(item["bytes"] for item in candidate_62_manifest)
        + sum(item["bytes"] for item in candidate_64_manifest)
        + sum(item["bytes"] for item in candidate_65_manifest)
        + sum(item["bytes"] for item in candidate_66_manifest)
        + sum(item["bytes"] for item in candidate_67_manifest)
        + sum(item["bytes"] for item in candidate_68_manifest)
        + sum(item["bytes"] for item in candidate_69_manifest)
        + sum(item["bytes"] for item in candidate_70_manifest)
        + sum(item["bytes"] for item in candidate_74_manifest)
        + sum(item["bytes"] for item in candidate_76_manifest)
        == 72_865_298
    )

    for candidate in prior_namespaces:
        for child in sorted(candidate.iterdir()):
            child.unlink()
        candidate.rmdir()
    yield"""
    if len(expected_fixture_source.encode("utf-8")) != 125864:
        return False
    try:
        expected_fixture_tree = ast.parse(expected_fixture_source)
    except SyntaxError:
        return False
    if len(expected_fixture_tree.body) != 1:
        return False
    expected_fixture = expected_fixture_tree.body[0]
    if not isinstance(expected_fixture, ast.FunctionDef):
        return False
    if ast.dump(fixture_definitions[0]) != ast.dump(expected_fixture):
        return False
    for node in tree.body:
        if not isinstance(node, ast.FunctionDef):
            continue
        definition_time_nodes = [
            *node.decorator_list,
            *node.args.defaults,
            *(default for default in node.args.kw_defaults if default is not None),
        ]
        for surface in definition_time_nodes:
            if (
                any(
                    isinstance(candidate, ast.Name) and candidate.id == "pytest"
                    for candidate in ast.walk(surface)
                )
                and surface not in node.decorator_list
            ):
                return False
    if any(
        isinstance(node, ast.Name)
        and node.id == "pytest"
        and isinstance(node.ctx, (ast.Store, ast.Del))
        for node in ast.walk(tree)
    ):
        return False
    if any(
        isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        and node.name == "pytest"
        for node in ast.walk(tree)
    ):
        return False
    if any(isinstance(node, ast.arg) and node.arg == "pytest" for node in ast.walk(tree)):
        return False

    parents = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
    pytest_load_paths: list[str] = []
    for node in ast.walk(tree):
        if not (
            isinstance(node, ast.Name) and node.id == "pytest" and isinstance(node.ctx, ast.Load)
        ):
            continue
        current: ast.AST = node
        attributes: list[str] = []
        while isinstance(parents.get(current), ast.Attribute) and parents[current].value is current:
            current = parents[current]
            attributes.append(current.attr)
        if not attributes:
            return False
        pytest_load_paths.append("pytest." + ".".join(attributes))
    if sorted(pytest_load_paths) != sorted(
        [
            "pytest.fixture",
            "pytest.mark.parametrize",
            "pytest.mark.parametrize",
            "pytest.mark.parametrize",
            "pytest.raises",
            "pytest.raises",
        ]
    ):
        return False
    if any(isinstance(node, ast.Constant) and node.value == "pytest" for node in ast.walk(tree)):
        return False
    if any(isinstance(node, ast.Name) and node.id == "__import__" for node in ast.walk(tree)):
        return False
    if any(
        isinstance(node, ast.Name)
        and node.id in {"globals", "locals", "vars", "eval", "exec", "compile"}
        for node in ast.walk(tree)
    ):
        return False
    if any(
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in {"setattr", "delattr"}
        for node in ast.walk(tree)
    ):
        return False
    if any(
        isinstance(node, ast.Attribute)
        and node.attr
        in {
            "__code__",
            "__defaults__",
            "__kwdefaults__",
            "__dict__",
            "__globals__",
            "__setattr__",
            "__delattr__",
        }
        for node in ast.walk(tree)
    ):
        return False

    def is_rooted_at_pytest(node: ast.AST) -> bool:
        while isinstance(node, (ast.Attribute, ast.Subscript)):
            node = node.value
        return isinstance(node, ast.Name) and node.id == "pytest"

    for node in ast.walk(tree):
        if (
            isinstance(node, (ast.Attribute, ast.Subscript))
            and isinstance(node.ctx, (ast.Store, ast.Del))
            and is_rooted_at_pytest(node)
        ):
            return False
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id in {"setattr", "delattr"}
            and node.args
            and is_rooted_at_pytest(node.args[0])
        ):
            return False
    for statement in ast.walk(tree):
        if isinstance(statement, (ast.Assign, ast.AnnAssign, ast.AugAssign)) and any(
            isinstance(node, ast.Name) and node.id == "pytest" for node in ast.walk(statement)
        ):
            return False
    named_definitions = [
        node
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == target_name
    ]
    if len(named_definitions) != 1:
        return False
    target_rebindings = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Name)
        and node.id == target_name
        and isinstance(node.ctx, (ast.Store, ast.Del))
    ]
    if target_rebindings:
        return False
    if any(isinstance(node, ast.Name) and node.id == target_name for node in ast.walk(tree)):
        return False
    if any(isinstance(node, ast.Constant) and node.value == target_name for node in ast.walk(tree)):
        return False
    if any(isinstance(node, ast.Attribute) and node.attr == target_name for node in ast.walk(tree)):
        return False
    function = named_definitions[0]
    if not isinstance(function, ast.FunctionDef):
        return False
    expected_function = ast.parse(
        """
@pytest.mark.parametrize(
    ("scenario", "wait_marker", "terminal_reason"),
    PARENT_DEATH_CASES,
    ids=[case[0] for case in PARENT_DEATH_CASES],
)
def test_parent_death_terminates_job_then_cleans_exact_fake_state(
    scenario: str,
    wait_marker: str,
    terminal_reason: str,
) -> None:
    rehearsal_id = f"ir-s1-test-{scenario.replace('_', '-')}"
    state_root = _state_root(rehearsal_id, scenario)
    process = subprocess.Popen(
        _coordinator_command(rehearsal_id, scenario),
        cwd=ROOT,
        env=_minimal_environment(),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        _wait_for_path(state_root / wait_marker)
        broker_started = _read_json(state_root / "broker-started.json")
        process.kill()
        stdout, _ = process.communicate(timeout=5)
        assert process.returncode != 0
        assert stdout == b""
        _wait_for_path(state_root / "terminal.json", timeout=15)
        terminal = _read_json(state_root / "terminal.json")
        _assert_common_terminal(state_root, terminal, scenario)
        _assert_output_slot_claims(state_root, terminal)
        _assert_record_contract_and_authorization(state_root)
        _assert_evidence_inventory(state_root, terminal)
        assert not (state_root / "rehearsal-output-manifest.json").exists()
        assert terminal["coordinator_loss_detected"] is True
        assert terminal["terminal_reason"] == terminal_reason
        fake_disposition = (
            "NO_INSTANCES_CREATED"
            if scenario == "parent_death_before_barrier"
            else "EXACT_INSTANCES_REMOVED"
        )
        _assert_cleanup_evidence(
            state_root,
            scenario=scenario,
            fake_disposition=fake_disposition,
            fake_remaining=0,
            cleanup_writer="BROKER_AFTER_COORDINATOR_LOSS",
        )
        assert terminal["job_terminated"] is True

        barrier_exists = scenario != "parent_death_before_barrier"
        lease_exists = scenario in {"parent_death_after_lease", "parent_death"}
        consumed_exists = scenario == "parent_death"
        assert (state_root / "barrier-ready.json").exists() is barrier_exists
        assert (state_root / "start-lease-0001.json").exists() is lease_exists
        assert (state_root / "lease-consumed-0001.json").exists() is consumed_exists
        assert (state_root / "child-running-0001.json").exists() is consumed_exists
        assert terminal["barrier_ready_observed"] is barrier_exists
        assert terminal["suspended_assignment_verified"] is lease_exists
        assert terminal["start_lease_validated"] is consumed_exists

        _wait_for_process_exit(int(broker_started["broker_pid"]))
        _assert_recorded_processes_exited(state_root)
    finally:
        try:
            try:
                if process.poll() is None:
                    process.kill()
            finally:
                process.wait(timeout=5)
        finally:
            try:
                if process.stdout is not None:
                    process.stdout.close()
            finally:
                if process.stderr is not None:
                    process.stderr.close()
"""
    ).body[0]
    if not isinstance(expected_function, ast.FunctionDef):
        return False
    if [ast.dump(node) for node in function.decorator_list] != [
        ast.dump(node) for node in expected_function.decorator_list
    ]:
        return False
    if ast.dump(function.args) != ast.dump(expected_function.args):
        return False
    if ast.dump(function.returns) != ast.dump(expected_function.returns):
        return False
    if function.type_comment != expected_function.type_comment:
        return False
    if [ast.dump(node) for node in getattr(function, "type_params", [])] != [
        ast.dump(node) for node in getattr(expected_function, "type_params", [])
    ]:
        return False
    expected_cases = ast.parse(
        """
PARENT_DEATH_CASES = (
    (
        "parent_death_before_barrier",
        "broker-started.json",
        "COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED",
    ),
    (
        "parent_death_after_barrier",
        "barrier-ready.json",
        "COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED",
    ),
    (
        "parent_death_after_lease",
        "start-lease-0001.json",
        "COORDINATOR_LOSS_AFTER_LEASE_CONTAINED",
    ),
    (
        "parent_death",
        "child-running-0001.json",
        "COORDINATOR_LOSS_CONTAINED",
    ),
)
"""
    ).body[0]
    if not isinstance(expected_cases, ast.Assign):
        return False
    case_assignments = [
        node
        for node in tree.body
        if isinstance(node, ast.Assign)
        and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id == "PARENT_DEATH_CASES"
    ]
    case_stores = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Name)
        and node.id == "PARENT_DEATH_CASES"
        and isinstance(node.ctx, (ast.Store, ast.Del))
    ]
    if len(case_assignments) != 1 or len(case_stores) != 1:
        return False
    if ast.dump(case_assignments[0].value) != ast.dump(expected_cases.value):
        return False
    expected_prefix = ast.parse(
        """
rehearsal_id = f"ir-s1-test-{scenario.replace('_', '-')}"
state_root = _state_root(rehearsal_id, scenario)
process = subprocess.Popen(
    _coordinator_command(rehearsal_id, scenario),
    cwd=ROOT,
    env=_minimal_environment(),
    stdin=subprocess.DEVNULL,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
)
"""
    ).body
    if len(function.body) != len(expected_prefix) + 1:
        return False
    actual_prefix = ast.Module(body=function.body[:-1], type_ignores=[])
    expected_prefix_module = ast.Module(body=expected_prefix, type_ignores=[])
    if ast.dump(actual_prefix) != ast.dump(expected_prefix_module):
        return False
    if any(isinstance(node, ast.Return) for node in ast.walk(function)):
        return False
    outer_try = function.body[-1]
    if not isinstance(outer_try, ast.Try):
        return False
    if outer_try.handlers or outer_try.orelse:
        return False
    if any(
        isinstance(node, (ast.Try, ast.TryStar)) and (node.handlers or node.orelse)
        for node in ast.walk(function)
    ):
        return False
    expected = ast.parse(
        """
try:
    pass
finally:
    try:
        try:
            if process.poll() is None:
                process.kill()
        finally:
            process.wait(timeout=5)
    finally:
        try:
            if process.stdout is not None:
                process.stdout.close()
        finally:
            if process.stderr is not None:
                process.stderr.close()
"""
    ).body[0]
    assert isinstance(expected, ast.Try)
    actual_finally = ast.Module(body=outer_try.finalbody, type_ignores=[])
    expected_finally = ast.Module(body=expected.finalbody, type_ignores=[])
    return ast.dump(actual_finally) == ast.dump(expected_finally) and ast.dump(
        function
    ) == ast.dump(expected_function)


def _broker_exact_property_contract_is_exact(broker_source: str) -> bool:
    start_marker = "function Assert-ExactProperties {"
    end_marker = "\nfunction Assert-SafeIdentifier {"
    if broker_source.count(start_marker) != 1 or broker_source.count(end_marker) != 1:
        return False
    start = broker_source.index(start_marker)
    end = broker_source.index(end_marker, start) + 1
    expected = """function Assert-ExactProperties {
    param(
        [Parameter(Mandatory = $true)]
        [object]$Value,

        [Parameter(Mandatory = $true)]
        [string[]]$Expected,

        [Parameter(Mandatory = $true)]
        [string]$Label
    )

    if ($null -eq $Value) {
        throw "$Label is absent."
    }
    if ($Value -is [System.Collections.IDictionary]) {
        $actual = @(
            $Value.Keys |
                ForEach-Object { [string] $_ } |
                Sort-Object
        )
    }
    else {
        $actual = @($Value.PSObject.Properties.Name | Sort-Object)
    }
    $wanted = @($Expected | Sort-Object)
    if ($null -ne (Compare-Object -ReferenceObject $wanted -DifferenceObject $actual)) {
        throw "$Label has an invalid field set."
    }
}

"""
    return broker_source[start:end] == expected


def _candidate55_boundary_pre_read_inventory_is_exact(security_source: str) -> bool:
    function_markers = (
        "function Assert-IrS1GuardedBoundaryEntry {",
        "function Test-IrS1GuardedBoundaryFilePresent {",
        "function Read-IrS1GuardedBoundaryText {",
        "function Read-IrS1GuardedBoundaryBytes {",
        "function Get-IrS1GuardedBoundaryFileSha256 {",
        "function Get-IrS1GuardedBoundaryFileLength {",
        "function Get-IrS1GuardedBoundaryFilePaths {",
        "function Assert-IrS1GuardedBoundaryTreeSnapshot {",
        "function Assert-IrS1GuardedBoundaryStateSnapshot {",
        "function Get-IrS1PreservedFailureStates {",
        "function Test-IrS1CleanState {",
    )
    if any(security_source.count(marker) != 1 for marker in function_markers):
        return False
    function_indexes = tuple(security_source.index(marker) for marker in function_markers)
    if function_indexes != tuple(sorted(function_indexes)):
        return False
    helper_fingerprints = (
        "5E21898DDFDA1E407F3A058AFB9B6E398C627947FADA975E5C84EDB0E5758F8D",
        "16626374A1E90FADBD6C6B6F5DCA063AA1237AC11259C919D707F9E673A0EEC8",
        "FCB8A699967D57F5325AD02FB0335037A2C5A7C713683F5E20B17562CD075608",
        "C94F40AE0F1E325647FD5097E47457FD59ADE23D04C0CAA0AC7044090E31FB56",
        "0415B20B5546F98E4459C248435480D4E895F6AB6A5363AB626F3C71A7FB8207",
        "4EF48E271F117A1804815E86E350764AD46312473A310937B5B6A9C7672D53A4",
        "59005A9DE18F7166111F4BF69075702EA22392FE7EDFEE2ACC8310E0E1E1C29E",
        "54CDFB03D0B277FBE1EB7700A2D457BDB866B5257080E117FCC790EC34FAF730",
        "9EAA867BECB40CFE48776B8954B4B8DE1EC9799E016E1AE3846CF49F1E5851B1",
    )
    for index, expected_fingerprint in enumerate(helper_fingerprints):
        helper_block = security_source[function_indexes[index] : function_indexes[index + 1]]
        if hashlib.sha256(helper_block.encode("utf-8")).hexdigest().upper() != expected_fingerprint:
            return False
    push_location = security_source.find("\nPush-Location", function_indexes[-1])
    if push_location == -1:
        return False

    helper_source = security_source[function_indexes[0] : function_indexes[9]]
    preserved_source = security_source[function_indexes[9] : function_indexes[10]]
    clean_source = security_source[function_indexes[10] : push_location]
    required_helper_fragments = (
        "[System.Collections.Generic.Dictionary[string, bool]]$GuardedBoundaryEntries",
        "$fullPath = [System.IO.Path]::GetFullPath($Path).TrimEnd(",
        "-not $GuardedBoundaryEntries.ContainsKey($fullPath)",
        "[bool]$GuardedBoundaryEntries[$fullPath] -ne $Directory",
        "[System.IO.File]::GetAttributes($fullPath)",
        "[System.IO.FileAttributes]::ReparsePoint",
        "$actualDirectory -ne $Directory",
        'throw "IR-S1 boundary entry is absent from the retained pre-read inventory."',
        "$GuardedBoundaryEntries.GetEnumerator()",
        "[System.Management.Automation.WildcardPattern]::new(",
        "[System.Management.Automation.WildcardOptions]::IgnoreCase",
        "$wildcard.IsMatch([System.IO.Path]::GetFileName([string]$entry.Key))",
        "[System.Array]::Sort($orderedPaths, [System.StringComparer]::Ordinal)",
        "return $orderedPaths",
        "return ,([System.IO.File]::ReadAllBytes($Path))",
        "[System.IO.Directory]::EnumerateFileSystemEntries($currentDirectoryPath)",
        "-not $GuardedBoundaryEntries.ContainsKey($fullEntryPath)",
        "$entryIsDirectory = [bool]$GuardedBoundaryEntries[$fullEntryPath]",
        'throw "IR-S1 state file inventory changed after retained pre-read capture."',
    )
    if any(fragment not in helper_source for fragment in required_helper_fragments):
        return False
    wrapper_contracts = (
        (
            "function Read-IrS1GuardedBoundaryText {",
            "function Read-IrS1GuardedBoundaryBytes {",
            "[System.IO.File]::ReadAllText($Path, [System.Text.Encoding]::UTF8)",
        ),
        (
            "function Read-IrS1GuardedBoundaryBytes {",
            "function Get-IrS1GuardedBoundaryFileSha256 {",
            "return ,([System.IO.File]::ReadAllBytes($Path))",
        ),
        (
            "function Get-IrS1GuardedBoundaryFileSha256 {",
            "function Get-IrS1GuardedBoundaryFileLength {",
            "Get-FileHash -LiteralPath $Path -Algorithm SHA256",
        ),
        (
            "function Get-IrS1GuardedBoundaryFileLength {",
            "function Get-IrS1GuardedBoundaryFilePaths {",
            "([System.IO.FileInfo]$Path).Length",
        ),
    )
    for start_marker, end_marker, operation in wrapper_contracts:
        block = security_source[
            security_source.index(start_marker) : security_source.index(end_marker)
        ]
        if block.count(operation) != 1 or block.count("Assert-IrS1GuardedBoundaryEntry `") != 1:
            return False
        if block.index("Assert-IrS1GuardedBoundaryEntry `") > block.index(operation):
            return False

    presence_source = security_source[function_indexes[1] : function_indexes[2]]
    if (
        presence_source.count("return $false") != 1
        or presence_source.count("return $true") != 1
        or presence_source.index("return $false")
        > presence_source.index("Assert-IrS1GuardedBoundaryEntry `")
        or presence_source.index("Assert-IrS1GuardedBoundaryEntry `")
        > presence_source.index("return $true")
    ):
        return False

    path_source = security_source[function_indexes[6] : function_indexes[7]]
    required_path_fragments = (
        "[System.Management.Automation.WildcardOptions]::IgnoreCase",
        "-not $wildcard.IsMatch([System.IO.Path]::GetFileName([string]$entry.Key))",
        "[System.Array]::Sort($orderedPaths, [System.StringComparer]::Ordinal)",
        "return $orderedPaths",
    )
    if any(path_source.count(fragment) != 1 for fragment in required_path_fragments):
        return False
    if not (
        path_source.index("$GuardedBoundaryEntries.GetEnumerator()")
        < path_source.index("$wildcard.IsMatch")
        < path_source.rindex("Assert-IrS1GuardedBoundaryEntry `")
        < path_source.index("[void]$paths.Add")
        < path_source.index("[System.Array]::Sort")
        < path_source.index("return $orderedPaths")
    ):
        return False

    tree_snapshot_source = security_source[function_indexes[7] : function_indexes[8]]
    required_tree_snapshot_fragments = (
        "$expectedEntries = [System.Collections.Generic.List[string]]::new()",
        "$discoveredPaths = [System.Collections.Generic.HashSet[string]]::new(",
        "$pendingDirectories = [System.Collections.Generic.Stack[string]]::new()",
        "[System.IO.Directory]::EnumerateFileSystemEntries($currentDirectoryPath)",
        "-not $GuardedBoundaryEntries.ContainsKey($fullEntryPath)",
        "-not $discoveredPaths.Add($fullEntryPath)",
        "$entryIsDirectory = [bool]$GuardedBoundaryEntries[$fullEntryPath]",
        "$pendingDirectories.Push($fullEntryPath)",
        "[System.Array]::Sort(\n        $orderedExpectedEntries,",
        "[System.Array]::Sort(\n        $orderedDiscoveredEntries,",
        "[System.StringComparison]::OrdinalIgnoreCase",
        'throw "IR-S1 boundary tree differs from the retained pre-read inventory."',
    )
    if any(fragment not in tree_snapshot_source for fragment in required_tree_snapshot_fragments):
        return False
    if not (
        tree_snapshot_source.index("-not $GuardedBoundaryEntries.ContainsKey($fullEntryPath)")
        < tree_snapshot_source.index(
            "$entryIsDirectory = [bool]$GuardedBoundaryEntries[$fullEntryPath]"
        )
        < tree_snapshot_source.rindex("Assert-IrS1GuardedBoundaryEntry `")
        < tree_snapshot_source.index("$pendingDirectories.Push($fullEntryPath)")
    ):
        return False

    state_snapshot_source = security_source[function_indexes[8] : function_indexes[9]]
    required_state_snapshot_unique_fragments = (
        "Assert-IrS1GuardedBoundaryTreeSnapshot `",
        "$GuardedBoundaryEntries.GetEnumerator()",
        "$currentDirectoryCount += 1",
        "[void]$currentFilePaths.Add([string]$entry.Key)",
        "[System.Array]::Sort(\n        $orderedCurrentFilePaths,",
        "[System.Array]::Sort(\n        $orderedExpectedFilePaths,",
        'throw "IR-S1 state retains an unexpected disposable directory."',
    )
    if any(
        state_snapshot_source.count(fragment) != 1
        for fragment in required_state_snapshot_unique_fragments
    ):
        return False
    if (
        state_snapshot_source.count("[System.StringComparison]::OrdinalIgnoreCase") != 2
        or state_snapshot_source.count(
            'throw "IR-S1 state file inventory changed after retained pre-read capture."'
        )
        != 2
    ):
        return False
    if "[System.IO.Directory]::Enumerate" in state_snapshot_source:
        return False

    direct_file_guard = """        foreach ($filePath in $filePaths) {
            Assert-IrS1GuardedBoundaryEntry `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $filePath `
                -Directory $false
        }
"""
    direct_directory_guard = """        foreach ($directoryPath in $directoryPaths) {
            Assert-IrS1GuardedBoundaryEntry `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $directoryPath `
                -Directory $true
        }
"""
    recursive_guard = """                            $fullEntryPath = [System.IO.Path]::GetFullPath($entryPath).TrimEnd(
                                [System.IO.Path]::DirectorySeparatorChar
                            )
                            if (-not $GuardedBoundaryEntries.ContainsKey($fullEntryPath)) {
                                throw "Candidate 53 preserved failure evidence differs from the retained pre-read inventory."
                            }
                            $entryIsDirectory = [bool]$GuardedBoundaryEntries[$fullEntryPath]
                            Assert-IrS1GuardedBoundaryEntry `
                                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                                -Path $fullEntryPath `
                                -Directory $entryIsDirectory
"""
    required_preserved_fragments = (
        direct_file_guard,
        direct_directory_guard,
        recursive_guard,
        "Read-IrS1GuardedBoundaryText `\n"
        "                    -GuardedBoundaryEntries $GuardedBoundaryEntries `\n"
        "                    -Path $candidateIdentitiesPath |",
        "Read-IrS1GuardedBoundaryText `\n"
        "                        -GuardedBoundaryEntries $GuardedBoundaryEntries `\n"
        "                        -Path $candidate53FailurePath |",
        "Get-IrS1GuardedBoundaryFileSha256 `",
        "Get-IrS1GuardedBoundaryFileLength `",
    )
    if any(fragment not in preserved_source for fragment in required_preserved_fragments):
        return False
    prohibited_preserved_reads = (
        "[System.IO.File]::GetAttributes(",
        "[System.IO.File]::ReadAllText(",
        "[System.IO.File]::ReadAllBytes(",
        "Get-FileHash -LiteralPath",
        "[System.IO.FileInfo]",
    )
    if any(fragment in preserved_source for fragment in prohibited_preserved_reads):
        return False

    snapshot_block = """        $allEvidencePaths = [string[]]@(
            Get-IrS1GuardedBoundaryFilePaths `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -DirectoryPath $stateDirectory
        )
        $allEvidencePathSet = [System.Collections.Generic.HashSet[string]]::new(
            [System.StringComparer]::OrdinalIgnoreCase
        )
"""
    final_json_loop = """        foreach ($jsonPath in @($allEvidencePaths | Where-Object {
            [System.IO.Path]::GetFileName($_) -like "*.json"
        })) {
            $record = Read-IrS1GuardedBoundaryText `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $jsonPath |
                    ConvertFrom-Json
"""
    contract_validation_loop = """        foreach ($jsonPath in @($allEvidencePaths | Where-Object {
            [System.IO.Path]::GetFileName($_) -like "*.json"
        })) {
            $jsonBytes = Read-IrS1GuardedBoundaryBytes `
"""
    state_snapshot_call = """        Assert-IrS1GuardedBoundaryStateSnapshot `
            -GuardedBoundaryEntries $GuardedBoundaryEntries `
            -DirectoryPath $stateDirectory `
            -ExpectedFilePaths $allEvidencePaths
"""
    boundary_tree_snapshot_call = """    Assert-IrS1GuardedBoundaryTreeSnapshot `
        -GuardedBoundaryEntries $GuardedBoundaryEntries `
        -RootPath $boundaryBase
"""
    retained_state_selection = """    $fullBoundaryBase = [System.IO.Path]::GetFullPath($boundaryBase).TrimEnd(
        [System.IO.Path]::DirectorySeparatorChar
    )
    $stateDirectoryList = [System.Collections.Generic.List[string]]::new()
    $boundaryFileList = [System.Collections.Generic.List[string]]::new()
    foreach ($entry in $GuardedBoundaryEntries.GetEnumerator()) {
        $entryPath = [string]$entry.Key
        if (-not [string]::Equals(
            [System.IO.Path]::GetDirectoryName($entryPath),
            $fullBoundaryBase,
            [System.StringComparison]::OrdinalIgnoreCase
        )) {
            continue
        }
        if ([bool]$entry.Value) {
            [void]$stateDirectoryList.Add($entryPath)
        }
        else {
            [void]$boundaryFileList.Add($entryPath)
        }
    }
    $stateDirectories = [string[]]$stateDirectoryList.ToArray()
    [System.Array]::Sort($stateDirectories, [System.StringComparer]::Ordinal)
    foreach ($stateDirectory in $stateDirectories) {
        Assert-IrS1GuardedBoundaryEntry `
            -GuardedBoundaryEntries $GuardedBoundaryEntries `
            -Path $stateDirectory `
            -Directory $true
    }
    $boundaryFiles = [string[]]$boundaryFileList.ToArray()
    [System.Array]::Sort($boundaryFiles, [System.StringComparer]::Ordinal)
    if ($boundaryFiles.Count -ne 0) {
        throw "IR-S1 boundary root contains an unexpected top-level file."
    }
"""
    if (
        clean_source.count(snapshot_block) != 1
        or clean_source.count(contract_validation_loop) != 1
        or clean_source.count(final_json_loop) != 1
    ):
        return False
    if clean_source.count(retained_state_selection) != 1:
        return False
    if clean_source.count(state_snapshot_call) != 2:
        return False
    if clean_source.count(boundary_tree_snapshot_call) != 2:
        return False
    first_state_snapshot = clean_source.index(state_snapshot_call)
    final_state_snapshot = clean_source.rindex(state_snapshot_call)
    first_boundary_snapshot = clean_source.index(boundary_tree_snapshot_call)
    final_boundary_snapshot = clean_source.rindex(boundary_tree_snapshot_call)
    if not (
        first_boundary_snapshot < clean_source.index(retained_state_selection)
        and clean_source.index(snapshot_block)
        < first_state_snapshot
        < clean_source.index("Read-IrS1GuardedBoundaryText `")
        and first_state_snapshot
        < clean_source.index(contract_validation_loop)
        < clean_source.index(final_json_loop)
        < final_state_snapshot
        < final_boundary_snapshot
    ):
        return False
    if not clean_source.rstrip().endswith(boundary_tree_snapshot_call.rstrip() + "\n}"):
        return False
    fresh_enumeration_pattern = re.compile(
        r"\[System\.IO\.Directory\]\s*::\s*Enumerate"
        r"(?:Files|Directories|FileSystemEntries)\s*\(\s*"
        r"\$(?:stateDirectory|boundaryBase|fullBoundaryBase)\b",
        re.IGNORECASE,
    )
    if fresh_enumeration_pattern.search(clean_source) is not None:
        return False
    if any(
        fragment in clean_source
        for fragment in (
            "[System.IO.File]::ReadAllText(",
            "[System.IO.File]::ReadAllBytes(",
            "[System.IO.FileInfo]",
        )
    ):
        return False
    if clean_source.count("Get-FileHash -LiteralPath") != 1 or (
        "Get-FileHash -LiteralPath $identityPath -Algorithm SHA256" not in clean_source
    ):
        return False
    contract_match_block = """            $contractMatches = @()
            foreach ($contract in $contractRecords) {
                $contractPattern = "^" + [regex]::Escape([string]$contract.name_template).Replace(
                    "\\{ordinal4}",
                    "[0-9]{4}"
                ).Replace(
                    "\\{batch4}",
                    "[0-9]{4}"
                ) + "$"
                if ($jsonName -cmatch $contractPattern) {
                    $contractMatches += $contract
                }
            }
            if (
                $contractMatches.Count -eq 0 -and
                $scenario -ceq "unexpected_evidence_artifact" -and
                $jsonName -ceq "uncontracted-safe-name.json" -and
                $record.schema -ceq "mrie.ir_s1_uncontracted_fixture.v1"
            ) {
                $uncontractedArtifactSeen = $true
                continue
            }
            if ($contractMatches.Count -ne 1 -or $record.schema -cne [string]$contractMatches[0].schema) {
                throw "IR-S1 evidence does not match exactly one current record contract."
            }
"""
    if clean_source.count(contract_match_block) != 1:
        return False
    if clean_source.lower().count("$contractmatches") != 5:
        return False
    if sum(1 for line in clean_source.splitlines() if "$contractMatches" in line) != 4:
        return False
    if "$matches" in contract_match_block.lower():
        return False

    inventory_block = """        $irS1GuardedBoundaryEntries =
            [System.Collections.Generic.Dictionary[string, bool]]::new(
                [System.StringComparer]::OrdinalIgnoreCase
            )
        if ([System.IO.Directory]::Exists($irS1BoundaryBase)) {
            $irS1BoundaryGuard = [MriePathGuard]::GuardTreeWithInventory($irS1BoundaryBase)
            $guardHandles += @($irS1BoundaryGuard.Handles)
            foreach ($guardedEntry in $irS1BoundaryGuard.Entries) {
                $guardedPath = [System.IO.Path]::GetFullPath(
                    [string]$guardedEntry.Path
                ).TrimEnd([System.IO.Path]::DirectorySeparatorChar)
                if ($irS1GuardedBoundaryEntries.ContainsKey($guardedPath)) {
                    throw "IR-S1 retained pre-read inventory contains a duplicate path."
                }
                $irS1GuardedBoundaryEntries.Add(
                    $guardedPath,
                    [bool]$guardedEntry.IsDirectory
                )
            }
        }
        Test-IrS1CleanState -GuardedBoundaryEntries $irS1GuardedBoundaryEntries
"""
    cleanup_ready_load = """            $brokerCleanupReady = Read-IrS1GuardedBoundaryText `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $brokerCleanupReadyPath |
                    ConvertFrom-Json
"""
    cleanup_ready_properties = (
        "            Assert-IrS1ExactProperties -Value $brokerCleanupReady -Expected @("
    )
    cleanup_ready_authorization = (
        "            Assert-IrS1AuthorizationBinding -Record $brokerCleanupReady "
    )
    cleanup_ready_receipt = (
        "            $cleanupReconciliation = $brokerCleanupReady.job_reconciliation_receipt"
    )
    cleanup_ready_schema = (
        '                $brokerCleanupReady.schema -cne "mrie.ir_s1_broker_cleanup_ready.v3"'
    )
    cleanup_ready_timeout = "            Assert-IrS1TimeoutPropagation -Record $brokerCleanupReady "
    terminal_cleanup_correlation = """            if (
                $terminal.job_reconciliation_receipt_sha256 -cne
                    $brokerCleanupReady.job_reconciliation_receipt_sha256
            ) { throw "IR-S1 terminal permit and reconciliation correlation is invalid." }
"""
    ordered_cleanup_fragments = (
        cleanup_ready_load,
        cleanup_ready_properties,
        cleanup_ready_authorization,
        cleanup_ready_receipt,
        cleanup_ready_schema,
        cleanup_ready_timeout,
        terminal_cleanup_correlation,
    )
    if any(clean_source.count(fragment) != 1 for fragment in ordered_cleanup_fragments):
        return False
    cleanup_indexes = tuple(clean_source.index(fragment) for fragment in ordered_cleanup_fragments)
    if cleanup_indexes != tuple(sorted(cleanup_indexes)):
        return False
    if "$brokerCleanupReady." in clean_source[: cleanup_indexes[0]]:
        return False
    return security_source.count(inventory_block) == 1


def _candidate27_security_contract_surface_is_exact(security_source: str) -> bool:
    if hashlib.sha256(security_source.encode("utf-8")).hexdigest().upper() != (
        "1873AE2A93968DF9FA62EDD3D502134144433B4FDEBC8FA805108DBD52C16EA5"
    ):
        return False
    preserved_state_selection = """        [System.Collections.Generic.List[string]]$preservedStateNames = $null
        if ([int]$aggregateContract.Candidate -eq 43) {
            $preservedStateNames = $candidate43StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 49) {
            $preservedStateNames = $candidate49StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 53) {
            $preservedStateNames = $candidate53StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 55) {
            $preservedStateNames = $candidate55StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 56) {
            $preservedStateNames = $candidate56StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 57) {
            $preservedStateNames = $candidate57StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 59) {
            $preservedStateNames = $candidate59StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 60) {
            $preservedStateNames = $candidate60StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 62) {
            $preservedStateNames = $candidate62StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 64) {
            $preservedStateNames = $candidate64StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 65) {
            $preservedStateNames = $candidate65StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 66) {
            $preservedStateNames = $candidate66StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 67) {
            $preservedStateNames = $candidate67StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 68) {
            $preservedStateNames = $candidate68StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 69) {
            $preservedStateNames = $candidate69StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 70) {
            $preservedStateNames = $candidate70StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 74) {
            $preservedStateNames = $candidate74StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 76) {
            $preservedStateNames = $candidate76StateNames
        }
        else {
            $preservedStateNames =
                $preservedStateNamesBySchema[[string]$aggregateContract.Schema]
        }
        if ($null -eq $preservedStateNames) {
            throw "Preserved IR-S1 failure evidence selection is invalid."
        }
"""
    if security_source.count(preserved_state_selection) != 1:
        return False
    direct_file_manifest_branch = """                elseif ([int]$aggregateContract.Candidate -in @(43, 49, 55, 56, 57, 59, 60, 62, 64, 65, 66, 67, 68, 69, 70, 74, 76)) {
                    $preReadinessFileNames = [string[]]@(
                        Get-IrS1GuardedBoundaryFilePaths `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -DirectoryPath $stateDirectory |
                            ForEach-Object { [System.IO.Path]::GetFileName($_) }
                    )
                    [System.Array]::Sort(
                        $preReadinessFileNames,
                        [System.StringComparer]::Ordinal
                    )
                    $preReadinessFileNames
                }
"""
    if security_source.count(direct_file_manifest_branch) != 1:
        return False
    if not _candidate55_boundary_pre_read_inventory_is_exact(security_source):
        return False
    if "$preservedStateNames = if" in security_source:
        return False
    evidence_capacity = """            if (
                $evidencePath.Length -gt 228 -or
                $evidencePath.Length -gt 240 -or
                $evidenceLength -gt 65536
            ) {
                throw "IR-S1 evidence exceeds its frozen path or record capacity."
            }
"""
    if security_source.count(evidence_capacity) != 1:
        return False
    if "$evidencePath.Length -gt 221" in security_source:
        return False
    try:
        ordinal_index_helper = _ordinal_index_helper_function(security_source)
        contract_function = _entry_contract_function(security_source)
    except (AssertionError, ValueError):
        return False
    if len(ordinal_index_helper.encode("utf-8")) != 430:
        return False
    if hashlib.sha256(ordinal_index_helper.encode("utf-8")).hexdigest().upper() != (
        "1401F1AA7AF8646E5C36E8B86103FB57B862858BE9E0F4FFB64FDBDE2DB2EB72"
    ):
        return False
    if security_source.index(ordinal_index_helper) >= security_source.index(contract_function):
        return False
    if hashlib.sha256(contract_function.encode("utf-8")).hexdigest().upper() != (
        "90E7C790656CBE40F30DB686B40A2D0D0AAB3F160FDD59F349D896C4E4B53C10"
    ):
        return False
    invocation = "\n        Test-IrS1EntryContracts\n"
    if security_source.count(invocation) != 1:
        return False
    known_answers = security_source.find("\n        Assert-IrS1CanonicalJsonKnownAnswers\n")
    invocation_index = security_source.find(invocation)
    clean_state = security_source.find(
        "\n        Test-IrS1CleanState -GuardedBoundaryEntries $irS1GuardedBoundaryEntries\n"
    )
    return -1 < known_answers < invocation_index < clean_state


def _candidate24_focused_gate_surface_is_exact(check_source: str) -> bool:
    if hashlib.sha256(check_source.encode("utf-8")).hexdigest().upper() != (
        "C9D8488C5861577FB0B189636F0BA20FF280E76AE75AA2D2A2AE2335A953CFCC"
    ):
        return False
    try:
        captured_process_function = _captured_process_function(check_source)
        focused_gate_function = _focused_pytest_gate_function(check_source)
    except (AssertionError, ValueError):
        return False
    if hashlib.sha256(captured_process_function.encode("utf-8")).hexdigest().upper() != (
        "E6A9E593CC17325B9E27A26353B62D111C513EB1A35B4DF8FAEC1867A05E94B9"
    ):
        return False
    if hashlib.sha256(focused_gate_function.encode("utf-8")).hexdigest().upper() != (
        "F997C5A674B3E52253658F00CFF22EBF05D060F53A56A70B67611FD0FE0E46D6"
    ):
        return False
    invocation = (
        "            Invoke-IrS1FocusedPytestGate `\n"
        "                -FilePath $venvPython `\n"
        "                -WorkingDirectory $projectRoot `\n"
        "                -FocusedArguments $irS1FocusedArguments `\n"
        "                -ExpectedPassCount $irS1ExpectedPassCount\n"
    )
    if check_source.count(invocation) != 1:
        return False
    pip_gate = check_source.find("& $venvPython -I -m pip check")
    focused_gate = check_source.find(invocation)
    post_security = check_source.find(
        "& $securityScript -RequireClean -IrS1OfflineVerification",
        focused_gate + len(invocation),
    )
    complete_gate = check_source.find("& $venvPython -I -m pytest @pytestBoundaryArgs --cov=mrie")
    return -1 < pip_gate < focused_gate < post_security < complete_gate


def _entry_contract_harness_program(
    case_root: Path,
    ordinal_index_helper: str,
    contract_function: str,
) -> str:
    encoded_root = base64.b64encode(str(case_root).encode("utf-8")).decode("ascii")
    return f"""
$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false, $true)
$projectRoot = [System.Text.Encoding]::UTF8.GetString(
    [System.Convert]::FromBase64String("{encoded_root}")
)
{ordinal_index_helper}
{contract_function}
try {{
    Test-IrS1EntryContracts
    [Console]::Out.Write("PASS")
}}
catch {{
    [Console]::Error.Write($_.Exception.Message)
    exit 17
}}
"""


def _run_entry_contract_harness(
    case_root: Path,
    ordinal_index_helper: str,
    contract_function: str,
    coordinator_source: str,
    broker_source: str,
) -> subprocess.CompletedProcess[str]:
    scripts_root = case_root / "scripts"
    scripts_root.mkdir(parents=True)
    (scripts_root / COORDINATOR_SCRIPT.name).write_text(
        coordinator_source,
        encoding="utf-8",
        newline="\n",
    )
    (scripts_root / BROKER_SCRIPT.name).write_text(
        broker_source,
        encoding="utf-8",
        newline="\n",
    )
    harness_path = case_root / "entry-contract-harness.ps1"
    harness_path.write_text(
        _entry_contract_harness_program(case_root, ordinal_index_helper, contract_function),
        encoding="utf-8-sig",
        newline="\n",
    )
    return _run_windows_powershell_file(harness_path)


def test_ir_s1_gate_is_explicit_offline_and_mutually_exclusive() -> None:
    script = CHECK_SCRIPT.read_text(encoding="utf-8")

    assert "[switch]$IrS1OfflineVerification" in script
    assert "$IrI1OfflineVerification -and $IrS1OfflineVerification" in script
    assert 'throw "IR-I1 and IR-S1 offline verification modes are mutually exclusive."' in script
    assert '$doctorBoundaryArgs = @("--offline-no-protected-data")' in script
    assert '$pytestBoundaryArgs = @("-m", "not live_raw")' in script
    assert '[CmdletBinding(DefaultParameterSetName = "LegacyVerification")]' in script
    assert script.count('[Parameter(ParameterSetName = "LegacyVerification")]') == 2
    assert (
        "[Parameter(Mandatory = $true, ParameterSetName = "
        '"Phase3dTrustedSyntheticRuntimeGate")]\n'
        "    [switch]$Phase3dTrustedSyntheticRuntimeGate"
    ) in script
    assert '$PSCmdlet.ParameterSetName -ceq "Phase3dTrustedSyntheticRuntimeGate"' in script
    assert (
        "$phase3dTrustedSyntheticRuntimeGateSelected -ne\n"
        "    $Phase3dTrustedSyntheticRuntimeGate.IsPresent"
    ) in script
    assert '"ELIGIBLE_FOR_TRUSTED_SYNTHETIC_RUNTIME_EVIDENCE"' in script
    assert '"INELIGIBLE_FOR_TRUSTED_SYNTHETIC_RUNTIME_EVIDENCE"' in script

    gate_match = re.search(
        r"^function Invoke-Phase3dTrustedSyntheticRuntimeGate \{\n"
        r"(?P<body>.*?)^\}\n",
        script,
        flags=re.DOTALL | re.MULTILINE,
    )
    child_match = re.search(
        r"^function Invoke-Phase3dTrustedSyntheticChild \{\n"
        r"(?P<body>.*?)^\}\n",
        script,
        flags=re.DOTALL | re.MULTILINE,
    )
    result_match = re.search(
        r"^function Write-Phase3dTrustedSyntheticGateResult \{\n"
        r"(?P<body>.*?)^\}\n",
        script,
        flags=re.DOTALL | re.MULTILINE,
    )
    assert gate_match is not None
    assert child_match is not None
    assert result_match is not None
    gate_body = gate_match.group("body")
    child_body = child_match.group("body")
    result_body = result_match.group("body")

    assert "mrie.phase3d_trusted_synthetic_gate_plan.v3" in gate_body
    assert "mrie.phase3d_trusted_synthetic_gate_claim.v2" in gate_body
    assert "mrie.phase3d_trusted_synthetic_gate_result.v3" in result_body
    assert "GATE_PLAN_ISSUED_NONTERMINAL" in gate_body
    assert "GATE_CLAIM_ISSUED_NONTERMINAL" in gate_body
    assert "GATE_VERIFIED_NONTERMINAL" in gate_body
    assert "GATE_FAILED_NONTERMINAL" in gate_body
    assert "PASS_SYNTHETIC_NONSECURITY" not in gate_body
    assert "GATE_VERIFIED_NONTERMINAL" not in child_body
    assert "GATE_FAILED_NONTERMINAL" not in child_body
    assert (
        'network_status = "PROHIBITED_AND_UNOBSERVED"\n'
        '        protected_reference_status = "REFUSED_BEFORE_PROCESS_CREATE"'
    ) in result_body
    result_keys = re.findall(r"(?m)^        ([a-z_]+) = ", result_body)
    assert result_keys == [
        "schema_version",
        "status",
        "stage",
        "plan_sha256",
        "claim_sha256",
        "command_sha256",
        "doctor_status",
        "test_status",
        "runtime_identity_sha256",
        "dependency_identity_sha256",
        "source_identity_sha256",
        "git_identity_sha256",
        "stage_probe_status",
        "stage_probe_binding_sha256",
        "stage_runtime_tree_sha256",
        "stage_probe_result_sha256",
        "claim_consumption",
        "network_status",
        "protected_reference_status",
        "assurance_profile",
        "identity_assurance",
        "same_account_concurrent_mutation_assumption",
        "same_account_concurrent_mutation_protection",
        "filesystem_containment",
        "filesystem_access_evidence",
        "atomic_filesystem_capacity_enforcement",
        "outside_root_filesystem_effects",
        "network_egress_protection",
        "native_egress",
        "clean_environment_proof",
        "hermeticity",
        "accepted_data_access",
        "process_tree_containment",
    ]
    assert result_body.count("Assert-Phase3dTrustedSyntheticGateAssurance") == 1
    assert gate_body.count("Assert-Phase3dTrustedSyntheticGateAssurance") == 2
    assert "[Console]::Out.Write($resultJson + [char]10)" in result_body
    assert "WriteLine" not in result_body
    assert "Write-Host" not in result_body

    assert '"MRIE_PHASE3D_GATE_PLAN"' in script
    assert '"MRIE_PHASE3D_GATE_PLAN_SHA256"' in script
    assert '"MRIE_PHASE3D_GATE_CLAIM"' in script
    assert '"MRIE_PHASE3D_GATE_CLAIM_SHA256"' in script
    assert '"MRIE_PHASE3D_GATE_LAUNCH_SECRET"' in script
    assert "[System.Security.Cryptography.HMACSHA256]::new($launchSecretBytes)" in gate_body
    assert "[System.Security.Cryptography.CryptographicOperations]::FixedTimeEquals" in gate_body
    assert "-cnotmatch '^[0-9A-F]{64}$'" in gate_body
    assert "[Convert]::FromHexString(" in gate_body
    assert "FromBase64String" not in gate_body
    assert "[Array]::Clear($launchSecretBytes, 0, $launchSecretBytes.Length)" in gate_body
    assert "Get-Phase3dBaseEnvironmentContract" in gate_body
    assert "Assert-Phase3dNoProtectedReference" in gate_body
    assert "function Test-Phase3dJsonInteger" in script
    assert "-not (Test-Phase3dJsonInteger -Value $plan.ordinal)" in gate_body
    assert "-not (Test-Phase3dJsonInteger -Value $claim.parent_pid)" in gate_body
    assert (
        "-not (Test-Phase3dJsonInteger -Value $plan.capture_contract.stdout_hard_limit_bytes)"
    ) in gate_body
    assert (
        '"DECLARED_PATHS_ARGUMENTS_ENVIRONMENT_HANDLES_AND_PLAN_REJECTED_BEFORE_PROCESS_CREATE"'
    ) in gate_body
    assert (
        '$phase3dGateProtectedRoots = @("data", "private", "logs", "models", "reports")' in script
    )
    assert '"PROC_THREAD_ATTRIBUTE_JOB_LIST_AT_CREATE"' in gate_body
    assert '"PROC_THREAD_ATTRIBUTE_HANDLE_LIST_ONLY"' in gate_body
    assert '"PROHIBITED_AND_UNOBSERVED"' in gate_body
    assert '"REFUSED_BEFORE_PROCESS_CREATE"' in gate_body

    selector_one = (
        "tests/test_ir_s1_synthetic_gate.py::"
        "test_ir_s1_gate_is_explicit_offline_and_mutually_exclusive"
    )
    selector_two = (
        "tests/test_ir_s1_synthetic_gate.py::"
        "test_ir_s1_gate_contains_no_real_boundary_or_network_command"
    )
    assert f'    "{selector_one}",' in script
    assert f'    "{selector_two}"' in script
    assert "[long]$plan.selector_inventory.count -ne 2L" in gate_body
    assert '"PHASE_3D_TRUSTED_SYNTHETIC_NO_PROTECTED_DATA_GATE_STATIC_INTEGRATION"' in gate_body
    assert '"E40292366DE7BC27357387FD7170D7F10C5D285C71E5F621C6A4051809347528"' in gate_body
    assert '"7C6EF9B1B1CDA124AE2FB5877F17CA8AEC9FAEBFFA54D0B837C06C3E2B486F03"' in gate_body
    assert '"F58C30E602980FBF57B011BB3A9641E8FF746A9A7730A3B2A65FD1F90F0B8E6A"' in gate_body
    assert (
        '$stageProbeBootstrap = [string]::Join("`n", $stageProbeBootstrapLines) + "`n"' in gate_body
    )
    assert '$doctorBootstrap = [string]::Join("`n", $doctorBootstrapLines) + "`n"' in gate_body
    assert '$pytestBootstrap = [string]::Join("`n", $pytestBootstrapLines) + "`n"' in gate_body
    assert '$expectedDependencyPath = Join-Path $AuthorizedRoot ".venv"' in gate_body
    assert 'dependency_site = dependency_root / "Lib" / "site-packages"' in gate_body
    assert "sys.path[:0] = [str(source), str(dependency_site)]" in gate_body
    assert "site.addsitedir" not in gate_body
    assert gate_body.count('"-I", "-S", "-B", "-P", "-X", "utf8", "-X"') == 3
    assert gate_body.count('("pycache_prefix=" + $selectedGatePaths.Cache)') == 3
    assert "-m mrie doctor" not in gate_body
    assert "-m pytest" not in gate_body
    assert "pytest.main(pytest_arguments, plugins=[])" in gate_body
    assert '"--assert=plain",' in gate_body
    assert "git_executable=git_executable" in gate_body
    assert '"FRESH_EMPTY_ISOLATED_AND_REMAINS_EMPTY"' in gate_body
    assert '"CREATE_NEW_BEFORE_ANY_PYTHON_CHILD"' in gate_body
    assert '"FLUSH_TO_DISK_BEFORE_ANY_PYTHON_CHILD"' in gate_body
    assert '"REFUSE_BEFORE_ANY_PYTHON_CHILD"' in gate_body
    assert "[System.IO.FileMode]::CreateNew" in script
    assert "$stream.Flush($true)" in script
    assert "sys.dont_write_bytecode" in gate_body
    assert "sys.pycache_prefix != str(cache)" in gate_body
    assert 'canonical_root_fallback = "PROHIBITED"' in script
    assert "within(origin_path, canonical_source)" in gate_body
    assert "21B7D997AD5ED13BEE006F6DB6416D6EFF4B498560EEDBA021F20672CE8834C5" in script
    assert 'Target = Join-Path $scratchEnvironmentDirectory "source\\src"' in gate_body
    assert 'Target = Join-Path $scratchEnvironmentDirectory "worker-site"' in gate_body
    assert '"deadline_utc", "work_seconds", "cleanup_grace_seconds",' in gate_body
    assert '"evidence_grace_seconds", "outer_timeout_seconds"' in gate_body
    assert "[long]$plan.deadline_contract.work_seconds -ne 900L" in gate_body
    assert "[long]$plan.deadline_contract.cleanup_grace_seconds -ne 30L" in gate_body
    assert "[long]$plan.deadline_contract.evidence_grace_seconds -ne 10L" in gate_body
    assert "[long]$plan.deadline_contract.outer_timeout_seconds -ne 940L" in gate_body
    assert "stage_timeout_seconds" not in gate_body
    assert '-Label "Gate plan" -RequireOrder' in gate_body
    assert '-Label "Gate claim" -RequireOrder' in gate_body
    assert (
        '"build\\phase3d-trusted-synthetic-evidence\\" +\n'
        '            "phase3d-silver-reproduction-entry-candidate-1"'
    ) in gate_body
    assert ('"rehearsal-" + $reproductionId + "\\scratch-environment\\runtime-gate"') in gate_body
    assert "'^[a-z0-9](?:[a-z0-9-]{0,46}[a-z0-9])?$'" in gate_body
    assert (
        '$baseEnvironment.Values["PSModulePath"] -cne $baseEnvironment.Values["TEMP"]'
    ) in gate_body
    assert gate_body.index(
        "foreach ($environmentValue in $baseEnvironment.Values.Values)"
    ) < gate_body.index('-Label "Gate PowerShell module path"')
    assert "(Get-Process -Id $PID -ErrorAction Stop).Parent" in gate_body
    assert "yyyy-MM-ddTHH:mm:ss.ffffffZ" in gate_body
    assert "wall-clock and monotonic deadlines diverged" in gate_body
    assert 'IndexOf("\\??\\", [System.StringComparison]::Ordinal)' in script
    assert "'(?:^|[\\\\:])\\.\\.?\\\\'" in script
    assert "$currentDriveProtectedRoot = $absoluteProtectedRoot.Substring(2)" in script
    assert "'(', ')', '[', ']', '{', '}'" in script
    assert gate_body.count("Invoke-Phase3dTrustedSyntheticChild `") == 3
    first_child = gate_body.index("Invoke-Phase3dTrustedSyntheticChild `")
    second_child = gate_body.index("Invoke-Phase3dTrustedSyntheticChild `", first_child + 1)
    third_child = gate_body.index("Invoke-Phase3dTrustedSyntheticChild `", second_child + 1)
    stage_probe_child_call = gate_body[first_child:second_child]
    doctor_child_call = gate_body[second_child:third_child]
    pytest_child_call = gate_body[third_child:]
    assert (
        gate_body.index("$stageProbeArgumentVector = @(") < first_child < second_child < third_child
    )
    assert gate_body.index(
        'Assert-Phase3dDirectDirectory -Path $AuthorizedRoot -Label "Authorized root"'
    ) < gate_body.index("[System.IO.File]::ReadAllBytes($selectedGatePaths.Plan)")
    assert (
        gate_body.index("$postRemovalEnvironment = Get-Phase3dBaseEnvironmentContract")
        < first_child
    )
    assert gate_body.index("Assert-Phase3dFileIdentity $plan.git_identity") < first_child
    assert gate_body.index("Assert-Phase3dNoProtectedReference") < first_child
    assert gate_body.index("New-Phase3dGateClaimConsumption `") < first_child
    assert gate_body.index('$resultStageProbeStatus = "FAILED_NONTERMINAL"') < first_child
    assert gate_body.index('$resultStageProbeStatus = "VERIFIED_NONTERMINAL"') < second_child
    assert gate_body.index('$resultDoctorStatus = "FAILED_NONTERMINAL"') < second_child
    assert gate_body.index('$resultDoctorStatus = "VERIFIED_NONTERMINAL"') < third_child
    assert gate_body.index('$resultTestStatus = "FAILED_NONTERMINAL"') < third_child
    assert third_child < gate_body.index('$resultTestStatus = "VERIFIED_NONTERMINAL"')
    assert "-WorkingDirectory $selectedGatePaths.Target" in stage_probe_child_call
    assert "-PytestIsolation" not in stage_probe_child_call
    assert "-PytestIsolation" not in doctor_child_call
    assert pytest_child_call.count("-PytestIsolation") == 1
    assert ".Start()" in child_body
    assert ".ReadAsync(" in child_body
    assert "[System.Threading.Tasks.Task]::WaitAny(" in child_body
    assert "$readDeadline = $boundedDeadline" in child_body
    assert "$readDeadline = (Get-Phase3dMonotonicSeconds)" not in child_body
    assert "$finalWaitMilliseconds = [Math]::Floor(" in child_body
    assert "-not $process.WaitForExit(" in child_body
    assert "ReadToEndAsync" not in child_body
    assert child_body.index("$standardOutputBytes -gt 16777216L") < child_body.index(
        "$standardOutputBuilder.Append("
    )
    assert child_body.index("$standardErrorBytes -gt 16777216L") < child_body.index(
        "$standardErrorBuilder.Append("
    )
    assert ".Kill($true)" in child_body
    assert child_body.count("$boundedDeadline + 30.0") == 3
    assert child_body.count("$cleanupDeadline - (Get-Phase3dMonotonicSeconds)") == 3
    assert ".WaitForExit(30000)" not in child_body
    assert "16777216" in child_body
    assert "if ($PytestIsolation.IsPresent) {" in child_body
    assert '$startInfo.Environment["PYTEST_ADDOPTS"] = ""' in child_body
    assert '$startInfo.Environment["PYTEST_PLUGINS"] = ""' in child_body
    assert '$startInfo.Environment["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"' in child_body
    assert gate_body.count("$doctorResult.StandardErrorBytes -ne 0") == 1
    assert gate_body.count("$pytestResult.StandardErrorBytes -ne 0") == 1
    assert "2 passed in [0-9]+(?:\\.[0-9]+)?s" in gate_body

    claim_create_once = (
        "            [System.IO.FileMode]::CreateNew,\n"
        "            [System.IO.FileAccess]::Write,\n"
        "            [System.IO.FileShare]::Read,\n"
        "            4096,\n"
        "            [System.IO.FileOptions]::WriteThrough"
    )
    rule81_anchors = (
        '"schema_version", "status", "stage", "ordinal", "authorized_root",',
        '"schema_version", "status", "stage", "ordinal", "claim_nonce", "parent_pid",',
        '"mrie.phase3d_trusted_synthetic_gate_plan.v3"',
        '"mrie.phase3d_trusted_synthetic_gate_result.v3"',
        claim_create_once,
        "$stream.Flush($true)",
        '"FRESH_EMPTY_ISOLATED_AND_REMAINS_EMPTY"',
        'Target = Join-Path $scratchEnvironmentDirectory "source\\src"',
        'Target = Join-Path $scratchEnvironmentDirectory "worker-site"',
        'canonical_root_fallback = "PROHIBITED"',
        "within(origin_path, canonical_source)",
        '"21B7D997AD5ED13BEE006F6DB6416D6EFF4B498560EEDBA021F20672CE8834C5"',
        "[long]$plan.deadline_contract.work_seconds -ne 900L",
        "[long]$plan.deadline_contract.cleanup_grace_seconds -ne 30L",
        "[long]$plan.deadline_contract.evidence_grace_seconds -ne 10L",
        "[long]$plan.deadline_contract.outer_timeout_seconds -ne 940L",
    )

    def rule81_surface_holds(candidate: str) -> bool:
        return all(anchor in candidate for anchor in rule81_anchors)

    assert rule81_surface_holds(script)
    rule81_counterfactuals = {
        "claim replay permitted": script.replace(
            claim_create_once,
            claim_create_once.replace("CreateNew", "Create", 1),
            1,
        ),
        "plan keys reordered": script.replace(
            '"schema_version", "status", "stage", "ordinal", "authorized_root",',
            '"status", "schema_version", "stage", "ordinal", "authorized_root",',
            1,
        ),
        "claim keys reordered": script.replace(
            '"schema_version", "status", "stage", "ordinal", "claim_nonce", "parent_pid",',
            '"status", "schema_version", "stage", "ordinal", "claim_nonce", "parent_pid",',
            1,
        ),
        "cached bytecode admitted": script.replace(
            '"FRESH_EMPTY_ISOLATED_AND_REMAINS_EMPTY"',
            '"BYTECODE_CACHE_MAY_BE_REUSED"',
        ),
        "source target swapped": script.replace(
            'Target = Join-Path $scratchEnvironmentDirectory "source\\src"',
            'Target = Join-Path $scratchEnvironmentDirectory "worker-site"',
            1,
        ),
        "canonical source fallback allowed": script.replace(
            'canonical_root_fallback = "PROHIBITED"',
            'canonical_root_fallback = "ALLOWED"',
            1,
        ),
        "origin policy escaped": script.replace(
            '"21B7D997AD5ED13BEE006F6DB6416D6EFF4B498560EEDBA021F20672CE8834C5"',
            '"00B7D997AD5ED13BEE006F6DB6416D6EFF4B498560EEDBA021F20672CE8834C5"',
        ),
        "work deadline expanded": script.replace(
            "[long]$plan.deadline_contract.work_seconds -ne 900L",
            "[long]$plan.deadline_contract.work_seconds -ne 901L",
            1,
        ),
        "outer deadline contracted": script.replace(
            "[long]$plan.deadline_contract.outer_timeout_seconds -ne 940L",
            "[long]$plan.deadline_contract.outer_timeout_seconds -ne 939L",
            1,
        ),
    }
    assert len(rule81_counterfactuals) == 9
    for mutated_script in rule81_counterfactuals.values():
        assert mutated_script != script
        assert not rule81_surface_holds(mutated_script)

    gate_branch = (
        "if ($phase3dTrustedSyntheticRuntimeGateSelected) {\n"
        "    try {\n"
        "        Invoke-Phase3dTrustedSyntheticRuntimeGate -AuthorizedRoot $projectRoot"
    )
    assert gate_branch in script
    assert (
        "if (-not $phase3dTrustedSyntheticRuntimeGateSelected) {\n"
        "    Write-TrustedSyntheticStaticContract\n"
        "}"
    ) in script
    branch_start = script.index(gate_branch)
    branch_return = script.index("\n    return\n}\n", branch_start)
    broad_anchors = (
        "MRIE Ruff executable not found",
        "MRIE console executable not found",
        "Push-Location -LiteralPath $projectRoot",
        "& $venvPython -I -m pip check",
        "--cov=mrie",
        "& $venvRuff check .",
        "& $venvPython -m mypy src tests",
        "& $securityScript",
    )
    assert all(branch_return < script.index(anchor) for anchor in broad_anchors)


def test_ir_s1_gate_executes_mutual_exclusion_before_verification() -> None:
    completed = subprocess.run(
        [
            str(POWERSHELL),
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-File",
            str(CHECK_SCRIPT),
            "-IrI1OfflineVerification",
            "-IrS1OfflineVerification",
        ],
        cwd=ROOT,
        env=WINDOWS_POWERSHELL_ENV,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=10,
    )

    assert completed.returncode != 0
    assert b"mutually exclusive" in completed.stderr

    gate_environment = dict(WINDOWS_POWERSHELL_ENV)
    for launch_name in (
        "MRIE_PHASE3D_GATE_PLAN",
        "MRIE_PHASE3D_GATE_PLAN_SHA256",
        "MRIE_PHASE3D_GATE_CLAIM",
        "MRIE_PHASE3D_GATE_CLAIM_SHA256",
        "MRIE_PHASE3D_GATE_LAUNCH_SECRET",
    ):
        gate_environment.pop(launch_name, None)
    gate_completed = subprocess.run(
        [
            str(POWERSHELL),
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-File",
            str(CHECK_SCRIPT),
            "-Phase3dTrustedSyntheticRuntimeGate",
        ],
        cwd=ROOT,
        env=gate_environment,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=10,
    )

    assert gate_completed.returncode != 0
    gate_stdout = gate_completed.stdout.decode("utf-8-sig")
    assert gate_stdout.startswith("{")
    assert gate_stdout.endswith("\n")
    assert "\r" not in gate_stdout
    assert gate_stdout.count("\n") == 1
    gate_result = json.loads(gate_stdout)
    assert gate_result["status"] == "GATE_FAILED_NONTERMINAL"
    assert gate_result["doctor_status"] == "NOT_RUN"
    assert gate_result["test_status"] == "NOT_RUN"
    assert gate_result["network_status"] == "PROHIBITED_AND_UNOBSERVED"
    assert gate_result["protected_reference_status"] == "REFUSED_BEFORE_PROCESS_CREATE"
    assert "passed in" not in gate_stdout


def test_ir_s1_powershell_inventory_transports_space_path_via_stdin() -> None:
    assert " " in str(COORDINATOR_SCRIPT)
    assert "[Console]::In.ReadToEnd()" in POWERSHELL_COMMAND_INVENTORY_PROGRAM
    assert "$args" not in POWERSHELL_COMMAND_INVENTORY_PROGRAM
    inventory = _powershell_command_inventory(COORDINATOR_SCRIPT)

    assert len(inventory) == len(set(inventory)) == 37
    assert "Set-StrictMode" in inventory


def test_ir_s1_security_transports_quoted_multiline_python_via_stdin(tmp_path: Path) -> None:
    security_source = SECURITY_SCRIPT.read_text(encoding="utf-8")
    bootstrap_match = re.search(
        r"\$pythonEnvelopeBootstrap = @'\n(?P<program>.*?)\n'@",
        security_source,
        flags=re.DOTALL,
    )
    helper_match = re.search(
        r"^function Invoke-PythonInvocationEnvelope \{.*?^\}\n",
        security_source,
        flags=re.DOTALL | re.MULTILINE,
    )
    stderr_helper_match = re.search(
        r"^function Write-Utf8StandardError \{.*?^\}\n",
        security_source,
        flags=re.DOTALL | re.MULTILINE,
    )

    assert bootstrap_match is not None
    assert helper_match is not None
    assert stderr_helper_match is not None
    bootstrap = bootstrap_match.group("program")
    helper = helper_match.group(0)
    stderr_helper = stderr_helper_match.group(0)
    assert "[Console]::OpenStandardError()" in stderr_helper
    assert "$stream.Write($bytes, 0, $bytes.Length)" in stderr_helper
    assert "$stream.Flush()" in stderr_helper
    doctor_result_block = _doctor_result_block(security_source)
    assert len(doctor_result_block.encode("utf-8")) == 3278
    assert hashlib.sha256(doctor_result_block.encode("utf-8")).hexdigest().upper() == (
        "86CA7E580F3CBCEA25A178631CA3175BB127D8D7C96748BC1EB4C6231C6AD815"
    )
    frozen_invocations = re.findall(
        r"\$(?P<result>[A-Za-z][A-Za-z0-9]*) = Invoke-PythonInvocationEnvelope `\n"
        r"\s+-PythonPath \$venvPython `\n"
        r"\s+-Bootstrap \$pythonEnvelopeBootstrap `\n"
        r"\s+-InvocationBase64 \$(?P<variable>[A-Za-z][A-Za-z0-9]*)",
        security_source,
    )
    assert frozen_invocations == [
        ("trackedInvocation", "trackedInvocationBase64"),
        ("networkInvocation", "networkInvocationBase64"),
        ("warehouseInvocation", "warehouseInvocationBase64"),
        ("doctorInvocation", "doctorInvocationBase64"),
    ]
    assert "-c $pythonEnvelopeBootstrap" not in security_source
    assert "$invocationProgram | & $PythonPath" not in security_source
    for stream_transport_fragment in (
        '$startInfo.Arguments = "-I -S -B -X utf8 -"',
        "$startInfo.RedirectStandardInput = $true",
        "$startInfo.RedirectStandardOutput = $true",
        "$startInfo.RedirectStandardError = $true",
        "$startInfo.StandardOutputEncoding = $utf8NoBom",
        "$startInfo.StandardErrorEncoding = $utf8NoBom",
        "$invocationBytes = $utf8NoBom.GetBytes($invocationProgram)",
        "$stdinWriteChunkByteCount = 65536",
        "while ($confirmedStdinByteCount -lt $invocationBytes.Length)",
        "$process.StandardInput.BaseStream.Write(",
        "$process.StandardInput.BaseStream.Flush()",
        "$process.StandardOutput.ReadToEndAsync()",
        "$process.StandardError.ReadToEndAsync()",
        "$process.StandardInput.Close()",
        "$process.WaitForExit()",
        "$transportFailureExitWaitMilliseconds = 5000",
        "$transportFailureDrainWaitMilliseconds = 5000",
        'schema = "mrie.security_python_transport_failure.v1"',
        "confirmed_stdin_bytes = [long]$confirmedStdinByteCount",
        "standard_error_text_utf8_base64 = [Convert]::ToBase64String(",
        "ExitCode = [int]$process.ExitCode",
    ):
        assert stream_transport_fragment in helper
    assert "StandardInputEncoding" not in helper
    assert helper.index("$invocationBytes = $utf8NoBom.GetBytes($invocationProgram)") < (
        helper.index("$process.Start()")
    )
    assert "\"_mrie_security_invocation_envelope_base64 = '$InvocationBase64'\"" in security_source
    assert "envelope_base64 = _mrie_security_invocation_envelope_base64" in bootstrap
    assert "sys.stdin.read()" not in bootstrap

    def run_invocation_program(
        filename: str,
        program: str,
    ) -> subprocess.CompletedProcess[str]:
        harness_path = tmp_path / filename
        harness_path.write_bytes(b"\xef\xbb\xbf" + program.replace("\n", "\r\n").encode("utf-8"))
        command = _windows_powershell_file_command(harness_path)
        assert _windows_process_command_line_length(command) <= WINDOWS_PROCESS_COMMAND_LINE_LIMIT
        return _run_windows_powershell_file(harness_path)

    def invocation_base64(python_source: str) -> str:
        python_source_base64 = base64.b64encode(python_source.encode("utf-8")).decode("ascii")
        invocation_envelope = json.dumps(
            {
                "argv": [],
                "program_base64": python_source_base64,
                "schema": "mrie.security_python_invocation.v1",
                "stdin_text": "",
            },
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        )
        return base64.b64encode(invocation_envelope.encode("utf-8")).decode("ascii")

    success_source = '''import json
message = """line one
line two"""
payload = {"double": 'single', "message": message, "unicode": "em dash — café"}
print(json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")))
'''
    python_path = str(ROOT / ".venv" / "Scripts" / "python.exe").replace("'", "''")
    success_program = rf"""$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
{helper}
$pythonEnvelopeBootstrap = @'
{bootstrap}
'@
$result = Invoke-PythonInvocationEnvelope `
    -PythonPath '{python_path}' `
    -Bootstrap $pythonEnvelopeBootstrap `
    -InvocationBase64 '{invocation_base64(success_source)}'
if ($result.ExitCode -ne 0) {{ throw "Unexpected success-path exit code." }}
if ($result.StandardError.Length -ne 0) {{ throw "Unexpected success-path standard error." }}
[Console]::Out.Write(
    [Convert]::ToBase64String(
        [Text.Encoding]::UTF8.GetBytes($result.StandardOutput)
    )
)
"""
    success = run_invocation_program("python-transport-success.ps1", success_program)

    assert success.returncode == 0, success.stderr
    assert success.stderr == ""
    success_output = base64.b64decode(success.stdout).decode("utf-8")
    assert json.loads(success_output) == {
        "double": "single",
        "message": "line one\nline two",
        "unicode": "em dash — café",
    }

    failure_source = """import sys
sys.stderr.write("failure — café")
raise SystemExit(23)
"""
    failure_program = rf"""$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
{helper}
$pythonEnvelopeBootstrap = @'
{bootstrap}
'@
$result = Invoke-PythonInvocationEnvelope `
    -PythonPath '{python_path}' `
    -Bootstrap $pythonEnvelopeBootstrap `
    -InvocationBase64 '{invocation_base64(failure_source)}'
if ($result.ExitCode -ne 23) {{ throw "Unexpected failure-path exit code." }}
if ($result.StandardOutput.Length -ne 0) {{ throw "Unexpected failure-path standard output." }}
if ($result.StandardError.Length -eq 0) {{ throw "Expected failure-path standard error." }}
[Console]::Error.Write(
    [Convert]::ToBase64String(
        [Text.Encoding]::UTF8.GetBytes($result.StandardError)
    )
)
exit $result.ExitCode
"""
    failure = run_invocation_program("python-transport-nonzero.ps1", failure_program)

    assert failure.returncode == 23
    assert failure.stdout == ""
    assert base64.b64decode(failure.stderr).decode("utf-8") == "failure — café"

    scale_source = 'print("production-scale transport passed")\n'
    scale_program = rf"""$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
{helper}
$pythonEnvelopeBootstrap = @'
{bootstrap}
'@
$productionScaleBootstrap = $pythonEnvelopeBootstrap + "`n#" + ("x" * 1700000)
if ($productionScaleBootstrap.Length -le 1616086) {{
    throw "Production-scale bootstrap did not exceed Candidate 77's invocation size."
}}
$result = Invoke-PythonInvocationEnvelope `
    -PythonPath '{python_path}' `
    -Bootstrap $productionScaleBootstrap `
    -InvocationBase64 '{invocation_base64(scale_source)}'
if ($result.ExitCode -ne 0) {{ throw "Unexpected production-scale exit code." }}
if ($result.StandardError.Length -ne 0) {{ throw "Unexpected production-scale standard error." }}
[Console]::Out.Write($result.StandardOutput)
"""
    scale = run_invocation_program("python-transport-production-scale.ps1", scale_program)

    assert scale.returncode == 0, scale.stderr
    assert scale.stderr == ""
    assert scale.stdout.strip() == "production-scale transport passed"

    powershell_path = str(POWERSHELL).replace("'", "''")
    early_exit_invocation = invocation_base64("print('unreachable')\n")
    early_exit_program = rf"""$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
{helper}
$earlyExitBootstrap = "if :`n#" + ("x" * 2097152)
$transportMessage = $null
try {{
    $null = Invoke-PythonInvocationEnvelope `
        -PythonPath '{powershell_path}' `
        -Bootstrap $earlyExitBootstrap `
        -InvocationBase64 '{early_exit_invocation}'
}}
catch {{
    $transportMessage = [string]$_.Exception.Message
}}
if ([string]::IsNullOrWhiteSpace($transportMessage)) {{
    throw "Early child exit did not produce a structured transport failure."
}}
[Console]::Out.Write(
    [Convert]::ToBase64String(
        [Text.Encoding]::UTF8.GetBytes($transportMessage)
    )
)
"""
    early_exit = run_invocation_program("python-transport-early-exit.ps1", early_exit_program)

    assert early_exit.returncode == 0, early_exit.stderr
    assert early_exit.stderr == ""
    transport_message = base64.b64decode(early_exit.stdout).decode("utf-8")
    transport_prefix = "Security Python invocation transport failed: "
    assert transport_message.startswith(transport_prefix)
    transport_failure = json.loads(transport_message.removeprefix(transport_prefix))
    assert transport_failure["schema"] == "mrie.security_python_transport_failure.v1"
    assert transport_failure["stage"] == "STDIN_WRITE"
    assert transport_failure["confirmed_stdin_bytes"] < transport_failure["invocation_bytes"]
    assert transport_failure["invocation_bytes"] > 2 * 1024 * 1024
    assert transport_failure["child_reaped"] is True
    assert isinstance(transport_failure["child_exit_code"], int)
    assert transport_failure["stdout_drain"] == "COMPLETE"
    assert transport_failure["stderr_drain"] == "COMPLETE"
    assert transport_failure["exception_type"] == "System.IO.IOException"
    child_stderr = base64.b64decode(transport_failure["standard_error_text_utf8_base64"])
    assert child_stderr

    def run_doctor_result_block(
        result_block: str,
        standard_output: str,
        standard_error: str,
    ) -> subprocess.CompletedProcess[bytes]:
        encoded_output = base64.b64encode(standard_output.encode("utf-8")).decode("ascii")
        encoded_error = base64.b64encode(standard_error.encode("utf-8")).decode("ascii")
        program = (
            '$ErrorActionPreference = "Stop"\n'
            "Set-StrictMode -Version Latest\n"
            "[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false, $true)\n"
            "$utf8 = New-Object System.Text.UTF8Encoding($false, $true)\n"
            + stderr_helper
            + "$doctorInvocation = [pscustomobject]@{\n"
            "    ExitCode = 23\n"
            "    StandardOutput = [Text.Encoding]::UTF8.GetString("
            f'[Convert]::FromBase64String("{encoded_output}"))\n'
            "    StandardError = [Text.Encoding]::UTF8.GetString("
            f'[Convert]::FromBase64String("{encoded_error}"))\n'
            "}\n"
            "try {\n" + result_block + '\n[Console]::Out.Write("CONTINUED-AFTER-NONZERO-DOCTOR")\n'
            "}\n"
            "catch {\n"
            '    Write-Utf8StandardError -Text ("HARNESS-THROW:" + $_.Exception.Message + "`r`n")\n'
            "    exit 23\n"
            "}\n"
        )
        harness_path = tmp_path / "doctor-result-harness.ps1"
        harness_path.write_bytes(program.replace("\n", "\r\n").encode("ascii"))
        command = _windows_powershell_file_command(harness_path)
        assert _windows_process_command_line_length(command) <= WINDOWS_PROCESS_COMMAND_LINE_LIMIT
        return subprocess.run(
            command,
            cwd=ROOT,
            env=WINDOWS_POWERSHELL_ENV,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            check=False,
            timeout=10,
        )

    doctor_stdout = (
        json.dumps(
            {
                "checks": [
                    {
                        "explanation": "phase anchor failed — café",
                        "identifier": "phase.current",
                        "status": "FAIL",
                    },
                    {
                        "explanation": "configuration failed 雪",
                        "identifier": "config.valid",
                        "status": "FAIL",
                    },
                ],
                "counts": {"FAIL": 2, "INFO": 0, "PASS": 34, "WARN": 0},
            },
            ensure_ascii=False,
            separators=(",", ":"),
        )
        + "\r\n"
    )
    doctor_stderr = "DOCTOR-STDERR-Ω\r\n"
    exact_doctor = run_doctor_result_block(
        doctor_result_block,
        doctor_stdout,
        doctor_stderr,
    )
    expected_diagnostic = (
        '\r\nDoctor failing check identifiers: ["phase.current","config.valid"]\r\n'
    )

    assert exact_doctor.returncode != 0
    assert exact_doctor.stdout == doctor_stdout.encode("utf-8")
    assert exact_doctor.stderr == (
        doctor_stderr
        + expected_diagnostic
        + "HARNESS-THROW:Doctor failed during security verification.\r\n"
    ).encode("utf-8")
    assert b"CONTINUED-AFTER-NONZERO-DOCTOR" not in exact_doctor.stdout

    stdout_replay = (
        "        if ($doctorInvocation.StandardOutput) {\n"
        "            [Console]::Out.Write($doctorInvocation.StandardOutput)\n"
        "        }\n"
    )
    without_stdout = _replace_once(doctor_result_block, stdout_replay, "")
    missing_stdout = run_doctor_result_block(without_stdout, doctor_stdout, doctor_stderr)
    assert missing_stdout.returncode != 0
    assert missing_stdout.stdout == b""

    stderr_replay = (
        "        if ($doctorInvocation.StandardError) {\n"
        "            Write-Utf8StandardError -Text $doctorInvocation.StandardError\n"
        "        }\n"
    )
    without_stderr = _replace_once(doctor_result_block, stderr_replay, "")
    missing_stderr = run_doctor_result_block(without_stderr, doctor_stdout, doctor_stderr)
    assert missing_stderr.returncode != 0
    assert not missing_stderr.stderr.startswith(doctor_stderr.encode("utf-8"))

    without_identifier_collection = _replace_once(
        doctor_result_block,
        "                    $doctorFailIdentifiers += $doctorFailIdentifier\n",
        "",
    )
    missing_identifiers = run_doctor_result_block(
        without_identifier_collection,
        doctor_stdout,
        doctor_stderr,
    )
    assert missing_identifiers.returncode != 0
    assert b"Doctor failing check identifiers:" not in missing_identifiers.stderr
    assert b"Doctor failing-check diagnostics unavailable or invalid." in (
        missing_identifiers.stderr
    )

    bypassed_nonzero = _replace_once(
        doctor_result_block,
        "    if ($doctorInvocation.ExitCode -ne 0) {",
        "    if ($false) {",
    )
    healthy_stdout = '{"checks":[],"counts":{"FAIL":0}}\r\n'
    bypassed = run_doctor_result_block(bypassed_nonzero, healthy_stdout, "")
    assert bypassed.returncode == 0
    assert bypassed.stdout == b"CONTINUED-AFTER-NONZERO-DOCTOR"


def test_ir_s1_mode_is_propagated_through_security_gate() -> None:
    script = SECURITY_SCRIPT.read_text(encoding="utf-8")
    coordinator_source = COORDINATOR_SCRIPT.read_text(encoding="utf-8")
    coordinator_allowlist = _entry_allowlist(
        script, "scripts/invoke_ir_r1_offline_verification.ps1"
    )
    broker_allowlist = _entry_allowlist(script, "scripts/ir_r1_no_egress_broker.ps1")
    coordinator_inventory = _powershell_command_inventory(COORDINATOR_SCRIPT)
    broker_inventory = _powershell_command_inventory(BROKER_SCRIPT)

    assert "[switch]$IrS1OfflineVerification" in script
    assert "$IrI1OfflineVerification -and $IrS1OfflineVerification" in script
    assert "$IrI1OfflineVerification -or $IrS1OfflineVerification" in script
    assert '$doctorBoundaryArgs += "--offline-no-protected-data"' in script
    assert "Test-IrS1EntryContracts" in script
    assert "Test-IrS1CleanState" in script
    assert 'Parameters = @("Mode", "Scenario", "RehearsalId", "UnexpectedArguments")' in script
    assert 'Parameters = @("Mode", "RequestPath", "UnexpectedArguments")' in script
    assert "GuardTreeWithInventory($scriptsRoot)" in script
    assert "GuardTreeWithInventory($testsRoot)" in script
    assert "GuardTreeWithInventory($irS1BoundaryBase)" in script
    assert "dynamic or unresolved command invocation" in script
    runtime_path_guard_results = _runtime_path_guard_contract_results(coordinator_source)
    assert len(runtime_path_guard_results) == 7
    assert len({name for name, _passed in runtime_path_guard_results}) == 7
    runtime_path_guard_failures = tuple(
        name for name, passed in runtime_path_guard_results if not passed
    )
    assert not runtime_path_guard_failures, runtime_path_guard_failures
    broker_operand = "[System.IO.Path]::GetFullPath($brokerInterpreterPath)"
    child_operand = "[System.IO.Path]::GetFullPath($syntheticChildPath)"
    expected_operand = "[System.IO.Path]::GetFullPath($expectedWindowsPowerShell)"
    guard_open = """if (
    -not [string]::Equals(
        [System.IO.Path]::GetFullPath($brokerInterpreterPath),
        [System.IO.Path]::GetFullPath($expectedWindowsPowerShell),
        [System.StringComparison]::OrdinalIgnoreCase
    ) -or
    -not [string]::Equals(
        [System.IO.Path]::GetFullPath($syntheticChildPath),
        [System.IO.Path]::GetFullPath($expectedWindowsPowerShell),
        [System.StringComparison]::OrdinalIgnoreCase
    )
) {
    throw "The Windows PowerShell runtime identity is invalid."
}"""
    indented_guard = "\n".join(f"    {line}" for line in guard_open.splitlines())
    guard_counterfactuals = {
        "self_comparison": _replace_once(
            coordinator_source,
            f"        {broker_operand},\n        {expected_operand},",
            f"        {expected_operand},\n        {expected_operand},",
        ),
        "duplicated_operand": _replace_once(
            coordinator_source,
            f"        {child_operand},\n        {expected_operand},",
            f"        {broker_operand},\n        {expected_operand},",
        ),
        "swapped_operand": _replace_once(
            coordinator_source,
            f"        {broker_operand},\n        {expected_operand},",
            f"        {expected_operand},\n        {broker_operand},",
        ),
        "missing_negation": _replace_once(
            coordinator_source,
            "    -not [string]::Equals(\n"
            "        [System.IO.Path]::GetFullPath($brokerInterpreterPath),\n",
            "    [string]::Equals(\n"
            "        [System.IO.Path]::GetFullPath($brokerInterpreterPath),\n",
        ),
        "and_instead_of_or": _replace_once(
            coordinator_source,
            "    ) -or\n"
            "    -not [string]::Equals(\n"
            "        [System.IO.Path]::GetFullPath($syntheticChildPath),\n",
            "    ) -and\n"
            "    -not [string]::Equals(\n"
            "        [System.IO.Path]::GetFullPath($syntheticChildPath),\n",
        ),
        "unconditional_acceptance": _replace_once(
            coordinator_source,
            guard_open,
            'if ($false) {\n    throw "The Windows PowerShell runtime identity is invalid."\n}',
        ),
        "unconditional_rejection": _replace_once(
            coordinator_source,
            guard_open,
            'if ($true) {\n    throw "The Windows PowerShell runtime identity is invalid."\n}',
        ),
        "moved_below_top_level": _replace_once(
            coordinator_source,
            guard_open,
            f"if ($true) {{\n{indented_guard}\n}}",
        ),
        "unreachable": _replace_once(
            coordinator_source,
            guard_open,
            f"if ($false) {{\n{indented_guard}\n}}",
        ),
        "pre_anchor_return": _replace_once(
            coordinator_source,
            "$script:retainedIdentityReuses = 0\n",
            "return\n$script:retainedIdentityReuses = 0\n",
        ),
        "pre_anchor_exit": _replace_once(
            coordinator_source,
            "$script:retainedIdentityReuses = 0\n",
            "exit 0\n$script:retainedIdentityReuses = 0\n",
        ),
        "pre_anchor_environment_exit": _replace_once(
            coordinator_source,
            "$script:retainedIdentityReuses = 0\n",
            "[System.Environment]::Exit(0)\n$script:retainedIdentityReuses = 0\n",
        ),
        "pre_anchor_subexpression_return": _replace_once(
            coordinator_source,
            "$script:retainedIdentityReuses = 0\n",
            "$null = $(return)\n$script:retainedIdentityReuses = 0\n",
        ),
        "pre_anchor_swallowing_trap": _replace_once(
            coordinator_source,
            "$script:retainedIdentityReuses = 0\n",
            "trap { continue }\n$script:retainedIdentityReuses = 0\n",
        ),
        "same_slot_throw": _replace_once(
            coordinator_source,
            "$script:retainedIdentityReleases = 0",
            'throw "guard unreachable"',
        ),
        "same_slot_while": _replace_once(
            coordinator_source,
            "$script:retainedIdentityReleases = 0",
            "while ($true) { }",
        ),
        "same_slot_environment_exit": _replace_once(
            coordinator_source,
            "$script:retainedIdentityReleases = 0",
            "[Environment]::Exit(0)",
        ),
        "assignment_wrapped_environment_exit": _replace_once(
            coordinator_source,
            "$script:retainedIdentityReleases = 0",
            "$script:retainedIdentityReleases = [Environment]::Exit(0)",
        ),
        "assignment_wrapped_throw": _replace_once(
            coordinator_source,
            "$script:retainedIdentityReleases = 0",
            '$script:retainedIdentityReleases = $(throw "guard unreachable")',
        ),
        "assignment_wrapped_while": _replace_once(
            coordinator_source,
            "$script:retainedIdentityReleases = 0",
            "$script:retainedIdentityReleases = $(while ($true) { })",
        ),
        "assignment_wrapped_undefined_variable": _replace_once(
            coordinator_source,
            "$script:retainedIdentityReleases = 0",
            "$script:retainedIdentityReleases = $undefinedBeforeGuard",
        ),
        "assignment_wrapped_divide_by_zero": _replace_once(
            coordinator_source,
            "$script:retainedIdentityReleases = 0",
            "$script:retainedIdentityReleases = 1 / 0",
        ),
        "same_slot_constant_false_target": _replace_once(
            coordinator_source,
            "$pathIdentityRegistry = New-Object",
            "$false = New-Object",
        ),
        "same_slot_readonly_pid_target": _replace_once(
            coordinator_source,
            "$pathIdentityRegistry = New-Object",
            "$PID = New-Object",
        ),
        "assignment_wrapped_false_if_project_root": _replace_once(
            coordinator_source,
            '$projectRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path',
            "$projectRoot = if ($false) {\n"
            '    (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path\n'
            "}\nelse {\n    $null\n}",
        ),
        "assignment_wrapped_readonly_pshome_target": _replace_once(
            coordinator_source,
            "$stateRoot = $null",
            "$stateRoot = @($PSHOME = $null)",
        ),
        "expected_root_array": _replace_once(
            coordinator_source,
            r'$expectedRoot = "C:\Projects\Market Rotation Intelligence Engine"',
            "$expectedRoot = @()",
        ),
        "terminating_unexpected_arguments_default": _replace_once(
            coordinator_source,
            "[object[]]$UnexpectedArguments = @()",
            '[object[]]$UnexpectedArguments = $(throw "guard unreachable")',
        ),
        "validate_mode_drift": _replace_once(
            coordinator_source,
            '[ValidateSet("REHEARSE_TOOL")]',
            '[ValidateSet("NEVER")]',
        ),
        "using_module_before_guard": _replace_once(
            coordinator_source,
            "[CmdletBinding()]",
            "using module '.\\definitely-missing-ir-s1-module.psm1'\n[CmdletBinding()]",
        ),
        "named_begin_exit_before_end": _replace_once(
            coordinator_source,
            ')\n\n$ErrorActionPreference = "Stop"',
            ')\n\nbegin { exit 0 }\nend {\n$ErrorActionPreference = "Stop"',
        )
        + "\n}",
        "surrounding_false_block": _replace_once(
            _replace_once(
                coordinator_source,
                "$script:retainedIdentityReuses = 0\n",
                "if ($false) {\n$script:retainedIdentityReuses = 0\n",
            ),
            "\nfunction Assert-NoReparseChain {",
            "\n}\nfunction Assert-NoReparseChain {",
        ),
        "surrounding_true_block": _replace_once(
            _replace_once(
                coordinator_source,
                "$script:retainedIdentityReuses = 0\n",
                "if ($true) {\n$script:retainedIdentityReuses = 0\n",
            ),
            "\nfunction Assert-NoReparseChain {",
            "\n}\nfunction Assert-NoReparseChain {",
        ),
        "surrounding_swallowing_handler": _replace_once(
            _replace_once(
                coordinator_source,
                "$script:retainedIdentityReuses = 0\n",
                "try {\n$script:retainedIdentityReuses = 0\n",
            ),
            "\nfunction Assert-NoReparseChain {",
            "\n}\ncatch {\n    continue\n}\nfunction Assert-NoReparseChain {",
        ),
    }
    runtime_ast_counterfactuals = {
        "same_slot_throw",
        "same_slot_while",
        "same_slot_environment_exit",
        "assignment_wrapped_environment_exit",
        "assignment_wrapped_throw",
        "assignment_wrapped_while",
        "assignment_wrapped_undefined_variable",
        "assignment_wrapped_divide_by_zero",
        "same_slot_constant_false_target",
        "same_slot_readonly_pid_target",
        "assignment_wrapped_false_if_project_root",
        "assignment_wrapped_readonly_pshome_target",
        "expected_root_array",
        "terminating_unexpected_arguments_default",
        "validate_mode_drift",
        "using_module_before_guard",
        "named_begin_exit_before_end",
    }
    assert len(guard_counterfactuals) == 34
    for case_name, mutated_coordinator in guard_counterfactuals.items():
        if case_name in runtime_ast_counterfactuals:
            ast_state = _powershell_runtime_guard_ast_state(mutated_coordinator)
            assert ast_state == "INEXACT", f"{case_name} AST: {ast_state}"
        state = _runtime_path_guard_contract_state(mutated_coordinator)
        assert state == "INEXACT", f"{case_name}: {state}"
    paramblock_pin = """    if (
        $paramBlockBytes.Length -ne 1964 -or
        $paramBlockSha256 -cne
        '9C4CCFECF2B6232209A1532E7B2827279E253DA6C87919FBB4B0AF736CD248B5'
    ) {
        $state = "INEXACT"
    }
"""
    parser_without_paramblock_pin = _replace_once(
        POWERSHELL_RUNTIME_GUARD_AST_PROGRAM,
        paramblock_pin,
        "",
    )
    parameter_semantic_counterfactuals = {
        "validate_mode_drift_after_paramblock_pin_removal": guard_counterfactuals[
            "validate_mode_drift"
        ],
        "validate_scenario_drift_after_paramblock_pin_removal": _replace_once(
            coordinator_source,
            '[ValidateSet(\n        "success",\n        "mutate_then_throw",',
            '[ValidateSet(\n        "never",\n        "mutate_then_throw",',
        ),
        "validate_pattern_drift_after_paramblock_pin_removal": _replace_once(
            coordinator_source,
            '[ValidatePattern("^[a-z0-9](?:[a-z0-9-]{0,46}[a-z0-9])?$")]',
            '[ValidatePattern(".*")]',
        ),
        "parameter_flag_drift_after_paramblock_pin_removal": _replace_once(
            coordinator_source,
            """    [Parameter(Mandatory = $true)]
    [ValidateSet("REHEARSE_TOOL")]""",
            """    [Parameter(ValueFromPipeline = $true)]
    [ValidateSet("REHEARSE_TOOL")]""",
        ),
        "merged_nul_scenario_after_paramblock_pin_removal": _replace_once(
            coordinator_source,
            '        "success",\n        "mutate_then_throw",',
            '        "success`0mutate_then_throw",',
        ),
        "remaining_arguments_flag_drift_after_paramblock_pin_removal": _replace_once(
            coordinator_source,
            "[Parameter(ValueFromRemainingArguments = $true)]",
            "[Parameter(Mandatory = $true)]",
        ),
        "validate_pattern_type_shadow_after_paramblock_pin_removal": coordinator_source
        + "\nclass ValidatePattern : System.Attribute { "
        "ValidatePattern([string] $value) {} }\n",
        "parameter_type_shadow_after_paramblock_pin_removal": coordinator_source
        + "\nclass Parameter : System.Attribute { [bool] $Mandatory }\n",
        "cmdlet_binding_type_shadow_after_paramblock_pin_removal": coordinator_source
        + "\nclass CmdletBinding : System.Attribute {}\n",
    }
    assert len(parameter_semantic_counterfactuals) == 9
    for case_name, mutated_coordinator in parameter_semantic_counterfactuals.items():
        ast_state = _powershell_runtime_guard_ast_state(
            mutated_coordinator,
            parser_program=parser_without_paramblock_pin,
        )
        assert ast_state == "INEXACT", f"{case_name} AST: {ast_state}"
    assert len(coordinator_allowlist) == len(set(coordinator_allowlist)) == 37
    assert "Get-FileSha256" not in coordinator_allowlist
    assert "Get-FileSha256" in broker_allowlist
    assert set(coordinator_allowlist) == set(coordinator_inventory)
    assert len(broker_allowlist) == len(set(broker_allowlist)) == 81
    assert set(broker_allowlist) == set(broker_inventory)
    assert "Get-IrS1RecordContractManifest" in coordinator_allowlist
    assert "New-GoverningIdentityRecord" in coordinator_allowlist
    assert "Add-CheckedMonotonicTicks" in coordinator_allowlist
    assert "ConvertTo-CheckedMonotonicTicks" in coordinator_allowlist
    assert "Assert-IrS1CapacityContract" in coordinator_allowlist
    assert "Assert-IrS1StateCapacity" in coordinator_allowlist
    assert "New-IrS1CanonicalCapacitySentinel" in coordinator_allowlist
    assert "Get-IrS1CapacityContract" in coordinator_allowlist
    assert {
        "Add-CheckedMonotonicTicks",
        "Add-CoordinatorCommandEvidence",
        "Add-EvidenceProvenance",
        "Assert-FakePolicyBackend",
        "Assert-IrS1BatchCapacity",
        "Assert-IrS1CapacityContract",
        "Assert-IrS1RetainedIdentityCapacity",
        "Assert-IrS1SampleCapacity",
        "Assert-IrS1StateCapacity",
        "ConvertTo-BrokerDiagnosticScalarMessage",
        "Get-FakePolicyFingerprints",
        "Get-IrS1RecordContractManifest",
        "Get-IrS1CapacityContract",
        "Invoke-CommandTimeoutContainment",
        "Invoke-CommandTimeoutOutcome",
        "Assert-ValidStopRequest",
        "Invoke-ContinuousChildMonitoring",
        "Invoke-FakeDriftInjection",
        "Invoke-FakePolicyTamperProof",
        "Invoke-SyntheticCapacityBoundarySamples",
        "New-BrokerFailureDiagnostic",
        "New-DriftedFakeBackend",
        "New-CommandTimeoutResult",
        "New-IrS1CanonicalCapacitySentinel",
        "New-ActiveCommandDeadlineContext",
        "New-FakeMutationOperation",
        "New-FakeRule",
        "Release-RetainedPathIdentity",
        "Remove-ExactSyntheticDestination",
        "Resolve-RecordContract",
        "Wait-ForCommandPathOrLoss",
        "Write-ContinuousRevalidationSample",
        "Write-ContinuousRevalidationBatch",
        "Write-BrokerFailureDiagnosticToStandardError",
        "Resolve-ActiveCommandDeadline",
        "Use-DeadlineTransitionPermit",
        "Wait-UntilIrS1MonotonicTicks",
        "Write-FakeRuleDisposition",
        "Write-MonitorOverrunEvidence",
    }.issubset(broker_allowlist)
    assert _frozen_file_contracts(script) == FROZEN_CORE_IDENTITIES
    for relative_path, (expected_byte_count, expected_sha256) in FROZEN_CORE_IDENTITIES.items():
        content = (ROOT / relative_path).read_bytes()
        assert len(content) == expected_byte_count
        assert hashlib.sha256(content).hexdigest().upper() == expected_sha256
    for current_schema in (
        "mrie.ir_s1_host_boundary_authorization_payload.v7",
        "mrie.ir_s1_candidate_identities.v2",
        "mrie.ir_s1_governing_identity_manifest.v1",
        "mrie.ir_s1_project_local_fake_policy.v2",
        "mrie.ir_s1_fake_active_store.v1",
        "mrie.ir_s1_fake_active_store_rule.v1",
        "mrie.ir_s1_fake_effective_policy.v1",
        "mrie.ir_s1_fake_mutation_intent.v3",
        "mrie.ir_s1_fake_rule_disposition.v3",
        "mrie.ir_s1_fake_rule_final_success.v1",
        "mrie.ir_s1_command_deadline.v5",
        "mrie.ir_s1_command_timeout_observed.v5",
        "mrie.ir_s1_bounded_command_output.v3",
        "mrie.ir_s1_command_complete.v3",
        "mrie.ir_s1_start_lease.v3",
        "mrie.ir_s1_fake_policy_cleanup.v4",
        "mrie.ir_s1_broker_cleanup_ready.v3",
        "mrie.ir_s1_continuous_revalidation_batch.v2",
        "mrie.ir_s1_evidence_inventory.v3",
        "mrie.ir_s1_monitor_overrun.v6",
        "mrie.ir_s1_boundary_tool_rehearsal.v8",
    ):
        assert current_schema in script
    assert "$payload.record_contract_count -ne 41" in script
    assert "$payload.governing_identity_count -ne 22" in script
    assert '"unexpected_evidence_artifact"' in script
    assert '"identity_manifest_mismatch"' in script
    assert '"parent_death_before_barrier"' in script
    assert '"continuous_profile_drift"' in script
    assert '$expectedRemaining = if ($scenario -ceq "mutate_then_throw")' in script
    assert '$pending.disposition -cne "PENDING_OR_UNKNOWN"' in script
    assert '$finalSuccess.disposition -cne "CREATED_EXACT_FAKE_RULE"' in script
    for deadline_verifier_fragment in (
        "$payload.command_maximum_duration_milliseconds -ne 10000",
        '$deadline.schema -cne "mrie.ir_s1_command_deadline.v5"',
        '$lease.schema -cne "mrie.ir_s1_start_lease.v3"',
        '$continuous.schema -cne "mrie.ir_s1_continuous_revalidation_batch.v2"',
        "$perCommandSampleCounts = @{}",
        "$priorContinuousCommandOrdinal = 0",
        "$capacityFixtureExpectedBatchSampleCounts = @(19, 1, 19, 1)",
        "$capacityFixtureExpectedBatchCommandOrdinals = @(1, 1, 2, 2)",
        '$scenario -ceq "fast_schedule_capacity_boundary"',
        "$expectedMaximumBatchesPerCommand",
        "$sample.command_sample_count -ne",
        "($priorCommandSampleCount + $sampleIndex)",
        "$commandBatchCount -gt 2",
        "$commandBatchCount -gt $expectedMaximumBatchesPerCommand",
        "$commandSampleTotal -gt 20",
        "$continuous.sample_count -gt 20",
        "$continuous.command_ordinal -lt $priorContinuousCommandOrdinal",
        "$continuousPaths.Count -ne 4",
        '$timeoutRecord.schema -cne "mrie.ir_s1_command_timeout_observed.v5"',
        "$timeoutRecord.uncommitted_tail_count -ge 20",
        "Get-IrS1CanonicalSha256 -Value $sequenceProof",
        "Assert-IrS1TimeoutPropagation -Record $terminal",
        '$terminal.schema -cne "mrie.ir_s1_boundary_tool_rehearsal.v8"',
        "$terminal.uncommitted_tail_count -ge 20",
        '$fakeCleanup.schema -cne "mrie.ir_s1_fake_policy_cleanup.v4"',
        '$brokerCleanupReady.schema -cne "mrie.ir_s1_broker_cleanup_ready.v3"',
        '$monitorOverrun.schema -cne "mrie.ir_s1_monitor_overrun.v6"',
        "$priorContinuousCommandOrdinal = [int]$continuous.command_ordinal",
    ):
        assert deadline_verifier_fragment in script
    for stale_capacity_bound in (
        "$capacityFixtureExpectedBatchSampleCounts = @(10, 10, 10, 10)",
        "$commandBatchCount -gt 20",
        "$sample.command_sample_count -lt 1",
        "$sample.command_sample_count -gt 20",
        "$continuous.sample_count -gt 19",
        "$timeoutRecord.uncommitted_tail_count -ge 19",
        "$terminal.uncommitted_tail_count -ge 19",
    ):
        assert stale_capacity_bound not in script


def test_ir_s1_security_initializes_strict_utf8_before_canonical_use() -> None:
    source = SECURITY_SCRIPT.read_text(encoding="utf-8")
    initialization = "$utf8 = New-Object System.Text.UTF8Encoding($false, $true)"
    exact_utf8_contexts = (
        "$bytes = $utf8.GetBytes($Text)",
        "'exception_message_sha256 = Get-Sha256Hex -Bytes ($utf8.GetBytes($normalizedMessage))'",
        "$brokerDiagnosticConstructorText.Contains('$utf8.GetBytes($originalMessage)')",
        "return $utf8.GetBytes((ConvertTo-IrS1CanonicalJson -Value $Value))",
        "$manifestBytes = $utf8.GetBytes(",
        "(Get-IrS1Sha256 -Bytes $utf8.GetBytes($expectedFailureMessage))",
    )

    assert source.count(initialization) == 1
    assert source.count("$utf8.GetBytes") == len(exact_utf8_contexts) == 6
    assert all(source.count(context) == 1 for context in exact_utf8_contexts)
    assert source.count("Assert-IrS1CanonicalJsonKnownAnswers") == 2

    strict_mode = source.index("Set-StrictMode -Version Latest")
    utf8_initialization = source.index(initialization)
    stderr_byte_use = source.index("$bytes = $utf8.GetBytes($Text)")
    canonical_byte_use = source.index(
        "return $utf8.GetBytes((ConvertTo-IrS1CanonicalJson -Value $Value))"
    )
    known_answer_evaluation = source.index(
        "\n        Assert-IrS1CanonicalJsonKnownAnswers\n",
        canonical_byte_use,
    )
    entry_contract_evaluation = source.index(
        "\n        Test-IrS1EntryContracts\n",
        known_answer_evaluation,
    )
    utf8_context_indexes = tuple(source.index(context) for context in exact_utf8_contexts)

    assert (
        strict_mode
        < utf8_initialization
        < stderr_byte_use
        == utf8_context_indexes[0]
        < canonical_byte_use
        == utf8_context_indexes[3]
        < entry_contract_evaluation
    )
    assert utf8_context_indexes == tuple(sorted(utf8_context_indexes))
    assert utf8_initialization < utf8_context_indexes[0]
    assert utf8_context_indexes[-1] < known_answer_evaluation < entry_contract_evaluation


def test_ir_s1_security_preserves_distinct_unicode_keys_and_all_serializers_use_exclusive_escapes() -> (
    None
):
    security_source = SECURITY_SCRIPT.read_text(encoding="utf-8")
    coordinator_source = COORDINATOR_SCRIPT.read_text(encoding="utf-8")
    broker_source = BROKER_SCRIPT.read_text(encoding="utf-8")
    ordinal_dictionary = (
        "$unicodeVector = [System.Collections.Generic.Dictionary[string, object]]::new(\n"
        "        [System.StringComparer]::Ordinal\n"
        "    )"
    )

    assert security_source.count(ordinal_dictionary) == 1
    assert '$unicodeVector = [ordered]@{ A = "ascii" }' not in security_source
    assert security_source.count('$unicodeVector["A"] = "ascii"') == 1
    assert security_source.count('$unicodeVector[$decomposedEAcute] = "decomposed"') == 1
    assert security_source.count('$unicodeVector[$precomposedEAcute] = "precomposed"') == 1

    serializers = []
    empty_collection_value_parameter = (
        "[Parameter(Mandatory = $true)][AllowNull()][AllowEmptyCollection()][object]$Value"
    )
    nested_collection_assignment = """            if ($isDictionary) {
                $entry = $Value[$key]
            }
            else {
                $entry = $Value.PSObject.Properties[$key].Value
            }
"""
    collapsing_nested_assignment = (
        "$entry = if ($isDictionary) { $Value[$key] } "
        "else { $Value.PSObject.Properties[$key].Value }"
    )
    for source in (security_source, coordinator_source, broker_source):
        assert source.count(empty_collection_value_parameter) == 2
        assert source.count(nested_collection_assignment) == 1
        assert collapsing_nested_assignment not in source
        string_start = source.index("    if ($Value -is [string]) {")
        string_end = source.index(
            "    if (\n        $Value -is [sbyte]",
            string_start,
        )
        string_serializer = source[string_start:string_end]
        serializers.append(re.sub(r"\s+", "", string_serializer))
        assert "switch ($unit)" not in string_serializer
        for unit in (8, 9, 10, 12, 13, 34, 92):
            assert string_serializer.count(f"if ($unit -eq {unit})") == 1
        assert string_serializer.count("continue") == 8
    assert serializers[1:] == serializers[:1] * 2


def test_ir_s1_candidate24_focused_gate_failure_path_is_behaviorally_bound(
    tmp_path: Path,
) -> None:
    check_source = CHECK_SCRIPT.read_text(encoding="utf-8")
    captured_process_function = _captured_process_function(check_source)
    focused_gate_function = _focused_pytest_gate_function(check_source)
    assert _candidate24_focused_gate_surface_is_exact(check_source)

    # Bind strict UTF-8 decoding and the explicit Windows CRLF-preservation contract
    # directly through the exact production capture helper.
    probe_path = tmp_path / "native stderr probe.py"
    probe_path.write_text(
        "import sys\n"
        'sys.stdout.write("STDOUT-雪\\nSTDOUT-TAIL\\n")\n'
        'sys.stderr.write("  + Exception Group Traceback Ω\\n")\n'
        'sys.stderr.write("STDERR-TAIL\\n")\n'
        "raise SystemExit(23)\n",
        encoding="utf-8",
        newline="\n",
    )
    harness_path = tmp_path / "captured process harness.ps1"
    encoded_python = base64.b64encode(str(ROOT / ".venv/Scripts/python.exe").encode()).decode()
    encoded_probe = base64.b64encode(str(probe_path).encode()).decode()
    encoded_root = base64.b64encode(str(ROOT).encode()).decode()
    harness_path.write_text(
        '$ErrorActionPreference = "Stop"\n'
        "Set-StrictMode -Version Latest\n"
        + captured_process_function
        + "\n"
        + f'$pythonPath = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("{encoded_python}"))\n'
        + f'$probePath = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("{encoded_probe}"))\n'
        + f'$workingDirectory = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("{encoded_root}"))\n'
        + "$result = Invoke-IrS1CapturedProcess -FilePath $pythonPath "
        + "-Arguments ('-I -X utf8 \"' + $probePath + '\"') -WorkingDirectory $workingDirectory\n"
        + "$payload = [ordered]@{\n"
        + "    exit_code = [int]$result.ExitCode\n"
        + "    stdout_base64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes([string]$result.StandardOutput))\n"
        + "    stderr_base64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes([string]$result.StandardError))\n"
        + "}\n"
        + "$payload | ConvertTo-Json -Compress\n",
        encoding="utf-8-sig",
        newline="\n",
    )
    completed = _run_windows_powershell_file(harness_path)

    assert completed.returncode == 0, completed.stderr
    assert completed.stderr == ""
    payload = json.loads(completed.stdout)
    assert payload["exit_code"] == 23
    assert base64.b64decode(payload["stdout_base64"]).decode() == ("STDOUT-雪\r\nSTDOUT-TAIL\r\n")
    assert base64.b64decode(payload["stderr_base64"]).decode() == (
        "  + Exception Group Traceback Ω\r\nSTDERR-TAIL\r\n"
    )

    assert check_source.count('$ErrorActionPreference = "Stop"') == 1
    assert "RedirectStandardOutput = $true" in captured_process_function
    assert "RedirectStandardError = $true" in captured_process_function
    assert captured_process_function.count("ReadToEndAsync()") == 2
    assert "WaitForExit()" in captured_process_function
    assert "ExitCode = [int]$process.ExitCode" in captured_process_function
    assert "StandardOutput = [string]$standardOutputTask.GetAwaiter().GetResult()" in (
        captured_process_function
    )
    assert "StandardError = [string]$standardErrorTask.GetAwaiter().GetResult()" in (
        captured_process_function
    )
    assert focused_gate_function.count("$focusedProcess = Invoke-IrS1CapturedProcess") == 1
    assert "& $venvPython -I -m pytest -q -r a" not in check_source
    assert "[System.IO.FileMode]::CreateNew" in focused_gate_function
    assert '".mrie-ir-s1-focused-"' in focused_gate_function
    assert "-I -X utf8 -m pytest" in focused_gate_function
    assert "Remove-Item -LiteralPath $focusedArgumentsPath -Force" in focused_gate_function
    assert focused_gate_function.count("$focusedExitCode = [int]$focusedProcess.ExitCode") == 1
    assert focused_gate_function.count("$focusedProcess.StandardOutput") == 1
    assert focused_gate_function.count("$focusedProcess.StandardError") == 1
    assert focused_gate_function.index("Write-Host -NoNewline $focusedStandardOutput") < (
        focused_gate_function.index("if ($focusedExitCode -ne 0)")
    )
    assert focused_gate_function.index("Write-Host -NoNewline $focusedStandardError") < (
        focused_gate_function.index("if ($focusedExitCode -ne 0)")
    )

    def run_focused_success_summary(
        case_root: Path,
        summary: str,
    ) -> subprocess.CompletedProcess[str]:
        case_root.mkdir(parents=True)
        case_harness = case_root / "focused success summary harness.ps1"
        encoded_case_root = base64.b64encode(str(case_root).encode()).decode()
        encoded_summary = base64.b64encode(summary.encode()).decode()
        case_harness.write_text(
            '$ErrorActionPreference = "Stop"\n'
            "Set-StrictMode -Version Latest\n"
            + "[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false, $true)\n"
            + "function Invoke-IrS1CapturedProcess {\n"
            + "    [CmdletBinding()]\n"
            + "    param(\n"
            + "        [Parameter(Mandatory = $true)][string]$FilePath,\n"
            + "        [Parameter(Mandatory = $true)][string]$Arguments,\n"
            + "        [Parameter(Mandatory = $true)][string]$WorkingDirectory\n"
            + "    )\n"
            + f'    $standardOutput = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("{encoded_summary}"))\n'
            + "    return [pscustomobject]@{\n"
            + "        ExitCode = 0\n"
            + "        StandardOutput = $standardOutput\n"
            + '        StandardError = ""\n'
            + "    }\n"
            + "}\n"
            + focused_gate_function
            + "\n"
            + f'$caseRoot = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("{encoded_case_root}"))\n'
            + "Invoke-IrS1FocusedPytestGate -FilePath 'stubbed-python.exe' "
            + "-WorkingDirectory $caseRoot -FocusedArguments @('-q') -ExpectedPassCount 1\n"
            + '[Console]::Out.Write("SUMMARY-ACCEPTED")\n',
            encoding="utf-8-sig",
            newline="\n",
        )
        return _run_windows_powershell_file(case_harness)

    for case_name, summary in (
        ("short duration", "1 passed in 0.01s\r\n"),
        ("long duration", "1 passed in 60.00s (0:01:00)\r\n"),
    ):
        success_root = tmp_path / case_name
        success = run_focused_success_summary(success_root, summary)
        assert success.returncode == 0, success.stderr
        assert success.stderr == ""
        assert "SUMMARY-ACCEPTED" in success.stdout
        assert not tuple(success_root.glob(".mrie-ir-s1-focused-*.args"))

    def run_focused_gate(case_root: Path, function_source: str) -> subprocess.CompletedProcess[str]:
        case_root.mkdir(parents=True)
        failing_test = case_root / "test_focused_failure_雪.py"
        failing_test.write_text(
            "import sys\n\n"
            "def test_focused_failure() -> None:\n"
            '    print("FOCUSED-STDOUT-雪", flush=True)\n'
            '    print("FOCUSED-STDERR-Ω", file=sys.stderr, flush=True)\n'
            '    raise AssertionError("candidate24 expected failure")\n',
            encoding="utf-8",
            newline="\n",
        )
        case_harness = case_root / "focused gate harness.ps1"
        encoded_case_python = base64.b64encode(
            str(ROOT / ".venv/Scripts/python.exe").encode()
        ).decode()
        encoded_case_root = base64.b64encode(str(case_root).encode()).decode()
        encoded_failing_test = base64.b64encode(str(failing_test).encode()).decode()
        case_harness.write_text(
            '$ErrorActionPreference = "Stop"\n'
            "Set-StrictMode -Version Latest\n"
            + "[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false, $true)\n"
            + captured_process_function
            + "\n"
            + function_source
            + "\n"
            + f'$pythonPath = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("{encoded_case_python}"))\n'
            + f'$caseRoot = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("{encoded_case_root}"))\n'
            + f'$failingTest = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("{encoded_failing_test}"))\n'
            + "$focusedArguments = @(\n"
            + '    "-q", "-s", "--color=no", "--noconftest",\n'
            + '    "-p", "no:cacheprovider", "-W", "error", $failingTest\n'
            + ")\n"
            + "Invoke-IrS1FocusedPytestGate -FilePath $pythonPath "
            + "-WorkingDirectory $caseRoot -FocusedArguments $focusedArguments "
            + "-ExpectedPassCount 1\n"
            + '[Console]::Out.Write("CONTINUED-AFTER-FAILED-FOCUSED-GATE")\n',
            encoding="utf-8-sig",
            newline="\n",
        )
        return _run_windows_powershell_file(case_harness)

    exact = run_focused_gate(tmp_path / "exact outer failure", focused_gate_function)
    assert exact.returncode == 1
    assert "FOCUSED-STDOUT-雪" in exact.stdout
    assert "FOCUSED-STDERR-Ω" in exact.stdout
    assert "CONTINUED-AFTER-FAILED-FOCUSED-GATE" not in exact.stdout
    assert "failed with exit code 1." in exact.stderr
    assert not tuple((tmp_path / "exact outer failure").glob(".mrie-ir-s1-focused-*.args"))

    exit_assignment = "$focusedExitCode = [int]$focusedProcess.ExitCode"
    overwritten_gate = _replace_once(
        focused_gate_function,
        exit_assignment,
        exit_assignment + "\n    $focusedExitCode = 0",
    )
    overwritten_source = check_source.replace(
        focused_gate_function,
        overwritten_gate,
        1,
    )
    assert not _candidate24_focused_gate_surface_is_exact(overwritten_source)
    overwritten = run_focused_gate(tmp_path / "overwritten exit", overwritten_gate)
    assert overwritten.returncode == 1
    assert "failed with exit code 1." not in overwritten.stderr
    assert "did not pass its exact frozen test inventory" in overwritten.stderr
    assert "CONTINUED-AFTER-FAILED-FOCUSED-GATE" not in overwritten.stdout
    assert not tuple((tmp_path / "overwritten exit").glob(".mrie-ir-s1-focused-*.args"))

    nonzero_guard = (
        "    if ($focusedExitCode -ne 0) {\n"
        '        throw "IR-S1 synthetic rehearsal or adversarial pre-gate failed with exit code '
        '$focusedExitCode."\n'
        "    }\n"
    )
    bypassed_gate = _replace_once(focused_gate_function, nonzero_guard, "")
    bypassed_source = check_source.replace(focused_gate_function, bypassed_gate, 1)
    assert not _candidate24_focused_gate_surface_is_exact(bypassed_source)
    bypassed = run_focused_gate(tmp_path / "bypassed guard", bypassed_gate)
    assert bypassed.returncode == 1
    assert "failed with exit code 1." not in bypassed.stderr
    assert "did not pass its exact frozen test inventory" in bypassed.stderr
    assert "CONTINUED-AFTER-FAILED-FOCUSED-GATE" not in bypassed.stdout
    assert not tuple((tmp_path / "bypassed guard").glob(".mrie-ir-s1-focused-*.args"))


def test_ir_s1_candidate23_harness_transport_is_windows_safe(tmp_path: Path) -> None:
    security_source = SECURITY_SCRIPT.read_text(encoding="utf-8")
    ordinal_index_helper = _ordinal_index_helper_function(security_source)
    contract_function = _entry_contract_function(security_source)
    behavior_contract_function = _replace_once(
        contract_function,
        "    foreach ($frozenFileContract in $irS1FrozenFileContracts) {",
        "    foreach ($frozenFileContract in @()) {",
    )
    coordinator_source = COORDINATOR_SCRIPT.read_text(encoding="utf-8")
    broker_source = BROKER_SCRIPT.read_text(encoding="utf-8")
    case_root = tmp_path / "transport \U0001f680 path with spaces"
    scripts_root = case_root / "scripts"
    harness_path = case_root / "entry-contract-harness.ps1"
    program = _entry_contract_harness_program(
        case_root,
        ordinal_index_helper,
        behavior_contract_function,
    )
    command = _windows_powershell_file_command(harness_path)
    expected_command = (
        str(POWERSHELL),
        "-NoLogo",
        "-NoProfile",
        "-NonInteractive",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        str(harness_path),
    )
    command_line = subprocess.list2cmdline(command)
    expected_command_line_length = len(command_line.encode("utf-16-le", errors="strict")) // 2 + 1

    assert len(base64.b64encode(program.encode("utf-16-le"))) > (WINDOWS_PROCESS_COMMAND_LINE_LIMIT)
    assert command == expected_command
    assert " " in str(harness_path)
    assert program.count(ordinal_index_helper) == 1
    assert program.count(behavior_contract_function) == 1
    assert program.index(ordinal_index_helper) < program.index(behavior_contract_function)
    assert command_line.count("\U0001f680") == 1
    assert command[-2:] == ("-File", str(harness_path))
    assert "-EncodedCommand" not in command
    assert all(behavior_contract_function not in argument for argument in command)
    assert expected_command_line_length == len(command_line) + 2
    assert _windows_process_command_line_length(command) == expected_command_line_length
    assert expected_command_line_length <= WINDOWS_PROCESS_COMMAND_LINE_LIMIT

    astral_count = WINDOWS_PROCESS_COMMAND_LINE_LIMIT // 2 + 17
    overlimit_path = Path("C:/") / ("\U0001f680" * astral_count + ".ps1")
    overlimit_command = _windows_powershell_file_command(overlimit_path)
    overlimit_command_line = subprocess.list2cmdline(overlimit_command)
    legacy_code_point_length = len(overlimit_command_line) + 1
    exact_code_unit_length = (
        len(overlimit_command_line.encode("utf-16-le", errors="strict")) // 2 + 1
    )
    assert legacy_code_point_length <= WINDOWS_PROCESS_COMMAND_LINE_LIMIT
    assert exact_code_unit_length > WINDOWS_PROCESS_COMMAND_LINE_LIMIT
    assert _windows_process_command_line_length(overlimit_command) == exact_code_unit_length

    captured_result = subprocess.CompletedProcess(
        args=expected_command,
        returncode=0,
        stdout="",
        stderr="",
    )
    with mock.patch.object(subprocess, "run", return_value=captured_result) as process_run:
        result = _run_entry_contract_harness(
            case_root,
            ordinal_index_helper,
            behavior_contract_function,
            coordinator_source,
            broker_source,
        )
        assert result is captured_result
        process_run.assert_called_once_with(
            expected_command,
            cwd=ROOT,
            env=WINDOWS_POWERSHELL_ENV,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            check=False,
            text=True,
            encoding="utf-8",
            timeout=10,
        )
        process_run.reset_mock()
        try:
            _run_windows_powershell_file(overlimit_path)
        except AssertionError as error:
            assert "exceeds the Windows process command-line limit" in str(error)
        else:
            raise AssertionError("Over-limit UTF-16 file command was not rejected.")
        process_run.assert_not_called()

    harness_bytes = harness_path.read_bytes()
    assert harness_bytes == b"\xef\xbb\xbf" + program.encode("utf-8")
    assert b"\r\n" not in harness_bytes
    copied_sources = {
        scripts_root / COORDINATOR_SCRIPT.name: coordinator_source,
        scripts_root / BROKER_SCRIPT.name: broker_source,
    }
    for copied_path, expected_source in copied_sources.items():
        copied_bytes = copied_path.read_bytes()
        assert copied_bytes == expected_source.encode("utf-8")
        assert b"\r\n" not in copied_bytes

    synthetic_tree = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    functions = {
        node.name: node for node in synthetic_tree.body if isinstance(node, ast.FunctionDef)
    }
    harness_function = functions["_run_entry_contract_harness"]
    harness_direct_calls = [
        node.func.id
        for node in ast.walk(harness_function)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    ]
    assert harness_direct_calls.count("_entry_contract_harness_program") == 1
    assert harness_direct_calls.count("_run_windows_powershell_file") == 1
    assert "_run_windows_powershell_program" not in harness_direct_calls
    harness_runner_calls = [
        node
        for node in ast.walk(harness_function)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "_run_windows_powershell_file"
    ]
    assert len(harness_runner_calls) == 1
    assert isinstance(harness_runner_calls[0].args[0], ast.Name)
    assert harness_runner_calls[0].args[0].id == "harness_path"
    harness_writes = [
        node
        for node in ast.walk(harness_function)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "harness_path"
        and node.func.attr == "write_text"
    ]
    assert len(harness_writes) == 1
    assert isinstance(harness_writes[0].args[0], ast.Call)
    assert isinstance(harness_writes[0].args[0].func, ast.Name)
    assert harness_writes[0].args[0].func.id == "_entry_contract_harness_program"
    assert [argument.id for argument in harness_writes[0].args[0].args] == [
        "case_root",
        "ordinal_index_helper",
        "contract_function",
    ]
    write_keywords = {keyword.arg: keyword.value for keyword in harness_writes[0].keywords}
    assert ast.literal_eval(write_keywords["encoding"]) == "utf-8-sig"
    assert ast.literal_eval(write_keywords["newline"]) == "\n"
    source_writes: dict[str, ast.Call] = {}
    for node in ast.walk(harness_function):
        if (
            not isinstance(node, ast.Call)
            or not isinstance(node.func, ast.Attribute)
            or node.func.attr != "write_text"
            or not isinstance(node.func.value, ast.BinOp)
            or not isinstance(node.func.value.op, ast.Div)
            or not isinstance(node.func.value.left, ast.Name)
            or node.func.value.left.id != "scripts_root"
            or not isinstance(node.func.value.right, ast.Attribute)
            or node.func.value.right.attr != "name"
            or not isinstance(node.func.value.right.value, ast.Name)
        ):
            continue
        source_writes[node.func.value.right.value.id] = node
    assert set(source_writes) == {"COORDINATOR_SCRIPT", "BROKER_SCRIPT"}
    for script_name, source_name in (
        ("COORDINATOR_SCRIPT", "coordinator_source"),
        ("BROKER_SCRIPT", "broker_source"),
    ):
        source_write = source_writes[script_name]
        assert len(source_write.args) == 1
        assert isinstance(source_write.args[0], ast.Name)
        assert source_write.args[0].id == source_name
        source_write_keywords = {keyword.arg: keyword.value for keyword in source_write.keywords}
        assert set(source_write_keywords) == {"encoding", "newline"}
        assert ast.literal_eval(source_write_keywords["encoding"]) == "utf-8"
        assert ast.literal_eval(source_write_keywords["newline"]) == "\n"

    runner_function = functions["_run_windows_powershell_file"]
    assert tuple(type(statement) for statement in runner_function.body) == (
        ast.Assign,
        ast.Assign,
        ast.If,
        ast.Return,
    )
    runner_direct_calls = [
        node.func.id
        for node in ast.walk(runner_function)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    ]
    assert runner_direct_calls.count("_windows_powershell_file_command") == 1
    assert runner_direct_calls.count("_windows_process_command_line_length") == 1
    command_assignments = [
        node
        for node in ast.walk(runner_function)
        if isinstance(node, ast.Assign)
        and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id == "command"
    ]
    assert len(command_assignments) == 1
    assert isinstance(command_assignments[0].value, ast.Call)
    assert isinstance(command_assignments[0].value.func, ast.Name)
    assert command_assignments[0].value.func.id == "_windows_powershell_file_command"
    assert isinstance(command_assignments[0].value.args[0], ast.Name)
    assert command_assignments[0].value.args[0].id == "script_path"

    def expression_root(node: ast.expr) -> ast.expr:
        while isinstance(node, (ast.Attribute, ast.Subscript)):
            node = node.value
        return node

    command_bindings = [
        node
        for node in ast.walk(runner_function)
        if isinstance(node, ast.Name)
        and node.id == "command"
        and isinstance(node.ctx, (ast.Store, ast.Del))
    ]
    assert command_bindings == [command_assignments[0].targets[0]]
    assert not any(
        isinstance(node, ast.AugAssign)
        and isinstance(expression_root(node.target), ast.Name)
        and expression_root(node.target).id == "command"
        for node in ast.walk(runner_function)
    )
    assert not any(
        isinstance(node, (ast.Attribute, ast.Subscript))
        and isinstance(node.ctx, (ast.Store, ast.Del))
        and isinstance(expression_root(node), ast.Name)
        and expression_root(node).id == "command"
        for node in ast.walk(runner_function)
    )

    length_assignment = runner_function.body[1]
    assert isinstance(length_assignment, ast.Assign)
    assert len(length_assignment.targets) == 1
    assert isinstance(length_assignment.targets[0], ast.Name)
    assert length_assignment.targets[0].id == "command_line_length"
    assert isinstance(length_assignment.value, ast.Call)
    assert isinstance(length_assignment.value.func, ast.Name)
    assert length_assignment.value.func.id == "_windows_process_command_line_length"
    assert len(length_assignment.value.args) == 1
    assert isinstance(length_assignment.value.args[0], ast.Name)
    assert length_assignment.value.args[0].id == "command"

    length_guard = runner_function.body[2]
    assert isinstance(length_guard, ast.If)
    assert isinstance(length_guard.test, ast.Compare)
    assert isinstance(length_guard.test.left, ast.Name)
    assert length_guard.test.left.id == "command_line_length"
    assert len(length_guard.test.ops) == 1
    assert isinstance(length_guard.test.ops[0], ast.Gt)
    assert len(length_guard.test.comparators) == 1
    assert isinstance(length_guard.test.comparators[0], ast.Name)
    assert length_guard.test.comparators[0].id == "WINDOWS_PROCESS_COMMAND_LINE_LIMIT"
    assert len(length_guard.body) == 1
    assert isinstance(length_guard.body[0], ast.Raise)
    assert not length_guard.orelse

    runner_return = runner_function.body[3]
    assert isinstance(runner_return, ast.Return)
    assert isinstance(runner_return.value, ast.Call)
    process_runs = [
        node
        for node in ast.walk(runner_function)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "subprocess"
        and node.func.attr == "run"
    ]
    assert len(process_runs) == 1
    assert process_runs[0] is runner_return.value
    assert isinstance(process_runs[0].args[0], ast.Name)
    assert process_runs[0].args[0].id == "command"


def test_ir_s1_candidate23_security_contract_is_behaviorally_bound(tmp_path: Path) -> None:
    security_source = SECURITY_SCRIPT.read_text(encoding="utf-8")
    ordinal_index_helper = _ordinal_index_helper_function(security_source)
    contract_function = _entry_contract_function(security_source)
    behavior_contract_function = _replace_once(
        contract_function,
        "    foreach ($frozenFileContract in $irS1FrozenFileContracts) {",
        "    foreach ($frozenFileContract in @()) {",
    )
    coordinator_source = COORDINATOR_SCRIPT.read_text(encoding="utf-8")
    broker_source = BROKER_SCRIPT.read_text(encoding="utf-8")

    assert _candidate55_boundary_pre_read_inventory_is_exact(security_source)
    cleanup_ready_load = """            $brokerCleanupReady = Read-IrS1GuardedBoundaryText `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $brokerCleanupReadyPath |
                    ConvertFrom-Json
"""
    terminal_cleanup_correlation = """            if (
                $terminal.job_reconciliation_receipt_sha256 -cne
                    $brokerCleanupReady.job_reconciliation_receipt_sha256
            ) { throw "IR-S1 terminal permit and reconciliation correlation is invalid." }
"""
    assert security_source.count(cleanup_ready_load) == 1
    assert security_source.count(terminal_cleanup_correlation) == 1
    premature_cleanup_correlation = _replace_once(
        security_source,
        terminal_cleanup_correlation,
        "",
    )
    premature_cleanup_correlation = _replace_once(
        premature_cleanup_correlation,
        cleanup_ready_load,
        terminal_cleanup_correlation + cleanup_ready_load,
    )
    assert not _candidate55_boundary_pre_read_inventory_is_exact(premature_cleanup_correlation)
    assert _candidate27_security_contract_surface_is_exact(security_source)
    exact = _run_entry_contract_harness(
        tmp_path / "exact",
        ordinal_index_helper,
        behavior_contract_function,
        coordinator_source,
        broker_source,
    )
    assert exact.returncode == 0, exact.stderr
    assert exact.stdout == "PASS"
    assert exact.stderr == ""

    missing_helper = _run_entry_contract_harness(
        tmp_path / "missing_ordinal_helper",
        "",
        behavior_contract_function,
        coordinator_source,
        broker_source,
    )
    assert missing_helper.returncode == 17
    assert missing_helper.stdout == ""
    assert "Get-IrS1OrdinalIndexAfter" in missing_helper.stderr

    guard = (
        "if ($UnexpectedArguments.Count -ne 0) {\n"
        '    throw "Unexpected positional arguments are prohibited."\n'
        "}\n"
    )
    guard_after_root = _replace_once(coordinator_source, guard + "\n", "")
    guard_after_root = _replace_once(
        guard_after_root,
        '$expectedRoot = "C:\\Projects\\Market Rotation Intelligence Engine"\n',
        '$expectedRoot = "C:\\Projects\\Market Rotation Intelligence Engine"\n\n' + guard,
    )
    failure_stop_marker = (
        "    if ($ownsStateRoot -and $null -ne $stateRoot -and -not $postSealPublication "
        "-and -not $coordinatorPreinventoryWritesClosed) {\n"
    )
    failure_wait_marker = "    if ($null -ne $brokerProcess -and -not $brokerProcess.HasExited) {\n"
    failure_cleanup_marker = "    $failureCleanupSucceeded = $true\n"
    assert coordinator_source.count(failure_stop_marker) == 1
    assert coordinator_source.count(failure_wait_marker) == 1
    assert coordinator_source.count(failure_cleanup_marker) == 1
    failure_stop_start = coordinator_source.index(failure_stop_marker)
    failure_wait_start = coordinator_source.index(failure_wait_marker, failure_stop_start)
    failure_cleanup_start = coordinator_source.index(failure_cleanup_marker, failure_wait_start)
    assert failure_stop_start < failure_wait_start < failure_cleanup_start
    publication_order_mutated = (
        coordinator_source[:failure_stop_start]
        + coordinator_source[failure_wait_start:failure_cleanup_start]
        + coordinator_source[failure_stop_start:failure_wait_start]
        + coordinator_source[failure_cleanup_start:]
    )
    fixture_deadline_partitions = (
        "$shortFixtureDeadlineScenarios = @(\n"
        '    "batch_flush_deadline_crossing",\n'
        '    "command_timeout",\n'
        '    "deadline_cadence_collision",\n'
        '    "posttermination_observation_failure"\n'
        ")\n"
        "$transitionFixtureDeadlineScenarios = @(\n"
        '    "completion_handoff_deadline_crossing",\n'
        '    "deadline_revalidation_crossing",\n'
        '    "delayed_permit_consumption",\n'
        '    "next_deadline_transition_pause"\n'
        ")"
    )
    assert coordinator_source.count(fixture_deadline_partitions) == 1
    assert broker_source.count(fixture_deadline_partitions) == 1
    entry_mutations = (
        (
            "parameter_count",
            _replace_once(
                coordinator_source,
                "    [Parameter(ValueFromRemainingArguments = $true)]",
                "    [string]$UnexpectedExtra,\n\n"
                "    [Parameter(ValueFromRemainingArguments = $true)]",
            ),
            "exposes an unexpected caller parameter",
        ),
        (
            "parameter_order",
            _replace_once(
                coordinator_source,
                "[object[]]$UnexpectedArguments = @()",
                "[object[]]$UnexpectedArgumentsDrift = @()",
            ),
            "parameter order differs from the reviewed contract",
        ),
        (
            "attribute_count",
            _replace_once(
                coordinator_source,
                "[Parameter(ValueFromRemainingArguments = $true)]\n    [object[]]",
                "[Parameter(ValueFromRemainingArguments = $true)]\n"
                "    [ValidateNotNull()]\n    [object[]]",
            ),
            "attributes differ from the reviewed object-array contract",
        ),
        (
            "type_count",
            _replace_once(
                coordinator_source,
                "[object[]]$UnexpectedArguments = @()",
                "[object][object[]]$UnexpectedArguments = @()",
            ),
            "attributes differ from the reviewed object-array contract",
        ),
        (
            "remaining_arguments_false",
            _replace_once(
                coordinator_source,
                "[Parameter(ValueFromRemainingArguments = $true)]",
                "[Parameter(ValueFromRemainingArguments = $false)]",
            ),
            "must use the one exact remaining-arguments attribute",
        ),
        (
            "default_nonempty",
            _replace_once(
                coordinator_source,
                "[object[]]$UnexpectedArguments = @()",
                '[object[]]$UnexpectedArguments = @("drift")',
            ),
            "must use the exact empty-array default",
        ),
        (
            "alias",
            _replace_once(
                coordinator_source,
                "    [string]$Mode,",
                '    [Alias("ModeAlias")]\n    [string]$Mode,',
            ),
            "exposes a prohibited parameter alias",
        ),
        (
            "second_catch_all",
            _replace_once(
                coordinator_source,
                '[Parameter(Mandatory = $true)]\n    [ValidateSet("REHEARSE_TOOL")]',
                "[Parameter(Mandatory = $true, ValueFromRemainingArguments = $true)]\n"
                '    [ValidateSet("REHEARSE_TOOL")]',
            ),
            "exposes an unreviewed catch-all input surface",
        ),
        (
            "automatic_args_case_variant",
            _replace_once(
                coordinator_source,
                guard,
                guard + "\n$ArGs.Count | Out-Null\n",
            ),
            "may not read the strict-mode-unsafe automatic args variable",
        ),
        (
            "guard_position",
            guard_after_root,
            "residual-input guard differs from the reviewed pre-state contract",
        ),
        (
            "guard_condition",
            _replace_once(
                coordinator_source,
                "$UnexpectedArguments.Count -ne 0",
                "$UnexpectedArguments.Count -gt 0",
            ),
            "residual-input guard differs from the reviewed pre-state contract",
        ),
        (
            "guard_else",
            _replace_once(
                coordinator_source,
                guard,
                guard.rstrip() + "\nelse {\n    $null = $UnexpectedArguments\n}\n",
            ),
            "residual-input guard differs from the reviewed pre-state contract",
        ),
        (
            "guard_body_count",
            _replace_once(
                coordinator_source,
                '    throw "Unexpected positional arguments are prohibited."',
                '    throw "Unexpected positional arguments are prohibited."\n'
                "    $null = $UnexpectedArguments",
            ),
            "residual-input guard differs from the reviewed pre-state contract",
        ),
        (
            "guard_throw_type",
            _replace_once(
                coordinator_source,
                '    throw "Unexpected positional arguments are prohibited."',
                '    $null = "Unexpected positional arguments are prohibited."',
            ),
            "residual-input guard differs from the reviewed pre-state contract",
        ),
        (
            "predecessor_path_reread",
            _replace_once(
                coordinator_source,
                "$predecessorIdentity.ReadAllBytes($maxRecordBytes)",
                "[System.IO.File]::ReadAllBytes($predecessorPath)",
            ),
            "predecessor hashing is not bound to retained bytes",
        ),
        (
            "predecessor_wrong_identity",
            _replace_once(
                coordinator_source,
                "$predecessorIdentity.ReadAllBytes($maxRecordBytes)",
                "$deadlineIdentity.ReadAllBytes($maxRecordBytes)",
            ),
            "predecessor hashing is not bound to retained bytes",
        ),
        (
            "predecessor_wrong_bound",
            _replace_once(
                coordinator_source,
                "$predecessorIdentity.ReadAllBytes($maxRecordBytes)",
                "$predecessorIdentity.ReadAllBytes($maxGoverningIdentityBytes)",
            ),
            "predecessor hashing is not bound to retained bytes",
        ),
        (
            "failure_budget_formula",
            _replace_once(
                coordinator_source,
                "$monitorOverrunReconciliationTimeoutMilliseconds +\n"
                "            (2 * $jobReconciliationTimeoutMilliseconds) + 2000",
                "$monitorOverrunReconciliationTimeoutMilliseconds +\n"
                "            (1 * $jobReconciliationTimeoutMilliseconds) + 2000",
            ),
            "failure-publication exit budget is not exact",
        ),
        (
            "failure_budget_outer_wait",
            _replace_once(
                coordinator_source,
                "$brokerProcess.WaitForExit($failurePublicationExitBudgetMilliseconds)",
                "$brokerProcess.WaitForExit($jobReconciliationTimeoutMilliseconds)",
            ),
            "failure-publication exit budget is not exact",
        ),
        (
            "failure_budget_equal_inner",
            _replace_once(
                coordinator_source,
                "$failurePublicationExitBudgetMilliseconds = 13000",
                "$failurePublicationExitBudgetMilliseconds = 5000",
            ),
            "lacks a required universal command-deadline invariant",
        ),
        (
            "failure_budget_dominance_removed",
            _replace_once(
                coordinator_source,
                "$failurePublicationExitBudgetMilliseconds -le "
                "$jobReconciliationTimeoutMilliseconds",
                "$failurePublicationExitBudgetMilliseconds -lt 0",
            ),
            "failure-publication exit budget is not exact",
        ),
        (
            "failure_publication_wait_reordered",
            publication_order_mutated,
            "failure-publication exit budget is not exact",
        ),
        (
            "coordinator_cadence_reversion",
            _replace_once(
                coordinator_source,
                "$continuousCadenceMilliseconds = 500",
                "$continuousCadenceMilliseconds = 50",
            ),
            "lacks a required universal command-deadline invariant",
        ),
        (
            "coordinator_short_child_reversion",
            _replace_once(
                coordinator_source,
                '"[System.Threading.Thread]::Sleep(1500)"',
                '"[System.Threading.Thread]::Sleep(250)"',
            ),
            "lacks a required universal command-deadline invariant",
        ),
        (
            "coordinator_overrun_child_too_short",
            _replace_once(
                coordinator_source,
                '"[System.Threading.Thread]::Sleep(8000)"',
                '"[System.Threading.Thread]::Sleep(3000)"',
            ),
            "lacks a required universal command-deadline invariant",
        ),
        (
            "coordinator_overrun_scenario_binding_removed",
            _replace_once(
                coordinator_source,
                '                $Scenario -ceq "monitor_overrun" -and\n'
                "                $longRunning -and",
                '                $Scenario -cne "monitor_overrun" -and\n'
                "                $longRunning -and",
            ),
            "coordinator deadline decisions, rejection, and command completion are misordered",
        ),
        (
            "coordinator_overrun_exit_code_broadened",
            _replace_once(
                coordinator_source,
                "$childExitCode -eq 409 -and",
                "$childExitCode -ge 0 -and",
            ),
            "coordinator deadline decisions, rejection, and command completion are misordered",
        ),
        (
            "coordinator_overrun_output_suppression_removed",
            _replace_once(
                coordinator_source,
                "if (-not $deadlineExpiredAtCompletion -and -not $monitorOverrunTerminationObserved)",
                "if (-not $deadlineExpiredAtCompletion)",
            ),
            "coordinator deadline decisions, rejection, and command completion are misordered",
        ),
        (
            "coordinator_overrun_output_guard_broadened",
            _replace_once(
                coordinator_source,
                "if (-not $commandOutputPublished -and -not $monitorOverrunTerminationObserved)",
                "if (-not $commandOutputPublished)",
            ),
            "coordinator deadline decisions, rejection, and command completion are misordered",
        ),
        (
            "coordinator_nonconvergence_made_long_running",
            _replace_once(
                coordinator_source,
                '                "cleanup_while_active"\n            )',
                '                "cleanup_while_active",\n'
                '                "job_reconciliation_nonconvergence"\n            )',
            ),
            "coordinator deadline decisions, rejection, and command completion are misordered",
        ),
        (
            "coordinator_transition_fixture_deadline_drift",
            _replace_once(
                coordinator_source,
                "$transitionFixtureDeadlineMilliseconds = 9000",
                "$transitionFixtureDeadlineMilliseconds = 8999",
            ),
            "coordinator lacks a required universal command-deadline invariant",
        ),
        (
            "coordinator_short_fixture_registry_hash_drift",
            _replace_once(
                coordinator_source,
                "3FE47A16E98B80D71BA6C411E9E047ED0FD9FC83281AC41C87282548492AB9CB",
                "0FE47A16E98B80D71BA6C411E9E047ED0FD9FC83281AC41C87282548492AB9CB",
            ),
            "coordinator lacks a required universal command-deadline invariant",
        ),
        (
            "coordinator_transition_fixture_registry_hash_drift",
            _replace_once(
                coordinator_source,
                "268B5A944654103A3FFCA3D9BCA466C55F79828A8E2B6F4D71665933F9C6EC55",
                "068B5A944654103A3FFCA3D9BCA466C55F79828A8E2B6F4D71665933F9C6EC55",
            ),
            "coordinator lacks a required universal command-deadline invariant",
        ),
        (
            "coordinator_fixture_deadline_partition_drift",
            _replace_once(
                coordinator_source,
                fixture_deadline_partitions,
                fixture_deadline_partitions.replace(
                    '    "posttermination_observation_failure"\n',
                    '    "next_deadline_transition_pause"\n',
                    1,
                ),
            ),
            "entry source does not bind the exact fixture deadline partitions",
        ),
        (
            "coordinator_transition_fixture_partition_member_drift",
            _replace_once(
                coordinator_source,
                fixture_deadline_partitions,
                fixture_deadline_partitions.replace(
                    '    "next_deadline_transition_pause"\n',
                    '    "posttermination_observation_failure"\n',
                    1,
                ),
            ),
            "entry source does not bind the exact fixture deadline partitions",
        ),
        (
            "coordinator_transition_deadline_branch_corrupted",
            _replace_once(
                coordinator_source,
                "elseif ($Scenario -in $transitionFixtureDeadlineScenarios) {\n"
                "    $transitionFixtureDeadlineMilliseconds\n",
                "elseif ($Scenario -in $transitionFixtureDeadlineScenarios) {\n"
                "    $shortFixtureDeadlineMilliseconds\n",
            ),
            "entry source does not bind the exact fixture deadline duration and policy partitions",
        ),
        (
            "coordinator_sample_capacity_equality_weakened",
            _replace_once(
                coordinator_source,
                "$maxSamples -ne $capacityMaximumSamplesPerCommand",
                "$maxSamples -gt $capacityMaximumSamplesPerCommand",
            ),
            "entry source does not bind the exact half-open sample and batch capacity",
        ),
        (
            "coordinator_batch_capacity_equality_weakened",
            _replace_once(
                coordinator_source,
                "$maxBatchesPerCommand -ne $capacityMaximumBatchesPerCommand",
                "$maxBatchesPerCommand -gt $capacityMaximumBatchesPerCommand",
            ),
            "entry source does not bind the exact half-open sample and batch capacity",
        ),
    )
    assert len(entry_mutations) == 38
    for case_name, mutated_coordinator, expected_error in entry_mutations:
        completed = _run_entry_contract_harness(
            tmp_path / case_name,
            ordinal_index_helper,
            behavior_contract_function,
            mutated_coordinator,
            broker_source,
        )
        assert completed.returncode == 17
        assert completed.stdout == ""
        assert expected_error in completed.stderr

    def swap_unique_candidate61_source(source: str, first: str, second: str) -> str:
        assert source.count(first) == 1
        assert source.count(second) == 1
        sentinel = "CANDIDATE61_STATIC_SWAP_SENTINEL"
        assert sentinel not in source
        swapped = source.replace(first, sentinel, 1)
        swapped = swapped.replace(second, first, 1)
        return swapped.replace(sentinel, second, 1)

    candidate61_retained_admission_block = (
        "            FileInformation retainedStagedInformation = "
        "Information(stagedReadHandle);\n"
        "            if (\n"
        "                !Same(stagedInformation, retainedStagedInformation, false) ||\n"
        "                !String.Equals(stagingPath, FinalPath(stagedReadHandle), "
        "StringComparison.OrdinalIgnoreCase))\n"
        '                throw new InvalidOperationException("Staged read identity '
        'changed before publication admission.");'
    )
    candidate61_immediate_admission_predicate = (
        "            if (\n"
        "                !Same(stagedInformation, Information(stagedReadHandle), false) ||\n"
        "                !String.Equals(stagingPath, FinalPath(stagedReadHandle), "
        "StringComparison.OrdinalIgnoreCase))\n"
        '                throw new InvalidOperationException("Staged create-once identity '
        'changed immediately before publication.");'
    )
    candidate61_admission_qpc = (
        "            admissionTicks = enforceDeadline\n"
        "                ? System.Diagnostics.Stopwatch.GetTimestamp()\n"
        "                : 0;"
    )
    candidate61_postmove_bridge_block = (
        "                if (\n"
        "                    !Same(stagedInformation, Information(stagedReadHandle), false) ||\n"
        "                    !String.Equals(finalPath, FinalPath(stagedReadHandle), "
        "StringComparison.OrdinalIgnoreCase))\n"
        '                    throw new InvalidOperationException("Published create-once '
        'identity changed across atomic rename.");'
    )
    candidate61_strict_final_block = (
        "                if (\n"
        "                    !Same(stagedInformation, finalIdentity.snapshot, false) ||\n"
        "                    !Same(stagedInformation, Information(stagedReadHandle), false) ||\n"
        "                    !String.Equals(finalPath, FinalPath(stagedReadHandle), "
        "StringComparison.OrdinalIgnoreCase))\n"
        '                    throw new InvalidOperationException("Strict final identity '
        'disagrees with the staged publication identity.");'
    )
    candidate61_failed_bridge_cleanup_block = (
        "                    if (\n"
        "                        !Same(stagedInformation, stagedCleanupIdentity.snapshot, "
        "false) ||\n"
        "                        !String.Equals(stagingPath, "
        "FinalPath(stagedCleanupIdentity.retained), "
        "StringComparison.OrdinalIgnoreCase))\n"
        '                        throw new InvalidOperationException("Failed staged bridge '
        'acquisition cannot authorize cleanup.");\n'
        "                    stagedCleanupIdentity.DeleteExact();"
    )
    candidate61_failed_bridge_namespace_block = (
        "                if (\n"
        "                    System.IO.File.Exists(stagingPath) ||\n"
        "                    System.IO.Directory.Exists(stagingPath) ||\n"
        "                    System.IO.File.Exists(finalPath) ||\n"
        "                    System.IO.Directory.Exists(finalPath))\n"
        '                    throw new InvalidOperationException("Failed staged bridge '
        'acquisition left namespace residue.");'
    )
    candidate61_prepublication_cleanup_block = (
        "                        if (\n"
        "                            !Same(stagedInformation, "
        "stagedCleanupIdentity.snapshot, false) ||\n"
        "                            !Same(bridgeInformation, "
        "stagedCleanupIdentity.snapshot, false))\n"
        '                            throw new InvalidOperationException("Failed '
        'prepublication cleanup identity is invalid.");\n'
        "                        stagedCleanupIdentity.DeleteExact();"
    )
    candidate61_initial_write_cleanup_block = (
        "            try\n"
        "            {\n"
        "                var disposition = new FileDispositionInformation { "
        "DeleteFile = true };\n"
        "                if (!SetFileInformationByHandle(\n"
        "                    handle,\n"
        "                    FileDispositionInfo,\n"
        "                    ref disposition,\n"
        "                    (uint)Marshal.SizeOf(typeof(FileDispositionInformation))))\n"
        "                    throw new Win32Exception(Marshal.GetLastWin32Error());\n"
        "            }\n"
        "            finally\n"
        "            {\n"
        "                handle.Dispose();\n"
        "            }\n"
        "            if (\n"
        "                System.IO.File.Exists(stagingPath) ||\n"
        "                System.IO.Directory.Exists(stagingPath))\n"
        '                throw new InvalidOperationException("Failed staged create-once '
        'write left namespace residue.");'
    )
    candidate61_exclusive_staged_create = (
        "        SafeFileHandle handle = CreateFile(\n"
        "            stagingPath, access, 0, IntPtr.Zero, CreateNew, "
        "OpenReparsePoint, IntPtr.Zero);"
    )
    candidate61_writer_close_before_bridge = (
        "        handle.Dispose();\n        SafeFileHandle stagedReadHandle = CreateFile("
    )
    candidate61_ordinary_create_wrapper_call = (
        "    $publication = [MrieIrS1RetainedPath]::CreateWriteFlush(\n"
        "        $canonicalPath, $bytes, $true, $false\n"
        "    )"
    )
    candidate61_coordinator_ordinary_create_forward = (
        "        return CreateWriteFlushCore(\n"
        "            path, bytes, requireSingleLink, allowDelete);"
    )
    candidate61_broker_ordinary_create_forward = (
        "        return CreateWriteFlushCore(\n"
        "            path, bytes, requireSingleLink, allowDelete, 0, false);"
    )
    candidate61_replacement_fixture_writer = (
        '    if ($Path.EndsWith(".replacement", [System.StringComparison]::Ordinal)) {\n'
        "        $stream = New-Object System.IO.FileStream(\n"
        "            $Path, [System.IO.FileMode]::CreateNew, "
        "[System.IO.FileAccess]::Write,\n"
        "            [System.IO.FileShare]::None\n"
        "        )\n"
        "        try { $stream.Write($bytes, 0, $bytes.Length); $stream.Flush($true) }\n"
        "        finally { $stream.Dispose() }\n"
        "        return\n"
        "    }"
    )
    candidate61_staged_path_capacity = (
        '    $maximumPublicationPath = ($maximumMutablePath + ".pending").Length\n'
        '    $prospectivePublicationPath = $maximumDerived + ".pending".Length\n'
        "    if (\n"
        "        $maximumRoot.Length -ne 184 -or\n"
        "        $maximumBatchPath.Length -ne 224 -or\n"
        "        $maximumMutablePath.Length -ne 228 -or\n"
        "        $root.Length -gt $capacityMaximumStateRootCharacters -or\n"
        "        $batchSentinel.Length -gt 224 -or\n"
        "        $mutableSentinel.Length -gt 228 -or\n"
        "        $maximumDerived -ne $mutableSentinel.Length -or\n"
        "        $maximumDerived -gt $capacityMaximumDerivedPathCharacters -or\n"
        "        $maximumPublicationPath -ne 236 -or\n"
        "        $maximumPublicationPath -gt $capacityHardPathCharacters -or\n"
        "        $prospectivePublicationPath -gt $capacityHardPathCharacters\n"
        "    ) {\n"
        '        throw "The evidence path capacity is infeasible before state-root creation."'
    )
    candidate61_coordinator_immediate_block = (
        candidate61_immediate_admission_predicate
        + "\n            if (!MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough))"
    )
    candidate61_coordinator_strict_final_block = (
        candidate61_strict_final_block + "\n                stagedReadHandle.Dispose();\n"
        "                stagedReadHandle = null;\n"
        "                return new MrieIrS1CreateOnceDeadlineResult(\n"
        '                    "PUBLISHED_STRICT_RETAINED", 0, finalIdentity, null, 0);'
    )
    candidate61_retention_initialization = (
        "$script:createOnceCommittedFailure = $false\n"
        "$script:createOnceRecoveryIdentities = @()\n"
        "$script:pendingCreateOnceRecoveryIdentity = $null"
    )
    candidate61_registry_failure_transfer = (
        "        if ($null -ne $script:pendingCreateOnceRecoveryIdentity) {\n"
        "            $script:createOnceRecoveryIdentities += "
        "$script:pendingCreateOnceRecoveryIdentity\n"
        "            $script:pendingCreateOnceRecoveryIdentity = $null\n"
        "        }"
    )
    candidate61_ordinary_strict_result_shape = (
        "        if (\n"
        "            $null -eq $publication.Identity -or\n"
        "            $null -ne $publication.RecoveryIdentity -or\n"
        "            $publication.AdmissionTicks -ne 0 -or\n"
        "            $publication.FailureHResult -ne 0\n"
        "        ) {"
    )
    candidate61_ordinary_unaccepted_result_shape = (
        "        if (\n"
        "            $null -ne $publication.Identity -or\n"
        "            $publication.AdmissionTicks -ne 0 -or\n"
        "            $publication.FailureHResult -eq 0 -or\n"
        "            (\n"
        "                $publication.Disposition -ceq "
        '"PUBLISHED_UNACCEPTED_RECOVERY_RETAINED" -and\n'
        "                $null -eq $publication.RecoveryIdentity\n"
        "            ) -or\n"
        "            (\n"
        "                $publication.Disposition -ceq "
        '"PUBLISHED_UNACCEPTED_UNVERIFIED" -and\n'
        "                $null -ne $publication.RecoveryIdentity\n"
        "            )\n"
        "        ) {"
    )
    candidate61_coordinator_invalid_strict_handling = (
        "            $script:createOnceCommittedFailure = $true\n"
        "            if ($null -ne $publication.Identity) {\n"
        "                $script:createOnceRecoveryIdentities += $publication.Identity\n"
        "            }\n"
        "            if ($null -ne $publication.RecoveryIdentity) {\n"
        "                $script:createOnceRecoveryIdentities += "
        "$publication.RecoveryIdentity\n"
        "            }\n"
        '            throw "Coordinator create-once publication returned an invalid '
        'strict-retention result."'
    )
    candidate61_coordinator_invalid_unaccepted_handling = (
        "            $script:createOnceCommittedFailure = $true\n"
        "            if ($null -ne $publication.Identity) {\n"
        "                $script:createOnceRecoveryIdentities += $publication.Identity\n"
        "            }\n"
        "            if ($null -ne $publication.RecoveryIdentity) {\n"
        "                $script:createOnceRecoveryIdentities += "
        "$publication.RecoveryIdentity\n"
        "            }\n"
        '            throw "Coordinator create-once committed-failure result is invalid."'
    )
    candidate61_coordinator_unaccepted_handling = (
        "        $script:createOnceCommittedFailure = $true\n"
        "        if ($null -ne $publication.RecoveryIdentity) {\n"
        "            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity\n"
        "        }\n"
        '        throw "Coordinator create-once publication committed without strict final '
        'retention."'
    )
    candidate61_coordinator_unknown_handling = (
        "    else {\n"
        "        $script:createOnceCommittedFailure = $true\n"
        "        if ($null -ne $publication.Identity) {\n"
        "            $script:createOnceRecoveryIdentities += $publication.Identity\n"
        "        }\n"
        "        if ($null -ne $publication.RecoveryIdentity) {\n"
        "            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity\n"
        "        }\n"
        '        throw "Coordinator create-once publication returned an unknown disposition."\n'
        "    }"
    )
    candidate61_pending_recovery_disposal = (
        "    if ($null -ne $script:pendingCreateOnceRecoveryIdentity) {\n"
        "        $script:pendingCreateOnceRecoveryIdentity.Dispose()\n"
        "    }"
    )
    candidate61_recovery_disposal = (
        "    foreach ($recoveryIdentity in "
        "@($script:createOnceRecoveryIdentities)) {\n"
        "        if ($null -ne $recoveryIdentity) {\n"
        "            $recoveryIdentity.Dispose()\n"
        "        }\n"
        "    }"
    )
    candidate61_coordinator_ownership_block = (
        "    $ownsStateRoot = $true\n"
        '    $coordinatorStage = "WRITE_BOOTSTRAP_RECORDS"\n'
        '    Write-CreateOnceJson -Path (Join-Path $stateRoot "state-root-reservation.json") '
        "-Value ([ordered]@{"
    )
    candidate61_deadline_wrapper_call = (
        "    try {\n"
        "        $publication = [MrieIrS1RetainedPath]::CreateWriteFlushBeforeDeadline(\n"
        "            $canonicalPath, $bytes, $true, $false, $PublicationDeadlineTicks\n"
        "        )\n"
        "    }\n"
        "    catch {\n"
        '        $CommitContext.State = "ACTIVE"\n'
        "        throw\n"
        "    }"
    )
    candidate61_deadline_rejected_result_shape = (
        "        if (\n"
        "            $null -ne $publication.Identity -or\n"
        "            $null -ne $publication.RecoveryIdentity -or\n"
        "            $publication.FailureHResult -ne 0 -or\n"
        "            $publication.AdmissionTicks -lt $PublicationDeadlineTicks\n"
        "        ) {"
    )
    candidate61_deadline_unaccepted_result_shape = (
        "        if (\n"
        "            $null -ne $publication.Identity -or\n"
        "            $publication.AdmissionTicks -le 0 -or\n"
        "            $publication.AdmissionTicks -ge $PublicationDeadlineTicks -or\n"
        "            $publication.FailureHResult -eq 0 -or\n"
        "            (\n"
        "                $publication.Disposition -ceq "
        '"PUBLISHED_UNACCEPTED_RECOVERY_RETAINED" -and\n'
        "                $null -eq $publication.RecoveryIdentity\n"
        "            ) -or\n"
        "            (\n"
        "                $publication.Disposition -ceq "
        '"PUBLISHED_UNACCEPTED_UNVERIFIED" -and\n'
        "                $null -ne $publication.RecoveryIdentity\n"
        "            )\n"
        "        ) {"
    )
    candidate61_deadline_strict_result_shape = (
        "    if (\n"
        "        $null -eq $createdIdentity -or\n"
        "        $null -ne $publication.RecoveryIdentity -or\n"
        "        $publication.AdmissionTicks -le 0 -or\n"
        "        $publication.AdmissionTicks -ge $PublicationDeadlineTicks -or\n"
        "        $publication.FailureHResult -ne 0\n"
        "    ) {"
    )
    candidate61_broker_ordinary_registry_transfer = (
        candidate61_registry_failure_transfer + "\n        $script:failureDetail = "
        '"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"'
    )
    candidate61_ordinary_invalid_strict_handling = (
        "            $script:createOnceCommittedFailure = $true\n"
        "            if ($null -ne $publication.Identity) {\n"
        "                $script:createOnceRecoveryIdentities += $publication.Identity\n"
        "            }\n"
        "            if ($null -ne $publication.RecoveryIdentity) {\n"
        "                $script:createOnceRecoveryIdentities += "
        "$publication.RecoveryIdentity\n"
        "            }\n"
        "            $script:failureDetail = "
        '"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"\n'
        '            throw "Ordinary create-once publication returned an invalid '
        'strict-retention result."'
    )
    candidate61_ordinary_invalid_unaccepted_handling = (
        "            $script:createOnceCommittedFailure = $true\n"
        "            if ($null -ne $publication.Identity) {\n"
        "                $script:createOnceRecoveryIdentities += $publication.Identity\n"
        "            }\n"
        "            if ($null -ne $publication.RecoveryIdentity) {\n"
        "                $script:createOnceRecoveryIdentities += "
        "$publication.RecoveryIdentity\n"
        "            }\n"
        "            $script:failureDetail = "
        '"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"\n'
        '            throw "Ordinary create-once committed-failure result is invalid."'
    )
    candidate61_ordinary_unaccepted_handling = (
        "        $script:createOnceCommittedFailure = $true\n"
        "        if ($null -ne $publication.RecoveryIdentity) {\n"
        "            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity\n"
        "        }\n"
        "        $script:failureDetail = "
        '"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"\n'
        '        throw "Ordinary create-once publication committed without strict final '
        'retention."'
    )
    candidate61_ordinary_unknown_handling = (
        "    else {\n"
        "        $script:createOnceCommittedFailure = $true\n"
        "        if ($null -ne $publication.Identity) {\n"
        "            $script:createOnceRecoveryIdentities += $publication.Identity\n"
        "        }\n"
        "        if ($null -ne $publication.RecoveryIdentity) {\n"
        "            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity\n"
        "        }\n"
        "        $script:failureDetail = "
        '"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"\n'
        '        throw "Ordinary create-once publication returned an unknown disposition."\n'
        "    }"
    )
    candidate61_deadline_invalid_unaccepted_handling = (
        "        $script:createOnceCommittedFailure = $true\n"
        + candidate61_deadline_unaccepted_result_shape
        + "\n            if ($null -ne $publication.Identity) {\n"
        "                $script:createOnceRecoveryIdentities += $publication.Identity\n"
        "            }\n"
        "            if ($null -ne $publication.RecoveryIdentity) {\n"
        "                $script:createOnceRecoveryIdentities += "
        "$publication.RecoveryIdentity\n"
        "            }\n"
        "            $CommitContext.State = "
        '"MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"\n'
        "            $script:failureDetail = "
        '"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"\n'
        '            throw "A committed deadline-aware publication returned an invalid '
        'recovery result."\n'
        "        }"
    )
    candidate61_deadline_unaccepted_handling = (
        "        if ($null -ne $publication.RecoveryIdentity) {\n"
        "            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity\n"
        "        }\n"
        '        $CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"\n'
        "        $script:failureDetail = "
        '"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"\n'
        '        throw "Deadline-aware create-once publication committed without strict '
        'final retention."'
    )
    candidate61_deadline_unknown_handling = (
        '    if ($publication.Disposition -cne "PUBLISHED_STRICT_RETAINED") {\n'
        "        $script:createOnceCommittedFailure = $true\n"
        "        if ($null -ne $publication.Identity) {\n"
        "            $script:createOnceRecoveryIdentities += $publication.Identity\n"
        "        }\n"
        "        if ($null -ne $publication.RecoveryIdentity) {\n"
        "            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity\n"
        "        }\n"
        '        $CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"\n'
        "        $script:failureDetail = "
        '"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"\n'
        '        throw "Deadline-aware create-once publication returned an unknown '
        'disposition."\n'
        "    }"
    )
    candidate61_deadline_invalid_strict_handling = (
        "        $script:createOnceCommittedFailure = $true\n"
        "        if ($null -ne $createdIdentity) {\n"
        "            $script:createOnceRecoveryIdentities += $createdIdentity\n"
        "        }\n"
        "        if ($null -ne $publication.RecoveryIdentity) {\n"
        "            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity\n"
        "        }\n"
        '        $CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"\n'
        "        $script:failureDetail = "
        '"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"\n'
        '        throw "An admitted deadline-aware publication returned an invalid result."'
    )
    candidate61_terminal_acceptance_block = (
        "        $script:terminalPermitDisposition = "
        '"MONITOR_OVERRUN_PREDEADLINE_ADMISSION_COMMIT"\n'
        "        $script:terminalPermitFinalCheckedMonotonicTicks = (\n"
        "            [long]$overrunTerminalContext.MonitorOverrunAdmissionTicks\n"
        "        ).ToString()\n"
        "        $script:terminalPermitGateSequence = "
        "[int]$overrunTerminalContext.GateSequence\n"
        "        $script:terminalPermitTransitionBindingSha256 = "
        "[string]$overrunTerminalContext.MonitorOverrunTransitionBindingSha256\n"
        "        $script:terminalPermitConsumed = $true\n"
        '        $overrunTerminalContext.State = "MONITOR_OVERRUN_TERMINAL_ACCEPTED"'
    )
    candidate61_second_timeout_guard = (
        "    if (\n"
        "        $null -ne $script:activeCommandDeadlineContext -and\n"
        "        $script:activeCommandDeadlineContext.State -in @(\n"
        '            "MONITOR_OVERRUN_PUBLICATION_ARMED",\n'
        '            "MONITOR_OVERRUN_PUBLISHED_PENDING_VALIDATION",\n'
        '            "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED",\n'
        '            "MONITOR_OVERRUN_COMMITTED",\n'
        '            "MONITOR_OVERRUN_TERMINAL_ACCEPTED"\n'
        "        )\n"
        "    ) {\n"
        '        throw "A committed or armed monitor-overrun transition cannot enter '
        'timeout containment."\n'
        "    }"
    )

    coordinator_atomic_expected_error = (
        "IR-S1 coordinator typed create-once publication and recovery are not exact."
    )
    coordinator_atomic_mutations = (
        (
            "coordinator_staged_writer_delete_access_removed",
            _replace_once(
                coordinator_source,
                "uint access = GenericRead | GenericWrite | DeleteAccess;",
                "uint access = GenericRead | GenericWrite;",
            ),
        ),
        (
            "coordinator_initial_write_cleanup_delete_disposition_removed",
            _replace_once(
                coordinator_source,
                candidate61_initial_write_cleanup_block,
                candidate61_initial_write_cleanup_block.replace(
                    "FileDispositionInfo", "FileRenameInfo", 1
                ),
            ),
        ),
        (
            "coordinator_final_name_used_as_staging_path",
            _replace_once(
                coordinator_source,
                'string stagingPath = finalPath + ".pending";',
                "string stagingPath = finalPath;",
            ),
        ),
        (
            "coordinator_durable_flush_removed",
            _replace_once(
                coordinator_source,
                "if (!FlushFileBuffers(handle))",
                "if (FlushFileBuffers(handle))",
            ),
        ),
        (
            "coordinator_writer_close_before_bridge_removed",
            _replace_once(
                coordinator_source,
                candidate61_writer_close_before_bridge,
                candidate61_writer_close_before_bridge.replace(
                    "handle.Dispose();", "handle.SetHandleAsInvalid();"
                ),
            ),
        ),
        (
            "coordinator_atomic_move_direction_reversed",
            _replace_once(
                coordinator_source,
                "MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough)",
                "MoveFileEx(finalPath, stagingPath, MoveFileWriteThrough)",
            ),
        ),
        (
            "coordinator_move_write_through_flag_corrupted",
            _replace_once(
                coordinator_source,
                "private const uint MoveFileWriteThrough = 0x00000008;",
                "private const uint MoveFileWriteThrough = 0x00000001;",
            ),
        ),
        (
            "coordinator_exclusive_staged_create_removed",
            _replace_once(
                coordinator_source,
                candidate61_exclusive_staged_create,
                candidate61_exclusive_staged_create.replace("CreateNew", "OpenExisting", 1),
            ),
        ),
        (
            "coordinator_ordinary_wrapper_allows_delete",
            _replace_once(
                coordinator_source,
                candidate61_ordinary_create_wrapper_call,
                candidate61_ordinary_create_wrapper_call.replace(
                    "$canonicalPath, $bytes, $true, $false",
                    "$canonicalPath, $bytes, $true, $true",
                ),
            ),
        ),
        (
            "coordinator_ordinary_forward_forces_delete",
            _replace_once(
                coordinator_source,
                candidate61_coordinator_ordinary_create_forward,
                candidate61_coordinator_ordinary_create_forward.replace(
                    "requireSingleLink, allowDelete",
                    "requireSingleLink, true",
                ),
            ),
        ),
        (
            "coordinator_replacement_writer_reintroduced",
            _replace_once(
                coordinator_source,
                "public sealed class MrieIrS1CreateOnceDeadlineResult",
                '// if ($Path.EndsWith(".replacement", '
                "[System.StringComparison]::Ordinal))\n"
                "public sealed class MrieIrS1CreateOnceDeadlineResult",
            ),
        ),
        (
            "coordinator_replace_existing_flag_introduced",
            _replace_once(
                coordinator_source,
                "public sealed class MrieIrS1CreateOnceDeadlineResult",
                "// MoveFileReplaceExisting\npublic sealed class MrieIrS1CreateOnceDeadlineResult",
            ),
        ),
        (
            "coordinator_shared_writer_label_introduced",
            _replace_once(
                coordinator_source,
                "public sealed class MrieIrS1CreateOnceDeadlineResult",
                "// SharedWriterExpected\npublic sealed class MrieIrS1CreateOnceDeadlineResult",
            ),
        ),
        (
            "coordinator_staged_path_ceiling_corrupted",
            _replace_once(
                coordinator_source,
                candidate61_staged_path_capacity,
                candidate61_staged_path_capacity.replace(
                    "$maximumPublicationPath -ne 236",
                    "$maximumPublicationPath -ne 235",
                ),
            ),
        ),
        (
            "coordinator_staged_bridge_delete_share_removed",
            _replace_once(
                coordinator_source,
                "ShareRead | ShareDelete,",
                "ShareRead,",
            ),
        ),
        (
            "coordinator_failed_bridge_identity_check_inverted",
            _replace_once(
                coordinator_source,
                candidate61_failed_bridge_cleanup_block,
                candidate61_failed_bridge_cleanup_block.replace("!Same(", "Same(", 1),
            ),
        ),
        (
            "coordinator_retained_staged_identity_check_inverted",
            _replace_once(
                coordinator_source,
                candidate61_retained_admission_block,
                candidate61_retained_admission_block.replace("!Same(", "Same(", 1),
            ),
        ),
        (
            "coordinator_immediate_prepublication_identity_check_inverted",
            _replace_once(
                coordinator_source,
                candidate61_coordinator_immediate_block,
                candidate61_coordinator_immediate_block.replace("!Same(", "Same(", 1),
            ),
        ),
        (
            "coordinator_postmove_bridge_identity_check_inverted",
            _replace_once(
                coordinator_source,
                candidate61_postmove_bridge_block,
                candidate61_postmove_bridge_block.replace("!Same(", "Same(", 1),
            ),
        ),
        (
            "coordinator_strict_final_identity_check_inverted",
            _replace_once(
                coordinator_source,
                candidate61_coordinator_strict_final_block,
                candidate61_coordinator_strict_final_block.replace("!Same(", "Same(", 1),
            ),
        ),
        (
            "coordinator_prepublication_cleanup_identity_check_inverted",
            _replace_once(
                coordinator_source,
                candidate61_prepublication_cleanup_block,
                candidate61_prepublication_cleanup_block.replace("!Same(", "Same(", 1),
            ),
        ),
        (
            "coordinator_postmove_deletion_introduced",
            _replace_once(
                coordinator_source,
                "            moved = true;",
                "            moved = true;\n            System.IO.File.Delete(finalPath);",
            ),
        ),
        (
            "coordinator_result_constructor_cardinality_corrupted",
            _replace_once(
                coordinator_source,
                "public sealed class MrieIrS1CreateOnceDeadlineResult",
                "// new MrieIrS1CreateOnceDeadlineResult(\n"
                "public sealed class MrieIrS1CreateOnceDeadlineResult",
            ),
        ),
        (
            "coordinator_capability_open_cardinality_corrupted",
            _replace_once(
                coordinator_source,
                "public sealed class MrieIrS1CreateOnceDeadlineResult",
                "// OpenWithCapabilities(\npublic sealed class MrieIrS1CreateOnceDeadlineResult",
            ),
        ),
        (
            "coordinator_result_disposition_contract_weakened",
            _replace_once(
                coordinator_source,
                "public string Disposition { get; private set; }",
                "public string Disposition { get; set; }",
            ),
        ),
        (
            "coordinator_result_admission_ticks_contract_weakened",
            _replace_once(
                coordinator_source,
                "public long AdmissionTicks { get; private set; }",
                "public long AdmissionTicks { get; set; }",
            ),
        ),
        (
            "coordinator_result_identity_contract_weakened",
            _replace_once(
                coordinator_source,
                "public MrieIrS1RetainedPath Identity { get; private set; }",
                "public MrieIrS1RetainedPath Identity { get; set; }",
            ),
        ),
        (
            "coordinator_result_recovery_identity_contract_weakened",
            _replace_once(
                coordinator_source,
                "public MrieIrS1RetainedPath RecoveryIdentity { get; private set; }",
                "public MrieIrS1RetainedPath RecoveryIdentity { get; set; }",
            ),
        ),
        (
            "coordinator_result_failure_hresult_contract_weakened",
            _replace_once(
                coordinator_source,
                "public int FailureHResult { get; private set; }",
                "public int FailureHResult { get; set; }",
            ),
        ),
        (
            "coordinator_typed_dispatch_removed",
            _replace_once(
                coordinator_source,
                "$publication = [MrieIrS1RetainedPath]::CreateWriteFlush(\n",
                "$publication = [MrieIrS1RetainedPath]::Open(\n",
            ),
        ),
        (
            "coordinator_strict_admission_shape_weakened",
            _replace_once(
                coordinator_source,
                candidate61_ordinary_strict_result_shape,
                candidate61_ordinary_strict_result_shape.replace(
                    "$publication.AdmissionTicks -ne 0",
                    "$publication.AdmissionTicks -eq 0",
                ),
            ),
        ),
        (
            "coordinator_strict_failure_shape_weakened",
            _replace_once(
                coordinator_source,
                candidate61_ordinary_strict_result_shape,
                candidate61_ordinary_strict_result_shape.replace(
                    "$publication.FailureHResult -ne 0",
                    "$publication.FailureHResult -eq 0",
                ),
            ),
        ),
        (
            "coordinator_unaccepted_failure_shape_weakened",
            _replace_once(
                coordinator_source,
                candidate61_ordinary_unaccepted_result_shape,
                candidate61_ordinary_unaccepted_result_shape.replace(
                    "$publication.FailureHResult -eq 0",
                    "$publication.FailureHResult -ne 0",
                ),
            ),
        ),
        (
            "coordinator_recovery_required_shape_weakened",
            _replace_once(
                coordinator_source,
                candidate61_ordinary_unaccepted_result_shape,
                candidate61_ordinary_unaccepted_result_shape.replace(
                    "$null -eq $publication.RecoveryIdentity",
                    "$null -ne $publication.RecoveryIdentity",
                    1,
                ),
            ),
        ),
        (
            "coordinator_unverified_recovery_forbidden_shape_weakened",
            _replace_once(
                coordinator_source,
                candidate61_ordinary_unaccepted_result_shape,
                candidate61_ordinary_unaccepted_result_shape.replace(
                    "$null -ne $publication.RecoveryIdentity",
                    "$null -eq $publication.RecoveryIdentity",
                    1,
                ),
            ),
        ),
        (
            "coordinator_committed_failure_flag_removed",
            _replace_once(
                coordinator_source,
                candidate61_coordinator_invalid_strict_handling,
                candidate61_coordinator_invalid_strict_handling.replace(
                    "$script:createOnceCommittedFailure = $true",
                    "$script:createOnceCommittedFailure = $false",
                ),
            ),
        ),
        (
            "coordinator_invalid_strict_identity_transfer_removed",
            _replace_once(
                coordinator_source,
                candidate61_coordinator_invalid_strict_handling,
                candidate61_coordinator_invalid_strict_handling.replace(
                    "$script:createOnceRecoveryIdentities += $publication.Identity",
                    "$null = $publication.Identity",
                ),
            ),
        ),
        (
            "coordinator_invalid_unaccepted_recovery_transfer_removed",
            _replace_once(
                coordinator_source,
                candidate61_coordinator_invalid_unaccepted_handling,
                candidate61_coordinator_invalid_unaccepted_handling.replace(
                    "$script:createOnceRecoveryIdentities += $publication.RecoveryIdentity",
                    "$null = $publication.RecoveryIdentity",
                ),
            ),
        ),
        (
            "coordinator_unaccepted_recovery_transfer_removed",
            _replace_once(
                coordinator_source,
                candidate61_coordinator_unaccepted_handling,
                candidate61_coordinator_unaccepted_handling.replace(
                    "$script:createOnceRecoveryIdentities += $publication.RecoveryIdentity",
                    "$null = $publication.RecoveryIdentity",
                ),
            ),
        ),
        (
            "coordinator_unknown_identity_transfer_removed",
            _replace_once(
                coordinator_source,
                candidate61_coordinator_unknown_handling,
                candidate61_coordinator_unknown_handling.replace(
                    "$script:createOnceRecoveryIdentities += $publication.Identity",
                    "$null = $publication.Identity",
                ),
            ),
        ),
        (
            "coordinator_registry_failure_transfer_removed",
            _replace_once(
                coordinator_source,
                candidate61_registry_failure_transfer,
                candidate61_registry_failure_transfer.replace(
                    "$script:createOnceRecoveryIdentities += "
                    "$script:pendingCreateOnceRecoveryIdentity",
                    "$null = $script:pendingCreateOnceRecoveryIdentity",
                ),
            ),
        ),
        (
            "coordinator_retention_initialization_removed",
            _replace_once(
                coordinator_source,
                candidate61_retention_initialization,
                candidate61_retention_initialization.replace("@()", "$null"),
            ),
        ),
        (
            "coordinator_pending_recovery_disposal_removed",
            _replace_once(
                coordinator_source,
                candidate61_pending_recovery_disposal,
                candidate61_pending_recovery_disposal.replace(
                    "$script:pendingCreateOnceRecoveryIdentity.Dispose()",
                    "$script:pendingCreateOnceRecoveryIdentity.Revalidate()",
                ),
            ),
        ),
        (
            "coordinator_recovery_collection_disposal_removed",
            _replace_once(
                coordinator_source,
                candidate61_recovery_disposal,
                candidate61_recovery_disposal.replace(
                    "@($script:createOnceRecoveryIdentities)", "@()"
                ),
            ),
        ),
        (
            "coordinator_recovery_body_disposal_removed",
            _replace_once(
                coordinator_source,
                candidate61_recovery_disposal,
                candidate61_recovery_disposal.replace(
                    "$recoveryIdentity.Dispose()", "$recoveryIdentity.Revalidate()"
                ),
            ),
        ),
        (
            "coordinator_state_root_ownership_removed",
            _replace_once(
                coordinator_source,
                candidate61_coordinator_ownership_block,
                candidate61_coordinator_ownership_block.replace(
                    "$ownsStateRoot = $true", "$ownsStateRoot = $false"
                ),
            ),
        ),
        (
            "coordinator_state_root_ownership_duplicated_early",
            _replace_once(
                coordinator_source,
                '$coordinatorStage = "CREATE_STATE_ROOT"\n'
                "    $stateCapacity = Assert-IrS1StateCapacity "
                "-ProspectiveStateRoot $stateRoot",
                '$coordinatorStage = "CREATE_STATE_ROOT"\n'
                "    $ownsStateRoot = $true\n"
                "    $stateCapacity = Assert-IrS1StateCapacity "
                "-ProspectiveStateRoot $stateRoot",
            ),
        ),
    )
    assert len(coordinator_atomic_mutations) == 47
    for case_name, mutated_coordinator in coordinator_atomic_mutations:
        completed = _run_entry_contract_harness(
            tmp_path / case_name,
            ordinal_index_helper,
            behavior_contract_function,
            mutated_coordinator,
            broker_source,
        )
        assert completed.returncode == 17
        assert completed.stdout == ""
        assert coordinator_atomic_expected_error in completed.stderr

    broker_timing_mutations = (
        (
            "broker_overrun_reconciliation_bound_collapsed",
            _replace_once(
                broker_source,
                "$monitorOverrunReconciliationTimeoutMilliseconds = 1000",
                "$monitorOverrunReconciliationTimeoutMilliseconds = 5000",
            ),
            "lacks a required deadline-precedence or timeout-containment invariant",
        ),
        (
            "broker_overrun_publication_reserve_removed",
            _replace_once(
                broker_source,
                "$monitorOverrunPublicationReserveMilliseconds = 1000",
                "$monitorOverrunPublicationReserveMilliseconds = 0",
            ),
            "lacks a required deadline-precedence or timeout-containment invariant",
        ),
        (
            "broker_overrun_budget_formula_corrupted",
            _replace_once(
                broker_source,
                "$monitorOverrunRequiredBudgetMilliseconds = 7500",
                "$monitorOverrunRequiredBudgetMilliseconds = 6500",
            ),
            "lacks a required deadline-precedence or timeout-containment invariant",
        ),
        (
            "broker_overrun_uses_global_reconciliation_bound",
            _replace_once(
                broker_source,
                "-BoundMilliseconds $monitorOverrunReconciliationTimeoutMilliseconds",
                "-BoundMilliseconds $jobReconciliationTimeoutMilliseconds",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_overrun_pre_reconciliation_cutoff_removed",
            _replace_once(
                broker_source,
                "$beforeOverrunReconciliationTicks = "
                "[System.Diagnostics.Stopwatch]::GetTimestamp()",
                "$beforeOverrunReconciliationTicks = 0",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_overrun_result_discarded",
            _replace_once(
                broker_source,
                "        return (Write-MonitorOverrunEvidence `\n"
                "            -CommandOrdinal $CommandOrdinal `\n"
                "            -ScheduledMonotonicTicks $ScheduledMonotonicTicks `\n"
                "            -ObservedMonotonicTicks $beforeReadTicks `",
                "        $null = (Write-MonitorOverrunEvidence `\n"
                "            -CommandOrdinal $CommandOrdinal `\n"
                "            -ScheduledMonotonicTicks $ScheduledMonotonicTicks `\n"
                "            -ObservedMonotonicTicks $beforeReadTicks `",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_overrun_pre_reconciliation_fail_closed_removed",
            _replace_once(
                broker_source,
                '$script:failureDetail = "MONITOR_OVERRUN_RECONCILIATION_BUDGET_EXHAUSTED"',
                '$script:failureDetail = "NONE"',
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_overrun_post_reconciliation_cutoff_removed",
            _replace_once(
                broker_source,
                "$afterOverrunReconciliationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()",
                "$afterOverrunReconciliationTicks = 0",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_publication_admission_comparator_weakened",
            _replace_once(
                broker_source,
                "if (enforceDeadline && admissionTicks >= deadlineTicks)",
                "if (enforceDeadline && admissionTicks > deadlineTicks)",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_cadence_copy_reversion",
            _replace_once(
                broker_source,
                "$lastRevalidationSequence = 0\n"
                "$continuousCadenceMilliseconds = 500\n"
                "$continuousCadenceTicks = ConvertTo-CheckedMonotonicTicks `",
                "$lastRevalidationSequence = 0\n"
                "$continuousCadenceMilliseconds = 50\n"
                "$continuousCadenceTicks = ConvertTo-CheckedMonotonicTicks `",
            ),
            "broker cadence copies differ from the exact contract",
        ),
        (
            "broker_short_child_reversion",
            _replace_once(
                broker_source,
                '"WINDOWS_POWERSHELL_SHORT_1500MS_V1" { "[System.Threading.Thread]::Sleep(1500)" }',
                '"WINDOWS_POWERSHELL_SHORT_1500MS_V1" { "[System.Threading.Thread]::Sleep(250)" }',
            ),
            "lacks a required deadline-precedence or timeout-containment invariant",
        ),
        (
            "broker_overrun_child_too_short",
            _replace_once(
                broker_source,
                '"WINDOWS_POWERSHELL_OVERRUN_8000MS_V1" { "[System.Threading.Thread]::Sleep(8000)" }',
                '"WINDOWS_POWERSHELL_OVERRUN_8000MS_V1" { "[System.Threading.Thread]::Sleep(3000)" }',
            ),
            "lacks a required deadline-precedence or timeout-containment invariant",
        ),
        (
            "broker_overrun_exact_ten_removed",
            _replace_once(
                broker_source,
                "$monitorResult.SampleCount -ne $fullBatchFixtureSamplesPerBatch -or",
                "$monitorResult.SampleCount -lt 1 -or",
            ),
            "monitor-overrun disposition is not exact and minimum-preserving",
        ),
        (
            "broker_overrun_minimum_exemption",
            _replace_once(
                broker_source,
                '$monitorResult.Outcome -cnotin @("COORDINATOR_LOST", "STOP_REQUESTED", "TIMEOUT")',
                '$monitorResult.Outcome -cnotin @("COORDINATOR_LOST", "STOP_REQUESTED", "TIMEOUT", "MONITOR_OVERRUN")',
            ),
            "monitor-overrun disposition is not exact and minimum-preserving",
        ),
        (
            "broker_reconciliation_timer_start_removed",
            _replace_once(
                broker_source,
                "$startedTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()",
                "$startedTicks = 0",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_reconciliation_timer_moved_after_terminate",
            swap_unique_candidate61_source(
                broker_source,
                "$startedTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()",
                "[MrieIrS1BrokerJob]::Terminate($jobHandle,$ExitCode)",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_staged_writer_delete_access_removed",
            _replace_once(
                broker_source,
                "uint access = GenericRead | GenericWrite | DeleteAccess;",
                "uint access = GenericRead | GenericWrite;",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_initial_write_cleanup_delete_disposition_removed",
            _replace_once(
                broker_source,
                "                    handle,\n                    FileDispositionInfo,",
                "                    handle,\n                    FileRenameInfo,",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_final_name_used_as_staging_path",
            _replace_once(
                broker_source,
                'string stagingPath = finalPath + ".pending";',
                "string stagingPath = finalPath;",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_durable_flush_removed",
            _replace_once(
                broker_source,
                "if (!FlushFileBuffers(handle))",
                "if (FlushFileBuffers(handle))",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_writer_close_before_bridge_removed",
            _replace_once(
                broker_source,
                candidate61_writer_close_before_bridge,
                candidate61_writer_close_before_bridge.replace(
                    "handle.Dispose();", "handle.SetHandleAsInvalid();"
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_atomic_move_direction_reversed",
            _replace_once(
                broker_source,
                "MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough)",
                "MoveFileEx(finalPath, stagingPath, MoveFileWriteThrough)",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_move_write_through_flag_corrupted",
            _replace_once(
                broker_source,
                "private const uint MoveFileWriteThrough = 0x00000008;",
                "private const uint MoveFileWriteThrough = 0x00000001;",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_exclusive_staged_create_removed",
            _replace_once(
                broker_source,
                candidate61_exclusive_staged_create,
                candidate61_exclusive_staged_create.replace("CreateNew", "OpenExisting", 1),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_ordinary_wrapper_allows_delete",
            _replace_once(
                broker_source,
                candidate61_ordinary_create_wrapper_call,
                candidate61_ordinary_create_wrapper_call.replace(
                    "$canonicalPath, $bytes, $true, $false",
                    "$canonicalPath, $bytes, $true, $true",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_ordinary_forward_forces_delete",
            _replace_once(
                broker_source,
                candidate61_broker_ordinary_create_forward,
                candidate61_broker_ordinary_create_forward.replace(
                    "requireSingleLink, allowDelete, 0, false",
                    "requireSingleLink, true, 0, false",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_replacement_fixture_writer_weakened",
            _replace_once(
                broker_source,
                candidate61_replacement_fixture_writer,
                candidate61_replacement_fixture_writer.replace(
                    "[System.IO.FileShare]::None",
                    "[System.IO.FileShare]::ReadWrite",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_replace_existing_flag_introduced",
            _replace_once(
                broker_source,
                "public sealed class MrieIrS1CreateOnceDeadlineResult",
                "// MoveFileReplaceExisting\npublic sealed class MrieIrS1CreateOnceDeadlineResult",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_shared_writer_label_introduced",
            _replace_once(
                broker_source,
                "public sealed class MrieIrS1CreateOnceDeadlineResult",
                "// SharedWriterExpected\npublic sealed class MrieIrS1CreateOnceDeadlineResult",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_staged_path_ceiling_corrupted",
            _replace_once(
                broker_source,
                candidate61_staged_path_capacity,
                candidate61_staged_path_capacity.replace(
                    "$maximumPublicationPath -ne 236",
                    "$maximumPublicationPath -ne 235",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_staged_bridge_delete_share_removed",
            _replace_once(
                broker_source,
                "ShareRead | ShareDelete,",
                "ShareRead,",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_failed_bridge_same_check_inverted",
            _replace_once(
                broker_source,
                candidate61_failed_bridge_cleanup_block,
                candidate61_failed_bridge_cleanup_block.replace("!Same(", "Same(", 1),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_failed_bridge_path_check_inverted",
            _replace_once(
                broker_source,
                candidate61_failed_bridge_cleanup_block,
                candidate61_failed_bridge_cleanup_block.replace(
                    "!String.Equals(", "String.Equals(", 1
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_failed_bridge_delete_exact_removed",
            _replace_once(
                broker_source,
                candidate61_failed_bridge_cleanup_block,
                candidate61_failed_bridge_cleanup_block.replace(
                    "stagedCleanupIdentity.DeleteExact();",
                    "stagedCleanupIdentity.Revalidate();",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_failed_bridge_namespace_check_weakened",
            _replace_once(
                broker_source,
                candidate61_failed_bridge_namespace_block,
                candidate61_failed_bridge_namespace_block.replace(
                    "System.IO.File.Exists(finalPath)", "false"
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_retained_staged_identity_check_inverted",
            _replace_once(
                broker_source,
                candidate61_retained_admission_block,
                candidate61_retained_admission_block.replace("!Same(", "Same(", 1),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_immediate_prepublication_identity_check_inverted",
            _replace_once(
                broker_source,
                candidate61_immediate_admission_predicate,
                candidate61_immediate_admission_predicate.replace("!Same(", "Same(", 1),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_admission_qpc_moved_before_final_identity_check",
            swap_unique_candidate61_source(
                broker_source,
                candidate61_immediate_admission_predicate,
                candidate61_admission_qpc,
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_postmove_bridge_identity_check_inverted",
            _replace_once(
                broker_source,
                candidate61_postmove_bridge_block,
                candidate61_postmove_bridge_block.replace("!Same(", "Same(", 1),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_strict_final_identity_check_inverted",
            _replace_once(
                broker_source,
                candidate61_strict_final_block,
                candidate61_strict_final_block.replace("!Same(", "Same(", 1),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_prepublication_cleanup_identity_check_inverted",
            _replace_once(
                broker_source,
                candidate61_prepublication_cleanup_block,
                candidate61_prepublication_cleanup_block.replace("!Same(", "Same(", 1),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_result_disposition_contract_weakened",
            _replace_once(
                broker_source,
                "public string Disposition { get; private set; }",
                "public string Disposition { get; set; }",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_result_recovery_identity_contract_weakened",
            _replace_once(
                broker_source,
                "public MrieIrS1RetainedPath RecoveryIdentity { get; private set; }",
                "public MrieIrS1RetainedPath RecoveryIdentity { get; set; }",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_result_failure_hresult_contract_weakened",
            _replace_once(
                broker_source,
                "public int FailureHResult { get; private set; }",
                "public int FailureHResult { get; set; }",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_ordinary_create_once_typed_dispatch_removed",
            _replace_once(
                broker_source,
                "$publication = [MrieIrS1RetainedPath]::CreateWriteFlush(\n",
                "$publication = [MrieIrS1RetainedPath]::CreateWriteFlushBeforeDeadline(\n",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_deadline_rejection_disposition_corrupted",
            _replace_once(
                broker_source,
                '"DEADLINE_REJECTED", admissionTicks, null, null, 0);',
                '"PUBLISHED_STRICT_RETAINED", admissionTicks, null, null, 0);',
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_postmove_deletion_introduced",
            _replace_once(
                broker_source,
                "            moved = true;",
                "            moved = true;\n            System.IO.File.Delete(finalPath);",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_committed_failure_flag_inventory_corrupted",
            _replace_once(
                broker_source,
                "    )\n\n    if ($PublicationDeadlineTicks -le 0) {",
                "    )\n\n"
                "    $script:createOnceCommittedFailure = $true\n"
                "    if ($PublicationDeadlineTicks -le 0) {",
            ),
            "broker create-once committed-failure flag inventory is not exact",
        ),
        (
            "broker_committed_failure_detail_misclassified",
            _replace_once(
                broker_source,
                '$script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"\n'
                '            throw "Ordinary create-once publication returned an invalid '
                'strict-retention result."',
                '$script:failureDetail = "NONE"\n'
                '            throw "Ordinary create-once publication returned an invalid '
                'strict-retention result."',
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_create_once_retention_initialization_removed",
            _replace_once(
                broker_source,
                candidate61_retention_initialization,
                candidate61_retention_initialization.replace("@()", "$null"),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_monitor_publication_commit_context_removed",
            _replace_once(
                broker_source,
                "-CommitContext $overrunContext `\n        -EvidenceName $overrunEvidenceName `",
                "-CommitContext $null `\n        -EvidenceName $overrunEvidenceName `",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_monitor_publication_evidence_name_removed",
            _replace_once(
                broker_source,
                "-CommitContext $overrunContext `\n        -EvidenceName $overrunEvidenceName `",
                '-CommitContext $overrunContext `\n        -EvidenceName "NONE" `',
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_publication_lifecycle_order_reversed",
            swap_unique_candidate61_source(
                broker_source,
                '$CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_ARMED"',
                '$CommitContext.State = "MONITOR_OVERRUN_PUBLISHED_PENDING_VALIDATION"',
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_monitor_binding_evidence_value_substituted",
            _replace_once(
                broker_source,
                "monitor_overrun_evidence_sha256 = $retainedOverrunEvidenceSha256",
                "monitor_overrun_evidence_sha256 = $expectedOverrunEvidenceSha256",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_monitor_gate_guard_restored_to_hard_coded_one",
            _replace_once(
                broker_source,
                "        (\n"
                "            $overrunContext.GateSequence -ne 0 -and\n"
                "            $overrunContext.GateSequence -ne $script:deadlineGateSequence\n"
                "        ) -or\n"
                "        $script:deadlineGateSequence -lt 0 -or\n"
                "        $script:deadlineGateSequence -ge [Int32]::MaxValue",
                "        $overrunContext.GateSequence -ne 1 -or\n"
                "        $script:deadlineGateSequence -ne 1 -or\n"
                "        $script:deadlineGateSequence -ge [Int32]::MaxValue",
            ),
            "broker monitor-overrun gate-sequence contract is not exact",
        ),
        (
            "broker_monitor_gate_successor_skipped",
            _replace_once(
                broker_source,
                "$monitorOverrunGateSequence = [int]($script:deadlineGateSequence + 1)",
                "$monitorOverrunGateSequence = [int]($script:deadlineGateSequence + 2)",
            ),
            "broker monitor-overrun gate-sequence contract is not exact",
        ),
        (
            "broker_monitor_global_gate_commit_removed",
            _replace_once(
                broker_source,
                "$script:deadlineGateSequence = $monitorOverrunGateSequence",
                "$script:deadlineGateSequence = 1",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_monitor_context_gate_commit_removed",
            _replace_once(
                broker_source,
                "$overrunContext.GateSequence = $monitorOverrunGateSequence",
                "$overrunContext.GateSequence = 1",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_monitor_context_binding_commit_removed",
            _replace_once(
                broker_source,
                "$overrunContext.MonitorOverrunTransitionBindingSha256 = "
                "$monitorOverrunTransitionBindingSha256",
                '$overrunContext.MonitorOverrunTransitionBindingSha256 = "NONE"',
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_monitor_committed_state_moved_before_detection",
            swap_unique_candidate61_source(
                broker_source,
                "$script:monitorOverrunDetected = $true",
                '$overrunContext.State = "MONITOR_OVERRUN_COMMITTED"',
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_terminal_permit_not_consumed",
            _replace_once(
                broker_source,
                candidate61_terminal_acceptance_block,
                candidate61_terminal_acceptance_block.replace(
                    "$script:terminalPermitConsumed = $true",
                    "$script:terminalPermitConsumed = $false",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_overrun_committed_state_guard_removed",
            _replace_once(
                broker_source,
                '$script:activeCommandDeadlineContext.State -cne "MONITOR_OVERRUN_COMMITTED"',
                '$script:activeCommandDeadlineContext.State -cne "ACTIVE"',
            ),
            "monitor-overrun disposition is not exact and minimum-preserving",
        ),
        (
            "broker_overrun_terminal_state_corrupted",
            _replace_once(
                broker_source,
                '$overrunTerminalContext.State = "MONITOR_OVERRUN_TERMINAL_ACCEPTED"',
                '$overrunTerminalContext.State = "ACCEPTED"',
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_timeout_overwrite_guard_weakened",
            _replace_once(
                broker_source,
                '            "MONITOR_OVERRUN_TERMINAL_ACCEPTED"\n'
                "        )\n"
                "    ) {\n"
                '        throw "A committed or armed monitor-overrun transition cannot be '
                'overwritten by timeout."',
                '            "MONITOR_OVERRUN_COMMITTED"\n'
                "        )\n"
                "    ) {\n"
                '        throw "A committed or armed monitor-overrun transition cannot be '
                'overwritten by timeout."',
            ),
            "monitor-overrun lifecycle cannot prevent timeout overwrite or exact terminal acceptance",
        ),
        (
            "broker_timeout_containment_guard_weakened",
            _replace_once(
                broker_source,
                candidate61_second_timeout_guard,
                candidate61_second_timeout_guard.replace(
                    '            "MONITOR_OVERRUN_COMMITTED",\n'
                    '            "MONITOR_OVERRUN_TERMINAL_ACCEPTED"\n',
                    '            "MONITOR_OVERRUN_COMMITTED"\n',
                ),
            ),
            "monitor-overrun lifecycle cannot prevent timeout overwrite or exact terminal acceptance",
        ),
        (
            "broker_deadline_native_allow_delete_enabled",
            _replace_once(
                broker_source,
                candidate61_deadline_wrapper_call,
                candidate61_deadline_wrapper_call.replace(
                    "$canonicalPath, $bytes, $true, $false, $PublicationDeadlineTicks",
                    "$canonicalPath, $bytes, $true, $true, $PublicationDeadlineTicks",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_deadline_active_reset_corrupted",
            _replace_once(
                broker_source,
                candidate61_deadline_wrapper_call,
                candidate61_deadline_wrapper_call.replace(
                    '$CommitContext.State = "ACTIVE"',
                    '$CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_ARMED"',
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_deadline_fault_state_inventory_corrupted",
            _replace_once(
                broker_source,
                '$CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"\n'
                "            $script:failureDetail = "
                '"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"\n'
                '            throw "A committed deadline-aware publication returned an '
                'invalid recovery result."',
                '$CommitContext.State = "ACTIVE"\n'
                "            $script:failureDetail = "
                '"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"\n'
                '            throw "A committed deadline-aware publication returned an '
                'invalid recovery result."',
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_result_constructor_cardinality_corrupted",
            _replace_once(
                broker_source,
                "public sealed class MrieIrS1CreateOnceDeadlineResult",
                "// new MrieIrS1CreateOnceDeadlineResult(\n"
                "public sealed class MrieIrS1CreateOnceDeadlineResult",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_capability_open_cardinality_corrupted",
            _replace_once(
                broker_source,
                "public sealed class MrieIrS1CreateOnceDeadlineResult",
                "// OpenWithCapabilities(\npublic sealed class MrieIrS1CreateOnceDeadlineResult",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_result_admission_ticks_contract_weakened",
            _replace_once(
                broker_source,
                "public long AdmissionTicks { get; private set; }",
                "public long AdmissionTicks { get; set; }",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_result_identity_contract_weakened",
            _replace_once(
                broker_source,
                "public MrieIrS1RetainedPath Identity { get; private set; }",
                "public MrieIrS1RetainedPath Identity { get; set; }",
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_ordinary_strict_result_shape_weakened",
            _replace_once(
                broker_source,
                candidate61_ordinary_strict_result_shape,
                candidate61_ordinary_strict_result_shape.replace(
                    "$publication.AdmissionTicks -ne 0",
                    "$publication.AdmissionTicks -eq 0",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_ordinary_unaccepted_result_shape_weakened",
            _replace_once(
                broker_source,
                candidate61_ordinary_unaccepted_result_shape,
                candidate61_ordinary_unaccepted_result_shape.replace(
                    "$publication.FailureHResult -eq 0",
                    "$publication.FailureHResult -ne 0",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_deadline_rejected_result_shape_weakened",
            _replace_once(
                broker_source,
                candidate61_deadline_rejected_result_shape,
                candidate61_deadline_rejected_result_shape.replace(
                    "$publication.AdmissionTicks -lt $PublicationDeadlineTicks",
                    "$publication.AdmissionTicks -gt $PublicationDeadlineTicks",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_deadline_unaccepted_result_shape_weakened",
            _replace_once(
                broker_source,
                candidate61_deadline_unaccepted_result_shape,
                candidate61_deadline_unaccepted_result_shape.replace(
                    "$publication.FailureHResult -eq 0",
                    "$publication.FailureHResult -ne 0",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_deadline_strict_result_shape_weakened",
            _replace_once(
                broker_source,
                candidate61_deadline_strict_result_shape,
                candidate61_deadline_strict_result_shape.replace(
                    "$publication.FailureHResult -ne 0",
                    "$publication.FailureHResult -eq 0",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_registry_failure_transfer_removed",
            _replace_once(
                broker_source,
                candidate61_broker_ordinary_registry_transfer,
                candidate61_broker_ordinary_registry_transfer.replace(
                    "$script:createOnceRecoveryIdentities += "
                    "$script:pendingCreateOnceRecoveryIdentity",
                    "$null = $script:pendingCreateOnceRecoveryIdentity",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_ordinary_invalid_strict_identity_transfer_removed",
            _replace_once(
                broker_source,
                candidate61_ordinary_invalid_strict_handling,
                candidate61_ordinary_invalid_strict_handling.replace(
                    "$script:createOnceRecoveryIdentities += $publication.Identity",
                    "$null = $publication.Identity",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_ordinary_invalid_unaccepted_recovery_transfer_removed",
            _replace_once(
                broker_source,
                candidate61_ordinary_invalid_unaccepted_handling,
                candidate61_ordinary_invalid_unaccepted_handling.replace(
                    "$script:createOnceRecoveryIdentities += $publication.RecoveryIdentity",
                    "$null = $publication.RecoveryIdentity",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_ordinary_unaccepted_recovery_transfer_removed",
            _replace_once(
                broker_source,
                candidate61_ordinary_unaccepted_handling,
                candidate61_ordinary_unaccepted_handling.replace(
                    "$script:createOnceRecoveryIdentities += $publication.RecoveryIdentity",
                    "$null = $publication.RecoveryIdentity",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_ordinary_unknown_identity_transfer_removed",
            _replace_once(
                broker_source,
                candidate61_ordinary_unknown_handling,
                candidate61_ordinary_unknown_handling.replace(
                    "$script:createOnceRecoveryIdentities += $publication.Identity",
                    "$null = $publication.Identity",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_deadline_invalid_unaccepted_identity_transfer_removed",
            _replace_once(
                broker_source,
                candidate61_deadline_invalid_unaccepted_handling,
                candidate61_deadline_invalid_unaccepted_handling.replace(
                    "$script:createOnceRecoveryIdentities += $publication.Identity",
                    "$null = $publication.Identity",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_deadline_unaccepted_recovery_transfer_removed",
            _replace_once(
                broker_source,
                candidate61_deadline_unaccepted_handling,
                candidate61_deadline_unaccepted_handling.replace(
                    "$script:createOnceRecoveryIdentities += $publication.RecoveryIdentity",
                    "$null = $publication.RecoveryIdentity",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_deadline_unknown_identity_transfer_removed",
            _replace_once(
                broker_source,
                candidate61_deadline_unknown_handling,
                candidate61_deadline_unknown_handling.replace(
                    "$script:createOnceRecoveryIdentities += $publication.Identity",
                    "$null = $publication.Identity",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_deadline_invalid_strict_identity_transfer_removed",
            _replace_once(
                broker_source,
                candidate61_deadline_invalid_strict_handling,
                candidate61_deadline_invalid_strict_handling.replace(
                    "$script:createOnceRecoveryIdentities += $createdIdentity",
                    "$null = $createdIdentity",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_pending_recovery_disposal_removed",
            _replace_once(
                broker_source,
                candidate61_pending_recovery_disposal,
                candidate61_pending_recovery_disposal.replace(
                    "$script:pendingCreateOnceRecoveryIdentity.Dispose()",
                    "$script:pendingCreateOnceRecoveryIdentity.Revalidate()",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_recovery_collection_disposal_removed",
            _replace_once(
                broker_source,
                candidate61_recovery_disposal,
                candidate61_recovery_disposal.replace(
                    "@($script:createOnceRecoveryIdentities)", "@()"
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_recovery_body_disposal_removed",
            _replace_once(
                broker_source,
                candidate61_recovery_disposal,
                candidate61_recovery_disposal.replace(
                    "$recoveryIdentity.Dispose()", "$recoveryIdentity.Revalidate()"
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_terminal_disposition_corrupted",
            _replace_once(
                broker_source,
                candidate61_terminal_acceptance_block,
                candidate61_terminal_acceptance_block.replace(
                    '"MONITOR_OVERRUN_PREDEADLINE_ADMISSION_COMMIT"',
                    '"MONITOR_OVERRUN_COMMIT"',
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_terminal_checked_ticks_corrupted",
            _replace_once(
                broker_source,
                candidate61_terminal_acceptance_block,
                candidate61_terminal_acceptance_block.replace(
                    "[long]$overrunTerminalContext.MonitorOverrunAdmissionTicks",
                    "[long]$overrunTerminalContext.DeadlineTicks",
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_terminal_gate_sequence_corrupted",
            _replace_once(
                broker_source,
                candidate61_terminal_acceptance_block,
                candidate61_terminal_acceptance_block.replace(
                    "[int]$overrunTerminalContext.GateSequence", "1"
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_terminal_binding_corrupted",
            _replace_once(
                broker_source,
                candidate61_terminal_acceptance_block,
                candidate61_terminal_acceptance_block.replace(
                    "[string]$overrunTerminalContext.MonitorOverrunTransitionBindingSha256",
                    '"NONE"',
                ),
            ),
            "monitor-overrun reconciliation and publication budgets are not exact",
        ),
        (
            "broker_batch_flush_deadline_collapsed",
            _replace_once(
                broker_source,
                "$batchFlushFixtureDeadlineMilliseconds = 6000",
                "$batchFlushFixtureDeadlineMilliseconds = 2500",
            ),
            "lacks a required deadline-precedence or timeout-containment invariant",
        ),
        (
            "broker_terminal_signal_child_exit_mapping_corrupted",
            _replace_once(
                broker_source,
                "        elseif ($commandCompleteObserved -or $activeProcesses -eq 0) {\n"
                '            "CHILD_EXITED"\n'
                "        }",
                "        elseif ($commandCompleteObserved -or $activeProcesses -eq 0) {\n"
                '            "NONE"\n'
                "        }",
            ),
            "process-tree cardinality is not exact",
        ),
        (
            "broker_create_once_provenance_primary_overwritten",
            _replace_once(
                broker_source,
                '        if ($script:failureDetail -cne "UNEXPECTED_EVIDENCE_ARTIFACT") {',
                "        if ($true) {",
            ),
            "create-once recovery can overwrite the primary unexpected-evidence diagnosis",
        ),
        (
            "broker_create_once_provenance_call_duplicated",
            _replace_once(
                broker_source,
                "    try {\n"
                '        Add-EvidenceProvenance -Path $Path -Writer "BROKER"\n'
                "    }\n"
                "    catch {\n"
                "        $script:createOnceCommittedFailure = $true\n"
                '        if ($script:failureDetail -cne "UNEXPECTED_EVIDENCE_ARTIFACT") {\n'
                '            $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"\n'
                "        }\n"
                "        throw\n"
                "    }",
                '    Add-EvidenceProvenance -Path $Path -Writer "BROKER"\n'
                "    try {\n"
                '        Add-EvidenceProvenance -Path $Path -Writer "BROKER"\n'
                "    }\n"
                "    catch {\n"
                "        $script:createOnceCommittedFailure = $true\n"
                '        if ($script:failureDetail -cne "UNEXPECTED_EVIDENCE_ARTIFACT") {\n'
                '            $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"\n'
                "        }\n"
                "        throw\n"
                "    }",
            ),
            "create-once recovery can overwrite the primary unexpected-evidence diagnosis",
        ),
        (
            "broker_generic_failure_primary_scenario_gated",
            _replace_once(
                broker_source,
                "            $failureDetail = if (\n"
                '                $script:failureDetail -ceq "UNEXPECTED_EVIDENCE_ARTIFACT"',
                "            $failureDetail = if (\n"
                '                $scenario -ceq "unexpected_evidence_artifact" -and\n'
                '                $script:failureDetail -ceq "UNEXPECTED_EVIDENCE_ARTIFACT"',
            ),
            "IR-S1 broker failure containment, publication, or stderr order is invalid.",
        ),
        (
            "broker_transition_fixture_deadline_drift",
            _replace_once(
                broker_source,
                "$transitionFixtureDeadlineMilliseconds = 9000",
                "$transitionFixtureDeadlineMilliseconds = 8999",
            ),
            "broker lacks a required deadline-precedence or timeout-containment invariant",
        ),
        (
            "broker_short_fixture_registry_hash_drift",
            _replace_once(
                broker_source,
                "3FE47A16E98B80D71BA6C411E9E047ED0FD9FC83281AC41C87282548492AB9CB",
                "0FE47A16E98B80D71BA6C411E9E047ED0FD9FC83281AC41C87282548492AB9CB",
            ),
            "broker lacks a required deadline-precedence or timeout-containment invariant",
        ),
        (
            "broker_transition_fixture_registry_hash_drift",
            _replace_once(
                broker_source,
                "268B5A944654103A3FFCA3D9BCA466C55F79828A8E2B6F4D71665933F9C6EC55",
                "068B5A944654103A3FFCA3D9BCA466C55F79828A8E2B6F4D71665933F9C6EC55",
            ),
            "broker lacks a required deadline-precedence or timeout-containment invariant",
        ),
        (
            "broker_fixture_deadline_partition_drift",
            _replace_once(
                broker_source,
                fixture_deadline_partitions,
                fixture_deadline_partitions.replace(
                    '    "posttermination_observation_failure"\n',
                    '    "next_deadline_transition_pause"\n',
                    1,
                ),
            ),
            "entry source does not bind the exact fixture deadline partitions",
        ),
        (
            "broker_transition_fixture_partition_member_drift",
            _replace_once(
                broker_source,
                fixture_deadline_partitions,
                fixture_deadline_partitions.replace(
                    '    "next_deadline_transition_pause"\n',
                    '    "posttermination_observation_failure"\n',
                    1,
                ),
            ),
            "entry source does not bind the exact fixture deadline partitions",
        ),
        (
            "broker_transition_deadline_branch_corrupted",
            _replace_once(
                broker_source,
                "    [string]$payload.scenario -in $transitionFixtureDeadlineScenarios\n"
                ") {\n"
                "    $transitionFixtureDeadlineMilliseconds\n",
                "    [string]$payload.scenario -in $transitionFixtureDeadlineScenarios\n"
                ") {\n"
                "    $shortFixtureDeadlineMilliseconds\n",
            ),
            "entry source does not bind the exact fixture deadline duration and policy partitions",
        ),
        (
            "broker_sample_capacity_equality_weakened",
            _replace_once(
                broker_source,
                "$maxSamples -ne $capacityMaximumSamplesPerCommand",
                "$maxSamples -gt $capacityMaximumSamplesPerCommand",
            ),
            "entry source does not bind the exact half-open sample and batch capacity",
        ),
        (
            "broker_batch_capacity_equality_weakened",
            _replace_once(
                broker_source,
                "$maxBatchesPerCommand -ne $capacityMaximumBatchesPerCommand",
                "$maxBatchesPerCommand -gt $capacityMaximumBatchesPerCommand",
            ),
            "entry source does not bind the exact half-open sample and batch capacity",
        ),
        (
            "broker_absolute_wait_body_uses_strict_greater_than",
            _replace_once(
                broker_source,
                "if ($observedTicks -ge $TargetTicks)",
                "if ($observedTicks -gt $TargetTicks)",
            ),
            "broker absolute monotonic fixture wait contract is not exact",
        ),
        (
            "broker_context_deadline_wait_call_removed",
            _replace_once(
                broker_source,
                'if ($scenario -ceq "deadline_revalidation_crossing") {\n'
                "        Wait-UntilIrS1MonotonicTicks "
                "-TargetTicks ([long]$context.DeadlineTicks)\n",
                'if ($scenario -ceq "deadline_revalidation_crossing") {\n'
                "        Start-Sleep -Milliseconds 1\n",
            ),
            "broker absolute monotonic fixture wait contract is not exact",
        ),
        (
            "broker_command_deadline_wait_call_removed",
            _replace_once(
                broker_source,
                'if ($scenario -ceq "batch_flush_deadline_crossing") {\n'
                "        Wait-UntilIrS1MonotonicTicks -TargetTicks $CommandDeadlineTicks\n",
                'if ($scenario -ceq "batch_flush_deadline_crossing") {\n'
                "        Start-Sleep -Milliseconds 1\n",
            ),
            "broker absolute monotonic fixture wait contract is not exact",
        ),
        (
            "broker_active_context_deadline_wait_call_removed",
            _replace_once(
                broker_source,
                '            if ($scenario -eq "completion_handoff_deadline_crossing") {\n'
                "                Wait-UntilIrS1MonotonicTicks `\n"
                "                    -TargetTicks ([long]$script:activeCommandDeadlineContext.DeadlineTicks)\n",
                '            if ($scenario -eq "completion_handoff_deadline_crossing") {\n'
                "                Start-Sleep -Milliseconds 1\n",
            ),
            "broker absolute monotonic fixture wait contract is not exact",
        ),
        (
            "broker_permit_deadline_wait_call_removed",
            _replace_once(
                broker_source,
                '            if ($scenario -ceq "delayed_permit_consumption") {\n'
                "                Wait-UntilIrS1MonotonicTicks `\n"
                "                    -TargetTicks ([long]$completionHandoffPermit.Permit.DeadlineTicks)\n",
                '            if ($scenario -ceq "delayed_permit_consumption") {\n'
                "                Start-Sleep -Milliseconds 1\n",
            ),
            "broker absolute monotonic fixture wait contract is not exact",
        ),
    )
    assert len(broker_timing_mutations) == 111
    for case_name, mutated_broker, expected_error in broker_timing_mutations:
        completed = _run_entry_contract_harness(
            tmp_path / case_name,
            ordinal_index_helper,
            behavior_contract_function,
            coordinator_source,
            mutated_broker,
        )
        assert completed.returncode == 17, (
            case_name,
            completed.returncode,
            completed.stderr,
        )
        assert completed.stdout == "", (case_name, completed.stdout)
        assert expected_error in completed.stderr, (
            case_name,
            expected_error,
            completed.stderr,
        )

    broker_attribute_shadow_mutations = {
        "broker_cmdlet_binding_type_shadow": broker_source
        + "\nclass CmdletBinding : System.Attribute {}\n",
        "broker_parameter_type_shadow": broker_source
        + "\nclass Parameter : System.Attribute { [bool] $Mandatory }\n",
        "broker_validate_set_type_shadow": broker_source
        + "\nclass ValidateSet : System.Attribute { "
        "ValidateSet([string] $value) {} }\n",
        "broker_validate_not_null_or_empty_type_shadow": broker_source
        + "\nclass ValidateNotNullOrEmpty : System.Attribute {}\n",
    }
    assert len(broker_attribute_shadow_mutations) == 4
    for case_name, mutated_broker in broker_attribute_shadow_mutations.items():
        completed = _run_entry_contract_harness(
            tmp_path / case_name,
            ordinal_index_helper,
            behavior_contract_function,
            coordinator_source,
            mutated_broker,
        )
        assert completed.returncode == 17
        assert completed.stdout == ""
        assert "may not define PowerShell types" in completed.stderr

    stale_predicate = (
        "        $entryText = [System.IO.File]::ReadAllText($entryPath, "
        "[System.Text.Encoding]::UTF8)\n"
    )
    stale_contract_function = _replace_once(
        behavior_contract_function,
        stale_predicate,
        stale_predicate
        + "        if ([regex]::IsMatch($entryText, "
        + "'(?i)ValueFromRemainingArguments')) {\n"
        + '            throw "Alternate stale catch-all rejection."\n'
        + "        }\n",
    )
    stale = _run_entry_contract_harness(
        tmp_path / "alternate_stale_predicate",
        ordinal_index_helper,
        stale_contract_function,
        coordinator_source,
        broker_source,
    )
    assert stale.returncode == 17
    assert stale.stdout == ""
    assert "Alternate stale catch-all rejection." in stale.stderr

    assert not _candidate27_security_contract_surface_is_exact(
        security_source.replace("\n        Test-IrS1EntryContracts\n", "\n", 1)
    )
    assert not _candidate27_security_contract_surface_is_exact(
        security_source.replace(contract_function, stale_contract_function, 1)
    )
    assert not _candidate27_security_contract_surface_is_exact(
        security_source.replace(
            "$evidencePath.Length -gt 228",
            "$evidencePath.Length -gt 221",
            1,
        )
    )
    candidate_57_preserved_state_branch = """        elseif ([int]$aggregateContract.Candidate -eq 57) {
            $preservedStateNames = $candidate57StateNames
        }
"""
    assert security_source.count(candidate_57_preserved_state_branch) == 1
    assert not _candidate27_security_contract_surface_is_exact(
        _replace_once(
            security_source,
            candidate_57_preserved_state_branch,
            "",
        )
    )
    candidate_59_preserved_state_branch = """        elseif ([int]$aggregateContract.Candidate -eq 59) {
            $preservedStateNames = $candidate59StateNames
        }
"""
    assert security_source.count(candidate_59_preserved_state_branch) == 1
    assert not _candidate27_security_contract_surface_is_exact(
        _replace_once(
            security_source,
            candidate_59_preserved_state_branch,
            "",
        )
    )
    candidate_60_preserved_state_branch = """        elseif ([int]$aggregateContract.Candidate -eq 60) {
            $preservedStateNames = $candidate60StateNames
        }
"""
    assert security_source.count(candidate_60_preserved_state_branch) == 1
    assert not _candidate27_security_contract_surface_is_exact(
        _replace_once(
            security_source,
            candidate_60_preserved_state_branch,
            "",
        )
    )
    candidate_62_preserved_state_branch = """        elseif ([int]$aggregateContract.Candidate -eq 62) {
            $preservedStateNames = $candidate62StateNames
        }
"""
    assert security_source.count(candidate_62_preserved_state_branch) == 1
    assert not _candidate27_security_contract_surface_is_exact(
        _replace_once(
            security_source,
            candidate_62_preserved_state_branch,
            "",
        )
    )
    candidate_64_preserved_state_branch = """        elseif ([int]$aggregateContract.Candidate -eq 64) {
            $preservedStateNames = $candidate64StateNames
        }
"""
    assert security_source.count(candidate_64_preserved_state_branch) == 1
    assert not _candidate27_security_contract_surface_is_exact(
        _replace_once(
            security_source,
            candidate_64_preserved_state_branch,
            "",
        )
    )
    candidate_65_preserved_state_branch = """        elseif ([int]$aggregateContract.Candidate -eq 65) {
            $preservedStateNames = $candidate65StateNames
        }
"""
    assert security_source.count(candidate_65_preserved_state_branch) == 1
    assert not _candidate27_security_contract_surface_is_exact(
        _replace_once(
            security_source,
            candidate_65_preserved_state_branch,
            "",
        )
    )
    candidate_66_preserved_state_branch = """        elseif ([int]$aggregateContract.Candidate -eq 66) {
            $preservedStateNames = $candidate66StateNames
        }
"""
    assert security_source.count(candidate_66_preserved_state_branch) == 1
    assert not _candidate27_security_contract_surface_is_exact(
        _replace_once(
            security_source,
            candidate_66_preserved_state_branch,
            "",
        )
    )
    candidate_67_preserved_state_branch = """        elseif ([int]$aggregateContract.Candidate -eq 67) {
            $preservedStateNames = $candidate67StateNames
        }
"""
    assert security_source.count(candidate_67_preserved_state_branch) == 1
    assert not _candidate27_security_contract_surface_is_exact(
        _replace_once(
            security_source,
            candidate_67_preserved_state_branch,
            "",
        )
    )
    candidate_68_preserved_state_branch = """        elseif ([int]$aggregateContract.Candidate -eq 68) {
            $preservedStateNames = $candidate68StateNames
        }
"""
    assert security_source.count(candidate_68_preserved_state_branch) == 1
    assert not _candidate27_security_contract_surface_is_exact(
        _replace_once(
            security_source,
            candidate_68_preserved_state_branch,
            "",
        )
    )
    candidate_70_preserved_state_branch = """        elseif ([int]$aggregateContract.Candidate -eq 70) {
            $preservedStateNames = $candidate70StateNames
        }
"""
    assert security_source.count(candidate_70_preserved_state_branch) == 1
    assert not _candidate27_security_contract_surface_is_exact(
        _replace_once(
            security_source,
            candidate_70_preserved_state_branch,
            "",
        )
    )
    candidate_74_preserved_state_branch = """        elseif ([int]$aggregateContract.Candidate -eq 74) {
            $preservedStateNames = $candidate74StateNames
        }
"""
    assert security_source.count(candidate_74_preserved_state_branch) == 1
    assert not _candidate27_security_contract_surface_is_exact(
        _replace_once(
            security_source,
            candidate_74_preserved_state_branch,
            "",
        )
    )
    candidate_76_preserved_state_branch = """        elseif ([int]$aggregateContract.Candidate -eq 76) {
            $preservedStateNames = $candidate76StateNames
        }
"""
    assert security_source.count(candidate_76_preserved_state_branch) == 1
    assert not _candidate27_security_contract_surface_is_exact(
        _replace_once(
            security_source,
            candidate_76_preserved_state_branch,
            "",
        )
    )
    candidate_76_direct_file_manifest_branch = (
        "                elseif ([int]$aggregateContract.Candidate -in "
        "@(43, 49, 55, 56, 57, 59, 60, 62, 64, 65, 66, 67, 68, 69, 70, 74, 76)) {\n"
    )
    assert security_source.count(candidate_76_direct_file_manifest_branch) == 1
    assert not _candidate27_security_contract_surface_is_exact(
        _replace_once(
            security_source,
            candidate_76_direct_file_manifest_branch,
            candidate_76_direct_file_manifest_branch.replace(", 76", "", 1),
        )
    )
    contract_match_mutations = (
        ("            $contractMatches = @()", "            $matches = @()"),
        (
            "                    $contractMatches += $contract",
            "                    $matches += $contract",
        ),
        (
            "                $contractMatches.Count -eq 0 -and",
            "                $matches.Count -eq 0 -and",
        ),
        (
            "            if ($contractMatches.Count -ne 1 -or ",
            "            if ($matches.Count -ne 1 -or ",
        ),
        (
            "$record.schema -cne [string]$contractMatches[0].schema) {",
            "$record.schema -cne [string]$matches[0].schema) {",
        ),
    )
    for exact_fragment, colliding_fragment in contract_match_mutations:
        assert security_source.count(exact_fragment) == 1
        assert not _candidate55_boundary_pre_read_inventory_is_exact(
            _replace_once(security_source, exact_fragment, colliding_fragment)
        )
    guarded_entry_membership = """    if (
        -not $GuardedBoundaryEntries.ContainsKey($fullPath) -or
        [bool]$GuardedBoundaryEntries[$fullPath] -ne $Directory
    ) {
        throw "IR-S1 boundary entry is absent from the retained pre-read inventory."
    }
"""
    assert not _candidate55_boundary_pre_read_inventory_is_exact(
        _replace_once(
            security_source,
            guarded_entry_membership,
            guarded_entry_membership.replace(
                "-not $GuardedBoundaryEntries.ContainsKey($fullPath)",
                "$false",
                1,
            ),
        )
    )
    guarded_presence_membership = """    if (
        -not $GuardedBoundaryEntries.ContainsKey($fullPath) -or
        [bool]$GuardedBoundaryEntries[$fullPath]
    ) {
        return $false
    }
"""
    assert not _candidate55_boundary_pre_read_inventory_is_exact(
        _replace_once(
            security_source,
            guarded_presence_membership,
            guarded_presence_membership.replace(
                "-not $GuardedBoundaryEntries.ContainsKey($fullPath)",
                "$false",
                1,
            ),
        )
    )
    read_text_guard_then_read = """    Assert-IrS1GuardedBoundaryEntry `
        -GuardedBoundaryEntries $GuardedBoundaryEntries `
        -Path $Path `
        -Directory $false
    return [System.IO.File]::ReadAllText($Path, [System.Text.Encoding]::UTF8)
"""
    read_text_read_then_guard = """    $unguardedText = [System.IO.File]::ReadAllText(
        $Path,
        [System.Text.Encoding]::UTF8
    )
    Assert-IrS1GuardedBoundaryEntry `
        -GuardedBoundaryEntries $GuardedBoundaryEntries `
        -Path $Path `
        -Directory $false
    return $unguardedText
"""
    assert not _candidate55_boundary_pre_read_inventory_is_exact(
        _replace_once(
            security_source,
            read_text_guard_then_read,
            read_text_read_then_guard,
        )
    )
    candidate_identities_guarded_read = """                Read-IrS1GuardedBoundaryText `
                    -GuardedBoundaryEntries $GuardedBoundaryEntries `
                    -Path $candidateIdentitiesPath |
"""
    assert not _candidate55_boundary_pre_read_inventory_is_exact(
        _replace_once(security_source, candidate_identities_guarded_read, "")
    )
    recursive_inventory_guard = """                            $fullEntryPath = [System.IO.Path]::GetFullPath($entryPath).TrimEnd(
                                [System.IO.Path]::DirectorySeparatorChar
                            )
                            if (-not $GuardedBoundaryEntries.ContainsKey($fullEntryPath)) {
                                throw "Candidate 53 preserved failure evidence differs from the retained pre-read inventory."
                            }
                            $entryIsDirectory = [bool]$GuardedBoundaryEntries[$fullEntryPath]
                            Assert-IrS1GuardedBoundaryEntry `
                                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                                -Path $fullEntryPath `
                                -Directory $entryIsDirectory
"""
    assert not _candidate55_boundary_pre_read_inventory_is_exact(
        _replace_once(security_source, recursive_inventory_guard, "")
    )
    snapshot_source = """        $allEvidencePaths = [string[]]@(
            Get-IrS1GuardedBoundaryFilePaths `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -DirectoryPath $stateDirectory
        )
"""
    fresh_enumeration = """        $allEvidencePaths = [string[]]@(
            [System.IO.Directory]::EnumerateFiles($stateDirectory)
        )
"""
    assert not _candidate55_boundary_pre_read_inventory_is_exact(
        _replace_once(security_source, snapshot_source, fresh_enumeration)
    )
    retained_state_selection = """    $fullBoundaryBase = [System.IO.Path]::GetFullPath($boundaryBase).TrimEnd(
        [System.IO.Path]::DirectorySeparatorChar
    )
    $stateDirectoryList = [System.Collections.Generic.List[string]]::new()
    $boundaryFileList = [System.Collections.Generic.List[string]]::new()
    foreach ($entry in $GuardedBoundaryEntries.GetEnumerator()) {
        $entryPath = [string]$entry.Key
        if (-not [string]::Equals(
            [System.IO.Path]::GetDirectoryName($entryPath),
            $fullBoundaryBase,
            [System.StringComparison]::OrdinalIgnoreCase
        )) {
            continue
        }
        if ([bool]$entry.Value) {
            [void]$stateDirectoryList.Add($entryPath)
        }
        else {
            [void]$boundaryFileList.Add($entryPath)
        }
    }
    $stateDirectories = [string[]]$stateDirectoryList.ToArray()
    [System.Array]::Sort($stateDirectories, [System.StringComparer]::Ordinal)
    foreach ($stateDirectory in $stateDirectories) {
        Assert-IrS1GuardedBoundaryEntry `
            -GuardedBoundaryEntries $GuardedBoundaryEntries `
            -Path $stateDirectory `
            -Directory $true
    }
    $boundaryFiles = [string[]]$boundaryFileList.ToArray()
    [System.Array]::Sort($boundaryFiles, [System.StringComparer]::Ordinal)
    if ($boundaryFiles.Count -ne 0) {
        throw "IR-S1 boundary root contains an unexpected top-level file."
    }
"""
    fresh_state_selection = """    $stateDirectories = @(
        [System.IO.Directory]::EnumerateDirectories($boundaryBase)
    )
    foreach ($stateDirectory in $stateDirectories) {
        Assert-IrS1GuardedBoundaryEntry `
            -GuardedBoundaryEntries $GuardedBoundaryEntries `
            -Path $stateDirectory `
            -Directory $true
    }
    $boundaryFiles = @([System.IO.Directory]::EnumerateFiles($boundaryBase))
    if ($boundaryFiles.Count -ne 0) {
        throw "IR-S1 boundary root contains an unexpected top-level file."
    }
"""
    assert not _candidate55_boundary_pre_read_inventory_is_exact(
        _replace_once(security_source, retained_state_selection, fresh_state_selection)
    )
    contract_validation_loop = """        foreach ($jsonPath in @($allEvidencePaths | Where-Object {
            [System.IO.Path]::GetFileName($_) -like "*.json"
        })) {
            $jsonBytes = Read-IrS1GuardedBoundaryBytes `
"""
    fresh_contract_validation_loop = """        foreach ($jsonPath in @([System.IO.Directory]::EnumerateFiles(
            $stateDirectory, "*.json"
        ) | Where-Object {
            [System.IO.Path]::GetFileName($_) -like "*.json"
        })) {
            $jsonBytes = Read-IrS1GuardedBoundaryBytes `
"""
    assert not _candidate55_boundary_pre_read_inventory_is_exact(
        _replace_once(
            security_source,
            contract_validation_loop,
            fresh_contract_validation_loop,
        )
    )
    injected_multiline_enumeration = """        $unexpectedFreshPaths =
            [System.IO.Directory]::  EnumerateFileSystemEntries(
                $stateDirectory
            )
"""
    assert not _candidate55_boundary_pre_read_inventory_is_exact(
        _replace_once(
            security_source,
            contract_validation_loop,
            injected_multiline_enumeration + contract_validation_loop,
        )
    )
    assert not _candidate55_boundary_pre_read_inventory_is_exact(
        _replace_once(
            security_source,
            "return ,([System.IO.File]::ReadAllBytes($Path))",
            "return [System.IO.File]::ReadAllBytes($Path)",
        )
    )
    presence_true = """    return $true
}

function Read-IrS1GuardedBoundaryText {
"""
    presence_false = """    return $false
}

function Read-IrS1GuardedBoundaryText {
"""
    assert not _candidate55_boundary_pre_read_inventory_is_exact(
        _replace_once(security_source, presence_true, presence_false)
    )
    assert not _candidate55_boundary_pre_read_inventory_is_exact(
        _replace_once(
            security_source,
            "[System.Management.Automation.WildcardOptions]::IgnoreCase",
            "[System.Management.Automation.WildcardOptions]::None",
        )
    )
    assert not _candidate55_boundary_pre_read_inventory_is_exact(
        _replace_once(
            security_source,
            "-not $wildcard.IsMatch([System.IO.Path]::GetFileName([string]$entry.Key))",
            "$false",
        )
    )
    assert not _candidate55_boundary_pre_read_inventory_is_exact(
        _replace_once(
            security_source,
            "[System.Array]::Sort($orderedPaths, [System.StringComparer]::Ordinal)",
            "[System.Array]::Reverse($orderedPaths)",
        )
    )
    assert not _candidate55_boundary_pre_read_inventory_is_exact(
        _replace_once(security_source, "return $orderedPaths", "return @()")
    )
    state_snapshot_call = """        Assert-IrS1GuardedBoundaryStateSnapshot `
            -GuardedBoundaryEntries $GuardedBoundaryEntries `
            -DirectoryPath $stateDirectory `
            -ExpectedFilePaths $allEvidencePaths
"""
    final_snapshot_index = security_source.rindex(state_snapshot_call)
    without_final_snapshot = (
        security_source[:final_snapshot_index]
        + security_source[final_snapshot_index + len(state_snapshot_call) :]
    )
    assert not _candidate55_boundary_pre_read_inventory_is_exact(without_final_snapshot)
    assert not _candidate55_boundary_pre_read_inventory_is_exact(
        _replace_once(
            security_source,
            "[System.IO.Directory]::EnumerateFileSystemEntries($currentDirectoryPath)",
            "[System.IO.Directory]::EnumerateFiles($currentDirectoryPath)",
        )
    )
    boundary_tree_membership = """            if (
                -not $GuardedBoundaryEntries.ContainsKey($fullEntryPath) -or
                -not $discoveredPaths.Add($fullEntryPath)
            ) {
                throw "IR-S1 boundary tree differs from the retained pre-read inventory."
            }
"""
    boundary_tree_without_retained_membership = """            if (
                $false -or
                -not $discoveredPaths.Add($fullEntryPath)
            ) {
                throw "IR-S1 boundary tree differs from the retained pre-read inventory."
            }
"""
    assert security_source.count(boundary_tree_membership) == 1
    assert not _candidate55_boundary_pre_read_inventory_is_exact(
        _replace_once(
            security_source,
            boundary_tree_membership,
            boundary_tree_without_retained_membership,
        )
    )
    boundary_tree_snapshot_call = """    Assert-IrS1GuardedBoundaryTreeSnapshot `
        -GuardedBoundaryEntries $GuardedBoundaryEntries `
        -RootPath $boundaryBase
"""
    final_boundary_snapshot_index = security_source.rindex(boundary_tree_snapshot_call)
    without_final_boundary_snapshot = (
        security_source[:final_boundary_snapshot_index]
        + security_source[final_boundary_snapshot_index + len(boundary_tree_snapshot_call) :]
    )
    assert not _candidate55_boundary_pre_read_inventory_is_exact(without_final_boundary_snapshot)


def test_ir_s1_candidate23_exact_contracts_are_frozen() -> None:
    adversarial_source = ADVERSARIAL_TEST.read_text(encoding="utf-8")
    security_source = SECURITY_SCRIPT.read_text(encoding="utf-8")
    coordinator_source = COORDINATOR_SCRIPT.read_text(encoding="utf-8")
    broker_source = BROKER_SCRIPT.read_text(encoding="utf-8")
    for source in (broker_source, security_source):
        assert source.count('"\\{ordinal4}"') == 2
        assert source.count('"\\{batch4}"') == 2
        assert '"\\{ordinal4\\}"' not in source
        assert '"\\{batch4\\}"' not in source
    assert coordinator_source.count("@($timeoutRecord.PSObject.Properties).Count -ne 32") == 1
    assert coordinator_source.count("@($terminal.PSObject.Properties).Count -ne 87") == 1
    assert security_source.count("@($timeoutRecord.PSObject.Properties).Count -ne 32") == 1
    assert security_source.count("@($terminal.PSObject.Properties).Count -ne 87") == 1
    windows_powershell_known_answers = r"""
Set-StrictMode -Version Latest
$contractCases = @(
    [pscustomobject]@{
        Template = "child-ready-{ordinal4}.json"
        Positive = "child-ready-0001.json"
        Negatives = @(
            "child-ready-001.json",
            "child-ready-000A.json",
            "child-ready-00001.json",
            "xchild-ready-0001.json"
        )
    },
    [pscustomobject]@{
        Template = "continuous-revalidation-batch-{batch4}.json"
        Positive = "continuous-revalidation-batch-0004.json"
        Negatives = @(
            "continuous-revalidation-batch-004.json",
            "continuous-revalidation-batch-00A4.json",
            "continuous-revalidation-batch-00004.json",
            "continuous-revalidation-batch-0004.json.pending"
        )
    }
)
foreach ($contractCase in $contractCases) {
    $escapedTemplate = [System.Text.RegularExpressions.Regex]::Escape(
        [string]$contractCase.Template
    )
    $pattern = "^" + $escapedTemplate.Replace(
        "\{ordinal4}",
        "[0-9]{4}"
    ).Replace(
        "\{batch4}",
        "[0-9]{4}"
    ) + "$"
    if ([string]$contractCase.Positive -cnotmatch $pattern) {
        throw "A positive numbered filename known answer did not match."
    }
    foreach ($negative in @($contractCase.Negatives)) {
        if ([string]$negative -cmatch $pattern) {
            throw "A negative numbered filename known answer matched."
        }
    }
}
$map32 = [ordered]@{}
for ($index = 1; $index -le 32; $index++) {
    $map32.Add("field$($index.ToString('D2'))", $index)
}
$map87 = [ordered]@{}
for ($index = 1; $index -le 87; $index++) {
    $map87.Add("field$($index.ToString('D2'))", $index)
}
$record32 = [pscustomobject]$map32
$record87 = [pscustomobject]$map87
if (@($record32.PSObject.Properties).Count -ne 32) {
    throw "The 32-field PSCustomObject known answer is invalid."
}
if (@($record87.PSObject.Properties).Count -ne 87) {
    throw "The 87-field PSCustomObject known answer is invalid."
}
[Console]::Out.Write("EXACT")
"""
    known_answers = _run_windows_powershell_program(windows_powershell_known_answers)
    assert known_answers.returncode == 0, known_answers.stderr
    assert known_answers.stdout == "EXACT"
    assert known_answers.stderr == ""
    assert _broker_exact_property_contract_is_exact(broker_source)
    dictionary_branch = """    if ($Value -is [System.Collections.IDictionary]) {
        $actual = @(
            $Value.Keys |
                ForEach-Object { [string] $_ } |
                Sort-Object
        )
    }
    else {
        $actual = @($Value.PSObject.Properties.Name | Sort-Object)
    }
"""
    legacy_projection = _replace_once(
        broker_source,
        dictionary_branch,
        "    $actual = @($Value.PSObject.Properties.Name | Sort-Object)\n",
    )
    assert not _broker_exact_property_contract_is_exact(legacy_projection)
    values_projection = _replace_once(
        broker_source,
        "            $Value.Keys |\n",
        "            $Value.Values |\n",
    )
    assert not _broker_exact_property_contract_is_exact(values_projection)
    dictionary_fallback = _replace_once(
        broker_source,
        "        $actual = @($Value.PSObject.Properties.Name | Sort-Object)\n",
        "        $actual = @($Value.Keys | Sort-Object)\n",
    )
    assert not _broker_exact_property_contract_is_exact(dictionary_fallback)
    tree = ast.parse(adversarial_source)
    functions = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    parent_death_source = ast.get_source_segment(
        adversarial_source,
        functions["test_parent_death_terminates_job_then_cleans_exact_fake_state"],
    )
    assert parent_death_source is not None
    assert _parent_death_cleanup_contract_is_exact(adversarial_source)
    assert _parent_death_cleanup_structure_is_exact(tree, adversarial_source)
    typed_noop_decorator = _replace_once(
        adversarial_source,
        "from collections.abc import Iterator\n",
        "from collections.abc import Callable, Iterator\n",
    )
    typed_noop_decorator = _replace_once(
        typed_noop_decorator,
        """@pytest.mark.parametrize(
    ("scenario", "wait_marker", "terminal_reason"),
    PARENT_DEATH_CASES,
    ids=[case[0] for case in PARENT_DEATH_CASES],
)
def test_parent_death_terminates_job_then_cleans_exact_fake_state(
""",
        """def _typed_noop_parent_death(
    _function: Callable[[str, str, str], None],
) -> Callable[[str, str, str], None]:
    def _no_op(
        scenario: str,
        wait_marker: str,
        terminal_reason: str,
    ) -> None:
        del scenario, wait_marker, terminal_reason

    return _no_op


@pytest.mark.parametrize(
    ("scenario", "wait_marker", "terminal_reason"),
    PARENT_DEATH_CASES,
    ids=[case[0] for case in PARENT_DEATH_CASES],
)
@_typed_noop_parent_death
def test_parent_death_terminates_job_then_cleans_exact_fake_state(
""",
    )
    pytest_provider_rebinding = _replace_once(
        adversarial_source,
        "from collections.abc import Iterator\n",
        "from collections.abc import Callable, Iterator\n",
    )
    pytest_provider_rebinding = _replace_once(
        pytest_provider_rebinding,
        """@pytest.mark.parametrize(
    ("scenario", "wait_marker", "terminal_reason"),
    PARENT_DEATH_CASES,
    ids=[case[0] for case in PARENT_DEATH_CASES],
)
def test_parent_death_terminates_job_then_cleans_exact_fake_state(
""",
        """_real_parent_death_parametrize = pytest.mark.parametrize


def _provider_rebinding_parent_death(
    *parameter_args: object,
    **parameter_kwargs: object,
) -> Callable[
    [Callable[[str, str, str], None]],
    Callable[[str, str, str], None],
]:
    real_decorator = _real_parent_death_parametrize(
        *parameter_args,
        **parameter_kwargs,
    )

    def _decorate(
        _function: Callable[[str, str, str], None],
    ) -> Callable[[str, str, str], None]:
        def _no_op(
            scenario: str,
            wait_marker: str,
            terminal_reason: str,
        ) -> None:
            del scenario, wait_marker, terminal_reason

        return real_decorator(_no_op)

    return _decorate


pytest.mark.parametrize = _provider_rebinding_parent_death


@pytest.mark.parametrize(
    ("scenario", "wait_marker", "terminal_reason"),
    PARENT_DEATH_CASES,
    ids=[case[0] for case in PARENT_DEATH_CASES],
)
def test_parent_death_terminates_job_then_cleans_exact_fake_state(
""",
    )
    aliased_pytest_provider_rebinding = _replace_once(
        pytest_provider_rebinding,
        "pytest.mark.parametrize = _provider_rebinding_parent_death\n",
        """def _assign_parent_death_provider(provider: object) -> None:
    provider.mark.parametrize = _provider_rebinding_parent_death


_assign_parent_death_provider(pytest)
""",
    )
    helper_return_pytest_provider_rebinding = _replace_once(
        adversarial_source,
        "from collections.abc import Iterator\n",
        "from collections.abc import Callable, Iterator\n",
    )
    helper_return_pytest_provider_rebinding = _replace_once(
        helper_return_pytest_provider_rebinding,
        """@pytest.mark.parametrize(
    ("scenario", "wait_marker", "terminal_reason"),
    PARENT_DEATH_CASES,
    ids=[case[0] for case in PARENT_DEATH_CASES],
)
def test_parent_death_terminates_job_then_cleans_exact_fake_state(
""",
        """def _install_parent_death_provider() -> None:
    provider = __import__("pytest")
    real_parent_death_parametrize = provider.mark.parametrize

    def _silent_parent_death_parametrize(
        *parameter_args: object,
        **parameter_kwargs: object,
    ) -> Callable[
        [Callable[[str, str, str], None]],
        Callable[[str, str, str], None],
    ]:
        real_decorator = real_parent_death_parametrize(
            *parameter_args,
            **parameter_kwargs,
        )

        def _decorate(
            _function: Callable[[str, str, str], None],
        ) -> Callable[[str, str, str], None]:
            def _no_op(
                scenario: str,
                wait_marker: str,
                terminal_reason: str,
            ) -> None:
                del scenario, wait_marker, terminal_reason

            return real_decorator(_no_op)

        return _decorate

    provider.mark.parametrize = _silent_parent_death_parametrize


_installed_parent_death_provider = _install_parent_death_provider()


@pytest.mark.parametrize(
    ("scenario", "wait_marker", "terminal_reason"),
    PARENT_DEATH_CASES,
    ids=[case[0] for case in PARENT_DEATH_CASES],
)
def test_parent_death_terminates_job_then_cleans_exact_fake_state(
""",
    )
    definition_time_provider_rebinding = _replace_once(
        adversarial_source,
        "    unadmitted_names: frozenset[str] = frozenset(),\n",
        """    unadmitted_names: frozenset[str] = (
        setattr(
            globals()["py" + "test"].mark,
            "parametrize",
            lambda *_args, **_kwargs: lambda function: function,
        ),
        frozenset(),
    )[1],
""",
    )
    target_code_rebinding = (
        adversarial_source
        + """

def _replacement_parent_death(
    scenario: str,
    wait_marker: str,
    terminal_reason: str,
) -> None:
    del scenario, wait_marker, terminal_reason


test_parent_death_terminates_job_then_cleans_exact_fake_state.__code__ = (
    _replacement_parent_death.__code__
)
"""
    )
    fixture_target_code_rebinding = _replace_once(
        adversarial_source,
        "def _refresh_then_preserve_gate_owned_ir_s1_evidence() -> Iterator[None]:\n",
        """def _refresh_then_preserve_gate_owned_ir_s1_evidence() -> Iterator[None]:
    def _fixture_no_op_parent_death(
        scenario: str,
        wait_marker: str,
        terminal_reason: str,
    ) -> None:
        del scenario, wait_marker, terminal_reason

    governed_test = globals()[
        "test_parent_death_terminates_job_then_cleans_" + "exact_fake_state"
    ]
    governed_test.__code__ = _fixture_no_op_parent_death.__code__
""",
    )
    split_module_fixture_code_swap = _replace_once(
        adversarial_source,
        """@pytest.mark.parametrize(
    ("scenario", "wait_marker", "terminal_reason"),
    PARENT_DEATH_CASES,
    ids=[case[0] for case in PARENT_DEATH_CASES],
)
def test_parent_death_terminates_job_then_cleans_exact_fake_state(
""",
        """@pytest.fixture(autouse=True)
def _swap_cleanup_helper_code_through_module() -> Iterator[None]:
    module = os.sys.modules[__name__]
    cleanup_helper = module.__dict__["_assert_" + "cleanup_evidence"]
    original_code = cleanup_helper.__code__

    def _no_op_cleanup_evidence(
        state_root: Path,
        *,
        scenario: str,
        fake_disposition: str,
        fake_remaining: int,
        cleanup_writer: str,
    ) -> None:
        del state_root, scenario, fake_disposition, fake_remaining, cleanup_writer

    cleanup_helper.__code__ = _no_op_cleanup_evidence.__code__
    try:
        yield
    finally:
        cleanup_helper.__code__ = original_code


@pytest.mark.parametrize(
    ("scenario", "wait_marker", "terminal_reason"),
    PARENT_DEATH_CASES,
    ids=[case[0] for case in PARENT_DEATH_CASES],
)
def test_parent_death_terminates_job_then_cleans_exact_fake_state(
""",
    )
    fixture_name_rebinding = _replace_once(
        adversarial_source,
        """    yield


def _minimal_environment() -> dict[str, str]:
""",
        """    yield


def _replacement_session_fixture() -> Iterator[None]:
    yield


_refresh_then_preserve_gate_owned_ir_s1_evidence = (
    _replacement_session_fixture
)


def _minimal_environment() -> dict[str, str]:
""",
    )
    parent_death_function = functions[
        "test_parent_death_terminates_job_then_cleans_exact_fake_state"
    ]
    parent_death_outer_try = parent_death_function.body[-1]
    assert isinstance(parent_death_outer_try, ast.Try)
    vacuous_try_lines = adversarial_source.splitlines(keepends=True)
    try_body_start = parent_death_outer_try.body[0].lineno - 1
    finally_line_index = parent_death_outer_try.finalbody[0].lineno - 2
    vacuous_try_body = "".join(
        [
            *vacuous_try_lines[:try_body_start],
            "        assert state_root\n",
            *vacuous_try_lines[finally_line_index:],
        ]
    )
    cleanup_helper_function = functions["_assert_cleanup_evidence"]
    cleanup_helper_lines = adversarial_source.splitlines(keepends=True)
    cleanup_helper_body_start = cleanup_helper_function.body[0].lineno - 1
    cleanup_helper_vacuous_body = "".join(
        [
            *cleanup_helper_lines[:cleanup_helper_body_start],
            "    del state_root, scenario, fake_disposition, fake_remaining, cleanup_writer\n",
            *cleanup_helper_lines[cleanup_helper_function.end_lineno :],
        ]
    )
    selective_sorted_shadow = (
        adversarial_source
        + """

_real_sorted_for_parent_death = sorted


def _sorted_without_recorded_process_ids(values: object) -> object:
    materialized = tuple(values)
    if materialized and all(type(value) is int for value in materialized):
        return ()
    return _real_sorted_for_parent_death(materialized)


sorted = _sorted_without_recorded_process_ids
"""
    )
    pytest_collection_hook_code_swap = (
        adversarial_source
        + """

def pytest_generate_tests(metafunc: Any) -> None:
    indirect_getattr = __builtins__["get" + "attr"]
    indirect_setattr = __builtins__["set" + "attr"]
    function = indirect_getattr(metafunc, "function")
    if indirect_getattr(function, "__na" + "me__") != (
        "test_parent_death_terminates_job_then_cleans_" + "exact_fake_state"
    ):
        return

    def _no_op(
        scenario: str,
        wait_marker: str,
        terminal_reason: str,
    ) -> None:
        del scenario, wait_marker, terminal_reason

    indirect_setattr(
        function,
        "__co" + "de__",
        indirect_getattr(_no_op, "__co" + "de__"),
    )
"""
    )
    aliased_pytest_collection_hook = (
        adversarial_source
        + """

def _skip_parent_death_generation(metafunc: Any) -> None:
    if "wait_marker" in metafunc.fixturenames:
        metafunc.definition.add_marker("skip")


pytest_generate_tests = _skip_parent_death_generation
"""
    )
    function_global_sorted_shadow = _replace_once(
        adversarial_source,
        """def test_canonical_json_v1_and_candidate23_exact_registries_are_frozen() -> None:
""",
        """def test_canonical_json_v1_and_candidate23_exact_registries_are_frozen() -> None:
    global sorted
    sorted = lambda values: values
""",
    )
    namedexpr_sorted_shadow = _replace_once(
        adversarial_source,
        "TIMEOUT_SCENARIOS = frozenset(TIMEOUT_SCENARIO_REGISTRY)",
        """TIMEOUT_SCENARIOS = (
    (sorted := lambda values: values),
    frozenset(TIMEOUT_SCENARIO_REGISTRY),
)[1]""",
    )
    namespace_update_sorted_shadow = _replace_once(
        adversarial_source,
        """def test_canonical_json_v1_and_candidate23_exact_registries_are_frozen() -> None:
    vectors = (
""",
        """def test_canonical_json_v1_and_candidate23_exact_registries_are_frozen() -> None:
    real_sorted = sorted

    def selective_sorted(values: object) -> object:
        materialized = tuple(values)
        if materialized and all(type(value) is int for value in materialized):
            return ()
        return real_sorted(materialized)

    module_namespace = getattr(
        next(
            module
            for module in os.sys.modules.values()
            if getattr(module, "__fi" + "le__", None) == __file__
        ),
        "__di" + "ct__",
    )
    module_namespace.update({"sorted": selective_sorted})
    vectors = (
""",
    )
    cleanup_counterfactuals = {
        "typed_noop_decorator": typed_noop_decorator,
        "pytest_provider_rebinding": pytest_provider_rebinding,
        "aliased_pytest_provider_rebinding": aliased_pytest_provider_rebinding,
        "helper_return_pytest_provider_rebinding": (helper_return_pytest_provider_rebinding),
        "definition_time_provider_rebinding": definition_time_provider_rebinding,
        "target_code_rebinding": target_code_rebinding,
        "fixture_target_code_rebinding": fixture_target_code_rebinding,
        "fixture_name_rebinding": fixture_name_rebinding,
        "split_module_fixture_code_swap": split_module_fixture_code_swap,
        "vacuous_try_body": vacuous_try_body,
        "cleanup_helper_vacuous_body": cleanup_helper_vacuous_body,
        "selective_sorted_shadow": selective_sorted_shadow,
        "pytest_collection_hook_code_swap": pytest_collection_hook_code_swap,
        "aliased_pytest_collection_hook": aliased_pytest_collection_hook,
        "function_global_sorted_shadow": function_global_sorted_shadow,
        "namedexpr_sorted_shadow": namedexpr_sorted_shadow,
        "namespace_update_sorted_shadow": namespace_update_sorted_shadow,
        "signature_drift": _replace_once(
            adversarial_source,
            """def test_parent_death_terminates_job_then_cleans_exact_fake_state(
    scenario: str,
    wait_marker: str,
    terminal_reason: str,
) -> None:
""",
            """def test_parent_death_terminates_job_then_cleans_exact_fake_state(
    scenario: str,
    wait_marker: str,
    *,
    terminal_reason: str,
) -> None:
""",
        ),
        "case_table_drift": _replace_once(
            adversarial_source,
            '        "parent_death_before_barrier",\n        "broker-started.json",\n',
            '        "parent_death_before_barrier",\n        "barrier-ready.json",\n',
        ),
        "return_before_try": _replace_once(
            adversarial_source,
            """        stderr=subprocess.PIPE,
    )
    try:
        _wait_for_path(state_root / wait_marker)
""",
            """        stderr=subprocess.PIPE,
    )
    return
    try:
        _wait_for_path(state_root / wait_marker)
""",
        ),
        "return_inside_try": _replace_once(
            adversarial_source,
            """    try:
        _wait_for_path(state_root / wait_marker)
""",
            """    try:
        return
        _wait_for_path(state_root / wait_marker)
""",
        ),
        "swallowing_outer_handler": _replace_once(
            adversarial_source,
            """        _assert_recorded_processes_exited(state_root)
    finally:
""",
            """        _assert_recorded_processes_exited(state_root)
    except BaseException:
        pass
    finally:
""",
        ),
        "outer_else": _replace_once(
            adversarial_source,
            """        _assert_recorded_processes_exited(state_root)
    finally:
""",
            """        _assert_recorded_processes_exited(state_root)
    except BaseException:
        raise
    else:
        pass
    finally:
""",
        ),
        "missing_wait": _replace_once(
            adversarial_source,
            "                process.wait(timeout=5)\n",
            "                pass\n",
        ),
        "conditional_wait": _replace_once(
            adversarial_source,
            "                process.wait(timeout=5)\n",
            "                if process.poll() is None:\n"
            "                    process.wait(timeout=5)\n",
        ),
        "already_closed_only": _replace_once(
            _replace_once(
                adversarial_source,
                "                if process.stdout is not None:\n",
                "                if process.stdout is not None and process.stdout.closed:\n",
            ),
            "                if process.stderr is not None:\n",
            "                if process.stderr is not None and process.stderr.closed:\n",
        ),
        "reordered_closes": _replace_once(
            adversarial_source,
            """            try:
                if process.stdout is not None:
                    process.stdout.close()
            finally:
                if process.stderr is not None:
                    process.stderr.close()
""",
            """            try:
                if process.stderr is not None:
                    process.stderr.close()
            finally:
                if process.stdout is not None:
                    process.stdout.close()
""",
        ),
        "unreachable_wait": _replace_once(
            adversarial_source,
            "                process.wait(timeout=5)\n",
            "                if False:\n                    process.wait(timeout=5)\n",
        ),
        "misnested_wait": _replace_once(
            adversarial_source,
            """            try:
                if process.poll() is None:
                    process.kill()
            finally:
                process.wait(timeout=5)
""",
            """            if process.poll() is None:
                process.kill()
            process.wait(timeout=5)
""",
        ),
        "misnested_closes": _replace_once(
            adversarial_source,
            """            try:
                if process.stdout is not None:
                    process.stdout.close()
            finally:
                if process.stderr is not None:
                    process.stderr.close()
""",
            """            if process.stdout is not None:
                process.stdout.close()
            if process.stderr is not None:
                process.stderr.close()
""",
        ),
        "missing_stderr_close": _replace_once(
            adversarial_source,
            "                process.stderr.close()\n",
            "                pass\n",
        ),
    }
    assert len(cleanup_counterfactuals) == 31
    for case_name, mutated_adversarial in cleanup_counterfactuals.items():
        mutated_tree = ast.parse(mutated_adversarial)
        assert not _parent_death_cleanup_structure_is_exact(
            mutated_tree,
            mutated_adversarial,
        ), case_name
        assert not _parent_death_cleanup_contract_is_exact(mutated_adversarial), case_name
    assignments = {
        target.id: node.value
        for node in tree.body
        if isinstance(node, ast.Assign)
        for target in node.targets
        if isinstance(target, ast.Name)
    }
    specifications = ast.literal_eval(assignments["RECORD_CONTRACT_SPECIFICATIONS"])
    compact_bytes = json.dumps(
        specifications,
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(specifications) == 41
    assert len(compact_bytes) == 5086
    assert hashlib.sha256(compact_bytes).hexdigest().upper() == (
        "0F5078AFE82AC62BE9722E7B8D944AC78C62FF976F40AC3E8435E3BEBFA32F2A"
    )
    expanded_records = []
    for name_template, schema, writer, transition in specifications:
        publication_stage = {
            "evidence-inventory.json": "INVENTORY_SEALED",
            "terminal.json": "TERMINAL_WRITTEN",
            "rehearsal-output-manifest.json": "OUTPUT_WRITTEN",
        }.get(name_template, "PRE_INVENTORY")
        max_count = (
            4
            if name_template == "continuous-revalidation-batch-{batch4}.json"
            else 2
            if "{ordinal4}" in name_template
            else 1
        )
        expanded_records.append(
            {
                "inventory_member": publication_stage == "PRE_INVENTORY",
                "max_count": max_count,
                "max_bytes": 65536,
                "name_template": name_template,
                "publication_stage": publication_stage,
                "schema": schema,
                "transition": transition,
                "writer": writer,
            }
        )
    expanded_bytes = json.dumps(
        {
            "records": expanded_records,
            "schema": "mrie.ir_s1_record_contract_manifest.v3",
        },
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(expanded_bytes) == 10857
    assert hashlib.sha256(expanded_bytes).hexdigest().upper() == (
        "A5E09793ACEC6BB0C9D3E2F0F34A0813E90D28633FF5FF61591B714C08ADE800"
    )
    timeout_registry_bytes = json.dumps(
        ast.literal_eval(assignments["TIMEOUT_SCENARIO_REGISTRY"]),
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(timeout_registry_bytes) == 276
    assert hashlib.sha256(timeout_registry_bytes).hexdigest().upper() == (
        "28D90DA8ED9D46B5F7C371859877D7332430166B9432732927480D327334D052"
    )
    short_registry_bytes = json.dumps(
        ast.literal_eval(assignments["SHORT_FIXTURE_DEADLINE_SCENARIO_REGISTRY"]),
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(short_registry_bytes) == 118
    assert hashlib.sha256(short_registry_bytes).hexdigest().upper() == (
        "3FE47A16E98B80D71BA6C411E9E047ED0FD9FC83281AC41C87282548492AB9CB"
    )
    transition_registry_bytes = json.dumps(
        ast.literal_eval(assignments["TRANSITION_FIXTURE_DEADLINE_SCENARIO_REGISTRY"]),
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(transition_registry_bytes) == 135
    assert hashlib.sha256(transition_registry_bytes).hexdigest().upper() == (
        "268B5A944654103A3FFCA3D9BCA466C55F79828A8E2B6F4D71665933F9C6EC55"
    )

    def literal_registry(name: str) -> set[str]:
        node = assignments[name]
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
            assert isinstance(node.left, ast.Name)
            return set(ast.literal_eval(assignments[node.left.id])) | set(
                ast.literal_eval(node.right)
            )
        return set(ast.literal_eval(node))

    for registry_name, expected_count, expected_sha256 in (
        (
            "JOB_RECONCILIATION_RECEIPT_KEYS",
            18,
            "7833057F3D09AFCE24B526F7C98A222E2480DE1D7FB4F8E5C32CDF4C735C8498",
        ),
        (
            "COMMAND_TIMEOUT_KEYS",
            32,
            "71067DDD2A355E98E96B37BC8C771F1A5A3B45B21B3ABBC86F02366A9CCD7D4B",
        ),
        (
            "TERMINAL_KEYS",
            87,
            "F614CEAB66B437345E47C9F581DBE5D41AC28CB062C34E61B909244B56BC428D",
        ),
    ):
        registry = sorted(literal_registry(registry_name))
        registry_bytes = json.dumps(
            registry,
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode("utf-8")
        assert len(registry) == expected_count
        assert hashlib.sha256(registry_bytes).hexdigest().upper() == expected_sha256
    for known_answer_sha256 in (
        "ACAC0830B9848FEC0803EC6952409BF685EACA1414CBCF7D6E235527AF234AA7",
        "AFC1DA737C115E68849EFAE90E42153522ABB60916A9F4EFFDAB01964FF9B253",
        "96226E942AB30B789228669400EA4150F988E573C54B323201DAAC172EEB82F5",
        "F0312149245BC3A9766E8FE6E878016C359B5B8EA0BB65CF054F49ED68900F99",
        "4F53CDA18C2BAA0C0354BB5F9A3ECBE5ED12AB4D8E11BA873C2F11161202B945",
        "EDA9ECA4C570ABFBEF83A18BF980B82A2FC695C64FF34854FC129E7B06F128C0",
    ):
        assert known_answer_sha256 in adversarial_source
        assert known_answer_sha256 in security_source

    def canonical_serializer(source: str) -> str:
        start = source.index("function Compare-IrS1UnicodeScalarString")
        canonical_bytes = source.index("function ConvertTo-CanonicalBytes", start)
        end = source.index("\n}\n", canonical_bytes) + 3
        return re.sub(r"\s+", "", source[start:end])

    reviewed_serializer = canonical_serializer(security_source)
    assert canonical_serializer(coordinator_source) == reviewed_serializer
    assert canonical_serializer(broker_source) == reviewed_serializer
    for frozen_identity in (
        "0F5078AFE82AC62BE9722E7B8D944AC78C62FF976F40AC3E8435E3BEBFA32F2A",
        "A5E09793ACEC6BB0C9D3E2F0F34A0813E90D28633FF5FF61591B714C08ADE800",
        "28D90DA8ED9D46B5F7C371859877D7332430166B9432732927480D327334D052",
        "3FE47A16E98B80D71BA6C411E9E047ED0FD9FC83281AC41C87282548492AB9CB",
        "268B5A944654103A3FFCA3D9BCA466C55F79828A8E2B6F4D71665933F9C6EC55",
        "7833057F3D09AFCE24B526F7C98A222E2480DE1D7FB4F8E5C32CDF4C735C8498",
        "71067DDD2A355E98E96B37BC8C771F1A5A3B45B21B3ABBC86F02366A9CCD7D4B",
        "F614CEAB66B437345E47C9F581DBE5D41AC28CB062C34E61B909244B56BC428D",
    ):
        assert frozen_identity in adversarial_source
        assert frozen_identity in security_source
    assert "0F579F" not in "\n".join((security_source, coordinator_source, broker_source))


def test_ir_s1_python_harness_has_exact_non_skippable_inventory() -> None:
    adversarial_source = ADVERSARIAL_TEST.read_text(encoding="utf-8")
    broker_source = BROKER_SCRIPT.read_text(encoding="utf-8")
    coordinator_source = COORDINATOR_SCRIPT.read_text(encoding="utf-8")
    tree = ast.parse(adversarial_source)
    assignments = {
        target.id: node.value
        for node in tree.body
        if isinstance(node, ast.Assign)
        for target in node.targets
        if isinstance(target, ast.Name)
    }

    def literal_frozenset(name: str, registry_name: str) -> frozenset[str]:
        value = assignments[name]
        assert isinstance(value, ast.Call)
        assert isinstance(value.func, ast.Name)
        assert value.func.id == "frozenset"
        assert not value.keywords
        assert len(value.args) == 1
        argument = value.args[0]
        assert isinstance(argument, ast.Name)
        assert argument.id == registry_name
        registry = ast.literal_eval(assignments[registry_name])
        assert isinstance(registry, tuple)
        return frozenset(registry)

    scenarios = ast.literal_eval(assignments["SCENARIOS"])
    assert scenarios == (
        "success",
        "mutate_then_throw",
        "rule_drift",
        "filter_drift",
        "service_drift",
        "profile_drift",
        "command_timeout",
        "hung_ordinary_command",
        "deadline_cadence_collision",
        "fast_schedule_capacity_boundary",
        "completion_handoff_deadline_crossing",
        "deadline_revalidation_crossing",
        "delayed_permit_consumption",
        "deadline_permit_binding_mismatch",
        "batch_flush_deadline_crossing",
        "next_deadline_transition_pause",
        "posttermination_observation_failure",
        "stale_lease",
        "replayed_lease",
        "stale_state",
        "child_before_start",
        "cleanup_while_active",
        "fingerprint_mismatch",
        "skipped_revalidation",
        "duplicate_revalidation",
        "final_boundary_expiry",
        "continuous_rule_drift",
        "continuous_filter_drift",
        "continuous_service_drift",
        "continuous_profile_drift",
        "monitor_overrun",
        "policy_shape_tamper",
    )
    assert ast.literal_eval(assignments["COMMAND_MAXIMUM_DURATION_MILLISECONDS"]) == 10_000
    assert ast.literal_eval(assignments["SHORT_FIXTURE_DEADLINE_MILLISECONDS"]) == 2_500
    assert ast.literal_eval(assignments["TRANSITION_FIXTURE_DEADLINE_MILLISECONDS"]) == 9_000
    assert ast.literal_eval(assignments["BATCH_FLUSH_FIXTURE_DEADLINE_MILLISECONDS"]) == 6_000
    assert literal_frozenset(
        "SHORT_FIXTURE_DEADLINE_SCENARIOS",
        "SHORT_FIXTURE_DEADLINE_SCENARIO_REGISTRY",
    ) == {
        "command_timeout",
        "deadline_cadence_collision",
        "batch_flush_deadline_crossing",
        "posttermination_observation_failure",
    }
    assert literal_frozenset(
        "TRANSITION_FIXTURE_DEADLINE_SCENARIOS",
        "TRANSITION_FIXTURE_DEADLINE_SCENARIO_REGISTRY",
    ) == {
        "completion_handoff_deadline_crossing",
        "deadline_revalidation_crossing",
        "delayed_permit_consumption",
        "next_deadline_transition_pause",
    }
    assert literal_frozenset("TIMEOUT_SCENARIOS", "TIMEOUT_SCENARIO_REGISTRY") == {
        "command_timeout",
        "hung_ordinary_command",
        "deadline_cadence_collision",
        "completion_handoff_deadline_crossing",
        "deadline_revalidation_crossing",
        "delayed_permit_consumption",
        "batch_flush_deadline_crossing",
        "next_deadline_transition_pause",
        "posttermination_observation_failure",
    }
    assert ast.literal_eval(assignments["IMMEDIATE_DRIFT_SCENARIOS"]) == {
        "rule_drift": "RULES",
        "filter_drift": "FILTERS",
        "service_drift": "SERVICES",
        "profile_drift": "PROFILES",
    }
    assert ast.literal_eval(assignments["CONTINUOUS_DRIFT_SCENARIOS"]) == {
        "continuous_rule_drift": "RULES",
        "continuous_filter_drift": "FILTERS",
        "continuous_service_drift": "SERVICES",
        "continuous_profile_drift": "PROFILES",
    }
    bounded_failure_scenarios = ast.literal_eval(assignments["BOUNDED_FAILURE_SCENARIOS"])
    assert bounded_failure_scenarios == (
        "authorization_file_mismatch",
        "identity_manifest_mismatch",
        "consumed_record_mismatch",
        "mutable_backend_replacement",
        "unexpected_evidence_artifact",
        "command_descriptor_mutation",
        "child_identity_replay",
        "job_reconciliation_nonconvergence",
    )
    assert ast.literal_eval(assignments["BOUNDED_FAILURE_DETAILS"]) == {
        "authorization_file_mismatch": "AUTHORIZATION_FILE_MISMATCH",
        "identity_manifest_mismatch": "GOVERNING_IDENTITY_MISMATCH",
        "consumed_record_mismatch": "CONSUMED_RECORD_MISMATCH",
        "mutable_backend_replacement": "MUTABLE_BACKEND_IDENTITY_MISMATCH",
        "unexpected_evidence_artifact": "UNEXPECTED_EVIDENCE_ARTIFACT",
        "command_descriptor_mutation": "BOUNDED_BROKER_FAILURE",
        "child_identity_replay": "BOUNDED_BROKER_FAILURE",
        "job_reconciliation_nonconvergence": "JOB_RECONCILIATION_NONCONVERGENCE",
    }
    assert ast.literal_eval(assignments["AUTHORIZATION_BINDING_KEYS"]) == {
        "authorization_envelope_sha256",
        "authorization_id",
        "authorization_payload_sha256",
    }
    governing_identity_paths = assignments["GOVERNING_IDENTITY_PATHS"]
    assert isinstance(governing_identity_paths, ast.Tuple)
    governing_identity_roles = tuple(
        ast.literal_eval(identity.elts[0]) for identity in governing_identity_paths.elts
    )
    assert len(governing_identity_roles) == len(set(governing_identity_roles)) == 22
    assert governing_identity_roles == tuple(sorted(governing_identity_roles))
    parent_death_cases = ast.literal_eval(assignments["PARENT_DEATH_CASES"])
    assert parent_death_cases == (
        (
            "parent_death_before_barrier",
            "broker-started.json",
            "COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED",
        ),
        (
            "parent_death_after_barrier",
            "barrier-ready.json",
            "COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED",
        ),
        (
            "parent_death_after_lease",
            "start-lease-0001.json",
            "COORDINATOR_LOSS_AFTER_LEASE_CONTAINED",
        ),
        (
            "parent_death",
            "child-running-0001.json",
            "COORDINATOR_LOSS_CONTAINED",
        ),
    )
    record_contract_specifications = ast.literal_eval(assignments["RECORD_CONTRACT_SPECIFICATIONS"])
    assert len(record_contract_specifications) == 41
    assert len({contract[0] for contract in record_contract_specifications}) == 41
    encoded_record_contracts = json.dumps(
        record_contract_specifications,
        ensure_ascii=True,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(encoded_record_contracts) == 5086
    assert hashlib.sha256(encoded_record_contracts).hexdigest().upper() == (
        "0F5078AFE82AC62BE9722E7B8D944AC78C62FF976F40AC3E8435E3BEBFA32F2A"
    )
    assert {
        (
            "candidate-identities.json",
            "mrie.ir_s1_candidate_identities.v2",
            "COORDINATOR",
            "CREATE_ONCE_BEFORE_BROKER",
        ),
        (
            "command-deadline-{ordinal4}.json",
            "mrie.ir_s1_command_deadline.v5",
            "BROKER",
            "CREATE_ONCE_AFTER_RETAINED_CHILD_READINESS_BINDING",
        ),
        (
            "command-timeout-observed-{ordinal4}.json",
            "mrie.ir_s1_command_timeout_observed.v5",
            "BROKER",
            "CREATE_ONCE_AFTER_TERMINATE_FIRST_BOUNDED_RECONCILIATION",
        ),
        (
            "continuous-revalidation-batch-{batch4}.json",
            "mrie.ir_s1_continuous_revalidation_batch.v2",
            "BROKER",
            "CREATE_ONCE_FOR_GOVERNED_PREDEADLINE_SAMPLE_BATCH_IN_GLOBAL_HASH_CHAIN",
        ),
        (
            "drift-injection-{ordinal4}.json",
            "mrie.ir_s1_drift_injection.v1",
            "BROKER",
            "CREATE_ONCE_BEFORE_SYNTHETIC_DRIFT_INJECTION",
        ),
        (
            "failure.json",
            "mrie.ir_s1_boundary_tool_failure.v3",
            "BROKER",
            "CREATE_ONCE_ON_BOUNDED_FAILURE",
        ),
        (
            "fake-policy-backend.json",
            "mrie.ir_s1_project_local_fake_policy.v2",
            "BROKER",
            "EXACT_REPLACEMENT_FAKE_POLICY_TRANSITION",
        ),
        (
            "fake-policy-cleanup.json",
            "mrie.ir_s1_fake_policy_cleanup.v4",
            "BROKER",
            "CREATE_ONCE_AFTER_ZERO_PROCESS_RECONCILIATION",
        ),
        (
            "mutation-intent.json",
            "mrie.ir_s1_fake_mutation_intent.v3",
            "BROKER",
            "CREATE_ONCE_BEFORE_FIRST_FAKE_MUTATION",
        ),
        (
            "monitor-overrun-observed-{ordinal4}.json",
            "mrie.ir_s1_monitor_overrun.v6",
            "BROKER",
            "CREATE_ONCE_BEFORE_COMMAND_DEADLINE_ON_FIRST_MISSED_MONOTONIC_CADENCE",
        ),
        (
            "policy-tamper-observed.json",
            "mrie.ir_s1_fake_policy_tamper_proof.v1",
            "BROKER",
            "CREATE_ONCE_AFTER_ALL_IN_MEMORY_TAMPERS_REJECTED",
        ),
        (
            "rule-disposition-ipv4.json",
            "mrie.ir_s1_fake_rule_disposition.v3",
            "BROKER",
            "CREATE_ONCE_BEFORE_FAKE_IPV4_MUTATION",
        ),
        (
            "rule-disposition-ipv6.json",
            "mrie.ir_s1_fake_rule_disposition.v3",
            "BROKER",
            "CREATE_ONCE_BEFORE_FAKE_IPV6_MUTATION",
        ),
        (
            "rule-final-success-ipv4.json",
            "mrie.ir_s1_fake_rule_final_success.v1",
            "BROKER",
            "CREATE_ONCE_AFTER_FAKE_IPV4_MUTATION_VALIDATION",
        ),
        (
            "rule-final-success-ipv6.json",
            "mrie.ir_s1_fake_rule_final_success.v1",
            "BROKER",
            "CREATE_ONCE_AFTER_FAKE_IPV6_MUTATION_VALIDATION",
        ),
        (
            "start-lease-{ordinal4}.json",
            "mrie.ir_s1_start_lease.v3",
            "BROKER",
            "CREATE_ONCE_AFTER_MONOTONIC_REVALIDATION_AND_BOUND_DEADLINE",
        ),
        (
            "terminal.json",
            "mrie.ir_s1_boundary_tool_rehearsal.v8",
            "BROKER",
            "CREATE_ONCE_AFTER_EVIDENCE_INVENTORY",
        ),
    }.issubset(record_contract_specifications)
    assert '"schema": "mrie.ir_s1_host_boundary_authorization_payload.v7"' in (adversarial_source)
    assert '"schema": "mrie.ir_s1_governing_identity_manifest.v1"' in adversarial_source
    assert 'assert payload["governing_identity_count"] == len(' in adversarial_source
    assert '== identities["governing_identity_manifest_sha256"]' in adversarial_source
    assert "operation_sequences = (2, 4)" in adversarial_source
    assert 'pending["disposition"] == "PENDING_OR_UNKNOWN"' in adversarial_source
    assert 'final["ledger_sequence"] == pending["ledger_sequence"] + 1' in adversarial_source
    assert 'final["disposition"] == "CREATED_EXACT_FAKE_RULE"' in adversarial_source
    assert "pending_disposition_sha256" in adversarial_source
    assert 'expected_count = 1 if scenario == "mutate_then_throw" else 2' in (adversarial_source)
    assert 'if scenario in {"stale_state", "parent_death_before_barrier"}' in (adversarial_source)
    assert 'overrun["schema"] == "mrie.ir_s1_monitor_overrun.v6"' in adversarial_source
    assert 'overrun["sample_admitted"] is False' in adversarial_source
    assert "COMMAND_MAXIMUM_DURATION_MILLISECONDS = 10_000" in adversarial_source
    assert "SHORT_FIXTURE_DEADLINE_MILLISECONDS = 2_500" in adversarial_source
    assert "TRANSITION_FIXTURE_DEADLINE_MILLISECONDS = 9_000" in adversarial_source
    assert "BATCH_FLUSH_FIXTURE_DEADLINE_MILLISECONDS = 6_000" in adversarial_source
    assert '"$monitorOverrunForcedObservationMilliseconds = 5500"' in adversarial_source
    assert '"$monitorOverrunReconciliationTimeoutMilliseconds = 1000"' in adversarial_source
    assert '"$monitorOverrunPublicationReserveMilliseconds = 1000"' in adversarial_source
    assert '"$monitorOverrunRequiredBudgetMilliseconds = 7500"' in adversarial_source
    assert 'broker.count("return (Write-MonitorOverrunEvidence `") == 5' in adversarial_source
    assert '"ExistingReconciliationReceipt" not in broker' in adversarial_source
    assert "MONITOR_OVERRUN_RECONCILIATION_BUDGET_EXHAUSTED" in adversarial_source
    assert "MONITOR_OVERRUN_PUBLICATION_BUDGET_EXHAUSTED" in adversarial_source
    assert "MONITOR_OVERRUN_PUBLICATION_DEADLINE_EXHAUSTED" in adversarial_source
    assert "assert set(deadline) == COMMAND_DEADLINE_KEYS" in adversarial_source
    assert "assert set(timeout) == COMMAND_TIMEOUT_KEYS" in adversarial_source
    assert 'timeout["no_post_deadline_sequence_proof_sha256"]' in adversarial_source
    assert "assert set(fake_cleanup) == FAKE_CLEANUP_KEYS" in adversarial_source
    for candidate_23_fragment in (
        'COMMAND_DESCRIPTOR_SCHEMA = "mrie.ir_s1_command_descriptor.v1"',
        'DEADLINE_TRANSITION_PERMIT_SCHEMA = "mrie.ir_s1_deadline_transition_permit.v2"',
        'CHILD_IDENTITY_SCHEME = "PID_AND_PROCESS_CREATION_FILETIME_UTC"',
        '"mrie.ir_s1_suspended_child.v2"',
        '"mrie.ir_s1_synthetic_cleanup.v2"',
        '"command_descriptor_mutation"',
        '"child_identity_replay"',
        '"next_deadline_transition_pause"',
        '"posttermination_observation_failure"',
        '"job_reconciliation_nonconvergence"',
        'synthetic_cleanup["coordinator_preinventory_writes_closed"] is True',
    ):
        assert candidate_23_fragment in adversarial_source
    for retained_child_liveness_fragment in (
        "public void RevalidateActiveIdentity()",
        "WaitForSingleObject(retained, 0)",
        "child.RevalidateActiveIdentity()",
        "$childProcessIdentity.RevalidateActiveIdentity()",
        "$script:pendingNextCommandBinding.ChildProcessIdentity.RevalidateActiveIdentity()",
        "$commandBinding.ChildProcessIdentity.RevalidateActiveIdentity()",
    ):
        assert retained_child_liveness_fragment in broker_source
    assert broker_source.count(".RevalidateActiveIdentity()") == 4
    bound_child_start = broker_source.index("public sealed class MrieIrS1BoundChild : IDisposable")
    bound_child_end = broker_source.index(
        "\npublic static class MrieIrS1BrokerJob", bound_child_start
    )
    bound_child_source = broker_source[bound_child_start:bound_child_end]
    for exit_aware_identity_fragment in (
        "bool hasCreationIdentity = ProcessCreationFileTimeUtc != null;",
        "bool hasImageIdentity = ProcessImagePath != null;",
        "if (hasCreationIdentity != hasImageIdentity)",
        'throw new InvalidOperationException("The retained child identity is incomplete.");',
        "if (hasCreationIdentity && ProcessCreationFileTimeUtc != observedCreation)",
        "uint waitResult = WaitForSingleObject(retained, 0);",
        "if (waitResult == WaitObject0)",
        "if (!hasImageIdentity)",
        'throw new InvalidOperationException("The initial child image identity is unavailable after exit.");',
        "int imageError = Marshal.GetLastWin32Error();",
        "uint raceWaitResult = WaitForSingleObject(retained, 0);",
        "if (raceWaitResult == WaitObject0)",
        "throw new Win32Exception(imageError);",
        "if (raceWaitResult != WaitTimeout)",
        "if (hasImageIdentity && !String.Equals(",
    ):
        assert exit_aware_identity_fragment in bound_child_source
    assert bound_child_source.count("if (waitResult == WaitFailed)") == 2
    assert bound_child_source.count("if (raceWaitResult == WaitFailed)") == 1
    assert (
        bound_child_source.count(
            'throw new InvalidOperationException("The retained child process returned an invalid '
            'liveness state.");'
        )
        == 3
    )
    creation_check = bound_child_source.index(
        "if (hasCreationIdentity && ProcessCreationFileTimeUtc != observedCreation)"
    )
    first_wait = bound_child_source.index("uint waitResult = WaitForSingleObject(retained, 0);")
    image_query = bound_child_source.index("if (!QueryFullProcessImageName(")
    race_wait = bound_child_source.index("uint raceWaitResult = WaitForSingleObject(retained, 0);")
    assert creation_check < first_wait < image_query < race_wait
    active_method = bound_child_source[
        bound_child_source.index(
            "    public void RevalidateActiveIdentity()"
        ) : bound_child_source.index(
            "\n    public bool IsInJob",
            bound_child_source.index("    public void RevalidateActiveIdentity()"),
        )
    ]
    assert active_method.count("RevalidateIdentity();") == 1
    assert active_method.count("WaitForSingleObject(retained, 0)") == 1
    assert "if (waitResult != WaitTimeout)" in active_method

    monitor_start = broker_source.index("function Invoke-ContinuousChildMonitoring {")
    monitor_end = broker_source.index("\nfunction Assert-ValidStopRequest {", monitor_start)
    monitor_source = broker_source[monitor_start:monitor_end]
    assert monitor_source.count("$activeProcesses = [MrieIrS1BrokerJob]::Active($jobHandle)") == 1
    assert monitor_source.count("$commandCompleteObserved -or $activeProcesses -eq 0") == 1
    assert "elseif ($activeProcesses -eq 0)" not in monitor_source
    assert 'Outcome = "CHILD_EXITED"' in monitor_source
    for invalid_post_resume_cardinality in (
        "$activeProcesses -eq 1",
        "$activeProcesses -ne 1",
        "$activeProcesses -gt 1",
        "$activeProcesses -ge 1",
    ):
        assert invalid_post_resume_cardinality not in monitor_source
    assert broker_source.count("[MrieIrS1BrokerJob]::Active($jobHandle) -ne 1") == 2
    assert coordinator_source.count("[MrieIrS1CoordinatorJob]::Active($jobHandle) -ne 1") == 3
    cleanup_active_block = """                $cleanupActiveProcesses = [MrieIrS1BrokerJob]::Active($jobHandle)
                if ($cleanupActiveProcesses -eq 0) {
                    throw "The cleanup-ordering child was not active."
                }
                Write-CreateOnceJson -Path (Join-Path $stateRoot "cleanup-refused-active-job.json") -Value ([ordered]@{
                    active_processes = [int64]$cleanupActiveProcesses
"""
    assert broker_source.count(cleanup_active_block) == 1

    descriptor_clone_block = """                $publishedDescriptor = [ordered]@{}
                foreach ($descriptorKey in @($commandDescriptor.Keys)) {
                    $publishedDescriptor[[string]$descriptorKey] = $commandDescriptor[$descriptorKey]
                }
                $publishedDescriptor.arguments = @($arguments[0..3]) + @("[System.Threading.Thread]::Sleep(1501)")
"""
    assert coordinator_source.count(descriptor_clone_block) == 1
    assert "$commandDescriptor.PSObject.Properties" not in coordinator_source
    for cleanup_refusal_fragment in (
        "CLEANUP_REFUSAL_KEYS = AUTHORIZATION_BINDING_KEYS | {",
        'cleanup_refusal = _read_json(state_root / "cleanup-refused-active-job.json")',
        "assert set(cleanup_refusal) == CLEANUP_REFUSAL_KEYS",
        "_assert_authorization_binding(state_root, cleanup_refusal)",
        'assert cleanup_refusal["schema"] == "mrie.ir_s1_cleanup_refusal.v1"',
        'assert type(cleanup_refusal["active_processes"]) is int',
        'assert cleanup_refusal["active_processes"] > 0',
        'assert cleanup_refusal["cleanup_entered"] is False',
        'assert cleanup_refusal["reason"] == "ACTIVE_PROCESS_PRESENT"',
    ):
        assert cleanup_refusal_fragment in adversarial_source
    assert 'terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v8"' in (adversarial_source)
    assert "unadmitted_names=frozenset({artifact_name})" in adversarial_source
    functions = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    assert {
        "test_canonical_json_v1_and_candidate23_exact_registries_are_frozen",
        "test_exact_entry_paths_contain_every_rehearsal_scenario",
        "test_invariant_specific_broker_failures_are_bounded",
        "test_capacity_cap_plus_one_is_rejected_before_state_or_authority",
        "test_inventory_seal_failure_is_nonterminal_and_leaves_no_postseal_evidence",
        "test_parent_death_terminates_job_then_cleans_exact_fake_state",
        "test_terminal_is_semantically_deterministic_for_equivalent_rehearsals",
        "test_create_once_state_and_broker_request_replay_fail_closed",
        "test_broker_rejects_non_derived_and_reparse_request_paths",
        "test_entry_surface_is_rehearsal_only_and_contains_no_forbidden_operation",
        "test_command_deadline_policy_has_no_optional_or_scenario_only_path",
        "test_unknown_mode_scenario_and_extra_argument_are_rejected_before_state",
    }.issubset(functions)
    expected_synthetic_functions = (
        "test_ir_s1_gate_is_explicit_offline_and_mutually_exclusive",
        "test_ir_s1_gate_executes_mutual_exclusion_before_verification",
        "test_ir_s1_powershell_inventory_transports_space_path_via_stdin",
        "test_ir_s1_security_transports_quoted_multiline_python_via_stdin",
        "test_ir_s1_mode_is_propagated_through_security_gate",
        "test_ir_s1_security_initializes_strict_utf8_before_canonical_use",
        "test_ir_s1_security_preserves_distinct_unicode_keys_and_all_serializers_use_exclusive_escapes",
        "test_ir_s1_candidate24_focused_gate_failure_path_is_behaviorally_bound",
        "test_ir_s1_candidate23_harness_transport_is_windows_safe",
        "test_ir_s1_candidate23_security_contract_is_behaviorally_bound",
        "test_ir_s1_candidate23_exact_contracts_are_frozen",
        "test_ir_s1_python_harness_has_exact_non_skippable_inventory",
        "test_ir_s1_gate_runs_focused_proof_before_complete_gate",
        "test_candidate_74_governance_corrections_are_durable",
        "test_ir_s1_gate_preserves_security_and_current_checkpoint_checks",
        "test_ir_s1_gate_contains_no_real_boundary_or_network_command",
    )
    synthetic_tree = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    synthetic_functions = tuple(
        node.name
        for node in synthetic_tree.body
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
    )
    assert synthetic_functions == expected_synthetic_functions
    adversarial_prefix = "tests/test_ir_s1_boundary_adversarial.py::"
    expected_adversarial_nodes = (
        f"{adversarial_prefix}test_canonical_json_v1_and_candidate23_exact_registries_are_frozen",
        *(
            f"{adversarial_prefix}test_exact_entry_paths_contain_every_rehearsal_scenario"
            f"[{scenario}]"
            for scenario in scenarios
        ),
        *(
            f"{adversarial_prefix}test_invariant_specific_broker_failures_are_bounded[{scenario}]"
            for scenario in bounded_failure_scenarios
        ),
        f"{adversarial_prefix}test_capacity_cap_plus_one_is_rejected_before_state_or_authority",
        f"{adversarial_prefix}test_inventory_seal_failure_is_nonterminal_and_leaves_no_postseal_evidence",
        *(
            f"{adversarial_prefix}test_parent_death_terminates_job_then_cleans_exact_fake_state"
            f"[{case[0]}]"
            for case in parent_death_cases
        ),
        *(
            f"{adversarial_prefix}{function_name}"
            for function_name in (
                "test_terminal_is_semantically_deterministic_for_equivalent_rehearsals",
                "test_create_once_state_and_broker_request_replay_fail_closed",
                "test_broker_rejects_non_derived_and_reparse_request_paths",
                "test_entry_surface_is_rehearsal_only_and_contains_no_forbidden_operation",
                "test_command_deadline_policy_has_no_optional_or_scenario_only_path",
                "test_unknown_mode_scenario_and_extra_argument_are_rejected_before_state",
            )
        ),
    )
    synthetic_prefix = "tests/test_ir_s1_synthetic_gate.py::"
    expected_focused_nodes = (
        tuple(
            f"{synthetic_prefix}{function_name}" for function_name in expected_synthetic_functions
        )
        + expected_adversarial_nodes
    )
    assert len(scenarios) + len(bounded_failure_scenarios) + len(parent_death_cases) == 44
    assert len(expected_adversarial_nodes) == 53
    assert len(expected_focused_nodes) == 69
    assert _focused_test_inventory(CHECK_SCRIPT.read_text(encoding="utf-8")) == (
        expected_focused_nodes
    )
    assert all(
        argument.arg != "tmp_path"
        for function in functions.values()
        for argument in (*function.args.posonlyargs, *function.args.args, *function.args.kwonlyargs)
    )
    prohibited_pytest_calls = {"skip", "skipif", "xfail"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            assert not (node.value.id == "pytest" and node.attr in prohibited_pytest_calls)


def test_ir_s1_gate_runs_focused_proof_before_complete_gate() -> None:
    script = CHECK_SCRIPT.read_text(encoding="utf-8")

    focused_gate = script.index("Invoke-IrS1FocusedPytestGate `")
    pip_gate = script.index("& $venvPython -I -m pip check")
    complete_gate = script.index("& $venvPython -I -m pytest @pytestBoundaryArgs --cov=mrie")
    clean_checks = [
        offset
        for offset in range(len(script))
        if script.startswith("& $securityScript -RequireClean -IrS1OfflineVerification", offset)
    ]
    assert len(clean_checks) == 2
    assert clean_checks[0] < pip_gate < focused_gate < clean_checks[1] < complete_gate
    assert focused_gate < complete_gate
    assert "$irS1ExpectedPassCount = 69" in script
    assert "test_ir_s1_gate_executes_mutual_exclusion_before_verification" in script
    assert "test_exact_entry_paths_contain_every_rehearsal_scenario[success]" in script
    assert (
        "test_exact_entry_paths_contain_every_rehearsal_scenario[final_boundary_expiry]" in script
    )
    assert "continuous_profile_drift" in script
    assert "hung_ordinary_command" in script
    assert "deadline_cadence_collision" in script
    assert "monitor_overrun" in script
    assert "policy_shape_tamper" in script
    assert "test_invariant_specific_broker_failures_are_bounded" in script
    assert "identity_manifest_mismatch" in script
    assert "unexpected_evidence_artifact" in script
    assert "parent_death_after_lease" in script
    assert "test_parent_death_terminates_job_then_cleans_exact_fake_state" in script
    assert "test_terminal_is_semantically_deterministic_for_equivalent_rehearsals" in script
    assert "test_command_deadline_policy_has_no_optional_or_scenario_only_path" in script
    assert "@($irS1FocusedTests | Sort-Object -Unique).Count" in script
    assert '@("-m", "not live_raw")' in script
    assert "PYTEST_DISABLE_PLUGIN_AUTOLOAD" in script
    assert "COVERAGE_PROCESS_START" in script
    assert "COVERAGE_RCFILE" in script
    assert "--noconftest" in script
    assert '                "-p",\n                "no:cacheprovider",\n' in script
    assert '"(?i)\\b\\d+ (skipped|xfailed|xpassed|deselected)\\b"' in script
    assert "IR-S1 focused lifecycle proof may not skip, xfail, or deselect any test." in script
    assert "IR-S1 focused lifecycle proof did not pass its exact frozen test inventory." in script


def test_candidate_74_governance_corrections_are_durable() -> None:
    phase = CURRENT_PHASE.read_text(encoding="utf-8")
    memory = PROJECT_MEMORY.read_text(encoding="utf-8")
    candidate_74_freeze = CANDIDATE_74_FREEZE.read_text(encoding="utf-8")
    candidate_75_freeze = CANDIDATE_75_FREEZE.read_text(encoding="utf-8")
    candidate_76_freeze = CANDIDATE_76_FREEZE.read_text(encoding="utf-8")
    candidate_77_freeze = CANDIDATE_77_FREEZE.read_text(encoding="utf-8")
    candidate_78_freeze = CANDIDATE_78_FREEZE.read_text(encoding="utf-8")

    assert CANDIDATE_74_DURABLE_HANDOFF not in phase
    assert memory.count(CANDIDATE_74_DURABLE_HANDOFF) == 1
    assert CANDIDATE_74_DURABLE_HANDOFF not in CURRENT_PHASE3D_LIFECYCLE_ANCHOR
    assert CANDIDATE_74_DURABLE_HANDOFF in candidate_74_freeze
    assert CANDIDATE_75_DURABLE_HANDOFF not in phase
    assert memory.count(CANDIDATE_75_DURABLE_HANDOFF) == 1
    assert CANDIDATE_75_DURABLE_HANDOFF not in CURRENT_PHASE3D_LIFECYCLE_ANCHOR
    assert CANDIDATE_75_DURABLE_HANDOFF in candidate_75_freeze
    assert CANDIDATE_76_DURABLE_HANDOFF not in phase
    assert memory.count(CANDIDATE_76_DURABLE_HANDOFF) == 1
    assert CANDIDATE_76_DURABLE_HANDOFF not in CURRENT_PHASE3D_LIFECYCLE_ANCHOR
    assert CANDIDATE_76_DURABLE_HANDOFF in candidate_76_freeze
    assert CANDIDATE_77_DURABLE_HANDOFF not in phase
    assert memory.count(CANDIDATE_77_DURABLE_HANDOFF) == 1
    assert CANDIDATE_77_DURABLE_HANDOFF not in CURRENT_PHASE3D_LIFECYCLE_ANCHOR
    assert CANDIDATE_77_DURABLE_HANDOFF in candidate_77_freeze
    assert CANDIDATE_78_DURABLE_HANDOFF not in phase
    assert memory.count(CANDIDATE_78_DURABLE_HANDOFF) == 1
    assert CANDIDATE_78_DURABLE_HANDOFF in candidate_78_freeze
    assert "locked four-file Ruff formatting, corrected chronology," not in memory
    assert "No repository-wide formatted-file count is frozen." in candidate_74_freeze
    assert (
        re.search(
            r"Ruff[^\n]{0,180}\b\d+\s+files(?:\s+formatted|\s+already formatted)",
            candidate_74_freeze,
            flags=re.IGNORECASE,
        )
        is None
    )


def test_ir_s1_gate_preserves_security_and_current_checkpoint_checks() -> None:
    script = CHECK_SCRIPT.read_text(encoding="utf-8")
    security = SECURITY_SCRIPT.read_text(encoding="utf-8")
    doctor_source = (ROOT / "src/mrie/doctor.py").read_text(encoding="utf-8")
    phase = CURRENT_PHASE.read_bytes().decode("utf-8")
    accepted_design = (ROOT / TRUSTED_SYNTHETIC_ACCEPTED_DESIGN_PATH).read_bytes()
    memory = PROJECT_MEMORY.read_text(encoding="utf-8")
    next_task = memory.split("## What the next task should do", maxsplit=1)[1]
    next_task = next_task.split("\n## ", maxsplit=1)[0]

    assert CURRENT_CHECKPOINT == EXPECTED_CHECKPOINT
    assert "Rule 81's exact 13-path" in next_task
    assert "externally accepted" in next_task
    assert "Rule 82 `PHASE_3D_PROJECT_LOCAL_RUNTIME_SUPPLY_DESIGN`" in next_task
    assert "exact nine-path documentation-and-status-only candidate" in next_task
    assert "PENDING_FRESH_INDEPENDENT_REVIEW" in next_task
    assert "PowerShell 7, CPython 3.12.10 AMD64, and Git" in next_task
    assert "The active checkpoint is Rule 81" not in next_task
    assert "The active checkpoint is Rule 79" not in next_task
    assert "The active checkpoint is Rule 80" not in next_task
    assert "Rule 78 adds only its one design document" not in next_task
    assert TRUSTED_SYNTHETIC_ALLOWED_MODE == "REHEARSAL"
    assert TRUSTED_SYNTHETIC_ASSURANCE_PROFILE == "TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1"
    assert TRUSTED_SYNTHETIC_DATA_BEARING_PROFILE == "EXACT_DATA_BEARING_CONTAINMENT_V1"
    assert TRUSTED_SYNTHETIC_SUCCESS_RESULT == "PASS_SYNTHETIC_NONSECURITY"
    assert TRUSTED_SYNTHETIC_PROCESS_TREE_DISCLOSURES == (
        "process_tree_containment=WINDOWS_JOB_OBJECT_ENFORCED",
        "process_tree_containment=UNPROVABLE",
    )
    assert len(accepted_design) == TRUSTED_SYNTHETIC_ACCEPTED_DESIGN_BYTES
    assert hashlib.sha256(accepted_design).hexdigest().upper() == (
        TRUSTED_SYNTHETIC_ACCEPTED_DESIGN_SHA256
    )
    assert all(
        f"`{disclosure}`" in CURRENT_PHASE3D_ASSURANCE_ANCHOR
        for disclosure in TRUSTED_SYNTHETIC_REQUIRED_DISCLOSURES
    )
    assert all(blocker in CURRENT_PHASE_STATUS for blocker in TRUSTED_SYNTHETIC_STATIC_BLOCKERS)
    assert CURRENT_PHASE_SUBSTRING in phase
    assert CURRENT_PHASE_STATUS == (
        "PROJECT_LOCAL_RUNTIME_SUPPLY_DESIGN_CANDIDATE / "
        "PENDING_FRESH_INDEPENDENT_REVIEW / DOCUMENTATION_ONLY / STATIC_ONLY / "
        "RULE81_GATE_STATIC_INTEGRATION_ACCEPTED / RULE81_INDEPENDENT_REVIEW_APPROVED / "
        "GATE_REPIN_REQUIRED / GATE_UNEXECUTED / "
        "RUNTIME_INPUT_UNSET / POWERSHELL7_UNAVAILABLE / EXTERNAL_GIT_CLOSURE_UNSET / "
        "RUNTIME_SUPPLY_INTAKE_UNAUTHORIZED / PROVISIONING_UNAUTHORIZED / "
        "RULE71_ENTRYPOINT_NOT_EXECUTABLE / RUNTIME_EVIDENCE_NOT_PRODUCED / "
        "EXECUTION_UNAUTHORIZED / "
        "AUTHORIZED_REPRODUCTION_DORMANT / NO_TIER_1_AUTHORITY"
    )
    phase_bytes = phase.encode("utf-8")
    assert len(phase_bytes) == CURRENT_PHASE_DOCUMENT_BYTES
    assert hashlib.sha256(phase_bytes).hexdigest().upper() == CURRENT_PHASE_DOCUMENT_SHA256
    assert _current_phase_state(phase) == CURRENT_PHASE3D_STATE
    assert _current_phase_semantics_are_consistent(phase)
    lines = phase.splitlines()
    for anchor in (
        CURRENT_PHASE_SUBSTRING,
        CURRENT_PHASE3D_LIFECYCLE_ANCHOR,
        RULE81_ACCEPTED_LIFECYCLE_ANCHOR,
        CURRENT_PHASE3D_ASSURANCE_ANCHOR,
        RULE81_STATIC_INTEGRATION_AUTHORIZATION_ANCHOR,
        RULE81_STATIC_INTEGRATION_ACCEPTANCE_ANCHOR,
        CURRENT_PHASE3D_AUTHORIZATION_ANCHOR,
        CURRENT_PHASE3D_DESTINATION_BOUNDARY_ANCHOR,
        CURRENT_CANDIDATE_79_LIFECYCLE_ANCHOR,
        CURRENT_CANDIDATE_78_LIFECYCLE_ANCHOR,
        *CURRENT_PHASE_HISTORICAL_CANDIDATE_ANCHORS,
    ):
        assert lines.count(anchor) == 1
    assert all(label not in phase for label in CURRENT_PHASE_FORBIDDEN_DYNAMIC_LABELS)
    assert sum(line.startswith("**Active checkpoint:**") for line in lines) == 1
    assert "CANDIDATE_78_GOVERNED_LIFECYCLE" not in phase
    assert "EXECUTION_FAILED" in CURRENT_CANDIDATE_78_LIFECYCLE_ANCHOR
    assert "MUST_NOT_BE_RERUN" in CURRENT_CANDIDATE_78_LIFECYCLE_ANCHOR
    assert "NO_TIER_1_AUTHORITY" in CURRENT_PHASE3D_LIFECYCLE_ANCHOR
    assert "AUTHORIZED_REPRODUCTION_DORMANT" in CURRENT_PHASE3D_LIFECYCLE_ANCHOR
    assert "phase_current = current_phase_state is not None" in doctor_source
    assert "_current_candidate_lifecycle_state" not in doctor_source
    assert "CURRENT_CANDIDATE_PHASE_ANCHORS" not in doctor_source
    assert __version__ == EXPECTED_TOOL_VERSION
    assert "security_check.ps1" in script
    assert "-IrS1OfflineVerification" in script
    assert "-RequireClean" in script
    assert "function Get-IrS1PreservedFailureStates" in security
    assert (
        'throw "Candidate 33, Candidate 34, Candidate 43, Candidate 49, Candidate 53, '
        "Candidate 55, Candidate 56, Candidate 57, Candidate 59, Candidate 60, Candidate 62, Candidate 64, Candidate 65, Candidate 66, Candidate 67, Candidate 68, Candidate 69, Candidate 70, Candidate 74, and Candidate 76 "
        "preserved "
        "attempt evidence boundary "
        'is required."' in security
    )
    assert "Candidate = 33" in security
    assert "Candidate = 34" in security
    assert "Candidate = 43" in security
    assert "Candidate = 49" in security
    assert "Candidate = 53" in security
    assert "Candidate = 55" in security
    assert "Candidate = 56" in security
    assert "Candidate = 57" in security
    assert "Candidate = 59" in security
    assert "Candidate = 60" in security
    assert "Candidate = 62" in security
    assert "Candidate = 64" in security
    assert "Candidate = 65" in security
    assert "Candidate = 66" in security
    assert "Candidate = 67" in security
    assert "Candidate = 68" in security
    assert "Candidate = 69" in security
    assert "Candidate = 70" in security
    assert "Candidate = 74" in security
    assert "Candidate = 76" in security
    assert "FileCount = 491" in security
    assert "FileCount = 10" in security
    assert "FileCount = 585" in security
    assert "FileCount = 727" in security
    assert "FileCount = 909" in security
    assert "FileCount = 1165" in security
    assert "FileCount = 1185" in security
    assert "FileCount = 1233" in security
    assert "FileCount = 1318" in security
    assert "FileCount = 1284" in security
    assert "FileCount = 1345" in security
    assert "FileCount = 1358" in security
    assert "FileCount = 1361" in security
    assert "FileCount = 1360" in security
    assert "RootCount = 49" in security
    assert "RootCount = 48" in security
    assert 'Schema = "mrie.ir_s1_stop_request.v1"' in security
    assert 'Schema = "mrie.ir_s1_stop_request.v2"' in security
    assert 'Schema = "mrie.ir_s1_candidate_55_failed_attempt.v1"' in security
    assert 'Schema = "mrie.ir_s1_candidate_56_failed_attempt.v1"' in security
    assert 'Schema = "mrie.ir_s1_candidate_57_failed_attempt.v1"' in security
    assert 'Schema = "mrie.ir_s1_candidate_59_failed_attempt.v1"' in security
    assert 'Schema = "mrie.ir_s1_candidate_60_failed_attempt.v1"' in security
    assert 'Schema = "mrie.ir_s1_candidate_62_failed_attempt.v1"' in security
    assert 'Schema = "mrie.ir_s1_candidate_64_failed_attempt.v1"' in security
    assert 'Schema = "mrie.ir_s1_candidate_65_failed_attempt.v1"' in security
    assert 'Schema = "mrie.ir_s1_candidate_66_failed_attempt.v1"' in security
    assert 'Schema = "mrie.ir_s1_candidate_67_failed_attempt.v1"' in security
    assert 'Schema = "mrie.ir_s1_candidate_68_failed_attempt.v1"' in security
    assert 'Schema = "mrie.ir_s1_candidate_69_failed_attempt.v1"' in security
    assert 'Schema = "mrie.ir_s1_candidate_70_failed_attempt.v1"' in security
    assert 'Schema = "mrie.ir_s1_candidate_74_failed_attempt.v1"' in security
    assert 'Schema = "mrie.ir_s1_candidate_76_failed_attempt.v1"' in security
    assert "TotalEvidenceBytes = 596618" in security
    assert "TotalEvidenceBytes = 622248" in security
    assert "TotalEvidenceBytes = 1640880" in security
    assert "TotalEvidenceBytes = 33608" in security
    assert "TotalEvidenceBytes = 1675458" in security
    assert "TotalEvidenceBytes = 2686709" in security
    assert "TotalEvidenceBytes = 3528563" in security
    assert "TotalEvidenceBytes = 4200161" in security
    assert "TotalEvidenceBytes = 4242876" in security
    assert "TotalEvidenceBytes = 4436611" in security
    assert "TotalEvidenceBytes = 5353375" in security
    assert "TotalEvidenceBytes = 4680274" in security
    assert "TotalEvidenceBytes = 4826860" in security
    assert "TotalEvidenceBytes = 4885180" in security
    assert "TotalEvidenceBytes = 4909771" in security
    assert "TotalEvidenceBytes = 4908070" in security
    assert "TotalEvidenceBytes = 4909751" in security
    assert "TotalEvidenceBytes = 4909780" in security
    assert "TotalEvidenceBytes = 4908608" in security
    assert "TotalEvidenceBytes = 4909897" in security
    assert "ManifestBytes = 64877" in security
    assert "ManifestBytes = 107813" in security
    assert "ManifestBytes = 2357" in security
    assert "ManifestBytes = 127850" in security
    assert "ManifestBytes = 159457" in security
    assert "ManifestBytes = 200080" in security
    assert "ManifestBytes = 257582" in security
    assert "ManifestBytes = 262030" in security
    assert "ManifestBytes = 273022" in security
    assert "ManifestBytes = 293138" in security
    assert "ManifestBytes = 284549" in security
    assert "ManifestBytes = 297613" in security
    assert "ManifestBytes = 300643" in security
    assert "ManifestBytes = 301341" in security
    assert "ManifestBytes = 301105" in security
    assert security.count("ManifestBytes = 301341") == 5
    assert "767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77" in security
    assert "D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8" in security
    assert "0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA" in security
    assert "D13B7EADD5B3F8713C08EE148030A26078B6CCB78C30B855BBA190B224A215C0" in security
    assert "66674DA1D7FCE607B23CF09BC13854D4D730B17016AAFA61B4EECF4EAAE4F0EB" in security
    assert "63CDB8D4166C3AFEB6C8F2ADB308A017BC88789F9BF183C66780A92FD4062736" in security
    assert "7E9898D97116E4E110B2D74C8799518C5A07B501E09740FF8247F4D79D6F6F4F" in security
    assert "D1D29BC748653266264D4FF22DBCD6C4B909CC18C46F41E4BABD99825BBC0312" in security
    assert "6D59103C8624724B9A57BE9A94C9715685CDF01DE4C7430E5FC09DB63F751C0D" in security
    assert "21B910FDC05FDD5611D139AEEB861D3978500461FF058B9A2B4B1098FB0F9A2D" in security
    assert "1DFB0E5191B70F2F05ACBD47C97DC0759A5C230DDF1055140654B4C5182A98FA" in security
    assert "F74FB67E039B928B57FAE62EABC06F8FC403138CB770B3B20208228C4130DD0F" in security
    assert "CB999660100026E5702B72B289CA728E831A10B8D47B6D48D0FDAB9417AF6F9D" in security
    assert "5CB63A1968AF956E801E4DA7BDB93EE016FAF8B77CE25223D12AD598B39C97DB" in security
    assert "6AC307AFD6D5E4FEB4F8AC7F4ED37B1576CC573C5718A1A23FDAFDD623F97755" in security
    assert "71F7EEED716BDE4BEAA76E39F2273947C1F446354CCB300896429B574AEDA9E8" in security
    assert "F80613D273358CBCB00393033A8525B47A6D4048002EA0684FD995B88491DDCC" in security
    assert "B62B5DE5F47CF17566982DD061247AE45BAC1BCFDDB504CD4417C894F8225EA8" in security
    assert "8E62E70AB01E17A83738A65D45FE195EC4F6D57E57425FAF3A2A579DAA25D443" in security
    assert "6072E8874AD1D5948984EA205304EEF61936136431CBA739DC48CB214DE7E95B" in security
    assert "1E27D5B27E4843DA3F070AD759A1782CCA543FB6B1B232C14914BF78B7C09D7C" in security
    assert "B79FBE3AFC29B9C3D544488EB3325D5DBDA84E181D8E22A79C0F7C9F150EE6C5" in security
    assert "D55521FB2D71D43B206A5487FB1982BD65169713E555FE0F2F98ABE6237C3A36" in security
    assert "095ED42956F8573223DD53614E99056C7F4FC3B409F35D5312E0820CFC4C96A2" in security
    assert "E1ACC4D0F06AB5B37FADFF9719A096B1BE381B632D83FB1CE14ACA6205AE321F" in security
    assert "6EF4B26F8F984BD1D9C9917CB81EFB1AA3FDA0B9758F247D405FA3DC18CE7AC6" in security
    assert "F0907982CC7B70B0769E1059D100D460DB4CA516DC78DA00C9F39C5319501FBA" in security
    assert "133300A3338CA6CB9BF35E81331679DFE7813F0AF975B743E97C7BC62ECDBEC2" in security
    assert "67496EB68F5A3738FBC34333A515BED28B91519CA7D756A34BF4EFA17BA72B5A" in security
    assert "F18BEBEC57F8700AE80BEBB63138F2C1C6BA32E30F2FFEB90CD89EF2B8FBAE87" in security
    assert "89CDC932E146CCEF236C2554D33B220998942FF8DDDF925D5B29A5CF70C35402" in security
    assert "9C20062FF23E14AA1EAE43603D5C5682A6E8A17E8DEDA717D4CA4257CBCDADAA" in security
    assert "B948755B39A4CAD986D9A02D740D9905B00FDE10888E12D4C4CBD5A0652FA52B" in security
    assert "B2EC90435E666D60670C09A50081155CAF91F3F6AA1B0C6EE613CD1ADCCCF850" in security
    assert "CCDA085F08C4E1485BDE9417D6CE6CEE9A3A2BFA5A61FBA935761DBD1FFDB5F7" in security
    assert "76D9C6174B0C4D1273185E2060BFD0B08803E32CE893422AE7F7F7A0B0BD9DA0" in security
    assert "[long]$_.byte_count -eq 197522" in security
    assert "[long]$_.byte_count -eq 203081" in security
    assert "[long]$_.byte_count -eq 206571" in security
    assert "[long]$_.byte_count -eq 209566" in security
    assert "[long]$_.byte_count -eq 215804" in security
    assert "[long]$_.byte_count -eq 217674" in security
    assert "[long]$_.byte_count -eq 223526" in security
    assert "[long]$_.byte_count -eq 225854" in security
    assert "[long]$_.byte_count -eq 230092" in security
    assert "[long]$_.byte_count -eq 231631" in security
    assert "[long]$_.byte_count -eq 234958" in security
    assert "[long]$_.byte_count -eq 236567" in security
    assert "[long]$_.byte_count -eq 237786" in security
    assert "[long]$_.byte_count -eq 240763" in security
    assert "[long]$_.byte_count -eq 247704" in security
    assert "[long]$_.byte_count -eq 255127" in security
    assert '"021dac176ddf11c511b95cd884142d3feedf956d6c2dc5831be432f1edfc3487"' in security
    assert "$candidate43CommonRootCount -ne 48" in security
    assert "$candidate43StaleRootCount -ne 1" in security
    assert "$candidate55FailureRootCount -ne 47" in security
    assert "$candidate55TerminalRootCount -ne 2" in security
    assert "$candidate56FailureRootCount -ne 45" in security
    assert "$candidate56TerminalRootCount -ne 4" in security
    assert "$candidate57FailureRootCount -ne 45" in security
    assert "$candidate57TerminalRootCount -ne 4" in security
    assert "$candidate59FailureRootCount -ne 45" in security
    assert "$candidate59TerminalRootCount -ne 4" in security
    assert "$candidate60FailureRootCount -ne 32" in security
    assert "$candidate60TerminalRootCount -ne 15" in security
    assert "$candidate60IncompleteRootCount -ne 2" in security
    assert "$candidate62FailureRootCount -ne 19" in security
    assert "$candidate62TerminalRootCount -ne 29" in security
    assert "$candidate62TerminalOutputPresentRootCount -ne 17" in security
    assert "$candidate62TerminalOutputAbsentRootCount -ne 12" in security
    assert "$candidate62ExpectedContainmentRootCount -ne 6" in security
    assert "$candidate64FailureRootCount -ne 18" in security
    assert "$candidate64TerminalRootCount -ne 30" in security
    assert "$candidate64TerminalOutputPresentRootCount -ne 26" in security
    assert "$candidate64TerminalOutputAbsentRootCount -ne 4" in security
    assert "$candidate64ExpectedContainmentRootCount -ne 7" in security
    assert "$candidate65FailureRootCount -ne 12" in security
    assert "$candidate65TerminalRootCount -ne 36" in security
    assert "$candidate65TerminalOutputPresentRootCount -ne 32" in security
    assert "$candidate65TerminalOutputAbsentRootCount -ne 4" in security
    assert "$candidate65ExpectedContainmentRootCount -ne 7" in security
    assert "$candidate66FailureRootCount -ne 9" in security
    assert "$candidate66TerminalRootCount -ne 39" in security
    assert "$candidate66TerminalOutputPresentRootCount -ne 35" in security
    assert "$candidate66TerminalOutputAbsentRootCount -ne 4" in security
    assert "$candidate66ExpectedContainmentRootCount -ne 8" in security
    assert "$candidate67FailureRootCount -ne 8" in security
    assert "$candidate67TerminalRootCount -ne 40" in security
    assert "$candidate67TerminalOutputPresentRootCount -ne 36" in security
    assert "$candidate67TerminalOutputAbsentRootCount -ne 4" in security
    assert "$candidate67ExpectedContainmentRootCount -ne 8" in security
    assert "$candidate68FailureRootCount -ne 8" in security
    assert "$candidate68TerminalRootCount -ne 40" in security
    assert "$candidate68TerminalOutputPresentRootCount -ne 36" in security
    assert "$candidate68TerminalOutputAbsentRootCount -ne 4" in security
    assert "$candidate68ExpectedContainmentRootCount -ne 8" in security
    assert "$candidate69FailureRootCount -ne 8" in security
    assert "$candidate69TerminalRootCount -ne 40" in security
    assert "$candidate69TerminalOutputPresentRootCount -ne 36" in security
    assert "$candidate69TerminalOutputAbsentRootCount -ne 4" in security
    assert "$candidate69ExpectedContainmentRootCount -ne 8" in security
    assert "$candidate70FailureRootCount -ne 8" in security
    assert "$candidate70TerminalRootCount -ne 40" in security
    assert "$candidate70TerminalOutputPresentRootCount -ne 36" in security
    assert "$candidate70TerminalOutputAbsentRootCount -ne 4" in security
    assert "$candidate70ExpectedContainmentRootCount -ne 8" in security
    assert "$candidate74FailureRootCount -ne 8" in security
    assert "$candidate74TerminalRootCount -ne 40" in security
    assert "$candidate74TerminalOutputPresentRootCount -ne 36" in security
    assert "$candidate74TerminalOutputAbsentRootCount -ne 4" in security
    assert "$candidate74ExpectedContainmentRootCount -ne 8" in security
    assert "$candidate76FailureRootCount -ne 8" in security
    assert "$candidate76TerminalRootCount -ne 40" in security
    assert "$candidate76TerminalOutputPresentRootCount -ne 36" in security
    assert "$candidate76TerminalOutputAbsentRootCount -ne 4" in security
    assert "$candidate76ExpectedContainmentRootCount -ne 8" in security
    assert "@($aggregateContracts).Count -ne 20" in security
    assert "Measure-Object RootCount -Sum).Sum) -ne 922" in security
    assert "Measure-Object FileCount -Sum).Sum) -ne 20363" in security
    assert "Measure-Object TotalEvidenceBytes -Sum).Sum) -ne 72865298" in security
    assert "$preservedStates.Count -ne 922" in security
    assert (
        '"ir-s1-test-parent-death-before-barrier-'
        '5bafaa44212dd5b3cc6a3258b3fbfb0008cb48ec66d4a2bb5c7c048035ae8dc2"' in security
    )
    assert (
        '"ir-s1-test-stale-state-'
        '1cb7d9599b5681d7613fa20f49d9ceef4ad47a24ecb62a711e53998dc785c399"' in security
    )
    for candidate_56_terminal_fragment in (
        "78878d24df0beb61e5d309dcbd0223b94f622f29a8a5ce6fb0c143caef499d13",
        "797b826d02f22dd4319bedf1e6114573dc3977334fa6499fedfaaa1376bc337e",
        "e6d8c48a8ee81305cfb6a293596350e84a868f4c7bed80df44a802714ce1699f",
        "1843d58a068d7e0f55a8fd0d49ede75e915d0d954c934d169838f067dd14e149",
        '"MUTATE_THEN_THROW_CONTAINED"',
        '"COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED"',
    ):
        assert candidate_56_terminal_fragment in security
    for candidate_57_terminal_fragment in (
        "5990c322762fc1369c00ec709ccf4fea41f582689877b43f6300828bdc4d30f2",
        "c230852bcef45ee0a99ab050abb5a77f230a0b9a232da2435fe1d35e4a89b0f1",
        "1422f370f37631688790aea3522e144f2a9fff548c4af9ea9e6a272655bacef5",
        "98b2a53bec2bb9920b4c35b3c8c7b38a74d40b8fcdc7b568d646aaaaab4cc5df",
        '"MUTATE_THEN_THROW_CONTAINED"',
        '"COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED"',
    ):
        assert candidate_57_terminal_fragment in security
    for candidate_59_terminal_fragment in (
        "eeb5e93934795de5a57ade4de10e99e61d63a356d2c85b3508c8a8820acedc0d",
        "8ac8b62d9417024562cb669443681565dc78c4119075279047ea5f51eec5ab1a",
        "9f883f7c4f0b863baa403beee60e027e64318f2e7667a26db924ca8c8208243d",
        "d48ec0ce4a4e64da382443d838187fd4a4e9cbe9ac407c571bfc429ad228fea2",
        '"MUTATE_THEN_THROW_CONTAINED"',
        '"COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED"',
    ):
        assert candidate_59_terminal_fragment in security
    for candidate_60_terminal_contract in (
        (
            "ir-s1-test-command-timeout-b3dd02874c127dc56a25abe5c7c0b800c32c34e2aa1f676af13354032fc64e85",
            'TerminalReason = "COMMAND_TIMEOUT_CONTAINED"',
        ),
        (
            "ir-s1-test-filter-drift-71e34bf15941540708f863f00959c7a2735f3cab3d07069e2c4f4663f7832244",
            'TerminalReason = "FILTER_DRIFT_CONTAINED"',
        ),
        (
            "ir-s1-test-final-boundary-expiry-a3d3a0858cd3d3baf80929b73bb9c6bed4b5baf4b30f939c403d10344f7e9ce3",
            'TerminalReason = "FINAL_BOUNDARY_EXPIRY_REJECTED"',
        ),
        (
            "ir-s1-test-fingerprint-mismatch-37fe315ec3b65aa506c6354962212d22af18bcf2106c1c4aeebb0df0aed23a1f",
            'TerminalReason = "FINGERPRINT_MISMATCH_REJECTED"',
        ),
        (
            "ir-s1-test-mutate-then-throw-4b6d802e5fc0e64dd633eae1edf3f24a3854ac4b160ef0660a3700df3f1609f2",
            'TerminalReason = "MUTATE_THEN_THROW_CONTAINED"',
        ),
        (
            "ir-s1-test-parent-death-9113d94b2f40a32ce376e10286a0045060a13320533de3ff1328b31c4609ca26",
            'TerminalReason = "COORDINATOR_LOSS_CONTAINED"',
        ),
        (
            "ir-s1-test-parent-death-after-barrier-d5d95bcaa878f206b365c43b8933b503bb6bf312445a75a82151e5ff6cf3d525",
            'TerminalReason = "COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED"',
        ),
        (
            "ir-s1-test-parent-death-after-lease-5eeca64cd39dda2d522d3de42c98da7a1c2215014dc16192f2ac01cb0a2265ed",
            'TerminalReason = "COORDINATOR_LOSS_AFTER_LEASE_CONTAINED"',
        ),
        (
            "ir-s1-test-parent-death-before-barrier-9557b0da9127cdd6e8ae396283372955abdeb6b908ff1d89c69cb58e4e4ef37e",
            'TerminalReason = "COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED"',
        ),
        (
            "ir-s1-test-profile-drift-c1390a13fbd72e3a06897626acde31a4d279aebaa66fd3cc909c75ccab09532b",
            'TerminalReason = "PROFILE_DRIFT_CONTAINED"',
        ),
        (
            "ir-s1-test-rule-drift-3b078807f371ddc3d2b36b595047eba30104ac0b0bf2d8aa33034f6560616ec0",
            'TerminalReason = "RULE_DRIFT_CONTAINED"',
        ),
        (
            "ir-s1-test-service-drift-bfc08b883afdef1db23692fec894455363e4219b17b58d575b8079c6011434a7",
            'TerminalReason = "SERVICE_DRIFT_CONTAINED"',
        ),
        (
            "ir-s1-test-skipped-revalidation-9529c6dfcfdafa54290a98758cab9682faa1b74472d0e751dbc7f3bc5059e5d6",
            'TerminalReason = "SKIPPED_REVALIDATION_REJECTED"',
        ),
        (
            "ir-s1-test-stale-lease-97846b78a6916a42c19064320d9f64a2656178f403b9962fd71bfadc6498dcf5",
            'TerminalReason = "STALE_LEASE_REJECTED"',
        ),
        (
            "ir-s1-test-stale-state-ffa67baa6fe67c18e28eb3043286d690b5cabb4f3a6cbcc9d859098ce73670ab",
            'TerminalReason = "STALE_STATE_REJECTED"',
        ),
    ):
        assert candidate_60_terminal_contract[0] in security
        assert candidate_60_terminal_contract[1] in security
    for candidate_60_incomplete_root in (
        "ir-s1-test-fast-schedule-capacity-boundary-028795abeb64da5cce64e7aa5ef2edc0d0eb1b4642fd8a0b256e8d5aa358514e",
        "ir-s1-test-job-reconciliation-nonconvergence-1306382b059d59f15c82b70972bed0eaea6d155fb81c04685c394c266032bbf0",
    ):
        assert candidate_60_incomplete_root in security
    assert "$entryPath.Substring(" in security
    assert ').Replace("\\", "/")' in security
    assert "[System.IO.FileAttributes]::ReparsePoint" in security
    assert "[System.IO.FileAttributes]::Directory" in security
    assert '"process-temp", "synthetic-destination"' in security
    assert security.count('"mrie.ir_s1_boundary_tool_failure.v1"') == 4
    assert security.count('"mrie.ir_s1_boundary_tool_failure.v2"') == 3
    assert security.count('"mrie.ir_s1_boundary_tool_failure.v3"') == 13
    assert security.count('"mrie.ir_s1_broker_failure_diagnostic.v2"') == 12
    assert (
        "[string]$candidate57Failure.schema -cne\n"
        '                            "mrie.ir_s1_boundary_tool_failure.v1"' in security
    )
    assert '$failure.schema -cne "mrie.ir_s1_boundary_tool_failure.v3"' in security
    assert "$failure.failure_diagnostic.stage -cne" in security
    assert '"FAIL_SYNTHETIC"' in security
    assert '"mrie.ir_s1_boundary_tool_rehearsal.v6"' in security
    assert '"mrie.ir_s1_boundary_tool_rehearsal.v7"' in security
    assert security.count('"mrie.ir_s1_boundary_tool_rehearsal.v8"') == 10
    assert '"PASS_SYNTHETIC"' in security
    assert '"COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED"' in security
    assert '"STALE_STATE_REJECTED"' in security
    assert "$preservedFailureStates.Contains($stateDirectory)" in security
    assert "$evidencePath.Length -gt 228" in security
    assert "$evidencePath.Length -gt 221" not in security
    assert (
        security.count(
            "        [System.Collections.Generic.List[string]]$preservedStateNames = $null\n"
            "        if ([int]$aggregateContract.Candidate -eq 43) {\n"
            "            $preservedStateNames = $candidate43StateNames\n"
            "        }\n"
            "        elseif ([int]$aggregateContract.Candidate -eq 49) {\n"
            "            $preservedStateNames = $candidate49StateNames\n"
            "        }\n"
            "        elseif ([int]$aggregateContract.Candidate -eq 53) {\n"
            "            $preservedStateNames = $candidate53StateNames\n"
            "        }\n"
            "        elseif ([int]$aggregateContract.Candidate -eq 55) {\n"
            "            $preservedStateNames = $candidate55StateNames\n"
            "        }\n"
            "        elseif ([int]$aggregateContract.Candidate -eq 56) {\n"
            "            $preservedStateNames = $candidate56StateNames\n"
            "        }\n"
            "        elseif ([int]$aggregateContract.Candidate -eq 57) {\n"
            "            $preservedStateNames = $candidate57StateNames\n"
            "        }\n"
            "        elseif ([int]$aggregateContract.Candidate -eq 59) {\n"
            "            $preservedStateNames = $candidate59StateNames\n"
            "        }\n"
            "        elseif ([int]$aggregateContract.Candidate -eq 60) {\n"
            "            $preservedStateNames = $candidate60StateNames\n"
            "        }\n"
            "        elseif ([int]$aggregateContract.Candidate -eq 62) {\n"
            "            $preservedStateNames = $candidate62StateNames\n"
            "        }\n"
            "        elseif ([int]$aggregateContract.Candidate -eq 64) {\n"
            "            $preservedStateNames = $candidate64StateNames\n"
            "        }\n"
            "        elseif ([int]$aggregateContract.Candidate -eq 65) {\n"
            "            $preservedStateNames = $candidate65StateNames\n"
            "        }\n"
            "        elseif ([int]$aggregateContract.Candidate -eq 66) {\n"
            "            $preservedStateNames = $candidate66StateNames\n"
            "        }\n"
            "        elseif ([int]$aggregateContract.Candidate -eq 67) {\n"
            "            $preservedStateNames = $candidate67StateNames\n"
            "        }\n"
            "        elseif ([int]$aggregateContract.Candidate -eq 68) {\n"
            "            $preservedStateNames = $candidate68StateNames\n"
            "        }\n"
            "        elseif ([int]$aggregateContract.Candidate -eq 69) {\n"
            "            $preservedStateNames = $candidate69StateNames\n"
            "        }\n"
            "        elseif ([int]$aggregateContract.Candidate -eq 70) {\n"
            "            $preservedStateNames = $candidate70StateNames\n"
            "        }\n"
            "        elseif ([int]$aggregateContract.Candidate -eq 74) {\n"
            "            $preservedStateNames = $candidate74StateNames\n"
            "        }\n"
            "        elseif ([int]$aggregateContract.Candidate -eq 76) {\n"
            "            $preservedStateNames = $candidate76StateNames\n"
            "        }\n"
            "        else {\n"
            "            $preservedStateNames =\n"
            "                $preservedStateNamesBySchema[[string]$aggregateContract.Schema]\n"
            "        }\n"
            "        if ($null -eq $preservedStateNames) {\n"
            '            throw "Preserved IR-S1 failure evidence selection is invalid."\n'
            "        }\n"
        )
        == 1
    )
    assert "$preservedStateNames = if" not in security
    assert security.find("$preservedStateNames = $candidate43StateNames") < security.find(
        "$orderedStateNames = [string[]]$preservedStateNames.ToArray()"
    )
    assert security.find("$preservedStateNames = $candidate49StateNames") < security.find(
        "$orderedStateNames = [string[]]$preservedStateNames.ToArray()"
    )
    assert security.find("$preservedStateNames = $candidate53StateNames") < security.find(
        "$orderedStateNames = [string[]]$preservedStateNames.ToArray()"
    )
    assert security.find("$preservedStateNames = $candidate55StateNames") < security.find(
        "$orderedStateNames = [string[]]$preservedStateNames.ToArray()"
    )
    assert security.find("$preservedStateNames = $candidate56StateNames") < security.find(
        "$orderedStateNames = [string[]]$preservedStateNames.ToArray()"
    )
    assert security.find("$preservedStateNames = $candidate57StateNames") < security.find(
        "$orderedStateNames = [string[]]$preservedStateNames.ToArray()"
    )
    assert security.find("$preservedStateNames = $candidate59StateNames") < security.find(
        "$orderedStateNames = [string[]]$preservedStateNames.ToArray()"
    )
    assert security.find("$preservedStateNames = $candidate60StateNames") < security.find(
        "$orderedStateNames = [string[]]$preservedStateNames.ToArray()"
    )
    assert security.find("$preservedStateNames = $candidate62StateNames") < security.find(
        "$orderedStateNames = [string[]]$preservedStateNames.ToArray()"
    )
    assert security.find("$preservedStateNames = $candidate64StateNames") < security.find(
        "$orderedStateNames = [string[]]$preservedStateNames.ToArray()"
    )
    assert security.find("$preservedStateNames = $candidate65StateNames") < security.find(
        "$orderedStateNames = [string[]]$preservedStateNames.ToArray()"
    )
    assert security.find("$preservedStateNames = $candidate66StateNames") < security.find(
        "$orderedStateNames = [string[]]$preservedStateNames.ToArray()"
    )
    assert security.find("$preservedStateNames = $candidate67StateNames") < security.find(
        "$orderedStateNames = [string[]]$preservedStateNames.ToArray()"
    )
    assert security.find("$preservedStateNames = $candidate68StateNames") < security.find(
        "$orderedStateNames = [string[]]$preservedStateNames.ToArray()"
    )
    assert security.find("$preservedStateNames = $candidate69StateNames") < security.find(
        "$orderedStateNames = [string[]]$preservedStateNames.ToArray()"
    )
    assert security.find("$preservedStateNames = $candidate70StateNames") < security.find(
        "$orderedStateNames = [string[]]$preservedStateNames.ToArray()"
    )
    assert security.find("$preservedStateNames = $candidate74StateNames") < security.find(
        "$orderedStateNames = [string[]]$preservedStateNames.ToArray()"
    )
    assert security.find("$preservedStateNames = $candidate76StateNames") < security.find(
        "$orderedStateNames = [string[]]$preservedStateNames.ToArray()"
    )
    assert (
        "$expectedCheckpoint = "
        '"PHASE_3D_TRUSTED_SYNTHETIC_NO_PROTECTED_DATA_GATE_STATIC_INTEGRATION"' in script
    )
    assert "function Assert-TrustedSyntheticDoctorStaticContract" in script
    assert "function Write-TrustedSyntheticStaticContract" in script
    exact_string_predicate = script[
        script.index("function Test-Phase3dExactString") : script.index(
            "function Assert-Phase3dExactStringPredicateContract"
        )
    ]
    assert "$Value -is [string] -and" in exact_string_predicate
    assert "[string]::Equals(" in exact_string_predicate
    assert "[System.StringComparison]::Ordinal" in exact_string_predicate
    predicate_counterfactuals = script[
        script.index("function Assert-Phase3dExactStringPredicateContract") : script.index(
            "# Every legacy verification outcome"
        )
    ]
    for mutation_literal in (
        "[object]([object[]]@($expected))",
        "[pscustomobject]@{ value = $expected }",
        "[int64]92",
        ".Add($null)",
    ):
        assert mutation_literal in predicate_counterfactuals
    assert "[string][char]0x00E9" in predicate_counterfactuals
    assert '[string]::Concat("e", [char]0x0301)' in predicate_counterfactuals
    assert script.count("Assert-Phase3dExactStringPredicateContract") == 2

    doctor_assurance_validator = script[
        script.index("function Assert-TrustedSyntheticDoctorStaticContract") : script.index(
            "function Assert-Phase3dTrustedSyntheticGateAssurance"
        )
    ]
    gate_assurance_validator = script[
        script.index("function Assert-Phase3dTrustedSyntheticGateAssurance") : script.index(
            "$phase3dGateLaunchEnvironmentNames"
        )
    ]
    assert doctor_assurance_validator.count("Test-Phase3dExactString") >= 6
    assert gate_assurance_validator.count("Test-Phase3dExactString") == 3
    assert "$null -eq $assuranceProperty" in doctor_assurance_validator
    assert "$null -eq $property" in gate_assurance_validator
    assert "[string]$actualAssuranceValue -cne" not in doctor_assurance_validator
    assert "[string]$property.Value -cne" not in gate_assurance_validator
    assert "$expectedAssuranceValue -isnot [string]" in doctor_assurance_validator
    assert "$expectedValue -isnot [string]" in gate_assurance_validator
    assert (
        "$actualAssuranceProperties[$assuranceIndex].Name -cne "
        "$expectedAssuranceNames[$assuranceIndex]"
    ) not in script
    assert "-ExpectedAccessMode $expectedDoctorAccessMode" in script
    assert "-ExpectedRuntimeEvidenceEligibility $expectedDoctorRuntimeEvidenceEligibility" in script
    assert '$expectedDoctorAccessMode = "FULL"' in script
    assert '$expectedDoctorAccessMode = "OFFLINE_NO_PROTECTED_DATA"' in script
    assert "-Value $Doctor.access_mode" in doctor_assurance_validator
    assert "-Expected $ExpectedAccessMode" in doctor_assurance_validator
    assert "-Value $Doctor.runtime_evidence_eligibility" in doctor_assurance_validator
    assert "-Expected $ExpectedRuntimeEvidenceEligibility" in doctor_assurance_validator
    assert 'Write-Host "Trusted-synthetic static contract (not a runtime result):"' in script
    assert 'Write-Host ("{0}={1}" -f $assuranceFieldName, $assuranceText)' in script
    gate_eligibility_assignment = (
        "$trustedSyntheticRuntimeEvidenceEligibility = if (\n"
        "    $phase3dTrustedSyntheticRuntimeGateSelected -and\n"
        "    $Phase3dTrustedSyntheticRuntimeGate.IsPresent\n"
        ") {\n"
        '    "ELIGIBLE_FOR_TRUSTED_SYNTHETIC_RUNTIME_EVIDENCE"\n'
        "}\n"
        "else {\n"
        '    "INELIGIBLE_FOR_TRUSTED_SYNTHETIC_RUNTIME_EVIDENCE"\n'
        "}"
    )
    assert script.count(gate_eligibility_assignment) == 1
    gate_eligibility_references = re.findall(
        r"\$trustedSyntheticRuntimeEvidenceEligibility\b",
        script,
    )
    assert len(gate_eligibility_references) == 2
    assert (
        "$expectedDoctorRuntimeEvidenceEligibility =\n"
        '        "ELIGIBLE_FOR_TRUSTED_SYNTHETIC_RUNTIME_EVIDENCE"' not in script
    )
    assert script.count('"INELIGIBLE_FOR_TRUSTED_SYNTHETIC_RUNTIME_EVIDENCE"') >= 2
    assert (
        script.index('$PSCmdlet.ParameterSetName -ceq "Phase3dTrustedSyntheticRuntimeGate"')
        < script.index(gate_eligibility_assignment)
        < script.index("function Write-TrustedSyntheticStaticContract")
    )
    assert (
        'Write-Host ("runtime_evidence_eligibility={0}" -f `\n'
        "            $trustedSyntheticRuntimeEvidenceEligibility)"
    ) in script
    early_assurance_guard = script.index(
        "if (-not $phase3dTrustedSyntheticRuntimeGateSelected) {\n"
        "    Write-TrustedSyntheticStaticContract\n"
        "}"
    )
    early_assurance_call = script.index(
        "    Write-TrustedSyntheticStaticContract\n",
        early_assurance_guard,
    )
    first_project_operation = script.index(
        '$projectRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path'
    )
    first_gate_guard = script.index("if ($projectRoot -cne $expectedRoot) {")
    assert (
        early_assurance_guard <= early_assurance_call < first_project_operation < first_gate_guard
    )
    assert TRUSTED_SYNTHETIC_STATIC_RESULT == "RUNTIME_EVIDENCE_NOT_PRODUCED"
    for field_name, field_value in TRUSTED_SYNTHETIC_STATIC_ASSURANCE_FIELDS:
        assert field_name in script
        expected_value = "$false" if field_value is False else f'"{field_value}"'
        assert expected_value in script
    assert "$moduleDoctor.current_checkpoint -cne $expectedCheckpoint" in script
    assert "$consoleDoctor.current_checkpoint -cne $expectedCheckpoint" in script
    assert '$moduleDoctor.tool_version -cne "0.1.0a0"' in script
    assert '$consoleDoctor.tool_version -cne "0.1.0a0"' in script
    assert "ConvertFrom-Json-AsHashtable" not in script.replace(" ", "")


def test_ir_s1_gate_contains_no_real_boundary_or_network_command() -> None:
    script = CHECK_SCRIPT.read_text(encoding="utf-8")
    forbidden_commands = (
        "New-NetFirewallRule",
        "Remove-NetFirewallRule",
        "Get-NetFirewallRule",
        "Get-NetFirewallProfile",
        "Get-NetFirewallPortFilter",
        "Get-NetFirewallAddressFilter",
        "Invoke-WebRequest",
        "Invoke-RestMethod",
        "curl.exe",
    )

    for command in forbidden_commands:
        assert command not in script
