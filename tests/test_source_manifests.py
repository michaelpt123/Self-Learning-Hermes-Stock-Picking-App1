"""Typed Checkpoint 3B manifest and immutable-publication tests."""

from __future__ import annotations

import hashlib
import json
import os
import stat as stat_module
from collections.abc import Callable, Collection, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, timedelta, timezone
from pathlib import Path
from typing import cast

import pytest
from pydantic import ValidationError

import mrie.paths as path_module
import mrie.sources.manifests as manifest_module
import mrie.sources.storage as storage_module
from mrie.errors import GovernedFileError, GovernedHandleReleaseError, ImmutableWriteError
from mrie.paths import GovernedDirectoryEntry
from mrie.sources.manifests import (
    DispositionCounts,
    ImmutableManifestStore,
    ManifestKind,
    PublishedManifest,
    QualityException,
    QualityFlagCount,
    QualityManifest,
    QualityMetric,
    QualityRuleDetails,
    QualityRuleResult,
    QualityScope,
    RunManifest,
    RunValidationSummary,
    SnapshotManifest,
    SnapshotPartition,
    YFinanceRequestManifest,
    canonical_manifest_bytes,
    run_manifest_identity,
)
from mrie.sources.models import SourceManifest, SourceManifestStatus
from mrie.sources.storage import ImmutableIdentityStore, ImmutablePayloadStore, StoredPayload
from mrie.sources.universe import CORE_UNIVERSE_SYMBOLS, CORE_UNIVERSE_VERSION_ID
from tests.support import create_governed_root

ROOT = Path(__file__).resolve().parents[1]
RUN_ID = "run-20260830"
SNAPSHOT_ID = "snapshot-20260830"
STARTED = datetime(2026, 8, 30, 1, 0, tzinfo=UTC)
CUTOFF = datetime(2026, 8, 28, 20, 0, tzinfo=UTC)
RETRIEVED = datetime(2026, 8, 30, 1, 30, tzinfo=UTC)
FINALIZED = datetime(2026, 8, 30, 2, 0, tzinfo=UTC)
SESSIONS = (date(2026, 8, 27), date(2026, 8, 28))


def _request_manifest(
    symbol: str = "SPY",
    *,
    run_id: str = RUN_ID,
) -> YFinanceRequestManifest:
    return YFinanceRequestManifest(
        request_manifest_id=f"request-{run_id}-{symbol.casefold()}",
        run_id=run_id,
        symbol=symbol,
        start=SESSIONS[0],
        end=date(2026, 8, 29),
        read_timeout_seconds=10.0,
        max_response_bytes=25_000_000,
        max_attempts=3,
        max_requests_per_minute=6,
        safe_request_identity=(f"https://query2.finance.yahoo.com/v8/finance/chart/{symbol}"),
        requested_at=STARTED,
        created_at=STARTED,
    )


def _source_manifest(
    stored: StoredPayload,
    *,
    symbol: str,
    request_manifest_id: str,
    attempt_number: int = 1,
    status: SourceManifestStatus = SourceManifestStatus.COMPLETE,
    run_id: str = RUN_ID,
) -> SourceManifest:
    complete = status is SourceManifestStatus.COMPLETE
    retrieval_time = RETRIEVED - timedelta(minutes=0 if complete else 1)
    return SourceManifest(
        source_manifest_id=(
            f"source-{run_id}-{symbol.casefold()}-attempt-{attempt_number}-"
            f"{status.value.casefold()}"
        ),
        source_name="Yahoo Finance via yfinance",
        source_version="1.7.0",
        source_type="VENDOR",
        request_or_document_identity=request_manifest_id,
        retrieval_started_at=retrieval_time - timedelta(seconds=1),
        retrieval_time=retrieval_time,
        coverage_start=(datetime(2026, 8, 27, 20, 0, tzinfo=UTC) if complete else None),
        coverage_end=CUTOFF if complete else None,
        publication_time=None,
        content_sha256=stored.content_sha256,
        byte_count=stored.byte_count,
        record_count=len(SESSIONS) if complete else None,
        source_schema_version=(
            "mrie.yfinance_payload.v1" if complete else "yahoo.finance.http_response.raw"
        ),
        schema_mapping_version="mrie.yfinance.v1",
        licensing_status="UNKNOWN",
        licensing_notes="ADR 0008 risk exception; no credential.",
        retention_constraints=("UNRESOLVED_RIGHTS",),
        run_id=run_id,
        status=status,
        created_at=retrieval_time,
    )


def _quality_manifest(
    *,
    quality_manifest_id: str = f"quality-{RUN_ID}",
    snapshot_id: str = SNAPSHOT_ID,
    run_id: str = RUN_ID,
    instruments: tuple[str, ...] = CORE_UNIVERSE_SYMBOLS,
    expected_record_count: int | None = None,
) -> QualityManifest:
    records = len(instruments) * len(SESSIONS)
    return QualityManifest(
        quality_manifest_id=quality_manifest_id,
        run_id=run_id,
        snapshot_id=snapshot_id,
        evaluated_at=FINALIZED,
        data_cutoff_at=CUTOFF,
        scope=QualityScope(
            dataset="yahoo_core19_raw_backfill",
            fields=("price.close", "volume.shares"),
            instruments=instruments,
            session_dates=SESSIONS,
        ),
        expected_record_count=(records if expected_record_count is None else expected_record_count),
        observed_record_count=records,
        disposition_counts=DispositionCounts.model_validate(
            {
                "ACCEPT": 0,
                "ACCEPT_WITH_WARNING": records,
                "QUARANTINE": 0,
                "REJECT": 0,
            },
            strict=True,
        ),
        flag_counts=(
            QualityFlagCount(code="AVAILABILITY_INFERRED", count=records),
            QualityFlagCount(code="REVISION_UNKNOWN", count=records),
        ),
        rule_results=(
            QualityRuleResult(
                rule_id="rule-availability",
                status="WARN",
                affected_count=records,
                details=QualityRuleDetails(
                    summary="Exact provider vintages are unavailable.",
                    affected_symbols=instruments,
                    metrics=(QualityMetric(name="observed_records", value=records),),
                ),
            ),
        ),
        thresholds_fingerprint="thresholds-raw-v1",
        exceptions=(),
        final_state="WARN",
    )


def _run_manifest(
    *,
    snapshot_id: str = SNAPSHOT_ID,
    run_id: str = RUN_ID,
    source_ids: tuple[str, ...] = (
        "source-run-20260830-spy-attempt-1-complete",
        "source-run-20260830-xlk-attempt-1-complete",
    ),
) -> RunManifest:
    return RunManifest(
        run_id=run_id,
        started_at=STARTED,
        completed_at=FINALIZED,
        data_cutoff_at=CUTOFF,
        decision_eligible_at=FINALIZED,
        code_identity="0123456789abcdef",
        configuration_fingerprint="config-fingerprint",
        dependency_lock_sha256="A" * 64,
        warehouse_schema_version=1,
        command_identity="mrie source acquire-core --execute-live",
        deterministic_seed=None,
        input_source_manifest_ids=source_ids,
        output_snapshot_id=snapshot_id,
        status="COMPLETE",
        validation_summary=RunValidationSummary(
            expected_instrument_count=len(source_ids),
            complete_source_manifest_count=len(source_ids),
            partial_source_manifest_count=0,
            failed_source_manifest_count=0,
            invalid_source_manifest_count=0,
            warning_count=2,
        ),
        created_at=FINALIZED,
    )


def _started_run_manifest(*, run_id: str = RUN_ID) -> RunManifest:
    return RunManifest(
        run_id=run_id,
        started_at=STARTED,
        data_cutoff_at=CUTOFF,
        code_identity="0123456789abcdef",
        configuration_fingerprint="config-fingerprint",
        dependency_lock_sha256="A" * 64,
        warehouse_schema_version=1,
        command_identity="mrie source acquire-core --execute-live",
        input_source_manifest_ids=(),
        status="STARTED",
        validation_summary=RunValidationSummary(
            expected_instrument_count=len(CORE_UNIVERSE_SYMBOLS),
            complete_source_manifest_count=0,
            partial_source_manifest_count=0,
            failed_source_manifest_count=0,
            invalid_source_manifest_count=0,
            warning_count=0,
        ),
        created_at=STARTED,
    )


def _partition(stored: StoredPayload, root: Path) -> SnapshotPartition:
    return SnapshotPartition(
        path=stored.path.relative_to(root).as_posix(),
        sha256=stored.content_sha256,
        byte_count=stored.byte_count,
        record_count=len(SESSIONS),
        schema_version="mrie.yfinance_payload.v1",
        min_event_time=datetime(2026, 8, 27, 20, 0, tzinfo=UTC),
        max_event_time=CUTOFF,
        min_availability_time=RETRIEVED,
        max_availability_time=RETRIEVED,
    )


def _snapshot_manifest(
    partitions: tuple[SnapshotPartition, ...],
    *,
    snapshot_id: str = SNAPSHOT_ID,
    run_id: str = RUN_ID,
    source_ids: tuple[str, ...] | None = None,
    quality_manifest_id: str = f"quality-{RUN_ID}",
) -> SnapshotManifest:
    resolved_source_ids = source_ids or tuple(
        f"source-{run_id}-{symbol.casefold()}-attempt-1-complete"
        for symbol in CORE_UNIVERSE_SYMBOLS
    )
    return SnapshotManifest(
        snapshot_id=snapshot_id,
        parent_snapshot_id=None,
        run_id=run_id,
        code_identity="0123456789abcdef",
        configuration_fingerprint="config-fingerprint",
        data_cutoff_at=CUTOFF,
        decision_eligible_at=FINALIZED,
        universe_version_id=CORE_UNIVERSE_VERSION_ID,
        source_manifest_ids=resolved_source_ids,
        partitions=partitions,
        quality_manifest_id=quality_manifest_id,
        quality_state="WARN",
        publication_status="COMPLETE",
        created_at=FINALIZED,
    )


@dataclass(frozen=True, slots=True)
class _PublishedGraph:
    root: Path
    raw_store: ImmutablePayloadStore
    manifest_store: ImmutableManifestStore
    request_manifests: tuple[PublishedManifest, ...]
    source_manifests: tuple[PublishedManifest, ...]
    run_manifest: PublishedManifest
    quality_manifest: PublishedManifest
    received_payloads: tuple[StoredPayload, ...]
    selected_partitions: tuple[StoredPayload, ...]
    snapshot: SnapshotManifest


