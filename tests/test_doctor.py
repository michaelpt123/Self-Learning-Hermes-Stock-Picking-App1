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

import mrie.doctor as doctor_module
from mrie.doctor import (
    CURRENT_CANDIDATE_42_FREEZE_DATE_ANCHOR,
    CURRENT_CANDIDATE_56_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_57_OUTCOME_ANCHOR,
    CURRENT_CANDIDATE_58_REJECTION_ANCHOR,
    CURRENT_CANDIDATE_78_LIFECYCLE_ANCHOR,
    CURRENT_CANDIDATE_79_LIFECYCLE_ANCHOR,
    CURRENT_CHECKPOINT,
    CURRENT_PHASE3D_ASSURANCE_ANCHOR,
    CURRENT_PHASE3D_AUTHORIZATION_ANCHOR,
    CURRENT_PHASE3D_DESTINATION_BOUNDARY_ANCHOR,
    CURRENT_PHASE3D_LIFECYCLE_ANCHOR,
    CURRENT_PHASE3D_STATE,
    CURRENT_PHASE_DOCUMENT_BYTES,
    CURRENT_PHASE_DOCUMENT_SHA256,
    CURRENT_PHASE_FORBIDDEN_DYNAMIC_LABELS,
    CURRENT_PHASE_HISTORICAL_CANDIDATE_ANCHORS,
    CURRENT_PHASE_STATUS,
    CURRENT_PHASE_SUBSTRING,
    OFFLINE_PROTECTED_DIRECTORY_PATHS,
    RULE76_PREDECESSOR_LIFECYCLE_ANCHOR,
    RULE80_ACCEPTED_LIFECYCLE_ANCHOR,
    RULE80_ACCEPTED_PHASE_STATUS,
    RULE80_STATIC_INTEGRATION_ACCEPTANCE_ANCHOR,
    RULE80_STATIC_INTEGRATION_AUTHORIZATION_ANCHOR,
    RULE81_ACCEPTED_LIFECYCLE_ANCHOR,
    RULE81_ACCEPTED_PHASE_STATUS,
    RULE81_STATIC_INTEGRATION_ACCEPTANCE_ANCHOR,
    RULE81_STATIC_INTEGRATION_AUTHORIZATION_ANCHOR,
    TRUSTED_SYNTHETIC_ACCEPTED_DESIGN_BYTES,
    TRUSTED_SYNTHETIC_ACCEPTED_DESIGN_PATH,
    TRUSTED_SYNTHETIC_ACCEPTED_DESIGN_SHA256,
    TRUSTED_SYNTHETIC_ALLOWED_MODE,
    TRUSTED_SYNTHETIC_ASSURANCE_PROFILE,
    TRUSTED_SYNTHETIC_DATA_BEARING_PROFILE,
    TRUSTED_SYNTHETIC_PROCESS_TREE_DISCLOSURES,
    TRUSTED_SYNTHETIC_REQUIRED_DISCLOSURES,
    TRUSTED_SYNTHETIC_STATIC_ASSURANCE_FIELDS,
    TRUSTED_SYNTHETIC_STATIC_BLOCKERS,
    TRUSTED_SYNTHETIC_STATIC_RESULT,
    TRUSTED_SYNTHETIC_SUCCESS_RESULT,
    CheckStatus,
    DoctorAccessMode,
    DoctorCheck,
    DoctorGitBinding,
    ProjectScan,
    _configuration_has_external_path,
    _current_phase_semantics_are_consistent,
    _current_phase_state,
    _manifest_lock_hash,
    _normalize_git_executable,
    _scan_import_tree_for_reparse,
    build_report,
    collect_checks,
    render_human,
    run_doctor,
    scan_project_tree,
)
from mrie.errors import DoctorError, GovernedFileError, ReparsePointError, SourceConfigurationError
from mrie.paths import (
    GovernedDirectoryEntry,
    hold_governed_directory_inventory,
    resolve_project_path,
)
from mrie.warehouse import migrate_database, read_database_status
from tests.support import create_governed_root

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_OFFLINE_PROTECTED_DIRECTORY_PATHS = (
    "data",
    "private",
    "logs",
    "models",
    "reports",
)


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
    for name in (
        *EXPECTED_OFFLINE_PROTECTED_DIRECTORY_PATHS,
        "scripts",
        "src",
        "tasks",
        "tests",
    ):
        (root / name).mkdir(exist_ok=True)
    database = root / "data/warehouse/mrie.duckdb"
    database.parent.mkdir()
    migrate_database(database, root)
    return root


