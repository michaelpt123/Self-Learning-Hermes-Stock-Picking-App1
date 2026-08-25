"""Repository-boundary tests for authorized Checkpoint 1A artifacts."""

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
    "docs/manifests/phase0_governance_v1.1.sha256",
    "docs/manifests/phase1a_baseline.sha256",
    "docs/manifests/phase1a_environment.md",
    "docs/manifests/phase1b_acceptance.md",
    "docs/manifests/phase1b_verification.md",
    "docs/manifests/phase1b_hardening_verification.md",
    "docs/manifests/phase1b_final_hardening_verification.md",
    "docs/manifests/phase1b_review_corrections_verification.md",
    "pyproject.toml",
    "requirements.lock",
    "scripts/bootstrap.ps1",
    "scripts/check.ps1",
    "src/mrie/__init__.py",
    "src/mrie/__main__.py",
    "src/mrie/cli.py",
    "src/mrie/doctor.py",
    "src/mrie/errors.py",
    "src/mrie/logging_config.py",
    "src/mrie/paths.py",
    "src/mrie/settings.py",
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


def test_required_phase_1a_files_exist() -> None:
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


def test_no_duckdb_parquet_or_arrow_artifact_exists() -> None:
    scan = scan_project_tree(ROOT)
    assert scan.artifacts == ()
    assert scan.errors == ()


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


def test_dependency_contract_remains_at_the_accepted_phase_1a_hash() -> None:
    import hashlib

    lock_hash = hashlib.sha256((ROOT / "requirements.lock").read_bytes()).hexdigest().upper()
    assert lock_hash == "3667DF4E10C3FB62EEF89AEBF0D9293C6F2AB601B8879EAE00F424D92D0DA5F6"
