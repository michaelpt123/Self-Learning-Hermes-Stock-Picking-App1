"""Gold run manifest binding a Phase 4 run to its silver input, policy, and outputs."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path, PurePosixPath
from typing import Annotated, Final, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, ValidationError, model_validator
from pydantic_core import PydanticSerializationError

from mrie.errors import GovernedFileError, MrieError, PathContainmentError
from mrie.paths import safe_read_bytes
from mrie.sources.manifests import Identifier, Sha256, UtcDateTime

GOLD_RUN_MANIFEST_VERSION: Final[str] = "mrie.gold_run_manifest.v1"
MANIFEST_DIRECTORY_NAME: Final[str] = "manifests"
GOLD_MANIFEST_NAME: Final[str] = "gold.json"
RUN_MANIFEST_NAME: Final[str] = "run.json"
ARTIFACT_KINDS: Final[tuple[str, ...]] = ("measures", "ranks", "states", "episodes", "handoffs")


class GoldManifestError(MrieError):
    """Raised when a gold run manifest cannot be built, read, or trusted."""


def _project_relative_gold_path(value: str) -> str:
    if (
        not value
        or value != value.strip()
        or "\\" in value
        or ":" in value
        or any(character.isspace() or ord(character) < 32 for character in value)
    ):
        raise ValueError("gold artifact path is not canonical")
    path = PurePosixPath(value)
    if (
        path.is_absolute()
        or path.as_posix() != value
        or any(part in {"", ".", ".."} for part in path.parts)
    ):
        raise ValueError("gold artifact path is not project-relative")
    if len(path.parts) < 4 or path.parts[:2] != ("data", "gold"):
        raise ValueError("gold artifact must be beneath data/gold/<run>")
    return path.as_posix()


ProjectRelativeGoldPath = Annotated[str, AfterValidator(_project_relative_gold_path)]


class _FrozenGoldModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, strict=True)


class GoldArtifact(_FrozenGoldModel):
    """One immutable output file of a gold run."""

    kind: Literal["measures", "ranks", "states", "episodes", "handoffs"]
    path: ProjectRelativeGoldPath
    sha256: Sha256
    byte_count: int = Field(ge=1)
    record_count: int = Field(ge=0)
    format: Literal["parquet", "json"]


class GoldRunManifest(_FrozenGoldModel):
    """Typed gold run manifest (Blueprint section 24 atomic provenance set)."""

    schema_version: Literal["mrie.gold_run_manifest.v1"] = "mrie.gold_run_manifest.v1"
    contract_version: Literal["mrie.contracts.v1"] = "mrie.contracts.v1"
    run_id: Identifier
    experiment_id: Identifier
    policy_id: Identifier
    policy_sha256: Sha256
    silver_snapshot_id: Identifier
    silver_manifest_sha256: Sha256
    raw_snapshot_id: Identifier
    raw_snapshot_manifest_sha256: Sha256
    code_identity: str = Field(min_length=1, max_length=255)
    configuration_fingerprint: str = Field(min_length=1, max_length=255)
    dependency_lock_sha256: Sha256
    command_identity: str = Field(min_length=1, max_length=512)
    data_cutoff_at: UtcDateTime
    decision_eligible_at: UtcDateTime
    admission_labels: tuple[str, ...] = Field(min_length=1)
    claim_ceiling: Literal["INFERRED"] = "INFERRED"
    availability_basis: Literal["REVISED_HISTORY_SIMULATION"] = "REVISED_HISTORY_SIMULATION"
    session_count: int = Field(ge=1)
    first_evaluable_session_index: int = Field(ge=0)
    evaluable_session_count: int = Field(ge=0)
    episode_count: int = Field(ge=0)
    handoff_count: int = Field(ge=0)
    artifacts: tuple[GoldArtifact, ...] = Field(min_length=1)
    started_at: UtcDateTime
    created_at: UtcDateTime

    @model_validator(mode="after")
    def validate_manifest(self) -> GoldRunManifest:
        kinds = [artifact.kind for artifact in self.artifacts]
        if sorted(kinds) != sorted(ARTIFACT_KINDS):
            raise ValueError("gold run must publish exactly one artifact of every kind")
        paths = [artifact.path for artifact in self.artifacts]
        if len(paths) != len(set(paths)):
            raise ValueError("gold artifact paths must be unique")
        if self.created_at < self.started_at:
            raise ValueError("gold run creation precedes its start")
        if self.decision_eligible_at < self.data_cutoff_at:
            raise ValueError("gold decision eligibility precedes its data cutoff")
        if self.evaluable_session_count > self.session_count:
            raise ValueError("gold evaluable sessions exceed the session count")
        return self


def canonical_gold_manifest_bytes(manifest: GoldRunManifest) -> bytes:
    """Return deterministic UTF-8 JSON after strict revalidation."""
    try:
        validated = GoldRunManifest.model_validate(
            manifest.model_dump(mode="python", by_alias=True, warnings="error"), strict=True
        )
        payload = validated.model_dump(mode="json", by_alias=True, warnings="error")
        return json.dumps(
            payload, allow_nan=False, ensure_ascii=False, separators=(",", ":"), sort_keys=True
        ).encode("utf-8")
    except (
        AttributeError,
        PydanticSerializationError,
        TypeError,
        ValidationError,
        ValueError,
    ) as exc:
        raise GoldManifestError("Gold run manifest could not be canonicalized.") from exc


def parse_gold_manifest(payload: bytes) -> GoldRunManifest:
    """Parse canonical gold manifest bytes and require byte-exact canonical form."""
    try:
        parsed = GoldRunManifest.model_validate_json(payload, strict=False)
    except (ValidationError, ValueError) as exc:
        raise GoldManifestError("Gold run manifest content is invalid.") from exc
    if canonical_gold_manifest_bytes(parsed) != payload:
        raise GoldManifestError("Gold run manifest content is not canonical.")
    return parsed


def load_gold_manifest(path: Path, root: Path) -> tuple[GoldRunManifest, str]:
    """Read one governed gold run manifest and return it with its SHA-256."""
    try:
        payload = safe_read_bytes(path, root)
    except (GovernedFileError, OSError, PathContainmentError) as exc:
        raise GoldManifestError("Gold run manifest could not be read safely.") from exc
    return parse_gold_manifest(payload), hashlib.sha256(payload).hexdigest().upper()
