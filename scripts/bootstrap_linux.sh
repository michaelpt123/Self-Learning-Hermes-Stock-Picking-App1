#!/usr/bin/env bash
# Install the editable MRIE MVP without placing the interpreter under market data.
set -euo pipefail
cd "$(dirname "$0")/.."

export UV_CACHE_DIR="$PWD/data/cache/uv"
export UV_PYTHON_INSTALL_DIR="$PWD/.venv/runtime"
export UV_PYTHON_BIN_DIR="$PWD/.venv/bin"
export UV_SYSTEM_CERTS=true
version=$(cat .python-version)

if [[ ! -x .venv/bin/python ]]; then
    uv python install --no-bin "$version"
    base=$(uv python find --system --managed-python --resolve-links "$version")
    "$base" -m venv --copies --without-pip .venv
fi
.venv/bin/python - "$version" <<'PY'
import platform
import sys
from pathlib import Path

root = Path.cwd()
if platform.python_version() != sys.argv[1] or Path(sys.prefix) != root / ".venv":
    raise SystemExit("Check the local .venv against .python-version before installing.")
if not Path(sys.executable).resolve().is_relative_to(root):
    raise SystemExit("The scheduler requires a project-local interpreter. Use a copied venv.")
PY
uv pip install --python .venv/bin/python --require-hashes -r requirements.lock
.venv/bin/python -m pip --isolated install --no-cache-dir --no-build-isolation --no-deps --no-index -e .
.venv/bin/python -m pip --isolated --no-cache-dir check
.venv/bin/mrie version
