[CmdletBinding()]
param(
    [switch]$RequireClean,
    [switch]$AllowReproductionBackup
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$expectedRoot = "C:\Projects\Market Rotation Intelligence Engine"
$expectedLockHash = "3D62D5DFCF19BED0220C5EB9D37A06624674DF4D5F74D7F422ACCF6929E031F2"
$projectRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$venvPython = Join-Path $projectRoot ".venv\Scripts\python.exe"
$reproductionBackup = Join-Path $projectRoot ".venv.phase1d-previous"

if ($projectRoot -cne $expectedRoot) {
    throw "MRIE root mismatch. Expected '$expectedRoot'; resolved '$projectRoot'."
}
if (-not (Test-Path -LiteralPath $venvPython -PathType Leaf)) {
    throw "MRIE virtual environment is unavailable."
}

Push-Location -LiteralPath $projectRoot
try {
    $status = @(& git status --porcelain=v1)
    if ($LASTEXITCODE -ne 0) { throw "Git status could not be read." }
    if ($RequireClean -and $status.Count -ne 0) {
        throw "Security verification requires a clean worktree."
    }

    $branch = (& git branch --show-current).Trim()
    if ($LASTEXITCODE -ne 0 -or $branch -cne "main") {
        throw "Security verification requires the main branch."
    }
    $remotes = @(& git remote)
    if ($LASTEXITCODE -ne 0 -or $remotes.Count -ne 0) {
        throw "Security verification requires no Git remote."
    }
    if (Test-Path -LiteralPath (Join-Path $projectRoot ".gitmodules")) {
        throw "Git submodules are prohibited."
    }

    $worktreeOutput = @(& git worktree list --porcelain)
    if ($LASTEXITCODE -ne 0) { throw "Git worktree topology could not be read." }
    $worktreeCount = @($worktreeOutput | Where-Object { $_ -like "worktree *" }).Count
    if ($worktreeCount -ne 1) { throw "Exactly one MRIE worktree is required." }

    if (Test-Path -LiteralPath $reproductionBackup) {
        $backupItem = Get-Item -LiteralPath $reproductionBackup -Force
        if (-not $AllowReproductionBackup -or -not $backupItem.PSIsContainer -or $backupItem.LinkType) {
            throw "Unexpected Phase 1D reproduction backup exists."
        }
    }

    $trackedFiles = @(& git ls-files)
    if ($LASTEXITCODE -ne 0 -or $trackedFiles.Count -eq 0) {
        throw "Tracked-file inventory is unavailable."
    }
    $forbiddenTracked = @(
        $trackedFiles | Where-Object {
            $normalized = $_.Replace("\", "/")
            ($normalized -match "(^|/)\.env($|\.)" -and $normalized -cne ".env.example") -or
            $normalized -match "(?i)\.(duckdb|wal|parquet|arrow|feather|pem|key|pfx|p12|bak|backup)$"
        }
    )
    if ($forbiddenTracked.Count -ne 0) {
        throw "Forbidden tracked artifact(s): $($forbiddenTracked -join ', ')."
    }

    & git check-ignore --quiet --no-index -- .env
    if ($LASTEXITCODE -ne 0) { throw "The project-root .env is not ignored." }
    & git check-ignore --quiet --no-index -- data/warehouse/mrie.duckdb
    if ($LASTEXITCODE -ne 0) { throw "The governed DuckDB file is not ignored." }

    $lockHash = (Get-FileHash -Algorithm SHA256 -LiteralPath "requirements.lock").Hash
    if ($lockHash -cne $expectedLockHash) {
        throw "Dependency lock hash does not match the accepted contract."
    }

    $signatureDefinitions = @(
        @{ Name = "private key"; Pattern = "-----BEGIN " + "(RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----" },
        @{ Name = "AWS access key"; Pattern = "\b" + "AKIA[0-9A-Z]{16}\b" },
        @{ Name = "GitHub token"; Pattern = "\b" + "gh[pousr]_[A-Za-z0-9]{30,}\b" },
        @{ Name = "provider API key"; Pattern = "\b" + "sk-[A-Za-z0-9_-]{20,}\b" },
        @{ Name = "Slack token"; Pattern = "\b" + "xox[baprs]-[A-Za-z0-9-]{20,}\b" }
    )
    foreach ($relativePath in $trackedFiles) {
        $content = [System.IO.File]::ReadAllText((Join-Path $projectRoot $relativePath))
        foreach ($signature in $signatureDefinitions) {
            if ([regex]::IsMatch($content, [string]$signature.Pattern)) {
                throw "Potential $($signature.Name) signature in tracked file '$relativePath'."
            }
        }
    }

    $historyText = (& git log --all --format=fuller --patch --no-ext-diff --text | Out-String)
    if ($LASTEXITCODE -ne 0) { throw "Git history could not be scanned." }
    foreach ($signature in $signatureDefinitions) {
        if ([regex]::IsMatch($historyText, [string]$signature.Pattern)) {
            throw "Potential $($signature.Name) signature exists in Git history."
        }
    }

    $sourceText = @(
        Get-ChildItem -LiteralPath (Join-Path $projectRoot "src\mrie") -Filter "*.py" -File -Recurse |
            ForEach-Object { [System.IO.File]::ReadAllText($_.FullName) }
    )
    $networkImport = "(?m)^\s*(?:from|import)\s+(?:requests|httpx|aiohttp|urllib3|openai|alpaca|ib_insync)\b"
    if ([regex]::IsMatch(($sourceText -join "`n"), $networkImport)) {
        throw "An unauthorized external-network or brokerage import exists in runtime source."
    }

    $warehouseJson = & $venvPython -m mrie warehouse status --json
    if ($LASTEXITCODE -ne 0) { throw "Warehouse status failed during security verification." }
    $warehouse = $warehouseJson | ConvertFrom-Json
    if (-not $warehouse.is_current -or $warehouse.current_version -ne 1) {
        throw "Warehouse migration state is not the accepted version."
    }

    $doctorJson = & $venvPython -m mrie doctor --json
    if ($LASTEXITCODE -ne 0) { throw "Doctor failed during security verification." }
    $doctor = $doctorJson | ConvertFrom-Json
    if ($doctor.counts.FAIL -ne 0) { throw "Doctor reported a failed security check." }

    Write-Host "MRIE security and secret checks passed."
    Write-Host "Tracked files: $($trackedFiles.Count); Git history signatures: clear."
}
finally {
    Pop-Location
}
