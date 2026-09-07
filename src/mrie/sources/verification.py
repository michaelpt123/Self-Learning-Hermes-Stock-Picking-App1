"""Read-only verification of the admitted raw-evidence inventory (ADR 0011).

This is a diagnostic path: it re-hashes every file beneath the governed raw path,
recomputes the recorded aggregate digest, and reports link counts other than one as
warnings. It deliberately does not use the fail-closed governed read routines, so a
drifted or aliased file is reported rather than raised.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import stat
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Final, Literal, cast

from mrie.errors import GovernedFileError, ImmutableWriteError, PathContainmentError
from mrie.paths import (
    GovernedDirectoryEntry,
    ensure_governed_directory,
    hold_governed_directory_inventory,
    inspect_existing_components,
    is_reparse_stat,
    resolve_project_path,
    safe_read_bytes,
    safe_write_new_bytes,
)

AGGREGATE_RULE: Final[str] = "path-sorted-upper"
_CHUNK_BYTES: Final[int] = 1 << 20
_SHA256_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[A-F0-9]{64}$")
_IDENTIFIER_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,254}$")
_ACTIVATION_FILE_PATTERN: Final[re.Pattern[str]] = re.compile(r"^(?P<generation>[0-9]{6})\.json$")
_FIRST_APPEND_ONLY_ACTIVATION_GENERATION: Final[int] = 2
_MAX_ACTIVATION_GENERATION: Final[int] = 999_999
ADMITTED_RAW_BASELINE_ID: Final[str] = (
    "raw-inventory-snapshot-c3b-20260828-20260831t023624z-8bcd4e003943"
)
ADMITTED_RAW_SNAPSHOT_ID: Final[str] = "snapshot-c3b-20260828-20260831t023624z-8bcd4e003943"
RawInventoryActivationMode = Literal["ADMITTED_LIVE", "SYNTHETIC_REHEARSAL"]
_RAW_INVENTORY_PATH: Final[Path] = Path("data/manifests/raw-inventory")
_YAHOO_RAW_PATH: Final[Path] = Path("data/raw/yahoo")
_SYNTHETIC_ROOT_MARKERS: Final[dict[Path, bytes]] = {
    Path("AGENTS.md"): b"# MRIE disposable incremental-refresh rehearsal root\n",
    Path("pyproject.toml"): b"[project]\nname='mrie-incremental-rehearsal'\n",
    Path("docs/ARCHITECTURE_BLUEPRINT.md"): (
        b"# Disposable MRIE IR-I1 synthetic rehearsal marker\n"
    ),
}


@dataclass(frozen=True, slots=True)
class RecordedRawInventory:
    """Identities recorded for an admitted raw snapshot."""

    file_count: int
    byte_total: int
    aggregate_sha256: str
    snapshot_manifest_sha256: str
    attempt_marker_name: str
    attempt_marker_sha256: str


ADMITTED_RAW_INVENTORY: Final[RecordedRawInventory] = RecordedRawInventory(
    file_count=62,
    byte_total=918_622,
    aggregate_sha256="E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B",
    snapshot_manifest_sha256="4CD1702FD4236B70A29104C7367BD82FF84947630D0D00C32AD97C63AEE61CA1",
    attempt_marker_name="checkpoint3b-initial-backfill-attempt.json",
    attempt_marker_sha256="A5F2CF6214E57CB73F8371075BADA2BDA92041F15E985DCC049C9975252A1DB5",
)
"""The Checkpoint 3B snapshot admitted as research input by ADR 0011 Decision 2."""


@dataclass(frozen=True, slots=True)
class RawInventoryEntry:
    """One regular file beneath the raw path, identified by content."""

    relative_path: str
    byte_count: int
    sha256: str
    link_count: int


@dataclass(frozen=True, slots=True)
class RawInventoryFileIdentity:
    """Stable path/content identity recorded in a versioned inventory manifest."""

    relative_path: str
    byte_count: int
    sha256: str

    def __post_init__(self) -> None:
        path = self.relative_path
        if (
            type(path) is not str
            or not path.startswith("data/raw/")
            or "\\" in path
            or path != Path(path).as_posix()
            or any(part in {"", ".", ".."} for part in path.split("/"))
        ):
            raise ValueError("raw inventory path must be canonical and project-relative")
        if type(self.byte_count) is not int or self.byte_count < 0:
            raise ValueError("raw inventory byte count is invalid")
        if type(self.sha256) is not str or _SHA256_PATTERN.fullmatch(self.sha256) is None:
            raise ValueError("raw inventory SHA-256 must be uppercase hexadecimal")


@dataclass(frozen=True, slots=True)
class RawVintageInventoryManifest:
    """Exact file inventory attributed to one immutable received vintage."""

    inventory_id: str
    snapshot_id: str
    snapshot_manifest_sha256: str
    entries: tuple[RawInventoryFileIdentity, ...]
    file_count: int
    byte_total: int
    aggregate_sha256: str
    schema_version: Literal["mrie.raw_vintage_inventory.v1"] = "mrie.raw_vintage_inventory.v1"

    def __post_init__(self) -> None:
        _validate_identifier(self.inventory_id, label="vintage inventory")
        _validate_identifier(self.snapshot_id, label="snapshot")
        _validate_sha256(self.snapshot_manifest_sha256, label="snapshot manifest")
        _validate_manifest_entries(
            self.entries,
            file_count=self.file_count,
            byte_total=self.byte_total,
            aggregate_sha256_value=self.aggregate_sha256,
            label="vintage inventory",
        )


@dataclass(frozen=True, slots=True)
class RawInventoryManifestReference:
    """Hash-bound reference to one exact vintage inventory manifest."""

    inventory_id: str
    manifest_sha256: str

    def __post_init__(self) -> None:
        _validate_identifier(self.inventory_id, label="vintage inventory")
        _validate_sha256(self.manifest_sha256, label="vintage inventory manifest")


@dataclass(frozen=True, slots=True)
class RawUnionInventoryManifest:
    """Exact union of every file admitted across named raw vintages."""

    union_inventory_id: str
    vintage_manifests: tuple[RawInventoryManifestReference, ...]
    entries: tuple[RawInventoryFileIdentity, ...]
    file_count: int
    byte_total: int
    aggregate_sha256: str
    schema_version: Literal["mrie.raw_union_inventory.v1"] = "mrie.raw_union_inventory.v1"

    def __post_init__(self) -> None:
        _validate_identifier(self.union_inventory_id, label="union inventory")
        if not self.vintage_manifests:
            raise ValueError("union inventory requires at least one vintage")
        identities = tuple(item.inventory_id for item in self.vintage_manifests)
        if identities != tuple(sorted(identities)) or len(identities) != len(set(identities)):
            raise ValueError("union vintage references must be sorted and unique")
        _validate_manifest_entries(
            self.entries,
            file_count=self.file_count,
            byte_total=self.byte_total,
            aggregate_sha256_value=self.aggregate_sha256,
            label="union inventory",
        )


@dataclass(frozen=True, slots=True)
class VersionedRawInventoryReport:
    """Read-only reconciliation of per-vintage manifests and their exact union."""

    root: str
    raw_path: str
    status: str
    union_inventory_id: str
    file_count: int
    byte_total: int
    aggregate_sha256: str | None
    findings: tuple[str, ...]
    warnings: tuple[str, ...]
    entries: tuple[RawInventoryEntry, ...]

    def as_dict(self) -> dict[str, object]:
        """Return stable JSON-compatible fields."""
        return {
            "root": self.root,
            "raw_path": self.raw_path,
            "status": self.status,
            "union_inventory_id": self.union_inventory_id,
            "file_count": self.file_count,
            "byte_total": self.byte_total,
            "aggregate_sha256": self.aggregate_sha256,
            "findings": list(self.findings),
            "warnings": list(self.warnings),
            "entries": [asdict(entry) for entry in self.entries],
        }

    def to_json(self) -> str:
        """Serialize deterministically with the same CLI surface as the legacy report."""
        return json.dumps(self.as_dict(), indent=2, ensure_ascii=False)


@dataclass(frozen=True, slots=True)
class ActiveRawInventoryIndex:
    """Publish-last discovery record for one exact versioned union."""

    union_inventory_id: str
    union_manifest_sha256: str
    vintage_manifests: tuple[RawInventoryManifestReference, ...]
    activation_mode: RawInventoryActivationMode
    schema_version: Literal["mrie.active_raw_inventory.v2"] = "mrie.active_raw_inventory.v2"

    def __post_init__(self) -> None:
        _validate_identifier(self.union_inventory_id, label="active union inventory")
        _validate_sha256(self.union_manifest_sha256, label="active union manifest")
        if self.activation_mode not in {"ADMITTED_LIVE", "SYNTHETIC_REHEARSAL"}:
            raise ValueError("active raw inventory mode is invalid")
        if not self.vintage_manifests:
            raise ValueError("active raw inventory requires vintage references")
        identities = tuple(item.inventory_id for item in self.vintage_manifests)
        if identities != tuple(sorted(identities)) or len(identities) != len(set(identities)):
            raise ValueError("active vintage references must be sorted and unique")


@dataclass(frozen=True, slots=True)
class RawInventoryActivationGeneration:
    """One append-only activation after the immutable ``active.json`` generation."""

    generation: int
    previous_activation_sha256: str
    union_inventory_id: str
    union_manifest_sha256: str
    vintage_manifests: tuple[RawInventoryManifestReference, ...]
    activation_mode: RawInventoryActivationMode
    schema_version: Literal["mrie.raw_inventory_activation.v3"] = "mrie.raw_inventory_activation.v3"

    def __post_init__(self) -> None:
        if (
            type(self.generation) is not int
            or self.generation < _FIRST_APPEND_ONLY_ACTIVATION_GENERATION
            or self.generation > _MAX_ACTIVATION_GENERATION
        ):
            raise ValueError("raw inventory activation generation is invalid")
        _validate_sha256(self.previous_activation_sha256, label="previous activation")
        _validate_identifier(self.union_inventory_id, label="active union inventory")
        _validate_sha256(self.union_manifest_sha256, label="active union manifest")
        if self.activation_mode not in {"ADMITTED_LIVE", "SYNTHETIC_REHEARSAL"}:
            raise ValueError("raw inventory activation mode is invalid")
        if not self.vintage_manifests:
            raise ValueError("raw inventory activation requires vintage references")
        identities = tuple(item.inventory_id for item in self.vintage_manifests)
        if identities != tuple(sorted(identities)) or len(identities) != len(set(identities)):
            raise ValueError("activation vintage references must be sorted and unique")


@dataclass(frozen=True, slots=True)
class PublishedRawInventorySet:
    """Exact paths and hashes behind a create-once active inventory index."""

    base_path: Path
    active_index_path: Path
    active_index_sha256: str
    union_manifest_path: Path
    union_manifest_sha256: str
    vintage_manifest_paths: tuple[Path, ...]
    vintage_manifest_sha256s: tuple[str, ...]
    activation_generation: int = 1


@dataclass(frozen=True, slots=True)
class _LoadedRawInventoryActivation:
    """Fully verified unique tip of the activation chain."""

    generation: int
    activation_path: Path
    activation_sha256: str
    activation_mode: RawInventoryActivationMode
    vintage_manifests: tuple[RawInventoryManifestReference, ...]
    vintages: tuple[RawVintageInventoryManifest, ...]
    union: RawUnionInventoryManifest


@dataclass(frozen=True, slots=True)
class RawInventoryReport:
    """Outcome of one raw-inventory verification."""

    root: str
    raw_path: str
    status: str
    aggregate_rule: str
    file_count: int
    byte_total: int
    aggregate_sha256: str | None
    expected: RecordedRawInventory
    findings: tuple[str, ...]
    warnings: tuple[str, ...]
    entries: tuple[RawInventoryEntry, ...]

    def as_dict(self) -> dict[str, object]:
        """Return stable JSON-compatible fields."""
        return {
            "root": self.root,
            "raw_path": self.raw_path,
            "status": self.status,
            "aggregate_rule": self.aggregate_rule,
            "file_count": self.file_count,
            "byte_total": self.byte_total,
            "aggregate_sha256": self.aggregate_sha256,
            "expected": asdict(self.expected),
            "findings": list(self.findings),
            "warnings": list(self.warnings),
            "entries": [asdict(entry) for entry in self.entries],
        }

    def to_json(self) -> str:
        """Serialize deterministically."""
        return json.dumps(self.as_dict(), indent=2, ensure_ascii=False)


def _hash_regular_file(path: Path) -> tuple[str, int, int]:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        info = os.fstat(handle.fileno())
        for chunk in iter(lambda: handle.read(_CHUNK_BYTES), b""):
            digest.update(chunk)
    return digest.hexdigest().upper(), info.st_size, info.st_nlink


def _relative_posix(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def inventory_raw_tree(
    root: Path, raw_path: Path
) -> tuple[tuple[RawInventoryEntry, ...], tuple[str, ...]]:
    """Hash every regular file beneath ``raw_path`` without following any reparse entry."""
    resolved_root = Path(os.path.abspath(root))
    resolved_raw = resolve_project_path(raw_path, resolved_root)
    inspect_existing_components(resolved_raw, resolved_root)
    if not resolved_raw.is_dir():
        return (), ()
    findings: list[str] = []
    entries: list[RawInventoryEntry] = []
    pending: list[Path] = [resolved_raw]
    while pending:
        directory = pending.pop()
        with os.scandir(directory) as scanner:
            for item in scanner:
                item_path = Path(item.path)
                item_stat = item.stat(follow_symlinks=False)
                if is_reparse_stat(item_stat):
                    findings.append(
                        f"Reparse entry refused: {_relative_posix(resolved_root, item_path)}"
                    )
                    continue
                if item.is_dir(follow_symlinks=False):
                    pending.append(item_path)
                    continue
                if not item.is_file(follow_symlinks=False):
                    findings.append(
                        f"Non-regular entry refused: {_relative_posix(resolved_root, item_path)}"
                    )
                    continue
                sha256, byte_count, link_count = _hash_regular_file(item_path)
                entries.append(
                    RawInventoryEntry(
                        _relative_posix(resolved_root, item_path), byte_count, sha256, link_count
                    )
                )
    entries.sort(key=lambda entry: entry.relative_path)
    return tuple(entries), tuple(findings)


def aggregate_digest(entries: tuple[RawInventoryEntry, ...]) -> str:
    """SHA-256 over ``SHA256  BYTES  PATH\\n`` lines in ordinal path order (upper-case hex)."""
    ordered = sorted(entries, key=lambda entry: entry.relative_path)
    text = "".join(
        f"{entry.sha256}  {entry.byte_count}  {entry.relative_path}\n" for entry in ordered
    )
    return hashlib.sha256(text.encode("utf-8")).hexdigest().upper()


def _validate_identifier(value: str, *, label: str) -> None:
    if type(value) is not str or _IDENTIFIER_PATTERN.fullmatch(value) is None:
        raise ValueError(f"{label} identity is invalid")


def _validate_sha256(value: str, *, label: str) -> None:
    if type(value) is not str or _SHA256_PATTERN.fullmatch(value) is None:
        raise ValueError(f"{label} SHA-256 must be uppercase hexadecimal")


def _identity_aggregate(entries: tuple[RawInventoryFileIdentity, ...]) -> str:
    text = "".join(
        f"{entry.sha256}  {entry.byte_count}  {entry.relative_path}\n" for entry in entries
    )
    return hashlib.sha256(text.encode("utf-8")).hexdigest().upper()


def _validate_manifest_entries(
    entries: tuple[RawInventoryFileIdentity, ...],
    *,
    file_count: int,
    byte_total: int,
    aggregate_sha256_value: str,
    label: str,
) -> None:
    if type(entries) is not tuple or not entries:
        raise ValueError(f"{label} entries must be a nonempty tuple")
    if any(type(entry) is not RawInventoryFileIdentity for entry in entries):
        raise ValueError(f"{label} entry type is invalid")
    paths = tuple(entry.relative_path for entry in entries)
    if paths != tuple(sorted(paths)) or len(paths) != len(set(paths)):
        raise ValueError(f"{label} entries must be path-sorted and unique")
    if type(file_count) is not int or file_count != len(entries):
        raise ValueError(f"{label} file count does not reconcile")
    observed_bytes = sum(entry.byte_count for entry in entries)
    if type(byte_total) is not int or byte_total != observed_bytes:
        raise ValueError(f"{label} byte total does not reconcile")
    _validate_sha256(aggregate_sha256_value, label=label)
    if aggregate_sha256_value != _identity_aggregate(entries):
        raise ValueError(f"{label} aggregate SHA-256 does not reconcile")


def raw_inventory_file_identities(
    entries: tuple[RawInventoryEntry, ...],
) -> tuple[RawInventoryFileIdentity, ...]:
    """Drop diagnostic link counts from one exact, path-sorted inventory."""
    return tuple(
        RawInventoryFileIdentity(entry.relative_path, entry.byte_count, entry.sha256)
        for entry in entries
    )


def build_raw_vintage_inventory(
    *,
    inventory_id: str,
    snapshot_id: str,
    snapshot_manifest_sha256: str,
    entries: tuple[RawInventoryFileIdentity, ...],
) -> RawVintageInventoryManifest:
    """Build one internally reconciled, deterministic per-vintage manifest."""
    ordered = tuple(sorted(entries, key=lambda entry: entry.relative_path))
    return RawVintageInventoryManifest(
        inventory_id=inventory_id,
        snapshot_id=snapshot_id,
        snapshot_manifest_sha256=snapshot_manifest_sha256,
        entries=ordered,
        file_count=len(ordered),
        byte_total=sum(entry.byte_count for entry in ordered),
        aggregate_sha256=_identity_aggregate(ordered),
    )


def canonical_raw_inventory_manifest_bytes(
    manifest: RawVintageInventoryManifest | RawUnionInventoryManifest,
) -> bytes:
    """Serialize a validated versioned inventory manifest deterministically."""
    if type(manifest) not in {RawVintageInventoryManifest, RawUnionInventoryManifest}:
        raise ValueError("raw inventory manifest type is invalid")
    # Re-running the frozen dataclass invariant catches forged instances whose
    # fields were modified through object.__setattr__ after construction.
    manifest.__post_init__()
    return json.dumps(
        asdict(manifest),
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def raw_inventory_manifest_sha256(
    manifest: RawVintageInventoryManifest | RawUnionInventoryManifest,
) -> str:
    """Return the content identity of one canonical versioned inventory manifest."""
    return hashlib.sha256(canonical_raw_inventory_manifest_bytes(manifest)).hexdigest().upper()


def canonical_active_raw_inventory_bytes(index: ActiveRawInventoryIndex) -> bytes:
    """Serialize the publish-last discovery index deterministically."""
    if type(index) is not ActiveRawInventoryIndex:
        raise ValueError("active raw inventory index type is invalid")
    index.__post_init__()
    return json.dumps(
        asdict(index),
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def canonical_raw_inventory_activation_bytes(
    activation: RawInventoryActivationGeneration,
) -> bytes:
    """Serialize one validated append-only activation generation deterministically."""
    if type(activation) is not RawInventoryActivationGeneration:
        raise ValueError("raw inventory activation type is invalid")
    activation.__post_init__()
    return json.dumps(
        asdict(activation),
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def _manifest_file_path(base: Path, kind: str, digest: str) -> Path:
    if kind not in {"vintages", "unions"}:
        raise ValueError("raw inventory manifest kind is invalid")
    _validate_sha256(digest, label="raw inventory manifest")
    return base / kind / digest[:2] / f"{digest}.json"


def _publish_exact_bytes(path: Path, payload: bytes, root: Path) -> None:
    existing = safe_read_bytes(path, root, required=False)
    if existing is None:
        ensure_governed_directory(path.parent, root)
        try:
            safe_write_new_bytes(path, payload, root)
        except FileExistsError:
            existing = safe_read_bytes(path, root)
            if existing != payload:
                raise ValueError("raw inventory publication identity collision") from None
    elif existing != payload:
        raise ValueError("raw inventory publication identity collision")
    if safe_read_bytes(path, root) != payload:
        raise ValueError("raw inventory publication could not be reverified")


def _required_activation_mode(root: Path) -> RawInventoryActivationMode:
    """Derive the only permissible mode from the governed root itself."""
    marker_matches = tuple(
        safe_read_bytes(root / relative, root, required=False) == expected
        for relative, expected in _SYNTHETIC_ROOT_MARKERS.items()
    )
    if all(marker_matches):
        return "SYNTHETIC_REHEARSAL"
    if any(marker_matches):
        raise ValueError("raw inventory root has an incomplete synthetic isolation identity")
    return "ADMITTED_LIVE"


def validate_admitted_live_baseline(
    vintage: RawVintageInventoryManifest,
    raw_report: RawInventoryReport,
) -> None:
    """Refuse live activation unless the exact ADR 0011 baseline was freshly proved.

    A caller-supplied, merely self-consistent vintage is not sufficient authority for
    an authoritative activation.  The report must come from ``verify_raw_inventory``
    while the admitted 62-file tree is still the complete raw tree; a future live
    orchestration must obtain it before adding any child-vintage evidence.
    """
    if type(vintage) is not RawVintageInventoryManifest:
        raise ValueError("admitted live baseline vintage type is invalid")
    vintage.__post_init__()
    if type(raw_report) is not RawInventoryReport:
        raise ValueError("admitted live baseline report type is invalid")
    if (
        vintage.inventory_id != ADMITTED_RAW_BASELINE_ID
        or vintage.snapshot_id != ADMITTED_RAW_SNAPSHOT_ID
        or vintage.snapshot_manifest_sha256 != ADMITTED_RAW_INVENTORY.snapshot_manifest_sha256
        or vintage.file_count != ADMITTED_RAW_INVENTORY.file_count
        or vintage.byte_total != ADMITTED_RAW_INVENTORY.byte_total
        or vintage.aggregate_sha256 != ADMITTED_RAW_INVENTORY.aggregate_sha256
        or raw_report.status not in {"PASS", "WARN"}
        or raw_report.expected != ADMITTED_RAW_INVENTORY
        or raw_report.file_count != ADMITTED_RAW_INVENTORY.file_count
        or raw_report.byte_total != ADMITTED_RAW_INVENTORY.byte_total
        or raw_report.aggregate_sha256 != ADMITTED_RAW_INVENTORY.aggregate_sha256
        or raw_report.findings
        or raw_inventory_file_identities(raw_report.entries) != vintage.entries
    ):
        raise ValueError("admitted live baseline does not match the ADR 0011 constants")


def _is_exact_admitted_baseline(vintage: RawVintageInventoryManifest) -> bool:
    """Return whether a vintage is cryptographically bound to the ADR 0011 baseline."""
    return (
        vintage.inventory_id == ADMITTED_RAW_BASELINE_ID
        and vintage.snapshot_id == ADMITTED_RAW_SNAPSHOT_ID
        and vintage.snapshot_manifest_sha256 == ADMITTED_RAW_INVENTORY.snapshot_manifest_sha256
        and vintage.file_count == ADMITTED_RAW_INVENTORY.file_count
        and vintage.byte_total == ADMITTED_RAW_INVENTORY.byte_total
        and vintage.aggregate_sha256 == ADMITTED_RAW_INVENTORY.aggregate_sha256
    )


def _versioned_link_count_disposition(
    entries: tuple[RawInventoryEntry, ...],
    vintages: tuple[RawVintageInventoryManifest, ...],
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Classify aliases using exact vintage ownership, not a caller-selected mode.

    The historical ADR 0011 baseline is the sole compatibility exception.  A
    non-unit link count is only a warning when the observed path/content identity
    belongs exclusively to that exact admitted vintage.  Any synthetic or later
    vintage alias is a verification failure.
    """
    admitted = tuple(vintage for vintage in vintages if _is_exact_admitted_baseline(vintage))
    admitted_vintage = admitted[0] if len(admitted) == 1 else None
    owners_by_entry: dict[RawInventoryFileIdentity, set[str]] = {}
    for vintage in vintages:
        for identity in vintage.entries:
            owners_by_entry.setdefault(identity, set()).add(vintage.inventory_id)

    findings: list[str] = []
    warnings: list[str] = []
    for entry in entries:
        if entry.link_count == 1:
            continue
        message = f"Link count {entry.link_count} for {entry.relative_path}"
        identity = RawInventoryFileIdentity(
            relative_path=entry.relative_path,
            byte_count=entry.byte_count,
            sha256=entry.sha256,
        )
        owners = owners_by_entry.get(identity, set())
        if (
            admitted_vintage is not None
            and owners == {admitted_vintage.inventory_id}
            and identity in admitted_vintage.entries
        ):
            warnings.append(message)
        else:
            findings.append(f"Non-admitted raw evidence has {message.lower()}.")
    return tuple(findings), tuple(warnings)


