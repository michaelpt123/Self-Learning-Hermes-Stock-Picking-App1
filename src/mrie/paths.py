"""Fail-closed project-root discovery and path containment."""

from __future__ import annotations

import ctypes
import hashlib
import os
import stat
import sys
from collections.abc import Callable, Collection, Iterator, Sequence
from contextlib import AbstractContextManager, ExitStack, contextmanager, nullcontext, suppress
from dataclasses import dataclass
from pathlib import Path, PurePath, PureWindowsPath
from typing import Final, Literal, cast, overload

from mrie.errors import (
    GovernedFileError,
    GovernedHandleReleaseError,
    PathContainmentError,
    ProjectRootError,
    ReparsePointError,
)

WINDOWS_ROOT: Final[Path] = Path(r"C:\Projects\Market Rotation Intelligence Engine")
# Linux uses the checkout containing this editable installation, never an arbitrary cwd.
AUTHORIZED_ROOT: Final[Path] = (
    Path(__file__).resolve().parents[2] if sys.platform == "linux" else WINDOWS_ROOT
)
GOVERNED_MARKERS: Final[tuple[str, ...]] = (
    "AGENTS.md",
    "pyproject.toml",
    "docs/ARCHITECTURE_BLUEPRINT.md",
)


@dataclass(frozen=True, slots=True)
class GovernedDirectoryEntry:
    """One immutable entry from a handle-bound governed directory inventory."""

    name: str
    path: Path
    stat_result: os.stat_result


@dataclass(frozen=True, slots=True)
class _GovernedDirectoryInventory:
    """One parent name-set plus metadata for only its non-opaque children."""

    names: tuple[str, ...]
    entries: tuple[GovernedDirectoryEntry, ...]
    excluded_child_names: frozenset[str]
    directory_fd: int | None = None


@dataclass(frozen=True, slots=True)
class _WindowsHandleInformation:
    """Security-relevant metadata obtained from one bound Windows handle."""

    attributes: int
    volume_serial_number: int
    file_index: int
    file_size: int
    number_of_links: int


@dataclass(frozen=True, slots=True)
class _GovernedFileGuard:
    """One content-verified regular file retained against write/delete races."""

    path: Path
    stat_result: os.stat_result
    handle: _OwnedWindowsHandle
    windows_identity: tuple[int, int]
    content_sha256: str
    byte_count: int


class _OwnedWindowsHandle(ctypes.c_void_p):
    """Own one raw Windows handle until it is closed or explicitly transferred."""

    def close(self) -> None:
        value = self.value
        if value is None or value == ctypes.c_void_p(-1).value:
            return
        _close_windows_handle(
            int(value),
            closed_callback=lambda: setattr(self, "value", None),
        )

    def discard(self) -> None:
        """Drop raw ownership after another runtime has accepted the handle."""
        self.value = None

    def __del__(self) -> None:
        with suppress(BaseException):
            self.close()


class _OwnedCreatedFileHandle(_OwnedWindowsHandle):
    """Own a just-created file and guarantee a cleanup attempt before raw close."""

    _cleanup_armed = False

    def arm_for_publication(self) -> None:
        failure = _arm_windows_handle_cleanup(_windows_handle_value(self))
        self._cleanup_armed = True
        if failure is not None:
            raise failure from None

    def close(self, *, closed_callback: Callable[[], None] | None = None) -> None:
        value = self.value
        if value is None or value == ctypes.c_void_p(-1).value:
            return
        arming_error: BaseException | None = None
        if not self._cleanup_armed:
            try:
                arming_error = _arm_windows_handle_cleanup(int(value))
            except BaseException as exc:
                arming_error = exc
        close_error: BaseException | None = None
        try:

            def acknowledge_close() -> None:
                self.value = None
                if closed_callback is not None:
                    closed_callback()

            _close_windows_handle(
                int(value),
                closed_callback=acknowledge_close,
            )
        except BaseException as exc:
            close_error = exc
        interruption = next(
            (
                failure
                for failure in (arming_error, close_error)
                if failure is not None and not isinstance(failure, Exception)
            ),
            None,
        )
        if interruption is not None:
            other_error = close_error if interruption is arming_error else arming_error
            if other_error is not None:
                interruption.add_note(
                    f"An additional created-file cleanup failure occurred "
                    f"({type(other_error).__name__})."
                )
            raise interruption
        if arming_error is not None:
            if close_error is not None:
                arming_error.add_note(
                    "The unarmed created-file handle also failed to close cleanly."
                )
            raise arming_error
        if close_error is not None:
            raise close_error


def _windows_handle_value(handle: int | _OwnedWindowsHandle) -> int:
    """Return a live raw handle value from either production or injected handles."""
    if isinstance(handle, int):
        return handle
    if handle.value is None or handle.value == ctypes.c_void_p(-1).value:
        raise ValueError("Windows handle ownership is unavailable")
    return int(handle.value)


def _windows_handle_is_closed(handle: _OwnedWindowsHandle) -> bool:
    """Return whether an owned raw handle no longer has retryable ownership."""
    return handle.value is None or handle.value == ctypes.c_void_p(-1).value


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
    if windows_path.drive and os.name != "nt":
        raise GovernedFileError("Drive-qualified governed-file path escapes the project root.")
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


def governed_lexical_path(path: str | Path, root: Path) -> Path:
    """Return a contained lexical path without following any path component."""
    return _governed_lexical_path(path, root)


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


def _windows_kernel32() -> ctypes.CDLL:
    """Keep platform-only bindings lazy and preserve per-call last-error handling."""
    if sys.platform == "win32":
        return ctypes.WinDLL("kernel32", use_last_error=True)
    else:
        raise GovernedFileError("Native Windows handles require Windows.")


def _windows_last_error() -> int:
    if sys.platform == "win32":
        return ctypes.get_last_error()
    else:
        raise GovernedFileError("Native Windows errors require Windows.")


def _windows_error(code: int | None = None) -> OSError:
    if sys.platform == "win32":
        return ctypes.WinError(_windows_last_error() if code is None else code)
    else:
        raise GovernedFileError("Native Windows errors require Windows.")


def _windows_descriptor_handle(descriptor: int) -> int:
    if sys.platform == "win32":
        import msvcrt

        return msvcrt.get_osfhandle(descriptor)
    else:
        raise GovernedFileError("Native Windows file descriptors require Windows.")


def _opened_windows_handle_path(handle: int) -> Path | None:
    """Return the path bound to an open Windows handle without reopening it."""
    if os.name != "nt":
        return None

    from ctypes import wintypes

    kernel32 = _windows_kernel32()
    get_final_path_name = kernel32.GetFinalPathNameByHandleW
    get_final_path_name.argtypes = (
        wintypes.HANDLE,
        wintypes.LPWSTR,
        wintypes.DWORD,
        wintypes.DWORD,
    )
    get_final_path_name.restype = wintypes.DWORD
    capacity = 32_768
    buffer = ctypes.create_unicode_buffer(capacity)
    length = get_final_path_name(wintypes.HANDLE(handle), buffer, capacity, 0)
    if length == 0 or length >= capacity:
        raise _windows_error()
    return _normalize_windows_handle_path(buffer.value)


def _opened_descriptor_path(descriptor: int) -> Path | None:
    """Return the path bound to an open Windows descriptor without reopening it."""
    if os.name != "nt":
        return None

    return _opened_windows_handle_path(_windows_descriptor_handle(descriptor))


def _validate_open_location(descriptor: int, path: Path, root: Path) -> None:
    """Require an opened Windows handle to remain at its exact governed path."""
    opened_path = _opened_descriptor_path(descriptor)
    if opened_path is not None and (
        not _is_within(opened_path, root) or _canonical(opened_path) != _canonical(path)
    ):
        raise GovernedFileError(f"Opened governed file changed location: {path}")


