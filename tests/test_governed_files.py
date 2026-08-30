"""Central governed safe-read boundary tests."""

from __future__ import annotations

import os
import stat
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from mrie import paths as path_module
from mrie.errors import GovernedFileError
from mrie.paths import safe_read_bytes, safe_read_text, safe_write_new_bytes
from tests.support import (
    create_governed_root,
    skip_windows_symlink_privilege_error,
)


def test_normal_governed_text_and_byte_reads(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.txt"
    governed.write_bytes(b"governed text\n")
    assert safe_read_text(governed, root) == "governed text\n"
    assert safe_read_bytes("governed.txt", root) == b"governed text\n"


def test_missing_required_and_optional_governed_file_behavior(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    with pytest.raises(GovernedFileError, match="Unsafe governed file"):
        safe_read_text("missing.txt", root)
    assert safe_read_text("missing.txt", root, required=False) is None
    assert safe_read_bytes("missing.txt", root, required=False) is None


def test_governed_write_creates_once_without_overwrite(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/synthetic.json"
    output.parent.mkdir(parents=True)
    assert safe_write_new_bytes(output, b"synthetic", root) == output
    assert output.read_bytes() == b"synthetic"
    with pytest.raises(FileExistsError):
        safe_write_new_bytes(output, b"replacement", root)
    assert output.read_bytes() == b"synthetic"


def test_governed_write_rejects_external_path(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    with pytest.raises(GovernedFileError, match="escapes"):
        safe_write_new_bytes(tmp_path / "external.json", b"synthetic", root)


def test_governed_read_rejects_parent_traversal(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    with pytest.raises(GovernedFileError, match="Parent traversal"):
        safe_read_text(Path("config/../AGENTS.md"), root)


def test_governed_read_rejects_external_and_prefix_sibling_paths(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    external = tmp_path / "external.txt"
    external.write_text("external synthetic value\n", encoding="utf-8")
    sibling = tmp_path / "project-copy"
    sibling.mkdir()
    sibling_file = sibling / "external.txt"
    sibling_file.write_text("prefix sibling synthetic value\n", encoding="utf-8")
    for path in (external, sibling_file):
        with pytest.raises(GovernedFileError, match="escapes"):
            safe_read_text(path, root)


@pytest.mark.skipif(os.name != "nt", reason="Windows drive and UNC policy")
def test_governed_read_rejects_other_drive_and_unc_paths(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    with pytest.raises(GovernedFileError, match="escapes"):
        safe_read_bytes(Path(r"Z:\outside.txt"), root)
    with pytest.raises(GovernedFileError, match="UNC"):
        safe_read_bytes(r"\\server\share\outside.txt", root)


def test_simulated_governed_file_reparse_is_rejected_before_open(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.txt"
    governed.write_text("external synthetic value must not load\n", encoding="utf-8")
    original_lstat = os.lstat
    original_open = os.open
    open_attempted = False

    def fake_lstat(path: os.PathLike[str] | str) -> os.stat_result | SimpleNamespace:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(governed)):
            return SimpleNamespace(
                st_mode=stat.S_IFREG,
                st_file_attributes=getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400),
            )
        return original_lstat(path)

    def guarded_open(path: os.PathLike[str] | str, flags: int, mode: int = 0o777) -> int:
        nonlocal open_attempted
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(governed)):
            open_attempted = True
            raise AssertionError("simulated reparse was opened")
        return original_open(path, flags, mode)

    monkeypatch.setattr(os, "lstat", fake_lstat)
    monkeypatch.setattr(os, "open", guarded_open)
    with pytest.raises(GovernedFileError, match="Unsafe governed file"):
        safe_read_text(governed, root)
    assert open_attempted is False


def test_real_governed_file_symlink_is_rejected_when_supported(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    external = tmp_path / "external.txt"
    external.write_text("external synthetic value must not load\n", encoding="utf-8")
    linked = root / "linked.txt"
    try:
        linked.symlink_to(external)
    except OSError as exc:
        skip_windows_symlink_privilege_error(exc, kind="file")
    with pytest.raises(GovernedFileError, match="Unsafe governed file"):
        safe_read_text(linked, root)


@pytest.mark.skipif(os.name != "nt", reason="Windows-only directory-junction test")
def test_real_windows_junction_governed_file_is_rejected(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    external_target = tmp_path / "synthetic-external-target"
    external_target.mkdir()
    external_file = external_target / "CURRENT_PHASE.md"
    external_file.write_text("external synthetic value must not load\n", encoding="utf-8")
    junction = root / "junction"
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
    with pytest.raises(GovernedFileError, match="Unsafe governed file"):
        safe_read_text(junction / "CURRENT_PHASE.md", root)


@pytest.mark.skipif(os.name != "nt", reason="Windows-only directory-junction test")
def test_real_windows_junction_governed_write_is_rejected(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    external_target = tmp_path / "synthetic-external-target"
    external_target.mkdir()
    junction = root / "raw-link"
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
    with pytest.raises(GovernedFileError, match="Unsafe governed output path"):
        safe_write_new_bytes(junction / "synthetic.json", b"must not write", root)
    assert not (external_target / "synthetic.json").exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only opened-handle containment test")
def test_ancestor_junction_swap_after_inspection_is_rejected_before_read(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed_directory = root / "governed"
    governed_directory.mkdir()
    governed_file = governed_directory / "input.txt"
    sentinel = "external moved identity must not load"
    governed_file.write_text(sentinel, encoding="utf-8")
    moved_directory = tmp_path / "moved-governed"
    original_inspection = path_module._inspect_regular_file_with_identity
    original_read = os.read
    swapped = False
    read_attempted = False

    def swap_after_inspection(
        path: Path,
        inspected_root: Path,
        *,
        required: bool = True,
    ) -> tuple[Path, os.stat_result] | None:
        nonlocal swapped
        inspection = original_inspection(path, inspected_root, required=required)
        if path == governed_file and not swapped:
            governed_directory.rename(moved_directory)
            completed = subprocess.run(
                ["cmd.exe", "/c", "mklink", "/J", str(governed_directory), str(moved_directory)],
                check=False,
                capture_output=True,
                text=True,
            )
            if completed.returncode != 0:
                pytest.fail(
                    "Windows junction creation failed: "
                    f"stdout={completed.stdout.strip()!r}; stderr={completed.stderr.strip()!r}"
                )
            swapped = True
        return inspection

    def guarded_read(descriptor: int, length: int) -> bytes:
        nonlocal read_attempted
        read_attempted = True
        return original_read(descriptor, length)

    monkeypatch.setattr(path_module, "_inspect_regular_file_with_identity", swap_after_inspection)
    monkeypatch.setattr(os, "read", guarded_read)
    with pytest.raises(GovernedFileError, match="escapes the project root") as exc_info:
        safe_read_text(governed_file, root)
    assert swapped is True
    assert read_attempted is False
    assert sentinel not in str(exc_info.value)


@pytest.mark.skipif(os.name != "nt", reason="Windows-only handle-path normalization")
@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (r"\\?\C:\project\input.txt", r"C:\project\input.txt"),
        (r"\\?\UNC\server\share\input.txt", r"\\server\share\input.txt"),
        (r"C:\project\input.txt", r"C:\project\input.txt"),
    ],
)
def test_windows_handle_path_normalization(raw: str, expected: str) -> None:
    assert path_module._normalize_windows_handle_path(raw) == Path(expected)


@pytest.mark.skipif(os.name != "nt", reason="Windows-only handle-path failure behavior")
def test_oversized_opened_handle_path_fails_closed(monkeypatch: pytest.MonkeyPatch) -> None:
    import ctypes
    import msvcrt

    class OversizedFinalPath:
        argtypes: object = None
        restype: object = None

        def __call__(self, *_args: object) -> int:
            return 32_768

    class FakeKernel32:
        GetFinalPathNameByHandleW = OversizedFinalPath()

    def fake_win_dll(_name: str, *, use_last_error: bool) -> FakeKernel32:
        assert use_last_error is True
        return FakeKernel32()

    monkeypatch.setattr(ctypes, "WinDLL", fake_win_dll)
    monkeypatch.setattr(ctypes, "get_last_error", lambda: 122)
    monkeypatch.setattr(msvcrt, "get_osfhandle", lambda descriptor: descriptor)
    with pytest.raises(OSError):
        path_module._opened_descriptor_path(42)


def test_non_regular_governed_file_is_rejected(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    directory = root / "not-a-file"
    directory.mkdir()
    with pytest.raises(GovernedFileError, match="Unsafe governed file"):
        safe_read_bytes(directory, root)


def test_hardlinked_governed_file_is_rejected_before_content_read(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    sentinel = "external synthetic hardlink value must not load"
    external = tmp_path / "external.txt"
    external.write_text(sentinel, encoding="utf-8")
    linked = root / "linked.txt"
    os.link(external, linked)
    with pytest.raises(GovernedFileError, match="unique regular file") as exc_info:
        safe_read_text(linked, root)
    assert sentinel not in str(exc_info.value)


def test_inaccessible_governed_file_fails_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.txt"
    governed.write_text("must not load\n", encoding="utf-8")
    original_open = os.open

    def fail_governed_open(path: os.PathLike[str] | str, flags: int, mode: int = 0o777) -> int:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(governed)):
            raise PermissionError("synthetic governed-file denial")
        return original_open(path, flags, mode)

    monkeypatch.setattr(os, "open", fail_governed_open)
    with pytest.raises(GovernedFileError, match="Cannot read governed file safely"):
        safe_read_bytes(governed, root)


def test_descriptor_close_failure_is_normalized(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.txt"
    governed.write_text("must not be returned after close failure\n", encoding="utf-8")
    original_close = os.close

    def close_then_fail(descriptor: int) -> None:
        original_close(descriptor)
        raise OSError("synthetic descriptor-close failure")

    monkeypatch.setattr(os, "close", close_then_fail)
    with pytest.raises(GovernedFileError, match="Cannot close governed file safely"):
        safe_read_bytes(governed, root)


def test_write_descriptor_close_failure_is_normalized_and_removed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/synthetic.json"
    output.parent.mkdir(parents=True)
    original_close = os.close

    def close_then_fail(descriptor: int) -> None:
        original_close(descriptor)
        raise OSError("synthetic descriptor-close failure")

    monkeypatch.setattr(os, "close", close_then_fail)
    with pytest.raises(GovernedFileError, match="Cannot close governed output file"):
        safe_write_new_bytes(output, b"synthetic", root)
    assert not output.exists()


def test_descriptor_close_failure_does_not_mask_primary_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.txt"
    governed.write_text("must not load\n", encoding="utf-8")
    original_fstat = os.fstat
    original_close = os.close

    def mismatched_fstat(descriptor: int) -> os.stat_result | SimpleNamespace:
        actual = original_fstat(descriptor)
        return SimpleNamespace(
            st_dev=actual.st_dev,
            st_ino=actual.st_ino + 1,
            st_mode=actual.st_mode,
            st_nlink=actual.st_nlink,
            st_size=actual.st_size,
            st_mtime_ns=actual.st_mtime_ns,
            st_ctime_ns=actual.st_ctime_ns,
            st_file_attributes=getattr(actual, "st_file_attributes", 0),
        )

    def close_then_fail(descriptor: int) -> None:
        original_close(descriptor)
        raise OSError("synthetic descriptor-close failure")

    monkeypatch.setattr(os, "fstat", mismatched_fstat)
    monkeypatch.setattr(os, "close", close_then_fail)
    with pytest.raises(GovernedFileError, match="identity changed during safe read"):
        safe_read_bytes(governed, root)


def test_open_identity_mismatch_fails_before_content_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.txt"
    governed.write_text("must not load\n", encoding="utf-8")
    original_fstat = os.fstat
    original_read = os.read
    read_attempted = False

    def mismatched_fstat(descriptor: int) -> os.stat_result | SimpleNamespace:
        actual = original_fstat(descriptor)
        return SimpleNamespace(
            st_dev=actual.st_dev,
            st_ino=actual.st_ino + 1,
            st_mode=actual.st_mode,
            st_nlink=actual.st_nlink,
            st_size=actual.st_size,
            st_mtime_ns=actual.st_mtime_ns,
            st_ctime_ns=actual.st_ctime_ns,
            st_file_attributes=getattr(actual, "st_file_attributes", 0),
        )

    def guarded_read(descriptor: int, length: int) -> bytes:
        nonlocal read_attempted
        read_attempted = True
        return original_read(descriptor, length)

    monkeypatch.setattr(os, "fstat", mismatched_fstat)
    monkeypatch.setattr(os, "read", guarded_read)
    with pytest.raises(GovernedFileError, match="identity changed during safe read"):
        safe_read_bytes(governed, root)
    assert read_attempted is False


def test_post_read_identity_mismatch_discards_content(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.txt"
    governed.write_text("must be discarded\n", encoding="utf-8")
    original_fstat = os.fstat
    fstat_calls = 0

    def changed_second_fstat(descriptor: int) -> os.stat_result | SimpleNamespace:
        nonlocal fstat_calls
        fstat_calls += 1
        actual = original_fstat(descriptor)
        if fstat_calls == 1:
            return actual
        return SimpleNamespace(
            st_dev=actual.st_dev,
            st_ino=actual.st_ino + 1,
            st_mode=actual.st_mode,
            st_nlink=actual.st_nlink,
            st_size=actual.st_size,
            st_mtime_ns=actual.st_mtime_ns,
            st_ctime_ns=actual.st_ctime_ns,
            st_file_attributes=getattr(actual, "st_file_attributes", 0),
        )

    monkeypatch.setattr(os, "fstat", changed_second_fstat)
    with pytest.raises(GovernedFileError, match="identity changed during safe read"):
        safe_read_bytes(governed, root)
    assert fstat_calls == 2


def test_invalid_utf8_governed_text_fails_closed(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.txt"
    governed.write_bytes(b"\xff\xfe")
    with pytest.raises(GovernedFileError, match="Cannot decode"):
        safe_read_text(governed, root)