def _build_complete_graph(tmp_path: Path, *, retry_first: bool = True) -> _PublishedGraph:
    root = create_governed_root(tmp_path / "project")
    raw_store = ImmutablePayloadStore(root, root / "data/raw/yahoo/responses")
    manifest_store = ImmutableManifestStore(root, root / "data/raw/yahoo/manifests")
    request_publications: list[PublishedManifest] = []
    source_publications: list[PublishedManifest] = []
    received: list[StoredPayload] = []
    selected: list[StoredPayload] = []
    partitions: list[SnapshotPartition] = []
    source_ids: list[str] = []

    for index, symbol in enumerate(CORE_UNIVERSE_SYMBOLS):
        request = _request_manifest(symbol)
        request_publication = manifest_store.publish(request)
        request_publications.append(request_publication)
        final_attempt = 2 if retry_first and index == 0 else 1
        if final_attempt == 2:
            retry_payload = raw_store.write(
                json.dumps({"attempt": 1, "error": "schema", "symbol": symbol}).encode()
            )
            received.append(retry_payload)
            source_publications.append(
                manifest_store.publish(
                    _source_manifest(
                        retry_payload,
                        symbol=symbol,
                        request_manifest_id=request.request_manifest_id,
                        attempt_number=1,
                        status=SourceManifestStatus.INVALID,
                    )
                )
            )
        final_payload = raw_store.write(
            json.dumps({"rows": len(SESSIONS), "symbol": symbol}).encode()
        )
        received.append(final_payload)
        selected.append(final_payload)
        source = _source_manifest(
            final_payload,
            symbol=symbol,
            request_manifest_id=request.request_manifest_id,
            attempt_number=final_attempt,
        )
        source_publication = manifest_store.publish(source)
        source_publications.append(source_publication)
        source_ids.append(source.source_manifest_id)
        partitions.append(_partition(final_payload, root))

    source_id_tuple = tuple(source_ids)
    quality = _quality_manifest()
    quality_publication = manifest_store.publish(quality)
    run_publication = manifest_store.publish(_run_manifest(source_ids=source_id_tuple))
    snapshot = _snapshot_manifest(
        tuple(partitions),
        source_ids=source_id_tuple,
    )
    return _PublishedGraph(
        root=root,
        raw_store=raw_store,
        manifest_store=manifest_store,
        request_manifests=tuple(request_publications),
        source_manifests=tuple(source_publications),
        run_manifest=run_publication,
        quality_manifest=quality_publication,
        received_payloads=tuple(received),
        selected_partitions=tuple(selected),
        snapshot=snapshot,
    )


def _publish_graph(
    graph: _PublishedGraph,
    *,
    snapshot: SnapshotManifest | None = None,
    request_manifests: tuple[PublishedManifest, ...] | None = None,
    source_manifests: tuple[PublishedManifest, ...] | None = None,
    quality_manifest: PublishedManifest | None = None,
    received_payloads: tuple[StoredPayload, ...] | None = None,
    selected_partitions: tuple[StoredPayload, ...] | None = None,
) -> PublishedManifest:
    return graph.manifest_store.publish_snapshot_last(
        graph.snapshot if snapshot is None else snapshot,
        request_manifests=(
            graph.request_manifests if request_manifests is None else request_manifests
        ),
        source_manifests=(graph.source_manifests if source_manifests is None else source_manifests),
        run_manifest=graph.run_manifest,
        quality_manifest=(graph.quality_manifest if quality_manifest is None else quality_manifest),
        received_payloads=(
            graph.received_payloads if received_payloads is None else received_payloads
        ),
        selected_partitions=(
            graph.selected_partitions if selected_partitions is None else selected_partitions
        ),
        raw_store=graph.raw_store,
    )


def _snapshot_identity_path(graph: _PublishedGraph) -> Path:
    digest = hashlib.sha256(graph.snapshot.snapshot_id.encode("utf-8")).hexdigest().upper()
    return (
        graph.root
        / "data/raw/yahoo/manifests/snapshots/identity-sha256"
        / digest[:2]
        / f"{digest}.json"
    )


def _graph_evidence_paths(graph: _PublishedGraph) -> tuple[Path, ...]:
    """Return every immutable prerequisite path in deterministic order."""
    paths = (
        *(payload.path for payload in graph.received_payloads),
        *(manifest.path for manifest in graph.request_manifests),
        *(manifest.path for manifest in graph.source_manifests),
        graph.run_manifest.path,
        graph.quality_manifest.path,
    )
    return tuple(dict.fromkeys(paths))


def _path_state(path: Path) -> tuple[bytes, tuple[int, int]]:
    """Capture exact bytes and filesystem identity for one test prerequisite."""
    observed = os.lstat(path)
    return path.read_bytes(), (observed.st_dev, observed.st_ino)


def _graph_evidence_state(
    graph: _PublishedGraph,
) -> dict[Path, tuple[bytes, tuple[int, int]]]:
    return {path: _path_state(path) for path in _graph_evidence_paths(graph)}


def test_request_manifest_is_frozen_canonical_and_secret_free() -> None:
    request = _request_manifest()
    payload = canonical_manifest_bytes(request)
    parsed = json.loads(payload)

    assert parsed["safe_request_identity"].endswith("/SPY")
    assert "?" not in payload.decode("utf-8")
    assert payload == json.dumps(
        parsed,
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    with pytest.raises(ValidationError, match="frozen"):
        request.symbol = "XLK"


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"symbol": "spy"}, "canonical"),
        ({"symbol": "AAPL"}, "outside"),
        ({"end": SESSIONS[0]}, "after start"),
        ({"request_manifest_id": "request-unbound"}, "bind run and symbol"),
        (
            {
                "safe_request_identity": (
                    "https://query2.finance.yahoo.com/v8/finance/chart/SPY?crumb=secret"
                )
            },
            "query-free",
        ),
        (
            {"safe_request_identity": ("https://query1.finance.yahoo.com/v8/finance/chart/SPY")},
            "endpoint",
        ),
        (
            {"safe_request_identity": "https://evil.example/v8/finance/chart/SPY"},
            "endpoint",
        ),
        ({"created_at": STARTED - timedelta(seconds=1)}, "precedes"),
    ],
)
def test_request_manifest_rejects_noncanonical_boundaries(
    changes: dict[str, object], message: str
) -> None:
    values = _request_manifest().model_dump(mode="python")
    with pytest.raises(ValidationError, match=message):
        YFinanceRequestManifest.model_validate({**values, **changes}, strict=True)