def _require_strict_reference_extension(
    previous: tuple[RawInventoryManifestReference, ...],
    proposed: tuple[RawInventoryManifestReference, ...],
) -> None:
    """Require an append-only vintage-reference set with at least one new member."""
    previous_by_id = {reference.inventory_id: reference.manifest_sha256 for reference in previous}
    proposed_by_id = {reference.inventory_id: reference.manifest_sha256 for reference in proposed}
    removed = sorted(set(previous_by_id) - set(proposed_by_id))
    if removed:
        raise ValueError("raw inventory activation removes prior vintage references")
    rebound = sorted(
        inventory_id
        for inventory_id, digest in previous_by_id.items()
        if proposed_by_id.get(inventory_id) != digest
    )
    if rebound:
        raise ValueError("raw inventory activation rebinds prior vintage references")
    if len(proposed_by_id) <= len(previous_by_id):
        raise ValueError("raw inventory activation must strictly extend prior vintage references")


def publish_versioned_raw_inventory(
    root: Path,
    manifest_path: Path,
    *,
    raw_path: Path,
    activation_mode: RawInventoryActivationMode,
    vintages: tuple[RawVintageInventoryManifest, ...],
    union: RawUnionInventoryManifest,
    admitted_baseline_report: RawInventoryReport | None = None,
) -> PublishedRawInventorySet:
    """Create canonical content records, then append one activation last.

    The manifest namespace must be outside the governed raw tree so the union has
    no self-referential content hash. ``active.json`` remains immutable generation
    one for backward compatibility. Later generations use deterministic create-once
    files beneath ``activations``. Orphan content records are inert after a crash.
    """
    resolved_root = Path(os.path.abspath(root))
    base = resolve_project_path(manifest_path, resolved_root)
    resolved_raw = resolve_project_path(raw_path, resolved_root)
    if base != resolved_root / _RAW_INVENTORY_PATH:
        raise ValueError("versioned inventory requires its exact governed manifest destination")
    if resolved_raw != resolved_root / _YAHOO_RAW_PATH:
        raise ValueError("versioned inventory requires its exact governed Yahoo raw destination")
    required_mode = _required_activation_mode(resolved_root)
    if activation_mode != required_mode:
        raise ValueError("raw inventory activation mode does not match its isolated root")
    current_before_publication = _load_raw_inventory_activation(resolved_root, base)
    if (
        current_before_publication is not None
        and current_before_publication.activation_mode != activation_mode
    ):
        raise ValueError("raw inventory activation cannot cross activation modes")
    if activation_mode == "ADMITTED_LIVE":
        baselines = tuple(
            vintage for vintage in vintages if vintage.inventory_id == ADMITTED_RAW_BASELINE_ID
        )
        if len(baselines) != 1 or admitted_baseline_report is None:
            raise ValueError("admitted live activation requires one exact baseline proof")
        validate_admitted_live_baseline(baselines[0], admitted_baseline_report)
        if current_before_publication is None:
            if len(vintages) != 1:
                raise ValueError(
                    "admitted live activation must independently anchor its baseline first"
                )
            independently_verified = verify_raw_inventory(
                resolved_root,
                resolved_raw,
                ADMITTED_RAW_INVENTORY,
            )
            if independently_verified != admitted_baseline_report:
                raise ValueError("admitted live baseline report was not independently reproduced")
    elif activation_mode == "SYNTHETIC_REHEARSAL":
        if admitted_baseline_report is not None:
            raise ValueError("synthetic activation cannot accept a live baseline proof")
        if current_before_publication is None and len(vintages) != 1:
            raise ValueError("synthetic activation must anchor one isolated baseline first")
    else:
        raise ValueError("raw inventory activation mode is invalid")

    ensure_governed_directory(base, resolved_root)
    rebuilt = build_raw_union_inventory(
        union_inventory_id=union.union_inventory_id,
        vintages=vintages,
    )
    if rebuilt != union:
        raise ValueError("union inventory does not reconcile to supplied vintages")

    admitted_alias_paths: tuple[str, ...] = ()
    if activation_mode == "ADMITTED_LIVE":
        if admitted_baseline_report is None:  # pragma: no cover - established above
            raise ValueError("admitted live activation lost its baseline proof")
        raw_prefix = f"{_YAHOO_RAW_PATH.as_posix()}/"
        admitted_alias_paths = tuple(
            entry.relative_path.removeprefix(raw_prefix)
            for entry in admitted_baseline_report.entries
            if entry.link_count != 1 and entry.relative_path.startswith(raw_prefix)
        )

    vintage_paths: list[Path] = []
    vintage_hashes: list[str] = []
    for vintage in sorted(vintages, key=lambda item: item.inventory_id):
        payload = canonical_raw_inventory_manifest_bytes(vintage)
        digest = hashlib.sha256(payload).hexdigest().upper()
        path = _manifest_file_path(base, "vintages", digest)
        _publish_exact_bytes(path, payload, resolved_root)
        vintage_paths.append(path)
        vintage_hashes.append(digest)

    union_payload = canonical_raw_inventory_manifest_bytes(union)
    union_digest = hashlib.sha256(union_payload).hexdigest().upper()
    union_path = _manifest_file_path(base, "unions", union_digest)
    _publish_exact_bytes(union_path, union_payload, resolved_root)
    with hold_governed_directory_inventory(
        resolved_raw,
        resolved_root,
        recursive=True,
        hold_regular_files=True,
        skip_relative_file_paths=admitted_alias_paths,
    ):
        allowed_statuses = {"PASS", "WARN"} if activation_mode == "ADMITTED_LIVE" else {"PASS"}

        def reverify_for_activation() -> VersionedRawInventoryReport:
            refreshed = verify_versioned_raw_inventory(
                resolved_root,
                resolved_raw,
                vintages=vintages,
                union=union,
            )
            if refreshed.status not in allowed_statuses:
                raise ValueError("raw tree and snapshot-bound union failed activation verification")
            return refreshed

        reverify_for_activation()

        current = _load_raw_inventory_activation(resolved_root, base)
        if current is not None and current.activation_mode != activation_mode:
            raise ValueError("raw inventory activation cannot cross activation modes")
        if current is not None and current.union == union:
            reverify_for_activation()
            activation_path = current.activation_path
            activation_digest = current.activation_sha256
            generation = current.generation
        elif current is None:
            generation = 1
            index = ActiveRawInventoryIndex(
                union_inventory_id=union.union_inventory_id,
                union_manifest_sha256=union_digest,
                vintage_manifests=union.vintage_manifests,
                activation_mode=activation_mode,
            )
            activation_payload = canonical_active_raw_inventory_bytes(index)
            activation_digest = hashlib.sha256(activation_payload).hexdigest().upper()
            activation_path = base / "active.json"
            reverify_for_activation()
            _publish_exact_bytes(activation_path, activation_payload, resolved_root)
        else:
            _require_strict_reference_extension(
                current.vintage_manifests,
                union.vintage_manifests,
            )
            generation = current.generation + 1
            if generation > _MAX_ACTIVATION_GENERATION:
                raise ValueError("raw inventory activation generation limit is exhausted")
            activation = RawInventoryActivationGeneration(
                generation=generation,
                previous_activation_sha256=current.activation_sha256,
                union_inventory_id=union.union_inventory_id,
                union_manifest_sha256=union_digest,
                vintage_manifests=union.vintage_manifests,
                activation_mode=activation_mode,
            )
            activation_payload = canonical_raw_inventory_activation_bytes(activation)
            activation_digest = hashlib.sha256(activation_payload).hexdigest().upper()
            activation_path = base / "activations" / f"{generation:06d}.json"
            reverify_for_activation()
            _publish_exact_bytes(activation_path, activation_payload, resolved_root)

        confirmed = _load_raw_inventory_activation(resolved_root, base)
        if (
            confirmed is None
            or confirmed.generation != generation
            or confirmed.activation_path != activation_path
            or confirmed.activation_sha256 != activation_digest
            or confirmed.activation_mode != activation_mode
            or confirmed.union != union
        ):
            raise ValueError("raw inventory activation changed concurrently")
    return PublishedRawInventorySet(
        base_path=base,
        active_index_path=activation_path,
        active_index_sha256=activation_digest,
        union_manifest_path=union_path,
        union_manifest_sha256=union_digest,
        vintage_manifest_paths=tuple(vintage_paths),
        vintage_manifest_sha256s=tuple(vintage_hashes),
        activation_generation=generation,
    )


