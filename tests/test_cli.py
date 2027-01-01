"""CLI tests for the Checkpoint 1C engineering-foundation surface."""

import json
import os
import runpy
import socket
import subprocess
import sys
from pathlib import Path

import pytest
import typer
from typer.testing import CliRunner

from mrie.cli import app
from mrie.doctor import (
    CURRENT_CHECKPOINT,
    CURRENT_PHASE3D_STATE,
    CURRENT_PHASE_STATUS,
    OFFLINE_PROTECTED_DIRECTORY_PATHS,
    TRUSTED_SYNTHETIC_STATIC_ASSURANCE_FIELDS,
    CheckStatus,
    DoctorCheck,
    build_report,
)
from mrie.errors import DoctorError, SourceAccessNotAuthorizedError, WarehouseError
from tests.support import create_governed_root

RUNNER = CliRunner()
EXPECTED_OFFLINE_PROTECTED_DIRECTORY_PATHS = (
    "data",
    "private",
    "logs",
    "models",
    "reports",
)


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


def test_source_acquire_core_help_identifies_the_legacy_fixed_surface() -> None:
    help_result = RUNNER.invoke(app, ["source", "acquire-core", "--help"])
    assert help_result.exit_code == 0
    assert "--cutoff" in help_result.stdout
    assert "--confirm-yahoo-risk" in help_result.stdout
    assert "--symbol" not in help_result.stdout


@pytest.mark.parametrize(
    "arguments",
    [
        ["source", "acquire-core", "--cutoff", "2026-08-28"],
        [
            "source",
            "acquire-core",
            "--cutoff",
            "2026-08-28",
            "--confirm-yahoo-risk",
        ],
        [
            "source",
            "acquire-core",
            "--cutoff",
            "not-a-date",
            "--confirm-yahoo-risk",
        ],
    ],
)
def test_source_acquire_core_is_an_unconditional_preinspection_tombstone(
    monkeypatch: pytest.MonkeyPatch,
    arguments: list[str],
) -> None:
    touched: list[str] = []

    def forbidden(stage: str) -> object:
        touched.append(stage)
        raise AssertionError(f"closed acquire-core reached {stage}")

    monkeypatch.setattr("mrie.cli._parse_cutoff", lambda _value: forbidden("cutoff parser"))
    monkeypatch.setattr("mrie.cli.load_settings", lambda **_kwargs: forbidden("settings"))
    result = RUNNER.invoke(app, arguments)
    assert result.exit_code == 2
    assert "acquire-core command is permanently closed" in result.stderr
    assert "exact reviewed launcher and authorization" in result.stderr
    assert touched == []


