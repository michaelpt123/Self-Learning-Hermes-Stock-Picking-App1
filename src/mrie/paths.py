"""Fail-closed project-root discovery and path containment."""

from __future__ import annotations

import os
import stat
from collections.abc import Sequence
from pathlib import Path, PurePath, PureWindowsPath
from typing import Final, Literal, overload

from mrie.errors import (
    GovernedFileError,
    PathContainmentError,
    ProjectRootError,
    ReparsePointError,
)

AUTHORIZED_ROOT: Final[Path] = Path(r"C:\Projects\Market Rotation Intelligence Engine")
GOVERNED_MARKERS: Final[tuple[str, ...]] = (
    "AGENTS.md",
    "pyproject.toml",
    "docs/ARCHITECTURE_BLUEPRINT.md",
)


def _canonical(path: Path) -> str:
    """Return a drive-aware, case-insensitive lexical representation."""
    return os.path.normcase(os.path.abspath(path))


def _is_within(path: Path, root: Path) -> bool:
    try:
        return os.path.commonpath((_canonical(path), _canonical(root))) == _canonical(root)
    except ValueError:
        return False


def is_path_within(path: Path, root: Path) -> bool:
    """Return whether a lexical path is contained by a root by path components."""
    return _is_within(path, root)


def is_reparse_stat(stat_result: os.stat_result) -> bool:
    """Return whether an ``lstat`` result represents a link or reparse point."""
    attributes = getattr(stat_result, "st_file_attributes", 0)
    reparse_flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    return stat.S_ISLNK(stat_result.st_mode) or bool(attributes & reparse_flag)


def inspect_existing_components(path: Path, root: Path) -> None:
    """Reject existing reparse components without following their targets."""
    lexical_path = Path(os.path.abspath(path))
    lexical_root = Path(os.path.abspath(root))
    if not _is_within(lexical_path, lexical_root):
        raise PathContainmentError(f"Path escapes the project root: {path}")

    candidates = [lexical_root]
    if lexical_path != lexical_root:
        relative = lexical_path.relative_to(lexical_root)
        current = lexical_root
        for part in relative.parts:
            current /= part
            candidates.append(current)

    for candidate in candidates:
        try:
            candidate_stat = os.lstat(candidate)
        except FileNotFoundError:
            break
        except OSError as exc:
            raise PathContainmentError(f"Cannot inspect path component: {candidate}") from exc
        if is_reparse_stat(candidate_stat):
            raise ReparsePointError(f"Reparse point is not permitted: {candidate}")


def _inspect_regular_file_with_identity(
    path: Path,
    root: Path,
    *,
    required: bool = True,
) -> tuple[Path, os.stat_result] | None:
    """Return a safe resolved file and the identity established during inspection.

    Existing components and the file itself are inspected with ``lstat`` before
    any resolving or reading operation can follow the entry.
    """
    lexical_path = Path(os.path.abspath(path))
    lexical_root = Path(os.path.abspath(root))
    if not _is_within(lexical_path, lexical_root):
        raise PathContainmentError(f"File escapes the project root: {path}")
    inspect_existing_components(lexical_path, lexical_root)

    try:
        file_stat = os.lstat(lexical_path)
    except FileNotFoundError:
        if required:
            raise PathContainmentError(
                f"Required project file does not exist: {lexical_path}"
            ) from None
        return None
    except OSError as exc:
        raise PathContainmentError(f"Cannot inspect project file: {lexical_path}") from exc
    if is_reparse_stat(file_stat):
        raise ReparsePointError(f"Project file cannot be a reparse point: {lexical_path}")
    if not stat.S_ISREG(file_stat.st_mode):
        raise PathContainmentError(f"Project file is not a regular file: {lexical_path}")

    try:
        resolved = lexical_path.resolve(strict=True)
    except OSError as exc:
        raise PathContainmentError(f"Cannot resolve project file safely: {lexical_path}") from exc
    if not _is_within(resolved, lexical_root):
        raise PathContainmentError(f"Resolved file escapes the project root: {lexical_path}")
    return resolved, file_stat


def inspect_regular_file(path: Path, root: Path, *, required: bool = True) -> Path | None:
    """Accept only a real, readable-by-metadata, in-root regular file."""
    inspection = _inspect_regular_file_with_identity(path, root, required=required)
    return None if inspection is None else inspection[0]