def _object(document: object, *, label: str) -> dict[str, object]:
    if type(document) is not dict or any(type(key) is not str for key in document):
        raise ValueError(f"{label} document is not a JSON object")
    return document


def _string(document: dict[str, object], key: str, *, label: str) -> str:
    value = document.get(key)
    if type(value) is not str:
        raise ValueError(f"{label} {key} is invalid")
    return value


def _integer(document: dict[str, object], key: str, *, label: str) -> int:
    value = document.get(key)
    if type(value) is not int:
        raise ValueError(f"{label} {key} is invalid")
    return value


def _parse_file_identities(value: object, *, label: str) -> tuple[RawInventoryFileIdentity, ...]:
    if type(value) is not list:
        raise ValueError(f"{label} entries are invalid")
    entries: list[RawInventoryFileIdentity] = []
    for item in value:
        entry = _object(item, label=f"{label} entry")
        if set(entry) != {"relative_path", "byte_count", "sha256"}:
            raise ValueError(f"{label} entry fields are invalid")
        entries.append(
            RawInventoryFileIdentity(
                relative_path=_string(entry, "relative_path", label=label),
                byte_count=_integer(entry, "byte_count", label=label),
                sha256=_string(entry, "sha256", label=label),
            )
        )
    return tuple(entries)


