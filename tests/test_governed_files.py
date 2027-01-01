"""Central governed safe-read boundary tests."""

from __future__ import annotations

import os
import stat
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace
from typing import cast

import pytest

from mrie import paths as path_module
from mrie.errors import GovernedFileError, GovernedHandleReleaseError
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


class _FakeWindowsFunction:
    """ctypes-compatible callable used to exercise native error branches."""

    argtypes: object = None
    restype: object = None

    def __init__(self, callback: Callable[..., object]) -> None:
        self._callback = callback

    def __call__(self, *args: object) -> object:
        return self._callback(*args)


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
        pytest.raises(
            GovernedHandleReleaseError,
            match="Cannot release governed directory chain safely",
        ),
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


@pytest.mark.skipif(os.name != "nt", reason="Windows-only close interruption test")
def test_directory_close_interruption_preempts_ordinary_body_failure_after_drain(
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
        lambda _handle: (_ for _ in ()).throw(KeyboardInterrupt()),
    )

    with (
        pytest.raises(KeyboardInterrupt) as raised,
        path_module._hold_governed_directory_chain(root, root, create=False),
    ):
        raise RuntimeError("synthetic guarded-body failure")

    assert any("earlier guarded operation" in note for note in raised.value.__notes__)


@pytest.mark.skipif(os.name != "nt", reason="Windows-only directory-chain close test")
def test_directory_chain_drains_mixed_close_failures_and_prioritizes_interruption(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    target = root / "data"
    target.mkdir()
    opened = iter((101, 102))
    closed: list[int] = []

    monkeypatch.setattr(path_module, "_open_windows_directory_handle", lambda _path: next(opened))
    monkeypatch.setattr(
        path_module,
        "_validate_windows_directory_handle",
        lambda _handle, _path, _root: None,
    )

    def mixed_close(handle: int) -> None:
        closed.append(handle)
        if handle == 102:
            raise OSError("synthetic ordinary close failure")
        raise KeyboardInterrupt

    monkeypatch.setattr(path_module, "_close_windows_handle", mixed_close)
    with (
        pytest.raises(KeyboardInterrupt) as raised,
        path_module._hold_governed_directory_chain(target, root, create=False),
    ):
        pass

    assert closed == [102, 101]
    assert any("Cannot release governed directory chain" in note for note in raised.value.__notes__)


@pytest.mark.skipif(os.name != "nt", reason="Windows-only inventory close test")
def test_directory_inventory_interruption_releases_every_retained_handle(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    (root / "alpha").mkdir()
    (root / "beta").mkdir()
    displaced = tmp_path / "project-displaced"
    real_close = path_module._close_windows_handle
    close_calls = 0

    def interrupt_first_close_after_closing(
        handle: int,
        *,
        closed_callback: Callable[[], None] | None = None,
    ) -> None:
        nonlocal close_calls
        close_calls += 1
        real_close(handle, closed_callback=closed_callback)
        if close_calls == 1:
            raise KeyboardInterrupt

    monkeypatch.setattr(path_module, "_close_windows_handle", interrupt_first_close_after_closing)
    with (
        pytest.raises(KeyboardInterrupt),
        path_module.hold_governed_directory_inventory(root, root, recursive=True),
    ):
        pass

    assert close_calls == 5
    root.rename(displaced)
    displaced.rename(root)


@pytest.mark.skipif(os.name != "nt", reason="Windows-only regular-file guard test")
def test_file_retaining_inventory_denies_writers_and_rehashes_before_release(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    namespace = root / "data/raw"
    namespace.mkdir(parents=True)
    payload = namespace / "payload.json"
    payload.write_bytes(b"immutable")
    real_hash = path_module._hash_windows_file_handle
    hash_calls = 0

    def drift_on_final_hash(handle: int) -> tuple[str, int]:
        nonlocal hash_calls
        hash_calls += 1
        digest, byte_count = real_hash(handle)
        return ("A" * 64, byte_count) if hash_calls == 2 else (digest, byte_count)

    monkeypatch.setattr(path_module, "_hash_windows_file_handle", drift_on_final_hash)
    with (
        pytest.raises(GovernedFileError, match="content changed"),
        path_module.hold_governed_directory_inventory(
            namespace,
            root,
            recursive=True,
            hold_regular_files=True,
        ),
        pytest.raises(OSError),
    ):
        payload.open("r+b")
    assert hash_calls == 2


@pytest.mark.skipif(os.name != "nt", reason="Windows-only regular-file guard test")
def test_file_retaining_inventory_rejects_preopened_writer(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    namespace = root / "data/raw"
    namespace.mkdir(parents=True)
    payload = namespace / "payload.json"
    payload.write_bytes(b"immutable")

    with (
        payload.open("r+b"),
        pytest.raises(GovernedFileError, match="Cannot hold"),
        path_module.hold_governed_directory_inventory(
            namespace,
            root,
            recursive=True,
            hold_regular_files=True,
        ),
    ):
        pytest.fail("a pre-opened writable file reached the guarded body")


@pytest.mark.skipif(os.name != "nt", reason="Windows-only exact rollback test")
def test_staged_create_denies_mutation_and_rolls_back_its_live_identity(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/snapshot.json"
    output.parent.mkdir(parents=True)
    payload = b"uncommitted snapshot"
    displaced = output.with_suffix(".displaced")

    transaction = path_module._stage_new_bytes(output, payload, root)
    assert transaction.windows_identity is not None
    with pytest.raises(OSError):
        output.open("r+b")
    with pytest.raises(OSError):
        output.rename(displaced)

    transaction.rollback()
    assert transaction.committed is False
    assert not output.exists()
    assert not displaced.exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only transaction state test")
def test_created_transaction_rejects_invalid_payload_and_double_finalization(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/snapshot.json"
    output.parent.mkdir(parents=True)

    with pytest.raises(GovernedFileError, match="exact bytes"):
        path_module._stage_new_bytes(output, cast(bytes, bytearray(b"mutable")), root)

    transaction = path_module._stage_new_bytes(output, b"complete", root)
    assert transaction.commit() == output
    assert transaction.committed is True
    transaction.rollback()
    with pytest.raises(GovernedFileError, match="not live"):
        transaction.commit()
    with pytest.raises(GovernedFileError, match="not live"):
        transaction._live_handle()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only transaction validation test")
@pytest.mark.parametrize("failure_kind", ["missing_identity", "content_mismatch"])
def test_created_transaction_rolls_back_failed_same_handle_revalidation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    failure_kind: str,
) -> None:
    root = create_governed_root(tmp_path / failure_kind / "project")
    output = root / "data/raw/snapshot.json"
    output.parent.mkdir(parents=True)
    transaction = path_module._stage_new_bytes(output, b"complete", root)

    if failure_kind == "missing_identity":
        transaction.windows_identity = None
        expected = "identity is unavailable"
    else:
        monkeypatch.setattr(
            path_module,
            "_hash_windows_file_handle",
            lambda _handle: ("A" * 64, transaction.byte_count),
        )
        expected = "content changed"

    with pytest.raises(GovernedFileError, match=expected):
        transaction.commit()
    assert not output.exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only rollback retry test")
def test_created_transaction_retries_pre_close_rollback_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/snapshot.json"
    output.parent.mkdir(parents=True)
    transaction = path_module._stage_new_bytes(output, b"complete", root)
    original_close = path_module._OwnedCreatedFileHandle.close
    target_handle = transaction._live_handle()
    close_calls = 0

    def fail_once(
        owner: path_module._OwnedCreatedFileHandle,
        *,
        closed_callback: Callable[[], None] | None = None,
    ) -> None:
        nonlocal close_calls
        try:
            owner_handle = path_module._windows_handle_value(owner)
        except ValueError:
            original_close(owner, closed_callback=closed_callback)
            return
        if owner_handle != target_handle:
            original_close(owner, closed_callback=closed_callback)
            return
        close_calls += 1
        if close_calls == 1:
            raise OSError("forced rollback pre-close failure")
        original_close(owner, closed_callback=closed_callback)

    monkeypatch.setattr(path_module._OwnedCreatedFileHandle, "close", fail_once)
    with pytest.raises(GovernedFileError, match="clean failed governed output"):
        transaction.rollback()

    assert close_calls == 2
    assert not output.exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only commit linearization test")
def test_created_transaction_treats_post_close_error_as_committed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/snapshot.json"
    output.parent.mkdir(parents=True)
    transaction = path_module._stage_new_bytes(output, b"complete", root)
    target_handle = transaction._live_handle()
    original_close = path_module._close_windows_handle

    state_observed_after_native_close = False

    def close_then_fail(
        handle: int,
        *,
        closed_callback: Callable[[], None] | None = None,
    ) -> None:
        nonlocal state_observed_after_native_close
        original_close(handle, closed_callback=closed_callback)
        if handle != target_handle:
            return
        state_observed_after_native_close = transaction.committed
        transaction.rollback()
        transaction.__del__()
        assert output.exists()
        raise KeyboardInterrupt

    monkeypatch.setattr(path_module, "_close_windows_handle", close_then_fail)
    assert transaction.commit() == output
    assert state_observed_after_native_close is True
    assert transaction.committed is True
    assert output.read_bytes() == b"complete"


@pytest.mark.skipif(os.name != "nt", reason="Windows-only commit interruption test")
def test_created_transaction_pre_close_interruption_rolls_back(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/snapshot.json"
    output.parent.mkdir(parents=True)
    original_close = path_module._OwnedCreatedFileHandle.close
    close_calls = 0
    target_handle: int | None = None

    def interrupt_once(
        owner: path_module._OwnedCreatedFileHandle,
        *,
        closed_callback: Callable[[], None] | None = None,
    ) -> None:
        nonlocal close_calls, target_handle
        try:
            owner_handle = path_module._windows_handle_value(owner)
        except ValueError:
            original_close(owner, closed_callback=closed_callback)
            return
        if target_handle is None and closed_callback is not None:
            target_handle = owner_handle
        if owner_handle != target_handle:
            original_close(owner, closed_callback=closed_callback)
            return
        close_calls += 1
        if close_calls == 1:
            raise KeyboardInterrupt
        original_close(owner, closed_callback=closed_callback)

    monkeypatch.setattr(path_module._OwnedCreatedFileHandle, "close", interrupt_once)
    with pytest.raises(KeyboardInterrupt):
        safe_write_new_bytes(output, b"complete", root)

    assert close_calls == 2
    assert not output.exists()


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


def test_governed_directory_chain_rejects_unsupported_platform(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    monkeypatch.setattr(os, "name", "posix")
    monkeypatch.setattr(sys, "platform", "darwin")
    with (
        pytest.raises(GovernedFileError, match="requires Linux or Windows"),
        path_module._hold_governed_directory_chain(root, root, create=False),
    ):
        pytest.fail("an unsupported platform reached the guarded body")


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


@pytest.mark.skipif(os.name != "nt", reason="Windows-only raw-handle publication test")
def test_governed_write_never_transfers_raw_handle_to_crt_descriptor(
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
        lambda *_args: pytest.fail("governed publication attempted a CRT ownership transfer"),
    )

    assert safe_write_new_bytes(output, b"synthetic", root) == output
    assert output.read_bytes() == b"synthetic"


@pytest.mark.skipif(os.name != "nt", reason="Windows-only create cleanup test")
@pytest.mark.parametrize(
    ("arming_error", "expected_error"),
    [
        (OSError("synthetic arming failure"), GovernedFileError),
        (KeyboardInterrupt(), KeyboardInterrupt),
    ],
)
def test_governed_write_primary_arming_failure_uses_fallback_without_residue(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    arming_error: BaseException,
    expected_error: type[BaseException],
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/synthetic.json"
    output.parent.mkdir(parents=True)
    real_fallback = path_module._set_windows_handle_delete_on_close_fallback
    fallback_called = False

    def tracked_fallback(handle: int) -> None:
        nonlocal fallback_called
        fallback_called = True
        real_fallback(handle)

    monkeypatch.setattr(
        path_module,
        "_set_windows_handle_delete_on_close",
        lambda _handle, *, enabled: (_ for _ in ()).throw(arming_error),
    )
    monkeypatch.setattr(
        path_module,
        "_set_windows_handle_delete_on_close_fallback",
        tracked_fallback,
    )

    with pytest.raises(expected_error):
        safe_write_new_bytes(output, b"synthetic", root)

    assert fallback_called is True
    assert not output.exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only create cleanup test")
def test_governed_write_dual_arming_failure_retains_typed_residue_without_unlink(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/synthetic.json"
    output.parent.mkdir(parents=True)

    def fail_arming(*_args: object, **_kwargs: object) -> None:
        raise OSError("synthetic cleanup arming failure")

    monkeypatch.setattr(path_module, "_set_windows_handle_delete_on_close", fail_arming)
    monkeypatch.setattr(path_module, "_set_windows_handle_delete_on_close_fallback", fail_arming)

    with pytest.raises(GovernedFileError, match="Cannot establish cleanup") as raised:
        safe_write_new_bytes(output, b"synthetic", root)

    assert output.exists()
    assert any("Cannot establish cleanup" in note for note in raised.value.__notes__)
    monkeypatch.undo()
    output.unlink()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only create cleanup test")
def test_governed_write_handle_failure_is_typed_and_leaves_no_created_file(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/synthetic.json"
    output.parent.mkdir(parents=True)
    monkeypatch.setattr(
        path_module,
        "_write_windows_handle",
        lambda _handle, _payload: (_ for _ in ()).throw(OSError("synthetic write failure")),
    )
    with pytest.raises(GovernedFileError, match="Cannot create governed output file"):
        safe_write_new_bytes(output, b"synthetic", root)
    assert not output.exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only create cleanup test")
def test_governed_write_handle_value_error_is_typed_and_leaves_no_file(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/synthetic.json"
    output.parent.mkdir(parents=True)
    monkeypatch.setattr(
        path_module,
        "_write_windows_handle",
        lambda _handle, _payload: (_ for _ in ()).throw(ValueError("synthetic write failure")),
    )

    with pytest.raises(GovernedFileError, match="Cannot create governed output file"):
        safe_write_new_bytes(output, b"synthetic", root)

    assert not output.exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only create cleanup test")
def test_governed_write_handle_interruption_leaves_no_created_file(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/synthetic.json"
    output.parent.mkdir(parents=True)
    monkeypatch.setattr(
        path_module,
        "_write_windows_handle",
        lambda _handle, _payload: (_ for _ in ()).throw(KeyboardInterrupt()),
    )

    with pytest.raises(KeyboardInterrupt):
        safe_write_new_bytes(output, b"synthetic", root)

    assert not output.exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only handle ownership test")
def test_owned_handle_pre_close_interruption_retains_retryable_ownership(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    owner = path_module._open_windows_directory_handle(root)
    original_value = path_module._windows_handle_value(owner)
    real_close_handle = path_module._close_windows_handle
    close_calls = 0

    def interrupt_before_first_close(
        handle: int,
        *,
        closed_callback: Callable[[], None] | None = None,
    ) -> None:
        nonlocal close_calls
        close_calls += 1
        if close_calls == 1:
            raise KeyboardInterrupt
        real_close_handle(handle, closed_callback=closed_callback)

    monkeypatch.setattr(path_module, "_close_windows_handle", interrupt_before_first_close)

    with pytest.raises(KeyboardInterrupt):
        owner.close()
    assert path_module._windows_handle_value(owner) == original_value

    owner.close()
    assert owner.value is None
    assert close_calls == 2


@pytest.mark.skipif(os.name != "nt", reason="Windows-only created-handle cleanup test")
def test_created_handle_close_propagates_recovered_arming_interruption(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/synthetic.json"
    output.parent.mkdir(parents=True)
    owner = path_module._create_new_windows_file_handle(output)
    real_fallback = path_module._set_windows_handle_delete_on_close_fallback

    monkeypatch.setattr(
        path_module,
        "_set_windows_handle_delete_on_close",
        lambda _handle, *, enabled: (_ for _ in ()).throw(KeyboardInterrupt()),
    )
    monkeypatch.setattr(
        path_module,
        "_set_windows_handle_delete_on_close_fallback",
        real_fallback,
    )

    with pytest.raises(KeyboardInterrupt):
        owner.close()
    assert owner.value is None
    assert not output.exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only created-handle cleanup test")
def test_created_handle_close_interruption_preempts_ordinary_arming_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/synthetic.json"
    output.parent.mkdir(parents=True)
    owner = path_module._create_new_windows_file_handle(output)
    real_fallback = path_module._set_windows_handle_delete_on_close_fallback
    real_close = path_module._close_windows_handle

    monkeypatch.setattr(
        path_module,
        "_set_windows_handle_delete_on_close",
        lambda _handle, *, enabled: (_ for _ in ()).throw(
            OSError("synthetic primary arming failure")
        ),
    )
    monkeypatch.setattr(
        path_module,
        "_set_windows_handle_delete_on_close_fallback",
        real_fallback,
    )

    def interrupt_after_close(
        handle: int,
        *,
        closed_callback: Callable[[], None] | None = None,
    ) -> None:
        real_close(handle, closed_callback=closed_callback)
        raise KeyboardInterrupt

    monkeypatch.setattr(path_module, "_close_windows_handle", interrupt_after_close)
    with pytest.raises(KeyboardInterrupt) as raised:
        owner.close()

    assert any("OSError" in note for note in raised.value.__notes__)
    assert owner.value is None
    assert not output.exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only create cleanup test")
def test_governed_write_close_interruption_after_native_success_is_committed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/synthetic.json"
    output.parent.mkdir(parents=True)
    real_close = path_module._OwnedCreatedFileHandle.close
    close_calls = 0
    target_handle: int | None = None

    def interrupt_after_close(
        owner: path_module._OwnedCreatedFileHandle,
        *,
        closed_callback: Callable[[], None] | None = None,
    ) -> None:
        nonlocal close_calls, target_handle
        try:
            owner_handle = path_module._windows_handle_value(owner)
        except ValueError:
            real_close(owner, closed_callback=closed_callback)
            return
        if target_handle is None and closed_callback is not None:
            target_handle = owner_handle
        if owner_handle != target_handle:
            real_close(owner, closed_callback=closed_callback)
            return
        real_close(owner, closed_callback=closed_callback)
        close_calls += 1
        if close_calls == 1:
            raise KeyboardInterrupt

    monkeypatch.setattr(path_module._OwnedCreatedFileHandle, "close", interrupt_after_close)
    monkeypatch.setattr(
        path_module,
        "_cleanup_failed_created_path",
        lambda *_args: pytest.fail("a committed file reached pathname rollback"),
    )

    assert safe_write_new_bytes(output, b"synthetic", root) == output
    assert output.read_bytes() == b"synthetic"
    assert close_calls >= 1


@pytest.mark.skipif(os.name != "nt", reason="Windows-only close interruption test")
def test_governed_write_close_interruption_preempts_ordinary_primary_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/synthetic.json"
    output.parent.mkdir(parents=True)
    real_close = path_module._close_windows_handle
    close_calls = 0

    monkeypatch.setattr(
        path_module,
        "_write_windows_handle",
        lambda _handle, _payload: (_ for _ in ()).throw(
            GovernedFileError("synthetic ordinary write failure")
        ),
    )

    def interrupt_after_first_close(
        handle: int,
        *,
        closed_callback: Callable[[], None] | None = None,
    ) -> None:
        nonlocal close_calls
        real_close(handle, closed_callback=closed_callback)
        close_calls += 1
        if close_calls == 1:
            raise KeyboardInterrupt

    monkeypatch.setattr(path_module, "_close_windows_handle", interrupt_after_first_close)
    with pytest.raises(KeyboardInterrupt) as raised:
        safe_write_new_bytes(output, b"synthetic", root)

    assert any("earlier governed write" in note for note in raised.value.__notes__)
    assert not output.exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only cleanup priority test")
def test_governed_write_interruption_retains_concurrent_cleanup_failure_note(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/synthetic.json"
    output.parent.mkdir(parents=True)
    real_close = path_module._close_windows_handle
    close_calls = 0

    monkeypatch.setattr(
        path_module,
        "_write_windows_handle",
        lambda _handle, _payload: (_ for _ in ()).throw(
            GovernedFileError("synthetic ordinary write failure")
        ),
    )
    monkeypatch.setattr(
        path_module,
        "_cleanup_failed_created_path",
        lambda _path, _identity, _root: GovernedFileError(
            "synthetic failed-output residue warning"
        ),
    )

    def interrupt_after_first_close(
        handle: int,
        *,
        closed_callback: Callable[[], None] | None = None,
    ) -> None:
        nonlocal close_calls
        real_close(handle, closed_callback=closed_callback)
        close_calls += 1
        if close_calls == 1:
            raise KeyboardInterrupt

    monkeypatch.setattr(path_module, "_close_windows_handle", interrupt_after_first_close)
    with pytest.raises(KeyboardInterrupt) as raised:
        safe_write_new_bytes(output, b"synthetic", root)

    assert any("failed-output residue warning" in note for note in raised.value.__notes__)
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
        path_module,
        "_write_windows_handle",
        lambda _handle, _payload: (_ for _ in ()).throw(KeyboardInterrupt()),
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
    original_write = path_module._write_windows_handle
    swap_attempted = False
    swap_succeeded = False

    def racing_write(handle: int, payload: bytes) -> None:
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
        original_write(handle, payload)

    monkeypatch.setattr(path_module, "_write_windows_handle", racing_write)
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
    with pytest.raises(
        GovernedFileError,
        match=r"changed location|linked or not a directory",
    ) as exc_info:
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


@pytest.mark.skipif(os.name != "nt", reason="Windows-only SIGINT deferral test")
def test_handle_close_sigint_deferral_covers_nonmain_and_pending_paths(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import signal
    import threading

    current = object()
    main = object()
    monkeypatch.setattr(threading, "current_thread", lambda: current)
    monkeypatch.setattr(threading, "main_thread", lambda: main)
    with path_module._defer_sigint_during_handle_close():
        pass

    monkeypatch.setattr(threading, "current_thread", lambda: main)
    installed: list[object] = []
    prior_handler = object()
    monkeypatch.setattr(signal, "getsignal", lambda _signal: prior_handler)

    def install_handler(_signal: int, handler: object) -> object:
        installed.append(handler)
        return prior_handler

    monkeypatch.setattr(signal, "signal", install_handler)

    with (
        pytest.raises(KeyboardInterrupt),
        path_module._defer_sigint_during_handle_close(),
    ):
        handler = cast(Callable[[int, object], None], installed[-1])
        handler(signal.SIGINT, None)
    assert installed[-1] is prior_handler

    installed.clear()
    with (
        pytest.raises(KeyboardInterrupt) as raised,
        path_module._defer_sigint_during_handle_close(),
    ):
        handler = cast(Callable[[int, object], None], installed[-1])
        handler(signal.SIGINT, None)
        raise OSError("synthetic close-body failure")
    assert any("handle-close failure" in note for note in raised.value.__notes__)


@pytest.mark.skipif(os.name != "nt", reason="Windows-only native close test")
@pytest.mark.parametrize("native_result", [0, 1])
def test_native_close_failure_and_no_callback_success_paths(
    monkeypatch: pytest.MonkeyPatch,
    native_result: int,
) -> None:
    import ctypes

    class FakeKernel32:
        CloseHandle = _FakeWindowsFunction(lambda _handle: native_result)

    monkeypatch.setattr(
        ctypes,
        "WinDLL",
        lambda _name, *, use_last_error: FakeKernel32(),
    )
    monkeypatch.setattr(ctypes, "get_last_error", lambda: 6)
    if native_result:
        path_module._close_windows_handle(123)
    else:
        with pytest.raises(OSError):
            path_module._close_windows_handle(123)


@pytest.mark.skipif(os.name != "nt", reason="Windows-only native metadata test")
def test_windows_handle_information_normalizes_native_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import ctypes

    class FakeKernel32:
        GetFileInformationByHandle = _FakeWindowsFunction(lambda *_args: 0)

    monkeypatch.setattr(
        ctypes,
        "WinDLL",
        lambda _name, *, use_last_error: FakeKernel32(),
    )
    monkeypatch.setattr(ctypes, "get_last_error", lambda: 6)
    with pytest.raises(OSError):
        path_module._windows_handle_information(123)


@pytest.mark.skipif(os.name != "nt", reason="Windows-only native disposition test")
@pytest.mark.parametrize(
    "operation",
    [
        lambda: path_module._set_windows_handle_delete_on_close(123, enabled=True),
        lambda: path_module._set_windows_handle_delete_on_close_fallback(123),
        lambda: path_module._flush_windows_handle(123),
    ],
)
def test_windows_handle_mutation_native_failures_are_typed(
    monkeypatch: pytest.MonkeyPatch,
    operation: Callable[[], None],
) -> None:
    import ctypes

    class FakeKernel32:
        SetFileInformationByHandle = _FakeWindowsFunction(lambda *_args: 0)
        FlushFileBuffers = _FakeWindowsFunction(lambda *_args: 0)

    monkeypatch.setattr(
        ctypes,
        "WinDLL",
        lambda _name, *, use_last_error: FakeKernel32(),
    )
    monkeypatch.setattr(ctypes, "get_last_error", lambda: 5)
    with pytest.raises(OSError):
        operation()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only native open test")
@pytest.mark.parametrize(("error_code", "expected_error"), [(2, None), (5, OSError)])
def test_cleanup_open_handles_missing_and_native_error_paths(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    error_code: int,
    expected_error: type[BaseException] | None,
) -> None:
    import ctypes

    def invalid_handle(*_args: object) -> path_module._OwnedWindowsHandle:
        ctypes.set_last_error(error_code)
        return path_module._OwnedWindowsHandle(-1)

    class FakeKernel32:
        CreateFileW = _FakeWindowsFunction(invalid_handle)

    monkeypatch.setattr(
        ctypes,
        "WinDLL",
        lambda _name, *, use_last_error: FakeKernel32(),
    )
    target = tmp_path / "missing.json"
    if expected_error is None:
        assert path_module._open_windows_file_for_delete(target) is None
    else:
        with pytest.raises(expected_error):
            path_module._open_windows_file_for_delete(target)


@pytest.mark.skipif(os.name != "nt", reason="Windows-only native create test")
@pytest.mark.parametrize(("error_code", "expected_error"), [(80, FileExistsError), (5, OSError)])
def test_created_handle_normalizes_native_create_failures(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    error_code: int,
    expected_error: type[BaseException],
) -> None:
    import ctypes

    def invalid_handle(*_args: object) -> path_module._OwnedCreatedFileHandle:
        ctypes.set_last_error(error_code)
        return path_module._OwnedCreatedFileHandle(-1)

    class FakeKernel32:
        CreateFileW = _FakeWindowsFunction(invalid_handle)

    monkeypatch.setattr(
        ctypes,
        "WinDLL",
        lambda _name, *, use_last_error: FakeKernel32(),
    )
    with pytest.raises(expected_error):
        path_module._create_new_windows_file_handle(tmp_path / "output.json")


@pytest.mark.skipif(os.name != "nt", reason="Windows-only native write test")
@pytest.mark.parametrize("outcome", ["failure", "zero", "oversized"])
def test_windows_handle_write_rejects_native_and_length_failures(
    monkeypatch: pytest.MonkeyPatch,
    outcome: str,
) -> None:
    import ctypes
    from ctypes import wintypes

    def write_file(*args: object) -> int:
        if outcome == "failure":
            ctypes.set_last_error(5)
            return 0
        written_pointer = ctypes.cast(cast(int, args[3]), ctypes.POINTER(wintypes.DWORD))
        written_pointer.contents.value = 0 if outcome == "zero" else 99
        return 1

    class FakeKernel32:
        WriteFile = _FakeWindowsFunction(write_file)

    monkeypatch.setattr(
        ctypes,
        "WinDLL",
        lambda _name, *, use_last_error: FakeKernel32(),
    )
    if outcome == "failure":
        with pytest.raises(OSError):
            path_module._write_windows_handle(123, b"abc")
    else:
        with pytest.raises(GovernedFileError, match="invalid governed-output write length"):
            path_module._write_windows_handle(123, b"abc")


@pytest.mark.skipif(os.name != "nt", reason="Windows-only native write test")
def test_windows_handle_write_completes_partial_native_writes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import ctypes
    from ctypes import wintypes

    calls = 0

    def write_file(*args: object) -> int:
        nonlocal calls
        calls += 1
        written_pointer = ctypes.cast(cast(int, args[3]), ctypes.POINTER(wintypes.DWORD))
        written_pointer.contents.value = 1
        return 1

    class FakeKernel32:
        WriteFile = _FakeWindowsFunction(write_file)

    monkeypatch.setattr(
        ctypes,
        "WinDLL",
        lambda _name, *, use_last_error: FakeKernel32(),
    )
    path_module._write_windows_handle(123, b"abc")
    assert calls == 3


@pytest.mark.skipif(os.name != "nt", reason="Windows-only output validation test")
@pytest.mark.parametrize("failure_kind", ["kind", "identity", "size", "location"])
def test_windows_output_handle_validation_failure_matrix(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    failure_kind: str,
) -> None:
    root = tmp_path / "project"
    root.mkdir()
    target = root / "output.json"
    information = path_module._WindowsHandleInformation(0, 1, 2, 3, 1)
    expected_identity: tuple[int, int] | None = (1, 2)
    expected_size: int | None = 3
    opened_path = target
    expected_message = "unique regular file"
    if failure_kind == "kind":
        information = path_module._WindowsHandleInformation(0x0010, 1, 2, 3, 1)
    elif failure_kind == "identity":
        expected_identity = (9, 9)
        expected_message = "identity changed"
    elif failure_kind == "size":
        expected_size = 4
        expected_message = "size changed"
    else:
        opened_path = tmp_path / "external.json"
        expected_message = "changed location"
    monkeypatch.setattr(path_module, "_windows_handle_information", lambda _handle: information)
    monkeypatch.setattr(path_module, "_opened_windows_handle_path", lambda _handle: opened_path)

    with pytest.raises(GovernedFileError, match=expected_message):
        path_module._validate_windows_output_handle(
            123,
            target,
            root,
            expected_identity=expected_identity,
            expected_size=expected_size,
            allow_delete_pending=False,
        )


@pytest.mark.parametrize(
    ("failure", "expected_type"),
    [
        (KeyboardInterrupt(), KeyboardInterrupt),
        (GovernedFileError("synthetic governed failure"), GovernedFileError),
        (OSError("synthetic native failure"), GovernedFileError),
    ],
)
def test_cleanup_failure_normalization_matrix(
    tmp_path: Path,
    failure: BaseException,
    expected_type: type[BaseException],
) -> None:
    normalized = path_module._normalize_cleanup_failure(tmp_path / "output.json", failure)
    assert isinstance(normalized, expected_type)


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


@pytest.mark.skipif(os.name != "nt", reason="Windows-only retained read-guard test")
def test_safe_read_guard_denies_same_size_timestamp_restored_writer(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.txt"
    original = b"original governed bytes"
    replacement = b"X" * len(original)
    assert len(original) == len(replacement)
    governed.write_bytes(original)
    original_stat = governed.stat()
    real_open_guard = path_module._open_windows_file_guard
    writer_denied = False
    writer_succeeded = False

    def attempt_writer_after_guard(path: Path) -> path_module._OwnedWindowsHandle:
        nonlocal writer_denied, writer_succeeded
        guard = real_open_guard(path)
        try:
            with path.open("r+b") as writer:
                writer.seek(0)
                writer.write(replacement)
                writer.flush()
                os.utime(
                    path,
                    ns=(original_stat.st_atime_ns, original_stat.st_mtime_ns),
                )
            writer_succeeded = True
        except OSError:
            writer_denied = True
        return guard

    monkeypatch.setattr(
        path_module,
        "_open_windows_file_guard",
        attempt_writer_after_guard,
    )

    assert safe_read_bytes(governed, root) == original
    assert writer_denied is True
    assert writer_succeeded is False
    assert governed.read_bytes() == original


@pytest.mark.skipif(os.name != "nt", reason="Windows-only retained read-guard test")
def test_preopened_writer_prevents_governed_content_read(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.txt"
    governed.write_bytes(b"must not load through a preopened writer")
    original_read = os.read
    read_attempted = False

    def guarded_read(descriptor: int, length: int) -> bytes:
        nonlocal read_attempted
        read_attempted = True
        return original_read(descriptor, length)

    monkeypatch.setattr(os, "read", guarded_read)
    with (
        governed.open("r+b"),
        pytest.raises(GovernedFileError, match="Cannot retain governed file safely"),
    ):
        safe_read_bytes(governed, root)
    assert read_attempted is False


@pytest.mark.skipif(os.name != "nt", reason="Windows-only retained read-guard test")
def test_safe_read_guard_close_failure_is_typed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    governed = root / "governed.txt"
    governed.write_bytes(b"must not return after guard close failure")
    real_open_guard = path_module._open_windows_file_guard
    real_close = path_module._OwnedWindowsHandle.close
    tracked: list[path_module._OwnedWindowsHandle] = []

    def track_guard(path: Path) -> path_module._OwnedWindowsHandle:
        guard = real_open_guard(path)
        tracked.append(guard)
        return guard

    def close_then_fail(owner: path_module._OwnedWindowsHandle) -> None:
        real_close(owner)
        if tracked and owner is tracked[0]:
            raise OSError("synthetic read-guard close failure")

    monkeypatch.setattr(path_module, "_open_windows_file_guard", track_guard)
    monkeypatch.setattr(path_module._OwnedWindowsHandle, "close", close_then_fail)

    with pytest.raises(
        GovernedHandleReleaseError,
        match="Cannot release governed read guard safely",
    ):
        safe_read_bytes(governed, root)
    assert len(tracked) == 1
    assert path_module._windows_handle_is_closed(tracked[0]) is True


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


@pytest.mark.skipif(os.name != "nt", reason="Windows-only raw-handle close test")
def test_write_handle_close_failure_is_normalized_and_removed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/synthetic.json"
    output.parent.mkdir(parents=True)
    original_close = path_module._OwnedCreatedFileHandle.close
    close_calls = 0
    injected = False

    def fail_before_first_close(
        owner: path_module._OwnedCreatedFileHandle,
        *,
        closed_callback: Callable[[], None] | None = None,
    ) -> None:
        nonlocal close_calls, injected
        close_calls += 1
        if closed_callback is not None and not injected:
            injected = True
            raise OSError("synthetic raw-handle close failure")
        original_close(owner, closed_callback=closed_callback)

    monkeypatch.setattr(
        path_module._OwnedCreatedFileHandle,
        "close",
        fail_before_first_close,
    )
    with pytest.raises(
        GovernedFileError,
        match="Cannot close governed output file",
    ):
        safe_write_new_bytes(output, b"synthetic", root)
    assert not output.exists()
    assert close_calls >= 2
    assert injected is True


@pytest.mark.skipif(os.name != "nt", reason="Windows-only publication cleanup test")
def test_failed_publication_uses_handle_bound_cleanup_without_pathname_unlink(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/synthetic.json"
    output.parent.mkdir(parents=True)
    original_disposition = path_module._set_windows_handle_delete_on_close

    def clear_then_fail(handle: int, *, enabled: bool) -> None:
        original_disposition(handle, enabled=enabled)
        if not enabled:
            raise OSError("synthetic post-publication failure")

    monkeypatch.setattr(path_module, "_set_windows_handle_delete_on_close", clear_then_fail)
    monkeypatch.setattr(
        os,
        "unlink",
        lambda *_args, **_kwargs: pytest.fail("failed-output cleanup used pathname unlink"),
    )
    with pytest.raises(GovernedFileError, match="Cannot create governed output"):
        safe_write_new_bytes(output, b"synthetic", root)

    assert not output.exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only replacement-safe cleanup test")
def test_handle_bound_cleanup_refuses_replacement_identity_without_deleting_it(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/synthetic.json"
    output.parent.mkdir(parents=True)
    output.write_bytes(b"original")
    owner = path_module._open_windows_file_for_delete(output)
    assert owner is not None
    expected_identity = path_module._windows_handle_identity(
        path_module._windows_handle_information(path_module._windows_handle_value(owner))
    )
    owner.close()

    displaced = output.with_suffix(".displaced")
    output.rename(displaced)
    output.write_bytes(b"replacement-must-survive")
    cleanup_error = path_module._cleanup_failed_created_path(output, expected_identity, root)

    assert isinstance(cleanup_error, GovernedFileError)
    assert "identity changed" in str(cleanup_error)
    assert output.read_bytes() == b"replacement-must-survive"
    assert displaced.read_bytes() == b"original"


@pytest.mark.skipif(os.name != "nt", reason="Windows-only replacement-safe cleanup test")
def test_handle_bound_cleanup_blocks_name_swap_after_exclusive_open(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    output = root / "data/raw/synthetic.json"
    output.parent.mkdir(parents=True)
    output.write_bytes(b"original")
    owner = path_module._open_windows_file_for_delete(output)
    assert owner is not None
    expected_identity = path_module._windows_handle_identity(
        path_module._windows_handle_information(path_module._windows_handle_value(owner))
    )
    owner.close()
    moved = output.with_suffix(".moved")
    real_arm = path_module._arm_windows_handle_cleanup
    swap_blocked = False

    def attempt_swap(handle: int) -> BaseException | None:
        nonlocal swap_blocked
        try:
            output.rename(moved)
        except OSError:
            swap_blocked = True
        return real_arm(handle)

    monkeypatch.setattr(path_module, "_arm_windows_handle_cleanup", attempt_swap)
    assert path_module._cleanup_failed_created_path(output, expected_identity, root) is None
    assert swap_blocked is True
    assert not output.exists()
    assert not moved.exists()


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
    with pytest.raises(GovernedFileError, match="identity changed during safe read") as raised:
        safe_read_bytes(governed, root)
    assert any("Cannot close governed file safely" in note for note in raised.value.__notes__)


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
