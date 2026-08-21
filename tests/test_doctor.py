"""Read-only doctor report, schema, and failure-behavior tests."""

from __future__ import annotations

import hashlib
import json
import socket
import subprocess
from pathlib import Path

import pytest

from mrie.doctor import (
    CheckStatus,
    DoctorCheck,
    build_report,
    collect_checks,
    render_human,
    run_doctor,
)

ROOT = Path(__file__).resolve().parents[1]


def _tracked_hashes() -> dict[str, str]:
    completed = subprocess.run(
        ["git", "ls-files"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return {
        relative: hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()
        for relative in completed.stdout.splitlines()
    }


def test_doctor_success_and_json_schema() -> None:
    report = run_doctor()
    payload = json.loads(report.to_json())
    assert report.exit_code == 0
    assert len(report.checks) == 26
    assert payload["tool_version"] == "0.1.0a0"
    assert "Checkpoint 1B" in payload["current_checkpoint"]
    assert payload["overall_status"] == "PASS"
    assert payload["counts"]["FAIL"] == 0
    assert set(payload) == {
        "tool_version",
        "current_checkpoint",
        "overall_status",
        "counts",
        "checks",
    }
    assert set(payload["checks"][0]) == {"identifier", "status", "explanation"}


def test_doctor_injected_failure_and_exit_code() -> None:
    checks = (
        DoctorCheck("pass", CheckStatus.PASS, "passed"),
        DoctorCheck("warn", CheckStatus.WARN, "warning"),
        DoctorCheck("info", CheckStatus.INFO, "information"),
        DoctorCheck("fail", CheckStatus.FAIL, "failed"),
    )
    report = build_report(checks)
    assert report.overall_status == "FAIL"
    assert report.exit_code == 1
    assert report.counts == {"PASS": 1, "WARN": 1, "FAIL": 1, "INFO": 1}
    assert "[FAIL] fail: failed" in render_human(report)


def test_doctor_failure_inventory_is_stable(tmp_path: Path) -> None:
    (tmp_path / "docs").mkdir()
    (tmp_path / "config").mkdir()
    (tmp_path / "docs/CURRENT_PHASE.md").write_text("not active\n", encoding="utf-8")
    (tmp_path / ".env.example").write_text("TOKEN=obvious-secret\n", encoding="utf-8")
    (tmp_path / "config/base.yaml").write_text(
        "external: 'C:\\Outside\\runtime'\n", encoding="utf-8"
    )
    (tmp_path / "unexpected.duckdb").write_bytes(b"not a database")
    report = build_report(collect_checks(tmp_path))
    assert len(report.checks) == 26
    assert report.exit_code == 1
    assert report.counts["FAIL"] >= 20
    assert [check.identifier for check in report.checks][-1] == "config.runtime_paths"


def test_doctor_is_read_only_and_does_not_use_network(monkeypatch: pytest.MonkeyPatch) -> None:
    before = _tracked_hashes()

    def deny_network(*args: object, **kwargs: object) -> None:
        raise AssertionError(f"network call attempted: {args!r} {kwargs!r}")

    monkeypatch.setattr(socket, "create_connection", deny_network)
    report = run_doctor()
    after = _tracked_hashes()
    assert report.exit_code == 0
    assert after == before


def test_doctor_creates_no_database_or_columnar_artifact() -> None:
    prohibited = {".duckdb", ".parquet", ".arrow", ".feather"}
    before = {
        path
        for path in ROOT.rglob("*")
        if path.is_file()
        and not {".git", ".venv"}.intersection(path.relative_to(ROOT).parts)
        and path.suffix.casefold() in prohibited
    }
    run_doctor()
    after = {
        path
        for path in ROOT.rglob("*")
        if path.is_file()
        and not {".git", ".venv"}.intersection(path.relative_to(ROOT).parts)
        and path.suffix.casefold() in prohibited
    }
    assert before == after == set()


def test_doctor_confirms_no_git_remote() -> None:
    report = run_doctor()
    remote_checks = {
        check.identifier: check.status
        for check in report.checks
        if check.identifier in {"git.remote", "git.remote_confirmed"}
    }
    assert remote_checks == {
        "git.remote": CheckStatus.PASS,
        "git.remote_confirmed": CheckStatus.PASS,
    }