def _governed_lexical_path(path: str | Path, root: Path) -> Path:
    """Return a contained lexical file path without resolving or reading it."""
    raw = str(path)
    windows_path = PureWindowsPath(raw)
    if windows_path.anchor.startswith("\\\\"):
        raise GovernedFileError("UNC governed-file paths are not permitted.")
    if ".." in PurePath(raw.replace("\\", "/")).parts:
        raise GovernedFileError("Parent traversal is not permitted in a governed-file path.")

    lexical_root = Path(os.path.abspath(root))
    candidate = Path(raw)
    if not candidate.is_absolute():
        candidate = lexical_root / candidate
    lexical_path = Path(os.path.abspath(candidate))
    if not _is_within(lexical_path, lexical_root):
        raise GovernedFileError("Governed-file path escapes the project root.")
    return lexical_path


def _file_identity(stat_result: os.stat_result) -> tuple[int, int, int]:
    """Return the stable filesystem identity fields available to Python."""
    return (stat_result.st_dev, stat_result.st_ino, stat.S_IFMT(stat_result.st_mode))


def _content_identity(stat_result: os.stat_result) -> tuple[int, int, int]:
    """Return metadata used to detect mutation while a file is read."""
    return (stat_result.st_size, stat_result.st_mtime_ns, stat_result.st_ctime_ns)


def _normalize_windows_handle_path(value: str) -> Path:
    """Convert a normalized Windows handle path to a regular DOS or UNC path."""
    if value.startswith("\\\\?\\UNC\\"):
        value = "\\\\" + value[8:]
    elif value.startswith("\\\\?\\"):
        value = value[4:]
    return Path(value)


def _opened_descriptor_path(descriptor: int) -> Path | None:
    """Return the path bound to an open Windows descriptor without reopening it."""
    if os.name != "nt":
        return None

    import ctypes
    import msvcrt
    from ctypes import wintypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    get_final_path_name = kernel32.GetFinalPathNameByHandleW
    get_final_path_name.argtypes = (
        wintypes.HANDLE,
        wintypes.LPWSTR,
        wintypes.DWORD,
        wintypes.DWORD,
    )
    get_final_path_name.restype = wintypes.DWORD
    handle = wintypes.HANDLE(msvcrt.get_osfhandle(descriptor))
    capacity = 32_768
    buffer = ctypes.create_unicode_buffer(capacity)
    length = get_final_path_name(handle, buffer, capacity, 0)
    if length == 0 or length >= capacity:
        raise ctypes.WinError(ctypes.get_last_error())
    return _normalize_windows_handle_path(buffer.value)


def _validate_open_location(descriptor: int, path: Path, root: Path) -> None:
    """Reject an opened Windows handle whose actual target is outside the root."""
    opened_path = _opened_descriptor_path(descriptor)
    if opened_path is not None and not _is_within(opened_path, root):
        raise GovernedFileError(f"Opened governed file escapes the project root: {path}")


def _validate_open_file(
    path: Path,
    expected: os.stat_result,
    opened: os.stat_result,
) -> None:
    """Reject a file whose identity changed between inspection and opening."""
    if is_reparse_stat(opened) or not stat.S_ISREG(opened.st_mode) or opened.st_nlink != 1:
        raise GovernedFileError(f"Governed file is not a unique regular file: {path}")
    if _file_identity(expected) != _file_identity(opened):
        raise GovernedFileError(f"Governed file identity changed during safe read: {path}")


@overload
def safe_read_bytes(path: str | Path, root: Path, *, required: Literal[True] = True) -> bytes: ...


@overload
def safe_read_bytes(path: str | Path, root: Path, *, required: Literal[False]) -> bytes | None: ...


def safe_read_bytes(path: str | Path, root: Path, *, required: bool = True) -> bytes | None:
    """Read a governed file only after containment, reparse, and identity checks."""
    lexical_path = _governed_lexical_path(path, root)
    try:
        inspection = _inspect_regular_file_with_identity(lexical_path, root, required=required)
    except PathContainmentError as exc:
        raise GovernedFileError(f"Unsafe governed file: {lexical_path}") from exc
    if inspection is None:
        return None
    _, inspected_stat = inspection

    descriptor: int | None = None
    read_succeeded = False
    result = b""
    try:
        before = os.lstat(lexical_path)
        _validate_open_file(lexical_path, inspected_stat, before)
        flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
        descriptor = os.open(lexical_path, flags)
        opened = os.fstat(descriptor)
        _validate_open_file(lexical_path, before, opened)
        _validate_open_location(descriptor, lexical_path, root)

        path_after_open = os.lstat(lexical_path)
        if is_reparse_stat(path_after_open):
            raise GovernedFileError(f"Governed file became a reparse point: {lexical_path}")
        _validate_open_file(lexical_path, opened, path_after_open)

        chunks: list[bytes] = []
        while chunk := os.read(descriptor, 1024 * 1024):
            chunks.append(chunk)

        opened_after_read = os.fstat(descriptor)
        path_after_read = os.lstat(lexical_path)
        _validate_open_file(lexical_path, opened, opened_after_read)
        if _content_identity(opened) != _content_identity(opened_after_read):
            raise GovernedFileError(f"Governed file changed while being read: {lexical_path}")
        if is_reparse_stat(path_after_read):
            raise GovernedFileError(f"Governed file became a reparse point: {lexical_path}")
        _validate_open_file(lexical_path, opened, path_after_read)
        result = b"".join(chunks)
        read_succeeded = True
    except GovernedFileError:
        raise
    except OSError as exc:
        raise GovernedFileError(f"Cannot read governed file safely: {lexical_path}") from exc
    finally:
        if descriptor is not None:
            try:
                os.close(descriptor)
            except OSError as exc:
                if read_succeeded:
                    raise GovernedFileError(
                        f"Cannot close governed file safely: {lexical_path}"
                    ) from exc
    return result


