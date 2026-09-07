"""Fail-closed loading of the admitted raw snapshot's manifest graph and payloads."""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import cast

from pydantic import BaseModel, ValidationError

from mrie.errors import (
    GovernedFileError,
    MrieError,
    PathContainmentError,
    SilverEvidenceError,
)
from mrie.paths import resolve_project_path, safe_read_bytes, validate_project_root
from mrie.sources.calendar import TradingCalendarError, XNYSSession, validate_complete_xnys_history
from mrie.sources.manifests import (
    ChildSnapshotManifest,
    ManifestKind,
    ManifestModel,
    QualityManifest,
    SnapshotManifest,
    SnapshotPartition,
    YFinanceRequestManifest,
    canonical_manifest_bytes,
)
from mrie.sources.models import HistoryRequest, ParsedHistory, SourceManifest
from mrie.sources.universe import CORE_UNIVERSE_SYMBOLS
from mrie.sources.verification import (
    RawVintageInventoryManifest,
    load_versioned_raw_inventory,
    verify_versioned_raw_inventory,
)
from mrie.sources.yahoo_chart import YahooChartValidationError, parse_yahoo_chart_v8

type RawSnapshotManifest = SnapshotManifest | ChildSnapshotManifest


@dataclass(frozen=True, slots=True)
class RawInstrumentEvidence:
    """One instrument's verified raw payload with its request and source manifests."""

    symbol: str
    request: HistoryRequest
    request_manifest: YFinanceRequestManifest
    source_manifest: SourceManifest
    partition: SnapshotPartition
    parsed: ParsedHistory


@dataclass(frozen=True, slots=True)
class RawSnapshotEvidence:
    """The admitted raw snapshot, fully re-verified by hash and re-parsed."""

    snapshot_id: str
    manifest: RawSnapshotManifest
    manifest_sha256: str
    manifest_path: str
    quality: QualityManifest
    instruments: tuple[RawInstrumentEvidence, ...]
    session_dates: tuple[date, ...]
    sessions: tuple[XNYSSession, ...]


def manifest_identity_path(raw_path: Path, kind: str, identity: str) -> Path:
    """Return the generated identity-addressed path of one raw manifest."""
    digest = hashlib.sha256(identity.encode("utf-8")).hexdigest().upper()
    return raw_path / "manifests" / kind / "identity-sha256" / digest[:2] / f"{digest}.json"


def _load_manifest[M: BaseModel](
    root: Path,
    raw_path: Path,
    kind: str,
    identity: str,
    model_class: type[M],
    identity_of: Callable[[M], str],
) -> tuple[M, bytes]:
    path = manifest_identity_path(raw_path, kind, identity)
    try:
        payload = safe_read_bytes(path, root)
    except (GovernedFileError, OSError, PathContainmentError) as exc:
        raise SilverEvidenceError(
            f"The raw {kind} manifest for {identity} could not be read safely."
        ) from exc
    try:
        parsed = model_class.model_validate_json(payload, strict=False)
    except (ValidationError, ValueError) as exc:
        raise SilverEvidenceError(f"The raw {kind} manifest for {identity} is invalid.") from exc
    if identity_of(parsed) != identity:
        raise SilverEvidenceError(f"The raw {kind} manifest for {identity} has a foreign identity.")
    try:
        canonical = canonical_manifest_bytes(_as_manifest_model(parsed))
    except MrieError as exc:
        raise SilverEvidenceError(
            f"The raw {kind} manifest for {identity} failed revalidation."
        ) from exc
    if canonical != payload:
        raise SilverEvidenceError(f"The raw {kind} manifest for {identity} is not canonical.")
    return parsed, payload


def _as_manifest_model(parsed: BaseModel) -> ManifestModel:
    if isinstance(
        parsed,
        SnapshotManifest
        | ChildSnapshotManifest
        | QualityManifest
        | SourceManifest
        | YFinanceRequestManifest,
    ):
        return parsed
    raise SilverEvidenceError("Unsupported raw manifest type.")


