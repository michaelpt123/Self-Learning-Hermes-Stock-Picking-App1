"""Linux create-once publication, path containment and interrupted writes."""

import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from mrie import paths
from mrie.errors import GovernedFileError
from mrie.paths import ensure_governed_directory, safe_read_bytes, safe_write_new_bytes

pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="Linux publication backend")


def test_legacy_windows_guards_remain_closed_on_linux(tmp_path: Path) -> None:
    with (
        pytest.raises(GovernedFileError, match="authorized Windows platform"),
        paths.hold_governed_directory_inventory(tmp_path, tmp_path, hold_regular_files=True),
    ):
        pytest.fail("a Windows-only inventory ran on Linux")
    with pytest.raises(GovernedFileError, match="authorized Windows platform"):
        paths._stage_new_bytes("legacy", b"data", tmp_path)
    assert not list(tmp_path.iterdir())


def test_inventory_retains_directories_and_detects_replacement(tmp_path: Path) -> None:
    parent = tmp_path / "data"
    parent.mkdir()
    (parent / "record").write_bytes(b"data")
    with (
        pytest.raises(GovernedFileError, match="changed"),
        paths.hold_governed_directory_inventory(tmp_path, tmp_path, recursive=True) as entries,
    ):
        assert {entry.path for entry in entries} == {parent, parent / "record"}
        parent.rename(tmp_path / "moved")
        parent.mkdir()
        (parent / "record").write_bytes(b"data")


def test_inventory_skips_opaque_metadata_and_does_not_follow_links(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "project"
    root.mkdir()
    (root / "opaque").mkdir()
    (root / "link").symlink_to(tmp_path, target_is_directory=True)
    real_stat = os.stat

    def guarded_stat(
        name: str | os.PathLike[str],
        *,
        dir_fd: int | None = None,
        follow_symlinks: bool = True,
    ) -> os.stat_result:
        if dir_fd is not None:
            assert name != "opaque"
            assert not follow_symlinks
        return real_stat(name, dir_fd=dir_fd, follow_symlinks=follow_symlinks)

    monkeypatch.setattr(os, "stat", guarded_stat)
    with paths.hold_governed_directory_inventory(
        root, root, recursive=True, skip_relative_directory_paths=("opaque",)
    ) as entries:
        assert [entry.name for entry in entries] == ["link"]


def test_concurrent_publication_has_exactly_one_complete_winner(tmp_path: Path) -> None:
    def publish(index: int) -> bytes | None:
        parent = ensure_governed_directory("data/mvp", tmp_path)
        payload = bytes([index]) * 65536
        try:
            safe_write_new_bytes(parent / "record.json", payload, tmp_path)
        except FileExistsError:
            return None
        return payload

    with ThreadPoolExecutor(max_workers=4) as workers:
        winners = [data for data in workers.map(publish, range(8)) if data is not None]
    assert len(winners) == 1
    assert safe_read_bytes("data/mvp/record.json", tmp_path) == winners[0]
    assert [p.name for p in (tmp_path / "data/mvp").iterdir()] == ["record.json"]


def test_publication_rejects_redirected_paths_and_preserves_existing_links(tmp_path: Path) -> None:
    root = tmp_path / "project"
    root.mkdir()
    external = tmp_path / "external"
    external.mkdir()
    (root / "redirect").symlink_to(external, target_is_directory=True)
    with pytest.raises(GovernedFileError):
        ensure_governed_directory("redirect/subdir", root)
    with pytest.raises(GovernedFileError):
        safe_write_new_bytes("redirect/entry", b"data", root)
    with pytest.raises(GovernedFileError):
        safe_write_new_bytes("../external/entry", b"data", root)
    with pytest.raises(GovernedFileError, match="escapes"):
        safe_write_new_bytes(r"Z:\outside", b"data", root)
    (root / "link").symlink_to(external / "entry")
    with pytest.raises(FileExistsError, match="already exists"):
        safe_write_new_bytes("link", b"data", root)
    assert (root / "link").is_symlink()
    assert not list(external.iterdir())


def test_sync_failure_leaves_no_partial_record(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail_sync(fd: int) -> None:
        assert os.fstat(fd).st_nlink == 0
        assert not list(tmp_path.iterdir())
        raise OSError("simulated storage failure")

    monkeypatch.setattr(os, "fsync", fail_sync)
    with pytest.raises(GovernedFileError, match="Cannot create"):
        safe_write_new_bytes("entry", b"data", tmp_path)
    assert not list(tmp_path.iterdir())


def test_parent_swap_before_link_aborts_publication(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "project"
    parent = root / "data"
    parent.mkdir(parents=True)
    moved = tmp_path / "moved"
    real_sync = os.fsync

    def swap(fd: int) -> None:
        real_sync(fd)
        parent.rename(moved)
        parent.mkdir()

    monkeypatch.setattr(os, "fsync", swap)
    with pytest.raises(GovernedFileError, match="changed location"):
        safe_write_new_bytes(parent / "entry", b"data", root)
    assert not list(moved.iterdir())
    assert not list(parent.iterdir())
