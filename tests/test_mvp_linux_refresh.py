"""Linux scheduler and dashboard publication regressions."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from mrie.errors import PathContainmentError
from mrie.mvp import pipeline
from scripts import mvp_scheduled_refresh as launcher

pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="Linux refresh operations")


def test_launcher_uses_venv_path_and_preserves_cloud_network_settings(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Running the resolved interpreter instead loses venv package discovery.
    base = tmp_path / "base-python"
    base.touch()
    python = tmp_path / ".venv/bin/python"
    python.parent.mkdir(parents=True)
    python.symlink_to(base)
    script = tmp_path / "scripts/mvp_scheduled_refresh.py"
    script.parent.mkdir()
    script.touch()
    monkeypatch.setattr(launcher, "__file__", str(script))
    monkeypatch.setattr(launcher, "EXPECTED_ROOT", tmp_path)
    monkeypatch.setenv("HTTPS_PROXY", "http://proxy.invalid")
    monkeypatch.setenv("CURL_CA_BUNDLE", "/example-ca.pem")
    monkeypatch.setenv("PRIVATE_TOKEN", "excluded")

    def run(command: tuple[str, ...], **kwargs: object) -> subprocess.CompletedProcess[str]:
        assert command[0] == str(python)
        env = kwargs["env"]
        assert isinstance(env, dict)
        assert env["HTTPS_PROXY"] == "http://proxy.invalid"
        assert env["CURL_CA_BUNDLE"] == "/example-ca.pem"
        assert "PRIVATE_TOKEN" not in env
        assert Path(env["XDG_CACHE_HOME"]).is_relative_to(tmp_path)
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr("scripts.mvp_scheduled_refresh.subprocess.run", run)
    assert launcher.main([]) == 0
    python.unlink()
    python.symlink_to(Path(sys.executable).resolve())
    assert launcher.main([]) == launcher.EXIT_USAGE


def test_refresh_locks_exclude_other_processes_and_release(tmp_path: Path) -> None:
    dashboard = tmp_path / "latest.html"
    lock = tmp_path / ".latest.html.lock"
    probe = """
import fcntl, sys
with open(sys.argv[1], "rb") as handle:
    try:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        sys.exit(75)
"""
    command = [sys.executable, "-I", "-c", probe, str(lock)]
    with pipeline._latest_publication_lock(dashboard, tmp_path):
        assert subprocess.run(command, timeout=10, check=False).returncode == 75
    assert subprocess.run(command, timeout=10, check=False).returncode == 0

    python = tmp_path / "python"
    python.touch()
    scheduler_lock = tmp_path / launcher.LOCK_RELATIVE_PATH
    scheduler_lock.parent.mkdir()
    with launcher._exclusive_lock(scheduler_lock, tmp_path):
        status = launcher.run_scheduled_refresh(root=tmp_path, python_executable=python)
        assert status == launcher.EXIT_OVERLAP
        assert not (tmp_path / launcher.LOG_RELATIVE_PATH).exists()


@pytest.mark.parametrize("link_type", ["symlink", "hardlink"])
def test_refresh_rejects_linked_locks_and_logs(tmp_path: Path, link_type: str) -> None:
    root = tmp_path / "project"
    root.mkdir()
    outside = tmp_path / "outside"
    outside.write_bytes(b"untouched")
    lock = root / ".latest.html.lock"
    audit = root / "audit.jsonl"
    for name in (lock, audit):
        if link_type == "symlink":
            name.symlink_to(outside)
        else:
            name.hardlink_to(outside)
    with pytest.raises(PathContainmentError):
        pipeline._write_latest_atomic(
            root / "latest.html", "report", root, "mvp-eod-20260101T000000Z"
        )
    with pytest.raises(launcher.ScheduledRefreshError):
        launcher._append_record(audit, {"event": "START"}, root)
    assert outside.read_bytes() == b"untouched"
    assert not (root / "latest.html").exists()
