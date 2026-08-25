"""CLI tests for the Checkpoint 1C engineering-foundation surface."""

import json
import os
import runpy
import subprocess
import sys
from pathlib import Path

import pytest
from typer.testing import CliRunner

from mrie.cli import app
from mrie.doctor import CheckStatus, DoctorCheck, build_report
from mrie.errors import DoctorError, WarehouseError
from tests.support import create_governed_root

RUNNER = CliRunner()


def test_typer_help() -> None:
    result = RUNNER.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Usage" in result.stdout
    assert "version" in result.stdout
    assert "doctor" in result.stdout
    assert "warehouse" in result.stdout


def test_typer_version_command() -> None:
    result = RUNNER.invoke(app, ["version"])
    assert result.exit_code == 0
    assert result.stdout.strip() == "0.1.0a0"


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
    assert "Checkpoint 1C" in result.stdout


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
