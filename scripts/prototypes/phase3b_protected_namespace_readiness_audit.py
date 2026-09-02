"""Non-mutating Stage A protected-namespace readiness audit.

Only ``run`` opens host directory objects.  It opens exactly ``C:\\``, then
the single ``Projects`` component relative to the retained root handle, then
the single MRIE-root component relative to the retained parent handle.  Every
handle requests only ``READ_CONTROL | FILE_READ_ATTRIBUTES`` and shares read,
write, and delete access.  No directory child is enumerated and no file content
is read.
"""

from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import ntpath
import os
import re
import struct
import sys
from collections.abc import Iterable, Sequence
from ctypes import wintypes
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

EXPECTED_PROJECT_ROOT: Final = Path(r"C:\Projects\Market Rotation Intelligence Engine")
PROJECT_ROOT: Final = Path(os.path.abspath(__file__)).parents[2]
PROPOSAL_PATH: Final = (
    PROJECT_ROOT / "docs" / "manifests" / "phase3b_protected_namespace_role_gate_proposal.md"
)
AUTHORIZATION_PATH: Final = (
    PROJECT_ROOT
    / "docs"
    / "manifests"
    / "phase3b_protected_namespace_readiness_audit_authorization.md"
)
EXECUTION_FREEZE_PATH: Final = (
    PROJECT_ROOT
    / "docs"
    / "manifests"
    / "phase3b_protected_namespace_readiness_audit_execution_freeze.md"
)
TEST_PATH: Final = PROJECT_ROOT / "tests" / "test_phase3b_protected_namespace_readiness_audit.py"
EXACT_PATHS: Final = (
    ("host_volume_root", "C:\\"),
    ("project_parent", r"C:\Projects"),
    ("mrie_root", r"C:\Projects\Market Rotation Intelligence Engine"),
)
RELATIVE_COMPONENTS: Final = ("Projects", "Market Rotation Intelligence Engine")

AUDIT_ID_PATTERN: Final = re.compile(r"^namespace-readiness-[0-9]{8}t[0-9]{6}z-[0-9a-f]{8}$")
SHA256_PATTERN: Final = re.compile(r"^[A-F0-9]{64}$")
COMMIT_PATTERN: Final = re.compile(r"^[0-9a-f]{40}$")

# Exact read-only metadata access and all-share open policy.
FILE_READ_ATTRIBUTES: Final = 0x00000080
READ_CONTROL: Final = 0x00020000
OPEN_ACCESS: Final = FILE_READ_ATTRIBUTES | READ_CONTROL
FILE_SHARE_READ: Final = 0x00000001
FILE_SHARE_WRITE: Final = 0x00000002
FILE_SHARE_DELETE: Final = 0x00000004
OPEN_SHARE: Final = FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE
OPEN_EXISTING: Final = 3
FILE_FLAG_BACKUP_SEMANTICS: Final = 0x02000000
FILE_FLAG_OPEN_REPARSE_POINT: Final = 0x00200000
ROOT_OPEN_FLAGS: Final = FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT

# NtCreateFile options.  No backup intent and no synchronous option/extra
# SYNCHRONIZE access are requested.
FILE_OPEN: Final = 1
FILE_DIRECTORY_FILE: Final = 0x00000001
FILE_OPEN_REPARSE_POINT: Final = 0x00200000
RELATIVE_OPEN_OPTIONS: Final = FILE_DIRECTORY_FILE | FILE_OPEN_REPARSE_POINT
OBJ_CASE_INSENSITIVE: Final = 0x00000040

FILE_ATTRIBUTE_DIRECTORY: Final = 0x00000010
FILE_ATTRIBUTE_REPARSE_POINT: Final = 0x00000400
DRIVE_FIXED: Final = 3

# Directory/file rights that can contribute to namespace or security mutation.
FILE_ADD_FILE: Final = 0x00000002
FILE_ADD_SUBDIRECTORY: Final = 0x00000004
FILE_WRITE_EA: Final = 0x00000010
FILE_DELETE_CHILD: Final = 0x00000040
FILE_WRITE_ATTRIBUTES: Final = 0x00000100
DELETE: Final = 0x00010000
WRITE_DAC: Final = 0x00040000
WRITE_OWNER: Final = 0x00080000
GENERIC_ALL: Final = 0x10000000
GENERIC_EXECUTE: Final = 0x20000000
GENERIC_WRITE: Final = 0x40000000
GENERIC_READ: Final = 0x80000000
FILE_GENERIC_READ: Final = 0x00120089
FILE_GENERIC_WRITE: Final = 0x00120116
FILE_GENERIC_EXECUTE: Final = 0x001200A0
FILE_ALL_ACCESS: Final = 0x001F01FF

DANGEROUS_RIGHTS: Final = {
    "ADD_FILE_OR_WRITE_DATA": FILE_ADD_FILE,
    "ADD_SUBDIRECTORY_OR_APPEND_DATA": FILE_ADD_SUBDIRECTORY,
    "WRITE_EA": FILE_WRITE_EA,
    "DELETE_CHILD": FILE_DELETE_CHILD,
    "WRITE_ATTRIBUTES": FILE_WRITE_ATTRIBUTES,
    "DELETE": DELETE,
    "WRITE_DAC": WRITE_DAC,
    "WRITE_OWNER": WRITE_OWNER,
}

# Conservative superset of broad groups a future standard local Reader could
# receive under the only Stage-A-eligible launch shapes: local interactive,
# local console, or local batch.  Service, remote-interactive, and network
# launches are outside this readiness result and require a new/expanded audit.
# Stage B must still inspect the exact future token.
PLANNED_READER_SIDS: Final = frozenset(
    {
        "S-1-1-0",  # Everyone
        "S-1-2-0",  # LOCAL
        "S-1-2-1",  # CONSOLE LOGON
        "S-1-5-3",  # BATCH
        "S-1-5-4",  # INTERACTIVE
        "S-1-5-11",  # Authenticated Users
        "S-1-5-15",  # This Organization
        "S-1-5-32-545",  # BUILTIN\Users
        "S-1-5-113",  # Local account
    }
)

# Security descriptor, ACE, and token constants.
SE_DACL_PRESENT: Final = 0x0004
SE_DACL_PROTECTED: Final = 0x1000
SE_SELF_RELATIVE: Final = 0x8000
OWNER_SECURITY_INFORMATION: Final = 0x00000001
DACL_SECURITY_INFORMATION: Final = 0x00000004
SE_FILE_OBJECT: Final = 1
ACCESS_ALLOWED_ACE_TYPE: Final = 0x00
ACCESS_DENIED_ACE_TYPE: Final = 0x01
OBJECT_INHERIT_ACE: Final = 0x01
CONTAINER_INHERIT_ACE: Final = 0x02
NO_PROPAGATE_INHERIT_ACE: Final = 0x04
INHERIT_ONLY_ACE: Final = 0x08
INHERITED_ACE: Final = 0x10
KNOWN_ACE_FLAGS: Final = (
    OBJECT_INHERIT_ACE
    | CONTAINER_INHERIT_ACE
    | NO_PROPAGATE_INHERIT_ACE
    | INHERIT_ONLY_ACE
    | INHERITED_ACE
)

TOKEN_QUERY: Final = 0x0008
TOKEN_DUPLICATE: Final = 0x0002
TOKEN_USER_CLASS: Final = 1
TOKEN_GROUPS_CLASS: Final = 2
TOKEN_ELEVATION_CLASS: Final = 20
TOKEN_INTEGRITY_LEVEL_CLASS: Final = 25
SECURITY_IMPERSONATION: Final = 2
SECURITY_MANDATORY_MEDIUM_RID: Final = 0x2000
ERROR_INSUFFICIENT_BUFFER: Final = 122
FILE_ATTRIBUTE_TAG_INFO_CLASS: Final = 9
FILE_ID_INFO_CLASS: Final = 18
VOLUME_NAME_DOS: Final = 0x0
VOLUME_NAME_GUID: Final = 0x1
FILE_NAME_NORMALIZED: Final = 0x0


class AuditError(RuntimeError):
    """Fail-closed error carrying only stable, sanitized evidence."""

    def __init__(
        self,
        reason_code: str,
        *,
        winerror: int | None = None,
        ntstatus: int | None = None,
    ) -> None:
        self.reason_code = reason_code
        self.winerror = winerror
        self.ntstatus = ntstatus
        super().__init__(reason_code)

    def evidence(self) -> dict[str, object]:
        value: dict[str, object] = {"reasonCode": self.reason_code}
        if self.winerror is not None:
            value["winError"] = self.winerror
        if self.ntstatus is not None:
            value["ntStatus"] = f"0x{self.ntstatus & 0xFFFFFFFF:08X}"
        return value


class FileId128(ctypes.Structure):
    _fields_ = [("identifier", ctypes.c_ubyte * 16)]


class FileIdInfo(ctypes.Structure):
    _fields_ = [
        ("volume_serial_number", ctypes.c_ulonglong),
        ("file_id", FileId128),
    ]


class FileAttributeTagInfo(ctypes.Structure):
    _fields_ = [
        ("file_attributes", wintypes.DWORD),
        ("reparse_tag", wintypes.DWORD),
    ]