def test_doctor_success_and_json_schema() -> None:
    report = run_doctor(access_mode=DoctorAccessMode.OFFLINE_NO_PROTECTED_DATA)
    payload = json.loads(report.to_json())
    assert report.exit_code == 0
    assert len(report.checks) == 36
    assert payload["tool_version"] == "0.1.0a0"
    assert payload["current_checkpoint"] == CURRENT_CHECKPOINT
    assert payload["access_mode"] == "OFFLINE_NO_PROTECTED_DATA"
    assert payload["git_executable_binding"] == "AMBIENT_PATH_UNBOUND"
    assert payload["runtime_evidence_eligibility"] == (
        "INELIGIBLE_FOR_TRUSTED_SYNTHETIC_RUNTIME_EVIDENCE"
    )
    assert payload["overall_status"] == "PASS"
    assert payload["trusted_synthetic_static_contract"] == dict(
        TRUSTED_SYNTHETIC_STATIC_ASSURANCE_FIELDS
    )
    assert payload["trusted_synthetic_static_contract"]["runtime_result"] == (
        TRUSTED_SYNTHETIC_STATIC_RESULT
    )
    assert payload["counts"]["FAIL"] == 0
    assert set(payload) == {
        "tool_version",
        "current_checkpoint",
        "access_mode",
        "git_executable_binding",
        "runtime_evidence_eligibility",
        "overall_status",
        "trusted_synthetic_static_contract",
        "counts",
        "checks",
    }
    rendered = render_human(report)
    assert "Access mode: OFFLINE_NO_PROTECTED_DATA" in rendered
    assert "Git executable binding: AMBIENT_PATH_UNBOUND" in rendered
    assert (
        "Runtime evidence eligibility: INELIGIBLE_FOR_TRUSTED_SYNTHETIC_RUNTIME_EVIDENCE"
    ) in rendered
    for name, value in TRUSTED_SYNTHETIC_STATIC_ASSURANCE_FIELDS:
        expected_value = str(value).lower() if isinstance(value, bool) else value
        assert f"{name}={expected_value}" in rendered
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
    assert checks["source.mapping"]["status"] == "INFO"
    assert checks["source.client_version"]["status"] == "INFO"
    assert checks["phase.current"]["status"] == "PASS"
    assert CURRENT_PHASE_STATUS in checks["phase.current"]["explanation"]
    assert f"lifecycle state: {CURRENT_PHASE3D_STATE}." in checks["phase.current"]["explanation"]


def test_trusted_synthetic_static_contract_is_exact_and_nonsecurity_only() -> None:
    assert CURRENT_CHECKPOINT == "PHASE_3D_PROJECT_LOCAL_RUNTIME_SUPPLY_DESIGN"
    assert CURRENT_PHASE_STATUS == (
        "PROJECT_LOCAL_RUNTIME_SUPPLY_DESIGN_CANDIDATE / "
        "PENDING_FRESH_INDEPENDENT_REVIEW / DOCUMENTATION_ONLY / STATIC_ONLY / "
        "RULE81_GATE_STATIC_INTEGRATION_ACCEPTED / RULE81_INDEPENDENT_REVIEW_APPROVED / "
        "GATE_REPIN_REQUIRED / GATE_UNEXECUTED / "
        "RUNTIME_INPUT_UNSET / POWERSHELL7_UNAVAILABLE / EXTERNAL_GIT_CLOSURE_UNSET / "
        "RUNTIME_SUPPLY_INTAKE_UNAUTHORIZED / PROVISIONING_UNAUTHORIZED / "
        "RULE71_ENTRYPOINT_NOT_EXECUTABLE / RUNTIME_EVIDENCE_NOT_PRODUCED / "
        "EXECUTION_UNAUTHORIZED / AUTHORIZED_REPRODUCTION_DORMANT / NO_TIER_1_AUTHORITY"
    )
    assert RULE81_ACCEPTED_PHASE_STATUS.startswith(
        "TRUSTED_SYNTHETIC_NO_PROTECTED_DATA_GATE_STATIC_INTEGRATION_ACCEPTED / "
    )
    assert RULE80_ACCEPTED_PHASE_STATUS.startswith(
        "TRUSTED_SYNTHETIC_REHEARSAL_STATIC_INTEGRATION_ACCEPTED / "
    )
    assert TRUSTED_SYNTHETIC_ASSURANCE_PROFILE == "TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1"
    assert TRUSTED_SYNTHETIC_ALLOWED_MODE == "REHEARSAL"
    assert TRUSTED_SYNTHETIC_SUCCESS_RESULT == "PASS_SYNTHETIC_NONSECURITY"
    assert TRUSTED_SYNTHETIC_DATA_BEARING_PROFILE == "EXACT_DATA_BEARING_CONTAINMENT_V1"
    assert OFFLINE_PROTECTED_DIRECTORY_PATHS == EXPECTED_OFFLINE_PROTECTED_DIRECTORY_PATHS
    assert TRUSTED_SYNTHETIC_ACCEPTED_DESIGN_PATH == (
        "docs/PHASE_3D_TRUSTED_SYNTHETIC_REHEARSAL_ASSURANCE_REVISION.md"
    )
    assert TRUSTED_SYNTHETIC_ACCEPTED_DESIGN_BYTES == 25_715
    assert TRUSTED_SYNTHETIC_ACCEPTED_DESIGN_SHA256 == (
        "538CA94350C6ECF1218A990856452DBDF2E5F6CC04DB6C42DCD528CB694E0154"
    )
    assert TRUSTED_SYNTHETIC_PROCESS_TREE_DISCLOSURES == (
        "process_tree_containment=WINDOWS_JOB_OBJECT_ENFORCED",
        "process_tree_containment=UNPROVABLE",
    )
    static_assurance = dict(TRUSTED_SYNTHETIC_STATIC_ASSURANCE_FIELDS)
    assert static_assurance["process_tree_containment"] == "UNPROVABLE"
    assert static_assurance["runtime_result"] == "RUNTIME_EVIDENCE_NOT_PRODUCED"
    assert (
        tuple(
            f"{name}={str(value).lower() if isinstance(value, bool) else value}"
            for name, value in TRUSTED_SYNTHETIC_STATIC_ASSURANCE_FIELDS
            if name not in {"process_tree_containment", "runtime_result"}
        )
        == TRUSTED_SYNTHETIC_REQUIRED_DISCLOSURES
    )
    assert all(
        f"`{disclosure}`" in CURRENT_PHASE3D_ASSURANCE_ANCHOR
        for disclosure in TRUSTED_SYNTHETIC_REQUIRED_DISCLOSURES
    )
    assert all(blocker in CURRENT_PHASE_STATUS for blocker in TRUSTED_SYNTHETIC_STATIC_BLOCKERS)
    assert "process_tree_containment=WINDOWS_JOB_OBJECT_ENFORCED" not in CURRENT_PHASE_STATUS
    assert "complete Rule 74 provider requirement" in CURRENT_PHASE3D_ASSURANCE_ANCHOR