def _open_windows_directory_handle(path: Path) -> _OwnedWindowsHandle:
    """Open a readable directory and deny write/delete sharing while held."""
    from ctypes import wintypes

    kernel32 = _windows_kernel32()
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
    create_file.restype = _OwnedWindowsHandle
    handle = cast(
        _OwnedWindowsHandle,
        create_file(
            str(path),
            0x80000000,  # GENERIC_READ
            0x0001,  # FILE_SHARE_READ
            None,
            3,  # OPEN_EXISTING
            0x02000000 | 0x00200000,  # BACKUP_SEMANTICS | OPEN_REPARSE_POINT
            None,
        ),
    )
    if handle.value is None or handle.value == ctypes.c_void_p(-1).value:
        handle.discard()
        raise _windows_error()
    return handle


def _open_windows_file_guard(path: Path) -> _OwnedWindowsHandle:
    """Open one regular file for reading while denying write/delete sharing."""
    from ctypes import wintypes

    kernel32 = _windows_kernel32()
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
    create_file.restype = _OwnedWindowsHandle
    handle = cast(
        _OwnedWindowsHandle,
        create_file(
            str(path),
            0x80000000 | 0x0080,  # GENERIC_READ | FILE_READ_ATTRIBUTES
            0x0001,  # FILE_SHARE_READ; deny concurrent write/delete access
            None,
            3,  # OPEN_EXISTING
            0x00200000,  # FILE_FLAG_OPEN_REPARSE_POINT
            None,
        ),
    )
    if handle.value is None or handle.value == ctypes.c_void_p(-1).value:
        error = _windows_last_error()
        handle.discard()
        raise _windows_error(error)
    return handle


@contextmanager
def _defer_sigint_during_handle_close() -> Iterator[None]:
    """Delay main-thread SIGINT until a native close has acknowledged ownership."""
    import signal
    import threading

    if threading.current_thread() is not threading.main_thread():
        yield
        return

    prior_handler = signal.getsignal(signal.SIGINT)
    pending: list[tuple[int, object]] = []

    def defer(signum: int, frame: object) -> None:
        pending.append((signum, frame))

    signal.signal(signal.SIGINT, defer)
    body_error: BaseException | None = None
    try:
        yield
    except BaseException as exc:
        body_error = exc
        raise
    finally:
        signal.signal(signal.SIGINT, prior_handler)
        if pending:
            interruption = KeyboardInterrupt()
            if body_error is not None:
                interruption.add_note(
                    "A handle-close failure also occurred before deferred SIGINT delivery."
                )
            raise interruption from None


def _close_windows_handle(
    handle: int,
    *,
    closed_callback: Callable[[], None] | None = None,
) -> None:
    """Close one raw handle and acknowledge success before SIGINT can propagate."""
    from ctypes import wintypes

    kernel32 = _windows_kernel32()
    close_handle = kernel32.CloseHandle
    close_handle.argtypes = (wintypes.HANDLE,)
    close_handle.restype = wintypes.BOOL
    with _defer_sigint_during_handle_close():
        if not close_handle(wintypes.HANDLE(handle)):
            raise _windows_error()
        if closed_callback is not None:
            closed_callback()


def _release_windows_handles(
    handles: Sequence[int | _OwnedWindowsHandle],
    *,
    failure_message: str,
    primary_error: BaseException | None,
) -> None:
    """Release every retained handle and preserve the primary failure, if any."""
    close_failures: list[BaseException] = []
    for handle in reversed(handles):
        try:
            if isinstance(handle, _OwnedWindowsHandle):
                handle.close()
            else:
                _close_windows_handle(handle)
        except BaseException as exc:
            close_failures.append(exc)
    if not close_failures:
        return

    normalized = GovernedHandleReleaseError(failure_message)
    normalized.__cause__ = close_failures[0]
    for additional in close_failures[1:]:
        normalized.add_note(
            f"An additional retained handle failed to close ({type(additional).__name__})."
        )
    interruption = next(
        (failure for failure in close_failures if not isinstance(failure, Exception)),
        None,
    )
    if interruption is not None:
        interruption.add_note(str(normalized))
        if primary_error is not None:
            interruption.add_note(
                f"An earlier guarded operation also failed ({type(primary_error).__name__})."
            )
        raise interruption
    if primary_error is not None:
        primary_error.add_note(str(normalized))
        return
    first_failure = close_failures[0]
    raise normalized from first_failure


def _windows_handle_information(handle: int) -> _WindowsHandleInformation:
    """Return identity, size, link count, and attributes from a bound handle."""
    from ctypes import wintypes

    class ByHandleFileInformation(ctypes.Structure):
        _fields_ = (
            ("dwFileAttributes", wintypes.DWORD),
            ("ftCreationTime", wintypes.FILETIME),
            ("ftLastAccessTime", wintypes.FILETIME),
            ("ftLastWriteTime", wintypes.FILETIME),
            ("dwVolumeSerialNumber", wintypes.DWORD),
            ("nFileSizeHigh", wintypes.DWORD),
            ("nFileSizeLow", wintypes.DWORD),
            ("nNumberOfLinks", wintypes.DWORD),
            ("nFileIndexHigh", wintypes.DWORD),
            ("nFileIndexLow", wintypes.DWORD),
        )

    kernel32 = _windows_kernel32()
    get_information = kernel32.GetFileInformationByHandle
    get_information.argtypes = (wintypes.HANDLE, ctypes.POINTER(ByHandleFileInformation))
    get_information.restype = wintypes.BOOL
    information = ByHandleFileInformation()
    if not get_information(wintypes.HANDLE(handle), ctypes.byref(information)):
        raise _windows_error()
    return _WindowsHandleInformation(
        attributes=int(information.dwFileAttributes),
        volume_serial_number=int(information.dwVolumeSerialNumber),
        file_index=(int(information.nFileIndexHigh) << 32) | int(information.nFileIndexLow),
        file_size=(int(information.nFileSizeHigh) << 32) | int(information.nFileSizeLow),
        number_of_links=int(information.nNumberOfLinks),
    )


def _windows_handle_file_attributes(handle: int) -> int:
    """Return file attributes obtained from a bound Windows handle."""
    return _windows_handle_information(handle).attributes


def _windows_handle_identity(information: _WindowsHandleInformation) -> tuple[int, int]:
    """Return the stable filesystem identity of a bound Windows file handle."""
    return (information.volume_serial_number, information.file_index)


def _hash_windows_file_handle(handle: int) -> tuple[str, int]:
    """Hash one retained Windows file from its live handle, starting at byte zero."""
    from ctypes import wintypes

    kernel32 = _windows_kernel32()
    set_pointer = kernel32.SetFilePointerEx
    set_pointer.argtypes = (
        wintypes.HANDLE,
        ctypes.c_longlong,
        ctypes.POINTER(ctypes.c_longlong),
        wintypes.DWORD,
    )
    set_pointer.restype = wintypes.BOOL
    position = ctypes.c_longlong()
    if not set_pointer(
        wintypes.HANDLE(handle),
        ctypes.c_longlong(0),
        ctypes.byref(position),
        0,  # FILE_BEGIN
    ):
        raise _windows_error()
    if position.value != 0:
        raise GovernedFileError("Windows returned an invalid governed-file position.")

    read_file = kernel32.ReadFile
    read_file.argtypes = (
        wintypes.HANDLE,
        wintypes.LPVOID,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),
        wintypes.LPVOID,
    )
    read_file.restype = wintypes.BOOL
    digest = hashlib.sha256()
    byte_count = 0
    buffer = ctypes.create_string_buffer(1024 * 1024)
    while True:
        observed = wintypes.DWORD()
        if not read_file(
            wintypes.HANDLE(handle),
            buffer,
            len(buffer),
            ctypes.byref(observed),
            None,
        ):
            raise _windows_error()
        if observed.value == 0:
            break
        if observed.value > len(buffer):
            raise GovernedFileError("Windows returned an invalid governed-file read length.")
        digest.update(buffer.raw[: observed.value])
        byte_count += int(observed.value)
    return digest.hexdigest().upper(), byte_count


