[CmdletBinding()]
param(
    [switch]$IrI1OfflineVerification,
    [switch]$IrS1OfflineVerification
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$expectedRoot = "C:\Projects\Market Rotation Intelligence Engine"
$projectRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$venvPython = Join-Path $projectRoot ".venv\Scripts\python.exe"
$venvRuff = Join-Path $projectRoot ".venv\Scripts\ruff.exe"
$venvMrie = Join-Path $projectRoot ".venv\Scripts\mrie.exe"
$coverageJson = Join-Path $projectRoot ".mrie-coverage-check.json"
$securityScript = Join-Path $projectRoot "scripts\security_check.ps1"
$doctorBoundaryArgs = @()
$pytestBoundaryArgs = @()

function Invoke-IrS1CapturedProcess {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$FilePath,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Arguments,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$WorkingDirectory
    )

    foreach ($value in @($FilePath, $Arguments, $WorkingDirectory)) {
        if ($value.IndexOf([char]0) -ge 0) {
            throw "Captured process input contains a null character."
        }
    }

    $utf8NoBom = New-Object System.Text.UTF8Encoding($false, $true)
    $startInfo = New-Object System.Diagnostics.ProcessStartInfo
    $startInfo.FileName = $FilePath
    $startInfo.Arguments = $Arguments
    $startInfo.WorkingDirectory = $WorkingDirectory
    $startInfo.UseShellExecute = $false
    $startInfo.CreateNoWindow = $true
    $startInfo.RedirectStandardInput = $true
    $startInfo.RedirectStandardOutput = $true
    $startInfo.RedirectStandardError = $true
    $startInfo.StandardOutputEncoding = $utf8NoBom
    $startInfo.StandardErrorEncoding = $utf8NoBom

    $process = New-Object System.Diagnostics.Process
    $process.StartInfo = $startInfo
    try {
        if (-not $process.Start()) {
            throw "Captured process did not start."
        }
        $standardOutputTask = $process.StandardOutput.ReadToEndAsync()
        $standardErrorTask = $process.StandardError.ReadToEndAsync()
        $process.StandardInput.Close()
        $process.WaitForExit()
        return [pscustomobject]@{
            ExitCode = [int]$process.ExitCode
            StandardOutput = [string]$standardOutputTask.GetAwaiter().GetResult()
            StandardError = [string]$standardErrorTask.GetAwaiter().GetResult()
        }
    }
    finally {
        $process.Dispose()
    }
}

function Invoke-IrS1FocusedPytestGate {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$FilePath,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$WorkingDirectory,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string[]]$FocusedArguments,

        [Parameter(Mandatory = $true)]
        [ValidateRange(1, 10000)]
        [int]$ExpectedPassCount
    )

    foreach ($argument in $FocusedArguments) {
        if (
            $argument.IndexOf([char]0) -ge 0 -or
            $argument.IndexOf("`r") -ge 0 -or
            $argument.IndexOf("`n") -ge 0
        ) {
            throw "IR-S1 focused pytest argument is not response-file safe."
        }
    }
    $focusedArgumentsPath = Join-Path $WorkingDirectory (
        ".mrie-ir-s1-focused-" + [guid]::NewGuid().ToString("N") + ".args"
    )
    if ($focusedArgumentsPath.IndexOf('"') -ge 0) {
        throw "IR-S1 focused pytest response-file path contains a quote."
    }
    $focusedArgumentsCreated = $false
    try {
        $argumentStream = New-Object System.IO.FileStream(
            $focusedArgumentsPath,
            [System.IO.FileMode]::CreateNew,
            [System.IO.FileAccess]::Write,
            [System.IO.FileShare]::None
        )
        $focusedArgumentsCreated = $true
        try {
            $argumentWriter = New-Object System.IO.StreamWriter(
                $argumentStream,
                (New-Object System.Text.UTF8Encoding($false, $true))
            )
            try {
                foreach ($argument in $FocusedArguments) {
                    $argumentWriter.WriteLine($argument)
                }
            }
            finally {
                $argumentWriter.Dispose()
            }
        }
        finally {
            $argumentStream.Dispose()
        }
        $focusedProcess = Invoke-IrS1CapturedProcess `
            -FilePath $FilePath `
            -Arguments ('-I -X utf8 -m pytest "@' + $focusedArgumentsPath + '"') `
            -WorkingDirectory $WorkingDirectory
    }
    finally {
        if (
            $focusedArgumentsCreated -and
            (Test-Path -LiteralPath $focusedArgumentsPath -PathType Leaf)
        ) {
            Remove-Item -LiteralPath $focusedArgumentsPath -Force
        }
    }

    $focusedExitCode = [int]$focusedProcess.ExitCode
    $focusedStandardOutput = [string]$focusedProcess.StandardOutput
    $focusedStandardError = [string]$focusedProcess.StandardError
    if ($focusedStandardOutput.Length -ne 0) {
        Write-Host -NoNewline $focusedStandardOutput
    }
    if ($focusedStandardError.Length -ne 0) {
        Write-Host -NoNewline $focusedStandardError
    }
    if ($focusedExitCode -ne 0) {
        throw "IR-S1 synthetic rehearsal or adversarial pre-gate failed with exit code $focusedExitCode."
    }

    $focusedSummary = (
        $focusedStandardOutput + "`n" + $focusedStandardError
    ).Replace("`r`n", "`n").TrimEnd([char[]]"`r`n")
    if ($focusedSummary -match "(?i)\b\d+ (skipped|xfailed|xpassed|deselected)\b") {
        throw "IR-S1 focused lifecycle proof may not skip, xfail, or deselect any test."
    }
    if ($focusedSummary -cnotmatch "(?m)^$ExpectedPassCount passed in [0-9]+(?:\.[0-9]+)?s(?: \([0-9]+:[0-5][0-9]:[0-5][0-9]\))?$") {
        throw "IR-S1 focused lifecycle proof did not pass its exact frozen test inventory."
    }
}