def _load_snapshot_manifest(
    root: Path,
    raw_path: Path,
    snapshot_id: str,
    *,
    lineage_ids: frozenset[str] = frozenset(),
) -> tuple[RawSnapshotManifest, bytes, str, tuple[tuple[str, str], ...]]:
    """Load one snapshot and recursively hash-verify its identity-linked lineage.

    The original initial-snapshot namespace remains unchanged. A later child is
    stored in its separate namespace. Each identity is looked up in both namespaces;
    ambiguity is rejected rather than resolved by namespace or path order.
    """
    if snapshot_id in lineage_ids:
        raise SilverEvidenceError("Raw snapshot lineage contains a cycle.")
    candidates: list[tuple[str, type[SnapshotManifest] | type[ChildSnapshotManifest], bytes]] = []
    for kind, model_class in (
        (ManifestKind.SNAPSHOT, SnapshotManifest),
        (ManifestKind.CHILD_SNAPSHOT, ChildSnapshotManifest),
    ):
        path = manifest_identity_path(raw_path, kind, snapshot_id)
        try:
            payload = safe_read_bytes(path, root, required=False)
        except (GovernedFileError, OSError, PathContainmentError) as exc:
            raise SilverEvidenceError(
                f"The raw {kind} manifest for {snapshot_id} could not be read safely."
            ) from exc
        if payload is not None:
            candidates.append((kind, model_class, payload))

    if not candidates:
        raise SilverEvidenceError(
            f"The raw snapshot manifest for {snapshot_id} could not be read safely."
        )
    if len(candidates) != 1:
        raise SilverEvidenceError(
            f"Raw snapshot {snapshot_id} is ambiguous across snapshot namespaces."
        )

    kind, model_class, payload = candidates[0]
    try:
        parsed = model_class.model_validate_json(payload, strict=False)
    except (ValidationError, ValueError) as exc:
        raise SilverEvidenceError(f"The raw {kind} manifest for {snapshot_id} is invalid.") from exc
    if parsed.snapshot_id != snapshot_id:
        raise SilverEvidenceError(
            f"The raw {kind} manifest for {snapshot_id} has a foreign identity."
        )
    try:
        canonical = canonical_manifest_bytes(parsed)
    except MrieError as exc:
        raise SilverEvidenceError(
            f"The raw {kind} manifest for {snapshot_id} failed revalidation."
        ) from exc
    if canonical != payload:
        raise SilverEvidenceError(f"The raw {kind} manifest for {snapshot_id} is not canonical.")

    digest = hashlib.sha256(payload).hexdigest().upper()
    if type(parsed) is ChildSnapshotManifest:
        parent, parent_payload, _parent_kind, parent_lineage = _load_snapshot_manifest(
            root,
            raw_path,
            parsed.parent_snapshot_id,
            lineage_ids=lineage_ids | {snapshot_id},
        )
        if parent.publication_status != "COMPLETE" or (
            hashlib.sha256(parent_payload).hexdigest().upper()
            != parsed.parent_snapshot_manifest_sha256
        ):
            raise SilverEvidenceError(
                f"Raw child snapshot {snapshot_id} does not reconcile to its complete parent."
            )
        lineage = ((snapshot_id, digest), *parent_lineage)
    else:
        if parsed.parent_snapshot_id is not None:
            raise SilverEvidenceError(
                f"Raw snapshot lineage for {snapshot_id} does not terminate at an initial root."
            )
        lineage = ((snapshot_id, digest),)
    return parsed, payload, kind, lineage


def _verify_active_snapshot_lineage(
    root: Path,
    raw_path: Path,
    vintages: tuple[RawVintageInventoryManifest, ...],
    *,
    target_snapshot_id: str,
    target_snapshot_sha256: str,
) -> None:
    """Prove the active vintages form one gap-free, branch-free snapshot chain."""
    nodes: dict[str, tuple[RawSnapshotManifest, str]] = {}
    for vintage in vintages:
        manifest, payload, _kind, _lineage = _load_snapshot_manifest(
            root,
            raw_path,
            vintage.snapshot_id,
        )
        digest = hashlib.sha256(payload).hexdigest().upper()
        if vintage.snapshot_id in nodes or digest != vintage.snapshot_manifest_sha256:
            raise SilverEvidenceError(
                "Active raw inventory repeats or rebinds a snapshot identity."
            )
        nodes[vintage.snapshot_id] = (manifest, digest)

    target = nodes.get(target_snapshot_id)
    if target is None or target[1] != target_snapshot_sha256:
        raise SilverEvidenceError(
            f"Raw child snapshot {target_snapshot_id} is not hash-bound by the active inventory."
        )

    roots: list[str] = []
    child_by_parent: dict[str, str] = {}
    for snapshot_id, (manifest, _digest) in nodes.items():
        if type(manifest) is SnapshotManifest:
            if manifest.parent_snapshot_id is not None:
                raise SilverEvidenceError("Active raw snapshot lineage has a non-root v1 snapshot.")
            roots.append(snapshot_id)
            continue
        child_manifest = cast(ChildSnapshotManifest, manifest)
        parent = nodes.get(child_manifest.parent_snapshot_id)
        if parent is None or parent[1] != child_manifest.parent_snapshot_manifest_sha256:
            raise SilverEvidenceError("Active raw snapshot lineage contains a gap or wrong hash.")
        if child_manifest.parent_snapshot_id in child_by_parent:
            raise SilverEvidenceError("Active raw snapshot lineage contains a branch.")
        child_by_parent[child_manifest.parent_snapshot_id] = snapshot_id

    if len(roots) != 1:
        raise SilverEvidenceError("Active raw snapshot lineage has no unique initial root.")
    visited: set[str] = set()
    current: str | None = roots[0]
    while current is not None:
        if current in visited:
            raise SilverEvidenceError("Active raw snapshot lineage contains a cycle.")
        visited.add(current)
        current = child_by_parent.get(current)
    if visited != set(nodes):
        raise SilverEvidenceError("Active raw snapshot lineage contains a gap or orphan.")


