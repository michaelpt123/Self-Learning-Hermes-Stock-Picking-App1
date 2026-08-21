$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$expectedRoot = "C:\Projects\Market Rotation Intelligence Engine"
$projectRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$venvPython = Join-Path $projectRoot ".venv\Scripts\python.exe"
$venvRuff = Join-Path $projectRoot ".venv\Scripts\ruff.exe"

if ($projectRoot -cne $expectedRoot) {
    throw "MRIE root mismatch. Expected '$expectedRoot'; resolved '$projectRoot'."
}

if (-not (Test-Path -LiteralPath $venvPython -PathType Leaf)) {
    throw "MRIE virtual environment not found at '$venvPython'."
}

if (-not (Test-Path -LiteralPath $venvRuff -PathType Leaf)) {
    throw "MRIE Ruff executable not found at '$venvRuff'."
}

$env:PYTHONUTF8 = "1"
Push-Location -LiteralPath $projectRoot
try {
    & $venvPython -m pip check
    if ($LASTEXITCODE -ne 0) { throw "pip check failed." }

    & $venvPython -m pytest --cov=mrie --cov-report=term-missing --cov-fail-under=90
    if ($LASTEXITCODE -ne 0) { throw "pytest or the coverage gate failed." }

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
}
finally {
    Pop-Location
}
