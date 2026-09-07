"""Checkpoint 3D-minimal silver normalization tests (ADR 0011 Decision 6b)."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Literal, cast

import pytest
from typer.testing import CliRunner

import mrie.silver.reader as reader_module
from mrie.cli import app
from mrie.doctor import CheckStatus, collect_checks
from mrie.errors import SilverEvidenceError, SilverPublicationError
from mrie.settings import Settings, load_settings
from mrie.silver.manifests import (
    ADMISSION_LABELS,
    SilverPartition,
    SilverSnapshotManifest,
    canonical_silver_manifest_bytes,
    load_silver_snapshot_manifest,
    parse_silver_snapshot_manifest,
)
from mrie.silver.normalize import (
    FIELD_NAMES,
    build_observation_table,
    read_observation_table,
    serialize_observation_table,
)
from mrie.silver.publish import (
    SilverVerification,
    build_silver_snapshot,
    code_identity_from_git,
    silver_snapshot_id,
    verify_silver_snapshot,
)
from mrie.silver.quality import build_silver_quality_manifest
from mrie.silver.reader import load_raw_snapshot, manifest_identity_path
from mrie.sources.calendar import xnys_sessions
from mrie.sources.manifests import (
    ChildSnapshotManifest,
    DispositionCounts,
    ImmutableManifestStore,
    ManifestModel,
    QualityManifest,
    QualityRuleDetails,
    QualityRuleResult,
    QualityScope,
    SnapshotManifest,
    SnapshotPartition,
    YFinanceRequestManifest,
    canonical_manifest_bytes,
)
from mrie.sources.models import SourceManifest, SourceManifestStatus
from mrie.sources.storage import ImmutablePayloadStore
from mrie.sources.universe import CORE_UNIVERSE_SYMBOLS
from mrie.sources.verification import (
    RawVintageInventoryManifest,
    build_raw_union_inventory,
    build_raw_vintage_inventory,
    inventory_raw_tree,
    publish_versioned_raw_inventory,
    raw_inventory_file_identities,
)
from mrie.warehouse import migrate_database
from tests.support import create_governed_root

RUNNER = CliRunner()
SESSION_DATES: tuple[date, ...] = (
    date(2026, 8, 24),
    date(2026, 8, 25),
    date(2026, 8, 26),
    date(2026, 8, 27),
    date(2026, 8, 28),
)
RUN_ID = "c3b-synthetic-20260906"
RAW_SNAPSHOT_ID = f"snapshot-{RUN_ID}"
RETRIEVAL_STARTED = datetime(2026, 8, 31, 2, 36, tzinfo=UTC)
RETRIEVAL_TIME = datetime(2026, 8, 31, 2, 36, 30, tzinfo=UTC)
EVALUATED_AT = datetime(2026, 8, 31, 2, 39, 26, tzinfo=UTC)
CLOCK_START = datetime(2026, 9, 6, 12, 0, tzinfo=UTC)


def _bar_timestamp(session_date: date) -> int:
    return int(
        datetime(
            session_date.year, session_date.month, session_date.day, 13, 30, tzinfo=UTC
        ).timestamp()
    )


def _close(session_date: date) -> datetime:
    """Official XNYS close of one session in UTC (handles standard time and early closes)."""
    sessions = xnys_sessions(session_date, session_date)
    if len(sessions) != 1:
        raise AssertionError(f"{session_date} is not an XNYS session")
    return sessions[0].close_time


def chart_document(
    symbol: str,
    session_dates: tuple[date, ...],
    *,
    dividend_on: date | None = None,
    split_on: date | None = None,
    capital_gain_on: date | None = None,
    price_offset: float = 0.0,
    growth: float = 0.0,
    volume_scale: int = 1,
) -> dict[str, object]:
    count = len(session_dates)
    opens = [
        round((100.0 + index + price_offset) * (1.0 + growth) ** index, 6) for index in range(count)
    ]
    events: dict[str, object] = {}
    if dividend_on is not None:
        stamp = _bar_timestamp(dividend_on)
        events["dividends"] = {str(stamp): {"amount": 0.25, "date": stamp}}
    if split_on is not None:
        stamp = _bar_timestamp(split_on)
        events["splits"] = {
            str(stamp): {"date": stamp, "numerator": 2, "denominator": 1, "splitRatio": "2:1"}
        }
    if capital_gain_on is not None:
        stamp = _bar_timestamp(capital_gain_on)
        events["capitalGains"] = {str(stamp): {"amount": 0.5, "date": stamp}}
    result: dict[str, object] = {
        "meta": {
            "symbol": symbol,
            "currency": "USD",
            "instrumentType": "ETF",
            "exchangeTimezoneName": "America/New_York",
            "dataGranularity": "1d",
        },
        "timestamp": [_bar_timestamp(session_date) for session_date in session_dates],
        "indicators": {
            "quote": [
                {
                    "open": opens,
                    "high": [value + 2.0 for value in opens],
                    "low": [value - 1.0 for value in opens],
                    "close": [value + 1.0 for value in opens],
                    "volume": [(1_000_000 + index) * volume_scale for index in range(count)],
                }
            ],
            "adjclose": [{"adjclose": [value + 0.5 for value in opens]}],
        },
    }
    if events:
        result["events"] = events
    return {"chart": {"result": [result], "error": None}}


def chart_payload(document: dict[str, object]) -> bytes:
    return json.dumps(document, sort_keys=True, separators=(",", ":"), allow_nan=False).encode(
        "utf-8"
    )


def publish_synthetic_raw_snapshot(
    root: Path,
    *,
    symbols: tuple[str, ...] = ("XLK", "XLF", "SPY"),
    session_dates: tuple[date, ...] = SESSION_DATES,
    documents: dict[str, dict[str, object]] | None = None,
) -> str:
    """Publish a complete synthetic raw snapshot through the real immutable stores."""
    payload_store = ImmutablePayloadStore(root, Path("data/raw/yahoo/responses"))
    manifest_store = ImmutableManifestStore(root, Path("data/raw/yahoo/manifests"))
    partitions: list[SnapshotPartition] = []
    source_ids: list[str] = []
    for symbol in symbols:
        document = (
            documents[symbol]
            if documents is not None and symbol in documents
            else chart_document(
                symbol,
                session_dates,
                dividend_on=session_dates[-1] if symbol == "XLK" else None,
                split_on=session_dates[1] if symbol == "XLF" else None,
                capital_gain_on=session_dates[0] if symbol == "SPY" else None,
            )
        )
        payload = chart_payload(document)
        stored = payload_store.write(payload)
        request_id = f"request-{RUN_ID}-{symbol.lower()}"
        manifest_store.publish(
            YFinanceRequestManifest(
                request_manifest_id=request_id,
                run_id=RUN_ID,
                symbol=symbol,
                start=session_dates[0],
                end=session_dates[-1] + timedelta(days=1),
                read_timeout_seconds=10.0,
                max_response_bytes=25_000_000,
                max_attempts=3,
                max_requests_per_minute=6,
                safe_request_identity=f"https://query2.finance.yahoo.com/v8/finance/chart/{symbol}",
                requested_at=RETRIEVAL_STARTED,
                created_at=RETRIEVAL_STARTED,
            )
        )
        record_count = len(document_session_dates(document))
        source_id = f"source-{RUN_ID}-{symbol.lower()}-attempt-1-complete"
        manifest_store.publish(
            SourceManifest(
                source_manifest_id=source_id,
                source_name="Yahoo Finance via yfinance",
                source_version="1.7.0",
                source_type="VENDOR",
                request_or_document_identity=request_id,
                retrieval_started_at=RETRIEVAL_STARTED,
                retrieval_time=RETRIEVAL_TIME,
                coverage_start=_close(session_dates[0]),
                coverage_end=_close(session_dates[-1]),
                publication_time=None,
                content_sha256=stored.content_sha256,
                byte_count=stored.byte_count,
                record_count=record_count,
                source_schema_version="yahoo.finance.chart.v8.raw_json",
                schema_mapping_version="mrie.yfinance.v1",
                licensing_status="UNKNOWN",
                licensing_notes="Governed by the user-accepted ADR 0008 risk exception.",
                retention_constraints=("PROJECT_LOCAL_RESEARCH_ONLY",),
                run_id=RUN_ID,
                status=SourceManifestStatus.COMPLETE,
                created_at=RETRIEVAL_TIME,
            )
        )
        source_ids.append(source_id)
        partitions.append(
            SnapshotPartition(
                path=stored.path.relative_to(root).as_posix(),
                sha256=stored.content_sha256,
                byte_count=stored.byte_count,
                record_count=record_count,
                schema_version="yahoo.finance.chart.v8.raw_json",
                min_event_time=_close(session_dates[0]),
                max_event_time=_close(session_dates[-1]),
                min_availability_time=RETRIEVAL_TIME,
                max_availability_time=RETRIEVAL_TIME,
            )
        )
    records = len(symbols) * len(session_dates)
    quality = QualityManifest(
        quality_manifest_id=f"quality-{RUN_ID}",
        run_id=RUN_ID,
        snapshot_id=RAW_SNAPSHOT_ID,
        evaluated_at=EVALUATED_AT,
        data_cutoff_at=_close(session_dates[-1]),
        scope=QualityScope(
            dataset="synthetic_raw",
            fields=("open", "close"),
            instruments=symbols,
            session_dates=session_dates,
        ),
        expected_record_count=records,
        observed_record_count=records,
        disposition_counts=DispositionCounts(
            ACCEPT=0, ACCEPT_WITH_WARNING=records, QUARANTINE=0, REJECT=0
        ),
        flag_counts=(),
        rule_results=(
            QualityRuleResult(
                rule_id="availability.inferred",
                status="WARN",
                affected_count=records,
                details=QualityRuleDetails(summary="synthetic"),
            ),
        ),
        thresholds_fingerprint="synthetic",
        exceptions=(),
        final_state="WARN",
    )
    manifest_store.publish(quality)
    manifest_store.publish(
        SnapshotManifest(
            snapshot_id=RAW_SNAPSHOT_ID,
            run_id=RUN_ID,
            code_identity="synthetic-acquisition",
            configuration_fingerprint="synthetic",
            data_cutoff_at=_close(session_dates[-1]),
            decision_eligible_at=EVALUATED_AT,
            universe_version_id="mrie.core19.v1",
            source_manifest_ids=tuple(source_ids),
            partitions=tuple(partitions),
            quality_manifest_id=quality.quality_manifest_id,
            quality_state="WARN",
            publication_status="COMPLETE",
            created_at=EVALUATED_AT,
        )
    )
    return RAW_SNAPSHOT_ID


def document_session_dates(document: dict[str, object]) -> list[int]:
    chart = document["chart"]
    assert type(chart) is dict
    result = chart["result"][0]
    assert type(result) is dict
    timestamps = result["timestamp"]
    assert type(timestamps) is list
    return timestamps


def synthetic_settings(root: Path) -> Settings:
    return load_settings(root=root, environment={}, expected_root=None)


class Clock:
    def __init__(self, start: datetime = CLOCK_START) -> None:
        self.value = start

    def __call__(self) -> datetime:
        observed = self.value
        self.value += timedelta(seconds=1)
        return observed


@pytest.fixture
def raw_root(tmp_path: Path) -> Path:
    root = create_governed_root(
        tmp_path / "project",
        synthetic_rehearsal=True,
    )
    (root / "requirements.lock").write_bytes(b"synthetic lock\n")
    publish_synthetic_raw_snapshot(root)
    return root


def _publish_three_vintage_raw_lineage(
    root: Path,
) -> tuple[str, str, tuple[RawVintageInventoryManifest, ...]]:
    """Publish a full core-19 root and two children in non-lineage name order."""
    publish_synthetic_raw_snapshot(root, symbols=CORE_UNIVERSE_SYMBOLS)
    raw = root / "data/raw/yahoo"
    store = ImmutableManifestStore(root, Path("data/raw/yahoo/manifests"))
    initial_path = manifest_identity_path(raw, "snapshots", RAW_SNAPSHOT_ID)
    initial_payload = initial_path.read_bytes()
    initial = SnapshotManifest.model_validate_json(initial_payload, strict=False)
    quality_path = manifest_identity_path(raw, "quality", initial.quality_manifest_id or "")
    initial_quality = QualityManifest.model_validate_json(quality_path.read_bytes(), strict=False)
    baseline_entries, baseline_findings = inventory_raw_tree(root, raw)
    assert baseline_findings == ()
    baseline = build_raw_vintage_inventory(
        inventory_id="raw-inventory-m-root",
        snapshot_id=RAW_SNAPSHOT_ID,
        snapshot_manifest_sha256=hashlib.sha256(initial_payload).hexdigest().upper(),
        entries=raw_inventory_file_identities(baseline_entries),
    )
    baseline_union = build_raw_union_inventory(
        union_inventory_id="raw-union-reader-baseline",
        vintages=(baseline,),
    )
    publish_versioned_raw_inventory(
        root,
        Path("data/manifests/raw-inventory"),
        raw_path=raw,
        activation_mode="SYNTHETIC_REHEARSAL",
        vintages=(baseline,),
        union=baseline_union,
    )

    second_id = "snapshot-z-second"
    second_quality = initial_quality.model_copy(
        update={
            "quality_manifest_id": "quality-z-second",
            "snapshot_id": second_id,
        }
    )
    store.publish(second_quality)
    second = ChildSnapshotManifest(
        snapshot_id=second_id,
        parent_snapshot_id=RAW_SNAPSHOT_ID,
        run_id=initial.run_id,
        code_identity=initial.code_identity,
        configuration_fingerprint=initial.configuration_fingerprint,
        data_cutoff_at=initial.data_cutoff_at,
        decision_eligible_at=initial.decision_eligible_at,
        universe_version_id=initial.universe_version_id,
        source_manifest_ids=initial.source_manifest_ids,
        partitions=initial.partitions,
        quality_manifest_id=second_quality.quality_manifest_id,
        quality_state=cast(
            Literal["PASS", "WARN", "DATA_INSUFFICIENT"],
            second_quality.final_state,
        ),
        created_at=initial.created_at,
        parent_snapshot_manifest_sha256=baseline.snapshot_manifest_sha256,
        attempt_ledger_summary_id="attempt-summary-z-second",
        attempt_ledger_summary_sha256="A" * 64,
        attempt_ledger_summary_byte_count=1,
        attempt_plan_sha256="B" * 64,
    )
    second_payload = canonical_manifest_bytes(second)
    second_path = manifest_identity_path(raw, "child-snapshots", second_id)
    second_path.parent.mkdir(parents=True)
    second_path.write_bytes(second_payload)
    second_entries, second_findings = inventory_raw_tree(root, raw)
    assert second_findings == ()
    baseline_paths = {entry.relative_path for entry in baseline_entries}
    second_vintage = build_raw_vintage_inventory(
        inventory_id="raw-inventory-z-second",
        snapshot_id=second_id,
        snapshot_manifest_sha256=hashlib.sha256(second_payload).hexdigest().upper(),
        entries=raw_inventory_file_identities(
            tuple(entry for entry in second_entries if entry.relative_path not in baseline_paths)
        ),
    )

    third_id = "snapshot-a-third"
    third_quality = initial_quality.model_copy(
        update={
            "quality_manifest_id": "quality-a-third",
            "snapshot_id": third_id,
        }
    )
    store.publish(third_quality)
    third = second.model_copy(
        update={
            "snapshot_id": third_id,
            "parent_snapshot_id": second_id,
            "quality_manifest_id": third_quality.quality_manifest_id,
            "parent_snapshot_manifest_sha256": second_vintage.snapshot_manifest_sha256,
            "attempt_ledger_summary_id": "attempt-summary-a-third",
            "attempt_ledger_summary_sha256": "C" * 64,
            "attempt_plan_sha256": "D" * 64,
        }
    )
    third_payload = canonical_manifest_bytes(third)
    third_path = manifest_identity_path(raw, "child-snapshots", third_id)
    third_path.parent.mkdir(parents=True)
    third_path.write_bytes(third_payload)
    third_entries, third_findings = inventory_raw_tree(root, raw)
    assert third_findings == ()
    prior_paths = {entry.relative_path for entry in second_entries}
    third_vintage = build_raw_vintage_inventory(
        inventory_id="raw-inventory-a-third",
        snapshot_id=third_id,
        snapshot_manifest_sha256=hashlib.sha256(third_payload).hexdigest().upper(),
        entries=raw_inventory_file_identities(
            tuple(entry for entry in third_entries if entry.relative_path not in prior_paths)
        ),
    )
    vintages = (third_vintage, baseline, second_vintage)
    union = build_raw_union_inventory(
        union_inventory_id="raw-union-three-vintage-reader",
        vintages=vintages,
    )
    publish_versioned_raw_inventory(
        root,
        Path("data/manifests/raw-inventory"),
        raw_path=raw,
        activation_mode="SYNTHETIC_REHEARSAL",
        vintages=vintages,
        union=union,
    )
    return second_id, third_id, vintages


def test_reader_loads_verifies_and_orders_the_synthetic_snapshot(raw_root: Path) -> None:
    evidence = load_raw_snapshot(raw_root, Path("data/raw/yahoo"), RAW_SNAPSHOT_ID)
    assert [instrument.symbol for instrument in evidence.instruments] == ["XLK", "XLF", "SPY"]
    assert evidence.session_dates == SESSION_DATES
    assert len(evidence.sessions) == 5
    assert evidence.sessions[-1].close_time == _close(SESSION_DATES[-1])
    assert evidence.manifest_path.startswith("data/raw/yahoo/manifests/snapshots/")
    assert len(evidence.manifest_sha256) == 64
    xlk = evidence.instruments[0]
    assert xlk.parsed.records[-1].cash_distribution == Decimal("0.25")
    assert evidence.instruments[1].parsed.records[1].split_factor == Decimal(2)
    assert evidence.instruments[2].parsed.records[0].capital_gains == Decimal("0.5")


def test_reader_resolves_child_of_child_from_non_lineage_inventory_order(
    tmp_path: Path,
) -> None:
    root = create_governed_root(
        tmp_path / "project",
        synthetic_rehearsal=True,
    )
    second_id, third_id, _vintages = _publish_three_vintage_raw_lineage(root)

    third = load_raw_snapshot(root, Path("data/raw/yahoo"), third_id)
    second = load_raw_snapshot(root, Path("data/raw/yahoo"), second_id)

    assert isinstance(third.manifest, ChildSnapshotManifest)
    assert third.manifest.parent_snapshot_id == second_id
    assert tuple(item.symbol for item in third.instruments) == CORE_UNIVERSE_SYMBOLS
    assert isinstance(second.manifest, ChildSnapshotManifest)
    assert second.manifest.parent_snapshot_id == RAW_SNAPSHOT_ID


def test_reader_rejects_a_hard_link_on_later_vintage_evidence(tmp_path: Path) -> None:
    root = create_governed_root(
        tmp_path / "project",
        synthetic_rehearsal=True,
    )
    _second_id, third_id, vintages = _publish_three_vintage_raw_lineage(root)
    third_vintage = next(vintage for vintage in vintages if vintage.snapshot_id == third_id)
    aliased_entry = next(
        entry
        for entry in third_vintage.entries
        if "/manifests/child-snapshots/" not in f"/{entry.relative_path}"
    )
    os.link(root / Path(aliased_entry.relative_path), root / "later-vintage-alias.json")

    with pytest.raises(SilverEvidenceError, match="active inventory does not verify"):
        load_raw_snapshot(root, Path("data/raw/yahoo"), third_id)


def test_reader_rejects_an_active_branch_even_when_every_file_is_manifested(
    tmp_path: Path,
) -> None:
    root = create_governed_root(
        tmp_path / "project",
        synthetic_rehearsal=True,
    )
    _second_id, third_id, vintages = _publish_three_vintage_raw_lineage(root)
    raw = root / "data/raw/yahoo"
    initial_path = manifest_identity_path(raw, "snapshots", RAW_SNAPSHOT_ID)
    initial_payload = initial_path.read_bytes()
    third_path = manifest_identity_path(raw, "child-snapshots", third_id)
    third = ChildSnapshotManifest.model_validate_json(third_path.read_bytes(), strict=False)
    branch = third.model_copy(
        update={
            "snapshot_id": "snapshot-branch",
            "parent_snapshot_id": RAW_SNAPSHOT_ID,
            "parent_snapshot_manifest_sha256": hashlib.sha256(initial_payload).hexdigest().upper(),
            "attempt_ledger_summary_id": "attempt-summary-branch",
        }
    )
    branch_payload = canonical_manifest_bytes(branch)
    branch_path = manifest_identity_path(raw, "child-snapshots", branch.snapshot_id)
    branch_path.parent.mkdir(parents=True)
    branch_path.write_bytes(branch_payload)
    branch_vintage = build_raw_vintage_inventory(
        inventory_id="raw-inventory-branch",
        snapshot_id=branch.snapshot_id,
        snapshot_manifest_sha256=hashlib.sha256(branch_payload).hexdigest().upper(),
        entries=raw_inventory_file_identities(
            tuple(
                entry
                for entry in inventory_raw_tree(root, raw)[0]
                if entry.relative_path == branch_path.relative_to(root).as_posix()
            )
        ),
    )
    branched_vintages = (*vintages, branch_vintage)
    union = build_raw_union_inventory(
        union_inventory_id="raw-union-branched-reader",
        vintages=branched_vintages,
    )
    publish_versioned_raw_inventory(
        root,
        Path("data/manifests/raw-inventory"),
        raw_path=raw,
        activation_mode="SYNTHETIC_REHEARSAL",
        vintages=branched_vintages,
        union=union,
    )

    with pytest.raises(SilverEvidenceError, match="contains a branch"):
        load_raw_snapshot(root, Path("data/raw/yahoo"), third_id)


def test_reader_rejects_incomplete_child_and_verifies_exact_parent_binding(
    raw_root: Path,
) -> None:
    raw = raw_root / "data/raw/yahoo"
    parent_path = manifest_identity_path(raw, "snapshots", RAW_SNAPSHOT_ID)
    parent_payload = parent_path.read_bytes()
    parent = SnapshotManifest.model_validate_json(parent_payload, strict=False)
    parent_quality_path = manifest_identity_path(raw, "quality", parent.quality_manifest_id or "")
    parent_quality = QualityManifest.model_validate_json(
        parent_quality_path.read_bytes(), strict=False
    )

    child_snapshot_id = "snapshot-ir-i1-synthetic-child"
    child_quality = parent_quality.model_copy(
        update={
            "quality_manifest_id": "quality-ir-i1-synthetic-child",
            "snapshot_id": child_snapshot_id,
        }
    )
    assert child_quality.final_state == "WARN"
    ImmutableManifestStore(raw_root, Path("data/raw/yahoo/manifests")).publish(child_quality)
    child = ChildSnapshotManifest(
        snapshot_id=child_snapshot_id,
        parent_snapshot_id=RAW_SNAPSHOT_ID,
        run_id=parent.run_id,
        code_identity=parent.code_identity,
        configuration_fingerprint=parent.configuration_fingerprint,
        data_cutoff_at=parent.data_cutoff_at,
        decision_eligible_at=parent.decision_eligible_at,
        universe_version_id=parent.universe_version_id,
        source_manifest_ids=parent.source_manifest_ids,
        partitions=parent.partitions,
        quality_manifest_id=child_quality.quality_manifest_id,
        quality_state="WARN",
        created_at=parent.created_at,
        parent_snapshot_manifest_sha256=hashlib.sha256(parent_payload).hexdigest().upper(),
        attempt_ledger_summary_id="attempt-summary-ir-i1-synthetic-child",
        attempt_ledger_summary_sha256="A" * 64,
        attempt_ledger_summary_byte_count=1,
        attempt_plan_sha256="B" * 64,
    )
    child_path = manifest_identity_path(raw, "child-snapshots", child_snapshot_id)
    child_path.parent.mkdir(parents=True)
    child_path.write_bytes(canonical_manifest_bytes(child))

    with pytest.raises(SilverEvidenceError, match="not discoverable without an active inventory"):
        load_raw_snapshot(raw_root, Path("data/raw/yahoo"), child_snapshot_id)

    forged = child.model_copy(update={"parent_snapshot_manifest_sha256": "C" * 64})
    child_path.write_bytes(canonical_manifest_bytes(forged))
    with pytest.raises(SilverEvidenceError, match="does not reconcile to its complete parent"):
        load_raw_snapshot(raw_root, Path("data/raw/yahoo"), child_snapshot_id)


def test_active_inventory_child_still_requires_exact_ordered_core19(raw_root: Path) -> None:
    raw = raw_root / "data/raw/yahoo"
    baseline_entries, baseline_findings = inventory_raw_tree(raw_root, raw)
    assert baseline_findings == ()
    parent_path = manifest_identity_path(raw, "snapshots", RAW_SNAPSHOT_ID)
    parent_payload = parent_path.read_bytes()
    parent = SnapshotManifest.model_validate_json(parent_payload, strict=False)
    baseline = build_raw_vintage_inventory(
        inventory_id=f"raw-inventory-{RAW_SNAPSHOT_ID}",
        snapshot_id=RAW_SNAPSHOT_ID,
        snapshot_manifest_sha256=hashlib.sha256(parent_payload).hexdigest().upper(),
        entries=raw_inventory_file_identities(baseline_entries),
    )
    baseline_union = build_raw_union_inventory(
        union_inventory_id="raw-union-active-incomplete-baseline",
        vintages=(baseline,),
    )
    publish_versioned_raw_inventory(
        raw_root,
        Path("data/manifests/raw-inventory"),
        raw_path=raw,
        activation_mode="SYNTHETIC_REHEARSAL",
        vintages=(baseline,),
        union=baseline_union,
    )
    parent_quality_path = manifest_identity_path(raw, "quality", parent.quality_manifest_id or "")
    parent_quality = QualityManifest.model_validate_json(
        parent_quality_path.read_bytes(), strict=False
    )

    child_snapshot_id = "snapshot-ir-i1-active-incomplete-child"
    child_quality = parent_quality.model_copy(
        update={
            "quality_manifest_id": "quality-ir-i1-active-incomplete-child",
            "snapshot_id": child_snapshot_id,
        }
    )
    ImmutableManifestStore(raw_root, Path("data/raw/yahoo/manifests")).publish(child_quality)
    child = ChildSnapshotManifest(
        snapshot_id=child_snapshot_id,
        parent_snapshot_id=RAW_SNAPSHOT_ID,
        run_id=parent.run_id,
        code_identity=parent.code_identity,
        configuration_fingerprint=parent.configuration_fingerprint,
        data_cutoff_at=parent.data_cutoff_at,
        decision_eligible_at=parent.decision_eligible_at,
        universe_version_id=parent.universe_version_id,
        source_manifest_ids=parent.source_manifest_ids,
        partitions=parent.partitions,
        quality_manifest_id=child_quality.quality_manifest_id,
        quality_state="WARN",
        created_at=parent.created_at,
        parent_snapshot_manifest_sha256=hashlib.sha256(parent_payload).hexdigest().upper(),
        attempt_ledger_summary_id="attempt-summary-ir-i1-active-incomplete-child",
        attempt_ledger_summary_sha256="A" * 64,
        attempt_ledger_summary_byte_count=1,
        attempt_plan_sha256="B" * 64,
    )
    child_path = manifest_identity_path(raw, "child-snapshots", child_snapshot_id)
    child_path.parent.mkdir(parents=True)
    child_payload = canonical_manifest_bytes(child)
    child_path.write_bytes(child_payload)
    all_entries, all_findings = inventory_raw_tree(raw_root, raw)
    assert all_findings == ()
    baseline_paths = {entry.relative_path for entry in baseline_entries}
    child_vintage = build_raw_vintage_inventory(
        inventory_id=f"raw-inventory-{child_snapshot_id}",
        snapshot_id=child_snapshot_id,
        snapshot_manifest_sha256=hashlib.sha256(child_payload).hexdigest().upper(),
        entries=raw_inventory_file_identities(
            tuple(entry for entry in all_entries if entry.relative_path not in baseline_paths)
        ),
    )
    union = build_raw_union_inventory(
        union_inventory_id="raw-union-active-incomplete-child",
        vintages=(baseline, child_vintage),
    )
    publish_versioned_raw_inventory(
        raw_root,
        Path("data/manifests/raw-inventory"),
        raw_path=raw,
        activation_mode="SYNTHETIC_REHEARSAL",
        vintages=(baseline, child_vintage),
        union=union,
    )

    with pytest.raises(SilverEvidenceError, match="exact ordered core-19"):
        load_raw_snapshot(raw_root, Path("data/raw/yahoo"), child_snapshot_id)


def test_reader_refuses_snapshot_identity_present_in_both_namespaces(raw_root: Path) -> None:
    raw = raw_root / "data/raw/yahoo"
    original = manifest_identity_path(raw, "snapshots", RAW_SNAPSHOT_ID)
    duplicate = manifest_identity_path(raw, "child-snapshots", RAW_SNAPSHOT_ID)
    duplicate.parent.mkdir(parents=True)
    duplicate.write_bytes(original.read_bytes())

    with pytest.raises(SilverEvidenceError, match="ambiguous across snapshot namespaces"):
        load_raw_snapshot(raw_root, Path("data/raw/yahoo"), RAW_SNAPSHOT_ID)


def test_reader_rejects_missing_tampered_and_misaligned_evidence(
    raw_root: Path, tmp_path: Path
) -> None:
    raw = Path("data/raw/yahoo")
    with pytest.raises(SilverEvidenceError, match="could not be read safely"):
        load_raw_snapshot(raw_root, raw, "snapshot-absent")
    with pytest.raises(SilverEvidenceError, match="raw path is unavailable"):
        load_raw_snapshot(raw_root, Path("data/raw/missing"), RAW_SNAPSHOT_ID)

    payloads = sorted((raw_root / "data/raw/yahoo/responses").rglob("*.json"))
    target = payloads[0]
    original = target.read_bytes()
    target.write_bytes(original.replace(b'"currency":"USD"', b'"currency":"EUR"'))
    with pytest.raises(SilverEvidenceError, match="does not match its record"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)
    target.write_bytes(original)

    manifest_path = manifest_identity_path(
        raw_root / "data/raw/yahoo", "snapshots", RAW_SNAPSHOT_ID
    )
    canonical = manifest_path.read_bytes()
    manifest_path.write_bytes(canonical + b"\n")
    with pytest.raises(SilverEvidenceError, match="not canonical"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)
    manifest_path.write_bytes(
        canonical.replace(b'"snapshot_id":"snapshot-', b'"snapshot_id":"snapshot-x')
    )
    with pytest.raises(SilverEvidenceError, match=r"foreign identity|invalid|not canonical"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)
    manifest_path.write_bytes(b"{")
    with pytest.raises(SilverEvidenceError, match="is invalid"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)
    manifest_path.write_bytes(canonical)

    misaligned_root = create_governed_root(tmp_path / "misaligned")
    publish_synthetic_raw_snapshot(
        misaligned_root,
        documents={"SPY": chart_document("SPY", SESSION_DATES[:4])},
    )
    with pytest.raises(SilverEvidenceError, match="not aligned"):
        load_raw_snapshot(misaligned_root, raw, RAW_SNAPSHOT_ID)

    gap_root = create_governed_root(tmp_path / "gap")
    gap_dates = (SESSION_DATES[0], SESSION_DATES[2], SESSION_DATES[4])
    publish_synthetic_raw_snapshot(gap_root, session_dates=gap_dates)
    with pytest.raises(SilverEvidenceError, match="complete XNYS window"):
        load_raw_snapshot(gap_root, raw, RAW_SNAPSHOT_ID)


def test_reader_member_manifests_fail_closed_on_read_parse_identity_and_canonicality(
    raw_root: Path,
) -> None:
    raw = Path("data/raw/yahoo")
    snapshot_path = manifest_identity_path(raw_root / raw, "snapshots", RAW_SNAPSHOT_ID)
    snapshot = SnapshotManifest.model_validate_json(snapshot_path.read_bytes(), strict=False)
    source_id = snapshot.source_manifest_ids[0]
    source_path = manifest_identity_path(raw_root / raw, "sources", source_id)
    original = source_path.read_bytes()
    source = SourceManifest.model_validate_json(original, strict=False)

    source_path.unlink()
    with pytest.raises(SilverEvidenceError, match="could not be read safely"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)

    source_path.write_bytes(b"{")
    with pytest.raises(SilverEvidenceError, match="is invalid"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)

    foreign = source.model_copy(update={"source_manifest_id": "source-foreign"})
    source_path.write_bytes(canonical_manifest_bytes(foreign))
    with pytest.raises(SilverEvidenceError, match="has a foreign identity"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)

    source_path.write_bytes(original + b"\n")
    with pytest.raises(SilverEvidenceError, match="is not canonical"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)


def test_reader_wraps_manifest_revalidation_and_rejects_unsupported_models(
    raw_root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    raw = Path("data/raw/yahoo")

    def reject_source_revalidation(manifest: ManifestModel) -> bytes:
        if type(manifest) is SourceManifest:
            raise SilverEvidenceError("injected source revalidation failure")
        return canonical_manifest_bytes(manifest)

    monkeypatch.setattr(reader_module, "canonical_manifest_bytes", reject_source_revalidation)
    with pytest.raises(SilverEvidenceError, match=r"raw sources manifest.*failed revalidation"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)

    def reject_snapshot_revalidation(manifest: ManifestModel) -> bytes:
        if type(manifest) is SnapshotManifest:
            raise SilverEvidenceError("injected snapshot revalidation failure")
        return canonical_manifest_bytes(manifest)

    monkeypatch.setattr(reader_module, "canonical_manifest_bytes", reject_snapshot_revalidation)
    with pytest.raises(SilverEvidenceError, match=r"raw snapshots manifest.*failed revalidation"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)

    with pytest.raises(SilverEvidenceError, match="Unsupported raw manifest type"):
        reader_module._as_manifest_model(synthetic_settings(raw_root))


def test_reader_rejects_unreadable_snapshot_candidate_and_nonroot_v1_snapshot(
    raw_root: Path,
) -> None:
    raw = Path("data/raw/yahoo")
    unreadable = manifest_identity_path(
        raw_root / raw,
        "snapshots",
        "snapshot-directory-entry",
    )
    unreadable.mkdir(parents=True)
    with pytest.raises(SilverEvidenceError, match="could not be read safely"):
        load_raw_snapshot(raw_root, raw, "snapshot-directory-entry")

    snapshot_path = manifest_identity_path(raw_root / raw, "snapshots", RAW_SNAPSHOT_ID)
    snapshot = SnapshotManifest.model_validate_json(snapshot_path.read_bytes(), strict=False)
    nonroot = snapshot.model_copy(update={"parent_snapshot_id": "snapshot-foreign-parent"})
    snapshot_path.write_bytes(canonical_manifest_bytes(nonroot))
    with pytest.raises(SilverEvidenceError, match="does not terminate at an initial root"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)


def test_active_lineage_verifier_rejects_rebinding_gaps_extra_roots_and_orphans(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(
        tmp_path / "project",
        synthetic_rehearsal=True,
    )
    second_id, third_id, vintages = _publish_three_vintage_raw_lineage(root)
    raw = root / "data/raw/yahoo"
    by_snapshot = {vintage.snapshot_id: vintage for vintage in vintages}
    baseline = by_snapshot[RAW_SNAPSHOT_ID]
    third_vintage = by_snapshot[third_id]

    rebound = replace(third_vintage, snapshot_manifest_sha256="0" * 64)
    with pytest.raises(SilverEvidenceError, match="repeats or rebinds"):
        reader_module._verify_active_snapshot_lineage(
            root,
            raw,
            (rebound,),
            target_snapshot_id=third_id,
            target_snapshot_sha256=third_vintage.snapshot_manifest_sha256,
        )

    with pytest.raises(SilverEvidenceError, match="contains a gap or wrong hash"):
        reader_module._verify_active_snapshot_lineage(
            root,
            raw,
            (third_vintage,),
            target_snapshot_id=third_id,
            target_snapshot_sha256=third_vintage.snapshot_manifest_sha256,
        )

    initial_path = manifest_identity_path(raw, "snapshots", RAW_SNAPSHOT_ID)
    initial_payload = initial_path.read_bytes()
    initial = SnapshotManifest.model_validate_json(initial_payload, strict=False)
    independent_id = "snapshot-independent-root"
    independent = initial.model_copy(update={"snapshot_id": independent_id})
    independent_payload = canonical_manifest_bytes(independent)
    independent_path = manifest_identity_path(raw, "snapshots", independent_id)
    independent_path.parent.mkdir(parents=True, exist_ok=True)
    independent_path.write_bytes(independent_payload)
    independent_vintage = replace(
        baseline,
        inventory_id="raw-inventory-independent-root",
        snapshot_id=independent_id,
        snapshot_manifest_sha256=hashlib.sha256(independent_payload).hexdigest().upper(),
    )
    with pytest.raises(SilverEvidenceError, match="no unique initial root"):
        reader_module._verify_active_snapshot_lineage(
            root,
            raw,
            (baseline, independent_vintage),
            target_snapshot_id=RAW_SNAPSHOT_ID,
            target_snapshot_sha256=baseline.snapshot_manifest_sha256,
        )

    nonroot_payload = b"synthetic-nonroot-v1"
    nonroot = initial.model_copy(update={"parent_snapshot_id": "snapshot-foreign-parent"})
    nonroot_vintage = replace(
        baseline,
        snapshot_manifest_sha256=hashlib.sha256(nonroot_payload).hexdigest().upper(),
    )

    def load_nonroot_v1(
        _root: Path,
        _raw_path: Path,
        snapshot_id: str,
        *,
        lineage_ids: frozenset[str] = frozenset(),
    ) -> tuple[
        SnapshotManifest | ChildSnapshotManifest,
        bytes,
        str,
        tuple[tuple[str, str], ...],
    ]:
        del lineage_ids
        digest = hashlib.sha256(nonroot_payload).hexdigest().upper()
        return nonroot, nonroot_payload, "snapshots", ((snapshot_id, digest),)

    with monkeypatch.context() as context:
        context.setattr(reader_module, "_load_snapshot_manifest", load_nonroot_v1)
        with pytest.raises(SilverEvidenceError, match="non-root v1 snapshot"):
            reader_module._verify_active_snapshot_lineage(
                root,
                raw,
                (nonroot_vintage,),
                target_snapshot_id=RAW_SNAPSHOT_ID,
                target_snapshot_sha256=nonroot_vintage.snapshot_manifest_sha256,
            )

    second_path = manifest_identity_path(raw, "child-snapshots", second_id)
    third_path = manifest_identity_path(raw, "child-snapshots", third_id)
    second = ChildSnapshotManifest.model_validate_json(second_path.read_bytes(), strict=False)
    third = ChildSnapshotManifest.model_validate_json(third_path.read_bytes(), strict=False)
    fake_payloads = {
        RAW_SNAPSHOT_ID: b"synthetic-root",
        second_id: b"synthetic-second",
        third_id: b"synthetic-third",
    }
    fake_manifests: dict[str, SnapshotManifest | ChildSnapshotManifest] = {
        RAW_SNAPSHOT_ID: initial,
        second_id: second.model_copy(
            update={
                "parent_snapshot_id": third_id,
                "parent_snapshot_manifest_sha256": hashlib.sha256(fake_payloads[third_id])
                .hexdigest()
                .upper(),
            }
        ),
        third_id: third.model_copy(
            update={
                "parent_snapshot_id": second_id,
                "parent_snapshot_manifest_sha256": hashlib.sha256(fake_payloads[second_id])
                .hexdigest()
                .upper(),
            }
        ),
    }
    orphan_vintages = tuple(
        replace(
            vintage,
            snapshot_manifest_sha256=hashlib.sha256(fake_payloads[vintage.snapshot_id])
            .hexdigest()
            .upper(),
        )
        for vintage in vintages
    )

    def load_orphaned_cycle(
        _root: Path,
        _raw_path: Path,
        snapshot_id: str,
        *,
        lineage_ids: frozenset[str] = frozenset(),
    ) -> tuple[
        SnapshotManifest | ChildSnapshotManifest,
        bytes,
        str,
        tuple[tuple[str, str], ...],
    ]:
        del lineage_ids
        manifest = fake_manifests[snapshot_id]
        payload = fake_payloads[snapshot_id]
        kind = "snapshots" if type(manifest) is SnapshotManifest else "child-snapshots"
        digest = hashlib.sha256(payload).hexdigest().upper()
        return manifest, payload, kind, ((snapshot_id, digest),)

    with monkeypatch.context() as context:
        context.setattr(reader_module, "_load_snapshot_manifest", load_orphaned_cycle)
        with pytest.raises(SilverEvidenceError, match="contains a gap or orphan"):
            reader_module._verify_active_snapshot_lineage(
                root,
                raw,
                orphan_vintages,
                target_snapshot_id=RAW_SNAPSHOT_ID,
                target_snapshot_sha256=hashlib.sha256(fake_payloads[RAW_SNAPSHOT_ID])
                .hexdigest()
                .upper(),
            )

    (root / "data/manifests/raw-inventory/active.json").write_bytes(b"{")
    with pytest.raises(SilverEvidenceError, match="has no valid active inventory"):
        load_raw_snapshot(root, Path("data/raw/yahoo"), third_id)

    cyclic_second = second.model_copy(
        update={
            "parent_snapshot_id": third_id,
            "parent_snapshot_manifest_sha256": hashlib.sha256(third_path.read_bytes())
            .hexdigest()
            .upper(),
        }
    )
    second_path.write_bytes(canonical_manifest_bytes(cyclic_second))
    with pytest.raises(SilverEvidenceError, match="lineage contains a cycle"):
        load_raw_snapshot(root, Path("data/raw/yahoo"), third_id)


def test_reader_instrument_members_fail_closed_on_missing_request_foreign_run_and_unreadable_payload(
    raw_root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    raw = Path("data/raw/yahoo")
    resolved_raw = raw_root / raw
    snapshot_path = manifest_identity_path(resolved_raw, "snapshots", RAW_SNAPSHOT_ID)
    snapshot = SnapshotManifest.model_validate_json(snapshot_path.read_bytes(), strict=False)
    partitions = {partition.sha256: partition for partition in snapshot.partitions}
    source_id = snapshot.source_manifest_ids[0]
    source_path = manifest_identity_path(resolved_raw, "sources", source_id)
    source = SourceManifest.model_validate_json(source_path.read_bytes(), strict=False)
    source_without_request = source.model_copy(update={"request_or_document_identity": None})

    def load_source_without_request(
        _root: Path,
        _raw_path: Path,
        _kind: str,
        _identity: str,
        _model_class: object,
        _identity_of: object,
    ) -> tuple[SourceManifest, bytes]:
        return source_without_request, b"synthetic"

    with monkeypatch.context() as context:
        context.setattr(reader_module, "_load_manifest", load_source_without_request)
        with pytest.raises(SilverEvidenceError, match="names no request"):
            reader_module._load_instrument(
                raw_root,
                resolved_raw,
                snapshot,
                partitions,
                source_id,
            )

    request_id = source.request_or_document_identity
    assert request_id is not None
    request_path = manifest_identity_path(resolved_raw, "requests", request_id)
    request = YFinanceRequestManifest.model_validate_json(request_path.read_bytes(), strict=False)
    foreign_request = request.model_copy(update={"run_id": "other-run"})

    def load_foreign_request(
        _root: Path,
        _raw_path: Path,
        _kind: str,
        _identity: str,
        model_class: object,
        _identity_of: object,
    ) -> tuple[SourceManifest | YFinanceRequestManifest, bytes]:
        if model_class is SourceManifest:
            return source, b"synthetic-source"
        return foreign_request, b"synthetic-request"

    with monkeypatch.context() as context:
        context.setattr(reader_module, "_load_manifest", load_foreign_request)
        with pytest.raises(SilverEvidenceError, match="belongs to another run"):
            reader_module._load_instrument(
                raw_root,
                resolved_raw,
                snapshot,
                partitions,
                source_id,
            )

    payload_path = raw_root / snapshot.partitions[0].path
    payload_path.unlink()
    payload_path.mkdir()
    with pytest.raises(SilverEvidenceError, match="could not be read safely"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)


def test_reader_rejects_defensive_invalid_states_and_member_sets(
    raw_root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    raw = Path("data/raw/yahoo")
    evidence = load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)
    snapshot_path = manifest_identity_path(raw_root / raw, "snapshots", RAW_SNAPSHOT_ID)
    snapshot_payload = snapshot_path.read_bytes()
    snapshot = SnapshotManifest.model_validate_json(snapshot_payload, strict=False)
    digest = hashlib.sha256(snapshot_payload).hexdigest().upper()
    lineage = ((RAW_SNAPSHOT_ID, digest),)

    failed_quality = snapshot.model_copy(update={"quality_state": "FAIL"})
    with monkeypatch.context() as context:
        context.setattr(
            reader_module,
            "_load_snapshot_manifest",
            lambda *_args, **_kwargs: (
                failed_quality,
                snapshot_payload,
                "snapshots",
                lineage,
            ),
        )
        with pytest.raises(SilverEvidenceError, match="carries a failed quality state"):
            load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)

    empty = snapshot.model_copy(update={"source_manifest_ids": (), "partitions": ()})
    with monkeypatch.context() as context:
        context.setattr(
            reader_module,
            "_load_snapshot_manifest",
            lambda *_args, **_kwargs: (empty, snapshot_payload, "snapshots", lineage),
        )
        with pytest.raises(SilverEvidenceError, match="has no instruments"):
            load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)

    by_source = {
        instrument.source_manifest.source_manifest_id: instrument
        for instrument in evidence.instruments
    }
    first = evidence.instruments[0]
    with monkeypatch.context() as context:
        context.setattr(reader_module, "_load_instrument", lambda *_args: first)
        with pytest.raises(SilverEvidenceError, match="repeats an instrument"):
            load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)

    first_source_id = snapshot.source_manifest_ids[0]
    with monkeypatch.context() as context:
        context.setattr(
            reader_module,
            "_load_instrument",
            lambda _root, _raw_path, _manifest, _partitions, source_id: (
                replace(
                    by_source[source_id],
                    symbol="OUTSIDE",
                )
                if source_id == first_source_id
                else by_source[source_id]
            ),
        )
        with pytest.raises(SilverEvidenceError, match="contains an unknown instrument"):
            load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)

    last_source_id = snapshot.source_manifest_ids[-1]
    with monkeypatch.context() as context:
        context.setattr(
            reader_module,
            "_load_instrument",
            lambda _root, _raw_path, _manifest, _partitions, source_id: (
                replace(
                    by_source[source_id],
                    partition=first.partition,
                )
                if source_id == last_source_id
                else by_source[source_id]
            ),
        )
        with pytest.raises(SilverEvidenceError, match="has an unreferenced partition"):
            load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)


def test_build_publishes_a_create_once_silver_snapshot(raw_root: Path) -> None:
    settings = synthetic_settings(raw_root)
    clock = Clock()
    result = build_silver_snapshot(
        settings, RAW_SNAPSHOT_ID, code_identity="synthetic-code", clock=clock
    )
    assert result.snapshot_id == silver_snapshot_id(RAW_SNAPSHOT_ID)
    assert result.parent_snapshot_id == RAW_SNAPSHOT_ID
    assert result.run_id.startswith(f"silver-{RUN_ID}-20260906t120000z")
    assert result.quality_state == "WARN"
    # 3 instruments x 5 sessions x 6 always-present fields + 1 dividend + 1 split.
    assert result.record_count == 3 * 5 * 6 + 2
    assert result.partition_path.exists()
    assert hashlib.sha256(result.partition_path.read_bytes()).hexdigest().upper() == (
        result.partition_sha256
    )

    manifest, digest = load_silver_snapshot_manifest(result.snapshot_manifest_path, raw_root)
    assert digest == result.snapshot_manifest_sha256
    assert manifest.parent_snapshot_id == RAW_SNAPSHOT_ID
    assert manifest.admission_labels == ADMISSION_LABELS
    assert manifest.partitions[0].record_count == result.record_count
    assert manifest.partitions[0].path.startswith("data/silver/silver-snapshot-")
    assert manifest.partitions[0].min_event_time == _close(SESSION_DATES[0])
    assert manifest.partitions[0].max_availability_time == RETRIEVAL_TIME
    assert manifest.code_identity == "synthetic-code"
    assert len(manifest.source_manifest_ids) == 3

    quality = json.loads((result.directory / "manifests" / "quality.json").read_text("utf-8"))
    assert quality["final_state"] == "WARN"
    assert quality["flag_counts"]["CAPITAL_GAINS_DATA_INSUFFICIENT"] == result.record_count
    assert {rule["rule_id"] for rule in quality["rule_results"]} >= {
        "silver.raw_identity",
        "silver.session_alignment",
        "revision.history",
    }
    run = json.loads((result.directory / "manifests" / "run.json").read_text("utf-8"))
    assert run["status"] == "COMPLETE"
    assert run["output_snapshot_id"] == result.snapshot_id
    assert run["command_identity"] == f"mrie silver build --snapshot {RAW_SNAPSHOT_ID}"

    table = read_observation_table(result.partition_path.read_bytes())
    assert table.num_rows == result.record_count
    rows = table.to_pylist()
    assert {row["schema_version"] for row in rows} == {"mrie.observation.v1"}
    assert {row["transformation_version"] for row in rows} == {"mrie.silver.yfinance.v1"}
    assert all(row["quality_flags"] == list(ADMISSION_LABELS) for row in rows)
    assert all(row["availability_time"] == RETRIEVAL_TIME for row in rows)
    adjusted = [row for row in rows if row["field_name"] == "price.adjusted_close"]
    assert {row["price_basis"] for row in adjusted} == {"TOTAL_RETURN_ADJUSTED"}
    closes = [row for row in rows if row["field_name"] == "price.close"]
    assert {row["price_basis"] for row in closes} == {"RAW"}
    volumes = [row for row in rows if row["field_name"] == "volume.shares"]
    assert {row["currency"] for row in volumes} == {None}
    assert {row["unit"] for row in volumes} == {"shares"}
    dividends = [row for row in rows if row["field_name"] == "distribution.cash_per_share"]
    assert len(dividends) == 1
    assert dividends[0]["symbol"] == "XLK"
    assert dividends[0]["analytical_role"] == "ADJUSTMENT_INPUT"
    assert dividends[0]["numeric_value"] == 0.25
    splits = [row for row in rows if row["field_name"] == "corporate_action.split_factor"]
    assert len(splits) == 1 and splits[0]["symbol"] == "XLF" and splits[0]["numeric_value"] == 2.0
    assert not any(row["field_name"].startswith("capital") for row in rows)
    first_close = next(row for row in closes if row["symbol"] == "XLK")
    assert first_close["event_time"] == _close(first_close["session_date"])
    assert len({row["observation_id"] for row in rows}) == len(rows)
    assert first_close["instrument_version_id"] == "XLK:mrie.core19.v1"

    verification = verify_silver_snapshot(raw_root, Path("data/silver"), result.snapshot_id)
    assert verification.status == "PASS"
    assert verification.record_count == result.record_count
    assert verification.findings == ()

    with pytest.raises(SilverPublicationError, match="already exists"):
        build_silver_snapshot(settings, RAW_SNAPSHOT_ID, code_identity="synthetic-code")
    with pytest.raises(SilverPublicationError, match="code identity is invalid"):
        build_silver_snapshot(settings, RAW_SNAPSHOT_ID, code_identity="")


def test_build_is_deterministic_apart_from_run_time_fields(raw_root: Path, tmp_path: Path) -> None:
    first = build_silver_snapshot(
        synthetic_settings(raw_root), RAW_SNAPSHOT_ID, code_identity="c", clock=Clock()
    )
    second_root = create_governed_root(tmp_path / "second")
    (second_root / "requirements.lock").write_bytes(b"synthetic lock\n")
    publish_synthetic_raw_snapshot(second_root)
    second = build_silver_snapshot(
        synthetic_settings(second_root), RAW_SNAPSHOT_ID, code_identity="c", clock=Clock()
    )
    first_rows = read_observation_table(first.partition_path.read_bytes()).to_pylist()
    second_rows = read_observation_table(second.partition_path.read_bytes()).to_pylist()
    assert first_rows == second_rows
    assert first.partition_sha256 == second.partition_sha256


def test_verify_reports_drift_missing_and_foreign_manifests(raw_root: Path) -> None:
    settings = synthetic_settings(raw_root)
    result = build_silver_snapshot(settings, RAW_SNAPSHOT_ID, code_identity="c", clock=Clock())
    silver = Path("data/silver")
    absent = verify_silver_snapshot(raw_root, silver, "silver-absent")
    assert absent.status == "FAIL" and absent.partition_count == 0
    assert "could not be read safely" in absent.findings[0]

    foreign_directory = result.directory.parent / "silver-foreign"
    shutil.copytree(result.directory, foreign_directory)
    foreign = verify_silver_snapshot(raw_root, silver, "silver-foreign")
    assert foreign.status == "FAIL"
    assert "names a different snapshot" in foreign.findings[0]

    original = result.partition_path.read_bytes()
    result.partition_path.write_bytes(original + b"\0")
    drift = verify_silver_snapshot(raw_root, silver, result.snapshot_id)
    assert drift.status == "FAIL"
    assert "does not match its recorded identity" in drift.findings[0]
    result.partition_path.unlink()
    missing = verify_silver_snapshot(raw_root, silver, result.snapshot_id)
    assert missing.status == "FAIL"
    assert "could not be read safely" in missing.findings[0]
    payload = SilverVerification("x", "PASS", 1, 2, ("a",)).as_dict()
    assert payload == {
        "snapshot_id": "x",
        "status": "PASS",
        "partition_count": 1,
        "record_count": 2,
        "findings": ["a"],
    }


def test_doctor_authorizes_only_manifested_and_intact_silver_partitions(raw_root: Path) -> None:
    (raw_root / "data/warehouse").mkdir(parents=True)
    migrate_database(raw_root / "data/warehouse/mrie.duckdb", raw_root)
    settings = synthetic_settings(raw_root)
    result = build_silver_snapshot(settings, RAW_SNAPSHOT_ID, code_identity="c", clock=Clock())

    def scope_status() -> CheckStatus:
        checks = {check.identifier: check for check in collect_checks(raw_root)}
        return checks["data.scope"].status

    assert scope_status() == CheckStatus.PASS
    stray = raw_root / "data/silver/stray.parquet"
    stray.write_bytes(b"not a partition")
    assert scope_status() == CheckStatus.FAIL
    stray.unlink()
    assert scope_status() == CheckStatus.PASS
    original = result.partition_path.read_bytes()
    result.partition_path.write_bytes(original + b"\0")
    assert scope_status() == CheckStatus.FAIL
    result.partition_path.write_bytes(original)
    assert scope_status() == CheckStatus.PASS
    (result.directory / "manifests" / "snapshot.json").unlink()
    assert scope_status() == CheckStatus.FAIL


def test_silver_manifest_model_and_canonical_parsing(raw_root: Path) -> None:
    result = build_silver_snapshot(
        synthetic_settings(raw_root), RAW_SNAPSHOT_ID, code_identity="c", clock=Clock()
    )
    manifest, _ = load_silver_snapshot_manifest(result.snapshot_manifest_path, raw_root)
    canonical = canonical_silver_manifest_bytes(manifest)
    assert parse_silver_snapshot_manifest(canonical) == manifest
    with pytest.raises(SilverEvidenceError, match="not canonical"):
        parse_silver_snapshot_manifest(canonical + b" ")
    with pytest.raises(SilverEvidenceError, match="is invalid"):
        parse_silver_snapshot_manifest(b'{"schema_version": "other"}')
    with pytest.raises(SilverEvidenceError, match="could not be read safely"):
        load_silver_snapshot_manifest(result.directory / "manifests" / "absent.json", raw_root)

    with pytest.raises(ValueError, match="admission label"):
        manifest.model_copy(
            update={"admission_labels": ("LATEST_REVISED_HISTORY",)}
        ).model_validate(
            manifest.model_dump(mode="python") | {"admission_labels": ("LATEST_REVISED_HISTORY",)}
        )
    with pytest.raises(ValueError, match="own parent"):
        SilverSnapshotManifest.model_validate(
            manifest.model_dump(mode="python") | {"parent_snapshot_id": manifest.snapshot_id}
        )
    with pytest.raises(ValueError, match="precedes decision eligibility"):
        SilverSnapshotManifest.model_validate(
            manifest.model_dump(mode="python") | {"created_at": manifest.data_cutoff_at}
        )
    with pytest.raises(ValueError, match="precedes its data cutoff"):
        SilverSnapshotManifest.model_validate(
            manifest.model_dump(mode="python")
            | {"decision_eligible_at": manifest.data_cutoff_at - timedelta(days=1)}
        )
    duplicated = manifest.model_dump(mode="python")
    duplicated["source_manifest_ids"] = (manifest.source_manifest_ids[0],) * 2
    with pytest.raises(ValueError, match="must be unique"):
        SilverSnapshotManifest.model_validate(duplicated)
    partition = manifest.partitions[0]
    doubled = manifest.model_dump(mode="python") | {"partitions": (partition, partition)}
    with pytest.raises(ValueError, match="partition paths must be unique"):
        SilverSnapshotManifest.model_validate(doubled)
    for bad_path in ("data/raw/x/y.parquet", "/abs/x.parquet", "data/silver/only.parquet", " x"):
        with pytest.raises(ValueError, match="silver partition"):
            partition.model_copy(update={"path": bad_path}).model_validate(
                partition.model_dump(mode="python") | {"path": bad_path}
            )
    with pytest.raises(ValueError, match="event-time range is reversed"):
        SilverPartition.model_validate(
            partition.model_dump(mode="python")
            | {"max_event_time": partition.min_event_time - timedelta(days=1)}
        )
    with pytest.raises(ValueError, match="availability-time range is reversed"):
        SilverPartition.model_validate(
            partition.model_dump(mode="python")
            | {"max_availability_time": partition.min_availability_time - timedelta(days=1)}
        )
    with pytest.raises(ValueError, match="availability precedes its latest event"):
        SilverPartition.model_validate(
            partition.model_dump(mode="python")
            | {
                "min_availability_time": partition.min_event_time - timedelta(days=2),
                "max_availability_time": partition.min_event_time - timedelta(days=1),
            }
        )
    with pytest.raises(SilverEvidenceError, match="could not be canonicalized"):
        canonical_silver_manifest_bytes(
            replace_labels(manifest)  # type: ignore[arg-type]
        )


def replace_labels(manifest: SilverSnapshotManifest) -> object:
    """Return a structurally broken manifest-like object for canonicalization failure."""

    class Broken:
        def model_dump(self, **_kwargs: object) -> dict[str, object]:
            return manifest.model_dump(mode="python") | {"admission_labels": ()}

    return Broken()


def test_normalize_summary_and_error_paths(raw_root: Path) -> None:
    evidence = load_raw_snapshot(raw_root, Path("data/raw/yahoo"), RAW_SNAPSHOT_ID)
    table, summary = build_observation_table(evidence, run_id="run-x", processing_time=CLOCK_START)
    assert summary.record_count == table.num_rows == 92
    assert summary.instruments == ("XLK", "XLF", "SPY")
    assert set(summary.field_counts) == set(FIELD_NAMES)
    assert summary.field_counts["price.open"] == 15
    assert summary.min_event_time == _close(SESSION_DATES[0])
    assert summary.max_event_time == _close(SESSION_DATES[-1])
    assert summary.min_availability_time == summary.max_availability_time == RETRIEVAL_TIME
    payload = serialize_observation_table(table)
    assert read_observation_table(payload).to_pylist() == table.to_pylist()
    with pytest.raises(SilverEvidenceError, match="timezone-aware"):
        build_observation_table(
            evidence, run_id="run-x", processing_time=CLOCK_START.replace(tzinfo=None)
        )
    empty = replace(evidence, instruments=())
    with pytest.raises(SilverEvidenceError, match="no observation rows"):
        build_observation_table(empty, run_id="run-x", processing_time=CLOCK_START)
    quality = build_silver_quality_manifest(
        evidence, summary, run_id="run-x", snapshot_id="silver-x", evaluated_at=CLOCK_START
    )
    assert quality.final_state == "WARN"
    assert quality.observed_record_count == 92
    assert {flag.code for flag in quality.flag_counts} == set(ADMISSION_LABELS)


def test_code_identity_from_git_reports_clean_dirty_and_failures(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    outputs: dict[str, str] = {
        "rev-parse": "ABCDEF0123456789ABCDEF0123456789ABCDEF01\n",
        "status": "",
    }

    def fake_run(arguments: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(arguments, 0, stdout=outputs[arguments[3]], stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)
    assert code_identity_from_git(tmp_path) == "abcdef0123456789abcdef0123456789abcdef01"
    outputs["status"] = " M src/mrie/cli.py\n"
    assert code_identity_from_git(tmp_path).endswith("-dirty")
    outputs["rev-parse"] = "not-a-sha\n"
    with pytest.raises(SilverPublicationError, match="HEAD identity is invalid"):
        code_identity_from_git(tmp_path)

    def failing_run(arguments: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        raise OSError("git missing")

    monkeypatch.setattr(subprocess, "run", failing_run)
    with pytest.raises(SilverPublicationError, match="unavailable"):
        code_identity_from_git(tmp_path)


def test_build_refuses_unreadable_lock_and_bad_silver_path(raw_root: Path) -> None:
    settings = synthetic_settings(raw_root)
    (raw_root / "requirements.lock").unlink()
    with pytest.raises(SilverPublicationError, match="dependency lock"):
        build_silver_snapshot(settings, RAW_SNAPSHOT_ID, code_identity="c", clock=Clock())
    assert not (raw_root / "data/silver").exists()
    (raw_root / "requirements.lock").write_bytes(b"lock\n")
    escaped = settings.model_copy(
        update={"paths": settings.paths.model_copy(update={"silver": Path("../outside")})}
    )
    with pytest.raises(SilverPublicationError, match="silver path is unavailable"):
        build_silver_snapshot(escaped, RAW_SNAPSHOT_ID, code_identity="c", clock=Clock())


def test_cli_silver_build_and_verify(raw_root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = synthetic_settings(raw_root)
    inspection_modes: list[bool] = []

    def synthetic_loader(
        *,
        explicit: dict[str, object] | None = None,
        inspect_source_storage: bool = True,
    ) -> Settings:
        inspection_modes.append(inspect_source_storage)
        return settings

    monkeypatch.setattr("mrie.cli.load_settings", synthetic_loader)
    monkeypatch.setattr(
        "mrie.silver.publish.code_identity_from_git", lambda _root: "synthetic-code"
    )
    built = RUNNER.invoke(app, ["silver", "build", "--snapshot", RAW_SNAPSHOT_ID])
    assert built.exit_code == 0, built.output
    assert "Silver snapshot complete: snapshot=silver-snapshot-" in built.stdout
    assert "quality=WARN" in built.stdout
    again = RUNNER.invoke(app, ["silver", "build", "--snapshot", RAW_SNAPSHOT_ID])
    assert again.exit_code == 2
    assert "already exists" in again.stderr

    verified = RUNNER.invoke(app, ["silver", "verify", "--snapshot", RAW_SNAPSHOT_ID, "--json"])
    assert verified.exit_code == 0, verified.output
    payload = json.loads(verified.stdout)
    assert payload["status"] == "PASS"
    assert payload["snapshot_id"] == silver_snapshot_id(RAW_SNAPSHOT_ID)
    human = RUNNER.invoke(
        app, ["silver", "verify", "--snapshot", silver_snapshot_id(RAW_SNAPSHOT_ID)]
    )
    assert human.exit_code == 0
    assert "MRIE silver verify: PASS" in human.stdout
    missing = RUNNER.invoke(app, ["silver", "verify", "--snapshot", "snapshot-absent"])
    assert missing.exit_code == 1
    assert "[FINDING]" in missing.stdout
    assert inspection_modes == [True, True, False, False, False]

    def failing_loader(
        *,
        explicit: dict[str, object] | None = None,
        inspect_source_storage: bool = True,
    ) -> Settings:
        from mrie.errors import SettingsError

        raise SettingsError("injected settings failure")

    monkeypatch.setattr("mrie.cli.load_settings", failing_loader)
    assert RUNNER.invoke(app, ["silver", "verify", "--snapshot", "x"]).exit_code == 2
    assert RUNNER.invoke(app, ["silver", "build", "--snapshot", "x"]).exit_code == 2


def test_silver_directory_is_ignored_by_git_rules(raw_root: Path) -> None:
    assert os.path.exists(raw_root / "data")
    assert not (raw_root / "data/silver").exists()


def rewrite_raw_manifest(
    root: Path,
    kind: str,
    identity: str,
    model_class: type[SnapshotManifest] | type[SourceManifest] | type[QualityManifest],
    update: dict[str, object],
) -> None:
    """Rewrite one raw manifest in canonical form with the given field changes."""
    from mrie.sources.manifests import canonical_manifest_bytes

    path = manifest_identity_path(root / "data/raw/yahoo", kind, identity)
    model = model_class.model_validate_json(path.read_bytes(), strict=False)
    rewritten = model_class.model_validate(model.model_dump(mode="python") | update)
    path.write_bytes(canonical_manifest_bytes(rewritten))


def test_reader_rejects_every_broken_manifest_graph(raw_root: Path) -> None:
    raw = Path("data/raw/yahoo")
    snapshot_path = manifest_identity_path(raw_root / raw, "snapshots", RAW_SNAPSHOT_ID)
    original_snapshot = snapshot_path.read_bytes()
    manifest = SnapshotManifest.model_validate_json(original_snapshot, strict=False)
    partitions = list(manifest.partitions)

    def reset() -> None:
        snapshot_path.write_bytes(original_snapshot)

    rewrite_raw_manifest(
        raw_root,
        "snapshots",
        RAW_SNAPSHOT_ID,
        SnapshotManifest,
        {"publication_status": "INVALID", "quality_state": "FAIL"},
    )
    with pytest.raises(SilverEvidenceError, match="not a complete publication"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)
    reset()

    swapped = [
        partitions[0].model_copy(update={"path": partitions[1].path}),
        partitions[1].model_copy(update={"path": partitions[0].path}),
        *partitions[2:],
    ]
    rewrite_raw_manifest(
        raw_root, "snapshots", RAW_SNAPSHOT_ID, SnapshotManifest, {"partitions": tuple(swapped)}
    )
    with pytest.raises(SilverEvidenceError, match="content-addressed path"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)
    reset()

    duplicated = [*partitions, partitions[0].model_copy(update={"path": "data/raw/yahoo/dup.json"})]
    rewrite_raw_manifest(
        raw_root,
        "snapshots",
        RAW_SNAPSHOT_ID,
        SnapshotManifest,
        {
            "partitions": tuple(duplicated),
            "source_manifest_ids": (*manifest.source_manifest_ids, "source-extra"),
        },
    )
    with pytest.raises(SilverEvidenceError, match="repeats a partition identity"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)
    reset()

    short = [partitions[0].model_copy(update={"record_count": 4}), *partitions[1:]]
    rewrite_raw_manifest(
        raw_root, "snapshots", RAW_SNAPSHOT_ID, SnapshotManifest, {"partitions": tuple(short)}
    )
    with pytest.raises(SilverEvidenceError, match="record count disagrees"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)
    reset()

    shifted = [
        partitions[0].model_copy(
            update={"min_event_time": partitions[0].min_event_time - timedelta(days=1)}
        ),
        *partitions[1:],
    ]
    rewrite_raw_manifest(
        raw_root, "snapshots", RAW_SNAPSHOT_ID, SnapshotManifest, {"partitions": tuple(shifted)}
    )
    with pytest.raises(SilverEvidenceError, match="disagrees with the calendar"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)
    reset()

    quality_id = f"quality-{RUN_ID}"
    quality_path = manifest_identity_path(raw_root / raw, "quality", quality_id)
    original_quality = quality_path.read_bytes()
    rewrite_raw_manifest(
        raw_root, "quality", quality_id, QualityManifest, {"snapshot_id": "snapshot-other"}
    )
    with pytest.raises(SilverEvidenceError, match="does not bind snapshot"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)
    quality_path.write_bytes(original_quality)

    source_id = f"source-{RUN_ID}-xlk-attempt-1-complete"
    source_path = manifest_identity_path(raw_root / raw, "sources", source_id)
    original_source = source_path.read_bytes()
    rewrite_raw_manifest(raw_root, "sources", source_id, SourceManifest, {"run_id": "other-run"})
    with pytest.raises(SilverEvidenceError, match="not a complete member"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)
    source_path.write_bytes(original_source)
    rewrite_raw_manifest(
        raw_root, "sources", source_id, SourceManifest, {"content_sha256": "0" * 64}
    )
    with pytest.raises(SilverEvidenceError, match="outside the snapshot"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)
    source_path.write_bytes(original_source)
    rewrite_raw_manifest(
        raw_root,
        "sources",
        source_id,
        SourceManifest,
        {"status": "FAILED", "record_count": None, "request_or_document_identity": None},
    )
    with pytest.raises(SilverEvidenceError, match="not a complete member"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)
    source_path.write_bytes(original_source)

    payload_path = raw_root / partitions[0].path
    payload_bytes = payload_path.read_bytes()
    payload_path.unlink()
    with pytest.raises(SilverEvidenceError, match="outside the governed raw path"):
        load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID)
    payload_path.write_bytes(payload_bytes)
    assert load_raw_snapshot(raw_root, raw, RAW_SNAPSHOT_ID).snapshot_id == RAW_SNAPSHOT_ID


def test_publish_guards_clock_regression_and_failed_quality(
    raw_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = synthetic_settings(raw_root)
    backwards = Clock()
    backwards.value = CLOCK_START
    ticks = iter([CLOCK_START, CLOCK_START - timedelta(hours=1), CLOCK_START])
    result = build_silver_snapshot(
        settings, RAW_SNAPSHOT_ID, code_identity="c", clock=lambda: next(ticks)
    )
    run = json.loads((result.directory / "manifests" / "run.json").read_text("utf-8"))
    assert run["completed_at"] == run["started_at"]

    import mrie.silver.publish as publish_module
    from mrie.silver.quality import build_silver_quality_manifest as real_quality

    def failing_quality(*args: object, **kwargs: object) -> QualityManifest:
        return real_quality(*args, **kwargs).model_copy(update={"final_state": "FAIL"})  # type: ignore[arg-type]

    monkeypatch.setattr(publish_module, "build_silver_quality_manifest", failing_quality)
    shutil.rmtree(result.directory)
    with pytest.raises(SilverPublicationError, match="failed silver quality state"):
        build_silver_snapshot(settings, RAW_SNAPSHOT_ID, code_identity="c", clock=Clock())
    assert not (result.directory / "manifests" / "snapshot.json").exists()
    assert (result.directory / "manifests" / "run.json").exists()