class GenericMapping(ctypes.Structure):
    _fields_ = [
        ("generic_read", wintypes.DWORD),
        ("generic_write", wintypes.DWORD),
        ("generic_execute", wintypes.DWORD),
        ("generic_all", wintypes.DWORD),
    ]


class SidAndAttributes(ctypes.Structure):
    _fields_ = [("sid", wintypes.LPVOID), ("attributes", wintypes.DWORD)]


class TokenUser(ctypes.Structure):
    _fields_ = [("user", SidAndAttributes)]


class TokenMandatoryLabel(ctypes.Structure):
    _fields_ = [("label", SidAndAttributes)]


class TokenGroupsOne(ctypes.Structure):
    _fields_ = [("group_count", wintypes.DWORD), ("groups", SidAndAttributes * 1)]


class UnicodeString(ctypes.Structure):
    _fields_ = [
        ("length", wintypes.USHORT),
        ("maximum_length", wintypes.USHORT),
        ("buffer", wintypes.LPWSTR),
    ]


class ObjectAttributes(ctypes.Structure):
    _fields_ = [
        ("length", wintypes.ULONG),
        ("root_directory", wintypes.HANDLE),
        ("object_name", ctypes.POINTER(UnicodeString)),
        ("attributes", wintypes.ULONG),
        ("security_descriptor", wintypes.LPVOID),
        ("security_quality_of_service", wintypes.LPVOID),
    ]


class IoStatusUnion(ctypes.Union):
    _fields_ = [("status", wintypes.LONG), ("pointer", wintypes.LPVOID)]


class IoStatusBlock(ctypes.Structure):
    _fields_ = [("value", IoStatusUnion), ("information", ctypes.c_size_t)]


@dataclass(frozen=True)
class AceRecord:
    index: int
    ace_type: int
    ace_flags: int
    access_mask: int
    sid: str

    @property
    def qualifier(self) -> str:
        if self.ace_type == ACCESS_ALLOWED_ACE_TYPE:
            return "ALLOW"
        if self.ace_type == ACCESS_DENIED_ACE_TYPE:
            return "DENY"
        return "UNSUPPORTED"

    @property
    def inherit_only(self) -> bool:
        return bool(self.ace_flags & INHERIT_ONLY_ACE)

    @property
    def inherited(self) -> bool:
        return bool(self.ace_flags & INHERITED_ACE)


@dataclass(frozen=True)
class ParsedSecurityDescriptor:
    owner_sid: str | None
    control: int
    dacl_present: bool
    null_dacl: bool
    dacl_sha256: str | None
    ace_count: int
    inherited_ace_count: int
    omitted_ace_count: int
    canonical: bool
    aces: tuple[AceRecord, ...]
    ambiguities: tuple[str, ...]

    @property
    def dacl_protected(self) -> bool:
        return bool(self.control & SE_DACL_PROTECTED)


@dataclass(frozen=True)
class ControllerTokenObservation:
    user_sid_fingerprint: str
    group_count: int
    group_set_sha256: str
    elevated: bool
    integrity_class: str


@dataclass(frozen=True)
class ControllerContext:
    observation: ControllerTokenObservation
    user_sid: str
    token_sids: frozenset[str]
    impersonation_token: int


@dataclass(frozen=True)
class DirectoryObservation:
    label: str
    requested_path: str
    final_path: str
    file_id_128: str
    volume_serial_64: str
    volume_serial_32: str
    volume_identity_sha256: str
    filesystem_name: str
    filesystem_flags: str
    drive_type: int
    file_attributes: str
    reparse_tag: str
    owner_reference: str | None
    owner_matches_planned_reader_shape: bool
    dacl_present: bool
    null_dacl: bool
    dacl_protected: bool
    dacl_canonical: bool
    dacl_ace_count: int
    inherited_ace_count: int
    omitted_ace_count: int
    security_descriptor_sha256: str
    dacl_sha256: str | None
    relevant_aces: tuple[dict[str, object], ...]
    planned_reader_broad_grants: tuple[str, ...]
    controller_allowed: dict[str, bool]
    ambiguities: tuple[str, ...]
    first_binding_sha256: str
    retained_binding_sha256: str | None = None
    reopened_binding_sha256: str | None = None
    binding_stable: bool = False


class NativeBindings:
    """Narrow built-in Windows API surface for read-only metadata only."""

    def __init__(self) -> None:
        if sys.platform != "win32":
            raise AuditError("WINDOWS_REQUIRED")

        self.kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        self.advapi32 = ctypes.WinDLL("advapi32", use_last_error=True)
        self.ntdll = ctypes.WinDLL("ntdll", use_last_error=True)

        self.create_file = self.kernel32.CreateFileW
        self.create_file.argtypes = [
            wintypes.LPCWSTR,
            wintypes.DWORD,
            wintypes.DWORD,
            wintypes.LPVOID,
            wintypes.DWORD,
            wintypes.DWORD,
            wintypes.HANDLE,
        ]
        self.create_file.restype = wintypes.HANDLE

        self.nt_create_file = self.ntdll.NtCreateFile
        self.nt_create_file.argtypes = [
            ctypes.POINTER(wintypes.HANDLE),
            wintypes.DWORD,
            ctypes.POINTER(ObjectAttributes),
            ctypes.POINTER(IoStatusBlock),
            wintypes.LPVOID,
            wintypes.ULONG,
            wintypes.ULONG,
            wintypes.ULONG,
            wintypes.ULONG,
            wintypes.LPVOID,
            wintypes.ULONG,
        ]
        self.nt_create_file.restype = wintypes.LONG

        self.close_handle = self.kernel32.CloseHandle
        self.close_handle.argtypes = [wintypes.HANDLE]
        self.close_handle.restype = wintypes.BOOL

        self.get_file_information = self.kernel32.GetFileInformationByHandleEx
        self.get_file_information.argtypes = [
            wintypes.HANDLE,
            ctypes.c_int,
            wintypes.LPVOID,
            wintypes.DWORD,
        ]
        self.get_file_information.restype = wintypes.BOOL

        self.get_final_path = self.kernel32.GetFinalPathNameByHandleW
        self.get_final_path.argtypes = [
            wintypes.HANDLE,
            wintypes.LPWSTR,
            wintypes.DWORD,
            wintypes.DWORD,
        ]
        self.get_final_path.restype = wintypes.DWORD

        self.get_volume_information = self.kernel32.GetVolumeInformationByHandleW
        self.get_volume_information.argtypes = [
            wintypes.HANDLE,
            wintypes.LPWSTR,
            wintypes.DWORD,
            ctypes.POINTER(wintypes.DWORD),
            ctypes.POINTER(wintypes.DWORD),
            ctypes.POINTER(wintypes.DWORD),
            wintypes.LPWSTR,
            wintypes.DWORD,
        ]
        self.get_volume_information.restype = wintypes.BOOL

        self.get_drive_type = self.kernel32.GetDriveTypeW
        self.get_drive_type.argtypes = [wintypes.LPCWSTR]
        self.get_drive_type.restype = wintypes.UINT

        self.get_security_info = self.advapi32.GetSecurityInfo
        self.get_security_info.argtypes = [
            wintypes.HANDLE,
            ctypes.c_int,
            wintypes.DWORD,
            ctypes.POINTER(wintypes.LPVOID),
            ctypes.POINTER(wintypes.LPVOID),
            ctypes.POINTER(wintypes.LPVOID),
            ctypes.POINTER(wintypes.LPVOID),
            ctypes.POINTER(wintypes.LPVOID),
        ]
        self.get_security_info.restype = wintypes.DWORD

        self.get_security_descriptor_length = self.advapi32.GetSecurityDescriptorLength
        self.get_security_descriptor_length.argtypes = [wintypes.LPVOID]
        self.get_security_descriptor_length.restype = wintypes.DWORD

        self.local_free = self.kernel32.LocalFree
        self.local_free.argtypes = [wintypes.HLOCAL]
        self.local_free.restype = wintypes.HLOCAL

        self.open_process_token = self.advapi32.OpenProcessToken
        self.open_process_token.argtypes = [
            wintypes.HANDLE,
            wintypes.DWORD,
            ctypes.POINTER(wintypes.HANDLE),
        ]
        self.open_process_token.restype = wintypes.BOOL

        self.get_current_process = self.kernel32.GetCurrentProcess
        self.get_current_process.argtypes = []
        self.get_current_process.restype = wintypes.HANDLE

        self.get_token_information = self.advapi32.GetTokenInformation
        self.get_token_information.argtypes = [
            wintypes.HANDLE,
            ctypes.c_int,
            wintypes.LPVOID,
            wintypes.DWORD,
            ctypes.POINTER(wintypes.DWORD),
        ]
        self.get_token_information.restype = wintypes.BOOL

        self.duplicate_token = self.advapi32.DuplicateToken
        self.duplicate_token.argtypes = [
            wintypes.HANDLE,
            ctypes.c_int,
            ctypes.POINTER(wintypes.HANDLE),
        ]
        self.duplicate_token.restype = wintypes.BOOL

        self.convert_sid_to_string = self.advapi32.ConvertSidToStringSidW
        self.convert_sid_to_string.argtypes = [
            wintypes.LPVOID,
            ctypes.POINTER(wintypes.LPWSTR),
        ]
        self.convert_sid_to_string.restype = wintypes.BOOL

        self.access_check = self.advapi32.AccessCheck
        self.access_check.argtypes = [
            wintypes.LPVOID,
            wintypes.HANDLE,
            wintypes.DWORD,
            ctypes.POINTER(GenericMapping),
            wintypes.LPVOID,
            ctypes.POINTER(wintypes.DWORD),
            ctypes.POINTER(wintypes.DWORD),
            ctypes.POINTER(wintypes.BOOL),
        ]
        self.access_check.restype = wintypes.BOOL

    @staticmethod
    def last_error(reason_code: str) -> AuditError:
        return AuditError(reason_code, winerror=ctypes.get_last_error())

    def close(self, handle: int | None) -> None:
        invalid = ctypes.c_void_p(-1).value
        if handle not in (None, 0, invalid) and not self.close_handle(handle):
            raise self.last_error("HANDLE_CLOSE_FAILED")

    def free_local(self, pointer: object) -> None:
        if pointer and self.local_free(pointer):
            raise self.last_error("LOCAL_FREE_FAILED")


