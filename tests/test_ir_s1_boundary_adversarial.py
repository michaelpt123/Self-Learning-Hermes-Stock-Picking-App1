"""End-to-end adversarial proof for the offline-only IR-S1 boundary tool."""

from __future__ import annotations

import ctypes
import hashlib
import json
import os
import re
import stat
import subprocess
import time
import unicodedata
from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
COORDINATOR = ROOT / "scripts/invoke_ir_r1_offline_verification.ps1"
BROKER = ROOT / "scripts/ir_r1_no_egress_broker.ps1"
BOUNDARY_BASE = ROOT / "reports/ir-s1-boundary"
WINDOWS_ROOT = Path(os.environ["SYSTEMROOT"])
POWERSHELL = WINDOWS_ROOT / "System32/WindowsPowerShell/v1.0/powershell.exe"
COMMAND = WINDOWS_ROOT / "System32/cmd.exe"

GOVERNING_IDENTITY_PATHS = (
    ("ADR_0012", ROOT / "docs/adr/0012-ir-r1-offline-windows-egress-boundary.md", "PROJECT_ROOT"),
    ("ADVERSARIAL_TEST", Path(__file__).resolve(), "PROJECT_ROOT"),
    ("BASE_CONFIGURATION", ROOT / "config/base.yaml", "PROJECT_ROOT"),
    ("BROKER", BROKER, "PROJECT_ROOT"),
    ("COORDINATOR", COORDINATOR, "PROJECT_ROOT"),
    ("CURRENT_PHASE", ROOT / "docs/CURRENT_PHASE.md", "PROJECT_ROOT"),
    ("DEPENDENCY_LOCK", ROOT / "requirements.lock", "PROJECT_ROOT"),
    ("DOCTOR", ROOT / "src/mrie/doctor.py", "PROJECT_ROOT"),
    ("GATE", ROOT / "scripts/check.ps1", "PROJECT_ROOT"),
    ("LAUNCHER_CONTROLLER", ROOT / "scripts/ir_r1_controller.ps1", "PROJECT_ROOT"),
    ("LAUNCHER_PYTHON", ROOT / "scripts/ir_r1_run.py", "PROJECT_ROOT"),
    ("OPERATING_MODEL", ROOT / "docs/OPERATING_MODEL.md", "PROJECT_ROOT"),
    ("PROJECT_CONFIGURATION", ROOT / "pyproject.toml", "PROJECT_ROOT"),
    ("PROJECT_PYTHON_RUNTIME", ROOT / ".venv/Scripts/python.exe", "PROJECT_ROOT"),
    (
        "RUNTIME_TRUST_BOUNDARY",
        ROOT / "docs/sources/IR_R1_RUNTIME_TRUST_BOUNDARY.md",
        "PROJECT_ROOT",
    ),
    ("SECURITY_GATE", ROOT / "scripts/security_check.ps1", "PROJECT_ROOT"),
    ("SOURCE_CONFIGURATION", ROOT / "config/sources/yfinance.v1.yaml", "PROJECT_ROOT"),
    (
        "SOURCE_MAPPING_DOCUMENT",
        ROOT / "docs/sources/YFINANCE_SOURCE_MAPPING_V1.md",
        "PROJECT_ROOT",
    ),
    ("SYNTHETIC_GATE_TEST", ROOT / "tests/test_ir_s1_synthetic_gate.py", "PROJECT_ROOT"),
    ("TEST_CLI", ROOT / "tests/test_cli.py", "PROJECT_ROOT"),
    ("TEST_DOCTOR", ROOT / "tests/test_doctor.py", "PROJECT_ROOT"),
    ("WINDOWS_POWERSHELL_RUNTIME", POWERSHELL, "WINDOWS_ROOT"),
)

SCENARIOS = (
    "success",
    "mutate_then_throw",
    "rule_drift",
    "filter_drift",
    "service_drift",
    "profile_drift",
    "command_timeout",
    "hung_ordinary_command",
    "deadline_cadence_collision",
    "fast_schedule_capacity_boundary",
    "completion_handoff_deadline_crossing",
    "deadline_revalidation_crossing",
    "delayed_permit_consumption",
    "deadline_permit_binding_mismatch",
    "batch_flush_deadline_crossing",
    "next_deadline_transition_pause",
    "posttermination_observation_failure",
    "stale_lease",
    "replayed_lease",
    "stale_state",
    "child_before_start",
    "cleanup_while_active",
    "fingerprint_mismatch",
    "skipped_revalidation",
    "duplicate_revalidation",
    "final_boundary_expiry",
    "continuous_rule_drift",
    "continuous_filter_drift",
    "continuous_service_drift",
    "continuous_profile_drift",
    "monitor_overrun",
    "policy_shape_tamper",
)

COMMAND_MAXIMUM_DURATION_MILLISECONDS = 10_000
FIRST_COMMAND_READINESS_TIMEOUT_MILLISECONDS = 8_000
JOB_RECONCILIATION_TIMEOUT_MILLISECONDS = 5_000
COMMAND_DESCRIPTOR_SCHEMA = "mrie.ir_s1_command_descriptor.v1"
DEADLINE_TRANSITION_PERMIT_SCHEMA = "mrie.ir_s1_deadline_transition_permit.v2"
CHILD_IDENTITY_SCHEME = "PID_AND_PROCESS_CREATION_FILETIME_UTC"
SHORT_FIXTURE_DEADLINE_MILLISECONDS = 2_500
TRANSITION_FIXTURE_DEADLINE_MILLISECONDS = 9_000
BATCH_FLUSH_FIXTURE_DEADLINE_MILLISECONDS = 6_000
TIMEOUT_SCENARIO_REGISTRY = (
    "batch_flush_deadline_crossing",
    "command_timeout",
    "completion_handoff_deadline_crossing",
    "deadline_cadence_collision",
    "deadline_revalidation_crossing",
    "delayed_permit_consumption",
    "hung_ordinary_command",
    "next_deadline_transition_pause",
    "posttermination_observation_failure",
)
TIMEOUT_SCENARIO_REGISTRY_SHA256 = (
    "28D90DA8ED9D46B5F7C371859877D7332430166B9432732927480D327334D052"
)
TIMEOUT_SCENARIOS = frozenset(TIMEOUT_SCENARIO_REGISTRY)
SHORT_FIXTURE_DEADLINE_SCENARIO_REGISTRY = (
    "batch_flush_deadline_crossing",
    "command_timeout",
    "deadline_cadence_collision",
    "posttermination_observation_failure",
)
SHORT_FIXTURE_DEADLINE_SCENARIO_REGISTRY_SHA256 = (
    "3FE47A16E98B80D71BA6C411E9E047ED0FD9FC83281AC41C87282548492AB9CB"
)
SHORT_FIXTURE_DEADLINE_SCENARIOS = frozenset(SHORT_FIXTURE_DEADLINE_SCENARIO_REGISTRY)
TRANSITION_FIXTURE_DEADLINE_SCENARIO_REGISTRY = (
    "completion_handoff_deadline_crossing",
    "deadline_revalidation_crossing",
    "delayed_permit_consumption",
    "next_deadline_transition_pause",
)
TRANSITION_FIXTURE_DEADLINE_SCENARIO_REGISTRY_SHA256 = (
    "268B5A944654103A3FFCA3D9BCA466C55F79828A8E2B6F4D71665933F9C6EC55"
)
TRANSITION_FIXTURE_DEADLINE_SCENARIOS = frozenset(TRANSITION_FIXTURE_DEADLINE_SCENARIO_REGISTRY)
CAPACITY_MAXIMUM_COMMANDS = 2
CAPACITY_MAXIMUM_SAMPLES_PER_COMMAND = 20
CAPACITY_MAXIMUM_SAMPLES_TOTAL = 40
CAPACITY_SAMPLES_PER_BATCH = 20
CAPACITY_FIXTURE_SAMPLES_PER_BATCH = 19
CAPACITY_MAXIMUM_BATCHES_PER_COMMAND = 2
CAPACITY_MAXIMUM_BATCHES_TOTAL = 4
CAPACITY_FIXED_PREINVENTORY_RECORDS = 49
CAPACITY_MAXIMUM_INVENTORY_MEMBERS = 53
CAPACITY_MAXIMUM_FINAL_JSON_RECORDS = 56
CAPACITY_HARD_ROOT_ENTRY_CAP = 60
CAPACITY_HARD_EVIDENCE_BYTE_CEILING = 8_388_608
CAPACITY_CALCULATED_EVIDENCE_BYTES = 3_705_017
CAPACITY_CALCULATED_BROKER_RETAINED_IDENTITY_MAX = 81
CAPACITY_FIXTURE_BROKER_RETAINED_IDENTITY_PEAK = 66
CAPACITY_FIXTURE_COORDINATOR_RETAINED_IDENTITY_PEAK = 56
CAPACITY_FIXTURE_AGGREGATE_HANDLE_PEAK_WITH_AUXILIARY = 154
CAPACITY_FIXTURE_INVENTORY_MEMBERS = 38
CAPACITY_FIXTURE_FINAL_JSON_RECORDS = 41
CAPACITY_FIXTURE_FINAL_PHASE_BYTE_BOUND = 2_556_750
CAPACITY_MAXIMUM_STATE_ROOT_CHARACTERS = 184
CAPACITY_MAXIMUM_DERIVED_PATH_CHARACTERS = 228
CAPACITY_HARD_PATH_CHARACTERS = 240

IMMEDIATE_DRIFT_SCENARIOS = {
    "rule_drift": "RULES",
    "filter_drift": "FILTERS",
    "service_drift": "SERVICES",
    "profile_drift": "PROFILES",
}

CONTINUOUS_DRIFT_SCENARIOS = {
    "continuous_rule_drift": "RULES",
    "continuous_filter_drift": "FILTERS",
    "continuous_service_drift": "SERVICES",
    "continuous_profile_drift": "PROFILES",
}

DRIFT_HASH_MISMATCHES = {
    "RULES": {"backend", "rule_filter_fingerprint", "rules"},
    "FILTERS": {"backend", "filters", "rule_filter_fingerprint"},
    "SERVICES": {"backend", "service_profile_fingerprint", "services"},
    "PROFILES": {"backend", "profiles", "service_profile_fingerprint"},
}

LEASE_REJECTION_REASONS = {
    "fingerprint_mismatch": "FINGERPRINT_MISMATCH",
    "skipped_revalidation": "REVALIDATION_SEQUENCE_INVALID",
    "duplicate_revalidation": "REVALIDATION_SEQUENCE_INVALID",
    "final_boundary_expiry": "STALE_BEFORE_RESUME",
}

LEASE_TERMINAL_REASONS = {
    "fingerprint_mismatch": "FINGERPRINT_MISMATCH_REJECTED",
    "skipped_revalidation": "SKIPPED_REVALIDATION_REJECTED",
    "duplicate_revalidation": "DUPLICATE_REVALIDATION_REJECTED",
    "final_boundary_expiry": "FINAL_BOUNDARY_EXPIRY_REJECTED",
}

LEASE_REJECTION_ORDINALS = {
    "fingerprint_mismatch": 1,
    "skipped_revalidation": 1,
    "duplicate_revalidation": 2,
    "final_boundary_expiry": 1,
}

BOUNDED_FAILURE_SCENARIOS = (
    "authorization_file_mismatch",
    "identity_manifest_mismatch",
    "consumed_record_mismatch",
    "mutable_backend_replacement",
    "unexpected_evidence_artifact",
    "command_descriptor_mutation",
    "child_identity_replay",
    "job_reconciliation_nonconvergence",
)

BOUNDED_FAILURE_DETAILS = {
    "authorization_file_mismatch": "AUTHORIZATION_FILE_MISMATCH",
    "identity_manifest_mismatch": "GOVERNING_IDENTITY_MISMATCH",
    "consumed_record_mismatch": "CONSUMED_RECORD_MISMATCH",
    "mutable_backend_replacement": "MUTABLE_BACKEND_IDENTITY_MISMATCH",
    "unexpected_evidence_artifact": "UNEXPECTED_EVIDENCE_ARTIFACT",
    "command_descriptor_mutation": "BOUNDED_BROKER_FAILURE",
    "child_identity_replay": "BOUNDED_BROKER_FAILURE",
    "job_reconciliation_nonconvergence": "JOB_RECONCILIATION_NONCONVERGENCE",
}

BROKER_FAILURE_DIAGNOSTIC_KEYS = {
    "exception_hresult",
    "exception_message_prefix",
    "exception_message_scalar_repaired",
    "exception_message_sha256",
    "exception_message_truncated",
    "exception_type",
    "schema",
    "stage",
}

BROKER_FAILURE_DIAGNOSTIC_STAGES = frozenset(
    {
        "VALIDATE_AUTHORIZATION_RECORD",
        "VALIDATE_GOVERNING_IDENTITY_RECORD",
        "ORCHESTRATE_REHEARSAL",
        "CONTINUOUS_CHILD_MONITORING",
        "COMMAND_COMPLETION_HANDOFF",
        "TERMINATE_AND_CLEANUP",
        "PUBLISH_INVENTORY",
        "PUBLISH_TERMINAL",
    }
)

BOUNDED_FAILURE_DIAGNOSTIC_STAGES = {
    "authorization_file_mismatch": "VALIDATE_AUTHORIZATION_RECORD",
    "identity_manifest_mismatch": "VALIDATE_GOVERNING_IDENTITY_RECORD",
    "consumed_record_mismatch": "ORCHESTRATE_REHEARSAL",
    "mutable_backend_replacement": "ORCHESTRATE_REHEARSAL",
    "unexpected_evidence_artifact": "PUBLISH_INVENTORY",
    "command_descriptor_mutation": "ORCHESTRATE_REHEARSAL",
    "child_identity_replay": "ORCHESTRATE_REHEARSAL",
    "job_reconciliation_nonconvergence": "TERMINATE_AND_CLEANUP",
}

BOUNDED_FAILURE_ORIGINAL_MESSAGES = {
    "authorization_file_mismatch": (
        "The retained authorization record does not match the request."
    ),
    "identity_manifest_mismatch": (
        "The retained candidate identity record is not the canonical authorized manifest."
    ),
    "consumed_record_mismatch": ("The coordinator did not consume the exact start lease."),
    "mutable_backend_replacement": ("The retained fake-backend identity was replaced."),
    "unexpected_evidence_artifact": (
        "An evidence artifact does not match exactly one frozen filename contract."
    ),
    "command_descriptor_mutation": (
        "The command descriptor or suspended-child binding is invalid."
    ),
    "child_identity_replay": (
        "The retained child process identity is stale, replayed, or substituted."
    ),
    "job_reconciliation_nonconvergence": (
        "The terminate-first Job Object reconciliation did not converge within exactly 5000ms."
    ),
}

BROKER_FAILURE_DIAGNOSTIC_MAXIMUM_BYTES = 4_095
BROKER_FAILURE_STDERR_MAXIMUM_BYTES = 4_096

PARENT_DEATH_CASES = (
    (
        "parent_death_before_barrier",
        "broker-started.json",
        "COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED",
    ),
    (
        "parent_death_after_barrier",
        "barrier-ready.json",
        "COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED",
    ),
    (
        "parent_death_after_lease",
        "start-lease-0001.json",
        "COORDINATOR_LOSS_AFTER_LEASE_CONTAINED",
    ),
    (
        "parent_death",
        "child-running-0001.json",
        "COORDINATOR_LOSS_CONTAINED",
    ),
)

AUTHORIZATION_BINDING_KEYS = {
    "authorization_envelope_sha256",
    "authorization_id",
    "authorization_payload_sha256",
}

AUTHORIZATION_BOUND_RECORD_PATTERNS = (
    "barrier-ready.json",
    "broker-cleanup-ready.json",
    "broker-started.json",
    "candidate-identities.json",
    "cleanup-refused-active-job.json",
    "drift-injection-*.json",
    "evidence-inventory.json",
    "failure.json",
    "fake-policy-cleanup.json",
    "lease-consumed-*.json",
    "mutate-then-throw-observed.json",
    "monitor-overrun-observed-*.json",
    "mutation-intent.json",
    "prestart-revalidation-*.json",
    "policy-tamper-observed.json",
    "process-temp-cleanup.json",
    "rehearsal-output-manifest.json",
    "rule-disposition-ipv4.json",
    "rule-disposition-ipv6.json",
    "rule-final-success-ipv4.json",
    "rule-final-success-ipv6.json",
    "start-lease-*.json",
    "synthetic-cleanup.json",
    "terminal.json",
    "uncontracted-safe-name.json",
)

RECORD_CONTRACT_SPECIFICATIONS = (
    (
        "authorization.json",
        "mrie.ir_s1_host_boundary_authorization.v1",
        "COORDINATOR",
        "CREATE_ONCE_BEFORE_BROKER",
    ),
    (
        "barrier-ready.json",
        "mrie.ir_s1_fake_barrier_ready.v1",
        "BROKER",
        "CREATE_ONCE_AFTER_FAKE_POLICY_VALIDATION",
    ),
    (
        "broker-cleanup-ready.json",
        "mrie.ir_s1_broker_cleanup_ready.v3",
        "BROKER",
        "CREATE_ONCE_AFTER_ZERO_PROCESS_FAKE_CLEANUP",
    ),
    (
        "broker-started.json",
        "mrie.ir_s1_broker_started.v1",
        "BROKER",
        "CREATE_ONCE_AFTER_REQUEST_VALIDATION",
    ),
    (
        "candidate-identities.json",
        "mrie.ir_s1_candidate_identities.v2",
        "COORDINATOR",
        "CREATE_ONCE_BEFORE_BROKER",
    ),
    (
        "child-ready-{ordinal4}.json",
        "mrie.ir_s1_suspended_child.v2",
        "COORDINATOR",
        "CREATE_ONCE_AFTER_SUSPENDED_ASSIGNMENT",
    ),
    (
        "child-running-{ordinal4}.json",
        "mrie.ir_s1_child_running.v2",
        "COORDINATOR",
        "CREATE_ONCE_AFTER_LEASE_CONSUMPTION",
    ),
    (
        "cleanup-refused-active-job.json",
        "mrie.ir_s1_cleanup_refusal.v1",
        "BROKER",
        "CREATE_ONCE_ON_ACTIVE_CLEANUP_REFUSAL",
    ),
    (
        "command-complete-{ordinal4}.json",
        "mrie.ir_s1_command_complete.v3",
        "COORDINATOR",
        "CREATE_ONCE_BEFORE_BOUND_DEADLINE_AFTER_COMMAND_EXIT",
    ),
    (
        "command-deadline-{ordinal4}.json",
        "mrie.ir_s1_command_deadline.v5",
        "BROKER",
        "CREATE_ONCE_AFTER_RETAINED_CHILD_READINESS_BINDING",
    ),
    (
        "command-output-{ordinal4}.json",
        "mrie.ir_s1_bounded_command_output.v3",
        "COORDINATOR",
        "CREATE_ONCE_BEFORE_BOUND_DEADLINE_AFTER_COMMAND_EXIT",
    ),
    (
        "command-timeout-observed-{ordinal4}.json",
        "mrie.ir_s1_command_timeout_observed.v5",
        "BROKER",
        "CREATE_ONCE_AFTER_TERMINATE_FIRST_BOUNDED_RECONCILIATION",
    ),
    (
        "continuous-revalidation-batch-{batch4}.json",
        "mrie.ir_s1_continuous_revalidation_batch.v2",
        "BROKER",
        "CREATE_ONCE_FOR_GOVERNED_PREDEADLINE_SAMPLE_BATCH_IN_GLOBAL_HASH_CHAIN",
    ),
    (
        "drift-injection-{ordinal4}.json",
        "mrie.ir_s1_drift_injection.v1",
        "BROKER",
        "CREATE_ONCE_BEFORE_SYNTHETIC_DRIFT_INJECTION",
    ),
    (
        "evidence-inventory.json",
        "mrie.ir_s1_evidence_inventory.v3",
        "BROKER",
        "CREATE_ONCE_AFTER_CLEANUP",
    ),
    (
        "failure.json",
        "mrie.ir_s1_boundary_tool_failure.v3",
        "BROKER",
        "CREATE_ONCE_ON_BOUNDED_FAILURE",
    ),
    (
        "fake-policy-backend.json",
        "mrie.ir_s1_project_local_fake_policy.v2",
        "BROKER",
        "EXACT_REPLACEMENT_FAKE_POLICY_TRANSITION",
    ),
    (
        "fake-policy-cleanup.json",
        "mrie.ir_s1_fake_policy_cleanup.v4",
        "BROKER",
        "CREATE_ONCE_AFTER_ZERO_PROCESS_RECONCILIATION",
    ),
    (
        "lease-consumed-{ordinal4}.json",
        "mrie.ir_s1_start_lease_consumed.v2",
        "COORDINATOR",
        "CREATE_ONCE_IMMEDIATELY_BEFORE_RESUME",
    ),
    (
        "lease-rejected-{ordinal4}.json",
        "mrie.ir_s1_start_lease_rejection.v1",
        "COORDINATOR",
        "CREATE_ONCE_ON_INVALID_LEASE",
    ),
    (
        "mutate-then-throw-observed.json",
        "mrie.ir_s1_mutate_then_throw_observed.v1",
        "BROKER",
        "CREATE_ONCE_AFTER_EXPECTED_FAKE_THROW",
    ),
    (
        "mutation-intent.json",
        "mrie.ir_s1_fake_mutation_intent.v3",
        "BROKER",
        "CREATE_ONCE_BEFORE_FIRST_FAKE_MUTATION",
    ),
    (
        "monitor-overrun-observed-{ordinal4}.json",
        "mrie.ir_s1_monitor_overrun.v6",
        "BROKER",
        "CREATE_ONCE_BEFORE_COMMAND_DEADLINE_ON_FIRST_MISSED_MONOTONIC_CADENCE",
    ),
    (
        "policy-tamper-observed.json",
        "mrie.ir_s1_fake_policy_tamper_proof.v1",
        "BROKER",
        "CREATE_ONCE_AFTER_ALL_IN_MEMORY_TAMPERS_REJECTED",
    ),
    (
        "prestart-revalidation-{ordinal4}.json",
        "mrie.ir_s1_fake_prestart_revalidation.v1",
        "BROKER",
        "CREATE_ONCE_IMMEDIATELY_BEFORE_START_LEASE",
    ),
    (
        "process-temp-cleanup.json",
        "mrie.ir_s1_process_temp_cleanup.v1",
        "COORDINATOR_OR_BROKER",
        "CREATE_ONCE_AFTER_ZERO_PROCESS_CLEANUP",
    ),
    (
        "record-contracts.json",
        "mrie.ir_s1_record_contract_manifest.v3",
        "COORDINATOR",
        "CREATE_ONCE_BEFORE_AUTHORIZATION",
    ),
    (
        "rehearsal-output-manifest.json",
        "mrie.ir_s1_rehearsal_output_manifest.v3",
        "COORDINATOR",
        "CREATE_ONCE_AFTER_TERMINAL_BEFORE_STDOUT",
    ),
    (
        "request.json",
        "mrie.ir_s1_boundary_tool_request.v1",
        "COORDINATOR",
        "CREATE_ONCE_BEFORE_BROKER",
    ),
    (
        "rule-disposition-ipv4.json",
        "mrie.ir_s1_fake_rule_disposition.v3",
        "BROKER",
        "CREATE_ONCE_BEFORE_FAKE_IPV4_MUTATION",
    ),
    (
        "rule-disposition-ipv6.json",
        "mrie.ir_s1_fake_rule_disposition.v3",
        "BROKER",
        "CREATE_ONCE_BEFORE_FAKE_IPV6_MUTATION",
    ),
    (
        "rule-final-success-ipv4.json",
        "mrie.ir_s1_fake_rule_final_success.v1",
        "BROKER",
        "CREATE_ONCE_AFTER_FAKE_IPV4_MUTATION_VALIDATION",
    ),
    (
        "rule-final-success-ipv6.json",
        "mrie.ir_s1_fake_rule_final_success.v1",
        "BROKER",
        "CREATE_ONCE_AFTER_FAKE_IPV6_MUTATION_VALIDATION",
    ),
    (
        "start-lease-{ordinal4}.json",
        "mrie.ir_s1_start_lease.v3",
        "BROKER",
        "CREATE_ONCE_AFTER_MONOTONIC_REVALIDATION_AND_BOUND_DEADLINE",
    ),
    (
        "state-root-reservation.json",
        "mrie.ir_s1_state_root_reservation.v1",
        "COORDINATOR",
        "CREATE_ONCE_AFTER_STATE_ROOT_CREATION",
    ),
    (
        "stop-request.json",
        "mrie.ir_s1_stop_request.v2",
        "COORDINATOR",
        "CREATE_ONCE_ON_COORDINATOR_FAILURE",
    ),
    (
        "stop-slot-claim.json",
        "mrie.ir_s1_output_slot_claim.v1",
        "COORDINATOR",
        "CREATE_ONCE_AFTER_STATE_ROOT_RESERVATION",
    ),
    (
        "synthetic-cleanup.json",
        "mrie.ir_s1_synthetic_cleanup.v2",
        "COORDINATOR_OR_BROKER",
        "CREATE_ONCE_AFTER_ZERO_PROCESS_CLEANUP_AND_COORDINATOR_PREINVENTORY_CLOSURE",
    ),
    (
        "terminal-slot-claim.json",
        "mrie.ir_s1_output_slot_claim.v1",
        "COORDINATOR",
        "CREATE_ONCE_AFTER_STATE_ROOT_RESERVATION",
    ),
    (
        "terminal.json",
        "mrie.ir_s1_boundary_tool_rehearsal.v8",
        "BROKER",
        "CREATE_ONCE_AFTER_EVIDENCE_INVENTORY",
    ),
    (
        "unexpected-state.json",
        "mrie.ir_s1_stale_state_fixture.v1",
        "COORDINATOR",
        "CREATE_ONCE_FOR_STALE_STATE_FIXTURE",
    ),
)

LEASE_KEYS = {
    "authorization_envelope_sha256",
    "authorization_id",
    "authorization_payload_sha256",
    "command_deadline_duration_milliseconds",
    "command_deadline_monotonic_ticks",
    "command_deadline_policy",
    "command_deadline_sha256",
    "command_binding_sha256",
    "command_descriptor_sha256",
    "command_maximum_duration_milliseconds",
    "command_ordinal",
    "expires_monotonic_ticks",
    "expected_fake_backend_sha256",
    "issued_monotonic_ticks",
    "job_name",
    "lease_nonce",
    "monotonic_frequency",
    "observed_fake_backend_sha256",
    "prestart_revalidation_sha256",
    "child_ready_sha256",
    "process_creation_filetime_utc",
    "process_id",
    "process_image_path",
    "revalidation_sequence",
    "rule_filter_fingerprint_sha256",
    "schema",
    "sequence",
    "service_profile_fingerprint_sha256",
}

COMMAND_DEADLINE_KEYS = AUTHORIZATION_BINDING_KEYS | {
    "capacity_contract_sha256",
    "child_process_creation_filetime_utc",
    "child_process_id",
    "child_process_image_path",
    "child_ready_sha256",
    "command_binding_sha256",
    "command_deadline_duration_milliseconds",
    "command_deadline_policy",
    "command_descriptor_sha256",
    "command_maximum_duration_milliseconds",
    "command_ordinal",
    "deadline_monotonic_ticks",
    "duration_ticks",
    "issued_monotonic_ticks",
    "monotonic_frequency",
    "predecessor_checked_monotonic_ticks",
    "predecessor_command_complete_sha256",
    "predecessor_command_deadline_sha256",
    "predecessor_command_ordinal",
    "predecessor_command_output_sha256",
    "predecessor_gate_sequence",
    "predecessor_lease_consumed_sha256",
    "predecessor_start_lease_sha256",
    "predecessor_transition_binding_sha256",
    "scenario",
    "schema",
}

COMMAND_DESCRIPTOR_KEYS = {
    "arguments",
    "authorization_payload_sha256",
    "command_ordinal",
    "command_profile_id",
    "creation_flags",
    "environment",
    "executable_governing_identity_sha256",
    "executable_path",
    "job_name",
    "scenario",
    "schema",
    "working_directory",
}

CHILD_READY_KEYS = {
    "authorization_payload_sha256",
    "command_descriptor",
    "command_descriptor_sha256",
    "command_ordinal",
    "job_membership_verified",
    "process_creation_filetime_utc",
    "process_id",
    "process_image_path",
    "schema",
    "sole_job_member_verified",
    "suspended",
    "suspended_state_verified",
}

CLEANUP_REFUSAL_KEYS = AUTHORIZATION_BINDING_KEYS | {
    "active_processes",
    "cleanup_entered",
    "reason",
    "schema",
}

COMMAND_TIMEOUT_KEYS = AUTHORIZATION_BINDING_KEYS | {
    "command_deadline_duration_milliseconds",
    "command_deadline_issued_monotonic_ticks",
    "command_deadline_policy",
    "command_deadline_sha256",
    "command_maximum_duration_milliseconds",
    "command_ordinal",
    "competing_terminal_signal",
    "capacity_contract_sha256",
    "deadline_monotonic_ticks",
    "durable_batch_chain_sha256",
    "job_reconciliation_receipt",
    "job_reconciliation_receipt_sha256",
    "job_stop_requested",
    "last_admitted_cadence_sequence",
    "last_admitted_monotonic_ticks",
    "last_admission_monotonic_ticks",
    "monotonic_frequency",
    "no_post_deadline_sequence_proof_sha256",
    "observed_monotonic_ticks",
    "post_deadline_sample_admitted",
    "post_deadline_terminal_outcome_admitted",
    "precedence_stage",
    "reason",
    "scenario",
    "scheduled_monotonic_ticks",
    "schema",
    "timeout_expired",
    "uncommitted_tail_count",
    "uncommitted_tail_disposition",
}

JOB_RECONCILIATION_RECEIPT_KEYS = {
    "active_processes_final",
    "bound_milliseconds",
    "completed_monotonic_ticks",
    "elapsed_ticks",
    "exit_code",
    "first_posttermination_observation_active_processes",
    "first_posttermination_observation_failure_code",
    "first_posttermination_observation_outcome",
    "first_posttermination_observation_sequence",
    "monotonic_frequency",
    "observation_attempt_count",
    "observation_failure_count",
    "observation_sequence_final",
    "purpose",
    "schema",
    "started_monotonic_ticks",
    "termination_sequence",
    "zero_active_processes_observation_sequence",
}

TIMEOUT_PROPAGATION_KEYS = {
    "timeout_deadline_monotonic_ticks",
    "timeout_evidence_sha256",
    "timeout_last_admitted_cadence_sequence",
    "timeout_observed_monotonic_ticks",
    "timeout_post_deadline_sample_admitted",
    "timeout_post_deadline_terminal_outcome_admitted",
    "timeout_reason",
    "timeout_scheduled_monotonic_ticks",
}

PRESTART_KEYS = {
    "authorization_envelope_sha256",
    "authorization_id",
    "authorization_payload_sha256",
    "expected_fake_backend_sha256",
    "expected_rule_filter_fingerprint_sha256",
    "expected_service_profile_fingerprint_sha256",
    "observed_fake_backend_sha256",
    "observed_rule_filter_fingerprint_sha256",
    "observed_service_profile_fingerprint_sha256",
    "revalidation_sequence",
    "schema",
    "state",
}

BARRIER_KEYS = AUTHORIZATION_BINDING_KEYS | {
    "external_connectivity_probe_performed",
    "fake_backend_sha256",
    "job_active_processes",
    "job_name",
    "lease_sequence",
    "network_contact_attempted",
    "policy_backend",
    "revalidation_sequence",
    "rule_filter_fingerprint_sha256",
    "schema",
    "service_profile_fingerprint_sha256",
}

FINGERPRINT_COMPONENTS = (
    "backend",
    "filters",
    "profiles",
    "rule_filter_fingerprint",
    "rules",
    "service_profile_fingerprint",
    "services",
)

MONITOR_OVERRUN_KEYS = AUTHORIZATION_BINDING_KEYS | {
    "active_processes_at_terminal_observation",
    "cadence_milliseconds",
    "cadence_ticks",
    "capacity_contract_sha256",
    "command_deadline_monotonic_ticks",
    "command_deadline_sha256",
    "command_ordinal",
    "deadline_precedence_checked",
    "fixture_child_terminated",
    "last_admitted_cadence_sequence",
    "missed_interval_deadline_ticks",
    "observed_monotonic_ticks",
    "observed_terminal_signal",
    "sample_admitted",
    "scheduled_monotonic_ticks",
    "schema",
    "termination_exit_code",
}

DRIFT_INJECTION_KEYS = AUTHORIZATION_BINDING_KEYS | {
    "cadence_sample_admitted",
    "classification_mode",
    "classification_performed",
    "command_ordinal",
    "component",
    "expected_pre_backend_sha256",
    "injected_monotonic_ticks",
    "intended_post_backend_sha256",
    "monotonic_frequency",
    "schema",
    "trigger_after_cadence_sequence",
}

INTENDED_OPERATION_KEYS = {
    "active_store_projection",
    "bfe",
    "effective_policy",
    "expected_after_backend_sha256",
    "expected_after_filters_sha256",
    "expected_after_profiles_sha256",
    "expected_after_rule_filter_fingerprint_sha256",
    "expected_after_rules_sha256",
    "expected_after_service_profile_fingerprint_sha256",
    "expected_after_services_sha256",
    "filters",
    "firewall_service",
    "ledger_sequence",
    "policy_source",
    "policy_store",
    "profiles",
    "rule",
    "schema",
}

RULE_KEYS = {
    "action",
    "address_family",
    "direction",
    "display_group",
    "display_name",
    "enabled",
    "enforcement_status",
    "instance_id",
    "interface_type",
    "local_address",
    "local_port",
    "policy_store",
    "policy_store_source",
    "profiles",
    "program",
    "protocol",
    "remote_address",
    "remote_port",
    "security_descriptor",
    "service",
}

RULE_OPERATION_KEYS = RULE_KEYS | {"operation"}

ACTIVE_STORE_RULE_KEYS = (RULE_KEYS - {"policy_store", "policy_store_source"}) | {
    "policy_source",
    "schema",
    "source_store",
}

FILTER_COLLECTION_KEYS = {
    "address",
    "application",
    "interface_type",
    "port_protocol",
    "profile",
    "security",
    "service",
}

FILTER_RECORD_KEYS = {
    "address": {"address_family", "local_address", "remote_address", "rule_instance_id", "schema"},
    "application": {"package", "program", "rule_instance_id", "schema"},
    "interface_type": {"interface_type", "rule_instance_id", "schema"},
    "port_protocol": {"local_port", "protocol", "remote_port", "rule_instance_id", "schema"},
    "profile": {"profile", "rule_instance_id", "schema"},
    "security": {
        "authentication",
        "encryption",
        "local_user",
        "remote_machine",
        "remote_user",
        "rule_instance_id",
        "schema",
    },
    "service": {"rule_instance_id", "schema", "service"},
}

SERVICE_KEYS = {
    "dependencies",
    "display_name",
    "identity",
    "name",
    "process_id",
    "running",
    "service_type",
    "start_type",
    "state",
}

PROFILE_KEYS = {
    "allow_inbound_rules",
    "allow_local_firewall_rules",
    "allow_local_ipsec_rules",
    "default_inbound_action",
    "default_outbound_action",
    "enabled",
    "log_allowed",
    "log_blocked",
    "log_ignored",
    "name",
    "notify_on_listen",
    "schema",
}

MUTATION_INTENT_KEYS = AUTHORIZATION_BINDING_KEYS | {
    "actual_host_boundary_authority_state",
    "fake_backend",
    "intended_operations",
    "ledger_sequence",
    "schema",
    "simulated_disposition",
}

RULE_DISPOSITION_KEYS = AUTHORIZATION_BINDING_KEYS | {
    "address_family",
    "disposition",
    "intended_operation",
    "ledger_sequence",
    "possible_mutation",
    "prior_backend_sha256",
    "schema",
}

RULE_FINAL_SUCCESS_KEYS = AUTHORIZATION_BINDING_KEYS | {
    "address_family",
    "disposition",
    "intended_operation",
    "ledger_sequence",
    "observed_backend_sha256",
    "observed_filters_sha256",
    "observed_profiles_sha256",
    "observed_rule_filter_fingerprint_sha256",
    "observed_rules_sha256",
    "observed_service_profile_fingerprint_sha256",
    "observed_services_sha256",
    "pending_disposition_sha256",
    "pending_ledger_sequence",
    "returned_rule_instance",
    "schema",
}

FAKE_CLEANUP_KEYS = (
    AUTHORIZATION_BINDING_KEYS
    | TIMEOUT_PROPAGATION_KEYS
    | {
        "active_processes_before_cleanup",
        "disposition",
        "exact_fake_instances_removed",
        "exact_fake_instances_remaining",
        "ledger_sequence",
        "reconciled_backend_sha256",
        "reconciled_disposition_sequences",
        "reconciled_filters_sha256",
        "reconciled_instance_ids",
        "reconciled_profiles_sha256",
        "reconciled_rule_filter_fingerprint_sha256",
        "reconciled_rules_sha256",
        "reconciled_service_profile_fingerprint_sha256",
        "reconciled_services_sha256",
        "reconciliation_basis",
        "schema",
    }
)

EVIDENCE_ITEM_KEYS = {
    "byte_count",
    "inventory_member",
    "max_count",
    "max_bytes",
    "name_template",
    "publication_stage",
    "relative_path",
    "schema",
    "sha256",
    "transition",
    "writer",
}

CONSUMED_LEASE_KEYS = {
    "authorization_envelope_sha256",
    "authorization_id",
    "authorization_payload_sha256",
    "command_binding_sha256",
    "command_descriptor_sha256",
    "command_ordinal",
    "lease_nonce",
    "lease_sha256",
    "revalidation_sequence",
    "schema",
    "sequence",
}

OUTPUT_MANIFEST_KEYS = {
    "aggregate_handle_peak_with_auxiliary",
    "authorization_envelope_sha256",
    "authorization_id",
    "authorization_payload_sha256",
    "capacity_contract_sha256",
    "broker_stderr_byte_count",
    "broker_stderr_sha256",
    "broker_stdout_byte_count",
    "broker_stdout_sha256",
    "broker_registry_peak",
    "capacity_fixture_command_count",
    "capacity_fixture_samples_per_command",
    "capacity_fixture_total_batches",
    "capacity_fixture_total_samples",
    "command_output_count",
    "command_outputs",
    "coordinator_registry_peak",
    "evidence_inventory_byte_count",
    "evidence_inventory_sha256",
    "evidence_schema_inventory_sha256",
    "final_continuous_batch_sha256",
    "publication_stage",
    "record_contract_manifest_sha256",
    "schema",
    "terminal_byte_count",
    "terminal_sha256",
    "terminal_slot_token",
    "total_continuous_batches",
    "total_continuous_samples",
}

COMMAND_OUTPUT_RECEIPT_KEYS = {
    "command_ordinal",
    "record_byte_count",
    "record_sha256",
    "stderr_byte_count",
    "stderr_sha256",
    "stdout_byte_count",
    "stdout_sha256",
}

COMMAND_OUTPUT_KEYS = AUTHORIZATION_BINDING_KEYS | {
    "admitted_monotonic_ticks",
    "command_binding_sha256",
    "command_deadline_monotonic_ticks",
    "command_deadline_sha256",
    "command_descriptor_sha256",
    "command_ordinal",
    "deadline_expired",
    "exit_code",
    "schema",
    "stderr_byte_count",
    "stderr_sha256",
    "stdout_byte_count",
    "stdout_sha256",
}

COMMAND_COMPLETE_KEYS = COMMAND_OUTPUT_KEYS | {"active_processes"}

TERMINAL_KEYS = {
    "authorization_envelope_sha256",
    "authorization_id",
    "authorization_payload_sha256",
    "barrier_ready_observed",
    "bootstrap_retained_identity_count",
    "bootstrap_retained_identity_digest_sha256",
    "broker_registry_current_count",
    "broker_registry_new_acquisitions",
    "broker_registry_peak",
    "broker_registry_releases",
    "broker_registry_reuses",
    "capacity_fixture_batch5_rejected",
    "capacity_fixture_command_count",
    "capacity_fixture_handle129_rejected",
    "capacity_fixture_sample41_rejected",
    "capacity_fixture_samples_per_command",
    "capacity_fixture_total_batches",
    "capacity_fixture_total_samples",
    "child_created_before_ready",
    "cleanup_while_active_rejected",
    "capacity_contract_sha256",
    "command_deadline_duration_milliseconds",
    "command_deadline_policy",
    "command_maximum_duration_milliseconds",
    "command_timeout_detected",
    "coordinator_loss_detected",
    "drift_detected",
    "deadline_permit_binding_mismatch_rejected",
    "elevation_performed",
    "evidence_inventory_count",
    "evidence_inventory_sha256",
    "evidence_schema_inventory_sha256",
    "expected_fault_observed",
    "external_connectivity_probe_performed",
    "fake_cleanup_disposition",
    "fake_instance_count_remaining",
    "fake_instances_remaining",
    "final_continuous_batch_sha256",
    "firewall_access_performed",
    "host_boundary_authority_consumed",
    "host_boundary_authority_state",
    "host_mutation_performed",
    "job_breakaway_allowed",
    "job_kill_on_close",
    "job_reconciliation_receipt_sha256",
    "job_terminated",
    "mode",
    "monitor_overrun_detected",
    "mutate_then_throw_conservative",
    "mutation_intent_recorded",
    "network_contact_attempted",
    "policy_backend",
    "policy_shape_tamper_rejected",
    "proof_class",
    "process_temp_remaining",
    "publication_stage",
    "scenario",
    "schema",
    "source_authority_consumed",
    "source_authority_state",
    "source_or_protected_path_accessed",
    "stale_or_replayed_lease_rejected",
    "start_lease_validated",
    "status",
    "suspended_assignment_verified",
    "synthetic_destination_remaining",
    "terminal_slot_token",
    "terminal_reason",
    "terminal_competing_outcome",
    "terminal_permit_consumed",
    "terminal_permit_disposition",
    "terminal_permit_final_checked_monotonic_ticks",
    "terminal_permit_gate_sequence",
    "terminal_permit_transition_binding_sha256",
    "timeout_deadline_monotonic_ticks",
    "timeout_evidence_sha256",
    "timeout_last_admitted_cadence_sequence",
    "timeout_observed_monotonic_ticks",
    "timeout_post_deadline_sample_admitted",
    "timeout_post_deadline_terminal_outcome_admitted",
    "timeout_reason",
    "timeout_scheduled_monotonic_ticks",
    "total_continuous_batches",
    "total_continuous_samples",
    "uncommitted_tail_count",
    "uncommitted_tail_disposition",
    "zero_active_processes_before_cleanup",
}


@pytest.fixture(scope="session", autouse=True)
def _refresh_then_preserve_gate_owned_ir_s1_evidence() -> Iterator[None]:
    expected_root = Path(r"C:\Projects\Market Rotation Intelligence Engine")
    assert ROOT.resolve(strict=True) == expected_root
    root_stat = ROOT.lstat()
    assert not ROOT.is_symlink()
    assert not ROOT.is_junction()
    assert not getattr(root_stat, "st_file_attributes", 0) & 0x400
    reports = ROOT / "reports"
    assert reports.is_dir()
    reports_stat = reports.lstat()
    assert not reports.is_symlink()
    assert not reports.is_junction()
    assert not getattr(reports_stat, "st_file_attributes", 0) & 0x400
    BOUNDARY_BASE.mkdir(exist_ok=True)
    boundary_stat = BOUNDARY_BASE.lstat()
    assert BOUNDARY_BASE.resolve(strict=True).parent == reports.resolve(strict=True)
    assert not BOUNDARY_BASE.is_symlink()
    assert not BOUNDARY_BASE.is_junction()
    assert not getattr(boundary_stat, "st_file_attributes", 0) & 0x400

    all_prior_namespaces = sorted(
        candidate
        for candidate in BOUNDARY_BASE.iterdir()
        if candidate.name.startswith("ir-s1-test-")
    )
    preserved_failure_namespaces: dict[str, list[Path]] = {
        "mrie.ir_s1_stop_request.v1": [],
        "mrie.ir_s1_stop_request.v2": [],
    }
    candidate_43_failure_namespaces: list[Path] = []
    candidate_49_failure_namespaces: list[Path] = []
    candidate_53_failure_namespaces: list[Path] = []
    candidate_55_attempt_namespaces: list[Path] = []
    candidate_56_attempt_namespaces: list[Path] = []
    candidate_57_attempt_namespaces: list[Path] = []
    candidate_59_attempt_namespaces: list[Path] = []
    candidate_60_attempt_namespaces: list[Path] = []
    candidate_62_attempt_namespaces: list[Path] = []
    candidate_64_attempt_namespaces: list[Path] = []
    candidate_65_attempt_namespaces: list[Path] = []
    candidate_66_attempt_namespaces: list[Path] = []
    candidate_67_attempt_namespaces: list[Path] = []
    candidate_68_attempt_namespaces: list[Path] = []
    candidate_69_attempt_namespaces: list[Path] = []
    candidate_70_attempt_namespaces: list[Path] = []
    candidate_74_attempt_namespaces: list[Path] = []
    candidate_76_attempt_namespaces: list[Path] = []
    prior_namespaces: list[Path] = []
    preserved_failure_file_names = (
        "process-temp-cleanup.json",
        "record-contracts.json",
        "state-root-reservation.json",
        "stop-request.json",
        "stop-slot-claim.json",
        "terminal-slot-claim.json",
    )
    candidate_43_common_file_names = (
        "authorization.json",
        "candidate-identities.json",
        "process-temp-cleanup.json",
        "record-contracts.json",
        "request.json",
        "state-root-reservation.json",
        "stop-request.json",
        "stop-slot-claim.json",
        "synthetic-cleanup.json",
        "terminal-slot-claim.json",
    )
    candidate_43_stale_file_names = (
        *candidate_43_common_file_names,
        "unexpected-state.json",
    )
    candidate_49_failure_state_name = (
        "ir-s1-test-mutable-backend-replacement-000000000-"
        "64cd15dbcc88bc323f8ed56a7bad39ea913ced551193250bafa1828e46ceeb00"
    )
    candidate_53_current_phase_sha256 = (
        "1E27D5B27E4843DA3F070AD759A1782CCA543FB6B1B232C14914BF78B7C09D7C"
    )
    candidate_53_parent_death_before_barrier_state_name = (
        "ir-s1-test-parent-death-before-barrier-"
        "021dac176ddf11c511b95cd884142d3feedf956d6c2dc5831be432f1edfc3487"
    )
    candidate_55_current_phase_sha256 = (
        "B79FBE3AFC29B9C3D544488EB3325D5DBDA84E181D8E22A79C0F7C9F150EE6C5"
    )
    candidate_56_current_phase_sha256 = (
        "D55521FB2D71D43B206A5487FB1982BD65169713E555FE0F2F98ABE6237C3A36"
    )
    candidate_57_current_phase_sha256 = (
        "095ED42956F8573223DD53614E99056C7F4FC3B409F35D5312E0820CFC4C96A2"
    )
    candidate_59_current_phase_sha256 = (
        "E1ACC4D0F06AB5B37FADFF9719A096B1BE381B632D83FB1CE14ACA6205AE321F"
    )
    candidate_60_current_phase_sha256 = (
        "6EF4B26F8F984BD1D9C9917CB81EFB1AA3FDA0B9758F247D405FA3DC18CE7AC6"
    )
    candidate_62_current_phase_sha256 = (
        "F0907982CC7B70B0769E1059D100D460DB4CA516DC78DA00C9F39C5319501FBA"
    )
    candidate_64_current_phase_sha256 = (
        "133300A3338CA6CB9BF35E81331679DFE7813F0AF975B743E97C7BC62ECDBEC2"
    )
    candidate_65_current_phase_sha256 = (
        "67496EB68F5A3738FBC34333A515BED28B91519CA7D756A34BF4EFA17BA72B5A"
    )
    candidate_66_current_phase_sha256 = (
        "F18BEBEC57F8700AE80BEBB63138F2C1C6BA32E30F2FFEB90CD89EF2B8FBAE87"
    )
    candidate_67_current_phase_sha256 = (
        "89CDC932E146CCEF236C2554D33B220998942FF8DDDF925D5B29A5CF70C35402"
    )
    candidate_68_current_phase_sha256 = (
        "9C20062FF23E14AA1EAE43603D5C5682A6E8A17E8DEDA717D4CA4257CBCDADAA"
    )
    candidate_69_current_phase_sha256 = (
        "B948755B39A4CAD986D9A02D740D9905B00FDE10888E12D4C4CBD5A0652FA52B"
    )
    candidate_70_current_phase_sha256 = (
        "B2EC90435E666D60670C09A50081155CAF91F3F6AA1B0C6EE613CD1ADCCCF850"
    )
    candidate_74_current_phase_sha256 = (
        "CCDA085F08C4E1485BDE9417D6CE6CEE9A3A2BFA5A61FBA935761DBD1FFDB5F7"
    )
    candidate_76_current_phase_sha256 = (
        "76D9C6174B0C4D1273185E2060BFD0B08803E32CE893422AE7F7F7A0B0BD9DA0"
    )
    candidate_60_incomplete_state_names = {
        "ir-s1-test-fast-schedule-capacity-boundary-028795abeb64da5cce64e7aa5ef2edc0d0eb1b4642fd8a0b256e8d5aa358514e",
        "ir-s1-test-job-reconciliation-nonconvergence-1306382b059d59f15c82b70972bed0eaea6d155fb81c04685c394c266032bbf0",
    }
    candidate_60_expected_terminals = {
        (
            "ir-s1-test-command-timeout-b3dd02874c127dc56a25abe5c7c0b800c32c34e2aa1f676af13354032fc64e85",
            "command_timeout",
            "COMMAND_TIMEOUT_CONTAINED",
        ),
        (
            "ir-s1-test-filter-drift-71e34bf15941540708f863f00959c7a2735f3cab3d07069e2c4f4663f7832244",
            "filter_drift",
            "FILTER_DRIFT_CONTAINED",
        ),
        (
            "ir-s1-test-final-boundary-expiry-a3d3a0858cd3d3baf80929b73bb9c6bed4b5baf4b30f939c403d10344f7e9ce3",
            "final_boundary_expiry",
            "FINAL_BOUNDARY_EXPIRY_REJECTED",
        ),
        (
            "ir-s1-test-fingerprint-mismatch-37fe315ec3b65aa506c6354962212d22af18bcf2106c1c4aeebb0df0aed23a1f",
            "fingerprint_mismatch",
            "FINGERPRINT_MISMATCH_REJECTED",
        ),
        (
            "ir-s1-test-mutate-then-throw-4b6d802e5fc0e64dd633eae1edf3f24a3854ac4b160ef0660a3700df3f1609f2",
            "mutate_then_throw",
            "MUTATE_THEN_THROW_CONTAINED",
        ),
        (
            "ir-s1-test-parent-death-9113d94b2f40a32ce376e10286a0045060a13320533de3ff1328b31c4609ca26",
            "parent_death",
            "COORDINATOR_LOSS_CONTAINED",
        ),
        (
            "ir-s1-test-parent-death-after-barrier-d5d95bcaa878f206b365c43b8933b503bb6bf312445a75a82151e5ff6cf3d525",
            "parent_death_after_barrier",
            "COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED",
        ),
        (
            "ir-s1-test-parent-death-after-lease-5eeca64cd39dda2d522d3de42c98da7a1c2215014dc16192f2ac01cb0a2265ed",
            "parent_death_after_lease",
            "COORDINATOR_LOSS_AFTER_LEASE_CONTAINED",
        ),
        (
            "ir-s1-test-parent-death-before-barrier-9557b0da9127cdd6e8ae396283372955abdeb6b908ff1d89c69cb58e4e4ef37e",
            "parent_death_before_barrier",
            "COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED",
        ),
        (
            "ir-s1-test-profile-drift-c1390a13fbd72e3a06897626acde31a4d279aebaa66fd3cc909c75ccab09532b",
            "profile_drift",
            "PROFILE_DRIFT_CONTAINED",
        ),
        (
            "ir-s1-test-rule-drift-3b078807f371ddc3d2b36b595047eba30104ac0b0bf2d8aa33034f6560616ec0",
            "rule_drift",
            "RULE_DRIFT_CONTAINED",
        ),
        (
            "ir-s1-test-service-drift-bfc08b883afdef1db23692fec894455363e4219b17b58d575b8079c6011434a7",
            "service_drift",
            "SERVICE_DRIFT_CONTAINED",
        ),
        (
            "ir-s1-test-skipped-revalidation-9529c6dfcfdafa54290a98758cab9682faa1b74472d0e751dbc7f3bc5059e5d6",
            "skipped_revalidation",
            "SKIPPED_REVALIDATION_REJECTED",
        ),
        (
            "ir-s1-test-stale-lease-97846b78a6916a42c19064320d9f64a2656178f403b9962fd71bfadc6498dcf5",
            "stale_lease",
            "STALE_LEASE_REJECTED",
        ),
        (
            "ir-s1-test-stale-state-ffa67baa6fe67c18e28eb3043286d690b5cabb4f3a6cbcc9d859098ce73670ab",
            "stale_state",
            "STALE_STATE_REJECTED",
        ),
    }
    assert len(candidate_60_incomplete_state_names) == 2
    assert len(candidate_60_expected_terminals) == 15
    candidate_62_expected_containment_failures = {
        (
            "ir-s1-test-authorization-file-mismatch-"
            "fa1175a8eb808b1f97d4847b969eea64e9e689f4abfc0ee2d5872c22495c8f5c"
        ): (
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
            "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE",
        ),
        (
            "ir-s1-test-command-descriptor-mutation-"
            "c14810c52f0b8304f3378850f50a40ae1f93247041d401494faddd136649e8ef"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C",
        ),
        (
            "ir-s1-test-consumed-record-mismatch-"
            "1e3c7c9265c05eb5ce747e824bd92475ad3f1966a311df88adf1e8838e277839"
        ): (
            "CONSUMED_RECORD_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553",
        ),
        (
            "ir-s1-test-identity-manifest-mismatch-"
            "463373880f003c83b9df7ecc48e25ec206ba2aaf1b8228aeb0f58cc8d2549aad"
        ): (
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
            "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E",
        ),
        (
            "ir-s1-test-job-reconciliation-nonconvergence-"
            "88c663e6a88bfa675fcb2221b75b88c5dc6da4030320d0a3000ad8299a3e5e08"
        ): (
            "JOB_RECONCILIATION_NONCONVERGENCE",
            "TERMINATE_AND_CLEANUP",
            "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E",
        ),
        (
            "ir-s1-test-mutable-backend-replacement-000000000-"
            "6a067700ae34b098430699013210fbf1f9d98fc4b5b252b645ee194bf18f8eb8"
        ): (
            "MUTABLE_BACKEND_IDENTITY_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0",
        ),
    }
    candidate_62_terminal_without_output_state_names = {
        "ir-s1-test-cleanup-while-active-83391f181d8c92456ac10635c38c3d1a5ab5f84960690b3e08324a3cec165e64",
        "ir-s1-test-continuous-filter-drift-2a5a5ea3a02ebf5aac11494318a3f05200e4afba2b6c55b278728117d81a3892",
        "ir-s1-test-continuous-rule-drift-8c838670cdbe55cda8f1ca8ff1fbf42cf4c1c128d355fee809570a860d65216e",
        "ir-s1-test-continuous-service-drift-f63fc73880c25f83d7c57dfec3ead05171fea0291a2d4ab703a290269908209c",
        "ir-s1-test-filter-drift-cdd19a856dd4a8783ad8671b6823e117508bd14cd01f83b7aa892888013d642d",
        "ir-s1-test-parent-death-269ad5bc7b61305fd6d672847d71b3037ec8cff10cee340bdc5e1c53a1507582",
        "ir-s1-test-parent-death-after-barrier-afbbf95360e99e8450759162893e7e3ad15b7e92488669851a31f70293884ea8",
        "ir-s1-test-parent-death-after-lease-ca3a8a0c0c55abd2219cbcb67d6e6e73e976fa5cb6355b1101acf16036bad653",
        "ir-s1-test-parent-death-before-barrier-d4b861f0a833f2e0c795dbcb364e6ce0da2308b3aa397b8a1e8433c44f684038",
        "ir-s1-test-profile-drift-302d72e0269a28a9b2a77e0372d5258c14ebb39ee20c4cdd3e9076a001eb9c8a",
        "ir-s1-test-rule-drift-ddfa68dbd57e708c2c07898166ace2e7c40ec5acbb33d0dd9b171805b9444b39",
        "ir-s1-test-service-drift-e73ca3b69ebcaeef6492a8fd80acf19fecfdfb4fd3240b954b72bd4d588ce793",
    }
    assert len(candidate_62_expected_containment_failures) == 6
    assert len(candidate_62_terminal_without_output_state_names) == 12
    candidate_64_expected_containment_failures = {
        (
            "ir-s1-test-authorization-file-mismatch-"
            "2b63fc4344f4374fab1923f7f6c2c791a57897ec03f90454a33cad04b4a8047e"
        ): (
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
            "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE",
        ),
        (
            "ir-s1-test-command-descriptor-mutation-"
            "350773d6ab663cff23e91e06991ef51e200688fa089b444739f416b72787a7c5"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C",
        ),
        (
            "ir-s1-test-consumed-record-mismatch-"
            "47e53c97ae3321810fc03ae8546f57b057c30a72852ac96b7e2f5660fc174079"
        ): (
            "CONSUMED_RECORD_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553",
        ),
        (
            "ir-s1-test-identity-manifest-mismatch-"
            "760556153123c5d30803e5ae294a9ea54de4cf54b40d83c505f31fe1b568a073"
        ): (
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
            "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E",
        ),
        (
            "ir-s1-test-job-reconciliation-nonconvergence-"
            "5bc47763176609b3114550872de804ba885d5f19cde1210540fe2c5184c02d16"
        ): (
            "JOB_RECONCILIATION_NONCONVERGENCE",
            "TERMINATE_AND_CLEANUP",
            "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E",
        ),
        (
            "ir-s1-test-mutable-backend-replacement-000000000-"
            "5dab617b9870f6490324210baf85949e3a5bfdc7c15b1ee1f0a8de6ec36d3913"
        ): (
            "MUTABLE_BACKEND_IDENTITY_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0",
        ),
        (
            "ir-s1-test-unexpected-evidence-artifact-"
            "499825cad9a407f0175515b574a1f025d6d2ae39268b5a4d4d41ca474be21233"
        ): (
            "UNEXPECTED_EVIDENCE_ARTIFACT",
            "PUBLISH_INVENTORY",
            "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16",
        ),
    }
    candidate_64_terminal_without_output_state_names = {
        "ir-s1-test-parent-death-e29ee5466a62a247d27b65d03db5f9c8ba76d2aabb8bfc032281bb09c47efb94",
        "ir-s1-test-parent-death-after-barrier-bcc8848964150af5d9e51c5f62068ea9899dcf0774ce0c8a416a0fdda9edbd1e",
        "ir-s1-test-parent-death-after-lease-fb3813b6b5b43fb60b6223affc8ba01a9d0e2802570d2fdfd85d0246a145b32f",
        "ir-s1-test-parent-death-before-barrier-767c1a59a5f7b8e76f0b42560d0306acba7990f0b78b9074e0914e072c9c7b7c",
    }
    assert len(candidate_64_expected_containment_failures) == 7
    assert len(candidate_64_terminal_without_output_state_names) == 4
    candidate_65_expected_containment_failures = {
        (
            "ir-s1-test-authorization-file-mismatch-"
            "559a7df0048d16fc4dc462d27bc5143554bfbf89850906c6cefbc2c7bd75aba9"
        ): (
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
            "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE",
        ),
        (
            "ir-s1-test-command-descriptor-mutation-"
            "51bcaaa0de4502bc57d56486fe09b9d4037ee7780faefb67290deadddbe25eac"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C",
        ),
        (
            "ir-s1-test-consumed-record-mismatch-"
            "972ecf17cd94d8eae86d2de235fe5907996fba2fcaf61542240df1626b771eac"
        ): (
            "CONSUMED_RECORD_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553",
        ),
        (
            "ir-s1-test-identity-manifest-mismatch-"
            "389a61681a3b67b9c06ee761be7d77291099da4134e7af6d8209d42ec918f0ba"
        ): (
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
            "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E",
        ),
        (
            "ir-s1-test-job-reconciliation-nonconvergence-"
            "6e0aba96e3d55f64e296f77b43a579a8c48186f1b4d3838bfdec2aa0f5c83f7d"
        ): (
            "JOB_RECONCILIATION_NONCONVERGENCE",
            "TERMINATE_AND_CLEANUP",
            "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E",
        ),
        (
            "ir-s1-test-mutable-backend-replacement-000000000-"
            "366434bb7e3a676d7f2e4b62809e5130bba41b5910051d40aabe59ec2d7a9142"
        ): (
            "MUTABLE_BACKEND_IDENTITY_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0",
        ),
        (
            "ir-s1-test-unexpected-evidence-artifact-"
            "e80152e6842e48929c49cac32acc6336e29cb15ff9546751b7ae9e9b5452add7"
        ): (
            "UNEXPECTED_EVIDENCE_ARTIFACT",
            "PUBLISH_INVENTORY",
            "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16",
        ),
    }
    candidate_65_terminal_without_output_state_names = {
        "ir-s1-test-parent-death-698b966243d32b900f938a7ae468319ee9f8fd072e2542cbcdfe955f5d00626c",
        "ir-s1-test-parent-death-after-barrier-8d930d614741d6f50106c228e7a225af9caa232815eb42c3c71670a5acb45bbe",
        "ir-s1-test-parent-death-after-lease-d55d7b463a1e723eedbe4efb9ff003b5d15ba894d0634fd607c829c41546724b",
        "ir-s1-test-parent-death-before-barrier-b0d4ae8e23fb68cb94da8d86311d55c0ae494edd8ac6473e659d7925c8aa50a8",
    }
    assert len(candidate_65_expected_containment_failures) == 7
    assert len(candidate_65_terminal_without_output_state_names) == 4
    candidate_66_expected_containment_failures = {
        (
            "ir-s1-test-authorization-file-mismatch-"
            "1f78a05f42d6f3694232f8e01bf0a1769f416267c926f8fc8225c3ae3fd653cf"
        ): (
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
            "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE",
        ),
        (
            "ir-s1-test-child-identity-replay-"
            "c486294f03d69e4ea45f19582bff317fd93982745a9d337b83a09a56b82576b0"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD",
        ),
        (
            "ir-s1-test-command-descriptor-mutation-"
            "c26c8b232ee4b76b574f8c2d1ed469798c17bf1430cc6b1fa01df9afd7bdf23f"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C",
        ),
        (
            "ir-s1-test-consumed-record-mismatch-"
            "71a7fc1967fad5ee0f3a78eaecce601ff52f3d331653f0e4db59e3653f0eea05"
        ): (
            "CONSUMED_RECORD_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553",
        ),
        (
            "ir-s1-test-identity-manifest-mismatch-"
            "5be502a2dae4c46a5e3cc7f72cbc6502f96b88141913fee7b07fdfa9405ec369"
        ): (
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
            "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E",
        ),
        (
            "ir-s1-test-job-reconciliation-nonconvergence-"
            "dfe477e9f35f36658e104d353512744937ee57b06fe28b736f7b2a177be75aa3"
        ): (
            "JOB_RECONCILIATION_NONCONVERGENCE",
            "TERMINATE_AND_CLEANUP",
            "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E",
        ),
        (
            "ir-s1-test-mutable-backend-replacement-000000000-"
            "2bdbf3f79b99d7e1be1cc38f1c7bd92a2780bf94c457ca2f8cbd899cc0ae6d9e"
        ): (
            "MUTABLE_BACKEND_IDENTITY_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0",
        ),
        (
            "ir-s1-test-unexpected-evidence-artifact-"
            "6abf5b7aaceb65420833a7edc0141a17adbfb239cde9721afe6bcf4be20423f5"
        ): (
            "UNEXPECTED_EVIDENCE_ARTIFACT",
            "PUBLISH_INVENTORY",
            "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16",
        ),
    }
    candidate_66_terminal_without_output_state_names = {
        "ir-s1-test-parent-death-224c113501dae853b7827d2cc3f402648e62430e8c18ff1e9bc5e4f2cc5726b1",
        "ir-s1-test-parent-death-after-barrier-86dbd7ae14f07c9dfaf9eba87463a54350058c9e278125067b94595bd6425bcd",
        "ir-s1-test-parent-death-after-lease-7d80eb6a13e73cc1bc782bffee8eae46e000350275ee216c67d7d98b550dfda6",
        "ir-s1-test-parent-death-before-barrier-16976afdf3bfdef5d9829160fd9f78c4e1cb7f653a32c430d5410b71be2224d2",
    }
    assert len(candidate_66_expected_containment_failures) == 8
    assert len(candidate_66_terminal_without_output_state_names) == 4
    candidate_67_expected_containment_failures = {
        (
            "ir-s1-test-authorization-file-mismatch-"
            "48252fbb8b7b197ffd05d1d80592cdfcef76aca57d6ab87c72e78508975ec4dd"
        ): (
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
            "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE",
        ),
        (
            "ir-s1-test-child-identity-replay-"
            "c3e14722f6cbeaefdbd616e44ab2280ff97b4c54381ef831e30707531a3b7200"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD",
        ),
        (
            "ir-s1-test-command-descriptor-mutation-"
            "fb2b22ae10b46a0cc0d5787878c2da730eb6b0fadd336afed825b7d19285d813"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C",
        ),
        (
            "ir-s1-test-consumed-record-mismatch-"
            "5115a4d3210cae4a14479602f23f2af205334f3dfcbf648a2ecc1b32e3f1960d"
        ): (
            "CONSUMED_RECORD_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553",
        ),
        (
            "ir-s1-test-identity-manifest-mismatch-"
            "aa6f35b8c901d6a102c5be28feb7f85881e7898efb4e64fa2e590e2688c9c50a"
        ): (
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
            "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E",
        ),
        (
            "ir-s1-test-job-reconciliation-nonconvergence-"
            "19bc38f3c2d7923f3668259505e92439df6d4948ef770a38faaecd03d591853d"
        ): (
            "JOB_RECONCILIATION_NONCONVERGENCE",
            "TERMINATE_AND_CLEANUP",
            "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E",
        ),
        (
            "ir-s1-test-mutable-backend-replacement-000000000-"
            "f486be8883097212e075227ab883fc33d7328d1757f152e29a552fec50edd110"
        ): (
            "MUTABLE_BACKEND_IDENTITY_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0",
        ),
        (
            "ir-s1-test-unexpected-evidence-artifact-"
            "70c8a0e6539269d985675e18c1ba23fcd27ca5e8e4dc3f254d9973497d7f26b4"
        ): (
            "UNEXPECTED_EVIDENCE_ARTIFACT",
            "PUBLISH_INVENTORY",
            "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16",
        ),
    }
    candidate_67_terminal_without_output_state_names = {
        "ir-s1-test-parent-death-5e196539e025dd27b4d9350e64c6cded0d0dc693555b89d8bb19c16a4e0d9365",
        "ir-s1-test-parent-death-after-barrier-5a859053aa643803ec17d70572a3c40592503c7e3ca9c532626c009f1e543b21",
        "ir-s1-test-parent-death-after-lease-a313dd90dd80373ec9c37a0595d538ab9a6a840b62e86dc21b9ac7571e9ddf2b",
        "ir-s1-test-parent-death-before-barrier-fe85692c0442896959e73eb299fe72db12c4f168d275c4defd7f534e31662479",
    }
    assert len(candidate_67_expected_containment_failures) == 8
    assert len(candidate_67_terminal_without_output_state_names) == 4
    candidate_68_expected_containment_failures = {
        (
            "ir-s1-test-authorization-file-mismatch-"
            "3351748ff4889076d16da6c9b39f6615f2c1ba7aa15f0361866c871426d86df4"
        ): (
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
            "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE",
        ),
        (
            "ir-s1-test-child-identity-replay-"
            "04ee911224d047e96bc6f34f504720945acba59c6f511c27da05d36b71492628"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD",
        ),
        (
            "ir-s1-test-command-descriptor-mutation-"
            "5d403b8cd82dd8d5962220e8636390ccbc956f9ff1248de48c63a11c4cc27e30"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C",
        ),
        (
            "ir-s1-test-consumed-record-mismatch-"
            "c14f6f350fdf48244a465d6d6eab70eaef5ae11f8278c3eac56295e5ffa59cb8"
        ): (
            "CONSUMED_RECORD_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553",
        ),
        (
            "ir-s1-test-identity-manifest-mismatch-"
            "beec9a77795cbbafe89908c5f6b3be47ef26b34817e4b6e2153e087d17f9e924"
        ): (
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
            "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E",
        ),
        (
            "ir-s1-test-job-reconciliation-nonconvergence-"
            "adf7c1762afcd3e311c12c670855d170c7c3863b9270007a74320272496b90e4"
        ): (
            "JOB_RECONCILIATION_NONCONVERGENCE",
            "TERMINATE_AND_CLEANUP",
            "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E",
        ),
        (
            "ir-s1-test-mutable-backend-replacement-000000000-"
            "f45b290e88cc63f1e1434c38183ae249b3a02b750ab082ced55fe436b3790059"
        ): (
            "MUTABLE_BACKEND_IDENTITY_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0",
        ),
        (
            "ir-s1-test-unexpected-evidence-artifact-"
            "77bcd69d604aa951e23474288593e732b014cfbebf0368e4c52268d45bb5fb2f"
        ): (
            "UNEXPECTED_EVIDENCE_ARTIFACT",
            "PUBLISH_INVENTORY",
            "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16",
        ),
    }
    candidate_68_terminal_without_output_state_names = {
        "ir-s1-test-parent-death-71cc0c81b0a5772f273db3d347e0cdfbc8137d029b1c80b72ed9aeb003e9e9e2",
        "ir-s1-test-parent-death-after-barrier-a5afaaeaaf692e6666a1ee7c3947e65336529e1e5348c251c523864e6cdfc6b8",
        "ir-s1-test-parent-death-after-lease-865e67f5ebe9701fd7f33318882dbf3d4967268cee54b1188fcf6da980bc002e",
        "ir-s1-test-parent-death-before-barrier-06485f1248ec8f5160cf0c891a395ea6f31863b93a2693ec5f831823df6fe0db",
    }
    assert len(candidate_68_expected_containment_failures) == 8
    assert len(candidate_68_terminal_without_output_state_names) == 4
    candidate_69_expected_containment_failures = {
        (
            "ir-s1-test-authorization-file-mismatch-"
            "b819f210690ec57ad46001476f0123e1c8b91f55514344d74eed369a3f428572"
        ): (
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
            "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE",
        ),
        (
            "ir-s1-test-child-identity-replay-"
            "e69c40cbab4d890386b437ff58a128cc326b98464743d81ec6981aba7daba5e0"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD",
        ),
        (
            "ir-s1-test-command-descriptor-mutation-"
            "8c414b60d9f8218c43f103a611d91a44e0f9177e77cecdac668715058aea1bba"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C",
        ),
        (
            "ir-s1-test-consumed-record-mismatch-"
            "d4cca7071e71056bba5c6498871fda3f5db92bf1df18a62d481dc5d0e93d94d7"
        ): (
            "CONSUMED_RECORD_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553",
        ),
        (
            "ir-s1-test-identity-manifest-mismatch-"
            "3439172fc3a2867b6ec313e038091f0cf6c33bd599501898433b3ed02633778b"
        ): (
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
            "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E",
        ),
        (
            "ir-s1-test-job-reconciliation-nonconvergence-"
            "17a45039c8a44b51b98805f238254f045820018d169577bc9fba2432e34af0f2"
        ): (
            "JOB_RECONCILIATION_NONCONVERGENCE",
            "TERMINATE_AND_CLEANUP",
            "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E",
        ),
        (
            "ir-s1-test-mutable-backend-replacement-000000000-"
            "4287aeb9837d30a8d1f1351ecd7008ab0722ef50faac1f2cc1a58794ae00e2fb"
        ): (
            "MUTABLE_BACKEND_IDENTITY_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0",
        ),
        (
            "ir-s1-test-unexpected-evidence-artifact-"
            "f7afc5d1df9f0bbe05da933869abaa7d3d371a5bb6460a65c2b446c5bd75e559"
        ): (
            "UNEXPECTED_EVIDENCE_ARTIFACT",
            "PUBLISH_INVENTORY",
            "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16",
        ),
    }
    candidate_69_terminal_without_output_state_names = {
        "ir-s1-test-parent-death-6af046e3878e2635e458aa09c106c00ae3458ef459c1edd9105ce552843c0939",
        "ir-s1-test-parent-death-after-barrier-37e7f67f9977d527fab8a1c256f98a95ecd9bfb26f6990223016ed6613f262cc",
        "ir-s1-test-parent-death-after-lease-57f2bf193e22dad6fd14172ba6030887348c0b1048eff96161fffa8fc677dd8e",
        "ir-s1-test-parent-death-before-barrier-bba3ff4b018d7cba7f5880f47932376a9362ed9910ec62555a129328b85b60c7",
    }
    assert len(candidate_69_expected_containment_failures) == 8
    assert len(candidate_69_terminal_without_output_state_names) == 4
    candidate_70_expected_containment_failures = {
        (
            "ir-s1-test-authorization-file-mismatch-"
            "1fc2f6ca09ff3f972807eee0ad9a8b9d1a9a7a1b972ef1349105ca2447d0f71c"
        ): (
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
            "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE",
        ),
        (
            "ir-s1-test-child-identity-replay-"
            "de462111bc0f20e3d849867579200048e218731aa31c21b198500c1dbdedfc8e"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD",
        ),
        (
            "ir-s1-test-command-descriptor-mutation-"
            "f928f9b8691a3fe950eff7a71276474933a65e70dc00a27d96d0bfce87e1866c"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C",
        ),
        (
            "ir-s1-test-consumed-record-mismatch-"
            "1a8a08b00d09318e6e0cf3bbbdf00cb4c731c4797658b31d4e8ed1ee4670df8f"
        ): (
            "CONSUMED_RECORD_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553",
        ),
        (
            "ir-s1-test-identity-manifest-mismatch-"
            "d78c512bcbc10626cf9984f313748344d39b4e451f6e7750851478a30889871a"
        ): (
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
            "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E",
        ),
        (
            "ir-s1-test-job-reconciliation-nonconvergence-"
            "d7da19015fc24359dcc0b16ba665a01032ab53259de64c34a39498fd992fae16"
        ): (
            "JOB_RECONCILIATION_NONCONVERGENCE",
            "TERMINATE_AND_CLEANUP",
            "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E",
        ),
        (
            "ir-s1-test-mutable-backend-replacement-000000000-"
            "3c2e519010b523395315c912ee2a6ac82cf5a65c2642817ad78893a827e8315b"
        ): (
            "MUTABLE_BACKEND_IDENTITY_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0",
        ),
        (
            "ir-s1-test-unexpected-evidence-artifact-"
            "bbea9e7fe0de72ccf2e5dedd76ac0dbc1a3e6f49efaf2899df158f44e97b0486"
        ): (
            "UNEXPECTED_EVIDENCE_ARTIFACT",
            "PUBLISH_INVENTORY",
            "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16",
        ),
    }
    candidate_70_terminal_without_output_state_names = {
        "ir-s1-test-parent-death-495fa96d009f1850aeb3dc5892c64cc72de71aad0d7c952f928ff040c9e25410",
        "ir-s1-test-parent-death-after-barrier-adf2b1e335735360768ec02fc154f3590ff325e1c4b11e2f0b78928f2b2798cc",
        "ir-s1-test-parent-death-after-lease-c40f381eca8cd034ddff937d5f386cf33da10f23ece0000a6dafe44ea3c4e751",
        "ir-s1-test-parent-death-before-barrier-16c248d99729ca5121799ae6b32b3a676c70b1497a86af25a260a556d0b47f17",
    }
    assert len(candidate_70_expected_containment_failures) == 8
    assert len(candidate_70_terminal_without_output_state_names) == 4
    candidate_74_expected_containment_failures = {
        (
            "ir-s1-test-authorization-file-mismatch-"
            "98b40619334ede30ebc17c8b847bac0874a06a4f18635798f3a729988273f7ea"
        ): (
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
            "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE",
        ),
        (
            "ir-s1-test-child-identity-replay-"
            "4013283340227d7a150abdc3da76b3f78ec2549612457fb5f7a8e84292771a02"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD",
        ),
        (
            "ir-s1-test-command-descriptor-mutation-"
            "d6361c1d6c472506709a53e2e949b3a78f26eeac9e22962008785176e69c86a7"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C",
        ),
        (
            "ir-s1-test-consumed-record-mismatch-"
            "8fa3c7eb973e66c32350d6712d8156306a0a5487615a26b560578a33bbe4327b"
        ): (
            "CONSUMED_RECORD_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553",
        ),
        (
            "ir-s1-test-identity-manifest-mismatch-"
            "4fd01a10d1830677a0a55f13ed1f7ac341b03fc5608f18fa34bacfe7402c9c5f"
        ): (
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
            "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E",
        ),
        (
            "ir-s1-test-job-reconciliation-nonconvergence-"
            "8071371af435102a9c4ba68f64a81f35b4e139de0c84b9cb00e57c20cadaaa42"
        ): (
            "JOB_RECONCILIATION_NONCONVERGENCE",
            "TERMINATE_AND_CLEANUP",
            "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E",
        ),
        (
            "ir-s1-test-mutable-backend-replacement-000000000-"
            "83c0ef8d60a544271a718dedf663f0ddd0ba2c56f93a9564704752e4f33ae410"
        ): (
            "MUTABLE_BACKEND_IDENTITY_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0",
        ),
        (
            "ir-s1-test-unexpected-evidence-artifact-"
            "a21581094b9e1115f831847050f1cf155ff57a2fc2352f3dd759bfa644c00ac8"
        ): (
            "UNEXPECTED_EVIDENCE_ARTIFACT",
            "PUBLISH_INVENTORY",
            "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16",
        ),
    }
    candidate_74_terminal_without_output_state_names = {
        "ir-s1-test-parent-death-0417220b4efe5029565e08eae2b596ae81c7b8f814e69e0ad02192e4a01a7268",
        "ir-s1-test-parent-death-after-barrier-b167c7c5952f08d934746171720acd477b9100214f0df7a2c2b6b468b2f9ed07",
        "ir-s1-test-parent-death-after-lease-dca9c6d2578389868a487c10c91a0451b105bdf017d16df685dd5e17d9560977",
        "ir-s1-test-parent-death-before-barrier-a4d474212c91ec63c6f11f6cce9141a495397034cbb971d6c42dd48c005a3973",
    }
    assert len(candidate_74_expected_containment_failures) == 8
    assert len(candidate_74_terminal_without_output_state_names) == 4
    candidate_76_expected_containment_failures = {
        (
            "ir-s1-test-authorization-file-mismatch-"
            "cebfe8df6f238362847b60124aca0d486b5970fe99b755372c296fb910faf0ae"
        ): (
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
            "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE",
        ),
        (
            "ir-s1-test-child-identity-replay-"
            "ff06db7b0b2a6a8ebf40cce0fdb01a9f9413bfb51753d066fed2ba59c1cbb3cc"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD",
        ),
        (
            "ir-s1-test-command-descriptor-mutation-"
            "f921caef9b02d99d6ee1448c370ff886864d085a8617e893ba0b39d4505e8363"
        ): (
            "BOUNDED_BROKER_FAILURE",
            "ORCHESTRATE_REHEARSAL",
            "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C",
        ),
        (
            "ir-s1-test-consumed-record-mismatch-"
            "678b2dc61077f3f391f029eae23aa0079f6bc1d882fb39b7faaf074a586ddaa9"
        ): (
            "CONSUMED_RECORD_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553",
        ),
        (
            "ir-s1-test-identity-manifest-mismatch-"
            "0648f9644236579162a8c814f5510d18661c022be044926ad5d85b01a3300f51"
        ): (
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
            "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E",
        ),
        (
            "ir-s1-test-job-reconciliation-nonconvergence-"
            "64d76c8c9ecf4b989f6ce2b69e8fba61f1b7a10c3e3bbc7bbc3dc1711ebcf8c9"
        ): (
            "JOB_RECONCILIATION_NONCONVERGENCE",
            "TERMINATE_AND_CLEANUP",
            "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E",
        ),
        (
            "ir-s1-test-mutable-backend-replacement-000000000-"
            "0798f0d653e9dd1d1cd38617e3f3eddf68d35e5c891aa43fc142c2f44c2b981a"
        ): (
            "MUTABLE_BACKEND_IDENTITY_MISMATCH",
            "ORCHESTRATE_REHEARSAL",
            "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0",
        ),
        (
            "ir-s1-test-unexpected-evidence-artifact-"
            "a8c60fbc7898ac7d8b2e84ffc774407684ae5d2fb7acb187ffacdec5c57b2c5e"
        ): (
            "UNEXPECTED_EVIDENCE_ARTIFACT",
            "PUBLISH_INVENTORY",
            "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16",
        ),
    }
    candidate_76_terminal_without_output_state_names = {
        "ir-s1-test-parent-death-1aff252fd5abcdc0066ed5dacbf8c33a96137d71974811ea13f769e328920125",
        "ir-s1-test-parent-death-after-barrier-cd2e900e297062fde556a47b5d9e264f33e523a4a1e0d376fb8214a8bc435c01",
        "ir-s1-test-parent-death-after-lease-8689fbb6ce7d10bdeba684222c3441450b96b30e7ef621c32bf0ba1ca89aa33c",
        "ir-s1-test-parent-death-before-barrier-494a86841cbb923a8eaf834d912656db814458f07593de951036ebd26fc16b91",
    }
    assert len(candidate_76_expected_containment_failures) == 8
    assert len(candidate_76_terminal_without_output_state_names) == 4
    for candidate in all_prior_namespaces:
        candidate_stat = candidate.lstat()
        assert not candidate.is_symlink()
        assert not candidate.is_junction()
        assert not getattr(candidate_stat, "st_file_attributes", 0) & 0x400
        assert stat.S_ISDIR(candidate_stat.st_mode)
        assert candidate.resolve(strict=True).parent == BOUNDARY_BASE.resolve(strict=True)
        children = sorted(candidate.iterdir())
        child_files: list[Path] = []
        child_directories: list[Path] = []
        for child in children:
            child_stat = child.lstat()
            assert not child.is_symlink()
            assert not child.is_junction()
            assert not getattr(child_stat, "st_file_attributes", 0) & 0x400
            if stat.S_ISREG(child_stat.st_mode):
                child_files.append(child)
            else:
                assert stat.S_ISDIR(child_stat.st_mode)
                child_directories.append(child)
        candidate_identities_path = candidate / "candidate-identities.json"
        if candidate_identities_path in child_files:
            candidate_identities = _read_json(candidate_identities_path)
            candidate_53_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 197_522,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_53_current_phase_sha256,
                }
            ]
            if len(candidate_53_current_phase_identities) == 1:
                assert not (candidate / "terminal.json").exists()
                failure = _read_json(candidate / "failure.json")
                assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v1"
                assert failure["status"] == "FAIL_SYNTHETIC"
                candidate_53_failure_namespaces.append(candidate)
                continue
            candidate_55_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 203_081,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_55_current_phase_sha256,
                }
            ]
            if len(candidate_55_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v1"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v6"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert (terminal["scenario"], terminal["terminal_reason"]) in {
                        (
                            "parent_death_before_barrier",
                            "COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED",
                        ),
                        ("stale_state", "STALE_STATE_REJECTED"),
                    }
                candidate_55_attempt_namespaces.append(candidate)
                continue
            candidate_56_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 206_571,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_56_current_phase_sha256,
                }
            ]
            if len(candidate_56_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v1"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v6"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert (candidate.name, terminal["scenario"], terminal["terminal_reason"]) in {
                        (
                            "ir-s1-test-mutate-then-throw-78878d24df0beb61e5d309dcbd0223b94f622f29a8a5ce6fb0c143caef499d13",
                            "mutate_then_throw",
                            "MUTATE_THEN_THROW_CONTAINED",
                        ),
                        (
                            "ir-s1-test-parent-death-before-barrier-797b826d02f22dd4319bedf1e6114573dc3977334fa6499fedfaaa1376bc337e",
                            "parent_death_before_barrier",
                            "COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED",
                        ),
                        (
                            "ir-s1-test-parent-death-after-barrier-e6d8c48a8ee81305cfb6a293596350e84a868f4c7bed80df44a802714ce1699f",
                            "parent_death_after_barrier",
                            "COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED",
                        ),
                        (
                            "ir-s1-test-stale-state-1843d58a068d7e0f55a8fd0d49ede75e915d0d954c934d169838f067dd14e149",
                            "stale_state",
                            "STALE_STATE_REJECTED",
                        ),
                    }
                candidate_56_attempt_namespaces.append(candidate)
                continue
            candidate_57_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 209_566,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_57_current_phase_sha256,
                }
            ]
            if len(candidate_57_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v1"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v6"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert (candidate.name, terminal["scenario"], terminal["terminal_reason"]) in {
                        (
                            "ir-s1-test-mutate-then-throw-5990c322762fc1369c00ec709ccf4fea41f582689877b43f6300828bdc4d30f2",
                            "mutate_then_throw",
                            "MUTATE_THEN_THROW_CONTAINED",
                        ),
                        (
                            "ir-s1-test-parent-death-before-barrier-c230852bcef45ee0a99ab050abb5a77f230a0b9a232da2435fe1d35e4a89b0f1",
                            "parent_death_before_barrier",
                            "COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED",
                        ),
                        (
                            "ir-s1-test-parent-death-after-barrier-1422f370f37631688790aea3522e144f2a9fff548c4af9ea9e6a272655bacef5",
                            "parent_death_after_barrier",
                            "COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED",
                        ),
                        (
                            "ir-s1-test-stale-state-98b2a53bec2bb9920b4c35b3c8c7b38a74d40b8fcdc7b568d646aaaaab4cc5df",
                            "stale_state",
                            "STALE_STATE_REJECTED",
                        ),
                    }
                candidate_57_attempt_namespaces.append(candidate)
                continue
            candidate_59_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 215_804,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_59_current_phase_sha256,
                }
            ]
            if len(candidate_59_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v2"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v6"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert (candidate.name, terminal["scenario"], terminal["terminal_reason"]) in {
                        (
                            "ir-s1-test-mutate-then-throw-eeb5e93934795de5a57ade4de10e99e61d63a356d2c85b3508c8a8820acedc0d",
                            "mutate_then_throw",
                            "MUTATE_THEN_THROW_CONTAINED",
                        ),
                        (
                            "ir-s1-test-parent-death-before-barrier-8ac8b62d9417024562cb669443681565dc78c4119075279047ea5f51eec5ab1a",
                            "parent_death_before_barrier",
                            "COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED",
                        ),
                        (
                            "ir-s1-test-parent-death-after-barrier-9f883f7c4f0b863baa403beee60e027e64318f2e7667a26db924ca8c8208243d",
                            "parent_death_after_barrier",
                            "COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED",
                        ),
                        (
                            "ir-s1-test-stale-state-d48ec0ce4a4e64da382443d838187fd4a4e9cbe9ac407c571bfc429ad228fea2",
                            "stale_state",
                            "STALE_STATE_REJECTED",
                        ),
                    }
                candidate_59_attempt_namespaces.append(candidate)
                continue
            candidate_60_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 217_674,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_60_current_phase_sha256,
                }
            ]
            if len(candidate_60_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                failure_present = failure_path.exists()
                terminal_present = terminal_path.exists()
                assert not (failure_present and terminal_present)
                expected_terminal_names = {item[0] for item in candidate_60_expected_terminals}
                if not failure_present and not terminal_present:
                    assert candidate.name in candidate_60_incomplete_state_names
                elif failure_present:
                    assert candidate.name not in candidate_60_incomplete_state_names
                    assert candidate.name not in expected_terminal_names
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v2"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                else:
                    assert candidate.name not in candidate_60_incomplete_state_names
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v6"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert (
                        candidate.name,
                        terminal["scenario"],
                        terminal["terminal_reason"],
                    ) in candidate_60_expected_terminals
                candidate_60_attempt_namespaces.append(candidate)
                continue
            candidate_62_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 223_526,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_62_current_phase_sha256,
                }
            ]
            if len(candidate_62_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                output_manifest_path = candidate / "rehearsal-output-manifest.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    assert not output_manifest_path.exists()
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v2"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                    assert failure["mode"] == "REHEARSE_TOOL"
                    diagnostic = failure["failure_diagnostic"]
                    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
                    if candidate.name in candidate_62_expected_containment_failures:
                        assert (
                            failure["detail"],
                            diagnostic["stage"],
                            diagnostic["exception_message_sha256"],
                        ) == candidate_62_expected_containment_failures[candidate.name]
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v7"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert output_manifest_path.exists() is (
                        candidate.name not in candidate_62_terminal_without_output_state_names
                    )
                candidate_62_attempt_namespaces.append(candidate)
                continue
            candidate_64_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 225_854,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_64_current_phase_sha256,
                }
            ]
            if len(candidate_64_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                output_manifest_path = candidate / "rehearsal-output-manifest.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    assert not output_manifest_path.exists()
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v3"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                    assert failure["mode"] == "REHEARSE_TOOL"
                    diagnostic = failure["failure_diagnostic"]
                    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
                    if candidate.name in candidate_64_expected_containment_failures:
                        assert (
                            failure["detail"],
                            diagnostic["stage"],
                            diagnostic["exception_message_sha256"],
                        ) == candidate_64_expected_containment_failures[candidate.name]
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v8"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert output_manifest_path.exists() is (
                        candidate.name not in candidate_64_terminal_without_output_state_names
                    )
                candidate_64_attempt_namespaces.append(candidate)
                continue
            candidate_65_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 230_092,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_65_current_phase_sha256,
                }
            ]
            if len(candidate_65_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                output_manifest_path = candidate / "rehearsal-output-manifest.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    assert not output_manifest_path.exists()
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v3"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                    assert failure["mode"] == "REHEARSE_TOOL"
                    diagnostic = failure["failure_diagnostic"]
                    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
                    if candidate.name in candidate_65_expected_containment_failures:
                        assert (
                            failure["detail"],
                            diagnostic["stage"],
                            diagnostic["exception_message_sha256"],
                        ) == candidate_65_expected_containment_failures[candidate.name]
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v8"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert output_manifest_path.exists() is (
                        candidate.name not in candidate_65_terminal_without_output_state_names
                    )
                candidate_65_attempt_namespaces.append(candidate)
                continue
            candidate_66_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 231_631,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_66_current_phase_sha256,
                }
            ]
            if len(candidate_66_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                output_manifest_path = candidate / "rehearsal-output-manifest.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    assert not output_manifest_path.exists()
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v3"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                    assert failure["mode"] == "REHEARSE_TOOL"
                    diagnostic = failure["failure_diagnostic"]
                    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
                    if candidate.name in candidate_66_expected_containment_failures:
                        assert (
                            failure["detail"],
                            diagnostic["stage"],
                            diagnostic["exception_message_sha256"],
                        ) == candidate_66_expected_containment_failures[candidate.name]
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v8"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert output_manifest_path.exists() is (
                        candidate.name not in candidate_66_terminal_without_output_state_names
                    )
                candidate_66_attempt_namespaces.append(candidate)
                continue
            candidate_67_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 234_958,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_67_current_phase_sha256,
                }
            ]
            if len(candidate_67_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                output_manifest_path = candidate / "rehearsal-output-manifest.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    assert not output_manifest_path.exists()
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v3"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                    assert failure["mode"] == "REHEARSE_TOOL"
                    diagnostic = failure["failure_diagnostic"]
                    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
                    if candidate.name in candidate_67_expected_containment_failures:
                        assert (
                            failure["detail"],
                            diagnostic["stage"],
                            diagnostic["exception_message_sha256"],
                        ) == candidate_67_expected_containment_failures[candidate.name]
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v8"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert output_manifest_path.exists() is (
                        candidate.name not in candidate_67_terminal_without_output_state_names
                    )
                candidate_67_attempt_namespaces.append(candidate)
                continue
            candidate_68_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 236_567,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_68_current_phase_sha256,
                }
            ]
            if len(candidate_68_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                output_manifest_path = candidate / "rehearsal-output-manifest.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    assert not output_manifest_path.exists()
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v3"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                    assert failure["mode"] == "REHEARSE_TOOL"
                    diagnostic = failure["failure_diagnostic"]
                    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
                    if candidate.name in candidate_68_expected_containment_failures:
                        assert (
                            failure["detail"],
                            diagnostic["stage"],
                            diagnostic["exception_message_sha256"],
                        ) == candidate_68_expected_containment_failures[candidate.name]
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v8"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert output_manifest_path.exists() is (
                        candidate.name not in candidate_68_terminal_without_output_state_names
                    )
                candidate_68_attempt_namespaces.append(candidate)
                continue
            candidate_69_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 237_786,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_69_current_phase_sha256,
                }
            ]
            if len(candidate_69_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                output_manifest_path = candidate / "rehearsal-output-manifest.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    assert not output_manifest_path.exists()
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v3"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                    assert failure["mode"] == "REHEARSE_TOOL"
                    diagnostic = failure["failure_diagnostic"]
                    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
                    if candidate.name in candidate_69_expected_containment_failures:
                        assert (
                            failure["detail"],
                            diagnostic["stage"],
                            diagnostic["exception_message_sha256"],
                        ) == candidate_69_expected_containment_failures[candidate.name]
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v8"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert output_manifest_path.exists() is (
                        candidate.name not in candidate_69_terminal_without_output_state_names
                    )
                candidate_69_attempt_namespaces.append(candidate)
                continue
            candidate_70_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 240_763,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_70_current_phase_sha256,
                }
            ]
            if len(candidate_70_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                output_manifest_path = candidate / "rehearsal-output-manifest.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    assert not output_manifest_path.exists()
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v3"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                    assert failure["mode"] == "REHEARSE_TOOL"
                    diagnostic = failure["failure_diagnostic"]
                    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
                    if candidate.name in candidate_70_expected_containment_failures:
                        assert (
                            failure["detail"],
                            diagnostic["stage"],
                            diagnostic["exception_message_sha256"],
                        ) == candidate_70_expected_containment_failures[candidate.name]
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v8"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert output_manifest_path.exists() is (
                        candidate.name not in candidate_70_terminal_without_output_state_names
                    )
                candidate_70_attempt_namespaces.append(candidate)
                continue
            candidate_74_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 247_704,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_74_current_phase_sha256,
                }
            ]
            if len(candidate_74_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                output_manifest_path = candidate / "rehearsal-output-manifest.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    assert not output_manifest_path.exists()
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v3"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                    assert failure["mode"] == "REHEARSE_TOOL"
                    diagnostic = failure["failure_diagnostic"]
                    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
                    if candidate.name in candidate_74_expected_containment_failures:
                        assert (
                            failure["detail"],
                            diagnostic["stage"],
                            diagnostic["exception_message_sha256"],
                        ) == candidate_74_expected_containment_failures[candidate.name]
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v8"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert output_manifest_path.exists() is (
                        candidate.name not in candidate_74_terminal_without_output_state_names
                    )
                candidate_74_attempt_namespaces.append(candidate)
                continue
            candidate_76_current_phase_identities = [
                identity
                for identity in candidate_identities["governing_identities"]
                if identity
                == {
                    "byte_count": 255_127,
                    "canonical_path": "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md",
                    "path_scope": "PROJECT_ROOT",
                    "role": "CURRENT_PHASE",
                    "sha256": candidate_76_current_phase_sha256,
                }
            ]
            if len(candidate_76_current_phase_identities) == 1:
                assert not child_directories
                failure_path = candidate / "failure.json"
                terminal_path = candidate / "terminal.json"
                output_manifest_path = candidate / "rehearsal-output-manifest.json"
                assert failure_path.exists() is not terminal_path.exists()
                if failure_path.exists():
                    assert not output_manifest_path.exists()
                    failure = _read_json(failure_path)
                    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v3"
                    assert failure["status"] == "FAIL_SYNTHETIC"
                    assert failure["mode"] == "REHEARSE_TOOL"
                    diagnostic = failure["failure_diagnostic"]
                    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
                    if candidate.name in candidate_76_expected_containment_failures:
                        assert (
                            failure["detail"],
                            diagnostic["stage"],
                            diagnostic["exception_message_sha256"],
                        ) == candidate_76_expected_containment_failures[candidate.name]
                else:
                    terminal = _read_json(terminal_path)
                    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v8"
                    assert terminal["status"] == "PASS_SYNTHETIC"
                    assert terminal["job_terminated"] is True
                    assert output_manifest_path.exists() is (
                        candidate.name not in candidate_76_terminal_without_output_state_names
                    )
                candidate_76_attempt_namespaces.append(candidate)
                continue
        if tuple(child.name for child in child_files) == preserved_failure_file_names and tuple(
            child.name for child in child_directories
        ) == ("synthetic-destination",):
            assert not list(child_directories[0].iterdir())
            stop_request = _read_json(candidate / "stop-request.json")
            stop_request_schema = stop_request["schema"]
            assert stop_request_schema in preserved_failure_namespaces
            if stop_request_schema == "mrie.ir_s1_stop_request.v1":
                assert set(stop_request) == {
                    "authorization_payload_sha256",
                    "reason",
                    "schema",
                    "slot_token",
                }
            else:
                assert set(stop_request) == {
                    "authorization_payload_sha256",
                    "failure_diagnostic",
                    "reason",
                    "schema",
                    "slot_token",
                }
                assert stop_request["failure_diagnostic"]["schema"] == (
                    "mrie.ir_s1_coordinator_failure_diagnostic.v1"
                )
            preserved_failure_namespaces[stop_request_schema].append(candidate)
            continue
        candidate_file_names = tuple(child.name for child in child_files)
        if not child_directories and candidate_file_names in {
            candidate_43_common_file_names,
            candidate_43_stale_file_names,
        }:
            stop_request = _read_json(candidate / "stop-request.json")
            assert stop_request["schema"] == "mrie.ir_s1_stop_request.v2"
            request = _read_json(candidate / "request.json")
            scenario = request["authorization"]["authorization_payload"]["scenario"]
            if candidate.name == candidate_49_failure_state_name:
                assert candidate_file_names == candidate_43_common_file_names
                assert scenario == "mutable_backend_replacement"
                candidate_49_failure_namespaces.append(candidate)
                continue
            assert (candidate_file_names == candidate_43_stale_file_names) is (
                scenario == "stale_state"
            )
            candidate_43_failure_namespaces.append(candidate)
            continue
        assert not child_directories
        for child in child_files:
            assert child.suffix == ".json"
            assert child.name == child.name.lower()
        prior_namespaces.append(candidate)
        request = _read_json(candidate / "request.json")
        payload = request["authorization"]["authorization_payload"]
        rehearsal_id = payload["authorization_id"]
        scenario = payload["scenario"]
        assert rehearsal_id.startswith("ir-s1-test-")
        assert candidate == _state_root(rehearsal_id, scenario)
        terminal_path = candidate / "terminal.json"
        if terminal_path.exists():
            terminal = _read_json(terminal_path)
            _assert_common_terminal(candidate, terminal, scenario)
            _assert_output_slot_claims(candidate, terminal)
            _assert_record_contract_and_authorization(candidate)
            if scenario == "parent_death" or scenario not in {
                case[0] for case in PARENT_DEATH_CASES
            }:
                _assert_lease_chain(candidate, scenario)
            if scenario in {case[0] for case in PARENT_DEATH_CASES}:
                fake_disposition = (
                    "NO_INSTANCES_CREATED"
                    if scenario == "parent_death_before_barrier"
                    else "EXACT_INSTANCES_REMOVED"
                )
                _assert_cleanup_evidence(
                    candidate,
                    scenario=scenario,
                    fake_disposition=fake_disposition,
                    fake_remaining=0,
                    cleanup_writer="BROKER_AFTER_COORDINATOR_LOSS",
                )
            _assert_evidence_inventory(candidate, terminal)
            output_manifest = candidate / "rehearsal-output-manifest.json"
            if output_manifest.exists():
                _assert_output_manifest(
                    candidate,
                    output_manifest.read_bytes() + b"\n",
                )
        else:
            assert scenario in BOUNDED_FAILURE_SCENARIOS
            _assert_bounded_failure(candidate, scenario, BOUNDED_FAILURE_DETAILS[scenario])
            cleanup_writer = (
                "COORDINATOR"
                if scenario == "unexpected_evidence_artifact"
                else "COORDINATOR_AFTER_FAILURE"
            )
            _assert_local_cleanup_evidence(candidate, cleanup_writer)
        for evidence_path in candidate.glob("*.json"):
            record = _read_json(evidence_path)
            for key in ("broker_pid", "coordinator_pid", "process_id"):
                if key in record:
                    _wait_for_process_exit(int(record[key]), timeout=0)

    aggregate_contracts = {
        "mrie.ir_s1_stop_request.v1": (
            596_618,
            "767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77",
        ),
        "mrie.ir_s1_stop_request.v2": (
            622_248,
            "D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8",
        ),
    }
    for stop_request_schema, (expected_bytes, expected_sha256) in aggregate_contracts.items():
        failure_namespaces = preserved_failure_namespaces[stop_request_schema]
        assert failure_namespaces
        failure_manifest = []
        for candidate in sorted(failure_namespaces):
            for evidence_path in sorted(candidate.glob("*.json")):
                evidence_bytes = evidence_path.read_bytes()
                failure_manifest.append(
                    {
                        "path": f"{candidate.name}/{evidence_path.name}",
                        "bytes": len(evidence_bytes),
                        "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                    }
                )
        failure_manifest_bytes = json.dumps(
            failure_manifest,
            separators=(",", ":"),
        ).encode("utf-8")
        assert len(failure_namespaces) == 49
        assert len(failure_manifest) == 294
        assert sum(item["bytes"] for item in failure_manifest) == expected_bytes
        assert len(failure_manifest_bytes) == 64_877
        assert hashlib.sha256(failure_manifest_bytes).hexdigest().upper() == expected_sha256

    candidate_43_manifest = []
    candidate_43_common_roots = 0
    candidate_43_stale_roots = 0
    for candidate in sorted(candidate_43_failure_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        evidence_names = tuple(path.name for path in evidence_paths)
        if evidence_names == candidate_43_common_file_names:
            candidate_43_common_roots += 1
        else:
            assert evidence_names == candidate_43_stale_file_names
            candidate_43_stale_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_43_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_43_manifest_bytes = json.dumps(
        candidate_43_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_43_failure_namespaces) == 49
    assert candidate_43_common_roots == 48
    assert candidate_43_stale_roots == 1
    assert len(candidate_43_manifest) == 491
    assert sum(item["bytes"] for item in candidate_43_manifest) == 1_640_880
    assert len(candidate_43_manifest_bytes) == 107_813
    assert hashlib.sha256(candidate_43_manifest_bytes).hexdigest().upper() == (
        "0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA"
    )

    candidate_49_manifest = []
    assert len(candidate_49_failure_namespaces) == 1
    assert candidate_49_failure_namespaces[0].name == candidate_49_failure_state_name
    for evidence_path in sorted(candidate_49_failure_namespaces[0].glob("*.json")):
        evidence_bytes = evidence_path.read_bytes()
        candidate_49_manifest.append(
            {
                "path": f"{candidate_49_failure_state_name}/{evidence_path.name}",
                "bytes": len(evidence_bytes),
                "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
            }
        )
    candidate_49_manifest_bytes = json.dumps(
        candidate_49_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_49_manifest) == 10
    assert sum(item["bytes"] for item in candidate_49_manifest) == 33_608
    assert len(candidate_49_manifest_bytes) == 2_357
    assert hashlib.sha256(candidate_49_manifest_bytes).hexdigest().upper() == (
        "D13B7EADD5B3F8713C08EE148030A26078B6CCB78C30B855BBA190B224A215C0"
    )

    candidate_53_manifest = []
    for candidate in sorted(candidate_53_failure_namespaces):
        pending_directories = [candidate]
        evidence_paths: list[Path] = []
        directory_paths: list[Path] = []
        while pending_directories:
            directory = pending_directories.pop()
            for evidence_path in sorted(directory.iterdir()):
                evidence_stat = evidence_path.lstat()
                assert not evidence_path.is_symlink()
                assert not evidence_path.is_junction()
                assert not getattr(evidence_stat, "st_file_attributes", 0) & 0x400
                if stat.S_ISDIR(evidence_stat.st_mode):
                    directory_paths.append(evidence_path)
                    pending_directories.append(evidence_path)
                else:
                    assert stat.S_ISREG(evidence_stat.st_mode)
                    evidence_paths.append(evidence_path)
        expected_directory_paths = (
            ("process-temp", "synthetic-destination")
            if candidate.name == candidate_53_parent_death_before_barrier_state_name
            else ()
        )
        assert (
            tuple(sorted(path.relative_to(candidate).as_posix() for path in directory_paths))
            == expected_directory_paths
        )
        for evidence_path in sorted(
            evidence_paths,
            key=lambda path: path.relative_to(candidate).as_posix(),
        ):
            evidence_bytes = evidence_path.read_bytes()
            relative_path = evidence_path.relative_to(candidate).as_posix()
            candidate_53_manifest.append(
                {
                    "path": f"{candidate.name}/{relative_path}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_53_manifest_bytes = json.dumps(
        candidate_53_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_53_failure_namespaces) == 49
    assert len(candidate_53_manifest) == 585
    assert sum(item["bytes"] for item in candidate_53_manifest) == 1_675_458
    assert len(candidate_53_manifest_bytes) == 127_850
    assert hashlib.sha256(candidate_53_manifest_bytes).hexdigest().upper() == (
        "66674DA1D7FCE607B23CF09BC13854D4D730B17016AAFA61B4EECF4EAAE4F0EB"
    )

    candidate_55_manifest = []
    candidate_55_failure_roots = 0
    candidate_55_terminal_roots = 0
    for candidate in sorted(candidate_55_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_path = candidate / "failure.json"
        terminal_path = candidate / "terminal.json"
        assert failure_path.exists() is not terminal_path.exists()
        if failure_path.exists():
            candidate_55_failure_roots += 1
        else:
            candidate_55_terminal_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_55_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_55_manifest_bytes = json.dumps(
        candidate_55_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_55_attempt_namespaces) == 49
    assert candidate_55_failure_roots == 47
    assert candidate_55_terminal_roots == 2
    assert len(candidate_55_manifest) == 727
    assert sum(item["bytes"] for item in candidate_55_manifest) == 2_686_709
    assert len(candidate_55_manifest_bytes) == 159_457
    assert hashlib.sha256(candidate_55_manifest_bytes).hexdigest().upper() == (
        "63CDB8D4166C3AFEB6C8F2ADB308A017BC88789F9BF183C66780A92FD4062736"
    )

    candidate_56_manifest = []
    candidate_56_failure_roots = 0
    candidate_56_terminal_roots = 0
    for candidate in sorted(candidate_56_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_path = candidate / "failure.json"
        terminal_path = candidate / "terminal.json"
        assert failure_path.exists() is not terminal_path.exists()
        if failure_path.exists():
            candidate_56_failure_roots += 1
        else:
            candidate_56_terminal_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_56_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_56_manifest_bytes = json.dumps(
        candidate_56_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_56_attempt_namespaces) == 49
    assert candidate_56_failure_roots == 45
    assert candidate_56_terminal_roots == 4
    assert len(candidate_56_manifest) == 909
    assert sum(item["bytes"] for item in candidate_56_manifest) == 3_528_563
    assert len(candidate_56_manifest_bytes) == 200_080
    assert hashlib.sha256(candidate_56_manifest_bytes).hexdigest().upper() == (
        "7E9898D97116E4E110B2D74C8799518C5A07B501E09740FF8247F4D79D6F6F4F"
    )

    candidate_57_manifest = []
    candidate_57_failure_roots = 0
    candidate_57_terminal_roots = 0
    for candidate in sorted(candidate_57_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_path = candidate / "failure.json"
        terminal_path = candidate / "terminal.json"
        assert failure_path.exists() is not terminal_path.exists()
        if failure_path.exists():
            candidate_57_failure_roots += 1
        else:
            candidate_57_terminal_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_57_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_57_manifest_bytes = json.dumps(
        candidate_57_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_57_attempt_namespaces) == 49
    assert candidate_57_failure_roots == 45
    assert candidate_57_terminal_roots == 4
    assert len(candidate_57_manifest) == 1_165
    assert sum(item["bytes"] for item in candidate_57_manifest) == 4_200_161
    assert len(candidate_57_manifest_bytes) == 257_582
    assert hashlib.sha256(candidate_57_manifest_bytes).hexdigest().upper() == (
        "D1D29BC748653266264D4FF22DBCD6C4B909CC18C46F41E4BABD99825BBC0312"
    )

    candidate_59_manifest = []
    candidate_59_failure_roots = 0
    candidate_59_terminal_roots = 0
    for candidate in sorted(candidate_59_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_path = candidate / "failure.json"
        terminal_path = candidate / "terminal.json"
        assert failure_path.exists() is not terminal_path.exists()
        if failure_path.exists():
            candidate_59_failure_roots += 1
        else:
            candidate_59_terminal_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_59_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_59_manifest_bytes = json.dumps(
        candidate_59_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_59_attempt_namespaces) == 49
    assert candidate_59_failure_roots == 45
    assert candidate_59_terminal_roots == 4
    assert len(candidate_59_manifest) == 1_185
    assert sum(item["bytes"] for item in candidate_59_manifest) == 4_242_876
    assert len(candidate_59_manifest_bytes) == 262_030
    assert hashlib.sha256(candidate_59_manifest_bytes).hexdigest().upper() == (
        "6D59103C8624724B9A57BE9A94C9715685CDF01DE4C7430E5FC09DB63F751C0D"
    )

    candidate_60_manifest = []
    candidate_60_failure_roots = 0
    candidate_60_terminal_roots = 0
    candidate_60_incomplete_roots = 0
    for candidate in sorted(candidate_60_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        assert not (failure_present and terminal_present)
        if failure_present:
            candidate_60_failure_roots += 1
        elif terminal_present:
            candidate_60_terminal_roots += 1
        else:
            assert candidate.name in candidate_60_incomplete_state_names
            candidate_60_incomplete_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_60_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_60_manifest_bytes = json.dumps(
        candidate_60_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_60_attempt_namespaces) == 49
    assert candidate_60_failure_roots == 32
    assert candidate_60_terminal_roots == 15
    assert candidate_60_incomplete_roots == 2
    assert len(candidate_60_manifest) == 1_233
    assert sum(item["bytes"] for item in candidate_60_manifest) == 4_436_611
    assert len(candidate_60_manifest_bytes) == 273_022
    assert hashlib.sha256(candidate_60_manifest_bytes).hexdigest().upper() == (
        "21B910FDC05FDD5611D139AEEB861D3978500461FF058B9A2B4B1098FB0F9A2D"
    )

    candidate_62_manifest = []
    candidate_62_failure_roots = 0
    candidate_62_terminal_roots = 0
    candidate_62_terminal_output_present_roots = 0
    candidate_62_terminal_output_absent_roots = 0
    candidate_62_expected_containment_roots = 0
    for candidate in sorted(candidate_62_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        output_present = (candidate / "rehearsal-output-manifest.json").exists()
        assert failure_present is not terminal_present
        if failure_present:
            assert not output_present
            candidate_62_failure_roots += 1
            if candidate.name in candidate_62_expected_containment_failures:
                candidate_62_expected_containment_roots += 1
        else:
            candidate_62_terminal_roots += 1
            if output_present:
                candidate_62_terminal_output_present_roots += 1
            else:
                candidate_62_terminal_output_absent_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_62_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_62_manifest_bytes = json.dumps(
        candidate_62_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_62_attempt_namespaces) == 48
    assert candidate_62_failure_roots == 19
    assert candidate_62_terminal_roots == 29
    assert candidate_62_terminal_output_present_roots == 17
    assert candidate_62_terminal_output_absent_roots == 12
    assert candidate_62_expected_containment_roots == 6
    assert len(candidate_62_manifest) == 1_318
    assert sum(item["bytes"] for item in candidate_62_manifest) == 5_353_375
    assert len(candidate_62_manifest_bytes) == 293_138
    assert hashlib.sha256(candidate_62_manifest_bytes).hexdigest().upper() == (
        "1DFB0E5191B70F2F05ACBD47C97DC0759A5C230DDF1055140654B4C5182A98FA"
    )

    candidate_64_manifest = []
    candidate_64_failure_roots = 0
    candidate_64_terminal_roots = 0
    candidate_64_terminal_output_present_roots = 0
    candidate_64_terminal_output_absent_roots = 0
    candidate_64_expected_containment_roots = 0
    for candidate in sorted(candidate_64_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        output_present = (candidate / "rehearsal-output-manifest.json").exists()
        assert failure_present is not terminal_present
        if failure_present:
            assert not output_present
            candidate_64_failure_roots += 1
            if candidate.name in candidate_64_expected_containment_failures:
                candidate_64_expected_containment_roots += 1
        else:
            candidate_64_terminal_roots += 1
            if output_present:
                candidate_64_terminal_output_present_roots += 1
            else:
                candidate_64_terminal_output_absent_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_64_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_64_manifest_bytes = json.dumps(
        candidate_64_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_64_attempt_namespaces) == 48
    assert candidate_64_failure_roots == 18
    assert candidate_64_terminal_roots == 30
    assert candidate_64_terminal_output_present_roots == 26
    assert candidate_64_terminal_output_absent_roots == 4
    assert candidate_64_expected_containment_roots == 7
    assert len(candidate_64_manifest) == 1_284
    assert sum(item["bytes"] for item in candidate_64_manifest) == 4_680_274
    assert len(candidate_64_manifest_bytes) == 284_549
    assert hashlib.sha256(candidate_64_manifest_bytes).hexdigest().upper() == (
        "F74FB67E039B928B57FAE62EABC06F8FC403138CB770B3B20208228C4130DD0F"
    )

    candidate_65_manifest = []
    candidate_65_failure_roots = 0
    candidate_65_terminal_roots = 0
    candidate_65_terminal_output_present_roots = 0
    candidate_65_terminal_output_absent_roots = 0
    candidate_65_expected_containment_roots = 0
    for candidate in sorted(candidate_65_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        output_present = (candidate / "rehearsal-output-manifest.json").exists()
        assert failure_present is not terminal_present
        if failure_present:
            assert not output_present
            candidate_65_failure_roots += 1
            if candidate.name in candidate_65_expected_containment_failures:
                candidate_65_expected_containment_roots += 1
        else:
            candidate_65_terminal_roots += 1
            if output_present:
                candidate_65_terminal_output_present_roots += 1
            else:
                candidate_65_terminal_output_absent_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_65_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_65_manifest_bytes = json.dumps(
        candidate_65_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_65_attempt_namespaces) == 48
    assert candidate_65_failure_roots == 12
    assert candidate_65_terminal_roots == 36
    assert candidate_65_terminal_output_present_roots == 32
    assert candidate_65_terminal_output_absent_roots == 4
    assert candidate_65_expected_containment_roots == 7
    assert len(candidate_65_manifest) == 1_345
    assert sum(item["bytes"] for item in candidate_65_manifest) == 4_826_860
    assert len(candidate_65_manifest_bytes) == 297_613
    assert hashlib.sha256(candidate_65_manifest_bytes).hexdigest().upper() == (
        "CB999660100026E5702B72B289CA728E831A10B8D47B6D48D0FDAB9417AF6F9D"
    )

    candidate_66_manifest = []
    candidate_66_failure_roots = 0
    candidate_66_terminal_roots = 0
    candidate_66_terminal_output_present_roots = 0
    candidate_66_terminal_output_absent_roots = 0
    candidate_66_expected_containment_roots = 0
    for candidate in sorted(candidate_66_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        output_present = (candidate / "rehearsal-output-manifest.json").exists()
        assert failure_present is not terminal_present
        if failure_present:
            assert not output_present
            candidate_66_failure_roots += 1
            if candidate.name in candidate_66_expected_containment_failures:
                candidate_66_expected_containment_roots += 1
        else:
            candidate_66_terminal_roots += 1
            if output_present:
                candidate_66_terminal_output_present_roots += 1
            else:
                candidate_66_terminal_output_absent_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_66_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_66_manifest_bytes = json.dumps(
        candidate_66_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_66_attempt_namespaces) == 48
    assert candidate_66_failure_roots == 9
    assert candidate_66_terminal_roots == 39
    assert candidate_66_terminal_output_present_roots == 35
    assert candidate_66_terminal_output_absent_roots == 4
    assert candidate_66_expected_containment_roots == 8
    assert len(candidate_66_manifest) == 1_358
    assert sum(item["bytes"] for item in candidate_66_manifest) == 4_885_180
    assert len(candidate_66_manifest_bytes) == 300_643
    assert hashlib.sha256(candidate_66_manifest_bytes).hexdigest().upper() == (
        "5CB63A1968AF956E801E4DA7BDB93EE016FAF8B77CE25223D12AD598B39C97DB"
    )

    candidate_67_manifest = []
    candidate_67_failure_roots = 0
    candidate_67_terminal_roots = 0
    candidate_67_terminal_output_present_roots = 0
    candidate_67_terminal_output_absent_roots = 0
    candidate_67_expected_containment_roots = 0
    for candidate in sorted(candidate_67_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        output_present = (candidate / "rehearsal-output-manifest.json").exists()
        assert failure_present is not terminal_present
        if failure_present:
            assert not output_present
            candidate_67_failure_roots += 1
            if candidate.name in candidate_67_expected_containment_failures:
                candidate_67_expected_containment_roots += 1
        else:
            candidate_67_terminal_roots += 1
            if output_present:
                candidate_67_terminal_output_present_roots += 1
            else:
                candidate_67_terminal_output_absent_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_67_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_67_manifest_bytes = json.dumps(
        candidate_67_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_67_attempt_namespaces) == 48
    assert candidate_67_failure_roots == 8
    assert candidate_67_terminal_roots == 40
    assert candidate_67_terminal_output_present_roots == 36
    assert candidate_67_terminal_output_absent_roots == 4
    assert candidate_67_expected_containment_roots == 8
    assert len(candidate_67_manifest) == 1_361
    assert sum(item["bytes"] for item in candidate_67_manifest) == 4_909_771
    assert len(candidate_67_manifest_bytes) == 301_341
    assert hashlib.sha256(candidate_67_manifest_bytes).hexdigest().upper() == (
        "6AC307AFD6D5E4FEB4F8AC7F4ED37B1576CC573C5718A1A23FDAFDD623F97755"
    )

    candidate_68_manifest = []
    candidate_68_failure_roots = 0
    candidate_68_terminal_roots = 0
    candidate_68_terminal_output_present_roots = 0
    candidate_68_terminal_output_absent_roots = 0
    candidate_68_expected_containment_roots = 0
    for candidate in sorted(candidate_68_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        output_present = (candidate / "rehearsal-output-manifest.json").exists()
        assert failure_present is not terminal_present
        if failure_present:
            assert not output_present
            candidate_68_failure_roots += 1
            if candidate.name in candidate_68_expected_containment_failures:
                candidate_68_expected_containment_roots += 1
        else:
            candidate_68_terminal_roots += 1
            if output_present:
                candidate_68_terminal_output_present_roots += 1
            else:
                candidate_68_terminal_output_absent_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_68_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_68_manifest_bytes = json.dumps(
        candidate_68_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_68_attempt_namespaces) == 48
    assert candidate_68_failure_roots == 8
    assert candidate_68_terminal_roots == 40
    assert candidate_68_terminal_output_present_roots == 36
    assert candidate_68_terminal_output_absent_roots == 4
    assert candidate_68_expected_containment_roots == 8
    assert len(candidate_68_manifest) == 1_360
    assert sum(item["bytes"] for item in candidate_68_manifest) == 4_908_070
    assert len(candidate_68_manifest_bytes) == 301_105
    assert hashlib.sha256(candidate_68_manifest_bytes).hexdigest().upper() == (
        "71F7EEED716BDE4BEAA76E39F2273947C1F446354CCB300896429B574AEDA9E8"
    )

    candidate_69_manifest = []
    candidate_69_failure_roots = 0
    candidate_69_terminal_roots = 0
    candidate_69_terminal_output_present_roots = 0
    candidate_69_terminal_output_absent_roots = 0
    candidate_69_expected_containment_roots = 0
    for candidate in sorted(candidate_69_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        output_present = (candidate / "rehearsal-output-manifest.json").exists()
        assert failure_present is not terminal_present
        if failure_present:
            assert not output_present
            candidate_69_failure_roots += 1
            if candidate.name in candidate_69_expected_containment_failures:
                candidate_69_expected_containment_roots += 1
        else:
            candidate_69_terminal_roots += 1
            if output_present:
                candidate_69_terminal_output_present_roots += 1
            else:
                candidate_69_terminal_output_absent_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_69_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_69_manifest_bytes = json.dumps(
        candidate_69_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_69_attempt_namespaces) == 48
    assert candidate_69_failure_roots == 8
    assert candidate_69_terminal_roots == 40
    assert candidate_69_terminal_output_present_roots == 36
    assert candidate_69_terminal_output_absent_roots == 4
    assert candidate_69_expected_containment_roots == 8
    assert len(candidate_69_manifest) == 1_361
    assert sum(item["bytes"] for item in candidate_69_manifest) == 4_909_751
    assert len(candidate_69_manifest_bytes) == 301_341
    assert hashlib.sha256(candidate_69_manifest_bytes).hexdigest().upper() == (
        "F80613D273358CBCB00393033A8525B47A6D4048002EA0684FD995B88491DDCC"
    )

    candidate_70_manifest = []
    candidate_70_failure_roots = 0
    candidate_70_terminal_roots = 0
    candidate_70_terminal_output_present_roots = 0
    candidate_70_terminal_output_absent_roots = 0
    candidate_70_expected_containment_roots = 0
    for candidate in sorted(candidate_70_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        output_present = (candidate / "rehearsal-output-manifest.json").exists()
        assert failure_present is not terminal_present
        if failure_present:
            assert not output_present
            candidate_70_failure_roots += 1
            if candidate.name in candidate_70_expected_containment_failures:
                candidate_70_expected_containment_roots += 1
        else:
            candidate_70_terminal_roots += 1
            if output_present:
                candidate_70_terminal_output_present_roots += 1
            else:
                candidate_70_terminal_output_absent_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_70_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_70_manifest_bytes = json.dumps(
        candidate_70_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_70_attempt_namespaces) == 48
    assert candidate_70_failure_roots == 8
    assert candidate_70_terminal_roots == 40
    assert candidate_70_terminal_output_present_roots == 36
    assert candidate_70_terminal_output_absent_roots == 4
    assert candidate_70_expected_containment_roots == 8
    assert len(candidate_70_manifest) == 1_361
    assert sum(item["bytes"] for item in candidate_70_manifest) == 4_909_780
    assert len(candidate_70_manifest_bytes) == 301_341
    assert hashlib.sha256(candidate_70_manifest_bytes).hexdigest().upper() == (
        "B62B5DE5F47CF17566982DD061247AE45BAC1BCFDDB504CD4417C894F8225EA8"
    )

    candidate_74_manifest = []
    candidate_74_failure_roots = 0
    candidate_74_terminal_roots = 0
    candidate_74_terminal_output_present_roots = 0
    candidate_74_terminal_output_absent_roots = 0
    candidate_74_expected_containment_roots = 0
    for candidate in sorted(candidate_74_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        output_present = (candidate / "rehearsal-output-manifest.json").exists()
        assert failure_present is not terminal_present
        if failure_present:
            assert not output_present
            candidate_74_failure_roots += 1
            if candidate.name in candidate_74_expected_containment_failures:
                candidate_74_expected_containment_roots += 1
        else:
            candidate_74_terminal_roots += 1
            if output_present:
                candidate_74_terminal_output_present_roots += 1
            else:
                candidate_74_terminal_output_absent_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_74_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_74_manifest_bytes = json.dumps(
        candidate_74_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_74_attempt_namespaces) == 48
    assert candidate_74_failure_roots == 8
    assert candidate_74_terminal_roots == 40
    assert candidate_74_terminal_output_present_roots == 36
    assert candidate_74_terminal_output_absent_roots == 4
    assert candidate_74_expected_containment_roots == 8
    assert len(candidate_74_manifest) == 1_361
    assert sum(item["bytes"] for item in candidate_74_manifest) == 4_908_608
    assert len(candidate_74_manifest_bytes) == 301_341
    assert hashlib.sha256(candidate_74_manifest_bytes).hexdigest().upper() == (
        "8E62E70AB01E17A83738A65D45FE195EC4F6D57E57425FAF3A2A579DAA25D443"
    )

    candidate_76_manifest = []
    candidate_76_failure_roots = 0
    candidate_76_terminal_roots = 0
    candidate_76_terminal_output_present_roots = 0
    candidate_76_terminal_output_absent_roots = 0
    candidate_76_expected_containment_roots = 0
    for candidate in sorted(candidate_76_attempt_namespaces):
        evidence_paths = sorted(candidate.iterdir())
        failure_present = (candidate / "failure.json").exists()
        terminal_present = (candidate / "terminal.json").exists()
        output_present = (candidate / "rehearsal-output-manifest.json").exists()
        assert failure_present is not terminal_present
        if failure_present:
            assert not output_present
            candidate_76_failure_roots += 1
            if candidate.name in candidate_76_expected_containment_failures:
                candidate_76_expected_containment_roots += 1
        else:
            candidate_76_terminal_roots += 1
            if output_present:
                candidate_76_terminal_output_present_roots += 1
            else:
                candidate_76_terminal_output_absent_roots += 1
        for evidence_path in evidence_paths:
            evidence_bytes = evidence_path.read_bytes()
            candidate_76_manifest.append(
                {
                    "path": f"{candidate.name}/{evidence_path.name}",
                    "bytes": len(evidence_bytes),
                    "sha256": hashlib.sha256(evidence_bytes).hexdigest().upper(),
                }
            )
    candidate_76_manifest_bytes = json.dumps(
        candidate_76_manifest,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(candidate_76_attempt_namespaces) == 48
    assert candidate_76_failure_roots == 8
    assert candidate_76_terminal_roots == 40
    assert candidate_76_terminal_output_present_roots == 36
    assert candidate_76_terminal_output_absent_roots == 4
    assert candidate_76_expected_containment_roots == 8
    assert len(candidate_76_manifest) == 1_361
    assert sum(item["bytes"] for item in candidate_76_manifest) == 4_909_897
    assert len(candidate_76_manifest_bytes) == 301_341
    assert hashlib.sha256(candidate_76_manifest_bytes).hexdigest().upper() == (
        "6072E8874AD1D5948984EA205304EEF61936136431CBA739DC48CB214DE7E95B"
    )

    assert (
        len(preserved_failure_namespaces["mrie.ir_s1_stop_request.v1"])
        + len(preserved_failure_namespaces["mrie.ir_s1_stop_request.v2"])
        + len(candidate_43_failure_namespaces)
        + len(candidate_49_failure_namespaces)
        + len(candidate_53_failure_namespaces)
        + len(candidate_55_attempt_namespaces)
        + len(candidate_56_attempt_namespaces)
        + len(candidate_57_attempt_namespaces)
        + len(candidate_59_attempt_namespaces)
        + len(candidate_60_attempt_namespaces)
        + len(candidate_62_attempt_namespaces)
        + len(candidate_64_attempt_namespaces)
        + len(candidate_65_attempt_namespaces)
        + len(candidate_66_attempt_namespaces)
        + len(candidate_67_attempt_namespaces)
        + len(candidate_68_attempt_namespaces)
        + len(candidate_69_attempt_namespaces)
        + len(candidate_70_attempt_namespaces)
        + len(candidate_74_attempt_namespaces)
        + len(candidate_76_attempt_namespaces)
        == 922
    )
    assert (
        294
        + 294
        + len(candidate_43_manifest)
        + len(candidate_49_manifest)
        + len(candidate_53_manifest)
        + len(candidate_55_manifest)
        + len(candidate_56_manifest)
        + len(candidate_57_manifest)
        + len(candidate_59_manifest)
        + len(candidate_60_manifest)
        + len(candidate_62_manifest)
        + len(candidate_64_manifest)
        + len(candidate_65_manifest)
        + len(candidate_66_manifest)
        + len(candidate_67_manifest)
        + len(candidate_68_manifest)
        + len(candidate_69_manifest)
        + len(candidate_70_manifest)
        + len(candidate_74_manifest)
        + len(candidate_76_manifest)
        == 20_363
    )
    assert (
        596_618
        + 622_248
        + sum(item["bytes"] for item in candidate_43_manifest)
        + sum(item["bytes"] for item in candidate_49_manifest)
        + sum(item["bytes"] for item in candidate_53_manifest)
        + sum(item["bytes"] for item in candidate_55_manifest)
        + sum(item["bytes"] for item in candidate_56_manifest)
        + sum(item["bytes"] for item in candidate_57_manifest)
        + sum(item["bytes"] for item in candidate_59_manifest)
        + sum(item["bytes"] for item in candidate_60_manifest)
        + sum(item["bytes"] for item in candidate_62_manifest)
        + sum(item["bytes"] for item in candidate_64_manifest)
        + sum(item["bytes"] for item in candidate_65_manifest)
        + sum(item["bytes"] for item in candidate_66_manifest)
        + sum(item["bytes"] for item in candidate_67_manifest)
        + sum(item["bytes"] for item in candidate_68_manifest)
        + sum(item["bytes"] for item in candidate_69_manifest)
        + sum(item["bytes"] for item in candidate_70_manifest)
        + sum(item["bytes"] for item in candidate_74_manifest)
        + sum(item["bytes"] for item in candidate_76_manifest)
        == 72_865_298
    )

    for candidate in prior_namespaces:
        for child in sorted(candidate.iterdir()):
            child.unlink()
        candidate.rmdir()
    yield


def _minimal_environment() -> dict[str, str]:
    return {
        "PSModulePath": str(POWERSHELL.parent / "Modules"),
        "SystemRoot": str(WINDOWS_ROOT),
        "WINDIR": str(WINDOWS_ROOT),
    }


def _record_contract_manifest() -> dict[str, Any]:
    assert len(RECORD_CONTRACT_SPECIFICATIONS) == 41
    return {
        "records": [
            {
                "inventory_member": name_template
                not in {
                    "evidence-inventory.json",
                    "terminal.json",
                    "rehearsal-output-manifest.json",
                },
                "max_count": (
                    CAPACITY_MAXIMUM_BATCHES_TOTAL
                    if name_template == "continuous-revalidation-batch-{batch4}.json"
                    else CAPACITY_MAXIMUM_COMMANDS
                    if "{ordinal4}" in name_template
                    else 1
                ),
                "max_bytes": 65_536,
                "name_template": name_template,
                "publication_stage": (
                    "INVENTORY_SEALED"
                    if name_template == "evidence-inventory.json"
                    else "TERMINAL_WRITTEN"
                    if name_template == "terminal.json"
                    else "OUTPUT_WRITTEN"
                    if name_template == "rehearsal-output-manifest.json"
                    else "PRE_INVENTORY"
                ),
                "schema": schema,
                "transition": transition,
                "writer": writer,
            }
            for name_template, schema, writer, transition in RECORD_CONTRACT_SPECIFICATIONS
        ],
        "schema": "mrie.ir_s1_record_contract_manifest.v3",
    }


def _matching_record_contracts(
    filename: str,
    manifest: dict[str, Any],
) -> list[dict[str, Any]]:
    return [
        record
        for record in manifest["records"]
        if re.fullmatch(
            re.escape(record["name_template"])
            .replace(
                re.escape("{ordinal4}"),
                r"\d{4}",
            )
            .replace(re.escape("{batch4}"), r"\d{4}"),
            filename,
        )
    ]


def _validate_canonical_json(
    value: object, *, depth: int = 0, ancestors: set[int] | None = None
) -> None:
    if depth > 12:
        raise ValueError("canonical JSON nesting exceeds depth 12")
    if ancestors is None:
        ancestors = set()
    if value is None or isinstance(value, bool):
        return
    if isinstance(value, str):
        if any(0xD800 <= ord(character) <= 0xDFFF for character in value):
            raise ValueError("canonical JSON strings require Unicode scalar values")
        return
    if isinstance(value, int):
        if not -(2**63) <= value <= 2**63 - 1:
            raise ValueError("canonical JSON integers must fit signed int64")
        return
    if isinstance(value, (float, complex)):
        raise ValueError("canonical JSON prohibits floating-point values")
    if not isinstance(value, (list, dict)):
        raise TypeError("canonical JSON encountered an unsupported value type")
    identity = id(value)
    if identity in ancestors:
        raise ValueError("canonical JSON cyclic containers are prohibited")
    ancestors.add(identity)
    try:
        if isinstance(value, list):
            for item in value:
                _validate_canonical_json(item, depth=depth + 1, ancestors=ancestors)
            return
        for key, item in value.items():
            if not isinstance(key, str):
                raise TypeError("canonical JSON object keys must be strings")
            _validate_canonical_json(key, depth=depth + 1, ancestors=ancestors)
            _validate_canonical_json(item, depth=depth + 1, ancestors=ancestors)
    finally:
        ancestors.remove(identity)


def _canonical_bytes(value: object) -> bytes:
    _validate_canonical_json(value)
    return json.dumps(
        value,
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def _reject_duplicate_object_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate canonical JSON object key")
        result[key] = value
    return result


def _canonical_capacity_sentinel(schema: str, target_bytes: int) -> bytes:
    empty = _canonical_bytes({"payload_padding": "", "schema": schema})
    assert len(empty) <= target_bytes
    sentinel = _canonical_bytes(
        {
            "payload_padding": "X" * (target_bytes - len(empty)),
            "schema": schema,
        }
    )
    assert len(sentinel) == target_bytes
    return sentinel


def _assert_canonical_capacity_sentinels_match_every_exact_byte_bound() -> None:
    sample = _canonical_capacity_sentinel(
        "mrie.ir_s1_continuous_revalidation_sample.v1",
        1_900,
    )
    batch = _canonical_capacity_sentinel(
        "mrie.ir_s1_continuous_revalidation_batch.v2",
        2_048 + CAPACITY_SAMPLES_PER_BATCH * len(sample) + CAPACITY_SAMPLES_PER_BATCH,
    )
    inventory = _canonical_capacity_sentinel(
        "mrie.ir_s1_evidence_inventory.v3",
        1_024 + CAPACITY_MAXIMUM_INVENTORY_MEMBERS * 640 + CAPACITY_MAXIMUM_INVENTORY_MEMBERS,
    )
    timeout_tail = _canonical_capacity_sentinel(
        "mrie.ir_s1_command_timeout_observed.v5",
        8_192 + (CAPACITY_SAMPLES_PER_BATCH - 1) * len(sample) + (CAPACITY_SAMPLES_PER_BATCH - 1),
    )
    assert tuple(map(len, (sample, batch, inventory, timeout_tail))) == (
        1_900,
        40_068,
        34_997,
        44_311,
    )
    assert len(batch) <= 43_018
    assert len(timeout_tail) <= 45_065
    fixture_inventory_bytes = (
        1_024 + CAPACITY_FIXTURE_INVENTORY_MEMBERS * 640 + CAPACITY_FIXTURE_INVENTORY_MEMBERS
    )
    assert fixture_inventory_bytes == 25_382
    fixture_final_phase_bytes = (
        34 * 65_536 + CAPACITY_MAXIMUM_BATCHES_TOTAL * 43_018 + fixture_inventory_bytes + 2 * 65_536
    )
    assert fixture_final_phase_bytes == CAPACITY_FIXTURE_FINAL_PHASE_BYTE_BOUND == 2_556_750


def _capacity_contract() -> dict[str, Any]:
    frequency = ctypes.c_longlong()
    assert ctypes.windll.kernel32.QueryPerformanceFrequency(ctypes.byref(frequency))
    assert frequency.value > 0
    deadline_ticks = (COMMAND_MAXIMUM_DURATION_MILLISECONDS * frequency.value + 999) // 1000
    cadence_ticks = (500 * frequency.value + 999) // 1000
    calculated_samples = 1 + (deadline_ticks - 1) // cadence_ticks
    ordinary_calculated_batches = (
        calculated_samples + CAPACITY_SAMPLES_PER_BATCH - 1
    ) // CAPACITY_SAMPLES_PER_BATCH
    fixture_calculated_batches = (
        calculated_samples + CAPACITY_FIXTURE_SAMPLES_PER_BATCH - 1
    ) // CAPACITY_FIXTURE_SAMPLES_PER_BATCH
    calculated_batches = max(ordinary_calculated_batches, fixture_calculated_batches)
    assert calculated_samples == CAPACITY_MAXIMUM_SAMPLES_PER_COMMAND
    assert ordinary_calculated_batches == 1
    assert fixture_calculated_batches == 2
    assert calculated_batches == CAPACITY_MAXIMUM_BATCHES_PER_COMMAND
    assert CAPACITY_SAMPLES_PER_BATCH * 500 == COMMAND_MAXIMUM_DURATION_MILLISECONDS
    assert calculated_samples == CAPACITY_FIXTURE_SAMPLES_PER_BATCH + 1
    assert calculated_samples == 2 * 10
    assert CAPACITY_SAMPLES_PER_BATCH * cadence_ticks >= deadline_ticks
    return {
        "aggregate_supervisory_handle_cap": 288,
        "auxiliary_handle_cap_per_process": 16,
        "cadence_milliseconds": 500,
        "cadence_ticks": str(cadence_ticks),
        "calculated_broker_retained_identity_max": CAPACITY_CALCULATED_BROKER_RETAINED_IDENTITY_MAX,
        "calculated_evidence_bytes": CAPACITY_CALCULATED_EVIDENCE_BYTES,
        "calculated_max_samples_per_command": calculated_samples,
        "capacity_fixture_aggregate_handle_peak_with_auxiliary": CAPACITY_FIXTURE_AGGREGATE_HANDLE_PEAK_WITH_AUXILIARY,
        "capacity_fixture_broker_retained_identity_peak": CAPACITY_FIXTURE_BROKER_RETAINED_IDENTITY_PEAK,
        "capacity_fixture_coordinator_retained_identity_peak": CAPACITY_FIXTURE_COORDINATOR_RETAINED_IDENTITY_PEAK,
        "capacity_fixture_final_json_records": CAPACITY_FIXTURE_FINAL_JSON_RECORDS,
        "capacity_fixture_final_phase_byte_bound": CAPACITY_FIXTURE_FINAL_PHASE_BYTE_BOUND,
        "capacity_fixture_inventory_members": CAPACITY_FIXTURE_INVENTORY_MEMBERS,
        "capacity_fixture_samples_per_command": CAPACITY_MAXIMUM_SAMPLES_PER_COMMAND,
        "capacity_fixture_total_batches": CAPACITY_MAXIMUM_BATCHES_TOTAL,
        "capacity_fixture_total_samples": CAPACITY_MAXIMUM_SAMPLES_TOTAL,
        "command_deadline_milliseconds": COMMAND_MAXIMUM_DURATION_MILLISECONDS,
        "command_deadline_ticks": str(deadline_ticks),
        "fixed_preinventory_records": CAPACITY_FIXED_PREINVENTORY_RECORDS,
        "hard_evidence_byte_ceiling": CAPACITY_HARD_EVIDENCE_BYTE_CEILING,
        "hard_path_characters": CAPACITY_HARD_PATH_CHARACTERS,
        "hard_root_entry_cap": CAPACITY_HARD_ROOT_ENTRY_CAP,
        "half_open_cadence_formula": "1+floor((D-1)/C)",
        "inventory_fixed_bytes": 1024,
        "inventory_item_max_bytes": 640,
        "inventory_max_bytes": 34997,
        "maximum_batches_per_command": CAPACITY_MAXIMUM_BATCHES_PER_COMMAND,
        "maximum_batches_total": CAPACITY_MAXIMUM_BATCHES_TOTAL,
        "maximum_commands": CAPACITY_MAXIMUM_COMMANDS,
        "maximum_derived_path_characters": CAPACITY_MAXIMUM_DERIVED_PATH_CHARACTERS,
        "maximum_final_json_records": CAPACITY_MAXIMUM_FINAL_JSON_RECORDS,
        "maximum_inventory_members": CAPACITY_MAXIMUM_INVENTORY_MEMBERS,
        "maximum_samples_per_batch": CAPACITY_SAMPLES_PER_BATCH,
        "maximum_samples_per_command": CAPACITY_MAXIMUM_SAMPLES_PER_COMMAND,
        "maximum_samples_total": CAPACITY_MAXIMUM_SAMPLES_TOTAL,
        "maximum_state_root_characters": CAPACITY_MAXIMUM_STATE_ROOT_CHARACTERS,
        "monotonic_frequency": str(frequency.value),
        "publication_stages": [
            "PRE_INVENTORY",
            "INVENTORY_SEALING",
            "INVENTORY_SEALED",
            "TERMINAL_WRITING",
            "TERMINAL_WRITTEN",
            "OUTPUT_WRITTEN",
        ],
        "record_max_bytes": 65_536,
        "retained_identity_cap_per_process": 128,
        "sample_max_bytes": 1900,
        "sample_batch_fixed_bytes": 2048,
        "sample_batch_max_bytes": 43018,
        "schema": "mrie.ir_s1_capacity_contract.v3",
        "timeout_record_max_bytes": 8192,
        "timeout_tail_max_bytes": 45065,
    }


def _governing_identities() -> list[dict[str, Any]]:
    identities: list[dict[str, Any]] = []
    roles: list[str] = []
    canonical_paths: list[str] = []
    for role, path, path_scope in GOVERNING_IDENTITY_PATHS:
        resolved = path.resolve(strict=True)
        payload = resolved.read_bytes()
        canonical_path = str(resolved).replace("\\", "/")
        roles.append(role)
        canonical_paths.append(canonical_path)
        identities.append(
            {
                "byte_count": len(payload),
                "canonical_path": canonical_path,
                "path_scope": path_scope,
                "role": role,
                "sha256": hashlib.sha256(payload).hexdigest().upper(),
            }
        )
    assert roles == sorted(roles)
    assert len(roles) == len(set(roles)) == 22
    assert len(canonical_paths) == len(set(canonical_paths))
    return identities


def _payload(rehearsal_id: str, scenario: str) -> dict[str, Any]:
    record_contract_manifest = _record_contract_manifest()
    record_contract_sha256 = (
        hashlib.sha256(_canonical_bytes(record_contract_manifest)).hexdigest().upper()
    )
    governing_identities = _governing_identities()
    governing_identity_manifest = {
        "identities": governing_identities,
        "schema": "mrie.ir_s1_governing_identity_manifest.v1",
    }
    transition_fixture = scenario in TRANSITION_FIXTURE_DEADLINE_SCENARIOS
    shorter_fixture = scenario in SHORT_FIXTURE_DEADLINE_SCENARIOS or transition_fixture
    expected_deadline_duration = (
        BATCH_FLUSH_FIXTURE_DEADLINE_MILLISECONDS
        if scenario == "batch_flush_deadline_crossing"
        else (
            TRANSITION_FIXTURE_DEADLINE_MILLISECONDS
            if transition_fixture
            else (
                SHORT_FIXTURE_DEADLINE_MILLISECONDS
                if shorter_fixture
                else COMMAND_MAXIMUM_DURATION_MILLISECONDS
            )
        )
    )
    return {
        "authorization_id": rehearsal_id,
        "broker_relative_path": "scripts/ir_r1_no_egress_broker.ps1",
        "capacity_contract_sha256": hashlib.sha256(_canonical_bytes(_capacity_contract()))
        .hexdigest()
        .upper(),
        "child_identity_scheme": CHILD_IDENTITY_SCHEME,
        "command_descriptor_schema": COMMAND_DESCRIPTOR_SCHEMA,
        "command_deadline_duration_milliseconds": expected_deadline_duration,
        "command_deadline_policy": (
            "AUTHORIZED_SHORTER_FIXTURE" if shorter_fixture else "UNIVERSAL_MAXIMUM"
        ),
        "command_maximum_duration_milliseconds": COMMAND_MAXIMUM_DURATION_MILLISECONDS,
        "coordinator_relative_path": "scripts/invoke_ir_r1_offline_verification.ps1",
        "deadline_transition_permit_schema": DEADLINE_TRANSITION_PERMIT_SCHEMA,
        "first_command_readiness_timeout_milliseconds": (
            FIRST_COMMAND_READINESS_TIMEOUT_MILLISECONDS
        ),
        "governing_identities": governing_identities,
        "governing_identity_count": len(governing_identities),
        "governing_identity_manifest_sha256": hashlib.sha256(
            _canonical_bytes(governing_identity_manifest)
        )
        .hexdigest()
        .upper(),
        "mode": "REHEARSE_TOOL",
        "job_reconciliation_timeout_milliseconds": (JOB_RECONCILIATION_TIMEOUT_MILLISECONDS),
        "policy_backend": "PROJECT_LOCAL_FAKE",
        "proof_class": "SYNTHETIC_ORCHESTRATION_ONLY",
        "record_contract_count": len(record_contract_manifest["records"]),
        "record_contract_manifest_sha256": record_contract_sha256,
        "record_contract_schema": "mrie.ir_s1_record_contract_manifest.v3",
        "record_max_bytes": 65_536,
        "scenario": scenario,
        "schema": "mrie.ir_s1_host_boundary_authorization_payload.v7",
    }


def _state_root(rehearsal_id: str, scenario: str) -> Path:
    encoded = _canonical_bytes(_payload(rehearsal_id, scenario))
    digest = hashlib.sha256(encoded).hexdigest()
    return BOUNDARY_BASE / f"{rehearsal_id}-{digest}"


def _coordinator_command(rehearsal_id: str, scenario: str) -> list[str]:
    return [
        str(POWERSHELL),
        "-NoLogo",
        "-NoProfile",
        "-NonInteractive",
        "-File",
        str(COORDINATOR),
        "-Mode",
        "REHEARSE_TOOL",
        "-Scenario",
        scenario,
        "-RehearsalId",
        rehearsal_id,
    ]


def _run_coordinator(
    rehearsal_id: str,
    scenario: str,
    *,
    timeout: float = 35,
) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        _coordinator_command(rehearsal_id, scenario),
        cwd=ROOT,
        env=_minimal_environment(),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=timeout,
    )


def _run_broker(request_path: Path) -> subprocess.CompletedProcess[bytes]:
    environment = _minimal_environment()
    process_temp = request_path.parent / "process-temp"
    if process_temp.is_dir():
        environment["TEMP"] = str(process_temp)
        environment["TMP"] = str(process_temp)
    return subprocess.run(
        [
            str(POWERSHELL),
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-File",
            str(BROKER),
            "-Mode",
            "REHEARSE_TOOL",
            "-RequestPath",
            str(request_path),
        ],
        cwd=ROOT,
        env=environment,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=20,
    )


def _wait_for_path(path: Path, timeout: float = 15) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if path.exists():
            return
        time.sleep(0.02)
    raise AssertionError(f"timed out waiting for {path.name}")


def _wait_for_process_exit(process_id: int, timeout: float = 10) -> None:
    synchronize = 0x00100000
    wait_object_0 = 0
    wait_timeout = 258
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.argtypes = [ctypes.c_uint32, ctypes.c_int, ctypes.c_uint32]
    kernel.OpenProcess.restype = ctypes.c_void_p
    kernel.WaitForSingleObject.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    kernel.WaitForSingleObject.restype = ctypes.c_uint32
    kernel.CloseHandle.argtypes = [ctypes.c_void_p]
    assert 0 < process_id <= 0xFFFFFFFF
    ctypes.set_last_error(0)
    handle = kernel.OpenProcess(synchronize, 0, process_id)
    if not handle:
        assert ctypes.get_last_error() == 87
        return
    try:
        result = kernel.WaitForSingleObject(handle, int(timeout * 1000))
        assert result == wait_object_0, f"process {process_id} remained active ({result})"
        assert result != wait_timeout
    finally:
        kernel.CloseHandle(handle)


def _read_json(path: Path) -> dict[str, Any]:
    payload = path.read_bytes()
    assert payload
    assert len(payload) <= 65_536
    assert not payload.startswith(b"\xef\xbb\xbf")
    assert not payload.endswith((b"\r", b"\n"))
    value = json.loads(
        payload.decode("utf-8"),
        object_pairs_hook=_reject_duplicate_object_pairs,
        parse_constant=lambda token: (_ for _ in ()).throw(
            ValueError(f"non-finite JSON number: {token}")
        ),
    )
    assert isinstance(value, dict)
    assert payload == _canonical_bytes(value)
    return value


def _authorization_binding(state_root: Path) -> dict[str, str]:
    request = _read_json(state_root / "request.json")
    authorization = request["authorization"]
    payload = authorization["authorization_payload"]
    payload_bytes = _canonical_bytes(payload)
    envelope_bytes = _canonical_bytes(authorization)
    expected = {
        "authorization_envelope_sha256": hashlib.sha256(envelope_bytes).hexdigest().upper(),
        "authorization_id": payload["authorization_id"],
        "authorization_payload_sha256": hashlib.sha256(payload_bytes).hexdigest().upper(),
    }
    assert request["authorization_envelope_sha256"] == expected["authorization_envelope_sha256"]
    assert authorization["authorization_payload_sha256"] == expected["authorization_payload_sha256"]
    return expected


def _assert_authorization_binding(
    state_root: Path,
    record: dict[str, Any],
) -> None:
    expected = _authorization_binding(state_root)
    for key, value in expected.items():
        assert record[key] == value


def _assert_present_authorization_bindings(state_root: Path) -> None:
    seen: set[Path] = set()
    for pattern in AUTHORIZATION_BOUND_RECORD_PATTERNS:
        for record_path in state_root.glob(pattern):
            if record_path in seen:
                continue
            seen.add(record_path)
            record = _read_json(record_path)
            assert set(record) >= AUTHORIZATION_BINDING_KEYS, record_path.name
            _assert_authorization_binding(state_root, record)


def _hash_bundle(record: dict[str, Any], prefix: str) -> dict[str, str]:
    bundle = {
        component: record[f"{prefix}_{component}_sha256"] for component in FINGERPRINT_COMPONENTS
    }
    for value in bundle.values():
        assert re.fullmatch(r"[0-9A-F]{64}", value)
    return bundle


def _expected_rule_operation(
    state_root: Path,
    address_family: str,
) -> dict[str, Any]:
    identifier = _authorization_binding(state_root)["authorization_payload_sha256"][:16].lower()
    ipv4 = address_family == "IPV4"
    return {
        "action": "BLOCK",
        "address_family": address_family,
        "direction": "OUTBOUND",
        "display_group": f"MRIE-IR-S1-{identifier}",
        "display_name": f"MRIE-IR-S1-{'ipv4' if ipv4 else 'ipv6'}-{identifier}",
        "enabled": True,
        "enforcement_status": "ENFORCED",
        "instance_id": f"fake-{'ipv4' if ipv4 else 'ipv6'}-{identifier}",
        "interface_type": "ANY",
        "local_address": "ANY",
        "local_port": "ANY",
        "operation": "CREATE",
        "policy_store": "PROJECT_LOCAL_FAKE_PERSISTENT_STORE",
        "policy_store_source": "LOCAL",
        "profiles": ["DOMAIN", "PRIVATE", "PUBLIC"],
        "program": "ANY",
        "protocol": "ANY",
        "remote_address": "0.0.0.0/0" if ipv4 else "::/0",
        "remote_port": "ANY",
        "security_descriptor": "NOT_APPLICABLE",
        "service": "ANY",
    }


def _assert_production_operation_shape(
    operation: dict[str, Any],
    expected_rule: dict[str, Any],
    all_instance_ids: list[str],
) -> None:
    instance_id = expected_rule["instance_id"]
    assert set(operation) == INTENDED_OPERATION_KEYS
    assert operation["schema"] == "mrie.ir_s1_fake_mutation_operation.v1"
    assert set(operation["rule"]) == RULE_OPERATION_KEYS
    assert operation["rule"] == expected_rule

    expected_active_rule = {
        key: value
        for key, value in expected_rule.items()
        if key not in {"operation", "policy_store", "policy_store_source"}
    } | {
        "policy_source": "PROJECT_LOCAL_FAKE",
        "schema": "mrie.ir_s1_fake_active_store_rule.v1",
        "source_store": "PROJECT_LOCAL_FAKE_PERSISTENT_STORE",
    }
    assert set(operation["active_store_projection"]) == ACTIVE_STORE_RULE_KEYS
    assert operation["active_store_projection"] == expected_active_rule

    assert set(operation["filters"]) == FILTER_COLLECTION_KEYS
    expected_filter_counts = {
        "address": 1,
        "application": 1,
        "interface_type": 1,
        "port_protocol": 1,
        "profile": 3,
        "security": 1,
        "service": 1,
    }
    expected_filter_schemas = {
        "address": "mrie.ir_s1_fake_address_filter.v1",
        "application": "mrie.ir_s1_fake_application_filter.v1",
        "interface_type": "mrie.ir_s1_fake_interface_type_filter.v1",
        "port_protocol": "mrie.ir_s1_fake_port_protocol_filter.v1",
        "profile": "mrie.ir_s1_fake_profile_filter.v1",
        "security": "mrie.ir_s1_fake_security_filter.v1",
        "service": "mrie.ir_s1_fake_service_filter.v1",
    }
    for filter_name in sorted(FILTER_COLLECTION_KEYS):
        records = operation["filters"][filter_name]
        assert isinstance(records, list)
        assert len(records) == expected_filter_counts[filter_name]
        assert len({_canonical_bytes(record) for record in records}) == len(records)
        for record in records:
            assert set(record) == FILTER_RECORD_KEYS[filter_name]
            assert record["schema"] == expected_filter_schemas[filter_name]
            assert record["rule_instance_id"] == instance_id
            assert all(isinstance(value, str) for value in record.values())
    assert {record["profile"] for record in operation["filters"]["profile"]} == {
        "DOMAIN",
        "PRIVATE",
        "PUBLIC",
    }
    assert operation["filters"]["address"][0]["address_family"] == expected_rule["address_family"]

    expected_bfe = {
        "dependencies": [],
        "display_name": "Base Filtering Engine",
        "identity": "FAKE_BFE",
        "name": "BFE",
        "process_id": 4101,
        "running": True,
        "service_type": "WIN32_SHARE_PROCESS",
        "start_type": "AUTOMATIC",
        "state": "RUNNING",
    }
    expected_firewall_service = {
        "dependencies": ["BFE"],
        "display_name": "Windows Defender Firewall",
        "identity": "FAKE_MPS_SVC",
        "name": "MpsSvc",
        "process_id": 4102,
        "running": True,
        "service_type": "WIN32_SHARE_PROCESS",
        "start_type": "AUTOMATIC",
        "state": "RUNNING",
    }
    assert set(operation["bfe"]) == SERVICE_KEYS
    assert set(operation["firewall_service"]) == SERVICE_KEYS
    assert operation["bfe"] == expected_bfe
    assert operation["firewall_service"] == expected_firewall_service

    assert operation["policy_store"] == {
        "name": "PROJECT_LOCAL_FAKE_PERSISTENT_STORE",
        "schema": "mrie.ir_s1_fake_policy_store.v1",
        "store_type": "PERSISTENT_LOCAL",
        "writable": True,
    }
    assert operation["policy_source"] == {
        "name": "PROJECT_LOCAL_FAKE",
        "schema": "mrie.ir_s1_fake_policy_source.v1",
        "source_store": "PROJECT_LOCAL_FAKE_PERSISTENT_STORE",
        "source_type": "LOCAL",
    }
    assert operation["effective_policy"] == {
        "active_store_name": "ActiveStore",
        "enforced": True,
        "enforcement_status": "ENFORCED",
        "policy_source": "PROJECT_LOCAL_FAKE",
        "rule_instance_ids": all_instance_ids,
        "schema": "mrie.ir_s1_fake_effective_policy.v1",
    }
    profiles = operation["profiles"]
    assert isinstance(profiles, list)
    assert [profile["name"] for profile in profiles] == ["DOMAIN", "PRIVATE", "PUBLIC"]
    assert len({_canonical_bytes(profile) for profile in profiles}) == 3
    for profile in profiles:
        assert set(profile) == PROFILE_KEYS
        assert profile["schema"] == "mrie.ir_s1_fake_firewall_profile.v1"
        assert profile["default_inbound_action"] == "BLOCK"
        assert profile["default_outbound_action"] == "ALLOW"
        boolean_keys = PROFILE_KEYS - {
            "default_inbound_action",
            "default_outbound_action",
            "name",
            "schema",
        }
        assert all(isinstance(profile[key], bool) for key in boolean_keys)


def _assert_mutation_ledger(
    state_root: Path,
    scenario: str,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    no_dispositions = scenario in {
        "authorization_file_mismatch",
        "identity_manifest_mismatch",
        "parent_death_before_barrier",
        "stale_state",
    }
    intent_path = state_root / "mutation-intent.json"
    pending_paths = sorted(state_root.glob("rule-disposition-*.json"))
    final_paths = sorted(state_root.glob("rule-final-success-*.json"))
    if no_dispositions:
        assert not intent_path.exists()
        assert not pending_paths
        assert not final_paths
        return [], []

    intent = _read_json(intent_path)
    assert set(intent) == MUTATION_INTENT_KEYS
    _assert_authorization_binding(state_root, intent)
    assert intent["schema"] == "mrie.ir_s1_fake_mutation_intent.v3"
    assert intent["ledger_sequence"] == 1
    assert intent["actual_host_boundary_authority_state"] == "NOT_GRANTED"
    assert intent["fake_backend"] == "PROJECT_LOCAL_FAKE"
    assert intent["simulated_disposition"] == "INTENT_RECORDED"
    operations = intent["intended_operations"]
    assert isinstance(operations, list)
    assert len(operations) == 2

    families = ("IPV4", "IPV6")
    operation_sequences = (2, 4)
    expected_rules = [_expected_rule_operation(state_root, family) for family in families]
    expected_by_family: dict[str, dict[str, Any]] = {}
    expected_hashes: list[dict[str, str]] = []
    for index, (sequence, family) in enumerate(zip(operation_sequences, families, strict=True)):
        operation = operations[index]
        assert operation["ledger_sequence"] == sequence
        expected_rule = expected_rules[index]
        _assert_production_operation_shape(
            operation,
            expected_rule,
            [rule["instance_id"] for rule in expected_rules[: index + 1]],
        )
        expected_by_family[family] = operation
        expected_hashes.append(_hash_bundle(operation, "expected_after"))

    changed_by_ipv6 = {"backend", "filters", "rule_filter_fingerprint", "rules"}
    for component in FINGERPRINT_COMPONENTS:
        if component in changed_by_ipv6:
            assert expected_hashes[0][component] != expected_hashes[1][component]
        else:
            assert expected_hashes[0][component] == expected_hashes[1][component]

    expected_families = (
        ("IPV4",)
        if scenario == "mutate_then_throw"
        else (
            "IPV4",
            "IPV6",
        )
    )
    assert [path.name for path in pending_paths] == [
        f"rule-disposition-{family.lower()}.json" for family in expected_families
    ]
    expected_final_families = () if scenario == "mutate_then_throw" else expected_families
    assert [path.name for path in final_paths] == [
        f"rule-final-success-{family.lower()}.json" for family in expected_final_families
    ]
    ledger_records: list[dict[str, Any]] = []
    final_successes: list[dict[str, Any]] = []
    for family in expected_families:
        operation = expected_by_family[family]
        pending_path = state_root / f"rule-disposition-{family.lower()}.json"
        pending = _read_json(pending_path)
        assert set(pending) == RULE_DISPOSITION_KEYS
        _assert_authorization_binding(state_root, pending)
        assert pending["schema"] == "mrie.ir_s1_fake_rule_disposition.v3"
        assert pending["ledger_sequence"] == operation["ledger_sequence"]
        assert pending["address_family"] == family
        assert pending["disposition"] == "PENDING_OR_UNKNOWN"
        assert pending["possible_mutation"] is True
        expected_prior = (
            "ABSENT"
            if family == "IPV4"
            else expected_by_family["IPV4"]["expected_after_backend_sha256"]
        )
        assert pending["prior_backend_sha256"] == expected_prior
        assert pending["intended_operation"] == operation
        ledger_records.append(pending)

        if family not in expected_final_families:
            continue
        final_path = state_root / f"rule-final-success-{family.lower()}.json"
        final = _read_json(final_path)
        assert set(final) == RULE_FINAL_SUCCESS_KEYS
        _assert_authorization_binding(state_root, final)
        assert final["schema"] == "mrie.ir_s1_fake_rule_final_success.v1"
        assert final["ledger_sequence"] == pending["ledger_sequence"] + 1
        assert final["pending_ledger_sequence"] == pending["ledger_sequence"]
        assert (
            final["pending_disposition_sha256"]
            == hashlib.sha256(pending_path.read_bytes()).hexdigest().upper()
        )
        assert final["address_family"] == family
        assert final["disposition"] == "CREATED_EXACT_FAKE_RULE"
        assert final["intended_operation"] == operation
        assert final["returned_rule_instance"] == {
            key: value for key, value in operation["rule"].items() if key != "operation"
        }
        assert _hash_bundle(final, "observed") == _hash_bundle(
            operation,
            "expected_after",
        )
        ledger_records.append(final)
        final_successes.append(final)

    barrier_path = state_root / "barrier-ready.json"
    if barrier_path.exists() and len(final_successes) == 2:
        barrier = _read_json(barrier_path)
        final_hashes = _hash_bundle(final_successes[-1], "observed")
        assert final_hashes["backend"] == barrier["fake_backend_sha256"]
        assert final_hashes["rule_filter_fingerprint"] == barrier["rule_filter_fingerprint_sha256"]
        assert (
            final_hashes["service_profile_fingerprint"]
            == barrier["service_profile_fingerprint_sha256"]
        )
    return operations, ledger_records


CONTINUOUS_REVALIDATION_BATCH_KEYS = {
    "admission_state",
    "authorization_payload_sha256",
    "batch_sha256",
    "capacity_contract_sha256",
    "command_batch_sequence",
    "command_deadline_monotonic_ticks",
    "command_deadline_sha256",
    "command_ordinal",
    "first_global_cadence_sequence",
    "global_batch_sequence",
    "last_global_cadence_sequence",
    "previous_batch_sequence",
    "previous_batch_sha256",
    "sample_count",
    "samples",
    "schema",
}

CONTINUOUS_REVALIDATION_SAMPLE_KEYS = {
    "admitted_monotonic_ticks",
    "cadence_milliseconds",
    "cadence_sequence",
    "cadence_ticks",
    "classification",
    "command_ordinal",
    "command_sample_count",
    "drift_component",
    "evidence_basis",
    "expected_backend_sha256",
    "expected_filters_sha256",
    "expected_profiles_sha256",
    "expected_rule_filter_fingerprint_sha256",
    "expected_rules_sha256",
    "expected_service_profile_fingerprint_sha256",
    "expected_services_sha256",
    "observed_backend_sha256",
    "observed_filters_sha256",
    "observed_monotonic_ticks",
    "observed_profiles_sha256",
    "observed_rule_filter_fingerprint_sha256",
    "observed_rules_sha256",
    "observed_service_profile_fingerprint_sha256",
    "observed_services_sha256",
    "previous_observed_monotonic_ticks",
    "scheduled_monotonic_ticks",
    "state",
}


def _assert_continuous_revalidation(state_root: Path, scenario: str) -> None:
    paths = sorted(state_root.glob("continuous-revalidation-batch-*.json"))
    prior_hash = "0" * 64
    prior_sequence = 0
    global_sample_sequence = 0
    command_batch_counts: dict[int, int] = {}
    command_sample_counts: dict[int, int] = {}
    prior_command_ordinal = 0
    expected_maximum_batches_per_command = 2 if scenario == "fast_schedule_capacity_boundary" else 1
    observations: list[dict[str, Any]] = []
    for global_batch_sequence, path in enumerate(paths, start=1):
        assert path.name == f"continuous-revalidation-batch-{global_batch_sequence:04d}.json"
        record = _read_json(path)
        assert len(path.read_bytes()) <= 43_018
        assert set(record) == CONTINUOUS_REVALIDATION_BATCH_KEYS
        assert record["schema"] == "mrie.ir_s1_continuous_revalidation_batch.v2"
        assert record["global_batch_sequence"] == global_batch_sequence
        assert record["previous_batch_sequence"] == prior_sequence
        assert record["previous_batch_sha256"] == prior_hash
        assert (
            record["capacity_contract_sha256"]
            == hashlib.sha256(_canonical_bytes(_capacity_contract())).hexdigest().upper()
        )
        samples = record["samples"]
        assert 1 <= record["sample_count"] == len(samples) <= CAPACITY_SAMPLES_PER_BATCH
        command_ordinal = record["command_ordinal"]
        assert 1 <= command_ordinal <= CAPACITY_MAXIMUM_COMMANDS
        assert command_ordinal >= prior_command_ordinal
        command_batch_counts[command_ordinal] = command_batch_counts.get(command_ordinal, 0) + 1
        assert command_batch_counts[command_ordinal] == record["command_batch_sequence"]
        assert command_batch_counts[command_ordinal] <= CAPACITY_MAXIMUM_BATCHES_PER_COMMAND
        assert command_batch_counts[command_ordinal] <= expected_maximum_batches_per_command
        prior_command_sample_count = command_sample_counts.get(command_ordinal, 0)
        for batch_sample_index, sample in enumerate(samples, start=1):
            global_sample_sequence += 1
            assert set(sample) == CONTINUOUS_REVALIDATION_SAMPLE_KEYS
            assert len(_canonical_bytes(sample)) <= 1900
            assert sample["cadence_sequence"] == global_sample_sequence
            assert sample["command_ordinal"] == command_ordinal
            assert sample["command_sample_count"] == (
                prior_command_sample_count + batch_sample_index
            )
            assert sample["evidence_basis"] == (
                "SYNTHETIC_CAPACITY_BOUNDARY"
                if scenario == "fast_schedule_capacity_boundary"
                else "ACTUAL_MONOTONIC_REVALIDATION"
            )
            observations.append(sample)
        command_sample_counts[command_ordinal] = prior_command_sample_count + len(samples)
        assert command_sample_counts[command_ordinal] <= CAPACITY_MAXIMUM_SAMPLES_PER_COMMAND
        assert record["first_global_cadence_sequence"] == samples[0]["cadence_sequence"]
        assert record["last_global_cadence_sequence"] == samples[-1]["cadence_sequence"]
        batch_payload = {
            "authorization_payload_sha256": record["authorization_payload_sha256"],
            "capacity_contract_sha256": record["capacity_contract_sha256"],
            "command_batch_sequence": record["command_batch_sequence"],
            "command_deadline_monotonic_ticks": record["command_deadline_monotonic_ticks"],
            "command_deadline_sha256": record["command_deadline_sha256"],
            "command_ordinal": record["command_ordinal"],
            "first_global_cadence_sequence": record["first_global_cadence_sequence"],
            "global_batch_sequence": record["global_batch_sequence"],
            "last_global_cadence_sequence": record["last_global_cadence_sequence"],
            "previous_batch_sequence": record["previous_batch_sequence"],
            "previous_batch_sha256": record["previous_batch_sha256"],
            "sample_count": record["sample_count"],
            "samples": record["samples"],
        }
        assert (
            record["batch_sha256"]
            == hashlib.sha256(_canonical_bytes(batch_payload)).hexdigest().upper()
        )
        prior_sequence = global_batch_sequence
        prior_hash = record["batch_sha256"]
        prior_command_ordinal = command_ordinal
    assert len(paths) <= CAPACITY_MAXIMUM_BATCHES_TOTAL
    assert global_sample_sequence <= CAPACITY_MAXIMUM_SAMPLES_TOTAL
    prior_observed_ticks = 0
    for observation in observations:
        observed_ticks = int(observation["observed_monotonic_ticks"])
        admitted_ticks = int(observation["admitted_monotonic_ticks"])
        assert observed_ticks > prior_observed_ticks
        assert admitted_ticks >= observed_ticks
        assert observation["previous_observed_monotonic_ticks"] == (
            "NONE" if prior_observed_ticks == 0 else str(prior_observed_ticks)
        )
        expected_hashes = _hash_bundle(observation, "expected")
        observed_hashes = _hash_bundle(observation, "observed")
        mismatches = {
            component
            for component in FINGERPRINT_COMPONENTS
            if expected_hashes[component] != observed_hashes[component]
        }
        expected_classification = {
            ("ACTUAL_MONOTONIC_REVALIDATION", "MATCH"): "ORDINARY_MONITORING_MATCH",
            ("ACTUAL_MONOTONIC_REVALIDATION", "DRIFT"): "ORDINARY_MONITORING_DRIFT",
            ("SYNTHETIC_CAPACITY_BOUNDARY", "MATCH"): "SYNTHETIC_CAPACITY_MATCH",
        }.get((observation["evidence_basis"], observation["state"]))
        assert expected_classification is not None
        assert observation["classification"] == expected_classification
        if observation["state"] == "MATCH":
            assert observation["drift_component"] == "NONE"
            assert not mismatches
        else:
            assert observation["state"] == "DRIFT"
            assert observation["drift_component"] in DRIFT_HASH_MISMATCHES
            assert mismatches == DRIFT_HASH_MISMATCHES[observation["drift_component"]]
        prior_observed_ticks = observed_ticks
    drift_observations = [item for item in observations if item["state"] == "DRIFT"]
    if scenario in CONTINUOUS_DRIFT_SCENARIOS:
        assert drift_observations
        assert drift_observations[0]["cadence_sequence"] == 3
        assert drift_observations[0]["drift_component"] == CONTINUOUS_DRIFT_SCENARIOS[scenario]
    else:
        assert not drift_observations
    if scenario == "monitor_overrun":
        assert len(paths) == 1
        assert global_sample_sequence == 10
        assert not (state_root / "continuous-revalidation-batch-0002.json").exists()
        overrun_path = state_root / "monitor-overrun-observed-0001.json"
        overrun = _read_json(overrun_path)
        deadline_path = state_root / "command-deadline-0001.json"
        deadline = _read_json(deadline_path)
        cadence_ticks = int(observations[-1]["cadence_ticks"])
        assert set(overrun) == MONITOR_OVERRUN_KEYS
        _assert_authorization_binding(state_root, overrun)
        assert overrun["schema"] == "mrie.ir_s1_monitor_overrun.v6"
        assert (
            overrun["capacity_contract_sha256"]
            == hashlib.sha256(_canonical_bytes(_capacity_contract())).hexdigest().upper()
        )
        assert overrun["command_ordinal"] == 1
        assert overrun["cadence_milliseconds"] == 500
        assert (
            overrun["command_deadline_sha256"]
            == hashlib.sha256(deadline_path.read_bytes()).hexdigest().upper()
        )
        assert overrun["last_admitted_cadence_sequence"] == global_sample_sequence
        assert overrun["deadline_precedence_checked"] is True
        assert overrun["active_processes_at_terminal_observation"] == 0
        assert overrun["fixture_child_terminated"] is True
        assert overrun["termination_exit_code"] == 409
        assert overrun["sample_admitted"] is False
        assert overrun["observed_terminal_signal"] == "CHILD_EXITED"
        assert int(overrun["missed_interval_deadline_ticks"]) == (
            int(overrun["scheduled_monotonic_ticks"]) + cadence_ticks
        )
        assert int(overrun["observed_monotonic_ticks"]) >= int(
            overrun["missed_interval_deadline_ticks"]
        )
        assert int(overrun["observed_monotonic_ticks"]) < int(deadline["deadline_monotonic_ticks"])
    else:
        assert not list(state_root.glob("monitor-overrun-observed-*.json"))
    if scenario == "fast_schedule_capacity_boundary":
        assert [record["sample_count"] for record in map(_read_json, paths)] == [19, 1, 19, 1]
        assert [record["command_ordinal"] for record in map(_read_json, paths)] == [
            1,
            1,
            2,
            2,
        ]
    if scenario in TIMEOUT_SCENARIOS:
        _assert_command_timeout_evidence(state_root, scenario, paths)


def _assert_job_reconciliation_receipt(
    receipt: dict[str, Any],
    *,
    purpose: str,
    exit_code: int,
    first_observation_failed: bool,
) -> None:
    assert set(receipt) == JOB_RECONCILIATION_RECEIPT_KEYS
    assert receipt["schema"] == "mrie.ir_s1_job_reconciliation_receipt.v1"
    assert receipt["purpose"] == purpose
    assert receipt["active_processes_final"] == 0
    assert receipt["bound_milliseconds"] == JOB_RECONCILIATION_TIMEOUT_MILLISECONDS
    assert receipt["exit_code"] == exit_code
    assert receipt["termination_sequence"] == 1
    assert receipt["first_posttermination_observation_sequence"] == 2
    assert receipt["observation_attempt_count"] >= 1
    assert receipt["observation_sequence_final"] == 1 + receipt["observation_attempt_count"]
    assert (
        receipt["zero_active_processes_observation_sequence"]
        == receipt["observation_sequence_final"]
    )
    assert receipt["observation_failure_count"] < receipt["observation_attempt_count"]
    frequency = int(receipt["monotonic_frequency"])
    started = int(receipt["started_monotonic_ticks"])
    completed = int(receipt["completed_monotonic_ticks"])
    elapsed = int(receipt["elapsed_ticks"])
    assert frequency > 0
    assert started > 0
    assert completed >= started
    assert elapsed == completed - started
    assert elapsed < (frequency * JOB_RECONCILIATION_TIMEOUT_MILLISECONDS + 999) // 1_000
    if first_observation_failed:
        assert receipt["first_posttermination_observation_active_processes"] is None
        assert receipt["first_posttermination_observation_failure_code"] == ("ACTIVE_QUERY_FAILED")
        assert receipt["first_posttermination_observation_outcome"] == "FAILED"
        assert receipt["observation_failure_count"] == 1
        assert receipt["observation_sequence_final"] >= 3
    else:
        assert isinstance(receipt["first_posttermination_observation_active_processes"], int)
        assert receipt["first_posttermination_observation_active_processes"] >= 0
        assert receipt["first_posttermination_observation_failure_code"] == "NONE"
        assert receipt["first_posttermination_observation_outcome"] == "OBSERVED"
        assert receipt["observation_failure_count"] == 0


def _assert_command_timeout_evidence(
    state_root: Path,
    scenario: str,
    cadence_paths: list[Path],
) -> None:
    batch_records = [_read_json(path) for path in cadence_paths]
    total_samples = sum(record["sample_count"] for record in batch_records)
    timeout_path = state_root / "command-timeout-observed-0001.json"
    timeout = _read_json(timeout_path)
    assert len(timeout_path.read_bytes()) <= 8192
    assert set(timeout) == COMMAND_TIMEOUT_KEYS
    _assert_authorization_binding(state_root, timeout)
    assert timeout["schema"] == "mrie.ir_s1_command_timeout_observed.v5"
    assert timeout["scenario"] == scenario
    assert timeout["command_ordinal"] == 1
    assert timeout["reason"] == "MAXIMUM_MONOTONIC_DEADLINE_EXPIRED"
    assert timeout["timeout_expired"] is True
    assert timeout["post_deadline_sample_admitted"] is False
    assert timeout["post_deadline_terminal_outcome_admitted"] is False
    assert timeout["job_stop_requested"] is True
    reconciliation = timeout["job_reconciliation_receipt"]
    _assert_job_reconciliation_receipt(
        reconciliation,
        purpose="COMMAND_DEADLINE_EXPIRY",
        exit_code=408,
        first_observation_failed=scenario == "posttermination_observation_failure",
    )
    assert (
        timeout["job_reconciliation_receipt_sha256"]
        == hashlib.sha256(_canonical_bytes(reconciliation)).hexdigest().upper()
    )

    deadline_path = state_root / "command-deadline-0001.json"
    deadline = _read_json(deadline_path)
    deadline_ticks = int(deadline["deadline_monotonic_ticks"])
    observed_ticks = int(timeout["observed_monotonic_ticks"])
    reconciled_ticks = int(reconciliation["completed_monotonic_ticks"])
    tail_disposition = timeout["uncommitted_tail_disposition"]
    expected_last_sequence = total_samples
    if tail_disposition == "PREDEADLINE_UNCOMMITTED_DIAGNOSTIC":
        expected_last_sequence += timeout["uncommitted_tail_count"]
    assert (
        timeout["command_deadline_sha256"]
        == hashlib.sha256(deadline_path.read_bytes()).hexdigest().upper()
    )
    assert timeout["command_deadline_issued_monotonic_ticks"] == deadline["issued_monotonic_ticks"]
    assert timeout["deadline_monotonic_ticks"] == str(deadline_ticks)
    assert (
        timeout["command_deadline_duration_milliseconds"]
        == deadline["command_deadline_duration_milliseconds"]
    )
    assert timeout["command_deadline_policy"] == deadline["command_deadline_policy"]
    assert (
        timeout["command_maximum_duration_milliseconds"]
        == deadline["command_maximum_duration_milliseconds"]
    )
    assert timeout["monotonic_frequency"] == deadline["monotonic_frequency"]
    assert observed_ticks >= deadline_ticks
    assert reconciled_ticks >= observed_ticks
    assert timeout["last_admitted_cadence_sequence"] == expected_last_sequence
    assert (
        timeout["capacity_contract_sha256"]
        == hashlib.sha256(_canonical_bytes(_capacity_contract())).hexdigest().upper()
    )
    expected_durable_hash = batch_records[-1]["batch_sha256"] if batch_records else "0" * 64
    if tail_disposition == "FLUSH_CROSSED_DEADLINE_NOT_ADMITTED":
        expected_durable_hash = batch_records[-1]["previous_batch_sha256"]
    assert timeout["durable_batch_chain_sha256"] == expected_durable_hash
    assert 0 <= timeout["uncommitted_tail_count"] < CAPACITY_SAMPLES_PER_BATCH
    assert timeout["uncommitted_tail_disposition"] in {
        "NONE",
        "PREDEADLINE_UNCOMMITTED_DIAGNOSTIC",
        "FLUSH_CROSSED_DEADLINE_NOT_ADMITTED",
    }

    if batch_records and tail_disposition != "PREDEADLINE_UNCOMMITTED_DIAGNOSTIC":
        last = batch_records[-1]["samples"][-1]
        assert timeout["last_admitted_monotonic_ticks"] == last["observed_monotonic_ticks"]
        assert timeout["last_admission_monotonic_ticks"] == last["admitted_monotonic_ticks"]
        assert int(timeout["last_admitted_monotonic_ticks"]) < deadline_ticks
        assert int(timeout["last_admission_monotonic_ticks"]) < deadline_ticks
    elif expected_last_sequence == 0:
        assert timeout["last_admitted_monotonic_ticks"] == "NONE"
        assert timeout["last_admission_monotonic_ticks"] == "NONE"
    else:
        assert 0 < int(timeout["last_admitted_monotonic_ticks"]) < deadline_ticks
        assert 0 < int(timeout["last_admission_monotonic_ticks"]) < deadline_ticks

    sequence_proof = {
        "command_ordinal": 1,
        "deadline_monotonic_ticks": str(deadline_ticks),
        "last_admitted_cadence_sequence": expected_last_sequence,
        "last_admitted_monotonic_ticks": timeout["last_admitted_monotonic_ticks"],
        "last_admission_monotonic_ticks": timeout["last_admission_monotonic_ticks"],
        "post_deadline_sample_admitted": False,
        "post_deadline_terminal_outcome_admitted": False,
    }
    assert (
        timeout["no_post_deadline_sequence_proof_sha256"]
        == hashlib.sha256(_canonical_bytes(sequence_proof)).hexdigest().upper()
    )
    assert not (
        state_root / f"continuous-revalidation-batch-{len(cadence_paths) + 1:04d}.json"
    ).exists()

    if scenario == "hung_ordinary_command":
        assert not list(state_root.glob("monitor-overrun-observed-*.json"))
        assert reconciliation["first_posttermination_observation_active_processes"] == 0
        assert not (state_root / "command-output-0001.json").exists()
        assert not (state_root / "command-complete-0001.json").exists()
    elif scenario == "command_timeout":
        assert reconciliation["first_posttermination_observation_active_processes"] == 0
        assert not (state_root / "command-output-0001.json").exists()
        assert not (state_root / "command-complete-0001.json").exists()
    elif scenario == "deadline_cadence_collision":
        assert timeout["precedence_stage"] == "FORCED_COLLISION_WAKE"
        assert timeout["competing_terminal_signal"] == "NOT_OBSERVED_DEADLINE_PRECEDENCE"
        assert reconciliation["first_posttermination_observation_active_processes"] == 0
        assert (state_root / "command-output-0001.json").is_file()
        assert (state_root / "command-complete-0001.json").is_file()
        assert not list(state_root.glob("monitor-overrun-observed-*.json"))
        assert not cadence_paths
        assert timeout["durable_batch_chain_sha256"] == "0" * 64
        assert timeout["uncommitted_tail_disposition"] == ("PREDEADLINE_UNCOMMITTED_DIAGNOSTIC")
        assert timeout["uncommitted_tail_count"] == 2
        assert timeout["last_admitted_cadence_sequence"] == 2
        cadence_ticks = int(_capacity_contract()["cadence_ticks"])
        assert observed_ticks >= int(timeout["scheduled_monotonic_ticks"]) + cadence_ticks
        completed = _read_json(state_root / "command-complete-0001.json")
        assert int(completed["admitted_monotonic_ticks"]) < deadline_ticks <= observed_ticks
    elif scenario == "completion_handoff_deadline_crossing":
        assert timeout["precedence_stage"] == "AFTER_COMPLETION_JOB_AND_POLICY_HANDOFF"
        assert timeout["competing_terminal_signal"] == "CHILD_EXITED"
        assert reconciliation["first_posttermination_observation_active_processes"] == 0
        assert not (state_root / "command-deadline-0002.json").exists()
        assert (state_root / "command-output-0001.json").is_file()
        assert (state_root / "command-complete-0001.json").is_file()
    elif scenario == "deadline_revalidation_crossing":
        assert timeout["precedence_stage"].endswith("_AFTER_RETAINED_DEADLINE_REVALIDATION")
        assert reconciliation["first_posttermination_observation_active_processes"] == 0
    elif scenario == "delayed_permit_consumption":
        assert timeout["precedence_stage"] == (
            "AFTER_COMPLETION_JOB_AND_POLICY_HANDOFF_FINAL_ADJACENT_CONSUMPTION"
        )
        assert timeout["competing_terminal_signal"] == "CHILD_EXITED"
        assert reconciliation["first_posttermination_observation_active_processes"] == 0
    elif scenario == "next_deadline_transition_pause":
        assert timeout["precedence_stage"] == (
            "IMMEDIATELY_BEFORE_NEXT_COMMAND_DEADLINE_FINAL_ADJACENT_CONSUMPTION"
        )
        assert (state_root / "child-ready-0002.json").is_file()
        for absent_name in (
            "command-deadline-0002.json",
            "prestart-revalidation-0002.json",
            "start-lease-0002.json",
            "lease-consumed-0002.json",
            "child-running-0002.json",
            "command-output-0002.json",
            "command-complete-0002.json",
        ):
            assert not (state_root / absent_name).exists()
    elif scenario == "posttermination_observation_failure":
        assert reconciliation["first_posttermination_observation_outcome"] == "FAILED"
        assert reconciliation["first_posttermination_observation_active_processes"] is None
    else:
        assert scenario == "batch_flush_deadline_crossing"
        assert timeout["precedence_stage"].startswith("AFTER_CONTINUOUS_BATCH_WRITE")
        assert timeout["uncommitted_tail_disposition"] == ("FLUSH_CROSSED_DEADLINE_NOT_ADMITTED")
        assert timeout["uncommitted_tail_count"] == 0
        assert reconciliation["first_posttermination_observation_active_processes"] == 0
        assert timeout["last_admitted_cadence_sequence"] == 10
        assert len(batch_records) == 1
        assert batch_records[0]["global_batch_sequence"] == 1
        assert timeout["durable_batch_chain_sha256"] == "0" * 64
        assert not (state_root / "continuous-revalidation-batch-0002.json").exists()


def _assert_drift_injection(state_root: Path, scenario: str) -> None:
    paths = sorted(state_root.glob("drift-injection-*.json"))
    drift_scenarios = IMMEDIATE_DRIFT_SCENARIOS | CONTINUOUS_DRIFT_SCENARIOS
    if scenario not in drift_scenarios:
        assert not paths
        return

    assert [path.name for path in paths] == ["drift-injection-0001.json"]
    injection = _read_json(paths[0])
    assert set(injection) == DRIFT_INJECTION_KEYS
    _assert_authorization_binding(state_root, injection)
    assert injection["schema"] == "mrie.ir_s1_drift_injection.v1"
    assert injection["command_ordinal"] == 1
    assert injection["component"] == drift_scenarios[scenario]
    assert injection["cadence_sample_admitted"] is False
    assert int(injection["monotonic_frequency"]) > 0
    assert int(injection["injected_monotonic_ticks"]) > 0
    assert re.fullmatch(
        r"[0-9A-F]{64}",
        injection["expected_pre_backend_sha256"],
    )
    assert re.fullmatch(
        r"[0-9A-F]{64}",
        injection["intended_post_backend_sha256"],
    )
    assert injection["expected_pre_backend_sha256"] != injection["intended_post_backend_sha256"]
    assert (
        injection["expected_pre_backend_sha256"]
        == _read_json(state_root / "barrier-ready.json")["fake_backend_sha256"]
    )

    if scenario in IMMEDIATE_DRIFT_SCENARIOS:
        assert injection["classification_mode"] == "INJECTION_IMMEDIATE"
        assert injection["classification_performed"] is True
        assert injection["trigger_after_cadence_sequence"] == 0
        assert not list(state_root.glob("continuous-revalidation-batch-*.json"))
    else:
        assert injection["classification_mode"] == "ORDINARY_MONITORING_DEFERRED"
        assert injection["classification_performed"] is False
        assert injection["trigger_after_cadence_sequence"] == 2
        observations = [
            sample
            for batch_path in sorted(state_root.glob("continuous-revalidation-batch-*.json"))
            for sample in _read_json(batch_path)["samples"]
        ]
        assert len(observations) >= 3
        trigger = observations[1]
        detection = observations[2]
        assert int(injection["injected_monotonic_ticks"]) >= int(
            trigger["observed_monotonic_ticks"]
        )
        assert detection["observed_backend_sha256"] == injection["intended_post_backend_sha256"]


def _assert_recorded_processes_exited(state_root: Path) -> None:
    process_ids: set[int] = set()
    for record_path in state_root.glob("*.json"):
        record = _read_json(record_path)
        for key in ("broker_pid", "process_id"):
            if key in record:
                process_ids.add(int(record[key]))
    for process_id in sorted(process_ids):
        _wait_for_process_exit(process_id)


def _assert_local_cleanup_evidence(
    state_root: Path,
    cleanup_writer: str,
) -> None:
    process_cleanup = _read_json(state_root / "process-temp-cleanup.json")
    assert set(process_cleanup) == AUTHORIZATION_BINDING_KEYS | {
        "active_processes_before_cleanup",
        "cleanup_writer",
        "process_temp_remaining",
        "schema",
    }
    _assert_authorization_binding(state_root, process_cleanup)
    assert process_cleanup["schema"] == "mrie.ir_s1_process_temp_cleanup.v1"
    assert process_cleanup["active_processes_before_cleanup"] == 0
    assert process_cleanup["cleanup_writer"] == cleanup_writer
    assert process_cleanup["process_temp_remaining"] is False

    synthetic_cleanup = _read_json(state_root / "synthetic-cleanup.json")
    assert set(synthetic_cleanup) == AUTHORIZATION_BINDING_KEYS | {
        "active_processes_before_cleanup",
        "cleanup_writer",
        "coordinator_preinventory_writes_closed",
        "schema",
        "synthetic_destination_remaining",
    }
    _assert_authorization_binding(state_root, synthetic_cleanup)
    assert synthetic_cleanup["schema"] == "mrie.ir_s1_synthetic_cleanup.v2"
    assert synthetic_cleanup["active_processes_before_cleanup"] == 0
    assert synthetic_cleanup["cleanup_writer"] == cleanup_writer
    assert synthetic_cleanup["coordinator_preinventory_writes_closed"] is True
    assert synthetic_cleanup["synthetic_destination_remaining"] is False

    assert not (state_root / "process-temp").exists()
    assert not (state_root / "synthetic-destination").exists()


def _assert_timeout_propagation(
    state_root: Path,
    record: dict[str, Any],
    scenario: str,
) -> None:
    assert record["timeout_post_deadline_sample_admitted"] is False
    assert record["timeout_post_deadline_terminal_outcome_admitted"] is False
    if scenario in TIMEOUT_SCENARIOS:
        timeout_path = state_root / "command-timeout-observed-0001.json"
        timeout = _read_json(timeout_path)
        assert record["timeout_deadline_monotonic_ticks"] == timeout["deadline_monotonic_ticks"]
        assert (
            record["timeout_evidence_sha256"]
            == hashlib.sha256(timeout_path.read_bytes()).hexdigest().upper()
        )
        assert (
            record["timeout_last_admitted_cadence_sequence"]
            == timeout["last_admitted_cadence_sequence"]
        )
        assert record["timeout_observed_monotonic_ticks"] == timeout["observed_monotonic_ticks"]
        assert record["timeout_reason"] == "MAXIMUM_MONOTONIC_DEADLINE_EXPIRED"
        assert record["timeout_scheduled_monotonic_ticks"] == timeout["scheduled_monotonic_ticks"]
    else:
        assert record["timeout_deadline_monotonic_ticks"] == "NONE"
        assert record["timeout_evidence_sha256"] == "NONE"
        assert record["timeout_last_admitted_cadence_sequence"] == 0
        assert record["timeout_observed_monotonic_ticks"] == "NONE"
        assert record["timeout_reason"] == "NONE"
        assert record["timeout_scheduled_monotonic_ticks"] == "NONE"


def _assert_cleanup_evidence(
    state_root: Path,
    *,
    scenario: str,
    fake_disposition: str,
    fake_remaining: int,
    cleanup_writer: str,
) -> None:
    operations, ledger_records = _assert_mutation_ledger(state_root, scenario)
    pending_dispositions = [
        record for record in ledger_records if record["disposition"] == "PENDING_OR_UNKNOWN"
    ]
    final_successes = [
        record for record in ledger_records if record["disposition"] == "CREATED_EXACT_FAKE_RULE"
    ]
    fake_cleanup = _read_json(state_root / "fake-policy-cleanup.json")
    assert set(fake_cleanup) == FAKE_CLEANUP_KEYS
    _assert_authorization_binding(state_root, fake_cleanup)
    assert fake_cleanup["schema"] == "mrie.ir_s1_fake_policy_cleanup.v4"
    assert fake_cleanup["active_processes_before_cleanup"] == 0
    assert fake_cleanup["disposition"] == fake_disposition
    assert fake_cleanup["exact_fake_instances_remaining"] == fake_remaining
    expected_removed = (
        len(pending_dispositions) if fake_disposition == "EXACT_INSTANCES_REMOVED" else 0
    )
    assert fake_cleanup["exact_fake_instances_removed"] == expected_removed
    disposition_sequences = [record["ledger_sequence"] for record in ledger_records]
    instance_ids = sorted(
        record["intended_operation"]["rule"]["instance_id"] for record in pending_dispositions
    )
    assert fake_cleanup["ledger_sequence"] == (
        disposition_sequences[-1] + 1 if disposition_sequences else 1
    )
    assert fake_cleanup["reconciled_disposition_sequences"] == disposition_sequences
    assert fake_cleanup["reconciled_instance_ids"] == instance_ids

    if not ledger_records:
        assert fake_cleanup["reconciliation_basis"] == "NO_DISPOSITIONS"
        for component in FINGERPRINT_COMPONENTS:
            assert fake_cleanup[f"reconciled_{component}_sha256"] == "NONE"
    else:
        reconciled = _hash_bundle(fake_cleanup, "reconciled")
        if scenario == "mutate_then_throw":
            assert not final_successes
            assert fake_disposition == "CONSERVATIVE_RESIDUAL_RETAINED"
            assert fake_cleanup["reconciliation_basis"] == "PENDING_OR_UNKNOWN_DISPOSITION"
            intended = _hash_bundle(operations[0], "expected_after")
            assert reconciled == intended
            backend_path = state_root / "fake-policy-backend.json"
            assert backend_path.is_file()
            assert (
                reconciled["backend"]
                == hashlib.sha256(backend_path.read_bytes()).hexdigest().upper()
            )
        elif fake_disposition == "EXACT_INSTANCES_REMOVED":
            assert final_successes
            admitted = _hash_bundle(final_successes[-1], "observed")
            assert fake_cleanup["reconciliation_basis"] == "EXACT_DISPOSITION_CHAIN"
            assert reconciled == admitted
        else:
            assert final_successes
            admitted = _hash_bundle(final_successes[-1], "observed")
            assert fake_cleanup["reconciliation_basis"] == "DISPOSITION_CHAIN_MISMATCH"
            drift_component = (IMMEDIATE_DRIFT_SCENARIOS | CONTINUOUS_DRIFT_SCENARIOS)[scenario]
            mismatches = {
                component
                for component in FINGERPRINT_COMPONENTS
                if reconciled[component] != admitted[component]
            }
            assert mismatches == DRIFT_HASH_MISMATCHES[drift_component]
            backend_path = state_root / "fake-policy-backend.json"
            assert (
                reconciled["backend"]
                == hashlib.sha256(backend_path.read_bytes()).hexdigest().upper()
            )
            injection = _read_json(state_root / "drift-injection-0001.json")
            assert reconciled["backend"] == injection["intended_post_backend_sha256"]
            if scenario in CONTINUOUS_DRIFT_SCENARIOS:
                detection_batch = _read_json(
                    sorted(state_root.glob("continuous-revalidation-batch-*.json"))[-1]
                )
                detection = detection_batch["samples"][-1]
                assert reconciled == _hash_bundle(detection, "observed")
    assert (state_root / "fake-policy-backend.json").exists() is (fake_remaining > 0)
    _assert_timeout_propagation(state_root, fake_cleanup, scenario)

    cleanup_ready = _read_json(state_root / "broker-cleanup-ready.json")
    assert set(cleanup_ready) == AUTHORIZATION_BINDING_KEYS | TIMEOUT_PROPAGATION_KEYS | {
        "active_processes",
        "fake_cleanup_disposition",
        "fake_instances_remaining",
        "job_reconciliation_receipt",
        "job_reconciliation_receipt_sha256",
        "schema",
    }
    _assert_authorization_binding(state_root, cleanup_ready)
    assert cleanup_ready["schema"] == "mrie.ir_s1_broker_cleanup_ready.v3"
    assert cleanup_ready["active_processes"] == 0
    assert cleanup_ready["fake_cleanup_disposition"] == fake_disposition
    assert cleanup_ready["fake_instances_remaining"] == fake_remaining
    cleanup_reconciliation = cleanup_ready["job_reconciliation_receipt"]
    _assert_job_reconciliation_receipt(
        cleanup_reconciliation,
        purpose="OPERATIONAL_CONTAINMENT",
        exit_code=197,
        first_observation_failed=scenario == "posttermination_observation_failure",
    )
    assert (
        cleanup_ready["job_reconciliation_receipt_sha256"]
        == hashlib.sha256(_canonical_bytes(cleanup_reconciliation)).hexdigest().upper()
    )
    _assert_timeout_propagation(state_root, cleanup_ready, scenario)

    _assert_local_cleanup_evidence(state_root, cleanup_writer)


def _assert_broker_failure_diagnostic(
    diagnostic: dict[str, Any],
    *,
    state_root: Path,
    scenario: str,
) -> None:
    assert set(diagnostic) == BROKER_FAILURE_DIAGNOSTIC_KEYS
    assert diagnostic["schema"] == "mrie.ir_s1_broker_failure_diagnostic.v2"
    assert diagnostic["stage"] in BROKER_FAILURE_DIAGNOSTIC_STAGES
    assert diagnostic["stage"] == BOUNDED_FAILURE_DIAGNOSTIC_STAGES[scenario]
    assert type(diagnostic["exception_hresult"]) is int
    assert -(2**31) <= diagnostic["exception_hresult"] <= 2**31 - 1

    exception_type = diagnostic["exception_type"]
    assert type(exception_type) is str
    assert 1 <= len(exception_type) <= 256
    assert re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.+`]*", exception_type) is not None

    message_prefix = diagnostic["exception_message_prefix"]
    assert type(message_prefix) is str
    assert message_prefix
    assert all(unicodedata.category(character) != "Cc" for character in message_prefix)
    assert all(not 0xD800 <= ord(character) <= 0xDFFF for character in message_prefix)
    assert len(message_prefix.encode("utf-16-le")) // 2 <= 1_024
    assert str(ROOT) not in message_prefix
    assert str(state_root) not in message_prefix

    assert type(diagnostic["exception_message_scalar_repaired"]) is bool
    assert type(diagnostic["exception_message_sha256"]) is str
    assert re.fullmatch(r"[0-9A-F]{64}", diagnostic["exception_message_sha256"]) is not None
    assert type(diagnostic["exception_message_truncated"]) is bool

    diagnostic_bytes = _canonical_bytes(diagnostic)
    framed_stderr = diagnostic_bytes + b"\n"
    assert len(diagnostic_bytes) <= BROKER_FAILURE_DIAGNOSTIC_MAXIMUM_BYTES
    assert len(framed_stderr) <= BROKER_FAILURE_STDERR_MAXIMUM_BYTES
    assert framed_stderr[-1:] == b"\n"
    assert b"\r" not in framed_stderr
    assert json.loads(framed_stderr[:-1]) == diagnostic

    assert set(BOUNDED_FAILURE_ORIGINAL_MESSAGES) == set(BOUNDED_FAILURE_SCENARIOS)
    expected_message = BOUNDED_FAILURE_ORIGINAL_MESSAGES[scenario]
    assert message_prefix == expected_message
    assert diagnostic["exception_message_scalar_repaired"] is False
    assert diagnostic["exception_message_sha256"] == (
        hashlib.sha256(expected_message.encode("utf-8")).hexdigest().upper()
    )
    assert diagnostic["exception_message_truncated"] is False


def _assert_bounded_failure(
    state_root: Path,
    scenario: str,
    expected_detail: str,
) -> dict[str, Any]:
    failure = _read_json(state_root / "failure.json")
    assert set(failure) == AUTHORIZATION_BINDING_KEYS | {
        "create_once_publication_disposition",
        "detail",
        "failure_diagnostic",
        "mode",
        "schema",
        "status",
    }
    _assert_authorization_binding(state_root, failure)
    assert failure["create_once_publication_disposition"] in {
        "NONE",
        "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE",
    }
    assert failure["create_once_publication_disposition"] == (
        "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
        if scenario == "unexpected_evidence_artifact"
        else "NONE"
    )
    assert failure["detail"] == expected_detail
    assert failure["mode"] == "REHEARSE_TOOL"
    assert failure["schema"] == "mrie.ir_s1_boundary_tool_failure.v3"
    assert failure["status"] == "FAIL_SYNTHETIC"
    _assert_broker_failure_diagnostic(
        failure["failure_diagnostic"], state_root=state_root, scenario=scenario
    )
    assert not (state_root / "terminal.json").exists()
    assert not (state_root / "evidence-inventory.json").exists()
    assert not (state_root / "rehearsal-output-manifest.json").exists()
    _assert_present_authorization_bindings(state_root)
    return failure


def _assert_record_contract_and_authorization(
    state_root: Path,
    *,
    unadmitted_names: frozenset[str] = frozenset(),
) -> None:
    manifest_path = state_root / "record-contracts.json"
    manifest_bytes = manifest_path.read_bytes()
    manifest = _read_json(manifest_path)
    expected_manifest = _record_contract_manifest()
    assert manifest == expected_manifest
    assert manifest_bytes == _canonical_bytes(expected_manifest)

    authorization_path = state_root / "authorization.json"
    authorization_bytes = authorization_path.read_bytes()
    authorization = _read_json(authorization_path)
    request = _read_json(state_root / "request.json")
    payload = authorization["authorization_payload"]
    payload_bytes = _canonical_bytes(payload)
    payload_sha256 = hashlib.sha256(payload_bytes).hexdigest().upper()
    authorization_sha256 = hashlib.sha256(authorization_bytes).hexdigest().upper()
    assert authorization_bytes == _canonical_bytes(authorization)
    assert authorization["authorization_payload_sha256"] == payload_sha256
    assert request["authorization"] == authorization
    assert request["authorization_envelope_sha256"] == authorization_sha256
    assert payload["record_contract_count"] == len(expected_manifest["records"])
    assert payload["record_contract_schema"] == expected_manifest["schema"]
    assert payload["record_max_bytes"] == 65_536
    assert payload["schema"] == "mrie.ir_s1_host_boundary_authorization_payload.v7"
    assert payload == _payload(payload["authorization_id"], payload["scenario"])
    assert payload["governing_identity_count"] == len(payload["governing_identities"]) == 22
    assert [identity["role"] for identity in payload["governing_identities"]] == sorted(
        identity["role"] for identity in payload["governing_identities"]
    )
    identity_manifest = {
        "identities": payload["governing_identities"],
        "schema": "mrie.ir_s1_governing_identity_manifest.v1",
    }
    assert (
        payload["governing_identity_manifest_sha256"]
        == hashlib.sha256(_canonical_bytes(identity_manifest)).hexdigest().upper()
    )
    assert (
        payload["record_contract_manifest_sha256"]
        == hashlib.sha256(manifest_bytes).hexdigest().upper()
    )

    assert len(expected_manifest["records"]) == 41
    observed_unadmitted: set[str] = set()
    for path in state_root.glob("*.json"):
        matches = _matching_record_contracts(path.name, expected_manifest)
        if not matches:
            observed_unadmitted.add(path.name)
            continue
        assert len(matches) == 1, path.name
        contract = matches[0]
        assert len(path.read_bytes()) <= contract["max_bytes"] == 65_536
        assert _read_json(path)["schema"] == contract["schema"]
        assert contract["writer"] in {
            "BROKER",
            "COORDINATOR",
            "COORDINATOR_OR_BROKER",
        }
        assert re.fullmatch(r"[A-Z0-9_]+", contract["transition"])
    assert observed_unadmitted == set(unadmitted_names)
    _assert_present_authorization_bindings(state_root)


def _assert_command_deadline(
    state_root: Path,
    scenario: str,
    ordinal: int,
) -> dict[str, Any]:
    path = state_root / f"command-deadline-{ordinal:04d}.json"
    deadline = _read_json(path)
    child_ready_path = state_root / f"child-ready-{ordinal:04d}.json"
    child_ready = _read_json(child_ready_path)
    assert set(child_ready) == CHILD_READY_KEYS
    assert child_ready["schema"] == "mrie.ir_s1_suspended_child.v2"
    assert child_ready["command_ordinal"] == ordinal
    assert child_ready["job_membership_verified"] is True
    assert child_ready["sole_job_member_verified"] is True
    assert child_ready["suspended"] is True
    assert child_ready["suspended_state_verified"] is True
    descriptor = child_ready["command_descriptor"]
    assert set(descriptor) == COMMAND_DESCRIPTOR_KEYS
    assert set(descriptor["environment"]) == {"SystemRoot", "TEMP", "TMP", "WINDIR"}
    assert descriptor["schema"] == COMMAND_DESCRIPTOR_SCHEMA
    descriptor_sha256 = hashlib.sha256(_canonical_bytes(descriptor)).hexdigest().upper()
    assert child_ready["command_descriptor_sha256"] == descriptor_sha256
    assert set(deadline) == COMMAND_DEADLINE_KEYS
    _assert_authorization_binding(state_root, deadline)
    assert deadline["schema"] == "mrie.ir_s1_command_deadline.v5"
    assert deadline["scenario"] == scenario
    assert deadline["command_ordinal"] == ordinal
    child_ready_sha256 = hashlib.sha256(child_ready_path.read_bytes()).hexdigest().upper()
    expected_binding = {
        "authorization_payload_sha256": deadline["authorization_payload_sha256"],
        "child_process_creation_filetime_utc": child_ready["process_creation_filetime_utc"],
        "child_process_id": child_ready["process_id"],
        "child_process_image_path": child_ready["process_image_path"],
        "child_ready_sha256": child_ready_sha256,
        "command_descriptor_sha256": descriptor_sha256,
        "command_ordinal": ordinal,
        "job_name": descriptor["job_name"],
        "scenario": scenario,
    }
    assert deadline["child_ready_sha256"] == child_ready_sha256
    assert deadline["command_descriptor_sha256"] == descriptor_sha256
    assert deadline["child_process_id"] == child_ready["process_id"]
    assert (
        deadline["child_process_creation_filetime_utc"]
        == child_ready["process_creation_filetime_utc"]
    )
    assert deadline["child_process_image_path"] == child_ready["process_image_path"]
    assert (
        deadline["command_binding_sha256"]
        == hashlib.sha256(_canonical_bytes(expected_binding)).hexdigest().upper()
    )
    transition_fixture = scenario in TRANSITION_FIXTURE_DEADLINE_SCENARIOS
    shorter_fixture = scenario in SHORT_FIXTURE_DEADLINE_SCENARIOS or transition_fixture
    expected_duration = (
        BATCH_FLUSH_FIXTURE_DEADLINE_MILLISECONDS
        if scenario == "batch_flush_deadline_crossing"
        else (
            TRANSITION_FIXTURE_DEADLINE_MILLISECONDS
            if transition_fixture
            else (
                SHORT_FIXTURE_DEADLINE_MILLISECONDS
                if shorter_fixture
                else COMMAND_MAXIMUM_DURATION_MILLISECONDS
            )
        )
    )
    expected_policy = "AUTHORIZED_SHORTER_FIXTURE" if shorter_fixture else "UNIVERSAL_MAXIMUM"
    assert deadline["command_deadline_duration_milliseconds"] == expected_duration
    assert deadline["command_deadline_policy"] == expected_policy
    assert (
        deadline["command_maximum_duration_milliseconds"] == COMMAND_MAXIMUM_DURATION_MILLISECONDS
    )
    issued = int(deadline["issued_monotonic_ticks"])
    duration_ticks = int(deadline["duration_ticks"])
    deadline_ticks = int(deadline["deadline_monotonic_ticks"])
    frequency = int(deadline["monotonic_frequency"])
    assert issued > 0
    assert frequency > 0
    assert duration_ticks == (frequency * expected_duration + 999) // 1_000
    assert deadline_ticks == issued + duration_ticks
    assert deadline_ticks > issued
    predecessor_fields = {
        "predecessor_checked_monotonic_ticks",
        "predecessor_command_complete_sha256",
        "predecessor_command_deadline_sha256",
        "predecessor_command_ordinal",
        "predecessor_command_output_sha256",
        "predecessor_gate_sequence",
        "predecessor_lease_consumed_sha256",
        "predecessor_start_lease_sha256",
        "predecessor_transition_binding_sha256",
    }
    assert predecessor_fields <= set(deadline)
    if ordinal == 1:
        assert deadline["predecessor_command_ordinal"] == 0
        assert deadline["predecessor_gate_sequence"] == 0
        for field in predecessor_fields - {
            "predecessor_command_ordinal",
            "predecessor_gate_sequence",
        }:
            assert deadline[field] == "NONE"
    else:
        predecessor_ordinal = ordinal - 1
        predecessor_paths = {
            "deadline": state_root / f"command-deadline-{predecessor_ordinal:04d}.json",
            "start_lease": state_root / f"start-lease-{predecessor_ordinal:04d}.json",
            "lease_consumed": state_root / f"lease-consumed-{predecessor_ordinal:04d}.json",
            "command_output": state_root / f"command-output-{predecessor_ordinal:04d}.json",
            "command_complete": state_root / f"command-complete-{predecessor_ordinal:04d}.json",
        }
        predecessor_records = {
            name: _read_json(predecessor_path)
            for name, predecessor_path in predecessor_paths.items()
        }
        predecessor_hashes = {
            name: hashlib.sha256(predecessor_path.read_bytes()).hexdigest().upper()
            for name, predecessor_path in predecessor_paths.items()
        }
        assert deadline["predecessor_command_ordinal"] == predecessor_ordinal
        assert 0 < int(deadline["predecessor_checked_monotonic_ticks"]) < issued
        assert deadline["predecessor_gate_sequence"] > 0
        assert deadline["predecessor_command_deadline_sha256"] == predecessor_hashes["deadline"]
        assert deadline["predecessor_start_lease_sha256"] == predecessor_hashes["start_lease"]
        assert deadline["predecessor_lease_consumed_sha256"] == predecessor_hashes["lease_consumed"]
        assert deadline["predecessor_command_output_sha256"] == predecessor_hashes["command_output"]
        assert (
            deadline["predecessor_command_complete_sha256"]
            == predecessor_hashes["command_complete"]
        )
        predecessor_deadline = predecessor_records["deadline"]
        transition_binding = {
            "child_process_creation_filetime_utc": predecessor_deadline[
                "child_process_creation_filetime_utc"
            ],
            "child_process_id": predecessor_deadline["child_process_id"],
            "child_process_image_path": predecessor_deadline["child_process_image_path"],
            "child_ready_sha256": predecessor_deadline["child_ready_sha256"],
            "command_complete_sha256": predecessor_hashes["command_complete"],
            "command_binding_sha256": predecessor_deadline["command_binding_sha256"],
            "command_descriptor_sha256": predecessor_deadline["command_descriptor_sha256"],
            "command_output_sha256": predecessor_hashes["command_output"],
            "command_ordinal": predecessor_ordinal,
            "deadline_sha256": predecessor_hashes["deadline"],
            "gate_sequence": deadline["predecessor_gate_sequence"],
            "lease_binding_state": "CONSUMED",
            "lease_consumed_sha256": predecessor_hashes["lease_consumed"],
            "lease_sha256": predecessor_hashes["start_lease"],
            "next_command_binding_sha256": deadline["command_binding_sha256"],
            "stage": "IMMEDIATELY_BEFORE_NEXT_COMMAND_DEADLINE",
            "transition": "ISSUE_NEXT_COMMAND_DEADLINE",
        }
        assert (
            deadline["predecessor_transition_binding_sha256"]
            == hashlib.sha256(_canonical_bytes(transition_binding)).hexdigest().upper()
        )
    return deadline


def _assert_invariant_specific_lease_rejection(
    state_root: Path,
    scenario: str,
) -> None:
    rejected_ordinal = LEASE_REJECTION_ORDINALS[scenario]
    expected_count = 2 if scenario == "duplicate_revalidation" else 1
    barrier = _read_json(state_root / "barrier-ready.json")
    assert set(barrier) == BARRIER_KEYS
    _assert_authorization_binding(state_root, barrier)
    assert barrier["schema"] == "mrie.ir_s1_fake_barrier_ready.v1"
    assert barrier["lease_sequence"] == 0
    assert barrier["revalidation_sequence"] == 0
    assert barrier["job_active_processes"] == 0

    lease_paths = sorted(state_root.glob("start-lease-*.json"))
    prestart_paths = sorted(state_root.glob("prestart-revalidation-*.json"))
    assert len(lease_paths) == expected_count
    assert len(prestart_paths) == expected_count
    observed_nonces: list[str] = []

    for ordinal, (lease_path, prestart_path) in enumerate(
        zip(lease_paths, prestart_paths, strict=True), start=1
    ):
        suffix = f"{ordinal:04d}"
        assert lease_path.name == f"start-lease-{suffix}.json"
        assert prestart_path.name == f"prestart-revalidation-{suffix}.json"
        lease_bytes = lease_path.read_bytes()
        prestart_bytes = prestart_path.read_bytes()
        lease = _read_json(lease_path)
        prestart = _read_json(prestart_path)
        deadline = _assert_command_deadline(state_root, scenario, ordinal)
        assert set(lease) == LEASE_KEYS
        assert set(prestart) == PRESTART_KEYS
        _assert_authorization_binding(state_root, lease)
        _assert_authorization_binding(state_root, prestart)
        assert lease["schema"] == "mrie.ir_s1_start_lease.v3"
        assert prestart["schema"] == "mrie.ir_s1_fake_prestart_revalidation.v1"
        assert (
            lease["prestart_revalidation_sha256"]
            == hashlib.sha256(prestart_bytes).hexdigest().upper()
        )
        assert lease["command_ordinal"] == ordinal
        assert (
            lease["command_deadline_sha256"]
            == hashlib.sha256((state_root / f"command-deadline-{suffix}.json").read_bytes())
            .hexdigest()
            .upper()
        )
        assert lease["command_deadline_monotonic_ticks"] == deadline["deadline_monotonic_ticks"]
        assert (
            lease["command_deadline_duration_milliseconds"]
            == deadline["command_deadline_duration_milliseconds"]
        )
        assert lease["command_deadline_policy"] == deadline["command_deadline_policy"]
        assert lease["command_binding_sha256"] == deadline["command_binding_sha256"]
        assert lease["command_descriptor_sha256"] == deadline["command_descriptor_sha256"]
        assert lease["child_ready_sha256"] == deadline["child_ready_sha256"]
        assert lease["process_id"] == deadline["child_process_id"]
        assert (
            lease["process_creation_filetime_utc"]
            == deadline["child_process_creation_filetime_utc"]
        )
        assert lease["process_image_path"] == deadline["child_process_image_path"]
        assert (
            lease["command_maximum_duration_milliseconds"]
            == deadline["command_maximum_duration_milliseconds"]
        )
        assert (
            lease["process_id"]
            == _read_json(state_root / f"child-ready-{suffix}.json")["process_id"]
        )
        assert lease["job_name"] == barrier["job_name"]
        assert lease["expected_fake_backend_sha256"] == barrier["fake_backend_sha256"]
        assert lease["observed_fake_backend_sha256"] == barrier["fake_backend_sha256"]
        assert prestart["expected_fake_backend_sha256"] == barrier["fake_backend_sha256"]
        assert prestart["observed_fake_backend_sha256"] == barrier["fake_backend_sha256"]
        assert (
            prestart["expected_rule_filter_fingerprint_sha256"]
            == barrier["rule_filter_fingerprint_sha256"]
        )
        assert (
            prestart["observed_rule_filter_fingerprint_sha256"]
            == barrier["rule_filter_fingerprint_sha256"]
        )
        assert (
            prestart["expected_service_profile_fingerprint_sha256"]
            == barrier["service_profile_fingerprint_sha256"]
        )
        assert (
            prestart["observed_service_profile_fingerprint_sha256"]
            == barrier["service_profile_fingerprint_sha256"]
        )
        assert prestart["state"] == "MATCH"
        assert lease["sequence"] == ordinal
        assert re.fullmatch(r"lease-[a-f0-9]{24}-[0-9]{4}", lease["lease_nonce"])
        observed_nonces.append(lease["lease_nonce"])

        expected_revalidation = ordinal
        if scenario == "skipped_revalidation":
            expected_revalidation = 2
        elif scenario == "duplicate_revalidation" and ordinal == 2:
            expected_revalidation = 1
        assert prestart["revalidation_sequence"] == expected_revalidation
        assert lease["revalidation_sequence"] == expected_revalidation

        rule_matches = (
            lease["rule_filter_fingerprint_sha256"] == barrier["rule_filter_fingerprint_sha256"]
        )
        service_matches = (
            lease["service_profile_fingerprint_sha256"]
            == barrier["service_profile_fingerprint_sha256"]
        )
        if scenario == "fingerprint_mismatch":
            assert rule_matches is not service_matches
        else:
            assert rule_matches
            assert service_matches

        issued = int(lease["issued_monotonic_ticks"])
        expiry = int(lease["expires_monotonic_ticks"])
        assert issued > 0
        assert int(lease["monotonic_frequency"]) > 0
        assert expiry > issued

        if ordinal == rejected_ordinal:
            rejection = _read_json(state_root / f"lease-rejected-{suffix}.json")
            assert rejection == {
                "command_ordinal": ordinal,
                "reason": LEASE_REJECTION_REASONS[scenario],
                "schema": "mrie.ir_s1_start_lease_rejection.v1",
            }
            assert not (state_root / f"lease-consumed-{suffix}.json").exists()
            assert not (state_root / f"child-running-{suffix}.json").exists()
            assert not (state_root / f"command-output-{suffix}.json").exists()
            assert not (state_root / f"command-complete-{suffix}.json").exists()
        else:
            consumed_path = state_root / f"lease-consumed-{suffix}.json"
            consumed = _read_json(consumed_path)
            assert set(consumed) == CONSUMED_LEASE_KEYS
            _assert_authorization_binding(state_root, consumed)
            assert consumed["lease_sha256"] == hashlib.sha256(lease_bytes).hexdigest().upper()
            assert consumed["lease_nonce"] == lease["lease_nonce"]
            assert consumed["revalidation_sequence"] == expected_revalidation
            assert consumed["sequence"] == ordinal
            assert (state_root / f"child-running-{suffix}.json").is_file()
            assert (state_root / f"command-complete-{suffix}.json").is_file()

    assert len(observed_nonces) == len(set(observed_nonces))


def _assert_lease_chain(state_root: Path, scenario: str) -> None:
    if scenario in LEASE_REJECTION_REASONS:
        _assert_invariant_specific_lease_rejection(state_root, scenario)
        return

    barrier_path = state_root / "barrier-ready.json"
    if scenario in {"mutate_then_throw", "stale_state"}:
        assert not barrier_path.exists()
        assert not list(state_root.glob("prestart-revalidation-*.json"))
        assert not list(state_root.glob("start-lease-*.json"))
        return

    barrier = _read_json(barrier_path)
    assert set(barrier) == BARRIER_KEYS
    _assert_authorization_binding(state_root, barrier)
    assert barrier["schema"] == "mrie.ir_s1_fake_barrier_ready.v1"
    assert barrier["lease_sequence"] == 0
    assert barrier["revalidation_sequence"] == 0
    assert barrier["job_active_processes"] == 0
    assert barrier["policy_backend"] == "PROJECT_LOCAL_FAKE"

    expected_count = (
        2 if scenario in {"success", "replayed_lease", "fast_schedule_capacity_boundary"} else 1
    )
    leases = sorted(state_root.glob("start-lease-*.json"))
    prestarts = sorted(state_root.glob("prestart-revalidation-*.json"))
    assert len(leases) == expected_count
    assert len(prestarts) == expected_count
    first_nonce: str | None = None
    for ordinal, (lease_path, prestart_path) in enumerate(
        zip(leases, prestarts, strict=True), start=1
    ):
        suffix = f"{ordinal:04d}"
        assert lease_path.name == f"start-lease-{suffix}.json"
        assert prestart_path.name == f"prestart-revalidation-{suffix}.json"
        lease_bytes = lease_path.read_bytes()
        prestart_bytes = prestart_path.read_bytes()
        lease = _read_json(lease_path)
        prestart = _read_json(prestart_path)
        deadline = _assert_command_deadline(state_root, scenario, ordinal)
        assert set(lease) == LEASE_KEYS
        assert set(prestart) == PRESTART_KEYS
        assert lease["schema"] == "mrie.ir_s1_start_lease.v3"
        assert prestart["schema"] == "mrie.ir_s1_fake_prestart_revalidation.v1"
        assert prestart["state"] == "MATCH"
        assert lease["authorization_id"] == barrier["authorization_id"]
        assert lease["authorization_envelope_sha256"] == barrier["authorization_envelope_sha256"]
        assert lease["authorization_payload_sha256"] == barrier["authorization_payload_sha256"]
        assert prestart["authorization_id"] == barrier["authorization_id"]
        assert prestart["authorization_envelope_sha256"] == barrier["authorization_envelope_sha256"]
        assert prestart["authorization_payload_sha256"] == barrier["authorization_payload_sha256"]
        assert lease["expected_fake_backend_sha256"] == barrier["fake_backend_sha256"]
        assert lease["observed_fake_backend_sha256"] == barrier["fake_backend_sha256"]
        assert lease["rule_filter_fingerprint_sha256"] == barrier["rule_filter_fingerprint_sha256"]
        assert (
            lease["service_profile_fingerprint_sha256"]
            == barrier["service_profile_fingerprint_sha256"]
        )
        assert prestart["expected_fake_backend_sha256"] == barrier["fake_backend_sha256"]
        assert prestart["observed_fake_backend_sha256"] == barrier["fake_backend_sha256"]
        assert (
            prestart["expected_rule_filter_fingerprint_sha256"]
            == barrier["rule_filter_fingerprint_sha256"]
        )
        assert (
            prestart["observed_rule_filter_fingerprint_sha256"]
            == barrier["rule_filter_fingerprint_sha256"]
        )
        assert (
            prestart["expected_service_profile_fingerprint_sha256"]
            == barrier["service_profile_fingerprint_sha256"]
        )
        assert (
            prestart["observed_service_profile_fingerprint_sha256"]
            == barrier["service_profile_fingerprint_sha256"]
        )
        assert (
            lease["prestart_revalidation_sha256"]
            == hashlib.sha256(prestart_bytes).hexdigest().upper()
        )
        assert lease["revalidation_sequence"] == ordinal
        assert prestart["revalidation_sequence"] == ordinal
        assert lease["command_ordinal"] == ordinal
        assert (
            lease["command_deadline_sha256"]
            == hashlib.sha256((state_root / f"command-deadline-{suffix}.json").read_bytes())
            .hexdigest()
            .upper()
        )
        assert lease["command_deadline_monotonic_ticks"] == deadline["deadline_monotonic_ticks"]
        assert (
            lease["command_deadline_duration_milliseconds"]
            == deadline["command_deadline_duration_milliseconds"]
        )
        assert lease["command_deadline_policy"] == deadline["command_deadline_policy"]
        assert (
            lease["command_maximum_duration_milliseconds"]
            == deadline["command_maximum_duration_milliseconds"]
        )
        assert int(lease["issued_monotonic_ticks"]) > 0
        assert int(lease["monotonic_frequency"]) > 0
        assert re.fullmatch(r"lease-[a-f0-9]{24}-[0-9]{4}", lease["lease_nonce"])

        if ordinal == 1:
            first_nonce = lease["lease_nonce"]
        if scenario == "stale_lease":
            assert lease["expires_monotonic_ticks"] == "0"
            rejection = _read_json(state_root / f"lease-rejected-{suffix}.json")
            assert rejection == {
                "command_ordinal": ordinal,
                "reason": "STALE",
                "schema": "mrie.ir_s1_start_lease_rejection.v1",
            }
            assert not (state_root / f"lease-consumed-{suffix}.json").exists()
            assert not (state_root / f"child-running-{suffix}.json").exists()
        elif scenario == "replayed_lease" and ordinal == 2:
            assert lease["sequence"] == 1
            assert lease["lease_nonce"] == first_nonce
            rejection = _read_json(state_root / f"lease-rejected-{suffix}.json")
            assert rejection == {
                "command_ordinal": ordinal,
                "reason": "NONCE_REPLAYED",
                "schema": "mrie.ir_s1_start_lease_rejection.v1",
            }
            assert not (state_root / f"lease-consumed-{suffix}.json").exists()
            assert not (state_root / f"child-running-{suffix}.json").exists()
        else:
            assert lease["sequence"] == ordinal
            assert int(lease["expires_monotonic_ticks"]) > int(lease["issued_monotonic_ticks"])
            consumed = _read_json(state_root / f"lease-consumed-{suffix}.json")
            assert set(consumed) == CONSUMED_LEASE_KEYS
            assert consumed["schema"] == "mrie.ir_s1_start_lease_consumed.v2"
            assert consumed["authorization_id"] == lease["authorization_id"]
            assert (
                consumed["authorization_envelope_sha256"] == lease["authorization_envelope_sha256"]
            )
            assert consumed["authorization_payload_sha256"] == lease["authorization_payload_sha256"]
            assert consumed["command_binding_sha256"] == lease["command_binding_sha256"]
            assert consumed["command_descriptor_sha256"] == lease["command_descriptor_sha256"]
            assert consumed["command_ordinal"] == ordinal
            assert consumed["lease_nonce"] == lease["lease_nonce"]
            assert consumed["lease_sha256"] == hashlib.sha256(lease_bytes).hexdigest().upper()
            assert consumed["revalidation_sequence"] == ordinal
            assert consumed["sequence"] == ordinal
            running = _read_json(state_root / f"child-running-{suffix}.json")
            assert running == {
                "command_binding_sha256": lease["command_binding_sha256"],
                "command_descriptor_sha256": lease["command_descriptor_sha256"],
                "command_ordinal": ordinal,
                "process_creation_filetime_utc": lease["process_creation_filetime_utc"],
                "process_id": lease["process_id"],
                "process_image_path": lease["process_image_path"],
                "schema": "mrie.ir_s1_child_running.v2",
                "start_lease_consumed": True,
            }


def _assert_output_manifest(
    state_root: Path,
    captured_stdout: bytes,
) -> None:
    terminal_bytes = (state_root / "terminal.json").read_bytes()
    inventory_bytes = (state_root / "evidence-inventory.json").read_bytes()
    manifest_path = state_root / "rehearsal-output-manifest.json"
    manifest_bytes = manifest_path.read_bytes()
    manifest = _read_json(manifest_path)
    authorization = _read_json(state_root / "authorization.json")
    request = _read_json(state_root / "request.json")
    assert set(manifest) == OUTPUT_MANIFEST_KEYS
    assert manifest["schema"] == "mrie.ir_s1_rehearsal_output_manifest.v3"
    assert manifest["publication_stage"] == "OUTPUT_WRITTEN"
    assert (
        manifest["capacity_contract_sha256"]
        == hashlib.sha256(_canonical_bytes(_capacity_contract())).hexdigest().upper()
    )
    assert manifest["total_continuous_batches"] <= CAPACITY_MAXIMUM_BATCHES_TOTAL
    assert manifest["total_continuous_samples"] <= CAPACITY_MAXIMUM_SAMPLES_TOTAL
    assert manifest["broker_registry_peak"] <= CAPACITY_CALCULATED_BROKER_RETAINED_IDENTITY_MAX
    assert manifest["coordinator_registry_peak"] <= 128
    assert manifest["aggregate_handle_peak_with_auxiliary"] == (
        manifest["broker_registry_peak"] + manifest["coordinator_registry_peak"] + 32
    )
    assert manifest["aggregate_handle_peak_with_auxiliary"] <= 288
    if manifest["capacity_fixture_command_count"] == 2:
        assert manifest["broker_registry_peak"] == CAPACITY_FIXTURE_BROKER_RETAINED_IDENTITY_PEAK
        assert (
            manifest["coordinator_registry_peak"]
            == CAPACITY_FIXTURE_COORDINATOR_RETAINED_IDENTITY_PEAK
        )
        assert (
            manifest["aggregate_handle_peak_with_auxiliary"]
            == CAPACITY_FIXTURE_AGGREGATE_HANDLE_PEAK_WITH_AUXILIARY
        )
        assert manifest["capacity_fixture_samples_per_command"] == 20
        assert manifest["capacity_fixture_total_samples"] == 40
        assert manifest["capacity_fixture_total_batches"] == 4
        assert len(list(state_root.iterdir())) == CAPACITY_FIXTURE_FINAL_JSON_RECORDS
        assert sum(path.stat().st_size for path in state_root.iterdir()) <= (
            CAPACITY_FIXTURE_FINAL_PHASE_BYTE_BOUND
        )
    assert manifest_bytes == _canonical_bytes(manifest)
    assert captured_stdout == manifest_bytes + b"\n"
    assert manifest["terminal_byte_count"] == len(terminal_bytes)
    assert manifest["terminal_sha256"] == hashlib.sha256(terminal_bytes).hexdigest().upper()
    assert manifest["evidence_inventory_byte_count"] == len(inventory_bytes)
    assert (
        manifest["evidence_inventory_sha256"] == hashlib.sha256(inventory_bytes).hexdigest().upper()
    )
    assert manifest["authorization_payload_sha256"] == authorization["authorization_payload_sha256"]
    assert (
        manifest["authorization_id"] == authorization["authorization_payload"]["authorization_id"]
    )
    assert manifest["authorization_envelope_sha256"] == request["authorization_envelope_sha256"]
    assert (
        manifest["record_contract_manifest_sha256"]
        == authorization["authorization_payload"]["record_contract_manifest_sha256"]
    )
    empty_sha256 = hashlib.sha256(b"").hexdigest().upper()
    assert manifest["broker_stdout_byte_count"] == 0
    assert manifest["broker_stdout_sha256"] == empty_sha256
    assert manifest["broker_stderr_byte_count"] == 0
    assert manifest["broker_stderr_sha256"] == empty_sha256

    command_paths = sorted(state_root.glob("command-output-*.json"))
    assert manifest["command_output_count"] == len(command_paths)
    assert len(manifest["command_outputs"]) == len(command_paths)
    for receipt, command_path in zip(manifest["command_outputs"], command_paths, strict=True):
        command_bytes = command_path.read_bytes()
        command = _read_json(command_path)
        assert set(receipt) == COMMAND_OUTPUT_RECEIPT_KEYS
        assert receipt["command_ordinal"] == command["command_ordinal"]
        assert receipt["record_byte_count"] == len(command_bytes)
        assert receipt["record_sha256"] == hashlib.sha256(command_bytes).hexdigest().upper()
        assert receipt["stderr_byte_count"] == command["stderr_byte_count"]
        assert receipt["stderr_sha256"] == command["stderr_sha256"]
        assert receipt["stdout_byte_count"] == command["stdout_byte_count"]
        assert receipt["stdout_sha256"] == command["stdout_sha256"]


def _assert_evidence_inventory(
    state_root: Path,
    terminal: dict[str, Any],
) -> None:
    inventory_path = state_root / "evidence-inventory.json"
    inventory_bytes = inventory_path.read_bytes()
    assert len(inventory_bytes) <= 65_536
    assert (
        hashlib.sha256(inventory_bytes).hexdigest().upper() == terminal["evidence_inventory_sha256"]
    )
    inventory = _read_json(inventory_path)
    assert set(inventory) == AUTHORIZATION_BINDING_KEYS | {
        "capacity_contract_sha256",
        "hard_item_cap",
        "item_count",
        "items",
        "publication_stage",
        "projected_retained_identity_peak",
        "registry_count_after_seal",
        "registry_count_before_seal",
        "retained_identity_reuse_count",
        "schema",
    }
    _assert_authorization_binding(state_root, inventory)
    assert inventory["schema"] == "mrie.ir_s1_evidence_inventory.v3"
    assert (
        inventory["capacity_contract_sha256"]
        == hashlib.sha256(_canonical_bytes(_capacity_contract())).hexdigest().upper()
    )
    assert inventory["hard_item_cap"] == CAPACITY_MAXIMUM_INVENTORY_MEMBERS
    assert inventory["publication_stage"] == "INVENTORY_SEALED"
    assert inventory["item_count"] <= CAPACITY_MAXIMUM_INVENTORY_MEMBERS
    assert len(inventory_bytes) <= 34_997
    assert inventory_bytes == _canonical_bytes(inventory)
    assert inventory["item_count"] == terminal["evidence_inventory_count"]
    assert inventory["item_count"] == len(inventory["items"])
    assert inventory["registry_count_after_seal"] == inventory["registry_count_before_seal"] + 1
    assert (
        inventory["projected_retained_identity_peak"] == inventory["registry_count_before_seal"] + 2
    )
    assert inventory["projected_retained_identity_peak"] <= 128
    assert inventory["retained_identity_reuse_count"] >= inventory["item_count"]
    assert all(path.is_file() for path in state_root.iterdir())

    item_paths = [item["relative_path"] for item in inventory["items"]]
    assert item_paths == sorted(item_paths)
    expected_paths = sorted(
        path.name
        for path in state_root.glob("*.json")
        if path.name
        not in {
            "terminal.json",
            "evidence-inventory.json",
            "rehearsal-output-manifest.json",
        }
    )
    assert item_paths == expected_paths
    contract_manifest = _record_contract_manifest()
    schema_items: list[dict[str, str]] = []
    for item in inventory["items"]:
        assert set(item) == EVIDENCE_ITEM_KEYS
        matches = _matching_record_contracts(
            item["relative_path"],
            contract_manifest,
        )
        assert len(matches) == 1
        contract = matches[0]
        assert item["max_bytes"] == contract["max_bytes"] == 65_536
        assert item["name_template"] == contract["name_template"]
        assert item["inventory_member"] is contract["inventory_member"] is True
        assert item["max_count"] == contract["max_count"]
        assert item["publication_stage"] == contract["publication_stage"] == "PRE_INVENTORY"
        assert item["schema"] == contract["schema"]
        assert item["transition"] == contract["transition"]
        assert item["writer"] == contract["writer"]
        evidence_bytes = (state_root / item["relative_path"]).read_bytes()
        assert item["byte_count"] <= item["max_bytes"]
        assert item["byte_count"] == len(evidence_bytes)
        assert item["sha256"] == hashlib.sha256(evidence_bytes).hexdigest().upper()
        assert _read_json(state_root / item["relative_path"])["schema"] == item["schema"]
        schema_items.append(
            {
                "inventory_member": item["inventory_member"],
                "max_count": item["max_count"],
                "max_bytes": item["max_bytes"],
                "name_template": item["name_template"],
                "publication_stage": item["publication_stage"],
                "relative_path": item["relative_path"],
                "schema": item["schema"],
                "transition": item["transition"],
                "writer": item["writer"],
            }
        )

    schema_inventory = {
        "items": schema_items,
        "schema": "mrie.ir_s1_evidence_schema_inventory.v1",
    }
    schema_bytes = _canonical_bytes(schema_inventory)
    assert (
        hashlib.sha256(schema_bytes).hexdigest().upper()
        == terminal["evidence_schema_inventory_sha256"]
    )


def _assert_common_terminal(
    state_root: Path,
    terminal: dict[str, Any],
    scenario: str,
) -> None:
    assert set(terminal) == TERMINAL_KEYS
    terminal_registry = _canonical_bytes(sorted(TERMINAL_KEYS))
    assert len(TERMINAL_KEYS) == 87
    assert len(terminal_registry) == 2_554
    assert hashlib.sha256(terminal_registry).hexdigest().upper() == (
        "F614CEAB66B437345E47C9F581DBE5D41AC28CB062C34E61B909244B56BC428D"
    )
    _assert_authorization_binding(state_root, terminal)
    assert terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v8"
    assert terminal["mode"] == "REHEARSE_TOOL"
    assert terminal["scenario"] == scenario
    assert terminal["status"] == "PASS_SYNTHETIC"
    assert terminal["proof_class"] == "SYNTHETIC_ORCHESTRATION_ONLY"
    assert terminal["policy_backend"] == "PROJECT_LOCAL_FAKE"
    assert terminal["bootstrap_retained_identity_count"] == (8 if scenario == "stale_state" else 7)
    bootstrap_names = [
        "authorization.json",
        "candidate-identities.json",
        "record-contracts.json",
        "request.json",
        "state-root-reservation.json",
        "stop-slot-claim.json",
        "terminal-slot-claim.json",
    ]
    if scenario == "stale_state":
        bootstrap_names.append("unexpected-state.json")
    bootstrap_manifest = [
        {
            "relative_path": bootstrap_name,
            "sha256": hashlib.sha256((state_root / bootstrap_name).read_bytes())
            .hexdigest()
            .upper(),
        }
        for bootstrap_name in bootstrap_names
    ]
    assert (
        terminal["bootstrap_retained_identity_digest_sha256"]
        == hashlib.sha256(_canonical_bytes(bootstrap_manifest)).hexdigest().upper()
    )
    reservation = _read_json(state_root / "state-root-reservation.json")
    assert set(reservation) == {"authorization_payload_sha256", "coordinator_pid", "schema"}
    assert reservation["schema"] == "mrie.ir_s1_state_root_reservation.v1"
    assert (
        reservation["authorization_payload_sha256"]
        == _authorization_binding(state_root)["authorization_payload_sha256"]
    )
    assert (
        reservation["coordinator_pid"] == _read_json(state_root / "request.json")["coordinator_pid"]
    )
    unexpected_state = state_root / "unexpected-state.json"
    if scenario == "stale_state":
        assert _read_json(unexpected_state) == {
            "injected": True,
            "schema": "mrie.ir_s1_stale_state_fixture.v1",
        }
    else:
        assert not unexpected_state.exists()
    cleanup_ready = _read_json(state_root / "broker-cleanup-ready.json")
    assert (
        terminal["job_reconciliation_receipt_sha256"]
        == cleanup_ready["job_reconciliation_receipt_sha256"]
    )
    assert (
        terminal["capacity_contract_sha256"]
        == hashlib.sha256(_canonical_bytes(_capacity_contract())).hexdigest().upper()
    )
    assert terminal["publication_stage"] == "TERMINAL_WRITTEN"
    assert re.fullmatch(r"[0-9A-F]{64}", terminal["final_continuous_batch_sha256"])
    assert 0 <= terminal["total_continuous_batches"] <= CAPACITY_MAXIMUM_BATCHES_TOTAL
    assert 0 <= terminal["total_continuous_samples"] <= CAPACITY_MAXIMUM_SAMPLES_TOTAL
    assert 0 <= terminal["broker_registry_current_count"] <= 128
    assert terminal["broker_registry_peak"] <= CAPACITY_CALCULATED_BROKER_RETAINED_IDENTITY_MAX
    assert terminal["broker_registry_new_acquisitions"] >= terminal["broker_registry_current_count"]
    assert terminal["broker_registry_releases"] >= 0
    assert terminal["broker_registry_reuses"] >= 0
    capacity_fixture = scenario == "fast_schedule_capacity_boundary"
    assert terminal["capacity_fixture_command_count"] == (2 if capacity_fixture else 0)
    assert terminal["capacity_fixture_samples_per_command"] == (20 if capacity_fixture else 0)
    assert terminal["capacity_fixture_total_samples"] == (40 if capacity_fixture else 0)
    assert terminal["capacity_fixture_total_batches"] == (4 if capacity_fixture else 0)
    assert terminal["capacity_fixture_sample41_rejected"] is capacity_fixture
    assert terminal["capacity_fixture_batch5_rejected"] is capacity_fixture
    assert terminal["capacity_fixture_handle129_rejected"] is capacity_fixture
    assert terminal["deadline_permit_binding_mismatch_rejected"] is (
        scenario == "deadline_permit_binding_mismatch"
    )
    assert 0 <= terminal["uncommitted_tail_count"] < CAPACITY_SAMPLES_PER_BATCH
    batch_records = [
        _read_json(path) for path in sorted(state_root.glob("continuous-revalidation-batch-*.json"))
    ]
    expected_chain_head = batch_records[-1]["batch_sha256"] if batch_records else "0" * 64
    expected_batch_count = len(batch_records)
    expected_sample_count = sum(record["sample_count"] for record in batch_records)
    if scenario in TIMEOUT_SCENARIOS:
        timeout = _read_json(state_root / "command-timeout-observed-0001.json")
        expected_chain_head = timeout["durable_batch_chain_sha256"]
        if timeout["uncommitted_tail_disposition"] == "FLUSH_CROSSED_DEADLINE_NOT_ADMITTED":
            expected_batch_count -= 1
        if timeout["uncommitted_tail_disposition"] == "PREDEADLINE_UNCOMMITTED_DIAGNOSTIC":
            expected_sample_count += timeout["uncommitted_tail_count"]
    assert terminal["final_continuous_batch_sha256"] == expected_chain_head
    assert terminal["total_continuous_batches"] == expected_batch_count
    assert terminal["total_continuous_samples"] == expected_sample_count
    transition_fixture = scenario in TRANSITION_FIXTURE_DEADLINE_SCENARIOS
    shorter_fixture = scenario in SHORT_FIXTURE_DEADLINE_SCENARIOS or transition_fixture
    assert terminal["command_deadline_duration_milliseconds"] == (
        BATCH_FLUSH_FIXTURE_DEADLINE_MILLISECONDS
        if scenario == "batch_flush_deadline_crossing"
        else (
            TRANSITION_FIXTURE_DEADLINE_MILLISECONDS
            if transition_fixture
            else (
                SHORT_FIXTURE_DEADLINE_MILLISECONDS
                if shorter_fixture
                else COMMAND_MAXIMUM_DURATION_MILLISECONDS
            )
        )
    )
    assert terminal["command_deadline_policy"] == (
        "AUTHORIZED_SHORTER_FIXTURE" if shorter_fixture else "UNIVERSAL_MAXIMUM"
    )
    assert (
        terminal["command_maximum_duration_milliseconds"] == COMMAND_MAXIMUM_DURATION_MILLISECONDS
    )
    assert terminal["host_boundary_authority_state"] == "NOT_GRANTED"
    assert terminal["host_boundary_authority_consumed"] is False
    assert terminal["source_authority_state"] == "NOT_GRANTED"
    assert terminal["source_authority_consumed"] is False
    assert terminal["elevation_performed"] is False
    assert terminal["firewall_access_performed"] is False
    assert terminal["host_mutation_performed"] is False
    assert terminal["external_connectivity_probe_performed"] is False
    assert terminal["network_contact_attempted"] is False
    assert terminal["source_or_protected_path_accessed"] is False
    assert terminal["job_kill_on_close"] is True
    assert terminal["job_breakaway_allowed"] is False
    no_command_context = scenario in {
        "mutate_then_throw",
        "stale_state",
        "parent_death_before_barrier",
        "parent_death_after_barrier",
    }
    expected_terminal_disposition = (
        "TIMEOUT_PRECEDENCE"
        if scenario in TIMEOUT_SCENARIOS
        else "MONITOR_OVERRUN_PREDEADLINE_ADMISSION_COMMIT"
        if scenario == "monitor_overrun"
        else "NOT_APPLICABLE_NO_COMMAND_CONTEXT"
        if no_command_context
        else "FRESH_PERMIT_CONSUMED"
    )
    assert terminal["terminal_permit_disposition"] == expected_terminal_disposition
    assert terminal["terminal_permit_consumed"] is (
        terminal["terminal_permit_disposition"]
        in {"FRESH_PERMIT_CONSUMED", "MONITOR_OVERRUN_PREDEADLINE_ADMISSION_COMMIT"}
    )
    assert terminal["terminal_competing_outcome"] == (
        "TIMEOUT" if scenario in TIMEOUT_SCENARIOS else "NONE"
    )
    if terminal["terminal_permit_disposition"] == "MONITOR_OVERRUN_PREDEADLINE_ADMISSION_COMMIT":
        terminal_permit_checked_ticks = int(
            terminal["terminal_permit_final_checked_monotonic_ticks"]
        )
        deadline_paths = sorted(state_root.glob("command-deadline-*.json"))
        assert len(deadline_paths) == 1
        deadline_path = deadline_paths[0]
        deadline = _read_json(deadline_path)
        ordinal = int(deadline["command_ordinal"])
        suffix = f"{ordinal:04d}"
        child_ready_path = state_root / f"child-ready-{suffix}.json"
        lease_path = state_root / f"start-lease-{suffix}.json"
        consumed_path = state_root / f"lease-consumed-{suffix}.json"
        overrun_path = state_root / f"monitor-overrun-observed-{suffix}.json"
        assert ordinal == 1
        assert child_ready_path.is_file()
        assert lease_path.is_file()
        assert consumed_path.is_file()
        assert overrun_path.is_file()
        assert not (state_root / f"command-timeout-observed-{suffix}.json").exists()
        assert not (state_root / f"command-output-{suffix}.json").exists()
        assert not (state_root / f"command-complete-{suffix}.json").exists()
        authorization = _authorization_binding(state_root)
        expected_terminal_transition_binding = {
            "authorization_envelope_sha256": authorization["authorization_envelope_sha256"],
            "authorization_id": authorization["authorization_id"],
            "authorization_payload_sha256": authorization["authorization_payload_sha256"],
            "capacity_contract_sha256": hashlib.sha256(_canonical_bytes(_capacity_contract()))
            .hexdigest()
            .upper(),
            "child_process_creation_filetime_utc": deadline["child_process_creation_filetime_utc"],
            "child_process_id": deadline["child_process_id"],
            "child_process_image_path": deadline["child_process_image_path"],
            "child_ready_sha256": hashlib.sha256(child_ready_path.read_bytes()).hexdigest().upper(),
            "command_binding_sha256": deadline["command_binding_sha256"],
            "command_complete_sha256": "NONE",
            "command_deadline_issued_monotonic_ticks": deadline["issued_monotonic_ticks"],
            "command_deadline_monotonic_ticks": deadline["deadline_monotonic_ticks"],
            "command_deadline_sha256": hashlib.sha256(deadline_path.read_bytes())
            .hexdigest()
            .upper(),
            "command_descriptor_sha256": deadline["command_descriptor_sha256"],
            "command_ordinal": ordinal,
            "command_output_sha256": "NONE",
            "gate_sequence": terminal["terminal_permit_gate_sequence"],
            "lease_binding_state": "CONSUMED",
            "lease_consumed_sha256": hashlib.sha256(consumed_path.read_bytes()).hexdigest().upper(),
            "lease_sha256": hashlib.sha256(lease_path.read_bytes()).hexdigest().upper(),
            "monitor_overrun_admission_monotonic_ticks": terminal[
                "terminal_permit_final_checked_monotonic_ticks"
            ],
            "monitor_overrun_evidence_name": overrun_path.name,
            "monitor_overrun_evidence_sha256": hashlib.sha256(overrun_path.read_bytes())
            .hexdigest()
            .upper(),
            "next_command_binding_sha256": "NONE",
            "stage": "MONITOR_OVERRUN_PUBLICATION_ADMISSION",
            "transition": "COMMIT_MONITOR_OVERRUN",
        }
        assert terminal_permit_checked_ticks > int(deadline["issued_monotonic_ticks"])
        assert terminal_permit_checked_ticks < int(deadline["deadline_monotonic_ticks"])
        assert terminal["terminal_permit_gate_sequence"] == 2
        assert (
            terminal["terminal_permit_transition_binding_sha256"]
            == hashlib.sha256(_canonical_bytes(expected_terminal_transition_binding))
            .hexdigest()
            .upper()
        )
    elif terminal["terminal_permit_disposition"] != "FRESH_PERMIT_CONSUMED":
        assert terminal["terminal_permit_final_checked_monotonic_ticks"] == "NONE"
        assert terminal["terminal_permit_gate_sequence"] == 0
        assert terminal["terminal_permit_transition_binding_sha256"] == "NONE"
    else:
        terminal_permit_checked_ticks = int(
            terminal["terminal_permit_final_checked_monotonic_ticks"]
        )
        assert terminal_permit_checked_ticks > 0
        assert terminal["terminal_permit_gate_sequence"] > 0
        deadline_paths = sorted(state_root.glob("command-deadline-*.json"))
        assert deadline_paths
        deadline_path = deadline_paths[-1]
        deadline = _read_json(deadline_path)
        ordinal = int(deadline["command_ordinal"])
        suffix = f"{ordinal:04d}"

        def evidence_sha256(name: str) -> str:
            path = state_root / name
            return (
                hashlib.sha256(path.read_bytes()).hexdigest().upper() if path.exists() else "NONE"
            )

        lease_path = state_root / f"start-lease-{suffix}.json"
        consumed_path = state_root / f"lease-consumed-{suffix}.json"
        rejected_path = state_root / f"lease-rejected-{suffix}.json"
        lease_binding_state = (
            "CONSUMED"
            if consumed_path.exists()
            else "REJECTED"
            if rejected_path.exists()
            else "ISSUED_NOT_CONSUMED"
            if lease_path.exists()
            else "NOT_ISSUED"
        )
        expected_terminal_transition_binding = {
            "child_process_creation_filetime_utc": deadline["child_process_creation_filetime_utc"],
            "child_process_id": deadline["child_process_id"],
            "child_process_image_path": deadline["child_process_image_path"],
            "child_ready_sha256": deadline["child_ready_sha256"],
            "command_complete_sha256": evidence_sha256(f"command-complete-{suffix}.json"),
            "command_binding_sha256": deadline["command_binding_sha256"],
            "command_descriptor_sha256": deadline["command_descriptor_sha256"],
            "command_output_sha256": evidence_sha256(f"command-output-{suffix}.json"),
            "command_ordinal": ordinal,
            "deadline_sha256": hashlib.sha256(deadline_path.read_bytes()).hexdigest().upper(),
            "gate_sequence": terminal["terminal_permit_gate_sequence"],
            "lease_binding_state": lease_binding_state,
            "lease_consumed_sha256": evidence_sha256(f"lease-consumed-{suffix}.json"),
            "lease_sha256": evidence_sha256(f"start-lease-{suffix}.json"),
            "next_command_binding_sha256": "NONE",
            "stage": "IMMEDIATELY_BEFORE_TERMINAL_ACCEPTANCE",
            "transition": "ACCEPT_SCENARIO_TERMINAL",
        }
        assert terminal_permit_checked_ticks < int(deadline["deadline_monotonic_ticks"])
        assert (
            terminal["terminal_permit_transition_binding_sha256"]
            == hashlib.sha256(_canonical_bytes(expected_terminal_transition_binding))
            .hexdigest()
            .upper()
        )
    assert terminal["child_created_before_ready"] is False
    assert terminal["zero_active_processes_before_cleanup"] is True
    conservative_residual = scenario == "mutate_then_throw" or scenario in (
        IMMEDIATE_DRIFT_SCENARIOS | CONTINUOUS_DRIFT_SCENARIOS
    )
    expected_count = 1 if scenario == "mutate_then_throw" else 2 if conservative_residual else 0
    expected_disposition = (
        "CONSERVATIVE_RESIDUAL_RETAINED"
        if conservative_residual
        else "NO_INSTANCES_CREATED"
        if scenario in {"stale_state", "parent_death_before_barrier"}
        else "EXACT_INSTANCES_REMOVED"
    )
    assert terminal["fake_instances_remaining"] is conservative_residual
    assert terminal["fake_instance_count_remaining"] == expected_count
    assert terminal["fake_cleanup_disposition"] == expected_disposition
    assert terminal["process_temp_remaining"] is False
    assert terminal["synthetic_destination_remaining"] is False
    assert re.fullmatch(r"[0-9a-f]{32}", terminal["terminal_slot_token"])
    assert terminal["expected_fault_observed"] is (scenario != "success")
    assert terminal["command_timeout_detected"] is (scenario in TIMEOUT_SCENARIOS)
    assert terminal["monitor_overrun_detected"] is (scenario == "monitor_overrun")
    assert terminal["policy_shape_tamper_rejected"] is (scenario == "policy_shape_tamper")
    assert terminal["evidence_inventory_count"] > 0
    assert len(terminal["evidence_inventory_sha256"]) == 64
    assert len(terminal["evidence_schema_inventory_sha256"]) == 64
    _assert_timeout_propagation(state_root, terminal, scenario)


def _assert_output_slot_claims(
    state_root: Path,
    terminal: dict[str, Any],
) -> None:
    claim_keys = {
        "authorization_payload_sha256",
        "coordinator_pid",
        "owner",
        "schema",
        "slot_name",
        "slot_token",
    }
    terminal_claim = _read_json(state_root / "terminal-slot-claim.json")
    stop_claim = _read_json(state_root / "stop-slot-claim.json")
    request = _read_json(state_root / "request.json")
    assert set(terminal_claim) == claim_keys
    assert set(stop_claim) == claim_keys
    assert terminal_claim["schema"] == "mrie.ir_s1_output_slot_claim.v1"
    assert stop_claim["schema"] == "mrie.ir_s1_output_slot_claim.v1"
    assert terminal_claim["owner"] == "BROKER"
    assert stop_claim["owner"] == "COORDINATOR"
    assert terminal_claim["slot_name"] == "terminal.json"
    assert stop_claim["slot_name"] == "stop-request.json"
    assert re.fullmatch(r"[0-9a-f]{32}", terminal_claim["slot_token"])
    assert re.fullmatch(r"[0-9a-f]{32}", stop_claim["slot_token"])
    assert terminal_claim["slot_token"] != stop_claim["slot_token"]
    payload_sha256 = terminal_claim["authorization_payload_sha256"]
    envelope_sha256 = request["authorization_envelope_sha256"]
    expected_terminal_token = hashlib.sha256(
        json.dumps(
            {
                "authorization_envelope_sha256": envelope_sha256,
                "authorization_payload_sha256": payload_sha256,
                "slot_name": "terminal.json",
                "token_schema": "mrie.ir_s1_output_slot_token.v1",
            },
            separators=(",", ":"),
        ).encode("utf-8")
    ).hexdigest()[:32]
    expected_stop_token = hashlib.sha256(
        json.dumps(
            {
                "authorization_envelope_sha256": envelope_sha256,
                "authorization_payload_sha256": payload_sha256,
                "slot_name": "stop-request.json",
                "token_schema": "mrie.ir_s1_output_slot_token.v1",
            },
            separators=(",", ":"),
        ).encode("utf-8")
    ).hexdigest()[:32]
    assert terminal_claim["slot_token"] == expected_terminal_token
    assert stop_claim["slot_token"] == expected_stop_token
    assert terminal["terminal_slot_token"] == terminal_claim["slot_token"]
    assert request["terminal_slot_token"] == terminal_claim["slot_token"]
    assert request["stop_slot_token"] == stop_claim["slot_token"]
    assert (
        terminal_claim["authorization_payload_sha256"] == stop_claim["authorization_payload_sha256"]
    )


def test_canonical_json_v1_and_candidate23_exact_registries_are_frozen() -> None:
    vectors = (
        (
            {
                "z": 0,
                "m": [{"b": 2, "a": 1}, "keep", None, True, False, -7],
                "a": {"z": 2, "a": 1},
            },
            "7B2261223A7B2261223A312C227A223A327D2C226D223A5B7B2261223A312C2262223A327D2C226B656570222C6E756C6C2C747275652C66616C73652C2D375D2C227A223A307D",
            "ACAC0830B9848FEC0803EC6952409BF685EACA1414CBCF7D6E235527AF234AA7",
        ),
        (
            {
                "😀": "grin",
                "\ue000": "bmp-private",
                "𐀀": "linear-b",
                "é": "precomposed",
                "e\u0301": "decomposed",
                "A": "ascii",
            },
            "7B2241223A226173636969222C2265CC81223A226465636F6D706F736564222C22C3A9223A22707265636F6D706F736564222C22EE8080223A22626D702D70726976617465222C22F0908080223A226C696E6561722D62222C22F09F9880223A226772696E227D",
            "AFC1DA737C115E68849EFAE90E42153522ABB60916A9F4EFFDAB01964FF9B253",
        ),
        (
            {
                "unicode": "\u2028\u2029",
                "text": 'quote" slash/ backslash\\',
                "control": "\x00\x08\x0c\n\r\t\x1f",
            },
            "7B22636F6E74726F6C223A225C75303030305C625C665C6E5C725C745C7530303166222C2274657874223A2271756F74655C2220736C6173682F206261636B736C6173685C5C222C22756E69636F6465223A22E280A8E280A9227D",
            "96226E942AB30B789228669400EA4150F988E573C54B323201DAAC172EEB82F5",
        ),
        (
            {"zero": 0, "max": 2**63 - 1, "min": -(2**63)},
            "7B226D6178223A393232333337323033363835343737353830372C226D696E223A2D393232333337323033363835343737353830382C227A65726F223A307D",
            "F0312149245BC3A9766E8FE6E878016C359B5B8EA0BB65CF054F49ED68900F99",
        ),
        (
            [],
            "5B5D",
            "4F53CDA18C2BAA0C0354BB5F9A3ECBE5ED12AB4D8E11BA873C2F11161202B945",
        ),
        (
            {"empty": []},
            "7B22656D707479223A5B5D7D",
            "EDA9ECA4C570ABFBEF83A18BF980B82A2FC695C64FF34854FC129E7B06F128C0",
        ),
    )
    for value, expected_hex, expected_sha256 in vectors:
        encoded = _canonical_bytes(value)
        assert encoded == bytes.fromhex(expected_hex)
        assert hashlib.sha256(encoded).hexdigest().upper() == expected_sha256
        reparsed = json.loads(encoded, object_pairs_hook=_reject_duplicate_object_pairs)
        assert _canonical_bytes(reparsed) == encoded

    assert _canonical_bytes("é") != _canonical_bytes("e\u0301")
    duplicate = bytes.fromhex("7B2261223A312C2261223A327D")
    assert len(duplicate) == 13
    with pytest.raises(ValueError, match="duplicate"):
        json.loads(duplicate, object_pairs_hook=_reject_duplicate_object_pairs)
    cyclic: list[Any] = []
    cyclic.append(cyclic)
    too_deep: object = None
    for _ in range(13):
        too_deep = [too_deep]
    invalid_values = (
        1.0,
        float("nan"),
        float("inf"),
        Decimal("1.0"),
        2**63,
        -(2**63) - 1,
        {1: "non-string-key"},
        "\ud800",
        cyclic,
        too_deep,
    )
    for invalid in invalid_values:
        with pytest.raises((TypeError, ValueError)):
            _canonical_bytes(invalid)

    compact_contract = _canonical_bytes(
        [list(specification) for specification in RECORD_CONTRACT_SPECIFICATIONS]
    )
    assert len(RECORD_CONTRACT_SPECIFICATIONS) == 41
    assert len(compact_contract) == 5_086
    assert hashlib.sha256(compact_contract).hexdigest().upper() == (
        "0F5078AFE82AC62BE9722E7B8D944AC78C62FF976F40AC3E8435E3BEBFA32F2A"
    )
    expanded_contract = _canonical_bytes(_record_contract_manifest())
    expanded_sha256 = hashlib.sha256(expanded_contract).hexdigest().upper()
    assert len(expanded_contract) == 10_857
    assert expanded_sha256 == "A5E09793ACEC6BB0C9D3E2F0F34A0813E90D28633FF5FF61591B714C08ADE800"
    assert expanded_sha256 != "0F579F4BEFF6A1D83EAF830851E591AA9C77302ED02BBE50B392927F16B96825"

    timeout_registry = _canonical_bytes(list(TIMEOUT_SCENARIO_REGISTRY))
    assert len(timeout_registry) == 276
    assert hashlib.sha256(timeout_registry).hexdigest().upper() == (
        TIMEOUT_SCENARIO_REGISTRY_SHA256
    )
    short_registry = _canonical_bytes(list(SHORT_FIXTURE_DEADLINE_SCENARIO_REGISTRY))
    assert len(short_registry) == 118
    assert hashlib.sha256(short_registry).hexdigest().upper() == (
        SHORT_FIXTURE_DEADLINE_SCENARIO_REGISTRY_SHA256
    )
    transition_registry = _canonical_bytes(list(TRANSITION_FIXTURE_DEADLINE_SCENARIO_REGISTRY))
    assert len(transition_registry) == 135
    assert hashlib.sha256(transition_registry).hexdigest().upper() == (
        TRANSITION_FIXTURE_DEADLINE_SCENARIO_REGISTRY_SHA256
    )
    assert hashlib.sha256(_canonical_bytes(sorted(COMMAND_TIMEOUT_KEYS))).hexdigest().upper() == (
        "71067DDD2A355E98E96B37BC8C771F1A5A3B45B21B3ABBC86F02366A9CCD7D4B"
    )
    assert hashlib.sha256(
        _canonical_bytes(sorted(JOB_RECONCILIATION_RECEIPT_KEYS))
    ).hexdigest().upper() == ("7833057F3D09AFCE24B526F7C98A222E2480DE1D7FB4F8E5C32CDF4C735C8498")
    terminal_registry = _canonical_bytes(sorted(TERMINAL_KEYS))
    assert len(TERMINAL_KEYS) == 87
    assert len(terminal_registry) == 2_554
    assert hashlib.sha256(terminal_registry).hexdigest().upper() == (
        "F614CEAB66B437345E47C9F581DBE5D41AC28CB062C34E61B909244B56BC428D"
    )


@pytest.mark.parametrize("scenario", SCENARIOS, ids=SCENARIOS)
def test_exact_entry_paths_contain_every_rehearsal_scenario(scenario: str) -> None:
    rehearsal_id = f"ir-s1-test-{scenario.replace('_', '-')}"
    completed = _run_coordinator(rehearsal_id, scenario)

    assert completed.returncode == 0, completed.stderr.decode(errors="replace")
    assert completed.stderr == b""
    assert completed.stdout.endswith(b"\n")
    assert completed.stdout.count(b"\n") == 1
    state_root = _state_root(rehearsal_id, scenario)
    output_manifest = json.loads(completed.stdout)
    assert output_manifest == _read_json(state_root / "rehearsal-output-manifest.json")
    terminal = _read_json(state_root / "terminal.json")
    _assert_common_terminal(state_root, terminal, scenario)
    _assert_output_slot_claims(state_root, terminal)
    _assert_record_contract_and_authorization(state_root)
    _assert_lease_chain(state_root, scenario)
    _assert_continuous_revalidation(state_root, scenario)
    _assert_drift_injection(state_root, scenario)
    _assert_output_manifest(state_root, completed.stdout)
    conservative_residual = scenario == "mutate_then_throw" or scenario in (
        IMMEDIATE_DRIFT_SCENARIOS | CONTINUOUS_DRIFT_SCENARIOS
    )
    assert (state_root / "fake-policy-backend.json").exists() is conservative_residual
    _assert_cleanup_evidence(
        state_root,
        scenario=scenario,
        fake_disposition=terminal["fake_cleanup_disposition"],
        fake_remaining=terminal["fake_instance_count_remaining"],
        cleanup_writer="COORDINATOR",
    )
    identities = _read_json(state_root / "candidate-identities.json")
    assert set(identities) == AUTHORIZATION_BINDING_KEYS | {
        "governing_identities",
        "governing_identity_count",
        "governing_identity_manifest_sha256",
        "schema",
    }
    _assert_authorization_binding(state_root, identities)
    assert identities["schema"] == "mrie.ir_s1_candidate_identities.v2"
    expected_identities = _governing_identities()
    assert identities["governing_identities"] == expected_identities
    assert identities["governing_identity_count"] == len(expected_identities) == 22
    expected_identity_manifest = {
        "identities": expected_identities,
        "schema": "mrie.ir_s1_governing_identity_manifest.v1",
    }
    assert (
        identities["governing_identity_manifest_sha256"]
        == hashlib.sha256(_canonical_bytes(expected_identity_manifest)).hexdigest().upper()
    )
    authorization_payload = _read_json(state_root / "authorization.json")["authorization_payload"]
    assert authorization_payload["governing_identities"] == expected_identities
    assert authorization_payload["governing_identity_count"] == 22
    assert (
        authorization_payload["governing_identity_manifest_sha256"]
        == identities["governing_identity_manifest_sha256"]
    )
    _assert_evidence_inventory(state_root, terminal)
    for evidence in state_root.glob("*.json"):
        _read_json(evidence)

    empty_sha256 = hashlib.sha256(b"").hexdigest().upper()
    for output_path in state_root.glob("command-output-*.json"):
        output = _read_json(output_path)
        assert set(output) == COMMAND_OUTPUT_KEYS
        _assert_authorization_binding(state_root, output)
        assert output["schema"] == "mrie.ir_s1_bounded_command_output.v3"
        deadline_path = state_root / f"command-deadline-{output['command_ordinal']:04d}.json"
        deadline = _read_json(deadline_path)
        assert (
            output["command_deadline_sha256"]
            == hashlib.sha256(deadline_path.read_bytes()).hexdigest().upper()
        )
        assert output["command_binding_sha256"] == deadline["command_binding_sha256"]
        assert output["command_descriptor_sha256"] == deadline["command_descriptor_sha256"]
        assert output["command_deadline_monotonic_ticks"] == deadline["deadline_monotonic_ticks"]
        assert int(output["admitted_monotonic_ticks"]) < int(deadline["deadline_monotonic_ticks"])
        assert output["deadline_expired"] is False
        assert output["stdout_byte_count"] == 0
        assert output["stderr_byte_count"] == 0
        assert output["stdout_sha256"] == empty_sha256
        assert output["stderr_sha256"] == empty_sha256
    for complete_path in state_root.glob("command-complete-*.json"):
        complete = _read_json(complete_path)
        assert set(complete) == COMMAND_COMPLETE_KEYS
        _assert_authorization_binding(state_root, complete)
        assert complete["schema"] == "mrie.ir_s1_command_complete.v3"
        deadline_path = state_root / f"command-deadline-{complete['command_ordinal']:04d}.json"
        deadline = _read_json(deadline_path)
        assert (
            complete["command_deadline_sha256"]
            == hashlib.sha256(deadline_path.read_bytes()).hexdigest().upper()
        )
        assert complete["command_binding_sha256"] == deadline["command_binding_sha256"]
        assert complete["command_descriptor_sha256"] == deadline["command_descriptor_sha256"]
        assert complete["command_deadline_monotonic_ticks"] == deadline["deadline_monotonic_ticks"]
        assert int(complete["admitted_monotonic_ticks"]) < int(deadline["deadline_monotonic_ticks"])
        assert complete["deadline_expired"] is False

    if scenario == "success":
        assert terminal["barrier_ready_observed"] is True
        assert terminal["suspended_assignment_verified"] is True
        assert terminal["start_lease_validated"] is True
        assert terminal["expected_fault_observed"] is False
        assert terminal["terminal_reason"] == "COMPLETE"
        assert len(list(state_root.glob("command-output-*.json"))) == 2
        assert len(list(state_root.glob("command-complete-*.json"))) == 2
    elif scenario == "mutate_then_throw":
        assert terminal["mutation_intent_recorded"] is True
        assert terminal["mutate_then_throw_conservative"] is True
        assert terminal["barrier_ready_observed"] is False
        assert terminal["terminal_reason"] == "MUTATE_THEN_THROW_CONTAINED"
        observed_throw = _read_json(state_root / "mutate-then-throw-observed.json")
        assert set(observed_throw) == AUTHORIZATION_BINDING_KEYS | {
            "exception_type",
            "schema",
            "sentinel",
        }
        _assert_authorization_binding(state_root, observed_throw)
        assert observed_throw["schema"] == "mrie.ir_s1_mutate_then_throw_observed.v1"
        assert observed_throw["sentinel"] == "EXPECTED_FAKE_MUTATION_SENTINEL"
        assert observed_throw["exception_type"] == ("MrieIrS1ExpectedFakeMutationException")
    elif scenario.endswith("_drift"):
        assert terminal["drift_detected"] is True
        assert terminal["job_terminated"] is True
        assert terminal["terminal_reason"] == f"{scenario.upper()}_CONTAINED"
    elif scenario in TIMEOUT_SCENARIOS:
        assert terminal["command_timeout_detected"] is True
        expected_reason = {
            "command_timeout": "COMMAND_TIMEOUT_CONTAINED",
            "hung_ordinary_command": "UNIVERSAL_COMMAND_TIMEOUT_CONTAINED",
            "deadline_cadence_collision": "DEADLINE_CADENCE_COLLISION_CONTAINED",
            "completion_handoff_deadline_crossing": ("COMPLETION_HANDOFF_DEADLINE_CONTAINED"),
            "deadline_revalidation_crossing": "DEADLINE_REVALIDATION_CROSSING_CONTAINED",
            "delayed_permit_consumption": "DELAYED_PERMIT_CONSUMPTION_CONTAINED",
            "batch_flush_deadline_crossing": "BATCH_FLUSH_DEADLINE_CROSSING_CONTAINED",
            "next_deadline_transition_pause": "NEXT_DEADLINE_TRANSITION_PAUSE_CONTAINED",
            "posttermination_observation_failure": (
                "POSTTERMINATION_OBSERVATION_FAILURE_RECOVERED"
            ),
        }[scenario]
        assert terminal["terminal_reason"] == expected_reason
        assert terminal["job_terminated"] is True
        deadline = _read_json(state_root / "command-deadline-0001.json")
        timeout_observed = _read_json(state_root / "command-timeout-observed-0001.json")
        assert deadline["command_ordinal"] == 1
        assert deadline["deadline_monotonic_ticks"] == timeout_observed["deadline_monotonic_ticks"]
        assert int(timeout_observed["observed_monotonic_ticks"]) >= int(
            deadline["deadline_monotonic_ticks"]
        )
        assert timeout_observed["timeout_expired"] is True
        if scenario == "posttermination_observation_failure":
            reconciliation = timeout_observed["job_reconciliation_receipt"]
            assert reconciliation["termination_sequence"] == 1
            assert reconciliation["observation_sequence_final"] >= 3
            assert reconciliation["observation_failure_count"] == 1
            assert reconciliation["active_processes_final"] == 0
    elif scenario == "monitor_overrun":
        assert terminal["monitor_overrun_detected"] is True
        assert terminal["job_terminated"] is True
        assert terminal["terminal_reason"] == "MONITOR_OVERRUN_CONTAINED"
        overrun = _read_json(state_root / "monitor-overrun-observed-0001.json")
        assert overrun["active_processes_at_terminal_observation"] == 0
        assert overrun["fixture_child_terminated"] is True
        assert overrun["termination_exit_code"] == 409
        assert overrun["observed_terminal_signal"] == "CHILD_EXITED"
        assert terminal["total_continuous_samples"] == 10
        assert not any(
            sample["cadence_sequence"] == 11
            for batch in state_root.glob("continuous-revalidation-batch-*.json")
            for sample in _read_json(batch)["samples"]
        )
    elif scenario == "fast_schedule_capacity_boundary":
        assert terminal["total_continuous_samples"] == 40
        assert terminal["total_continuous_batches"] == 4
        assert terminal["evidence_inventory_count"] == CAPACITY_FIXTURE_INVENTORY_MEMBERS
        assert terminal["broker_registry_peak"] == CAPACITY_FIXTURE_BROKER_RETAINED_IDENTITY_PEAK
        assert terminal["job_terminated"] is True
        assert {
            _read_json(path)["exit_code"] for path in state_root.glob("command-output-*.json")
        } == {410}
        assert {
            _read_json(path)["exit_code"] for path in state_root.glob("command-complete-*.json")
        } == {410}
        assert not (state_root / "continuous-revalidation-batch-0005.json").exists()
        assert {
            sample["evidence_basis"]
            for batch in state_root.glob("continuous-revalidation-batch-*.json")
            for sample in _read_json(batch)["samples"]
        } == {"SYNTHETIC_CAPACITY_BOUNDARY"}
    elif scenario == "deadline_permit_binding_mismatch":
        assert terminal["deadline_permit_binding_mismatch_rejected"] is True
        assert terminal["command_timeout_detected"] is False
        assert terminal["terminal_reason"] == "DEADLINE_PERMIT_BINDING_MISMATCH_REJECTED"
    elif scenario == "policy_shape_tamper":
        assert terminal["policy_shape_tamper_rejected"] is True
        assert terminal["terminal_reason"] == "POLICY_SHAPE_TAMPER_REJECTED"
        tamper = _read_json(state_root / "policy-tamper-observed.json")
        assert set(tamper) == AUTHORIZATION_BINDING_KEYS | {
            "all_cases_rejected",
            "case_count",
            "cases",
            "schema",
        }
        _assert_authorization_binding(state_root, tamper)
        assert tamper["schema"] == "mrie.ir_s1_fake_policy_tamper_proof.v1"
        assert tamper["all_cases_rejected"] is True
        assert tamper["case_count"] == len(tamper["cases"]) == 21
        assert len(set(tamper["cases"])) == 21
        assert {
            "ADDRESS_FILTER_SCHEMA_TAMPER",
            "APPLICATION_FILTER_SCHEMA_TAMPER",
            "INTERFACE_TYPE_FILTER_SCHEMA_TAMPER",
            "PORT_PROTOCOL_FILTER_SCHEMA_TAMPER",
            "PROFILE_FILTER_SCHEMA_TAMPER",
            "SECURITY_FILTER_SCHEMA_TAMPER",
            "SERVICE_FILTER_SCHEMA_TAMPER",
        } <= set(tamper["cases"])
    elif scenario in {"stale_lease", "replayed_lease", "stale_state"}:
        assert terminal["stale_or_replayed_lease_rejected"] is True
        assert "REJECTED" in terminal["terminal_reason"]
    elif scenario in LEASE_REJECTION_REASONS:
        rejected_ordinal = LEASE_REJECTION_ORDINALS[scenario]
        rejection = _read_json(state_root / f"lease-rejected-{rejected_ordinal:04d}.json")
        assert rejection["reason"] == LEASE_REJECTION_REASONS[scenario]
        assert terminal["stale_or_replayed_lease_rejected"] is True
        assert terminal["job_terminated"] is True
        assert terminal["terminal_reason"] == LEASE_TERMINAL_REASONS[scenario]
        _assert_recorded_processes_exited(state_root)
    elif scenario == "child_before_start":
        assert terminal["barrier_ready_observed"] is True
        assert terminal["child_created_before_ready"] is False
        assert terminal["terminal_reason"] == "CHILD_BEFORE_START_PREVENTED"
    elif scenario == "cleanup_while_active":
        cleanup_refusal = _read_json(state_root / "cleanup-refused-active-job.json")
        assert set(cleanup_refusal) == CLEANUP_REFUSAL_KEYS
        _assert_authorization_binding(state_root, cleanup_refusal)
        assert cleanup_refusal["schema"] == "mrie.ir_s1_cleanup_refusal.v1"
        assert type(cleanup_refusal["active_processes"]) is int
        assert cleanup_refusal["active_processes"] > 0
        assert cleanup_refusal["cleanup_entered"] is False
        assert cleanup_refusal["reason"] == "ACTIVE_PROCESS_PRESENT"
        assert terminal["cleanup_while_active_rejected"] is True
        assert terminal["job_terminated"] is True
        assert terminal["terminal_reason"] == "ACTIVE_CLEANUP_REJECTED"


def test_inventory_seal_failure_is_nonterminal_and_leaves_no_postseal_evidence() -> None:
    rehearsal_id = "ir-s1-test-inventory-seal-failure"
    completed = _run_coordinator(rehearsal_id, "inventory_seal_failure")
    assert completed.returncode == 0, completed.stderr.decode(errors="replace")
    assert completed.stdout == b""
    assert completed.stderr == b""
    assert not _state_root(rehearsal_id, "inventory_seal_failure").exists()


def test_capacity_cap_plus_one_is_rejected_before_state_or_authority() -> None:
    rehearsal_id = "ir-s1-test-capacity-cap-plus-one"
    completed = _run_coordinator(rehearsal_id, "capacity_cap_plus_one")
    assert completed.returncode != 0
    assert completed.stdout == b""
    assert b"IR-S1 coordinator failed closed." in completed.stderr
    assert b"VariableIsUndefined" not in completed.stderr
    assert b"PositionalParameterNotFound" not in completed.stderr
    assert b"PASS_SYNTHETIC" not in completed.stderr
    assert not _state_root(rehearsal_id, "capacity_cap_plus_one").exists()


@pytest.mark.parametrize(
    "scenario",
    BOUNDED_FAILURE_SCENARIOS,
    ids=BOUNDED_FAILURE_SCENARIOS,
)
def test_invariant_specific_broker_failures_are_bounded(scenario: str) -> None:
    rehearsal_id = (
        "ir-s1-test-mutable-backend-replacement-000000000"
        if scenario == "mutable_backend_replacement"
        else f"ir-s1-test-{scenario.replace('_', '-')}"
    )
    completed = _run_coordinator(rehearsal_id, scenario)

    assert completed.returncode != 0
    assert b"PASS_SYNTHETIC" not in completed.stdout
    state_root = _state_root(rehearsal_id, scenario)
    _assert_bounded_failure(state_root, scenario, BOUNDED_FAILURE_DETAILS[scenario])
    cleanup_writer = (
        "COORDINATOR" if scenario == "unexpected_evidence_artifact" else "COORDINATOR_AFTER_FAILURE"
    )
    _assert_local_cleanup_evidence(state_root, cleanup_writer)

    if scenario in {"authorization_file_mismatch", "identity_manifest_mismatch"}:
        authorization = _read_json(state_root / "authorization.json")
        request = _read_json(state_root / "request.json")
        if scenario == "authorization_file_mismatch":
            assert authorization != request["authorization"]
            assert (
                hashlib.sha256((state_root / "authorization.json").read_bytes()).hexdigest().upper()
                != request["authorization_envelope_sha256"]
            )
        else:
            identities = _read_json(state_root / "candidate-identities.json")
            payload = request["authorization"]["authorization_payload"]
            assert identities["governing_identity_manifest_sha256"] == "0" * 64
            assert (
                identities["governing_identity_manifest_sha256"]
                != payload["governing_identity_manifest_sha256"]
            )
        assert not (state_root / "mutation-intent.json").exists()
        assert not (state_root / "fake-policy-backend.json").exists()
        assert not (state_root / "barrier-ready.json").exists()
        assert not list(state_root.glob("child-ready-*.json"))
        assert not list(state_root.glob("start-lease-*.json"))
    elif scenario == "consumed_record_mismatch":
        _assert_mutation_ledger(state_root, scenario)
        lease_path = state_root / "start-lease-0001.json"
        consumed_path = state_root / "lease-consumed-0001.json"
        lease = _read_json(lease_path)
        consumed = _read_json(consumed_path)
        assert set(lease) == LEASE_KEYS
        assert set(consumed) == CONSUMED_LEASE_KEYS
        _assert_authorization_binding(state_root, lease)
        _assert_authorization_binding(state_root, consumed)
        assert (
            consumed["lease_sha256"] != hashlib.sha256(lease_path.read_bytes()).hexdigest().upper()
        )
        assert consumed["lease_nonce"] == lease["lease_nonce"]
        assert consumed["command_ordinal"] == lease["command_ordinal"]
        assert consumed["revalidation_sequence"] == lease["revalidation_sequence"]
        assert consumed["sequence"] == lease["sequence"]
        assert (state_root / "child-running-0001.json").is_file()
        assert not (state_root / "command-complete-0001.json").exists()
        assert not (state_root / "fake-policy-backend.json").exists()
    elif scenario == "mutable_backend_replacement":
        assert len(rehearsal_id) == 48
        assert len(str(state_root)) == CAPACITY_MAXIMUM_STATE_ROOT_CHARACTERS
        batch_path = state_root / "continuous-revalidation-batch-0004.json"
        mutable_path = state_root / "mutable-backend-swap" / "retained-original.json"
        replacement_path = state_root / "fake-policy-backend.json.replacement"
        assert len(str(batch_path)) == 224
        assert len(str(mutable_path)) == CAPACITY_MAXIMUM_DERIVED_PATH_CHARACTERS
        assert len(str(replacement_path)) < CAPACITY_MAXIMUM_DERIVED_PATH_CHARACTERS
        assert CAPACITY_HARD_PATH_CHARACTERS - len(str(mutable_path)) == 12
        _assert_mutation_ledger(state_root, scenario)
        barrier = _read_json(state_root / "barrier-ready.json")
        backend_path = state_root / "fake-policy-backend.json"
        assert set(barrier) == BARRIER_KEYS
        _assert_authorization_binding(state_root, barrier)
        assert backend_path.is_file()
        assert (
            hashlib.sha256(backend_path.read_bytes()).hexdigest().upper()
            == barrier["fake_backend_sha256"]
        )
        assert not list(state_root.glob("start-lease-*.json"))
        assert not list(state_root.glob("child-running-*.json"))
    elif scenario == "unexpected_evidence_artifact":
        artifact_name = "uncontracted-safe-name.json"
        artifact_path = state_root / artifact_name
        assert artifact_path.is_file()
        assert re.fullmatch(r"[a-z0-9][a-z0-9-]*\.json", artifact_name)
        assert len(artifact_path.read_bytes()) <= 65_536
        artifact = _read_json(artifact_path)
        assert set(artifact) == AUTHORIZATION_BINDING_KEYS | {"schema"}
        _assert_authorization_binding(state_root, artifact)
        assert artifact["schema"] == "mrie.ir_s1_uncontracted_fixture.v1"
        assert artifact_path.read_bytes() == _canonical_bytes(artifact)
        assert not _matching_record_contracts(
            artifact_name,
            _record_contract_manifest(),
        )
        _assert_record_contract_and_authorization(
            state_root,
            unadmitted_names=frozenset({artifact_name}),
        )
        _assert_cleanup_evidence(
            state_root,
            scenario=scenario,
            fake_disposition="EXACT_INSTANCES_REMOVED",
            fake_remaining=0,
            cleanup_writer="COORDINATOR",
        )
        assert not any(path.is_dir() for path in state_root.iterdir())
    elif scenario == "command_descriptor_mutation":
        _assert_mutation_ledger(state_root, scenario)
        _assert_record_contract_and_authorization(state_root)
        child_ready_path = state_root / "child-ready-0001.json"
        child_ready = _read_json(child_ready_path)
        descriptor = child_ready["command_descriptor"]
        assert set(child_ready) == CHILD_READY_KEYS
        assert set(descriptor) == COMMAND_DESCRIPTOR_KEYS
        assert descriptor["command_ordinal"] == 1
        assert descriptor["scenario"] == scenario
        assert descriptor["arguments"][-1] == "[System.Threading.Thread]::Sleep(1501)"
        assert (
            child_ready["command_descriptor_sha256"]
            != hashlib.sha256(_canonical_bytes(descriptor)).hexdigest().upper()
        )
        assert not list(state_root.glob("command-deadline-*.json"))
        assert not list(state_root.glob("start-lease-*.json"))
        assert not list(state_root.glob("lease-consumed-*.json"))
        assert not list(state_root.glob("child-running-*.json"))
        assert not list(state_root.glob("command-output-*.json"))
        assert not list(state_root.glob("command-complete-*.json"))
    elif scenario == "child_identity_replay":
        _assert_mutation_ledger(state_root, scenario)
        _assert_record_contract_and_authorization(state_root)
        _assert_lease_chain(state_root, scenario)
        first_child = _read_json(state_root / "child-ready-0001.json")
        replayed_child = _read_json(state_root / "child-ready-0002.json")
        assert set(first_child) == set(replayed_child) == CHILD_READY_KEYS
        assert first_child["command_ordinal"] == 1
        assert replayed_child["command_ordinal"] == 2
        assert (
            replayed_child["process_id"],
            replayed_child["process_creation_filetime_utc"],
            replayed_child["process_image_path"],
        ) == (
            first_child["process_id"],
            first_child["process_creation_filetime_utc"],
            first_child["process_image_path"],
        )
        assert not (state_root / "command-deadline-0002.json").exists()
        assert not (state_root / "start-lease-0002.json").exists()
        assert not (state_root / "lease-consumed-0002.json").exists()
        assert not (state_root / "child-running-0002.json").exists()
    elif scenario == "job_reconciliation_nonconvergence":
        _assert_mutation_ledger(state_root, scenario)
        _assert_record_contract_and_authorization(state_root)
        _assert_lease_chain(state_root, scenario)
        assert (state_root / "command-output-0001.json").is_file()
        assert (state_root / "command-complete-0001.json").is_file()
        assert not (state_root / "broker-cleanup-ready.json").exists()
        assert not (state_root / "fake-policy-cleanup.json").exists()
    else:
        raise AssertionError(f"Unhandled bounded failure scenario: {scenario}")

    _assert_recorded_processes_exited(state_root)


@pytest.mark.parametrize(
    ("scenario", "wait_marker", "terminal_reason"),
    PARENT_DEATH_CASES,
    ids=[case[0] for case in PARENT_DEATH_CASES],
)
def test_parent_death_terminates_job_then_cleans_exact_fake_state(
    scenario: str,
    wait_marker: str,
    terminal_reason: str,
) -> None:
    rehearsal_id = f"ir-s1-test-{scenario.replace('_', '-')}"
    state_root = _state_root(rehearsal_id, scenario)
    process = subprocess.Popen(
        _coordinator_command(rehearsal_id, scenario),
        cwd=ROOT,
        env=_minimal_environment(),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        _wait_for_path(state_root / wait_marker)
        broker_started = _read_json(state_root / "broker-started.json")
        process.kill()
        stdout, _ = process.communicate(timeout=5)
        assert process.returncode != 0
        assert stdout == b""
        _wait_for_path(state_root / "terminal.json", timeout=15)
        terminal = _read_json(state_root / "terminal.json")
        _assert_common_terminal(state_root, terminal, scenario)
        _assert_output_slot_claims(state_root, terminal)
        _assert_record_contract_and_authorization(state_root)
        _assert_evidence_inventory(state_root, terminal)
        assert not (state_root / "rehearsal-output-manifest.json").exists()
        assert terminal["coordinator_loss_detected"] is True
        assert terminal["terminal_reason"] == terminal_reason
        fake_disposition = (
            "NO_INSTANCES_CREATED"
            if scenario == "parent_death_before_barrier"
            else "EXACT_INSTANCES_REMOVED"
        )
        _assert_cleanup_evidence(
            state_root,
            scenario=scenario,
            fake_disposition=fake_disposition,
            fake_remaining=0,
            cleanup_writer="BROKER_AFTER_COORDINATOR_LOSS",
        )
        assert terminal["job_terminated"] is True

        barrier_exists = scenario != "parent_death_before_barrier"
        lease_exists = scenario in {"parent_death_after_lease", "parent_death"}
        consumed_exists = scenario == "parent_death"
        assert (state_root / "barrier-ready.json").exists() is barrier_exists
        assert (state_root / "start-lease-0001.json").exists() is lease_exists
        assert (state_root / "lease-consumed-0001.json").exists() is consumed_exists
        assert (state_root / "child-running-0001.json").exists() is consumed_exists
        assert terminal["barrier_ready_observed"] is barrier_exists
        assert terminal["suspended_assignment_verified"] is lease_exists
        assert terminal["start_lease_validated"] is consumed_exists

        _wait_for_process_exit(int(broker_started["broker_pid"]))
        _assert_recorded_processes_exited(state_root)
    finally:
        try:
            try:
                if process.poll() is None:
                    process.kill()
            finally:
                process.wait(timeout=5)
        finally:
            try:
                if process.stdout is not None:
                    process.stdout.close()
            finally:
                if process.stderr is not None:
                    process.stderr.close()


def test_terminal_is_semantically_deterministic_for_equivalent_rehearsals() -> None:
    first = _run_coordinator("ir-s1-test-repeat-a", "success")
    second = _run_coordinator("ir-s1-test-repeat-b", "success")

    assert first.returncode == 0, first.stderr.decode(errors="replace")
    assert second.returncode == 0, second.stderr.decode(errors="replace")
    first_state = _state_root("ir-s1-test-repeat-a", "success")
    second_state = _state_root("ir-s1-test-repeat-b", "success")
    _assert_record_contract_and_authorization(first_state)
    _assert_record_contract_and_authorization(second_state)
    _assert_lease_chain(first_state, "success")
    _assert_lease_chain(second_state, "success")
    _assert_output_manifest(first_state, first.stdout)
    _assert_output_manifest(second_state, second.stdout)
    first_terminal = _read_json(first_state / "terminal.json")
    second_terminal = _read_json(second_state / "terminal.json")
    _assert_common_terminal(first_state, first_terminal, "success")
    _assert_common_terminal(second_state, second_terminal, "success")
    identity_bound_fields = {
        "authorization_id",
        "authorization_payload_sha256",
        "authorization_envelope_sha256",
        "bootstrap_retained_identity_digest_sha256",
        "evidence_inventory_sha256",
        "job_reconciliation_receipt_sha256",
        "terminal_slot_token",
        "terminal_permit_final_checked_monotonic_ticks",
        "terminal_permit_transition_binding_sha256",
    }
    timing_derived_fields = {
        "broker_registry_current_count",
        "broker_registry_new_acquisitions",
        "broker_registry_peak",
        "broker_registry_releases",
        "broker_registry_reuses",
        "evidence_inventory_count",
        "evidence_schema_inventory_sha256",
        "final_continuous_batch_sha256",
        "terminal_permit_gate_sequence",
        "total_continuous_batches",
        "total_continuous_samples",
        "uncommitted_tail_count",
        "uncommitted_tail_disposition",
    }
    assert len(identity_bound_fields) == 9
    assert len(timing_derived_fields) == 13
    assert identity_bound_fields.isdisjoint(timing_derived_fields)
    invariant_fields = TERMINAL_KEYS - identity_bound_fields - timing_derived_fields
    assert len(invariant_fields) == 65
    assert first_terminal["authorization_id"] == "ir-s1-test-repeat-a"
    assert second_terminal["authorization_id"] == "ir-s1-test-repeat-b"
    for terminal in (first_terminal, second_terminal):
        for field in identity_bound_fields - {
            "authorization_id",
            "terminal_slot_token",
            "terminal_permit_final_checked_monotonic_ticks",
        }:
            assert re.fullmatch(r"[0-9A-F]{64}", terminal[field])
        assert re.fullmatch(r"[0-9a-f]{32}", terminal["terminal_slot_token"])
        assert int(terminal["terminal_permit_final_checked_monotonic_ticks"]) > 0
    assert all(first_terminal[field] != second_terminal[field] for field in identity_bound_fields)
    assert {field: first_terminal[field] for field in sorted(invariant_fields)} == {
        field: second_terminal[field] for field in sorted(invariant_fields)
    }


def test_create_once_state_and_broker_request_replay_fail_closed() -> None:
    rehearsal_id = "ir-s1-test-replay"
    completed = _run_coordinator(rehearsal_id, "success")
    assert completed.returncode == 0, completed.stderr.decode(errors="replace")
    state_root = _state_root(rehearsal_id, "success")

    repeated_coordinator = _run_coordinator(rehearsal_id, "success")
    assert repeated_coordinator.returncode != 0
    assert b"PASS_SYNTHETIC" not in repeated_coordinator.stdout

    repeated_broker = _run_broker(state_root / "request.json")
    assert repeated_broker.returncode != 0
    assert b"PASS_SYNTHETIC" not in repeated_broker.stdout


def test_broker_rejects_non_derived_and_reparse_request_paths() -> None:
    outside = _run_broker(ROOT / "pyproject.toml")
    assert outside.returncode != 0
    assert b"The broker request is outside the IR-S1 boundary tree." in outside.stderr
    assert b"VariableIsUndefined" not in outside.stderr
    assert b"PositionalParameterNotFound" not in outside.stderr
    assert b"PASS_SYNTHETIC" not in outside.stdout

    rehearsal_id = "ir-s1-test-reparse"
    completed = _run_coordinator(rehearsal_id, "success")
    assert completed.returncode == 0, completed.stderr.decode(errors="replace")
    state_root = _state_root(rehearsal_id, "success")
    linked_state = state_root / "request-link"
    linked = subprocess.run(
        [str(COMMAND), "/d", "/c", "mklink", "/J", str(linked_state), str(state_root)],
        cwd=ROOT,
        env=_minimal_environment(),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=10,
    )
    assert linked.returncode == 0, linked.stderr.decode(errors="replace")
    try:
        rejected = _run_broker(linked_state / "request.json")
        assert rejected.returncode != 0
        assert b"PASS_SYNTHETIC" not in rejected.stdout
    finally:
        os.rmdir(linked_state)


def test_entry_surface_is_rehearsal_only_and_contains_no_forbidden_operation() -> None:
    coordinator = COORDINATOR.read_text(encoding="utf-8")
    broker = BROKER.read_text(encoding="utf-8")
    combined = coordinator + "\n" + broker

    assert '[ValidateSet("REHEARSE_TOOL")]' in coordinator
    assert '[ValidateSet("REHEARSE_TOOL")]' in broker
    for source in (coordinator, broker):
        assert "[Parameter(ValueFromRemainingArguments = $true)]" in source
        assert "[object[]]$UnexpectedArguments = @()" in source
        assert "if ($UnexpectedArguments.Count -ne 0)" in source
        assert "$args" not in source
    assert "scripts/ir_r1_no_egress_broker.ps1" in coordinator
    assert "reports\\ir-s1-boundary" in combined
    forbidden = (
        "Get-NetFirewallRule",
        "New-NetFirewallRule",
        "Set-NetFirewallRule",
        "Remove-NetFirewallRule",
        "Get-NetFirewallProfile",
        "Set-NetFirewallProfile",
        "Get-NetFirewallPortFilter",
        "Get-NetFirewallAddressFilter",
        "Get-Service",
        "Set-Service",
        "Start-Service",
        "Stop-Service",
        "Restart-Service",
        "Invoke-WebRequest",
        "Invoke-RestMethod",
        "Test-NetConnection",
        "Resolve-DnsName",
        "System.Net.",
        "Invoke-Expression",
        "ScriptBlock]::Create",
        "-Verb RunAs",
        "query1.finance.yahoo.com",
        "query2.finance.yahoo.com",
        "data/raw/yahoo",
        "data/private",
        "M:\\",
    )
    for value in forbidden:
        assert value not in combined


def test_command_deadline_policy_has_no_optional_or_scenario_only_path() -> None:
    _assert_canonical_capacity_sentinels_match_every_exact_byte_bound()
    coordinator = COORDINATOR.read_text(encoding="utf-8")
    broker = BROKER.read_text(encoding="utf-8")

    def replace_unique_static_mutation(
        source: str,
        target: str,
        replacement: str,
    ) -> str:
        assert source.count(target) == 1
        return source.replace(target, replacement, 1)

    def swap_unique_static_mutation(
        source: str,
        first: str,
        second: str,
        *,
        sentinel: str,
    ) -> str:
        assert source.count(first) == 1
        assert source.count(second) == 1
        assert sentinel not in source
        mutated = replace_unique_static_mutation(source, first, sentinel)
        mutated = replace_unique_static_mutation(mutated, second, first)
        return replace_unique_static_mutation(mutated, sentinel, second)

    assert re.search(r"\$timeoutDeadline\b", broker) is None
    assert 'if ($scenario -eq "command_timeout") {' not in broker
    assert "$commandMaximumDurationMilliseconds = 10000" in coordinator
    assert "$commandMaximumDurationMilliseconds = 10000" in broker
    assert "$shortFixtureDeadlineMilliseconds = 2500" in coordinator
    assert "$shortFixtureDeadlineMilliseconds = 2500" in broker
    assert "$transitionFixtureDeadlineMilliseconds = 9000" in coordinator
    assert "$transitionFixtureDeadlineMilliseconds = 9000" in broker
    assert "$batchFlushFixtureDeadlineMilliseconds = 6000" in coordinator
    assert "$batchFlushFixtureDeadlineMilliseconds = 6000" in broker
    for registry_sha256 in (
        "3FE47A16E98B80D71BA6C411E9E047ED0FD9FC83281AC41C87282548492AB9CB",
        "268B5A944654103A3FFCA3D9BCA466C55F79828A8E2B6F4D71665933F9C6EC55",
    ):
        assert registry_sha256 in coordinator
        assert registry_sha256 in broker
    short_registry_block = """$shortFixtureDeadlineScenarios = @(
    "batch_flush_deadline_crossing",
    "command_timeout",
    "deadline_cadence_collision",
    "posttermination_observation_failure"
)"""
    transition_registry_block = """$transitionFixtureDeadlineScenarios = @(
    "completion_handoff_deadline_crossing",
    "deadline_revalidation_crossing",
    "delayed_permit_consumption",
    "next_deadline_transition_pause"
)"""
    for source in (coordinator, broker):
        assert source.count(short_registry_block) == 1
        assert source.count(transition_registry_block) == 1
        assert "$shortFixtureDeadlineScenarioRegistryBytes.Length -ne 118" in source
        assert "$transitionFixtureDeadlineScenarioRegistryBytes.Length -ne 135" in source
        assert "$maxSamples -ne $capacityMaximumSamplesPerCommand" in source
        assert "$maxBatchesPerCommand -ne $capacityMaximumBatchesPerCommand" in source
        assert "$maxSamples -gt $capacityMaximumSamplesPerCommand" not in source
    assert "$monitorOverrunForcedObservationMilliseconds = 5500" in broker
    assert "$monitorOverrunReconciliationTimeoutMilliseconds = 1000" in broker
    assert "$monitorOverrunPublicationReserveMilliseconds = 1000" in broker
    assert "$monitorOverrunRequiredBudgetMilliseconds = 7500" in broker
    assert "$continuousCadenceMilliseconds = 500" in coordinator
    assert broker.count("$continuousCadenceMilliseconds = 500") == 2
    wait_helper_start = broker.index("function Wait-UntilIrS1MonotonicTicks {")
    wait_helper_end = broker.index("\nfunction Get-IrS1CapacityContract {", wait_helper_start)
    wait_helper = broker[wait_helper_start:wait_helper_end]
    for wait_fragment in (
        "$TargetTicks -le 0 -or $frequency -le 0",
        "$observedTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()",
        "if ($observedTicks -ge $TargetTicks)",
        "$remainingTicks = $TargetTicks - $observedTicks",
        "[System.Math]::Ceiling(",
        "[System.Math]::Max(1, [System.Math]::Min(20, $remainingMilliseconds))",
    ):
        assert wait_fragment in wait_helper
    assert wait_helper.count("return") == 1
    assert "return $" not in wait_helper
    assert broker.count("Wait-UntilIrS1MonotonicTicks") == 7
    assert broker.count("-TargetTicks ([long]$context.DeadlineTicks)") == 2
    assert broker.count("-TargetTicks $CommandDeadlineTicks") == 2
    assert (
        broker.count("-TargetTicks ([long]$script:activeCommandDeadlineContext.DeadlineTicks)") == 1
    )
    assert broker.count("-TargetTicks ([long]$completionHandoffPermit.Permit.DeadlineTicks)") == 1
    assert "Start-Sleep -Milliseconds ($commandDeadlineDurationMilliseconds + 100)" not in broker
    assert "(($fullBatchFixtureSamplesPerBatch + 1) * $continuousCadenceMilliseconds)" in broker
    assert broker.count("return (Write-MonitorOverrunEvidence `") == 5
    assert broker.count("-BoundMilliseconds $monitorOverrunReconciliationTimeoutMilliseconds") == 1
    assert broker.count("-BoundMilliseconds $jobReconciliationTimeoutMilliseconds") == 3
    assert "ExistingReconciliationReceipt" not in broker
    for failure_detail in (
        "MONITOR_OVERRUN_RECONCILIATION_BUDGET_EXHAUSTED",
        "MONITOR_OVERRUN_PUBLICATION_BUDGET_EXHAUSTED",
    ):
        assert broker.count(f'$script:failureDetail = "{failure_detail}"') == 1
    assert "MONITOR_OVERRUN_PUBLICATION_DEADLINE_EXHAUSTED" not in broker
    assert '$sample.Outcome -cin @("TIMEOUT", "MONITOR_OVERRUN")' in broker
    monitor_helper_start = broker.index("function Write-MonitorOverrunEvidence {")
    timeout_result_start = broker.index("function New-CommandTimeoutResult {")
    monitor_helper = broker[monitor_helper_start:timeout_result_start]
    monitor_helper_deadline = monitor_helper.index(
        "if ($ObservedMonotonicTicks -ge $CommandDeadlineTicks)"
    )
    monitor_helper_interval = monitor_helper.index(
        "if ($ObservedMonotonicTicks -lt $intervalDeadlineTicks)"
    )
    monitor_helper_child_exit = monitor_helper.index(
        'if ($ObservedTerminalSignal -ceq "CHILD_EXITED")'
    )
    monitor_helper_reconciliation = monitor_helper.index(
        "$overrunReconciliation = Invoke-TerminateFirstBoundedJobReconciliation"
    )
    assert (
        monitor_helper_deadline
        < monitor_helper_interval
        < monitor_helper_child_exit
        < monitor_helper_reconciliation
    )
    assert monitor_helper.index("$beforeOverrunReconciliationTicks = ") < monitor_helper.index(
        "$overrunReconciliation = Invoke-TerminateFirstBoundedJobReconciliation"
    )
    assert monitor_helper.index("$afterOverrunReconciliationTicks = ") < monitor_helper.index(
        "Write-CreateOnceJsonBeforeDeadline"
    )
    assert "-PublicationDeadlineTicks $CommandDeadlineTicks" in monitor_helper
    assert 'if ($overrunPublication.Disposition -ceq "DEADLINE_REJECTED") {' in monitor_helper
    assert (
        'if ($overrunPublication.Disposition -cne "PUBLISHED_STRICT_RETAINED") {' in monitor_helper
    )
    assert '$overrunContext.State = "MONITOR_OVERRUN_COMMITTED"' in monitor_helper
    assert monitor_helper.index("$script:monitorOverrunDetected = $true") < monitor_helper.index(
        '$overrunContext.State = "MONITOR_OVERRUN_COMMITTED"'
    )
    assert "MONITOR_OVERRUN_PUBLICATION_ADMISSION_DEADLINE" in monitor_helper
    assert monitor_helper.count("return New-CommandTimeoutResult `") == 4
    assert "$afterOverrunPublicationTicks" not in broker
    assert "MONITOR_OVERRUN_AFTER_PUBLICATION_DEADLINE" not in broker
    assert '$monitorResult.Outcome -cnotin @("TIMEOUT", "MONITOR_OVERRUN") -and' in broker
    monitor_loop_start = broker.index("function Invoke-ContinuousChildMonitoring {")
    monitor_loop_end = broker.index("\nfunction Assert-ValidStopRequest {", monitor_loop_start)
    monitor_loop = broker[monitor_loop_start:monitor_loop_end]
    assert "$beforeTerminalObservationTicks -ge $intervalDeadlineTicks" not in monitor_loop
    observed_terminal_signal_derivation = "\n".join(
        (
            "        $activeProcesses = [MrieIrS1BrokerJob]::Active($jobHandle)",
            "        $commandCompleteObserved = [System.IO.File]::Exists($CompletePath)",
            "        $observedTerminalSignal = if (-not $coordinatorAlive) {",
            '            "COORDINATOR_LOST"',
            "        }",
            "        elseif ($stopRequested) {",
            '            "STOP_REQUESTED"',
            "        }",
            "        elseif ($commandCompleteObserved -or $activeProcesses -eq 0) {",
            '            "CHILD_EXITED"',
            "        }",
            "        else {",
            '            "NONE"',
            "        }",
            "        $afterTerminalObservationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()",
        )
    )
    assert monitor_loop.count(observed_terminal_signal_derivation) == 1
    after_job_deadline = monitor_loop.index(
        '-PrecedenceStage "AFTER_JOB_AND_COMPLETION_OBSERVATION"'
    )
    child_exit_guard = monitor_loop.index(
        'if ($observedTerminalSignal -ceq "CHILD_EXITED")', after_job_deadline
    )
    child_exit_return = monitor_loop.index(
        'Outcome = "CHILD_EXITED"; SampleCount = $commandSampleCount', child_exit_guard
    )
    cadence_overrun = monitor_loop.index(
        "if ($afterTerminalObservationTicks -ge $intervalDeadlineTicks)", child_exit_return
    )
    sample_admission = monitor_loop.index(
        "$sample = Write-ContinuousRevalidationSample", cadence_overrun
    )
    assert (
        after_job_deadline
        < child_exit_guard
        < child_exit_return
        < cadence_overrun
        < sample_admission
    )
    after_sample_ticks = monitor_loop.index(
        "$afterSampleTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()",
        sample_admission,
    )
    after_sample_deadline = monitor_loop.index(
        '-PrecedenceStage "AFTER_SAMPLE_ADMISSION"', after_sample_ticks
    )
    scheduled_update = monitor_loop.index(
        "$scheduledTicks = Add-CheckedMonotonicTicks", after_sample_deadline
    )
    loop_continue = monitor_loop.index("            continue", scheduled_update)
    assert (
        sample_admission
        < after_sample_ticks
        < after_sample_deadline
        < scheduled_update
        < loop_continue
    )
    forced_overrun_marker = "if ($forceDeadlineCrossingDuringTerminalObservation) {"
    assert monitor_loop.count(forced_overrun_marker) == 1
    forced_overrun_start = monitor_loop.index(forced_overrun_marker)
    forced_overrun_end = monitor_loop.index(
        "$beforeCoordinatorObservationTicks =", forced_overrun_start
    )
    forced_overrun_source = monitor_loop[forced_overrun_start:forced_overrun_end]
    forced_overrun_signal = '-ObservedTerminalSignal "NONE"'
    assert forced_overrun_source.count(forced_overrun_signal) == 1
    mutated_forced_overrun_source = forced_overrun_source.replace(
        forced_overrun_signal,
        '-ObservedTerminalSignal "CHILD_EXITED"',
        1,
    )
    assert forced_overrun_signal not in mutated_forced_overrun_source
    assert '"WINDOWS_POWERSHELL_SHORT_1500MS_V1"' in coordinator
    assert '"WINDOWS_POWERSHELL_SHORT_1500MS_V1"' in broker
    assert '"WINDOWS_POWERSHELL_OVERRUN_8000MS_V1"' in coordinator
    assert '"WINDOWS_POWERSHELL_OVERRUN_8000MS_V1"' in broker
    assert '"[System.Threading.Thread]::Sleep(1500)"' in coordinator
    assert '"[System.Threading.Thread]::Sleep(1500)"' in broker
    assert '"[System.Threading.Thread]::Sleep(8000)"' in coordinator
    assert '"[System.Threading.Thread]::Sleep(8000)"' in broker
    for source in (coordinator, broker):
        assert '"command_timeout"' in source
        assert '"deadline_cadence_collision"' in source
        assert '"completion_handoff_deadline_crossing"' in source
    assert '"hung_ordinary_command"' in coordinator
    assert '"hung_ordinary_command"' in broker

    loop_anchor = "for ($ordinal = 1; $ordinal -le $commandCount; $ordinal++) {"
    loop_start = broker.index(
        loop_anchor, broker.index("if ($barrierReady -and -not $coordinatorLoss)")
    )
    readiness_wait = broker.index(
        "$readinessObserved = Wait-ForPathOrLoss",
        loop_start,
    )
    binding_acquisition = broker.index(
        "$commandBinding = Get-RetainedCommandBinding",
        loop_start,
    )
    deadline_issue = broker.index(
        "$issuedDeadline = Publish-CommandDeadlineForBinding -CommandOrdinal $ordinal",
        loop_start,
    )
    assert loop_start < readiness_wait < binding_acquisition < deadline_issue
    assert 'throw "The Job Object was not empty between commands."' not in broker
    capacity_start = broker.index("function Invoke-SyntheticCapacityBoundarySamples {")
    capacity_end = broker.index(
        "\nfunction Invoke-ContinuousChildMonitoring {",
        capacity_start,
    )
    capacity_source = broker[capacity_start:capacity_end]
    batch_start = broker.index("function Write-ContinuousRevalidationBatch {")
    sample_start = broker.index("function Write-ContinuousRevalidationSample {", batch_start)
    batch_source = broker[batch_start:sample_start]
    sample_end = broker.index("\nfunction Assert-IrS1SampleCapacity {", sample_start)
    sample_source = broker[sample_start:sample_end]
    exact_target_selector = """$expectedSamplesPerBatch = if ($scenario -cin @(
        "batch_flush_deadline_crossing",
        "monitor_overrun"
    )) {
        $fullBatchFixtureSamplesPerBatch
    }
    elseif ($scenario -ceq "fast_schedule_capacity_boundary") {
        $capacityFixtureSamplesPerBatch
    }
    else {
        $capacitySamplesPerBatch
    }"""
    assert broker.count(exact_target_selector) == 2
    assert (
        "$samples.Count -gt $expectedSamplesPerBatch -or (-not $Partial -and "
        "$samples.Count -ne $expectedSamplesPerBatch)"
    ) in batch_source
    assert (
        "$script:observationState.BatchBuffer.Count -eq $expectedSamplesPerBatch" in sample_source
    )
    assert (
        capacity_source.count(
            "$script:observationState.BatchBuffer.Count -eq $capacityFixtureSamplesPerBatch"
        )
        == 1
    )
    assert sample_source.count(").Length -gt 1900") == 1
    assert capacity_source.count(").Length -gt 1900") == 1

    def governed_batch_threshold_contract_holds(source: str) -> bool:
        try:
            fixture_start = source.index("function Invoke-SyntheticCapacityBoundarySamples {")
            fixture_end = source.index(
                "\nfunction Invoke-ContinuousChildMonitoring {", fixture_start
            )
            fixture_source = source[fixture_start:fixture_end]
        except ValueError:
            return False
        return (
            source.count("$capacitySamplesPerBatch = 20") == 1
            and source.count("$capacityFixtureSamplesPerBatch = 19") == 1
            and source.count("$fullBatchFixtureSamplesPerBatch = 10") == 1
            and source.count(exact_target_selector) == 2
            and source.count("($capacitySamplesPerBatch * $continuousCadenceMilliseconds) -ne") == 1
            and source.count("($capacityFixtureSamplesPerBatch + 1) -ne $maxSamples") == 1
            and source.count("(2 * $fullBatchFixtureSamplesPerBatch) -ne $maxSamples") == 1
            and fixture_source.count(
                "$script:observationState.BatchBuffer.Count -eq $capacityFixtureSamplesPerBatch"
            )
            == 1
            and "capacity_fixture_samples_per_batch" not in source
        )

    assert governed_batch_threshold_contract_holds(broker)
    threshold_mutations = (
        replace_unique_static_mutation(
            broker,
            "$capacitySamplesPerBatch = 20",
            "$capacitySamplesPerBatch = 19",
        ),
        replace_unique_static_mutation(
            broker,
            "$capacityFixtureSamplesPerBatch = 19",
            "$capacityFixtureSamplesPerBatch = 20",
        ),
        replace_unique_static_mutation(
            broker,
            "$fullBatchFixtureSamplesPerBatch = 10",
            "$fullBatchFixtureSamplesPerBatch = 20",
        ),
        broker.replace(
            exact_target_selector,
            exact_target_selector.replace(
                "$capacityFixtureSamplesPerBatch",
                "$capacitySamplesPerBatch",
                1,
            ),
            1,
        ),
    )
    for threshold_mutation in threshold_mutations:
        assert not governed_batch_threshold_contract_holds(threshold_mutation)

    exact_tail_before = capacity_source.index("$script:observationState.BatchBuffer.Count -ne 1")
    exact_tail_flush = capacity_source.index(
        "$syntheticTailResult = Write-ContinuousRevalidationBatch",
        exact_tail_before,
    )
    exact_tail_partial = capacity_source.index("-Partial", exact_tail_flush)
    exact_tail_after = capacity_source.index(
        "$script:observationState.BatchBuffer.Count -ne 0",
        exact_tail_partial,
    )
    assert exact_tail_before < exact_tail_flush < exact_tail_partial < exact_tail_after
    for source in (coordinator, broker):
        assert "-TargetBytes 1900" in source
        assert (
            "-TargetBytes (2048 + ($capacitySamplesPerBatch * "
            "$sampleSentinelBytes.Length) + $capacitySamplesPerBatch)"
        ) in source
        assert (
            "-TargetBytes (8192 + (($capacitySamplesPerBatch - 1) * "
            "$sampleSentinelBytes.Length) + ($capacitySamplesPerBatch - 1))"
        ) in source
        assert "$batchSentinelBytes.Length -ne 40068" in source
        assert "$timeoutTailSentinelBytes.Length -ne 44311" in source
        assert "([long]$capacitySamplesPerBatch * $cadenceTicks) -lt $deadlineTicks" in source
    capacity_reconciliation = capacity_source.index(
        "$capacityReconciliation = Invoke-TerminateFirstBoundedJobReconciliation"
    )
    capacity_purpose = capacity_source.index(
        '-Purpose "CAPACITY_FIXTURE_COMPLETION"',
        capacity_reconciliation,
    )
    capacity_zero_guard = capacity_source.index(
        "if ($capacityReconciliation.active_processes_final -ne 0)",
        capacity_purpose,
    )
    capacity_completion = capacity_source.index(
        "$script:syntheticCapacityCommandsCompleted++",
        capacity_zero_guard,
    )
    assert capacity_reconciliation < capacity_purpose < capacity_zero_guard < capacity_completion

    def independent_command_evidence_binding_holds(source: str) -> bool:
        try:
            evidence_start = source.index("function Add-CoordinatorCommandEvidence {")
            evidence_end = source.index("\nfunction Write-EvidenceInventory {", evidence_start)
            evidence = source[evidence_start:evidence_end]
            output_identity = evidence.index("$outputIdentity = Add-RetainedPathIdentity")
            output_read = evidence.index(
                "$output = Read-StrictJson -Path $outputPath -Identity $outputIdentity"
            )
            output_hash = evidence.index(
                "$outputSha256 = Get-FileSha256 -Path $outputPath -Identity $outputIdentity"
            )
            output_provenance = evidence.index(
                'Add-EvidenceProvenance -Path $outputPath -Writer "COORDINATOR"'
            )
            output_absence = evidence.index(
                "An absent coordinator command-output artifact has a retained hash binding."
            )
            output_conflict = evidence.index(
                "A coordinator command-output artifact conflicts with its retained hash binding."
            )
            output_assignment = evidence.index(
                "$script:activeCommandDeadlineContext.CommandOutputSha256 = $outputSha256"
            )
            complete_identity = evidence.index("$completeIdentity = Add-RetainedPathIdentity")
            complete_read = evidence.index(
                "$complete = Read-StrictJson -Path $completePath -Identity $completeIdentity"
            )
            complete_hash = evidence.index(
                "$completeSha256 = Get-FileSha256 -Path $completePath -Identity $completeIdentity"
            )
            complete_provenance = evidence.index(
                'Add-EvidenceProvenance -Path $completePath -Writer "COORDINATOR"'
            )
            complete_absence = evidence.index(
                "An absent coordinator command-complete artifact has a retained hash binding."
            )
            complete_requires_output = evidence.index('$outputSha256 -ceq "NONE" -or')
            complete_conflict = evidence.index(
                "A coordinator command-complete artifact conflicts with its retained hash binding."
            )
            complete_assignment = evidence.index(
                "$script:activeCommandDeadlineContext.CommandCompleteSha256 = $completeSha256"
            )
            normal_call = source.index(
                "            Add-CoordinatorCommandEvidence -MaximumOrdinal $ordinal"
            )
            normal_binding_assertion = source.index(
                "Completed command evidence lacks independent retained hash bindings.", normal_call
            )
            normal_permit = source.index(
                "$completionHandoffPermit = Resolve-ActiveCommandDeadline", normal_binding_assertion
            )
            post_call = source.index(
                "    Add-CoordinatorCommandEvidence -MaximumOrdinal $commandCount"
            )
            post_retention = source.index("    Assert-RetainedPathIdentities", post_call)
            post_terminal = source.index(
                "    if ($null -eq $script:activeCommandDeadlineContext)", post_retention
            )
        except ValueError:
            return False
        return (
            output_identity
            < output_read
            < output_hash
            < output_provenance
            < output_absence
            < output_conflict
            < output_assignment
            < complete_identity
            < complete_read
            < complete_hash
            < complete_provenance
            < complete_absence
            < complete_requires_output
            < complete_conflict
            < complete_assignment
            and '-cnotin @("NONE", $outputSha256)' in evidence
            and '-cnotin @("NONE", $completeSha256)' in evidence
            and '$script:activeCommandDeadlineContext.State -cin @("ACTIVE", "ACCEPTED")'
            in evidence
            and normal_call < normal_binding_assertion < normal_permit
            and post_call < post_retention < post_terminal
            and source.count("Add-CoordinatorCommandEvidence") == 3
        )

    assert independent_command_evidence_binding_holds(broker)
    for binding_mutation in (
        replace_unique_static_mutation(
            broker,
            "$outputIdentity = Add-RetainedPathIdentity",
            "$outputIdentity = $null # removed retained identity",
        ),
        replace_unique_static_mutation(
            broker,
            "$completeIdentity = Add-RetainedPathIdentity",
            "$completeIdentity = $null # removed retained identity",
        ),
        replace_unique_static_mutation(
            broker,
            'Add-EvidenceProvenance -Path $outputPath -Writer "COORDINATOR"',
            'Add-EvidenceProvenance -Path $outputPath -Writer "BROKER"',
        ),
        replace_unique_static_mutation(
            broker,
            "    Add-CoordinatorCommandEvidence -MaximumOrdinal $commandCount",
            "",
        ),
    ):
        assert not independent_command_evidence_binding_holds(binding_mutation)

    assert "[long]$TimeoutDeadline = 0" not in broker
    assert "function Wait-ForCommandPathOrLoss" in broker
    assert "[Parameter(Mandatory = $true)][long]$CommandDeadlineTicks" in broker
    for precedence_stage in (
        "START_LEASE_RESPONSE_WAIT",
        "COMMAND_COMPLETION_WAIT",
    ):
        assert f'-PrecedenceStage "{precedence_stage}"' in broker
    assert "-TimeoutMilliseconds $firstCommandReadinessTimeoutMilliseconds" in broker
    assert "-TimeoutMilliseconds $leaseResponseTimeout" not in broker
    assert "Wait-ForPathOrLoss -Paths @($completePath, $stopPath)" not in broker
    for precedence_stage in (
        "BEFORE_PRESTART_PUBLICATION",
        "BEFORE_START_LEASE_PUBLICATION",
        "AFTER_MONITOR_RETURN",
    ):
        assert f'-PrecedenceStage "{precedence_stage}"' in broker
    assert "$beforeLeaseConsumptionTicks" in coordinator
    assert "$immediatePreResumeTicks -ge $deadlineTicks" in coordinator
    coordinator = COORDINATOR.read_text(encoding="utf-8")
    broker = BROKER.read_text(encoding="utf-8")
    combined = coordinator + "\n" + broker

    for source in (coordinator, broker):
        assert "$compactRecordContractBytes.Length -ne 5086" in source
        assert "0F5078AFE82AC62BE9722E7B8D944AC78C62FF976F40AC3E8435E3BEBFA32F2A" in source
        assert "A5E09793ACEC6BB0C9D3E2F0F34A0813E90D28633FF5FF61591B714C08ADE800" in source
        assert "585B1EA947E2E499D97AF3EE3D0C0BF445BDC04E34E93389E96A1CCA50E3927E" not in source
        assert "815F0F06D002544F4888D24A9DA1679B961A126F6B363A1EE8512338C9A2E0F9" not in source
    assert "$recordContractBytes.Length -ne 10857" in coordinator
    assert "$expectedRecordContractBytes.Length -ne 10857" in broker

    for literal in (
        "$capacityMaximumCommands = 2",
        "$capacityMaximumSamplesPerCommand = 20",
        "$capacityMaximumSamplesTotal = 40",
        "$capacitySamplesPerBatch = 20",
        "$capacityFixtureSamplesPerBatch = 19",
        "$fullBatchFixtureSamplesPerBatch = 10",
        "$capacityMaximumBatchesPerCommand = 2",
        "$capacityMaximumBatchesTotal = 4",
        "$capacityFixedPreInventoryRecords = 49",
        "$capacityMaximumInventoryMembers = 53",
        "$capacityMaximumFinalJsonRecords = 56",
        "$capacityHardRootEntryCap = 60",
        "$capacityHardEvidenceByteCeiling = 8388608",
        "$capacityCalculatedEvidenceBytes = 3705017",
        "$capacityMaximumStateRootCharacters = 184",
        "$capacityMaximumDerivedPathCharacters = 228",
        "$capacityHardPathCharacters = 240",
        "$capacityRetainedIdentityCapPerProcess = 128",
        "$capacityAuxiliaryHandleCapPerProcess = 16",
        "$capacityAggregateSupervisoryHandleCap = 288",
        'half_open_cadence_formula = "1+floor((D-1)/C)"',
        'schema = "mrie.ir_s1_capacity_contract.v3"',
    ):
        assert combined.count(literal) >= 2
    assert "function Resolve-ActiveCommandDeadline" in broker
    assert "function Use-DeadlineTransitionPermit" in broker
    assert "function Write-ContinuousRevalidationBatch" in broker
    assert 'schema = "mrie.ir_s1_continuous_revalidation_batch.v2"' in broker
    assert '"AFTER_COMPLETION_JOB_AND_POLICY_HANDOFF"' in broker
    assert '"IMMEDIATELY_BEFORE_NEXT_COMMAND_DEADLINE"' in broker
    assert '"IMMEDIATELY_BEFORE_TERMINAL_ACCEPTANCE"' in broker
    assert "FLUSH_CROSSED_DEADLINE_NOT_ADMITTED" in broker
    assert "PREDEADLINE_UNCOMMITTED_DIAGNOSTIC" in broker
    assert "if ($items.Count -ge $capacityMaximumInventoryMembers)" in broker
    assert 'if ($scenario -eq "completion_handoff_deadline_crossing")' in broker
    assert (
        broker.count("public static void Terminate(MrieIrS1BrokerJobHandle job, uint exitCode)")
        == 1
    )
    assert "public static void Stop(" not in broker
    assert "private const uint StopAccess" not in broker
    assert "private const uint QueryAccess = 0x0004;" in broker
    assert "private const uint TerminateAccess = 0x0008;" in broker
    assert "TerminateJobObject(job, exitCode)" in broker
    assert "[MrieIrS1BrokerJob]::Terminate($jobHandle,$ExitCode)" in broker
    for exit_code in (197, 408, 409, 410):
        assert f"-ExitCode {exit_code}" in broker

    permit_start = broker.index("$permit = [pscustomobject]@{")
    permit_end = broker.index("$script:activeDeadlineTransitionPermit = $permit", permit_start)
    permit_fields = set(
        re.findall(r"(?m)^\s{8}([A-Z][A-Za-z0-9]+)\s*=", broker[permit_start:permit_end])
    )
    assert permit_fields == {
        "CheckedMonotonicTicks",
        "ChildProcessCreationFileTimeUtc",
        "ChildProcessId",
        "ChildProcessImagePath",
        "ChildReadySha256",
        "CommandBindingSha256",
        "CommandDescriptorSha256",
        "CommandOrdinal",
        "CompetingTerminalSignal",
        "Consumed",
        "DeadlinePolicySha256",
        "DeadlineSha256",
        "DeadlineTicks",
        "GateSequence",
        "LeaseBindingState",
        "LeaseSha256",
        "NextCommandBindingSha256",
        "PermitSchema",
        "SampleCount",
        "Stage",
        "Transition",
        "TransitionBindingSha256",
    }
    for stage, transition in {
        "AFTER_CONTINUOUS_BATCH_WRITE": "ADMIT_CONTINUOUS_BATCH",
        "IMMEDIATELY_BEFORE_NEXT_COMMAND_DEADLINE": "ISSUE_NEXT_COMMAND_DEADLINE",
        "AFTER_COMPLETION_JOB_AND_POLICY_HANDOFF": "ACCEPT_COMMAND_COMPLETION",
        "IMMEDIATELY_BEFORE_TERMINAL_ACCEPTANCE": "ACCEPT_SCENARIO_TERMINAL",
    }.items():
        assert f'{stage} = "{transition}"' in broker
    assert "[object]::ReferenceEquals($Permit, $script:activeDeadlineTransitionPermit)" in broker
    permit_consumer_start = broker.index("function Use-DeadlineTransitionPermit")
    permit_reread = broker.index(
        "$context.DeadlineIdentity.ReadAllBytes($maxRecordBytes)",
        permit_consumer_start,
    )
    permit_binding_check = broker.index("$valid = (", permit_consumer_start)
    assert permit_consumer_start < permit_reread < permit_binding_check
    assert "$consumptionDeadlineSha256 -ceq [string]$Permit.DeadlineSha256" in broker
    assert '($Stage + "_AFTER_RETAINED_DEADLINE_REVALIDATION")' in broker
    assert '(([string]$Permit.Stage) + "_FINAL_ADJACENT_CONSUMPTION")' in broker

    def final_adjacent_batch_nonadmission_holds(source: str) -> bool:
        try:
            consumer_start = source.index("function Use-DeadlineTransitionPermit")
            consumer_end = source.index(
                "\nfunction Write-ContinuousRevalidationBatch {", consumer_start
            )
            consumer = source[consumer_start:consumer_end]
            final_ticks = consumer.index("$finalAdjacentMonotonicTicks = ")
            deadline_guard = consumer.index(
                "if ($finalAdjacentMonotonicTicks -ge [long]$context.DeadlineTicks)",
                final_ticks,
            )
            permit_consumed = consumer.index("$Permit.Consumed = $true", deadline_guard)
            active_permit_clear = consumer.index(
                "$script:activeDeadlineTransitionPermit = $null", permit_consumed
            )
            pending_predicate = consumer.index(
                """        if (
            $Transition -ceq "ADMIT_CONTINUOUS_BATCH" -and
            $null -eq $script:pendingBatchAdmission
        ) {""",
                active_permit_clear,
            )
            pending_throw = consumer.index(
                'throw "A deadline-crossed batch permit lacks its pending admission."',
                pending_predicate,
            )
            transition_guard = consumer.index(
                'if ($Transition -ceq "ADMIT_CONTINUOUS_BATCH") {', pending_throw
            )
            buffer_clear = consumer.index("BatchBuffer = @()", transition_guard)
            durable_sequence = consumer.index(
                "DurableBatchSequence = [int]$script:observationState.DurableBatchSequence",
                buffer_clear,
            )
            durable_hash = consumer.index(
                "DurableBatchHash = [string]$script:observationState.DurableBatchHash",
                durable_sequence,
            )
            disposition = consumer.index(
                'UncommittedTailDisposition = "FLUSH_CROSSED_DEADLINE_NOT_ADMITTED"',
                durable_hash,
            )
            pending_clear = consumer.index("$script:pendingBatchAdmission = $null", disposition)
            timeout_return = consumer.index("return New-CommandTimeoutResult `", pending_clear)
        except ValueError:
            return False
        return (
            final_ticks
            < deadline_guard
            < permit_consumed
            < active_permit_clear
            < pending_predicate
            < pending_throw
            < transition_guard
            < buffer_clear
            < durable_sequence
            < durable_hash
            < disposition
            < pending_clear
            < timeout_return
            and consumer.count(
                'throw "A deadline-crossed batch permit lacks its pending admission."'
            )
            == 1
            and consumer.count(
                """        if (
            $Transition -ceq "ADMIT_CONTINUOUS_BATCH" -and
            $null -eq $script:pendingBatchAdmission
        ) {"""
            )
            == 1
        )

    assert final_adjacent_batch_nonadmission_holds(broker)
    final_adjacent_cleanup = """        if ($Transition -ceq "ADMIT_CONTINUOUS_BATCH") {
            $script:observationState = [pscustomobject]@{
                CadenceSequence = [int]$script:observationState.CadenceSequence
                LastObservedTicks = [long]$script:observationState.LastObservedTicks
                LastAdmissionTicks = [long]$script:observationState.LastAdmissionTicks
                BatchBuffer = @()
                DurableBatchSequence = [int]$script:observationState.DurableBatchSequence
                DurableBatchHash = [string]$script:observationState.DurableBatchHash
                UncommittedTailDisposition = "FLUSH_CROSSED_DEADLINE_NOT_ADMITTED"
            }
            $script:pendingBatchAdmission = $null
        }
"""
    assert broker.count(final_adjacent_cleanup) == 1
    assert not final_adjacent_batch_nonadmission_holds(
        replace_unique_static_mutation(broker, final_adjacent_cleanup, "")
    )
    deadline_guard_and_permit_consumption = """    if ($finalAdjacentMonotonicTicks -ge [long]$context.DeadlineTicks) {
        $Permit.Consumed = $true
        $script:activeDeadlineTransitionPermit = $null
"""
    for final_adjacent_mutation in (
        replace_unique_static_mutation(
            broker,
            "$null -eq $script:pendingBatchAdmission",
            "$null -ne $script:pendingBatchAdmission",
        ),
        replace_unique_static_mutation(
            broker,
            deadline_guard_and_permit_consumption,
            """    if ($finalAdjacentMonotonicTicks -ge [long]$context.DeadlineTicks) {
""",
        ),
        replace_unique_static_mutation(
            broker,
            final_adjacent_cleanup,
            final_adjacent_cleanup.replace(
                "BatchBuffer = @()", "BatchBuffer = @($script:observationState.BatchBuffer)"
            ),
        ),
        replace_unique_static_mutation(
            broker,
            final_adjacent_cleanup,
            final_adjacent_cleanup.replace(
                'UncommittedTailDisposition = "FLUSH_CROSSED_DEADLINE_NOT_ADMITTED"',
                'UncommittedTailDisposition = "NONE"',
            ),
        ),
        replace_unique_static_mutation(
            broker,
            final_adjacent_cleanup,
            final_adjacent_cleanup.replace("$script:pendingBatchAdmission = $null", ""),
        ),
    ):
        assert not final_adjacent_batch_nonadmission_holds(final_adjacent_mutation)
    outer_timeout_tail_guard = """            if ($monitorResult.Outcome -ceq "TIMEOUT") {
                if ($null -ne $script:pendingBatchAdmission) {
                    throw "A timeout retained a pending batch admission."
                }
                if ($script:observationState.BatchBuffer.Count -gt 0) {
                    $script:observationState.UncommittedTailDisposition = "PREDEADLINE_UNCOMMITTED_DIAGNOSTIC"
                }
            }
"""
    assert broker.count(outer_timeout_tail_guard) == 1
    assert "function Invoke-TerminateFirstBoundedJobReconciliation" in broker
    reconciliation_start = broker.index("function Invoke-TerminateFirstBoundedJobReconciliation")
    reconciliation_started = broker.index(
        "$startedTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()", reconciliation_start
    )
    reconciliation_bound = broker.index(
        "$boundTicks = ConvertTo-CheckedMonotonicTicks -Milliseconds $BoundMilliseconds",
        reconciliation_started,
    )
    reconciliation_deadline = broker.index(
        "$absoluteDeadlineTicks = Add-CheckedMonotonicTicks", reconciliation_bound
    )
    reconciliation_terminate = broker.index(
        "[MrieIrS1BrokerJob]::Terminate($jobHandle,$ExitCode)", reconciliation_deadline
    )
    reconciliation_after_terminate = broker.index(
        "$afterTerminationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()",
        reconciliation_terminate,
    )
    reconciliation_immediate_bound = broker.index(
        "if ($afterTerminationTicks -ge $absoluteDeadlineTicks)",
        reconciliation_after_terminate,
    )
    reconciliation_loop_sample = broker.index(
        "$nowTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()",
        reconciliation_immediate_bound,
    )
    reconciliation_loop_bound = broker.index(
        "if ($nowTicks -ge $absoluteDeadlineTicks)", reconciliation_loop_sample
    )
    reconciliation_observation = broker.index(
        "[MrieIrS1BrokerJob]::Active($jobHandle)", reconciliation_loop_bound
    )
    assert (
        reconciliation_start
        < reconciliation_started
        < reconciliation_bound
        < reconciliation_deadline
        < reconciliation_terminate
        < reconciliation_after_terminate
        < reconciliation_immediate_bound
        < reconciliation_loop_sample
        < reconciliation_loop_bound
        < reconciliation_observation
    )
    reconciliation_timer_mutation = replace_unique_static_mutation(
        broker,
        "$startedTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()",
        "$startedTicks = 0",
    )
    mutated_reconciliation_start = reconciliation_timer_mutation.index(
        "function Invoke-TerminateFirstBoundedJobReconciliation"
    )
    assert (
        "$startedTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()"
        not in reconciliation_timer_mutation[mutated_reconciliation_start:]
    )
    assert "$jobReconciliationTimeoutMilliseconds = 5000" in broker

    observation_start = broker.index("$script:observationState = [pscustomobject]@{")
    observation_end = broker.index("}", observation_start)
    observation_fields = set(
        re.findall(
            r"(?m)^\s{4}([A-Z][A-Za-z0-9]+)\s*=",
            broker[observation_start:observation_end],
        )
    )
    assert observation_fields == {
        "BatchBuffer",
        "CadenceSequence",
        "DurableBatchHash",
        "DurableBatchSequence",
        "LastAdmissionTicks",
        "LastObservedTicks",
        "UncommittedTailDisposition",
    }
    assert "SYNTHETIC_CAPACITY_BOUNDARY" in broker
    assert "ACTUAL_MONOTONIC_REVALIDATION" in broker
    assert "$capacityFixtureSamplesPerCommand = 20" in combined
    assert "$capacityFixtureTotalSamples = 40" in combined
    assert "$capacityFixtureTotalBatches = 4" in combined
    assert "$capacityFixtureInventoryMembers = 38" in combined
    assert "$capacityFixtureFinalJsonRecords = 41" in combined
    assert "$capacityFixtureFinalPhaseByteBound = 2556750" in combined
    assert "$calculatedFixtureInventoryBytes -ne 25382" in combined
    assert "$capacityFixtureCoordinatorRetainedIdentityPeak = 56" in combined
    assert "$capacityFixtureAggregateHandlePeakWithAuxiliary = 154" in combined
    assert "[System.StringComparer]::OrdinalIgnoreCase" in broker
    assert "CreateWriteFlush" in combined
    for source in (coordinator, broker):
        assert "private const uint FileReadAttributes = 0x00000080;" in source
        assert "(isDirectory ? FileReadAttributes : GenericRead)" in source
        assert "private static MrieIrS1RetainedPath OpenWithCapabilities(" in source
        strict_open_signature = (
            "private static MrieIrS1RetainedPath OpenWithCapabilities(\n"
            "        string path,\n"
            "        bool isDirectory,\n"
            "        bool requireSingleLink,\n"
            "        bool allowDelete,\n"
            "        bool shareWrite,\n"
            "        bool shareDelete)"
        )
        assert source.count(strict_open_signature) == 1
        assert source.count("OpenWithCapabilities(") == (6 if source == broker else 5)
        assert "SharedWriterExpected" not in source
        assert "sharedWriterExpected" not in source
        assert "writeAccessRetained" not in source
        assert "expectSharedWriter" not in source
        assert "retainWriteAccess" not in source
        assert '$canonicalPath.StartsWith(\n            $boundaryBase + "\\",' not in source
        assert "private const uint MoveFileWriteThrough = 0x00000008;" in source
        assert "private static extern bool MoveFileEx(" in source
        assert "MoveFileReplaceExisting" not in source
        assert 'string stagingPath = finalPath + ".pending";' in source
        assert (
            "stagingPath, access, 0, IntPtr.Zero, CreateNew, OpenReparsePoint, IntPtr.Zero"
        ) in source
        assert "!String.Equals(stagingPath, FinalPath(handle)" in source
        assert "if (!MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough))" in source
        create_signature = "public static MrieIrS1CreateOnceDeadlineResult CreateWriteFlush("
        create_start = source.index(create_signature)
        create_end = source.index("public static MrieIrS1RetainedPath Open(\n", create_start)
        create_source = source[create_start:create_end]
        assert "public sealed class MrieIrS1CreateOnceDeadlineResult" in source
        assert (
            "private static MrieIrS1CreateOnceDeadlineResult CreateWriteFlushCore(" in create_source
        )
        atomic_markers = (
            "FlushFileBuffers(handle)",
            "Failed staged create-once write left namespace residue.",
            "handle.Dispose();\n        SafeFileHandle stagedReadHandle = CreateFile(",
            "ShareRead | ShareDelete",
            "Staged read identity changed before publication admission.",
            "Staged create-once identity changed immediately before publication.",
            "MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough)",
            "moved = true;",
            "Published create-once identity changed across atomic rename.",
            "finalIdentity = Open(",
            "Strict final identity disagrees with the staged publication identity.",
            '"PUBLISHED_STRICT_RETAINED",',
            '"PUBLISHED_UNACCEPTED_RECOVERY_RETAINED",',
            '"PUBLISHED_UNACCEPTED_UNVERIFIED",',
        )
        atomic_indexes = [create_source.index(marker) for marker in atomic_markers]
        assert atomic_indexes == sorted(atomic_indexes)
        if source == broker:
            assert "CreateWriteFlushBeforeDeadline(" in create_source
            deadline_markers = (
                "Staged create-once identity changed immediately before publication.",
                "System.Diagnostics.Stopwatch.GetTimestamp()",
                "if (enforceDeadline && admissionTicks >= deadlineTicks)",
                "using (MrieIrS1RetainedPath stagedIdentity = OpenWithCapabilities(\n"
                "                    stagingPath, false, requireSingleLink, true, false, true)",
                "Same(stagedInformation, stagedIdentity.snapshot, false)",
                "stagedIdentity.DeleteExact();",
                '"DEADLINE_REJECTED", admissionTicks, null, null, 0);',
                "MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough)",
            )
            deadline_indexes = [create_source.index(marker) for marker in deadline_markers]
            assert deadline_indexes == sorted(deadline_indexes)
        else:
            assert "CreateWriteFlushBeforeDeadline(" not in create_source
        assert source.count("new MrieIrS1CreateOnceDeadlineResult(") == (
            6 if source == broker else 5
        )
        assert "public MrieIrS1RetainedPath RecoveryIdentity { get; private set; }" in source
        assert "public int FailureHResult { get; private set; }" in source
        assert "System.IO.Directory.Exists(stagingPath)" in create_source
        assert "System.IO.File.Exists(finalPath)" in create_source
        assert "System.IO.Directory.Exists(finalPath)" in create_source
        move_start = create_source.index(
            "if (!MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough))"
        )
        prepublication_cleanup = create_source.index(
            "Failed prepublication bridge identity cannot authorize cleanup.", move_start
        )
        post_move_source = create_source[move_start:prepublication_cleanup]
        assert "DeleteExact" not in post_move_source
        assert "File.Delete" not in post_move_source
        assert "Directory.Delete" not in post_move_source
        assert "CreateFile(\n            path, access" not in create_source
        assert source.count("(shareWrite ? ShareWrite : 0)") == 1
        assert "(isDirectory ? ShareWrite : 0)" not in source
        assert "(shareDelete ? ShareDelete : 0)" in source
        assert ("allowDelete,\n            isDirectory,\n            allowDelete);") in source
        assert (
            source.count(
                "handle,\n                expected,\n                isDirectory,\n"
                "                requireSingleLink,\n                allowDelete,\n"
                "                information"
            )
            == 1
        )
        assert (
            source.count(
                "singleLinkRequired,\n            false,\n"
                "            directory,\n            deleteAllowed))"
            )
            == 1
        )
        assert '$maximumPublicationPath = ($maximumMutablePath + ".pending").Length' in source
        assert '$prospectivePublicationPath = $maximumDerived + ".pending".Length' in source
        assert "$maximumPublicationPath -ne 236" in source
        assert "$prospectivePublicationPath -gt $capacityHardPathCharacters" in source
        assert '$maximumPublicationPath = $maximumDerived + ".pending".Length' not in source
        assert '"mrie.ir_s1_stop_request.v2"' in source
    assert "SharedWriterExpected" not in combined
    assert "-SharedWriterExpected" not in combined
    deadline_wrapper = broker[
        broker.index("function Write-CreateOnceJsonBeforeDeadline {") : broker.index(
            "function Write-ReplaceJson {"
        )
    ]
    assert deadline_wrapper.count('$CommitContext.State = "ACTIVE"') == 2
    assert deadline_wrapper.count('$CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_ARMED"') == 1
    assert (
        deadline_wrapper.count(
            '$CommitContext.State = "MONITOR_OVERRUN_PUBLISHED_PENDING_VALIDATION"'
        )
        == 1
    )
    assert (
        deadline_wrapper.count(
            '$CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"'
        )
        == 6
    )
    assert deadline_wrapper.count("$script:createOnceCommittedFailure = $true") == 5
    assert broker.count("CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE") == 14
    for source in (coordinator, broker):
        assert source.count("$script:createOnceRecoveryIdentities = @()") == 1
        assert "$script:pendingCreateOnceRecoveryIdentity = $null" in source
        assert "foreach ($recoveryIdentity in @($script:createOnceRecoveryIdentities))" in source
        assert "$script:pendingCreateOnceRecoveryIdentity.Dispose()" in source
    timeout_guard_states = (
        "        $script:activeCommandDeadlineContext.State -in @(\n"
        '            "MONITOR_OVERRUN_PUBLICATION_ARMED",\n'
        '            "MONITOR_OVERRUN_PUBLISHED_PENDING_VALIDATION",\n'
        '            "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED",\n'
        '            "MONITOR_OVERRUN_COMMITTED",\n'
        '            "MONITOR_OVERRUN_TERMINAL_ACCEPTED"\n'
        "        )"
    )
    assert broker.count(timeout_guard_states) == 2
    assert '$script:activeCommandDeadlineContext.State -cne "MONITOR_OVERRUN_COMMITTED"' in broker
    assert '$overrunTerminalContext.State = "MONITOR_OVERRUN_TERMINAL_ACCEPTED"' in broker
    assert (
        '$script:terminalPermitDisposition = "MONITOR_OVERRUN_PREDEADLINE_ADMISSION_COMMIT"'
        in broker
    )

    candidate61_retained_admission_block = (
        "            FileInformation retainedStagedInformation = "
        "Information(stagedReadHandle);\n"
        "            if (\n"
        "                !Same(stagedInformation, retainedStagedInformation, false) ||\n"
        "                !String.Equals(stagingPath, FinalPath(stagedReadHandle), "
        "StringComparison.OrdinalIgnoreCase))\n"
        '                throw new InvalidOperationException("Staged read identity '
        'changed before publication admission.");'
    )
    candidate61_immediate_admission_block = (
        "            if (\n"
        "                !Same(stagedInformation, Information(stagedReadHandle), false) ||\n"
        "                !String.Equals(stagingPath, FinalPath(stagedReadHandle), "
        "StringComparison.OrdinalIgnoreCase))\n"
        '                throw new InvalidOperationException("Staged create-once identity '
        'changed immediately before publication.");\n'
        "            admissionTicks = enforceDeadline\n"
        "                ? System.Diagnostics.Stopwatch.GetTimestamp()\n"
        "                : 0;\n"
        "            if (enforceDeadline && admissionTicks >= deadlineTicks)"
    )
    candidate61_coordinator_immediate_block = (
        "            if (\n"
        "                !Same(stagedInformation, Information(stagedReadHandle), false) ||\n"
        "                !String.Equals(stagingPath, FinalPath(stagedReadHandle), "
        "StringComparison.OrdinalIgnoreCase))\n"
        '                throw new InvalidOperationException("Staged create-once identity '
        'changed immediately before publication.");\n'
        "            if (!MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough))"
    )
    candidate61_postmove_bridge_block = (
        "                if (\n"
        "                    !Same(stagedInformation, Information(stagedReadHandle), false) ||\n"
        "                    !String.Equals(finalPath, FinalPath(stagedReadHandle), "
        "StringComparison.OrdinalIgnoreCase))\n"
        '                    throw new InvalidOperationException("Published create-once '
        'identity changed across atomic rename.");'
    )
    candidate61_strict_final_block = (
        "                if (\n"
        "                    !Same(stagedInformation, finalIdentity.snapshot, false) ||\n"
        "                    !Same(stagedInformation, Information(stagedReadHandle), false) ||\n"
        "                    !String.Equals(finalPath, FinalPath(stagedReadHandle), "
        "StringComparison.OrdinalIgnoreCase))\n"
        '                    throw new InvalidOperationException("Strict final identity '
        'disagrees with the staged publication identity.");'
    )
    candidate61_coordinator_strict_final_block = (
        candidate61_strict_final_block + "\n                stagedReadHandle.Dispose();\n"
        "                stagedReadHandle = null;\n"
        "                return new MrieIrS1CreateOnceDeadlineResult(\n"
        '                    "PUBLISHED_STRICT_RETAINED", 0, finalIdentity, null, 0);'
    )
    candidate61_failed_bridge_cleanup_block = (
        "                    if (\n"
        "                        !Same(stagedInformation, stagedCleanupIdentity.snapshot, "
        "false) ||\n"
        "                        !String.Equals(stagingPath, "
        "FinalPath(stagedCleanupIdentity.retained), "
        "StringComparison.OrdinalIgnoreCase))\n"
        '                        throw new InvalidOperationException("Failed staged bridge '
        'acquisition cannot authorize cleanup.");\n'
        "                    stagedCleanupIdentity.DeleteExact();"
    )
    candidate61_prepublication_cleanup_block = (
        "                        if (\n"
        "                            !Same(stagedInformation, "
        "stagedCleanupIdentity.snapshot, false) ||\n"
        "                            !Same(bridgeInformation, "
        "stagedCleanupIdentity.snapshot, false))\n"
        '                            throw new InvalidOperationException("Failed '
        'prepublication cleanup identity is invalid.");\n'
        "                        stagedCleanupIdentity.DeleteExact();"
    )
    candidate61_initial_write_cleanup_block = (
        "            try\n"
        "            {\n"
        "                var disposition = new FileDispositionInformation { "
        "DeleteFile = true };\n"
        "                if (!SetFileInformationByHandle(\n"
        "                    handle,\n"
        "                    FileDispositionInfo,\n"
        "                    ref disposition,\n"
        "                    (uint)Marshal.SizeOf(typeof(FileDispositionInformation))))\n"
        "                    throw new Win32Exception(Marshal.GetLastWin32Error());\n"
        "            }\n"
        "            finally\n"
        "            {\n"
        "                handle.Dispose();\n"
        "            }\n"
        "            if (\n"
        "                System.IO.File.Exists(stagingPath) ||\n"
        "                System.IO.Directory.Exists(stagingPath))\n"
        '                throw new InvalidOperationException("Failed staged create-once '
        'write left namespace residue.");'
    )
    candidate61_exclusive_staged_create = (
        "        SafeFileHandle handle = CreateFile(\n"
        "            stagingPath, access, 0, IntPtr.Zero, CreateNew, "
        "OpenReparsePoint, IntPtr.Zero);"
    )
    candidate61_writer_close_before_bridge = (
        "        handle.Dispose();\n        SafeFileHandle stagedReadHandle = CreateFile("
    )
    candidate61_ordinary_create_wrapper_call = (
        "    $publication = [MrieIrS1RetainedPath]::CreateWriteFlush(\n"
        "        $canonicalPath, $bytes, $true, $false\n"
        "    )"
    )
    candidate61_coordinator_ordinary_create_forward = (
        "        return CreateWriteFlushCore(\n"
        "            path, bytes, requireSingleLink, allowDelete);"
    )
    candidate61_broker_ordinary_create_forward = (
        "        return CreateWriteFlushCore(\n"
        "            path, bytes, requireSingleLink, allowDelete, 0, false);"
    )
    candidate61_replacement_fixture_writer = (
        '    if ($Path.EndsWith(".replacement", [System.StringComparison]::Ordinal)) {\n'
        "        $stream = New-Object System.IO.FileStream(\n"
        "            $Path, [System.IO.FileMode]::CreateNew, "
        "[System.IO.FileAccess]::Write,\n"
        "            [System.IO.FileShare]::None\n"
        "        )\n"
        "        try { $stream.Write($bytes, 0, $bytes.Length); $stream.Flush($true) }\n"
        "        finally { $stream.Dispose() }\n"
        "        return\n"
        "    }"
    )
    candidate61_staged_path_capacity = (
        '    $maximumPublicationPath = ($maximumMutablePath + ".pending").Length\n'
        '    $prospectivePublicationPath = $maximumDerived + ".pending".Length\n'
        "    if (\n"
        "        $maximumRoot.Length -ne 184 -or\n"
        "        $maximumBatchPath.Length -ne 224 -or\n"
        "        $maximumMutablePath.Length -ne 228 -or\n"
        "        $root.Length -gt $capacityMaximumStateRootCharacters -or\n"
        "        $batchSentinel.Length -gt 224 -or\n"
        "        $mutableSentinel.Length -gt 228 -or\n"
        "        $maximumDerived -ne $mutableSentinel.Length -or\n"
        "        $maximumDerived -gt $capacityMaximumDerivedPathCharacters -or\n"
        "        $maximumPublicationPath -ne 236 -or\n"
        "        $maximumPublicationPath -gt $capacityHardPathCharacters -or\n"
        "        $prospectivePublicationPath -gt $capacityHardPathCharacters\n"
        "    ) {\n"
        '        throw "The evidence path capacity is infeasible before state-root creation."'
    )
    candidate61_retention_initialization = (
        "$script:createOnceCommittedFailure = $false\n"
        "$script:createOnceRecoveryIdentities = @()\n"
        "$script:pendingCreateOnceRecoveryIdentity = $null"
    )
    candidate61_registry_failure_transfer = (
        "        if ($null -ne $script:pendingCreateOnceRecoveryIdentity) {\n"
        "            $script:createOnceRecoveryIdentities += "
        "$script:pendingCreateOnceRecoveryIdentity\n"
        "            $script:pendingCreateOnceRecoveryIdentity = $null\n"
        "        }"
    )
    candidate61_broker_ordinary_registry_transfer = (
        candidate61_registry_failure_transfer + "\n        $script:failureDetail = "
        '"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"'
    )
    candidate61_ordinary_strict_result_shape = (
        "        if (\n"
        "            $null -eq $publication.Identity -or\n"
        "            $null -ne $publication.RecoveryIdentity -or\n"
        "            $publication.AdmissionTicks -ne 0 -or\n"
        "            $publication.FailureHResult -ne 0\n"
        "        ) {"
    )
    candidate61_ordinary_unaccepted_result_shape = (
        "        if (\n"
        "            $null -ne $publication.Identity -or\n"
        "            $publication.AdmissionTicks -ne 0 -or\n"
        "            $publication.FailureHResult -eq 0 -or\n"
        "            (\n"
        "                $publication.Disposition -ceq "
        '"PUBLISHED_UNACCEPTED_RECOVERY_RETAINED" -and\n'
        "                $null -eq $publication.RecoveryIdentity\n"
        "            ) -or\n"
        "            (\n"
        "                $publication.Disposition -ceq "
        '"PUBLISHED_UNACCEPTED_UNVERIFIED" -and\n'
        "                $null -ne $publication.RecoveryIdentity\n"
        "            )\n"
        "        ) {"
    )
    candidate61_deadline_wrapper_call = (
        "    try {\n"
        "        $publication = [MrieIrS1RetainedPath]::CreateWriteFlushBeforeDeadline(\n"
        "            $canonicalPath, $bytes, $true, $false, $PublicationDeadlineTicks\n"
        "        )\n"
        "    }\n"
        "    catch {\n"
        '        $CommitContext.State = "ACTIVE"\n'
        "        throw\n"
        "    }"
    )
    candidate61_deadline_rejected_result_shape = (
        "        if (\n"
        "            $null -ne $publication.Identity -or\n"
        "            $null -ne $publication.RecoveryIdentity -or\n"
        "            $publication.FailureHResult -ne 0 -or\n"
        "            $publication.AdmissionTicks -lt $PublicationDeadlineTicks\n"
        "        ) {"
    )
    candidate61_deadline_unaccepted_result_shape = (
        "        if (\n"
        "            $null -ne $publication.Identity -or\n"
        "            $publication.AdmissionTicks -le 0 -or\n"
        "            $publication.AdmissionTicks -ge $PublicationDeadlineTicks -or\n"
        "            $publication.FailureHResult -eq 0 -or\n"
        "            (\n"
        "                $publication.Disposition -ceq "
        '"PUBLISHED_UNACCEPTED_RECOVERY_RETAINED" -and\n'
        "                $null -eq $publication.RecoveryIdentity\n"
        "            ) -or\n"
        "            (\n"
        "                $publication.Disposition -ceq "
        '"PUBLISHED_UNACCEPTED_UNVERIFIED" -and\n'
        "                $null -ne $publication.RecoveryIdentity\n"
        "            )\n"
        "        ) {"
    )
    candidate61_deadline_strict_result_shape = (
        "    if (\n"
        "        $null -eq $createdIdentity -or\n"
        "        $null -ne $publication.RecoveryIdentity -or\n"
        "        $publication.AdmissionTicks -le 0 -or\n"
        "        $publication.AdmissionTicks -ge $PublicationDeadlineTicks -or\n"
        "        $publication.FailureHResult -ne 0\n"
        "    ) {"
    )
    candidate61_deadline_invalid_unaccepted_handling = (
        "        $script:createOnceCommittedFailure = $true\n"
        + candidate61_deadline_unaccepted_result_shape
        + "\n            if ($null -ne $publication.Identity) {\n"
        "                $script:createOnceRecoveryIdentities += $publication.Identity\n"
        "            }\n"
        "            if ($null -ne $publication.RecoveryIdentity) {\n"
        "                $script:createOnceRecoveryIdentities += "
        "$publication.RecoveryIdentity\n"
        "            }\n"
        "            $CommitContext.State = "
        '"MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"\n'
        "            $script:failureDetail = "
        '"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"\n'
        '            throw "A committed deadline-aware publication returned an invalid '
        'recovery result."\n'
        "        }"
    )
    candidate61_deadline_unaccepted_handling = (
        "        if ($null -ne $publication.RecoveryIdentity) {\n"
        "            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity\n"
        "        }\n"
        '        $CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"\n'
        "        $script:failureDetail = "
        '"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"\n'
        '        throw "Deadline-aware create-once publication committed without strict '
        'final retention."'
    )
    candidate61_deadline_unknown_handling = (
        '    if ($publication.Disposition -cne "PUBLISHED_STRICT_RETAINED") {\n'
        "        $script:createOnceCommittedFailure = $true\n"
        "        if ($null -ne $publication.Identity) {\n"
        "            $script:createOnceRecoveryIdentities += $publication.Identity\n"
        "        }\n"
        "        if ($null -ne $publication.RecoveryIdentity) {\n"
        "            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity\n"
        "        }\n"
        '        $CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"\n'
        "        $script:failureDetail = "
        '"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"\n'
        '        throw "Deadline-aware create-once publication returned an unknown '
        'disposition."\n'
        "    }"
    )
    candidate61_deadline_invalid_strict_handling = (
        "        $script:createOnceCommittedFailure = $true\n"
        "        if ($null -ne $createdIdentity) {\n"
        "            $script:createOnceRecoveryIdentities += $createdIdentity\n"
        "        }\n"
        "        if ($null -ne $publication.RecoveryIdentity) {\n"
        "            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity\n"
        "        }\n"
        '        $CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"\n'
        "        $script:failureDetail = "
        '"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"\n'
        '        throw "An admitted deadline-aware publication returned an invalid result."'
    )
    candidate61_coordinator_invalid_strict_handling = (
        "            $script:createOnceCommittedFailure = $true\n"
        "            if ($null -ne $publication.Identity) {\n"
        "                $script:createOnceRecoveryIdentities += $publication.Identity\n"
        "            }\n"
        "            if ($null -ne $publication.RecoveryIdentity) {\n"
        "                $script:createOnceRecoveryIdentities += "
        "$publication.RecoveryIdentity\n"
        "            }\n"
        '            throw "Coordinator create-once publication returned an invalid '
        'strict-retention result."'
    )
    candidate61_coordinator_invalid_unaccepted_handling = (
        "            $script:createOnceCommittedFailure = $true\n"
        "            if ($null -ne $publication.Identity) {\n"
        "                $script:createOnceRecoveryIdentities += $publication.Identity\n"
        "            }\n"
        "            if ($null -ne $publication.RecoveryIdentity) {\n"
        "                $script:createOnceRecoveryIdentities += "
        "$publication.RecoveryIdentity\n"
        "            }\n"
        '            throw "Coordinator create-once committed-failure result is invalid."'
    )
    candidate61_coordinator_unaccepted_handling = (
        "        $script:createOnceCommittedFailure = $true\n"
        "        if ($null -ne $publication.RecoveryIdentity) {\n"
        "            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity\n"
        "        }\n"
        '        throw "Coordinator create-once publication committed without strict final '
        'retention."'
    )
    candidate61_coordinator_unknown_handling = (
        "    else {\n"
        "        $script:createOnceCommittedFailure = $true\n"
        "        if ($null -ne $publication.Identity) {\n"
        "            $script:createOnceRecoveryIdentities += $publication.Identity\n"
        "        }\n"
        "        if ($null -ne $publication.RecoveryIdentity) {\n"
        "            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity\n"
        "        }\n"
        '        throw "Coordinator create-once publication returned an unknown disposition."\n'
        "    }"
    )
    candidate61_ordinary_invalid_strict_handling = (
        "            $script:createOnceCommittedFailure = $true\n"
        "            if ($null -ne $publication.Identity) {\n"
        "                $script:createOnceRecoveryIdentities += $publication.Identity\n"
        "            }\n"
        "            if ($null -ne $publication.RecoveryIdentity) {\n"
        "                $script:createOnceRecoveryIdentities += "
        "$publication.RecoveryIdentity\n"
        "            }\n"
        "            $script:failureDetail = "
        '"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"\n'
        '            throw "Ordinary create-once publication returned an invalid '
        'strict-retention result."'
    )
    candidate61_ordinary_invalid_unaccepted_handling = (
        "            $script:createOnceCommittedFailure = $true\n"
        "            if ($null -ne $publication.Identity) {\n"
        "                $script:createOnceRecoveryIdentities += $publication.Identity\n"
        "            }\n"
        "            if ($null -ne $publication.RecoveryIdentity) {\n"
        "                $script:createOnceRecoveryIdentities += "
        "$publication.RecoveryIdentity\n"
        "            }\n"
        "            $script:failureDetail = "
        '"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"\n'
        '            throw "Ordinary create-once committed-failure result is invalid."'
    )
    candidate61_ordinary_unaccepted_handling = (
        "        $script:createOnceCommittedFailure = $true\n"
        "        if ($null -ne $publication.RecoveryIdentity) {\n"
        "            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity\n"
        "        }\n"
        "        $script:failureDetail = "
        '"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"\n'
        '        throw "Ordinary create-once publication committed without strict final '
        'retention."'
    )
    candidate61_ordinary_unknown_handling = (
        "    else {\n"
        "        $script:createOnceCommittedFailure = $true\n"
        "        if ($null -ne $publication.Identity) {\n"
        "            $script:createOnceRecoveryIdentities += $publication.Identity\n"
        "        }\n"
        "        if ($null -ne $publication.RecoveryIdentity) {\n"
        "            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity\n"
        "        }\n"
        "        $script:failureDetail = "
        '"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"\n'
        '        throw "Ordinary create-once publication returned an unknown disposition."\n'
        "    }"
    )
    candidate61_pending_recovery_disposal = (
        "    if ($null -ne $script:pendingCreateOnceRecoveryIdentity) {\n"
        "        $script:pendingCreateOnceRecoveryIdentity.Dispose()\n"
        "    }"
    )
    candidate61_recovery_disposal = (
        "    foreach ($recoveryIdentity in "
        "@($script:createOnceRecoveryIdentities)) {\n"
        "        if ($null -ne $recoveryIdentity) {\n"
        "            $recoveryIdentity.Dispose()\n"
        "        }\n"
        "    }"
    )
    candidate61_coordinator_ownership_block = (
        "    $ownsStateRoot = $true\n"
        '    $coordinatorStage = "WRITE_BOOTSTRAP_RECORDS"\n'
        '    Write-CreateOnceJson -Path (Join-Path $stateRoot "state-root-reservation.json") '
        "-Value ([ordered]@{"
    )
    candidate61_terminal_acceptance_block = (
        "        $script:terminalPermitDisposition = "
        '"MONITOR_OVERRUN_PREDEADLINE_ADMISSION_COMMIT"\n'
        "        $script:terminalPermitFinalCheckedMonotonicTicks = (\n"
        "            [long]$overrunTerminalContext.MonitorOverrunAdmissionTicks\n"
        "        ).ToString()\n"
        "        $script:terminalPermitGateSequence = "
        "[int]$overrunTerminalContext.GateSequence\n"
        "        $script:terminalPermitTransitionBindingSha256 = "
        "[string]$overrunTerminalContext.MonitorOverrunTransitionBindingSha256\n"
        "        $script:terminalPermitConsumed = $true\n"
        '        $overrunTerminalContext.State = "MONITOR_OVERRUN_TERMINAL_ACCEPTED"'
    )
    candidate61_binding_fields = (
        "authorization_envelope_sha256",
        "authorization_id",
        "authorization_payload_sha256",
        "capacity_contract_sha256",
        "child_process_creation_filetime_utc",
        "child_process_id",
        "child_process_image_path",
        "child_ready_sha256",
        "command_binding_sha256",
        "command_complete_sha256",
        "command_deadline_issued_monotonic_ticks",
        "command_deadline_monotonic_ticks",
        "command_deadline_sha256",
        "command_descriptor_sha256",
        "command_ordinal",
        "command_output_sha256",
        "gate_sequence",
        "lease_binding_state",
        "lease_consumed_sha256",
        "lease_sha256",
        "monitor_overrun_admission_monotonic_ticks",
        "monitor_overrun_evidence_name",
        "monitor_overrun_evidence_sha256",
        "next_command_binding_sha256",
        "stage",
        "transition",
    )
    candidate67_monitor_overrun_gate_guard = (
        "        (\n"
        "            $overrunContext.GateSequence -ne 0 -and\n"
        "            $overrunContext.GateSequence -ne $script:deadlineGateSequence\n"
        "        ) -or\n"
        "        $script:deadlineGateSequence -lt 0 -or\n"
        "        $script:deadlineGateSequence -ge [Int32]::MaxValue"
    )

    def candidate61_atomic_contract_results(
        coordinator_source: str,
        source: str,
    ) -> tuple[tuple[str, bool], ...]:
        try:
            core_start = source.index(
                "private static MrieIrS1CreateOnceDeadlineResult CreateWriteFlushCore("
            )
            core_end = source.index("public static MrieIrS1RetainedPath Open(\n", core_start)
            core = source[core_start:core_end]
            wrapper_start = source.index("function Write-CreateOnceJsonBeforeDeadline {")
            wrapper_end = source.index("function Write-ReplaceJson {", wrapper_start)
            wrapper = source[wrapper_start:wrapper_end]
            move_start = core.index(
                "if (!MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough))"
            )
            prepublication_cleanup = core.index(
                "Failed prepublication bridge identity cannot authorize cleanup.", move_start
            )
            ordinary_wrapper_start = source.index("function Write-CreateOnceJson {")
            ordinary_wrapper = source[ordinary_wrapper_start:wrapper_start]
            monitor_start = source.index("function Write-MonitorOverrunEvidence {")
            monitor_end = source.index("function New-CommandTimeoutResult {", monitor_start)
            monitor = source[monitor_start:monitor_end]
            gate_guard_index = monitor.index(candidate67_monitor_overrun_gate_guard)
            gate_successor_index = monitor.index(
                "$monitorOverrunGateSequence = [int]($script:deadlineGateSequence + 1)"
            )
            binding_start = monitor.index(
                "$monitorOverrunTransitionBindingSha256 = Get-Sha256Hex -Bytes ("
            )
            binding_end = monitor.index(
                "$script:deadlineGateSequence = $monitorOverrunGateSequence",
                binding_start,
            )
            binding = monitor[binding_start:binding_end]
            long_running_start = coordinator_source.index(
                "            $longRunning = $Scenario -in @("
            )
            long_running_end = coordinator_source.index(
                '            $program = if ($Scenario -eq "monitor_overrun")',
                long_running_start,
            )
            long_running = coordinator_source[long_running_start:long_running_end]
        except ValueError:
            return (("source_marker_parse", False),)
        ordered_markers = (
            "FlushFileBuffers(handle)",
            "Failed staged create-once write left namespace residue.",
            "SafeFileHandle stagedReadHandle = CreateFile(",
            "ShareRead | ShareDelete",
            "Staged read identity changed before publication admission.",
            "Staged create-once identity changed immediately before publication.",
            "System.Diagnostics.Stopwatch.GetTimestamp()",
            "if (enforceDeadline && admissionTicks >= deadlineTicks)",
            '"DEADLINE_REJECTED", admissionTicks, null, null, 0);',
            "MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough)",
            "moved = true;",
            "Published create-once identity changed across atomic rename.",
            "Strict final identity disagrees with the staged publication identity.",
            '"PUBLISHED_STRICT_RETAINED", admissionTicks, finalIdentity, null, 0);',
            '"PUBLISHED_UNACCEPTED_RECOVERY_RETAINED",',
            '"PUBLISHED_UNACCEPTED_UNVERIFIED",',
        )
        try:
            marker_indexes = [core.index(marker) for marker in ordered_markers]
            pending_validation_index = wrapper.index(
                '$CommitContext.State = "MONITOR_OVERRUN_PUBLISHED_PENDING_VALIDATION"'
            )
            wrapper_indexes = [
                wrapper.index('$CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_ARMED"'),
                wrapper.index(
                    "$publication = [MrieIrS1RetainedPath]::CreateWriteFlushBeforeDeadline("
                ),
                wrapper.index('if ($publication.Disposition -ceq "DEADLINE_REJECTED")'),
                pending_validation_index,
                wrapper.index(
                    '"PUBLISHED_UNACCEPTED_RECOVERY_RETAINED",',
                    pending_validation_index + 1,
                ),
                wrapper.index(
                    '$CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"'
                ),
                wrapper.index('if ($publication.Disposition -cne "PUBLISHED_STRICT_RETAINED")'),
                wrapper.index("$script:pathIdentityRegistry.Add($canonicalPath"),
                wrapper.index('Add-EvidenceProvenance -Path $Path -Writer "BROKER"'),
                wrapper.index('Disposition = "PUBLISHED_STRICT_RETAINED"'),
            ]
            binding_fields = tuple(re.findall(r"(?m)^            ([a-z][a-z0-9_]*) =", binding))
            binding_commit_indexes = [
                gate_guard_index,
                gate_successor_index,
                binding_start,
                monitor.index("$script:deadlineGateSequence = $monitorOverrunGateSequence"),
                monitor.index("$overrunContext.GateSequence = $monitorOverrunGateSequence"),
                monitor.index(
                    "$overrunContext.MonitorOverrunTransitionBindingSha256 = "
                    "$monitorOverrunTransitionBindingSha256"
                ),
                monitor.index("$script:monitorOverrunDetected = $true"),
                monitor.index('$overrunContext.State = "MONITOR_OVERRUN_COMMITTED"'),
            ]
        except ValueError:
            return (("contract_marker_parse", False),)
        post_move = core[move_start:prepublication_cleanup]
        initialization_index = source.find(candidate61_retention_initialization)
        residual_guard_index = source.find("if ($UnexpectedArguments.Count -ne 0) {")
        first_ordinary_writer_index = source.find("Write-CreateOnceJson -Path")
        coordinator_stop_index = coordinator_source.find("Write-CreateOnceJson -Path $stopPath")
        coordinator_failure_wait_index = coordinator_source.find(
            "$brokerProcess.WaitForExit($failurePublicationExitBudgetMilliseconds)"
        )
        return (
            ("core.marker_order", marker_indexes == sorted(marker_indexes)),
            ("wrapper.marker_order", wrapper_indexes == sorted(wrapper_indexes)),
            ("binding.fields", binding_fields == candidate61_binding_fields),
            (
                "binding.commit_order",
                binding_commit_indexes == sorted(binding_commit_indexes),
            ),
            ("post_move.no_delete_exact", "DeleteExact" not in post_move),
            ("post_move.no_file_delete", "File.Delete" not in post_move),
            ("post_move.no_directory_delete", "Directory.Delete" not in post_move),
            ("core.retained_admission", candidate61_retained_admission_block in core),
            ("core.immediate_admission", candidate61_immediate_admission_block in core),
            ("core.postmove_bridge", candidate61_postmove_bridge_block in core),
            ("core.strict_final", candidate61_strict_final_block in core),
            ("core.failed_bridge_cleanup", candidate61_failed_bridge_cleanup_block in core),
            ("core.prepublication_cleanup", candidate61_prepublication_cleanup_block in core),
            ("core.initial_write_cleanup", candidate61_initial_write_cleanup_block in core),
            ("core.exclusive_staged_create", candidate61_exclusive_staged_create in core),
            (
                "core.staged_name_once",
                core.count('string stagingPath = finalPath + ".pending";') == 1,
            ),
            ("core.flush_once", core.count("if (!FlushFileBuffers(handle))") == 1),
            (
                "core.writer_close_once",
                core.count(candidate61_writer_close_before_bridge) == 1,
            ),
            (
                "core.write_delete_access",
                "uint access = GenericRead | GenericWrite | DeleteAccess;" in core,
            ),
            (
                "core.disposition_api",
                "SetFileInformationByHandle(\n"
                "                    handle,\n"
                "                    FileDispositionInfo," in core,
            ),
            (
                "source.result_constructor_count",
                source.count("new MrieIrS1CreateOnceDeadlineResult(") == 6,
            ),
            ("source.open_capabilities_count", source.count("OpenWithCapabilities(") == 6),
            (
                "source.move_write_through_flag_once",
                source.count("private const uint MoveFileWriteThrough = 0x00000008;") == 1,
            ),
            ("source.no_replace_existing", "MoveFileReplaceExisting" not in source),
            ("source.no_shared_writer_property", "SharedWriterExpected" not in source),
            ("source.no_shared_writer_field", "sharedWriterExpected" not in source),
            ("source.no_write_access_retained", "writeAccessRetained" not in source),
            ("source.no_expect_shared_writer", "expectSharedWriter" not in source),
            ("source.no_retain_write_access", "retainWriteAccess" not in source),
            (
                "source.staged_path_capacity_once",
                source.count(candidate61_staged_path_capacity) == 1,
            ),
            (
                "result.disposition_property",
                "public string Disposition { get; private set; }" in source,
            ),
            (
                "result.admission_ticks_property",
                "public long AdmissionTicks { get; private set; }" in source,
            ),
            (
                "result.identity_property",
                "public MrieIrS1RetainedPath Identity { get; private set; }" in source,
            ),
            (
                "result.recovery_identity_property",
                "public MrieIrS1RetainedPath RecoveryIdentity { get; private set; }" in source,
            ),
            (
                "result.failure_hresult_property",
                "public int FailureHResult { get; private set; }" in source,
            ),
            (
                "ordinary.wrapper_call_once",
                ordinary_wrapper.count(candidate61_ordinary_create_wrapper_call) == 1,
            ),
            (
                "ordinary.forward_once",
                source.count(candidate61_broker_ordinary_create_forward) == 1,
            ),
            (
                "ordinary.replacement_fixture_writer_once",
                ordinary_wrapper.count(candidate61_replacement_fixture_writer) == 1,
            ),
            (
                "ordinary.strict_result_shape_once",
                ordinary_wrapper.count(candidate61_ordinary_strict_result_shape) == 1,
            ),
            (
                "ordinary.unaccepted_result_shape_once",
                ordinary_wrapper.count(candidate61_ordinary_unaccepted_result_shape) == 1,
            ),
            (
                "ordinary.invalid_strict_handling_once",
                ordinary_wrapper.count(candidate61_ordinary_invalid_strict_handling) == 1,
            ),
            (
                "ordinary.invalid_unaccepted_handling_once",
                ordinary_wrapper.count(candidate61_ordinary_invalid_unaccepted_handling) == 1,
            ),
            (
                "ordinary.unaccepted_handling_once",
                ordinary_wrapper.count(candidate61_ordinary_unaccepted_handling) == 1,
            ),
            (
                "ordinary.unknown_handling_once",
                ordinary_wrapper.count(candidate61_ordinary_unknown_handling) == 1,
            ),
            (
                "deadline.wrapper_call_once",
                wrapper.count(candidate61_deadline_wrapper_call) == 1,
            ),
            (
                "deadline.rejected_result_shape_once",
                wrapper.count(candidate61_deadline_rejected_result_shape) == 1,
            ),
            (
                "deadline.unaccepted_result_shape_once",
                wrapper.count(candidate61_deadline_unaccepted_result_shape) == 1,
            ),
            (
                "deadline.strict_result_shape_once",
                wrapper.count(candidate61_deadline_strict_result_shape) == 1,
            ),
            (
                "deadline.invalid_unaccepted_handling_once",
                wrapper.count(candidate61_deadline_invalid_unaccepted_handling) == 1,
            ),
            (
                "deadline.unaccepted_handling_once",
                wrapper.count(candidate61_deadline_unaccepted_handling) == 1,
            ),
            (
                "deadline.unknown_handling_once",
                wrapper.count(candidate61_deadline_unknown_handling) == 1,
            ),
            (
                "deadline.invalid_strict_handling_once",
                wrapper.count(candidate61_deadline_invalid_strict_handling) == 1,
            ),
            ("wrapper.active_state_count", wrapper.count('$CommitContext.State = "ACTIVE"') == 2),
            (
                "wrapper.armed_state_once",
                wrapper.count('$CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_ARMED"') == 1,
            ),
            (
                "wrapper.pending_validation_state_once",
                wrapper.count(
                    '$CommitContext.State = "MONITOR_OVERRUN_PUBLISHED_PENDING_VALIDATION"'
                )
                == 1,
            ),
            (
                "wrapper.fault_committed_state_count",
                wrapper.count(
                    '$CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"'
                )
                == 6,
            ),
            (
                "wrapper.committed_failure_count",
                wrapper.count("$script:createOnceCommittedFailure = $true") == 5,
            ),
            (
                "source.committed_without_acceptance_count",
                source.count("CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE") == 14,
            ),
            (
                "monitor.commit_context_forwarded",
                "-CommitContext $overrunContext `\n"
                "        -EvidenceName $overrunEvidenceName `" in monitor,
            ),
            (
                "binding.evidence_sha256",
                "monitor_overrun_evidence_sha256 = $retainedOverrunEvidenceSha256" in binding,
            ),
            ("binding.gate_sequence", "gate_sequence = $monitorOverrunGateSequence" in binding),
            (
                "terminal.acceptance_block",
                candidate61_terminal_acceptance_block in source,
            ),
            ("terminal.timeout_guard_count", source.count(timeout_guard_states) == 2),
            (
                "retention.initialization_present",
                candidate61_retention_initialization in source,
            ),
            (
                "retention.initialization_placement",
                0 <= residual_guard_index < initialization_index < first_ordinary_writer_index,
            ),
            (
                "retention.registry_failure_transfer_count",
                source.count(candidate61_registry_failure_transfer) == 2,
            ),
            (
                "retention.pending_recovery_disposal_once",
                source.count(candidate61_pending_recovery_disposal) == 1,
            ),
            (
                "retention.recovery_disposal_once",
                source.count(candidate61_recovery_disposal) == 1,
            ),
            (
                "overrun.active_state_guard",
                '$script:activeCommandDeadlineContext.State -cne "MONITOR_OVERRUN_COMMITTED"'
                in source,
            ),
            (
                "overrun.terminal_accepted_state",
                '$overrunTerminalContext.State = "MONITOR_OVERRUN_TERMINAL_ACCEPTED"' in source,
            ),
            (
                "timing.coordinator_cadence",
                "$continuousCadenceMilliseconds = 500" in coordinator_source,
            ),
            (
                "timing.broker_cadence_count",
                source.count("$continuousCadenceMilliseconds = 500") == 2,
            ),
            (
                "timing.short_fixture_deadline",
                "$shortFixtureDeadlineMilliseconds = 2500" in coordinator_source,
            ),
            (
                "timing.batch_fixture_deadline",
                "$batchFlushFixtureDeadlineMilliseconds = 6000" in coordinator_source,
            ),
            (
                "timing.forced_observation",
                "$monitorOverrunForcedObservationMilliseconds = 5500" in source,
            ),
            (
                "timing.reconciliation_timeout",
                "$monitorOverrunReconciliationTimeoutMilliseconds = 1000" in source,
            ),
            (
                "timing.publication_reserve",
                "$monitorOverrunPublicationReserveMilliseconds = 1000" in source,
            ),
            (
                "timing.required_budget",
                "$monitorOverrunRequiredBudgetMilliseconds = 7500" in source,
            ),
            (
                "scenario.no_long_running_reconciliation_nonconvergence",
                "job_reconciliation_nonconvergence" not in long_running,
            ),
            (
                "predecessor.strict_read",
                "$predecessorIdentity.ReadAllBytes($maxRecordBytes)" in coordinator_source,
            ),
            (
                "failure.exit_budget",
                "$failurePublicationExitBudgetMilliseconds = 13000" in coordinator_source,
            ),
            (
                "failure.budget_formula",
                "$monitorOverrunReconciliationTimeoutMilliseconds +\n"
                "            (2 * $jobReconciliationTimeoutMilliseconds) + 2000"
                in coordinator_source,
            ),
            (
                "failure.stop_before_wait",
                0 <= coordinator_stop_index < coordinator_failure_wait_index,
            ),
        )

    def candidate61_atomic_contract_holds(
        coordinator_source: str,
        source: str,
    ) -> bool:
        results = candidate61_atomic_contract_results(coordinator_source, source)
        return (
            len(results) == 83
            and len({name for name, _passed in results}) == 83
            and all(passed for _name, passed in results)
        )

    def candidate61_coordinator_atomic_contract_results(
        source: str,
    ) -> tuple[tuple[str, bool], ...]:
        try:
            core_start = source.index(
                "private static MrieIrS1CreateOnceDeadlineResult CreateWriteFlushCore("
            )
            core_end = source.index("public static MrieIrS1RetainedPath Open(\n", core_start)
            core = source[core_start:core_end]
            wrapper_start = source.index("function Write-CreateOnceJson {")
            wrapper_end = source.index("function Read-StrictJson {", wrapper_start)
            wrapper = source[wrapper_start:wrapper_end]
            move_start = core.index(
                "if (!MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough))"
            )
            prepublication_cleanup = core.index(
                "Failed prepublication bridge identity cannot authorize cleanup.",
                move_start,
            )
            residual_guard = source.index("if ($UnexpectedArguments.Count -ne 0) {")
            initialization = source.index(candidate61_retention_initialization)
            first_writer = source.index("Write-CreateOnceJson -Path")
            stop_token = source.index("$stopSlotToken = (Get-Sha256Hex -Bytes (")
            ownership = source.index(candidate61_coordinator_ownership_block)
            long_running_start = source.index("            $longRunning = $Scenario -in @(")
            long_running_end = source.index(
                '            $program = if ($Scenario -eq "monitor_overrun")',
                long_running_start,
            )
            long_running = source[long_running_start:long_running_end]
            failure_stop = source.index("Write-CreateOnceJson -Path $stopPath")
            failure_wait = source.index(
                "$brokerProcess.WaitForExit($failurePublicationExitBudgetMilliseconds)"
            )
            finalizer = source.rindex("finally {")
            pending_dispose = source.index(
                "$script:pendingCreateOnceRecoveryIdentity.Dispose()", finalizer
            )
            recovery_dispose = source.index(
                candidate61_recovery_disposal,
                pending_dispose,
            )
            registry_dispose = source.index(
                "foreach ($entry in @($script:pathIdentityRegistry.Values))",
                recovery_dispose,
            )
        except ValueError:
            return (("source_marker_parse", False),)
        ordered_markers = (
            "FlushFileBuffers(handle)",
            "Failed staged create-once write left namespace residue.",
            "SafeFileHandle stagedReadHandle = CreateFile(",
            "ShareRead | ShareDelete",
            "Staged read identity changed before publication admission.",
            "Staged create-once identity changed immediately before publication.",
            "MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough)",
            "moved = true;",
            "Published create-once identity changed across atomic rename.",
            "Strict final identity disagrees with the staged publication identity.",
            '"PUBLISHED_STRICT_RETAINED", 0, finalIdentity, null, 0);',
            '"PUBLISHED_UNACCEPTED_RECOVERY_RETAINED",',
            '"PUBLISHED_UNACCEPTED_UNVERIFIED",',
        )
        try:
            marker_indexes = [core.index(marker) for marker in ordered_markers]
        except ValueError:
            return (("contract_marker_parse", False),)
        post_move = core[move_start:prepublication_cleanup]
        return (
            ("core.marker_order", marker_indexes == sorted(marker_indexes)),
            ("post_move.no_delete_exact", "DeleteExact" not in post_move),
            ("post_move.no_file_delete", "File.Delete" not in post_move),
            ("post_move.no_directory_delete", "Directory.Delete" not in post_move),
            (
                "core.write_delete_access",
                "uint access = GenericRead | GenericWrite | DeleteAccess;" in core,
            ),
            (
                "core.disposition_api",
                "SetFileInformationByHandle(\n"
                "                    handle,\n"
                "                    FileDispositionInfo," in core,
            ),
            ("core.initial_write_cleanup", candidate61_initial_write_cleanup_block in core),
            ("core.exclusive_staged_create", candidate61_exclusive_staged_create in core),
            (
                "core.staged_name_once",
                core.count('string stagingPath = finalPath + ".pending";') == 1,
            ),
            ("core.flush_once", core.count("if (!FlushFileBuffers(handle))") == 1),
            (
                "core.writer_close_once",
                core.count(candidate61_writer_close_before_bridge) == 1,
            ),
            ("core.retained_admission", candidate61_retained_admission_block in core),
            (
                "core.immediate_admission",
                candidate61_coordinator_immediate_block in core,
            ),
            ("core.postmove_bridge", candidate61_postmove_bridge_block in core),
            (
                "core.strict_final",
                candidate61_coordinator_strict_final_block in core,
            ),
            ("core.failed_bridge_cleanup", candidate61_failed_bridge_cleanup_block in core),
            ("core.prepublication_cleanup", candidate61_prepublication_cleanup_block in core),
            (
                "source.result_constructor_count",
                source.count("new MrieIrS1CreateOnceDeadlineResult(") == 5,
            ),
            ("source.open_capabilities_count", source.count("OpenWithCapabilities(") == 5),
            (
                "source.move_write_through_flag_once",
                source.count("private const uint MoveFileWriteThrough = 0x00000008;") == 1,
            ),
            ("source.no_replace_existing", "MoveFileReplaceExisting" not in source),
            ("source.no_shared_writer_property", "SharedWriterExpected" not in source),
            ("source.no_shared_writer_field", "sharedWriterExpected" not in source),
            ("source.no_write_access_retained", "writeAccessRetained" not in source),
            ("source.no_expect_shared_writer", "expectSharedWriter" not in source),
            ("source.no_retain_write_access", "retainWriteAccess" not in source),
            (
                "source.staged_path_capacity_once",
                source.count(candidate61_staged_path_capacity) == 1,
            ),
            (
                "core.no_deadline_create_entry",
                "CreateWriteFlushBeforeDeadline(" not in core,
            ),
            (
                "source.no_public_retained_create_entry",
                "public static MrieIrS1RetainedPath CreateWriteFlush(" not in source,
            ),
            (
                "core.no_reopen_without_retention",
                "return Open(finalPath, false, requireSingleLink, allowDelete);" not in core,
            ),
            (
                "result.disposition_property",
                "public string Disposition { get; private set; }" in source,
            ),
            (
                "result.admission_ticks_property",
                "public long AdmissionTicks { get; private set; }" in source,
            ),
            (
                "result.identity_property",
                "public MrieIrS1RetainedPath Identity { get; private set; }" in source,
            ),
            (
                "result.recovery_identity_property",
                "public MrieIrS1RetainedPath RecoveryIdentity { get; private set; }" in source,
            ),
            (
                "result.failure_hresult_property",
                "public int FailureHResult { get; private set; }" in source,
            ),
            (
                "wrapper.publication_call",
                "$publication = [MrieIrS1RetainedPath]::CreateWriteFlush(" in wrapper,
            ),
            (
                "source.no_replacement_suffix_exception",
                'if ($Path.EndsWith(".replacement", [System.StringComparison]::Ordinal))'
                not in source,
            ),
            (
                "wrapper.strict_disposition",
                '$publication.Disposition -ceq "PUBLISHED_STRICT_RETAINED"' in wrapper,
            ),
            (
                "wrapper.recovery_disposition",
                '"PUBLISHED_UNACCEPTED_RECOVERY_RETAINED",' in wrapper,
            ),
            (
                "wrapper.unverified_disposition",
                '"PUBLISHED_UNACCEPTED_UNVERIFIED"' in wrapper,
            ),
            (
                "wrapper.committed_failure_count",
                wrapper.count("$script:createOnceCommittedFailure = $true") == 5,
            ),
            (
                "wrapper.registry_failure_transfer_once",
                wrapper.count(candidate61_registry_failure_transfer) == 1,
            ),
            (
                "wrapper.strict_result_shape_once",
                wrapper.count(candidate61_ordinary_strict_result_shape) == 1,
            ),
            (
                "wrapper.unaccepted_result_shape_once",
                wrapper.count(candidate61_ordinary_unaccepted_result_shape) == 1,
            ),
            (
                "wrapper.invalid_strict_handling_once",
                wrapper.count(candidate61_coordinator_invalid_strict_handling) == 1,
            ),
            (
                "wrapper.invalid_unaccepted_handling_once",
                wrapper.count(candidate61_coordinator_invalid_unaccepted_handling) == 1,
            ),
            (
                "wrapper.unaccepted_handling_once",
                wrapper.count(candidate61_coordinator_unaccepted_handling) == 1,
            ),
            (
                "wrapper.unknown_handling_once",
                wrapper.count(candidate61_coordinator_unknown_handling) == 1,
            ),
            (
                "retention.pending_identity_assignment",
                "$script:pendingCreateOnceRecoveryIdentity = $createdIdentity" in wrapper,
            ),
            ("retention.no_early_created_dispose", "$createdIdentity.Dispose()" not in wrapper),
            (
                "ordinary.wrapper_call_once",
                wrapper.count(candidate61_ordinary_create_wrapper_call) == 1,
            ),
            (
                "ordinary.forward_once",
                source.count(candidate61_coordinator_ordinary_create_forward) == 1,
            ),
            (
                "retention.initialization_once",
                source.count(candidate61_retention_initialization) == 1,
            ),
            (
                "retention.initialization_placement",
                residual_guard < initialization < first_writer,
            ),
            (
                "ownership.block_once",
                source.count(candidate61_coordinator_ownership_block) == 1,
            ),
            ("ownership.claim_once", source.count("$ownsStateRoot = $true") == 1),
            ("ownership.placement", stop_token < ownership < first_writer),
            (
                "retention.pending_recovery_disposal_once",
                source.count(candidate61_pending_recovery_disposal) == 1,
            ),
            (
                "retention.recovery_disposal_once",
                source.count(candidate61_recovery_disposal) == 1,
            ),
            (
                "retention.finalizer_disposal_order",
                finalizer < pending_dispose < recovery_dispose < registry_dispose,
            ),
            ("timing.cadence", "$continuousCadenceMilliseconds = 500" in source),
            (
                "predecessor.strict_read",
                "$predecessorIdentity.ReadAllBytes($maxRecordBytes)" in source,
            ),
            (
                "failure.exit_budget",
                "$failurePublicationExitBudgetMilliseconds = 13000" in source,
            ),
            (
                "failure.budget_formula",
                "$monitorOverrunReconciliationTimeoutMilliseconds +\n"
                "            (2 * $jobReconciliationTimeoutMilliseconds) + 2000" in source,
            ),
            (
                "scenario.no_long_running_reconciliation_nonconvergence",
                "job_reconciliation_nonconvergence" not in long_running,
            ),
            ("failure.stop_before_wait", failure_stop < failure_wait),
        )

    def candidate61_coordinator_atomic_contract_holds(source: str) -> bool:
        results = candidate61_coordinator_atomic_contract_results(source)
        return (
            len(results) == 66
            and len({name for name, _passed in results}) == 66
            and all(passed for _name, passed in results)
        )

    candidate61_atomic_contract_baseline = candidate61_atomic_contract_results(
        coordinator,
        broker,
    )
    assert len(candidate61_atomic_contract_baseline) == 83
    assert len({name for name, _passed in candidate61_atomic_contract_baseline}) == 83
    candidate61_atomic_contract_failures = tuple(
        name for name, passed in candidate61_atomic_contract_baseline if not passed
    )
    assert not candidate61_atomic_contract_failures, candidate61_atomic_contract_failures
    candidate61_coordinator_atomic_contract_baseline = (
        candidate61_coordinator_atomic_contract_results(coordinator)
    )
    assert len(candidate61_coordinator_atomic_contract_baseline) == 66
    assert len({name for name, _passed in candidate61_coordinator_atomic_contract_baseline}) == 66
    candidate61_coordinator_atomic_contract_failures = tuple(
        name for name, passed in candidate61_coordinator_atomic_contract_baseline if not passed
    )
    assert not candidate61_coordinator_atomic_contract_failures, (
        candidate61_coordinator_atomic_contract_failures
    )
    candidate67_committed_failure_count_mutation = replace_unique_static_mutation(
        broker,
        "    )\n\n    if ($PublicationDeadlineTicks -le 0) {",
        "    )\n\n"
        "    $script:createOnceCommittedFailure = $true\n"
        "    if ($PublicationDeadlineTicks -le 0) {",
    )
    candidate67_committed_failure_count_results = candidate61_atomic_contract_results(
        coordinator,
        candidate67_committed_failure_count_mutation,
    )
    assert tuple(
        name for name, passed in candidate67_committed_failure_count_results if not passed
    ) == ("wrapper.committed_failure_count",)
    candidate61_atomic_broker_mutations = (
        replace_unique_static_mutation(
            broker,
            "uint access = GenericRead | GenericWrite | DeleteAccess;",
            "uint access = GenericRead | GenericWrite;",
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_initial_write_cleanup_block,
            candidate61_initial_write_cleanup_block.replace(
                "FileDispositionInfo", "FileRenameInfo", 1
            ),
        ),
        replace_unique_static_mutation(
            broker,
            'string stagingPath = finalPath + ".pending";',
            "string stagingPath = finalPath;",
        ),
        replace_unique_static_mutation(
            broker,
            "if (!FlushFileBuffers(handle))",
            "if (FlushFileBuffers(handle))",
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_writer_close_before_bridge,
            candidate61_writer_close_before_bridge.replace(
                "handle.Dispose();", "handle.SetHandleAsInvalid();"
            ),
        ),
        replace_unique_static_mutation(
            broker,
            "MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough)",
            "MoveFileEx(finalPath, stagingPath, MoveFileWriteThrough)",
        ),
        replace_unique_static_mutation(
            broker,
            "private const uint MoveFileWriteThrough = 0x00000008;",
            "private const uint MoveFileWriteThrough = 0x00000001;",
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_exclusive_staged_create,
            candidate61_exclusive_staged_create.replace("CreateNew", "OpenExisting", 1),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_ordinary_create_wrapper_call,
            candidate61_ordinary_create_wrapper_call.replace(
                "$canonicalPath, $bytes, $true, $false",
                "$canonicalPath, $bytes, $true, $true",
            ),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_broker_ordinary_create_forward,
            candidate61_broker_ordinary_create_forward.replace(
                "requireSingleLink, allowDelete, 0, false",
                "requireSingleLink, true, 0, false",
            ),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_replacement_fixture_writer,
            candidate61_replacement_fixture_writer.replace(
                "[System.IO.FileShare]::None",
                "[System.IO.FileShare]::ReadWrite",
            ),
        ),
        replace_unique_static_mutation(
            broker,
            "public sealed class MrieIrS1CreateOnceDeadlineResult",
            "// MoveFileReplaceExisting\npublic sealed class MrieIrS1CreateOnceDeadlineResult",
        ),
        replace_unique_static_mutation(
            broker,
            "public sealed class MrieIrS1CreateOnceDeadlineResult",
            "// SharedWriterExpected\npublic sealed class MrieIrS1CreateOnceDeadlineResult",
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_staged_path_capacity,
            candidate61_staged_path_capacity.replace(
                "$maximumPublicationPath -ne 236",
                "$maximumPublicationPath -ne 235",
            ),
        ),
        replace_unique_static_mutation(broker, "ShareRead | ShareDelete,", "ShareRead,"),
        replace_unique_static_mutation(
            broker,
            candidate61_failed_bridge_cleanup_block,
            candidate61_failed_bridge_cleanup_block.replace("!Same(", "Same(", 1),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_retained_admission_block,
            candidate61_retained_admission_block.replace("!Same(", "Same(", 1),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_immediate_admission_block,
            candidate61_immediate_admission_block.replace("!Same(", "Same(", 1),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_postmove_bridge_block,
            candidate61_postmove_bridge_block.replace("!Same(", "Same(", 1),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_strict_final_block,
            candidate61_strict_final_block.replace("!Same(", "Same(", 1),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_prepublication_cleanup_block,
            candidate61_prepublication_cleanup_block.replace("!Same(", "Same(", 1),
        ),
        replace_unique_static_mutation(
            broker,
            "public string Disposition { get; private set; }",
            "public string Disposition { get; set; }",
        ),
        replace_unique_static_mutation(
            broker,
            "public long AdmissionTicks { get; private set; }",
            "public long AdmissionTicks { get; set; }",
        ),
        replace_unique_static_mutation(
            broker,
            "public MrieIrS1RetainedPath Identity { get; private set; }",
            "public MrieIrS1RetainedPath Identity { get; set; }",
        ),
        replace_unique_static_mutation(
            broker,
            "public MrieIrS1RetainedPath RecoveryIdentity { get; private set; }",
            "public MrieIrS1RetainedPath RecoveryIdentity { get; set; }",
        ),
        replace_unique_static_mutation(
            broker,
            "public int FailureHResult { get; private set; }",
            "public int FailureHResult { get; set; }",
        ),
        replace_unique_static_mutation(
            broker,
            "public sealed class MrieIrS1CreateOnceDeadlineResult",
            "// new MrieIrS1CreateOnceDeadlineResult(\n"
            "public sealed class MrieIrS1CreateOnceDeadlineResult",
        ),
        replace_unique_static_mutation(
            broker,
            "public sealed class MrieIrS1CreateOnceDeadlineResult",
            "// OpenWithCapabilities(\npublic sealed class MrieIrS1CreateOnceDeadlineResult",
        ),
        replace_unique_static_mutation(
            broker,
            "$publication = [MrieIrS1RetainedPath]::CreateWriteFlush(\n",
            "$publication = [MrieIrS1RetainedPath]::CreateWriteFlushBeforeDeadline(\n",
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_deadline_wrapper_call,
            candidate61_deadline_wrapper_call.replace(
                "$canonicalPath, $bytes, $true, $false, $PublicationDeadlineTicks",
                "$canonicalPath, $bytes, $true, $true, $PublicationDeadlineTicks",
            ),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_ordinary_strict_result_shape,
            candidate61_ordinary_strict_result_shape.replace(
                "$publication.AdmissionTicks -ne 0",
                "$publication.AdmissionTicks -eq 0",
            ),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_deadline_rejected_result_shape,
            candidate61_deadline_rejected_result_shape.replace(
                "$publication.AdmissionTicks -lt $PublicationDeadlineTicks",
                "$publication.AdmissionTicks -gt $PublicationDeadlineTicks",
            ),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_deadline_unaccepted_result_shape,
            candidate61_deadline_unaccepted_result_shape.replace(
                "$publication.FailureHResult -eq 0",
                "$publication.FailureHResult -ne 0",
            ),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_deadline_strict_result_shape,
            candidate61_deadline_strict_result_shape.replace(
                "$publication.FailureHResult -ne 0",
                "$publication.FailureHResult -eq 0",
            ),
        ),
        replace_unique_static_mutation(
            broker,
            '"DEADLINE_REJECTED", admissionTicks, null, null, 0);',
            '"PUBLISHED_STRICT_RETAINED", admissionTicks, null, null, 0);',
        ),
        replace_unique_static_mutation(
            broker,
            "            moved = true;",
            "            moved = true;\n            System.IO.File.Delete(finalPath);",
        ),
        swap_unique_static_mutation(
            broker,
            '$CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_ARMED"',
            '$CommitContext.State = "MONITOR_OVERRUN_PUBLISHED_PENDING_VALIDATION"',
            sentinel='$CommitContext.State = "CANDIDATE61_SWAP_SENTINEL"',
        ),
        replace_unique_static_mutation(
            broker,
            "-CommitContext $overrunContext `\n        -EvidenceName $overrunEvidenceName `",
            "-CommitContext $null `\n        -EvidenceName $overrunEvidenceName `",
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_ordinary_invalid_strict_handling,
            candidate61_ordinary_invalid_strict_handling.replace(
                '$script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"',
                '$script:failureDetail = "NONE"',
            ),
        ),
        replace_unique_static_mutation(
            broker,
            "monitor_overrun_evidence_sha256 = $retainedOverrunEvidenceSha256",
            "monitor_overrun_evidence_sha256 = $expectedOverrunEvidenceSha256",
        ),
        replace_unique_static_mutation(
            broker,
            candidate67_monitor_overrun_gate_guard,
            "        $overrunContext.GateSequence -ne 1 -or\n"
            "        $script:deadlineGateSequence -ne 1 -or\n"
            "        $script:deadlineGateSequence -ge [Int32]::MaxValue",
        ),
        replace_unique_static_mutation(
            broker,
            "$monitorOverrunGateSequence = [int]($script:deadlineGateSequence + 1)",
            "$monitorOverrunGateSequence = [int]($script:deadlineGateSequence + 2)",
        ),
        replace_unique_static_mutation(
            broker,
            "$overrunContext.GateSequence = $monitorOverrunGateSequence",
            "$overrunContext.GateSequence = 1",
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_terminal_acceptance_block,
            candidate61_terminal_acceptance_block.replace(
                "$script:terminalPermitConsumed = $true",
                "$script:terminalPermitConsumed = $false",
            ),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_broker_ordinary_registry_transfer,
            candidate61_broker_ordinary_registry_transfer.replace(
                "$script:createOnceRecoveryIdentities += $script:pendingCreateOnceRecoveryIdentity",
                "$null = $script:pendingCreateOnceRecoveryIdentity",
            ),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_ordinary_invalid_strict_handling,
            candidate61_ordinary_invalid_strict_handling.replace(
                "$script:createOnceRecoveryIdentities += $publication.Identity",
                "$null = $publication.Identity",
            ),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_ordinary_invalid_unaccepted_handling,
            candidate61_ordinary_invalid_unaccepted_handling.replace(
                "$script:createOnceRecoveryIdentities += $publication.RecoveryIdentity",
                "$null = $publication.RecoveryIdentity",
            ),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_ordinary_unaccepted_handling,
            candidate61_ordinary_unaccepted_handling.replace(
                "$script:createOnceRecoveryIdentities += $publication.RecoveryIdentity",
                "$null = $publication.RecoveryIdentity",
            ),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_ordinary_unknown_handling,
            candidate61_ordinary_unknown_handling.replace(
                "$script:createOnceRecoveryIdentities += $publication.Identity",
                "$null = $publication.Identity",
            ),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_deadline_invalid_unaccepted_handling,
            candidate61_deadline_invalid_unaccepted_handling.replace(
                "$script:createOnceRecoveryIdentities += $publication.Identity",
                "$null = $publication.Identity",
            ),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_deadline_unaccepted_handling,
            candidate61_deadline_unaccepted_handling.replace(
                "$script:createOnceRecoveryIdentities += $publication.RecoveryIdentity",
                "$null = $publication.RecoveryIdentity",
            ),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_deadline_unknown_handling,
            candidate61_deadline_unknown_handling.replace(
                "$script:createOnceRecoveryIdentities += $publication.Identity",
                "$null = $publication.Identity",
            ),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_deadline_invalid_strict_handling,
            candidate61_deadline_invalid_strict_handling.replace(
                "$script:createOnceRecoveryIdentities += $createdIdentity",
                "$null = $createdIdentity",
            ),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_retention_initialization,
            candidate61_retention_initialization.replace("@()", "$null"),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_pending_recovery_disposal,
            candidate61_pending_recovery_disposal.replace(
                "$script:pendingCreateOnceRecoveryIdentity.Dispose()",
                "$script:pendingCreateOnceRecoveryIdentity.Revalidate()",
            ),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_recovery_disposal,
            candidate61_recovery_disposal.replace("@($script:createOnceRecoveryIdentities)", "@()"),
        ),
        replace_unique_static_mutation(
            broker,
            candidate61_recovery_disposal,
            candidate61_recovery_disposal.replace(
                "$recoveryIdentity.Dispose()", "$recoveryIdentity.Revalidate()"
            ),
        ),
        replace_unique_static_mutation(
            broker,
            '$script:activeCommandDeadlineContext.State -cne "MONITOR_OVERRUN_COMMITTED"',
            '$script:activeCommandDeadlineContext.State -cne "ACTIVE"',
        ),
        replace_unique_static_mutation(
            broker,
            '$overrunTerminalContext.State = "MONITOR_OVERRUN_TERMINAL_ACCEPTED"',
            '$overrunTerminalContext.State = "ACCEPTED"',
        ),
        candidate67_committed_failure_count_mutation,
    )
    assert len(candidate61_atomic_broker_mutations) == 60
    for mutation in candidate61_atomic_broker_mutations:
        assert not candidate61_atomic_contract_holds(coordinator, mutation)

    candidate61_atomic_coordinator_mutations = (
        replace_unique_static_mutation(
            coordinator,
            "$continuousCadenceMilliseconds = 500",
            "$continuousCadenceMilliseconds = 50",
        ),
        replace_unique_static_mutation(
            coordinator,
            "$predecessorIdentity.ReadAllBytes($maxRecordBytes)",
            "[System.IO.File]::ReadAllBytes($predecessorPath)",
        ),
        replace_unique_static_mutation(
            coordinator,
            "$failurePublicationExitBudgetMilliseconds = 13000",
            "$failurePublicationExitBudgetMilliseconds = 5000",
        ),
        replace_unique_static_mutation(
            coordinator,
            "$monitorOverrunReconciliationTimeoutMilliseconds +\n"
            "            (2 * $jobReconciliationTimeoutMilliseconds) + 2000",
            "$monitorOverrunReconciliationTimeoutMilliseconds +\n"
            "            (1 * $jobReconciliationTimeoutMilliseconds) + 2000",
        ),
        replace_unique_static_mutation(
            coordinator,
            '                "cleanup_while_active"\n            )',
            '                "cleanup_while_active",\n'
            '                "job_reconciliation_nonconvergence"\n            )',
        ),
        replace_unique_static_mutation(
            coordinator,
            "uint access = GenericRead | GenericWrite | DeleteAccess;",
            "uint access = GenericRead | GenericWrite;",
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_initial_write_cleanup_block,
            candidate61_initial_write_cleanup_block.replace(
                "FileDispositionInfo", "FileRenameInfo", 1
            ),
        ),
        replace_unique_static_mutation(
            coordinator,
            'string stagingPath = finalPath + ".pending";',
            "string stagingPath = finalPath;",
        ),
        replace_unique_static_mutation(
            coordinator,
            "if (!FlushFileBuffers(handle))",
            "if (FlushFileBuffers(handle))",
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_writer_close_before_bridge,
            candidate61_writer_close_before_bridge.replace(
                "handle.Dispose();", "handle.SetHandleAsInvalid();"
            ),
        ),
        replace_unique_static_mutation(
            coordinator,
            "MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough)",
            "MoveFileEx(finalPath, stagingPath, MoveFileWriteThrough)",
        ),
        replace_unique_static_mutation(
            coordinator,
            "private const uint MoveFileWriteThrough = 0x00000008;",
            "private const uint MoveFileWriteThrough = 0x00000001;",
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_exclusive_staged_create,
            candidate61_exclusive_staged_create.replace("CreateNew", "OpenExisting", 1),
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_ordinary_create_wrapper_call,
            candidate61_ordinary_create_wrapper_call.replace(
                "$canonicalPath, $bytes, $true, $false",
                "$canonicalPath, $bytes, $true, $true",
            ),
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_coordinator_ordinary_create_forward,
            candidate61_coordinator_ordinary_create_forward.replace(
                "requireSingleLink, allowDelete",
                "requireSingleLink, true",
            ),
        ),
        replace_unique_static_mutation(
            coordinator,
            "public sealed class MrieIrS1CreateOnceDeadlineResult",
            '// if ($Path.EndsWith(".replacement", '
            "[System.StringComparison]::Ordinal))\n"
            "public sealed class MrieIrS1CreateOnceDeadlineResult",
        ),
        replace_unique_static_mutation(
            coordinator,
            "public sealed class MrieIrS1CreateOnceDeadlineResult",
            "// MoveFileReplaceExisting\npublic sealed class MrieIrS1CreateOnceDeadlineResult",
        ),
        replace_unique_static_mutation(
            coordinator,
            "public sealed class MrieIrS1CreateOnceDeadlineResult",
            "// SharedWriterExpected\npublic sealed class MrieIrS1CreateOnceDeadlineResult",
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_staged_path_capacity,
            candidate61_staged_path_capacity.replace(
                "$maximumPublicationPath -ne 236",
                "$maximumPublicationPath -ne 235",
            ),
        ),
        replace_unique_static_mutation(
            coordinator,
            "ShareRead | ShareDelete,",
            "ShareRead,",
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_failed_bridge_cleanup_block,
            candidate61_failed_bridge_cleanup_block.replace("!Same(", "Same(", 1),
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_retained_admission_block,
            candidate61_retained_admission_block.replace("!Same(", "Same(", 1),
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_coordinator_immediate_block,
            candidate61_coordinator_immediate_block.replace("!Same(", "Same(", 1),
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_postmove_bridge_block,
            candidate61_postmove_bridge_block.replace("!Same(", "Same(", 1),
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_coordinator_strict_final_block,
            candidate61_coordinator_strict_final_block.replace("!Same(", "Same(", 1),
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_prepublication_cleanup_block,
            candidate61_prepublication_cleanup_block.replace("!Same(", "Same(", 1),
        ),
        replace_unique_static_mutation(
            coordinator,
            "            moved = true;",
            "            moved = true;\n            System.IO.File.Delete(finalPath);",
        ),
        replace_unique_static_mutation(
            coordinator,
            "public string Disposition { get; private set; }",
            "public string Disposition { get; set; }",
        ),
        replace_unique_static_mutation(
            coordinator,
            "public long AdmissionTicks { get; private set; }",
            "public long AdmissionTicks { get; set; }",
        ),
        replace_unique_static_mutation(
            coordinator,
            "public MrieIrS1RetainedPath Identity { get; private set; }",
            "public MrieIrS1RetainedPath Identity { get; set; }",
        ),
        replace_unique_static_mutation(
            coordinator,
            "$publication = [MrieIrS1RetainedPath]::CreateWriteFlush(\n",
            "$publication = [MrieIrS1RetainedPath]::Open(\n",
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_coordinator_invalid_strict_handling,
            candidate61_coordinator_invalid_strict_handling.replace(
                "$script:createOnceCommittedFailure = $true",
                "$script:createOnceCommittedFailure = $false",
            ),
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_coordinator_invalid_strict_handling,
            candidate61_coordinator_invalid_strict_handling.replace(
                "$script:createOnceRecoveryIdentities += $publication.Identity",
                "$null = $publication.Identity",
            ),
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_coordinator_invalid_unaccepted_handling,
            candidate61_coordinator_invalid_unaccepted_handling.replace(
                "$script:createOnceRecoveryIdentities += $publication.RecoveryIdentity",
                "$null = $publication.RecoveryIdentity",
            ),
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_coordinator_unaccepted_handling,
            candidate61_coordinator_unaccepted_handling.replace(
                "$script:createOnceRecoveryIdentities += $publication.RecoveryIdentity",
                "$null = $publication.RecoveryIdentity",
            ),
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_coordinator_unknown_handling,
            candidate61_coordinator_unknown_handling.replace(
                "$script:createOnceRecoveryIdentities += $publication.Identity",
                "$null = $publication.Identity",
            ),
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_ordinary_strict_result_shape,
            candidate61_ordinary_strict_result_shape.replace(
                "$publication.AdmissionTicks -ne 0",
                "$publication.AdmissionTicks -eq 0",
            ),
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_ordinary_strict_result_shape,
            candidate61_ordinary_strict_result_shape.replace(
                "$publication.FailureHResult -ne 0",
                "$publication.FailureHResult -eq 0",
            ),
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_ordinary_unaccepted_result_shape,
            candidate61_ordinary_unaccepted_result_shape.replace(
                "$publication.FailureHResult -eq 0",
                "$publication.FailureHResult -ne 0",
            ),
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_ordinary_unaccepted_result_shape,
            candidate61_ordinary_unaccepted_result_shape.replace(
                "$null -eq $publication.RecoveryIdentity",
                "$null -ne $publication.RecoveryIdentity",
                1,
            ),
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_ordinary_unaccepted_result_shape,
            candidate61_ordinary_unaccepted_result_shape.replace(
                "$null -ne $publication.RecoveryIdentity",
                "$null -eq $publication.RecoveryIdentity",
                1,
            ),
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_registry_failure_transfer,
            candidate61_registry_failure_transfer.replace(
                "$script:createOnceRecoveryIdentities += $script:pendingCreateOnceRecoveryIdentity",
                "$null = $script:pendingCreateOnceRecoveryIdentity",
            ),
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_retention_initialization,
            candidate61_retention_initialization.replace("@()", "$null"),
        ),
        replace_unique_static_mutation(
            coordinator,
            "$script:pendingCreateOnceRecoveryIdentity.Dispose()",
            "$script:pendingCreateOnceRecoveryIdentity.Revalidate()",
        ),
        replace_unique_static_mutation(
            coordinator,
            "foreach ($recoveryIdentity in @($script:createOnceRecoveryIdentities))",
            "foreach ($recoveryIdentity in @())",
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_recovery_disposal,
            candidate61_recovery_disposal.replace(
                "$recoveryIdentity.Dispose()",
                "$recoveryIdentity.Revalidate()",
            ),
        ),
        replace_unique_static_mutation(
            coordinator,
            candidate61_coordinator_ownership_block,
            candidate61_coordinator_ownership_block.replace(
                "$ownsStateRoot = $true",
                "$ownsStateRoot = $false",
            ),
        ),
        replace_unique_static_mutation(
            coordinator,
            '$coordinatorStage = "CREATE_STATE_ROOT"\n'
            "    $stateCapacity = Assert-IrS1StateCapacity -ProspectiveStateRoot $stateRoot",
            '$coordinatorStage = "CREATE_STATE_ROOT"\n'
            "    $ownsStateRoot = $true\n"
            "    $stateCapacity = Assert-IrS1StateCapacity -ProspectiveStateRoot $stateRoot",
        ),
    )
    assert len(candidate61_atomic_coordinator_mutations) == 48
    for mutation in candidate61_atomic_coordinator_mutations:
        assert not candidate61_coordinator_atomic_contract_holds(mutation)
    assert ") | Sort-Object -Property { [string]$_['role'] }" in coordinator
    assert ") | Sort-Object -Property role" not in coordinator
    assert (
        "if (-not [string]::Equals(\n"
        "    $actualPowerShellRuntimePath,\n"
        "    $expectedPowerShellRuntimePath,\n"
        "    [System.StringComparison]::OrdinalIgnoreCase\n"
        ")) {"
    ) in broker
    assert "$actualPowerShellRuntimePath -cne $expectedPowerShellRuntimePath" not in broker
    assert "-not $cleanupPublishedLocally -and" in broker
    assert "$processTempCleanup = Read-StrictJson -Path $cleanupPath" in broker
    assert "if ($syntheticCleanupPublishedLocally)" in broker
    assert "$syntheticCleanup = Read-StrictJson -Path $syntheticCleanupPath" in broker
    replace_start = broker.index("function Write-ReplaceJson")
    replace_end = broker.index("function Test-ProcessIdentityAlive", replace_start)
    assert "-SharedWriterExpected" not in broker[replace_start:replace_end]
    strict_fake_backend_snippets = (
        "return Add-RetainedPathIdentity `\n"
        "        -Path $Path `\n"
        "        -Directory $false `\n"
        "        -Deletable `\n"
        "        -PassThru",
        "$retainedOriginalIdentity = Add-RetainedPathIdentity `\n"
        "                    -Path $retainedOriginalPath `\n"
        "                    -Directory $false `\n"
        "                    -Deletable `\n"
        "                    -PassThru",
        "$replacementResidualIdentity = Add-RetainedPathIdentity `\n"
        "                    -Path $fakeBackendPath `\n"
        "                    -Directory $false `\n"
        "                    -PassThru",
    )
    assert all(snippet in broker for snippet in strict_fake_backend_snippets)
    assert "function New-CoordinatorFailureDiagnostic" in coordinator
    assert "failure_diagnostic = $coordinatorFailureDiagnostic" in coordinator
    assert 'schema = "mrie.ir_s1_coordinator_failure_diagnostic.v1"' in coordinator
    assert '$coordinatorStage = "RETAIN_SYNTHETIC_DESTINATION"' in coordinator
    assert "'[\\p{Cc}]'" in coordinator
    assert "[char]::IsHighSurrogate" in coordinator
    assert "$utf8.GetBytes($originalMessage)" in coordinator
    assert "$diagnostic.exception_message_prefix -cmatch '[\\p{Cc}]'" in broker
    assert '"exception_message_sha256"' in broker
    assert '"exception_message_truncated"' in broker

    scalar_normalizer_marker = "function ConvertTo-BrokerDiagnosticScalarMessage {"
    broker_diagnostic_marker = "function New-BrokerFailureDiagnostic {"
    broker_stderr_marker = "function Write-BrokerFailureDiagnosticToStandardError {"
    assert broker.count(scalar_normalizer_marker) == 1
    assert broker.count(broker_diagnostic_marker) == 1
    assert broker.count(broker_stderr_marker) == 1
    scalar_normalizer_start = broker.index(scalar_normalizer_marker)
    broker_diagnostic_start = broker.index(broker_diagnostic_marker)
    broker_stderr_start = broker.index(broker_stderr_marker)
    broker_stderr_end = broker.index("$timeoutScenarioRegistryBytes =", broker_stderr_start)
    assert scalar_normalizer_start < broker_diagnostic_start < broker_stderr_start
    scalar_normalizer_source = broker[scalar_normalizer_start:broker_diagnostic_start]
    broker_diagnostic_source = broker[broker_diagnostic_start:broker_stderr_start]
    broker_stderr_source = broker[broker_stderr_start:broker_stderr_end]
    for required_scalar_source in (
        "[char]::IsHighSurrogate($character)",
        "[char]::IsLowSurrogate($Message[$index + 1])",
        "[char]::IsLowSurrogate($character)",
        "[void]$builder.Append([char]0xFFFD)",
        "$repaired = $true",
        "Message = $builder.ToString()",
        "Repaired = $repaired",
    ):
        assert required_scalar_source in scalar_normalizer_source
    for diagnostic_stage in BROKER_FAILURE_DIAGNOSTIC_STAGES:
        assert f'"{diagnostic_stage}"' in broker_diagnostic_source
    for required_diagnostic_source in (
        "$originalMessage = [string]$Exception.Message",
        "$scalarMessage = ConvertTo-BrokerDiagnosticScalarMessage -Message $originalMessage",
        "$normalizedMessage = [string]$scalarMessage.Message",
        '$redactedMessage = $redactedMessage.Replace($stateRoot, "<STATE_ROOT>")',
        '$redactedMessage = $redactedMessage.Replace($projectRoot, "<PROJECT_ROOT>")',
        "$redactedMessage = [regex]::Replace($redactedMessage, '[\\p{Cc}]', \"?\")",
        "$messageTruncated = $redactedMessage.Length -gt 1024",
        "[char]::IsHighSurrogate($redactedMessage[$prefixLength - 1])",
        "[char]::IsLowSurrogate($redactedMessage[$prefixLength])",
        "$exceptionType -cnotmatch '\\A[A-Za-z_][A-Za-z0-9_.+`]*\\z'",
        "exception_message_scalar_repaired = [bool]$scalarMessage.Repaired",
        "exception_message_sha256 = Get-Sha256Hex -Bytes ($utf8.GetBytes($normalizedMessage))",
        'schema = "mrie.ir_s1_broker_failure_diagnostic.v2"',
        "(ConvertTo-CanonicalBytes -Value $diagnostic).Length "
        "-gt $brokerFailureDiagnosticMaximumBytes",
    ):
        assert required_diagnostic_source in broker_diagnostic_source
    assert "$utf8.GetBytes($originalMessage)" not in broker_diagnostic_source
    diagnostic_field_indices = [
        broker_diagnostic_source.index(f"        {field} =")
        for field in (
            "exception_hresult",
            "exception_message_prefix",
            "exception_message_scalar_repaired",
            "exception_message_sha256",
            "exception_message_truncated",
            "exception_type",
            "schema",
            "stage",
        )
    ]
    assert diagnostic_field_indices == sorted(diagnostic_field_indices)

    stderr_order = [
        broker_stderr_source.index(
            "$diagnosticBytes = ConvertTo-CanonicalBytes -Value $Diagnostic"
        ),
        broker_stderr_source.index(
            "if ($diagnosticBytes.Length -gt $brokerFailureDiagnosticMaximumBytes)"
        ),
        broker_stderr_source.index(
            "$framedBytes = New-Object byte[] ($diagnosticBytes.Length + 1)"
        ),
        broker_stderr_source.index("$framedBytes[$diagnosticBytes.Length] = 10"),
        broker_stderr_source.index("$standardError = [Console]::OpenStandardError()"),
        broker_stderr_source.index("$standardError.Write($framedBytes, 0, $framedBytes.Length)"),
        broker_stderr_source.index("$standardError.Flush()"),
    ]
    assert stderr_order == sorted(stderr_order)
    assert "$brokerFailureDiagnosticMaximumBytes = 4095" in broker
    assert broker.count("[Console]::OpenStandardError()") == 1
    assert "WriteLine" not in broker_stderr_source
    assert "Write-Error" not in broker_stderr_source
    assert "$framedBytes[$diagnosticBytes.Length] = 13" not in broker_stderr_source

    def early_failure_branch_contract_holds(
        branch: str,
        *,
        diagnostic_variable: str,
        exception_variable: str,
        detail: str,
        stage: str,
    ) -> bool:
        publication_marker = (
            'Write-CreateOnceJson -Path (Join-Path $stateRoot "failure.json") -Value ([ordered]@{'
        )
        stderr_marker = "Write-BrokerFailureDiagnosticToStandardError"
        constructor_marker = f"{diagnostic_variable} = New-BrokerFailureDiagnostic"
        exception_binding_marker = f"-Exception {exception_variable}"
        stage_binding_marker = f'-Stage "{stage}"'
        record_binding_marker = f"failure_diagnostic = {diagnostic_variable}"
        stderr_binding_marker = f"-Diagnostic {diagnostic_variable}"
        try:
            constructor_index = branch.index(constructor_marker)
            exception_binding_index = branch.index(exception_binding_marker, constructor_index)
            stage_binding_index = branch.index(stage_binding_marker, exception_binding_index)
            publication_index = branch.index(publication_marker)
            record_binding_index = branch.index(record_binding_marker, publication_index)
            stderr_index = branch.index(stderr_marker)
            stderr_binding_index = branch.index(stderr_binding_marker, stderr_index)
            exit_index = branch.index("exit 1")
        except ValueError:
            return False
        return (
            constructor_index
            < exception_binding_index
            < stage_binding_index
            < publication_index
            < record_binding_index
            < stderr_index
            < stderr_binding_index
            < exit_index
            and branch.count("New-BrokerFailureDiagnostic") == 1
            and branch.count(exception_binding_marker) == 1
            and branch.count(stage_binding_marker) == 1
            and branch.count("Write-CreateOnceJson") == 1
            and branch.count(stderr_marker) == 1
            and len(re.findall(r"(?m)^\s*exit 1\s*$", branch)) == 1
            and 'create_once_publication_disposition = "NONE"' in branch
            and f'detail = "{detail}"' in branch
            and 'schema = "mrie.ir_s1_boundary_tool_failure.v3"' in branch
            and f"throw {exception_variable}" not in branch
        )

    early_failure_specs = (
        (
            "authorization_file_mismatch",
            "$canonicalRequest = [ordered]@{",
            "$authorizationFailureDiagnostic",
            "$authorizationFailureException",
            "AUTHORIZATION_FILE_MISMATCH",
            "VALIDATE_AUTHORIZATION_RECORD",
        ),
        (
            "identity_manifest_mismatch",
            "Assert-RetainedPathIdentities",
            "$identityFailureDiagnostic",
            "$identityFailureException",
            "GOVERNING_IDENTITY_MISMATCH",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
        ),
    )
    governed_early_failure_branches: list[str] = []
    for (
        scenario,
        end_marker,
        diagnostic_variable,
        exception_variable,
        detail,
        stage,
    ) in early_failure_specs:
        branch_marker = f'if ([string]$payload.scenario -ceq "{scenario}")'
        assert broker.count(branch_marker) == 1
        branch_start = broker.index(branch_marker)
        branch_end = broker.index(end_marker, branch_start)
        branch = broker[branch_start:branch_end]
        governed_early_failure_branches.append(branch)
        assert early_failure_branch_contract_holds(
            branch,
            diagnostic_variable=diagnostic_variable,
            exception_variable=exception_variable,
            detail=detail,
            stage=stage,
        )

        publication_marker = (
            'Write-CreateOnceJson -Path (Join-Path $stateRoot "failure.json") -Value ([ordered]@{'
        )
        stderr_marker = "Write-BrokerFailureDiagnosticToStandardError"
        construction_binding_marker = f"{diagnostic_variable} = New-BrokerFailureDiagnostic"
        reordered = swap_unique_static_mutation(
            branch,
            publication_marker,
            stderr_marker,
            sentinel="__EARLY_PUBLICATION__",
        )
        negative_mutations = (
            reordered,
            replace_unique_static_mutation(
                branch,
                construction_binding_marker,
                f"{diagnostic_variable} = New-UnboundedFailureDiagnostic",
            ),
            replace_unique_static_mutation(
                branch,
                stderr_marker,
                "Write-NativeUnboundedError",
            ),
            replace_unique_static_mutation(
                branch,
                f"-Diagnostic {diagnostic_variable}",
                "-Diagnostic $unboundFailureDiagnostic",
            ),
            replace_unique_static_mutation(
                branch,
                "exit 1",
                f"throw {exception_variable}",
            ),
            replace_unique_static_mutation(
                branch,
                'schema = "mrie.ir_s1_boundary_tool_failure.v3"',
                'schema = "mrie.ir_s1_boundary_tool_failure.v1"',
            ),
            replace_unique_static_mutation(
                branch,
                'create_once_publication_disposition = "NONE"',
                'create_once_publication_disposition = "UNKNOWN"',
            ),
        )
        for mutation in negative_mutations:
            assert not early_failure_branch_contract_holds(
                mutation,
                diagnostic_variable=diagnostic_variable,
                exception_variable=exception_variable,
                detail=detail,
                stage=stage,
            )

    broker_catch_anchor = "\ncatch {\n    $brokerFailure = $_"
    assert broker.count(broker_catch_anchor) == 1
    broker_catch_start = broker.index(broker_catch_anchor)
    broker_catch = broker[broker_catch_start:]
    catch_publication_guard = broker_catch.index(
        "if (-not $terminalWritten -and -not $postSealFailure -and "
        '$script:publicationStage -ceq "PRE_INVENTORY")'
    )
    outer_failure_start = broker_catch.index("$failure = [ordered]@{", catch_publication_guard)
    outer_failure_disposition = broker_catch.index(
        "create_once_publication_disposition = $createOncePublicationDisposition",
        outer_failure_start,
    )
    outer_failure_diagnostic = broker_catch.index(
        "failure_diagnostic = $brokerFailureDiagnostic", outer_failure_start
    )
    outer_failure_schema = broker_catch.index(
        'schema = "mrie.ir_s1_boundary_tool_failure.v3"', outer_failure_start
    )
    outer_failure_publication = broker_catch.index(
        'Write-CreateOnceJson -Path (Join-Path $stateRoot "failure.json") -Value $failure',
        outer_failure_schema,
    )
    generic_diagnostic_constructor = broker_catch.index(
        "$brokerFailureDiagnostic = New-BrokerFailureDiagnostic"
    )
    generic_diagnostic_exception_binding = broker_catch.index(
        "-Exception $brokerFailureException", generic_diagnostic_constructor
    )
    generic_diagnostic_stage_binding = broker_catch.index(
        "-Stage $brokerFailureStage", generic_diagnostic_exception_binding
    )
    generic_post_seal = broker_catch.index("$postSealFailure = (", generic_diagnostic_stage_binding)
    catch_order = [
        broker_catch.index("$brokerFailure = $_"),
        broker_catch.index("$brokerFailureException = $brokerFailure.Exception"),
        broker_catch.index("$brokerFailureStage = [string]$script:brokerStage"),
        broker_catch.index(
            "$brokerFailureOriginalMessage = [string]$brokerFailureException.Message"
        ),
        broker_catch.index("$brokerFailureScalarMessage = ConvertTo-BrokerDiagnosticScalarMessage"),
        broker_catch.index("$brokerFailureOriginalMessageSha256 = Get-Sha256Hex -Bytes ("),
        generic_diagnostic_constructor,
        generic_diagnostic_exception_binding,
        generic_diagnostic_stage_binding,
        generic_post_seal,
        broker_catch.index("[MrieIrS1BrokerJob]::Terminate($jobHandle, 197)"),
        broker_catch.index("Stop-And-ReconcileJob"),
        broker_catch.index("Remove-FakeInstances"),
        catch_publication_guard,
        broker_catch.index("$failureDetail = if (", catch_publication_guard),
        broker_catch.index(
            '$script:failureDetail -ceq "UNEXPECTED_EVIDENCE_ARTIFACT"',
            catch_publication_guard,
        ),
        broker_catch.index(
            "$createOncePublicationDisposition = if ($script:createOnceCommittedFailure)",
            catch_publication_guard,
        ),
        outer_failure_start,
        outer_failure_disposition,
        outer_failure_diagnostic,
        outer_failure_schema,
        outer_failure_publication,
        broker_catch.index("elseif ($postSealFailure)"),
        broker_catch.index('$scenario -cne "inventory_seal_failure"'),
        broker_catch.index("Write-BrokerFailureDiagnosticToStandardError"),
    ]
    assert catch_order == sorted(catch_order)

    def exact_generic_diagnostic_constructor(source: str) -> bool:
        constructor_marker = "$brokerFailureDiagnostic = New-BrokerFailureDiagnostic"
        exception_marker = "-Exception $brokerFailureException"
        stage_marker = "-Stage $brokerFailureStage"
        try:
            constructor = source.index(constructor_marker)
            exception_binding = source.index(exception_marker, constructor)
            stage_binding = source.index(stage_marker, exception_binding)
            post_seal = source.index("$postSealFailure = (", stage_binding)
            terminate = source.index("[MrieIrS1BrokerJob]::Terminate($jobHandle, 197)", post_seal)
            reconcile = source.index("Stop-And-ReconcileJob", post_seal)
        except ValueError:
            return False
        return (
            constructor < exception_binding < stage_binding < post_seal
            and post_seal < terminate
            and post_seal < reconcile
            and source.count(constructor_marker) == 1
            and source.count(exception_marker) == 1
            and source.count(stage_marker) == 1
        )

    assert exact_generic_diagnostic_constructor(broker_catch)
    generic_constructor_negative_mutations = (
        replace_unique_static_mutation(
            broker_catch,
            "-Exception $brokerFailureException",
            "-Exception $fabricatedFailureException",
        ),
        replace_unique_static_mutation(
            broker_catch,
            "-Stage $brokerFailureStage",
            "-Stage $fabricatedFailureStage",
        ),
    )
    for mutation in generic_constructor_negative_mutations:
        assert not exact_generic_diagnostic_constructor(mutation)

    outer_failure_source = broker_catch[outer_failure_start:outer_failure_publication]
    assert (
        "create_once_publication_disposition = $createOncePublicationDisposition"
        in outer_failure_source
    )
    assert "failure_diagnostic = $brokerFailureDiagnostic" in outer_failure_source
    assert 'schema = "mrie.ir_s1_boundary_tool_failure.v3"' in outer_failure_source
    assert '$script:failureDetail -ceq "UNEXPECTED_EVIDENCE_ARTIFACT"' in broker_catch
    assert '$scenario -ceq "unexpected_evidence_artifact" -and' not in broker_catch
    assert (
        "$createOncePublicationDisposition = if ($script:createOnceCommittedFailure)"
        in broker_catch
    )
    assert broker_catch.count('"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"') == 2
    assert broker_catch.count('"NONE"') >= 1
    assert (
        "exception_message_scalar_repaired = "
        "[bool]$brokerFailureScalarMessage.Repaired" in broker_catch
    )
    assert "exception_message_sha256 = $brokerFailureOriginalMessageSha256" in broker_catch
    assert 'schema = "mrie.ir_s1_broker_failure_diagnostic.v2"' in broker_catch
    assert "$physicalInventorySealExists -or" in broker_catch
    assert '"INVENTORY_SEALING", "INVENTORY_SEALED", "TERMINAL_WRITING",' in broker_catch
    assert '"TERMINAL_WRITTEN", "OUTPUT_WRITTEN"' in broker_catch
    assert broker_catch.count("Write-CreateOnceJson") == 1
    assert "Write-ReplaceJson" not in broker_catch
    assert "Write-EvidenceInventory" not in broker_catch
    assert "Write-Terminal" not in broker_catch
    post_seal_branch = broker_catch[
        broker_catch.index("elseif ($postSealFailure)") : broker_catch.index(
            '$scenario -cne "inventory_seal_failure"'
        )
    ]
    assert not re.search(r"Write-[A-Za-z]", post_seal_branch)
    stderr_guard = broker_catch[
        broker_catch.index('$scenario -cne "inventory_seal_failure"') : broker_catch.index(
            "Write-BrokerFailureDiagnosticToStandardError"
        )
    ]
    assert "-not $postSealFailure" in stderr_guard

    failure_writer_prefix = (
        'Write-CreateOnceJson -Path (Join-Path $stateRoot "failure.json") -Value '
    )
    inline_failure_writer = failure_writer_prefix + "([ordered]@{"
    generic_failure_writer = failure_writer_prefix + "$failure"

    def exact_broker_failure_writer_inventory(source: str) -> bool:
        return (
            source.count(failure_writer_prefix) == 3
            and source.count(inline_failure_writer) == 2
            and source.count(generic_failure_writer) == 1
        )

    assert exact_broker_failure_writer_inventory(broker)
    failure_writer_negative_mutations: list[str] = []
    for governed_branch in governed_early_failure_branches:
        branch_without_writer = replace_unique_static_mutation(
            governed_branch,
            inline_failure_writer,
            "",
        )
        failure_writer_negative_mutations.append(
            replace_unique_static_mutation(
                broker,
                governed_branch,
                branch_without_writer,
            )
        )
    failure_writer_negative_mutations.extend(
        (
            replace_unique_static_mutation(
                broker,
                generic_failure_writer,
                "",
            ),
            replace_unique_static_mutation(
                broker,
                generic_failure_writer,
                generic_failure_writer + "\n" + generic_failure_writer,
            ),
        )
    )
    for mutation in failure_writer_negative_mutations:
        assert not exact_broker_failure_writer_inventory(mutation)

    pending_batch_initialization = (
        "$script:activeDeadlineTransitionPermit = $null\n"
        "$script:pendingBatchAdmission = $null\n"
        "$script:pendingNextCommandBinding = $null"
    )
    per_command_stage_reset = (
        "        for ($ordinal = 1; $ordinal -le $commandCount; $ordinal++) {\n"
        '            $script:brokerStage = "ORCHESTRATE_REHEARSAL"\n'
        '            $suffix = $ordinal.ToString("0000")'
    )
    child_identity_replay_guard = (
        '    $childIdentityRejectionMessage = "The retained child process identity is stale, '
        'replayed, or substituted."\n'
        "    $identityWasPreviouslyBound = @(\n"
        "        $script:boundChildProcessIdentities | Where-Object {\n"
        "            $_.ProcessId -eq [uint32]$childReady.process_id -and\n"
        "            $_.ProcessCreationFileTimeUtc -ceq "
        "[string]$childReady.process_creation_filetime_utc -and\n"
        "            $_.ProcessImagePath -ceq [string]$childReady.process_image_path\n"
        "        }\n"
        "    ).Count -ne 0\n"
        "    if ($identityWasPreviouslyBound) {\n"
        "        throw $childIdentityRejectionMessage\n"
        "    }\n"
        "    $childProcessIdentity = [MrieIrS1BrokerJob]::OpenBoundChild("
        "$jobHandle, [uint32]$childReady.process_id)"
    )
    child_identity_post_open_rejection = (
        "    if (\n"
        "        $childProcessIdentity.ProcessCreationFileTimeUtc -cne "
        "[string]$childReady.process_creation_filetime_utc -or\n"
        "        $childProcessIdentity.ProcessImagePath -cne "
        "[string]$childReady.process_image_path -or\n"
        "        -not $childProcessIdentity.IsInJob($jobHandle) -or\n"
        "        [MrieIrS1BrokerJob]::Active($jobHandle) -ne 1\n"
        "    ) { $childProcessIdentity.Dispose(); throw $childIdentityRejectionMessage }"
    )
    child_identity_replay_cause = (
        "The retained child process identity is stale, replayed, or substituted."
    )

    def exact_candidate_66_runtime_guards(source: str) -> bool:
        return (
            source.count(pending_batch_initialization) == 1
            and source.count("$script:pendingBatchAdmission = $null") == 4
            and source.count('$script:brokerStage = "ORCHESTRATE_REHEARSAL"') == 2
            and source.count(per_command_stage_reset) == 1
            and source.count(child_identity_replay_guard) == 1
            and source.count(child_identity_post_open_rejection) == 1
            and source.count(child_identity_replay_cause) == 1
            and source.count("throw $childIdentityRejectionMessage") == 2
        )

    assert exact_candidate_66_runtime_guards(broker)
    child_replay_open = (
        "    $childProcessIdentity = [MrieIrS1BrokerJob]::OpenBoundChild("
        "$jobHandle, [uint32]$childReady.process_id)"
    )
    candidate_66_runtime_guard_mutations = (
        replace_unique_static_mutation(
            broker,
            pending_batch_initialization,
            pending_batch_initialization.replace(
                "$script:pendingBatchAdmission = $null\n",
                "",
            ),
        ),
        replace_unique_static_mutation(
            broker,
            per_command_stage_reset,
            per_command_stage_reset.replace(
                '            $script:brokerStage = "ORCHESTRATE_REHEARSAL"\n',
                '            $script:brokerStage = "COMMAND_COMPLETION_HANDOFF"\n',
            ),
        ),
        replace_unique_static_mutation(
            broker,
            "            $_.ProcessCreationFileTimeUtc -ceq "
            "[string]$childReady.process_creation_filetime_utc -and\n",
            "            $true -and\n",
        ),
        replace_unique_static_mutation(
            broker,
            child_identity_replay_guard,
            child_replay_open + "\n" + child_identity_replay_guard.replace(child_replay_open, ""),
        ),
    )
    for mutation in candidate_66_runtime_guard_mutations:
        assert not exact_candidate_66_runtime_guards(mutation)

    def exact_child_identity_replay_cause(source: str) -> bool:
        return source.count(child_identity_replay_cause) == 1

    assert exact_child_identity_replay_cause(broker)
    child_identity_replay_omission = replace_unique_static_mutation(
        broker,
        child_identity_replay_cause,
        "The retained child process identity failed.",
    )
    assert not exact_child_identity_replay_cause(child_identity_replay_omission)

    coordinator_exit_code_capture = coordinator.index(
        "$childExitCode = [long]$currentChild.ExitCode()"
    )
    coordinator_capture = coordinator.index(
        "$capturedOutput = $currentChild.ReadCaptured(8192)",
        coordinator_exit_code_capture,
    )
    coordinator_overrun_predicate = coordinator.index(
        "$monitorOverrunTerminationObserved = (", coordinator_capture
    )
    coordinator_overrun_rejection = coordinator.index(
        'throw "The monitor-overrun child did not preserve its exact termination contract."',
        coordinator_overrun_predicate,
    )
    coordinator_output_flag_false = coordinator.index(
        "$commandOutputPublished = $false", coordinator_overrun_rejection
    )
    coordinator_output_suppression = coordinator.index(
        "if (-not $deadlineExpiredAtCompletion -and -not $monitorOverrunTerminationObserved)",
        coordinator_output_flag_false,
    )
    coordinator_output_sample = coordinator.index(
        "$outputAdmissionTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()",
        coordinator_output_suppression,
    )
    coordinator_output_admission = coordinator.index(
        "if ($outputAdmissionTicks -lt $deadlineTicks)",
        coordinator_output_sample,
    )
    coordinator_output = coordinator.index(
        'Write-CreateOnceJson -Path (Join-Path $stateRoot "command-output-$suffix.json")',
        coordinator_output_admission,
    )
    coordinator_output_flag_true = coordinator.index(
        "$commandOutputPublished = $true", coordinator_output
    )
    coordinator_output_expiry_else = coordinator.index("else {", coordinator_output_flag_true)
    coordinator_output_expiry_set = coordinator.index(
        "$deadlineExpiredAtCompletion = $true", coordinator_output_expiry_else
    )
    coordinator_dispose = coordinator.index(
        "$currentChild.Dispose()", coordinator_output_expiry_set
    )
    coordinator_active_zero = coordinator.index(
        "if ([MrieIrS1CoordinatorJob]::Active($jobHandle) -ne 0)",
        coordinator_dispose,
    )
    coordinator_zero_reconciliation = coordinator.index(
        'throw "The Job Object did not reconcile between commands."',
        coordinator_active_zero,
    )
    coordinator_decision_sample = coordinator.index(
        "$decisionAdmissionTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()",
        coordinator_zero_reconciliation,
    )
    coordinator_decision_expiry = coordinator.index(
        "if ($deadlineExpiredAtCompletion -or $decisionAdmissionTicks -ge $deadlineTicks)",
        coordinator_decision_sample,
    )
    coordinator_output_preservation_guard = coordinator.index(
        "if (-not $commandOutputPublished -and -not $monitorOverrunTerminationObserved)",
        coordinator_decision_expiry,
    )
    decision_segment = coordinator[
        coordinator_decision_expiry:coordinator_output_preservation_guard
    ]
    decision_break_matches = list(re.finditer(r"(?m)^\s*break\s*$", decision_segment))
    assert len(decision_break_matches) == 1
    coordinator_decision_break = coordinator_decision_expiry + decision_break_matches[0].start()
    coordinator_output_preservation_rejection = coordinator.index(
        'throw "The bounded child output was not preserved before completion handling."',
        coordinator_output_preservation_guard,
    )
    coordinator_nonzero_rejection = coordinator.index(
        'throw "The deterministic synthetic child failed."',
        coordinator_output_preservation_rejection,
    )
    coordinator_output_rejection = coordinator.index(
        'throw "The deterministic synthetic child emitted unexpected output."',
        coordinator_nonzero_rejection,
    )
    coordinator_complete_sample = coordinator.index(
        "$completeAdmissionTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()",
        coordinator_output_rejection,
    )
    coordinator_complete_expiry = coordinator.index(
        "if ($completeAdmissionTicks -ge $deadlineTicks)",
        coordinator_complete_sample,
    )
    coordinator_complete = coordinator.index(
        'Write-CreateOnceJson -Path (Join-Path $stateRoot "command-complete-$suffix.json")',
        coordinator_complete_expiry,
    )
    completion_segment = coordinator[coordinator_complete_expiry:coordinator_complete]
    completion_break_matches = list(re.finditer(r"(?m)^\s*break\s*$", completion_segment))
    assert len(completion_break_matches) == 1
    coordinator_complete_break = coordinator_complete_expiry + completion_break_matches[0].start()
    assert (
        coordinator_exit_code_capture
        < coordinator_capture
        < coordinator_overrun_predicate
        < coordinator_overrun_rejection
        < coordinator_output_flag_false
        < coordinator_output_suppression
        < coordinator_output_sample
        < coordinator_output_admission
        < coordinator_output
        < coordinator_output_flag_true
        < coordinator_output_expiry_else
        < coordinator_output_expiry_set
        < coordinator_dispose
        < coordinator_active_zero
        < coordinator_zero_reconciliation
        < coordinator_decision_sample
        < coordinator_decision_expiry
        < coordinator_decision_break
        < coordinator_output_preservation_guard
        < coordinator_output_preservation_rejection
        < coordinator_nonzero_rejection
        < coordinator_output_rejection
        < coordinator_complete_sample
        < coordinator_complete_expiry
        < coordinator_complete_break
        < coordinator_complete
    )

    output_publication_marker = (
        'Write-CreateOnceJson -Path (Join-Path $stateRoot "command-output-$suffix.json")'
    )
    output_expiry_else_block = (
        "                else {\n"
        "                    $deadlineExpiredAtCompletion = $true\n"
        "                }"
    )
    monitor_overrun_termination_block = (
        "            $monitorOverrunTerminationObserved = (\n"
        '                $Scenario -ceq "monitor_overrun" -and\n'
        "                $longRunning -and\n"
        "                $ordinal -eq 1 -and\n"
        "                $childExitCode -eq 409 -and\n"
        "                $completionObservedTicks -gt [long]$deadline.issued_monotonic_ticks -and\n"
        "                $stdoutBytes.Length -eq 0 -and\n"
        "                $stderrBytes.Length -eq 0\n"
        "            )\n"
        '            if ($Scenario -ceq "monitor_overrun" -and '
        "-not $monitorOverrunTerminationObserved) {\n"
        '                throw "The monitor-overrun child did not preserve its exact '
        'termination contract."\n'
        "            }"
    )
    output_preservation_guard_block = (
        "            if (-not $commandOutputPublished -and "
        "-not $monitorOverrunTerminationObserved) {\n"
        '                throw "The bounded child output was not preserved before '
        'completion handling."\n'
        "            }"
    )
    nonzero_rejection_block = (
        "            if (-not $longRunning -and $childExitCode -ne 0) {\n"
        '                throw "The deterministic synthetic child failed."\n'
        "            }"
    )

    def coordinator_completion_contract_holds(source: str) -> bool:
        try:
            exit_code_capture = source.index("$childExitCode = [long]$currentChild.ExitCode()")
            capture = source.index(
                "$capturedOutput = $currentChild.ReadCaptured(8192)",
                exit_code_capture,
            )
            overrun_predicate = source.index("$monitorOverrunTerminationObserved = (", capture)
            overrun_rejection = source.index(
                'throw "The monitor-overrun child did not preserve its exact termination contract."',
                overrun_predicate,
            )
            output_false = source.index("$commandOutputPublished = $false", overrun_rejection)
            output_suppression = source.index(
                "if (-not $deadlineExpiredAtCompletion -and "
                "-not $monitorOverrunTerminationObserved)",
                output_false,
            )
            output_sample = source.index(
                "$outputAdmissionTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()",
                output_suppression,
            )
            output_admission = source.index(
                "if ($outputAdmissionTicks -lt $deadlineTicks)", output_sample
            )
            output_publication = source.index(output_publication_marker, output_admission)
            output_true = source.index("$commandOutputPublished = $true", output_publication)
            output_expiry_else = source.index(output_expiry_else_block, output_true)
            dispose = source.index("$currentChild.Dispose()", output_expiry_else)
            active_zero = source.index(
                "if ([MrieIrS1CoordinatorJob]::Active($jobHandle) -ne 0)",
                dispose,
            )
            decision_sample = source.index(
                "$decisionAdmissionTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()",
                active_zero,
            )
            decision_expiry = source.index(
                "if ($deadlineExpiredAtCompletion -or $decisionAdmissionTicks -ge $deadlineTicks)",
                decision_sample,
            )
            output_guard = source.index(
                "if (-not $commandOutputPublished -and -not $monitorOverrunTerminationObserved)",
                decision_expiry,
            )
            output_rejection = source.index(
                'throw "The bounded child output was not preserved before completion handling."',
                output_guard,
            )
            nonzero_rejection = source.index(
                'throw "The deterministic synthetic child failed."',
                output_rejection,
            )
            captured_output_rejection = source.index(
                'throw "The deterministic synthetic child emitted unexpected output."',
                nonzero_rejection,
            )
        except ValueError:
            return False
        decision_source = source[decision_expiry:output_guard]
        required_cached_uses = (
            "$stdoutBytes = [byte[]]$capturedOutput.Stdout",
            "$stderrBytes = [byte[]]$capturedOutput.Stderr",
            "$stdoutSha256 = Get-Sha256Hex -Bytes $stdoutBytes",
            "$stderrSha256 = Get-Sha256Hex -Bytes $stderrBytes",
            "exit_code = $childExitCode",
            "stderr_byte_count = $stderrBytes.Length",
            "stdout_byte_count = $stdoutBytes.Length",
            "if (-not $longRunning -and $childExitCode -ne 0)",
            "($stdoutBytes.Length -ne 0 -or $stderrBytes.Length -ne 0)",
        )
        return (
            exit_code_capture
            < capture
            < overrun_predicate
            < overrun_rejection
            < output_false
            < output_suppression
            < output_sample
            < output_admission
            < output_publication
            < output_true
            < output_expiry_else
            < dispose
            < active_zero
            < decision_sample
            < decision_expiry
            < output_guard
            < output_rejection
            < nonzero_rejection
            < captured_output_rejection
            and source.count("$currentChild.ExitCode()") == 1
            and source.count("$currentChild.ReadCaptured(8192)") == 1
            and source.count("$commandOutputPublished = $false") == 1
            and source.count("$commandOutputPublished = $true") == 1
            and source.count(monitor_overrun_termination_block) == 1
            and source.count(
                "if (-not $deadlineExpiredAtCompletion -and "
                "-not $monitorOverrunTerminationObserved)"
            )
            == 1
            and source.count(
                "if (-not $commandOutputPublished -and -not $monitorOverrunTerminationObserved)"
            )
            == 1
            and source.count(output_expiry_else_block) == 1
            and len(re.findall(r"(?m)^\s*break\s*$", decision_source)) == 1
            and not re.findall(r"(?m)^\s*continue\s*$", decision_source)
            and all(snippet in source for snippet in required_cached_uses)
        )

    coordinator_completion_contract_source = coordinator[
        coordinator_exit_code_capture:coordinator_complete_sample
    ]
    assert coordinator_completion_contract_holds(coordinator_completion_contract_source)
    coordinator_negative_mutations = (
        replace_unique_static_mutation(
            coordinator_completion_contract_source,
            "$commandOutputPublished = $true",
            "",
        ),
        swap_unique_static_mutation(
            coordinator_completion_contract_source,
            output_publication_marker,
            "$commandOutputPublished = $true",
            sentinel="__OUTPUT_PUBLICATION__",
        ),
        replace_unique_static_mutation(
            coordinator_completion_contract_source,
            output_expiry_else_block,
            "",
        ),
        replace_unique_static_mutation(
            coordinator_completion_contract_source,
            "if (-not $commandOutputPublished -and -not $monitorOverrunTerminationObserved)",
            "if ($true)",
        ),
        replace_unique_static_mutation(
            coordinator_completion_contract_source,
            '                $Scenario -ceq "monitor_overrun" -and\n'
            "                $longRunning -and",
            '                $Scenario -cne "monitor_overrun" -and\n'
            "                $longRunning -and",
        ),
        replace_unique_static_mutation(
            coordinator_completion_contract_source,
            "$childExitCode -eq 409 -and",
            "$childExitCode -ge 0 -and",
        ),
        replace_unique_static_mutation(
            coordinator_completion_contract_source,
            "if (-not $deadlineExpiredAtCompletion -and -not $monitorOverrunTerminationObserved)",
            "if (-not $deadlineExpiredAtCompletion)",
        ),
        swap_unique_static_mutation(
            coordinator_completion_contract_source,
            output_preservation_guard_block,
            nonzero_rejection_block,
            sentinel="__OUTPUT_PRESERVATION_GUARD__",
        ),
        replace_unique_static_mutation(
            coordinator_completion_contract_source,
            "$capturedOutput = $currentChild.ReadCaptured(8192)",
            "$capturedOutput = $currentChild.ReadCaptured(8192)\n"
            "$capturedOutput = $currentChild.ReadCaptured(8192)",
        ),
        replace_unique_static_mutation(
            coordinator_completion_contract_source,
            "$childExitCode = [long]$currentChild.ExitCode()",
            "$childExitCode = [long]$currentChild.ExitCode()\n"
            "$childExitCode = [long]$currentChild.ExitCode()",
        ),
        replace_unique_static_mutation(
            coordinator_completion_contract_source,
            "if (-not $longRunning -and $childExitCode -ne 0)",
            "if (-not $longRunning -and $currentChild.ExitCode() -ne 0)",
        ),
        replace_unique_static_mutation(
            coordinator_completion_contract_source,
            "$stdoutBytes.Length -ne 0",
            "$currentChild.ReadCaptured(8192).Stdout.Length -ne 0",
        ),
    )
    for mutation in coordinator_negative_mutations:
        assert not coordinator_completion_contract_holds(mutation)

    rejection_segment = coordinator[
        coordinator_output_preservation_rejection:coordinator_complete_sample
    ]
    assert "$deadlineExpiredAtCompletion = $true" in decision_segment
    assert len(re.findall(r"(?m)^\s*break\s*$", decision_segment)) == 1
    assert not re.findall(r"(?m)^\s*continue\s*$", decision_segment)
    assert "$deadlineExpiredAtCompletion = $true" in completion_segment
    assert len(re.findall(r"(?m)^\s*break\s*$", completion_segment)) == 1
    assert not re.findall(r"(?m)^\s*continue\s*$", completion_segment)
    for bounded_break_segment in (decision_segment, completion_segment):
        assert len(re.findall(r"(?m)^\s*break\s*$", bounded_break_segment)) == 1
        break_line = re.findall(r"(?m)^\s*break\s*$", bounded_break_segment)[0]
        assert break_line.count("break") == 1
        break_to_continue = replace_unique_static_mutation(
            bounded_break_segment,
            break_line,
            break_line.replace("break", "continue", 1),
        )
        assert len(re.findall(r"(?m)^\s*break\s*$", break_to_continue)) == 0
        assert len(re.findall(r"(?m)^\s*continue\s*$", break_to_continue)) == 1
    assert "if (-not $longRunning -and $childExitCode -ne 0)" in rejection_segment
    assert "$childExitCode -ne 0)" in rejection_segment
    assert '"command-complete-$suffix.json"' not in rejection_segment
    coordinator_completion_path = coordinator[coordinator_decision_sample:coordinator_complete]
    assert "$decisionAdmissionTicks -lt $deadlineTicks" not in coordinator_completion_path
    assert "$completeAdmissionTicks -lt $deadlineTicks" not in coordinator_completion_path
    assert (
        "-not $deadlineExpiredAtCompletion -and $childExitCode -ne 0"
        not in coordinator_completion_path
    )
    assert 'if ($Path.EndsWith(".replacement", [System.StringComparison]::Ordinal))' in broker
    for publication_state in (
        "PRE_INVENTORY",
        "INVENTORY_SEALING",
        "INVENTORY_SEALED",
        "TERMINAL_WRITING",
        "TERMINAL_WRITTEN",
        "OUTPUT_WRITTEN",
    ):
        assert publication_state in combined
    assert broker.index('$script:publicationStage = "INVENTORY_SEALING"') < broker.index(
        '$script:publicationStage = "INVENTORY_SEALED"'
    )
    assert (
        broker.index("$candidateStateRoot =")
        < broker.index("Assert-IrS1StateCapacity -ProspectiveStateRoot $candidateStateRoot")
        < broker.index("$stateRoot = $candidateStateRoot")
    )
    assert "-RequestedInventoryMembers ($capacityMaximumInventoryMembers + 1)" in coordinator
    assert (
        "-ProspectiveRetainedIdentityMaximum "
        "($capacityRetainedIdentityCapPerProcess + 1)" in coordinator
    )
    capacity_fixture_index = coordinator.index('if ($Scenario -ceq "capacity_cap_plus_one")')
    first_identity_acquisition = coordinator.index(
        "Add-RetainedPathIdentity -Path $projectRoot -Directory $true"
    )
    assert capacity_fixture_index < first_identity_acquisition


def test_unknown_mode_scenario_and_extra_argument_are_rejected_before_state() -> None:
    invalid_mode = subprocess.run(
        [
            str(POWERSHELL),
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-File",
            str(COORDINATOR),
            "-Mode",
            "LIVE",
            "-Scenario",
            "success",
            "-RehearsalId",
            "ir-s1-test-invalid-mode",
        ],
        cwd=ROOT,
        env=_minimal_environment(),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=10,
    )
    invalid_scenario = subprocess.run(
        [
            str(POWERSHELL),
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-File",
            str(COORDINATOR),
            "-Mode",
            "REHEARSE_TOOL",
            "-Scenario",
            "unknown",
            "-RehearsalId",
            "ir-s1-test-invalid-scenario",
        ],
        cwd=ROOT,
        env=_minimal_environment(),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=10,
    )
    coordinator_extra = subprocess.run(
        [
            *_coordinator_command("ir-s1-test-invalid-extra-coordinator", "success"),
            "unexpected-positional-input",
        ],
        cwd=ROOT,
        env=_minimal_environment(),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=10,
    )
    broker_extra = subprocess.run(
        [
            str(POWERSHELL),
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-File",
            str(BROKER),
            "-Mode",
            "REHEARSE_TOOL",
            "-RequestPath",
            str(ROOT / "pyproject.toml"),
            "unexpected-positional-input",
        ],
        cwd=ROOT,
        env=_minimal_environment(),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=10,
    )

    assert invalid_mode.returncode != 0
    assert invalid_scenario.returncode != 0
    assert coordinator_extra.returncode != 0
    assert b"Unexpected positional arguments are prohibited." in coordinator_extra.stderr
    assert b"VariableIsUndefined" not in coordinator_extra.stderr
    assert b"PositionalParameterNotFound" not in coordinator_extra.stderr
    assert broker_extra.returncode != 0
    assert b"Unexpected positional arguments are prohibited." in broker_extra.stderr
    assert b"VariableIsUndefined" not in broker_extra.stderr
    assert b"PositionalParameterNotFound" not in broker_extra.stderr
    assert b"PASS_SYNTHETIC" not in coordinator_extra.stdout
    assert b"PASS_SYNTHETIC" not in broker_extra.stdout
    assert not any(BOUNDARY_BASE.glob("ir-s1-test-invalid-*"))
