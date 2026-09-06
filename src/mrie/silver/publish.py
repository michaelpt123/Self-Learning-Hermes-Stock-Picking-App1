"""Create-once publication and verification of one silver snapshot."""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
from collections.abc import Callable
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from mrie.errors import (
    GovernedFileError,
    MrieError,
    PathContainmentError,
    SilverPublicationError,
)
from mrie.paths import (
    ensure_governed_directory,
    resolve_project_path,
    safe_read_bytes,
    safe_write_new_bytes,
    validate_project_root,
)
from mrie.settings import Settings
from mrie.silver.manifests import (
    ADMISSION_LABELS,
    MANIFEST_DIRECTORY_NAME,
    OBSERVATIONS_PARTITION_NAME,
    QUALITY_MANIFEST_NAME,
    RUN_MANIFEST_NAME,
    SNAPSHOT_MANIFEST_NAME,
    SilverPartition,
    SilverSnapshotManifest,
    canonical_silver_manifest_bytes,
    load_silver_snapshot_manifest,
)
from mrie.silver.normalize import build_observation_table, serialize_observation_table
from mrie.silver.quality import build_silver_quality_manifest
from mrie.silver.reader import load_raw_snapshot
from mrie.sources.manifests import RunManifest, RunValidationSummary, canonical_manifest_bytes

COMMAND_PREFIX: Final[str] = "mrie silver build"
_GIT_EXECUTABLE: Final[str] = r"C:\Program Files\Git\cmd\git.exe"


@dataclass(frozen=True, slots=True)
class SilverBuildResult:
    """Identities of one published silver snapshot."""

    snapshot_id: str
    parent_snapshot_id: str
    run_id: str
    directory: Path
    partition_path: Path
    partition_sha256: str
    record_count: int
    quality_state: str
    snapshot_manifest_path: Path
    snapshot_manifest_sha256: str


@dataclass(frozen=True, slots=True)
class SilverVerification:
    """Outcome of re-hashing one silver snapshot against its manifest."""

    snapshot_id: str
    status: str
    partition_count: int
    record_count: int
    findings: tuple[str, ...]

    def as_dict(self) -> dict[str, object]:
        """Return stable JSON-compatible fields."""
        payload = asdict(self)
        payload["findings"] = list(self.findings)
        return payload


def silver_snapshot_id(raw_snapshot_id: str) -> str:
    """Return the deterministic silver snapshot identity for one raw snapshot."""
    return f"silver-{raw_snapshot_id}"


