"""Normalization of parsed raw history into ``mrie.observation.v1`` long records."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Final

import pyarrow as pa  # type: ignore[import-untyped]
import pyarrow.parquet as pq  # type: ignore[import-untyped]

from mrie.errors import SilverEvidenceError
from mrie.silver.manifests import (
    ADMISSION_LABELS,
    OBSERVATION_SCHEMA_VERSION,
    SILVER_TRANSFORMATION_VERSION,
)
from mrie.silver.reader import RawInstrumentEvidence, RawSnapshotEvidence
from mrie.sources.models import SourceRecord

CONTRACT_VERSION: Final[str] = "mrie.contracts.v1"
CURRENCY: Final[str] = "USD"


@dataclass(frozen=True, slots=True)
class _FieldSpec:
    field_name: str
    attribute: str
    unit: str
    currency: str | None
    analytical_role: str
    price_basis: str | None
    always_present: bool


ALWAYS_PRESENT_FIELDS: Final[tuple[_FieldSpec, ...]] = (
    _FieldSpec("price.open", "open", "currency_per_share", CURRENCY, "MEASURE", "RAW", True),
    _FieldSpec("price.high", "high", "currency_per_share", CURRENCY, "MEASURE", "RAW", True),
    _FieldSpec("price.low", "low", "currency_per_share", CURRENCY, "MEASURE", "RAW", True),
    _FieldSpec("price.close", "close", "currency_per_share", CURRENCY, "MEASURE", "RAW", True),
    _FieldSpec(
        "price.adjusted_close",
        "adjusted_close",
        "currency_per_share",
        CURRENCY,
        "MEASURE",
        "TOTAL_RETURN_ADJUSTED",
        True,
    ),
    _FieldSpec("volume.shares", "volume", "shares", None, "MEASURE", None, True),
)
SPARSE_FIELDS: Final[tuple[_FieldSpec, ...]] = (
    _FieldSpec(
        "distribution.cash_per_share",
        "cash_distribution",
        "currency_per_share",
        CURRENCY,
        "ADJUSTMENT_INPUT",
        None,
        False,
    ),
    _FieldSpec(
        "corporate_action.split_factor",
        "split_factor",
        "ratio",
        None,
        "ADJUSTMENT_INPUT",
        None,
        False,
    ),
)
FIELD_NAMES: Final[tuple[str, ...]] = tuple(
    spec.field_name for spec in (*ALWAYS_PRESENT_FIELDS, *SPARSE_FIELDS)
)


@dataclass(frozen=True, slots=True)
class ObservationSummary:
    """Content-free summary of one normalized observation table."""

    record_count: int
    instruments: tuple[str, ...]
    session_dates: tuple[date, ...]
    field_counts: dict[str, int]
    min_event_time: datetime
    max_event_time: datetime
    min_availability_time: datetime
    max_availability_time: datetime


def observation_arrow_schema() -> pa.Schema:
    """Return the Arrow schema of ``mrie.observation.v1`` Parquet partitions."""
    timestamp = pa.timestamp("us", tz="UTC")
    return pa.schema(
        [
            pa.field("schema_version", pa.string(), nullable=False),
            pa.field("contract_version", pa.string(), nullable=False),
            pa.field("observation_id", pa.string(), nullable=False),
            pa.field("instrument_version_id", pa.string(), nullable=False),
            pa.field("symbol", pa.string(), nullable=False),
            pa.field("field_name", pa.string(), nullable=False),
            pa.field("numeric_value", pa.float64(), nullable=False),
            pa.field("unit", pa.string(), nullable=False),
            pa.field("currency", pa.string(), nullable=True),
            pa.field("evidence_category", pa.string(), nullable=False),
            pa.field("analytical_role", pa.string(), nullable=False),
            pa.field("session_date", pa.date32(), nullable=False),
            pa.field("event_time", timestamp, nullable=False),
            pa.field("availability_time", timestamp, nullable=False),
            pa.field("retrieval_time", timestamp, nullable=False),
            pa.field("processing_time", timestamp, nullable=False),
            pa.field("revision_id", pa.string(), nullable=False),
            pa.field("vintage", pa.string(), nullable=False),
            pa.field("source_record_id", pa.string(), nullable=False),
            pa.field("source_manifest_id", pa.string(), nullable=False),
            pa.field("transformation_version", pa.string(), nullable=False),
            pa.field("run_id", pa.string(), nullable=False),
            pa.field("quality_flags", pa.list_(pa.string()), nullable=False),
            pa.field("price_basis", pa.string(), nullable=True),
            pa.field("immutable_partition_path", pa.string(), nullable=False),
            pa.field("immutable_partition_sha256", pa.string(), nullable=False),
            pa.field("created_at", timestamp, nullable=False),
        ]
    )


def _identity(prefix: str, *parts: str) -> str:
    digest = hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest().upper()
    return f"{prefix}-{digest[:40]}"


def _value_text(value: Decimal) -> str:
    return format(value, "f")


def _record_value(record: SourceRecord, attribute: str) -> Decimal:
    value = getattr(record, attribute)
    if type(value) is int:
        return Decimal(value)
    if type(value) is not Decimal:
        raise SilverEvidenceError(f"Source record attribute {attribute} is not numeric.")
    return value


def _instrument_rows(
    instrument: RawInstrumentEvidence,
    evidence: RawSnapshotEvidence,
    *,
    run_id: str,
    processing_time: datetime,
) -> list[dict[str, object]]:
    close_times = {session.session_date: session.close_time for session in evidence.sessions}
    retrieval_time = instrument.source_manifest.retrieval_time.astimezone(UTC)
    partition = instrument.partition
    instrument_version_id = f"{instrument.symbol}:{evidence.manifest.universe_version_id}"
    flags = list(ADMISSION_LABELS)
    rows: list[dict[str, object]] = []
    for record in instrument.parsed.records:
        session_date = record.session_date
        event_time = close_times[session_date]
        source_record_id = _identity("src", partition.sha256, session_date.isoformat())
        for spec in (*ALWAYS_PRESENT_FIELDS, *SPARSE_FIELDS):
            value = _record_value(record, spec.attribute)
            if not spec.always_present and value <= 0:
                continue
            value_text = _value_text(value)
            rows.append(
                {
                    "schema_version": OBSERVATION_SCHEMA_VERSION,
                    "contract_version": CONTRACT_VERSION,
                    "observation_id": _identity(
                        "obs",
                        SILVER_TRANSFORMATION_VERSION,
                        partition.sha256,
                        instrument.symbol,
                        session_date.isoformat(),
                        spec.field_name,
                    ),
                    "instrument_version_id": instrument_version_id,
                    "symbol": instrument.symbol,
                    "field_name": spec.field_name,
                    "numeric_value": float(value),
                    "unit": spec.unit,
                    "currency": spec.currency,
                    "evidence_category": "DEMAND_PROXY",
                    "analytical_role": spec.analytical_role,
                    "session_date": session_date,
                    "event_time": event_time,
                    "availability_time": retrieval_time,
                    "retrieval_time": retrieval_time,
                    "processing_time": processing_time,
                    "revision_id": _identity(
                        "rev",
                        partition.sha256,
                        instrument.symbol,
                        session_date.isoformat(),
                        spec.field_name,
                        value_text,
                    ),
                    "vintage": evidence.snapshot_id,
                    "source_record_id": source_record_id,
                    "source_manifest_id": instrument.source_manifest.source_manifest_id,
                    "transformation_version": SILVER_TRANSFORMATION_VERSION,
                    "run_id": run_id,
                    "quality_flags": flags,
                    "price_basis": spec.price_basis,
                    "immutable_partition_path": partition.path,
                    "immutable_partition_sha256": partition.sha256,
                    "created_at": processing_time,
                }
            )
    return rows


def build_observation_table(
    evidence: RawSnapshotEvidence,
    *,
    run_id: str,
    processing_time: datetime,
) -> tuple[pa.Table, ObservationSummary]:
    """Build the long observation table for every instrument in universe order."""
    if processing_time.tzinfo is None or processing_time.utcoffset() is None:
        raise SilverEvidenceError("Silver processing time must be timezone-aware.")
    processing_utc = processing_time.astimezone(UTC)
    rows: list[dict[str, object]] = []
    for instrument in evidence.instruments:
        rows.extend(
            _instrument_rows(instrument, evidence, run_id=run_id, processing_time=processing_utc)
        )
    if not rows:
        raise SilverEvidenceError("Silver normalization produced no observation rows.")
    field_counts: dict[str, int] = {name: 0 for name in FIELD_NAMES}
    for row in rows:
        field_counts[str(row["field_name"])] += 1
    event_times = [row["event_time"] for row in rows]
    availability_times = [row["availability_time"] for row in rows]
    summary = ObservationSummary(
        record_count=len(rows),
        instruments=tuple(instrument.symbol for instrument in evidence.instruments),
        session_dates=evidence.session_dates,
        field_counts=field_counts,
        min_event_time=_as_datetime(min(event_times, key=_as_datetime)),
        max_event_time=_as_datetime(max(event_times, key=_as_datetime)),
        min_availability_time=_as_datetime(min(availability_times, key=_as_datetime)),
        max_availability_time=_as_datetime(max(availability_times, key=_as_datetime)),
    )
    table = pa.Table.from_pylist(rows, schema=observation_arrow_schema())
    return table, summary


def _as_datetime(value: object) -> datetime:
    if type(value) is not datetime:
        raise SilverEvidenceError("Observation timestamps must be exact datetimes.")
    return value


def serialize_observation_table(table: pa.Table) -> bytes:
    """Serialize one observation table to Parquet bytes."""
    sink = pa.BufferOutputStream()
    pq.write_table(table, sink, compression="zstd", write_statistics=True)
    return bytes(sink.getvalue().to_pybytes())


def read_observation_table(payload: bytes) -> pa.Table:
    """Read Parquet bytes back into an observation table."""
    return pq.read_table(pa.BufferReader(payload))