def _validate_windows_directory_handle(handle: int, path: Path, root: Path) -> None:
    """Require a handle-bound real directory at the exact governed path."""
    attributes = _windows_handle_file_attributes(handle)
    if not attributes & 0x0010 or attributes & 0x0400:
        raise GovernedFileError(f"Governed directory is linked or not a directory: {path}")
    opened_path = _opened_windows_handle_path(handle)
    if (
        opened_path is None
        or _canonical(opened_path) != _canonical(path)
        or not _is_within(opened_path, root)
    ):
        raise GovernedFileError(f"Governed directory handle changed location: {path}")


def _set_windows_handle_delete_on_close_fallback(handle: int) -> None:
    """Arm handle-only cleanup with extended Windows delete disposition."""
    from ctypes import wintypes

    class FileDispositionInformationEx(ctypes.Structure):
        _fields_ = (("Flags", wintypes.DWORD),)

    kernel32 = _windows_kernel32()
    set_information = kernel32.SetFileInformationByHandle
    set_information.argtypes = (
        wintypes.HANDLE,
        ctypes.c_int,
        wintypes.LPVOID,
        wintypes.DWORD,
    )
    set_information.restype = wintypes.BOOL
    information = FileDispositionInformationEx(wintypes.DWORD(0x00000001))  # DELETE
    if not set_information(
        wintypes.HANDLE(handle),
        21,  # FileDispositionInfoEx
        ctypes.byref(information),
        ctypes.sizeof(information),
    ):
        raise _windows_error()


def _arm_windows_handle_cleanup(handle: int) -> BaseException | None:
    """Arm one of two handle-only deletion mechanisms, returning a recovered failure."""
    try:
        _set_windows_handle_delete_on_close(handle, enabled=True)
    except BaseException as primary_error:
        try:
            _set_windows_handle_delete_on_close_fallback(handle)
        except BaseException as fallback_error:
            cleanup_error = GovernedFileError(
                "Cannot establish cleanup for newly created governed output."
            )
            cleanup_error.add_note(
                "Both handle-only delete-on-close mechanisms failed; created residue "
                "cannot be verified absent."
            )
            if not isinstance(primary_error, Exception):
                primary_error.add_note(str(cleanup_error))
                raise primary_error from None
            if not isinstance(fallback_error, Exception):
                fallback_error.add_note(str(cleanup_error))
                raise fallback_error from None
            raise cleanup_error from fallback_error
        return primary_error
    return None


def _open_windows_file_for_delete(path: Path) -> _OwnedWindowsHandle | None:
    """Open an existing file exclusively for handle-bound identity and deletion."""
    from ctypes import wintypes

    kernel32 = _windows_kernel32()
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
    create_file.restype = _OwnedWindowsHandle
    owned_handle = cast(
        _OwnedWindowsHandle,
        create_file(
            str(path),
            0x80000000 | 0x00010000 | 0x0080,  # GENERIC_READ | DELETE | READ_ATTRIBUTES
            0,  # deny concurrent open, replacement, and rename; does not exclude new hard links
            None,
            3,  # OPEN_EXISTING
            0x00200000,  # FILE_FLAG_OPEN_REPARSE_POINT
            None,
        ),
    )
    if owned_handle.value is None or owned_handle.value == ctypes.c_void_p(-1).value:
        error = _windows_last_error()
        owned_handle.discard()
        if error in {2, 3}:  # ERROR_FILE_NOT_FOUND | ERROR_PATH_NOT_FOUND
            return None
        raise _windows_error(error)
    return owned_handle


def _validate_windows_output_handle(
    handle: int,
    path: Path,
    root: Path,
    *,
    expected_identity: tuple[int, int] | None = None,
    expected_size: int | None = None,
    allow_delete_pending: bool,
) -> _WindowsHandleInformation:
    """Validate one exact, unique, in-root regular file through its live handle."""
    information = _windows_handle_information(handle)
    permitted_links = {0, 1} if allow_delete_pending else {1}
    if (
        information.attributes & 0x0010
        or information.attributes & 0x0400
        or information.number_of_links not in permitted_links
    ):
        raise GovernedFileError(f"Governed output is not a unique regular file: {path}")
    if expected_identity is not None and _windows_handle_identity(information) != expected_identity:
        raise GovernedFileError(f"Governed output identity changed: {path}")
    if expected_size is not None and information.file_size != expected_size:
        raise GovernedFileError(f"Governed output size changed: {path}")
    opened_path = _opened_windows_handle_path(handle)
    if (
        opened_path is None
        or not _is_within(opened_path, root)
        or _canonical(opened_path) != _canonical(path)
    ):
        raise GovernedFileError(f"Governed output handle changed location: {path}")
    return information


def _capture_governed_file_guard(
    entry: GovernedDirectoryEntry,
    handle: _OwnedWindowsHandle,
    root: Path,
) -> _GovernedFileGuard:
    """Bind one inventoried path, live handle, and exact content identity."""
    raw_handle = _windows_handle_value(handle)
    information = _validate_windows_output_handle(
        raw_handle,
        entry.path,
        root,
        allow_delete_pending=False,
    )
    observed = os.lstat(entry.path)
    _validate_open_file(entry.path, entry.stat_result, observed)
    digest, byte_count = _hash_windows_file_handle(raw_handle)
    after = _validate_windows_output_handle(
        raw_handle,
        entry.path,
        root,
        expected_identity=_windows_handle_identity(information),
        expected_size=byte_count,
        allow_delete_pending=False,
    )
    path_after = os.lstat(entry.path)
    _validate_open_file(entry.path, observed, path_after)
    if _windows_handle_identity(after) != _windows_handle_identity(information):
        raise GovernedFileError(f"Governed file identity changed while being held: {entry.path}")
    return _GovernedFileGuard(
        path=entry.path,
        stat_result=path_after,
        handle=handle,
        windows_identity=_windows_handle_identity(information),
        content_sha256=digest,
        byte_count=byte_count,
    )


def _revalidate_governed_file_guards(
    guards: Sequence[_GovernedFileGuard],
    root: Path,
) -> None:
    """Require every retained file to keep its exact path, identity, size, and bytes."""
    for guard in guards:
        raw_handle = _windows_handle_value(guard.handle)
        _validate_windows_output_handle(
            raw_handle,
            guard.path,
            root,
            expected_identity=guard.windows_identity,
            expected_size=guard.byte_count,
            allow_delete_pending=False,
        )
        observed = os.lstat(guard.path)
        _validate_open_file(guard.path, guard.stat_result, observed)
        digest, byte_count = _hash_windows_file_handle(raw_handle)
        if digest != guard.content_sha256 or byte_count != guard.byte_count:
            raise GovernedFileError(f"Governed file content changed while being held: {guard.path}")
        final_information = _validate_windows_output_handle(
            raw_handle,
            guard.path,
            root,
            expected_identity=guard.windows_identity,
            expected_size=guard.byte_count,
            allow_delete_pending=False,
        )
        final_stat = os.lstat(guard.path)
        _validate_open_file(guard.path, guard.stat_result, final_stat)
        if _windows_handle_identity(final_information) != guard.windows_identity:
            raise GovernedFileError(
                f"Governed file identity changed while being held: {guard.path}"
            )


