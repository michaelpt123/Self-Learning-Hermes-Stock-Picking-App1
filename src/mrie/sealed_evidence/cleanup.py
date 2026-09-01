"""Pure, identity-bound planning and execution for synthetic residue cleanup.

The module deliberately exposes no pathname-only, PID-only, or recursive mutation
primitive.  A platform adapter must first materialize every tagged identity, and
the caller must bind exactly one canonical observation digest into the request.
Execution re-observes the same objects around every exact mutation and stops with
an operator-visible preserve-and-quarantine result on any drift or uncertainty.
"""

from __future__ import annotations

import hashlib
import json
import re
from contextlib import suppress
from dataclasses import dataclass, field, replace
from datetime import datetime
from enum import StrEnum
from pathlib import PureWindowsPath
from typing import Final, Literal, Protocol

_SHA256_PATTERN: Final = re.compile(r"^[A-F0-9]{64}$")
_IDENTIFIER_PATTERN: Final = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,254}$")
_PROJECT_ROOT: Final = PureWindowsPath(r"C:\Projects\Market Rotation Intelligence Engine")
_RESERVED_COMPONENTS: Final = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{number}" for number in range(1, 10)),
    *(f"LPT{number}" for number in range(1, 10)),
}


class CleanupTargetKind(StrEnum):
    """Exhaustive tagged target kinds accepted by the cleanup boundary."""

    FILE = "FILE"
    DIRECTORY = "DIRECTORY"
    ATTACHMENT = "ATTACHMENT"
    MOUNT = "MOUNT"
    PROCESS = "PROCESS"


class DirectoryMemberKind(StrEnum):
    """Filesystem object kinds allowed in an exact immediate-member inventory."""

    FILE = "FILE"
    DIRECTORY = "DIRECTORY"


class CleanupStepKind(StrEnum):
    """Non-recursive, exact mutation primitives in mandatory cleanup order."""

    STOP_PROCESS = "STOP_PROCESS"
    REMOVE_MOUNT = "REMOVE_MOUNT"
    DETACH_IMAGE = "DETACH_IMAGE"
    DELETE_FILE = "DELETE_FILE"
    REMOVE_EMPTY_DIRECTORY = "REMOVE_EMPTY_DIRECTORY"


class CleanupPlanDisposition(StrEnum):
    """Whether a pure plan is executable or must preserve and quarantine."""

    READY = "READY"
    PRESERVE_AND_QUARANTINE = "PRESERVE_AND_QUARANTINE"


class CleanupOutcome(StrEnum):
    """Terminal result of one identity-bound cleanup operation."""

    COMPLETED = "COMPLETED"
    PRESERVED_QUARANTINED = "PRESERVED_QUARANTINED"


class CleanupReason(StrEnum):
    """Stable fail-closed reason codes for operator-visible disposition."""

    OBSERVATION_UNAVAILABLE = "OBSERVATION_UNAVAILABLE"
    OBSERVATION_DIGEST_MISMATCH = "OBSERVATION_DIGEST_MISMATCH"
    TARGET_SET_DRIFT = "TARGET_SET_DRIFT"
    PRESENCE_DRIFT = "PRESENCE_DRIFT"
    IDENTITY_DRIFT = "IDENTITY_DRIFT"
    MEMBER_DRIFT = "MEMBER_DRIFT"
    REPARSE_DRIFT = "REPARSE_DRIFT"
    PROCESS_DRIFT = "PROCESS_DRIFT"
    MOUNT_DRIFT = "MOUNT_DRIFT"
    GUARD_DRIFT = "GUARD_DRIFT"
    GUARD_RELEASE_FAILURE = "GUARD_RELEASE_FAILURE"
    EXECUTOR_FAILURE = "EXECUTOR_FAILURE"
    EXECUTOR_OUTCOME_UNKNOWN = "EXECUTOR_OUTCOME_UNKNOWN"
    JOURNAL_UNAVAILABLE = "JOURNAL_UNAVAILABLE"
    JOURNAL_CONFLICT = "JOURNAL_CONFLICT"
    TERMINAL_STATE_DRIFT = "TERMINAL_STATE_DRIFT"


class CleanupConflictError(RuntimeError):
    """Raised when an operation identity is reused for different exact bytes."""


def _require_identifier(value: str, *, label: str) -> None:
    if type(value) is not str or _IDENTIFIER_PATTERN.fullmatch(value) is None:
        raise ValueError(f"{label} must be a non-empty canonical identifier")


def _require_identity(value: str, *, label: str) -> None:
    if (
        type(value) is not str
        or not value
        or len(value) > 2_048
        or any(ord(character) < 32 for character in value)
    ):
        raise ValueError(f"{label} must be a non-empty exact identity")


def _require_sha256(value: str, *, label: str) -> None:
    if type(value) is not str or _SHA256_PATTERN.fullmatch(value) is None:
        raise ValueError(f"{label} must be uppercase SHA-256")


def _require_windows_component(value: str, *, label: str) -> None:
    if (
        type(value) is not str
        or not value
        or value in {".", ".."}
        or any(character in value for character in "\\/:*?[]")
        or value.endswith((".", " "))
        or any(ord(character) < 32 for character in value)
    ):
        raise ValueError(f"{label} must be one unambiguous Windows path component")
    reserved_stem = value.rstrip(" .").split(".", maxsplit=1)[0].upper()
    if reserved_stem in _RESERVED_COMPONENTS:
        raise ValueError(f"{label} cannot use a reserved Windows device name")


def _require_windows_path(value: str, *, label: str) -> PureWindowsPath:
    if (
        type(value) is not str
        or not value
        or len(value) > 32_767
        or "/" in value
        or any(character in value for character in "*?[]")
        or value.startswith(("\\\\", "\\??\\"))
    ):
        raise ValueError(f"{label} must be a canonical absolute Windows path")
    path = PureWindowsPath(value)
    if (
        not path.is_absolute()
        or not path.drive
        or path.drive.startswith("\\")
        or not path.root
        or str(path) != value
    ):
        raise ValueError(f"{label} must be a canonical absolute Windows path")
    for part in path.parts[1:]:
        try:
            _require_windows_component(part, label=label)
        except ValueError:
            raise ValueError(
                f"{label} cannot contain traversal, device, wildcard, "
                "alternate-stream, or ambiguous component syntax"
            ) from None
    return path


def _allowed_run_roots(run_id: str) -> tuple[PureWindowsPath, PureWindowsPath]:
    return (
        _PROJECT_ROOT / "data" / "quarantine" / "sealed-storage-synthetic" / run_id,
        _PROJECT_ROOT / "reports" / "prototypes" / "phase3b-sealed-storage" / run_id,
    )


def _require_within(
    value: str,
    root: str,
    *,
    label: str,
    allow_equal: bool,
) -> None:
    path = _require_windows_path(value, label=label)
    root_path = _require_windows_path(root, label="lexical root path")
    try:
        relative = path.relative_to(root_path)
    except ValueError:
        raise ValueError(f"{label} must remain within its lexical root") from None
    if not allow_equal and not relative.parts:
        raise ValueError(f"{label} must be below its lexical root")


@dataclass(frozen=True, slots=True)
class DirectoryMember:
    """One exact direct child of a directory; never a recursive pattern."""

    target_id: str
    name: str
    kind: DirectoryMemberKind
    member_identity: str

    def __post_init__(self) -> None:
        _require_identifier(self.target_id, label="directory member target identity")
        _require_windows_component(self.name, label="directory member name")
        if type(self.kind) is not DirectoryMemberKind:
            raise TypeError("directory member kind must be typed")
        _require_identity(self.member_identity, label="directory member filesystem identity")


@dataclass(frozen=True, slots=True)
class FileCleanupTarget:
    """Exact regular file, including its root, content, owner, and DACL identity."""

    target_id: str
    lexical_root_path: str
    lexical_path: str
    root_identity: str
    file_identity: str
    byte_count: int
    sha256: str
    owner_sid: str
    dacl_sha256: str
    kind: CleanupTargetKind = field(default=CleanupTargetKind.FILE, init=False)

    def __post_init__(self) -> None:
        _require_identifier(self.target_id, label="file target identity")
        _require_within(
            self.lexical_path,
            self.lexical_root_path,
            label="file path",
            allow_equal=False,
        )
        _require_identity(self.root_identity, label="file root filesystem identity")
        _require_identity(self.file_identity, label="file filesystem identity")
        if type(self.byte_count) is not int or self.byte_count < 0:
            raise ValueError("file byte count must be a nonnegative exact integer")
        _require_sha256(self.sha256, label="file content digest")
        _require_identity(self.owner_sid, label="file owner SID")
        _require_sha256(self.dacl_sha256, label="file DACL digest")


@dataclass(frozen=True, slots=True)
class DirectoryCleanupTarget:
    """Exact directory identity plus its complete immediate-member inventory."""

    target_id: str
    lexical_root_path: str
    lexical_path: str
    root_identity: str
    directory_identity: str
    immediate_members: tuple[DirectoryMember, ...]
    kind: CleanupTargetKind = field(default=CleanupTargetKind.DIRECTORY, init=False)

    def __post_init__(self) -> None:
        _require_identifier(self.target_id, label="directory target identity")
        _require_within(
            self.lexical_path,
            self.lexical_root_path,
            label="directory path",
            allow_equal=True,
        )
        _require_identity(self.root_identity, label="directory root filesystem identity")
        _require_identity(self.directory_identity, label="directory filesystem identity")
        if self.lexical_path == self.lexical_root_path and (
            self.directory_identity != self.root_identity
        ):
            raise ValueError("cleanup root directory must bind its exact root identity")
        if type(self.immediate_members) is not tuple or any(
            type(member) is not DirectoryMember for member in self.immediate_members
        ):
            raise TypeError("directory inventory must be an exact tuple of typed members")
        keys = tuple(
            (member.name.casefold(), member.target_id) for member in self.immediate_members
        )
        if keys != tuple(sorted(keys)):
            raise ValueError("directory immediate-member inventory must be canonically sorted")
        names = tuple(member.name.casefold() for member in self.immediate_members)
        if len(names) != len(set(names)):
            raise ValueError("directory immediate-member names must be unique")
        target_ids = tuple(member.target_id for member in self.immediate_members)
        if len(target_ids) != len(set(target_ids)):
            raise ValueError("directory inventory cannot repeat a cleanup target")
        identities = tuple(member.member_identity for member in self.immediate_members)
        if len(identities) != len(set(identities)):
            raise ValueError("directory inventory cannot repeat a filesystem identity")


