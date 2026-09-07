"""Exact-decimal revision companions reconciled to raw and silver evidence.

The comparison never promotes analytical ``float64`` values into exact source
evidence.  This module rebuilds canonical decimal values from a verified raw
snapshot, then independently reconciles every identity and analytical float in
the corresponding verified silver partition before a companion is admitted.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, date, datetime
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Final
from zoneinfo import ZoneInfo

import pyarrow as pa  # type: ignore[import-untyped]
from pydantic import ValidationError
from pydantic_core import PydanticSerializationError

from mrie.errors import GovernedFileError, PathContainmentError, SilverEvidenceError
from mrie.paths import (
    ensure_governed_directory,
    resolve_project_path,
    safe_read_bytes,
    safe_write_new_bytes,
    validate_project_root,
)
from mrie.revision.authority import (
    RevisionExecutionPermit,
    validate_revision_lineage_permit,
)
from mrie.revision.models import (
    CanonicalComparisonKey,
    RevisionComparisonError,
    RevisionValue,
    SilverIdentityState,
    SnapshotLineage,
    canonical_decimal_fraction,
    canonical_decimal_text,
    canonical_fraction_decimal_text,
    revision_value_bundle_identity,
)
from mrie.revision.scope import (
    REVISION_RAW_EVIDENCE_ROOT,
    REVISION_SILVER_EVIDENCE_ROOT,
)
from mrie.revision.scope import REVISION_VALUE_BUNDLE_ROOT as REVISION_VALUE_BUNDLE_ROOT
from mrie.silver.manifests import (
    ADMISSION_LABELS,
    OBSERVATION_SCHEMA_VERSION,
    SILVER_TRANSFORMATION_VERSION,
    SilverSnapshotManifest,
    parse_silver_snapshot_manifest,
)
from mrie.silver.normalize import CONTRACT_VERSION, observation_arrow_schema, read_observation_table
from mrie.silver.reader import RawSnapshotEvidence

REVISION_VALUE_BUNDLE_VERSION: Final = "mrie.revision_value_bundle.v1"
REQUIRED_REVISION_FIELDS: Final[tuple[str, ...]] = (
    "price.open",
    "price.high",
    "price.low",
    "price.close",
    "price.adjusted_close",
    "volume.shares",
)
SPARSE_REVISION_FIELDS: Final[tuple[str, ...]] = (
    "distribution.cash_per_share",
    "corporate_action.split_factor",
)
_CAPITAL_GAINS_RAW_FIELD: Final = "capital_gains.raw"


class RevisionValueEvidenceError(RevisionComparisonError):
    """Exact raw/silver companion evidence failed closed."""


@dataclass(frozen=True, slots=True)
class _ExactField:
    field_name: str
    attribute: str
    unit: str
    currency: str | None
    price_basis: str | None
    analytical_role: str
    always_present: bool


_EXACT_FIELDS: Final[tuple[_ExactField, ...]] = (
    _ExactField("price.open", "open", "currency_per_share", "USD", "RAW", "MEASURE", True),
    _ExactField("price.high", "high", "currency_per_share", "USD", "RAW", "MEASURE", True),
    _ExactField("price.low", "low", "currency_per_share", "USD", "RAW", "MEASURE", True),
    _ExactField("price.close", "close", "currency_per_share", "USD", "RAW", "MEASURE", True),
    _ExactField(
        "price.adjusted_close",
        "adjusted_close",
        "currency_per_share",
        "USD",
        "TOTAL_RETURN_ADJUSTED",
        "MEASURE",
        True,
    ),
    _ExactField("volume.shares", "volume", "shares", None, None, "MEASURE", True),
    _ExactField(
        "distribution.cash_per_share",
        "cash_distribution",
        "currency_per_share",
        "USD",
        None,
        "ADJUSTMENT_INPUT",
        False,
    ),
    _ExactField(
        "corporate_action.split_factor",
        "split_factor",
        "ratio",
        None,
        None,
        "ADJUSTMENT_INPUT",
        False,
    ),
)


def canonical_revision_field_semantics() -> dict[str, tuple[str | None, str, str | None, bool]]:
    """Return a fresh mapping of every admitted v1 field and its exact semantics."""
    return {
        spec.field_name: (spec.price_basis, spec.unit, spec.currency, spec.always_present)
        for spec in _EXACT_FIELDS
    }


@dataclass(frozen=True, slots=True)
class ReconciledRevisionValues:
    """Verified exact companions and their two parent snapshot identities."""

    snapshot: SnapshotLineage
    silver_partition_sha256: str
    values: tuple[RevisionValue, ...]
    capital_gains_evidence_count: int
    capital_gains_state: str = "DATA_INSUFFICIENT"
    instrument_symbols: tuple[str, ...] = ()
    session_dates: tuple[date, ...] = ()
    source_manifest_ids: tuple[str, ...] = ()
    incomplete_fields: tuple[str, ...] = ()
    sparse_presence_verified: bool = False

    def __post_init__(self) -> None:
        if not self.values:
            raise RevisionValueEvidenceError("Reconciled revision evidence cannot be empty.")
        if self.values != tuple(sorted(self.values, key=lambda value: value.key.sort_key)):
            raise RevisionValueEvidenceError("Reconciled revision evidence is not ordered.")
        keys = tuple(value.key for value in self.values)
        if len(keys) != len(set(keys)):
            raise RevisionValueEvidenceError(
                "Reconciled revision evidence repeats a canonical key."
            )
        if any(value.snapshot != self.snapshot for value in self.values):
            raise RevisionValueEvidenceError("Reconciled revision evidence mixes snapshot lineage.")
        if self.session_dates != tuple(sorted(set(self.session_dates))):
            raise RevisionValueEvidenceError("Reconciled session dates must be sorted and unique.")
        if len(self.instrument_symbols) != len(set(self.instrument_symbols)):
            raise RevisionValueEvidenceError("Reconciled instrument symbols must be unique.")
        if len(self.source_manifest_ids) != len(set(self.source_manifest_ids)):
            raise RevisionValueEvidenceError("Reconciled source manifests must be unique.")
        if self.incomplete_fields != tuple(sorted(set(self.incomplete_fields))):
            raise RevisionValueEvidenceError("Incomplete fields must be sorted and unique.")
        if not set(self.incomplete_fields).issubset(SPARSE_REVISION_FIELDS):
            raise RevisionValueEvidenceError(
                "Only sparse source-presence fields may be incomplete."
            )
        if type(self.sparse_presence_verified) is not bool:
            raise RevisionValueEvidenceError("Sparse-presence verification state is invalid.")
        if self.sparse_presence_verified and self.incomplete_fields:
            raise RevisionValueEvidenceError(
                "Verified sparse presence cannot retain incomplete sparse fields."
            )
        if not self.sparse_presence_verified and self.incomplete_fields != tuple(
            sorted(SPARSE_REVISION_FIELDS)
        ):
            raise RevisionValueEvidenceError(
                "Unverified sparse presence must fail closed for every sparse field."
            )
        if self.capital_gains_evidence_count < 0 or self.capital_gains_state != "DATA_INSUFFICIENT":
            raise RevisionValueEvidenceError("Capital-gains evidence state is invalid.")


@dataclass(frozen=True, slots=True)
class PublishedRevisionValueBundle:
    """Verified fixed-lineage companion artifact reloaded from canonical bytes."""

    bundle_id: str
    path: Path
    relative_path: str
    content_sha256: str
    byte_count: int
    record_count: int
    created_at: datetime
    evidence: ReconciledRevisionValues
    silver_manifest: SilverSnapshotManifest
    silver_manifest_sha256: str


@dataclass(frozen=True, slots=True)
class ParsedRevisionValueBundle:
    """Strict canonical companion bundle reconstructed from retained bytes."""

    bundle_id: str
    created_at: datetime
    evidence: ReconciledRevisionValues


def _identity(prefix: str, *parts: str) -> str:
    digest = hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest().upper()
    return f"{prefix}-{digest[:40]}"


def revision_value_bundle_id(lineage: SnapshotLineage) -> str:
    """Return the only permitted companion artifact identity for one lineage."""
    return revision_value_bundle_identity(lineage)


def revision_value_bundle_relative_path(
    lineage: SnapshotLineage,
    content_sha256: str,
) -> Path:
    """Return the fixed create-once path for one lineage's exact companions."""
    return (
        REVISION_VALUE_BUNDLE_ROOT
        / revision_value_bundle_id(lineage)
        / f"revision-values-{content_sha256}.json"
    )


