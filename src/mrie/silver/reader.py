"""Fail-closed loading of the admitted raw snapshot's manifest graph and payloads."""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from pathlib import Path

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
from mrie.sources.yahoo_chart import YahooChartValidationError, parse_yahoo_chart_v8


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
    manifest: SnapshotManifest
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
        parsed, SnapshotManifest | QualityManifest | SourceManifest | YFinanceRequestManifest
    ):
        return parsed
    raise SilverEvidenceError("Unsupported raw manifest type.")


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
    manifest: SnapshotManifest,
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
    manifest, manifest_bytes = _load_manifest(
        validated_root,
        resolved_raw,
        ManifestKind.SNAPSHOT,
        snapshot_id,
        SnapshotManifest,
        lambda model: model.snapshot_id,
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
    symbols = [instrument.symbol for instrument in instruments]
    if len(symbols) != len(set(symbols)):
        raise SilverEvidenceError(f"Raw snapshot {snapshot_id} repeats an instrument.")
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
        manifest_sha256=hashlib.sha256(manifest_bytes).hexdigest().upper(),
        manifest_path=manifest_identity_path(resolved_raw, ManifestKind.SNAPSHOT, snapshot_id)
        .relative_to(validated_root)
        .as_posix(),
        quality=quality,
        instruments=tuple(instruments),
        session_dates=session_dates,
        sessions=sessions,
    )
