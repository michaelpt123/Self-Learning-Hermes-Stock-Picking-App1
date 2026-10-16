"""Read-only doctor report, schema, and failure-behavior tests."""

from __future__ import annotations

import hashlib
import json
import os
import socket
import stat
import subprocess
import sys
from collections.abc import Collection, Iterator
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

import pytest

from mrie.doctor import (
    CURRENT_CANDIDATE_41_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_42_FREEZE_DATE_ANCHOR,
    CURRENT_CANDIDATE_42_REJECTION_ANCHOR,
    CURRENT_CANDIDATE_43_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_44_REJECTION_ANCHOR,
    CURRENT_CANDIDATE_45_REJECTION_ANCHOR,
    CURRENT_CANDIDATE_46_REJECTION_ANCHOR,
    CURRENT_CANDIDATE_47_REJECTION_ANCHOR,
    CURRENT_CANDIDATE_48_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_49_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_50_REJECTION_ANCHOR,
    CURRENT_CANDIDATE_51_REJECTION_ANCHOR,
    CURRENT_CANDIDATE_52_REJECTION_ANCHOR,
    CURRENT_CANDIDATE_53_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_54_REJECTION_ANCHOR,
    CURRENT_CANDIDATE_55_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_56_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_57_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_58_REJECTION_ANCHOR,
    CURRENT_CANDIDATE_59_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_60_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_61_REJECTION_ANCHOR,
    CURRENT_CANDIDATE_62_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_63_REJECTION_ANCHOR,
    CURRENT_CANDIDATE_64_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_65_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_66_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_67_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_68_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_69_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_70_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_71_REJECTION_ANCHOR,
    CURRENT_CANDIDATE_72_REJECTION_ANCHOR,
    CURRENT_CANDIDATE_73_REJECTION_ANCHOR,
    CURRENT_CANDIDATE_74_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_75_REJECTION_ANCHOR,
    CURRENT_CANDIDATE_76_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_77_AUTHORIZATION_HISTORY_ANCHOR,
    CURRENT_CANDIDATE_77_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_ACTIVE_ANCHOR,
    CURRENT_CANDIDATE_ACTIVE_TOKEN,
    CURRENT_CANDIDATE_AUTHORIZATION_RECORD_ANCHOR,
    CURRENT_CANDIDATE_CONTROL_ANCHOR,
    CURRENT_CANDIDATE_FORBIDDEN_DYNAMIC_LABELS,
    CURRENT_CANDIDATE_LIFECYCLE_ANCHORS,
    CURRENT_CANDIDATE_LIFECYCLE_PLACEHOLDER,
    CURRENT_CANDIDATE_OFFLINE_FREEZE_ANCHOR,
    CURRENT_CANDIDATE_STATUS,
    CURRENT_PHASE_TEMPLATE_BYTES,
    CURRENT_PHASE_TEMPLATE_SHA256,
    CheckStatus,
    DoctorAccessMode,
    DoctorCheck,
    ProjectScan,
    _configuration_has_external_path,
    _current_candidate_lifecycle_state,
    _current_candidate_semantics_are_consistent,
    _manifest_lock_hash,
    _scan_import_tree_for_reparse,
    build_report,
    collect_checks,
    render_human,
    run_doctor,
    scan_project_tree,
)
from mrie.errors import GovernedFileError, ReparsePointError, SourceConfigurationError
from mrie.paths import (
    GovernedDirectoryEntry,
    hold_governed_directory_inventory,
    resolve_project_path,
)
from mrie.warehouse import migrate_database, read_database_status
from tests.support import create_governed_root

ROOT = Path(__file__).resolve().parents[1]