def _exact_value(value: object, *, attribute: str) -> Decimal | int:
    if type(value) is int:
        return value
    if type(value) is Decimal and value.is_finite():
        return value
    raise RevisionValueEvidenceError(
        f"Raw field {attribute} lacks an exact Decimal or integer value."
    )


def _utc(value: object, *, field: str) -> datetime:
    if type(value) is not datetime or value.tzinfo is None or value.utcoffset() is None:
        raise RevisionValueEvidenceError(f"Silver {field} is not timezone-aware.")
    return value.astimezone(UTC)


def _require_equal(row: dict[str, object], expected: dict[str, object]) -> None:
    for field, value in expected.items():
        if row.get(field) != value:
            raise RevisionValueEvidenceError(
                f"Silver observation {field} does not reconcile to exact raw evidence."
            )


class _DuplicateRawJsonKeyError(ValueError):
    pass


def _reject_duplicate_raw_json_keys(
    pairs: list[tuple[str, object]],
) -> dict[str, object]:
    document: dict[str, object] = {}
    for key, value in pairs:
        if key in document:
            raise _DuplicateRawJsonKeyError
        document[key] = value
    return document


def _reject_nonfinite_raw_json_constant(_value: str) -> object:
    raise ValueError


def _raw_number_fraction(
    value: object,
    *,
    field: str,
    allow_zero: bool = False,
) -> Fraction:
    if type(value) is int:
        number = Fraction(value)
    elif type(value) is Fraction:
        number = value
    else:
        raise RevisionValueEvidenceError(f"Exact raw Yahoo {field} is invalid.")
    if number < 0 or (number == 0 and not allow_zero):
        qualifier = "nonnegative" if allow_zero else "positive"
        raise RevisionValueEvidenceError(f"Exact raw Yahoo {field} must be {qualifier}.")
    return number