def _normalize_cleanup_failure(path: Path, failure: BaseException) -> BaseException:
    """Return an interruption unchanged or a secret-free typed cleanup failure."""
    if not isinstance(failure, Exception):
        failure.add_note(f"Handle-bound cleanup failed for governed output: {path}")
        return failure
    if isinstance(failure, GovernedFileError):
        return failure
    normalized = GovernedFileError(f"Cannot clean failed governed output safely: {path}")
    normalized.__cause__ = failure
    return normalized


def _cleanup_failed_created_path(
    path: Path,
    expected_identity: tuple[int, int] | None,
    root: Path,
) -> BaseException | None:
    """Delete only the expected residue through an identity-bound exclusive handle."""
    owned_handle: _OwnedWindowsHandle | None = None
    primary_error: BaseException | None = None
    try:
        owned_handle = _open_windows_file_for_delete(path)
        if owned_handle is None:
            return None
        handle = _windows_handle_value(owned_handle)
        if expected_identity is None:
            raise GovernedFileError(
                f"Failed governed output identity is unavailable; residue retained: {path}"
            )
        _validate_windows_output_handle(
            handle,
            path,
            root,
            expected_identity=expected_identity,
            allow_delete_pending=False,
        )
        recovered_arming_error = _arm_windows_handle_cleanup(handle)
        if recovered_arming_error is not None:
            primary_error = recovered_arming_error
    except BaseException as exc:
        primary_error = exc
    finally:
        if owned_handle is not None:
            try:
                owned_handle.close()
            except BaseException as close_failure:
                if primary_error is not None:
                    primary_error.add_note(
                        "The handle-bound failed-output cleanup handle also failed to close."
                    )
                    if not isinstance(close_failure, Exception) and isinstance(
                        primary_error, Exception
                    ):
                        close_failure.add_note(str(primary_error))
                        primary_error = close_failure
                else:
                    primary_error = close_failure
    if primary_error is None:
        return None
    return _normalize_cleanup_failure(path, primary_error)


def _create_new_windows_file_handle(path: Path) -> _OwnedCreatedFileHandle:
    """Create one exclusively owned file without a raw-handle ownership transfer."""
    from ctypes import wintypes

    kernel32 = _windows_kernel32()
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
    create_file.restype = _OwnedCreatedFileHandle
    owned_handle = cast(
        _OwnedCreatedFileHandle,
        create_file(
            str(path),
            # Read access is required so publication verification hashes the exact
            # created file through this same exclusive handle.
            0x80000000 | 0x40000000 | 0x00010000 | 0x0080,
            # GENERIC_READ | GENERIC_WRITE | DELETE | READ_ATTRIBUTES
            0,  # exclusive sharing prevents rename and replacement; link count is checked point-in-time
            None,
            1,  # CREATE_NEW
            0x0080,  # FILE_ATTRIBUTE_NORMAL; owner arms a clearable delete disposition
            None,
        ),
    )
    if owned_handle.value is None or owned_handle.value == ctypes.c_void_p(-1).value:
        error = _windows_last_error()
        owned_handle.discard()
        if error in {80, 183}:  # ERROR_FILE_EXISTS | ERROR_ALREADY_EXISTS
            raise FileExistsError(error, "Governed output already exists", str(path))
        raise _windows_error(error)
    return owned_handle


def _write_windows_handle(handle: int, payload: bytes) -> None:
    """Write every payload byte synchronously to a raw Windows handle."""
    from ctypes import wintypes

    kernel32 = _windows_kernel32()
    write_file = kernel32.WriteFile
    write_file.argtypes = (
        wintypes.HANDLE,
        wintypes.LPCVOID,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),
        wintypes.LPVOID,
    )
    write_file.restype = wintypes.BOOL
    offset = 0
    while offset < len(payload):
        chunk = payload[offset : offset + 1024 * 1024]
        buffer = ctypes.create_string_buffer(chunk)
        written = wintypes.DWORD()
        if not write_file(
            wintypes.HANDLE(handle),
            ctypes.cast(buffer, wintypes.LPCVOID),
            len(chunk),
            ctypes.byref(written),
            None,
        ):
            raise _windows_error()
        if written.value == 0 or written.value > len(chunk):
            raise GovernedFileError("Windows returned an invalid governed-output write length.")
        offset += int(written.value)


def _flush_windows_handle(handle: int) -> None:
    """Flush one raw Windows file handle to stable storage."""
    from ctypes import wintypes

    kernel32 = _windows_kernel32()
    flush_file_buffers = kernel32.FlushFileBuffers
    flush_file_buffers.argtypes = (wintypes.HANDLE,)
    flush_file_buffers.restype = wintypes.BOOL
    if not flush_file_buffers(wintypes.HANDLE(handle)):
        raise _windows_error()


def _set_windows_handle_delete_on_close(handle: int, *, enabled: bool) -> None:
    """Set or clear delete-on-close on an opened raw Windows handle."""
    from ctypes import wintypes

    class FileDispositionInformation(ctypes.Structure):
        _fields_ = (("DeleteFile", wintypes.BOOL),)

    kernel32 = _windows_kernel32()
    set_information = kernel32.SetFileInformationByHandle
    set_information.argtypes = (
        wintypes.HANDLE,
        ctypes.c_int,
        wintypes.LPVOID,
        wintypes.DWORD,
    )
    set_information.restype = wintypes.BOOL
    information = FileDispositionInformation(wintypes.BOOL(enabled))
    if not set_information(
        wintypes.HANDLE(handle),
        4,  # FileDispositionInfo
        ctypes.byref(information),
        ctypes.sizeof(information),
    ):
        raise _windows_error()


def _set_windows_delete_on_close(descriptor: int, *, enabled: bool) -> None:
    """Set or clear delete-on-close on an opened Windows descriptor."""
    _set_windows_handle_delete_on_close(_windows_descriptor_handle(descriptor), enabled=enabled)


@contextmanager
def _hold_governed_directory_chain(
    path: str | Path,
    root: Path,
    *,
    create: bool,
    windows_only: bool = False,
) -> Iterator[int | None]:
    """Bind and verify the directory chain, retaining Windows-only handle guarantees on request."""
    if os.name == "posix" and sys.platform == "linux" and not windows_only:
        with linux_directory_fd(path, root, create=create) as fd:
            yield fd
        return
    if os.name != "nt":
        if windows_only:
            raise GovernedFileError("This operation requires the authorized Windows platform.")
        raise GovernedFileError("Governed publication requires Linux or Windows.")

    lexical_path = _governed_lexical_path(path, root)
    lexical_root = Path(os.path.abspath(root))
    try:
        relative = lexical_path.relative_to(lexical_root)
    except ValueError as exc:
        raise GovernedFileError(f"Governed directory escapes the project root: {path}") from exc

    primary_error: BaseException | None = None
    handles: list[int | _OwnedWindowsHandle] = []
    body_started = False
    try:
        current = lexical_root
        for part in (None, *relative.parts):
            if part is not None:
                current /= part
            try:
                handle = _open_windows_directory_handle(current)
            except FileNotFoundError:
                if not create or part is None:
                    raise GovernedFileError(
                        f"Required governed directory does not exist: {current}"
                    ) from None
                with suppress(FileExistsError):
                    os.mkdir(current, 0o700)
                handle = _open_windows_directory_handle(current)
            handles.append(handle)
            _validate_windows_directory_handle(_windows_handle_value(handle), current, lexical_root)
        body_started = True
        yield None
    except BaseException as exc:
        primary_error = exc
        if body_started or isinstance(exc, GovernedFileError):
            raise
        if isinstance(exc, OSError):
            raise GovernedFileError(
                f"Cannot hold governed directory chain safely: {lexical_path}"
            ) from exc
        raise
    finally:
        _release_windows_handles(
            handles,
            failure_message=f"Cannot release governed directory chain safely: {lexical_path}",
            primary_error=primary_error,
        )


