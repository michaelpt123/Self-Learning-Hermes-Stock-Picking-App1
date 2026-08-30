"""Repository-boundary tests for the authorized engineering foundation."""

import re
import subprocess
import tomllib
from pathlib import Path
from typing import Any, cast

from mrie.doctor import scan_project_tree

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = {
    ".editorconfig",
    ".env.example",
    ".gitattributes",
    ".gitignore",
    ".python-version",
    "CHANGELOG.md",
    "config/base.yaml",
    "docs/CURRENT_PHASE.md",
    "docs/PHASE_1_EXECUTION_PLAN.md",
    "docs/adr/0001-python-packaging-and-locking.md",
    "docs/adr/0002-configuration-containment-logging-and-doctor.md",
    "docs/adr/0003-warehouse-migration-foundation.md",
    "docs/adr/0004-phase1-reproduction-and-security-verification.md",
    "docs/manifests/phase0_governance_v1.1.sha256",
    "docs/manifests/phase1a_baseline.sha256",
    "docs/manifests/phase1a_environment.md",
    "docs/manifests/phase3a_dependency_lock.md",
    "docs/manifests/phase1b_acceptance.md",
    "docs/manifests/phase1b_verification.md",
    "docs/manifests/phase1c_acceptance.md",
    "docs/manifests/phase1c_verification.md",
    "docs/manifests/phase1d_verification.md",
    "docs/manifests/phase1b_hardening_verification.md",
    "docs/manifests/phase1b_final_hardening_verification.md",
    "docs/manifests/phase1b_review_corrections_verification.md",
    "pyproject.toml",
    "requirements.lock",
    "scripts/bootstrap.ps1",
    "scripts/check.ps1",
    "scripts/reproduce_phase1.ps1",
    "scripts/security_check.ps1",
    "config/sources/yfinance.v1.yaml",
    "src/mrie/__init__.py",
    "src/mrie/__main__.py",
    "src/mrie/cli.py",
    "src/mrie/doctor.py",
    "src/mrie/errors.py",
    "src/mrie/logging_config.py",
    "src/mrie/paths.py",
    "src/mrie/settings.py",
    "src/mrie/warehouse.py",
    "src/mrie/sources/__init__.py",
    "src/mrie/sources/adapter.py",
    "src/mrie/sources/mapping.py",
    "src/mrie/sources/models.py",
    "src/mrie/sources/retry.py",
    "src/mrie/sources/security.py",
    "src/mrie/sources/storage.py",
    "tests/test_sources.py",
    "tests/test_warehouse.py",
}

PROHIBITED_DIRECT_DEPENDENCIES = {
    "fastapi",
    "lightgbm",
    "openai",
    "plotly",
    "pytorch",
    "scikit-learn",
    "statsmodels",
    "streamlit",
    "tensorflow",
    "torch",
    "xgboost",
}


def _normalized_requirement_name(requirement: str) -> str:
    name = re.split(r"[<>=!~;\[ ]", requirement, maxsplit=1)[0]
    return name.casefold().replace("_", "-")


def test_required_engineering_foundation_files_exist() -> None:
    missing = sorted(path for path in REQUIRED_FILES if not (ROOT / path).is_file())
    assert missing == []


def test_expected_project_metadata() -> None:
    parsed = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    project = cast(dict[str, Any], parsed["project"])
    assert project["name"] == "market-rotation-intelligence-engine"
    assert project["version"] == "0.1.0a0"
    assert project["requires-python"] == ">=3.12,<3.13"


def test_no_prohibited_runtime_dependency_is_declared() -> None:
    parsed = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    project = cast(dict[str, Any], parsed["project"])
    dependencies = cast(list[str], project["dependencies"])
    declared = {_normalized_requirement_name(item) for item in dependencies}
    assert declared.isdisjoint(PROHIBITED_DIRECT_DEPENDENCIES)


def test_env_example_contains_no_obvious_secret_or_sensitive_field() -> None:
    content = (ROOT / ".env.example").read_text(encoding="utf-8")
    assignments = [
        line for line in content.splitlines() if line.strip() and not line.lstrip().startswith("#")
    ]
    assert assignments
    for assignment in assignments:
        key, separator, value = assignment.partition("=")
        assert separator == "="
        assert not re.search(r"(?i)(api.?key|brokerage|password|secret|token)", key)
        assert not re.search(r"(?i)(-----BEGIN|sk-[a-z0-9]|password|secret|token)", value)


def test_only_governed_duckdb_artifact_exists() -> None:
    scan = scan_project_tree(ROOT)
    assert scan.artifacts == (ROOT / "data/warehouse/mrie.duckdb",)
    assert scan.errors == ()


def test_governed_database_is_ignored_and_untracked() -> None:
    ignored = subprocess.run(
        ["git", "check-ignore", "--quiet", "--no-index", "--", "data/warehouse/mrie.duckdb"],
        cwd=ROOT,
        check=False,
    )
    tracked = subprocess.run(
        ["git", "ls-files", "--", "data/warehouse/mrie.duckdb"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert ignored.returncode == 0
    assert tracked.stdout.strip() == ""


def test_source_surface_is_limited_to_checkpoint_1c_modules() -> None:
    expected = {
        "__init__.py",
        "__main__.py",
        "cli.py",
        "doctor.py",
        "errors.py",
        "logging_config.py",
        "paths.py",
        "settings.py",
        "warehouse.py",
    }
    actual = {path.name for path in (ROOT / "src/mrie").glob("*.py")}
    assert actual == expected


def test_no_git_remote_is_configured() -> None:
    result = subprocess.run(
        ["git", "remote"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert result.stdout.strip() == ""


def test_dependency_contract_matches_the_authorized_phase3a_hash() -> None:
    import hashlib

    lock_hash = hashlib.sha256((ROOT / "requirements.lock").read_bytes()).hexdigest().upper()
    assert lock_hash == "3D62D5DFCF19BED0220C5EB9D37A06624674DF4D5F74D7F422ACCF6929E031F2"


def test_phase_1d_reproduction_and_security_scripts_are_fail_closed() -> None:
    bootstrap = (ROOT / "scripts/bootstrap.ps1").read_text(encoding="utf-8")
    reproduction = (ROOT / "scripts/reproduce_phase1.ps1").read_text(encoding="utf-8")
    security = (ROOT / "scripts/security_check.ps1").read_text(encoding="utf-8")

    assert "--require-hashes" in bootstrap
    assert "--no-cache-dir" in bootstrap
    assert "--isolated" in bootstrap
    assert "https://pypi.org/simple" in bootstrap
    assert "SupportsShouldProcess" in reproduction
    assert "git status --porcelain=v1" in reproduction
    assert ".venv.phase1d-previous" in reproduction
    assert "security_check.ps1" in reproduction
    assert "git log --all" in security
    assert "requirements.lock" in security
    assert "mrie doctor --json" in security