def _parse_references(value: object, *, label: str) -> tuple[RawInventoryManifestReference, ...]:
    if type(value) is not list:
        raise ValueError(f"{label} vintage references are invalid")
    references: list[RawInventoryManifestReference] = []
    for item in value:
        reference = _object(item, label=f"{label} reference")
        if set(reference) != {"inventory_id", "manifest_sha256"}:
            raise ValueError(f"{label} reference fields are invalid")
        references.append(
            RawInventoryManifestReference(
                inventory_id=_string(reference, "inventory_id", label=label),
                manifest_sha256=_string(reference, "manifest_sha256", label=label),
            )
        )
    return tuple(references)


def _load_vintage(payload: bytes) -> RawVintageInventoryManifest:
    document = _object(json.loads(payload), label="vintage inventory")
    expected = {
        "schema_version",
        "inventory_id",
        "snapshot_id",
        "snapshot_manifest_sha256",
        "entries",
        "file_count",
        "byte_total",
        "aggregate_sha256",
    }
    if set(document) != expected:
        raise ValueError("vintage inventory fields are invalid")
    manifest = RawVintageInventoryManifest(
        inventory_id=_string(document, "inventory_id", label="vintage inventory"),
        snapshot_id=_string(document, "snapshot_id", label="vintage inventory"),
        snapshot_manifest_sha256=_string(
            document, "snapshot_manifest_sha256", label="vintage inventory"
        ),
        entries=_parse_file_identities(document["entries"], label="vintage inventory"),
        file_count=_integer(document, "file_count", label="vintage inventory"),
        byte_total=_integer(document, "byte_total", label="vintage inventory"),
        aggregate_sha256=_string(document, "aggregate_sha256", label="vintage inventory"),
    )
    if canonical_raw_inventory_manifest_bytes(manifest) != payload:
        raise ValueError("vintage inventory is not canonical")
    return manifest