def _check_linux_location(descriptor: int, expected: Path) -> None:
    """Detect a directory rename even if another inode now occupies its old name."""
    if os.readlink(f"/proc/self/fd/{descriptor}") != str(expected):
        raise GovernedFileError(f"Governed directory changed location: {expected}")


def _linux_directory_flags() -> int:
    directory_flag: int | None = getattr(os, "O_DIRECTORY", None)
    nofollow_flag: int | None = getattr(os, "O_NOFOLLOW", None)
    if directory_flag is None or nofollow_flag is None:
        raise GovernedFileError("Safe directory traversal requires O_DIRECTORY and O_NOFOLLOW.")
    return os.O_RDONLY | directory_flag | nofollow_flag


@contextmanager
def linux_directory_fd(path: str | Path, root: Path, *, create: bool = False) -> Iterator[int]:
    """Walk beneath root without following links. Use the fd for all child operations.

    Linux directory descriptors bind the inode, but do not prevent renames.
    Check location before and after use as well as anchoring each lookup to its
    open parent. Never create the project root itself.
    """
    directory = _governed_lexical_path(path, root)
    current = Path(os.path.abspath(root))
    flags = _linux_directory_flags()
    with ExitStack() as stack:
        try:
            fd = os.open(current, flags)
            stack.callback(os.close, fd)
            _check_linux_location(fd, current)
            for name in directory.relative_to(current).parts:
                current /= name
                try:
                    child = os.open(name, flags, dir_fd=fd)
                except FileNotFoundError:
                    if not create:
                        raise
                    with suppress(FileExistsError):
                        os.mkdir(name, 0o700, dir_fd=fd)
                        os.fsync(fd)
                    child = os.open(name, flags, dir_fd=fd)
                stack.callback(os.close, child)
                fd = child
                _check_linux_location(fd, current)
        except OSError as exc:
            raise GovernedFileError(f"Cannot open governed directory safely: {current}") from exc
        yield fd
        _check_linux_location(fd, directory)


def ensure_governed_directory(path: str | Path, root: Path) -> Path:
    """Create a governed directory chain without following replaceable ancestors."""
    lexical_path = _governed_lexical_path(path, root)
    with _hold_governed_directory_chain(lexical_path, root, create=True):
        pass
    return lexical_path


@contextmanager
def hold_governed_directory(path: str | Path, root: Path) -> Iterator[None]:
    """Hold the existing directory chain and verify its location during inspection."""
    with _hold_governed_directory_chain(path, root, create=False):
        yield


def _directory_entry_identity(stat_result: os.stat_result) -> tuple[int, int, int, bool]:
    """Return identity and reparse state for one inventoried directory entry."""
    return (*_file_identity(stat_result), is_reparse_stat(stat_result))


def _read_directory_inventory(
    path: Path,
    *,
    excluded_child_names: Collection[str] = (),
) -> _GovernedDirectoryInventory:
    """Capture a name-stable child inventory without inspecting opaque children."""
    excluded = frozenset(name.casefold() for name in excluded_child_names)
    names = tuple(sorted(os.listdir(path)))
    entries = tuple(
        GovernedDirectoryEntry(name=name, path=path / name, stat_result=os.lstat(path / name))
        for name in names
        if name.casefold() not in excluded
    )
    return _GovernedDirectoryInventory(
        names=names,
        entries=entries,
        excluded_child_names=excluded,
    )


def _bound_inventory(
    path: Path, excluded_child_names: frozenset[str], directory_fd: int | None
) -> _GovernedDirectoryInventory:
    """Read names and metadata through the retained directory on Linux."""
    if directory_fd is None:
        return _read_directory_inventory(path, excluded_child_names=excluded_child_names)

    _check_linux_location(directory_fd, path)
    names = tuple(sorted(os.listdir(f"/proc/self/fd/{directory_fd}")))
    entries = tuple(
        GovernedDirectoryEntry(
            name=name,
            path=path / name,
            stat_result=os.stat(name, dir_fd=directory_fd, follow_symlinks=False),
        )
        for name in names
        if name.casefold() not in excluded_child_names
    )
    return _GovernedDirectoryInventory(names, entries, excluded_child_names, directory_fd)


def _revalidate_directory_inventories(
    inventories: dict[Path, _GovernedDirectoryInventory],
) -> None:
    """Require every retained directory inventory to remain identity-stable."""
    for directory, expected in inventories.items():
        observed = _bound_inventory(directory, expected.excluded_child_names, expected.directory_fd)
        if observed.names != expected.names:
            raise GovernedFileError(
                f"Governed directory inventory changed during inspection: {directory}"
            )
        for expected_entry, observed_entry in zip(
            expected.entries,
            observed.entries,
            strict=True,
        ):
            if _directory_entry_identity(expected_entry.stat_result) != _directory_entry_identity(
                observed_entry.stat_result
            ):
                raise GovernedFileError(
                    f"Governed directory entry changed during inspection: {expected_entry.path}"
                )