def test_run_quality_and_snapshot_models_match_accepted_json_schemas(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    payload_store = ImmutablePayloadStore(root, root / "data/raw/yahoo/responses")
    first = payload_store.write(b'{"symbol":"SPY"}')
    second = payload_store.write(b'{"symbol":"XLK"}')
    quality = _quality_manifest(instruments=("SPY", "XLK"))
    run = _run_manifest()
    snapshot = _snapshot_manifest(
        (_partition(first, root), _partition(second, root)),
        source_ids=run.input_source_manifest_ids,
    )

    for manifest, schema_name in (
        (run, "run_manifest.schema.json"),
        (quality, "quality_manifest.schema.json"),
        (snapshot, "snapshot_manifest.schema.json"),
    ):
        instance = json.loads(canonical_manifest_bytes(manifest))
        schema = json.loads(
            (ROOT / "docs/contracts/v1/schemas" / schema_name).read_text(encoding="utf-8")
        )
        properties = cast(dict[str, object], schema["properties"])
        required = cast(list[str], schema["required"])
        assert set(required).issubset(instance)
        assert set(instance).issubset(properties)
        assert schema["additionalProperties"] is False
        for field_name in ("schema_version", "contract_version"):
            field_schema = cast(dict[str, object], properties[field_name])
            assert instance[field_name] == field_schema["const"]


def test_canonical_source_manifest_preserves_required_nullable_fields(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    stored = ImmutablePayloadStore(root, root / "data/raw/yahoo/responses").write(
        b'{"symbol":"SPY"}'
    )
    request = _request_manifest()
    source = _source_manifest(
        stored,
        symbol="SPY",
        request_manifest_id=request.request_manifest_id,
    )
    payload = json.loads(canonical_manifest_bytes(source))

    assert "publication_time" in payload
    assert payload["publication_time"] is None
    assert (
        SourceManifest.model_validate_json(canonical_manifest_bytes(source), strict=False) == source
    )


@pytest.mark.parametrize(
    "path",
    [
        "C:/data/raw/payload.json",
        "/data/raw/payload.json",
        "data\\raw\\payload.json",
        "data/raw/../payload.json",
        "data/raw//payload.json",
        "data/raw/./payload.json",
        "data/raw/payload.json?token=secret",
        "reports/payload.json",
    ],
)
def test_snapshot_partition_rejects_noncanonical_or_out_of_layer_path(path: str) -> None:
    values = {
        "path": path,
        "sha256": "A" * 64,
        "byte_count": 1,
        "record_count": 1,
        "schema_version": "mrie.yfinance_payload.v1",
        "min_event_time": CUTOFF,
        "max_event_time": CUTOFF,
        "min_availability_time": RETRIEVED,
        "max_availability_time": RETRIEVED,
    }
    with pytest.raises(ValidationError, match="partition"):
        SnapshotPartition.model_validate(values, strict=True)


def test_manifest_model_invariants_fail_closed(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    stored = ImmutablePayloadStore(root, root / "data/raw/yahoo/responses").write(b"x")
    partition = _partition(stored, root)

    quality_values = _quality_manifest().model_dump(mode="python", by_alias=True)
    with pytest.raises(ValidationError, match="do not reconcile"):
        QualityManifest.model_validate({**quality_values, "observed_record_count": 39}, strict=True)
    failing_rule = QualityRuleResult(
        rule_id="rule-fail",
        status="FAIL",
        affected_count=1,
        details=QualityRuleDetails(summary="Rejected adversarial row."),
    )
    with pytest.raises(ValidationError, match="cannot be downgraded"):
        QualityManifest.model_validate(
            {**quality_values, "rule_results": (failing_rule,)}, strict=True
        )

    run_values = _run_manifest().model_dump(mode="python")
    with pytest.raises(ValidationError, match="counts and source identifiers"):
        RunManifest.model_validate(
            {**run_values, "input_source_manifest_ids": ("source-only-one",)},
            strict=True,
        )
    failed_values = {
        **run_values,
        "status": "FAILED",
        "output_snapshot_id": None,
        "decision_eligible_at": None,
        "input_source_manifest_ids": ("source-only-one",),
    }
    with pytest.raises(ValidationError, match="counts and source identifiers"):
        RunManifest.model_validate(failed_values, strict=True)

    snapshot_values = _snapshot_manifest(
        (partition,),
        source_ids=("source-one",),
    ).model_dump(mode="python")
    with pytest.raises(ValidationError, match="counts do not reconcile"):
        SnapshotManifest.model_validate(
            {
                **snapshot_values,
                "source_manifest_ids": ("source-one", "source-two"),
            },
            strict=True,
        )


def test_manifest_store_is_identity_addressed_create_once_and_state_resolvable(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    store = ImmutableManifestStore(root, root / "data/raw/yahoo/manifests")
    request = _request_manifest()

    first = store.publish(request)
    second = store.publish(request)
    identity_digest = hashlib.sha256(request.request_manifest_id.encode()).hexdigest().upper()
    expected = (
        root
        / "data/raw/yahoo/manifests/requests/identity-sha256"
        / identity_digest[:2]
        / f"{identity_digest}.json"
    )
    assert first.kind == ManifestKind.REQUEST
    assert first.path == expected
    assert first.created is True
    assert second.created is False
    assert first.path == second.path
    assert first.path.read_bytes() == canonical_manifest_bytes(request)

    changed = request.model_copy(update={"read_timeout_seconds": 11.0})
    with pytest.raises(ImmutableWriteError, match="identity collision"):
        store.publish(changed)

    started = store.publish(_started_run_manifest())
    complete = store.publish(_run_manifest())
    assert started.manifest_id == run_manifest_identity(RUN_ID, "STARTED")
    assert complete.manifest_id == run_manifest_identity(RUN_ID, "COMPLETE")
    assert started.path != complete.path
    assert store.verify(complete).content_sha256 == complete.content_sha256

    forged = PublishedManifest(
        kind=first.kind,
        manifest_id="request-forged-spy",
        path=first.path,
        content_sha256=first.content_sha256,
        byte_count=first.byte_count,
        created=False,
    )
    with pytest.raises(ImmutableWriteError, match="path is invalid"):
        store.verify(forged)


def test_payload_reverification_and_inventory_reject_forgery_and_residue(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    store = ImmutablePayloadStore(root, root / "data/raw/yahoo/responses")
    stored = store.write(b"original")
    extra = store.write(b"extra")

    forged = StoredPayload(
        path=stored.path,
        content_sha256="B" * 64,
        byte_count=stored.byte_count,
        created=False,
    )
    with pytest.raises(ImmutableWriteError, match="identity"):
        store.verify(forged)

    with store.hold_inventory() as inventory:
        assert {item.content_sha256 for item in inventory} == {
            stored.content_sha256,
            extra.content_sha256,
        }

    stored.path.write_bytes(b"changed")
    with pytest.raises(ImmutableWriteError, match="verification"):
        store.verify(stored)


def test_manifest_reread_rejects_content_changed_after_identity_verification(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    store = ImmutableManifestStore(root, root / "data/raw/yahoo/manifests")
    request = _request_manifest()
    published = store.publish(request)
    changed = canonical_manifest_bytes(
        request.model_copy(update={"created_at": STARTED + timedelta(seconds=1)})
    )
    monkeypatch.setattr(manifest_module, "safe_read_bytes", lambda *_args: changed)

    with pytest.raises(ImmutableWriteError, match="changed during verification"):
        store.verify(published)


def test_complete_snapshot_closes_core19_requests_retries_and_evidence(
    tmp_path: Path,
) -> None:
    graph = _build_complete_graph(tmp_path)
    expected_path = _snapshot_identity_path(graph)
    content_digest = hashlib.sha256(canonical_manifest_bytes(graph.snapshot)).hexdigest().upper()

    published = _publish_graph(graph)

    assert published.kind == ManifestKind.SNAPSHOT
    assert published.path == expected_path
    assert published.content_sha256 == content_digest
    assert published.created is True
    assert graph.manifest_store.verify(published).content_sha256 == content_digest


def test_publish_last_rejects_preexisting_complete_snapshot_identity(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    graph = _build_complete_graph(tmp_path)
    first = _publish_graph(graph)
    first_state = _path_state(first.path)
    first_digest = hashlib.sha256(first_state[0]).hexdigest().upper()

    monkeypatch.setattr(
        path_module._GovernedCreatedFileTransaction,
        "rollback",
        lambda _transaction: pytest.fail("duplicate publication reached rollback"),
    )

    with pytest.raises(
        ImmutableWriteError,
        match="requires a newly created snapshot identity",
    ):
        _publish_graph(graph)

    assert graph.manifest_store.verify(first).content_sha256 == first.content_sha256
    assert _path_state(first.path) == first_state
    assert hashlib.sha256(first.path.read_bytes()).hexdigest().upper() == first_digest


@pytest.mark.skipif(os.name != "nt", reason="Windows-only evidence-retention race test")
@pytest.mark.parametrize("target_kind", ["raw", "request", "source", "run", "quality"])
@pytest.mark.parametrize("attack_timing", ["before_commit", "after_commit"])
def test_publish_last_holds_each_prerequisite_through_complete_commit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    target_kind: str,
    attack_timing: str,
) -> None:
    graph = _build_complete_graph(tmp_path)
    expected_snapshot = _snapshot_identity_path(graph)
    targets = {
        "raw": graph.selected_partitions[0].path,
        "request": graph.request_manifests[0].path,
        "source": next(
            item.path
            for item in graph.source_manifests
            if item.manifest_id in graph.snapshot.source_manifest_ids
        ),
        "run": graph.run_manifest.path,
        "quality": graph.quality_manifest.path,
    }
    target = targets[target_kind]
    original_state = _path_state(target)
    original_bytes = original_state[0]
    tampered = bytes([original_bytes[0] ^ 1]) + original_bytes[1:]
    displaced = target.with_name(f"{target.name}.displaced")
    real_commit = path_module._GovernedCreatedFileTransaction.commit
    commit_calls = 0
    mutation_blocked = False
    replacement_blocked = False

    def attempt_attacks() -> None:
        nonlocal commit_calls, mutation_blocked, replacement_blocked
        commit_calls += 1
        try:
            target.write_bytes(tampered)
            target.write_bytes(original_bytes)
        except OSError:
            mutation_blocked = True
        try:
            target.rename(displaced)
            target.write_bytes(original_bytes)
        except OSError:
            replacement_blocked = True

    def attack_at_commit(
        transaction: path_module._GovernedCreatedFileTransaction,
    ) -> Path:
        if transaction.path != expected_snapshot:
            return real_commit(transaction)
        if attack_timing == "before_commit":
            attempt_attacks()
        committed_path = real_commit(transaction)
        if attack_timing == "after_commit":
            attempt_attacks()
        return committed_path

    monkeypatch.setattr(
        path_module._GovernedCreatedFileTransaction,
        "commit",
        attack_at_commit,
    )

    published = _publish_graph(graph)

    assert commit_calls == 1
    assert mutation_blocked is True
    assert replacement_blocked is True
    assert _path_state(target) == original_state
    assert not displaced.exists()
    assert graph.manifest_store.verify(published).content_sha256 == published.content_sha256


@pytest.mark.parametrize("guard", ["raw", "manifest"])
def test_publish_last_rolls_back_complete_after_guard_exit_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    guard: str,
) -> None:
    graph = _build_complete_graph(tmp_path)
    expected_path = _snapshot_identity_path(graph)
    evidence_before = _graph_evidence_state(graph)
    mutation_blocked = False
    replacement_blocked = False

    def assert_staged_snapshot_is_exclusive() -> None:
        nonlocal mutation_blocked, replacement_blocked
        try:
            with expected_path.open("r+b"):
                pass
        except OSError:
            mutation_blocked = True
        displaced = expected_path.with_suffix(".displaced")
        try:
            expected_path.rename(displaced)
        except OSError:
            replacement_blocked = True

    if guard == "raw":
        real_raw_hold = graph.raw_store.hold_inventory_with_entries

        @contextmanager
        def fail_after_raw_hold() -> Iterator[
            tuple[tuple[StoredPayload, ...], tuple[GovernedDirectoryEntry, ...]]
        ]:
            with real_raw_hold() as held_inventory:
                yield held_inventory
            assert_staged_snapshot_is_exclusive()
            raise GovernedFileError("forced post-publication raw guard failure")

        monkeypatch.setattr(
            graph.raw_store,
            "hold_inventory_with_entries",
            fail_after_raw_hold,
        )
    else:
        real_manifest_hold = path_module.hold_governed_directory_inventory

        @contextmanager
        def fail_after_manifest_hold(
            path: str | Path,
            root: Path,
            *,
            recursive: bool = False,
            skip_root_directory_names: Collection[str] = (),
            hold_regular_files: bool = False,
            revalidate_on_exit: bool = True,
        ) -> Iterator[tuple[GovernedDirectoryEntry, ...]]:
            with real_manifest_hold(
                path,
                root,
                recursive=recursive,
                skip_root_directory_names=skip_root_directory_names,
                hold_regular_files=hold_regular_files,
                revalidate_on_exit=revalidate_on_exit,
            ) as inventory:
                yield inventory
            assert_staged_snapshot_is_exclusive()
            raise GovernedFileError("forced post-publication manifest guard failure")

        monkeypatch.setattr(
            manifest_module,
            "hold_governed_directory_inventory",
            fail_after_manifest_hold,
        )

    with pytest.raises(ImmutableWriteError, match="guard failed safely"):
        _publish_graph(graph)
    assert mutation_blocked is True
    assert replacement_blocked is True
    assert not expected_path.exists()
    assert _graph_evidence_state(graph) == evidence_before

    monkeypatch.undo()
    published = _publish_graph(graph)
    assert graph.manifest_store.verify(published).content_sha256 == published.content_sha256


@pytest.mark.parametrize("retention_guard", ["raw", "manifest"])
def test_publish_last_treats_post_commit_retention_report_as_committed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    retention_guard: str,
) -> None:
    graph = _build_complete_graph(tmp_path)
    expected_path = _snapshot_identity_path(graph)
    real_hold = path_module.hold_governed_directory_inventory
    target_path = (
        graph.raw_store.base_path
        if retention_guard == "raw"
        else graph.root / "data/raw/yahoo/manifests"
    )
    target_depth = 0
    reported = False

    @contextmanager
    def report_after_outer_retention(
        path: str | Path,
        root: Path,
        *,
        recursive: bool = False,
        skip_root_directory_names: Collection[str] = (),
        hold_regular_files: bool = False,
        revalidate_on_exit: bool = True,
    ) -> Iterator[tuple[GovernedDirectoryEntry, ...]]:
        nonlocal reported, target_depth
        is_target = Path(path) == target_path
        if is_target:
            target_depth += 1
        is_outer = is_target and target_depth == 1
        try:
            with real_hold(
                path,
                root,
                recursive=recursive,
                skip_root_directory_names=skip_root_directory_names,
                hold_regular_files=hold_regular_files,
                revalidate_on_exit=revalidate_on_exit,
            ) as inventory:
                yield inventory
        finally:
            if is_target:
                target_depth -= 1
        if is_outer:
            assert revalidate_on_exit is False
            reported = True
            assert expected_path.exists()
            raise GovernedHandleReleaseError("forced post-commit retention close report")

    monkeypatch.setattr(
        manifest_module,
        "hold_governed_directory_inventory",
        report_after_outer_retention,
    )

    published = _publish_graph(graph)

    assert reported is True
    assert published.path == expected_path
    assert graph.manifest_store.verify(published).content_sha256 == published.content_sha256


def test_publish_last_surfaces_unexpected_post_commit_guard_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    graph = _build_complete_graph(tmp_path)
    expected_path = _snapshot_identity_path(graph)
    expected_bytes = canonical_manifest_bytes(graph.snapshot)
    real_hold = path_module.hold_governed_directory_inventory
    reported = False

    @contextmanager
    def fail_after_outer_retention(
        path: str | Path,
        root: Path,
        *,
        recursive: bool = False,
        skip_root_directory_names: Collection[str] = (),
        hold_regular_files: bool = False,
        revalidate_on_exit: bool = True,
    ) -> Iterator[tuple[GovernedDirectoryEntry, ...]]:
        nonlocal reported
        with real_hold(
            path,
            root,
            recursive=recursive,
            skip_root_directory_names=skip_root_directory_names,
            hold_regular_files=hold_regular_files,
            revalidate_on_exit=revalidate_on_exit,
        ) as inventory:
            yield inventory
        if Path(path) == graph.root / "data/raw/yahoo/manifests" and revalidate_on_exit is False:
            reported = True
            assert expected_path.exists()
            raise GovernedFileError("forced unexpected post-commit guard failure")

    monkeypatch.setattr(
        manifest_module,
        "hold_governed_directory_inventory",
        fail_after_outer_retention,
    )

    with pytest.raises(GovernedFileError, match="unexpected post-commit"):
        _publish_graph(graph)

    assert reported is True
    assert expected_path.read_bytes() == expected_bytes


def test_publish_last_validates_inner_guards_before_commit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    graph = _build_complete_graph(tmp_path)
    expected_path = _snapshot_identity_path(graph)
    events: list[tuple[str, str, bool]] = []
    real_manifest_hold = path_module.hold_governed_directory_inventory
    real_raw_hold = path_module.hold_governed_directory_inventory
    real_commit = path_module._GovernedCreatedFileTransaction.commit

    @contextmanager
    def track_manifest_hold(
        path: str | Path,
        root: Path,
        *,
        recursive: bool = False,
        skip_root_directory_names: Collection[str] = (),
        hold_regular_files: bool = False,
        revalidate_on_exit: bool = True,
    ) -> Iterator[tuple[GovernedDirectoryEntry, ...]]:
        events.append(("enter", "manifest", revalidate_on_exit))
        with real_manifest_hold(
            path,
            root,
            recursive=recursive,
            skip_root_directory_names=skip_root_directory_names,
            hold_regular_files=hold_regular_files,
            revalidate_on_exit=revalidate_on_exit,
        ) as inventory:
            yield inventory
        events.append(("exit", "manifest", revalidate_on_exit))

    @contextmanager
    def track_raw_hold(
        path: str | Path,
        root: Path,
        *,
        recursive: bool = False,
        skip_root_directory_names: Collection[str] = (),
        hold_regular_files: bool = False,
        revalidate_on_exit: bool = True,
    ) -> Iterator[tuple[GovernedDirectoryEntry, ...]]:
        events.append(("enter", "raw", revalidate_on_exit))
        with real_raw_hold(
            path,
            root,
            recursive=recursive,
            skip_root_directory_names=skip_root_directory_names,
            hold_regular_files=hold_regular_files,
            revalidate_on_exit=revalidate_on_exit,
        ) as inventory:
            yield inventory
        events.append(("exit", "raw", revalidate_on_exit))

    def commit_after_validation(
        transaction: path_module._GovernedCreatedFileTransaction,
    ) -> Path:
        if transaction.path == expected_path:
            assert events.count(("exit", "manifest", True)) == 1
            assert events.count(("exit", "raw", True)) == 1
            assert not any(event[0] == "exit" and event[2] is False for event in events)
            events.append(("commit", "snapshot", True))
        return real_commit(transaction)

    monkeypatch.setattr(
        manifest_module,
        "hold_governed_directory_inventory",
        track_manifest_hold,
    )
    monkeypatch.setattr(
        storage_module,
        "hold_governed_directory_inventory",
        track_raw_hold,
    )
    monkeypatch.setattr(
        path_module._GovernedCreatedFileTransaction,
        "commit",
        commit_after_validation,
    )

    published = _publish_graph(graph)

    commit_index = events.index(("commit", "snapshot", True))
    assert sum(event[0] == "enter" and event[2] is False for event in events) == 2
    assert all(
        index > commit_index
        for index, event in enumerate(events)
        if event[0] == "exit" and event[2] is False
    )
    assert graph.manifest_store.verify(published).content_sha256 == published.content_sha256


@pytest.mark.skipif(os.name != "nt", reason="Windows-only inventory insertion test")
def test_publish_last_blocks_or_detects_prelinearization_raw_insertion(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    graph = _build_complete_graph(tmp_path)
    expected_path = _snapshot_identity_path(graph)
    unexpected = graph.raw_store.base_path / "unexpected.json"
    real_stage = ImmutableManifestStore._stage_publication
    insertion_blocked = False
    insertion_succeeded = False

    def stage_then_attempt_insertion(
        store: ImmutableManifestStore,
        manifest: SnapshotManifest,
    ) -> tuple[PublishedManifest, path_module._GovernedCreatedFileTransaction | None]:
        nonlocal insertion_blocked, insertion_succeeded
        published, transaction = real_stage(store, manifest)
        if published.path == expected_path:
            try:
                unexpected.write_bytes(b"unexpected")
            except OSError:
                insertion_blocked = True
            else:
                insertion_succeeded = True
        return published, transaction

    monkeypatch.setattr(ImmutableManifestStore, "_stage_publication", stage_then_attempt_insertion)

    published: PublishedManifest | None = None
    failure: ImmutableWriteError | None = None
    try:
        published = _publish_graph(graph)
    except ImmutableWriteError as exc:
        failure = exc

    if insertion_succeeded:
        assert failure is not None
        assert "immutable payload namespace safely" in str(failure)
        assert isinstance(failure.__cause__, GovernedFileError)
        assert not expected_path.exists()
        unexpected.unlink()
    else:
        assert insertion_blocked is True
        assert failure is None
        assert published is not None
        assert graph.manifest_store.verify(published).content_sha256 == published.content_sha256

    monkeypatch.undo()
    if insertion_succeeded:
        published = _publish_graph(graph)
        assert graph.manifest_store.verify(published).content_sha256 == published.content_sha256


@pytest.mark.skipif(os.name != "nt", reason="Windows-only retention handoff test")
@pytest.mark.parametrize("target_kind", ["raw", "manifest"])
def test_publish_last_rejects_referenced_evidence_absent_from_outer_retention(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    target_kind: str,
) -> None:
    graph = _build_complete_graph(tmp_path)
    expected_path = _snapshot_identity_path(graph)
    if target_kind == "raw":
        target = graph.selected_partitions[0].path
        outer_base = graph.raw_store.base_path
    else:
        target = next(
            item.path
            for item in graph.source_manifests
            if item.manifest_id in graph.snapshot.source_manifest_ids
        )
        outer_base = graph.root / "data/raw/yahoo/manifests"
    original_bytes = target.read_bytes()
    target.unlink()
    real_hold = path_module.hold_governed_directory_inventory
    restored = False

    @contextmanager
    def restore_after_outer_capture(
        path: str | Path,
        root: Path,
        *,
        recursive: bool = False,
        skip_root_directory_names: Collection[str] = (),
        hold_regular_files: bool = False,
        revalidate_on_exit: bool = True,
    ) -> Iterator[tuple[GovernedDirectoryEntry, ...]]:
        nonlocal restored
        is_target_outer = Path(path) == outer_base and revalidate_on_exit is False
        with real_hold(
            path,
            root,
            recursive=recursive,
            skip_root_directory_names=skip_root_directory_names,
            hold_regular_files=hold_regular_files,
            revalidate_on_exit=revalidate_on_exit,
        ) as inventory:
            if is_target_outer:
                assert target not in {entry.path for entry in inventory}
                target.write_bytes(original_bytes)
                restored = True
            yield inventory

    monkeypatch.setattr(
        manifest_module,
        "hold_governed_directory_inventory",
        restore_after_outer_capture,
    )

    with pytest.raises(ImmutableWriteError, match="outer retained inventory"):
        _publish_graph(graph)

    assert restored is True
    assert target.read_bytes() == original_bytes
    assert not expected_path.exists()

    monkeypatch.undo()
    published = _publish_graph(graph)
    assert graph.manifest_store.verify(published).content_sha256 == published.content_sha256


@pytest.mark.skipif(os.name != "nt", reason="Windows-only snapshot close test")
def test_publish_last_pre_close_failure_rolls_back_and_allows_retry(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    graph = _build_complete_graph(tmp_path)
    expected_path = _snapshot_identity_path(graph)
    evidence_before = _graph_evidence_state(graph)
    real_close = path_module._OwnedCreatedFileHandle.close
    close_calls = 0
    target_handle: int | None = None

    def fail_once_before_close(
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
        close_calls += 1
        if close_calls == 1:
            raise OSError("forced snapshot pre-close failure")
        real_close(owner, closed_callback=closed_callback)

    monkeypatch.setattr(
        path_module._OwnedCreatedFileHandle,
        "close",
        fail_once_before_close,
    )

    with pytest.raises(ImmutableWriteError):
        _publish_graph(graph)

    assert close_calls == 2
    assert not expected_path.exists()
    assert _graph_evidence_state(graph) == evidence_before

    published = _publish_graph(graph)
    assert graph.manifest_store.verify(published).content_sha256 == published.content_sha256


@pytest.mark.skipif(os.name != "nt", reason="Windows-only snapshot close test")
def test_publish_last_post_linearization_close_report_preserves_complete(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    graph = _build_complete_graph(tmp_path)
    real_close = path_module._OwnedCreatedFileHandle.close
    reported = False

    def close_then_report(
        owner: path_module._OwnedCreatedFileHandle,
        *,
        closed_callback: Callable[[], None] | None = None,
    ) -> None:
        nonlocal reported
        real_close(owner, closed_callback=closed_callback)
        if closed_callback is None or reported:
            return
        reported = True
        raise OSError("forced snapshot post-linearization close report")

    monkeypatch.setattr(
        path_module._OwnedCreatedFileHandle,
        "close",
        close_then_report,
    )

    published = _publish_graph(graph)
    assert reported is True
    first_state = _path_state(published.path)
    assert graph.manifest_store.verify(published).content_sha256 == published.content_sha256

    with pytest.raises(ImmutableWriteError, match="requires a newly created snapshot identity"):
        _publish_graph(graph)

    assert _path_state(published.path) == first_state


@pytest.mark.parametrize("writer_target", ["raw", "manifest"])
def test_publish_last_rejects_preopened_writable_evidence_handles(
    tmp_path: Path,
    writer_target: str,
) -> None:
    graph = _build_complete_graph(tmp_path)
    expected_path = _snapshot_identity_path(graph)
    target = (
        graph.received_payloads[0].path
        if writer_target == "raw"
        else graph.request_manifests[0].path
    )

    with target.open("r+b"), pytest.raises(ImmutableWriteError):
        _publish_graph(graph)
    assert not expected_path.exists()


def test_publish_last_rejects_missing_or_unbound_graph_evidence(tmp_path: Path) -> None:
    graph = _build_complete_graph(tmp_path)
    expected_path = _snapshot_identity_path(graph)

    with pytest.raises(ImmutableWriteError, match="ordered core 19"):
        _publish_graph(graph, request_manifests=graph.request_manifests[:-1])
    assert not expected_path.exists()

    retry_source = next(
        item for item in graph.source_manifests if item.manifest_id.endswith("-invalid")
    )
    without_retry = tuple(item for item in graph.source_manifests if item != retry_source)
    with pytest.raises(ImmutableWriteError, match="not all bound"):
        _publish_graph(graph, source_manifests=without_retry)
    assert not expected_path.exists()

    with pytest.raises(ImmutableWriteError, match="exact partitions"):
        _publish_graph(graph, selected_partitions=graph.selected_partitions[:-1])
    assert not expected_path.exists()


def test_publish_last_rejects_cross_manifest_identity_and_count_mismatches(
    tmp_path: Path,
) -> None:
    graph = _build_complete_graph(tmp_path)
    expected_path = _snapshot_identity_path(graph)

    inconsistent_snapshot = graph.snapshot.model_copy(update={"code_identity": "different-code"})
    with pytest.raises(ImmutableWriteError, match="run prerequisite"):
        _publish_graph(graph, snapshot=inconsistent_snapshot)
    assert not expected_path.exists()

    bad_quality = _quality_manifest(
        quality_manifest_id="quality-bad-count",
        expected_record_count=37,
    )
    bad_quality_publication = graph.manifest_store.publish(bad_quality)
    bad_quality_snapshot = graph.snapshot.model_copy(
        update={"quality_manifest_id": bad_quality.quality_manifest_id}
    )
    with pytest.raises(ImmutableWriteError, match="counts do not reconcile"):
        _publish_graph(
            graph,
            snapshot=bad_quality_snapshot,
            quality_manifest=bad_quality_publication,
        )
    assert not expected_path.exists()

    wrong_request_source = _source_manifest(
        graph.selected_partitions[0],
        symbol=CORE_UNIVERSE_SYMBOLS[0],
        request_manifest_id=graph.request_manifests[1].manifest_id,
        attempt_number=3,
    )
    wrong_request_publication = graph.manifest_store.publish(wrong_request_source)
    with pytest.raises(ImmutableWriteError, match="bind its request symbol and run"):
        _publish_graph(
            graph,
            source_manifests=(wrong_request_publication, *graph.source_manifests),
        )
    assert not expected_path.exists()


def test_publish_last_rejects_unaccounted_raw_namespace_file(tmp_path: Path) -> None:
    graph = _build_complete_graph(tmp_path)
    expected_path = _snapshot_identity_path(graph)
    graph.raw_store.write(b'{"unaccounted":true}')

    with pytest.raises(ImmutableWriteError, match="raw response namespace"):
        _publish_graph(graph)
    assert not expected_path.exists()


def test_manifest_timestamp_offsets_normalize_to_utc() -> None:
    offset = timezone(timedelta(hours=-4))
    values = _request_manifest().model_dump(mode="python")
    request = YFinanceRequestManifest.model_validate(
        {
            **values,
            "requested_at": STARTED.astimezone(offset),
            "created_at": STARTED.astimezone(offset),
        },
        strict=True,
    )
    assert request.requested_at.tzinfo is UTC
    assert request.created_at.tzinfo is UTC


def test_manifest_timestamp_rejects_naive_value() -> None:
    values = _request_manifest().model_dump(mode="python")
    with pytest.raises(ValidationError, match="timezone-aware"):
        YFinanceRequestManifest.model_validate(
            {**values, "requested_at": STARTED.replace(tzinfo=None)},
            strict=True,
        )


def test_run_state_chronology_and_terminal_invariants_are_adversarially_closed() -> None:
    with pytest.raises(ValidationError, match="exceed"):
        RunValidationSummary(
            expected_instrument_count=1,
            complete_source_manifest_count=2,
            partial_source_manifest_count=0,
            failed_source_manifest_count=0,
            invalid_source_manifest_count=0,
            warning_count=0,
        )
    with pytest.raises(ValueError, match="identity"):
        run_manifest_identity("bad run", "COMPLETE")

    complete = _run_manifest().model_dump(mode="python")
    complete_summary = RunValidationSummary.model_validate(
        complete["validation_summary"],
        strict=True,
    )
    cases: tuple[tuple[dict[str, object], str], ...] = (
        (
            {"input_source_manifest_ids": ("source-duplicate", "source-duplicate")},
            "unique",
        ),
        ({"created_at": STARTED - timedelta(seconds=1)}, "creation precedes"),
        ({"completed_at": STARTED - timedelta(seconds=1)}, "completion chronology"),
        (
            {"decision_eligible_at": CUTOFF - timedelta(seconds=1)},
            "eligibility precedes",
        ),
        (
            {
                "completed_at": RETRIEVED,
                "decision_eligible_at": FINALIZED,
                "created_at": FINALIZED,
            },
            "completion precedes decision",
        ),
        ({"data_cutoff_at": None}, "requires cutoff"),
        (
            {
                "validation_summary": complete_summary.model_copy(
                    update={"expected_instrument_count": 3}
                )
            },
            "terminal result for every instrument",
        ),
        (
            {
                "validation_summary": complete_summary.model_copy(
                    update={
                        "complete_source_manifest_count": 1,
                        "invalid_source_manifest_count": 1,
                    }
                )
            },
            "every source manifest",
        ),
        (
            {
                "status": "FAILED",
                "completed_at": None,
                "decision_eligible_at": None,
                "output_snapshot_id": None,
            },
            "requires completion",
        ),
        (
            {
                "status": "INVALID",
                "decision_eligible_at": None,
                "output_snapshot_id": SNAPSHOT_ID,
            },
            "without a snapshot",
        ),
    )
    for changes, message in cases:
        with pytest.raises(ValidationError, match=message):
            RunManifest.model_validate({**complete, **changes}, strict=True)

    started = _started_run_manifest().model_dump(mode="python")
    started_summary = RunValidationSummary.model_validate(
        started["validation_summary"],
        strict=True,
    )
    with pytest.raises(ValidationError, match="started run"):
        RunManifest.model_validate(
            {
                **started,
                "validation_summary": started_summary.model_copy(update={"warning_count": 1}),
            },
            strict=True,
        )


def test_quality_nested_models_reject_duplicate_empty_and_nonfinite_evidence() -> None:
    scope_values: dict[str, object] = {
        "dataset": "dataset",
        "fields": ("close",),
        "instruments": ("SPY",),
        "session_dates": SESSIONS,
    }
    for field, value, message in (
        ("fields", ("close", "close"), "unique"),
        ("instruments", (), "must not be empty"),
        ("session_dates", tuple(reversed(SESSIONS)), "sorted"),
    ):
        with pytest.raises(ValidationError, match=message):
            QualityScope.model_validate({**scope_values, field: value}, strict=True)

    with pytest.raises(ValidationError, match="finite"):
        QualityMetric(name="bad_metric", value=float("nan"))

    details_values: dict[str, object] = {
        "summary": "details",
        "affected_symbols": ("SPY",),
        "affected_session_dates": (SESSIONS[0],),
        "metrics": (QualityMetric(name="rows", value=1),),
    }
    detail_cases: tuple[tuple[str, object, str], ...] = (
        ("affected_symbols", ("SPY", "SPY"), "symbols"),
        (
            "affected_session_dates",
            (SESSIONS[0], SESSIONS[0]),
            "sessions",
        ),
        (
            "metrics",
            (
                QualityMetric(name="rows", value=1),
                QualityMetric(name="rows", value=2),
            ),
            "metric names",
        ),
    )
    for detail_field, detail_value, message in detail_cases:
        with pytest.raises(ValidationError, match=message):
            QualityRuleDetails.model_validate(
                {**details_values, detail_field: detail_value},
                strict=True,
            )
    mapped = QualityRuleDetails.model_validate(
        {**details_values, "metrics": {"rows": 1, "warnings": 2}},
        strict=True,
    )
    assert tuple(item.name for item in mapped.metrics) == ("rows", "warnings")

    with pytest.raises(ValidationError, match="expire after"):
        QualityException(
            exception_id="exception-expired",
            rule_id="rule-one",
            scope="SPY",
            rationale="Adversarial expiry test.",
            approved_at=FINALIZED,
            expires_at=FINALIZED,
        )


def test_quality_manifest_rejects_duplicate_and_inconsistent_aggregate_evidence() -> None:
    quality = _quality_manifest()
    values = quality.model_dump(mode="python", by_alias=True)
    exception = QualityException(
        exception_id="exception-one",
        rule_id="rule-availability",
        scope="SPY",
        rationale="Temporary governed exception.",
        approved_at=STARTED,
        expires_at=FINALIZED + timedelta(days=1),
    )
    cases: tuple[tuple[dict[str, object], str], ...] = (
        ({"evaluated_at": CUTOFF - timedelta(seconds=1)}, "precedes"),
        ({"flag_counts": (*quality.flag_counts, quality.flag_counts[0])}, "flag codes"),
        ({"rule_results": (*quality.rule_results, quality.rule_results[0])}, "rule identifiers"),
        ({"exceptions": (exception, exception)}, "exception identifiers"),
        ({"final_state": "PASS"}, "passing quality"),
    )
    for changes, message in cases:
        with pytest.raises(ValidationError, match=message):
            QualityManifest.model_validate({**values, **changes}, strict=True)

    mapped = QualityManifest.model_validate(
        {
            **values,
            "flag_counts": {"AVAILABILITY_INFERRED": len(CORE_UNIVERSE_SYMBOLS) * len(SESSIONS)},
        },
        strict=True,
    )
    assert mapped.flag_counts[0].code == "AVAILABILITY_INFERRED"


def test_snapshot_partition_and_manifest_chronology_fail_closed(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    store = ImmutablePayloadStore(root, root / "data/raw/yahoo/responses")
    first = _partition(store.write(b"first"), root)
    second = _partition(store.write(b"second"), root)
    partition_values = first.model_dump(mode="python")
    partition_cases: tuple[tuple[dict[str, datetime], str], ...] = (
        ({"max_event_time": first.min_event_time - timedelta(seconds=1)}, "event-time"),
        (
            {"max_availability_time": first.min_availability_time - timedelta(seconds=1)},
            "availability-time",
        ),
        (
            {
                "min_availability_time": CUTOFF - timedelta(seconds=1),
                "max_availability_time": CUTOFF - timedelta(seconds=1),
            },
            "precedes",
        ),
    )
    for partition_changes, message in partition_cases:
        with pytest.raises(ValidationError, match=message):
            SnapshotPartition.model_validate(
                {**partition_values, **partition_changes},
                strict=True,
            )

    valid = _snapshot_manifest((first,), source_ids=("source-one",))
    values = valid.model_dump(mode="python")
    cases: tuple[tuple[dict[str, object], str], ...] = (
        ({"parent_snapshot_id": valid.snapshot_id}, "own parent"),
        (
            {"decision_eligible_at": CUTOFF - timedelta(seconds=1)},
            "eligibility precedes",
        ),
        ({"created_at": RETRIEVED}, "creation precedes"),
        ({"quality_manifest_id": None}, "quality manifest"),
        ({"quality_state": "FAIL"}, "failed quality"),
        (
            {"partitions": (first.model_copy(update={"byte_count": 0}),)},
            "nonempty",
        ),
        (
            {
                "source_manifest_ids": ("source-one", "source-one"),
                "partitions": (first, second),
            },
            "identifiers must be unique",
        ),
        (
            {
                "source_manifest_ids": ("source-one", "source-two"),
                "partitions": (first, first),
            },
            "partition paths must be unique",
        ),
    )
    for snapshot_changes, message in cases:
        with pytest.raises(ValidationError, match=message):
            SnapshotManifest.model_validate(
                {**values, **snapshot_changes},
                strict=True,
            )

    staged = SnapshotManifest.model_validate(
        {
            **values,
            "quality_manifest_id": None,
            "quality_state": "FAIL",
            "publication_status": "STAGED",
        },
        strict=True,
    )
    assert staged.publication_status == "STAGED"


def test_storage_constructors_and_write_boundaries_reject_untrusted_inputs(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    with pytest.raises(ImmutableWriteError, match="outside"):
        ImmutablePayloadStore(root, root.parent / "outside")
    with pytest.raises(ImmutableWriteError, match="outside"):
        ImmutableIdentityStore(root, root.parent / "outside-identities")

    payload_store = ImmutablePayloadStore(root, root / "data/raw/yahoo/responses")
    with pytest.raises(ImmutableWriteError, match="exact bytes"):
        payload_store.write(cast(bytes, bytearray(b"mutable")))
    with pytest.raises(ImmutableWriteError, match="suffix"):
        payload_store.write(b"payload", suffix=".txt")

    identity_store = ImmutableIdentityStore(root, root / "data/raw/yahoo/identities")
    for identity in (cast(str, None), "", " leading", "x" * 256):
        with pytest.raises(ImmutableWriteError, match="identity is invalid"):
            identity_store.write(identity, b"payload")
    with pytest.raises(ImmutableWriteError, match="exact bytes"):
        identity_store.write("identity", cast(bytes, bytearray(b"mutable")))
    with pytest.raises(ImmutableWriteError, match="suffix"):
        identity_store.write("identity", b"payload", suffix=".txt")


@pytest.mark.parametrize("store_kind", ["payload", "identity"])
@pytest.mark.parametrize(
    ("raced_payload", "message"),
    [(b"payload", None), (b"different", "changed during publication")],
)
def test_immutable_store_create_races_are_exactly_reread(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    store_kind: str,
    raced_payload: bytes,
    message: str | None,
) -> None:
    root = create_governed_root(tmp_path / "project")
    store: ImmutablePayloadStore | ImmutableIdentityStore
    if store_kind == "payload":
        store = ImmutablePayloadStore(root, root / "data/raw/yahoo/responses")
    else:
        store = ImmutableIdentityStore(root, root / "data/raw/yahoo/identities")
    reads: list[bytes | None] = [None, raced_payload]

    def fake_read(*_args: object, **_kwargs: object) -> bytes | None:
        return reads.pop(0)

    def collide(*_args: object, **_kwargs: object) -> Path:
        raise FileExistsError

    monkeypatch.setattr(storage_module, "safe_read_bytes", fake_read)
    monkeypatch.setattr(
        storage_module,
        "safe_write_new_bytes" if store_kind == "payload" else "_stage_new_bytes",
        collide,
    )
    if message is None:
        if type(store) is ImmutablePayloadStore:
            stored = store.write(b"payload")
        else:
            stored = cast(ImmutableIdentityStore, store).write("identity", b"payload")
        assert stored.created is False
    else:
        with pytest.raises(ImmutableWriteError, match=message):
            if type(store) is ImmutablePayloadStore:
                store.write(b"payload")
            else:
                cast(ImmutableIdentityStore, store).write("identity", b"payload")


@pytest.mark.skipif(os.name != "nt", reason="Windows-only created-handle verification test")
def test_identity_store_post_write_handle_verification_failure_leaves_no_residue(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    store = ImmutableIdentityStore(root, root / "data/raw/yahoo/identities")
    target = store._target("identity", ".json")
    monkeypatch.setattr(
        path_module,
        "_hash_windows_file_handle",
        lambda _handle: (_ for _ in ()).throw(OSError("forced same-handle read failure")),
    )

    with pytest.raises(ImmutableWriteError, match="Cannot stage"):
        store.write("identity", b"payload")

    assert not target.exists()


def test_identity_store_preserves_structural_rollback_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    store = ImmutableIdentityStore(root, root / "data/raw/yahoo/identities")
    target = store._target("identity", ".json")

    class StructurallyInvalidTransaction:
        path = target
        content_sha256 = "A" * 64
        byte_count = 99
        windows_identity = (1, 1)

        def rollback(self) -> None:
            raise GovernedFileError("forced structural rollback failure")

    monkeypatch.setattr(
        storage_module,
        "_stage_new_bytes",
        lambda *_args: cast(
            path_module._GovernedCreatedFileTransaction,
            StructurallyInvalidTransaction(),
        ),
    )

    with pytest.raises(
        ImmutableWriteError,
        match="transaction verification failed",
    ) as raised:
        store._stage_uncommitted("identity", b"payload")

    assert isinstance(raised.value.__cause__, GovernedFileError)
    assert "forced structural rollback failure" in str(raised.value.__cause__)


def test_identity_store_structural_rollback_interruption_preempts_validation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    store = ImmutableIdentityStore(root, root / "data/raw/yahoo/identities")
    target = store._target("identity", ".json")

    class StructurallyInvalidTransaction:
        path = target
        content_sha256 = "A" * 64
        byte_count = 99
        windows_identity = (1, 1)

        def rollback(self) -> None:
            raise KeyboardInterrupt

    monkeypatch.setattr(
        storage_module,
        "_stage_new_bytes",
        lambda *_args: cast(
            path_module._GovernedCreatedFileTransaction,
            StructurallyInvalidTransaction(),
        ),
    )

    with pytest.raises(KeyboardInterrupt) as raised:
        store._stage_uncommitted("identity", b"payload")

    assert any("failed structural verification" in note for note in raised.value.__notes__)


def test_payload_verification_rejects_each_structural_identity_boundary(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    store = ImmutablePayloadStore(root, root / "data/raw/yahoo/responses")
    stored = store.write(b"payload")
    bad_typed: tuple[object, ...] = (
        object(),
        StoredPayload(
            path=cast(Path, None),
            content_sha256=stored.content_sha256,
            byte_count=stored.byte_count,
            created=False,
        ),
        StoredPayload(
            path=stored.path,
            content_sha256=cast(str, None),
            byte_count=stored.byte_count,
            created=False,
        ),
        StoredPayload(
            path=stored.path,
            content_sha256=stored.content_sha256,
            byte_count=cast(int, True),
            created=False,
        ),
        StoredPayload(
            path=stored.path,
            content_sha256=stored.content_sha256,
            byte_count=stored.byte_count,
            created=cast(bool, 0),
        ),
    )
    for malformed in bad_typed:
        with pytest.raises(ImmutableWriteError, match="identity is invalid"):
            store.verify(cast(StoredPayload, malformed))

    digest = stored.content_sha256
    malformed_paths = (
        store.base_path / "sha256" / digest[:2] / f"{digest}.txt",
        store.base_path / "sha256" / "A" / f"{digest}.json",
        store.base_path / "sha256" / "BB" / f"{digest}.json",
        store.base_path / "sha256" / digest[:2] / f"{'B' * 64}.json",
    )
    for path in malformed_paths:
        malformed = StoredPayload(path, digest, stored.byte_count, False)
        with pytest.raises(ImmutableWriteError, match="identity is invalid"):
            store.verify(malformed)

    outside = StoredPayload(
        root / "outside.json",
        digest,
        stored.byte_count,
        False,
    )
    with pytest.raises(ImmutableWriteError, match="Cannot verify"):
        store.verify(outside)

    with monkeypatch.context() as patch:
        patch.setattr(
            storage_module,
            "safe_read_bytes",
            lambda *_args, **_kwargs: (_ for _ in ()).throw(
                GovernedFileError("forced read failure")
            ),
        )
        with pytest.raises(ImmutableWriteError, match="Cannot verify"):
            store.verify(stored)

    with monkeypatch.context() as patch:
        patch.setattr(
            store,
            "verify",
            lambda _stored: StoredPayload(
                root.parent / "outside.json",
                digest,
                stored.byte_count,
                False,
            ),
        )
        with pytest.raises(ImmutableWriteError, match="outside its project root"):
            store.project_relative_path(stored)


def test_identity_verification_rejects_forged_path_hash_and_read_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    store = ImmutableIdentityStore(root, root / "data/raw/yahoo/identities")
    stored = store.write("identity", b"payload")

    with pytest.raises(ImmutableWriteError, match="identity is invalid"):
        store.verify("identity", cast(StoredPayload, object()))
    with pytest.raises(ImmutableWriteError, match="path is invalid"):
        store.verify("different-identity", stored)
    with pytest.raises(ImmutableWriteError, match="verification failed"):
        store.verify(
            "identity",
            StoredPayload(stored.path, "B" * 64, stored.byte_count, False),
        )
    with monkeypatch.context() as patch:
        patch.setattr(
            storage_module,
            "safe_read_bytes",
            lambda *_args, **_kwargs: (_ for _ in ()).throw(
                GovernedFileError("forced identity read failure")
            ),
        )
        with pytest.raises(ImmutableWriteError, match="Cannot verify"):
            store.verify("identity", stored)


def test_payload_inventory_rejects_empty_extra_and_unsafe_entries(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")

    empty = ImmutablePayloadStore(root, root / "data/raw/empty")
    empty.base_path.mkdir(parents=True)
    with (
        pytest.raises(
            ImmutableWriteError,
            match="incomplete",
        ),
        empty.hold_inventory(),
    ):
        pass

    bad_directory = ImmutablePayloadStore(root, root / "data/raw/bad-directory")
    (bad_directory.base_path / "unexpected").mkdir(parents=True)
    with (
        pytest.raises(
            ImmutableWriteError,
            match="unapproved directory",
        ),
        bad_directory.hold_inventory(),
    ):
        pass

    bad_file = ImmutablePayloadStore(root, root / "data/raw/bad-file")
    bad_file.base_path.mkdir(parents=True)
    unexpected = bad_file.base_path / "unexpected.txt"
    unexpected.write_bytes(b"unexpected")
    with (
        pytest.raises(
            ImmutableWriteError,
            match="unapproved file",
        ),
        bad_file.hold_inventory(),
    ):
        pass

    outside = root / "outside-entry.bin"
    outside.write_bytes(b"outside")
    entry = GovernedDirectoryEntry(
        name=outside.name,
        path=outside,
        stat_result=os.lstat(outside),
    )
    with pytest.raises(ImmutableWriteError, match="escaped"):
        empty._verified_inventory((entry,))
    with monkeypatch.context() as patch:
        patch.setattr(storage_module, "is_reparse_stat", lambda _value: True)
        local_entry = GovernedDirectoryEntry(
            name=unexpected.name,
            path=unexpected,
            stat_result=os.lstat(unexpected),
        )
        with pytest.raises(ImmutableWriteError, match="reparse"):
            bad_file._verified_inventory((local_entry,))
    with monkeypatch.context() as patch:
        patch.setattr(storage_module, "is_reparse_stat", lambda _value: False)
        patch.setattr(stat_module, "S_ISDIR", lambda _mode: False)
        patch.setattr(stat_module, "S_ISREG", lambda _mode: False)
        local_entry = GovernedDirectoryEntry(
            name=unexpected.name,
            path=unexpected,
            stat_result=os.lstat(unexpected),
        )
        with pytest.raises(ImmutableWriteError, match="non-unique regular"):
            bad_file._verified_inventory((local_entry,))

    class FailingInventoryContext:
        def __enter__(self) -> tuple[GovernedDirectoryEntry, ...]:
            raise GovernedFileError("forced inventory failure")

        def __exit__(
            self,
            _exception_type: object,
            _exception: object,
            _traceback: object,
        ) -> None:
            return None

    def fail_inventory(*_args: object, **_kwargs: object) -> FailingInventoryContext:
        return FailingInventoryContext()

    with monkeypatch.context() as patch:
        patch.setattr(storage_module, "hold_governed_directory_inventory", fail_inventory)
        with (
            pytest.raises(
                ImmutableWriteError,
                match="Cannot hold",
            ),
            empty.hold_inventory(),
        ):
            pass


def test_manifest_serialization_store_and_reread_boundaries_fail_closed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    with pytest.raises(ImmutableWriteError, match="outside"):
        ImmutableManifestStore(root, root.parent / "outside-manifests")
    store = ImmutableManifestStore(root, root / "data/raw/yahoo/manifests")
    with pytest.raises(ImmutableWriteError, match="kind"):
        store._store("unapproved")
    with pytest.raises(ImmutableWriteError, match="type is not approved"):
        canonical_manifest_bytes(cast(YFinanceRequestManifest, object()))

    forged_request = _request_manifest().model_construct(request_manifest_id="bad identity")
    with pytest.raises(ImmutableWriteError, match="identity is invalid"):
        manifest_module._publication_identity(forged_request)
    forged_run = _run_manifest().model_copy(update={"run_id": "x" * 250})
    with pytest.raises(ImmutableWriteError, match="identity is invalid"):
        manifest_module._publication_identity(forged_run)

    with monkeypatch.context() as patch:
        patch.setattr(
            json,
            "dumps",
            lambda *_args, **_kwargs: (_ for _ in ()).throw(TypeError("forced")),
        )
        with pytest.raises(ImmutableWriteError, match="serialized canonically"):
            canonical_manifest_bytes(_request_manifest())

    request = _request_manifest()
    published = store.publish(request)
    malformed_publications: tuple[object, ...] = (
        object(),
        PublishedManifest(
            kind=cast(str, None),
            manifest_id=published.manifest_id,
            path=published.path,
            content_sha256=published.content_sha256,
            byte_count=published.byte_count,
            created=False,
        ),
        PublishedManifest(
            kind="unapproved",
            manifest_id=published.manifest_id,
            path=published.path,
            content_sha256=published.content_sha256,
            byte_count=published.byte_count,
            created=False,
        ),
        PublishedManifest(
            kind=published.kind,
            manifest_id="bad identity",
            path=published.path,
            content_sha256=published.content_sha256,
            byte_count=published.byte_count,
            created=False,
        ),
    )
    for malformed in malformed_publications:
        with pytest.raises(ImmutableWriteError, match="identity is invalid"):
            store.verify(cast(PublishedManifest, malformed))

    noncanonical_model = _request_manifest("XLK")
    canonical = json.loads(canonical_manifest_bytes(noncanonical_model))
    noncanonical = json.dumps(canonical, indent=2, sort_keys=False).encode("utf-8")
    stored_noncanonical = store._store(ManifestKind.REQUEST).write(
        noncanonical_model.request_manifest_id,
        noncanonical,
    )
    noncanonical_publication = PublishedManifest(
        kind=ManifestKind.REQUEST,
        manifest_id=noncanonical_model.request_manifest_id,
        path=stored_noncanonical.path,
        content_sha256=stored_noncanonical.content_sha256,
        byte_count=stored_noncanonical.byte_count,
        created=True,
    )
    with pytest.raises(ImmutableWriteError, match="not canonical"):
        store.verify(noncanonical_publication)

    invalid_model = _request_manifest("XLF")
    invalid_bytes = b"not-json"
    stored_invalid = store._store(ManifestKind.REQUEST).write(
        invalid_model.request_manifest_id,
        invalid_bytes,
    )
    invalid_publication = PublishedManifest(
        kind=ManifestKind.REQUEST,
        manifest_id=invalid_model.request_manifest_id,
        path=stored_invalid.path,
        content_sha256=stored_invalid.content_sha256,
        byte_count=stored_invalid.byte_count,
        created=True,
    )
    with pytest.raises(ImmutableWriteError, match="content is invalid"):
        store.verify(invalid_publication)


def test_publish_last_rejects_malformed_prerequisite_and_payload_collections(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    graph = _build_complete_graph(tmp_path)
    staged = graph.snapshot.model_copy(update={"publication_status": "STAGED"})
    with pytest.raises(ImmutableWriteError, match="requires a complete"):
        _publish_graph(graph, snapshot=staged)

    wrong_raw_store = ImmutablePayloadStore(
        graph.root,
        graph.root / "data/raw/yahoo/not-responses",
    )
    with pytest.raises(ImmutableWriteError, match="store identity"):
        graph.manifest_store.publish_snapshot_last(
            graph.snapshot,
            request_manifests=graph.request_manifests,
            source_manifests=graph.source_manifests,
            run_manifest=graph.run_manifest,
            quality_manifest=graph.quality_manifest,
            received_payloads=graph.received_payloads,
            selected_partitions=graph.selected_partitions,
            raw_store=wrong_raw_store,
        )

    with pytest.raises(ImmutableWriteError, match="request manifests are required"):
        _publish_graph(graph, request_manifests=())
    with pytest.raises(ImmutableWriteError, match="identities are duplicated"):
        _publish_graph(
            graph,
            request_manifests=(
                graph.request_manifests[0],
                graph.request_manifests[0],
                *graph.request_manifests[1:],
            ),
        )
    with pytest.raises(ImmutableWriteError, match="request manifest kind"):
        _publish_graph(
            graph,
            request_manifests=(graph.source_manifests[0],),
        )
    with pytest.raises(ImmutableWriteError, match="source manifests are required"):
        _publish_graph(graph, source_manifests=())
    with pytest.raises(ImmutableWriteError, match="run manifest kind"):
        graph.manifest_store.publish_snapshot_last(
            graph.snapshot,
            request_manifests=graph.request_manifests,
            source_manifests=graph.source_manifests,
            run_manifest=graph.quality_manifest,
            quality_manifest=graph.quality_manifest,
            received_payloads=graph.received_payloads,
            selected_partitions=graph.selected_partitions,
            raw_store=graph.raw_store,
        )
    with pytest.raises(ImmutableWriteError, match="quality manifest kind"):
        graph.manifest_store.publish_snapshot_last(
            graph.snapshot,
            request_manifests=graph.request_manifests,
            source_manifests=graph.source_manifests,
            run_manifest=graph.run_manifest,
            quality_manifest=graph.run_manifest,
            received_payloads=graph.received_payloads,
            selected_partitions=graph.selected_partitions,
            raw_store=graph.raw_store,
        )
    with pytest.raises(ImmutableWriteError, match="received payload identity"):
        _publish_graph(graph, received_payloads=(cast(StoredPayload, object()),))
    with pytest.raises(ImmutableWriteError, match="received payloads are duplicated"):
        _publish_graph(
            graph,
            received_payloads=(
                graph.received_payloads[0],
                graph.received_payloads[0],
            ),
        )
    with pytest.raises(ImmutableWriteError, match="received payloads are required"):
        _publish_graph(graph, received_payloads=())

    with monkeypatch.context() as patch:
        patch.setattr(
            graph.manifest_store,
            "_stage_publication",
            lambda _manifest: (graph.request_manifests[0], None),
        )
        with pytest.raises(ImmutableWriteError, match="invalid manifest kind"):
            _publish_graph(graph)


class _SingleUseSequence:
    """Expose one stable caller snapshot and reject a second source iteration."""

    def __init__(self, values: Sequence[object]) -> None:
        self._values = tuple(values)
        self.iterations = 0

    def __len__(self) -> int:
        return len(self._values)

    def __getitem__(self, index: int) -> object:
        return self._values[index]

    def __iter__(self) -> Iterator[object]:
        self.iterations += 1
        if self.iterations != 1:
            raise AssertionError("caller-owned sequence was iterated more than once")
        return iter(self._values)


@pytest.mark.parametrize(
    "collection_name",
    [
        "request_manifests",
        "source_manifests",
        "received_payloads",
        "selected_partitions",
    ],
)
def test_publish_last_freezes_each_caller_collection_once(
    tmp_path: Path,
    collection_name: str,
) -> None:
    graph = _build_complete_graph(tmp_path / collection_name)
    values = cast(Sequence[object], getattr(graph, collection_name))
    single_use = _SingleUseSequence(values)

    published = graph.manifest_store.publish_snapshot_last(
        graph.snapshot,
        request_manifests=(
            cast(Sequence[PublishedManifest], single_use)
            if collection_name == "request_manifests"
            else graph.request_manifests
        ),
        source_manifests=(
            cast(Sequence[PublishedManifest], single_use)
            if collection_name == "source_manifests"
            else graph.source_manifests
        ),
        run_manifest=graph.run_manifest,
        quality_manifest=graph.quality_manifest,
        received_payloads=(
            cast(Sequence[StoredPayload], single_use)
            if collection_name == "received_payloads"
            else graph.received_payloads
        ),
        selected_partitions=(
            cast(Sequence[StoredPayload], single_use)
            if collection_name == "selected_partitions"
            else graph.selected_partitions
        ),
        raw_store=graph.raw_store,
    )

    assert published.kind == ManifestKind.SNAPSHOT
    assert single_use.iterations == 1


def test_publish_last_normalizes_unhashable_identity_paths(
    tmp_path: Path,
) -> None:
    graph = _build_complete_graph(tmp_path)
    malformed_request = replace(
        graph.request_manifests[0],
        path=cast(Path, []),
    )
    malformed_source = replace(
        graph.source_manifests[0],
        path=cast(Path, []),
    )
    malformed_run = replace(
        graph.run_manifest,
        path=cast(Path, []),
    )
    malformed_quality = replace(
        graph.quality_manifest,
        path=cast(Path, []),
    )
    malformed_received = replace(
        graph.received_payloads[0],
        path=cast(Path, []),
    )
    malformed_selected = replace(
        graph.selected_partitions[0],
        path=cast(Path, []),
    )

    with pytest.raises(ImmutableWriteError, match="request manifest identity"):
        _publish_graph(
            graph,
            request_manifests=(malformed_request, *graph.request_manifests[1:]),
        )
    with pytest.raises(ImmutableWriteError, match="source manifest identity"):
        _publish_graph(
            graph,
            source_manifests=(malformed_source, *graph.source_manifests[1:]),
        )
    with pytest.raises(ImmutableWriteError, match="run manifest identity"):
        graph.manifest_store.publish_snapshot_last(
            graph.snapshot,
            request_manifests=graph.request_manifests,
            source_manifests=graph.source_manifests,
            run_manifest=malformed_run,
            quality_manifest=graph.quality_manifest,
            received_payloads=graph.received_payloads,
            selected_partitions=graph.selected_partitions,
            raw_store=graph.raw_store,
        )
    with pytest.raises(ImmutableWriteError, match="quality manifest identity"):
        _publish_graph(graph, quality_manifest=malformed_quality)
    with pytest.raises(ImmutableWriteError, match="received payload identity"):
        _publish_graph(
            graph,
            received_payloads=(malformed_received, *graph.received_payloads[1:]),
        )
    with pytest.raises(ImmutableWriteError, match="selected payload identity"):
        _publish_graph(
            graph,
            selected_partitions=(malformed_selected, *graph.selected_partitions[1:]),
        )

    assert not _snapshot_identity_path(graph).exists()


@pytest.mark.parametrize("inventory_name", ["manifest", "raw"])
@pytest.mark.parametrize("divergence", ["path-map", "filesystem-identity"])
def test_publish_last_rejects_outer_inner_inventory_map_divergence(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    inventory_name: str,
    divergence: str,
) -> None:
    graph = _build_complete_graph(tmp_path)
    original = graph.manifest_store._inventory_entry_identities
    target_call = 3 if inventory_name == "manifest" else 4
    calls = 0

    def divergent_identities(
        entries: Sequence[GovernedDirectoryEntry],
    ) -> dict[Path, tuple[int, int, int, int, int, int, int]]:
        nonlocal calls
        calls += 1
        observed = original(entries)
        if calls != target_call:
            return observed
        changed = dict(observed)
        path = next(iter(changed))
        if divergence == "path-map":
            changed.pop(path)
        else:
            identity = changed[path]
            changed[path] = (*identity[:-1], identity[-1] ^ 1)
        return changed

    monkeypatch.setattr(
        graph.manifest_store,
        "_inventory_entry_identities",
        divergent_identities,
    )

    with pytest.raises(
        ImmutableWriteError,
        match=rf"Snapshot {inventory_name} inventory changed before validation",
    ):
        _publish_graph(graph)

    assert not _snapshot_identity_path(graph).exists()


def test_request_source_graph_rejects_adversarial_cross_bindings(tmp_path: Path) -> None:
    graph = _build_complete_graph(tmp_path)
    requests = tuple(
        cast(YFinanceRequestManifest, graph.manifest_store._verified_model(item)[1])
        for item in graph.request_manifests
    )
    sources = tuple(
        cast(SourceManifest, graph.manifest_store._verified_model(item)[1])
        for item in graph.source_manifests
    )
    reconcile = graph.manifest_store._reconcile_request_source_graph

    with pytest.raises(ImmutableWriteError, match="core 19"):
        reconcile(
            graph.snapshot.model_copy(update={"universe_version_id": "other-universe"}),
            requests,
            sources,
        )
    with pytest.raises(ImmutableWriteError, match="cannot have a parent"):
        reconcile(
            graph.snapshot.model_copy(update={"parent_snapshot_id": "snapshot-parent"}),
            requests,
            sources,
        )

    wrong_run_requests = (_request_manifest(requests[0].symbol, run_id="other-run"), *requests[1:])
    with pytest.raises(ImmutableWriteError, match="request run identity"):
        reconcile(graph.snapshot, wrong_run_requests, sources)
    duplicate_requests = (
        requests[0],
        requests[1].model_copy(update={"request_manifest_id": requests[0].request_manifest_id}),
        *requests[2:],
    )
    with pytest.raises(ImmutableWriteError, match="request manifest identities"):
        reconcile(graph.snapshot, duplicate_requests, sources)

    first_source = sources[0]
    missing_request_source = first_source.model_copy(
        update={"request_or_document_identity": "request-not-supplied"}
    )
    with pytest.raises(ImmutableWriteError, match="does not reference"):
        reconcile(graph.snapshot, requests, (missing_request_source, *sources[1:]))
    wrong_run_source = first_source.model_copy(update={"run_id": "other-run"})
    with pytest.raises(ImmutableWriteError, match="source run identity"):
        reconcile(graph.snapshot, requests, (wrong_run_source, *sources[1:]))
    empty_source = first_source.model_copy(update={"byte_count": 0})
    with pytest.raises(ImmutableWriteError, match="no response bytes"):
        reconcile(graph.snapshot, requests, (empty_source, *sources[1:]))
    early_source = first_source.model_copy(
        update={
            "retrieval_started_at": STARTED - timedelta(seconds=2),
            "retrieval_time": STARTED - timedelta(seconds=1),
            "created_at": STARTED,
        }
    )
    with pytest.raises(ImmutableWriteError, match="precedes its request"):
        reconcile(graph.snapshot, requests, (early_source, *sources[1:]))
    late_source = first_source.model_copy(
        update={
            "retrieval_started_at": FINALIZED + timedelta(seconds=1),
            "retrieval_time": FINALIZED + timedelta(seconds=2),
            "created_at": FINALIZED + timedelta(seconds=2),
        }
    )
    with pytest.raises(ImmutableWriteError, match="follows publication"):
        reconcile(graph.snapshot, requests, (late_source, *sources[1:]))

    wrong_suffix = first_source.model_copy(
        update={
            "source_manifest_id": first_source.source_manifest_id.replace("invalid", "complete")
        }
    )
    with pytest.raises(ImmutableWriteError, match="attempt status"):
        reconcile(graph.snapshot, requests, (wrong_suffix, *sources[1:]))
    over_policy = first_source.model_copy(
        update={
            "source_manifest_id": first_source.source_manifest_id.replace("attempt-1", "attempt-4")
        }
    )
    with pytest.raises(ImmutableWriteError, match="exceeds"):
        reconcile(graph.snapshot, requests, (over_policy, *sources[1:]))

    last_request_id = requests[-1].request_manifest_id
    without_last = tuple(
        source for source in sources if source.request_or_document_identity != last_request_id
    )
    with pytest.raises(ImmutableWriteError, match="no received"):
        reconcile(graph.snapshot, requests, without_last)

    duplicate_attempt = first_source.model_copy(
        update={
            "source_manifest_id": first_source.source_manifest_id.replace("invalid", "partial"),
            "status": SourceManifestStatus.PARTIAL,
        }
    )
    with pytest.raises(ImmutableWriteError, match="attempt identities are duplicated"):
        reconcile(graph.snapshot, requests, (duplicate_attempt, *sources))

    first_request_id = requests[0].request_manifest_id
    without_first_complete = tuple(
        source
        for source in sources
        if not (
            source.request_or_document_identity == first_request_id
            and source.status is SourceManifestStatus.COMPLETE
        )
    )
    with pytest.raises(ImmutableWriteError, match="final complete"):
        reconcile(graph.snapshot, requests, without_first_complete)

    later_invalid = first_source.model_copy(
        update={
            "source_manifest_id": first_source.source_manifest_id.replace("attempt-1", "attempt-3")
        }
    )
    with pytest.raises(ImmutableWriteError, match="final complete"):
        reconcile(graph.snapshot, requests, (later_invalid, *sources))

    first_complete_index = next(
        index
        for index, source in enumerate(sources)
        if source.request_or_document_identity == first_request_id
        and source.status is SourceManifestStatus.COMPLETE
    )
    escaped_coverage = sources[first_complete_index].model_copy(
        update={
            "coverage_start": datetime(2026, 8, 26, 20, 0, tzinfo=UTC),
        }
    )
    escaped_sources = list(sources)
    escaped_sources[first_complete_index] = escaped_coverage
    with pytest.raises(ImmutableWriteError, match="coverage escapes"):
        reconcile(graph.snapshot, requests, tuple(escaped_sources))

    swapped_ids = list(graph.snapshot.source_manifest_ids)
    swapped_ids[0], swapped_ids[1] = swapped_ids[1], swapped_ids[0]
    with pytest.raises(ImmutableWriteError, match="selected sources"):
        reconcile(
            graph.snapshot.model_copy(update={"source_manifest_ids": tuple(swapped_ids)}),
            requests,
            sources,
        )
