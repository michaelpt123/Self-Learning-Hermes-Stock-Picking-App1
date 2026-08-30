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
from mrie.paths import (
    ensure_governed_directory,
    safe_read_bytes,
    safe_read_text,
    safe_write_new_bytes,
)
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


def test_governed_directory_guard_preserves_file_exists_from_body(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw"
    output.mkdir(parents=True)
    expected = FileExistsError("synthetic create collision")

    with (
        pytest.raises(FileExistsError, match="synthetic create collision") as exc_info,
        path_module._hold_governed_directory_chain(output, root, create=False),
    ):
        raise expected
    assert exc_info.value is expected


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
    with pytest.raises(GovernedFileError, match="linked or not a directory"):
        safe_write_new_bytes(junction / "synthetic.json", b"must not write", root)
    assert not (external_target / "synthetic.json").exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only locked-directory race test")
def test_governed_directory_creation_blocks_ancestor_junction_swap(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    ancestor = root / "data/raw"
    ancestor.mkdir(parents=True)
    target = ancestor / "yahoo"
    moved_ancestor = tmp_path / "moved-raw"
    external_target = tmp_path / "external-target"
    external_target.mkdir()
    original_mkdir = os.mkdir
    swap_attempted = False
    swap_succeeded = False

    def racing_mkdir(
        path: os.PathLike[str] | str,
        mode: int = 0o777,
        *,
        dir_fd: int | None = None,
    ) -> None:
        nonlocal swap_attempted, swap_succeeded
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(target)):
            swap_attempted = True
            try:
                ancestor.rename(moved_ancestor)
            except OSError:
                pass
            else:
                swap_succeeded = True
                completed = subprocess.run(
                    ["cmd.exe", "/c", "mklink", "/J", str(ancestor), str(external_target)],
                    check=False,
                    capture_output=True,
                    text=True,
                )
                if completed.returncode != 0:
                    pytest.fail(
                        "Windows junction creation failed: "
                        f"stdout={completed.stdout.strip()!r}; "
                        f"stderr={completed.stderr.strip()!r}"
                    )
        if dir_fd is None:
            original_mkdir(path, mode)
        else:
            original_mkdir(path, mode, dir_fd=dir_fd)

    monkeypatch.setattr(os, "mkdir", racing_mkdir)
    assert ensure_governed_directory(target, root) == target
    assert swap_attempted is True
    assert swap_succeeded is False
    assert target.is_dir()
    assert not moved_ancestor.exists()
    assert not (external_target / "yahoo").exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only directory-handle close test")
def test_governed_directory_validation_failure_closes_open_handle(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    closed: list[int] = []

    monkeypatch.setattr(
        path_module,
        "_open_windows_directory_handle",
        lambda _path, **_kwargs: 101,
    )

    def reject_handle(_handle: int, _path: Path, _root: Path) -> None:
        raise GovernedFileError("synthetic linked-directory rejection")

    monkeypatch.setattr(path_module, "_validate_windows_directory_handle", reject_handle)
    monkeypatch.setattr(path_module, "_close_windows_handle", closed.append)

    with (
        pytest.raises(GovernedFileError, match="synthetic linked-directory rejection"),
        path_module._hold_governed_directory_chain(root, root, create=False),
    ):
        pytest.fail("invalid directory handle crossed the governed boundary")
    assert closed == [101]


@pytest.mark.skipif(os.name != "nt", reason="Windows-only directory-handle validation test")
@pytest.mark.parametrize(
    ("attributes", "opened_kind", "expected_message"),
    [
        (0, "exact", "linked or not a directory"),
        (0x0010 | 0x0400, "exact", "linked or not a directory"),
        (0x0010, "missing", "changed location"),
        (0x0010, "different", "changed location"),
        (0x0010, "external", "changed location"),
    ],
)
def test_windows_directory_handle_validation_fails_closed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    attributes: int,
    opened_kind: str,
    expected_message: str,
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "data"
    governed.mkdir()
    external = tmp_path / "external"
    external.mkdir()
    if opened_kind == "missing":
        opened: Path | None = None
        inspected = governed
    elif opened_kind == "different":
        opened = root / "other"
        inspected = governed
    elif opened_kind == "external":
        opened = external
        inspected = external
    else:
        opened = governed
        inspected = governed

    monkeypatch.setattr(
        path_module,
        "_windows_handle_file_attributes",
        lambda _handle: attributes,
    )
    monkeypatch.setattr(path_module, "_opened_windows_handle_path", lambda _handle: opened)
    with pytest.raises(GovernedFileError, match=expected_message):
        path_module._validate_windows_directory_handle(101, inspected, root)


@pytest.mark.skipif(os.name != "nt", reason="Windows-only directory-chain failure test")
def test_governed_directory_chain_normalizes_setup_oserror(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    monkeypatch.setattr(
        path_module,
        "_open_windows_directory_handle",
        lambda _path, **_kwargs: (_ for _ in ()).throw(PermissionError("synthetic denial")),
    )
    with (
        pytest.raises(GovernedFileError, match="Cannot hold governed directory chain safely"),
        path_module._hold_governed_directory_chain(root, root, create=False),
    ):
        pytest.fail("a failed directory-chain setup reached the guarded body")


@pytest.mark.skipif(os.name != "nt", reason="Windows-only directory-chain failure test")
def test_governed_directory_chain_preserves_non_os_setup_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    expected = RuntimeError("synthetic implementation failure")
    monkeypatch.setattr(
        path_module,
        "_open_windows_directory_handle",
        lambda _path, **_kwargs: (_ for _ in ()).throw(expected),
    )
    with (
        pytest.raises(RuntimeError, match="synthetic implementation failure") as exc_info,
        path_module._hold_governed_directory_chain(root, root, create=False),
    ):
        pytest.fail("a failed directory-chain setup reached the guarded body")
    assert exc_info.value is expected


@pytest.mark.skipif(os.name != "nt", reason="Windows-only directory-chain close test")
def test_governed_directory_chain_normalizes_close_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    monkeypatch.setattr(
        path_module,
        "_open_windows_directory_handle",
        lambda _path, **_kwargs: 101,
    )
    monkeypatch.setattr(
        path_module,
        "_validate_windows_directory_handle",
        lambda _handle, _path, _root: None,
    )
    monkeypatch.setattr(
        path_module,
        "_close_windows_handle",
        lambda _handle: (_ for _ in ()).throw(OSError("synthetic close failure")),
    )
    with (
        pytest.raises(GovernedFileError, match="Cannot release governed directory chain safely"),
        path_module._hold_governed_directory_chain(root, root, create=False),
    ):
        pass


@pytest.mark.skipif(os.name != "nt", reason="Windows-only directory-chain close test")
def test_governed_directory_chain_close_failure_does_not_mask_body_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    expected = RuntimeError("synthetic guarded-body failure")
    monkeypatch.setattr(
        path_module,
        "_open_windows_directory_handle",
        lambda _path, **_kwargs: 101,
    )
    monkeypatch.setattr(
        path_module,
        "_validate_windows_directory_handle",
        lambda _handle, _path, _root: None,
    )
    monkeypatch.setattr(
        path_module,
        "_close_windows_handle",
        lambda _handle: (_ for _ in ()).throw(OSError("synthetic close failure")),
    )
    with (
        pytest.raises(RuntimeError, match="synthetic guarded-body failure") as exc_info,
        path_module._hold_governed_directory_chain(root, root, create=False),
    ):
        raise expected
    assert exc_info.value is expected


@pytest.mark.skipif(os.name != "nt", reason="Windows-only directory-chain test")
def test_governed_directory_chain_rejects_missing_component_without_creation(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    missing = root / "missing"
    with (
        pytest.raises(GovernedFileError, match="Required governed directory does not exist"),
        path_module._hold_governed_directory_chain(missing, root, create=False),
    ):
        pytest.fail("a missing directory reached the guarded body")
    assert not missing.exists()


def test_governed_directory_chain_rejects_non_windows_platform(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    monkeypatch.setattr(os, "name", "posix")
    with (
        pytest.raises(GovernedFileError, match="authorized Windows platform"),
        path_module._hold_governed_directory_chain(root, root, create=False),
    ):
        pytest.fail("a non-Windows platform reached the guarded body")


@pytest.mark.skipif(os.name != "nt", reason="Windows-only directory-write sharing test")
def test_governed_directory_lock_denies_in_place_write_handle(tmp_path: Path) -> None:
    import ctypes
    from ctypes import wintypes

    root = create_governed_root(tmp_path / "project")
    governed = root / "data"
    governed.mkdir()
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    create_file = kernel32.CreateFileW
    create_file.argtypes = (
        wintypes.LPCWSTR,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.LPVOID,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.HANDLE,
    )
    create_file.restype = wintypes.HANDLE
    close_handle = kernel32.CloseHandle
    close_handle.argtypes = (wintypes.HANDLE,)
    close_handle.restype = wintypes.BOOL
    invalid_handle = ctypes.c_void_p(-1).value

    def try_write_handle() -> int | None:
        handle = create_file(
            str(governed),
            0x40000000,  # GENERIC_WRITE, required for reparse-point mutation
            0x0001 | 0x0002 | 0x0004,
            None,
            3,
            0x02000000 | 0x00200000,
            None,
        )
        if handle is None or handle == invalid_handle:
            return int(ctypes.get_last_error())
        assert close_handle(wintypes.HANDLE(handle))
        return None

    with path_module._hold_governed_directory_chain(governed, root, create=False):
        assert try_write_handle() in {5, 32}
    assert try_write_handle() is None


@pytest.mark.skipif(os.name != "nt", reason="Windows-only create cleanup test")
def test_governed_write_conversion_failure_leaves_no_created_file(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import msvcrt

    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/synthetic.json"
    output.parent.mkdir(parents=True)
    monkeypatch.setattr(
        msvcrt,
        "open_osfhandle",
        lambda _handle, _flags: (_ for _ in ()).throw(OSError("synthetic conversion failure")),
    )
    with pytest.raises(GovernedFileError, match="Cannot create governed output file"):
        safe_write_new_bytes(output, b"synthetic", root)
    assert not output.exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only interrupted-write cleanup test")
def test_governed_write_interruption_leaves_no_created_file(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/synthetic.json"
    output.parent.mkdir(parents=True)
    monkeypatch.setattr(
        os,
        "write",
        lambda _descriptor, _payload: (_ for _ in ()).throw(KeyboardInterrupt()),
    )
    with pytest.raises(KeyboardInterrupt):
        safe_write_new_bytes(output, b"synthetic", root)
    assert not output.exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only locked-publication race test")
def test_governed_write_blocks_ancestor_junction_swap_during_publication(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    ancestor = root / "data/raw"
    ancestor.mkdir(parents=True)
    output = ancestor / "synthetic.json"
    moved_ancestor = tmp_path / "moved-raw"
    external_target = tmp_path / "external-target"
    external_target.mkdir()
    original_write = os.write
    swap_attempted = False
    swap_succeeded = False

    def racing_write(descriptor: int, payload: bytes) -> int:
        nonlocal swap_attempted, swap_succeeded
        if not swap_attempted:
            swap_attempted = True
            try:
                ancestor.rename(moved_ancestor)
            except OSError:
                pass
            else:
                swap_succeeded = True
                completed = subprocess.run(
                    ["cmd.exe", "/c", "mklink", "/J", str(ancestor), str(external_target)],
                    check=False,
                    capture_output=True,
                    text=True,
                )
                if completed.returncode != 0:
                    pytest.fail(
                        "Windows junction creation failed: "
                        f"stdout={completed.stdout.strip()!r}; "
                        f"stderr={completed.stderr.strip()!r}"
                    )
        return original_write(descriptor, payload)

    monkeypatch.setattr(os, "write", racing_write)
    assert safe_write_new_bytes(output, b"synthetic", root) == output
    assert swap_attempted is True
    assert swap_succeeded is False
    assert output.read_bytes() == b"synthetic"
    assert not moved_ancestor.exists()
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
    with pytest.raises(GovernedFileError, match="changed location") as exc_info:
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


@pytest.mark.skipif(os.name != "nt", reason="Windows-only exact handle-path test")
def test_opened_handle_location_rejects_in_root_namespace_redirection(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    expected = root / "data/raw/expected.json"
    redirected = root / "data/other/expected.json"
    monkeypatch.setattr(path_module, "_opened_descriptor_path", lambda _descriptor: redirected)
    with pytest.raises(GovernedFileError, match="changed location"):
        path_module._validate_open_location(42, expected, root)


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


@pytest.mark.skipif(os.name != "nt", reason="Windows-only publication cleanup test")
def test_failed_publication_surfaces_unremovable_residue(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/synthetic.json"
    output.parent.mkdir(parents=True)
    original_disposition = path_module._set_windows_delete_on_close
    original_unlink = os.unlink

    def clear_then_fail(descriptor: int, *, enabled: bool) -> None:
        original_disposition(descriptor, enabled=enabled)
        if not enabled:
            raise OSError("synthetic post-publication failure")

    def deny_cleanup(path: os.PathLike[str] | str) -> None:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(output)):
            raise PermissionError("synthetic cleanup denial")
        original_unlink(path)

    monkeypatch.setattr(path_module, "_set_windows_delete_on_close", clear_then_fail)
    monkeypatch.setattr(os, "unlink", deny_cleanup)
    with pytest.raises(GovernedFileError, match="Cannot create governed output") as raised:
        safe_write_new_bytes(output, b"synthetic", root)

    notes = getattr(raised.value, "__notes__", [])
    assert any("Cannot remove failed governed output safely" in note for note in notes)
    assert output.exists()
    original_unlink(output)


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