def _sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest().upper()


def _sha256_domain(domain: str, value: bytes) -> str:
    return _sha256_bytes(domain.encode("ascii") + b"\x00" + value)


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _canonical_json_bytes(value: object) -> bytes:
    encoded = json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return (encoded + "\n").encode("utf-8")


def _map_generic_mask(mask: int) -> int:
    mapped = mask
    if mapped & GENERIC_READ:
        mapped = (mapped & ~GENERIC_READ) | FILE_GENERIC_READ
    if mapped & GENERIC_WRITE:
        mapped = (mapped & ~GENERIC_WRITE) | FILE_GENERIC_WRITE
    if mapped & GENERIC_EXECUTE:
        mapped = (mapped & ~GENERIC_EXECUTE) | FILE_GENERIC_EXECUTE
    if mapped & GENERIC_ALL:
        mapped = (mapped & ~GENERIC_ALL) | FILE_ALL_ACCESS
    return mapped


def _broad_grants(aces: Sequence[AceRecord], *, null_dacl: bool) -> tuple[str, ...]:
    """Return dangerous grants without treating deny ACEs as a safety proof."""

    if null_dacl:
        return tuple(sorted((*DANGEROUS_RIGHTS, "GENERIC_ALL", "GENERIC_WRITE")))

    granted: set[str] = set()
    for ace in aces:
        if (
            ace.ace_type != ACCESS_ALLOWED_ACE_TYPE
            or ace.inherit_only
            or ace.sid not in PLANNED_READER_SIDS
        ):
            continue
        mapped = _map_generic_mask(ace.access_mask)
        for name, mask in DANGEROUS_RIGHTS.items():
            if mapped & mask:
                granted.add(name)
        if ace.access_mask & GENERIC_WRITE:
            granted.add("GENERIC_WRITE")
        if ace.access_mask & GENERIC_ALL:
            granted.add("GENERIC_ALL")
    return tuple(sorted(granted))


def _sid_from_bytes(value: bytes, offset: int, limit: int) -> tuple[str, int]:
    if offset < 0 or limit > len(value) or offset + 8 > limit:
        raise AuditError("SID_BOUNDS_INVALID")
    revision = value[offset]
    count = value[offset + 1]
    sid_length = 8 + (count * 4)
    if revision != 1 or count > 15 or offset + sid_length > limit:
        raise AuditError("SID_ENCODING_INVALID")
    authority = int.from_bytes(value[offset + 2 : offset + 8], "big")
    sub_authorities = [
        int.from_bytes(value[cursor : cursor + 4], "little")
        for cursor in range(offset + 8, offset + sid_length, 4)
    ]
    suffix = "".join(f"-{part}" for part in sub_authorities)
    return f"S-{revision}-{authority}{suffix}", sid_length


def _ace_flag_names(flags: int) -> tuple[str, ...]:
    names: list[str] = []
    for bit, name in (
        (OBJECT_INHERIT_ACE, "OBJECT_INHERIT"),
        (CONTAINER_INHERIT_ACE, "CONTAINER_INHERIT"),
        (NO_PROPAGATE_INHERIT_ACE, "NO_PROPAGATE"),
        (INHERIT_ONLY_ACE, "INHERIT_ONLY"),
        (INHERITED_ACE, "INHERITED"),
    ):
        if flags & bit:
            names.append(name)
    return tuple(names)


def _dacl_is_canonical(aces: Sequence[AceRecord]) -> bool:
    ranks: list[int] = []
    for ace in aces:
        inherited_offset = 2 if ace.inherited else 0
        qualifier_offset = 0 if ace.ace_type == ACCESS_DENIED_ACE_TYPE else 1
        ranks.append(inherited_offset + qualifier_offset)
    return ranks == sorted(ranks)


def _parse_security_descriptor(value: bytes) -> ParsedSecurityDescriptor:
    if len(value) < 20:
        raise AuditError("SECURITY_DESCRIPTOR_HEADER_TRUNCATED")
    try:
        _, _, control, owner_offset, _, _, dacl_offset = struct.unpack_from("<BBHLLLL", value, 0)
    except struct.error as exc:
        raise AuditError("SECURITY_DESCRIPTOR_HEADER_INVALID") from exc

    ambiguities: list[str] = []
    if not control & SE_SELF_RELATIVE:
        ambiguities.append("SECURITY_DESCRIPTOR_NOT_SELF_RELATIVE")

    owner_sid: str | None = None
    if owner_offset:
        owner_sid, _ = _sid_from_bytes(value, owner_offset, len(value))
    else:
        ambiguities.append("OWNER_SID_ABSENT")

    dacl_present = bool(control & SE_DACL_PRESENT)
    if not dacl_present or dacl_offset == 0:
        return ParsedSecurityDescriptor(
            owner_sid=owner_sid,
            control=control,
            dacl_present=dacl_present,
            null_dacl=True,
            dacl_sha256=None,
            ace_count=0,
            inherited_ace_count=0,
            omitted_ace_count=0,
            canonical=True,
            aces=(),
            ambiguities=tuple(sorted(ambiguities)),
        )

    if dacl_offset + 8 > len(value):
        raise AuditError("DACL_HEADER_OUT_OF_BOUNDS")
    try:
        _, _, acl_size, ace_count, _ = struct.unpack_from("<BBHHH", value, dacl_offset)
    except struct.error as exc:
        raise AuditError("DACL_HEADER_INVALID") from exc
    acl_end = dacl_offset + acl_size
    if acl_size < 8 or acl_end > len(value):
        raise AuditError("DACL_LENGTH_INVALID")

    cursor = dacl_offset + 8
    parsed_aces: list[AceRecord] = []
    inherited_count = 0
    omitted_count = 0
    for index in range(ace_count):
        if cursor + 4 > acl_end:
            raise AuditError("ACE_HEADER_TRUNCATED")
        ace_type, ace_flags, ace_size = struct.unpack_from("<BBH", value, cursor)
        ace_end = cursor + ace_size
        if ace_size < 4 or ace_end > acl_end:
            raise AuditError("ACE_LENGTH_INVALID")
        if ace_flags & INHERITED_ACE:
            inherited_count += 1
        if ace_flags & ~KNOWN_ACE_FLAGS:
            ambiguities.append(f"ACE_{index}_FLAGS_UNSUPPORTED")

        if ace_type not in (ACCESS_ALLOWED_ACE_TYPE, ACCESS_DENIED_ACE_TYPE):
            ambiguities.append(f"ACE_{index}_TYPE_0x{ace_type:02X}_UNSUPPORTED")
            omitted_count += 1
            cursor = ace_end
            continue
        if ace_size < 12:
            raise AuditError("STANDARD_ACE_TOO_SHORT")
        access_mask = struct.unpack_from("<L", value, cursor + 4)[0]
        sid, sid_length = _sid_from_bytes(value, cursor + 8, ace_end)
        if cursor + 8 + sid_length != ace_end:
            ambiguities.append(f"ACE_{index}_TRAILING_BYTES")
        parsed_aces.append(
            AceRecord(
                index=index,
                ace_type=ace_type,
                ace_flags=ace_flags,
                access_mask=access_mask,
                sid=sid,
            )
        )
        cursor = ace_end

    if cursor != acl_end:
        ambiguities.append("DACL_TRAILING_OR_UNPARSED_BYTES")
    canonical = _dacl_is_canonical(parsed_aces) if omitted_count == 0 else False
    if not canonical:
        ambiguities.append("DACL_ORDER_NOT_PROVEN_CANONICAL")

    return ParsedSecurityDescriptor(
        owner_sid=owner_sid,
        control=control,
        dacl_present=True,
        null_dacl=False,
        dacl_sha256=_sha256_bytes(value[dacl_offset:acl_end]),
        ace_count=ace_count,
        inherited_ace_count=inherited_count,
        omitted_ace_count=omitted_count,
        canonical=canonical,
        aces=tuple(parsed_aces),
        ambiguities=tuple(sorted(set(ambiguities))),
    )


def _expected_final_path(path: str) -> str:
    return "\\\\?\\" + ntpath.normpath(path)


def _comparable_path(path: str) -> str:
    return path.rstrip("\\").casefold()