def _split_ratio_fraction(value: object) -> tuple[Fraction, Fraction]:
    if type(value) is not str or value.count(":") != 1:
        raise RevisionValueEvidenceError("Exact raw Yahoo split ratio is invalid.")
    numerator_text, denominator_text = value.split(":", 1)
    try:
        numerator_decimal = Decimal(numerator_text)
        denominator_decimal = Decimal(denominator_text)
    except Exception as exc:
        raise RevisionValueEvidenceError("Exact raw Yahoo split ratio is invalid.") from exc
    if (
        not numerator_decimal.is_finite()
        or not denominator_decimal.is_finite()
        or numerator_decimal <= 0
        or denominator_decimal <= 0
    ):
        raise RevisionValueEvidenceError("Exact raw Yahoo split ratio is invalid.")
    return Fraction(numerator_decimal), Fraction(denominator_decimal)


def _raw_sparse_event_values(
    raw: RawSnapshotEvidence,
    raw_payloads_by_sha256: Mapping[str, bytes],
) -> dict[tuple[str, date, str], str]:
    """Rebuild exact Yahoo sparse aggregates without Decimal-context arithmetic."""
    expected_hashes = {instrument.partition.sha256 for instrument in raw.instruments}
    if set(raw_payloads_by_sha256) != expected_hashes:
        raise RevisionValueEvidenceError(
            "Exact raw payloads do not cover the complete snapshot partition set."
        )
    eastern = ZoneInfo("America/New_York")
    aggregates: dict[tuple[str, date, str], Fraction] = {}
    for instrument in raw.instruments:
        partition = instrument.partition
        payload = raw_payloads_by_sha256[partition.sha256]
        if type(payload) is not bytes or (
            hashlib.sha256(payload).hexdigest().upper() != partition.sha256
            or len(payload) != partition.byte_count
        ):
            raise RevisionValueEvidenceError(
                "Exact raw event-presence payload does not match its partition."
            )
        try:
            document = json.loads(
                payload.decode("utf-8", errors="strict"),
                object_pairs_hook=_reject_duplicate_raw_json_keys,
                parse_float=Fraction,
                parse_int=int,
                parse_constant=_reject_nonfinite_raw_json_constant,
            )
            chart = document["chart"]
            result = chart["result"][0]
            events = result.get("events", {})
        except (
            AttributeError,
            IndexError,
            KeyError,
            TypeError,
            UnicodeError,
            ValueError,
            json.JSONDecodeError,
            _DuplicateRawJsonKeyError,
        ) as exc:
            raise RevisionValueEvidenceError(
                "Exact raw event-presence payload has an invalid Yahoo envelope."
            ) from exc
        if type(events) is not dict:
            raise RevisionValueEvidenceError("Exact raw Yahoo events are not an object.")
        for collection_name, field_name in (
            ("dividends", "distribution.cash_per_share"),
            ("splits", "corporate_action.split_factor"),
            ("capitalGains", _CAPITAL_GAINS_RAW_FIELD),
        ):
            collection = events.get(collection_name, {})
            if type(collection) is not dict:
                raise RevisionValueEvidenceError(
                    "Exact raw Yahoo sparse-event collection is not an object."
                )
            for epoch_key, raw_event in collection.items():
                if (
                    type(epoch_key) is not str
                    or not epoch_key.isdecimal()
                    or type(raw_event) is not dict
                    or type(raw_event.get("date")) is not int
                    or int(epoch_key) != raw_event["date"]
                ):
                    raise RevisionValueEvidenceError(
                        "Exact raw Yahoo sparse-event identity is invalid."
                    )
                if collection_name in {"dividends", "capitalGains"}:
                    event_value = _raw_number_fraction(
                        raw_event.get("amount"),
                        field=(
                            "dividend amount"
                            if collection_name == "dividends"
                            else "capital-gains amount"
                        ),
                        allow_zero=collection_name == "dividends",
                    )
                else:
                    numerator = _raw_number_fraction(
                        raw_event.get("numerator"), field="split numerator"
                    )
                    denominator = _raw_number_fraction(
                        raw_event.get("denominator"), field="split denominator"
                    )
                    ratio_numerator, ratio_denominator = _split_ratio_fraction(
                        raw_event.get("splitRatio")
                    )
                    if numerator != ratio_numerator or denominator != ratio_denominator:
                        raise RevisionValueEvidenceError(
                            "Exact raw Yahoo split representations disagree."
                        )
                    event_value = numerator / denominator
                    try:
                        canonical_fraction_decimal_text(event_value)
                    except ValueError as exc:
                        raise RevisionValueEvidenceError(
                            "Exact raw Yahoo split ratio has no finite decimal representation."
                        ) from exc
                event_date = (
                    datetime.fromtimestamp(raw_event["date"], UTC).astimezone(eastern).date()
                )
                key = (partition.sha256, event_date, field_name)
                if collection_name in {"dividends", "capitalGains"}:
                    aggregates[key] = aggregates.get(key, Fraction()) + event_value
                else:
                    aggregates[key] = aggregates.get(key, Fraction(1)) * event_value
    try:
        return {key: canonical_fraction_decimal_text(value) for key, value in aggregates.items()}
    except ValueError as exc:
        raise RevisionValueEvidenceError(
            "Exact raw Yahoo sparse aggregate has no finite decimal representation."
        ) from exc