def _tracked_hashes() -> dict[str, str]:
    completed = subprocess.run(
        ["git", "ls-files"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return {
        relative: hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()
        for relative in completed.stdout.splitlines()
    }


def _create_synthetic_doctor_root(root: Path) -> Path:
    create_governed_root(root)
    lock_bytes = b"synthetic lock bytes\n"
    lock_hash = hashlib.sha256(lock_bytes).hexdigest().upper()
    (root / "requirements.lock").write_bytes(lock_bytes)
    (root / "docs/manifests").mkdir(parents=True)
    (root / "docs/manifests/phase3b_dependency_lock.md").write_text(
        f"**Lockfile SHA-256:** `{lock_hash}`\n",
        encoding="utf-8",
    )
    # Exercise the exact complete canonical phase document, not a reduced approximation.
    (root / "docs/CURRENT_PHASE.md").write_bytes((ROOT / "docs/CURRENT_PHASE.md").read_bytes())
    mapping_path = root / "config/sources/yfinance.v1.yaml"
    mapping_path.parent.mkdir(parents=True)
    mapping_path.write_bytes((ROOT / "config/sources/yfinance.v1.yaml").read_bytes())
    (root / ".env.example").write_text("MRIE_ENVIRONMENT=development\n", encoding="utf-8")
    for name in ("data", "logs", "models", "reports", "scripts", "src", "tasks", "tests"):
        (root / name).mkdir(exist_ok=True)
    database = root / "data/warehouse/mrie.duckdb"
    database.parent.mkdir()
    migrate_database(database, root)
    return root


def _replace_current_candidate_lifecycle_state(
    current_phase: str,
    target_anchor: str,
) -> str:
    lifecycle_anchors = {anchor for _state, anchor in CURRENT_CANDIDATE_LIFECYCLE_ANCHORS}
    current_anchors = [
        anchor for anchor in lifecycle_anchors if current_phase.splitlines().count(anchor) == 1
    ]
    assert len(current_anchors) == 1
    assert target_anchor in lifecycle_anchors
    return current_phase.replace(current_anchors[0], target_anchor, 1)


def test_doctor_success_and_json_schema() -> None:
    report = run_doctor(access_mode=DoctorAccessMode.OFFLINE_NO_PROTECTED_DATA)
    payload = json.loads(report.to_json())
    assert report.exit_code == 0
    assert len(report.checks) == 36
    assert payload["tool_version"] == "0.1.0a0"
    assert payload["current_checkpoint"] == (
        "IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof"
    )
    assert payload["overall_status"] == "PASS"
    assert payload["counts"]["FAIL"] == 0
    assert set(payload) == {
        "tool_version",
        "current_checkpoint",
        "overall_status",
        "counts",
        "checks",
    }
    assert set(payload["checks"][0]) == {"identifier", "status", "explanation"}
    identifiers = {check["identifier"] for check in payload["checks"]}
    assert {
        "files.governed_safe",
        "root.runtime_reparse",
        "root.scan",
        "warehouse.file",
        "warehouse.migrations",
        "data.scope",
        "source.mapping",
        "source.client_version",
        "source.network_default_off",
        "raw.inventory",
    } <= identifiers
    checks = {check["identifier"]: check for check in payload["checks"]}
    assert checks["phase.current"]["status"] == "PASS"
    assert CURRENT_CANDIDATE_STATUS in checks["phase.current"]["explanation"]


def test_doctor_rejects_phase_without_current_candidate_governance_anchors(
    tmp_path: Path,
) -> None:
    root = _create_synthetic_doctor_root(tmp_path / "project")
    (root / "docs/CURRENT_PHASE.md").write_text(
        "**Active checkpoint:** "
        "`IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`.\n",
        encoding="utf-8",
    )

    checks = {check.identifier: check for check in collect_checks(root)}

    assert checks["phase.current"].status is CheckStatus.FAIL
    assert "Candidate 78" in checks["phase.current"].explanation
    assert (
        "Candidate 77 and Candidate 76 execution-outcome"
        in checks["phase.current"].explanation
    )
    assert "Candidate 76 execution-outcome" in checks["phase.current"].explanation
    assert "Candidate 75 rejection" in checks["phase.current"].explanation
    assert "Candidate 74 execution-outcome" in checks["phase.current"].explanation
    assert (
        "Candidate 73, Candidate 72, and Candidate 71 rejections"
        in checks["phase.current"].explanation
    )
    assert (
        "Candidate 70, Candidate 69, Candidate 68, Candidate 67, Candidate 66, Candidate 65, and Candidate 64 "
        "execution-outcome"
    ) in (checks["phase.current"].explanation)
    assert "Candidate 63 rejection" in checks["phase.current"].explanation
    assert "Candidate 62 execution-outcome" in checks["phase.current"].explanation
    assert "Candidate 61 rejection" in checks["phase.current"].explanation
    assert "Candidate 60" in checks["phase.current"].explanation
    assert "Candidate 59 execution-outcome" in checks["phase.current"].explanation
    assert "Candidate 58 rejection" in checks["phase.current"].explanation
    assert "Candidate 57" in checks["phase.current"].explanation
    assert "Candidate 56 execution-outcome" in checks["phase.current"].explanation
    assert "Candidate 55 execution-outcome" in checks["phase.current"].explanation
    assert "Candidate 54 rejection" in checks["phase.current"].explanation
    assert "Candidate 53 execution-outcome" in checks["phase.current"].explanation


def test_doctor_current_candidate_template_matches_committed_current_phase() -> None:
    current_phase = (ROOT / "docs/CURRENT_PHASE.md").read_bytes().decode("utf-8")
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_CONTROL_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_ACTIVE_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_AUTHORIZATION_RECORD_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_77_AUTHORIZATION_HISTORY_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_OFFLINE_FREEZE_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_77_OUTCOME_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_76_OUTCOME_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_75_REJECTION_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_74_OUTCOME_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_73_REJECTION_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_72_REJECTION_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_71_REJECTION_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_70_OUTCOME_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_69_OUTCOME_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_68_OUTCOME_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_67_OUTCOME_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_66_OUTCOME_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_65_OUTCOME_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_64_OUTCOME_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_63_REJECTION_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_62_OUTCOME_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_61_REJECTION_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_60_OUTCOME_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_59_OUTCOME_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_58_REJECTION_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_57_OUTCOME_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_56_OUTCOME_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_55_OUTCOME_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_54_REJECTION_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_53_OUTCOME_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_52_REJECTION_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_51_REJECTION_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_50_REJECTION_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_49_OUTCOME_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_48_OUTCOME_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_47_REJECTION_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_46_REJECTION_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_45_REJECTION_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_44_REJECTION_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_43_OUTCOME_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_42_REJECTION_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_42_FREEZE_DATE_ANCHOR) == 1
    assert current_phase.splitlines().count(CURRENT_CANDIDATE_41_OUTCOME_ANCHOR) == 1
    assert all(label not in current_phase for label in CURRENT_CANDIDATE_FORBIDDEN_DYNAMIC_LABELS)
    assert current_phase.count(CURRENT_CANDIDATE_ACTIVE_TOKEN) == 1
    lifecycle_state = _current_candidate_lifecycle_state(current_phase)
    assert lifecycle_state is not None
    lifecycle_anchor = dict(CURRENT_CANDIDATE_LIFECYCLE_ANCHORS)[lifecycle_state]
    normalized_bytes = current_phase.replace(
        lifecycle_anchor,
        CURRENT_CANDIDATE_LIFECYCLE_PLACEHOLDER,
        1,
    ).encode("utf-8")
    assert len(normalized_bytes) == CURRENT_PHASE_TEMPLATE_BYTES
    assert hashlib.sha256(normalized_bytes).hexdigest().upper() == CURRENT_PHASE_TEMPLATE_SHA256


def test_doctor_current_candidate_failure_names_preserved_predecessor_outcomes(
    tmp_path: Path,
) -> None:
    root = _create_synthetic_doctor_root(tmp_path / "project")
    current_phase_path = root / "docs/CURRENT_PHASE.md"
    current_phase = current_phase_path.read_text(encoding="utf-8")
    current_phase_path.write_text(
        current_phase.replace(
            CURRENT_CANDIDATE_57_OUTCOME_ANCHOR,
            "**Candidate 57 execution outcome:** altered.",
            1,
        ),
        encoding="utf-8",
    )

    checks = {check.identifier: check for check in collect_checks(root)}

    assert checks["phase.current"].status is CheckStatus.FAIL
    assert "Candidate 75 rejection" in checks["phase.current"].explanation
    assert "Candidate 74 execution-outcome" in checks["phase.current"].explanation
    assert (
        "Candidate 70, Candidate 69, Candidate 68, Candidate 67, Candidate 66, Candidate 65, and Candidate 64 "
        "execution-outcome"
    ) in (checks["phase.current"].explanation)
    assert "Candidate 60 execution-outcome" in checks["phase.current"].explanation
    assert "Candidate 59 execution-outcome" in checks["phase.current"].explanation
    assert "Candidate 58 rejection" in checks["phase.current"].explanation
    assert "Candidate 57 execution-outcome" in checks["phase.current"].explanation
    assert "Candidate 56 execution-outcome" in checks["phase.current"].explanation
    assert "Candidate 55 execution-outcome" in checks["phase.current"].explanation
    assert "Candidate 54 rejection" in checks["phase.current"].explanation
    assert "Candidate 53 execution-outcome" in checks["phase.current"].explanation


@pytest.mark.parametrize(
    "lifecycle_state",
    (
        "PENDING_FRESH_INDEPENDENT_REVIEW",
        "INDEPENDENTLY_APPROVED_AND_ACCEPTED",
        "SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION",
        "EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW",
        "EXECUTION_FAILED_RETIRED",
        "EXECUTION_SUCCEEDED_REVIEW_REJECTED",
        "EXECUTION_SUCCEEDED_REVIEW_ACCEPTED",
    ),
)
def test_doctor_accepts_each_governed_current_candidate_lifecycle_state(
    tmp_path: Path,
    lifecycle_state: str,
) -> None:
    root = _create_synthetic_doctor_root(tmp_path / "project")
    current_phase_path = root / "docs/CURRENT_PHASE.md"
    lifecycle_anchors = dict(CURRENT_CANDIDATE_LIFECYCLE_ANCHORS)
    target_anchor = lifecycle_anchors[lifecycle_state]
    current_phase = current_phase_path.read_bytes().decode("utf-8")
    assert current_phase == (ROOT / "docs/CURRENT_PHASE.md").read_bytes().decode("utf-8")
    transitioned_phase = _replace_current_candidate_lifecycle_state(current_phase, target_anchor)
    lifecycle_lines = set(lifecycle_anchors.values())
    assert [line for line in current_phase.splitlines() if line not in lifecycle_lines] == [
        line for line in transitioned_phase.splitlines() if line not in lifecycle_lines
    ]
    normalized_bytes = transitioned_phase.replace(
        target_anchor,
        CURRENT_CANDIDATE_LIFECYCLE_PLACEHOLDER,
        1,
    ).encode("utf-8")
    assert len(normalized_bytes) == CURRENT_PHASE_TEMPLATE_BYTES
    assert hashlib.sha256(normalized_bytes).hexdigest().upper() == CURRENT_PHASE_TEMPLATE_SHA256
    assert _current_candidate_semantics_are_consistent(transitioned_phase, target_anchor)
    assert all(
        label not in transitioned_phase for label in CURRENT_CANDIDATE_FORBIDDEN_DYNAMIC_LABELS
    )
    candidate_78_lines = [
        line
        for line in transitioned_phase.splitlines()
        if "Candidate 78" in line
        and line != CURRENT_CANDIDATE_77_AUTHORIZATION_HISTORY_ANCHOR
    ]
    assert candidate_78_lines == [
        CURRENT_CANDIDATE_CONTROL_ANCHOR,
        CURRENT_CANDIDATE_ACTIVE_ANCHOR,
        target_anchor,
        CURRENT_CANDIDATE_OFFLINE_FREEZE_ANCHOR,
        CURRENT_CANDIDATE_AUTHORIZATION_RECORD_ANCHOR,
    ]
    current_phase_path.write_bytes(transitioned_phase.encode("utf-8"))

    checks = {check.identifier: check for check in collect_checks(root)}

    assert checks["phase.current"].status is CheckStatus.PASS
    assert f"lifecycle state: {lifecycle_state}." in checks["phase.current"].explanation


@pytest.mark.parametrize(
    ("lifecycle_state", "required_tokens", "forbidden_tokens"),
    (
        (
            "INDEPENDENTLY_APPROVED_AND_ACCEPTED",
            ("EXPLICITLY_ACCEPTED", "EXECUTION_NOT_AUTHORIZED", "NOT_EXECUTABLE"),
            (
                "PENDING_FRESH_INDEPENDENT_REVIEW",
                "SEPARATELY_AUTHORIZED",
                "EXECUTABLE_ONCE",
                "EXECUTION_SUCCEEDED",
                "EXECUTION_FAILED",
            ),
        ),
        (
            "SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION",
            ("EXPLICITLY_ACCEPTED", "SEPARATELY_AUTHORIZED", "EXECUTABLE_ONCE"),
            (
                "PENDING_FRESH_INDEPENDENT_REVIEW",
                "EXECUTION_NOT_AUTHORIZED",
                "EXECUTION_SUCCEEDED",
                "EXECUTION_FAILED",
            ),
        ),
        (
            "EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW",
            (
                "EXECUTION_SUCCEEDED",
                "RUNTIME_PROOF_PENDING_FRESH_INDEPENDENT_REVIEW",
                "ONE_ATTEMPT_EXERCISED_AND_CLOSED",
                "NOT_EXECUTABLE",
            ),
            ("EXECUTABLE_ONCE", "EXECUTION_FAILED", "RUNTIME_PROOF_REJECTED"),
        ),
        (
            "EXECUTION_FAILED_RETIRED",
            (
                "EXECUTION_FAILED",
                "NOT_RUNTIME_APPROVED",
                "RETIRED_FROM_EXECUTION",
                "MUST_NOT_BE_RERUN",
                "ONE_ATTEMPT_EXERCISED_AND_CLOSED",
            ),
            ("EXECUTABLE_ONCE", "EXECUTION_SUCCEEDED", "OFFLINE_PROOF_COMPLETE"),
        ),
        (
            "EXECUTION_SUCCEEDED_REVIEW_REJECTED",
            (
                "EXECUTION_SUCCEEDED",
                "RUNTIME_PROOF_REJECTED",
                "NOT_RUNTIME_APPROVED",
                "RETIRED_FROM_EXECUTION",
                "MUST_NOT_BE_RERUN",
                "ONE_ATTEMPT_EXERCISED_AND_CLOSED",
            ),
            (
                "EXECUTABLE_ONCE",
                "RUNTIME_PROOF_PENDING_FRESH_INDEPENDENT_REVIEW",
                "OFFLINE_PROOF_COMPLETE",
            ),
        ),
        (
            "EXECUTION_SUCCEEDED_REVIEW_ACCEPTED",
            (
                "EXECUTION_SUCCEEDED",
                "RUNTIME_PROOF_INDEPENDENTLY_APPROVED",
                "EXPLICITLY_ACCEPTED",
                "OFFLINE_PROOF_COMPLETE",
                "ONE_ATTEMPT_EXERCISED_AND_CLOSED",
                "NOT_EXECUTABLE",
            ),
            ("EXECUTABLE_ONCE", "NOT_RUNTIME_APPROVED", "RUNTIME_PROOF_REJECTED"),
        ),
    ),
)
def test_doctor_current_candidate_complete_document_transition_semantics(
    lifecycle_state: str,
    required_tokens: tuple[str, ...],
    forbidden_tokens: tuple[str, ...],
) -> None:
    current_phase = (ROOT / "docs/CURRENT_PHASE.md").read_bytes().decode("utf-8")
    target_anchor = dict(CURRENT_CANDIDATE_LIFECYCLE_ANCHORS)[lifecycle_state]
    transitioned_phase = _replace_current_candidate_lifecycle_state(current_phase, target_anchor)
    candidate_78_lines = [
        line
        for line in transitioned_phase.splitlines()
        if "Candidate 78" in line
        and line != CURRENT_CANDIDATE_77_AUTHORIZATION_HISTORY_ANCHOR
    ]
    lifecycle_lines = [
        line for line in candidate_78_lines if line.startswith("**Candidate 78 lifecycle:**")
    ]

    assert lifecycle_lines == [target_anchor]
    assert all(token in target_anchor for token in required_tokens)
    assert all(token not in target_anchor for token in forbidden_tokens)
    assert _current_candidate_semantics_are_consistent(transitioned_phase, target_anchor)
    assert _current_candidate_lifecycle_state(transitioned_phase) == lifecycle_state
    assert all(
        label not in transitioned_phase for label in CURRENT_CANDIDATE_FORBIDDEN_DYNAMIC_LABELS
    )
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_41_OUTCOME_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_42_REJECTION_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_42_FREEZE_DATE_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_43_OUTCOME_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_44_REJECTION_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_45_REJECTION_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_46_REJECTION_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_47_REJECTION_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_48_OUTCOME_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_49_OUTCOME_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_50_REJECTION_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_51_REJECTION_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_52_REJECTION_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_53_OUTCOME_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_54_REJECTION_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_55_OUTCOME_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_56_OUTCOME_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_57_OUTCOME_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_58_REJECTION_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_77_OUTCOME_ANCHOR) == 1
    assert (
        transitioned_phase.splitlines().count(CURRENT_CANDIDATE_77_AUTHORIZATION_HISTORY_ANCHOR)
        == 1
    )
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_76_OUTCOME_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_75_REJECTION_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_74_OUTCOME_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_73_REJECTION_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_72_REJECTION_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_71_REJECTION_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_70_OUTCOME_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_69_OUTCOME_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_68_OUTCOME_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_67_OUTCOME_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_66_OUTCOME_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_65_OUTCOME_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_64_OUTCOME_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_63_REJECTION_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_62_OUTCOME_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_61_REJECTION_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_60_OUTCOME_ANCHOR) == 1
    assert transitioned_phase.splitlines().count(CURRENT_CANDIDATE_59_OUTCOME_ANCHOR) == 1
    assert "**Status date:**" not in transitioned_phase