@overload
def safe_read_text(
    path: str | Path,
    root: Path,
    *,
    required: Literal[True] = True,
    encoding: str = "utf-8",
) -> str: ...


@overload
def safe_read_text(
    path: str | Path,
    root: Path,
    *,
    required: Literal[False],
    encoding: str = "utf-8",
) -> str | None: ...


def safe_read_text(
    path: str | Path,
    root: Path,
    *,
    required: bool = True,
    encoding: str = "utf-8",
) -> str | None:
    """Read and strictly decode a governed text file without content leakage."""
    payload = (
        safe_read_bytes(path, root) if required else safe_read_bytes(path, root, required=False)
    )
    if payload is None:
        return None
    try:
        return payload.decode(encoding)
    except (LookupError, UnicodeError) as exc:
        lexical_path = _governed_lexical_path(path, root)
        raise GovernedFileError(f"Cannot decode governed text file: {lexical_path}") from exc


def safe_write_new_bytes(path: str | Path, payload: bytes, root: Path) -> Path:
    """Create one new governed file without following links or overwriting content."""
    lexical_path = _governed_lexical_path(path, root)
    parent = lexical_path.parent
    try:
        inspect_existing_components(parent, root)
    except PathContainmentError as exc:
        raise GovernedFileError(f"Unsafe governed output path: {lexical_path}") from exc
    try:
        parent_stat = os.lstat(parent)
    except OSError as exc:
        raise GovernedFileError(f"Cannot inspect governed output directory: {parent}") from exc
    if is_reparse_stat(parent_stat) or not stat.S_ISDIR(parent_stat.st_mode):
        raise GovernedFileError(f"Governed output directory is unsafe: {parent}")

    flags = (
        os.O_WRONLY
        | os.O_CREAT
        | os.O_EXCL
        | getattr(os, "O_BINARY", 0)
        | getattr(os, "O_NOFOLLOW", 0)
    )
    descriptor: int | None = None
    primary_error: BaseException | None = None
    close_error: GovernedFileError | None = None
    created = False
    opened: os.stat_result | None = None
    try:
        descriptor = os.open(lexical_path, flags, 0o600)
        created = True
        opened = os.fstat(descriptor)
        if not stat.S_ISREG(opened.st_mode) or opened.st_nlink != 1 or is_reparse_stat(opened):
            raise GovernedFileError(f"Governed output is not a unique regular file: {lexical_path}")
        _validate_open_location(descriptor, lexical_path, root)
        offset = 0
        while offset < len(payload):
            written = os.write(descriptor, payload[offset:])
            if written <= 0:
                raise GovernedFileError(f"Cannot complete governed output write: {lexical_path}")
            offset += written
        os.fsync(descriptor)
    except FileExistsError:
        raise
    except GovernedFileError as exc:
        primary_error = exc
        raise
    except OSError as exc:
        normalized = GovernedFileError(f"Cannot create governed output file: {lexical_path}")
        primary_error = normalized
        raise normalized from exc
    finally:
        if descriptor is not None:
            try:
                os.close(descriptor)
            except OSError as exc:
                if primary_error is None:
                    close_error = GovernedFileError(
                        f"Cannot close governed output file: {lexical_path}"
                    )
                    close_error.__cause__ = exc
        if (primary_error is not None or close_error is not None) and created:
            try:
                inspect_existing_components(lexical_path, root)
                os.unlink(lexical_path)
            except (OSError, PathContainmentError):
                pass

    if close_error is not None:
        raise close_error

    if opened is None:
        raise GovernedFileError(f"Governed output identity is unavailable: {lexical_path}")
    try:
        after = os.lstat(lexical_path)
    except OSError as exc:
        raise GovernedFileError(f"Cannot revalidate governed output file: {lexical_path}") from exc
    if _file_identity(opened) != _file_identity(after) or is_reparse_stat(after):
        raise GovernedFileError(f"Governed output identity changed after write: {lexical_path}")
    return lexical_path