def _read_verified_silver(
    manifest_payload: bytes,
    partition_payload: bytes,
) -> tuple[SilverSnapshotManifest, str, pa.Table]:
    if type(manifest_payload) is not bytes or type(partition_payload) is not bytes:
        raise RevisionValueEvidenceError("Revision companions require exact silver bytes.")
    try:
        manifest = parse_silver_snapshot_manifest(manifest_payload)
    except SilverEvidenceError as exc:
        raise RevisionValueEvidenceError("Silver snapshot manifest is invalid.") from exc
    if len(manifest.partitions) != 1:
        raise RevisionValueEvidenceError(
            "Revision companion v1 requires one verified silver partition."
        )
    partition = manifest.partitions[0]
    digest = hashlib.sha256(partition_payload).hexdigest().upper()
    if digest != partition.sha256 or len(partition_payload) != partition.byte_count:
        raise RevisionValueEvidenceError("Silver partition bytes do not match the manifest.")
    try:
        table = read_observation_table(partition_payload)
    except Exception as exc:
        raise RevisionValueEvidenceError("Silver observation partition cannot be read.") from exc
    # Parquet readers may attach non-contract schema metadata (for example a
    # pandas producer note). Field names, types, order, and nullability are the
    # governed contract; container metadata is not.
    if not table.schema.equals(observation_arrow_schema(), check_metadata=False):
        raise RevisionValueEvidenceError("Silver observation schema is not exact.")
    if table.num_rows != partition.record_count:
        raise RevisionValueEvidenceError("Silver observation count does not match its manifest.")
    return manifest, hashlib.sha256(manifest_payload).hexdigest().upper(), table