def test_doctor_rejects_ambiguous_current_candidate_lifecycle_states(tmp_path: Path) -> None:
    root = _create_synthetic_doctor_root(tmp_path / "project")
    current_phase_path = root / "docs/CURRENT_PHASE.md"
    current_phase = current_phase_path.read_text(encoding="utf-8")
    current_phase_path.write_bytes(
        (
            current_phase
            + dict(CURRENT_CANDIDATE_LIFECYCLE_ANCHORS)["INDEPENDENTLY_APPROVED_AND_ACCEPTED"]
            + "\n"
        ).encode("utf-8")
    )

    checks = {check.identifier: check for check in collect_checks(root)}

    assert checks["phase.current"].status is CheckStatus.FAIL
    assert (
        _current_candidate_lifecycle_state(current_phase_path.read_text(encoding="utf-8")) is None
    )


def test_doctor_rejects_current_candidate_lifecycle_marker_with_trailing_text(
    tmp_path: Path,
) -> None:
    root = _create_synthetic_doctor_root(tmp_path / "project")
    current_phase_path = root / "docs/CURRENT_PHASE.md"
    current_phase = current_phase_path.read_text(encoding="utf-8")
    lifecycle_anchor = next(
        anchor
        for _state, anchor in CURRENT_CANDIDATE_LIFECYCLE_ANCHORS
        if current_phase.splitlines().count(anchor) == 1
    )
    current_phase_path.write_bytes(
        current_phase.replace(
            lifecycle_anchor,
            f"{lifecycle_anchor} Contradictory trailing text.",
            1,
        ).encode("utf-8")
    )

    checks = {check.identifier: check for check in collect_checks(root)}

    assert checks["phase.current"].status is CheckStatus.FAIL
    assert (
        _current_candidate_lifecycle_state(current_phase_path.read_text(encoding="utf-8")) is None
    )