@contextmanager
def hold_governed_directory_inventory(
    path: str | Path,
    root: Path,
    *,
    recursive: bool = False,
    skip_root_directory_names: Collection[str] = (),
    skip_relative_directory_paths: Collection[str] = (),
    skip_relative_file_paths: Collection[str] = (),
    hold_regular_files: bool = False,
    revalidate_on_exit: bool = True,
) -> Iterator[tuple[GovernedDirectoryEntry, ...]]:
    """Hold a stable governed directory inventory while a caller consumes it.

    The parent chain and every inventoried real directory remain handle-bound until
    the outer context exits. A recursive inventory retains the complete tree at once,
    preventing replacement on Windows and detecting it on Linux. Default exit
    revalidation also detects namespace membership changes, including later additions.
    Explicit relative-directory exclusions remain visible only in their parent's
    name-set. They are never statted, materialized as entries, opened, or descended
    into, while parent-name revalidation still detects their insertion, removal, or
    rename.
    Explicit relative-file exclusions remain inventoried and namespace-revalidated,
    but are not retained as unique-file handles. They are reserved for callers that
    separately authenticate a narrowly enumerated legacy alias exception.
    The Windows-only ``hold_regular_files`` mode additionally retains regular files
    with write/delete sharing denied. Exact files and inventories are revalidated
    before release unless a caller explicitly selects retention-only mode after an
    independent validation guard has already linearized the inspected namespace.
    """
    if type(hold_regular_files) is not bool:
        raise GovernedFileError("Governed file-retention mode is invalid.")
    if type(revalidate_on_exit) is not bool:
        raise GovernedFileError("Governed inventory revalidation mode is invalid.")
    lexical_path = _governed_lexical_path(path, root)
    lexical_root = Path(os.path.abspath(root))
    skipped_root_names = frozenset(skip_root_directory_names)
    skipped_relative_parts: set[tuple[str, ...]] = set()
    for raw_relative in skip_relative_directory_paths:
        if not isinstance(raw_relative, str) or not raw_relative:
            raise GovernedFileError("Governed inventory excluded path is invalid.")
        relative = PurePath(raw_relative.replace("\\", "/"))
        if relative.is_absolute() or ".." in relative.parts or not relative.parts:
            raise GovernedFileError("Governed inventory excluded path is invalid.")
        skipped_relative_parts.add(tuple(part.casefold() for part in relative.parts))
    skipped_file_parts: set[tuple[str, ...]] = set()
    for raw_relative in skip_relative_file_paths:
        if not isinstance(raw_relative, str) or not raw_relative:
            raise GovernedFileError("Governed inventory excluded file path is invalid.")
        relative = PurePath(raw_relative.replace("\\", "/"))
        if relative.is_absolute() or ".." in relative.parts or not relative.parts:
            raise GovernedFileError("Governed inventory excluded file path is invalid.")
        skipped_file_parts.add(tuple(part.casefold() for part in relative.parts))
    directory_handles: list[int | _OwnedWindowsHandle] = []
    file_handles: list[int | _OwnedWindowsHandle] = []
    file_guards: list[_GovernedFileGuard] = []
    inventories: dict[Path, _GovernedDirectoryInventory] = {}
    entries: list[GovernedDirectoryEntry] = []
    body_started = False
    primary_error: BaseException | None = None

    with (
        _hold_governed_directory_chain(
            lexical_path, lexical_root, create=False, windows_only=hold_regular_files
        ) as root_fd,
        ExitStack() as child_fds,
    ):
        try:
            pending = [(lexical_path, root_fd)]
            while pending:
                current, current_fd = pending.pop()
                current_relative_parts = tuple(
                    part.casefold() for part in current.relative_to(lexical_path).parts
                )
                excluded_child_names = frozenset(
                    prefix[-1]
                    for prefix in skipped_relative_parts
                    if len(prefix) == len(current_relative_parts) + 1
                    and prefix[:-1] == current_relative_parts
                )
                current_inventory = _bound_inventory(current, excluded_child_names, current_fd)
                inventories[current] = current_inventory
                current_entries = current_inventory.entries
                entries.extend(current_entries)
                for entry in current_entries:
                    relative_parts = tuple(
                        part.casefold() for part in entry.path.relative_to(lexical_path).parts
                    )
                    excluded = any(
                        relative_parts[: len(prefix)] == prefix for prefix in skipped_relative_parts
                    )
                    if excluded:
                        continue
                    if (
                        hold_regular_files
                        and relative_parts not in skipped_file_parts
                        and not is_reparse_stat(entry.stat_result)
                        and stat.S_ISREG(entry.stat_result.st_mode)
                    ):
                        file_handle = _open_windows_file_guard(entry.path)
                        file_handles.append(file_handle)
                        file_guards.append(
                            _capture_governed_file_guard(entry, file_handle, lexical_root)
                        )
                    if is_reparse_stat(entry.stat_result) or not stat.S_ISDIR(
                        entry.stat_result.st_mode
                    ):
                        continue
                    child_fd = None
                    if current_fd is None:
                        handle = _open_windows_directory_handle(entry.path)
                        directory_handles.append(handle)
                        _validate_windows_directory_handle(
                            _windows_handle_value(handle), entry.path, lexical_root
                        )
                        observed = os.lstat(entry.path)
                    else:
                        child_fd = os.open(entry.name, _linux_directory_flags(), dir_fd=current_fd)
                        child_fds.callback(os.close, child_fd)
                        _check_linux_location(child_fd, entry.path)
                        observed = os.fstat(child_fd)
                    if _directory_entry_identity(entry.stat_result) != _directory_entry_identity(
                        observed
                    ):
                        raise GovernedFileError(
                            f"Governed directory entry changed while being held: {entry.path}"
                        )
                    if recursive and (
                        current != lexical_path or entry.name not in skipped_root_names
                    ):
                        pending.append((entry.path, child_fd))

            body_started = True
            body_error: BaseException | None = None
            try:
                yield tuple(entries)
            except BaseException as exc:
                body_error = exc
                raise
            finally:
                try:
                    if revalidate_on_exit:
                        if hold_regular_files:
                            _revalidate_governed_file_guards(file_guards, lexical_root)
                        _revalidate_directory_inventories(inventories)
                except (GovernedFileError, OSError) as exc:
                    inventory_error = (
                        exc
                        if isinstance(exc, GovernedFileError)
                        else GovernedFileError(
                            f"Cannot revalidate governed directory inventory: {lexical_path}"
                        )
                    )
                    if inventory_error is not exc:
                        inventory_error.__cause__ = exc
                    if body_error is not None:
                        body_error.add_note(str(inventory_error))
                    else:
                        raise inventory_error from exc
        except BaseException as exc:
            if isinstance(exc, OSError) and not body_started:
                normalized = GovernedFileError(
                    f"Cannot hold governed directory inventory safely: {lexical_path}"
                )
                primary_error = normalized
                raise normalized from exc
            primary_error = exc
            raise
        finally:
            _release_windows_handles(
                [*directory_handles, *file_handles],
                failure_message=(
                    f"Cannot release governed directory inventory safely: {lexical_path}"
                ),
                primary_error=primary_error,
            )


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


@contextmanager
def _hold_windows_safe_read_guard(
    path: Path,
    expected: os.stat_result,
    root: Path,
) -> Iterator[None]:
    """Deny concurrent Windows writes/deletes for one complete governed read."""
    if os.name != "nt":
        yield
        return

    guard: _OwnedWindowsHandle | None = None
    primary_error: BaseException | None = None
    body_started = False
    try:
        guard = _open_windows_file_guard(path)
        raw_handle = _windows_handle_value(guard)
        information = _validate_windows_output_handle(
            raw_handle,
            path,
            root,
            allow_delete_pending=False,
        )
        observed = os.lstat(path)
        _validate_open_file(path, expected, observed)
        if information.file_size != observed.st_size:
            raise GovernedFileError(f"Governed file size changed before safe read: {path}")

        body_started = True
        body_error: BaseException | None = None
        try:
            yield
        except BaseException as exc:
            body_error = exc
            raise
        finally:
            try:
                final_information = _validate_windows_output_handle(
                    raw_handle,
                    path,
                    root,
                    expected_identity=_windows_handle_identity(information),
                    expected_size=information.file_size,
                    allow_delete_pending=False,
                )
                final_stat = os.lstat(path)
                _validate_open_file(path, observed, final_stat)
                if final_information.file_size != final_stat.st_size:
                    raise GovernedFileError(f"Governed file size changed during safe read: {path}")
            except (GovernedFileError, OSError) as exc:
                guard_error = (
                    exc
                    if isinstance(exc, GovernedFileError)
                    else GovernedFileError(f"Cannot revalidate governed read guard: {path}")
                )
                if guard_error is not exc:
                    guard_error.__cause__ = exc
                if body_error is not None:
                    body_error.add_note(str(guard_error))
                else:
                    raise guard_error from exc
    except BaseException as exc:
        if isinstance(exc, OSError) and not body_started:
            normalized = GovernedFileError(f"Cannot retain governed file safely: {path}")
            primary_error = normalized
            raise normalized from exc
        primary_error = exc
        raise
    finally:
        if guard is not None:
            _release_windows_handles(
                [guard],
                failure_message=f"Cannot release governed read guard safely: {path}",
                primary_error=primary_error,
            )


@overload
def safe_read_bytes(path: str | Path, root: Path, *, required: Literal[True] = True) -> bytes: ...


@overload
def safe_read_bytes(path: str | Path, root: Path, *, required: Literal[False]) -> bytes | None: ...


