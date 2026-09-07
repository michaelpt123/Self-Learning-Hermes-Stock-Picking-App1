"""Create-once publication and verification of one Phase 4 gold run."""

from __future__ import annotations

import hashlib
import json
import os
from collections.abc import Callable
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import pyarrow as pa  # type: ignore[import-untyped]
import pyarrow.parquet as pq  # type: ignore[import-untyped]

from mrie.errors import GovernedFileError, MrieError, PathContainmentError
from mrie.gold.compute import BaselineTables, compute_baseline
from mrie.gold.inputs import load_gold_inputs
from mrie.gold.manifests import (
    GOLD_MANIFEST_NAME,
    MANIFEST_DIRECTORY_NAME,
    RUN_MANIFEST_NAME,
    GoldArtifact,
    GoldManifestError,
    GoldRunManifest,
    canonical_gold_manifest_bytes,
    load_gold_manifest,
)
from mrie.gold.policy import PHASE4_POLICY_V1_SHA256, load_phase4_policy
from mrie.paths import (
    ensure_governed_directory,
    resolve_project_path,
    safe_read_bytes,
    safe_write_new_bytes,
    validate_project_root,
)
from mrie.settings import Settings
from mrie.sources.manifests import RunManifest, RunValidationSummary, canonical_manifest_bytes

COMMAND_PREFIX: Final[str] = "mrie gold build"


class GoldPublicationError(MrieError):
    """Raised when a gold run cannot be published create-once."""


@dataclass(frozen=True, slots=True)
class GoldBuildResult:
    """Identities of one published gold run."""

    run_id: str
    directory: Path
    silver_snapshot_id: str
    policy_id: str
    policy_sha256: str
    session_count: int
    evaluable_session_count: int
    episode_count: int
    handoff_count: int
    manifest_path: Path
    manifest_sha256: str
    artifact_sha256: dict[str, str]


@dataclass(frozen=True, slots=True)
class GoldVerification:
    """Outcome of re-hashing one gold run against its manifest."""

    run_id: str
    status: str
    artifact_count: int
    findings: tuple[str, ...]

    def as_dict(self) -> dict[str, object]:
        """Return stable JSON-compatible fields."""
        payload = asdict(self)
        payload["findings"] = list(self.findings)
        return payload


def _timestamp() -> pa.DataType:
    return pa.timestamp("us", tz="UTC")


def measures_schema() -> pa.Schema:
    """Arrow schema of the long measures table."""
    return pa.schema(
        [
            pa.field("session_index", pa.int32(), nullable=False),
            pa.field("session_date", pa.date32(), nullable=False),
            pa.field("symbol", pa.string(), nullable=False),
            pa.field("measure", pa.string(), nullable=False),
            pa.field("lookback", pa.int32(), nullable=True),
            pa.field("value", pa.float64(), nullable=True),
            pa.field("status", pa.string(), nullable=False),
            pa.field("sub_score", pa.string(), nullable=False),
            pa.field("evidence_category", pa.string(), nullable=False),
            pa.field("formula_id", pa.string(), nullable=False),
            pa.field("input_field", pa.string(), nullable=False),
            pa.field("price_basis", pa.string(), nullable=True),
            pa.field("history_basis", pa.string(), nullable=False),
            pa.field("availability_basis", pa.string(), nullable=False),
            pa.field("claim_label", pa.string(), nullable=False),
            pa.field("admission_labels", pa.list_(pa.string()), nullable=False),
            pa.field("lag_sessions", pa.int32(), nullable=False),
            pa.field("policy_version", pa.string(), nullable=False),
        ]
    )


def ranks_schema() -> pa.Schema:
    """Arrow schema of the per-session ranks table."""
    return pa.schema(
        [
            pa.field("session_index", pa.int32(), nullable=False),
            pa.field("session_date", pa.date32(), nullable=False),
            pa.field("symbol", pa.string(), nullable=False),
            pa.field("composite", pa.float64(), nullable=True),
            pa.field("composite_cross_sectional_sd", pa.float64(), nullable=True),
            pa.field("rank", pa.int32(), nullable=True),
            pa.field("status", pa.string(), nullable=False),
            pa.field("tie_break", pa.string(), nullable=False),
            pa.field("availability_basis", pa.string(), nullable=False),
            pa.field("claim_label", pa.string(), nullable=False),
            pa.field("admission_labels", pa.list_(pa.string()), nullable=False),
            pa.field("policy_version", pa.string(), nullable=False),
        ]
    )