$irS1FocusedTests = @(
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_is_explicit_offline_and_mutually_exclusive",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_executes_mutual_exclusion_before_verification",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_powershell_inventory_transports_space_path_via_stdin",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_security_transports_quoted_multiline_python_via_stdin",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_mode_is_propagated_through_security_gate",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_security_initializes_strict_utf8_before_canonical_use",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_security_preserves_distinct_unicode_keys_and_all_serializers_use_exclusive_escapes",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_candidate24_focused_gate_failure_path_is_behaviorally_bound",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_candidate23_harness_transport_is_windows_safe",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_candidate23_security_contract_is_behaviorally_bound",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_candidate23_exact_contracts_are_frozen",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_python_harness_has_exact_non_skippable_inventory",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_runs_focused_proof_before_complete_gate",
    "tests/test_ir_s1_synthetic_gate.py::test_candidate_74_governance_corrections_are_durable",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_preserves_security_and_current_checkpoint_checks",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_contains_no_real_boundary_or_network_command",
    "tests/test_ir_s1_boundary_adversarial.py::test_canonical_json_v1_and_candidate23_exact_registries_are_frozen",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[success]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[mutate_then_throw]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[rule_drift]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[filter_drift]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[service_drift]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[profile_drift]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[command_timeout]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[hung_ordinary_command]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[deadline_cadence_collision]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[fast_schedule_capacity_boundary]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[completion_handoff_deadline_crossing]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[deadline_revalidation_crossing]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[delayed_permit_consumption]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[deadline_permit_binding_mismatch]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[batch_flush_deadline_crossing]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[next_deadline_transition_pause]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[posttermination_observation_failure]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[stale_lease]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[replayed_lease]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[stale_state]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[child_before_start]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[cleanup_while_active]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[fingerprint_mismatch]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[skipped_revalidation]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[duplicate_revalidation]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[final_boundary_expiry]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[continuous_rule_drift]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[continuous_filter_drift]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[continuous_service_drift]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[continuous_profile_drift]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[monitor_overrun]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[policy_shape_tamper]",
    "tests/test_ir_s1_boundary_adversarial.py::test_invariant_specific_broker_failures_are_bounded[authorization_file_mismatch]",
    "tests/test_ir_s1_boundary_adversarial.py::test_invariant_specific_broker_failures_are_bounded[identity_manifest_mismatch]",
    "tests/test_ir_s1_boundary_adversarial.py::test_invariant_specific_broker_failures_are_bounded[consumed_record_mismatch]",
    "tests/test_ir_s1_boundary_adversarial.py::test_invariant_specific_broker_failures_are_bounded[mutable_backend_replacement]",
    "tests/test_ir_s1_boundary_adversarial.py::test_invariant_specific_broker_failures_are_bounded[unexpected_evidence_artifact]",
    "tests/test_ir_s1_boundary_adversarial.py::test_invariant_specific_broker_failures_are_bounded[command_descriptor_mutation]",
    "tests/test_ir_s1_boundary_adversarial.py::test_invariant_specific_broker_failures_are_bounded[child_identity_replay]",
    "tests/test_ir_s1_boundary_adversarial.py::test_invariant_specific_broker_failures_are_bounded[job_reconciliation_nonconvergence]",
    "tests/test_ir_s1_boundary_adversarial.py::test_capacity_cap_plus_one_is_rejected_before_state_or_authority",
    "tests/test_ir_s1_boundary_adversarial.py::test_inventory_seal_failure_is_nonterminal_and_leaves_no_postseal_evidence",
    "tests/test_ir_s1_boundary_adversarial.py::test_parent_death_terminates_job_then_cleans_exact_fake_state[parent_death_before_barrier]",
    "tests/test_ir_s1_boundary_adversarial.py::test_parent_death_terminates_job_then_cleans_exact_fake_state[parent_death_after_barrier]",
    "tests/test_ir_s1_boundary_adversarial.py::test_parent_death_terminates_job_then_cleans_exact_fake_state[parent_death_after_lease]",
    "tests/test_ir_s1_boundary_adversarial.py::test_parent_death_terminates_job_then_cleans_exact_fake_state[parent_death]",
    "tests/test_ir_s1_boundary_adversarial.py::test_terminal_is_semantically_deterministic_for_equivalent_rehearsals",
    "tests/test_ir_s1_boundary_adversarial.py::test_create_once_state_and_broker_request_replay_fail_closed",
    "tests/test_ir_s1_boundary_adversarial.py::test_broker_rejects_non_derived_and_reparse_request_paths",
    "tests/test_ir_s1_boundary_adversarial.py::test_entry_surface_is_rehearsal_only_and_contains_no_forbidden_operation",
    "tests/test_ir_s1_boundary_adversarial.py::test_command_deadline_policy_has_no_optional_or_scenario_only_path",
    "tests/test_ir_s1_boundary_adversarial.py::test_unknown_mode_scenario_and_extra_argument_are_rejected_before_state"
)
$irS1ExpectedPassCount = 69
if (
    $irS1FocusedTests.Count -ne $irS1ExpectedPassCount -or
    @($irS1FocusedTests | Sort-Object -Unique).Count -ne $irS1ExpectedPassCount
) {
    throw "The frozen IR-S1 focused test inventory is invalid."
}
if ($IrI1OfflineVerification -and $IrS1OfflineVerification) {
    throw "IR-I1 and IR-S1 offline verification modes are mutually exclusive."
}
if ($IrI1OfflineVerification -or $IrS1OfflineVerification) {
    $doctorBoundaryArgs = @("--offline-no-protected-data")
    $pytestBoundaryArgs = @("-m", "not live_raw")
}