def safe_read_bytes(path: str | Path, root: Path, *, required: bool = True) -> bytes | None:
    """Read a governed file under retained path, identity, and mutation guards."""
    lexical_path = _governed_lexical_path(path, root)
    inspection: tuple[Path, os.stat_result] | None = None
    try:
        inspection = _inspect_regular_file_with_identity(lexical_path, root, required=required)
        if inspection is None:
            return None
        _, inspected_stat = inspection
        directory_guard: AbstractContextManager[int | None] = (
            _hold_governed_directory_chain(lexical_path.parent, root, create=False)
            if os.name == "nt"
            else nullcontext()
        )
        with directory_guard:
            if os.name == "nt":
                retained_inspection = _inspect_regular_file_with_identity(
                    lexical_path,
                    root,
                    required=True,
                )
                if retained_inspection is None:
                    raise GovernedFileError(
                        f"Governed file disappeared before safe read: {lexical_path}"
                    )
                _, retained_stat = retained_inspection
                _validate_open_file(lexical_path, inspected_stat, retained_stat)
                inspected_stat = retained_stat

            with _hold_windows_safe_read_guard(lexical_path, inspected_stat, root):
                descriptor: int | None = None
                primary_error: BaseException | None = None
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
                        raise GovernedFileError(
                            f"Governed file became a reparse point: {lexical_path}"
                        )
                    _validate_open_file(lexical_path, opened, path_after_open)

                    chunks: list[bytes] = []
                    while chunk := os.read(descriptor, 1024 * 1024):
                        chunks.append(chunk)

                    opened_after_read = os.fstat(descriptor)
                    path_after_read = os.lstat(lexical_path)
                    _validate_open_file(lexical_path, opened, opened_after_read)
                    if _content_identity(opened) != _content_identity(opened_after_read):
                        raise GovernedFileError(
                            f"Governed file changed while being read: {lexical_path}"
                        )
                    if is_reparse_stat(path_after_read):
                        raise GovernedFileError(
                            f"Governed file became a reparse point: {lexical_path}"
                        )
                    _validate_open_file(lexical_path, opened, path_after_read)
                    result = b"".join(chunks)
                except GovernedFileError as exc:
                    primary_error = exc
                    raise
                except OSError as exc:
                    normalized = GovernedFileError(
                        f"Cannot read governed file safely: {lexical_path}"
                    )
                    primary_error = normalized
                    raise normalized from exc
                except BaseException as exc:
                    primary_error = exc
                    raise
                finally:
                    if descriptor is not None:
                        try:
                            os.close(descriptor)
                        except BaseException as exc:
                            if isinstance(exc, Exception):
                                close_error: BaseException = GovernedFileError(
                                    f"Cannot close governed file safely: {lexical_path}"
                                )
                                close_error.__cause__ = exc
                            else:
                                close_error = exc
                            if primary_error is None:
                                raise close_error from None
                            if not isinstance(close_error, Exception) and isinstance(
                                primary_error, Exception
                            ):
                                close_error.add_note(
                                    "An earlier governed read also failed "
                                    f"({type(primary_error).__name__})."
                                )
                                raise close_error from None
                            if isinstance(close_error, Exception):
                                primary_error.add_note(str(close_error))
                            else:
                                primary_error.add_note(
                                    "The governed file descriptor also had a close interruption."
                                )
                return result
    except GovernedFileError:
        raise
    except PathContainmentError as exc:
        if inspection is not None:
            raise GovernedFileError(f"Governed file changed location: {lexical_path}") from exc
        raise GovernedFileError(f"Unsafe governed file: {lexical_path}") from exc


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


def _merge_transaction_failure(
    primary: BaseException,
    cleanup: BaseException | None,
    *,
    prior_label: str,
) -> BaseException:
    """Preserve an interruption while retaining both transaction failures."""
    if cleanup is None:
        return primary
    if not isinstance(cleanup, Exception) and isinstance(primary, Exception):
        cleanup.add_note(f"An earlier {prior_label} also failed ({type(primary).__name__}).")
        return cleanup
    if isinstance(cleanup, Exception):
        primary.add_note(str(cleanup))
    else:
        primary.add_note(
            f"The transaction cleanup also had an interruption ({type(cleanup).__name__})."
        )
    return primary


@dataclass(slots=True)
class _GovernedCreatedFileTransaction:
    """One exact create-once file retained exclusively until commit or rollback.

    Delete-on-close remains armed while the transaction is live.  The file is
    verified through its original Windows handle, and rollback is therefore bound
    to the created file's volume/file-index identity rather than only its pathname
    or content digest.
    """

    path: Path
    root: Path
    content_sha256: str
    byte_count: int
    windows_identity: tuple[int, int] | None
    _owned_handle: _OwnedCreatedFileHandle | None
    _directory_guard: AbstractContextManager[int | None] | None
    _committed: bool = False
    _finished: bool = False

    @property
    def committed(self) -> bool:
        """Return whether the created file crossed its native commit point."""
        return self._committed

    def _live_handle(self) -> int:
        if self._finished or self._owned_handle is None:
            raise GovernedFileError(f"Governed output transaction is not live: {self.path}")
        return _windows_handle_value(self._owned_handle)

    def _validate_exact(self) -> None:
        """Revalidate identity, path, size, and bytes through the created handle."""
        if self.windows_identity is None:
            raise GovernedFileError(f"Governed output identity is unavailable: {self.path}")
        handle = self._live_handle()
        _validate_windows_output_handle(
            handle,
            self.path,
            self.root,
            expected_identity=self.windows_identity,
            expected_size=self.byte_count,
            allow_delete_pending=True,
        )
        digest, byte_count = _hash_windows_file_handle(handle)
        _validate_windows_output_handle(
            handle,
            self.path,
            self.root,
            expected_identity=self.windows_identity,
            expected_size=self.byte_count,
            allow_delete_pending=True,
        )
        if digest != self.content_sha256 or byte_count != self.byte_count:
            raise GovernedFileError(
                f"Governed output content changed before publication: {self.path}"
            )

    def _release_directory_guard(self) -> None:
        guard = self._directory_guard
        self._directory_guard = None
        if guard is not None:
            guard.__exit__(None, None, None)

    def _cleanup_failure(self) -> BaseException | None:
        """Best-effort exact rollback; never delete a replacement file."""
        failures: list[BaseException] = []
        owner = self._owned_handle
        if owner is not None and not _windows_handle_is_closed(owner):
            try:
                recovered_arming_error = _arm_windows_handle_cleanup(_windows_handle_value(owner))
                owner._cleanup_armed = True
                if recovered_arming_error is not None:
                    failures.append(recovered_arming_error)
            except BaseException as exc:
                failures.append(exc)
            try:
                owner.close()
            except BaseException as exc:
                failures.append(exc)
                # If close was interrupted before ownership transferred, retry once.
                if not _windows_handle_is_closed(owner):
                    try:
                        owner.close()
                    except BaseException as retry_failure:
                        failures.append(retry_failure)
            if _windows_handle_is_closed(owner):
                self._owned_handle = None

        # A close can succeed and then report an injected/deferred failure after
        # deletion was disarmed. Recover by pathname only after checking the exact
        # Windows identity captured from the original created handle.
        if self._owned_handle is None:
            cleanup_error = _cleanup_failed_created_path(
                self.path,
                self.windows_identity,
                self.root,
            )
            if cleanup_error is not None:
                failures.append(cleanup_error)

        try:
            self._release_directory_guard()
        except BaseException as exc:
            failures.append(exc)

        self._finished = self._owned_handle is None and self._directory_guard is None
        if not failures:
            return None
        interruption = next(
            (failure for failure in failures if not isinstance(failure, Exception)),
            None,
        )
        if interruption is not None:
            for failure in failures:
                if failure is not interruption:
                    detail = str(failure) if isinstance(failure, Exception) else ""
                    interruption.add_note(
                        "An additional transaction cleanup failure occurred "
                        f"({type(failure).__name__})"
                        f"{f': {detail}' if detail else '.'}"
                    )
            return interruption
        normalized = _normalize_cleanup_failure(self.path, failures[0])
        for failure in failures[1:]:
            normalized.add_note(
                f"An additional transaction cleanup failure occurred ({type(failure).__name__})."
            )
        return normalized

    def rollback(self) -> None:
        """Delete only this transaction's exact created file and release its guards."""
        if self._committed or self._finished:
            return
        cleanup = self._cleanup_failure()
        if cleanup is not None:
            raise cleanup from None

    def commit(self) -> Path:
        """Publish only after final same-handle verification and clean guard release."""
        if self._finished:
            raise GovernedFileError(f"Governed output transaction is not live: {self.path}")
        try:
            self._validate_exact()
            # Retain the exclusive, deletion-armed file while its directory guard
            # closes. Any directory-close failure can still roll back this identity.
            self._release_directory_guard()
            self._validate_exact()
            _set_windows_handle_delete_on_close(self._live_handle(), enabled=False)
        except BaseException as exc:
            if isinstance(exc, (OSError, ValueError)) and not isinstance(exc, GovernedFileError):
                primary: BaseException = GovernedFileError(
                    f"Cannot create governed output file: {self.path}"
                )
                primary.__cause__ = exc
            else:
                primary = exc
            cleanup = self._cleanup_failure()
            raise _merge_transaction_failure(
                primary,
                cleanup,
                prior_label="governed publication",
            ) from None

        owner = self._owned_handle
        if owner is None:
            raise GovernedFileError(f"Governed output transaction lost ownership: {self.path}")

        def acknowledge_commit() -> None:
            # This callback runs inside the native-close SIGINT deferral. Mark
            # the transaction terminal before a pending interruption can be
            # delivered or any pathname rollback can be attempted.
            self._committed = True
            self._finished = True
            self._owned_handle = None

        try:
            owner.close(closed_callback=acknowledge_commit)
        except BaseException as exc:
            if self._committed or _windows_handle_is_closed(owner):
                # The native CloseHandle callback is the commit linearization
                # point. Once it has succeeded, pathname rollback would race a
                # later reader, rename, or replacement and could no longer prove
                # that it removed this transaction's exact file. A deferred
                # interruption or injected post-close error therefore occurred
                # after an irrevocably successful commit.
                self._owned_handle = None
                self._finished = True
                self._committed = True
                return self.path
            if isinstance(exc, Exception):
                primary = GovernedFileError(f"Cannot close governed output file: {self.path}")
                primary.__cause__ = exc
            else:
                primary = exc
            cleanup = self._cleanup_failure()
            raise _merge_transaction_failure(
                primary,
                cleanup,
                prior_label="governed close",
            ) from None

        if not self._committed:
            raise GovernedFileError(
                f"Governed output close was not acknowledged safely: {self.path}"
            )
        return self.path

    def __del__(self) -> None:
        with suppress(BaseException):
            if not self._committed and not self._finished:
                self._cleanup_failure()


