[CmdletBinding(SupportsShouldProcess, ConfirmImpact = "High")]
param()

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$expectedRoot = "C:\Projects\Market Rotation Intelligence Engine"
$projectRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$venvPath = Join-Path $projectRoot ".venv"
$backupPath = Join-Path $projectRoot ".venv.phase1d-previous"
$venvPython = Join-Path $venvPath "Scripts\python.exe"
$backupActive = $false
$reproductionSucceeded = $false

function Assert-DirectProjectDirectory([string]$Path, [string]$ExpectedName) {
    $fullPath = [System.IO.Path]::GetFullPath($Path)
    if ((Split-Path -Parent $fullPath) -cne $projectRoot) {
        throw "Reproduction directory escaped the MRIE root: $fullPath"
    }
    if ((Split-Path -Leaf $fullPath) -cne $ExpectedName) {
        throw "Unexpected reproduction directory name: $fullPath"
    }
    if (Test-Path -LiteralPath $fullPath) {
        $item = Get-Item -LiteralPath $fullPath -Force
        if (-not $item.PSIsContainer -or $item.LinkType) {
            throw "Reproduction target is not a real directory: $fullPath"
        }
    }
}

function Remove-VerifiedProjectDirectory([string]$Path, [string]$ExpectedName) {
    Assert-DirectProjectDirectory -Path $Path -ExpectedName $ExpectedName
    if (Test-Path -LiteralPath $Path) {
        Remove-Item -LiteralPath $Path -Recurse -Force
    }
}

if ($projectRoot -cne $expectedRoot) {
    throw "MRIE root mismatch. Expected '$expectedRoot'; resolved '$projectRoot'."
}
Assert-DirectProjectDirectory -Path $venvPath -ExpectedName ".venv"
Assert-DirectProjectDirectory -Path $backupPath -ExpectedName ".venv.phase1d-previous"
if (-not (Test-Path -LiteralPath $venvPython -PathType Leaf)) {
    throw "The accepted MRIE virtual environment is unavailable for recoverable replacement."
}
if (Test-Path -LiteralPath $backupPath) {
    throw "A prior Phase 1D reproduction backup already exists."
}

Push-Location -LiteralPath $projectRoot
try {
    $status = @(& git status --porcelain=v1)
    if ($LASTEXITCODE -ne 0 -or $status.Count -ne 0) {
        throw "Clean-environment reproduction requires a clean committed worktree."
    }
    if (-not $PSCmdlet.ShouldProcess($venvPath, "Rebuild the canonical MRIE virtual environment")) {
        return
    }

    & (Join-Path $PSScriptRoot "security_check.ps1") -RequireClean
    if ($LASTEXITCODE -ne 0) { throw "Pre-reproduction security verification failed." }

    Move-Item -LiteralPath $venvPath -Destination $backupPath
    $backupActive = $true
    try {
        & (Join-Path $PSScriptRoot "bootstrap.ps1")
        if ($LASTEXITCODE -ne 0) { throw "Clean bootstrap failed." }

        $env:MRIE_PHASE1D_REPRODUCTION = "1"
        & (Join-Path $PSScriptRoot "check.ps1")
        if ($LASTEXITCODE -ne 0) { throw "Clean-environment quality gate failed." }

        if (-not (Test-Path -LiteralPath $venvPython -PathType Leaf)) {
            throw "Clean bootstrap did not produce the canonical MRIE Python executable."
        }
        Remove-VerifiedProjectDirectory -Path $backupPath -ExpectedName ".venv.phase1d-previous"
        $backupActive = $false
        Remove-Item Env:\MRIE_PHASE1D_REPRODUCTION -ErrorAction SilentlyContinue

        & (Join-Path $PSScriptRoot "security_check.ps1") -RequireClean
        if ($LASTEXITCODE -ne 0) { throw "Post-reproduction security verification failed." }
        $reproductionSucceeded = $true
        Write-Host "MRIE Phase 1 clean-environment reproduction passed."
    }
    catch {
        Remove-Item Env:\MRIE_PHASE1D_REPRODUCTION -ErrorAction SilentlyContinue
        if ($backupActive) {
            Remove-VerifiedProjectDirectory -Path $venvPath -ExpectedName ".venv"
            Move-Item -LiteralPath $backupPath -Destination $venvPath
            $backupActive = $false
        }
        throw
    }
}
finally {
    Remove-Item Env:\MRIE_PHASE1D_REPRODUCTION -ErrorAction SilentlyContinue
    Pop-Location
    if (-not $reproductionSucceeded -and $backupActive) {
        Write-Warning "The prior virtual environment remains at '$backupPath' for manual recovery."
    }
}