def _volume_root_from_guid_path(path: str) -> str:
    prefix = "\\\\?\\volume{"
    folded = path.casefold()
    if not folded.startswith(prefix):
        raise AuditError("VOLUME_GUID_PATH_PREFIX_INVALID")
    end = folded.find("}\\", len(prefix))
    if end < 0:
        raise AuditError("VOLUME_GUID_PATH_TERMINATOR_ABSENT")
    root = path[: end + 2]
    if len(root) > 96:
        raise AuditError("VOLUME_GUID_PATH_LENGTH_INVALID")
    return root.upper()


def _sid_fingerprint(sid: str) -> str:
    return _sha256_domain("MRIE-STAGE-A-SID-V1", sid.encode("ascii"))


def _sid_reference(sid: str | None, controller_user_sid: str) -> str | None:
    if sid is None:
        return None
    if sid in PLANNED_READER_SIDS:
        return sid
    if sid == controller_user_sid:
        return f"CONTROLLER_USER:{_sid_fingerprint(sid)}"
    return f"SID_SHA256:{_sid_fingerprint(sid)}"


def _sid_pointer_to_string(native: NativeBindings, pointer: int) -> str:
    output = wintypes.LPWSTR()
    if not native.convert_sid_to_string(pointer, ctypes.byref(output)):
        raise native.last_error("SID_CONVERSION_FAILED")
    try:
        if output.value is None:
            raise AuditError("SID_CONVERSION_EMPTY")
        return output.value
    finally:
        native.free_local(ctypes.cast(output, wintypes.LPVOID))


def _token_information_bytes(
    native: NativeBindings, token: int, information_class: int
) -> ctypes.Array[ctypes.c_char]:
    required = wintypes.DWORD(0)
    ctypes.set_last_error(0)
    native.get_token_information(token, information_class, None, 0, ctypes.byref(required))
    if required.value == 0 or ctypes.get_last_error() != ERROR_INSUFFICIENT_BUFFER:
        raise native.last_error("TOKEN_INFORMATION_SIZE_FAILED")
    buffer = ctypes.create_string_buffer(required.value)
    if not native.get_token_information(
        token,
        information_class,
        buffer,
        required.value,
        ctypes.byref(required),
    ):
        raise native.last_error("TOKEN_INFORMATION_QUERY_FAILED")
    return buffer


def _token_elevation_value(native: NativeBindings, token: int) -> bool:
    """Query fixed-size TOKEN_ELEVATION without a zero-length probe.

    Current Windows builds can return ``ERROR_BAD_LENGTH`` while still
    reporting the required four-byte size for a zero-length TokenElevation
    query. Variable-length token classes retain the stricter two-call contract
    above; this fixed-size class is queried directly into its DWORD buffer.
    """

    elevation = wintypes.DWORD()
    returned = wintypes.DWORD()
    if not native.get_token_information(
        token,
        TOKEN_ELEVATION_CLASS,
        ctypes.byref(elevation),
        ctypes.sizeof(elevation),
        ctypes.byref(returned),
    ):
        raise native.last_error("TOKEN_ELEVATION_QUERY_FAILED")
    if returned.value != ctypes.sizeof(elevation):
        raise AuditError("TOKEN_ELEVATION_LENGTH_INVALID")
    return bool(elevation.value)


def _integrity_rid_from_sid(sid: str) -> int:
    try:
        return int(sid.rsplit("-", 1)[1])
    except (IndexError, ValueError) as exc:
        raise AuditError("TOKEN_INTEGRITY_SID_INVALID") from exc


def _open_controller_context(native: NativeBindings) -> ControllerContext:
    process_token = wintypes.HANDLE()
    impersonation_token = wintypes.HANDLE()
    context_returned = False
    if not native.open_process_token(
        native.get_current_process(), TOKEN_QUERY | TOKEN_DUPLICATE, ctypes.byref(process_token)
    ):
        raise native.last_error("PROCESS_TOKEN_OPEN_FAILED")
    try:
        process_token_value = process_token.value
        if process_token_value is None:
            raise AuditError("PROCESS_TOKEN_HANDLE_ABSENT")
        user_buffer = _token_information_bytes(native, process_token_value, TOKEN_USER_CLASS)
        token_user = ctypes.cast(user_buffer, ctypes.POINTER(TokenUser)).contents
        user_sid = _sid_pointer_to_string(native, token_user.user.sid)

        group_buffer = _token_information_bytes(native, process_token_value, TOKEN_GROUPS_CLASS)
        group_count = ctypes.cast(group_buffer, ctypes.POINTER(wintypes.DWORD)).contents.value
        group_base = ctypes.addressof(group_buffer) + TokenGroupsOne.groups.offset
        group_records: list[str] = []
        token_sids: set[str] = {user_sid}
        entry_size = ctypes.sizeof(SidAndAttributes)
        for index in range(group_count):
            entry = SidAndAttributes.from_address(group_base + (index * entry_size))
            sid = _sid_pointer_to_string(native, entry.sid)
            token_sids.add(sid)
            group_records.append(f"{sid}|{entry.attributes:08X}")

        elevated = _token_elevation_value(native, process_token_value)

        integrity_buffer = _token_information_bytes(
            native, process_token_value, TOKEN_INTEGRITY_LEVEL_CLASS
        )
        mandatory_label = ctypes.cast(
            integrity_buffer, ctypes.POINTER(TokenMandatoryLabel)
        ).contents
        integrity_sid = _sid_pointer_to_string(native, mandatory_label.label.sid)
        integrity_rid = _integrity_rid_from_sid(integrity_sid)
        integrity_class = (
            "MEDIUM_OR_LOWER" if integrity_rid <= SECURITY_MANDATORY_MEDIUM_RID else "ABOVE_MEDIUM"
        )
        if elevated or integrity_rid > SECURITY_MANDATORY_MEDIUM_RID:
            raise AuditError("ELEVATED_OR_HIGH_INTEGRITY_TOKEN_REFUSED")

        if not native.duplicate_token(
            process_token, SECURITY_IMPERSONATION, ctypes.byref(impersonation_token)
        ):
            raise native.last_error("IMPERSONATION_TOKEN_DUPLICATION_FAILED")
        impersonation_token_value = impersonation_token.value
        if impersonation_token_value is None:
            raise AuditError("IMPERSONATION_TOKEN_HANDLE_ABSENT")

        group_set = "\n".join(sorted(group_records)).encode("ascii")
        observation = ControllerTokenObservation(
            user_sid_fingerprint=_sid_fingerprint(user_sid),
            group_count=group_count,
            group_set_sha256=_sha256_domain("MRIE-STAGE-A-TOKEN-GROUPS-V1", group_set),
            elevated=elevated,
            integrity_class=integrity_class,
        )
        context = ControllerContext(
            observation=observation,
            user_sid=user_sid,
            token_sids=frozenset(token_sids),
            impersonation_token=int(impersonation_token_value),
        )
        context_returned = True
        return context
    finally:
        primary_exception_active = sys.exc_info()[0] is not None
        close_error: AuditError | None = None
        try:
            native.close(process_token.value)
        except AuditError as exc:
            close_error = exc
        if not context_returned or close_error is not None:
            try:
                native.close(impersonation_token.value)
            except AuditError as exc:
                close_error = exc
        if close_error is not None and not primary_exception_active:
            raise close_error


def _open_root(native: NativeBindings) -> int:
    handle = native.create_file(
        EXACT_PATHS[0][1],
        OPEN_ACCESS,
        OPEN_SHARE,
        None,
        OPEN_EXISTING,
        ROOT_OPEN_FLAGS,
        None,
    )
    if handle == ctypes.c_void_p(-1).value:
        raise native.last_error("ROOT_METADATA_HANDLE_OPEN_FAILED")
    return int(handle)


def _open_relative_directory(native: NativeBindings, parent: int, component: str) -> int:
    if component not in RELATIVE_COMPONENTS or "\\" in component or "/" in component:
        raise AuditError("RELATIVE_COMPONENT_NOT_AUTHORIZED")
    name_buffer = ctypes.create_unicode_buffer(component)
    name = UnicodeString(
        length=len(component.encode("utf-16-le")),
        maximum_length=ctypes.sizeof(name_buffer),
        buffer=ctypes.cast(name_buffer, wintypes.LPWSTR),
    )
    attributes = ObjectAttributes(
        length=ctypes.sizeof(ObjectAttributes),
        root_directory=parent,
        object_name=ctypes.pointer(name),
        attributes=OBJ_CASE_INSENSITIVE,
        security_descriptor=None,
        security_quality_of_service=None,
    )
    io_status = IoStatusBlock()
    handle = wintypes.HANDLE()
    status = native.nt_create_file(
        ctypes.byref(handle),
        OPEN_ACCESS,
        ctypes.byref(attributes),
        ctypes.byref(io_status),
        None,
        0,
        OPEN_SHARE,
        FILE_OPEN,
        RELATIVE_OPEN_OPTIONS,
        None,
        0,
    )
    if status < 0 or not handle.value:
        raise AuditError("RELATIVE_METADATA_HANDLE_OPEN_FAILED", ntstatus=int(status))
    return int(handle.value)


def _get_file_identity(native: NativeBindings, handle: int) -> tuple[str, str]:
    info = FileIdInfo()
    if not native.get_file_information(
        handle, FILE_ID_INFO_CLASS, ctypes.byref(info), ctypes.sizeof(info)
    ):
        raise native.last_error("FILE_ID_INFO_QUERY_FAILED")
    identifier = bytes(info.file_id.identifier).hex().upper()
    return f"{info.volume_serial_number:016X}", identifier


