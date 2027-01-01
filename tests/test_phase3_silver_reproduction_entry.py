"""Focused contract tests for the Phase 3D trusted-synthetic static integration."""

from __future__ import annotations

import ast
import base64
import contextlib
import ctypes
import hashlib
import hmac
import importlib
import importlib.util
import json
import os
import re
import shutil
import signal
import socket
import sys
import tempfile
import time
from collections import Counter
from collections.abc import Callable, Iterator
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from types import ModuleType
from typing import NoReturn

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/phase3_silver_reproduction.py"
POWERSHELL = ROOT / "scripts/reproduce_phase3_silver.ps1"
PROJECT_LOCAL_TEST_BASE = ROOT / "build/phase3d-focused-test-disposable"
RAW_SNAPSHOT_ID = "snapshot-c3b-synthetic-20260906"
SILVER_SNAPSHOT_ID = f"silver-{RAW_SNAPSHOT_ID}"
FIXED_NOW = datetime(2026, 10, 18, 20, 0, tzinfo=UTC)
RETRIEVAL_TIME = datetime(2026, 8, 31, 2, 36, 30, tzinfo=UTC)
UNIT_LAUNCH_SECRET = b"phase3d-focused-unit-secret-0001"
TRUSTED_SYNTHETIC_ASSURANCE_PROFILE = "TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1"
EXACT_DATA_BEARING_ASSURANCE_PROFILE = "EXACT_DATA_BEARING_CONTAINMENT_V1"
TRUSTED_SYNTHETIC_SUCCESS_STATUS = "PASS_SYNTHETIC_NONSECURITY"
TRUSTED_SYNTHETIC_WORKER_VERIFIED_STATUS = "WORKER_OUTPUT_VERIFIED_NONTERMINAL"
STATIC_INTEGRATION_LIFECYCLE = (
    "TRUSTED_SYNTHETIC_NO_PROTECTED_DATA_GATE_CANDIDATE / "
    "PENDING_FRESH_INDEPENDENT_REVIEW / STATIC_ONLY / "
    "RULE80_STATIC_INTEGRATION_ACCEPTED / RULE80_INDEPENDENT_REVIEW_APPROVED / "
    "ELIGIBLE_GATE_STRUCTURALLY_BOUND / GATE_UNEXECUTED / "
    "RUNTIME_INPUT_UNSET / POWERSHELL7_UNAVAILABLE / EXTERNAL_GIT_CLOSURE_UNSET / "
    "RULE71_ENTRYPOINT_NOT_EXECUTABLE / RUNTIME_EVIDENCE_NOT_PRODUCED / "
    "EXECUTION_UNAUTHORIZED / AUTHORIZED_REPRODUCTION_DORMANT / NO_TIER_1_AUTHORITY"
)
MANDATORY_REDUCED_ASSURANCE_DISCLOSURES: dict[str, object] = {
    "assurance_profile": TRUSTED_SYNTHETIC_ASSURANCE_PROFILE,
    "identity_assurance": "NOT_SEALED__DRIFT_DETECTION_ONLY",
    "same_account_concurrent_mutation_assumption": "ABSENT_DURING_GOVERNED_RUN",
    "same_account_concurrent_mutation_protection": False,
    "filesystem_containment": "NOT_PROVIDED",
    "filesystem_access_evidence": "INCOMPLETE__APPLICATION_DECLARED_ONLY",
    "atomic_filesystem_capacity_enforcement": False,
    "outside_root_filesystem_effects": "NOT_VERIFIED",
    "network_egress_protection": False,
    "native_egress": "NOT_VERIFIED",
    "clean_environment_proof": False,
    "hermeticity": False,
    "accepted_data_access": "PROHIBITED",
    "process_tree_containment": "WINDOWS_JOB_OBJECT_ENFORCED",
}