def states_schema() -> pa.Schema:
    """Arrow schema of the per-session leadership states table."""
    return pa.schema(
        [
            pa.field("session_index", pa.int32(), nullable=False),
            pa.field("session_date", pa.date32(), nullable=False),
            pa.field("decision_time", _timestamp(), nullable=False),
            pa.field("symbol", pa.string(), nullable=False),
            pa.field("rank", pa.int32(), nullable=True),
            pa.field("composite", pa.float64(), nullable=True),
            pa.field("entry_condition", pa.bool_(), nullable=True),
            pa.field("exit_condition", pa.bool_(), nullable=True),
            pa.field("underlying_state", pa.string(), nullable=False),
            pa.field("reported_state", pa.string(), nullable=False),
            pa.field("run_length", pa.int32(), nullable=False),
            pa.field("first_observed_session_date", pa.date32(), nullable=True),
            pa.field("confirmed_session_date", pa.date32(), nullable=True),
            pa.field("episode_id", pa.string(), nullable=True),
            pa.field("availability_basis", pa.string(), nullable=False),
            pa.field("claim_label", pa.string(), nullable=False),
            pa.field("admission_labels", pa.list_(pa.string()), nullable=False),
            pa.field("policy_version", pa.string(), nullable=False),
        ]
    )


def serialize_table(rows: list[dict[str, object]], schema: pa.Schema) -> bytes:
    """Serialize rows to Parquet bytes with a fixed schema (deterministic for fixed inputs)."""
    table = pa.Table.from_pylist(rows, schema=schema)
    sink = pa.BufferOutputStream()
    pq.write_table(table, sink, compression="zstd", write_statistics=True)
    return bytes(sink.getvalue().to_pybytes())


def read_table(payload: bytes) -> pa.Table:
    """Read Parquet bytes back into a table."""
    return pq.read_table(pa.BufferReader(payload))


def serialize_json(rows: list[dict[str, object]]) -> bytes:
    """Serialize JSON artifacts deterministically."""
    return json.dumps(rows, allow_nan=False, ensure_ascii=False, indent=2, sort_keys=True).encode(
        "utf-8"
    )


def _write_once(path: Path, payload: bytes, root: Path) -> str:
    try:
        safe_write_new_bytes(path, payload, root)
    except (GovernedFileError, OSError, PathContainmentError) as exc:
        raise GoldPublicationError(f"Cannot create gold artifact {path.name}.") from exc
    return hashlib.sha256(payload).hexdigest().upper()


def _artifact_payloads(tables: BaselineTables) -> dict[str, tuple[bytes, int, str]]:
    return {
        "measures": (
            serialize_table(tables.measures, measures_schema()),
            len(tables.measures),
            "parquet",
        ),
        "ranks": (serialize_table(tables.ranks, ranks_schema()), len(tables.ranks), "parquet"),
        "states": (serialize_table(tables.states, states_schema()), len(tables.states), "parquet"),
        "episodes": (serialize_json(tables.episodes), len(tables.episodes), "json"),
        "handoffs": (serialize_json(tables.handoffs), len(tables.handoffs), "json"),
    }