def code_identity_from_git(root: Path) -> str:
    """Return ``<HEAD sha>`` plus ``-dirty`` when the governed worktree has changes."""
    executable = shutil.which("git") or _GIT_EXECUTABLE

    def run(*arguments: str) -> str:
        try:
            completed = subprocess.run(
                [executable, "-C", str(root), *arguments],
                check=True,
                capture_output=True,
                text=True,
                timeout=30,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise SilverPublicationError("Git code identity is unavailable.") from exc
        return completed.stdout.strip()

    head = run("rev-parse", "HEAD").casefold()
    if len(head) != 40 or any(character not in "0123456789abcdef" for character in head):
        raise SilverPublicationError("Git HEAD identity is invalid.")
    dirty = bool(run("status", "--porcelain=v1", "--untracked-files=all"))
    return f"{head}-dirty" if dirty else head


def _write_once(path: Path, payload: bytes, root: Path) -> str:
    try:
        safe_write_new_bytes(path, payload, root)
    except (GovernedFileError, OSError, PathContainmentError, FileExistsError) as exc:
        raise SilverPublicationError(f"Cannot create silver artifact {path.name}.") from exc
    return hashlib.sha256(payload).hexdigest().upper()


def build_silver_snapshot(
    settings: Settings,
    raw_snapshot_id: str,
    *,
    code_identity: str,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> SilverBuildResult:
    """Normalize one admitted raw snapshot into a create-once silver snapshot."""
    if not code_identity or len(code_identity) > 255:
        raise SilverPublicationError("Silver code identity is invalid.")
    try:
        root = validate_project_root(settings.project.authorized_root)
        silver_root = resolve_project_path(settings.paths.silver, root)
    except MrieError as exc:
        raise SilverPublicationError("The governed silver path is unavailable.") from exc
    started_at = clock().astimezone(UTC)
    evidence = load_raw_snapshot(root, settings.source.raw_path, raw_snapshot_id)
    snapshot_id = silver_snapshot_id(raw_snapshot_id)
    run_id = f"silver-{evidence.manifest.run_id}-{started_at:%Y%m%dt%H%M%S}z"
    directory = silver_root / snapshot_id
    if os.path.lexists(directory):
        raise SilverPublicationError(f"Silver snapshot {snapshot_id} already exists.")

    table, summary = build_observation_table(evidence, run_id=run_id, processing_time=started_at)
    parquet_bytes = serialize_observation_table(table)
    try:
        lock_sha256 = (
            hashlib.sha256(safe_read_bytes(root / "requirements.lock", root)).hexdigest().upper()
        )
    except (GovernedFileError, OSError, PathContainmentError) as exc:
        raise SilverPublicationError("The dependency lock could not be read safely.") from exc

    try:
        ensure_governed_directory(directory / MANIFEST_DIRECTORY_NAME, root)
    except (GovernedFileError, OSError, PathContainmentError) as exc:
        raise SilverPublicationError("Cannot create the silver snapshot directory.") from exc
    partition_path = directory / OBSERVATIONS_PARTITION_NAME
    partition_sha256 = _write_once(partition_path, parquet_bytes, root)
    relative_partition = partition_path.relative_to(root).as_posix()

    completed_at = clock().astimezone(UTC)
    if completed_at < started_at:
        completed_at = started_at
    quality = build_silver_quality_manifest(
        evidence,
        summary,
        run_id=run_id,
        snapshot_id=snapshot_id,
        evaluated_at=completed_at,
    )
    _write_once(
        directory / MANIFEST_DIRECTORY_NAME / QUALITY_MANIFEST_NAME,
        canonical_manifest_bytes(quality),
        root,
    )
    instrument_count = len(evidence.instruments)
    run_manifest = RunManifest(
        run_id=run_id,
        started_at=started_at,
        completed_at=completed_at,
        data_cutoff_at=evidence.manifest.data_cutoff_at,
        decision_eligible_at=evidence.manifest.decision_eligible_at,
        code_identity=code_identity,
        configuration_fingerprint=settings.fingerprint(),
        dependency_lock_sha256=lock_sha256,
        warehouse_schema_version=1,
        command_identity=f"{COMMAND_PREFIX} --snapshot {raw_snapshot_id}",
        input_source_manifest_ids=evidence.manifest.source_manifest_ids,
        output_snapshot_id=snapshot_id,
        status="COMPLETE",
        validation_summary=RunValidationSummary(
            expected_instrument_count=instrument_count,
            complete_source_manifest_count=instrument_count,
            partial_source_manifest_count=0,
            failed_source_manifest_count=0,
            invalid_source_manifest_count=0,
            warning_count=summary.record_count,
        ),
        created_at=completed_at,
    )
    _write_once(
        directory / MANIFEST_DIRECTORY_NAME / RUN_MANIFEST_NAME,
        canonical_manifest_bytes(run_manifest),
        root,
    )
    if quality.final_state == "FAIL":
        raise SilverPublicationError("A failed silver quality state cannot be published.")
    manifest = SilverSnapshotManifest(
        snapshot_id=snapshot_id,
        parent_snapshot_id=raw_snapshot_id,
        parent_snapshot_manifest_sha256=evidence.manifest_sha256,
        run_id=run_id,
        code_identity=code_identity,
        configuration_fingerprint=settings.fingerprint(),
        admission_labels=ADMISSION_LABELS,
        data_cutoff_at=evidence.manifest.data_cutoff_at,
        decision_eligible_at=evidence.manifest.decision_eligible_at,
        universe_version_id=evidence.manifest.universe_version_id,
        source_manifest_ids=evidence.manifest.source_manifest_ids,
        partitions=(
            SilverPartition(
                path=relative_partition,
                sha256=partition_sha256,
                byte_count=len(parquet_bytes),
                record_count=summary.record_count,
                min_event_time=summary.min_event_time,
                max_event_time=summary.max_event_time,
                min_availability_time=summary.min_availability_time,
                max_availability_time=summary.max_availability_time,
            ),
        ),
        quality_manifest_id=quality.quality_manifest_id,
        quality_state=quality.final_state,
        created_at=completed_at,
    )
    manifest_path = directory / MANIFEST_DIRECTORY_NAME / SNAPSHOT_MANIFEST_NAME
    manifest_sha256 = _write_once(manifest_path, canonical_silver_manifest_bytes(manifest), root)
    return SilverBuildResult(
        snapshot_id=snapshot_id,
        parent_snapshot_id=raw_snapshot_id,
        run_id=run_id,
        directory=directory,
        partition_path=partition_path,
        partition_sha256=partition_sha256,
        record_count=summary.record_count,
        quality_state=quality.final_state,
        snapshot_manifest_path=manifest_path,
        snapshot_manifest_sha256=manifest_sha256,
    )


def verify_silver_snapshot(root: Path, silver_path: Path, snapshot_id: str) -> SilverVerification:
    """Re-hash every partition of one silver snapshot against its manifest."""
    try:
        validated_root = validate_project_root(root)
        directory = resolve_project_path(silver_path, validated_root) / snapshot_id
        manifest, _ = load_silver_snapshot_manifest(
            directory / MANIFEST_DIRECTORY_NAME / SNAPSHOT_MANIFEST_NAME, validated_root
        )
    except MrieError as exc:
        return SilverVerification(snapshot_id, "FAIL", 0, 0, (str(exc),))
    findings: list[str] = []
    if manifest.snapshot_id != snapshot_id:
        findings.append("The silver manifest names a different snapshot.")
    record_count = 0
    for partition in manifest.partitions:
        try:
            path = resolve_project_path(partition.path, validated_root, require_exists=True)
            payload = safe_read_bytes(path, validated_root)
        except MrieError as exc:
            findings.append(f"Partition {partition.path} could not be read safely: {exc}")
            continue
        digest = hashlib.sha256(payload).hexdigest().upper()
        if digest != partition.sha256 or len(payload) != partition.byte_count:
            findings.append(f"Partition {partition.path} does not match its recorded identity.")
        record_count += partition.record_count
    status = "FAIL" if findings else "PASS"
    return SilverVerification(
        snapshot_id, status, len(manifest.partitions), record_count, tuple(findings)
    )
