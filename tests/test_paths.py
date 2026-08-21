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
    resolve_project_path,
    validate_project_root,
)
from tests.support import create_governed_root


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


def test_production_discovery_rejects_external_start(tmp_path: Path) -> None:
    with pytest.raises(ProjectRootError, match="outside"):
        discover_project_root(tmp_path)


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
    except OSError:
        pytest.skip("Creating a Windows symlink is not available to this user.")
    with pytest.raises(ReparsePointError):
        resolve_project_path(link / "file.txt", root)