def _payload_path(raw_path: Path, partition: SnapshotPartition, root: Path) -> Path:
    expected = raw_path / "responses" / "sha256" / partition.sha256[:2] / f"{partition.sha256}.json"
    try:
        resolved = resolve_project_path(partition.path, root, require_exists=True)
    except MrieError as exc:
        raise SilverEvidenceError(
            f"Raw partition {partition.sha256[:12]} is outside the governed raw path."
        ) from exc
    if resolved != expected:
        raise SilverEvidenceError(
            f"Raw partition {partition.sha256[:12]} is not at its content-addressed path."
        )
    return resolved


def _load_instrument(
    root: Path,
    raw_path: Path,
    manifest: RawSnapshotManifest,
    partitions_by_sha256: dict[str, SnapshotPartition],
    source_manifest_id: str,
) -> RawInstrumentEvidence:
    source, _ = _load_manifest(
        root,
        raw_path,
        ManifestKind.SOURCE,
        source_manifest_id,
        SourceManifest,
        lambda model: model.source_manifest_id,
    )
    if source.status != "COMPLETE" or source.run_id != manifest.run_id:
        raise SilverEvidenceError(f"Source manifest {source_manifest_id} is not a complete member.")
    if source.request_or_document_identity is None:
        raise SilverEvidenceError(f"Source manifest {source_manifest_id} names no request.")
    request_manifest, _ = _load_manifest(
        root,
        raw_path,
        ManifestKind.REQUEST,
        source.request_or_document_identity,
        YFinanceRequestManifest,
        lambda model: model.request_manifest_id,
    )
    if request_manifest.run_id != manifest.run_id:
        raise SilverEvidenceError(
            f"Request manifest {request_manifest.request_manifest_id} belongs to another run."
        )
    partition = partitions_by_sha256.get(source.content_sha256)
    if partition is None:
        raise SilverEvidenceError(
            f"Source manifest {source_manifest_id} names a payload outside the snapshot."
        )
    payload_path = _payload_path(raw_path, partition, root)
    try:
        payload = safe_read_bytes(payload_path, root)
    except (GovernedFileError, OSError, PathContainmentError) as exc:
        raise SilverEvidenceError(
            f"Raw payload {partition.sha256[:12]} could not be read safely."
        ) from exc
    digest = hashlib.sha256(payload).hexdigest().upper()
    if (
        digest != partition.sha256
        or len(payload) != partition.byte_count
        or len(payload) != source.byte_count
    ):
        raise SilverEvidenceError(f"Raw payload {partition.sha256[:12]} does not match its record.")
    request = HistoryRequest(
        symbol=request_manifest.symbol,
        start=request_manifest.start,
        end=request_manifest.end,
    )
    try:
        parsed = parse_yahoo_chart_v8(payload, request)
    except YahooChartValidationError as exc:
        raise SilverEvidenceError(
            f"Raw payload {partition.sha256[:12]} failed chart-v8 parsing: {exc}"
        ) from exc
    if len(parsed.records) != partition.record_count or (
        source.record_count is not None and len(parsed.records) != source.record_count
    ):
        raise SilverEvidenceError(
            f"Raw payload {partition.sha256[:12]} record count disagrees with its manifests."
        )
    return RawInstrumentEvidence(
        symbol=request.symbol,
        request=request,
        request_manifest=request_manifest,
        source_manifest=source,
        partition=partition,
        parsed=parsed,
    )


