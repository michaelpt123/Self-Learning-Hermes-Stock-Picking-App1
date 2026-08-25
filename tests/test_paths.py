"""Fail-closed root discovery and path-containment tests."""

from __future__ import annotations

import os
import stat
from pathlib import Path
from types import SimpleNamespace

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from mrie.errors import PathContainmentError, ProjectRootError, ReparsePointError
from mrie.paths import (
    AUTHORIZED_ROOT,
    discover_project_root,
    find_project_root,
    inspect_existing_components,
    inspect_regular_file,
    resolve_project_path,
    validate_project_root,
)
from tests.support import (
    create_governed_root,
    skip_windows_symlink_privilege_error,
)


def test_root_discovery_success(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    nested = root / "src/mrie"
    nested.mkdir(parents=True)
    assert find_project_root(nested, boundary=root) == root


def test_root_discovery_missing_markers(tmp_path: Path) -> None:
    root = tmp_path / "project"
    root.mkdir()
    with pytest.raises(ProjectRootError, match="No governed project root"):
        find_project_root(root, boundary=root)


def test_root_discovery_rejects_start_outside_boundary(tmp_path: Path) -> None:
    boundary = tmp_path / "boundary"
    outside = tmp_path / "outside"
    boundary.mkdir()
    outside.mkdir()
    with pytest.raises(ProjectRootError, match="outside"):
        find_project_root(outside, boundary=boundary)


def test_production_expected_root_validation(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    with pytest.raises(ProjectRootError, match="mismatch"):
        validate_project_root(root, expected_root=AUTHORIZED_ROOT)


def test_normal_governed_markers_are_real_files(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    assert validate_project_root(root) == root


def test_simulated_marker_reparse_fails_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    marker = root / "AGENTS.md"
    original_lstat = os.lstat

    def fake_lstat(path: os.PathLike[str] | str) -> os.stat_result | SimpleNamespace:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(marker)):
            return SimpleNamespace(
                st_mode=stat.S_IFREG,
                st_file_attributes=getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400),
            )
        return original_lstat(path)

    monkeypatch.setattr(os, "lstat", fake_lstat)
    with pytest.raises(ProjectRootError, match=r"Unsafe governed marker AGENTS\.md"):
        validate_project_root(root)


def test_real_linked_marker_fails_when_supported(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    external_marker = tmp_path / "external-marker.md"
    external_marker.write_text("external content must not be accepted\n", encoding="utf-8")
    marker = root / "AGENTS.md"
    marker.unlink()
    try:
        marker.symlink_to(external_marker)
    except OSError as exc:
        skip_windows_symlink_privilege_error(exc, kind="file")
    with pytest.raises(ProjectRootError, match=r"Unsafe governed marker AGENTS\.md"):
        validate_project_root(root)


def test_marker_resolution_outside_root_fails_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    marker = root / "AGENTS.md"
    outside = tmp_path / "outside-marker.md"
    outside.write_text("external\n", encoding="utf-8")
    original_resolve = Path.resolve

    def fake_resolve(path: Path, strict: bool = False) -> Path:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(marker)):
            return outside
        return original_resolve(path, strict=strict)

    monkeypatch.setattr(Path, "resolve", fake_resolve)
    with pytest.raises(ProjectRootError, match="Resolved file escapes"):
        validate_project_root(root)


def test_marker_inspection_error_fails_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    marker = root / "pyproject.toml"
    original_lstat = os.lstat

    def fail_marker_lstat(path: os.PathLike[str] | str) -> os.stat_result:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(marker)):
            raise PermissionError("synthetic marker denial")
        return original_lstat(path)

    monkeypatch.setattr(os, "lstat", fail_marker_lstat)
    with pytest.raises(ProjectRootError, match=r"Unsafe governed marker pyproject\.toml"):
        validate_project_root(root)


def test_production_discovery_rejects_external_start(tmp_path: Path) -> None:
    with pytest.raises(ProjectRootError, match="outside"):
        discover_project_root(tmp_path)


def test_regular_file_inspection_fails_closed_for_missing_directory_and_external(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    missing = root / "missing.txt"
    assert inspect_regular_file(missing, root, required=False) is None
    with pytest.raises(PathContainmentError, match="does not exist"):
        inspect_regular_file(missing, root)
    directory = root / "not-a-file"
    directory.mkdir()
    with pytest.raises(PathContainmentError, match="not a regular file"):
        inspect_regular_file(directory, root)
    outside = tmp_path / "outside.txt"
    outside.write_text("outside\n", encoding="utf-8")
    with pytest.raises(PathContainmentError, match="escapes"):
        inspect_regular_file(outside, root)


def test_regular_file_resolution_error_fails_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed_file = root / "safe.txt"
    governed_file.write_text("safe\n", encoding="utf-8")
    original_resolve = Path.resolve

    def fail_file_resolve(path: Path, strict: bool = False) -> Path:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(
            os.path.abspath(governed_file)
        ):
            raise OSError("synthetic resolution failure")
        return original_resolve(path, strict=strict)

    monkeypatch.setattr(Path, "resolve", fail_file_resolve)
    with pytest.raises(PathContainmentError, match="Cannot resolve project file safely"):
        inspect_regular_file(governed_file, root)


def test_required_project_path_must_exist(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    with pytest.raises(PathContainmentError, match="Required project path does not exist"):
        resolve_project_path("missing", root, require_exists=True)


def test_project_root_must_be_real_directory(tmp_path: Path) -> None:
    candidate = tmp_path / "not-a-directory"
    candidate.write_text("file\n", encoding="utf-8")
    with pytest.raises(ProjectRootError, match="not a real directory"):
        validate_project_root(candidate, markers=())


def test_project_root_inspection_and_resolution_errors_fail_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    original_lstat = os.lstat

    def fail_root_lstat(path: os.PathLike[str] | str) -> os.stat_result:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(root)):
            raise PermissionError("synthetic root denial")
        return original_lstat(path)

    monkeypatch.setattr(os, "lstat", fail_root_lstat)
    with pytest.raises(ProjectRootError, match="Cannot inspect project root safely"):
        validate_project_root(root)
    monkeypatch.setattr(os, "lstat", original_lstat)

    original_resolve = Path.resolve

    def fail_root_resolve(path: Path, strict: bool = False) -> Path:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(root)):
            raise OSError("synthetic root resolution failure")
        return original_resolve(path, strict=strict)

    monkeypatch.setattr(Path, "resolve", fail_root_resolve)
    with pytest.raises(ProjectRootError, match="Cannot resolve project root safely"):
        validate_project_root(root)