def _load_union(payload: bytes) -> RawUnionInventoryManifest:
    document = _object(json.loads(payload), label="union inventory")
    expected = {
        "schema_version",
        "union_inventory_id",
        "vintage_manifests",
        "entries",
        "file_count",
        "byte_total",
        "aggregate_sha256",
    }
    if set(document) != expected:
        raise ValueError("union inventory fields are invalid")
    manifest = RawUnionInventoryManifest(
        union_inventory_id=_string(document, "union_inventory_id", label="union inventory"),
        vintage_manifests=_parse_references(document["vintage_manifests"], label="union inventory"),
        entries=_parse_file_identities(document["entries"], label="union inventory"),
        file_count=_integer(document, "file_count", label="union inventory"),
        byte_total=_integer(document, "byte_total", label="union inventory"),
        aggregate_sha256=_string(document, "aggregate_sha256", label="union inventory"),
    )
    if canonical_raw_inventory_manifest_bytes(manifest) != payload:
        raise ValueError("union inventory is not canonical")
    return manifest


def _load_active_index(payload: bytes) -> ActiveRawInventoryIndex:
    document = _object(json.loads(payload), label="active raw inventory")
    expected = {
        "schema_version",
        "union_inventory_id",
        "union_manifest_sha256",
        "vintage_manifests",
        "activation_mode",
    }
    if set(document) != expected:
        raise ValueError("active raw inventory fields are invalid")
    index = ActiveRawInventoryIndex(
        union_inventory_id=_string(document, "union_inventory_id", label="active raw inventory"),
        union_manifest_sha256=_string(
            document, "union_manifest_sha256", label="active raw inventory"
        ),
        vintage_manifests=_parse_references(
            document["vintage_manifests"], label="active raw inventory"
        ),
        activation_mode=cast(
            RawInventoryActivationMode,
            _string(document, "activation_mode", label="active raw inventory"),
        ),
    )
    if canonical_active_raw_inventory_bytes(index) != payload:
        raise ValueError("active raw inventory index is not canonical")
    return index


