"""Project-local refresh locks and append-only audit files."""

from __future__ import annotations

import os
import stat
import sys
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from pathlib import Path

from mrie.errors import GovernedFileError
from mrie.paths import (
    inspect_regular_file,
    linux_directory_fd,
    safe_write_new_bytes,
)


class LockBusy(RuntimeError):
    """Another process holds the requested nonblocking lock."""


@contextmanager
def operational_fd(path: Path, root: Path, *, append: bool) -> Iterator[int]:
    """Open a regular, single-link operational file confined to the project."""
    existing = inspect_regular_file(path, root, required=False)
    flags = os.O_WRONLY | os.O_APPEND | os.O_CREAT if append else os.O_RDWR
    with ExitStack() as stack:
        if sys.platform == "linux":
            parent = stack.enter_context(linux_directory_fd(path.parent, root))
            flags |= os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CREAT
            fd = os.open(path.name, flags, 0o600, dir_fd=parent)
        elif sys.platform == "win32":
            if not append and existing is None:
                try:
                    safe_write_new_bytes(path, b"\0", root)
                except (FileExistsError, GovernedFileError):
                    # A concurrent first run may have created the lock.
                    inspect_regular_file(path, root)
            fd = os.open(path, flags | os.O_BINARY, 0o600)
        else:
            raise GovernedFileError("Refresh requires Linux or Windows.")
        stack.callback(os.close, fd)
        opened = os.fstat(fd)
        if (
            not stat.S_ISREG(opened.st_mode)
            or opened.st_nlink != 1
            or not os.path.samestat(opened, path.lstat())
        ):
            raise GovernedFileError("Unsafe refresh operational file.")
        yield fd


@contextmanager
def exclusive_lock(path: Path, root: Path, *, blocking: bool) -> Iterator[None]:
    """Lock a stable file for the entire operation without unlinking it."""
    with operational_fd(path, root, append=False) as fd:
        if sys.platform == "win32":
            import msvcrt

            try:
                msvcrt.locking(fd, msvcrt.LK_LOCK if blocking else msvcrt.LK_NBLCK, 1)
            except PermissionError as exc:
                if blocking:
                    raise
                raise LockBusy from exc
        else:
            import fcntl

            try:
                fcntl.flock(fd, fcntl.LOCK_EX | (0 if blocking else fcntl.LOCK_NB))
            except BlockingIOError as exc:
                raise LockBusy from exc

        try:
            # A blocking waiter must still own the lock associated with this name.
            if not os.path.samestat(os.fstat(fd), path.lstat()):
                raise GovernedFileError("Refresh lock changed during acquisition.")
            yield
        finally:
            if sys.platform == "win32":
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(fd, fcntl.LOCK_UN)