@dataclass(frozen=True, slots=True)
class AttachmentCleanupTarget:
    """Exact read-only virtual-disk attachment and storage dependency chain."""

    target_id: str
    image_identity: str
    image_file_identity: str
    image_sha256: str
    disk_identity: str
    storage_dependency_identities: tuple[str, ...]
    read_only: Literal[True] = True
    kind: CleanupTargetKind = field(default=CleanupTargetKind.ATTACHMENT, init=False)

    def __post_init__(self) -> None:
        _require_identifier(self.target_id, label="attachment target identity")
        _require_identity(self.image_identity, label="attachment image identity")
        _require_identity(self.image_file_identity, label="attachment image file identity")
        _require_sha256(self.image_sha256, label="attachment image digest")
        _require_identity(self.disk_identity, label="attachment disk identity")
        if type(self.storage_dependency_identities) is not tuple or not (
            self.storage_dependency_identities
        ):
            raise ValueError("attachment requires an exact storage dependency chain")
        if any(type(item) is not str for item in self.storage_dependency_identities):
            raise TypeError("attachment storage dependency identities must be strings")
        for identity in self.storage_dependency_identities:
            _require_identity(identity, label="attachment storage dependency identity")
        if self.storage_dependency_identities != tuple(
            sorted(set(self.storage_dependency_identities))
        ):
            raise ValueError("attachment storage dependencies must be unique and sorted")
        if self.read_only is not True:
            raise ValueError("cleanup may detach only an exactly verified read-only attachment")


@dataclass(frozen=True, slots=True)
class MountCleanupTarget:
    """Exact lexical parent, mount point, volume, disk, and image binding."""

    target_id: str
    lexical_parent_path: str
    lexical_mount_path: str
    parent_identity: str
    mount_identity: str
    volume_identity: str
    disk_identity: str
    image_identity: str
    kind: CleanupTargetKind = field(default=CleanupTargetKind.MOUNT, init=False)

    def __post_init__(self) -> None:
        _require_identifier(self.target_id, label="mount target identity")
        parent = _require_windows_path(self.lexical_parent_path, label="mount lexical parent")
        mount = _require_windows_path(self.lexical_mount_path, label="mount lexical path")
        if mount.parent != parent:
            raise ValueError("mount path must be an exact immediate child of its lexical parent")
        _require_identity(self.parent_identity, label="mount parent filesystem identity")
        _require_identity(self.mount_identity, label="mount-point filesystem identity")
        _require_identity(self.volume_identity, label="mounted volume identity")
        _require_identity(self.disk_identity, label="mounted disk identity")
        _require_identity(self.image_identity, label="mounted image identity")


@dataclass(frozen=True, slots=True)
class ProcessCleanupTarget:
    """Exact child process identity; a PID alone can never authorize termination."""

    target_id: str
    pid: int
    creation_time: datetime
    executable_path: str
    executable_sha256: str
    command: tuple[str, ...]
    run_id: str
    nonce: str
    kind: CleanupTargetKind = field(default=CleanupTargetKind.PROCESS, init=False)

    def __post_init__(self) -> None:
        _require_identifier(self.target_id, label="process target identity")
        if type(self.pid) is not int or self.pid <= 0:
            raise ValueError("process PID must be a positive exact integer")
        if (
            type(self.creation_time) is not datetime
            or self.creation_time.tzinfo is None
            or self.creation_time.utcoffset() is None
        ):
            raise ValueError("process creation time must be timezone-aware")
        _require_windows_path(self.executable_path, label="process executable path")
        _require_sha256(self.executable_sha256, label="process executable digest")
        if (
            type(self.command) is not tuple
            or not self.command
            or any(type(argument) is not str or not argument for argument in self.command)
        ):
            raise ValueError("process command must be a non-empty exact argument tuple")
        _require_identifier(self.run_id, label="process run identity")
        _require_identifier(self.nonce, label="process nonce")


type CleanupTarget = (
    FileCleanupTarget
    | DirectoryCleanupTarget
    | AttachmentCleanupTarget
    | MountCleanupTarget
    | ProcessCleanupTarget
)

_TARGET_TYPES: Final[tuple[type[object], ...]] = (
    FileCleanupTarget,
    DirectoryCleanupTarget,
    AttachmentCleanupTarget,
    MountCleanupTarget,
    ProcessCleanupTarget,
)


@dataclass(frozen=True, slots=True)
class CleanupTargetObservation:
    """One read-only, identity-bearing target observation."""

    target_id: str
    present: bool
    observed_target: CleanupTarget | None
    unexpected_reparse: bool = False

    def __post_init__(self) -> None:
        _require_identifier(self.target_id, label="observed cleanup target identity")
        if type(self.present) is not bool or type(self.unexpected_reparse) is not bool:
            raise TypeError("cleanup presence and reparse observations must be Boolean")
        if self.present:
            observed_target = self.observed_target
            if observed_target is None or type(observed_target) not in _TARGET_TYPES:
                raise TypeError("present cleanup observation requires one exact tagged target")
            if observed_target.target_id != self.target_id:
                raise ValueError("observed target identity changed")
        elif self.observed_target is not None or self.unexpected_reparse:
            raise ValueError("absent cleanup target cannot carry identity or reparse state")


@dataclass(frozen=True, slots=True)
class CleanupObservation:
    """Canonical complete observation of one synthetic cleanup scope."""

    run_id: str
    targets: tuple[CleanupTargetObservation, ...]

    def __post_init__(self) -> None:
        _require_identifier(self.run_id, label="cleanup observation run identity")
        if type(self.targets) is not tuple or any(
            type(item) is not CleanupTargetObservation for item in self.targets
        ):
            raise TypeError("cleanup observation must contain exact typed target observations")
        ids = tuple(item.target_id for item in self.targets)
        if not ids or ids != tuple(sorted(ids)) or len(ids) != len(set(ids)):
            raise ValueError("cleanup observation targets must be non-empty, unique, and sorted")


@dataclass(frozen=True, slots=True)
class RetainedTargetGuard:
    """Opaque retained no-follow handle bound to one exact observed target."""

    target_id: str
    target: CleanupTarget
    observation_sha256: str
    handle_identity: str
    guard_nonce: str
    no_follow_verified: Literal[True] = True
    atomic_compare_and_act: Literal[True] = True

    def __post_init__(self) -> None:
        _require_identifier(self.target_id, label="retained guard target identity")
        if type(self.target) not in _TARGET_TYPES or self.target.target_id != self.target_id:
            raise ValueError("retained guard must bind one exact tagged target")
        _require_sha256(self.observation_sha256, label="retained guard observation digest")
        _require_identity(self.handle_identity, label="retained native handle identity")
        _require_identifier(self.guard_nonce, label="retained guard nonce")
        if self.no_follow_verified is not True or self.atomic_compare_and_act is not True:
            raise ValueError("cleanup guard requires no-follow atomic compare-and-act authority")


@dataclass(frozen=True, slots=True)
class RetainedCleanupObservation:
    """One observation plus retained guards for every safe present target."""

    observation: CleanupObservation
    guards: tuple[RetainedTargetGuard, ...]

    def __post_init__(self) -> None:
        if type(self.observation) is not CleanupObservation:
            raise TypeError("retained cleanup observation requires an exact observation")
        if type(self.guards) is not tuple or any(
            type(guard) is not RetainedTargetGuard for guard in self.guards
        ):
            raise TypeError("retained cleanup guards must be an exact typed tuple")
        guard_ids = tuple(guard.target_id for guard in self.guards)
        if guard_ids != tuple(sorted(guard_ids)) or len(guard_ids) != len(set(guard_ids)):
            raise ValueError("retained cleanup guards must be unique and sorted")
        expected_digest = observation_sha256(self.observation)
        observable = {
            item.target_id: item
            for item in self.observation.targets
            if item.present and not item.unexpected_reparse
        }
        if set(guard_ids) != set(observable):
            raise ValueError("retained guards must cover exactly the safe present targets")
        for guard in self.guards:
            item = observable[guard.target_id]
            if guard.observation_sha256 != expected_digest or guard.target != item.observed_target:
                raise ValueError("retained guard changed its exact observation binding")


class CleanupObserver(Protocol):
    """Platform boundary that retains no-follow handles until explicit release."""

    def observe_retained(
        self,
        targets: tuple[CleanupTarget, ...],
    ) -> RetainedCleanupObservation: ...

    def release_retained(self, retained: RetainedCleanupObservation) -> None: ...


class AtomicMutationOutcome(StrEnum):
    """Exhaustive outcomes of native handle-bound compare-and-act."""

    APPLIED = "APPLIED"
    EXACT_ALREADY_APPLIED = "EXACT_ALREADY_APPLIED"
    DRIFT = "DRIFT"
    OUTCOME_UNKNOWN = "OUTCOME_UNKNOWN"


@dataclass(frozen=True, slots=True)
class AtomicMutationResult:
    """Identity-bearing result from one retained-handle atomic mutation."""

    operation_id: str
    step_id: str
    expected_guard_sha256: str
    outcome: AtomicMutationOutcome

    def __post_init__(self) -> None:
        _require_identifier(self.operation_id, label="atomic mutation operation identity")
        _require_identifier(self.step_id, label="atomic mutation step identity")
        _require_sha256(self.expected_guard_sha256, label="expected retained guard digest")
        if type(self.outcome) is not AtomicMutationOutcome:
            raise TypeError("atomic mutation outcome must be typed")