if ($projectRoot -cne $expectedRoot) {
    throw "MRIE root mismatch. Expected '$expectedRoot'; resolved '$projectRoot'."
}

if (-not (Test-Path -LiteralPath $venvPython -PathType Leaf)) {
    throw "MRIE virtual environment not found at '$venvPython'."
}

if (-not (Test-Path -LiteralPath $venvRuff -PathType Leaf)) {
    throw "MRIE Ruff executable not found at '$venvRuff'."
}

if (-not (Test-Path -LiteralPath $venvMrie -PathType Leaf)) {
    throw "MRIE console executable not found at '$venvMrie'."
}

$env:PYTHONUTF8 = "1"
Push-Location -LiteralPath $projectRoot
try {
    if ($IrS1OfflineVerification) {
        & $securityScript -RequireClean -IrS1OfflineVerification
        if ($LASTEXITCODE -ne 0) {
            throw "IR-S1 pre-rehearsal clean-state or security check failed."
        }
    }

    & $venvPython -I -m pip check
    if ($LASTEXITCODE -ne 0) { throw "pip check failed." }

    if ($IrS1OfflineVerification) {
        $irS1PytestEnvironment = @(
            "PYTEST_ADDOPTS",
            "PYTEST_PLUGINS",
            "PYTEST_DISABLE_PLUGIN_AUTOLOAD"
        )
        $irS1PriorEnvironment = @{}
        foreach ($environmentName in $irS1PytestEnvironment) {
            $irS1PriorEnvironment[$environmentName] = [Environment]::GetEnvironmentVariable(
                $environmentName,
                [EnvironmentVariableTarget]::Process
            )
        }
        try {
            [Environment]::SetEnvironmentVariable(
                "PYTEST_ADDOPTS", $null, [EnvironmentVariableTarget]::Process
            )
            [Environment]::SetEnvironmentVariable(
                "PYTEST_PLUGINS", $null, [EnvironmentVariableTarget]::Process
            )
            [Environment]::SetEnvironmentVariable(
                "PYTEST_DISABLE_PLUGIN_AUTOLOAD", "1", [EnvironmentVariableTarget]::Process
            )
            $irS1FocusedArguments = @(
                "-q",
                "-r",
                "a",
                "--color=no",
                "--noconftest",
                "-p",
                "no:cacheprovider",
                "-W",
                "error"
            ) + $irS1FocusedTests + @("-m", "not live_raw")
            Invoke-IrS1FocusedPytestGate `
                -FilePath $venvPython `
                -WorkingDirectory $projectRoot `
                -FocusedArguments $irS1FocusedArguments `
                -ExpectedPassCount $irS1ExpectedPassCount
        }
        finally {
            foreach ($environmentName in $irS1PytestEnvironment) {
                [Environment]::SetEnvironmentVariable(
                    $environmentName,
                    $irS1PriorEnvironment[$environmentName],
                    [EnvironmentVariableTarget]::Process
                )
            }
        }
        & $securityScript -RequireClean -IrS1OfflineVerification
        if ($LASTEXITCODE -ne 0) {
            throw "IR-S1 post-rehearsal clean-state or security check failed."
        }
    }

    if ($IrS1OfflineVerification) {
        $irS1FullPytestEnvironment = @(
            "COVERAGE_FILE",
            "COVERAGE_PROCESS_START",
            "COVERAGE_RCFILE",
            "PYTEST_ADDOPTS",
            "PYTEST_DISABLE_PLUGIN_AUTOLOAD",
            "PYTEST_PLUGINS"
        )
        $irS1FullPytestPriorEnvironment = @{}
        foreach ($environmentName in $irS1FullPytestEnvironment) {
            $irS1FullPytestPriorEnvironment[$environmentName] = [Environment]::GetEnvironmentVariable(
                $environmentName,
                [EnvironmentVariableTarget]::Process
            )
        }
        try {
            foreach ($environmentName in $irS1FullPytestEnvironment) {
                [Environment]::SetEnvironmentVariable(
                    $environmentName, $null, [EnvironmentVariableTarget]::Process
                )
            }
            & $venvPython -I -m pytest @pytestBoundaryArgs --cov=mrie --cov-branch `
                --cov-report=term-missing --cov-report="json:$coverageJson" --cov-fail-under=90
            $fullPytestExitCode = $LASTEXITCODE
        }
        finally {
            foreach ($environmentName in $irS1FullPytestEnvironment) {
                [Environment]::SetEnvironmentVariable(
                    $environmentName,
                    $irS1FullPytestPriorEnvironment[$environmentName],
                    [EnvironmentVariableTarget]::Process
                )
            }
        }
    }
    else {
        & $venvPython -m pytest @pytestBoundaryArgs --cov=mrie --cov-branch `
            --cov-report=term-missing --cov-report="json:$coverageJson" --cov-fail-under=90
        $fullPytestExitCode = $LASTEXITCODE
    }
    if ($fullPytestExitCode -ne 0) { throw "pytest or the coverage gate failed." }

    $coverage = Get-Content -LiteralPath $coverageJson -Raw | ConvertFrom-Json
    $statementCoverage = 100.0 * $coverage.totals.covered_lines / `
        $coverage.totals.num_statements
    $branchCoverage = 100.0 * $coverage.totals.covered_branches / `
        $coverage.totals.num_branches
    if ($statementCoverage -lt 90.0) { throw "Statement coverage is below 90%." }
    if ($branchCoverage -lt 90.0) { throw "Branch coverage is below 90%." }
    Write-Host ("Statement coverage: {0:N2}%" -f $statementCoverage)
    Write-Host ("Branch coverage: {0:N2}%" -f $branchCoverage)

    & $venvRuff check .
    if ($LASTEXITCODE -ne 0) { throw "Ruff check failed." }

    & $venvRuff format --check .
    if ($LASTEXITCODE -ne 0) { throw "Ruff format check failed." }

    & $venvPython -m mypy src tests
    if ($LASTEXITCODE -ne 0) { throw "mypy failed." }

    & $venvPython -m mrie version
    if ($LASTEXITCODE -ne 0) { throw "Module version command failed." }

    & $venvPython -m mrie --help
    if ($LASTEXITCODE -ne 0) { throw "Module help command failed." }

    & $venvPython -m mrie doctor @doctorBoundaryArgs
    if ($LASTEXITCODE -ne 0) { throw "Module doctor command failed." }

    $moduleWarehouseJson = & $venvPython -m mrie warehouse status --json
    if ($LASTEXITCODE -ne 0) { throw "Module warehouse status command failed." }
    $moduleWarehouse = $moduleWarehouseJson | ConvertFrom-Json
    if (-not $moduleWarehouse.is_current) { throw "Module warehouse status is not current." }
    if ($moduleWarehouse.current_version -ne 1 -or $moduleWarehouse.latest_version -ne 1) {
        throw "Module warehouse status reported the wrong migration version."
    }

    $moduleDoctorJson = & $venvPython -m mrie doctor --json @doctorBoundaryArgs
    if ($LASTEXITCODE -ne 0) { throw "Module doctor JSON command failed." }
    $moduleDoctor = $moduleDoctorJson | ConvertFrom-Json
    if ($moduleDoctor.counts.FAIL -ne 0) { throw "Module doctor JSON reported a failed check." }
    $expectedCheckpoint = "IR-S1 " + [char]0x2014 +
        " Safe Rehearsal Boundary Offline Design and Synthetic Proof"
    if ($moduleDoctor.current_checkpoint -cne $expectedCheckpoint) {
        throw "Module doctor JSON reported the wrong checkpoint."
    }
    if ($moduleDoctor.tool_version -cne "0.1.0a0") {
        throw "Module doctor JSON reported the wrong tool version."
    }
    if ($moduleDoctor.checks.identifier -notcontains "root.runtime_reparse") {
        throw "Module doctor JSON omitted the runtime-reparse check."
    }
    if ($moduleDoctor.checks.identifier -notcontains "root.scan") {
        throw "Module doctor JSON omitted the fail-closed scan check."
    }
    if ($moduleDoctor.checks.identifier -notcontains "files.governed_safe") {
        throw "Module doctor JSON omitted the governed-safe-file check."
    }
    if ($moduleDoctor.checks.identifier -notcontains "warehouse.migrations") {
        throw "Module doctor JSON omitted the warehouse-migration check."
    }
    if ($moduleDoctor.checks.identifier -notcontains "data.scope") {
        throw "Module doctor JSON omitted the data-scope check."
    }

    & $venvMrie version
    if ($LASTEXITCODE -ne 0) { throw "Console version command failed." }

    & $venvMrie --help
    if ($LASTEXITCODE -ne 0) { throw "Console help command failed." }

    & $venvMrie doctor @doctorBoundaryArgs
    if ($LASTEXITCODE -ne 0) { throw "Console doctor command failed." }

    $consoleWarehouseJson = & $venvMrie warehouse status --json
    if ($LASTEXITCODE -ne 0) { throw "Console warehouse status command failed." }
    $consoleWarehouse = $consoleWarehouseJson | ConvertFrom-Json
    if (-not $consoleWarehouse.is_current) { throw "Console warehouse status is not current." }
    if ($consoleWarehouse.current_version -ne 1 -or $consoleWarehouse.latest_version -ne 1) {
        throw "Console warehouse status reported the wrong migration version."
    }

    $consoleDoctorJson = & $venvMrie doctor --json @doctorBoundaryArgs
    if ($LASTEXITCODE -ne 0) { throw "Console doctor JSON command failed." }
    $consoleDoctor = $consoleDoctorJson | ConvertFrom-Json
    if ($consoleDoctor.counts.FAIL -ne 0) { throw "Console doctor JSON reported a failed check." }
    if ($consoleDoctor.current_checkpoint -cne $expectedCheckpoint) {
        throw "Console doctor JSON reported the wrong checkpoint."
    }
    if ($consoleDoctor.tool_version -cne "0.1.0a0") {
        throw "Console doctor JSON reported the wrong tool version."
    }
    if ($consoleDoctor.checks.identifier -notcontains "root.runtime_reparse") {
        throw "Console doctor JSON omitted the runtime-reparse check."
    }
    if ($consoleDoctor.checks.identifier -notcontains "files.governed_safe") {
        throw "Console doctor JSON omitted the governed-safe-file check."
    }
    if ($consoleDoctor.checks.identifier -notcontains "warehouse.migrations") {
        throw "Console doctor JSON omitted the warehouse-migration check."
    }

    $allowReproductionBackup = $env:MRIE_PHASE1D_REPRODUCTION -eq "1"
    if ($IrS1OfflineVerification) {
        & $securityScript -RequireClean `
            -AllowReproductionBackup:$allowReproductionBackup `
            -IrS1OfflineVerification
    }
    else {
        & $securityScript -AllowReproductionBackup:$allowReproductionBackup `
            -IrI1OfflineVerification:$IrI1OfflineVerification
    }
    if ($LASTEXITCODE -ne 0) { throw "Security and secret checks failed." }
}
finally {
    if (Test-Path -LiteralPath $coverageJson) {
        Remove-Item -LiteralPath $coverageJson -Force
    }
    Pop-Location
}