def test_source_acquire_core_direct_tombstone_touches_no_forbidden_surface(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    import mrie.cli as cli_module
    import mrie.sources.acquisition as acquisition_module
    import mrie.sources.yfinance_live as yfinance_live_module

    touched: list[str] = []

    def forbidden_parser(_value: str) -> None:
        touched.append("cutoff parser")
        raise AssertionError("closed acquire-core parsed its cutoff")

    def forbidden_settings(**_kwargs: object) -> None:
        touched.append("settings/filesystem")
        raise AssertionError("closed acquire-core loaded settings")

    def forbidden_client(*_args: object, **_kwargs: object) -> None:
        touched.append("live client")
        raise AssertionError("closed acquire-core constructed a live client")

    def forbidden_backfill(*_args: object, **_kwargs: object) -> None:
        touched.append("backfill")
        raise AssertionError("closed acquire-core invoked its backfill")

    def forbidden_filesystem(*_args: object, **_kwargs: object) -> None:
        touched.append("filesystem")
        raise AssertionError("closed acquire-core inspected the filesystem")

    def forbidden_network(*_args: object, **_kwargs: object) -> None:
        touched.append("network")
        raise AssertionError("closed acquire-core reached the network")

    monkeypatch.setattr(cli_module, "_parse_cutoff", forbidden_parser)
    monkeypatch.setattr(cli_module, "load_settings", forbidden_settings)
    monkeypatch.setattr(yfinance_live_module, "LiveYFinanceClientConfig", forbidden_client)
    monkeypatch.setattr(yfinance_live_module, "YFinanceLiveClient", forbidden_client)
    monkeypatch.setattr(acquisition_module, "run_core_backfill", forbidden_backfill)
    monkeypatch.setattr(os, "lstat", forbidden_filesystem)
    monkeypatch.setattr(Path, "open", forbidden_filesystem)
    monkeypatch.setattr(socket, "create_connection", forbidden_network)

    with pytest.raises(typer.Exit) as exit_info:
        cli_module.source_acquire_core("not-a-date", confirm_yahoo_risk=True)
    assert exit_info.value.exit_code == 2
    assert "permanently closed" in capsys.readouterr().err
    assert touched == []


@pytest.mark.parametrize(
    "arguments",
    [
        ["warehouse", "status"],
        ["warehouse", "migrate"],
        ["silver", "verify", "--snapshot", "synthetic"],
        ["gold", "build", "--silver", "synthetic"],
        ["gold", "verify", "--run", "synthetic"],
        ["report", "rotation", "--gold-run", "synthetic"],
    ],
)
def test_nonraw_cli_paths_load_settings_without_source_storage_inspection(
    monkeypatch: pytest.MonkeyPatch,
    arguments: list[str],
) -> None:
    observed: list[bool] = []

    def stop_after_settings(*, inspect_source_storage: bool = True) -> object:
        observed.append(inspect_source_storage)
        raise SourceAccessNotAuthorizedError("synthetic stop after settings mode proof")

    monkeypatch.setattr("mrie.cli.load_settings", stop_after_settings)
    result = RUNNER.invoke(app, arguments)
    assert result.exit_code == 2
    assert "synthetic stop after settings mode proof" in result.output
    assert observed == [False]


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
    assert OFFLINE_PROTECTED_DIRECTORY_PATHS == EXPECTED_OFFLINE_PROTECTED_DIRECTORY_PATHS
    assert CURRENT_PHASE_STATUS == (
        "MARKET_ROTATION_MVP_ACTIVE / LEGACY_PHASE3_REPRODUCTION_PARKED / "
        "PUBLIC_UNAUTHENTICATED_EOD / LOCAL_DASHBOARD / NO_BROKERAGE_OR_TRADING"
    )
    result = RUNNER.invoke(app, ["doctor", "--offline-no-protected-data"])
    assert result.exit_code == 0, result.output
    assert "Overall: PASS" in result.stdout
    assert CURRENT_CHECKPOINT in result.stdout
    assert "Access mode: OFFLINE_NO_PROTECTED_DATA" in result.stdout
    assert "Git executable binding: AMBIENT_PATH_UNBOUND" in result.stdout
    assert "Runtime evidence eligibility: NOT_APPLICABLE__MARKET_ROTATION_MVP" in result.stdout
    assert CURRENT_PHASE_STATUS in result.stdout
    assert f"lifecycle state: {CURRENT_PHASE3D_STATE}" in result.stdout
    assert "Active product: public-EOD market rotation dashboard." in result.stdout
    assert "Legacy Phase 3 reproduction: parked and not an MVP prerequisite." in result.stdout
    assert "Trusted-synthetic static assurance:" not in result.stdout
    assert "Raw inventory was deliberately not opened" in result.stdout


def test_cli_doctor_json_output() -> None:
    assert OFFLINE_PROTECTED_DIRECTORY_PATHS == EXPECTED_OFFLINE_PROTECTED_DIRECTORY_PATHS
    result = RUNNER.invoke(app, ["doctor", "--json", "--offline-no-protected-data"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.stdout)
    assert payload["counts"]["FAIL"] == 0
    assert payload["tool_version"] == "0.1.0a0"
    assert payload["current_checkpoint"] == CURRENT_CHECKPOINT
    assert payload["access_mode"] == "OFFLINE_NO_PROTECTED_DATA"
    assert payload["git_executable_binding"] == "AMBIENT_PATH_UNBOUND"
    assert payload["runtime_evidence_eligibility"] == "NOT_APPLICABLE__MARKET_ROTATION_MVP"
    assert payload["trusted_synthetic_static_contract"] == dict(
        TRUSTED_SYNTHETIC_STATIC_ASSURANCE_FIELDS
    )
    checks = {check["identifier"]: check for check in payload["checks"]}
    assert checks["phase.current"]["status"] == "PASS"
    assert CURRENT_PHASE_STATUS in checks["phase.current"]["explanation"]
    assert f"lifecycle state: {CURRENT_PHASE3D_STATE}" in (checks["phase.current"]["explanation"])
    assert checks["raw.inventory"]["status"] == "INFO"
    assert checks["data.scope"]["status"] == "INFO"
    assert checks["source.mapping"]["status"] == "INFO"
    assert checks["source.client_version"]["status"] == "INFO"


def test_cli_doctor_propagates_governed_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    failed = build_report((DoctorCheck("injected", CheckStatus.FAIL, "injected"),))
    monkeypatch.setattr("mrie.cli.run_doctor", lambda **_kwargs: failed)
    result = RUNNER.invoke(app, ["doctor", "--json"])
    assert result.exit_code == 1
    assert json.loads(result.stdout)["overall_status"] == "FAIL"


def test_cli_doctor_internal_failure_is_clear(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(**_kwargs: object) -> None:
        raise DoctorError("injected internal error")

    monkeypatch.setattr("mrie.cli.run_doctor", fail)
    result = RUNNER.invoke(app, ["doctor"])
    assert result.exit_code == 2
    assert "internal failure" in result.output


def test_cli_doctor_unexpected_failure_is_clear(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(**_kwargs: object) -> None:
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