def _get_attribute_tag(native: NativeBindings, handle: int) -> tuple[int, int]:
    info = FileAttributeTagInfo()
    if not native.get_file_information(
        handle,
        FILE_ATTRIBUTE_TAG_INFO_CLASS,
        ctypes.byref(info),
        ctypes.sizeof(info),
    ):
        raise native.last_error("ATTRIBUTE_TAG_QUERY_FAILED")
    return int(info.file_attributes), int(info.reparse_tag)


def _get_final_path(native: NativeBindings, handle: int, flags: int) -> str:
    required = native.get_final_path(handle, None, 0, flags)
    if required == 0:
        raise native.last_error("FINAL_PATH_SIZE_QUERY_FAILED")
    buffer = ctypes.create_unicode_buffer(required + 1)
    written = native.get_final_path(handle, buffer, len(buffer), flags)
    if written == 0 or written >= len(buffer):
        raise native.last_error("FINAL_PATH_QUERY_FAILED")
    return buffer.value


def _get_volume_information(native: NativeBindings, handle: int) -> tuple[str, str, str]:
    serial = wintypes.DWORD()
    maximum_component = wintypes.DWORD()
    flags = wintypes.DWORD()
    filesystem = ctypes.create_unicode_buffer(64)
    if not native.get_volume_information(
        handle,
        None,
        0,
        ctypes.byref(serial),
        ctypes.byref(maximum_component),
        ctypes.byref(flags),
        filesystem,
        len(filesystem),
    ):
        raise native.last_error("VOLUME_INFORMATION_QUERY_FAILED")
    return f"{serial.value:08X}", filesystem.value, f"0x{flags.value:08X}"


def _get_security_descriptor(native: NativeBindings, handle: int) -> bytes:
    owner = wintypes.LPVOID()
    group = wintypes.LPVOID()
    dacl = wintypes.LPVOID()
    sacl = wintypes.LPVOID()
    descriptor = wintypes.LPVOID()
    error = native.get_security_info(
        handle,
        SE_FILE_OBJECT,
        OWNER_SECURITY_INFORMATION | DACL_SECURITY_INFORMATION,
        ctypes.byref(owner),
        ctypes.byref(group),
        ctypes.byref(dacl),
        ctypes.byref(sacl),
        ctypes.byref(descriptor),
    )
    if error != 0:
        raise AuditError("OWNER_DACL_QUERY_FAILED", winerror=int(error))
    try:
        length = native.get_security_descriptor_length(descriptor)
        if length < 20:
            raise AuditError("SECURITY_DESCRIPTOR_LENGTH_INVALID")
        return ctypes.string_at(descriptor, length)
    finally:
        native.free_local(descriptor)


def _accesscheck_compatible_descriptor(descriptor: bytes) -> bytes:
    """Add an in-memory primary-group surrogate without querying host metadata.

    AccessCheck rejects an otherwise useful owner+DACL descriptor when its
    primary-group field is absent.  The primary-group field does not determine
    DACL trustee membership; the exact impersonation token does.  Stage A is
    not authorized to retrieve the object's group SID, so a byte-for-byte copy
    of the already-authorized owner SID is appended and referenced only in the
    transient descriptor supplied to AccessCheck.  The captured/evidenced host
    descriptor remains unchanged.
    """

    if len(descriptor) < 20:
        raise AuditError("ACCESSCHECK_DESCRIPTOR_HEADER_TRUNCATED")
    try:
        _, _, control, owner_offset, group_offset, _, _ = struct.unpack_from(
            "<BBHLLLL", descriptor, 0
        )
    except struct.error as exc:
        raise AuditError("ACCESSCHECK_DESCRIPTOR_HEADER_INVALID") from exc
    if not control & SE_SELF_RELATIVE:
        raise AuditError("ACCESSCHECK_DESCRIPTOR_NOT_SELF_RELATIVE")
    if group_offset:
        _sid_from_bytes(descriptor, group_offset, len(descriptor))
        return descriptor
    if owner_offset == 0:
        raise AuditError("ACCESSCHECK_DESCRIPTOR_OWNER_ABSENT")
    _, owner_length = _sid_from_bytes(descriptor, owner_offset, len(descriptor))
    group_surrogate = descriptor[owner_offset : owner_offset + owner_length]
    extended = bytearray(descriptor)
    surrogate_offset = len(extended)
    extended.extend(group_surrogate)
    struct.pack_into("<L", extended, 8, surrogate_offset)
    return bytes(extended)


def _controller_access(
    native: NativeBindings,
    impersonation_token: int,
    descriptor: bytes,
    desired_access: int,
) -> bool:
    accesscheck_descriptor = _accesscheck_compatible_descriptor(descriptor)
    descriptor_buffer = ctypes.create_string_buffer(accesscheck_descriptor)
    mapping = GenericMapping(
        FILE_GENERIC_READ,
        FILE_GENERIC_WRITE,
        FILE_GENERIC_EXECUTE,
        FILE_ALL_ACCESS,
    )
    privilege_buffer = ctypes.create_string_buffer(4096)
    privilege_length = wintypes.DWORD(len(privilege_buffer))
    granted = wintypes.DWORD()
    access_status = wintypes.BOOL()
    if not native.access_check(
        descriptor_buffer,
        impersonation_token,
        desired_access,
        ctypes.byref(mapping),
        privilege_buffer,
        ctypes.byref(privilege_length),
        ctypes.byref(granted),
        ctypes.byref(access_status),
    ):
        raise native.last_error("CONTROLLER_ACCESS_CHECK_FAILED")
    return bool(access_status.value)


def _relevant_aces(parsed: ParsedSecurityDescriptor) -> tuple[dict[str, object], ...]:
    output: list[dict[str, object]] = []
    for ace in parsed.aces:
        if ace.sid not in PLANNED_READER_SIDS:
            continue
        output.append(
            {
                "aceFlags": list(_ace_flag_names(ace.ace_flags)),
                "accessMask": f"0x{ace.access_mask:08X}",
                "index": ace.index,
                "inheritOnly": ace.inherit_only,
                "mappedAccessMask": f"0x{_map_generic_mask(ace.access_mask):08X}",
                "qualifier": ace.qualifier,
                "sid": ace.sid,
            }
        )
    return tuple(output)


def _binding_sha256(value: dict[str, object]) -> str:
    return _sha256_domain("MRIE-STAGE-A-DIRECTORY-BINDING-V1", _canonical_json_bytes(value))


def _capture_directory(
    native: NativeBindings,
    controller: ControllerContext,
    *,
    label: str,
    path: str,
    handle: int,
    drive_type: int,
) -> DirectoryObservation:
    volume_64, file_id = _get_file_identity(native, handle)
    attributes, reparse_tag = _get_attribute_tag(native, handle)
    final_path = _get_final_path(native, handle, FILE_NAME_NORMALIZED | VOLUME_NAME_DOS)
    final_guid_path = _get_final_path(native, handle, FILE_NAME_NORMALIZED | VOLUME_NAME_GUID)
    volume_root = _volume_root_from_guid_path(final_guid_path)
    volume_identity = _sha256_domain("MRIE-STAGE-A-VOLUME-GUID-V1", volume_root.encode("utf-16-le"))
    volume_32, filesystem, filesystem_flags = _get_volume_information(native, handle)
    descriptor = _get_security_descriptor(native, handle)
    parsed = _parse_security_descriptor(descriptor)
    broad_grants = _broad_grants(parsed.aces, null_dacl=parsed.null_dacl)
    controller_allowed = {
        name: _controller_access(native, controller.impersonation_token, descriptor, desired_access)
        for name, desired_access in sorted(DANGEROUS_RIGHTS.items())
    }
    owner_matches = parsed.owner_sid in PLANNED_READER_SIDS
    binding = {
        "daclProtected": parsed.dacl_protected,
        "fileAttributes": f"0x{attributes:08X}",
        "fileId128": file_id,
        "filesystemName": filesystem.upper(),
        "finalPath": final_path,
        "ownerSid": parsed.owner_sid,
        "reparseTag": f"0x{reparse_tag:08X}",
        "securityDescriptorSha256": _sha256_bytes(descriptor),
        "volumeIdentitySha256": volume_identity,
        "volumeSerial32": volume_32,
        "volumeSerial64": volume_64,
    }
    first_binding = _binding_sha256(binding)
    return DirectoryObservation(
        label=label,
        requested_path=path,
        final_path=final_path,
        file_id_128=file_id,
        volume_serial_64=volume_64,
        volume_serial_32=volume_32,
        volume_identity_sha256=volume_identity,
        filesystem_name=filesystem,
        filesystem_flags=filesystem_flags,
        drive_type=drive_type,
        file_attributes=f"0x{attributes:08X}",
        reparse_tag=f"0x{reparse_tag:08X}",
        owner_reference=_sid_reference(parsed.owner_sid, controller.user_sid),
        owner_matches_planned_reader_shape=owner_matches,
        dacl_present=parsed.dacl_present,
        null_dacl=parsed.null_dacl,
        dacl_protected=parsed.dacl_protected,
        dacl_canonical=parsed.canonical,
        dacl_ace_count=parsed.ace_count,
        inherited_ace_count=parsed.inherited_ace_count,
        omitted_ace_count=parsed.omitted_ace_count,
        security_descriptor_sha256=_sha256_bytes(descriptor),
        dacl_sha256=parsed.dacl_sha256,
        relevant_aces=_relevant_aces(parsed),
        planned_reader_broad_grants=broad_grants,
        controller_allowed=controller_allowed,
        ambiguities=parsed.ambiguities,
        first_binding_sha256=first_binding,
    )


