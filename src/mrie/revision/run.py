"""Fixed offline entry point used only by the source-only revision launcher."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Final

from pydantic import ValidationError

from mrie.errors import MrieError
from mrie.gold.policy import load_phase4_policy
from mrie.revision.authority import (
    issue_ir_a1_execution_permit,
    revision_command_identity,
)
from mrie.revision.contract import (
    Phase4RevisionComparisonContract,
    RevisionComparisonArtifacts,
    build_revision_comparison_artifacts,
    build_revision_comparison_contract,
    parse_contract,
    reconcile_revision_comparison_artifacts,
    require_revision_source_only_runtime,
    revision_configuration_fingerprint,
    revision_dependency_lock_sha256,
)
from mrie.revision.models import (
    ComparisonWindow,
    SnapshotLineage,
)

REVISION_RUN_SCHEMA_VERSION: Final[str] = "mrie.revision_run.v1"


class RevisionRunError(MrieError):
    """Raised when the fixed source-only revision command cannot be reconciled."""


@dataclass(frozen=True, slots=True)
class ParsedRevisionRun:
    """Strictly parsed contract and its hash-bound full comparison artifacts."""

    contract: Phase4RevisionComparisonContract
    comparison: RevisionComparisonArtifacts


class _DuplicateRunKeyError(ValueError):
    pass


def _reject_duplicate_run_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    document: dict[str, object] = {}
    for key, value in pairs:
        if key in document:
            raise _DuplicateRunKeyError
        document[key] = value
    return document


def _reject_nonfinite_run_constant(_value: str) -> object:
    raise ValueError


def _canonical_json_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def _parse_arguments(
    argv: Sequence[str],
) -> tuple[SnapshotLineage, SnapshotLineage]:
    values = tuple(argv)
    labels = (
        "--prior-raw-snapshot-id",
        "--prior-raw-manifest-sha256",
        "--prior-silver-snapshot-id",
        "--prior-silver-manifest-sha256",
        "--later-raw-snapshot-id",
        "--later-raw-manifest-sha256",
        "--later-silver-snapshot-id",
        "--later-silver-manifest-sha256",
    )
    if len(values) != len(labels) * 2 or values[::2] != labels:
        raise RevisionRunError("Revision arguments do not match the fixed command shape.")
    arguments = values[1::2]
    if any(not value or "\x00" in value for value in arguments):
        raise RevisionRunError("Revision arguments do not match the fixed command shape.")
    try:
        prior = SnapshotLineage(
            raw_snapshot_id=arguments[0],
            raw_snapshot_manifest_sha256=arguments[1],
            silver_snapshot_id=arguments[2],
            silver_snapshot_manifest_sha256=arguments[3],
        )
        later = SnapshotLineage(
            raw_snapshot_id=arguments[4],
            raw_snapshot_manifest_sha256=arguments[5],
            silver_snapshot_id=arguments[6],
            silver_snapshot_manifest_sha256=arguments[7],
        )
    except (ValidationError, ValueError) as exc:
        raise RevisionRunError("Revision lineage is invalid.") from exc
    return prior, later


def _canonical_run_bytes(
    *,
    contract_payload: bytes,
    manifest_payload: bytes,
    result_payload: bytes,
) -> bytes:
    contract = parse_contract(contract_payload)
    comparison = reconcile_revision_comparison_artifacts(
        contract,
        manifest_payload=manifest_payload,
        result_payload=result_payload,
    )
    document = {
        "schema_version": REVISION_RUN_SCHEMA_VERSION,
        "contract_sha256": hashlib.sha256(contract_payload).hexdigest().upper(),
        "manifest_sha256": hashlib.sha256(manifest_payload).hexdigest().upper(),
        "manifest_byte_count": len(manifest_payload),
        "manifest_relative_path": comparison.manifest_relative_path,
        "comparison_result_sha256": hashlib.sha256(result_payload).hexdigest().upper(),
        "comparison_result_byte_count": len(result_payload),
        "comparison_result_relative_path": comparison.result_relative_path,
        "contract": json.loads(contract_payload),
        "manifest": json.loads(manifest_payload),
        "comparison_result": json.loads(result_payload),
    }
    return _canonical_json_bytes(document)


def parse_run_bytes(payload: bytes) -> ParsedRevisionRun:
    """Parse one canonical run document and reconcile all embedded byte identities."""
    try:
        document = json.loads(
            payload.decode("utf-8", errors="strict"),
            object_pairs_hook=_reject_duplicate_run_keys,
            parse_constant=_reject_nonfinite_run_constant,
        )
    except (
        UnicodeError,
        json.JSONDecodeError,
        _DuplicateRunKeyError,
        TypeError,
        ValueError,
    ) as exc:
        raise RevisionRunError("Revision run output is invalid.") from exc
    expected_keys = {
        "schema_version",
        "contract_sha256",
        "manifest_sha256",
        "manifest_byte_count",
        "manifest_relative_path",
        "comparison_result_sha256",
        "comparison_result_byte_count",
        "comparison_result_relative_path",
        "contract",
        "manifest",
        "comparison_result",
    }
    if type(document) is not dict or set(document) != expected_keys:
        raise RevisionRunError("Revision run output schema is invalid.")
    if document["schema_version"] != REVISION_RUN_SCHEMA_VERSION:
        raise RevisionRunError("Revision run output schema is invalid.")
    if _canonical_json_bytes(document) != payload:
        raise RevisionRunError("Revision run output is not canonical.")
    contract_payload = _canonical_json_bytes(document["contract"])
    manifest_payload = _canonical_json_bytes(document["manifest"])
    result_payload = _canonical_json_bytes(document["comparison_result"])
    expected_hashes = (
        hashlib.sha256(contract_payload).hexdigest().upper(),
        hashlib.sha256(manifest_payload).hexdigest().upper(),
        hashlib.sha256(result_payload).hexdigest().upper(),
    )
    actual_hashes = (
        document["contract_sha256"],
        document["manifest_sha256"],
        document["comparison_result_sha256"],
    )
    if actual_hashes != expected_hashes:
        raise RevisionRunError("Revision run output hashes do not reconcile.")
    try:
        contract = parse_contract(contract_payload)
        comparison = reconcile_revision_comparison_artifacts(
            contract,
            manifest_payload=manifest_payload,
            result_payload=result_payload,
        )
    except MrieError as exc:
        raise RevisionRunError("Revision run output artifacts do not reconcile.") from exc
    if (
        document["manifest_byte_count"] != len(manifest_payload)
        or document["comparison_result_byte_count"] != len(result_payload)
        or document["manifest_relative_path"] != comparison.manifest_relative_path
        or document["comparison_result_relative_path"] != comparison.result_relative_path
    ):
        raise RevisionRunError("Revision run output paths or byte counts do not reconcile.")
    return ParsedRevisionRun(contract=contract, comparison=comparison)


def run_cli(
    argv: Sequence[str],
    *,
    root: Path,
    launcher_sha256: str,
    source_inventory_sha256: str,
) -> bytes:
    """Run one contract-built comparison from governed paths and return exact JSON."""
    prior, later = _parse_arguments(argv)
    implementation_identity = require_revision_source_only_runtime(root)
    policy, policy_sha256 = load_phase4_policy(root)
    window = ComparisonWindow(
        first_session=datetime.fromisoformat(policy.calendar.first_session).date(),
        last_session=datetime.fromisoformat(policy.calendar.last_session).date(),
        session_count=policy.calendar.session_count,
    )
    contract = build_revision_comparison_contract(
        policy,
        policy_sha256,
        prior_snapshot=prior,
        later_snapshot=later,
        comparison_window=window,
        implementation_identity=implementation_identity,
        configuration_fingerprint=revision_configuration_fingerprint(
            root,
        ),
        dependency_lock_sha256=revision_dependency_lock_sha256(root),
    )
    permit = issue_ir_a1_execution_permit(
        root=root,
        contract=contract,
        launcher_sha256=launcher_sha256,
        source_inventory_sha256=source_inventory_sha256,
        command_identity=revision_command_identity(argv),
    )
    artifacts = build_revision_comparison_artifacts(
        contract,
        root=root,
        permit=permit,
    )
    return _canonical_run_bytes(
        contract_payload=artifacts.contract_payload,
        manifest_payload=artifacts.manifest_payload,
        result_payload=artifacts.result_payload,
    )