def _load_activation_generation(payload: bytes) -> RawInventoryActivationGeneration:
    document = _object(json.loads(payload), label="raw inventory activation")
    expected = {
        "schema_version",
        "generation",
        "previous_activation_sha256",
        "union_inventory_id",
        "union_manifest_sha256",
        "vintage_manifests",
        "activation_mode",
    }
    if set(document) != expected:
        raise ValueError("raw inventory activation fields are invalid")
    activation = RawInventoryActivationGeneration(
        generation=_integer(document, "generation", label="raw inventory activation"),
        previous_activation_sha256=_string(
            document,
            "previous_activation_sha256",
            label="raw inventory activation",
        ),
        union_inventory_id=_string(
            document,
            "union_inventory_id",
            label="raw inventory activation",
        ),
        union_manifest_sha256=_string(
            document,
            "union_manifest_sha256",
            label="raw inventory activation",
        ),
        vintage_manifests=_parse_references(
            document["vintage_manifests"],
            label="raw inventory activation",
        ),
        activation_mode=cast(
            RawInventoryActivationMode,
            _string(
                document,
                "activation_mode",
                label="raw inventory activation",
            ),
        ),
    )
    if canonical_raw_inventory_activation_bytes(activation) != payload:
        raise ValueError("raw inventory activation is not canonical")
    return activation


def _load_inventory_target(
    root: Path,
    base: Path,
    *,
    union_inventory_id: str,
    union_manifest_sha256: str,
    vintage_manifests: tuple[RawInventoryManifestReference, ...],
) -> tuple[tuple[RawVintageInventoryManifest, ...], RawUnionInventoryManifest]:
    union_path = _manifest_file_path(base, "unions", union_manifest_sha256)
    union_payload = safe_read_bytes(union_path, root)
    if hashlib.sha256(union_payload).hexdigest().upper() != union_manifest_sha256:
        raise ValueError("active union manifest hash does not reconcile")
    union = _load_union(union_payload)
    if (
        union.union_inventory_id != union_inventory_id
        or union.vintage_manifests != vintage_manifests
    ):
        raise ValueError("active union identity does not reconcile")
    vintages: list[RawVintageInventoryManifest] = []
    for reference in vintage_manifests:
        path = _manifest_file_path(base, "vintages", reference.manifest_sha256)
        payload = safe_read_bytes(path, root)
        if hashlib.sha256(payload).hexdigest().upper() != reference.manifest_sha256:
            raise ValueError("active vintage manifest hash does not reconcile")
        vintage = _load_vintage(payload)
        if vintage.inventory_id != reference.inventory_id:
            raise ValueError("active vintage identity does not reconcile")
        vintages.append(vintage)
    rebuilt = build_raw_union_inventory(
        union_inventory_id=union.union_inventory_id,
        vintages=tuple(vintages),
    )
    if rebuilt != union:
        raise ValueError("active union does not reconcile to its vintages")
    return tuple(vintages), union


def _activation_record_payloads(
    root: Path,
    base: Path,
    base_entries: tuple[GovernedDirectoryEntry, ...],
) -> tuple[tuple[int, Path, bytes], ...]:
    activation_directory = base / "activations"
    directory_entries = tuple(
        entry
        for entry in base_entries
        if entry.path.parent == base and entry.name == activation_directory.name
    )
    if not directory_entries:
        return ()
    if len(directory_entries) != 1:
        raise ValueError("raw inventory activation namespace is ambiguous")
    directory_entry = directory_entries[0]
    if is_reparse_stat(directory_entry.stat_result) or not stat.S_ISDIR(
        directory_entry.stat_result.st_mode
    ):
        raise ValueError("raw inventory activation namespace is not a real directory")

    records: list[tuple[int, Path, bytes]] = []
    with hold_governed_directory_inventory(
        activation_directory,
        root,
        recursive=True,
        hold_regular_files=True,
    ) as entries:
        direct_entries = tuple(
            entry for entry in entries if entry.path.parent == activation_directory
        )
        for entry in direct_entries:
            match = _ACTIVATION_FILE_PATTERN.fullmatch(entry.name)
            if (
                match is None
                or is_reparse_stat(entry.stat_result)
                or not stat.S_ISREG(entry.stat_result.st_mode)
                or entry.stat_result.st_nlink != 1
            ):
                raise ValueError(f"extra or unsafe raw inventory activation entry: {entry.name}")
            generation = int(match.group("generation"))
            if generation < _FIRST_APPEND_ONLY_ACTIVATION_GENERATION:
                raise ValueError("raw inventory activation generation cannot replace active.json")
            records.append((generation, entry.path, safe_read_bytes(entry.path, root)))

    records.sort(key=lambda item: item[0])
    generations = tuple(item[0] for item in records)
    expected = tuple(
        range(
            _FIRST_APPEND_ONLY_ACTIVATION_GENERATION,
            _FIRST_APPEND_ONLY_ACTIVATION_GENERATION + len(records),
        )
    )
    if generations != expected:
        raise ValueError("raw inventory activation chain has a gap, duplicate, or orphan")
    return tuple(records)


def _load_raw_inventory_activation(
    root: Path,
    base: Path,
) -> _LoadedRawInventoryActivation | None:
    try:
        base_stat = os.lstat(base)
    except FileNotFoundError:
        return None
    if is_reparse_stat(base_stat) or not stat.S_ISDIR(base_stat.st_mode):
        raise ValueError("raw inventory manifest namespace is not a real directory")

    with hold_governed_directory_inventory(
        base,
        root,
        recursive=False,
        hold_regular_files=True,
    ) as base_entries:
        records = _activation_record_payloads(root, base, base_entries)
        active_path = base / "active.json"
        active_payload = safe_read_bytes(active_path, root, required=False)
        if active_payload is None:
            if records:
                raise ValueError("raw inventory activation chain is orphaned from active.json")
            return None

        index = _load_active_index(active_payload)
        vintages, union = _load_inventory_target(
            root,
            base,
            union_inventory_id=index.union_inventory_id,
            union_manifest_sha256=index.union_manifest_sha256,
            vintage_manifests=index.vintage_manifests,
        )
        current = _LoadedRawInventoryActivation(
            generation=1,
            activation_path=active_path,
            activation_sha256=hashlib.sha256(active_payload).hexdigest().upper(),
            activation_mode=index.activation_mode,
            vintage_manifests=index.vintage_manifests,
            vintages=vintages,
            union=union,
        )

        for generation, path, payload in records:
            activation = _load_activation_generation(payload)
            if activation.generation != generation:
                raise ValueError("raw inventory activation filename and generation disagree")
            if activation.previous_activation_sha256 != current.activation_sha256:
                raise ValueError("raw inventory activation hash link has a branch or mismatch")
            if activation.activation_mode != current.activation_mode:
                raise ValueError("raw inventory activation chain changes activation mode")
            _require_strict_reference_extension(
                current.vintage_manifests,
                activation.vintage_manifests,
            )
            vintages, union = _load_inventory_target(
                root,
                base,
                union_inventory_id=activation.union_inventory_id,
                union_manifest_sha256=activation.union_manifest_sha256,
                vintage_manifests=activation.vintage_manifests,
            )
            current = _LoadedRawInventoryActivation(
                generation=generation,
                activation_path=path,
                activation_sha256=hashlib.sha256(payload).hexdigest().upper(),
                activation_mode=activation.activation_mode,
                vintage_manifests=activation.vintage_manifests,
                vintages=vintages,
                union=union,
            )
    return current