def _known_unsafe_for_descent(observation: DirectoryObservation) -> bool:
    attributes = int(observation.file_attributes, 16)
    return any(
        (
            _comparable_path(observation.final_path)
            != _comparable_path(_expected_final_path(observation.requested_path)),
            not attributes & FILE_ATTRIBUTE_DIRECTORY,
            bool(attributes & FILE_ATTRIBUTE_REPARSE_POINT),
            int(observation.reparse_tag, 16) != 0,
            observation.filesystem_name.upper() != "NTFS",
            observation.drive_type != DRIVE_FIXED,
        )
    )


def _close_handles(native: NativeBindings, handles: Sequence[int]) -> None:
    failed = False
    for handle in reversed(handles):
        try:
            native.close(handle)
        except AuditError:
            failed = True
    if failed:
        raise AuditError("ONE_OR_MORE_DIRECTORY_HANDLES_FAILED_TO_CLOSE")


def _open_capture_prefix(
    native: NativeBindings,
    controller: ControllerContext,
    *,
    limit: int,
) -> tuple[list[int], list[DirectoryObservation], str | None]:
    handles: list[int] = []
    observations: list[DirectoryObservation] = []
    stop_reason: str | None = None
    try:
        # GetDriveTypeW is name-based, so it is called only with the exact
        # authorized C:\ spelling.  The handle-bound GUID and serial evidence
        # below provide the volume identity used for reconciliation.
        drive_type = int(native.get_drive_type(EXACT_PATHS[0][1]))
        if drive_type == 0:
            raise native.last_error("AUTHORIZED_ROOT_DRIVE_TYPE_QUERY_FAILED")
        for index in range(limit):
            handle = (
                _open_root(native)
                if index == 0
                else _open_relative_directory(native, handles[-1], RELATIVE_COMPONENTS[index - 1])
            )
            handles.append(handle)
            label, path = EXACT_PATHS[index]
            observation = _capture_directory(
                native,
                controller,
                label=label,
                path=path,
                handle=handle,
                drive_type=drive_type,
            )
            observations.append(observation)
            if _known_unsafe_for_descent(observation):
                stop_reason = "KNOWN_UNSAFE_ANCESTOR_BLOCKED_DESCENT"
                if index < limit - 1:
                    break
        return handles, observations, stop_reason
    except BaseException:
        _close_handles(native, handles)
        raise


def _inspect_chain(
    native: NativeBindings, controller: ControllerContext
) -> tuple[tuple[DirectoryObservation, ...], str | None]:
    retained_handles: list[int] = []
    reopened_handles: list[int] = []
    close_error: AuditError | None = None
    try:
        retained_handles, first, stop_reason = _open_capture_prefix(
            native, controller, limit=len(EXACT_PATHS)
        )
        retained = [
            _capture_directory(
                native,
                controller,
                label=EXACT_PATHS[index][0],
                path=EXACT_PATHS[index][1],
                handle=handle,
                drive_type=item.drive_type,
            )
            for index, (handle, item) in enumerate(zip(retained_handles, first, strict=True))
        ]
        reopened_handles, reopened, reopened_stop = _open_capture_prefix(
            native, controller, limit=len(first)
        )
        if reopened_stop != stop_reason:
            stop_reason = "ANCESTOR_CLASSIFICATION_CHANGED_DURING_AUDIT"

        reconciled: list[DirectoryObservation] = []
        for initial, second, third in zip(first, retained, reopened, strict=True):
            stable = (
                initial.first_binding_sha256
                == second.first_binding_sha256
                == third.first_binding_sha256
            )
            ambiguities = set(initial.ambiguities)
            ambiguities.update(second.ambiguities)
            ambiguities.update(third.ambiguities)
            if not stable:
                ambiguities.add("IDENTITY_OR_SECURITY_BINDING_CHANGED_DURING_AUDIT")
            reconciled.append(
                replace(
                    initial,
                    retained_binding_sha256=second.first_binding_sha256,
                    reopened_binding_sha256=third.first_binding_sha256,
                    binding_stable=stable,
                    ambiguities=tuple(sorted(ambiguities)),
                )
            )
        return tuple(reconciled), stop_reason
    finally:
        try:
            _close_handles(native, reopened_handles)
        except AuditError as exc:
            close_error = exc
        try:
            _close_handles(native, retained_handles)
        except AuditError as exc:
            close_error = exc
        if close_error is not None:
            raise close_error


def _observation_record(observation: DirectoryObservation) -> dict[str, object]:
    return {
        "ambiguities": list(observation.ambiguities),
        "bindingReconciliation": {
            "firstSha256": observation.first_binding_sha256,
            "reopenedSha256": observation.reopened_binding_sha256,
            "retainedSha256": observation.retained_binding_sha256,
            "stable": observation.binding_stable,
        },
        "controllerDangerousRightsAllowed": observation.controller_allowed,
        "dacl": {
            "aceCount": observation.dacl_ace_count,
            "binarySha256": observation.dacl_sha256,
            "canonical": observation.dacl_canonical,
            "inheritedAceCount": observation.inherited_ace_count,
            "null": observation.null_dacl,
            "omittedAceCount": observation.omitted_ace_count,
            "present": observation.dacl_present,
            "protected": observation.dacl_protected,
            "relevantAces": list(observation.relevant_aces),
        },
        "driveType": observation.drive_type,
        "fileAttributes": observation.file_attributes,
        "fileId128": observation.file_id_128,
        "filesystemFlags": observation.filesystem_flags,
        "filesystemName": observation.filesystem_name,
        "finalPath": observation.final_path,
        "label": observation.label,
        "ownerMatchesPlannedReaderShape": observation.owner_matches_planned_reader_shape,
        "ownerReference": observation.owner_reference,
        "plannedReaderBroadGrants": list(observation.planned_reader_broad_grants),
        "reparseTag": observation.reparse_tag,
        "requestedPath": observation.requested_path,
        "securityDescriptorSha256": observation.security_descriptor_sha256,
        "volumeIdentitySha256": observation.volume_identity_sha256,
        "volumeSerial32": observation.volume_serial_32,
        "volumeSerial64": observation.volume_serial_64,
    }


def _check_record(check_id: str, status: str, summary: str) -> dict[str, str]:
    return {"id": check_id, "status": status, "summary": summary}