def load_raw_snapshot(root: Path, raw_path: Path, snapshot_id: str) -> RawSnapshotEvidence:
    """Load, hash-verify, and parse every member of one complete raw snapshot."""
    try:
        validated_root = validate_project_root(root)
        resolved_raw = resolve_project_path(raw_path, validated_root, require_exists=True)
    except MrieError as exc:
        raise SilverEvidenceError("The governed raw path is unavailable.") from exc
    manifest, manifest_bytes, manifest_kind, _manifest_lineage = _load_snapshot_manifest(
        validated_root, resolved_raw, snapshot_id
    )
    manifest_sha256 = hashlib.sha256(manifest_bytes).hexdigest().upper()
    if type(manifest) is ChildSnapshotManifest:
        try:
            active = load_versioned_raw_inventory(
                validated_root,
                Path("data/manifests/raw-inventory"),
            )
        except (GovernedFileError, OSError, PathContainmentError, ValueError) as exc:
            raise SilverEvidenceError(
                f"Raw child snapshot {snapshot_id} has no valid active inventory."
            ) from exc
        if active is None:
            raise SilverEvidenceError(
                f"Raw child snapshot {snapshot_id} is not discoverable without an active inventory."
            )
        vintages, union = active
        _verify_active_snapshot_lineage(
            validated_root,
            resolved_raw,
            vintages,
            target_snapshot_id=snapshot_id,
            target_snapshot_sha256=manifest_sha256,
        )
        active_report = verify_versioned_raw_inventory(
            validated_root,
            resolved_raw,
            vintages=vintages,
            union=union,
        )
        if active_report.status not in {"PASS", "WARN"}:
            raise SilverEvidenceError(
                f"Raw child snapshot {snapshot_id} active inventory does not verify."
            )
    if manifest.publication_status != "COMPLETE" or manifest.quality_manifest_id is None:
        raise SilverEvidenceError(f"Raw snapshot {snapshot_id} is not a complete publication.")
    if manifest.quality_state == "FAIL":
        raise SilverEvidenceError(f"Raw snapshot {snapshot_id} carries a failed quality state.")
    quality, _ = _load_manifest(
        validated_root,
        resolved_raw,
        ManifestKind.QUALITY,
        manifest.quality_manifest_id,
        QualityManifest,
        lambda model: model.quality_manifest_id,
    )
    if quality.snapshot_id != snapshot_id or quality.final_state != manifest.quality_state:
        raise SilverEvidenceError(f"Raw quality manifest does not bind snapshot {snapshot_id}.")
    partitions_by_sha256 = {partition.sha256: partition for partition in manifest.partitions}
    if len(partitions_by_sha256) != len(manifest.partitions):
        raise SilverEvidenceError(f"Raw snapshot {snapshot_id} repeats a partition identity.")

    instruments = [
        _load_instrument(validated_root, resolved_raw, manifest, partitions_by_sha256, source_id)
        for source_id in manifest.source_manifest_ids
    ]
    if not instruments:
        raise SilverEvidenceError(f"Raw snapshot {snapshot_id} has no instruments.")
    symbols = [instrument.symbol for instrument in instruments]
    if len(symbols) != len(set(symbols)):
        raise SilverEvidenceError(f"Raw snapshot {snapshot_id} repeats an instrument.")
    if manifest_kind == ManifestKind.CHILD_SNAPSHOT and tuple(symbols) != CORE_UNIVERSE_SYMBOLS:
        raise SilverEvidenceError(
            f"Raw child snapshot {snapshot_id} is not the exact ordered core-19 universe."
        )
    unknown_symbols = sorted(set(symbols).difference(CORE_UNIVERSE_SYMBOLS))
    if unknown_symbols:
        raise SilverEvidenceError(f"Raw snapshot {snapshot_id} contains an unknown instrument.")
    used_partitions = {instrument.partition.sha256 for instrument in instruments}
    if used_partitions != set(partitions_by_sha256):
        raise SilverEvidenceError(f"Raw snapshot {snapshot_id} has an unreferenced partition.")
    order = {symbol: index for index, symbol in enumerate(CORE_UNIVERSE_SYMBOLS)}
    instruments.sort(key=lambda instrument: order[instrument.symbol])

    session_dates = tuple(record.session_date for record in instruments[0].parsed.records)
    for instrument in instruments[1:]:
        if tuple(record.session_date for record in instrument.parsed.records) != session_dates:
            raise SilverEvidenceError(
                f"Instrument {instrument.symbol} sessions are not aligned with the snapshot."
            )
    try:
        sessions = validate_complete_xnys_history(
            session_dates,
            start=session_dates[0],
            end=session_dates[-1],
            minimum_sessions=1,
        )
    except TradingCalendarError as exc:
        raise SilverEvidenceError(f"Raw sessions are not a complete XNYS window: {exc}") from exc
    for instrument in instruments:
        partition = instrument.partition
        if (
            partition.min_event_time != sessions[0].close_time
            or partition.max_event_time != sessions[-1].close_time
        ):
            raise SilverEvidenceError(
                f"Instrument {instrument.symbol} event-time range disagrees with the calendar."
            )
    return RawSnapshotEvidence(
        snapshot_id=snapshot_id,
        manifest=manifest,
        manifest_sha256=manifest_sha256,
        manifest_path=manifest_identity_path(resolved_raw, manifest_kind, snapshot_id)
        .relative_to(validated_root)
        .as_posix(),
        quality=quality,
        instruments=tuple(instruments),
        session_dates=session_dates,
        sessions=sessions,
    )