def load_versioned_raw_inventory(
    root: Path,
    manifest_path: Path,
) -> tuple[tuple[RawVintageInventoryManifest, ...], RawUnionInventoryManifest] | None:
    """Load only the unique tip of a complete append-only activation chain."""
    resolved_root = Path(os.path.abspath(root))
    base = resolve_project_path(manifest_path, resolved_root)
    if base != resolved_root / _RAW_INVENTORY_PATH:
        raise ValueError("raw inventory loader requires its exact governed manifest destination")
    active = _load_raw_inventory_activation(resolved_root, base)
    if active is None:
        return None
    if active.activation_mode != _required_activation_mode(resolved_root):
        raise ValueError("raw inventory activation mode does not match its isolated root")
    return active.vintages, active.union


def verify_current_raw_inventory(
    root: Path,
    raw_path: Path,
    *,
    manifest_path: Path = Path("data/manifests/raw-inventory"),
    legacy_expected: RecordedRawInventory = ADMITTED_RAW_INVENTORY,
) -> RawInventoryReport | VersionedRawInventoryReport:
    """Use an active versioned union when present, else the fixed admitted baseline."""
    try:
        loaded = load_versioned_raw_inventory(root, manifest_path)
    except (TypeError, ValueError) as exc:
        raise ImmutableWriteError("The active versioned raw-inventory chain is invalid.") from exc
    if loaded is None:
        return verify_raw_inventory(root, raw_path, legacy_expected)
    vintages, union = loaded
    return verify_versioned_raw_inventory(
        root,
        raw_path,
        vintages=vintages,
        union=union,
    )


def build_raw_union_inventory(
    *,
    union_inventory_id: str,
    vintages: tuple[RawVintageInventoryManifest, ...],
) -> RawUnionInventoryManifest:
    """Build the exact path/content union of named immutable vintage manifests."""
    if not vintages:
        raise ValueError("union inventory requires at least one vintage")
    by_inventory_id: dict[str, RawVintageInventoryManifest] = {}
    by_path: dict[str, RawInventoryFileIdentity] = {}
    for vintage in vintages:
        if type(vintage) is not RawVintageInventoryManifest:
            raise ValueError("union vintage manifest type is invalid")
        vintage.__post_init__()
        if vintage.inventory_id in by_inventory_id:
            raise ValueError("union vintage inventory identities are duplicated")
        by_inventory_id[vintage.inventory_id] = vintage
        for entry in vintage.entries:
            previous = by_path.get(entry.relative_path)
            if previous is not None and previous != entry:
                raise ValueError("union vintages disagree about one immutable raw path")
            by_path[entry.relative_path] = entry
    entries = tuple(by_path[path] for path in sorted(by_path))
    references = tuple(
        RawInventoryManifestReference(
            inventory_id=inventory_id,
            manifest_sha256=raw_inventory_manifest_sha256(by_inventory_id[inventory_id]),
        )
        for inventory_id in sorted(by_inventory_id)
    )
    return RawUnionInventoryManifest(
        union_inventory_id=union_inventory_id,
        vintage_manifests=references,
        entries=entries,
        file_count=len(entries),
        byte_total=sum(entry.byte_count for entry in entries),
        aggregate_sha256=_identity_aggregate(entries),
    )


def _snapshot_manifest_findings(
    root: Path,
    raw_relative_path: str,
    vintage: RawVintageInventoryManifest,
) -> tuple[str, ...]:
    """Bind one vintage to its sole deterministic COMPLETE snapshot manifest."""
    digest = hashlib.sha256(vintage.snapshot_id.encode("utf-8")).hexdigest().upper()
    expected_by_kind = {
        "snapshots": (
            "mrie.snapshot_manifest.v1",
            f"{raw_relative_path}/manifests/snapshots/identity-sha256/{digest[:2]}/{digest}.json",
        ),
        "child-snapshots": (
            "mrie.snapshot_manifest.v2",
            f"{raw_relative_path}/manifests/child-snapshots/identity-sha256/"
            f"{digest[:2]}/{digest}.json",
        ),
    }
    snapshot_entries = tuple(
        entry
        for entry in vintage.entries
        if any(
            f"/manifests/{kind}/identity-sha256/" in f"/{entry.relative_path}"
            for kind in expected_by_kind
        )
    )
    label = f"Vintage {vintage.inventory_id}"
    if len(snapshot_entries) != 1:
        return (
            f"{label} must enumerate exactly one snapshot manifest; found {len(snapshot_entries)}.",
        )
    entry = snapshot_entries[0]
    matches = tuple(
        (kind, schema)
        for kind, (schema, expected_path) in expected_by_kind.items()
        if entry.relative_path == expected_path
    )
    if len(matches) != 1:
        return (f"{label} snapshot manifest path does not bind snapshot {vintage.snapshot_id}.",)
    kind, expected_schema = matches[0]
    findings: list[str] = []
    if entry.sha256 != vintage.snapshot_manifest_sha256:
        findings.append(f"{label} snapshot manifest hash does not reconcile.")
    try:
        payload = safe_read_bytes(root / Path(entry.relative_path), root)
        observed_sha256 = hashlib.sha256(payload).hexdigest().upper()
        document = _object(json.loads(payload), label=f"{label} snapshot manifest")
    except (GovernedFileError, OSError, PathContainmentError, ValueError) as exc:
        findings.append(
            f"{label} snapshot manifest cannot be read and decoded: {type(exc).__name__}."
        )
        return tuple(findings)
    if observed_sha256 != entry.sha256 or observed_sha256 != vintage.snapshot_manifest_sha256:
        findings.append(f"{label} snapshot manifest content hash does not reconcile.")
    if document.get("snapshot_id") != vintage.snapshot_id:
        findings.append(f"{label} snapshot manifest content has a different snapshot identity.")
    if document.get("schema_version") != expected_schema:
        findings.append(f"{label} {kind} manifest schema is invalid.")
    if document.get("publication_status") != "COMPLETE":
        findings.append(f"{label} snapshot manifest is not COMPLETE.")
    return tuple(findings)