def test_discovery_accepts_regular_file_start(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    assert find_project_root(root / "AGENTS.md", boundary=root) == root


def test_discovery_reparse_and_inspection_errors_fail_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    start = root / "nested"
    start.mkdir()
    original_lstat = os.lstat

    def reparse_start(path: os.PathLike[str] | str) -> os.stat_result | SimpleNamespace:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(start)):
            return SimpleNamespace(
                st_mode=stat.S_IFDIR,
                st_file_attributes=getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400),
            )
        return original_lstat(path)

    monkeypatch.setattr(os, "lstat", reparse_start)
    with pytest.raises(ProjectRootError, match="Discovery start cannot be a reparse point"):
        find_project_root(start, boundary=root)

    def inaccessible_start(path: os.PathLike[str] | str) -> os.stat_result:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(start)):
            raise PermissionError("synthetic discovery denial")
        return original_lstat(path)

    monkeypatch.setattr(os, "lstat", inaccessible_start)
    with pytest.raises(ProjectRootError, match="Discovery start cannot be inspected safely"):
        find_project_root(start, boundary=root)


def test_valid_in_root_relative_and_absolute_paths(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    expected = root / "data/raw"
    assert resolve_project_path("data/raw", root) == expected
    assert resolve_project_path(expected, root) == expected


@given(depth=st.integers(min_value=1, max_value=5))
@settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_parent_traversal_is_always_rejected(tmp_path: Path, depth: int) -> None:
    root = create_governed_root(tmp_path / "project")
    value = "/".join([".."] * depth + ["escape"])
    with pytest.raises(PathContainmentError, match="traversal"):
        resolve_project_path(value, root)


def test_absolute_external_and_drive_aware_paths_are_rejected(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    with pytest.raises(PathContainmentError, match="escapes"):
        resolve_project_path(tmp_path / "outside", root)
    with pytest.raises(PathContainmentError, match="escapes"):
        resolve_project_path(Path(r"Z:\outside"), root)


def test_unc_path_is_rejected(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    with pytest.raises(PathContainmentError, match="UNC"):
        resolve_project_path(r"\\server\share\outside", root)


@pytest.mark.skipif(os.name != "nt", reason="Windows containment policy")
def test_windows_containment_is_case_insensitive(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    mixed_case = Path(str(root).swapcase()) / "data"
    assert resolve_project_path(mixed_case, root) == root / "data"


def test_resolved_escape_is_rejected(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = create_governed_root(tmp_path / "project")
    original_resolve = Path.resolve

    def fake_resolve(path: Path, strict: bool = False) -> Path:
        if path.name == "escape":
            return tmp_path / "outside"
        return original_resolve(path, strict=strict)

    monkeypatch.setattr(Path, "resolve", fake_resolve)
    with pytest.raises(PathContainmentError, match="Resolved path escapes"):
        resolve_project_path("escape", root)


def test_non_skipped_reparse_detection(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = create_governed_root(tmp_path / "project")
    target = root / "linked"
    target.mkdir()
    original_lstat = os.lstat

    def fake_lstat(path: os.PathLike[str] | str) -> os.stat_result | SimpleNamespace:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(target)):
            return SimpleNamespace(
                st_mode=stat.S_IFDIR,
                st_file_attributes=getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400),
            )
        return original_lstat(path)

    monkeypatch.setattr(os, "lstat", fake_lstat)
    with pytest.raises(ReparsePointError, match="Reparse point"):
        inspect_existing_components(target, root)


def test_real_symlink_escape_is_rejected_when_supported(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    outside = tmp_path / "outside"
    outside.mkdir()
    link = root / "link"
    try:
        link.symlink_to(outside, target_is_directory=True)
    except OSError as exc:
        skip_windows_symlink_privilege_error(exc, kind="directory")
    with pytest.raises(ReparsePointError):
        resolve_project_path(link / "file.txt", root)


def test_unexpected_symlink_creation_error_is_not_skipped() -> None:
    unexpected = OSError("synthetic non-privilege failure")
    with pytest.raises(OSError, match="synthetic non-privilege failure") as exc_info:
        skip_windows_symlink_privilege_error(unexpected, kind="file")
    assert exc_info.value is unexpected
