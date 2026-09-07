"""End-to-end, no-network rehearsal for a future incremental raw vintage.

The rehearsal deliberately uses the same request, receipt, aligned-page,
immutable-ledger, raw-materialization, and child publish-last boundaries intended
for a future separately authorized live run.  Its entire disposable project root
is nested beneath ``data/synthetic/incremental-rehearsal``; it never imports a live
client and never reads or writes the authoritative ``data/raw`` namespace.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from typing import Final, Literal, Protocol, cast

from pydantic import BaseModel, ValidationError
from pydantic_core import PydanticSerializationError

from mrie.errors import (
    GovernedFileError,
    ImmutableWriteError,
    PathContainmentError,
    SourceAccessNotAuthorizedError,
    SourceConfigurationError,
    SourceResponseError,
)
from mrie.paths import (
    ensure_governed_directory,
    governed_lexical_path,
    inspect_existing_components,
    safe_read_bytes,
    safe_write_new_bytes,
    validate_project_root,
)
from mrie.sources.adapter import parse_yfinance_payload
from mrie.sources.attempt_ledger import (
    ADAPTER_ATTEMPTS_PER_SYMBOL,
    ADAPTER_ATTEMPTS_TOTAL,
    HTTP_EGRESSES_TOTAL,
    AdapterAttemptReservation,
    AdapterOutcome,
    EgressDisposition,
    ImmutableAttemptLedger,
    PublishedAttemptLedgerSummary,
    endpoint_identity_for,
)
from mrie.sources.calendar import TradingCalendarError, XNYSSession, xnys_sessions
from mrie.sources.incremental_acquisition import (
    IncrementalAcquisitionMode,
    IncrementalAcquisitionPlan,
    IncrementalDestinationMode,
    IncrementalRunResult,
    build_incremental_plan,
    run_incremental_acquisition,
)
from mrie.sources.manifests import (
    ChildSnapshotManifest,
    DispositionCounts,
    ImmutableManifestStore,
    ManifestKind,
    ManifestModel,
    PublishedManifest,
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
from mrie.sources.models import (
    HistoryRequest,
    ParsedHistory,
    ProviderPage,
    SourceClientMode,
    SourceManifest,
    SourceManifestStatus,
)
from mrie.sources.retry import RetryPolicy
from mrie.sources.security import safe_request_identity
from mrie.sources.storage import ImmutablePayloadStore, StoredPayload
from mrie.sources.universe import CORE_UNIVERSE_SYMBOLS, CORE_UNIVERSE_VERSION_ID
from mrie.sources.verification import (
    RawInventoryFileIdentity,
    RawVintageInventoryManifest,
    VersionedRawInventoryReport,
    build_raw_union_inventory,
    build_raw_vintage_inventory,
    inventory_raw_tree,
    publish_versioned_raw_inventory,
    raw_inventory_file_identities,
    verify_versioned_raw_inventory,
)
from mrie.sources.yahoo_chart import parse_yahoo_chart_v8, validate_yahoo_chart_v8

REHEARSAL_MODE: Final[str] = "REHEARSE"
FROZEN_HISTORY_START: Final[date] = date(2025, 1, 27)
FROZEN_PARENT_CUTOFF: Final[date] = date(2026, 8, 28)
FROZEN_PARENT_SESSION_COUNT: Final[int] = 400
REHEARSAL_BASE: Final[Path] = Path("data/synthetic/incremental-rehearsal")
REHEARSAL_RAW_PATH: Final[Path] = Path("data/raw/yahoo")
REHEARSAL_INVENTORY_PATH: Final[Path] = Path("data/manifests/raw-inventory")
RAW_SCHEMA_VERSION: Final[str] = "yahoo.finance.chart.v8.raw_json"
CODE_IDENTITY: Final[str] = "mrie.ir_i1.synthetic_rehearsal.v1"
CONFIGURATION_VERSION: Final[str] = "mrie.incremental_rehearsal.v1"
_DESTINATION_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
_QUALITY_FIELDS: Final[tuple[str, ...]] = (
    "price.open",
    "price.high",
    "price.low",
    "price.close",
    "price.adjusted_close",
    "volume.shares",
    "distribution.cash_per_share",
    "corporate_action.split_factor",
    "capital_gains.raw",
)
_MARKERS: Final[dict[str, bytes]] = {
    "AGENTS.md": b"# MRIE disposable incremental-refresh rehearsal root\n",
    "pyproject.toml": b"[project]\nname='mrie-incremental-rehearsal'\n",
    "docs/ARCHITECTURE_BLUEPRINT.md": (b"# Disposable MRIE IR-I1 synthetic rehearsal marker\n"),
}


@dataclass(frozen=True, slots=True)
class IncrementalRehearsalPolicy:
    """Frozen request limits carried into synthetic request manifests."""

    read_timeout_seconds: float = 10.0
    max_response_bytes: int = 25_000_000
    max_requests_per_minute: int = 6
    base_backoff_seconds: float = 1.0
    max_backoff_seconds: float = 8.0
    jitter_seconds: float = 0.25

    def __post_init__(self) -> None:
        if (
            type(self.read_timeout_seconds) is not float
            or not 0.0 < self.read_timeout_seconds <= 60.0
            or type(self.max_response_bytes) is not int
            or not 1_024 <= self.max_response_bytes <= 100_000_000
            or type(self.max_requests_per_minute) is not int
            or not 1 <= self.max_requests_per_minute <= 60
        ):
            raise SourceConfigurationError("Incremental rehearsal source limits are invalid.")
        try:
            RetryPolicy(
                max_attempts=ADAPTER_ATTEMPTS_PER_SYMBOL,
                base_backoff_seconds=self.base_backoff_seconds,
                max_backoff_seconds=self.max_backoff_seconds,
                jitter_seconds=self.jitter_seconds,
            )
        except ValueError as exc:
            raise SourceConfigurationError(
                "Incremental rehearsal retry limits are invalid."
            ) from exc


@dataclass(frozen=True, slots=True)
class SyntheticChartReceipt:
    """Secret-free chart receipt with the future live receipt shape."""

    symbol: str
    safe_url: str
    payload: bytes
    content_type: str
    content_sha256: str
    byte_count: int
    retrieval_started_at: datetime
    retrieval_time: datetime
    status_code: int = 200
    retry_after_seconds: float | None = None
    body_truncated: bool = False


@dataclass(frozen=True, slots=True)
class SyntheticPendingHistory:
    """Synthetic ``PendingHistory`` equivalent containing raw and aligned bytes."""

    request: HistoryRequest
    receipt: SyntheticChartReceipt
    page: ProviderPage

    def to_provider_page(self) -> ProviderPage:
        """Return the already-created synthetic aligned page without side effects."""
        return self.page


class ChartReceiptLike(Protocol):
    """Structural receipt shared by the synthetic and future live clients."""

    @property
    def symbol(self) -> str: ...

    @property
    def safe_url(self) -> str: ...

    @property
    def payload(self) -> bytes: ...

    @property
    def content_type(self) -> str: ...

    @property
    def content_sha256(self) -> str: ...

    @property
    def byte_count(self) -> int: ...

    @property
    def retrieval_started_at(self) -> datetime: ...

    @property
    def retrieval_time(self) -> datetime: ...

    @property
    def status_code(self) -> int | None: ...

    @property
    def retry_after_seconds(self) -> float | None: ...

    @property
    def body_truncated(self) -> bool: ...


class PendingHistoryLike(Protocol):
    """Raw receipt plus aligned provider-page boundary used by publication."""

    @property
    def request(self) -> HistoryRequest: ...

    @property
    def receipt(self) -> ChartReceiptLike: ...

    def to_provider_page(self) -> ProviderPage: ...


@dataclass(frozen=True, slots=True)
class InstrumentPublication:
    """One fully validated and immutably materialized raw instrument."""

    symbol: str
    requested_at: datetime
    request_manifest: PublishedManifest
    source_manifest: PublishedManifest
    source_model: SourceManifest
    stored_raw: StoredPayload
    partition: SnapshotPartition
    record_count: int


@dataclass(frozen=True, slots=True)
class _PublishedGraph:
    snapshot_model: SnapshotManifest
    snapshot_manifest: PublishedManifest
    request_manifests: tuple[PublishedManifest, ...]
    source_manifests: tuple[PublishedManifest, ...]
    run_manifest: PublishedManifest
    quality_manifest: PublishedManifest
    payloads: tuple[StoredPayload, ...]

    @property
    def ancestor_manifests(self) -> tuple[PublishedManifest, ...]:
        return (
            *self.request_manifests,
            *self.source_manifests,
            self.run_manifest,
            self.quality_manifest,
        )


@dataclass(frozen=True, slots=True)
class _ChildCompletion:
    snapshot_model: ChildSnapshotManifest
    snapshot_manifest: PublishedManifest
    baseline_inventory: RawVintageInventoryManifest
    child_inventory: RawVintageInventoryManifest
    inventory_report: VersionedRawInventoryReport
    exact_repeat_payload_count: int


@dataclass(frozen=True, slots=True)
class IncrementalRehearsalResult:
    """Stable, secret-free terminal summary plus a non-serialized test root."""

    destination_root: Path
    destination: str
    run_id: str
    cutoff: date
    first_session: date
    parent_session_count_per_symbol: int
    session_count_per_symbol: int
    added_session_count_per_symbol: int
    plan_sha256: str
    parent_snapshot_id: str
    parent_snapshot_sha256: str
    child_snapshot_id: str
    child_snapshot_sha256: str
    instrument_count: int
    total_record_count: int
    request_manifest_count: int
    source_manifest_count: int
    adapter_attempt_count: int
    egress_reservation_count: int
    no_contact_count: int
    contacted_count: int
    contact_possible_count: int
    authority_consumed: bool
    exact_repeat_payload_count: int
    raw_file_count: int
    raw_byte_total: int
    raw_union_inventory_id: str
    inventory_status: str
    mode: Literal["REHEARSE"] = "REHEARSE"
    authority_state: Literal["AUTHORITY_NOT_CONSUMED"] = "AUTHORITY_NOT_CONSUMED"
    max_adapter_attempts_per_symbol: Literal[3] = 3
    max_adapter_attempts_total: Literal[57] = 57
    max_http_egresses_total: Literal[57] = 57

    def as_dict(self) -> dict[str, object]:
        """Return the stable public summary without a host-specific absolute path."""
        return {
            "mode": self.mode,
            "authority_state": self.authority_state,
            "destination": self.destination,
            "run_id": self.run_id,
            "cutoff": self.cutoff.isoformat(),
            "first_session": self.first_session.isoformat(),
            "parent_session_count_per_symbol": self.parent_session_count_per_symbol,
            "session_count_per_symbol": self.session_count_per_symbol,
            "added_session_count_per_symbol": self.added_session_count_per_symbol,
            "plan_sha256": self.plan_sha256,
            "parent_snapshot_id": self.parent_snapshot_id,
            "parent_snapshot_sha256": self.parent_snapshot_sha256,
            "child_snapshot_id": self.child_snapshot_id,
            "child_snapshot_sha256": self.child_snapshot_sha256,
            "instrument_count": self.instrument_count,
            "total_record_count": self.total_record_count,
            "request_manifest_count": self.request_manifest_count,
            "source_manifest_count": self.source_manifest_count,
            "adapter_attempt_count": self.adapter_attempt_count,
            "egress_reservation_count": self.egress_reservation_count,
            "no_contact_count": self.no_contact_count,
            "contacted_count": self.contacted_count,
            "contact_possible_count": self.contact_possible_count,
            "authority_consumed": self.authority_consumed,
            "max_adapter_attempts_per_symbol": self.max_adapter_attempts_per_symbol,
            "max_adapter_attempts_total": self.max_adapter_attempts_total,
            "max_http_egresses_total": self.max_http_egresses_total,
            "exact_repeat_payload_count": self.exact_repeat_payload_count,
            "raw_file_count": self.raw_file_count,
            "raw_byte_total": self.raw_byte_total,
            "raw_union_inventory_id": self.raw_union_inventory_id,
            "inventory_status": self.inventory_status,
        }

    def to_json(self) -> str:
        """Serialize the public result deterministically."""
        return json.dumps(self.as_dict(), indent=2, ensure_ascii=True, sort_keys=True)


@dataclass(slots=True)
class _DeterministicClock:
    value: datetime
    step: timedelta = timedelta(microseconds=1)

    def __call__(self) -> datetime:
        observed = self.value
        self.value += self.step
        return observed


def _utc(value: datetime, *, label: str) -> datetime:
    if type(value) is not datetime or value.tzinfo is None or value.utcoffset() is None:
        raise SourceResponseError(f"Synthetic {label} timestamp is invalid.")
    return value.astimezone(UTC)


def _canonical_bytes(document: dict[str, object]) -> bytes:
    return json.dumps(
        document,
        allow_nan=False,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def _fixture_documents(
    symbol: str,
    sessions: tuple[XNYSSession, ...],
) -> tuple[bytes, bytes]:
    symbol_offset = CORE_UNIVERSE_SYMBOLS.index(symbol) * 20
    timestamps: list[int] = []
    opens: list[float] = []
    highs: list[float] = []
    lows: list[float] = []
    closes: list[float] = []
    adjusted: list[float] = []
    volumes: list[int] = []
    rows: list[dict[str, object]] = []
    for index, session in enumerate(sessions):
        base = float(100 + symbol_offset) + index / 100.0
        open_value = round(base, 2)
        high_value = round(base + 2.0, 2)
        low_value = round(base - 1.0, 2)
        close_value = round(base + 1.0, 2)
        adjusted_value = round(base + 0.5, 2)
        volume = 1_000_000 + symbol_offset * 1_000 + index
        timestamps.append(int(session.open_time.timestamp()))
        opens.append(open_value)
        highs.append(high_value)
        lows.append(low_value)
        closes.append(close_value)
        adjusted.append(adjusted_value)
        volumes.append(volume)
        rows.append(
            {
                "Date": session.session_date.isoformat(),
                "Open": open_value,
                "High": high_value,
                "Low": low_value,
                "Close": close_value,
                "Adj Close": adjusted_value,
                "Volume": volume,
                "Dividends": 0.0,
                "Stock Splits": 0.0,
                "Capital Gains": None,
            }
        )
    raw = _canonical_bytes(
        {
            "chart": {
                "result": [
                    {
                        "meta": {
                            "symbol": symbol,
                            "currency": "USD",
                            "instrumentType": "ETF",
                            "exchangeTimezoneName": "America/New_York",
                            "dataGranularity": "1d",
                        },
                        "timestamp": timestamps,
                        "indicators": {
                            "quote": [
                                {
                                    "open": opens,
                                    "high": highs,
                                    "low": lows,
                                    "close": closes,
                                    "volume": volumes,
                                }
                            ],
                            "adjclose": [{"adjclose": adjusted}],
                        },
                        "events": {},
                    }
                ],
                "error": None,
            }
        }
    )
    aligned = _canonical_bytes(
        {
            "schema_version": "mrie.yfinance_payload.v1",
            "symbol": symbol,
            "history_basis": "LATEST_REVISED_HISTORY",
            "interval": "1d",
            "auto_adjust": False,
            "actions": True,
            "rows": rows,
        }
    )
    return raw, aligned


def _synthetic_pending(
    request: HistoryRequest,
    sessions: tuple[XNYSSession, ...],
    clock: _DeterministicClock,
) -> SyntheticPendingHistory:
    raw, aligned = _fixture_documents(request.symbol, sessions)
    started_at = clock()
    retrieved_at = clock()
    safe_url = endpoint_identity_for(request.symbol)
    receipt = SyntheticChartReceipt(
        symbol=request.symbol,
        safe_url=safe_url,
        payload=raw,
        content_type="application/json",
        content_sha256=hashlib.sha256(raw).hexdigest().upper(),
        byte_count=len(raw),
        retrieval_started_at=started_at,
        retrieval_time=retrieved_at,
    )
    return SyntheticPendingHistory(
        request=request,
        receipt=receipt,
        page=ProviderPage(
            cursor=None,
            next_cursor=None,
            payload=aligned,
            content_type="application/json",
            request_identity=safe_url,
            final_url=safe_url,
            retrieval_started_at=started_at,
            retrieval_time=retrieved_at,
            complete=True,
        ),
    )


def _unique_payloads(
    publications: tuple[InstrumentPublication, ...],
) -> tuple[StoredPayload, ...]:
    by_path: dict[Path, StoredPayload] = {}
    for publication in publications:
        previous = by_path.get(publication.stored_raw.path)
        if previous is not None and (
            previous.content_sha256 != publication.stored_raw.content_sha256
            or previous.byte_count != publication.stored_raw.byte_count
        ):
            raise ImmutableWriteError("Synthetic raw payload path identities conflict.")
        by_path[publication.stored_raw.path] = publication.stored_raw
    return tuple(by_path[path] for path in sorted(by_path))


def _build_exact_child_inventory_entries(
    root: Path,
    raw_path: Path,
    *,
    baseline_inventory: RawVintageInventoryManifest,
    attempt_summary: PublishedAttemptLedgerSummary,
    child_artifacts: tuple[PublishedManifest | StoredPayload, ...],
) -> tuple[RawInventoryFileIdentity, ...]:
    """Require raw to equal the baseline plus one fully derived child artifact set."""
    ledger = ImmutableAttemptLedger(
        root,
        attempt_summary.path.parent,
        run_id=attempt_summary.summary.run_id,
        plan_sha256=attempt_summary.summary.plan_sha256,
        create_missing_directories=False,
    )
    ledger.verify_summary(attempt_summary, require_complete=True)
    attempts = ledger.verified_adapter_attempts(require_complete=True)
    ledger_paths = {attempt_summary.path}
    for attempt in attempts:
        adapter_ordinal = attempt.reservation.adapter_attempt_ordinal
        ledger_paths.update(
            {
                attempt_summary.path.parent
                / "adapter/reservations"
                / f"{adapter_ordinal:06d}.json",
                attempt_summary.path.parent / "adapter/outcomes" / f"{adapter_ordinal:06d}.json",
            }
        )
        if attempt.egress_disposition is not None:
            http_ordinal = attempt.egress_disposition.actual_http_ordinal
            ledger_paths.update(
                {
                    attempt_summary.path.parent
                    / "egress/reservations"
                    / f"{http_ordinal:06d}.json",
                    attempt_summary.path.parent
                    / "egress/dispositions"
                    / f"{http_ordinal:06d}.json",
                }
            )

    child_by_path: dict[str, RawInventoryFileIdentity] = {}

    def add_identity(path: Path, *, byte_count: int, sha256: str) -> None:
        lexical = governed_lexical_path(path, root)
        try:
            relative = lexical.relative_to(root).as_posix()
            lexical.relative_to(raw_path)
        except ValueError:
            raise ImmutableWriteError("Child raw artifact escaped its exact raw root.") from None
        identity = RawInventoryFileIdentity(relative, byte_count, sha256)
        previous = child_by_path.get(relative)
        if previous is not None and previous != identity:
            raise ImmutableWriteError("Child raw artifact path identities conflict.")
        child_by_path[relative] = identity

    for artifact in child_artifacts:
        add_identity(
            artifact.path,
            byte_count=artifact.byte_count,
            sha256=artifact.content_sha256,
        )
    for path in ledger_paths:
        payload = safe_read_bytes(path, root)
        add_identity(
            path,
            byte_count=len(payload),
            sha256=hashlib.sha256(payload).hexdigest().upper(),
        )

    baseline_by_path = {item.relative_path: item for item in baseline_inventory.entries}
    expected_full = dict(baseline_by_path)
    for relative, identity in child_by_path.items():
        previous = expected_full.get(relative)
        if previous is not None and previous != identity:
            raise ImmutableWriteError("Child raw artifact conflicts with its baseline identity.")
        expected_full[relative] = identity

    entries, findings = inventory_raw_tree(root, raw_path)
    if findings:
        raise ImmutableWriteError("Child raw tree cannot be inventoried safely.")
    actual_by_path = {item.relative_path: item for item in raw_inventory_file_identities(entries)}
    if actual_by_path != expected_full:
        raise ImmutableWriteError("Child raw tree contains foreign, missing, or changed evidence.")
    exclusive_child_paths = set(child_by_path) - set(baseline_by_path)
    if any(
        entry.relative_path in exclusive_child_paths and entry.link_count != 1 for entry in entries
    ):
        raise ImmutableWriteError("Child raw evidence does not have a unique file identity.")
    return tuple(child_by_path[path] for path in sorted(child_by_path))


def _request_manifest(
    request: HistoryRequest,
    *,
    run_id: str,
    requested_at: datetime,
    policy: IncrementalRehearsalPolicy,
) -> YFinanceRequestManifest:
    return YFinanceRequestManifest(
        request_manifest_id=f"request-{run_id}-{request.symbol.casefold()}",
        run_id=run_id,
        symbol=request.symbol,
        start=request.start,
        end=request.end,
        read_timeout_seconds=policy.read_timeout_seconds,
        max_response_bytes=policy.max_response_bytes,
        max_attempts=ADAPTER_ATTEMPTS_PER_SYMBOL,
        max_requests_per_minute=policy.max_requests_per_minute,
        safe_request_identity=endpoint_identity_for(request.symbol),
        requested_at=requested_at,
        created_at=requested_at,
    )


def _quality_manifest(
    *,
    run_id: str,
    snapshot_id: str,
    sessions: tuple[XNYSSession, ...],
    evaluated_at: datetime,
) -> QualityManifest:
    expected_records = len(CORE_UNIVERSE_SYMBOLS) * len(sessions)
    fingerprint = (
        hashlib.sha256(
            _canonical_bytes(
                {
                    "schema_version": CONFIGURATION_VERSION,
                    "universe_version_id": CORE_UNIVERSE_VERSION_ID,
                    "first_session": sessions[0].session_date.isoformat(),
                    "last_session": sessions[-1].session_date.isoformat(),
                    "session_count": len(sessions),
                }
            )
        )
        .hexdigest()
        .upper()
    )
    return QualityManifest(
        quality_manifest_id=f"quality-{run_id}",
        run_id=run_id,
        snapshot_id=snapshot_id,
        evaluated_at=evaluated_at,
        data_cutoff_at=sessions[-1].close_time,
        scope=QualityScope(
            dataset="synthetic_incremental_rehearsal",
            fields=_QUALITY_FIELDS,
            instruments=CORE_UNIVERSE_SYMBOLS,
            session_dates=tuple(item.session_date for item in sessions),
        ),
        expected_record_count=expected_records,
        observed_record_count=expected_records,
        disposition_counts=DispositionCounts(
            ACCEPT=expected_records,
            ACCEPT_WITH_WARNING=0,
            QUARANTINE=0,
            REJECT=0,
        ),
        flag_counts=(QualityFlagCount(code="SYNTHETIC_ONLY", count=expected_records),),
        rule_results=(
            QualityRuleResult(
                rule_id="fixture.core19",
                status="PASS",
                affected_count=0,
                details=QualityRuleDetails(
                    summary="The fixture contains the exact ordered mrie.core19.v1 universe.",
                    metrics=(
                        QualityMetric(name="instrument_count", value=len(CORE_UNIVERSE_SYMBOLS)),
                    ),
                ),
            ),
            QualityRuleResult(
                rule_id="fixture.xnys",
                status="PASS",
                affected_count=0,
                details=QualityRuleDetails(
                    summary="Every fixture instrument contains the exact XNYS session window.",
                    metrics=(QualityMetric(name="sessions_per_instrument", value=len(sessions)),),
                ),
            ),
            QualityRuleResult(
                rule_id="fixture.raw_aligned",
                status="PASS",
                affected_count=0,
                details=QualityRuleDetails(
                    summary="Raw chart and aligned provider-page values reconcile exactly."
                ),
            ),
        ),
        thresholds_fingerprint=fingerprint,
        exceptions=(),
        final_state="PASS",
    )


class SyntheticNoContactClient:
    """No-network client that exercises the actual egress ledger hook truthfully."""

    mode: Final[SourceClientMode] = SourceClientMode.SYNTHETIC_TEST

    def __init__(
        self,
        ledger: ImmutableAttemptLedger,
        sessions: tuple[XNYSSession, ...],
        clock: _DeterministicClock,
    ) -> None:
        self._ledger = ledger
        self._sessions = sessions
        self._clock = clock

    def fetch_governed(
        self,
        request: HistoryRequest,
        adapter_reservation: AdapterAttemptReservation,
    ) -> SyntheticPendingHistory:
        """Reserve the transport hook, prove NO_CONTACT, then return fixture bytes."""
        if (
            request.symbol != adapter_reservation.symbol
            or adapter_reservation.endpoint_identity != endpoint_identity_for(request.symbol)
        ):
            raise SourceResponseError("Synthetic adapter reservation does not bind its request.")
        egress = self._ledger.reserve_egress(
            adapter_reservation,
            endpoint_identity_for(request.symbol),
            self._clock(),
        )
        self._ledger.record_egress_disposition(
            egress,
            EgressDisposition.NO_CONTACT,
            recorded_at=self._clock(),
        )
        return _synthetic_pending(request, self._sessions, self._clock)


class IncrementalRawDestination:
    """Shared raw materialization shape used by rehearsal and a future live client."""

    mode: Final[IncrementalDestinationMode] = IncrementalDestinationMode.SYNTHETIC

    def __init__(
        self,
        root: Path,
        *,
        run_id: str,
        sessions: tuple[XNYSSession, ...],
        policy: IncrementalRehearsalPolicy,
        clock: _DeterministicClock,
        dependency_lock_sha256: str,
        configuration_fingerprint: str,
        command_identity: str,
        attempt_plan_manifest: PublishedManifest | None = None,
        parent: _PublishedGraph | None = None,
        baseline_inventory: RawVintageInventoryManifest | None = None,
        recovered_publications: tuple[InstrumentPublication, ...] = (),
    ) -> None:
        self._root = validate_project_root(root)
        self._raw_path = self._root / REHEARSAL_RAW_PATH
        self._raw_store = ImmutablePayloadStore(self._root, self._raw_path / "responses")
        self._manifest_store = ImmutableManifestStore(self._root, self._raw_path / "manifests")
        self._run_id = run_id
        self._sessions = sessions
        self._policy = policy
        self._clock = clock
        self._dependency_lock_sha256 = dependency_lock_sha256
        self._configuration_fingerprint = configuration_fingerprint
        self._command_identity = command_identity
        self._attempt_plan_manifest = attempt_plan_manifest
        self._parent = parent
        self._baseline_inventory = baseline_inventory
        if type(recovered_publications) is not tuple or any(
            type(item) is not InstrumentPublication for item in recovered_publications
        ):
            raise ImmutableWriteError("Recovered incremental publications are invalid.")
        self._publications = list(recovered_publications)
        self._requests = {item.symbol: item.request_manifest for item in recovered_publications}
        if len(self._requests) != len(recovered_publications):
            raise ImmutableWriteError("Recovered incremental request identities are duplicated.")
        self.completion: _ChildCompletion | None = None

    @property
    def raw_path(self) -> Path:
        return self._raw_path

    def prepare_attempt(
        self,
        request: HistoryRequest,
        *,
        adapter_reservation: AdapterAttemptReservation,
    ) -> None:
        """Persist the request identity before the no-contact client is invoked."""
        if (
            adapter_reservation.run_id != self._run_id
            or adapter_reservation.symbol != request.symbol
            or adapter_reservation.endpoint_identity != endpoint_identity_for(request.symbol)
        ):
            raise SourceResponseError("Incremental adapter reservation is foreign.")
        self._publish_request(request, requested_at=adapter_reservation.reserved_at)

    def _publish_request(
        self,
        request: HistoryRequest,
        *,
        requested_at: datetime,
    ) -> PublishedManifest:
        existing = self._requests.get(request.symbol)
        if existing is not None:
            return existing
        request_model = _request_manifest(
            request,
            run_id=self._run_id,
            requested_at=_utc(requested_at, label="request"),
            policy=self._policy,
        )
        publication = self._manifest_store.publish(request_model)
        self._requests[request.symbol] = publication
        return publication

    def _receipt_before_alignment(
        self,
        request: HistoryRequest,
        pending: PendingHistoryLike,
    ) -> tuple[ChartReceiptLike, StoredPayload]:
        try:
            pending_request = pending.request
            receipt = pending.receipt
        except Exception:
            raise SourceResponseError("Incremental pending history receipt is invalid.") from None
        if pending_request != request:
            raise SourceResponseError("Incremental pending history does not bind its request.")
        started_at = _utc(receipt.retrieval_started_at, label="receipt start")
        retrieved_at = _utc(receipt.retrieval_time, label="receipt completion")
        expected_url = endpoint_identity_for(request.symbol)
        if (
            receipt.symbol != request.symbol
            or receipt.safe_url != expected_url
            or safe_request_identity(
                receipt.safe_url,
                expected_symbol=request.symbol,
                allowed_hosts=("query2.finance.yahoo.com",),
                allowed_path_prefixes=("/v8/finance/chart/",),
            )
            != expected_url
            or type(receipt.payload) is not bytes
            or type(receipt.byte_count) is not int
            or receipt.byte_count != len(receipt.payload)
            or receipt.byte_count > self._policy.max_response_bytes
            or type(receipt.content_sha256) is not str
            or hashlib.sha256(receipt.payload).hexdigest().upper() != receipt.content_sha256
            or retrieved_at < started_at
        ):
            raise SourceResponseError("Incremental chart receipt is invalid.")
        return receipt, self._raw_store.write(receipt.payload, suffix=".json")

    @staticmethod
    def _validate_receipt_metadata(receipt: ChartReceiptLike) -> None:
        try:
            content_type = receipt.content_type
            status_code = receipt.status_code
            retry_after = receipt.retry_after_seconds
            body_truncated = receipt.body_truncated
        except Exception:
            raise SourceResponseError("Incremental response metadata is incomplete.") from None
        if (
            type(content_type) is not str
            or content_type.partition(";")[0].strip().casefold() != "application/json"
            or status_code != 200
            or retry_after is not None
            or type(body_truncated) is not bool
            or body_truncated
        ):
            raise SourceResponseError("Incremental response metadata is invalid.")

    def _validate_alignment(
        self,
        request: HistoryRequest,
        pending: PendingHistoryLike,
        receipt: ChartReceiptLike,
    ) -> ParsedHistory:
        try:
            page = pending.to_provider_page()
        except Exception:
            raise SourceResponseError("Incremental pending history is invalid.") from None
        started_at = _utc(receipt.retrieval_started_at, label="receipt start")
        retrieved_at = _utc(receipt.retrieval_time, label="receipt completion")
        expected_url = endpoint_identity_for(request.symbol)
        try:
            validated_page = ProviderPage.model_validate(
                page.model_dump(mode="python", warnings="error"), strict=True
            )
        except (
            AttributeError,
            PydanticSerializationError,
            TypeError,
            ValidationError,
            ValueError,
        ):
            raise SourceResponseError("Incremental aligned provider page is invalid.") from None
        if (
            validated_page.cursor is not None
            or validated_page.next_cursor is not None
            or not validated_page.complete
            or validated_page.content_type.partition(";")[0].strip().casefold()
            != "application/json"
            or len(validated_page.payload) > self._policy.max_response_bytes
            or validated_page.request_identity != expected_url
            or validated_page.final_url != expected_url
            or _utc(validated_page.retrieval_started_at, label="page start") != started_at
            or _utc(validated_page.retrieval_time, label="page completion") != retrieved_at
        ):
            raise SourceResponseError("Incremental aligned provider page is incomplete.")
        aligned = parse_yfinance_payload(validated_page.payload)
        raw = parse_yahoo_chart_v8(receipt.payload, request)
        validate_yahoo_chart_v8(receipt.payload, request, aligned)
        if raw != aligned:
            raise SourceResponseError("Raw chart and aligned provider page disagree.")
        expected_dates = tuple(item.session_date for item in self._sessions)
        if tuple(record.session_date for record in aligned.records) != expected_dates:
            raise SourceResponseError(
                "Incremental source did not contain the exact XNYS rehearsal window."
            )
        return aligned

    def materialize(
        self,
        request: HistoryRequest,
        pending: PendingHistoryLike,
        *,
        requested_at: datetime,
        attempt_number: int,
    ) -> InstrumentPublication:
        """Validate raw/aligned evidence and publish one create-once graph member."""
        if request.symbol not in CORE_UNIVERSE_SYMBOLS:
            raise SourceResponseError("Incremental request symbol is outside core19.")
        request_publication = self._requests.get(request.symbol)
        if request_publication is None:
            raise ImmutableWriteError("Incremental response has no pre-client request manifest.")
        receipt, stored = self._receipt_before_alignment(request, pending)
        self._validate_receipt_metadata(receipt)
        parsed = self._validate_alignment(request, pending, receipt)
        request_model = _request_manifest(
            request,
            run_id=self._run_id,
            requested_at=_utc(requested_at, label="request"),
            policy=self._policy,
        )
        if request_model.requested_at > _utc(
            receipt.retrieval_started_at,
            label="receipt start",
        ):
            raise SourceResponseError("Incremental response predates its request reservation.")
        if request_publication.manifest_id != request_model.request_manifest_id:
            raise ImmutableWriteError("Incremental request publication identity changed.")
        source_model = SourceManifest(
            source_manifest_id=(
                f"source-{self._run_id}-{request.symbol.casefold()}-"
                f"attempt-{attempt_number}-complete"
            ),
            source_name="MRIE synthetic Yahoo-shaped rehearsal",
            source_version="mrie.synthetic.v1",
            source_type="SYNTHETIC_TEST",
            request_or_document_identity=request_model.request_manifest_id,
            retrieval_started_at=receipt.retrieval_started_at,
            retrieval_time=receipt.retrieval_time,
            coverage_start=self._sessions[0].close_time,
            coverage_end=self._sessions[-1].close_time,
            publication_time=None,
            content_sha256=receipt.content_sha256,
            byte_count=receipt.byte_count,
            record_count=len(parsed.records),
            source_schema_version=RAW_SCHEMA_VERSION,
            schema_mapping_version="mrie.yfinance.v1",
            licensing_status="SYNTHETIC_ONLY",
            licensing_notes="Deterministic fixture bytes; no provider or network contact.",
            retention_constraints=("SYNTHETIC_ONLY",),
            run_id=self._run_id,
            status=SourceManifestStatus.COMPLETE,
            created_at=receipt.retrieval_time,
        )
        source_publication = self._manifest_store.publish(source_model)
        partition = SnapshotPartition(
            path=self._raw_store.project_relative_path(stored),
            sha256=stored.content_sha256,
            byte_count=stored.byte_count,
            record_count=len(parsed.records),
            schema_version=RAW_SCHEMA_VERSION,
            min_event_time=self._sessions[0].close_time,
            max_event_time=self._sessions[-1].close_time,
            min_availability_time=receipt.retrieval_time,
            max_availability_time=receipt.retrieval_time,
        )
        return InstrumentPublication(
            symbol=request.symbol,
            requested_at=request_model.requested_at,
            request_manifest=request_publication,
            source_manifest=source_publication,
            source_model=source_model,
            stored_raw=stored,
            partition=partition,
            record_count=len(parsed.records),
        )

    def publish_instrument(
        self,
        request: HistoryRequest,
        fetched: PendingHistoryLike,
        *,
        adapter_reservation: AdapterAttemptReservation,
    ) -> InstrumentPublication:
        """Materialize the exact successful adapter attempt inside governed retry."""
        if (
            adapter_reservation.run_id != self._run_id
            or adapter_reservation.symbol != request.symbol
        ):
            raise SourceResponseError("Incremental adapter reservation is foreign.")
        publication = self.materialize(
            request,
            fetched,
            requested_at=adapter_reservation.reserved_at,
            attempt_number=adapter_reservation.symbol_attempt_ordinal,
        )
        self._publications.append(publication)
        return publication

    def publish_initial_snapshot(
        self,
        publications: tuple[InstrumentPublication, ...],
        *,
        snapshot_id: str,
    ) -> _PublishedGraph:
        """Publish one disposable parent through the unchanged initial path."""
        if tuple(item.symbol for item in publications) != CORE_UNIVERSE_SYMBOLS:
            raise ImmutableWriteError("Synthetic parent publications are not ordered core19.")
        finalized_at = self._clock()
        quality_model = _quality_manifest(
            run_id=self._run_id,
            snapshot_id=snapshot_id,
            sessions=self._sessions,
            evaluated_at=finalized_at,
        )
        quality_publication = self._manifest_store.publish(quality_model)
        source_ids = tuple(item.source_manifest.manifest_id for item in publications)
        run_model = self._complete_run_manifest(
            source_ids=source_ids,
            snapshot_id=snapshot_id,
            finalized_at=finalized_at,
        )
        run_publication = self._manifest_store.publish(run_model)
        snapshot_model = SnapshotManifest(
            snapshot_id=snapshot_id,
            parent_snapshot_id=None,
            run_id=self._run_id,
            code_identity=CODE_IDENTITY,
            configuration_fingerprint=self._configuration_fingerprint,
            data_cutoff_at=self._sessions[-1].close_time,
            decision_eligible_at=finalized_at,
            universe_version_id=CORE_UNIVERSE_VERSION_ID,
            source_manifest_ids=source_ids,
            partitions=tuple(item.partition for item in publications),
            quality_manifest_id=quality_model.quality_manifest_id,
            quality_state="PASS",
            publication_status="COMPLETE",
            created_at=finalized_at,
        )
        payloads = _unique_payloads(publications)
        snapshot_publication = self._manifest_store.publish_snapshot_last(
            snapshot_model,
            request_manifests=tuple(item.request_manifest for item in publications),
            source_manifests=tuple(item.source_manifest for item in publications),
            run_manifest=run_publication,
            quality_manifest=quality_publication,
            received_payloads=payloads,
            selected_partitions=tuple(item.stored_raw for item in publications),
            raw_store=self._raw_store,
        )
        return _PublishedGraph(
            snapshot_model=snapshot_model,
            snapshot_manifest=snapshot_publication,
            request_manifests=tuple(item.request_manifest for item in publications),
            source_manifests=tuple(item.source_manifest for item in publications),
            run_manifest=run_publication,
            quality_manifest=quality_publication,
            payloads=payloads,
        )

    def _complete_run_manifest(
        self,
        *,
        source_ids: tuple[str, ...],
        snapshot_id: str,
        finalized_at: datetime,
    ) -> RunManifest:
        return RunManifest(
            run_id=self._run_id,
            started_at=min(item.requested_at for item in self._publications),
            completed_at=finalized_at,
            data_cutoff_at=self._sessions[-1].close_time,
            decision_eligible_at=finalized_at,
            code_identity=CODE_IDENTITY,
            configuration_fingerprint=self._configuration_fingerprint,
            dependency_lock_sha256=self._dependency_lock_sha256,
            warehouse_schema_version=1,
            command_identity=self._command_identity,
            input_source_manifest_ids=source_ids,
            output_snapshot_id=snapshot_id,
            status="COMPLETE",
            validation_summary=RunValidationSummary(
                expected_instrument_count=len(CORE_UNIVERSE_SYMBOLS),
                complete_source_manifest_count=len(source_ids),
                partial_source_manifest_count=0,
                failed_source_manifest_count=0,
                invalid_source_manifest_count=0,
                warning_count=0,
            ),
            created_at=finalized_at,
        )

    def publish_complete(
        self,
        plan: IncrementalAcquisitionPlan,
        publications: tuple[InstrumentPublication, ...],
        attempt_summary: PublishedAttemptLedgerSummary,
    ) -> str:
        """Publish child last, then publish and verify its active union inventory."""
        if (
            self._parent is None
            or self._baseline_inventory is None
            or self._attempt_plan_manifest is None
            or plan.run_id != self._run_id
            or plan.content_sha256 != attempt_summary.summary.plan_sha256
            or publications != tuple(self._publications)
            or tuple(item.symbol for item in publications) != CORE_UNIVERSE_SYMBOLS
        ):
            raise ImmutableWriteError("Incremental child completion prerequisites disagree.")
        finalized_at = self._clock()
        snapshot_id = f"snapshot-{self._run_id}"
        quality_model = _quality_manifest(
            run_id=self._run_id,
            snapshot_id=snapshot_id,
            sessions=self._sessions,
            evaluated_at=finalized_at,
        )
        quality_publication = self._manifest_store.publish(quality_model)
        source_ids = tuple(item.source_manifest.manifest_id for item in publications)
        run_model = self._complete_run_manifest(
            source_ids=source_ids,
            snapshot_id=snapshot_id,
            finalized_at=finalized_at,
        )
        run_publication = self._manifest_store.publish(run_model)
        snapshot_model = ChildSnapshotManifest(
            snapshot_id=snapshot_id,
            parent_snapshot_id=self._parent.snapshot_model.snapshot_id,
            run_id=self._run_id,
            code_identity=CODE_IDENTITY,
            configuration_fingerprint=self._configuration_fingerprint,
            data_cutoff_at=self._sessions[-1].close_time,
            decision_eligible_at=finalized_at,
            universe_version_id=CORE_UNIVERSE_VERSION_ID,
            source_manifest_ids=source_ids,
            partitions=tuple(item.partition for item in publications),
            quality_manifest_id=quality_model.quality_manifest_id,
            quality_state="PASS",
            created_at=finalized_at,
            parent_snapshot_manifest_sha256=(self._parent.snapshot_manifest.content_sha256),
            attempt_ledger_summary_id=attempt_summary.summary.summary_id,
            attempt_ledger_summary_sha256=attempt_summary.content_sha256,
            attempt_ledger_summary_byte_count=attempt_summary.byte_count,
            attempt_plan_sha256=plan.content_sha256,
        )
        payloads = _unique_payloads(publications)
        snapshot_publication = self._manifest_store.publish_child_snapshot_last(
            snapshot_model,
            parent_snapshot_manifest=self._parent.snapshot_manifest,
            attempt_plan_manifest=self._attempt_plan_manifest,
            attempt_ledger_summary=attempt_summary,
            permitted_ancestor_manifests=self._parent.ancestor_manifests,
            permitted_ancestor_payloads=self._parent.payloads,
            request_manifests=tuple(item.request_manifest for item in publications),
            source_manifests=tuple(item.source_manifest for item in publications),
            run_manifest=run_publication,
            quality_manifest=quality_publication,
            received_payloads=payloads,
            selected_partitions=tuple(item.stored_raw for item in publications),
            raw_store=self._raw_store,
            ancestor_raw_inventory=self._baseline_inventory,
        )
        baseline_paths = {item.relative_path for item in self._baseline_inventory.entries}
        child_entries = _build_exact_child_inventory_entries(
            self._root,
            self._raw_path,
            baseline_inventory=self._baseline_inventory,
            attempt_summary=attempt_summary,
            child_artifacts=(
                self._attempt_plan_manifest,
                *(item.request_manifest for item in publications),
                *(item.source_manifest for item in publications),
                run_publication,
                quality_publication,
                snapshot_publication,
                *payloads,
            ),
        )
        child_inventory = build_raw_vintage_inventory(
            inventory_id=f"raw-inventory-{snapshot_id}",
            snapshot_id=snapshot_id,
            snapshot_manifest_sha256=snapshot_publication.content_sha256,
            entries=child_entries,
        )
        union = build_raw_union_inventory(
            union_inventory_id=f"raw-union-{self._run_id}",
            vintages=(self._baseline_inventory, child_inventory),
        )
        publish_versioned_raw_inventory(
            self._root,
            REHEARSAL_INVENTORY_PATH,
            raw_path=self._raw_path,
            activation_mode="SYNTHETIC_REHEARSAL",
            vintages=(self._baseline_inventory, child_inventory),
            union=union,
        )
        report = verify_versioned_raw_inventory(
            self._root,
            self._raw_path,
            vintages=(self._baseline_inventory, child_inventory),
            union=union,
        )
        if report.status != "PASS":
            raise ImmutableWriteError("Published versioned rehearsal inventory did not pass.")
        exact_repeat_count = sum(
            self._raw_store.project_relative_path(item.stored_raw) in baseline_paths
            for item in publications
        )
        self.completion = _ChildCompletion(
            snapshot_model=snapshot_model,
            snapshot_manifest=snapshot_publication,
            baseline_inventory=self._baseline_inventory,
            child_inventory=child_inventory,
            inventory_report=report,
            exact_repeat_payload_count=exact_repeat_count,
        )
        return snapshot_id


def _destination_path(root: Path, destination: str) -> tuple[Path, bool]:
    if (
        type(destination) is not str
        or destination in {".", ".."}
        or _DESTINATION_PATTERN.fullmatch(destination) is None
    ):
        raise SourceConfigurationError(
            "Rehearsal destination must be one safe leaf name beneath the synthetic base."
        )
    base = governed_lexical_path(REHEARSAL_BASE, root)
    target = governed_lexical_path(base / destination, root)
    if target.parent != base:
        raise SourceConfigurationError("Rehearsal destination escaped its synthetic base.")
    try:
        inspect_existing_components(target, root)
        os.lstat(target)
    except FileNotFoundError:
        return target, False
    except (GovernedFileError, OSError, PathContainmentError) as exc:
        raise ImmutableWriteError("Rehearsal destination cannot be inspected safely.") from exc
    return target, True


def _create_disposable_root(root: Path, target: Path) -> Path:
    base = target.parent
    try:
        ensure_governed_directory(base, root)
        inspect_existing_components(base, root)
        os.mkdir(target)
        inspect_existing_components(target, root)
        ensure_governed_directory(target / "docs", root)
        for relative, payload in _MARKERS.items():
            safe_write_new_bytes(target / Path(relative), payload, root)
        return validate_project_root(target)
    except FileExistsError as exc:
        raise ImmutableWriteError("Rehearsal destination collided during creation.") from exc
    except (GovernedFileError, OSError, PathContainmentError) as exc:
        raise ImmutableWriteError("Rehearsal destination could not be created safely.") from exc


def _validate_existing_disposable_root(root: Path, target: Path) -> Path:
    """Accept only the exact project markers created by the rehearsal."""
    try:
        rehearsal_root = validate_project_root(target)
        if any(
            safe_read_bytes(rehearsal_root / Path(relative), rehearsal_root) != payload
            for relative, payload in _MARKERS.items()
        ):
            raise ImmutableWriteError("Existing rehearsal project markers changed.")
        return rehearsal_root
    except ImmutableWriteError:
        raise
    except (GovernedFileError, OSError, PathContainmentError) as exc:
        raise ImmutableWriteError(
            "Existing rehearsal destination is not an exact recoverable project root."
        ) from exc


def _configuration_fingerprint(
    plan: IncrementalAcquisitionPlan,
    policy: IncrementalRehearsalPolicy,
) -> str:
    return (
        hashlib.sha256(
            _canonical_bytes(
                {
                    "schema_version": CONFIGURATION_VERSION,
                    "plan_sha256": plan.content_sha256,
                    "read_timeout_seconds": policy.read_timeout_seconds,
                    "max_response_bytes": policy.max_response_bytes,
                    "max_requests_per_minute": policy.max_requests_per_minute,
                    "max_adapter_attempts_per_symbol": ADAPTER_ATTEMPTS_PER_SYMBOL,
                    "max_adapter_attempts_total": ADAPTER_ATTEMPTS_TOTAL,
                    "max_http_egresses_total": HTTP_EGRESSES_TOTAL,
                }
            )
        )
        .hexdigest()
        .upper()
    )


def _validated_sessions(cutoff: date) -> tuple[XNYSSession, ...]:
    if type(cutoff) is not date or cutoff <= FROZEN_PARENT_CUTOFF:
        raise SourceConfigurationError(
            "Incremental rehearsal cutoff must be newer than the frozen parent cutoff."
        )
    try:
        sessions = xnys_sessions(FROZEN_HISTORY_START, cutoff)
    except TradingCalendarError as exc:
        raise SourceConfigurationError("Incremental rehearsal XNYS window is invalid.") from exc
    if (
        not sessions
        or sessions[0].session_date != FROZEN_HISTORY_START
        or sessions[-1].session_date != cutoff
    ):
        raise SourceConfigurationError("Incremental rehearsal cutoff is not an XNYS session.")
    return sessions


def _manifest_identity_path(raw_path: Path, kind: str, identity: str) -> Path:
    digest = hashlib.sha256(identity.encode("utf-8")).hexdigest().upper()
    return raw_path / "manifests" / kind / "identity-sha256" / digest[:2] / f"{digest}.json"


def _load_published_manifest[M: BaseModel](
    root: Path,
    raw_path: Path,
    manifest_store: ImmutableManifestStore,
    *,
    kind: str,
    identity: str,
    model_class: type[M],
    identity_of: Callable[[M], str],
) -> tuple[PublishedManifest, M]:
    """Reconstitute one publication only after canonical byte verification."""
    path = _manifest_identity_path(raw_path, kind, identity)
    try:
        payload = safe_read_bytes(path, root)
        model = model_class.model_validate_json(payload, strict=False)
    except (
        GovernedFileError,
        OSError,
        PathContainmentError,
        ValidationError,
        ValueError,
    ) as exc:
        raise ImmutableWriteError(
            f"Recoverable rehearsal {kind} manifest {identity} is unavailable or invalid."
        ) from exc
    try:
        canonical = canonical_manifest_bytes(cast(ManifestModel, model))
    except ImmutableWriteError:
        raise
    if identity_of(model) != identity or canonical != payload:
        raise ImmutableWriteError(
            f"Recoverable rehearsal {kind} manifest {identity} is not canonical."
        )
    publication = PublishedManifest(
        kind=kind,
        manifest_id=identity,
        path=path,
        content_sha256=hashlib.sha256(payload).hexdigest().upper(),
        byte_count=len(payload),
        created=False,
    )
    return manifest_store.verify(publication), model


def _expected_source_manifest(
    *,
    run_id: str,
    request_manifest_id: str,
    symbol: str,
    attempt_number: int,
    sessions: tuple[XNYSSession, ...],
    retrieval_started_at: datetime,
    retrieval_time: datetime,
    payload: bytes,
    record_count: int,
) -> SourceManifest:
    digest = hashlib.sha256(payload).hexdigest().upper()
    return SourceManifest(
        source_manifest_id=(
            f"source-{run_id}-{symbol.casefold()}-attempt-{attempt_number}-complete"
        ),
        source_name="MRIE synthetic Yahoo-shaped rehearsal",
        source_version="mrie.synthetic.v1",
        source_type="SYNTHETIC_TEST",
        request_or_document_identity=request_manifest_id,
        retrieval_started_at=retrieval_started_at,
        retrieval_time=retrieval_time,
        coverage_start=sessions[0].close_time,
        coverage_end=sessions[-1].close_time,
        publication_time=None,
        content_sha256=digest,
        byte_count=len(payload),
        record_count=record_count,
        source_schema_version=RAW_SCHEMA_VERSION,
        schema_mapping_version="mrie.yfinance.v1",
        licensing_status="SYNTHETIC_ONLY",
        licensing_notes="Deterministic fixture bytes; no provider or network contact.",
        retention_constraints=("SYNTHETIC_ONLY",),
        run_id=run_id,
        status=SourceManifestStatus.COMPLETE,
        created_at=retrieval_time,
    )


def _recover_instrument_publication(
    root: Path,
    raw_path: Path,
    raw_store: ImmutablePayloadStore,
    manifest_store: ImmutableManifestStore,
    *,
    run_id: str,
    request: HistoryRequest,
    sessions: tuple[XNYSSession, ...],
    policy: IncrementalRehearsalPolicy,
    attempt_number: int,
    requested_at: datetime,
    retrieval_started_at: datetime,
    retrieval_time: datetime,
) -> InstrumentPublication:
    """Reload one exact deterministic publication without invoking a client."""
    expected_request = _request_manifest(
        request,
        run_id=run_id,
        requested_at=requested_at,
        policy=policy,
    )
    request_publication, request_model = _load_published_manifest(
        root,
        raw_path,
        manifest_store,
        kind=ManifestKind.REQUEST,
        identity=expected_request.request_manifest_id,
        model_class=YFinanceRequestManifest,
        identity_of=lambda model: model.request_manifest_id,
    )
    if request_model != expected_request:
        raise ImmutableWriteError("Recovered rehearsal request manifest changed.")
    if request_model.requested_at > retrieval_started_at:
        raise ImmutableWriteError("Recovered rehearsal response predates its request.")

    raw_payload, _aligned_payload = _fixture_documents(request.symbol, sessions)
    parsed = parse_yahoo_chart_v8(raw_payload, request)
    if tuple(record.session_date for record in parsed.records) != tuple(
        session.session_date for session in sessions
    ):
        raise ImmutableWriteError("Recovered rehearsal fixture sessions changed.")
    expected_source = _expected_source_manifest(
        run_id=run_id,
        request_manifest_id=expected_request.request_manifest_id,
        symbol=request.symbol,
        attempt_number=attempt_number,
        sessions=sessions,
        retrieval_started_at=retrieval_started_at,
        retrieval_time=retrieval_time,
        payload=raw_payload,
        record_count=len(parsed.records),
    )
    source_publication, source_model = _load_published_manifest(
        root,
        raw_path,
        manifest_store,
        kind=ManifestKind.SOURCE,
        identity=expected_source.source_manifest_id,
        model_class=SourceManifest,
        identity_of=lambda model: model.source_manifest_id,
    )
    if source_model != expected_source:
        raise ImmutableWriteError("Recovered rehearsal source manifest changed.")

    digest = hashlib.sha256(raw_payload).hexdigest().upper()
    stored = raw_store.verify(
        StoredPayload(
            path=raw_store.base_path / "sha256" / digest[:2] / f"{digest}.json",
            content_sha256=digest,
            byte_count=len(raw_payload),
            created=False,
        )
    )
    if safe_read_bytes(stored.path, root) != raw_payload:
        raise ImmutableWriteError("Recovered rehearsal raw fixture bytes changed.")
    partition = SnapshotPartition(
        path=raw_store.project_relative_path(stored),
        sha256=stored.content_sha256,
        byte_count=stored.byte_count,
        record_count=len(parsed.records),
        schema_version=RAW_SCHEMA_VERSION,
        min_event_time=sessions[0].close_time,
        max_event_time=sessions[-1].close_time,
        min_availability_time=retrieval_time,
        max_availability_time=retrieval_time,
    )
    return InstrumentPublication(
        symbol=request.symbol,
        requested_at=request_model.requested_at,
        request_manifest=request_publication,
        source_manifest=source_publication,
        source_model=source_model,
        stored_raw=stored,
        partition=partition,
        record_count=len(parsed.records),
    )


def _expected_run_manifest(
    *,
    run_id: str,
    snapshot_id: str,
    sessions: tuple[XNYSSession, ...],
    publications: tuple[InstrumentPublication, ...],
    finalized_at: datetime,
    dependency_lock_sha256: str,
    configuration_fingerprint: str,
    command_identity: str,
) -> RunManifest:
    source_ids = tuple(item.source_manifest.manifest_id for item in publications)
    return RunManifest(
        run_id=run_id,
        started_at=min(item.requested_at for item in publications),
        completed_at=finalized_at,
        data_cutoff_at=sessions[-1].close_time,
        decision_eligible_at=finalized_at,
        code_identity=CODE_IDENTITY,
        configuration_fingerprint=configuration_fingerprint,
        dependency_lock_sha256=dependency_lock_sha256,
        warehouse_schema_version=1,
        command_identity=command_identity,
        input_source_manifest_ids=source_ids,
        output_snapshot_id=snapshot_id,
        status="COMPLETE",
        validation_summary=RunValidationSummary(
            expected_instrument_count=len(CORE_UNIVERSE_SYMBOLS),
            complete_source_manifest_count=len(source_ids),
            partial_source_manifest_count=0,
            failed_source_manifest_count=0,
            invalid_source_manifest_count=0,
            warning_count=0,
        ),
        created_at=finalized_at,
    )


def _raw_file_identities(
    root: Path,
    raw_path: Path,
    *,
    manifests: tuple[PublishedManifest, ...],
    payloads: tuple[StoredPayload, ...],
) -> tuple[RawInventoryFileIdentity, ...]:
    identities: dict[str, RawInventoryFileIdentity] = {}
    if raw_path != root / REHEARSAL_RAW_PATH:
        raise ImmutableWriteError("Recovered parent raw root identity changed.")
    for path, byte_count, content_sha256 in (
        *((item.path, item.byte_count, item.content_sha256) for item in manifests),
        *((item.path, item.byte_count, item.content_sha256) for item in payloads),
    ):
        try:
            relative = path.relative_to(root).as_posix()
        except ValueError as exc:
            raise ImmutableWriteError("Recovered parent member escaped its raw root.") from exc
        identity = RawInventoryFileIdentity(
            relative_path=relative,
            byte_count=byte_count,
            sha256=content_sha256,
        )
        previous = identities.get(relative)
        if previous is not None and previous != identity:
            raise ImmutableWriteError("Recovered parent raw identities conflict.")
        identities[relative] = identity
    return tuple(identities[path] for path in sorted(identities))


def _recover_parent_graph(
    root: Path,
    *,
    cutoff: date,
    policy: IncrementalRehearsalPolicy,
    run_id: str,
    dependency_lock_sha256: str,
    configuration_fingerprint: str,
    command_identity: str,
) -> tuple[_PublishedGraph, RawVintageInventoryManifest]:
    raw_path = root / REHEARSAL_RAW_PATH
    raw_store = ImmutablePayloadStore(root, raw_path / "responses")
    manifest_store = ImmutableManifestStore(root, raw_path / "manifests")
    parent_run_id = f"parent-{run_id}"
    parent_snapshot_id = f"snapshot-{parent_run_id}"
    parent_sessions = xnys_sessions(FROZEN_HISTORY_START, FROZEN_PARENT_CUTOFF)
    parent_plan = build_incremental_plan(
        run_id=parent_run_id,
        mode=IncrementalAcquisitionMode.REHEARSE,
        start=FROZEN_HISTORY_START,
        end=FROZEN_PARENT_CUTOFF + timedelta(days=1),
    )
    origin = datetime.combine(cutoff + timedelta(days=1), time(12, 0), tzinfo=UTC)
    publications = tuple(
        _recover_instrument_publication(
            root,
            raw_path,
            raw_store,
            manifest_store,
            run_id=parent_run_id,
            request=request,
            sessions=parent_sessions,
            policy=policy,
            attempt_number=1,
            requested_at=origin + timedelta(microseconds=(ordinal - 1) * 3),
            retrieval_started_at=origin + timedelta(microseconds=(ordinal - 1) * 3 + 1),
            retrieval_time=origin + timedelta(microseconds=(ordinal - 1) * 3 + 2),
        )
        for ordinal, request in enumerate(parent_plan.requests, start=1)
    )
    finalized_at = origin + timedelta(microseconds=len(CORE_UNIVERSE_SYMBOLS) * 3)
    quality_expected = _quality_manifest(
        run_id=parent_run_id,
        snapshot_id=parent_snapshot_id,
        sessions=parent_sessions,
        evaluated_at=finalized_at,
    )
    quality_publication, quality_model = _load_published_manifest(
        root,
        raw_path,
        manifest_store,
        kind=ManifestKind.QUALITY,
        identity=quality_expected.quality_manifest_id,
        model_class=QualityManifest,
        identity_of=lambda model: model.quality_manifest_id,
    )
    if quality_model != quality_expected:
        raise ImmutableWriteError("Recovered rehearsal parent quality manifest changed.")
    run_expected = _expected_run_manifest(
        run_id=parent_run_id,
        snapshot_id=parent_snapshot_id,
        sessions=parent_sessions,
        publications=publications,
        finalized_at=finalized_at,
        dependency_lock_sha256=dependency_lock_sha256,
        configuration_fingerprint=configuration_fingerprint,
        command_identity=f"{command_identity} --disposable-parent",
    )
    run_identity = run_manifest_identity(parent_run_id, "COMPLETE")
    run_publication, run_model = _load_published_manifest(
        root,
        raw_path,
        manifest_store,
        kind=ManifestKind.RUN,
        identity=run_identity,
        model_class=RunManifest,
        identity_of=lambda model: run_manifest_identity(model.run_id, model.status),
    )
    if run_model != run_expected:
        raise ImmutableWriteError("Recovered rehearsal parent run manifest changed.")
    source_ids = tuple(item.source_manifest.manifest_id for item in publications)
    snapshot_expected = SnapshotManifest(
        snapshot_id=parent_snapshot_id,
        parent_snapshot_id=None,
        run_id=parent_run_id,
        code_identity=CODE_IDENTITY,
        configuration_fingerprint=configuration_fingerprint,
        data_cutoff_at=parent_sessions[-1].close_time,
        decision_eligible_at=finalized_at,
        universe_version_id=CORE_UNIVERSE_VERSION_ID,
        source_manifest_ids=source_ids,
        partitions=tuple(item.partition for item in publications),
        quality_manifest_id=quality_expected.quality_manifest_id,
        quality_state="PASS",
        publication_status="COMPLETE",
        created_at=finalized_at,
    )
    snapshot_publication, snapshot_model = _load_published_manifest(
        root,
        raw_path,
        manifest_store,
        kind=ManifestKind.SNAPSHOT,
        identity=parent_snapshot_id,
        model_class=SnapshotManifest,
        identity_of=lambda model: model.snapshot_id,
    )
    if snapshot_model != snapshot_expected:
        raise ImmutableWriteError("Recovered rehearsal parent snapshot changed.")
    payloads = _unique_payloads(publications)
    graph = _PublishedGraph(
        snapshot_model=snapshot_model,
        snapshot_manifest=snapshot_publication,
        request_manifests=tuple(item.request_manifest for item in publications),
        source_manifests=tuple(item.source_manifest for item in publications),
        run_manifest=run_publication,
        quality_manifest=quality_publication,
        payloads=payloads,
    )
    baseline = build_raw_vintage_inventory(
        inventory_id=f"raw-inventory-{parent_snapshot_id}",
        snapshot_id=parent_snapshot_id,
        snapshot_manifest_sha256=snapshot_publication.content_sha256,
        entries=_raw_file_identities(
            root,
            raw_path,
            manifests=(
                *graph.request_manifests,
                *graph.source_manifests,
                graph.run_manifest,
                graph.quality_manifest,
                graph.snapshot_manifest,
            ),
            payloads=graph.payloads,
        ),
    )
    return graph, baseline


@dataclass(frozen=True, slots=True)
class _RecoveredFinalization:
    plan_publication: PublishedManifest
    attempt_summary: PublishedAttemptLedgerSummary
    parent: _PublishedGraph
    baseline_inventory: RawVintageInventoryManifest
    publications: tuple[InstrumentPublication, ...]


def _recover_sealed_finalization(
    root: Path,
    *,
    plan: IncrementalAcquisitionPlan,
    sessions: tuple[XNYSSession, ...],
    policy: IncrementalRehearsalPolicy,
    dependency_lock_sha256: str,
    configuration_fingerprint: str,
    command_identity: str,
) -> _RecoveredFinalization:
    """Verify a sealed run fully before any synthetic client can be constructed."""
    raw_path = root / REHEARSAL_RAW_PATH
    raw_store = ImmutablePayloadStore(root, raw_path / "responses")
    manifest_store = ImmutableManifestStore(root, raw_path / "manifests")
    plan_publication, persisted_plan = _load_published_manifest(
        root,
        raw_path,
        manifest_store,
        kind=ManifestKind.PLAN,
        identity=plan.plan_manifest_id,
        model_class=IncrementalAcquisitionPlan,
        identity_of=lambda model: model.plan_manifest_id,
    )
    if (
        persisted_plan != plan
        or plan_publication.content_sha256 != plan.content_sha256
        or plan_publication.byte_count != len(plan.canonical_bytes())
    ):
        raise ImmutableWriteError("Existing rehearsal plan does not match this invocation.")

    ledger_path = raw_path / "attempt-ledgers" / plan.run_id
    if safe_read_bytes(ledger_path / "summary.json", root, required=False) is None:
        raise ImmutableWriteError(
            "Existing rehearsal destination has no sealed finalization to recover."
        )
    ledger = ImmutableAttemptLedger(
        root,
        ledger_path,
        run_id=plan.run_id,
        plan_sha256=plan.content_sha256,
        create_missing_directories=False,
    )
    summary = ledger.summarize(
        require_complete=True,
        recorded_at=sessions[-1].close_time,
    )
    ledger.verify_summary(summary, require_complete=True)
    terminal = summary.summary
    if (
        terminal.run_id != plan.run_id
        or terminal.plan_sha256 != plan.content_sha256
        or terminal.adapter_reservation_count != len(CORE_UNIVERSE_SYMBOLS)
        or terminal.adapter_outcome_count != len(CORE_UNIVERSE_SYMBOLS)
        or terminal.egress_reservation_count != len(CORE_UNIVERSE_SYMBOLS)
        or terminal.egress_disposition_count != len(CORE_UNIVERSE_SYMBOLS)
        or terminal.logical_request_count != len(CORE_UNIVERSE_SYMBOLS)
        or terminal.no_contact_count != len(CORE_UNIVERSE_SYMBOLS)
        or terminal.contacted_count != 0
        or terminal.contact_possible_count != 0
        or terminal.authority_consumed
        or not terminal.complete
        or tuple(item.symbol for item in terminal.per_symbol_adapter_counts)
        != CORE_UNIVERSE_SYMBOLS
        or any(item.adapter_attempt_count != 1 for item in terminal.per_symbol_adapter_counts)
    ):
        raise ImmutableWriteError("Sealed rehearsal attempt summary is not exact core19.")
    attempts = ledger.verified_adapter_attempts(require_complete=True)
    if len(attempts) != len(CORE_UNIVERSE_SYMBOLS):
        raise ImmutableWriteError("Sealed rehearsal attempts are not exact core19.")
    publications: list[InstrumentPublication] = []
    for ordinal, (request, attempt) in enumerate(
        zip(plan.requests, attempts, strict=True), start=1
    ):
        reservation = attempt.reservation
        if (
            reservation.run_id != plan.run_id
            or reservation.plan_sha256 != plan.content_sha256
            or reservation.symbol != request.symbol
            or reservation.logical_request_ordinal != ordinal
            or reservation.symbol_attempt_ordinal != 1
            or reservation.adapter_attempt_ordinal != ordinal
            or reservation.endpoint_identity != endpoint_identity_for(request.symbol)
            or attempt.outcome.outcome is not AdapterOutcome.SUCCEEDED
            or attempt.outcome.detail_code != "MATERIALIZED_AND_PUBLISHED"
            or attempt.outcome.recorded_at != reservation.reserved_at + timedelta(microseconds=5)
            or attempt.egress_disposition is None
            or attempt.egress_disposition.disposition is not EgressDisposition.NO_CONTACT
            or attempt.egress_disposition.recorded_at
            != reservation.reserved_at + timedelta(microseconds=2)
        ):
            raise ImmutableWriteError("Sealed rehearsal attempt evidence changed.")
        publications.append(
            _recover_instrument_publication(
                root,
                raw_path,
                raw_store,
                manifest_store,
                run_id=plan.run_id,
                request=request,
                sessions=sessions,
                policy=policy,
                attempt_number=reservation.symbol_attempt_ordinal,
                requested_at=reservation.reserved_at,
                retrieval_started_at=reservation.reserved_at + timedelta(microseconds=3),
                retrieval_time=reservation.reserved_at + timedelta(microseconds=4),
            )
        )
    if terminal.recorded_at != attempts[-1].outcome.recorded_at + timedelta(microseconds=1):
        raise ImmutableWriteError("Sealed rehearsal summary timestamp changed.")
    parent, baseline = _recover_parent_graph(
        root,
        cutoff=sessions[-1].session_date,
        policy=policy,
        run_id=plan.run_id,
        dependency_lock_sha256=dependency_lock_sha256,
        configuration_fingerprint=configuration_fingerprint,
        command_identity=command_identity,
    )
    return _RecoveredFinalization(
        plan_publication=plan_publication,
        attempt_summary=summary,
        parent=parent,
        baseline_inventory=baseline,
        publications=tuple(publications),
    )


def _rehearsal_result(
    *,
    validated_root: Path,
    rehearsal_root: Path,
    run_id: str,
    cutoff: date,
    plan: IncrementalAcquisitionPlan,
    sessions: tuple[XNYSSession, ...],
    parent: _PublishedGraph,
    publications: tuple[InstrumentPublication, ...],
    attempt_summary: PublishedAttemptLedgerSummary,
    completion: _ChildCompletion,
) -> IncrementalRehearsalResult:
    summary = attempt_summary.summary
    if (
        tuple(item.symbol for item in publications) != CORE_UNIVERSE_SYMBOLS
        or summary.adapter_reservation_count != len(CORE_UNIVERSE_SYMBOLS)
        or summary.egress_reservation_count != len(CORE_UNIVERSE_SYMBOLS)
        or summary.no_contact_count != len(CORE_UNIVERSE_SYMBOLS)
        or summary.contacted_count
        or summary.contact_possible_count
        or summary.authority_consumed
    ):
        raise ImmutableWriteError("Incremental rehearsal authority evidence is inconsistent.")
    parent_session_count = FROZEN_PARENT_SESSION_COUNT
    return IncrementalRehearsalResult(
        destination_root=rehearsal_root,
        destination=rehearsal_root.relative_to(validated_root).as_posix(),
        run_id=run_id,
        cutoff=cutoff,
        first_session=sessions[0].session_date,
        parent_session_count_per_symbol=parent_session_count,
        session_count_per_symbol=len(sessions),
        added_session_count_per_symbol=len(sessions) - parent_session_count,
        plan_sha256=plan.content_sha256,
        parent_snapshot_id=parent.snapshot_model.snapshot_id,
        parent_snapshot_sha256=parent.snapshot_manifest.content_sha256,
        child_snapshot_id=completion.snapshot_model.snapshot_id,
        child_snapshot_sha256=completion.snapshot_manifest.content_sha256,
        instrument_count=len(publications),
        total_record_count=sum(item.record_count for item in publications),
        request_manifest_count=len(publications),
        source_manifest_count=len(publications),
        adapter_attempt_count=summary.adapter_reservation_count,
        egress_reservation_count=summary.egress_reservation_count,
        no_contact_count=summary.no_contact_count,
        contacted_count=summary.contacted_count,
        contact_possible_count=summary.contact_possible_count,
        authority_consumed=summary.authority_consumed,
        exact_repeat_payload_count=completion.exact_repeat_payload_count,
        raw_file_count=completion.inventory_report.file_count,
        raw_byte_total=completion.inventory_report.byte_total,
        raw_union_inventory_id=f"raw-union-{run_id}",
        inventory_status=completion.inventory_report.status,
    )


def render_incremental_rehearsal(result: IncrementalRehearsalResult) -> str:
    """Render a concise secret-free human summary."""
    return "\n".join(
        (
            "MRIE incremental vintage rehearsal: PASS",
            f"Mode: {result.mode}; authority: {result.authority_state}",
            f"Destination: {result.destination}",
            (
                f"Core universe: {result.instrument_count} instruments; "
                f"{result.session_count_per_symbol} XNYS sessions each"
            ),
            (
                f"Extension: {result.parent_session_count_per_symbol} parent sessions + "
                f"{result.added_session_count_per_symbol} newer sessions"
            ),
            (
                f"Attempts: {result.adapter_attempt_count}; egress reservations: "
                f"{result.egress_reservation_count}; NO_CONTACT: {result.no_contact_count}"
            ),
            (
                f"Ceilings: {result.max_adapter_attempts_per_symbol} per symbol / "
                f"{result.max_adapter_attempts_total} adapter / "
                f"{result.max_http_egresses_total} HTTP"
            ),
            (
                f"Parent: {result.parent_snapshot_id}; child: {result.child_snapshot_id}; "
                f"inventory: {result.inventory_status}"
            ),
        )
    )


def run_incremental_vintage(
    *,
    mode: str,
    root: Path,
    cutoff: date,
    run_id: str,
    destination: str,
    policy: IncrementalRehearsalPolicy | None = None,
) -> IncrementalRehearsalResult:
    """Run the IR-I1 rehearsal, or refuse every non-rehearsal mode immediately.

    The mode guard intentionally precedes root inspection, destination creation,
    ledger construction, and any client construction.  A future ``RUN`` requires a
    separately reviewed Tier 1 implementation and authorization.
    """
    if type(mode) is not str or mode != REHEARSAL_MODE:
        raise SourceAccessNotAuthorizedError(
            "IR-I1 authorizes REHEARSE only; RUN and source/network access are refused."
        )
    if policy is None:
        policy = IncrementalRehearsalPolicy()
    elif type(policy) is not IncrementalRehearsalPolicy:
        raise SourceConfigurationError("Incremental rehearsal policy is invalid.")
    validated_root = validate_project_root(root)
    target, destination_exists = _destination_path(validated_root, destination)
    sessions = _validated_sessions(cutoff)
    try:
        plan = build_incremental_plan(
            run_id=run_id,
            mode=IncrementalAcquisitionMode.REHEARSE,
            start=FROZEN_HISTORY_START,
            end=cutoff + timedelta(days=1),
        )
    except (ValidationError, ValueError) as exc:
        raise SourceConfigurationError("Incremental rehearsal plan is invalid.") from exc
    lock_payload = safe_read_bytes(validated_root / "requirements.lock", validated_root)
    dependency_lock_sha256 = hashlib.sha256(lock_payload).hexdigest().upper()
    fingerprint = _configuration_fingerprint(plan, policy)
    command_identity = (
        f'& "{validated_root / ".venv/Scripts/python.exe"}" -I -S -B -P '
        f'"{validated_root / "scripts/ir_r1_run.py"}" --mode REHEARSE '
        f"--cutoff {cutoff.isoformat()} "
        f"--run-id {run_id} --destination {destination}"
    )
    if destination_exists:
        rehearsal_root = _validate_existing_disposable_root(validated_root, target)
        recovered = _recover_sealed_finalization(
            rehearsal_root,
            plan=plan,
            sessions=sessions,
            policy=policy,
            dependency_lock_sha256=dependency_lock_sha256,
            configuration_fingerprint=fingerprint,
            command_identity=command_identity,
        )
        recovery_clock = _DeterministicClock(
            recovered.attempt_summary.summary.recorded_at + timedelta(microseconds=1)
        )
        child_destination = IncrementalRawDestination(
            rehearsal_root,
            run_id=run_id,
            sessions=sessions,
            policy=policy,
            clock=recovery_clock,
            dependency_lock_sha256=dependency_lock_sha256,
            configuration_fingerprint=fingerprint,
            command_identity=command_identity,
            attempt_plan_manifest=recovered.plan_publication,
            parent=recovered.parent,
            baseline_inventory=recovered.baseline_inventory,
            recovered_publications=recovered.publications,
        )
        publication_id = child_destination.publish_complete(
            plan,
            recovered.publications,
            recovered.attempt_summary,
        )
        completion = child_destination.completion
        if completion is None or publication_id != completion.snapshot_model.snapshot_id:
            raise ImmutableWriteError("Recovered rehearsal finalization was not retained.")
        return _rehearsal_result(
            validated_root=validated_root,
            rehearsal_root=rehearsal_root,
            run_id=run_id,
            cutoff=cutoff,
            plan=plan,
            sessions=sessions,
            parent=recovered.parent,
            publications=recovered.publications,
            attempt_summary=recovered.attempt_summary,
            completion=completion,
        )
    rehearsal_root = _create_disposable_root(validated_root, target)
    clock = _DeterministicClock(
        datetime.combine(cutoff + timedelta(days=1), time(12, 0), tzinfo=UTC)
    )

    parent_run_id = f"parent-{run_id}"
    parent_snapshot_id = f"snapshot-{parent_run_id}"
    parent_sessions = xnys_sessions(FROZEN_HISTORY_START, FROZEN_PARENT_CUTOFF)
    if (
        len(parent_sessions) != FROZEN_PARENT_SESSION_COUNT
        or parent_sessions[0].session_date != FROZEN_HISTORY_START
        or parent_sessions[-1].session_date != FROZEN_PARENT_CUTOFF
        or sessions[:FROZEN_PARENT_SESSION_COUNT] != parent_sessions
    ):
        raise SourceConfigurationError(
            "Disposable parent does not reproduce the frozen 400-session baseline window."
        )
    parent_plan = build_incremental_plan(
        run_id=parent_run_id,
        mode=IncrementalAcquisitionMode.REHEARSE,
        start=FROZEN_HISTORY_START,
        end=FROZEN_PARENT_CUTOFF + timedelta(days=1),
    )
    parent_destination = IncrementalRawDestination(
        rehearsal_root,
        run_id=parent_run_id,
        sessions=parent_sessions,
        policy=policy,
        clock=clock,
        dependency_lock_sha256=dependency_lock_sha256,
        configuration_fingerprint=fingerprint,
        command_identity=f"{command_identity} --disposable-parent",
    )
    parent_publications: list[InstrumentPublication] = []
    for request in parent_plan.requests:
        requested_at = clock()
        parent_destination._publish_request(request, requested_at=requested_at)
        pending = _synthetic_pending(request, parent_sessions, clock)
        publication = parent_destination.materialize(
            request,
            pending,
            requested_at=requested_at,
            attempt_number=1,
        )
        parent_destination._publications.append(publication)
        parent_publications.append(publication)
    parent = parent_destination.publish_initial_snapshot(
        tuple(parent_publications),
        snapshot_id=parent_snapshot_id,
    )
    baseline_entries, baseline_findings = inventory_raw_tree(
        rehearsal_root, parent_destination.raw_path
    )
    if baseline_findings:
        raise ImmutableWriteError("Synthetic parent raw inventory cannot be enumerated.")
    baseline_inventory = build_raw_vintage_inventory(
        inventory_id=f"raw-inventory-{parent_snapshot_id}",
        snapshot_id=parent_snapshot_id,
        snapshot_manifest_sha256=parent.snapshot_manifest.content_sha256,
        entries=raw_inventory_file_identities(baseline_entries),
    )
    baseline_union = build_raw_union_inventory(
        union_inventory_id=f"raw-union-{parent_run_id}",
        vintages=(baseline_inventory,),
    )
    publish_versioned_raw_inventory(
        rehearsal_root,
        REHEARSAL_INVENTORY_PATH,
        raw_path=parent_destination.raw_path,
        activation_mode="SYNTHETIC_REHEARSAL",
        vintages=(baseline_inventory,),
        union=baseline_union,
    )

    attempt_plan_manifest = ImmutableManifestStore(
        rehearsal_root,
        rehearsal_root / REHEARSAL_RAW_PATH / "manifests",
    ).publish(plan)

    ledger = ImmutableAttemptLedger(
        rehearsal_root,
        rehearsal_root / REHEARSAL_RAW_PATH / "attempt-ledgers" / run_id,
        run_id=run_id,
        plan_sha256=plan.content_sha256,
    )
    child_destination = IncrementalRawDestination(
        rehearsal_root,
        run_id=run_id,
        sessions=sessions,
        policy=policy,
        clock=clock,
        dependency_lock_sha256=dependency_lock_sha256,
        configuration_fingerprint=fingerprint,
        command_identity=command_identity,
        attempt_plan_manifest=attempt_plan_manifest,
        parent=parent,
        baseline_inventory=baseline_inventory,
    )
    client = SyntheticNoContactClient(ledger, sessions, clock)
    acquisition: IncrementalRunResult[InstrumentPublication] = run_incremental_acquisition(
        plan,
        client=client,
        destination=child_destination,
        ledger=ledger,
        retry_policy=RetryPolicy(
            max_attempts=ADAPTER_ATTEMPTS_PER_SYMBOL,
            base_backoff_seconds=policy.base_backoff_seconds,
            max_backoff_seconds=policy.max_backoff_seconds,
            jitter_seconds=policy.jitter_seconds,
        ),
        clock=clock,
        sleep=lambda _seconds: None,
        jitter_fraction=lambda: 0.0,
    )
    completion = child_destination.completion
    if completion is None or acquisition.publication_id != completion.snapshot_model.snapshot_id:
        raise ImmutableWriteError("Incremental rehearsal child completion was not retained.")
    return _rehearsal_result(
        validated_root=validated_root,
        rehearsal_root=rehearsal_root,
        run_id=run_id,
        cutoff=cutoff,
        plan=plan,
        sessions=sessions,
        parent=parent,
        publications=acquisition.publications,
        attempt_summary=acquisition.attempt_summary,
        completion=completion,
    )