@pytest.mark.parametrize(
    ("mutation", "value"),
    (
        ("append", "candidate 78 remains pending and not executable."),
        ("append", "**Active Checkpoint:** conflicting Candidate 78 checkpoint."),
        ("append", "Candidate\u00a078 remains pending and not executable."),
        ("append", "The current correction candidate remains pending and not executable."),
        ("append", "**Current correction candidate:** Candidate 78 is pending."),
        ("control_suffix", " Candidate 78 is pending and not executable."),
        ("active_suffix", " Candidate 78 remains pending and not executable."),
        ("heading", "# MRIE Current Operational Authority"),
        ("status_date_revival", "**Status date:** September 30, 2026"),
    ),
)
def test_doctor_rejects_current_candidate_non_lifecycle_template_mutations(
    tmp_path: Path,
    mutation: str,
    value: str,
) -> None:
    root = _create_synthetic_doctor_root(tmp_path / "project")
    current_phase_path = root / "docs/CURRENT_PHASE.md"
    current_phase = current_phase_path.read_text(encoding="utf-8")
    if mutation == "append":
        current_phase = f"{current_phase.rstrip()}\n{value}\n"
    elif mutation == "active_suffix":
        current_phase = current_phase.replace(
            CURRENT_CANDIDATE_ACTIVE_ANCHOR,
            f"{CURRENT_CANDIDATE_ACTIVE_ANCHOR}{value}",
            1,
        )
    elif mutation == "control_suffix":
        current_phase = current_phase.replace(
            CURRENT_CANDIDATE_CONTROL_ANCHOR,
            f"{CURRENT_CANDIDATE_CONTROL_ANCHOR}{value}",
            1,
        )
    elif mutation == "heading":
        assert mutation == "heading"
        current_phase = current_phase.replace(
            "# MRIE Current Operational Authorization",
            value,
            1,
        )
    else:
        assert mutation == "status_date_revival"
        current_phase = current_phase.replace(
            CURRENT_CANDIDATE_42_FREEZE_DATE_ANCHOR,
            value,
            1,
        )
    current_phase_path.write_bytes(current_phase.encode("utf-8"))

    checks = {check.identifier: check for check in collect_checks(root)}

    assert checks["phase.current"].status is CheckStatus.FAIL
    assert (
        _current_candidate_lifecycle_state(current_phase_path.read_text(encoding="utf-8")) is None
    )


def test_doctor_rejects_stale_candidate_22_short_anchor(tmp_path: Path) -> None:
    root = _create_synthetic_doctor_root(tmp_path / "project")
    current_phase_path = root / "docs/CURRENT_PHASE.md"
    canonical_candidate_22 = (
        "Candidate 22 is rejected, unexecuted, not accepted, and must never be executed."
    )
    stale_candidate_22 = "Candidate 22 is rejected and must never be executed."
    current_phase = current_phase_path.read_text(encoding="utf-8")
    assert current_phase.count(canonical_candidate_22) == 1

    checks_before_mutation = {check.identifier: check for check in collect_checks(root)}
    assert checks_before_mutation["phase.current"].status is CheckStatus.PASS

    current_phase_path.write_text(
        current_phase.replace(canonical_candidate_22, stale_candidate_22, 1),
        encoding="utf-8",
    )

    checks = {check.identifier: check for check in collect_checks(root)}

    assert checks["phase.current"].status is CheckStatus.FAIL