def load_entry() -> ModuleType:
    """Load the stdlib coordinator without importing MRIE production code."""
    spec = importlib.util.spec_from_file_location("phase3_silver_reproduction", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def seed_unit_root(root: Path) -> None:
    """Seed only files the disposable rehearsal and stdlib worker gate consume."""
    (root / "requirements.lock").write_bytes(b"synthetic-lock\n")
    coordinator = root / "scripts/phase3_silver_reproduction.py"
    coordinator.parent.mkdir(parents=True, exist_ok=True)
    coordinator.write_bytes(SCRIPT.read_bytes())


def rehearsal_run_root(entry: ModuleType, root: Path, reproduction_id: str) -> Path:
    return root / entry.REHEARSAL_BASE_RELATIVE_PATH / f"rehearsal-{reproduction_id}"


def read_json(path: Path) -> dict[str, object]:
    value = json.loads(path.read_text("utf-8"))
    assert isinstance(value, dict)
    return value


def queue_catchable_sigint() -> None:
    """Invoke the currently installed main-thread SIGINT handler synchronously."""
    handler = signal.getsignal(signal.SIGINT)
    assert callable(handler)
    handler(signal.SIGINT, None)


@pytest.fixture(autouse=True)
def cleanup_loaded_entry() -> Iterator[None]:
    """Release each focused test's project-local native and capacity ownership."""
    original_meta_path = list(sys.meta_path)
    original_sys_path = list(sys.path)
    original_mrie_modules = {
        name: (module, dict(module.__dict__))
        for name, module in tuple(sys.modules.items())
        if (name == "mrie" or name.startswith("mrie.")) and module is not None
    }
    try:
        yield
    finally:
        loaded_entry = sys.modules.pop("phase3_silver_reproduction", None)
        try:
            if loaded_entry is not None:
                ledger = getattr(loaded_entry, "_APPLICATION_CAPACITY_LEDGER", None)
                clear_ledger = getattr(loaded_entry, "_clear_application_capacity_ledger", None)
                try:
                    if ledger is not None and callable(clear_ledger):
                        clear_ledger(ledger)
                finally:
                    close_leases = getattr(loaded_entry, "_close_all_directory_leases", None)
                    if callable(close_leases):
                        close_leases()
        finally:
            sys.meta_path[:] = original_meta_path
            sys.path[:] = original_sys_path
            for name in tuple(sys.modules):
                if name == "mrie" or name.startswith("mrie."):
                    sys.modules.pop(name, None)
            for name, (module, namespace) in original_mrie_modules.items():
                module.__dict__.clear()
                module.__dict__.update(namespace)
                sys.modules[name] = module


@pytest.fixture
def project_local_job_root() -> Iterator[Path]:
    """Give native Job Object tests a separate project-local disposable path."""
    base = PROJECT_LOCAL_TEST_BASE / "native-job-tests"
    base.mkdir(parents=True, exist_ok=True)
    disposable = Path(tempfile.mkdtemp(prefix="job-", dir=base))
    assert disposable.parent == base
    try:
        yield disposable
    finally:
        if disposable.parent != base:
            raise AssertionError("the disposable Job test path escaped its fixed base")
        loaded_entry = sys.modules.get("phase3_silver_reproduction")
        if loaded_entry is not None:
            close_leases = getattr(loaded_entry, "_close_all_directory_leases", None)
            if callable(close_leases):
                close_leases()
        if os.path.lexists(disposable):
            shutil.rmtree(disposable)
        with contextlib.suppress(OSError):
            base.rmdir()
        with contextlib.suppress(OSError):
            PROJECT_LOCAL_TEST_BASE.rmdir()


def make_transactional_unit_plan(
    entry: ModuleType,
    root: Path,
    reproduction_id: str,
    *,
    enforce_governance: bool = False,
    scenario: str = "SUCCESS",
    git: dict[str, object] | None = None,
    git_boundary: object | None = None,
    outcome_ownership: object | None = None,
    public_provenance: dict[str, object] | None = None,
) -> tuple[object, object]:
    """Create the same capacity-backed transaction genesis used by production."""
    seed_unit_root(root)
    monotonic_deadline = time.monotonic() + 60.0
    planned_run_root = rehearsal_run_root(entry, root, reproduction_id)
    ledger = entry._install_application_capacity_ledger(
        root,
        planned_run_root,
        stage="TEST_APPLICATION_CAPACITY",
    )
    try:
        layout = entry._make_rehearsal_layout(root, reproduction_id)
        transaction = entry._begin_evidence_transaction(
            layout,
            root,
            reproduction_id=reproduction_id,
            scenario=scenario,
            monotonic_deadline=monotonic_deadline,
        )
        plan = entry.ReproductionPlan(
            mode="REHEARSAL",
            scenario=scenario,
            reproduction_id=reproduction_id,
            root=root,
            layout=layout,
            started_at=FIXED_NOW,
            enforce_governance=enforce_governance,
            monotonic_deadline=monotonic_deadline,
            git=git,
            git_boundary=git_boundary,
            outcome_ownership=outcome_ownership,
            public_provenance=public_provenance,
            transaction=transaction,
        )
        entry._publish_persistent_object_snapshot(
            transaction,
            filename="namespace-admission.json",
            phase="ADMISSION",
            monotonic_deadline=monotonic_deadline,
        )
    except BaseException:
        entry._clear_application_capacity_ledger(ledger)
        entry._close_all_directory_leases()
        raise
    return plan, ledger


def make_unit_plan(
    entry: ModuleType,
    root: Path,
    reproduction_id: str,
    *,
    mutate: Callable[[dict[str, object]], None] | None = None,
) -> tuple[object, Path, str, dict[str, object]]:
    plan, ledger = make_transactional_unit_plan(entry, root, reproduction_id)
    try:
        value = json.loads(
            entry._plan_payload(
                plan,
                launch_secret_sha256=hashlib.sha256(UNIT_LAUNCH_SECRET).hexdigest().upper(),
                claim_nonce="1" * 64,
                monotonic_deadline=plan.monotonic_deadline,
            )
        )
        if mutate is not None:
            mutate(value)
        payload = entry._canonical_json_bytes(value, maximum=entry.MAX_WORKER_PLAN_BYTES)
        plan_path = plan.layout.artifacts / "worker-plan.json"
        digest = entry._write_new(plan_path, payload, root, stage="TEST_WORKER_PLAN")
        return plan, plan_path, digest, value
    finally:
        entry._clear_application_capacity_ledger(ledger)


def empty_capture(entry: ModuleType) -> object:
    return entry.StreamCapture(
        total_bytes=0,
        sha256=hashlib.sha256(b"").hexdigest().upper(),
        tail_base64="",
        tail_bytes=0,
        exceeded_limit=False,
        complete_payload=b"",
    )


def valid_runtime_bindings(entry: ModuleType) -> dict[str, object]:
    """Build exact minimal reduced-worker and reduced-source projections."""
    worker_members = [
        {"bytes": 1, "path": member, "sha256": "1" * 64}
        for member in sorted(entry.REDUCED_WORKER_MODULE_MEMBERS)
    ]
    worker_inventory_sha256 = entry._sha256(
        entry._canonical_json_bytes(
            worker_members,
            maximum=entry.MAX_INVENTORY_PROJECTION_BYTES,
        )
    )
    project_wheel_sha256 = "2" * 64
    build_inventory = {
        "audit_import_event_count": 1,
        "audit_import_name_count": 1,
        "audit_import_names_sha256": "3" * 64,
        "bootstrap_identity": {},
        "bytes": 100,
        "cached_origin_total_bytes": 0,
        "category_counts": {},
        "child_output_observed": {
            "directory_count": 0,
            "file_count": 2,
            "total_bytes": 400,
        },
        "executed_code_member_count": 0,
        "executed_code_total_bytes": 0,
        "loaded_code_total_bytes": 0,
        "loaded_member_count": 0,
        "loaded_total_bytes": 0,
        "native_load_member_count": 0,
        "non_file_module_count": 0,
        "path": "evidence/artifacts/build-import-inventory.json",
        "project_wheel": {"bytes": 200, "sha256": project_wheel_sha256},
        "retained_wheelhouse_output": {
            "directory_count": 0,
            "file_count": 2,
            "total_bytes": 300,
        },
        "schema_version": "mrie.phase3d_setuptools_build_import_inventory.v6",
        "sha256": "4" * 64,
        "source_tree_disposition": "REMOVED_AFTER_WHEEL_EXTRACTION",
        "status": "BOUNDED_EVENT_LOADER_EXEC_LEDGER__NATIVE_TRANSITIVE_LOADS_TRUSTED",
        "unresolved_audit_import_name_count": 0,
    }
    reduced_worker_projection = {
        "build_import_inventory": build_inventory,
        "complete_import_inventory": [
            {"imports": [], "path": member}
            for member in sorted(entry.REDUCED_WORKER_MODULE_MEMBERS)
        ],
        "full_wheel_role": "NON_EXECUTABLE_PROVENANCE_ONLY",
        "inventory_sha256": worker_inventory_sha256,
        "member_count": len(worker_members),
        "members": worker_members,
        "network_capable_modules_excluded": list(
            entry.REDUCED_WORKER_NETWORK_CAPABLE_MODULES_EXCLUDED
        ),
        "network_import_count": 0,
        "remote_url_count": 0,
        "status": "EXACT_REDUCED_PROFILE_MODULE_ALLOWLIST",
    }

    source_paths = sorted(
        [f"src/{member}" for member in entry.REDUCED_WORKER_MODULE_MEMBERS] + ["pyproject.toml"]
    )
    source_members = [
        {
            "bytes": 1,
            "path": member,
            "sha256": "5" * 64,
            "source_bytes": 1,
            "source_sha256": "6" * 64,
        }
        for member in source_paths
    ]
    source_projection_sha256 = entry._sha256(
        entry._canonical_json_bytes(
            source_members,
            maximum=entry.MAX_INVENTORY_PROJECTION_BYTES,
        )
    )
    source_projection = {
        "executable_inventory": {
            "forbidden_identity_count": 0,
            "status": "NO_PROVIDER_CLIENT_OR_REMOTE_URL",
        },
        "full_archive_member_count": len(source_members),
        "full_archive_projection_sha256": "7" * 64,
        "full_archive_role": "NON_EXECUTABLE_PROVENANCE_ONLY",
        "full_archive_total_bytes": len(source_members),
        "materialized_inventory_sha256": source_projection_sha256,
        "materialized_member_count": len(source_members),
        "materialized_members": source_members,
        "status": "FULL_GIT_ARCHIVE_PROVENANCE_REDUCED_BUILD_PROJECTION",
    }
    return {
        "source_projection_sha256": source_projection_sha256,
        "project_wheel_sha256": project_wheel_sha256,
        "installed_site_sha256": "8" * 64,
        "dependency_site": entry.DEPENDENCY_SITE_RELATIVE_PATH.as_posix(),
        "reduced_worker_projection": reduced_worker_projection,
        "source_projection": source_projection,
    }


def synthetic_fixture_member_manifest(entry: ModuleType) -> dict[str, object]:
    """Return the exact pre-write synthetic fixture identity expected from a worker."""
    members = [dict(item) for item in entry.SYNTHETIC_FIXTURE_FROZEN_MEMBERS]
    return {
        "schema_version": "mrie.phase3d_synthetic_fixture_member_manifest.v1",
        "prepared_before_first_write": True,
        "file_count": entry.SYNTHETIC_FIXTURE_MEMBER_COUNT,
        "directory_count": entry.SYNTHETIC_FIXTURE_DIRECTORY_COUNT,
        "total_bytes": entry.SYNTHETIC_FIXTURE_TOTAL_BYTES,
        "members": members,
        "members_sha256": entry.SYNTHETIC_FIXTURE_MEMBERS_SHA256,
        "quality_decision": entry.SYNTHETIC_FIXTURE_RECIPE["quality_decision"],
        "raw_record_count": entry.SYNTHETIC_FIXTURE_RECIPE["raw_record_count"],
        "snapshot_id": entry.SYNTHETIC_FIXTURE_RECIPE["snapshot_id"],
    }


def make_command_result(
    entry: ModuleType,
    root: Path,
    arguments: list[str],
    environment: dict[str, str],
    cwd: Path,
    *,
    exit_code: int | None = 0,
    termination_reason: str | None = None,
    process_tree_empty: bool = True,
    job_membership_confirmed: bool = True,
    job_limits_confirmed: bool = True,
    inherited_handle_policy_confirmed: bool = True,
) -> object:
    """Construct exact governed invocation, timing, and Job evidence."""
    assert arguments and environment
    argv_payload = entry._canonical_json_bytes(
        arguments,
        maximum=entry.MAX_JSON_EVIDENCE_BYTES,
    )
    environment_projection = entry._environment_identity_projection(environment)
    environment_payload = entry._canonical_json_bytes(
        environment_projection,
        maximum=entry.MAX_JSON_EVIDENCE_BYTES,
    )
    executable_path = Path(os.path.abspath(arguments[0]))
    try:
        executable_path.relative_to(root)
        executable_payload = executable_path.read_bytes()
        executable_stat = executable_path.stat()
        executable_identity = {
            "bytes": len(executable_payload),
            "content_sha256": hashlib.sha256(executable_payload).hexdigest().upper(),
            "external_runtime_closure_identity": None,
            "file_index": executable_stat.st_ino,
            "link_count": executable_stat.st_nlink,
            "path": str(executable_path),
            "volume_serial": executable_stat.st_dev,
        }
    except ValueError:
        executable_identity = {
            "bytes": 1,
            "content_sha256": "TRUSTED_HOST_GIT_CLOSURE__CONTENT_NOT_READ",
            "external_runtime_closure_identity": "TEST_ONLY_TRUSTED_HOST_RUNTIME",
            "file_index": 0,
            "link_count": 1,
            "path": str(executable_path),
            "volume_serial": 0,
        }
    cwd_stat = cwd.stat()
    invocation_identity = {
        "argv": {
            "argument_count": len(arguments),
            "canonical_bytes": len(argv_payload),
            "ordered_values": arguments,
            "sha256": entry._sha256(argv_payload),
        },
        "environment": {
            "canonical_bytes": len(environment_payload),
            "entry_count": len(environment_projection),
            "ordered_entries": environment_projection,
            "sha256": entry._sha256(environment_payload),
        },
        "executable": executable_identity,
        "working_directory": {
            "device": cwd_stat.st_dev,
            "inode": cwd_stat.st_ino,
            "path": str(Path(os.path.abspath(cwd))),
        },
    }
    active_processes_after = 0 if process_tree_empty else -1
    job_evidence = {
        "accounting": (
            {
                "active_processes": 0,
                "total_descendants_created": 0,
                "total_processes": 1,
                "total_terminated_processes": 0,
            }
            if process_tree_empty
            else None
        ),
        "atomic_assignment_configured": True,
        "cancellation_disposition": (
            "NOT_REQUESTED"
            if termination_reason is None
            else (
                "DEADLINE_TRIGGERED_TERMINATE_JOB"
                if termination_reason in {"TIMEOUT", "TIMEOUT_BEFORE_RESUME"}
                else "FAIL_CLOSED_TERMINATE_JOB"
            )
        ),
        "final_empty_confirmed": process_tree_empty,
        "job_created": True,
        "queried_exact_limits": {
            "limit_flags": 0x00002000 | 0x00000008,
            "active_process_limit": entry.MAX_ACTIVE_PROCESSES,
        },
        "root_membership_confirmed": True,
        "termination_disposition": (
            "NATURAL_EXIT_AND_JOB_EMPTY"
            if termination_reason is None and process_tree_empty
            else ("TERMINATED_AND_JOB_EMPTY" if process_tree_empty else "TERMINATION_UNCERTAIN")
        ),
    }
    return entry.CommandResult(
        exit_code=exit_code,
        classification="EXITED" if termination_reason is None else termination_reason,
        stdout=empty_capture(entry),
        stderr=empty_capture(entry),
        process_tree_empty=process_tree_empty,
        active_processes_after=active_processes_after,
        termination_reason=termination_reason,
        capture_status=(
            "DRAIN_TIMEOUT" if termination_reason == "CAPTURE_DRAIN_TIMEOUT" else "COMPLETE"
        ),
        process_tree_status="EMPTY" if process_tree_empty else "UNCERTAIN",
        job_membership_confirmed=job_membership_confirmed,
        job_limits_confirmed=job_limits_confirmed,
        inherited_handle_policy_confirmed=inherited_handle_policy_confirmed,
        started_at_utc="2026-10-18T20:00:00Z",
        completed_at_utc="2026-10-18T20:00:00.001000Z",
        elapsed_monotonic_milliseconds=1,
        stage_budget_milliseconds=1_000,
        invocation_identity=invocation_identity,
        job_evidence=job_evidence,
    )


def valid_worker_verified_result(
    entry: ModuleType,
) -> tuple[dict[str, object], dict[str, object]]:
    stable = {
        "accepted_manifest_sha256": "A" * 64,
        "accepted_partition_sha256": "B" * 64,
        "accepted_stable_row_sha256": "C" * 64,
        "coverage_equal": True,
        "manifest_volatile_fields": list(entry.MANIFEST_VOLATILE_FIELDS),
        "parent_raw_identity_equal": True,
        "partition_volatile_fields": list(entry.PARTITION_VOLATILE_FIELDS),
        "physical_hash_difference_reason": (
            "truthful run_id, processing_time, and created_at differ"
        ),
        "physical_partition_hashes_equal": False,
        "quality_decisions_equal": True,
        "quality_volatile_fields": list(entry.QUALITY_VOLATILE_FIELDS),
        "record_count": entry.SYNTHETIC_RECORD_COUNT,
        "reproduced_manifest_sha256": "D" * 64,
        "reproduced_partition_sha256": "E" * 64,
        "reproduced_stable_row_sha256": "C" * 64,
        "result": "STABLE_EQUIVALENCE_CONFIRMED",
        "row_volatile_fields": list(entry.ROW_VOLATILE_FIELDS),
        "run_decisions_equal": True,
        "run_volatile_fields": list(entry.RUN_VOLATILE_FIELDS),
        "stable_manifest_equal": True,
        "stable_manifest_sha256": "F" * 64,
        "stable_rows_equal": True,
    }
    plan = {
        "nonce": "0" * 64,
        "raw_snapshot_id": RAW_SNAPSHOT_ID,
        "source_binding": "CURRENT_RUNTIME_TEST_ONLY",
        "synthetic_fixture_binding": entry._synthetic_fixture_binding(),
    }
    candidate_inventory = {
        "file_count": 1,
        "total_bytes": 1,
        "sha256": "2" * 64,
    }
    candidate_capacity = {
        "directory_count": 1,
        "entry_count": 2,
        "file_count": 1,
        "total_bytes": 1,
        "sha256": "6" * 64,
    }
    result: dict[str, object] = {
        "schema_version": entry.WORKER_RESULT_SCHEMA_VERSION,
        "status": TRUSTED_SYNTHETIC_WORKER_VERIFIED_STATUS,
        "candidate_verified": True,
        "candidate_marker_sha256": "1" * 64,
        "candidate_output_capacity": candidate_capacity,
        "candidate_output_inventory": candidate_inventory,
        "candidate_snapshot_id": SILVER_SNAPSHOT_ID,
        "dependency_import_projection": {"status": "TEST_ONLY_NOT_APPLICABLE"},
        "offline_runtime_guard": {
            "status": "TEST_ONLY_NOT_APPLICABLE",
            "network_audit_hook": False,
            "live_provider_modules": "NOT_ASSERTED",
        },
        "raw_snapshot_id": RAW_SNAPSHOT_ID,
        "record_count": entry.SYNTHETIC_RECORD_COUNT,
        "reference_inventory_unchanged": True,
        "stable_equivalence": stable,
        "synthetic_fixture_binding": entry._synthetic_fixture_binding(),
        "synthetic_fixture_member_manifest": synthetic_fixture_member_manifest(entry),
        "plan_nonce": plan["nonce"],
        "plan_sha256": "3" * 64,
        "worker_claim_sha256": "5" * 64,
        "application_capacity": {
            "configured_budgets": dict(entry.APPLICATION_CAPACITY_BUDGETS),
            "enforcement": "APPLICATION_PRE_OPERATION_CHECKS",
            "atomic_filesystem_capacity_enforcement": False,
            "observed_final_inventory": {
                "directory_count": candidate_capacity["directory_count"],
                "file_count": candidate_capacity["file_count"],
                "total_bytes": candidate_capacity["total_bytes"],
            },
        },
        "result_hmac_sha256": "4" * 64,
    }
    result |= entry._reduced_assurance_disclosures(process_tree_containment="UNPROVABLE")
    return result, plan


def test_public_contract_and_frozen_identities() -> None:
    entry = load_entry()
    assert entry.PUBLIC_MODES == ("REHEARSAL", "AUTHORIZED_REPRODUCTION")
    assert entry.REHEARSAL_SCENARIOS == ("SUCCESS", "INJECT_FAILURE_AFTER_OUTPUT")
    assert entry.LOCK_SHA256 == ("7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E")
    assert entry.SPEC_SHA256 == ("2E1CF8BF22DE32ADCF99111D3D6CCD85059BE357678B0763AE6E7A3B8F15C112")
    assert entry.RAW_MANIFEST_SHA256 == (
        "4CD1702FD4236B70A29104C7367BD82FF84947630D0D00C32AD97C63AEE61CA1"
    )
    assert entry.ACCEPTED_SILVER_MANIFEST_SHA256 == (
        "0BB08F58D8799FFB693661DEE3DF8709AA85BFD537ECFFD07A23EC49BDDEA986"
    )
    assert entry.ACCEPTED_SILVER_PARTITION_SHA256 == (
        "C04C4FF68E46886CBCB05A861432F72A271D52FEB8D6CF3D575AC1206B311222"
    )
    assert entry.ACCEPTED_SILVER_RECORD_COUNT == 45_729
    assert entry.SYNTHETIC_RECORD_COUNT == 92
    assert entry.ROW_VOLATILE_FIELDS == ("created_at", "processing_time", "run_id")


def test_reduced_assurance_disclosures_are_exact_structural_fields() -> None:
    entry = load_entry()
    assert entry.TRUSTED_SYNTHETIC_ASSURANCE_PROFILE == (TRUSTED_SYNTHETIC_ASSURANCE_PROFILE)
    assert entry.EXACT_DATA_BEARING_ASSURANCE_PROFILE == (EXACT_DATA_BEARING_ASSURANCE_PROFILE)
    assert entry.SYNTHETIC_SUCCESS_STATUS == TRUSTED_SYNTHETIC_SUCCESS_STATUS
    assert dict(entry.REDUCED_ASSURANCE_DISCLOSURES) == {
        key: value
        for key, value in MANDATORY_REDUCED_ASSURANCE_DISCLOSURES.items()
        if key != "process_tree_containment"
    }

    exact = entry._reduced_assurance_disclosures(
        process_tree_containment="WINDOWS_JOB_OBJECT_ENFORCED"
    )
    assert exact == MANDATORY_REDUCED_ASSURANCE_DISCLOSURES
    entry._validate_reduced_assurance_disclosures(
        exact,
        process_tree_containment="WINDOWS_JOB_OBJECT_ENFORCED",
        stage="TEST_ASSURANCE",
    )

    for key in exact:
        missing = dict(exact)
        del missing[key]
        with pytest.raises(entry.ReproductionError) as refused:
            entry._validate_reduced_assurance_disclosures(
                missing,
                process_tree_containment="WINDOWS_JOB_OBJECT_ENFORCED",
                stage="TEST_ASSURANCE",
            )
        assert refused.value.code == "REDUCED_ASSURANCE_DISCLOSURE_INVALID"

    for invalid_status in (
        "PASS",
        "PASS_SYNTHETIC",
        "CONTAINED",
        "HERMETIC",
        "CLEAN_ENVIRONMENT",
    ):
        assert invalid_status != entry.SYNTHETIC_SUCCESS_STATUS


def test_application_capacity_rejects_each_one_over_before_governed_write() -> None:
    entry = load_entry()
    limits = entry.APPLICATION_CAPACITY_BUDGETS
    at_limit = {
        "file_count": limits["maximum_file_count"],
        "directory_count": limits["maximum_directory_count"],
        "total_bytes": limits["maximum_total_bytes"],
    }
    entry._require_application_capacity(**at_limit, stage="TEST_CAPACITY")

    for observed_key in at_limit:
        observed = dict(at_limit)
        observed[observed_key] += 1
        wrote = False

        with pytest.raises(entry.ReproductionError) as refused:
            entry._require_application_capacity(**observed, stage="TEST_CAPACITY")
            wrote = True
        assert refused.value.code == "APPLICATION_CAPACITY_EXCEEDED"
        assert wrote is False

    assert (
        MANDATORY_REDUCED_ASSURANCE_DISCLOSURES["atomic_filesystem_capacity_enforcement"] is False
    )


def test_protected_paths_arguments_environment_plans_and_handles_are_refused() -> None:
    entry = load_entry()
    synthetic_root = entry.EXPECTED_ROOT / entry.REHEARSAL_BASE_RELATIVE_PATH
    entry._require_no_protected_references(
        {
            "arguments": [str(synthetic_root / "rehearsal-safe" / "fixture.json")],
            "environment": {"MRIE_SYNTHETIC_ROOT": str(synthetic_root)},
            "plan": {"destination": str(synthetic_root / "rehearsal-safe")},
            "handles": [{"final_path": str(synthetic_root / "rehearsal-safe")}],
        },
        stage="TEST_PROTECTED_PATHS",
    )

    protected_child = entry.EXPECTED_ROOT / "data/raw/synthetic-must-not-read.json"
    protected_report = entry.EXPECTED_ROOT / entry.ACCEPTED_REPORT_RELATIVE_PATH / "report.md"
    forbidden_values = (
        {"path": str(protected_child)},
        {"arguments": ["--input", str(protected_child)]},
        {"environment": {"MRIE_INPUT": str(protected_child)}},
        {"plan": {"destination": str(protected_child)}},
        {"handles": [{"final_path": str(protected_child)}]},
        {"reports": [str(protected_report)]},
        {"reports": [str(entry.EXPECTED_ROOT / "reports/ir-r1-evidence")]},
    )
    for value in forbidden_values:
        with pytest.raises(entry.ReproductionError) as refused:
            entry._require_no_protected_references(value, stage="TEST_PROTECTED_PATHS")
        assert refused.value.code == "PROTECTED_DATA_REFERENCE_REJECTED"
        assert refused.value.stage == "TEST_PROTECTED_PATHS"


def test_parent_worker_claim_binds_the_exact_reduced_profile_transaction(
    tmp_path: Path,
) -> None:
    entry = load_entry()
    plan, plan_path, plan_sha256, plan_value = make_unit_plan(
        entry,
        tmp_path,
        "worker-claim-unit",
    )
    worker_python = plan.layout.scratch / "test-runtime/python.exe"
    worker_script = tmp_path / entry.PYTHON_SCRIPT_RELATIVE_PATH
    environment = {
        "MRIE_PHASE3D_LAUNCH_SECRET": base64.b64encode(UNIT_LAUNCH_SECRET).decode("ascii"),
        "PYTHONNOUSERSITE": "1",
        "TEMP": str(plan.layout.scratch / "temp"),
    }
    payload = entry._worker_claim_payload(
        plan,
        plan_payload=plan_path.read_bytes(),
        plan_sha256=plan_sha256,
        claim_nonce=str(plan_value["worker_claim_nonce"]),
        launch_secret=UNIT_LAUNCH_SECRET,
        worker_python=worker_python,
        worker_script=worker_script,
        environment=environment,
        runtime_bindings=None,
    )
    claim = json.loads(payload)

    assert claim["schema_version"] == entry.WORKER_CLAIM_SCHEMA_VERSION
    assert claim["mode"] == "REHEARSAL"
    assert claim["assurance_profile"] == TRUSTED_SYNTHETIC_ASSURANCE_PROFILE
    assert claim["transaction_id"] == "trusted-synthetic:worker-claim-unit:1"
    assert claim["ordinal"] == 1
    assert claim["plan_sha256"] == plan_sha256
    assert claim["claim_nonce"] == plan_value["worker_claim_nonce"]
    assert claim["environment_sha256"] == entry._environment_sha256(environment)
    assert claim["job_contract"] == entry._worker_job_contract(
        claim_nonce=str(plan_value["worker_claim_nonce"])
    )
    assert claim["job_contract"]["name"] == (
        f"Local\\MRIE_PHASE3D_SYNTHETIC_{plan_value['worker_claim_nonce']}"
    )
    assert claim["job_contract"]["worker_query_before_plan"] is True
    assert claim["handle_contract"] == entry._worker_handle_contract()
    assert claim["application_capacity"] == {
        "configured_budgets": dict(entry.APPLICATION_CAPACITY_BUDGETS),
        "enforcement": "APPLICATION_PRE_OPERATION_CHECKS",
        "atomic_filesystem_capacity_enforcement": False,
    }
    assert claim["protected_reference_admission"] == (
        "DECLARED_PATHS_ARGUMENTS_ENVIRONMENT_HANDLES_AND_PLAN_REJECTED_BEFORE_PROCESS_CREATE"
    )
    assert claim["argument_contract"]["option_order"] == [
        "--worker-claim",
        "--worker-claim-sha256",
        "--worker-plan",
        "--worker-plan-sha256",
    ]
    assert set(claim["evidence_reservations"]) == {
        "worker_claim",
        "worker_plan",
        "worker_start",
        "worker_result",
        "dependency_import_inventory",
        "candidate_complete",
        "terminal",
        "registry",
    }
    entry._validate_reduced_assurance_disclosures(
        claim,
        process_tree_containment="UNPROVABLE",
        stage="TEST_WORKER_CLAIM",
    )
    entry._require_no_protected_references(
        claim,
        stage="TEST_WORKER_CLAIM",
        root=tmp_path,
    )

    supplied_hmac = claim.pop("claim_hmac_sha256")
    expected_hmac = (
        hmac.new(
            UNIT_LAUNCH_SECRET,
            entry._canonical_json_bytes(claim, maximum=entry.MAX_WORKER_CLAIM_BYTES),
            hashlib.sha256,
        )
        .hexdigest()
        .upper()
    )
    assert supplied_hmac == expected_hmac

    data_bearing_plan = entry.ReproductionPlan(
        mode="AUTHORIZED_REPRODUCTION",
        scenario=plan.scenario,
        reproduction_id=plan.reproduction_id,
        root=plan.root,
        layout=plan.layout,
        started_at=plan.started_at,
        enforce_governance=plan.enforce_governance,
        monotonic_deadline=plan.monotonic_deadline,
        assurance_profile=EXACT_DATA_BEARING_ASSURANCE_PROFILE,
    )
    with pytest.raises(entry.ReproductionError) as refused:
        entry._worker_claim_payload(
            data_bearing_plan,
            plan_payload=plan_path.read_bytes(),
            plan_sha256=plan_sha256,
            claim_nonce=str(plan_value["worker_claim_nonce"]),
            launch_secret=UNIT_LAUNCH_SECRET,
            worker_python=worker_python,
            worker_script=worker_script,
            environment=environment,
            runtime_bindings=None,
        )
    assert refused.value.code == "REDUCED_ASSURANCE_DATA_BEARING_REJECTED"


def test_reduced_assurance_evidence_cannot_enter_data_bearing_execution(
    tmp_path: Path,
) -> None:
    entry = load_entry()
    rehearsal, _plan_path, _plan_sha256, _plan_value = make_unit_plan(
        entry,
        tmp_path,
        "data-bearing-refusal-unit",
    )
    data_bearing = entry.ReproductionPlan(
        mode="AUTHORIZED_REPRODUCTION",
        scenario=rehearsal.scenario,
        reproduction_id=rehearsal.reproduction_id,
        root=rehearsal.root,
        layout=rehearsal.layout,
        started_at=rehearsal.started_at,
        enforce_governance=True,
        monotonic_deadline=rehearsal.monotonic_deadline,
        assurance_profile=EXACT_DATA_BEARING_ASSURANCE_PROFILE,
    )
    recovery = entry.ExecutionRecoveryState(
        terminal=None,
        command_refs=[],
        process_tree_safety=entry.ProcessTreeSafety(),
        runtime_ownership=entry.DependencyRuntimeOwnership(),
    )

    with pytest.raises(entry.ReproductionError) as refused:
        entry._execute_reproduction_plan_once(data_bearing, recovery)
    assert refused.value.code == "REDUCED_ASSURANCE_DATA_BEARING_REJECTED"
    assert refused.value.stage == "AUTHORITY"
    assert not (data_bearing.layout.artifacts / "worker-claim.json").exists()


def test_parent_worker_claim_authenticates_before_plan_binding(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    entry = load_entry()
    plan, plan_path, plan_sha256, plan_value = make_unit_plan(
        entry,
        tmp_path,
        "worker-claim-auth-unit",
    )
    worker_python = plan.layout.scratch / "test-runtime/python.exe"
    worker_python.parent.mkdir(parents=True)
    worker_python.write_bytes(b"MZ-fake-runtime-for-claim-test")
    worker_script = tmp_path / entry.PYTHON_SCRIPT_RELATIVE_PATH
    encoded_secret = base64.b64encode(UNIT_LAUNCH_SECRET).decode("ascii")
    monkeypatch.setenv(entry.LAUNCH_SECRET_ENVIRONMENT, encoded_secret)
    environment = dict(os.environ)
    payload = entry._worker_claim_payload(
        plan,
        plan_payload=plan_path.read_bytes(),
        plan_sha256=plan_sha256,
        claim_nonce=str(plan_value["worker_claim_nonce"]),
        launch_secret=UNIT_LAUNCH_SECRET,
        worker_python=worker_python,
        worker_script=worker_script,
        environment=environment,
        runtime_bindings=None,
    )
    claim_path = tmp_path / str(plan_value["worker_claim"])
    claim_sha256 = entry._write_new(
        claim_path,
        payload,
        tmp_path,
        stage="TEST_WORKER_CLAIM",
    )
    monkeypatch.setattr(entry.os, "getppid", entry.os.getpid)

    claim, consumed_secret = entry._validate_worker_claim_stdlib(
        claim_path,
        claim_sha256,
        plan_path,
        plan_sha256,
        expected_root=tmp_path,
    )
    assert consumed_secret == UNIT_LAUNCH_SECRET
    assert entry.LAUNCH_SECRET_ENVIRONMENT not in os.environ

    validated_plan = entry._validate_worker_plan_stdlib(
        plan_path,
        plan_sha256,
        expected_root=tmp_path,
    )
    entry._validate_plan_claim_binding(
        validated_plan,
        claim,
        plan_sha256,
        stage="TEST_WORKER_CLAIM",
    )


def test_deferred_sigint_preserves_a_cleanup_unsafe_primary_failure() -> None:
    entry = load_entry()
    primary = entry.ReproductionError(
        "PRIMARY_CLEANUP_UNSAFE",
        "primary failure",
        stage="TEST",
        cleanup_safe=False,
    )
    with (
        pytest.raises(entry.ReproductionError) as caught,
        entry._defer_sigint_during_native_transition(),
    ):
        queue_catchable_sigint()
        raise primary
    assert caught.value is primary
    assert caught.value.cleanup_safe is False
    assert any("SIGINT was deferred" in note for note in caught.value.__notes__)


@pytest.mark.parametrize(
    ("process_tree_empty", "job_proof", "expected_safe"),
    [(False, False, False), (True, True, True), (True, False, False)],
)
def test_tracked_job_updates_safety_from_owned_result_before_keyboard_interrupt(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    process_tree_empty: bool,
    job_proof: bool,
    expected_safe: bool,
) -> None:
    entry = load_entry()
    result = entry.CommandResult(
        exit_code=None,
        classification="INTERRUPTED",
        stdout=empty_capture(entry),
        stderr=empty_capture(entry),
        process_tree_empty=process_tree_empty,
        active_processes_after=0 if process_tree_empty else -1,
        termination_reason="INTERRUPTED",
        capture_status="COMPLETE",
        process_tree_status="EMPTY" if process_tree_empty else "UNCERTAIN",
        job_membership_confirmed=job_proof,
        job_limits_confirmed=job_proof,
        inherited_handle_policy_confirmed=job_proof,
    )

    def interrupted_job(
        _arguments: object,
        *,
        cwd: Path,
        environment: object,
        timeout_seconds: float,
        retain_stdout_bytes: int,
        result_ownership: object,
        job_name: str | None,
    ) -> NoReturn:
        del cwd, environment, timeout_seconds, retain_stdout_bytes
        assert job_name is None
        result_ownership.result = result
        result_ownership.cleanup_safe = entry._command_tree_proved_empty(result)
        result_ownership.native_release_complete = True
        raise KeyboardInterrupt

    monkeypatch.setattr(entry, "_run_bounded_job", interrupted_job)
    safety = entry.ProcessTreeSafety()
    with pytest.raises(KeyboardInterrupt):
        entry._run_tracked_job(
            ["synthetic-command"],
            cwd=tmp_path,
            environment={},
            timeout_seconds=1.0,
            process_tree_safety=safety,
        )
    assert safety.proved_empty is expected_safe


def test_git_and_dependency_close_handoffs_survive_deferred_sigint() -> None:
    entry = load_entry()

    class InterruptingHandle:
        closed = False

        def close(self) -> None:
            self.closed = True
            queue_catchable_sigint()

    git_handle = InterruptingHandle()
    boundary = entry.GitBoundary(
        config_handle=git_handle,
        config_identity=(1, 2, 3, 4),
        objects_inventory={},
        worktree_namespace={},
        prohibited_metadata=(),
    )
    with pytest.raises(KeyboardInterrupt):
        entry._close_git_boundary(boundary)
    assert git_handle.closed is True
    assert boundary.closed is True

    module_name = "phase3d_dependency_close_sigint_unit"
    module = ModuleType(module_name)
    sys.modules[module_name] = module

    class InterruptingAttestation:
        closed = False

        def close(self) -> None:
            self.closed = True
            queue_catchable_sigint()

    attestation = InterruptingAttestation()
    lease = entry.DependencyRuntimeLease(
        module_name=module_name,
        module=module,
        attestation=attestation,
        evidence={},
    )
    with pytest.raises(KeyboardInterrupt):
        entry._close_dependency_runtime(lease)
    assert attestation.closed is True
    assert lease.closed is True
    assert module_name not in sys.modules


def test_offline_guard_rejects_the_actual_live_provider_module(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    entry = load_entry()
    monkeypatch.setitem(
        sys.modules,
        "mrie.sources.yfinance_live",
        ModuleType("mrie.sources.yfinance_live"),
    )
    with pytest.raises(entry.ReproductionError) as blocked:
        entry._assert_live_provider_modules_absent(stage="OFFLINE_GUARD_TEST")
    assert blocked.value.code == "LIVE_PROVIDER_MODULE_LOADED"
    assert blocked.value.stage == "OFFLINE_GUARD_TEST"


def test_in_process_rehearsal_uses_real_stores_but_cannot_claim_contained_pass(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Exercise actual raw stores, silver builder, verifier, and typed Parquet rows."""
    entry = load_entry()
    seed_unit_root(tmp_path)

    def network_forbidden(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("the offline rehearsal attempted network access")

    monkeypatch.setattr(socket, "create_connection", network_forbidden)
    monkeypatch.setattr(socket, "getaddrinfo", network_forbidden)
    monkeypatch.setattr(socket.socket, "connect", network_forbidden)

    terminal, exit_code = entry.run_rehearsal(
        tmp_path,
        reproduction_id="real-production-unit",
        scenario="SUCCESS",
        enforce_governance=False,
        now=FIXED_NOW,
    )

    assert exit_code == 2
    assert terminal["status"] == "FAIL_CLOSED"
    assert terminal["terminal_stage"] == "WORKER_RESULT"
    assert terminal["reason_code"] == "PROCESS_TREE_CONTAINMENT_UNPROVABLE"
    assert terminal["process_tree_containment"] == "UNPROVABLE"
    assert terminal["authority_disposition"] == "NO_TIER_1_AUTHORITY_GRANTED_OR_CONSUMED"
    assert terminal["boundaries"]["accepted_artifact_access"] == "NONE"
    assert terminal["boundaries"]["accepted_artifact_content_access"] == "NONE"
    assert terminal["boundaries"]["live_client_imported"] is False
    assert terminal["boundaries"]["network_or_source_contact"] == "NONE"
    assert terminal["boundaries"]["accepted_artifact_mutation"] == "PROHIBITED"
    assert terminal["boundaries"]["canonical_venv_mutation"] == "PROHIBITED"
    assert terminal["boundaries"]["gold_or_report_generation"] == "PROHIBITED"

    run_root = rehearsal_run_root(entry, tmp_path, "real-production-unit")
    worker_result = read_json(run_root / "evidence/artifacts/worker-result.json")
    assert worker_result["status"] == TRUSTED_SYNTHETIC_WORKER_VERIFIED_STATUS
    assert worker_result["process_tree_containment"] == "UNPROVABLE"
    stable = worker_result["stable_equivalence"]
    assert stable["result"] == "STABLE_EQUIVALENCE_CONFIRMED"
    assert stable["record_count"] == 92
    assert stable["stable_rows_equal"] is True
    assert stable["stable_manifest_equal"] is True
    assert stable["coverage_equal"] is True
    assert stable["quality_decisions_equal"] is True
    assert stable["run_decisions_equal"] is True
    assert stable["parent_raw_identity_equal"] is True
    assert stable["physical_partition_hashes_equal"] is False

    from mrie.paths import safe_read_bytes
    from mrie.silver.manifests import ADMISSION_LABELS, OBSERVATIONS_PARTITION_NAME
    from mrie.silver.normalize import observation_arrow_schema, read_observation_table
    from mrie.silver.publish import verify_silver_snapshot
    from mrie.silver.reader import load_raw_snapshot

    fixture_root = run_root / "fixtures/project"
    accepted_base = fixture_root / "data/silver/accepted"
    reproduced_base = fixture_root / "data/silver/reproduced"
    accepted_snapshot = accepted_base / SILVER_SNAPSHOT_ID
    reproduced_snapshot = reproduced_base / SILVER_SNAPSHOT_ID
    accepted_partition = accepted_snapshot / OBSERVATIONS_PARTITION_NAME
    reproduced_partition = reproduced_snapshot / OBSERVATIONS_PARTITION_NAME

    evidence = load_raw_snapshot(
        fixture_root,
        Path("data/raw/yahoo"),
        RAW_SNAPSHOT_ID,
    )
    assert [instrument.symbol for instrument in evidence.instruments] == ["XLK", "XLF", "SPY"]
    assert {instrument.source_manifest.source_type for instrument in evidence.instruments} == {
        "SYNTHETIC_TEST"
    }
    assert {instrument.source_manifest.licensing_status for instrument in evidence.instruments} == {
        "SYNTHETIC_ONLY"
    }
    assert evidence.instruments[0].parsed.records[-1].cash_distribution == Decimal("0.25")
    assert evidence.instruments[1].parsed.records[1].split_factor == Decimal(2)
    assert evidence.instruments[2].parsed.records[0].capital_gains == Decimal("0.5")

    accepted_table = read_observation_table(safe_read_bytes(accepted_partition, fixture_root))
    reproduced_table = read_observation_table(safe_read_bytes(reproduced_partition, fixture_root))
    assert accepted_table.schema == observation_arrow_schema()
    assert reproduced_table.schema == observation_arrow_schema()
    assert accepted_table.num_rows == reproduced_table.num_rows == 92

    rows = reproduced_table.to_pylist()
    field_counts = Counter(row["field_name"] for row in rows)
    assert field_counts == {
        "price.open": 15,
        "price.high": 15,
        "price.low": 15,
        "price.close": 15,
        "price.adjusted_close": 15,
        "volume.shares": 15,
        "distribution.cash_per_share": 1,
        "corporate_action.split_factor": 1,
    }
    assert {row["schema_version"] for row in rows} == {"mrie.observation.v1"}
    assert {row["transformation_version"] for row in rows} == {"mrie.silver.yfinance.v1"}
    assert all(row["quality_flags"] == list(ADMISSION_LABELS) for row in rows)
    assert all(row["availability_time"] == RETRIEVAL_TIME for row in rows)
    adjusted = [row for row in rows if row["field_name"] == "price.adjusted_close"]
    closes = [row for row in rows if row["field_name"] == "price.close"]
    volumes = [row for row in rows if row["field_name"] == "volume.shares"]
    dividends = [row for row in rows if row["field_name"] == "distribution.cash_per_share"]
    splits = [row for row in rows if row["field_name"] == "corporate_action.split_factor"]
    assert {row["price_basis"] for row in adjusted} == {"TOTAL_RETURN_ADJUSTED"}
    assert {row["price_basis"] for row in closes} == {"RAW"}
    assert {row["currency"] for row in volumes} == {None}
    assert {row["unit"] for row in volumes} == {"shares"}
    assert len(dividends) == 1
    assert dividends[0]["symbol"] == "XLK"
    assert dividends[0]["analytical_role"] == "ADJUSTMENT_INPUT"
    assert dividends[0]["numeric_value"] == 0.25
    assert len(splits) == 1
    assert splits[0]["symbol"] == "XLF"
    assert splits[0]["numeric_value"] == 2.0
    assert not any(row["field_name"].startswith("capital") for row in rows)
    assert len({row["observation_id"] for row in rows}) == len(rows)

    for silver_base in (accepted_base, reproduced_base):
        verification = verify_silver_snapshot(
            fixture_root,
            silver_base.relative_to(fixture_root),
            SILVER_SNAPSHOT_ID,
        )
        assert verification.status == "PASS"
        assert verification.record_count == 92
        assert verification.findings == ()

    marker = read_json(run_root / "evidence/artifacts/candidate-complete.json")
    assert marker["record_count"] == 92
    assert marker["verification"]["status"] == "SYNTHETIC_SNAPSHOT_VERIFIED"
    assert marker["reference_inventory_before"] == marker["reference_inventory_after"]
    assert read_json(run_root / "terminal.json") == terminal
    assert (run_root / "terminal.json").stat().st_size <= entry.MAX_JSON_EVIDENCE_BYTES
    assert accepted_snapshot.is_dir()
    assert reproduced_snapshot.is_dir()
    assert (run_root / "scratch-environment").is_dir()
    assert terminal["cleanup"]["uncertainty"] is True
    assert not (tmp_path / "data").exists()


def test_rehearsal_dispatches_through_the_single_shared_pipeline(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    entry = load_entry()
    plans: list[object] = []

    def execute(plan: object) -> tuple[dict[str, object], int]:
        plans.append(plan)
        return {"status": "SPY"}, 0

    monkeypatch.setattr(entry, "_execute_reproduction_plan", execute)
    terminal, exit_code = entry.run_rehearsal(
        tmp_path,
        reproduction_id="dispatch-unit",
        scenario="SUCCESS",
        enforce_governance=False,
        now=FIXED_NOW,
    )
    assert (terminal, exit_code) == ({"status": "SPY"}, 0)
    assert len(plans) == 1
    assert plans[0].mode == "REHEARSAL"
    assert plans[0].scenario == "SUCCESS"
    assert not hasattr(entry, "_synthetic_rows")
    assert not hasattr(entry, "_json_lines")


def test_injected_failure_preserves_artifacts_without_process_tree_proof(
    tmp_path: Path,
) -> None:
    entry = load_entry()
    seed_unit_root(tmp_path)
    terminal, exit_code = entry.run_rehearsal(
        tmp_path,
        reproduction_id="post-verify-failure-unit",
        scenario="INJECT_FAILURE_AFTER_OUTPUT",
        enforce_governance=False,
        now=FIXED_NOW,
    )

    assert exit_code == 2
    assert terminal["status"] == "FAIL_CLOSED"
    assert terminal["reason_code"] == "INJECTED_FAILURE_AFTER_OUTPUT"
    assert terminal["terminal_stage"] == "WORKER_POST_VERIFY"
    assert terminal["cleanup"] == {
        "partial_output": "UNCERTAIN",
        "scratch_environment": "UNCERTAIN",
        "uncertainty": True,
        "error_codes": [],
    }

    run_root = rehearsal_run_root(entry, tmp_path, "post-verify-failure-unit")
    fixture_root = run_root / "fixtures/project"
    marker = read_json(run_root / "evidence/artifacts/candidate-complete.json")
    assert marker["record_count"] == 92
    assert marker["verification"]["status"] == "SYNTHETIC_SNAPSHOT_VERIFIED"
    assert marker["reference_inventory_before"] == marker["reference_inventory_after"]
    assert (fixture_root / "data/raw/yahoo").is_dir()
    assert (fixture_root / "data/silver/accepted" / SILVER_SNAPSHOT_ID).is_dir()
    assert (fixture_root / "data/silver/reproduced").is_dir()
    assert (run_root / "scratch-environment").is_dir()
    assert not (tmp_path / "data").exists()

    artifacts = run_root / "evidence/artifacts"
    preterminal_census = read_json(artifacts / "namespace-preterminal.json")
    cleanup_census = read_json(artifacts / "namespace-cleanup.json")
    recovery_paths = sorted(artifacts.glob("namespace-recovery-*.json"))
    assert recovery_paths
    recovery_census = read_json(recovery_paths[-1])
    for census in (preterminal_census, cleanup_census, recovery_census):
        output_inventory = census["namespace_inventories"]["output"]
        output_projection = census["member_projections"]["output"]
        assert "state" not in output_inventory
        assert output_inventory["file_count"] > 0
        assert output_projection["state"] == "PRESENT"
        assert output_projection["file_count"] == output_inventory["file_count"]
        assert output_projection["total_bytes"] == output_inventory["total_bytes"]

    recovery_ordinal = recovery_paths[-1].stem.removeprefix("namespace-recovery-")
    recovery_transition = read_json(artifacts / f"transaction-{recovery_ordinal}-fail-closed.json")
    assert recovery_transition["details"]["primary_failure"] == terminal["primary_failure"]
    assert recovery_transition["details"]["primary_failure"]["reason_code"] == (
        "INJECTED_FAILURE_AFTER_OUTPUT"
    )
    assert recovery_transition["details"]["cleanup"] == terminal["cleanup"]
    assert recovery_transition["details"]["persistent_snapshot"]["path"].endswith(
        recovery_paths[-1].name
    )


def test_cleanup_uncertainty_is_never_reported_as_absent(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    entry = load_entry()
    seed_unit_root(tmp_path)
    real_remove = entry._remove_owned_tree
    calls = 0

    def fail_after_tree_empty(_plan: object, recovery: object) -> NoReturn:
        recovery.process_tree_safety.proved_empty = True
        raise entry.ReproductionError(
            "INJECTED_FAILURE_AFTER_OUTPUT",
            "injected test failure",
            stage="WORKER_POST_VERIFY",
        )

    def uncertain_remove(
        path: Path,
        expected: object,
        root: Path,
        *,
        monotonic_deadline: float,
    ) -> None:
        nonlocal calls
        assert monotonic_deadline > time.monotonic()
        calls += 1
        if calls == 1:
            raise entry.ReproductionError(
                "INJECTED_CLEANUP_UNCERTAINTY",
                "cleanup uncertainty",
                stage="CLEANUP",
            )
        real_remove(path, expected, root, monotonic_deadline=monotonic_deadline)

    monkeypatch.setattr(entry, "_execute_reproduction_plan_once", fail_after_tree_empty)
    monkeypatch.setattr(entry, "_remove_owned_tree", uncertain_remove)
    terminal, exit_code = entry.run_rehearsal(
        tmp_path,
        reproduction_id="cleanup-unit",
        scenario="SUCCESS",
        enforce_governance=False,
        now=FIXED_NOW,
    )
    assert exit_code == 2
    assert terminal["status"] == "FAIL_CLOSED"
    assert terminal["cleanup"]["uncertainty"] is True
    assert terminal["cleanup"]["partial_output"] == "UNCERTAIN"
    assert terminal["cleanup"]["scratch_environment"] == "REMOVED_AND_ABSENT"
    assert terminal["cleanup"]["error_codes"] == ["INJECTED_CLEANUP_UNCERTAINTY"]
    run_root = rehearsal_run_root(entry, tmp_path, "cleanup-unit")
    assert (run_root / "fixtures/project/data/silver/reproduced").is_dir()
    assert not (run_root / "scratch-environment").exists()


@pytest.mark.parametrize(
    ("termination_reason", "process_tree_empty", "job_membership_confirmed"),
    [
        ("PROCESS_TREE_UNCERTAIN", False, False),
        ("CAPTURE_DRAIN_TIMEOUT", False, False),
        (None, True, False),
    ],
)
def test_process_tree_capture_or_job_uncertainty_prohibits_any_cleanup(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    termination_reason: str | None,
    process_tree_empty: bool,
    job_membership_confirmed: bool,
) -> None:
    entry = load_entry()
    plan, _capacity_ledger = make_transactional_unit_plan(
        entry,
        tmp_path,
        "tree-uncertain-unit",
        enforce_governance=True,
        git={"head": "a" * 40},
    )
    layout = plan.layout
    runtime = valid_runtime_bindings(entry)
    worker_python = tmp_path / "runtime/python.exe"
    worker_python.parent.mkdir()
    worker_python.write_bytes(b"MZ-fake-project-local-runtime")

    def provision(
        _plan: object,
        _commands: object,
        *,
        monotonic_deadline: float,
        process_tree_safety: object,
        runtime_lease: object,
    ) -> tuple[Path, Path, dict[str, object]]:
        assert monotonic_deadline > time.monotonic()
        assert process_tree_safety.proved_empty is True
        assert runtime_lease is lease
        (layout.scratch / "temp").mkdir()
        return worker_python, tmp_path / "scripts/phase3_silver_reproduction.py", runtime

    launch: dict[str, object] = {}
    remove_calls: list[Path] = []
    lease = entry.DependencyRuntimeLease(
        module_name="phase3d_process_tree_unit",
        module=ModuleType("phase3d_process_tree_unit"),
        attestation=object(),
        evidence={"status": "TEST_ONLY"},
    )

    def attest_runtime(
        _root: Path,
        *,
        monotonic_deadline: float,
        ownership: object,
    ) -> object:
        assert monotonic_deadline > time.monotonic()
        ownership.lease = lease
        return lease

    def validate_runtime(
        observed: object,
        _root: Path,
        *,
        monotonic_deadline: float,
    ) -> None:
        assert observed is lease
        assert monotonic_deadline > time.monotonic()
        lease.validated = True

    def close_runtime(observed: object) -> None:
        assert observed is lease
        lease.closed = True

    def run_worker(
        arguments: object,
        *,
        cwd: Path,
        environment: object,
        timeout_seconds: float,
        process_tree_safety: object,
        job_name: str,
    ) -> object:
        assert isinstance(arguments, list)
        assert isinstance(environment, dict)
        worker_claim = read_json(Path(arguments[10]))
        assert job_name == worker_claim["job_contract"]["name"]
        assert job_name == entry._worker_job_name(str(worker_claim["claim_nonce"]))
        launch["arguments"] = list(arguments)
        launch["cwd"] = cwd
        launch["environment"] = dict(environment)
        launch["timeout_seconds"] = timeout_seconds
        result = make_command_result(
            entry,
            tmp_path,
            list(arguments),
            dict(environment),
            cwd,
            exit_code=0 if termination_reason is None else None,
            termination_reason=termination_reason,
            process_tree_empty=process_tree_empty,
            job_membership_confirmed=job_membership_confirmed,
        )
        process_tree_safety.proved_empty = (
            result.process_tree_empty
            and result.active_processes_after == 0
            and result.process_tree_status == "EMPTY"
            and result.job_membership_confirmed
            and result.job_limits_confirmed
            and result.inherited_handle_policy_confirmed
        )
        return result

    monkeypatch.setattr(entry, "_provision_rehearsal_runtime", provision)
    monkeypatch.setattr(entry, "_attest_dependency_runtime", attest_runtime)
    monkeypatch.setattr(entry, "_validate_dependency_runtime", validate_runtime)
    monkeypatch.setattr(entry, "_close_dependency_runtime", close_runtime)
    monkeypatch.setattr(entry, "_run_tracked_job", run_worker)
    monkeypatch.setattr(
        entry,
        "_remove_owned_tree",
        lambda path, _identity, _root, *, monotonic_deadline: remove_calls.append(path),
    )

    terminal, exit_code = entry._execute_reproduction_plan(plan)
    assert exit_code == 2
    assert terminal["reason_code"] == "WORKER_PROCESS_TREE_FAILED"
    assert terminal["cleanup"]["uncertainty"] is True
    assert terminal["cleanup"]["partial_output"] == "UNCERTAIN"
    assert terminal["cleanup"]["scratch_environment"] == "UNCERTAIN"
    assert remove_calls == []
    assert layout.output.is_dir()
    assert layout.scratch.is_dir()

    arguments = launch["arguments"]
    environment = launch["environment"]
    assert isinstance(arguments, list)
    assert isinstance(environment, dict)
    assert arguments[:6] == [
        str(worker_python),
        "-I",
        "-S",
        "-B",
        "-P",
        "-c",
    ]
    assert arguments[6] == entry.WORKER_STDLIB_BOOTSTRAP
    assert Path(arguments[7]) == tmp_path
    assert Path(arguments[8]) == tmp_path / "scripts/phase3_silver_reproduction.py"
    assert (
        arguments[9]
        == hashlib.sha256((tmp_path / "scripts/phase3_silver_reproduction.py").read_bytes())
        .hexdigest()
        .upper()
    )
    claim_path = Path(arguments[10])
    assert claim_path == (
        rehearsal_run_root(entry, tmp_path, "tree-uncertain-unit")
        / "evidence/artifacts/worker-claim.json"
    )
    assert arguments[11] == hashlib.sha256(claim_path.read_bytes()).hexdigest().upper()
    plan_path = Path(arguments[12])
    assert plan_path == (
        rehearsal_run_root(entry, tmp_path, "tree-uncertain-unit")
        / "evidence/artifacts/worker-plan.json"
    )
    assert arguments[13] == hashlib.sha256(plan_path.read_bytes()).hexdigest().upper()
    encoded_secret = environment[entry.LAUNCH_SECRET_ENVIRONMENT]
    assert isinstance(encoded_secret, str)
    secret = base64.b64decode(encoded_secret, validate=True)
    assert len(secret) == entry.LAUNCH_SECRET_BYTES
    assert encoded_secret not in " ".join(arguments)
    assert entry.LAUNCH_SECRET_ENVIRONMENT not in os.environ
    planned = read_json(plan_path)
    assert planned["launch_secret_sha256"] == hashlib.sha256(secret).hexdigest().upper()
    assert launch["cwd"] == tmp_path
    timeout_seconds = launch["timeout_seconds"]
    assert isinstance(timeout_seconds, float)
    assert 0 < timeout_seconds <= entry.MAX_WHOLE_RUN_SECONDS


@pytest.mark.parametrize("process_tree_proved_empty", [False, True])
def test_generic_precommit_failure_cleans_only_with_process_tree_proof(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    process_tree_proved_empty: bool,
) -> None:
    entry = load_entry()
    ownership = entry.CommittedOutcomeOwnership()
    plan, _capacity_ledger = make_transactional_unit_plan(
        entry,
        tmp_path,
        "generic-recovery-unit",
        outcome_ownership=ownership,
    )
    layout = plan.layout
    cleanup_calls: list[tuple[Path, float]] = []
    real_remove = entry._remove_owned_tree

    def fail_before_commit(_plan: object, recovery: object) -> NoReturn:
        recovery.terminal = entry._terminal_base(
            mode="REHEARSAL",
            scenario="SUCCESS",
            reproduction_id="generic-recovery-unit",
            started_at="2026-10-18T20:00:00Z",
        )
        recovery.terminal |= {
            "status": TRUSTED_SYNTHETIC_SUCCESS_STATUS,
            "stable_equivalence": {"result": "STABLE_EQUIVALENCE_CONFIRMED"},
            "candidate_output_inventory": {"file_count": 1},
            "retained_evidence": {"output": "must-not-survive"},
        }
        recovery.process_tree_safety.proved_empty = process_tree_proved_empty
        raise RuntimeError("synthetic generic precommit failure")

    def tracked_remove(
        path: Path,
        expected: object,
        root: Path,
        *,
        monotonic_deadline: float,
    ) -> None:
        assert monotonic_deadline > time.monotonic()
        cleanup_calls.append((path, monotonic_deadline))
        real_remove(path, expected, root, monotonic_deadline=monotonic_deadline)

    monkeypatch.setattr(entry, "_execute_reproduction_plan_once", fail_before_commit)
    monkeypatch.setattr(entry, "_remove_owned_tree", tracked_remove)
    terminal, exit_code = entry._execute_reproduction_plan(plan)

    assert exit_code == 2
    assert terminal["status"] == "FAIL_CLOSED"
    assert terminal["reason_code"] == "UNCLASSIFIED_REPRODUCTION_FINALIZATION_FAILURE"
    assert "stable_equivalence" not in terminal
    assert "candidate_output_inventory" not in terminal
    assert "output" not in terminal["retained_evidence"]
    assert terminal["cleanup"]["uncertainty"] is (not process_tree_proved_empty)
    if process_tree_proved_empty:
        assert [path for path, _deadline in cleanup_calls] == [layout.output, layout.scratch]
        assert not layout.output.exists()
        assert not layout.scratch.exists()
    else:
        assert cleanup_calls == []
        assert layout.output.is_dir()
        assert layout.scratch.is_dir()
    assert read_json(layout.terminal) == terminal
    assert ownership.value == (terminal, 2)


def test_streaming_cleanup_is_member_depth_and_deadline_bounded() -> None:
    source = SCRIPT.read_text("utf-8")
    cleanup = source[
        source.index("def _remove_owned_tree(") : source.index("class _StreamAccumulator:")
    ]
    assert "entries = os.scandir(directory)" in cleanup
    assert "entry = next(entries)" in cleanup
    assert "list(os.scandir" not in cleanup
    assert "removed_entries > MAX_ARCHIVE_MEMBERS" in cleanup
    assert "depth > MAX_CLEANUP_DEPTH" in cleanup
    assert cleanup.count("_require_grace(monotonic_deadline") >= 3


def test_recovery_retries_keyboard_interrupt_and_durable_outcome_wins(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    entry = load_entry()
    layout = entry._make_rehearsal_layout(tmp_path, "recovery-retry-unit")
    ownership = entry.CommittedOutcomeOwnership()
    plan = entry.ReproductionPlan(
        mode="REHEARSAL",
        scenario="SUCCESS",
        reproduction_id="recovery-retry-unit",
        root=tmp_path,
        layout=layout,
        started_at=FIXED_NOW,
        enforce_governance=False,
        monotonic_deadline=time.monotonic() + 60.0,
        outcome_ownership=ownership,
    )

    def interrupted_once(_plan: object, recovery: object) -> NoReturn:
        recovery.process_tree_safety.proved_empty = True
        raise KeyboardInterrupt

    recoveries = 0

    def retry_recovery(
        _plan: object,
        _recovery: object,
        _failure: BaseException,
    ) -> tuple[dict[str, object], int]:
        nonlocal recoveries
        recoveries += 1
        if recoveries <= 2:
            raise KeyboardInterrupt
        return {"status": "FAIL_CLOSED", "attempts": recoveries}, 2

    monkeypatch.setattr(entry, "_execute_reproduction_plan_once", interrupted_once)
    monkeypatch.setattr(entry, "_recover_precommit_execution_failure", retry_recovery)
    assert entry._execute_reproduction_plan(plan) == (
        {"status": "FAIL_CLOSED", "attempts": 3},
        2,
    )

    committed = (
        {"status": TRUSTED_SYNTHETIC_SUCCESS_STATUS, "terminal_stage": "COMPLETE"},
        0,
    )
    ownership.value = committed

    def forbidden_recovery(*_args: object, **_kwargs: object) -> NoReturn:
        raise AssertionError("a durable outcome was incorrectly sent through recovery")

    monkeypatch.setattr(entry, "_recover_precommit_execution_failure", forbidden_recovery)
    assert entry._execute_reproduction_plan(plan) == committed


def test_keyboard_interrupt_before_terminal_commit_retracts_partial_pass(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    entry = load_entry()
    ownership = entry.CommittedOutcomeOwnership()
    plan, _capacity_ledger = make_transactional_unit_plan(
        entry,
        tmp_path,
        "precommit-interrupt-unit",
        outcome_ownership=ownership,
    )
    layout = plan.layout

    def interrupt_after_success_cleanup(_plan: object, recovery: object) -> NoReturn:
        recovery.process_tree_safety.proved_empty = True
        recovery.terminal = entry._terminal_base(
            mode="REHEARSAL",
            scenario="SUCCESS",
            reproduction_id="precommit-interrupt-unit",
            started_at="2026-10-18T20:00:00Z",
        )
        recovery.terminal |= {
            "status": TRUSTED_SYNTHETIC_SUCCESS_STATUS,
            "terminal_stage": "COMPLETE",
            "stable_equivalence": {"result": "STABLE_EQUIVALENCE_CONFIRMED"},
            "candidate_output_inventory": {"file_count": 1},
            "retained_evidence": {"output": "not-committed"},
        }
        raise KeyboardInterrupt

    monkeypatch.setattr(
        entry,
        "_execute_reproduction_plan_once",
        interrupt_after_success_cleanup,
    )
    terminal, exit_code = entry._execute_reproduction_plan(plan)
    assert exit_code == 2
    assert terminal["status"] == "FAIL_CLOSED"
    assert terminal["terminal_stage"] == "FINALIZATION"
    assert terminal["reason_code"] == "REPRODUCTION_FINALIZATION_INTERRUPTED"
    assert "stable_equivalence" not in terminal
    assert "candidate_output_inventory" not in terminal
    assert "output" not in terminal["retained_evidence"]
    assert not layout.output.exists()
    assert not layout.scratch.exists()
    assert ownership.value == (terminal, 2)
    assert read_json(layout.terminal) == terminal


def test_keyboard_interrupt_during_failure_completed_at_is_recovered_fail_closed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    entry = load_entry()
    ownership = entry.CommittedOutcomeOwnership()
    plan, _capacity_ledger = make_transactional_unit_plan(
        entry,
        tmp_path,
        "failure-completed-at-unit",
        outcome_ownership=ownership,
    )
    layout = plan.layout

    def classified_failure(_plan: object, recovery: object) -> NoReturn:
        recovery.process_tree_safety.proved_empty = True
        raise entry.ReproductionError(
            "SYNTHETIC_CLASSIFIED_FAILURE",
            "synthetic classified failure",
            stage="WORKER_TEST",
        )

    real_datetime = entry.datetime
    now_calls = 0

    class InterruptingDateTime:
        @classmethod
        def now(cls, timezone: object = None) -> datetime:
            del cls
            nonlocal now_calls
            now_calls += 1
            if now_calls == 1:
                raise KeyboardInterrupt
            return real_datetime.now(timezone)

    monkeypatch.setattr(entry, "_execute_reproduction_plan_once", classified_failure)
    monkeypatch.setattr(entry, "datetime", InterruptingDateTime)
    terminal, exit_code = entry._execute_reproduction_plan(plan)
    assert now_calls >= 2
    assert exit_code == 2
    assert terminal["status"] == "FAIL_CLOSED"
    assert terminal["terminal_stage"] == "FINALIZATION"
    assert terminal["reason_code"] == "REPRODUCTION_FINALIZATION_INTERRUPTED"
    assert "stable_equivalence" not in terminal
    assert not layout.output.exists()
    assert not layout.scratch.exists()
    assert ownership.value == (terminal, 2)
    assert read_json(layout.terminal) == terminal


@pytest.mark.parametrize(
    "failure_point",
    [
        "dependency_sigint",
        "git_sigint",
        "completed_at_sigint",
        "dependency_reproduction_error",
        "dependency_runtime_error",
    ],
)
def test_late_failure_after_output_binding_preserves_exact_output_and_never_commits_pass(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    failure_point: str,
) -> None:
    entry = load_entry()
    reproduction_id = f"{failure_point.replace('_', '-')}-unit"
    ownership = entry.CommittedOutcomeOwnership()
    module_name = f"phase3d_{failure_point}_pipeline_unit"
    module = ModuleType(module_name)
    sys.modules[module_name] = module

    class ClosingAttestation:
        closed = False

        def close(self) -> None:
            self.closed = True
            if failure_point == "dependency_sigint":
                queue_catchable_sigint()

    class ClosingGitHandle:
        closed = False

        def close(self) -> None:
            self.closed = True
            if failure_point == "git_sigint":
                queue_catchable_sigint()

    attestation = ClosingAttestation()
    lease = entry.DependencyRuntimeLease(
        module_name=module_name,
        module=module,
        attestation=attestation,
        evidence={"status": "TEST_ONLY"},
    )
    git_handle = ClosingGitHandle()
    git_boundary = (
        entry.GitBoundary(
            config_handle=git_handle,
            config_identity=(1, 2, 3, 4),
            objects_inventory={},
            worktree_namespace={},
            prohibited_metadata=(),
        )
        if failure_point == "git_sigint"
        else None
    )
    plan, _capacity_ledger = make_transactional_unit_plan(
        entry,
        tmp_path,
        reproduction_id,
        enforce_governance=True,
        git={"head": "a" * 40},
        git_boundary=git_boundary,
        outcome_ownership=ownership,
        public_provenance=(
            {"status": "VALIDATED_ONE_USE_WRAPPER_PROVENANCE"}
            if failure_point == "completed_at_sigint"
            else None
        ),
    )
    layout = plan.layout
    runtime_bindings = valid_runtime_bindings(entry)
    worker_python = tmp_path / "runtime/python.exe"
    worker_python.parent.mkdir()
    worker_python.write_bytes(b"MZ-fake-project-local-runtime")
    worker_result, _worker_plan = valid_worker_verified_result(entry)
    worker_result["offline_runtime_guard"] = {
        "status": "ACTIVE_FAIL_CLOSED",
        "network_audit_hook": True,
        "live_provider_modules": "ABSENT",
        "blocked_event_prefixes": [
            "os.exec",
            "os.fork",
            "os.posix_spawn",
            "os.spawn",
            "os.startfile",
            "os.system",
            "socket.",
            "subprocess.Popen",
        ],
        "blocked_attempt_detected": False,
    }
    candidate_inventory: dict[str, object] = {}
    candidate_capacity = worker_result["candidate_output_capacity"]
    assert isinstance(candidate_capacity, dict)
    accepted_inventory: dict[str, object] = {}
    accepted_capacity: dict[str, object] = {}
    accepted_root = layout.fixtures / "project/data/silver/accepted"
    accepted_snapshot = accepted_root / SILVER_SNAPSHOT_ID
    accepted_payload = b"bound-accepted-reference"
    accepted_path = accepted_snapshot / "manifest.json"
    candidate_payload = b"bound-candidate-output"
    candidate_path = layout.output / "candidate.bin"
    real_tree_inventory = entry._tree_inventory
    real_streaming_tree_inventory = entry._streaming_tree_inventory
    real_datetime = entry.datetime
    now_calls = 0
    runtime_validation_calls = 0

    class InterruptingCompletedAt:
        @classmethod
        def now(cls, timezone: object = None) -> datetime:
            del cls
            nonlocal now_calls
            now_calls += 1
            if now_calls == 1:
                raise KeyboardInterrupt
            return real_datetime.now(timezone)

    def attest_runtime(
        _root: Path,
        *,
        monotonic_deadline: float,
        ownership: object,
    ) -> object:
        assert monotonic_deadline > time.monotonic()
        ownership.lease = lease
        return lease

    def provision_runtime(
        _plan: object,
        _commands: object,
        *,
        monotonic_deadline: float,
        process_tree_safety: object,
        runtime_lease: object,
    ) -> tuple[Path, Path, dict[str, object]]:
        assert monotonic_deadline > time.monotonic()
        assert process_tree_safety.proved_empty is True
        assert runtime_lease is lease
        entry._create_owned_directory(layout.scratch, "worker-site")
        return (
            worker_python,
            tmp_path / "scripts/phase3_silver_reproduction.py",
            runtime_bindings,
        )

    def run_worker(
        _arguments: object,
        *,
        cwd: Path,
        environment: object,
        timeout_seconds: float,
        process_tree_safety: object,
        job_name: str,
    ) -> object:
        del timeout_seconds
        assert isinstance(_arguments, list)
        assert isinstance(environment, dict)
        worker_claim = read_json(Path(_arguments[10]))
        assert job_name == worker_claim["job_contract"]["name"]
        process_tree_safety.proved_empty = True
        assert plan.transaction is not None
        materialize_complete_frozen_fixture(entry, plan.transaction)
        accepted_path.parent.mkdir(parents=True)
        accepted_path.write_bytes(accepted_payload)
        entry._register_validated_child_file(
            accepted_path,
            accepted_payload,
            stage="TEST_LATE_BOUND_ACCEPTED",
        )
        accepted_inventory.update(
            real_tree_inventory(
                accepted_snapshot,
                tmp_path,
                monotonic_deadline=time.monotonic() + 60.0,
            )
        )
        accepted_capacity.update(
            real_streaming_tree_inventory(
                accepted_root,
                tmp_path,
                monotonic_deadline=time.monotonic() + 60.0,
                stage="TEST_LATE_BOUND_ACCEPTED",
            )
        )
        candidate_path.write_bytes(candidate_payload)
        entry._register_validated_child_file(
            candidate_path,
            candidate_payload,
            stage="TEST_LATE_BOUND_OUTPUT",
        )
        candidate_inventory.update(
            real_tree_inventory(
                layout.output,
                tmp_path,
                monotonic_deadline=time.monotonic() + 60.0,
            )
        )
        candidate_capacity.clear()
        candidate_capacity.update(
            real_streaming_tree_inventory(
                layout.output,
                tmp_path,
                monotonic_deadline=time.monotonic() + 60.0,
                stage="TEST_LATE_BOUND_OUTPUT",
            )
        )
        entry._write_new(
            layout.artifacts / "worker-result.json",
            entry._canonical_json_bytes(
                worker_result,
                maximum=entry.MAX_WORKER_RESULT_BYTES,
            ),
            tmp_path,
            stage="TEST_LATE_WORKER_RESULT",
        )
        return make_command_result(
            entry,
            tmp_path,
            list(_arguments),
            dict(environment),
            cwd,
        )

    def validate_runtime(
        observed: object,
        _root: Path,
        *,
        monotonic_deadline: float,
    ) -> None:
        nonlocal runtime_validation_calls
        assert observed is lease
        assert monotonic_deadline > time.monotonic()
        runtime_validation_calls += 1
        if runtime_validation_calls == 1:
            if failure_point == "dependency_reproduction_error":
                raise entry.ReproductionError(
                    "LATE_CLASSIFIED_FAILURE",
                    "classified failure after output binding",
                    stage="DEPENDENCY_RUNTIME",
                )
            if failure_point == "dependency_runtime_error":
                raise RuntimeError("generic failure after output binding")
        lease.validated = True

    def inventory(
        path: Path,
        _root: Path,
        *,
        monotonic_deadline: float,
    ) -> dict[str, object]:
        assert monotonic_deadline > time.monotonic()
        if path == layout.scratch / "worker-site":
            return {
                "file_count": 1,
                "total_bytes": 1,
                "sha256": runtime_bindings["installed_site_sha256"],
            }
        return real_tree_inventory(
            path,
            _root,
            monotonic_deadline=monotonic_deadline,
        )

    monkeypatch.setattr(entry, "_attest_dependency_runtime", attest_runtime)
    monkeypatch.setattr(entry, "_provision_rehearsal_runtime", provision_runtime)
    monkeypatch.setattr(entry, "_run_tracked_job", run_worker)
    monkeypatch.setattr(entry, "_parse_worker_result", lambda _plan: worker_result)
    monkeypatch.setattr(entry, "_verify_worker_result_authentication", lambda *_args: None)
    monkeypatch.setattr(entry, "_validate_worker_result_schema", lambda *_args: None)

    def bind_test_candidate_expectation(*_args: object, **_kwargs: object) -> dict[str, object]:
        assert plan.transaction is not None
        entry._bind_validated_candidate_expectations(
            plan.transaction,
            snapshot_id=SILVER_SNAPSHOT_ID,
            accepted_inventory=accepted_inventory,
            accepted_capacity=accepted_capacity,
            output_inventory=candidate_inventory,
            output_capacity=candidate_capacity,
        )
        return candidate_inventory

    monkeypatch.setattr(
        entry,
        "_validate_candidate_evidence",
        bind_test_candidate_expectation,
    )
    monkeypatch.setattr(entry, "_tree_inventory", inventory)
    monkeypatch.setattr(entry, "_validate_dependency_runtime", validate_runtime)
    if failure_point == "completed_at_sigint":
        monkeypatch.setattr(entry, "datetime", InterruptingCompletedAt)
        monkeypatch.setattr(
            entry,
            "_verify_paired_failure_and_publish",
            lambda *_args, **_kwargs: {"status": "TEST_ONLY_PAIRED_FAILURE_PROOF"},
        )
    if git_boundary is not None:
        monkeypatch.setattr(
            entry,
            "_validate_git_boundary",
            lambda *_args, **_kwargs: {"post_use_validation": "VALIDATED_AFTER_SUCCESS_PATH"},
        )

    terminal, exit_code = entry._execute_reproduction_plan(plan)
    assert exit_code == 2
    assert terminal["status"] == "FAIL_CLOSED"
    expected_reason = {
        "completed_at_sigint": "REPRODUCTION_FINALIZATION_INTERRUPTED",
        "dependency_reproduction_error": "LATE_CLASSIFIED_FAILURE",
        "dependency_runtime_error": "UNCLASSIFIED_REPRODUCTION_FAILURE",
    }.get(failure_point, "REPRODUCTION_INTERRUPTED")
    assert terminal["reason_code"] == expected_reason
    assert "stable_equivalence" not in terminal
    assert terminal["cleanup"]["partial_output"] == "UNCERTAIN"
    assert terminal["cleanup"]["uncertainty"] is True
    assert layout.output.is_dir()
    assert candidate_path.read_bytes() == candidate_payload
    assert plan.transaction is not None
    assert plan.transaction.validated_accepted_snapshot_id == SILVER_SNAPSHOT_ID
    assert plan.transaction.validated_accepted_inventory == accepted_inventory
    assert plan.transaction.validated_accepted_capacity == accepted_capacity
    assert plan.transaction.validated_output_inventory == candidate_inventory
    assert plan.transaction.validated_output_capacity == candidate_capacity
    assert not layout.scratch.exists()
    assert lease.closed is True
    assert module_name not in sys.modules
    if git_boundary is not None:
        assert git_handle.closed is True
        assert git_boundary.closed is True
    if failure_point == "completed_at_sigint":
        assert now_calls >= 2
    late_snapshot_count = 0
    expected_member = {
        "path": "candidate.bin",
        "bytes": len(candidate_payload),
        "sha256": hashlib.sha256(candidate_payload).hexdigest().upper(),
    }
    for snapshot_path in sorted(layout.artifacts.glob("namespace-*.json")):
        snapshot = read_json(snapshot_path)
        if snapshot["phase"] == "ADMISSION":
            continue
        late_snapshot_count += 1
        output_projection = snapshot["member_projections"]["output"]
        assert output_projection["state"] == "PRESENT"
        assert output_projection["members"] == [expected_member]
        assert snapshot["namespace_inventories"]["output"] == candidate_capacity
    assert late_snapshot_count >= 2
    assert ownership.value == (terminal, 2)
    terminal_path = (
        layout.run_root / entry.COORDINATOR_TERMINAL_FILENAME
        if failure_point == "completed_at_sigint"
        else layout.terminal
    )
    assert read_json(terminal_path) == terminal


def test_destination_forgery_and_worker_start_replay_fail_closed(tmp_path: Path) -> None:
    entry = load_entry()

    def forge_destination(value: dict[str, object]) -> None:
        value["destination"] = "data/silver"

    _plan, forged_path, forged_sha, _value = make_unit_plan(
        entry,
        tmp_path,
        "forged-destination-unit",
        mutate=forge_destination,
    )
    with pytest.raises(entry.ReproductionError) as refused:
        entry._validate_worker_plan_stdlib(forged_path, forged_sha, expected_root=tmp_path)
    assert refused.value.code == "PROTECTED_DATA_REFERENCE_REJECTED"
    assert refused.value.stage == "WORKER_GATE"
    assert not (tmp_path / "data").exists()

    replay_root = tmp_path / "replay-root"
    replay_root.mkdir()
    _plan, plan_path, plan_sha, _value = make_unit_plan(
        entry,
        replay_root,
        "worker-replay-unit",
    )
    validated = entry._validate_worker_plan_stdlib(
        plan_path,
        plan_sha,
        expected_root=replay_root,
    )
    entry._claim_worker_start(
        validated,
        plan_sha,
        replay_root,
        worker_claim_sha256="5" * 64,
    )
    with pytest.raises(entry.ReproductionError) as replayed:
        entry._claim_worker_start(
            validated,
            plan_sha,
            replay_root,
            worker_claim_sha256="5" * 64,
        )
    assert replayed.value.code == "OUTPUT_COLLISION"
    marker = read_json(
        rehearsal_run_root(entry, replay_root, "worker-replay-unit")
        / "evidence/artifacts/worker-start.json"
    )
    assert marker["plan_sha256"] == plan_sha
    assert marker["worker_claim_sha256"] == "5" * 64


def test_worker_plan_path_must_equal_its_exact_rehearsal_identity(tmp_path: Path) -> None:
    entry = load_entry()
    _plan, plan_path, plan_sha, _value = make_unit_plan(
        entry,
        tmp_path,
        "exact-plan-path-unit",
    )
    payload = plan_path.read_bytes()
    misbound = (
        tmp_path
        / entry.REHEARSAL_BASE_RELATIVE_PATH
        / "rehearsal-exact-plan-path-unit-extra"
        / "evidence/artifacts/worker-plan.json"
    )
    misbound.parent.mkdir(parents=True)
    misbound.write_bytes(payload)

    with pytest.raises(entry.ReproductionError) as refused:
        entry._validate_worker_plan_stdlib(misbound, plan_sha, expected_root=tmp_path)
    assert refused.value.code == "WORKER_PLAN_PATH_REJECTED"
    assert refused.value.stage == "WORKER_GATE"


def test_worker_requires_and_consumes_one_use_launch_secret_before_any_side_effect(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    entry = load_entry()
    _plan, plan_path, plan_sha, _value = make_unit_plan(
        entry,
        tmp_path,
        "launch-secret-unit",
    )
    validated = entry._validate_worker_plan_stdlib(
        plan_path,
        plan_sha,
        expected_root=tmp_path,
    )
    start_marker = (
        rehearsal_run_root(entry, tmp_path, "launch-secret-unit")
        / "evidence/artifacts/worker-start.json"
    )

    monkeypatch.delenv(entry.LAUNCH_SECRET_ENVIRONMENT, raising=False)
    with pytest.raises(entry.ReproductionError) as missing:
        entry._consume_launch_secret(validated)
    assert missing.value.code == "WORKER_LAUNCH_SECRET_MISSING"
    assert not start_marker.exists()

    wrong_secret = b"x" * entry.LAUNCH_SECRET_BYTES
    monkeypatch.setenv(
        entry.LAUNCH_SECRET_ENVIRONMENT,
        base64.b64encode(wrong_secret).decode("ascii"),
    )
    with pytest.raises(entry.ReproductionError) as mismatched:
        entry._consume_launch_secret(validated)
    assert mismatched.value.code == "WORKER_LAUNCH_SECRET_MISMATCH"
    assert entry.LAUNCH_SECRET_ENVIRONMENT not in os.environ
    assert not start_marker.exists()

    monkeypatch.setenv(
        entry.LAUNCH_SECRET_ENVIRONMENT,
        base64.b64encode(UNIT_LAUNCH_SECRET).decode("ascii"),
    )
    assert entry._consume_launch_secret(validated) == UNIT_LAUNCH_SECRET
    assert entry.LAUNCH_SECRET_ENVIRONMENT not in os.environ

    source = SCRIPT.read_text("utf-8")
    worker = source[source.index("def _worker_entry(") : source.index("def _plan_payload(")]
    assert worker.index("_validate_worker_claim_stdlib") < worker.index(
        "_validate_worker_plan_stdlib"
    )
    assert worker.index("_validate_worker_plan_stdlib") < worker.index(
        "_validate_plan_claim_binding"
    )
    assert worker.index("_validate_plan_claim_binding") < worker.index("_claim_worker_start")
    assert worker.index("_claim_worker_start") < worker.index("_install_offline_audit_guard")
    assert worker.index("_install_offline_audit_guard") < worker.index("_activate_worker_package")
    assert worker.index("_activate_worker_package") < worker.index("_execute_worker_plan")


def test_worker_result_hmac_rejects_substitution_and_underspecified_status() -> None:
    entry = load_entry()
    result: dict[str, object] = {
        "schema_version": entry.WORKER_RESULT_SCHEMA_VERSION,
        "status": "PASS",
        "candidate_verified": True,
        "raw_snapshot_id": RAW_SNAPSHOT_ID,
        "reference_inventory_unchanged": True,
        "plan_nonce": "0" * 64,
        "plan_sha256": "1" * 64,
        "stable_equivalence": {"result": "PASS", "record_count": 92},
    }
    signed = entry._sign_worker_result(result, UNIT_LAUNCH_SECRET)
    entry._verify_worker_result_authentication(signed, UNIT_LAUNCH_SECRET)

    substituted = dict(signed)
    substituted["stable_equivalence"] = {"result": "PASS", "record_count": 45_729}
    with pytest.raises(entry.ReproductionError) as forged:
        entry._verify_worker_result_authentication(substituted, UNIT_LAUNCH_SECRET)
    assert forged.value.code == "WORKER_RESULT_AUTHENTICATION_FAILED"

    underspecified = {
        "status": "PASS",
        "result_hmac_sha256": signed["result_hmac_sha256"],
    }
    with pytest.raises(entry.ReproductionError) as incomplete:
        entry._verify_worker_result_authentication(underspecified, UNIT_LAUNCH_SECRET)
    assert incomplete.value.code == "WORKER_RESULT_AUTHENTICATION_FAILED"

    authenticated_but_incomplete = entry._sign_worker_result(
        {
            "schema_version": entry.WORKER_RESULT_SCHEMA_VERSION,
            "status": "PASS",
            "plan_nonce": "0" * 64,
            "plan_sha256": "1" * 64,
        },
        UNIT_LAUNCH_SECRET,
    )
    entry._verify_worker_result_authentication(
        authenticated_but_incomplete,
        UNIT_LAUNCH_SECRET,
    )
    with pytest.raises(entry.ReproductionError) as strict_schema:
        entry._validate_worker_result_schema(
            authenticated_but_incomplete,
            {
                "nonce": "0" * 64,
                "raw_snapshot_id": RAW_SNAPSHOT_ID,
                "source_binding": "CURRENT_RUNTIME_TEST_ONLY",
            },
            "1" * 64,
            worker_claim_sha256="5" * 64,
        )
    assert strict_schema.value.code == "WORKER_RESULT_INVALID"


@pytest.mark.parametrize(
    "forbidden_status",
    [
        "PASS",
        "PASS_SYNTHETIC",
        "PASS_SYNTHETIC_NONSECURITY",
        "CONTAINED",
        "HERMETIC",
        "CLEAN_ENVIRONMENT",
    ],
)
def test_worker_result_rejects_final_or_stronger_success_labels(
    forbidden_status: str,
) -> None:
    entry = load_entry()
    result, plan = valid_worker_verified_result(entry)
    result["status"] = forbidden_status
    with pytest.raises(entry.ReproductionError) as top_level:
        entry._validate_worker_result_schema(
            result,
            plan,
            "3" * 64,
            worker_claim_sha256="5" * 64,
        )
    assert top_level.value.code == "WORKER_RESULT_INVALID"

    result, plan = valid_worker_verified_result(entry)
    stable = result["stable_equivalence"]
    assert isinstance(stable, dict)
    stable["result"] = forbidden_status
    with pytest.raises(entry.ReproductionError) as nested:
        entry._validate_worker_result_schema(
            result,
            plan,
            "3" * 64,
            worker_claim_sha256="5" * 64,
        )
    assert nested.value.code == "WORKER_RESULT_INVALID"


def test_exact_record_counts_reject_json_floats() -> None:
    entry = load_entry()
    result, plan = valid_worker_verified_result(entry)
    entry._validate_worker_result_schema(
        result,
        plan,
        "3" * 64,
        worker_claim_sha256="5" * 64,
    )

    top_level_float = json.loads(json.dumps(result))
    top_level_float["record_count"] = 92.0
    with pytest.raises(entry.ReproductionError) as top_level:
        entry._validate_worker_result_schema(
            top_level_float,
            plan,
            "3" * 64,
            worker_claim_sha256="5" * 64,
        )
    assert top_level.value.code == "WORKER_RESULT_INVALID"

    stable_float = json.loads(json.dumps(result))
    assert isinstance(stable_float["stable_equivalence"], dict)
    stable_float["stable_equivalence"]["record_count"] = 92.0
    with pytest.raises(entry.ReproductionError) as stable:
        entry._validate_worker_result_schema(
            stable_float,
            plan,
            "3" * 64,
            worker_claim_sha256="5" * 64,
        )
    assert stable.value.code == "WORKER_RESULT_INVALID"

    for key in ("file_count", "total_bytes"):
        inventory_float = json.loads(json.dumps(result))
        assert isinstance(inventory_float["candidate_output_inventory"], dict)
        inventory_float["candidate_output_inventory"][key] = 1.0
        with pytest.raises(entry.ReproductionError) as inventory:
            entry._validate_worker_result_schema(
                inventory_float,
                plan,
                "3" * 64,
                worker_claim_sha256="5" * 64,
            )
        assert inventory.value.code == "WORKER_RESULT_INVALID"

    for key in ("directory_count", "entry_count", "file_count", "total_bytes"):
        capacity_float = json.loads(json.dumps(result))
        assert isinstance(capacity_float["candidate_output_capacity"], dict)
        capacity_float["candidate_output_capacity"][key] = 1.0
        with pytest.raises(entry.ReproductionError) as capacity:
            entry._validate_worker_result_schema(
                capacity_float,
                plan,
                "3" * 64,
                worker_claim_sha256="5" * 64,
            )
        assert capacity.value.code == "WORKER_RESULT_INVALID"


@pytest.mark.parametrize(
    ("field_path", "value", "expected_code"),
    [
        (("record_count",), 92.0, "CANDIDATE_MARKER_INVALID"),
        (("verification", "record_count"), 92.0, "CANDIDATE_MARKER_INVALID"),
        (("verification", "partition_count"), 1.0, "CANDIDATE_MARKER_INVALID"),
        (
            ("reference_inventory_before", "raw", "file_count"),
            1.0,
            "WORKER_RESULT_INVALID",
        ),
    ],
)
def test_candidate_marker_counts_reject_json_floats(
    tmp_path: Path,
    field_path: tuple[str, ...],
    value: float,
    expected_code: str,
) -> None:
    entry = load_entry()
    seed_unit_root(tmp_path)
    layout = entry._make_rehearsal_layout(tmp_path, "marker-exact-int-unit")
    plan = entry.ReproductionPlan(
        mode="REHEARSAL",
        scenario="SUCCESS",
        reproduction_id="marker-exact-int-unit",
        root=tmp_path,
        layout=layout,
        started_at=FIXED_NOW,
        enforce_governance=False,
        monotonic_deadline=time.monotonic() + 60.0,
    )
    accepted_inventory = {"file_count": 4, "total_bytes": 1, "sha256": "A" * 64}
    raw_members = [
        {
            "path": str(member["path"]).removeprefix("data/raw/synthetic/"),
            "bytes": int(member["bytes"]),
            "sha256": str(member["sha256"]),
        }
        for member in entry.SYNTHETIC_FIXTURE_FROZEN_MEMBERS
    ]
    raw_inventory = {
        "file_count": len(raw_members),
        "total_bytes": sum(int(member["bytes"]) for member in raw_members),
        "sha256": entry._sha256(
            entry._canonical_json_bytes(
                raw_members,
                maximum=entry.MAX_INVENTORY_PROJECTION_BYTES,
            )
        ),
    }
    fixture_binding = entry._synthetic_fixture_binding()
    fixture_manifest = synthetic_fixture_member_manifest(entry)
    marker: dict[str, object] = {
        "schema_version": "mrie.phase3d_candidate_complete.v1",
        "plan_nonce": "0" * 64,
        "snapshot_id": SILVER_SNAPSHOT_ID,
        "record_count": entry.SYNTHETIC_RECORD_COUNT,
        "worker_claim_sha256": "5" * 64,
        "synthetic_fixture_binding": fixture_binding,
        "synthetic_fixture_member_manifest": fixture_manifest,
        "application_capacity": {
            "configured_budgets": dict(entry.APPLICATION_CAPACITY_BUDGETS),
            "enforcement": "APPLICATION_PRE_OPERATION_CHECKS",
            "atomic_filesystem_capacity_enforcement": False,
        },
        "verification": {
            "status": "SYNTHETIC_SNAPSHOT_VERIFIED",
            "record_count": entry.SYNTHETIC_RECORD_COUNT,
            "partition_count": 1,
            "snapshot_id": SILVER_SNAPSHOT_ID,
            "findings": [],
        },
        "reference_inventory_before": {
            "accepted": dict(accepted_inventory),
            "raw": dict(raw_inventory),
        },
        "reference_inventory_after": {
            "accepted": dict(accepted_inventory),
            "raw": dict(raw_inventory),
        },
    }
    marker |= entry._reduced_assurance_disclosures(process_tree_containment="UNPROVABLE")
    target: dict[str, object] = marker
    for component in field_path[:-1]:
        nested = target[component]
        assert isinstance(nested, dict)
        target = nested
    target[field_path[-1]] = value
    marker_payload = entry._canonical_json_bytes(marker)
    marker_sha256 = entry._write_new(
        layout.artifacts / "candidate-complete.json",
        marker_payload,
        tmp_path,
        stage="TEST_CANDIDATE_MARKER",
    )
    result = {
        "candidate_marker_sha256": marker_sha256,
        "candidate_snapshot_id": SILVER_SNAPSHOT_ID,
        "candidate_output_inventory": accepted_inventory,
        "plan_nonce": "0" * 64,
        "synthetic_fixture_binding": fixture_binding,
        "synthetic_fixture_member_manifest": fixture_manifest,
        "worker_claim_sha256": "5" * 64,
    }

    with pytest.raises(entry.ReproductionError) as rejected:
        entry._validate_candidate_evidence(
            plan,
            result,
            monotonic_deadline=plan.monotonic_deadline,
        )
    assert rejected.value.code == expected_code


@pytest.mark.parametrize(
    ("arguments", "expected_reason"),
    [
        ([], "PUBLIC_ARGUMENTS_REQUIRED"),
        ([object()], "ARGUMENTS_REJECTED"),
        (["--mode", "INVALID", "--reproduction-id", "valid-id"], "ARGUMENTS_REJECTED"),
        (["--mo", "REHEARSAL", "--reproduction-id", "valid-id"], "ARGUMENTS_REJECTED"),
        (["--worker-plan", "plan.json"], "WORKER_CLAIM_REQUIRED"),
        (["--mode=REHEARSAL", "--reproduction-id", "valid-id"], "ARGUMENTS_REJECTED"),
        (
            [
                "--mode",
                "REHEARSAL",
                "--mode",
                "REHEARSAL",
                "--reproduction-id",
                "valid-id",
            ],
            "ARGUMENTS_REJECTED",
        ),
        (["x"] * 11, "ARGUMENTS_REJECTED"),
        (["--unknown", "x" * 100_000], "ARGUMENTS_REJECTED"),
    ],
)
def test_main_argument_refusals_are_canonical_bounded_and_secret_free(
    arguments: list[object],
    expected_reason: str,
    capsys: pytest.CaptureFixture[str],
) -> None:
    entry = load_entry()
    assert entry.main(arguments) == 2
    captured = capsys.readouterr()
    assert captured.err == ""
    assert len(captured.out.encode("utf-8")) <= entry.MAX_JSON_EVIDENCE_BYTES + 1
    assert "x" * 256 not in captured.out
    lines = captured.out.splitlines()
    assert len(lines) == 1
    terminal = json.loads(lines[0])
    assert terminal["status"] == "REFUSED"
    assert terminal["reason_code"] == expected_reason
    assert terminal["authority_disposition"] == "NO_TIER_1_AUTHORITY_GRANTED_OR_CONSUMED"


def test_private_worker_cli_refuses_before_plan_access_or_dispatch(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    entry = load_entry()
    plan_path = tmp_path / "worker-plan.json"
    reached: list[str] = []

    def forbidden(*_args: object, **_kwargs: object) -> NoReturn:
        reached.append("forbidden")
        raise AssertionError("the private worker reached plan access or dispatch")

    monkeypatch.setattr(entry, "_validate_worker_plan_stdlib", forbidden)
    monkeypatch.setattr(entry, "_worker_entry", forbidden)

    assert (
        entry.main(
            [
                "--worker-plan",
                str(plan_path),
                "--worker-plan-sha256",
                "A" * 64,
            ]
        )
        == 2
    )
    captured = capsys.readouterr()
    assert captured.err == ""
    terminal = json.loads(captured.out)
    assert terminal["status"] == "REFUSED"
    assert terminal["terminal_stage"] == "WORKER_CLAIM"
    assert terminal["reason_code"] == "WORKER_CLAIM_REQUIRED"
    assert terminal["authority_disposition"] == "NO_TIER_1_AUTHORITY_GRANTED_OR_CONSUMED"
    assert reached == []
    assert not plan_path.exists()


def test_private_worker_claim_is_ast_bound_before_any_plan_read() -> None:
    tree = ast.parse(SCRIPT.read_text("utf-8"), filename=str(SCRIPT))
    functions = {
        node.name: node
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }
    worker = functions["_worker_entry"]
    ordered_calls = sorted(
        (
            node.lineno,
            node.func.id,
        )
        for node in ast.walk(worker)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    )

    def first_call(name: str) -> int:
        return next(line for line, observed in ordered_calls if observed == name)

    assert first_call("_validate_worker_claim_stdlib") < first_call("_validate_worker_plan_stdlib")
    assert first_call("_require_claimed_worker_native_context") < first_call(
        "_validate_worker_plan_stdlib"
    )
    assert first_call("_require_trusted_synthetic_runtime_prerequisites") < first_call(
        "_validate_worker_plan_stdlib"
    )
    native_context = ast.get_source_segment(
        SCRIPT.read_text("utf-8"),
        functions["_require_claimed_worker_native_context"],
    )
    assert native_context is not None
    assert "OpenJobObjectW(0x0004, False, job_name)" in native_context
    assert "IsProcessInJob" in native_context
    assert "QueryInformationJobObject" in native_context
    assert "LimitFlags != required_job_flags" in native_context
    assert "ActiveProcessLimit != MAX_ACTIVE_PROCESSES" in native_context
    assert "job_closed = bool(kernel32.CloseHandle(job))" in native_context
    assert first_call("_validate_worker_plan_stdlib") < first_call("_validate_plan_claim_binding")
    assert first_call("_validate_plan_claim_binding") < first_call("_claim_worker_start")
    assert first_call("_claim_worker_start") < first_call("_install_offline_audit_guard")
    assert first_call("_install_offline_audit_guard") < first_call("_activate_worker_package")
    assert first_call("_activate_worker_package") < first_call("_execute_worker_plan")

    claim_validator = functions["_validate_worker_claim_stdlib"]
    direct_reads = [
        ast.unparse(node.args[0])
        for node in ast.walk(claim_validator)
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "_read_direct_file"
            and node.args
        )
    ]
    assert "claim_absolute" in direct_reads
    assert "plan_absolute" not in direct_reads

    main_literals = {
        node.value
        for node in ast.walk(functions["main"])
        if isinstance(node, ast.Constant) and isinstance(node.value, str)
    }
    assert {
        "--worker-claim",
        "--worker-claim-sha256",
        "--worker-plan",
        "--worker-plan-sha256",
    } <= main_literals
    assert "--assurance-profile" not in main_literals

    parent = functions["_execute_reproduction_plan_once"]
    parent_calls = sorted(
        (node.lineno, node.func.id)
        for node in ast.walk(parent)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    )
    protected_admission = next(
        line for line, observed in parent_calls if observed == "_require_no_protected_references"
    )
    process_creation = next(
        line for line, observed in parent_calls if observed == "_run_tracked_job"
    )
    assert protected_admission < process_creation

    parent_source = ast.get_source_segment(SCRIPT.read_text("utf-8"), parent)
    assert parent_source is not None
    admission_source = parent_source[
        parent_source.index("_require_no_protected_references(") : parent_source.index(
            "_run_tracked_job("
        )
    ]
    assert all(
        f'"{field}"' in admission_source
        for field in ("plan", "claim", "arguments", "environment", "handles")
    )


def test_expired_shared_deadline_refuses_before_worker_claim_or_import(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    entry = load_entry()
    with pytest.raises(entry.ReproductionError) as expired_directly:
        entry._remaining_seconds(time.monotonic() - 1.0, stage="TEST_DEADLINE")
    assert expired_directly.value.code == "WHOLE_RUN_DEADLINE"

    def expire(value: dict[str, object]) -> None:
        value["monotonic_deadline"] = time.monotonic() - 1.0

    _plan, plan_path, plan_sha, _value = make_unit_plan(
        entry,
        tmp_path,
        "expired-deadline-unit",
        mutate=expire,
    )
    imported = False

    def forbidden_import(*_args: object, **_kwargs: object) -> NoReturn:
        nonlocal imported
        imported = True
        raise AssertionError("an expired plan reached production imports")

    monkeypatch.setattr(entry, "_import_worker_dependencies", forbidden_import)
    with pytest.raises(entry.ReproductionError) as expired_plan:
        entry._validate_worker_plan_stdlib(
            plan_path,
            plan_sha,
            expected_root=tmp_path,
        )
    assert expired_plan.value.code == "WHOLE_RUN_DEADLINE"
    assert imported is False
    run_root = rehearsal_run_root(entry, tmp_path, "expired-deadline-unit")
    assert not (run_root / "evidence/artifacts/worker-start.json").exists()
    assert not (tmp_path / "data").exists()


def test_live_mode_is_unconditionally_dormant_before_authority_layout_or_import(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    entry = load_entry()
    seed_unit_root(tmp_path)
    authority_path = tmp_path / "docs/manifests/decoy-live-authority.json"
    authority_path.parent.mkdir(parents=True)
    authority_path.write_bytes(b"{}")

    def forbidden(*_args: object, **_kwargs: object) -> NoReturn:
        raise AssertionError("dormant live mode crossed its pre-layout refusal gate")

    for name in (
        "_verify_clean_committed_authority",
        "_verify_static_governance",
        "_live_layout",
        "_verify_file_identity",
        "_provision_live_runtime",
        "_import_worker_dependencies",
    ):
        if hasattr(entry, name):
            monkeypatch.setattr(entry, name, forbidden)

    with pytest.raises(entry.ReproductionError) as refused:
        entry.run_authorized_reproduction(
            tmp_path,
            reproduction_id="dormant-live-unit",
            now=FIXED_NOW,
        )
    assert refused.value.code == "AUTHORIZED_REPRODUCTION_DORMANT"
    assert refused.value.stage == "AUTHORITY"
    assert not (tmp_path / "reports").exists()
    assert not (tmp_path / "data").exists()


def test_live_worker_plan_is_refused_before_authority_or_project_import(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    entry = load_entry()
    seed_unit_root(tmp_path)
    plan_path = (
        tmp_path
        / entry.REHEARSAL_BASE_RELATIVE_PATH
        / "authorized/dormant-worker-unit/authority-evidence/worker-plan.json"
    )
    plan_path.parent.mkdir(parents=True)
    payload = entry._canonical_json_bytes(
        {
            "schema_version": entry.WORKER_PLAN_SCHEMA_VERSION,
            "mode": "AUTHORIZED_REPRODUCTION",
            "scenario": "SUCCESS",
            "root": str(tmp_path),
            "reproduction_id": "dormant-worker-unit",
            "nonce": "0" * 64,
            "coordinator_sha256": hashlib.sha256(
                (tmp_path / "scripts/phase3_silver_reproduction.py").read_bytes()
            )
            .hexdigest()
            .upper(),
        },
        maximum=entry.MAX_WORKER_PLAN_BYTES,
    )
    plan_path.write_bytes(payload)

    def forbidden(*_args: object, **_kwargs: object) -> NoReturn:
        raise AssertionError("dormant live worker crossed its stdlib refusal gate")

    monkeypatch.setattr(entry, "_verify_clean_committed_authority", forbidden, raising=False)
    monkeypatch.setattr(entry, "_import_worker_dependencies", forbidden)
    with pytest.raises(entry.ReproductionError) as refused:
        entry._validate_worker_plan_stdlib(
            plan_path,
            hashlib.sha256(payload).hexdigest().upper(),
            expected_root=tmp_path,
        )
    assert refused.value.code == "AUTHORIZED_REPRODUCTION_DORMANT"
    assert refused.value.stage in {"AUTHORITY", "WORKER_GATE"}
    assert not (tmp_path / "data").exists()


def test_governed_source_archive_is_direct_canonical_and_has_no_alternate(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    entry = load_entry()
    plan, capacity_ledger = make_transactional_unit_plan(
        entry,
        tmp_path,
        "direct-archive-unit",
        enforce_governance=True,
        git={"head": "a" * 40},
    )
    layout = plan.layout
    runtime_bindings = valid_runtime_bindings(entry)
    source_projection = runtime_bindings["source_projection"]
    assert isinstance(source_projection, dict)
    observed: dict[str, object] = {}
    archive_path = layout.scratch / "children/child-000/work/source.tar"

    def run_archive(
        arguments: list[str],
        *,
        cwd: Path,
        environment: dict[str, str],
        timeout_seconds: float,
        process_tree_safety: object,
    ) -> object:
        assert cwd == tmp_path
        assert 0 < timeout_seconds <= 60
        assert process_tree_safety.proved_empty is True
        assert not archive_path.exists()
        observed["arguments"] = arguments
        observed["environment"] = environment
        archive_path.write_bytes(b"synthetic-source-archive")
        return make_command_result(
            entry,
            tmp_path,
            arguments,
            environment,
            cwd,
        )

    def extract_archive(
        archive: Path,
        destination: Path,
        root: Path,
        *,
        monotonic_deadline: float,
    ) -> tuple[dict[str, object], object]:
        assert archive == archive_path
        assert destination == layout.scratch / "source"
        assert root == tmp_path
        assert monotonic_deadline > time.monotonic()
        materialized, source_identity = entry._create_owned_directory(
            destination.parent,
            destination.name,
        )
        assert materialized == destination
        return source_projection, source_identity

    monkeypatch.setattr(entry, "_run_tracked_job", run_archive)
    monkeypatch.setattr(entry, "_extract_git_archive", extract_archive)
    command_refs: list[dict[str, object]] = []
    source, source_identity, source_sha, observed_projection = entry._archive_source_commit(
        plan,
        command_refs,
        commit="a" * 40,
        monotonic_deadline=plan.monotonic_deadline,
        process_tree_safety=entry.ProcessTreeSafety(),
    )

    assert source == layout.scratch / "source"
    assert entry._directory_identity(source, stage="TEST_SOURCE_IDENTITY") == source_identity
    assert source_sha == runtime_bindings["source_projection_sha256"]
    assert observed_projection == source_projection
    assert len(command_refs) == 1
    assert (layout.artifacts / "command-01.json").is_file()
    assert (layout.artifacts / "command-01-invocation.json").is_file()
    assert observed["arguments"] == [
        str(entry.GIT_EXECUTABLE),
        "--no-pager",
        "--no-optional-locks",
        "--no-replace-objects",
        "-C",
        str(tmp_path),
        "-c",
        "core.fsmonitor=false",
        "-c",
        "core.hooksPath=NUL",
        "-c",
        "core.excludesFile=NUL",
        "-c",
        "core.attributesFile=NUL",
        "-c",
        "diff.external=",
        "-c",
        "interactive.diffFilter=",
        "-c",
        "protocol.allow=never",
        "archive",
        "--format=tar",
        f"--output={archive_path}",
        "a" * 40,
    ]
    environment = observed["environment"]
    assert isinstance(environment, dict)
    child_temp = layout.scratch / "children/child-000/temp"
    global_config = child_temp / "git-global.conf"
    assert global_config.read_bytes() == b""
    assert environment["GIT_CONFIG_GLOBAL"] == str(global_config)
    assert environment["HOME"] == str(child_temp)
    assert environment["USERPROFILE"] == str(child_temp)
    assert environment["XDG_CONFIG_HOME"] == str(child_temp)
    assert environment["TEMP"] == str(child_temp)
    assert environment["TMP"] == str(child_temp)
    assert environment["LC_ALL"] == "C"
    assert environment["LANG"] == "C"
    assert environment["TERM"] == "dumb"
    assert environment["NO_COLOR"] == "1"
    assert environment["PIP_DISABLE_PIP_VERSION_CHECK"] == "1"
    assert environment["PIP_NO_INPUT"] == "1"
    assert environment["PYTHONDONTWRITEBYTECODE"] == "1"
    assert environment["PYTHONNOUSERSITE"] == "1"
    assert environment["PYTHONSAFEPATH"] == "1"
    assert environment["GIT_ATTR_NOSYSTEM"] == "1"
    assert environment["GIT_ASKPASS"] == "NUL"
    assert environment["GIT_CONFIG_NOSYSTEM"] == "1"
    assert environment["GIT_NO_REPLACE_OBJECTS"] == "1"
    assert environment["GIT_OPTIONAL_LOCKS"] == "0"
    assert environment["GIT_TERMINAL_PROMPT"] == "0"
    assert environment["GCM_INTERACTIVE"] == "never"
    assert environment["SSH_ASKPASS"] == "NUL"
    required_environment = {
        "TEMP",
        "TMP",
        "PIP_DISABLE_PIP_VERSION_CHECK",
        "PIP_NO_INPUT",
        "PYTHONDONTWRITEBYTECODE",
        "PYTHONNOUSERSITE",
        "PYTHONSAFEPATH",
        "GIT_ATTR_NOSYSTEM",
        "GIT_ASKPASS",
        "GIT_CONFIG_GLOBAL",
        "GIT_CONFIG_NOSYSTEM",
        "GIT_NO_REPLACE_OBJECTS",
        "GIT_OPTIONAL_LOCKS",
        "GIT_TERMINAL_PROMPT",
        "GCM_INTERACTIVE",
        "HOME",
        "LANG",
        "LC_ALL",
        "NO_COLOR",
        "SSH_ASKPASS",
        "TERM",
        "USERPROFILE",
        "XDG_CONFIG_HOME",
    }
    assert required_environment <= set(environment)
    assert set(environment) <= required_environment | {
        "COMSPEC",
        "SYSTEMDRIVE",
        "SYSTEMROOT",
        "WINDIR",
    }
    assert "GIT_OBJECT_DIRECTORY" not in environment
    assert "GIT_ALTERNATE_OBJECT_DIRECTORIES" not in environment
    assert not (layout.scratch / "source-git").exists()

    coordinator = SCRIPT.read_text("utf-8")
    archive_implementation = coordinator[
        coordinator.index("def _archive_source_commit(") : coordinator.index(
            "def _extract_project_wheel("
        )
    ]
    assert "--git-dir" not in archive_implementation
    assert "source-git" not in archive_implementation
    assert "objects/info/alternates" not in archive_implementation
    assert "isolated_git" not in archive_implementation
    assert "_governed_git_arguments(" in archive_implementation
    prohibited_git_metadata = coordinator[
        coordinator.index("def _git_prohibited_metadata(") : coordinator.index(
            "def _tracked_namespace_inventory("
        )
    ]
    assert '"info/attributes"' in prohibited_git_metadata
    assert '"objects/info/alternates"' in prohibited_git_metadata
    assert '"docs/PHASE_3D_PROJECT_LOCAL_RUNTIME_IMPLEMENTATION_FREEZE.md"' in coordinator
    assert (
        frozenset(
            {
                "README.md",
                "docs/CURRENT_PHASE.md",
                "docs/PHASE_3D_PROJECT_LOCAL_RUNTIME_IMPLEMENTATION_FREEZE.md",
                "docs/PHASE_3D_SILVER_REPRODUCTION_ENTRYPOINT.md",
                "docs/PHASE_3D_TRUSTED_SYNTHETIC_REHEARSAL_ASSURANCE_REVISION.md",
                "docs/PROJECT_COMPLETION_PLAN.md",
                "docs/PROJECT_MEMORY.md",
                "docs/ROADMAP.md",
                "docs/manifests/phase3_closure_candidate_rejection.md",
                "docs/timeline/PROJECT_TIMELINE.md",
                "scripts/check.ps1",
                "scripts/phase3_silver_reproduction.py",
                "scripts/reproduce_phase3_silver.ps1",
                "src/mrie/doctor.py",
                "tests/test_cli.py",
                "tests/test_doctor.py",
                "tests/test_ir_s1_synthetic_gate.py",
                "tests/test_phase3_silver_reproduction_entry.py",
            }
        )
        == entry.AUTHORIZED_PREPARATION_PATHS
    )
    governed_rehearsal = coordinator[
        coordinator.index("def run_rehearsal(") : coordinator.index(
            "def run_authorized_reproduction("
        )
    ]
    assert governed_rehearsal.index("_require_trusted_synthetic_runtime_prerequisites()") < (
        governed_rehearsal.index("_prepare_git_boundary(")
    )
    assert "_require_governed_filesystem_provider()" not in governed_rehearsal

    entry._clear_application_capacity_ledger(capacity_ledger)
    with pytest.raises(entry.ReproductionError) as missing_runtime:
        entry._require_trusted_synthetic_runtime_prerequisites()
    assert missing_runtime.value.code == "TRUSTED_SYNTHETIC_RUNTIME_PREREQUISITES_UNSET"
    assert missing_runtime.value.stage == "RUNTIME_BOUNDARY"

    with pytest.raises(entry.ReproductionError) as wrong_ordinal:
        entry._archive_source_commit(
            plan,
            command_refs,
            commit="a" * 40,
            monotonic_deadline=plan.monotonic_deadline,
            process_tree_safety=entry.ProcessTreeSafety(),
        )
    assert wrong_ordinal.value.code == "OUTPUT_COLLISION"

    invalid_layout = entry._make_rehearsal_layout(tmp_path, "invalid-commit-unit")
    invalid_plan = entry.ReproductionPlan(
        mode="REHEARSAL",
        scenario="SUCCESS",
        reproduction_id="invalid-commit-unit",
        root=tmp_path,
        layout=invalid_layout,
        started_at=FIXED_NOW,
        enforce_governance=True,
        monotonic_deadline=time.monotonic() + 60.0,
        git={"head": "A" * 40},
    )
    with pytest.raises(entry.ReproductionError) as invalid_commit:
        entry._archive_source_commit(
            invalid_plan,
            [],
            commit="A" * 40,
            monotonic_deadline=invalid_plan.monotonic_deadline,
            process_tree_safety=entry.ProcessTreeSafety(),
        )
    assert invalid_commit.value.code == "SOURCE_COMMIT_INVALID"


def test_governed_rehearsal_binds_an_offline_noneditable_worker_package(
    tmp_path: Path,
) -> None:
    entry = load_entry()
    plan, capacity_ledger = make_transactional_unit_plan(
        entry,
        tmp_path,
        "offline-binding-unit",
        enforce_governance=True,
        git={"head": "a" * 40},
    )
    bindings = valid_runtime_bindings(entry)
    payload = json.loads(
        entry._plan_payload(
            plan,
            launch_secret_sha256=hashlib.sha256(UNIT_LAUNCH_SECRET).hexdigest().upper(),
            claim_nonce="1" * 64,
            monotonic_deadline=plan.monotonic_deadline,
            runtime_bindings=bindings,
        )
    )
    assert payload["source_binding"] == "BOUND_OFFLINE_WHEEL"
    assert payload["worker_package_root"].endswith("scratch-environment/worker-site")
    assert payload["source_projection_sha256"] == bindings["source_projection_sha256"]
    assert payload["project_wheel_sha256"] == bindings["project_wheel_sha256"]
    assert payload["installed_site_sha256"] == bindings["installed_site_sha256"]
    assert payload["dependency_site"] == entry.DEPENDENCY_SITE_RELATIVE_PATH.as_posix()
    assert payload["reduced_worker_projection"] == bindings["reduced_worker_projection"]
    assert payload["source_projection"] == bindings["source_projection"]
    entry._clear_application_capacity_ledger(capacity_ledger)

    incomplete_plan, incomplete_capacity_ledger = make_transactional_unit_plan(
        entry,
        tmp_path,
        "offline-binding-missing-unit",
        enforce_governance=True,
        git={"head": "a" * 40},
    )
    incomplete_bindings = dict(bindings)
    incomplete_bindings.pop("dependency_site")
    with pytest.raises(entry.ReproductionError) as missing_dependency_site:
        entry._plan_payload(
            incomplete_plan,
            launch_secret_sha256=hashlib.sha256(UNIT_LAUNCH_SECRET).hexdigest().upper(),
            claim_nonce="1" * 64,
            monotonic_deadline=incomplete_plan.monotonic_deadline,
            runtime_bindings=incomplete_bindings,
        )
    assert missing_dependency_site.value.code == "AUTHORITY_FIELD_INVALID"
    entry._clear_application_capacity_ledger(incomplete_capacity_ledger)

    source = SCRIPT.read_text("utf-8")
    bootstrap = source[
        source.index("SETUPTOOLS_WHEEL_BOOTSTRAP:") : source.index("WORKER_STDLIB_BOOTSTRAP:")
    ]
    extractor = source[
        source.index("def _extract_project_wheel(") : source.index(
            "def _build_offline_project_wheel("
        )
    ]
    activation = source[
        source.index("def _activate_worker_package(") : source.index(
            "def _assert_live_provider_modules_absent("
        )
    ]
    assert "from setuptools import build_meta" in bootstrap
    assert "build_meta.build_wheel(wheelhouse)" in bootstrap
    assert "pip" not in bootstrap.casefold()
    assert '"subprocess.Popen",' in bootstrap
    assert "import subprocess" not in bootstrap
    assert "subprocess.Popen(" not in bootstrap
    assert "subprocess.run(" not in bootstrap
    assert 'relative.suffix.casefold() == ".pth"' in extractor
    assert '"PROJECT_WHEEL_STARTUP_HOOK_REJECTED"' in extractor
    assert 'reason_code="PROJECT_WHEEL_PATH_REJECTED"' in extractor
    assert 'subject="project wheel"' in extractor
    assert 'stage="RUNTIME"' in extractor
    assert "root-is-purelib: true" in extractor
    assert "site.addsitedir" not in source
    assert "sys.path.insert" not in activation
    assert "dependency_importer = _BoundDependencyImporter(" in activation
    assert "sys.meta_path.insert(0, dependency_importer)" in activation
    assert "sys.meta_path.insert(0, importer)" in activation
    assert '"WORKER_DEPENDENCY_SITE_SYS_PATH_REJECTED"' in activation
    assert "_capture_worker_modules" in activation
    assert "_BoundMrieImporter" in activation
    attestation = source[
        source.index("def _attest_dependency_runtime(") : source.index(
            "def _validate_dependency_runtime("
        )
    ]
    assert (
        '_remaining_seconds(monotonic_deadline, stage="DEPENDENCY_RUNTIME")\n'
        "        with _defer_sigint_during_native_transition():\n"
        "            attestation = attest(root)\n"
        '        _remaining_seconds(monotonic_deadline, stage="DEPENDENCY_RUNTIME")' in attestation
    )


def test_worker_activation_rehashes_site_and_imports_only_retained_captured_bytes(
    tmp_path: Path,
) -> None:
    entry = load_entry()
    layout = entry._make_rehearsal_layout(tmp_path, "bound-importer-unit")
    dependency_site = tmp_path / entry.DEPENDENCY_SITE_RELATIVE_PATH
    dependency_site.mkdir(parents=True)
    package_root = layout.scratch / "worker-site"
    package = package_root / "mrie"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text("", encoding="utf-8")
    probe_path = package / "phase3d_bound_probe_unit.py"
    probe_path.write_text("VALUE = 'captured'\n", encoding="utf-8")
    deadline = time.monotonic() + 60.0
    installed_site_sha256 = entry._tree_inventory(
        package_root,
        tmp_path,
        monotonic_deadline=deadline,
    )["sha256"]
    plan = {
        "source_binding": "BOUND_OFFLINE_WHEEL",
        "worker_package_root": package_root.relative_to(tmp_path).as_posix(),
        "installed_site_sha256": installed_site_sha256,
        "dependency_site": entry.DEPENDENCY_SITE_RELATIVE_PATH.as_posix(),
        "monotonic_deadline": deadline,
    }

    mismatched = dict(plan)
    mismatched["installed_site_sha256"] = "0" * 64
    with pytest.raises(entry.ReproductionError) as drifted:
        entry._activate_worker_package(mismatched, tmp_path)
    assert drifted.value.code == "WORKER_PACKAGE_SITE_DRIFT"

    importer = entry._activate_worker_package(plan, tmp_path)
    assert isinstance(importer, entry._BoundMrieImporter)
    assert importer.package_identity == entry._directory_identity(
        package_root,
        stage="WORKER_IMPORT_TEST",
    )
    assert importer._modules["mrie.phase3d_bound_probe_unit"].payload == (b"VALUE = 'captured'\n")
    probe_path.write_text("VALUE = 'mutated-after-capture'\n", encoding="utf-8")
    module_name = "mrie.phase3d_bound_probe_unit"
    sys.modules.pop(module_name, None)
    try:
        imported = importlib.import_module(module_name)
        assert imported.VALUE == "captured"
        changed = entry._tree_inventory(
            package_root,
            tmp_path,
            monotonic_deadline=deadline,
        )
        assert changed["sha256"] != installed_site_sha256
    finally:
        sys.modules.pop(module_name, None)
        with contextlib.suppress(ValueError):
            sys.meta_path.remove(importer)
        with contextlib.suppress(ValueError):
            sys.meta_path.remove(importer.dependency_importer)
        while str(dependency_site) in sys.path:
            sys.path.remove(str(dependency_site))
        assert importer not in sys.meta_path
        assert importer.dependency_importer not in sys.meta_path
        assert str(dependency_site) not in sys.path


def make_persistent_snapshot_context(
    entry: ModuleType,
    root: Path,
    reproduction_id: str,
) -> tuple[object, object, object, dict[str, object]]:
    """Create one valid admission census without publishing the census itself."""
    planned_run_root = root / entry.REHEARSAL_BASE_RELATIVE_PATH / f"rehearsal-{reproduction_id}"
    ledger = entry._install_application_capacity_ledger(
        root,
        planned_run_root,
        stage="TEST_APPLICATION_CAPACITY",
    )
    try:
        layout = entry._make_rehearsal_layout(root, reproduction_id)
        deadline = time.monotonic() + 60.0
        transaction = entry._begin_evidence_transaction(
            layout,
            root,
            reproduction_id=reproduction_id,
            scenario="SUCCESS",
            monotonic_deadline=deadline,
        )
        admission = entry._persistent_object_evidence(
            transaction,
            monotonic_deadline=deadline,
            phase="ADMISSION",
        )
        entry._validate_persistent_object_snapshot_document(
            transaction,
            admission,
            phase="ADMISSION",
            reconcile_current=False,
        )
    except BaseException:
        entry._clear_application_capacity_ledger(ledger)
        entry._close_all_directory_leases()
        raise
    return ledger, layout, transaction, admission


def close_persistent_snapshot_context(entry: ModuleType, ledger: object | None) -> None:
    """Release module-global test state even when a census assertion fails."""
    if ledger is not None:
        entry._clear_application_capacity_ledger(ledger)
    entry._close_all_directory_leases()


def materialize_complete_frozen_fixture(
    entry: ModuleType,
    transaction: object,
) -> list[str]:
    """Create the exact control and synthetic-raw bytes frozen by the coordinator."""
    fixture_root = transaction.layout.fixtures / "project"
    entry._write_fixture_root(transaction.root, fixture_root)
    dependencies = entry._import_worker_dependencies()
    snapshot_id, member_manifest = entry._publish_synthetic_raw_fixture(
        fixture_root,
        dependencies,
        monotonic_deadline=time.monotonic() + 60.0,
    )
    assert snapshot_id == entry.SYNTHETIC_FIXTURE_RECIPE["snapshot_id"]
    assert member_manifest["members"] == [
        dict(item) for item in entry.SYNTHETIC_FIXTURE_FROZEN_MEMBERS
    ]
    members = (
        *entry.SYNTHETIC_CONTROL_FROZEN_MEMBERS,
        *entry.SYNTHETIC_FIXTURE_FROZEN_MEMBERS,
    )
    return sorted(
        [str(member["path"]) for member in members],
        key=lambda value: entry.PurePosixPath(value).parts,
    )


def clone_json_object(value: dict[str, object]) -> dict[str, object]:
    cloned = json.loads(json.dumps(value))
    assert isinstance(cloned, dict)
    return cloned


def refresh_member_projection(
    entry: ModuleType,
    projection: dict[str, object],
) -> None:
    directories = projection["directories"]
    members = projection["members"]
    assert isinstance(directories, list)
    assert isinstance(members, list)
    total_bytes = 0
    for member in members:
        assert isinstance(member, dict)
        byte_count = member["bytes"]
        assert type(byte_count) is int
        total_bytes += byte_count
    projection["file_count"] = len(members)
    projection["directory_count"] = len(directories)
    projection["entry_count"] = len(members) + len(directories)
    projection["total_bytes"] = total_bytes
    projection["projection_sha256"] = entry._sha256(
        entry._canonical_json_bytes(
            members,
            maximum=entry.MAX_INVENTORY_PROJECTION_BYTES,
        )
    )
    projection["complete_projection_sha256"] = entry._sha256(
        entry._canonical_json_bytes(
            {"directories": directories, "members": members},
            maximum=entry.MAX_INVENTORY_PROJECTION_BYTES,
        )
    )


def inventory_from_member_projection(
    entry: ModuleType,
    projection: dict[str, object],
) -> dict[str, object]:
    directories = projection["directories"]
    members = projection["members"]
    assert isinstance(directories, list)
    assert isinstance(members, list)
    return {
        "file_count": projection["file_count"],
        "directory_count": projection["directory_count"],
        "entry_count": projection["entry_count"],
        "total_bytes": projection["total_bytes"],
        "sha256": entry._streaming_projection_sha256(directories, members),
    }


def write_snapshot_document(
    entry: ModuleType,
    transaction: object,
    filename: str,
    document: dict[str, object],
) -> None:
    payload = entry._canonical_json_bytes(
        document,
        maximum=entry.MAX_INVENTORY_PROJECTION_BYTES,
    )
    entry._write_new(
        transaction.layout.artifacts / filename,
        payload,
        transaction.root,
        stage="TEST_PERSISTENT_SNAPSHOT",
    )


def test_directory_aware_member_projection_binds_empty_directories_and_both_hashes(
    tmp_path: Path,
) -> None:
    entry = load_entry()
    tree = tmp_path / "tree"
    (tree / "empty").mkdir(parents=True)
    (tree / "nested" / "child").mkdir(parents=True)
    (tree / "nested" / "payload.bin").write_bytes(b"nested")
    (tree / "root.txt").write_bytes(b"root")

    captured = entry._capture_direct_tree(
        tree,
        tmp_path,
        monotonic_deadline=time.monotonic() + 60.0,
        max_members=entry.MAX_ARCHIVE_MEMBERS,
        stage="TEST_MEMBER_PROJECTION",
    )
    assert len(captured) == 3
    files, directories, identity = captured
    assert [path.relative_to(tree).as_posix() for path in directories] == [
        "empty",
        "nested",
        "nested/child",
    ]
    assert [path.relative_to(tree).as_posix() for path, _ in files] == [
        "nested/payload.bin",
        "root.txt",
    ]

    projection = entry._captured_member_projection(tree, files, directories, identity)
    assert set(projection) == {
        "state",
        "directory_identity",
        "file_count",
        "directory_count",
        "entry_count",
        "total_bytes",
        "projection_sha256",
        "complete_projection_sha256",
        "directories",
        "members",
    }
    assert projection["file_count"] == 2
    assert projection["directory_count"] == 3
    assert projection["entry_count"] == 5
    assert projection["total_bytes"] == len(b"nested") + len(b"root")
    assert projection["projection_sha256"] == entry._sha256(
        entry._canonical_json_bytes(
            projection["members"],
            maximum=entry.MAX_INVENTORY_PROJECTION_BYTES,
        )
    )
    assert projection["complete_projection_sha256"] == entry._sha256(
        entry._canonical_json_bytes(
            {
                "directories": projection["directories"],
                "members": projection["members"],
            },
            maximum=entry.MAX_INVENTORY_PROJECTION_BYTES,
        )
    )
    streaming = entry._streaming_tree_inventory(
        tree,
        tmp_path,
        monotonic_deadline=time.monotonic() + 60.0,
        stage="TEST_MEMBER_PROJECTION",
    )
    assert streaming["sha256"] == entry._streaming_projection_sha256(
        projection["directories"],
        projection["members"],
    )
    assert {
        key: projection[key]
        for key in ("file_count", "directory_count", "entry_count", "total_bytes")
    } == {
        key: streaming[key]
        for key in ("file_count", "directory_count", "entry_count", "total_bytes")
    }


@pytest.mark.parametrize(
    "malformation",
    [
        "component_order",
        "duplicate_directory",
        "file_directory_collision",
        "missing_ancestor",
    ],
)
def test_member_projection_rejects_order_collisions_and_missing_ancestors(
    tmp_path: Path,
    malformation: str,
) -> None:
    entry = load_entry()
    ledger = None
    try:
        ledger, _, transaction, admission = make_persistent_snapshot_context(
            entry,
            tmp_path,
            f"projection-{malformation}",
        )
        mutated = clone_json_object(admission)
        member_projections = mutated["member_projections"]
        assert isinstance(member_projections, dict)
        projection = member_projections["scratch"]
        assert isinstance(projection, dict)
        if malformation == "component_order":
            projection["directories"] = ["z", "a"]
            projection["members"] = []
        elif malformation == "duplicate_directory":
            projection["directories"] = ["host-temp", "host-temp"]
            projection["members"] = []
        elif malformation == "file_directory_collision":
            projection["directories"] = ["host-temp"]
            projection["members"] = [
                {
                    "path": "host-temp",
                    "bytes": 0,
                    "sha256": hashlib.sha256(b"").hexdigest().upper(),
                }
            ]
        else:
            projection["directories"] = ["nested/leaf"]
            projection["members"] = []
        refresh_member_projection(entry, projection)

        with pytest.raises(entry.ReproductionError) as invalid:
            entry._validate_persistent_object_snapshot_document(
                transaction,
                mutated,
                phase="ADMISSION",
                reconcile_current=False,
            )
        assert invalid.value.code == "PERSISTENT_SNAPSHOT_MEMBERS_INVALID"
        assert "aggregate drifted" in str(invalid.value)
    finally:
        close_persistent_snapshot_context(entry, ledger)


def test_admission_requires_exact_absent_build_children_and_immutable_namespaces(
    tmp_path: Path,
) -> None:
    entry = load_entry()
    ledger = None
    try:
        ledger, _, transaction, admission = make_persistent_snapshot_context(
            entry,
            tmp_path,
            "admission-absence",
        )
        inventories = admission["namespace_inventories"]
        governed = admission["governed_namespaces"]
        projections = admission["member_projections"]
        assert isinstance(inventories, dict)
        assert isinstance(governed, dict)
        assert isinstance(projections, dict)
        absent_projection = {"state": "ABSENT", "directories": [], "members": []}
        for child in ("source", "wheelhouse"):
            assert inventories[child] == {"state": "ABSENT"}
            assert governed[child] == {
                "path": transaction.layout.scratch.joinpath(child)
                .relative_to(transaction.root)
                .as_posix(),
                "state": "ABSENT",
                "type": "ABSENT",
            }
            assert projections[child] == absent_projection
        for name in ("run_root", "evidence", "artifacts"):
            assert "state" not in inventories[name]
        for name in ("run_root", "fixtures", "fixture_project", "evidence", "artifacts"):
            assert governed[name]["state"] == "PRESENT"
        fixture_projection = projections["fixture_project"]
        assert isinstance(fixture_projection, dict)
        assert fixture_projection["state"] == "PRESENT"
        assert fixture_projection["directories"] == [
            "data",
            "data/silver",
            "data/silver/reproduced",
        ]
        assert fixture_projection["members"] == []
        assert fixture_projection["file_count"] == 0
        assert fixture_projection["directory_count"] == 3
        assert fixture_projection["entry_count"] == 3
        assert fixture_projection["total_bytes"] == 0
        output_projection = projections["output"]
        assert isinstance(output_projection, dict)
        assert output_projection["state"] == "PRESENT"
        assert output_projection["directories"] == []
        assert output_projection["members"] == []
        assert output_projection["file_count"] == 0
        assert output_projection["directory_count"] == 0
        assert output_projection["entry_count"] == 0
        assert output_projection["total_bytes"] == 0
        scratch_projection = projections["scratch"]
        assert isinstance(scratch_projection, dict)
        assert scratch_projection["directories"] == ["host-temp"]
        assert scratch_projection["members"] == []

        malformed_absence = clone_json_object(admission)
        malformed_projections = malformed_absence["member_projections"]
        assert isinstance(malformed_projections, dict)
        malformed_source = malformed_projections["source"]
        assert isinstance(malformed_source, dict)
        malformed_source["unexpected"] = True
        with pytest.raises(entry.ReproductionError) as invalid:
            entry._validate_persistent_object_snapshot_document(
                transaction,
                malformed_absence,
                phase="ADMISSION",
                reconcile_current=False,
            )
        assert invalid.value.code == "PERSISTENT_SNAPSHOT_MEMBERS_INVALID"
    finally:
        close_persistent_snapshot_context(entry, ledger)


@pytest.mark.parametrize("rogue_kind", ["file", "directory"])
def test_admission_rejects_unplanned_fixture_members(
    tmp_path: Path,
    rogue_kind: str,
) -> None:
    entry = load_entry()
    ledger = None
    try:
        ledger, layout, transaction, _ = make_persistent_snapshot_context(
            entry,
            tmp_path,
            f"admission-rogue-{rogue_kind}",
        )
        rogue = layout.fixtures / "project" / "rogue"
        if rogue_kind == "file":
            rogue.write_bytes(b"rogue")
        else:
            rogue.mkdir()

        with pytest.raises(entry.ReproductionError) as invalid:
            entry._persistent_object_evidence(
                transaction,
                monotonic_deadline=time.monotonic() + 60.0,
                phase="ADMISSION",
            )
        assert invalid.value.code == "PERSISTENT_FIXTURE_NAMESPACE_UNPLANNED_MEMBER"
    finally:
        close_persistent_snapshot_context(entry, ledger)


def test_preterminal_census_accepts_all_planned_fixture_paths(
    tmp_path: Path,
) -> None:
    entry = load_entry()
    ledger = None
    try:
        ledger, _, transaction, _ = make_persistent_snapshot_context(
            entry,
            tmp_path,
            "preterminal-planned-fixture",
        )
        planned_members = (
            *entry.SYNTHETIC_CONTROL_FROZEN_MEMBERS,
            *entry.SYNTHETIC_FIXTURE_FROZEN_MEMBERS,
        )
        expected_paths = materialize_complete_frozen_fixture(entry, transaction)
        preterminal = entry._persistent_object_evidence(
            transaction,
            monotonic_deadline=time.monotonic() + 60.0,
            phase="PRETERMINAL",
        )
        entry._validate_persistent_object_snapshot_document(
            transaction,
            preterminal,
            phase="PRETERMINAL",
            reconcile_current=False,
        )

        projections = preterminal["member_projections"]
        assert isinstance(projections, dict)
        fixture_projection = projections["fixture_project"]
        assert isinstance(fixture_projection, dict)
        assert fixture_projection["file_count"] == len(planned_members)
        assert (
            fixture_projection["directory_count"]
            == entry.SYNTHETIC_COMPLETE_FIXTURE_DIRECTORY_COUNT
        )
        assert fixture_projection["entry_count"] == (
            len(planned_members) + entry.SYNTHETIC_COMPLETE_FIXTURE_DIRECTORY_COUNT
        )
        assert [member["path"] for member in fixture_projection["members"]] == expected_paths
    finally:
        close_persistent_snapshot_context(entry, ledger)


def test_admission_rejects_any_accepted_reference_member(tmp_path: Path) -> None:
    entry = load_entry()
    ledger = None
    try:
        ledger, _, transaction, _ = make_persistent_snapshot_context(
            entry,
            tmp_path,
            "admission-accepted-reference",
        )
        fixture_root = transaction.layout.fixtures / "project"
        premature = entry.PurePosixPath("data/silver/accepted/snapshot-premature/manifest.json")
        entry._create_directories(fixture_root, premature.parent)
        entry._write_new(
            fixture_root / premature,
            b"premature-accepted-reference",
            transaction.root,
            stage="TEST_PREMATURE_ACCEPTED_REFERENCE",
        )

        with pytest.raises(entry.ReproductionError) as invalid:
            entry._persistent_object_evidence(
                transaction,
                monotonic_deadline=time.monotonic() + 60.0,
                phase="ADMISSION",
            )
        assert invalid.value.code == "PERSISTENT_ACCEPTED_MEMBER_UNVALIDATED"
        assert invalid.value.cleanup_safe is False
    finally:
        close_persistent_snapshot_context(entry, ledger)


def test_preterminal_accepts_nested_accepted_reference_and_rejects_adjacent_path(
    tmp_path: Path,
) -> None:
    entry = load_entry()
    ledger = None
    try:
        ledger, _, transaction, _ = make_persistent_snapshot_context(
            entry,
            tmp_path,
            "preterminal-accepted-reference",
        )
        assert transaction.validated_accepted_snapshot_id is None
        assert transaction.validated_accepted_inventory is None
        assert transaction.validated_accepted_capacity is None
        fixture_root = transaction.layout.fixtures / "project"
        accepted_payloads = {
            entry.PurePosixPath(
                "data/silver/accepted/snapshot-reference/manifest.json"
            ): b'{"status":"synthetic-reference"}',
            entry.PurePosixPath(
                "data/silver/accepted/snapshot-reference/partitions/"
                "symbol=XLK/year=2026/month=09/part-000.parquet"
            ): b"synthetic-reference-partition",
        }
        for relative, payload in accepted_payloads.items():
            entry._create_directories(fixture_root, relative.parent)
            entry._write_new(
                fixture_root / relative,
                payload,
                transaction.root,
                stage="TEST_ACCEPTED_REFERENCE_FIXTURE",
            )
        empty_nested = entry.PurePosixPath("data/silver/accepted/snapshot-reference/empty/nested")
        entry._create_directories(fixture_root, empty_nested)

        preterminal = entry._persistent_object_evidence(
            transaction,
            monotonic_deadline=time.monotonic() + 60.0,
            phase="PRETERMINAL",
        )
        entry._validate_persistent_object_snapshot_document(
            transaction,
            preterminal,
            phase="PRETERMINAL",
            reconcile_current=False,
        )
        fixture_projection = preterminal["member_projections"]["fixture_project"]
        assert isinstance(fixture_projection, dict)
        observed_paths = [member["path"] for member in fixture_projection["members"]]
        assert observed_paths == sorted(
            [relative.as_posix() for relative in accepted_payloads],
            key=lambda value: entry.PurePosixPath(value).parts,
        )
        assert empty_nested.as_posix() in fixture_projection["directories"]
        assert "data/silver/accepted" in fixture_projection["directories"]

        adjacent = entry.PurePosixPath("data/silver/accepted-adjacent/rogue.bin")
        entry._create_directories(fixture_root, adjacent.parent)
        entry._write_new(
            fixture_root / adjacent,
            b"adjacent-path-must-not-be-admitted",
            transaction.root,
            stage="TEST_ACCEPTED_REFERENCE_ADJACENT",
        )
        with pytest.raises(entry.ReproductionError) as invalid:
            entry._persistent_object_evidence(
                transaction,
                monotonic_deadline=time.monotonic() + 60.0,
                phase="PRETERMINAL",
            )
        assert invalid.value.code == "PERSISTENT_FIXTURE_NAMESPACE_UNPLANNED_MEMBER"
        assert invalid.value.cleanup_safe is False
    finally:
        close_persistent_snapshot_context(entry, ledger)


@pytest.mark.parametrize(
    "drift_kind",
    ["snapshot_inventory", "root_capacity", "root_membership"],
)
def test_bound_accepted_reference_requires_exact_snapshot_and_root_capacity(
    tmp_path: Path,
    drift_kind: str,
) -> None:
    entry = load_entry()
    ledger = None
    try:
        ledger, _, transaction, _ = make_persistent_snapshot_context(
            entry,
            tmp_path,
            f"bound-accepted-{drift_kind.replace('_', '-')}",
        )
        materialize_complete_frozen_fixture(entry, transaction)
        fixture_root = transaction.layout.fixtures / "project"
        snapshot_id = "snapshot-authenticated-reference"
        accepted_root = fixture_root / "data/silver/accepted"
        accepted_snapshot = accepted_root / snapshot_id
        accepted_member = accepted_snapshot / "nested/manifest.json"
        accepted_payload = b'{"status":"authenticated-reference"}'
        entry._create_directories(
            fixture_root,
            entry.PurePosixPath(f"data/silver/accepted/{snapshot_id}/nested"),
        )
        entry._write_new(
            accepted_member,
            accepted_payload,
            transaction.root,
            stage="TEST_BOUND_ACCEPTED_REFERENCE",
        )
        accepted_inventory = entry._tree_inventory(
            accepted_snapshot,
            transaction.root,
            monotonic_deadline=time.monotonic() + 60.0,
        )
        accepted_capacity = entry._streaming_tree_inventory(
            accepted_root,
            transaction.root,
            monotonic_deadline=time.monotonic() + 60.0,
            stage="TEST_BOUND_ACCEPTED_REFERENCE",
        )
        entry._bind_validated_accepted_expectation(
            transaction,
            snapshot_id=snapshot_id,
            inventory=accepted_inventory,
            capacity=accepted_capacity,
        )
        assert transaction.validated_accepted_snapshot_id == snapshot_id
        assert transaction.validated_accepted_inventory == accepted_inventory
        assert transaction.validated_accepted_capacity == accepted_capacity

        preterminal = entry._persistent_object_evidence(
            transaction,
            monotonic_deadline=time.monotonic() + 60.0,
            phase="PRETERMINAL",
        )
        entry._validate_persistent_object_snapshot_document(
            transaction,
            preterminal,
            phase="PRETERMINAL",
            reconcile_current=False,
        )

        if drift_kind == "snapshot_inventory":
            accepted_member.write_bytes(b"authenticated-reference-drift")
        elif drift_kind == "root_capacity":
            entry._create_directories(
                fixture_root,
                entry.PurePosixPath(f"data/silver/accepted/{snapshot_id}/new-empty-directory"),
            )
        else:
            entry._create_directories(
                fixture_root,
                entry.PurePosixPath("data/silver/accepted/snapshot-adjacent"),
            )
        with pytest.raises(entry.ReproductionError) as drifted:
            entry._persistent_object_evidence(
                transaction,
                monotonic_deadline=time.monotonic() + 60.0,
                phase="CLEANUP",
            )
        assert drifted.value.code == "PERSISTENT_ACCEPTED_EXPECTATION_DRIFT"
        assert drifted.value.cleanup_safe is False
    finally:
        close_persistent_snapshot_context(entry, ledger)


def test_candidate_expectations_bind_together_when_sigint_arrives_mid_transition(
    tmp_path: Path,
) -> None:
    entry = load_entry()
    ledger = None
    try:
        ledger, _, transaction, _ = make_persistent_snapshot_context(
            entry,
            tmp_path,
            "atomic-candidate-binding",
        )
        armed = False

        class InterruptingEvidenceTransaction(entry.EvidenceTransaction):
            __slots__ = ()

            def __setattr__(self, name: str, value: object) -> None:
                super().__setattr__(name, value)
                if armed and name == "validated_accepted_capacity":
                    queue_catchable_sigint()

        interrupted_transaction = InterruptingEvidenceTransaction(
            root=transaction.root,
            layout=transaction.layout,
            reproduction_id=transaction.reproduction_id,
            scenario=transaction.scenario,
            reserved_objects=transaction.reserved_objects,
            reservation_sha256=transaction.reservation_sha256,
        )
        accepted_inventory = {
            "file_count": 1,
            "total_bytes": 17,
            "sha256": "A" * 64,
        }
        accepted_capacity = {
            "directory_count": 1,
            "entry_count": 2,
            "file_count": 1,
            "total_bytes": 17,
            "sha256": "B" * 64,
        }
        output_inventory = {
            "file_count": 1,
            "total_bytes": 19,
            "sha256": "C" * 64,
        }
        output_capacity = {
            "directory_count": 1,
            "entry_count": 2,
            "file_count": 1,
            "total_bytes": 19,
            "sha256": "D" * 64,
        }

        armed = True
        with pytest.raises(KeyboardInterrupt):
            entry._bind_validated_candidate_expectations(
                interrupted_transaction,
                snapshot_id=SILVER_SNAPSHOT_ID,
                accepted_inventory=accepted_inventory,
                accepted_capacity=accepted_capacity,
                output_inventory=output_inventory,
                output_capacity=output_capacity,
            )
        armed = False

        assert interrupted_transaction.validated_accepted_snapshot_id == SILVER_SNAPSHOT_ID
        assert interrupted_transaction.validated_accepted_inventory == accepted_inventory
        assert interrupted_transaction.validated_accepted_capacity == accepted_capacity
        assert interrupted_transaction.validated_output_inventory == output_inventory
        assert interrupted_transaction.validated_output_capacity == output_capacity
        entry._bind_validated_candidate_expectations(
            interrupted_transaction,
            snapshot_id=SILVER_SNAPSHOT_ID,
            accepted_inventory=accepted_inventory,
            accepted_capacity=accepted_capacity,
            output_inventory=output_inventory,
            output_capacity=output_capacity,
        )
        assert interrupted_transaction.validated_accepted_snapshot_id == SILVER_SNAPSHOT_ID
        assert interrupted_transaction.validated_accepted_inventory == accepted_inventory
        assert interrupted_transaction.validated_accepted_capacity == accepted_capacity
        assert interrupted_transaction.validated_output_inventory == output_inventory
        assert interrupted_transaction.validated_output_capacity == output_capacity
    finally:
        close_persistent_snapshot_context(entry, ledger)


def test_present_frozen_fixture_member_must_match_exact_identity(tmp_path: Path) -> None:
    entry = load_entry()
    ledger = None
    try:
        ledger, _, transaction, _ = make_persistent_snapshot_context(
            entry,
            tmp_path,
            "frozen-member-drift",
        )
        fixture_root = transaction.layout.fixtures / "project"
        entry._write_fixture_root(transaction.root, fixture_root)
        (fixture_root / "AGENTS.md").write_bytes(b"drifted-frozen-control")

        with pytest.raises(entry.ReproductionError) as drifted:
            entry._persistent_object_evidence(
                transaction,
                monotonic_deadline=time.monotonic() + 60.0,
                phase="PRETERMINAL",
            )
        assert drifted.value.code == "PERSISTENT_FROZEN_FIXTURE_DRIFT"
        assert drifted.value.cleanup_safe is False
    finally:
        close_persistent_snapshot_context(entry, ledger)


def test_authenticated_candidate_requires_complete_frozen_fixture(tmp_path: Path) -> None:
    entry = load_entry()
    ledger = None
    try:
        ledger, layout, transaction, _ = make_persistent_snapshot_context(
            entry,
            tmp_path,
            "authenticated-fixture-incomplete",
        )
        entry._write_fixture_root(
            transaction.root,
            transaction.layout.fixtures / "project",
        )
        output_inventory = entry._tree_inventory(
            layout.output,
            transaction.root,
            monotonic_deadline=time.monotonic() + 60.0,
        )
        output_capacity = entry._streaming_tree_inventory(
            layout.output,
            transaction.root,
            monotonic_deadline=time.monotonic() + 60.0,
            stage="TEST_AUTHENTICATED_FIXTURE_COMPLETENESS",
        )
        entry._bind_validated_output_expectation(
            transaction,
            output_inventory,
            output_capacity,
        )

        with pytest.raises(entry.ReproductionError) as incomplete:
            entry._persistent_object_evidence(
                transaction,
                monotonic_deadline=time.monotonic() + 60.0,
                phase="PRETERMINAL",
            )
        assert incomplete.value.code == "PERSISTENT_FROZEN_FIXTURE_INCOMPLETE"
        assert incomplete.value.cleanup_safe is False
    finally:
        close_persistent_snapshot_context(entry, ledger)


def test_recovery_census_accepts_a_partial_planned_fixture_set(
    tmp_path: Path,
) -> None:
    entry = load_entry()
    ledger = None
    try:
        ledger, _, transaction, _ = make_persistent_snapshot_context(
            entry,
            tmp_path,
            "recovery-partial-fixture",
        )
        entry._write_fixture_root(
            transaction.root,
            transaction.layout.fixtures / "project",
        )
        partial_members = entry.SYNTHETIC_CONTROL_FROZEN_MEMBERS
        expected_paths = sorted(
            [str(member["path"]) for member in partial_members],
            key=lambda value: entry.PurePosixPath(value).parts,
        )
        recovery = entry._persistent_object_evidence(
            transaction,
            monotonic_deadline=time.monotonic() + 60.0,
            phase="RECOVERY_900",
        )
        entry._validate_persistent_object_snapshot_document(
            transaction,
            recovery,
            phase="RECOVERY_900",
            reconcile_current=False,
        )

        projections = recovery["member_projections"]
        assert isinstance(projections, dict)
        fixture_projection = projections["fixture_project"]
        assert isinstance(fixture_projection, dict)
        assert fixture_projection["file_count"] == len(partial_members)
        assert fixture_projection["file_count"] < entry.SYNTHETIC_COMPLETE_FIXTURE_MEMBER_COUNT
        assert [member["path"] for member in fixture_projection["members"]] == expected_paths
    finally:
        close_persistent_snapshot_context(entry, ledger)


def test_admission_rejects_nonempty_unvalidated_output(tmp_path: Path) -> None:
    entry = load_entry()
    ledger = None
    try:
        ledger, layout, transaction, _ = make_persistent_snapshot_context(
            entry,
            tmp_path,
            "admission-nonempty-output",
        )
        premature_payload = b"output-before-authenticated-worker-evidence"
        premature_path = layout.output / "premature.bin"
        premature_path.write_bytes(premature_payload)
        entry._register_validated_child_file(
            premature_path,
            premature_payload,
            stage="TEST_PREMATURE_OUTPUT",
        )
        assert transaction.validated_output_inventory is None
        assert transaction.validated_output_capacity is None

        with pytest.raises(entry.ReproductionError) as invalid:
            entry._persistent_object_evidence(
                transaction,
                monotonic_deadline=time.monotonic() + 60.0,
                phase="ADMISSION",
            )
        assert invalid.value.code == "PERSISTENT_OUTPUT_MEMBER_UNVALIDATED"
        assert invalid.value.cleanup_safe is False
    finally:
        close_persistent_snapshot_context(entry, ledger)


@pytest.mark.parametrize("phase", ["PRETERMINAL", "CLEANUP", "RECOVERY_900"])
def test_failure_censuses_retain_bounded_unvalidated_partial_output(
    tmp_path: Path,
    phase: str,
) -> None:
    entry = load_entry()
    ledger = None
    try:
        ledger, layout, transaction, _ = make_persistent_snapshot_context(
            entry,
            tmp_path,
            f"partial-output-{phase.lower().replace('_', '-')}",
        )
        partial_payload = b"partial-output-before-worker-failure"
        partial_path = layout.output / "partial.bin"
        partial_path.write_bytes(partial_payload)
        entry._register_validated_child_file(
            partial_path,
            partial_payload,
            stage="TEST_PARTIAL_FAILURE_OUTPUT",
        )
        assert transaction.validated_output_inventory is None
        assert transaction.validated_output_capacity is None

        census = entry._persistent_object_evidence(
            transaction,
            monotonic_deadline=time.monotonic() + 60.0,
            phase=phase,
        )
        entry._validate_persistent_object_snapshot_document(
            transaction,
            census,
            phase=phase,
            reconcile_current=False,
        )
        output_inventory = census["namespace_inventories"]["output"]
        output_projection = census["member_projections"]["output"]
        assert output_inventory["file_count"] == 1
        assert output_inventory["total_bytes"] == len(partial_payload)
        assert output_projection["state"] == "PRESENT"
        assert output_projection["members"] == [
            {
                "path": "partial.bin",
                "bytes": len(partial_payload),
                "sha256": hashlib.sha256(partial_payload).hexdigest().upper(),
            }
        ]
    finally:
        close_persistent_snapshot_context(entry, ledger)


@pytest.mark.parametrize(
    ("parent_name", "child_name"),
    [
        ("scratch", "source"),
        ("scratch", "wheelhouse"),
        ("fixture_project", "output"),
    ],
)
def test_named_child_projection_must_equal_its_parent_subset(
    tmp_path: Path,
    parent_name: str,
    child_name: str,
) -> None:
    entry = load_entry()
    ledger = None
    try:
        ledger, _, transaction, admission = make_persistent_snapshot_context(
            entry,
            tmp_path,
            f"child-binding-{child_name}",
        )
        mutated = clone_json_object(admission)
        inventories = mutated["namespace_inventories"]
        governed = mutated["governed_namespaces"]
        projections = mutated["member_projections"]
        assert isinstance(inventories, dict)
        assert isinstance(governed, dict)
        assert isinstance(projections, dict)
        child_projection = projections[child_name]
        assert isinstance(child_projection, dict)
        if child_name == "output":
            members = child_projection["members"]
            assert isinstance(members, list)
            members.append(
                {
                    "path": "rogue.bin",
                    "bytes": 1,
                    "sha256": hashlib.sha256(b"x").hexdigest().upper(),
                }
            )
        else:
            identity = {"device": 101, "inode": 202}
            child_projection = {
                "state": "PRESENT",
                "directory_identity": identity,
                "directories": [],
                "members": [],
            }
            projections[child_name] = child_projection
            child_governed = governed[child_name]
            assert isinstance(child_governed, dict)
            governed[child_name] = {
                "path": child_governed["path"],
                "state": "PRESENT",
                "type": "DIRECTORY",
                **identity,
            }
        refresh_member_projection(entry, child_projection)
        inventories[child_name] = inventory_from_member_projection(entry, child_projection)

        with pytest.raises(entry.ReproductionError) as invalid:
            entry._validate_persistent_object_snapshot_document(
                transaction,
                mutated,
                phase="ADMISSION",
                reconcile_current=False,
            )
        assert invalid.value.code == "PERSISTENT_SNAPSHOT_CHILD_PROJECTION_INVALID"
        assert parent_name in {"scratch", "fixture_project"}
    finally:
        close_persistent_snapshot_context(entry, ledger)


def test_persistent_snapshot_rejects_float_counts_absent_immutables_and_overages(
    tmp_path: Path,
) -> None:
    entry = load_entry()
    ledger = None
    try:
        ledger, _, transaction, admission = make_persistent_snapshot_context(
            entry,
            tmp_path,
            "snapshot-exact-scalars",
        )

        def assert_invalid(
            value: dict[str, object],
            code: str,
        ) -> None:
            with pytest.raises(entry.ReproductionError) as invalid:
                entry._validate_persistent_object_snapshot_document(
                    transaction,
                    value,
                    phase="ADMISSION",
                    reconcile_current=False,
                )
            assert invalid.value.code == code

        configured_count = clone_json_object(admission)
        configured_count["configured_object_count"] = float(
            configured_count["configured_object_count"]
        )
        assert_invalid(configured_count, "PERSISTENT_SNAPSHOT_INVALID")

        observed_count = clone_json_object(admission)
        observed_count["observed_present_object_count"] = float(
            observed_count["observed_present_object_count"]
        )
        assert_invalid(observed_count, "PERSISTENT_SNAPSHOT_ARITHMETIC_INVALID")

        configured_total = clone_json_object(admission)
        totals = configured_total["configured_namespace_totals"]
        assert isinstance(totals, dict)
        whole_run = totals["whole_run"]
        assert isinstance(whole_run, dict)
        whole_run["maximum_file_count"] = float(whole_run["maximum_file_count"])
        assert_invalid(configured_total, "PERSISTENT_SNAPSHOT_CONFIGURED_TOTALS_INVALID")

        reservation_float = clone_json_object(admission)
        reservations = reservation_float["reserved_objects"]
        assert isinstance(reservations, list)
        first_reservation = reservations[0]
        assert isinstance(first_reservation, dict)
        first_reservation["maximum_bytes"] = float(first_reservation["maximum_bytes"])
        assert_invalid(reservation_float, "PERSISTENT_SNAPSHOT_RESERVATIONS_INVALID")

        absent_inventory = clone_json_object(admission)
        absent_inventories = absent_inventory["namespace_inventories"]
        assert isinstance(absent_inventories, dict)
        absent_inventories["run_root"] = {"state": "ABSENT"}
        assert_invalid(absent_inventory, "PERSISTENT_SNAPSHOT_IMMUTABLE_INVENTORY_INVALID")

        absent_governed = clone_json_object(admission)
        absent_governed_rows = absent_governed["governed_namespaces"]
        assert isinstance(absent_governed_rows, dict)
        fixture_row = absent_governed_rows["fixtures"]
        assert isinstance(fixture_row, dict)
        absent_governed_rows["fixtures"] = {
            "path": fixture_row["path"],
            "state": "ABSENT",
            "type": "ABSENT",
        }
        assert_invalid(absent_governed, "PERSISTENT_SNAPSHOT_IMMUTABLE_NAMESPACE_INVALID")

        inventory_overage = clone_json_object(admission)
        overage_inventories = inventory_overage["namespace_inventories"]
        assert isinstance(overage_inventories, dict)
        run_inventory = overage_inventories["run_root"]
        assert isinstance(run_inventory, dict)
        run_inventory["file_count"] = entry.APPLICATION_CAPACITY_BUDGETS["maximum_file_count"] + 1
        run_inventory["entry_count"] = (
            run_inventory["file_count"] + run_inventory["directory_count"]
        )
        assert_invalid(inventory_overage, "PERSISTENT_SNAPSHOT_NAMESPACE_BUDGET_INVALID")

        projection_overage = clone_json_object(admission)
        overage_projections = projection_overage["member_projections"]
        assert isinstance(overage_projections, dict)
        scratch_projection = overage_projections["scratch"]
        assert isinstance(scratch_projection, dict)
        scratch_projection["total_bytes"] = entry.MAX_ARCHIVE_BYTES + 1
        assert_invalid(projection_overage, "PERSISTENT_SNAPSHOT_MEMBERS_INVALID")
    finally:
        close_persistent_snapshot_context(entry, ledger)


def test_persistent_snapshot_reconciliation_accepts_one_complete_successor(
    tmp_path: Path,
) -> None:
    entry = load_entry()
    ledger = None
    try:
        ledger, layout, transaction, admission = make_persistent_snapshot_context(
            entry,
            tmp_path,
            "one-successor",
        )
        phase_payload = b"phase-a"
        phase_marker = layout.scratch / "phase.txt"
        phase_marker.write_bytes(phase_payload)
        entry._register_validated_child_file(
            phase_marker,
            phase_payload,
            stage="TEST_SUCCESSOR_PHASE",
        )
        preterminal = entry._persistent_object_evidence(
            transaction,
            monotonic_deadline=time.monotonic() + 60.0,
            phase="PRETERMINAL",
        )
        write_snapshot_document(
            entry,
            transaction,
            "namespace-preterminal.json",
            preterminal,
        )

        entry._validate_persistent_object_snapshot_document(
            transaction,
            admission,
            phase="ADMISSION",
        )
    finally:
        close_persistent_snapshot_context(entry, ledger)


def test_persistent_snapshot_reconciliation_rejects_cross_phase_view_mixing(
    tmp_path: Path,
) -> None:
    entry = load_entry()
    ledger = None
    try:
        ledger, layout, transaction, admission = make_persistent_snapshot_context(
            entry,
            tmp_path,
            "no-phase-mixing",
        )
        scratch_marker = layout.scratch / "phase.txt"
        scratch_payload = b"phase-a"
        scratch_marker.write_bytes(scratch_payload)
        entry._register_validated_child_file(
            scratch_marker,
            scratch_payload,
            stage="TEST_PHASE_MIXING",
        )
        preterminal = entry._persistent_object_evidence(
            transaction,
            monotonic_deadline=time.monotonic() + 60.0,
            phase="PRETERMINAL",
        )
        write_snapshot_document(
            entry,
            transaction,
            "namespace-preterminal.json",
            preterminal,
        )

        materialize_complete_frozen_fixture(entry, transaction)
        source, source_identity = entry._create_owned_directory(layout.scratch, "source")
        output_payload = b"candidate-b"
        output_member = layout.output / "candidate.bin"
        output_member.write_bytes(output_payload)
        entry._register_validated_child_file(
            output_member,
            output_payload,
            stage="TEST_PHASE_MIXING",
        )
        output_inventory = entry._tree_inventory(
            layout.output,
            transaction.root,
            monotonic_deadline=time.monotonic() + 60.0,
        )
        output_capacity = entry._streaming_tree_inventory(
            layout.output,
            transaction.root,
            monotonic_deadline=time.monotonic() + 60.0,
            stage="TEST_PHASE_MIXING",
        )
        entry._bind_validated_output_expectation(
            transaction,
            output_inventory,
            output_capacity,
        )
        cleanup = entry._persistent_object_evidence(
            transaction,
            monotonic_deadline=time.monotonic() + 60.0,
            phase="CLEANUP",
        )
        write_snapshot_document(
            entry,
            transaction,
            "namespace-cleanup.json",
            cleanup,
        )
        entry._remove_owned_tree(
            source,
            source_identity,
            transaction.root,
            monotonic_deadline=time.monotonic() + 60.0,
        )

        with pytest.raises(entry.ReproductionError) as mixed:
            entry._validate_persistent_object_snapshot_document(
                transaction,
                admission,
                phase="ADMISSION",
            )
        assert mixed.value.code == "PERSISTENT_SNAPSHOT_MUTABLE_NAMESPACE_UNRECONCILED"
        assert "one internally consistent later-census successor" in str(mixed.value)
    finally:
        close_persistent_snapshot_context(entry, ledger)


def test_validated_output_expectation_precedes_preterminal_and_rejects_drift(
    tmp_path: Path,
) -> None:
    entry = load_entry()
    ledger = None
    try:
        ledger, layout, transaction, _ = make_persistent_snapshot_context(
            entry,
            tmp_path,
            "validated-output-expectation",
        )
        materialize_complete_frozen_fixture(entry, transaction)
        candidate_payload = b"candidate-output"
        candidate_path = layout.output / "candidate.bin"
        candidate_path.write_bytes(candidate_payload)
        entry._register_validated_child_file(
            candidate_path,
            candidate_payload,
            stage="TEST_OUTPUT_EXPECTATION",
        )
        output_inventory = entry._tree_inventory(
            layout.output,
            transaction.root,
            monotonic_deadline=time.monotonic() + 60.0,
        )
        output_capacity = entry._streaming_tree_inventory(
            layout.output,
            transaction.root,
            monotonic_deadline=time.monotonic() + 60.0,
            stage="TEST_OUTPUT_EXPECTATION",
        )
        entry._bind_validated_output_expectation(
            transaction,
            output_inventory,
            output_capacity,
        )
        assert transaction.validated_output_inventory == output_inventory
        assert transaction.validated_output_capacity == output_capacity

        preterminal = entry._persistent_object_evidence(
            transaction,
            monotonic_deadline=time.monotonic() + 60.0,
            phase="PRETERMINAL",
        )
        entry._validate_persistent_object_snapshot_document(
            transaction,
            preterminal,
            phase="PRETERMINAL",
            reconcile_current=False,
        )

        candidate_path.write_bytes(b"candidate-output-drift")
        with pytest.raises(entry.ReproductionError) as drifted:
            entry._persistent_object_evidence(
                transaction,
                monotonic_deadline=time.monotonic() + 60.0,
                phase="PRETERMINAL",
            )
        assert drifted.value.code == "PERSISTENT_OUTPUT_EXPECTATION_DRIFT"
        assert drifted.value.cleanup_safe is False
    finally:
        close_persistent_snapshot_context(entry, ledger)


def test_preterminal_census_binds_source_absence_and_exact_wheelhouse(
    tmp_path: Path,
) -> None:
    entry = load_entry()
    ledger = None
    try:
        ledger, layout, transaction, _ = make_persistent_snapshot_context(
            entry,
            tmp_path,
            "preterminal-wheelhouse",
        )
        wheelhouse, _ = entry._create_owned_directory(layout.scratch, "wheelhouse")
        build_inventory_payload = b'{"status":"test"}'
        wheel_payload = b"synthetic-wheel"
        build_inventory_path = wheelhouse / "build-import-inventory.json"
        wheel_path = wheelhouse / "mrie-0.0.0-py3-none-any.whl"
        build_inventory_path.write_bytes(build_inventory_payload)
        wheel_path.write_bytes(wheel_payload)
        entry._register_validated_child_file(
            build_inventory_path,
            build_inventory_payload,
            stage="TEST_PRETERMINAL_WHEELHOUSE",
        )
        entry._register_validated_child_file(
            wheel_path,
            wheel_payload,
            stage="TEST_PRETERMINAL_WHEELHOUSE",
        )
        preterminal = entry._persistent_object_evidence(
            transaction,
            monotonic_deadline=time.monotonic() + 60.0,
            phase="PRETERMINAL",
        )
        entry._validate_persistent_object_snapshot_document(
            transaction,
            preterminal,
            phase="PRETERMINAL",
            reconcile_current=False,
        )

        projections = preterminal["member_projections"]
        inventories = preterminal["namespace_inventories"]
        governed = preterminal["governed_namespaces"]
        assert isinstance(projections, dict)
        assert isinstance(inventories, dict)
        assert isinstance(governed, dict)
        assert projections["source"] == {
            "state": "ABSENT",
            "directories": [],
            "members": [],
        }
        assert inventories["source"] == {"state": "ABSENT"}
        assert governed["source"]["state"] == "ABSENT"
        wheelhouse_projection = projections["wheelhouse"]
        assert isinstance(wheelhouse_projection, dict)
        assert wheelhouse_projection["file_count"] == 2
        assert wheelhouse_projection["directory_count"] == 0
        assert wheelhouse_projection["entry_count"] == 2
        assert wheelhouse_projection["total_bytes"] == len(build_inventory_payload) + len(
            wheel_payload
        )
        assert [member["path"] for member in wheelhouse_projection["members"]] == [
            "build-import-inventory.json",
            "mrie-0.0.0-py3-none-any.whl",
        ]
        scratch_projection = projections["scratch"]
        assert isinstance(scratch_projection, dict)
        assert "wheelhouse" in scratch_projection["directories"]
        assert [
            member["path"]
            for member in scratch_projection["members"]
            if member["path"].startswith("wheelhouse/")
        ] == [
            "wheelhouse/build-import-inventory.json",
            "wheelhouse/mrie-0.0.0-py3-none-any.whl",
        ]
    finally:
        close_persistent_snapshot_context(entry, ledger)


def test_capture_arity_source_disposition_and_wrapper_census_contracts_are_static() -> None:
    source = SCRIPT.read_text("utf-8")
    capture_bindings = re.findall(
        r"^\s*([A-Za-z_]\w*(?:,\s*[A-Za-z_]\w*)+) = _capture_direct_tree\(",
        source,
        flags=re.MULTILINE,
    )
    assert len(capture_bindings) == 10
    assert all(len(binding.split(",")) == 3 for binding in capture_bindings)
    assert '"source_tree_disposition": "REMOVED_AFTER_WHEEL_EXTRACTION"' in source
    assert "files, directories, identity = _capture_direct_tree(" in source
    assert "_streaming_projection_sha256(" in source
    assert '"complete_projection_sha256"' in source
    assert 'if phase == "ADMISSION" and any(' in source
    assert '"PERSISTENT_OUTPUT_MEMBER_UNVALIDATED"' in source
    assert 'if phase == "ADMISSION" and os.path.lexists(accepted_path):' in source
    assert '"PERSISTENT_ACCEPTED_MEMBER_UNVALIDATED"' in source
    assert '"PERSISTENT_FROZEN_FIXTURE_DRIFT"' in source
    assert '"PERSISTENT_FROZEN_FIXTURE_INCOMPLETE"' in source
    assert source.count("and transaction.validated_output_inventory is None") == 3
    candidate_evidence = source[
        source.index("def _validate_candidate_evidence(") : source.index(
            "def _extract_git_archive("
        )
    ]
    assert candidate_evidence.count("_bind_validated_candidate_expectations(") == 1
    assert "observed_accepted_capacity" in candidate_evidence
    assert "output_inventory=observed_output" in candidate_evidence
    assert "output_capacity=observed_capacity" in candidate_evidence
    assert 'accepted_entries != {snapshot_id: "DIRECTORY"}' in source
    candidate_validation_index = source.index(
        "candidate_output_inventory = _validate_candidate_evidence("
    )
    post_validation_deadline_index = source.index(
        '_require_plan_deadline(planned, stage="WORKER_RESULT")',
        candidate_validation_index,
    )
    post_validation_segment = source[candidate_validation_index:post_validation_deadline_index]
    assert "_bind_validated_output_expectation(" not in post_validation_segment
    preterminal_index = source.index(
        'filename="namespace-preterminal.json"',
        candidate_validation_index,
    )
    assert candidate_validation_index < post_validation_deadline_index < preterminal_index

    wrapper = POWERSHELL.read_text("utf-8")
    coordinator_sha256 = hashlib.sha256(SCRIPT.read_bytes()).hexdigest().upper()
    assert f'$coordinatorSha256 = "{coordinator_sha256}"' in wrapper
    retained_fixture_validator = wrapper[
        wrapper.index("function Assert-MrieRetainedFixtureReferenceBinding {") : wrapper.index(
            "function Assert-MrieWorkerResultArtifact {"
        )
    ]
    for retained_contract in (
        "lost an exact frozen fixture member",
        "accepted-reference member outside its exact snapshot",
        "retained accepted-reference files do not match the worker marker",
        "retained accepted-reference directory set drifted",
        "retained fixture directory outside the planned namespaces",
    ):
        assert retained_contract in retained_fixture_validator
    retained_fixture_call = wrapper[
        wrapper.index("Assert-MrieRetainedFixtureReferenceBinding `") : wrapper.index(
            "if ($coordinatorEvidence.commands -isnot [System.Collections.IList])"
        )
    ]
    assert "terminal_snapshot_document.member_projections.fixture_project" in (
        retained_fixture_call
    )
    assert "candidate_complete_document" in retained_fixture_call
    assert "synthetic_fixture_binding.complete_fixture_manifest" in retained_fixture_call
    transaction_validation = wrapper[
        wrapper.index("function Get-MrieTransactionValidation {") : wrapper.index(
            "function Assert-MrieApplicationCapacityPolicy {"
        )
    ]
    precommit_census = wrapper[
        wrapper.index("function Get-MriePreWrapperCommitCensus {") : wrapper.index(
            "function Get-MrieEnvironmentIdentityProjection {"
        )
    ]
    assert "$immutableGovernedBaseline = $null" in transaction_validation
    assert (
        "An immutable governed namespace identity changed across census phases."
        in transaction_validation
    )
    for child_binding in (
        "-ParentProjection $memberProjections.scratch",
        "-ChildProjection $memberProjections.source",
        "-ChildProjection $memberProjections.wheelhouse",
        "-ParentProjection $memberProjections.fixture_project",
        "-ChildProjection $memberProjections.output",
    ):
        assert child_binding in transaction_validation
    assert '$expectedPhase -ceq "ADMISSION"' in transaction_validation
    assert '$memberProjections.source.state -cne "ABSENT"' in transaction_validation
    assert '$memberProjections.wheelhouse.state -cne "ABSENT"' in transaction_validation
    assert "$preterminalSnapshot = $snapshotDocuments[1]" in transaction_validation
    assert (
        "$preterminalBuildInventory = (\n"
        "        $workerPlanArtifacts.worker_plan.document.reduced_worker_projection."
        "build_import_inventory\n"
        "    )" in transaction_validation
    )
    assert "[int64]$wheelhouseInventory.directory_count -ne 0" in transaction_validation
    assert "[int64]$wheelhouseInventory.file_count -ne 2" in transaction_validation
    assert "[int64]$wheelhouseInventory.entry_count -ne 2" in transaction_validation
    assert (
        "[int64]$preterminalBuildInventory.retained_wheelhouse_output.total_bytes"
        in transaction_validation
    )
    assert "$wheelhouseMembers.Count -ne 2" in transaction_validation
    assert '$wheelPath -ceq "mrie-0.0.0-py3-none-any.whl"' in transaction_validation
    assert "bytes = $preterminalBuildInventory.bytes" in transaction_validation
    assert "sha256 = $preterminalBuildInventory.sha256" in transaction_validation
    assert "bytes = $preterminalBuildInventory.project_wheel.bytes" in transaction_validation
    assert "sha256 = $preterminalBuildInventory.project_wheel.sha256" in transaction_validation
    assert "$scratchWheelhouseMembers" in transaction_validation
    assert "-Right $wheelhouseMembers" in transaction_validation
    assert (
        "terminal_snapshot_document = $snapshotDocuments[$snapshotDocuments.Count - 1]"
        in transaction_validation
    )
    assert "$recoverySnapshotIndex = 3 + $recoveryOffset" in transaction_validation
    assert (
        "$scratchDisposition = [string]$snapshots[$recoverySnapshotIndex].scratch_disposition"
        in transaction_validation
    )
    assert '$scratchDisposition -ceq "PRESENT"' in transaction_validation
    assert '$recoveryCleanup.scratch_environment -cne "UNCERTAIN"' in transaction_validation
    assert (
        "$retainedDocument = $TransactionValidation.terminal_snapshot_document" in precommit_census
    )
    assert "$scratchProjection = $retainedDocument.member_projections.scratch" in precommit_census
    assert "TERMINAL_CENSUS_SCRATCH_PROJECTION" in precommit_census
    assert "cleanup_snapshot_document" not in precommit_census
    assert "EXACT_POST_TERMINAL_CENSUS_REFERENCE" in precommit_census


def test_stream_accumulator_hashes_every_byte_but_retains_only_a_tail() -> None:
    entry = load_entry()
    payload = bytes(range(256)) * 5_000
    accumulator = entry._StreamAccumulator(hard_limit=1_000_000, retain_limit=2_048)
    for start in range(0, len(payload), 7_919):
        accumulator.add(payload[start : start + 7_919])
    result = accumulator.result()
    assert result.total_bytes == len(payload)
    assert result.sha256 == hashlib.sha256(payload).hexdigest().upper()
    assert result.exceeded_limit is True
    assert result.complete_payload is None
    assert result.tail_bytes == entry.MAX_STREAM_TAIL_BYTES
    assert base64.b64decode(result.tail_base64) == payload[-entry.MAX_STREAM_TAIL_BYTES :]
    assert "complete_payload" not in result.evidence()


def test_job_object_sets_an_active_process_cap_and_fails_closed_on_drain_timeout() -> None:
    entry = load_entry()
    source = SCRIPT.read_text("utf-8")
    assert entry.MAX_ACTIVE_PROCESSES == 16
    assert "required_job_flags = 0x00002000 | 0x00000008" in source
    assert "limits.BasicLimitInformation.LimitFlags = required_job_flags" in source
    assert "ActiveProcessLimit = MAX_ACTIVE_PROCESSES" in source
    assert "confirmed_limits.BasicLimitInformation.LimitFlags != required_job_flags" in source
    assert (
        "confirmed_limits.BasicLimitInformation.ActiveProcessLimit != MAX_ACTIVE_PROCESSES"
        in source
    )
    assert "limits.BasicLimitInformation.LimitFlags != required_job_flags" in source
    assert "limits.BasicLimitInformation.ActiveProcessLimit != MAX_ACTIVE_PROCESSES" in source
    assert "0x0002000D" in source
    assert "0x00020002" in source
    assert "creation_flags = 0x00000004 | 0x08000000 | 0x00080000 | 0x00000400" in source
    assert "InitializeProcThreadAttributeList" in source
    assert "UpdateProcThreadAttribute" in source
    assert "CreateProcessW" in source
    bounded_job = source[source.index("def _run_bounded_job(") : source.index("def _git(")]
    assert "AssignProcessToJobObject" not in bounded_job
    assert 'termination_reason or "CAPTURE_DRAIN_TIMEOUT"' in source
    assert '"Dirty preparation escaped the 18 paths."' in source


def test_terminal_overflow_still_writes_minimal_bounded_fail_closed_evidence(
    tmp_path: Path,
) -> None:
    entry = load_entry()
    layout = entry._make_rehearsal_layout(tmp_path, "terminal-overflow-unit")
    plan = entry.ReproductionPlan(
        mode="REHEARSAL",
        scenario="SUCCESS",
        reproduction_id="terminal-overflow-unit",
        root=tmp_path,
        layout=layout,
        started_at=FIXED_NOW,
        enforce_governance=False,
        monotonic_deadline=time.monotonic() + 60.0,
    )
    terminal = entry._terminal_base(
        mode=plan.mode,
        scenario=plan.scenario,
        reproduction_id=plan.reproduction_id,
        started_at="2026-10-18T20:00:00Z",
    )
    terminal["authority_disposition"] = "NO_TIER_1_AUTHORITY_GRANTED_OR_CONSUMED"
    terminal["oversized"] = "x" * (entry.MAX_JSON_EVIDENCE_BYTES * 2)
    returned, exit_code = entry._write_terminal_best_effort(plan, terminal, 0)
    assert exit_code == 2
    assert returned["status"] == "FAIL_CLOSED"
    assert returned["terminal_stage"] == "EVIDENCE"
    on_disk = read_json(layout.terminal)
    assert on_disk["status"] == "FAIL_CLOSED"
    assert on_disk["terminal_stage"] == "EVIDENCE"
    assert on_disk["authority_disposition"] == "NO_TIER_1_AUTHORITY_GRANTED_OR_CONSUMED"
    assert layout.terminal.stat().st_size <= entry.MAX_JSON_EVIDENCE_BYTES


@pytest.mark.skipif(os.name != "nt", reason="Windows atomic evidence contract")
def test_terminal_final_readback_interrupt_commits_one_consistent_outcome(
    project_local_job_root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    entry = load_entry()
    layout = entry._make_rehearsal_layout(project_local_job_root, "terminal-readback-unit")
    ownership = entry.CommittedOutcomeOwnership()
    plan = entry.ReproductionPlan(
        mode="REHEARSAL",
        scenario="SUCCESS",
        reproduction_id="terminal-readback-unit",
        root=project_local_job_root,
        layout=layout,
        started_at=FIXED_NOW,
        enforce_governance=False,
        monotonic_deadline=time.monotonic() + 60.0,
        outcome_ownership=ownership,
    )
    terminal = entry._terminal_base(
        mode=plan.mode,
        scenario=plan.scenario,
        reproduction_id=plan.reproduction_id,
        started_at="2026-10-18T20:00:00Z",
    )
    terminal |= {
        "status": TRUSTED_SYNTHETIC_SUCCESS_STATUS,
        "terminal_stage": "COMPLETE",
        "authority_disposition": "NO_TIER_1_AUTHORITY_GRANTED_OR_CONSUMED",
    }
    real_read = entry._read_direct_file
    interrupted = False

    def interrupt_at_final_readback(
        path: Path,
        root: Path,
        *,
        maximum: int,
        stage: str,
        expected_identity: object | None = None,
    ) -> bytes:
        nonlocal interrupted
        payload = real_read(
            path,
            root,
            maximum=maximum,
            stage=stage,
            expected_identity=expected_identity,
        )
        if path == layout.terminal and stage == "EVIDENCE" and not interrupted:
            interrupted = True
            queue_catchable_sigint()
        return payload

    monkeypatch.setattr(entry, "_read_direct_file", interrupt_at_final_readback)
    returned = entry._write_terminal_best_effort(plan, terminal, 0)
    assert interrupted is True
    assert returned == (terminal, 0)
    assert ownership.value == (terminal, 0)
    assert read_json(layout.terminal) == terminal


@pytest.mark.skipif(os.name != "nt", reason="Windows atomic evidence contract")
def test_terminal_readback_mismatch_rolls_back_pass_and_publishes_fail_closed(
    project_local_job_root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    entry = load_entry()
    layout = entry._make_rehearsal_layout(project_local_job_root, "terminal-mismatch-unit")
    ownership = entry.CommittedOutcomeOwnership()
    plan = entry.ReproductionPlan(
        mode="REHEARSAL",
        scenario="SUCCESS",
        reproduction_id="terminal-mismatch-unit",
        root=project_local_job_root,
        layout=layout,
        started_at=FIXED_NOW,
        enforce_governance=False,
        monotonic_deadline=time.monotonic() + 60.0,
        outcome_ownership=ownership,
    )
    terminal = entry._terminal_base(
        mode=plan.mode,
        scenario=plan.scenario,
        reproduction_id=plan.reproduction_id,
        started_at="2026-10-18T20:00:00Z",
    )
    terminal |= {
        "status": TRUSTED_SYNTHETIC_SUCCESS_STATUS,
        "terminal_stage": "COMPLETE",
        "authority_disposition": "NO_TIER_1_AUTHORITY_GRANTED_OR_CONSUMED",
    }
    real_read = entry._read_direct_file
    mismatched = False

    def mismatch_once(
        path: Path,
        root: Path,
        *,
        maximum: int,
        stage: str,
        expected_identity: object | None = None,
    ) -> bytes:
        nonlocal mismatched
        payload = real_read(
            path,
            root,
            maximum=maximum,
            stage=stage,
            expected_identity=expected_identity,
        )
        if path == layout.terminal and stage == "EVIDENCE" and not mismatched:
            mismatched = True
            return payload + b"mismatch"
        return payload

    monkeypatch.setattr(entry, "_read_direct_file", mismatch_once)
    returned, exit_code = entry._write_terminal_best_effort(plan, terminal, 0)
    assert mismatched is True
    assert exit_code == 2
    assert returned["status"] == "FAIL_CLOSED"
    assert returned["terminal_stage"] == "EVIDENCE"
    assert not layout.output.exists()
    assert read_json(layout.terminal) == returned
    assert ownership.value == (returned, 2)
    assert b'"status":"PASS_SYNTHETIC_NONSECURITY"' not in layout.terminal.read_bytes()
    assert not list(layout.run_root.glob(".terminal.json.*.tmp"))


@pytest.mark.skipif(os.name != "nt", reason="Windows Job Object contract")
def test_bounded_job_drains_large_stdout_and_stderr_without_unbounded_retention(
    project_local_job_root: Path,
) -> None:
    entry = load_entry()
    Path(sys.executable).relative_to(ROOT)
    byte_count = 2_000_000
    program = (
        "import sys;"
        f"sys.stdout.buffer.write(b'O'*{byte_count});sys.stdout.buffer.flush();"
        f"sys.stderr.buffer.write(b'E'*{byte_count});sys.stderr.buffer.flush()"
    )
    temp = project_local_job_root / "temp"
    temp.mkdir()
    result = entry._run_bounded_job(
        [sys.executable, "-I", "-B", "-P", "-c", program],
        cwd=project_local_job_root,
        environment=entry._scrubbed_environment(temp),
        timeout_seconds=30.0,
    )
    assert result.exit_code == 0
    assert result.classification == "EXITED"
    assert result.termination_reason is None
    assert result.capture_status == "COMPLETE"
    assert result.process_tree_status == "EMPTY"
    assert result.process_tree_empty is True
    assert result.active_processes_after == 0
    assert result.job_membership_confirmed is True
    assert result.job_limits_confirmed is True
    assert result.inherited_handle_policy_confirmed is True
    assert result.stdout.total_bytes == byte_count
    assert result.stderr.total_bytes == byte_count
    assert result.stdout.sha256 == hashlib.sha256(b"O" * byte_count).hexdigest().upper()
    assert result.stderr.sha256 == hashlib.sha256(b"E" * byte_count).hexdigest().upper()
    assert result.stdout.complete_payload is None
    assert result.stderr.complete_payload is None
    assert result.stdout.tail_bytes == entry.MAX_STREAM_TAIL_BYTES
    assert result.stderr.tail_bytes == entry.MAX_STREAM_TAIL_BYTES


@pytest.mark.skipif(os.name != "nt", reason="Windows Job Object contract")
def test_bounded_job_timeout_terminates_the_grandchild_process_tree(
    project_local_job_root: Path,
) -> None:
    entry = load_entry()
    Path(sys.executable).relative_to(ROOT)
    child = "import time;time.sleep(60)"
    parent = (
        "import subprocess,sys,time;"
        f"p=subprocess.Popen([sys.executable,'-I','-B','-P','-c',{child!r}]);"
        "print(p.pid,flush=True);time.sleep(60)"
    )
    temp = project_local_job_root / "temp"
    temp.mkdir()
    result = entry._run_bounded_job(
        [sys.executable, "-I", "-B", "-P", "-c", parent],
        cwd=project_local_job_root,
        environment=entry._scrubbed_environment(temp),
        timeout_seconds=5.0,
    )
    assert result.termination_reason == "TIMEOUT"
    assert result.capture_status == "COMPLETE"
    assert result.process_tree_status == "EMPTY"
    assert result.process_tree_empty is True
    assert result.active_processes_after == 0
    assert result.job_membership_confirmed is True
    assert result.job_limits_confirmed is True
    assert result.inherited_handle_policy_confirmed is True
    assert result.stdout.complete_payload is not None
    grandchild_pid = int(result.stdout.complete_payload.decode("ascii").strip())

    synchronize = 0x00100000
    process_query_limited_information = 0x1000
    wait_object_0 = 0
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.OpenProcess.argtypes = [ctypes.c_ulong, ctypes.c_int, ctypes.c_ulong]
    kernel32.OpenProcess.restype = ctypes.c_void_p
    kernel32.WaitForSingleObject.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
    kernel32.WaitForSingleObject.restype = ctypes.c_ulong
    kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
    kernel32.CloseHandle.restype = ctypes.c_int
    handle = kernel32.OpenProcess(
        synchronize | process_query_limited_information,
        False,
        grandchild_pid,
    )
    if handle:
        try:
            assert kernel32.WaitForSingleObject(handle, 0) == wait_object_0
        finally:
            kernel32.CloseHandle(handle)
    else:
        assert ctypes.get_last_error() == 87


def test_wrapper_refuses_live_then_uses_atomic_job_containment_and_exact_timing() -> None:
    entry = load_entry()
    wrapper = POWERSHELL.read_text("utf-8")
    argument_parser = wrapper[: wrapper.index('$expectedRoot = "')]
    assert "$rawArguments = @($args)" in argument_parser
    assert "[ValidateSet(" not in argument_parser
    assert "$seenOptions = [System.Collections.Generic.HashSet[string]]::new(" in argument_parser
    assert "[System.StringComparer]::Ordinal" in argument_parser
    assert '$option -cnotin @("-Mode", "-ReproductionId", "-Scenario")' in argument_parser
    assert "for ($argumentIndex = 0;" in argument_parser
    assert "$argumentIndex += 2" in argument_parser
    assert "switch -CaseSensitive ($option)" in argument_parser
    assert '"WRAPPER_ARGUMENT_VALUE_MISSING"' in argument_parser
    assert '"WRAPPER_UNEXPECTED_ARGUMENTS"' in argument_parser
    assert '"WRAPPER_DUPLICATE_ARGUMENT"' in argument_parser
    assert '"WRAPPER_MODE_MISSING"' in argument_parser
    assert '"WRAPPER_REPRODUCTION_ID_MISSING"' in argument_parser
    assert "AssuranceProfile" not in argument_parser
    assert "--assurance-profile" not in wrapper
    assert "The exact public argument contract was not satisfied." in argument_parser
    assert "Mode must match one exact case-sensitive governed value." in wrapper
    assert "Scenario must match one exact case-sensitive governed value." in wrapper
    assert "ReproductionId must be canonical lowercase ASCII." in wrapper
    assert "AUTHORIZED_REPRODUCTION does not permit an injected scenario." in wrapper
    refusal = wrapper.index('if ($Mode -ceq "AUTHORIZED_REPRODUCTION")')
    rehearsal_refusal = wrapper.index("$rehearsalRefusal = [ordered]@{")
    rehearsal_exit = wrapper.index("exit 3", rehearsal_refusal)
    native_type_initialization = wrapper.index("$nativePathType = New-MrieNativePathType", refusal)
    python_resolution = wrapper.index("$pythonPath =")
    python_invocation = wrapper.index(
        "$launchResult = Invoke-MrieContainedCoordinator",
        python_resolution,
    )
    assert refusal < rehearsal_refusal < rehearsal_exit < native_type_initialization
    assert native_type_initialization < python_resolution < python_invocation
    assert "AUTHORIZED_REPRODUCTION_DORMANT" in wrapper[refusal:python_resolution]
    assert "exit 2" in wrapper[refusal:python_resolution]
    live_refusal = wrapper[refusal:rehearsal_refusal]
    assert "assurance_profile = $exactDataBearingAssuranceProfile" in live_refusal
    assert '$exactDataBearingAssuranceProfile = "EXACT_DATA_BEARING_CONTAINMENT_V1"' in wrapper

    reduced_refusal = wrapper[rehearsal_refusal:native_type_initialization]
    assert '$trustedSyntheticAssuranceProfile = "TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1"' in wrapper
    assert '$trustedSyntheticSuccessStatus = "PASS_SYNTHETIC_NONSECURITY"' in wrapper
    lifecycle_expression = wrapper[
        wrapper.index("$staticIntegrationLifecycle = (") : wrapper.index(
            "$coordinatorWholeRunSeconds ="
        )
    ]
    assert "".join(re.findall(r'"([^"]*)"', lifecycle_expression)) == (STATIC_INTEGRATION_LIFECYCLE)
    expected_reduced_assignments = {
        "assurance_profile": "$trustedSyntheticAssuranceProfile",
        "identity_assurance": '"NOT_SEALED__DRIFT_DETECTION_ONLY"',
        "same_account_concurrent_mutation_assumption": '"ABSENT_DURING_GOVERNED_RUN"',
        "same_account_concurrent_mutation_protection": "$false",
        "filesystem_containment": '"NOT_PROVIDED"',
        "filesystem_access_evidence": '"INCOMPLETE__APPLICATION_DECLARED_ONLY"',
        "atomic_filesystem_capacity_enforcement": "$false",
        "outside_root_filesystem_effects": '"NOT_VERIFIED"',
        "network_egress_protection": "$false",
        "native_egress": '"NOT_VERIFIED"',
        "clean_environment_proof": "$false",
        "hermeticity": "$false",
        "accepted_data_access": '"PROHIBITED"',
        "process_tree_containment": '"UNPROVABLE"',
        "permitted_success_status": "$trustedSyntheticSuccessStatus",
        "status": '"REFUSED"',
        "data_bearing_evidence_consumption": '"PROHIBITED"',
    }
    top_level_assignments = {
        match.group("key"): match.group("value")
        for match in re.finditer(
            r"^    (?P<key>[a-z_]+) = (?P<value>[^\r\n]+)$",
            reduced_refusal,
            flags=re.MULTILINE,
        )
    }
    for key, expected in expected_reduced_assignments.items():
        assert top_level_assignments[key] == expected
    blocker_match = re.search(
        r"\$rehearsalBlockers = @\((?P<body>.*?)\n\)",
        wrapper,
        flags=re.DOTALL,
    )
    assert blocker_match is not None
    assert re.findall(r'"([A-Z0-9_]+)"', blocker_match.group("body")) == [
        "RUNTIME_INPUT_UNSET",
        "PROJECT_LOCAL_CPYTHON_BASE_UNSET",
        "PROJECT_LOCAL_DEPENDENCY_SITE_UNSET",
        "POWERSHELL7_IDENTITY_UNSET",
        "POWERSHELL7_UNAVAILABLE",
        "EXTERNAL_GIT_CLOSURE_UNSET",
        "TRUSTED_SYNTHETIC_GATE_SCRIPT_IDENTITY_UNSET",
        "TRUSTED_SYNTHETIC_GATE_DOCTOR_IDENTITY_UNSET",
        "TRUSTED_SYNTHETIC_GATE_TEST_IDENTITY_UNSET",
        "TRUSTED_SYNTHETIC_GATE_RUNTIME_IDENTITY_UNSET",
        "TRUSTED_SYNTHETIC_GATE_DEPENDENCY_IDENTITY_UNSET",
        "TRUSTED_SYNTHETIC_GATE_SOURCE_IDENTITY_UNSET",
        "TRUSTED_SYNTHETIC_GATE_GIT_IDENTITY_UNSET",
    ]
    runtime_binding_match = re.search(
        r"runtime_bindings = \[ordered\]@\{(?P<body>.*?)\n    \}",
        reduced_refusal,
        flags=re.DOTALL,
    )
    assert runtime_binding_match is not None
    assert set(
        re.findall(
            r'^        ([a-z0-9_]+) = "UNSET"$',
            runtime_binding_match.group("body"),
            re.MULTILINE,
        )
    ) == {
        "powershell7_absolute_path",
        "powershell7_exact_version",
        "powershell7_byte_count",
        "powershell7_sha256",
        "powershell7_provenance",
        "project_local_cpython_base",
        "project_local_dependency_site",
        "external_git_runtime_closure",
        "trusted_synthetic_gate_script_identity",
        "trusted_synthetic_gate_doctor_identity",
        "trusted_synthetic_gate_test_identity",
        "trusted_synthetic_gate_runtime_identity",
        "trusted_synthetic_gate_dependency_identity",
        "trusted_synthetic_gate_source_identity",
        "trusted_synthetic_gate_git_identity",
    }
    assert 'status = "PASS"' not in reduced_refusal
    assert "CreateProcessW" not in reduced_refusal
    path_guard = wrapper[
        wrapper.index("function Assert-DirectPathChain") : wrapper.index(
            "function New-MrieNativePathType"
        )
    ]
    assert "[System.StringComparison]::Ordinal" in path_guard
    assert "[System.IO.FileAttributes]::ReparsePoint" in path_guard
    assert "[System.IO.FileAttributes]::Device" in path_guard
    assert "LeafMustBeFile" in path_guard
    assert "GetPathRoot" not in path_guard
    assert "$volumeRoot" not in path_guard
    assert (
        "Assert-DirectPathChain -AuthorizedRoot $expectedRoot -LiteralPath $projectRoot" in wrapper
    )
    assert (
        "Assert-DirectPathChain -AuthorizedRoot $expectedRoot -LiteralPath $pythonPath "
        "-LeafMustBeFile $true" in wrapper
    )
    assert (
        "Assert-DirectPathChain -AuthorizedRoot $expectedRoot -LiteralPath $coordinatorPath "
        "-LeafMustBeFile $true" in wrapper
    )
    assert "A governed path escaped the authorized MRIE root." in path_guard
    assert "A required governed path component is unavailable." in path_guard
    assert "A governed path component has the wrong file type." in path_guard
    assert "-AuthorizedRoot $expectedRoot" in wrapper[python_resolution:]
    native_type_builder = wrapper[
        wrapper.index("function New-MrieNativePathType") : wrapper.index(
            "function Get-RetainedDirectoryState"
        )
    ]
    assert "[System.Reflection.Emit.AssemblyBuilder]::DefineDynamicAssembly(" in native_type_builder
    assert "[System.AppDomain]::CurrentDomain.DefineDynamicAssembly(" not in native_type_builder

    assert '"-I",' in wrapper
    assert '"-S",' in wrapper
    assert '"-B",' in wrapper
    assert '"-P",' in wrapper
    bootstrap = wrapper[wrapper.index("$bootstrap = @'") : wrapper.index("'@", python_resolution)]
    assert 'EXPECTED_ROOT = r"C:\\Projects\\Market Rotation Intelligence Engine"' in bootstrap
    assert "MAXIMUM = 2 * 1024 * 1024" in bootstrap
    assert "before = os.lstat(script)" in bootstrap
    assert "opened = os.fstat(descriptor)" in bootstrap
    assert "final_open = os.fstat(descriptor)" in bootstrap
    assert "after = os.lstat(script)" in bootstrap
    assert "after.st_nlink != 1" in bootstrap
    assert "hashlib.sha256(payload).hexdigest().upper() != expected_sha" in bootstrap
    assert "raise SystemExit(24)" in bootstrap
    assert 'compile(payload, script, "exec", dont_inherit=True)' in bootstrap

    contained = wrapper[
        wrapper.index("function Invoke-MrieContainedCoordinator") : wrapper.index(
            "Assert-DirectPathChain -AuthorizedRoot $expectedRoot -LiteralPath $projectRoot"
        )
    ]
    for native_method in (
        "CreateJobObjectW",
        "SetInformationJobObject",
        "InitializeProcThreadAttributeList",
        "UpdateProcThreadAttribute",
        "DeleteProcThreadAttributeList",
        "CreateProcessW",
        "ResumeThread",
        "WaitForSingleObject",
        "GetExitCodeProcess",
        "TerminateJobObject",
    ):
        assert native_method in wrapper
    assert "[IntPtr]::Size -ne 8" in wrapper
    assert "[System.Runtime.InteropServices.Architecture]::X64" in wrapper
    assert "The governed wrapper requires the frozen Windows x64 native ABI." in wrapper
    assert "0x00002008" in contained
    assert "$activeProcessLimitOffset = 40" in contained
    assert "$outerJobActiveProcessLimit = 64" in wrapper
    assert "$jobLimitEvidence = Get-MrieJobLimitEvidence -Job $job" in contained
    assert "$jobLimitEvidence.kill_on_job_close_configured -ne $true" in contained
    assert "$jobLimitEvidence.active_process_limit_configured -ne $true" in contained
    assert "$jobLimitEvidence.active_process_limit -ne $outerJobActiveProcessLimit" in contained
    assert "[int32]9" in contained
    assert "[uint32]2" in contained
    assert contained.index("0x0002000D") < contained.index('GetMethod("CreateProcessW")')
    assert contained.index("0x00020002") < contained.index('GetMethod("CreateProcessW")')
    assert "$creationFlags = [uint32](0x00000004 -bor 0x00080000 -bor 0x00000400)" in contained
    assert "$startupInformationByteCount = 112" in contained
    assert "$startupFlagsOffset = 60" in contained
    assert "$standardInputOffset = 80" in contained
    assert "$attributeListOffset = 104" in contained
    assert "0x00000100" in contained
    assert contained.index("$processResumed = $true") < contained.index('GetMethod("ResumeThread")')
    assert contained.index("$graceClock") < contained.index('GetMethod("TerminateJobObject")')
    assert contained.index('GetMethod("TerminateJobObject")') < contained.rindex(
        'GetMethod("CloseHandle")'
    )
    assert "AssignProcessToJobObject" not in wrapper
    assert "Start-Process" not in wrapper
    assert "& $pythonPath" not in wrapper

    whole_match = re.search(r"\$coordinatorWholeRunSeconds = (\d+)", wrapper)
    grace_match = re.search(r"\$coordinatorFinalizationGraceSeconds = (\d+)", wrapper)
    assert whole_match is not None
    assert grace_match is not None
    whole_seconds = int(whole_match.group(1))
    grace_seconds = int(grace_match.group(1))
    recovery_floor = 4 * entry.MAX_CLEANUP_GRACE_SECONDS + entry.MAX_EVIDENCE_GRACE_SECONDS
    assert whole_seconds == entry.MAX_WHOLE_RUN_SECONDS == 3_600
    assert recovery_floor == 130
    assert grace_seconds == 300
    assert grace_seconds >= recovery_floor
    assert whole_seconds + grace_seconds == 3_900
    assert "$coordinatorWholeRunSeconds + $coordinatorFinalizationGraceSeconds" in wrapper
    assert "$publicInvocationClock = [System.Diagnostics.Stopwatch]::StartNew()" in wrapper
    assert "$publicInvocationDeadlineUtc = $publicInvocationStartedAtUtc.AddSeconds(" in wrapper
    assert (
        "($launcherWholeRunSeconds * 1000) - $publicInvocationClock.ElapsedMilliseconds" in wrapper
    )
    assert "$wrapperCommitRecoveryReserveMilliseconds = [int64]130000" in wrapper
    assert "$futureLaunchReserveMilliseconds" in wrapper
    assert "-RemainingMilliseconds $currentLaunchWaitMilliseconds" in wrapper
    assert "-Clock $publicInvocationClock" in wrapper
    assert "-PublicClock $publicInvocationClock" in wrapper
    assert "-PublicDeadlineMilliseconds ($launcherWholeRunSeconds * 1000)" in wrapper
    assert "$graceClock.Elapsed.TotalSeconds -le" in wrapper
    assert "$coordinatorFinalizationGraceSeconds" in wrapper
    assert "if ($exitCode -eq 259)" in contained
    assert "$childExitCode = [int]$launchResult.exit_code" in wrapper
    assert "exit $childExitCode" in wrapper

    coordinator_pin = re.search(r'\$coordinatorSha256 = "([0-9A-F]{64})"', wrapper)
    python_pin = re.search(r'\$pythonSha256 = "([0-9A-F]{64})"', wrapper)
    assert coordinator_pin is not None
    assert python_pin is not None
    expected_coordinator_sha256 = hashlib.sha256(SCRIPT.read_bytes()).hexdigest().upper()
    assert coordinator_pin.group(1) == expected_coordinator_sha256
    assert wrapper.count(expected_coordinator_sha256) == 2
    assert (
        python_pin.group(1)
        == hashlib.sha256((ROOT / ".venv/Scripts/python.exe").read_bytes()).hexdigest().upper()
    )
    assert "[System.IO.FileShare]::Read" in wrapper
    assert "Get-LockedStreamSha256 -Stream $coordinatorLock" in wrapper
    assert "The retained coordinator changed during launch." in wrapper
    assert "ConvertTo-MrieWindowsCommandLineArgument" in contained
    assert "$commandLineText.Length -ge 32767" in contained
    assert "data/raw" not in wrapper
    silver_literals = set(re.findall(r'"([^"\r\n]*data/silver[^"\r\n]*)"', wrapper))
    assert silver_literals == {
        "/fixtures/project/data/silver/accepted",
        "/fixtures/project/data/silver/reproduced",
        "/fixtures/project/data/silver/reproduced/",
        "data/silver/accepted",
        "data/silver/reproduced",
        "data/silver/reproduced/",
    }
    assert re.findall(r"'[^'\r\n]*data/silver[^'\r\n]*'", wrapper) == []
    assert "data\\silver" not in wrapper
    assert '$RunRelativePath + "/fixtures/project/data/silver/accepted"' in wrapper
    assert '$RunRelativePath + "/fixtures/project/data/silver/reproduced"' in wrapper
    assert '$projectRoot + "/data/silver' not in wrapper
    assert 'Join-Path $projectRoot "data/silver' not in wrapper
    assert "$expectedRoot\\data\\silver" not in wrapper
    assert (
        wrapper.count(
            'checkpoint = "PHASE_3D_TRUSTED_SYNTHETIC_NO_PROTECTED_DATA_GATE_STATIC_INTEGRATION"'
        )
        == 2
    )

    source = SCRIPT.read_text("utf-8")
    check = (ROOT / "scripts/check.ps1").read_text("utf-8")
    readme = (ROOT / "README.md").read_text("utf-8")
    assert "accepts only a coordinator-authenticated ordered plan-v3/claim-v2 pair" in readme
    assert "accepts only a coordinator-authenticated ordered plan-v2/claim-v1 pair" not in readme
    assert entry.TRUSTED_SYNTHETIC_GATE_PLAN_SCHEMA_VERSION == (
        "mrie.phase3d_trusted_synthetic_gate_plan.v3"
    )
    assert entry.TRUSTED_SYNTHETIC_GATE_CLAIM_SCHEMA_VERSION == (
        "mrie.phase3d_trusted_synthetic_gate_claim.v2"
    )
    assert entry.TRUSTED_SYNTHETIC_GATE_RESULT_SCHEMA_VERSION == (
        "mrie.phase3d_trusted_synthetic_gate_result.v3"
    )
    assert "mrie.phase3d_trusted_synthetic_gate_plan.v1" not in source
    assert "mrie.phase3d_trusted_synthetic_gate_plan.v2" not in source
    assert "mrie.phase3d_trusted_synthetic_gate_claim.v1" not in source
    assert "mrie.phase3d_trusted_synthetic_gate_result.v1" not in source
    assert "mrie.phase3d_trusted_synthetic_gate_result.v2" not in source
    assert entry.TRUSTED_SYNTHETIC_GATE_CLAIM_CONSUMPTION_SCHEMA_VERSION == (
        "mrie.phase3d_trusted_synthetic_gate_claim_consumption.v1"
    )
    assert entry.TRUSTED_SYNTHETIC_GATE_STAGES == (
        "DISPOSABLE_SOURCE",
        "ACTIVATED_RUNTIME",
    )
    assert entry.TRUSTED_SYNTHETIC_GATE_LAUNCH_ENVIRONMENT == (
        "MRIE_PHASE3D_GATE_PLAN",
        "MRIE_PHASE3D_GATE_PLAN_SHA256",
        "MRIE_PHASE3D_GATE_CLAIM",
        "MRIE_PHASE3D_GATE_CLAIM_SHA256",
        "MRIE_PHASE3D_GATE_LAUNCH_SECRET",
    )
    gate_disclosure_keys = (
        "assurance_profile",
        "identity_assurance",
        "same_account_concurrent_mutation_assumption",
        "same_account_concurrent_mutation_protection",
        "filesystem_containment",
        "filesystem_access_evidence",
        "atomic_filesystem_capacity_enforcement",
        "outside_root_filesystem_effects",
        "network_egress_protection",
        "native_egress",
        "clean_environment_proof",
        "hermeticity",
        "accepted_data_access",
        "process_tree_containment",
    )
    assert gate_disclosure_keys == entry.REDUCED_ASSURANCE_DISCLOSURE_ORDERED_KEYS
    assert (
        "schema_version",
        "status",
        "stage",
        "ordinal",
        "authorized_root",
        "powershell7_identity",
        "gate_identity",
        "doctor_identity",
        "test_identity",
        "runtime_identity",
        "dependency_identity",
        "source_identity",
        "git_identity",
        "stage_probe_binding",
        "bytecode_cache_contract",
        "claim_consumption_contract",
        "canonical_argv",
        "canonical_environment",
        "canonical_cwd",
        "command_sha256",
        "selector_inventory",
        "deadline_contract",
        "capture_contract",
        "job_contract",
        "handle_contract",
        "network_contract",
        "protected_reference_contract",
        *gate_disclosure_keys,
    ) == entry.TRUSTED_SYNTHETIC_GATE_PLAN_KEYS
    assert (
        "schema_version",
        "status",
        "stage",
        "ordinal",
        "claim_nonce",
        "parent_pid",
        "plan_path",
        "plan_sha256",
        "command_sha256",
        "monotonic_deadline",
        "launch_secret_sha256",
        "environment_sha256",
        "plan_hmac_sha256",
        *gate_disclosure_keys,
    ) == entry.TRUSTED_SYNTHETIC_GATE_CLAIM_KEYS
    assert entry.TRUSTED_SYNTHETIC_GATE_STAGE_PROBE_BINDING_KEYS == (
        "kind",
        "target_root",
        "target_identity",
        "target_inventory",
        "working_directory",
        "dependency_site",
        "module_inventory",
        "origin_policy_sha256",
        "bootstrap_identity",
    )
    assert entry.TRUSTED_SYNTHETIC_GATE_PATH_IDENTITY_KEYS == ("path", "device", "inode")
    assert entry.TRUSTED_SYNTHETIC_GATE_TREE_INVENTORY_KEYS == (
        "file_count",
        "total_bytes",
        "sha256",
    )
    assert entry.TRUSTED_SYNTHETIC_GATE_MODULE_INVENTORY_KEYS == (
        "count",
        "ordered_values",
        "sha256",
    )
    assert entry.TRUSTED_SYNTHETIC_GATE_MODULE_ROW_KEYS == (
        "module",
        "path",
        "origin_kind",
    )
    assert entry.TRUSTED_SYNTHETIC_GATE_BOOTSTRAP_IDENTITY_KEYS == ("bytes", "sha256")
    assert entry.TRUSTED_SYNTHETIC_GATE_BYTECODE_CACHE_CONTRACT_KEYS == (
        "path",
        "device",
        "inode",
        "initial_entry_count",
        "required_final_entry_count",
        "policy",
    )
    assert entry.TRUSTED_SYNTHETIC_GATE_CLAIM_CONSUMPTION_CONTRACT_KEYS == (
        "path",
        "schema_version",
        "status",
        "creation",
        "flush",
        "collision",
    )
    assert entry.TRUSTED_SYNTHETIC_GATE_REFERENCE_KEYS == ("path", "bytes", "sha256")
    assert (
        "schema_version",
        "status",
        "stage",
        "plan_sha256",
        "claim_sha256",
        "command_sha256",
        "doctor_status",
        "test_status",
        "runtime_identity_sha256",
        "dependency_identity_sha256",
        "source_identity_sha256",
        "git_identity_sha256",
        "stage_probe_status",
        "stage_probe_binding_sha256",
        "stage_runtime_tree_sha256",
        "stage_probe_result_sha256",
        "claim_consumption",
        "network_status",
        "protected_reference_status",
        *gate_disclosure_keys,
    ) == entry.TRUSTED_SYNTHETIC_GATE_RESULT_KEYS
    assert entry.TRUSTED_SYNTHETIC_GATE_CLAIM_CONSUMPTION_KEYS == (
        "schema_version",
        "status",
        "stage",
        "ordinal",
        "claim_nonce",
        "parent_pid",
        "plan_sha256",
        "claim_sha256",
        "consumed_at_utc",
    )
    assert (
        "schema_version",
        "status",
        "stage",
        "ordinal",
        "plan",
        "claim",
        "canonical_cwd",
        "stage_probe_binding",
        "bytecode_cache_contract",
        "claim_consumption_contract",
        "command_sha256",
        "command_evidence_ordinal",
        "identity_bindings",
        "result",
        "job_membership",
        "process_tree_status",
        "capture_status",
        *gate_disclosure_keys,
    ) == entry.TRUSTED_SYNTHETIC_GATE_STAGE_SUMMARY_KEYS
    assert (
        "status",
        "final_decision",
        "ordered_stages",
        "same_command_sha256",
        "selector_inventory",
        *gate_disclosure_keys,
    ) == entry.TRUSTED_SYNTHETIC_GATE_AGGREGATE_KEYS
    expected_gate_disclosures = {
        "assurance_profile": "TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1",
        "identity_assurance": "NOT_SEALED__DRIFT_DETECTION_ONLY",
        "same_account_concurrent_mutation_assumption": "ABSENT_DURING_GOVERNED_RUN",
        "same_account_concurrent_mutation_protection": False,
        "filesystem_containment": "NOT_PROVIDED",
        "filesystem_access_evidence": "INCOMPLETE__APPLICATION_DECLARED_ONLY",
        "atomic_filesystem_capacity_enforcement": False,
        "outside_root_filesystem_effects": "NOT_VERIFIED",
        "network_egress_protection": False,
        "native_egress": "NOT_VERIFIED",
        "clean_environment_proof": False,
        "hermeticity": False,
        "accepted_data_access": "PROHIBITED",
        "process_tree_containment": "UNPROVABLE",
    }
    assert (
        entry._reduced_assurance_disclosures(process_tree_containment="UNPROVABLE")
        == expected_gate_disclosures
    )
    assert entry.TRUSTED_SYNTHETIC_GATE_PROTECTED_ROOTS == (
        "data",
        "private",
        "logs",
        "models",
        "reports",
    )
    assert entry.MAX_TRUSTED_SYNTHETIC_GATE_SECONDS == 900
    assert entry.MAX_CLEANUP_GRACE_SECONDS == 30
    assert entry.MAX_EVIDENCE_GRACE_SECONDS == 10
    assert entry.MAX_TRUSTED_SYNTHETIC_GATE_OUTER_SECONDS == 940
    assert entry.MAX_STREAM_BYTES == 16 * 1024 * 1024
    assert entry.MAX_TRUSTED_SYNTHETIC_GATE_RESULT_BYTES == 32_768
    for identity_name in (
        "PROJECT_STANDARD_POWERSHELL7_IDENTITY",
        "TRUSTED_SYNTHETIC_GATE_SCRIPT_IDENTITY",
        "TRUSTED_SYNTHETIC_GATE_DOCTOR_IDENTITY",
        "TRUSTED_SYNTHETIC_GATE_TEST_IDENTITY",
        "TRUSTED_SYNTHETIC_GATE_RUNTIME_IDENTITY",
        "TRUSTED_SYNTHETIC_GATE_DEPENDENCY_IDENTITY",
        "TRUSTED_SYNTHETIC_GATE_SOURCE_IDENTITY",
        "TRUSTED_SYNTHETIC_GATE_GIT_IDENTITY",
    ):
        assert getattr(entry, identity_name) is None
    assert entry.TRUSTED_SYNTHETIC_GATE_STAGE_PROBE_BOOTSTRAP_BYTE_COUNT == 13_909
    assert entry.TRUSTED_SYNTHETIC_GATE_STAGE_PROBE_BOOTSTRAP_SHA256 == (
        "E40292366DE7BC27357387FD7170D7F10C5D285C71E5F621C6A4051809347528"
    )
    assert entry.TRUSTED_SYNTHETIC_GATE_STAGE_PROBE_NATIVE_ORIGIN_POLICY_SHA256 == (
        "21B7D997AD5ED13BEE006F6DB6416D6EFF4B498560EEDBA021F20672CE8834C5"
    )
    gate_assurance_validator = check[
        check.index("function Assert-Phase3dTrustedSyntheticGateAssurance") : check.index(
            "$phase3dGateLaunchEnvironmentNames"
        )
    ]
    assert "foreach ($fieldName in $expectedTrustedSyntheticGateAssurance.Keys)" in (
        gate_assurance_validator
    )
    assert '"UNPROVABLE", "WINDOWS_JOB_OBJECT_ENFORCED"' in gate_assurance_validator
    gate_result_writer = check[
        check.index("function Write-Phase3dTrustedSyntheticGateResult") : check.index(
            "function Invoke-Phase3dTrustedSyntheticRuntimeGate"
        )
    ]
    assert 'schema_version = "mrie.phase3d_trusted_synthetic_gate_result.v3"' in (
        gate_result_writer
    )
    for disclosure_key in gate_disclosure_keys:
        assert f"{disclosure_key} =" in gate_result_writer
    gate_invocation = check[
        check.index("function Invoke-Phase3dTrustedSyntheticRuntimeGate") : check.index(
            "function Invoke-IrS1CapturedProcess"
        )
    ]
    assert '"mrie.phase3d_trusted_synthetic_gate_plan.v3"' in gate_invocation
    assert '"mrie.phase3d_trusted_synthetic_gate_claim.v2"' in gate_invocation
    assert gate_invocation.count("Assert-Phase3dTrustedSyntheticGateAssurance") == 2

    gate_body = source[
        source.index("def _run_trusted_synthetic_runtime_gate(") : source.index(
            "def _provision_rehearsal_runtime("
        )
    ]
    assert '"-NoLogo",' in gate_body
    assert '"-NoProfile",' in gate_body
    assert '"-NonInteractive",' in gate_body
    assert '"-File",' in gate_body
    assert "launch_secret = bytearray(secrets.token_bytes(LAUNCH_SECRET_BYTES))" in gate_body
    assert "launch_secret_text = launch_secret.hex().upper()" in gate_body
    assert "stage_target: Path" in gate_body
    assert "expected_inventory_sha256: str" in gate_body
    assert "_trusted_synthetic_gate_stage_probe_binding(" in gate_body
    assert 'f"{stem}-claim-consumption.json"' in gate_body
    assert 'f"{stem}-bytecode-cache"' in gate_body
    assert 'base_environment_copy["PYTHONPYCACHEPREFIX"] = str(bytecode_cache)' in gate_body
    assert '.isoformat(timespec="microseconds").replace("+00:00", "Z")' in gate_body
    assert "plan_payload = _trusted_gate_ordered_json_bytes(" in gate_body
    assert "claim_payload = _trusted_gate_ordered_json_bytes(" in gate_body
    assert '"work_seconds": MAX_TRUSTED_SYNTHETIC_GATE_SECONDS' in gate_body
    assert '"outer_timeout_seconds": MAX_TRUSTED_SYNTHETIC_GATE_OUTER_SECONDS' in gate_body
    assert (
        "monotonic_deadline - time.monotonic() < MAX_TRUSTED_SYNTHETIC_GATE_OUTER_SECONDS"
    ) in gate_body
    assert "timeout_seconds=MAX_TRUSTED_SYNTHETIC_GATE_OUTER_SECONDS" in gate_body
    assert "retain_stdout_bytes=MAX_TRUSTED_SYNTHETIC_GATE_RESULT_BYTES" in gate_body
    assert 'result.capture_status != "COMPLETE"' in gate_body
    assert 'not stdout_payload.endswith(b"\\n")' in gate_body
    assert 'stdout_payload.endswith(b"\\r\\n")' in gate_body
    assert 'b"\\n" in stdout_payload[:-1]' in gate_body
    assert 'observed_invocation.get("working_directory") != canonical_cwd' in gate_body
    assert "_load_exact_trusted_gate_claim_consumption(" in gate_body
    assert '"stage_probe_status": "VERIFIED_NONTERMINAL"' in gate_body
    assert '"stage_runtime_tree_sha256": expected_inventory_sha256' in gate_body
    assert (
        "tuple(observed_consumption_reference) != TRUSTED_SYNTHETIC_GATE_REFERENCE_KEYS"
        in gate_body
    )
    assert gate_body.count('for key in ("file_count", "directory_count", "total_bytes")') == 2
    assert "stage_target_inventory_after != stage_target_inventory_before" in gate_body
    assert '"canonical_cwd": canonical_cwd' in gate_body
    assert "tuple(summary) != TRUSTED_SYNTHETIC_GATE_STAGE_SUMMARY_KEYS" in gate_body
    assert (
        gate_body.count('_reduced_assurance_disclosures(process_tree_containment="UNPROVABLE")')
        == 3
    )
    assert 'process_tree_containment="WINDOWS_JOB_OBJECT_ENFORCED"' in gate_body
    assert "_validate_reduced_assurance_disclosures(" in gate_body
    assert gate_body.index("_require_no_protected_references(") < gate_body.index(
        "_run_tracked_job("
    )
    assert gate_body.count("_require_gate_runtime_lease_bound(") == 1

    provision_body = source[
        source.index("def _provision_rehearsal_runtime(") : source.index(
            "def _execute_reproduction_plan("
        )
    ]
    first_gate = provision_body.index('gate_stage="DISPOSABLE_SOURCE"')
    wheel_build = provision_body.index("_build_offline_project_wheel(")
    second_gate = provision_body.index('gate_stage="ACTIVATED_RUNTIME"')
    worker_return = provision_body.index("return (")
    assert first_gate < wheel_build < second_gate < worker_return
    assert 'environment["PSModulePath"] = str(runtime_temp)' in provision_body
    assert provision_body.count("_run_trusted_synthetic_runtime_gate(") == 2
    assert "_reduced_source_stage_target_inventory_sha256(" in provision_body
    assert 'stage_target=source / "src"' in provision_body
    assert "expected_inventory_sha256=source_stage_inventory_sha256" in provision_body
    assert "stage_target=worker_site" in provision_body
    assert "expected_inventory_sha256=site_sha" in provision_body
    assert (
        'gate_summaries[0]["identity_bindings"] != gate_summaries[1]["identity_bindings"]'
    ) in provision_body
    gate_summary_literal = '"trusted_synthetic_runtime_gate": trusted_synthetic_runtime_gate'
    assert provision_body.count(gate_summary_literal) == 1
    assert gate_summary_literal not in provision_body[worker_return:]
    assert "tuple(trusted_synthetic_runtime_gate)" in provision_body
    assert "TRUSTED_SYNTHETIC_GATE_AGGREGATE_KEYS" in provision_body
    assert 'process_tree_containment="WINDOWS_JOB_OBJECT_ENFORCED"' in provision_body

    gate_summary_validator = wrapper[
        wrapper.index("function Assert-MrieTrustedSyntheticRuntimeGateSummary") : wrapper.index(
            "function Assert-MrieSourceRuntimeArtifact"
        )
    ]
    assert "$expectedCommandOrdinals = @(9, 11)" in gate_summary_validator
    assert '$expectedStages = @("DISPOSABLE_SOURCE", "ACTIVATED_RUNTIME")' in (
        gate_summary_validator
    )
    assert '"GATE_VERIFIED_NONTERMINAL"' in gate_summary_validator
    assert '"mrie.phase3d_trusted_synthetic_gate_result.v3"' in gate_summary_validator
    assert "mrie.phase3d_trusted_synthetic_gate_result.v1" not in gate_summary_validator
    assert "mrie.phase3d_trusted_synthetic_gate_result.v2" not in gate_summary_validator
    assert gate_summary_validator.count("Assert-MrieReducedAssurance") == 3
    assert gate_summary_validator.count('"WINDOWS_JOB_OBJECT_ENFORCED"') == 2
    assert gate_summary_validator.count('"UNPROVABLE"') == 1
    assert '"canonical_cwd", "stage_probe_binding", "bytecode_cache_contract"' in (
        gate_summary_validator
    )
    assert '"claim_consumption_contract", "command_sha256"' in gate_summary_validator
    assert '"source_identity", "git_identity"' in gate_summary_validator
    assert '"kind", "target_root", "target_identity", "target_inventory"' in (
        gate_summary_validator
    )
    assert '"working_directory", "dependency_site", "module_inventory"' in (gate_summary_validator)
    assert '"origin_policy_sha256", "bootstrap_identity"' in gate_summary_validator
    assert '"scratch-environment\\source\\src"' in gate_summary_validator
    assert '"scratch-environment\\worker-site"' in gate_summary_validator
    assert "$workerMembers.Count -ne 19" in gate_summary_validator
    assert '"module", "path", "origin_kind"' in gate_summary_validator
    assert '"file_count", "total_bytes", "sha256"' in gate_summary_validator
    assert '"path", "device", "inode"' in gate_summary_validator
    assert "Test-MrieCanonicalEqual" in gate_summary_validator
    assert '"FRESH_EMPTY_ISOLATED_AND_REMAINS_EMPTY"' in gate_summary_validator
    assert '"CREATE_NEW_BEFORE_ANY_PYTHON_CHILD"' in gate_summary_validator
    assert '"FLUSH_TO_DISK_BEFORE_ANY_PYTHON_CHILD"' in gate_summary_validator
    assert '"REFUSE_BEFORE_ANY_PYTHON_CHILD"' in gate_summary_validator
    assert '"stage_probe_status"' in gate_summary_validator
    assert '"stage_probe_binding_sha256"' in gate_summary_validator
    assert '"stage_runtime_tree_sha256"' in gate_summary_validator
    assert '"stage_probe_result_sha256"' in gate_summary_validator
    assert '"claim_consumption"' in gate_summary_validator
    assert "ConvertTo-Json" in gate_summary_validator
    assert "$stageProbeBindingSha256" in gate_summary_validator
    assert '"PROHIBITED_AND_UNOBSERVED"' in gate_summary_validator
    assert '"REFUSED_BEFORE_PROCESS_CREATE"' in gate_summary_validator
    assert (
        '"private"'
        in source[
            source.index("TRUSTED_SYNTHETIC_GATE_PROTECTED_ROOTS") : source.index(
                "SYNTHETIC_FIXTURE_RECIPE"
            )
        ]
    )
    assert "if ($Records.Count -ne 12)" in wrapper
    assert "$gateRecordIndices = @(8, 10)" in wrapper


def test_wrapper_reduced_assurance_requires_exact_strings_and_complete_fallback() -> None:
    wrapper = POWERSHELL.read_text("utf-8")
    exact_string = wrapper[
        wrapper.index("function Test-MrieExactString") : wrapper.index(
            "function Assert-MrieExactKeys"
        )
    ]
    assert "$Value -is [string] -and" in exact_string
    assert "[string]::Equals(" in exact_string
    assert "[System.StringComparison]::Ordinal" in exact_string

    validator = wrapper[
        wrapper.index("function Assert-MrieReducedAssurance") : wrapper.index(
            "function Test-MrieCanonicalEqual"
        )
    ]
    normalized_validator = " ".join(validator.split())
    exact_string_expectations = {
        "assurance_profile": '"TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1"',
        "identity_assurance": '"NOT_SEALED__DRIFT_DETECTION_ONLY"',
        "same_account_concurrent_mutation_assumption": '"ABSENT_DURING_GOVERNED_RUN"',
        "filesystem_containment": '"NOT_PROVIDED"',
        "filesystem_access_evidence": '"INCOMPLETE__APPLICATION_DECLARED_ONLY"',
        "outside_root_filesystem_effects": '"NOT_VERIFIED"',
        "native_egress": '"NOT_VERIFIED"',
        "accepted_data_access": '"PROHIBITED"',
        "process_tree_containment": "$ProcessTreeContainment",
    }
    assert normalized_validator.count("Test-MrieExactString") == len(exact_string_expectations)
    for field, expected in exact_string_expectations.items():
        assert f"-Value $Mapping.{field} ` -Expected {expected})" in normalized_validator
        assert f"$Mapping.{field} -cne" not in validator

    fallback_start = wrapper.index("$missingTerminalFailure = [ordered]@{")
    fallback_end = wrapper.index(
        "    [Console]::Out.WriteLine(($missingTerminalFailure",
        fallback_start,
    )
    fallback = wrapper[fallback_start:fallback_end]
    fallback_assignments = {
        match.group("key"): match.group("value")
        for match in re.finditer(
            r"^        (?P<key>[a-z_]+) = (?P<value>[^\r\n]+)$",
            fallback,
            flags=re.MULTILINE,
        )
    }
    expected_fallback_disclosures = {
        "assurance_profile": "$trustedSyntheticAssuranceProfile",
        "identity_assurance": '"NOT_SEALED__DRIFT_DETECTION_ONLY"',
        "same_account_concurrent_mutation_assumption": '"ABSENT_DURING_GOVERNED_RUN"',
        "same_account_concurrent_mutation_protection": "$false",
        "filesystem_containment": '"NOT_PROVIDED"',
        "filesystem_access_evidence": '"INCOMPLETE__APPLICATION_DECLARED_ONLY"',
        "atomic_filesystem_capacity_enforcement": "$false",
        "outside_root_filesystem_effects": '"NOT_VERIFIED"',
        "network_egress_protection": "$false",
        "native_egress": '"NOT_VERIFIED"',
        "clean_environment_proof": "$false",
        "hermeticity": "$false",
        "accepted_data_access": '"PROHIBITED"',
        "process_tree_containment": '"UNPROVABLE"',
    }
    assert {
        key: fallback_assignments[key] for key in expected_fallback_disclosures
    } == expected_fallback_disclosures
    assert fallback_assignments["status"] == '"FAIL_CLOSED"'
    assert fallback_assignments["reason_code"] == '"WRAPPER_TERMINAL_MISSING"'


def test_wrapper_recovery_cleanup_never_overclaims_job_containment() -> None:
    wrapper = POWERSHELL.read_text("utf-8")
    assert "lastRecoveryProvesSafeRelease" not in wrapper
    assert wrapper.count("$lastOuterJobFinalEmpty = $true") == 1
    launch_armed = wrapper.index("$lastLegLaunchArmed = $true")
    launch_proof = wrapper.index("Assert-MrieOuterLaunchEvidence `", launch_armed)
    complete_outer_proof = wrapper.index("$lastOuterJobFinalEmpty = $true")
    assert launch_armed < launch_proof < complete_outer_proof

    durable_start = wrapper.index("elseif (-not $terminalCommittedInsideFinally) {")
    durable_end = wrapper.index(
        "    if (\n        $terminalCommittedInsideFinally -or",
        durable_start,
    )
    durable_failure = wrapper[durable_start:durable_end]
    assert durable_failure.count("$lastRecoveryProvesSafeCleanup") == 2
    assert "($lastOuterJobFinalEmpty -or $lastRecoveryProvesSafeCleanup)" in durable_failure
    assert "process_tree_containment = if ($lastOuterJobFinalEmpty) {" in durable_failure
    assert '"WINDOWS_JOB_OBJECT_ENFORCED"' in durable_failure
    assert '"UNPROVABLE"' in durable_failure

    fallback_start = wrapper.index("$wrapperFailure = [ordered]@{")
    fallback_end = wrapper.index(
        "if ([string]::IsNullOrEmpty($finalPublicTerminalText))",
        fallback_start,
    )
    fallback = wrapper[fallback_start:fallback_end]
    assert fallback.count("$lastRecoveryProvesSafeCleanup") == 2
    assert 'process_tree_containment = "UNPROVABLE"' in fallback
    promotion = fallback.index('$wrapperFailure["process_tree_containment"] = (')
    proof_guard = fallback.rfind("if ($lastOuterJobFinalEmpty) {", 0, promotion)
    assert proof_guard >= 0
    assert "$lastRecoveryProvesSafeCleanup" not in fallback[proof_guard:promotion]


def test_rule81_review_corrections_bind_wrapper_bootstraps_and_actual_cwd() -> None:
    check = (ROOT / "scripts/check.ps1").read_text(encoding="utf-8")
    wrapper = POWERSHELL.read_text(encoding="utf-8")

    cleanup_start = wrapper.index("function Read-MrieCleanupSnapshotArtifact")
    cleanup_signature_end = wrapper.index("\n    )\n", cleanup_start)
    cleanup_signature = wrapper[cleanup_start:cleanup_signature_end]
    for unrelated_name in (
        "$ReducedWorkerProjection",
        "$InstalledSiteSha256",
        "$DependencySite",
    ):
        assert unrelated_name not in cleanup_signature

    summary_start = wrapper.index("function Assert-MrieTrustedSyntheticRuntimeGateSummary")
    summary_signature_end = wrapper.index("\n    )\n", summary_start)
    summary_signature = wrapper[summary_start:summary_signature_end]
    for required_name in (
        "$Gate",
        "$RunRelativePath",
        "$ReducedWorkerProjection",
        "$InstalledSiteSha256",
        "$DependencySite",
        "$Context",
    ):
        assert summary_signature.count(required_name) == 1

    identity_helper = check[
        check.index("function Open-Phase3dDirectoryIdentityLease") : check.index(
            "function Assert-Phase3dEmptyDirectory"
        )
    ]
    for required_literal in (
        "System.Reflection.Emit.AssemblyBuilder",
        "DefinePInvokeMethod",
        "native CreateFileW export",
        '"CreateFile"',
        '"GetFileInformationByHandle"',
        '"GetHandleInformation"',
        "Microsoft.Win32.SafeHandles.SafeFileHandle",
        "$fileReadAttributes = [uint32]0x00000080",
        "$informationBytes = 52",
        "$informationBuffer = [IntPtr]::Zero",
        "$informationBuffer, 28",
        "$informationBuffer, 44",
        "$informationBuffer, 48",
        "$fileShareReadWrite = [uint32]0x00000003",
        "$openDirectoryWithoutFollowingReparse = [uint32]0x02200000",
        "[decimal]4294967296L",
        "$fileIndex -gt [decimal][long]::MaxValue",
        "$handle.Dispose()",
        "FreeHGlobal",
    ):
        assert required_literal in identity_helper
    assert "Add-Type" not in identity_helper
    assert "Start-Process" not in identity_helper
    assert "0x00000004" not in identity_helper
    assert identity_helper.count("0xFFFFFFFFL") == 4
    assert identity_helper.index("$nativeType::GetHandleInformation") < identity_helper.index(
        "GetFileInformationByHandle($handle, $informationBuffer)"
    )
    assert identity_helper.index("try {") < identity_helper.index("AllocHGlobal")
    catch_start = identity_helper.index("catch {")
    assert catch_start < identity_helper.index("$handle.Dispose()", catch_start)
    assert identity_helper.index("finally {") < identity_helper.index("FreeHGlobal")

    gate_body = check[
        check.index("function Invoke-Phase3dTrustedSyntheticRuntimeGate") : check.index(
            "function Invoke-IrS1CapturedProcess"
        )
    ]
    cwd_open = gate_body.index("Open-Phase3dDirectoryIdentityLease")
    cwd_compare = gate_body.index("$currentDirectoryLease.Device")
    claim_consumption = gate_body.index("New-Phase3dGateClaimConsumption")
    first_child = gate_body.index("Invoke-Phase3dTrustedSyntheticChild")
    assert cwd_open < cwd_compare < claim_consumption < first_child
    assert "$actualCurrentDirectory -cne $AuthorizedRoot" in gate_body
    assert "$currentDirectoryLease.Path -cne [string]$plan.canonical_cwd.path" in gate_body
    assert "$currentDirectoryLease.Inode -ne [long]$plan.canonical_cwd.inode" in gate_body
    assert "$currentDirectoryLease.Handle.Dispose()" in gate_body
    assert gate_body.index("$currentDirectoryLease.Handle.Dispose()") > gate_body.index(
        'Write-Phase3dTrustedSyntheticGateResult `\n            -Status "GATE_VERIFIED_NONTERMINAL"'
    )

    bootstrap_identity = gate_body.index(
        '"Trusted-synthetic gate child bootstrap identity is invalid."'
    )
    bootstrap_filter = gate_body.index("$isFrozenCodeBootstrap")
    null_refusal = gate_body.index(
        'throw "Trusted-synthetic gate child argument contains a null character."'
    )
    protected_refusal = gate_body.index("Assert-Phase3dNoProtectedReference `", bootstrap_filter)
    assert bootstrap_identity < bootstrap_filter
    assert null_refusal < bootstrap_filter < protected_refusal < claim_consumption
    assert '$argumentVector[$argumentIndex - 1] -ceq "-c"' in gate_body
    assert "if (-not $isFrozenCodeBootstrap)" in gate_body
    assert (
        "$doctorArgumentVector + $pytestArgumentVector + $stageProbeArgumentVector" not in gate_body
    )


def test_rule81_gate_v3_binds_exact_stage_targets_and_frozen_module_origins() -> None:
    entry = load_entry()
    module_inventory = entry._trusted_synthetic_gate_module_inventory(stage="TEST")
    rows = module_inventory["ordered_values"]
    assert module_inventory["count"] == len(entry.REDUCED_WORKER_MODULE_MEMBERS) == 19
    assert isinstance(rows, list)
    assert [row["path"] for row in rows] == sorted(entry.REDUCED_WORKER_MODULE_MEMBERS)
    assert all(tuple(row) == ("module", "path", "origin_kind") for row in rows)
    assert all(row["origin_kind"] in {"PACKAGE_INIT", "SOURCE_MODULE"} for row in rows)
    assert (
        module_inventory["sha256"]
        == hashlib.sha256(
            json.dumps(
                rows,
                allow_nan=False,
                ensure_ascii=False,
                separators=(",", ":"),
                sort_keys=True,
            ).encode("utf-8")
        )
        .hexdigest()
        .upper()
    )

    materialized = [
        {
            "path": f"src/{relative}",
            "bytes": index + 1,
            "sha256": f"{index + 1:064X}",
            "source_bytes": index + 2,
            "source_sha256": f"{index + 2:064X}",
        }
        for index, relative in enumerate(sorted(entry.REDUCED_WORKER_MODULE_MEMBERS))
    ]
    materialized.append(
        {
            "path": "pyproject.toml",
            "bytes": 1,
            "sha256": "F" * 64,
            "source_bytes": 0,
            "source_sha256": "SYNTHETIC_REDUCED_BUILD_METADATA",
        }
    )
    expected_members = [
        {
            "path": row["path"].removeprefix("src/"),
            "bytes": row["bytes"],
            "sha256": row["sha256"],
        }
        for row in materialized
        if row["path"].startswith("src/")
    ]
    expected_sha256 = (
        hashlib.sha256(
            json.dumps(
                expected_members,
                allow_nan=False,
                ensure_ascii=False,
                separators=(",", ":"),
                sort_keys=True,
            ).encode("utf-8")
        )
        .hexdigest()
        .upper()
    )
    projection = {"materialized_members": materialized}
    assert (
        entry._reduced_source_stage_target_inventory_sha256(projection, stage="TEST")
        == expected_sha256
    )
    with pytest.raises(entry.ReproductionError) as missing:
        entry._reduced_source_stage_target_inventory_sha256(
            {"materialized_members": materialized[:-2] + materialized[-1:]},
            stage="TEST",
        )
    assert missing.value.code == "TRUSTED_SYNTHETIC_GATE_SOURCE_PROJECTION_INVALID"

    source = SCRIPT.read_text("utf-8")
    binding_body = source[
        source.index("def _trusted_synthetic_gate_stage_probe_binding(") : source.index(
            "def _trusted_synthetic_gate_identities("
        )
    ]
    assert 'PurePosixPath("source/src")' in binding_body
    assert 'PurePosixPath("worker-site")' in binding_body
    assert "absolute_target != Path(os.path.abspath(expected_target))" in binding_body
    assert 'target_inventory.get("sha256") != expected_inventory_sha256' in binding_body
    assert '"target_identity": dict(target_mapping)' in binding_body
    assert '"working_directory": dict(target_mapping)' in binding_body
    assert '"dependency_site": {' in binding_body
    assert '"origin_policy_sha256": origin_policy_sha256' in binding_body
    assert '"bootstrap_identity": {' in binding_body


def test_rule81_gate_v3_is_ordered_one_shot_bounded_and_cache_clean() -> None:
    entry = load_entry()
    ordered = {"z": 1, "a": 2}
    assert (
        entry._trusted_gate_ordered_json_bytes(
            ordered,
            maximum=128,
            stage="TEST",
        )
        == b'{"z":1,"a":2}'
    )

    consumption = {
        "schema_version": entry.TRUSTED_SYNTHETIC_GATE_CLAIM_CONSUMPTION_SCHEMA_VERSION,
        "status": "GATE_CLAIM_CONSUMED_NONTERMINAL",
        "stage": "DISPOSABLE_SOURCE",
        "ordinal": 1,
        "claim_nonce": "a" * 64,
        "parent_pid": 1,
        "plan_sha256": "A" * 64,
        "claim_sha256": "B" * 64,
        "consumed_at_utc": "2026-10-25T13:00:00.000000Z",
    }
    payload = entry._trusted_gate_ordered_json_bytes(
        consumption,
        maximum=entry.MAX_TRUSTED_SYNTHETIC_GATE_CLAIM_BYTES,
        stage="TEST",
    )
    assert entry._load_exact_trusted_gate_claim_consumption(payload, stage="TEST") == consumption
    reordered = {key: consumption[key] for key in reversed(tuple(consumption))}
    with pytest.raises(entry.ReproductionError) as wrong_order:
        entry._load_exact_trusted_gate_claim_consumption(
            entry._trusted_gate_ordered_json_bytes(
                reordered,
                maximum=entry.MAX_TRUSTED_SYNTHETIC_GATE_CLAIM_BYTES,
                stage="TEST",
            ),
            stage="TEST",
        )
    assert wrong_order.value.code == "TRUSTED_SYNTHETIC_GATE_CLAIM_CONSUMPTION_INVALID"

    source = SCRIPT.read_text("utf-8")
    gate_body = source[
        source.index("def _run_trusted_synthetic_runtime_gate(") : source.index(
            "def _provision_rehearsal_runtime("
        )
    ]
    cache_create = gate_body.index("bytecode_cache, bytecode_cache_identity")
    plan_publish = gate_body.index("_write_new(gate_plan_path")
    launch = gate_body.index("_run_tracked_job(")
    consumption_readback = gate_body.index("_load_exact_trusted_gate_claim_consumption(")
    cache_readback = gate_body.index("bytecode_cache_after = _streaming_tree_inventory(")
    assert cache_create < plan_publish < launch < consumption_readback < cache_readback
    assert gate_body.count("TRUSTED_SYNTHETIC_GATE_DEADLINE_RESERVE_INSUFFICIENT") == 2
    assert "stage_monotonic_deadline = time.monotonic() + MAX_TRUSTED_SYNTHETIC_GATE_SECONDS" in (
        gate_body
    )
    assert '"monotonic_deadline": stage_monotonic_deadline' in gate_body
    assert "timeout_seconds=MAX_TRUSTED_SYNTHETIC_GATE_OUTER_SECONDS" in gate_body
    assert 'observed_invocation.get("working_directory") != canonical_cwd' in gate_body
    assert '"device": cwd_identity.device' in gate_body
    assert '"inode": cwd_identity.inode' in gate_body
    assert "stage_target_inventory_after != stage_target_inventory_before" in gate_body
    assert 'f"{stem}-claim-consumption.json"' in gate_body
    assert "os.path.lexists(gate_claim_consumption_path)" in gate_body
    assert (
        "tuple(observed_consumption_reference) != TRUSTED_SYNTHETIC_GATE_REFERENCE_KEYS"
        in gate_body
    )
    assert "bytecode_cache_after[key] != 0" in gate_body
