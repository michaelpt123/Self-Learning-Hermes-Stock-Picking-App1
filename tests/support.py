"""Project-local temporary-root helpers for engineering-foundation tests."""

import os
from pathlib import Path
from typing import NoReturn

import pytest


def skip_windows_symlink_privilege_error(exc: OSError, *, kind: str) -> NoReturn:
    """Skip only the documented Windows privilege denial; fail on every other error."""
    if os.name == "nt" and getattr(exc, "winerror", None) == 1314:
        pytest.skip(f"Windows {kind}-symlink creation requires an unavailable privilege: {exc}")
    raise exc


def create_governed_root(root: Path, *, log_level: str = "INFO") -> Path:
    """Create only the marker and configuration files needed by isolated tests."""
    (root / "docs").mkdir(parents=True, exist_ok=True)
    (root / "config").mkdir(exist_ok=True)
    (root / "AGENTS.md").write_text("# Test marker\n", encoding="utf-8")
    (root / "pyproject.toml").write_text("[project]\nname='test'\n", encoding="utf-8")
    (root / "docs/ARCHITECTURE_BLUEPRINT.md").write_text("# Test blueprint\n", encoding="utf-8")
    (root / "config/base.yaml").write_text(
        f"""project:
  name: Market Rotation Intelligence Engine
  abbreviation: MRIE
  authorized_root: '{root}'
environment:
  name: development
  timezone: America/New_York
paths:
  config: config
  data: data
  raw: data/raw
  silver: data/silver
  gold: data/gold
  warehouse: data/warehouse
  quarantine: data/quarantine
  logs: logs
  models: models
  reports: reports
  tasks: tasks
  database: data/warehouse/mrie.duckdb
logging:
  level: {log_level}
  console_enabled: false
  file_enabled: false
  jsonl_path: logs/mrie.jsonl
  max_bytes: 10000
  backup_count: 1
""",
        encoding="utf-8",
    )
    return root
