$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$expectedRoot = "C:\Projects\Market Rotation Intelligence Engine"
$projectRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path

if ($projectRoot -cne $expectedRoot) {
    throw "MRIE root mismatch. Expected '$expectedRoot'; resolved '$projectRoot'."
}

$lockFile = Join-Path $projectRoot "requirements.lock"
$expectedLockHash = "3D62D5DFCF19BED0220C5EB9D37A06624674DF4D5F74D7F422ACCF6929E031F2"
if (-not (Test-Path -LiteralPath $lockFile -PathType Leaf)) {
    throw "Missing dependency lock: $lockFile"
}
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $lockFile).Hash -cne $expectedLockHash) {
    throw "Dependency lock hash does not match the authorized Checkpoint 3A contract."
}

$venvPath = Join-Path $projectRoot ".venv"
$venvPython = Join-Path $venvPath "Scripts\python.exe"

Push-Location -LiteralPath $projectRoot
try {
    $env:PIP_DISABLE_PIP_VERSION_CHECK = "1"
    $env:PIP_NO_INPUT = "1"
    if (-not (Test-Path -LiteralPath $venvPython -PathType Leaf)) {
        & py -3.12 -c "import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 12) else 1)"
        if ($LASTEXITCODE -ne 0) {
            throw "Python 3.12 is unavailable through the Windows Python launcher."
        }

        & py -3.12 -m venv $venvPath
        if ($LASTEXITCODE -ne 0) {
            throw "Failed to create the dedicated MRIE virtual environment."
        }
    }

    & $venvPython -c "import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 12) else 1)"
    if ($LASTEXITCODE -ne 0) {
        throw "The MRIE virtual environment is not running Python 3.12."
    }

    & $venvPython -m pip --isolated install --disable-pip-version-check --no-cache-dir `
        --index-url https://pypi.org/simple --require-hashes --only-binary=:all: -r $lockFile
    if ($LASTEXITCODE -ne 0) {
        throw "Locked dependency installation failed."
    }

    & $venvPython -m pip --isolated install --disable-pip-version-check --no-cache-dir `
        --no-deps --no-build-isolation --editable $projectRoot
    if ($LASTEXITCODE -ne 0) {
        throw "Editable MRIE package installation failed."
    }

    & $venvPython -m pip check
    if ($LASTEXITCODE -ne 0) {
        throw "pip check failed."
    }
}
finally {
    Pop-Location
}
