"""Project-local, overlap-safe launcher for the existing MRIE MVP refresh.

This entry point is suitable for a scheduler to call.  It does not create or
modify an operating-system scheduled task.  The child process receives only a
small public-data environment and writes all generated work beneath the MRIE
project root.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import uuid
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from mrie.errors import PathContainmentError
from mrie.mvp.locking import LockBusy, exclusive_lock, operational_fd
from mrie.paths import AUTHORIZED_ROOT as EXPECTED_ROOT
from mrie.paths import ensure_governed_directory, inspect_existing_components, is_reparse_stat

LOG_RELATIVE_PATH: Final[Path] = Path("logs/mvp-scheduled-refresh.jsonl")
LOCK_RELATIVE_PATH: Final[Path] = Path("logs/mvp-scheduled-refresh.lock")
CACHE_RELATIVE_PATH: Final[Path] = Path("data/cache/mvp-scheduled-refresh")
LOG_SCHEMA: Final[str] = "mrie.mvp_scheduled_refresh_log.v1"
MAX_LOG_RECORD_BYTES: Final[int] = 2_048
MAX_RUNTIME_SECONDS: Final[int] = 15 * 60
DEFAULT_YEARS: Final[int] = 3
EXIT_USAGE: Final[int] = 64
EXIT_LOG_FAILURE: Final[int] = 74
EXIT_OVERLAP: Final[int] = 75
EXIT_TIMEOUT: Final[int] = 124


class ScheduledRefreshError(RuntimeError):
    """The scheduled launcher could not establish its safe local boundary."""


class RefreshAlreadyRunning(ScheduledRefreshError):
    """Another scheduled refresh currently owns the project-local lock."""


def _utc_now() -> datetime:
    return datetime.now(UTC)


def _utc_text(value: datetime) -> str:
    return value.astimezone(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def _canonical(path: Path) -> str:
    return os.path.normcase(os.path.abspath(path))


def _is_within(path: Path, root: Path) -> bool:
    try:
        return os.path.commonpath((_canonical(path), _canonical(root))) == _canonical(root)
    except ValueError:
        return False


def _safe_directory(root: Path, relative: Path) -> Path:
    """Create a fixed descendant without traversing links or reparse points."""
    if relative.is_absolute() or ".." in relative.parts:
        raise ScheduledRefreshError("a launcher directory is not a fixed project descendant")
    try:
        return ensure_governed_directory(relative, root)
    except PathContainmentError as exc:
        raise ScheduledRefreshError("a launcher directory is unsafe") from exc


def _append_record(path: Path, record: Mapping[str, object], root: Path) -> None:
    """Append one compact, bounded JSON record without ever rewriting prior records."""
    payload = (
        json.dumps(
            dict(record),
            allow_nan=False,
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
        + b"\n"
    )
    if len(payload) > MAX_LOG_RECORD_BYTES:
        raise ScheduledRefreshError("an audit record exceeds the fixed byte limit")
    try:
        with operational_fd(path, root, append=True) as fd:
            if os.write(fd, payload) != len(payload):
                raise ScheduledRefreshError("incomplete audit record")
            os.fsync(fd)
    except (OSError, PathContainmentError) as exc:
        raise ScheduledRefreshError("the append-only audit record could not be written") from exc


@contextmanager
def _exclusive_lock(path: Path, root: Path) -> Iterator[None]:
    """Acquire one nonblocking project lock for the full child lifetime."""
    try:
        with exclusive_lock(path, root, blocking=False):
            yield
    except LockBusy as exc:
        raise RefreshAlreadyRunning("another MVP refresh owns the lock") from exc
    except (OSError, PathContainmentError) as exc:
        raise ScheduledRefreshError("the refresh lock is unavailable") from exc


def _child_environment(root: Path) -> dict[str, str]:
    """Allow only system and network settings, with project-local caches."""
    cache_root = _safe_directory(root, CACHE_RELATIVE_PATH)
    temporary = _safe_directory(root, CACHE_RELATIVE_PATH / "tmp")
    local_app_data = _safe_directory(root, CACHE_RELATIVE_PATH / "localappdata")
    roaming_app_data = _safe_directory(root, CACHE_RELATIVE_PATH / "appdata")
    environment = {key: os.environ[key] for key in ("SystemRoot", "WINDIR") if os.environ.get(key)}
    environment.update(
        {
            "APPDATA": str(roaming_app_data),
            "LOCALAPPDATA": str(local_app_data),
            "TEMP": str(temporary),
            "TMP": str(temporary),
            "MRIE_SCHEDULED_CACHE": str(cache_root),
        }
    )
    if sys.platform == "linux":
        # Preserve the managed proxy and CA configuration for public downloads.
        network_keys = (
            "HTTP_PROXY",
            "HTTPS_PROXY",
            "NO_PROXY",
            "http_proxy",
            "https_proxy",
            "no_proxy",
            "SSL_CERT_FILE",
            "REQUESTS_CA_BUNDLE",
            "CURL_CA_BUNDLE",
        )
        environment.update({key: os.environ[key] for key in network_keys if os.environ.get(key)})
        environment.update(
            HOME=str(cache_root), XDG_CACHE_HOME=str(cache_root), TMPDIR=str(temporary)
        )
    return environment


def _command(python_executable: Path, years: int) -> tuple[str, ...]:
    if type(years) is not int or not 2 <= years <= 10:
        raise ScheduledRefreshError("years must be an integer from 2 through 10")
    return (
        str(python_executable),
        "-I",
        "-B",
        "-X",
        "utf8",
        "-m",
        "mrie",
        "mvp",
        "refresh",
        "--years",
        str(years),
        "--json",
    )


def run_scheduled_refresh(
    *,
    root: Path,
    python_executable: Path,
    years: int = DEFAULT_YEARS,
) -> int:
    """Run one serialized refresh and return a scheduler-friendly process code."""
    resolved_root = root.resolve(strict=True)
    if not resolved_root.is_dir() or is_reparse_stat(root.lstat()):
        raise ScheduledRefreshError("the project root is unavailable or unsafe")
    # Validate the real interpreter, but launch via the venv path so Python finds
    # pyvenv.cfg even when bin/python links to a project-local base interpreter.
    python_path = python_executable.absolute()
    try:
        inspect_existing_components(python_path.parent, resolved_root)
    except PathContainmentError as exc:
        raise ScheduledRefreshError("the Python executable is not project-local") from exc
    resolved_python = python_path.resolve(strict=True)
    if (
        not resolved_python.is_file()
        or not _is_within(python_path, resolved_root)
        or not _is_within(resolved_python, resolved_root)
    ):
        raise ScheduledRefreshError("the Python executable is not project-local")

    logs = _safe_directory(resolved_root, LOG_RELATIVE_PATH.parent)
    log_path = logs / LOG_RELATIVE_PATH.name
    lock_path = logs / LOCK_RELATIVE_PATH.name
    command = _command(python_path, years)
    environment = _child_environment(resolved_root)

    try:
        with _exclusive_lock(lock_path, resolved_root):
            started_at = _utc_now()
            started_clock = time.monotonic()
            run_id = f"scheduled-{started_at.strftime('%Y%m%dT%H%M%S%fZ')}-{uuid.uuid4().hex[:12]}"
            try:
                _append_record(
                    log_path,
                    {
                        "event": "START",
                        "recorded_at_utc": _utc_text(started_at),
                        "run_id": run_id,
                        "schema_version": LOG_SCHEMA,
                        "years": years,
                    },
                    resolved_root,
                )
            except ScheduledRefreshError:
                print(
                    "MRIE scheduled refresh could not append its initial audit record.",
                    file=sys.stderr,
                )
                return EXIT_LOG_FAILURE

            status = "LAUNCHER_ERROR"
            exit_code = EXIT_LOG_FAILURE
            try:
                completed = subprocess.run(
                    command,
                    cwd=resolved_root,
                    env=environment,
                    stdin=subprocess.DEVNULL,
                    check=False,
                    close_fds=True,
                    timeout=MAX_RUNTIME_SECONDS,
                )
                exit_code = int(completed.returncode)
                status = "SUCCESS" if exit_code == 0 else "CHILD_FAILED"
            except subprocess.TimeoutExpired:
                status = "TIMEOUT"
                exit_code = EXIT_TIMEOUT
                print(
                    "MRIE scheduled refresh timed out; inspect the child output and audit log.",
                    file=sys.stderr,
                )
            except OSError:
                status = "LAUNCHER_ERROR"
                exit_code = EXIT_LOG_FAILURE
                print(
                    "MRIE scheduled refresh could not start the project-local MVP command.",
                    file=sys.stderr,
                )

            duration_ms = max(0, int((time.monotonic() - started_clock) * 1_000))
            try:
                _append_record(
                    log_path,
                    {
                        "duration_ms": duration_ms,
                        "event": "TERMINAL",
                        "exit_code": exit_code,
                        "recorded_at_utc": _utc_text(_utc_now()),
                        "run_id": run_id,
                        "schema_version": LOG_SCHEMA,
                        "status": status,
                    },
                    resolved_root,
                )
            except ScheduledRefreshError:
                print(
                    "MRIE scheduled refresh could not append its terminal audit record.",
                    file=sys.stderr,
                )
                return EXIT_LOG_FAILURE
            return exit_code if 0 <= exit_code <= 255 else 1
    except RefreshAlreadyRunning:
        print(
            "MRIE scheduled refresh refused: another refresh is already running.",
            file=sys.stderr,
        )
        return EXIT_OVERLAP


def _parse_years(arguments: Sequence[str]) -> int:
    if not arguments:
        return DEFAULT_YEARS
    if len(arguments) != 2 or arguments[0] != "--years":
        raise ScheduledRefreshError("usage: mvp_scheduled_refresh.py [--years 2..10]")
    try:
        years = int(arguments[1])
    except ValueError as exc:
        raise ScheduledRefreshError("years must be an integer from 2 through 10") from exc
    if not 2 <= years <= 10:
        raise ScheduledRefreshError("years must be an integer from 2 through 10")
    return years


def main(arguments: Sequence[str] | None = None) -> int:
    """Validate the production identity and execute one scheduled refresh."""
    try:
        years = _parse_years(tuple(sys.argv[1:] if arguments is None else arguments))
        script_path = Path(__file__).resolve(strict=True)
        root = script_path.parent.parent
        if _canonical(root) != _canonical(EXPECTED_ROOT):
            raise ScheduledRefreshError("the launcher is not inside the authorized MRIE root")
        python_executable = root / (
            ".venv/Scripts/python.exe" if os.name == "nt" else ".venv/bin/python"
        )
        return run_scheduled_refresh(
            root=root,
            python_executable=python_executable,
            years=years,
        )
    except (OSError, ScheduledRefreshError):
        print(
            "MRIE scheduled refresh refused: its project-local boundary is unavailable.",
            file=sys.stderr,
        )
        return EXIT_USAGE


if __name__ == "__main__":
    raise SystemExit(main())
