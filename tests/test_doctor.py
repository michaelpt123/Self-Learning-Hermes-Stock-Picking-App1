"""Read-only doctor report, schema, and failure-behavior tests."""

from __future__ import annotations

import hashlib
import json
import os
import socket
import stat
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from mrie.doctor import (
    CheckStatus,
    DoctorCheck,
    ProjectScan,
    _configuration_has_external_path,
    build_report,
    collect_checks,
    render_human,
    run_doctor,
    scan_project_tree,
)
from mrie.errors import ReparsePointError
from mrie.paths import resolve_project_path
from tests.support import create_governed_root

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
    assert len(report.checks) == 28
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
    identifiers = {check["identifier"] for check in payload["checks"]}
    assert {"root.runtime_reparse", "root.scan"} <= identifiers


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
    assert len(report.checks) == 28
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
    before = scan_project_tree(ROOT)
    run_doctor()
    after = scan_project_tree(ROOT)
    assert before.artifacts == after.artifacts == ()
    assert before.errors == after.errors == ()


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


def test_normal_project_scan_has_no_reparse_or_error(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    scan = scan_project_tree(root)
    assert scan.artifacts == ()
    assert scan.reparse_entries == ()
    assert scan.errors == ()


def test_simulated_reparse_directory_is_reported_and_not_traversed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    linked = root / "data/linked"
    linked.mkdir(parents=True)
    hidden_artifact = linked / "external.duckdb"
    hidden_artifact.write_bytes(b"must not be inspected")
    original_lstat = os.lstat
    original_listdir = os.listdir

    def fake_lstat(path: os.PathLike[str] | str) -> os.stat_result | SimpleNamespace:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(linked)):
            return SimpleNamespace(
                st_mode=stat.S_IFDIR,
                st_file_attributes=getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400),
            )
        return original_lstat(path)

    def guarded_listdir(path: os.PathLike[str] | str) -> list[str]:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(linked)):
            raise AssertionError("scanner traversed a simulated reparse directory")
        return original_listdir(path)

    monkeypatch.setattr(os, "lstat", fake_lstat)
    monkeypatch.setattr(os, "listdir", guarded_listdir)
    scan = scan_project_tree(root)
    assert scan.reparse_entries == (linked,)
    assert hidden_artifact not in scan.artifacts
    assert scan.errors == ()


def test_scan_error_fails_doctor_closed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = create_governed_root(tmp_path / "project")
    blocked = root / "data"
    blocked.mkdir()
    original_listdir = os.listdir

    def fail_blocked_listdir(path: os.PathLike[str] | str) -> list[str]:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(blocked)):
            raise PermissionError("synthetic scan denial")
        return original_listdir(path)

    monkeypatch.setattr(os, "listdir", fail_blocked_listdir)
    scan = scan_project_tree(root)
    assert len(scan.errors) == 1
    assert scan.artifacts == ()

    monkeypatch.setattr("mrie.doctor.scan_project_tree", lambda _root: scan)
    report = run_doctor()
    statuses = {check.identifier: check.status for check in report.checks}
    assert statuses["root.scan"] == CheckStatus.FAIL
    assert statuses["data.absent"] == CheckStatus.FAIL


def test_runtime_reparse_produces_doctor_fail(monkeypatch: pytest.MonkeyPatch) -> None:
    synthetic = ProjectScan((), (ROOT / "data/linked",), ())
    monkeypatch.setattr("mrie.doctor.scan_project_tree", lambda _root: synthetic)
    report = run_doctor()
    statuses = {check.identifier: check.status for check in report.checks}
    assert statuses["root.runtime_reparse"] == CheckStatus.FAIL
    assert statuses["data.absent"] == CheckStatus.FAIL


def test_data_artifact_in_normal_directory_is_detected(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    artifact = root / "data/raw/observation.parquet"
    artifact.parent.mkdir(parents=True)
    artifact.write_bytes(b"synthetic test artifact")
    scan = scan_project_tree(root)
    assert scan.artifacts == (artifact,)
    assert scan.errors == ()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only directory-junction test")
def test_real_windows_junction_is_detected_and_not_traversed(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    runtime = root / "data"
    runtime.mkdir()
    external_target = tmp_path / "synthetic-external-target"
    external_target.mkdir()
    external_artifact = external_target / "outside.duckdb"
    external_artifact.write_bytes(b"must remain uninspected")
    junction = runtime / "junction"
    completed = subprocess.run(
        ["cmd.exe", "/c", "mklink", "/J", str(junction), str(external_target)],
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        pytest.fail(
            "Windows junction creation failed: "
            f"stdout={completed.stdout.strip()!r}; stderr={completed.stderr.strip()!r}"
        )
    scan = scan_project_tree(root)
    assert junction in scan.reparse_entries
    assert external_artifact not in scan.artifacts
    assert scan.errors == ()
    with pytest.raises(ReparsePointError):
        resolve_project_path(junction / "outside.duckdb", root)


def _write_path_probe(root: Path, value: str) -> None:
    (root / "config/base.yaml").write_text(f"path: '{value}'\n", encoding="utf-8")
    (root / ".env.example").write_text("# empty safe example\n", encoding="utf-8")


def test_configuration_text_path_check_accepts_root_and_true_child(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    _write_path_probe(root, str(root))
    assert _configuration_has_external_path(root) is False
    _write_path_probe(root, str(root / "data/raw"))
    assert _configuration_has_external_path(root) is False


def test_configuration_text_path_check_rejects_prefix_sibling_drive_and_unc(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    for external in (f"{root} - Copy", r"Z:\outside", r"\\server\share\outside"):
        _write_path_probe(root, external)
        assert _configuration_has_external_path(root) is True