def reconcile_revision_values(
    raw: RawSnapshotEvidence,
    *,
    silver_manifest_payload: bytes,
    silver_partition_payload: bytes,
    raw_payloads_by_sha256: Mapping[str, bytes] | None = None,
) -> ReconciledRevisionValues:
    """Build exact companions only after independent raw/silver reconciliation."""
    if not isinstance(raw, RawSnapshotEvidence):
        raise RevisionValueEvidenceError("Revision values require verified raw snapshot evidence.")
    silver, silver_manifest_sha256, table = _read_verified_silver(
        silver_manifest_payload,
        silver_partition_payload,
    )
    if (
        silver.parent_snapshot_id != raw.snapshot_id
        or silver.parent_snapshot_manifest_sha256 != raw.manifest_sha256
        or silver.universe_version_id != raw.manifest.universe_version_id
        or silver.data_cutoff_at != raw.manifest.data_cutoff_at
        or silver.source_manifest_ids != raw.manifest.source_manifest_ids
    ):
        raise RevisionValueEvidenceError("Silver snapshot lineage does not match the raw parent.")

    snapshot = SnapshotLineage(
        raw_snapshot_id=raw.snapshot_id,
        raw_snapshot_manifest_sha256=raw.manifest_sha256,
        silver_snapshot_id=silver.snapshot_id,
        silver_snapshot_manifest_sha256=silver_manifest_sha256,
    )
    sparse_values = (
        None
        if raw_payloads_by_sha256 is None
        else _raw_sparse_event_values(raw, raw_payloads_by_sha256)
    )
    try:
        rows = table.to_pylist()
    except Exception as exc:
        raise RevisionValueEvidenceError(
            "Silver observations cannot be materialized safely."
        ) from exc
    if any(type(row) is not dict for row in rows):
        raise RevisionValueEvidenceError("Silver observations are not exact records.")
    by_observation: dict[str, dict[str, object]] = {}
    for raw_row in rows:
        row = dict(raw_row)
        observation_id = row.get("observation_id")
        if type(observation_id) is not str or observation_id in by_observation:
            raise RevisionValueEvidenceError(
                "Silver observation identities are missing or repeated."
            )
        by_observation[observation_id] = row

    close_times = {session.session_date: session.close_time for session in raw.sessions}
    companions: list[RevisionValue] = []
    capital_gains_count = 0
    raw_only_zero_count = 0
    expected_observations: set[str] = set()
    consumed_sparse_keys: set[tuple[str, date, str]] = set()
    incomplete_fields: set[str] = set()
    if sparse_values is None:
        incomplete_fields.update(SPARSE_REVISION_FIELDS)
    for instrument in raw.instruments:
        source = instrument.source_manifest
        retrieval_time = source.retrieval_time.astimezone(UTC)
        instrument_version_id = f"{instrument.symbol}:{raw.manifest.universe_version_id}"
        for record in instrument.parsed.records:
            capital_gains_key = (
                instrument.partition.sha256,
                record.session_date,
                _CAPITAL_GAINS_RAW_FIELD,
            )
            parsed_capital_gains = record.capital_gains
            parsed_capital_present = (
                parsed_capital_gains is not None and Decimal(parsed_capital_gains) > 0
            )
            if sparse_values is not None:
                reported_capital_gains = capital_gains_key in sparse_values
                if reported_capital_gains != parsed_capital_present:
                    raise RevisionValueEvidenceError(
                        "Exact raw capital-gains presence disagrees with parsed history."
                    )
                if reported_capital_gains:
                    assert parsed_capital_gains is not None
                    if canonical_decimal_fraction(sparse_values[capital_gains_key]) != Fraction(
                        parsed_capital_gains
                    ):
                        raise RevisionValueEvidenceError(
                            "Exact raw capital-gains aggregate disagrees with parsed history."
                        )
                    consumed_sparse_keys.add(capital_gains_key)
            if parsed_capital_present:
                capital_gains_count += 1
            event_time = close_times.get(record.session_date)
            if event_time is None:
                raise RevisionValueEvidenceError("Raw record is outside the verified calendar.")
            source_record_id = _identity(
                "src", instrument.partition.sha256, record.session_date.isoformat()
            )
            for spec in _EXACT_FIELDS:
                raw_present_zero = False
                exact_value = _exact_value(
                    getattr(record, spec.attribute), attribute=spec.attribute
                )
                decimal_value = Decimal(exact_value)
                if not spec.always_present:
                    if decimal_value < 0:
                        raise RevisionValueEvidenceError(
                            f"Sparse raw field {spec.attribute} contains a negative value."
                        )
                    raw_sparse_key = (
                        instrument.partition.sha256,
                        record.session_date,
                        spec.field_name,
                    )
                    if sparse_values is not None:
                        reported = raw_sparse_key in sparse_values
                        if not reported:
                            if decimal_value != 0:
                                raise RevisionValueEvidenceError(
                                    "Exact raw sparse-event presence disagrees with parsed history."
                                )
                            continue
                        canonical = sparse_values[raw_sparse_key]
                        if canonical_decimal_fraction(canonical) != Fraction(decimal_value):
                            raise RevisionValueEvidenceError(
                                "Exact raw sparse-event aggregate disagrees with parsed history."
                            )
                        consumed_sparse_keys.add(raw_sparse_key)
                        raw_present_zero = decimal_value == 0
                    elif decimal_value == 0:
                        continue
                    else:
                        canonical = canonical_decimal_text(exact_value)
                else:
                    canonical = canonical_decimal_text(exact_value)
                observation_id = _identity(
                    "obs",
                    SILVER_TRANSFORMATION_VERSION,
                    instrument.partition.sha256,
                    instrument.symbol,
                    record.session_date.isoformat(),
                    spec.field_name,
                )
                revision_id = _identity(
                    "rev",
                    instrument.partition.sha256,
                    instrument.symbol,
                    record.session_date.isoformat(),
                    spec.field_name,
                    format(decimal_value, "f"),
                )
                key = CanonicalComparisonKey(
                    instrument_version_id=instrument_version_id,
                    session_date=record.session_date,
                    field_name=spec.field_name,
                    price_basis=spec.price_basis,
                    unit=spec.unit,
                    currency=spec.currency,
                )
                silver_row = by_observation.get(observation_id)
                if silver_row is None:
                    if raw_present_zero:
                        companions.append(
                            RevisionValue.create(
                                key=key,
                                value=canonical,
                                snapshot=snapshot,
                                silver_identity_state=SilverIdentityState.RAW_ONLY_REPORTED_ZERO,
                                observation_id=None,
                                revision_id=None,
                                source_record_id=source_record_id,
                                source_manifest_id=source.source_manifest_id,
                                raw_partition_sha256=instrument.partition.sha256,
                                retrieval_time=retrieval_time,
                                comparison_eligible=False,
                                ineligibility_reason=(
                                    "RAW_REPORTED_ZERO_WITHOUT_SILVER_OBSERVATION"
                                ),
                            )
                        )
                        raw_only_zero_count += 1
                        continue
                    raise RevisionValueEvidenceError(
                        "Silver snapshot omits an exact raw observation."
                    )
                numeric_value = silver_row.get("numeric_value")
                if (
                    type(numeric_value) is not float
                    or not math.isfinite(numeric_value)
                    or numeric_value != float(decimal_value)
                ):
                    raise RevisionValueEvidenceError(
                        "Silver analytical value does not reconcile to the exact raw value."
                    )
                processing_time = _utc(silver_row.get("processing_time"), field="processing_time")
                created_at = _utc(silver_row.get("created_at"), field="created_at")
                if processing_time != created_at:
                    raise RevisionValueEvidenceError(
                        "Silver processing and creation times do not reconcile."
                    )
                _require_equal(
                    silver_row,
                    {
                        "schema_version": OBSERVATION_SCHEMA_VERSION,
                        "contract_version": CONTRACT_VERSION,
                        "observation_id": observation_id,
                        "instrument_version_id": instrument_version_id,
                        "symbol": instrument.symbol,
                        "field_name": spec.field_name,
                        "unit": spec.unit,
                        "currency": spec.currency,
                        "evidence_category": "DEMAND_PROXY",
                        "analytical_role": spec.analytical_role,
                        "session_date": record.session_date,
                        "event_time": event_time,
                        "availability_time": retrieval_time,
                        "retrieval_time": retrieval_time,
                        "revision_id": revision_id,
                        "vintage": raw.snapshot_id,
                        "source_record_id": source_record_id,
                        "source_manifest_id": source.source_manifest_id,
                        "transformation_version": SILVER_TRANSFORMATION_VERSION,
                        "run_id": silver.run_id,
                        "quality_flags": list(ADMISSION_LABELS),
                        "price_basis": spec.price_basis,
                        "immutable_partition_path": instrument.partition.path,
                        "immutable_partition_sha256": instrument.partition.sha256,
                    },
                )
                companions.append(
                    RevisionValue.create(
                        key=key,
                        value=canonical,
                        snapshot=snapshot,
                        observation_id=observation_id,
                        revision_id=revision_id,
                        source_record_id=source_record_id,
                        source_manifest_id=source.source_manifest_id,
                        raw_partition_sha256=instrument.partition.sha256,
                        retrieval_time=retrieval_time,
                    )
                )
                expected_observations.add(observation_id)

    if expected_observations != set(by_observation):
        raise RevisionValueEvidenceError(
            "Silver snapshot contains an extra, duplicate, or unrecognized observation."
        )
    if sparse_values is not None and consumed_sparse_keys != set(sparse_values):
        raise RevisionValueEvidenceError(
            "Exact raw sparse-event aggregates do not reconcile to parsed history."
        )
    ordered = tuple(sorted(companions, key=lambda value: value.key.sort_key))
    if len(ordered) != table.num_rows + raw_only_zero_count:
        raise RevisionValueEvidenceError("Revision companions do not reconcile by record count.")
    return ReconciledRevisionValues(
        snapshot=snapshot,
        silver_partition_sha256=silver.partitions[0].sha256,
        values=ordered,
        capital_gains_evidence_count=capital_gains_count,
        instrument_symbols=tuple(instrument.symbol for instrument in raw.instruments),
        session_dates=tuple(raw.session_dates),
        source_manifest_ids=tuple(raw.manifest.source_manifest_ids),
        incomplete_fields=tuple(sorted(incomplete_fields)),
        sparse_presence_verified=sparse_values is not None,
    )


