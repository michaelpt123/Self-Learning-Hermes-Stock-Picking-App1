"""Fail-closed project-root discovery and path containment."""

from __future__ import annotations

import os
import stat
from collections.abc import Sequence
from pathlib import Path, PurePath, PureWindowsPath
from typing import Final

from mrie.errors import PathContainmentError, ProjectRootError, ReparsePointError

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


def inspect_regular_file(path: Path, root: Path, *, required: bool = True) -> Path | None:
    """Accept only a real, readable-by-metadata, in-root regular file.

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
    return resolved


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
