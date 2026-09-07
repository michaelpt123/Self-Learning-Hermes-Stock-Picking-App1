"""CLI tests for the Checkpoint 1C engineering-foundation surface."""

import json
import os
import runpy
import subprocess
import sys
from collections.abc import Callable
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from mrie.cli import app
from mrie.doctor import CheckStatus, DoctorCheck, build_report
from mrie.errors import DoctorError, SourceAccessNotAuthorizedError, WarehouseError
from mrie.settings import Settings
from mrie.settings import load_settings as load_project_settings
from tests.support import create_governed_root

RUNNER = CliRunner()


def test_typer_help() -> None:
    result = RUNNER.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Usage" in result.stdout
    assert "version" in result.stdout
    assert "doctor" in result.stdout
    assert "source" in result.stdout
    assert "warehouse" in result.stdout


def test_typer_version_command() -> None:
    result = RUNNER.invoke(app, ["version"])
    assert result.exit_code == 0
    assert result.stdout.strip() == "0.1.0a0"


def test_source_command_is_fixed_universe_and_requires_explicit_risk_acknowledgement(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    help_result = RUNNER.invoke(app, ["source", "acquire-core", "--help"])
    assert help_result.exit_code == 0
    assert "--cutoff" in help_result.stdout
    assert "--confirm-yahoo-risk" in help_result.stdout
    assert "--symbol" not in help_result.stdout

    settings_loaded = False

    def forbidden_settings(*args: object, **kwargs: object) -> object:
        del args, kwargs
        nonlocal settings_loaded
        settings_loaded = True
        raise AssertionError("missing acknowledgement reached configuration loading")

    monkeypatch.setattr("mrie.cli.load_settings", forbidden_settings)
    result = RUNNER.invoke(
        app,
        ["source", "acquire-core", "--cutoff", "2026-08-28"],
    )
    assert result.exit_code == 2
    assert "--confirm-yahoo-risk is required" in result.stderr
    assert settings_loaded is False


@pytest.mark.parametrize("cutoff", ["2026-8-28", "2026-02-30", "20260828", "not-a-date"])
def test_source_command_rejects_noncanonical_cutoff_before_loading_settings(
    monkeypatch: pytest.MonkeyPatch,
    cutoff: str,
) -> None:
    settings_loaded = False

    def forbidden_settings(*args: object, **kwargs: object) -> object:
        del args, kwargs
        nonlocal settings_loaded
        settings_loaded = True
        raise AssertionError("invalid cutoff reached configuration loading")

    monkeypatch.setattr("mrie.cli.load_settings", forbidden_settings)
    result = RUNNER.invoke(
        app,
        [
            "source",
            "acquire-core",
            "--cutoff",
            cutoff,
            "--confirm-yahoo-risk",
        ],
    )
    assert result.exit_code == 2
    assert "must be an exact YYYY-MM-DD calendar date" in result.stderr
    assert settings_loaded is False


def test_source_command_runs_confirmed_synthetic_backfill(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings = load_project_settings()
    captured: dict[str, object] = {}

    def synthetic_settings_loader(*, explicit: dict[str, object] | None = None) -> Settings:
        captured["explicit"] = explicit
        return settings

    def synthetic_live_config(**values: object) -> dict[str, object]:
        captured["live_config"] = values
        return values

    class SyntheticLiveClient:
        def __init__(self, config: object) -> None:
            self.config = config

    def synthetic_live_client(config: object) -> SyntheticLiveClient:
        client = SyntheticLiveClient(config)
        captured["client"] = client
        return client

    def synthetic_backfill(
        received_settings: Settings,
        cutoff: date,
        *,
        confirm_yahoo_risk: bool,
        client_factory: Callable[[], object],
    ) -> SimpleNamespace:
        captured["settings"] = received_settings
        captured["cutoff"] = cutoff
        captured["confirmed"] = confirm_yahoo_risk
        captured["factory_result"] = client_factory()
        return SimpleNamespace(
            run_id="run-synthetic",
            snapshot_id="snapshot-synthetic",
            instrument_count=19,
            session_count_per_symbol=400,
            total_record_count=7_600,
            quality_state="WARN",
            snapshot_sha256="A" * 64,
        )

    monkeypatch.setattr("mrie.cli.load_settings", synthetic_settings_loader)
    monkeypatch.setattr(
        "mrie.sources.yfinance_live.LiveYFinanceClientConfig",
        synthetic_live_config,
    )
    monkeypatch.setattr(
        "mrie.sources.yfinance_live.YFinanceLiveClient",
        synthetic_live_client,
    )
    monkeypatch.setattr("mrie.sources.acquisition.run_core_backfill", synthetic_backfill)

    result = RUNNER.invoke(
        app,
        [
            "source",
            "acquire-core",
            "--cutoff",
            "2026-08-28",
            "--confirm-yahoo-risk",
        ],
    )

    assert result.exit_code == 0, result.output
    assert captured["explicit"] == {"source": {"network_enabled": True}}
    assert captured["settings"] is settings
    assert captured["cutoff"] == date(2026, 8, 28)
    assert captured["confirmed"] is True
    assert isinstance(captured["factory_result"], SyntheticLiveClient)
    assert captured["live_config"] == {
        "root": settings.project.authorized_root,
        "cache_path": settings.source.cache_path,
        "max_requests_per_minute": settings.source.max_requests_per_minute,
        "read_timeout_seconds": settings.source.read_timeout_seconds,
        "max_response_bytes": settings.source.max_response_bytes,
    }
    assert "Checkpoint 3B raw snapshot complete" in result.stdout
    assert "run=run-synthetic" in result.stdout
    assert "snapshot=snapshot-synthetic" in result.stdout
    assert "instruments=19; sessions=400; records=7600; quality=WARN" in result.stdout
    assert f"sha256={'A' * 64}" in result.stdout


def test_source_command_reports_governed_preflight_failure_without_constructing_client(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    live_client_loaded = False

    def fail_preflight(*, explicit: dict[str, object] | None = None) -> Settings:
        assert explicit == {"source": {"network_enabled": True}}
        raise SourceAccessNotAuthorizedError("synthetic clean-commit gate refusal")

    def forbidden_live_config(**_values: object) -> object:
        nonlocal live_client_loaded
        live_client_loaded = True
        raise AssertionError("failed preflight reached live-client construction")

    monkeypatch.setattr("mrie.cli.load_settings", fail_preflight)
    monkeypatch.setattr(
        "mrie.sources.yfinance_live.LiveYFinanceClientConfig",
        forbidden_live_config,
    )

    result = RUNNER.invoke(
        app,
        [
            "source",
            "acquire-core",
            "--cutoff",
            "2026-08-28",
            "--confirm-yahoo-risk",
        ],
    )

    assert result.exit_code == 2
    assert "MRIE source acquisition failed: synthetic clean-commit gate refusal" in result.stderr
    assert live_client_loaded is False


def test_module_entry_point_in_process(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(sys, "argv", ["mrie", "version"])
    with pytest.raises(SystemExit) as exit_info:
        runpy.run_module("mrie", run_name="__main__")
    assert exit_info.value.code == 0
    assert capsys.readouterr().out.strip() == "0.1.0a0"


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [(["--help"], "Usage"), (["version"], "0.1.0a0")],
)
def test_module_entry_point_subprocess(arguments: list[str], expected: str) -> None:
    environment = {**os.environ, "PYTHONUTF8": "1"}
    result = subprocess.run(
        [sys.executable, "-m", "mrie", *arguments],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=environment,
    )
    assert result.returncode == 0, result.stderr
    assert expected in result.stdout


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [(["--help"], "Usage"), (["version"], "0.1.0a0")],
)
def test_console_script(arguments: list[str], expected: str) -> None:
    executable_name = "mrie.exe" if os.name == "nt" else "mrie"
    console_script = Path(sys.executable).with_name(executable_name)
    assert console_script.is_file()

    environment = {**os.environ, "PYTHONUTF8": "1"}
    result = subprocess.run(
        [str(console_script), *arguments],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=environment,
    )
    assert result.returncode == 0, result.stderr
    assert expected in result.stdout


def test_cli_doctor_human_output() -> None:
    result = RUNNER.invoke(app, ["doctor"])
    assert result.exit_code == 0, result.output
    assert "Overall: PASS" in result.stdout
    assert "No active implementation checkpoint" in result.stdout


def test_cli_doctor_json_output() -> None:
    result = RUNNER.invoke(app, ["doctor", "--json"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.stdout)
    assert payload["counts"]["FAIL"] == 0
    assert payload["tool_version"] == "0.1.0a0"


def test_cli_doctor_propagates_governed_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    failed = build_report((DoctorCheck("injected", CheckStatus.FAIL, "injected"),))
    monkeypatch.setattr("mrie.cli.run_doctor", lambda: failed)
    result = RUNNER.invoke(app, ["doctor", "--json"])
    assert result.exit_code == 1
    assert json.loads(result.stdout)["overall_status"] == "FAIL"


def test_cli_doctor_internal_failure_is_clear(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail() -> None:
        raise DoctorError("injected internal error")

    monkeypatch.setattr("mrie.cli.run_doctor", fail)
    result = RUNNER.invoke(app, ["doctor"])
    assert result.exit_code == 2
    assert "internal failure" in result.output


def test_cli_doctor_unexpected_failure_is_clear(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail() -> None:
        raise RuntimeError("unexpected test failure")

    monkeypatch.setattr("mrie.cli.run_doctor", fail)
    result = RUNNER.invoke(app, ["doctor"])
    assert result.exit_code == 2
    assert "unexpected internal failure (RuntimeError)" in result.output


def test_cli_warehouse_migrate_and_status(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = create_governed_root(tmp_path / "project")
    database = root / "data/warehouse/mrie.duckdb"
    database.parent.mkdir(parents=True)
    monkeypatch.setattr("mrie.cli._warehouse_location", lambda: (root, database))

    migrate = RUNNER.invoke(app, ["warehouse", "migrate"])
    assert migrate.exit_code == 0, migrate.output
    assert "Applied migrations: 1" in migrate.stdout
    assert "current version: 1/1" in migrate.stdout

    status = RUNNER.invoke(app, ["warehouse", "status", "--json"])
    assert status.exit_code == 0, status.output
    payload = json.loads(status.stdout)
    assert payload == {
        "database_path": str(database),
        "current_version": 1,
        "latest_version": 1,
        "applied_versions": [1],
        "pending_versions": [],
        "is_current": True,
    }
    human_status = RUNNER.invoke(app, ["warehouse", "status"])
    assert human_status.exit_code == 0, human_status.output
    assert "Warehouse migration version: 1/1; current: yes" in human_status.stdout

    idempotent = RUNNER.invoke(app, ["warehouse", "migrate"])
    assert idempotent.exit_code == 0, idempotent.output
    assert "Applied migrations: none" in idempotent.stdout


def test_cli_warehouse_status_missing_is_clear(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    database = root / "data/warehouse/mrie.duckdb"
    database.parent.mkdir(parents=True)
    monkeypatch.setattr("mrie.cli._warehouse_location", lambda: (root, database))

    result = RUNNER.invoke(app, ["warehouse", "status"])
    assert result.exit_code == 2
    assert "does not exist" in result.output
    assert database.exists() is False


def test_cli_warehouse_migration_failure_is_clear(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    database = root / "data/warehouse/mrie.duckdb"
    database.parent.mkdir(parents=True)
    monkeypatch.setattr("mrie.cli._warehouse_location", lambda: (root, database))

    def fail_migration(_path: Path, _root: Path) -> tuple[int, ...]:
        raise WarehouseError("synthetic migration failure")

    monkeypatch.setattr("mrie.cli.migrate_database", fail_migration)
    result = RUNNER.invoke(app, ["warehouse", "migrate"])
    assert result.exit_code == 2
    assert "synthetic migration failure" in result.output