def _stage_new_bytes(
    path: str | Path,
    payload: bytes,
    root: Path,
) -> _GovernedCreatedFileTransaction:
    """Create, verify, and retain one deletion-armed governed output transaction."""
    if type(payload) is not bytes:
        raise GovernedFileError("Governed output payload must be exact bytes.")
    lexical_path = _governed_lexical_path(path, root)
    directory_guard = _hold_governed_directory_chain(
        lexical_path.parent,
        root,
        create=False,
        windows_only=True,
    )
    directory_guard.__enter__()
    transaction: _GovernedCreatedFileTransaction | None = None
    try:
        owner = _create_new_windows_file_handle(lexical_path)
        transaction = _GovernedCreatedFileTransaction(
            path=lexical_path,
            root=root,
            content_sha256=hashlib.sha256(payload).hexdigest().upper(),
            byte_count=len(payload),
            windows_identity=None,
            _owned_handle=owner,
            _directory_guard=directory_guard,
        )
        opened = _validate_windows_output_handle(
            _windows_handle_value(owner),
            lexical_path,
            root,
            allow_delete_pending=True,
        )
        transaction.windows_identity = _windows_handle_identity(opened)
        owner.arm_for_publication()
        _write_windows_handle(_windows_handle_value(owner), payload)
        _flush_windows_handle(_windows_handle_value(owner))
        transaction._validate_exact()
        return transaction
    except BaseException as exc:
        if isinstance(exc, FileExistsError):
            primary: BaseException = exc
        elif isinstance(exc, GovernedFileError):
            primary = exc
        elif isinstance(exc, (OSError, ValueError)):
            primary = GovernedFileError(f"Cannot create governed output file: {lexical_path}")
            primary.__cause__ = exc
        else:
            primary = exc

        cleanup: BaseException | None = None
        if transaction is not None:
            cleanup = transaction._cleanup_failure()
        else:
            try:
                directory_guard.__exit__(None, None, None)
            except BaseException as cleanup_exc:
                cleanup = cleanup_exc
        raise _merge_transaction_failure(
            primary,
            cleanup,
            prior_label="governed write",
        ) from None


def _write_new_linux_file(path: Path, payload: bytes, root: Path) -> Path:
    """Verify a private, unnamed file before atomically creating its sole name.

    O_TMPFILE avoids staging names that could be swapped or left behind on
    interruption. Linking the fd fails atomically if another writer won.
    """
    if type(payload) is not bytes:
        raise GovernedFileError("Governed output payload must be exact bytes.")
    if not hasattr(os, "O_TMPFILE"):
        raise GovernedFileError("Unnamed output files require Linux.")
    try:
        with linux_directory_fd(path.parent, root) as parent:
            fd = os.open(".", os.O_TMPFILE | os.O_RDWR, 0o600, dir_fd=parent)
            with os.fdopen(fd, "w+b") as staged:
                staged.write(payload)
                staged.flush()
                os.fsync(fd)
                staged.seek(0)
                if staged.read(len(payload) + 1) != payload or os.fstat(fd).st_nlink != 0:
                    raise GovernedFileError(f"Governed output verification failed: {path}")
                _check_linux_location(parent, path.parent)
                os.link(f"/proc/self/fd/{fd}", path.name, dst_dir_fd=parent, follow_symlinks=True)
                os.fsync(parent)
                published = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
                _validate_open_file(path, os.fstat(fd), published)
    except FileExistsError as exc:
        raise FileExistsError(exc.errno, "Governed output already exists", str(path)) from exc
    except (OSError, ValueError) as exc:
        raise GovernedFileError(f"Cannot create governed output file: {path}") from exc
    return path


def safe_write_new_bytes(path: str | Path, payload: bytes, root: Path) -> Path:
    """Create and atomically commit one verified, create-once governed file."""
    if sys.platform == "linux":
        return _write_new_linux_file(_governed_lexical_path(path, root), payload, root)
    else:
        return _stage_new_bytes(path, payload, root).commit()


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


def resolve_project_path_lexically(value: str | Path, root: Path) -> Path:
    """Return a contained absolute path without inspecting filesystem components."""
    raw = str(value)
    windows_path = PureWindowsPath(raw)
    if windows_path.anchor.startswith("\\\\"):
        raise PathContainmentError(f"UNC paths are not permitted: {value}")
    if windows_path.drive and os.name != "nt":
        raise PathContainmentError(f"Drive-qualified path escapes the project root: {value}")
    if ".." in PurePath(raw.replace("\\", "/")).parts:
        raise PathContainmentError(f"Parent-directory traversal is not permitted: {value}")

    candidate = Path(raw)
    if not candidate.is_absolute():
        candidate = root / candidate
    candidate = Path(os.path.abspath(candidate))
    if not _is_within(candidate, root):
        raise PathContainmentError(f"Path escapes the project root: {value}")

    return candidate


def resolve_project_path(
    value: str | Path,
    root: Path,
    *,
    require_exists: bool = False,
) -> Path:
    """Resolve a relative or in-root absolute path without permitting an escape."""
    candidate = resolve_project_path_lexically(value, root)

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