def _decide(
    observations: Sequence[DirectoryObservation],
    *,
    stop_reason: str | None = None,
    execution_error: dict[str, object] | None = None,
) -> tuple[str, list[dict[str, str]], tuple[str, ...]]:
    checks: list[dict[str, str]] = []
    reason_codes: set[str] = set()
    if execution_error is not None:
        checks.append(
            _check_record(
                "METADATA-01",
                "UNKNOWN",
                "An exact handle-bound metadata or token query did not complete.",
            )
        )
        reason_codes.add(str(execution_error["reasonCode"]))
        return "DATA_INSUFFICIENT", checks, tuple(sorted(reason_codes))

    exact_count = len(observations) == len(EXACT_PATHS)
    if stop_reason is not None:
        reason_codes.add(stop_reason)
    checks.append(
        _check_record(
            "SCOPE-01",
            "PASS" if exact_count else "NOT_EVALUATED",
            "Exactly the authorized chain was opened component-by-component without child enumeration.",
        )
    )

    paths_exact = all(
        _comparable_path(item.final_path)
        == _comparable_path(_expected_final_path(item.requested_path))
        for item in observations
    )
    checks.append(
        _check_record(
            "PATH-01",
            "PASS" if exact_count and paths_exact else "BLOCKING",
            "Every observed handle reports its exact authorized DOS pathname.",
        )
    )

    volume_identities = {
        (item.volume_serial_64, item.volume_serial_32, item.volume_identity_sha256)
        for item in observations
    }
    volume_exact = (
        exact_count
        and len(volume_identities) == 1
        and all(item.filesystem_name.upper() == "NTFS" for item in observations)
        and all(item.drive_type == DRIVE_FIXED for item in observations)
    )
    checks.append(
        _check_record(
            "VOLUME-01",
            "PASS" if volume_exact else "BLOCKING",
            "All exact objects occupy one observed local fixed NTFS volume identity.",
        )
    )

    file_ids = {item.file_id_128 for item in observations}
    distinct_objects = exact_count and len(file_ids) == len(EXACT_PATHS)
    checks.append(
        _check_record(
            "OBJECT-01",
            "PASS" if distinct_objects else "BLOCKING",
            "All three exact path components have distinct native 128-bit file identities.",
        )
    )

    no_reparse = exact_count and all(
        int(item.file_attributes, 16) & FILE_ATTRIBUTE_DIRECTORY
        and not int(item.file_attributes, 16) & FILE_ATTRIBUTE_REPARSE_POINT
        and int(item.reparse_tag, 16) == 0
        for item in observations
    )
    checks.append(
        _check_record(
            "REPARSE-01",
            "PASS" if no_reparse else "BLOCKING",
            "Each exact object is a directory and not a reparse point.",
        )
    )

    stable = exact_count and all(item.binding_stable for item in observations)
    checks.append(
        _check_record(
            "BINDING-01",
            "PASS" if stable else "UNKNOWN",
            "Initial, retained-handle, and handle-relative reopen bindings agree.",
        )
    )

    ambiguities = [value for item in observations for value in item.ambiguities]
    checks.append(
        _check_record(
            "ACL-SHAPE-01",
            "PASS" if exact_count and not ambiguities else "UNKNOWN",
            "Every owner/DACL record was parsed without unsupported semantics.",
        )
    )

    broad_grants = [
        f"{item.label}:{right}"
        for item in observations
        for right in item.planned_reader_broad_grants
    ]
    broad_owners = [item.label for item in observations if item.owner_matches_planned_reader_shape]
    null_dacls = [item.label for item in observations if item.null_dacl]
    broad_safe = exact_count and not broad_grants and not broad_owners and not null_dacls
    checks.append(
        _check_record(
            "PROSPECTIVE-READER-01",
            "PASS" if broad_safe else "BLOCKING",
            "No ordinary broad-principal allow or ownership fact grants prospective Reader mutation authority.",
        )
    )

    controller_dacl_allows_parent_add = exact_count and observations[-1].controller_allowed.get(
        "ADD_SUBDIRECTORY_OR_APPEND_DATA", False
    )
    checks.append(
        _check_record(
            "PROSPECTIVE-PARENT-01",
            "PASS" if controller_dacl_allows_parent_add else "BLOCKING",
            "OWNER+DACL-only AccessCheck permits the current non-elevated controller token to request FILE_ADD_SUBDIRECTORY on the MRIE root; object mandatory-label/SACL enforcement and actual creation are not evaluated.",
        )
    )
    checks.append(
        _check_record(
            "STAGE-B-DEFERRED-01",
            "PASS",
            "Exact future-role tokens, actual opens, child collision, protected creation, and surviving-handle proof remain Stage B obligations.",
        )
    )

    known_blocker = any(
        (
            not exact_count and stop_reason is not None,
            not paths_exact,
            not volume_exact,
            not distinct_objects,
            not no_reparse,
            bool(broad_grants),
            bool(broad_owners),
            bool(null_dacls),
            not controller_dacl_allows_parent_add,
        )
    )
    if not paths_exact:
        reason_codes.add("FINAL_PATH_MISMATCH")
    if not volume_exact:
        reason_codes.add("LOCAL_FIXED_NTFS_VOLUME_REQUIREMENT_FAILED")
    if not distinct_objects:
        reason_codes.add("DISTINCT_NATIVE_OBJECT_ID_REQUIREMENT_FAILED")
    if not no_reparse:
        reason_codes.add("PLAIN_DIRECTORY_REPARSE_REQUIREMENT_FAILED")
    if broad_grants:
        reason_codes.add("BROAD_PRINCIPAL_DANGEROUS_ALLOW")
    if broad_owners:
        reason_codes.add("BROAD_PRINCIPAL_OWNERSHIP")
    if null_dacls:
        reason_codes.add("NULL_OR_ABSENT_DACL")
    if not stable:
        reason_codes.add("BINDING_NOT_STABLE")
    if ambiguities:
        reason_codes.add("ACL_SEMANTICS_NOT_FULLY_EVALUABLE")
    if not controller_dacl_allows_parent_add:
        reason_codes.add("CURRENT_CONTROLLER_DACL_DENIES_PROSPECTIVE_PARENT_ADD")

    # A complete observed dangerous condition is dispositive.  If no such
    # condition is established, parser/query/binding uncertainty is insufficient.
    if known_blocker:
        return "NOT_READY", checks, tuple(sorted(reason_codes))
    if not exact_count or ambiguities or not stable:
        if not exact_count:
            reason_codes.add("AUTHORIZED_CHAIN_NOT_FULLY_OBSERVED")
        return "DATA_INSUFFICIENT", checks, tuple(sorted(reason_codes))
    return "READY_FOR_ROLE_BOOTSTRAP", checks, tuple(sorted(reason_codes))


def _validation_result() -> dict[str, object]:
    root_exact = os.path.normcase(str(PROJECT_ROOT)) == os.path.normcase(str(EXPECTED_PROJECT_ROOT))
    if not root_exact:
        raise AuditError("SOURCE_OUTSIDE_AUTHORIZED_PROJECT_ROOT")
    if OPEN_ACCESS != FILE_READ_ATTRIBUTES | READ_CONTROL:
        raise AuditError("OPEN_ACCESS_NOT_METADATA_ONLY")
    if OPEN_SHARE != FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE:
        raise AuditError("OPEN_SHARE_NOT_ALL_SHARE")
    if RELATIVE_OPEN_OPTIONS != FILE_DIRECTORY_FILE | FILE_OPEN_REPARSE_POINT:
        raise AuditError("RELATIVE_OPEN_OPTIONS_INVALID")
    return {
        "checkpointCandidate": False,
        "exactPaths": [path for _, path in EXACT_PATHS],
        "externalAncestorInspection": False,
        "historicalRawAccess": False,
        "mode": "NON_MUTATING_VALIDATE",
        "mutationCapableHandleRequested": False,
        "networkAccess": False,
        "openAccess": f"0x{OPEN_ACCESS:08X}",
        "openShare": f"0x{OPEN_SHARE:08X}",
        "relativeOpenOptions": f"0x{RELATIVE_OPEN_OPTIONS:08X}",
        "reboot": False,
        "schema": "mrie.protected-namespace-readiness-validation.v1",
        "status": "PASS",
        "uacElevationRequested": False,
    }


def _self_test_result() -> dict[str, object]:
    users = "S-1-5-32-545"
    read_only = (
        AceRecord(0, ACCESS_ALLOWED_ACE_TYPE, 0, FILE_GENERIC_READ, users),
        AceRecord(1, ACCESS_ALLOWED_ACE_TYPE, 0, FILE_GENERIC_EXECUTE, users),
    )
    dangerous_allow = (AceRecord(0, ACCESS_ALLOWED_ACE_TYPE, 0, FILE_ALL_ACCESS, users),)
    deny_then_allow = (
        AceRecord(0, ACCESS_DENIED_ACE_TYPE, 0, FILE_ALL_ACCESS, users),
        AceRecord(1, ACCESS_ALLOWED_ACE_TYPE, 0, FILE_ALL_ACCESS, users),
    )
    inherit_only = (
        AceRecord(0, ACCESS_ALLOWED_ACE_TYPE, INHERIT_ONLY_ACE, FILE_ALL_ACCESS, users),
    )
    cases = {
        "readOnlyHasNoDangerousBroadGrant": not _broad_grants(read_only, null_dacl=False),
        "dangerousAllowDetected": bool(_broad_grants(dangerous_allow, null_dacl=False)),
        "denyDoesNotCancelConservativeAllowFinding": bool(
            _broad_grants(deny_then_allow, null_dacl=False)
        ),
        "inheritOnlyDoesNotApplyToCurrentObject": not _broad_grants(inherit_only, null_dacl=False),
        "nullDaclDetectedAsDangerous": bool(_broad_grants((), null_dacl=True)),
    }
    if not all(cases.values()):
        raise AuditError("IN_MEMORY_SELF_TEST_FAILED")
    return {
        "cases": cases,
        "externalAncestorInspection": False,
        "historicalRawAccess": False,
        "mode": "IN_MEMORY_SELF_TEST",
        "networkAccess": False,
        "schema": "mrie.protected-namespace-readiness-self-test.v1",
        "status": "PASS",
        "uacElevationRequested": False,
    }


def _assert_hex(value: str, pattern: re.Pattern[str], reason_code: str) -> str:
    if pattern.fullmatch(value) is None:
        raise AuditError(reason_code)
    return value


def _authorization_value(value: bytes, label: str) -> str:
    try:
        text_value = value.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AuditError("AUTHORIZATION_RECORD_UTF8_INVALID") from exc
    pattern = re.compile(rf"^\*\*{re.escape(label)}:\*\* `([^`]+)`$", re.MULTILINE)
    match = pattern.search(text_value)
    if match is None or pattern.search(text_value, match.end()) is not None:
        raise AuditError("AUTHORIZATION_RECORD_BINDING_FIELD_INVALID")
    return match.group(1)


def _runtime_record() -> dict[str, object]:
    version = sys.getwindowsversion()
    return {
        "python": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        "windowsBuild": int(version.build),
        "windowsMajor": int(version.major),
        "windowsMinor": int(version.minor),
        "windowsPlatform": int(version.platform),
    }