def test_doctor_rejects_phase_without_current_phase3d_governance_anchors(
    tmp_path: Path,
) -> None:
    root = _create_synthetic_doctor_root(tmp_path / "project")
    (root / "docs/CURRENT_PHASE.md").write_text(
        "**Active checkpoint:** `PHASE_3D_PROJECT_LOCAL_RUNTIME_SUPPLY_DESIGN`.\n",
        encoding="utf-8",
    )

    checks = {check.identifier: check for check in collect_checks(root)}

    assert checks["phase.current"].status is CheckStatus.FAIL
    assert "Phase 3D project-local runtime-supply design" in (checks["phase.current"].explanation)
    assert "Rule 82 authorization" in checks["phase.current"].explanation
    assert "accepted Rule 81 lifecycle, authorization, and acceptance" in (
        checks["phase.current"].explanation
    )
    assert "accepted Rule 80 lifecycle and acceptance" in checks["phase.current"].explanation
    assert "Rule 79 acceptance" in checks["phase.current"].explanation
    assert "Candidate 79 rejection" in checks["phase.current"].explanation
    assert "Candidate 78 retirement" in checks["phase.current"].explanation
    assert "Candidate 78-and-earlier historical evidence anchors" in (
        checks["phase.current"].explanation
    )


def test_doctor_phase3d_template_matches_committed_current_phase() -> None:
    current_phase_bytes = (ROOT / "docs/CURRENT_PHASE.md").read_bytes()
    current_phase = current_phase_bytes.decode("utf-8")
    lines = current_phase.splitlines()

    for anchor in (
        CURRENT_PHASE_SUBSTRING,
        RULE76_PREDECESSOR_LIFECYCLE_ANCHOR,
        CURRENT_PHASE3D_LIFECYCLE_ANCHOR,
        RULE81_ACCEPTED_LIFECYCLE_ANCHOR,
        RULE80_ACCEPTED_LIFECYCLE_ANCHOR,
        CURRENT_PHASE3D_ASSURANCE_ANCHOR,
        RULE80_STATIC_INTEGRATION_AUTHORIZATION_ANCHOR,
        RULE80_STATIC_INTEGRATION_ACCEPTANCE_ANCHOR,
        RULE81_STATIC_INTEGRATION_AUTHORIZATION_ANCHOR,
        RULE81_STATIC_INTEGRATION_ACCEPTANCE_ANCHOR,
        CURRENT_PHASE3D_AUTHORIZATION_ANCHOR,
        CURRENT_PHASE3D_DESTINATION_BOUNDARY_ANCHOR,
        CURRENT_CANDIDATE_79_LIFECYCLE_ANCHOR,
        CURRENT_CANDIDATE_78_LIFECYCLE_ANCHOR,
        *CURRENT_PHASE_HISTORICAL_CANDIDATE_ANCHORS,
    ):
        assert lines.count(anchor) == 1
    assert all(label not in current_phase for label in CURRENT_PHASE_FORBIDDEN_DYNAMIC_LABELS)
    assert current_phase.count("CANDIDATE_78_GOVERNED_LIFECYCLE") == 0
    assert sum(line.startswith("**Active checkpoint:**") for line in lines) == 1
    assert _current_phase_semantics_are_consistent(current_phase)
    assert _current_phase_state(current_phase) == CURRENT_PHASE3D_STATE
    assert CURRENT_PHASE_DOCUMENT_BYTES == 358_856
    assert CURRENT_PHASE_DOCUMENT_SHA256 == (
        "4379083A94915D7EC02B387DA10A71EB4FE303B92E06674ACF1C715AB03E1812"
    )
    assert CURRENT_PHASE_DOCUMENT_BYTES != 352_058
    assert CURRENT_PHASE_DOCUMENT_SHA256 != (
        "E85604F6112EB0675536CC97C6C7C5BC5E397743A466DEDD458029702BD3BD01"
    )
    assert CURRENT_PHASE_DOCUMENT_BYTES != 350_791
    assert CURRENT_PHASE_DOCUMENT_SHA256 != (
        "61CEEE0532E5A5DAC09B850509F8F0A83C36375D1A82EC2C0C6F5D5F6588B818"
    )
    assert CURRENT_PHASE_DOCUMENT_BYTES != 349_723
    assert CURRENT_PHASE_DOCUMENT_SHA256 != (
        "722437512F245D883353C6DA2C2A530DE6C77C18A83A9B9C62E19ED12FDCB673"
    )
    assert CURRENT_PHASE_DOCUMENT_BYTES != 349_125
    assert CURRENT_PHASE_DOCUMENT_SHA256 != (
        "F53A8240E86F63F396086D64BFD4410286128BFE26818FA71B9C467A0BD3E30F"
    )
    assert CURRENT_PHASE_DOCUMENT_BYTES != 348_145
    assert CURRENT_PHASE_DOCUMENT_SHA256 != (
        "FA25E26F5467791BD8BB13E78DCCFAC78390435047F6643BF9D0B0C52156142B"
    )
    assert CURRENT_PHASE_DOCUMENT_BYTES != 345_340
    assert CURRENT_PHASE_DOCUMENT_SHA256 != (
        "1A2DE8FC2BF665CCB5E2160C43BDEA84F4D82517225CE7368963913A27739679"
    )
    assert len(current_phase_bytes) == CURRENT_PHASE_DOCUMENT_BYTES
    assert hashlib.sha256(current_phase_bytes).hexdigest().upper() == CURRENT_PHASE_DOCUMENT_SHA256


