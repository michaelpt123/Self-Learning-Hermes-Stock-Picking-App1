"""Governed Phase 3D silver-reproduction coordinator.

The coordinator is deliberately standard-library-only.  Production MRIE
modules are imported only by a tightly bound worker after its plan has been
validated.  ``REHEARSAL`` publishes real synthetic raw evidence through the
production immutable stores and runs the production silver normalizer twice.
The governed public rehearsal route is structurally bound to the accepted
trusted-synthetic reduced-assurance profile.  It remains non-executable until
the exact PowerShell 7, project-local runtime, and external-Git closure
identities are separately frozen.  A private worker refuses before plan access
unless it consumes an exact parent-issued, profile-bound claim.
``AUTHORIZED_REPRODUCTION`` is unconditionally dormant in this candidate;
no live worker-plan or runtime path exists here, and the complete data-bearing
filesystem-containment provider contract remains mandatory.
"""

from __future__ import annotations

import argparse
import ast
import base64
import binascii
import contextlib
import hashlib
import hmac
import importlib.abc
import importlib.machinery
import io
import json
import math
import os
import re
import secrets
import stat
import subprocess
import sys
import tarfile
import threading
import time
import zipfile
from collections.abc import AbstractSet, Iterator, Mapping, Sequence
from dataclasses import asdict, dataclass, field, replace
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from pathlib import Path, PurePosixPath
from types import ModuleType, SimpleNamespace
from typing import BinaryIO, Final, Literal, NoReturn

SCHEMA_VERSION: Final = "mrie.phase3d_silver_reproduction_entry.v3"
WORKER_PLAN_SCHEMA_VERSION: Final = "mrie.phase3d_silver_reproduction_worker_plan.v3"
WORKER_RESULT_SCHEMA_VERSION: Final = "mrie.phase3d_silver_reproduction_worker_result.v3"
WORKER_CLAIM_SCHEMA_VERSION: Final = "mrie.phase3d_silver_reproduction_worker_claim.v1"
PUBLIC_PROVENANCE_SCHEMA_VERSION: Final = "mrie.phase3d_silver_reproduction_public_provenance.v1"
PAIRED_FAILURE_PROOF_SCHEMA_VERSION: Final = "mrie.phase3d_paired_failure_proof.v1"
TRUSTED_SYNTHETIC_GATE_PLAN_SCHEMA_VERSION: Final = "mrie.phase3d_trusted_synthetic_gate_plan.v3"
TRUSTED_SYNTHETIC_GATE_CLAIM_SCHEMA_VERSION: Final = "mrie.phase3d_trusted_synthetic_gate_claim.v2"
TRUSTED_SYNTHETIC_GATE_RESULT_SCHEMA_VERSION: Final = (
    "mrie.phase3d_trusted_synthetic_gate_result.v3"
)
TRUSTED_SYNTHETIC_GATE_CLAIM_CONSUMPTION_SCHEMA_VERSION: Final = (
    "mrie.phase3d_trusted_synthetic_gate_claim_consumption.v1"
)

TRUSTED_SYNTHETIC_ASSURANCE_PROFILE: Final = "TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1"
EXACT_DATA_BEARING_ASSURANCE_PROFILE: Final = "EXACT_DATA_BEARING_CONTAINMENT_V1"
SYNTHETIC_SUCCESS_STATUS: Final = "PASS_SYNTHETIC_NONSECURITY"
SYNTHETIC_WORKER_VERIFIED_STATUS: Final = "WORKER_OUTPUT_VERIFIED_NONTERMINAL"
COORDINATOR_READY_STATUS: Final = "COORDINATOR_READY_FOR_WRAPPER_FINALIZATION"
COORDINATOR_TERMINAL_FILENAME: Final = "coordinator-terminal.json"
WRAPPER_TERMINAL_FILENAME: Final = "terminal.json"
WRAPPER_FINALIZATION_SCHEMA_VERSION: Final = "mrie.phase3d_wrapper_final_terminal.v1"

# These identities are intentionally unset.  Their absence is the static
# successor's execution refusal, not permission to discover or select them at
# runtime.  In particular, Windows PowerShell 5.1 and PATH lookup are never a
# substitute for the separately frozen project-standard PowerShell 7 identity.
PROJECT_STANDARD_POWERSHELL7_IDENTITY: Final[Mapping[str, object] | None] = None
PROJECT_LOCAL_CPYTHON_BASE_IDENTITY: Final[str | None] = None
EXTERNAL_GIT_RUNTIME_CLOSURE_IDENTITY: Final[str | None] = None
TRUSTED_SYNTHETIC_GATE_SCRIPT_IDENTITY: Final[Mapping[str, object] | None] = None
TRUSTED_SYNTHETIC_GATE_DOCTOR_IDENTITY: Final[Mapping[str, object] | None] = None
TRUSTED_SYNTHETIC_GATE_TEST_IDENTITY: Final[Mapping[str, object] | None] = None
TRUSTED_SYNTHETIC_GATE_RUNTIME_IDENTITY: Final[Mapping[str, object] | None] = None
TRUSTED_SYNTHETIC_GATE_DEPENDENCY_IDENTITY: Final[Mapping[str, object] | None] = None
TRUSTED_SYNTHETIC_GATE_SOURCE_IDENTITY: Final[Mapping[str, object] | None] = None
TRUSTED_SYNTHETIC_GATE_GIT_IDENTITY: Final[Mapping[str, object] | None] = None

EXPECTED_ROOT: Final = Path(r"C:\Projects\Market Rotation Intelligence Engine")
EXPECTED_BRANCH: Final = "main"
EXPECTED_PREPARATION_BASELINE_HEAD: Final = "f67f24d4e8f5feb11f6972d428e8ed30fbf9d349"
EXPECTED_PREPARATION_BASELINE_TREE: Final = "8168820e6295a2561d8ad18110b685b365b891c0"
GIT_EXECUTABLE: Final = Path(r"C:\Program Files\Git\cmd\git.exe")
GIT_CONFIG_RELATIVE_PATH: Final = PurePosixPath(".git/config")
GIT_CONFIG_BYTE_COUNT: Final = 166
GIT_CONFIG_SHA256: Final = "C46A6B92587BA0498859C4FD8E953417EDFF90F9AE4095398EF1E1D139CE3A61"
GIT_INFO_EXCLUDE_RELATIVE_PATH: Final = PurePosixPath(".git/info/exclude")
GIT_INFO_EXCLUDE_BYTE_COUNT: Final = 240
GIT_INFO_EXCLUDE_SHA256: Final = "6671FE83B7A07C8932EE89164D1F2793B2318058EB8B98DC5C06EE0A5A3B0EC1"
RUNTIME_GUARD_RELATIVE_PATH: Final = PurePosixPath("scripts/ir_r1_run.py")
RUNTIME_GUARD_BYTE_COUNT: Final = 375_324
RUNTIME_GUARD_SHA256: Final = "F67E62445CC6642B4BB6D75F30832FC26D560D3E71F29CA77AECB35A6C8AA355"
DEPENDENCY_RUNTIME_SCHEMA_VERSION: Final = "mrie.ir_r1_dependency_runtime.v1"
DEPENDENCY_RUNTIME_FILE_COUNT: Final = 13_809
DEPENDENCY_RUNTIME_BYTE_TOTAL: Final = 406_412_876
DEPENDENCY_RUNTIME_INVENTORY_SHA256: Final = (
    "3B362CFE474F305FE9D481E229FE1225BCF80F4D6704E4F581A333F5E882EAF0"
)
PYTHON_EXECUTABLE_SHA256: Final = "0B471133E110CFB53A061CAD528CE8E517D7B9AC41A0A396C39AD795A487FC14"
PYTHON_RUNTIME_IDENTITY_SHA256: Final = (
    "872B798BB7A5F8658BFD4D0BF2ED882D60C97C520941C8259B4F2E8031299456"
)

LOCK_RELATIVE_PATH: Final = PurePosixPath("requirements.lock")
LOCK_BYTE_COUNT: Final = 133_394
LOCK_SHA256: Final = "7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E"
SPEC_RELATIVE_PATH: Final = PurePosixPath("docs/PHASE_3_SPECIFICATION.md")
SPEC_BYTE_COUNT: Final = 18_560
SPEC_SHA256: Final = "2E1CF8BF22DE32ADCF99111D3D6CCD85059BE357678B0763AE6E7A3B8F15C112"

RAW_SNAPSHOT_ID: Final = "snapshot-c3b-20260828-20260831t023624z-8bcd4e003943"
RAW_MANIFEST_RELATIVE_PATH: Final = PurePosixPath(
    "data/raw/yahoo/manifests/snapshots/snapshot-c3b-20260828-20260831t023624z-8bcd4e003943.json"
)
RAW_MANIFEST_SHA256: Final = "4CD1702FD4236B70A29104C7367BD82FF84947630D0D00C32AD97C63AEE61CA1"
SILVER_SNAPSHOT_ID: Final = "silver-snapshot-c3b-20260828-20260831t023624z-8bcd4e003943"
ACCEPTED_SILVER_DIRECTORY: Final = PurePosixPath(f"data/silver/{SILVER_SNAPSHOT_ID}")
ACCEPTED_SILVER_MANIFEST_RELATIVE_PATH: Final = (
    ACCEPTED_SILVER_DIRECTORY / "manifests/snapshot.json"
)
ACCEPTED_SILVER_MANIFEST_SHA256: Final = (
    "0BB08F58D8799FFB693661DEE3DF8709AA85BFD537ECFFD07A23EC49BDDEA986"
)
ACCEPTED_SILVER_PARTITION_RELATIVE_PATH: Final = ACCEPTED_SILVER_DIRECTORY / "observations.parquet"
ACCEPTED_SILVER_PARTITION_BYTE_COUNT: Final = 2_425_116
ACCEPTED_SILVER_PARTITION_SHA256: Final = (
    "C04C4FF68E46886CBCB05A861432F72A271D52FEB8D6CF3D575AC1206B311222"
)
ACCEPTED_SILVER_RECORD_COUNT: Final = 45_729

REHEARSAL_BASE_RELATIVE_PATH: Final = PurePosixPath(
    "build/phase3d-trusted-synthetic-evidence/phase3d-silver-reproduction-entry-candidate-1"
)
LIVE_DESTINATION_BASE_RELATIVE_PATH: Final = PurePosixPath("data/silver/reproductions")
PYTHON_SCRIPT_RELATIVE_PATH: Final = PurePosixPath("scripts/phase3_silver_reproduction.py")
WRAPPER_SCRIPT_RELATIVE_PATH: Final = PurePosixPath("scripts/reproduce_phase3_silver.ps1")
DEPENDENCY_SITE_RELATIVE_PATH: Final = PurePosixPath(".venv/Lib/site-packages")
TRUSTED_SYNTHETIC_GATE_SCRIPT_RELATIVE_PATH: Final = PurePosixPath("scripts/check.ps1")
TRUSTED_SYNTHETIC_GATE_DOCTOR_RELATIVE_PATH: Final = PurePosixPath("src/mrie/doctor.py")
TRUSTED_SYNTHETIC_GATE_TEST_RELATIVE_PATH: Final = PurePosixPath(
    "tests/test_ir_s1_synthetic_gate.py"
)
TRUSTED_SYNTHETIC_GATE_RUNTIME_RELATIVE_PATH: Final = PurePosixPath(".venv/Scripts/python.exe")
TRUSTED_SYNTHETIC_GATE_DEPENDENCY_RELATIVE_PATH: Final = PurePosixPath(".venv")
TRUSTED_SYNTHETIC_GATE_SOURCE_RELATIVE_PATH: Final = PurePosixPath("src")
TRUSTED_SYNTHETIC_GATE_GIT_PATH: Final = GIT_EXECUTABLE
TRUSTED_SYNTHETIC_GATE_SELECTOR: Final = "-Phase3dTrustedSyntheticRuntimeGate"
TRUSTED_SYNTHETIC_GATE_TEST_SELECTORS: Final = (
    "tests/test_ir_s1_synthetic_gate.py::"
    "test_ir_s1_gate_is_explicit_offline_and_mutually_exclusive",
    "tests/test_ir_s1_synthetic_gate.py::"
    "test_ir_s1_gate_contains_no_real_boundary_or_network_command",
)
TRUSTED_SYNTHETIC_GATE_STAGES: Final = ("DISPOSABLE_SOURCE", "ACTIVATED_RUNTIME")
TRUSTED_SYNTHETIC_GATE_STAGE_PROBE_BOOTSTRAP_BYTE_COUNT: Final = 13_909
TRUSTED_SYNTHETIC_GATE_STAGE_PROBE_BOOTSTRAP_SHA256: Final = (
    "E40292366DE7BC27357387FD7170D7F10C5D285C71E5F621C6A4051809347528"
)
TRUSTED_SYNTHETIC_GATE_STAGE_PROBE_NATIVE_ORIGIN_POLICY_SHA256: Final = (
    "21B7D997AD5ED13BEE006F6DB6416D6EFF4B498560EEDBA021F20672CE8834C5"
)
TRUSTED_SYNTHETIC_GATE_LAUNCH_ENVIRONMENT: Final = (
    "MRIE_PHASE3D_GATE_PLAN",
    "MRIE_PHASE3D_GATE_PLAN_SHA256",
    "MRIE_PHASE3D_GATE_CLAIM",
    "MRIE_PHASE3D_GATE_CLAIM_SHA256",
    "MRIE_PHASE3D_GATE_LAUNCH_SECRET",
)

PUBLIC_MODES: Final = ("REHEARSAL", "AUTHORIZED_REPRODUCTION")
REHEARSAL_SCENARIOS: Final = ("SUCCESS", "INJECT_FAILURE_AFTER_OUTPUT")
REPRODUCTION_ID_PATTERN: Final = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,46}[a-z0-9])?$")
SNAPSHOT_ID_PATTERN: Final = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,126}[a-z0-9])?$")
SHA256_PATTERN: Final = re.compile(r"^[0-9A-F]{64}$")
LOWER_HEX_256_PATTERN: Final = re.compile(r"^[0-9a-f]{64}$")
GIT_COMMIT_PATTERN: Final = re.compile(r"^[0-9a-f]{40}$")

MAX_JSON_EVIDENCE_BYTES: Final = 32_768
MAX_INVENTORY_PROJECTION_BYTES: Final = 8 * 1024 * 1024
MAX_WORKER_PLAN_BYTES: Final = 32_768
MAX_WORKER_RESULT_BYTES: Final = 32_768
MAX_WORKER_CLAIM_BYTES: Final = 32_768
MAX_TRUSTED_SYNTHETIC_GATE_PLAN_BYTES: Final = 32_768
MAX_TRUSTED_SYNTHETIC_GATE_CLAIM_BYTES: Final = 32_768
MAX_TRUSTED_SYNTHETIC_GATE_RESULT_BYTES: Final = 32_768
MAX_PUBLIC_PROVENANCE_BYTES: Final = 32_768
MAX_PUBLIC_PROVENANCE_ARGUMENT_CHARACTERS: Final = 24_576
MAX_RAW_ARGUMENT_CHARACTERS: Final = 27_000
MAX_STREAM_BYTES: Final = 16 * 1024 * 1024
MAX_STREAM_TAIL_BYTES: Final = 1_024
MAX_ARCHIVE_MEMBERS: Final = 20_000
MAX_ARCHIVE_BYTES: Final = 512 * 1024 * 1024
MAX_SOURCE_ARCHIVE_BYTES: Final = 64 * 1024 * 1024
MAX_NAMESPACE_ENTRIES: Final = 100_000
MAX_WHOLE_RUN_SECONDS: Final = 3_600
MAX_COMMAND_SECONDS: Final = 1_800
MAX_TRUSTED_SYNTHETIC_GATE_SECONDS: Final = 900
MAX_CLEANUP_GRACE_SECONDS: Final = 30
MAX_EVIDENCE_GRACE_SECONDS: Final = 10
MAX_TRUSTED_SYNTHETIC_GATE_OUTER_SECONDS: Final = (
    MAX_TRUSTED_SYNTHETIC_GATE_SECONDS + MAX_CLEANUP_GRACE_SECONDS + MAX_EVIDENCE_GRACE_SECONDS
)
MAX_CLEANUP_DEPTH: Final = 128
SYNTHETIC_RECORD_COUNT: Final = 92
LAUNCH_SECRET_BYTES: Final = 32
LAUNCH_SECRET_ENVIRONMENT: Final = "MRIE_PHASE3D_LAUNCH_SECRET"
PUBLIC_PROVENANCE_SECRET_ENVIRONMENT: Final = "MRIE_PHASE3D_PUBLIC_PROVENANCE_SECRET"
MAX_ACTIVE_PROCESSES: Final = 16
MAX_DETAILED_EVIDENCE_FINALS: Final = 128
MAX_RESERVED_WRAPPER_PENDING_FINALIZATIONS: Final = 1
MAX_GOVERNED_COMMANDS: Final = 46

PUBLIC_DEADLINE_CONTRACT: Final = {
    "coordinator_whole_run_seconds": MAX_WHOLE_RUN_SECONDS,
    "coordinator_finalization_grace_seconds": 300,
    "coordinator_launch_wait_seconds": 3_900,
    "single_launch_envelope_seconds": 4_200,
    "paired_launch_envelope_seconds": 8_100,
    "worker_command_seconds": MAX_COMMAND_SECONDS,
    "cleanup_grace_seconds": MAX_CLEANUP_GRACE_SECONDS,
    "terminal_evidence_grace_seconds": MAX_EVIDENCE_GRACE_SECONDS,
}
PARENT_POST_HANDOFF_CAPACITY_RESERVATION: Final = {
    "file_count": 32,
    "directory_count": 8,
    "total_bytes": 2 * 1024 * 1024,
}
PAIRED_FAILURE_ID_DOMAIN: Final = b"mrie.phase3d.trusted-synthetic-pair.v1\0"
UNOBSERVED_PATH_DISCLAIMER: Final = (
    "APPLICATION_DECLARED_PATHS_ONLY__OTHER_FILESYSTEM_PATHS_NOT_OBSERVED"
)

REDUCED_ASSURANCE_DISCLOSURE_ORDERED_KEYS: Final = (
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
TRUSTED_SYNTHETIC_GATE_PLAN_KEYS: Final = (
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
    *REDUCED_ASSURANCE_DISCLOSURE_ORDERED_KEYS,
)
TRUSTED_SYNTHETIC_GATE_CLAIM_KEYS: Final = (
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
    *REDUCED_ASSURANCE_DISCLOSURE_ORDERED_KEYS,
)
TRUSTED_SYNTHETIC_GATE_RESULT_KEYS: Final = (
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
    *REDUCED_ASSURANCE_DISCLOSURE_ORDERED_KEYS,
)
TRUSTED_SYNTHETIC_GATE_STAGE_PROBE_BINDING_KEYS: Final = (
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
TRUSTED_SYNTHETIC_GATE_PATH_IDENTITY_KEYS: Final = ("path", "device", "inode")
TRUSTED_SYNTHETIC_GATE_TREE_INVENTORY_KEYS: Final = (
    "file_count",
    "total_bytes",
    "sha256",
)
TRUSTED_SYNTHETIC_GATE_MODULE_INVENTORY_KEYS: Final = (
    "count",
    "ordered_values",
    "sha256",
)
TRUSTED_SYNTHETIC_GATE_MODULE_ROW_KEYS: Final = ("module", "path", "origin_kind")
TRUSTED_SYNTHETIC_GATE_BOOTSTRAP_IDENTITY_KEYS: Final = ("bytes", "sha256")
TRUSTED_SYNTHETIC_GATE_BYTECODE_CACHE_CONTRACT_KEYS: Final = (
    "path",
    "device",
    "inode",
    "initial_entry_count",
    "required_final_entry_count",
    "policy",
)
TRUSTED_SYNTHETIC_GATE_CLAIM_CONSUMPTION_CONTRACT_KEYS: Final = (
    "path",
    "schema_version",
    "status",
    "creation",
    "flush",
    "collision",
)
TRUSTED_SYNTHETIC_GATE_REFERENCE_KEYS: Final = ("path", "bytes", "sha256")
TRUSTED_SYNTHETIC_GATE_CLAIM_CONSUMPTION_KEYS: Final = (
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
TRUSTED_SYNTHETIC_GATE_STAGE_SUMMARY_KEYS: Final = (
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
    *REDUCED_ASSURANCE_DISCLOSURE_ORDERED_KEYS,
)
TRUSTED_SYNTHETIC_GATE_AGGREGATE_KEYS: Final = (
    "status",
    "final_decision",
    "ordered_stages",
    "same_command_sha256",
    "selector_inventory",
    *REDUCED_ASSURANCE_DISCLOSURE_ORDERED_KEYS,
)
TRUSTED_SYNTHETIC_GATE_IDENTITY_PROVENANCE: Final = {
    "powershell7_identity": "PROJECT_STANDARD_POWERSHELL7_IDENTITY",
    "gate_identity": "TRUSTED_SYNTHETIC_GATE_SCRIPT_IDENTITY",
    "doctor_identity": "TRUSTED_SYNTHETIC_GATE_DOCTOR_IDENTITY",
    "test_identity": "TRUSTED_SYNTHETIC_GATE_TEST_IDENTITY",
    "runtime_identity": "TRUSTED_SYNTHETIC_GATE_RUNTIME_IDENTITY",
    "dependency_identity": "TRUSTED_SYNTHETIC_GATE_DEPENDENCY_TREE_IDENTITY",
    "source_identity": "TRUSTED_SYNTHETIC_GATE_SOURCE_TREE_IDENTITY",
    "git_identity": "TRUSTED_SYNTHETIC_GATE_GIT_IDENTITY",
}
TRUSTED_SYNTHETIC_GATE_PROTECTED_ROOTS: Final = (
    "data",
    "private",
    "logs",
    "models",
    "reports",
)

SYNTHETIC_FIXTURE_RECIPE: Final = {
    "schema_version": "mrie.phase3d_synthetic_fixture_recipe.v1",
    "symbols": ["XLK", "XLF", "SPY"],
    "run_id": "c3b-synthetic-20260906",
    "snapshot_id": "snapshot-c3b-synthetic-20260906",
    "request_manifest_ids": [
        "request-c3b-synthetic-20260906-xlk",
        "request-c3b-synthetic-20260906-xlf",
        "request-c3b-synthetic-20260906-spy",
    ],
    "source_manifest_ids": [
        "source-c3b-synthetic-20260906-xlk-attempt-1-complete",
        "source-c3b-synthetic-20260906-xlf-attempt-1-complete",
        "source-c3b-synthetic-20260906-spy-attempt-1-complete",
    ],
    "quality_manifest_id": "quality-c3b-synthetic-20260906",
    "manifest_storage": "IDENTITY_SHA256_CREATE_ONCE",
    "session_dates": [
        "2026-08-24",
        "2026-08-25",
        "2026-08-26",
        "2026-08-27",
        "2026-08-28",
    ],
    "bar_timestamps_utc": [1787578200, 1787664600, 1787751000, 1787837400, 1787923800],
    "payload_identities": {
        "XLK": {
            "bytes": 598,
            "sha256": "427744D216E383D1B7A31A45A88CCD16960B80625A11149E57DE20142483AC77",
        },
        "XLF": {
            "bytes": 630,
            "sha256": "57B4B49DB2BA8AC129CB09DEEDDED07877125AF3FE2735024CCE65E41FFF60E9",
        },
        "SPY": {
            "bytes": 600,
            "sha256": "EB01ABE62898147A868B5FBA47A08101113E151D3024C6CA558268DE15DE42C9",
        },
    },
    "events": {
        "XLK": {"dividend": {"session_date": "2026-08-28", "amount": "0.25"}},
        "XLF": {"split": {"session_date": "2026-08-25", "ratio": "2:1"}},
        "SPY": {"capital_gain": {"session_date": "2026-08-24", "amount": "0.5"}},
    },
    "raw_record_count": 15,
    "normalized_record_count": SYNTHETIC_RECORD_COUNT,
    "quality_decision": {
        "final_state": "WARN",
        "rule_id": "availability.inferred",
        "rule_status": "WARN",
        "affected_count": 15,
        "disposition_counts": {
            "ACCEPT": 0,
            "ACCEPT_WITH_WARNING": 15,
            "QUARANTINE": 0,
            "REJECT": 0,
        },
    },
    "transport": "SYNTHETIC_DOCUMENT_ONLY__NO_PROVIDER_CLIENT__NO_REMOTE_URL",
}
SYNTHETIC_FIXTURE_RECIPE_BYTE_COUNT: Final = 1_604
SYNTHETIC_FIXTURE_RECIPE_SHA256: Final = (
    "C41078FCD634C717400C7390ABC1A94478AFC69672E0AB4161798F0186DDD45C"
)
SYNTHETIC_FIXTURE_FROZEN_MEMBERS: Final = (
    {
        "path": "data/raw/synthetic/manifests/quality/identity-sha256/BA/BA5ADBD1909D45CADA51579899FFED214436DBB26F196D1551EB06092F325DC7.json",
        "bytes": 935,
        "sha256": "26F76D274F63055D1C85E4BAF85EECE32FE7B2D7E43C55CAB8B1FC7384AFFDDF",
    },
    {
        "path": "data/raw/synthetic/manifests/request/identity-sha256/60/60640C6590FBAE34251ADB82C50BE3BA072D153A9B94DDE839ADE3BD83C9FE80.json",
        "bytes": 404,
        "sha256": "7799528876B627286B61B894F4DA30913002F4358EC47152B770CF725A149652",
    },
    {
        "path": "data/raw/synthetic/manifests/request/identity-sha256/61/61FA9CD1D741060E6E9AA8BF4C15DB926ADD557A8472C0151FD35EC32ABBA070.json",
        "bytes": 404,
        "sha256": "8D2A306547CBCAA7B7D56F3F1362552BB9AD485C37DFC1888B0DBFE967ECF2A8",
    },
    {
        "path": "data/raw/synthetic/manifests/request/identity-sha256/F5/F5F415DECEB1523269FE566767F4EB8FD5D62849BA741665ADF4427FE607CCFA.json",
        "bytes": 404,
        "sha256": "D34D4E1A36C51AFD1C8CE41D0B85C0B22FAD6853DB676593E3054A4758987428",
    },
    {
        "path": "data/raw/synthetic/manifests/snapshots/identity-sha256/9D/9D11B3E59F9F160B16B4AC7B109B64B1C0FE75622E6A1F381CF8FC718FC1974C.json",
        "bytes": 2154,
        "sha256": "B02D89D1F6C799565D56A5AD1B68542532C97F2CA1FC38251138209740FECF8A",
    },
    {
        "path": "data/raw/synthetic/manifests/sources/identity-sha256/20/203D4998D91E848445CED9AC30A16B2AA9EA930BA5D7A8B433BC26762C7B9E08.json",
        "bytes": 1000,
        "sha256": "66BEB1EEA0220DE75FA4AF47D8DE27129598CB965CA0AAE95ACD05E7003E997A",
    },
    {
        "path": "data/raw/synthetic/manifests/sources/identity-sha256/32/328544819704E9BD9411A47BC0CFFB6A53133475B3DC7EFE2FDC0F18A0FC4139.json",
        "bytes": 1000,
        "sha256": "21365320990082260DCB7D2563285684BD6ED0483D3D44C87386C76E0DFE2605",
    },
    {
        "path": "data/raw/synthetic/manifests/sources/identity-sha256/DD/DDE8ECE17B8B5BC4BAABB10051C09DD90755D68C09E98CF673D0FFE3DF42AB25.json",
        "bytes": 1000,
        "sha256": "E32200EA1C18DEF3878B2651AA3D071A4F28A44A7B8454D7D3C6DA68131C18F0",
    },
    {
        "path": "data/raw/synthetic/responses/sha256/42/427744D216E383D1B7A31A45A88CCD16960B80625A11149E57DE20142483AC77.json",
        "bytes": 598,
        "sha256": "427744D216E383D1B7A31A45A88CCD16960B80625A11149E57DE20142483AC77",
    },
    {
        "path": "data/raw/synthetic/responses/sha256/57/57B4B49DB2BA8AC129CB09DEEDDED07877125AF3FE2735024CCE65E41FFF60E9.json",
        "bytes": 630,
        "sha256": "57B4B49DB2BA8AC129CB09DEEDDED07877125AF3FE2735024CCE65E41FFF60E9",
    },
    {
        "path": "data/raw/synthetic/responses/sha256/EB/EB01ABE62898147A868B5FBA47A08101113E151D3024C6CA558268DE15DE42C9.json",
        "bytes": 600,
        "sha256": "EB01ABE62898147A868B5FBA47A08101113E151D3024C6CA558268DE15DE42C9",
    },
)
SYNTHETIC_FIXTURE_MEMBER_COUNT: Final = 11
SYNTHETIC_FIXTURE_DIRECTORY_COUNT: Final = 22
SYNTHETIC_FIXTURE_TOTAL_BYTES: Final = 9_129
SYNTHETIC_FIXTURE_MEMBERS_CANONICAL_BYTES: Final = 2_431
SYNTHETIC_FIXTURE_MEMBERS_SHA256: Final = (
    "3001A6E13DB29192359EEA1EBE2D949196075145B3C314766FC14DF85F1809A4"
)
SYNTHETIC_CONTROL_FROZEN_MEMBERS: Final = (
    {
        "path": "AGENTS.md",
        "bytes": 42,
        "sha256": "258F2B3A4109494AA355D93E40538D741332ACAA9C2DD5DD256DA5F29C2EF7F5",
    },
    {
        "path": "config/base.yaml",
        "bytes": 1_246,
        "sha256": "D2D8E7F8BC8171D216F904E6B57A53BE8F6E3BBEDE0343E37D3396BE7EE5ED92",
    },
    {
        "path": "docs/ARCHITECTURE_BLUEPRINT.md",
        "bytes": 43,
        "sha256": "25FC252AB09C3B729FABDCF2A6EBFB4042B5A35F03BDA71F575751FC125D434C",
    },
    {
        "path": "pyproject.toml",
        "bytes": 56,
        "sha256": "6AADEA82E6EF6DB3434E1FDF1A8B97BC54C4FDBCB0CB89E2421D6247B54DCF95",
    },
    {
        "path": "requirements.lock",
        "bytes": 47,
        "sha256": "E4C57B459F0C063C863990FF075658CC4D72F64520168DF5D6A2C0B0B9781251",
    },
)
SYNTHETIC_COMPLETE_FIXTURE_MEMBER_COUNT: Final = 16
SYNTHETIC_COMPLETE_FIXTURE_DIRECTORY_COUNT: Final = 29
SYNTHETIC_COMPLETE_FIXTURE_TOTAL_BYTES: Final = 10_563
SYNTHETIC_COMPLETE_FIXTURE_MEMBERS_CANONICAL_BYTES: Final = 3_014
SYNTHETIC_COMPLETE_FIXTURE_MEMBERS_SHA256: Final = (
    "ED6A95D22BA81DAC283EAD31E9F396166A2112CBA074075A9B081531E86721C4"
)
REDUCED_WORKER_MODULE_MEMBERS: Final = frozenset(
    {
        "mrie/__init__.py",
        "mrie/errors.py",
        "mrie/paths.py",
        "mrie/silver/__init__.py",
        "mrie/silver/manifests.py",
        "mrie/silver/normalize.py",
        "mrie/silver/publish.py",
        "mrie/silver/quality.py",
        "mrie/silver/reader.py",
        "mrie/sources/__init__.py",
        "mrie/sources/attempt_ledger.py",
        "mrie/sources/calendar.py",
        "mrie/sources/manifests.py",
        "mrie/sources/models.py",
        "mrie/sources/retry.py",
        "mrie/sources/storage.py",
        "mrie/sources/universe.py",
        "mrie/sources/verification.py",
        "mrie/sources/yahoo_chart.py",
    }
)
REDUCED_WORKER_SOURCE_TRANSFORMS: Final = {
    "mrie/silver/publish.py": {
        "bytes": 10_941,
        "sha256": "87AC0CD1F435B586919A15206EC896EB0926278D9ADE278E2A0EB73647FB637B",
        "transform": "REMOVE_SETTINGS_RUNTIME_IMPORT",
    },
    "mrie/sources/__init__.py": {
        "bytes": 741,
        "sha256": "E744D09A4C46CA4FF969F7B16984991561E1F85E2A15069052D741CE47D1B88E",
        "transform": "SYNTHETIC_SOURCE_PACKAGE_EXPORTS",
    },
    "mrie/sources/attempt_ledger.py": {
        "bytes": 61_597,
        "sha256": "7996A204A6D718DE570742ED7B84E4C84D15AF651E2A24CA04A0DF6A274CB619",
        "function": "endpoint_identity_for",
        "transform": "SYNTHETIC_ENDPOINT_IDENTITY",
    },
    "mrie/sources/calendar.py": {
        "bytes": 8_140,
        "sha256": "121A60BFFF343FF6A7F212F5DEF7F98D0A626662D184A9D2848855F86E71171E",
        "transform": "FROZEN_SYNTHETIC_CALENDAR",
    },
    "mrie/sources/manifests.py": {
        "bytes": 126_307,
        "sha256": "3196CB0D526C60605CE90BD1E1A4BEDE0E326849F17E2B2CE83091B1DF1558A9",
        "transform": "SYNTHETIC_MANIFEST_TYPES",
    },
}
REMOTE_URL_SEPARATOR: Final = b"://"
REDUCED_WORKER_NETWORK_IMPORT_PREFIXES: Final = (
    "aiohttp",
    "curl_cffi",
    "ftplib",
    "http",
    "httpx",
    "imaplib",
    "nntplib",
    "poplib",
    "requests",
    "smtplib",
    "socket",
    "telnetlib",
    "urllib",
    "urllib3",
    "webbrowser",
    "xmlrpc.client",
    "yfinance",
)
REDUCED_WORKER_NETWORK_CAPABLE_MODULES_EXCLUDED: Final = (
    "mrie/sources/acquisition.py",
    "mrie/sources/adapter.py",
    "mrie/sources/incremental_acquisition.py",
    "mrie/sources/incremental_run.py",
    "mrie/sources/mapping.py",
    "mrie/sources/security.py",
    "mrie/sources/yfinance_live.py",
)
REDUCED_DEPENDENCY_TOP_LEVEL_ALLOWLIST: Final = (
    "annotated_types",
    "dotenv",
    "numpy",
    "pyarrow",
    "pydantic",
    "pydantic_core",
    "pydantic_settings",
    "typing_extensions",
    "typing_inspection",
    "yaml",
)
REDUCED_DEPENDENCY_PROVIDER_DENYLIST: Final = (
    "aiohttp",
    "curl_cffi",
    "httpx",
    "requests",
    "urllib3",
    "yfinance",
)
REDUCED_BUILD_PYPROJECT: Final = b"""[build-system]
requires = ["setuptools"]
build-backend = "setuptools.build_meta"

[project]
name = "mrie"
version = "0.0.0"
requires-python = ">=3.12"

[tool.setuptools]
package-dir = {"" = "src"}

[tool.setuptools.packages.find]
where = ["src"]
include = ["mrie", "mrie.*"]
"""
CHILD_OUTPUT_RESERVATIONS: Final = {
    "git-archive-000": {
        "file_count": 1,
        "directory_count": 0,
        "total_bytes": MAX_SOURCE_ARCHIVE_BYTES,
    },
    "wheel-build-001": {
        "file_count": 64,
        "directory_count": 32,
        "total_bytes": 64 * 1024 * 1024,
    },
}

REDUCED_ASSURANCE_DISCLOSURES: Final = (
    ("assurance_profile", TRUSTED_SYNTHETIC_ASSURANCE_PROFILE),
    ("identity_assurance", "NOT_SEALED__DRIFT_DETECTION_ONLY"),
    ("same_account_concurrent_mutation_assumption", "ABSENT_DURING_GOVERNED_RUN"),
    ("same_account_concurrent_mutation_protection", False),
    ("filesystem_containment", "NOT_PROVIDED"),
    ("filesystem_access_evidence", "INCOMPLETE__APPLICATION_DECLARED_ONLY"),
    ("atomic_filesystem_capacity_enforcement", False),
    ("outside_root_filesystem_effects", "NOT_VERIFIED"),
    ("network_egress_protection", False),
    ("native_egress", "NOT_VERIFIED"),
    ("clean_environment_proof", False),
    ("hermeticity", False),
    ("accepted_data_access", "PROHIBITED"),
)
REDUCED_ASSURANCE_DISCLOSURE_KEYS: Final = frozenset(REDUCED_ASSURANCE_DISCLOSURE_ORDERED_KEYS)

APPLICATION_CAPACITY_BUDGETS: Final = {
    "maximum_file_count": MAX_ARCHIVE_MEMBERS,
    "maximum_directory_count": MAX_ARCHIVE_MEMBERS,
    "maximum_total_bytes": MAX_ARCHIVE_BYTES,
    "maximum_archive_members": MAX_ARCHIVE_MEMBERS,
    "maximum_archive_bytes": MAX_ARCHIVE_BYTES,
    "maximum_namespace_entries": MAX_NAMESPACE_ENTRIES,
    "maximum_inventory_projection_bytes": MAX_INVENTORY_PROJECTION_BYTES,
    "maximum_json_evidence_bytes": MAX_JSON_EVIDENCE_BYTES,
    "maximum_worker_plan_bytes": MAX_WORKER_PLAN_BYTES,
    "maximum_worker_claim_bytes": MAX_WORKER_CLAIM_BYTES,
    "maximum_worker_result_bytes": MAX_WORKER_RESULT_BYTES,
    "maximum_stream_bytes_per_channel": MAX_STREAM_BYTES,
    "maximum_cleanup_depth": MAX_CLEANUP_DEPTH,
}

PROTECTED_PROJECT_RELATIVE_ROOTS: Final = (
    PurePosixPath("data"),
    PurePosixPath("private"),
    PurePosixPath("logs"),
    PurePosixPath("models"),
    PurePosixPath("reports"),
)
SETUPTOOLS_WHEEL_BOOTSTRAP: Final = r"""
import builtins
import hashlib
import importlib.util
import json
import marshal
import os
import sys

(
    dependency_site,
    wheelhouse,
    inventory_path,
    bootstrap_bytes_text,
    bootstrap_sha256,
) = sys.argv[1:6]
sys.path.insert(0, dependency_site)
blocked = [False]
import_event_count = [0]
blocked_prefixes = (
    "os.exec",
    "os.fork",
    "os.posix_spawn",
    "os.spawn",
    "os.startfile",
    "os.system",
    "socket.",
    "subprocess.Popen",
)
provider_roots = {"aiohttp", "curl_cffi", "httpx", "requests", "urllib3", "yfinance"}
dependency_root = os.path.normcase(os.path.abspath(dependency_site))
project_source_root = os.path.normcase(os.path.abspath(os.getcwd()))
runtime_root = os.path.normcase(os.path.abspath(sys.base_prefix))
ledger = {}
audit_names = set()
non_file_modules = set()
executed_code = {}
native_loads = {}
native_runtime_suffixes = {".dll", ".exe", ".pyd"}


def within(path, root):
    normalized = os.path.normcase(os.path.abspath(path))
    return normalized == root or normalized.startswith(root + os.sep)


def classify_origin(absolute):
    if within(absolute, dependency_root):
        return "DEPENDENCY_SITE"
    if within(absolute, project_source_root):
        return "TRANSFORMED_PROJECT_SOURCE"
    if within(absolute, runtime_root):
        relative = os.path.relpath(absolute, runtime_root)
        parts = relative.replace("/", os.sep).split(os.sep)
        folded = [part.casefold() for part in parts]
        suffix = os.path.splitext(absolute)[1].lower()
        if "site-packages" in folded:
            raise RuntimeError("wheel-build host origin entered site-packages")
        allowed_stdlib = folded[0] == "lib"
        allowed_native = (
            folded[0] == "dlls" and suffix in {".dll", ".pyd"}
        ) or (
            len(folded) == 1 and suffix in native_runtime_suffixes
        )
        if not allowed_stdlib and not allowed_native:
            raise RuntimeError("wheel-build host origin is outside stdlib/DLL runtime closure")
        return "TRUSTED_HOST_RUNTIME"
    raise RuntimeError("wheel-build import origin escaped every declared boundary")


def file_identity(path, category):
    absolute = os.path.abspath(path)
    if classify_origin(absolute) != category:
        raise RuntimeError("wheel-build related origin changed category")
    with open(absolute, "rb") as handle:
        payload = handle.read(16 * 1024 * 1024 + 1)
    if not payload or len(payload) > 16 * 1024 * 1024:
        raise RuntimeError("wheel-build related origin is empty or oversized")
    return {
        "bytes": len(payload),
        "origin": absolute,
        "sha256": hashlib.sha256(payload).hexdigest().upper(),
    }


def runtime_subclassification(absolute, category):
    if category != "TRUSTED_HOST_RUNTIME":
        return None
    relative = os.path.relpath(absolute, runtime_root)
    first = relative.replace("/", os.sep).split(os.sep)[0].casefold()
    return "CPYTHON_STDLIB" if first == "lib" else "CPYTHON_DLL_OR_NATIVE_RUNTIME"


def record_executed_code(code):
    if not hasattr(code, "co_code") or not isinstance(code.co_filename, str):
        raise RuntimeError("wheel-build exec audit event is invalid")
    payload = marshal.dumps(code)
    if not payload or len(payload) > 16 * 1024 * 1024:
        raise RuntimeError("wheel-build executed code is empty or oversized")
    filename = code.co_filename
    if filename.startswith("<"):
        if filename not in {"<stdin>", "<string>"}:
            raise RuntimeError("wheel-build exec used an unknown non-file origin")
        category = "DYNAMIC_NONFILE_CODE"
        absolute = filename
        runtime_kind = None
        origin_identity = None
        cached_origin = None
        source_origin = None
        provenance_kind = "FINITE_NONFILE_MARSHALLED_CODE"
    else:
        absolute = os.path.abspath(filename)
        category = classify_origin(absolute)
        runtime_kind = runtime_subclassification(absolute, category)
        if not os.path.isfile(absolute):
            raise RuntimeError("wheel-build executed code has no readable source origin")
        origin_identity = file_identity(absolute, category)
        cached_origin = None
        source_origin = None
        suffix = os.path.splitext(absolute)[1].lower()
        if suffix == ".py":
            try:
                cached_path = importlib.util.cache_from_source(absolute)
            except (NotImplementedError, ValueError):
                cached_path = None
            if isinstance(cached_path, str) and os.path.isfile(cached_path):
                cached_origin = file_identity(cached_path, category)
        elif suffix == ".pyc":
            try:
                source_path = importlib.util.source_from_cache(absolute)
            except (NotImplementedError, ValueError):
                source_path = None
            if isinstance(source_path, str) and os.path.isfile(source_path):
                source_origin = file_identity(source_path, category)
        provenance_kind = "FILE_ORIGIN_BYTES_PLUS_MARSHALLED_CODE"
    digest = hashlib.sha256(payload).hexdigest().upper()
    key = absolute + "\0" + digest
    executed_code[key] = {
        "bytes": len(payload),
        "category": category,
        "code_name": code.co_name,
        "filename": absolute,
        "origin_identity": origin_identity,
        "cached_origin": cached_origin,
        "source_origin": source_origin,
        "provenance_kind": provenance_kind,
        "runtime_subclassification": runtime_kind,
        "sha256": digest,
    }


def record_native_load(value):
    if value is None:
        native_loads["CURRENT_PROCESS_IMAGE"] = {
            "category": "TRUSTED_HOST_RUNTIME_ASSUMPTION",
            "identity": None,
            "load_argument": None,
            "resolution": "CURRENT_PROCESS_IMAGE",
        }
        return
    if not isinstance(value, str) or not value or "\0" in value:
        raise RuntimeError("wheel-build native-load audit event is invalid")
    if not os.path.isabs(value):
        key = "NAME_ONLY\0" + value
        native_loads[key] = {
            "category": "TRUSTED_HOST_RUNTIME_ASSUMPTION",
            "identity": None,
            "load_argument": value,
            "resolution": "WINDOWS_LOADER_NAME_ONLY__FILE_IDENTITY_NOT_OBSERVED",
        }
        return
    absolute = os.path.abspath(value)
    category = classify_origin(absolute)
    identity = file_identity(absolute, category)
    native_loads["FILE\0" + absolute] = {
        "category": category,
        "identity": identity,
        "load_argument": absolute,
        "resolution": "ABSOLUTE_FILE_IDENTITY",
    }


def record_origin(module_name, origin, module=None):
    root_name = module_name.partition(".")[0]
    if root_name in provider_roots:
        raise RuntimeError("provider module imported during offline build")
    if origin in {"built-in", "frozen"}:
        non_file_modules.add((module_name, origin))
        return
    if origin is None:
        if module is None:
            return
        spec = getattr(module, "__spec__", None) if module is not None else None
        if module_name == "__main__" and spec is None:
            non_file_modules.add((module_name, "coordinator-bootstrap"))
            return
        if getattr(spec, "submodule_search_locations", None) is not None:
            raise RuntimeError("wheel-build namespace package lacks a bound member closure")
        raise RuntimeError("wheel-build loaded module has no exact origin")
    if not isinstance(origin, str) or origin.startswith("<"):
        if (
            module_name == "__main__"
            and isinstance(origin, str)
            and origin in {"<stdin>", "<string>"}
        ):
            non_file_modules.add((module_name, "coordinator-bootstrap"))
            return
        raise RuntimeError("wheel-build module has an unknown non-file origin")
    absolute = os.path.abspath(origin)
    category = classify_origin(absolute)
    origin_identity = file_identity(absolute, category)
    item = origin_identity | {
        "category": category,
        "module": module_name,
        "origin_kind": os.path.splitext(absolute)[1].lower() or "NO_SUFFIX",
        "runtime_subclassification": runtime_subclassification(absolute, category),
        "cached_origin": None,
        "loader_type": None,
        "loaded_code_bytes": None,
        "loaded_code_sha256": None,
    }
    if module is not None:
        loader = getattr(module, "__loader__", None)
        item["loader_type"] = (
            type(loader).__module__ + "." + type(loader).__qualname__
            if loader is not None
            else "ABSENT"
        )
        cached = getattr(module, "__cached__", None)
        if isinstance(cached, str) and os.path.isfile(cached):
            item["cached_origin"] = file_identity(cached, category)
        get_code = getattr(loader, "get_code", None)
        code = get_code(module_name) if callable(get_code) else None
        if code is not None:
            loaded_code = marshal.dumps(code)
            if not loaded_code or len(loaded_code) > 16 * 1024 * 1024:
                raise RuntimeError("wheel-build loaded code is empty or oversized")
            item["loaded_code_bytes"] = len(loaded_code)
            item["loaded_code_sha256"] = hashlib.sha256(loaded_code).hexdigest().upper()
        elif item["origin_kind"] in {".py", ".pyc"}:
            raise RuntimeError("wheel-build Python origin lacks exact loaded-code identity")
    prior = ledger.get(module_name)
    if prior is not None:
        for key in ("bytes", "category", "module", "origin", "origin_kind", "sha256"):
            if prior[key] != item[key]:
                raise RuntimeError("wheel-build module origin changed during execution")
        if module is None:
            return
    ledger[module_name] = item


def snapshot_modules():
    if len(sys.modules) > 4096:
        raise RuntimeError("wheel-build module ledger exceeded its bound")
    for module_name, module in tuple(sys.modules.items()):
        if not isinstance(module_name, str):
            raise RuntimeError("wheel-build module name is invalid")
        if module_name.partition(".")[0] in provider_roots:
            raise RuntimeError("provider module imported during offline build")
        origin = getattr(module, "__file__", None)
        if origin is None:
            spec = getattr(module, "__spec__", None)
            origin = getattr(spec, "origin", None)
        record_origin(module_name, origin, module)


def deny_network_or_process(event, arguments):
    if event.startswith(blocked_prefixes):
        blocked[0] = True
        raise RuntimeError("offline build operation blocked")
    if event == "import":
        import_event_count[0] += 1
        module_name = arguments[0] if arguments else None
        origin = arguments[1] if len(arguments) > 1 else None
        if (
            not isinstance(module_name, str)
            or not module_name
            or len(module_name) > 1024
            or import_event_count[0] > 65536
        ):
            raise RuntimeError("wheel-build import audit event is invalid")
        audit_names.add(module_name)
        if len(audit_names) > 4096:
            raise RuntimeError("wheel-build import-name ledger exceeded its bound")
        record_origin(module_name, origin)
    elif event == "exec":
        code = arguments[0] if arguments else None
        record_executed_code(code)
    elif event == "ctypes.dlopen":
        record_native_load(arguments[0] if arguments else None)


sys.addaudithook(deny_network_or_process)
original_import = builtins.__import__


def tracked_import(name, globals=None, locals=None, fromlist=(), level=0):
    result = original_import(name, globals, locals, fromlist, level)
    snapshot_modules()
    return result


builtins.__import__ = tracked_import
snapshot_modules()
from setuptools import build_meta

wheel_name = build_meta.build_wheel(wheelhouse)
snapshot_modules()
builtins.__import__ = original_import
if blocked[0]:
    raise SystemExit(25)
members = [ledger[name] for name in sorted(ledger)]
audit_import_names = sorted(audit_names)
non_file_module_rows = [
    {"module": module, "origin": origin}
    for module, origin in sorted(non_file_modules)
]
resolved_module_names = set(ledger) | {
    item["module"] for item in non_file_module_rows
}
unresolved_audit_import_names = [
    name for name in audit_import_names if name not in resolved_module_names
]
executed_members = [executed_code[name] for name in sorted(executed_code)]
native_load_members = [
    {"ledger_key": name, **native_loads[name]}
    for name in sorted(native_loads)
]
if any(
    item["origin_kind"] in {".py", ".pyc"}
    and (
        item["loaded_code_bytes"] is None
        or item["loaded_code_sha256"] is None
        or item["loader_type"] is None
    )
    for item in members
):
    raise SystemExit(29)
total = sum(item["bytes"] for item in members)
cached_total = sum(
    item["cached_origin"]["bytes"]
    for item in members
    if item["cached_origin"] is not None
)
loaded_code_total = sum(item["loaded_code_bytes"] or 0 for item in members)
executed_code_total = sum(item["bytes"] for item in executed_members)
if (
    total > 64 * 1024 * 1024
    or cached_total > 64 * 1024 * 1024
    or loaded_code_total > 64 * 1024 * 1024
    or executed_code_total > 64 * 1024 * 1024
    or len(executed_members) > 4096
    or len(native_load_members) > 4096
    or len(members) > 4096
    or len(audit_import_names) > 4096
    or len(non_file_module_rows) > 4096
):
    raise SystemExit(28)
category_counts = {
    category: sum(item["category"] == category for item in members)
    for category in (
        "DEPENDENCY_SITE",
        "TRANSFORMED_PROJECT_SOURCE",
        "TRUSTED_HOST_RUNTIME",
    )
}
inventory = {
    "audit_import_event_count": import_event_count[0],
    "audit_import_name_count": len(audit_import_names),
    "audit_import_names": audit_import_names,
    "audit_import_names_sha256": hashlib.sha256(
        json.dumps(
            audit_import_names,
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        ).encode()
    ).hexdigest().upper(),
    "bootstrap_identity": {
        "bytes": int(bootstrap_bytes_text),
        "origin": "<coordinator--c-bootstrap>",
        "sha256": bootstrap_sha256,
    },
    "category_counts": category_counts,
    "dependency_site_general_worker_sys_path": False,
    "executed_code_member_count": len(executed_members),
    "executed_code_members": executed_members,
    "executed_code_total_bytes": executed_code_total,
    "loaded_member_count": len(members),
    "loaded_members": members,
    "loaded_code_total_bytes": loaded_code_total,
    "cached_origin_total_bytes": cached_total,
    "loaded_total_bytes": total,
    "network_audit_blocked": blocked[0],
    "native_load_member_count": len(native_load_members),
    "native_load_members": native_load_members,
    "non_file_module_count": len(non_file_modules),
    "non_file_modules": non_file_module_rows,
    "provider_module_count": 0,
    "schema_version": "mrie.phase3d_setuptools_build_import_inventory.v6",
    "status": "BOUNDED_EVENT_LOADER_EXEC_LEDGER__NATIVE_TRANSITIVE_LOADS_TRUSTED",
    "transient_import_capture": (
        "AUDIT_IMPORT_EXEC_AND_CTYPES_DLOPEN_PLUS_LOADER_CODE_AND_MODULE_SNAPSHOTS"
    ),
    "unresolved_audit_import_names": unresolved_audit_import_names,
}
encoded = json.dumps(inventory, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode()
if len(encoded) > 8 * 1024 * 1024:
    raise SystemExit(30)
with open(inventory_path, "xb") as handle:
    handle.write(encoded)
    handle.flush()
    os.fsync(handle.fileno())
print(wheel_name)
"""
WORKER_STDLIB_BOOTSTRAP: Final = r"""
import ctypes
import hashlib
import msvcrt
import os
import stat
import sys
from ctypes import wintypes

EXPECTED_ROOT = r"C:\Projects\Market Rotation Intelligence Engine"
EXPECTED_SCRIPT = os.path.join(EXPECTED_ROOT, "scripts", "phase3_silver_reproduction.py")
MAXIMUM = 2 * 1024 * 1024
INVALID_HANDLE = ctypes.c_void_p(-1).value


class FileInformation(ctypes.Structure):
    _fields_ = [
        ("attributes", wintypes.DWORD),
        ("creation_time", wintypes.FILETIME),
        ("access_time", wintypes.FILETIME),
        ("write_time", wintypes.FILETIME),
        ("volume", wintypes.DWORD),
        ("size_high", wintypes.DWORD),
        ("size_low", wintypes.DWORD),
        ("links", wintypes.DWORD),
        ("index_high", wintypes.DWORD),
        ("index_low", wintypes.DWORD),
    ]


kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
kernel32.CreateFileW.argtypes = [
    wintypes.LPCWSTR,
    wintypes.DWORD,
    wintypes.DWORD,
    wintypes.LPVOID,
    wintypes.DWORD,
    wintypes.DWORD,
    wintypes.HANDLE,
]
kernel32.CreateFileW.restype = wintypes.HANDLE
kernel32.GetFileInformationByHandle.argtypes = [
    wintypes.HANDLE,
    ctypes.POINTER(FileInformation),
]
kernel32.GetFileInformationByHandle.restype = wintypes.BOOL
kernel32.GetFinalPathNameByHandleW.argtypes = [
    wintypes.HANDLE,
    wintypes.LPWSTR,
    wintypes.DWORD,
    wintypes.DWORD,
]
kernel32.GetFinalPathNameByHandleW.restype = wintypes.DWORD
kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
kernel32.CloseHandle.restype = wintypes.BOOL
release_failed = [False]


def close_handle(handle):
    if handle not in {None, 0, INVALID_HANDLE}:
        if not kernel32.CloseHandle(wintypes.HANDLE(handle)):
            release_failed[0] = True


def final_path(handle):
    required = kernel32.GetFinalPathNameByHandleW(wintypes.HANDLE(handle), None, 0, 0)
    if required < 1 or required > 32768:
        return None
    buffer = ctypes.create_unicode_buffer(required + 1)
    received = kernel32.GetFinalPathNameByHandleW(
        wintypes.HANDLE(handle), buffer, len(buffer), 0
    )
    if received < 1 or received >= len(buffer):
        return None
    value = buffer.value
    if value.startswith("\\\\?\\UNC\\"):
        value = "\\\\" + value[8:]
    elif value.startswith("\\\\?\\"):
        value = value[4:]
    return os.path.abspath(value)


def open_exact(path, directory):
    flags = 0x00200000 | (0x02000000 if directory else 0x08000000)
    access = (0x00100000 | 0x00000080) if directory else 0x80000000
    raw = kernel32.CreateFileW(path, access, 0x00000001, None, 3, flags, None)
    value = getattr(raw, "value", raw)
    if value in {None, 0, INVALID_HANDLE}:
        return None
    handle = int(value)
    information = FileInformation()
    if not kernel32.GetFileInformationByHandle(
        wintypes.HANDLE(handle), ctypes.byref(information)
    ):
        close_handle(handle)
        return None
    expected_directory = bool(information.attributes & 0x00000010)
    if (
        bool(information.attributes & 0x00000400)
        or expected_directory != directory
        or os.path.normcase(final_path(handle) or "") != os.path.normcase(os.path.abspath(path))
    ):
        close_handle(handle)
        return None
    return handle, information


def verified_code():
    retained = []
    file_handle = None
    try:
        root, script, expected_sha, claim_path, claim_sha, plan_path, plan_sha = sys.argv[1:8]
        root = os.path.abspath(root)
        script = os.path.abspath(script)
        if os.path.normcase(root) != os.path.normcase(EXPECTED_ROOT):
            return None
        if os.path.normcase(script) != os.path.normcase(EXPECTED_SCRIPT):
            return None
        reparse = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
        for directory in (root, os.path.join(root, "scripts")):
            details = os.lstat(directory)
            if (
                not stat.S_ISDIR(details.st_mode)
                or getattr(details, "st_file_attributes", 0) & reparse
            ):
                return None
            opened = open_exact(directory, True)
            if opened is None:
                return None
            retained.append(opened[0])
        before = os.lstat(script)
        if (
            not stat.S_ISREG(before.st_mode)
            or before.st_nlink != 1
            or getattr(before, "st_file_attributes", 0) & reparse
            or not 0 <= before.st_size <= MAXIMUM
        ):
            return None
        exact_file = open_exact(script, False)
        if exact_file is None:
            return None
        file_handle, file_information = exact_file
        if file_information.links != 1:
            return None
        handle_size = (file_information.size_high << 32) | file_information.size_low
        if handle_size != before.st_size:
            return None
        descriptor = msvcrt.open_osfhandle(
            file_handle,
            os.O_RDONLY | getattr(os, "O_BINARY", 0),
        )
        file_handle = None
        with os.fdopen(descriptor, "rb", closefd=True) as stream:
            opened = os.fstat(stream.fileno())
            chunks = []
            total = 0
            while True:
                block = stream.read(min(65536, MAXIMUM + 1 - total))
                if not block:
                    break
                chunks.append(block)
                total += len(block)
                if total > MAXIMUM:
                    return None
            final_open = os.fstat(stream.fileno())
        after = os.lstat(script)
        identity = lambda value: (value.st_dev, value.st_ino, value.st_size, value.st_mtime_ns)
        if identity(before) != identity(opened) or identity(before) != identity(final_open):
            return None
        if identity(before) != identity(after) or after.st_nlink != 1:
            return None
        payload = b"".join(chunks)
        if len(payload) != after.st_size or hashlib.sha256(payload).hexdigest().upper() != expected_sha:
            return None
        sys.argv = [
            script,
            "--worker-claim",
            claim_path,
            "--worker-claim-sha256",
            claim_sha,
            "--worker-plan",
            plan_path,
            "--worker-plan-sha256",
            plan_sha,
        ]
        return compile(payload, script, "exec", dont_inherit=True)
    except Exception:
        return None
    finally:
        close_handle(file_handle)
        for retained_handle in reversed(retained):
            close_handle(retained_handle)
        if release_failed[0]:
            return None


verified = verified_code()
if verified is None:
    raise SystemExit(24)
exec(verified, {"__name__": "__main__", "__file__": EXPECTED_SCRIPT, "__builtins__": __builtins__})
"""

WINDOWS_RESERVED_COMPONENTS: Final = frozenset(
    {"CON", "PRN", "AUX", "NUL"}
    | {f"COM{index}" for index in range(1, 10)}
    | {f"LPT{index}" for index in range(1, 10)}
)

ROW_VOLATILE_FIELDS: Final = ("created_at", "processing_time", "run_id")
MANIFEST_VOLATILE_FIELDS: Final = (
    "code_identity",
    "configuration_fingerprint",
    "created_at",
    "quality_manifest_id",
    "run_id",
)
PARTITION_VOLATILE_FIELDS: Final = ("byte_count", "path", "sha256")
QUALITY_VOLATILE_FIELDS: Final = ("evaluated_at", "quality_manifest_id", "run_id")
RUN_VOLATILE_FIELDS: Final = (
    "completed_at",
    "code_identity",
    "configuration_fingerprint",
    "created_at",
    "run_id",
    "started_at",
)

AUTHORIZED_PREPARATION_PATHS: Final = frozenset(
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


class ReproductionError(RuntimeError):
    """A bounded, classification-safe reproduction refusal."""

    def __init__(self, code: str, message: str, *, stage: str, cleanup_safe: bool = True) -> None:
        super().__init__(message)
        self.code = code
        self.stage = stage
        self.cleanup_safe = cleanup_safe


@dataclass(frozen=True, slots=True)
class DirectoryIdentity:
    device: int
    inode: int


@dataclass(frozen=True, slots=True)
class RetainedDirectoryLease:
    handle: int
    identity: DirectoryIdentity
    volume_serial: int
    file_index: int
    deletable: bool
    owned: bool


_DIRECTORY_LEASES: dict[str, RetainedDirectoryLease] = {}
_DIRECTORY_LEASE_GUARD = threading.RLock()
_PENDING_DIRECTORY_CREATIONS: dict[
    str, tuple[Path, DirectoryIdentity, Path, DirectoryIdentity]
] = {}
_AUXILIARY_DIRECTORY_HANDLES: list[int] = []
_ORIGINAL_OS_MKDIR = os.mkdir


@dataclass(frozen=True, slots=True)
class CapturedPythonModule:
    source_path: Path
    payload: bytes
    is_package: bool


@dataclass(frozen=True, slots=True)
class RunLayout:
    run_root: Path
    fixtures: Path
    evidence: Path
    artifacts: Path
    scratch: Path
    output: Path
    terminal: Path
    run_root_identity: DirectoryIdentity
    evidence_identity: DirectoryIdentity
    artifacts_identity: DirectoryIdentity
    scratch_identity: DirectoryIdentity
    output_identity: DirectoryIdentity


@dataclass(slots=True)
class OwnedDirectoryOwnership:
    path: Path | None = None
    identity: DirectoryIdentity | None = None


@dataclass(slots=True)
class LayoutOwnership:
    layout: RunLayout | None = None
    executor_owned: bool = False


@dataclass(slots=True)
class EvidenceTransaction:
    """Create-once transaction chain and exact persistent-object reservation."""

    root: Path
    layout: RunLayout
    reproduction_id: str
    scenario: str
    reserved_objects: tuple[Mapping[str, object], ...]
    reservation_sha256: str
    transitions: list[dict[str, object]] = field(default_factory=list)
    persistent_snapshots: dict[str, dict[str, object]] = field(default_factory=dict)
    validated_output_inventory: dict[str, object] | None = None
    validated_output_capacity: dict[str, object] | None = None
    validated_accepted_snapshot_id: str | None = None
    validated_accepted_inventory: dict[str, object] | None = None
    validated_accepted_capacity: dict[str, object] | None = None


@dataclass(slots=True)
class CommittedOutcomeOwnership:
    value: tuple[dict[str, object], int] | None = None


@dataclass(slots=True)
class ApplicationCapacityLedger:
    """Run-scoped conservative reservations made before governed mutations."""

    authorized_root: Path
    run_root: Path
    baseline_file_count: int = 0
    baseline_directory_count: int = 0
    baseline_total_bytes: int = 0
    file_count: int = 0
    directory_count: int = 0
    total_bytes: int = 0
    reserved_files: dict[str, int] = field(default_factory=dict)
    reserved_directories: set[str] = field(default_factory=set)
    handoff_sealed: bool = False
    post_handoff_file_count_remaining: int = 0
    post_handoff_directory_count_remaining: int = 0
    post_handoff_total_bytes_remaining: int = 0
    child_namespace_reservations: dict[str, dict[str, int]] = field(default_factory=dict)
    validated_child_files: dict[str, dict[str, object]] = field(default_factory=dict)

    def evidence(self) -> dict[str, object]:
        reserved_files = [
            {
                "path": Path(path).relative_to(self.authorized_root).as_posix(),
                "bytes": size,
            }
            for path, size in sorted(self.reserved_files.items())
        ]
        reserved_directories = [
            Path(path).relative_to(self.authorized_root).as_posix()
            for path in sorted(self.reserved_directories)
        ]
        return {
            "reservation_scope": self.run_root.as_posix(),
            "file_count": self.file_count,
            "directory_count": self.directory_count,
            "total_bytes": self.total_bytes,
            "reserved_files": reserved_files,
            "reserved_directories": reserved_directories,
            "reserved_path_base": self.authorized_root.as_posix(),
            "reservation_semantics": "CUMULATIVE_CONSERVATIVE_PRE_WRITE",
            "parent_handoff_sealed": self.handoff_sealed,
            "parent_post_handoff_capacity_remaining": {
                "file_count": self.post_handoff_file_count_remaining,
                "directory_count": self.post_handoff_directory_count_remaining,
                "total_bytes": self.post_handoff_total_bytes_remaining,
            },
            "child_namespace_reservations": dict(self.child_namespace_reservations),
            "atomic_filesystem_capacity_enforcement": False,
        }


@dataclass(slots=True)
class CapacityReservationOwnership:
    """Record whether one exact in-memory capacity transition committed."""

    committed: bool = False


_APPLICATION_CAPACITY_LEDGER: ApplicationCapacityLedger | None = None


@dataclass(frozen=True, slots=True)
class ReproductionPlan:
    mode: str
    scenario: str
    reproduction_id: str
    root: Path
    layout: RunLayout
    started_at: datetime
    enforce_governance: bool
    monotonic_deadline: float
    assurance_profile: str = TRUSTED_SYNTHETIC_ASSURANCE_PROFILE
    git: Mapping[str, object] | None = None
    static_identities: Mapping[str, object] | None = None
    git_boundary: GitBoundary | None = None
    layout_ownership: LayoutOwnership | None = None
    outcome_ownership: CommittedOutcomeOwnership | None = None
    public_provenance: Mapping[str, object] | None = None
    preflight_command_refs: tuple[Mapping[str, object], ...] = ()
    transaction: EvidenceTransaction | None = None


@dataclass(frozen=True, slots=True)
class StreamCapture:
    total_bytes: int
    sha256: str
    tail_base64: str
    tail_bytes: int
    exceeded_limit: bool
    complete_payload: bytes | None

    def evidence(self) -> dict[str, object]:
        return {
            "total_bytes": self.total_bytes,
            "sha256": self.sha256,
            "tail_base64": self.tail_base64,
            "tail_bytes": self.tail_bytes,
            "exceeded_limit": self.exceeded_limit,
        }


@dataclass(frozen=True, slots=True)
class CommandResult:
    exit_code: int | None
    classification: str
    stdout: StreamCapture
    stderr: StreamCapture
    process_tree_empty: bool
    active_processes_after: int
    termination_reason: str | None
    capture_status: str
    process_tree_status: str
    job_membership_confirmed: bool
    job_limits_confirmed: bool
    inherited_handle_policy_confirmed: bool
    started_at_utc: str | None = None
    completed_at_utc: str | None = None
    elapsed_monotonic_milliseconds: int | None = None
    stage_budget_milliseconds: int | None = None
    cancellation_grace_milliseconds: int = MAX_CLEANUP_GRACE_SECONDS * 1_000
    terminal_evidence_grace_milliseconds: int = MAX_EVIDENCE_GRACE_SECONDS * 1_000
    invocation_identity: Mapping[str, object] = field(default_factory=dict)
    job_evidence: Mapping[str, object] = field(default_factory=dict)

    def evidence(self) -> dict[str, object]:
        return {
            "exit_code": self.exit_code,
            "classification": self.classification,
            "stdout": self.stdout.evidence(),
            "stderr": self.stderr.evidence(),
            "process_tree_empty": self.process_tree_empty,
            "active_processes_after": self.active_processes_after,
            "termination_reason": self.termination_reason,
            "capture_status": self.capture_status,
            "process_tree_status": self.process_tree_status,
            "job_membership_confirmed": self.job_membership_confirmed,
            "job_limits_confirmed": self.job_limits_confirmed,
            "inherited_handle_policy_confirmed": self.inherited_handle_policy_confirmed,
            "started_at_utc": self.started_at_utc,
            "completed_at_utc": self.completed_at_utc,
            "elapsed_monotonic_milliseconds": self.elapsed_monotonic_milliseconds,
            "stage_budget_milliseconds": self.stage_budget_milliseconds,
            "cancellation_grace_milliseconds": self.cancellation_grace_milliseconds,
            "terminal_evidence_grace_milliseconds": (self.terminal_evidence_grace_milliseconds),
            "invocation_identity": dict(self.invocation_identity),
            "job_evidence": dict(self.job_evidence),
        }


def _command_tree_proved_empty(result: CommandResult) -> bool:
    """Require exact Job, handle, and terminal tree evidence before cleanup."""
    return (
        result.job_membership_confirmed
        and result.job_limits_confirmed
        and result.inherited_handle_policy_confirmed
        and result.process_tree_empty
        and result.active_processes_after == 0
        and result.process_tree_status == "EMPTY"
    )


@dataclass(slots=True)
class CommandResultOwnership:
    result: CommandResult | None = None
    cleanup_safe: bool = False
    native_release_complete: bool = False
    native_release_failures: tuple[str, ...] = ()


@dataclass(slots=True)
class ProcessTreeSafety:
    proved_empty: bool = True


@dataclass(slots=True)
class GitBoundary:
    config_handle: BinaryIO
    config_identity: tuple[int, int, int, int]
    objects_inventory: Mapping[str, object]
    worktree_namespace: Mapping[str, object]
    prohibited_metadata: tuple[Path, ...]
    closed: bool = False


@dataclass(slots=True)
class DependencyRuntimeLease:
    module_name: str
    module: ModuleType
    attestation: object
    evidence: Mapping[str, object]
    validated: bool = False
    closed: bool = False


@dataclass(slots=True)
class DependencyRuntimeOwnership:
    lease: DependencyRuntimeLease | None = None


@dataclass(slots=True)
class GitBoundaryOwnership:
    boundary: GitBoundary | None = None


@dataclass(slots=True)
class ExecutionRecoveryState:
    terminal: dict[str, object] | None
    command_refs: list[dict[str, object]]
    process_tree_safety: ProcessTreeSafety
    runtime_ownership: DependencyRuntimeOwnership
    cleanup_safe: bool = True
    persistent_before: dict[str, object] | None = None
    primary_failure: BaseException | None = None
    primary_failure_evidence: dict[str, object] | None = None
    secondary_failure_codes: list[str] = field(default_factory=list)
    application_capacity_reference: dict[str, object] | None = None
    coordinator_evidence_reference: dict[str, object] | None = None


def _fail(
    code: str,
    message: str,
    *,
    stage: str,
    cleanup_safe: bool = True,
) -> NoReturn:
    raise ReproductionError(code, message, stage=stage, cleanup_safe=cleanup_safe)


def _reduced_assurance_disclosures(*, process_tree_containment: str) -> dict[str, object]:
    """Return the exact non-security disclosures for one synthetic artifact."""
    if process_tree_containment not in {"UNPROVABLE", "WINDOWS_JOB_OBJECT_ENFORCED"}:
        _fail(
            "PROCESS_TREE_DISCLOSURE_INVALID",
            "The reduced-profile process-tree disclosure is invalid.",
            stage="ASSURANCE",
        )
    return dict(REDUCED_ASSURANCE_DISCLOSURES) | {
        "process_tree_containment": process_tree_containment
    }


def _validate_reduced_assurance_disclosures(
    mapping: Mapping[str, object],
    *,
    process_tree_containment: str,
    stage: str,
) -> None:
    """Require every disclosure as an exact structural field, never by inference."""
    expected = _reduced_assurance_disclosures(process_tree_containment=process_tree_containment)
    for key, expected_value in expected.items():
        observed = mapping.get(key)
        if type(observed) is not type(expected_value) or observed != expected_value:
            _fail(
                "REDUCED_ASSURANCE_DISCLOSURE_INVALID",
                f"Reduced-assurance field {key} is absent or invalid.",
                stage=stage,
            )


def _require_application_capacity(
    *,
    file_count: int,
    directory_count: int,
    total_bytes: int,
    stage: str,
) -> None:
    """Apply configured application checks without claiming atomic OS enforcement."""
    observed = {
        "file_count": file_count,
        "directory_count": directory_count,
        "total_bytes": total_bytes,
    }
    if any(type(value) is not int or value < 0 for value in observed.values()):
        _fail(
            "APPLICATION_CAPACITY_OBSERVATION_INVALID",
            "An application capacity observation is invalid.",
            stage=stage,
        )
    limits = {
        "file_count": APPLICATION_CAPACITY_BUDGETS["maximum_file_count"],
        "directory_count": APPLICATION_CAPACITY_BUDGETS["maximum_directory_count"],
        "total_bytes": APPLICATION_CAPACITY_BUDGETS["maximum_total_bytes"],
    }
    exceeded = next((key for key, value in observed.items() if value > limits[key]), None)
    if exceeded is not None:
        _fail(
            "APPLICATION_CAPACITY_EXCEEDED",
            f"The configured application {exceeded} budget would be exceeded.",
            stage=stage,
        )


def _validate_application_capacity_ledger_state(
    ledger: ApplicationCapacityLedger,
    *,
    stage: str,
) -> None:
    """Prove every redundant capacity counter matches its exact reservations."""
    scalar_values = (
        ledger.baseline_file_count,
        ledger.baseline_directory_count,
        ledger.baseline_total_bytes,
        ledger.file_count,
        ledger.directory_count,
        ledger.total_bytes,
        ledger.post_handoff_file_count_remaining,
        ledger.post_handoff_directory_count_remaining,
        ledger.post_handoff_total_bytes_remaining,
    )
    if any(type(value) is not int or value < 0 for value in scalar_values):
        _fail(
            "APPLICATION_CAPACITY_LEDGER_INVALID",
            "The application capacity ledger contains an invalid scalar.",
            stage=stage,
            cleanup_safe=False,
        )
    if any(
        not key or type(value) is not int or value < 0
        for key, value in ledger.reserved_files.items()
    ):
        _fail(
            "APPLICATION_CAPACITY_LEDGER_INVALID",
            "The application capacity ledger contains an invalid file reservation.",
            stage=stage,
            cleanup_safe=False,
        )
    if any(not key for key in ledger.reserved_directories):
        _fail(
            "APPLICATION_CAPACITY_LEDGER_INVALID",
            "The application capacity ledger contains an invalid directory reservation.",
            stage=stage,
            cleanup_safe=False,
        )
    for key, identity in ledger.validated_child_files.items():
        if (
            not key
            or set(identity) != {"bytes", "sha256"}
            or type(identity.get("bytes")) is not int
            or identity["bytes"] < 0
            or not SHA256_PATTERN.fullmatch(str(identity.get("sha256", "")))
        ):
            _fail(
                "APPLICATION_CAPACITY_LEDGER_INVALID",
                "The application capacity ledger contains an invalid validated child file.",
                stage=stage,
                cleanup_safe=False,
            )
    child_totals = {"file_count": 0, "directory_count": 0, "total_bytes": 0}
    for label, reservation in ledger.child_namespace_reservations.items():
        if (
            not label
            or set(reservation) != set(child_totals)
            or any(type(value) is not int or value < 0 for value in reservation.values())
        ):
            _fail(
                "APPLICATION_CAPACITY_LEDGER_INVALID",
                "The application capacity ledger contains an invalid child reservation.",
                stage=stage,
                cleanup_safe=False,
            )
        for key in child_totals:
            child_totals[key] += reservation[key]
    expected = {
        "file_count": (
            ledger.baseline_file_count + len(ledger.reserved_files) + child_totals["file_count"]
        ),
        "directory_count": (
            ledger.baseline_directory_count
            + len(ledger.reserved_directories)
            + child_totals["directory_count"]
        ),
        "total_bytes": (
            ledger.baseline_total_bytes
            + sum(ledger.reserved_files.values())
            + child_totals["total_bytes"]
        ),
    }
    observed = {
        "file_count": ledger.file_count,
        "directory_count": ledger.directory_count,
        "total_bytes": ledger.total_bytes,
    }
    if observed != expected:
        _fail(
            "APPLICATION_CAPACITY_LEDGER_INVALID",
            "The application capacity counters do not match their exact reservations.",
            stage=stage,
            cleanup_safe=False,
        )
    _require_application_capacity(stage=stage, **observed)
    remaining = {
        "file_count": ledger.post_handoff_file_count_remaining,
        "directory_count": ledger.post_handoff_directory_count_remaining,
        "total_bytes": ledger.post_handoff_total_bytes_remaining,
    }
    if ledger.handoff_sealed:
        if any(remaining[key] > PARENT_POST_HANDOFF_CAPACITY_RESERVATION[key] for key in remaining):
            _fail(
                "APPLICATION_CAPACITY_LEDGER_INVALID",
                "The post-handoff capacity remainder exceeds its exact reservation.",
                stage=stage,
                cleanup_safe=False,
            )
    elif any(remaining.values()):
        _fail(
            "APPLICATION_CAPACITY_LEDGER_INVALID",
            "An unsealed capacity ledger contains a post-handoff remainder.",
            stage=stage,
            cleanup_safe=False,
        )


def _install_application_capacity_ledger(
    authorized_root: Path,
    run_root: Path,
    *,
    committed: Mapping[str, object] | None = None,
    stage: str,
) -> ApplicationCapacityLedger:
    """Install one exact run-scoped cumulative reservation ledger."""
    global _APPLICATION_CAPACITY_LEDGER
    if _APPLICATION_CAPACITY_LEDGER is not None:
        _fail(
            "APPLICATION_CAPACITY_LEDGER_ALREADY_ACTIVE",
            "A second application capacity ledger cannot enter the transaction.",
            stage=stage,
            cleanup_safe=False,
        )
    authorized = Path(os.path.abspath(authorized_root))
    boundary = Path(os.path.abspath(run_root))
    try:
        boundary.relative_to(authorized)
    except ValueError:
        _fail(
            "APPLICATION_CAPACITY_SCOPE_INVALID",
            "The application capacity scope escaped the governed root.",
            stage=stage,
        )
    initial = {"file_count": 0, "directory_count": 0, "total_bytes": 0}
    if committed is not None:
        if set(committed) != set(initial):
            _fail(
                "APPLICATION_CAPACITY_HANDOFF_INVALID",
                "The application capacity handoff has invalid fields.",
                stage=stage,
            )
        for key in initial:
            value = committed.get(key)
            if type(value) is not int or value < 0:
                _fail(
                    "APPLICATION_CAPACITY_HANDOFF_INVALID",
                    "The application capacity handoff has an invalid count.",
                    stage=stage,
                )
            initial[key] = value
    _require_application_capacity(stage=stage, **initial)
    ledger = ApplicationCapacityLedger(
        authorized_root=authorized,
        run_root=boundary,
        baseline_file_count=initial["file_count"],
        baseline_directory_count=initial["directory_count"],
        baseline_total_bytes=initial["total_bytes"],
        file_count=initial["file_count"],
        directory_count=initial["directory_count"],
        total_bytes=initial["total_bytes"],
    )
    _validate_application_capacity_ledger_state(ledger, stage=stage)
    _APPLICATION_CAPACITY_LEDGER = ledger
    return ledger


def _clear_application_capacity_ledger(ledger: ApplicationCapacityLedger) -> None:
    global _APPLICATION_CAPACITY_LEDGER
    if _APPLICATION_CAPACITY_LEDGER is ledger:
        _APPLICATION_CAPACITY_LEDGER = None


def _capacity_file_path_is_in_scope(path: Path, ledger: ApplicationCapacityLedger) -> bool:
    absolute = Path(os.path.abspath(path))
    try:
        absolute.relative_to(ledger.run_root)
        return True
    except ValueError:
        return False


def _capacity_directory_path_is_in_scope(
    path: Path,
    ledger: ApplicationCapacityLedger,
) -> bool:
    absolute = Path(os.path.abspath(path))
    try:
        absolute.relative_to(ledger.run_root)
        return True
    except ValueError:
        return (
            absolute in ledger.run_root.parents
            and absolute != ledger.authorized_root
            and not os.path.lexists(absolute)
        )


def _reserve_application_directory(
    path: Path,
    *,
    stage: str,
    ownership: CapacityReservationOwnership | None = None,
) -> None:
    ledger = _APPLICATION_CAPACITY_LEDGER
    if ledger is None:
        return
    absolute = Path(os.path.abspath(path))
    if not _capacity_directory_path_is_in_scope(absolute, ledger):
        _fail(
            "APPLICATION_CAPACITY_SCOPE_ESCAPE",
            "A governed directory write escaped its run-scoped capacity ledger.",
            stage=stage,
            cleanup_safe=False,
        )
    key = os.path.normcase(str(absolute))
    if key in ledger.reserved_directories:
        if os.path.lexists(absolute):
            _fail(
                "APPLICATION_CAPACITY_DUPLICATE_RESERVATION",
                "A governed directory already has a committed capacity reservation.",
                stage=stage,
                cleanup_safe=False,
            )
        _validate_application_capacity_ledger_state(ledger, stage=stage)
        if ownership is not None:
            ownership.committed = True
        return
    proposed = ledger.directory_count + 1
    _require_application_capacity(
        file_count=ledger.file_count,
        directory_count=proposed,
        total_bytes=ledger.total_bytes,
        stage=stage,
    )
    with _defer_sigint_during_native_transition():
        prior_remaining = ledger.post_handoff_directory_count_remaining
        prior_count = ledger.directory_count
        try:
            if ledger.handoff_sealed:
                if prior_remaining < 1:
                    _fail(
                        "APPLICATION_CAPACITY_POST_HANDOFF_EXCEEDED",
                        "A parent directory write exceeded its sealed post-handoff allowance.",
                        stage=stage,
                        cleanup_safe=False,
                    )
                ledger.post_handoff_directory_count_remaining = prior_remaining - 1
            ledger.directory_count = proposed
            ledger.reserved_directories.add(key)
            _validate_application_capacity_ledger_state(ledger, stage=stage)
            if ownership is not None:
                ownership.committed = True
        except BaseException:
            ledger.reserved_directories.discard(key)
            ledger.directory_count = prior_count
            ledger.post_handoff_directory_count_remaining = prior_remaining
            if ownership is not None:
                ownership.committed = False
            raise


def _reserve_application_file(
    path: Path,
    payload_bytes: int,
    *,
    stage: str,
    ownership: CapacityReservationOwnership | None = None,
) -> None:
    ledger = _APPLICATION_CAPACITY_LEDGER
    if ledger is None:
        return
    if type(payload_bytes) is not int or payload_bytes < 0:
        _fail(
            "APPLICATION_CAPACITY_OBSERVATION_INVALID",
            "A governed file reservation has an invalid byte count.",
            stage=stage,
        )
    absolute = Path(os.path.abspath(path))
    if not _capacity_file_path_is_in_scope(absolute, ledger):
        _fail(
            "APPLICATION_CAPACITY_SCOPE_ESCAPE",
            "A governed file write escaped its run-scoped capacity ledger.",
            stage=stage,
            cleanup_safe=False,
        )
    key = os.path.normcase(str(absolute))
    if key in ledger.reserved_files:
        if os.path.lexists(absolute) or ledger.reserved_files.get(key) != payload_bytes:
            _fail(
                "APPLICATION_CAPACITY_DUPLICATE_RESERVATION",
                "A governed create-once file received a conflicting capacity reservation.",
                stage=stage,
                cleanup_safe=False,
            )
        _validate_application_capacity_ledger_state(ledger, stage=stage)
        if ownership is not None:
            ownership.committed = True
        return
    proposed_files = ledger.file_count + 1
    proposed_bytes = ledger.total_bytes + payload_bytes
    _require_application_capacity(
        file_count=proposed_files,
        directory_count=ledger.directory_count,
        total_bytes=proposed_bytes,
        stage=stage,
    )
    with _defer_sigint_during_native_transition():
        prior_file_remaining = ledger.post_handoff_file_count_remaining
        prior_byte_remaining = ledger.post_handoff_total_bytes_remaining
        prior_file_count = ledger.file_count
        prior_total_bytes = ledger.total_bytes
        try:
            if ledger.handoff_sealed:
                if prior_file_remaining < 1 or prior_byte_remaining < payload_bytes:
                    _fail(
                        "APPLICATION_CAPACITY_POST_HANDOFF_EXCEEDED",
                        "A parent file write exceeded its sealed post-handoff allowance.",
                        stage=stage,
                        cleanup_safe=False,
                    )
                ledger.post_handoff_file_count_remaining = prior_file_remaining - 1
                ledger.post_handoff_total_bytes_remaining = prior_byte_remaining - payload_bytes
            ledger.file_count = proposed_files
            ledger.total_bytes = proposed_bytes
            ledger.reserved_files[key] = payload_bytes
            _validate_application_capacity_ledger_state(ledger, stage=stage)
            if ownership is not None:
                ownership.committed = True
        except BaseException:
            ledger.reserved_files.pop(key, None)
            ledger.file_count = prior_file_count
            ledger.total_bytes = prior_total_bytes
            ledger.post_handoff_file_count_remaining = prior_file_remaining
            ledger.post_handoff_total_bytes_remaining = prior_byte_remaining
            if ownership is not None:
                ownership.committed = False
            raise


def _rollback_application_file_reservation(
    path: Path,
    payload_bytes: int,
    ownership: CapacityReservationOwnership,
    *,
    stage: str,
) -> None:
    """Refund only an exact reservation whose create-once path is proven absent."""
    ledger = _APPLICATION_CAPACITY_LEDGER
    if ledger is None or not ownership.committed:
        return
    absolute = Path(os.path.abspath(path))
    key = os.path.normcase(str(absolute))
    with _defer_sigint_during_native_transition():
        if os.path.lexists(absolute) or ledger.reserved_files.get(key) != payload_bytes:
            _fail(
                "APPLICATION_CAPACITY_ROLLBACK_UNPROVEN",
                "A file capacity reservation could not prove exact uncommitted rollback.",
                stage=stage,
                cleanup_safe=False,
            )
        prior_file_count = ledger.file_count
        prior_total_bytes = ledger.total_bytes
        prior_file_remaining = ledger.post_handoff_file_count_remaining
        prior_byte_remaining = ledger.post_handoff_total_bytes_remaining
        try:
            del ledger.reserved_files[key]
            ledger.file_count -= 1
            ledger.total_bytes -= payload_bytes
            if ledger.handoff_sealed:
                ledger.post_handoff_file_count_remaining += 1
                ledger.post_handoff_total_bytes_remaining += payload_bytes
            _validate_application_capacity_ledger_state(ledger, stage=stage)
            ownership.committed = False
        except BaseException:
            ledger.reserved_files[key] = payload_bytes
            ledger.file_count = prior_file_count
            ledger.total_bytes = prior_total_bytes
            ledger.post_handoff_file_count_remaining = prior_file_remaining
            ledger.post_handoff_total_bytes_remaining = prior_byte_remaining
            ownership.committed = True
            raise


def _rollback_application_directory_reservation(
    path: Path,
    ownership: CapacityReservationOwnership,
    *,
    stage: str,
) -> None:
    """Refund only an exact directory reservation whose path is proven absent."""
    ledger = _APPLICATION_CAPACITY_LEDGER
    if ledger is None or not ownership.committed:
        return
    absolute = Path(os.path.abspath(path))
    key = os.path.normcase(str(absolute))
    with _defer_sigint_during_native_transition():
        if os.path.lexists(absolute) or key not in ledger.reserved_directories:
            _fail(
                "APPLICATION_CAPACITY_ROLLBACK_UNPROVEN",
                "A directory capacity reservation could not prove exact uncommitted rollback.",
                stage=stage,
                cleanup_safe=False,
            )
        prior_count = ledger.directory_count
        prior_remaining = ledger.post_handoff_directory_count_remaining
        try:
            ledger.reserved_directories.remove(key)
            ledger.directory_count -= 1
            if ledger.handoff_sealed:
                ledger.post_handoff_directory_count_remaining += 1
            _validate_application_capacity_ledger_state(ledger, stage=stage)
            ownership.committed = False
        except BaseException:
            ledger.reserved_directories.add(key)
            ledger.directory_count = prior_count
            ledger.post_handoff_directory_count_remaining = prior_remaining
            ownership.committed = True
            raise


def _register_validated_child_file(path: Path, payload: bytes, *, stage: str) -> None:
    """Bind one child-created file after its exact bytes passed semantic validation."""
    ledger = _APPLICATION_CAPACITY_LEDGER
    if ledger is None:
        return
    absolute = Path(os.path.abspath(path))
    if not _capacity_file_path_is_in_scope(absolute, ledger):
        _fail(
            "APPLICATION_CAPACITY_SCOPE_ESCAPE",
            "A validated child file escaped the run-scoped capacity ledger.",
            stage=stage,
            cleanup_safe=False,
        )
    observed = _read_direct_file(
        absolute,
        ledger.authorized_root,
        maximum=max(1, len(payload)),
        stage=stage,
    )
    if observed != payload:
        _fail(
            "VALIDATED_CHILD_FILE_DRIFT",
            "A child-created file drifted before exact namespace binding.",
            stage=stage,
            cleanup_safe=False,
        )
    key = os.path.normcase(str(absolute))
    identity = {"bytes": len(payload), "sha256": _sha256(payload)}
    existing = ledger.validated_child_files.get(key)
    if existing is not None:
        if existing != identity:
            _fail(
                "VALIDATED_CHILD_FILE_DRIFT",
                "A child-created file received a conflicting exact identity.",
                stage=stage,
                cleanup_safe=False,
            )
        return
    if key in ledger.reserved_files:
        _fail(
            "VALIDATED_CHILD_FILE_RESERVATION_CONFLICT",
            "A child-created file conflicts with a parent create-once reservation.",
            stage=stage,
            cleanup_safe=False,
        )
    with _defer_sigint_during_native_transition():
        try:
            ledger.validated_child_files[key] = identity
            _validate_application_capacity_ledger_state(ledger, stage=stage)
        except BaseException:
            ledger.validated_child_files.pop(key, None)
            raise


def _reserve_missing_parent_directories(
    path: Path,
    boundary: Path,
    *,
    stage: str,
) -> list[tuple[Path, CapacityReservationOwnership]]:
    """Reserve each not-yet-present parent before a production-store write."""
    missing: list[Path] = []
    cursor = Path(os.path.abspath(path.parent))
    boundary = Path(os.path.abspath(boundary))
    while cursor != boundary and not os.path.lexists(cursor):
        missing.append(cursor)
        if cursor.parent == cursor:
            _fail(
                "APPLICATION_CAPACITY_SCOPE_ESCAPE",
                "A governed write has no bounded parent chain.",
                stage=stage,
                cleanup_safe=False,
            )
        cursor = cursor.parent
    try:
        path.relative_to(boundary)
        cursor.relative_to(boundary)
    except ValueError:
        _fail(
            "APPLICATION_CAPACITY_SCOPE_ESCAPE",
            "A governed write escaped its reserved worker boundary.",
            stage=stage,
            cleanup_safe=False,
        )
    reservations: list[tuple[Path, CapacityReservationOwnership]] = []
    try:
        for directory in reversed(missing):
            ownership = CapacityReservationOwnership()
            reservations.append((directory, ownership))
            _reserve_application_directory(
                directory,
                stage=stage,
                ownership=ownership,
            )
    except BaseException as exc:
        for directory, ownership in reversed(reservations):
            if not ownership.committed or os.path.lexists(directory):
                continue
            try:
                _rollback_application_directory_reservation(
                    directory,
                    ownership,
                    stage=stage,
                )
            except BaseException as rollback_exc:
                exc.add_note(
                    "An exact parent-directory capacity reservation rollback failed: "
                    f"{type(rollback_exc).__name__}."
                )
        raise
    return reservations


def _reserve_child_output_namespace(
    label: str,
    *,
    file_count: int,
    directory_count: int,
    total_bytes: int,
    stage: str,
) -> dict[str, int]:
    """Conservatively debit a bounded child-owned namespace before process creation."""
    ledger = _APPLICATION_CAPACITY_LEDGER
    reservation = {
        "file_count": file_count,
        "directory_count": directory_count,
        "total_bytes": total_bytes,
    }
    if ledger is None:
        return reservation
    if (
        not label
        or label in ledger.child_namespace_reservations
        or any(type(value) is not int or value < 0 for value in reservation.values())
    ):
        _fail(
            "APPLICATION_CAPACITY_CHILD_RESERVATION_INVALID",
            "A governed child output namespace reservation is invalid.",
            stage=stage,
        )
    proposed = {
        "file_count": ledger.file_count + file_count,
        "directory_count": ledger.directory_count + directory_count,
        "total_bytes": ledger.total_bytes + total_bytes,
    }
    _require_application_capacity(stage=stage, **proposed)
    if ledger.handoff_sealed:
        _fail(
            "APPLICATION_CAPACITY_CHILD_AFTER_HANDOFF_REJECTED",
            "A child-owned output namespace cannot be added after the one-way handoff.",
            stage=stage,
            cleanup_safe=False,
        )
    with _defer_sigint_during_native_transition():
        prior = {
            "file_count": ledger.file_count,
            "directory_count": ledger.directory_count,
            "total_bytes": ledger.total_bytes,
        }
        try:
            ledger.file_count = proposed["file_count"]
            ledger.directory_count = proposed["directory_count"]
            ledger.total_bytes = proposed["total_bytes"]
            ledger.child_namespace_reservations[label] = reservation
            _validate_application_capacity_ledger_state(ledger, stage=stage)
        except BaseException:
            ledger.child_namespace_reservations.pop(label, None)
            ledger.file_count = prior["file_count"]
            ledger.directory_count = prior["directory_count"]
            ledger.total_bytes = prior["total_bytes"]
            raise
    return reservation


def _reconcile_child_output_namespace(
    label: str,
    reservation: Mapping[str, int],
    observed: Mapping[str, int],
    *,
    stage: str,
) -> dict[str, object]:
    """Prove a stopped child remained within its prelaunch conservative debit."""
    required = {"file_count", "directory_count", "total_bytes"}
    if (
        set(reservation) != required
        or set(observed) != required
        or any(type(value) is not int or value < 0 for value in observed.values())
        or any(observed[key] > reservation[key] for key in required)
    ):
        _fail(
            "APPLICATION_CAPACITY_CHILD_RESERVATION_EXCEEDED",
            "A governed child exceeded its prelaunch output namespace reservation.",
            stage=stage,
            cleanup_safe=False,
        )
    return {
        "label": label,
        "prelaunch_reserved": dict(reservation),
        "post_exit_observed": dict(observed),
        "within_prelaunch_reservation": True,
        "reservation_refunded": False,
    }


def _application_capacity_handoff(*, stage: str) -> dict[str, int]:
    ledger = _APPLICATION_CAPACITY_LEDGER
    if ledger is None:
        return {"file_count": 0, "directory_count": 0, "total_bytes": 0}
    if ledger.handoff_sealed:
        _fail(
            "APPLICATION_CAPACITY_HANDOFF_ALREADY_SEALED",
            "The one-way application capacity handoff was already sealed.",
            stage=stage,
            cleanup_safe=False,
        )
    handoff = {
        "file_count": ledger.file_count + PARENT_POST_HANDOFF_CAPACITY_RESERVATION["file_count"],
        "directory_count": (
            ledger.directory_count + PARENT_POST_HANDOFF_CAPACITY_RESERVATION["directory_count"]
        ),
        "total_bytes": ledger.total_bytes + PARENT_POST_HANDOFF_CAPACITY_RESERVATION["total_bytes"],
    }
    _require_application_capacity(stage=stage, **handoff)
    with _defer_sigint_during_native_transition():
        try:
            ledger.handoff_sealed = True
            ledger.post_handoff_file_count_remaining = PARENT_POST_HANDOFF_CAPACITY_RESERVATION[
                "file_count"
            ]
            ledger.post_handoff_directory_count_remaining = (
                PARENT_POST_HANDOFF_CAPACITY_RESERVATION["directory_count"]
            )
            ledger.post_handoff_total_bytes_remaining = PARENT_POST_HANDOFF_CAPACITY_RESERVATION[
                "total_bytes"
            ]
            _validate_application_capacity_ledger_state(ledger, stage=stage)
        except BaseException:
            ledger.handoff_sealed = False
            ledger.post_handoff_file_count_remaining = 0
            ledger.post_handoff_directory_count_remaining = 0
            ledger.post_handoff_total_bytes_remaining = 0
            raise
    return handoff


def _is_lexically_protected_path(
    value: str | Path,
    *,
    root: Path | None = None,
) -> bool:
    """Classify a named path without opening any protected directory."""
    governed_root = EXPECTED_ROOT if root is None else root
    raw = str(value)
    if not raw or "\0" in raw:
        return False
    normalized_text = raw.replace("/", os.sep)
    root_text = os.path.normcase(os.path.abspath(governed_root))
    synthetic_root = os.path.normcase(os.path.abspath(governed_root / REHEARSAL_BASE_RELATIVE_PATH))
    protected_absolute = tuple(
        os.path.normcase(os.path.abspath(governed_root / prefix))
        for prefix in PROTECTED_PROJECT_RELATIVE_ROOTS
    )
    folded = os.path.normcase(normalized_text)
    protected_relative = tuple(
        os.path.normcase(str(Path(prefix))) for prefix in PROTECTED_PROJECT_RELATIVE_ROOTS
    )
    looks_like_path = (
        isinstance(value, Path)
        or os.path.isabs(normalized_text)
        or folded in protected_relative
        or folded.startswith(
            (
                "build" + os.sep,
                "data" + os.sep,
                "logs" + os.sep,
                "models" + os.sep,
                "reports" + os.sep,
                "." + os.sep,
            )
        )
    )
    if looks_like_path:
        candidate = os.path.normcase(
            os.path.abspath(
                normalized_text
                if os.path.isabs(normalized_text)
                else os.path.join(root_text, normalized_text)
            )
        )
        if candidate == synthetic_root:
            return False
        synthetic_prefix = synthetic_root + os.sep + "rehearsal-"
        if candidate.startswith(synthetic_prefix):
            relative = candidate[len(synthetic_root + os.sep) :]
            reproduction_component, separator, _remainder = relative.partition(os.sep)
            reproduction_id = reproduction_component.removeprefix("rehearsal-")
            path_text_is_singular = not any(
                character in normalized_text[2:]
                for character in ('"', "<", ">", "|", "?", "*", ";", ":")
            )
            if (
                reproduction_component == f"rehearsal-{reproduction_id}"
                and REPRODUCTION_ID_PATTERN.fullmatch(reproduction_id)
                and (separator == os.sep or relative == reproduction_component)
                and path_text_is_singular
            ):
                return False

    token_prefix_characters = frozenset("\0 \t\r\n;\"'=([{,")
    token_suffix_characters = token_prefix_characters | frozenset(")]}")

    def contains_path_token(text: str, token: str) -> bool:
        offset = 0
        while True:
            index = text.find(token, offset)
            if index < 0:
                return False
            before_valid = index == 0 or text[index - 1] in token_prefix_characters
            following = index + len(token)
            after_valid = (
                following == len(text)
                or text[following] == os.sep
                or text[following] in token_suffix_characters
            )
            if before_valid and after_valid:
                return True
            offset = index + 1

    if any(contains_path_token(folded, protected) for protected in protected_absolute):
        return True
    if any(contains_path_token(folded, protected) for protected in protected_relative):
        return True
    if not looks_like_path:
        return False
    return any(
        candidate == protected or candidate.startswith(protected + os.sep)
        for protected in protected_absolute
    )


def _require_no_protected_references(
    values: object,
    *,
    stage: str,
    root: Path | None = None,
) -> None:
    """Reject declared protected paths recursively without probing those paths."""
    pending: list[object] = [values]
    while pending:
        value = pending.pop()
        if isinstance(value, Mapping):
            pending.extend(value.keys())
            pending.extend(value.values())
        elif isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
            pending.extend(value)
        elif isinstance(value, (str, Path)) and _is_lexically_protected_path(
            value,
            root=root,
        ):
            _fail(
                "PROTECTED_DATA_REFERENCE_REJECTED",
                "A reduced-profile argument, environment, plan, handle, or path names protected data.",
                stage=stage,
            )


def _canonical_json_bytes(value: object, *, maximum: int = MAX_JSON_EVIDENCE_BYTES) -> bytes:
    try:
        payload = json.dumps(
            value,
            allow_nan=False,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
    except (TypeError, ValueError):
        _fail("JSON_SERIALIZATION_FAILED", "Evidence could not be serialized.", stage="EVIDENCE")
    if len(payload) > maximum:
        _fail(
            "JSON_EVIDENCE_TOO_LARGE", "Evidence exceeded its fixed byte bound.", stage="EVIDENCE"
        )
    return payload


def _trusted_gate_ordered_json_bytes(
    value: object,
    *,
    maximum: int,
    stage: str,
) -> bytes:
    """Serialize authenticated gate documents without discarding their field order."""
    try:
        payload = json.dumps(
            value,
            allow_nan=False,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=False,
        ).encode("utf-8")
    except (TypeError, ValueError):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_SERIALIZATION_FAILED",
            "An authenticated gate document could not be serialized.",
            stage=stage,
        )
    if len(payload) > maximum:
        _fail(
            "TRUSTED_SYNTHETIC_GATE_DOCUMENT_TOO_LARGE",
            "An authenticated gate document exceeded its fixed byte bound.",
            stage=stage,
        )
    return payload


def _sha256(payload: bytes | bytearray | memoryview) -> str:
    return hashlib.sha256(payload).hexdigest().upper()


def _synthetic_fixture_binding() -> dict[str, object]:
    payload = _canonical_json_bytes(SYNTHETIC_FIXTURE_RECIPE)
    members = [dict(item) for item in SYNTHETIC_FIXTURE_FROZEN_MEMBERS]
    member_payload = _canonical_json_bytes(
        members,
        maximum=MAX_INVENTORY_PROJECTION_BYTES,
    )
    complete_members = sorted(
        [
            *(dict(item) for item in SYNTHETIC_CONTROL_FROZEN_MEMBERS),
            *(dict(item) for item in SYNTHETIC_FIXTURE_FROZEN_MEMBERS),
        ],
        key=lambda item: str(item["path"]),
    )
    complete_member_payload = _canonical_json_bytes(
        complete_members,
        maximum=MAX_INVENTORY_PROJECTION_BYTES,
    )
    if (
        len(payload) != SYNTHETIC_FIXTURE_RECIPE_BYTE_COUNT
        or _sha256(payload) != SYNTHETIC_FIXTURE_RECIPE_SHA256
        or len(member_payload) != SYNTHETIC_FIXTURE_MEMBERS_CANONICAL_BYTES
        or _sha256(member_payload) != SYNTHETIC_FIXTURE_MEMBERS_SHA256
        or len(members) != SYNTHETIC_FIXTURE_MEMBER_COUNT
        or sum(int(item["bytes"]) for item in members) != SYNTHETIC_FIXTURE_TOTAL_BYTES
        or len(complete_member_payload) != SYNTHETIC_COMPLETE_FIXTURE_MEMBERS_CANONICAL_BYTES
        or _sha256(complete_member_payload) != SYNTHETIC_COMPLETE_FIXTURE_MEMBERS_SHA256
        or len(complete_members) != SYNTHETIC_COMPLETE_FIXTURE_MEMBER_COUNT
        or sum(int(item["bytes"]) for item in complete_members)
        != SYNTHETIC_COMPLETE_FIXTURE_TOTAL_BYTES
    ):
        _fail(
            "SYNTHETIC_FIXTURE_RECIPE_DRIFT",
            "The exact synthetic fixture recipe or member identity drifted.",
            stage="SYNTHETIC_FIXTURE",
        )
    return {
        "schema_version": "mrie.phase3d_synthetic_fixture_binding.v2",
        "canonical_bytes": SYNTHETIC_FIXTURE_RECIPE_BYTE_COUNT,
        "canonical_sha256": SYNTHETIC_FIXTURE_RECIPE_SHA256,
        "recipe": SYNTHETIC_FIXTURE_RECIPE,
        "complete_fixture_manifest": {
            "schema_version": "mrie.phase3d_complete_fixture_manifest.v1",
            "prepared_before_worker_execution": True,
            "file_count": SYNTHETIC_COMPLETE_FIXTURE_MEMBER_COUNT,
            "directory_count": SYNTHETIC_COMPLETE_FIXTURE_DIRECTORY_COUNT,
            "total_bytes": SYNTHETIC_COMPLETE_FIXTURE_TOTAL_BYTES,
            "members": complete_members,
            "members_canonical_bytes": SYNTHETIC_COMPLETE_FIXTURE_MEMBERS_CANONICAL_BYTES,
            "members_sha256": SYNTHETIC_COMPLETE_FIXTURE_MEMBERS_SHA256,
        },
        "member_manifest": {
            "schema_version": "mrie.phase3d_synthetic_fixture_member_manifest.v1",
            "prepared_before_worker_execution": True,
            "file_count": SYNTHETIC_FIXTURE_MEMBER_COUNT,
            "directory_count": SYNTHETIC_FIXTURE_DIRECTORY_COUNT,
            "total_bytes": SYNTHETIC_FIXTURE_TOTAL_BYTES,
            "members": members,
            "members_canonical_bytes": SYNTHETIC_FIXTURE_MEMBERS_CANONICAL_BYTES,
            "members_sha256": SYNTHETIC_FIXTURE_MEMBERS_SHA256,
            "quality_decision": SYNTHETIC_FIXTURE_RECIPE["quality_decision"],
            "raw_record_count": SYNTHETIC_FIXTURE_RECIPE["raw_record_count"],
            "snapshot_id": SYNTHETIC_FIXTURE_RECIPE["snapshot_id"],
        },
    }


def _validate_synthetic_fixture_binding(value: object, *, stage: str) -> dict[str, object]:
    expected = _synthetic_fixture_binding()
    if value != expected:
        _fail(
            "SYNTHETIC_FIXTURE_BINDING_INVALID",
            "The complete synthetic fixture recipe binding drifted.",
            stage=stage,
        )
    return expected


def _validate_synthetic_fixture_member_manifest(value: object, *, stage: str) -> dict[str, object]:
    expected_keys = {
        "directory_count",
        "file_count",
        "members",
        "members_sha256",
        "prepared_before_first_write",
        "quality_decision",
        "raw_record_count",
        "schema_version",
        "snapshot_id",
        "total_bytes",
    }
    if not isinstance(value, dict) or set(value) != expected_keys:
        _fail(
            "SYNTHETIC_FIXTURE_MEMBER_MANIFEST_INVALID",
            "The synthetic fixture member manifest has invalid fields.",
            stage=stage,
        )
    members = value.get("members")
    if (
        value.get("schema_version") != "mrie.phase3d_synthetic_fixture_member_manifest.v1"
        or value.get("prepared_before_first_write") is not True
        or value.get("quality_decision") != SYNTHETIC_FIXTURE_RECIPE["quality_decision"]
        or value.get("raw_record_count") != SYNTHETIC_FIXTURE_RECIPE["raw_record_count"]
        or value.get("snapshot_id") != SYNTHETIC_FIXTURE_RECIPE["snapshot_id"]
        or not isinstance(members, list)
        or len(members) != 11
    ):
        _fail(
            "SYNTHETIC_FIXTURE_MEMBER_MANIFEST_INVALID",
            "The synthetic fixture member manifest contract drifted.",
            stage=stage,
        )
    paths: list[str] = []
    total_bytes = 0
    for member in members:
        if not isinstance(member, dict) or set(member) != {"bytes", "path", "sha256"}:
            _fail(
                "SYNTHETIC_FIXTURE_MEMBER_MANIFEST_INVALID",
                "A synthetic fixture member identity is invalid.",
                stage=stage,
            )
        path = member.get("path")
        byte_count = member.get("bytes")
        digest = member.get("sha256")
        if (
            not isinstance(path, str)
            or not path.startswith("data/raw/synthetic/")
            or PurePosixPath(path).is_absolute()
            or ".." in PurePosixPath(path).parts
            or isinstance(byte_count, bool)
            or not isinstance(byte_count, int)
            or byte_count <= 0
            or not isinstance(digest, str)
            or not SHA256_PATTERN.fullmatch(digest)
        ):
            _fail(
                "SYNTHETIC_FIXTURE_MEMBER_MANIFEST_INVALID",
                "A synthetic fixture member byte identity is invalid.",
                stage=stage,
            )
        paths.append(path)
        total_bytes += byte_count
    projection = _canonical_json_bytes(members, maximum=MAX_INVENTORY_PROJECTION_BYTES)
    for key in ("directory_count", "file_count", "total_bytes"):
        item = value.get(key)
        if isinstance(item, bool) or not isinstance(item, int) or item < 0:
            _fail(
                "SYNTHETIC_FIXTURE_MEMBER_MANIFEST_INVALID",
                "A synthetic fixture member count is invalid.",
                stage=stage,
            )
    if (
        paths != sorted(set(paths))
        or value.get("file_count") != len(members)
        or value.get("total_bytes") != total_bytes
        or not isinstance(value.get("members_sha256"), str)
        or value.get("members_sha256") != _sha256(projection)
        or members != [dict(item) for item in SYNTHETIC_FIXTURE_FROZEN_MEMBERS]
        or len(projection) != SYNTHETIC_FIXTURE_MEMBERS_CANONICAL_BYTES
        or value.get("file_count") != SYNTHETIC_FIXTURE_MEMBER_COUNT
        or value.get("directory_count") != SYNTHETIC_FIXTURE_DIRECTORY_COUNT
        or value.get("total_bytes") != SYNTHETIC_FIXTURE_TOTAL_BYTES
        or value.get("members_sha256") != SYNTHETIC_FIXTURE_MEMBERS_SHA256
    ):
        _fail(
            "SYNTHETIC_FIXTURE_MEMBER_MANIFEST_INVALID",
            "The synthetic fixture member aggregate identity drifted.",
            stage=stage,
        )
    return value


def _remaining_seconds(
    monotonic_deadline: float,
    *,
    stage: str,
    cap: float = MAX_COMMAND_SECONDS,
) -> float:
    if (
        isinstance(cap, bool)
        or not isinstance(cap, (int, float))
        or not 0 < cap <= MAX_WHOLE_RUN_SECONDS
    ):
        _fail(
            "DEADLINE_CAP_INVALID",
            "The deadline cap is invalid.",
            stage=stage,
        )
    remaining = monotonic_deadline - time.monotonic()
    if not remaining > 0:
        _fail(
            "WHOLE_RUN_DEADLINE",
            "The whole-run monotonic deadline expired.",
            stage=stage,
        )
    if remaining > MAX_WHOLE_RUN_SECONDS:
        _fail(
            "WORKER_PLAN_DEADLINE_INVALID",
            "The whole-run monotonic deadline exceeds its fixed bound.",
            stage=stage,
        )
    return min(cap, remaining)


def _require_grace(deadline: float, *, stage: str) -> None:
    if (
        isinstance(deadline, bool)
        or not isinstance(deadline, (int, float))
        or not math.isfinite(float(deadline))
    ):
        _fail("GRACE_DEADLINE_INVALID", "A bounded grace deadline is invalid.", stage=stage)
    if time.monotonic() >= deadline:
        _fail(
            "BOUNDED_GRACE_EXPIRED",
            "A separately bounded cleanup or evidence grace expired.",
            stage=stage,
            cleanup_safe=False,
        )


@contextlib.contextmanager
def _defer_sigint_during_native_transition() -> Iterator[None]:
    """Delay main-thread SIGINT until native handle ownership is recorded."""
    import signal

    if threading.current_thread() is not threading.main_thread():
        yield
        return
    previous = signal.getsignal(signal.SIGINT)
    pending: list[tuple[int, object]] = []

    def defer(signum: int, frame: object) -> None:
        pending.append((signum, frame))

    signal.signal(signal.SIGINT, defer)
    primary: BaseException | None = None
    try:
        yield
    except BaseException as exc:
        primary = exc
        raise
    finally:
        signal.signal(signal.SIGINT, previous)
        if pending:
            if primary is not None:
                primary.add_note(
                    "A catchable SIGINT was deferred while this primary failure was preserved."
                )
            else:
                raise KeyboardInterrupt() from None


def _retain_secondary_failure_code(
    recovery: ExecutionRecoveryState,
    code: str,
) -> None:
    """Retain one bounded secondary code before a deferred SIGINT can escape."""
    overflow_code = "SECONDARY_FAILURE_LEDGER_OVERFLOW"
    if not code or len(code) > 256:
        code = "SECONDARY_FAILURE_CODE_INVALID"
    with _defer_sigint_during_native_transition():
        if code in recovery.secondary_failure_codes:
            return
        if len(recovery.secondary_failure_codes) < 32:
            recovery.secondary_failure_codes.append(code)
            return
        if overflow_code not in recovery.secondary_failure_codes:
            recovery.secondary_failure_codes[-1] = overflow_code


def _require_plan_deadline(plan: Mapping[str, object], *, stage: str) -> float:
    deadline = plan.get("monotonic_deadline")
    if isinstance(deadline, bool) or not isinstance(deadline, (int, float)):
        _fail(
            "WORKER_PLAN_DEADLINE_INVALID",
            "The worker plan deadline is invalid.",
            stage=stage,
        )
    _remaining_seconds(float(deadline), stage=stage)
    return float(deadline)


def _path_from_relative(root: Path, relative: PurePosixPath) -> Path:
    if relative.is_absolute() or any(part in {"", ".", ".."} for part in relative.parts):
        _fail("NONCANONICAL_RELATIVE_PATH", "A governed relative path is invalid.", stage="PATH")
    candidate = root.joinpath(*relative.parts)
    try:
        candidate.relative_to(root)
    except ValueError:
        _fail("PATH_ESCAPE", "A governed path escaped its root.", stage="PATH")
    return candidate


def _validated_dependency_site(root: Path, *, stage: str) -> Path:
    dependency_site = _path_from_relative(root, DEPENDENCY_SITE_RELATIVE_PATH)
    _assert_no_reparse_chain(
        root,
        dependency_site,
        leaf_may_be_absent=False,
    )
    _directory_identity(dependency_site, stage=stage)
    return dependency_site


def _windows_safe_archive_relative(
    name: str,
    *,
    is_directory: bool,
    reason_code: str,
    subject: str,
    stage: str,
) -> PurePosixPath:
    """Parse one archive member without Windows separator, ADS, or device-name ambiguity."""
    candidate = name[:-1] if is_directory and name.endswith("/") else name
    components = candidate.split("/")
    if (
        not candidate
        or name.startswith("/")
        or any(component in {"", ".", ".."} for component in components)
    ):
        _fail(
            reason_code,
            f"The {subject} contains an unsafe path.",
            stage=stage,
        )
    for component in components:
        if (
            any(character in component for character in '\\\\:*?"<>|')
            or any(ord(character) < 32 for character in component)
            or component.endswith((".", " "))
            or component.split(".", 1)[0].upper() in WINDOWS_RESERVED_COMPONENTS
        ):
            _fail(
                reason_code,
                f"The {subject} contains a Windows-unsafe path.",
                stage=stage,
            )
    relative = PurePosixPath(*components)
    if relative.is_absolute() or relative.as_posix() != candidate:
        _fail(
            reason_code,
            f"The {subject} path is not canonical.",
            stage=stage,
        )
    return relative


def _is_reparse(details: os.stat_result) -> bool:
    attributes = int(getattr(details, "st_file_attributes", 0))
    reparse_flag = int(getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))
    return stat.S_ISLNK(details.st_mode) or bool(attributes & reparse_flag)


def _directory_handle_information(handle: int, *, stage: str) -> tuple[int, int, int]:
    if os.name != "nt":
        _fail(
            "WINDOWS_DIRECTORY_LEASE_REQUIRED",
            "Governed paths require retained Windows directory handles.",
            stage=stage,
        )
    import ctypes
    from ctypes import wintypes

    class ByHandleFileInformation(ctypes.Structure):
        _fields_ = [
            ("dwFileAttributes", wintypes.DWORD),
            ("ftCreationTime", wintypes.FILETIME),
            ("ftLastAccessTime", wintypes.FILETIME),
            ("ftLastWriteTime", wintypes.FILETIME),
            ("dwVolumeSerialNumber", wintypes.DWORD),
            ("nFileSizeHigh", wintypes.DWORD),
            ("nFileSizeLow", wintypes.DWORD),
            ("nNumberOfLinks", wintypes.DWORD),
            ("nFileIndexHigh", wintypes.DWORD),
            ("nFileIndexLow", wintypes.DWORD),
        ]

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GetFileInformationByHandle.argtypes = [
        wintypes.HANDLE,
        ctypes.POINTER(ByHandleFileInformation),
    ]
    kernel32.GetFileInformationByHandle.restype = wintypes.BOOL
    information = ByHandleFileInformation()
    if not kernel32.GetFileInformationByHandle(wintypes.HANDLE(handle), ctypes.byref(information)):
        _fail(
            "DIRECTORY_LEASE_QUERY_FAILED",
            "A retained directory identity is unavailable.",
            stage=stage,
            cleanup_safe=False,
        )
    file_index = (int(information.nFileIndexHigh) << 32) | int(information.nFileIndexLow)
    return (
        int(information.dwFileAttributes),
        int(information.dwVolumeSerialNumber),
        file_index,
    )


def _close_directory_handle(handle: int, *, stage: str) -> None:
    import ctypes
    from ctypes import wintypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL
    if not kernel32.CloseHandle(wintypes.HANDLE(handle)):
        _fail(
            "DIRECTORY_LEASE_RELEASE_FAILED",
            "A retained directory handle could not be released.",
            stage=stage,
            cleanup_safe=False,
        )


def _open_directory_handle_mode(
    path: Path,
    *,
    delete_access: bool,
    share_delete: bool,
    stage: str,
) -> int:
    """Open one direct directory in a precisely chosen lease-transition mode."""
    import ctypes
    from ctypes import wintypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateFileW.argtypes = [
        wintypes.LPCWSTR,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.LPVOID,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.HANDLE,
    ]
    kernel32.CreateFileW.restype = wintypes.HANDLE
    desired_access = 0x00100000 | 0x00000080 | 0x00000001
    if delete_access:
        desired_access |= 0x00010000
    share_access = 0x00000001 | (0x00000004 if share_delete else 0)
    raw_handle = kernel32.CreateFileW(
        str(path),
        desired_access,
        share_access,
        None,
        3,
        0x02000000 | 0x00200000,
        None,
    )
    invalid_handle = ctypes.c_void_p(-1).value
    handle_value = getattr(raw_handle, "value", raw_handle)
    if handle_value in {None, 0, invalid_handle}:
        _fail(
            "DIRECTORY_LEASE_OPEN_FAILED",
            "A governed directory lease mode could not be acquired.",
            stage=stage,
            cleanup_safe=False,
        )
    return int(handle_value)


def _validate_directory_handle_identity(
    path: Path,
    handle: int,
    expected: RetainedDirectoryLease | None,
    *,
    stage: str,
    deletable: bool,
    owned: bool,
) -> RetainedDirectoryLease:
    """Bind one open directory handle to the current direct pathname identity."""
    attributes, volume_serial, file_index = _directory_handle_information(handle, stage=stage)
    try:
        current = path.lstat()
    except OSError:
        _fail(
            "DIRECTORY_IDENTITY_UNAVAILABLE",
            "A governed directory path became unavailable while retained.",
            stage=stage,
            cleanup_safe=False,
        )
    identity = DirectoryIdentity(current.st_dev, current.st_ino)
    if (
        attributes & 0x00000400
        or not attributes & 0x00000010
        or _is_reparse(current)
        or not stat.S_ISDIR(current.st_mode)
        or (current.st_dev and volume_serial != current.st_dev)
        or (current.st_ino and file_index != current.st_ino)
        or (
            expected is not None
            and (
                identity != expected.identity
                or volume_serial != expected.volume_serial
                or file_index != expected.file_index
            )
        )
    ):
        _fail(
            "DIRECTORY_IDENTITY_DRIFT",
            "A governed directory handle changed identity.",
            stage=stage,
            cleanup_safe=False,
        )
    return RetainedDirectoryLease(
        handle=handle,
        identity=identity,
        volume_serial=volume_serial,
        file_index=file_index,
        deletable=deletable,
        owned=owned,
    )


def _transition_directory_lease(
    path: Path,
    retained: RetainedDirectoryLease,
    *,
    deletable: bool,
    stage: str,
) -> RetainedDirectoryLease:
    """Bridge share-compatible handles without accepting a replacement object."""
    key = os.path.normcase(str(Path(os.path.abspath(path))))
    bridge: int | None = None
    target: int | None = None
    original_closed = False
    try:
        with _defer_sigint_during_native_transition():
            bridge = _open_directory_handle_mode(
                path,
                delete_access=False,
                share_delete=True,
                stage=stage,
            )
            bridge_lease = _validate_directory_handle_identity(
                path,
                bridge,
                retained,
                stage=stage,
                deletable=False,
                owned=retained.owned,
            )
            _close_directory_handle(retained.handle, stage=stage)
            original_closed = True
            _DIRECTORY_LEASES[key] = bridge_lease
            target = _open_directory_handle_mode(
                path,
                delete_access=deletable,
                share_delete=False,
                stage=stage,
            )
            replacement = _validate_directory_handle_identity(
                path,
                target,
                retained,
                stage=stage,
                deletable=deletable,
                owned=retained.owned,
            )
            _DIRECTORY_LEASES[key] = replacement
            target = None
            try:
                _close_directory_handle(bridge, stage=stage)
            except ReproductionError:
                _AUXILIARY_DIRECTORY_HANDLES.append(bridge)
                bridge = None
                raise
            bridge = None
            return replacement
    finally:
        if target is not None:
            with contextlib.suppress(ReproductionError):
                _close_directory_handle(target, stage=stage)
        if bridge is not None and not original_closed:
            with contextlib.suppress(ReproductionError):
                _close_directory_handle(bridge, stage=stage)


def _has_owned_directory_ancestor(path: Path) -> bool:
    cursor = path
    while True:
        retained = _DIRECTORY_LEASES.get(os.path.normcase(str(cursor)))
        if retained is not None and retained.owned:
            return True
        if cursor == EXPECTED_ROOT or cursor.parent == cursor:
            return False
        cursor = cursor.parent


def _directory_identity(
    path: Path,
    *,
    stage: str,
    require_delete: bool = False,
) -> DirectoryIdentity:
    """Retain a non-delete-share handle so later pathname use cannot change ancestors."""
    if os.name != "nt":
        _fail(
            "WINDOWS_DIRECTORY_LEASE_REQUIRED",
            "Governed paths require retained Windows directory handles.",
            stage=stage,
        )
    absolute = Path(os.path.abspath(path))
    key = os.path.normcase(str(absolute))
    try:
        before = absolute.lstat()
    except OSError:
        _fail("DIRECTORY_IDENTITY_UNAVAILABLE", "A directory identity is unavailable.", stage=stage)
    if _is_reparse(before) or not stat.S_ISDIR(before.st_mode):
        _fail("DIRECTORY_IDENTITY_INVALID", "A governed directory is not direct.", stage=stage)
    expected = DirectoryIdentity(before.st_dev, before.st_ino)
    try:
        absolute.relative_to(EXPECTED_ROOT)
    except ValueError:
        return expected
    with _DIRECTORY_LEASE_GUARD:
        retained = _DIRECTORY_LEASES.get(key)
        if retained is not None:
            if require_delete and not retained.deletable:
                if not retained.owned:
                    _fail(
                        "DIRECTORY_DELETE_LEASE_UNAVAILABLE",
                        "A non-owned governed directory cannot acquire deletion authority.",
                        stage=stage,
                        cleanup_safe=False,
                    )
                retained = _transition_directory_lease(
                    absolute,
                    retained,
                    deletable=True,
                    stage=stage,
                )
                _DIRECTORY_LEASES[key] = retained
            attributes, volume_serial, file_index = _directory_handle_information(
                retained.handle,
                stage=stage,
            )
            try:
                after = absolute.lstat()
            except OSError:
                _fail(
                    "DIRECTORY_IDENTITY_UNAVAILABLE",
                    "A retained directory path became unavailable.",
                    stage=stage,
                    cleanup_safe=False,
                )
            if (
                attributes & 0x00000400
                or not attributes & 0x00000010
                or _is_reparse(after)
                or not stat.S_ISDIR(after.st_mode)
                or DirectoryIdentity(after.st_dev, after.st_ino) != retained.identity
                or expected != retained.identity
                or volume_serial != retained.volume_serial
                or file_index != retained.file_index
                or (after.st_dev and volume_serial != after.st_dev)
                or (after.st_ino and file_index != after.st_ino)
            ):
                _fail(
                    "DIRECTORY_IDENTITY_DRIFT",
                    "A retained governed directory identity changed.",
                    stage=stage,
                    cleanup_safe=False,
                )
            return retained.identity
        if len(_DIRECTORY_LEASES) >= MAX_ARCHIVE_MEMBERS:
            _fail(
                "DIRECTORY_LEASE_LIMIT",
                "Governed directory leases exceeded their member bound.",
                stage=stage,
                cleanup_safe=False,
            )
        owned = _has_owned_directory_ancestor(absolute.parent)
        if require_delete and not owned:
            _fail(
                "DIRECTORY_DELETE_LEASE_UNAVAILABLE",
                "Cleanup refused deletion authority outside an owned subtree.",
                stage=stage,
                cleanup_safe=False,
            )
        handle: int | None = None
        registered = False
        try:
            with _defer_sigint_during_native_transition():
                handle = _open_directory_handle_mode(
                    absolute,
                    delete_access=require_delete,
                    share_delete=False,
                    stage=stage,
                )
                attributes, volume_serial, file_index = _directory_handle_information(
                    handle,
                    stage=stage,
                )
                try:
                    after = absolute.lstat()
                except OSError:
                    _fail(
                        "DIRECTORY_IDENTITY_UNAVAILABLE",
                        "A governed directory path became unavailable while locked.",
                        stage=stage,
                        cleanup_safe=False,
                    )
                after_identity = DirectoryIdentity(after.st_dev, after.st_ino)
                if (
                    attributes & 0x00000400
                    or not attributes & 0x00000010
                    or _is_reparse(after)
                    or not stat.S_ISDIR(after.st_mode)
                    or expected != after_identity
                    or (before.st_dev and volume_serial != before.st_dev)
                    or (after.st_dev and volume_serial != after.st_dev)
                    or (before.st_ino and file_index != before.st_ino)
                    or (after.st_ino and file_index != after.st_ino)
                ):
                    _fail(
                        "DIRECTORY_IDENTITY_DRIFT",
                        "A governed directory changed while its lease was acquired.",
                        stage=stage,
                        cleanup_safe=False,
                    )
                _DIRECTORY_LEASES[key] = RetainedDirectoryLease(
                    handle=handle,
                    identity=expected,
                    volume_serial=volume_serial,
                    file_index=file_index,
                    deletable=require_delete,
                    owned=owned,
                )
                registered = True
        finally:
            if handle is not None and not registered:
                _close_directory_handle(handle, stage=stage)
    return expected


def _set_handle_delete_disposition(handle: int, *, enabled: bool, stage: str) -> None:
    """Set deletion state on the exact retained Windows handle."""
    import ctypes
    from ctypes import wintypes

    class FileDispositionInformation(ctypes.Structure):
        _fields_ = [("DeleteFile", wintypes.BOOL)]

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.SetFileInformationByHandle.argtypes = [
        wintypes.HANDLE,
        ctypes.c_int,
        wintypes.LPVOID,
        wintypes.DWORD,
    ]
    kernel32.SetFileInformationByHandle.restype = wintypes.BOOL
    disposition = FileDispositionInformation(enabled)
    if not kernel32.SetFileInformationByHandle(
        wintypes.HANDLE(handle),
        4,
        ctypes.byref(disposition),
        ctypes.sizeof(disposition),
    ):
        _fail(
            "HANDLE_DELETE_DISPOSITION_FAILED",
            "An exact retained entry could not be marked for deletion.",
            stage=stage,
            cleanup_safe=False,
        )


def _link_handle_to_child(handle: int, parent: Path, name: str, *, stage: str) -> None:
    """Create one non-replacing hard link through retained file and parent handles."""
    if (
        not name
        or len(name) > 255
        or name in {".", ".."}
        or any(character in name for character in r'\/:*?"<>|')
        or name.endswith((".", " "))
        or name.split(".", 1)[0].upper() in WINDOWS_RESERVED_COMPONENTS
    ):
        _fail("UNSAFE_FILE_NAME", "A governed link name is unsafe.", stage=stage)
    if os.name != "nt":
        _fail(
            "WINDOWS_BOUND_LINK_REQUIRED",
            "Governed publication requires a handle-relative Windows link.",
            stage=stage,
            cleanup_safe=False,
        )
    import ctypes
    from ctypes import wintypes

    parent_identity = _directory_identity(parent, stage=stage)
    parent_key = os.path.normcase(str(Path(os.path.abspath(parent))))
    with _DIRECTORY_LEASE_GUARD:
        parent_lease = _DIRECTORY_LEASES.get(parent_key)
        if parent_lease is None or parent_lease.identity != parent_identity:
            _fail(
                "DIRECTORY_PARENT_LEASE_MISSING",
                "Handle-relative publication requires an exact retained parent.",
                stage=stage,
                cleanup_safe=False,
            )

        class FileLinkInformation(ctypes.Structure):
            _fields_ = [
                ("ReplaceIfExists", wintypes.BOOLEAN),
                ("RootDirectory", wintypes.HANDLE),
                ("FileNameLength", wintypes.DWORD),
                ("FileName", wintypes.WCHAR * len(name)),
            ]

        information = FileLinkInformation(
            False,
            wintypes.HANDLE(parent_lease.handle),
            len(name.encode("utf-16-le")),
            name,
        )
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.SetFileInformationByHandle.argtypes = [
            wintypes.HANDLE,
            ctypes.c_int,
            wintypes.LPVOID,
            wintypes.DWORD,
        ]
        kernel32.SetFileInformationByHandle.restype = wintypes.BOOL
        if not kernel32.SetFileInformationByHandle(
            wintypes.HANDLE(handle),
            11,
            ctypes.byref(information),
            ctypes.sizeof(information),
        ):
            error = ctypes.get_last_error()
            if error in {80, 183}:
                _fail(
                    "OUTPUT_COLLISION",
                    "A create-once evidence path already exists.",
                    stage=stage,
                )
            _fail(
                "EVIDENCE_BOUND_LINK_FAILED",
                "Create-once evidence could not be linked through exact handles.",
                stage=stage,
                cleanup_safe=False,
            )


def _create_retained_directory(
    parent: Path,
    name: str,
    *,
    stage: str,
) -> tuple[Path, DirectoryIdentity] | None:
    """Atomically create one child and retain its exact delete-capable handle."""
    if (
        not name
        or len(name) > 255
        or name in {".", ".."}
        or any(character in name for character in r'\/:*?"<>|')
        or name.endswith((".", " "))
        or name.split(".", 1)[0].upper() in WINDOWS_RESERVED_COMPONENTS
    ):
        _fail("UNSAFE_DIRECTORY_NAME", "A governed directory name is unsafe.", stage=stage)
    absolute_parent = Path(os.path.abspath(parent))
    child = absolute_parent / name
    try:
        child.relative_to(EXPECTED_ROOT)
    except ValueError:
        try:
            _ORIGINAL_OS_MKDIR(child)
        except FileExistsError:
            return None
        except OSError:
            _fail(
                "DIRECTORY_CREATE_FAILED",
                "A test-only directory could not be created.",
                stage=stage,
            )
        return child, _directory_identity(child, stage=stage)
    if os.name != "nt":
        _fail(
            "WINDOWS_ATOMIC_DIRECTORY_CREATE_REQUIRED",
            "Governed directory creation requires Windows handle-relative creation.",
            stage=stage,
            cleanup_safe=False,
        )
    import ctypes
    from ctypes import wintypes

    class UnicodeString(ctypes.Structure):
        _fields_ = [
            ("Length", wintypes.USHORT),
            ("MaximumLength", wintypes.USHORT),
            ("Buffer", wintypes.LPWSTR),
        ]

    class ObjectAttributes(ctypes.Structure):
        _fields_ = [
            ("Length", wintypes.ULONG),
            ("RootDirectory", wintypes.HANDLE),
            ("ObjectName", ctypes.POINTER(UnicodeString)),
            ("Attributes", wintypes.ULONG),
            ("SecurityDescriptor", wintypes.LPVOID),
            ("SecurityQualityOfService", wintypes.LPVOID),
        ]

    class IoStatusBlock(ctypes.Structure):
        _fields_ = [("Status", wintypes.LPVOID), ("Information", ctypes.c_size_t)]

    parent_identity = _directory_identity(absolute_parent, stage=stage)
    parent_key = os.path.normcase(str(absolute_parent))
    with _DIRECTORY_LEASE_GUARD:
        parent_lease = _DIRECTORY_LEASES.get(parent_key)
        if parent_lease is None or parent_lease.identity != parent_identity:
            _fail(
                "DIRECTORY_PARENT_LEASE_MISSING",
                "Atomic directory creation requires an exact retained parent.",
                stage=stage,
                cleanup_safe=False,
            )
        if len(_DIRECTORY_LEASES) >= MAX_ARCHIVE_MEMBERS:
            _fail(
                "DIRECTORY_LEASE_LIMIT",
                "Governed directory leases exceeded their member bound.",
                stage=stage,
                cleanup_safe=False,
            )
        name_buffer = ctypes.create_unicode_buffer(name)
        name_bytes = len(name.encode("utf-16-le"))
        unicode_name = UnicodeString(
            name_bytes,
            name_bytes + ctypes.sizeof(ctypes.c_wchar),
            ctypes.cast(name_buffer, wintypes.LPWSTR),
        )
        attributes = ObjectAttributes(
            ctypes.sizeof(ObjectAttributes),
            wintypes.HANDLE(parent_lease.handle),
            ctypes.pointer(unicode_name),
            0x00000040,
            None,
            None,
        )
        io_status = IoStatusBlock()
        created_handle = wintypes.HANDLE()
        ntdll = ctypes.WinDLL("ntdll", use_last_error=True)
        ntdll.NtCreateFile.argtypes = [
            ctypes.POINTER(wintypes.HANDLE),
            wintypes.DWORD,
            ctypes.POINTER(ObjectAttributes),
            ctypes.POINTER(IoStatusBlock),
            wintypes.LPVOID,
            wintypes.ULONG,
            wintypes.ULONG,
            wintypes.ULONG,
            wintypes.ULONG,
            wintypes.LPVOID,
            wintypes.ULONG,
        ]
        ntdll.NtCreateFile.restype = wintypes.LONG
        handle: int | None = None
        registered = False
        child_key = os.path.normcase(str(child))
        try:
            with _defer_sigint_during_native_transition():
                status = int(
                    ntdll.NtCreateFile(
                        ctypes.byref(created_handle),
                        0x00100000 | 0x00010000 | 0x00000080,
                        ctypes.byref(attributes),
                        ctypes.byref(io_status),
                        None,
                        0,
                        0x00000001,
                        2,
                        0x00200000 | 0x00000020 | 0x00000001,
                        None,
                        0,
                    )
                )
                if status < 0:
                    ntdll.RtlNtStatusToDosError.argtypes = [wintypes.LONG]
                    ntdll.RtlNtStatusToDosError.restype = wintypes.ULONG
                    winerror = int(ntdll.RtlNtStatusToDosError(status))
                    if winerror in {80, 183}:
                        return None
                    _fail(
                        "DIRECTORY_CREATE_FAILED",
                        "A governed directory could not be created atomically.",
                        stage=stage,
                        cleanup_safe=False,
                    )
                handle_value = getattr(created_handle, "value", None)
                invalid_handle = ctypes.c_void_p(-1).value
                if handle_value in {None, 0, invalid_handle}:
                    _fail(
                        "DIRECTORY_CREATE_HANDLE_INVALID",
                        "Atomic directory creation returned no exact handle.",
                        stage=stage,
                        cleanup_safe=False,
                    )
                handle = int(handle_value)
                if int(io_status.Information) != 2:
                    _fail(
                        "DIRECTORY_CREATE_DISPOSITION_INVALID",
                        "Atomic directory creation did not report FILE_CREATED.",
                        stage=stage,
                        cleanup_safe=False,
                    )
                handle_attributes, volume_serial, file_index = _directory_handle_information(
                    handle,
                    stage=stage,
                )
                current = child.lstat()
                identity = DirectoryIdentity(current.st_dev, current.st_ino)
                _require_same_directory(absolute_parent, parent_identity, stage=stage)
                if (
                    handle_attributes & 0x00000400
                    or not handle_attributes & 0x00000010
                    or _is_reparse(current)
                    or not stat.S_ISDIR(current.st_mode)
                    or (current.st_dev and volume_serial != current.st_dev)
                    or (current.st_ino and file_index != current.st_ino)
                ):
                    _fail(
                        "DIRECTORY_CREATE_IDENTITY_DRIFT",
                        "A newly created directory changed before it was retained.",
                        stage=stage,
                        cleanup_safe=False,
                    )
                if child_key in _DIRECTORY_LEASES:
                    _fail(
                        "DIRECTORY_CREATE_LEASE_COLLISION",
                        "A newly created directory collided with an existing lease.",
                        stage=stage,
                        cleanup_safe=False,
                    )
                created_lease = RetainedDirectoryLease(
                    handle=handle,
                    identity=identity,
                    volume_serial=volume_serial,
                    file_index=file_index,
                    deletable=True,
                    owned=True,
                )
                _DIRECTORY_LEASES[child_key] = created_lease
                _PENDING_DIRECTORY_CREATIONS[child_key] = (
                    child,
                    identity,
                    absolute_parent,
                    parent_identity,
                )
                registered = True
                retained_lease = _transition_directory_lease(
                    child,
                    created_lease,
                    deletable=False,
                    stage=stage,
                )
                handle = retained_lease.handle
                return child, identity
        except BaseException:
            if registered:
                rollback_failed = False
                try:
                    _delete_bound_entry(
                        child,
                        expected_file=None,
                        expected_directory=identity,
                        parent=absolute_parent,
                        parent_identity=parent_identity,
                    )
                except BaseException:
                    rollback_failed = True
                _PENDING_DIRECTORY_CREATIONS.pop(child_key, None)
                if rollback_failed or os.path.lexists(child):
                    _fail(
                        "DIRECTORY_CREATE_ROLLBACK_UNCERTAIN",
                        "A failed atomic directory creation could not prove exact rollback.",
                        stage=stage,
                        cleanup_safe=False,
                    )
            raise
        finally:
            if handle is not None and not registered:
                cleanup_failed = False
                try:
                    with _defer_sigint_during_native_transition():
                        _set_handle_delete_disposition(handle, enabled=True, stage=stage)
                        _close_directory_handle(handle, stage=stage)
                        handle = None
                except BaseException:
                    cleanup_failed = True
                if cleanup_failed:
                    _fail(
                        "DIRECTORY_CREATE_ROLLBACK_UNCERTAIN",
                        "A failed atomic directory creation could not prove exact rollback.",
                        stage=stage,
                        cleanup_safe=False,
                    )


def _acknowledge_directory_creation(path: Path, identity: DirectoryIdentity, *, stage: str) -> None:
    """Transfer one exact newly created directory to its immediate caller."""
    absolute = Path(os.path.abspath(path))
    try:
        absolute.relative_to(EXPECTED_ROOT)
    except ValueError:
        # Unit-test layouts deliberately use an isolated temporary root.  That
        # branch has no governed lease registry and is cleaned by exact
        # pathname identity through the existing test-only delete path.
        return
    key = os.path.normcase(str(absolute))
    with _DIRECTORY_LEASE_GUARD:
        pending = _PENDING_DIRECTORY_CREATIONS.get(key)
        retained = _DIRECTORY_LEASES.get(key)
        if (
            pending is None
            or pending[1] != identity
            or retained is None
            or retained.identity != identity
            or not retained.owned
        ):
            _fail(
                "DIRECTORY_CREATION_TRANSFER_FAILED",
                "A newly created directory could not be transferred exactly.",
                stage=stage,
                cleanup_safe=False,
            )
        del _PENDING_DIRECTORY_CREATIONS[key]


def _release_directory_lease(path: Path, expected: DirectoryIdentity, *, stage: str) -> None:
    absolute = Path(os.path.abspath(path))
    try:
        absolute.relative_to(EXPECTED_ROOT)
    except ValueError:
        return
    key = os.path.normcase(str(absolute))
    with _DIRECTORY_LEASE_GUARD:
        retained = _DIRECTORY_LEASES.get(key)
        if retained is None or retained.identity != expected:
            _fail(
                "DIRECTORY_LEASE_RELEASE_UNBOUND",
                "Cleanup could not bind the directory lease to its exact target.",
                stage=stage,
                cleanup_safe=False,
            )
        attributes, volume_serial, file_index = _directory_handle_information(
            retained.handle,
            stage=stage,
        )
        try:
            current = absolute.lstat()
        except OSError:
            _fail(
                "DIRECTORY_LEASE_RELEASE_DRIFT",
                "A cleanup directory became unavailable before lease release.",
                stage=stage,
                cleanup_safe=False,
            )
        if (
            attributes & 0x00000400
            or not attributes & 0x00000010
            or _is_reparse(current)
            or not stat.S_ISDIR(current.st_mode)
            or DirectoryIdentity(current.st_dev, current.st_ino) != expected
            or volume_serial != retained.volume_serial
            or file_index != retained.file_index
            or (current.st_dev and volume_serial != current.st_dev)
            or (current.st_ino and file_index != current.st_ino)
        ):
            _fail(
                "DIRECTORY_LEASE_RELEASE_DRIFT",
                "Cleanup refused to release a changed directory lease.",
                stage=stage,
                cleanup_safe=False,
            )
        _close_directory_handle(retained.handle, stage=stage)
        del _DIRECTORY_LEASES[key]


def _close_all_directory_leases() -> dict[str, object]:
    """Close every retained handle, preserving failed entries for recovery."""
    if os.name != "nt":
        return {
            "status": "NOT_APPLICABLE_NON_WINDOWS",
            "retained_closed": 0,
            "auxiliary_closed": 0,
        }
    import ctypes
    from ctypes import wintypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL
    retained_closed = 0
    auxiliary_closed = 0
    failures: list[str] = []
    with _defer_sigint_during_native_transition(), _DIRECTORY_LEASE_GUARD:
        for key in reversed(tuple(_DIRECTORY_LEASES)):
            lease = _DIRECTORY_LEASES[key]
            if kernel32.CloseHandle(wintypes.HANDLE(lease.handle)):
                del _DIRECTORY_LEASES[key]
                retained_closed += 1
            else:
                failures.append(f"retained:{key}")
        retained_auxiliary: list[int] = []
        for handle in reversed(_AUXILIARY_DIRECTORY_HANDLES):
            if kernel32.CloseHandle(wintypes.HANDLE(handle)):
                auxiliary_closed += 1
            else:
                retained_auxiliary.append(handle)
                failures.append("auxiliary")
        _AUXILIARY_DIRECTORY_HANDLES[:] = reversed(retained_auxiliary)
        if _PENDING_DIRECTORY_CREATIONS:
            failures.append("pending_directory_creation")
    if failures:
        _fail(
            "DIRECTORY_LEASE_FINALIZATION_FAILED",
            "Retained directory resources could not be released exactly.",
            stage="DIRECTORY_LEASE_FINALIZATION",
            cleanup_safe=False,
        )
    return {
        "status": "COMPLETE",
        "retained_closed": retained_closed,
        "auxiliary_closed": auxiliary_closed,
    }


def _require_same_directory(path: Path, expected: DirectoryIdentity, *, stage: str) -> None:
    if _directory_identity(path, stage=stage) != expected:
        _fail("DIRECTORY_IDENTITY_DRIFT", "A governed directory identity changed.", stage=stage)


def _assert_no_reparse_chain(root: Path, candidate: Path, *, leaf_may_be_absent: bool) -> None:
    root_absolute = Path(os.path.abspath(root))
    candidate_absolute = Path(os.path.abspath(candidate))
    try:
        relative = candidate_absolute.relative_to(root_absolute)
    except ValueError:
        _fail("PATH_ESCAPE", "A governed path escaped its root.", stage="PATH")
    cursor = root_absolute
    try:
        root_details = cursor.lstat()
    except OSError:
        _fail("ROOT_METADATA_UNAVAILABLE", "Root metadata is unavailable.", stage="PATH")
    if _is_reparse(root_details) or not stat.S_ISDIR(root_details.st_mode):
        _fail("ROOT_NOT_DIRECT_DIRECTORY", "The root is not a direct directory.", stage="PATH")
    _directory_identity(root_absolute, stage="PATH")
    for index, part in enumerate(relative.parts):
        if part in {"", ".", ".."} or ":" in part:
            _fail("UNSAFE_PATH_COMPONENT", "A governed path component is unsafe.", stage="PATH")
        cursor /= part
        try:
            details = cursor.lstat()
        except FileNotFoundError:
            if leaf_may_be_absent:
                return
            _fail("PATH_ABSENT", "A required governed path is absent.", stage="PATH")
        except OSError:
            _fail(
                "PATH_METADATA_UNAVAILABLE", "Governed path metadata is unavailable.", stage="PATH"
            )
        if _is_reparse(details):
            _fail("REPARSE_PATH_REJECTED", "Reparse traversal is prohibited.", stage="PATH")
        is_directory = stat.S_ISDIR(details.st_mode)
        if index < len(relative.parts) - 1 and not is_directory:
            _fail(
                "PATH_ANCESTOR_NOT_DIRECTORY",
                "A governed ancestor is not a directory.",
                stage="PATH",
            )
        if is_directory:
            _directory_identity(cursor, stage="PATH")


def _open_bound_file(
    path: Path,
    root: Path,
    *,
    maximum: int,
    stage: str,
) -> tuple[BinaryIO, os.stat_result]:
    """Open one exact no-follow file and deny concurrent write/delete access."""
    _assert_no_reparse_chain(root, path, leaf_may_be_absent=False)
    if os.name != "nt":
        _fail(
            "WINDOWS_BOUND_FILE_REQUIRED",
            "Governed files require exact Windows handle binding.",
            stage=stage,
        )
    import ctypes
    import msvcrt
    from ctypes import wintypes

    class ByHandleFileInformation(ctypes.Structure):
        _fields_ = [
            ("dwFileAttributes", wintypes.DWORD),
            ("ftCreationTime", wintypes.FILETIME),
            ("ftLastAccessTime", wintypes.FILETIME),
            ("ftLastWriteTime", wintypes.FILETIME),
            ("dwVolumeSerialNumber", wintypes.DWORD),
            ("nFileSizeHigh", wintypes.DWORD),
            ("nFileSizeLow", wintypes.DWORD),
            ("nNumberOfLinks", wintypes.DWORD),
            ("nFileIndexHigh", wintypes.DWORD),
            ("nFileIndexLow", wintypes.DWORD),
        ]

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateFileW.argtypes = [
        wintypes.LPCWSTR,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.LPVOID,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.HANDLE,
    ]
    kernel32.CreateFileW.restype = wintypes.HANDLE
    kernel32.GetFileInformationByHandle.argtypes = [
        wintypes.HANDLE,
        ctypes.POINTER(ByHandleFileInformation),
    ]
    kernel32.GetFileInformationByHandle.restype = wintypes.BOOL
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL
    try:
        before = path.lstat()
        if _is_reparse(before) or not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
            _fail(
                "FILE_NOT_DIRECT_REGULAR", "A governed file is not direct and regular.", stage=stage
            )
        if before.st_size < 0 or before.st_size > maximum:
            _fail("FILE_SIZE_REJECTED", "A governed file exceeds its byte bound.", stage=stage)
    except OSError:
        _fail("FILE_OPEN_FAILED", "A governed file could not be inspected.", stage=stage)
    native_handle: int | None = None
    transferred = False
    descriptor: int | None = None
    bound_file: BinaryIO | None = None
    completed = False
    try:
        with _defer_sigint_during_native_transition():
            raw_handle = kernel32.CreateFileW(
                str(path),
                0x80000000,
                0x00000001,
                None,
                3,
                0x00200000 | 0x08000000,
                None,
            )
            invalid_handle = ctypes.c_void_p(-1).value
            handle_value = getattr(raw_handle, "value", raw_handle)
            if handle_value in {None, 0, invalid_handle}:
                _fail(
                    "FILE_BOUND_OPEN_FAILED",
                    "A governed file could not be opened without following aliases.",
                    stage=stage,
                )
            native_handle = int(handle_value)
            information = ByHandleFileInformation()
            if not kernel32.GetFileInformationByHandle(
                wintypes.HANDLE(native_handle), ctypes.byref(information)
            ):
                _fail(
                    "FILE_BOUND_IDENTITY_FAILED",
                    "A governed file handle identity is unavailable.",
                    stage=stage,
                )
            file_index = (int(information.nFileIndexHigh) << 32) | int(information.nFileIndexLow)
            file_size = (int(information.nFileSizeHigh) << 32) | int(information.nFileSizeLow)
            after = path.lstat()
            if (
                information.dwFileAttributes & 0x00000400
                or information.dwFileAttributes & 0x00000010
                or information.nNumberOfLinks != 1
                or _is_reparse(after)
                or not stat.S_ISREG(after.st_mode)
                or after.st_nlink != 1
                or DirectoryIdentity(before.st_dev, before.st_ino)
                != DirectoryIdentity(after.st_dev, after.st_ino)
                or (before.st_dev and information.dwVolumeSerialNumber != before.st_dev)
                or (after.st_dev and information.dwVolumeSerialNumber != after.st_dev)
                or (before.st_ino and file_index != before.st_ino)
                or (after.st_ino and file_index != after.st_ino)
                or file_size != before.st_size
                or file_size != after.st_size
            ):
                _fail(
                    "FILE_BOUND_IDENTITY_DRIFT",
                    "A governed file changed before bound use.",
                    stage=stage,
                )
            descriptor = msvcrt.open_osfhandle(
                native_handle,
                os.O_RDONLY | getattr(os, "O_BINARY", 0),
            )
            transferred = True
            native_handle = None
            try:
                bound_file = os.fdopen(descriptor, "rb", closefd=True)
                descriptor = None
            except BaseException:
                if descriptor is not None:
                    os.close(descriptor)
                    descriptor = None
                raise
            opened = os.fstat(bound_file.fileno())
            if (
                DirectoryIdentity(opened.st_dev, opened.st_ino)
                != DirectoryIdentity(before.st_dev, before.st_ino)
                or opened.st_size != before.st_size
            ):
                _fail(
                    "FILE_BOUND_IDENTITY_DRIFT",
                    "A governed file descriptor changed before bound use.",
                    stage=stage,
                )
        if bound_file is None:
            _fail(
                "FILE_BOUND_OPEN_FAILED",
                "A governed file handle was not transferred safely.",
                stage=stage,
            )
        completed = True
        return bound_file, before
    except BaseException:
        completed = False
        raise
    finally:
        if not completed and bound_file is not None:
            with contextlib.suppress(OSError):
                bound_file.close()
        elif not completed and descriptor is not None:
            with contextlib.suppress(OSError):
                os.close(descriptor)
        elif not transferred and native_handle is not None:
            kernel32.CloseHandle(wintypes.HANDLE(native_handle))


def _read_direct_file(
    path: Path,
    root: Path,
    *,
    maximum: int,
    stage: str,
    expected_identity: os.stat_result | None = None,
) -> bytes:
    handle: BinaryIO | None = None
    before: os.stat_result | None = None
    try:
        with _defer_sigint_during_native_transition():
            handle, before = _open_bound_file(path, root, maximum=maximum, stage=stage)
        if handle is None or before is None:
            _fail(
                "FILE_BOUND_OPEN_FAILED",
                "A governed file handle was not transferred safely.",
                stage=stage,
            )
        if expected_identity is not None and _cleanup_entry_identity(
            before
        ) != _cleanup_entry_identity(expected_identity):
            _fail("FILE_IDENTITY_DRIFT", "A governed file changed before bound read.", stage=stage)
        try:
            opened = os.fstat(handle.fileno())
            payload = handle.read(maximum + 1)
            final_open = os.fstat(handle.fileno())
            after = path.lstat()
        except ReproductionError:
            raise
        except OSError:
            _fail("FILE_READ_FAILED", "A governed file could not be read.", stage=stage)
    finally:
        if handle is not None:
            with _defer_sigint_during_native_transition(), contextlib.suppress(OSError):
                handle.close()
    if before is None:
        _fail("FILE_BOUND_OPEN_FAILED", "A governed file identity is unavailable.", stage=stage)
    if len(payload) > maximum:
        _fail("FILE_SIZE_REJECTED", "A governed file exceeds its byte bound.", stage=stage)
    identity_before = (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
    identity_opened = (opened.st_dev, opened.st_ino, opened.st_size, opened.st_mtime_ns)
    identity_final_open = (
        final_open.st_dev,
        final_open.st_ino,
        final_open.st_size,
        final_open.st_mtime_ns,
    )
    identity_after = (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)
    if (
        identity_before != identity_opened
        or identity_before != identity_final_open
        or identity_before != identity_after
        or len(payload) != after.st_size
    ):
        _fail("FILE_IDENTITY_DRIFT", "A governed file changed while read.", stage=stage)
    return payload


def _verify_file_identity(
    root: Path,
    relative: PurePosixPath,
    *,
    expected_bytes: int | None,
    expected_sha256: str,
    maximum: int,
    stage: str,
) -> bytes:
    payload = _read_direct_file(
        _path_from_relative(root, relative), root, maximum=maximum, stage=stage
    )
    if expected_bytes is not None and len(payload) != expected_bytes:
        _fail("FILE_BYTE_COUNT_MISMATCH", "A governed file byte count drifted.", stage=stage)
    if _sha256(payload) != expected_sha256:
        _fail("FILE_HASH_MISMATCH", "A governed file hash drifted.", stage=stage)
    return payload


def _create_directories(root: Path, relative: PurePosixPath) -> Path:
    cursor = root
    _directory_identity(cursor, stage="LAYOUT")
    for part in relative.parts:
        child = cursor / part
        if os.path.lexists(child):
            _directory_identity(child, stage="LAYOUT")
            cursor = child
            continue
        reservation = CapacityReservationOwnership()
        try:
            _reserve_application_directory(
                child,
                stage="LAYOUT",
                ownership=reservation,
            )
            with _defer_sigint_during_native_transition():
                created = _create_retained_directory(cursor, part, stage="LAYOUT")
                if created is None:
                    _directory_identity(child, stage="LAYOUT")
                    cursor = child
                    continue
                cursor, created_identity = created
                _acknowledge_directory_creation(cursor, created_identity, stage="LAYOUT")
        except BaseException as exc:
            if reservation.committed and not os.path.lexists(child):
                try:
                    _rollback_application_directory_reservation(
                        child,
                        reservation,
                        stage="LAYOUT",
                    )
                except BaseException as rollback_exc:
                    exc.add_note(
                        "An exact directory capacity reservation rollback failed: "
                        f"{type(rollback_exc).__name__}."
                    )
            raise
    return cursor


def _create_owned_directory(
    parent: Path,
    name: str,
    *,
    ownership: OwnedDirectoryOwnership | None = None,
) -> tuple[Path, DirectoryIdentity]:
    if not name or name in {".", ".."} or any(char in name for char in r'\/:*?"<>|'):
        _fail("UNSAFE_DIRECTORY_NAME", "An owned directory name is unsafe.", stage="LAYOUT")
    parent_identity = _directory_identity(parent, stage="LAYOUT")
    path = parent / name
    if os.path.lexists(path):
        _fail("OUTPUT_COLLISION", "A create-once run path already exists.", stage="LAYOUT")
    reservation = CapacityReservationOwnership()
    identity: DirectoryIdentity | None = None
    try:
        _reserve_application_directory(
            path,
            stage="LAYOUT",
            ownership=reservation,
        )
        with _defer_sigint_during_native_transition():
            created = _create_retained_directory(parent, name, stage="LAYOUT")
            if created is None:
                _fail("OUTPUT_COLLISION", "A create-once run path already exists.", stage="LAYOUT")
            path, identity = created
            _acknowledge_directory_creation(path, identity, stage="LAYOUT")
        if identity is None:
            _fail(
                "DIRECTORY_CREATE_IDENTITY_MISSING",
                "An owned directory has no retained identity.",
                stage="LAYOUT",
                cleanup_safe=False,
            )
        _require_same_directory(parent, parent_identity, stage="LAYOUT")
        with _defer_sigint_during_native_transition():
            if ownership is not None:
                ownership.path = path
                ownership.identity = identity
            return path, identity
    except BaseException as exc:
        if identity is not None and os.path.lexists(path):
            try:
                _require_same_directory(parent, parent_identity, stage="LAYOUT")
                _delete_bound_entry(
                    path,
                    expected_file=None,
                    expected_directory=identity,
                    parent=parent,
                    parent_identity=parent_identity,
                )
            except BaseException:
                _fail(
                    "RUN_LAYOUT_CLEANUP_FAILED",
                    "A partially created directory could not be removed safely.",
                    stage="LAYOUT",
                    cleanup_safe=False,
                )
        if reservation.committed and not os.path.lexists(path):
            try:
                _rollback_application_directory_reservation(
                    path,
                    reservation,
                    stage="LAYOUT",
                )
            except BaseException as rollback_exc:
                exc.add_note(
                    "An exact owned-directory capacity reservation rollback failed: "
                    f"{type(rollback_exc).__name__}."
                )
        raise


@contextlib.contextmanager
def _retain_worker_directory_creations(boundary: Path) -> Iterator[None]:
    """Route worker mkdir calls through atomic handle-relative creation."""
    boundary = Path(os.path.abspath(boundary))
    try:
        boundary.relative_to(EXPECTED_ROOT)
    except ValueError:
        _fail(
            "WORKER_MKDIR_BOUNDARY_INVALID",
            "The worker directory-creation boundary escaped the authorized root.",
            stage="WORKER_PATH",
            cleanup_safe=False,
        )
    _assert_no_reparse_chain(EXPECTED_ROOT, boundary, leaf_may_be_absent=False)
    if os.mkdir is not _ORIGINAL_OS_MKDIR:
        _fail(
            "WORKER_MKDIR_GUARD_INVALID",
            "The governed worker directory-creation guard could not be installed exactly.",
            stage="WORKER_PATH",
            cleanup_safe=False,
        )

    def retained_mkdir(
        path: str | os.PathLike[str],
        mode: int = 0o777,
        *,
        dir_fd: int | None = None,
    ) -> None:
        del mode
        if dir_fd is not None:
            _fail(
                "WORKER_DIR_FD_REJECTED",
                "Handle-relative Python mkdir calls are not permitted in the worker.",
                stage="WORKER_PATH",
            )
        absolute = Path(os.path.abspath(path))
        try:
            absolute.relative_to(boundary)
        except ValueError:
            _fail(
                "WORKER_DIRECTORY_ESCAPE",
                "A worker directory creation escaped its disposable project root.",
                stage="WORKER_PATH",
                cleanup_safe=False,
            )
        _assert_no_reparse_chain(EXPECTED_ROOT, absolute.parent, leaf_may_be_absent=False)
        reservation = CapacityReservationOwnership()
        try:
            _reserve_application_directory(
                absolute,
                stage="WORKER_PATH",
                ownership=reservation,
            )
            with _defer_sigint_during_native_transition():
                created = _create_retained_directory(
                    absolute.parent,
                    absolute.name,
                    stage="WORKER_PATH",
                )
                if created is None:
                    raise FileExistsError(
                        183,
                        "A worker directory already exists.",
                        str(absolute),
                    )
                created_path, created_identity = created
                _acknowledge_directory_creation(
                    created_path,
                    created_identity,
                    stage="WORKER_PATH",
                )
        except BaseException as exc:
            if reservation.committed and not os.path.lexists(absolute):
                try:
                    _rollback_application_directory_reservation(
                        absolute,
                        reservation,
                        stage="WORKER_PATH",
                    )
                except BaseException as rollback_exc:
                    exc.add_note(
                        "An exact worker-directory capacity reservation rollback failed: "
                        f"{type(rollback_exc).__name__}."
                    )
            raise

    setattr(os, "mkdir", retained_mkdir)  # noqa: B010
    try:
        yield
    finally:
        setattr(os, "mkdir", _ORIGINAL_OS_MKDIR)  # noqa: B010


def _create_bound_new_file(
    path: Path,
    root: Path,
    *,
    stage: str,
) -> tuple[BinaryIO, os.stat_result]:
    """Create one file and retain its exact read/write/delete-capable handle."""
    _assert_no_reparse_chain(root, path.parent, leaf_may_be_absent=False)
    if os.path.lexists(path):
        _fail("OUTPUT_COLLISION", "A create-once evidence path already exists.", stage=stage)
    try:
        path.relative_to(EXPECTED_ROOT)
    except ValueError:
        try:
            handle = path.open("x+b")
            return handle, os.fstat(handle.fileno())
        except FileExistsError:
            _fail("OUTPUT_COLLISION", "A create-once evidence path already exists.", stage=stage)
        except OSError:
            _fail("EVIDENCE_WRITE_FAILED", "Create-once evidence could not be opened.", stage=stage)
    if os.name != "nt":
        _fail(
            "WINDOWS_BOUND_FILE_REQUIRED",
            "Governed create-once files require an exact Windows handle.",
            stage=stage,
            cleanup_safe=False,
        )
    import ctypes
    import msvcrt
    from ctypes import wintypes

    class ByHandleFileInformation(ctypes.Structure):
        _fields_ = [
            ("dwFileAttributes", wintypes.DWORD),
            ("ftCreationTime", wintypes.FILETIME),
            ("ftLastAccessTime", wintypes.FILETIME),
            ("ftLastWriteTime", wintypes.FILETIME),
            ("dwVolumeSerialNumber", wintypes.DWORD),
            ("nFileSizeHigh", wintypes.DWORD),
            ("nFileSizeLow", wintypes.DWORD),
            ("nNumberOfLinks", wintypes.DWORD),
            ("nFileIndexHigh", wintypes.DWORD),
            ("nFileIndexLow", wintypes.DWORD),
        ]

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateFileW.argtypes = [
        wintypes.LPCWSTR,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.LPVOID,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.HANDLE,
    ]
    kernel32.CreateFileW.restype = wintypes.HANDLE
    kernel32.GetFileInformationByHandle.argtypes = [
        wintypes.HANDLE,
        ctypes.POINTER(ByHandleFileInformation),
    ]
    kernel32.GetFileInformationByHandle.restype = wintypes.BOOL
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL
    native_handle: int | None = None
    transferred = False
    descriptor: int | None = None
    bound_file: BinaryIO | None = None
    completed = False
    try:
        with _defer_sigint_during_native_transition():
            raw_handle = kernel32.CreateFileW(
                str(path),
                0x80000000 | 0x40000000 | 0x00100000 | 0x00010000 | 0x00000080,
                0x00000001,
                None,
                1,
                0x00200000,
                None,
            )
            invalid_handle = ctypes.c_void_p(-1).value
            handle_value = getattr(raw_handle, "value", raw_handle)
            if handle_value in {None, 0, invalid_handle}:
                error = ctypes.get_last_error()
                if error in {80, 183}:
                    _fail(
                        "OUTPUT_COLLISION",
                        "A create-once evidence path already exists.",
                        stage=stage,
                    )
                _fail(
                    "EVIDENCE_BOUND_CREATE_FAILED",
                    "Create-once evidence could not be opened exactly.",
                    stage=stage,
                    cleanup_safe=False,
                )
            native_handle = int(handle_value)
            information = ByHandleFileInformation()
            if not kernel32.GetFileInformationByHandle(
                wintypes.HANDLE(native_handle), ctypes.byref(information)
            ):
                _fail(
                    "EVIDENCE_BOUND_IDENTITY_FAILED",
                    "Create-once evidence has no exact handle identity.",
                    stage=stage,
                    cleanup_safe=False,
                )
            current = path.lstat()
            file_index = (int(information.nFileIndexHigh) << 32) | int(information.nFileIndexLow)
            if (
                information.dwFileAttributes & 0x00000400
                or information.dwFileAttributes & 0x00000010
                or information.nNumberOfLinks != 1
                or _is_reparse(current)
                or not stat.S_ISREG(current.st_mode)
                or current.st_nlink != 1
                or (current.st_dev and information.dwVolumeSerialNumber != current.st_dev)
                or (current.st_ino and file_index != current.st_ino)
            ):
                _fail(
                    "EVIDENCE_BOUND_IDENTITY_DRIFT",
                    "Create-once evidence changed before bound use.",
                    stage=stage,
                    cleanup_safe=False,
                )
            descriptor = msvcrt.open_osfhandle(
                native_handle,
                os.O_RDWR | getattr(os, "O_BINARY", 0),
            )
            transferred = True
            native_handle = None
            bound_file = os.fdopen(descriptor, "r+b", closefd=True)
            descriptor = None
            opened = os.fstat(bound_file.fileno())
            if (
                DirectoryIdentity(opened.st_dev, opened.st_ino)
                != DirectoryIdentity(current.st_dev, current.st_ino)
                or opened.st_nlink != 1
            ):
                _fail(
                    "EVIDENCE_BOUND_IDENTITY_DRIFT",
                    "Create-once evidence descriptor identity drifted.",
                    stage=stage,
                    cleanup_safe=False,
                )
        if bound_file is None:
            _fail(
                "EVIDENCE_BOUND_CREATE_FAILED",
                "Create-once evidence ownership was not transferred safely.",
                stage=stage,
                cleanup_safe=False,
            )
        completed = True
        return bound_file, opened
    except BaseException:
        completed = False
        raise
    finally:
        if not completed:
            cleanup_failed = False
            cleanup_handle: int | None = native_handle
            try:
                if bound_file is not None:
                    cleanup_handle = msvcrt.get_osfhandle(bound_file.fileno())
                elif descriptor is not None:
                    cleanup_handle = msvcrt.get_osfhandle(descriptor)
                if cleanup_handle is not None:
                    with _defer_sigint_during_native_transition():
                        try:
                            _set_handle_delete_disposition(
                                cleanup_handle,
                                enabled=True,
                                stage=stage,
                            )
                        finally:
                            if bound_file is not None:
                                bound_file.close()
                                bound_file = None
                            elif descriptor is not None:
                                os.close(descriptor)
                                descriptor = None
                            elif not transferred:
                                if not kernel32.CloseHandle(wintypes.HANDLE(cleanup_handle)):
                                    cleanup_failed = True
                                native_handle = None
            except BaseException:
                cleanup_failed = True
            if cleanup_failed or os.path.lexists(path):
                _fail(
                    "EVIDENCE_CREATE_ROLLBACK_UNCERTAIN",
                    "A failed create-once file could not prove exact rollback.",
                    stage=stage,
                    cleanup_safe=False,
                )


def _write_new(
    path: Path,
    payload: bytes,
    root: Path,
    *,
    stage: str,
    reservation_ownership: CapacityReservationOwnership | None = None,
) -> str:
    reservation = reservation_ownership or CapacityReservationOwnership()
    governed = False
    try:
        path.relative_to(EXPECTED_ROOT)
        governed = True
    except ValueError:
        pass
    handle: BinaryIO | None = None
    created: os.stat_result | None = None
    try:
        _reserve_application_file(
            path,
            len(payload),
            stage=stage,
            ownership=reservation,
        )
        with _defer_sigint_during_native_transition():
            handle, created = _create_bound_new_file(path, root, stage=stage)
        if handle is None or created is None:
            _fail(
                "EVIDENCE_BOUND_CREATE_FAILED",
                "Create-once evidence ownership was not transferred safely.",
                stage=stage,
                cleanup_safe=False,
            )
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())
        handle.seek(0)
        observed = handle.read(len(payload) + 1)
        final_open = os.fstat(handle.fileno())
        final_path = path.lstat()
        if (
            observed != payload
            or DirectoryIdentity(created.st_dev, created.st_ino)
            != DirectoryIdentity(final_open.st_dev, final_open.st_ino)
            or DirectoryIdentity(created.st_dev, created.st_ino)
            != DirectoryIdentity(final_path.st_dev, final_path.st_ino)
            or final_open.st_size != len(payload)
            or final_path.st_size != len(payload)
            or final_open.st_nlink != 1
            or final_path.st_nlink != 1
            or _is_reparse(final_path)
        ):
            _fail("EVIDENCE_WRITE_DRIFT", "Written evidence drifted.", stage=stage)
    except BaseException as exc:
        if handle is None or created is None:
            if reservation.committed and not os.path.lexists(path):
                try:
                    _rollback_application_file_reservation(
                        path,
                        len(payload),
                        reservation,
                        stage=stage,
                    )
                except BaseException as rollback_exc:
                    exc.add_note(
                        "An exact file capacity reservation rollback failed: "
                        f"{type(rollback_exc).__name__}."
                    )
            raise
        cleanup_failed = False
        if governed:
            import msvcrt

            try:
                _set_handle_delete_disposition(
                    msvcrt.get_osfhandle(handle.fileno()), enabled=True, stage=stage
                )
            except BaseException:
                cleanup_failed = True
        try:
            handle.close()
        except BaseException:
            cleanup_failed = True
        if os.path.lexists(path):
            try:
                current = path.lstat()
                if (
                    _is_reparse(current)
                    or not stat.S_ISREG(current.st_mode)
                    or DirectoryIdentity(current.st_dev, current.st_ino)
                    != DirectoryIdentity(created.st_dev, created.st_ino)
                ):
                    cleanup_failed = True
                elif governed:
                    parent_identity = _directory_identity(path.parent, stage=stage)
                    _delete_bound_entry(
                        path,
                        expected_file=current,
                        expected_directory=None,
                        parent=path.parent,
                        parent_identity=parent_identity,
                    )
                else:
                    path.unlink()
            except BaseException:
                cleanup_failed = True
        if cleanup_failed:
            _fail(
                "EVIDENCE_WRITE_CLEANUP_UNCERTAIN",
                "Create-once evidence cleanup could not prove exact rollback.",
                stage=stage,
                cleanup_safe=False,
            )
        if reservation.committed and not os.path.lexists(path):
            try:
                _rollback_application_file_reservation(
                    path,
                    len(payload),
                    reservation,
                    stage=stage,
                )
            except BaseException as rollback_exc:
                exc.add_note(
                    "An exact file capacity reservation rollback failed: "
                    f"{type(rollback_exc).__name__}."
                )
        raise
    try:
        handle.close()
    except OSError:
        _fail(
            "EVIDENCE_CLOSE_FAILED",
            "Create-once evidence could not be closed safely.",
            stage=stage,
            cleanup_safe=False,
        )
    return _sha256(payload)


def _cleanup_entry_identity(details: os.stat_result) -> tuple[int, int, int, int, int, int, int]:
    return (
        details.st_dev,
        details.st_ino,
        details.st_mode,
        details.st_size,
        details.st_mtime_ns,
        details.st_nlink,
        int(getattr(details, "st_file_attributes", 0)),
    )


def _delete_bound_entry(
    path: Path,
    *,
    expected_file: os.stat_result | None,
    expected_directory: DirectoryIdentity | None,
    parent: Path,
    parent_identity: DirectoryIdentity,
) -> None:
    """Delete the exact opened Windows object, never a later pathname replacement."""
    if os.name != "nt":
        _fail(
            "WINDOWS_BOUND_DELETE_REQUIRED",
            "Cleanup requires handle-bound Windows deletion.",
            stage="CLEANUP",
            cleanup_safe=False,
        )
    import ctypes
    from ctypes import wintypes

    class ByHandleFileInformation(ctypes.Structure):
        _fields_ = [
            ("dwFileAttributes", wintypes.DWORD),
            ("ftCreationTime", wintypes.FILETIME),
            ("ftLastAccessTime", wintypes.FILETIME),
            ("ftLastWriteTime", wintypes.FILETIME),
            ("dwVolumeSerialNumber", wintypes.DWORD),
            ("nFileSizeHigh", wintypes.DWORD),
            ("nFileSizeLow", wintypes.DWORD),
            ("nNumberOfLinks", wintypes.DWORD),
            ("nFileIndexHigh", wintypes.DWORD),
            ("nFileIndexLow", wintypes.DWORD),
        ]

    class FileDispositionInformation(ctypes.Structure):
        _fields_ = [("DeleteFile", wintypes.BOOL)]

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateFileW.argtypes = [
        wintypes.LPCWSTR,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.LPVOID,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.HANDLE,
    ]
    kernel32.CreateFileW.restype = wintypes.HANDLE
    kernel32.GetFileInformationByHandle.argtypes = [
        wintypes.HANDLE,
        ctypes.POINTER(ByHandleFileInformation),
    ]
    kernel32.GetFileInformationByHandle.restype = wintypes.BOOL
    kernel32.SetFileInformationByHandle.argtypes = [
        wintypes.HANDLE,
        ctypes.c_int,
        wintypes.LPVOID,
        wintypes.DWORD,
    ]
    kernel32.SetFileInformationByHandle.restype = wintypes.BOOL
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL

    is_directory = expected_directory is not None
    if is_directory == (expected_file is not None):
        _fail(
            "CLEANUP_IDENTITY_INVALID",
            "Cleanup did not receive one exact entry identity.",
            stage="CLEANUP",
            cleanup_safe=False,
        )
    _require_same_directory(parent, parent_identity, stage="CLEANUP")
    governed_directory = False
    if expected_directory is not None:
        try:
            Path(os.path.abspath(path)).relative_to(EXPECTED_ROOT)
            governed_directory = True
        except ValueError:
            pass
    if expected_directory is not None and governed_directory:
        absolute = Path(os.path.abspath(path))
        key = os.path.normcase(str(absolute))
        with _DIRECTORY_LEASE_GUARD:
            retained = _DIRECTORY_LEASES.get(key)
            if retained is None or retained.identity != expected_directory or not retained.owned:
                _fail(
                    "CLEANUP_DELETE_LEASE_UNAVAILABLE",
                    "Cleanup lacks the exact delete-capable directory lease.",
                    stage="CLEANUP",
                    cleanup_safe=False,
                )
            if not retained.deletable:
                retained = _transition_directory_lease(
                    absolute,
                    retained,
                    deletable=True,
                    stage="CLEANUP",
                )
                _DIRECTORY_LEASES[key] = retained
            attributes, volume_serial, file_index = _directory_handle_information(
                retained.handle,
                stage="CLEANUP",
            )
            try:
                current_directory = absolute.lstat()
            except OSError:
                _fail(
                    "CLEANUP_IDENTITY_DRIFT",
                    "Cleanup directory identity became unavailable.",
                    stage="CLEANUP",
                    cleanup_safe=False,
                )
            _require_same_directory(parent, parent_identity, stage="CLEANUP")
            if (
                attributes & 0x00000400
                or not attributes & 0x00000010
                or _is_reparse(current_directory)
                or not stat.S_ISDIR(current_directory.st_mode)
                or DirectoryIdentity(current_directory.st_dev, current_directory.st_ino)
                != expected_directory
                or volume_serial != retained.volume_serial
                or file_index != retained.file_index
                or (current_directory.st_dev and volume_serial != current_directory.st_dev)
                or (current_directory.st_ino and file_index != current_directory.st_ino)
            ):
                _fail(
                    "CLEANUP_IDENTITY_DRIFT",
                    "Cleanup directory changed before exact-handle deletion.",
                    stage="CLEANUP",
                    cleanup_safe=False,
                )
            with _defer_sigint_during_native_transition():
                _set_handle_delete_disposition(retained.handle, enabled=True, stage="CLEANUP")
                _close_directory_handle(retained.handle, stage="CLEANUP")
                del _DIRECTORY_LEASES[key]
        _require_same_directory(parent, parent_identity, stage="CLEANUP")
        if os.path.lexists(path):
            _fail(
                "CLEANUP_DELETE_UNCERTAIN",
                "Cleanup could not prove the exact directory absent after deletion.",
                stage="CLEANUP",
                cleanup_safe=False,
            )
        return
    handle: wintypes.HANDLE | None = None
    try:
        with _defer_sigint_during_native_transition():
            flags = 0x00200000 | (0x02000000 if is_directory else 0)
            raw_handle = kernel32.CreateFileW(
                str(path),
                0x00010000 | 0x00000080,
                0x00000001,
                None,
                3,
                flags,
                None,
            )
            invalid_handle = ctypes.c_void_p(-1).value
            if raw_handle in {None, 0, invalid_handle}:
                _fail(
                    "CLEANUP_BOUND_OPEN_FAILED",
                    "Cleanup could not open the exact entry without write/delete sharing.",
                    stage="CLEANUP",
                    cleanup_safe=False,
                )
            handle = wintypes.HANDLE(raw_handle)
        if handle is None:
            _fail(
                "CLEANUP_BOUND_OPEN_FAILED",
                "Cleanup did not retain the exact opened entry.",
                stage="CLEANUP",
                cleanup_safe=False,
            )
        information = ByHandleFileInformation()
        if not kernel32.GetFileInformationByHandle(handle, ctypes.byref(information)):
            _fail(
                "CLEANUP_BOUND_IDENTITY_FAILED",
                "Cleanup could not inspect the exact opened entry.",
                stage="CLEANUP",
                cleanup_safe=False,
            )
        if information.dwFileAttributes & 0x00000400:
            _fail(
                "CLEANUP_REPARSE_REJECTED",
                "Cleanup found a reparse point at destructive use.",
                stage="CLEANUP",
                cleanup_safe=False,
            )
        opened_is_directory = bool(information.dwFileAttributes & 0x00000010)
        file_index = (int(information.nFileIndexHigh) << 32) | int(information.nFileIndexLow)
        if opened_is_directory != is_directory:
            _fail(
                "CLEANUP_IDENTITY_DRIFT",
                "Cleanup entry shape changed at destructive use.",
                stage="CLEANUP",
                cleanup_safe=False,
            )
        _require_same_directory(parent, parent_identity, stage="CLEANUP")
        current = path.lstat()
        if _is_reparse(current):
            _fail(
                "CLEANUP_IDENTITY_DRIFT",
                "Cleanup path changed at destructive use.",
                stage="CLEANUP",
                cleanup_safe=False,
            )
        if is_directory:
            if (
                expected_directory is None
                or DirectoryIdentity(current.st_dev, current.st_ino) != expected_directory
                or (current.st_ino and file_index != current.st_ino)
            ):
                _fail(
                    "CLEANUP_IDENTITY_DRIFT",
                    "Cleanup directory identity changed at destructive use.",
                    stage="CLEANUP",
                    cleanup_safe=False,
                )
        elif (
            expected_file is None
            or _cleanup_entry_identity(current) != _cleanup_entry_identity(expected_file)
            or (current.st_ino and file_index != current.st_ino)
            or information.nNumberOfLinks != expected_file.st_nlink
        ):
            _fail(
                "CLEANUP_IDENTITY_DRIFT",
                "Cleanup file identity changed at destructive use.",
                stage="CLEANUP",
                cleanup_safe=False,
            )
        disposition = FileDispositionInformation(True)
        if not kernel32.SetFileInformationByHandle(
            handle,
            4,
            ctypes.byref(disposition),
            ctypes.sizeof(disposition),
        ):
            _fail(
                "CLEANUP_BOUND_DELETE_FAILED",
                "Cleanup could not mark the exact opened entry for deletion.",
                stage="CLEANUP",
                cleanup_safe=False,
            )
    finally:
        if handle is not None:
            with _defer_sigint_during_native_transition():
                closed = bool(kernel32.CloseHandle(handle))
                handle = None
            if not closed:
                _fail(
                    "CLEANUP_BOUND_CLOSE_FAILED",
                    "Cleanup could not release the exact opened entry.",
                    stage="CLEANUP",
                    cleanup_safe=False,
                )
    _require_same_directory(parent, parent_identity, stage="CLEANUP")
    if os.path.lexists(path):
        _fail(
            "CLEANUP_DELETE_UNCERTAIN",
            "Cleanup could not prove the exact entry absent after bound deletion.",
            stage="CLEANUP",
            cleanup_safe=False,
        )


def _remove_owned_tree(
    path: Path,
    expected: DirectoryIdentity,
    root: Path,
    *,
    monotonic_deadline: float,
) -> None:
    _require_grace(monotonic_deadline, stage="CLEANUP")
    _assert_no_reparse_chain(root, path, leaf_may_be_absent=False)
    if _directory_identity(path, stage="CLEANUP", require_delete=True) != expected:
        _fail(
            "CLEANUP_IDENTITY_DRIFT",
            "Cleanup root identity changed before delete-capable retention.",
            stage="CLEANUP",
            cleanup_safe=False,
        )
    parent = path.parent
    parent_identity = _directory_identity(parent, stage="CLEANUP")
    removed_entries = 0

    def remove(
        directory: Path,
        directory_identity: DirectoryIdentity,
        governed_parent: Path,
        governed_parent_identity: DirectoryIdentity,
        depth: int,
    ) -> None:
        nonlocal removed_entries
        _require_grace(monotonic_deadline, stage="CLEANUP")
        if depth > MAX_CLEANUP_DEPTH:
            _fail(
                "CLEANUP_DEPTH_LIMIT",
                "Cleanup exceeded its governed depth bound.",
                stage="CLEANUP",
                cleanup_safe=False,
            )
        _require_same_directory(governed_parent, governed_parent_identity, stage="CLEANUP")
        _require_same_directory(directory, directory_identity, stage="CLEANUP")
        try:
            entries = os.scandir(directory)
        except OSError:
            _fail(
                "CLEANUP_ENUMERATION_FAILED",
                "Cleanup could not enumerate owned data.",
                stage="CLEANUP",
            )
        with entries:
            while True:
                _require_grace(monotonic_deadline, stage="CLEANUP")
                try:
                    entry = next(entries)
                except StopIteration:
                    break
                except OSError:
                    _fail(
                        "CLEANUP_ENUMERATION_FAILED",
                        "Cleanup could not enumerate owned data.",
                        stage="CLEANUP",
                    )
                removed_entries += 1
                if removed_entries > MAX_ARCHIVE_MEMBERS:
                    _fail(
                        "CLEANUP_MEMBER_LIMIT",
                        "Cleanup exceeded its governed member bound.",
                        stage="CLEANUP",
                        cleanup_safe=False,
                    )
                item = Path(entry.path)
                try:
                    details = entry.stat(follow_symlinks=False)
                except OSError:
                    _fail(
                        "CLEANUP_METADATA_FAILED",
                        "Cleanup metadata is unavailable.",
                        stage="CLEANUP",
                    )
                if _is_reparse(details):
                    _fail(
                        "CLEANUP_REPARSE_REJECTED",
                        "Cleanup found a reparse point.",
                        stage="CLEANUP",
                    )
                retained_identity = _cleanup_entry_identity(details)
                _require_same_directory(directory, directory_identity, stage="CLEANUP")
                try:
                    current = item.lstat()
                except OSError:
                    _fail(
                        "CLEANUP_IDENTITY_DRIFT",
                        "Cleanup found an entry identity change.",
                        stage="CLEANUP",
                        cleanup_safe=False,
                    )
                if _cleanup_entry_identity(current) != retained_identity or _is_reparse(current):
                    _fail(
                        "CLEANUP_IDENTITY_DRIFT",
                        "Cleanup found an entry identity change.",
                        stage="CLEANUP",
                        cleanup_safe=False,
                    )
                if stat.S_ISDIR(details.st_mode):
                    child_identity = _directory_identity(
                        item,
                        stage="CLEANUP",
                        require_delete=True,
                    )
                    if child_identity != DirectoryIdentity(details.st_dev, details.st_ino):
                        _fail(
                            "CLEANUP_IDENTITY_DRIFT",
                            "Cleanup child changed before its delete-capable lease was acquired.",
                            stage="CLEANUP",
                            cleanup_safe=False,
                        )
                    remove(item, child_identity, directory, directory_identity, depth + 1)
                    _require_same_directory(directory, directory_identity, stage="CLEANUP")
                elif stat.S_ISREG(details.st_mode) and details.st_nlink == 1:
                    try:
                        _require_same_directory(directory, directory_identity, stage="CLEANUP")
                        immediately_before = item.lstat()
                        if (
                            _is_reparse(immediately_before)
                            or _cleanup_entry_identity(immediately_before) != retained_identity
                        ):
                            _fail(
                                "CLEANUP_IDENTITY_DRIFT",
                                "Cleanup refused a changed file at destructive use.",
                                stage="CLEANUP",
                                cleanup_safe=False,
                            )
                        _delete_bound_entry(
                            item,
                            expected_file=immediately_before,
                            expected_directory=None,
                            parent=directory,
                            parent_identity=directory_identity,
                        )
                        _require_same_directory(directory, directory_identity, stage="CLEANUP")
                    except OSError:
                        _fail(
                            "CLEANUP_UNLINK_FAILED",
                            "Cleanup could not remove a file.",
                            stage="CLEANUP",
                        )
                else:
                    _fail(
                        "CLEANUP_FILE_REJECTED",
                        "Cleanup found a non-owned file shape.",
                        stage="CLEANUP",
                    )
        try:
            _require_grace(monotonic_deadline, stage="CLEANUP")
            _require_same_directory(governed_parent, governed_parent_identity, stage="CLEANUP")
            _require_same_directory(directory, directory_identity, stage="CLEANUP")
            _delete_bound_entry(
                directory,
                expected_file=None,
                expected_directory=directory_identity,
                parent=governed_parent,
                parent_identity=governed_parent_identity,
            )
            _require_same_directory(governed_parent, governed_parent_identity, stage="CLEANUP")
        except OSError:
            _fail("CLEANUP_RMDIR_FAILED", "Cleanup could not remove a directory.", stage="CLEANUP")

    remove(path, expected, parent, parent_identity, 0)
    _require_same_directory(parent, parent_identity, stage="CLEANUP")
    if os.path.lexists(path):
        _fail("CLEANUP_PARTIAL", "Cleanup left an owned directory present.", stage="CLEANUP")


class _StreamAccumulator:
    """Incrementally hash output while retaining only a fixed tail and optional body."""

    def __init__(self, *, hard_limit: int, retain_limit: int) -> None:
        self.hard_limit = hard_limit
        self.retain_limit = retain_limit
        self.total = 0
        self.digest = hashlib.sha256()
        self.tail = bytearray()
        self.complete: bytearray | None = bytearray()
        self.exceeded = False
        self.lock = threading.Lock()

    def next_read_size(self, maximum: int) -> int:
        """Allow bounded payload plus exactly one unretained overflow probe byte."""
        with self.lock:
            return min(maximum, max(1, self.hard_limit - self.total + 1))

    def add(self, block: bytes) -> None:
        with self.lock:
            remaining = max(0, self.hard_limit - self.total)
            accepted = block[:remaining]
            overflowed = len(block) > len(accepted)
            self.total += len(accepted)
            self.digest.update(accepted)
            self.tail.extend(accepted)
            if len(self.tail) > MAX_STREAM_TAIL_BYTES:
                del self.tail[:-MAX_STREAM_TAIL_BYTES]
            if self.complete is not None:
                if len(self.complete) + len(accepted) <= self.retain_limit:
                    self.complete.extend(accepted)
                else:
                    self.complete = None
            if overflowed:
                self.exceeded = True

    def result(self) -> StreamCapture:
        with self.lock:
            complete = None if self.complete is None else bytes(self.complete)
            return StreamCapture(
                total_bytes=self.total,
                sha256=self.digest.hexdigest().upper(),
                tail_base64=base64.b64encode(bytes(self.tail)).decode("ascii"),
                tail_bytes=len(self.tail),
                exceeded_limit=self.exceeded,
                complete_payload=complete,
            )


def _run_bounded_job(
    arguments: Sequence[str],
    *,
    cwd: Path,
    environment: Mapping[str, str],
    timeout_seconds: float,
    retain_stdout_bytes: int = MAX_WORKER_RESULT_BYTES,
    result_ownership: CommandResultOwnership | None = None,
    job_name: str | None = None,
) -> CommandResult:
    """Create one process atomically in a kill-on-close Windows Job Object."""
    command_started_at = datetime.now(UTC)
    command_started_monotonic = time.monotonic()
    if os.name != "nt":
        _fail("WINDOWS_JOB_OBJECT_REQUIRED", "A Windows Job Object is required.", stage="COMMAND")
    if not arguments or any(type(item) is not str or not item for item in arguments):
        _fail("COMMAND_ARGUMENTS_INVALID", "Command arguments are invalid.", stage="COMMAND")
    if any(
        "\x00" in item
        or any(ord(character) < 32 and character not in "\t\n\r" for character in item)
        for item in arguments
    ):
        _fail(
            "COMMAND_ARGUMENTS_AMBIGUOUS",
            "Command arguments contain a prohibited NUL or control character.",
            stage="COMMAND_ADMISSION",
        )
    if any(type(key) is not str or type(value) is not str for key, value in environment.items()):
        _fail(
            "COMMAND_ENVIRONMENT_INVALID",
            "The governed command environment is invalid.",
            stage="COMMAND",
        )
    if any(
        not key
        or "=" in key
        or "\x00" in key
        or "\x00" in value
        or any(ord(character) < 32 for character in key)
        or any(ord(character) < 32 and character not in "\t\n\r" for character in value)
        for key, value in environment.items()
    ):
        _fail(
            "COMMAND_ENVIRONMENT_AMBIGUOUS",
            "The governed environment contains an ambiguous name or value.",
            stage="COMMAND_ADMISSION",
        )
    _require_no_protected_references(
        {
            "arguments": list(arguments),
            "working_directory": cwd,
            "environment": dict(environment),
            "inherited_handles": "STDIO_ONLY_PLUS_ATOMIC_JOB_MEMBERSHIP",
            "job_name": job_name,
        },
        stage="COMMAND_ADMISSION",
    )
    if type(retain_stdout_bytes) is not int or not 0 <= retain_stdout_bytes <= MAX_STREAM_BYTES:
        _fail(
            "COMMAND_CAPTURE_BOUND_INVALID",
            "The governed capture bound is invalid.",
            stage="COMMAND",
        )
    if (
        isinstance(timeout_seconds, bool)
        or not isinstance(timeout_seconds, (int, float))
        or not 0 < timeout_seconds <= MAX_WHOLE_RUN_SECONDS
    ):
        _fail("COMMAND_TIMEOUT_INVALID", "The command timeout is invalid.", stage="COMMAND")
    if job_name is not None and (
        not isinstance(job_name, str)
        or not re.fullmatch(r"Local\\MRIE_PHASE3D_SYNTHETIC_[0-9a-f]{64}", job_name)
    ):
        _fail(
            "JOB_NAME_INVALID",
            "The governed Job Object name is invalid.",
            stage="COMMAND",
        )
    command_deadline = time.monotonic() + float(timeout_seconds)

    import ctypes
    from ctypes import wintypes

    class SecurityAttributes(ctypes.Structure):
        _fields_ = [
            ("nLength", wintypes.DWORD),
            ("lpSecurityDescriptor", wintypes.LPVOID),
            ("bInheritHandle", wintypes.BOOL),
        ]

    class StartupInfoW(ctypes.Structure):
        _fields_ = [
            ("cb", wintypes.DWORD),
            ("lpReserved", wintypes.LPWSTR),
            ("lpDesktop", wintypes.LPWSTR),
            ("lpTitle", wintypes.LPWSTR),
            ("dwX", wintypes.DWORD),
            ("dwY", wintypes.DWORD),
            ("dwXSize", wintypes.DWORD),
            ("dwYSize", wintypes.DWORD),
            ("dwXCountChars", wintypes.DWORD),
            ("dwYCountChars", wintypes.DWORD),
            ("dwFillAttribute", wintypes.DWORD),
            ("dwFlags", wintypes.DWORD),
            ("wShowWindow", wintypes.WORD),
            ("cbReserved2", wintypes.WORD),
            ("lpReserved2", ctypes.POINTER(wintypes.BYTE)),
            ("hStdInput", wintypes.HANDLE),
            ("hStdOutput", wintypes.HANDLE),
            ("hStdError", wintypes.HANDLE),
        ]

    class StartupInfoExW(ctypes.Structure):
        _fields_ = [("StartupInfo", StartupInfoW), ("lpAttributeList", wintypes.LPVOID)]

    class ProcessInformation(ctypes.Structure):
        _fields_ = [
            ("hProcess", wintypes.HANDLE),
            ("hThread", wintypes.HANDLE),
            ("dwProcessId", wintypes.DWORD),
            ("dwThreadId", wintypes.DWORD),
        ]

    class ByHandleFileInformation(ctypes.Structure):
        _fields_ = [
            ("dwFileAttributes", wintypes.DWORD),
            ("ftCreationTime", wintypes.FILETIME),
            ("ftLastAccessTime", wintypes.FILETIME),
            ("ftLastWriteTime", wintypes.FILETIME),
            ("dwVolumeSerialNumber", wintypes.DWORD),
            ("nFileSizeHigh", wintypes.DWORD),
            ("nFileSizeLow", wintypes.DWORD),
            ("nNumberOfLinks", wintypes.DWORD),
            ("nFileIndexHigh", wintypes.DWORD),
            ("nFileIndexLow", wintypes.DWORD),
        ]

    class IoCounters(ctypes.Structure):
        _fields_ = [
            (name, ctypes.c_ulonglong)
            for name in (
                "ReadOperationCount",
                "WriteOperationCount",
                "OtherOperationCount",
                "ReadTransferCount",
                "WriteTransferCount",
                "OtherTransferCount",
            )
        ]

    class BasicLimits(ctypes.Structure):
        _fields_ = [
            ("PerProcessUserTimeLimit", ctypes.c_longlong),
            ("PerJobUserTimeLimit", ctypes.c_longlong),
            ("LimitFlags", wintypes.DWORD),
            ("MinimumWorkingSetSize", ctypes.c_size_t),
            ("MaximumWorkingSetSize", ctypes.c_size_t),
            ("ActiveProcessLimit", wintypes.DWORD),
            ("Affinity", ctypes.c_size_t),
            ("PriorityClass", wintypes.DWORD),
            ("SchedulingClass", wintypes.DWORD),
        ]

    class ExtendedLimits(ctypes.Structure):
        _fields_ = [
            ("BasicLimitInformation", BasicLimits),
            ("IoInfo", IoCounters),
            ("ProcessMemoryLimit", ctypes.c_size_t),
            ("JobMemoryLimit", ctypes.c_size_t),
            ("PeakProcessMemoryUsed", ctypes.c_size_t),
            ("PeakJobMemoryUsed", ctypes.c_size_t),
        ]

    class Accounting(ctypes.Structure):
        _fields_ = [
            ("TotalUserTime", ctypes.c_longlong),
            ("TotalKernelTime", ctypes.c_longlong),
            ("ThisPeriodTotalUserTime", ctypes.c_longlong),
            ("ThisPeriodTotalKernelTime", ctypes.c_longlong),
            ("TotalPageFaultCount", wintypes.DWORD),
            ("TotalProcesses", wintypes.DWORD),
            ("ActiveProcesses", wintypes.DWORD),
            ("TotalTerminatedProcesses", wintypes.DWORD),
        ]

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
    kernel32.CreateJobObjectW.restype = wintypes.HANDLE
    kernel32.SetInformationJobObject.argtypes = [
        wintypes.HANDLE,
        ctypes.c_int,
        ctypes.c_void_p,
        wintypes.DWORD,
    ]
    kernel32.SetInformationJobObject.restype = wintypes.BOOL
    kernel32.IsProcessInJob.argtypes = [
        wintypes.HANDLE,
        wintypes.HANDLE,
        ctypes.POINTER(wintypes.BOOL),
    ]
    kernel32.IsProcessInJob.restype = wintypes.BOOL
    kernel32.TerminateJobObject.argtypes = [wintypes.HANDLE, wintypes.UINT]
    kernel32.TerminateJobObject.restype = wintypes.BOOL
    kernel32.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
    kernel32.TerminateProcess.restype = wintypes.BOOL
    kernel32.QueryInformationJobObject.argtypes = [
        wintypes.HANDLE,
        ctypes.c_int,
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.c_void_p,
    ]
    kernel32.QueryInformationJobObject.restype = wintypes.BOOL
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL
    kernel32.CreatePipe.argtypes = [
        ctypes.POINTER(wintypes.HANDLE),
        ctypes.POINTER(wintypes.HANDLE),
        ctypes.POINTER(SecurityAttributes),
        wintypes.DWORD,
    ]
    kernel32.CreatePipe.restype = wintypes.BOOL
    kernel32.SetHandleInformation.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.DWORD]
    kernel32.SetHandleInformation.restype = wintypes.BOOL
    kernel32.CreateFileW.argtypes = [
        wintypes.LPCWSTR,
        wintypes.DWORD,
        wintypes.DWORD,
        ctypes.POINTER(SecurityAttributes),
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.HANDLE,
    ]
    kernel32.CreateFileW.restype = wintypes.HANDLE
    kernel32.GetFileInformationByHandle.argtypes = [
        wintypes.HANDLE,
        ctypes.POINTER(ByHandleFileInformation),
    ]
    kernel32.GetFileInformationByHandle.restype = wintypes.BOOL
    kernel32.GetFileType.argtypes = [wintypes.HANDLE]
    kernel32.GetFileType.restype = wintypes.DWORD
    kernel32.InitializeProcThreadAttributeList.argtypes = [
        wintypes.LPVOID,
        wintypes.DWORD,
        wintypes.DWORD,
        ctypes.POINTER(ctypes.c_size_t),
    ]
    kernel32.InitializeProcThreadAttributeList.restype = wintypes.BOOL
    kernel32.UpdateProcThreadAttribute.argtypes = [
        wintypes.LPVOID,
        wintypes.DWORD,
        ctypes.c_size_t,
        wintypes.LPVOID,
        ctypes.c_size_t,
        wintypes.LPVOID,
        wintypes.LPVOID,
    ]
    kernel32.UpdateProcThreadAttribute.restype = wintypes.BOOL
    kernel32.DeleteProcThreadAttributeList.argtypes = [wintypes.LPVOID]
    kernel32.DeleteProcThreadAttributeList.restype = None
    kernel32.CreateProcessW.argtypes = [
        wintypes.LPCWSTR,
        wintypes.LPWSTR,
        wintypes.LPVOID,
        wintypes.LPVOID,
        wintypes.BOOL,
        wintypes.DWORD,
        wintypes.LPVOID,
        wintypes.LPCWSTR,
        ctypes.POINTER(StartupInfoExW),
        ctypes.POINTER(ProcessInformation),
    ]
    kernel32.CreateProcessW.restype = wintypes.BOOL
    kernel32.ResumeThread.argtypes = [wintypes.HANDLE]
    kernel32.ResumeThread.restype = wintypes.DWORD
    kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    kernel32.WaitForSingleObject.restype = wintypes.DWORD
    kernel32.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    kernel32.GetExitCodeProcess.restype = wintypes.BOOL
    kernel32.ReadFile.argtypes = [
        wintypes.HANDLE,
        wintypes.LPVOID,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),
        wintypes.LPVOID,
    ]
    kernel32.ReadFile.restype = wintypes.BOOL

    stdout_acc = _StreamAccumulator(hard_limit=MAX_STREAM_BYTES, retain_limit=retain_stdout_bytes)
    stderr_acc = _StreamAccumulator(hard_limit=MAX_STREAM_BYTES, retain_limit=0)
    termination_reason: str | None = None
    drain_failed = threading.Event()
    process_created = False
    process_information = ProcessInformation()
    invalid_handle_value = ctypes.c_void_p(-1).value
    stdin_handle = wintypes.HANDLE()
    stdout_read = wintypes.HANDLE()
    stdout_write = wintypes.HANDLE()
    stderr_read = wintypes.HANDLE()
    stderr_write = wintypes.HANDLE()
    executable_handle = wintypes.HANDLE()
    cwd_handle = wintypes.HANDLE()
    attribute_storage: ctypes.Array[ctypes.c_char] | None = None
    attribute_list: wintypes.LPVOID | None = None
    attribute_initialized = False
    stdout_thread: threading.Thread | None = None
    stderr_thread: threading.Thread | None = None
    job = wintypes.HANDLE()
    command_result: CommandResult | None = None
    job_membership_confirmed = False
    job_limits_confirmed = False
    inherited_handle_policy_confirmed = False
    native_release_failed = threading.Event()
    native_release_failures: list[str] = []
    atomic_job_assignment_configured = False
    invocation_identity: dict[str, object] = {}
    final_accounting_evidence: dict[str, int] | None = None
    primary_failure: BaseException | None = None
    finalizer_tree_empty = not process_created

    def close_handle(handle: object, *, label: str) -> wintypes.HANDLE:
        value = getattr(handle, "value", handle)
        if value not in {None, 0, invalid_handle_value} and not kernel32.CloseHandle(
            wintypes.HANDLE(int(value))
        ):
            native_release_failed.set()
            native_release_failures.append(label)
        return wintypes.HANDLE()

    def drain(handle: wintypes.HANDLE, accumulator: _StreamAccumulator) -> None:
        try:
            while True:
                read_size = accumulator.next_read_size(65_536)
                buffer = ctypes.create_string_buffer(read_size)
                read = wintypes.DWORD()
                if not kernel32.ReadFile(handle, buffer, read_size, ctypes.byref(read), None):
                    if ctypes.get_last_error() == 109:
                        return
                    drain_failed.set()
                    return
                if read.value == 0:
                    return
                accumulator.add(buffer.raw[: read.value])
                if accumulator.exceeded:
                    return
        except BaseException:
            drain_failed.set()

    def active_count() -> int:
        accounting = Accounting()
        if not kernel32.QueryInformationJobObject(
            job, 1, ctypes.byref(accounting), ctypes.sizeof(accounting), None
        ):
            return -1
        return int(accounting.ActiveProcesses)

    def accounting_evidence() -> dict[str, int] | None:
        accounting = Accounting()
        if not kernel32.QueryInformationJobObject(
            job, 1, ctypes.byref(accounting), ctypes.sizeof(accounting), None
        ):
            return None
        total_processes = int(accounting.TotalProcesses)
        return {
            "active_processes": int(accounting.ActiveProcesses),
            "total_processes": total_processes,
            "total_descendants_created": max(0, total_processes - 1),
            "total_terminated_processes": int(accounting.TotalTerminatedProcesses),
        }

    try:
        with _defer_sigint_during_native_transition():
            ctypes.set_last_error(0)
            job = wintypes.HANDLE(kernel32.CreateJobObjectW(None, job_name))
            if not job.value:
                _fail(
                    "JOB_CREATE_FAILED",
                    "The process Job Object could not be created.",
                    stage="COMMAND",
                )
            if job_name is not None and ctypes.get_last_error() == 183:
                _fail(
                    "JOB_NAME_COLLISION",
                    "The exact private-worker Job Object name already exists.",
                    stage="COMMAND",
                )
            limits = ExtendedLimits()
            required_job_flags = 0x00002000 | 0x00000008
            limits.BasicLimitInformation.LimitFlags = required_job_flags
            limits.BasicLimitInformation.ActiveProcessLimit = MAX_ACTIVE_PROCESSES
            if not kernel32.SetInformationJobObject(
                job,
                9,
                ctypes.byref(limits),
                ctypes.sizeof(limits),
            ):
                _fail(
                    "JOB_LIMIT_FAILED",
                    "Kill-on-close could not be configured.",
                    stage="COMMAND",
                )
            confirmed_limits = ExtendedLimits()
            if (
                not kernel32.QueryInformationJobObject(
                    job,
                    9,
                    ctypes.byref(confirmed_limits),
                    ctypes.sizeof(confirmed_limits),
                    None,
                )
                or confirmed_limits.BasicLimitInformation.LimitFlags != required_job_flags
                or confirmed_limits.BasicLimitInformation.ActiveProcessLimit != MAX_ACTIVE_PROCESSES
            ):
                _fail(
                    "JOB_LIMIT_CONFIRMATION_FAILED",
                    "The exact Job Object limits could not be confirmed.",
                    stage="COMMAND",
                )
            job_limits_confirmed = True
        security = SecurityAttributes(
            ctypes.sizeof(SecurityAttributes),
            None,
            True,
        )
        if not kernel32.CreatePipe(
            ctypes.byref(stdout_read), ctypes.byref(stdout_write), ctypes.byref(security), 0
        ) or not kernel32.CreatePipe(
            ctypes.byref(stderr_read), ctypes.byref(stderr_write), ctypes.byref(security), 0
        ):
            _fail(
                "COMMAND_PIPE_FAILED",
                "Governed output pipes could not be created.",
                stage="COMMAND",
            )
        if not kernel32.SetHandleInformation(
            stdout_read, 1, 0
        ) or not kernel32.SetHandleInformation(stderr_read, 1, 0):
            _fail(
                "COMMAND_PIPE_FAILED",
                "Governed output pipes could not be constrained.",
                stage="COMMAND",
            )
        with _defer_sigint_during_native_transition():
            stdin_handle = wintypes.HANDLE(
                kernel32.CreateFileW(
                    "NUL",
                    0x80000000,
                    0x00000001 | 0x00000002,
                    ctypes.byref(security),
                    3,
                    0x00000080,
                    None,
                )
            )
        if stdin_handle.value in {None, invalid_handle_value}:
            _fail(
                "COMMAND_STDIN_FAILED", "Governed null input could not be opened.", stage="COMMAND"
            )

        attribute_size = ctypes.c_size_t()
        kernel32.InitializeProcThreadAttributeList(None, 2, 0, ctypes.byref(attribute_size))
        if attribute_size.value == 0:
            _fail(
                "COMMAND_ATTRIBUTE_FAILED",
                "The atomic process attribute size is unavailable.",
                stage="COMMAND",
            )
        attribute_storage = ctypes.create_string_buffer(attribute_size.value)
        attribute_list = ctypes.cast(attribute_storage, wintypes.LPVOID)
        with _defer_sigint_during_native_transition():
            if not kernel32.InitializeProcThreadAttributeList(
                attribute_list, 2, 0, ctypes.byref(attribute_size)
            ):
                _fail(
                    "COMMAND_ATTRIBUTE_FAILED",
                    "The atomic process attribute list could not be initialized.",
                    stage="COMMAND",
                )
            attribute_initialized = True
        job_handles = (wintypes.HANDLE * 1)(job)
        inherited_handles = (wintypes.HANDLE * 3)(
            stdin_handle.value,
            stdout_write.value,
            stderr_write.value,
        )
        if not kernel32.UpdateProcThreadAttribute(
            attribute_list,
            0,
            0x0002000D,
            ctypes.cast(job_handles, wintypes.LPVOID),
            ctypes.sizeof(job_handles),
            None,
            None,
        ) or not kernel32.UpdateProcThreadAttribute(
            attribute_list,
            0,
            0x00020002,
            ctypes.cast(inherited_handles, wintypes.LPVOID),
            ctypes.sizeof(inherited_handles),
            None,
            None,
        ):
            _fail(
                "COMMAND_ATTRIBUTE_FAILED",
                "Atomic job or handle inheritance could not be configured.",
                stage="COMMAND",
            )
        atomic_job_assignment_configured = True
        inherited_handle_policy_confirmed = True

        startup = StartupInfoExW()
        startup.StartupInfo.cb = ctypes.sizeof(StartupInfoExW)
        startup.StartupInfo.dwFlags = 0x00000100
        startup.StartupInfo.hStdInput = stdin_handle.value
        startup.StartupInfo.hStdOutput = stdout_write.value
        startup.StartupInfo.hStdError = stderr_write.value
        startup.lpAttributeList = attribute_list
        cwd_absolute = Path(os.path.abspath(cwd))
        _assert_no_reparse_chain(
            EXPECTED_ROOT,
            cwd_absolute,
            leaf_may_be_absent=False,
        )
        cwd_identity = _directory_identity(cwd_absolute, stage="COMMAND")
        with _defer_sigint_during_native_transition():
            cwd_handle = wintypes.HANDLE(
                kernel32.CreateFileW(
                    str(cwd_absolute),
                    0x00000080,
                    0x00000001,
                    None,
                    3,
                    0x02000000 | 0x00200000,
                    None,
                )
            )
        if cwd_handle.value in {None, invalid_handle_value}:
            _fail(
                "COMMAND_CWD_OPEN_FAILED",
                "The governed working directory could not be locked against replacement.",
                stage="COMMAND",
            )
        _require_same_directory(cwd_absolute, cwd_identity, stage="COMMAND")
        executable = Path(arguments[0])
        if not executable.is_absolute():
            _fail(
                "COMMAND_EXECUTABLE_INVALID",
                "The governed executable path is not absolute.",
                stage="COMMAND",
            )
        executable_absolute = Path(os.path.abspath(executable))
        project_local_executable = False
        frozen_powershell_executable = False
        try:
            executable_absolute.relative_to(EXPECTED_ROOT)
            project_local_executable = True
        except ValueError:
            powershell_identity = PROJECT_STANDARD_POWERSHELL7_IDENTITY
            powershell_identity_path = (
                Path(os.path.abspath(str(powershell_identity["path"])))
                if isinstance(powershell_identity, Mapping)
                and set(powershell_identity) == {"path", "bytes", "sha256", "provenance"}
                and isinstance(powershell_identity.get("path"), str)
                else None
            )
            if (
                powershell_identity_path is not None
                and executable_absolute == powershell_identity_path
            ):
                frozen_powershell_executable = True
            elif executable_absolute != GIT_EXECUTABLE:
                _fail(
                    "COMMAND_EXECUTABLE_OUT_OF_SCOPE",
                    "The governed executable is outside the allowed exact paths.",
                    stage="COMMAND",
                )
        executable_before: os.stat_result | None = None
        if project_local_executable or frozen_powershell_executable:
            if project_local_executable:
                _assert_no_reparse_chain(
                    EXPECTED_ROOT,
                    executable_absolute,
                    leaf_may_be_absent=False,
                )
            try:
                executable_before = executable_absolute.lstat()
            except OSError:
                _fail(
                    "COMMAND_EXECUTABLE_INVALID",
                    "The project-local executable identity is unavailable.",
                    stage="COMMAND",
                )
            if (
                _is_reparse(executable_before)
                or not stat.S_ISREG(executable_before.st_mode)
                or executable_before.st_nlink != 1
            ):
                _fail(
                    "COMMAND_EXECUTABLE_INVALID",
                    "The project-local executable is not direct, regular, and single-link.",
                    stage="COMMAND",
                )
        with _defer_sigint_during_native_transition():
            executable_handle = wintypes.HANDLE(
                kernel32.CreateFileW(
                    str(executable_absolute),
                    0x80000000,
                    0x00000001,
                    None,
                    3,
                    0x00000080 | 0x00200000,
                    None,
                )
            )
        if executable_handle.value in {None, invalid_handle_value}:
            _fail(
                "COMMAND_EXECUTABLE_OPEN_FAILED",
                "The governed executable could not be locked against replacement.",
                stage="COMMAND",
            )
        executable_information = ByHandleFileInformation()
        if (
            kernel32.GetFileType(executable_handle) != 1
            or not kernel32.GetFileInformationByHandle(
                executable_handle,
                ctypes.byref(executable_information),
            )
            or executable_information.dwFileAttributes & 0x00000400
            or executable_information.nNumberOfLinks < 1
        ):
            _fail(
                "COMMAND_EXECUTABLE_INVALID",
                "The governed executable handle is not a direct disk file.",
                stage="COMMAND",
            )
        if project_local_executable or frozen_powershell_executable:
            try:
                executable_after = executable_absolute.lstat()
            except OSError:
                _fail(
                    "COMMAND_EXECUTABLE_IDENTITY_DRIFT",
                    "The project-local executable identity became unavailable.",
                    stage="COMMAND",
                )
            before_identity = (
                executable_before.st_dev,
                executable_before.st_ino,
                executable_before.st_size,
                executable_before.st_mtime_ns,
            )
            after_identity = (
                executable_after.st_dev,
                executable_after.st_ino,
                executable_after.st_size,
                executable_after.st_mtime_ns,
            )
            handle_file_index = (int(executable_information.nFileIndexHigh) << 32) | int(
                executable_information.nFileIndexLow
            )
            handle_size = (int(executable_information.nFileSizeHigh) << 32) | int(
                executable_information.nFileSizeLow
            )
            if (
                _is_reparse(executable_after)
                or executable_after.st_nlink != 1
                or before_identity != after_identity
                or handle_file_index != executable_after.st_ino
                or handle_size != executable_after.st_size
                or executable_information.nNumberOfLinks != 1
            ):
                _fail(
                    "COMMAND_EXECUTABLE_IDENTITY_DRIFT",
                    "The project-local executable changed before launch.",
                    stage="COMMAND",
                )
        handle_file_index = (int(executable_information.nFileIndexHigh) << 32) | int(
            executable_information.nFileIndexLow
        )
        handle_size = (int(executable_information.nFileSizeHigh) << 32) | int(
            executable_information.nFileSizeLow
        )
        executable_payload: bytes | None = None
        if project_local_executable:
            executable_payload = _read_direct_file(
                executable_absolute,
                EXPECTED_ROOT,
                maximum=64 * 1024 * 1024,
                stage="COMMAND",
            )
        elif frozen_powershell_executable:
            executable_payload = _read_trusted_gate_identity_file(
                executable_absolute,
                EXPECTED_ROOT,
                powershell7_path=executable_absolute,
                stage="COMMAND",
            )
            powershell_identity = PROJECT_STANDARD_POWERSHELL7_IDENTITY
            if (
                not isinstance(powershell_identity, Mapping)
                or len(executable_payload) != powershell_identity.get("bytes")
                or _sha256(executable_payload) != powershell_identity.get("sha256")
                or powershell_identity.get("provenance") != "PROJECT_STANDARD_POWERSHELL7_IDENTITY"
            ):
                _fail(
                    "COMMAND_POWERSHELL7_IDENTITY_MISMATCH",
                    "The governed PowerShell 7 executable differs from its frozen identity.",
                    stage="COMMAND",
                )
        argument_payload = _canonical_json_bytes(
            list(arguments),
            maximum=MAX_JSON_EVIDENCE_BYTES,
        )
        environment_projection = _environment_identity_projection(dict(environment))
        environment_payload = _canonical_json_bytes(
            environment_projection,
            maximum=MAX_JSON_EVIDENCE_BYTES,
        )
        invocation_identity = {
            "executable": {
                "path": str(executable_absolute),
                "bytes": handle_size,
                "volume_serial": int(executable_information.dwVolumeSerialNumber),
                "file_index": handle_file_index,
                "link_count": int(executable_information.nNumberOfLinks),
                "content_sha256": (
                    _sha256(executable_payload)
                    if executable_payload is not None
                    else "TRUSTED_HOST_GIT_CLOSURE__CONTENT_NOT_READ"
                ),
                "external_runtime_closure_identity": (
                    None
                    if executable_payload is not None
                    else EXTERNAL_GIT_RUNTIME_CLOSURE_IDENTITY
                ),
            },
            "argv": {
                "argument_count": len(arguments),
                "canonical_bytes": len(argument_payload),
                "ordered_values": list(arguments),
                "sha256": _sha256(argument_payload),
            },
            "working_directory": {
                "path": str(cwd_absolute),
                "device": cwd_identity.device,
                "inode": cwd_identity.inode,
            },
            "environment": {
                "entry_count": len(environment_projection),
                "canonical_bytes": len(environment_payload),
                "ordered_entries": environment_projection,
                "sha256": _sha256(environment_payload),
            },
        }
        if time.monotonic() >= command_deadline:
            _fail("COMMAND_TIMEOUT", "The governed command deadline expired.", stage="COMMAND")
        serialized_command = subprocess.list2cmdline(list(arguments))
        if len(serialized_command) > 32_760:
            _fail(
                "COMMAND_LINE_TOO_LARGE",
                "The governed command line exceeds its fixed bound.",
                stage="COMMAND",
            )
        command_line = ctypes.create_unicode_buffer(serialized_command)
        environment_entries: list[str] = []
        environment_items = list(environment.items())
        if any(type(key) is not str or type(value) is not str for key, value in environment_items):
            _fail(
                "COMMAND_ENVIRONMENT_INVALID",
                "The governed command environment is invalid.",
                stage="COMMAND",
            )
        for key, value in sorted(environment_items, key=lambda item: item[0].casefold()):
            if (
                type(key) is not str
                or type(value) is not str
                or not key
                or "=" in key
                or "\0" in key
                or "\0" in value
            ):
                _fail(
                    "COMMAND_ENVIRONMENT_INVALID",
                    "The governed command environment is invalid.",
                    stage="COMMAND",
                )
            environment_entries.append(f"{key}={value}")
        serialized_environment = "\0".join(environment_entries) + "\0\0"
        if len(serialized_environment) > 32_760:
            _fail(
                "COMMAND_ENVIRONMENT_INVALID",
                "The governed command environment exceeds its fixed bound.",
                stage="COMMAND",
            )
        environment_block = ctypes.create_unicode_buffer(serialized_environment)
        creation_flags = 0x00000004 | 0x08000000 | 0x00080000 | 0x00000400
        with _defer_sigint_during_native_transition():
            if not kernel32.CreateProcessW(
                arguments[0],
                command_line,
                None,
                None,
                True,
                creation_flags,
                ctypes.cast(environment_block, wintypes.LPVOID),
                str(cwd_absolute),
                ctypes.byref(startup),
                ctypes.byref(process_information),
            ):
                _fail(
                    "COMMAND_START_FAILED",
                    "A governed child could not start atomically in its job.",
                    stage="COMMAND",
                )
            process_created = True
            in_exact_job = wintypes.BOOL()
            if not kernel32.IsProcessInJob(
                process_information.hProcess,
                job,
                ctypes.byref(in_exact_job),
            ) or not bool(in_exact_job.value):
                kernel32.TerminateJobObject(job, 0xE00D)
                kernel32.TerminateProcess(process_information.hProcess, 0xE00D)
                reaped = kernel32.WaitForSingleObject(process_information.hProcess, 5_000) == 0
                tree_empty = active_count() == 0
                _fail(
                    "JOB_MEMBERSHIP_CONFIRMATION_FAILED",
                    "The suspended worker is not a member of its exact Job Object.",
                    stage="COMMAND",
                    cleanup_safe=reaped and tree_empty,
                )
            job_membership_confirmed = True
        with _defer_sigint_during_native_transition():
            executable_handle = close_handle(executable_handle, label="executable")
            cwd_handle = close_handle(cwd_handle, label="working_directory")
            stdout_write = close_handle(stdout_write, label="stdout_child_write")
            stderr_write = close_handle(stderr_write, label="stderr_child_write")
            stdin_handle = close_handle(stdin_handle, label="stdin_child_read")
        stdout_thread = threading.Thread(
            target=drain,
            args=(stdout_read, stdout_acc),
            daemon=True,
        )
        stderr_thread = threading.Thread(
            target=drain,
            args=(stderr_read, stderr_acc),
            daemon=True,
        )
        stdout_thread.start()
        stderr_thread.start()
        if time.monotonic() >= command_deadline:
            termination_reason = "TIMEOUT_BEFORE_RESUME"
            kernel32.TerminateJobObject(job, 0xE004)
        elif kernel32.ResumeThread(process_information.hThread) == 0xFFFFFFFF:
            termination_reason = "PROCESS_RESUME_FAILED"
            kernel32.TerminateJobObject(job, 0xE002)
        with _defer_sigint_during_native_transition():
            close_handle(process_information.hThread, label="root_thread")
            process_information.hThread = None
        while True:
            wait_result = kernel32.WaitForSingleObject(process_information.hProcess, 10)
            if wait_result == 0:
                break
            if wait_result == 0xFFFFFFFF:
                termination_reason = termination_reason or "PROCESS_WAIT_FAILED"
                kernel32.TerminateJobObject(job, 0xE00B)
                break
            if drain_failed.is_set():
                termination_reason = "CAPTURE_READ_FAILED"
                kernel32.TerminateJobObject(job, 0xE009)
                break
            if stdout_acc.exceeded or stderr_acc.exceeded:
                termination_reason = "OUTPUT_LIMIT"
                kernel32.TerminateJobObject(job, 0xE003)
                break
            if time.monotonic() >= command_deadline:
                termination_reason = "TIMEOUT"
                kernel32.TerminateJobObject(job, 0xE004)
                break
        if kernel32.WaitForSingleObject(process_information.hProcess, 5_000) != 0:
            termination_reason = termination_reason or "REAP_TIMEOUT"
            kernel32.TerminateJobObject(job, 0xE005)
            if kernel32.WaitForSingleObject(process_information.hProcess, 5_000) != 0:
                termination_reason = "PROCESS_TREE_UNCERTAIN"
        stdout_thread.join(timeout=5)
        stderr_thread.join(timeout=5)
        if drain_failed.is_set():
            termination_reason = termination_reason or "CAPTURE_READ_FAILED"
            kernel32.TerminateJobObject(job, 0xE009)
        if stdout_acc.exceeded or stderr_acc.exceeded:
            termination_reason = termination_reason or "OUTPUT_LIMIT"
            kernel32.TerminateJobObject(job, 0xE003)
        if stdout_thread.is_alive() or stderr_thread.is_alive():
            termination_reason = termination_reason or "CAPTURE_DRAIN_TIMEOUT"
            kernel32.TerminateJobObject(job, 0xE006)
            with _defer_sigint_during_native_transition():
                stdout_read = close_handle(stdout_read, label="stdout_parent_read")
                stderr_read = close_handle(stderr_read, label="stderr_parent_read")
            stdout_thread.join(timeout=1)
            stderr_thread.join(timeout=1)
        remaining = active_count()
        if remaining < 0:
            termination_reason = termination_reason or "PROCESS_TREE_QUERY_FAILED"
            kernel32.TerminateJobObject(job, 0xE00A)
        elif remaining != 0:
            termination_reason = termination_reason or "DESCENDANT_SURVIVED"
            kernel32.TerminateJobObject(job, 0xE007)
            limit = time.monotonic() + 5
            while remaining > 0 and time.monotonic() < limit:
                time.sleep(0.01)
                remaining = active_count()
        final_accounting_evidence = accounting_evidence()
        if final_accounting_evidence is None:
            termination_reason = termination_reason or "PROCESS_ACCOUNTING_QUERY_FAILED"
        exit_code_value = wintypes.DWORD()
        exit_code: int | None = None
        if kernel32.GetExitCodeProcess(process_information.hProcess, ctypes.byref(exit_code_value)):
            exit_code = int(exit_code_value.value)
        else:
            termination_reason = termination_reason or "PROCESS_EXIT_QUERY_FAILED"
        capture_status = "COMPLETE"
        if drain_failed.is_set() or termination_reason == "CAPTURE_READ_FAILED":
            capture_status = "READ_FAILED"
        elif (
            termination_reason == "CAPTURE_DRAIN_TIMEOUT"
            or stdout_thread.is_alive()
            or stderr_thread.is_alive()
        ):
            capture_status = "DRAIN_TIMEOUT"
        elif termination_reason == "OUTPUT_LIMIT" or stdout_acc.exceeded or stderr_acc.exceeded:
            capture_status = "OUTPUT_LIMIT"
        process_tree_status = (
            "UNCERTAIN" if remaining < 0 else "EMPTY" if remaining == 0 else "NOT_EMPTY"
        )
        classification = "EXITED" if termination_reason is None else termination_reason
        command_result = CommandResult(
            exit_code=exit_code,
            classification=classification,
            stdout=stdout_acc.result(),
            stderr=stderr_acc.result(),
            process_tree_empty=remaining == 0,
            active_processes_after=remaining,
            termination_reason=termination_reason,
            capture_status=capture_status,
            process_tree_status=process_tree_status,
            job_membership_confirmed=job_membership_confirmed,
            job_limits_confirmed=job_limits_confirmed,
            inherited_handle_policy_confirmed=inherited_handle_policy_confirmed,
            started_at_utc=command_started_at.isoformat().replace("+00:00", "Z"),
            completed_at_utc=datetime.now(UTC).isoformat().replace("+00:00", "Z"),
            elapsed_monotonic_milliseconds=max(
                0,
                int((time.monotonic() - command_started_monotonic) * 1_000),
            ),
            stage_budget_milliseconds=int(timeout_seconds * 1_000),
            invocation_identity=invocation_identity,
            job_evidence={
                "job_created": bool(job.value),
                "atomic_assignment_configured": atomic_job_assignment_configured,
                "root_membership_confirmed": job_membership_confirmed,
                "queried_exact_limits": {
                    "limit_flags": required_job_flags,
                    "active_process_limit": MAX_ACTIVE_PROCESSES,
                },
                "accounting": final_accounting_evidence,
                "cancellation_disposition": (
                    "NOT_REQUESTED"
                    if termination_reason is None
                    else (
                        "DEADLINE_TRIGGERED_TERMINATE_JOB"
                        if termination_reason in {"TIMEOUT", "TIMEOUT_BEFORE_RESUME"}
                        else "FAIL_CLOSED_TERMINATE_JOB"
                    )
                ),
                "termination_disposition": (
                    "NATURAL_EXIT_AND_JOB_EMPTY"
                    if termination_reason is None and remaining == 0
                    else ("TERMINATED_AND_JOB_EMPTY" if remaining == 0 else "TERMINATION_UNCERTAIN")
                ),
                "final_empty_confirmed": remaining == 0,
            },
        )
    except ReproductionError as exc:
        primary_failure = exc
    except (Exception, KeyboardInterrupt) as exc:
        process_tree_proved_empty = not process_created
        if process_created:
            kernel32.TerminateJobObject(job, 0xE00C)
            kernel32.TerminateProcess(process_information.hProcess, 0xE00C)
            process_reaped = kernel32.WaitForSingleObject(process_information.hProcess, 5_000) == 0
            process_tree_proved_empty = process_reaped and active_count() == 0
        if isinstance(exc, KeyboardInterrupt):
            exc.cleanup_safe = process_tree_proved_empty
            primary_failure = exc
        else:
            primary_failure = ReproductionError(
                "COMMAND_INTERNAL_FAILURE",
                "The governed command runner failed without disclosing unbounded detail.",
                stage="COMMAND",
                cleanup_safe=process_tree_proved_empty,
            )
    finally:
        with _defer_sigint_during_native_transition():
            if (
                process_created
                and kernel32.WaitForSingleObject(process_information.hProcess, 0) != 0
            ):
                kernel32.TerminateJobObject(job, 0xE008)
                kernel32.TerminateProcess(process_information.hProcess, 0xE008)
                kernel32.WaitForSingleObject(process_information.hProcess, 5_000)
            if process_created:
                finalizer_tree_empty = (
                    kernel32.WaitForSingleObject(process_information.hProcess, 0) == 0
                    and active_count() == 0
                )
            else:
                finalizer_tree_empty = True
            if attribute_initialized and attribute_list is not None:
                kernel32.DeleteProcThreadAttributeList(attribute_list)
            close_handle(process_information.hThread, label="root_thread")
            close_handle(process_information.hProcess, label="root_process")
            executable_handle = close_handle(executable_handle, label="executable")
            cwd_handle = close_handle(cwd_handle, label="working_directory")
            stdin_handle = close_handle(stdin_handle, label="stdin_child_read")
            stdout_write = close_handle(stdout_write, label="stdout_child_write")
            stderr_write = close_handle(stderr_write, label="stderr_child_write")
            stdout_read = close_handle(stdout_read, label="stdout_parent_read")
            stderr_read = close_handle(stderr_read, label="stderr_parent_read")
            job = close_handle(job, label="job")
    if isinstance(primary_failure, ReproductionError):
        tree_empty_after_failure = primary_failure.cleanup_safe and finalizer_tree_empty
    else:
        tree_empty_after_failure = (
            command_result is not None and _command_tree_proved_empty(command_result)
        ) or (primary_failure is not None and finalizer_tree_empty)
    native_release_complete = not native_release_failed.is_set()
    cleanup_safe_after_release = tree_empty_after_failure and native_release_complete
    if result_ownership is not None:
        result_ownership.result = command_result
        result_ownership.cleanup_safe = cleanup_safe_after_release
        result_ownership.native_release_complete = native_release_complete
        result_ownership.native_release_failures = tuple(native_release_failures)
    if isinstance(primary_failure, ReproductionError) or primary_failure is not None:
        primary_failure.cleanup_safe = cleanup_safe_after_release
    if native_release_failed.is_set() and primary_failure is not None:
        primary_failure.add_note("Native resource release was incomplete; cleanup safety is false.")
    if primary_failure is not None:
        raise primary_failure
    if command_result is None:
        _fail(
            "COMMAND_RESULT_MISSING",
            "The governed command produced no terminal result.",
            stage="COMMAND",
            cleanup_safe=False,
        )
    if native_release_failed.is_set():
        _fail(
            "COMMAND_NATIVE_RELEASE_FAILED",
            "A governed native command handle could not be released.",
            stage="COMMAND",
            cleanup_safe=False,
        )
    with _defer_sigint_during_native_transition():
        return command_result


def _run_tracked_job(
    arguments: Sequence[str],
    *,
    cwd: Path,
    environment: Mapping[str, str],
    timeout_seconds: float,
    process_tree_safety: ProcessTreeSafety,
    retain_stdout_bytes: int = MAX_WORKER_RESULT_BYTES,
    job_name: str | None = None,
) -> CommandResult:
    """Track cleanup safety before any fallible caller-side evidence work."""
    process_tree_safety.proved_empty = False
    ownership = CommandResultOwnership()
    try:
        result = _run_bounded_job(
            arguments,
            cwd=cwd,
            environment=environment,
            timeout_seconds=timeout_seconds,
            retain_stdout_bytes=retain_stdout_bytes,
            result_ownership=ownership,
            job_name=job_name,
        )
        with _defer_sigint_during_native_transition():
            process_tree_safety.proved_empty = _command_tree_proved_empty(result)
            return result
    except ReproductionError as exc:
        with _defer_sigint_during_native_transition():
            process_tree_safety.proved_empty = exc.cleanup_safe and ownership.cleanup_safe
            raise
    except KeyboardInterrupt:
        with _defer_sigint_during_native_transition():
            process_tree_safety.proved_empty = ownership.cleanup_safe
            raise


def _git_prohibited_metadata(root: Path) -> tuple[Path, ...]:
    git = root / ".git"
    return tuple(
        git / Path(PurePosixPath(relative))
        for relative in (
            "config.worktree",
            "commondir",
            "gitdir",
            "shallow",
            "info/attributes",
            "info/grafts",
            "objects/info/alternates",
            "objects/info/http-alternates",
            "refs/replace",
        )
    )


def _tracked_namespace_inventory(
    paths: Sequence[str],
    root: Path,
    *,
    monotonic_deadline: float,
) -> dict[str, object]:
    """Bind every tracked leaf before Git performs tracked-only status traversal."""
    if len(paths) > MAX_NAMESPACE_ENTRIES or len(paths) != len(set(paths)):
        _fail("GIT_NAMESPACE_TOO_LARGE", "The tracked namespace is invalid.", stage="GIT")
    digest = hashlib.sha256()
    total_bytes = 0
    for relative_text in sorted(paths):
        _remaining_seconds(monotonic_deadline, stage="GIT")
        relative = PurePosixPath(relative_text)
        if (
            relative.is_absolute()
            or relative.as_posix() != relative_text
            or any(part in {"", ".", ".."} for part in relative.parts)
        ):
            _fail("GIT_NAMESPACE_NAME_INVALID", "A tracked path is noncanonical.", stage="GIT")
        member = _path_from_relative(root, relative)
        handle: BinaryIO | None = None
        try:
            with _defer_sigint_during_native_transition():
                handle, details = _open_bound_file(
                    member,
                    root,
                    maximum=MAX_ARCHIVE_BYTES,
                    stage="GIT",
                )
            if handle is None:
                _fail(
                    "FILE_BOUND_OPEN_FAILED",
                    "A tracked file handle was not transferred safely.",
                    stage="GIT",
                )
            opened = os.fstat(handle.fileno())
            if (
                _cleanup_entry_identity(opened) != _cleanup_entry_identity(details)
                or opened.st_nlink != 1
            ):
                _fail("GIT_NAMESPACE_IDENTITY_DRIFT", "A tracked file changed.", stage="GIT")
            total_bytes += opened.st_size
            digest.update(
                relative_text.encode("utf-8") + b"\0" + str(opened.st_size).encode("ascii") + b"\0"
            )
        finally:
            if handle is not None:
                with _defer_sigint_during_native_transition():
                    handle.close()
    return {
        "tracked_file_count": len(paths),
        "tracked_byte_total": total_bytes,
        "tracked_namespace_sha256": digest.hexdigest().upper(),
        "tracked_aliases": "ABSENT",
        "untracked_traversal": "DISABLED_AND_EXCLUDED_FROM_EXECUTION",
    }


def _authorized_untracked_inventory(
    tracked_paths: AbstractSet[str],
    root: Path,
    *,
    monotonic_deadline: float,
) -> dict[str, object]:
    """Bind only known authorized candidate paths absent from the HEAD tree."""
    members: list[dict[str, object]] = []
    total_bytes = 0
    for relative_text in sorted(AUTHORIZED_PREPARATION_PATHS - tracked_paths):
        _remaining_seconds(monotonic_deadline, stage="GIT")
        candidate = _path_from_relative(root, PurePosixPath(relative_text))
        if not os.path.lexists(candidate):
            continue
        payload = _read_direct_file(
            candidate,
            root,
            maximum=2 * 1024 * 1024,
            stage="GIT",
        )
        total_bytes += len(payload)
        members.append(
            {
                "path": relative_text,
                "bytes": len(payload),
                "sha256": _sha256(payload),
            }
        )
    projection = _canonical_json_bytes(members, maximum=MAX_INVENTORY_PROJECTION_BYTES)
    return {
        "file_count": len(members),
        "total_bytes": total_bytes,
        "sha256": _sha256(projection),
        "members": members,
        "ambient_untracked": "NOT_ENUMERATED_AND_EXCLUDED_FROM_EXECUTION",
    }


def _require_git_metadata_absent(paths: Sequence[Path], root: Path) -> None:
    for path in paths:
        _assert_no_reparse_chain(root, path.parent, leaf_may_be_absent=False)
        if os.path.lexists(path):
            _fail(
                "GIT_AMBIENT_METADATA_PRESENT",
                "Prohibited ambient Git metadata is present.",
                stage="GIT",
            )


def _prepare_git_boundary(
    root: Path,
    *,
    monotonic_deadline: float,
    ownership: GitBoundaryOwnership | None = None,
) -> GitBoundary:
    """Retain pinned config and inventory the direct in-root Git object namespace."""
    _remaining_seconds(monotonic_deadline, stage="GIT")
    git_directory = root / ".git"
    objects = git_directory / "objects"
    _assert_no_reparse_chain(root, objects, leaf_may_be_absent=False)
    _directory_identity(git_directory, stage="GIT")
    _directory_identity(objects, stage="GIT")
    config = _path_from_relative(root, GIT_CONFIG_RELATIVE_PATH)
    config_handle: BinaryIO | None = None
    transferred = False
    try:
        with _defer_sigint_during_native_transition():
            config_handle, config_details = _open_bound_file(
                config,
                root,
                maximum=4 * 1024,
                stage="GIT",
            )
        if config_handle is None:
            _fail(
                "FILE_BOUND_OPEN_FAILED",
                "The retained Git config handle was not transferred safely.",
                stage="GIT",
            )
        config_handle.seek(0)
        config_payload = config_handle.read(GIT_CONFIG_BYTE_COUNT + 1)
        config_open = os.fstat(config_handle.fileno())
        config_path = config.lstat()
        config_identity = (
            config_details.st_dev,
            config_details.st_ino,
            config_details.st_size,
            config_details.st_mtime_ns,
        )
        if (
            len(config_payload) != GIT_CONFIG_BYTE_COUNT
            or _sha256(config_payload) != GIT_CONFIG_SHA256
            or config_identity
            != (
                config_open.st_dev,
                config_open.st_ino,
                config_open.st_size,
                config_open.st_mtime_ns,
            )
            or config_identity
            != (
                config_path.st_dev,
                config_path.st_ino,
                config_path.st_size,
                config_path.st_mtime_ns,
            )
        ):
            _fail(
                "GIT_CONFIG_IDENTITY_MISMATCH",
                "The retained local Git config differs from its accepted identity.",
                stage="GIT",
            )
        _verify_file_identity(
            root,
            GIT_INFO_EXCLUDE_RELATIVE_PATH,
            expected_bytes=GIT_INFO_EXCLUDE_BYTE_COUNT,
            expected_sha256=GIT_INFO_EXCLUDE_SHA256,
            maximum=4 * 1024,
            stage="GIT",
        )
        prohibited = _git_prohibited_metadata(root)
        _require_git_metadata_absent(prohibited, root)
        inventory = _streaming_tree_inventory(
            git_directory,
            root,
            monotonic_deadline=monotonic_deadline,
            stage="GIT",
        )
        boundary = GitBoundary(
            config_handle=config_handle,
            config_identity=config_identity,
            objects_inventory=inventory,
            worktree_namespace={"status": "PENDING_TRACKED_PATH_BINDING"},
            prohibited_metadata=prohibited,
        )
        with _defer_sigint_during_native_transition():
            if ownership is not None:
                ownership.boundary = boundary
            transferred = True
            return boundary
    except BaseException:
        if config_handle is not None and not transferred:
            with _defer_sigint_during_native_transition(), contextlib.suppress(OSError):
                config_handle.close()
        raise


def _validate_git_boundary(
    boundary: GitBoundary,
    root: Path,
    *,
    monotonic_deadline: float,
) -> dict[str, object]:
    """Perform the post-use drift check for local Git configuration and objects."""
    if boundary.closed:
        _fail("GIT_BOUNDARY_CLOSED", "The Git boundary was released too early.", stage="GIT")
    config = _path_from_relative(root, GIT_CONFIG_RELATIVE_PATH)
    try:
        boundary.config_handle.seek(0)
        payload = boundary.config_handle.read(GIT_CONFIG_BYTE_COUNT + 1)
        opened = os.fstat(boundary.config_handle.fileno())
        current = config.lstat()
    except OSError:
        _fail(
            "GIT_CONFIG_IDENTITY_DRIFT", "The retained Git config became unavailable.", stage="GIT"
        )
    if (
        len(payload) != GIT_CONFIG_BYTE_COUNT
        or _sha256(payload) != GIT_CONFIG_SHA256
        or boundary.config_identity
        != (opened.st_dev, opened.st_ino, opened.st_size, opened.st_mtime_ns)
        or boundary.config_identity
        != (current.st_dev, current.st_ino, current.st_size, current.st_mtime_ns)
        or _is_reparse(current)
        or current.st_nlink != 1
    ):
        _fail(
            "GIT_CONFIG_IDENTITY_DRIFT", "The retained Git config changed during use.", stage="GIT"
        )
    _verify_file_identity(
        root,
        GIT_INFO_EXCLUDE_RELATIVE_PATH,
        expected_bytes=GIT_INFO_EXCLUDE_BYTE_COUNT,
        expected_sha256=GIT_INFO_EXCLUDE_SHA256,
        maximum=4 * 1024,
        stage="GIT",
    )
    _require_git_metadata_absent(boundary.prohibited_metadata, root)
    objects_after = _streaming_tree_inventory(
        root / ".git",
        root,
        monotonic_deadline=monotonic_deadline,
        stage="GIT",
    )
    if (
        int(objects_after["file_count"]) <= 0
        or int(objects_after["directory_count"]) <= 0
        or int(objects_after["entry_count"]) <= 0
        or int(objects_after["total_bytes"]) <= 0
    ):
        _fail(
            "GIT_OBJECT_STORE_EMPTY",
            "The governed repository metadata/object inventory is vacuous.",
            stage="GIT",
        )
    if objects_after != boundary.objects_inventory:
        _fail(
            "GIT_OBJECT_STORE_DRIFT", "The local Git object store changed during use.", stage="GIT"
        )
    return {
        "config": {"bytes": len(payload), "sha256": _sha256(payload)},
        "info_exclude": {
            "bytes": GIT_INFO_EXCLUDE_BYTE_COUNT,
            "sha256": GIT_INFO_EXCLUDE_SHA256,
        },
        "repository_metadata_and_objects": dict(objects_after),
        "worktree_namespace_preflight": dict(boundary.worktree_namespace),
        "prohibited_metadata": "ABSENT_BEFORE_AND_AFTER",
        "identity_assurance": "NOT_SEALED__DRIFT_DETECTION_ONLY",
        "same_account_concurrent_mutation_assumption": "ABSENT_DURING_GOVERNED_RUN",
        "same_account_concurrent_mutation_protection": False,
    }


def _close_git_boundary(boundary: GitBoundary) -> None:
    if boundary.closed:
        return
    try:
        with _defer_sigint_during_native_transition():
            boundary.config_handle.close()
            boundary.closed = True
    except KeyboardInterrupt:
        if boundary.closed:
            raise
        _fail(
            "GIT_CONFIG_RELEASE_INTERRUPTED",
            "The retained Git config release was interrupted.",
            stage="GIT",
            cleanup_safe=False,
        )
    except OSError:
        _fail(
            "GIT_CONFIG_RELEASE_FAILED",
            "The retained Git config handle could not be released.",
            stage="GIT",
            cleanup_safe=False,
        )


def _governed_git_arguments(root: Path, *arguments: str) -> list[str]:
    """Build the one closed direct-canonical-repository Git command prefix."""
    return [
        str(GIT_EXECUTABLE),
        "--no-pager",
        "--no-optional-locks",
        "--no-replace-objects",
        "-C",
        str(root),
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
        *arguments,
    ]


def _git(
    root: Path,
    layout: RunLayout,
    command_refs: list[dict[str, object]],
    *arguments: str,
    monotonic_deadline: float | None = None,
) -> bytes:
    result = _run_bounded_job(
        _governed_git_arguments(root, *arguments),
        cwd=root,
        environment=_scrubbed_environment(root),
        timeout_seconds=(
            30
            if monotonic_deadline is None
            else _remaining_seconds(monotonic_deadline, stage="GIT", cap=30)
        ),
        retain_stdout_bytes=16 * 1024 * 1024,
    )
    command_refs.append(
        _record_command(
            layout,
            root,
            len(command_refs) + 1,
            result,
        )
    )
    if (
        result.exit_code != 0
        or result.termination_reason is not None
        or not result.process_tree_empty
        or result.stdout.complete_payload is None
    ):
        _fail("GIT_COMMAND_FAILED", "A bounded exact-path Git verification failed.", stage="GIT")
    return result.stdout.complete_payload


def _one_ascii_line(payload: bytes, *, label: str) -> str:
    try:
        text = payload.decode("ascii")
    except UnicodeDecodeError:
        _fail("GIT_OUTPUT_INVALID", f"{label} is not ASCII.", stage="GIT")
    lines = text.splitlines()
    if len(lines) != 1 or not lines[0]:
        _fail("GIT_OUTPUT_INVALID", f"{label} is not one line.", stage="GIT")
    return lines[0]


def _parse_status_paths(payload: bytes) -> frozenset[str]:
    if not payload:
        return frozenset()
    entries = payload.split(b"\0")
    if entries[-1] != b"":
        _fail("GIT_STATUS_INVALID", "Git status is not NUL terminated.", stage="GIT")
    paths: set[str] = set()
    for entry in entries[:-1]:
        if len(entry) < 4 or entry[2:3] != b" ":
            _fail("GIT_STATUS_INVALID", "Git status contains an unsupported entry.", stage="GIT")
        if b"R" in entry[:2] or b"C" in entry[:2]:
            _fail("GIT_STATUS_RENAME_REJECTED", "Rename or copy status is prohibited.", stage="GIT")
        try:
            path = entry[3:].decode("utf-8")
        except UnicodeDecodeError:
            _fail("GIT_STATUS_INVALID", "Git status contains non-UTF-8.", stage="GIT")
        if not path or "\\" in path or path.startswith("/") or ".." in PurePosixPath(path).parts:
            _fail("GIT_STATUS_INVALID", "Git status contains a noncanonical path.", stage="GIT")
        paths.add(path)
    return frozenset(paths)


def _parse_nul_paths(payload: bytes, *, label: str) -> frozenset[str]:
    if not payload:
        return frozenset()
    entries = payload.split(b"\0")
    if entries[-1] != b"":
        _fail("GIT_OUTPUT_INVALID", f"{label} is not NUL terminated.", stage="GIT")
    paths: set[str] = set()
    for entry in entries[:-1]:
        try:
            path = entry.decode("utf-8")
        except UnicodeDecodeError:
            _fail("GIT_OUTPUT_INVALID", f"{label} contains non-UTF-8.", stage="GIT")
        if not path or "\\" in path or path.startswith("/") or ".." in PurePosixPath(path).parts:
            _fail("GIT_OUTPUT_INVALID", f"{label} contains a noncanonical path.", stage="GIT")
        paths.add(path)
    return frozenset(paths)


def _verify_rehearsal_git(
    root: Path,
    *,
    monotonic_deadline: float,
    boundary: GitBoundary,
    layout: RunLayout,
    command_refs: list[dict[str, object]],
) -> dict[str, object]:
    def governed_git(*arguments: str) -> bytes:
        return _git(
            root,
            layout,
            command_refs,
            *arguments,
            monotonic_deadline=monotonic_deadline,
        )

    git_root = _one_ascii_line(governed_git("rev-parse", "--show-toplevel"), label="Git root")
    if Path(git_root) != root:
        _fail("GIT_ROOT_MISMATCH", "Git does not resolve to the authorized root.", stage="GIT")
    branch = _one_ascii_line(governed_git("branch", "--show-current"), label="Git branch")
    if branch != EXPECTED_BRANCH:
        _fail("GIT_BRANCH_MISMATCH", "The preparation requires branch main.", stage="GIT")
    if governed_git("remote").strip():
        _fail(
            "GIT_REMOTE_PRESENT", "The authorized repository must not have a remote.", stage="GIT"
        )
    head = _one_ascii_line(governed_git("rev-parse", "HEAD"), label="Git HEAD")
    tree = _one_ascii_line(governed_git("rev-parse", "HEAD^{tree}"), label="Git tree")
    tracked_paths = _parse_nul_paths(
        governed_git("ls-tree", "-r", "--name-only", "-z", "HEAD"),
        label="Tracked worktree namespace",
    )
    tracked_namespace = _tracked_namespace_inventory(
        tuple(tracked_paths), root, monotonic_deadline=monotonic_deadline
    )
    authorized_untracked = _authorized_untracked_inventory(
        tracked_paths,
        root,
        monotonic_deadline=monotonic_deadline,
    )
    boundary.worktree_namespace = {
        "tracked": tracked_namespace,
        "authorized_untracked_candidate_paths": authorized_untracked,
    }
    status = _parse_status_paths(
        governed_git(
            "status",
            "--porcelain=v1",
            "-z",
            "--untracked-files=no",
            "--ignore-submodules=all",
        )
    )
    authorized_members = authorized_untracked.get("members")
    if not isinstance(authorized_members, list):
        _fail("GIT_NAMESPACE_INVALID", "Authorized candidate evidence is invalid.", stage="GIT")
    authorized_untracked_path_set: set[str] = set()
    for member in authorized_members:
        if not isinstance(member, dict):
            _fail("GIT_NAMESPACE_INVALID", "Authorized candidate evidence is invalid.", stage="GIT")
        path_value = member.get("path")
        if not isinstance(path_value, str):
            _fail("GIT_NAMESPACE_INVALID", "Authorized candidate evidence is invalid.", stage="GIT")
        authorized_untracked_path_set.add(path_value)
    authorized_untracked_paths = frozenset(authorized_untracked_path_set)
    candidate_changes = status | authorized_untracked_paths
    if candidate_changes:
        if head != EXPECTED_PREPARATION_BASELINE_HEAD or tree != EXPECTED_PREPARATION_BASELINE_TREE:
            _fail("BASELINE_IDENTITY_MISMATCH", "Dirty preparation baseline drifted.", stage="GIT")
        if not candidate_changes.issubset(AUTHORIZED_PREPARATION_PATHS):
            _fail("PREPARATION_SCOPE_DRIFT", "Dirty preparation escaped the 18 paths.", stage="GIT")
        disposition = "AUTHORIZED_DIRTY_PREPARATION"
        bound_changed_paths = candidate_changes
    else:
        baseline_tree = _one_ascii_line(
            governed_git("rev-parse", f"{EXPECTED_PREPARATION_BASELINE_HEAD}^{{tree}}"),
            label="Preparation baseline tree",
        )
        if baseline_tree != EXPECTED_PREPARATION_BASELINE_TREE:
            _fail(
                "BASELINE_IDENTITY_MISMATCH",
                "The preparation baseline tree identity drifted.",
                stage="GIT",
            )
        governed_git(
            "merge-base",
            "--is-ancestor",
            EXPECTED_PREPARATION_BASELINE_HEAD,
            head,
        )
        bound_changed_paths = _parse_nul_paths(
            governed_git(
                "diff",
                "--name-only",
                "--no-renames",
                "--no-ext-diff",
                "-z",
                EXPECTED_PREPARATION_BASELINE_HEAD,
                head,
                "--",
            ),
            label="Committed preparation diff",
        )
        if not bound_changed_paths.issubset(AUTHORIZED_PREPARATION_PATHS):
            _fail(
                "PREPARATION_SCOPE_DRIFT",
                f"The committed candidate escaped the {len(AUTHORIZED_PREPARATION_PATHS)} "
                "authorized paths.",
                stage="GIT",
            )
        current = _read_direct_file(
            _path_from_relative(root, PYTHON_SCRIPT_RELATIVE_PATH),
            root,
            maximum=2 * 1024 * 1024,
            stage="GIT",
        )
        if governed_git("show", f"HEAD:{PYTHON_SCRIPT_RELATIVE_PATH.as_posix()}") != current:
            _fail("TOOL_NOT_COMMITTED", "The clean rehearsal tool differs from HEAD.", stage="GIT")
        disposition = "TRACKED_CLEAN_COMMITTED_CANDIDATE__UNTRACKED_EXCLUDED"
    return {
        "branch": branch,
        "head": head,
        "tree": tree,
        "status_disposition": disposition,
        "changed_paths": sorted(bound_changed_paths),
        "tracked_namespace": dict(boundary.worktree_namespace),
        "untracked_files": {
            "ambient": "NOT_ENUMERATED_AND_EXCLUDED_FROM_EXECUTION",
            "authorized_candidate_paths": dict(authorized_untracked),
        },
    }


def _verify_static_governance(
    root: Path,
    *,
    monotonic_deadline: float,
) -> dict[str, object]:
    _remaining_seconds(monotonic_deadline, stage="STATIC_IDENTITY")
    lock = _verify_file_identity(
        root,
        LOCK_RELATIVE_PATH,
        expected_bytes=LOCK_BYTE_COUNT,
        expected_sha256=LOCK_SHA256,
        maximum=256 * 1024,
        stage="STATIC_IDENTITY",
    )
    specification = _verify_file_identity(
        root,
        SPEC_RELATIVE_PATH,
        expected_bytes=SPEC_BYTE_COUNT,
        expected_sha256=SPEC_SHA256,
        maximum=64 * 1024,
        stage="STATIC_IDENTITY",
    )
    _remaining_seconds(monotonic_deadline, stage="STATIC_IDENTITY")
    return {
        "dependency_lock": {"bytes": len(lock), "sha256": _sha256(lock)},
        "phase3_specification": {"bytes": len(specification), "sha256": _sha256(specification)},
        "raw_snapshot_manifest_expected_sha256": RAW_MANIFEST_SHA256,
        "accepted_silver_manifest_expected_sha256": ACCEPTED_SILVER_MANIFEST_SHA256,
        "accepted_silver_partition_expected_sha256": ACCEPTED_SILVER_PARTITION_SHA256,
        "accepted_silver_record_count": ACCEPTED_SILVER_RECORD_COUNT,
    }


def _attest_dependency_runtime(
    root: Path,
    *,
    monotonic_deadline: float,
    ownership: DependencyRuntimeOwnership | None = None,
) -> DependencyRuntimeLease:
    """Load the exact accepted guard and retain every dependency runtime object."""
    _remaining_seconds(monotonic_deadline, stage="DEPENDENCY_RUNTIME")
    payload = _verify_file_identity(
        root,
        RUNTIME_GUARD_RELATIVE_PATH,
        expected_bytes=RUNTIME_GUARD_BYTE_COUNT,
        expected_sha256=RUNTIME_GUARD_SHA256,
        maximum=512 * 1024,
        stage="DEPENDENCY_RUNTIME",
    )
    module_name = f"_mrie_phase3d_runtime_guard_{RUNTIME_GUARD_SHA256[:16].lower()}"
    if module_name in sys.modules:
        _fail(
            "DEPENDENCY_RUNTIME_GUARD_COLLISION",
            "The accepted dependency runtime guard module name is already occupied.",
            stage="DEPENDENCY_RUNTIME",
        )
    module = ModuleType(module_name)
    module.__file__ = str(_path_from_relative(root, RUNTIME_GUARD_RELATIVE_PATH))
    module.__package__ = ""
    sys.modules[module_name] = module
    attestation: object | None = None
    transferred = False
    try:
        exec(
            compile(payload, module.__file__, "exec", dont_inherit=True),
            module.__dict__,
        )
        attest = getattr(module, "attest_dependency_runtime", None)
        if not callable(attest):
            _fail(
                "DEPENDENCY_RUNTIME_GUARD_INVALID",
                "The accepted dependency runtime guard has no attestation entrypoint.",
                stage="DEPENDENCY_RUNTIME",
            )
        _remaining_seconds(monotonic_deadline, stage="DEPENDENCY_RUNTIME")
        with _defer_sigint_during_native_transition():
            attestation = attest(root)
        _remaining_seconds(monotonic_deadline, stage="DEPENDENCY_RUNTIME")
        inventory = getattr(attestation, "inventory", None)
        schema_version = getattr(attestation, "schema_version", None)
        inventory_sha256 = getattr(attestation, "inventory_sha256", None)
        python_executable_sha256 = getattr(attestation, "python_executable_sha256", None)
        python_identity_sha256 = getattr(attestation, "python_identity_sha256", None)
        if (
            schema_version != DEPENDENCY_RUNTIME_SCHEMA_VERSION
            or type(inventory) is not tuple
            or len(inventory) != DEPENDENCY_RUNTIME_FILE_COUNT
            or any(
                type(item) is not tuple
                or len(item) != 3
                or type(item[0]) is not str
                or type(item[1]) is not int
                or type(item[2]) is not str
                for item in inventory
            )
            or sum(item[1] for item in inventory) != DEPENDENCY_RUNTIME_BYTE_TOTAL
            or inventory_sha256 != DEPENDENCY_RUNTIME_INVENTORY_SHA256
            or python_executable_sha256 != PYTHON_EXECUTABLE_SHA256
            or python_identity_sha256 != PYTHON_RUNTIME_IDENTITY_SHA256
        ):
            _fail(
                "DEPENDENCY_RUNTIME_IDENTITY_MISMATCH",
                "The retained dependency runtime differs from its accepted identity.",
                stage="DEPENDENCY_RUNTIME",
            )
        evidence: dict[str, object] = {
            "schema_version": schema_version,
            "file_count": len(inventory),
            "byte_total": sum(item[1] for item in inventory),
            "inventory_sha256": inventory_sha256,
            "python_executable_sha256": python_executable_sha256,
            "python_runtime_identity_sha256": python_identity_sha256,
            "guard_source": RUNTIME_GUARD_RELATIVE_PATH.as_posix(),
            "guard_source_sha256": RUNTIME_GUARD_SHA256,
            "identity_assurance": "NOT_SEALED__DRIFT_DETECTION_ONLY",
            "same_account_concurrent_mutation_assumption": "ABSENT_DURING_GOVERNED_RUN",
            "same_account_concurrent_mutation_protection": False,
            "deadline_enforcement": "MONOTONIC_CHECKS_AROUND_SYNCHRONOUS_ACCEPTED_GUARD",
            "synchronous_guard_preemption": False,
            "catchable_sigint_during_guard": (
                "DEFERRED_UNTIL_OWNERSHIP_TRANSFER_OR_VALIDATION_CLOSE"
            ),
            "retained_handle_guard": "ACTIVE",
        }
        lease = DependencyRuntimeLease(
            module_name=module_name,
            module=module,
            attestation=attestation,
            evidence=evidence,
        )
        with _defer_sigint_during_native_transition():
            if ownership is not None:
                ownership.lease = lease
            transferred = True
            return lease
    except KeyboardInterrupt:
        if not transferred:
            if attestation is not None:
                with contextlib.suppress(BaseException):
                    getattr(attestation, "close")()  # noqa: B009
            sys.modules.pop(module_name, None)
        raise
    except ReproductionError:
        if not transferred:
            if attestation is not None:
                with contextlib.suppress(BaseException):
                    getattr(attestation, "close")()  # noqa: B009
            sys.modules.pop(module_name, None)
        raise
    except BaseException:
        if transferred:
            raise
        if attestation is not None:
            with contextlib.suppress(BaseException):
                getattr(attestation, "close")()  # noqa: B009
        sys.modules.pop(module_name, None)
        _fail(
            "DEPENDENCY_RUNTIME_ATTESTATION_FAILED",
            "The accepted dependency runtime guard failed closed.",
            stage="DEPENDENCY_RUNTIME",
        )


def _validate_dependency_runtime(
    lease: DependencyRuntimeLease,
    root: Path,
    *,
    monotonic_deadline: float,
) -> None:
    """Revalidate the retained runtime before releasing its exact handles."""
    if lease.closed or lease.validated:
        _fail(
            "DEPENDENCY_RUNTIME_LEASE_INVALID",
            "The dependency runtime lease lifecycle is invalid.",
            stage="DEPENDENCY_RUNTIME",
            cleanup_safe=False,
        )
    validator = getattr(lease.module, "validate_dependency_runtime", None)
    if not callable(validator):
        _fail(
            "DEPENDENCY_RUNTIME_GUARD_INVALID",
            "The accepted dependency runtime guard has no validation entrypoint.",
            stage="DEPENDENCY_RUNTIME",
        )
    try:
        _remaining_seconds(monotonic_deadline, stage="DEPENDENCY_RUNTIME")
        with _defer_sigint_during_native_transition():
            validator(root, lease.attestation)
        _remaining_seconds(monotonic_deadline, stage="DEPENDENCY_RUNTIME")
    except (KeyboardInterrupt, ReproductionError):
        raise
    except BaseException:
        _fail(
            "DEPENDENCY_RUNTIME_DRIFT",
            "The retained dependency runtime failed its post-use validation.",
            stage="DEPENDENCY_RUNTIME",
            cleanup_safe=False,
        )
    lease.validated = True


def _close_dependency_runtime(lease: DependencyRuntimeLease) -> None:
    """Release an accepted runtime guard exactly once."""
    if lease.closed:
        return
    close = getattr(lease.attestation, "close", None)
    if not callable(close):
        _fail(
            "DEPENDENCY_RUNTIME_GUARD_INVALID",
            "The accepted dependency runtime guard cannot release its handles.",
            stage="DEPENDENCY_RUNTIME",
            cleanup_safe=False,
        )
    try:
        with _defer_sigint_during_native_transition():
            close()
            sys.modules.pop(lease.module_name, None)
            lease.closed = True
    except KeyboardInterrupt:
        if lease.closed:
            raise
        _fail(
            "DEPENDENCY_RUNTIME_RELEASE_INTERRUPTED",
            "The retained dependency runtime release was interrupted.",
            stage="DEPENDENCY_RUNTIME",
            cleanup_safe=False,
        )
    except BaseException:
        _fail(
            "DEPENDENCY_RUNTIME_RELEASE_FAILED",
            "The retained dependency runtime handles could not be released.",
            stage="DEPENDENCY_RUNTIME",
            cleanup_safe=False,
        )
    finally:
        if not lease.closed:
            sys.modules.pop(lease.module_name, None)


def _make_rehearsal_layout(
    root: Path,
    reproduction_id: str,
    *,
    ownership: LayoutOwnership | None = None,
) -> RunLayout:
    base = _create_directories(root, REHEARSAL_BASE_RELATIVE_PATH)
    run_root: Path | None = None
    run_identity: DirectoryIdentity | None = None
    run_root_ownership = OwnedDirectoryOwnership()
    try:
        run_root, run_identity = _create_owned_directory(
            base,
            f"rehearsal-{reproduction_id}",
            ownership=run_root_ownership,
        )
        fixtures, _ = _create_owned_directory(run_root, "fixtures")
        evidence, evidence_identity = _create_owned_directory(run_root, "evidence")
        artifacts, artifacts_identity = _create_owned_directory(evidence, "artifacts")
        scratch, scratch_identity = _create_owned_directory(run_root, "scratch-environment")
        _create_owned_directory(scratch, "host-temp")
        fixture_root, _ = _create_owned_directory(fixtures, "project")
        data, _ = _create_owned_directory(fixture_root, "data")
        silver, _ = _create_owned_directory(data, "silver")
        output, output_identity = _create_owned_directory(silver, "reproduced")
        layout = RunLayout(
            run_root=run_root,
            fixtures=fixtures,
            evidence=evidence,
            artifacts=artifacts,
            scratch=scratch,
            output=output,
            terminal=run_root / "terminal.json",
            run_root_identity=run_identity,
            evidence_identity=evidence_identity,
            artifacts_identity=artifacts_identity,
            scratch_identity=scratch_identity,
            output_identity=output_identity,
        )
        if ownership is not None:
            ownership.layout = layout
        return layout
    except BaseException:
        if run_root is None:
            run_root = run_root_ownership.path
        if run_identity is None:
            run_identity = run_root_ownership.identity
        if run_root is not None and run_identity is not None and os.path.lexists(run_root):
            try:
                _remove_owned_tree(
                    run_root,
                    run_identity,
                    root,
                    monotonic_deadline=time.monotonic() + MAX_CLEANUP_GRACE_SECONDS,
                )
            except BaseException:
                _fail(
                    "RUN_LAYOUT_CLEANUP_FAILED",
                    "A partial rehearsal layout could not be removed safely.",
                    stage="LAYOUT",
                    cleanup_safe=False,
                )
        raise


def _evidence_object_reservation_blueprint(
    run_relative: PurePosixPath,
) -> tuple[dict[str, object], ...]:
    """Construct the exact create-once evidence namespace from a run-relative path."""
    artifacts_relative = run_relative / "evidence/artifacts"
    fixed: tuple[tuple[str, int, str], ...] = (
        ("transaction-000-genesis.json", MAX_INVENTORY_PROJECTION_BYTES, "TRANSACTION"),
        ("transaction-010-preflight.json", MAX_JSON_EVIDENCE_BYTES, "TRANSACTION"),
        ("transaction-020-worker-plan.json", MAX_JSON_EVIDENCE_BYTES, "TRANSACTION"),
        ("transaction-030-worker-complete.json", MAX_JSON_EVIDENCE_BYTES, "TRANSACTION"),
        ("transaction-040-cleanup.json", MAX_JSON_EVIDENCE_BYTES, "TRANSACTION"),
        ("transaction-050-terminal-ready.json", MAX_JSON_EVIDENCE_BYTES, "TRANSACTION"),
        ("transaction-900-fail-closed.json", MAX_JSON_EVIDENCE_BYTES, "RECOVERY"),
        ("transaction-901-fail-closed.json", MAX_JSON_EVIDENCE_BYTES, "RECOVERY"),
        ("transaction-902-fail-closed.json", MAX_JSON_EVIDENCE_BYTES, "RECOVERY"),
        ("transaction-903-fail-closed.json", MAX_JSON_EVIDENCE_BYTES, "RECOVERY"),
        ("transaction-904-fail-closed.json", MAX_JSON_EVIDENCE_BYTES, "RECOVERY"),
        ("transaction-905-fail-closed.json", MAX_JSON_EVIDENCE_BYTES, "RECOVERY"),
        ("transaction-906-fail-closed.json", MAX_JSON_EVIDENCE_BYTES, "RECOVERY"),
        ("transaction-907-fail-closed.json", MAX_JSON_EVIDENCE_BYTES, "RECOVERY"),
        ("namespace-admission.json", MAX_INVENTORY_PROJECTION_BYTES, "CENSUS"),
        ("namespace-preterminal.json", MAX_INVENTORY_PROJECTION_BYTES, "CENSUS"),
        ("namespace-cleanup.json", MAX_INVENTORY_PROJECTION_BYTES, "CENSUS"),
        ("namespace-recovery-900.json", MAX_INVENTORY_PROJECTION_BYTES, "CENSUS"),
        ("namespace-recovery-901.json", MAX_INVENTORY_PROJECTION_BYTES, "CENSUS"),
        ("namespace-recovery-902.json", MAX_INVENTORY_PROJECTION_BYTES, "CENSUS"),
        ("namespace-recovery-903.json", MAX_INVENTORY_PROJECTION_BYTES, "CENSUS"),
        ("namespace-recovery-904.json", MAX_INVENTORY_PROJECTION_BYTES, "CENSUS"),
        ("namespace-recovery-905.json", MAX_INVENTORY_PROJECTION_BYTES, "CENSUS"),
        ("namespace-recovery-906.json", MAX_INVENTORY_PROJECTION_BYTES, "CENSUS"),
        ("namespace-recovery-907.json", MAX_INVENTORY_PROJECTION_BYTES, "CENSUS"),
        ("application-capacity.json", MAX_INVENTORY_PROJECTION_BYTES, "CAPACITY"),
        ("coordinator-evidence.json", MAX_INVENTORY_PROJECTION_BYTES, "COORDINATOR"),
        ("worker-plan.json", MAX_WORKER_PLAN_BYTES, "WORKER"),
        ("worker-claim.json", MAX_WORKER_CLAIM_BYTES, "WORKER"),
        ("worker-start.json", MAX_JSON_EVIDENCE_BYTES, "WORKER"),
        ("worker-result.json", MAX_WORKER_RESULT_BYTES, "WORKER"),
        ("dependency-import-inventory.json", MAX_INVENTORY_PROJECTION_BYTES, "INVENTORY"),
        ("candidate-complete.json", MAX_JSON_EVIDENCE_BYTES, "WORKER"),
        ("build-import-inventory.json", MAX_INVENTORY_PROJECTION_BYTES, "INVENTORY"),
        ("source-runtime.json", MAX_INVENTORY_PROJECTION_BYTES, "INVENTORY"),
        ("paired-failure-proof.json", MAX_INVENTORY_PROJECTION_BYTES, "PAIR"),
    )
    objects: list[dict[str, object]] = []
    for name, maximum_bytes, classification in fixed:
        path = artifacts_relative / name
        objects.append(
            {
                "path": path.as_posix(),
                "maximum_bytes": maximum_bytes,
                "classification": classification,
                "publication": "CREATE_ONCE",
            }
        )
    for index in range(1, MAX_GOVERNED_COMMANDS + 1):
        for suffix, maximum_bytes in (
            ("", MAX_JSON_EVIDENCE_BYTES),
            ("-invocation", MAX_JSON_EVIDENCE_BYTES * 4),
        ):
            path = artifacts_relative / f"command-{index:02d}{suffix}.json"
            objects.append(
                {
                    "path": path.as_posix(),
                    "maximum_bytes": maximum_bytes,
                    "classification": "COMMAND",
                    "publication": "CREATE_ONCE",
                }
            )
    if len(objects) != MAX_DETAILED_EVIDENCE_FINALS:
        _fail(
            "EVIDENCE_RESERVATION_FINAL_COUNT_INVALID",
            "The detailed evidence reservation does not equal the accepted final-file cap.",
            stage="TRANSACTION",
            cleanup_safe=False,
        )
    for name, classification in (
        (COORDINATOR_TERMINAL_FILENAME, "COORDINATOR_TERMINAL"),
        (WRAPPER_TERMINAL_FILENAME, "WRAPPER_TERMINAL"),
        (f"{WRAPPER_TERMINAL_FILENAME}.pending", "WRAPPER_PENDING"),
    ):
        path = run_relative / name
        objects.append(
            {
                "path": path.as_posix(),
                "maximum_bytes": MAX_JSON_EVIDENCE_BYTES,
                "classification": classification,
                "publication": "CREATE_ONCE",
            }
        )
    paths = [str(item["path"]) for item in objects]
    if len(paths) != len(set(paths)):
        _fail(
            "EVIDENCE_RESERVATION_DUPLICATE",
            "The exact evidence reservation contains a duplicate path.",
            stage="TRANSACTION",
        )
    if (
        sum(1 for item in objects if item["classification"] == "WRAPPER_PENDING")
        != MAX_RESERVED_WRAPPER_PENDING_FINALIZATIONS
    ):
        _fail(
            "WRAPPER_PENDING_RESERVATION_COUNT_INVALID",
            "The run-root wrapper finalization reservation count is invalid.",
            stage="TRANSACTION",
            cleanup_safe=False,
        )
    return tuple(objects)


def _evidence_object_reservations(layout: RunLayout, root: Path) -> tuple[dict[str, object], ...]:
    """Enumerate every create-once evidence object before its first write."""
    return _evidence_object_reservation_blueprint(
        PurePosixPath(layout.run_root.relative_to(root).as_posix())
    )


def _persistent_path_state(
    path: Path,
    root: Path,
    *,
    maximum_bytes: int,
    stage: str,
) -> dict[str, object]:
    """Describe one exact reserved path without following aliases."""
    if not os.path.lexists(path):
        return {"state": "ABSENT", "type": "ABSENT"}
    details = path.lstat()
    if _is_reparse(details):
        _fail(
            "PERSISTENT_OBJECT_ALIAS",
            "A reserved persistent object became an alias.",
            stage=stage,
            cleanup_safe=False,
        )
    if stat.S_ISDIR(details.st_mode):
        identity = _directory_identity(path, stage=stage)
        return {
            "state": "PRESENT",
            "type": "DIRECTORY",
            "device": identity.device,
            "inode": identity.inode,
        }
    if not stat.S_ISREG(details.st_mode) or details.st_nlink != 1:
        _fail(
            "PERSISTENT_OBJECT_INVALID",
            "A reserved persistent object is not one direct regular file.",
            stage=stage,
            cleanup_safe=False,
        )
    payload = _read_direct_file(
        path,
        root,
        maximum=maximum_bytes,
        stage=stage,
        expected_identity=details,
    )
    return {
        "state": "PRESENT",
        "type": "FILE",
        "bytes": len(payload),
        "sha256": _sha256(payload),
        "device": details.st_dev,
        "inode": details.st_ino,
    }


def _transaction_reference(path: Path, payload: bytes, root: Path) -> dict[str, object]:
    return {
        "path": path.relative_to(root).as_posix(),
        "bytes": len(payload),
        "sha256": _sha256(payload),
    }


def _begin_evidence_transaction(
    layout: RunLayout,
    root: Path,
    *,
    reproduction_id: str,
    scenario: str,
    monotonic_deadline: float,
) -> EvidenceTransaction:
    """Publish transaction genesis before Git or child execution."""
    reservations = _evidence_object_reservations(layout, root)
    reservation_payload = _canonical_json_bytes(
        list(reservations), maximum=MAX_INVENTORY_PROJECTION_BYTES
    )
    transaction = EvidenceTransaction(
        root=root,
        layout=layout,
        reproduction_id=reproduction_id,
        scenario=scenario,
        reserved_objects=reservations,
        reservation_sha256=_sha256(reservation_payload),
    )
    admission_inventory = _streaming_tree_inventory(
        layout.run_root,
        root,
        monotonic_deadline=monotonic_deadline,
        stage="TRANSACTION_GENESIS",
    )
    if any(os.path.lexists(root / str(item["path"]).replace("/", os.sep)) for item in reservations):
        _fail(
            "EVIDENCE_RESERVATION_COLLISION",
            "A reserved create-once evidence path existed before genesis.",
            stage="TRANSACTION_GENESIS",
            cleanup_safe=False,
        )
    genesis = {
        "schema_version": "mrie.phase3d_evidence_transaction.v1",
        "transaction_id": f"trusted-synthetic:{reproduction_id}:1",
        "sequence": 0,
        "phase": "GENESIS",
        "reproduction_id": reproduction_id,
        "scenario": scenario,
        "predecessor": None,
        "reservation_sha256": transaction.reservation_sha256,
        "reserved_objects": list(reservations),
        "detailed_evidence_capacity": {
            "maximum_final_files": MAX_DETAILED_EVIDENCE_FINALS,
            "reserved_final_files": MAX_DETAILED_EVIDENCE_FINALS,
            "scope": "RULE80_CREATE_ONCE_ARTIFACT_FINALS_ONLY",
        },
        "wrapper_finalization_reservation": {
            "reserved_pending_paths": MAX_RESERVED_WRAPPER_PENDING_FINALIZATIONS,
            "scope": "RUN_ROOT_WRAPPER_FINALIZATION_ONLY__NOT_DETAILED_ARTIFACT_CAP",
        },
        "admission_inventory": admission_inventory,
        "namespace_identities": {
            "run_root": asdict(layout.run_root_identity),
            "evidence": asdict(layout.evidence_identity),
            "artifacts": asdict(layout.artifacts_identity),
            "scratch": asdict(layout.scratch_identity),
            "output": asdict(layout.output_identity),
        },
        "activation": "NOT_APPLICABLE_TRUSTED_SYNTHETIC_REHEARSAL",
        "rollback": "NOT_ATTEMPTED_AT_GENESIS",
        "quarantine": "RUN_ROOT_CREATE_ONCE_RETAINED_UNTIL_TERMINAL",
    }
    genesis |= _reduced_assurance_disclosures(process_tree_containment="UNPROVABLE")
    payload = _canonical_json_bytes(genesis, maximum=MAX_INVENTORY_PROJECTION_BYTES)
    path = layout.artifacts / "transaction-000-genesis.json"
    _write_new(path, payload, root, stage="TRANSACTION_GENESIS")
    transaction.transitions.append(_transaction_reference(path, payload, root))
    return transaction


def _publish_transaction_transition(
    transaction: EvidenceTransaction,
    *,
    filename: str,
    sequence: int,
    phase: str,
    details: Mapping[str, object],
) -> dict[str, object]:
    """Append one immutable transaction transition bound to its exact predecessor."""
    reserved = {str(item["path"]): item for item in transaction.reserved_objects}
    path = transaction.layout.artifacts / filename
    relative = path.relative_to(transaction.root).as_posix()
    reservation = reserved.get(relative)
    if reservation is None or reservation.get("classification") not in {
        "TRANSACTION",
        "RECOVERY",
    }:
        _fail(
            "TRANSACTION_PATH_UNRESERVED",
            "A transaction transition escaped its exact reservation.",
            stage="TRANSACTION",
            cleanup_safe=False,
        )
    known_index = next(
        (
            index
            for index, reference in enumerate(transaction.transitions)
            if reference.get("path") == relative
        ),
        None,
    )
    expected_predecessor = (
        transaction.transitions[known_index - 1]
        if known_index is not None and known_index > 0
        else transaction.transitions[-1]
    )
    if os.path.lexists(path):
        payload = _read_direct_file(
            path,
            transaction.root,
            maximum=int(reservation["maximum_bytes"]),
            stage="TRANSACTION_RECOVERY",
        )
        existing = _load_canonical_object(
            payload,
            maximum=int(reservation["maximum_bytes"]),
            stage="TRANSACTION_RECOVERY",
        )
        expected_keys = {
            "details",
            "phase",
            "predecessor",
            "reproduction_id",
            "reservation_sha256",
            "scenario",
            "schema_version",
            "sequence",
            "transaction_id",
        } | REDUCED_ASSURANCE_DISCLOSURE_KEYS
        if (
            set(existing) != expected_keys
            or existing.get("schema_version") != "mrie.phase3d_evidence_transaction.v1"
            or existing.get("transaction_id")
            != f"trusted-synthetic:{transaction.reproduction_id}:1"
            or existing.get("sequence") != sequence
            or existing.get("phase") != phase
            or existing.get("reproduction_id") != transaction.reproduction_id
            or existing.get("scenario") != transaction.scenario
            or existing.get("predecessor") != expected_predecessor
            or existing.get("reservation_sha256") != transaction.reservation_sha256
            or existing.get("details") != dict(details)
        ):
            _fail(
                "TRANSACTION_RECOVERY_INVALID",
                "An interrupted transaction transition could not be recovered exactly.",
                stage="TRANSACTION_RECOVERY",
                cleanup_safe=False,
            )
        _validate_reduced_assurance_disclosures(
            existing,
            process_tree_containment="UNPROVABLE",
            stage="TRANSACTION_RECOVERY",
        )
        reference = _transaction_reference(path, payload, transaction.root)
        if known_index is not None:
            if reference != transaction.transitions[known_index]:
                _fail(
                    "TRANSACTION_REFERENCE_DRIFT",
                    "A retained transaction reference drifted from its exact bytes.",
                    stage="TRANSACTION_RECOVERY",
                    cleanup_safe=False,
                )
        else:
            transaction.transitions.append(reference)
        return reference
    if known_index is not None:
        _fail(
            "TRANSACTION_REFERENCE_MISSING",
            "A retained transaction reference no longer has a direct file.",
            stage="TRANSACTION_RECOVERY",
            cleanup_safe=False,
        )
    record = {
        "schema_version": "mrie.phase3d_evidence_transaction.v1",
        "transaction_id": f"trusted-synthetic:{transaction.reproduction_id}:1",
        "sequence": sequence,
        "phase": phase,
        "reproduction_id": transaction.reproduction_id,
        "scenario": transaction.scenario,
        "predecessor": dict(transaction.transitions[-1]),
        "reservation_sha256": transaction.reservation_sha256,
        "details": dict(details),
    }
    record |= _reduced_assurance_disclosures(process_tree_containment="UNPROVABLE")
    payload = _canonical_json_bytes(record, maximum=int(reservation["maximum_bytes"]))
    _write_new(path, payload, transaction.root, stage="TRANSACTION")
    reference = _transaction_reference(path, payload, transaction.root)
    transaction.transitions.append(reference)
    return reference


def _adopt_disk_only_transaction_transition(
    transaction: EvidenceTransaction,
    *,
    filename: str,
    sequence: int,
    phase: str,
    expected_primary_failure: Mapping[str, object],
    allowed_secondary_failure_codes: Sequence[str],
) -> dict[str, object]:
    """Recover a transition committed before its in-memory reference append."""
    path = transaction.layout.artifacts / filename
    reservations = {str(item["path"]): item for item in transaction.reserved_objects}
    relative = path.relative_to(transaction.root).as_posix()
    reservation = reservations.get(relative)
    if reservation is None or reservation.get("classification") != "RECOVERY":
        _fail(
            "TRANSACTION_RECOVERY_PATH_INVALID",
            "A disk-only recovery transition escaped its reservation.",
            stage="TRANSACTION_RECOVERY",
            cleanup_safe=False,
        )
    payload = _read_direct_file(
        path,
        transaction.root,
        maximum=int(reservation["maximum_bytes"]),
        stage="TRANSACTION_RECOVERY",
    )
    record = _load_canonical_object(
        payload,
        maximum=int(reservation["maximum_bytes"]),
        stage="TRANSACTION_RECOVERY",
    )
    details = record.get("details")
    if not isinstance(details, dict):
        _fail(
            "TRANSACTION_RECOVERY_INVALID",
            "A disk-only recovery transition has invalid details.",
            stage="TRANSACTION_RECOVERY",
            cleanup_safe=False,
        )
    _validate_failure_transition_details(
        transaction,
        details,
        sequence=sequence,
        expected_primary_failure=expected_primary_failure,
        allowed_secondary_failure_codes=allowed_secondary_failure_codes,
    )
    return _publish_transaction_transition(
        transaction,
        filename=filename,
        sequence=sequence,
        phase=phase,
        details=details,
    )


def _validate_failure_transition_details(
    transaction: EvidenceTransaction,
    details: Mapping[str, object],
    *,
    sequence: int,
    expected_primary_failure: Mapping[str, object] | None = None,
    allowed_secondary_failure_codes: Sequence[str] | None = None,
) -> None:
    """Validate a fail-closed generation independently of its retained payload."""
    expected_keys = {
        "application_capacity_evidence",
        "cleanup",
        "coordinator_evidence",
        "output_disposition",
        "persistent_snapshot",
        "post_cutoff_creation_policy",
        "primary_failure",
        "scratch_disposition",
        "secondary_failure_codes",
        "status",
    }
    primary_failure = details.get("primary_failure")
    secondary_failure_codes = details.get("secondary_failure_codes")
    cleanup = details.get("cleanup")
    if (
        sequence not in range(900, 908)
        or set(details) != expected_keys
        or details.get("status") != "FAIL_CLOSED"
        or not isinstance(primary_failure, dict)
        or set(primary_failure) != {"terminal_stage", "reason_code", "classification"}
        or any(
            not isinstance(primary_failure.get(key), str)
            or not primary_failure[key]
            or len(primary_failure[key]) > 256
            for key in ("terminal_stage", "reason_code", "classification")
        )
        or not isinstance(secondary_failure_codes, list)
        or len(secondary_failure_codes) > 32
        or any(
            not isinstance(code, str) or not code or len(code) > 256
            for code in secondary_failure_codes
        )
        or not isinstance(cleanup, dict)
        or set(cleanup) != {"partial_output", "scratch_environment", "uncertainty", "error_codes"}
        or cleanup.get("partial_output") not in {"REMOVED_AND_ABSENT", "UNCERTAIN"}
        or cleanup.get("scratch_environment")
        not in {
            "REMOVED_AND_ABSENT",
            "UNCERTAIN",
        }
        or type(cleanup.get("uncertainty")) is not bool
        or not isinstance(cleanup.get("error_codes"), list)
        or len(cleanup["error_codes"]) > 64
        or any(
            not isinstance(code, str) or not code or len(code) > 256
            for code in cleanup["error_codes"]
        )
    ):
        _fail(
            "TRANSACTION_RECOVERY_DETAILS_INVALID",
            "A fail-closed transaction generation has invalid bounded details.",
            stage="TRANSACTION_RECOVERY",
            cleanup_safe=False,
        )
    for key, filename, classification in (
        ("application_capacity_evidence", "application-capacity.json", "CAPACITY"),
        ("coordinator_evidence", "coordinator-evidence.json", "COORDINATOR"),
    ):
        evidence_path = transaction.layout.artifacts / filename
        evidence_reservation = next(
            (
                item
                for item in transaction.reserved_objects
                if item["path"] == evidence_path.relative_to(transaction.root).as_posix()
            ),
            None,
        )
        if (
            evidence_reservation is None
            or evidence_reservation.get("classification") != classification
        ):
            _fail(
                "TRANSACTION_RECOVERY_EVIDENCE_UNRESERVED",
                "A fail-closed generation references unreserved evidence.",
                stage="TRANSACTION_RECOVERY",
                cleanup_safe=False,
            )
        evidence_payload = _read_direct_file(
            evidence_path,
            transaction.root,
            maximum=int(evidence_reservation["maximum_bytes"]),
            stage="TRANSACTION_RECOVERY",
        )
        if details.get(key) != _transaction_reference(
            evidence_path,
            evidence_payload,
            transaction.root,
        ):
            _fail(
                "TRANSACTION_RECOVERY_EVIDENCE_BINDING_INVALID",
                "A fail-closed generation has an invalid exact evidence reference.",
                stage="TRANSACTION_RECOVERY",
                cleanup_safe=False,
            )
    if expected_primary_failure is not None and primary_failure != dict(expected_primary_failure):
        _fail(
            "TRANSACTION_RECOVERY_PRIMARY_DRIFT",
            "A retained fail-closed generation changed the original primary failure.",
            stage="TRANSACTION_RECOVERY",
            cleanup_safe=False,
        )
    if allowed_secondary_failure_codes is not None:
        allowed = list(allowed_secondary_failure_codes)
        if secondary_failure_codes != allowed[: len(secondary_failure_codes)]:
            _fail(
                "TRANSACTION_RECOVERY_SECONDARY_DRIFT",
                "A retained fail-closed generation has an invalid secondary-failure prefix.",
                stage="TRANSACTION_RECOVERY",
                cleanup_safe=False,
            )

    snapshot_phase = f"RECOVERY_{sequence}"
    snapshot_path = transaction.layout.artifacts / f"namespace-recovery-{sequence}.json"
    reservation = next(
        (
            item
            for item in transaction.reserved_objects
            if item["path"] == snapshot_path.relative_to(transaction.root).as_posix()
        ),
        None,
    )
    if reservation is None or reservation.get("classification") != "CENSUS":
        _fail(
            "TRANSACTION_RECOVERY_SNAPSHOT_UNRESERVED",
            "A fail-closed generation references an unreserved recovery census.",
            stage="TRANSACTION_RECOVERY",
            cleanup_safe=False,
        )
    snapshot_payload = _read_direct_file(
        snapshot_path,
        transaction.root,
        maximum=int(reservation["maximum_bytes"]),
        stage="TRANSACTION_RECOVERY",
    )
    snapshot_document = _load_canonical_object(
        snapshot_payload,
        maximum=int(reservation["maximum_bytes"]),
        stage="TRANSACTION_RECOVERY",
    )
    _validate_persistent_object_snapshot_document(
        transaction,
        snapshot_document,
        phase=snapshot_phase,
    )
    governed = snapshot_document.get("governed_namespaces")
    if not isinstance(governed, dict):
        _fail(
            "TRANSACTION_RECOVERY_SNAPSHOT_INVALID",
            "A fail-closed generation recovery census is invalid.",
            stage="TRANSACTION_RECOVERY",
            cleanup_safe=False,
        )
    scratch_row = governed.get("scratch")
    output_row = governed.get("output")
    scratch_disposition = (
        "PRESENT"
        if isinstance(scratch_row, dict) and scratch_row.get("state") == "PRESENT"
        else "REMOVED_AND_ABSENT"
    )
    output_disposition = (
        "PRESENT"
        if isinstance(output_row, dict) and output_row.get("state") == "PRESENT"
        else "REMOVED_AND_ABSENT"
    )
    expected_reference = _transaction_reference(
        snapshot_path,
        snapshot_payload,
        transaction.root,
    )
    if (
        details.get("persistent_snapshot") != expected_reference
        or details.get("scratch_disposition") != scratch_disposition
        or details.get("output_disposition") != output_disposition
        or details.get("post_cutoff_creation_policy")
        != snapshot_document.get("post_cutoff_creation_policy")
        or (
            scratch_disposition == "REMOVED_AND_ABSENT"
            and cleanup.get("scratch_environment") != "REMOVED_AND_ABSENT"
        )
        or (scratch_disposition == "PRESENT" and cleanup.get("scratch_environment") != "UNCERTAIN")
        or (
            output_disposition == "REMOVED_AND_ABSENT"
            and cleanup.get("partial_output") != "REMOVED_AND_ABSENT"
        )
        or (output_disposition == "PRESENT" and cleanup.get("partial_output") != "UNCERTAIN")
        or (
            (
                scratch_disposition == "PRESENT"
                or output_disposition == "PRESENT"
                or bool(cleanup["error_codes"])
            )
            and cleanup.get("uncertainty") is not True
        )
    ):
        _fail(
            "TRANSACTION_RECOVERY_SNAPSHOT_BINDING_INVALID",
            "A fail-closed generation does not exactly bind its recovery census.",
            stage="TRANSACTION_RECOVERY",
            cleanup_safe=False,
        )


def _transaction_chain_evidence(transaction: EvidenceTransaction) -> dict[str, object]:
    snapshot_order = (
        "ADMISSION",
        "PRETERMINAL",
        "CLEANUP",
        *(f"RECOVERY_{value}" for value in range(900, 908)),
    )
    ordered_snapshots = [
        dict(transaction.persistent_snapshots[phase])
        for phase in snapshot_order
        if phase in transaction.persistent_snapshots
    ]
    return {
        "schema_version": "mrie.phase3d_evidence_transaction_chain.v1",
        "transaction_id": f"trusted-synthetic:{transaction.reproduction_id}:1",
        "reservation_sha256": transaction.reservation_sha256,
        "transition_count": len(transaction.transitions),
        "genesis": dict(transaction.transitions[0]),
        "tip": dict(transaction.transitions[-1]),
        "activation": "NOT_APPLICABLE_TRUSTED_SYNTHETIC_REHEARSAL",
        "persistent_snapshots": ordered_snapshots,
        "persistent_disposition_chain": {
            name: [
                {
                    "phase": snapshot["phase"],
                    "disposition": snapshot[f"{name}_disposition"],
                }
                for snapshot in ordered_snapshots
            ]
            for name in ("scratch", "output")
        },
    }


def _compact_transaction_chain_evidence(
    transaction: EvidenceTransaction,
) -> dict[str, object]:
    """Bind the chain and census identities without embedding large cutoff policies."""
    expanded = _transaction_chain_evidence(transaction)
    compact_snapshots = [
        {
            "phase": snapshot["phase"],
            "reference": snapshot["reference"],
            "reservation_sha256": snapshot["reservation_sha256"],
            "scratch_disposition": snapshot["scratch_disposition"],
            "output_disposition": snapshot["output_disposition"],
            "post_cutoff_creation_policy_sha256": _sha256(
                _canonical_json_bytes(
                    snapshot["post_cutoff_creation_policy"],
                    maximum=MAX_INVENTORY_PROJECTION_BYTES,
                )
            ),
        }
        for snapshot in expanded["persistent_snapshots"]
    ]
    return {
        "schema_version": "mrie.phase3d_evidence_transaction_chain_compact.v1",
        "transaction_id": expanded["transaction_id"],
        "reservation_sha256": expanded["reservation_sha256"],
        "transition_count": expanded["transition_count"],
        "genesis": expanded["genesis"],
        "tip": expanded["tip"],
        "persistent_snapshots": compact_snapshots,
    }


def _bind_validated_output_expectation(
    transaction: EvidenceTransaction,
    inventory: Mapping[str, object],
    capacity: Mapping[str, object],
) -> None:
    """Retain the authenticated output identities used by every later census."""
    expected_inventory = dict(inventory)
    expected_capacity = dict(capacity)
    if set(expected_inventory) != {"file_count", "total_bytes", "sha256"} or set(
        expected_capacity
    ) != {"directory_count", "entry_count", "file_count", "total_bytes", "sha256"}:
        _fail(
            "PERSISTENT_OUTPUT_EXPECTATION_INVALID",
            "Validated output evidence has an invalid exact schema.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    if transaction.validated_output_inventory is not None:
        if (
            transaction.validated_output_inventory != expected_inventory
            or transaction.validated_output_capacity != expected_capacity
        ):
            _fail(
                "PERSISTENT_OUTPUT_EXPECTATION_DRIFT",
                "Validated output evidence changed within one transaction.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )
        return
    with _defer_sigint_during_native_transition():
        transaction.validated_output_inventory = expected_inventory
        transaction.validated_output_capacity = expected_capacity


def _bind_validated_accepted_expectation(
    transaction: EvidenceTransaction,
    *,
    snapshot_id: str,
    inventory: Mapping[str, object],
    capacity: Mapping[str, object],
) -> None:
    """Retain the authenticated accepted-reference identities for every later census."""
    expected_inventory = dict(inventory)
    expected_capacity = dict(capacity)
    if (
        not SNAPSHOT_ID_PATTERN.fullmatch(snapshot_id)
        or set(expected_inventory) != {"file_count", "total_bytes", "sha256"}
        or set(expected_capacity)
        != {"directory_count", "entry_count", "file_count", "total_bytes", "sha256"}
    ):
        _fail(
            "PERSISTENT_ACCEPTED_EXPECTATION_INVALID",
            "Validated accepted-reference evidence has an invalid exact schema.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    if transaction.validated_accepted_inventory is not None:
        if (
            transaction.validated_accepted_snapshot_id != snapshot_id
            or transaction.validated_accepted_inventory != expected_inventory
            or transaction.validated_accepted_capacity != expected_capacity
        ):
            _fail(
                "PERSISTENT_ACCEPTED_EXPECTATION_DRIFT",
                "Validated accepted-reference evidence changed within one transaction.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )
        return
    with _defer_sigint_during_native_transition():
        transaction.validated_accepted_snapshot_id = snapshot_id
        transaction.validated_accepted_inventory = expected_inventory
        transaction.validated_accepted_capacity = expected_capacity


def _bind_validated_candidate_expectations(
    transaction: EvidenceTransaction,
    *,
    snapshot_id: str,
    accepted_inventory: Mapping[str, object],
    accepted_capacity: Mapping[str, object],
    output_inventory: Mapping[str, object],
    output_capacity: Mapping[str, object],
) -> None:
    """Bind both authenticated namespaces as one interruption-atomic handoff."""
    expected_accepted_inventory = dict(accepted_inventory)
    expected_accepted_capacity = dict(accepted_capacity)
    expected_output_inventory = dict(output_inventory)
    expected_output_capacity = dict(output_capacity)
    inventory_keys = {"file_count", "total_bytes", "sha256"}
    capacity_keys = {
        "directory_count",
        "entry_count",
        "file_count",
        "total_bytes",
        "sha256",
    }
    if (
        not SNAPSHOT_ID_PATTERN.fullmatch(snapshot_id)
        or set(expected_accepted_inventory) != inventory_keys
        or set(expected_accepted_capacity) != capacity_keys
    ):
        _fail(
            "PERSISTENT_ACCEPTED_EXPECTATION_INVALID",
            "Validated accepted-reference evidence has an invalid exact schema.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    if (
        set(expected_output_inventory) != inventory_keys
        or set(expected_output_capacity) != capacity_keys
    ):
        _fail(
            "PERSISTENT_OUTPUT_EXPECTATION_INVALID",
            "Validated output evidence has an invalid exact schema.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    accepted_bound = any(
        value is not None
        for value in (
            transaction.validated_accepted_snapshot_id,
            transaction.validated_accepted_inventory,
            transaction.validated_accepted_capacity,
        )
    )
    output_bound = any(
        value is not None
        for value in (
            transaction.validated_output_inventory,
            transaction.validated_output_capacity,
        )
    )
    if accepted_bound and (
        transaction.validated_accepted_snapshot_id != snapshot_id
        or transaction.validated_accepted_inventory != expected_accepted_inventory
        or transaction.validated_accepted_capacity != expected_accepted_capacity
    ):
        _fail(
            "PERSISTENT_ACCEPTED_EXPECTATION_DRIFT",
            "Validated accepted-reference evidence changed within one transaction.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    if output_bound and (
        transaction.validated_output_inventory != expected_output_inventory
        or transaction.validated_output_capacity != expected_output_capacity
    ):
        _fail(
            "PERSISTENT_OUTPUT_EXPECTATION_DRIFT",
            "Validated output evidence changed within one transaction.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    if accepted_bound != output_bound:
        _fail(
            "PERSISTENT_CANDIDATE_EXPECTATION_PARTIAL",
            "Authenticated accepted-reference and output evidence are only partially bound.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    if accepted_bound:
        return
    with _defer_sigint_during_native_transition():
        transaction.validated_accepted_snapshot_id = snapshot_id
        transaction.validated_accepted_inventory = expected_accepted_inventory
        transaction.validated_accepted_capacity = expected_accepted_capacity
        transaction.validated_output_inventory = expected_output_inventory
        transaction.validated_output_capacity = expected_output_capacity


def _validate_planned_persistent_namespace(
    transaction: EvidenceTransaction,
    *,
    monotonic_deadline: float,
    phase: str,
) -> None:
    """Reject every unplanned file or directory before a census can bless it."""
    layout = transaction.layout

    def direct_entries(path: Path) -> dict[str, str]:
        _remaining_seconds(monotonic_deadline, stage="PERSISTENT_OBJECT_EVIDENCE")
        identity = _directory_identity(path, stage="PERSISTENT_OBJECT_EVIDENCE")
        observed: dict[str, str] = {}
        folded: set[str] = set()
        with os.scandir(path) as entries:
            for entry in entries:
                _remaining_seconds(
                    monotonic_deadline,
                    stage="PERSISTENT_OBJECT_EVIDENCE",
                )
                details = entry.stat(follow_symlinks=False)
                if (
                    not entry.name
                    or entry.name in {".", ".."}
                    or entry.name.casefold() in folded
                    or _is_reparse(details)
                ):
                    _fail(
                        "PERSISTENT_NAMESPACE_MEMBER_INVALID",
                        "A planned persistent namespace contains an ambiguous member.",
                        stage="PERSISTENT_OBJECT_EVIDENCE",
                        cleanup_safe=False,
                    )
                folded.add(entry.name.casefold())
                if stat.S_ISDIR(details.st_mode):
                    kind = "DIRECTORY"
                elif stat.S_ISREG(details.st_mode) and details.st_nlink == 1:
                    kind = "FILE"
                else:
                    _fail(
                        "PERSISTENT_NAMESPACE_MEMBER_INVALID",
                        "A planned persistent namespace contains a non-direct member.",
                        stage="PERSISTENT_OBJECT_EVIDENCE",
                        cleanup_safe=False,
                    )
                observed[entry.name] = kind
        _require_same_directory(path, identity, stage="PERSISTENT_OBJECT_EVIDENCE")
        return observed

    root_entries = direct_entries(layout.run_root)
    reserved_root_files = {
        PurePosixPath(str(item["path"])).name
        for item in transaction.reserved_objects
        if PurePosixPath(str(item["path"])).parent
        == PurePosixPath(layout.run_root.relative_to(transaction.root).as_posix())
    }
    allowed_root = {"fixtures": "DIRECTORY", "evidence": "DIRECTORY"} | {
        name: "FILE" for name in reserved_root_files
    }
    if os.path.lexists(layout.scratch):
        allowed_root[layout.scratch.name] = "DIRECTORY"
    if root_entries != {name: allowed_root[name] for name in root_entries if name in allowed_root}:
        _fail(
            "PERSISTENT_NAMESPACE_UNPLANNED_MEMBER",
            "The run root contains an unplanned file or directory.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    if direct_entries(layout.evidence) != {layout.artifacts.name: "DIRECTORY"}:
        _fail(
            "PERSISTENT_NAMESPACE_UNPLANNED_MEMBER",
            "The evidence namespace contains an unplanned member.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    artifact_entries = direct_entries(layout.artifacts)
    reserved_artifact_files = {
        PurePosixPath(str(item["path"])).name
        for item in transaction.reserved_objects
        if PurePosixPath(str(item["path"])).parent
        == PurePosixPath(layout.artifacts.relative_to(transaction.root).as_posix())
    }
    if any(
        kind != "FILE" or name not in reserved_artifact_files
        for name, kind in artifact_entries.items()
    ):
        _fail(
            "PERSISTENT_NAMESPACE_UNPLANNED_MEMBER",
            "The evidence-artifact namespace contains an unreserved member.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    if direct_entries(layout.fixtures) != {"project": "DIRECTORY"}:
        _fail(
            "PERSISTENT_NAMESPACE_UNPLANNED_MEMBER",
            "The fixture namespace contains an unplanned member.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )

    fixture_files, _fixture_directories, _fixture_identity = _capture_direct_tree(
        layout.fixtures / "project",
        transaction.root,
        monotonic_deadline=monotonic_deadline,
        max_members=MAX_ARCHIVE_MEMBERS,
        stage="PERSISTENT_OBJECT_EVIDENCE",
    )
    frozen_contract = {
        str(item["path"]): item
        for item in (*SYNTHETIC_CONTROL_FROZEN_MEMBERS, *SYNTHETIC_FIXTURE_FROZEN_MEMBERS)
    }
    frozen_paths = set(frozen_contract)
    observed_fixture_payloads = {
        path.relative_to(layout.fixtures / "project").as_posix(): payload
        for path, payload in fixture_files
    }
    observed_fixture_paths = set(observed_fixture_payloads)
    output_prefix = layout.output.relative_to(layout.fixtures / "project").as_posix() + "/"
    accepted_root = PurePosixPath("data/silver/accepted")
    accepted_prefix = accepted_root.as_posix() + "/"
    if any(
        path not in frozen_paths
        and not path.startswith(output_prefix)
        and not path.startswith(accepted_prefix)
        for path in observed_fixture_paths
    ):
        _fail(
            "PERSISTENT_FIXTURE_NAMESPACE_UNPLANNED_MEMBER",
            "The fixture project contains a file outside its frozen or output manifest.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    for frozen_path in observed_fixture_paths & frozen_paths:
        payload = observed_fixture_payloads[frozen_path]
        contract = frozen_contract[frozen_path]
        if len(payload) != contract["bytes"] or _sha256(payload) != contract["sha256"]:
            _fail(
                "PERSISTENT_FROZEN_FIXTURE_DRIFT",
                "A present frozen fixture member drifted from its exact identity.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )
    if (
        transaction.validated_output_inventory is not None
        or transaction.validated_accepted_inventory is not None
    ) and observed_fixture_paths & frozen_paths != frozen_paths:
        _fail(
            "PERSISTENT_FROZEN_FIXTURE_INCOMPLETE",
            "Authenticated candidate evidence lacks a complete frozen fixture.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )

    frozen_directories = {
        ancestor
        for value in frozen_paths
        for ancestor in PurePosixPath(value).parents
        if ancestor != PurePosixPath(".")
    }
    output_root = PurePosixPath(output_prefix.removesuffix("/"))
    planned_directories = (
        frozen_directories
        | {output_root, accepted_root}
        | {parent for parent in output_root.parents if parent != PurePosixPath(".")}
        | {parent for parent in accepted_root.parents if parent != PurePosixPath(".")}
    )
    entry_count = 0

    def validate_directories(current: Path) -> None:
        nonlocal entry_count
        identity = _directory_identity(current, stage="PERSISTENT_OBJECT_EVIDENCE")
        with os.scandir(current) as entries:
            for entry in entries:
                details = entry.stat(follow_symlinks=False)
                entry_count += 1
                if entry_count > MAX_NAMESPACE_ENTRIES:
                    _fail(
                        "PERSISTENT_NAMESPACE_TOO_MANY_MEMBERS",
                        "The fixture namespace exceeded its bounded member count.",
                        stage="PERSISTENT_OBJECT_EVIDENCE",
                    )
                if _is_reparse(details):
                    _fail(
                        "PERSISTENT_NAMESPACE_MEMBER_INVALID",
                        "The fixture namespace contains an alias.",
                        stage="PERSISTENT_OBJECT_EVIDENCE",
                    )
                if not stat.S_ISDIR(details.st_mode):
                    continue
                member = current / entry.name
                relative = PurePosixPath(member.relative_to(layout.fixtures / "project").as_posix())
                if (
                    relative not in planned_directories
                    and output_root not in relative.parents
                    and accepted_root not in relative.parents
                ):
                    _fail(
                        "PERSISTENT_FIXTURE_NAMESPACE_UNPLANNED_MEMBER",
                        "The fixture project contains an unplanned directory.",
                        stage="PERSISTENT_OBJECT_EVIDENCE",
                        cleanup_safe=False,
                    )
                validate_directories(member)
        _require_same_directory(current, identity, stage="PERSISTENT_OBJECT_EVIDENCE")

    validate_directories(layout.fixtures / "project")

    accepted_path = layout.fixtures / "project" / Path(accepted_root)
    if phase == "ADMISSION" and os.path.lexists(accepted_path):
        _fail(
            "PERSISTENT_ACCEPTED_MEMBER_UNVALIDATED",
            "The admission census found an accepted reference before worker execution.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    if transaction.validated_accepted_inventory is not None:
        snapshot_id = transaction.validated_accepted_snapshot_id
        if not isinstance(snapshot_id, str) or not os.path.lexists(accepted_path):
            _fail(
                "PERSISTENT_ACCEPTED_EXPECTATION_MISSING",
                f"The {phase} census lost authenticated accepted-reference evidence.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )
        accepted_entries = direct_entries(accepted_path)
        if accepted_entries != {snapshot_id: "DIRECTORY"}:
            _fail(
                "PERSISTENT_ACCEPTED_EXPECTATION_DRIFT",
                f"The {phase} accepted-reference root drifted from its authenticated snapshot.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )
        current_accepted_inventory = _tree_inventory(
            accepted_path / snapshot_id,
            transaction.root,
            monotonic_deadline=monotonic_deadline,
        )
        current_accepted_capacity = _streaming_tree_inventory(
            accepted_path,
            transaction.root,
            monotonic_deadline=monotonic_deadline,
            stage="PERSISTENT_OBJECT_EVIDENCE",
        )
        if (
            current_accepted_inventory != transaction.validated_accepted_inventory
            or current_accepted_capacity != transaction.validated_accepted_capacity
        ):
            _fail(
                "PERSISTENT_ACCEPTED_EXPECTATION_DRIFT",
                f"The {phase} accepted-reference namespace drifted from authenticated evidence.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )

    ledger = _APPLICATION_CAPACITY_LEDGER
    if ledger is None or Path(os.path.abspath(ledger.run_root)) != Path(
        os.path.abspath(layout.run_root)
    ):
        _fail(
            "PERSISTENT_NAMESPACE_CAPACITY_LEDGER_MISSING",
            "Persistent namespace validation lacks its exact run-scoped ledger.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )

    if os.path.lexists(layout.scratch):
        scratch_key = os.path.normcase(str(Path(os.path.abspath(layout.scratch))))
        if scratch_key not in ledger.reserved_directories:
            _fail(
                "PERSISTENT_SCRATCH_ROOT_UNRESERVED",
                "The scratch namespace lacks its exact parent reservation.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )
        observed_child_files: set[str] = set()
        scratch_entries = 0

        def validate_scratch(current: Path, depth: int) -> None:
            nonlocal scratch_entries
            if depth > MAX_CLEANUP_DEPTH:
                _fail(
                    "PERSISTENT_NAMESPACE_DEPTH_LIMIT",
                    "The scratch namespace exceeded its governed depth bound.",
                    stage="PERSISTENT_OBJECT_EVIDENCE",
                    cleanup_safe=False,
                )
            identity = _directory_identity(current, stage="PERSISTENT_OBJECT_EVIDENCE")
            with os.scandir(current) as entries:
                for entry in entries:
                    _remaining_seconds(
                        monotonic_deadline,
                        stage="PERSISTENT_OBJECT_EVIDENCE",
                    )
                    scratch_entries += 1
                    if scratch_entries > MAX_NAMESPACE_ENTRIES:
                        _fail(
                            "PERSISTENT_NAMESPACE_TOO_MANY_MEMBERS",
                            "The scratch namespace exceeded its governed member bound.",
                            stage="PERSISTENT_OBJECT_EVIDENCE",
                            cleanup_safe=False,
                        )
                    details = entry.stat(follow_symlinks=False)
                    member = Path(entry.path)
                    key = os.path.normcase(str(Path(os.path.abspath(member))))
                    if _is_reparse(details):
                        _fail(
                            "PERSISTENT_NAMESPACE_MEMBER_INVALID",
                            "The scratch namespace contains an alias.",
                            stage="PERSISTENT_OBJECT_EVIDENCE",
                            cleanup_safe=False,
                        )
                    if stat.S_ISDIR(details.st_mode):
                        if key not in ledger.reserved_directories:
                            _fail(
                                "PERSISTENT_SCRATCH_MEMBER_UNPLANNED",
                                "The scratch namespace contains an unreserved directory.",
                                stage="PERSISTENT_OBJECT_EVIDENCE",
                                cleanup_safe=False,
                            )
                        validate_scratch(member, depth + 1)
                        continue
                    if not stat.S_ISREG(details.st_mode) or details.st_nlink != 1:
                        _fail(
                            "PERSISTENT_NAMESPACE_MEMBER_INVALID",
                            "The scratch namespace contains a non-direct file.",
                            stage="PERSISTENT_OBJECT_EVIDENCE",
                            cleanup_safe=False,
                        )
                    child_identity = ledger.validated_child_files.get(key)
                    if key not in ledger.reserved_files and child_identity is None:
                        _fail(
                            "PERSISTENT_SCRATCH_MEMBER_UNPLANNED",
                            "The scratch namespace contains an unreserved file.",
                            stage="PERSISTENT_OBJECT_EVIDENCE",
                            cleanup_safe=False,
                        )
                    if child_identity is not None:
                        observed_child_files.add(key)
                        payload = _read_direct_file(
                            member,
                            transaction.root,
                            maximum=max(1, int(child_identity["bytes"])),
                            stage="PERSISTENT_OBJECT_EVIDENCE",
                            expected_identity=details,
                        )
                        if (
                            len(payload) != child_identity["bytes"]
                            or _sha256(payload) != child_identity["sha256"]
                        ):
                            _fail(
                                "PERSISTENT_VALIDATED_CHILD_FILE_DRIFT",
                                "A validated child file drifted before census publication.",
                                stage="PERSISTENT_OBJECT_EVIDENCE",
                                cleanup_safe=False,
                            )
            _require_same_directory(current, identity, stage="PERSISTENT_OBJECT_EVIDENCE")

        validate_scratch(layout.scratch, 0)
        if phase == "PRETERMINAL":
            expected_child_files = {
                key
                for key in ledger.validated_child_files
                if key == scratch_key or key.startswith(scratch_key + os.sep)
            }
            if observed_child_files != expected_child_files:
                _fail(
                    "PERSISTENT_VALIDATED_CHILD_FILE_MISSING",
                    "A validated scratch child file is absent at the preterminal census.",
                    stage="PERSISTENT_OBJECT_EVIDENCE",
                    cleanup_safe=False,
                )

    if os.path.lexists(layout.output):
        current_output_inventory = _tree_inventory(
            layout.output,
            transaction.root,
            monotonic_deadline=monotonic_deadline,
        )
        current_output_capacity = _streaming_tree_inventory(
            layout.output,
            transaction.root,
            monotonic_deadline=monotonic_deadline,
            stage="PERSISTENT_OBJECT_EVIDENCE",
        )
        if transaction.validated_output_inventory is None:
            if phase == "ADMISSION" and any(
                current_output_capacity[key] != 0
                for key in ("file_count", "directory_count", "entry_count", "total_bytes")
            ):
                _fail(
                    "PERSISTENT_OUTPUT_MEMBER_UNVALIDATED",
                    "The admission census found output before authenticated worker evidence.",
                    stage="PERSISTENT_OBJECT_EVIDENCE",
                    cleanup_safe=False,
                )
        elif (
            current_output_inventory != transaction.validated_output_inventory
            or current_output_capacity != transaction.validated_output_capacity
        ):
            _fail(
                "PERSISTENT_OUTPUT_EXPECTATION_DRIFT",
                f"The {phase} output namespace drifted from authenticated worker evidence.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )
    elif transaction.validated_output_inventory is not None:
        _fail(
            "PERSISTENT_OUTPUT_EXPECTATION_MISSING",
            f"The {phase} census lost authenticated worker output.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )


def _persistent_object_evidence(
    transaction: EvidenceTransaction,
    *,
    monotonic_deadline: float,
    phase: str,
) -> dict[str, object]:
    """Reconcile the whole run namespace and every reserved persistent path."""
    layout = transaction.layout
    root = transaction.root
    _validate_planned_persistent_namespace(
        transaction,
        monotonic_deadline=monotonic_deadline,
        phase=phase,
    )
    namespace_inventories: dict[str, object] = {}
    for name, path in (
        ("run_root", layout.run_root),
        ("evidence", layout.evidence),
        ("artifacts", layout.artifacts),
    ):
        namespace_inventories[name] = _streaming_tree_inventory(
            path,
            root,
            monotonic_deadline=monotonic_deadline,
            stage="PERSISTENT_OBJECT_EVIDENCE",
        )
    for name, path in (
        ("scratch", layout.scratch),
        ("source", layout.scratch / "source"),
        ("wheelhouse", layout.scratch / "wheelhouse"),
        ("output", layout.output),
    ):
        namespace_inventories[name] = (
            _streaming_tree_inventory(
                path,
                root,
                monotonic_deadline=monotonic_deadline,
                stage="PERSISTENT_OBJECT_EVIDENCE",
            )
            if os.path.lexists(path)
            else {"state": "ABSENT"}
        )
    governed_namespaces: dict[str, object] = {}
    for name, path in (
        ("run_root", layout.run_root),
        ("fixtures", layout.fixtures),
        ("fixture_project", layout.fixtures / "project"),
        ("evidence", layout.evidence),
        ("artifacts", layout.artifacts),
        ("scratch", layout.scratch),
        ("source", layout.scratch / "source"),
        ("wheelhouse", layout.scratch / "wheelhouse"),
        ("output", layout.output),
    ):
        governed_namespaces[name] = {
            "path": path.relative_to(root).as_posix(),
            **_persistent_path_state(
                path,
                root,
                maximum_bytes=0,
                stage="PERSISTENT_OBJECT_EVIDENCE",
            ),
        }

    member_projections: dict[str, object] = {}
    for name, path in (
        ("fixture_project", layout.fixtures / "project"),
        ("scratch", layout.scratch),
        ("source", layout.scratch / "source"),
        ("wheelhouse", layout.scratch / "wheelhouse"),
        ("output", layout.output),
    ):
        if not os.path.lexists(path):
            member_projections[name] = {
                "state": "ABSENT",
                "directories": [],
                "members": [],
            }
            continue
        files, directories, identity = _capture_direct_tree(
            path,
            root,
            monotonic_deadline=monotonic_deadline,
            max_members=MAX_ARCHIVE_MEMBERS,
            stage="PERSISTENT_OBJECT_EVIDENCE",
        )
        member_projections[name] = _captured_member_projection(
            path,
            files,
            directories,
            identity,
        )
    objects: list[dict[str, object]] = []
    present_count = 0
    present_bytes = 0
    for reservation in transaction.reserved_objects:
        path = root / str(reservation["path"]).replace("/", os.sep)
        state = _persistent_path_state(
            path,
            root,
            maximum_bytes=int(reservation["maximum_bytes"]),
            stage="PERSISTENT_OBJECT_EVIDENCE",
        )
        if state["state"] == "PRESENT":
            present_count += 1
            present_bytes += int(state.get("bytes", 0))
        objects.append(dict(reservation) | state)
    evidence_reservations = [
        item
        for item in transaction.reserved_objects
        if str(item["path"]).startswith(f"{layout.artifacts.relative_to(root).as_posix()}/")
    ]
    namespace_budget = {
        "maximum_file_count": APPLICATION_CAPACITY_BUDGETS["maximum_file_count"],
        "maximum_directory_count": APPLICATION_CAPACITY_BUDGETS["maximum_directory_count"],
        "maximum_total_bytes": APPLICATION_CAPACITY_BUDGETS["maximum_total_bytes"],
    }
    snapshot_name = {
        "ADMISSION": "namespace-admission.json",
        "PRETERMINAL": "namespace-preterminal.json",
        "CLEANUP": "namespace-cleanup.json",
    }.get(phase)
    if phase.startswith("RECOVERY_"):
        snapshot_name = f"namespace-recovery-{phase.removeprefix('RECOVERY_')}.json"
    if snapshot_name is None:
        _fail(
            "PERSISTENT_SNAPSHOT_PHASE_INVALID",
            "A persistent-object snapshot phase is invalid.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    snapshot_relative = (layout.artifacts / snapshot_name).relative_to(root).as_posix()
    absent_reserved_paths = [str(item["path"]) for item in objects if item.get("state") == "ABSENT"]
    if phase in {"ADMISSION", "PRETERMINAL"}:
        allowed_post_cutoff_paths = list(absent_reserved_paths)
        cutoff_policy = "RESERVED_CREATE_ONCE_TRANSACTION_CONTINUES"
    else:
        tail_names = (
            {
                "application-capacity.json",
                "coordinator-evidence.json",
                "transaction-040-cleanup.json",
                "transaction-050-terminal-ready.json",
                COORDINATOR_TERMINAL_FILENAME,
                WRAPPER_TERMINAL_FILENAME,
                f"{WRAPPER_TERMINAL_FILENAME}.pending",
            }
            | {f"transaction-{value}-fail-closed.json" for value in range(900, 908)}
            | {f"namespace-recovery-{value}.json" for value in range(900, 908)}
        )
        allowed_post_cutoff_paths = [
            path
            for path in absent_reserved_paths
            if PurePosixPath(path).name in tail_names or path == snapshot_relative
        ]
        cutoff_policy = "FIXED_TERMINAL_TAIL_ONLY"
    return {
        "schema_version": "mrie.phase3d_persistent_object_evidence.v1",
        "phase": phase,
        "cutoff": {
            "capture_point": "IMMEDIATELY_BEFORE_SNAPSHOT_CREATE_ONCE_PUBLICATION",
            "snapshot_path": snapshot_relative,
            "snapshot_self_identity_included": False,
        },
        "excluded_future_paths": allowed_post_cutoff_paths,
        "post_cutoff_creation_policy": {
            "policy": cutoff_policy,
            "allowed_create_once_paths": allowed_post_cutoff_paths,
            "all_other_absent_reserved_paths": "MUST_REMAIN_ABSENT_AT_TERMINAL_CUTOFF",
        },
        "reservation_sha256": transaction.reservation_sha256,
        "configured_object_count": len(transaction.reserved_objects),
        "configured_namespace_totals": {
            "whole_run": dict(namespace_budget),
            "scratch": dict(namespace_budget),
            "output": dict(namespace_budget),
            "evidence": {
                "maximum_file_count": len(evidence_reservations),
                "maximum_directory_count": 1,
                "maximum_total_bytes": sum(
                    int(item["maximum_bytes"]) for item in evidence_reservations
                ),
            },
        },
        "observed_present_object_count": present_count,
        "observed_present_file_bytes": present_bytes,
        "reserved_objects": objects,
        "governed_namespaces": governed_namespaces,
        "namespace_inventories": namespace_inventories,
        "member_projections": member_projections,
        "unobserved_path_disclaimer": UNOBSERVED_PATH_DISCLAIMER,
    }


def _validate_persistent_object_snapshot_document(
    transaction: EvidenceTransaction,
    evidence: Mapping[str, object],
    *,
    phase: str,
    reconcile_current: bool = True,
) -> None:
    """Deep-validate one retained namespace census before adopting its bytes."""
    expected_keys = {
        "configured_namespace_totals",
        "configured_object_count",
        "cutoff",
        "excluded_future_paths",
        "governed_namespaces",
        "member_projections",
        "namespace_inventories",
        "observed_present_file_bytes",
        "observed_present_object_count",
        "phase",
        "post_cutoff_creation_policy",
        "reservation_sha256",
        "reserved_objects",
        "schema_version",
        "unobserved_path_disclaimer",
    }
    if (
        set(evidence) != expected_keys
        or evidence.get("schema_version") != "mrie.phase3d_persistent_object_evidence.v1"
        or evidence.get("phase") != phase
        or evidence.get("reservation_sha256") != transaction.reservation_sha256
        or type(evidence.get("configured_object_count")) is not int
        or evidence.get("configured_object_count") != len(transaction.reserved_objects)
        or evidence.get("unobserved_path_disclaimer") != UNOBSERVED_PATH_DISCLAIMER
    ):
        _fail(
            "PERSISTENT_SNAPSHOT_INVALID",
            "A persistent-object snapshot failed exact structural validation.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )

    cutoff = evidence.get("cutoff")
    expected_snapshot_name = {
        "ADMISSION": "namespace-admission.json",
        "PRETERMINAL": "namespace-preterminal.json",
        "CLEANUP": "namespace-cleanup.json",
    }.get(phase)
    if phase.startswith("RECOVERY_"):
        expected_snapshot_name = f"namespace-recovery-{phase.removeprefix('RECOVERY_')}.json"
    expected_snapshot_path = (
        (transaction.layout.artifacts / str(expected_snapshot_name))
        .relative_to(transaction.root)
        .as_posix()
    )
    if (
        not isinstance(cutoff, dict)
        or type(cutoff.get("snapshot_self_identity_included")) is not bool
        or cutoff
        != {
            "capture_point": "IMMEDIATELY_BEFORE_SNAPSHOT_CREATE_ONCE_PUBLICATION",
            "snapshot_path": expected_snapshot_path,
            "snapshot_self_identity_included": False,
        }
    ):
        _fail(
            "PERSISTENT_SNAPSHOT_CUTOFF_INVALID",
            "A persistent-object snapshot cutoff binding drifted.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )

    evidence_reservations = [
        item
        for item in transaction.reserved_objects
        if str(item["path"]).startswith(
            f"{transaction.layout.artifacts.relative_to(transaction.root).as_posix()}/"
        )
    ]
    namespace_budget = {
        "maximum_file_count": APPLICATION_CAPACITY_BUDGETS["maximum_file_count"],
        "maximum_directory_count": APPLICATION_CAPACITY_BUDGETS["maximum_directory_count"],
        "maximum_total_bytes": APPLICATION_CAPACITY_BUDGETS["maximum_total_bytes"],
    }
    expected_configured_totals = {
        "whole_run": dict(namespace_budget),
        "scratch": dict(namespace_budget),
        "output": dict(namespace_budget),
        "evidence": {
            "maximum_file_count": len(evidence_reservations),
            "maximum_directory_count": 1,
            "maximum_total_bytes": sum(
                int(item["maximum_bytes"]) for item in evidence_reservations
            ),
        },
    }
    configured_totals = evidence.get("configured_namespace_totals")
    if (
        not isinstance(configured_totals, dict)
        or configured_totals != expected_configured_totals
        or any(
            not isinstance(configured_totals.get(name), dict)
            or any(
                type(configured_totals[name].get(key)) is not int
                for key in (
                    "maximum_file_count",
                    "maximum_directory_count",
                    "maximum_total_bytes",
                )
            )
            for name in ("whole_run", "scratch", "output", "evidence")
        )
    ):
        _fail(
            "PERSISTENT_SNAPSHOT_CONFIGURED_TOTALS_INVALID",
            "A persistent-object snapshot has invalid configured totals.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )

    reserved_objects = evidence.get("reserved_objects")
    if not isinstance(reserved_objects, list) or len(reserved_objects) != len(
        transaction.reserved_objects
    ):
        _fail(
            "PERSISTENT_SNAPSHOT_RESERVATIONS_INVALID",
            "A persistent-object snapshot has an invalid reservation census.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    observed_count = 0
    observed_bytes = 0
    for expected, observed in zip(
        transaction.reserved_objects,
        reserved_objects,
        strict=True,
    ):
        if (
            not isinstance(observed, dict)
            or any(
                observed.get(key) != expected.get(key)
                for key in ("path", "maximum_bytes", "classification", "publication")
            )
            or type(observed.get("maximum_bytes")) is not int
        ):
            _fail(
                "PERSISTENT_SNAPSHOT_RESERVATIONS_INVALID",
                "A reserved persistent-object row drifted.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )
        state = observed.get("state")
        if state == "ABSENT":
            if (
                set(observed) != set(expected) | {"state", "type"}
                or observed.get("type") != "ABSENT"
            ):
                _fail(
                    "PERSISTENT_SNAPSHOT_RESERVATIONS_INVALID",
                    "An absent persistent-object row is malformed.",
                    stage="PERSISTENT_OBJECT_EVIDENCE",
                    cleanup_safe=False,
                )
            continue
        if (
            state != "PRESENT"
            or set(observed)
            != set(expected) | {"state", "type", "bytes", "sha256", "device", "inode"}
            or observed.get("type") != "FILE"
            or type(observed.get("bytes")) is not int
            or int(observed["bytes"]) < 0
            or int(observed["bytes"]) > int(expected["maximum_bytes"])
            or not SHA256_PATTERN.fullmatch(str(observed.get("sha256", "")))
            or type(observed.get("device")) is not int
            or type(observed.get("inode")) is not int
        ):
            _fail(
                "PERSISTENT_SNAPSHOT_RESERVATIONS_INVALID",
                "A present persistent-object row is malformed.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )

        observed_count += 1
        observed_bytes += int(observed["bytes"])
    if (
        type(evidence.get("observed_present_object_count")) is not int
        or type(evidence.get("observed_present_file_bytes")) is not int
        or evidence.get("observed_present_object_count") != observed_count
        or evidence.get("observed_present_file_bytes") != observed_bytes
    ):
        _fail(
            "PERSISTENT_SNAPSHOT_ARITHMETIC_INVALID",
            "A persistent-object snapshot count or byte total drifted.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    absent_reserved_paths = [
        str(item["path"])
        for item in reserved_objects
        if isinstance(item, dict) and item.get("state") == "ABSENT"
    ]
    if phase in {"ADMISSION", "PRETERMINAL"}:
        expected_allowed_paths = list(absent_reserved_paths)
        expected_policy = "RESERVED_CREATE_ONCE_TRANSACTION_CONTINUES"
    else:
        tail_names = (
            {
                "application-capacity.json",
                "coordinator-evidence.json",
                "transaction-040-cleanup.json",
                "transaction-050-terminal-ready.json",
                COORDINATOR_TERMINAL_FILENAME,
                WRAPPER_TERMINAL_FILENAME,
                f"{WRAPPER_TERMINAL_FILENAME}.pending",
            }
            | {f"transaction-{value}-fail-closed.json" for value in range(900, 908)}
            | {f"namespace-recovery-{value}.json" for value in range(900, 908)}
        )
        expected_allowed_paths = [
            path
            for path in absent_reserved_paths
            if PurePosixPath(path).name in tail_names or path == expected_snapshot_path
        ]
        expected_policy = "FIXED_TERMINAL_TAIL_ONLY"
    if evidence.get("excluded_future_paths") != expected_allowed_paths or evidence.get(
        "post_cutoff_creation_policy"
    ) != {
        "policy": expected_policy,
        "allowed_create_once_paths": expected_allowed_paths,
        "all_other_absent_reserved_paths": "MUST_REMAIN_ABSENT_AT_TERMINAL_CUTOFF",
    }:
        _fail(
            "PERSISTENT_SNAPSHOT_TAIL_POLICY_INVALID",
            "A persistent-object snapshot post-cutoff policy drifted.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )

    namespace_inventories = evidence.get("namespace_inventories")
    if not isinstance(namespace_inventories, dict) or set(namespace_inventories) != {
        "run_root",
        "evidence",
        "artifacts",
        "scratch",
        "source",
        "wheelhouse",
        "output",
    }:
        _fail(
            "PERSISTENT_SNAPSHOT_NAMESPACE_INVALID",
            "A persistent-object namespace inventory is incomplete.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    for inventory in namespace_inventories.values():
        if inventory == {"state": "ABSENT"}:
            continue
        if (
            not isinstance(inventory, dict)
            or set(inventory)
            != {"file_count", "directory_count", "entry_count", "total_bytes", "sha256"}
            or any(
                type(inventory.get(key)) is not int or int(inventory[key]) < 0
                for key in ("file_count", "directory_count", "entry_count", "total_bytes")
            )
            or inventory["entry_count"] != inventory["file_count"] + inventory["directory_count"]
            or not SHA256_PATTERN.fullmatch(str(inventory.get("sha256", "")))
        ):
            _fail(
                "PERSISTENT_SNAPSHOT_NAMESPACE_INVALID",
                "A persistent-object namespace inventory is malformed.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )
    if any(
        namespace_inventories[name] == {"state": "ABSENT"}
        for name in ("run_root", "evidence", "artifacts")
    ):
        _fail(
            "PERSISTENT_SNAPSHOT_IMMUTABLE_INVENTORY_INVALID",
            "An immutable namespace inventory is unexpectedly absent.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    inventory_limits = {
        "run_root": configured_totals["whole_run"],
        "evidence": configured_totals["evidence"],
        "artifacts": {
            "maximum_file_count": len(evidence_reservations),
            "maximum_directory_count": 0,
            "maximum_total_bytes": expected_configured_totals["evidence"]["maximum_total_bytes"],
        },
        "scratch": configured_totals["scratch"],
        "source": configured_totals["scratch"],
        "wheelhouse": configured_totals["scratch"],
        "output": configured_totals["output"],
    }
    for name, inventory in namespace_inventories.items():
        if inventory == {"state": "ABSENT"}:
            continue
        limits = inventory_limits[name]
        if (
            inventory["file_count"] > limits["maximum_file_count"]
            or inventory["directory_count"] > limits["maximum_directory_count"]
            or inventory["entry_count"] > MAX_ARCHIVE_MEMBERS
            or inventory["total_bytes"] > limits["maximum_total_bytes"]
        ):
            _fail(
                "PERSISTENT_SNAPSHOT_NAMESPACE_BUDGET_INVALID",
                "A namespace inventory exceeds its configured application bound.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )

    governed_namespaces = evidence.get("governed_namespaces")
    expected_governed_paths = {
        "run_root": transaction.layout.run_root,
        "fixtures": transaction.layout.fixtures,
        "fixture_project": transaction.layout.fixtures / "project",
        "evidence": transaction.layout.evidence,
        "artifacts": transaction.layout.artifacts,
        "scratch": transaction.layout.scratch,
        "source": transaction.layout.scratch / "source",
        "wheelhouse": transaction.layout.scratch / "wheelhouse",
        "output": transaction.layout.output,
    }
    if not isinstance(governed_namespaces, dict) or set(governed_namespaces) != set(
        expected_governed_paths
    ):
        _fail(
            "PERSISTENT_SNAPSHOT_GOVERNED_PATHS_INVALID",
            "A governed namespace census is incomplete.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    for name, path in expected_governed_paths.items():
        row = governed_namespaces.get(name)
        expected_path = path.relative_to(transaction.root).as_posix()
        if not isinstance(row, dict) or row.get("path") != expected_path:
            _fail(
                "PERSISTENT_SNAPSHOT_GOVERNED_PATHS_INVALID",
                "A governed namespace path drifted.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )
        if row.get("state") == "ABSENT":
            valid = set(row) == {"path", "state", "type"} and row.get("type") == "ABSENT"
        else:
            valid = (
                set(row) == {"path", "state", "type", "device", "inode"}
                and row.get("state") == "PRESENT"
                and row.get("type") == "DIRECTORY"
                and type(row.get("device")) is int
                and type(row.get("inode")) is int
            )
        if not valid:
            _fail(
                "PERSISTENT_SNAPSHOT_GOVERNED_PATHS_INVALID",
                "A governed namespace identity row is malformed.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )
    for name in ("run_root", "fixtures", "fixture_project", "evidence", "artifacts"):
        if governed_namespaces[name].get("state") != "PRESENT":
            _fail(
                "PERSISTENT_SNAPSHOT_IMMUTABLE_NAMESPACE_INVALID",
                "An immutable governed namespace is unexpectedly absent.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )

    member_projections = evidence.get("member_projections")
    if not isinstance(member_projections, dict) or set(member_projections) != {
        "fixture_project",
        "scratch",
        "source",
        "wheelhouse",
        "output",
    }:
        _fail(
            "PERSISTENT_SNAPSHOT_MEMBERS_INVALID",
            "A named persistent-member projection is incomplete.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    absent_projection = {"state": "ABSENT", "directories": [], "members": []}
    for projection in member_projections.values():
        if projection == absent_projection:
            continue
        if (
            not isinstance(projection, dict)
            or set(projection)
            != {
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
            or projection.get("state") != "PRESENT"
            or any(
                type(projection.get(key)) is not int or int(projection[key]) < 0
                for key in (
                    "file_count",
                    "directory_count",
                    "entry_count",
                    "total_bytes",
                )
            )
            or int(projection["entry_count"]) > MAX_ARCHIVE_MEMBERS
            or int(projection["total_bytes"]) > MAX_ARCHIVE_BYTES
            or not isinstance(projection.get("directories"), list)
            or not isinstance(projection.get("members"), list)
            or not isinstance(projection.get("directory_identity"), dict)
            or set(projection["directory_identity"]) != {"device", "inode"}
            or any(
                type(projection["directory_identity"].get(key)) is not int
                for key in ("device", "inode")
            )
        ):
            _fail(
                "PERSISTENT_SNAPSHOT_MEMBERS_INVALID",
                "A named persistent-member projection is malformed.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )
        directories = projection["directories"]
        members = projection["members"]
        paths: list[str] = []
        member_bytes = 0
        if any(
            not isinstance(directory, str)
            or not directory
            or directory == "."
            or PurePosixPath(directory).is_absolute()
            or ".." in PurePosixPath(directory).parts
            or PurePosixPath(directory).as_posix() != directory
            for directory in directories
        ):
            _fail(
                "PERSISTENT_SNAPSHOT_MEMBERS_INVALID",
                "A named persistent-directory row is malformed.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )
        for member in members:
            if (
                not isinstance(member, dict)
                or set(member) != {"path", "bytes", "sha256"}
                or not isinstance(member.get("path"), str)
                or not member["path"]
                or member["path"] == "."
                or PurePosixPath(member["path"]).is_absolute()
                or ".." in PurePosixPath(member["path"]).parts
                or PurePosixPath(member["path"]).as_posix() != member["path"]
                or type(member.get("bytes")) is not int
                or int(member["bytes"]) < 0
                or not SHA256_PATTERN.fullmatch(str(member.get("sha256", "")))
            ):
                _fail(
                    "PERSISTENT_SNAPSHOT_MEMBERS_INVALID",
                    "A named persistent-member row is malformed.",
                    stage="PERSISTENT_OBJECT_EVIDENCE",
                    cleanup_safe=False,
                )
            paths.append(member["path"])
            member_bytes += int(member["bytes"])
        component_ordered_directories = sorted(
            directories,
            key=lambda value: PurePosixPath(value).parts,
        )
        component_ordered_paths = sorted(
            paths,
            key=lambda value: PurePosixPath(value).parts,
        )
        all_paths = [*directories, *paths]
        directory_set = set(directories)
        ancestor_closed = True
        for value in all_paths:
            parent = PurePosixPath(value).parent
            while parent != PurePosixPath("."):
                if parent.as_posix() not in directory_set:
                    ancestor_closed = False
                    break
                parent = parent.parent
            if not ancestor_closed:
                break
        projection_body = {"directories": directories, "members": members}
        if (
            directories != component_ordered_directories
            or paths != component_ordered_paths
            or len(directories) != len(directory_set)
            or len(paths) != len(set(paths))
            or len(all_paths) != len(set(all_paths))
            or len(all_paths)
            != len(
                {
                    tuple(part.casefold() for part in PurePosixPath(value).parts)
                    for value in all_paths
                }
            )
            or not ancestor_closed
            or projection["file_count"] != len(members)
            or projection["directory_count"] != len(directories)
            or projection["entry_count"] != len(all_paths)
            or projection["total_bytes"] != member_bytes
            or projection.get("projection_sha256")
            != _sha256(_canonical_json_bytes(members, maximum=MAX_INVENTORY_PROJECTION_BYTES))
            or projection.get("complete_projection_sha256")
            != _sha256(
                _canonical_json_bytes(
                    projection_body,
                    maximum=MAX_INVENTORY_PROJECTION_BYTES,
                )
            )
        ):
            _fail(
                "PERSISTENT_SNAPSHOT_MEMBERS_INVALID",
                "A named persistent-member aggregate drifted.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )

    fixture_projection = member_projections["fixture_project"]
    fixture_governed = governed_namespaces["fixture_project"]
    if (
        fixture_projection == absent_projection
        or fixture_governed.get("state") != "PRESENT"
        or {
            "device": fixture_governed.get("device"),
            "inode": fixture_governed.get("inode"),
        }
        != fixture_projection["directory_identity"]
    ):
        _fail(
            "PERSISTENT_SNAPSHOT_FIXTURE_PROJECTION_INVALID",
            "The immutable fixture-project projection is absent or identity-incoherent.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )

    mutable_names = ("scratch", "source", "wheelhouse", "output")
    for name in mutable_names:
        inventory = namespace_inventories[name]
        governed_row = governed_namespaces[name]
        projection = member_projections[name]
        expected_path = expected_governed_paths[name].relative_to(transaction.root).as_posix()
        if (
            inventory == {"state": "ABSENT"}
            or governed_row.get("state") == "ABSENT"
            or projection == absent_projection
        ):
            if (
                inventory != {"state": "ABSENT"}
                or governed_row != {"path": expected_path, "state": "ABSENT", "type": "ABSENT"}
                or projection != absent_projection
            ):
                _fail(
                    "PERSISTENT_SNAPSHOT_MUTABLE_VIEWS_INVALID",
                    "A mutable namespace has contradictory absent-state views.",
                    stage="PERSISTENT_OBJECT_EVIDENCE",
                    cleanup_safe=False,
                )
            continue
        if (
            governed_row.get("state") != "PRESENT"
            or projection.get("state") != "PRESENT"
            or inventory["file_count"] != projection["file_count"]
            or inventory["directory_count"] != projection["directory_count"]
            or inventory["entry_count"] != projection["entry_count"]
            or inventory["total_bytes"] != projection["total_bytes"]
            or inventory["sha256"]
            != _streaming_projection_sha256(
                projection["directories"],
                projection["members"],
            )
            or {
                "device": governed_row.get("device"),
                "inode": governed_row.get("inode"),
            }
            != projection["directory_identity"]
        ):
            _fail(
                "PERSISTENT_SNAPSHOT_MUTABLE_VIEWS_INVALID",
                "A mutable namespace has contradictory present-state views.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )

    def require_exact_child_projection(
        parent_name: str,
        child_name: str,
        child_root: str,
    ) -> None:
        parent_projection = member_projections[parent_name]
        child_projection = member_projections[child_name]
        parent_present = parent_projection.get("state") == "PRESENT"
        parent_directories = parent_projection["directories"] if parent_present else []
        parent_members = parent_projection["members"] if parent_present else []
        prefix = f"{child_root}/"
        projected_child_directories = [
            str(directory).removeprefix(prefix)
            for directory in parent_directories
            if str(directory).startswith(prefix)
        ]
        projected_child_members = [
            {**member, "path": str(member["path"]).removeprefix(prefix)}
            for member in parent_members
            if str(member["path"]).startswith(prefix)
        ]
        child_root_file_present = any(
            str(member["path"]) == child_root for member in parent_members
        )
        child_present = child_projection.get("state") == "PRESENT"
        child_directories = child_projection["directories"] if child_present else []
        child_members = child_projection["members"] if child_present else []
        if (
            child_present
            and (
                not parent_present
                or child_root not in parent_directories
                or child_root_file_present
                or projected_child_directories != child_directories
                or projected_child_members != child_members
            )
        ) or (
            not child_present
            and (
                child_root in parent_directories
                or child_root_file_present
                or projected_child_directories
                or projected_child_members
            )
        ):
            _fail(
                "PERSISTENT_SNAPSHOT_CHILD_PROJECTION_INVALID",
                "A named child projection contradicts its parent projection.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )

    for scratch_child in ("source", "wheelhouse"):
        require_exact_child_projection("scratch", scratch_child, scratch_child)
    output_root = expected_governed_paths["output"].relative_to(
        expected_governed_paths["fixture_project"]
    )
    require_exact_child_projection(
        "fixture_project",
        "output",
        output_root.as_posix(),
    )
    if phase == "ADMISSION" and any(
        member_projections[name] != absent_projection for name in ("source", "wheelhouse")
    ):
        _fail(
            "PERSISTENT_SNAPSHOT_ADMISSION_CHILD_INVALID",
            "The admission census unexpectedly contains a build child namespace.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )

    if reconcile_current:
        _reconcile_persistent_snapshot_current_state(
            transaction,
            evidence,
            phase=phase,
        )


def _snapshot_phase_rank(phase: str) -> int:
    if phase == "ADMISSION":
        return 0
    if phase == "PRETERMINAL":
        return 10
    if phase == "CLEANUP":
        return 20
    if phase.startswith("RECOVERY_"):
        ordinal = phase.removeprefix("RECOVERY_")
        if ordinal in {str(value) for value in range(900, 908)}:
            return int(ordinal)
    _fail(
        "PERSISTENT_SNAPSHOT_PHASE_INVALID",
        "A persistent-object snapshot phase is invalid.",
        stage="PERSISTENT_OBJECT_EVIDENCE",
        cleanup_safe=False,
    )


def _captured_member_projection(
    path: Path,
    files: Sequence[tuple[Path, bytes]],
    directories: Sequence[Path],
    identity: DirectoryIdentity,
) -> dict[str, object]:
    projected_directories = [member.relative_to(path).as_posix() for member in directories]
    members = [
        {
            "path": member.relative_to(path).as_posix(),
            "bytes": len(payload),
            "sha256": _sha256(payload),
        }
        for member, payload in files
    ]
    projection = {"directories": projected_directories, "members": members}
    return {
        "state": "PRESENT",
        "directory_identity": asdict(identity),
        "file_count": len(members),
        "directory_count": len(projected_directories),
        "entry_count": len(members) + len(projected_directories),
        "total_bytes": sum(int(item["bytes"]) for item in members),
        "projection_sha256": _sha256(
            _canonical_json_bytes(members, maximum=MAX_INVENTORY_PROJECTION_BYTES)
        ),
        "complete_projection_sha256": _sha256(
            _canonical_json_bytes(projection, maximum=MAX_INVENTORY_PROJECTION_BYTES)
        ),
        **projection,
    }


def _streaming_projection_sha256(
    directories: Sequence[str],
    members: Sequence[Mapping[str, object]],
) -> str:
    digest = hashlib.sha256()
    digest.update(b"MRIE_STREAMING_TREE_INVENTORY_V1\0")
    entries: list[tuple[tuple[str, ...], str, Mapping[str, object] | None]] = [
        (PurePosixPath(path).parts, "DIRECTORY", None) for path in directories
    ] + [(PurePosixPath(str(member["path"])).parts, "FILE", member) for member in members]
    for parts, kind, member in sorted(entries, key=lambda item: item[0]):
        path = PurePosixPath(*parts).as_posix().encode("utf-8")
        if kind == "DIRECTORY":
            digest.update(b"D\0" + path + b"\0")
            continue
        if member is None:
            raise AssertionError("A file projection unexpectedly lacks its member row.")
        digest.update(
            b"F\0"
            + path
            + b"\0"
            + str(int(member["bytes"])).encode("ascii")
            + b"\0"
            + bytes.fromhex(str(member["sha256"]))
        )
    return digest.hexdigest().upper()


def _current_member_projection(
    path: Path,
    root: Path,
    *,
    monotonic_deadline: float,
) -> dict[str, object]:
    if not os.path.lexists(path):
        return {"state": "ABSENT", "directories": [], "members": []}
    files, directories, identity = _capture_direct_tree(
        path,
        root,
        monotonic_deadline=monotonic_deadline,
        max_members=MAX_ARCHIVE_MEMBERS,
        stage="PERSISTENT_OBJECT_EVIDENCE",
    )
    return _captured_member_projection(path, files, directories, identity)


def _latest_later_snapshot_document(
    transaction: EvidenceTransaction,
    *,
    after_phase: str,
) -> Mapping[str, object] | None:
    candidates: list[tuple[int, str, str]] = [
        (10, "PRETERMINAL", "namespace-preterminal.json"),
        (20, "CLEANUP", "namespace-cleanup.json"),
    ] + [
        (value, f"RECOVERY_{value}", f"namespace-recovery-{value}.json")
        for value in range(900, 908)
    ]
    retained: tuple[int, Mapping[str, object]] | None = None
    for rank, phase, filename in candidates:
        if rank <= _snapshot_phase_rank(after_phase):
            continue
        path = transaction.layout.artifacts / filename
        if not os.path.lexists(path):
            continue
        reservation = next(
            (
                item
                for item in transaction.reserved_objects
                if item["path"] == path.relative_to(transaction.root).as_posix()
            ),
            None,
        )
        if reservation is None or reservation.get("classification") != "CENSUS":
            _fail(
                "PERSISTENT_SNAPSHOT_SUCCESSOR_UNRESERVED",
                "A retained persistent-object successor escaped its reservation.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )
        payload = _read_direct_file(
            path,
            transaction.root,
            maximum=int(reservation["maximum_bytes"]),
            stage="PERSISTENT_OBJECT_EVIDENCE",
        )
        document = _load_canonical_object(
            payload,
            maximum=int(reservation["maximum_bytes"]),
            stage="PERSISTENT_OBJECT_EVIDENCE",
        )
        _validate_persistent_object_snapshot_document(
            transaction,
            document,
            phase=phase,
            reconcile_current=False,
        )
        retained = (rank, document)
    return retained[1] if retained is not None else None


def _reconcile_persistent_snapshot_current_state(
    transaction: EvidenceTransaction,
    evidence: Mapping[str, object],
    *,
    phase: str,
) -> None:
    """Prove retained cutoff facts or one exact later-census legal delta."""
    reserved_objects = evidence.get("reserved_objects")
    policy = evidence.get("post_cutoff_creation_policy")
    if not isinstance(reserved_objects, list) or not isinstance(policy, dict):
        _fail(
            "PERSISTENT_SNAPSHOT_RECONCILIATION_INVALID",
            "A persistent-object cutoff cannot be reconciled.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    allowed_paths = policy.get("allowed_create_once_paths")
    if not isinstance(allowed_paths, list):
        _fail(
            "PERSISTENT_SNAPSHOT_RECONCILIATION_INVALID",
            "A persistent-object cutoff has no exact allowed tail.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    allowed = set(allowed_paths)
    for observed in reserved_objects:
        if not isinstance(observed, dict):
            _fail(
                "PERSISTENT_SNAPSHOT_RECONCILIATION_INVALID",
                "A retained persistent-object row is invalid.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )
        relative = str(observed["path"])
        current = _persistent_path_state(
            transaction.root / relative.replace("/", os.sep),
            transaction.root,
            maximum_bytes=int(observed["maximum_bytes"]),
            stage="PERSISTENT_OBJECT_EVIDENCE",
        )
        if observed.get("state") == "PRESENT":
            historical_identity = {
                key: observed[key]
                for key in ("state", "type", "bytes", "sha256", "device", "inode")
            }
            if current != historical_identity:
                _fail(
                    "PERSISTENT_SNAPSHOT_PRESENT_OBJECT_DRIFT",
                    "A cutoff-present create-once object changed after publication.",
                    stage="PERSISTENT_OBJECT_EVIDENCE",
                    cleanup_safe=False,
                )
        elif current.get("state") == "PRESENT" and relative not in allowed:
            _fail(
                "PERSISTENT_SNAPSHOT_UNAUTHORIZED_TAIL",
                "A cutoff-absent reserved object appeared outside the exact tail policy.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )

    namespace_inventories = evidence.get("namespace_inventories")
    if not isinstance(namespace_inventories, dict):
        _fail(
            "PERSISTENT_SNAPSHOT_RECONCILIATION_INVALID",
            "A retained namespace inventory is invalid.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )

    def reconciled_inventory(
        namespace_path: Path,
        allowed_project_paths: Sequence[str],
    ) -> dict[str, object]:
        namespace_relative = namespace_path.relative_to(transaction.root)
        exclusions: set[str] = set()
        for value in allowed_project_paths:
            candidate = PurePosixPath(value)
            try:
                relative_candidate = candidate.relative_to(
                    PurePosixPath(namespace_relative.as_posix())
                )
            except ValueError:
                continue
            candidate_path = transaction.root / value.replace("/", os.sep)
            if os.path.lexists(candidate_path):
                exclusions.add(relative_candidate.as_posix())
        return _streaming_tree_inventory(
            namespace_path,
            transaction.root,
            monotonic_deadline=time.monotonic() + MAX_EVIDENCE_GRACE_SECONDS,
            stage="PERSISTENT_OBJECT_EVIDENCE",
            excluded_relative_files=frozenset(exclusions),
        )

    immutable_inventory_paths = {
        "run_root": transaction.layout.run_root,
        "evidence": transaction.layout.evidence,
        "artifacts": transaction.layout.artifacts,
    }

    def immutable_inventory_views_match(document: Mapping[str, object]) -> bool:
        document_inventories = document.get("namespace_inventories")
        document_policy = document.get("post_cutoff_creation_policy")
        document_allowed = (
            document_policy.get("allowed_create_once_paths")
            if isinstance(document_policy, dict)
            else None
        )
        return (
            isinstance(document_inventories, dict)
            and isinstance(document_allowed, list)
            and all(
                reconciled_inventory(namespace_path, document_allowed)
                == document_inventories.get(namespace_name)
                for namespace_name, namespace_path in immutable_inventory_paths.items()
            )
        )

    governed = evidence.get("governed_namespaces")
    member_projections = evidence.get("member_projections")
    if not isinstance(governed, dict) or not isinstance(member_projections, dict):
        _fail(
            "PERSISTENT_SNAPSHOT_RECONCILIATION_INVALID",
            "A retained namespace identity or member projection is invalid.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    governed_paths = {
        "run_root": transaction.layout.run_root,
        "fixtures": transaction.layout.fixtures,
        "fixture_project": transaction.layout.fixtures / "project",
        "evidence": transaction.layout.evidence,
        "artifacts": transaction.layout.artifacts,
        "scratch": transaction.layout.scratch,
        "source": transaction.layout.scratch / "source",
        "wheelhouse": transaction.layout.scratch / "wheelhouse",
        "output": transaction.layout.output,
    }
    immutable_governed_names = (
        "run_root",
        "fixtures",
        "fixture_project",
        "evidence",
        "artifacts",
    )
    current_immutable_governed: dict[str, object] = {}
    for name in immutable_governed_names:
        row = governed.get(name)
        current = _persistent_path_state(
            governed_paths[name],
            transaction.root,
            maximum_bytes=0,
            stage="PERSISTENT_OBJECT_EVIDENCE",
        )
        current_row = {
            "path": governed_paths[name].relative_to(transaction.root).as_posix(),
            **current,
        }
        current_immutable_governed[name] = current_row
        if row != current_row:
            _fail(
                "PERSISTENT_SNAPSHOT_NAMESPACE_IDENTITY_DRIFT",
                "A retained immutable namespace identity drifted.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )

    deadline = time.monotonic() + MAX_EVIDENCE_GRACE_SECONDS
    current_fixture = _current_member_projection(
        governed_paths["fixture_project"],
        transaction.root,
        monotonic_deadline=deadline,
    )
    mutable_names = ("scratch", "source", "wheelhouse", "output")
    current_inventories = {
        name: (
            _streaming_tree_inventory(
                governed_paths[name],
                transaction.root,
                monotonic_deadline=deadline,
                stage="PERSISTENT_OBJECT_EVIDENCE",
            )
            if os.path.lexists(governed_paths[name])
            else {"state": "ABSENT"}
        )
        for name in mutable_names
    }
    current_governed = {
        name: {
            "path": governed_paths[name].relative_to(transaction.root).as_posix(),
            **_persistent_path_state(
                governed_paths[name],
                transaction.root,
                maximum_bytes=0,
                stage="PERSISTENT_OBJECT_EVIDENCE",
            ),
        }
        for name in mutable_names
    }
    current_members = {
        name: _current_member_projection(
            governed_paths[name],
            transaction.root,
            monotonic_deadline=deadline,
        )
        for name in mutable_names
    }

    def mutable_views_match(document: Mapping[str, object]) -> bool:
        document_inventories = document.get("namespace_inventories")
        document_governed = document.get("governed_namespaces")
        document_members = document.get("member_projections")
        return (
            isinstance(document_inventories, dict)
            and isinstance(document_governed, dict)
            and isinstance(document_members, dict)
            and all(
                current_inventories[name] == document_inventories.get(name)
                and current_governed[name] == document_governed.get(name)
                and current_members[name] == document_members.get(name)
                for name in mutable_names
            )
        )

    def all_current_views_match(document: Mapping[str, object]) -> bool:
        document_governed = document.get("governed_namespaces")
        document_members = document.get("member_projections")
        return (
            immutable_inventory_views_match(document)
            and isinstance(document_governed, dict)
            and all(
                current_immutable_governed[name] == document_governed.get(name)
                for name in immutable_governed_names
            )
            and isinstance(document_members, dict)
            and current_fixture == document_members.get("fixture_project")
            and mutable_views_match(document)
        )

    if not all_current_views_match(evidence):
        successor = _latest_later_snapshot_document(
            transaction,
            after_phase=phase,
        )
        if not isinstance(successor, dict) or not all_current_views_match(successor):
            _fail(
                "PERSISTENT_SNAPSHOT_MUTABLE_NAMESPACE_UNRECONCILED",
                "Current namespace views lack one internally consistent later-census successor.",
                stage="PERSISTENT_OBJECT_EVIDENCE",
                cleanup_safe=False,
            )


def _publish_persistent_object_snapshot(
    transaction: EvidenceTransaction,
    *,
    filename: str,
    phase: str,
    monotonic_deadline: float,
) -> dict[str, object]:
    """Persist one exact admission/preterminal/cleanup namespace census."""
    expected_filename = {
        "ADMISSION": "namespace-admission.json",
        "PRETERMINAL": "namespace-preterminal.json",
        "CLEANUP": "namespace-cleanup.json",
    }.get(phase)
    if phase.startswith("RECOVERY_"):
        recovery_ordinal = phase.removeprefix("RECOVERY_")
        if recovery_ordinal in {str(value) for value in range(900, 908)}:
            expected_filename = f"namespace-recovery-{recovery_ordinal}.json"
    if filename != expected_filename:
        _fail(
            "PERSISTENT_SNAPSHOT_PHASE_INVALID",
            "A persistent-object snapshot phase or filename is invalid.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    existing_summary = transaction.persistent_snapshots.get(phase)
    if existing_summary is not None:
        return dict(existing_summary)
    reservations = {str(item["path"]): item for item in transaction.reserved_objects}
    path = transaction.layout.artifacts / filename
    relative = path.relative_to(transaction.root).as_posix()
    reservation = reservations.get(relative)
    if reservation is None or reservation.get("classification") != "CENSUS":
        _fail(
            "PERSISTENT_SNAPSHOT_UNRESERVED",
            "A persistent-object snapshot escaped its exact reservation.",
            stage="PERSISTENT_OBJECT_EVIDENCE",
            cleanup_safe=False,
        )
    if os.path.lexists(path):
        payload = _read_direct_file(
            path,
            transaction.root,
            maximum=int(reservation["maximum_bytes"]),
            stage="PERSISTENT_OBJECT_EVIDENCE",
        )
        evidence = _load_canonical_object(
            payload,
            maximum=int(reservation["maximum_bytes"]),
            stage="PERSISTENT_OBJECT_EVIDENCE",
        )
    else:
        evidence = _persistent_object_evidence(
            transaction,
            monotonic_deadline=monotonic_deadline,
            phase=phase,
        )
        payload = _canonical_json_bytes(evidence, maximum=int(reservation["maximum_bytes"]))
        _write_new(
            path,
            payload,
            transaction.root,
            stage="PERSISTENT_OBJECT_EVIDENCE",
        )
    _validate_persistent_object_snapshot_document(
        transaction,
        evidence,
        phase=phase,
    )
    namespaces = evidence["namespace_inventories"]
    governed_namespaces = evidence["governed_namespaces"]
    scratch_state = governed_namespaces.get("scratch", {})
    output_state = governed_namespaces.get("output", {})
    summary = {
        "phase": phase,
        "reference": _transaction_reference(path, payload, transaction.root),
        "reservation_sha256": transaction.reservation_sha256,
        "cutoff": evidence["cutoff"],
        "post_cutoff_creation_policy": evidence["post_cutoff_creation_policy"],
        "configured_namespace_totals": evidence["configured_namespace_totals"],
        "observed_namespace_totals": {
            name: (
                {
                    key: value.get(key)
                    for key in ("file_count", "directory_count", "total_bytes", "sha256")
                }
                if isinstance(value, dict) and value.get("state") != "ABSENT"
                else {"state": "ABSENT"}
            )
            for name, value in namespaces.items()
        },
        "scratch_disposition": (
            "PRESENT"
            if isinstance(scratch_state, dict) and scratch_state.get("state") == "PRESENT"
            else "REMOVED_AND_ABSENT"
        ),
        "output_disposition": (
            "PRESENT"
            if isinstance(output_state, dict) and output_state.get("state") == "PRESENT"
            else "REMOVED_AND_ABSENT"
        ),
    }
    transaction.persistent_snapshots[phase] = summary
    return dict(summary)


def _capacity_cutoff_tail_reservations(
    plan: ReproductionPlan,
    transaction: EvidenceTransaction,
) -> list[dict[str, object]]:
    """Return the exact Rule 80 post-capacity-cutoff create-once tail."""
    artifact_names = (
        {
            "application-capacity.json",
            "coordinator-evidence.json",
            "namespace-cleanup.json",
            "transaction-040-cleanup.json",
            "transaction-050-terminal-ready.json",
        }
        | {f"namespace-recovery-{value}.json" for value in range(900, 908)}
        | {f"transaction-{value}-fail-closed.json" for value in range(900, 908)}
    )
    expected_paths = {
        (plan.layout.artifacts / name).relative_to(plan.root).as_posix() for name in artifact_names
    } | {
        (plan.layout.run_root / name).relative_to(plan.root).as_posix()
        for name in (
            COORDINATOR_TERMINAL_FILENAME,
            WRAPPER_TERMINAL_FILENAME,
            f"{WRAPPER_TERMINAL_FILENAME}.pending",
        )
    }
    rows = [
        dict(item) for item in transaction.reserved_objects if str(item["path"]) in expected_paths
    ]
    if {str(item["path"]) for item in rows} != expected_paths:
        _fail(
            "APPLICATION_CAPACITY_TAIL_RESERVATION_INVALID",
            "The exact post-capacity-cutoff tail is not fully reserved.",
            stage="APPLICATION_CAPACITY",
            cleanup_safe=False,
        )
    return rows


def _validate_transaction_chain_prefix(
    transaction: EvidenceTransaction,
    prefix: object,
    *,
    stage: str,
) -> None:
    if not isinstance(prefix, dict) or set(prefix) != {
        "genesis",
        "persistent_snapshots",
        "reservation_sha256",
        "schema_version",
        "tip",
        "transaction_id",
        "transition_count",
    }:
        _fail(
            "TRANSACTION_PREFIX_INVALID",
            "A retained transaction prefix has invalid fields.",
            stage=stage,
            cleanup_safe=False,
        )
    count = prefix.get("transition_count")
    if type(count) is not int or not 1 <= count <= len(transaction.transitions):
        _fail(
            "TRANSACTION_PREFIX_INVALID",
            "A retained transaction prefix has an invalid transition count.",
            stage=stage,
            cleanup_safe=False,
        )
    current = _compact_transaction_chain_evidence(transaction)
    snapshots = prefix.get("persistent_snapshots")
    current_snapshots = current["persistent_snapshots"]
    if (
        prefix.get("schema_version") != "mrie.phase3d_evidence_transaction_chain_compact.v1"
        or prefix.get("transaction_id") != f"trusted-synthetic:{transaction.reproduction_id}:1"
        or prefix.get("reservation_sha256") != transaction.reservation_sha256
        or prefix.get("genesis") != transaction.transitions[0]
        or prefix.get("tip") != transaction.transitions[count - 1]
        or not isinstance(snapshots, list)
        or snapshots != current_snapshots[: len(snapshots)]
    ):
        _fail(
            "TRANSACTION_PREFIX_INVALID",
            "A retained transaction prefix is not an exact prefix of the live chain.",
            stage=stage,
            cleanup_safe=False,
        )


def _validate_capacity_ledger_snapshot(
    plan: ReproductionPlan,
    ledger_snapshot: object,
    *,
    allowed_tail_paths: frozenset[str],
) -> None:
    """Validate exact ledger arithmetic and only the permitted later tail debit."""
    ledger = _APPLICATION_CAPACITY_LEDGER
    expected_keys = {
        "atomic_filesystem_capacity_enforcement",
        "child_namespace_reservations",
        "directory_count",
        "file_count",
        "parent_handoff_sealed",
        "parent_post_handoff_capacity_remaining",
        "reservation_scope",
        "reservation_semantics",
        "reserved_directories",
        "reserved_files",
        "reserved_path_base",
        "total_bytes",
    }
    if ledger is None or not isinstance(ledger_snapshot, dict):
        _fail(
            "APPLICATION_CAPACITY_LEDGER_INVALID",
            "The capacity-cutoff ledger is unavailable or malformed.",
            stage="APPLICATION_CAPACITY",
            cleanup_safe=False,
        )
    files = ledger_snapshot.get("reserved_files")
    directories = ledger_snapshot.get("reserved_directories")
    children = ledger_snapshot.get("child_namespace_reservations")
    remaining = ledger_snapshot.get("parent_post_handoff_capacity_remaining")
    if (
        set(ledger_snapshot) != expected_keys
        or ledger_snapshot.get("reservation_scope") != plan.layout.run_root.as_posix()
        or ledger_snapshot.get("reserved_path_base") != plan.root.as_posix()
        or ledger_snapshot.get("reservation_semantics") != "CUMULATIVE_CONSERVATIVE_PRE_WRITE"
        or type(ledger_snapshot.get("parent_handoff_sealed")) is not bool
        or ledger_snapshot.get("atomic_filesystem_capacity_enforcement") is not False
        or not isinstance(files, list)
        or not isinstance(directories, list)
        or not isinstance(children, dict)
        or not isinstance(remaining, dict)
        or set(remaining) != {"file_count", "directory_count", "total_bytes"}
        or any(type(remaining.get(key)) is not int or remaining[key] < 0 for key in remaining)
    ):
        _fail(
            "APPLICATION_CAPACITY_LEDGER_INVALID",
            "The capacity-cutoff ledger failed exact structural validation.",
            stage="APPLICATION_CAPACITY",
            cleanup_safe=False,
        )

    file_rows: dict[str, int] = {}
    previous_path: str | None = None
    for row in files:
        if (
            not isinstance(row, dict)
            or set(row) != {"path", "bytes"}
            or not isinstance(row.get("path"), str)
            or PurePosixPath(row["path"]).is_absolute()
            or ".." in PurePosixPath(row["path"]).parts
            or PurePosixPath(row["path"]).as_posix() != row["path"]
            or type(row.get("bytes")) is not int
            or row["bytes"] < 0
            or (previous_path is not None and row["path"] <= previous_path)
        ):
            _fail(
                "APPLICATION_CAPACITY_LEDGER_INVALID",
                "A capacity-cutoff file reservation row is invalid.",
                stage="APPLICATION_CAPACITY",
                cleanup_safe=False,
            )
        absolute = plan.root / row["path"].replace("/", os.sep)
        try:
            absolute.relative_to(plan.layout.run_root)
        except ValueError:
            _fail(
                "APPLICATION_CAPACITY_LEDGER_SCOPE_ESCAPE",
                "A capacity-cutoff file reservation escaped the run root.",
                stage="APPLICATION_CAPACITY",
                cleanup_safe=False,
            )
        previous_path = row["path"]
        file_rows[row["path"]] = row["bytes"]

    directory_paths: list[str] = []
    previous_directory: str | None = None
    for value in directories:
        if (
            not isinstance(value, str)
            or PurePosixPath(value).is_absolute()
            or ".." in PurePosixPath(value).parts
            or PurePosixPath(value).as_posix() != value
            or (previous_directory is not None and value <= previous_directory)
        ):
            _fail(
                "APPLICATION_CAPACITY_LEDGER_INVALID",
                "A capacity-cutoff directory reservation row is invalid.",
                stage="APPLICATION_CAPACITY",
                cleanup_safe=False,
            )
        absolute = plan.root / value.replace("/", os.sep)
        if absolute != plan.layout.run_root and plan.layout.run_root not in absolute.parents:
            _fail(
                "APPLICATION_CAPACITY_LEDGER_SCOPE_ESCAPE",
                "A capacity-cutoff directory reservation escaped the run boundary.",
                stage="APPLICATION_CAPACITY",
                cleanup_safe=False,
            )
        previous_directory = value
        directory_paths.append(value)

    child_totals = {"file_count": 0, "directory_count": 0, "total_bytes": 0}
    for label, reservation in children.items():
        if (
            not isinstance(label, str)
            or not label
            or not isinstance(reservation, dict)
            or set(reservation) != set(child_totals)
            or any(
                type(reservation.get(key)) is not int or reservation[key] < 0
                for key in child_totals
            )
        ):
            _fail(
                "APPLICATION_CAPACITY_LEDGER_INVALID",
                "A capacity-cutoff child reservation is invalid.",
                stage="APPLICATION_CAPACITY",
                cleanup_safe=False,
            )
        for key in child_totals:
            child_totals[key] += reservation[key]
    expected_counts = {
        "file_count": len(file_rows) + child_totals["file_count"],
        "directory_count": len(directory_paths) + child_totals["directory_count"],
        "total_bytes": sum(file_rows.values()) + child_totals["total_bytes"],
    }
    if any(
        type(ledger_snapshot.get(key)) is not int or ledger_snapshot[key] != expected_counts[key]
        for key in expected_counts
    ):
        _fail(
            "APPLICATION_CAPACITY_LEDGER_ARITHMETIC_INVALID",
            "The capacity-cutoff ledger totals do not equal its exact reservations.",
            stage="APPLICATION_CAPACITY",
            cleanup_safe=False,
        )
    _require_application_capacity(stage="APPLICATION_CAPACITY", **expected_counts)
    sealed = ledger_snapshot["parent_handoff_sealed"]
    if (not sealed and remaining != {"file_count": 0, "directory_count": 0, "total_bytes": 0}) or (
        sealed
        and any(remaining[key] > PARENT_POST_HANDOFF_CAPACITY_RESERVATION[key] for key in remaining)
    ):
        _fail(
            "APPLICATION_CAPACITY_HANDOFF_INVALID",
            "The capacity-cutoff handoff allowance is invalid.",
            stage="APPLICATION_CAPACITY",
            cleanup_safe=False,
        )

    current = ledger.evidence()
    current_files: dict[str, int] = {}
    for row in current.get("reserved_files", []):
        if (
            not isinstance(row, dict)
            or set(row) != {"path", "bytes"}
            or not isinstance(row.get("path"), str)
            or type(row.get("bytes")) is not int
            or row["path"] in current_files
        ):
            _fail(
                "APPLICATION_CAPACITY_LEDGER_SUCCESSOR_INVALID",
                "The live capacity ledger has an invalid file reservation row.",
                stage="APPLICATION_CAPACITY",
                cleanup_safe=False,
            )
        current_files[row["path"]] = row["bytes"]
    if any(current_files.get(path) != size for path, size in file_rows.items()):
        _fail(
            "APPLICATION_CAPACITY_LEDGER_SUCCESSOR_INVALID",
            "The live capacity ledger does not preserve the cutoff reservations.",
            stage="APPLICATION_CAPACITY",
            cleanup_safe=False,
        )
    extra_files = {path: size for path, size in current_files.items() if path not in file_rows}
    if (
        any(path not in allowed_tail_paths for path in extra_files)
        or current.get("reserved_directories") != directories
        or current.get("child_namespace_reservations") != children
        or current.get("reservation_scope") != ledger_snapshot["reservation_scope"]
        or current.get("reserved_path_base") != ledger_snapshot["reserved_path_base"]
        or current.get("reservation_semantics") != ledger_snapshot["reservation_semantics"]
        or current.get("parent_handoff_sealed") is not sealed
        or current.get("atomic_filesystem_capacity_enforcement") is not False
        or current.get("file_count") != expected_counts["file_count"] + len(extra_files)
        or current.get("directory_count") != expected_counts["directory_count"]
        or current.get("total_bytes") != expected_counts["total_bytes"] + sum(extra_files.values())
    ):
        _fail(
            "APPLICATION_CAPACITY_LEDGER_SUCCESSOR_INVALID",
            "The live capacity ledger has a non-tail or arithmetically invalid delta.",
            stage="APPLICATION_CAPACITY",
            cleanup_safe=False,
        )
    current_remaining = current.get("parent_post_handoff_capacity_remaining")
    expected_remaining = (
        {
            "file_count": remaining["file_count"] - len(extra_files),
            "directory_count": remaining["directory_count"],
            "total_bytes": remaining["total_bytes"] - sum(extra_files.values()),
        }
        if sealed
        else {"file_count": 0, "directory_count": 0, "total_bytes": 0}
    )
    if (
        any(value < 0 for value in expected_remaining.values())
        or current_remaining != expected_remaining
    ):
        _fail(
            "APPLICATION_CAPACITY_LEDGER_SUCCESSOR_INVALID",
            "The post-handoff capacity remainder does not match the exact tail debit.",
            stage="APPLICATION_CAPACITY",
            cleanup_safe=False,
        )


def _validate_capacity_tail_states(
    plan: ReproductionPlan,
    transaction: EvidenceTransaction,
    tail_states: object,
    tail_reservations: Sequence[Mapping[str, object]],
) -> frozenset[str]:
    """Validate exact at-cutoff tail states and return later-created relative files."""
    if not isinstance(tail_states, list) or len(tail_states) != len(tail_reservations):
        _fail(
            "APPLICATION_CAPACITY_TAIL_STATE_INVALID",
            "The capacity cutoff has an invalid tail-state census.",
            stage="APPLICATION_CAPACITY",
            cleanup_safe=False,
        )
    created_after_cutoff: set[str] = set()
    for reservation, observed in zip(tail_reservations, tail_states, strict=True):
        if not isinstance(observed, dict) or any(
            observed.get(key) != reservation.get(key)
            for key in ("path", "maximum_bytes", "classification", "publication")
        ):
            _fail(
                "APPLICATION_CAPACITY_TAIL_STATE_INVALID",
                "A capacity-cutoff tail-state row drifted from its reservation.",
                stage="APPLICATION_CAPACITY",
                cleanup_safe=False,
            )
        relative = str(reservation["path"])
        current = _persistent_path_state(
            plan.root / relative.replace("/", os.sep),
            plan.root,
            maximum_bytes=int(reservation["maximum_bytes"]),
            stage="APPLICATION_CAPACITY",
        )
        if observed.get("state") == "ABSENT":
            if (
                set(observed) != set(reservation) | {"state", "type"}
                or observed.get("type") != "ABSENT"
            ):
                _fail(
                    "APPLICATION_CAPACITY_TAIL_STATE_INVALID",
                    "An absent capacity-cutoff tail row is malformed.",
                    stage="APPLICATION_CAPACITY",
                    cleanup_safe=False,
                )
            if current.get("state") == "PRESENT":
                created_after_cutoff.add(relative)
            continue
        expected_present_keys = set(reservation) | {
            "state",
            "type",
            "bytes",
            "sha256",
            "device",
            "inode",
        }
        if (
            observed.get("state") != "PRESENT"
            or observed.get("type") != "FILE"
            or set(observed) != expected_present_keys
            or type(observed.get("bytes")) is not int
            or not 0 <= observed["bytes"] <= int(reservation["maximum_bytes"])
            or not SHA256_PATTERN.fullmatch(str(observed.get("sha256", "")))
            or type(observed.get("device")) is not int
            or type(observed.get("inode")) is not int
            or current
            != {
                key: observed[key]
                for key in ("state", "type", "bytes", "sha256", "device", "inode")
            }
        ):
            _fail(
                "APPLICATION_CAPACITY_TAIL_STATE_INVALID",
                "A cutoff-present tail object changed after capacity publication.",
                stage="APPLICATION_CAPACITY",
                cleanup_safe=False,
            )
    return frozenset(created_after_cutoff)


def _publish_application_capacity_evidence(
    plan: ReproductionPlan,
    transaction: EvidenceTransaction,
    *,
    monotonic_deadline: float,
) -> dict[str, object]:
    """Persist the cumulative ledger and a bounded whole-run cutoff inventory."""
    ledger = _APPLICATION_CAPACITY_LEDGER
    if ledger is None or Path(os.path.abspath(ledger.run_root)) != Path(
        os.path.abspath(plan.layout.run_root)
    ):
        _fail(
            "APPLICATION_CAPACITY_LEDGER_MISSING",
            "The run-scoped application capacity ledger is unavailable.",
            stage="APPLICATION_CAPACITY",
            cleanup_safe=False,
        )
    path = plan.layout.artifacts / "application-capacity.json"
    reservation = next(
        (
            item
            for item in transaction.reserved_objects
            if item["path"] == path.relative_to(plan.root).as_posix()
        ),
        None,
    )
    if reservation is None or reservation.get("classification") != "CAPACITY":
        _fail(
            "APPLICATION_CAPACITY_EVIDENCE_UNRESERVED",
            "Application capacity evidence escaped its exact reservation.",
            stage="APPLICATION_CAPACITY",
            cleanup_safe=False,
        )
    tail_reservations = _capacity_cutoff_tail_reservations(plan, transaction)
    tail_paths = frozenset(str(item["path"]) for item in tail_reservations)
    run_relative = PurePosixPath(plan.layout.run_root.relative_to(plan.root).as_posix())
    excluded_from_inventory = frozenset(
        PurePosixPath(value).relative_to(run_relative).as_posix()
        for value in tail_paths
        if os.path.lexists(plan.root / value.replace("/", os.sep))
    )
    if os.path.lexists(path):
        payload = _read_direct_file(
            path,
            plan.root,
            maximum=int(reservation["maximum_bytes"]),
            stage="APPLICATION_CAPACITY",
        )
        document = _load_canonical_object(
            payload,
            maximum=int(reservation["maximum_bytes"]),
            stage="APPLICATION_CAPACITY",
        )
    else:
        tail_states_at_cutoff = [
            dict(item)
            | _persistent_path_state(
                plan.root / str(item["path"]).replace("/", os.sep),
                plan.root,
                maximum_bytes=int(item["maximum_bytes"]),
                stage="APPLICATION_CAPACITY",
            )
            for item in tail_reservations
        ]
        document = {
            "schema_version": "mrie.phase3d_application_capacity_evidence.v1",
            "phase": "CLEANUP_CUTOFF",
            "reproduction_id": plan.reproduction_id,
            "scenario": plan.scenario,
            "configured_budgets": dict(APPLICATION_CAPACITY_BUDGETS),
            "detailed_evidence_capacity": {
                "maximum_final_files": MAX_DETAILED_EVIDENCE_FINALS,
                "reserved_final_files": MAX_DETAILED_EVIDENCE_FINALS,
                "scope": "RULE80_CREATE_ONCE_ARTIFACT_FINALS_ONLY",
            },
            "wrapper_finalization_reservation": {
                "reserved_pending_paths": MAX_RESERVED_WRAPPER_PENDING_FINALIZATIONS,
                "scope": "RUN_ROOT_WRAPPER_FINALIZATION_ONLY__NOT_DETAILED_ARTIFACT_CAP",
            },
            "cumulative_ledger": ledger.evidence(),
            "observed_run_namespace_cutoff": _streaming_tree_inventory(
                plan.layout.run_root,
                plan.root,
                monotonic_deadline=monotonic_deadline,
                stage="APPLICATION_CAPACITY",
            ),
            "normalized_pre_tail_inventory": _streaming_tree_inventory(
                plan.layout.run_root,
                plan.root,
                monotonic_deadline=monotonic_deadline,
                stage="APPLICATION_CAPACITY",
                excluded_relative_files=excluded_from_inventory,
            ),
            "cutoff": {
                "capture_point": "CLEANUP_CUTOFF_WITH_EXACT_FIXED_TAIL_STATE_CENSUS",
                "self_identity_included": False,
                "self_path": path.relative_to(plan.root).as_posix(),
            },
            "post_cutoff_tail": {
                "policy": "EXACT_RESERVED_CREATE_ONCE_FILES_ONLY__NO_NEW_DIRECTORIES",
                "reservations": tail_reservations,
                "states_at_cutoff": tail_states_at_cutoff,
            },
            "transaction_prefix": _compact_transaction_chain_evidence(transaction),
            "reservation_sha256": transaction.reservation_sha256,
            "enforcement": "APPLICATION_PRE_OPERATION_CHECKS",
            "atomic_filesystem_capacity_enforcement": False,
        }
        document |= _reduced_assurance_disclosures(process_tree_containment="UNPROVABLE")
        payload = _canonical_json_bytes(
            document,
            maximum=int(reservation["maximum_bytes"]),
        )
        _write_new(path, payload, plan.root, stage="APPLICATION_CAPACITY")
    expected_keys = {
        "atomic_filesystem_capacity_enforcement",
        "configured_budgets",
        "cumulative_ledger",
        "cutoff",
        "detailed_evidence_capacity",
        "enforcement",
        "normalized_pre_tail_inventory",
        "observed_run_namespace_cutoff",
        "phase",
        "post_cutoff_tail",
        "reproduction_id",
        "reservation_sha256",
        "scenario",
        "schema_version",
        "transaction_prefix",
        "wrapper_finalization_reservation",
    } | REDUCED_ASSURANCE_DISCLOSURE_KEYS
    ledger_evidence = document.get("cumulative_ledger")
    observed = document.get("observed_run_namespace_cutoff")
    normalized = document.get("normalized_pre_tail_inventory")
    post_cutoff_tail = document.get("post_cutoff_tail")
    if (
        set(document) != expected_keys
        or document.get("schema_version") != "mrie.phase3d_application_capacity_evidence.v1"
        or document.get("phase") != "CLEANUP_CUTOFF"
        or document.get("reproduction_id") != plan.reproduction_id
        or document.get("scenario") != plan.scenario
        or document.get("configured_budgets") != dict(APPLICATION_CAPACITY_BUDGETS)
        or document.get("detailed_evidence_capacity")
        != {
            "maximum_final_files": MAX_DETAILED_EVIDENCE_FINALS,
            "reserved_final_files": MAX_DETAILED_EVIDENCE_FINALS,
            "scope": "RULE80_CREATE_ONCE_ARTIFACT_FINALS_ONLY",
        }
        or document.get("wrapper_finalization_reservation")
        != {
            "reserved_pending_paths": MAX_RESERVED_WRAPPER_PENDING_FINALIZATIONS,
            "scope": "RUN_ROOT_WRAPPER_FINALIZATION_ONLY__NOT_DETAILED_ARTIFACT_CAP",
        }
        or document.get("cutoff")
        != {
            "capture_point": "CLEANUP_CUTOFF_WITH_EXACT_FIXED_TAIL_STATE_CENSUS",
            "self_identity_included": False,
            "self_path": path.relative_to(plan.root).as_posix(),
        }
        or not isinstance(post_cutoff_tail, dict)
        or set(post_cutoff_tail) != {"policy", "reservations", "states_at_cutoff"}
        or post_cutoff_tail.get("policy")
        != "EXACT_RESERVED_CREATE_ONCE_FILES_ONLY__NO_NEW_DIRECTORIES"
        or post_cutoff_tail.get("reservations") != tail_reservations
        or document.get("reservation_sha256") != transaction.reservation_sha256
        or document.get("enforcement") != "APPLICATION_PRE_OPERATION_CHECKS"
        or document.get("atomic_filesystem_capacity_enforcement") is not False
        or not isinstance(ledger_evidence, dict)
        or not isinstance(observed, dict)
        or not isinstance(normalized, dict)
        or set(observed)
        != {"file_count", "directory_count", "entry_count", "total_bytes", "sha256"}
        or set(normalized)
        != {"file_count", "directory_count", "entry_count", "total_bytes", "sha256"}
        or any(
            type(inventory.get(key)) is not int or inventory[key] < 0
            for inventory in (observed, normalized)
            for key in ("file_count", "directory_count", "entry_count", "total_bytes")
        )
        or observed["entry_count"] != observed["file_count"] + observed["directory_count"]
        or normalized["entry_count"] != normalized["file_count"] + normalized["directory_count"]
        or not SHA256_PATTERN.fullmatch(str(observed.get("sha256", "")))
        or not SHA256_PATTERN.fullmatch(str(normalized.get("sha256", "")))
    ):
        _fail(
            "APPLICATION_CAPACITY_EVIDENCE_INVALID",
            "Application capacity evidence failed exact structural validation.",
            stage="APPLICATION_CAPACITY",
            cleanup_safe=False,
        )
    _validate_capacity_ledger_snapshot(
        plan,
        ledger_evidence,
        allowed_tail_paths=tail_paths,
    )
    _validate_transaction_chain_prefix(
        transaction,
        document.get("transaction_prefix"),
        stage="APPLICATION_CAPACITY",
    )
    created_after_cutoff = _validate_capacity_tail_states(
        plan,
        transaction,
        post_cutoff_tail.get("states_at_cutoff") if isinstance(post_cutoff_tail, dict) else None,
        tail_reservations,
    )
    reconciled_inventory = _streaming_tree_inventory(
        plan.layout.run_root,
        plan.root,
        monotonic_deadline=monotonic_deadline,
        stage="APPLICATION_CAPACITY",
        excluded_relative_files=frozenset(
            PurePosixPath(value).relative_to(run_relative).as_posix()
            for value in created_after_cutoff
        ),
    )
    if reconciled_inventory != observed:
        _fail(
            "APPLICATION_CAPACITY_CUTOFF_DRIFT",
            "The current run namespace cannot reconstruct the exact capacity cutoff.",
            stage="APPLICATION_CAPACITY",
            cleanup_safe=False,
        )
    normalized_inventory = _streaming_tree_inventory(
        plan.layout.run_root,
        plan.root,
        monotonic_deadline=monotonic_deadline,
        stage="APPLICATION_CAPACITY",
        excluded_relative_files=frozenset(
            PurePosixPath(value).relative_to(run_relative).as_posix()
            for value in tail_paths
            if os.path.lexists(plan.root / value.replace("/", os.sep))
        ),
    )
    if normalized_inventory != normalized:
        _fail(
            "APPLICATION_CAPACITY_NORMALIZED_BASE_DRIFT",
            "The run namespace cannot reconstruct the normalized pre-tail capacity base.",
            stage="APPLICATION_CAPACITY",
            cleanup_safe=False,
        )
    _validate_reduced_assurance_disclosures(
        document,
        process_tree_containment="UNPROVABLE",
        stage="APPLICATION_CAPACITY",
    )
    return _transaction_reference(path, payload, plan.root)


def _publish_coordinator_evidence(
    plan: ReproductionPlan,
    transaction: EvidenceTransaction,
    *,
    terminal: Mapping[str, object] | None,
    command_refs: Sequence[Mapping[str, object]],
    capacity_reference: Mapping[str, object],
) -> dict[str, object]:
    """Persist expanded execution/provenance evidence outside the bounded terminal."""
    process_tree_containment = (
        terminal.get("process_tree_containment", "UNPROVABLE")
        if terminal is not None
        else "UNPROVABLE"
    )
    if process_tree_containment not in {
        "UNPROVABLE",
        "WINDOWS_JOB_OBJECT_ENFORCED",
    }:
        _fail(
            "COORDINATOR_EVIDENCE_PROCESS_TREE_INVALID",
            "Coordinator evidence has an invalid process-tree disclosure.",
            stage="COORDINATOR_EVIDENCE",
            cleanup_safe=False,
        )
    path = plan.layout.artifacts / "coordinator-evidence.json"
    reservation = next(
        (
            item
            for item in transaction.reserved_objects
            if item["path"] == path.relative_to(plan.root).as_posix()
        ),
        None,
    )
    if reservation is None or reservation.get("classification") != "COORDINATOR":
        _fail(
            "COORDINATOR_EVIDENCE_UNRESERVED",
            "Coordinator evidence escaped its exact reservation.",
            stage="COORDINATOR_EVIDENCE",
            cleanup_safe=False,
        )
    expanded_keys = (
        "identities",
        "boundaries",
        "git",
        "static_identity_verification",
        "dependency_runtime",
        "git_boundary",
        "process_tree_evidence",
        "worker_claim",
        "worker_execution",
        "offline_runtime_guard",
        "candidate_output_inventory",
        "stable_equivalence",
        "synthetic_fixture_binding",
        "synthetic_fixture_member_manifest",
        "paired_failure_proof",
        "wrapper_finalization",
        "retained_evidence",
    )
    expected_execution_evidence = {
        key: terminal[key] for key in expanded_keys if terminal is not None and key in terminal
    }
    expected_provenance = (
        dict(plan.public_provenance) if plan.public_provenance is not None else None
    )
    expected_document = {
        "schema_version": "mrie.phase3d_coordinator_evidence.v1",
        "mode": plan.mode,
        "scenario": plan.scenario,
        "reproduction_id": plan.reproduction_id,
        "root": str(plan.root),
        "public_provenance": expected_provenance,
        "git": dict(plan.git) if plan.git is not None else None,
        "static_identities": (
            dict(plan.static_identities) if plan.static_identities is not None else None
        ),
        "execution_evidence": expected_execution_evidence,
        "commands": [dict(reference) for reference in command_refs],
        "application_capacity": dict(capacity_reference),
        "transaction_prefix": _transaction_chain_evidence(transaction),
        "secret_handling": {
            "public_provenance_environment_secret": "POPPED_BEFORE_VALIDATION",
            "public_provenance_decoded_buffer": "ZEROED_AFTER_AUTHENTICATION",
            "worker_launch_environment_secret": "REMOVED_AFTER_PROCESS_CREATE",
            "worker_launch_decoded_buffers": "ZEROED_AFTER_AUTHENTICATION_OR_FAILURE",
            "raw_secret_persisted": False,
        },
        "reservation_sha256": transaction.reservation_sha256,
    }
    expected_document |= _reduced_assurance_disclosures(
        process_tree_containment=str(process_tree_containment)
    )
    if os.path.lexists(path):
        payload = _read_direct_file(
            path,
            plan.root,
            maximum=int(reservation["maximum_bytes"]),
            stage="COORDINATOR_EVIDENCE",
        )
        document = _load_canonical_object(
            payload,
            maximum=int(reservation["maximum_bytes"]),
            stage="COORDINATOR_EVIDENCE",
        )
    else:
        expanded_keys = (
            "identities",
            "boundaries",
            "git",
            "static_identity_verification",
            "dependency_runtime",
            "git_boundary",
            "process_tree_evidence",
            "worker_claim",
            "worker_execution",
            "offline_runtime_guard",
            "candidate_output_inventory",
            "stable_equivalence",
            "synthetic_fixture_binding",
            "synthetic_fixture_member_manifest",
            "paired_failure_proof",
            "wrapper_finalization",
            "retained_evidence",
        )
        execution_evidence = {
            key: terminal[key] for key in expanded_keys if terminal is not None and key in terminal
        }
        provenance = dict(plan.public_provenance) if plan.public_provenance is not None else None
        document = {
            "schema_version": "mrie.phase3d_coordinator_evidence.v1",
            "mode": plan.mode,
            "scenario": plan.scenario,
            "reproduction_id": plan.reproduction_id,
            "root": str(plan.root),
            "public_provenance": provenance,
            "git": dict(plan.git) if plan.git is not None else None,
            "static_identities": (
                dict(plan.static_identities) if plan.static_identities is not None else None
            ),
            "execution_evidence": execution_evidence,
            "commands": [dict(reference) for reference in command_refs],
            "application_capacity": dict(capacity_reference),
            "transaction_prefix": _transaction_chain_evidence(transaction),
            "secret_handling": {
                "public_provenance_environment_secret": "POPPED_BEFORE_VALIDATION",
                "public_provenance_decoded_buffer": "ZEROED_AFTER_AUTHENTICATION",
                "worker_launch_environment_secret": "REMOVED_AFTER_PROCESS_CREATE",
                "worker_launch_decoded_buffers": "ZEROED_AFTER_AUTHENTICATION_OR_FAILURE",
                "raw_secret_persisted": False,
            },
            "reservation_sha256": transaction.reservation_sha256,
        }
        document |= _reduced_assurance_disclosures(
            process_tree_containment=str(process_tree_containment)
        )
        payload = _canonical_json_bytes(
            document,
            maximum=int(reservation["maximum_bytes"]),
        )
        _write_new(path, payload, plan.root, stage="COORDINATOR_EVIDENCE")
    expected_keys = {
        "application_capacity",
        "commands",
        "execution_evidence",
        "git",
        "mode",
        "public_provenance",
        "reproduction_id",
        "reservation_sha256",
        "root",
        "scenario",
        "schema_version",
        "secret_handling",
        "static_identities",
        "transaction_prefix",
    } | REDUCED_ASSURANCE_DISCLOSURE_KEYS
    provenance = document.get("public_provenance")
    if (
        set(document) != expected_keys
        or document != expected_document
        or document.get("schema_version") != "mrie.phase3d_coordinator_evidence.v1"
        or document.get("mode") != plan.mode
        or document.get("scenario") != plan.scenario
        or document.get("reproduction_id") != plan.reproduction_id
        or document.get("root") != str(plan.root)
        or document.get("reservation_sha256") != transaction.reservation_sha256
        or document.get("application_capacity") != dict(capacity_reference)
        or not isinstance(document.get("commands"), list)
        or len(document["commands"]) > MAX_GOVERNED_COMMANDS
        or not isinstance(document.get("execution_evidence"), dict)
        or document.get("secret_handling")
        != {
            "public_provenance_environment_secret": "POPPED_BEFORE_VALIDATION",
            "public_provenance_decoded_buffer": "ZEROED_AFTER_AUTHENTICATION",
            "worker_launch_environment_secret": "REMOVED_AFTER_PROCESS_CREATE",
            "worker_launch_decoded_buffers": "ZEROED_AFTER_AUTHENTICATION_OR_FAILURE",
            "raw_secret_persisted": False,
        }
        or (plan.public_provenance is None and provenance is not None)
        or (plan.public_provenance is not None and provenance != dict(plan.public_provenance))
    ):
        _fail(
            "COORDINATOR_EVIDENCE_INVALID",
            "Coordinator evidence failed exact structural validation.",
            stage="COORDINATOR_EVIDENCE",
            cleanup_safe=False,
        )
    if isinstance(provenance, dict):
        unsigned = provenance.get("authenticated_unsigned_provenance")
        if not isinstance(unsigned, dict) or provenance.get(
            "authenticated_unsigned_provenance_sha256"
        ) != _sha256(_canonical_json_bytes(unsigned, maximum=MAX_PUBLIC_PROVENANCE_BYTES)):
            _fail(
                "COORDINATOR_PROVENANCE_EVIDENCE_INVALID",
                "The retained authenticated provenance preimage drifted.",
                stage="COORDINATOR_EVIDENCE",
                cleanup_safe=False,
            )
    _validate_reduced_assurance_disclosures(
        document,
        process_tree_containment=str(process_tree_containment),
        stage="COORDINATOR_EVIDENCE",
    )
    return _transaction_reference(path, payload, plan.root)


def _terminal_base(
    *, mode: str, scenario: str, reproduction_id: str, started_at: str
) -> dict[str, object]:
    terminal: dict[str, object] = {
        "schema_version": SCHEMA_VERSION,
        "mode": mode,
        "scenario": scenario,
        "reproduction_id": reproduction_id,
        "started_at": started_at,
        "identities": {
            "authorized_root": str(EXPECTED_ROOT),
            "dependency_lock_sha256": LOCK_SHA256,
            "phase3_specification_sha256": SPEC_SHA256,
            "raw_snapshot_id": RAW_SNAPSHOT_ID,
            "raw_snapshot_manifest_sha256": RAW_MANIFEST_SHA256,
            "accepted_silver_snapshot_id": SILVER_SNAPSHOT_ID,
            "accepted_silver_manifest_sha256": ACCEPTED_SILVER_MANIFEST_SHA256,
            "accepted_silver_partition_sha256": ACCEPTED_SILVER_PARTITION_SHA256,
            "accepted_silver_record_count": ACCEPTED_SILVER_RECORD_COUNT,
        },
        "boundaries": {
            "accepted_artifact_access": "NONE" if mode == "REHEARSAL" else "READ_ONLY",
            "accepted_artifact_content_access": "NONE" if mode == "REHEARSAL" else "READ_ONLY",
            "git_metadata_inspection": "GOVERNED_PROJECT_ROOT_ONLY",
            "live_client_imported": False,
            "network_or_source_contact": "NONE",
            "runtime_network_guard": "PENDING_FAIL_CLOSED",
            "accepted_artifact_mutation": "PROHIBITED",
            "canonical_venv_mutation": "PROHIBITED",
            "gold_or_report_generation": "PROHIBITED",
            "whole_run_deadline_seconds": MAX_WHOLE_RUN_SECONDS,
            "deadline_enforcement": "COOPERATIVE_BETWEEN_BOUNDED_OPERATIONS",
            "accepted_runtime_guard_deadline": (
                "MONOTONIC_CHECKED_BEFORE_AND_AFTER__SYNCHRONOUS_CALL_NOT_PREEMPTED"
            ),
            "cleanup_grace_seconds": MAX_CLEANUP_GRACE_SECONDS,
            "terminal_evidence_grace_seconds": MAX_EVIDENCE_GRACE_SECONDS,
            "identity_assurance": "NOT_SEALED__DRIFT_DETECTION_ONLY",
            "same_account_concurrent_mutation_assumption": "ABSENT_DURING_GOVERNED_RUN",
            "same_account_concurrent_mutation_protection": False,
        },
        "application_capacity": {
            "configured_budgets": dict(APPLICATION_CAPACITY_BUDGETS),
            "enforcement": "APPLICATION_PRE_OPERATION_CHECKS",
            "atomic_filesystem_capacity_enforcement": False,
            "observed_final_inventory": "PENDING",
        },
    }
    if mode == "REHEARSAL":
        terminal |= _reduced_assurance_disclosures(process_tree_containment="UNPROVABLE")
    elif mode == "AUTHORIZED_REPRODUCTION":
        terminal |= {
            "assurance_profile": EXACT_DATA_BEARING_ASSURANCE_PROFILE,
            "filesystem_containment_provider": "UNSELECTED",
            "filesystem_containment_provider_contract": "COMPLETE_RULE74_PROVIDER_REQUIRED",
        }
    return terminal


def _load_canonical_object(payload: bytes, *, maximum: int, stage: str) -> dict[str, object]:
    if len(payload) > maximum:
        _fail("JSON_INPUT_TOO_LARGE", "A governed JSON document exceeds its bound.", stage=stage)
    try:
        value = json.loads(payload)
    except (UnicodeDecodeError, json.JSONDecodeError):
        _fail("JSON_INPUT_INVALID", "A governed JSON document is invalid.", stage=stage)
    if not isinstance(value, dict) or _canonical_json_bytes(value, maximum=maximum) != payload:
        _fail("JSON_INPUT_NOT_CANONICAL", "A governed JSON document is not canonical.", stage=stage)
    return value


def _load_exact_trusted_gate_result(payload: bytes, *, stage: str) -> dict[str, object]:
    """Parse the gate's frozen ordered object while rejecting duplicates and whitespace drift."""
    if len(payload) > MAX_TRUSTED_SYNTHETIC_GATE_RESULT_BYTES:
        _fail(
            "TRUSTED_SYNTHETIC_GATE_RESULT_TOO_LARGE",
            "The trusted-synthetic gate result exceeds its fixed byte bound.",
            stage=stage,
        )

    def exact_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
        keys = [key for key, _value in pairs]
        if len(keys) != len(set(keys)):
            raise ValueError("duplicate JSON key")
        return dict(pairs)

    try:
        value = json.loads(payload.decode("utf-8"), object_pairs_hook=exact_object)
        exact_payload = json.dumps(
            value,
            allow_nan=False,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=False,
        ).encode("utf-8")
    except (UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_RESULT_INVALID",
            "The trusted-synthetic gate result is not exact ordered JSON.",
            stage=stage,
        )
    if (
        not isinstance(value, dict)
        or tuple(value) != TRUSTED_SYNTHETIC_GATE_RESULT_KEYS
        or exact_payload != payload
    ):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_RESULT_INVALID",
            "The trusted-synthetic gate result lost its exact ordered key contract.",
            stage=stage,
        )
    return value


def _load_exact_trusted_gate_claim_consumption(
    payload: bytes,
    *,
    stage: str,
) -> dict[str, object]:
    """Read the create-once, order-preserving record that makes a claim non-replayable."""
    if len(payload) > MAX_TRUSTED_SYNTHETIC_GATE_CLAIM_BYTES:
        _fail(
            "TRUSTED_SYNTHETIC_GATE_CLAIM_CONSUMPTION_TOO_LARGE",
            "The gate claim-consumption record exceeds its fixed byte bound.",
            stage=stage,
        )

    def exact_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
        keys = [key for key, _value in pairs]
        if len(keys) != len(set(keys)):
            raise ValueError("duplicate JSON key")
        return dict(pairs)

    try:
        value = json.loads(payload.decode("utf-8"), object_pairs_hook=exact_object)
    except (UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_CLAIM_CONSUMPTION_INVALID",
            "The gate claim-consumption record is not exact ordered JSON.",
            stage=stage,
        )
    if (
        not isinstance(value, dict)
        or tuple(value) != TRUSTED_SYNTHETIC_GATE_CLAIM_CONSUMPTION_KEYS
        or _trusted_gate_ordered_json_bytes(
            value,
            maximum=MAX_TRUSTED_SYNTHETIC_GATE_CLAIM_BYTES,
            stage=stage,
        )
        != payload
    ):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_CLAIM_CONSUMPTION_INVALID",
            "The gate claim-consumption record lost its exact ordered contract.",
            stage=stage,
        )
    return value


def _require_string(mapping: Mapping[str, object], key: str, *, stage: str) -> str:
    value = mapping.get(key)
    if not isinstance(value, str) or not value:
        _fail("AUTHORITY_FIELD_INVALID", f"Field {key} is invalid.", stage=stage)
    return value


def _scrubbed_environment(temp: Path) -> dict[str, str]:
    retained: dict[str, str] = {}
    for name in ("COMSPEC", "SYSTEMDRIVE", "SYSTEMROOT", "WINDIR"):
        value = os.environ.get(name)
        if value:
            retained[name] = value
    retained |= {
        "TEMP": str(temp),
        "TMP": str(temp),
        "PIP_DISABLE_PIP_VERSION_CHECK": "1",
        "PIP_NO_INPUT": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONNOUSERSITE": "1",
        "PYTHONSAFEPATH": "1",
        "SOURCE_DATE_EPOCH": "315532800",
        "GIT_ATTR_NOSYSTEM": "1",
        "GIT_ASKPASS": "NUL",
        "GIT_CONFIG_GLOBAL": "NUL",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_NO_REPLACE_OBJECTS": "1",
        "GIT_OPTIONAL_LOCKS": "0",
        "GIT_TERMINAL_PROMPT": "0",
        "GCM_INTERACTIVE": "never",
        "HOME": str(temp),
        "LANG": "C",
        "LC_ALL": "C",
        "NO_COLOR": "1",
        "SSH_ASKPASS": "NUL",
        "TERM": "dumb",
        "USERPROFILE": str(temp),
        "XDG_CONFIG_HOME": str(temp),
    }
    return retained


def _environment_sha256(environment: Mapping[str, str]) -> str:
    """Bind the exact explicit child environment independent of mapping order."""
    if any(type(key) is not str or type(value) is not str for key, value in environment.items()):
        _fail(
            "WORKER_ENVIRONMENT_INVALID",
            "The worker environment cannot be bound exactly.",
            stage="WORKER_CLAIM",
        )
    projection = _environment_identity_projection(environment)
    return _sha256(_canonical_json_bytes(projection, maximum=MAX_JSON_EVIDENCE_BYTES))


def _environment_identity_projection(environment: Mapping[str, str]) -> list[dict[str, object]]:
    """Describe environment values without publishing their contents."""
    projection: list[dict[str, object]] = []
    for name, value in sorted(environment.items(), key=lambda item: (item[0].casefold(), item[0])):
        if type(name) is not str or type(value) is not str or not name or "=" in name:
            _fail(
                "PUBLIC_PROVENANCE_ENVIRONMENT_INVALID",
                "The explicit public child environment is invalid.",
                stage="PUBLIC_PROVENANCE",
            )
        encoded = value.encode("utf-8")
        projection.append(
            {
                "name": name,
                "value_utf8_bytes": len(encoded),
                "value_sha256": _sha256(encoded),
            }
        )
    return projection


def _query_process_image_path(process_id: int) -> Path:
    """Resolve one Windows process image without PATH lookup or child execution."""
    if os.name != "nt" or type(process_id) is not int or process_id <= 0:
        _fail(
            "PUBLIC_PROVENANCE_PARENT_INVALID",
            "The wrapper parent process identity is unavailable.",
            stage="PUBLIC_PROVENANCE",
        )
    import ctypes
    from ctypes import wintypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel32.OpenProcess.restype = wintypes.HANDLE
    kernel32.QueryFullProcessImageNameW.argtypes = [
        wintypes.HANDLE,
        wintypes.DWORD,
        wintypes.LPWSTR,
        ctypes.POINTER(wintypes.DWORD),
    ]
    kernel32.QueryFullProcessImageNameW.restype = wintypes.BOOL
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL
    handle = kernel32.OpenProcess(0x1000, False, process_id)
    if not handle:
        _fail(
            "PUBLIC_PROVENANCE_PARENT_INVALID",
            "The wrapper parent process image could not be opened.",
            stage="PUBLIC_PROVENANCE",
        )
    closed = False
    try:
        buffer = ctypes.create_unicode_buffer(32_768)
        length = wintypes.DWORD(len(buffer))
        if not kernel32.QueryFullProcessImageNameW(handle, 0, buffer, ctypes.byref(length)):
            _fail(
                "PUBLIC_PROVENANCE_PARENT_INVALID",
                "The wrapper parent process image could not be resolved.",
                stage="PUBLIC_PROVENANCE",
            )
        return Path(os.path.abspath(buffer.value))
    finally:
        with _defer_sigint_during_native_transition():
            closed = bool(kernel32.CloseHandle(handle))
        if not closed:
            _fail(
                "PUBLIC_PROVENANCE_PARENT_RELEASE_FAILED",
                "The wrapper parent process handle could not be released.",
                stage="PUBLIC_PROVENANCE",
                cleanup_safe=False,
            )


def _consume_public_provenance(
    encoded_payload: str,
    expected_sha256: str,
    *,
    reproduction_id: str,
    scenario: str,
) -> tuple[dict[str, object], float]:
    """Consume and authenticate one exact wrapper-issued public invocation binding."""
    secret_text = os.environ.pop(PUBLIC_PROVENANCE_SECRET_ENVIRONMENT, None)
    if not isinstance(secret_text, str):
        _fail(
            "PUBLIC_PROVENANCE_SECRET_REQUIRED",
            "A governed rehearsal requires a one-use wrapper provenance secret.",
            stage="PUBLIC_PROVENANCE",
        )
    try:
        secret = bytearray(base64.b64decode(secret_text, validate=True))
    except (binascii.Error, ValueError):
        _fail(
            "PUBLIC_PROVENANCE_ENCODING_INVALID",
            "The wrapper provenance encoding is invalid.",
            stage="PUBLIC_PROVENANCE",
        )
    try:
        try:
            payload = base64.b64decode(encoded_payload, validate=True)
        except (binascii.Error, ValueError):
            _fail(
                "PUBLIC_PROVENANCE_ENCODING_INVALID",
                "The wrapper provenance encoding is invalid.",
                stage="PUBLIC_PROVENANCE",
            )
        if (
            len(secret) != LAUNCH_SECRET_BYTES
            or len(payload) < 2
            or len(payload) > MAX_PUBLIC_PROVENANCE_BYTES
            or not SHA256_PATTERN.fullmatch(expected_sha256)
            or _sha256(payload) != expected_sha256
        ):
            _fail(
                "PUBLIC_PROVENANCE_IDENTITY_INVALID",
                "The wrapper provenance byte identity is invalid.",
                stage="PUBLIC_PROVENANCE",
            )
        provenance = _load_canonical_object(
            payload,
            maximum=MAX_PUBLIC_PROVENANCE_BYTES,
            stage="PUBLIC_PROVENANCE",
        )
        expected_keys = {
            "ambient_environment_identity",
            "argument_contract",
            "claim_hmac_sha256",
            "child_environment_after_secret_consumption",
            "child_environment_contract",
            "coordinator_identity",
            "deadline_contract",
            "deadline_utc",
            "environment_sha256",
            "mode",
            "nonce",
            "parent_pid",
            "persistent_namespace_admission",
            "powershell7_identity",
            "project_python_identity",
            "public_invocation",
            "reproduction_id",
            "scenario",
            "schema_version",
            "secret_sha256",
            "working_directory",
            "wrapper_identity",
            "wrapper_finalization_reservation",
        } | REDUCED_ASSURANCE_DISCLOSURE_KEYS
        if set(provenance) != expected_keys:
            _fail(
                "PUBLIC_PROVENANCE_SCHEMA_INVALID",
                "The wrapper provenance does not have the exact expected fields.",
                stage="PUBLIC_PROVENANCE",
            )
        supplied_hmac = provenance.get("claim_hmac_sha256")
        unsigned = dict(provenance)
        unsigned.pop("claim_hmac_sha256", None)
        secret_sha256 = _sha256(secret)
        expected_hmac = (
            hmac.new(
                secret,
                _canonical_json_bytes(unsigned, maximum=MAX_PUBLIC_PROVENANCE_BYTES),
                hashlib.sha256,
            )
            .hexdigest()
            .upper()
        )
        authentication_valid = (
            isinstance(supplied_hmac, str)
            and SHA256_PATTERN.fullmatch(supplied_hmac) is not None
            and hmac.compare_digest(supplied_hmac, expected_hmac)
            and provenance.get("secret_sha256") == secret_sha256
        )
    finally:
        for index in range(len(secret)):
            secret[index] = 0
        secret_text = ""
    if not authentication_valid:
        _fail(
            "PUBLIC_PROVENANCE_AUTHENTICATION_FAILED",
            "The one-use wrapper provenance authentication failed.",
            stage="PUBLIC_PROVENANCE",
        )
    ambient_identity = provenance.get("ambient_environment_identity")
    if not isinstance(ambient_identity, list) or len(ambient_identity) > 256:
        _fail(
            "PUBLIC_PROVENANCE_AMBIENT_ENVIRONMENT_INVALID",
            "The wrapper ambient-environment identity projection is invalid.",
            stage="PUBLIC_PROVENANCE",
        )
    ambient_names: list[str] = []
    for item in ambient_identity:
        if not isinstance(item, dict) or set(item) != {
            "name",
            "value_sha256",
            "value_utf8_bytes",
        }:
            _fail(
                "PUBLIC_PROVENANCE_AMBIENT_ENVIRONMENT_INVALID",
                "An ambient-environment identity item is invalid.",
                stage="PUBLIC_PROVENANCE",
            )
        name = item.get("name")
        byte_count = item.get("value_utf8_bytes")
        digest = item.get("value_sha256")
        if (
            not isinstance(name, str)
            or not name
            or "=" in name
            or name == PUBLIC_PROVENANCE_SECRET_ENVIRONMENT
            or isinstance(byte_count, bool)
            or not isinstance(byte_count, int)
            or not 0 <= byte_count <= MAX_JSON_EVIDENCE_BYTES
            or not isinstance(digest, str)
            or not SHA256_PATTERN.fullmatch(digest)
        ):
            _fail(
                "PUBLIC_PROVENANCE_AMBIENT_ENVIRONMENT_INVALID",
                "An ambient-environment identity item drifted.",
                stage="PUBLIC_PROVENANCE",
            )
        ambient_names.append(name)
    if ambient_names != sorted(set(ambient_names), key=lambda name: (name.casefold(), name)):
        _fail(
            "PUBLIC_PROVENANCE_AMBIENT_ENVIRONMENT_INVALID",
            "The ambient-environment identity projection is not exact and ordered.",
            stage="PUBLIC_PROVENANCE",
        )
    persistent_admission = provenance.get("persistent_namespace_admission")
    expected_shared_paths = [
        "build",
        "build/phase3d-trusted-synthetic-evidence",
        "build/phase3d-trusted-synthetic-evidence/phase3d-silver-reproduction-entry-candidate-1",
    ]
    if not isinstance(persistent_admission, dict) or set(persistent_admission) != {
        "coordinator_terminal_absent",
        "run_root_absent",
        "shared_ancestors",
        "wrapper_terminal_absent",
        "wrapper_terminal_pending_absent",
    }:
        _fail(
            "PUBLIC_PROVENANCE_PERSISTENT_ADMISSION_INVALID",
            "The persistent namespace admission evidence has invalid fields.",
            stage="PUBLIC_PROVENANCE",
        )
    shared_ancestors = persistent_admission.get("shared_ancestors")
    if not isinstance(shared_ancestors, list) or len(shared_ancestors) != len(
        expected_shared_paths
    ):
        _fail(
            "PUBLIC_PROVENANCE_PERSISTENT_ADMISSION_INVALID",
            "The shared evidence ancestors are not exactly declared.",
            stage="PUBLIC_PROVENANCE",
        )
    absent_ancestor_seen = False
    for index, item in enumerate(shared_ancestors):
        if (
            not isinstance(item, dict)
            or set(item) != {"exists", "identity", "ownership", "path", "type"}
            or item.get("path") != expected_shared_paths[index]
        ):
            _fail(
                "PUBLIC_PROVENANCE_PERSISTENT_ADMISSION_INVALID",
                "A shared evidence ancestor identity or ownership drifted.",
                stage="PUBLIC_PROVENANCE",
            )
        if item.get("exists") is True:
            if (
                absent_ancestor_seen
                or item.get("ownership") != "REQUIRED_PREEXISTING_RETAINED_INPUT"
                or item.get("type") != "DIRECTORY"
                or not isinstance(item.get("identity"), str)
                or re.fullmatch(
                    r"[0-9A-F]{8}:[0-9A-F]{8}:[0-9A-F]{8}",
                    item["identity"],
                )
                is None
            ):
                _fail(
                    "PUBLIC_PROVENANCE_PERSISTENT_ADMISSION_INVALID",
                    "A pre-existing shared ancestor identity drifted.",
                    stage="PUBLIC_PROVENANCE",
                )
        elif item.get("exists") is False:
            if (
                item.get("ownership") != "CREATE_ONCE_BY_COORDINATOR"
                or item.get("type") != "ABSENT"
                or item.get("identity") != "ABSENT"
            ):
                _fail(
                    "PUBLIC_PROVENANCE_PERSISTENT_ADMISSION_INVALID",
                    "An absent shared ancestor declaration drifted.",
                    stage="PUBLIC_PROVENANCE",
                )
            absent_ancestor_seen = True
        else:
            _fail(
                "PUBLIC_PROVENANCE_PERSISTENT_ADMISSION_INVALID",
                "A shared ancestor existence state is not exact.",
                stage="PUBLIC_PROVENANCE",
            )
        ancestor_path = EXPECTED_ROOT / PurePosixPath(expected_shared_paths[index])
        if item["exists"] is True:
            if not os.path.lexists(ancestor_path):
                _fail(
                    "PUBLIC_PROVENANCE_PERSISTENT_ADMISSION_DRIFT",
                    "A declared pre-existing shared ancestor became absent.",
                    stage="PUBLIC_PROVENANCE",
                )
            _directory_identity(ancestor_path, stage="PUBLIC_PROVENANCE")
            with _DIRECTORY_LEASE_GUARD:
                retained_ancestor = _DIRECTORY_LEASES.get(
                    os.path.normcase(str(Path(os.path.abspath(ancestor_path))))
                )
            if retained_ancestor is None:
                _fail(
                    "PUBLIC_PROVENANCE_PERSISTENT_ADMISSION_DRIFT",
                    "A declared shared ancestor did not retain an exact identity lease.",
                    stage="PUBLIC_PROVENANCE",
                )
            observed_ancestor_identity = (
                f"{retained_ancestor.volume_serial:08X}:"
                f"{(retained_ancestor.file_index >> 32) & 0xFFFFFFFF:08X}:"
                f"{retained_ancestor.file_index & 0xFFFFFFFF:08X}"
            )
            if observed_ancestor_identity != item.get("identity"):
                _fail(
                    "PUBLIC_PROVENANCE_PERSISTENT_ADMISSION_DRIFT",
                    "A declared shared ancestor identity does not match its retained handle.",
                    stage="PUBLIC_PROVENANCE",
                )
        elif os.path.lexists(ancestor_path):
            _fail(
                "PUBLIC_PROVENANCE_PERSISTENT_ADMISSION_DRIFT",
                "A declared absent shared ancestor already exists.",
                stage="PUBLIC_PROVENANCE",
            )
    if any(
        persistent_admission.get(key) is not True
        for key in (
            "coordinator_terminal_absent",
            "run_root_absent",
            "wrapper_terminal_absent",
            "wrapper_terminal_pending_absent",
        )
    ):
        _fail(
            "PUBLIC_PROVENANCE_PERSISTENT_ADMISSION_INVALID",
            "The per-run evidence namespace was not absent at admission.",
            stage="PUBLIC_PROVENANCE",
        )
    _validate_reduced_assurance_disclosures(
        provenance,
        process_tree_containment="UNPROVABLE",
        stage="PUBLIC_PROVENANCE",
    )
    expected_arguments = {
        "entry": "COORDINATOR_PUBLIC_REHEARSAL",
        "option_order": [
            "--mode",
            "--reproduction-id",
            "--scenario",
            "--public-provenance",
            "--public-provenance-sha256",
        ],
        "mode": "REHEARSAL",
        "reproduction_id": reproduction_id,
        "scenario": scenario,
        "provenance_payload_binding": "EXACT_BASE64_ARGUMENT",
        "provenance_sha256_binding": "EXACT_SEPARATE_ARGUMENT",
        "maximum_public_provenance_argument_characters": (
            MAX_PUBLIC_PROVENANCE_ARGUMENT_CHARACTERS
        ),
        "maximum_raw_argument_characters": MAX_RAW_ARGUMENT_CHARACTERS,
    }
    expected_host_temp = EXPECTED_ROOT / (
        REHEARSAL_BASE_RELATIVE_PATH
        / f"rehearsal-{reproduction_id}"
        / "scratch-environment"
        / "host-temp"
    )
    public_invocation = provenance.get("public_invocation")
    project_python_identity = provenance.get("project_python_identity")
    expected_python_path = EXPECTED_ROOT / PurePosixPath(".venv/Scripts/python.exe")
    expected_python_payload = _read_direct_file(
        expected_python_path,
        EXPECTED_ROOT,
        maximum=64 * 1024 * 1024,
        stage="PUBLIC_PROVENANCE",
    )
    raw_wrapper_arguments = (
        public_invocation.get("raw_wrapper_arguments")
        if isinstance(public_invocation, dict)
        else None
    )
    outer_request = (
        public_invocation.get("outer_request") if isinstance(public_invocation, dict) else None
    )
    coordinator_launch = (
        public_invocation.get("coordinator_launch") if isinstance(public_invocation, dict) else None
    )
    process_argv = (
        public_invocation.get("powershell_host_process_argv")
        if isinstance(public_invocation, dict)
        else None
    )
    parsed_wrapper_arguments: dict[str, str] = {}
    raw_wrapper_arguments_valid = (
        isinstance(raw_wrapper_arguments, list)
        and len(raw_wrapper_arguments) in {4, 6}
        and len(raw_wrapper_arguments) % 2 == 0
    )
    if raw_wrapper_arguments_valid:
        for index in range(0, len(raw_wrapper_arguments), 2):
            option = raw_wrapper_arguments[index]
            value = raw_wrapper_arguments[index + 1]
            if (
                not isinstance(option, str)
                or not isinstance(value, str)
                or option not in {"-Mode", "-ReproductionId", "-Scenario"}
                or option in parsed_wrapper_arguments
                or "\0" in value
            ):
                raw_wrapper_arguments_valid = False
                break
            parsed_wrapper_arguments[option] = value
    outer_reproduction_id = (
        outer_request.get("reproduction_id") if isinstance(outer_request, dict) else None
    )
    outer_scenario = outer_request.get("scenario") if isinstance(outer_request, dict) else None
    raw_wrapper_arguments_valid = raw_wrapper_arguments_valid and parsed_wrapper_arguments == {
        "-Mode": "REHEARSAL",
        "-ReproductionId": outer_reproduction_id,
        **({"-Scenario": outer_scenario} if len(raw_wrapper_arguments or []) == 6 else {}),
    }
    if outer_scenario == "SUCCESS" and scenario == "INJECT_FAILURE_AFTER_OUTPUT":
        expected_launch_relationship = "DETERMINISTIC_PAIRED_FAILURE_LEG"
        launch_relation_valid = isinstance(
            outer_reproduction_id, str
        ) and reproduction_id == _paired_failure_reproduction_id(outer_reproduction_id)
    elif outer_scenario == "SUCCESS" and scenario == "SUCCESS":
        expected_launch_relationship = "REQUESTED_SUCCESS_LEG"
        launch_relation_valid = reproduction_id == outer_reproduction_id
    else:
        expected_launch_relationship = "REQUESTED_SINGLE_LEG"
        launch_relation_valid = (
            scenario == outer_scenario and reproduction_id == outer_reproduction_id
        )
    wrapper_path_text = str(EXPECTED_ROOT / WRAPPER_SCRIPT_RELATIVE_PATH)
    process_argv_valid = (
        isinstance(process_argv, list)
        and 2 <= len(process_argv) <= 32
        and all(isinstance(item, str) and "\0" not in item for item in process_argv)
        and sum(len(item.encode("utf-8")) + 1 for item in process_argv) <= MAX_JSON_EVIDENCE_BYTES
    )
    if (
        not isinstance(public_invocation, dict)
        or set(public_invocation)
        != {
            "coordinator_working_directory",
            "coordinator_launch",
            "outer_request",
            "powershell_host_process_argv",
            "powershell_raw_command_line_sha256",
            "powershell_raw_command_line_utf8_bytes",
            "raw_wrapper_arguments",
            "resolved_wrapper_script_path",
            "script_invocation_binding",
            "wrapper_working_directory",
        }
        or outer_request
        != {
            "mode": "REHEARSAL",
            "reproduction_id": outer_reproduction_id,
            "scenario": outer_scenario,
        }
        or not isinstance(outer_reproduction_id, str)
        or not REPRODUCTION_ID_PATTERN.fullmatch(outer_reproduction_id)
        or outer_scenario not in REHEARSAL_SCENARIOS
        or coordinator_launch
        != {
            "mode": "REHEARSAL",
            "reproduction_id": reproduction_id,
            "scenario": scenario,
            "relationship": expected_launch_relationship,
        }
        or not launch_relation_valid
        or public_invocation.get("resolved_wrapper_script_path") != wrapper_path_text
        or public_invocation.get("script_invocation_binding")
        != "POWERSHELL_SCRIPT_SCOPE_PSCommandPath_PLUS_EXACT_RAW_ARGUMENTS"
        or public_invocation.get("coordinator_working_directory") != str(EXPECTED_ROOT)
        or not isinstance(public_invocation.get("wrapper_working_directory"), str)
        or not process_argv_valid
        or not raw_wrapper_arguments_valid
        or isinstance(public_invocation.get("powershell_raw_command_line_utf8_bytes"), bool)
        or not isinstance(public_invocation.get("powershell_raw_command_line_utf8_bytes"), int)
        or not 1
        <= int(public_invocation["powershell_raw_command_line_utf8_bytes"])
        <= MAX_JSON_EVIDENCE_BYTES
        or not isinstance(public_invocation.get("powershell_raw_command_line_sha256"), str)
        or not SHA256_PATTERN.fullmatch(
            str(public_invocation["powershell_raw_command_line_sha256"])
        )
        or not isinstance(project_python_identity, dict)
        or project_python_identity
        != {
            "path": str(expected_python_path),
            "bytes": len(expected_python_payload),
            "sha256": PYTHON_EXECUTABLE_SHA256,
        }
        or _sha256(expected_python_payload) != PYTHON_EXECUTABLE_SHA256
    ):
        _fail(
            "PUBLIC_PROVENANCE_OUTER_INVOCATION_INVALID",
            "The exact outer PowerShell invocation or project Python identity drifted.",
            stage="PUBLIC_PROVENANCE",
        )
    if (
        provenance.get("schema_version") != PUBLIC_PROVENANCE_SCHEMA_VERSION
        or provenance.get("mode") != "REHEARSAL"
        or provenance.get("scenario") != scenario
        or provenance.get("reproduction_id") != reproduction_id
        or provenance.get("working_directory") != str(EXPECTED_ROOT)
        or provenance.get("argument_contract") != expected_arguments
        or provenance.get("deadline_contract") != PUBLIC_DEADLINE_CONTRACT
        or provenance.get("child_environment_contract")
        != "EXPLICIT_CLOSED_UNICODE_BLOCK__NO_AMBIENT_INHERITANCE"
        or provenance.get("child_environment_after_secret_consumption")
        != _environment_identity_projection(dict(os.environ))
        or provenance.get("environment_sha256")
        != _sha256(
            _canonical_json_bytes(
                _environment_identity_projection(dict(os.environ)),
                maximum=MAX_JSON_EVIDENCE_BYTES,
            )
        )
        or not isinstance(provenance.get("ambient_environment_identity"), list)
        or provenance.get("wrapper_finalization_reservation")
        != {
            "file_count": 2,
            "maximum_bytes": MAX_JSON_EVIDENCE_BYTES,
            "total_maximum_bytes": MAX_JSON_EVIDENCE_BYTES * 2,
            "final_path": (
                REHEARSAL_BASE_RELATIVE_PATH
                / f"rehearsal-{reproduction_id}"
                / WRAPPER_TERMINAL_FILENAME
            ).as_posix(),
            "pending_path": (
                REHEARSAL_BASE_RELATIVE_PATH
                / f"rehearsal-{reproduction_id}"
                / f"{WRAPPER_TERMINAL_FILENAME}.pending"
            ).as_posix(),
            "publication": (
                "CREATE_PENDING_FLUSH_READBACK_NATIVE_NO_REPLACE_WRITE_THROUGH_POST_COMMIT_READBACK"
            ),
        }
        or set(os.environ)
        != {
            "PYTHONDONTWRITEBYTECODE",
            "PYTHONHASHSEED",
            "PYTHONNOUSERSITE",
            "PYTHONSAFEPATH",
            "SYSTEMROOT",
            "TEMP",
            "TMP",
            "WINDIR",
        }
        or os.environ.get("TEMP") != str(expected_host_temp)
        or os.environ.get("TMP") != str(expected_host_temp)
        or Path(os.path.abspath(Path.cwd())) != EXPECTED_ROOT
    ):
        _fail(
            "PUBLIC_PROVENANCE_BINDING_MISMATCH",
            "The wrapper provenance invocation, environment, deadline, or working directory drifted.",
            stage="PUBLIC_PROVENANCE",
        )
    nonce = provenance.get("nonce")
    parent_pid = provenance.get("parent_pid")
    if (
        not isinstance(nonce, str)
        or not LOWER_HEX_256_PATTERN.fullmatch(nonce)
        or isinstance(parent_pid, bool)
        or not isinstance(parent_pid, int)
        or parent_pid != os.getppid()
    ):
        _fail(
            "PUBLIC_PROVENANCE_PARENT_INVALID",
            "The wrapper provenance nonce or exact parent process drifted.",
            stage="PUBLIC_PROVENANCE",
        )
    coordinator_path = EXPECTED_ROOT / PYTHON_SCRIPT_RELATIVE_PATH
    wrapper_path = EXPECTED_ROOT / WRAPPER_SCRIPT_RELATIVE_PATH
    coordinator_payload = _read_direct_file(
        coordinator_path,
        EXPECTED_ROOT,
        maximum=2 * 1024 * 1024,
        stage="PUBLIC_PROVENANCE",
    )
    wrapper_payload = _read_direct_file(
        wrapper_path,
        EXPECTED_ROOT,
        maximum=2 * 1024 * 1024,
        stage="PUBLIC_PROVENANCE",
    )
    expected_coordinator = {
        "path": str(coordinator_path),
        "bytes": len(coordinator_payload),
        "sha256": _sha256(coordinator_payload),
    }
    expected_wrapper = {
        "path": str(wrapper_path),
        "bytes": len(wrapper_payload),
        "sha256": _sha256(wrapper_payload),
    }
    powershell_identity = provenance.get("powershell7_identity")
    if (
        provenance.get("coordinator_identity") != expected_coordinator
        or provenance.get("wrapper_identity") != expected_wrapper
        or PROJECT_STANDARD_POWERSHELL7_IDENTITY is None
        or powershell_identity != PROJECT_STANDARD_POWERSHELL7_IDENTITY
        or not isinstance(powershell_identity, dict)
        or Path(
            os.path.abspath(_require_string(powershell_identity, "path", stage="PUBLIC_PROVENANCE"))
        )
        != _query_process_image_path(parent_pid)
    ):
        _fail(
            "PUBLIC_PROVENANCE_EXECUTABLE_IDENTITY_MISMATCH",
            "The wrapper, coordinator, or exact PowerShell 7 identity drifted.",
            stage="PUBLIC_PROVENANCE",
        )
    deadline_text = provenance.get("deadline_utc")
    if not isinstance(deadline_text, str) or not deadline_text.endswith("Z"):
        _fail(
            "PUBLIC_PROVENANCE_DEADLINE_INVALID",
            "The wrapper provenance deadline is invalid.",
            stage="PUBLIC_PROVENANCE",
        )
    try:
        deadline = datetime.fromisoformat(deadline_text.removesuffix("Z") + "+00:00")
    except ValueError:
        _fail(
            "PUBLIC_PROVENANCE_DEADLINE_INVALID",
            "The wrapper provenance deadline is invalid.",
            stage="PUBLIC_PROVENANCE",
        )
    remaining = (deadline - datetime.now(UTC)).total_seconds()
    if remaining <= 0 or remaining > MAX_WHOLE_RUN_SECONDS:
        _fail(
            "PUBLIC_PROVENANCE_DEADLINE_INVALID",
            "The wrapper provenance deadline is expired or exceeds the governed bound.",
            stage="PUBLIC_PROVENANCE",
        )
    return (
        {
            "status": "VALIDATED_ONE_USE_WRAPPER_PROVENANCE",
            "provenance_sha256": expected_sha256,
            "authenticated_unsigned_provenance": unsigned,
            "authenticated_unsigned_provenance_sha256": _sha256(
                _canonical_json_bytes(unsigned, maximum=MAX_PUBLIC_PROVENANCE_BYTES)
            ),
            "wrapper_identity": expected_wrapper,
            "coordinator_identity": expected_coordinator,
            "powershell7_identity": powershell_identity,
            "project_python_identity": project_python_identity,
            "public_invocation": public_invocation,
            "argument_contract": expected_arguments,
            "environment_sha256": provenance["environment_sha256"],
            "ambient_environment_identity": {
                "entry_count": len(ambient_identity),
                "projection_sha256": _sha256(
                    _canonical_json_bytes(
                        ambient_identity,
                        maximum=MAX_PUBLIC_PROVENANCE_BYTES,
                    )
                ),
            },
            "child_environment_after_secret_consumption": {
                "entry_count": len(provenance["child_environment_after_secret_consumption"]),
                "projection_sha256": provenance["environment_sha256"],
            },
            "child_environment_contract": provenance["child_environment_contract"],
            "persistent_namespace_admission": persistent_admission,
            "wrapper_finalization_reservation": provenance["wrapper_finalization_reservation"],
            "deadline_utc": deadline_text,
        }
        | _reduced_assurance_disclosures(process_tree_containment="UNPROVABLE"),
        time.monotonic() + remaining,
    )


def _stable_value(value: object) -> object:
    if isinstance(value, datetime):
        return value.astimezone(UTC).isoformat().replace("+00:00", "Z")
    if hasattr(value, "isoformat") and callable(value.isoformat):
        return value.isoformat()
    if isinstance(value, bytes):
        return value.hex().upper()
    if isinstance(value, Decimal):
        return format(value, "f")
    if isinstance(value, (list, tuple)):
        return [_stable_value(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _stable_value(item) for key, item in value.items()}
    return value


def _stable_row_digest(rows: Sequence[dict[str, object]]) -> str:
    digest = hashlib.sha256()
    encoded_rows: list[bytes] = []
    for row in rows:
        projected = {
            key: _stable_value(value)
            for key, value in row.items()
            if key not in ROW_VOLATILE_FIELDS
        }
        encoded_rows.append(_canonical_json_bytes(projected))
    for encoded in sorted(encoded_rows):
        digest.update(encoded)
        digest.update(b"\n")
    return digest.hexdigest().upper()


def _stable_manifest(manifest: Mapping[str, object], stable_row_sha256: str) -> dict[str, object]:
    projected = {
        key: _stable_value(value)
        for key, value in manifest.items()
        if key not in MANIFEST_VOLATILE_FIELDS
    }
    partitions = projected.get("partitions")
    if not isinstance(partitions, list):
        _fail("MANIFEST_SHAPE_INVALID", "Silver partitions are invalid.", stage="COMPARE")
    stable_partitions: list[dict[str, object]] = []
    for item in partitions:
        if not isinstance(item, dict):
            _fail("MANIFEST_SHAPE_INVALID", "A silver partition is invalid.", stage="COMPARE")
        partition = {
            key: value for key, value in item.items() if key not in PARTITION_VOLATILE_FIELDS
        }
        partition["stable_row_sha256"] = stable_row_sha256
        stable_partitions.append(partition)
    projected["partitions"] = stable_partitions
    return projected


def _stable_mapping(mapping: Mapping[str, object], volatile: Sequence[str]) -> dict[str, object]:
    return {key: _stable_value(value) for key, value in mapping.items() if key not in volatile}


def _capture_direct_tree(
    path: Path,
    root: Path,
    *,
    monotonic_deadline: float | None,
    max_members: int,
    stage: str,
) -> tuple[list[tuple[Path, bytes]], list[Path], DirectoryIdentity]:
    """Capture a bounded tree only after every directory is exactly retained."""
    if type(max_members) is not int or not 0 < max_members <= MAX_ARCHIVE_MEMBERS:
        _fail(
            "DIRECT_TREE_MEMBER_BOUND_INVALID",
            "A direct-tree member bound is invalid.",
            stage=stage,
        )
    if monotonic_deadline is not None:
        _remaining_seconds(monotonic_deadline, stage=stage)
    _assert_no_reparse_chain(root, path, leaf_may_be_absent=False)
    base = _directory_identity(path, stage=stage)
    files: list[tuple[Path, bytes]] = []
    directories: list[Path] = []
    entry_count = 0
    directory_count = 0
    total_bytes = 0

    def capture(current: Path, expected: DirectoryIdentity, depth: int) -> None:
        nonlocal directory_count, entry_count, total_bytes
        if depth > MAX_CLEANUP_DEPTH:
            _fail("DIRECT_TREE_DEPTH_LIMIT", "A direct tree exceeded its depth bound.", stage=stage)
        if monotonic_deadline is not None:
            _remaining_seconds(monotonic_deadline, stage=stage)
        _require_same_directory(current, expected, stage=stage)
        observed: list[tuple[str, os.stat_result]] = []
        folded_names: set[str] = set()
        try:
            entries = os.scandir(current)
        except OSError:
            _fail(
                "DIRECT_TREE_ENUMERATION_FAILED",
                "A direct tree could not be enumerated.",
                stage=stage,
            )
        with entries:
            while True:
                if monotonic_deadline is not None:
                    _remaining_seconds(monotonic_deadline, stage=stage)
                try:
                    entry = next(entries)
                except StopIteration:
                    break
                except OSError:
                    _fail(
                        "DIRECT_TREE_ENUMERATION_FAILED",
                        "A direct tree could not be enumerated.",
                        stage=stage,
                    )
                entry_count += 1
                if entry_count > max_members:
                    _fail(
                        "DIRECT_TREE_TOO_MANY_MEMBERS",
                        "A direct tree exceeded its member bound.",
                        stage=stage,
                    )
                if (
                    not entry.name
                    or entry.name in {".", ".."}
                    or entry.name.casefold() in folded_names
                ):
                    _fail(
                        "DIRECT_TREE_NAME_INVALID",
                        "A direct tree contains an ambiguous member name.",
                        stage=stage,
                    )
                folded_names.add(entry.name.casefold())
                try:
                    details = entry.stat(follow_symlinks=False)
                except OSError:
                    _fail(
                        "DIRECT_TREE_METADATA_FAILED",
                        "Direct-tree metadata became unavailable.",
                        stage=stage,
                    )
                observed.append((entry.name, details))
        for name, details in sorted(observed, key=lambda item: item[0]):
            if monotonic_deadline is not None:
                _remaining_seconds(monotonic_deadline, stage=stage)
            member = current / name
            if _is_reparse(details):
                _fail("DIRECT_TREE_ALIAS", "A direct tree contains an alias.", stage=stage)
            if stat.S_ISDIR(details.st_mode):
                directory_count += 1
                directories.append(member)
                _require_application_capacity(
                    file_count=len(files),
                    directory_count=directory_count,
                    total_bytes=total_bytes,
                    stage=stage,
                )
                child_identity = _directory_identity(member, stage=stage)
                if child_identity != DirectoryIdentity(details.st_dev, details.st_ino):
                    _fail(
                        "DIRECT_TREE_IDENTITY_DRIFT",
                        "A direct-tree directory changed before it was retained.",
                        stage=stage,
                    )
                capture(member, child_identity, depth + 1)
                continue
            if not stat.S_ISREG(details.st_mode) or details.st_nlink != 1:
                _fail(
                    "DIRECT_TREE_FILE_INVALID",
                    "A direct tree contains a non-regular member.",
                    stage=stage,
                )
            _require_application_capacity(
                file_count=len(files) + 1,
                directory_count=directory_count,
                total_bytes=total_bytes + details.st_size,
                stage=stage,
            )
            payload = _read_direct_file(
                member,
                root,
                maximum=64 * 1024 * 1024,
                stage=stage,
                expected_identity=details,
            )
            total_bytes += len(payload)
            if total_bytes > MAX_ARCHIVE_BYTES:
                _fail(
                    "DIRECT_TREE_TOO_LARGE", "A direct tree exceeded its byte bound.", stage=stage
                )
            files.append((member, payload))
        _require_same_directory(current, expected, stage=stage)

    capture(path, base, 0)
    return files, directories, base


def _tree_inventory(
    path: Path,
    root: Path,
    *,
    monotonic_deadline: float | None = None,
    max_members: int = MAX_ARCHIVE_MEMBERS,
) -> dict[str, object]:
    """Hash a direct fixture subtree without pre-lease enumeration."""
    files, _directories, base = _capture_direct_tree(
        path,
        root,
        monotonic_deadline=monotonic_deadline,
        max_members=max_members,
        stage="FIXTURE_INVENTORY",
    )
    members = [
        {
            "path": member.relative_to(path).as_posix(),
            "bytes": len(payload),
            "sha256": _sha256(payload),
        }
        for member, payload in files
    ]
    _require_same_directory(path, base, stage="FIXTURE_INVENTORY")
    projection = _canonical_json_bytes(members, maximum=MAX_INVENTORY_PROJECTION_BYTES)
    return {
        "file_count": len(members),
        "total_bytes": sum(len(payload) for _, payload in files),
        "sha256": _sha256(projection),
    }


def _streaming_tree_inventory(
    path: Path,
    root: Path,
    *,
    monotonic_deadline: float,
    max_members: int = MAX_ARCHIVE_MEMBERS,
    stage: str,
    excluded_relative_files: frozenset[str] = frozenset(),
) -> dict[str, object]:
    """Hash a direct namespace incrementally without a projected-member JSON cap."""
    if (
        type(max_members) is not int
        or not 0 < max_members <= MAX_NAMESPACE_ENTRIES
        or not isinstance(excluded_relative_files, frozenset)
        or any(
            not isinstance(value, str)
            or not value
            or PurePosixPath(value).is_absolute()
            or ".." in PurePosixPath(value).parts
            or PurePosixPath(value).as_posix() != value
            for value in excluded_relative_files
        )
    ):
        _fail(
            "DIRECT_TREE_MEMBER_BOUND_INVALID",
            "A streaming-tree member bound is invalid.",
            stage=stage,
        )
    _remaining_seconds(monotonic_deadline, stage=stage)
    _assert_no_reparse_chain(root, path, leaf_may_be_absent=False)
    base = _directory_identity(path, stage=stage)
    digest = hashlib.sha256()
    digest.update(b"MRIE_STREAMING_TREE_INVENTORY_V1\0")
    entry_count = 0
    file_count = 0
    directory_count = 0
    total_bytes = 0

    def capture(current: Path, expected: DirectoryIdentity, depth: int) -> None:
        nonlocal entry_count, file_count, directory_count, total_bytes
        if depth > MAX_CLEANUP_DEPTH:
            _fail("DIRECT_TREE_DEPTH_LIMIT", "A direct tree exceeded its depth bound.", stage=stage)
        _remaining_seconds(monotonic_deadline, stage=stage)
        _require_same_directory(current, expected, stage=stage)
        observed: list[tuple[str, os.stat_result]] = []
        folded_names: set[str] = set()
        try:
            entries = os.scandir(current)
        except OSError:
            _fail(
                "DIRECT_TREE_ENUMERATION_FAILED",
                "A direct tree could not be enumerated.",
                stage=stage,
            )
        with entries:
            while True:
                _remaining_seconds(monotonic_deadline, stage=stage)
                try:
                    entry = next(entries)
                except StopIteration:
                    break
                except OSError:
                    _fail(
                        "DIRECT_TREE_ENUMERATION_FAILED",
                        "A direct tree could not be enumerated.",
                        stage=stage,
                    )
                entry_count += 1
                if entry_count > max_members:
                    _fail(
                        "DIRECT_TREE_TOO_MANY_MEMBERS",
                        "A direct tree exceeded its member bound.",
                        stage=stage,
                    )
                if (
                    not entry.name
                    or entry.name in {".", ".."}
                    or entry.name.casefold() in folded_names
                ):
                    _fail(
                        "DIRECT_TREE_NAME_INVALID",
                        "A direct tree contains an ambiguous member name.",
                        stage=stage,
                    )
                folded_names.add(entry.name.casefold())
                try:
                    details = entry.stat(follow_symlinks=False)
                except OSError:
                    _fail(
                        "DIRECT_TREE_METADATA_FAILED",
                        "Direct-tree metadata became unavailable.",
                        stage=stage,
                    )
                observed.append((entry.name, details))
        for name, details in sorted(observed, key=lambda item: item[0]):
            _remaining_seconds(monotonic_deadline, stage=stage)
            member = current / name
            relative_text = member.relative_to(path).as_posix()
            relative = relative_text.encode("utf-8")
            if _is_reparse(details):
                _fail("DIRECT_TREE_ALIAS", "A direct tree contains an alias.", stage=stage)
            if relative_text in excluded_relative_files:
                if not stat.S_ISREG(details.st_mode) or details.st_nlink != 1:
                    _fail(
                        "DIRECT_TREE_EXCLUSION_INVALID",
                        "A streaming inventory exclusion is not one direct regular file.",
                        stage=stage,
                    )
                entry_count -= 1
                continue
            if stat.S_ISDIR(details.st_mode):
                _require_application_capacity(
                    file_count=file_count,
                    directory_count=directory_count + 1,
                    total_bytes=total_bytes,
                    stage=stage,
                )
                child_identity = _directory_identity(member, stage=stage)
                if child_identity != DirectoryIdentity(details.st_dev, details.st_ino):
                    _fail(
                        "DIRECT_TREE_IDENTITY_DRIFT",
                        "A direct-tree directory changed before it was retained.",
                        stage=stage,
                    )
                directory_count += 1
                digest.update(b"D\0" + relative + b"\0")
                capture(member, child_identity, depth + 1)
                continue
            if not stat.S_ISREG(details.st_mode) or details.st_nlink != 1:
                _fail(
                    "DIRECT_TREE_FILE_INVALID",
                    "A direct tree contains a non-regular member.",
                    stage=stage,
                )
            _require_application_capacity(
                file_count=file_count + 1,
                directory_count=directory_count,
                total_bytes=total_bytes + details.st_size,
                stage=stage,
            )
            payload = _read_direct_file(
                member,
                root,
                maximum=64 * 1024 * 1024,
                stage=stage,
                expected_identity=details,
            )
            file_count += 1
            total_bytes += len(payload)
            if total_bytes > MAX_ARCHIVE_BYTES:
                _fail(
                    "DIRECT_TREE_TOO_LARGE", "A direct tree exceeded its byte bound.", stage=stage
                )
            digest.update(
                b"F\0"
                + relative
                + b"\0"
                + str(len(payload)).encode("ascii")
                + b"\0"
                + hashlib.sha256(payload).digest()
            )
        _require_same_directory(current, expected, stage=stage)

    capture(path, base, 0)
    return {
        "file_count": file_count,
        "directory_count": directory_count,
        "entry_count": entry_count,
        "total_bytes": total_bytes,
        "sha256": digest.hexdigest().upper(),
    }


def _assert_synthetic_inventory_has_no_provider_or_remote_identity(
    path: Path,
    root: Path,
    *,
    monotonic_deadline: float,
) -> dict[str, object]:
    """Reject provider clients and remote endpoints from executable synthetic evidence."""
    files, _directories, base = _capture_direct_tree(
        path,
        root,
        monotonic_deadline=monotonic_deadline,
        max_members=MAX_ARCHIVE_MEMBERS,
        stage="SYNTHETIC_INVENTORY",
    )
    forbidden = (
        b"http://",
        b"https://",
        b"import yfinance",
        b"from yfinance",
    )
    projection: list[dict[str, object]] = []
    for member, payload in files:
        folded = payload.lower()
        if any(token in folded for token in forbidden):
            _fail(
                "SYNTHETIC_PROVIDER_OR_REMOTE_IDENTITY_PRESENT",
                "The reduced-profile executable inventory contains a provider client or remote URL.",
                stage="SYNTHETIC_INVENTORY",
            )
        projection.append(
            {
                "path": member.relative_to(path).as_posix(),
                "bytes": len(payload),
                "sha256": _sha256(payload),
            }
        )
    _require_same_directory(path, base, stage="SYNTHETIC_INVENTORY")
    inventory_payload = _canonical_json_bytes(
        projection,
        maximum=MAX_INVENTORY_PROJECTION_BYTES,
    )
    return {
        "status": "NO_PROVIDER_CLIENT_OR_REMOTE_URL",
        "file_count": len(projection),
        "total_bytes": sum(int(item["bytes"]) for item in projection),
        "sha256": _sha256(inventory_payload),
        "forbidden_identity_count": 0,
    }


def _capture_worker_modules(
    path: Path,
    root: Path,
    *,
    monotonic_deadline: float,
) -> tuple[dict[str, object], dict[str, CapturedPythonModule], DirectoryIdentity]:
    """Capture exact MRIE source bytes while reproducing the governed site inventory."""
    files, _directories, base = _capture_direct_tree(
        path,
        root,
        monotonic_deadline=monotonic_deadline,
        max_members=MAX_ARCHIVE_MEMBERS,
        stage="WORKER_IMPORT",
    )
    members: list[dict[str, object]] = []
    modules: dict[str, CapturedPythonModule] = {}
    total = 0
    for member, payload in files:
        _remaining_seconds(monotonic_deadline, stage="WORKER_IMPORT")
        total += len(payload)
        relative = member.relative_to(path)
        members.append(
            {
                "path": relative.as_posix(),
                "bytes": len(payload),
                "sha256": _sha256(payload),
            }
        )
        if relative.suffix != ".py" or not relative.parts or relative.parts[0] != "mrie":
            continue
        module_parts = list(relative.parts)
        is_package = module_parts[-1] == "__init__.py"
        if is_package:
            module_parts.pop()
        else:
            module_parts[-1] = relative.stem
        if not module_parts or any(not part.isidentifier() for part in module_parts):
            _fail(
                "WORKER_PACKAGE_MODULE_INVALID",
                "The scratch package contains a non-canonical MRIE module path.",
                stage="WORKER_IMPORT",
            )
        module_name = ".".join(module_parts)
        if module_name in modules:
            _fail(
                "WORKER_PACKAGE_MODULE_DUPLICATE",
                "The scratch package contains an ambiguous MRIE module.",
                stage="WORKER_IMPORT",
            )
        modules[module_name] = CapturedPythonModule(
            source_path=member,
            payload=payload,
            is_package=is_package,
        )
    _require_same_directory(path, base, stage="WORKER_IMPORT")
    projection = _canonical_json_bytes(members, maximum=MAX_INVENTORY_PROJECTION_BYTES)
    inventory = {
        "file_count": len(members),
        "total_bytes": total,
        "sha256": _sha256(projection),
    }
    root_module = modules.get("mrie")
    if root_module is None or not root_module.is_package:
        _fail(
            "WORKER_PACKAGE_ROOT_MISSING",
            "The captured scratch package has no exact MRIE package root.",
            stage="WORKER_IMPORT",
        )
    return inventory, modules, base


class _BoundDependencyImporter(importlib.abc.MetaPathFinder):
    """Expose only the frozen dependency roots needed by the reduced worker."""

    def __init__(self, dependency_site: Path, dependency_identity: DirectoryIdentity) -> None:
        self.dependency_site = dependency_site
        self.dependency_identity = dependency_identity
        self._resolved: dict[str, dict[str, object]] = {}

    def assert_bound(self, *, stage: str) -> None:
        _require_same_directory(self.dependency_site, self.dependency_identity, stage=stage)

    def find_spec(
        self,
        fullname: str,
        path: Sequence[str] | None,
        target: ModuleType | None = None,
    ) -> importlib.machinery.ModuleSpec | None:
        del target
        root_name = fullname.partition(".")[0]
        if root_name in REDUCED_DEPENDENCY_PROVIDER_DENYLIST:
            raise ImportError("A prohibited provider dependency import was refused.")
        if root_name not in REDUCED_DEPENDENCY_TOP_LEVEL_ALLOWLIST:
            return None
        self.assert_bound(stage="WORKER_IMPORT")
        search_path = [str(self.dependency_site)] if path is None else list(path)
        for item in search_path:
            try:
                Path(os.path.abspath(item)).relative_to(self.dependency_site)
            except ValueError as exc:
                raise ImportError("A dependency submodule search escaped its bound site.") from exc
        spec = importlib.machinery.PathFinder.find_spec(fullname, search_path)
        if spec is None:
            raise ImportError("An allowlisted frozen dependency module is unavailable.")
        origin_files: list[Path] = []
        package_directories: list[Path] = []
        if isinstance(spec.origin, str) and spec.origin not in {"built-in", "frozen"}:
            origin_files.append(Path(os.path.abspath(spec.origin)))
        if spec.submodule_search_locations is not None:
            package_directories.extend(
                Path(os.path.abspath(item)) for item in spec.submodule_search_locations
            )
        locations = [*origin_files, *package_directories]
        if not locations or not origin_files:
            raise ImportError("An allowlisted dependency has no bound filesystem origin.")
        for location in locations:
            try:
                location.relative_to(self.dependency_site)
            except ValueError as exc:
                raise ImportError(
                    "An allowlisted dependency resolved outside its bound site."
                ) from exc
            _assert_no_reparse_chain(
                self.dependency_site,
                location,
                leaf_may_be_absent=False,
            )
        origin_evidence: list[dict[str, object]] = []
        for origin in sorted(origin_files):
            payload = _read_direct_file(
                origin,
                self.dependency_site,
                maximum=MAX_SOURCE_ARCHIVE_BYTES,
                stage="WORKER_IMPORT",
            )
            origin_evidence.append(
                {
                    "path": origin.relative_to(self.dependency_site).as_posix(),
                    "bytes": len(payload),
                    "sha256": _sha256(payload),
                }
            )
        directory_evidence: list[dict[str, object]] = []
        for directory in sorted(package_directories):
            details = os.stat(directory, follow_symlinks=False)
            if not stat.S_ISDIR(details.st_mode):
                raise ImportError("A dependency package search location is not a directory.")
            directory_evidence.append(
                {
                    "path": directory.relative_to(self.dependency_site).as_posix(),
                    "device": details.st_dev,
                    "inode": details.st_ino,
                }
            )
        self._resolved[fullname] = {
            "module": fullname,
            "origin_files": origin_evidence,
            "package_directories": directory_evidence,
        }
        self.assert_bound(stage="WORKER_IMPORT")
        return spec

    def evidence(self) -> dict[str, object]:
        members = [self._resolved[name] for name in sorted(self._resolved)]
        for member in members:
            for origin in member["origin_files"]:
                path = self.dependency_site / PurePosixPath(str(origin["path"]))
                payload = _read_direct_file(
                    path,
                    self.dependency_site,
                    maximum=MAX_SOURCE_ARCHIVE_BYTES,
                    stage="WORKER_IMPORT",
                )
                if len(payload) != origin["bytes"] or _sha256(payload) != origin["sha256"]:
                    _fail(
                        "WORKER_DEPENDENCY_ORIGIN_DRIFT",
                        "A loaded dependency origin changed before worker completion.",
                        stage="WORKER_IMPORT",
                    )
            for directory in member["package_directories"]:
                path = self.dependency_site / PurePosixPath(str(directory["path"]))
                details = os.stat(path, follow_symlinks=False)
                if (
                    not stat.S_ISDIR(details.st_mode)
                    or details.st_dev != directory["device"]
                    or details.st_ino != directory["inode"]
                ):
                    _fail(
                        "WORKER_DEPENDENCY_DIRECTORY_DRIFT",
                        "A dependency package directory changed before worker completion.",
                        stage="WORKER_IMPORT",
                    )
        self.assert_bound(stage="WORKER_IMPORT")
        payload = _canonical_json_bytes(members, maximum=MAX_INVENTORY_PROJECTION_BYTES)
        return {
            "status": "EXACT_ALLOWLIST_META_PATH_ONLY",
            "dependency_site": str(self.dependency_site),
            "dependency_site_added_to_sys_path": False,
            "top_level_allowlist": list(REDUCED_DEPENDENCY_TOP_LEVEL_ALLOWLIST),
            "provider_denylist": list(REDUCED_DEPENDENCY_PROVIDER_DENYLIST),
            "dependency_site_identity": {
                "device": self.dependency_identity.device,
                "inode": self.dependency_identity.inode,
            },
            "resolved_module_count": len(members),
            "resolved_modules": members,
            "resolved_origin_file_count": sum(len(member["origin_files"]) for member in members),
            "resolved_origin_total_bytes": sum(
                int(origin["bytes"]) for member in members for origin in member["origin_files"]
            ),
            "resolved_inventory_sha256": _sha256(payload),
        }


class _BoundMrieImporter(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    """Load every MRIE module from exact already-hashed source bytes."""

    def __init__(
        self,
        package_root: Path,
        package_identity: DirectoryIdentity,
        modules: Mapping[str, CapturedPythonModule],
        dependency_importer: _BoundDependencyImporter | None = None,
    ) -> None:
        self.package_root = package_root
        self.package_identity = package_identity
        self._modules = dict(modules)
        self.dependency_importer = dependency_importer

    def assert_bound(self, *, stage: str) -> None:
        _require_same_directory(self.package_root, self.package_identity, stage=stage)
        if self.dependency_importer is not None:
            self.dependency_importer.assert_bound(stage=stage)

    def find_spec(
        self,
        fullname: str,
        path: Sequence[str] | None,
        target: ModuleType | None = None,
    ) -> importlib.machinery.ModuleSpec | None:
        del path, target
        if fullname != "mrie" and not fullname.startswith("mrie."):
            return None
        self.assert_bound(stage="WORKER_IMPORT")
        captured = self._modules.get(fullname)
        if captured is None:
            raise ImportError("An uncaptured MRIE module import was refused.")
        spec = importlib.machinery.ModuleSpec(
            fullname,
            self,
            origin=str(captured.source_path),
            is_package=captured.is_package,
        )
        spec.has_location = True
        if captured.is_package:
            spec.submodule_search_locations = [str(captured.source_path.parent)]
        return spec

    def create_module(self, spec: importlib.machinery.ModuleSpec) -> ModuleType | None:
        del spec
        return None

    def exec_module(self, module: ModuleType) -> None:
        self.assert_bound(stage="WORKER_IMPORT")
        captured = self._modules.get(module.__name__)
        if captured is None:
            raise ImportError("An uncaptured MRIE module execution was refused.")
        code = compile(
            captured.payload,
            str(captured.source_path),
            "exec",
            dont_inherit=True,
        )
        exec(code, module.__dict__)
        self.assert_bound(stage="WORKER_IMPORT")


def _fixture_config() -> bytes:
    text = """project:
  name: Market Rotation Intelligence Engine
  abbreviation: MRIE
  authorized_root: '.'
environment:
  name: development
  timezone: America/New_York
paths:
  config: config
  data: data
  cache: data/cache
  raw: data/raw/synthetic
  silver: data/silver/accepted
  gold: data/gold
  warehouse: data/warehouse
  quarantine: data/quarantine
  logs: logs
  models: models
  reports: reports
  tasks: tasks
  database: data/warehouse/mrie.duckdb
logging:
  level: INFO
  console_enabled: false
  file_enabled: false
  jsonl_path: logs/mrie.jsonl
  max_bytes: 10000
  backup_count: 1
source:
  provider_id: synthetic_fixture
  client_library: synthetic_document_only
  provider_endpoint: not_applicable
  mapping_version: mrie.synthetic_fixture.v1
  history_basis: LATEST_REVISED_HISTORY
  network_enabled: false
  credential_env_var: null
  allowed_hosts: []
  allowed_path_prefixes: []
  cutoff_time: '21:00:00'
  cutoff_timezone: America/New_York
  max_requests_per_minute: 6
  read_timeout_seconds: 10.0
  max_response_bytes: 25000000
  max_pages: 1
  raw_path: data/raw/synthetic
  cache_path: data/cache/synthetic-fixture
  retry:
    max_attempts: 3
    base_backoff_seconds: 1.0
    max_backoff_seconds: 8.0
    jitter_seconds: 0.25
"""
    return text.encode("utf-8")


def _write_fixture_root(source_root: Path, fixture_root: Path) -> None:
    """Create only a disposable governed mini-root beneath the rehearsal run."""
    control_payloads = (
        ("AGENTS.md", b"# MRIE Phase 3D disposable rehearsal root\n"),
        ("config/base.yaml", _fixture_config()),
        (
            "docs/ARCHITECTURE_BLUEPRINT.md",
            b"# Disposable Phase 3D reproduction fixture\n",
        ),
        (
            "pyproject.toml",
            b"[project]\nname='mrie-phase3d-rehearsal'\nversion='0.0.0'\n",
        ),
        ("requirements.lock", b"# frozen synthetic fixture dependency identity\n"),
    )
    prepared_members = sorted(
        (
            {"path": path, "bytes": len(payload), "sha256": _sha256(payload)}
            for path, payload in control_payloads
        ),
        key=lambda item: str(item["path"]),
    )
    if prepared_members != [dict(item) for item in SYNTHETIC_CONTROL_FROZEN_MEMBERS]:
        _fail(
            "SYNTHETIC_CONTROL_STATIC_FREEZE_DRIFT",
            "The prepared control fixture differs from its public pre-worker byte freeze.",
            stage="FIXTURE",
        )
    for relative in (PurePosixPath("docs"), PurePosixPath("config")):
        _create_directories(fixture_root, relative)
    for path, payload in control_payloads:
        _write_new(fixture_root / PurePosixPath(path), payload, source_root, stage="FIXTURE")


def _import_worker_dependencies(
    package_importer: _BoundMrieImporter | None = None,
) -> dict[str, object]:
    """Import production code only after the stdlib plan gate has passed."""
    if package_importer is not None:
        package_importer.assert_bound(stage="WORKER_IMPORT")
        if any(name == "mrie" or name.startswith("mrie.") for name in sys.modules):
            _fail(
                "WORKER_PACKAGE_PRELOADED",
                "An MRIE module was loaded before bound package activation.",
                stage="WORKER_IMPORT",
            )
    from pydantic import BaseModel, ConfigDict

    import mrie
    import mrie.paths as governed_paths
    import mrie.silver.reader as silver_reader_module
    from mrie.paths import safe_read_bytes
    from mrie.silver.manifests import load_silver_snapshot_manifest
    from mrie.silver.normalize import read_observation_table
    from mrie.silver.publish import build_silver_snapshot, verify_silver_snapshot
    from mrie.sources.calendar import xnys_sessions
    from mrie.sources.manifests import (
        DispositionCounts,
        ImmutableManifestStore,
        QualityManifest,
        QualityRuleDetails,
        QualityRuleResult,
        QualityScope,
        RunManifest,
        SnapshotManifest,
        SnapshotPartition,
    )
    from mrie.sources.models import SourceManifest, SourceManifestStatus
    from mrie.sources.storage import ImmutablePayloadStore

    class SyntheticRequestManifest(BaseModel):
        """Worker-local non-provider request/document identity."""

        model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

        schema_version: Literal["mrie.synthetic_request_manifest.v1"] = (
            "mrie.synthetic_request_manifest.v1"
        )
        contract_version: Literal["mrie.contracts.v1"] = "mrie.contracts.v1"
        request_manifest_id: str
        run_id: str
        source_kind: Literal["SYNTHETIC_FIXTURE"] = "SYNTHETIC_FIXTURE"
        transport: Literal["NONE"] = "NONE"
        remote_identity: Literal["NOT_APPLICABLE"] = "NOT_APPLICABLE"
        symbol: str
        start: date
        end: date
        requested_at: datetime
        created_at: datetime

    original_canonical_manifest_bytes = silver_reader_module.canonical_manifest_bytes
    original_as_manifest_model = silver_reader_module._as_manifest_model

    def synthetic_canonical_manifest_bytes(manifest: object) -> bytes:
        if type(manifest) is SyntheticRequestManifest:
            return _canonical_json_bytes(manifest.model_dump(mode="json"))
        return original_canonical_manifest_bytes(manifest)

    def synthetic_as_manifest_model(parsed: BaseModel) -> object:
        if type(parsed) is SyntheticRequestManifest:
            return parsed
        return original_as_manifest_model(parsed)

    silver_reader_module.YFinanceRequestManifest = SyntheticRequestManifest
    silver_reader_module.canonical_manifest_bytes = synthetic_canonical_manifest_bytes
    silver_reader_module._as_manifest_model = synthetic_as_manifest_model

    original_safe_write_new_bytes = governed_paths.safe_write_new_bytes

    def capacity_safe_write_new_bytes(path: str | Path, payload: bytes, root: Path) -> Path:
        if type(payload) is not bytes:
            _fail(
                "APPLICATION_CAPACITY_OBSERVATION_INVALID",
                "A production-store write has no exact byte payload.",
                stage="WORKER_CAPACITY_RESERVATION",
            )
        target = Path(path)
        if not target.is_absolute():
            target = Path(root) / target
        ledger = _APPLICATION_CAPACITY_LEDGER
        if ledger is None:
            _fail(
                "APPLICATION_CAPACITY_LEDGER_MISSING",
                "A production-store write has no run-scoped capacity ledger.",
                stage="WORKER_CAPACITY_RESERVATION",
            )
        parent_reservations = _reserve_missing_parent_directories(
            target,
            ledger.run_root,
            stage="WORKER_CAPACITY_RESERVATION",
        )
        file_reservation = CapacityReservationOwnership()
        try:
            _reserve_application_file(
                target,
                len(payload),
                stage="WORKER_CAPACITY_RESERVATION",
                ownership=file_reservation,
            )
            return original_safe_write_new_bytes(target, payload, root)
        except BaseException as exc:
            if file_reservation.committed and not os.path.lexists(target):
                try:
                    _rollback_application_file_reservation(
                        target,
                        len(payload),
                        file_reservation,
                        stage="WORKER_CAPACITY_RESERVATION",
                    )
                except BaseException as rollback_exc:
                    exc.add_note(
                        "An exact worker-file capacity reservation rollback failed: "
                        f"{type(rollback_exc).__name__}."
                    )
            for directory, ownership in reversed(parent_reservations):
                if not ownership.committed or os.path.lexists(directory):
                    continue
                try:
                    _rollback_application_directory_reservation(
                        directory,
                        ownership,
                        stage="WORKER_CAPACITY_RESERVATION",
                    )
                except BaseException as rollback_exc:
                    exc.add_note(
                        "An exact worker-parent capacity reservation rollback failed: "
                        f"{type(rollback_exc).__name__}."
                    )
            raise

    governed_paths.safe_write_new_bytes = capacity_safe_write_new_bytes
    for module_name, loaded_module in tuple(sys.modules.items()):
        if (
            module_name.startswith("mrie.")
            and loaded_module is not None
            and getattr(loaded_module, "safe_write_new_bytes", None)
            is original_safe_write_new_bytes
        ):
            loaded_module.safe_write_new_bytes = capacity_safe_write_new_bytes

    if package_importer is not None:
        package_importer.assert_bound(stage="WORKER_IMPORT")
        if mrie.__loader__ is not package_importer:
            _fail(
                "WORKER_PACKAGE_UNBOUND",
                "MRIE did not import through the bound in-memory package loader.",
                stage="WORKER_IMPORT",
            )
        for name, loaded_module in tuple(sys.modules.items()):
            if (name == "mrie" or name.startswith("mrie.")) and (
                loaded_module is None or loaded_module.__loader__ is not package_importer
            ):
                _fail(
                    "WORKER_PACKAGE_UNBOUND",
                    "An MRIE module bypassed the bound in-memory package loader.",
                    stage="WORKER_IMPORT",
                )
        package_importer.assert_bound(stage="WORKER_IMPORT")
    return {
        "safe_read_bytes": safe_read_bytes,
        "load_silver_snapshot_manifest": load_silver_snapshot_manifest,
        "read_observation_table": read_observation_table,
        "build_silver_snapshot": build_silver_snapshot,
        "verify_silver_snapshot": verify_silver_snapshot,
        "xnys_sessions": xnys_sessions,
        "DispositionCounts": DispositionCounts,
        "ImmutableManifestStore": ImmutableManifestStore,
        "QualityManifest": QualityManifest,
        "QualityRuleDetails": QualityRuleDetails,
        "QualityRuleResult": QualityRuleResult,
        "QualityScope": QualityScope,
        "RunManifest": RunManifest,
        "SnapshotManifest": SnapshotManifest,
        "SnapshotPartition": SnapshotPartition,
        "SyntheticRequestManifest": SyntheticRequestManifest,
        "SourceManifest": SourceManifest,
        "SourceManifestStatus": SourceManifestStatus,
        "ImmutablePayloadStore": ImmutablePayloadStore,
        "canonical_manifest_bytes": synthetic_canonical_manifest_bytes,
    }


def _bar_timestamp(session_date: date) -> int:
    return int(
        datetime(
            session_date.year, session_date.month, session_date.day, 13, 30, tzinfo=UTC
        ).timestamp()
    )


def _chart_document(
    symbol: str,
    session_dates: tuple[date, ...],
    *,
    dividend_on: date | None = None,
    split_on: date | None = None,
    capital_gain_on: date | None = None,
) -> dict[str, object]:
    opens = [100.0 + index for index in range(len(session_dates))]
    events: dict[str, object] = {}
    if dividend_on is not None:
        stamp = _bar_timestamp(dividend_on)
        events["dividends"] = {str(stamp): {"amount": 0.25, "date": stamp}}
    if split_on is not None:
        stamp = _bar_timestamp(split_on)
        events["splits"] = {
            str(stamp): {"date": stamp, "numerator": 2, "denominator": 1, "splitRatio": "2:1"}
        }
    if capital_gain_on is not None:
        stamp = _bar_timestamp(capital_gain_on)
        events["capitalGains"] = {str(stamp): {"amount": 0.5, "date": stamp}}
    result: dict[str, object] = {
        "meta": {
            "symbol": symbol,
            "currency": "USD",
            "instrumentType": "ETF",
            "exchangeTimezoneName": "America/New_York",
            "dataGranularity": "1d",
        },
        "timestamp": [_bar_timestamp(item) for item in session_dates],
        "indicators": {
            "quote": [
                {
                    "open": opens,
                    "high": [value + 2.0 for value in opens],
                    "low": [value - 1.0 for value in opens],
                    "close": [value + 1.0 for value in opens],
                    "volume": [1_000_000 + index for index in range(len(opens))],
                }
            ],
            "adjclose": [{"adjclose": [value + 0.5 for value in opens]}],
        },
    }
    if events:
        result["events"] = events
    return {"chart": {"result": [result], "error": None}}


def _publish_synthetic_raw_fixture(
    fixture_root: Path,
    dependencies: Mapping[str, object],
    *,
    monotonic_deadline: float,
) -> tuple[str, dict[str, object]]:
    """Freeze every synthetic member before the first governed fixture write."""
    recipe_payload = _canonical_json_bytes(SYNTHETIC_FIXTURE_RECIPE)
    if (
        len(recipe_payload) != SYNTHETIC_FIXTURE_RECIPE_BYTE_COUNT
        or _sha256(recipe_payload) != SYNTHETIC_FIXTURE_RECIPE_SHA256
    ):
        _fail(
            "SYNTHETIC_FIXTURE_RECIPE_DRIFT",
            "The exact synthetic fixture recipe identity drifted.",
            stage="WORKER",
        )
    symbols = ("XLK", "XLF", "SPY")
    sessions = tuple(date(2026, 8, day) for day in (24, 25, 26, 27, 28))
    run_id = "c3b-synthetic-20260906"
    snapshot_id = f"snapshot-{run_id}"
    retrieval_started = datetime(2026, 8, 31, 2, 36, tzinfo=UTC)
    retrieval_time = datetime(2026, 8, 31, 2, 36, 30, tzinfo=UTC)
    evaluated_at = datetime(2026, 8, 31, 2, 39, 26, tzinfo=UTC)
    xnys_sessions = dependencies["xnys_sessions"]

    def close(day: date) -> datetime:
        observed = xnys_sessions(day, day)
        if len(observed) != 1:
            _fail(
                "SYNTHETIC_CALENDAR_INVALID", "Synthetic session resolution failed.", stage="WORKER"
            )
        return observed[0].close_time

    canonical_manifest_bytes = dependencies["canonical_manifest_bytes"]
    payload_records: list[tuple[str, bytes, str]] = []
    request_records: list[tuple[str, object, bytes, str]] = []
    source_records: list[tuple[str, object, bytes, str]] = []
    partitions: list[object] = []
    source_ids: list[str] = []
    for symbol in symbols:
        document = _chart_document(
            symbol,
            sessions,
            dividend_on=sessions[-1] if symbol == "XLK" else None,
            split_on=sessions[1] if symbol == "XLF" else None,
            capital_gain_on=sessions[0] if symbol == "SPY" else None,
        )
        payload = _canonical_json_bytes(document, maximum=4 * 1024 * 1024)
        expected_payload = SYNTHETIC_FIXTURE_RECIPE["payload_identities"][symbol]
        if (
            len(payload) != expected_payload["bytes"]
            or _sha256(payload) != expected_payload["sha256"]
        ):
            _fail(
                "SYNTHETIC_FIXTURE_PAYLOAD_DRIFT",
                "A synthetic fixture payload drifted from its frozen byte identity.",
                stage="WORKER",
            )
        payload_sha256 = _sha256(payload)
        payload_relative_path = (
            PurePosixPath("data/raw/synthetic/responses/sha256")
            / payload_sha256[:2]
            / f"{payload_sha256}.json"
        )
        payload_records.append((symbol, payload, payload_relative_path.as_posix()))
        request_id = f"request-{run_id}-{symbol.lower()}"
        request_manifest = dependencies["SyntheticRequestManifest"](
            request_manifest_id=request_id,
            run_id=run_id,
            symbol=symbol,
            start=sessions[0],
            end=sessions[-1] + timedelta(days=1),
            requested_at=retrieval_started,
            created_at=retrieval_started,
        )
        request_payload = _canonical_json_bytes(request_manifest.model_dump(mode="json"))
        request_digest = hashlib.sha256(request_id.encode("utf-8")).hexdigest().upper()
        request_relative_path = (
            PurePosixPath("data/raw/synthetic/manifests/request/identity-sha256")
            / request_digest[:2]
            / f"{request_digest}.json"
        )
        request_records.append(
            (request_id, request_manifest, request_payload, request_relative_path.as_posix())
        )
        source_id = f"source-{run_id}-{symbol.lower()}-attempt-1-complete"
        source_manifest = dependencies["SourceManifest"](
            source_manifest_id=source_id,
            source_name="MRIE Phase 3D synthetic fixture",
            source_version="1.0.0",
            source_type="SYNTHETIC_TEST",
            request_or_document_identity=request_id,
            retrieval_started_at=retrieval_started,
            retrieval_time=retrieval_time,
            coverage_start=close(sessions[0]),
            coverage_end=close(sessions[-1]),
            publication_time=None,
            content_sha256=payload_sha256,
            byte_count=len(payload),
            record_count=len(sessions),
            source_schema_version="mrie.synthetic_chart_fixture.v1",
            schema_mapping_version="mrie.synthetic_fixture.v1",
            licensing_status="SYNTHETIC_ONLY",
            licensing_notes="Disposable synthetic Phase 3D rehearsal evidence.",
            retention_constraints=("PROJECT_LOCAL_RESEARCH_ONLY",),
            run_id=run_id,
            status=dependencies["SourceManifestStatus"].COMPLETE,
            created_at=retrieval_time,
        )
        source_payload = canonical_manifest_bytes(source_manifest)
        source_digest = hashlib.sha256(source_id.encode("utf-8")).hexdigest().upper()
        source_relative_path = (
            PurePosixPath("data/raw/synthetic/manifests/sources/identity-sha256")
            / source_digest[:2]
            / f"{source_digest}.json"
        )
        source_records.append(
            (source_id, source_manifest, source_payload, source_relative_path.as_posix())
        )
        source_ids.append(source_id)
        partitions.append(
            dependencies["SnapshotPartition"](
                path=payload_relative_path.as_posix(),
                sha256=payload_sha256,
                byte_count=len(payload),
                record_count=len(sessions),
                schema_version="mrie.synthetic_chart_fixture.v1",
                min_event_time=close(sessions[0]),
                max_event_time=close(sessions[-1]),
                min_availability_time=retrieval_time,
                max_availability_time=retrieval_time,
            )
        )
    raw_records = len(symbols) * len(sessions)
    quality = dependencies["QualityManifest"](
        quality_manifest_id=f"quality-{run_id}",
        run_id=run_id,
        snapshot_id=snapshot_id,
        evaluated_at=evaluated_at,
        data_cutoff_at=close(sessions[-1]),
        scope=dependencies["QualityScope"](
            dataset="synthetic_raw",
            fields=("open", "close"),
            instruments=symbols,
            session_dates=sessions,
        ),
        expected_record_count=raw_records,
        observed_record_count=raw_records,
        disposition_counts=dependencies["DispositionCounts"](
            ACCEPT=0, ACCEPT_WITH_WARNING=raw_records, QUARANTINE=0, REJECT=0
        ),
        flag_counts=(),
        rule_results=(
            dependencies["QualityRuleResult"](
                rule_id="availability.inferred",
                status="WARN",
                affected_count=raw_records,
                details=dependencies["QualityRuleDetails"](summary="synthetic"),
            ),
        ),
        thresholds_fingerprint="synthetic",
        exceptions=(),
        final_state="WARN",
    )
    snapshot = dependencies["SnapshotManifest"](
        snapshot_id=snapshot_id,
        run_id=run_id,
        code_identity="synthetic-acquisition",
        configuration_fingerprint="synthetic",
        data_cutoff_at=close(sessions[-1]),
        decision_eligible_at=evaluated_at,
        universe_version_id="mrie.core19.v1",
        source_manifest_ids=tuple(source_ids),
        partitions=tuple(partitions),
        quality_manifest_id=quality.quality_manifest_id,
        quality_state="WARN",
        publication_status="COMPLETE",
        created_at=evaluated_at,
    )
    quality_payload = canonical_manifest_bytes(quality)
    snapshot_payload = canonical_manifest_bytes(snapshot)

    def manifest_member(kind: str, identity: str, payload: bytes) -> dict[str, object]:
        identity_sha256 = hashlib.sha256(identity.encode("utf-8")).hexdigest().upper()
        return {
            "path": (
                PurePosixPath("data/raw/synthetic/manifests")
                / kind
                / "identity-sha256"
                / identity_sha256[:2]
                / f"{identity_sha256}.json"
            ).as_posix(),
            "bytes": len(payload),
            "sha256": _sha256(payload),
        }

    expected_members: list[dict[str, object]] = []
    expected_members.extend(
        {
            "path": path,
            "bytes": len(payload),
            "sha256": _sha256(payload),
        }
        for _symbol, payload, path in payload_records
    )
    expected_members.extend(
        {
            "path": path,
            "bytes": len(payload),
            "sha256": _sha256(payload),
        }
        for _identity, _manifest, payload, path in request_records
    )
    expected_members.extend(
        {
            "path": path,
            "bytes": len(payload),
            "sha256": _sha256(payload),
        }
        for _identity, _manifest, payload, path in source_records
    )
    expected_members.append(
        manifest_member("quality", quality.quality_manifest_id, quality_payload)
    )
    expected_members.append(manifest_member("snapshots", snapshot_id, snapshot_payload))
    expected_members.sort(key=lambda item: str(item["path"]))
    if len(expected_members) != 11 or len({str(item["path"]) for item in expected_members}) != 11:
        _fail(
            "SYNTHETIC_FIXTURE_MEMBER_SET_INVALID",
            "The complete synthetic fixture member set is not exact.",
            stage="WORKER",
        )
    expected_directories: set[str] = set()
    synthetic_prefix = PurePosixPath("data/raw/synthetic")
    for member in expected_members:
        relative = PurePosixPath(str(member["path"])).relative_to(synthetic_prefix)
        parent = relative.parent
        while parent != PurePosixPath("."):
            expected_directories.add(parent.as_posix())
            parent = parent.parent
    member_projection = _canonical_json_bytes(
        expected_members,
        maximum=MAX_INVENTORY_PROJECTION_BYTES,
    )
    fixture_member_binding = {
        "schema_version": "mrie.phase3d_synthetic_fixture_member_manifest.v1",
        "prepared_before_first_write": True,
        "file_count": len(expected_members),
        "directory_count": len(expected_directories),
        "total_bytes": sum(int(item["bytes"]) for item in expected_members),
        "members": expected_members,
        "members_sha256": _sha256(member_projection),
        "quality_decision": SYNTHETIC_FIXTURE_RECIPE["quality_decision"],
        "raw_record_count": raw_records,
        "snapshot_id": snapshot_id,
    }
    frozen_binding = _synthetic_fixture_binding()["member_manifest"]
    if (
        not isinstance(frozen_binding, dict)
        or expected_members != frozen_binding.get("members")
        or fixture_member_binding["file_count"] != frozen_binding.get("file_count")
        or fixture_member_binding["directory_count"] != frozen_binding.get("directory_count")
        or fixture_member_binding["total_bytes"] != frozen_binding.get("total_bytes")
        or fixture_member_binding["members_sha256"] != frozen_binding.get("members_sha256")
        or fixture_member_binding["quality_decision"] != frozen_binding.get("quality_decision")
        or fixture_member_binding["raw_record_count"] != frozen_binding.get("raw_record_count")
        or fixture_member_binding["snapshot_id"] != frozen_binding.get("snapshot_id")
    ):
        _fail(
            "SYNTHETIC_FIXTURE_STATIC_FREEZE_DRIFT",
            "The prepared fixture differs from the public pre-worker byte freeze.",
            stage="WORKER",
        )

    # No raw fixture path has been created before this point.  Publication
    # below must reproduce the already-frozen raw-member projection exactly.
    payload_store = dependencies["ImmutablePayloadStore"](
        fixture_root, Path("data/raw/synthetic/responses")
    )
    manifest_store = dependencies["ImmutableManifestStore"](
        fixture_root, Path("data/raw/synthetic/manifests")
    )
    for index, (_symbol, payload, payload_path) in enumerate(payload_records):
        stored = payload_store.write(payload)
        if (
            stored.path.relative_to(fixture_root).as_posix() != payload_path
            or stored.content_sha256 != _sha256(payload)
            or stored.byte_count != len(payload)
        ):
            _fail(
                "SYNTHETIC_FIXTURE_PUBLICATION_DRIFT",
                "A synthetic payload publication drifted from its pre-write identity.",
                stage="WORKER",
            )
        request_id, _request, request_payload, request_path = request_records[index]
        request_target = fixture_root / PurePosixPath(request_path)
        _create_directories(
            fixture_root,
            PurePosixPath(request_target.parent.relative_to(fixture_root).as_posix()),
        )
        _write_new(request_target, request_payload, fixture_root, stage="WORKER")
        source_id, source_manifest, source_payload, source_path = source_records[index]
        source_publication = manifest_store.publish(source_manifest)
        if (
            source_publication.manifest_id != source_id
            or source_publication.path.relative_to(fixture_root).as_posix() != source_path
            or source_publication.content_sha256 != _sha256(source_payload)
            or source_publication.byte_count != len(source_payload)
            or request_id != request_records[index][0]
        ):
            _fail(
                "SYNTHETIC_FIXTURE_PUBLICATION_DRIFT",
                "A synthetic manifest publication drifted from its pre-write identity.",
                stage="WORKER",
            )
    for manifest, payload, expected_kind in (
        (quality, quality_payload, "quality"),
        (snapshot, snapshot_payload, "snapshots"),
    ):
        publication = manifest_store.publish(manifest)
        expected = manifest_member(expected_kind, publication.manifest_id, payload)
        if (
            publication.path.relative_to(fixture_root).as_posix() != expected["path"]
            or publication.content_sha256 != expected["sha256"]
            or publication.byte_count != expected["bytes"]
        ):
            _fail(
                "SYNTHETIC_FIXTURE_PUBLICATION_DRIFT",
                "A terminal synthetic manifest drifted from its pre-write identity.",
                stage="WORKER",
            )
    files, _directories, base = _capture_direct_tree(
        fixture_root / synthetic_prefix,
        fixture_root,
        monotonic_deadline=monotonic_deadline,
        max_members=MAX_ARCHIVE_MEMBERS,
        stage="WORKER",
    )
    observed_members = [
        {
            "path": member.relative_to(fixture_root).as_posix(),
            "bytes": len(payload),
            "sha256": _sha256(payload),
        }
        for member, payload in files
    ]
    _require_same_directory(fixture_root / synthetic_prefix, base, stage="WORKER")
    observed_capacity = _streaming_tree_inventory(
        fixture_root / synthetic_prefix,
        fixture_root,
        monotonic_deadline=monotonic_deadline,
        stage="WORKER",
    )
    if (
        observed_members != expected_members
        or observed_capacity["file_count"] != fixture_member_binding["file_count"]
        or observed_capacity["directory_count"] != fixture_member_binding["directory_count"]
        or observed_capacity["total_bytes"] != fixture_member_binding["total_bytes"]
    ):
        _fail(
            "SYNTHETIC_FIXTURE_MEMBER_SET_DRIFT",
            "The published synthetic fixture differs from its complete pre-write manifest.",
            stage="WORKER",
        )
    complete_files, _complete_directories, complete_base = _capture_direct_tree(
        fixture_root,
        fixture_root,
        monotonic_deadline=monotonic_deadline,
        max_members=MAX_ARCHIVE_MEMBERS,
        stage="WORKER",
    )
    observed_complete_members = [
        {
            "path": member.relative_to(fixture_root).as_posix(),
            "bytes": len(payload),
            "sha256": _sha256(payload),
        }
        for member, payload in complete_files
    ]
    _require_same_directory(fixture_root, complete_base, stage="WORKER")
    complete_binding = _synthetic_fixture_binding()["complete_fixture_manifest"]
    observed_complete_capacity = _streaming_tree_inventory(
        fixture_root,
        fixture_root,
        monotonic_deadline=monotonic_deadline,
        stage="WORKER",
    )
    if (
        not isinstance(complete_binding, dict)
        or observed_complete_members != complete_binding.get("members")
        or len(observed_complete_members) != SYNTHETIC_COMPLETE_FIXTURE_MEMBER_COUNT
        or observed_complete_capacity["file_count"] != complete_binding.get("file_count")
        or observed_complete_capacity["directory_count"] != complete_binding.get("directory_count")
        or observed_complete_capacity["total_bytes"] != complete_binding.get("total_bytes")
    ):
        _fail(
            "SYNTHETIC_COMPLETE_FIXTURE_DRIFT",
            "The complete control and raw fixture differs from its public pre-worker freeze.",
            stage="WORKER",
        )
    return snapshot_id, fixture_member_binding


class _Clock:
    def __init__(self, start: datetime) -> None:
        self.value = start

    def __call__(self) -> datetime:
        result = self.value
        self.value += timedelta(seconds=1)
        return result


def _compare_silver_builds(
    fixture_root: Path,
    accepted: object,
    reproduced: object,
    dependencies: Mapping[str, object],
) -> dict[str, object]:
    safe_read_bytes = dependencies["safe_read_bytes"]
    accepted_partition = safe_read_bytes(accepted.partition_path, fixture_root)
    reproduced_partition = safe_read_bytes(reproduced.partition_path, fixture_root)
    read_table = dependencies["read_observation_table"]
    accepted_rows = read_table(accepted_partition).to_pylist()
    reproduced_rows = read_table(reproduced_partition).to_pylist()
    accepted_digest = _stable_row_digest(accepted_rows)
    reproduced_digest = _stable_row_digest(reproduced_rows)
    load_manifest = dependencies["load_silver_snapshot_manifest"]
    accepted_manifest, accepted_manifest_sha = load_manifest(
        accepted.snapshot_manifest_path, fixture_root
    )
    reproduced_manifest, reproduced_manifest_sha = load_manifest(
        reproduced.snapshot_manifest_path, fixture_root
    )
    accepted_stable_manifest = _stable_manifest(
        accepted_manifest.model_dump(mode="json"), accepted_digest
    )
    reproduced_stable_manifest = _stable_manifest(
        reproduced_manifest.model_dump(mode="json"), reproduced_digest
    )

    quality_type = dependencies["QualityManifest"]
    run_type = dependencies["RunManifest"]
    accepted_quality_bytes = safe_read_bytes(
        accepted.directory / "manifests/quality.json", fixture_root
    )
    reproduced_quality_bytes = safe_read_bytes(
        reproduced.directory / "manifests/quality.json", fixture_root
    )
    accepted_run_bytes = safe_read_bytes(accepted.directory / "manifests/run.json", fixture_root)
    reproduced_run_bytes = safe_read_bytes(
        reproduced.directory / "manifests/run.json", fixture_root
    )
    accepted_quality = quality_type.model_validate_json(accepted_quality_bytes).model_dump(
        mode="json"
    )
    reproduced_quality = quality_type.model_validate_json(reproduced_quality_bytes).model_dump(
        mode="json"
    )
    accepted_run = run_type.model_validate_json(accepted_run_bytes).model_dump(mode="json")
    reproduced_run = run_type.model_validate_json(reproduced_run_bytes).model_dump(mode="json")
    checks = {
        "stable_rows_equal": accepted_digest == reproduced_digest,
        "stable_manifest_equal": accepted_stable_manifest == reproduced_stable_manifest,
        "coverage_equal": len(accepted_rows) == len(reproduced_rows) == SYNTHETIC_RECORD_COUNT,
        "quality_decisions_equal": (
            _stable_mapping(accepted_quality, QUALITY_VOLATILE_FIELDS)
            == _stable_mapping(reproduced_quality, QUALITY_VOLATILE_FIELDS)
        ),
        "run_decisions_equal": (
            _stable_mapping(accepted_run, RUN_VOLATILE_FIELDS)
            == _stable_mapping(reproduced_run, RUN_VOLATILE_FIELDS)
        ),
        "parent_raw_identity_equal": (
            accepted_manifest.parent_snapshot_id == reproduced_manifest.parent_snapshot_id
            and accepted_manifest.parent_snapshot_manifest_sha256
            == reproduced_manifest.parent_snapshot_manifest_sha256
        ),
    }
    if not all(checks.values()):
        _fail(
            "STABLE_EQUIVALENCE_FAILED", "Real silver stable equivalence failed.", stage="COMPARE"
        )
    stable_manifest_sha = _sha256(_canonical_json_bytes(accepted_stable_manifest))
    return {
        "result": "STABLE_EQUIVALENCE_CONFIRMED",
        **checks,
        "record_count": len(accepted_rows),
        "row_volatile_fields": list(ROW_VOLATILE_FIELDS),
        "manifest_volatile_fields": list(MANIFEST_VOLATILE_FIELDS),
        "partition_volatile_fields": list(PARTITION_VOLATILE_FIELDS),
        "quality_volatile_fields": list(QUALITY_VOLATILE_FIELDS),
        "run_volatile_fields": list(RUN_VOLATILE_FIELDS),
        "accepted_stable_row_sha256": accepted_digest,
        "reproduced_stable_row_sha256": reproduced_digest,
        "stable_manifest_sha256": stable_manifest_sha,
        "accepted_manifest_sha256": accepted_manifest_sha,
        "reproduced_manifest_sha256": reproduced_manifest_sha,
        "accepted_partition_sha256": _sha256(accepted_partition),
        "reproduced_partition_sha256": _sha256(reproduced_partition),
        "physical_partition_hashes_equal": _sha256(accepted_partition)
        == _sha256(reproduced_partition),
        "physical_hash_difference_reason": "truthful run_id, processing_time, and created_at differ",
    }


def _validate_reduced_worker_projection(value: object, *, stage: str) -> dict[str, object]:
    expected_keys = {
        "build_import_inventory",
        "complete_import_inventory",
        "full_wheel_role",
        "inventory_sha256",
        "member_count",
        "members",
        "network_capable_modules_excluded",
        "network_import_count",
        "remote_url_count",
        "status",
    }
    if not isinstance(value, dict) or set(value) != expected_keys:
        _fail(
            "REDUCED_WORKER_PROJECTION_INVALID",
            "The reduced-profile executable projection evidence has invalid fields.",
            stage=stage,
        )
    members = value.get("members")
    if (
        not isinstance(members, list)
        or value.get("member_count") != len(REDUCED_WORKER_MODULE_MEMBERS)
        or len(members) != len(REDUCED_WORKER_MODULE_MEMBERS)
    ):
        _fail(
            "REDUCED_WORKER_PROJECTION_INVALID",
            "The reduced-profile executable module count drifted.",
            stage=stage,
        )
    observed_paths: list[str] = []
    for member in members:
        if not isinstance(member, dict) or set(member) != {"bytes", "path", "sha256"}:
            _fail(
                "REDUCED_WORKER_PROJECTION_INVALID",
                "A reduced-profile executable module identity is invalid.",
                stage=stage,
            )
        path = member.get("path")
        byte_count = member.get("bytes")
        digest = member.get("sha256")
        if (
            not isinstance(path, str)
            or path not in REDUCED_WORKER_MODULE_MEMBERS
            or isinstance(byte_count, bool)
            or not isinstance(byte_count, int)
            or byte_count < 1
            or not isinstance(digest, str)
            or not SHA256_PATTERN.fullmatch(digest)
        ):
            _fail(
                "REDUCED_WORKER_PROJECTION_INVALID",
                "A reduced-profile executable module identity drifted.",
                stage=stage,
            )
        observed_paths.append(path)
    expected_paths = sorted(REDUCED_WORKER_MODULE_MEMBERS)
    if observed_paths != expected_paths:
        _fail(
            "REDUCED_WORKER_PROJECTION_INVALID",
            "The reduced-profile executable module allowlist is not exact and ordered.",
            stage=stage,
        )
    inventory_payload = _canonical_json_bytes(
        members,
        maximum=MAX_INVENTORY_PROJECTION_BYTES,
    )
    if value.get("inventory_sha256") != _sha256(inventory_payload):
        _fail(
            "REDUCED_WORKER_PROJECTION_INVALID",
            "The reduced-profile executable module inventory hash drifted.",
            stage=stage,
        )
    imports = value.get("complete_import_inventory")
    if not isinstance(imports, list) or len(imports) != len(expected_paths):
        _fail(
            "REDUCED_WORKER_IMPORT_INVENTORY_INVALID",
            "The reduced-profile complete import inventory is absent.",
            stage=stage,
        )
    import_paths: list[str] = []
    for item in imports:
        if not isinstance(item, dict) or set(item) != {"imports", "path"}:
            _fail(
                "REDUCED_WORKER_IMPORT_INVENTORY_INVALID",
                "A reduced-profile import-inventory item is invalid.",
                stage=stage,
            )
        path = item.get("path")
        imported = item.get("imports")
        if (
            not isinstance(path, str)
            or not isinstance(imported, list)
            or any(not isinstance(name, str) or not name for name in imported)
            or imported != sorted(set(imported))
        ):
            _fail(
                "REDUCED_WORKER_IMPORT_INVENTORY_INVALID",
                "A reduced-profile import-inventory item drifted.",
                stage=stage,
            )
        for imported_name in imported:
            normalized_import = imported_name.lstrip(".")
            if any(
                normalized_import == prefix or normalized_import.startswith(prefix + ".")
                for prefix in REDUCED_WORKER_NETWORK_IMPORT_PREFIXES
            ):
                _fail(
                    "REDUCED_WORKER_NETWORK_IMPORT_REJECTED",
                    "The reduced-profile executable projection imports a network-capable module.",
                    stage=stage,
                )
        import_paths.append(path)
    if import_paths != expected_paths:
        _fail(
            "REDUCED_WORKER_IMPORT_INVENTORY_INVALID",
            "The reduced-profile import inventory is not complete and ordered.",
            stage=stage,
        )
    if (
        value.get("status") != "EXACT_REDUCED_PROFILE_MODULE_ALLOWLIST"
        or value.get("network_import_count") != 0
        or value.get("remote_url_count") != 0
        or value.get("network_capable_modules_excluded")
        != list(REDUCED_WORKER_NETWORK_CAPABLE_MODULES_EXCLUDED)
        or value.get("full_wheel_role") != "NON_EXECUTABLE_PROVENANCE_ONLY"
    ):
        _fail(
            "REDUCED_WORKER_PROJECTION_INVALID",
            "The reduced-profile non-network projection contract drifted.",
            stage=stage,
        )
    build_inventory = value.get("build_import_inventory")
    if (
        not isinstance(build_inventory, dict)
        or set(build_inventory)
        != {
            "audit_import_event_count",
            "audit_import_name_count",
            "audit_import_names_sha256",
            "bootstrap_identity",
            "bytes",
            "cached_origin_total_bytes",
            "category_counts",
            "child_output_observed",
            "executed_code_member_count",
            "executed_code_total_bytes",
            "loaded_code_total_bytes",
            "loaded_member_count",
            "loaded_total_bytes",
            "native_load_member_count",
            "non_file_module_count",
            "path",
            "project_wheel",
            "retained_wheelhouse_output",
            "schema_version",
            "sha256",
            "source_tree_disposition",
            "status",
            "unresolved_audit_import_name_count",
        }
        or build_inventory.get("schema_version")
        != "mrie.phase3d_setuptools_build_import_inventory.v6"
        or build_inventory.get("status")
        != "BOUNDED_EVENT_LOADER_EXEC_LEDGER__NATIVE_TRANSITIVE_LOADS_TRUSTED"
        or not isinstance(build_inventory.get("path"), str)
        or isinstance(build_inventory.get("bytes"), bool)
        or not isinstance(build_inventory.get("bytes"), int)
        or not 0 < int(build_inventory["bytes"]) <= MAX_INVENTORY_PROJECTION_BYTES
        or not isinstance(build_inventory.get("sha256"), str)
        or not SHA256_PATTERN.fullmatch(str(build_inventory["sha256"]))
        or any(
            type(build_inventory.get(key)) is not int or int(build_inventory[key]) < 0
            for key in (
                "audit_import_event_count",
                "audit_import_name_count",
                "unresolved_audit_import_name_count",
            )
        )
        or int(build_inventory["audit_import_name_count"]) < 1
        or int(build_inventory["audit_import_event_count"])
        < int(build_inventory["audit_import_name_count"])
        or int(build_inventory["unresolved_audit_import_name_count"])
        > int(build_inventory["audit_import_name_count"])
        or not isinstance(build_inventory.get("audit_import_names_sha256"), str)
        or not SHA256_PATTERN.fullmatch(str(build_inventory["audit_import_names_sha256"]))
        or build_inventory.get("source_tree_disposition") != "REMOVED_AFTER_WHEEL_EXTRACTION"
        or not isinstance(build_inventory.get("child_output_observed"), dict)
        or set(build_inventory.get("child_output_observed", {}))
        != {"directory_count", "file_count", "total_bytes"}
        or any(
            type(build_inventory["child_output_observed"].get(key)) is not int
            for key in ("directory_count", "file_count", "total_bytes")
        )
        or not 2 <= int(build_inventory["child_output_observed"]["file_count"]) <= 64
        or not 0 <= int(build_inventory["child_output_observed"]["directory_count"]) <= 32
        or not int(build_inventory["bytes"])
        < int(build_inventory["child_output_observed"]["total_bytes"])
        <= 64 * 1024 * 1024
        or not isinstance(build_inventory.get("project_wheel"), dict)
        or set(build_inventory.get("project_wheel", {})) != {"bytes", "sha256"}
        or type(build_inventory["project_wheel"].get("bytes")) is not int
        or not 0 < int(build_inventory["project_wheel"]["bytes"]) <= 64 * 1024 * 1024
        or not isinstance(build_inventory["project_wheel"].get("sha256"), str)
        or not SHA256_PATTERN.fullmatch(str(build_inventory["project_wheel"]["sha256"]))
        or not isinstance(build_inventory.get("retained_wheelhouse_output"), dict)
        or set(build_inventory.get("retained_wheelhouse_output", {}))
        != {"directory_count", "file_count", "total_bytes"}
        or build_inventory["retained_wheelhouse_output"]
        != {
            "file_count": 2,
            "directory_count": 0,
            "total_bytes": int(build_inventory["bytes"])
            + int(build_inventory["project_wheel"]["bytes"]),
        }
        or int(build_inventory["child_output_observed"]["total_bytes"])
        < int(build_inventory["retained_wheelhouse_output"]["total_bytes"])
    ):
        _fail(
            "REDUCED_WORKER_BUILD_IMPORT_INVENTORY_INVALID",
            "The reduced-profile build import inventory drifted.",
            stage=stage,
        )
    return value


def _validate_reduced_source_projection(value: object, *, stage: str) -> dict[str, object]:
    expected_keys = {
        "executable_inventory",
        "full_archive_member_count",
        "full_archive_projection_sha256",
        "full_archive_role",
        "full_archive_total_bytes",
        "materialized_inventory_sha256",
        "materialized_member_count",
        "materialized_members",
        "status",
    }
    if not isinstance(value, dict) or set(value) != expected_keys:
        _fail(
            "REDUCED_SOURCE_PROJECTION_INVALID",
            "The reduced source projection schema is invalid.",
            stage=stage,
        )
    members = value.get("materialized_members")
    expected_paths = sorted(
        [f"src/{path}" for path in REDUCED_WORKER_MODULE_MEMBERS] + ["pyproject.toml"]
    )
    if (
        value.get("status") != "FULL_GIT_ARCHIVE_PROVENANCE_REDUCED_BUILD_PROJECTION"
        or value.get("full_archive_role") != "NON_EXECUTABLE_PROVENANCE_ONLY"
        or not isinstance(value.get("full_archive_member_count"), int)
        or int(value["full_archive_member_count"]) < len(expected_paths)
        or not isinstance(value.get("full_archive_total_bytes"), int)
        or int(value["full_archive_total_bytes"]) < 1
        or not isinstance(value.get("full_archive_projection_sha256"), str)
        or not SHA256_PATTERN.fullmatch(str(value["full_archive_projection_sha256"]))
        or not isinstance(members, list)
        or value.get("materialized_member_count") != len(expected_paths)
        or len(members) != len(expected_paths)
    ):
        _fail(
            "REDUCED_SOURCE_PROJECTION_INVALID",
            "The reduced source projection contract drifted.",
            stage=stage,
        )
    observed_paths: list[str] = []
    for item in members:
        if not isinstance(item, dict) or set(item) != {
            "bytes",
            "path",
            "sha256",
            "source_bytes",
            "source_sha256",
        }:
            _fail(
                "REDUCED_SOURCE_PROJECTION_INVALID",
                "A reduced source member identity is invalid.",
                stage=stage,
            )
        member_path = item.get("path")
        if (
            not isinstance(member_path, str)
            or member_path not in expected_paths
            or not isinstance(item.get("bytes"), int)
            or int(item["bytes"]) < 1
            or not isinstance(item.get("sha256"), str)
            or not SHA256_PATTERN.fullmatch(str(item["sha256"]))
        ):
            _fail(
                "REDUCED_SOURCE_PROJECTION_INVALID",
                "A reduced source member identity drifted.",
                stage=stage,
            )
        observed_paths.append(member_path)
    if observed_paths != expected_paths:
        _fail(
            "REDUCED_SOURCE_PROJECTION_INVALID",
            "The reduced source member allowlist is not exact and ordered.",
            stage=stage,
        )
    projection_payload = _canonical_json_bytes(
        members,
        maximum=MAX_INVENTORY_PROJECTION_BYTES,
    )
    executable_inventory = value.get("executable_inventory")
    if (
        value.get("materialized_inventory_sha256") != _sha256(projection_payload)
        or not isinstance(executable_inventory, dict)
        or executable_inventory.get("status") != "NO_PROVIDER_CLIENT_OR_REMOTE_URL"
        or executable_inventory.get("forbidden_identity_count") != 0
    ):
        _fail(
            "REDUCED_SOURCE_PROJECTION_INVALID",
            "The reduced source executable inventory drifted.",
            stage=stage,
        )
    return value


def _validate_worker_plan_stdlib(
    plan_path: Path,
    expected_sha256: str,
    *,
    expected_root: Path = EXPECTED_ROOT,
) -> dict[str, object]:
    """Validate the exact rehearsal worker plan before any production import."""
    if not SHA256_PATTERN.fullmatch(expected_sha256):
        _fail("WORKER_PLAN_HASH_INVALID", "The worker plan hash is invalid.", stage="WORKER_GATE")
    absolute = Path(os.path.abspath(plan_path))
    try:
        relative = absolute.relative_to(expected_root)
    except ValueError:
        _fail(
            "WORKER_PLAN_PATH_REJECTED",
            "The worker plan escaped the governed root.",
            stage="WORKER_GATE",
        )
    parts = relative.as_posix().split("/")
    rehearsal_prefix = REHEARSAL_BASE_RELATIVE_PATH.parts
    is_rehearsal_path = (
        tuple(parts[: len(rehearsal_prefix)]) == rehearsal_prefix
        and len(parts) == len(rehearsal_prefix) + 4
        and parts[-3:] == ["evidence", "artifacts", "worker-plan.json"]
        and parts[len(rehearsal_prefix)].startswith("rehearsal-")
    )
    is_live_path = (
        tuple(parts[: len(rehearsal_prefix)]) == rehearsal_prefix
        and len(parts) == len(rehearsal_prefix) + 4
        and parts[len(rehearsal_prefix)] == "authorized"
        and parts[-2:] == ["authority-evidence", "worker-plan.json"]
    )
    if is_live_path:
        _fail(
            "AUTHORIZED_REPRODUCTION_DORMANT",
            "Live reproduction has no readable or executable worker plan.",
            stage="AUTHORITY",
        )
    if not is_rehearsal_path:
        _fail(
            "WORKER_PLAN_PATH_REJECTED", "The worker plan path is not exact.", stage="WORKER_GATE"
        )

    payload = _read_direct_file(
        absolute,
        expected_root,
        maximum=MAX_WORKER_PLAN_BYTES,
        stage="WORKER_GATE",
    )
    if _sha256(payload) != expected_sha256:
        _fail("WORKER_PLAN_HASH_MISMATCH", "The worker plan hash drifted.", stage="WORKER_GATE")
    plan = _load_canonical_object(payload, maximum=MAX_WORKER_PLAN_BYTES, stage="WORKER_GATE")
    _require_no_protected_references(plan, stage="WORKER_GATE", root=expected_root)
    source_binding = _require_string(plan, "source_binding", stage="WORKER_GATE")
    common_keys = {
        "accepted_silver",
        "application_capacity",
        "application_capacity_committed_before_worker",
        "candidate_complete",
        "coordinator_sha256",
        "destination",
        "dependency_import_inventory",
        "evidence_reservation",
        "fixture_root",
        "launch_secret_sha256",
        "mode",
        "monotonic_deadline",
        "nonce",
        "parent_pid",
        "raw_snapshot_id",
        "reproduction_id",
        "root",
        "run_root",
        "scenario",
        "schema_version",
        "source_binding",
        "synthetic_fixture_binding",
        "worker_package_root",
        "worker_claim",
        "worker_claim_nonce",
        "worker_result",
        "worker_start",
    } | REDUCED_ASSURANCE_DISCLOSURE_KEYS
    governed_keys = common_keys | {
        "dependency_site",
        "installed_site_sha256",
        "project_wheel_sha256",
        "reduced_worker_projection",
        "source_projection",
        "source_projection_sha256",
    }
    expected_keys = common_keys if source_binding == "CURRENT_RUNTIME_TEST_ONLY" else governed_keys
    if set(plan) != expected_keys:
        _fail(
            "WORKER_PLAN_SCHEMA_INVALID",
            "The worker plan does not have the exact expected fields.",
            stage="WORKER_GATE",
        )

    _validate_reduced_assurance_disclosures(
        plan,
        process_tree_containment="UNPROVABLE",
        stage="WORKER_GATE",
    )
    if plan.get("application_capacity") != {
        "configured_budgets": dict(APPLICATION_CAPACITY_BUDGETS),
        "enforcement": "APPLICATION_PRE_OPERATION_CHECKS",
        "atomic_filesystem_capacity_enforcement": False,
    }:
        _fail(
            "APPLICATION_CAPACITY_BINDING_INVALID",
            "The worker-plan application capacity binding drifted.",
            stage="WORKER_GATE",
        )
    committed_capacity = plan.get("application_capacity_committed_before_worker")
    if not isinstance(committed_capacity, dict) or set(committed_capacity) != {
        "file_count",
        "directory_count",
        "total_bytes",
    }:
        _fail(
            "APPLICATION_CAPACITY_HANDOFF_INVALID",
            "The worker-plan capacity handoff is invalid.",
            stage="WORKER_GATE",
        )
    _require_application_capacity(stage="WORKER_GATE", **committed_capacity)

    evidence_reservation = plan.get("evidence_reservation")
    if not isinstance(evidence_reservation, dict) or set(evidence_reservation) != {
        "genesis",
        "maximum_detailed_evidence_finals",
        "reserved_wrapper_pending_finalizations",
        "maximum_governed_commands",
        "reservation_sha256",
        "reserved_object_count",
    }:
        _fail(
            "EVIDENCE_RESERVATION_BINDING_INVALID",
            "The worker-plan evidence reservation binding is invalid.",
            stage="WORKER_GATE",
        )
    genesis = evidence_reservation.get("genesis")
    if not isinstance(genesis, dict) or set(genesis) != {"bytes", "path", "sha256"}:
        _fail(
            "EVIDENCE_RESERVATION_BINDING_INVALID",
            "The worker-plan transaction-genesis reference is invalid.",
            stage="WORKER_GATE",
        )

    required_strings = (
        common_keys
        - {
            "application_capacity",
            "application_capacity_committed_before_worker",
            "evidence_reservation",
            "monotonic_deadline",
            "parent_pid",
            "synthetic_fixture_binding",
        }
        - REDUCED_ASSURANCE_DISCLOSURE_KEYS
    )
    for key in required_strings:
        _require_string(plan, key, stage="WORKER_GATE")
    reproduction_id = _require_string(plan, "reproduction_id", stage="WORKER_GATE")
    if not REPRODUCTION_ID_PATTERN.fullmatch(reproduction_id):
        _fail(
            "WORKER_PLAN_ID_INVALID", "The worker reproduction ID is invalid.", stage="WORKER_GATE"
        )
    nonce = _require_string(plan, "nonce", stage="WORKER_GATE")
    if not LOWER_HEX_256_PATTERN.fullmatch(nonce):
        _fail("WORKER_PLAN_NONCE_INVALID", "The worker nonce is invalid.", stage="WORKER_GATE")
    claim_nonce = _require_string(plan, "worker_claim_nonce", stage="WORKER_GATE")
    if not LOWER_HEX_256_PATTERN.fullmatch(claim_nonce):
        _fail(
            "WORKER_CLAIM_NONCE_INVALID",
            "The worker-claim nonce is invalid.",
            stage="WORKER_GATE",
        )
    launch_secret_sha256 = _require_string(plan, "launch_secret_sha256", stage="WORKER_GATE")
    if not SHA256_PATTERN.fullmatch(launch_secret_sha256):
        _fail(
            "WORKER_LAUNCH_SECRET_HASH_INVALID",
            "The launch-secret hash is invalid.",
            stage="WORKER_GATE",
        )
    parent_pid = plan.get("parent_pid")
    if isinstance(parent_pid, bool) or not isinstance(parent_pid, int) or parent_pid <= 0:
        _fail("WORKER_PARENT_PID_INVALID", "The worker parent PID is invalid.", stage="WORKER_GATE")
    monotonic_deadline = _require_plan_deadline(plan, stage="WORKER_GATE")
    _validate_synthetic_fixture_binding(
        plan.get("synthetic_fixture_binding"),
        stage="WORKER_GATE",
    )

    if (
        plan.get("schema_version") != WORKER_PLAN_SCHEMA_VERSION
        or plan.get("root") != str(expected_root)
        or plan.get("mode") != "REHEARSAL"
        or plan.get("scenario") not in REHEARSAL_SCENARIOS
    ):
        _fail(
            "WORKER_PLAN_BINDING_MISMATCH",
            "The worker plan root or lifecycle binding drifted.",
            stage="WORKER_GATE",
        )
    expected_relative = REHEARSAL_BASE_RELATIVE_PATH / f"rehearsal-{reproduction_id}"
    expected_reservations = _evidence_object_reservation_blueprint(
        PurePosixPath(expected_relative.as_posix())
    )
    expected_reservation_payload = _canonical_json_bytes(
        list(expected_reservations), maximum=MAX_INVENTORY_PROJECTION_BYTES
    )
    expected_genesis_relative = (
        expected_relative / "evidence/artifacts/transaction-000-genesis.json"
    )
    if (
        genesis.get("path") != expected_genesis_relative.as_posix()
        or isinstance(genesis.get("bytes"), bool)
        or not isinstance(genesis.get("bytes"), int)
        or not 0 < int(genesis["bytes"]) <= MAX_INVENTORY_PROJECTION_BYTES
        or not SHA256_PATTERN.fullmatch(str(genesis.get("sha256", "")))
        or evidence_reservation.get("reservation_sha256") != _sha256(expected_reservation_payload)
        or evidence_reservation.get("reserved_object_count") != len(expected_reservations)
        or evidence_reservation.get("maximum_governed_commands") != MAX_GOVERNED_COMMANDS
        or evidence_reservation.get("maximum_detailed_evidence_finals")
        != MAX_DETAILED_EVIDENCE_FINALS
        or evidence_reservation.get("reserved_wrapper_pending_finalizations")
        != MAX_RESERVED_WRAPPER_PENDING_FINALIZATIONS
    ):
        _fail(
            "EVIDENCE_RESERVATION_BINDING_INVALID",
            "The worker-plan evidence reservation values drifted.",
            stage="WORKER_GATE",
        )
    genesis_payload = _read_direct_file(
        expected_root / Path(*PurePosixPath(expected_genesis_relative.as_posix()).parts),
        expected_root,
        maximum=MAX_INVENTORY_PROJECTION_BYTES,
        stage="WORKER_GATE",
    )
    if len(genesis_payload) != genesis["bytes"] or _sha256(genesis_payload) != genesis["sha256"]:
        _fail(
            "EVIDENCE_TRANSACTION_GENESIS_DRIFT",
            "The worker-plan transaction-genesis reference drifted.",
            stage="WORKER_GATE",
        )
    genesis_record = _load_canonical_object(
        genesis_payload,
        maximum=MAX_INVENTORY_PROJECTION_BYTES,
        stage="WORKER_GATE",
    )
    expected_genesis_keys = {
        "activation",
        "admission_inventory",
        "detailed_evidence_capacity",
        "namespace_identities",
        "phase",
        "predecessor",
        "quarantine",
        "reproduction_id",
        "reservation_sha256",
        "reserved_objects",
        "rollback",
        "scenario",
        "schema_version",
        "sequence",
        "transaction_id",
        "wrapper_finalization_reservation",
    } | REDUCED_ASSURANCE_DISCLOSURE_KEYS
    if (
        set(genesis_record) != expected_genesis_keys
        or genesis_record.get("schema_version") != "mrie.phase3d_evidence_transaction.v1"
        or genesis_record.get("transaction_id") != f"trusted-synthetic:{reproduction_id}:1"
        or genesis_record.get("sequence") != 0
        or genesis_record.get("phase") != "GENESIS"
        or genesis_record.get("reproduction_id") != reproduction_id
        or genesis_record.get("scenario") != plan.get("scenario")
        or genesis_record.get("predecessor") is not None
        or genesis_record.get("reservation_sha256")
        != evidence_reservation.get("reservation_sha256")
        or genesis_record.get("reserved_objects") != list(expected_reservations)
        or genesis_record.get("detailed_evidence_capacity")
        != {
            "maximum_final_files": MAX_DETAILED_EVIDENCE_FINALS,
            "reserved_final_files": MAX_DETAILED_EVIDENCE_FINALS,
            "scope": "RULE80_CREATE_ONCE_ARTIFACT_FINALS_ONLY",
        }
        or genesis_record.get("wrapper_finalization_reservation")
        != {
            "reserved_pending_paths": MAX_RESERVED_WRAPPER_PENDING_FINALIZATIONS,
            "scope": "RUN_ROOT_WRAPPER_FINALIZATION_ONLY__NOT_DETAILED_ARTIFACT_CAP",
        }
        or genesis_record.get("activation") != "NOT_APPLICABLE_TRUSTED_SYNTHETIC_REHEARSAL"
        or genesis_record.get("rollback") != "NOT_ATTEMPTED_AT_GENESIS"
        or genesis_record.get("quarantine") != "RUN_ROOT_CREATE_ONCE_RETAINED_UNTIL_TERMINAL"
    ):
        _fail(
            "EVIDENCE_TRANSACTION_GENESIS_INVALID",
            "The exact worker transaction genesis drifted.",
            stage="WORKER_GATE",
        )
    _validate_reduced_assurance_disclosures(
        genesis_record,
        process_tree_containment="UNPROVABLE",
        stage="WORKER_GATE",
    )
    expected_plan_relative = expected_relative / "evidence/artifacts/worker-plan.json"
    if relative.as_posix() != expected_plan_relative.as_posix():
        _fail(
            "WORKER_PLAN_PATH_REJECTED",
            "The worker plan path does not match its bound reproduction ID.",
            stage="WORKER_GATE",
        )
    expected = {
        "run_root": expected_relative.as_posix(),
        "fixture_root": (expected_relative / "fixtures/project").as_posix(),
        "accepted_silver": (expected_relative / "fixtures/project/data/silver/accepted").as_posix(),
        "destination": (expected_relative / "fixtures/project/data/silver/reproduced").as_posix(),
        "worker_result": (expected_relative / "evidence/artifacts/worker-result.json").as_posix(),
        "dependency_import_inventory": (
            expected_relative / "evidence/artifacts/dependency-import-inventory.json"
        ).as_posix(),
        "candidate_complete": (
            expected_relative / "evidence/artifacts/candidate-complete.json"
        ).as_posix(),
        "worker_start": (expected_relative / "evidence/artifacts/worker-start.json").as_posix(),
        "worker_claim": (expected_relative / "evidence/artifacts/worker-claim.json").as_posix(),
        "raw_snapshot_id": "snapshot-c3b-synthetic-20260906",
        "worker_package_root": (expected_relative / "scratch-environment/worker-site").as_posix(),
    }
    for key, value in expected.items():
        if plan.get(key) != value:
            _fail(
                "WORKER_PLAN_BINDING_MISMATCH",
                f"Worker plan field {key} drifted.",
                stage="WORKER_GATE",
            )

    coordinator_identity = _require_string(plan, "coordinator_sha256", stage="WORKER_GATE")
    if source_binding == "CURRENT_RUNTIME_TEST_ONLY":
        if os.path.normcase(os.path.abspath(expected_root)) == os.path.normcase(
            os.path.abspath(EXPECTED_ROOT)
        ):
            _fail(
                "TEST_SOURCE_BINDING_REJECTED",
                "The governed root cannot use the unit-test source binding.",
                stage="WORKER_GATE",
            )
        if coordinator_identity != "TEST_ONLY_NOT_APPLICABLE":
            _fail(
                "WORKER_COORDINATOR_DRIFT",
                "The unit-test coordinator sentinel drifted.",
                stage="WORKER_GATE",
            )
    elif source_binding == "BOUND_OFFLINE_WHEEL":
        if not SHA256_PATTERN.fullmatch(coordinator_identity):
            _fail(
                "WORKER_COORDINATOR_DRIFT",
                "The coordinator identity is malformed.",
                stage="WORKER_GATE",
            )
        coordinator = _read_direct_file(
            expected_root / PYTHON_SCRIPT_RELATIVE_PATH,
            expected_root,
            maximum=2 * 1024 * 1024,
            stage="WORKER_GATE",
        )
        if coordinator_identity != _sha256(coordinator):
            _fail(
                "WORKER_COORDINATOR_DRIFT",
                "The bound coordinator bytes drifted.",
                stage="WORKER_GATE",
            )
        for key in (
            "source_projection_sha256",
            "project_wheel_sha256",
            "installed_site_sha256",
        ):
            if not SHA256_PATTERN.fullmatch(_require_string(plan, key, stage="WORKER_GATE")):
                _fail(
                    "WORKER_RUNTIME_HASH_INVALID",
                    f"Worker runtime field {key} is invalid.",
                    stage="WORKER_GATE",
                )
        reduced_projection = _validate_reduced_worker_projection(
            plan.get("reduced_worker_projection"),
            stage="WORKER_GATE",
        )
        build_inventory = reduced_projection.get("build_import_inventory")
        project_wheel = (
            build_inventory.get("project_wheel") if isinstance(build_inventory, dict) else None
        )
        if (
            not isinstance(project_wheel, dict)
            or project_wheel.get("sha256") != plan["project_wheel_sha256"]
        ):
            _fail(
                "WORKER_RUNTIME_HASH_INVALID",
                "The reduced build projection does not bind the exact project wheel.",
                stage="WORKER_GATE",
            )
        _validate_reduced_source_projection(
            plan.get("source_projection"),
            stage="WORKER_GATE",
        )
        if plan.get("dependency_site") != DEPENDENCY_SITE_RELATIVE_PATH.as_posix():
            _fail(
                "WORKER_DEPENDENCY_SITE_INVALID",
                "The worker dependency-site binding drifted.",
                stage="WORKER_GATE",
            )
        _validated_dependency_site(expected_root, stage="WORKER_GATE")
        package_path = expected_root / PurePosixPath(expected["worker_package_root"])
        if _tree_inventory(
            package_path,
            expected_root,
            monotonic_deadline=monotonic_deadline,
        )["sha256"] != plan.get("installed_site_sha256"):
            _fail(
                "WORKER_PACKAGE_SITE_DRIFT",
                "The installed scratch package drifted.",
                stage="WORKER_GATE",
            )
    else:
        _fail(
            "WORKER_SOURCE_BINDING_INVALID",
            "The worker source binding is invalid.",
            stage="WORKER_GATE",
        )
    return plan


def _consume_launch_secret_binding(
    *,
    expected_sha256: str,
    parent_pid: object,
    monotonic_deadline: object,
) -> bytearray:
    """Consume the one-use secret against a pre-plan parent claim."""
    encoded = os.environ.pop(LAUNCH_SECRET_ENVIRONMENT, None)
    if encoded is None:
        _fail(
            "WORKER_LAUNCH_SECRET_MISSING",
            "The one-use worker launch secret is absent.",
            stage="WORKER_GATE",
        )
    try:
        secret = bytearray(base64.b64decode(encoded.encode("ascii"), validate=True))
    except (UnicodeEncodeError, ValueError, binascii.Error):
        _fail(
            "WORKER_LAUNCH_SECRET_INVALID",
            "The one-use worker launch secret is malformed.",
            stage="WORKER_GATE",
        )
    if len(secret) != LAUNCH_SECRET_BYTES:
        for index in range(len(secret)):
            secret[index] = 0
        _fail(
            "WORKER_LAUNCH_SECRET_INVALID",
            "The one-use worker launch secret has an invalid size.",
            stage="WORKER_GATE",
        )
    if not SHA256_PATTERN.fullmatch(expected_sha256) or not hmac.compare_digest(
        _sha256(secret), expected_sha256
    ):
        for index in range(len(secret)):
            secret[index] = 0
        _fail(
            "WORKER_LAUNCH_SECRET_MISMATCH",
            "The one-use worker launch secret does not match its plan.",
            stage="WORKER_GATE",
        )
    if (
        isinstance(parent_pid, bool)
        or not isinstance(parent_pid, int)
        or os.getppid() != parent_pid
    ):
        for index in range(len(secret)):
            secret[index] = 0
        _fail(
            "WORKER_PARENT_PROCESS_MISMATCH",
            "The worker parent process does not match its parent-issued claim.",
            stage="WORKER_CLAIM",
        )
    try:
        _require_plan_deadline(
            {"monotonic_deadline": monotonic_deadline},
            stage="WORKER_CLAIM",
        )
    except BaseException:
        for index in range(len(secret)):
            secret[index] = 0
        raise
    return secret


def _consume_launch_secret(plan: Mapping[str, object]) -> bytearray:
    """Compatibility seam for in-process tests; governed workers use their claim."""
    return _consume_launch_secret_binding(
        expected_sha256=_require_string(plan, "launch_secret_sha256", stage="WORKER_GATE"),
        parent_pid=plan.get("parent_pid"),
        monotonic_deadline=plan.get("monotonic_deadline"),
    )


def _validate_worker_claim_stdlib(
    claim_path: Path,
    expected_claim_sha256: str,
    plan_path: Path,
    expected_plan_sha256: str,
    *,
    expected_root: Path = EXPECTED_ROOT,
) -> tuple[dict[str, object], bytearray]:
    """Authenticate the parent claim before reading one worker-plan byte."""
    if not SHA256_PATTERN.fullmatch(expected_claim_sha256):
        _fail(
            "WORKER_CLAIM_HASH_INVALID",
            "The parent-issued worker-claim hash is invalid.",
            stage="WORKER_CLAIM",
        )
    if not SHA256_PATTERN.fullmatch(expected_plan_sha256):
        _fail(
            "WORKER_PLAN_HASH_INVALID",
            "The worker-plan hash binding is invalid.",
            stage="WORKER_CLAIM",
        )
    claim_absolute = Path(os.path.abspath(claim_path))
    plan_absolute = Path(os.path.abspath(plan_path))
    try:
        claim_relative = claim_absolute.relative_to(expected_root)
        plan_relative = plan_absolute.relative_to(expected_root)
    except ValueError:
        _fail(
            "WORKER_CLAIM_PATH_REJECTED",
            "A private worker claim or plan path escaped the governed root.",
            stage="WORKER_CLAIM",
        )
    claim_parts = claim_relative.as_posix().split("/")
    rehearsal_prefix = REHEARSAL_BASE_RELATIVE_PATH.parts
    if not (
        tuple(claim_parts[: len(rehearsal_prefix)]) == rehearsal_prefix
        and len(claim_parts) == len(rehearsal_prefix) + 4
        and claim_parts[-3:] == ["evidence", "artifacts", "worker-claim.json"]
        and claim_parts[len(rehearsal_prefix)].startswith("rehearsal-")
        and plan_relative == claim_relative.with_name("worker-plan.json")
    ):
        _fail(
            "WORKER_CLAIM_PATH_REJECTED",
            "The parent-issued worker-claim path is not exact.",
            stage="WORKER_CLAIM",
        )

    payload = _read_direct_file(
        claim_absolute,
        expected_root,
        maximum=MAX_WORKER_CLAIM_BYTES,
        stage="WORKER_CLAIM",
    )
    if _sha256(payload) != expected_claim_sha256:
        _fail(
            "WORKER_CLAIM_HASH_MISMATCH",
            "The parent-issued worker claim drifted.",
            stage="WORKER_CLAIM",
        )
    claim = _load_canonical_object(
        payload,
        maximum=MAX_WORKER_CLAIM_BYTES,
        stage="WORKER_CLAIM",
    )
    expected_keys = {
        "application_capacity",
        "argument_contract",
        "claim_hmac_sha256",
        "claim_nonce",
        "environment_sha256",
        "evidence_reservations",
        "handle_contract",
        "job_contract",
        "launch_secret_sha256",
        "mode",
        "monotonic_deadline",
        "ordinal",
        "parent_pid",
        "path_bindings",
        "plan_path",
        "plan_sha256",
        "protected_reference_admission",
        "reproduction_id",
        "runtime_bindings",
        "runtime_identity_sha256",
        "scenario",
        "schema_version",
        "synthetic_fixture_binding",
        "transaction_id",
        "worker_executable",
        "worker_executable_sha256",
        "worker_script",
        "worker_script_sha256",
        "working_directory",
    } | REDUCED_ASSURANCE_DISCLOSURE_KEYS
    if set(claim) != expected_keys:
        _fail(
            "WORKER_CLAIM_SCHEMA_INVALID",
            "The parent-issued worker claim does not have the exact fields.",
            stage="WORKER_CLAIM",
        )
    _validate_reduced_assurance_disclosures(
        claim,
        process_tree_containment="UNPROVABLE",
        stage="WORKER_CLAIM",
    )
    _validate_synthetic_fixture_binding(
        claim.get("synthetic_fixture_binding"),
        stage="WORKER_CLAIM",
    )
    _require_no_protected_references(claim, stage="WORKER_CLAIM", root=expected_root)
    reproduction_id = _require_string(claim, "reproduction_id", stage="WORKER_CLAIM")
    if not REPRODUCTION_ID_PATTERN.fullmatch(reproduction_id):
        _fail(
            "WORKER_CLAIM_ID_INVALID",
            "The parent-issued worker-claim reproduction ID is invalid.",
            stage="WORKER_CLAIM",
        )
    expected_run = REHEARSAL_BASE_RELATIVE_PATH / f"rehearsal-{reproduction_id}"
    if (
        claim.get("schema_version") != WORKER_CLAIM_SCHEMA_VERSION
        or claim.get("mode") != "REHEARSAL"
        or claim.get("scenario") not in REHEARSAL_SCENARIOS
        or claim.get("ordinal") != 1
        or claim.get("transaction_id") != f"trusted-synthetic:{reproduction_id}:1"
        or claim.get("plan_path") != plan_relative.as_posix()
        or claim.get("plan_sha256") != expected_plan_sha256
        or claim.get("working_directory") != str(expected_root)
        or claim_relative != expected_run / "evidence/artifacts/worker-claim.json"
    ):
        _fail(
            "WORKER_CLAIM_BINDING_MISMATCH",
            "The parent-issued worker claim is not bound to this exact private worker.",
            stage="WORKER_CLAIM",
        )
    claim_nonce = _require_string(claim, "claim_nonce", stage="WORKER_CLAIM")
    if not LOWER_HEX_256_PATTERN.fullmatch(claim_nonce):
        _fail(
            "WORKER_CLAIM_NONCE_INVALID",
            "The parent-issued worker-claim nonce is invalid.",
            stage="WORKER_CLAIM",
        )
    if claim.get("application_capacity") != {
        "configured_budgets": dict(APPLICATION_CAPACITY_BUDGETS),
        "enforcement": "APPLICATION_PRE_OPERATION_CHECKS",
        "atomic_filesystem_capacity_enforcement": False,
    }:
        _fail(
            "APPLICATION_CAPACITY_BINDING_INVALID",
            "The worker-claim application capacity binding drifted.",
            stage="WORKER_CLAIM",
        )
    expected_argument_contract = {
        "entry": "COORDINATOR_PRIVATE_WORKER",
        "option_order": [
            "--worker-claim",
            "--worker-claim-sha256",
            "--worker-plan",
            "--worker-plan-sha256",
        ],
        "worker_claim_path": claim_relative.as_posix(),
        "worker_claim_sha256_binding": "EXACT_LAUNCH_ARGUMENT",
        "worker_plan_path": plan_relative.as_posix(),
        "worker_plan_sha256": expected_plan_sha256,
    }
    expected_path_bindings = {
        "authorized_root": str(expected_root),
        "run_root": expected_run.as_posix(),
        "fixture_root": (expected_run / "fixtures/project").as_posix(),
        "scratch_root": (expected_run / "scratch-environment").as_posix(),
        "destination": (expected_run / "fixtures/project/data/silver/reproduced").as_posix(),
        "worker_plan": plan_relative.as_posix(),
        "worker_claim": claim_relative.as_posix(),
        "worker_start": (expected_run / "evidence/artifacts/worker-start.json").as_posix(),
        "worker_result": (expected_run / "evidence/artifacts/worker-result.json").as_posix(),
        "dependency_import_inventory": (
            expected_run / "evidence/artifacts/dependency-import-inventory.json"
        ).as_posix(),
        "candidate_complete": (
            expected_run / "evidence/artifacts/candidate-complete.json"
        ).as_posix(),
        "terminal": (expected_run / "terminal.json").as_posix(),
        "worker_executable": claim.get("worker_executable"),
        "worker_script": claim.get("worker_script"),
    }
    claim_evidence_reservations = claim.get("evidence_reservations")
    if not isinstance(claim_evidence_reservations, dict) or set(claim_evidence_reservations) != {
        "candidate_complete",
        "dependency_import_inventory",
        "registry",
        "terminal",
        "worker_claim",
        "worker_plan",
        "worker_result",
        "worker_start",
    }:
        _fail(
            "WORKER_CLAIM_BINDING_MISMATCH",
            "The worker claim evidence-reservation binding is invalid.",
            stage="WORKER_CLAIM",
        )
    reservation_registry = claim_evidence_reservations.get("registry")
    reservation_genesis = (
        reservation_registry.get("genesis") if isinstance(reservation_registry, dict) else None
    )
    expected_reserved_objects = _evidence_object_reservation_blueprint(
        PurePosixPath(expected_run.as_posix())
    )
    if (
        not isinstance(reservation_registry, dict)
        or set(reservation_registry)
        != {
            "genesis",
            "maximum_detailed_evidence_finals",
            "maximum_governed_commands",
            "reservation_sha256",
            "reserved_object_count",
            "reserved_wrapper_pending_finalizations",
        }
        or not isinstance(reservation_genesis, dict)
        or set(reservation_genesis) != {"bytes", "path", "sha256"}
        or type(reservation_genesis.get("bytes")) is not int
        or not 0 < reservation_genesis["bytes"] <= MAX_INVENTORY_PROJECTION_BYTES
        or reservation_genesis.get("path")
        != (expected_run / "evidence/artifacts/transaction-000-genesis.json").as_posix()
        or not SHA256_PATTERN.fullmatch(str(reservation_genesis.get("sha256", "")))
        or reservation_registry.get("reservation_sha256")
        != _sha256(
            _canonical_json_bytes(
                list(expected_reserved_objects),
                maximum=MAX_INVENTORY_PROJECTION_BYTES,
            )
        )
        or reservation_registry.get("reserved_object_count") != len(expected_reserved_objects)
        or reservation_registry.get("maximum_governed_commands") != MAX_GOVERNED_COMMANDS
        or reservation_registry.get("maximum_detailed_evidence_finals")
        != MAX_DETAILED_EVIDENCE_FINALS
        or reservation_registry.get("reserved_wrapper_pending_finalizations")
        != MAX_RESERVED_WRAPPER_PENDING_FINALIZATIONS
    ):
        _fail(
            "WORKER_CLAIM_BINDING_MISMATCH",
            "The worker claim evidence-reservation registry drifted.",
            stage="WORKER_CLAIM",
        )
    expected_evidence_reservations = {
        "worker_claim": claim_relative.as_posix(),
        "worker_plan": plan_relative.as_posix(),
        "worker_start": expected_path_bindings["worker_start"],
        "worker_result": expected_path_bindings["worker_result"],
        "dependency_import_inventory": expected_path_bindings["dependency_import_inventory"],
        "candidate_complete": expected_path_bindings["candidate_complete"],
        "terminal": expected_path_bindings["terminal"],
        "registry": reservation_registry,
    }
    if (
        claim.get("argument_contract") != expected_argument_contract
        or claim.get("job_contract") != _worker_job_contract(claim_nonce=claim_nonce)
        or claim.get("handle_contract") != _worker_handle_contract()
        or claim.get("path_bindings") != expected_path_bindings
        or claim.get("evidence_reservations") != expected_evidence_reservations
        or claim.get("protected_reference_admission")
        != "DECLARED_PATHS_ARGUMENTS_ENVIRONMENT_HANDLES_AND_PLAN_REJECTED_BEFORE_PROCESS_CREATE"
    ):
        _fail(
            "WORKER_CLAIM_BINDING_MISMATCH",
            "The worker claim command, Job, handle, path, or evidence binding drifted.",
            stage="WORKER_CLAIM",
        )
    worker_script = Path(_require_string(claim, "worker_script", stage="WORKER_CLAIM"))
    worker_executable = Path(_require_string(claim, "worker_executable", stage="WORKER_CLAIM"))
    runtime_claim = claim.get("runtime_bindings")
    if not isinstance(runtime_claim, dict):
        _fail(
            "WORKER_CLAIM_RUNTIME_MISMATCH",
            "The worker runtime binding is invalid.",
            stage="WORKER_CLAIM",
        )
    test_only = runtime_claim.get("source_binding") == "CURRENT_RUNTIME_TEST_ONLY"
    if test_only:
        expected_test_executable = (
            expected_root / expected_run / "scratch-environment" / "test-runtime" / "python.exe"
        )
        if (
            os.path.normcase(os.path.abspath(expected_root))
            == os.path.normcase(os.path.abspath(EXPECTED_ROOT))
            or Path(os.path.abspath(worker_script))
            != Path(os.path.abspath(expected_root / PYTHON_SCRIPT_RELATIVE_PATH))
            or Path(os.path.abspath(worker_executable))
            != Path(os.path.abspath(expected_test_executable))
            or claim.get("runtime_identity_sha256") != "TEST_ONLY_NOT_APPLICABLE"
            or claim.get("worker_executable_sha256") != "TEST_ONLY_NOT_APPLICABLE"
            or claim.get("worker_script_sha256") != "TEST_ONLY_NOT_APPLICABLE"
        ):
            _fail(
                "TEST_SOURCE_BINDING_REJECTED",
                "The worker claim test-only runtime binding is not confined to a disposable root.",
                stage="WORKER_CLAIM",
            )
    else:
        if (
            runtime_claim.get("source_binding") != "BOUND_OFFLINE_WHEEL"
            or worker_script != expected_root / PYTHON_SCRIPT_RELATIVE_PATH
            or Path(os.path.abspath(worker_executable)) != Path(os.path.abspath(sys.executable))
            or claim.get("runtime_identity_sha256") != PYTHON_RUNTIME_IDENTITY_SHA256
        ):
            _fail(
                "WORKER_CLAIM_RUNTIME_MISMATCH",
                "The worker executable, script, or runtime identity drifted.",
                stage="WORKER_CLAIM",
            )
        for key in ("worker_executable_sha256", "worker_script_sha256"):
            value = claim.get(key)
            if not isinstance(value, str) or not SHA256_PATTERN.fullmatch(value):
                _fail(
                    "WORKER_CLAIM_RUNTIME_MISMATCH",
                    "A worker executable or script identity is invalid.",
                    stage="WORKER_CLAIM",
                )
        if _sha256(
            _read_direct_file(
                worker_executable,
                expected_root,
                maximum=64 * 1024 * 1024,
                stage="WORKER_CLAIM",
            )
        ) != claim.get("worker_executable_sha256") or _sha256(
            _read_direct_file(
                worker_script,
                expected_root,
                maximum=2 * 1024 * 1024,
                stage="WORKER_CLAIM",
            )
        ) != claim.get("worker_script_sha256"):
            _fail(
                "WORKER_CLAIM_RUNTIME_MISMATCH",
                "The claimed worker executable or script bytes drifted.",
                stage="WORKER_CLAIM",
            )
    expected_launch_secret = _require_string(
        claim,
        "launch_secret_sha256",
        stage="WORKER_CLAIM",
    )
    environment_sha256 = _environment_sha256(dict(os.environ))
    launch_secret = _consume_launch_secret_binding(
        expected_sha256=expected_launch_secret,
        parent_pid=claim.get("parent_pid"),
        monotonic_deadline=claim.get("monotonic_deadline"),
    )
    if environment_sha256 != claim.get("environment_sha256"):
        _fail(
            "WORKER_ENVIRONMENT_DRIFT",
            "The private worker environment drifted from its parent-issued claim.",
            stage="WORKER_CLAIM",
        )
    supplied_hmac = claim.get("claim_hmac_sha256")
    unsigned = dict(claim)
    unsigned.pop("claim_hmac_sha256", None)
    expected_hmac = (
        hmac.new(
            launch_secret,
            _canonical_json_bytes(unsigned, maximum=MAX_WORKER_CLAIM_BYTES),
            hashlib.sha256,
        )
        .hexdigest()
        .upper()
    )
    if (
        not isinstance(supplied_hmac, str)
        or not SHA256_PATTERN.fullmatch(supplied_hmac)
        or not hmac.compare_digest(supplied_hmac, expected_hmac)
    ):
        _fail(
            "WORKER_CLAIM_AUTHENTICATION_FAILED",
            "The parent-issued worker claim is not authentic.",
            stage="WORKER_CLAIM",
        )
    return claim, launch_secret


def _require_claimed_worker_native_context(claim: Mapping[str, object]) -> None:
    """Confirm the authenticated worker was created by its claimed parent in a Job."""
    if os.name != "nt":
        _fail(
            "WORKER_NATIVE_CONTEXT_REQUIRED",
            "The private worker requires the exact Windows native process context.",
            stage="WORKER_CLAIM",
        )
    parent_pid = claim.get("parent_pid")
    if (
        isinstance(parent_pid, bool)
        or not isinstance(parent_pid, int)
        or parent_pid <= 0
        or os.getppid() != parent_pid
    ):
        _fail(
            "WORKER_PARENT_PROCESS_MISMATCH",
            "The private worker was not created by its authenticated parent process.",
            stage="WORKER_CLAIM",
        )

    import ctypes
    from ctypes import wintypes

    class IoCounters(ctypes.Structure):
        _fields_ = [
            (name, ctypes.c_ulonglong)
            for name in (
                "ReadOperationCount",
                "WriteOperationCount",
                "OtherOperationCount",
                "ReadTransferCount",
                "WriteTransferCount",
                "OtherTransferCount",
            )
        ]

    class BasicLimits(ctypes.Structure):
        _fields_ = [
            ("PerProcessUserTimeLimit", ctypes.c_longlong),
            ("PerJobUserTimeLimit", ctypes.c_longlong),
            ("LimitFlags", wintypes.DWORD),
            ("MinimumWorkingSetSize", ctypes.c_size_t),
            ("MaximumWorkingSetSize", ctypes.c_size_t),
            ("ActiveProcessLimit", wintypes.DWORD),
            ("Affinity", ctypes.c_size_t),
            ("PriorityClass", wintypes.DWORD),
            ("SchedulingClass", wintypes.DWORD),
        ]

    class ExtendedLimits(ctypes.Structure):
        _fields_ = [
            ("BasicLimitInformation", BasicLimits),
            ("IoInfo", IoCounters),
            ("ProcessMemoryLimit", ctypes.c_size_t),
            ("JobMemoryLimit", ctypes.c_size_t),
            ("PeakProcessMemoryUsed", ctypes.c_size_t),
            ("PeakJobMemoryUsed", ctypes.c_size_t),
        ]

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GetCurrentProcess.argtypes = []
    kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    kernel32.OpenJobObjectW.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR]
    kernel32.OpenJobObjectW.restype = wintypes.HANDLE
    kernel32.IsProcessInJob.argtypes = [
        wintypes.HANDLE,
        wintypes.HANDLE,
        ctypes.POINTER(wintypes.BOOL),
    ]
    kernel32.IsProcessInJob.restype = wintypes.BOOL
    kernel32.QueryInformationJobObject.argtypes = [
        wintypes.HANDLE,
        ctypes.c_int,
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.c_void_p,
    ]
    kernel32.QueryInformationJobObject.restype = wintypes.BOOL
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL

    claim_nonce = _require_string(claim, "claim_nonce", stage="WORKER_CLAIM")
    job_contract = claim.get("job_contract")
    expected_contract = _worker_job_contract(claim_nonce=claim_nonce)
    if job_contract != expected_contract:
        _fail(
            "WORKER_JOB_CONTRACT_MISMATCH",
            "The private worker Job Object contract drifted.",
            stage="WORKER_CLAIM",
        )
    job_name = _require_string(expected_contract, "name", stage="WORKER_CLAIM")
    job = wintypes.HANDLE(kernel32.OpenJobObjectW(0x0004, False, job_name))
    if not job.value:
        _fail(
            "WORKER_JOB_OPEN_FAILED",
            "The private worker could not open its exact Job Object for query.",
            stage="WORKER_CLAIM",
        )
    job_closed = False
    try:
        in_job = wintypes.BOOL()
        limits = ExtendedLimits()
        required_job_flags = 0x00002000 | 0x00000008
        if (
            not kernel32.IsProcessInJob(
                kernel32.GetCurrentProcess(),
                job,
                ctypes.byref(in_job),
            )
            or not bool(in_job.value)
            or not kernel32.QueryInformationJobObject(
                job,
                9,
                ctypes.byref(limits),
                ctypes.sizeof(limits),
                None,
            )
            or limits.BasicLimitInformation.LimitFlags != required_job_flags
            or limits.BasicLimitInformation.ActiveProcessLimit != MAX_ACTIVE_PROCESSES
        ):
            _fail(
                "WORKER_JOB_MEMBERSHIP_UNCONFIRMED",
                "The private worker Job membership or exact limits are unconfirmed.",
                stage="WORKER_CLAIM",
            )
    finally:
        with _defer_sigint_during_native_transition():
            job_closed = bool(kernel32.CloseHandle(job))
    if not job_closed:
        _fail(
            "WORKER_JOB_HANDLE_RELEASE_FAILED",
            "The private worker could not release its query-only Job Object handle.",
            stage="WORKER_CLAIM",
            cleanup_safe=False,
        )


def _validate_plan_claim_binding(
    plan: Mapping[str, object],
    claim: Mapping[str, object],
    plan_sha256: str,
    *,
    stage: str,
) -> None:
    """Bind the validated plan to the already consumed parent claim."""
    _validate_reduced_assurance_disclosures(
        plan,
        process_tree_containment="UNPROVABLE",
        stage=stage,
    )
    path_bindings = claim.get("path_bindings")
    runtime_bindings = claim.get("runtime_bindings")
    evidence_reservations = claim.get("evidence_reservations")
    if (
        not isinstance(path_bindings, dict)
        or not isinstance(runtime_bindings, dict)
        or not isinstance(evidence_reservations, dict)
    ):
        _fail(
            "WORKER_PLAN_CLAIM_MISMATCH",
            "The worker claim path or runtime binding is invalid.",
            stage=stage,
        )
    expected_runtime_bindings: dict[str, object] = {"source_binding": plan.get("source_binding")}
    if plan.get("source_binding") == "BOUND_OFFLINE_WHEEL":
        for key in (
            "dependency_site",
            "installed_site_sha256",
            "project_wheel_sha256",
            "reduced_worker_projection",
            "source_projection",
            "source_projection_sha256",
        ):
            expected_runtime_bindings[key] = plan.get(key)
    if (
        claim.get("plan_sha256") != plan_sha256
        or claim.get("claim_nonce") != plan.get("worker_claim_nonce")
        or claim.get("mode") != plan.get("mode")
        or claim.get("scenario") != plan.get("scenario")
        or claim.get("reproduction_id") != plan.get("reproduction_id")
        or claim.get("launch_secret_sha256") != plan.get("launch_secret_sha256")
        or claim.get("monotonic_deadline") != plan.get("monotonic_deadline")
        or claim.get("parent_pid") != plan.get("parent_pid")
        or path_bindings.get("worker_claim") != plan.get("worker_claim")
        or path_bindings.get("worker_plan") != claim.get("plan_path")
        or runtime_bindings != expected_runtime_bindings
        or claim.get("application_capacity") != plan.get("application_capacity")
        or evidence_reservations.get("registry") != plan.get("evidence_reservation")
        or claim.get("synthetic_fixture_binding") != plan.get("synthetic_fixture_binding")
    ):
        _fail(
            "WORKER_PLAN_CLAIM_MISMATCH",
            "The worker plan drifted from its parent-issued claim.",
            stage=stage,
        )


def _sign_worker_result(
    result: Mapping[str, object],
    launch_secret: bytes | bytearray,
) -> dict[str, object]:
    if len(launch_secret) != LAUNCH_SECRET_BYTES or "result_hmac_sha256" in result:
        _fail(
            "WORKER_RESULT_AUTHENTICATION_FAILED",
            "The worker result could not be authenticated.",
            stage="WORKER_RESULT",
        )
    signed = dict(result)
    unsigned = _canonical_json_bytes(signed, maximum=MAX_WORKER_RESULT_BYTES)
    signed["result_hmac_sha256"] = (
        hmac.new(
            launch_secret,
            unsigned,
            hashlib.sha256,
        )
        .hexdigest()
        .upper()
    )
    _canonical_json_bytes(signed, maximum=MAX_WORKER_RESULT_BYTES)
    return signed


def _verify_worker_result_authentication(
    result: Mapping[str, object],
    launch_secret: bytes | bytearray,
) -> None:
    supplied = result.get("result_hmac_sha256")
    unsigned = dict(result)
    unsigned.pop("result_hmac_sha256", None)
    if (
        len(launch_secret) != LAUNCH_SECRET_BYTES
        or not isinstance(supplied, str)
        or not SHA256_PATTERN.fullmatch(supplied)
    ):
        _fail(
            "WORKER_RESULT_AUTHENTICATION_FAILED",
            "The worker result authentication is absent or malformed.",
            stage="WORKER_RESULT",
        )
    expected = (
        hmac.new(
            launch_secret,
            _canonical_json_bytes(unsigned, maximum=MAX_WORKER_RESULT_BYTES),
            hashlib.sha256,
        )
        .hexdigest()
        .upper()
    )
    if not hmac.compare_digest(supplied, expected):
        _fail(
            "WORKER_RESULT_AUTHENTICATION_FAILED",
            "The worker result authentication did not match.",
            stage="WORKER_RESULT",
        )


def _validate_inventory_shape(value: object, *, stage: str) -> dict[str, object]:
    if not isinstance(value, dict) or set(value) != {"file_count", "total_bytes", "sha256"}:
        _fail("WORKER_RESULT_INVALID", "A worker inventory is invalid.", stage=stage)
    for key in ("file_count", "total_bytes"):
        item = value.get(key)
        if isinstance(item, bool) or not isinstance(item, int) or item < 0:
            _fail("WORKER_RESULT_INVALID", "A worker inventory count is invalid.", stage=stage)
    digest = value.get("sha256")
    if not isinstance(digest, str) or not SHA256_PATTERN.fullmatch(digest):
        _fail("WORKER_RESULT_INVALID", "A worker inventory hash is invalid.", stage=stage)
    return value


def _validate_capacity_inventory_shape(value: object, *, stage: str) -> dict[str, object]:
    expected_keys = {"directory_count", "entry_count", "file_count", "sha256", "total_bytes"}
    if not isinstance(value, dict) or set(value) != expected_keys:
        _fail("WORKER_RESULT_INVALID", "A capacity inventory is invalid.", stage=stage)
    for key in ("directory_count", "entry_count", "file_count", "total_bytes"):
        item = value.get(key)
        if isinstance(item, bool) or not isinstance(item, int) or item < 0:
            _fail("WORKER_RESULT_INVALID", "A capacity inventory count is invalid.", stage=stage)
    digest = value.get("sha256")
    if not isinstance(digest, str) or not SHA256_PATTERN.fullmatch(digest):
        _fail("WORKER_RESULT_INVALID", "A capacity inventory hash is invalid.", stage=stage)
    _require_application_capacity(
        file_count=int(value["file_count"]),
        directory_count=int(value["directory_count"]),
        total_bytes=int(value["total_bytes"]),
        stage=stage,
    )
    return value


def _validate_worker_result_schema(
    result: Mapping[str, object],
    plan: Mapping[str, object],
    plan_sha256: str,
    *,
    worker_claim_sha256: str,
) -> None:
    common = {
        "plan_nonce",
        "plan_sha256",
        "result_hmac_sha256",
        "schema_version",
        "status",
        "worker_claim_sha256",
        "application_capacity",
    } | REDUCED_ASSURANCE_DISCLOSURE_KEYS
    status = result.get("status")
    if status == SYNTHETIC_WORKER_VERIFIED_STATUS:
        expected_keys = common | {
            "candidate_marker_sha256",
            "candidate_output_capacity",
            "candidate_output_inventory",
            "candidate_snapshot_id",
            "candidate_verified",
            "dependency_import_projection",
            "offline_runtime_guard",
            "raw_snapshot_id",
            "record_count",
            "reference_inventory_unchanged",
            "stable_equivalence",
            "synthetic_fixture_binding",
            "synthetic_fixture_member_manifest",
        }
    elif status == "FAIL_CLOSED":
        expected_keys = common | {"reason", "reason_code", "terminal_stage"}
    else:
        _fail(
            "WORKER_RESULT_INVALID", "The worker result status is invalid.", stage="WORKER_RESULT"
        )
    if set(result) != expected_keys:
        _fail(
            "WORKER_RESULT_INVALID",
            "The worker result does not have the exact expected fields.",
            stage="WORKER_RESULT",
        )
    _validate_reduced_assurance_disclosures(
        result,
        process_tree_containment="UNPROVABLE",
        stage="WORKER_RESULT",
    )
    if (
        result.get("schema_version") != WORKER_RESULT_SCHEMA_VERSION
        or result.get("plan_nonce") != plan.get("nonce")
        or result.get("plan_sha256") != plan_sha256
        or result.get("worker_claim_sha256") != worker_claim_sha256
    ):
        _fail(
            "WORKER_RESULT_BINDING_MISMATCH",
            "The worker result is not bound to its exact plan.",
            stage="WORKER_RESULT",
        )
    if status == "FAIL_CLOSED":
        if not all(
            isinstance(result.get(key), str) and bool(result.get(key))
            for key in ("reason", "reason_code", "terminal_stage")
        ):
            _fail(
                "WORKER_RESULT_INVALID",
                "The failed worker result is invalid.",
                stage="WORKER_RESULT",
            )
        if result.get("application_capacity") != plan.get("application_capacity"):
            _fail(
                "APPLICATION_CAPACITY_BINDING_INVALID",
                "The failed worker result lost its application capacity binding.",
                stage="WORKER_RESULT",
            )
        return

    if (
        result.get("candidate_verified") is not True
        or result.get("reference_inventory_unchanged") is not True
        or result.get("raw_snapshot_id") != plan.get("raw_snapshot_id")
        or type(result.get("record_count")) is not int
        or result.get("record_count") != SYNTHETIC_RECORD_COUNT
    ):
        _fail(
            "WORKER_RESULT_INVALID", "The passing worker result is invalid.", stage="WORKER_RESULT"
        )
    _validate_synthetic_fixture_binding(
        result.get("synthetic_fixture_binding"),
        stage="WORKER_RESULT",
    )
    if result.get("synthetic_fixture_binding") != plan.get("synthetic_fixture_binding"):
        _fail(
            "WORKER_RESULT_BINDING_MISMATCH",
            "The worker result lost its exact synthetic fixture binding.",
            stage="WORKER_RESULT",
        )
    _validate_synthetic_fixture_member_manifest(
        result.get("synthetic_fixture_member_manifest"),
        stage="WORKER_RESULT",
    )
    for key in ("candidate_marker_sha256",):
        value = result.get(key)
        if not isinstance(value, str) or not SHA256_PATTERN.fullmatch(value):
            _fail(
                "WORKER_RESULT_INVALID",
                "A passing worker result hash is invalid.",
                stage="WORKER_RESULT",
            )
    snapshot_id = result.get("candidate_snapshot_id")
    if not isinstance(snapshot_id, str) or not SNAPSHOT_ID_PATTERN.fullmatch(snapshot_id):
        _fail(
            "WORKER_RESULT_INVALID",
            "The candidate snapshot identity is invalid.",
            stage="WORKER_RESULT",
        )
    inventory = _validate_inventory_shape(
        result.get("candidate_output_inventory"),
        stage="WORKER_RESULT",
    )
    if inventory["file_count"] == 0 or inventory["total_bytes"] == 0:
        _fail("WORKER_RESULT_INVALID", "The candidate output is empty.", stage="WORKER_RESULT")
    capacity_inventory = _validate_capacity_inventory_shape(
        result.get("candidate_output_capacity"),
        stage="WORKER_RESULT",
    )
    if (
        capacity_inventory["file_count"] != inventory["file_count"]
        or capacity_inventory["total_bytes"] != inventory["total_bytes"]
    ):
        _fail(
            "WORKER_RESULT_INVALID",
            "The candidate capacity inventory disagrees with the output inventory.",
            stage="WORKER_RESULT",
        )
    if result.get("application_capacity") != {
        "configured_budgets": dict(APPLICATION_CAPACITY_BUDGETS),
        "enforcement": "APPLICATION_PRE_OPERATION_CHECKS",
        "atomic_filesystem_capacity_enforcement": False,
        "observed_final_inventory": {
            "file_count": capacity_inventory["file_count"],
            "directory_count": capacity_inventory["directory_count"],
            "total_bytes": capacity_inventory["total_bytes"],
        },
    }:
        _fail(
            "APPLICATION_CAPACITY_BINDING_INVALID",
            "The worker-result application capacity evidence drifted.",
            stage="WORKER_RESULT",
        )

    guard = result.get("offline_runtime_guard")
    if plan.get("source_binding") == "BOUND_OFFLINE_WHEEL":
        expected_guard = {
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
    else:
        expected_guard = {
            "status": "TEST_ONLY_NOT_APPLICABLE",
            "network_audit_hook": False,
            "live_provider_modules": "NOT_ASSERTED",
        }
    if guard != expected_guard:
        _fail(
            "WORKER_RESULT_INVALID",
            "The offline runtime guard result is invalid.",
            stage="WORKER_RESULT",
        )
    dependency_projection = result.get("dependency_import_projection")
    if plan.get("source_binding") == "BOUND_OFFLINE_WHEEL":
        dependency_keys = {
            "dependency_site",
            "dependency_site_added_to_sys_path",
            "dependency_site_identity",
            "provider_denylist",
            "resolved_inventory",
            "resolved_inventory_sha256",
            "resolved_module_count",
            "resolved_origin_file_count",
            "resolved_origin_total_bytes",
            "status",
            "top_level_allowlist",
        }
        if (
            not isinstance(dependency_projection, dict)
            or set(dependency_projection) != dependency_keys
            or dependency_projection.get("status") != "EXACT_ALLOWLIST_META_PATH_ONLY"
            or dependency_projection.get("dependency_site_added_to_sys_path") is not False
            or dependency_projection.get("top_level_allowlist")
            != list(REDUCED_DEPENDENCY_TOP_LEVEL_ALLOWLIST)
            or dependency_projection.get("provider_denylist")
            != list(REDUCED_DEPENDENCY_PROVIDER_DENYLIST)
        ):
            _fail(
                "WORKER_DEPENDENCY_PROJECTION_INVALID",
                "The reduced dependency import projection is invalid.",
                stage="WORKER_RESULT",
            )
        dependency_site_identity = dependency_projection.get("dependency_site_identity")
        resolved_inventory = dependency_projection.get("resolved_inventory")
        if (
            not isinstance(dependency_projection.get("dependency_site"), str)
            or not isinstance(dependency_site_identity, dict)
            or set(dependency_site_identity) != {"device", "inode"}
            or any(
                isinstance(dependency_site_identity.get(key), bool)
                or not isinstance(dependency_site_identity.get(key), int)
                or int(dependency_site_identity[key]) < 0
                for key in ("device", "inode")
            )
            or not isinstance(resolved_inventory, dict)
            or set(resolved_inventory) != {"bytes", "path", "schema_version", "sha256"}
            or resolved_inventory.get("schema_version")
            != "mrie.phase3d_dependency_import_inventory.v1"
            or resolved_inventory.get("path")
            != _require_string(plan, "dependency_import_inventory", stage="WORKER_RESULT")
            or type(resolved_inventory.get("bytes")) is not int
            or not 0 < int(resolved_inventory["bytes"]) <= MAX_INVENTORY_PROJECTION_BYTES
            or not isinstance(resolved_inventory.get("sha256"), str)
            or not SHA256_PATTERN.fullmatch(str(resolved_inventory["sha256"]))
        ):
            _fail(
                "WORKER_DEPENDENCY_PROJECTION_INVALID",
                "The reduced dependency identity projection is invalid.",
                stage="WORKER_RESULT",
            )
        dependency_inventory_payload = _read_direct_file(
            EXPECTED_ROOT / PurePosixPath(str(resolved_inventory["path"])),
            EXPECTED_ROOT,
            maximum=MAX_INVENTORY_PROJECTION_BYTES,
            stage="WORKER_RESULT",
        )
        if (
            len(dependency_inventory_payload) != resolved_inventory["bytes"]
            or _sha256(dependency_inventory_payload) != resolved_inventory["sha256"]
        ):
            _fail(
                "WORKER_DEPENDENCY_PROJECTION_INVALID",
                "The dependency import inventory reference drifted.",
                stage="WORKER_RESULT",
            )
        dependency_inventory = _load_canonical_object(
            dependency_inventory_payload,
            maximum=MAX_INVENTORY_PROJECTION_BYTES,
            stage="WORKER_RESULT",
        )
        inventory_projection_keys = (dependency_keys - {"resolved_inventory"}) | {
            "resolved_modules",
            "schema_version",
        }
        if (
            set(dependency_inventory) != inventory_projection_keys
            or dependency_inventory.get("schema_version")
            != "mrie.phase3d_dependency_import_inventory.v1"
            or any(
                dependency_inventory.get(key) != dependency_projection.get(key)
                for key in dependency_keys - {"resolved_inventory"}
            )
            or not isinstance(dependency_inventory.get("resolved_modules"), list)
        ):
            _fail(
                "WORKER_DEPENDENCY_PROJECTION_INVALID",
                "The out-of-line dependency import inventory is invalid.",
                stage="WORKER_RESULT",
            )
        resolved_modules = dependency_inventory["resolved_modules"]
        resolved_names: list[str] = []
        observed_origin_count = 0
        observed_origin_bytes = 0
        for member in resolved_modules:
            if not isinstance(member, dict) or set(member) != {
                "module",
                "origin_files",
                "package_directories",
            }:
                _fail(
                    "WORKER_DEPENDENCY_PROJECTION_INVALID",
                    "A reduced dependency module projection is invalid.",
                    stage="WORKER_RESULT",
                )
            module_name = member.get("module")
            origins = member.get("origin_files")
            directories = member.get("package_directories")
            if (
                not isinstance(module_name, str)
                or any(not part.isidentifier() for part in module_name.split("."))
                or module_name.partition(".")[0] not in REDUCED_DEPENDENCY_TOP_LEVEL_ALLOWLIST
                or not isinstance(origins, list)
                or not origins
                or not isinstance(directories, list)
            ):
                _fail(
                    "WORKER_DEPENDENCY_PROJECTION_INVALID",
                    "A reduced dependency module binding is invalid.",
                    stage="WORKER_RESULT",
                )
            resolved_names.append(module_name)
            origin_paths: list[str] = []
            for origin in origins:
                if not isinstance(origin, dict) or set(origin) != {"bytes", "path", "sha256"}:
                    _fail(
                        "WORKER_DEPENDENCY_PROJECTION_INVALID",
                        "A reduced dependency origin binding is invalid.",
                        stage="WORKER_RESULT",
                    )
                origin_path = origin.get("path")
                origin_bytes = origin.get("bytes")
                origin_sha256 = origin.get("sha256")
                if (
                    not isinstance(origin_path, str)
                    or not origin_path
                    or PurePosixPath(origin_path).is_absolute()
                    or PurePosixPath(origin_path).as_posix() != origin_path
                    or "\\" in origin_path
                    or ".." in PurePosixPath(origin_path).parts
                    or isinstance(origin_bytes, bool)
                    or not isinstance(origin_bytes, int)
                    or not 0 <= origin_bytes <= MAX_SOURCE_ARCHIVE_BYTES
                    or not isinstance(origin_sha256, str)
                    or not SHA256_PATTERN.fullmatch(origin_sha256)
                ):
                    _fail(
                        "WORKER_DEPENDENCY_PROJECTION_INVALID",
                        "A reduced dependency origin identity is invalid.",
                        stage="WORKER_RESULT",
                    )
                origin_paths.append(origin_path)
                observed_origin_count += 1
                observed_origin_bytes += origin_bytes
            directory_paths: list[str] = []
            for directory in directories:
                if not isinstance(directory, dict) or set(directory) != {
                    "device",
                    "inode",
                    "path",
                }:
                    _fail(
                        "WORKER_DEPENDENCY_PROJECTION_INVALID",
                        "A reduced dependency directory binding is invalid.",
                        stage="WORKER_RESULT",
                    )
                directory_path = directory.get("path")
                if (
                    not isinstance(directory_path, str)
                    or not directory_path
                    or PurePosixPath(directory_path).is_absolute()
                    or PurePosixPath(directory_path).as_posix() != directory_path
                    or "\\" in directory_path
                    or ".." in PurePosixPath(directory_path).parts
                    or any(
                        isinstance(directory.get(key), bool)
                        or not isinstance(directory.get(key), int)
                        or int(directory[key]) < 0
                        for key in ("device", "inode")
                    )
                ):
                    _fail(
                        "WORKER_DEPENDENCY_PROJECTION_INVALID",
                        "A reduced dependency directory identity is invalid.",
                        stage="WORKER_RESULT",
                    )
                directory_paths.append(directory_path)
            if (
                len(origin_paths) != 1
                or origin_paths != sorted(set(origin_paths))
                or directory_paths != sorted(set(directory_paths))
            ):
                _fail(
                    "WORKER_DEPENDENCY_PROJECTION_INVALID",
                    "A reduced dependency member projection is not exact and ordered.",
                    stage="WORKER_RESULT",
                )
        if (
            not resolved_modules
            or "pydantic" not in resolved_names
            or observed_origin_count <= 0
            or observed_origin_bytes <= 0
            or resolved_names != sorted(set(resolved_names))
            or dependency_projection.get("resolved_module_count") != len(resolved_modules)
            or dependency_projection.get("resolved_origin_file_count") != observed_origin_count
            or dependency_projection.get("resolved_origin_total_bytes") != observed_origin_bytes
            or dependency_projection.get("resolved_inventory_sha256")
            != _sha256(
                _canonical_json_bytes(
                    resolved_modules,
                    maximum=MAX_INVENTORY_PROJECTION_BYTES,
                )
            )
        ):
            _fail(
                "WORKER_DEPENDENCY_PROJECTION_INVALID",
                "The reduced dependency aggregate identity is invalid.",
                stage="WORKER_RESULT",
            )
    elif dependency_projection != {"status": "TEST_ONLY_NOT_APPLICABLE"}:
        _fail(
            "WORKER_DEPENDENCY_PROJECTION_INVALID",
            "The test-only dependency projection is invalid.",
            stage="WORKER_RESULT",
        )

    stable = result.get("stable_equivalence")
    stable_keys = {
        "accepted_manifest_sha256",
        "accepted_partition_sha256",
        "accepted_stable_row_sha256",
        "coverage_equal",
        "manifest_volatile_fields",
        "parent_raw_identity_equal",
        "partition_volatile_fields",
        "physical_hash_difference_reason",
        "physical_partition_hashes_equal",
        "quality_decisions_equal",
        "quality_volatile_fields",
        "record_count",
        "reproduced_manifest_sha256",
        "reproduced_partition_sha256",
        "reproduced_stable_row_sha256",
        "result",
        "row_volatile_fields",
        "run_decisions_equal",
        "run_volatile_fields",
        "stable_manifest_equal",
        "stable_manifest_sha256",
        "stable_rows_equal",
    }
    if not isinstance(stable, dict) or set(stable) != stable_keys:
        _fail(
            "WORKER_RESULT_INVALID",
            "The stable-equivalence schema is invalid.",
            stage="WORKER_RESULT",
        )
    required_true = {
        "coverage_equal",
        "parent_raw_identity_equal",
        "quality_decisions_equal",
        "run_decisions_equal",
        "stable_manifest_equal",
        "stable_rows_equal",
    }
    if stable.get("result") != "STABLE_EQUIVALENCE_CONFIRMED" or any(
        stable.get(key) is not True for key in required_true
    ):
        _fail(
            "WORKER_RESULT_INVALID",
            "Stable equivalence did not pass exactly.",
            stage="WORKER_RESULT",
        )
    if stable.get("physical_partition_hashes_equal") is not False:
        _fail(
            "WORKER_RESULT_INVALID",
            "The volatile physical partitions did not differ as expected.",
            stage="WORKER_RESULT",
        )
    if (
        type(stable.get("record_count")) is not int
        or stable.get("record_count") != SYNTHETIC_RECORD_COUNT
    ):
        _fail("WORKER_RESULT_INVALID", "Stable row coverage is invalid.", stage="WORKER_RESULT")
    expected_lists = {
        "row_volatile_fields": list(ROW_VOLATILE_FIELDS),
        "manifest_volatile_fields": list(MANIFEST_VOLATILE_FIELDS),
        "partition_volatile_fields": list(PARTITION_VOLATILE_FIELDS),
        "quality_volatile_fields": list(QUALITY_VOLATILE_FIELDS),
        "run_volatile_fields": list(RUN_VOLATILE_FIELDS),
    }
    if any(stable.get(key) != value for key, value in expected_lists.items()):
        _fail("WORKER_RESULT_INVALID", "Stable volatility policy drifted.", stage="WORKER_RESULT")
    hash_keys = {
        "accepted_manifest_sha256",
        "accepted_partition_sha256",
        "accepted_stable_row_sha256",
        "reproduced_manifest_sha256",
        "reproduced_partition_sha256",
        "reproduced_stable_row_sha256",
        "stable_manifest_sha256",
    }
    if any(
        not isinstance(stable.get(key), str) or not SHA256_PATTERN.fullmatch(str(stable.get(key)))
        for key in hash_keys
    ):
        _fail(
            "WORKER_RESULT_INVALID", "A stable-equivalence hash is invalid.", stage="WORKER_RESULT"
        )
    if stable.get("accepted_stable_row_sha256") != stable.get("reproduced_stable_row_sha256"):
        _fail("WORKER_RESULT_INVALID", "Stable row identities differ.", stage="WORKER_RESULT")
    if (
        stable.get("physical_hash_difference_reason")
        != "truthful run_id, processing_time, and created_at differ"
    ):
        _fail(
            "WORKER_RESULT_INVALID",
            "The physical-hash rationale is invalid.",
            stage="WORKER_RESULT",
        )


def _claim_worker_start(
    plan: Mapping[str, object],
    plan_sha256: str,
    root: Path,
    *,
    worker_claim_sha256: str,
) -> None:
    """Consume one worker plan exactly once before package activation or imports."""
    if not SHA256_PATTERN.fullmatch(worker_claim_sha256):
        _fail(
            "WORKER_CLAIM_HASH_INVALID",
            "The consumed worker-claim hash is invalid.",
            stage="WORKER_GATE",
        )
    marker = {
        "schema_version": "mrie.phase3d_worker_start.v1",
        "plan_sha256": plan_sha256,
        "nonce": _require_string(plan, "nonce", stage="WORKER_GATE"),
        "mode": _require_string(plan, "mode", stage="WORKER_GATE"),
        "reproduction_id": _require_string(plan, "reproduction_id", stage="WORKER_GATE"),
        "launch_secret_sha256": _require_string(
            plan,
            "launch_secret_sha256",
            stage="WORKER_GATE",
        ),
        "parent_pid": plan.get("parent_pid"),
        "monotonic_deadline": plan.get("monotonic_deadline"),
        "worker_claim_sha256": worker_claim_sha256,
        "application_capacity": plan.get("application_capacity"),
        "synthetic_fixture_binding": _synthetic_fixture_binding(),
    }
    marker |= _reduced_assurance_disclosures(process_tree_containment="UNPROVABLE")
    _validate_reduced_assurance_disclosures(
        marker,
        process_tree_containment="UNPROVABLE",
        stage="WORKER_GATE",
    )
    marker_path = root / PurePosixPath(_require_string(plan, "worker_start", stage="WORKER_GATE"))
    _write_new(marker_path, _canonical_json_bytes(marker), root, stage="WORKER_GATE")


def _activate_worker_package(plan: Mapping[str, object], root: Path) -> _BoundMrieImporter | None:
    if plan.get("source_binding") != "BOUND_OFFLINE_WHEEL":
        return None
    package_root = root / PurePosixPath(
        _require_string(plan, "worker_package_root", stage="WORKER_GATE")
    )
    _assert_no_reparse_chain(root, package_root, leaf_may_be_absent=False)
    monotonic_deadline = _require_plan_deadline(plan, stage="WORKER_IMPORT")
    inventory, modules, package_identity = _capture_worker_modules(
        package_root,
        root,
        monotonic_deadline=monotonic_deadline,
    )
    if inventory["sha256"] != plan.get("installed_site_sha256"):
        _fail(
            "WORKER_PACKAGE_SITE_DRIFT",
            "The installed scratch package drifted at activation.",
            stage="WORKER_IMPORT",
        )
    dependency_relative = _require_string(plan, "dependency_site", stage="WORKER_GATE")
    if dependency_relative != DEPENDENCY_SITE_RELATIVE_PATH.as_posix():
        _fail(
            "WORKER_DEPENDENCY_SITE_INVALID",
            "The worker dependency-site binding drifted.",
            stage="WORKER_GATE",
        )
    dependency_site = _validated_dependency_site(root, stage="WORKER_GATE")
    dependency_importer = _BoundDependencyImporter(
        dependency_site,
        _directory_identity(dependency_site, stage="WORKER_IMPORT"),
    )
    importer = _BoundMrieImporter(
        package_root,
        package_identity,
        modules,
        dependency_importer,
    )
    importer.assert_bound(stage="WORKER_IMPORT")
    sys.meta_path.insert(0, dependency_importer)
    sys.meta_path.insert(0, importer)
    if str(dependency_site) in sys.path:
        _fail(
            "WORKER_DEPENDENCY_SITE_SYS_PATH_REJECTED",
            "The frozen dependency site must not be exposed as a general import path.",
            stage="WORKER_IMPORT",
        )
    importer.assert_bound(stage="WORKER_IMPORT")
    return importer


def _assert_live_provider_modules_absent(*, stage: str) -> None:
    prohibited_prefixes = (
        "mrie.sources.live",
        "mrie.sources.yfinance_live",
        "curl_cffi",
        "httpx",
        "requests",
        "urllib3",
        "yfinance",
    )
    loaded = sorted(
        name
        for name in sys.modules
        if any(name == prefix or name.startswith(f"{prefix}.") for prefix in prohibited_prefixes)
    )
    if loaded:
        _fail(
            "LIVE_PROVIDER_MODULE_LOADED",
            "A prohibited live-provider module entered the rehearsal worker.",
            stage=stage,
        )


def _install_offline_audit_guard(plan: Mapping[str, object]) -> dict[str, object]:
    if plan.get("source_binding") != "BOUND_OFFLINE_WHEEL":
        return {
            "status": "TEST_ONLY_NOT_APPLICABLE",
            "network_audit_hook": False,
            "live_provider_modules": "NOT_ASSERTED",
        }
    _assert_live_provider_modules_absent(stage="OFFLINE_GUARD")
    blocked_prefixes = (
        "os.exec",
        "os.fork",
        "os.posix_spawn",
        "os.spawn",
        "os.startfile",
        "os.system",
        "socket.",
        "subprocess.Popen",
    )

    guard: dict[str, object] = {
        "status": "ACTIVE_FAIL_CLOSED",
        "network_audit_hook": True,
        "live_provider_modules": "ABSENT",
        "blocked_event_prefixes": list(blocked_prefixes),
        "blocked_attempt_detected": False,
    }

    def deny_network_or_process(event: str, _arguments: tuple[object, ...]) -> None:
        if event.startswith(blocked_prefixes):
            guard["blocked_attempt_detected"] = True
            _fail(
                "OFFLINE_OPERATION_AUDIT_BLOCKED",
                "The offline rehearsal blocked a network or process operation.",
                stage="OFFLINE_GUARD",
            )

    sys.addaudithook(deny_network_or_process)
    return guard


def _execute_worker_plan(
    plan: Mapping[str, object],
    *,
    root: Path,
    offline_guard: Mapping[str, object] | None = None,
    package_importer: _BoundMrieImporter | None = None,
    _mkdir_guarded: bool = False,
) -> dict[str, object]:
    """Execute the production build/verify/compare path for rehearsal only."""
    mode = _require_string(plan, "mode", stage="WORKER")
    scenario = _require_string(plan, "scenario", stage="WORKER")
    if mode != "REHEARSAL":
        _fail(
            "AUTHORIZED_REPRODUCTION_DORMANT",
            "Live reproduction has no executable worker in this preparation candidate.",
            stage="AUTHORITY",
        )
    binding = _require_string(plan, "source_binding", stage="WORKER")
    if (binding == "BOUND_OFFLINE_WHEEL") != (package_importer is not None):
        _fail(
            "WORKER_PACKAGE_ACTIVATION_MISSING",
            "The worker package activation does not match its source binding.",
            stage="WORKER_IMPORT",
        )
    if binding == "BOUND_OFFLINE_WHEEL" and not _mkdir_guarded:
        run_root = root / PurePosixPath(_require_string(plan, "run_root", stage="WORKER"))
        _assert_no_reparse_chain(root, run_root, leaf_may_be_absent=False)
        with _retain_worker_directory_creations(run_root):
            return _execute_worker_plan(
                plan,
                root=root,
                offline_guard=offline_guard,
                package_importer=package_importer,
                _mkdir_guarded=True,
            )
    monotonic_deadline = _require_plan_deadline(plan, stage="WORKER")
    if offline_guard is None:
        offline_guard = _install_offline_audit_guard(plan)
    dependencies = _import_worker_dependencies(package_importer)
    if binding == "BOUND_OFFLINE_WHEEL":
        _assert_live_provider_modules_absent(stage="WORKER_IMPORT")
    fixture_root = root / PurePosixPath(_require_string(plan, "fixture_root", stage="WORKER"))
    accepted_path = root / PurePosixPath(_require_string(plan, "accepted_silver", stage="WORKER"))
    destination = root / PurePosixPath(_require_string(plan, "destination", stage="WORKER"))
    raw_snapshot_id = _require_string(plan, "raw_snapshot_id", stage="WORKER")
    _write_fixture_root(root, fixture_root)
    published_raw_id, fixture_member_manifest = _publish_synthetic_raw_fixture(
        fixture_root,
        dependencies,
        monotonic_deadline=monotonic_deadline,
    )
    if published_raw_id != raw_snapshot_id:
        _fail("FIXTURE_RAW_IDENTITY_MISMATCH", "Synthetic raw identity drifted.", stage="WORKER")
    raw_before_builds = _tree_inventory(
        fixture_root / "data/raw/synthetic",
        fixture_root,
        monotonic_deadline=monotonic_deadline,
    )

    class SyntheticSettingsProxy:
        def __init__(self, silver: Path) -> None:
            self.project = SimpleNamespace(authorized_root=fixture_root)
            self.paths = SimpleNamespace(silver=silver.relative_to(fixture_root))
            self.source = SimpleNamespace(raw_path=Path("data/raw/synthetic"))

        @staticmethod
        def fingerprint() -> str:
            return SYNTHETIC_FIXTURE_RECIPE_SHA256

    accepted_settings = SyntheticSettingsProxy(accepted_path)
    reproduced_settings = SyntheticSettingsProxy(destination)
    accepted = dependencies["build_silver_snapshot"](
        accepted_settings,
        raw_snapshot_id,
        code_identity="accepted-synthetic-production-normalizer",
        clock=_Clock(datetime(2026, 9, 6, 12, 0, tzinfo=UTC)),
    )
    reference_before = {
        "raw": raw_before_builds,
        "accepted": _tree_inventory(
            accepted.directory,
            fixture_root,
            monotonic_deadline=monotonic_deadline,
        ),
    }
    reproduced = dependencies["build_silver_snapshot"](
        reproduced_settings,
        raw_snapshot_id,
        code_identity="reproduced-synthetic-production-normalizer",
        clock=_Clock(datetime(2026, 10, 18, 12, 0, tzinfo=UTC)),
    )
    verification = dependencies["verify_silver_snapshot"](
        fixture_root,
        destination,
        reproduced.snapshot_id,
    )
    if verification.status != "PASS" or verification.record_count != SYNTHETIC_RECORD_COUNT:
        _fail(
            "REPRODUCED_SNAPSHOT_INVALID",
            "The real reproduced snapshot failed verification.",
            stage="WORKER",
        )
    reference_after = {
        "raw": _tree_inventory(
            fixture_root / "data/raw/synthetic",
            fixture_root,
            monotonic_deadline=monotonic_deadline,
        ),
        "accepted": _tree_inventory(
            accepted.directory,
            fixture_root,
            monotonic_deadline=monotonic_deadline,
        ),
    }
    if reference_before != reference_after:
        _fail(
            "REFERENCE_FIXTURE_MUTATED",
            "Raw or accepted reference evidence changed.",
            stage="WORKER",
        )
    verification_evidence = verification.as_dict()
    verification_evidence["status"] = "SYNTHETIC_SNAPSHOT_VERIFIED"
    marker = {
        "schema_version": "mrie.phase3d_candidate_complete.v1",
        "snapshot_id": reproduced.snapshot_id,
        "record_count": reproduced.record_count,
        "verification": verification_evidence,
        "reference_inventory_before": reference_before,
        "reference_inventory_after": reference_after,
        "plan_nonce": _require_string(plan, "nonce", stage="WORKER"),
        "worker_claim_sha256": _require_string(
            plan,
            "active_worker_claim_sha256",
            stage="WORKER",
        ),
        "application_capacity": plan.get("application_capacity"),
        "synthetic_fixture_binding": _synthetic_fixture_binding(),
        "synthetic_fixture_member_manifest": fixture_member_manifest,
    }
    marker |= _reduced_assurance_disclosures(process_tree_containment="UNPROVABLE")
    marker_path = root / PurePosixPath(_require_string(plan, "candidate_complete", stage="WORKER"))
    marker_sha256 = _write_new(
        marker_path,
        _canonical_json_bytes(marker),
        root,
        stage="WORKER",
    )
    equivalence = _compare_silver_builds(
        fixture_root,
        accepted,
        reproduced,
        dependencies,
    )
    if binding == "BOUND_OFFLINE_WHEEL":
        _assert_live_provider_modules_absent(stage="WORKER")
    _require_plan_deadline(plan, stage="WORKER")
    candidate_output_inventory = _tree_inventory(
        destination,
        root,
        monotonic_deadline=monotonic_deadline,
    )
    candidate_output_capacity = _streaming_tree_inventory(
        destination,
        root,
        monotonic_deadline=monotonic_deadline,
        stage="WORKER_CAPACITY_INVENTORY",
    )
    if offline_guard.get("blocked_attempt_detected") is True:
        _fail(
            "OFFLINE_AUDIT_ATTEMPT_DETECTED",
            "The offline rehearsal detected a prohibited operation attempt.",
            stage="OFFLINE_GUARD",
        )
    full_dependency_projection = (
        package_importer.dependency_importer.evidence()
        if package_importer is not None and package_importer.dependency_importer is not None
        else {"status": "TEST_ONLY_NOT_APPLICABLE"}
    )
    if full_dependency_projection.get("status") == "EXACT_ALLOWLIST_META_PATH_ONLY":
        dependency_inventory_path = root / PurePosixPath(
            _require_string(plan, "dependency_import_inventory", stage="WORKER")
        )
        dependency_inventory_document = {
            "schema_version": "mrie.phase3d_dependency_import_inventory.v1",
            **full_dependency_projection,
        }
        dependency_inventory_payload = _canonical_json_bytes(
            dependency_inventory_document,
            maximum=MAX_INVENTORY_PROJECTION_BYTES,
        )
        dependency_inventory_sha256 = _write_new(
            dependency_inventory_path,
            dependency_inventory_payload,
            root,
            stage="WORKER_IMPORT",
        )
        dependency_projection = {
            key: value
            for key, value in full_dependency_projection.items()
            if key != "resolved_modules"
        }
        dependency_projection["resolved_inventory"] = {
            "schema_version": "mrie.phase3d_dependency_import_inventory.v1",
            "path": dependency_inventory_path.relative_to(root).as_posix(),
            "bytes": len(dependency_inventory_payload),
            "sha256": dependency_inventory_sha256,
        }
    else:
        dependency_projection = full_dependency_projection
    if scenario == "INJECT_FAILURE_AFTER_OUTPUT":
        _fail(
            "INJECTED_FAILURE_AFTER_OUTPUT",
            "The authorized failure was injected after real candidate verification and dependency capture.",
            stage="WORKER_POST_VERIFY",
        )
    result: dict[str, object] = {
        "schema_version": WORKER_RESULT_SCHEMA_VERSION,
        "status": SYNTHETIC_WORKER_VERIFIED_STATUS,
        "candidate_verified": True,
        "dependency_import_projection": dependency_projection,
        "candidate_snapshot_id": reproduced.snapshot_id,
        "candidate_marker_sha256": marker_sha256,
        "candidate_output_inventory": candidate_output_inventory,
        "candidate_output_capacity": candidate_output_capacity,
        "raw_snapshot_id": raw_snapshot_id,
        "reference_inventory_unchanged": True,
        "record_count": reproduced.record_count,
        "plan_nonce": _require_string(plan, "nonce", stage="WORKER"),
        "offline_runtime_guard": dict(offline_guard),
        "stable_equivalence": equivalence,
        "synthetic_fixture_binding": _synthetic_fixture_binding(),
        "synthetic_fixture_member_manifest": fixture_member_manifest,
        "worker_claim_sha256": _require_string(
            plan,
            "active_worker_claim_sha256",
            stage="WORKER",
        ),
        "application_capacity": {
            "configured_budgets": dict(APPLICATION_CAPACITY_BUDGETS),
            "enforcement": "APPLICATION_PRE_OPERATION_CHECKS",
            "atomic_filesystem_capacity_enforcement": False,
            "observed_final_inventory": {
                "file_count": candidate_output_capacity["file_count"],
                "directory_count": candidate_output_capacity["directory_count"],
                "total_bytes": candidate_output_capacity["total_bytes"],
            },
        },
    }
    result |= _reduced_assurance_disclosures(process_tree_containment="UNPROVABLE")
    return result


def _write_worker_result(
    plan: Mapping[str, object], result: Mapping[str, object], root: Path
) -> None:
    result_path = root / PurePosixPath(_require_string(plan, "worker_result", stage="WORKER"))
    _write_new(
        result_path,
        _canonical_json_bytes(dict(result), maximum=MAX_WORKER_RESULT_BYTES),
        root,
        stage="WORKER",
    )


def _worker_entry(
    claim_path: Path,
    expected_claim_sha256: str,
    plan_path: Path,
    expected_plan_sha256: str,
    *,
    expected_root: Path = EXPECTED_ROOT,
) -> int:
    plan: dict[str, object] | None = None
    claim: dict[str, object] | None = None
    launch_secret: bytearray | None = None
    capacity_ledger: ApplicationCapacityLedger | None = None
    try:
        claim, launch_secret = _validate_worker_claim_stdlib(
            claim_path,
            expected_claim_sha256,
            plan_path,
            expected_plan_sha256,
            expected_root=expected_root,
        )
        if os.path.normcase(os.path.abspath(expected_root)) == os.path.normcase(
            os.path.abspath(EXPECTED_ROOT)
        ):
            _require_claimed_worker_native_context(claim)
            _require_trusted_synthetic_runtime_prerequisites()
        plan = _validate_worker_plan_stdlib(
            plan_path,
            expected_plan_sha256,
            expected_root=expected_root,
        )
        _validate_plan_claim_binding(
            plan,
            claim,
            expected_plan_sha256,
            stage="WORKER_GATE",
        )
        capacity_ledger = _install_application_capacity_ledger(
            expected_root,
            expected_root / PurePosixPath(_require_string(plan, "run_root", stage="WORKER_GATE")),
            committed=plan.get("application_capacity_committed_before_worker"),
            stage="WORKER_GATE",
        )
        plan["active_worker_claim_sha256"] = expected_claim_sha256
        _claim_worker_start(
            plan,
            expected_plan_sha256,
            expected_root,
            worker_claim_sha256=expected_claim_sha256,
        )
        offline_guard = _install_offline_audit_guard(plan)
        package_importer = _activate_worker_package(plan, expected_root)
        result = _execute_worker_plan(
            plan,
            root=expected_root,
            offline_guard=offline_guard,
            package_importer=package_importer,
        )
        result["plan_sha256"] = expected_plan_sha256
        result = _sign_worker_result(result, launch_secret)
        _write_worker_result(plan, result, expected_root)
        with contextlib.suppress(OSError):
            sys.stdout.buffer.write(
                _canonical_json_bytes(result, maximum=MAX_WORKER_RESULT_BYTES) + b"\n"
            )
        return 0
    except ReproductionError as exc:
        result = {
            "schema_version": WORKER_RESULT_SCHEMA_VERSION,
            "status": "FAIL_CLOSED",
            "reason_code": exc.code,
            "reason": str(exc),
            "terminal_stage": exc.stage,
            "plan_nonce": plan.get("nonce") if plan is not None else None,
            "plan_sha256": expected_plan_sha256,
            "worker_claim_sha256": expected_claim_sha256,
            "application_capacity": (
                plan.get("application_capacity")
                if plan is not None
                else {
                    "configured_budgets": dict(APPLICATION_CAPACITY_BUDGETS),
                    "enforcement": "APPLICATION_PRE_OPERATION_CHECKS",
                    "atomic_filesystem_capacity_enforcement": False,
                }
            ),
        }
        result |= _reduced_assurance_disclosures(process_tree_containment="UNPROVABLE")
        if plan is not None and launch_secret is not None:
            result = _sign_worker_result(result, launch_secret)
            with contextlib.suppress(ReproductionError):
                _write_worker_result(plan, result, expected_root)
        with contextlib.suppress(OSError):
            sys.stdout.buffer.write(
                _canonical_json_bytes(result, maximum=MAX_WORKER_RESULT_BYTES) + b"\n"
            )
        return 23
    except BaseException as exc:
        result = {
            "schema_version": WORKER_RESULT_SCHEMA_VERSION,
            "status": "FAIL_CLOSED",
            "reason_code": (
                "WORKER_INTERRUPTED"
                if isinstance(exc, KeyboardInterrupt)
                else "WORKER_UNCLASSIFIED_FAILURE"
            ),
            "reason": (
                "The production worker was interrupted and failed closed."
                if isinstance(exc, KeyboardInterrupt)
                else "The production worker failed without disclosing sensitive detail."
            ),
            "terminal_stage": "WORKER",
            "plan_nonce": plan.get("nonce") if plan is not None else None,
            "plan_sha256": expected_plan_sha256,
            "worker_claim_sha256": expected_claim_sha256,
            "application_capacity": (
                plan.get("application_capacity")
                if plan is not None
                else {
                    "configured_budgets": dict(APPLICATION_CAPACITY_BUDGETS),
                    "enforcement": "APPLICATION_PRE_OPERATION_CHECKS",
                    "atomic_filesystem_capacity_enforcement": False,
                }
            ),
        }
        result |= _reduced_assurance_disclosures(process_tree_containment="UNPROVABLE")
        if plan is not None and launch_secret is not None:
            result = _sign_worker_result(result, launch_secret)
            with contextlib.suppress(ReproductionError):
                _write_worker_result(plan, result, expected_root)
        with contextlib.suppress(OSError):
            sys.stdout.buffer.write(
                _canonical_json_bytes(result, maximum=MAX_WORKER_RESULT_BYTES) + b"\n"
            )
        return 23
    finally:
        if launch_secret is not None:
            for secret_index in range(len(launch_secret)):
                launch_secret[secret_index] = 0
        if capacity_ledger is not None:
            _clear_application_capacity_ledger(capacity_ledger)


def _plan_payload(
    plan: ReproductionPlan,
    *,
    launch_secret_sha256: str,
    claim_nonce: str,
    monotonic_deadline: float,
    runtime_bindings: Mapping[str, object] | None = None,
) -> bytes:
    if not SHA256_PATTERN.fullmatch(launch_secret_sha256):
        _fail(
            "WORKER_LAUNCH_SECRET_HASH_INVALID",
            "The launch-secret hash is invalid.",
            stage="WORKER_PLAN",
        )
    if not LOWER_HEX_256_PATTERN.fullmatch(claim_nonce):
        _fail(
            "WORKER_CLAIM_NONCE_INVALID",
            "The worker-claim nonce is invalid.",
            stage="WORKER_PLAN",
        )
    _remaining_seconds(monotonic_deadline, stage="WORKER_PLAN")
    run_relative = plan.layout.run_root.relative_to(plan.root).as_posix()
    if plan.mode != "REHEARSAL" or plan.assurance_profile != TRUSTED_SYNTHETIC_ASSURANCE_PROFILE:
        _fail(
            "REDUCED_ASSURANCE_DATA_BEARING_REJECTED",
            "The reduced assurance profile cannot create a data-bearing worker plan.",
            stage="AUTHORITY",
        )
    fixture_root = plan.layout.fixtures / "project"
    accepted_silver = fixture_root / "data/silver/accepted"
    if plan.transaction is None:
        _fail(
            "EVIDENCE_TRANSACTION_REQUIRED",
            "A worker plan requires a durable transaction genesis.",
            stage="WORKER_PLAN",
        )
    evidence_reservation = {
        "genesis": dict(plan.transaction.transitions[0]),
        "reservation_sha256": plan.transaction.reservation_sha256,
        "reserved_object_count": len(plan.transaction.reserved_objects),
        "maximum_governed_commands": MAX_GOVERNED_COMMANDS,
        "maximum_detailed_evidence_finals": MAX_DETAILED_EVIDENCE_FINALS,
        "reserved_wrapper_pending_finalizations": (MAX_RESERVED_WRAPPER_PENDING_FINALIZATIONS),
    }
    value: dict[str, object] = {
        "schema_version": WORKER_PLAN_SCHEMA_VERSION,
        "mode": plan.mode,
        "scenario": plan.scenario,
        "root": str(plan.root),
        "reproduction_id": plan.reproduction_id,
        "nonce": secrets.token_hex(32),
        "coordinator_sha256": (
            _sha256(
                _read_direct_file(
                    plan.root / PYTHON_SCRIPT_RELATIVE_PATH,
                    plan.root,
                    maximum=2 * 1024 * 1024,
                    stage="WORKER_PLAN",
                )
            )
            if plan.enforce_governance
            else "TEST_ONLY_NOT_APPLICABLE"
        ),
        "launch_secret_sha256": launch_secret_sha256,
        "parent_pid": os.getpid(),
        "monotonic_deadline": monotonic_deadline,
        "run_root": run_relative,
        "fixture_root": fixture_root.relative_to(plan.root).as_posix(),
        "accepted_silver": accepted_silver.relative_to(plan.root).as_posix(),
        "destination": plan.layout.output.relative_to(plan.root).as_posix(),
        "worker_result": (plan.layout.artifacts / "worker-result.json")
        .relative_to(plan.root)
        .as_posix(),
        "dependency_import_inventory": (plan.layout.artifacts / "dependency-import-inventory.json")
        .relative_to(plan.root)
        .as_posix(),
        "candidate_complete": (plan.layout.artifacts / "candidate-complete.json")
        .relative_to(plan.root)
        .as_posix(),
        "worker_start": (plan.layout.artifacts / "worker-start.json")
        .relative_to(plan.root)
        .as_posix(),
        "raw_snapshot_id": (
            "snapshot-c3b-synthetic-20260906" if plan.mode == "REHEARSAL" else RAW_SNAPSHOT_ID
        ),
        "synthetic_fixture_binding": _synthetic_fixture_binding(),
        "source_binding": (
            "BOUND_OFFLINE_WHEEL" if plan.enforce_governance else "CURRENT_RUNTIME_TEST_ONLY"
        ),
        "worker_package_root": (plan.layout.scratch / "worker-site")
        .relative_to(plan.root)
        .as_posix(),
        "worker_claim": (plan.layout.artifacts / "worker-claim.json")
        .relative_to(plan.root)
        .as_posix(),
        "worker_claim_nonce": claim_nonce,
        "evidence_reservation": evidence_reservation,
        "application_capacity": {
            "configured_budgets": dict(APPLICATION_CAPACITY_BUDGETS),
            "enforcement": "APPLICATION_PRE_OPERATION_CHECKS",
            "atomic_filesystem_capacity_enforcement": False,
        },
        "application_capacity_committed_before_worker": _application_capacity_handoff(
            stage="WORKER_PLAN"
        ),
    }
    value |= _reduced_assurance_disclosures(process_tree_containment="UNPROVABLE")
    if plan.enforce_governance:
        if runtime_bindings is None:
            _fail(
                "REHEARSAL_RUNTIME_BINDING_MISSING",
                "Rehearsal runtime identities are absent.",
                stage="WORKER_PLAN",
            )
        for key in (
            "source_projection_sha256",
            "project_wheel_sha256",
            "installed_site_sha256",
            "dependency_site",
        ):
            value[key] = _require_string(runtime_bindings, key, stage="WORKER_PLAN")
        value["reduced_worker_projection"] = _validate_reduced_worker_projection(
            runtime_bindings.get("reduced_worker_projection"),
            stage="WORKER_PLAN",
        )
        value["source_projection"] = _validate_reduced_source_projection(
            runtime_bindings.get("source_projection"),
            stage="WORKER_PLAN",
        )
    _require_no_protected_references(value, stage="WORKER_PLAN", root=plan.root)
    return _canonical_json_bytes(value, maximum=MAX_WORKER_PLAN_BYTES)


def _worker_job_name(claim_nonce: str) -> str:
    if not LOWER_HEX_256_PATTERN.fullmatch(claim_nonce):
        _fail(
            "WORKER_CLAIM_NONCE_INVALID",
            "The worker Job Object name cannot be derived from an invalid claim nonce.",
            stage="WORKER_CLAIM",
        )
    return f"Local\\MRIE_PHASE3D_SYNTHETIC_{claim_nonce}"


def _worker_job_contract(*, claim_nonce: str) -> dict[str, object]:
    return {
        "admission": "PROC_THREAD_ATTRIBUTE_JOB_LIST_AT_CREATE",
        "creation": "CREATE_SUSPENDED",
        "resume": "ONLY_AFTER_ATOMIC_JOB_ASSIGNMENT",
        "name": _worker_job_name(claim_nonce),
        "worker_query_before_plan": True,
        "kill_on_close": True,
        "active_process_limit": MAX_ACTIVE_PROCESSES,
        "pass_requires": [
            "JOB_MEMBERSHIP_CONFIRMED",
            "LIMITS_CONFIRMED",
            "PROCESS_TREE_STATUS_EMPTY",
            "ACTIVE_PROCESSES_AFTER_ZERO",
        ],
    }


def _worker_handle_contract() -> dict[str, object]:
    return {
        "inheritance": "PROC_THREAD_ATTRIBUTE_HANDLE_LIST_ONLY",
        "inherited_handles": ["STDIN_NUL_READ", "STDOUT_PIPE_WRITE", "STDERR_PIPE_WRITE"],
        "parent_retained_handles": ["GIT_CONFIG", "DEPENDENCY_RUNTIME", "DIRECTORIES"],
        "protected_data_handles": "PROHIBITED",
    }


def _worker_claim_payload(
    plan: ReproductionPlan,
    *,
    plan_payload: bytes,
    plan_sha256: str,
    claim_nonce: str,
    launch_secret: bytes | bytearray,
    worker_python: Path,
    worker_script: Path,
    environment: Mapping[str, str],
    runtime_bindings: Mapping[str, object] | None,
) -> bytes:
    """Create the exact HMAC-authenticated parent claim for one private worker."""
    if (
        _sha256(plan_payload) != plan_sha256
        or not SHA256_PATTERN.fullmatch(plan_sha256)
        or not LOWER_HEX_256_PATTERN.fullmatch(claim_nonce)
        or len(launch_secret) != LAUNCH_SECRET_BYTES
    ):
        _fail(
            "WORKER_CLAIM_INPUT_INVALID",
            "The parent worker-claim inputs are invalid.",
            stage="WORKER_CLAIM",
        )
    planned = _load_canonical_object(
        plan_payload,
        maximum=MAX_WORKER_PLAN_BYTES,
        stage="WORKER_CLAIM",
    )
    if (
        plan.mode != "REHEARSAL"
        or plan.assurance_profile != TRUSTED_SYNTHETIC_ASSURANCE_PROFILE
        or planned.get("mode") != plan.mode
        or planned.get("scenario") != plan.scenario
        or planned.get("reproduction_id") != plan.reproduction_id
        or planned.get("root") != str(plan.root)
        or planned.get("run_root") != plan.layout.run_root.relative_to(plan.root).as_posix()
        or planned.get("worker_claim")
        != (plan.layout.artifacts / "worker-claim.json").relative_to(plan.root).as_posix()
    ):
        _fail(
            "REDUCED_ASSURANCE_DATA_BEARING_REJECTED",
            "The reduced-profile parent claim is not bound to an exact rehearsal plan.",
            stage="WORKER_CLAIM",
        )
    if planned.get("worker_claim_nonce") != claim_nonce:
        _fail(
            "WORKER_PLAN_CLAIM_MISMATCH",
            "The worker-plan claim nonce drifted before claim issuance.",
            stage="WORKER_CLAIM",
        )
    _validate_reduced_assurance_disclosures(
        planned,
        process_tree_containment="UNPROVABLE",
        stage="WORKER_CLAIM",
    )
    worker_claim = _require_string(planned, "worker_claim", stage="WORKER_CLAIM")
    worker_plan = (plan.layout.artifacts / "worker-plan.json").relative_to(plan.root).as_posix()
    if plan.enforce_governance:
        executable_payload = _read_direct_file(
            worker_python,
            plan.root,
            maximum=64 * 1024 * 1024,
            stage="WORKER_CLAIM",
        )
        worker_executable_sha256 = _sha256(executable_payload)
        worker_script_sha256 = _require_string(
            planned,
            "coordinator_sha256",
            stage="WORKER_CLAIM",
        )
        runtime_identity = PYTHON_RUNTIME_IDENTITY_SHA256
    else:
        worker_executable_sha256 = "TEST_ONLY_NOT_APPLICABLE"
        worker_script_sha256 = "TEST_ONLY_NOT_APPLICABLE"
        runtime_identity = "TEST_ONLY_NOT_APPLICABLE"
    runtime_claim: dict[str, object] = {
        "source_binding": planned.get("source_binding"),
    }
    if runtime_bindings is not None:
        runtime_claim.update(dict(runtime_bindings))
    path_bindings = {
        "authorized_root": str(plan.root),
        "run_root": _require_string(planned, "run_root", stage="WORKER_CLAIM"),
        "fixture_root": _require_string(planned, "fixture_root", stage="WORKER_CLAIM"),
        "scratch_root": plan.layout.scratch.relative_to(plan.root).as_posix(),
        "destination": _require_string(planned, "destination", stage="WORKER_CLAIM"),
        "worker_plan": worker_plan,
        "worker_claim": worker_claim,
        "worker_start": _require_string(planned, "worker_start", stage="WORKER_CLAIM"),
        "worker_result": _require_string(planned, "worker_result", stage="WORKER_CLAIM"),
        "dependency_import_inventory": _require_string(
            planned,
            "dependency_import_inventory",
            stage="WORKER_CLAIM",
        ),
        "candidate_complete": _require_string(
            planned,
            "candidate_complete",
            stage="WORKER_CLAIM",
        ),
        "terminal": plan.layout.terminal.relative_to(plan.root).as_posix(),
        "worker_executable": str(worker_python),
        "worker_script": str(worker_script),
    }
    evidence_reservations = {
        "worker_claim": worker_claim,
        "worker_plan": worker_plan,
        "worker_start": path_bindings["worker_start"],
        "worker_result": path_bindings["worker_result"],
        "dependency_import_inventory": path_bindings["dependency_import_inventory"],
        "candidate_complete": path_bindings["candidate_complete"],
        "terminal": path_bindings["terminal"],
        "registry": planned.get("evidence_reservation"),
    }
    claim: dict[str, object] = {
        "schema_version": WORKER_CLAIM_SCHEMA_VERSION,
        "synthetic_fixture_binding": _synthetic_fixture_binding(),
        "mode": "REHEARSAL",
        "scenario": plan.scenario,
        "reproduction_id": plan.reproduction_id,
        "transaction_id": f"trusted-synthetic:{plan.reproduction_id}:1",
        "ordinal": 1,
        "claim_nonce": claim_nonce,
        "plan_path": worker_plan,
        "plan_sha256": plan_sha256,
        "launch_secret_sha256": _sha256(launch_secret),
        "parent_pid": os.getpid(),
        "monotonic_deadline": plan.monotonic_deadline,
        "worker_executable": str(worker_python),
        "worker_executable_sha256": worker_executable_sha256,
        "worker_script": str(worker_script),
        "worker_script_sha256": worker_script_sha256,
        "runtime_identity_sha256": runtime_identity,
        "runtime_bindings": runtime_claim,
        "environment_sha256": _environment_sha256(environment),
        "working_directory": str(plan.root),
        "argument_contract": {
            "entry": "COORDINATOR_PRIVATE_WORKER",
            "option_order": [
                "--worker-claim",
                "--worker-claim-sha256",
                "--worker-plan",
                "--worker-plan-sha256",
            ],
            "worker_claim_path": worker_claim,
            "worker_claim_sha256_binding": "EXACT_LAUNCH_ARGUMENT",
            "worker_plan_path": worker_plan,
            "worker_plan_sha256": plan_sha256,
        },
        "job_contract": _worker_job_contract(claim_nonce=claim_nonce),
        "handle_contract": _worker_handle_contract(),
        "path_bindings": path_bindings,
        "evidence_reservations": evidence_reservations,
        "application_capacity": {
            "configured_budgets": dict(APPLICATION_CAPACITY_BUDGETS),
            "enforcement": "APPLICATION_PRE_OPERATION_CHECKS",
            "atomic_filesystem_capacity_enforcement": False,
        },
        "protected_reference_admission": (
            "DECLARED_PATHS_ARGUMENTS_ENVIRONMENT_HANDLES_AND_PLAN_REJECTED_BEFORE_PROCESS_CREATE"
        ),
    }
    claim |= _reduced_assurance_disclosures(process_tree_containment="UNPROVABLE")
    _require_no_protected_references(claim, stage="WORKER_CLAIM", root=plan.root)
    claim["claim_hmac_sha256"] = (
        hmac.new(
            launch_secret,
            _canonical_json_bytes(claim, maximum=MAX_WORKER_CLAIM_BYTES),
            hashlib.sha256,
        )
        .hexdigest()
        .upper()
    )
    return _canonical_json_bytes(claim, maximum=MAX_WORKER_CLAIM_BYTES)


def _record_command(
    layout: RunLayout,
    root: Path,
    index: int,
    result: CommandResult,
    *,
    child_output_reservation: Mapping[str, object] | None = None,
) -> dict[str, object]:
    if type(index) is not int or not 1 <= index <= MAX_GOVERNED_COMMANDS:
        _fail(
            "COMMAND_EVIDENCE_ORDINAL_INVALID",
            "The governed command evidence ordinal is outside its exact reservation.",
            stage="COMMAND_EVIDENCE",
        )
    invocation = result.invocation_identity
    job_evidence = result.job_evidence
    if (
        not isinstance(invocation, Mapping)
        or set(invocation) != {"argv", "environment", "executable", "working_directory"}
        or not isinstance(invocation.get("argv"), Mapping)
        or set(invocation["argv"])
        != {"argument_count", "canonical_bytes", "ordered_values", "sha256"}
        or not isinstance(invocation.get("environment"), Mapping)
        or set(invocation["environment"])
        != {"canonical_bytes", "entry_count", "ordered_entries", "sha256"}
        or not isinstance(invocation.get("executable"), Mapping)
        or set(invocation["executable"])
        != {
            "bytes",
            "content_sha256",
            "external_runtime_closure_identity",
            "file_index",
            "link_count",
            "path",
            "volume_serial",
        }
        or not isinstance(invocation.get("working_directory"), Mapping)
        or set(invocation["working_directory"]) != {"device", "inode", "path"}
        or not isinstance(job_evidence, Mapping)
        or set(job_evidence)
        != {
            "accounting",
            "atomic_assignment_configured",
            "cancellation_disposition",
            "final_empty_confirmed",
            "job_created",
            "queried_exact_limits",
            "root_membership_confirmed",
            "termination_disposition",
        }
        or job_evidence.get("job_created") is not True
        or job_evidence.get("atomic_assignment_configured") is not True
        or job_evidence.get("root_membership_confirmed") is not True
        or job_evidence.get("queried_exact_limits")
        != {
            "limit_flags": 0x00002000 | 0x00000008,
            "active_process_limit": MAX_ACTIVE_PROCESSES,
        }
        or job_evidence.get("final_empty_confirmed") is not result.process_tree_empty
    ):
        _fail(
            "COMMAND_IDENTITY_EVIDENCE_INVALID",
            "A governed command lost its exact invocation or Job evidence.",
            stage="COMMAND_EVIDENCE",
        )
    argv = invocation["argv"]
    ordered_values = argv.get("ordered_values")
    environment_identity = invocation["environment"]
    ordered_entries = environment_identity.get("ordered_entries")
    executable_identity = invocation["executable"]
    working_directory_identity = invocation["working_directory"]
    if (
        not isinstance(ordered_values, list)
        or not ordered_values
        or any(
            not isinstance(item, str)
            or not item
            or "\0" in item
            or any(ord(character) < 32 and character not in "\t\n\r" for character in item)
            for item in ordered_values
        )
        or type(argv.get("argument_count")) is not int
        or argv.get("argument_count") != len(ordered_values)
        or type(argv.get("canonical_bytes")) is not int
        or not isinstance(argv.get("sha256"), str)
        or not SHA256_PATTERN.fullmatch(str(argv["sha256"]))
    ):
        _fail(
            "COMMAND_ARGUMENT_IDENTITY_INVALID",
            "The governed command argument identity is invalid.",
            stage="COMMAND_EVIDENCE",
        )
    argv_payload = _canonical_json_bytes(
        ordered_values,
        maximum=MAX_JSON_EVIDENCE_BYTES,
    )
    if argv["canonical_bytes"] != len(argv_payload) or argv["sha256"] != _sha256(argv_payload):
        _fail(
            "COMMAND_ARGUMENT_IDENTITY_INVALID",
            "The governed command argument projection drifted.",
            stage="COMMAND_EVIDENCE",
        )
    if not isinstance(ordered_entries, list) or not ordered_entries:
        _fail(
            "COMMAND_ENVIRONMENT_IDENTITY_INVALID",
            "The governed command environment projection is invalid.",
            stage="COMMAND_EVIDENCE",
        )
    environment_names: list[str] = []
    for item in ordered_entries:
        if (
            not isinstance(item, dict)
            or set(item) != {"name", "value_sha256", "value_utf8_bytes"}
            or not isinstance(item.get("name"), str)
            or not item.get("name")
            or "=" in str(item["name"])
            or "\0" in str(item["name"])
            or type(item.get("value_utf8_bytes")) is not int
            or int(item["value_utf8_bytes"]) < 0
            or not isinstance(item.get("value_sha256"), str)
            or not SHA256_PATTERN.fullmatch(str(item["value_sha256"]))
        ):
            _fail(
                "COMMAND_ENVIRONMENT_IDENTITY_INVALID",
                "A governed command environment entry is invalid.",
                stage="COMMAND_EVIDENCE",
            )
        environment_names.append(str(item["name"]))
    if environment_names != sorted(
        set(environment_names),
        key=lambda name: (name.casefold(), name),
    ):
        _fail(
            "COMMAND_ENVIRONMENT_IDENTITY_INVALID",
            "The governed command environment projection is not exact and ordered.",
            stage="COMMAND_EVIDENCE",
        )
    environment_payload = _canonical_json_bytes(
        ordered_entries,
        maximum=MAX_JSON_EVIDENCE_BYTES,
    )
    if (
        type(environment_identity.get("entry_count")) is not int
        or environment_identity["entry_count"] != len(ordered_entries)
        or type(environment_identity.get("canonical_bytes")) is not int
        or environment_identity["canonical_bytes"] != len(environment_payload)
        or not isinstance(environment_identity.get("sha256"), str)
        or not SHA256_PATTERN.fullmatch(str(environment_identity["sha256"]))
        or environment_identity["sha256"] != _sha256(environment_payload)
    ):
        _fail(
            "COMMAND_ENVIRONMENT_IDENTITY_INVALID",
            "The governed command environment byte identity drifted.",
            stage="COMMAND_EVIDENCE",
        )
    executable_path = executable_identity.get("path")
    if (
        not isinstance(executable_path, str)
        or not Path(executable_path).is_absolute()
        or any(
            type(executable_identity.get(key)) is not int or int(executable_identity[key]) < minimum
            for key, minimum in (
                ("bytes", 1),
                ("volume_serial", 0),
                ("file_index", 0),
                ("link_count", 1),
            )
        )
        or (
            executable_identity.get("content_sha256")
            != "TRUSTED_HOST_GIT_CLOSURE__CONTENT_NOT_READ"
            and (
                not isinstance(executable_identity.get("content_sha256"), str)
                or not SHA256_PATTERN.fullmatch(str(executable_identity["content_sha256"]))
            )
        )
        or (
            executable_identity.get("content_sha256")
            == "TRUSTED_HOST_GIT_CLOSURE__CONTENT_NOT_READ"
        )
        is not (executable_identity.get("external_runtime_closure_identity") is not None)
    ):
        _fail(
            "COMMAND_EXECUTABLE_IDENTITY_INVALID",
            "The governed command executable identity is invalid.",
            stage="COMMAND_EVIDENCE",
        )
    working_directory_path = working_directory_identity.get("path")
    if (
        not isinstance(working_directory_path, str)
        or not Path(working_directory_path).is_absolute()
        or type(working_directory_identity.get("device")) is not int
        or int(working_directory_identity["device"]) < 0
        or type(working_directory_identity.get("inode")) is not int
        or int(working_directory_identity["inode"]) < 0
    ):
        _fail(
            "COMMAND_WORKING_DIRECTORY_IDENTITY_INVALID",
            "The governed command working-directory identity is invalid.",
            stage="COMMAND_EVIDENCE",
        )
    try:
        Path(os.path.abspath(working_directory_path)).relative_to(root)
    except ValueError:
        _fail(
            "COMMAND_WORKING_DIRECTORY_ESCAPE",
            "The governed command working directory escaped the run root.",
            stage="COMMAND_EVIDENCE",
        )
    accounting = job_evidence.get("accounting")
    if accounting is not None and (
        not isinstance(accounting, Mapping)
        or set(accounting)
        != {
            "active_processes",
            "total_descendants_created",
            "total_processes",
            "total_terminated_processes",
        }
        or any(
            isinstance(accounting.get(key), bool)
            or not isinstance(accounting.get(key), int)
            or int(accounting[key]) < 0
            for key in accounting
        )
        or accounting.get("active_processes") != result.active_processes_after
    ):
        _fail(
            "COMMAND_JOB_ACCOUNTING_INVALID",
            "A governed command has invalid descendant accounting evidence.",
            stage="COMMAND_EVIDENCE",
        )
    expected_cancellation_disposition = (
        "NOT_REQUESTED"
        if result.termination_reason is None
        else (
            "DEADLINE_TRIGGERED_TERMINATE_JOB"
            if result.termination_reason in {"TIMEOUT", "TIMEOUT_BEFORE_RESUME"}
            else "FAIL_CLOSED_TERMINATE_JOB"
        )
    )
    expected_termination_disposition = (
        "NATURAL_EXIT_AND_JOB_EMPTY"
        if result.termination_reason is None and result.active_processes_after == 0
        else (
            "TERMINATED_AND_JOB_EMPTY"
            if result.active_processes_after == 0
            else "TERMINATION_UNCERTAIN"
        )
    )
    if (
        job_evidence.get("cancellation_disposition") != expected_cancellation_disposition
        or job_evidence.get("termination_disposition") != expected_termination_disposition
        or not isinstance(job_evidence.get("final_empty_confirmed"), bool)
        or (
            accounting is not None
            and (
                accounting["total_processes"] < 1
                or accounting["total_descendants_created"] != accounting["total_processes"] - 1
                or accounting["active_processes"] > accounting["total_processes"]
                or accounting["total_terminated_processes"] > accounting["total_processes"]
                or (job_evidence["final_empty_confirmed"] and accounting["active_processes"] != 0)
            )
        )
        or (job_evidence["final_empty_confirmed"] and accounting is None)
    ):
        _fail(
            "COMMAND_JOB_EVIDENCE_INVALID",
            "A governed command Job disposition or accounting relation is invalid.",
            stage="COMMAND_EVIDENCE",
        )
    try:
        started_at = datetime.fromisoformat(str(result.started_at_utc).removesuffix("Z") + "+00:00")
        completed_at = datetime.fromisoformat(
            str(result.completed_at_utc).removesuffix("Z") + "+00:00"
        )
    except ValueError:
        _fail(
            "COMMAND_TIMING_EVIDENCE_INVALID",
            "A governed command has invalid UTC timing evidence.",
            stage="COMMAND_EVIDENCE",
        )
    if (
        not isinstance(result.started_at_utc, str)
        or not result.started_at_utc.endswith("Z")
        or not isinstance(result.completed_at_utc, str)
        or not result.completed_at_utc.endswith("Z")
        or completed_at < started_at
        or isinstance(result.elapsed_monotonic_milliseconds, bool)
        or not isinstance(result.elapsed_monotonic_milliseconds, int)
        or result.elapsed_monotonic_milliseconds < 0
        or isinstance(result.stage_budget_milliseconds, bool)
        or not isinstance(result.stage_budget_milliseconds, int)
        or not 0 < result.stage_budget_milliseconds <= MAX_COMMAND_SECONDS * 1_000
        or result.cancellation_grace_milliseconds != MAX_CLEANUP_GRACE_SECONDS * 1_000
        or result.terminal_evidence_grace_milliseconds != MAX_EVIDENCE_GRACE_SECONDS * 1_000
        or result.elapsed_monotonic_milliseconds
        > (
            result.stage_budget_milliseconds
            + result.cancellation_grace_milliseconds
            + result.terminal_evidence_grace_milliseconds
        )
    ):
        _fail(
            "COMMAND_TIMING_EVIDENCE_INVALID",
            "A governed command timing, budget, or grace contract drifted.",
            stage="COMMAND_EVIDENCE",
        )
    process_tree_containment = (
        "WINDOWS_JOB_OBJECT_ENFORCED" if _command_tree_proved_empty(result) else "UNPROVABLE"
    )
    invocation_projection = {
        "schema_version": "mrie.phase3d_command_invocation_projection.v1",
        "argv": ordered_values,
        "environment": ordered_entries,
    }
    invocation_projection_payload = _canonical_json_bytes(
        invocation_projection,
        maximum=MAX_JSON_EVIDENCE_BYTES * 4,
    )
    invocation_projection_path = layout.artifacts / f"command-{index:02d}-invocation.json"
    invocation_projection_sha256 = _write_new(
        invocation_projection_path,
        invocation_projection_payload,
        root,
        stage="COMMAND_EVIDENCE",
    )
    compact_invocation_identity = {
        "executable": dict(executable_identity),
        "working_directory": dict(working_directory_identity),
        "argv": {key: argv[key] for key in ("argument_count", "canonical_bytes", "sha256")},
        "environment": {
            key: environment_identity[key] for key in ("entry_count", "canonical_bytes", "sha256")
        },
        "projection": {
            "schema_version": "mrie.phase3d_command_invocation_projection.v1",
            "path": invocation_projection_path.relative_to(root).as_posix(),
            "bytes": len(invocation_projection_payload),
            "sha256": invocation_projection_sha256,
        },
    }
    command_evidence = result.evidence() | {
        "application_capacity": {
            "configured_budgets": dict(APPLICATION_CAPACITY_BUDGETS),
            "enforcement": "APPLICATION_PRE_OPERATION_CHECKS",
            "atomic_filesystem_capacity_enforcement": False,
        }
    }
    command_evidence["invocation_identity"] = compact_invocation_identity
    if child_output_reservation is not None:
        command_evidence["child_output_reservation"] = dict(child_output_reservation)
    command_evidence |= _reduced_assurance_disclosures(
        process_tree_containment=process_tree_containment
    )
    evidence = _canonical_json_bytes(command_evidence, maximum=MAX_JSON_EVIDENCE_BYTES)
    path = layout.artifacts / f"command-{index:02d}.json"
    digest = _write_new(path, evidence, root, stage="COMMAND_EVIDENCE")
    reference: dict[str, object] = {
        "path": path.relative_to(root).as_posix(),
        "bytes": len(evidence),
        "sha256": digest,
        "application_capacity": command_evidence["application_capacity"],
    }
    reference |= _reduced_assurance_disclosures(process_tree_containment=process_tree_containment)
    return reference


def _parse_worker_result(plan: ReproductionPlan) -> dict[str, object]:
    path = plan.layout.artifacts / "worker-result.json"
    return _load_canonical_object(
        _read_direct_file(path, plan.root, maximum=MAX_WORKER_RESULT_BYTES, stage="WORKER_RESULT"),
        maximum=MAX_WORKER_RESULT_BYTES,
        stage="WORKER_RESULT",
    )


def _validate_candidate_evidence(
    plan: ReproductionPlan,
    result: Mapping[str, object],
    *,
    monotonic_deadline: float,
) -> dict[str, object]:
    marker_path = plan.layout.artifacts / "candidate-complete.json"
    marker_payload = _read_direct_file(
        marker_path,
        plan.root,
        maximum=MAX_JSON_EVIDENCE_BYTES,
        stage="WORKER_RESULT",
    )
    if _sha256(marker_payload) != result.get("candidate_marker_sha256"):
        _fail(
            "CANDIDATE_MARKER_MISMATCH",
            "The candidate-complete marker drifted.",
            stage="WORKER_RESULT",
        )
    marker = _load_canonical_object(
        marker_payload,
        maximum=MAX_JSON_EVIDENCE_BYTES,
        stage="WORKER_RESULT",
    )
    if (
        set(marker)
        != {
            "application_capacity",
            "plan_nonce",
            "record_count",
            "reference_inventory_after",
            "reference_inventory_before",
            "schema_version",
            "snapshot_id",
            "synthetic_fixture_binding",
            "synthetic_fixture_member_manifest",
            "verification",
            "worker_claim_sha256",
        }
        | REDUCED_ASSURANCE_DISCLOSURE_KEYS
    ):
        _fail(
            "CANDIDATE_MARKER_INVALID",
            "The candidate marker schema is invalid.",
            stage="WORKER_RESULT",
        )
    _validate_reduced_assurance_disclosures(
        marker,
        process_tree_containment="UNPROVABLE",
        stage="WORKER_RESULT",
    )
    _validate_synthetic_fixture_binding(
        marker.get("synthetic_fixture_binding"),
        stage="WORKER_RESULT",
    )
    _validate_synthetic_fixture_member_manifest(
        marker.get("synthetic_fixture_member_manifest"),
        stage="WORKER_RESULT",
    )
    if (
        marker.get("schema_version") != "mrie.phase3d_candidate_complete.v1"
        or marker.get("plan_nonce") != result.get("plan_nonce")
        or marker.get("snapshot_id") != result.get("candidate_snapshot_id")
        or type(marker.get("record_count")) is not int
        or marker.get("record_count") != SYNTHETIC_RECORD_COUNT
        or marker.get("worker_claim_sha256") != result.get("worker_claim_sha256")
        or marker.get("synthetic_fixture_binding") != result.get("synthetic_fixture_binding")
        or marker.get("synthetic_fixture_member_manifest")
        != result.get("synthetic_fixture_member_manifest")
        or marker.get("application_capacity")
        != {
            "configured_budgets": dict(APPLICATION_CAPACITY_BUDGETS),
            "enforcement": "APPLICATION_PRE_OPERATION_CHECKS",
            "atomic_filesystem_capacity_enforcement": False,
        }
    ):
        _fail(
            "CANDIDATE_MARKER_INVALID",
            "The candidate marker binding is invalid.",
            stage="WORKER_RESULT",
        )
    verification = marker.get("verification")
    if (
        not isinstance(verification, dict)
        or set(verification)
        != {"findings", "partition_count", "record_count", "snapshot_id", "status"}
        or verification.get("status") != "SYNTHETIC_SNAPSHOT_VERIFIED"
        or type(verification.get("record_count")) is not int
        or verification.get("record_count") != SYNTHETIC_RECORD_COUNT
        or verification.get("snapshot_id") != marker.get("snapshot_id")
        or type(verification.get("partition_count")) is not int
        or verification.get("partition_count") != 1
        or verification.get("findings") != []
    ):
        _fail(
            "CANDIDATE_MARKER_INVALID",
            "The candidate verification marker is invalid.",
            stage="WORKER_RESULT",
        )
    expected_raw_members = [
        {
            "path": PurePosixPath(str(member["path"]))
            .relative_to(PurePosixPath("data/raw/synthetic"))
            .as_posix(),
            "bytes": int(member["bytes"]),
            "sha256": str(member["sha256"]),
        }
        for member in SYNTHETIC_FIXTURE_FROZEN_MEMBERS
    ]
    expected_raw_inventory = {
        "file_count": len(expected_raw_members),
        "total_bytes": sum(int(member["bytes"]) for member in expected_raw_members),
        "sha256": _sha256(
            _canonical_json_bytes(
                expected_raw_members,
                maximum=MAX_INVENTORY_PROJECTION_BYTES,
            )
        ),
    }
    for reference_key in ("reference_inventory_before", "reference_inventory_after"):
        reference = marker.get(reference_key)
        if not isinstance(reference, dict) or set(reference) != {"accepted", "raw"}:
            _fail(
                "CANDIDATE_MARKER_INVALID",
                "A reference inventory is invalid.",
                stage="WORKER_RESULT",
            )
        accepted_inventory = _validate_inventory_shape(
            reference.get("accepted"), stage="WORKER_RESULT"
        )
        raw_inventory = _validate_inventory_shape(reference.get("raw"), stage="WORKER_RESULT")
        if (
            raw_inventory != expected_raw_inventory
            or accepted_inventory["file_count"] != 4
            or accepted_inventory["total_bytes"] <= 0
        ):
            _fail(
                "CANDIDATE_MARKER_INVALID",
                "A reference inventory is vacuous or drifted from the frozen fixture.",
                stage="WORKER_RESULT",
            )
    if marker.get("reference_inventory_before") != marker.get("reference_inventory_after"):
        _fail(
            "CANDIDATE_MARKER_INVALID", "Reference fixture evidence changed.", stage="WORKER_RESULT"
        )
    snapshot_id = str(marker["snapshot_id"])
    accepted_root = plan.layout.fixtures / "project/data/silver/accepted"
    accepted_snapshot = accepted_root / snapshot_id
    accepted_files, accepted_directories, accepted_root_identity = _capture_direct_tree(
        accepted_root,
        plan.root,
        monotonic_deadline=monotonic_deadline,
        max_members=MAX_ARCHIVE_MEMBERS,
        stage="WORKER_RESULT",
    )
    accepted_snapshot_relative = PurePosixPath(snapshot_id)
    accepted_file_relatives = {
        PurePosixPath(path.relative_to(accepted_root).as_posix())
        for path, _payload in accepted_files
    }
    accepted_directory_relatives = {
        PurePosixPath(path.relative_to(accepted_root).as_posix()) for path in accepted_directories
    }
    if (
        accepted_snapshot_relative not in accepted_directory_relatives
        or any(
            accepted_snapshot_relative not in relative.parents
            for relative in accepted_file_relatives
        )
        or any(
            relative != accepted_snapshot_relative
            and accepted_snapshot_relative not in relative.parents
            for relative in accepted_directory_relatives
        )
    ):
        _fail(
            "CANDIDATE_ACCEPTED_NAMESPACE_INVALID",
            "The accepted-reference root is not the exact authenticated snapshot subtree.",
            stage="WORKER_RESULT",
        )
    _require_same_directory(accepted_root, accepted_root_identity, stage="WORKER_RESULT")
    observed_accepted = _tree_inventory(
        accepted_snapshot,
        plan.root,
        monotonic_deadline=monotonic_deadline,
    )
    accepted_reference = marker.get("reference_inventory_after")
    if not isinstance(accepted_reference, dict):
        _fail(
            "CANDIDATE_MARKER_INVALID",
            "The accepted reference inventory is unavailable.",
            stage="WORKER_RESULT",
        )
    expected_accepted = _validate_inventory_shape(
        accepted_reference.get("accepted"), stage="WORKER_RESULT"
    )
    if observed_accepted != expected_accepted:
        _fail(
            "CANDIDATE_ACCEPTED_INVENTORY_MISMATCH",
            "The accepted-reference inventory drifted from authenticated worker evidence.",
            stage="WORKER_RESULT",
        )
    observed_accepted_capacity = _streaming_tree_inventory(
        accepted_root,
        plan.root,
        monotonic_deadline=monotonic_deadline,
        stage="WORKER_RESULT",
    )
    observed_output = _tree_inventory(
        plan.layout.output,
        plan.root,
        monotonic_deadline=monotonic_deadline,
    )
    expected_output = _validate_inventory_shape(
        result.get("candidate_output_inventory"),
        stage="WORKER_RESULT",
    )
    if observed_output != expected_output:
        _fail(
            "CANDIDATE_OUTPUT_MISMATCH",
            "The candidate output inventory drifted.",
            stage="WORKER_RESULT",
        )
    observed_capacity = _streaming_tree_inventory(
        plan.layout.output,
        plan.root,
        monotonic_deadline=monotonic_deadline,
        stage="WORKER_RESULT",
    )
    expected_capacity = _validate_capacity_inventory_shape(
        result.get("candidate_output_capacity"),
        stage="WORKER_RESULT",
    )
    if observed_capacity != expected_capacity:
        _fail(
            "CANDIDATE_CAPACITY_INVENTORY_MISMATCH",
            "The candidate capacity inventory drifted.",
            stage="WORKER_RESULT",
        )
    _directory_identity(plan.layout.output / snapshot_id, stage="WORKER_RESULT")
    if plan.transaction is None:
        _fail(
            "EVIDENCE_TRANSACTION_REQUIRED",
            "Candidate evidence requires its durable transaction.",
            stage="WORKER_RESULT",
            cleanup_safe=False,
        )
    _bind_validated_candidate_expectations(
        plan.transaction,
        snapshot_id=snapshot_id,
        accepted_inventory=observed_accepted,
        accepted_capacity=observed_accepted_capacity,
        output_inventory=observed_output,
        output_capacity=observed_capacity,
    )
    return observed_output


def _extract_git_archive(
    archive: Path,
    destination: Path,
    root: Path,
    *,
    monotonic_deadline: float,
) -> tuple[dict[str, object], DirectoryIdentity]:
    """Prove the full archive while materializing only the reduced build projection."""
    _, destination_identity = _create_owned_directory(destination.parent, destination.name)
    total = 0
    count = 0
    observed_paths: set[str] = set()
    selected_members: list[dict[str, object]] = []
    selected_paths: set[str] = set()
    digest = hashlib.sha256()
    archive_handle: BinaryIO | None = None
    try:
        with _defer_sigint_during_native_transition():
            archive_handle, archive_before = _open_bound_file(
                archive,
                root,
                maximum=MAX_SOURCE_ARCHIVE_BYTES,
                stage="SOURCE_SNAPSHOT",
            )
        archive_open = os.fstat(archive_handle.fileno())
        expected_archive_identity = (
            archive_before.st_dev,
            archive_before.st_ino,
            archive_before.st_size,
            archive_before.st_mtime_ns,
        )
        observed_open_identity = (
            archive_open.st_dev,
            archive_open.st_ino,
            archive_open.st_size,
            archive_open.st_mtime_ns,
        )
        if expected_archive_identity != observed_open_identity:
            archive_handle.close()
            archive_handle = None
            _fail(
                "SOURCE_ARCHIVE_IDENTITY_DRIFT",
                "The exact source archive changed before it was opened.",
                stage="SOURCE_SNAPSHOT",
            )
        bundle = tarfile.open(fileobj=archive_handle, mode="r:")  # noqa: SIM115
    except ReproductionError:
        if archive_handle is not None:
            with contextlib.suppress(OSError):
                archive_handle.close()
        raise
    except (OSError, tarfile.TarError):
        if archive_handle is not None:
            with contextlib.suppress(OSError):
                archive_handle.close()
        _fail(
            "SOURCE_ARCHIVE_INVALID",
            "The exact source archive is invalid.",
            stage="SOURCE_SNAPSHOT",
        )
    except BaseException:
        if archive_handle is not None:
            with _defer_sigint_during_native_transition(), contextlib.suppress(OSError):
                archive_handle.close()
        raise
    if archive_handle is None:
        _fail(
            "SOURCE_ARCHIVE_INVALID",
            "The exact source archive handle is unavailable.",
            stage="SOURCE_SNAPSHOT",
        )
    with archive_handle, bundle:
        for member in bundle:
            _remaining_seconds(monotonic_deadline, stage="SOURCE_SNAPSHOT")
            count += 1
            if count > MAX_ARCHIVE_MEMBERS:
                _fail(
                    "SOURCE_ARCHIVE_TOO_LARGE",
                    "The source archive has too many members.",
                    stage="SOURCE_SNAPSHOT",
                )
            relative = _windows_safe_archive_relative(
                member.name,
                is_directory=member.isdir(),
                reason_code="SOURCE_ARCHIVE_PATH_REJECTED",
                subject="source archive",
                stage="SOURCE_SNAPSHOT",
            )
            relative_text = relative.as_posix()
            folded_relative = relative_text.casefold()
            if folded_relative in observed_paths:
                _fail(
                    "SOURCE_ARCHIVE_DUPLICATE",
                    "The source archive contains a duplicate path.",
                    stage="SOURCE_SNAPSHOT",
                )
            observed_paths.add(folded_relative)
            target = destination.joinpath(*relative.parts)
            if member.isdir():
                continue
            if not member.isfile() or member.size < 0:
                _fail(
                    "SOURCE_ARCHIVE_MEMBER_REJECTED",
                    "The source archive contains a non-regular member.",
                    stage="SOURCE_SNAPSHOT",
                )
            total += member.size
            if total > MAX_SOURCE_ARCHIVE_BYTES:
                _fail(
                    "SOURCE_ARCHIVE_TOO_LARGE",
                    "The source archive exceeds its byte bound.",
                    stage="SOURCE_SNAPSHOT",
                )
            source = bundle.extractfile(member)
            if source is None:
                _fail(
                    "SOURCE_ARCHIVE_READ_FAILED",
                    "An archive member could not be read.",
                    stage="SOURCE_SNAPSHOT",
                )
            _remaining_seconds(monotonic_deadline, stage="SOURCE_SNAPSHOT")
            payload = source.read(member.size + 1)
            if len(payload) != member.size:
                _fail(
                    "SOURCE_ARCHIVE_READ_FAILED",
                    "An archive member size drifted.",
                    stage="SOURCE_SNAPSHOT",
                )
            digest.update(relative_text.encode("utf-8") + b"\0")
            digest.update(hashlib.sha256(payload).digest())
            reduced_relative = relative_text.removeprefix("src/")
            if (
                relative_text.startswith("src/")
                and reduced_relative in REDUCED_WORKER_MODULE_MEMBERS
            ):
                transformed = _transform_reduced_worker_member(reduced_relative, payload)
                _create_directories(destination, relative.parent)
                _write_new(target, transformed, root, stage="SOURCE_SNAPSHOT")
                selected_paths.add(reduced_relative)
                selected_members.append(
                    {
                        "path": relative_text,
                        "bytes": len(transformed),
                        "sha256": _sha256(transformed),
                        "source_bytes": len(payload),
                        "source_sha256": _sha256(payload),
                    }
                )
            _remaining_seconds(monotonic_deadline, stage="SOURCE_SNAPSHOT")
        try:
            archive_final_open = os.fstat(archive_handle.fileno())
            archive_after = archive.lstat()
        except OSError:
            _fail(
                "SOURCE_ARCHIVE_IDENTITY_DRIFT",
                "The exact source archive identity became unavailable.",
                stage="SOURCE_SNAPSHOT",
            )
        final_open_identity = (
            archive_final_open.st_dev,
            archive_final_open.st_ino,
            archive_final_open.st_size,
            archive_final_open.st_mtime_ns,
        )
        final_path_identity = (
            archive_after.st_dev,
            archive_after.st_ino,
            archive_after.st_size,
            archive_after.st_mtime_ns,
        )
        if (
            _is_reparse(archive_after)
            or archive_after.st_nlink != 1
            or expected_archive_identity != final_open_identity
            or expected_archive_identity != final_path_identity
        ):
            _fail(
                "SOURCE_ARCHIVE_IDENTITY_DRIFT",
                "The exact source archive changed during extraction.",
                stage="SOURCE_SNAPSHOT",
            )
    if selected_paths != REDUCED_WORKER_MODULE_MEMBERS:
        _fail(
            "REDUCED_SOURCE_PROJECTION_INCOMPLETE",
            "The exact Git archive did not contain the complete reduced source allowlist.",
            stage="SOURCE_SNAPSHOT",
        )
    _write_new(
        destination / "pyproject.toml",
        REDUCED_BUILD_PYPROJECT,
        root,
        stage="SOURCE_SNAPSHOT",
    )
    selected_members.append(
        {
            "path": "pyproject.toml",
            "bytes": len(REDUCED_BUILD_PYPROJECT),
            "sha256": _sha256(REDUCED_BUILD_PYPROJECT),
            "source_bytes": 0,
            "source_sha256": "SYNTHETIC_REDUCED_BUILD_METADATA",
        }
    )
    selected_members.sort(key=lambda item: str(item["path"]))
    selected_payload = _canonical_json_bytes(
        selected_members,
        maximum=MAX_INVENTORY_PROJECTION_BYTES,
    )
    executable_inventory = _assert_synthetic_inventory_has_no_provider_or_remote_identity(
        destination,
        root,
        monotonic_deadline=monotonic_deadline,
    )
    return (
        {
            "status": "FULL_GIT_ARCHIVE_PROVENANCE_REDUCED_BUILD_PROJECTION",
            "full_archive_role": "NON_EXECUTABLE_PROVENANCE_ONLY",
            "full_archive_member_count": count,
            "full_archive_total_bytes": total,
            "full_archive_projection_sha256": digest.hexdigest().upper(),
            "materialized_member_count": len(selected_members),
            "materialized_members": selected_members,
            "materialized_inventory_sha256": _sha256(selected_payload),
            "executable_inventory": executable_inventory,
        },
        destination_identity,
    )


def _archive_source_commit(
    plan: ReproductionPlan,
    command_refs: list[dict[str, object]],
    *,
    commit: str,
    monotonic_deadline: float,
    process_tree_safety: ProcessTreeSafety,
) -> tuple[Path, DirectoryIdentity, str, dict[str, object]]:
    if not GIT_COMMIT_PATTERN.fullmatch(commit):
        _fail(
            "SOURCE_COMMIT_INVALID",
            "The source commit identity is not canonical.",
            stage="SOURCE_SNAPSHOT",
        )
    child = _create_directories(
        plan.layout.scratch,
        PurePosixPath("children/child-000"),
    )
    work = _create_directories(child, PurePosixPath("work"))
    temp = _create_directories(child, PurePosixPath("temp"))
    _create_directories(child, PurePosixPath("capture"))
    archive = work / "source.tar"
    source = plan.layout.scratch / "source"
    _assert_no_reparse_chain(plan.root, archive, leaf_may_be_absent=True)
    if os.path.lexists(archive):
        _fail(
            "OUTPUT_COLLISION",
            "The governed source-archive output already exists.",
            stage="SOURCE_SNAPSHOT",
        )
    global_config = temp / "git-global.conf"
    _write_new(global_config, b"", plan.root, stage="SOURCE_SNAPSHOT")
    environment = _scrubbed_environment(temp)
    environment["GIT_CONFIG_GLOBAL"] = str(global_config)
    child_reservation = _reserve_child_output_namespace(
        "git-archive-000",
        **CHILD_OUTPUT_RESERVATIONS["git-archive-000"],
        stage="SOURCE_SNAPSHOT",
    )
    result = _run_tracked_job(
        _governed_git_arguments(
            plan.root,
            "archive",
            "--format=tar",
            f"--output={archive}",
            commit,
        ),
        cwd=plan.root,
        environment=environment,
        timeout_seconds=_remaining_seconds(
            monotonic_deadline,
            stage="SOURCE_SNAPSHOT",
            cap=60,
        ),
        process_tree_safety=process_tree_safety,
    )
    observed_archive_bytes = 0
    observed_archive_files = 0
    if os.path.lexists(archive):
        archive_details = archive.lstat()
        if _is_reparse(archive_details) or not stat.S_ISREG(archive_details.st_mode):
            _fail(
                "SOURCE_ARCHIVE_OUTPUT_INVALID",
                "The governed Git child produced a non-regular archive output.",
                stage="SOURCE_SNAPSHOT",
                cleanup_safe=_command_tree_proved_empty(result),
            )
        observed_archive_files = 1
        observed_archive_bytes = archive_details.st_size
    child_reconciliation = _reconcile_child_output_namespace(
        "git-archive-000",
        child_reservation,
        {
            "file_count": observed_archive_files,
            "directory_count": 0,
            "total_bytes": observed_archive_bytes,
        },
        stage="SOURCE_SNAPSHOT",
    )
    command_refs.append(
        _record_command(
            plan.layout,
            plan.root,
            len(command_refs) + 1,
            result,
            child_output_reservation=child_reconciliation,
        )
    )
    if (
        result.exit_code != 0
        or result.termination_reason is not None
        or not result.process_tree_empty
    ):
        _fail(
            "SOURCE_ARCHIVE_FAILED",
            "The exact committed source snapshot failed.",
            stage="SOURCE_SNAPSHOT",
            cleanup_safe=_command_tree_proved_empty(result),
        )
    source_projection, source_identity = _extract_git_archive(
        archive,
        source,
        plan.root,
        monotonic_deadline=monotonic_deadline,
    )
    archive_payload = _read_direct_file(
        archive,
        plan.root,
        maximum=MAX_SOURCE_ARCHIVE_BYTES,
        stage="SOURCE_SNAPSHOT",
    )
    _register_validated_child_file(
        archive,
        archive_payload,
        stage="SOURCE_SNAPSHOT",
    )
    source_sha256 = source_projection.get("materialized_inventory_sha256")
    if not isinstance(source_sha256, str) or not SHA256_PATTERN.fullmatch(source_sha256):
        _fail(
            "REDUCED_SOURCE_PROJECTION_INVALID",
            "The reduced source projection hash is invalid.",
            stage="SOURCE_SNAPSHOT",
        )
    return source, source_identity, source_sha256, source_projection


def _transform_reduced_worker_member(relative_text: str, payload: bytes) -> bytes:
    """Apply one identity-bound structural synthetic-only source transform."""
    contract = REDUCED_WORKER_SOURCE_TRANSFORMS.get(relative_text)
    if contract is None:
        return payload
    if len(payload) != contract["bytes"] or _sha256(payload) != contract["sha256"]:
        _fail(
            "REDUCED_WORKER_TRANSFORM_SOURCE_DRIFT",
            "An identity-bound reduced-profile transform source drifted.",
            stage="RUNTIME",
        )
    if contract.get("transform") == "REMOVE_SETTINGS_RUNTIME_IMPORT":
        needle = b"from mrie.settings import Settings\n"
        if payload.count(needle) != 1:
            _fail(
                "REDUCED_WORKER_TRANSFORM_TARGET_DRIFT",
                "The reduced publish settings import was not structurally singular.",
                stage="RUNTIME",
            )
        transformed = payload.replace(needle, b"")
        try:
            ast.parse(transformed, filename=relative_text)
        except (SyntaxError, UnicodeDecodeError):
            _fail(
                "REDUCED_WORKER_TRANSFORM_OUTPUT_INVALID",
                "The reduced publish transform produced invalid source.",
                stage="RUNTIME",
            )
        return transformed
    if contract.get("transform") == "SYNTHETIC_SOURCE_PACKAGE_EXPORTS":
        transformed = b'''"""Reduced synthetic-only MRIE source exports."""\n\nfrom mrie.sources.models import HistoryRequest, SourceManifest, SourceRecord\nfrom mrie.sources.universe import (\n    CORE_UNIVERSE_SHA256,\n    CORE_UNIVERSE_SYMBOLS,\n    CORE_UNIVERSE_VERSION_ID,\n    validate_ordered_core_universe,\n)\n\n__all__ = [\n    "CORE_UNIVERSE_SHA256",\n    "CORE_UNIVERSE_SYMBOLS",\n    "CORE_UNIVERSE_VERSION_ID",\n    "HistoryRequest",\n    "SourceManifest",\n    "SourceRecord",\n    "validate_ordered_core_universe",\n]\n'''
        try:
            ast.parse(transformed, filename=relative_text)
        except (SyntaxError, UnicodeDecodeError):
            _fail(
                "REDUCED_WORKER_TRANSFORM_OUTPUT_INVALID",
                "The reduced-profile synthetic package transform produced invalid source.",
                stage="RUNTIME",
            )
        return transformed
    if contract.get("transform") == "SYNTHETIC_MANIFEST_TYPES":
        incremental_import = b"""from mrie.sources.incremental_acquisition import (\n    IncrementalAcquisitionMode,\n    IncrementalAcquisitionPlan,\n)\n"""
        security_import = b"from mrie.sources.security import safe_request_identity\n"
        remote_constants = b"""_SOURCE_HOSTS: Final[tuple[str, ...]] = ("query2.finance.yahoo.com",)\n_SOURCE_PATH_PREFIXES: Final[tuple[str, ...]] = ("/v8/finance/chart/",)\n"""
        request_start = b"class YFinanceRequestManifest(_FrozenManifestModel):\n"
        request_end = b"class RunValidationSummary(_FrozenManifestModel):\n"
        if (
            payload.count(incremental_import) != 1
            or payload.count(security_import) != 1
            or payload.count(remote_constants) != 1
            or payload.count(request_start) != 1
            or payload.count(request_end) != 1
        ):
            _fail(
                "REDUCED_WORKER_TRANSFORM_TARGET_DRIFT",
                "The provider-bearing manifest source shape drifted.",
                stage="RUNTIME",
            )
        transformed = payload.replace(incremental_import, b"").replace(security_import, b"")
        transformed = transformed.replace(remote_constants, b"")
        start = transformed.index(request_start)
        end = transformed.index(request_end)
        safe_types = b'''class IncrementalAcquisitionMode:\n    """Synthetic-only compatibility tokens; no acquisition action exists."""\n\n    REHEARSE: Final[str] = "REHEARSE"\n    RUN: Final[str] = "RUN"\n\n\nclass IncrementalAcquisitionPlan(_FrozenManifestModel):\n    """Non-executable synthetic compatibility schema."""\n\n    schema_version: Literal["mrie.synthetic_incremental_plan_placeholder.v1"] = (\n        "mrie.synthetic_incremental_plan_placeholder.v1"\n    )\n    plan_manifest_id: Identifier\n\n\nclass YFinanceRequestManifest(_FrozenManifestModel):\n    """Synthetic document identity retained under the historical type name."""\n\n    schema_version: Literal["mrie.synthetic_request_manifest.v1"] = (\n        "mrie.synthetic_request_manifest.v1"\n    )\n    contract_version: Literal["mrie.contracts.v1"] = "mrie.contracts.v1"\n    request_manifest_id: Identifier\n    run_id: Identifier\n    source_kind: Literal["SYNTHETIC_FIXTURE"] = "SYNTHETIC_FIXTURE"\n    transport: Literal["NONE"] = "NONE"\n    remote_identity: Literal["NOT_APPLICABLE"] = "NOT_APPLICABLE"\n    symbol: str\n    start: date\n    end: date\n    requested_at: UtcDateTime\n    created_at: UtcDateTime\n\n\n'''
        transformed = transformed[:start] + safe_types + transformed[end:]
        try:
            syntax = ast.parse(transformed, filename=relative_text)
        except (SyntaxError, UnicodeDecodeError):
            _fail(
                "REDUCED_WORKER_TRANSFORM_OUTPUT_INVALID",
                "The synthetic-only manifest transform produced invalid source.",
                stage="RUNTIME",
            )
        imports: set[str] = set()
        for node in ast.walk(syntax):
            if isinstance(node, ast.Import):
                imports.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                imports.add("." * node.level + (node.module or ""))
        unsafe_anchors = (
            b"fetch_governed",
            b"query2.finance.yahoo.com",
            b"mrie.sources.incremental_acquisition",
            b"mrie.sources.security",
            REMOTE_URL_SEPARATOR,
        )
        if any(anchor in transformed for anchor in unsafe_anchors) or any(
            name.lstrip(".") == prefix or name.lstrip(".").startswith(prefix + ".")
            for name in imports
            for prefix in REDUCED_WORKER_NETWORK_IMPORT_PREFIXES
        ):
            _fail(
                "REDUCED_WORKER_PROVIDER_ACTION_RETAINED",
                "The synthetic-only manifest transform retained provider or transport code.",
                stage="RUNTIME",
            )
        return transformed
    if contract.get("transform") == "FROZEN_SYNTHETIC_CALENDAR":
        transformed = b'''"""Frozen synthetic-only five-session calendar."""\n\nfrom __future__ import annotations\n\nfrom dataclasses import dataclass\nfrom datetime import UTC, date, datetime\nfrom typing import Final\n\nXNYS_CALENDAR_VERSION_ID: Final = "mrie.calendar.xnys.exchange_calendars.4.13.2.v1"\n_FROZEN_DATES: Final = tuple(date(2026, 8, day) for day in (24, 25, 26, 27, 28))\n\nclass TradingCalendarError(ValueError):\n    pass\n\n@dataclass(frozen=True, slots=True)\nclass XNYSSession:\n    session_date: date\n    open_time: datetime\n    close_time: datetime\n    is_early_close: bool\n    calendar_version_id: str = XNYS_CALENDAR_VERSION_ID\n\ndef _session(day: date) -> XNYSSession:\n    return XNYSSession(\n        session_date=day,\n        open_time=datetime(day.year, day.month, day.day, 13, 30, tzinfo=UTC),\n        close_time=datetime(day.year, day.month, day.day, 20, 0, tzinfo=UTC),\n        is_early_close=False,\n    )\n\ndef xnys_sessions(start: date, end: date, *, _calendar: object | None = None) -> tuple[XNYSSession, ...]:\n    if _calendar is not None or type(start) is not date or type(end) is not date or start > end:\n        raise TradingCalendarError("The synthetic calendar request is invalid.")\n    selected = tuple(day for day in _FROZEN_DATES if start <= day <= end)\n    if not selected or selected[0] != start or selected[-1] != end:\n        raise TradingCalendarError("The request escaped the frozen synthetic calendar.")\n    return tuple(_session(day) for day in selected)\n\ndef validate_complete_xnys_history(\n    observed_session_dates: object,\n    *,\n    start: date,\n    end: date,\n    minimum_sessions: int = 400,\n    _calendar: object | None = None,\n) -> tuple[XNYSSession, ...]:\n    if type(observed_session_dates) is not tuple or type(minimum_sessions) is not int:\n        raise TradingCalendarError("Synthetic session inputs are invalid.")\n    expected = xnys_sessions(start, end, _calendar=_calendar)\n    if len(expected) < minimum_sessions or observed_session_dates != tuple(\n        item.session_date for item in expected\n    ):\n        raise TradingCalendarError("Synthetic sessions do not match the frozen window.")\n    return expected\n'''
        try:
            ast.parse(transformed, filename=relative_text)
        except (SyntaxError, UnicodeDecodeError):
            _fail(
                "REDUCED_WORKER_TRANSFORM_OUTPUT_INVALID",
                "The reduced-profile synthetic calendar transform produced invalid source.",
                stage="RUNTIME",
            )
        return transformed
    if contract.get("transform") != "SYNTHETIC_ENDPOINT_IDENTITY":
        _fail(
            "REDUCED_WORKER_TRANSFORM_TARGET_DRIFT",
            "The reduced-profile transform kind is invalid.",
            stage="RUNTIME",
        )
    try:
        syntax = ast.parse(payload, filename=relative_text)
    except (SyntaxError, UnicodeDecodeError):
        _fail(
            "REDUCED_WORKER_TRANSFORM_SOURCE_INVALID",
            "An identity-bound reduced-profile transform source is invalid.",
            stage="RUNTIME",
        )
    functions = [
        node
        for node in syntax.body
        if isinstance(node, ast.FunctionDef) and node.name == contract["function"]
    ]
    if len(functions) != 1:
        _fail(
            "REDUCED_WORKER_TRANSFORM_TARGET_DRIFT",
            "The reduced-profile transform function identity drifted.",
            stage="RUNTIME",
        )
    targets = [
        node.value
        for node in ast.walk(functions[0])
        if isinstance(node, ast.Return)
        and isinstance(node.value, ast.JoinedStr)
        and any(
            isinstance(part, ast.Constant)
            and isinstance(part.value, str)
            and REMOTE_URL_SEPARATOR.decode("ascii") in part.value
            for part in node.value.values
        )
    ]
    if len(targets) != 1:
        _fail(
            "REDUCED_WORKER_TRANSFORM_TARGET_DRIFT",
            "The reduced-profile remote endpoint expression was not structurally singular.",
            stage="RUNTIME",
        )
    target = targets[0]
    if (
        target.end_lineno is None
        or target.end_col_offset is None
        or target.lineno != target.end_lineno
        or [
            part.id
            for part in target.values
            if isinstance(part, ast.FormattedValue) and isinstance(part.value, ast.Name)
        ]
        != ["symbol"]
    ):
        _fail(
            "REDUCED_WORKER_TRANSFORM_TARGET_DRIFT",
            "The reduced-profile endpoint expression shape drifted.",
            stage="RUNTIME",
        )
    source_lines = payload.splitlines(keepends=True)
    start = sum(len(line) for line in source_lines[: target.lineno - 1]) + target.col_offset
    end = sum(len(line) for line in source_lines[: target.end_lineno - 1]) + target.end_col_offset
    transformed = payload[:start] + b'f"SYNTHETIC_DOCUMENT_ID/{symbol}"' + payload[end:]
    try:
        ast.parse(transformed, filename=relative_text)
    except (SyntaxError, UnicodeDecodeError):
        _fail(
            "REDUCED_WORKER_TRANSFORM_OUTPUT_INVALID",
            "The reduced-profile synthetic transform produced invalid source.",
            stage="RUNTIME",
        )
    if REMOTE_URL_SEPARATOR in transformed:
        _fail(
            "REDUCED_WORKER_REMOTE_URL_REJECTED",
            "The reduced-profile transformed module retains a remote URL expression.",
            stage="RUNTIME",
        )
    return transformed


def _extract_project_wheel(
    payload: bytes,
    destination: Path,
    root: Path,
    *,
    reduced_source: Path,
    monotonic_deadline: float,
) -> tuple[dict[str, object], DirectoryIdentity]:
    """Extract only the exact reduced-profile module closure from the full provenance wheel."""
    total = 0
    count = 0
    observed_paths: set[str] = set()
    wheel_metadata: list[bytes] = []
    extracted_members: list[dict[str, object]] = []
    complete_import_inventory: list[dict[str, object]] = []
    observed_reduced_members: set[str] = set()
    try:
        bundle = zipfile.ZipFile(io.BytesIO(payload), mode="r")
    except (OSError, zipfile.BadZipFile):
        _fail("PROJECT_WHEEL_INVALID", "The project wheel is invalid.", stage="RUNTIME")
    with bundle:
        for member in bundle.infolist():
            _remaining_seconds(monotonic_deadline, stage="RUNTIME")
            count += 1
            if count > MAX_ARCHIVE_MEMBERS:
                _fail(
                    "PROJECT_WHEEL_TOO_LARGE",
                    "The project wheel has too many members.",
                    stage="RUNTIME",
                )
            if member.flag_bits & 0x1:
                _fail(
                    "PROJECT_WHEEL_MEMBER_REJECTED",
                    "The project wheel contains an encrypted member.",
                    stage="RUNTIME",
                )
            is_directory = member.is_dir()
            relative = _windows_safe_archive_relative(
                member.filename,
                is_directory=is_directory,
                reason_code="PROJECT_WHEEL_PATH_REJECTED",
                subject="project wheel",
                stage="RUNTIME",
            )
            relative_text = relative.as_posix()
            folded = relative_text.casefold()
            if folded in observed_paths:
                _fail(
                    "PROJECT_WHEEL_DUPLICATE",
                    "The project wheel contains an ambiguous duplicate path.",
                    stage="RUNTIME",
                )
            observed_paths.add(folded)
            if relative.parts[0].casefold().endswith(".data"):
                _fail(
                    "PROJECT_WHEEL_LAYOUT_REJECTED",
                    "The project wheel contains a non-purelib data layout.",
                    stage="RUNTIME",
                )
            if not is_directory and relative.suffix.casefold() == ".pth":
                _fail(
                    "PROJECT_WHEEL_STARTUP_HOOK_REJECTED",
                    "The project wheel contains a startup hook.",
                    stage="RUNTIME",
                )
            unix_mode = (member.external_attr >> 16) & 0xFFFF
            file_type = stat.S_IFMT(unix_mode)
            if is_directory:
                if file_type not in {0, stat.S_IFDIR}:
                    _fail(
                        "PROJECT_WHEEL_MEMBER_REJECTED",
                        "The project wheel contains a non-directory member shape.",
                        stage="RUNTIME",
                    )
                continue
            if file_type not in {0, stat.S_IFREG} or member.file_size < 0:
                _fail(
                    "PROJECT_WHEEL_MEMBER_REJECTED",
                    "The project wheel contains a non-regular member.",
                    stage="RUNTIME",
                )
            total += member.file_size
            if total > MAX_ARCHIVE_BYTES:
                _fail(
                    "PROJECT_WHEEL_TOO_LARGE",
                    "The project wheel exceeds its byte bound.",
                    stage="RUNTIME",
                )
            try:
                member_payload = bundle.read(member)
            except (OSError, RuntimeError, zipfile.BadZipFile):
                _fail(
                    "PROJECT_WHEEL_READ_FAILED",
                    "A project wheel member could not be read.",
                    stage="RUNTIME",
                )
            if len(member_payload) != member.file_size:
                _fail(
                    "PROJECT_WHEEL_READ_FAILED",
                    "A project wheel member size drifted.",
                    stage="RUNTIME",
                )
            if (
                len(relative.parts) == 2
                and relative.parts[0].casefold().endswith(".dist-info")
                and relative.parts[1].casefold() == "wheel"
            ):
                wheel_metadata.append(member_payload)
            if relative_text not in REDUCED_WORKER_MODULE_MEMBERS:
                continue
            expected_payload = _read_direct_file(
                reduced_source / "src" / PurePosixPath(relative_text),
                root,
                maximum=MAX_JSON_EVIDENCE_BYTES,
                stage="RUNTIME",
            )
            if member_payload != expected_payload:
                _fail(
                    "REDUCED_WORKER_WHEEL_SOURCE_DRIFT",
                    "The wheel member differs from its once-transformed reduced source.",
                    stage="RUNTIME",
                )
            folded_payload = member_payload.lower()
            if REMOTE_URL_SEPARATOR in folded_payload:
                _fail(
                    "REDUCED_WORKER_REMOTE_URL_REJECTED",
                    "The reduced-profile executable projection contains a remote URL.",
                    stage="RUNTIME",
                )
            try:
                syntax = ast.parse(member_payload, filename=relative_text)
            except (SyntaxError, UnicodeDecodeError):
                _fail(
                    "REDUCED_WORKER_IMPORT_INVENTORY_INVALID",
                    "A reduced-profile module could not be parsed for its complete import inventory.",
                    stage="RUNTIME",
                )
            imported: set[str] = set()
            for node in ast.walk(syntax):
                if isinstance(node, ast.Import):
                    imported.update(alias.name for alias in node.names)
                elif isinstance(node, ast.ImportFrom):
                    imported.add("." * node.level + (node.module or ""))
            for imported_name in imported:
                normalized_import = imported_name.lstrip(".")
                if any(
                    normalized_import == prefix or normalized_import.startswith(prefix + ".")
                    for prefix in REDUCED_WORKER_NETWORK_IMPORT_PREFIXES
                ):
                    _fail(
                        "REDUCED_WORKER_NETWORK_IMPORT_REJECTED",
                        "The reduced-profile executable projection imports a network-capable module.",
                        stage="RUNTIME",
                    )
            complete_import_inventory.append({"path": relative_text, "imports": sorted(imported)})
            observed_reduced_members.add(relative_text)
            extracted_members.append(
                {
                    "path": relative_text,
                    "bytes": len(member_payload),
                    "sha256": _sha256(member_payload),
                }
            )
            _create_directories(destination, relative.parent)
            _write_new(
                destination.joinpath(*relative.parts),
                member_payload,
                root,
                stage="RUNTIME",
            )
    if len(wheel_metadata) != 1:
        _fail(
            "PROJECT_WHEEL_METADATA_INVALID",
            "The project wheel does not contain exactly one WHEEL metadata file.",
            stage="RUNTIME",
        )
    try:
        metadata_text = wheel_metadata[0].decode("utf-8")
    except UnicodeDecodeError:
        _fail(
            "PROJECT_WHEEL_METADATA_INVALID",
            "The project wheel metadata is not UTF-8.",
            stage="RUNTIME",
        )
    if not any(
        line.strip().casefold() == "root-is-purelib: true" for line in metadata_text.splitlines()
    ):
        _fail(
            "PROJECT_WHEEL_LAYOUT_REJECTED",
            "The project wheel is not an exact purelib layout.",
            stage="RUNTIME",
        )
    if observed_reduced_members != REDUCED_WORKER_MODULE_MEMBERS:
        _fail(
            "REDUCED_WORKER_ALLOWLIST_INCOMPLETE",
            "The full provenance wheel did not contain the exact reduced-profile module allowlist.",
            stage="RUNTIME",
        )
    projection = _canonical_json_bytes(
        sorted(extracted_members, key=lambda item: str(item["path"])),
        maximum=MAX_INVENTORY_PROJECTION_BYTES,
    )
    return {
        "status": "EXACT_REDUCED_PROFILE_MODULE_ALLOWLIST",
        "member_count": len(extracted_members),
        "members": sorted(extracted_members, key=lambda item: str(item["path"])),
        "inventory_sha256": _sha256(projection),
        "complete_import_inventory": sorted(
            complete_import_inventory,
            key=lambda item: str(item["path"]),
        ),
        "network_import_count": 0,
        "remote_url_count": 0,
        "network_capable_modules_excluded": list(REDUCED_WORKER_NETWORK_CAPABLE_MODULES_EXCLUDED),
        "full_wheel_role": "NON_EXECUTABLE_PROVENANCE_ONLY",
    }


def _build_offline_project_wheel(
    plan: ReproductionPlan,
    command_refs: list[dict[str, object]],
    *,
    python: Path,
    source: Path,
    source_identity: DirectoryIdentity,
    source_projection: Mapping[str, object],
    dependency_site: Path,
    environment: Mapping[str, str],
    monotonic_deadline: float,
    process_tree_safety: ProcessTreeSafety,
) -> tuple[Path, str, str, dict[str, object]]:
    wheelhouse = _create_directories(plan.layout.scratch, PurePosixPath("wheelhouse"))
    worker_site = _create_directories(plan.layout.scratch, PurePosixPath("worker-site"))
    build_import_inventory_path = wheelhouse / "build-import-inventory.json"
    source_before = _streaming_tree_inventory(
        source,
        plan.root,
        monotonic_deadline=monotonic_deadline,
        stage="RUNTIME",
    )
    wheelhouse_before = _streaming_tree_inventory(
        wheelhouse,
        plan.root,
        monotonic_deadline=monotonic_deadline,
        stage="RUNTIME",
    )
    child_reservation = _reserve_child_output_namespace(
        "wheel-build-001",
        **CHILD_OUTPUT_RESERVATIONS["wheel-build-001"],
        stage="RUNTIME",
    )
    result = _run_tracked_job(
        [
            str(python),
            "-I",
            "-S",
            "-B",
            "-P",
            "-c",
            SETUPTOOLS_WHEEL_BOOTSTRAP,
            str(dependency_site),
            str(wheelhouse),
            str(build_import_inventory_path),
            str(len(SETUPTOOLS_WHEEL_BOOTSTRAP.encode("utf-8"))),
            _sha256(SETUPTOOLS_WHEEL_BOOTSTRAP.encode("utf-8")),
        ],
        cwd=source,
        environment=environment,
        timeout_seconds=_remaining_seconds(monotonic_deadline, stage="RUNTIME"),
        process_tree_safety=process_tree_safety,
    )
    source_after = _streaming_tree_inventory(
        source,
        plan.root,
        monotonic_deadline=monotonic_deadline,
        stage="RUNTIME",
    )
    wheelhouse_after = _streaming_tree_inventory(
        wheelhouse,
        plan.root,
        monotonic_deadline=monotonic_deadline,
        stage="RUNTIME",
    )
    materialized_members = source_projection.get("materialized_members")
    if not isinstance(materialized_members, list):
        _fail(
            "REDUCED_SOURCE_PROJECTION_INVALID",
            "The pre-build reduced source projection is absent.",
            stage="RUNTIME",
        )
    for member in materialized_members:
        if not isinstance(member, dict):
            _fail(
                "REDUCED_SOURCE_PROJECTION_INVALID",
                "A pre-build source member identity is invalid.",
                stage="RUNTIME",
            )
        relative = member.get("path")
        byte_count = member.get("bytes")
        digest = member.get("sha256")
        if (
            not isinstance(relative, str)
            or isinstance(byte_count, bool)
            or not isinstance(byte_count, int)
            or not isinstance(digest, str)
        ):
            _fail(
                "REDUCED_SOURCE_PROJECTION_INVALID",
                "A pre-build source member identity is malformed.",
                stage="RUNTIME",
            )
        member_payload = _read_direct_file(
            _path_from_relative(source, PurePosixPath(relative)),
            plan.root,
            maximum=MAX_SOURCE_ARCHIVE_BYTES,
            stage="RUNTIME",
        )
        if len(member_payload) != byte_count or _sha256(member_payload) != digest:
            _fail(
                "REDUCED_SOURCE_MUTATED_DURING_BUILD",
                "The wheel build changed an executable reduced-source member.",
                stage="RUNTIME",
                cleanup_safe=_command_tree_proved_empty(result),
            )
    observed_child_output = {
        key: int(source_after[key])
        + int(wheelhouse_after[key])
        - int(source_before[key])
        - int(wheelhouse_before[key])
        for key in ("file_count", "directory_count", "total_bytes")
    }
    child_reconciliation = _reconcile_child_output_namespace(
        "wheel-build-001",
        child_reservation,
        observed_child_output,
        stage="RUNTIME",
    )
    command_refs.append(
        _record_command(
            plan.layout,
            plan.root,
            len(command_refs) + 1,
            result,
            child_output_reservation=child_reconciliation,
        )
    )
    if (
        result.exit_code != 0
        or result.termination_reason is not None
        or not result.process_tree_empty
    ):
        _fail(
            "OFFLINE_WHEEL_BUILD_FAILED",
            "The exact offline project wheel build failed.",
            stage="RUNTIME",
            cleanup_safe=_command_tree_proved_empty(result),
        )
    build_import_inventory_payload = _read_direct_file(
        build_import_inventory_path,
        plan.root,
        maximum=MAX_INVENTORY_PROJECTION_BYTES,
        stage="RUNTIME",
    )
    build_import_inventory = _load_canonical_object(
        build_import_inventory_payload,
        maximum=MAX_INVENTORY_PROJECTION_BYTES,
        stage="RUNTIME",
    )
    build_members = build_import_inventory.get("loaded_members")
    expected_bootstrap_identity = {
        "bytes": len(SETUPTOOLS_WHEEL_BOOTSTRAP.encode("utf-8")),
        "origin": "<coordinator--c-bootstrap>",
        "sha256": _sha256(SETUPTOOLS_WHEEL_BOOTSTRAP.encode("utf-8")),
    }
    if (
        set(build_import_inventory)
        != {
            "audit_import_event_count",
            "audit_import_name_count",
            "audit_import_names",
            "audit_import_names_sha256",
            "bootstrap_identity",
            "cached_origin_total_bytes",
            "category_counts",
            "dependency_site_general_worker_sys_path",
            "executed_code_member_count",
            "executed_code_members",
            "executed_code_total_bytes",
            "loaded_code_total_bytes",
            "loaded_member_count",
            "loaded_members",
            "loaded_total_bytes",
            "network_audit_blocked",
            "native_load_member_count",
            "native_load_members",
            "non_file_module_count",
            "non_file_modules",
            "provider_module_count",
            "schema_version",
            "status",
            "transient_import_capture",
            "unresolved_audit_import_names",
        }
        or build_import_inventory.get("schema_version")
        != "mrie.phase3d_setuptools_build_import_inventory.v6"
        or build_import_inventory.get("status")
        != "BOUNDED_EVENT_LOADER_EXEC_LEDGER__NATIVE_TRANSITIVE_LOADS_TRUSTED"
        or build_import_inventory.get("transient_import_capture")
        != "AUDIT_IMPORT_EXEC_AND_CTYPES_DLOPEN_PLUS_LOADER_CODE_AND_MODULE_SNAPSHOTS"
        or build_import_inventory.get("bootstrap_identity") != expected_bootstrap_identity
        or build_import_inventory.get("provider_module_count") != 0
        or build_import_inventory.get("network_audit_blocked") is not False
        or build_import_inventory.get("dependency_site_general_worker_sys_path") is not False
        or not isinstance(build_members, list)
        or not build_members
        or len(build_members) > 4096
        or not isinstance(build_import_inventory.get("non_file_modules"), list)
        or build_import_inventory.get("non_file_module_count")
        != len(build_import_inventory.get("non_file_modules", []))
        or build_import_inventory.get("loaded_member_count") != len(build_members)
        or isinstance(build_import_inventory.get("audit_import_event_count"), bool)
        or not isinstance(build_import_inventory.get("audit_import_event_count"), int)
        or build_import_inventory.get("audit_import_event_count", -1) < 1
        or isinstance(build_import_inventory.get("audit_import_name_count"), bool)
        or not isinstance(build_import_inventory.get("audit_import_name_count"), int)
        or build_import_inventory.get("audit_import_name_count", -1) < 1
        or not isinstance(build_import_inventory.get("audit_import_names"), list)
        or len(build_import_inventory.get("audit_import_names", [])) > 4096
        or not isinstance(build_import_inventory.get("unresolved_audit_import_names"), list)
        or len(build_import_inventory.get("unresolved_audit_import_names", [])) > 4096
        or not isinstance(build_import_inventory.get("executed_code_members"), list)
        or not build_import_inventory.get("executed_code_members")
        or build_import_inventory.get("executed_code_member_count")
        != len(build_import_inventory.get("executed_code_members", []))
        or not isinstance(build_import_inventory.get("native_load_members"), list)
        or len(build_import_inventory.get("native_load_members", [])) > 4096
        or build_import_inventory.get("native_load_member_count")
        != len(build_import_inventory.get("native_load_members", []))
    ):
        _fail(
            "BUILD_IMPORT_INVENTORY_INVALID",
            "The offline wheel build import inventory is invalid.",
            stage="RUNTIME",
        )
    observed_build_bytes = 0
    observed_cached_bytes = 0
    observed_loaded_code_bytes = 0
    observed_build_modules: list[str] = []
    observed_categories = {
        "DEPENDENCY_SITE": 0,
        "TRANSFORMED_PROJECT_SOURCE": 0,
        "TRUSTED_HOST_RUNTIME": 0,
    }

    def canonical_inventory_path(value: object) -> Path | None:
        """Return one already-canonical absolute inventory path, otherwise None."""
        if not isinstance(value, str) or not value or "\0" in value or not os.path.isabs(value):
            return None
        canonical = os.path.abspath(value)
        if value != canonical:
            return None
        return Path(canonical)

    def trusted_host_runtime_subclassification(path: Path) -> str | None:
        """Return the exact declared base-CPython subclass for one trusted path."""
        try:
            relative = path.relative_to(Path(sys.base_prefix))
        except ValueError:
            return None
        folded_parts = [part.casefold() for part in relative.parts]
        suffix = path.suffix.lower()
        if not folded_parts or "site-packages" in folded_parts:
            return None
        if folded_parts[0] == "lib":
            return "CPYTHON_STDLIB"
        if (folded_parts[0] == "dlls" and suffix in {".dll", ".pyd"}) or (
            len(folded_parts) == 1 and suffix in {".dll", ".exe", ".pyd"}
        ):
            return "CPYTHON_DLL_OR_NATIVE_RUNTIME"
        return None

    non_file_modules = build_import_inventory.get("non_file_modules")
    observed_non_file_keys: list[tuple[str, str]] = []
    for item in non_file_modules:
        if (
            not isinstance(item, dict)
            or set(item) != {"module", "origin"}
            or not isinstance(item.get("module"), str)
            or item.get("module", "").partition(".")[0] in REDUCED_DEPENDENCY_PROVIDER_DENYLIST
            or item.get("origin") not in {"built-in", "frozen", "coordinator-bootstrap"}
            or (item.get("origin") == "coordinator-bootstrap" and item.get("module") != "__main__")
        ):
            _fail(
                "BUILD_IMPORT_NON_FILE_ORIGIN_INVALID",
                "A build module has an unrecognized non-file origin.",
                stage="RUNTIME",
            )
        observed_non_file_keys.append((str(item["module"]), str(item["origin"])))
    if observed_non_file_keys != sorted(set(observed_non_file_keys)):
        _fail(
            "BUILD_IMPORT_NON_FILE_ORIGIN_INVALID",
            "The non-file build module inventory is not exact and ordered.",
            stage="RUNTIME",
        )
    for item in build_members:
        if not isinstance(item, dict) or set(item) != {
            "bytes",
            "cached_origin",
            "category",
            "loaded_code_bytes",
            "loaded_code_sha256",
            "loader_type",
            "module",
            "origin",
            "origin_kind",
            "runtime_subclassification",
            "sha256",
        }:
            _fail(
                "BUILD_IMPORT_INVENTORY_INVALID",
                "A wheel-build import identity is invalid.",
                stage="RUNTIME",
            )
        module_name = item.get("module")
        origin = item.get("origin")
        category = item.get("category")
        byte_count = item.get("bytes")
        digest = item.get("sha256")
        origin_kind = item.get("origin_kind")
        cached_origin = item.get("cached_origin")
        loader_type = item.get("loader_type")
        loaded_code_bytes = item.get("loaded_code_bytes")
        loaded_code_sha256 = item.get("loaded_code_sha256")
        runtime_subclassification = item.get("runtime_subclassification")
        if (
            not isinstance(module_name, str)
            or module_name.partition(".")[0] in REDUCED_DEPENDENCY_PROVIDER_DENYLIST
            or not isinstance(origin, str)
            or not isinstance(category, str)
            or category not in observed_categories
            or isinstance(byte_count, bool)
            or not isinstance(byte_count, int)
            or byte_count < 1
            or not isinstance(digest, str)
            or not SHA256_PATTERN.fullmatch(digest)
            or not isinstance(origin_kind, str)
            or (
                category == "TRUSTED_HOST_RUNTIME"
                and runtime_subclassification
                not in {"CPYTHON_STDLIB", "CPYTHON_DLL_OR_NATIVE_RUNTIME"}
            )
            or (category != "TRUSTED_HOST_RUNTIME" and runtime_subclassification is not None)
        ):
            _fail(
                "BUILD_IMPORT_INVENTORY_INVALID",
                "A wheel-build import identity drifted.",
                stage="RUNTIME",
            )
        origin_path = canonical_inventory_path(origin)
        if origin_path is None:
            _fail(
                "BUILD_IMPORT_INVENTORY_INVALID",
                "A wheel-build origin path is not canonical and absolute.",
                stage="RUNTIME",
            )
        if origin_kind != (origin_path.suffix.lower() or "NO_SUFFIX"):
            _fail(
                "BUILD_IMPORT_INVENTORY_INVALID",
                "A wheel-build origin kind drifted.",
                stage="RUNTIME",
            )
        expected_origin_root = {
            "DEPENDENCY_SITE": dependency_site,
            "TRANSFORMED_PROJECT_SOURCE": source,
            "TRUSTED_HOST_RUNTIME": Path(sys.base_prefix),
        }[category]
        try:
            origin_path.relative_to(expected_origin_root)
        except ValueError:
            _fail(
                "BUILD_IMPORT_INVENTORY_ESCAPE",
                "A wheel-build import escaped its declared origin category.",
                stage="RUNTIME",
            )
        if category == "TRUSTED_HOST_RUNTIME":
            expected_runtime_subclassification = trusted_host_runtime_subclassification(origin_path)
            if (
                expected_runtime_subclassification is None
                or runtime_subclassification != expected_runtime_subclassification
            ):
                _fail(
                    "BUILD_IMPORT_INVENTORY_ESCAPE",
                    "A trusted-host build origin escaped or mislabeled the frozen CPython "
                    "runtime set.",
                    stage="RUNTIME",
                )
        if category != "TRUSTED_HOST_RUNTIME":
            origin_payload = _read_direct_file(
                origin_path,
                plan.root,
                maximum=16 * 1024 * 1024,
                stage="RUNTIME",
            )
            if len(origin_payload) != byte_count or _sha256(origin_payload) != digest:
                _fail(
                    "BUILD_IMPORT_INVENTORY_DRIFT",
                    "A loaded wheel-build origin changed after execution.",
                    stage="RUNTIME",
                )
        if cached_origin is not None:
            if not isinstance(cached_origin, dict) or set(cached_origin) != {
                "bytes",
                "origin",
                "sha256",
            }:
                _fail(
                    "BUILD_IMPORT_INVENTORY_INVALID",
                    "A wheel-build cached origin identity is invalid.",
                    stage="RUNTIME",
                )
            cached_path = canonical_inventory_path(cached_origin.get("origin"))
            if cached_path is None:
                _fail(
                    "BUILD_IMPORT_INVENTORY_INVALID",
                    "A wheel-build cached origin path is not canonical and absolute.",
                    stage="RUNTIME",
                )
            try:
                cached_path.relative_to(expected_origin_root)
            except ValueError:
                _fail(
                    "BUILD_IMPORT_INVENTORY_ESCAPE",
                    "A wheel-build cached origin escaped its declared category.",
                    stage="RUNTIME",
                )
            if (
                category == "TRUSTED_HOST_RUNTIME"
                and trusted_host_runtime_subclassification(cached_path) is None
            ):
                _fail(
                    "BUILD_IMPORT_INVENTORY_ESCAPE",
                    "A trusted-host cached origin escaped the frozen CPython runtime set.",
                    stage="RUNTIME",
                )
            cached_bytes = cached_origin.get("bytes")
            cached_digest = cached_origin.get("sha256")
            if (
                isinstance(cached_bytes, bool)
                or not isinstance(cached_bytes, int)
                or cached_bytes < 1
                or not isinstance(cached_digest, str)
                or not SHA256_PATTERN.fullmatch(cached_digest)
            ):
                _fail(
                    "BUILD_IMPORT_INVENTORY_INVALID",
                    "A wheel-build cached origin identity drifted.",
                    stage="RUNTIME",
                )
            if category != "TRUSTED_HOST_RUNTIME":
                cached_payload = _read_direct_file(
                    cached_path,
                    plan.root,
                    maximum=16 * 1024 * 1024,
                    stage="RUNTIME",
                )
                if len(cached_payload) != cached_bytes or _sha256(cached_payload) != cached_digest:
                    _fail(
                        "BUILD_IMPORT_INVENTORY_DRIFT",
                        "A cached wheel-build origin changed after execution.",
                        stage="RUNTIME",
                    )
            observed_cached_bytes += cached_bytes
        if origin_kind in {".py", ".pyc"}:
            if (
                not isinstance(loader_type, str)
                or not loader_type
                or isinstance(loaded_code_bytes, bool)
                or not isinstance(loaded_code_bytes, int)
                or loaded_code_bytes < 1
                or not isinstance(loaded_code_sha256, str)
                or not SHA256_PATTERN.fullmatch(loaded_code_sha256)
            ):
                _fail(
                    "BUILD_IMPORT_LOADED_CODE_INVALID",
                    "A Python wheel-build origin lacks exact loaded-code identity.",
                    stage="RUNTIME",
                )
            observed_loaded_code_bytes += loaded_code_bytes
        elif loaded_code_bytes is not None or loaded_code_sha256 is not None:
            if (
                isinstance(loaded_code_bytes, bool)
                or not isinstance(loaded_code_bytes, int)
                or loaded_code_bytes < 1
                or not isinstance(loaded_code_sha256, str)
                or not SHA256_PATTERN.fullmatch(loaded_code_sha256)
            ):
                _fail(
                    "BUILD_IMPORT_LOADED_CODE_INVALID",
                    "A native wheel-build origin has malformed loaded-code evidence.",
                    stage="RUNTIME",
                )
            observed_loaded_code_bytes += loaded_code_bytes
        observed_build_bytes += byte_count
        observed_build_modules.append(module_name)
        observed_categories[category] += 1
    executed_code_members = build_import_inventory.get("executed_code_members")
    observed_executed_code_bytes = 0
    observed_executed_code_keys: list[tuple[str, str]] = []
    for item in executed_code_members:
        if not isinstance(item, dict) or set(item) != {
            "bytes",
            "cached_origin",
            "category",
            "code_name",
            "filename",
            "origin_identity",
            "provenance_kind",
            "runtime_subclassification",
            "sha256",
            "source_origin",
        }:
            _fail(
                "BUILD_EXEC_CODE_INVENTORY_INVALID",
                "An executed build-code identity is invalid.",
                stage="RUNTIME",
            )
        filename = item.get("filename")
        category = item.get("category")
        code_bytes = item.get("bytes")
        code_sha256 = item.get("sha256")
        runtime_subclassification = item.get("runtime_subclassification")
        origin_identity = item.get("origin_identity")
        cached_origin = item.get("cached_origin")
        source_origin = item.get("source_origin")
        provenance_kind = item.get("provenance_kind")
        if (
            not isinstance(filename, str)
            or not isinstance(item.get("code_name"), str)
            or category
            not in {
                "DEPENDENCY_SITE",
                "TRANSFORMED_PROJECT_SOURCE",
                "TRUSTED_HOST_RUNTIME",
                "DYNAMIC_NONFILE_CODE",
            }
            or isinstance(code_bytes, bool)
            or not isinstance(code_bytes, int)
            or not 0 < code_bytes <= 16 * 1024 * 1024
            or not isinstance(code_sha256, str)
            or not SHA256_PATTERN.fullmatch(code_sha256)
            or (
                category == "TRUSTED_HOST_RUNTIME"
                and runtime_subclassification
                not in {"CPYTHON_STDLIB", "CPYTHON_DLL_OR_NATIVE_RUNTIME"}
            )
            or (category != "TRUSTED_HOST_RUNTIME" and runtime_subclassification is not None)
            or (
                category == "DYNAMIC_NONFILE_CODE"
                and (
                    filename not in {"<stdin>", "<string>"}
                    or origin_identity is not None
                    or cached_origin is not None
                    or source_origin is not None
                    or provenance_kind != "FINITE_NONFILE_MARSHALLED_CODE"
                )
            )
            or (
                category != "DYNAMIC_NONFILE_CODE"
                and provenance_kind != "FILE_ORIGIN_BYTES_PLUS_MARSHALLED_CODE"
            )
        ):
            _fail(
                "BUILD_EXEC_CODE_INVENTORY_INVALID",
                "An executed build-code identity drifted.",
                stage="RUNTIME",
            )
        if category != "DYNAMIC_NONFILE_CODE":
            executed_path = canonical_inventory_path(filename)
            if executed_path is None:
                _fail(
                    "BUILD_EXEC_CODE_INVENTORY_INVALID",
                    "An executed build-code path is not canonical and absolute.",
                    stage="RUNTIME",
                )
            expected_executed_root = {
                "DEPENDENCY_SITE": dependency_site,
                "TRANSFORMED_PROJECT_SOURCE": source,
                "TRUSTED_HOST_RUNTIME": Path(sys.base_prefix),
            }[category]
            try:
                executed_path.relative_to(expected_executed_root)
            except ValueError:
                _fail(
                    "BUILD_IMPORT_INVENTORY_ESCAPE",
                    "Executed build code escaped its declared origin category.",
                    stage="RUNTIME",
                )
            if category == "TRUSTED_HOST_RUNTIME":
                expected_runtime_subclassification = trusted_host_runtime_subclassification(
                    executed_path
                )
                if (
                    expected_runtime_subclassification is None
                    or runtime_subclassification != expected_runtime_subclassification
                ):
                    _fail(
                        "BUILD_IMPORT_INVENTORY_ESCAPE",
                        "Trusted-host executed code escaped or mislabeled the frozen CPython "
                        "runtime set.",
                        stage="RUNTIME",
                    )
            if (
                not isinstance(origin_identity, dict)
                or set(origin_identity) != {"bytes", "origin", "sha256"}
                or origin_identity.get("origin") != filename
                or isinstance(origin_identity.get("bytes"), bool)
                or not isinstance(origin_identity.get("bytes"), int)
                or not 0 < int(origin_identity["bytes"]) <= 16 * 1024 * 1024
                or not isinstance(origin_identity.get("sha256"), str)
                or not SHA256_PATTERN.fullmatch(str(origin_identity["sha256"]))
            ):
                _fail(
                    "BUILD_EXEC_CODE_ORIGIN_INVALID",
                    "Executed build code lacks exact file-origin byte identity.",
                    stage="RUNTIME",
                )
            if category != "TRUSTED_HOST_RUNTIME":
                executed_payload = _read_direct_file(
                    executed_path,
                    plan.root,
                    maximum=16 * 1024 * 1024,
                    stage="RUNTIME",
                )
                if (
                    len(executed_payload) != origin_identity["bytes"]
                    or _sha256(executed_payload) != origin_identity["sha256"]
                ):
                    _fail(
                        "BUILD_EXEC_CODE_ORIGIN_DRIFT",
                        "An executed build-code origin changed after execution.",
                        stage="RUNTIME",
                    )
            for related_name, related_identity in (
                ("cached", cached_origin),
                ("source", source_origin),
            ):
                if related_identity is None:
                    continue
                if (
                    not isinstance(related_identity, dict)
                    or set(related_identity) != {"bytes", "origin", "sha256"}
                    or isinstance(related_identity.get("bytes"), bool)
                    or not isinstance(related_identity.get("bytes"), int)
                    or not 0 < int(related_identity["bytes"]) <= 16 * 1024 * 1024
                    or not isinstance(related_identity.get("origin"), str)
                    or not isinstance(related_identity.get("sha256"), str)
                    or not SHA256_PATTERN.fullmatch(str(related_identity["sha256"]))
                ):
                    _fail(
                        "BUILD_EXEC_CODE_RELATED_ORIGIN_INVALID",
                        f"An executed-code {related_name} origin identity is invalid.",
                        stage="RUNTIME",
                    )
                related_path = canonical_inventory_path(related_identity["origin"])
                if related_path is None:
                    _fail(
                        "BUILD_EXEC_CODE_RELATED_ORIGIN_INVALID",
                        f"An executed-code {related_name} path is not canonical and absolute.",
                        stage="RUNTIME",
                    )
                try:
                    related_path.relative_to(expected_executed_root)
                except ValueError:
                    _fail(
                        "BUILD_IMPORT_INVENTORY_ESCAPE",
                        f"An executed-code {related_name} origin escaped its category.",
                        stage="RUNTIME",
                    )
                if (
                    category == "TRUSTED_HOST_RUNTIME"
                    and trusted_host_runtime_subclassification(related_path) is None
                ):
                    _fail(
                        "BUILD_IMPORT_INVENTORY_ESCAPE",
                        f"A trusted-host executed-code {related_name} origin escaped the "
                        "frozen CPython runtime set.",
                        stage="RUNTIME",
                    )
                if category != "TRUSTED_HOST_RUNTIME":
                    related_payload = _read_direct_file(
                        related_path,
                        plan.root,
                        maximum=16 * 1024 * 1024,
                        stage="RUNTIME",
                    )
                    if (
                        len(related_payload) != related_identity["bytes"]
                        or _sha256(related_payload) != related_identity["sha256"]
                    ):
                        _fail(
                            "BUILD_EXEC_CODE_RELATED_ORIGIN_DRIFT",
                            f"An executed-code {related_name} origin changed.",
                            stage="RUNTIME",
                        )
        observed_executed_code_bytes += code_bytes
        observed_executed_code_keys.append((filename, code_sha256))
    native_load_members = build_import_inventory.get("native_load_members")
    observed_native_load_keys: list[str] = []
    for item in native_load_members:
        if not isinstance(item, dict) or set(item) != {
            "category",
            "identity",
            "ledger_key",
            "load_argument",
            "resolution",
        }:
            _fail(
                "BUILD_NATIVE_LOAD_INVENTORY_INVALID",
                "A wheel-build native-load identity is invalid.",
                stage="RUNTIME",
            )
        ledger_key = item.get("ledger_key")
        resolution = item.get("resolution")
        category = item.get("category")
        load_argument = item.get("load_argument")
        identity = item.get("identity")
        if not isinstance(ledger_key, str) or not ledger_key:
            _fail(
                "BUILD_NATIVE_LOAD_INVENTORY_INVALID",
                "A wheel-build native-load ledger key is invalid.",
                stage="RUNTIME",
            )
        if resolution == "CURRENT_PROCESS_IMAGE":
            valid_native_load = (
                ledger_key == "CURRENT_PROCESS_IMAGE"
                and category == "TRUSTED_HOST_RUNTIME_ASSUMPTION"
                and load_argument is None
                and identity is None
            )
        elif resolution == "WINDOWS_LOADER_NAME_ONLY__FILE_IDENTITY_NOT_OBSERVED":
            valid_native_load = (
                ledger_key.startswith("NAME_ONLY\0")
                and category == "TRUSTED_HOST_RUNTIME_ASSUMPTION"
                and isinstance(load_argument, str)
                and bool(load_argument)
                and "\0" not in load_argument
                and not os.path.isabs(load_argument)
                and identity is None
            )
        elif resolution == "ABSOLUTE_FILE_IDENTITY":
            valid_native_load = (
                ledger_key.startswith("FILE\0")
                and category
                in {"DEPENDENCY_SITE", "TRANSFORMED_PROJECT_SOURCE", "TRUSTED_HOST_RUNTIME"}
                and isinstance(load_argument, str)
                and os.path.isabs(load_argument)
                and isinstance(identity, dict)
                and set(identity) == {"bytes", "origin", "sha256"}
                and identity.get("origin") == load_argument
                and type(identity.get("bytes")) is int
                and 0 < int(identity["bytes"]) <= 16 * 1024 * 1024
                and isinstance(identity.get("sha256"), str)
                and SHA256_PATTERN.fullmatch(str(identity["sha256"])) is not None
            )
            if valid_native_load:
                native_path = canonical_inventory_path(load_argument)
                if native_path is None:
                    valid_native_load = False
            if valid_native_load:
                native_root = {
                    "DEPENDENCY_SITE": dependency_site,
                    "TRANSFORMED_PROJECT_SOURCE": source,
                    "TRUSTED_HOST_RUNTIME": Path(sys.base_prefix),
                }[str(category)]
                try:
                    native_path.relative_to(native_root)
                except ValueError:
                    valid_native_load = False
                if (
                    valid_native_load
                    and category == "TRUSTED_HOST_RUNTIME"
                    and trusted_host_runtime_subclassification(native_path) is None
                ):
                    valid_native_load = False
                if valid_native_load and category != "TRUSTED_HOST_RUNTIME":
                    native_payload = _read_direct_file(
                        native_path,
                        plan.root,
                        maximum=16 * 1024 * 1024,
                        stage="RUNTIME",
                    )
                    valid_native_load = (
                        len(native_payload) == identity["bytes"]
                        and _sha256(native_payload) == identity["sha256"]
                    )
        else:
            valid_native_load = False
        if not valid_native_load:
            _fail(
                "BUILD_NATIVE_LOAD_INVENTORY_INVALID",
                "A wheel-build native-load identity drifted.",
                stage="RUNTIME",
            )
        observed_native_load_keys.append(ledger_key)
    audit_import_names = build_import_inventory.get("audit_import_names")
    unresolved_audit_import_names = build_import_inventory.get("unresolved_audit_import_names")
    if not isinstance(audit_import_names, list) or not isinstance(
        unresolved_audit_import_names, list
    ):
        _fail(
            "BUILD_IMPORT_AUDIT_CLOSURE_INVALID",
            "The wheel-build audit import-name closure is missing.",
            stage="RUNTIME",
        )
    if any(
        not isinstance(name, str) or not name or len(name) > 1024 for name in audit_import_names
    ) or any(
        not isinstance(name, str) or not name or len(name) > 1024
        for name in unresolved_audit_import_names
    ):
        _fail(
            "BUILD_IMPORT_AUDIT_CLOSURE_INVALID",
            "The wheel-build audit import-name closure contains an invalid name.",
            stage="RUNTIME",
        )
    resolved_build_modules = set(observed_build_modules) | {
        module for module, _origin in observed_non_file_keys
    }
    expected_unresolved_names = [
        name for name in audit_import_names if name not in resolved_build_modules
    ]
    if (
        audit_import_names != sorted(set(audit_import_names))
        or unresolved_audit_import_names != sorted(set(unresolved_audit_import_names))
        or unresolved_audit_import_names != expected_unresolved_names
        or build_import_inventory.get("audit_import_name_count") != len(audit_import_names)
        or build_import_inventory.get("audit_import_names_sha256")
        != _sha256(
            _canonical_json_bytes(
                audit_import_names,
                maximum=MAX_INVENTORY_PROJECTION_BYTES,
            )
        )
        or int(build_import_inventory["audit_import_event_count"]) < len(audit_import_names)
        or any(
            name.partition(".")[0] in REDUCED_DEPENDENCY_PROVIDER_DENYLIST
            for name in audit_import_names
        )
    ):
        _fail(
            "BUILD_IMPORT_AUDIT_CLOSURE_INVALID",
            "The wheel-build audit import-name ledger does not reconcile exactly.",
            stage="RUNTIME",
        )
    if (
        observed_build_modules != sorted(set(observed_build_modules))
        or "setuptools" not in observed_build_modules
        or "setuptools.build_meta" not in observed_build_modules
        or ("__main__", "coordinator-bootstrap") not in observed_non_file_keys
        or observed_build_bytes <= 0
        or observed_loaded_code_bytes <= 0
        or observed_executed_code_bytes <= 0
        or build_import_inventory.get("loaded_total_bytes") != observed_build_bytes
        or build_import_inventory.get("cached_origin_total_bytes") != observed_cached_bytes
        or build_import_inventory.get("loaded_code_total_bytes") != observed_loaded_code_bytes
        or build_import_inventory.get("executed_code_total_bytes") != observed_executed_code_bytes
        or observed_executed_code_keys != sorted(set(observed_executed_code_keys))
        or observed_native_load_keys != sorted(set(observed_native_load_keys))
        or observed_build_bytes > 64 * 1024 * 1024
        or build_import_inventory.get("category_counts") != observed_categories
        or observed_categories["DEPENDENCY_SITE"] <= 0
        or observed_categories["TRUSTED_HOST_RUNTIME"] <= 0
    ):
        _fail(
            "BUILD_IMPORT_INVENTORY_INVALID",
            "The wheel-build import inventory is not exact and ordered.",
            stage="RUNTIME",
        )
    persistent_build_inventory_path = plan.layout.artifacts / "build-import-inventory.json"
    persistent_build_inventory_sha256 = _write_new(
        persistent_build_inventory_path,
        build_import_inventory_payload,
        plan.root,
        stage="RUNTIME",
    )
    build_import_inventory_reference = {
        "schema_version": build_import_inventory["schema_version"],
        "status": build_import_inventory["status"],
        "path": persistent_build_inventory_path.relative_to(plan.root).as_posix(),
        "bytes": len(build_import_inventory_payload),
        "sha256": persistent_build_inventory_sha256,
        "audit_import_event_count": build_import_inventory["audit_import_event_count"],
        "audit_import_name_count": build_import_inventory["audit_import_name_count"],
        "audit_import_names_sha256": build_import_inventory["audit_import_names_sha256"],
        "unresolved_audit_import_name_count": len(unresolved_audit_import_names),
        "loaded_member_count": build_import_inventory["loaded_member_count"],
        "loaded_total_bytes": build_import_inventory["loaded_total_bytes"],
        "cached_origin_total_bytes": build_import_inventory["cached_origin_total_bytes"],
        "loaded_code_total_bytes": build_import_inventory["loaded_code_total_bytes"],
        "executed_code_member_count": build_import_inventory["executed_code_member_count"],
        "executed_code_total_bytes": build_import_inventory["executed_code_total_bytes"],
        "non_file_module_count": build_import_inventory["non_file_module_count"],
        "native_load_member_count": build_import_inventory["native_load_member_count"],
        "category_counts": build_import_inventory["category_counts"],
        "bootstrap_identity": build_import_inventory["bootstrap_identity"],
        "child_output_observed": observed_child_output,
        "project_wheel": None,
        "retained_wheelhouse_output": None,
        "source_tree_disposition": "REMOVED_AFTER_WHEEL_EXTRACTION",
    }
    wheels = list(wheelhouse.glob("*.whl"))
    if len(wheels) != 1:
        _fail(
            "PROJECT_WHEEL_INVALID", "Exactly one project wheel was not produced.", stage="RUNTIME"
        )
    wheel = wheels[0]
    wheel_sha = _sha256(
        wheel_payload := _read_direct_file(
            wheel,
            plan.root,
            maximum=64 * 1024 * 1024,
            stage="RUNTIME",
        )
    )
    retained_wheelhouse_output = {
        "file_count": 2,
        "directory_count": 0,
        "total_bytes": len(build_import_inventory_payload) + len(wheel_payload),
    }
    if any(
        int(wheelhouse_after[key]) != retained_wheelhouse_output[key]
        for key in ("file_count", "directory_count", "total_bytes")
    ):
        _fail(
            "WHEELHOUSE_OUTPUT_INVALID",
            "The retained wheel-build output is not exactly one wheel and one import inventory.",
            stage="RUNTIME",
        )
    build_import_inventory_reference["project_wheel"] = {
        "bytes": len(wheel_payload),
        "sha256": wheel_sha,
    }
    build_import_inventory_reference["retained_wheelhouse_output"] = retained_wheelhouse_output
    reduced_projection = _extract_project_wheel(
        wheel_payload,
        worker_site,
        plan.root,
        reduced_source=source,
        monotonic_deadline=monotonic_deadline,
    )
    reduced_projection["build_import_inventory"] = build_import_inventory_reference
    site_sha = str(
        _tree_inventory(
            worker_site,
            plan.root,
            monotonic_deadline=monotonic_deadline,
        )["sha256"]
    )
    _register_validated_child_file(
        build_import_inventory_path,
        build_import_inventory_payload,
        stage="RUNTIME",
    )
    _register_validated_child_file(
        wheel,
        wheel_payload,
        stage="RUNTIME",
    )
    _remove_owned_tree(
        source,
        source_identity,
        plan.root,
        monotonic_deadline=monotonic_deadline,
    )
    return worker_site, wheel_sha, site_sha, reduced_projection


def _read_trusted_gate_identity_file(
    path: Path,
    root: Path,
    *,
    powershell7_path: Path,
    stage: str,
) -> bytes:
    """Read one exact gate identity; only frozen PowerShell and Git may be external."""
    absolute = Path(os.path.abspath(path))
    try:
        absolute.relative_to(root)
    except ValueError:
        if absolute not in {powershell7_path, TRUSTED_SYNTHETIC_GATE_GIT_PATH}:
            _fail(
                "TRUSTED_SYNTHETIC_GATE_IDENTITY_OUT_OF_SCOPE",
                "A trusted-synthetic gate identity escaped its exact path inventory.",
                stage=stage,
            )
        try:
            before = absolute.lstat()
            if _is_reparse(before) or not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
                raise OSError
            with open(absolute, "rb") as handle:
                opened = os.fstat(handle.fileno())
                payload = handle.read(64 * 1024 * 1024 + 1)
                final_open = os.fstat(handle.fileno())
            after = absolute.lstat()
        except OSError:
            _fail(
                "TRUSTED_SYNTHETIC_GATE_IDENTITY_UNAVAILABLE",
                "A frozen external gate identity could not be read directly.",
                stage=stage,
            )
        identity = (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
        if (
            len(payload) > 64 * 1024 * 1024
            or identity != (opened.st_dev, opened.st_ino, opened.st_size, opened.st_mtime_ns)
            or identity
            != (
                final_open.st_dev,
                final_open.st_ino,
                final_open.st_size,
                final_open.st_mtime_ns,
            )
            or identity != (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)
        ):
            _fail(
                "TRUSTED_SYNTHETIC_GATE_IDENTITY_DRIFT",
                "A frozen external gate identity changed while it was read.",
                stage=stage,
            )
        return payload
    return _read_direct_file(
        absolute,
        root,
        maximum=64 * 1024 * 1024,
        stage=stage,
    )


def _trusted_gate_identity(
    name: str,
    value: Mapping[str, object] | None,
    *,
    root: Path,
    expected_path: Path | None,
    powershell7_path: Path,
    source_inventory: Mapping[str, object],
    stage: str,
) -> dict[str, object]:
    """Validate one frozen file or retained-tree identity before gate launch."""
    expected_provenance = TRUSTED_SYNTHETIC_GATE_IDENTITY_PROVENANCE[name]
    if not isinstance(value, Mapping) or set(value) != {"path", "bytes", "sha256", "provenance"}:
        _fail(
            "TRUSTED_SYNTHETIC_GATE_IDENTITY_UNSET",
            "A trusted-synthetic gate identity is absent or structurally invalid.",
            stage=stage,
        )
    path_text = value.get("path")
    byte_count = value.get("bytes")
    sha256 = value.get("sha256")
    provenance = value.get("provenance")
    if not isinstance(path_text, str) or not path_text or not Path(path_text).is_absolute():
        _fail(
            "TRUSTED_SYNTHETIC_GATE_IDENTITY_INVALID",
            "A trusted-synthetic gate identity path is invalid.",
            stage=stage,
        )
    absolute = Path(os.path.abspath(path_text))
    if (
        str(absolute) != path_text
        or (expected_path is not None and absolute != Path(os.path.abspath(expected_path)))
        or type(byte_count) is not int
        or int(byte_count) <= 0
        or not isinstance(sha256, str)
        or not SHA256_PATTERN.fullmatch(sha256)
        or provenance != expected_provenance
    ):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_IDENTITY_INVALID",
            "A trusted-synthetic gate identity differs from its exact frozen contract.",
            stage=stage,
        )
    if name == "source_identity":
        if (
            absolute != root / Path(TRUSTED_SYNTHETIC_GATE_SOURCE_RELATIVE_PATH)
            or source_inventory.get("total_bytes") != byte_count
            or source_inventory.get("sha256") != sha256
        ):
            _fail(
                "TRUSTED_SYNTHETIC_GATE_SOURCE_IDENTITY_MISMATCH",
                "The exact source tree differs from its frozen gate identity.",
                stage=stage,
            )
    elif name == "dependency_identity":
        if (
            absolute != root / Path(TRUSTED_SYNTHETIC_GATE_DEPENDENCY_RELATIVE_PATH)
            or byte_count != DEPENDENCY_RUNTIME_BYTE_TOTAL
            or sha256 != DEPENDENCY_RUNTIME_INVENTORY_SHA256
        ):
            _fail(
                "TRUSTED_SYNTHETIC_GATE_DEPENDENCY_IDENTITY_MISMATCH",
                "The retained dependency tree differs from its accepted gate identity.",
                stage=stage,
            )
        _directory_identity(absolute, stage=stage)
    else:
        payload = _read_trusted_gate_identity_file(
            absolute,
            root,
            powershell7_path=powershell7_path,
            stage=stage,
        )
        if len(payload) != byte_count or _sha256(payload) != sha256:
            _fail(
                "TRUSTED_SYNTHETIC_GATE_IDENTITY_MISMATCH",
                "A trusted-synthetic gate file differs from its frozen byte identity.",
                stage=stage,
            )
    return {key: value[key] for key in ("path", "bytes", "sha256", "provenance")}


def _require_gate_runtime_lease_bound(
    runtime_lease: DependencyRuntimeLease,
    root: Path,
    *,
    stage: str,
) -> None:
    """Revalidate retained dependency anchors without repeating the 406 MiB attestation."""
    if (
        runtime_lease.closed
        or runtime_lease.validated
        or runtime_lease.evidence.get("schema_version") != DEPENDENCY_RUNTIME_SCHEMA_VERSION
        or runtime_lease.evidence.get("file_count") != DEPENDENCY_RUNTIME_FILE_COUNT
        or runtime_lease.evidence.get("byte_total") != DEPENDENCY_RUNTIME_BYTE_TOTAL
        or runtime_lease.evidence.get("inventory_sha256") != DEPENDENCY_RUNTIME_INVENTORY_SHA256
    ):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_DEPENDENCY_LEASE_INVALID",
            "The retained dependency attestation is not the exact accepted runtime.",
            stage=stage,
        )
    guard = getattr(runtime_lease.attestation, "guard", None)
    lightweight_validate = getattr(guard, "lightweight_validate", None)
    if not callable(lightweight_validate):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_DEPENDENCY_LEASE_INVALID",
            "The retained dependency attestation has no bounded anchor validator.",
            stage=stage,
        )
    try:
        with _defer_sigint_during_native_transition():
            lightweight_validate()
    except (KeyboardInterrupt, ReproductionError):
        raise
    except BaseException:
        _fail(
            "TRUSTED_SYNTHETIC_GATE_DEPENDENCY_DRIFT",
            "A retained dependency anchor changed around the gate stage.",
            stage=stage,
            cleanup_safe=False,
        )
    _directory_identity(root / ".venv", stage=stage)


def _trusted_synthetic_gate_module_inventory(*, stage: str) -> dict[str, object]:
    ordered_values: list[dict[str, str]] = []
    for relative in sorted(REDUCED_WORKER_MODULE_MEMBERS):
        module_path = PurePosixPath(relative)
        if module_path.suffix != ".py" or not module_path.parts or module_path.parts[0] != "mrie":
            _fail(
                "TRUSTED_SYNTHETIC_GATE_MODULE_INVENTORY_INVALID",
                "The frozen stage-probe module allowlist is invalid.",
                stage=stage,
            )
        if module_path.name == "__init__.py":
            module = ".".join(module_path.parts[:-1])
            origin_kind = "PACKAGE_INIT"
        else:
            module = ".".join((*module_path.parts[:-1], module_path.stem))
            origin_kind = "SOURCE_MODULE"
        if not module or any(not part.isidentifier() for part in module.split(".")):
            _fail(
                "TRUSTED_SYNTHETIC_GATE_MODULE_INVENTORY_INVALID",
                "A frozen stage-probe module name is invalid.",
                stage=stage,
            )
        ordered_values.append(
            {
                "module": module,
                "path": relative,
                "origin_kind": origin_kind,
            }
        )
    payload = _canonical_json_bytes(
        ordered_values,
        maximum=MAX_INVENTORY_PROJECTION_BYTES,
    )
    inventory: dict[str, object] = {
        "count": len(ordered_values),
        "ordered_values": ordered_values,
        "sha256": _sha256(payload),
    }
    if tuple(inventory) != TRUSTED_SYNTHETIC_GATE_MODULE_INVENTORY_KEYS or any(
        tuple(row) != TRUSTED_SYNTHETIC_GATE_MODULE_ROW_KEYS for row in ordered_values
    ):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_MODULE_INVENTORY_INVALID",
            "The frozen stage-probe module inventory lost its ordered schema.",
            stage=stage,
        )
    return inventory


def _reduced_source_stage_target_inventory_sha256(
    source_projection: Mapping[str, object],
    *,
    stage: str,
) -> str:
    materialized_members = source_projection.get("materialized_members")
    if not isinstance(materialized_members, list):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_SOURCE_PROJECTION_INVALID",
            "The disposable-source stage has no reduced Git-archive projection.",
            stage=stage,
        )
    projected_members: list[dict[str, object]] = []
    observed_paths: set[str] = set()
    for member in materialized_members:
        if not isinstance(member, Mapping):
            _fail(
                "TRUSTED_SYNTHETIC_GATE_SOURCE_PROJECTION_INVALID",
                "A reduced Git-archive member is invalid.",
                stage=stage,
            )
        path = member.get("path")
        byte_count = member.get("bytes")
        digest = member.get("sha256")
        if path == "pyproject.toml":
            continue
        if (
            not isinstance(path, str)
            or not path.startswith("src/")
            or isinstance(byte_count, bool)
            or not isinstance(byte_count, int)
            or byte_count < 1
            or not isinstance(digest, str)
            or not SHA256_PATTERN.fullmatch(digest)
        ):
            _fail(
                "TRUSTED_SYNTHETIC_GATE_SOURCE_PROJECTION_INVALID",
                "A reduced Git-archive member cannot bind the source-stage target.",
                stage=stage,
            )
        relative = path.removeprefix("src/")
        if relative in observed_paths or relative not in REDUCED_WORKER_MODULE_MEMBERS:
            _fail(
                "TRUSTED_SYNTHETIC_GATE_SOURCE_PROJECTION_INVALID",
                "The source-stage target projection is duplicated or outside its allowlist.",
                stage=stage,
            )
        observed_paths.add(relative)
        projected_members.append(
            {
                "path": relative,
                "bytes": byte_count,
                "sha256": digest,
            }
        )
    projected_members.sort(key=lambda item: str(item["path"]))
    if observed_paths != REDUCED_WORKER_MODULE_MEMBERS:
        _fail(
            "TRUSTED_SYNTHETIC_GATE_SOURCE_PROJECTION_INVALID",
            "The source-stage target projection is incomplete.",
            stage=stage,
        )
    return _sha256(
        _canonical_json_bytes(
            projected_members,
            maximum=MAX_INVENTORY_PROJECTION_BYTES,
        )
    )


def _trusted_synthetic_gate_stage_probe_binding(
    plan: ReproductionPlan,
    runtime_lease: DependencyRuntimeLease,
    *,
    gate_stage: str,
    stage_target: Path,
    expected_inventory_sha256: str,
    monotonic_deadline: float,
    stage: str,
) -> tuple[dict[str, object], dict[str, object], DirectoryIdentity]:
    expected_relative = (
        PurePosixPath("source/src")
        if gate_stage == "DISPOSABLE_SOURCE"
        else PurePosixPath("worker-site")
    )
    expected_target = plan.layout.scratch / Path(expected_relative)
    absolute_target = Path(os.path.abspath(stage_target))
    if (
        gate_stage not in TRUSTED_SYNTHETIC_GATE_STAGES
        or absolute_target != Path(os.path.abspath(expected_target))
        or not isinstance(expected_inventory_sha256, str)
        or not SHA256_PATTERN.fullmatch(expected_inventory_sha256)
    ):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_STAGE_TARGET_INVALID",
            "A gate stage was not bound to its exact disposable target.",
            stage=stage,
        )
    _require_gate_runtime_lease_bound(runtime_lease, plan.root, stage=stage)
    dependency_site = _validated_dependency_site(plan.root, stage=stage)
    dependency_identity = _directory_identity(dependency_site, stage=stage)
    target_identity = _directory_identity(absolute_target, stage=stage)
    target_inventory = _tree_inventory(
        absolute_target,
        plan.root,
        monotonic_deadline=monotonic_deadline,
    )
    if target_inventory.get("sha256") != expected_inventory_sha256:
        _fail(
            "TRUSTED_SYNTHETIC_GATE_STAGE_TARGET_DRIFT",
            "The gate stage target does not match its independently derived inventory.",
            stage=stage,
        )
    bootstrap_bytes = TRUSTED_SYNTHETIC_GATE_STAGE_PROBE_BOOTSTRAP_BYTE_COUNT
    bootstrap_sha256 = TRUSTED_SYNTHETIC_GATE_STAGE_PROBE_BOOTSTRAP_SHA256
    origin_policy_sha256 = TRUSTED_SYNTHETIC_GATE_STAGE_PROBE_NATIVE_ORIGIN_POLICY_SHA256
    if (
        isinstance(bootstrap_bytes, bool)
        or not isinstance(bootstrap_bytes, int)
        or bootstrap_bytes < 1
        or not isinstance(bootstrap_sha256, str)
        or not SHA256_PATTERN.fullmatch(bootstrap_sha256)
        or not isinstance(origin_policy_sha256, str)
        or not SHA256_PATTERN.fullmatch(origin_policy_sha256)
    ):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_STAGE_PROBE_IDENTITY_UNSET",
            "The exact stage-probe bootstrap or native-origin policy identity remains unset.",
            stage=stage,
        )
    target_mapping = {
        "path": str(absolute_target),
        "device": target_identity.device,
        "inode": target_identity.inode,
    }
    dependency_mapping = {
        "path": str(dependency_site),
        "device": dependency_identity.device,
        "inode": dependency_identity.inode,
    }
    module_inventory = _trusted_synthetic_gate_module_inventory(stage=stage)
    bootstrap_identity = {
        "bytes": bootstrap_bytes,
        "sha256": bootstrap_sha256,
    }
    binding: dict[str, object] = {
        "kind": gate_stage,
        "target_root": str(absolute_target),
        "target_identity": dict(target_mapping),
        "target_inventory": target_inventory,
        "working_directory": dict(target_mapping),
        "dependency_site": dependency_mapping,
        "module_inventory": module_inventory,
        "origin_policy_sha256": origin_policy_sha256,
        "bootstrap_identity": bootstrap_identity,
    }
    if (
        tuple(binding) != TRUSTED_SYNTHETIC_GATE_STAGE_PROBE_BINDING_KEYS
        or tuple(target_mapping) != TRUSTED_SYNTHETIC_GATE_PATH_IDENTITY_KEYS
        or tuple(target_inventory) != TRUSTED_SYNTHETIC_GATE_TREE_INVENTORY_KEYS
        or tuple(dependency_mapping) != TRUSTED_SYNTHETIC_GATE_PATH_IDENTITY_KEYS
        or tuple(module_inventory) != TRUSTED_SYNTHETIC_GATE_MODULE_INVENTORY_KEYS
        or tuple(bootstrap_identity) != TRUSTED_SYNTHETIC_GATE_BOOTSTRAP_IDENTITY_KEYS
    ):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_STAGE_PROBE_SCHEMA_INVALID",
            "The stage-probe binding lost its exact ordered schema.",
            stage=stage,
        )
    return binding, target_inventory, target_identity


def _trusted_synthetic_gate_identities(
    plan: ReproductionPlan,
    runtime_lease: DependencyRuntimeLease,
    *,
    monotonic_deadline: float,
    stage: str,
) -> tuple[dict[str, dict[str, object]], dict[str, object]]:
    """Bind every exact file plus the retained source/dependency trees."""
    _require_gate_runtime_lease_bound(runtime_lease, plan.root, stage=stage)
    source_inventory = _tree_inventory(
        plan.root / Path(TRUSTED_SYNTHETIC_GATE_SOURCE_RELATIVE_PATH),
        plan.root,
        monotonic_deadline=monotonic_deadline,
    )
    powershell_mapping = PROJECT_STANDARD_POWERSHELL7_IDENTITY
    if not isinstance(powershell_mapping, Mapping) or not isinstance(
        powershell_mapping.get("path"), str
    ):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_IDENTITY_UNSET",
            "The exact project-standard PowerShell 7 identity remains unset.",
            stage=stage,
        )
    powershell7_path = Path(os.path.abspath(str(powershell_mapping["path"])))
    if powershell7_path.name.casefold() != "pwsh.exe":
        _fail(
            "TRUSTED_SYNTHETIC_GATE_IDENTITY_INVALID",
            "The exact PowerShell 7 identity is not pwsh.exe.",
            stage=stage,
        )
    specifications = (
        ("powershell7_identity", PROJECT_STANDARD_POWERSHELL7_IDENTITY, None),
        (
            "gate_identity",
            TRUSTED_SYNTHETIC_GATE_SCRIPT_IDENTITY,
            plan.root / Path(TRUSTED_SYNTHETIC_GATE_SCRIPT_RELATIVE_PATH),
        ),
        (
            "doctor_identity",
            TRUSTED_SYNTHETIC_GATE_DOCTOR_IDENTITY,
            plan.root / Path(TRUSTED_SYNTHETIC_GATE_DOCTOR_RELATIVE_PATH),
        ),
        (
            "test_identity",
            TRUSTED_SYNTHETIC_GATE_TEST_IDENTITY,
            plan.root / Path(TRUSTED_SYNTHETIC_GATE_TEST_RELATIVE_PATH),
        ),
        (
            "runtime_identity",
            TRUSTED_SYNTHETIC_GATE_RUNTIME_IDENTITY,
            plan.root / Path(TRUSTED_SYNTHETIC_GATE_RUNTIME_RELATIVE_PATH),
        ),
        (
            "dependency_identity",
            TRUSTED_SYNTHETIC_GATE_DEPENDENCY_IDENTITY,
            plan.root / Path(TRUSTED_SYNTHETIC_GATE_DEPENDENCY_RELATIVE_PATH),
        ),
        (
            "source_identity",
            TRUSTED_SYNTHETIC_GATE_SOURCE_IDENTITY,
            plan.root / Path(TRUSTED_SYNTHETIC_GATE_SOURCE_RELATIVE_PATH),
        ),
        ("git_identity", TRUSTED_SYNTHETIC_GATE_GIT_IDENTITY, TRUSTED_SYNTHETIC_GATE_GIT_PATH),
    )
    identities = {
        name: _trusted_gate_identity(
            name,
            value,
            root=plan.root,
            expected_path=expected_path,
            powershell7_path=powershell7_path,
            source_inventory=source_inventory,
            stage=stage,
        )
        for name, value, expected_path in specifications
    }
    return identities, source_inventory


def _trusted_synthetic_gate_plan_contract(
    *,
    claim_nonce: str,
) -> tuple[dict[str, object], dict[str, object], dict[str, object], dict[str, object]]:
    job_contract = _worker_job_contract(claim_nonce=claim_nonce)
    handle_contract = _worker_handle_contract()
    network_contract = {
        "policy": "PROHIBITED",
        "protocols": "NONE",
        "remote_endpoints": "NONE",
        "proxy_environment": "ABSENT",
        "result_required": "PROHIBITED_AND_UNOBSERVED",
    }
    protected_reference_contract = {
        "admission": (
            "DECLARED_PATHS_ARGUMENTS_ENVIRONMENT_HANDLES_AND_PLAN_REJECTED_BEFORE_PROCESS_CREATE"
        ),
        "protected_roots": list(TRUSTED_SYNTHETIC_GATE_PROTECTED_ROOTS),
        "aliases": "REJECT",
        "handles": "PROHIBITED",
        "result_required": "REFUSED_BEFORE_PROCESS_CREATE",
    }
    expected_job = {
        "admission": "PROC_THREAD_ATTRIBUTE_JOB_LIST_AT_CREATE",
        "creation": "CREATE_SUSPENDED",
        "resume": "ONLY_AFTER_ATOMIC_JOB_ASSIGNMENT",
        "name": f"Local\\MRIE_PHASE3D_SYNTHETIC_{claim_nonce}",
        "worker_query_before_plan": True,
        "kill_on_close": True,
        "active_process_limit": 16,
        "pass_requires": [
            "JOB_MEMBERSHIP_CONFIRMED",
            "LIMITS_CONFIRMED",
            "PROCESS_TREE_STATUS_EMPTY",
            "ACTIVE_PROCESSES_AFTER_ZERO",
        ],
    }
    expected_handles = {
        "inheritance": "PROC_THREAD_ATTRIBUTE_HANDLE_LIST_ONLY",
        "inherited_handles": ["STDIN_NUL_READ", "STDOUT_PIPE_WRITE", "STDERR_PIPE_WRITE"],
        "parent_retained_handles": ["GIT_CONFIG", "DEPENDENCY_RUNTIME", "DIRECTORIES"],
        "protected_data_handles": "PROHIBITED",
    }
    if job_contract != expected_job or handle_contract != expected_handles:
        _fail(
            "TRUSTED_SYNTHETIC_GATE_CONTAINMENT_CONTRACT_DRIFT",
            "The gate Job or inherited-handle contract drifted.",
            stage="TRUSTED_SYNTHETIC_GATE_PLAN",
        )
    return job_contract, handle_contract, network_contract, protected_reference_contract


def _run_trusted_synthetic_runtime_gate(
    plan: ReproductionPlan,
    command_refs: list[dict[str, object]],
    *,
    gate_stage: str,
    ordinal: int,
    stage_target: Path,
    expected_inventory_sha256: str,
    base_environment: Mapping[str, str],
    runtime_lease: DependencyRuntimeLease,
    monotonic_deadline: float,
    process_tree_safety: ProcessTreeSafety,
) -> dict[str, object]:
    """Issue and verify one authenticated, nonterminal trusted-synthetic gate stage."""
    stage = "TRUSTED_SYNTHETIC_RUNTIME_GATE"
    if (
        plan.mode != "REHEARSAL"
        or plan.assurance_profile != TRUSTED_SYNTHETIC_ASSURANCE_PROFILE
        or gate_stage not in TRUSTED_SYNTHETIC_GATE_STAGES
        or ordinal != TRUSTED_SYNTHETIC_GATE_STAGES.index(gate_stage) + 1
        or any(name in base_environment for name in TRUSTED_SYNTHETIC_GATE_LAUNCH_ENVIRONMENT)
        or "PYTHONPYCACHEPREFIX" in base_environment
    ):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_STAGE_INVALID",
            "A trusted-synthetic gate stage is not the exact frozen rehearsal stage.",
            stage=stage,
        )
    identities, source_inventory_before = _trusted_synthetic_gate_identities(
        plan,
        runtime_lease,
        monotonic_deadline=monotonic_deadline,
        stage=stage,
    )
    stage_probe_binding, stage_target_inventory_before, stage_target_identity = (
        _trusted_synthetic_gate_stage_probe_binding(
            plan,
            runtime_lease,
            gate_stage=gate_stage,
            stage_target=stage_target,
            expected_inventory_sha256=expected_inventory_sha256,
            monotonic_deadline=monotonic_deadline,
            stage=stage,
        )
    )
    gate_directory = _create_directories(plan.layout.scratch, PurePosixPath("runtime-gate"))
    stem = "disposable-source" if gate_stage == "DISPOSABLE_SOURCE" else "activated-runtime"
    gate_plan_path = gate_directory / f"{stem}-plan.json"
    gate_claim_path = gate_directory / f"{stem}-claim.json"
    gate_claim_consumption_path = gate_directory / f"{stem}-claim-consumption.json"
    if os.path.lexists(gate_claim_consumption_path):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_CLAIM_REPLAY",
            "The stage claim-consumption record already exists.",
            stage=stage,
        )
    bytecode_cache, bytecode_cache_identity = _create_owned_directory(
        gate_directory,
        f"{stem}-bytecode-cache",
    )
    bytecode_cache_before = _streaming_tree_inventory(
        bytecode_cache,
        plan.root,
        monotonic_deadline=monotonic_deadline,
        stage=stage,
    )
    if any(
        bytecode_cache_before[key] != 0 for key in ("file_count", "directory_count", "total_bytes")
    ):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_BYTECODE_CACHE_NOT_EMPTY",
            "The stage-specific bytecode cache was not created empty.",
            stage=stage,
        )
    bytecode_cache_contract = {
        "path": str(bytecode_cache),
        "device": bytecode_cache_identity.device,
        "inode": bytecode_cache_identity.inode,
        "initial_entry_count": 0,
        "required_final_entry_count": 0,
        "policy": "FRESH_EMPTY_ISOLATED_AND_REMAINS_EMPTY",
    }
    claim_consumption_contract = {
        "path": str(gate_claim_consumption_path),
        "schema_version": TRUSTED_SYNTHETIC_GATE_CLAIM_CONSUMPTION_SCHEMA_VERSION,
        "status": "CLAIM_CONSUMPTION_REQUIRED_NONTERMINAL",
        "creation": "CREATE_NEW_BEFORE_ANY_PYTHON_CHILD",
        "flush": "FLUSH_TO_DISK_BEFORE_ANY_PYTHON_CHILD",
        "collision": "REFUSE_BEFORE_ANY_PYTHON_CHILD",
    }
    if (
        tuple(bytecode_cache_contract) != TRUSTED_SYNTHETIC_GATE_BYTECODE_CACHE_CONTRACT_KEYS
        or tuple(claim_consumption_contract)
        != TRUSTED_SYNTHETIC_GATE_CLAIM_CONSUMPTION_CONTRACT_KEYS
    ):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_AUXILIARY_CONTRACT_INVALID",
            "A gate cache or claim-consumption contract lost its ordered schema.",
            stage=stage,
        )
    claim_nonce = secrets.token_hex(32)
    job_contract, handle_contract, network_contract, protected_reference_contract = (
        _trusted_synthetic_gate_plan_contract(claim_nonce=claim_nonce)
    )
    arguments = [
        str(identities["powershell7_identity"]["path"]),
        "-NoLogo",
        "-NoProfile",
        "-NonInteractive",
        "-File",
        str(plan.root / Path(TRUSTED_SYNTHETIC_GATE_SCRIPT_RELATIVE_PATH)),
        TRUSTED_SYNTHETIC_GATE_SELECTOR,
    ]
    command_sha256 = _sha256(_canonical_json_bytes(arguments))
    selector_values = list(TRUSTED_SYNTHETIC_GATE_TEST_SELECTORS)
    base_environment_copy = dict(base_environment)
    base_environment_copy["PYTHONPYCACHEPREFIX"] = str(bytecode_cache)
    base_environment_projection = _environment_identity_projection(base_environment_copy)
    base_environment_sha256 = _sha256(_canonical_json_bytes(base_environment_projection))
    cwd_identity = _directory_identity(plan.root, stage=stage)
    if monotonic_deadline - time.monotonic() < MAX_TRUSTED_SYNTHETIC_GATE_OUTER_SECONDS:
        _fail(
            "TRUSTED_SYNTHETIC_GATE_DEADLINE_RESERVE_INSUFFICIENT",
            "A gate stage cannot launch without its complete work and recovery reserve.",
            stage=stage,
        )
    stage_monotonic_deadline = time.monotonic() + MAX_TRUSTED_SYNTHETIC_GATE_SECONDS
    deadline_utc = (
        (datetime.now(UTC) + timedelta(seconds=MAX_TRUSTED_SYNTHETIC_GATE_SECONDS))
        .isoformat(timespec="microseconds")
        .replace("+00:00", "Z")
    )
    canonical_cwd = {
        "path": str(plan.root),
        "device": cwd_identity.device,
        "inode": cwd_identity.inode,
    }
    gate_plan: dict[str, object] = {
        "schema_version": TRUSTED_SYNTHETIC_GATE_PLAN_SCHEMA_VERSION,
        "status": "GATE_PLAN_ISSUED_NONTERMINAL",
        "stage": gate_stage,
        "ordinal": ordinal,
        "authorized_root": str(plan.root),
        **identities,
        "stage_probe_binding": stage_probe_binding,
        "bytecode_cache_contract": bytecode_cache_contract,
        "claim_consumption_contract": claim_consumption_contract,
        "canonical_argv": {
            "ordered_values": arguments,
            "sha256": command_sha256,
        },
        "canonical_environment": {
            "base_environment_sha256": base_environment_sha256,
            "ordered_base_names": [row["name"] for row in base_environment_projection],
            "launch_binding_names": list(TRUSTED_SYNTHETIC_GATE_LAUNCH_ENVIRONMENT),
        },
        "canonical_cwd": canonical_cwd,
        "command_sha256": command_sha256,
        "selector_inventory": {
            "count": 2,
            "ordered_values": selector_values,
            "sha256": _sha256(_canonical_json_bytes(selector_values)),
        },
        "deadline_contract": {
            "deadline_utc": deadline_utc,
            "work_seconds": MAX_TRUSTED_SYNTHETIC_GATE_SECONDS,
            "cleanup_grace_seconds": MAX_CLEANUP_GRACE_SECONDS,
            "evidence_grace_seconds": MAX_EVIDENCE_GRACE_SECONDS,
            "outer_timeout_seconds": MAX_TRUSTED_SYNTHETIC_GATE_OUTER_SECONDS,
        },
        "capture_contract": {
            "stdout_hard_limit_bytes": MAX_STREAM_BYTES,
            "stdout_retain_limit_bytes": MAX_TRUSTED_SYNTHETIC_GATE_RESULT_BYTES,
            "stderr_hard_limit_bytes": MAX_STREAM_BYTES,
            "complete_result_required": True,
        },
        "job_contract": job_contract,
        "handle_contract": handle_contract,
        "network_contract": network_contract,
        "protected_reference_contract": protected_reference_contract,
    }
    gate_plan |= _reduced_assurance_disclosures(process_tree_containment="UNPROVABLE")
    if tuple(gate_plan) != TRUSTED_SYNTHETIC_GATE_PLAN_KEYS:
        _fail(
            "TRUSTED_SYNTHETIC_GATE_PLAN_KEYS_INVALID",
            "The gate plan lost its exact ordered key contract.",
            stage=stage,
        )
    plan_payload = _trusted_gate_ordered_json_bytes(
        gate_plan,
        maximum=MAX_TRUSTED_SYNTHETIC_GATE_PLAN_BYTES,
        stage=stage,
    )
    plan_sha256 = _sha256(plan_payload)
    launch_secret = bytearray(secrets.token_bytes(LAUNCH_SECRET_BYTES))
    gate_claim: dict[str, object] = {
        "schema_version": TRUSTED_SYNTHETIC_GATE_CLAIM_SCHEMA_VERSION,
        "status": "GATE_CLAIM_ISSUED_NONTERMINAL",
        "stage": gate_stage,
        "ordinal": ordinal,
        "claim_nonce": claim_nonce,
        "parent_pid": os.getpid(),
        "plan_path": str(gate_plan_path),
        "plan_sha256": plan_sha256,
        "command_sha256": command_sha256,
        "monotonic_deadline": stage_monotonic_deadline,
        "launch_secret_sha256": _sha256(launch_secret),
        "environment_sha256": base_environment_sha256,
        "plan_hmac_sha256": hmac.new(
            launch_secret,
            plan_payload,
            hashlib.sha256,
        )
        .hexdigest()
        .upper(),
    }
    gate_claim |= _reduced_assurance_disclosures(process_tree_containment="UNPROVABLE")
    if tuple(gate_claim) != TRUSTED_SYNTHETIC_GATE_CLAIM_KEYS:
        _fail(
            "TRUSTED_SYNTHETIC_GATE_CLAIM_KEYS_INVALID",
            "The gate claim lost its exact ordered key contract.",
            stage=stage,
        )
    claim_payload = _trusted_gate_ordered_json_bytes(
        gate_claim,
        maximum=MAX_TRUSTED_SYNTHETIC_GATE_CLAIM_BYTES,
        stage=stage,
    )
    claim_sha256 = _sha256(claim_payload)
    launch_secret_text = launch_secret.hex().upper()
    launch_secret_environment_sha256 = _sha256(launch_secret_text.encode("utf-8"))
    operational_plan = {
        key: value for key, value in gate_plan.items() if key != "protected_reference_contract"
    }
    launch_environment = base_environment_copy | {
        "MRIE_PHASE3D_GATE_PLAN": str(gate_plan_path),
        "MRIE_PHASE3D_GATE_PLAN_SHA256": plan_sha256,
        "MRIE_PHASE3D_GATE_CLAIM": str(gate_claim_path),
        "MRIE_PHASE3D_GATE_CLAIM_SHA256": claim_sha256,
        "MRIE_PHASE3D_GATE_LAUNCH_SECRET": launch_secret_text,
    }
    expected_launch_environment_projection = _environment_identity_projection(launch_environment)
    _require_no_protected_references(
        {
            "plan": operational_plan,
            "claim": gate_claim,
            "arguments": arguments,
            "environment": launch_environment,
            "working_directory": plan.root,
            "handles": handle_contract,
            "aliases": protected_reference_contract["aliases"],
        },
        stage=stage,
        root=plan.root,
    )
    if (
        _write_new(gate_plan_path, plan_payload, plan.root, stage=stage) != plan_sha256
        or _write_new(gate_claim_path, claim_payload, plan.root, stage=stage) != claim_sha256
    ):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_PUBLICATION_DRIFT",
            "The gate plan or claim changed during create-once publication.",
            stage=stage,
        )
    if monotonic_deadline - time.monotonic() < MAX_TRUSTED_SYNTHETIC_GATE_OUTER_SECONDS:
        _fail(
            "TRUSTED_SYNTHETIC_GATE_DEADLINE_RESERVE_INSUFFICIENT",
            "The complete gate reserve was no longer available immediately before launch.",
            stage=stage,
        )
    result: CommandResult | None = None
    try:
        result = _run_tracked_job(
            arguments,
            cwd=plan.root,
            environment=launch_environment,
            timeout_seconds=MAX_TRUSTED_SYNTHETIC_GATE_OUTER_SECONDS,
            process_tree_safety=process_tree_safety,
            retain_stdout_bytes=MAX_TRUSTED_SYNTHETIC_GATE_RESULT_BYTES,
            job_name=str(job_contract["name"]),
        )
    finally:
        with _defer_sigint_during_native_transition():
            for index in range(len(launch_secret)):
                launch_secret[index] = 0
            for name in TRUSTED_SYNTHETIC_GATE_LAUNCH_ENVIRONMENT:
                launch_environment.pop(name, None)
    if result is None:
        _fail(
            "TRUSTED_SYNTHETIC_GATE_RESULT_MISSING",
            "The gate launch produced no bounded command result.",
            stage=stage,
            cleanup_safe=False,
        )
    command_reference = _record_command(
        plan.layout,
        plan.root,
        len(command_refs) + 1,
        result,
    )
    command_refs.append(command_reference)
    observed_invocation = result.invocation_identity
    observed_environment = observed_invocation.get("environment", {})
    observed_rows = observed_environment.get("ordered_entries", [])
    secret_rows = [
        row
        for row in observed_rows
        if isinstance(row, Mapping) and row.get("name") == "MRIE_PHASE3D_GATE_LAUNCH_SECRET"
    ]
    if (
        result.exit_code != 0
        or result.classification != "EXITED"
        or result.termination_reason is not None
        or result.capture_status != "COMPLETE"
        or not _command_tree_proved_empty(result)
        or result.stderr.total_bytes != 0
        or result.stderr.exceeded_limit
        or result.stdout.exceeded_limit
        or result.stdout.complete_payload is None
        or observed_invocation.get("argv", {}).get("sha256") != command_sha256
        or observed_invocation.get("working_directory") != canonical_cwd
        or observed_invocation.get("executable", {}).get("path")
        != identities["powershell7_identity"]["path"]
        or observed_invocation.get("executable", {}).get("bytes")
        != identities["powershell7_identity"]["bytes"]
        or observed_invocation.get("executable", {}).get("content_sha256")
        != identities["powershell7_identity"]["sha256"]
        or observed_rows != expected_launch_environment_projection
        or len(secret_rows) != 1
        or secret_rows[0].get("value_utf8_bytes") != 64
        or secret_rows[0].get("value_sha256") != launch_secret_environment_sha256
    ):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_COMMAND_INVALID",
            "The gate command lost its exact launch, capture, or Job containment contract.",
            stage=stage,
        )
    stdout_payload = result.stdout.complete_payload
    if (
        len(stdout_payload) < 2
        or not stdout_payload.endswith(b"\n")
        or stdout_payload.endswith(b"\r\n")
        or b"\n" in stdout_payload[:-1]
    ):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_RESULT_INVALID",
            "The gate result is not one exact LF-terminated JSON object.",
            stage=stage,
        )
    gate_result = _load_exact_trusted_gate_result(
        stdout_payload[:-1],
        stage=stage,
    )
    consumption_payload = _read_direct_file(
        gate_claim_consumption_path,
        plan.root,
        maximum=MAX_TRUSTED_SYNTHETIC_GATE_CLAIM_BYTES,
        stage=stage,
    )
    consumption_record = _load_exact_trusted_gate_claim_consumption(
        consumption_payload,
        stage=stage,
    )
    consumed_at_utc = consumption_record.get("consumed_at_utc")
    try:
        if (
            not isinstance(consumed_at_utc, str)
            or re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{6}Z", consumed_at_utc) is None
        ):
            raise ValueError("noncanonical claim-consumption timestamp")
        datetime.strptime(consumed_at_utc, "%Y-%m-%dT%H:%M:%S.%fZ")
    except ValueError:
        _fail(
            "TRUSTED_SYNTHETIC_GATE_CLAIM_CONSUMPTION_INVALID",
            "The gate claim-consumption timestamp is invalid.",
            stage=stage,
        )
    expected_consumption_record = {
        "schema_version": TRUSTED_SYNTHETIC_GATE_CLAIM_CONSUMPTION_SCHEMA_VERSION,
        "status": "GATE_CLAIM_CONSUMED_NONTERMINAL",
        "stage": gate_stage,
        "ordinal": ordinal,
        "claim_nonce": claim_nonce,
        "parent_pid": os.getpid(),
        "plan_sha256": plan_sha256,
        "claim_sha256": claim_sha256,
        "consumed_at_utc": consumed_at_utc,
    }
    if consumption_record != expected_consumption_record:
        _fail(
            "TRUSTED_SYNTHETIC_GATE_CLAIM_CONSUMPTION_INVALID",
            "The gate claim-consumption record does not bind the issued claim.",
            stage=stage,
        )
    consumption_reference = {
        "path": str(gate_claim_consumption_path),
        "bytes": len(consumption_payload),
        "sha256": _sha256(consumption_payload),
    }
    observed_consumption_reference = gate_result.get("claim_consumption")
    stage_probe_result_sha256 = gate_result.get("stage_probe_result_sha256")
    stage_probe_binding_sha256 = _sha256(
        _trusted_gate_ordered_json_bytes(
            stage_probe_binding,
            maximum=MAX_TRUSTED_SYNTHETIC_GATE_PLAN_BYTES,
            stage=stage,
        )
    )
    if (
        not isinstance(observed_consumption_reference, dict)
        or tuple(observed_consumption_reference) != TRUSTED_SYNTHETIC_GATE_REFERENCE_KEYS
        or observed_consumption_reference != consumption_reference
        or not isinstance(stage_probe_result_sha256, str)
        or not SHA256_PATTERN.fullmatch(stage_probe_result_sha256)
    ):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_RESULT_INVALID",
            "The gate result does not bind its probe or consumed one-shot claim.",
            stage=stage,
        )
    expected_result = {
        "schema_version": TRUSTED_SYNTHETIC_GATE_RESULT_SCHEMA_VERSION,
        "status": "GATE_VERIFIED_NONTERMINAL",
        "stage": gate_stage,
        "plan_sha256": plan_sha256,
        "claim_sha256": claim_sha256,
        "command_sha256": command_sha256,
        "doctor_status": "VERIFIED_NONTERMINAL",
        "test_status": "VERIFIED_NONTERMINAL",
        "runtime_identity_sha256": identities["runtime_identity"]["sha256"],
        "dependency_identity_sha256": identities["dependency_identity"]["sha256"],
        "source_identity_sha256": identities["source_identity"]["sha256"],
        "git_identity_sha256": identities["git_identity"]["sha256"],
        "stage_probe_status": "VERIFIED_NONTERMINAL",
        "stage_probe_binding_sha256": stage_probe_binding_sha256,
        "stage_runtime_tree_sha256": expected_inventory_sha256,
        "stage_probe_result_sha256": stage_probe_result_sha256,
        "claim_consumption": consumption_reference,
        "network_status": "PROHIBITED_AND_UNOBSERVED",
        "protected_reference_status": "REFUSED_BEFORE_PROCESS_CREATE",
    }
    expected_result |= _reduced_assurance_disclosures(process_tree_containment="UNPROVABLE")
    _validate_reduced_assurance_disclosures(
        gate_result,
        process_tree_containment="UNPROVABLE",
        stage=stage,
    )
    if gate_result != expected_result:
        _fail(
            "TRUSTED_SYNTHETIC_GATE_RESULT_INVALID",
            "The gate did not return the exact nonterminal verified result.",
            stage=stage,
        )
    _require_gate_runtime_lease_bound(runtime_lease, plan.root, stage=stage)
    source_inventory_after = _tree_inventory(
        plan.root / Path(TRUSTED_SYNTHETIC_GATE_SOURCE_RELATIVE_PATH),
        plan.root,
        monotonic_deadline=monotonic_deadline,
    )
    if source_inventory_after != source_inventory_before:
        _fail(
            "TRUSTED_SYNTHETIC_GATE_SOURCE_DRIFT",
            "The source tree changed during a gate stage.",
            stage=stage,
        )
    _require_same_directory(stage_target, stage_target_identity, stage=stage)
    stage_target_inventory_after = _tree_inventory(
        stage_target,
        plan.root,
        monotonic_deadline=monotonic_deadline,
    )
    if stage_target_inventory_after != stage_target_inventory_before:
        _fail(
            "TRUSTED_SYNTHETIC_GATE_STAGE_TARGET_DRIFT",
            "The exact stage runtime tree changed during its gate probe.",
            stage=stage,
        )
    _require_same_directory(bytecode_cache, bytecode_cache_identity, stage=stage)
    bytecode_cache_after = _streaming_tree_inventory(
        bytecode_cache,
        plan.root,
        monotonic_deadline=monotonic_deadline,
        stage=stage,
    )
    if any(
        bytecode_cache_after[key] != 0 for key in ("file_count", "directory_count", "total_bytes")
    ):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_BYTECODE_CACHE_MUTATED",
            "A gate child wrote into the isolated bytecode cache.",
            stage=stage,
        )
    summary: dict[str, object] = {
        "schema_version": TRUSTED_SYNTHETIC_GATE_RESULT_SCHEMA_VERSION,
        "status": "GATE_VERIFIED_NONTERMINAL",
        "stage": gate_stage,
        "ordinal": ordinal,
        "plan": {
            "path": gate_plan_path.relative_to(plan.root).as_posix(),
            "bytes": len(plan_payload),
            "sha256": plan_sha256,
        },
        "claim": {
            "path": gate_claim_path.relative_to(plan.root).as_posix(),
            "bytes": len(claim_payload),
            "sha256": claim_sha256,
        },
        "canonical_cwd": canonical_cwd,
        "stage_probe_binding": stage_probe_binding,
        "bytecode_cache_contract": bytecode_cache_contract,
        "claim_consumption_contract": claim_consumption_contract,
        "command_sha256": command_sha256,
        "command_evidence_ordinal": len(command_refs),
        "identity_bindings": identities,
        "result": gate_result,
        "job_membership": "CONFIRMED",
        "process_tree_status": "EMPTY",
        "capture_status": "COMPLETE",
    }
    summary |= _reduced_assurance_disclosures(
        process_tree_containment="WINDOWS_JOB_OBJECT_ENFORCED"
    )
    if tuple(summary) != TRUSTED_SYNTHETIC_GATE_STAGE_SUMMARY_KEYS:
        _fail(
            "TRUSTED_SYNTHETIC_GATE_SUMMARY_KEYS_INVALID",
            "The gate stage summary lost its exact ordered key contract.",
            stage=stage,
        )
    return summary


def _provision_rehearsal_runtime(
    plan: ReproductionPlan,
    command_refs: list[dict[str, object]],
    *,
    monotonic_deadline: float,
    process_tree_safety: ProcessTreeSafety,
    runtime_lease: DependencyRuntimeLease,
) -> tuple[Path, Path, dict[str, object]]:
    if plan.git is None or not isinstance(plan.git.get("head"), str):
        _fail(
            "REHEARSAL_SOURCE_IDENTITY_MISSING",
            "Rehearsal source identity is absent.",
            stage="RUNTIME",
        )
    dependency_site = _validated_dependency_site(plan.root, stage="RUNTIME")
    source, source_identity, source_sha, source_projection = _archive_source_commit(
        plan,
        command_refs,
        commit=str(plan.git["head"]),
        monotonic_deadline=monotonic_deadline,
        process_tree_safety=process_tree_safety,
    )
    source_stage_inventory_sha256 = _reduced_source_stage_target_inventory_sha256(
        source_projection,
        stage="TRUSTED_SYNTHETIC_RUNTIME_GATE",
    )
    runtime_temp = _create_directories(plan.layout.scratch, PurePosixPath("temp"))
    environment = _scrubbed_environment(runtime_temp)
    environment["PSModulePath"] = str(runtime_temp)
    gate_summaries = [
        _run_trusted_synthetic_runtime_gate(
            plan,
            command_refs,
            gate_stage="DISPOSABLE_SOURCE",
            ordinal=1,
            stage_target=source / "src",
            expected_inventory_sha256=source_stage_inventory_sha256,
            base_environment=environment,
            runtime_lease=runtime_lease,
            monotonic_deadline=monotonic_deadline,
            process_tree_safety=process_tree_safety,
        )
    ]
    worker_site, wheel_sha, site_sha, reduced_projection = _build_offline_project_wheel(
        plan,
        command_refs,
        python=Path(sys.executable),
        source=source,
        source_identity=source_identity,
        source_projection=source_projection,
        dependency_site=dependency_site,
        environment=environment,
        monotonic_deadline=monotonic_deadline,
        process_tree_safety=process_tree_safety,
    )
    gate_summaries.append(
        _run_trusted_synthetic_runtime_gate(
            plan,
            command_refs,
            gate_stage="ACTIVATED_RUNTIME",
            ordinal=2,
            stage_target=worker_site,
            expected_inventory_sha256=site_sha,
            base_environment=environment,
            runtime_lease=runtime_lease,
            monotonic_deadline=monotonic_deadline,
            process_tree_safety=process_tree_safety,
        )
    )
    gate_command_sha256 = gate_summaries[0]["command_sha256"]
    if (
        [summary["stage"] for summary in gate_summaries] != list(TRUSTED_SYNTHETIC_GATE_STAGES)
        or gate_summaries[1]["command_sha256"] != gate_command_sha256
        or gate_summaries[0]["identity_bindings"] != gate_summaries[1]["identity_bindings"]
        or any(summary["status"] != "GATE_VERIFIED_NONTERMINAL" for summary in gate_summaries)
    ):
        _fail(
            "TRUSTED_SYNTHETIC_GATE_SEQUENCE_INVALID",
            "The two gate stages lost their exact order or shared command identity.",
            stage="TRUSTED_SYNTHETIC_RUNTIME_GATE",
        )
    trusted_synthetic_runtime_gate = {
        "status": "TWO_STAGE_GATE_VERIFIED_NONTERMINAL",
        "final_decision": "NOT_PRODUCED_BY_GATE",
        "ordered_stages": gate_summaries,
        "same_command_sha256": gate_command_sha256,
        "selector_inventory": {
            "count": 2,
            "ordered_values": list(TRUSTED_SYNTHETIC_GATE_TEST_SELECTORS),
            "sha256": _sha256(_canonical_json_bytes(list(TRUSTED_SYNTHETIC_GATE_TEST_SELECTORS))),
        },
    }
    trusted_synthetic_runtime_gate |= _reduced_assurance_disclosures(
        process_tree_containment="WINDOWS_JOB_OBJECT_ENFORCED"
    )
    if tuple(trusted_synthetic_runtime_gate) != TRUSTED_SYNTHETIC_GATE_AGGREGATE_KEYS:
        _fail(
            "TRUSTED_SYNTHETIC_GATE_AGGREGATE_KEYS_INVALID",
            "The two-stage gate summary lost its exact ordered key contract.",
            stage="TRUSTED_SYNTHETIC_RUNTIME_GATE",
        )
    _write_new(
        plan.layout.artifacts / "source-runtime.json",
        _canonical_json_bytes(
            {
                "source_commit": plan.git["head"],
                "source_projection_sha256": source_sha,
                "source_projection": source_projection,
                "source_projection_method": (
                    "FULL_GIT_ARCHIVE_PROVENANCE_WITH_REDUCED_SYNTHETIC_BUILD_PROJECTION"
                ),
                "source_archive_child_ordinal": "000",
                "source_archive_relative_path": (
                    plan.layout.scratch / "children/child-000/work/source.tar"
                )
                .relative_to(plan.root)
                .as_posix(),
                "ambient_git_attributes_and_replace_refs": "EXCLUDED",
                "project_wheel_sha256": wheel_sha,
                "installed_site_sha256": site_sha,
                "reduced_worker_projection": reduced_projection,
                "worker_package_root": worker_site.relative_to(plan.root).as_posix(),
                "dependency_site": dependency_site.relative_to(plan.root).as_posix(),
                "trusted_synthetic_runtime_gate": trusted_synthetic_runtime_gate,
                "network": "PROHIBITED_NO_INDEX_OR_PACKAGE_INSTALLER",
                "installation": "STDLIB_VALIDATED_PURELIB_WHEEL_EXTRACTION",
            }
            | _reduced_assurance_disclosures(process_tree_containment="UNPROVABLE")
        ),
        plan.root,
        stage="RUNTIME",
    )
    return (
        Path(sys.executable),
        plan.root / PYTHON_SCRIPT_RELATIVE_PATH,
        {
            "source_projection_sha256": source_sha,
            "source_projection": source_projection,
            "project_wheel_sha256": wheel_sha,
            "installed_site_sha256": site_sha,
            "reduced_worker_projection": reduced_projection,
            "dependency_site": dependency_site.relative_to(plan.root).as_posix(),
        },
    )


def _write_new_atomic_test_only(
    path: Path,
    payload: bytes,
    root: Path,
    *,
    stage: str,
    monotonic_deadline: float,
    final_reservation: CapacityReservationOwnership,
) -> str:
    """Publish create-once terminal evidence atomically in disposable test roots."""
    _require_grace(monotonic_deadline, stage=stage)
    temporary = path.with_name(f".{path.name}.{secrets.token_hex(16)}.tmp")
    parent_identity = _directory_identity(path.parent, stage=stage)
    temporary_details: os.stat_result | None = None
    temporary_reservation = CapacityReservationOwnership()
    renamed = False
    succeeded = False
    primary: BaseException | None = None
    try:
        with _defer_sigint_during_native_transition():
            _write_new(
                temporary,
                payload,
                root,
                stage=stage,
                reservation_ownership=temporary_reservation,
            )
            temporary_details = temporary.lstat()
        if os.path.lexists(path):
            _fail("OUTPUT_COLLISION", "A create-once evidence path already exists.", stage=stage)
        with _defer_sigint_during_native_transition():
            os.rename(temporary, path)
            renamed = True
        final_details = path.lstat()
        if (
            temporary_details is None
            or _cleanup_entry_identity(final_details) != _cleanup_entry_identity(temporary_details)
            or _is_reparse(final_details)
            or not stat.S_ISREG(final_details.st_mode)
            or final_details.st_nlink != 1
            or final_details.st_size != len(payload)
            or _read_direct_file(
                path,
                root,
                maximum=max(1, len(payload)),
                stage=stage,
                expected_identity=final_details,
            )
            != payload
        ):
            _fail("EVIDENCE_WRITE_DRIFT", "Atomic test evidence drifted.", stage=stage)
        _require_same_directory(path.parent, parent_identity, stage=stage)
        _require_grace(monotonic_deadline, stage=stage)
        succeeded = True
    except BaseException as exc:
        primary = exc

    if succeeded:
        return _sha256(payload)
    cleanup_uncertain = False
    candidates = (temporary, path) if renamed else (temporary,)
    for candidate in candidates:
        if not os.path.lexists(candidate):
            continue
        if temporary_details is None:
            cleanup_uncertain = True
            continue
        try:
            current = candidate.lstat()
            if (
                _is_reparse(current)
                or not stat.S_ISREG(current.st_mode)
                or _cleanup_entry_identity(current) != _cleanup_entry_identity(temporary_details)
            ):
                cleanup_uncertain = True
                continue
            _delete_bound_entry(
                candidate,
                expected_file=current,
                expected_directory=None,
                parent=path.parent,
                parent_identity=parent_identity,
            )
        except BaseException:
            cleanup_uncertain = True
    if not succeeded and not cleanup_uncertain:
        for candidate, ownership in (
            (temporary, temporary_reservation),
            (path, final_reservation),
        ):
            if not ownership.committed:
                continue
            if os.path.lexists(candidate):
                cleanup_uncertain = True
                break
            try:
                _rollback_application_file_reservation(
                    candidate,
                    len(payload),
                    ownership,
                    stage=stage,
                )
            except BaseException as rollback_exc:
                if primary is not None:
                    primary.add_note(
                        "An exact atomic capacity reservation rollback failed: "
                        f"{type(rollback_exc).__name__}."
                    )
                cleanup_uncertain = True
                break
    if cleanup_uncertain:
        _fail(
            "EVIDENCE_TEMP_CLEANUP_UNCERTAIN",
            "Atomic test evidence cleanup could not prove exact rollback.",
            stage=stage,
            cleanup_safe=False,
        )
    if isinstance(primary, FileExistsError):
        _fail("OUTPUT_COLLISION", "A create-once evidence path already exists.", stage=stage)
    if isinstance(primary, OSError):
        _fail(
            "EVIDENCE_ATOMIC_WRITE_FAILED",
            "Create-once test evidence could not be published atomically.",
            stage=stage,
        )
    if primary is not None:
        raise primary
    _fail(
        "EVIDENCE_ATOMIC_WRITE_INCOMPLETE",
        "Create-once test evidence did not reach its commit point.",
        stage=stage,
        cleanup_safe=False,
    )


def _write_new_atomic(
    path: Path,
    payload: bytes,
    root: Path,
    *,
    stage: str,
    monotonic_deadline: float,
) -> str:
    governed = True
    try:
        path.relative_to(EXPECTED_ROOT)
    except ValueError:
        governed = False
    if os.path.lexists(path):
        _fail("OUTPUT_COLLISION", "A create-once evidence path already exists.", stage=stage)
    payload_sha256 = _sha256(payload)
    _require_grace(monotonic_deadline, stage=stage)
    final_reservation = CapacityReservationOwnership()
    if not governed:
        try:
            _reserve_application_file(
                path,
                len(payload),
                stage=stage,
                ownership=final_reservation,
            )
            return _write_new_atomic_test_only(
                path,
                payload,
                root,
                stage=stage,
                monotonic_deadline=monotonic_deadline,
                final_reservation=final_reservation,
            )
        except BaseException as exc:
            if final_reservation.committed and not os.path.lexists(path):
                try:
                    _rollback_application_file_reservation(
                        path,
                        len(payload),
                        final_reservation,
                        stage=stage,
                    )
                except BaseException as rollback_exc:
                    exc.add_note(
                        "An exact atomic-test final reservation rollback failed: "
                        f"{type(rollback_exc).__name__}."
                    )
            raise
    temporary = path.with_name(f".{path.name}.{secrets.token_hex(16)}.tmp")
    temporary_reservation = CapacityReservationOwnership()
    parent_identity: DirectoryIdentity | None = None
    temporary_handle: BinaryIO | None = None
    created: os.stat_result | None = None
    linked = False
    temporary_closed = False
    succeeded = False
    primary: BaseException | None = None
    try:
        _reserve_application_file(
            path,
            len(payload),
            stage=stage,
            ownership=final_reservation,
        )
        _reserve_application_file(
            temporary,
            len(payload),
            stage=stage,
            ownership=temporary_reservation,
        )
        parent_identity = _directory_identity(path.parent, stage=stage)
        with _defer_sigint_during_native_transition():
            temporary_handle, created = _create_bound_new_file(temporary, root, stage=stage)
        if temporary_handle is None or created is None:
            _fail(
                "EVIDENCE_BOUND_CREATE_FAILED",
                "Atomic evidence ownership was not transferred safely.",
                stage=stage,
                cleanup_safe=False,
            )
        temporary_handle.write(payload)
        temporary_handle.flush()
        os.fsync(temporary_handle.fileno())
        temporary_handle.seek(0)
        observed_temporary = temporary_handle.read(len(payload) + 1)
        temporary_open = os.fstat(temporary_handle.fileno())
        temporary_path = temporary.lstat()
        created_identity = DirectoryIdentity(created.st_dev, created.st_ino)
        if (
            observed_temporary != payload
            or DirectoryIdentity(temporary_open.st_dev, temporary_open.st_ino) != created_identity
            or DirectoryIdentity(temporary_path.st_dev, temporary_path.st_ino) != created_identity
            or temporary_open.st_size != len(payload)
            or temporary_path.st_size != len(payload)
            or temporary_open.st_nlink != 1
            or temporary_path.st_nlink != 1
            or _is_reparse(temporary_path)
        ):
            _fail(
                "EVIDENCE_ATOMIC_TEMP_DRIFT",
                "Atomic evidence temporary bytes or identity drifted.",
                stage=stage,
                cleanup_safe=False,
            )
        _require_grace(monotonic_deadline, stage=stage)
        if os.path.lexists(path):
            _fail("OUTPUT_COLLISION", "A create-once evidence path already exists.", stage=stage)
        import msvcrt

        with _defer_sigint_during_native_transition():
            _link_handle_to_child(
                msvcrt.get_osfhandle(temporary_handle.fileno()),
                path.parent,
                path.name,
                stage=stage,
            )
            linked = True
        temporary_details = temporary.lstat()
        path_details = path.lstat()
        linked_open = os.fstat(temporary_handle.fileno())
        if (
            _is_reparse(temporary_details)
            or _is_reparse(path_details)
            or not stat.S_ISREG(temporary_details.st_mode)
            or _cleanup_entry_identity(temporary_details) != _cleanup_entry_identity(path_details)
            or temporary_details.st_nlink != 2
            or path_details.st_nlink != 2
            or linked_open.st_nlink != 2
            or DirectoryIdentity(linked_open.st_dev, linked_open.st_ino) != created_identity
        ):
            _fail(
                "EVIDENCE_ATOMIC_IDENTITY_DRIFT",
                "Atomic evidence link identity drifted.",
                stage=stage,
                cleanup_safe=False,
            )
        _require_same_directory(path.parent, parent_identity, stage=stage)
        temporary_handle.seek(0)
        observed_linked = temporary_handle.read(len(payload) + 1)
        linked_final_open = os.fstat(temporary_handle.fileno())
        if (
            observed_linked != payload
            or DirectoryIdentity(linked_final_open.st_dev, linked_final_open.st_ino)
            != created_identity
            or linked_final_open.st_nlink != 2
            or linked_final_open.st_size != len(payload)
        ):
            _fail("EVIDENCE_WRITE_DRIFT", "Atomic evidence drifted.", stage=stage)

        with _defer_sigint_during_native_transition():
            _set_handle_delete_disposition(
                msvcrt.get_osfhandle(temporary_handle.fileno()),
                enabled=True,
                stage=stage,
            )
            temporary_handle.close()
            temporary_closed = True
        if os.path.lexists(temporary):
            _fail(
                "EVIDENCE_TEMP_CLEANUP_UNCERTAIN",
                "Atomic evidence temporary cleanup is uncertain.",
                stage=stage,
                cleanup_safe=False,
            )
        final_details = path.lstat()
        if (
            DirectoryIdentity(final_details.st_dev, final_details.st_ino) != created_identity
            or _is_reparse(final_details)
            or not stat.S_ISREG(final_details.st_mode)
            or final_details.st_nlink != 1
            or final_details.st_size != len(payload)
        ):
            _fail(
                "EVIDENCE_ATOMIC_IDENTITY_DRIFT",
                "Atomic evidence final identity drifted after temporary cleanup.",
                stage=stage,
                cleanup_safe=False,
            )
        with _defer_sigint_during_native_transition():
            if (
                _read_direct_file(
                    path,
                    root,
                    maximum=max(1, len(payload)),
                    stage=stage,
                    expected_identity=final_details,
                )
                != payload
            ):
                _fail("EVIDENCE_WRITE_DRIFT", "Atomic evidence drifted.", stage=stage)
            # Exact final-path readback is the irreversible evidence commit.
            # No deadline or rollback decision may invalidate it afterward.
            succeeded = True
    except BaseException as exc:
        primary = exc

    cleanup_uncertain = False
    if temporary_handle is not None and not temporary_closed:
        try:
            import msvcrt

            _set_handle_delete_disposition(
                msvcrt.get_osfhandle(temporary_handle.fileno()),
                enabled=True,
                stage=stage,
            )
        except BaseException:
            cleanup_uncertain = True
        finally:
            try:
                temporary_handle.close()
            except BaseException:
                cleanup_uncertain = True
            temporary_closed = True
    if not succeeded and created is not None:
        if os.path.lexists(temporary):
            try:
                current_temporary = temporary.lstat()
                if (
                    _is_reparse(current_temporary)
                    or not stat.S_ISREG(current_temporary.st_mode)
                    or DirectoryIdentity(current_temporary.st_dev, current_temporary.st_ino)
                    != DirectoryIdentity(created.st_dev, created.st_ino)
                ):
                    cleanup_uncertain = True
                else:
                    _delete_bound_entry(
                        temporary,
                        expected_file=current_temporary,
                        expected_directory=None,
                        parent=path.parent,
                        parent_identity=parent_identity,
                    )
            except BaseException:
                cleanup_uncertain = True
        if os.path.lexists(path):
            try:
                current_path = path.lstat()
                same_created_file = (
                    not _is_reparse(current_path)
                    and stat.S_ISREG(current_path.st_mode)
                    and DirectoryIdentity(current_path.st_dev, current_path.st_ino)
                    == DirectoryIdentity(created.st_dev, created.st_ino)
                )
                if same_created_file:
                    _delete_bound_entry(
                        path,
                        expected_file=current_path,
                        expected_directory=None,
                        parent=path.parent,
                        parent_identity=parent_identity,
                    )
                elif linked:
                    cleanup_uncertain = True
            except BaseException:
                cleanup_uncertain = True
    if not succeeded and not cleanup_uncertain:
        for candidate, ownership in (
            (temporary, temporary_reservation),
            (path, final_reservation),
        ):
            if not ownership.committed:
                continue
            if os.path.lexists(candidate):
                cleanup_uncertain = True
                break
            try:
                _rollback_application_file_reservation(
                    candidate,
                    len(payload),
                    ownership,
                    stage=stage,
                )
            except BaseException as rollback_exc:
                if primary is not None:
                    primary.add_note(
                        "An exact atomic capacity reservation rollback failed: "
                        f"{type(rollback_exc).__name__}."
                    )
                cleanup_uncertain = True
                break
    if cleanup_uncertain:
        _fail(
            "EVIDENCE_TEMP_CLEANUP_UNCERTAIN",
            "Atomic evidence cleanup could not prove exact rollback.",
            stage=stage,
            cleanup_safe=False,
        )
    if succeeded:
        # The create-once final path is the commit point.  An asynchronous
        # interruption delivered after the exact final readback must not make
        # callers retract output while leaving already-committed evidence.
        return payload_sha256
    if primary is not None:
        if isinstance(primary, OSError):
            _fail(
                "EVIDENCE_ATOMIC_WRITE_FAILED",
                "Create-once evidence could not be published atomically.",
                stage=stage,
            )
        raise primary
    _fail(
        "EVIDENCE_ATOMIC_WRITE_INCOMPLETE",
        "Create-once evidence did not reach its commit point.",
        stage=stage,
        cleanup_safe=False,
    )


def _coordinator_terminal_path(plan: ReproductionPlan) -> Path:
    """Keep the wrapper-owned public terminal namespace unavailable to the coordinator."""
    if plan.public_provenance is not None:
        return plan.layout.run_root / COORDINATOR_TERMINAL_FILENAME
    return plan.layout.terminal


def _compact_coordinator_terminal(
    plan: ReproductionPlan,
    terminal: Mapping[str, object],
    transaction: EvidenceTransaction,
) -> dict[str, object]:
    """Build the bounded terminal index; expanded evidence remains out of line."""
    capacity_reference = terminal.get("application_capacity_evidence")
    coordinator_reference = terminal.get("coordinator_evidence")
    cleanup = terminal.get("cleanup")
    if (
        not isinstance(capacity_reference, dict)
        or not isinstance(coordinator_reference, dict)
        or not isinstance(cleanup, dict)
    ):
        _fail(
            "COMPACT_TERMINAL_REFERENCE_INVALID",
            "The compact terminal requires exact out-of-line evidence references.",
            stage="EVIDENCE",
            cleanup_safe=False,
        )
    process_tree = terminal.get("process_tree_evidence")
    process_tree_summary = (
        {
            key: process_tree.get(key)
            for key in (
                "process_tree_empty",
                "active_processes_after",
                "process_tree_status",
                "capture_status",
                "termination_reason",
                "job_membership_confirmed",
                "job_limits_confirmed",
                "inherited_handle_policy_confirmed",
                "proved_for_terminal_pass",
            )
        }
        if isinstance(process_tree, dict)
        else {"status": "UNAVAILABLE"}
    )
    compact: dict[str, object] = {
        "schema_version": SCHEMA_VERSION,
        "terminal_index_schema_version": "mrie.phase3d_coordinator_terminal_index.v1",
        "status": terminal.get("status", "FAIL_CLOSED"),
        "mode": plan.mode,
        "scenario": plan.scenario,
        "reproduction_id": plan.reproduction_id,
        "started_at": terminal.get(
            "started_at", plan.started_at.isoformat().replace("+00:00", "Z")
        ),
        "completed_at": terminal.get("completed_at"),
        "terminal_stage": terminal.get("terminal_stage"),
        "reason_code": terminal.get("reason_code", "NOT_APPLICABLE"),
        "reason": terminal.get("reason", "NOT_APPLICABLE"),
        "authority_disposition": terminal.get(
            "authority_disposition", "NO_TIER_1_AUTHORITY_GRANTED_OR_CONSUMED"
        ),
        "cleanup": dict(cleanup),
        "primary_failure": terminal.get("primary_failure", "NOT_APPLICABLE"),
        "secondary_failure_codes": terminal.get("secondary_failure_codes", []),
        "process_tree_summary": process_tree_summary,
        "application_capacity_evidence": dict(capacity_reference),
        "coordinator_evidence": dict(coordinator_reference),
        "evidence_transaction": _compact_transaction_chain_evidence(transaction),
        "expanded_evidence_location": "COORDINATOR_EVIDENCE_REFERENCE",
        "public_provenance_location": "COORDINATOR_EVIDENCE_REFERENCE",
        "paired_failure_proof": terminal.get("paired_failure_proof", "NOT_APPLICABLE"),
        "wrapper_finalization": terminal.get(
            "wrapper_finalization", "FAIL_CLOSED_BEFORE_WRAPPER_FINALIZATION"
        ),
        "terminal_self_identity": (
            "NOT_INCLUDED__CREATE_ONCE_TERMINAL_CANNOT_CONTAIN_ITS_OWN_HASH"
        ),
        "terminal_size_contract": {
            "maximum_bytes": MAX_JSON_EVIDENCE_BYTES,
            "expanded_payloads_embedded": False,
        },
    }
    process_tree_containment = str(terminal.get("process_tree_containment", "UNPROVABLE"))
    compact |= _reduced_assurance_disclosures(process_tree_containment=process_tree_containment)
    payload = _canonical_json_bytes(compact, maximum=MAX_JSON_EVIDENCE_BYTES)
    if len(payload) > MAX_JSON_EVIDENCE_BYTES:
        _fail(
            "COMPACT_TERMINAL_SIZE_INVALID",
            "The coordinator terminal index exceeded its exact byte bound.",
            stage="EVIDENCE",
            cleanup_safe=False,
        )
    return compact


def _write_terminal_best_effort(
    plan: ReproductionPlan, terminal: dict[str, object], exit_code: int
) -> tuple[dict[str, object], int]:
    terminal_path = _coordinator_terminal_path(plan)
    was_success_ready = terminal.get("status") in {
        SYNTHETIC_SUCCESS_STATUS,
        COORDINATOR_READY_STATUS,
    }
    evidence_deadline = time.monotonic() + MAX_EVIDENCE_GRACE_SECONDS
    publication_committed = False
    try:
        _require_grace(evidence_deadline, stage="EVIDENCE")
        payload = _canonical_json_bytes(terminal)
        _require_same_directory(
            plan.layout.run_root, plan.layout.run_root_identity, stage="EVIDENCE"
        )
        with _defer_sigint_during_native_transition():
            _write_new_atomic(
                terminal_path,
                payload,
                plan.root,
                stage="EVIDENCE",
                monotonic_deadline=evidence_deadline,
            )
            publication_committed = True
            if plan.outcome_ownership is not None:
                plan.outcome_ownership.value = (terminal, exit_code)
        return terminal, exit_code
    except BaseException as exc:
        if publication_committed:
            return terminal, exit_code
        if isinstance(exc, ReproductionError):
            reason_code = exc.code
            publication_cleanup_safe = exc.cleanup_safe
        elif isinstance(exc, KeyboardInterrupt):
            reason_code = "TERMINAL_EVIDENCE_INTERRUPTED"
            publication_cleanup_safe = True
        else:
            reason_code = "TERMINAL_EVIDENCE_UNCLASSIFIED_FAILURE"
            publication_cleanup_safe = False
        if plan.transaction is not None:
            raise ReproductionError(
                "TERMINAL_EVIDENCE_PUBLICATION_FAILED",
                "Terminal evidence publication failed before durable commit.",
                stage="EVIDENCE",
                cleanup_safe=publication_cleanup_safe,
            ) from exc
        cleanup_errors: list[str] = []
        if was_success_ready and os.path.lexists(plan.layout.output):
            try:
                _remove_owned_tree(
                    plan.layout.output,
                    plan.layout.output_identity,
                    plan.root,
                    monotonic_deadline=time.monotonic() + MAX_CLEANUP_GRACE_SECONDS,
                )
            except BaseException as cleanup_exc:
                cleanup_errors.append(
                    cleanup_exc.code
                    if isinstance(cleanup_exc, ReproductionError)
                    else (
                        "TERMINAL_OUTPUT_CLEANUP_INTERRUPTED"
                        if isinstance(cleanup_exc, KeyboardInterrupt)
                        else "TERMINAL_OUTPUT_CLEANUP_UNCLASSIFIED_FAILURE"
                    )
                )
        output_absent = not os.path.lexists(plan.layout.output)
        terminal["terminal_evidence"] = {
            "status": "WRITE_FAILED",
            "reason_code": reason_code,
            "authority_disposition_preserved": terminal.get("authority_disposition"),
        }
        terminal["status"] = "FAIL_CLOSED"
        terminal["terminal_stage"] = "EVIDENCE"
        terminal["reason_code"] = reason_code
        terminal["reason"] = "Terminal evidence publication failed closed."
        terminal["cleanup"] = {
            "partial_output": "REMOVED_AND_ABSENT" if output_absent else "UNCERTAIN",
            "scratch_environment": (
                "REMOVED_AND_ABSENT" if not os.path.lexists(plan.layout.scratch) else "UNCERTAIN"
            ),
            "uncertainty": (
                bool(cleanup_errors) or not output_absent or not publication_cleanup_safe
            ),
            "error_codes": cleanup_errors,
        }
        terminal["retained_evidence"] = {
            "run_root": plan.layout.run_root.relative_to(plan.root).as_posix(),
            "fixture": (plan.layout.fixtures / "project").relative_to(plan.root).as_posix(),
        }
        minimal = {
            "schema_version": SCHEMA_VERSION,
            "status": "FAIL_CLOSED",
            "terminal_stage": "EVIDENCE",
            "reason_code": reason_code,
            "mode": plan.mode,
            "scenario": plan.scenario,
            "reproduction_id": plan.reproduction_id,
            "authority_disposition": terminal.get("authority_disposition"),
            "cleanup": terminal["cleanup"],
            "completed_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
            "application_capacity": {
                "configured_budgets": dict(APPLICATION_CAPACITY_BUDGETS),
                "enforcement": "APPLICATION_PRE_OPERATION_CHECKS",
                "atomic_filesystem_capacity_enforcement": False,
                "observed_final_inventory": "UNAVAILABLE_AFTER_EVIDENCE_FAILURE",
            },
        }
        if plan.mode == "REHEARSAL":
            minimal |= _reduced_assurance_disclosures(process_tree_containment="UNPROVABLE")
        if not os.path.lexists(terminal_path):
            try:
                with _defer_sigint_during_native_transition():
                    _write_new_atomic(
                        terminal_path,
                        _canonical_json_bytes(minimal),
                        plan.root,
                        stage="EVIDENCE_FALLBACK",
                        monotonic_deadline=evidence_deadline,
                    )
                    if plan.outcome_ownership is not None:
                        plan.outcome_ownership.value = (minimal, 2)
            except BaseException:
                pass
    return minimal, 2


def _paired_failure_reproduction_id(success_reproduction_id: str) -> str:
    if not REPRODUCTION_ID_PATTERN.fullmatch(success_reproduction_id):
        _fail(
            "PAIRED_FAILURE_ID_INVALID",
            "The success reproduction ID cannot derive an exact paired failure ID.",
            stage="PAIRED_FAILURE",
        )
    digest = hashlib.sha256(
        PAIRED_FAILURE_ID_DOMAIN + success_reproduction_id.encode("ascii")
    ).hexdigest()[:32]
    return f"failure-{digest}"


def _verify_paired_failure_and_publish(
    plan: ReproductionPlan,
    *,
    monotonic_deadline: float,
) -> dict[str, object]:
    """Bind PASS to one exact prior failpoint terminal and its retained run inventory."""
    if plan.scenario != "SUCCESS" or not plan.enforce_governance:
        _fail(
            "PAIRED_FAILURE_PROOF_REQUIRED",
            "Only a governed success may consume paired failure evidence.",
            stage="PAIRED_FAILURE",
        )
    failure_id = _paired_failure_reproduction_id(plan.reproduction_id)
    failure_relative = REHEARSAL_BASE_RELATIVE_PATH / f"rehearsal-{failure_id}"
    failure_root = plan.root / failure_relative
    terminal_path = failure_root / "terminal.json"
    coordinator_terminal_path = failure_root / COORDINATOR_TERMINAL_FILENAME
    terminal_payload = _read_direct_file(
        terminal_path,
        plan.root,
        maximum=MAX_JSON_EVIDENCE_BYTES,
        stage="PAIRED_FAILURE",
    )
    terminal = _load_canonical_object(
        terminal_payload,
        maximum=MAX_JSON_EVIDENCE_BYTES,
        stage="PAIRED_FAILURE",
    )
    _validate_reduced_assurance_disclosures(
        terminal,
        process_tree_containment="WINDOWS_JOB_OBJECT_ENFORCED",
        stage="PAIRED_FAILURE",
    )
    cleanup = terminal.get("cleanup")
    process_tree = terminal.get("process_tree_evidence")
    outer_job = terminal.get("outer_job_evidence")
    outer_capture = terminal.get("outer_stream_capture")
    coordinator_terminal_reference = terminal.get("coordinator_terminal")
    coordinator_terminal_payload = _read_direct_file(
        coordinator_terminal_path,
        plan.root,
        maximum=MAX_JSON_EVIDENCE_BYTES,
        stage="PAIRED_FAILURE",
    )
    output_path = failure_root / "fixtures/project/data/silver/reproduced"
    scratch_path = failure_root / "scratch-environment"
    if (
        terminal.get("status") != "FAIL_CLOSED"
        or terminal.get("mode") != "REHEARSAL"
        or terminal.get("scenario") != "INJECT_FAILURE_AFTER_OUTPUT"
        or terminal.get("reproduction_id") != failure_id
        or terminal.get("reason_code") != "INJECTED_FAILURE_AFTER_OUTPUT"
        or terminal.get("wrapper_finalization_status")
        != "COMMITTED_AFTER_OUTER_JOB_EMPTY_AND_CAPTURE_COMPLETE"
        or not isinstance(cleanup, dict)
        or cleanup.get("partial_output") != "REMOVED_AND_ABSENT"
        or cleanup.get("scratch_environment") != "REMOVED_AND_ABSENT"
        or cleanup.get("uncertainty") is not False
        or cleanup.get("error_codes") != []
        or not isinstance(process_tree, dict)
        or process_tree.get("process_tree_empty") is not True
        or process_tree.get("active_processes_after") != 0
        or process_tree.get("process_tree_status") != "EMPTY"
        or process_tree.get("capture_status") != "COMPLETE"
        or process_tree.get("termination_reason") is not None
        or process_tree.get("job_membership_confirmed") is not True
        or process_tree.get("job_limits_confirmed") is not True
        or process_tree.get("inherited_handle_policy_confirmed") is not True
        or process_tree.get("proved_for_terminal_pass") is not True
        or not isinstance(outer_job, dict)
        or outer_job.get("job_created") is not True
        or outer_job.get("kill_on_close_configured") is not True
        or outer_job.get("atomic_assignment_configured") is not True
        or outer_job.get("root_membership_confirmed") is not True
        or outer_job.get("active_processes_after") != 0
        or outer_job.get("process_tree_status") != "EMPTY"
        or outer_job.get("final_empty_confirmed") is not True
        or not isinstance(outer_capture, dict)
        or outer_capture.get("capture_status") != "COMPLETE"
        or outer_capture.get("stdin_contract") != "CLOSED_NUL_NONINTERACTIVE"
        or outer_capture.get("inherited_handle_count") != 3
        or not isinstance(coordinator_terminal_reference, dict)
        or coordinator_terminal_reference
        != {
            "path": (failure_relative / COORDINATOR_TERMINAL_FILENAME).as_posix(),
            "bytes": len(coordinator_terminal_payload),
            "sha256": _sha256(coordinator_terminal_payload),
        }
        or os.path.lexists(output_path)
        or os.path.lexists(scratch_path)
    ):
        _fail(
            "PAIRED_FAILURE_PROOF_INVALID",
            "The paired failpoint terminal, cleanup, or process-tree proof is invalid.",
            stage="PAIRED_FAILURE",
        )
    failure_inventory = _streaming_tree_inventory(
        failure_root,
        plan.root,
        monotonic_deadline=monotonic_deadline,
        stage="PAIRED_FAILURE",
    )
    retained_files, _retained_directories, _failure_root_identity = _capture_direct_tree(
        failure_root,
        plan.root,
        monotonic_deadline=monotonic_deadline,
        max_members=MAX_ARCHIVE_MEMBERS,
        stage="PAIRED_FAILURE",
    )
    scanned_bytes = 0
    for _path, candidate in retained_files:
        _remaining_seconds(monotonic_deadline, stage="PAIRED_FAILURE")
        scanned_bytes += len(candidate)
        if scanned_bytes > MAX_ARCHIVE_BYTES:
            _fail(
                "PAIRED_FAILURE_PROOF_TOO_LARGE",
                "The paired failure retained evidence exceeds its scan bound.",
                stage="PAIRED_FAILURE",
            )
        if b'"status":"PASS_SYNTHETIC_NONSECURITY"' in candidate:
            _fail(
                "PAIRED_FAILURE_STALE_PASS_FOUND",
                "The paired failure retained evidence contains a stale success label.",
                stage="PAIRED_FAILURE",
            )
    proof: dict[str, object] = {
        "schema_version": PAIRED_FAILURE_PROOF_SCHEMA_VERSION,
        "status": "EXACT_PAIRED_FAILPOINT_VERIFIED",
        "relation": "SHA256_DOMAIN_DERIVED_ONE_FAILURE_BEFORE_ONE_SUCCESS",
        "success_reproduction_id": plan.reproduction_id,
        "failure_reproduction_id": failure_id,
        "failure_run_root": failure_relative.as_posix(),
        "failure_terminal": {
            "path": (failure_relative / "terminal.json").as_posix(),
            "bytes": len(terminal_payload),
            "sha256": _sha256(terminal_payload),
        },
        "failure_run_inventory": failure_inventory,
        "failure_output": "REMOVED_AND_ABSENT",
        "failure_scratch": "REMOVED_AND_ABSENT",
        "failure_stale_pass_scan": {
            "status": "ABSENT",
            "scanned_bytes": scanned_bytes,
            "success_label": SYNTHETIC_SUCCESS_STATUS,
        },
        "process_tree_proof": process_tree,
        "cleanup": cleanup,
    }
    proof |= _reduced_assurance_disclosures(process_tree_containment="WINDOWS_JOB_OBJECT_ENFORCED")
    proof_payload = _canonical_json_bytes(proof)
    proof_path = plan.layout.artifacts / "paired-failure-proof.json"
    proof_sha256 = _write_new(proof_path, proof_payload, plan.root, stage="PAIRED_FAILURE")
    return {
        "path": proof_path.relative_to(plan.root).as_posix(),
        "bytes": len(proof_payload),
        "sha256": proof_sha256,
        "failure_terminal_path": (failure_relative / "terminal.json").as_posix(),
        "failure_terminal_bytes": len(terminal_payload),
        "failure_terminal_sha256": _sha256(terminal_payload),
        "failure_run_inventory": failure_inventory,
        "failure_reproduction_id": failure_id,
        "relation": "SHA256_DOMAIN_DERIVED_ONE_FAILURE_BEFORE_ONE_SUCCESS",
    } | _reduced_assurance_disclosures(process_tree_containment="WINDOWS_JOB_OBJECT_ENFORCED")


def _execute_reproduction_plan_once(
    plan: ReproductionPlan,
    recovery: ExecutionRecoveryState,
) -> tuple[dict[str, object], int]:
    """Shared launch, publication, comparison, cleanup, and evidence machinery."""
    if plan.mode != "REHEARSAL" or plan.assurance_profile != TRUSTED_SYNTHETIC_ASSURANCE_PROFILE:
        _fail(
            "REDUCED_ASSURANCE_DATA_BEARING_REJECTED",
            "The reduced assurance profile cannot execute a data-bearing plan.",
            stage="AUTHORITY",
        )
    monotonic_deadline = plan.monotonic_deadline
    transaction = plan.transaction
    if transaction is None:
        _fail(
            "EVIDENCE_TRANSACTION_REQUIRED",
            "Execution requires a durable evidence transaction.",
            stage="TRANSACTION",
            cleanup_safe=False,
        )
    launch_secret = bytearray(secrets.token_bytes(LAUNCH_SECRET_BYTES))
    launch_secret_zeroed = False
    launch_secret_sha256 = _sha256(launch_secret)
    claim_nonce = secrets.token_hex(32)
    terminal = _terminal_base(
        mode=plan.mode,
        scenario=plan.scenario,
        reproduction_id=plan.reproduction_id,
        started_at=plan.started_at.isoformat().replace("+00:00", "Z"),
    )
    recovery.terminal = terminal
    terminal["authority_disposition"] = "NO_TIER_1_AUTHORITY_GRANTED_OR_CONSUMED"
    if plan.public_provenance is not None:
        terminal["public_provenance"] = dict(plan.public_provenance)
    if plan.git is not None:
        terminal["git"] = dict(plan.git)
    if plan.static_identities is not None:
        terminal["static_identity_verification"] = dict(plan.static_identities)
    command_refs = recovery.command_refs
    worker_process_exit: int | None = None
    worker_job_proved = False
    output_complete = False
    scratch_present = True
    cleanup_safe = recovery.cleanup_safe
    cleanup_errors: list[str] = []

    def record_cleanup_error(code: str) -> None:
        nonlocal cleanup_safe
        with _defer_sigint_during_native_transition():
            cleanup_safe = False
            recovery.cleanup_safe = False
            if code not in recovery.secondary_failure_codes:
                if len(recovery.secondary_failure_codes) < 32:
                    recovery.secondary_failure_codes.append(code)
                elif "SECONDARY_FAILURE_LEDGER_OVERFLOW" not in recovery.secondary_failure_codes:
                    recovery.secondary_failure_codes[-1] = "SECONDARY_FAILURE_LEDGER_OVERFLOW"
            if code not in cleanup_errors:
                if len(cleanup_errors) < 64:
                    cleanup_errors.append(code)
                elif "CLEANUP_FAILURE_LEDGER_OVERFLOW" not in cleanup_errors:
                    cleanup_errors[-1] = "CLEANUP_FAILURE_LEDGER_OVERFLOW"

    process_tree_safety = recovery.process_tree_safety
    runtime_lease: DependencyRuntimeLease | None = None
    runtime_ownership = recovery.runtime_ownership
    try:
        _remaining_seconds(monotonic_deadline, stage="REHEARSAL")
        runtime_bindings: Mapping[str, object] | None = None
        if plan.enforce_governance:
            runtime_lease = _attest_dependency_runtime(
                plan.root,
                monotonic_deadline=monotonic_deadline,
                ownership=runtime_ownership,
            )
            terminal["dependency_runtime"] = dict(runtime_lease.evidence)
            worker_python, worker_script, runtime_bindings = _provision_rehearsal_runtime(
                plan,
                command_refs,
                monotonic_deadline=monotonic_deadline,
                process_tree_safety=process_tree_safety,
                runtime_lease=runtime_lease,
            )
        else:
            process_tree_safety.proved_empty = False
            _create_directories(plan.layout.scratch, PurePosixPath("temp"))
            worker_python = plan.layout.scratch / "test-runtime" / "python.exe"
            worker_script = plan.root / PYTHON_SCRIPT_RELATIVE_PATH
        payload = _plan_payload(
            plan,
            launch_secret_sha256=launch_secret_sha256,
            claim_nonce=claim_nonce,
            monotonic_deadline=monotonic_deadline,
            runtime_bindings=runtime_bindings,
        )
        plan_path = plan.layout.artifacts / "worker-plan.json"
        plan_sha = _write_new(plan_path, payload, plan.root, stage="WORKER_PLAN")
        worker_environment = _scrubbed_environment(plan.layout.scratch / "temp")
        worker_environment[LAUNCH_SECRET_ENVIRONMENT] = base64.b64encode(launch_secret).decode(
            "ascii"
        )
        claim_payload = _worker_claim_payload(
            plan,
            plan_payload=payload,
            plan_sha256=plan_sha,
            claim_nonce=claim_nonce,
            launch_secret=launch_secret,
            worker_python=worker_python,
            worker_script=worker_script,
            environment=worker_environment,
            runtime_bindings=runtime_bindings,
        )
        claim_path = plan.layout.artifacts / "worker-claim.json"
        worker_claim_sha256 = _write_new(
            claim_path,
            claim_payload,
            plan.root,
            stage="WORKER_CLAIM",
        )
        validated_claim = _load_canonical_object(
            claim_payload,
            maximum=MAX_WORKER_CLAIM_BYTES,
            stage="WORKER_CLAIM",
        )
        terminal["worker_claim"] = {
            "path": claim_path.relative_to(plan.root).as_posix(),
            "bytes": len(claim_payload),
            "sha256": worker_claim_sha256,
        } | _reduced_assurance_disclosures(process_tree_containment="UNPROVABLE")
        _publish_transaction_transition(
            transaction,
            filename="transaction-020-worker-plan.json",
            sequence=20,
            phase="WORKER_PLAN_PUBLISHED",
            details={
                "worker_plan": {
                    "path": plan_path.relative_to(plan.root).as_posix(),
                    "bytes": len(payload),
                    "sha256": plan_sha,
                },
                "worker_claim": {
                    "path": claim_path.relative_to(plan.root).as_posix(),
                    "bytes": len(claim_payload),
                    "sha256": worker_claim_sha256,
                },
                "source_binding": validated_claim.get("runtime_bindings", {}).get("source_binding")
                if isinstance(validated_claim.get("runtime_bindings"), dict)
                else "INVALID",
            },
        )
        if not plan.enforce_governance:
            validated = _validate_worker_plan_stdlib(plan_path, plan_sha, expected_root=plan.root)
            if not hmac.compare_digest(
                _require_string(validated, "launch_secret_sha256", stage="WORKER_GATE"),
                launch_secret_sha256,
            ):
                _fail(
                    "WORKER_LAUNCH_SECRET_MISMATCH",
                    "The in-process test launch secret drifted.",
                    stage="WORKER_GATE",
                )
            _validate_plan_claim_binding(
                validated,
                validated_claim,
                plan_sha,
                stage="WORKER_GATE",
            )
            validated["active_worker_claim_sha256"] = worker_claim_sha256
            _claim_worker_start(
                validated,
                plan_sha,
                plan.root,
                worker_claim_sha256=worker_claim_sha256,
            )
            offline_guard = _install_offline_audit_guard(validated)
            package_importer = _activate_worker_package(validated, plan.root)
            try:
                worker_result = _execute_worker_plan(
                    validated,
                    root=plan.root,
                    offline_guard=offline_guard,
                    package_importer=package_importer,
                )
                worker_result["plan_sha256"] = plan_sha
            except ReproductionError as exc:
                worker_result = {
                    "schema_version": WORKER_RESULT_SCHEMA_VERSION,
                    "status": "FAIL_CLOSED",
                    "reason_code": exc.code,
                    "reason": str(exc),
                    "terminal_stage": exc.stage,
                    "plan_nonce": validated.get("nonce"),
                    "plan_sha256": plan_sha,
                    "worker_claim_sha256": worker_claim_sha256,
                    "application_capacity": validated.get("application_capacity"),
                }
                worker_result |= _reduced_assurance_disclosures(
                    process_tree_containment="UNPROVABLE"
                )
            worker_result = _sign_worker_result(worker_result, launch_secret)
            _write_worker_result(validated, worker_result, plan.root)
            terminal["worker_execution"] = "IN_PROCESS_UNIT_ONLY"
        else:
            launch_plan = _load_canonical_object(
                payload,
                maximum=MAX_WORKER_PLAN_BYTES,
                stage="WORKER_PLAN",
            )
            coordinator_sha256 = _require_string(
                launch_plan,
                "coordinator_sha256",
                stage="WORKER_PLAN",
            )
            if not SHA256_PATTERN.fullmatch(coordinator_sha256):
                _fail(
                    "WORKER_COORDINATOR_HASH_INVALID",
                    "The bound coordinator hash is invalid.",
                    stage="WORKER_PLAN",
                )
            worker_arguments = [
                str(worker_python),
                "-I",
                "-S",
                "-B",
                "-P",
                "-c",
                WORKER_STDLIB_BOOTSTRAP,
                str(plan.root),
                str(worker_script),
                coordinator_sha256,
                str(claim_path),
                worker_claim_sha256,
                str(plan_path),
                plan_sha,
            ]
            _require_no_protected_references(
                {
                    "plan": launch_plan,
                    "claim": validated_claim,
                    "arguments": worker_arguments,
                    "environment": worker_environment,
                    "handles": _worker_handle_contract(),
                },
                stage="WORKER_ADMISSION",
                root=plan.root,
            )
            try:
                result = _run_tracked_job(
                    worker_arguments,
                    cwd=plan.root,
                    environment=worker_environment,
                    timeout_seconds=_remaining_seconds(
                        monotonic_deadline,
                        stage="WORKER",
                    ),
                    process_tree_safety=process_tree_safety,
                    job_name=_worker_job_name(claim_nonce),
                )
            finally:
                worker_environment.pop(LAUNCH_SECRET_ENVIRONMENT, None)
            command_refs.append(
                _record_command(plan.layout, plan.root, len(command_refs) + 1, result)
            )
            worker_process_exit = result.exit_code
            worker_job_proved = (
                result.termination_reason is None
                and _command_tree_proved_empty(result)
                and result.capture_status == "COMPLETE"
            )
            terminal["process_tree_evidence"] = {
                "job_contract": _worker_job_contract(claim_nonce=claim_nonce),
                "process_tree_empty": result.process_tree_empty,
                "active_processes_after": result.active_processes_after,
                "process_tree_status": result.process_tree_status,
                "capture_status": result.capture_status,
                "termination_reason": result.termination_reason,
                "job_membership_confirmed": result.job_membership_confirmed,
                "job_limits_confirmed": result.job_limits_confirmed,
                "inherited_handle_policy_confirmed": (result.inherited_handle_policy_confirmed),
                "proved_for_terminal_pass": worker_job_proved,
            }
            if not worker_job_proved:
                cleanup_safe = _command_tree_proved_empty(result)
                _fail(
                    "WORKER_PROCESS_TREE_FAILED",
                    "The worker process tree failed closed.",
                    stage="WORKER",
                    cleanup_safe=cleanup_safe,
                )
            if result.exit_code not in {0, 23}:
                _fail(
                    "WORKER_EXIT_INVALID",
                    "The worker returned an invalid exit code.",
                    stage="WORKER",
                )
        worker_result = _parse_worker_result(plan)
        _verify_worker_result_authentication(worker_result, launch_secret)
        for secret_index in range(len(launch_secret)):
            launch_secret[secret_index] = 0
        launch_secret_zeroed = True
        planned = _load_canonical_object(
            payload, maximum=MAX_WORKER_PLAN_BYTES, stage="WORKER_RESULT"
        )
        _validate_worker_result_schema(
            worker_result,
            planned,
            plan_sha,
            worker_claim_sha256=worker_claim_sha256,
        )
        worker_result_path = plan.layout.artifacts / "worker-result.json"
        worker_result_payload = _read_direct_file(
            worker_result_path,
            plan.root,
            maximum=MAX_WORKER_RESULT_BYTES,
            stage="WORKER_RESULT",
        )
        dependency_inventory_path = plan.layout.artifacts / "dependency-import-inventory.json"
        candidate_marker_path = plan.layout.artifacts / "candidate-complete.json"

        def optional_artifact_reference(artifact_path: Path, maximum: int) -> dict[str, object]:
            if not os.path.lexists(artifact_path):
                return {
                    "path": artifact_path.relative_to(plan.root).as_posix(),
                    "state": "ABSENT",
                }
            artifact_payload = _read_direct_file(
                artifact_path,
                plan.root,
                maximum=maximum,
                stage="WORKER_RESULT",
            )
            return {
                "path": artifact_path.relative_to(plan.root).as_posix(),
                "state": "PRESENT",
                "bytes": len(artifact_payload),
                "sha256": _sha256(artifact_payload),
            }

        _publish_transaction_transition(
            transaction,
            filename="transaction-030-worker-complete.json",
            sequence=30,
            phase="WORKER_COMPLETE",
            details={
                "worker_status": worker_result.get("status"),
                "worker_reason_code": worker_result.get("reason_code", "NOT_APPLICABLE"),
                "worker_result": _transaction_reference(
                    worker_result_path,
                    worker_result_payload,
                    plan.root,
                ),
                "dependency_import_inventory": optional_artifact_reference(
                    dependency_inventory_path,
                    MAX_INVENTORY_PROJECTION_BYTES,
                ),
                "candidate_complete": optional_artifact_reference(
                    candidate_marker_path,
                    MAX_JSON_EVIDENCE_BYTES,
                ),
                "application_capacity_evidence_reservation": next(
                    dict(item)
                    for item in transaction.reserved_objects
                    if item["path"]
                    == (plan.layout.artifacts / "application-capacity.json")
                    .relative_to(plan.root)
                    .as_posix()
                ),
            },
        )
        worker_output_verified = worker_result.get("status") == SYNTHETIC_WORKER_VERIFIED_STATUS
        if plan.enforce_governance and worker_process_exit != (0 if worker_output_verified else 23):
            _fail(
                "WORKER_EXIT_RESULT_MISMATCH",
                "The worker exit code does not match its authenticated result.",
                stage="WORKER_RESULT",
            )
        if not worker_output_verified:
            _publish_persistent_object_snapshot(
                transaction,
                filename="namespace-preterminal.json",
                phase="PRETERMINAL",
                monotonic_deadline=monotonic_deadline,
            )
            _fail(
                str(worker_result["reason_code"]),
                str(worker_result["reason"]),
                stage=str(worker_result["terminal_stage"]),
            )
        if not plan.enforce_governance or not worker_job_proved:
            process_tree_safety.proved_empty = False
            _fail(
                "PROCESS_TREE_CONTAINMENT_UNPROVABLE",
                "A reduced-profile pass requires exact Job membership, limits, and a proved-empty tree.",
                stage="WORKER_RESULT",
                cleanup_safe=False,
            )
        _require_plan_deadline(planned, stage="WORKER_RESULT")
        if plan.enforce_governance:
            post_run_site = _tree_inventory(
                plan.layout.scratch / "worker-site",
                plan.root,
                monotonic_deadline=monotonic_deadline,
            )
            if post_run_site["sha256"] != planned.get("installed_site_sha256"):
                _fail(
                    "WORKER_PACKAGE_SITE_DRIFT",
                    "The installed scratch package changed during the worker run.",
                    stage="WORKER_RESULT",
                )
        candidate_output_inventory = _validate_candidate_evidence(
            plan,
            worker_result,
            monotonic_deadline=monotonic_deadline,
        )
        _require_plan_deadline(planned, stage="WORKER_RESULT")
        stable = worker_result.get("stable_equivalence")
        boundaries = terminal.get("boundaries")
        if isinstance(boundaries, dict):
            boundaries["runtime_network_guard"] = worker_result["offline_runtime_guard"]
        if runtime_lease is not None:
            _validate_dependency_runtime(
                runtime_lease,
                plan.root,
                monotonic_deadline=monotonic_deadline,
            )
            runtime_evidence = dict(runtime_lease.evidence)
            runtime_evidence["post_use_validation"] = "VALIDATED_AFTER_SUCCESS_PATH"
            runtime_evidence["retained_handle_guard"] = "RELEASED_AFTER_POST_USE_VALIDATION"
            terminal["dependency_runtime"] = runtime_evidence
            _close_dependency_runtime(runtime_lease)
        if plan.git_boundary is not None:
            terminal["git_boundary"] = _validate_git_boundary(
                plan.git_boundary,
                plan.root,
                monotonic_deadline=monotonic_deadline,
            )
            _close_git_boundary(plan.git_boundary)
        _publish_persistent_object_snapshot(
            transaction,
            filename="namespace-preterminal.json",
            phase="PRETERMINAL",
            monotonic_deadline=monotonic_deadline,
        )
        _remove_owned_tree(
            plan.layout.scratch,
            plan.layout.scratch_identity,
            plan.root,
            monotonic_deadline=time.monotonic() + MAX_CLEANUP_GRACE_SECONDS,
        )
        scratch_present = False
        final_output_inventory = _tree_inventory(
            plan.layout.output,
            plan.root,
            monotonic_deadline=monotonic_deadline,
        )
        if final_output_inventory != candidate_output_inventory:
            _fail(
                "CANDIDATE_OUTPUT_FINAL_DRIFT",
                "The candidate output changed before terminal publication.",
                stage="EVIDENCE",
            )
        final_capacity_inventory = _streaming_tree_inventory(
            plan.layout.output,
            plan.root,
            monotonic_deadline=monotonic_deadline,
            stage="EVIDENCE",
        )
        if final_capacity_inventory != worker_result.get("candidate_output_capacity"):
            _fail(
                "CANDIDATE_CAPACITY_FINAL_DRIFT",
                "The candidate capacity inventory changed before terminal publication.",
                stage="EVIDENCE",
            )
        _require_application_capacity(
            file_count=int(final_capacity_inventory["file_count"]),
            directory_count=int(final_capacity_inventory["directory_count"]),
            total_bytes=int(final_capacity_inventory["total_bytes"]),
            stage="EVIDENCE",
        )
        if not worker_job_proved or not process_tree_safety.proved_empty:
            _fail(
                "PROCESS_TREE_CONTAINMENT_UNPROVABLE",
                "Final process-tree evidence cannot support a reduced-profile pass.",
                stage="EVIDENCE",
            )
        if (
            plan.public_provenance is None
            or plan.public_provenance.get("status") != "VALIDATED_ONE_USE_WRAPPER_PROVENANCE"
        ):
            _fail(
                "PUBLIC_PROVENANCE_REQUIRED",
                "Accepted synthetic success requires validated one-use wrapper provenance.",
                stage="EVIDENCE",
            )
        paired_failure_proof = _verify_paired_failure_and_publish(
            plan,
            monotonic_deadline=monotonic_deadline,
        )
        output_complete = True
        terminal |= {
            "status": COORDINATOR_READY_STATUS,
            "terminal_stage": "AWAITING_WRAPPER_FINALIZATION",
            "stable_equivalence": stable,
            "offline_runtime_guard": worker_result["offline_runtime_guard"],
            "candidate_output_inventory": candidate_output_inventory,
            "synthetic_fixture_binding": worker_result["synthetic_fixture_binding"],
            "synthetic_fixture_member_manifest": worker_result["synthetic_fixture_member_manifest"],
            "public_provenance": dict(plan.public_provenance),
            "paired_failure_proof": paired_failure_proof,
            "wrapper_finalization": {
                "schema_version": WRAPPER_FINALIZATION_SCHEMA_VERSION,
                "status": "REQUIRED_BEFORE_ACCEPTED_SUCCESS",
                "coordinator_terminal_path": (plan.layout.run_root / COORDINATOR_TERMINAL_FILENAME)
                .relative_to(plan.root)
                .as_posix(),
                "wrapper_terminal_path": (plan.layout.run_root / WRAPPER_TERMINAL_FILENAME)
                .relative_to(plan.root)
                .as_posix(),
                "wrapper_pending_terminal_path": (
                    plan.layout.run_root / f"{WRAPPER_TERMINAL_FILENAME}.pending"
                )
                .relative_to(plan.root)
                .as_posix(),
                "reserved_file_count": 2,
                "reserved_maximum_bytes": MAX_JSON_EVIDENCE_BYTES,
                "reserved_total_maximum_bytes": MAX_JSON_EVIDENCE_BYTES * 2,
                "publication": (
                    "CREATE_PENDING_FLUSH_READBACK_NATIVE_NO_REPLACE_WRITE_THROUGH_"
                    "POST_COMMIT_READBACK"
                ),
                "accepted_status_owner": "POWERSHELL7_PUBLIC_WRAPPER_ONLY",
                "outer_job_final_empty_required": True,
                "outer_stream_capture_required": True,
                "closed_stdin_required": True,
            },
            "application_capacity": {
                "configured_budgets": dict(APPLICATION_CAPACITY_BUDGETS),
                "enforcement": "APPLICATION_PRE_OPERATION_CHECKS",
                "atomic_filesystem_capacity_enforcement": False,
                "observed_final_inventory": {
                    "file_count": final_capacity_inventory["file_count"],
                    "directory_count": final_capacity_inventory["directory_count"],
                    "total_bytes": final_capacity_inventory["total_bytes"],
                },
            },
            "commands": command_refs,
            "cleanup": {
                "scratch_environment": "REMOVED_AND_ABSENT",
                "partial_output": "NOT_APPLICABLE",
                "uncertainty": False,
                "error_codes": [],
            },
            "retained_evidence": {
                "run_root": plan.layout.run_root.relative_to(plan.root).as_posix(),
                "fixture": (plan.layout.fixtures / "project").relative_to(plan.root).as_posix(),
                "output": plan.layout.output.relative_to(plan.root).as_posix(),
            },
        }
        terminal |= _reduced_assurance_disclosures(
            process_tree_containment="WINDOWS_JOB_OBJECT_ENFORCED"
        )
        _validate_reduced_assurance_disclosures(
            terminal,
            process_tree_containment="WINDOWS_JOB_OBJECT_ENFORCED",
            stage="EVIDENCE",
        )
        exit_code = 0
    except ReproductionError as exc:
        with _defer_sigint_during_native_transition():
            if recovery.primary_failure is None:
                recovery.primary_failure = exc
                recovery.primary_failure_evidence = {
                    "terminal_stage": exc.stage,
                    "reason_code": exc.code,
                    "classification": type(exc).__name__,
                }
        if not launch_secret_zeroed:
            for secret_index in range(len(launch_secret)):
                launch_secret[secret_index] = 0
            launch_secret_zeroed = True
        with _defer_sigint_during_native_transition():
            recovery.cleanup_safe = (
                cleanup_safe and exc.cleanup_safe and process_tree_safety.proved_empty
            )
            cleanup_safe = recovery.cleanup_safe
        if "PRETERMINAL" not in transaction.persistent_snapshots:
            try:
                _publish_persistent_object_snapshot(
                    transaction,
                    filename="namespace-preterminal.json",
                    phase="PRETERMINAL",
                    monotonic_deadline=time.monotonic() + MAX_EVIDENCE_GRACE_SECONDS,
                )
            except BaseException as snapshot_exc:
                record_cleanup_error(
                    snapshot_exc.code
                    if isinstance(snapshot_exc, ReproductionError)
                    else (
                        "PERSISTENT_SNAPSHOT_INTERRUPTED"
                        if isinstance(snapshot_exc, KeyboardInterrupt)
                        else "PERSISTENT_SNAPSHOT_UNCLASSIFIED_FAILURE"
                    )
                )
                cleanup_safe = False
                recovery.cleanup_safe = False
        cleanup_deadline = time.monotonic() + MAX_CLEANUP_GRACE_SECONDS
        if (
            cleanup_safe
            and not output_complete
            and transaction.validated_output_inventory is None
            and os.path.lexists(plan.layout.output)
        ):
            try:
                _remove_owned_tree(
                    plan.layout.output,
                    plan.layout.output_identity,
                    plan.root,
                    monotonic_deadline=cleanup_deadline,
                )
            except BaseException as cleanup_exc:
                record_cleanup_error(
                    cleanup_exc.code
                    if isinstance(cleanup_exc, ReproductionError)
                    else (
                        "OUTPUT_CLEANUP_INTERRUPTED"
                        if isinstance(cleanup_exc, KeyboardInterrupt)
                        else "OUTPUT_CLEANUP_UNCLASSIFIED_FAILURE"
                    )
                )
                cleanup_safe = False
                recovery.cleanup_safe = False
        if cleanup_safe and scratch_present and os.path.lexists(plan.layout.scratch):
            try:
                _remove_owned_tree(
                    plan.layout.scratch,
                    plan.layout.scratch_identity,
                    plan.root,
                    monotonic_deadline=cleanup_deadline,
                )
                scratch_present = False
            except BaseException as cleanup_exc:
                record_cleanup_error(
                    cleanup_exc.code
                    if isinstance(cleanup_exc, ReproductionError)
                    else (
                        "SCRATCH_CLEANUP_INTERRUPTED"
                        if isinstance(cleanup_exc, KeyboardInterrupt)
                        else "SCRATCH_CLEANUP_UNCLASSIFIED_FAILURE"
                    )
                )
                cleanup_safe = False
                recovery.cleanup_safe = False
        terminal |= {
            "status": "FAIL_CLOSED",
            "terminal_stage": exc.stage,
            "reason_code": exc.code,
            "reason": str(exc),
            "primary_failure": {
                "terminal_stage": exc.stage,
                "reason_code": exc.code,
                "classification": type(exc).__name__,
            },
            "secondary_failure_codes": list(recovery.secondary_failure_codes),
            "commands": command_refs,
            "cleanup": {
                "partial_output": "REMOVED_AND_ABSENT"
                if not os.path.lexists(plan.layout.output)
                else "UNCERTAIN",
                "scratch_environment": "REMOVED_AND_ABSENT"
                if not os.path.lexists(plan.layout.scratch)
                else "UNCERTAIN",
                "uncertainty": (
                    bool(cleanup_errors)
                    or not cleanup_safe
                    or os.path.lexists(plan.layout.output)
                    or os.path.lexists(plan.layout.scratch)
                ),
                "error_codes": cleanup_errors,
            },
        }
        exit_code = 2
    except BaseException as exc:
        failure_code = (
            "REPRODUCTION_INTERRUPTED"
            if isinstance(exc, KeyboardInterrupt)
            else "UNCLASSIFIED_REPRODUCTION_FAILURE"
        )
        with _defer_sigint_during_native_transition():
            if recovery.primary_failure is None:
                recovery.primary_failure = exc
                recovery.primary_failure_evidence = {
                    "terminal_stage": "REPRODUCTION",
                    "reason_code": failure_code,
                    "classification": type(exc).__name__,
                }
        if not launch_secret_zeroed:
            for secret_index in range(len(launch_secret)):
                launch_secret[secret_index] = 0
            launch_secret_zeroed = True
        with _defer_sigint_during_native_transition():
            recovery.cleanup_safe = cleanup_safe and process_tree_safety.proved_empty
            cleanup_safe = recovery.cleanup_safe
        if "PRETERMINAL" not in transaction.persistent_snapshots:
            try:
                _publish_persistent_object_snapshot(
                    transaction,
                    filename="namespace-preterminal.json",
                    phase="PRETERMINAL",
                    monotonic_deadline=time.monotonic() + MAX_EVIDENCE_GRACE_SECONDS,
                )
            except BaseException as snapshot_exc:
                record_cleanup_error(
                    snapshot_exc.code
                    if isinstance(snapshot_exc, ReproductionError)
                    else (
                        "PERSISTENT_SNAPSHOT_INTERRUPTED"
                        if isinstance(snapshot_exc, KeyboardInterrupt)
                        else "PERSISTENT_SNAPSHOT_UNCLASSIFIED_FAILURE"
                    )
                )
                cleanup_safe = False
                recovery.cleanup_safe = False
        cleanup_deadline = time.monotonic() + MAX_CLEANUP_GRACE_SECONDS
        if (
            cleanup_safe
            and transaction.validated_output_inventory is None
            and os.path.lexists(plan.layout.output)
        ):
            try:
                _remove_owned_tree(
                    plan.layout.output,
                    plan.layout.output_identity,
                    plan.root,
                    monotonic_deadline=cleanup_deadline,
                )
            except BaseException as cleanup_exc:
                record_cleanup_error(
                    cleanup_exc.code
                    if isinstance(cleanup_exc, ReproductionError)
                    else (
                        "OUTPUT_CLEANUP_INTERRUPTED"
                        if isinstance(cleanup_exc, KeyboardInterrupt)
                        else "OUTPUT_CLEANUP_UNCLASSIFIED_FAILURE"
                    )
                )
                cleanup_safe = False
                recovery.cleanup_safe = False
        if cleanup_safe and scratch_present and os.path.lexists(plan.layout.scratch):
            try:
                _remove_owned_tree(
                    plan.layout.scratch,
                    plan.layout.scratch_identity,
                    plan.root,
                    monotonic_deadline=cleanup_deadline,
                )
                scratch_present = False
            except BaseException as cleanup_exc:
                record_cleanup_error(
                    cleanup_exc.code
                    if isinstance(cleanup_exc, ReproductionError)
                    else (
                        "SCRATCH_CLEANUP_INTERRUPTED"
                        if isinstance(cleanup_exc, KeyboardInterrupt)
                        else "SCRATCH_CLEANUP_UNCLASSIFIED_FAILURE"
                    )
                )
                cleanup_safe = False
                recovery.cleanup_safe = False
        terminal |= {
            "status": "FAIL_CLOSED",
            "terminal_stage": "REPRODUCTION",
            "reason_code": (
                "REPRODUCTION_INTERRUPTED"
                if isinstance(exc, KeyboardInterrupt)
                else "UNCLASSIFIED_REPRODUCTION_FAILURE"
            ),
            "reason": (
                "The reproduction was interrupted and failed closed."
                if isinstance(exc, KeyboardInterrupt)
                else "The reproduction failed without disclosing unbounded detail."
            ),
            "primary_failure": {
                "terminal_stage": "REPRODUCTION",
                "reason_code": (
                    "REPRODUCTION_INTERRUPTED"
                    if isinstance(exc, KeyboardInterrupt)
                    else "UNCLASSIFIED_REPRODUCTION_FAILURE"
                ),
                "classification": type(exc).__name__,
            },
            "secondary_failure_codes": list(recovery.secondary_failure_codes),
            "commands": command_refs,
            "cleanup": {
                "partial_output": (
                    "REMOVED_AND_ABSENT" if not os.path.lexists(plan.layout.output) else "UNCERTAIN"
                ),
                "scratch_environment": (
                    "REMOVED_AND_ABSENT"
                    if not os.path.lexists(plan.layout.scratch)
                    else "UNCERTAIN"
                ),
                "uncertainty": (
                    bool(cleanup_errors)
                    or not cleanup_safe
                    or os.path.lexists(plan.layout.output)
                    or os.path.lexists(plan.layout.scratch)
                ),
                "error_codes": cleanup_errors,
            },
        }
        exit_code = 2

    def record_post_use_failure(
        *,
        stage: str,
        code: str,
        reason: str,
        classification: str,
    ) -> None:
        existing_primary = terminal.get("primary_failure")
        if isinstance(existing_primary, dict):
            _retain_secondary_failure_code(recovery, code)
            with _defer_sigint_during_native_transition():
                terminal["status"] = "FAIL_CLOSED"
                if recovery.primary_failure is None:
                    retained_stage = str(existing_primary.get("terminal_stage", "REPRODUCTION"))
                    retained_code = str(
                        existing_primary.get("reason_code", "UNCLASSIFIED_REPRODUCTION_FAILURE")
                    )
                    recovery.primary_failure = ReproductionError(
                        retained_code,
                        "A retained primary failure remained authoritative.",
                        stage=retained_stage,
                        cleanup_safe=False,
                    )
                    recovery.primary_failure_evidence = dict(existing_primary)
                terminal["secondary_failure_codes"] = list(recovery.secondary_failure_codes)
        else:
            primary_details = {
                "terminal_stage": stage,
                "reason_code": code,
                "classification": classification,
            }
            primary_error = ReproductionError(
                code,
                reason,
                stage=stage,
                cleanup_safe=False,
            )
            with _defer_sigint_during_native_transition():
                terminal["status"] = "FAIL_CLOSED"
                terminal["terminal_stage"] = stage
                terminal["reason_code"] = code
                terminal["reason"] = reason
                terminal["primary_failure"] = primary_details
                terminal.setdefault("secondary_failure_codes", [])
                recovery.primary_failure = primary_error
                recovery.primary_failure_evidence = dict(primary_details)
        cleanup = terminal.get("cleanup")
        if isinstance(cleanup, dict):
            error_codes = cleanup.get("error_codes")
            if isinstance(error_codes, list) and code not in error_codes:
                error_codes.append(code)
            cleanup["uncertainty"] = True
        with _defer_sigint_during_native_transition():
            if code not in cleanup_errors:
                if len(cleanup_errors) < 64:
                    cleanup_errors.append(code)
                elif "CLEANUP_FAILURE_LEDGER_OVERFLOW" not in cleanup_errors:
                    cleanup_errors[-1] = "CLEANUP_FAILURE_LEDGER_OVERFLOW"

    if runtime_lease is None:
        runtime_lease = runtime_ownership.lease
    if runtime_lease is not None and not runtime_lease.closed:
        runtime_post_use = dict(runtime_lease.evidence)
        try:
            if not runtime_lease.validated:
                _validate_dependency_runtime(
                    runtime_lease,
                    plan.root,
                    monotonic_deadline=time.monotonic() + MAX_CLEANUP_GRACE_SECONDS,
                )
            runtime_post_use["post_use_validation"] = "VALIDATED_AFTER_FAIL_CLOSED_RUN"
        except BaseException as runtime_exc:
            with _defer_sigint_during_native_transition():
                runtime_post_use["post_use_validation"] = "FAILED"
                runtime_stage = (
                    runtime_exc.stage
                    if isinstance(runtime_exc, ReproductionError)
                    else "DEPENDENCY_RUNTIME"
                )
                runtime_code = (
                    runtime_exc.code
                    if isinstance(runtime_exc, ReproductionError)
                    else (
                        "DEPENDENCY_RUNTIME_VALIDATION_INTERRUPTED"
                        if isinstance(runtime_exc, KeyboardInterrupt)
                        else "DEPENDENCY_RUNTIME_VALIDATION_UNCLASSIFIED_FAILURE"
                    )
                )
                record_post_use_failure(
                    stage=runtime_stage,
                    code=runtime_code,
                    reason="Dependency runtime validation failed closed after cleanup.",
                    classification=type(runtime_exc).__name__,
                )
                exit_code = 2
        try:
            with _defer_sigint_during_native_transition():
                _close_dependency_runtime(runtime_lease)
            runtime_post_use["retained_handle_guard"] = "RELEASED_AFTER_POST_USE_VALIDATION"
        except BaseException as runtime_release_exc:
            with _defer_sigint_during_native_transition():
                runtime_post_use["retained_handle_guard"] = "RELEASE_UNCERTAIN"
                record_post_use_failure(
                    stage="DEPENDENCY_RUNTIME",
                    code="DEPENDENCY_RUNTIME_RELEASE_FAILED",
                    reason="Dependency runtime handle release failed closed.",
                    classification=type(runtime_release_exc).__name__,
                )
                exit_code = 2
        terminal["dependency_runtime"] = runtime_post_use
    if plan.git_boundary is not None and not plan.git_boundary.closed:
        try:
            terminal["git_boundary"] = _validate_git_boundary(
                plan.git_boundary,
                plan.root,
                monotonic_deadline=time.monotonic() + MAX_CLEANUP_GRACE_SECONDS,
            )
        except BaseException as git_exc:
            with _defer_sigint_during_native_transition():
                terminal["git_boundary"] = {
                    "post_use_validation": "FAILED_OR_INTERRUPTED",
                    "identity_assurance": "NOT_SEALED__DRIFT_DETECTION_ONLY",
                    "same_account_concurrent_mutation_assumption": ("ABSENT_DURING_GOVERNED_RUN"),
                    "same_account_concurrent_mutation_protection": False,
                }
                git_code = (
                    git_exc.code
                    if isinstance(git_exc, ReproductionError)
                    else (
                        "GIT_BOUNDARY_VALIDATION_INTERRUPTED"
                        if isinstance(git_exc, KeyboardInterrupt)
                        else "GIT_BOUNDARY_VALIDATION_UNCLASSIFIED_FAILURE"
                    )
                )
                record_post_use_failure(
                    stage="GIT",
                    code=git_code,
                    reason="The local Git metadata boundary failed post-use validation.",
                    classification=type(git_exc).__name__,
                )
                exit_code = 2
        try:
            with _defer_sigint_during_native_transition():
                _close_git_boundary(plan.git_boundary)
        except BaseException as git_release_exc:
            with _defer_sigint_during_native_transition():
                record_post_use_failure(
                    stage="GIT",
                    code="GIT_BOUNDARY_RELEASE_FAILED",
                    reason="The retained Git metadata boundary could not be released.",
                    classification=type(git_release_exc).__name__,
                )
                exit_code = 2
    terminal |= _reduced_assurance_disclosures(
        process_tree_containment=(
            "WINDOWS_JOB_OBJECT_ENFORCED"
            if process_tree_safety.proved_empty
            and isinstance(terminal.get("process_tree_evidence"), dict)
            and terminal["process_tree_evidence"].get("proved_for_terminal_pass") is True
            else "UNPROVABLE"
        )
    )
    cleanup_snapshot = _publish_persistent_object_snapshot(
        transaction,
        filename="namespace-cleanup.json",
        phase="CLEANUP",
        monotonic_deadline=time.monotonic() + MAX_EVIDENCE_GRACE_SECONDS,
    )
    capacity_reference = recovery.application_capacity_reference
    if capacity_reference is None:
        capacity_reference = _publish_application_capacity_evidence(
            plan,
            transaction,
            monotonic_deadline=time.monotonic() + MAX_EVIDENCE_GRACE_SECONDS,
        )
        recovery.application_capacity_reference = dict(capacity_reference)
    coordinator_reference = recovery.coordinator_evidence_reference
    if coordinator_reference is None:
        coordinator_reference = _publish_coordinator_evidence(
            plan,
            transaction,
            terminal=terminal,
            command_refs=command_refs,
            capacity_reference=capacity_reference,
        )
        recovery.coordinator_evidence_reference = dict(coordinator_reference)
    _publish_transaction_transition(
        transaction,
        filename="transaction-040-cleanup.json",
        sequence=40,
        phase="CLEANUP_COMPLETE",
        details={
            "persistent_snapshot": cleanup_snapshot["reference"],
            "scratch_disposition": cleanup_snapshot["scratch_disposition"],
            "output_disposition": cleanup_snapshot["output_disposition"],
            "post_cutoff_creation_policy": cleanup_snapshot["post_cutoff_creation_policy"],
            "application_capacity_evidence": capacity_reference,
            "coordinator_evidence": coordinator_reference,
        },
    )
    terminal["application_capacity_evidence"] = capacity_reference
    terminal["coordinator_evidence"] = coordinator_reference
    terminal["evidence_transaction"] = _compact_transaction_chain_evidence(transaction)
    if exit_code == 0 and terminal.get("status") == COORDINATOR_READY_STATUS:
        _publish_transaction_transition(
            transaction,
            filename="transaction-050-terminal-ready.json",
            sequence=50,
            phase="COORDINATOR_TERMINAL_READY",
            details={
                "status": COORDINATOR_READY_STATUS,
                "cleanup": terminal.get("cleanup"),
                "persistent_snapshot_refs": [
                    snapshot["reference"]
                    for snapshot in _transaction_chain_evidence(transaction)["persistent_snapshots"]
                ],
                "application_capacity_evidence": capacity_reference,
                "coordinator_evidence": coordinator_reference,
            },
        )
    else:
        primary_failure_details = terminal.get("primary_failure")
        if not isinstance(primary_failure_details, dict):
            primary_failure_details = {
                "terminal_stage": str(terminal.get("terminal_stage", "FINALIZATION")),
                "reason_code": str(
                    terminal.get("reason_code", "UNCLASSIFIED_REPRODUCTION_FAILURE")
                ),
                "classification": "ReproductionError",
            }
            terminal["primary_failure"] = primary_failure_details
        secondary_failure_codes = terminal.get("secondary_failure_codes", [])
        if not isinstance(secondary_failure_codes, list):
            secondary_failure_codes = ["SECONDARY_FAILURE_LEDGER_INVALID"]
            terminal["secondary_failure_codes"] = secondary_failure_codes
        failure_filename: str | None = None
        failure_index: int | None = None
        for recovery_index in range(900, 908):
            candidate_filename = f"transaction-{recovery_index}-fail-closed.json"
            candidate_path = transaction.layout.artifacts / candidate_filename
            candidate_relative = (candidate_path).relative_to(transaction.root).as_posix()
            if any(
                reference.get("path") == candidate_relative for reference in transaction.transitions
            ):
                continue
            if os.path.lexists(candidate_path):
                _adopt_disk_only_transaction_transition(
                    transaction,
                    filename=candidate_filename,
                    sequence=recovery_index,
                    phase="FAIL_CLOSED_TERMINAL_READY",
                    expected_primary_failure=primary_failure_details,
                    allowed_secondary_failure_codes=secondary_failure_codes,
                )
                continue
            failure_filename = candidate_filename
            failure_index = recovery_index
            break
        if failure_filename is None or failure_index is None:
            _fail(
                "TRANSACTION_RECOVERY_EXHAUSTED",
                "No reserved fail-closed transaction transition remains.",
                stage="TRANSACTION",
                cleanup_safe=False,
            )
        failure_snapshot = _publish_persistent_object_snapshot(
            transaction,
            filename=f"namespace-recovery-{failure_index}.json",
            phase=f"RECOVERY_{failure_index}",
            monotonic_deadline=time.monotonic() + MAX_EVIDENCE_GRACE_SECONDS,
        )
        failure_transition_details = {
            "status": "FAIL_CLOSED",
            "primary_failure": primary_failure_details,
            "secondary_failure_codes": secondary_failure_codes,
            "cleanup": terminal.get("cleanup"),
            "persistent_snapshot": failure_snapshot["reference"],
            "scratch_disposition": failure_snapshot["scratch_disposition"],
            "output_disposition": failure_snapshot["output_disposition"],
            "post_cutoff_creation_policy": failure_snapshot["post_cutoff_creation_policy"],
            "application_capacity_evidence": capacity_reference,
            "coordinator_evidence": coordinator_reference,
        }
        _validate_failure_transition_details(
            transaction,
            failure_transition_details,
            sequence=failure_index,
            expected_primary_failure=primary_failure_details,
            allowed_secondary_failure_codes=secondary_failure_codes,
        )
        _publish_transaction_transition(
            transaction,
            filename=failure_filename,
            sequence=failure_index,
            phase="FAIL_CLOSED_TERMINAL_READY",
            details=failure_transition_details,
        )
    terminal["evidence_transaction"] = _compact_transaction_chain_evidence(transaction)
    terminal["completed_at"] = datetime.now(UTC).isoformat().replace("+00:00", "Z")
    terminal = _compact_coordinator_terminal(plan, terminal, transaction)
    recovery.terminal = terminal
    try:
        return _write_terminal_best_effort(plan, terminal, exit_code)
    except BaseException:
        if plan.outcome_ownership is not None and plan.outcome_ownership.value is not None:
            return plan.outcome_ownership.value
        raise


def _recover_precommit_execution_failure(
    plan: ReproductionPlan,
    recovery: ExecutionRecoveryState,
    failure: BaseException,
) -> tuple[dict[str, object], int]:
    """Fail closed when interruption escapes execution resolution before commit."""
    transaction = plan.transaction
    if transaction is None:
        _fail(
            "EVIDENCE_TRANSACTION_REQUIRED",
            "Precommit recovery requires a durable evidence transaction.",
            stage="TRANSACTION_RECOVERY",
            cleanup_safe=False,
        )
    with _defer_sigint_during_native_transition():
        if recovery.primary_failure is None:
            recovery.primary_failure = failure
        retained_failure = recovery.primary_failure
        if recovery.primary_failure_evidence is None:
            if isinstance(retained_failure, ReproductionError):
                retained_stage = retained_failure.stage
                retained_code = retained_failure.code
            elif isinstance(retained_failure, KeyboardInterrupt):
                retained_stage = "FINALIZATION"
                retained_code = "REPRODUCTION_FINALIZATION_INTERRUPTED"
            else:
                retained_stage = "FINALIZATION"
                retained_code = "UNCLASSIFIED_REPRODUCTION_FINALIZATION_FAILURE"
            recovery.primary_failure_evidence = {
                "terminal_stage": retained_stage,
                "reason_code": retained_code,
                "classification": type(retained_failure).__name__,
            }
    retained_secondary = (
        recovery.terminal.get("secondary_failure_codes")
        if isinstance(recovery.terminal, dict)
        else None
    )
    if retained_secondary is not None:
        if not isinstance(retained_secondary, list) or len(retained_secondary) > 32:
            _retain_secondary_failure_code(recovery, "SECONDARY_FAILURE_LEDGER_INVALID")
        else:
            for retained_code in retained_secondary:
                _retain_secondary_failure_code(
                    recovery,
                    retained_code
                    if isinstance(retained_code, str)
                    else "SECONDARY_FAILURE_CODE_INVALID",
                )
    primary_failure = recovery.primary_failure
    if failure is not primary_failure:
        secondary_code = (
            failure.code
            if isinstance(failure, ReproductionError)
            else (
                "RECOVERY_INTERRUPTED"
                if isinstance(failure, KeyboardInterrupt)
                else "RECOVERY_UNCLASSIFIED_FAILURE"
            )
        )
        _retain_secondary_failure_code(recovery, secondary_code)
    cleanup_safe = recovery.cleanup_safe and recovery.process_tree_safety.proved_empty
    observed_ids: set[int] = set()
    for observed_root in (primary_failure, failure):
        observed: BaseException | None = observed_root
        while observed is not None and id(observed) not in observed_ids:
            observed_ids.add(id(observed))
            if isinstance(observed, ReproductionError):
                cleanup_safe = cleanup_safe and observed.cleanup_safe
            observed = observed.__context__

    recovery_errors: list[str] = list(recovery.secondary_failure_codes)

    def record_recovery_error(code: str, *, cleanup_uncertain: bool = False) -> None:
        nonlocal cleanup_safe
        with _defer_sigint_during_native_transition():
            if cleanup_uncertain:
                cleanup_safe = False
                recovery.cleanup_safe = False
            if code not in recovery.secondary_failure_codes:
                if len(recovery.secondary_failure_codes) < 32:
                    recovery.secondary_failure_codes.append(code)
                elif "SECONDARY_FAILURE_LEDGER_OVERFLOW" not in recovery.secondary_failure_codes:
                    recovery.secondary_failure_codes[-1] = "SECONDARY_FAILURE_LEDGER_OVERFLOW"
            if code not in recovery_errors:
                if len(recovery_errors) < 64:
                    recovery_errors.append(code)
                elif "RECOVERY_FAILURE_LEDGER_OVERFLOW" not in recovery_errors:
                    recovery_errors[-1] = "RECOVERY_FAILURE_LEDGER_OVERFLOW"

    runtime_lease = recovery.runtime_ownership.lease
    if runtime_lease is not None and not runtime_lease.closed:
        runtime_post_use = dict(runtime_lease.evidence)
        try:
            if not runtime_lease.validated:
                _validate_dependency_runtime(
                    runtime_lease,
                    plan.root,
                    monotonic_deadline=time.monotonic() + MAX_CLEANUP_GRACE_SECONDS,
                )
            runtime_post_use["post_use_validation"] = "VALIDATED_AFTER_PRECOMMIT_FAILURE"
        except BaseException as runtime_validation_failure:
            with _defer_sigint_during_native_transition():
                runtime_post_use["post_use_validation"] = "FAILED_OR_INTERRUPTED"
                record_recovery_error(
                    runtime_validation_failure.code
                    if isinstance(runtime_validation_failure, ReproductionError)
                    else (
                        "DEPENDENCY_RUNTIME_VALIDATION_INTERRUPTED"
                        if isinstance(runtime_validation_failure, KeyboardInterrupt)
                        else "DEPENDENCY_RUNTIME_VALIDATION_UNCLASSIFIED_FAILURE"
                    )
                )
        try:
            _close_dependency_runtime(runtime_lease)
            runtime_post_use["retained_handle_guard"] = "RELEASED_AFTER_PRECOMMIT_FAILURE"
        except BaseException as runtime_release_failure:
            with _defer_sigint_during_native_transition():
                runtime_post_use["retained_handle_guard"] = "RELEASE_UNCERTAIN"
                record_recovery_error(
                    runtime_release_failure.code
                    if isinstance(runtime_release_failure, ReproductionError)
                    else (
                        "DEPENDENCY_RUNTIME_RELEASE_INTERRUPTED"
                        if isinstance(runtime_release_failure, KeyboardInterrupt)
                        else "DEPENDENCY_RUNTIME_RELEASE_UNCLASSIFIED_FAILURE"
                    )
                )
        if recovery.terminal is not None:
            recovery.terminal["dependency_runtime"] = runtime_post_use

    if plan.git_boundary is not None and not plan.git_boundary.closed:
        try:
            git_post_use = _validate_git_boundary(
                plan.git_boundary,
                plan.root,
                monotonic_deadline=time.monotonic() + MAX_CLEANUP_GRACE_SECONDS,
            )
        except BaseException as git_validation_failure:
            with _defer_sigint_during_native_transition():
                git_post_use = {
                    "post_use_validation": "FAILED_OR_INTERRUPTED",
                    "identity_assurance": "NOT_SEALED__DRIFT_DETECTION_ONLY",
                    "same_account_concurrent_mutation_assumption": ("ABSENT_DURING_GOVERNED_RUN"),
                    "same_account_concurrent_mutation_protection": False,
                }
                record_recovery_error(
                    git_validation_failure.code
                    if isinstance(git_validation_failure, ReproductionError)
                    else (
                        "GIT_BOUNDARY_VALIDATION_INTERRUPTED"
                        if isinstance(git_validation_failure, KeyboardInterrupt)
                        else "GIT_BOUNDARY_VALIDATION_UNCLASSIFIED_FAILURE"
                    )
                )
        try:
            _close_git_boundary(plan.git_boundary)
        except BaseException as git_release_failure:
            with _defer_sigint_during_native_transition():
                record_recovery_error(
                    git_release_failure.code
                    if isinstance(git_release_failure, ReproductionError)
                    else (
                        "GIT_BOUNDARY_RELEASE_INTERRUPTED"
                        if isinstance(git_release_failure, KeyboardInterrupt)
                        else "GIT_BOUNDARY_RELEASE_UNCLASSIFIED_FAILURE"
                    )
                )
        if recovery.terminal is not None:
            recovery.terminal["git_boundary"] = git_post_use

    if "PRETERMINAL" not in transaction.persistent_snapshots:
        try:
            _publish_persistent_object_snapshot(
                transaction,
                filename="namespace-preterminal.json",
                phase="PRETERMINAL",
                monotonic_deadline=time.monotonic() + MAX_EVIDENCE_GRACE_SECONDS,
            )
        except BaseException as snapshot_failure:
            with _defer_sigint_during_native_transition():
                snapshot_code = (
                    snapshot_failure.code
                    if isinstance(snapshot_failure, ReproductionError)
                    else (
                        "PERSISTENT_SNAPSHOT_INTERRUPTED"
                        if isinstance(snapshot_failure, KeyboardInterrupt)
                        else "PERSISTENT_SNAPSHOT_UNCLASSIFIED_FAILURE"
                    )
                )
                record_recovery_error(snapshot_code, cleanup_uncertain=True)
                cleanup_safe = False
                recovery.cleanup_safe = False

    if (
        cleanup_safe
        and transaction.validated_output_inventory is None
        and os.path.lexists(plan.layout.output)
    ):
        try:
            _remove_owned_tree(
                plan.layout.output,
                plan.layout.output_identity,
                plan.root,
                monotonic_deadline=time.monotonic() + MAX_CLEANUP_GRACE_SECONDS,
            )
        except BaseException as output_cleanup_failure:
            with _defer_sigint_during_native_transition():
                record_recovery_error(
                    output_cleanup_failure.code
                    if isinstance(output_cleanup_failure, ReproductionError)
                    else (
                        "OUTPUT_CLEANUP_INTERRUPTED"
                        if isinstance(output_cleanup_failure, KeyboardInterrupt)
                        else "OUTPUT_CLEANUP_UNCLASSIFIED_FAILURE"
                    ),
                    cleanup_uncertain=True,
                )
                cleanup_safe = False
                recovery.cleanup_safe = False
    if cleanup_safe and os.path.lexists(plan.layout.scratch):
        try:
            _remove_owned_tree(
                plan.layout.scratch,
                plan.layout.scratch_identity,
                plan.root,
                monotonic_deadline=time.monotonic() + MAX_CLEANUP_GRACE_SECONDS,
            )
        except BaseException as scratch_cleanup_failure:
            with _defer_sigint_during_native_transition():
                record_recovery_error(
                    scratch_cleanup_failure.code
                    if isinstance(scratch_cleanup_failure, ReproductionError)
                    else (
                        "SCRATCH_CLEANUP_INTERRUPTED"
                        if isinstance(scratch_cleanup_failure, KeyboardInterrupt)
                        else "SCRATCH_CLEANUP_UNCLASSIFIED_FAILURE"
                    ),
                    cleanup_uncertain=True,
                )
                cleanup_safe = False
                recovery.cleanup_safe = False

    if "CLEANUP" not in transaction.persistent_snapshots:
        cleanup_snapshot = _publish_persistent_object_snapshot(
            transaction,
            filename="namespace-cleanup.json",
            phase="CLEANUP",
            monotonic_deadline=time.monotonic() + MAX_EVIDENCE_GRACE_SECONDS,
        )
    else:
        cleanup_snapshot = dict(transaction.persistent_snapshots["CLEANUP"])
    terminal = recovery.terminal or _terminal_base(
        mode=plan.mode,
        scenario=plan.scenario,
        reproduction_id=plan.reproduction_id,
        started_at=plan.started_at.isoformat().replace("+00:00", "Z"),
    )
    recovery.terminal = terminal
    terminal.setdefault("authority_disposition", "NO_TIER_1_AUTHORITY_GRANTED_OR_CONSUMED")
    if isinstance(primary_failure, ReproductionError):
        terminal_stage = primary_failure.stage
        reason_code = primary_failure.code
        reason = str(primary_failure)
    elif isinstance(primary_failure, KeyboardInterrupt):
        terminal_stage = "FINALIZATION"
        reason_code = "REPRODUCTION_FINALIZATION_INTERRUPTED"
        reason = "Reproduction finalization was interrupted and failed closed."
    else:
        terminal_stage = "FINALIZATION"
        reason_code = "UNCLASSIFIED_REPRODUCTION_FINALIZATION_FAILURE"
        reason = "Reproduction finalization failed without disclosing unbounded detail."
    if recovery.primary_failure_evidence is not None:
        primary_failure_details = dict(recovery.primary_failure_evidence)
        terminal_stage = str(primary_failure_details["terminal_stage"])
        reason_code = str(primary_failure_details["reason_code"])
        if terminal.get("reason_code") == reason_code and isinstance(terminal.get("reason"), str):
            reason = str(terminal["reason"])
        else:
            reason = "The retained primary failure preceded later finalization failure."
    else:
        primary_failure_details = {
            "terminal_stage": terminal_stage,
            "reason_code": reason_code,
            "classification": type(primary_failure).__name__,
        }
        recovery.primary_failure_evidence = dict(primary_failure_details)
    terminal |= _reduced_assurance_disclosures(
        process_tree_containment=(
            "WINDOWS_JOB_OBJECT_ENFORCED"
            if recovery.process_tree_safety.proved_empty
            and isinstance(terminal.get("process_tree_evidence"), dict)
            and terminal["process_tree_evidence"].get("proved_for_terminal_pass") is True
            else "UNPROVABLE"
        )
    )
    capacity_reference = recovery.application_capacity_reference
    if capacity_reference is None:
        capacity_reference = _publish_application_capacity_evidence(
            plan,
            transaction,
            monotonic_deadline=time.monotonic() + MAX_EVIDENCE_GRACE_SECONDS,
        )
        recovery.application_capacity_reference = dict(capacity_reference)
    coordinator_reference = recovery.coordinator_evidence_reference
    if coordinator_reference is None:
        coordinator_reference = _publish_coordinator_evidence(
            plan,
            transaction,
            terminal=terminal,
            command_refs=recovery.command_refs,
            capacity_reference=capacity_reference,
        )
        recovery.coordinator_evidence_reference = dict(coordinator_reference)
    _publish_transaction_transition(
        transaction,
        filename="transaction-040-cleanup.json",
        sequence=40,
        phase="CLEANUP_COMPLETE",
        details={
            "persistent_snapshot": cleanup_snapshot["reference"],
            "scratch_disposition": cleanup_snapshot["scratch_disposition"],
            "output_disposition": cleanup_snapshot["output_disposition"],
            "post_cutoff_creation_policy": cleanup_snapshot["post_cutoff_creation_policy"],
            "application_capacity_evidence": capacity_reference,
            "coordinator_evidence": coordinator_reference,
        },
    )

    recovery_index: int | None = None
    for candidate_index in range(900, 908):
        candidate_filename = f"transaction-{candidate_index}-fail-closed.json"
        candidate_path = transaction.layout.artifacts / candidate_filename
        candidate_relative = candidate_path.relative_to(transaction.root).as_posix()
        if any(
            reference.get("path") == candidate_relative for reference in transaction.transitions
        ):
            continue
        if os.path.lexists(candidate_path):
            _adopt_disk_only_transaction_transition(
                transaction,
                filename=candidate_filename,
                sequence=candidate_index,
                phase="FAIL_CLOSED_TERMINAL_READY",
                expected_primary_failure=primary_failure_details,
                allowed_secondary_failure_codes=recovery.secondary_failure_codes,
            )
            continue
        recovery_index = candidate_index
        break
    if recovery_index is None:
        _fail(
            "TRANSACTION_RECOVERY_EXHAUSTED",
            "No reserved fail-closed transaction generation remains.",
            stage="TRANSACTION_RECOVERY",
            cleanup_safe=False,
        )
    recovery_snapshot = _publish_persistent_object_snapshot(
        transaction,
        filename=f"namespace-recovery-{recovery_index}.json",
        phase=f"RECOVERY_{recovery_index}",
        monotonic_deadline=time.monotonic() + MAX_EVIDENCE_GRACE_SECONDS,
    )

    for pass_only_key in (
        "stable_equivalence",
        "candidate_output_inventory",
        "retained_evidence",
    ):
        terminal.pop(pass_only_key, None)
    output_absent = not os.path.lexists(plan.layout.output)
    scratch_absent = not os.path.lexists(plan.layout.scratch)
    terminal |= {
        "status": "FAIL_CLOSED",
        "terminal_stage": terminal_stage,
        "reason_code": reason_code,
        "reason": reason,
        "primary_failure": primary_failure_details,
        "secondary_failure_codes": list(recovery.secondary_failure_codes),
        "commands": recovery.command_refs,
        "cleanup": {
            "partial_output": "REMOVED_AND_ABSENT" if output_absent else "UNCERTAIN",
            "scratch_environment": ("REMOVED_AND_ABSENT" if scratch_absent else "UNCERTAIN"),
            "uncertainty": (
                bool(recovery_errors) or not cleanup_safe or not output_absent or not scratch_absent
            ),
            "error_codes": recovery_errors,
        },
        "retained_evidence": {
            "run_root": plan.layout.run_root.relative_to(plan.root).as_posix(),
            "fixture": (plan.layout.fixtures / "project").relative_to(plan.root).as_posix(),
        },
        "synthetic_fixture_binding": _synthetic_fixture_binding(),
        "public_provenance": (
            dict(plan.public_provenance) if plan.public_provenance is not None else "ABSENT"
        ),
        "completed_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
    }
    terminal |= _reduced_assurance_disclosures(
        process_tree_containment=(
            "WINDOWS_JOB_OBJECT_ENFORCED"
            if recovery.process_tree_safety.proved_empty
            and isinstance(terminal.get("process_tree_evidence"), dict)
            and terminal["process_tree_evidence"].get("proved_for_terminal_pass") is True
            else "UNPROVABLE"
        )
    )
    recovery_transition_details = {
        "status": "FAIL_CLOSED",
        "primary_failure": terminal["primary_failure"],
        "secondary_failure_codes": list(recovery.secondary_failure_codes),
        "cleanup": terminal["cleanup"],
        "persistent_snapshot": recovery_snapshot["reference"],
        "scratch_disposition": recovery_snapshot["scratch_disposition"],
        "output_disposition": recovery_snapshot["output_disposition"],
        "post_cutoff_creation_policy": recovery_snapshot["post_cutoff_creation_policy"],
        "application_capacity_evidence": capacity_reference,
        "coordinator_evidence": coordinator_reference,
    }
    _validate_failure_transition_details(
        transaction,
        recovery_transition_details,
        sequence=recovery_index,
        expected_primary_failure=primary_failure_details,
        allowed_secondary_failure_codes=recovery.secondary_failure_codes,
    )
    _publish_transaction_transition(
        transaction,
        filename=f"transaction-{recovery_index}-fail-closed.json",
        sequence=recovery_index,
        phase="FAIL_CLOSED_TERMINAL_READY",
        details=recovery_transition_details,
    )
    terminal["application_capacity_evidence"] = capacity_reference
    terminal["coordinator_evidence"] = coordinator_reference
    terminal["evidence_transaction"] = _compact_transaction_chain_evidence(transaction)
    terminal["completed_at"] = datetime.now(UTC).isoformat().replace("+00:00", "Z")
    terminal = _compact_coordinator_terminal(plan, terminal, transaction)
    recovery.terminal = terminal
    return _write_terminal_best_effort(plan, terminal, 2)


def _execute_reproduction_plan(plan: ReproductionPlan) -> tuple[dict[str, object], int]:
    """Own the layout until an exact terminal outcome is durably committed."""
    recovery = ExecutionRecoveryState(
        terminal=None,
        command_refs=[dict(reference) for reference in plan.preflight_command_refs],
        process_tree_safety=ProcessTreeSafety(),
        runtime_ownership=DependencyRuntimeOwnership(),
    )
    try:
        if plan.layout_ownership is not None:
            plan.layout_ownership.executor_owned = True
        return _execute_reproduction_plan_once(plan, recovery)
    except BaseException as failure:
        if plan.outcome_ownership is not None and plan.outcome_ownership.value is not None:
            return plan.outcome_ownership.value
        recovery_failure = failure
        while True:
            try:
                if recovery.primary_failure is None:
                    with _defer_sigint_during_native_transition():
                        retained_primary = (
                            recovery.terminal.get("primary_failure")
                            if isinstance(recovery.terminal, dict)
                            else None
                        )
                        if isinstance(retained_primary, dict) and set(retained_primary) == {
                            "terminal_stage",
                            "reason_code",
                            "classification",
                        }:
                            recovery.primary_failure_evidence = dict(retained_primary)
                            recovery.primary_failure = ReproductionError(
                                str(retained_primary["reason_code"]),
                                (
                                    "The retained primary failure preceded later "
                                    "finalization failure."
                                ),
                                stage=str(retained_primary["terminal_stage"]),
                                cleanup_safe=recovery.cleanup_safe,
                            )
                        else:
                            recovery.primary_failure = failure
                return _recover_precommit_execution_failure(plan, recovery, recovery_failure)
            except KeyboardInterrupt as interrupted:
                if plan.outcome_ownership is not None and plan.outcome_ownership.value is not None:
                    return plan.outcome_ownership.value
                # Recovery is idempotent.  A repeated catchable interrupt may
                # restart it, but may not strand executor-owned output without
                # a terminal-evidence attempt.
                recovery_failure = interrupted
            except ReproductionError as retry_failure:
                if plan.outcome_ownership is not None and plan.outcome_ownership.value is not None:
                    return plan.outcome_ownership.value
                if retry_failure.code == "TERMINAL_EVIDENCE_PUBLICATION_FAILED":
                    recovery_failure = retry_failure
                    continue
                raise


def _require_governed_filesystem_provider() -> NoReturn:
    """Refuse before Git until the accepted filesystem-provider boundary exists."""
    _fail(
        "FILESYSTEM_CONTAINMENT_PROVIDER_UNAVAILABLE",
        "Governed execution requires the separately frozen filesystem containment provider.",
        stage="RUNTIME_BOUNDARY",
    )


def _require_trusted_synthetic_runtime_prerequisites() -> None:
    """Keep the static successor dormant until all independent identities are frozen."""
    missing = [
        name
        for name, value in (
            ("PROJECT_STANDARD_POWERSHELL7_IDENTITY", PROJECT_STANDARD_POWERSHELL7_IDENTITY),
            ("PROJECT_LOCAL_CPYTHON_BASE_IDENTITY", PROJECT_LOCAL_CPYTHON_BASE_IDENTITY),
            ("EXTERNAL_GIT_RUNTIME_CLOSURE_IDENTITY", EXTERNAL_GIT_RUNTIME_CLOSURE_IDENTITY),
            ("TRUSTED_SYNTHETIC_GATE_SCRIPT_IDENTITY", TRUSTED_SYNTHETIC_GATE_SCRIPT_IDENTITY),
            ("TRUSTED_SYNTHETIC_GATE_DOCTOR_IDENTITY", TRUSTED_SYNTHETIC_GATE_DOCTOR_IDENTITY),
            ("TRUSTED_SYNTHETIC_GATE_TEST_IDENTITY", TRUSTED_SYNTHETIC_GATE_TEST_IDENTITY),
            ("TRUSTED_SYNTHETIC_GATE_RUNTIME_IDENTITY", TRUSTED_SYNTHETIC_GATE_RUNTIME_IDENTITY),
            (
                "TRUSTED_SYNTHETIC_GATE_DEPENDENCY_IDENTITY",
                TRUSTED_SYNTHETIC_GATE_DEPENDENCY_IDENTITY,
            ),
            ("TRUSTED_SYNTHETIC_GATE_SOURCE_IDENTITY", TRUSTED_SYNTHETIC_GATE_SOURCE_IDENTITY),
            ("TRUSTED_SYNTHETIC_GATE_GIT_IDENTITY", TRUSTED_SYNTHETIC_GATE_GIT_IDENTITY),
        )
        if value is None
    ]
    if missing:
        _fail(
            "TRUSTED_SYNTHETIC_RUNTIME_PREREQUISITES_UNSET",
            "Trusted-synthetic execution remains unavailable because separately frozen "
            "PowerShell 7, project-local CPython base, external-Git closure, or trusted-synthetic "
            "gate identities are unset.",
            stage="RUNTIME_BOUNDARY",
        )


def run_rehearsal(
    root: Path,
    *,
    reproduction_id: str,
    scenario: str,
    enforce_governance: bool = True,
    now: datetime | None = None,
    outcome_ownership: CommittedOutcomeOwnership | None = None,
    public_provenance: Mapping[str, object] | None = None,
    monotonic_deadline: float | None = None,
) -> tuple[dict[str, object], int]:
    """Run one real-normalizer synthetic success or post-verify failure exercise."""
    if monotonic_deadline is None:
        monotonic_deadline = time.monotonic() + MAX_WHOLE_RUN_SECONDS
    if scenario not in REHEARSAL_SCENARIOS:
        _fail("SCENARIO_REJECTED", "The rehearsal scenario is not exact.", stage="ARGUMENTS")
    if not REPRODUCTION_ID_PATTERN.fullmatch(reproduction_id):
        _fail(
            "REPRODUCTION_ID_REJECTED",
            "The reproduction identifier is not canonical.",
            stage="ARGUMENTS",
        )
    git: Mapping[str, object] | None = None
    static: Mapping[str, object] | None = None
    git_boundary: GitBoundary | None = None
    git_ownership = GitBoundaryOwnership()
    layout: RunLayout | None = None
    transaction: EvidenceTransaction | None = None
    plan: ReproductionPlan | None = None
    layout_ownership = LayoutOwnership()
    committed = outcome_ownership or CommittedOutcomeOwnership()
    preflight_command_refs: list[dict[str, object]] = []
    run_started_at = (now or datetime.now(UTC)).astimezone(UTC)
    planned_run_root = root / REHEARSAL_BASE_RELATIVE_PATH / f"rehearsal-{reproduction_id}"
    capacity_ledger = _install_application_capacity_ledger(
        root,
        planned_run_root,
        stage="APPLICATION_CAPACITY",
    )
    try:
        _remaining_seconds(monotonic_deadline, stage="LAYOUT")
        layout = _make_rehearsal_layout(
            root,
            reproduction_id,
            ownership=layout_ownership,
        )
        # Ownership transfers only after genesis and a recoverable plan exist.
        # A pre-genesis failure therefore remains safely removable, while every
        # post-genesis failure receives an exact fail-closed terminal attempt.
        with _defer_sigint_during_native_transition():
            transaction = _begin_evidence_transaction(
                layout,
                root,
                reproduction_id=reproduction_id,
                scenario=scenario,
                monotonic_deadline=monotonic_deadline,
            )
            layout_ownership.executor_owned = True
            plan = ReproductionPlan(
                mode="REHEARSAL",
                scenario=scenario,
                reproduction_id=reproduction_id,
                root=root,
                layout=layout,
                started_at=run_started_at,
                enforce_governance=enforce_governance,
                monotonic_deadline=monotonic_deadline,
                assurance_profile=TRUSTED_SYNTHETIC_ASSURANCE_PROFILE,
                layout_ownership=layout_ownership,
                outcome_ownership=committed,
                public_provenance=public_provenance,
                transaction=transaction,
            )
            _publish_persistent_object_snapshot(
                transaction,
                filename="namespace-admission.json",
                phase="ADMISSION",
                monotonic_deadline=monotonic_deadline,
            )
        if plan is None or transaction is None:
            _fail(
                "EVIDENCE_TRANSACTION_REQUIRED",
                "The rehearsal plan and transaction were not initialized.",
                stage="TRANSACTION",
                cleanup_safe=False,
            )
        if enforce_governance:
            if (
                public_provenance is None
                or public_provenance.get("status") != "VALIDATED_ONE_USE_WRAPPER_PROVENANCE"
            ):
                _fail(
                    "PUBLIC_PROVENANCE_REQUIRED",
                    "A governed public rehearsal requires one wrapper-issued provenance binding.",
                    stage="PUBLIC_PROVENANCE",
                )
            if Path(os.path.abspath(root)) != EXPECTED_ROOT:
                _fail("ROOT_MISMATCH", "The rehearsal root is not the MRIE root.", stage="ROOT")
            _assert_no_reparse_chain(root, root, leaf_may_be_absent=False)
            _remaining_seconds(monotonic_deadline, stage="ROOT")
            _require_trusted_synthetic_runtime_prerequisites()
            git_boundary = _prepare_git_boundary(
                root,
                monotonic_deadline=monotonic_deadline,
                ownership=git_ownership,
            )
            plan = replace(plan, git_boundary=git_boundary)
            git = _verify_rehearsal_git(
                root,
                monotonic_deadline=monotonic_deadline,
                boundary=git_boundary,
                layout=layout,
                command_refs=preflight_command_refs,
            )
            plan = replace(
                plan,
                git=git,
                preflight_command_refs=tuple(preflight_command_refs),
            )
            static = _verify_static_governance(
                root,
                monotonic_deadline=monotonic_deadline,
            )
            plan = replace(plan, static_identities=static)
        if transaction is None:
            _fail(
                "EVIDENCE_TRANSACTION_REQUIRED",
                "The rehearsal transaction was not initialized.",
                stage="TRANSACTION",
                cleanup_safe=False,
            )
        _publish_transaction_transition(
            transaction,
            filename="transaction-010-preflight.json",
            sequence=10,
            phase="PREFLIGHT_COMPLETE",
            details={
                "governance_enforced": enforce_governance,
                "git_verified": git is not None,
                "static_identities_verified": static is not None,
                "preflight_command_count": len(preflight_command_refs),
            },
        )
        plan = replace(
            plan,
            git=git,
            static_identities=static,
            git_boundary=git_boundary,
            preflight_command_refs=tuple(preflight_command_refs),
        )
        return _execute_reproduction_plan(plan)
    except BaseException as primary:
        if committed.value is not None:
            return committed.value
        if git_boundary is None:
            git_boundary = git_ownership.boundary
        if layout is None:
            layout = layout_ownership.layout
        if plan is not None and layout_ownership.executor_owned:
            if plan.git_boundary is None and git_boundary is not None:
                plan = replace(plan, git_boundary=git_boundary)
            recovery = ExecutionRecoveryState(
                terminal=None,
                command_refs=[dict(reference) for reference in preflight_command_refs],
                process_tree_safety=ProcessTreeSafety(),
                runtime_ownership=DependencyRuntimeOwnership(),
                primary_failure=primary,
            )
            recovery_failure = primary
            while True:
                try:
                    return _recover_precommit_execution_failure(
                        plan,
                        recovery,
                        recovery_failure,
                    )
                except KeyboardInterrupt as interrupted:
                    if committed.value is not None:
                        return committed.value
                    recovery_failure = interrupted
                except ReproductionError as retry_failure:
                    if committed.value is not None:
                        return committed.value
                    if retry_failure.code == "TERMINAL_EVIDENCE_PUBLICATION_FAILED":
                        recovery_failure = retry_failure
                        continue
                    raise
        layout_cleanup_failed = False
        if (
            layout is not None
            and not layout_ownership.executor_owned
            and os.path.lexists(layout.run_root)
        ):
            try:
                with _defer_sigint_during_native_transition():
                    _remove_owned_tree(
                        layout.run_root,
                        layout.run_root_identity,
                        root,
                        monotonic_deadline=time.monotonic() + MAX_CLEANUP_GRACE_SECONDS,
                    )
            except BaseException:
                layout_cleanup_failed = os.path.lexists(layout.run_root)
        git_failure: BaseException | None = None
        if git_boundary is not None and not git_boundary.closed:
            try:
                _validate_git_boundary(
                    git_boundary,
                    root,
                    monotonic_deadline=monotonic_deadline,
                )
            except BaseException as exc:
                git_failure = exc
            finally:
                try:
                    _close_git_boundary(git_boundary)
                except BaseException as exc:
                    if git_failure is None:
                        git_failure = exc
        if layout_cleanup_failed:
            _fail(
                "RUN_LAYOUT_CLEANUP_FAILED",
                "A transferred rehearsal layout could not be removed safely.",
                stage="LAYOUT",
                cleanup_safe=False,
            )
        if git_failure is not None:
            raise git_failure from primary
        raise primary
    finally:
        _clear_application_capacity_ledger(capacity_ledger)


def run_authorized_reproduction(
    root: Path, *, reproduction_id: str, now: datetime | None = None
) -> tuple[dict[str, object], int]:
    """Refuse live reproduction unconditionally in this preparation candidate."""
    if not REPRODUCTION_ID_PATTERN.fullmatch(reproduction_id):
        _fail(
            "REPRODUCTION_ID_REJECTED",
            "The reproduction identifier is not canonical.",
            stage="ARGUMENTS",
        )
    _fail(
        "AUTHORIZED_REPRODUCTION_DORMANT",
        "Live reproduction is not executable in this preparation candidate; a separate "
        "authorized, implemented, frozen, and reviewed launcher candidate is required.",
        stage="AUTHORITY",
    )


class _FailClosedArgumentParser(argparse.ArgumentParser):
    def error(self, _message: str) -> NoReturn:
        _fail(
            "ARGUMENTS_REJECTED",
            "Command-line arguments are not an exact governed invocation.",
            stage="ARGUMENTS",
        )

    def exit(self, _status: int = 0, _message: str | None = None) -> NoReturn:
        _fail(
            "ARGUMENTS_REJECTED",
            "Command-line arguments are not an exact governed invocation.",
            stage="ARGUMENTS",
        )


_RAW_ARGUMENT_VALUE_BOUNDS: Final[dict[str, int]] = {
    "--mode": 32,
    "--reproduction-id": 48,
    "--scenario": 64,
    "--public-provenance": MAX_PUBLIC_PROVENANCE_ARGUMENT_CHARACTERS,
    "--public-provenance-sha256": 64,
    "--worker-claim": 1_024,
    "--worker-claim-sha256": 64,
    "--worker-plan": 1_024,
    "--worker-plan-sha256": 64,
}


def _raw_arguments_are_bounded(arguments: Sequence[object]) -> bool:
    if len(arguments) > 10 or len(arguments) % 2 != 0:
        return False
    total_characters = 0
    seen: set[str] = set()
    for index in range(0, len(arguments), 2):
        option = arguments[index]
        value = arguments[index + 1]
        if type(option) is not str or type(value) is not str:
            return False
        maximum = _RAW_ARGUMENT_VALUE_BOUNDS.get(option)
        if maximum is None or option in seen or len(value) > maximum:
            return False
        if value.startswith("-") and option not in {
            "--public-provenance",
            "--worker-claim",
            "--worker-plan",
        }:
            return False
        seen.add(option)
        total_characters += len(option) + len(value) + 2
    return total_characters <= MAX_RAW_ARGUMENT_CHARACTERS


def _parser() -> argparse.ArgumentParser:
    parser = _FailClosedArgumentParser(allow_abbrev=False, add_help=False)
    parser.add_argument("--mode", choices=PUBLIC_MODES)
    parser.add_argument("--reproduction-id")
    parser.add_argument("--scenario", choices=REHEARSAL_SCENARIOS)
    parser.add_argument("--public-provenance", help=argparse.SUPPRESS)
    parser.add_argument("--public-provenance-sha256", help=argparse.SUPPRESS)
    parser.add_argument("--worker-claim", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--worker-claim-sha256", help=argparse.SUPPRESS)
    parser.add_argument("--worker-plan", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--worker-plan-sha256", help=argparse.SUPPRESS)
    return parser


def main(
    arguments: Sequence[str] | None = None,
    *,
    outcome_ownership: CommittedOutcomeOwnership | None = None,
) -> int:
    """Dispatch exactly one public mode or one tightly bound private worker."""
    started_at = datetime.now(UTC).isoformat().replace("+00:00", "Z")
    mode_for_terminal = "INVALID_OR_ABSENT"
    scenario_for_terminal = "INVALID_OR_ABSENT"
    reproduction_for_terminal = "INVALID_OR_ABSENT"
    committed_terminal: dict[str, object] | None = None
    committed_exit_code: int | None = None
    committed_terminal_emitted = False
    committed = outcome_ownership or CommittedOutcomeOwnership()
    try:
        raw_arguments = list(sys.argv[1:] if arguments is None else arguments)
        if (
            len(raw_arguments) >= 2
            and raw_arguments[0] == "--mode"
            and raw_arguments[1] in PUBLIC_MODES
        ):
            mode_for_terminal = str(raw_arguments[1])
            if (
                mode_for_terminal == "REHEARSAL"
                and len(raw_arguments) >= 6
                and raw_arguments[2] == "--reproduction-id"
                and type(raw_arguments[3]) is str
                and REPRODUCTION_ID_PATTERN.fullmatch(raw_arguments[3])
                and raw_arguments[4] == "--scenario"
                and raw_arguments[5] in REHEARSAL_SCENARIOS
            ):
                reproduction_for_terminal = str(raw_arguments[3])
                scenario_for_terminal = str(raw_arguments[5])
        if (
            not _raw_arguments_are_bounded(raw_arguments)
            or any(
                isinstance(item, str)
                and any(
                    item.startswith(f"{option}=")
                    for option in (
                        "--mode",
                        "--reproduction-id",
                        "--scenario",
                        "--public-provenance",
                        "--public-provenance-sha256",
                        "--worker-claim",
                        "--worker-claim-sha256",
                        "--worker-plan",
                        "--worker-plan-sha256",
                    )
                )
                for item in raw_arguments
            )
            or any(
                raw_arguments.count(option) > 1
                for option in (
                    "--mode",
                    "--reproduction-id",
                    "--scenario",
                    "--public-provenance",
                    "--public-provenance-sha256",
                    "--worker-claim",
                    "--worker-claim-sha256",
                    "--worker-plan",
                    "--worker-plan-sha256",
                )
            )
        ):
            _fail(
                "ARGUMENTS_REJECTED",
                "Command-line arguments are not an exact bounded invocation.",
                stage="ARGUMENTS",
            )
        namespace = _parser().parse_args(raw_arguments)
        if namespace.mode in PUBLIC_MODES:
            mode_for_terminal = str(namespace.mode)
        if namespace.scenario in REHEARSAL_SCENARIOS:
            scenario_for_terminal = str(namespace.scenario)
        if isinstance(namespace.reproduction_id, str) and REPRODUCTION_ID_PATTERN.fullmatch(
            namespace.reproduction_id
        ):
            reproduction_for_terminal = namespace.reproduction_id
        private_values = (
            namespace.worker_claim,
            namespace.worker_claim_sha256,
            namespace.worker_plan,
            namespace.worker_plan_sha256,
        )
        if any(value is not None for value in private_values):
            if namespace.worker_claim is None or namespace.worker_claim_sha256 is None:
                _fail(
                    "WORKER_CLAIM_REQUIRED",
                    "A private worker refuses before plan access without its parent-issued claim.",
                    stage="WORKER_CLAIM",
                )
            if (
                namespace.worker_plan is None
                or namespace.worker_plan_sha256 is None
                or namespace.mode is not None
                or namespace.reproduction_id is not None
                or namespace.scenario is not None
                or namespace.public_provenance is not None
                or namespace.public_provenance_sha256 is not None
            ):
                _fail(
                    "WORKER_ARGUMENTS_REJECTED",
                    "Private worker arguments are not exact.",
                    stage="ARGUMENTS",
                )
            return _worker_entry(
                namespace.worker_claim,
                namespace.worker_claim_sha256,
                namespace.worker_plan,
                namespace.worker_plan_sha256,
            )
        if namespace.mode is None or namespace.reproduction_id is None:
            _fail(
                "PUBLIC_ARGUMENTS_REQUIRED",
                "Public mode and reproduction ID are required.",
                stage="ARGUMENTS",
            )
        scenario = namespace.scenario or "SUCCESS"
        scenario_for_terminal = scenario
        if namespace.mode == "REHEARSAL":
            if (
                namespace.scenario is None
                or namespace.public_provenance is None
                or namespace.public_provenance_sha256 is None
            ):
                _fail(
                    "PUBLIC_PROVENANCE_REQUIRED",
                    "A governed rehearsal requires exact wrapper provenance arguments.",
                    stage="PUBLIC_PROVENANCE",
                )
            public_provenance, monotonic_deadline = _consume_public_provenance(
                namespace.public_provenance,
                namespace.public_provenance_sha256,
                reproduction_id=namespace.reproduction_id,
                scenario=scenario,
            )
            committed_terminal, committed_exit_code = run_rehearsal(
                EXPECTED_ROOT,
                reproduction_id=namespace.reproduction_id,
                scenario=scenario,
                enforce_governance=True,
                outcome_ownership=committed,
                public_provenance=public_provenance,
                monotonic_deadline=monotonic_deadline,
            )
        else:
            if (
                namespace.public_provenance is not None
                or namespace.public_provenance_sha256 is not None
            ):
                _fail(
                    "AUTHORIZED_PROVENANCE_REJECTED",
                    "Live reproduction accepts no trusted-synthetic provenance binding.",
                    stage="ARGUMENTS",
                )
            if scenario != "SUCCESS":
                _fail(
                    "AUTHORIZED_SCENARIO_REJECTED",
                    "Live reproduction permits no injected scenario.",
                    stage="ARGUMENTS",
                )
            committed_terminal, committed_exit_code = run_authorized_reproduction(
                EXPECTED_ROOT, reproduction_id=namespace.reproduction_id
            )
        if committed_terminal is None or committed_exit_code is None:
            _fail(
                "TERMINAL_OUTCOME_MISSING",
                "The governed invocation produced no terminal outcome.",
                stage="DISPATCH",
                cleanup_safe=False,
            )
        with _defer_sigint_during_native_transition():
            with contextlib.suppress(OSError, ValueError):
                sys.stdout.buffer.write(_canonical_json_bytes(committed_terminal) + b"\n")
            committed_terminal_emitted = True
        return committed_exit_code
    except ReproductionError as exc:
        if committed.value is not None:
            committed_terminal, committed_exit_code = committed.value
            if not committed_terminal_emitted:
                with _defer_sigint_during_native_transition():
                    with contextlib.suppress(OSError, ValueError):
                        sys.stdout.buffer.write(_canonical_json_bytes(committed_terminal) + b"\n")
                    committed_terminal_emitted = True
            return committed_exit_code
        terminal = _terminal_base(
            mode=mode_for_terminal,
            scenario=scenario_for_terminal,
            reproduction_id=reproduction_for_terminal,
            started_at=started_at,
        )
        terminal |= {
            "status": "REFUSED",
            "terminal_stage": exc.stage,
            "reason_code": exc.code,
            "reason": str(exc),
            "authority_disposition": "NO_TIER_1_AUTHORITY_GRANTED_OR_CONSUMED",
            "completed_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        }
        with contextlib.suppress(OSError, ValueError):
            sys.stdout.buffer.write(_canonical_json_bytes(terminal) + b"\n")
        return 2
    except BaseException as exc:
        if committed.value is not None:
            committed_terminal, committed_exit_code = committed.value
        if committed_terminal is not None and committed_exit_code is not None:
            if not committed_terminal_emitted:
                with _defer_sigint_during_native_transition():
                    with contextlib.suppress(OSError, ValueError):
                        sys.stdout.buffer.write(_canonical_json_bytes(committed_terminal) + b"\n")
                    committed_terminal_emitted = True
            return committed_exit_code
        terminal = _terminal_base(
            mode=mode_for_terminal,
            scenario=scenario_for_terminal,
            reproduction_id=reproduction_for_terminal,
            started_at=started_at,
        )
        terminal |= {
            "status": "FAIL_CLOSED",
            "terminal_stage": "DISPATCH",
            "reason_code": (
                "DISPATCH_INTERRUPTED"
                if isinstance(exc, KeyboardInterrupt)
                else "UNCLASSIFIED_DISPATCH_FAILURE"
            ),
            "reason": (
                "The invocation was interrupted and failed closed."
                if isinstance(exc, KeyboardInterrupt)
                else "The invocation failed without disclosing unbounded detail."
            ),
            "authority_disposition": "NO_TIER_1_AUTHORITY_GRANTED_OR_CONSUMED",
            "completed_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        }
        with contextlib.suppress(OSError, ValueError):
            sys.stdout.buffer.write(_canonical_json_bytes(terminal) + b"\n")
        return 2
    finally:
        try:
            _close_all_directory_leases()
        except KeyboardInterrupt:
            if committed.value is None:
                raise


if __name__ == "__main__":
    import signal

    _main_exit_code: int | None = None
    _main_outcome = CommittedOutcomeOwnership()
    try:
        _main_exit_code = main(outcome_ownership=_main_outcome)
        signal.signal(signal.SIGINT, signal.SIG_IGN)
    except KeyboardInterrupt:
        if _main_outcome.value is not None:
            _, _main_exit_code = _main_outcome.value
        if _main_exit_code is None:
            raise
        signal.signal(signal.SIGINT, signal.SIG_IGN)
    raise SystemExit(_main_exit_code)