class CleanupExecutor(Protocol):
    """Atomic retained-handle boundary; it exposes no naked path or PID mutation."""

    def compare_and_stop_process(
        self,
        *,
        guard: RetainedTargetGuard,
        operation_id: str,
        step_id: str,
        expected_guard_sha256: str,
    ) -> AtomicMutationResult: ...

    def compare_and_remove_mount(
        self,
        *,
        guard: RetainedTargetGuard,
        operation_id: str,
        step_id: str,
        expected_guard_sha256: str,
    ) -> AtomicMutationResult: ...

    def compare_and_detach_image(
        self,
        *,
        guard: RetainedTargetGuard,
        operation_id: str,
        step_id: str,
        expected_guard_sha256: str,
    ) -> AtomicMutationResult: ...

    def compare_and_delete_file(
        self,
        *,
        guard: RetainedTargetGuard,
        operation_id: str,
        step_id: str,
        expected_guard_sha256: str,
    ) -> AtomicMutationResult: ...

    def compare_and_remove_empty_directory(
        self,
        *,
        guard: RetainedTargetGuard,
        operation_id: str,
        step_id: str,
        expected_guard_sha256: str,
    ) -> AtomicMutationResult: ...


def _member_payload(member: DirectoryMember) -> dict[str, object]:
    return {
        "kind": member.kind.value,
        "member_identity": member.member_identity,
        "name": member.name,
        "target_id": member.target_id,
    }


def _target_payload(target: CleanupTarget) -> dict[str, object]:
    base: dict[str, object] = {"kind": target.kind.value, "target_id": target.target_id}
    if type(target) is FileCleanupTarget:
        base.update(
            {
                "byte_count": target.byte_count,
                "dacl_sha256": target.dacl_sha256,
                "file_identity": target.file_identity,
                "lexical_path": target.lexical_path,
                "lexical_root_path": target.lexical_root_path,
                "owner_sid": target.owner_sid,
                "root_identity": target.root_identity,
                "sha256": target.sha256,
            }
        )
    elif type(target) is DirectoryCleanupTarget:
        base.update(
            {
                "directory_identity": target.directory_identity,
                "immediate_members": [
                    _member_payload(member) for member in target.immediate_members
                ],
                "lexical_path": target.lexical_path,
                "lexical_root_path": target.lexical_root_path,
                "root_identity": target.root_identity,
            }
        )
    elif type(target) is AttachmentCleanupTarget:
        base.update(
            {
                "disk_identity": target.disk_identity,
                "image_file_identity": target.image_file_identity,
                "image_identity": target.image_identity,
                "image_sha256": target.image_sha256,
                "read_only": target.read_only,
                "storage_dependency_identities": list(target.storage_dependency_identities),
            }
        )
    elif type(target) is MountCleanupTarget:
        base.update(
            {
                "disk_identity": target.disk_identity,
                "image_identity": target.image_identity,
                "lexical_mount_path": target.lexical_mount_path,
                "lexical_parent_path": target.lexical_parent_path,
                "mount_identity": target.mount_identity,
                "parent_identity": target.parent_identity,
                "volume_identity": target.volume_identity,
            }
        )
    elif type(target) is ProcessCleanupTarget:
        base.update(
            {
                "command": list(target.command),
                "creation_time": target.creation_time.isoformat(timespec="microseconds"),
                "executable_path": target.executable_path,
                "executable_sha256": target.executable_sha256,
                "nonce": target.nonce,
                "pid": target.pid,
                "run_id": target.run_id,
            }
        )
    else:  # pragma: no cover - the exact union is checked by every public entry point
        raise TypeError("cleanup target is not an approved exact tagged type")
    return base


