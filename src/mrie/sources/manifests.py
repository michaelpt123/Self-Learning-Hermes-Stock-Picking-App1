"""Typed Checkpoint 3B manifests and immutable canonical publication."""

from __future__ import annotations

import hashlib
import json
import math
import re
import stat
from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path, PurePosixPath
from typing import Annotated, Final, Literal, cast

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    field_serializer,
    field_validator,
    model_validator,
)
from pydantic_core import PydanticSerializationError

from mrie.errors import (
    GovernedFileError,
    GovernedHandleReleaseError,
    ImmutableWriteError,
    PathContainmentError,
)
from mrie.paths import (
    GovernedDirectoryEntry,
    _GovernedCreatedFileTransaction,
    ensure_governed_directory,
    governed_lexical_path,
    hold_governed_directory_inventory,
    safe_read_bytes,
    validate_project_root,
)
from mrie.sources.models import HistoryRequest, SourceManifest, SourceManifestStatus
from mrie.sources.security import safe_request_identity
from mrie.sources.storage import (
    ImmutableIdentityStore,
    ImmutablePayloadStore,
    StoredPayload,
)
from mrie.sources.universe import CORE_UNIVERSE_SYMBOLS, CORE_UNIVERSE_VERSION_ID

_SOURCE_HOSTS: Final[tuple[str, ...]] = ("query2.finance.yahoo.com",)
_SOURCE_PATH_PREFIXES: Final[tuple[str, ...]] = ("/v8/finance/chart/",)
_IDENTIFIER_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]*$")
_SOURCE_ATTEMPT_SUFFIX_PATTERN: Final[re.Pattern[str]] = re.compile(
    r"^(?P<attempt>[1-5])-(?P<status>complete|partial|failed|invalid)$"
)
_PLATFORM_PATH_TYPE: Final[type[Path]] = type(Path())


def _utc_datetime(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("manifest timestamps must be timezone-aware")
    return value.astimezone(UTC)


def _uppercase_sha256(value: str) -> str:
    return value.upper()


def run_manifest_identity(
    run_id: str,
    status: Literal["STARTED", "COMPLETE", "FAILED", "INVALID"],
) -> str:
    """Return the deterministic, create-once identity of one run-state manifest."""
    identity = f"{run_id}:{status.casefold()}"
    if len(identity) > 255 or _IDENTIFIER_PATTERN.fullmatch(identity) is None:
        raise ValueError("run-state manifest identity is invalid")
    return identity


UtcDateTime = Annotated[datetime, AfterValidator(_utc_datetime)]
Identifier = Annotated[
    str,
    Field(min_length=1, max_length=255, pattern=r"^[A-Za-z0-9][A-Za-z0-9._:-]*$"),
]
Sha256 = Annotated[
    str,
    Field(pattern=r"^[A-Fa-f0-9]{64}$"),
    AfterValidator(_uppercase_sha256),
]


class _FrozenManifestModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        populate_by_name=True,
        strict=True,
    )


class YFinanceRequestManifest(_FrozenManifestModel):
    """Secret-free identity of one governed yfinance daily-history request."""

    schema_version: Literal["mrie.yfinance_request_manifest.v1"] = (
        "mrie.yfinance_request_manifest.v1"
    )
    contract_version: Literal["mrie.contracts.v1"] = "mrie.contracts.v1"
    request_manifest_id: Identifier
    run_id: Identifier
    provider_id: Literal["yahoo_finance"] = "yahoo_finance"
    client_library: Literal["yfinance"] = "yfinance"
    client_version: Literal["1.7.0"] = "1.7.0"
    provider_endpoint: Literal["yfinance.Ticker.history"] = "yfinance.Ticker.history"
    mapping_version: Literal["mrie.yfinance.v1"] = "mrie.yfinance.v1"
    history_basis: Literal["LATEST_REVISED_HISTORY"] = "LATEST_REVISED_HISTORY"
    symbol: str
    start: date
    end: date
    interval: Literal["1d"] = "1d"
    auto_adjust: Literal[False] = False
    actions: Literal[True] = True
    prepost: Literal[False] = False
    repair: Literal[False] = False
    keepna: Literal[True] = True
    rounding: Literal[False] = False
    read_timeout_seconds: float = Field(gt=0.0, le=60.0)
    max_response_bytes: int = Field(ge=1_024, le=100_000_000)
    max_attempts: int = Field(ge=1, le=5)
    max_requests_per_minute: int = Field(ge=1, le=60)
    safe_request_identity: str = Field(min_length=1, max_length=2_048)
    requested_at: UtcDateTime
    created_at: UtcDateTime

    @field_validator("symbol")
    @classmethod
    def validate_symbol(cls, value: str) -> str:
        try:
            normalized = HistoryRequest.validate_symbol(value)
        except ValueError:
            raise ValueError("request symbol is outside the frozen MRIE universe") from None
        if normalized != value:
            raise ValueError("request symbol must already be canonical")
        return normalized

    @model_validator(mode="after")
    def validate_request(self) -> YFinanceRequestManifest:
        if self.start >= self.end:
            raise ValueError("request end must be after start")
        if self.created_at < self.requested_at:
            raise ValueError("request manifest creation precedes request time")
        try:
            canonical = safe_request_identity(
                self.safe_request_identity,
                expected_symbol=self.symbol,
                allowed_hosts=_SOURCE_HOSTS,
                allowed_path_prefixes=_SOURCE_PATH_PREFIXES,
            )
        except Exception:
            raise ValueError("request identity is outside the governed endpoint") from None
        if canonical != self.safe_request_identity:
            raise ValueError("request identity must already be query-free and canonical")
        expected_id = f"request-{self.run_id}-{self.symbol.casefold()}"
        if self.request_manifest_id != expected_id:
            raise ValueError("request manifest identity does not bind run and symbol")
        return self


class RunValidationSummary(_FrozenManifestModel):
    """Immutable typed content for the accepted run-manifest summary object."""

    expected_instrument_count: int = Field(ge=1)
    complete_source_manifest_count: int = Field(ge=0)
    partial_source_manifest_count: int = Field(ge=0)
    failed_source_manifest_count: int = Field(ge=0)
    invalid_source_manifest_count: int = Field(ge=0)
    warning_count: int = Field(ge=0)

    @property
    def terminal_source_manifest_count(self) -> int:
        return (
            self.complete_source_manifest_count
            + self.partial_source_manifest_count
            + self.failed_source_manifest_count
            + self.invalid_source_manifest_count
        )

    @model_validator(mode="after")
    def validate_counts(self) -> RunValidationSummary:
        if self.terminal_source_manifest_count > self.expected_instrument_count:
            raise ValueError("run validation counts exceed the expected instrument count")
        return self


