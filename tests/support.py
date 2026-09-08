"""Project-local temporary-root helpers for engineering-foundation tests."""

import os
from pathlib import Path
from typing import NoReturn

import pytest

SYNTHETIC_IR_R1_CONTROLLER_BYTES = b"# synthetic hash-only IR-R1 controller fixture\n"


def skip_windows_symlink_privilege_error(exc: OSError, *, kind: str) -> NoReturn:
    """Skip only the documented Windows privilege denial; fail on every other error."""
    if os.name == "nt" and getattr(exc, "winerror", None) == 1314:
        pytest.skip(f"Windows {kind}-symlink creation requires an unavailable privilege: {exc}")
    raise exc


def create_governed_root(
    root: Path,
    *,
    log_level: str = "INFO",
    synthetic_rehearsal: bool = False,
) -> Path:
    """Create only the marker and configuration files needed by isolated tests."""
    (root / "docs").mkdir(parents=True, exist_ok=True)
    (root / "config").mkdir(exist_ok=True)
    if synthetic_rehearsal:
        (root / "AGENTS.md").write_bytes(b"# MRIE disposable incremental-refresh rehearsal root\n")
        (root / "pyproject.toml").write_bytes(b"[project]\nname='mrie-incremental-rehearsal'\n")
        (root / "docs/ARCHITECTURE_BLUEPRINT.md").write_bytes(
            b"# Disposable MRIE IR-I1 synthetic rehearsal marker\n"
        )
        (root / "scripts").mkdir(exist_ok=True)
        (root / "scripts/ir_r1_controller.ps1").write_bytes(SYNTHETIC_IR_R1_CONTROLLER_BYTES)
    else:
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
source:
  provider_id: yahoo_finance
  client_library: yfinance
  provider_endpoint: yfinance.Ticker.history
  mapping_version: mrie.yfinance.v1
  history_basis: LATEST_REVISED_HISTORY
  network_enabled: false
  credential_env_var: null
  allowed_hosts:
    - query2.finance.yahoo.com
  allowed_path_prefixes:
    - /v8/finance/chart/
  cutoff_time: '21:00:00'
  cutoff_timezone: America/New_York
  max_requests_per_minute: 6
  read_timeout_seconds: 10.0
  max_response_bytes: 25000000
  max_pages: 1
  raw_path: data/raw/yahoo
  retry:
    max_attempts: 3
    base_backoff_seconds: 1.0
    max_backoff_seconds: 8.0
    jitter_seconds: 0.25
""",
        encoding="utf-8",
    )
    return root