def _run(args: argparse.Namespace) -> dict[str, object]:
    if AUDIT_ID_PATTERN.fullmatch(args.audit_id) is None:
        raise AuditError("AUDIT_ID_SHAPE_INVALID")
    expected_source = _assert_hex(
        args.expected_source_sha256, SHA256_PATTERN, "SOURCE_SHA256_SHAPE_INVALID"
    )
    expected_test = _assert_hex(
        args.expected_test_sha256, SHA256_PATTERN, "TEST_SHA256_SHAPE_INVALID"
    )
    expected_proposal = _assert_hex(
        args.expected_proposal_sha256, SHA256_PATTERN, "PROPOSAL_SHA256_SHAPE_INVALID"
    )
    expected_authorization = _assert_hex(
        args.expected_authorization_sha256,
        SHA256_PATTERN,
        "AUTHORIZATION_SHA256_SHAPE_INVALID",
    )
    execution_commit = _assert_hex(
        args.execution_commit, COMMIT_PATTERN, "EXECUTION_COMMIT_SHAPE_INVALID"
    )

    if os.path.normcase(str(PROJECT_ROOT)) != os.path.normcase(str(EXPECTED_PROJECT_ROOT)):
        raise AuditError("RUN_SOURCE_OUTSIDE_AUTHORIZED_PROJECT_ROOT")
    if _sha256_file(Path(__file__)) != expected_source:
        raise AuditError("RUN_SOURCE_SHA256_MISMATCH")
    if _sha256_file(TEST_PATH) != expected_test:
        raise AuditError("RUN_TEST_SHA256_MISMATCH")
    if _sha256_file(PROPOSAL_PATH) != expected_proposal:
        raise AuditError("RUN_PROPOSAL_SHA256_MISMATCH")
    authorization_bytes = AUTHORIZATION_PATH.read_bytes()
    authorization_sha256 = _sha256_bytes(authorization_bytes)
    if authorization_sha256 != expected_authorization:
        raise AuditError("RUN_AUTHORIZATION_SHA256_MISMATCH")
    authorization_bindings = {
        "Audit ID": args.audit_id,
        "Implementation freeze commit": execution_commit,
        "Audit source SHA-256": expected_source,
        "Focused test SHA-256": expected_test,
        "Proposal SHA-256": expected_proposal,
    }
    for label, expected_value in authorization_bindings.items():
        if _authorization_value(authorization_bytes, label) != expected_value:
            raise AuditError("RUN_AUTHORIZATION_BINDING_MISMATCH")
    execution_freeze_sha256 = _sha256_file(EXECUTION_FREEZE_PATH)

    started = datetime.now(UTC)
    observations: tuple[DirectoryObservation, ...] = ()
    stop_reason: str | None = None
    execution_error: dict[str, object] | None = None
    controller_record: dict[str, object] | None = None
    try:
        native = NativeBindings()
    except (OSError, ValueError, struct.error):
        execution_error = {"reasonCode": "LOCAL_RUNTIME_FAILURE"}
    else:
        try:
            controller = _open_controller_context(native)
        except AuditError as exc:
            # An elevated or high-integrity token is an unauthorized execution
            # context, not a metadata result.  Refuse it before any host path is
            # opened and do not package it as an authorized Stage A attempt.
            if exc.reason_code == "ELEVATED_OR_HIGH_INTEGRITY_TOKEN_REFUSED":
                raise
            execution_error = exc.evidence()
        except (OSError, ValueError, struct.error):
            execution_error = {"reasonCode": "LOCAL_RUNTIME_FAILURE"}
        else:
            controller_record = {
                "elevated": controller.observation.elevated,
                "groupCount": controller.observation.group_count,
                "groupSetSha256": controller.observation.group_set_sha256,
                "integrityClass": controller.observation.integrity_class,
                "userSidSha256": controller.observation.user_sid_fingerprint,
            }
            try:
                observations, stop_reason = _inspect_chain(native, controller)
            except AuditError as exc:
                execution_error = exc.evidence()
            except (OSError, ValueError, struct.error):
                execution_error = {"reasonCode": "LOCAL_RUNTIME_FAILURE"}
            finally:
                try:
                    native.close(controller.impersonation_token)
                except AuditError as exc:
                    if execution_error is None:
                        execution_error = exc.evidence()
                    else:
                        execution_error = {
                            **execution_error,
                            "cleanupFailure": exc.evidence(),
                        }

    disposition, checks, reason_codes = _decide(
        observations, stop_reason=stop_reason, execution_error=execution_error
    )
    completed = datetime.now(UTC)
    body: dict[str, object] = {
        "auditId": args.audit_id,
        "authorization": {
            "authorizationRecordSha256": authorization_sha256,
            "executionFreezeRecordSha256": execution_freeze_sha256,
            "implementationCommit": execution_commit,
            "proposalSha256": expected_proposal,
            "sourceSha256": expected_source,
            "testSha256": expected_test,
        },
        "checkpointCandidate": False,
        "checks": checks,
        "childEnumeration": False,
        "completedAtUtc": completed.isoformat().replace("+00:00", "Z"),
        "controller": controller_record,
        "disposition": disposition,
        "executionError": execution_error,
        "historicalRawAccess": False,
        "limitations": [
            "CONSERVATIVE_BROAD_PRINCIPAL_SCREEN_ONLY",
            "PLANNED_READER_LOCAL_INTERACTIVE_CONSOLE_OR_BATCH_ONLY",
            "ACCESSCHECK_PRIMARY_GROUP_IS_IN_MEMORY_OWNER_SID_SURROGATE_NOT_HOST_METADATA",
            "OBJECT_MANDATORY_LABEL_AND_SACL_NOT_INSPECTED",
            "EXACT_READER_TOKEN_DEFERRED_TO_STAGE_B",
            "FUTURE_CUSTODIAN_TOKEN_DEFERRED_TO_STAGE_B",
            "SYNTHETIC_CHILD_COLLISION_AND_PROTECTED_CREATION_DEFERRED_TO_STAGE_B",
            "SURVIVING_READER_HANDLE_PROOF_DEFERRED_TO_STAGE_B",
            "NO_HOST_RUN_OR_PATHNAME_CONSUMER_PROOF",
            "RUN_RESULT_EMITTED_TO_STDOUT_ONLY_WITH_NO_FILESYSTEM_OUTPUT",
            "PARTIAL_OBSERVATIONS_NOT_EMITTED_AFTER_EXECUTION_ERROR",
        ],
        "metadataOnly": True,
        "mutationCapableHandleRequested": False,
        "networkAccess": False,
        "observations": [_observation_record(item) for item in observations],
        "outputChannel": "STDOUT_ONLY",
        "openPolicy": {
            "desiredAccess": f"0x{OPEN_ACCESS:08X}",
            "relativeOptions": f"0x{RELATIVE_OPEN_OPTIONS:08X}",
            "rootFlags": f"0x{ROOT_OPEN_FLAGS:08X}",
            "shareAccess": f"0x{OPEN_SHARE:08X}",
        },
        "plannedReaderBroadSidShape": sorted(PLANNED_READER_SIDS),
        "reasonCodes": list(reason_codes),
        "redactionPolicy": "mrie.protected-namespace-readiness-redaction.v1",
        "reboot": False,
        "runtime": _runtime_record(),
        "scope": {
            "exactPaths": [path for _, path in EXACT_PATHS],
            "query": [
                "CANONICAL_FINAL_PATH",
                "FILE_ID_INFO_128",
                "VOLUME_IDENTITY",
                "FILESYSTEM_NAME_FLAGS_AND_FIXED_DRIVE_TYPE",
                "ATTRIBUTE_AND_REPARSE_TAG",
                "OWNER_AND_DACL",
                "IN_MEMORY_ACCESSCHECK_PRIMARY_GROUP_SURROGATE",
                "BROAD_PRINCIPAL_GRANT_IMPLICATIONS",
                "CURRENT_CONTROLLER_ACCESSCHECK_IMPLICATIONS",
            ],
        },
        "stageBAuthorized": False,
        "startedAtUtc": started.isoformat().replace("+00:00", "Z"),
        "status": "COMPLETE",
        "uacElevationRequested": False,
    }
    body_bytes = _canonical_json_bytes(body)
    envelope: dict[str, object] = {
        "body": body,
        "bodySha256": _sha256_bytes(body_bytes),
        "schema": "mrie.protected-namespace-readiness-result.v1",
    }
    if _sha256_bytes(_canonical_json_bytes(envelope["body"])) != envelope["bodySha256"]:
        raise AuditError("RESULT_BODY_HASH_RECONCILIATION_FAILED")
    # Deliberately return the canonical envelope to ``main`` for stdout emission.
    # Run mode performs no filesystem mutation.  This avoids relying on ordinary
    # pathname writes after the retained audit handles have been closed, because
    # the prior gate proved that such a namespace binding can be replaced.
    return envelope


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="mode", required=True)
    subparsers.add_parser("validate")
    subparsers.add_parser("self-test")
    run = subparsers.add_parser("run")
    run.add_argument("--audit-id", required=True)
    run.add_argument("--expected-source-sha256", required=True)
    run.add_argument("--expected-test-sha256", required=True)
    run.add_argument("--expected-proposal-sha256", required=True)
    run.add_argument("--expected-authorization-sha256", required=True)
    run.add_argument("--execution-commit", required=True)
    return parser


def main(argv: Iterable[str] | None = None) -> int:
    args = _parser().parse_args(list(argv) if argv is not None else None)
    try:
        if args.mode == "validate":
            output = _validation_result()
        elif args.mode == "self-test":
            output = _self_test_result()
        else:
            output = _run(args)
    except (AuditError, OSError, ValueError, struct.error) as exc:
        reason = exc.reason_code if isinstance(exc, AuditError) else "LOCAL_RUNTIME_FAILURE"
        print(f"Stage A failed closed: {reason}", file=sys.stderr)
        return 1
    sys.stdout.buffer.write(_canonical_json_bytes(output))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