def test_offline_doctor_never_opens_protected_data(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    protected = tuple(
        os.path.normcase(os.path.abspath(path))
        for path in (ROOT / "data/raw", ROOT / "data/private")
    )
    real_listdir = os.listdir
    real_lstat = os.lstat
    real_stat = os.stat
    real_scandir = os.scandir

    def is_protected(path: str | os.PathLike[str]) -> bool:
        normalized = os.path.normcase(os.path.abspath(path))
        return any(
            normalized == boundary or normalized.startswith(boundary + os.sep)
            for boundary in protected
        )

    def guarded_listdir(path: os.PathLike[str] | str) -> list[str]:
        if is_protected(path):
            raise AssertionError(f"protected data was opened: {path}")
        return real_listdir(path)

    def guarded_lstat(path: str | os.PathLike[str]) -> os.stat_result:
        if is_protected(path):
            raise AssertionError(f"protected data was lstat-ed: {path}")
        return real_lstat(path)

    def guarded_stat(
        path: str | os.PathLike[str],
        *,
        dir_fd: int | None = None,
        follow_symlinks: bool = True,
    ) -> os.stat_result:
        if is_protected(path):
            raise AssertionError(f"protected data was stat-ed: {path}")
        return real_stat(path, dir_fd=dir_fd, follow_symlinks=follow_symlinks)

    def guarded_scandir(
        path: str | os.PathLike[str] = ".",
    ) -> Iterator[os.DirEntry[str]]:
        if is_protected(path):
            raise AssertionError(f"protected data was scanned: {path}")
        return real_scandir(path)

    def deny_raw_verification(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("raw inventory verifier was invoked")

    monkeypatch.setattr(os, "listdir", guarded_listdir)
    monkeypatch.setattr(os, "lstat", guarded_lstat)
    monkeypatch.setattr(os, "stat", guarded_stat)
    monkeypatch.setattr(os, "scandir", guarded_scandir)
    monkeypatch.setattr("mrie.doctor.verify_current_raw_inventory", deny_raw_verification)
    report = run_doctor(access_mode=DoctorAccessMode.OFFLINE_NO_PROTECTED_DATA)
    checks = {check.identifier: check for check in report.checks}
    assert report.exit_code == 0
    assert checks["raw.inventory"].status is CheckStatus.INFO
    assert checks["data.scope"].status is CheckStatus.INFO


def test_doctor_injected_failure_and_exit_code() -> None:
    checks = (
        DoctorCheck("pass", CheckStatus.PASS, "passed"),
        DoctorCheck("warn", CheckStatus.WARN, "warning"),
        DoctorCheck("info", CheckStatus.INFO, "information"),
        DoctorCheck("fail", CheckStatus.FAIL, "failed"),
    )
    report = build_report(checks)
    assert report.overall_status == "FAIL"
    assert report.exit_code == 1
    assert report.counts == {"PASS": 1, "WARN": 1, "FAIL": 1, "INFO": 1}
    assert "[FAIL] fail: failed" in render_human(report)


def test_doctor_failure_inventory_is_stable(tmp_path: Path) -> None:
    (tmp_path / "docs").mkdir()
    (tmp_path / "config").mkdir()
    (tmp_path / "docs/CURRENT_PHASE.md").write_text("not active\n", encoding="utf-8")
    (tmp_path / ".env.example").write_text("TOKEN=obvious-secret\n", encoding="utf-8")
    (tmp_path / "config/base.yaml").write_text(
        "external: 'C:\\Outside\\runtime'\n", encoding="utf-8"
    )
    (tmp_path / "unexpected.duckdb").write_bytes(b"not a database")
    report = build_report(collect_checks(tmp_path))
    assert len(report.checks) == 36
    assert report.exit_code == 1
    assert report.counts["FAIL"] >= 20
    assert [check.identifier for check in report.checks][-1] == "config.runtime_paths"


def test_doctor_is_read_only_and_does_not_use_network(monkeypatch: pytest.MonkeyPatch) -> None:
    before = _tracked_hashes()

    def deny_network(*args: object, **kwargs: object) -> None:
        raise AssertionError(f"network call attempted: {args!r} {kwargs!r}")

    monkeypatch.setattr(socket, "create_connection", deny_network)
    report = run_doctor(access_mode=DoctorAccessMode.OFFLINE_NO_PROTECTED_DATA)
    after = _tracked_hashes()
    assert report.exit_code == 0
    assert after == before


def test_offline_doctor_does_not_change_scanned_control_tree() -> None:
    before = scan_project_tree(ROOT, access_mode=DoctorAccessMode.OFFLINE_NO_PROTECTED_DATA)
    run_doctor(access_mode=DoctorAccessMode.OFFLINE_NO_PROTECTED_DATA)
    after = scan_project_tree(ROOT, access_mode=DoctorAccessMode.OFFLINE_NO_PROTECTED_DATA)
    assert before.artifacts == after.artifacts
    protected = tuple(
        os.path.normcase(os.path.abspath(path))
        for path in (ROOT / "data/raw", ROOT / "data/private")
    )
    assert all(
        not any(
            os.path.normcase(os.path.abspath(artifact)).startswith(boundary + os.sep)
            for boundary in protected
        )
        for artifact in after.artifacts
    )
    assert before.errors == after.errors == ()


def test_doctor_confirms_no_git_remote() -> None:
    report = run_doctor(access_mode=DoctorAccessMode.OFFLINE_NO_PROTECTED_DATA)
    remote_checks = {
        check.identifier: check.status
        for check in report.checks
        if check.identifier in {"git.remote", "git.remote_confirmed"}
    }
    assert remote_checks == {
        "git.remote": CheckStatus.PASS,
        "git.remote_confirmed": CheckStatus.PASS,
    }


def test_normal_project_scan_has_no_reparse_or_error(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    scan = scan_project_tree(root)
    assert scan.artifacts == ()
    assert scan.reparse_entries == ()
    assert scan.errors == ()


def test_simulated_reparse_directory_is_reported_and_not_traversed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    linked = root / "data/linked"
    linked.mkdir(parents=True)
    hidden_artifact = linked / "external.duckdb"
    hidden_artifact.write_bytes(b"must not be inspected")
    original_lstat = os.lstat
    original_listdir = os.listdir

    def fake_lstat(path: os.PathLike[str] | str) -> os.stat_result | SimpleNamespace:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(linked)):
            actual = original_lstat(path)
            return SimpleNamespace(
                st_mode=stat.S_IFDIR,
                st_dev=actual.st_dev,
                st_ino=actual.st_ino,
                st_file_attributes=getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400),
            )
        return original_lstat(path)

    def guarded_listdir(path: os.PathLike[str] | str) -> list[str]:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(linked)):
            raise AssertionError("scanner traversed a simulated reparse directory")
        return original_listdir(path)

    monkeypatch.setattr(os, "lstat", fake_lstat)
    monkeypatch.setattr(os, "listdir", guarded_listdir)
    scan = scan_project_tree(root)
    assert scan.reparse_entries == (linked,)
    assert hidden_artifact not in scan.artifacts
    assert scan.errors == ()


def test_scan_error_fails_doctor_closed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = create_governed_root(tmp_path / "project")
    blocked = root / "data"
    blocked.mkdir()
    original_listdir = os.listdir

    def fail_blocked_listdir(path: os.PathLike[str] | str) -> list[str]:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(blocked)):
            raise PermissionError("synthetic scan denial")
        return original_listdir(path)

    monkeypatch.setattr(os, "listdir", fail_blocked_listdir)
    scan = scan_project_tree(root)
    assert len(scan.errors) == 1
    assert scan.artifacts == ()

    monkeypatch.setattr("mrie.doctor.scan_project_tree", lambda _root, **_kwargs: scan)
    report = run_doctor(root)
    statuses = {check.identifier: check.status for check in report.checks}
    assert statuses["root.scan"] == CheckStatus.FAIL
    assert statuses["data.scope"] == CheckStatus.FAIL