def load_reconciled_revision_values(
    *,
    root: Path,
    lineage: SnapshotLineage,
) -> tuple[ReconciledRevisionValues, SilverSnapshotManifest, str]:
    """Reload, verify, and reconcile one lineage from governed parent bytes."""
    from mrie.silver.manifests import (
        MANIFEST_DIRECTORY_NAME,
        SNAPSHOT_MANIFEST_NAME,
        load_silver_snapshot_manifest,
    )
    from mrie.silver.publish import verify_silver_snapshot
    from mrie.silver.reader import load_raw_snapshot

    try:
        governed_root = validate_project_root(root)
        validated_lineage = SnapshotLineage.model_validate(
            lineage.model_dump(mode="python", warnings="error"),
            strict=True,
        )
        raw = load_raw_snapshot(
            governed_root,
            REVISION_RAW_EVIDENCE_ROOT,
            validated_lineage.raw_snapshot_id,
        )
        if (
            raw.snapshot_id != validated_lineage.raw_snapshot_id
            or raw.manifest_sha256 != validated_lineage.raw_snapshot_manifest_sha256
        ):
            raise RevisionValueEvidenceError("Raw evidence does not match revision-value lineage.")

        resolved_silver = resolve_project_path(
            REVISION_SILVER_EVIDENCE_ROOT,
            governed_root,
            require_exists=True,
        )
        verification = verify_silver_snapshot(
            governed_root,
            resolved_silver,
            validated_lineage.silver_snapshot_id,
        )
        if verification.status != "PASS":
            raise RevisionValueEvidenceError("Silver evidence failed exact snapshot verification.")
        snapshot_directory = resolve_project_path(
            resolved_silver / validated_lineage.silver_snapshot_id,
            governed_root,
            require_exists=True,
        )
        manifest_path = snapshot_directory / MANIFEST_DIRECTORY_NAME / SNAPSHOT_MANIFEST_NAME
        manifest, manifest_sha256 = load_silver_snapshot_manifest(
            manifest_path,
            governed_root,
        )
        manifest_payload = safe_read_bytes(manifest_path, governed_root)
        if (
            manifest.snapshot_id != validated_lineage.silver_snapshot_id
            or manifest_sha256 != validated_lineage.silver_snapshot_manifest_sha256
            or manifest.parent_snapshot_id != validated_lineage.raw_snapshot_id
            or manifest.parent_snapshot_manifest_sha256
            != validated_lineage.raw_snapshot_manifest_sha256
        ):
            raise RevisionValueEvidenceError(
                "Silver evidence does not match revision-value lineage."
            )
        if len(manifest.partitions) != 1:
            raise RevisionValueEvidenceError(
                "Revision values currently require one exact silver partition."
            )
        partition_path = resolve_project_path(
            manifest.partitions[0].path,
            governed_root,
            require_exists=True,
        )
        partition_payload = safe_read_bytes(partition_path, governed_root)
        raw_payloads_by_sha256 = {
            instrument.partition.sha256: safe_read_bytes(
                resolve_project_path(
                    instrument.partition.path,
                    governed_root,
                    require_exists=True,
                ),
                governed_root,
            )
            for instrument in raw.instruments
        }
        evidence = reconcile_revision_values(
            raw,
            silver_manifest_payload=manifest_payload,
            silver_partition_payload=partition_payload,
            raw_payloads_by_sha256=raw_payloads_by_sha256,
        )
        if evidence.snapshot != validated_lineage:
            raise RevisionValueEvidenceError(
                "Reconciled revision values do not match requested lineage."
            )
        return evidence, manifest, manifest_sha256
    except RevisionValueEvidenceError:
        raise
    except (
        AttributeError,
        GovernedFileError,
        OSError,
        PathContainmentError,
        PydanticSerializationError,
        SilverEvidenceError,
        TypeError,
        ValidationError,
        ValueError,
    ) as exc:
        raise RevisionValueEvidenceError(
            "Revision-value evidence could not be reloaded safely."
        ) from exc


