"""Fail-closed root discovery and path-containment tests."""

from __future__ import annotations

import os
import stat
from collections.abc import Callable, Collection, Iterator
from contextlib import AbstractContextManager, nullcontext
from pathlib import Path
from types import SimpleNamespace
from typing import cast

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

import mrie.paths as path_module
from mrie.errors import GovernedFileError, PathContainmentError, ProjectRootError, ReparsePointError
from mrie.paths import (
    AUTHORIZED_ROOT,
    discover_project_root,
    find_project_root,
    hold_governed_directory_inventory,
    inspect_existing_components,
    inspect_regular_file,
    resolve_project_path,
    resolve_project_path_lexically,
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


def test_lexical_project_path_does_not_require_existing_leaf(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    expected = root / "data/raw/yahoo"
    assert resolve_project_path_lexically("data/raw/yahoo", root) == expected


def test_recursive_inventory_never_inspects_excluded_relative_subtrees(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    raw = root / "data/raw"
    private = root / "data/private"
    silver = root / "data/silver"
    (raw / "yahoo").mkdir(parents=True)
    private.mkdir(parents=True)
    silver.mkdir(parents=True)
    (raw / "yahoo/evidence.json").write_text("protected", encoding="utf-8")
    (private / "context.json").write_text("protected", encoding="utf-8")
    permitted = silver / "visible.txt"
    permitted.write_text("visible", encoding="utf-8")
    real_listdir = os.listdir
    real_lstat = os.lstat
    real_stat = os.stat
    real_scandir = os.scandir
    protected = {
        os.path.normcase(os.path.abspath(raw)),
        os.path.normcase(os.path.abspath(private)),
    }

    def is_protected(path: str | os.PathLike[str]) -> bool:
        normalized = os.path.normcase(os.path.abspath(path))
        return normalized in protected or any(
            normalized.startswith(boundary + os.sep) for boundary in protected
        )

    def guarded_listdir(path: os.PathLike[str] | str) -> list[str]:
        if is_protected(path):
            raise AssertionError(f"excluded subtree was opened: {path}")
        return real_listdir(path)

    def guarded_lstat(path: str | os.PathLike[str]) -> os.stat_result:
        if is_protected(path):
            raise AssertionError(f"excluded subtree was lstat-ed: {path}")
        return real_lstat(path)

    def guarded_stat(
        path: str | os.PathLike[str],
        *,
        dir_fd: int | None = None,
        follow_symlinks: bool = True,
    ) -> os.stat_result:
        if is_protected(path):
            raise AssertionError(f"excluded subtree was stat-ed: {path}")
        return real_stat(path, dir_fd=dir_fd, follow_symlinks=follow_symlinks)

    def guarded_scandir(
        path: str | os.PathLike[str] = ".",
    ) -> Iterator[os.DirEntry[str]]:
        if is_protected(path):
            raise AssertionError(f"excluded subtree was scanned: {path}")
        return real_scandir(path)

    monkeypatch.setattr(os, "listdir", guarded_listdir)
    monkeypatch.setattr(os, "lstat", guarded_lstat)
    monkeypatch.setattr(os, "stat", guarded_stat)
    monkeypatch.setattr(os, "scandir", guarded_scandir)
    with hold_governed_directory_inventory(
        root,
        root,
        recursive=True,
        skip_relative_directory_paths=("data/raw", "data/private"),
    ) as entries:
        paths = {entry.path for entry in entries}
    assert permitted in paths
    assert raw not in paths
    assert private not in paths
    assert raw / "yahoo" not in paths
    assert private / "context.json" not in paths


def test_recursive_inventory_with_opaque_exclusions_detects_nonexcluded_addition(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    (root / "data/raw").mkdir(parents=True)
    (root / "data/private").mkdir(parents=True)

    with (
        pytest.raises(GovernedFileError, match="inventory changed"),
        hold_governed_directory_inventory(
            root,
            root,
            recursive=True,
            skip_relative_directory_paths=("data/raw", "data/private"),
        ),
    ):
        (root / "unexpected-nonprotected.txt").write_text("late", encoding="utf-8")


def test_recursive_inventory_rejects_invalid_excluded_path(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    with (
        pytest.raises(GovernedFileError, match="excluded path"),
        hold_governed_directory_inventory(
            root,
            root,
            recursive=True,
            skip_relative_directory_paths=("../outside",),
        ),
    ):
        pass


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


class _FakeRetainedHandle:
    """Minimal owned-handle double that never reaches a native OS handle."""

    def __init__(
        self,
        *close_failures: BaseException | None,
        value: int = 101,
        invoke_callback: bool = True,
    ) -> None:
        self.value: int | None = value
        self.close_failures = list(close_failures)
        self.close_calls = 0
        self.invoke_callback = invoke_callback

    def close(self, *, closed_callback: Callable[[], None] | None = None) -> None:
        self.close_calls += 1
        failure = self.close_failures.pop(0) if self.close_failures else None
        if failure is not None:
            raise failure
        self.value = None
        if closed_callback is not None and self.invoke_callback:
            closed_callback()


class _OsProxy:
    """Override only paths.py's platform branch while delegating real file calls."""

    def __init__(self, name: str) -> None:
        self.name = name

    def __getattr__(self, name: str) -> object:
        return getattr(os, name)


def test_component_inspection_rejects_escape_before_metadata_access(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    outside = tmp_path / "outside" / "untrusted.txt"
    inspected: list[Path] = []

    def forbidden_lstat(path: os.PathLike[str] | str) -> os.stat_result:
        inspected.append(Path(path))
        raise AssertionError("an external path reached metadata inspection")

    monkeypatch.setattr(os, "lstat", forbidden_lstat)
    with pytest.raises(PathContainmentError, match="escapes the project root"):
        inspect_existing_components(outside, root)
    assert inspected == []


@pytest.mark.parametrize(
    ("failure_kind", "expected_error", "message"),
    [
        ("metadata", PathContainmentError, "Cannot inspect project file"),
        ("reparse", ReparsePointError, "cannot be a reparse point"),
    ],
)
def test_regular_file_rechecks_identity_after_component_walk(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    failure_kind: str,
    expected_error: type[Exception],
    message: str,
) -> None:
    root = create_governed_root(tmp_path / failure_kind / "project")
    governed = root / "governed.txt"
    governed.write_bytes(b"content must not be trusted after a metadata race")
    real_lstat = os.lstat
    target_calls = 0

    def changed_second_lstat(path: os.PathLike[str] | str) -> os.stat_result | SimpleNamespace:
        nonlocal target_calls
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(governed)):
            target_calls += 1
            if target_calls == 2:
                if failure_kind == "metadata":
                    raise PermissionError("synthetic post-walk metadata denial")
                return SimpleNamespace(
                    st_mode=stat.S_IFLNK,
                    st_file_attributes=getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400),
                )
        return real_lstat(path)

    monkeypatch.setattr(os, "lstat", changed_second_lstat)
    with pytest.raises(expected_error, match=message):
        inspect_regular_file(governed, root)
    assert target_calls == 2


def test_non_windows_retained_handle_queries_and_read_guard_are_explicit_noops(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "AGENTS.md"
    expected = os.lstat(governed)
    monkeypatch.setattr(path_module, "os", _OsProxy("posix"))

    assert path_module._opened_windows_handle_path(101) is None
    assert path_module._opened_descriptor_path(202) is None
    body_reached = False
    with path_module._hold_windows_safe_read_guard(governed, expected, root):
        body_reached = True
    assert body_reached is True


@pytest.mark.parametrize("arming_fails", [False, True])
def test_created_handle_close_reports_unacknowledged_native_close(
    monkeypatch: pytest.MonkeyPatch,
    arming_fails: bool,
) -> None:
    owner = path_module._OwnedCreatedFileHandle(303)
    owner._cleanup_armed = not arming_fails
    arming_error = GovernedFileError("synthetic cleanup arming failure")
    close_error = OSError("synthetic native close failure")

    monkeypatch.setattr(
        path_module,
        "_arm_windows_handle_cleanup",
        lambda _handle: arming_error,
    )

    def fail_close(
        _handle: int,
        *,
        closed_callback: Callable[[], None] | None = None,
    ) -> None:
        del closed_callback
        raise close_error

    monkeypatch.setattr(path_module, "_close_windows_handle", fail_close)
    expected = arming_error if arming_fails else close_error
    with pytest.raises(type(expected)) as exc_info:
        owner.close()
    assert exc_info.value is expected
    if arming_fails:
        assert any("also failed to close" in note for note in exc_info.value.__notes__)
    owner.discard()


@pytest.mark.parametrize("primary_interrupts", [True, False])
def test_cleanup_arming_preserves_baseexception_precedence(
    monkeypatch: pytest.MonkeyPatch,
    primary_interrupts: bool,
) -> None:
    primary: BaseException = (
        KeyboardInterrupt("synthetic primary interruption")
        if primary_interrupts
        else OSError("synthetic primary failure")
    )
    fallback: BaseException = (
        OSError("synthetic fallback failure")
        if primary_interrupts
        else KeyboardInterrupt("synthetic fallback interruption")
    )

    def fail_primary(_handle: int, *, enabled: bool) -> None:
        assert enabled is True
        raise primary

    def fail_fallback(_handle: int) -> None:
        raise fallback

    monkeypatch.setattr(path_module, "_set_windows_handle_delete_on_close", fail_primary)
    monkeypatch.setattr(path_module, "_set_windows_handle_delete_on_close_fallback", fail_fallback)
    expected = primary if primary_interrupts else fallback
    with pytest.raises(type(expected)) as exc_info:
        path_module._arm_windows_handle_cleanup(404)
    assert exc_info.value is expected
    assert any("Cannot establish cleanup" in note for note in exc_info.value.__notes__)


def _handle_information(
    *,
    file_index: int = 17,
    file_size: int = 7,
) -> path_module._WindowsHandleInformation:
    return path_module._WindowsHandleInformation(
        attributes=0,
        volume_serial_number=11,
        file_index=file_index,
        file_size=file_size,
        number_of_links=1,
    )


def test_captured_file_guard_rejects_defensive_post_hash_identity_mismatch(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "held.bin"
    payload = b"retained bytes"
    governed.write_bytes(payload)
    entry = path_module.GovernedDirectoryEntry(
        name=governed.name,
        path=governed,
        stat_result=os.lstat(governed),
    )
    owner = path_module._OwnedWindowsHandle(505)
    observations = iter(
        [
            _handle_information(file_size=len(payload)),
            _handle_information(file_index=18, file_size=len(payload)),
        ]
    )
    monkeypatch.setattr(
        path_module,
        "_validate_windows_output_handle",
        lambda *_args, **_kwargs: next(observations),
    )
    monkeypatch.setattr(
        path_module,
        "_hash_windows_file_handle",
        lambda _handle: ("A" * 64, len(payload)),
    )

    try:
        with pytest.raises(GovernedFileError, match="identity changed while being held"):
            path_module._capture_governed_file_guard(entry, owner, root)
    finally:
        owner.discard()


def test_retained_file_guard_rejects_defensive_final_identity_mismatch(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "held.bin"
    payload = b"retained bytes"
    governed.write_bytes(payload)
    expected_stat = os.lstat(governed)
    owner = path_module._OwnedWindowsHandle(606)
    expected_information = _handle_information(file_size=len(payload))
    observations = iter(
        [
            expected_information,
            _handle_information(file_index=19, file_size=len(payload)),
        ]
    )
    guard = path_module._GovernedFileGuard(
        path=governed,
        stat_result=expected_stat,
        handle=owner,
        windows_identity=path_module._windows_handle_identity(expected_information),
        content_sha256="B" * 64,
        byte_count=len(payload),
    )
    monkeypatch.setattr(
        path_module,
        "_validate_windows_output_handle",
        lambda *_args, **_kwargs: next(observations),
    )
    monkeypatch.setattr(
        path_module,
        "_hash_windows_file_handle",
        lambda _handle: ("B" * 64, len(payload)),
    )

    try:
        with pytest.raises(GovernedFileError, match="identity changed while being held"):
            path_module._revalidate_governed_file_guards([guard], root)
    finally:
        owner.discard()


@pytest.mark.parametrize("close_interrupts", [False, True])
def test_failed_output_cleanup_never_masks_missing_identity(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    close_interrupts: bool,
) -> None:
    root = create_governed_root(tmp_path / str(close_interrupts) / "project")
    output = root / "untrusted-residue.bin"
    output.write_bytes(b"must remain when identity is unavailable")
    close_failure: BaseException = (
        KeyboardInterrupt("synthetic close interruption")
        if close_interrupts
        else OSError("synthetic close failure")
    )
    owner = _FakeRetainedHandle(close_failure)
    monkeypatch.setattr(
        path_module,
        "_open_windows_file_for_delete",
        lambda _path: cast(path_module._OwnedWindowsHandle, owner),
    )

    failure = path_module._cleanup_failed_created_path(output, None, root)
    if close_interrupts:
        assert failure is close_failure
        assert any("identity is unavailable" in note for note in failure.__notes__)
        assert any("Handle-bound cleanup failed" in note for note in failure.__notes__)
    else:
        assert isinstance(failure, GovernedFileError)
        assert "identity is unavailable" in str(failure)
        assert any("also failed to close" in note for note in failure.__notes__)
    assert owner.close_calls == 1
    assert output.read_bytes() == b"must remain when identity is unavailable"


def test_failed_output_cleanup_surfaces_recovered_cleanup_arming_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "residue.bin"
    output.write_bytes(b"synthetic residue")
    owner = _FakeRetainedHandle()
    recovered = GovernedFileError("primary cleanup mechanism failed before fallback")
    monkeypatch.setattr(
        path_module,
        "_open_windows_file_for_delete",
        lambda _path: cast(path_module._OwnedWindowsHandle, owner),
    )
    monkeypatch.setattr(
        path_module,
        "_validate_windows_output_handle",
        lambda *_args, **_kwargs: _handle_information(file_size=output.stat().st_size),
    )
    monkeypatch.setattr(path_module, "_arm_windows_handle_cleanup", lambda _handle: recovered)

    failure = path_module._cleanup_failed_created_path(output, (11, 17), root)
    assert failure is recovered
    assert owner.close_calls == 1
    assert owner.value is None


def test_failed_output_cleanup_surfaces_close_only_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "residue.bin"
    output.write_bytes(b"synthetic residue")
    close_failure = OSError("synthetic cleanup-handle close failure")
    owner = _FakeRetainedHandle(close_failure)
    monkeypatch.setattr(
        path_module,
        "_open_windows_file_for_delete",
        lambda _path: cast(path_module._OwnedWindowsHandle, owner),
    )
    monkeypatch.setattr(
        path_module,
        "_validate_windows_output_handle",
        lambda *_args, **_kwargs: _handle_information(file_size=output.stat().st_size),
    )
    monkeypatch.setattr(path_module, "_arm_windows_handle_cleanup", lambda _handle: None)

    failure = path_module._cleanup_failed_created_path(output, (11, 17), root)
    assert isinstance(failure, GovernedFileError)
    assert failure.__cause__ is close_failure
    assert owner.close_calls == 1


@pytest.mark.skipif(os.name != "nt", reason="Windows-only absent-residue cleanup contract")
def test_failed_output_cleanup_is_idempotent_when_residue_is_already_absent(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    missing = root / "already-absent.bin"

    assert path_module._cleanup_failed_created_path(missing, (11, 17), root) is None
    assert not missing.exists()


def test_failed_output_cleanup_normalizes_handle_acquisition_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "unavailable-residue.bin"
    acquisition_failure = OSError("synthetic cleanup-handle acquisition failure")

    def fail_open(_path: Path) -> path_module._OwnedWindowsHandle | None:
        raise acquisition_failure

    monkeypatch.setattr(path_module, "_open_windows_file_for_delete", fail_open)
    failure = path_module._cleanup_failed_created_path(output, (11, 17), root)

    assert isinstance(failure, GovernedFileError)
    assert failure.__cause__ is acquisition_failure
    assert "Cannot clean failed governed output safely" in str(failure)


@pytest.mark.parametrize(
    (
        "hold_regular_files",
        "revalidate_on_exit",
        "skipped_directories",
        "skipped_files",
        "message",
    ),
    [
        (1, True, (), (), "file-retention mode"),
        (False, 1, (), (), "revalidation mode"),
        (False, True, (None,), (), "excluded path"),
        (False, True, (), (None,), "excluded file path"),
        (False, True, (), ("../escape",), "excluded file path"),
    ],
)
def test_inventory_rejects_ambiguous_modes_and_exclusions_before_opening(
    tmp_path: Path,
    hold_regular_files: object,
    revalidate_on_exit: object,
    skipped_directories: tuple[object, ...],
    skipped_files: tuple[object, ...],
    message: str,
) -> None:
    root = create_governed_root(tmp_path / message.replace(" ", "-") / "project")
    with (
        pytest.raises(GovernedFileError, match=message),
        hold_governed_directory_inventory(
            root,
            root,
            hold_regular_files=cast(bool, hold_regular_files),
            revalidate_on_exit=cast(bool, revalidate_on_exit),
            skip_relative_directory_paths=cast(tuple[str, ...], skipped_directories),
            skip_relative_file_paths=cast(tuple[str, ...], skipped_files),
        ),
    ):
        pytest.fail("invalid inventory policy reached its guarded body")


def test_inventory_rejects_directory_identity_change_before_descent(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    namespace = root / "namespace"
    child = namespace / "child"
    child.mkdir(parents=True)
    real_lstat = os.lstat
    child_calls = 0

    def changed_child_lstat(path: os.PathLike[str] | str) -> os.stat_result | SimpleNamespace:
        nonlocal child_calls
        observed = real_lstat(path)
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(child)):
            child_calls += 1
            if child_calls == 2:
                return SimpleNamespace(
                    st_dev=observed.st_dev,
                    st_ino=observed.st_ino + 1,
                    st_mode=observed.st_mode,
                    st_file_attributes=getattr(observed, "st_file_attributes", 0),
                )
        return observed

    monkeypatch.setattr(
        path_module, "_hold_governed_directory_chain", lambda *_a, **_k: nullcontext()
    )
    monkeypatch.setattr(path_module, "_open_windows_directory_handle", lambda _path: 707)
    monkeypatch.setattr(path_module, "_validate_windows_directory_handle", lambda *_args: None)
    monkeypatch.setattr(path_module, "_release_windows_handles", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(os, "lstat", changed_child_lstat)

    with (
        pytest.raises(GovernedFileError, match="directory entry changed while being held"),
        hold_governed_directory_inventory(namespace, root, recursive=True),
    ):
        pytest.fail("changed directory identity reached the inventory body")
    assert child_calls == 2


def test_inventory_opaque_path_has_a_second_barrier_against_handle_opening(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    namespace = root / "namespace"
    opaque = namespace / "opaque"
    opaque.mkdir(parents=True)
    opaque_entry = path_module.GovernedDirectoryEntry(
        name=opaque.name,
        path=opaque,
        stat_result=os.lstat(opaque),
    )
    opened: list[Path] = []

    def synthetic_inventory(
        _path: Path,
        *,
        excluded_child_names: Collection[str] = (),
    ) -> path_module._GovernedDirectoryInventory:
        return path_module._GovernedDirectoryInventory(
            names=(opaque.name,),
            entries=(opaque_entry,),
            excluded_child_names=frozenset(name.casefold() for name in excluded_child_names),
        )

    def forbidden_open(path: Path) -> int:
        opened.append(path)
        raise AssertionError("opaque directory reached retained-handle opening")

    monkeypatch.setattr(
        path_module, "_hold_governed_directory_chain", lambda *_a, **_k: nullcontext()
    )
    monkeypatch.setattr(path_module, "_read_directory_inventory", synthetic_inventory)
    monkeypatch.setattr(path_module, "_open_windows_directory_handle", forbidden_open)
    monkeypatch.setattr(path_module, "_open_windows_file_guard", forbidden_open)
    monkeypatch.setattr(path_module, "_release_windows_handles", lambda *_args, **_kwargs: None)

    with hold_governed_directory_inventory(
        namespace,
        root,
        recursive=True,
        skip_relative_directory_paths=("opaque",),
    ) as entries:
        assert entries == (opaque_entry,)
    assert opened == []


@pytest.mark.parametrize("body_fails", [False, True])
def test_inventory_preserves_body_failure_when_exit_revalidation_also_fails(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    body_fails: bool,
) -> None:
    root = create_governed_root(tmp_path / str(body_fails) / "project")
    namespace = root / "empty"
    namespace.mkdir()
    revalidation_error = OSError("synthetic inventory revalidation failure")
    monkeypatch.setattr(
        path_module, "_hold_governed_directory_chain", lambda *_a, **_k: nullcontext()
    )

    def fail_revalidation(
        _inventories: dict[Path, path_module._GovernedDirectoryInventory],
    ) -> None:
        raise revalidation_error

    monkeypatch.setattr(path_module, "_revalidate_directory_inventories", fail_revalidation)
    if body_fails:
        body_error = RuntimeError("synthetic inventory body failure")
        with (
            pytest.raises(RuntimeError) as exc_info,
            hold_governed_directory_inventory(namespace, root),
        ):
            raise body_error
        assert exc_info.value is body_error
        assert any(
            "Cannot revalidate governed directory inventory" in note
            for note in body_error.__notes__
        )
    else:
        with (
            pytest.raises(GovernedFileError, match="Cannot revalidate") as governed_exc_info,
            hold_governed_directory_inventory(namespace, root),
        ):
            pass
        assert governed_exc_info.value.__cause__ is revalidation_error


def test_directory_chain_rejects_post_normalization_containment_mismatch(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    outside = tmp_path / "outside"
    monkeypatch.setattr(path_module, "os", _OsProxy("nt"))
    monkeypatch.setattr(path_module, "_governed_lexical_path", lambda *_args: outside)

    with (
        pytest.raises(GovernedFileError, match="escapes the project root") as exc_info,
        path_module._hold_governed_directory_chain(root, root, create=False),
    ):
        pytest.fail("post-normalization containment mismatch reached guarded body")
    assert isinstance(exc_info.value.__cause__, ValueError)


def test_retained_read_guard_rejects_size_mismatch_before_body(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.bin"
    governed.write_bytes(b"retained")
    expected = os.lstat(governed)
    monkeypatch.setattr(path_module, "os", _OsProxy("nt"))
    owner = _FakeRetainedHandle()
    monkeypatch.setattr(
        path_module,
        "_open_windows_file_guard",
        lambda _path: cast(path_module._OwnedWindowsHandle, owner),
    )
    monkeypatch.setattr(
        path_module,
        "_validate_windows_output_handle",
        lambda *_args, **_kwargs: _handle_information(file_size=expected.st_size + 1),
    )
    monkeypatch.setattr(path_module, "_release_windows_handles", lambda *_args, **_kwargs: None)

    with (
        pytest.raises(GovernedFileError, match="size changed before safe read"),
        path_module._hold_windows_safe_read_guard(governed, expected, root),
    ):
        pytest.fail("mismatched retained size reached read body")


def test_retained_read_guard_rejects_size_mismatch_on_exit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.bin"
    governed.write_bytes(b"retained")
    expected = os.lstat(governed)
    monkeypatch.setattr(path_module, "os", _OsProxy("nt"))
    owner = _FakeRetainedHandle()
    observations = iter(
        [
            _handle_information(file_size=expected.st_size),
            _handle_information(file_size=expected.st_size + 1),
        ]
    )
    monkeypatch.setattr(
        path_module,
        "_open_windows_file_guard",
        lambda _path: cast(path_module._OwnedWindowsHandle, owner),
    )
    monkeypatch.setattr(
        path_module,
        "_validate_windows_output_handle",
        lambda *_args, **_kwargs: next(observations),
    )
    monkeypatch.setattr(path_module, "_release_windows_handles", lambda *_args, **_kwargs: None)

    with (
        pytest.raises(GovernedFileError, match="size changed during safe read"),
        path_module._hold_windows_safe_read_guard(governed, expected, root),
    ):
        pass


def test_retained_read_guard_preserves_body_failure_when_revalidation_oserror_occurs(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.bin"
    governed.write_bytes(b"retained")
    expected = os.lstat(governed)
    monkeypatch.setattr(path_module, "os", _OsProxy("nt"))
    owner = _FakeRetainedHandle()
    body_failure = RuntimeError("synthetic guarded body failure")
    revalidation_failure = OSError("synthetic retained-handle revalidation failure")
    validations = 0

    def validate_then_fail(
        *_args: object, **_kwargs: object
    ) -> path_module._WindowsHandleInformation:
        nonlocal validations
        validations += 1
        if validations == 2:
            raise revalidation_failure
        return _handle_information(file_size=expected.st_size)

    monkeypatch.setattr(
        path_module,
        "_open_windows_file_guard",
        lambda _path: cast(path_module._OwnedWindowsHandle, owner),
    )
    monkeypatch.setattr(path_module, "_validate_windows_output_handle", validate_then_fail)
    monkeypatch.setattr(path_module, "_release_windows_handles", lambda *_args, **_kwargs: None)

    with (
        pytest.raises(RuntimeError) as exc_info,
        path_module._hold_windows_safe_read_guard(governed, expected, root),
    ):
        raise body_failure
    assert exc_info.value is body_failure
    assert any("Cannot revalidate governed read guard" in note for note in body_failure.__notes__)
    assert validations == 2


@pytest.mark.parametrize(
    ("failure_kind", "expected_error", "message"),
    [
        ("seek_failure", OSError, "synthetic WinError 5"),
        ("invalid_position", GovernedFileError, "invalid governed-file position"),
        ("read_failure", OSError, "synthetic WinError 5"),
        ("oversized_read", GovernedFileError, "invalid governed-file read length"),
    ],
)
def test_retained_handle_hash_fails_closed_on_invalid_native_io(
    monkeypatch: pytest.MonkeyPatch,
    failure_kind: str,
    expected_error: type[Exception],
    message: str,
) -> None:
    def set_pointer(
        _handle: object,
        _distance: object,
        position: object,
        _method: object,
    ) -> bool:
        position._obj.value = 1 if failure_kind == "invalid_position" else 0  # type: ignore[attr-defined]
        return failure_kind != "seek_failure"

    def read_file(
        _handle: object,
        buffer: object,
        _length: object,
        observed: object,
        _overlapped: object,
    ) -> bool:
        observed._obj.value = (  # type: ignore[attr-defined]
            len(cast(Collection[object], buffer)) + 1 if failure_kind == "oversized_read" else 0
        )
        return failure_kind != "read_failure"

    kernel32 = SimpleNamespace(SetFilePointerEx=set_pointer, ReadFile=read_file)
    monkeypatch.setattr(path_module, "_windows_kernel32", lambda: kernel32)
    monkeypatch.setattr(path_module, "_windows_error", lambda: OSError(5, "synthetic WinError 5"))

    with pytest.raises(expected_error, match=message):
        path_module._hash_windows_file_handle(808)


def test_descriptor_delete_disposition_is_bound_to_native_handle(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    observed: list[tuple[int, bool]] = []
    monkeypatch.setattr(path_module, "_windows_descriptor_handle", lambda fd: fd + 1_000)
    monkeypatch.setattr(
        path_module,
        "_set_windows_handle_delete_on_close",
        lambda handle, *, enabled: observed.append((handle, enabled)),
    )

    path_module._set_windows_delete_on_close(23, enabled=True)
    assert observed == [(1_023, True)]


def test_safe_read_rejects_file_disappearance_before_retained_inspection(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.bin"
    governed.write_bytes(b"must not load after disappearance")
    real_inspect = path_module._inspect_regular_file_with_identity
    inspections = 0

    def disappear_on_retained_inspection(
        path: Path,
        observed_root: Path,
        *,
        required: bool = True,
    ) -> tuple[Path, os.stat_result] | None:
        nonlocal inspections
        inspections += 1
        if inspections == 2:
            return None
        return real_inspect(path, observed_root, required=required)

    monkeypatch.setattr(path_module, "os", _OsProxy("nt"))
    monkeypatch.setattr(
        path_module, "_hold_governed_directory_chain", lambda *_a, **_k: nullcontext()
    )
    monkeypatch.setattr(
        path_module,
        "_inspect_regular_file_with_identity",
        disappear_on_retained_inspection,
    )

    with pytest.raises(GovernedFileError, match="disappeared before safe read"):
        path_module.safe_read_bytes(governed, root)
    assert inspections == 2


def test_safe_read_uses_explicit_non_windows_fallback_without_handle_queries(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.bin"
    payload = b"portable retained-read fallback"
    governed.write_bytes(payload)
    monkeypatch.setattr(path_module, "os", _OsProxy("posix"))

    assert path_module.safe_read_bytes(governed, root) == payload


def _disable_outer_read_guards(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        path_module, "_hold_governed_directory_chain", lambda *_a, **_k: nullcontext()
    )
    monkeypatch.setattr(
        path_module, "_hold_windows_safe_read_guard", lambda *_a, **_k: nullcontext()
    )
    monkeypatch.setattr(path_module, "_validate_open_location", lambda *_args: None)


def test_safe_read_rejects_reparse_swap_immediately_after_descriptor_open(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.bin"
    governed.write_bytes(b"must not reach content read")
    _disable_outer_read_guards(monkeypatch)
    real_open = os.open
    real_lstat = os.lstat
    real_read = os.read
    opened = False
    injected = False
    read_attempted = False

    def tracked_open(path: os.PathLike[str] | str, flags: int, mode: int = 0o777) -> int:
        nonlocal opened
        descriptor = real_open(path, flags, mode)
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(governed)):
            opened = True
        return descriptor

    def swap_after_open(path: os.PathLike[str] | str) -> os.stat_result | SimpleNamespace:
        nonlocal injected
        if (
            opened
            and not injected
            and os.path.normcase(os.path.abspath(path))
            == os.path.normcase(os.path.abspath(governed))
        ):
            injected = True
            return SimpleNamespace(
                st_mode=stat.S_IFLNK,
                st_file_attributes=getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400),
            )
        return real_lstat(path)

    def guarded_read(descriptor: int, length: int) -> bytes:
        nonlocal read_attempted
        read_attempted = True
        return real_read(descriptor, length)

    monkeypatch.setattr(os, "open", tracked_open)
    monkeypatch.setattr(os, "lstat", swap_after_open)
    monkeypatch.setattr(os, "read", guarded_read)
    with pytest.raises(GovernedFileError, match="became a reparse point"):
        path_module.safe_read_bytes(governed, root)
    assert injected is True
    assert read_attempted is False


def test_safe_read_rejects_same_identity_content_metadata_change(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.bin"
    governed.write_bytes(b"must be discarded after metadata mutation")
    _disable_outer_read_guards(monkeypatch)
    real_fstat = os.fstat
    calls = 0

    def changed_content_fstat(descriptor: int) -> os.stat_result | SimpleNamespace:
        nonlocal calls
        calls += 1
        observed = real_fstat(descriptor)
        if calls == 1:
            return observed
        return SimpleNamespace(
            st_dev=observed.st_dev,
            st_ino=observed.st_ino,
            st_mode=observed.st_mode,
            st_nlink=observed.st_nlink,
            st_size=observed.st_size,
            st_mtime_ns=observed.st_mtime_ns + 1,
            st_ctime_ns=observed.st_ctime_ns,
            st_file_attributes=getattr(observed, "st_file_attributes", 0),
        )

    monkeypatch.setattr(os, "fstat", changed_content_fstat)
    with pytest.raises(GovernedFileError, match="changed while being read"):
        path_module.safe_read_bytes(governed, root)
    assert calls == 2


def test_safe_read_rejects_reparse_swap_after_content_read(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.bin"
    governed.write_bytes(b"must be discarded after a post-read path swap")
    _disable_outer_read_guards(monkeypatch)
    real_lstat = os.lstat
    real_read = os.read
    eof_seen = False
    injected = False

    def tracked_read(descriptor: int, length: int) -> bytes:
        nonlocal eof_seen
        payload = real_read(descriptor, length)
        if not payload:
            eof_seen = True
        return payload

    def swap_after_read(path: os.PathLike[str] | str) -> os.stat_result | SimpleNamespace:
        nonlocal injected
        if (
            eof_seen
            and not injected
            and os.path.normcase(os.path.abspath(path))
            == os.path.normcase(os.path.abspath(governed))
        ):
            injected = True
            return SimpleNamespace(
                st_mode=stat.S_IFLNK,
                st_file_attributes=getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400),
            )
        return real_lstat(path)

    monkeypatch.setattr(os, "read", tracked_read)
    monkeypatch.setattr(os, "lstat", swap_after_read)
    with pytest.raises(GovernedFileError, match="became a reparse point"):
        path_module.safe_read_bytes(governed, root)
    assert eof_seen is True
    assert injected is True


def test_safe_read_close_interruption_takes_precedence_over_read_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.bin"
    governed.write_bytes(b"must not return")
    _disable_outer_read_guards(monkeypatch)
    real_close = os.close
    interruption = KeyboardInterrupt("synthetic descriptor-close interruption")

    def fail_read(_descriptor: int, _length: int) -> bytes:
        raise OSError("synthetic read failure")

    def close_then_interrupt(descriptor: int) -> None:
        real_close(descriptor)
        raise interruption

    monkeypatch.setattr(os, "read", fail_read)
    monkeypatch.setattr(os, "close", close_then_interrupt)
    with pytest.raises(KeyboardInterrupt) as exc_info:
        path_module.safe_read_bytes(governed, root)
    assert exc_info.value is interruption
    assert any("earlier governed read also failed" in note for note in interruption.__notes__)


def test_safe_read_dual_interruptions_preserve_primary_with_close_note(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.bin"
    governed.write_bytes(b"must not return")
    _disable_outer_read_guards(monkeypatch)
    real_close = os.close
    primary = SystemExit("synthetic read interruption")

    def interrupt_read(_descriptor: int, _length: int) -> bytes:
        raise primary

    def close_then_interrupt(descriptor: int) -> None:
        real_close(descriptor)
        raise KeyboardInterrupt("synthetic descriptor-close interruption")

    monkeypatch.setattr(os, "read", interrupt_read)
    monkeypatch.setattr(os, "close", close_then_interrupt)
    with pytest.raises(SystemExit) as exc_info:
        path_module.safe_read_bytes(governed, root)
    assert exc_info.value is primary
    assert any("descriptor also had a close interruption" in note for note in primary.__notes__)


def test_safe_read_normalizes_post_inspection_containment_change(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.bin"
    governed.write_bytes(b"must not return")

    class RejectingDirectoryGuard:
        def __enter__(self) -> None:
            raise PathContainmentError("synthetic parent identity shift")

        def __exit__(self, *_args: object) -> None:
            return None

    monkeypatch.setattr(path_module, "os", _OsProxy("nt"))
    monkeypatch.setattr(
        path_module,
        "_hold_governed_directory_chain",
        lambda *_args, **_kwargs: RejectingDirectoryGuard(),
    )

    with pytest.raises(GovernedFileError, match="changed location"):
        path_module.safe_read_bytes(governed, root)


def test_safe_read_normalizes_failure_before_descriptor_is_acquired(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.bin"
    governed.write_bytes(b"must not return")
    _disable_outer_read_guards(monkeypatch)

    def fail_open(
        _path: os.PathLike[str] | str,
        _flags: int,
        _mode: int = 0o777,
    ) -> int:
        raise PermissionError("synthetic descriptor acquisition denial")

    monkeypatch.setattr(os, "open", fail_open)
    with pytest.raises(GovernedFileError, match="Cannot read governed file safely"):
        path_module.safe_read_bytes(governed, root)


def _synthetic_transaction(
    root: Path,
    owner: _FakeRetainedHandle | None,
    *,
    directory_guard: object | None = None,
) -> path_module._GovernedCreatedFileTransaction:
    return path_module._GovernedCreatedFileTransaction(
        path=root / "synthetic-output.bin",
        root=root,
        content_sha256="C" * 64,
        byte_count=9,
        windows_identity=(11, 17),
        _owned_handle=(None if owner is None else cast(path_module._OwnedCreatedFileHandle, owner)),
        _directory_guard=cast(AbstractContextManager[None] | None, directory_guard),
    )


def test_transaction_cleanup_reports_exhausted_native_close_retry(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    owner = _FakeRetainedHandle(
        OSError("synthetic first close failure"),
        OSError("synthetic retry close failure"),
    )
    transaction = _synthetic_transaction(root, owner)
    monkeypatch.setattr(path_module, "_arm_windows_handle_cleanup", lambda _handle: None)

    try:
        failure = transaction._cleanup_failure()
        assert isinstance(failure, GovernedFileError)
        assert "Cannot clean failed governed output safely" in str(failure)
        assert any("additional transaction cleanup failure" in note for note in failure.__notes__)
        assert owner.close_calls == 2
        assert owner.value is not None
        assert transaction._finished is False
    finally:
        owner.value = None
        transaction._owned_handle = None
        transaction._finished = True


def test_transaction_cleanup_reports_directory_guard_release_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    release_failure = OSError("synthetic directory-guard release failure")
    cleanup_paths: list[Path] = []

    class FailingDirectoryGuard:
        def __exit__(self, *_args: object) -> None:
            raise release_failure

    transaction = _synthetic_transaction(
        root,
        None,
        directory_guard=FailingDirectoryGuard(),
    )

    def retain_exact_path(
        path: Path,
        _expected_identity: tuple[int, int] | None,
        _root: Path,
    ) -> None:
        cleanup_paths.append(path)
        return None

    monkeypatch.setattr(path_module, "_cleanup_failed_created_path", retain_exact_path)
    failure = transaction._cleanup_failure()

    assert isinstance(failure, GovernedFileError)
    assert failure.__cause__ is release_failure
    assert cleanup_paths == [transaction.path]
    assert transaction._directory_guard is None
    assert transaction._finished is True


def test_transaction_commit_rejects_lost_owner_after_final_validation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    transaction = _synthetic_transaction(root, None)
    monkeypatch.setattr(
        path_module._GovernedCreatedFileTransaction,
        "_validate_exact",
        lambda _self: None,
    )
    monkeypatch.setattr(
        path_module._GovernedCreatedFileTransaction,
        "_live_handle",
        lambda _self: 909,
    )
    monkeypatch.setattr(
        path_module,
        "_set_windows_handle_delete_on_close",
        lambda _handle, *, enabled: None,
    )

    try:
        with pytest.raises(GovernedFileError, match="lost ownership"):
            transaction.commit()
    finally:
        transaction._finished = True


def test_transaction_commit_requires_native_close_acknowledgment(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    owner = _FakeRetainedHandle(invoke_callback=False)
    transaction = _synthetic_transaction(root, owner)
    monkeypatch.setattr(
        path_module._GovernedCreatedFileTransaction,
        "_validate_exact",
        lambda _self: None,
    )
    monkeypatch.setattr(
        path_module,
        "_set_windows_handle_delete_on_close",
        lambda _handle, *, enabled: None,
    )

    try:
        with pytest.raises(GovernedFileError, match="close was not acknowledged"):
            transaction.commit()
        assert owner.close_calls == 1
        assert owner.value is None
        assert transaction.committed is False
    finally:
        transaction._owned_handle = None
        transaction._finished = True


def test_transaction_destructor_attempts_unfinished_exact_cleanup(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    owner = _FakeRetainedHandle()
    transaction = _synthetic_transaction(root, owner)
    cleaned: list[Path] = []

    def record_cleanup(self: path_module._GovernedCreatedFileTransaction) -> None:
        cleaned.append(self.path)
        return None

    monkeypatch.setattr(
        path_module._GovernedCreatedFileTransaction,
        "_cleanup_failure",
        record_cleanup,
    )
    transaction.__del__()
    assert cleaned == [transaction.path]
    transaction._finished = True
    owner.value = None


def test_stage_failure_retains_primary_when_directory_guard_release_also_fails(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "synthetic-output.bin"
    primary = FileExistsError("synthetic create-once conflict")
    release_failure = OSError("synthetic directory-guard release failure")

    class FailingDirectoryGuard:
        def __enter__(self) -> None:
            return None

        def __exit__(self, *_args: object) -> None:
            raise release_failure

    monkeypatch.setattr(
        path_module,
        "_hold_governed_directory_chain",
        lambda *_args, **_kwargs: FailingDirectoryGuard(),
    )

    def fail_create(_path: Path) -> path_module._OwnedCreatedFileHandle:
        raise primary

    monkeypatch.setattr(path_module, "_create_new_windows_file_handle", fail_create)
    with pytest.raises(FileExistsError) as exc_info:
        path_module._stage_new_bytes(output, b"immutable", root)
    assert exc_info.value is primary
    assert any("directory-guard release failure" in note for note in primary.__notes__)


def test_missing_discovery_leaf_can_ascend_only_to_bounded_root(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    missing_leaf = root / "missing" / "deeper" / "leaf"
    assert find_project_root(missing_leaf, boundary=root) == root


def test_discovery_normalizes_unsafe_marker_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    marker_failure = PathContainmentError("synthetic marker containment failure")

    def reject_marker(
        _path: Path,
        _root: Path,
        *,
        required: bool = True,
    ) -> Path | None:
        del required
        raise marker_failure

    monkeypatch.setattr(path_module, "inspect_regular_file", reject_marker)
    with pytest.raises(ProjectRootError, match="Unsafe governed marker") as exc_info:
        find_project_root(root, boundary=root)
    assert exc_info.value.__cause__ is marker_failure
