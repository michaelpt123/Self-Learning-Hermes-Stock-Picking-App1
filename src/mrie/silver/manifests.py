"""Parallel silver manifest type bound to an admitted raw snapshot (ADR 0011 Decision 6b)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path, PurePosixPath
from typing import Annotated, Final, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, ValidationError, model_validator
from pydantic_core import PydanticSerializationError

from mrie.errors import GovernedFileError, PathContainmentError, SilverEvidenceError
from mrie.paths import safe_read_bytes
from mrie.sources.manifests import Identifier, Sha256, UtcDateTime

OBSERVATION_SCHEMA_VERSION: Final[str] = "mrie.observation.v1"
SILVER_TRANSFORMATION_VERSION: Final[str] = "mrie.silver.yfinance.v1"
SILVER_SNAPSHOT_MANIFEST_VERSION: Final[str] = "mrie.silver_snapshot_manifest.v1"
ADMISSION_LABELS: Final[tuple[str, ...]] = (
    "UNSEALED_HISTORICAL_EVIDENCE",
    "LATEST_REVISED_HISTORY",
    "AVAILABILITY_INFERRED",
    "REVISION_UNKNOWN",
    "LICENSING_UNKNOWN",
    "CAPITAL_GAINS_DATA_INSUFFICIENT",
    "PUBLICATION_NOT_PROVEN_LINEARIZABLE",
)
"""ADR 0011 Decision 2 labels carried on every silver record and manifest."""

MANIFEST_DIRECTORY_NAME: Final[str] = "manifests"
SNAPSHOT_MANIFEST_NAME: Final[str] = "snapshot.json"
QUALITY_MANIFEST_NAME: Final[str] = "quality.json"
RUN_MANIFEST_NAME: Final[str] = "run.json"
OBSERVATIONS_PARTITION_NAME: Final[str] = "observations.parquet"


def _project_relative_silver_path(value: str) -> str:
    if (
        not value
        or value != value.strip()
        or "\\" in value
        or ":" in value
        or "?" in value
        or "#" in value
        or any(character.isspace() or ord(character) < 32 for character in value)
    ):
        raise ValueError("silver partition path is not canonical")
    path = PurePosixPath(value)
    if (
        path.is_absolute()
        or path.as_posix() != value
        or any(part in {"", ".", ".."} for part in path.parts)
    ):
        raise ValueError("silver partition path is not project-relative")
    if len(path.parts) < 4 or path.parts[:2] != ("data", "silver"):
        raise ValueError("silver partition must be beneath data/silver/<snapshot>")
    return path.as_posix()


ProjectRelativeSilverPath = Annotated[str, AfterValidator(_project_relative_silver_path)]


class _FrozenSilverModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        populate_by_name=True,
        strict=True,
    )


class SilverPartition(_FrozenSilverModel):
    """One immutable Parquet partition of ``mrie.observation.v1`` records."""

    path: ProjectRelativeSilverPath
    sha256: Sha256
    byte_count: int = Field(ge=1)
    record_count: int = Field(ge=1)
    schema_version: Literal["mrie.observation.v1"] = "mrie.observation.v1"
    min_event_time: UtcDateTime
    max_event_time: UtcDateTime
    min_availability_time: UtcDateTime
    max_availability_time: UtcDateTime

    @model_validator(mode="after")
    def validate_partition_times(self) -> SilverPartition:
        if self.max_event_time < self.min_event_time:
            raise ValueError("partition event-time range is reversed")
        if self.max_availability_time < self.min_availability_time:
            raise ValueError("partition availability-time range is reversed")
        if self.max_availability_time < self.max_event_time:
            raise ValueError("partition availability precedes its latest event")
        return self


class SilverSnapshotManifest(_FrozenSilverModel):
    """Typed silver snapshot manifest, parallel to ``mrie.snapshot_manifest.v1``."""

    schema_version: Literal["mrie.silver_snapshot_manifest.v1"] = "mrie.silver_snapshot_manifest.v1"
    contract_version: Literal["mrie.contracts.v1"] = "mrie.contracts.v1"
    quality_rule_version: Literal["mrie.quality.v1"] = "mrie.quality.v1"
    snapshot_id: Identifier
    parent_snapshot_id: Identifier
    parent_snapshot_manifest_sha256: Sha256
    run_id: Identifier
    code_identity: str = Field(min_length=1, max_length=255)
    configuration_fingerprint: str = Field(min_length=1, max_length=255)
    transformation_version: Literal["mrie.silver.yfinance.v1"] = "mrie.silver.yfinance.v1"
    admission_labels: tuple[str, ...]
    data_cutoff_at: UtcDateTime
    decision_eligible_at: UtcDateTime
    universe_version_id: Identifier
    source_manifest_ids: tuple[Identifier, ...] = Field(min_length=1)
    partitions: tuple[SilverPartition, ...] = Field(min_length=1)
    quality_manifest_id: Identifier
    quality_state: Literal["PASS", "WARN", "DATA_INSUFFICIENT"]
    publication_status: Literal["COMPLETE"] = "COMPLETE"
    created_at: UtcDateTime

    @model_validator(mode="after")
    def validate_snapshot(self) -> SilverSnapshotManifest:
        if self.parent_snapshot_id == self.snapshot_id:
            raise ValueError("silver snapshot cannot be its own parent")
        if self.admission_labels != ADMISSION_LABELS:
            raise ValueError("silver snapshot must carry every ADR 0011 admission label")
        if self.decision_eligible_at < self.data_cutoff_at:
            raise ValueError("silver decision eligibility precedes its data cutoff")
        if self.created_at < self.decision_eligible_at:
            raise ValueError("silver snapshot creation precedes decision eligibility")
        if len(self.source_manifest_ids) != len(set(self.source_manifest_ids)):
            raise ValueError("silver source manifest identifiers must be unique")
        paths = [partition.path for partition in self.partitions]
        if len(paths) != len(set(paths)):
            raise ValueError("silver partition paths must be unique")
        return self


def canonical_silver_manifest_bytes(manifest: SilverSnapshotManifest) -> bytes:
    """Return deterministic UTF-8 JSON after strict revalidation."""
    try:
        validated = SilverSnapshotManifest.model_validate(
            manifest.model_dump(mode="python", by_alias=True, warnings="error"), strict=True
        )
        payload = validated.model_dump(mode="json", by_alias=True, warnings="error")
        return json.dumps(
            payload,
            allow_nan=False,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
    except (
        AttributeError,
        PydanticSerializationError,
        TypeError,
        ValidationError,
        ValueError,
    ) as exc:
        raise SilverEvidenceError("Silver snapshot manifest could not be canonicalized.") from exc


def parse_silver_snapshot_manifest(payload: bytes) -> SilverSnapshotManifest:
    """Parse canonical silver snapshot manifest bytes and require byte-exact canonical form."""
    try:
        parsed = SilverSnapshotManifest.model_validate_json(payload, strict=False)
    except (ValidationError, ValueError) as exc:
        raise SilverEvidenceError("Silver snapshot manifest content is invalid.") from exc
    if canonical_silver_manifest_bytes(parsed) != payload:
        raise SilverEvidenceError("Silver snapshot manifest content is not canonical.")
    return parsed


def load_silver_snapshot_manifest(path: Path, root: Path) -> tuple[SilverSnapshotManifest, str]:
    """Read one governed silver snapshot manifest and return it with its SHA-256."""
    try:
        payload = safe_read_bytes(path, root)
    except (GovernedFileError, OSError, PathContainmentError) as exc:
        raise SilverEvidenceError("Silver snapshot manifest could not be read safely.") from exc
    manifest = parse_silver_snapshot_manifest(payload)
    return manifest, hashlib.sha256(payload).hexdigest().upper()