def test_runtime_reparse_produces_doctor_fail(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    synthetic = ProjectScan((), (root / "data/linked",), ())
    monkeypatch.setattr("mrie.doctor.scan_project_tree", lambda _root, **_kwargs: synthetic)
    report = run_doctor(root)
    statuses = {check.identifier: check.status for check in report.checks}
    assert statuses["root.runtime_reparse"] == CheckStatus.FAIL
    assert statuses["data.scope"] == CheckStatus.FAIL


def test_data_artifact_in_normal_directory_is_detected(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    artifact = root / "data/raw/observation.parquet"
    artifact.parent.mkdir(parents=True)
    artifact.write_bytes(b"synthetic test artifact")
    scan = scan_project_tree(root)
    assert scan.artifacts == (artifact,)
    assert scan.errors == ()


@pytest.mark.parametrize(
    "relative",
    ["data/.venv/hidden.parquet", "data/nested/.git/hidden.duckdb"],
)
def test_root_only_skip_names_do_not_hide_nested_data_artifacts(
    tmp_path: Path,
    relative: str,
) -> None:
    root = create_governed_root(tmp_path / "project")
    artifact = root / relative
    artifact.parent.mkdir(parents=True)
    artifact.write_bytes(b"synthetic hidden artifact")

    scan = scan_project_tree(root)

    assert scan.artifacts == (artifact,)
    assert scan.errors == ()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only retained doctor provenance test")
def test_doctor_never_passes_data_scope_with_post_scan_artifact_insertion(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from mrie import doctor as doctor_module

    root = _create_synthetic_doctor_root(tmp_path / "project")
    raw = root / "data/raw"
    raw.mkdir()
    late_artifact = raw / "late.parquet"
    real_read_database_status = read_database_status
    insertion_attempted = False
    insertion_succeeded = False
    insertion_error: OSError | None = None

    def racing_database_status(path: Path, governed_root: Path) -> object:
        nonlocal insertion_attempted, insertion_succeeded, insertion_error
        insertion_attempted = True
        try:
            late_artifact.write_bytes(b"late artifact")
        except OSError as exc:
            insertion_error = exc
        else:
            insertion_succeeded = True
        return real_read_database_status(path, governed_root)

    monkeypatch.setattr(doctor_module, "read_database_status", racing_database_status)
    report = build_report(collect_checks(root))
    statuses = {check.identifier: check.status for check in report.checks}

    assert insertion_attempted is True
    if insertion_succeeded:
        assert statuses["root.scan"] == CheckStatus.FAIL
        assert statuses["data.scope"] == CheckStatus.FAIL
        late_artifact.unlink()
    else:
        assert insertion_error is not None
        assert getattr(insertion_error, "winerror", None) in {5, 32, 33}
        assert statuses["root.scan"] == CheckStatus.PASS
        assert statuses["data.scope"] == CheckStatus.PASS


@pytest.mark.skipif(os.name != "nt", reason="Windows-only directory-junction test")
def test_real_windows_junction_is_detected_and_not_traversed(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    runtime = root / "data"
    runtime.mkdir()
    external_target = tmp_path / "synthetic-external-target"
    external_target.mkdir()
    external_artifact = external_target / "outside.duckdb"
    external_artifact.write_bytes(b"must remain uninspected")
    junction = runtime / "junction"
    completed = subprocess.run(
        ["cmd.exe", "/c", "mklink", "/J", str(junction), str(external_target)],
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        pytest.fail(
            "Windows junction creation failed: "
            f"stdout={completed.stdout.strip()!r}; stderr={completed.stderr.strip()!r}"
        )
    scan = scan_project_tree(root)
    assert junction in scan.reparse_entries
    assert external_artifact not in scan.artifacts
    assert scan.errors == ()
    with pytest.raises(ReparsePointError):
        resolve_project_path(junction / "outside.duckdb", root)


@pytest.mark.skipif(os.name != "nt", reason="Windows-only directory-lock race test")
def test_project_scan_holds_ancestor_against_replacement_during_listing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    ancestor = root / "data"
    current = ancestor / "nested"
    current.mkdir(parents=True)
    (current / "inside.txt").write_text("inside\n", encoding="utf-8")
    displaced = root / "data-displaced"
    original_listdir = os.listdir
    attempted = False
    replacement_error: OSError | None = None

    def racing_listdir(path: os.PathLike[str] | str) -> list[str]:
        nonlocal attempted, replacement_error
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(current)):
            attempted = True
            try:
                os.rename(ancestor, displaced)
            except OSError as exc:
                replacement_error = exc
            else:
                pytest.fail("scanner ancestor was replaceable while its chain was held")
        return original_listdir(path)

    monkeypatch.setattr(os, "listdir", racing_listdir)
    scan = scan_project_tree(root)
    assert attempted is True
    assert replacement_error is not None
    assert getattr(replacement_error, "winerror", None) in {5, 32, 33}
    assert scan.errors == ()
    assert ancestor.is_dir()
    assert not displaced.exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only scan-root lock test")
def test_project_scan_holds_scan_root_against_replacement_during_listing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    (root / "data").mkdir()
    displaced = tmp_path / "project-displaced"
    original_listdir = os.listdir
    attempted = False
    replacement_error: OSError | None = None

    def racing_listdir(path: os.PathLike[str] | str) -> list[str]:
        nonlocal attempted, replacement_error
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(root)):
            attempted = True
            try:
                os.rename(root, displaced)
            except OSError as exc:
                replacement_error = exc
            else:
                pytest.fail("scan root was replaceable while its handle was held")
        return original_listdir(path)

    monkeypatch.setattr(os, "listdir", racing_listdir)
    scan = scan_project_tree(root)
    assert attempted is True
    assert replacement_error is not None
    assert getattr(replacement_error, "winerror", None) in {5, 32, 33}
    assert scan.errors == ()
    assert root.is_dir()
    assert not displaced.exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only import-tree inventory race test")
def test_import_tree_scan_detects_nested_insertion_after_subtree_was_scanned(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    import_root = root / ".venv"
    trigger = import_root / "a-trigger"
    scanned = import_root / "z-scanned-first"
    trigger.mkdir(parents=True)
    scanned.mkdir()
    (scanned / "existing.py").write_text("VALUE = 1\n", encoding="utf-8")
    original_listdir = os.listdir
    inserted = False

    def racing_listdir(path: os.PathLike[str] | str) -> list[str]:
        nonlocal inserted
        if not inserted and os.path.normcase(os.path.abspath(path)) == os.path.normcase(
            os.path.abspath(trigger)
        ):
            (scanned / "late_inserted.py").write_text("VALUE = 2\n", encoding="utf-8")
            inserted = True
        return original_listdir(path)

    monkeypatch.setattr(os, "listdir", racing_listdir)
    reparses, errors = _scan_import_tree_for_reparse(import_root, root)

    assert inserted is True
    assert reparses == ()
    assert len(errors) == 1
    assert "Cannot scan import path" in errors[0]


@pytest.mark.skipif(os.name != "nt", reason="Windows-only import-tree inventory race test")
def test_import_tree_scan_detects_file_replacement_after_subtree_was_scanned(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    import_root = root / ".venv"
    trigger = import_root / "a-trigger"
    scanned = import_root / "z-scanned-first"
    trigger.mkdir(parents=True)
    scanned.mkdir()
    existing = scanned / "existing.py"
    existing.write_text("VALUE = 1\n", encoding="utf-8")
    original_listdir = os.listdir
    replaced = False

    def racing_listdir(path: os.PathLike[str] | str) -> list[str]:
        nonlocal replaced
        if not replaced and os.path.normcase(os.path.abspath(path)) == os.path.normcase(
            os.path.abspath(trigger)
        ):
            existing.unlink()
            existing.write_text("VALUE = 2\n", encoding="utf-8")
            replaced = True
        return original_listdir(path)

    monkeypatch.setattr(os, "listdir", racing_listdir)
    reparses, errors = _scan_import_tree_for_reparse(import_root, root)

    assert replaced is True
    assert reparses == ()
    assert len(errors) == 1
    assert "Cannot scan import path" in errors[0]


@pytest.mark.skipif(os.name != "nt", reason="Windows-only project-tree inventory race test")
def test_project_scan_detects_artifact_inserted_after_subtree_was_scanned(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    trigger = root / "a-trigger"
    scanned = root / "z-scanned-first"
    trigger.mkdir()
    scanned.mkdir()
    (scanned / "existing.txt").write_text("existing\n", encoding="utf-8")
    original_listdir = os.listdir
    inserted = False

    def racing_listdir(path: os.PathLike[str] | str) -> list[str]:
        nonlocal inserted
        if not inserted and os.path.normcase(os.path.abspath(path)) == os.path.normcase(
            os.path.abspath(trigger)
        ):
            (scanned / "late.duckdb").write_bytes(b"late artifact")
            inserted = True
        return original_listdir(path)

    monkeypatch.setattr(os, "listdir", racing_listdir)
    scan = scan_project_tree(root)

    assert inserted is True
    assert scan.artifacts == ()
    assert len(scan.errors) == 1
    assert "Cannot scan" in scan.errors[0]


@pytest.mark.skipif(os.name != "nt", reason="Windows-only nested-reparse test")
def test_doctor_rejects_nested_project_venv_reparse(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _create_synthetic_doctor_root(tmp_path / "project")
    interpreter = root / ".venv/Scripts/python.exe"
    interpreter.parent.mkdir(parents=True)
    interpreter.write_bytes(b"synthetic interpreter")
    library = root / ".venv/Lib"
    library.mkdir()
    site_packages = library / "site-packages"
    site_packages.mkdir()
    external = tmp_path / "external-site-packages"
    external.mkdir()
    linked_distribution = site_packages / "yfinance-1.7.0.dist-info"
    try:
        os.symlink(external, linked_distribution, target_is_directory=True)
    except OSError as exc:
        if getattr(exc, "winerror", None) == 1314:
            pytest.skip("Windows symbolic-link privilege is unavailable (WinError 1314).")
        raise

    monkeypatch.setattr(sys, "executable", str(interpreter))
    monkeypatch.setattr(sys, "path", [str(site_packages)])
    monkeypatch.setattr(
        "mrie.doctor.installed_yfinance_version",
        lambda _root=None: pytest.fail("unsafe package metadata probe was called"),
    )
    report = build_report(collect_checks(root))
    statuses = {check.identifier: check.status for check in report.checks}
    assert statuses["python.executable"] == CheckStatus.FAIL


def test_python_environment_holds_venv_inventory_through_version_probe(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from mrie import doctor as doctor_module

    root = create_governed_root(tmp_path / "project")
    interpreter = root / ".venv/Scripts/python.exe"
    interpreter.parent.mkdir(parents=True)
    interpreter.write_bytes(b"synthetic interpreter")
    site_packages = root / ".venv/Lib/site-packages"
    site_packages.mkdir(parents=True)
    real_hold = hold_governed_directory_inventory
    venv_guard_depth = 0

    @contextmanager
    def tracking_inventory(
        path: str | Path,
        governed_root: Path,
        *,
        recursive: bool = False,
        skip_root_directory_names: Collection[str] = (),
    ) -> Iterator[tuple[GovernedDirectoryEntry, ...]]:
        nonlocal venv_guard_depth
        is_venv_guard = os.path.normcase(os.path.abspath(path)) == os.path.normcase(
            os.path.abspath(root / ".venv")
        )
        with real_hold(
            path,
            governed_root,
            recursive=recursive,
            skip_root_directory_names=skip_root_directory_names,
        ) as entries:
            if is_venv_guard:
                venv_guard_depth += 1
            try:
                yield entries
            finally:
                if is_venv_guard:
                    venv_guard_depth -= 1

    def guarded_version_probe(_root: Path | None = None) -> str:
        assert venv_guard_depth == 1
        return "1.7.0"

    monkeypatch.setattr(sys, "executable", str(interpreter))
    monkeypatch.setattr(sys, "path", [str(site_packages)])
    monkeypatch.setattr(doctor_module, "hold_governed_directory_inventory", tracking_inventory)
    monkeypatch.setattr(doctor_module, "installed_yfinance_version", guarded_version_probe)

    inside, paths_safe, client_version = doctor_module._assess_python_environment(root)

    assert inside is True
    assert paths_safe is True
    assert client_version == "1.7.0"
    assert venv_guard_depth == 0


@pytest.mark.skipif(os.name != "nt", reason="Windows-only doctor inventory race test")
def test_python_environment_blocks_or_detects_junction_inserted_during_version_probe(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from mrie import doctor as doctor_module

    root = create_governed_root(tmp_path / "project")
    interpreter = root / ".venv/Scripts/python.exe"
    interpreter.parent.mkdir(parents=True)
    interpreter.write_bytes(b"synthetic interpreter")
    site_packages = root / ".venv/Lib/site-packages"
    watched = site_packages / "z-scanned-first"
    watched.mkdir(parents=True)
    external = tmp_path / "external-junction-target"
    external.mkdir()
    late_junction = watched / "late-junction"
    attempted = False
    created = False

    def racing_version_probe(_root: Path | None = None) -> str:
        nonlocal attempted, created
        attempted = True
        completed = subprocess.run(
            ["cmd.exe", "/c", "mklink", "/J", str(late_junction), str(external)],
            check=False,
            capture_output=True,
            text=True,
        )
        created = completed.returncode == 0
        return "1.7.0"

    monkeypatch.setattr(sys, "executable", str(interpreter))
    monkeypatch.setattr(sys, "path", [str(site_packages)])
    monkeypatch.setattr(doctor_module, "installed_yfinance_version", racing_version_probe)

    inside, paths_safe, client_version = doctor_module._assess_python_environment(root)

    assert attempted is True
    assert inside is True
    if created:
        assert paths_safe is False
        assert client_version is None
    else:
        assert not late_junction.exists()
        assert paths_safe is True
        assert client_version == "1.7.0"


def _write_path_probe(root: Path, value: str) -> None:
    (root / "config/base.yaml").write_text(f"path: '{value}'\n", encoding="utf-8")
    (root / ".env.example").write_text("# empty safe example\n", encoding="utf-8")


def test_configuration_text_path_check_accepts_root_and_true_child(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    _write_path_probe(root, str(root))
    assert _configuration_has_external_path(root) is False
    _write_path_probe(root, str(root / "data/raw"))
    assert _configuration_has_external_path(root) is False


def test_configuration_text_path_check_rejects_prefix_sibling_drive_and_unc(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    for external in (f"{root} - Copy", r"Z:\outside", r"\\server\share\outside"):
        _write_path_probe(root, external)
        assert _configuration_has_external_path(root) is True


@pytest.mark.parametrize(
    ("relative", "expected_failure"),
    [
        ("requirements.lock", "lock.sha256"),
        ("docs/manifests/phase3b_dependency_lock.md", "lock.sha256"),
        (".env.example", "secrets.examples"),
        ("config/base.yaml", "config.valid"),
        ("config/sources/yfinance.v1.yaml", "source.mapping"),
        ("docs/CURRENT_PHASE.md", "phase.current"),
    ],
)
def test_doctor_rejects_simulated_reparse_governed_inputs_before_open(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    relative: str,
    expected_failure: str,
) -> None:
    root = _create_synthetic_doctor_root(tmp_path / "project")
    governed = root / relative
    sentinel = "EXTERNAL_SYNTHETIC_SENTINEL_51c8"
    governed.write_text(sentinel, encoding="utf-8")
    original_lstat = os.lstat
    original_open = os.open
    governed_opened = False

    def fake_lstat(path: os.PathLike[str] | str) -> os.stat_result | SimpleNamespace:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(governed)):
            actual = original_lstat(path)
            return SimpleNamespace(
                st_mode=stat.S_IFREG,
                st_dev=actual.st_dev,
                st_ino=actual.st_ino,
                st_file_attributes=getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400),
            )
        return original_lstat(path)

    def guarded_open(path: os.PathLike[str] | str, flags: int, mode: int = 0o777) -> int:
        nonlocal governed_opened
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(governed)):
            governed_opened = True
            raise AssertionError("unsafe governed input was opened")
        return original_open(path, flags, mode)

    monkeypatch.setattr(os, "lstat", fake_lstat)
    monkeypatch.setattr(os, "open", guarded_open)
    report = build_report(collect_checks(root))
    statuses = {check.identifier: check.status for check in report.checks}
    assert report.exit_code == 1
    assert statuses["files.governed_safe"] == CheckStatus.FAIL
    assert statuses[expected_failure] == CheckStatus.FAIL
    assert governed_opened is False
    assert sentinel not in report.to_json()


def test_linked_lockfile_is_rejected_before_hashing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _create_synthetic_doctor_root(tmp_path / "project")
    lock_path = root / "requirements.lock"
    original_lstat = os.lstat

    def fake_lstat(path: os.PathLike[str] | str) -> os.stat_result | SimpleNamespace:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(lock_path)):
            actual = original_lstat(path)
            return SimpleNamespace(
                st_mode=stat.S_IFREG,
                st_dev=actual.st_dev,
                st_ino=actual.st_ino,
                st_file_attributes=getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400),
            )
        return original_lstat(path)

    def forbidden_hash(_payload: bytes) -> object:
        raise AssertionError("linked lockfile reached SHA-256")

    monkeypatch.setattr(os, "lstat", fake_lstat)
    monkeypatch.setattr("mrie.doctor.hashlib.sha256", forbidden_hash)
    report = build_report(collect_checks(root))
    statuses = {check.identifier: check.status for check in report.checks}
    assert statuses["lock.sha256"] == CheckStatus.FAIL


def test_linked_manifest_is_rejected_before_parsing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _create_synthetic_doctor_root(tmp_path / "project")
    manifest = root / "docs/manifests/phase3b_dependency_lock.md"
    original_lstat = os.lstat

    def fake_lstat(path: os.PathLike[str] | str) -> os.stat_result | SimpleNamespace:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(manifest)):
            actual = original_lstat(path)
            return SimpleNamespace(
                st_mode=stat.S_IFREG,
                st_dev=actual.st_dev,
                st_ino=actual.st_ino,
                st_file_attributes=getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400),
            )
        return original_lstat(path)

    def forbidden_parse(*args: object, **kwargs: object) -> object:
        raise AssertionError(f"linked manifest was parsed: {args!r} {kwargs!r}")

    monkeypatch.setattr(os, "lstat", fake_lstat)
    monkeypatch.setattr("mrie.doctor.re.search", forbidden_parse)
    with pytest.raises(GovernedFileError) as exc_info:
        _manifest_lock_hash(root)
    assert "Unsafe governed file" in str(exc_info.value)


def test_manifest_hash_missing_or_malformed_fails_clearly(tmp_path: Path) -> None:
    root = _create_synthetic_doctor_root(tmp_path / "project")
    manifest = root / "docs/manifests/phase3b_dependency_lock.md"
    manifest.unlink()
    with pytest.raises(GovernedFileError, match="Unsafe governed file"):
        _manifest_lock_hash(root)
    manifest.write_text("**Lockfile SHA-256:** `not-a-hash`\n", encoding="utf-8")
    with pytest.raises(GovernedFileError, match="no valid lockfile") as exc_info:
        _manifest_lock_hash(root)
    assert "Checkpoint 3B dependency manifest" in str(exc_info.value)
    assert "Phase 1A" not in str(exc_info.value)


def test_doctor_rejects_invalid_source_mapping_without_value_leak(tmp_path: Path) -> None:
    root = _create_synthetic_doctor_root(tmp_path / "project")
    sentinel = "SOURCE_MAPPING_SENTINEL_31f6"
    (root / "config/sources/yfinance.v1.yaml").write_text(
        f"provider_id: wrong\nunexpected: {sentinel}\n",
        encoding="utf-8",
    )

    report = build_report(collect_checks(root))
    statuses = {check.identifier: check.status for check in report.checks}
    assert statuses["files.governed_safe"] == CheckStatus.PASS
    assert statuses["source.mapping"] == CheckStatus.FAIL
    assert statuses["source.client_version"] == CheckStatus.FAIL
    assert sentinel not in report.to_json()


def test_doctor_rejects_incompatible_installed_yfinance(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _create_synthetic_doctor_root(tmp_path / "project")

    def incompatible_client() -> str:
        raise SourceConfigurationError("synthetic incompatible client")

    monkeypatch.setattr("mrie.doctor.installed_yfinance_version", incompatible_client)
    report = build_report(collect_checks(root))
    checks = {check.identifier: check for check in report.checks}
    assert checks["source.mapping"].status == CheckStatus.PASS
    assert checks["source.client_version"].status == CheckStatus.FAIL
    assert "synthetic incompatible client" not in report.to_json()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only governed-file junction test")
def test_doctor_rejects_base_yaml_through_real_windows_junction(tmp_path: Path) -> None:
    root = _create_synthetic_doctor_root(tmp_path / "project")
    config = root / "config"
    base_text = (config / "base.yaml").read_text(encoding="utf-8")
    mapping_text = (config / "sources/yfinance.v1.yaml").read_text(encoding="utf-8")
    (config / "base.yaml").unlink()
    (config / "sources/yfinance.v1.yaml").unlink()
    (config / "sources").rmdir()
    config.rmdir()
    external_target = tmp_path / "synthetic-external-config"
    external_target.mkdir()
    (external_target / "sources").mkdir()
    (external_target / "sources/yfinance.v1.yaml").write_text(mapping_text, encoding="utf-8")
    sentinel = "EXTERNAL_JUNCTION_SENTINEL_0db9"
    (external_target / "base.yaml").write_text(
        f"{base_text}\n# {sentinel}\n",
        encoding="utf-8",
    )
    completed = subprocess.run(
        ["cmd.exe", "/c", "mklink", "/J", str(config), str(external_target)],
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        pytest.fail(
            "Windows junction creation failed: "
            f"stdout={completed.stdout.strip()!r}; stderr={completed.stderr.strip()!r}"
        )
    report = build_report(collect_checks(root))
    statuses = {check.identifier: check.status for check in report.checks}
    assert report.exit_code == 1
    assert statuses["files.governed_safe"] == CheckStatus.FAIL
    assert statuses["config.valid"] == CheckStatus.FAIL
    assert sentinel not in report.to_json()