def _validate_markers(root: Path, markers: Sequence[str]) -> None:
    missing: list[str] = []
    for marker in markers:
        try:
            inspected = inspect_regular_file(root / marker, root, required=False)
        except PathContainmentError as exc:
            raise ProjectRootError(f"Unsafe governed marker {marker}: {exc}") from exc
        if inspected is None:
            missing.append(marker)
    if missing:
        raise ProjectRootError(f"Project root is missing governed markers: {', '.join(missing)}")


def resolve_project_path(
    value: str | Path,
    root: Path,
    *,
    require_exists: bool = False,
) -> Path:
    """Resolve a relative or in-root absolute path without permitting an escape."""
    raw = str(value)
    windows_path = PureWindowsPath(raw)
    if windows_path.anchor.startswith("\\\\"):
        raise PathContainmentError(f"UNC paths are not permitted: {value}")
    if ".." in PurePath(raw.replace("\\", "/")).parts:
        raise PathContainmentError(f"Parent-directory traversal is not permitted: {value}")

    candidate = Path(raw)
    if not candidate.is_absolute():
        candidate = root / candidate
    candidate = Path(os.path.abspath(candidate))
    if not _is_within(candidate, root):
        raise PathContainmentError(f"Path escapes the project root: {value}")

    inspect_existing_components(candidate, root)
    resolved = candidate.resolve(strict=False)
    if not _is_within(resolved, root):
        raise PathContainmentError(f"Resolved path escapes the project root: {value}")
    if require_exists and not resolved.exists():
        raise PathContainmentError(f"Required project path does not exist: {resolved}")
    return resolved


def validate_project_root(
    candidate: Path,
    *,
    expected_root: Path | None = None,
    markers: Sequence[str] = GOVERNED_MARKERS,
) -> Path:
    """Validate a root using direct marker checks and no directory enumeration."""
    lexical = Path(os.path.abspath(candidate))
    try:
        inspect_existing_components(lexical, lexical)
        root_stat = os.lstat(lexical)
    except (OSError, PathContainmentError) as exc:
        raise ProjectRootError(f"Cannot inspect project root safely: {lexical}") from exc
    if is_reparse_stat(root_stat) or not stat.S_ISDIR(root_stat.st_mode):
        raise ProjectRootError(f"Project root is not a real directory: {lexical}")
    try:
        resolved = lexical.resolve(strict=True)
    except OSError as exc:
        raise ProjectRootError(f"Cannot resolve project root safely: {lexical}") from exc
    if expected_root is not None and _canonical(resolved) != _canonical(expected_root):
        raise ProjectRootError(f"Project root mismatch: expected {expected_root}; found {resolved}")
    _validate_markers(resolved, markers)
    return resolved


def find_project_root(
    start: Path,
    *,
    boundary: Path,
    markers: Sequence[str] = GOVERNED_MARKERS,
) -> Path:
    """Generic bounded discovery helper intended for isolated test roots."""
    boundary_root = Path(os.path.abspath(boundary))
    current = Path(os.path.abspath(start))
    try:
        start_stat = os.lstat(current)
    except FileNotFoundError:
        pass
    except OSError as exc:
        raise ProjectRootError("Discovery start cannot be inspected safely.") from exc
    else:
        if is_reparse_stat(start_stat):
            raise ProjectRootError("Discovery start cannot be a reparse point.")
        if stat.S_ISREG(start_stat.st_mode):
            current = current.parent
    if not _is_within(current, boundary_root):
        raise ProjectRootError("Discovery start is outside its explicit boundary.")

    while True:
        marker_results: list[Path | None] = []
        for marker in markers:
            try:
                marker_results.append(
                    inspect_regular_file(current / marker, current, required=False)
                )
            except PathContainmentError as exc:
                raise ProjectRootError(f"Unsafe governed marker {marker}: {exc}") from exc
        if all(result is not None for result in marker_results):
            return validate_project_root(current, markers=markers)
        if _canonical(current) == _canonical(boundary_root):
            break
        current = current.parent
    raise ProjectRootError("No governed project root was found inside the explicit boundary.")


def discover_project_root(start: Path | None = None) -> Path:
    """Discover only the permanent MRIE root and fail closed otherwise."""
    candidate_start = Path.cwd() if start is None else Path(start)
    if not _is_within(candidate_start, AUTHORIZED_ROOT):
        raise ProjectRootError("Discovery start is outside the authorized MRIE root.")
    return validate_project_root(AUTHORIZED_ROOT, expected_root=AUTHORIZED_ROOT)
