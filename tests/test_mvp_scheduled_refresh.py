"""Focused coverage for the project-local scheduled MVP refresh launcher."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from scripts import mvp_scheduled_refresh as launcher


def _project(tmp_path: Path) -> tuple[Path, Path]:
    root = tmp_path / "project"
    python_executable = root / ".venv/Scripts/python.exe"
    python_executable.parent.mkdir(parents=True)
    python_executable.write_bytes(b"synthetic Python identity")
    return root, python_executable


def _records(root: Path) -> list[dict[str, object]]:
    path = root / launcher.LOG_RELATIVE_PATH
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_success_invokes_existing_refresh_and_records_bounded_pair(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, python_executable = _project(tmp_path)
    calls: list[tuple[tuple[str, ...], dict[str, object]]] = []
    monkeypatch.setenv("MRIE_TEST_SECRET_TOKEN", "must-not-propagate")

    def fake_run(arguments: tuple[str, ...], **kwargs: object) -> subprocess.CompletedProcess[str]:
        calls.append((arguments, kwargs))
        return subprocess.CompletedProcess(arguments, 0)

    monkeypatch.setattr("scripts.mvp_scheduled_refresh.subprocess.run", fake_run)

    assert (
        launcher.run_scheduled_refresh(
            root=root,
            python_executable=python_executable,
            years=4,
        )
        == 0
    )

    assert len(calls) == 1
    command, keyword_arguments = calls[0]
    assert command == (
        str(python_executable.resolve()),
        "-I",
        "-B",
        "-X",
        "utf8",
        "-m",
        "mrie",
        "mvp",
        "refresh",
        "--years",
        "4",
        "--json",
    )
    assert keyword_arguments["cwd"] == root.resolve()
    assert keyword_arguments["stdin"] == subprocess.DEVNULL
    assert keyword_arguments["check"] is False
    environment = keyword_arguments["env"]
    assert isinstance(environment, dict)
    assert "MRIE_TEST_SECRET_TOKEN" not in environment
    assert Path(environment["TEMP"]).is_relative_to(root)
    assert Path(environment["LOCALAPPDATA"]).is_relative_to(root)

    records = _records(root)
    assert [record["event"] for record in records] == ["START", "TERMINAL"]
    assert records[0]["run_id"] == records[1]["run_id"]
    assert records[0]["years"] == 4
    assert records[1]["status"] == "SUCCESS"
    assert records[1]["exit_code"] == 0
    raw_lines = (root / launcher.LOG_RELATIVE_PATH).read_bytes().splitlines(keepends=True)
    assert all(len(line) <= launcher.MAX_LOG_RECORD_BYTES for line in raw_lines)


def test_child_failure_is_terminal_and_returns_same_nonzero_code(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, python_executable = _project(tmp_path)

    def fail_run(arguments: tuple[str, ...], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(arguments, 9)

    monkeypatch.setattr("scripts.mvp_scheduled_refresh.subprocess.run", fail_run)

    assert (
        launcher.run_scheduled_refresh(
            root=root,
            python_executable=python_executable,
        )
        == 9
    )
    records = _records(root)
    assert records[-1]["status"] == "CHILD_FAILED"
    assert records[-1]["exit_code"] == 9


def test_timeout_is_visible_and_terminal(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    root, python_executable = _project(tmp_path)

    def timeout_run(
        arguments: tuple[str, ...], **_kwargs: object
    ) -> subprocess.CompletedProcess[str]:
        raise subprocess.TimeoutExpired(arguments, launcher.MAX_RUNTIME_SECONDS)

    monkeypatch.setattr("scripts.mvp_scheduled_refresh.subprocess.run", timeout_run)

    assert (
        launcher.run_scheduled_refresh(
            root=root,
            python_executable=python_executable,
        )
        == launcher.EXIT_TIMEOUT
    )
    assert "timed out" in capsys.readouterr().err
    records = _records(root)
    assert records[-1]["status"] == "TIMEOUT"
    assert records[-1]["exit_code"] == launcher.EXIT_TIMEOUT


def test_overlap_refuses_before_child_or_audit_start(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    root, python_executable = _project(tmp_path)
    child_called = False

    class OccupiedLock:
        def __enter__(self) -> None:
            raise launcher.RefreshAlreadyRunning("occupied")

        def __exit__(
            self,
            _exception_type: object,
            _exception: object,
            _traceback: object,
        ) -> None:
            return None

    def occupied_lock(_path: Path, _root: Path) -> OccupiedLock:
        return OccupiedLock()

    def unexpected_run(
        _arguments: tuple[str, ...],
        **_kwargs: object,
    ) -> subprocess.CompletedProcess[str]:
        nonlocal child_called
        child_called = True
        raise AssertionError("overlap reached the child")

    monkeypatch.setattr(launcher, "_exclusive_lock", occupied_lock)
    monkeypatch.setattr("scripts.mvp_scheduled_refresh.subprocess.run", unexpected_run)

    assert (
        launcher.run_scheduled_refresh(
            root=root,
            python_executable=python_executable,
        )
        == launcher.EXIT_OVERLAP
    )
    assert child_called is False
    assert "already running" in capsys.readouterr().err
    assert not (root / launcher.LOG_RELATIVE_PATH).exists()


def test_initial_start_append_failure_returns_log_failure_without_child(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    root, python_executable = _project(tmp_path)
    child_called = False

    def fail_append(
        _path: Path,
        _record: dict[str, object],
        _root: Path,
    ) -> None:
        raise launcher.ScheduledRefreshError("synthetic append failure")

    def unexpected_run(
        _arguments: tuple[str, ...],
        **_kwargs: object,
    ) -> subprocess.CompletedProcess[str]:
        nonlocal child_called
        child_called = True
        raise AssertionError("failed START append reached the child")

    monkeypatch.setattr(launcher, "_append_record", fail_append)
    monkeypatch.setattr("scripts.mvp_scheduled_refresh.subprocess.run", unexpected_run)

    assert (
        launcher.run_scheduled_refresh(
            root=root,
            python_executable=python_executable,
        )
        == launcher.EXIT_LOG_FAILURE
    )
    assert child_called is False
    assert "initial audit record" in capsys.readouterr().err


def test_invalid_years_and_external_python_fail_before_launch(tmp_path: Path) -> None:
    root, python_executable = _project(tmp_path)
    with pytest.raises(launcher.ScheduledRefreshError, match="years"):
        launcher.run_scheduled_refresh(
            root=root,
            python_executable=python_executable,
            years=1,
        )

    external_python = tmp_path / "outside/python.exe"
    external_python.parent.mkdir()
    external_python.write_bytes(b"outside")
    with pytest.raises(launcher.ScheduledRefreshError, match="project-local"):
        launcher.run_scheduled_refresh(
            root=root,
            python_executable=external_python,
        )