def verify_versioned_raw_inventory(
    root: Path,
    raw_path: Path,
    *,
    vintages: tuple[RawVintageInventoryManifest, ...],
    union: RawUnionInventoryManifest,
) -> VersionedRawInventoryReport:
    """Verify each named vintage and require its declared union to equal the raw tree."""
    resolved_root = Path(os.path.abspath(root))
    resolved_raw = resolve_project_path(raw_path, resolved_root)
    raw_display = str(resolved_raw)
    raw_relative_path = resolved_raw.relative_to(resolved_root).as_posix()
    entries, inventory_findings = inventory_raw_tree(resolved_root, raw_path)
    findings = list(inventory_findings)
    warnings: tuple[str, ...] = ()
    supplied_vintages: tuple[RawVintageInventoryManifest, ...] = ()
    report_union_inventory_id = "INVALID_UNION_INVENTORY"
    try:
        if type(union) is not RawUnionInventoryManifest:
            raise ValueError("union inventory manifest type is invalid")
        union.__post_init__()
        report_union_inventory_id = union.union_inventory_id
        if not vintages:
            raise ValueError("versioned verification requires at least one vintage")
        supplied: dict[str, RawVintageInventoryManifest] = {}
        for vintage in vintages:
            if type(vintage) is not RawVintageInventoryManifest:
                raise ValueError("vintage inventory manifest type is invalid")
            vintage.__post_init__()
            if vintage.inventory_id in supplied:
                raise ValueError("vintage inventory identities are duplicated")
            supplied[vintage.inventory_id] = vintage
        supplied_vintages = tuple(supplied[inventory_id] for inventory_id in sorted(supplied))
        observed_references = tuple(
            RawInventoryManifestReference(
                inventory_id=inventory_id,
                manifest_sha256=raw_inventory_manifest_sha256(supplied[inventory_id]),
            )
            for inventory_id in sorted(supplied)
        )
        if observed_references != union.vintage_manifests:
            findings.append("Union vintage manifest references do not reconcile.")

        rebuilt = build_raw_union_inventory(
            union_inventory_id=union.union_inventory_id,
            vintages=supplied_vintages,
        )
        if rebuilt != union:
            findings.append("Union inventory does not equal its supplied vintage manifests.")

        actual = raw_inventory_file_identities(entries)
        actual_by_path = {entry.relative_path: entry for entry in actual}
        for vintage in supplied.values():
            findings.extend(
                _snapshot_manifest_findings(
                    resolved_root,
                    raw_relative_path,
                    vintage,
                )
            )
            for expected_entry in vintage.entries:
                observed = actual_by_path.get(expected_entry.relative_path)
                if observed is None:
                    findings.append(
                        f"Vintage {vintage.inventory_id} file is missing: "
                        f"{expected_entry.relative_path}."
                    )
                elif observed != expected_entry:
                    findings.append(
                        f"Vintage {vintage.inventory_id} file identity changed: "
                        f"{expected_entry.relative_path}."
                    )
        if actual != union.entries:
            expected_paths = {entry.relative_path for entry in union.entries}
            actual_paths = {entry.relative_path for entry in actual}
            for path in sorted(actual_paths - expected_paths):
                findings.append(f"Unmanifested raw file refused: {path}.")
            for path in sorted(expected_paths - actual_paths):
                findings.append(f"Union-manifested raw file is missing: {path}.")
            common = expected_paths & actual_paths
            for path in sorted(common):
                if actual_by_path[path] != next(
                    entry for entry in union.entries if entry.relative_path == path
                ):
                    findings.append(f"Union-manifested raw file identity changed: {path}.")
    except ValueError as exc:
        findings.append(f"Versioned inventory manifest is invalid: {exc}")

    link_findings, warnings = _versioned_link_count_disposition(entries, supplied_vintages)
    findings.extend(link_findings)

    byte_total = sum(entry.byte_count for entry in entries)
    aggregate = aggregate_digest(entries) if entries else None
    if findings:
        status = "FAIL"
    elif warnings:
        status = "WARN"
    else:
        status = "PASS"
    return VersionedRawInventoryReport(
        root=str(resolved_root),
        raw_path=raw_display,
        status=status,
        union_inventory_id=report_union_inventory_id,
        file_count=len(entries),
        byte_total=byte_total,
        aggregate_sha256=aggregate,
        findings=tuple(dict.fromkeys(findings)),
        warnings=warnings,
        entries=entries,
    )


def verify_raw_inventory(
    root: Path,
    raw_path: Path,
    expected: RecordedRawInventory = ADMITTED_RAW_INVENTORY,
) -> RawInventoryReport:
    """Reconcile the raw tree against its recorded identities."""
    entries, findings_list = inventory_raw_tree(root, raw_path)
    findings = list(findings_list)
    resolved_root = Path(os.path.abspath(root))
    raw_display = str(resolve_project_path(raw_path, resolved_root))
    if not entries and not findings:
        return RawInventoryReport(
            str(resolved_root),
            raw_display,
            "ABSENT",
            AGGREGATE_RULE,
            0,
            0,
            None,
            expected,
            (),
            (),
            (),
        )
    byte_total = sum(entry.byte_count for entry in entries)
    aggregate = aggregate_digest(entries)
    if len(entries) != expected.file_count:
        findings.append(f"File count is {len(entries)}; recorded {expected.file_count}.")
    if byte_total != expected.byte_total:
        findings.append(f"Byte total is {byte_total}; recorded {expected.byte_total}.")
    if aggregate != expected.aggregate_sha256:
        findings.append(f"Aggregate digest is {aggregate}; recorded {expected.aggregate_sha256}.")
    snapshot_entries = [
        entry
        for entry in entries
        if entry.sha256 == expected.snapshot_manifest_sha256
        and "/manifests/snapshots/" in f"/{entry.relative_path}"
    ]
    if not snapshot_entries:
        findings.append(
            "The recorded snapshot manifest "
            f"{expected.snapshot_manifest_sha256} is not present under manifests/snapshots."
        )
    marker_entries = [
        entry
        for entry in entries
        if entry.relative_path.rsplit("/", 1)[-1] == expected.attempt_marker_name
    ]
    if not marker_entries:
        findings.append(f"The one-shot marker {expected.attempt_marker_name} is missing.")
    elif marker_entries[0].sha256 != expected.attempt_marker_sha256:
        findings.append(
            f"The one-shot marker hash is {marker_entries[0].sha256}; "
            f"recorded {expected.attempt_marker_sha256}."
        )
    warnings = tuple(
        f"Link count {entry.link_count} for {entry.relative_path}"
        for entry in entries
        if entry.link_count != 1
    )
    if findings:
        status = "FAIL"
    elif warnings:
        status = "WARN"
    else:
        status = "PASS"
    return RawInventoryReport(
        str(resolved_root),
        raw_display,
        status,
        AGGREGATE_RULE,
        len(entries),
        byte_total,
        aggregate,
        expected,
        tuple(findings),
        warnings,
        entries,
    )


def render_verification(report: RawInventoryReport | VersionedRawInventoryReport) -> str:
    """Render a concise human-readable verification summary."""
    if isinstance(report, VersionedRawInventoryReport):
        lines = [
            f"MRIE evidence verify: {report.status}",
            f"Raw path: {report.raw_path}",
            f"Active union inventory: {report.union_inventory_id}",
            f"Files: {report.file_count}",
            f"Bytes: {report.byte_total}",
            f"Aggregate ({AGGREGATE_RULE}): {report.aggregate_sha256 or 'n/a'}",
        ]
    else:
        lines = [
            f"MRIE evidence verify: {report.status}",
            f"Raw path: {report.raw_path}",
            f"Files: {report.file_count} (recorded {report.expected.file_count})",
            f"Bytes: {report.byte_total} (recorded {report.expected.byte_total})",
            f"Aggregate ({report.aggregate_rule}): {report.aggregate_sha256 or 'n/a'}"
            f" (recorded {report.expected.aggregate_sha256})",
        ]
    lines.extend(f"[FINDING] {finding}" for finding in report.findings)
    lines.extend(f"[WARN] {warning}" for warning in report.warnings)
    return "\n".join(lines)
