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
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Final

from mrie.paths import inspect_existing_components, is_reparse_stat, resolve_project_path

AGGREGATE_RULE: Final[str] = "path-sorted-upper"
_CHUNK_BYTES: Final[int] = 1 << 20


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


def render_verification(report: RawInventoryReport) -> str:
    """Render a concise human-readable verification summary."""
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