def test_doctor_phase3d_failure_preserves_historical_candidate_outcomes(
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

    mutated_phase = current_phase_path.read_text(encoding="utf-8")
    checks = {check.identifier: check for check in collect_checks(root)}

    assert checks["phase.current"].status is CheckStatus.FAIL
    assert "Candidate 78-and-earlier historical evidence anchors" in (
        checks["phase.current"].explanation
    )
    assert _current_phase_state(mutated_phase) is None
    assert mutated_phase.splitlines().count(CURRENT_CANDIDATE_57_OUTCOME_ANCHOR) == 0
    assert mutated_phase.splitlines().count(CURRENT_CANDIDATE_58_REJECTION_ANCHOR) == 1
    assert mutated_phase.splitlines().count(CURRENT_CANDIDATE_56_OUTCOME_ANCHOR) == 1


def test_doctor_accepts_only_exact_phase3d_preparation_state(tmp_path: Path) -> None:
    root = _create_synthetic_doctor_root(tmp_path / "project")
    current_phase = (root / "docs/CURRENT_PHASE.md").read_text(encoding="utf-8")

    assert _current_phase_semantics_are_consistent(current_phase)
    assert _current_phase_state(current_phase) == CURRENT_PHASE3D_STATE

    checks = {check.identifier: check for check in collect_checks(root)}

    assert checks["phase.current"].status is CheckStatus.PASS
    assert f"lifecycle state: {CURRENT_PHASE3D_STATE}." in (checks["phase.current"].explanation)


def test_doctor_rejects_duplicate_phase3d_lifecycle_state(tmp_path: Path) -> None:
    root = _create_synthetic_doctor_root(tmp_path / "project")
    current_phase_path = root / "docs/CURRENT_PHASE.md"
    current_phase = current_phase_path.read_text(encoding="utf-8")
    current_phase_path.write_text(
        f"{current_phase.rstrip()}\n{CURRENT_PHASE3D_LIFECYCLE_ANCHOR}\n",
        encoding="utf-8",
    )

    mutated_phase = current_phase_path.read_text(encoding="utf-8")
    checks = {check.identifier: check for check in collect_checks(root)}

    assert checks["phase.current"].status is CheckStatus.FAIL
    assert not _current_phase_semantics_are_consistent(mutated_phase)
    assert _current_phase_state(mutated_phase) is None


def test_doctor_rejects_phase3d_lifecycle_marker_with_trailing_text(
    tmp_path: Path,
) -> None:
    root = _create_synthetic_doctor_root(tmp_path / "project")
    current_phase_path = root / "docs/CURRENT_PHASE.md"
    current_phase = current_phase_path.read_text(encoding="utf-8")
    current_phase_path.write_text(
        current_phase.replace(
            CURRENT_PHASE3D_LIFECYCLE_ANCHOR,
            f"{CURRENT_PHASE3D_LIFECYCLE_ANCHOR} Contradictory trailing text.",
            1,
        ),
        encoding="utf-8",
    )

    mutated_phase = current_phase_path.read_text(encoding="utf-8")
    checks = {check.identifier: check for check in collect_checks(root)}

    assert checks["phase.current"].status is CheckStatus.FAIL
    assert not _current_phase_semantics_are_consistent(mutated_phase)
    assert _current_phase_state(mutated_phase) is None


@pytest.mark.parametrize(
    ("mutation", "value"),
    (
        ("append", "Candidate 78 is active and executable."),
        ("append", "**Active checkpoint:** conflicting Phase 3D checkpoint."),
        ("active_suffix", " Contradictory active-checkpoint text."),
        ("lifecycle_suffix", " Contradictory lifecycle text."),
        ("authorization_suffix", " Contradictory authorization text."),
        ("destination_suffix", " Contradictory destination text."),
        ("candidate78_suffix", " Candidate 78 may be rerun."),
        ("heading", "# MRIE Current Operational Authority"),
        ("status_date_revival", "**Status date:** September 30, 2026"),
    ),
)
def test_doctor_rejects_phase3d_noncanonical_document_mutations(
    tmp_path: Path,
    mutation: str,
    value: str,
) -> None:
    root = _create_synthetic_doctor_root(tmp_path / "project")
    current_phase_path = root / "docs/CURRENT_PHASE.md"
    current_phase = current_phase_path.read_text(encoding="utf-8")
    mutation_anchors = {
        "active_suffix": CURRENT_PHASE_SUBSTRING,
        "lifecycle_suffix": CURRENT_PHASE3D_LIFECYCLE_ANCHOR,
        "authorization_suffix": CURRENT_PHASE3D_AUTHORIZATION_ANCHOR,
        "destination_suffix": CURRENT_PHASE3D_DESTINATION_BOUNDARY_ANCHOR,
        "candidate78_suffix": CURRENT_CANDIDATE_78_LIFECYCLE_ANCHOR,
    }
    if mutation == "append":
        current_phase = f"{current_phase.rstrip()}\n{value}\n"
    elif mutation in mutation_anchors:
        anchor = mutation_anchors[mutation]
        current_phase = current_phase.replace(anchor, f"{anchor}{value}", 1)
    elif mutation == "heading":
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
    current_phase_path.write_text(current_phase, encoding="utf-8")

    checks = {check.identifier: check for check in collect_checks(root)}

    assert checks["phase.current"].status is CheckStatus.FAIL
    assert _current_phase_state(current_phase_path.read_text(encoding="utf-8")) is None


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
    assert OFFLINE_PROTECTED_DIRECTORY_PATHS == EXPECTED_OFFLINE_PROTECTED_DIRECTORY_PATHS
    protected = tuple(
        os.path.normcase(os.path.abspath(path))
        for path in (ROOT / relative for relative in EXPECTED_OFFLINE_PROTECTED_DIRECTORY_PATHS)
    )
    provider_mapping = os.path.normcase(os.path.abspath(ROOT / "config/sources/yfinance.v1.yaml"))
    local_environment = os.path.normcase(os.path.abspath(ROOT / ".env"))
    dependency_environment = os.path.normcase(os.path.abspath(ROOT / ".venv"))
    control_directories = {
        os.path.normcase(os.path.abspath(ROOT / relative))
        for relative in ("config", "docs", "scripts", "src", "tasks", "tests")
    }
    gitmodules_path = os.path.normcase(os.path.abspath(ROOT / ".gitmodules"))
    real_listdir = os.listdir
    real_lstat = os.lstat
    real_stat = os.stat
    real_scandir = os.scandir
    real_path_exists = Path.exists
    real_path_is_dir = Path.is_dir
    real_ignored = doctor_module._ignored
    real_git_output = doctor_module._git_output
    real_safe_read_bytes = doctor_module.safe_read_bytes
    real_safe_read_text = doctor_module.safe_read_text

    def is_protected(path: str | os.PathLike[str]) -> bool:
        normalized = os.path.normcase(os.path.abspath(path))
        return any(
            normalized == boundary or normalized.startswith(boundary + os.sep)
            for boundary in protected
        )

    def guarded_listdir(path: os.PathLike[str] | str) -> list[str]:
        if is_protected(path):
            raise AssertionError(f"protected data was opened: {path}")
        entries = real_listdir(path)
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(ROOT)):
            return sorted({*entries, *EXPECTED_OFFLINE_PROTECTED_DIRECTORY_PATHS})
        return entries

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
        normalized = os.path.normcase(os.path.abspath(path))
        if normalized == dependency_environment or normalized.startswith(
            dependency_environment + os.sep
        ):
            raise AssertionError(f"dependency environment was recursively scanned: {path}")
        return real_scandir(path)

    def guarded_path_exists(path: Path) -> bool:
        if is_protected(path):
            raise AssertionError(f"protected data existence was inspected: {path}")
        if os.path.normcase(os.path.abspath(path)) == gitmodules_path:
            raise AssertionError("offline doctor used a link-following .gitmodules predicate")
        return real_path_exists(path)

    def guarded_path_is_dir(path: Path) -> bool:
        if is_protected(path):
            raise AssertionError(f"protected data directory type was inspected: {path}")
        if os.path.normcase(os.path.abspath(path)) in control_directories:
            raise AssertionError("offline doctor used a link-following control-directory predicate")
        return real_path_is_dir(path)

    def guarded_safe_read_bytes(
        path: str | os.PathLike[str],
        *args: object,
        **kwargs: object,
    ) -> bytes:
        if is_protected(path):
            raise AssertionError(f"protected data bytes were opened: {path}")
        normalized = os.path.normcase(os.path.abspath(path))
        if normalized in {provider_mapping, local_environment}:
            raise AssertionError(f"offline-excluded control file was opened: {path}")
        return real_safe_read_bytes(path, *args, **kwargs)

    def guarded_safe_read_text(
        path: str | os.PathLike[str],
        *args: object,
        **kwargs: object,
    ) -> str:
        if is_protected(path):
            raise AssertionError(f"protected data text was opened: {path}")
        normalized = os.path.normcase(os.path.abspath(path))
        if normalized in {provider_mapping, local_environment}:
            raise AssertionError(f"offline-excluded control file was opened: {path}")
        return real_safe_read_text(path, *args, **kwargs)

    def deny_raw_verification(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("raw inventory verifier was invoked")

    def deny_warehouse_or_manifest_access(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("accepted warehouse or manifested artifact access was invoked")

    def deny_full_settings_resolution(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("full settings resolution was invoked")

    def deny_provider_inspection(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("provider-specific metadata or mapping was inspected")

    def guarded_ignored(
        root: Path,
        candidate: str,
        *,
        git_executable: Path | None = None,
    ) -> bool:
        candidate_path = os.path.normcase(os.path.abspath(root / candidate))
        if any(
            candidate_path == boundary or candidate_path.startswith(boundary + os.sep)
            for boundary in protected
        ):
            raise AssertionError(f"protected path was passed to Git: {candidate}")
        return real_ignored(root, candidate, git_executable=git_executable)

    def guarded_git_output(
        root: Path,
        *arguments: str,
        git_executable: Path | None = None,
    ) -> tuple[bool, str]:
        assert not any(
            argument.replace("\\", "/").casefold() == relative.casefold()
            or argument.replace("\\", "/").casefold().startswith(f"{relative.casefold()}/")
            for argument in arguments
            for relative in EXPECTED_OFFLINE_PROTECTED_DIRECTORY_PATHS
        )
        if arguments and arguments[0] == "status":
            raise AssertionError("whole-worktree status was invoked in offline mode")
        return real_git_output(root, *arguments, git_executable=git_executable)

    monkeypatch.setattr(os, "listdir", guarded_listdir)
    monkeypatch.setattr(os, "lstat", guarded_lstat)
    monkeypatch.setattr(os, "stat", guarded_stat)
    monkeypatch.setattr(os, "scandir", guarded_scandir)
    monkeypatch.setattr(Path, "exists", guarded_path_exists)
    monkeypatch.setattr(Path, "is_dir", guarded_path_is_dir)
    monkeypatch.setattr(doctor_module, "_ignored", guarded_ignored)
    monkeypatch.setattr(doctor_module, "_git_output", guarded_git_output)
    monkeypatch.setattr(doctor_module, "safe_read_bytes", guarded_safe_read_bytes)
    monkeypatch.setattr(doctor_module, "safe_read_text", guarded_safe_read_text)
    monkeypatch.setattr(doctor_module, "load_settings", deny_full_settings_resolution)
    monkeypatch.setattr(doctor_module, "load_yfinance_mapping", deny_provider_inspection)
    monkeypatch.setattr(
        "mrie.sources.adapter.installed_yfinance_version",
        deny_provider_inspection,
    )
    monkeypatch.setattr(doctor_module, "read_database_status", deny_warehouse_or_manifest_access)
    monkeypatch.setattr(
        doctor_module,
        "_authorized_manifested_artifacts",
        deny_warehouse_or_manifest_access,
    )
    monkeypatch.setattr(doctor_module, "verify_current_raw_inventory", deny_raw_verification)
    report = run_doctor(access_mode=DoctorAccessMode.OFFLINE_NO_PROTECTED_DATA)
    checks = {check.identifier: check for check in report.checks}
    assert report.exit_code == 0
    assert checks["raw.inventory"].status is CheckStatus.INFO
    assert checks["warehouse.file"].status is CheckStatus.INFO
    assert checks["warehouse.migrations"].status is CheckStatus.INFO
    assert checks["data.scope"].status is CheckStatus.INFO
    assert checks["source.mapping"].status is CheckStatus.INFO
    assert checks["source.client_version"].status is CheckStatus.INFO
    assert checks["ignore.data"].status is CheckStatus.INFO
    assert checks["directories.required"].status is CheckStatus.INFO
    assert checks["files.governed_safe"].status is CheckStatus.INFO
    assert checks["git.status"].status is CheckStatus.INFO


@pytest.mark.parametrize("relative", EXPECTED_OFFLINE_PROTECTED_DIRECTORY_PATHS)
def test_offline_python_environment_refuses_protected_sys_path_without_inspection(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    relative: str,
) -> None:
    root = create_governed_root(tmp_path / "project")
    interpreter = root / ".venv/Scripts/python.exe"
    interpreter.parent.mkdir(parents=True)
    interpreter.write_bytes(b"synthetic interpreter")
    protected_path = root / relative
    protected_normalized = os.path.normcase(os.path.abspath(protected_path))
    real_inspect = doctor_module.inspect_existing_components

    def guarded_inspect(path: str | Path, governed_root: Path) -> None:
        normalized = os.path.normcase(os.path.abspath(path))
        if normalized == protected_normalized or normalized.startswith(
            protected_normalized + os.sep
        ):
            raise AssertionError(f"protected sys.path was inspected: {path}")
        real_inspect(path, governed_root)

    monkeypatch.setattr(sys, "executable", str(interpreter))
    monkeypatch.setattr(sys, "path", [str(protected_path)])
    monkeypatch.setattr(doctor_module, "inspect_existing_components", guarded_inspect)

    inside, paths_safe, client_version = doctor_module._assess_python_environment(
        root,
        inspect_provider_metadata=False,
        excluded_relative_directory_paths=OFFLINE_PROTECTED_DIRECTORY_PATHS,
    )

    assert inside is True
    assert paths_safe is False
    assert client_version is None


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
    assert report.access_mode is DoctorAccessMode.FULL
    assert report.runtime_evidence_eligibility == (
        "INELIGIBLE_FOR_TRUSTED_SYNTHETIC_RUNTIME_EVIDENCE"
    )
    assert report.as_dict()["access_mode"] == "FULL"
    assert report.as_dict()["git_executable_binding"] == "AMBIENT_PATH_UNBOUND"
    assert report.as_dict()["runtime_evidence_eligibility"] == (
        "INELIGIBLE_FOR_TRUSTED_SYNTHETIC_RUNTIME_EVIDENCE"
    )
    assert "[FAIL] fail: failed" in render_human(report)


def test_doctor_explicit_git_binding_controls_runtime_eligibility() -> None:
    report = build_report(
        (),
        access_mode=DoctorAccessMode.OFFLINE_NO_PROTECTED_DATA,
        git_executable_binding=DoctorGitBinding.EXPLICIT_ABSOLUTE_PATH,
    )

    assert report.git_executable_binding is DoctorGitBinding.EXPLICIT_ABSOLUTE_PATH
    assert report.runtime_evidence_eligibility == (
        "ELIGIBLE_FOR_TRUSTED_SYNTHETIC_RUNTIME_EVIDENCE"
    )
    assert report.as_dict()["git_executable_binding"] == "EXPLICIT_ABSOLUTE_PATH"


@pytest.mark.parametrize(
    "candidate",
    (
        Path("git.exe"),
        Path(r"\\server\share\git.exe"),
        Path(r"C:\Program Files\Git\cmd\python.exe"),
    ),
)
def test_doctor_refuses_noncanonical_git_executable_binding(candidate: Path) -> None:
    with pytest.raises(DoctorError, match=r"absolute local git\.exe"):
        _normalize_git_executable(candidate)


def test_doctor_explicit_git_binding_uses_closed_read_only_inventory(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[list[str]] = []

    def fake_run(arguments: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        calls.append(arguments)
        return subprocess.CompletedProcess(arguments, 0, "", "")

    explicit_git = Path(r"C:\Program Files\Git\cmd\git.exe")
    monkeypatch.setattr(subprocess, "run", fake_run)

    doctor_module._git(ROOT, "remote", git_executable=explicit_git)

    assert calls == [[str(explicit_git), "remote"]]
    with pytest.raises(DoctorError, match="closed read-only inventory"):
        doctor_module._git(ROOT, "remote", "add", "origin", git_executable=explicit_git)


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
        for path in (ROOT / relative for relative in EXPECTED_OFFLINE_PROTECTED_DIRECTORY_PATHS)
    )
    assert all(
        not any(
            os.path.normcase(os.path.abspath(artifact)) == boundary
            or os.path.normcase(os.path.abspath(artifact)).startswith(boundary + os.sep)
            for boundary in protected
        )
        for artifact in after.artifacts
    )
    assert before.errors == after.errors == ()


@pytest.mark.parametrize("mismatch", ["name", "fetch", "push"])
def test_doctor_rejects_other_cloud_origins(monkeypatch: pytest.MonkeyPatch, mismatch: str) -> None:
    def fake_git(_root: Path, *args: str, **_kwargs: object) -> tuple[bool, str]:
        if args == ("remote",):
            return True, "origin\nother" if mismatch == "name" else "origin"
        if ("--push" in args) == (mismatch == "push"):
            return True, "https://github.com/other/other.git"
        return True, "https://github.com/michaelpt123/Self-Learning-Hermes-Stock-Picking-App1.git"

    monkeypatch.setattr(doctor_module, "_git_output", fake_git)
    assert doctor_module._check_remote(ROOT, "git.remote", None).status == CheckStatus.FAIL


def test_doctor_checks_configured_git_remotes_twice() -> None:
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
    if sys.platform == "linux":
        # Exercise the actual descriptor-relative stat with a real symlink.
        destination = tmp_path / "external"
        destination.mkdir()
        linked.parent.mkdir(parents=True)
        linked.symlink_to(destination, target_is_directory=True)
    else:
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
        if os.path.realpath(path) == os.path.realpath(linked):
            raise AssertionError("scanner traversed a linked directory")
        return original_listdir(path)

    if sys.platform != "linux":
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
        if os.path.realpath(path) == os.path.realpath(blocked):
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
    monkeypatch.setattr("mrie.sources.adapter.installed_yfinance_version", guarded_version_probe)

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

    def guarded_open(
        path: os.PathLike[str] | str, flags: int, mode: int = 0o777, *, dir_fd: int | None = None
    ) -> int:
        nonlocal governed_opened
        # Linux opens child directories relative to a held parent descriptor.
        candidate = (
            Path(path) if dir_fd is None else Path(os.readlink(f"/proc/self/fd/{dir_fd}")) / path
        )
        if os.path.normcase(os.path.abspath(candidate)) == os.path.normcase(
            os.path.abspath(governed)
        ):
            governed_opened = True
            raise AssertionError("unsafe governed input was opened")
        return original_open(path, flags, mode, dir_fd=dir_fd)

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

    interpreter = root / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    interpreter.parent.mkdir(parents=True)
    interpreter.touch()
    monkeypatch.setattr(sys, "executable", str(interpreter))
    probes: list[Path] = []

    def incompatible_client(project: Path) -> str:
        probes.append(project)
        raise SourceConfigurationError("synthetic incompatible client")

    monkeypatch.setattr("mrie.sources.adapter.installed_yfinance_version", incompatible_client)
    report = build_report(collect_checks(root))
    assert probes == [root]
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