def _canonical_sha256(payload: dict[str, object]) -> str:
    encoded = json.dumps(
        payload,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest().upper()


def observation_sha256(observation: CleanupObservation) -> str:
    """Return the canonical digest of one complete typed cleanup observation."""

    if type(observation) is not CleanupObservation:
        raise TypeError("cleanup observation must be the exact typed record")
    return _canonical_sha256(
        {
            "run_id": observation.run_id,
            "targets": [
                {
                    "observed_target": (
                        _target_payload(item.observed_target)
                        if item.observed_target is not None
                        else None
                    ),
                    "present": item.present,
                    "target_id": item.target_id,
                    "unexpected_reparse": item.unexpected_reparse,
                }
                for item in observation.targets
            ],
        }
    )


def retained_guard_sha256(guard: RetainedTargetGuard) -> str:
    """Return the canonical identity of one retained no-follow target guard."""

    if type(guard) is not RetainedTargetGuard:
        raise TypeError("retained cleanup guard must be the exact typed record")
    return _canonical_sha256(
        {
            "atomic_compare_and_act": guard.atomic_compare_and_act,
            "guard_nonce": guard.guard_nonce,
            "handle_identity": guard.handle_identity,
            "no_follow_verified": guard.no_follow_verified,
            "observation_sha256": guard.observation_sha256,
            "target": _target_payload(guard.target),
            "target_id": guard.target_id,
        }
    )


def _target_identity(target: FileCleanupTarget | DirectoryCleanupTarget) -> str:
    if type(target) is FileCleanupTarget:
        return target.file_identity
    assert type(target) is DirectoryCleanupTarget
    return target.directory_identity


def _target_path(target: FileCleanupTarget | DirectoryCleanupTarget) -> PureWindowsPath:
    return PureWindowsPath(target.lexical_path)


def _validate_target_graph(run_id: str, targets: tuple[CleanupTarget, ...]) -> None:
    if type(targets) is not tuple or any(type(target) not in _TARGET_TYPES for target in targets):
        raise TypeError("cleanup targets must be an exact tuple of approved tagged records")
    ids = tuple(target.target_id for target in targets)
    if not ids or ids != tuple(sorted(ids)) or len(ids) != len(set(ids)):
        raise ValueError("cleanup targets must be non-empty, unique, and sorted by identity")
    target_by_id = {target.target_id: target for target in targets}
    allowed_roots = _allowed_run_roots(run_id)
    allowed_root_strings = {str(root) for root in allowed_roots}

    filesystem_targets: tuple[FileCleanupTarget | DirectoryCleanupTarget, ...] = tuple(
        target
        for target in targets
        if isinstance(target, (FileCleanupTarget, DirectoryCleanupTarget))
    )
    directories = tuple(target for target in targets if type(target) is DirectoryCleanupTarget)
    filesystem_paths = tuple(target.lexical_path.casefold() for target in filesystem_targets)
    filesystem_identities = tuple(_target_identity(target) for target in filesystem_targets)
    if len(filesystem_paths) != len(set(filesystem_paths)):
        raise ValueError("cleanup filesystem targets cannot repeat a lexical path")
    if len(filesystem_identities) != len(set(filesystem_identities)):
        raise ValueError("cleanup filesystem targets cannot repeat an object identity")
    for target in filesystem_targets:
        if target.lexical_root_path not in allowed_root_strings:
            raise ValueError("cleanup filesystem target escaped the authorized run roots")

    for directory in directories:
        member_ids: set[str] = set()
        for member in directory.immediate_members:
            child = target_by_id.get(member.target_id)
            expected_type = (
                FileCleanupTarget
                if member.kind is DirectoryMemberKind.FILE
                else DirectoryCleanupTarget
            )
            if type(child) is not expected_type:
                raise ValueError("every directory member must name an exact cleanup target")
            assert isinstance(child, (FileCleanupTarget, DirectoryCleanupTarget))
            if _target_identity(child) != member.member_identity:
                raise ValueError("directory member filesystem identity does not bind its target")
            if _target_path(child).name.casefold() != member.name.casefold():
                raise ValueError("directory member name does not bind its target basename")
            if _target_path(child).parent != PureWindowsPath(directory.lexical_path):
                raise ValueError("directory inventory may contain immediate children only")
            if (
                child.lexical_root_path != directory.lexical_root_path
                or child.root_identity != directory.root_identity
            ):
                raise ValueError("directory member escaped its exact cleanup root")
            member_ids.add(member.target_id)

        for child in filesystem_targets:
            if (
                child.target_id != directory.target_id
                and _target_path(child).parent == PureWindowsPath(directory.lexical_path)
                and child.target_id not in member_ids
            ):
                raise ValueError("directory inventory omitted a targeted immediate child")

    file_targets = tuple(target for target in targets if type(target) is FileCleanupTarget)
    attachments = tuple(target for target in targets if type(target) is AttachmentCleanupTarget)
    attachment_images = tuple(target.image_identity for target in attachments)
    attachment_disks = tuple(target.disk_identity for target in attachments)
    if len(attachment_images) != len(set(attachment_images)) or len(attachment_disks) != len(
        set(attachment_disks)
    ):
        raise ValueError("cleanup attachments cannot repeat image or disk identities")
    for attachment in attachments:
        matching_files = tuple(
            target
            for target in file_targets
            if target.file_identity == attachment.image_file_identity
            and target.sha256 == attachment.image_sha256
        )
        if len(matching_files) != 1:
            raise ValueError("attachment must bind exactly one cleanup image file")

    mounts = tuple(target for target in targets if type(target) is MountCleanupTarget)
    mount_paths = tuple(target.lexical_mount_path.casefold() for target in mounts)
    mount_volumes = tuple(target.volume_identity for target in mounts)
    if len(mount_paths) != len(set(mount_paths)) or len(mount_volumes) != len(set(mount_volumes)):
        raise ValueError("cleanup mounts cannot repeat mount paths or volume identities")
    for mount in mounts:
        if not any(
            PureWindowsPath(mount.lexical_parent_path).is_relative_to(root)
            and PureWindowsPath(mount.lexical_mount_path).is_relative_to(root)
            for root in allowed_roots
        ):
            raise ValueError("cleanup mount escaped the authorized run roots")
        matching_attachments = tuple(
            target
            for target in attachments
            if target.image_identity == mount.image_identity
            and target.disk_identity == mount.disk_identity
        )
        if len(matching_attachments) != 1:
            raise ValueError("mount must bind exactly one cleanup attachment")
        parent_targets = tuple(
            target
            for target in directories
            if target.lexical_path == mount.lexical_parent_path
            and target.directory_identity == mount.parent_identity
        )
        mount_targets = tuple(
            target
            for target in directories
            if target.lexical_path == mount.lexical_mount_path
            and target.directory_identity == mount.mount_identity
        )
        if len(parent_targets) != 1 or len(mount_targets) != 1:
            raise ValueError("mount lexical identities must bind exact directory targets")

    process_nonces: set[str] = set()
    process_ids: set[tuple[int, datetime]] = set()
    for candidate in targets:
        if type(candidate) is ProcessCleanupTarget:
            if candidate.run_id != run_id:
                raise ValueError("process cleanup target does not bind the request run")
            if candidate.nonce in process_nonces:
                raise ValueError("process cleanup nonces must be unique")
            process_identity = (candidate.pid, candidate.creation_time)
            if process_identity in process_ids:
                raise ValueError("process cleanup identities must be unique")
            process_nonces.add(candidate.nonce)
            process_ids.add(process_identity)


@dataclass(frozen=True, slots=True)
class CleanupRequest:
    """One operation ID bound to exact targets and one expected observation digest."""

    operation_id: str
    run_id: str
    targets: tuple[CleanupTarget, ...]
    expected_observation_sha256: str

    def __post_init__(self) -> None:
        _require_identifier(self.operation_id, label="cleanup operation identity")
        _require_identifier(self.run_id, label="cleanup run identity")
        _require_sha256(
            self.expected_observation_sha256,
            label="expected cleanup observation digest",
        )
        _validate_target_graph(self.run_id, self.targets)


def cleanup_request_sha256(request: CleanupRequest) -> str:
    """Return the canonical digest that guards idempotent operation reuse."""

    if type(request) is not CleanupRequest:
        raise TypeError("cleanup request must be the exact typed record")
    return _canonical_sha256(
        {
            "expected_observation_sha256": request.expected_observation_sha256,
            "operation_id": request.operation_id,
            "run_id": request.run_id,
            "targets": [_target_payload(target) for target in request.targets],
        }
    )


@dataclass(frozen=True, slots=True)
class CleanupStep:
    """One exact, non-recursive action in a deterministic cleanup plan."""

    step_id: str
    kind: CleanupStepKind
    target: CleanupTarget

    def __post_init__(self) -> None:
        _require_identifier(self.step_id, label="cleanup step identity")
        if type(self.kind) is not CleanupStepKind or type(self.target) not in _TARGET_TYPES:
            raise TypeError("cleanup step must contain an exact kind and tagged target")
        allowed = {
            CleanupStepKind.STOP_PROCESS: ProcessCleanupTarget,
            CleanupStepKind.REMOVE_MOUNT: MountCleanupTarget,
            CleanupStepKind.DETACH_IMAGE: AttachmentCleanupTarget,
            CleanupStepKind.DELETE_FILE: FileCleanupTarget,
            CleanupStepKind.REMOVE_EMPTY_DIRECTORY: DirectoryCleanupTarget,
        }
        if type(self.target) is not allowed[self.kind]:
            raise ValueError("cleanup step kind does not match its exact target")


@dataclass(frozen=True, slots=True)
class CleanupPlan:
    """Pure cleanup plan or fail-closed preserve-and-quarantine decision."""

    operation_id: str
    request_sha256: str
    observed_sha256: str
    disposition: CleanupPlanDisposition
    steps: tuple[CleanupStep, ...]
    reason: CleanupReason | None = None

    def __post_init__(self) -> None:
        _require_identifier(self.operation_id, label="cleanup plan operation identity")
        _require_sha256(self.request_sha256, label="cleanup plan request digest")
        _require_sha256(self.observed_sha256, label="cleanup plan observation digest")
        if type(self.disposition) is not CleanupPlanDisposition:
            raise TypeError("cleanup plan disposition must be typed")
        if type(self.steps) is not tuple or any(
            type(step) is not CleanupStep for step in self.steps
        ):
            raise TypeError("cleanup plan steps must be an exact typed tuple")
        if self.disposition is CleanupPlanDisposition.READY:
            if self.reason is not None:
                raise ValueError("ready cleanup plan cannot carry a quarantine reason")
        elif self.steps or type(self.reason) is not CleanupReason:
            raise ValueError("quarantined cleanup plan must stop before every mutation")


@dataclass(frozen=True, slots=True)
class CleanupExecutionResult:
    """Canonical result whose authority still depends on durable journal/state proof."""

    operation_id: str
    request_sha256: str
    outcome: CleanupOutcome
    completed_step_ids: tuple[str, ...]
    observed_sha256: str | None
    reason: CleanupReason | None
    preserved: bool
    quarantine_required: bool
    idempotent: bool = False
    result_sha256: str = field(init=False)

    def __post_init__(self) -> None:
        _require_identifier(self.operation_id, label="cleanup result operation identity")
        _require_sha256(self.request_sha256, label="cleanup result request digest")
        if type(self.outcome) is not CleanupOutcome:
            raise TypeError("cleanup result outcome must be typed")
        if type(self.completed_step_ids) is not tuple or any(
            type(step_id) is not str for step_id in self.completed_step_ids
        ):
            raise TypeError("completed cleanup step identities must be an exact tuple")
        if len(self.completed_step_ids) != len(set(self.completed_step_ids)):
            raise ValueError("completed cleanup step identities cannot repeat")
        if self.observed_sha256 is not None:
            _require_sha256(self.observed_sha256, label="cleanup result observation digest")
        if type(self.preserved) is not bool or type(self.quarantine_required) is not bool:
            raise TypeError("cleanup preservation and quarantine flags must be Boolean")
        if type(self.idempotent) is not bool:
            raise TypeError("cleanup idempotence flag must be Boolean")
        if self.outcome is CleanupOutcome.COMPLETED:
            if self.reason is not None or self.preserved or self.quarantine_required:
                raise ValueError("completed cleanup result cannot claim quarantine")
        elif (
            type(self.reason) is not CleanupReason
            or not self.preserved
            or not self.quarantine_required
        ):
            raise ValueError("failed cleanup must preserve residue and require quarantine")
        object.__setattr__(self, "result_sha256", cleanup_execution_result_sha256(self))


class CleanupJournalWriteOutcome(StrEnum):
    """Protected create-once outcomes for durable cleanup journal records."""

    CREATED = "CREATED"
    EXACT_ALREADY_PRESENT = "EXACT_ALREADY_PRESENT"
    CONFLICT = "CONFLICT"
    OUTCOME_UNKNOWN = "OUTCOME_UNKNOWN"


class CleanupStepCompletionOutcome(StrEnum):
    """How a durable step completion was established."""

    APPLIED = "APPLIED"
    EXECUTOR_IDEMPOTENT = "EXECUTOR_IDEMPOTENT"
    RECOVERED_EXACT_AFTER_CRASH = "RECOVERED_EXACT_AFTER_CRASH"


@dataclass(frozen=True, slots=True)
class CleanupOperationJournalRecord:
    """Durable operation header binding the initial snapshot and exact plan."""

    operation_id: str
    request_sha256: str
    expected_observation_sha256: str
    initial_observation: CleanupObservation
    steps: tuple[CleanupStep, ...]

    def __post_init__(self) -> None:
        _require_identifier(self.operation_id, label="journal operation identity")
        _require_sha256(self.request_sha256, label="journal request digest")
        _require_sha256(
            self.expected_observation_sha256,
            label="journal expected observation digest",
        )
        if type(self.initial_observation) is not CleanupObservation:
            raise TypeError("journal operation requires an exact initial observation")
        if observation_sha256(self.initial_observation) != self.expected_observation_sha256:
            raise ValueError("journal operation changed the expected initial observation")
        if type(self.steps) is not tuple or any(
            type(step) is not CleanupStep for step in self.steps
        ):
            raise TypeError("journal operation steps must be an exact typed tuple")
        step_ids = tuple(step.step_id for step in self.steps)
        if len(step_ids) != len(set(step_ids)):
            raise ValueError("journal operation cannot repeat a cleanup step")


@dataclass(frozen=True, slots=True)
class CleanupStepIntentJournalRecord:
    """Create-once intent written durably before one atomic mutation."""

    operation_id: str
    request_sha256: str
    step_id: str
    ordinal: int
    step_kind: CleanupStepKind
    target_sha256: str
    before_observation_sha256: str
    after_observation_sha256: str
    retained_guard_sha256: str

    def __post_init__(self) -> None:
        _require_identifier(self.operation_id, label="step intent operation identity")
        _require_sha256(self.request_sha256, label="step intent request digest")
        _require_identifier(self.step_id, label="step intent identity")
        if type(self.ordinal) is not int or self.ordinal < 1:
            raise ValueError("step intent ordinal must be a positive exact integer")
        if type(self.step_kind) is not CleanupStepKind:
            raise TypeError("step intent kind must be typed")
        _require_sha256(self.target_sha256, label="step intent target digest")
        _require_sha256(
            self.before_observation_sha256,
            label="step intent before-observation digest",
        )
        _require_sha256(
            self.after_observation_sha256,
            label="step intent after-observation digest",
        )
        _require_sha256(self.retained_guard_sha256, label="step intent guard digest")
        if self.before_observation_sha256 == self.after_observation_sha256:
            raise ValueError("step intent must bind a real state transition")


@dataclass(frozen=True, slots=True)
class CleanupStepCompletionJournalRecord:
    """Create-once proof that one exact intended state transition completed."""

    operation_id: str
    request_sha256: str
    step_id: str
    intent_sha256: str
    after_observation_sha256: str
    outcome: CleanupStepCompletionOutcome

    def __post_init__(self) -> None:
        _require_identifier(self.operation_id, label="step completion operation identity")
        _require_sha256(self.request_sha256, label="step completion request digest")
        _require_identifier(self.step_id, label="step completion identity")
        _require_sha256(self.intent_sha256, label="step completion intent digest")
        _require_sha256(
            self.after_observation_sha256,
            label="step completion observation digest",
        )
        if type(self.outcome) is not CleanupStepCompletionOutcome:
            raise TypeError("step completion outcome must be typed")


@dataclass(frozen=True, slots=True)
class CleanupTerminalJournalRecord:
    """Durable completed operation result plus its exact final host-state digest."""

    operation_id: str
    request_sha256: str
    completed_step_ids: tuple[str, ...]
    final_observation_sha256: str
    result_sha256: str

    def __post_init__(self) -> None:
        _require_identifier(self.operation_id, label="terminal cleanup operation identity")
        _require_sha256(self.request_sha256, label="terminal cleanup request digest")
        if type(self.completed_step_ids) is not tuple or any(
            type(step_id) is not str for step_id in self.completed_step_ids
        ):
            raise TypeError("terminal completed step identities must be an exact tuple")
        if len(self.completed_step_ids) != len(set(self.completed_step_ids)):
            raise ValueError("terminal cleanup steps cannot repeat")
        _require_sha256(
            self.final_observation_sha256,
            label="terminal cleanup observation digest",
        )
        _require_sha256(self.result_sha256, label="terminal cleanup result digest")


type CleanupJournalRecord = (
    CleanupOperationJournalRecord
    | CleanupStepIntentJournalRecord
    | CleanupStepCompletionJournalRecord
    | CleanupTerminalJournalRecord
)

_JOURNAL_RECORD_TYPES: Final[tuple[type[object], ...]] = (
    CleanupOperationJournalRecord,
    CleanupStepIntentJournalRecord,
    CleanupStepCompletionJournalRecord,
    CleanupTerminalJournalRecord,
)


@dataclass(frozen=True, slots=True)
class CleanupJournalEntry:
    """Read-only journal entry with canonical record digest verification."""

    key: str
    record: CleanupJournalRecord
    record_sha256: str

    def __post_init__(self) -> None:
        _require_journal_key(self.key)
        if type(self.record) not in _JOURNAL_RECORD_TYPES:
            raise TypeError("cleanup journal entry contains an invalid record")
        _require_sha256(self.record_sha256, label="cleanup journal record digest")
        if self.record_sha256 != cleanup_journal_record_sha256(self.record):
            raise ValueError("cleanup journal entry digest does not match canonical bytes")


@dataclass(frozen=True, slots=True)
class CleanupJournalWriteResult:
    """Identity-bearing protected create-once journal outcome."""

    key: str
    requested_sha256: str
    observed_sha256: str | None
    outcome: CleanupJournalWriteOutcome

    def __post_init__(self) -> None:
        _require_journal_key(self.key)
        _require_sha256(self.requested_sha256, label="requested journal digest")
        if self.observed_sha256 is not None:
            _require_sha256(self.observed_sha256, label="observed journal digest")
        if type(self.outcome) is not CleanupJournalWriteOutcome:
            raise TypeError("cleanup journal write outcome must be typed")
        if (
            self.outcome
            in {
                CleanupJournalWriteOutcome.CREATED,
                CleanupJournalWriteOutcome.EXACT_ALREADY_PRESENT,
            }
            and self.observed_sha256 != self.requested_sha256
        ):
            raise ValueError("successful journal outcome lacks exact observed canonical bytes")


class CleanupJournal(Protocol):
    """Durable, protected, create-once cleanup journal boundary."""

    def read(self, key: str) -> CleanupJournalEntry | None: ...

    def create_once(
        self,
        *,
        key: str,
        record: CleanupJournalRecord,
        record_sha256: str,
    ) -> CleanupJournalWriteResult: ...


def _require_journal_key(value: str) -> None:
    if (
        type(value) is not str
        or not value
        or len(value) > 1_024
        or "\\" in value
        or value.startswith("/")
        or value.endswith("/")
        or any(part in {"", ".", ".."} for part in value.split("/"))
        or any(ord(character) < 32 for character in value)
    ):
        raise ValueError("cleanup journal key must be canonical and relative")


def _step_payload(step: CleanupStep) -> dict[str, object]:
    return {
        "kind": step.kind.value,
        "step_id": step.step_id,
        "target": _target_payload(step.target),
    }


def _result_payload(result: CleanupExecutionResult) -> dict[str, object]:
    return {
        "completed_step_ids": list(result.completed_step_ids),
        "observed_sha256": result.observed_sha256,
        "operation_id": result.operation_id,
        "outcome": result.outcome.value,
        "preserved": result.preserved,
        "quarantine_required": result.quarantine_required,
        "reason": result.reason.value if result.reason is not None else None,
        "request_sha256": result.request_sha256,
    }


def cleanup_execution_result_sha256(result: CleanupExecutionResult) -> str:
    """Return canonical result bytes; the delivery-only idempotence flag is excluded."""

    if type(result) is not CleanupExecutionResult:
        raise TypeError("cleanup result must be the exact typed record")
    return _canonical_sha256(_result_payload(result))


def cleanup_journal_record_sha256(record: CleanupJournalRecord) -> str:
    """Return the canonical digest of one approved durable journal record."""

    if type(record) is CleanupOperationJournalRecord:
        payload: dict[str, object] = {
            "expected_observation_sha256": record.expected_observation_sha256,
            "initial_observation": {
                "run_id": record.initial_observation.run_id,
                "targets": [
                    {
                        "observed_target": (
                            _target_payload(item.observed_target)
                            if item.observed_target is not None
                            else None
                        ),
                        "present": item.present,
                        "target_id": item.target_id,
                        "unexpected_reparse": item.unexpected_reparse,
                    }
                    for item in record.initial_observation.targets
                ],
            },
            "operation_id": record.operation_id,
            "request_sha256": record.request_sha256,
            "steps": [_step_payload(step) for step in record.steps],
            "type": "OPERATION",
        }
    elif type(record) is CleanupStepIntentJournalRecord:
        payload = {
            "after_observation_sha256": record.after_observation_sha256,
            "before_observation_sha256": record.before_observation_sha256,
            "operation_id": record.operation_id,
            "ordinal": record.ordinal,
            "request_sha256": record.request_sha256,
            "retained_guard_sha256": record.retained_guard_sha256,
            "step_id": record.step_id,
            "step_kind": record.step_kind.value,
            "target_sha256": record.target_sha256,
            "type": "STEP_INTENT",
        }
    elif type(record) is CleanupStepCompletionJournalRecord:
        payload = {
            "after_observation_sha256": record.after_observation_sha256,
            "intent_sha256": record.intent_sha256,
            "operation_id": record.operation_id,
            "outcome": record.outcome.value,
            "request_sha256": record.request_sha256,
            "step_id": record.step_id,
            "type": "STEP_COMPLETION",
        }
    elif type(record) is CleanupTerminalJournalRecord:
        payload = {
            "completed_step_ids": list(record.completed_step_ids),
            "final_observation_sha256": record.final_observation_sha256,
            "operation_id": record.operation_id,
            "request_sha256": record.request_sha256,
            "result_sha256": record.result_sha256,
            "type": "TERMINAL",
        }
    else:
        raise TypeError("cleanup journal record is not an approved exact type")
    return _canonical_sha256(payload)


def _specific_drift(
    expected: CleanupTarget | None,
    observed: CleanupTarget | None,
) -> CleanupReason:
    if type(expected) is DirectoryCleanupTarget and type(observed) is DirectoryCleanupTarget:
        expected_without_members = replace(expected, immediate_members=())
        observed_without_members = replace(observed, immediate_members=())
        if expected_without_members == observed_without_members:
            return CleanupReason.MEMBER_DRIFT
    if type(expected) is ProcessCleanupTarget and type(observed) is ProcessCleanupTarget:
        return CleanupReason.PROCESS_DRIFT
    if type(expected) is MountCleanupTarget and type(observed) is MountCleanupTarget:
        return CleanupReason.MOUNT_DRIFT
    return CleanupReason.IDENTITY_DRIFT


def _compare_observations(
    expected: CleanupObservation,
    observed: CleanupObservation,
) -> CleanupReason | None:
    if expected.run_id != observed.run_id:
        return CleanupReason.TARGET_SET_DRIFT
    expected_ids = tuple(item.target_id for item in expected.targets)
    observed_ids = tuple(item.target_id for item in observed.targets)
    if expected_ids != observed_ids:
        return CleanupReason.TARGET_SET_DRIFT
    for expected_item, observed_item in zip(expected.targets, observed.targets, strict=True):
        if observed_item.unexpected_reparse:
            return CleanupReason.REPARSE_DRIFT
        if expected_item.present != observed_item.present:
            return CleanupReason.PRESENCE_DRIFT
        if expected_item.observed_target != observed_item.observed_target:
            return _specific_drift(expected_item.observed_target, observed_item.observed_target)
    return None


def _initial_drift(
    request: CleanupRequest,
    observation: CleanupObservation,
) -> CleanupReason | None:
    if observation.run_id != request.run_id:
        return CleanupReason.TARGET_SET_DRIFT
    request_ids = tuple(target.target_id for target in request.targets)
    observed_ids = tuple(item.target_id for item in observation.targets)
    if request_ids != observed_ids:
        return CleanupReason.TARGET_SET_DRIFT
    for target, item in zip(request.targets, observation.targets, strict=True):
        if item.unexpected_reparse:
            return CleanupReason.REPARSE_DRIFT
        if item.present and item.observed_target != target:
            return _specific_drift(target, item.observed_target)
    if observation_sha256(observation) != request.expected_observation_sha256:
        return CleanupReason.OBSERVATION_DIGEST_MISMATCH
    return None


def _path_depth(target: FileCleanupTarget | DirectoryCleanupTarget) -> int:
    return len(PureWindowsPath(target.lexical_path).parts)


def _ordered_present_targets(
    request: CleanupRequest,
    observation: CleanupObservation,
) -> tuple[tuple[CleanupStepKind, CleanupTarget], ...]:
    present_ids = {item.target_id for item in observation.targets if item.present}

    processes = sorted(
        (
            target
            for target in request.targets
            if type(target) is ProcessCleanupTarget and target.target_id in present_ids
        ),
        key=lambda target: target.target_id,
    )
    mounts = sorted(
        (
            target
            for target in request.targets
            if type(target) is MountCleanupTarget and target.target_id in present_ids
        ),
        key=lambda target: (
            -len(PureWindowsPath(target.lexical_mount_path).parts),
            target.target_id,
        ),
    )
    attachments = sorted(
        (
            target
            for target in request.targets
            if type(target) is AttachmentCleanupTarget and target.target_id in present_ids
        ),
        key=lambda target: target.target_id,
    )
    files = sorted(
        (
            target
            for target in request.targets
            if type(target) is FileCleanupTarget and target.target_id in present_ids
        ),
        key=lambda target: (-_path_depth(target), target.lexical_path.casefold(), target.target_id),
    )
    directories = sorted(
        (
            target
            for target in request.targets
            if type(target) is DirectoryCleanupTarget and target.target_id in present_ids
        ),
        key=lambda target: (-_path_depth(target), target.lexical_path.casefold(), target.target_id),
    )

    ordered: list[tuple[CleanupStepKind, CleanupTarget]] = []
    ordered.extend((CleanupStepKind.STOP_PROCESS, target) for target in processes)
    ordered.extend((CleanupStepKind.REMOVE_MOUNT, target) for target in mounts)
    ordered.extend((CleanupStepKind.DETACH_IMAGE, target) for target in attachments)
    ordered.extend((CleanupStepKind.DELETE_FILE, target) for target in files)
    ordered.extend((CleanupStepKind.REMOVE_EMPTY_DIRECTORY, target) for target in directories)
    return tuple(ordered)


def plan_cleanup(request: CleanupRequest, observation: CleanupObservation) -> CleanupPlan:
    """Build an exact non-recursive plan after binding the one expected digest."""

    if type(request) is not CleanupRequest:
        raise TypeError("cleanup request must be the exact typed record")
    if type(observation) is not CleanupObservation:
        raise TypeError("cleanup observation must be the exact typed record")
    request_digest = cleanup_request_sha256(request)
    observed_digest = observation_sha256(observation)
    drift = _initial_drift(request, observation)
    if drift is not None:
        return CleanupPlan(
            operation_id=request.operation_id,
            request_sha256=request_digest,
            observed_sha256=observed_digest,
            disposition=CleanupPlanDisposition.PRESERVE_AND_QUARANTINE,
            steps=(),
            reason=drift,
        )

    steps = tuple(
        CleanupStep(
            step_id=f"{request.operation_id}:{ordinal:04d}",
            kind=kind,
            target=target,
        )
        for ordinal, (kind, target) in enumerate(
            _ordered_present_targets(request, observation),
            start=1,
        )
    )
    return CleanupPlan(
        operation_id=request.operation_id,
        request_sha256=request_digest,
        observed_sha256=observed_digest,
        disposition=CleanupPlanDisposition.READY,
        steps=steps,
    )


def _project_after_step(
    observation: CleanupObservation,
    step: CleanupStep,
) -> CleanupObservation:
    entries: list[CleanupTargetObservation] = []
    removed_id = step.target.target_id
    for item in observation.targets:
        if item.target_id == removed_id:
            entries.append(
                CleanupTargetObservation(
                    target_id=item.target_id,
                    present=False,
                    observed_target=None,
                )
            )
            continue

        observed_target = item.observed_target
        if (
            item.present
            and type(observed_target) is DirectoryCleanupTarget
            and step.kind in {CleanupStepKind.DELETE_FILE, CleanupStepKind.REMOVE_EMPTY_DIRECTORY}
        ):
            retained = tuple(
                member
                for member in observed_target.immediate_members
                if member.target_id != removed_id
            )
            observed_target = replace(observed_target, immediate_members=retained)
        entries.append(
            CleanupTargetObservation(
                target_id=item.target_id,
                present=item.present,
                observed_target=observed_target,
                unexpected_reparse=item.unexpected_reparse,
            )
        )
    return CleanupObservation(run_id=observation.run_id, targets=tuple(entries))


class _JournalUnavailable(RuntimeError):
    pass


class _JournalConflict(RuntimeError):
    pass


def _operation_key(operation_id: str) -> str:
    return f"cleanup/{operation_id}/operation"


def _intent_key(operation_id: str, step_id: str) -> str:
    return f"cleanup/{operation_id}/steps/{step_id}/intent"


def _completion_key(operation_id: str, step_id: str) -> str:
    return f"cleanup/{operation_id}/steps/{step_id}/completion"


def _terminal_key(operation_id: str) -> str:
    return f"cleanup/{operation_id}/terminal"


def _read_journal(journal: CleanupJournal, key: str) -> CleanupJournalEntry | None:
    try:
        entry = journal.read(key)
    except Exception:
        raise _JournalUnavailable("cleanup journal read failed") from None
    if entry is None:
        return None
    if type(entry) is not CleanupJournalEntry or entry.key != key:
        raise _JournalConflict("cleanup journal returned a different key or record type")
    if entry.record_sha256 != cleanup_journal_record_sha256(entry.record):
        raise _JournalConflict("cleanup journal record canonical digest changed")
    return entry


def _create_journal_once(
    journal: CleanupJournal,
    *,
    key: str,
    record: CleanupJournalRecord,
) -> bool:
    digest = cleanup_journal_record_sha256(record)
    try:
        result = journal.create_once(key=key, record=record, record_sha256=digest)
    except Exception:
        raise _JournalUnavailable("cleanup journal create-once failed") from None
    if (
        type(result) is not CleanupJournalWriteResult
        or result.key != key
        or result.requested_sha256 != digest
    ):
        raise _JournalConflict("cleanup journal changed the create-once identity")
    if result.outcome is CleanupJournalWriteOutcome.CONFLICT:
        raise _JournalConflict("cleanup journal create-once conflict")
    if result.outcome is CleanupJournalWriteOutcome.OUTCOME_UNKNOWN:
        raise _JournalUnavailable("cleanup journal linearization is unknown")
    entry = _read_journal(journal, key)
    if (
        entry is None
        or entry.record_sha256 != digest
        or entry.record != record
        or result.observed_sha256 != digest
    ):
        raise _JournalConflict("cleanup journal did not durably read back exact canonical bytes")
    return result.outcome is CleanupJournalWriteOutcome.EXACT_ALREADY_PRESENT


def _target_sha256(target: CleanupTarget) -> str:
    if type(target) not in _TARGET_TYPES:
        raise TypeError("cleanup target must be an approved exact tagged type")
    return _canonical_sha256(_target_payload(target))


def _acquire_retained(
    observer: CleanupObserver,
    targets: tuple[CleanupTarget, ...],
) -> RetainedCleanupObservation:
    try:
        retained = observer.observe_retained(targets)
    except Exception:
        raise OSError("retained cleanup observation failed") from None
    if type(retained) is not RetainedCleanupObservation:
        raise OSError("cleanup observer returned an invalid retained observation")
    return retained


def _release_retained(
    observer: CleanupObserver,
    retained: RetainedCleanupObservation,
) -> None:
    try:
        observer.release_retained(retained)
    except Exception:
        raise OSError("retained cleanup guard release failed") from None


def _guard_for_step(
    retained: RetainedCleanupObservation,
    step: CleanupStep,
) -> RetainedTargetGuard:
    matches = tuple(guard for guard in retained.guards if guard.target_id == step.target.target_id)
    if len(matches) != 1:
        raise ValueError("exactly one retained guard is required for the cleanup step")
    return matches[0]


def _execute_step(
    *,
    executor: CleanupExecutor,
    step: CleanupStep,
    guard: RetainedTargetGuard,
    operation_id: str,
) -> AtomicMutationResult:
    digest = retained_guard_sha256(guard)
    if step.kind is CleanupStepKind.STOP_PROCESS:
        result = executor.compare_and_stop_process(
            guard=guard,
            operation_id=operation_id,
            step_id=step.step_id,
            expected_guard_sha256=digest,
        )
    elif step.kind is CleanupStepKind.REMOVE_MOUNT:
        result = executor.compare_and_remove_mount(
            guard=guard,
            operation_id=operation_id,
            step_id=step.step_id,
            expected_guard_sha256=digest,
        )
    elif step.kind is CleanupStepKind.DETACH_IMAGE:
        result = executor.compare_and_detach_image(
            guard=guard,
            operation_id=operation_id,
            step_id=step.step_id,
            expected_guard_sha256=digest,
        )
    elif step.kind is CleanupStepKind.DELETE_FILE:
        result = executor.compare_and_delete_file(
            guard=guard,
            operation_id=operation_id,
            step_id=step.step_id,
            expected_guard_sha256=digest,
        )
    else:
        result = executor.compare_and_remove_empty_directory(
            guard=guard,
            operation_id=operation_id,
            step_id=step.step_id,
            expected_guard_sha256=digest,
        )
    if type(result) is not AtomicMutationResult:
        raise TypeError("cleanup executor returned an invalid atomic result")
    if (
        result.operation_id != operation_id
        or result.step_id != step.step_id
        or result.expected_guard_sha256 != digest
    ):
        raise ValueError("cleanup executor changed the retained compare-and-act identity")
    return result


def _quarantined_result(
    *,
    request: CleanupRequest,
    request_digest: str,
    completed: tuple[str, ...],
    observed_sha256: str | None,
    reason: CleanupReason,
) -> CleanupExecutionResult:
    return CleanupExecutionResult(
        operation_id=request.operation_id,
        request_sha256=request_digest,
        outcome=CleanupOutcome.PRESERVED_QUARANTINED,
        completed_step_ids=completed,
        observed_sha256=observed_sha256,
        reason=reason,
        preserved=True,
        quarantine_required=True,
    )


def _journal_reason(error: Exception) -> CleanupReason:
    if type(error) is _JournalConflict:
        return CleanupReason.JOURNAL_CONFLICT
    return CleanupReason.JOURNAL_UNAVAILABLE


def _validate_operation_record(
    *,
    request: CleanupRequest,
    request_digest: str,
    record: CleanupOperationJournalRecord,
) -> CleanupPlan:
    if (
        record.operation_id != request.operation_id
        or record.request_sha256 != request_digest
        or record.expected_observation_sha256 != request.expected_observation_sha256
    ):
        raise _JournalConflict("cleanup operation journal does not bind the request")
    plan = plan_cleanup(request, record.initial_observation)
    if plan.disposition is not CleanupPlanDisposition.READY or plan.steps != record.steps:
        raise _JournalConflict("cleanup operation journal changed the exact plan")
    return plan


def _validate_intent_record(
    *,
    request: CleanupRequest,
    request_digest: str,
    step: CleanupStep,
    ordinal: int,
    expected_before: CleanupObservation,
    record: CleanupStepIntentJournalRecord,
) -> CleanupObservation:
    after = _project_after_step(expected_before, step)
    expected_target = next(
        item.observed_target
        for item in expected_before.targets
        if item.target_id == step.target.target_id
    )
    if expected_target is None:
        raise _JournalConflict("cleanup step intent targets an already absent object")
    if (
        record.operation_id != request.operation_id
        or record.request_sha256 != request_digest
        or record.step_id != step.step_id
        or record.ordinal != ordinal
        or record.step_kind is not step.kind
        or record.target_sha256 != _target_sha256(expected_target)
        or record.before_observation_sha256 != observation_sha256(expected_before)
        or record.after_observation_sha256 != observation_sha256(after)
    ):
        raise _JournalConflict("cleanup step intent changed its exact transition")
    return after


def _validate_completion_record(
    *,
    request: CleanupRequest,
    request_digest: str,
    intent: CleanupStepIntentJournalRecord,
    record: CleanupStepCompletionJournalRecord,
) -> None:
    if (
        record.operation_id != request.operation_id
        or record.request_sha256 != request_digest
        or record.step_id != intent.step_id
        or record.intent_sha256 != cleanup_journal_record_sha256(intent)
        or record.after_observation_sha256 != intent.after_observation_sha256
    ):
        raise _JournalConflict("cleanup step completion changed its exact intent binding")


def _completion_record(
    *,
    request: CleanupRequest,
    request_digest: str,
    intent: CleanupStepIntentJournalRecord,
    outcome: CleanupStepCompletionOutcome,
) -> CleanupStepCompletionJournalRecord:
    return CleanupStepCompletionJournalRecord(
        operation_id=request.operation_id,
        request_sha256=request_digest,
        step_id=intent.step_id,
        intent_sha256=cleanup_journal_record_sha256(intent),
        after_observation_sha256=intent.after_observation_sha256,
        outcome=outcome,
    )


def _completed_result(
    *,
    request: CleanupRequest,
    request_digest: str,
    completed_step_ids: tuple[str, ...],
    final_observation_sha256: str,
    idempotent: bool,
) -> CleanupExecutionResult:
    return CleanupExecutionResult(
        operation_id=request.operation_id,
        request_sha256=request_digest,
        outcome=CleanupOutcome.COMPLETED,
        completed_step_ids=completed_step_ids,
        observed_sha256=final_observation_sha256,
        reason=None,
        preserved=False,
        quarantine_required=False,
        idempotent=idempotent,
    )


def execute_cleanup(
    *,
    request: CleanupRequest,
    observer: CleanupObserver,
    executor: CleanupExecutor,
    journal: CleanupJournal,
    existing_result: CleanupExecutionResult | None = None,
) -> CleanupExecutionResult:
    """Execute or durably resume one retained-handle, identity-bound cleanup."""

    if type(request) is not CleanupRequest:
        raise TypeError("cleanup request must be the exact typed record")
    request_digest = cleanup_request_sha256(request)
    if existing_result is not None:
        if type(existing_result) is not CleanupExecutionResult:
            raise TypeError("existing cleanup result must be the exact typed record")
        if (
            existing_result.operation_id != request.operation_id
            or existing_result.request_sha256 != request_digest
            or existing_result.result_sha256 != cleanup_execution_result_sha256(existing_result)
        ):
            raise CleanupConflictError("existing cleanup result changed canonical identity")

    operation_key = _operation_key(request.operation_id)
    terminal_key = _terminal_key(request.operation_id)
    try:
        operation_entry = _read_journal(journal, operation_key)
        terminal_entry = _read_journal(journal, terminal_key)
    except (_JournalConflict, _JournalUnavailable) as error:
        return _quarantined_result(
            request=request,
            request_digest=request_digest,
            completed=(),
            observed_sha256=None,
            reason=_journal_reason(error),
        )

    if existing_result is not None and terminal_entry is None:
        raise CleanupConflictError("existing cleanup result lacks a durable terminal record")

    if operation_entry is None:
        if terminal_entry is not None:
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=(),
                observed_sha256=None,
                reason=CleanupReason.JOURNAL_CONFLICT,
            )
        try:
            retained_initial = _acquire_retained(observer, request.targets)
        except OSError:
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=(),
                observed_sha256=None,
                reason=CleanupReason.OBSERVATION_UNAVAILABLE,
            )
        initial = retained_initial.observation
        try:
            _release_retained(observer, retained_initial)
        except OSError:
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=(),
                observed_sha256=observation_sha256(initial),
                reason=CleanupReason.GUARD_RELEASE_FAILURE,
            )
        plan = plan_cleanup(request, initial)
        if plan.disposition is CleanupPlanDisposition.PRESERVE_AND_QUARANTINE:
            assert plan.reason is not None
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=(),
                observed_sha256=plan.observed_sha256,
                reason=plan.reason,
            )
        operation_record = CleanupOperationJournalRecord(
            operation_id=request.operation_id,
            request_sha256=request_digest,
            expected_observation_sha256=request.expected_observation_sha256,
            initial_observation=initial,
            steps=plan.steps,
        )
        try:
            _create_journal_once(journal, key=operation_key, record=operation_record)
        except (_JournalConflict, _JournalUnavailable) as error:
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=(),
                observed_sha256=plan.observed_sha256,
                reason=_journal_reason(error),
            )
    else:
        if type(operation_entry.record) is not CleanupOperationJournalRecord:
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=(),
                observed_sha256=None,
                reason=CleanupReason.JOURNAL_CONFLICT,
            )
        operation_record = operation_entry.record
        try:
            plan = _validate_operation_record(
                request=request,
                request_digest=request_digest,
                record=operation_record,
            )
        except _JournalConflict:
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=(),
                observed_sha256=None,
                reason=CleanupReason.JOURNAL_CONFLICT,
            )

    if terminal_entry is not None:
        if type(terminal_entry.record) is not CleanupTerminalJournalRecord:
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=(),
                observed_sha256=None,
                reason=CleanupReason.JOURNAL_CONFLICT,
            )
        durable_terminal = terminal_entry.record
        expected_terminal_steps = tuple(step.step_id for step in operation_record.steps)
        if (
            durable_terminal.operation_id != request.operation_id
            or durable_terminal.request_sha256 != request_digest
            or durable_terminal.completed_step_ids != expected_terminal_steps
        ):
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=(),
                observed_sha256=None,
                reason=CleanupReason.JOURNAL_CONFLICT,
            )
        if existing_result is not None and (
            durable_terminal.result_sha256 != existing_result.result_sha256
            or durable_terminal.completed_step_ids != existing_result.completed_step_ids
            or durable_terminal.final_observation_sha256 != existing_result.observed_sha256
        ):
            raise CleanupConflictError(
                "existing cleanup result does not match its durable terminal record"
            )

    expected = operation_record.initial_observation
    completed: list[str] = []
    ordinal = 1
    while ordinal <= len(operation_record.steps):
        step = operation_record.steps[ordinal - 1]
        intent_key = _intent_key(request.operation_id, step.step_id)
        completion_key = _completion_key(request.operation_id, step.step_id)
        try:
            intent_entry = _read_journal(journal, intent_key)
            completion_entry = _read_journal(journal, completion_key)
        except (_JournalConflict, _JournalUnavailable) as error:
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=tuple(completed),
                observed_sha256=observation_sha256(expected),
                reason=_journal_reason(error),
            )

        # A terminal record is a claim that every step was already reconciled
        # and durably completed.  Missing per-step evidence must never fall
        # through to the mutation path and recreate a destructive operation.
        if terminal_entry is not None and (intent_entry is None or completion_entry is None):
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=tuple(completed),
                observed_sha256=observation_sha256(expected),
                reason=CleanupReason.JOURNAL_CONFLICT,
            )

        intent: CleanupStepIntentJournalRecord | None = None
        projected = _project_after_step(expected, step)
        if intent_entry is not None:
            if type(intent_entry.record) is not CleanupStepIntentJournalRecord:
                return _quarantined_result(
                    request=request,
                    request_digest=request_digest,
                    completed=tuple(completed),
                    observed_sha256=observation_sha256(expected),
                    reason=CleanupReason.JOURNAL_CONFLICT,
                )
            intent = intent_entry.record
            try:
                projected = _validate_intent_record(
                    request=request,
                    request_digest=request_digest,
                    step=step,
                    ordinal=ordinal,
                    expected_before=expected,
                    record=intent,
                )
            except _JournalConflict:
                return _quarantined_result(
                    request=request,
                    request_digest=request_digest,
                    completed=tuple(completed),
                    observed_sha256=observation_sha256(expected),
                    reason=CleanupReason.JOURNAL_CONFLICT,
                )

        if completion_entry is not None:
            if intent is None or type(completion_entry.record) is not (
                CleanupStepCompletionJournalRecord
            ):
                return _quarantined_result(
                    request=request,
                    request_digest=request_digest,
                    completed=tuple(completed),
                    observed_sha256=observation_sha256(expected),
                    reason=CleanupReason.JOURNAL_CONFLICT,
                )
            try:
                _validate_completion_record(
                    request=request,
                    request_digest=request_digest,
                    intent=intent,
                    record=completion_entry.record,
                )
            except _JournalConflict:
                return _quarantined_result(
                    request=request,
                    request_digest=request_digest,
                    completed=tuple(completed),
                    observed_sha256=observation_sha256(expected),
                    reason=CleanupReason.JOURNAL_CONFLICT,
                )
            completed.append(step.step_id)
            expected = projected
            ordinal += 1
            continue

        # A later journal record while this step is incomplete would violate order.
        try:
            for later in operation_record.steps[ordinal:]:
                if (
                    _read_journal(journal, _intent_key(request.operation_id, later.step_id))
                    is not None
                    or _read_journal(
                        journal,
                        _completion_key(request.operation_id, later.step_id),
                    )
                    is not None
                ):
                    raise _JournalConflict("cleanup journal contains an out-of-order step")
        except (_JournalConflict, _JournalUnavailable) as error:
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=tuple(completed),
                observed_sha256=observation_sha256(expected),
                reason=_journal_reason(error),
            )

        try:
            retained_before = _acquire_retained(observer, request.targets)
        except OSError:
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=tuple(completed),
                observed_sha256=None,
                reason=CleanupReason.OBSERVATION_UNAVAILABLE,
            )
        before = retained_before.observation
        before_digest = observation_sha256(before)
        before_drift = _compare_observations(expected, before)
        after_drift = _compare_observations(projected, before)

        if intent is not None and after_drift is None:
            try:
                _release_retained(observer, retained_before)
                completion = _completion_record(
                    request=request,
                    request_digest=request_digest,
                    intent=intent,
                    outcome=CleanupStepCompletionOutcome.RECOVERED_EXACT_AFTER_CRASH,
                )
                _create_journal_once(journal, key=completion_key, record=completion)
            except OSError:
                return _quarantined_result(
                    request=request,
                    request_digest=request_digest,
                    completed=tuple(completed),
                    observed_sha256=before_digest,
                    reason=CleanupReason.GUARD_RELEASE_FAILURE,
                )
            except (_JournalConflict, _JournalUnavailable) as error:
                return _quarantined_result(
                    request=request,
                    request_digest=request_digest,
                    completed=tuple(completed),
                    observed_sha256=before_digest,
                    reason=_journal_reason(error),
                )
            completed.append(step.step_id)
            expected = projected
            ordinal += 1
            continue

        if before_drift is not None:
            try:
                _release_retained(observer, retained_before)
            except OSError:
                before_drift = CleanupReason.GUARD_RELEASE_FAILURE
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=tuple(completed),
                observed_sha256=before_digest,
                reason=before_drift,
            )

        try:
            guard = _guard_for_step(retained_before, step)
        except ValueError:
            with suppress(OSError):
                _release_retained(observer, retained_before)
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=tuple(completed),
                observed_sha256=before_digest,
                reason=CleanupReason.GUARD_DRIFT,
            )

        if intent is None:
            current_target = guard.target
            intent = CleanupStepIntentJournalRecord(
                operation_id=request.operation_id,
                request_sha256=request_digest,
                step_id=step.step_id,
                ordinal=ordinal,
                step_kind=step.kind,
                target_sha256=_target_sha256(current_target),
                before_observation_sha256=before_digest,
                after_observation_sha256=observation_sha256(projected),
                retained_guard_sha256=retained_guard_sha256(guard),
            )
            try:
                _create_journal_once(journal, key=intent_key, record=intent)
            except (_JournalConflict, _JournalUnavailable) as error:
                try:
                    _release_retained(observer, retained_before)
                except OSError:
                    return _quarantined_result(
                        request=request,
                        request_digest=request_digest,
                        completed=tuple(completed),
                        observed_sha256=before_digest,
                        reason=CleanupReason.GUARD_RELEASE_FAILURE,
                    )
                return _quarantined_result(
                    request=request,
                    request_digest=request_digest,
                    completed=tuple(completed),
                    observed_sha256=before_digest,
                    reason=_journal_reason(error),
                )

        mutation_result: AtomicMutationResult | None = None
        mutation_error = False
        try:
            mutation_result = _execute_step(
                executor=executor,
                step=step,
                guard=guard,
                operation_id=request.operation_id,
            )
        except Exception:
            mutation_error = True
        try:
            _release_retained(observer, retained_before)
        except OSError:
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=tuple(completed),
                observed_sha256=before_digest,
                reason=CleanupReason.GUARD_RELEASE_FAILURE,
            )
        if mutation_error or mutation_result is None:
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=tuple(completed),
                observed_sha256=before_digest,
                reason=CleanupReason.EXECUTOR_FAILURE,
            )
        if mutation_result.outcome is AtomicMutationOutcome.DRIFT:
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=tuple(completed),
                observed_sha256=before_digest,
                reason=CleanupReason.GUARD_DRIFT,
            )
        if mutation_result.outcome is AtomicMutationOutcome.OUTCOME_UNKNOWN:
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=tuple(completed),
                observed_sha256=before_digest,
                reason=CleanupReason.EXECUTOR_OUTCOME_UNKNOWN,
            )

        try:
            retained_after = _acquire_retained(observer, request.targets)
        except OSError:
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=tuple(completed),
                observed_sha256=None,
                reason=CleanupReason.OBSERVATION_UNAVAILABLE,
            )
        after = retained_after.observation
        after_digest = observation_sha256(after)
        drift = _compare_observations(projected, after)
        try:
            _release_retained(observer, retained_after)
        except OSError:
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=tuple(completed),
                observed_sha256=after_digest,
                reason=CleanupReason.GUARD_RELEASE_FAILURE,
            )
        if drift is not None:
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=tuple(completed),
                observed_sha256=after_digest,
                reason=drift,
            )
        completion_outcome = (
            CleanupStepCompletionOutcome.EXECUTOR_IDEMPOTENT
            if mutation_result.outcome is AtomicMutationOutcome.EXACT_ALREADY_APPLIED
            else CleanupStepCompletionOutcome.APPLIED
        )
        completion = _completion_record(
            request=request,
            request_digest=request_digest,
            intent=intent,
            outcome=completion_outcome,
        )
        try:
            _create_journal_once(journal, key=completion_key, record=completion)
        except (_JournalConflict, _JournalUnavailable) as error:
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=tuple(completed),
                observed_sha256=after_digest,
                reason=_journal_reason(error),
            )
        completed.append(step.step_id)
        expected = projected
        ordinal += 1

    try:
        retained_final = _acquire_retained(observer, request.targets)
    except OSError:
        return _quarantined_result(
            request=request,
            request_digest=request_digest,
            completed=tuple(completed),
            observed_sha256=None,
            reason=CleanupReason.OBSERVATION_UNAVAILABLE,
        )
    final_observation = retained_final.observation
    final_digest = observation_sha256(final_observation)
    final_drift = _compare_observations(expected, final_observation)
    try:
        _release_retained(observer, retained_final)
    except OSError:
        return _quarantined_result(
            request=request,
            request_digest=request_digest,
            completed=tuple(completed),
            observed_sha256=final_digest,
            reason=CleanupReason.GUARD_RELEASE_FAILURE,
        )
    if final_drift is not None:
        return _quarantined_result(
            request=request,
            request_digest=request_digest,
            completed=tuple(completed),
            observed_sha256=final_digest,
            reason=(
                CleanupReason.TERMINAL_STATE_DRIFT if terminal_entry is not None else final_drift
            ),
        )

    result = _completed_result(
        request=request,
        request_digest=request_digest,
        completed_step_ids=tuple(completed),
        final_observation_sha256=final_digest,
        idempotent=terminal_entry is not None,
    )
    terminal_record = CleanupTerminalJournalRecord(
        operation_id=request.operation_id,
        request_sha256=request_digest,
        completed_step_ids=tuple(completed),
        final_observation_sha256=final_digest,
        result_sha256=result.result_sha256,
    )
    if terminal_entry is not None:
        if (
            type(terminal_entry.record) is not CleanupTerminalJournalRecord
            or terminal_entry.record != terminal_record
        ):
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=tuple(completed),
                observed_sha256=final_digest,
                reason=CleanupReason.JOURNAL_CONFLICT,
            )
    else:
        try:
            was_existing = _create_journal_once(
                journal,
                key=terminal_key,
                record=terminal_record,
            )
        except (_JournalConflict, _JournalUnavailable) as error:
            return _quarantined_result(
                request=request,
                request_digest=request_digest,
                completed=tuple(completed),
                observed_sha256=final_digest,
                reason=_journal_reason(error),
            )
        if was_existing:
            result = replace(result, idempotent=True)

    if existing_result is not None and (
        existing_result.result_sha256 != terminal_record.result_sha256
        or _result_payload(existing_result) != _result_payload(result)
    ):
        raise CleanupConflictError(
            "existing cleanup result does not match durable canonical terminal state"
        )
    return result