def _canonical_utc_timestamp(value: datetime, *, field: str) -> str:
    if type(value) is not datetime or value.tzinfo is None or value.utcoffset() is None:
        raise RevisionValueEvidenceError(f"{field} must be a timezone-aware datetime.")
    return value.astimezone(UTC).isoformat()


def canonical_revision_value_bundle(
    evidence: ReconciledRevisionValues,
    *,
    created_at: datetime,
) -> bytes:
    """Serialize one exact companion bundle without analytical rounding."""
    if not isinstance(evidence, ReconciledRevisionValues) or not evidence.values:
        raise RevisionValueEvidenceError("Revision value bundle is empty or invalid.")
    if evidence.values != tuple(sorted(evidence.values, key=lambda value: value.key.sort_key)):
        raise RevisionValueEvidenceError("Revision value bundle is not deterministically ordered.")
    if any(value.snapshot != evidence.snapshot for value in evidence.values):
        raise RevisionValueEvidenceError("Revision value bundle mixes snapshot lineage.")
    document = {
        "schema_version": REVISION_VALUE_BUNDLE_VERSION,
        "bundle_id": revision_value_bundle_id(evidence.snapshot),
        "created_at": _canonical_utc_timestamp(
            created_at,
            field="Revision value bundle creation time",
        ),
        "snapshot": evidence.snapshot.model_dump(mode="json", warnings="error"),
        "silver_partition_sha256": evidence.silver_partition_sha256,
        "record_count": len(evidence.values),
        "capital_gains_evidence_count": evidence.capital_gains_evidence_count,
        "capital_gains_state": evidence.capital_gains_state,
        "instrument_symbols": list(evidence.instrument_symbols),
        "session_dates": [session.isoformat() for session in evidence.session_dates],
        "source_manifest_ids": list(evidence.source_manifest_ids),
        "incomplete_fields": list(evidence.incomplete_fields),
        "sparse_presence_verified": evidence.sparse_presence_verified,
        "values": [value.model_dump(mode="json", warnings="error") for value in evidence.values],
    }
    return json.dumps(
        document,
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def parse_revision_value_bundle(payload: bytes) -> ParsedRevisionValueBundle:
    """Parse exact canonical companion bytes and recompute all bundle invariants."""
    if type(payload) is not bytes or not payload:
        raise RevisionValueEvidenceError("Revision value bundle must be exact nonempty bytes.")
    try:
        document = json.loads(
            payload.decode("utf-8", errors="strict"),
            object_pairs_hook=_reject_duplicate_raw_json_keys,
            parse_float=Decimal,
            parse_int=int,
            parse_constant=_reject_nonfinite_raw_json_constant,
        )
        expected_keys = {
            "schema_version",
            "bundle_id",
            "created_at",
            "snapshot",
            "silver_partition_sha256",
            "record_count",
            "capital_gains_evidence_count",
            "capital_gains_state",
            "instrument_symbols",
            "session_dates",
            "source_manifest_ids",
            "incomplete_fields",
            "sparse_presence_verified",
            "values",
        }
        if type(document) is not dict or set(document) != expected_keys:
            raise ValueError
        if document["schema_version"] != REVISION_VALUE_BUNDLE_VERSION:
            raise ValueError
        created_at_raw = document["created_at"]
        if type(created_at_raw) is not str:
            raise ValueError
        created_at = datetime.fromisoformat(created_at_raw)
        if (
            _canonical_utc_timestamp(
                created_at,
                field="Revision value bundle creation time",
            )
            != created_at_raw
        ):
            raise ValueError
        snapshot = SnapshotLineage.model_validate(document["snapshot"], strict=False)
        values_raw = document["values"]
        session_dates_raw = document["session_dates"]
        instrument_symbols_raw = document["instrument_symbols"]
        source_manifest_ids_raw = document["source_manifest_ids"]
        incomplete_fields_raw = document["incomplete_fields"]
        if (
            type(values_raw) is not list
            or type(session_dates_raw) is not list
            or type(instrument_symbols_raw) is not list
            or type(source_manifest_ids_raw) is not list
            or type(incomplete_fields_raw) is not list
            or any(type(item) is not str for item in session_dates_raw)
            or any(type(item) is not str for item in instrument_symbols_raw)
            or any(type(item) is not str for item in source_manifest_ids_raw)
            or any(type(item) is not str for item in incomplete_fields_raw)
            or type(document["record_count"]) is not int
            or type(document["capital_gains_evidence_count"]) is not int
            or type(document["sparse_presence_verified"]) is not bool
            or type(document["capital_gains_state"]) is not str
            or type(document["silver_partition_sha256"]) is not str
            or type(document["bundle_id"]) is not str
        ):
            raise ValueError
        values = tuple(RevisionValue.model_validate(item, strict=False) for item in values_raw)
        evidence = ReconciledRevisionValues(
            snapshot=snapshot,
            silver_partition_sha256=document["silver_partition_sha256"],
            values=values,
            capital_gains_evidence_count=document["capital_gains_evidence_count"],
            capital_gains_state=document["capital_gains_state"],
            instrument_symbols=tuple(instrument_symbols_raw),
            session_dates=tuple(date.fromisoformat(item) for item in session_dates_raw),
            source_manifest_ids=tuple(source_manifest_ids_raw),
            incomplete_fields=tuple(incomplete_fields_raw),
            sparse_presence_verified=document["sparse_presence_verified"],
        )
        if document["record_count"] != len(values):
            raise ValueError
        bundle_id = revision_value_bundle_id(snapshot)
        if document["bundle_id"] != bundle_id:
            raise ValueError
    except (
        AttributeError,
        KeyError,
        TypeError,
        UnicodeError,
        ValidationError,
        ValueError,
        json.JSONDecodeError,
        _DuplicateRawJsonKeyError,
    ) as exc:
        raise RevisionValueEvidenceError("Revision value bundle content is invalid.") from exc
    if canonical_revision_value_bundle(evidence, created_at=created_at) != payload:
        raise RevisionValueEvidenceError("Revision value bundle content is not canonical.")
    return ParsedRevisionValueBundle(
        bundle_id=bundle_id,
        created_at=created_at,
        evidence=evidence,
    )


def publish_revision_value_bundle(
    *,
    root: Path,
    lineage: SnapshotLineage,
    permit: RevisionExecutionPermit,
) -> PublishedRevisionValueBundle:
    """Publish-or-verify exactly one deterministic companion bundle per lineage."""
    from mrie.revision.contract import require_revision_source_only_runtime

    try:
        governed_root = validate_project_root(root)
        validate_revision_lineage_permit(
            permit,
            root=governed_root,
            lineage=lineage,
        )
        require_revision_source_only_runtime(governed_root)
        evidence, manifest, manifest_sha256 = load_reconciled_revision_values(
            root=governed_root,
            lineage=lineage,
        )
        created_at_utc = manifest.decision_eligible_at.astimezone(UTC)
        payload = canonical_revision_value_bundle(evidence, created_at=created_at_utc)
        content_sha256 = hashlib.sha256(payload).hexdigest().upper()
        bundle_id = revision_value_bundle_id(evidence.snapshot)
        relative_path = revision_value_bundle_relative_path(
            evidence.snapshot,
            content_sha256,
        )
        governed_directory = ensure_governed_directory(
            relative_path.parent,
            governed_root,
        )
        governed_path = governed_directory / relative_path.name
        entries = tuple(sorted(entry.name for entry in governed_directory.iterdir()))
        if entries not in ((), (relative_path.name,)):
            raise RevisionValueEvidenceError(
                "Revision value bundle lineage contains ambiguous artifacts."
            )
        if governed_path.exists():
            existing = safe_read_bytes(governed_path, governed_root)
            if existing != payload:
                raise RevisionValueEvidenceError(
                    "Revision value bundle lineage conflicts with retained canonical bytes."
                )
        else:
            try:
                safe_write_new_bytes(governed_path, payload, governed_root)
            except FileExistsError:
                existing = safe_read_bytes(governed_path, governed_root)
                if existing != payload:
                    raise RevisionValueEvidenceError(
                        "Revision value bundle lineage conflicts with retained canonical bytes."
                    ) from None
        verified = safe_read_bytes(governed_path, governed_root)
        final_entries = tuple(sorted(entry.name for entry in governed_directory.iterdir()))
        if final_entries != (relative_path.name,):
            raise RevisionValueEvidenceError(
                "Revision value bundle lineage contains ambiguous artifacts."
            )
        parsed = parse_revision_value_bundle(verified)
    except RevisionValueEvidenceError:
        raise
    except (GovernedFileError, OSError, PathContainmentError, TypeError, ValueError) as exc:
        raise RevisionValueEvidenceError(
            "Revision value bundle cannot be published safely."
        ) from exc
    if verified != payload:
        raise RevisionValueEvidenceError("Revision value bundle changed during verification.")
    if parsed.evidence != evidence or parsed.created_at != created_at_utc:
        raise RevisionValueEvidenceError(
            "Reloaded revision value bundle does not reconcile to verified parents."
        )
    return PublishedRevisionValueBundle(
        bundle_id=bundle_id,
        path=governed_path,
        relative_path=relative_path.as_posix(),
        content_sha256=content_sha256,
        byte_count=len(payload),
        record_count=len(evidence.values),
        created_at=created_at_utc,
        evidence=parsed.evidence,
        silver_manifest=manifest,
        silver_manifest_sha256=manifest_sha256,
    )
