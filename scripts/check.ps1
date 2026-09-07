[CmdletBinding()]
param(
    [switch]$IrI1OfflineVerification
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
if ($IrI1OfflineVerification) {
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
    & $venvPython -m pip check
    if ($LASTEXITCODE -ne 0) { throw "pip check failed." }

    & $venvPython -m pytest @pytestBoundaryArgs --cov=mrie --cov-branch --cov-report=term-missing `
        --cov-report="json:$coverageJson" --cov-fail-under=90
    if ($LASTEXITCODE -ne 0) { throw "pytest or the coverage gate failed." }

    $coverage = Get-Content -LiteralPath $coverageJson -Raw | ConvertFrom-Json -AsHashtable
    $statementCoverage = 100.0 * $coverage["totals"]["covered_lines"] / `
        $coverage["totals"]["num_statements"]
    $branchCoverage = 100.0 * $coverage["totals"]["covered_branches"] / `
        $coverage["totals"]["num_branches"]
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
    if ($moduleDoctor.current_checkpoint -notlike "IR-I1 — Incremental Refresh Offline Implementation*") {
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
    & $securityScript -AllowReproductionBackup:$allowReproductionBackup `
        -IrI1OfflineVerification:$IrI1OfflineVerification
    if ($LASTEXITCODE -ne 0) { throw "Security and secret checks failed." }
}
finally {
    if (Test-Path -LiteralPath $coverageJson) {
        Remove-Item -LiteralPath $coverageJson -Force
    }
    Pop-Location
}