def build_gold_run(
    settings: Settings,
    silver_snapshot_id: str,
    *,
    code_identity: str,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
    policy_sha256: str | None = PHASE4_POLICY_V1_SHA256,
) -> GoldBuildResult:
    """Compute the frozen baseline from one verified silver snapshot and publish it once."""
    if not code_identity or len(code_identity) > 255:
        raise GoldPublicationError("Gold code identity is invalid.")
    try:
        root = validate_project_root(settings.project.authorized_root)
        gold_root = resolve_project_path(settings.paths.gold, root)
    except MrieError as exc:
        raise GoldPublicationError("The governed gold path is unavailable.") from exc
    policy, policy_digest = load_phase4_policy(root, expected_sha256=policy_sha256)
    inputs = load_gold_inputs(root, settings.paths.silver, silver_snapshot_id, policy)
    started_at = clock().astimezone(UTC)
    run_id = f"gold-{policy.policy.experiment_id}-{started_at:%Y%m%dt%H%M%S}z"
    directory = gold_root / run_id
    if os.path.lexists(directory):
        raise GoldPublicationError(f"Gold run {run_id} already exists.")
    tables = compute_baseline(inputs, policy)
    payloads = _artifact_payloads(tables)
    try:
        lock_sha256 = (
            hashlib.sha256(safe_read_bytes(root / "requirements.lock", root)).hexdigest().upper()
        )
    except (GovernedFileError, OSError, PathContainmentError) as exc:
        raise GoldPublicationError("The dependency lock could not be read safely.") from exc
    try:
        ensure_governed_directory(directory / MANIFEST_DIRECTORY_NAME, root)
    except (GovernedFileError, OSError, PathContainmentError) as exc:
        raise GoldPublicationError("Cannot create the gold run directory.") from exc

    artifacts: list[GoldArtifact] = []
    digests: dict[str, str] = {}
    for kind, (payload, record_count, fmt) in payloads.items():
        path = directory / f"{kind}.{fmt}"
        digest = _write_once(path, payload, root)
        digests[kind] = digest
        artifacts.append(
            GoldArtifact(
                kind=kind,  # type: ignore[arg-type]
                path=path.relative_to(root).as_posix(),
                sha256=digest,
                byte_count=len(payload),
                record_count=record_count,
                format=fmt,  # type: ignore[arg-type]
            )
        )
    completed_at = max(clock().astimezone(UTC), started_at)
    silver = inputs.silver_manifest
    run_manifest = RunManifest(
        run_id=run_id,
        experiment_id=policy.policy.experiment_id,
        started_at=started_at,
        completed_at=completed_at,
        data_cutoff_at=silver.data_cutoff_at,
        decision_eligible_at=silver.decision_eligible_at,
        code_identity=code_identity,
        configuration_fingerprint=settings.fingerprint(),
        dependency_lock_sha256=lock_sha256,
        warehouse_schema_version=1,
        command_identity=f"{COMMAND_PREFIX} --silver {silver_snapshot_id}",
        input_source_manifest_ids=silver.source_manifest_ids,
        output_snapshot_id=run_id,
        status="COMPLETE",
        validation_summary=RunValidationSummary(
            expected_instrument_count=len(silver.source_manifest_ids),
            complete_source_manifest_count=len(silver.source_manifest_ids),
            partial_source_manifest_count=0,
            failed_source_manifest_count=0,
            invalid_source_manifest_count=0,
            warning_count=len(tables.states),
        ),
        created_at=completed_at,
    )
    _write_once(
        directory / MANIFEST_DIRECTORY_NAME / RUN_MANIFEST_NAME,
        canonical_manifest_bytes(run_manifest),
        root,
    )
    manifest = GoldRunManifest(
        run_id=run_id,
        experiment_id=policy.policy.experiment_id,
        policy_id=policy.policy.id,
        policy_sha256=policy_digest,
        silver_snapshot_id=silver_snapshot_id,
        silver_manifest_sha256=inputs.silver_manifest_sha256,
        raw_snapshot_id=silver.parent_snapshot_id,
        raw_snapshot_manifest_sha256=silver.parent_snapshot_manifest_sha256,
        code_identity=code_identity,
        configuration_fingerprint=settings.fingerprint(),
        dependency_lock_sha256=lock_sha256,
        command_identity=f"{COMMAND_PREFIX} --silver {silver_snapshot_id}",
        data_cutoff_at=silver.data_cutoff_at,
        decision_eligible_at=silver.decision_eligible_at,
        admission_labels=silver.admission_labels,
        session_count=len(inputs.session_dates),
        first_evaluable_session_index=tables.first_evaluable_session_index,
        evaluable_session_count=tables.evaluable_session_count,
        episode_count=len(tables.episodes),
        handoff_count=len(tables.handoffs),
        artifacts=tuple(artifacts),
        started_at=started_at,
        created_at=completed_at,
    )
    manifest_path = directory / MANIFEST_DIRECTORY_NAME / GOLD_MANIFEST_NAME
    manifest_sha256 = _write_once(manifest_path, canonical_gold_manifest_bytes(manifest), root)
    return GoldBuildResult(
        run_id=run_id,
        directory=directory,
        silver_snapshot_id=silver_snapshot_id,
        policy_id=policy.policy.id,
        policy_sha256=policy_digest,
        session_count=len(inputs.session_dates),
        evaluable_session_count=tables.evaluable_session_count,
        episode_count=len(tables.episodes),
        handoff_count=len(tables.handoffs),
        manifest_path=manifest_path,
        manifest_sha256=manifest_sha256,
        artifact_sha256=digests,
    )


def verify_gold_run(root: Path, gold_path: Path, run_id: str) -> GoldVerification:
    """Re-hash every artifact of one gold run against its manifest."""
    try:
        validated_root = validate_project_root(root)
        directory = resolve_project_path(gold_path, validated_root) / run_id
        manifest, _ = load_gold_manifest(
            directory / MANIFEST_DIRECTORY_NAME / GOLD_MANIFEST_NAME, validated_root
        )
    except (MrieError, GoldManifestError) as exc:
        return GoldVerification(run_id, "FAIL", 0, (str(exc),))
    findings: list[str] = []
    if manifest.run_id != run_id:
        findings.append("The gold manifest names a different run.")
    for artifact in manifest.artifacts:
        try:
            path = resolve_project_path(artifact.path, validated_root, require_exists=True)
            payload = safe_read_bytes(path, validated_root)
        except MrieError as exc:
            findings.append(f"Artifact {artifact.path} could not be read safely: {exc}")
            continue
        digest = hashlib.sha256(payload).hexdigest().upper()
        if digest != artifact.sha256 or len(payload) != artifact.byte_count:
            findings.append(f"Artifact {artifact.path} does not match its recorded identity.")
    return GoldVerification(
        run_id, "FAIL" if findings else "PASS", len(manifest.artifacts), tuple(findings)
    )