class RunManifest(_FrozenManifestModel):
    """Typed implementation of the accepted mrie.run_manifest.v1 schema."""

    schema_version: Literal["mrie.run_manifest.v1"] = "mrie.run_manifest.v1"
    contract_version: Literal["mrie.contracts.v1"] = "mrie.contracts.v1"
    quality_rule_version: Literal["mrie.quality.v1"] = "mrie.quality.v1"
    run_id: Identifier
    experiment_id: Identifier | None = None
    started_at: UtcDateTime
    completed_at: UtcDateTime | None = None
    data_cutoff_at: UtcDateTime | None = None
    decision_eligible_at: UtcDateTime | None = None
    code_identity: str = Field(min_length=1, max_length=255)
    configuration_fingerprint: str = Field(min_length=1, max_length=255)
    dependency_lock_sha256: Sha256
    warehouse_schema_version: Literal[1] = 1
    command_identity: str = Field(min_length=1, max_length=512)
    deterministic_seed: int | None = None
    input_source_manifest_ids: tuple[Identifier, ...]
    output_snapshot_id: Identifier | None = None
    status: Literal["STARTED", "COMPLETE", "FAILED", "INVALID"]
    validation_summary: RunValidationSummary
    created_at: UtcDateTime

    @field_validator("input_source_manifest_ids")
    @classmethod
    def validate_source_ids(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        if len(value) != len(set(value)):
            raise ValueError("run source manifest identifiers must be unique")
        return value

    @model_validator(mode="after")
    def validate_run_state(self) -> RunManifest:
        if self.created_at < self.started_at:
            raise ValueError("run manifest creation precedes run start")
        if self.completed_at is not None and (
            self.completed_at < self.started_at or self.created_at < self.completed_at
        ):
            raise ValueError("run completion chronology is invalid")
        if (
            self.data_cutoff_at is not None
            and self.decision_eligible_at is not None
            and self.decision_eligible_at < self.data_cutoff_at
        ):
            raise ValueError("run decision eligibility precedes its data cutoff")
        if (
            self.decision_eligible_at is not None
            and self.completed_at is not None
            and self.completed_at < self.decision_eligible_at
        ):
            raise ValueError("run completion precedes decision eligibility")

        try:
            run_manifest_identity(self.run_id, self.status)
        except ValueError:
            raise ValueError("run-state manifest identity is invalid") from None
        if self.validation_summary.terminal_source_manifest_count != len(
            self.input_source_manifest_ids
        ):
            raise ValueError("run terminal counts and source identifiers do not reconcile")

        if self.status == "STARTED":
            if (
                self.completed_at is not None
                or self.decision_eligible_at is not None
                or self.output_snapshot_id is not None
                or self.input_source_manifest_ids
                or self.validation_summary.terminal_source_manifest_count
                or self.validation_summary.warning_count
            ):
                raise ValueError("started run cannot be completed or publish a snapshot")
        elif self.status == "COMPLETE":
            if (
                self.completed_at is None
                or self.data_cutoff_at is None
                or self.decision_eligible_at is None
                or self.output_snapshot_id is None
            ):
                raise ValueError(
                    "complete run requires cutoff, eligibility, completion, and snapshot"
                )
            if self.validation_summary.terminal_source_manifest_count != (
                self.validation_summary.expected_instrument_count
            ):
                raise ValueError("complete run requires a terminal result for every instrument")
            if (
                self.validation_summary.complete_source_manifest_count
                != self.validation_summary.expected_instrument_count
                or self.validation_summary.partial_source_manifest_count
                or self.validation_summary.failed_source_manifest_count
                or self.validation_summary.invalid_source_manifest_count
            ):
                raise ValueError("complete run requires every source manifest to be complete")
        else:
            if self.completed_at is None or self.output_snapshot_id is not None:
                raise ValueError("failed or invalid run requires completion without a snapshot")
        return self


class QualityScope(_FrozenManifestModel):
    """Immutable typed implementation of the accepted quality scope object."""

    dataset: str = Field(min_length=1, max_length=255)
    fields: tuple[str, ...]
    instruments: tuple[str, ...]
    session_dates: tuple[date, ...]

    @model_validator(mode="after")
    def validate_scope(self) -> QualityScope:
        for name, values in (
            ("fields", self.fields),
            ("instruments", self.instruments),
            ("session_dates", self.session_dates),
        ):
            if len(values) != len(set(values)):
                raise ValueError(f"quality scope {name} must be unique")
            if not values:
                raise ValueError(f"quality scope {name} must not be empty")
        if self.session_dates != tuple(sorted(self.session_dates)):
            raise ValueError("quality scope session dates must be sorted")
        return self


class DispositionCounts(_FrozenManifestModel):
    """Accepted quality disposition object with immutable named counts."""

    accept: int = Field(alias="ACCEPT", ge=0)
    accept_with_warning: int = Field(alias="ACCEPT_WITH_WARNING", ge=0)
    quarantine: int = Field(alias="QUARANTINE", ge=0)
    reject: int = Field(alias="REJECT", ge=0)

    @property
    def total(self) -> int:
        return self.accept + self.accept_with_warning + self.quarantine + self.reject


class QualityFlagCount(_FrozenManifestModel):
    """One immutable entry serialized into the accepted flag-count object."""

    code: str = Field(pattern=r"^[A-Z][A-Z0-9_]*$")
    count: int = Field(ge=0)


type QualityMetricValue = str | int | float | bool


class QualityMetric(_FrozenManifestModel):
    """One immutable scalar metric in a quality rule's details object."""

    name: str = Field(min_length=1, max_length=128, pattern=r"^[a-z][a-z0-9_]*$")
    value: QualityMetricValue

    @field_validator("value")
    @classmethod
    def validate_metric_value(cls, value: QualityMetricValue) -> QualityMetricValue:
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError("quality detail metrics must be finite")
        return value


class QualityRuleDetails(_FrozenManifestModel):
    """Typed immutable content serialized as a rule-details JSON object."""

    summary: str = Field(min_length=1, max_length=4_096)
    affected_symbols: tuple[str, ...] = ()
    affected_session_dates: tuple[date, ...] = ()
    metrics: tuple[QualityMetric, ...] = ()

    @field_validator("metrics", mode="before")
    @classmethod
    def parse_metrics(cls, value: object) -> object:
        if isinstance(value, Mapping):
            return tuple({"name": str(key), "value": item} for key, item in value.items())
        return value

    @field_serializer("metrics")
    def serialize_metrics(self, value: tuple[QualityMetric, ...]) -> dict[str, object]:
        return {item.name: item.value for item in value}

    @model_validator(mode="after")
    def validate_details(self) -> QualityRuleDetails:
        if len(self.affected_symbols) != len(set(self.affected_symbols)):
            raise ValueError("affected quality symbols must be unique")
        if len(self.affected_session_dates) != len(set(self.affected_session_dates)):
            raise ValueError("affected quality sessions must be unique")
        names = [metric.name for metric in self.metrics]
        if len(names) != len(set(names)):
            raise ValueError("quality detail metric names must be unique")
        return self


class QualityRuleResult(_FrozenManifestModel):
    """Typed implementation of one accepted quality rule result."""

    rule_id: Identifier
    status: Literal["PASS", "WARN", "DATA_INSUFFICIENT", "FAIL"]
    affected_count: int = Field(ge=0)
    details: QualityRuleDetails


class QualityException(_FrozenManifestModel):
    """Typed implementation of one accepted temporary quality exception."""

    exception_id: Identifier
    rule_id: Identifier
    scope: str = Field(min_length=1, max_length=1_024)
    rationale: str = Field(min_length=1, max_length=4_096)
    approved_at: UtcDateTime
    expires_at: UtcDateTime

    @model_validator(mode="after")
    def validate_expiry(self) -> QualityException:
        if self.expires_at <= self.approved_at:
            raise ValueError("quality exception must expire after approval")
        return self


class QualityManifest(_FrozenManifestModel):
    """Typed implementation of the accepted mrie.quality_manifest.v1 schema."""

    schema_version: Literal["mrie.quality_manifest.v1"] = "mrie.quality_manifest.v1"
    contract_version: Literal["mrie.contracts.v1"] = "mrie.contracts.v1"
    quality_rule_version: Literal["mrie.quality.v1"] = "mrie.quality.v1"
    quality_manifest_id: Identifier
    run_id: Identifier
    snapshot_id: Identifier | None = None
    evaluated_at: UtcDateTime
    data_cutoff_at: UtcDateTime | None = None
    scope: QualityScope
    expected_record_count: int | None = Field(default=None, ge=0)
    observed_record_count: int = Field(ge=0)
    disposition_counts: DispositionCounts
    flag_counts: tuple[QualityFlagCount, ...]
    rule_results: tuple[QualityRuleResult, ...]
    thresholds_fingerprint: str = Field(min_length=1, max_length=255)
    exceptions: tuple[QualityException, ...]
    final_state: Literal["PASS", "WARN", "DATA_INSUFFICIENT", "FAIL"]

    @field_validator("flag_counts", mode="before")
    @classmethod
    def parse_flag_counts(cls, value: object) -> object:
        if isinstance(value, Mapping):
            return tuple({"code": str(key), "count": count} for key, count in value.items())
        return value

    @field_serializer("flag_counts")
    def serialize_flag_counts(self, value: tuple[QualityFlagCount, ...]) -> dict[str, int]:
        return {item.code: item.count for item in value}

    @model_validator(mode="after")
    def validate_quality_manifest(self) -> QualityManifest:
        if self.data_cutoff_at is not None and self.evaluated_at < self.data_cutoff_at:
            raise ValueError("quality evaluation precedes its data cutoff")
        if self.disposition_counts.total != self.observed_record_count:
            raise ValueError("quality disposition counts do not reconcile")
        flag_codes = [item.code for item in self.flag_counts]
        if len(flag_codes) != len(set(flag_codes)):
            raise ValueError("quality flag codes must be unique")
        rule_ids = [item.rule_id for item in self.rule_results]
        if len(rule_ids) != len(set(rule_ids)):
            raise ValueError("quality rule identifiers must be unique")
        exception_ids = [item.exception_id for item in self.exceptions]
        if len(exception_ids) != len(set(exception_ids)):
            raise ValueError("quality exception identifiers must be unique")
        if self.final_state == "PASS" and any(
            result.status != "PASS" for result in self.rule_results
        ):
            raise ValueError("passing quality manifest cannot contain a non-passing rule")
        if self.final_state != "FAIL" and any(
            result.status == "FAIL" for result in self.rule_results
        ):
            raise ValueError("failing quality rule cannot be downgraded")
        return self


def _project_relative_raw_path(value: str) -> str:
    if (
        not value
        or value != value.strip()
        or "\\" in value
        or ":" in value
        or "?" in value
        or "#" in value
        or any(character.isspace() or ord(character) < 32 for character in value)
    ):
        raise ValueError("snapshot partition path is not canonical")
    path = PurePosixPath(value)
    if (
        path.is_absolute()
        or path.as_posix() != value
        or any(part in {"", ".", ".."} for part in path.parts)
    ):
        raise ValueError("snapshot partition path is not project-relative")
    if len(path.parts) < 3 or path.parts[:2] != ("data", "raw"):
        raise ValueError("snapshot partition must be beneath data/raw")
    return path.as_posix()


ProjectRelativeRawPath = Annotated[str, AfterValidator(_project_relative_raw_path)]


class SnapshotPartition(_FrozenManifestModel):
    """Typed implementation of one accepted immutable snapshot partition."""

    path: ProjectRelativeRawPath
    sha256: Sha256
    byte_count: int = Field(ge=0)
    record_count: int = Field(ge=0)
    schema_version: str = Field(min_length=1)
    min_event_time: UtcDateTime
    max_event_time: UtcDateTime
    min_availability_time: UtcDateTime
    max_availability_time: UtcDateTime

    @model_validator(mode="after")
    def validate_partition_times(self) -> SnapshotPartition:
        if self.max_event_time < self.min_event_time:
            raise ValueError("partition event-time range is reversed")
        if self.max_availability_time < self.min_availability_time:
            raise ValueError("partition availability-time range is reversed")
        if self.max_availability_time < self.max_event_time:
            raise ValueError("partition availability precedes its latest event")
        return self


class SnapshotManifest(_FrozenManifestModel):
    """Typed implementation of the accepted mrie.snapshot_manifest.v1 schema."""

    schema_version: Literal["mrie.snapshot_manifest.v1"] = "mrie.snapshot_manifest.v1"
    contract_version: Literal["mrie.contracts.v1"] = "mrie.contracts.v1"
    quality_rule_version: Literal["mrie.quality.v1"] = "mrie.quality.v1"
    snapshot_id: Identifier
    parent_snapshot_id: Identifier | None = None
    run_id: Identifier
    code_identity: str = Field(min_length=1, max_length=255)
    configuration_fingerprint: str = Field(min_length=1, max_length=255)
    data_cutoff_at: UtcDateTime
    decision_eligible_at: UtcDateTime
    universe_version_id: Identifier
    source_manifest_ids: tuple[Identifier, ...] = Field(min_length=1)
    partitions: tuple[SnapshotPartition, ...] = Field(min_length=1)
    quality_manifest_id: Identifier | None = None
    quality_state: Literal["PASS", "WARN", "DATA_INSUFFICIENT", "FAIL"]
    publication_status: Literal["STAGED", "COMPLETE", "INVALID"]
    created_at: UtcDateTime

    @model_validator(mode="after")
    def validate_snapshot(self) -> SnapshotManifest:
        if self.parent_snapshot_id == self.snapshot_id:
            raise ValueError("snapshot cannot be its own parent")
        if self.decision_eligible_at < self.data_cutoff_at:
            raise ValueError("snapshot decision eligibility precedes its data cutoff")
        if self.created_at < self.decision_eligible_at:
            raise ValueError("snapshot creation precedes decision eligibility")
        if len(self.source_manifest_ids) != len(set(self.source_manifest_ids)):
            raise ValueError("snapshot source manifest identifiers must be unique")
        if len(self.source_manifest_ids) != len(self.partitions):
            raise ValueError("snapshot source and partition counts do not reconcile")
        paths = [partition.path for partition in self.partitions]
        if len(paths) != len(set(paths)):
            raise ValueError("snapshot partition paths must be unique")
        if self.publication_status == "COMPLETE":
            if self.quality_manifest_id is None:
                raise ValueError("complete snapshot requires a quality manifest")
            if self.quality_state == "FAIL":
                raise ValueError("failed quality cannot publish a complete snapshot")
            if any(
                partition.byte_count < 1 or partition.record_count < 1
                for partition in self.partitions
            ):
                raise ValueError("complete snapshot requires nonempty partitions")
        return self


type ManifestModel = (
    YFinanceRequestManifest | SourceManifest | RunManifest | QualityManifest | SnapshotManifest
)


class ManifestKind(str):
    """Closed manifest-kind values used only in generated store paths."""

    REQUEST = "requests"
    SOURCE = "sources"
    RUN = "runs"
    QUALITY = "quality"
    SNAPSHOT = "snapshots"


_MANIFEST_METADATA: Final[dict[type[BaseModel], tuple[str, str]]] = {
    YFinanceRequestManifest: (ManifestKind.REQUEST, "request_manifest_id"),
    SourceManifest: (ManifestKind.SOURCE, "source_manifest_id"),
    RunManifest: (ManifestKind.RUN, "run_id"),
    QualityManifest: (ManifestKind.QUALITY, "quality_manifest_id"),
    SnapshotManifest: (ManifestKind.SNAPSHOT, "snapshot_id"),
}
_MANIFEST_BY_KIND: Final[dict[str, type[BaseModel]]] = {
    kind: model_type for model_type, (kind, _identifier_field) in _MANIFEST_METADATA.items()
}


def _publication_identity(manifest: ManifestModel) -> str:
    """Resolve the unique immutable identity of one manifest publication state."""
    if type(manifest) is RunManifest:
        try:
            return run_manifest_identity(manifest.run_id, manifest.status)
        except ValueError:
            raise ImmutableWriteError("Manifest identity is invalid.") from None
    metadata = _MANIFEST_METADATA[type(manifest)]
    identity = getattr(manifest, metadata[1])
    if (
        type(identity) is not str
        or _IDENTIFIER_PATTERN.fullmatch(identity) is None
        or len(identity) > 255
    ):
        raise ImmutableWriteError("Manifest identity is invalid.")
    return identity


def _revalidate_manifest(manifest: ManifestModel) -> ManifestModel:
    model_class = type(manifest)
    metadata = _MANIFEST_METADATA.get(model_class)
    if metadata is None:
        raise ImmutableWriteError("Manifest type is not approved for immutable publication.")
    try:
        dumped = manifest.model_dump(mode="python", by_alias=True, warnings="error")
        validated = model_class.model_validate(dumped, strict=True)
    except (
        AttributeError,
        PydanticSerializationError,
        TypeError,
        ValidationError,
        ValueError,
    ):
        raise ImmutableWriteError("Manifest failed complete-publication validation.") from None
    return validated


def canonical_manifest_bytes(manifest: ManifestModel) -> bytes:
    """Return deterministic UTF-8 JSON after revalidating the complete model graph."""
    validated = _revalidate_manifest(manifest)
    try:
        payload = validated.model_dump(
            mode="json",
            by_alias=True,
            warnings="error",
        )
        return json.dumps(
            payload,
            allow_nan=False,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
    except (PydanticSerializationError, TypeError, ValueError):
        raise ImmutableWriteError("Manifest could not be serialized canonically.") from None


@dataclass(frozen=True, slots=True)
class PublishedManifest:
    """Immutable publication identity for one canonical manifest."""

    kind: str
    manifest_id: str
    path: Path
    content_sha256: str
    byte_count: int
    created: bool


def _validated_published_manifest_identity(
    publication: PublishedManifest,
    *,
    label: str,
) -> PublishedManifest:
    """Reject structurally forged publication identities before path hashing."""
    if (
        type(publication) is not PublishedManifest
        or type(publication.kind) is not str
        or type(publication.manifest_id) is not str
        or type(publication.path) is not _PLATFORM_PATH_TYPE
        or type(publication.content_sha256) is not str
        or type(publication.byte_count) is not int
        or type(publication.created) is not bool
    ):
        raise ImmutableWriteError(f"Snapshot {label} manifest identity is invalid.")
    return PublishedManifest(
        kind=publication.kind,
        manifest_id=publication.manifest_id,
        path=publication.path,
        content_sha256=publication.content_sha256,
        byte_count=publication.byte_count,
        created=publication.created,
    )


def _freeze_published_manifests(
    publications: Sequence[PublishedManifest],
    *,
    label: str,
) -> tuple[PublishedManifest, ...]:
    """Materialize and structurally validate one caller collection exactly once."""
    try:
        frozen = tuple(publications)
    except Exception as exc:
        raise ImmutableWriteError(f"Snapshot {label} manifest collection is invalid.") from exc
    return tuple(
        _validated_published_manifest_identity(publication, label=label) for publication in frozen
    )


def _validated_stored_payload_identity(
    payload: StoredPayload,
    *,
    label: str,
) -> StoredPayload:
    """Reject structurally forged raw identities before path hashing."""
    if (
        type(payload) is not StoredPayload
        or type(payload.path) is not _PLATFORM_PATH_TYPE
        or type(payload.content_sha256) is not str
        or type(payload.byte_count) is not int
        or type(payload.created) is not bool
    ):
        raise ImmutableWriteError(f"Snapshot {label} payload identity is invalid.")
    return StoredPayload(
        path=payload.path,
        content_sha256=payload.content_sha256,
        byte_count=payload.byte_count,
        created=payload.created,
    )


def _freeze_stored_payloads(
    payloads: Sequence[StoredPayload],
    *,
    label: str,
) -> tuple[StoredPayload, ...]:
    """Materialize and structurally validate one raw collection exactly once."""
    try:
        frozen = tuple(payloads)
    except Exception as exc:
        raise ImmutableWriteError(f"Snapshot {label} payload collection is invalid.") from exc
    return tuple(_validated_stored_payload_identity(payload, label=label) for payload in frozen)


class ImmutableManifestStore:
    """Publish canonical manifests under create-once logical identities."""

    def __init__(self, root: Path, base_path: Path) -> None:
        try:
            self._root = validate_project_root(root)
            self._base_path = governed_lexical_path(base_path, self._root)
        except (GovernedFileError, OSError, PathContainmentError) as exc:
            raise ImmutableWriteError("Manifest store path is outside its governed root.") from exc
        self._stores: dict[str, ImmutableIdentityStore] = {}

    def _store(self, kind: str) -> ImmutableIdentityStore:
        if kind not in {
            ManifestKind.REQUEST,
            ManifestKind.SOURCE,
            ManifestKind.RUN,
            ManifestKind.QUALITY,
            ManifestKind.SNAPSHOT,
        }:
            raise ImmutableWriteError("Manifest kind is not approved.")
        store = self._stores.get(kind)
        if store is None:
            store = ImmutableIdentityStore(self._root, self._base_path / kind)
            self._stores[kind] = store
        return store

    def publish(self, manifest: ManifestModel) -> PublishedManifest:
        """Revalidate, serialize, and immutably publish one manifest."""
        published, transaction = self._stage_publication(manifest)
        if transaction is not None:
            try:
                transaction.commit()
            except (GovernedFileError, OSError, PathContainmentError, ValueError) as exc:
                raise ImmutableWriteError(
                    "Cannot publish immutable project-local manifest."
                ) from exc
        return published

    def _stage_publication(
        self,
        manifest: ManifestModel,
    ) -> tuple[PublishedManifest, _GovernedCreatedFileTransaction | None]:
        """Stage a canonical manifest while retaining any new file transaction."""
        validated = _revalidate_manifest(manifest)
        metadata = _MANIFEST_METADATA[type(validated)]
        kind, _identifier_field = metadata
        manifest_id = _publication_identity(validated)
        stored, transaction = self._store(kind)._stage_uncommitted(
            manifest_id,
            canonical_manifest_bytes(validated),
            suffix=".json",
        )
        try:
            return (
                PublishedManifest(
                    kind=kind,
                    manifest_id=manifest_id,
                    path=stored.path,
                    content_sha256=stored.content_sha256,
                    byte_count=stored.byte_count,
                    created=stored.created,
                ),
                transaction,
            )
        except BaseException as failure:
            if transaction is not None:
                try:
                    transaction.rollback()
                except BaseException as cleanup_failure:
                    if not isinstance(cleanup_failure, Exception) and isinstance(
                        failure, Exception
                    ):
                        cleanup_failure.add_note(
                            "An earlier staged manifest construction also failed."
                        )
                        raise cleanup_failure from None
                    failure.add_note(str(cleanup_failure))
            raise

    def _verified_model(
        self,
        published: PublishedManifest,
    ) -> tuple[PublishedManifest, ManifestModel]:
        """Re-read, revalidate, and canonicalize one published manifest."""
        if (
            type(published) is not PublishedManifest
            or type(published.kind) is not str
            or type(published.manifest_id) is not str
            or type(published.created) is not bool
        ):
            raise ImmutableWriteError("Published manifest identity is invalid.")
        if (
            published.kind
            not in {
                ManifestKind.REQUEST,
                ManifestKind.SOURCE,
                ManifestKind.RUN,
                ManifestKind.QUALITY,
                ManifestKind.SNAPSHOT,
            }
            or _IDENTIFIER_PATTERN.fullmatch(published.manifest_id) is None
            or len(published.manifest_id) > 255
        ):
            raise ImmutableWriteError("Published manifest identity is invalid.")
        verified = self._store(published.kind).verify(
            published.manifest_id,
            StoredPayload(
                path=published.path,
                content_sha256=published.content_sha256,
                byte_count=published.byte_count,
                created=False,
            ),
        )
        verified_publication = PublishedManifest(
            kind=published.kind,
            manifest_id=published.manifest_id,
            path=verified.path,
            content_sha256=verified.content_sha256,
            byte_count=verified.byte_count,
            created=False,
        )
        model_class = _MANIFEST_BY_KIND[published.kind]
        try:
            payload = safe_read_bytes(verified.path, self._root)
            # JSON-native date/time and enum values necessarily arrive as strings.
            # Permit those JSON representations at the decoding boundary, then run
            # the full strict typed revalidation below and require byte-for-byte
            # canonical equivalence before trusting the published artifact.
            parsed = model_class.model_validate_json(payload, strict=False)
            validated = _revalidate_manifest(cast(ManifestModel, parsed))
            digest = hashlib.sha256(payload).hexdigest().upper()
            if digest != verified.content_sha256 or len(payload) != verified.byte_count:
                raise ImmutableWriteError("Published manifest changed during verification.")
            if (
                _publication_identity(validated) != published.manifest_id
                or canonical_manifest_bytes(validated) != payload
            ):
                raise ImmutableWriteError("Published manifest content is not canonical.")
        except ImmutableWriteError:
            raise
        except (
            AttributeError,
            GovernedFileError,
            OSError,
            PydanticSerializationError,
            TypeError,
            ValidationError,
            ValueError,
        ) as exc:
            raise ImmutableWriteError("Published manifest content is invalid.") from exc
        return verified_publication, validated

    def verify(self, published: PublishedManifest) -> PublishedManifest:
        """Re-read one published manifest through its exact kind-specific store."""
        verified, _manifest = self._verified_model(published)
        return verified

    def _verified_publications(
        self,
        publications: tuple[PublishedManifest, ...],
        *,
        kind: str,
        label: str,
    ) -> tuple[tuple[PublishedManifest, ManifestModel], ...]:
        """Verify an exact, identity-unique sequence of one manifest kind."""
        verified_items: list[tuple[PublishedManifest, ManifestModel]] = []
        seen: set[str] = set()
        for publication in publications:
            verified, model = self._verified_model(publication)
            if verified.kind != kind:
                raise ImmutableWriteError(f"Snapshot {label} manifest kind is invalid.")
            if verified.manifest_id in seen:
                raise ImmutableWriteError(f"Snapshot {label} manifest identities are duplicated.")
            seen.add(verified.manifest_id)
            verified_items.append((verified, model))
        if not verified_items:
            raise ImmutableWriteError(f"Snapshot {label} manifests are required.")
        return tuple(verified_items)

    def _verified_payloads(
        self,
        raw_store: ImmutablePayloadStore,
        payloads: tuple[StoredPayload, ...],
        *,
        label: str,
    ) -> dict[str, StoredPayload]:
        """Verify exact raw-store payload identities keyed by project-relative path."""
        verified: dict[str, StoredPayload] = {}
        for payload in payloads:
            if type(payload) is not StoredPayload:
                raise ImmutableWriteError(f"Snapshot {label} payload identity is invalid.")
            stored = raw_store.verify(payload)
            try:
                relative = stored.path.relative_to(self._root).as_posix()
            except ValueError as exc:
                raise ImmutableWriteError(
                    f"Snapshot {label} payload escaped the project root."
                ) from exc
            if relative in verified:
                raise ImmutableWriteError(f"Snapshot {label} payloads are duplicated.")
            verified[relative] = stored
        if not verified:
            raise ImmutableWriteError(f"Snapshot {label} payloads are required.")
        return verified

    @staticmethod
    def _payload_fingerprint(payload: StoredPayload) -> tuple[str, int]:
        return payload.content_sha256, payload.byte_count

    @staticmethod
    def _inventory_entry_identities(
        entries: Sequence[GovernedDirectoryEntry],
    ) -> dict[Path, tuple[int, int, int, int, int, int, int]]:
        """Bind an inventory path set to exact filesystem entry identities."""
        return {
            entry.path: (
                entry.stat_result.st_dev,
                entry.stat_result.st_ino,
                entry.stat_result.st_mode,
                entry.stat_result.st_nlink,
                entry.stat_result.st_size if stat.S_ISREG(entry.stat_result.st_mode) else 0,
                getattr(entry.stat_result, "st_file_attributes", 0),
                getattr(entry.stat_result, "st_reparse_tag", 0),
            )
            for entry in entries
        }

    @staticmethod
    def _source_attempt_number(
        source: SourceManifest,
        request: YFinanceRequestManifest,
    ) -> int:
        prefix = f"source-{request.run_id}-{request.symbol.casefold()}-attempt-"
        if not source.source_manifest_id.startswith(prefix):
            raise ImmutableWriteError(
                "Snapshot source identity does not bind its request symbol and run."
            )
        match = _SOURCE_ATTEMPT_SUFFIX_PATTERN.fullmatch(
            source.source_manifest_id.removeprefix(prefix)
        )
        expected_status = source.status.value.casefold()
        if match is None or match.group("status") != expected_status:
            raise ImmutableWriteError("Snapshot source identity does not bind its attempt status.")
        attempt = int(match.group("attempt"))
        if attempt > request.max_attempts:
            raise ImmutableWriteError("Snapshot source attempt exceeds its request policy.")
        return attempt

    def _reconcile_request_source_graph(
        self,
        snapshot: SnapshotManifest,
        requests: tuple[YFinanceRequestManifest, ...],
        sources: tuple[SourceManifest, ...],
    ) -> tuple[SourceManifest, ...]:
        """Bind request identities to every received source and final selection."""
        if snapshot.universe_version_id != CORE_UNIVERSE_VERSION_ID:
            raise ImmutableWriteError("Snapshot universe identity is not the governed core 19.")
        if snapshot.parent_snapshot_id is not None:
            raise ImmutableWriteError("Initial backfill snapshot cannot have a parent.")
        if tuple(request.symbol for request in requests) != CORE_UNIVERSE_SYMBOLS:
            raise ImmutableWriteError(
                "Snapshot request manifests do not match the ordered core 19."
            )
        if any(request.run_id != snapshot.run_id for request in requests):
            raise ImmutableWriteError("Snapshot request run identity is inconsistent.")
        request_by_id = {request.request_manifest_id: request for request in requests}
        if len(request_by_id) != len(requests):
            raise ImmutableWriteError("Snapshot request manifest identities are duplicated.")

        by_request: defaultdict[str, list[tuple[int, SourceManifest]]] = defaultdict(list)
        for source in sources:
            request_identity = source.request_or_document_identity
            request = request_by_id.get(request_identity or "")
            if request is None:
                raise ImmutableWriteError(
                    "Snapshot source manifest does not reference a supplied request."
                )
            if source.run_id != snapshot.run_id:
                raise ImmutableWriteError("Snapshot source run identity is inconsistent.")
            if source.byte_count < 1:
                raise ImmutableWriteError("Snapshot received source has no response bytes.")
            if source.retrieval_started_at.astimezone(UTC) < request.created_at:
                raise ImmutableWriteError("Snapshot source retrieval precedes its request.")
            if source.retrieval_time.astimezone(UTC) > snapshot.created_at:
                raise ImmutableWriteError("Snapshot source retrieval follows publication.")
            attempt = self._source_attempt_number(source, request)
            by_request[request.request_manifest_id].append((attempt, source))

        complete_sources: list[SourceManifest] = []
        for request in requests:
            attempts = sorted(
                by_request.get(request.request_manifest_id, ()),
                key=lambda item: item[0],
            )
            if not attempts:
                raise ImmutableWriteError("Snapshot request has no received source manifest.")
            attempt_numbers = [attempt for attempt, _source in attempts]
            if len(attempt_numbers) != len(set(attempt_numbers)):
                raise ImmutableWriteError("Snapshot source attempt identities are duplicated.")
            complete = [
                (attempt, source)
                for attempt, source in attempts
                if source.status is SourceManifestStatus.COMPLETE
            ]
            if len(complete) != 1 or complete[0][0] != max(attempt_numbers):
                raise ImmutableWriteError(
                    "Snapshot request does not resolve to one final complete source."
                )
            final_source = complete[0][1]
            if (
                final_source.coverage_start is None
                or final_source.coverage_end is None
                or final_source.coverage_start.astimezone(UTC).date() < request.start
                or final_source.coverage_end.astimezone(UTC).date() >= request.end
            ):
                raise ImmutableWriteError(
                    "Snapshot complete source coverage escapes its request dates."
                )
            complete_sources.append(final_source)

        expected_source_ids = tuple(source.source_manifest_id for source in complete_sources)
        if expected_source_ids != snapshot.source_manifest_ids:
            raise ImmutableWriteError(
                "Snapshot selected sources do not match the request-resolved sources."
            )
        return tuple(complete_sources)

    def _reconcile_raw_evidence(
        self,
        snapshot: SnapshotManifest,
        sources: tuple[SourceManifest, ...],
        complete_sources: tuple[SourceManifest, ...],
        received: dict[str, StoredPayload],
        selected: dict[str, StoredPayload],
        inventory: tuple[StoredPayload, ...],
    ) -> None:
        """Bind every source, raw receipt, selected payload, and snapshot partition."""
        inventoried = {item.path.relative_to(self._root).as_posix(): item for item in inventory}
        if {path: self._payload_fingerprint(payload) for path, payload in inventoried.items()} != {
            path: self._payload_fingerprint(payload) for path, payload in received.items()
        }:
            raise ImmutableWriteError(
                "Snapshot received payloads do not account for the raw response namespace."
            )

        received_by_fingerprint: defaultdict[tuple[str, int], list[str]] = defaultdict(list)
        for path, payload in received.items():
            received_by_fingerprint[self._payload_fingerprint(payload)].append(path)
        referenced_payload_paths: set[str] = set()
        for source in sources:
            paths = received_by_fingerprint.get((source.content_sha256, source.byte_count), ())
            if len(paths) != 1:
                raise ImmutableWriteError(
                    "Snapshot received source does not bind one exact raw payload."
                )
            referenced_payload_paths.add(paths[0])
        if referenced_payload_paths != set(received):
            raise ImmutableWriteError(
                "Snapshot raw payloads are not all bound by received source manifests."
            )

        expected_partitions = {
            partition.path: (partition.sha256, partition.byte_count)
            for partition in snapshot.partitions
        }
        if {
            path: self._payload_fingerprint(payload) for path, payload in selected.items()
        } != expected_partitions:
            raise ImmutableWriteError(
                "Snapshot selected payloads do not match its exact partitions."
            )
        if not set(selected).issubset(received):
            raise ImmutableWriteError("Snapshot selected payload was not received in this run.")

        for source, partition in zip(complete_sources, snapshot.partitions, strict=True):
            selected_payload = selected.get(partition.path)
            if selected_payload is None or (
                source.content_sha256,
                source.byte_count,
            ) != self._payload_fingerprint(selected_payload):
                raise ImmutableWriteError(
                    "Snapshot partition is not cryptographically bound to its source."
                )
            if (
                source.record_count != partition.record_count
                or source.source_schema_version != partition.schema_version
                or source.coverage_start is None
                or source.coverage_end is None
                or source.coverage_start.astimezone(UTC) != partition.min_event_time
                or source.coverage_end.astimezone(UTC) != partition.max_event_time
                or source.retrieval_time.astimezone(UTC) != partition.min_availability_time
                or source.retrieval_time.astimezone(UTC) != partition.max_availability_time
            ):
                raise ImmutableWriteError(
                    "Snapshot partition metadata is inconsistent with its source manifest."
                )

    @staticmethod
    def _reconcile_run_quality(
        snapshot: SnapshotManifest,
        requests: tuple[YFinanceRequestManifest, ...],
        complete_sources: tuple[SourceManifest, ...],
        run: RunManifest,
        quality: QualityManifest,
    ) -> None:
        """Cross-reconcile the terminal run, quality evidence, and snapshot."""
        if (
            run.status != "COMPLETE"
            or run.run_id != snapshot.run_id
            or run.output_snapshot_id != snapshot.snapshot_id
            or run.input_source_manifest_ids != snapshot.source_manifest_ids
            or run.code_identity != snapshot.code_identity
            or run.configuration_fingerprint != snapshot.configuration_fingerprint
            or run.data_cutoff_at != snapshot.data_cutoff_at
            or run.decision_eligible_at != snapshot.decision_eligible_at
            or run.completed_at != snapshot.created_at
            or run.created_at != snapshot.created_at
            or run.validation_summary.expected_instrument_count != len(requests)
            or run.validation_summary.complete_source_manifest_count != len(complete_sources)
        ):
            raise ImmutableWriteError("Snapshot run prerequisite is inconsistent.")
        if (
            quality.run_id != snapshot.run_id
            or quality.snapshot_id != snapshot.snapshot_id
            or quality.quality_manifest_id != snapshot.quality_manifest_id
            or quality.final_state != snapshot.quality_state
            or quality.data_cutoff_at != snapshot.data_cutoff_at
            or quality.evaluated_at != snapshot.created_at
        ):
            raise ImmutableWriteError("Snapshot quality prerequisite is inconsistent.")
        if any(result.status == "FAIL" for result in quality.rule_results):
            raise ImmutableWriteError("Snapshot quality FAIL cannot be downgraded.")

        symbols = tuple(request.symbol for request in requests)
        sessions = quality.scope.session_dates
        if quality.scope.instruments != symbols or not sessions:
            raise ImmutableWriteError("Snapshot quality instruments do not match its requests.")
        request_windows = {(request.start, request.end) for request in requests}
        if (
            len(request_windows) != 1
            or any(request.start != sessions[0] for request in requests)
            or any(not request.start <= sessions[-1] < request.end for request in requests)
            or snapshot.data_cutoff_at.date() != sessions[-1]
        ):
            raise ImmutableWriteError(
                "Snapshot quality sessions do not match its request window and cutoff."
            )

        session_count = len(sessions)
        expected_records = len(requests) * session_count
        observed_records = sum(partition.record_count for partition in snapshot.partitions)
        if (
            quality.expected_record_count != expected_records
            or quality.observed_record_count != observed_records
            or expected_records != observed_records
            or any(partition.record_count != session_count for partition in snapshot.partitions)
            or any(source.record_count != session_count for source in complete_sources)
            or any(
                partition.min_event_time.date() != sessions[0]
                or partition.max_event_time.date() != sessions[-1]
                or partition.max_event_time != snapshot.data_cutoff_at
                for partition in snapshot.partitions
            )
        ):
            raise ImmutableWriteError(
                "Snapshot quality record, session, source, and partition counts do not reconcile."
            )
        symbol_set = set(symbols)
        session_set = set(sessions)
        if any(item.count > observed_records for item in quality.flag_counts) or any(
            result.affected_count > observed_records
            or not set(result.details.affected_symbols).issubset(symbol_set)
            or not set(result.details.affected_session_dates).issubset(session_set)
            for result in quality.rule_results
        ):
            raise ImmutableWriteError("Snapshot quality detail counts or scope are inconsistent.")

    def _verified_snapshot_prerequisites(
        self,
        validated: SnapshotManifest,
        *,
        request_manifests: tuple[PublishedManifest, ...],
        source_manifests: tuple[PublishedManifest, ...],
        run_manifest: PublishedManifest,
        quality_manifest: PublishedManifest,
    ) -> tuple[tuple[SourceManifest, ...], tuple[SourceManifest, ...]]:
        """Verify the exact prerequisite graph while its files remain handle-bound."""
        request_items = self._verified_publications(
            request_manifests,
            kind=ManifestKind.REQUEST,
            label="request",
        )
        source_items = self._verified_publications(
            source_manifests,
            kind=ManifestKind.SOURCE,
            label="source",
        )
        verified_run, run_model = self._verified_model(run_manifest)
        verified_quality, quality_model = self._verified_model(quality_manifest)
        if verified_run.kind != ManifestKind.RUN or type(run_model) is not RunManifest:
            raise ImmutableWriteError("Snapshot run manifest kind is invalid.")
        if (
            verified_quality.kind != ManifestKind.QUALITY
            or type(quality_model) is not QualityManifest
        ):
            raise ImmutableWriteError("Snapshot quality manifest kind is invalid.")

        requests = tuple(
            cast(YFinanceRequestManifest, model) for _publication, model in request_items
        )
        sources = tuple(cast(SourceManifest, model) for _publication, model in source_items)
        if any(type(model) is not YFinanceRequestManifest for model in requests):
            raise ImmutableWriteError("Snapshot request manifest content is invalid.")
        if any(type(model) is not SourceManifest for model in sources):
            raise ImmutableWriteError("Snapshot source manifest content is invalid.")
        complete_sources = self._reconcile_request_source_graph(
            validated,
            requests,
            sources,
        )
        self._reconcile_run_quality(
            validated,
            requests,
            complete_sources,
            run_model,
            quality_model,
        )
        return sources, complete_sources

    def publish_snapshot_last(
        self,
        snapshot: SnapshotManifest,
        *,
        request_manifests: Sequence[PublishedManifest],
        source_manifests: Sequence[PublishedManifest],
        run_manifest: PublishedManifest,
        quality_manifest: PublishedManifest,
        received_payloads: Sequence[StoredPayload],
        selected_partitions: Sequence[StoredPayload],
        raw_store: ImmutablePayloadStore,
    ) -> PublishedManifest:
        """Publish COMPLETE only after its entire immutable evidence graph closes."""
        validated = cast(SnapshotManifest, _revalidate_manifest(snapshot))
        if validated.publication_status != "COMPLETE":
            raise ImmutableWriteError("Publish-last requires a complete snapshot manifest.")
        if (
            type(raw_store) is not ImmutablePayloadStore
            or raw_store.governed_root != self._root
            or raw_store.base_path != self._base_path.parent / "responses"
        ):
            raise ImmutableWriteError("Snapshot raw response store identity is invalid.")

        frozen_requests = _freeze_published_manifests(
            request_manifests,
            label="request",
        )
        frozen_sources = _freeze_published_manifests(
            source_manifests,
            label="source",
        )
        frozen_run = _validated_published_manifest_identity(run_manifest, label="run")
        frozen_quality = _validated_published_manifest_identity(
            quality_manifest,
            label="quality",
        )
        frozen_received = _freeze_stored_payloads(
            received_payloads,
            label="received",
        )
        frozen_selected = _freeze_stored_payloads(
            selected_partitions,
            label="selected",
        )

        try:
            ensure_governed_directory(self._base_path / ManifestKind.SNAPSHOT, self._root)
        except (GovernedFileError, OSError, PathContainmentError) as exc:
            raise ImmutableWriteError(
                "Snapshot publication namespace could not be prepared safely."
            ) from exc

        published: PublishedManifest | None = None
        transaction: _GovernedCreatedFileTransaction | None = None
        try:
            # Two independent evidence-handle sets are required. Namespace
            # membership linearizes when the inner validation guards revalidate
            # and close. The outer set then retains every file present at that
            # point as a mutation/replacement barrier through COMPLETE commit;
            # later namespace additions belong to a later inventory state.
            with (
                hold_governed_directory_inventory(
                    self._base_path,
                    self._root,
                    recursive=True,
                    skip_root_directory_names=(ManifestKind.SNAPSHOT,),
                    hold_regular_files=True,
                    revalidate_on_exit=False,
                ) as retained_manifest_entries,
                hold_governed_directory_inventory(
                    raw_store.base_path,
                    self._root,
                    recursive=True,
                    hold_regular_files=True,
                    revalidate_on_exit=False,
                ) as retained_raw_entries,
            ):
                retained_manifest_identities = self._inventory_entry_identities(
                    retained_manifest_entries
                )
                retained_raw_identities = self._inventory_entry_identities(retained_raw_entries)
                supplied_manifests = (
                    *frozen_requests,
                    *frozen_sources,
                    frozen_run,
                    frozen_quality,
                )
                supplied_payloads = (*frozen_received, *frozen_selected)
                if not {item.path for item in supplied_manifests}.issubset(
                    retained_manifest_identities
                ):
                    raise ImmutableWriteError(
                        "Snapshot prerequisite was not present in the outer retained inventory."
                    )
                if not {item.path for item in supplied_payloads}.issubset(retained_raw_identities):
                    raise ImmutableWriteError(
                        "Snapshot raw payload was not present in the outer retained inventory."
                    )

                with (
                    hold_governed_directory_inventory(
                        self._base_path,
                        self._root,
                        recursive=True,
                        skip_root_directory_names=(ManifestKind.SNAPSHOT,),
                        hold_regular_files=True,
                    ) as validated_manifest_entries,
                    raw_store.hold_inventory_with_entries() as (
                        inventory,
                        validated_raw_entries,
                    ),
                ):
                    if retained_manifest_identities != self._inventory_entry_identities(
                        validated_manifest_entries
                    ):
                        raise ImmutableWriteError(
                            "Snapshot manifest inventory changed before validation."
                        )
                    if retained_raw_identities != self._inventory_entry_identities(
                        validated_raw_entries
                    ):
                        raise ImmutableWriteError(
                            "Snapshot raw inventory changed before validation."
                        )
                    sources, complete_sources = self._verified_snapshot_prerequisites(
                        validated,
                        request_manifests=frozen_requests,
                        source_manifests=frozen_sources,
                        run_manifest=frozen_run,
                        quality_manifest=frozen_quality,
                    )
                    received = self._verified_payloads(
                        raw_store,
                        frozen_received,
                        label="received",
                    )
                    selected = self._verified_payloads(
                        raw_store,
                        frozen_selected,
                        label="selected",
                    )
                    self._reconcile_raw_evidence(
                        validated,
                        sources,
                        complete_sources,
                        received,
                        selected,
                        inventory,
                    )
                    published, transaction = self._stage_publication(validated)
                    if published.kind != ManifestKind.SNAPSHOT:
                        raise ImmutableWriteError(
                            "Snapshot publication returned an invalid manifest kind."
                        )
                    if published.created is not True or transaction is None:
                        raise ImmutableWriteError(
                            "Publish-last requires a newly created snapshot identity."
                        )

                # Both inner validation guards have revalidated and released
                # successfully. The outer guards still retain every exact
                # referenced evidence path, file, directory, and ancestor through
                # commit.
                if transaction is not None:
                    transaction.commit()
        except BaseException as failure:
            if transaction is not None and transaction.committed:
                # The native snapshot close is the irrevocable publication point.
                if published is None:
                    raise ImmutableWriteError(
                        "Committed snapshot publication lost its identity."
                    ) from failure
                if isinstance(failure, GovernedHandleReleaseError):
                    # Outer guards are retention-only. Their typed release report
                    # cannot invalidate already-linearized evidence and cannot be
                    # rolled back by pathname without risking a reader or replacement.
                    return published
                raise
            if transaction is not None:
                try:
                    transaction.rollback()
                except BaseException as rollback_failure:
                    if not isinstance(failure, Exception):
                        failure.add_note("The uncommitted COMPLETE snapshot rollback also failed.")
                    elif not isinstance(rollback_failure, Exception):
                        rollback_failure.add_note("An earlier terminal snapshot guard also failed.")
                        raise rollback_failure from None
                    else:
                        failure.add_note(str(rollback_failure))
            if isinstance(failure, (GovernedFileError, OSError, PathContainmentError)):
                raise ImmutableWriteError(
                    "Snapshot prerequisite publication guard failed safely."
                ) from failure
            raise

        if published is None:
            raise ImmutableWriteError("Snapshot publication did not return an identity.")
        return published
