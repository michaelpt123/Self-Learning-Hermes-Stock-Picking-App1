"""Focused Rule 90 contracts for the dormant trusted-host transport.

All capabilities and capability outputs in this file are explicit test doubles.
They are labelled ``TEST_DOUBLE / NOT_NATIVE_EVIDENCE`` and can never be treated
as native, accepted, or governance evidence.
"""

from __future__ import annotations

import ast
import hashlib
import importlib.util
import inspect
import json
import re
import sys
import time
import types
from dataclasses import dataclass, replace
from pathlib import Path, PureWindowsPath
from typing import Any

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
TRANSPORT_PATH = PROJECT_ROOT / "scripts" / "phase3d_trusted_host_transport.py"
CONTROLLER_PATH = PROJECT_ROOT / "scripts" / "bootstrap_phase3d_runtime_supplies.ps1"
PROBE_PATH = PROJECT_ROOT / "scripts" / "phase3d_host_closure_attestation.ps1"

PROJECT_ROOT_WINDOWS = r"C:\Projects\Market Rotation Intelligence Engine"
HOST_PATH_WINDOWS = (
    r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
)
CONTROLLER_PATH_WINDOWS = (
    PROJECT_ROOT_WINDOWS + r"\scripts\bootstrap_phase3d_runtime_supplies.ps1"
)
PROBE_PATH_WINDOWS = (
    PROJECT_ROOT_WINDOWS + r"\scripts\phase3d_host_closure_attestation.ps1"
)
TRANSPORT_PATH_WINDOWS = (
    PROJECT_ROOT_WINDOWS + r"\scripts\phase3d_trusted_host_transport.py"
)

SHA_A = "A" * 64
SHA_B = "B" * 64
SHA_C = "C" * 64
SHA_D = "D" * 64
TEST_DOUBLE = "TEST_DOUBLE"
NOT_NATIVE_EVIDENCE = "NOT_NATIVE_EVIDENCE"


def _read_source(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _canonical_json(value: dict[str, object]) -> bytes:
    return (
        json.dumps(
            value,
            ensure_ascii=True,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("ascii")
        + b"\n"
    )


def _fake_sha(label: str) -> str:
    return hashlib.sha256(label.encode("ascii")).hexdigest().upper()


def _evidence_root(stage: str, action_id: str) -> str:
    return (
        PROJECT_ROOT_WINDOWS
        + rf"\build\phase3d-trusted-host-{stage}-{action_id}"
    )


def _load_transport(module_name: str) -> types.ModuleType:
    spec = importlib.util.spec_from_file_location(module_name, TRANSPORT_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(module_name, None)
        raise
    return module


@pytest.fixture(scope="module")
def transport_module() -> Any:
    module_name = "_mrie_phase3d_trusted_host_transport_contract_tests"
    module = _load_transport(module_name)
    try:
        yield module
    finally:
        sys.modules.pop(module_name, None)


def _common_action(
    *,
    action_id: str,
    action_class: str,
    schema_version: str,
    stage: str,
) -> dict[str, object]:
    return {
        "action_class": action_class,
        "action_id": action_id,
        "attempt": 1,
        "deadline_milliseconds": 120_000,
        "evidence_root": _evidence_root(stage, action_id),
        "governance_contract_sha256": SHA_A,
        "live_transport": "LIVE_TRANSPORT_BLOCKED",
        "maximum_evidence_bytes": 1_048_576,
        "measuring_supervisor_runtime_identity": (
            "MEASURING_SUPERVISOR_RUNTIME_IDENTITY_UNSET"
        ),
        "network_egress_protection": False,
        "project_root": PROJECT_ROOT_WINDOWS,
        "schema_version": schema_version,
        "supervisor_source_sha256": SHA_B,
        "transport_source_sha256": SHA_D,
    }


def _stage1_mapping(action_id: str = "rule90-stage1") -> dict[str, object]:
    value = _common_action(
        action_id=action_id,
        action_class="DIRECT_LEAF_IDENTITY_CAPTURE",
        schema_version="mrie.phase3d_trusted_host_stage1_action.v2",
        stage="stage1",
    )
    value.update(
        {
            "host_path": HOST_PATH_WINDOWS,
            "maximum_leaf_bytes": 67_108_864,
            "direct_open_protocol": "CREATEFILEW_EXACT_RETAINED_READ_ONLY_V1",
            "exclusion_policy": (
                "NO_LAUNCH_ENUMERATION_PATH_RESOLUTION_NETWORK_OR_"
                "ALTERNATE_HOST_V1"
            ),
        }
    )
    return value


def _stage2_mapping(action_id: str = "rule90-stage2") -> dict[str, object]:
    value = _common_action(
        action_id=action_id,
        action_class="RUNTIME_CLOSURE_ATTESTATION",
        schema_version="mrie.phase3d_trusted_host_stage2_action.v2",
        stage="stage2",
    )
    value.update(
        {
            "accepted_stage1_action_id": "rule90-stage1",
            "accepted_stage1_candidate_sha256": SHA_C,
            "accepted_stage1_acceptance_sha256": SHA_D,
            "accepted_stage1_acceptance_path": (
                _evidence_root("stage1", "rule90-stage1") + r"\acceptance.json"
            ),
            "accepted_stage1_action_binding_sha256": SHA_B,
            "expected_stage1_acceptance_schema": (
                "mrie.phase3d_trusted_host_leaf_acceptance.v1"
            ),
            "expected_stage1_acceptance_status": "ACCEPTED_EXACT_BYTES",
            "closure_completeness": "UNPROVED",
            "host_path": HOST_PATH_WINDOWS,
            "maximum_capture_bytes": 1_048_576,
            "probe_path": PROBE_PATH_WINDOWS,
            "probe_sha256": SHA_D,
            "arguments": [
                "-NoLogo",
                "-NoProfile",
                "-NonInteractive",
                "-File",
                PROBE_PATH_WINDOWS,
                "-ActionId",
                action_id,
            ],
            "environment_allowlist": [],
            "environment_policy": "EXPLICIT_EMPTY_ENVIRONMENT_BLOCK_V1",
            "working_directory": PROJECT_ROOT_WINDOWS,
            "temporary_root": _evidence_root("stage2", action_id) + r"\temporary",
            "application_name_protocol": "ABSOLUTE_EXACT_LPAPPLICATIONNAME_V1",
            "atomic_job_assignment_protocol": "PROC_THREAD_ATTRIBUTE_JOB_LIST_V1",
            "job_active_process_limit": 1,
            "job_limit_flags": 0x2408,
            "inherited_handle_policy": (
                "PROC_THREAD_ATTRIBUTE_HANDLE_LIST__STDIO_ONLY"
            ),
            "deadline_protocol": "FIXED_MONOTONIC_ABSOLUTE_DEADLINE_V1",
            "capture_protocol": "AGGREGATE_STDOUT_STDERR_BOUND_V1",
            "breakaway_policy": "BREAKAWAY_PROHIBITED",
            "parent_loss_policy": "PRIVATE_KILL_ON_CLOSE_JOB_HELD_BY_PARENT",
            "expected_final_process_tree_status": "EMPTY",
        }
    )
    return value


def _stage3_mapping(action_id: str = "rule90-stage3") -> dict[str, object]:
    value = _common_action(
        action_id=action_id,
        action_class="IDENTITY_BOUND_SYNTHETIC_INVOCATION",
        schema_version="mrie.phase3d_trusted_host_stage3_action.v2",
        stage="stage3",
    )
    value.update(
        {
            "accepted_closure_acceptance_sha256": SHA_A,
            "accepted_closure_manifest_sha256": SHA_D,
            "accepted_evidence_index_sha256": SHA_B,
            "accepted_evidence_index_entry_count": 1,
            "controller_path": CONTROLLER_PATH_WINDOWS,
            "controller_sha256": SHA_C,
            "expected_controller_status": (
                "SYNTHETIC_MATRIX_COMPLETE_NONTERMINAL"
            ),
            "final_pass_owner": "PYTHON_IN_PROCESS_SUPERVISOR_ONLY",
            "fixture_root": (
                PROJECT_ROOT_WINDOWS
                + rf"\build\phase3d-bootstrap-synthetic-rehearsal-{action_id}"
            ),
            "host_path": HOST_PATH_WINDOWS,
            "host_sha256": SHA_B,
            "maximum_capture_bytes": 1_048_576,
            "working_directory": PROJECT_ROOT_WINDOWS + r"\build",
            "arguments": [
                "-NoLogo",
                "-NoProfile",
                "-NonInteractive",
                "-File",
                CONTROLLER_PATH_WINDOWS,
                "-Mode",
                "SYNTHETIC_BOOTSTRAP_REHEARSAL",
                "-ActionId",
                action_id,
            ],
            "environment_allowlist": [],
            "environment_policy": "EXPLICIT_EMPTY_ENVIRONMENT_BLOCK_V1",
            "temporary_root": (
                PROJECT_ROOT_WINDOWS
                + rf"\build\phase3d-bootstrap-synthetic-rehearsal-{action_id}"
                + r"\temporary"
            ),
            "application_name_protocol": "ABSOLUTE_EXACT_LPAPPLICATIONNAME_V1",
            "atomic_job_assignment_protocol": "PROC_THREAD_ATTRIBUTE_JOB_LIST_V1",
            "job_active_process_limit": 1,
            "job_limit_flags": 0x2408,
            "inherited_handle_policy": (
                "PROC_THREAD_ATTRIBUTE_HANDLE_LIST__STDIO_ONLY"
            ),
            "deadline_protocol": "FIXED_MONOTONIC_ABSOLUTE_DEADLINE_V1",
            "capture_protocol": "AGGREGATE_STDOUT_STDERR_BOUND_V1",
            "breakaway_policy": "BREAKAWAY_PROHIBITED",
            "parent_loss_policy": "PRIVATE_KILL_ON_CLOSE_JOB_HELD_BY_PARENT",
            "expected_final_process_tree_status": "EMPTY",
            "terminal_commit_protocol": (
                "STAGED_VALIDATED_PRECOMMIT_DEADLINE_CHECK_ATOMIC_"
                "CREATE_ONCE_COMMIT_V1"
            ),
            "expected_external_terminal_schema": (
                "mrie.phase3d_trusted_host_external_terminal.v2"
            ),
            "expected_external_terminal_status": "PASS_SYNTHETIC_NONSECURITY",
            "expected_external_terminal": True,
            "expected_external_success": True,
            "expected_rule2_satisfied": True,
        }
    )
    return value


@dataclass(frozen=True)
class FakeOutput:
    """A test-only wrapper that cannot be confused with native evidence."""

    payload: Any
    evidence_class: str = TEST_DOUBLE
    native_evidence: str = NOT_NATIVE_EVIDENCE


FAKE_PE_ROLES = {
    "AMSI_MODULE",
    "CLR_RUNTIME",
    "FILE_BACKED_MANAGED_ASSEMBLY",
    "GAC_ASSEMBLY",
    "HOST_EXECUTABLE",
    "LOADED_NATIVE_MODULE",
    "POWERSHELL_ENGINE_ASSEMBLY",
    "SATELLITE_RESOURCE",
    "SECURITY_PROVIDER_MODULE",
    "WINDOWS_LOADER",
}
FAKE_MANAGED_ROLES = {
    "FILE_BACKED_MANAGED_ASSEMBLY",
    "GAC_ASSEMBLY",
    "POWERSHELL_ENGINE_ASSEMBLY",
    "SATELLITE_RESOURCE",
}
FAKE_ALL_ROLES = {
    "AMSI_MODULE",
    "CLR_RUNTIME",
    "DOTNET_CONFIGURATION",
    "FILE_BACKED_MANAGED_ASSEMBLY",
    "GAC_ASSEMBLY",
    "HOST_EXECUTABLE",
    "LOADED_NATIVE_MODULE",
    "POWERSHELL_CONFIGURATION",
    "POWERSHELL_ENGINE_ASSEMBLY",
    "POWERSHELL_FORMAT_RESOURCE",
    "POWERSHELL_LOCALIZATION_RESOURCE",
    "POWERSHELL_TYPE_RESOURCE",
    "SATELLITE_RESOURCE",
    "SECURITY_PROVIDER_MODULE",
    "WINDOWS_LOADER",
}


def _fake_closure_entry(
    *,
    path: str,
    canonical_root: str,
    roles: list[str],
    membership_kind: str,
    file_index: int,
    sha256: str,
    provider_kind: str = "NOT_SECURITY_PROVIDER",
) -> dict[str, object]:
    role_set = set(roles)
    pe_required = not role_set.isdisjoint(FAKE_PE_ROLES)
    managed_required = not role_set.isdisjoint(FAKE_MANAGED_ROLES)
    security_provider = provider_kind != "NOT_SECURITY_PROVIDER"
    membership_evidence_sha256 = _fake_sha(f"membership:{file_index}")
    membership_evidence_byte_count = 100 + file_index
    authenticode_evidence_sha256 = (
        _fake_sha(f"authenticode:{file_index}") if pe_required else None
    )
    authenticode_evidence_byte_count = 200 + file_index if pe_required else None
    security_provider_evidence_sha256 = (
        _fake_sha(f"security-provider:{file_index}")
        if security_provider
        else None
    )
    security_provider_evidence_byte_count = (
        300 + file_index if security_provider else None
    )
    return {
        "attributes": 32,
        "byte_count": 3,
        "canonical_root": canonical_root,
        "file_index": file_index,
        "file_type": 1,
        "file_version": "10.0.0.0" if pe_required else "NOT_APPLICABLE",
        "final_path": path,
        "link_count": 2,
        "managed_assembly": (
            {
                "assembly_identity": f"TEST_DOUBLE_ASSEMBLY_{file_index}",
                "mvid": f"00000000-0000-0000-0000-{file_index:012X}",
            }
            if managed_required
            else None
        ),
        "membership_kind": membership_kind,
        "observed_name": PureWindowsPath(path).name,
        "offline_authenticode_disposition": (
            "OFFLINE_CATALOG_SIGNATURE_NOT_INSPECTED_OUTSIDE_AUTHORITY"
            if pe_required
            else "NOT_APPLICABLE_NON_PE"
        ),
        "offline_authenticode_evidence_sha256": (
            authenticode_evidence_sha256
        ),
        "offline_authenticode_evidence_byte_count": (
            authenticode_evidence_byte_count
        ),
        "pe": (
            {
                "architecture": "AMD64",
                "coff_machine": 0x8664,
                "coff_timestamp": 1,
                "embedded_signature_bytes": 0,
                "embedded_signature_disposition": (
                    "EMBEDDED_SIGNATURE_TABLE_ABSENT"
                ),
                "image_version": "1.0",
                "optional_header_magic": 0x20B,
                "subsystem": 3,
                "subsystem_version": "1.0",
            }
            if pe_required
            else None
        ),
        "product_version": "10.0.0.0" if pe_required else "NOT_APPLICABLE",
        "provider_kind": provider_kind,
        "roles": sorted(roles),
        "security_provider_disposition": (
            "EXACT_USER_ACCEPTED_COMPONENT__NOT_AUTHENTICATED"
            if security_provider
            else "NOT_A_SECURITY_PROVIDER"
        ),
        "security_provider_evidence_sha256": (
            security_provider_evidence_sha256
        ),
        "security_provider_evidence_byte_count": (
            security_provider_evidence_byte_count
        ),
        "sha256": sha256,
        "stage2_membership_evidence_sha256": membership_evidence_sha256,
        "stage2_membership_evidence_byte_count": (
            membership_evidence_byte_count
        ),
        "stage2_membership_proof": (
            "PARENT_SUPERVISOR_PROVED_PROCESS_CLOSURE_AND_RETAINED_HANDLE"
        ),
        "volume_serial": 1,
    }


def _fake_evidence_index(
    manifest: dict[str, object],
    measurements: list[dict[str, object]],
) -> dict[str, object]:
    stage1_root = _evidence_root("stage1", str(manifest["stage1_action_id"]))
    stage2_root = _evidence_root("stage2", str(manifest["stage2_action_id"]))
    fixed_records = {
        "STAGE1_ACCEPTANCE": (
            stage1_root + r"\acceptance.json",
            str(manifest["stage1_acceptance_sha256"]),
            int(manifest["stage1_acceptance_byte_count"]),
        ),
        "STAGE1_ACTION_BINDING": (
            stage1_root + r"\action-binding.json",
            str(manifest["stage1_action_binding_sha256"]),
            int(manifest["stage1_action_binding_byte_count"]),
        ),
        "STAGE1_CANDIDATE": (
            stage1_root + r"\leaf-candidate.json",
            str(manifest["stage1_candidate_sha256"]),
            int(manifest["stage1_candidate_byte_count"]),
        ),
        "STAGE2_ACTION": (
            stage2_root + r"\action.json",
            str(manifest["stage2_action_sha256"]),
            int(manifest["stage2_action_byte_count"]),
        ),
        "STAGE2_ACTION_BINDING": (
            stage2_root + r"\action-binding.json",
            str(manifest["stage2_action_binding_sha256"]),
            int(manifest["stage2_action_binding_byte_count"]),
        ),
        "STAGE2_AUTHENTICODE_VERIFIER": (
            stage2_root + r"\authenticode-verifier.json",
            str(manifest["stage2_authenticode_verifier_sha256"]),
            int(manifest["stage2_authenticode_verifier_byte_count"]),
        ),
        "STAGE2_INVOCATION_BINDING": (
            stage2_root + r"\invocation-binding.json",
            str(manifest["stage2_invocation_binding_sha256"]),
            int(manifest["stage2_invocation_binding_byte_count"]),
        ),
        "STAGE2_PROCESS_TREE_PROOF": (
            stage2_root + r"\process-tree-proof.json",
            str(manifest["stage2_process_tree_proof_sha256"]),
            int(manifest["stage2_process_tree_proof_byte_count"]),
        ),
        "STAGE2_PROBE_SOURCE": (
            PROBE_PATH_WINDOWS,
            str(manifest["stage2_probe_sha256"]),
            int(manifest["stage2_probe_byte_count"]),
        ),
        "STAGE2_SECURITY_PROVIDER_INVENTORY": (
            stage2_root + r"\security-provider-inventory.json",
            str(manifest["stage2_security_provider_inventory_sha256"]),
            int(manifest["stage2_security_provider_inventory_byte_count"]),
        ),
        "STAGE2_SUPERVISOR_RUNTIME_IDENTITY": (
            stage2_root + r"\supervisor-runtime-identity.json",
            str(manifest["stage2_measuring_supervisor_runtime_identity"]),
            int(
                manifest[
                    "stage2_measuring_supervisor_runtime_identity_byte_count"
                ]
            ),
        ),
        "STAGE2_SUPERVISOR_SOURCE": (
            TRANSPORT_PATH_WINDOWS,
            str(manifest["stage2_supervisor_source_sha256"]),
            int(manifest["stage2_supervisor_source_byte_count"]),
        ),
    }
    entries = [
        {
            "byte_count": byte_count,
            "path": path,
            "record_type": record_type,
            "sha256": sha256,
        }
        for record_type, (path, sha256, byte_count) in fixed_records.items()
    ]
    derived = (
        (
            "STAGE2_MEMBERSHIP_EVIDENCE",
            "stage2_membership_evidence_sha256",
            "stage2_membership_evidence_byte_count",
            "membership-evidence",
        ),
        (
            "OFFLINE_AUTHENTICODE_EVIDENCE",
            "offline_authenticode_evidence_sha256",
            "offline_authenticode_evidence_byte_count",
            "authenticode-evidence",
        ),
        (
            "SECURITY_PROVIDER_EVIDENCE",
            "security_provider_evidence_sha256",
            "security_provider_evidence_byte_count",
            "security-provider-evidence",
        ),
    )
    for measurement in measurements:
        for record_type, field, byte_count_field, directory in derived:
            sha256 = measurement[field]
            if sha256 is None:
                continue
            entries.append(
                {
                    "byte_count": measurement[byte_count_field],
                    "path": stage2_root + rf"\{directory}\{sha256}.json",
                    "record_type": record_type,
                    "sha256": sha256,
                }
            )
    deduplicated_entries: list[dict[str, object]] = []
    seen_entries: dict[tuple[object, object], dict[str, object]] = {}
    for entry in entries:
        pair = (entry["record_type"], entry["sha256"])
        existing = seen_entries.get(pair)
        if existing == entry:
            continue
        if existing is None:
            seen_entries[pair] = entry
        deduplicated_entries.append(entry)
    entries = deduplicated_entries
    entries.sort(
        key=lambda item: (
            item["record_type"],
            item["path"],
            item["sha256"],
            item["byte_count"],
        )
    )
    return {
        "entries": entries,
        "schema_version": "mrie.phase3d_trusted_host_evidence_index.v1",
    }


def _fake_accepted_closure_bundle(
    *,
    action_id: str = "rule90-stage3",
    manifest_overrides: dict[str, object] | None = None,
    measurement_overrides: dict[str, object] | None = None,
    acceptance_overrides: dict[str, object] | None = None,
    evidence_index_mutation: str | None = None,
) -> FakeOutput:
    measurements = [
        _fake_closure_entry(
            path=(
                r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\clr.dll"
            ),
            canonical_root="WINDOWS_DOTNET",
            roles=["CLR_RUNTIME", "FILE_BACKED_MANAGED_ASSEMBLY"],
            membership_kind="ACTIVATION_MANAGED_ASSEMBLY",
            file_index=1,
            sha256=SHA_A,
        ),
        _fake_closure_entry(
            path=(
                r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\machine.config"
            ),
            canonical_root="WINDOWS_DOTNET",
            roles=["DOTNET_CONFIGURATION"],
            membership_kind="STARTUP_RESOURCE",
            file_index=2,
            sha256=SHA_C,
        ),
        _fake_closure_entry(
            path=r"C:\Windows\System32\amsi.dll",
            canonical_root="WINDOWS_SYSTEM32",
            roles=["AMSI_MODULE"],
            membership_kind="ACTIVATION_NATIVE_MODULE",
            file_index=3,
            sha256=SHA_D,
            provider_kind="AMSI",
        ),
        _fake_closure_entry(
            path=r"C:\Windows\System32\ntdll.dll",
            canonical_root="WINDOWS_SYSTEM32",
            roles=["WINDOWS_LOADER"],
            membership_kind="ACTIVATION_NATIVE_MODULE",
            file_index=4,
            sha256=SHA_A,
        ),
        _fake_closure_entry(
            path=(
                r"C:\Windows\System32\WindowsPowerShell\v1.0"
                r"\DotNetTypes.format.ps1xml"
            ),
            canonical_root="WINDOWS_SYSTEM32",
            roles=["POWERSHELL_FORMAT_RESOURCE"],
            membership_kind="STARTUP_RESOURCE",
            file_index=5,
            sha256=SHA_B,
        ),
        _fake_closure_entry(
            path=HOST_PATH_WINDOWS,
            canonical_root="WINDOWS_SYSTEM32",
            roles=["HOST_EXECUTABLE", "LOADED_NATIVE_MODULE"],
            membership_kind="ACTIVATION_NATIVE_MODULE",
            file_index=6,
            sha256=SHA_B,
        ),
        _fake_closure_entry(
            path=(
                r"C:\Windows\System32\WindowsPowerShell\v1.0"
                r"\powershell.exe.config"
            ),
            canonical_root="WINDOWS_SYSTEM32",
            roles=["POWERSHELL_CONFIGURATION"],
            membership_kind="STARTUP_RESOURCE",
            file_index=7,
            sha256=SHA_A,
        ),
        _fake_closure_entry(
            path=(
                r"C:\Windows\System32\WindowsPowerShell\v1.0"
                r"\System.Management.Automation.dll"
            ),
            canonical_root="WINDOWS_SYSTEM32",
            roles=["POWERSHELL_ENGINE_ASSEMBLY"],
            membership_kind="ACTIVATION_MANAGED_ASSEMBLY",
            file_index=8,
            sha256=SHA_C,
        ),
        _fake_closure_entry(
            path=r"C:\Windows\System32\WindowsPowerShell\v1.0\types.ps1xml",
            canonical_root="WINDOWS_SYSTEM32",
            roles=["POWERSHELL_TYPE_RESOURCE"],
            membership_kind="STARTUP_RESOURCE",
            file_index=9,
            sha256=SHA_D,
        ),
    ]
    if measurement_overrides:
        host_measurement = next(
            item for item in measurements if "HOST_EXECUTABLE" in item["roles"]
        )
        host_measurement.update(measurement_overrides)
    role_counts = {
        role: sum(1 for item in measurements if role in item["roles"])
        for role in FAKE_ALL_ROLES
    }

    manifest: dict[str, object] = {
        "activation_managed_count": 2,
        "activation_native_count": 3,
        "aggregate_byte_count": sum(
            int(item["byte_count"]) for item in measurements
        ),
        "bounds": {
            "max_aggregate_bytes": 1_073_741_824,
            "max_entries": 464,
            "max_leaf_bytes": 268_435_456,
            "max_path_characters": 512,
        },
        "canonical_roots": [
            {
                "canonical_path": r"C:\Windows\assembly",
                "root_class": "WINDOWS_ASSEMBLY",
            },
            {
                "canonical_path": r"C:\Windows\Microsoft.NET",
                "root_class": "WINDOWS_DOTNET",
            },
            {
                "canonical_path": r"C:\Windows\System32",
                "root_class": "WINDOWS_SYSTEM32",
            },
            {
                "canonical_path": r"C:\Windows\WinSxS",
                "root_class": "WINDOWS_WINSXS",
            },
        ],
        "closure_completeness": "COMPLETE__ZERO_UNPROVED_CLAIMS",
        "closure_policy": "WINDOWS_TRUSTED_HOST_CLOSURE_V1",
        "entry_count": len(measurements),
        "host_path": HOST_PATH_WINDOWS,
        "host_sha256": SHA_B,
        "measurements": measurements,
        "network_egress_protection": False,
        "role_counts": role_counts,
        "schema_version": "mrie.phase3d_trusted_host_closure_manifest.v3",
        "security_provider_policy": (
            "EXACT_USER_ACCEPTED_PROVIDER_SET__UNEXPECTED_ENTRY_REFUSED__"
            "AUTHENTICATION_NOT_ESTABLISHED"
        ),
        "security_provider_count": 1,
        "stage1_action_id": "rule90-stage1",
        "stage1_candidate_sha256": _fake_sha("stage1-candidate"),
        "stage1_candidate_byte_count": 401,
        "stage1_acceptance_sha256": _fake_sha("stage1-acceptance"),
        "stage1_acceptance_byte_count": 402,
        "stage1_action_binding_sha256": _fake_sha("stage1-action-binding"),
        "stage1_action_binding_byte_count": 403,
        "stage2_action_id": "rule90-stage2",
        "stage2_authenticode_policy": (
            "OFFLINE_DISPOSITION_ONLY__NO_TRUST_CHAIN_OR_CATALOG_OPEN"
        ),
        "stage2_action_sha256": _fake_sha("stage2-action"),
        "stage2_action_byte_count": 501,
        "stage2_action_binding_sha256": _fake_sha("stage2-action-binding"),
        "stage2_action_binding_byte_count": 502,
        "stage2_authenticode_verifier_sha256": _fake_sha(
            "stage2-authenticode-verifier"
        ),
        "stage2_authenticode_verifier_byte_count": 503,
        "stage2_invocation_binding_sha256": _fake_sha(
            "stage2-invocation-binding"
        ),
        "stage2_invocation_binding_byte_count": 504,
        "stage2_measuring_supervisor_runtime_identity": _fake_sha(
            "stage2-supervisor-runtime"
        ),
        "stage2_measuring_supervisor_runtime_identity_byte_count": 505,
        "stage2_probe_sha256": _fake_sha("stage2-probe"),
        "stage2_probe_byte_count": 506,
        "stage2_process_tree_proof_sha256": _fake_sha(
            "stage2-process-tree-proof"
        ),
        "stage2_process_tree_proof_byte_count": 507,
        "stage2_security_provider_inventory_sha256": _fake_sha(
            "stage2-security-provider-inventory"
        ),
        "stage2_security_provider_inventory_byte_count": 508,
        "stage2_supervisor_source_sha256": SHA_D,
        "stage2_supervisor_source_byte_count": 509,
        "stage2_unexpected_security_provider_count": 0,
        "stage2_unproved_claim_count": 0,
        "status": "COMPLETE_CANDIDATE",
        "startup_resource_count": 4,
    }
    evidence_index = _fake_evidence_index(manifest, measurements)
    evidence_entries = evidence_index["entries"]
    assert isinstance(evidence_entries, list)
    if evidence_index_mutation == "missing":
        evidence_entries.pop()
    elif evidence_index_mutation == "orphan":
        evidence_entries.append(
            {
                "byte_count": 1,
                "path": _evidence_root("stage2", "rule90-stage2")
                + "\\membership-evidence\\"
                + _fake_sha("orphan")
                + ".json",
                "record_type": "STAGE2_MEMBERSHIP_EVIDENCE",
                "sha256": _fake_sha("orphan"),
            }
        )
    elif evidence_index_mutation == "wrong_type":
        evidence_entries[0]["record_type"] = "STAGE2_ACTION"
    elif evidence_index_mutation == "wrong_path":
        evidence_entries[0]["path"] = (
            _evidence_root("stage2", "rule90-stage2") + r"\wrong.json"
        )
    elif evidence_index_mutation == "wrong_hash":
        evidence_entries[0]["sha256"] = _fake_sha("wrong")
    elif evidence_index_mutation == "wrong_byte_count":
        evidence_entries[0]["byte_count"] = (
            int(evidence_entries[0]["byte_count"]) + 1
        )
    elif evidence_index_mutation is not None:
        raise AssertionError("UNKNOWN_TEST_DOUBLE_EVIDENCE_INDEX_MUTATION")
    evidence_entries.sort(
        key=lambda item: (
            item["record_type"],
            item["path"],
            item["sha256"],
            item["byte_count"],
        )
    )
    evidence_index_payload = _canonical_json(evidence_index)
    evidence_index_sha256 = hashlib.sha256(
        evidence_index_payload
    ).hexdigest().upper()
    manifest["evidence_index"] = evidence_index
    manifest["evidence_index_entry_count"] = len(evidence_entries)
    manifest["evidence_index_sha256"] = evidence_index_sha256
    if manifest_overrides:
        manifest.update(manifest_overrides)
    manifest_payload = _canonical_json(manifest)
    manifest_sha256 = hashlib.sha256(manifest_payload).hexdigest().upper()

    acceptance: dict[str, object] = {
        "closure_manifest_sha256": manifest_sha256,
        "evidence_index_entry_count": len(evidence_entries),
        "evidence_index_sha256": evidence_index_sha256,
        "governance_contract_sha256": SHA_A,
        "independent_review_disposition": "APPROVE_ZERO_P1_ZERO_P2_ZERO_P3",
        "schema_version": "mrie.phase3d_trusted_host_closure_acceptance.v2",
        "status": "ACCEPTED_EXACT_BYTES",
        "user_acceptance_disposition": (
            "USER_ACCEPTED_EXACT_CLOSURE_MANIFEST_BYTES"
        ),
    }
    if acceptance_overrides:
        acceptance.update(acceptance_overrides)
    acceptance_payload = _canonical_json(acceptance)
    acceptance_sha256 = hashlib.sha256(acceptance_payload).hexdigest().upper()

    action_mapping = _stage3_mapping(action_id)
    action_mapping["accepted_closure_manifest_sha256"] = manifest_sha256
    action_mapping["accepted_closure_acceptance_sha256"] = acceptance_sha256
    action_mapping["accepted_evidence_index_sha256"] = evidence_index_sha256
    action_mapping["accepted_evidence_index_entry_count"] = len(evidence_entries)
    return FakeOutput(
        payload=(action_mapping, manifest_payload, acceptance_payload)
    )


def _fake_atomic_request(transport_module: Any) -> Any:
    wrapped = _fake_accepted_closure_bundle()
    action_mapping, manifest_payload, acceptance_payload = wrapped.payload
    action = transport_module.decode_action(_canonical_json(action_mapping))
    closure = transport_module._accepted_closure_measurements(
        manifest_payload,
        acceptance_payload,
        action=action,
    )
    started = time.monotonic()
    return transport_module.AtomicLaunchRequest(
        action_id=action.action_id,
        stage3_action_binding_sha256=(
            transport_module._stage3_action_binding_sha256(action)
        ),
        accepted_closure_manifest_sha256=(
            action.accepted_closure_manifest_sha256
        ),
        accepted_closure_acceptance_sha256=(
            action.accepted_closure_acceptance_sha256
        ),
        accepted_evidence_index_sha256=closure.evidence_index_sha256,
        accepted_evidence_index_entry_count=closure.evidence_index_entry_count,
        closure_measurements=closure.all_measurements,
        activation_measurements=closure.activation_measurements,
        expected_closure_inventory_payload=closure.all_inventory_payload,
        expected_activation_inventory_payload=closure.activation_inventory_payload,
        expected_activation_binding_sha256=closure.activation_binding_sha256,
        application_path=str(action.host_path),
        application_sha256=action.host_sha256,
        controller_path=str(action.controller_path),
        controller_sha256=action.controller_sha256,
        arguments=action.arguments,
        fixture_root=str(action.fixture_root),
        evidence_root=str(action.evidence_root),
        working_directory=str(action.working_directory),
        temporary_root=str(action.temporary_root),
        environment=action.environment_allowlist,
        expected_controller_status=action.expected_controller_status,
        deadline_milliseconds=action.deadline_milliseconds,
        started_monotonic=started,
        deadline_monotonic=(
            started + (action.deadline_milliseconds / 1_000)
        ),
        maximum_capture_bytes=action.maximum_capture_bytes,
        application_name_protocol=action.application_name_protocol,
        environment_policy=action.environment_policy,
        job_active_process_limit=action.job_active_process_limit,
        job_limit_flags=action.job_limit_flags,
        atomic_job_assignment_protocol=action.atomic_job_assignment_protocol,
        inherited_handle_policy=action.inherited_handle_policy,
        deadline_protocol=action.deadline_protocol,
        capture_protocol=action.capture_protocol,
        breakaway_policy=action.breakaway_policy,
        parent_loss_policy=action.parent_loss_policy,
        expected_final_process_tree_status=action.expected_final_process_tree_status,
        terminal_commit_protocol=action.terminal_commit_protocol,
        expected_external_terminal_schema=action.expected_external_terminal_schema,
        expected_external_terminal_status=action.expected_external_terminal_status,
        expected_external_terminal=action.expected_external_terminal,
        expected_external_success=action.expected_external_success,
        expected_rule2_satisfied=action.expected_rule2_satisfied,
    )


class FakeRetainedLeaf:
    evidence_class = TEST_DOUBLE
    native_evidence = NOT_NATIVE_EVIDENCE

    def __init__(self, measurements: list[FakeOutput], ledger: list[object]) -> None:
        self._measurements = list(measurements)
        self._ledger = ledger

    def measure(self) -> object:
        self._ledger.append(("retained.measure", TEST_DOUBLE, NOT_NATIVE_EVIDENCE))
        if not self._measurements:
            raise AssertionError("TEST_DOUBLE_MEASUREMENT_EXHAUSTED")
        return self._measurements.pop(0).payload

    def close(self) -> None:
        self._ledger.append(("retained.close", TEST_DOUBLE, NOT_NATIVE_EVIDENCE))


class FakeLeafReader:
    evidence_class = TEST_DOUBLE
    native_evidence = NOT_NATIVE_EVIDENCE

    def __init__(self, output: FakeOutput, ledger: list[object]) -> None:
        self._output = output
        self._ledger = ledger

    def open_exact_leaf(self, **kwargs: object) -> object:
        self._ledger.append(
            ("leaf_reader.open_exact_leaf", kwargs, TEST_DOUBLE, NOT_NATIVE_EVIDENCE)
        )
        return self._output.payload


class FakeAtomicJobLauncher:
    evidence_class = TEST_DOUBLE
    native_evidence = NOT_NATIVE_EVIDENCE

    def __init__(self, output: FakeOutput, ledger: list[object]) -> None:
        self._output = output
        self._ledger = ledger

    def launch_atomic_job(self, request: object) -> object:
        self._ledger.append(
            (
                "job_launcher.launch_atomic_job",
                request,
                TEST_DOUBLE,
                NOT_NATIVE_EVIDENCE,
            )
        )
        return self._output.payload


class FakeCandidatePublisher:
    evidence_class = TEST_DOUBLE
    native_evidence = NOT_NATIVE_EVIDENCE

    def __init__(self, output: FakeOutput, ledger: list[object]) -> None:
        self._output = output
        self._ledger = ledger

    def publish_create_once(self, **kwargs: object) -> object:
        self._ledger.append(
            ("publisher.publish_create_once", kwargs, TEST_DOUBLE, NOT_NATIVE_EVIDENCE)
        )
        return self._output.payload

    def commit_terminal_once(self, **kwargs: object) -> object:
        self._ledger.append(
            ("publisher.commit_terminal_once", kwargs, TEST_DOUBLE, NOT_NATIVE_EVIDENCE)
        )
        return self._output.payload


def _fake_capabilities() -> tuple[
    list[object], FakeLeafReader, FakeAtomicJobLauncher, FakeCandidatePublisher
]:
    ledger: list[object] = []
    unavailable = FakeOutput(payload=object())
    return (
        ledger,
        FakeLeafReader(unavailable, ledger),
        FakeAtomicJobLauncher(unavailable, ledger),
        FakeCandidatePublisher(unavailable, ledger),
    )


class _ExplodingCtypes(types.ModuleType):
    def __init__(self) -> None:
        super().__init__("ctypes")
        self.touched: list[str] = []

    def __getattr__(self, name: str) -> object:
        self.touched.append(name)
        raise AssertionError(f"IMPORT_SELECTED_NATIVE_CTYPES:{name}")


def _assigned_string_set(source: str, assignment_name: str) -> set[str]:
    tree = ast.parse(source, filename=str(TRANSPORT_PATH))
    for node in tree.body:
        if not isinstance(node, (ast.Assign, ast.AnnAssign)):
            continue
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        if not any(
            isinstance(target, ast.Name) and target.id == assignment_name
            for target in targets
        ):
            continue
        value = node.value
        assert value is not None
        if isinstance(value, ast.Call):
            assert len(value.args) == 1
            value = value.args[0]
        literal = ast.literal_eval(value)
        assert isinstance(literal, (set, frozenset, tuple, list))
        assert all(isinstance(item, str) for item in literal)
        return set(literal)
    raise AssertionError(f"ASSIGNMENT_NOT_FOUND:{assignment_name}")


def _powershell_function(source: str, name: str) -> str:
    match = re.search(rf"(?m)^function\s+{re.escape(name)}\s*\{{", source)
    assert match is not None, f"POWERSHELL_FUNCTION_NOT_FOUND:{name}"
    following = re.search(r"(?m)^function\s+[A-Za-z0-9_-]+\s*\{", source[match.end() :])
    if following is None:
        return source[match.start() :]
    return source[match.start() : match.end() + following.start()]


def test_fake_outputs_are_explicitly_non_native() -> None:
    ledger, leaf_reader, job_launcher, publisher = _fake_capabilities()
    wrapped = FakeOutput(payload={"status": "TEST_ONLY"})
    for value in (wrapped, leaf_reader, job_launcher, publisher):
        assert value.evidence_class == TEST_DOUBLE
        assert value.native_evidence == NOT_NATIVE_EVIDENCE
    assert ledger == []


def test_import_is_inert_and_does_not_select_native_bindings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sentinel = _ExplodingCtypes()
    monkeypatch.setitem(sys.modules, "ctypes", sentinel)
    module_name = f"_mrie_phase3d_transport_import_inert_{id(sentinel)}"
    module = _load_transport(module_name)
    try:
        assert sentinel.touched == []
        assert module.LIVE_TRANSPORT_BLOCKED is True
        assert module.LIVE_TRANSPORT_STATUS == "LIVE_TRANSPORT_BLOCKED"
        assert module.MEASURING_SUPERVISOR_RUNTIME_IDENTITY is None
        assert (
            module.MEASURING_SUPERVISOR_RUNTIME_STATUS
            == "MEASURING_SUPERVISOR_RUNTIME_IDENTITY_UNSET"
        )
    finally:
        sys.modules.pop(module_name, None)


@pytest.mark.parametrize(
    ("mapping_factory", "expected_type"),
    [
        (_stage1_mapping, "Stage1Action"),
        (_stage2_mapping, "Stage2Action"),
        (_stage3_mapping, "Stage3Action"),
    ],
)
def test_decode_action_accepts_only_exact_canonical_stage_schema(
    transport_module: Any,
    mapping_factory: Any,
    expected_type: str,
) -> None:
    action = transport_module.decode_action(_canonical_json(mapping_factory()))
    assert type(action).__name__ == expected_type
    assert action.attempt == 1
    assert str(action.project_root) == PROJECT_ROOT_WINDOWS
    assert action.network_egress_protection is False


@pytest.mark.parametrize("invalid_attempt", [True, 1.0, 0, 2])
def test_decode_action_rejects_non_exact_attempt_integers(
    transport_module: Any, invalid_attempt: object
) -> None:
    mapping = _stage1_mapping()
    mapping["attempt"] = invalid_attempt
    with pytest.raises(transport_module.TrustedHostProtocolError):
        transport_module.decode_action(_canonical_json(mapping))


def test_decode_action_rejects_extra_missing_duplicate_and_noncanonical_keys(
    transport_module: Any,
) -> None:
    extra = _stage1_mapping()
    extra["unexpected"] = "REFUSE"
    missing = _stage1_mapping()
    del missing["host_path"]

    with pytest.raises(transport_module.TrustedHostProtocolError):
        transport_module.decode_action(_canonical_json(extra))
    with pytest.raises(transport_module.TrustedHostProtocolError):
        transport_module.decode_action(_canonical_json(missing))

    canonical = _canonical_json(_stage1_mapping()).decode("ascii")
    needle = '"action_id":"rule90-stage1"'
    duplicate = canonical.replace(needle, needle + "," + needle, 1).encode("ascii")
    with pytest.raises(transport_module.TrustedHostProtocolError):
        transport_module.decode_action(duplicate)

    pretty = json.dumps(_stage1_mapping(), indent=2, sort_keys=True).encode("ascii")
    with pytest.raises(transport_module.TrustedHostProtocolError):
        transport_module.decode_action(pretty)


def test_decode_action_rejects_case_and_separator_path_aliases(
    transport_module: Any,
) -> None:
    cases: list[dict[str, object]] = []

    stage1_case = _stage1_mapping()
    stage1_case["project_root"] = PROJECT_ROOT_WINDOWS.lower()
    cases.append(stage1_case)

    stage1_separator = _stage1_mapping()
    stage1_separator["evidence_root"] = str(
        stage1_separator["evidence_root"]
    ).replace("\\", "/")
    cases.append(stage1_separator)

    stage2_predecessor_separator = _stage2_mapping()
    stage2_predecessor_separator["accepted_stage1_acceptance_path"] = str(
        stage2_predecessor_separator["accepted_stage1_acceptance_path"]
    ).replace("\\", "/")
    cases.append(stage2_predecessor_separator)

    stage2_probe_case = _stage2_mapping()
    stage2_probe_case["probe_path"] = PROBE_PATH_WINDOWS.lower()
    cases.append(stage2_probe_case)

    stage3_controller_separator = _stage3_mapping()
    stage3_controller_separator["controller_path"] = (
        CONTROLLER_PATH_WINDOWS.replace("\\", "/")
    )
    cases.append(stage3_controller_separator)

    stage3_temporary_case = _stage3_mapping()
    stage3_temporary_case["temporary_root"] = str(
        stage3_temporary_case["temporary_root"]
    ).lower()
    cases.append(stage3_temporary_case)

    for mapping in cases:
        with pytest.raises(transport_module.TrustedHostProtocolError):
            transport_module.decode_action(_canonical_json(mapping))


def test_atomic_launch_request_rejects_rendered_path_aliases(
    transport_module: Any,
) -> None:
    request = _fake_atomic_request(transport_module)
    aliases = (
        {"application_path": request.application_path.replace("\\", "/")},
        {"controller_path": request.controller_path.lower()},
        {"fixture_root": request.fixture_root.replace("\\", "/")},
        {"evidence_root": request.evidence_root.lower()},
        {"working_directory": request.working_directory.replace("\\", "/")},
        {"temporary_root": request.temporary_root.lower()},
    )

    for mutation in aliases:
        with pytest.raises(transport_module.TrustedHostProtocolError):
            replace(request, **mutation)


@pytest.mark.parametrize(
    ("mapping_factory", "binding_name"),
    [
        (_stage1_mapping, "_stage1_action_binding_record"),
        (_stage2_mapping, "_stage2_action_binding_record"),
        (_stage3_mapping, "_stage3_action_binding_record"),
    ],
)
def test_action_binding_records_cover_the_complete_canonical_action(
    transport_module: Any,
    mapping_factory: Any,
    binding_name: str,
) -> None:
    mapping = mapping_factory()
    action = transport_module.decode_action(_canonical_json(mapping))
    binding = getattr(transport_module, binding_name)(action)

    assert binding == mapping
    binding_payload = _canonical_json(binding)
    expected_sha256 = hashlib.sha256(binding_payload).hexdigest().upper()
    sha_name = binding_name.removesuffix("_record") + "_sha256"
    assert getattr(transport_module, sha_name)(action) == expected_sha256


def test_stage2_and_stage3_exact_launch_and_terminal_contracts_fail_closed(
    transport_module: Any,
) -> None:
    assert transport_module._expected_stage2_arguments("rule90-stage2") == (
        "-NoLogo",
        "-NoProfile",
        "-NonInteractive",
        "-File",
        PROBE_PATH_WINDOWS,
        "-ActionId",
        "rule90-stage2",
    )
    cases: list[dict[str, object]] = []

    stage2_predecessor = _stage2_mapping()
    stage2_predecessor["accepted_stage1_action_id"] = "different-stage1"
    cases.append(stage2_predecessor)

    stage2_arguments = _stage2_mapping()
    stage2_arguments["arguments"] = ["-NoLogo"]
    cases.append(stage2_arguments)

    stage2_environment = _stage2_mapping()
    stage2_environment["environment_allowlist"] = [["TEMP", "C:\\Temp"]]
    cases.append(stage2_environment)

    stage2_job = _stage2_mapping()
    stage2_job["job_limit_flags"] = 0x2000
    cases.append(stage2_job)

    stage2_bool_limit = _stage2_mapping()
    stage2_bool_limit["job_active_process_limit"] = True
    cases.append(stage2_bool_limit)

    stage2_bool_flags = _stage2_mapping()
    stage2_bool_flags["job_limit_flags"] = True
    cases.append(stage2_bool_flags)

    stage2_inexact_flags = _stage2_mapping()
    stage2_inexact_flags["job_limit_flags"] = float(0x2408)
    cases.append(stage2_inexact_flags)

    stage3_arguments = _stage3_mapping()
    stage3_arguments["arguments"] = ["-NoLogo"]
    cases.append(stage3_arguments)

    stage3_environment = _stage3_mapping()
    stage3_environment["environment_allowlist"] = [["TEMP", "C:\\Temp"]]
    cases.append(stage3_environment)

    stage3_terminal = _stage3_mapping()
    stage3_terminal["expected_external_terminal"] = False
    cases.append(stage3_terminal)

    stage3_rule2 = _stage3_mapping()
    stage3_rule2["expected_rule2_satisfied"] = False
    cases.append(stage3_rule2)

    stage3_bool_limit = _stage3_mapping()
    stage3_bool_limit["job_active_process_limit"] = True
    cases.append(stage3_bool_limit)

    stage3_bool_flags = _stage3_mapping()
    stage3_bool_flags["job_limit_flags"] = True
    cases.append(stage3_bool_flags)

    stage3_inexact_flags = _stage3_mapping()
    stage3_inexact_flags["job_limit_flags"] = float(0x2408)
    cases.append(stage3_inexact_flags)

    for field in (
        "expected_external_terminal",
        "expected_external_success",
        "expected_rule2_satisfied",
    ):
        wrong_wire_boolean = _stage3_mapping()
        wrong_wire_boolean[field] = 1
        cases.append(wrong_wire_boolean)

    for mapping in cases:
        with pytest.raises(transport_module.TrustedHostProtocolError):
            transport_module.decode_action(_canonical_json(mapping))


def test_direct_action_and_request_instances_reject_bool_int_aliases(
    transport_module: Any,
) -> None:
    stage2 = transport_module.decode_action(_canonical_json(_stage2_mapping()))
    stage3 = transport_module.decode_action(_canonical_json(_stage3_mapping()))
    request = _fake_atomic_request(transport_module)

    invalid_instances = (
        lambda: replace(stage2, job_active_process_limit=True),
        lambda: replace(stage2, job_active_process_limit=1.0),
        lambda: replace(stage2, job_limit_flags=True),
        lambda: replace(stage2, job_limit_flags=float(0x2408)),
        lambda: replace(stage3, job_active_process_limit=True),
        lambda: replace(stage3, job_active_process_limit=1.0),
        lambda: replace(stage3, job_limit_flags=True),
        lambda: replace(stage3, job_limit_flags=float(0x2408)),
        lambda: replace(stage3, expected_external_terminal=1),
        lambda: replace(stage3, expected_external_success=1),
        lambda: replace(stage3, expected_rule2_satisfied=1),
        lambda: replace(request, job_active_process_limit=True),
        lambda: replace(request, job_active_process_limit=1.0),
        lambda: replace(request, job_limit_flags=True),
        lambda: replace(request, job_limit_flags=float(0x2408)),
        lambda: replace(request, expected_external_terminal=1),
        lambda: replace(request, expected_external_success=1),
        lambda: replace(request, expected_rule2_satisfied=1),
    )
    for construct in invalid_instances:
        with pytest.raises(transport_module.TrustedHostProtocolError):
            construct()


def test_stage_ordering_and_exact_plan_paths_are_hard_refusals(
    transport_module: Any,
) -> None:
    wrong_class = _stage1_mapping()
    wrong_class["action_class"] = "RUNTIME_CLOSURE_ATTESTATION"
    wrong_probe = _stage2_mapping()
    wrong_probe["probe_path"] = (
        PROJECT_ROOT_WINDOWS
        + r"\scripts\probe_phase3d_windows_powershell_closure.ps1"
    )
    completed_stage2 = _stage2_mapping()
    completed_stage2["closure_completeness"] = "COMPLETE"
    wrong_fixture = _stage3_mapping()
    wrong_fixture["fixture_root"] = PROJECT_ROOT_WINDOWS + r"\build\other"
    wrong_owner = _stage3_mapping()
    wrong_owner["final_pass_owner"] = "CONTROLLER"

    for mapping in (
        wrong_class,
        wrong_probe,
        completed_stage2,
        wrong_fixture,
        wrong_owner,
    ):
        with pytest.raises(transport_module.TrustedHostProtocolError):
            transport_module.decode_action(_canonical_json(mapping))


def test_action_id_grammar_is_identical_to_the_stricter_probe_contract(
    transport_module: Any,
) -> None:
    consecutive_hyphens = _stage2_mapping("a--b")
    with pytest.raises(transport_module.TrustedHostProtocolError):
        transport_module.decode_action(_canonical_json(consecutive_hyphens))

    probe_source = _read_source(PROBE_PATH)
    controller_source = _read_source(CONTROLLER_PATH)
    assert re.search(r"ValidateLength\(1,\s*48\)", probe_source)
    exact_grammar = r"\A[a-z0-9]+(?:-[a-z0-9]+)*\z"
    assert exact_grammar in probe_source
    assert exact_grammar in controller_source


def test_public_execute_action_stops_before_every_capability(
    transport_module: Any,
) -> None:
    action = transport_module.decode_action(_canonical_json(_stage1_mapping()))
    ledger, leaf_reader, job_launcher, publisher = _fake_capabilities()

    with pytest.raises(transport_module.TrustedHostProtocolError) as caught:
        transport_module.execute_action(
            action,
            leaf_reader=leaf_reader,
            job_launcher=job_launcher,
            publisher=publisher,
        )
    assert caught.value.code == "MEASURING_SUPERVISOR_RUNTIME_IDENTITY_UNSET"
    assert ledger == []


def test_every_native_or_stage3_entrypoint_has_the_same_unconditional_barrier(
    transport_module: Any,
) -> None:
    stage1 = transport_module.decode_action(_canonical_json(_stage1_mapping()))
    stage3 = transport_module.decode_action(_canonical_json(_stage3_mapping()))
    ledger, leaf_reader, _job_launcher, publisher = _fake_capabilities()

    calls = (
        lambda: transport_module.WindowsNativeTransport(),
        lambda: transport_module._WindowsBindings(),
        lambda: transport_module._stage1_candidate_flow(
            stage1,
            leaf_reader=leaf_reader,
            publisher=publisher,
            started_monotonic=time.monotonic(),
        ),
        lambda: transport_module._build_stage3_launch_request(
            stage3,
            accepted_closure_manifest_payload=b"TEST_DOUBLE_NOT_NATIVE_EVIDENCE\n",
            accepted_closure_acceptance_payload=(
                b"TEST_DOUBLE_NOT_NATIVE_EVIDENCE\n"
            ),
            started_monotonic=time.monotonic(),
        ),
        lambda: transport_module._stage3_external_pass_finalization(
            stage3,
            request=FakeOutput(object()),
            launch=FakeOutput(object()),
            accepted_closure_manifest_payload=b"TEST_DOUBLE_NOT_NATIVE_EVIDENCE\n",
            accepted_closure_acceptance_payload=(
                b"TEST_DOUBLE_NOT_NATIVE_EVIDENCE\n"
            ),
            publisher=publisher,
        ),
    )
    for call in calls:
        with pytest.raises(transport_module.TrustedHostProtocolError) as caught:
            call()
        assert caught.value.code == "MEASURING_SUPERVISOR_RUNTIME_IDENTITY_UNSET"
    assert ledger == []


def test_stage2_is_inert_refusal_and_never_selects_a_fake_capability(
    transport_module: Any,
) -> None:
    action = transport_module.decode_action(_canonical_json(_stage2_mapping()))
    ledger, leaf_reader, job_launcher, publisher = _fake_capabilities()

    outcome = transport_module._stage2_candidate_or_refusal(
        action,
        leaf_reader=leaf_reader,
        job_launcher=job_launcher,
        publisher=publisher,
    )

    assert ledger == []
    assert outcome.references == ()
    assert outcome.record["status"] == "REFUSED"
    assert outcome.record["closure_completeness"] == "UNPROVED"
    assert outcome.record["host_launch"] == "NOT_ATTEMPTED"
    assert outcome.record["probe_contact"] == "NOT_ATTEMPTED"
    assert outcome.record["network_contact"] == "NOT_ATTEMPTED"
    assert (
        outcome.record["reason_code"]
        == "RUNTIME_CLOSURE_COMPLETENESS_UNPROVED"
    )
    assert outcome.record["rule2_satisfied"] is False


@pytest.mark.parametrize(
    "mapping_factory", [_stage1_mapping, _stage2_mapping, _stage3_mapping]
)
def test_dormant_refusal_is_canonical_nonterminal_and_has_no_pass(
    transport_module: Any, mapping_factory: Any
) -> None:
    action = transport_module.decode_action(_canonical_json(mapping_factory()))
    payload = transport_module.dormant_refusal(action)
    assert payload.endswith(b"\n")
    assert payload == _canonical_json(json.loads(payload))
    record = json.loads(payload)
    assert record["status"] == "REFUSED"
    assert record["rule2_satisfied"] is False
    assert "PASS" not in payload.decode("ascii")


def test_stage1_source_retains_handle_and_detects_before_after_drift(
    transport_module: Any,
) -> None:
    source = inspect.getsource(transport_module._stage1_candidate_flow)
    barrier = source.index("_require_live_transport()")
    opened = source.index("open_exact_leaf")
    measured_before = source.index(".measure()", opened)
    measured_after = source.index(".measure()", measured_before + 1)
    drift_check = source.index("STAGE1_RETAINED_HANDLE_DRIFT", measured_after)
    close = source.index(".close()", drift_check)
    candidate = source.index("TRUST_ON_FIRST_USE_CANDIDATE", close)
    first_publish = source.index("publish_create_once", candidate)
    terminal = source.index("CANDIDATE_CAPTURE_COMPLETE_NONTERMINAL", drift_check)
    second_publish = source.index("publish_create_once", terminal)

    assert barrier < opened < measured_before < measured_after < drift_check < close
    assert close < candidate < first_publish < terminal < second_publish
    assert "NOT_AUTHENTICATED" in source
    assert "finally:" in source
    assert ".close()" in source
    assert "PASS_SYNTHETIC_NONSECURITY" not in source


def test_stage1_leaf_measurement_validation_is_exact_and_bounded(
    transport_module: Any,
) -> None:
    action = transport_module.decode_action(_canonical_json(_stage1_mapping()))
    identity = transport_module.FileIdentity(
        final_path=HOST_PATH_WINDOWS,
        volume_serial=1,
        file_index=2,
        byte_count=3,
        link_count=1,
        attributes=32,
        file_type=1,
    )
    pe = transport_module.PeMetadata(
        architecture="AMD64",
        coff_machine=0x8664,
        coff_timestamp=1,
        optional_header_magic=0x20B,
        image_version="10.0",
        subsystem_version="6.1",
        subsystem=3,
        embedded_signature_disposition="EMBEDDED_SIGNATURE_TABLE_ABSENT",
        embedded_signature_bytes=0,
    )
    valid = transport_module.LeafMeasurement(
        identity=identity,
        sha256=SHA_A,
        pe=pe,
    )
    assert transport_module._validated_leaf_measurement(
        valid,
        action=action,
    ) is valid

    invalid_values = (
        transport_module.FileMeasurement(identity=identity, sha256=SHA_A),
        replace(
            valid,
            identity=replace(
                identity,
                final_path=HOST_PATH_WINDOWS.replace("\\", "/"),
            ),
        ),
        replace(valid, identity=replace(identity, byte_count=True)),
        replace(valid, identity=replace(identity, byte_count=67_108_865)),
        replace(valid, identity=replace(identity, attributes=0x10)),
        replace(valid, identity=replace(identity, attributes=0x400)),
        replace(valid, identity=replace(identity, file_type=2)),
        replace(valid, sha256=SHA_A.lower()),
        replace(valid, pe=replace(pe, architecture="I386")),
        replace(valid, pe=replace(pe, coff_machine=0x014C)),
        replace(valid, pe=replace(pe, image_version="10")),
        replace(
            valid,
            pe=replace(
                pe,
                embedded_signature_disposition=(
                    "EMBEDDED_SIGNATURE_TABLE_PRESENT_NOT_AUTHENTICATED"
                ),
                embedded_signature_bytes=7,
            ),
        ),
        replace(
            valid,
            identity=replace(identity, byte_count=10),
            pe=replace(
                pe,
                embedded_signature_disposition=(
                    "EMBEDDED_SIGNATURE_TABLE_PRESENT_NOT_AUTHENTICATED"
                ),
                embedded_signature_bytes=11,
            ),
        ),
    )
    for invalid in invalid_values:
        with pytest.raises(transport_module.TrustedHostProtocolError):
            transport_module._validated_leaf_measurement(invalid, action=action)


def test_candidate_publisher_freezes_irrevocable_terminal_commit_protocol(
    transport_module: Any,
) -> None:
    source = inspect.getsource(transport_module.CandidatePublisher)
    assert "def publish_create_once" in source
    assert "def commit_terminal_once" in source
    assert "last\n        fixed-deadline check immediately before commit" in source
    assert "successful create as the final\n        success linearization" in source
    assert "must not raise after a successful commit" in source


EXPECTED_CONTROLLER_RESULT_KEYS = {
    "accepted_data_access",
    "action_id",
    "assurance_profile",
    "atomic_filesystem_capacity_enforcement",
    "case_count",
    "clean_environment_proof",
    "filesystem_access_evidence",
    "filesystem_containment",
    "hermeticity",
    "identity_assurance",
    "mode",
    "native_egress",
    "network_contact",
    "network_egress_protection",
    "official_action_admitted",
    "official_modes_hard_refused",
    "outside_root_filesystem_effects",
    "process_tree_containment",
    "provider",
    "registry_byte_count",
    "registry_case_count",
    "registry_sha256",
    "rule2_satisfied",
    "rule83_target_contact",
    "same_account_concurrent_mutation_assumption",
    "same_account_concurrent_mutation_protection",
    "schema_version",
    "source_authentication",
    "status",
    "success",
    "supervisor_terminal_required",
    "terminal",
    "terminal_stage",
    "tier1_authority",
}


def test_controller_stdout_contract_has_exact_cross_language_key_parity() -> None:
    transport_source = _read_source(TRANSPORT_PATH)
    controller_source = _read_source(CONTROLLER_PATH)
    actual = _assigned_string_set(transport_source, "CONTROLLER_RESULT_KEYS")
    assert actual == EXPECTED_CONTROLLER_RESULT_KEYS

    for key in EXPECTED_CONTROLLER_RESULT_KEYS:
        assert key in controller_source
    assert '"CONTROLLER_PROVISIONAL_MATRIX_COMPLETION"' in controller_source
    assert '"terminal_stage"' in transport_source
    assert '"official_action_admitted"' in transport_source
    assert '"supervisor_terminal_required"' in transport_source


def test_controller_stdout_is_sorted_before_python_canonical_validation() -> None:
    controller_source = _read_source(CONTROLLER_PATH)
    canonicalizer = _powershell_function(
        controller_source, "ConvertTo-CanonicalJsonBytes"
    )
    key_capture = canonicalizer.index("$Record.Keys")
    ordinal_sort = canonicalizer.index(
        "[System.Array]::Sort($keys, [System.StringComparer]::Ordinal)"
    )
    iteration = canonicalizer.index("foreach ($key in $keys)")

    assert key_capture < ordinal_sort < iteration
    assert "foreach ($entry in $Record.GetEnumerator())" not in canonicalizer
    assert '.ToString("x4",' in canonicalizer
    assert '.ToString("X4",' not in controller_source


def test_probe_canonical_json_sorts_keys_with_ordinal_comparer() -> None:
    probe_source = _read_source(PROBE_PATH)
    canonicalizer = _powershell_function(
        probe_source,
        "ConvertTo-CanonicalJsonBytes",
    )
    key_capture = canonicalizer.index("$Record.Keys")
    ordinal_sort = canonicalizer.index(
        "[System.Array]::Sort($keys, [System.StringComparer]::Ordinal)"
    )
    iteration = canonicalizer.index("foreach ($key in $keys)")

    assert key_capture < ordinal_sort < iteration
    assert "foreach ($entry in $Record.GetEnumerator())" not in canonicalizer
    assert '.ToString("x4",' in canonicalizer
    assert '.ToString("X4",' not in probe_source


def test_controller_is_provisional_only_and_official_modes_hard_refuse() -> None:
    source = _read_source(CONTROLLER_PATH)
    assert '$PSModuleAutoLoadingPreference = "None"' in source
    assert "SYNTHETIC_MATRIX_COMPLETE_NONTERMINAL" in source
    assert "CONTROLLER_PROVISIONAL_MATRIX_COMPLETION" in source
    assert re.search(r"terminal\s*=\s*\$false", source)
    assert re.search(r"success\s*=\s*\$false", source)
    assert re.search(r"rule2_satisfied\s*=\s*\$false", source)
    assert "PASS_SYNTHETIC_NONSECURITY" not in source

    assert "AUTHORIZED_OFFICIAL_METADATA_CAPTURE" in source
    assert "AUTHORIZED_OFFICIAL_PACKAGE_TRANSFER" in source
    assert "OFFICIAL_MODE_HARD_REFUSED_STATIC_CONTROLLER" in source
    assert re.search(r"(?m)^\s*exit\s+4\s*$", source)


def test_stage3_exact_command_empty_environment_and_external_pass_ownership(
    transport_module: Any,
) -> None:
    full_source = _read_source(TRANSPORT_PATH)
    argument_source = inspect.getsource(transport_module._expected_stage3_arguments)
    binding_source = inspect.getsource(transport_module._invocation_binding_record)
    build_source = inspect.getsource(transport_module._build_stage3_launch_request)
    final_source = inspect.getsource(
        transport_module._stage3_external_pass_finalization
    )
    launcher_source = inspect.getsource(
        transport_module.WindowsNativeTransport.launch_atomic_job
    )
    request_source = inspect.getsource(transport_module.AtomicLaunchRequest)
    for token in (
        '"-NoLogo"',
        '"-NoProfile"',
        '"-NonInteractive"',
        '"-File"',
        '"-Mode"',
        '"SYNTHETIC_BOOTSTRAP_REHEARSAL"',
        '"-ActionId"',
    ):
        assert token in full_source
    assert transport_module._expected_stage3_arguments("rule90-stage3") == (
        "-NoLogo",
        "-NoProfile",
        "-NonInteractive",
        "-File",
        CONTROLLER_PATH_WINDOWS,
        "-Mode",
        "SYNTHETIC_BOOTSTRAP_REHEARSAL",
        "-ActionId",
        "rule90-stage3",
    )
    assert '"-ExecutionPolicy"' not in argument_source
    assert '"Bypass"' not in argument_source
    assert "environment=action.environment_allowlist" in re.sub(
        r"\s+", "", build_source
    )
    assert "accepted_closure_acceptance_payload" in build_source
    assert "accepted_closure_acceptance_sha256" in build_source
    assert "accepted_closure_manifest_sha256" in build_source
    assert "accepted_evidence_index_sha256" in build_source
    assert "accepted_evidence_index_entry_count" in build_source
    assert "controller_sha256" in build_source
    assert "application_sha256" in build_source
    assert "activation_measurements=closure_contract.activation_measurements" in (
        re.sub(r"\s+", "", build_source)
    )
    assert (
        "expected_activation_binding_sha256=("
        "closure_contract.activation_binding_sha256)"
        in re.sub(r"\s+", "", build_source)
    )
    assert '"expected_activation_binding_sha256"' in binding_source
    assert "request.expected_activation_binding_sha256" in launcher_source
    assert "ATOMIC_LAUNCH_ACTIVATION_BINDING_INVALID" in launcher_source
    for field in (
        "stage3_action_binding_sha256",
        "expected_closure_inventory_payload",
        "expected_activation_inventory_payload",
        "fixture_root",
        "evidence_root",
        "expected_controller_status",
        "accepted_evidence_index_sha256",
        "accepted_evidence_index_entry_count",
        "deadline_milliseconds",
        "started_monotonic",
        "job_active_process_limit",
        "job_limit_flags",
        "atomic_job_assignment_protocol",
        "inherited_handle_policy",
        "application_name_protocol",
        "environment_policy",
        "deadline_protocol",
        "capture_protocol",
        "breakaway_policy",
        "parent_loss_policy",
        "expected_final_process_tree_status",
        "terminal_commit_protocol",
        "expected_external_terminal_schema",
        "expected_external_terminal_status",
        "expected_external_terminal",
        "expected_external_success",
        "expected_rule2_satisfied",
        "temporary_root",
    ):
        assert field in request_source
        assert f"{field}=" in re.sub(r"\s+", "", build_source)
    for key in (
        "accepted_closure_acceptance_sha256",
        "accepted_closure_manifest_sha256",
        "accepted_evidence_index_entry_count",
        "accepted_evidence_index_sha256",
        "action_id",
        "application_name_protocol",
        "application_path",
        "application_sha256",
        "arguments",
        "atomic_job_assignment_protocol",
        "breakaway_policy",
        "capture_protocol",
        "controller_path",
        "controller_sha256",
        "deadline_milliseconds",
        "deadline_monotonic_hex",
        "evidence_root",
        "environment",
        "environment_policy",
        "expected_activation_binding_sha256",
        "expected_closure_inventory_sha256",
        "expected_controller_status",
        "expected_external_success",
        "expected_external_terminal",
        "expected_external_terminal_schema",
        "expected_external_terminal_status",
        "expected_final_process_tree_status",
        "expected_rule2_satisfied",
        "fixture_root",
        "inherited_handle_policy",
        "job_active_process_limit",
        "job_limit_flags",
        "maximum_capture_bytes",
        "parent_loss_policy",
        "stage3_action_binding_sha256",
        "started_monotonic_hex",
        "temporary_root",
        "terminal_commit_protocol",
        "working_directory",
    ):
        assert f'"{key}"' in binding_source
    for token in (
        "_validated_inventory_payload",
        "ATOMIC_LAUNCH_FIXTURE_ROOT_NOT_EXACT",
        "ATOMIC_LAUNCH_EVIDENCE_ROOT_NOT_EXACT",
        "ATOMIC_LAUNCH_POLICY_INVALID",
        "request.started_monotonic",
        "request.deadline_milliseconds",
    ):
        assert token in launcher_source

    assert (
        'EXTERNAL_SUCCESS_STATUS: Final = "PASS_SYNTHETIC_NONSECURITY"'
        in full_source
    )
    assert "EXTERNAL_SUCCESS_STATUS" in final_source
    assert "PYTHON_IN_PROCESS_SUPERVISOR_ONLY" in final_source
    assert "_validate_controller_nonterminal" in final_source
    assert "accepted_closure_acceptance_payload" in final_source
    assert "activation_closure_measurements" in final_source
    assert "observed_activation_inventory_payload" in final_source
    assert "expected_closure.activation_binding_sha256" in final_source
    assert "_invocation_binding_sha256(request)" in final_source
    assert "request.deadline_monotonic" in final_source
    assert "deadline_monotonic=request.deadline_monotonic" in re.sub(
        r"\s+", "", final_source
    )
    assert "activation_snapshot_independently_proved" in final_source
    assert "unexpected_closure_entries" in final_source
    assert "proves_exact_single_process_exit" in final_source
    assert "stage3_action_binding_sha256" in final_source
    assert "accepted_closure_inventory_sha256" in final_source
    assert "accepted_evidence_index_sha256" in final_source
    assert "accepted_evidence_index_entry_count" in final_source
    assert "accepted_activation_inventory_sha256" in final_source
    assert "request.expected_closure_inventory_payload" in final_source
    assert "request.expected_activation_inventory_payload" in final_source
    assert "launch.observed_activation_inventory_payload" in final_source
    assert "deadline_evidence" in final_source
    assert "capture_evidence" in final_source
    assert "execution_contract" in final_source
    assert '"success": True' in final_source
    assert '"terminal": True' in final_source
    assert "commit_terminal_once" in final_source


def test_stage3_terminal_durably_records_full_controller_and_closure_proof(
    transport_module: Any,
) -> None:
    source = inspect.getsource(
        transport_module._stage3_external_pass_finalization
    )
    for token in (
        '"controller_record": controller',
        '"closure_reconciliation"',
        '"accepted_file_count"',
        '"observed_before_file_count"',
        '"observed_after_file_count"',
        '"before_matches_accepted"',
        '"after_matches_accepted"',
        '"before_after_match"',
        '"EXACT_ACCEPTED_SET_BEFORE_AND_AFTER"',
        '"accepted_evidence_index_sha256"',
        '"accepted_evidence_index_entry_count"',
        '"prepublication_elapsed_milliseconds"',
        '"terminal_commit_is_final_linearization": True',
        '"post_commit_invalidating_checks": False',
        '"terminal_commit_protocol"',
    ):
        assert token in source


def test_stage3_terminal_commit_is_the_last_success_linearization(
    transport_module: Any,
) -> None:
    source = inspect.getsource(
        transport_module._stage3_external_pass_finalization
    )
    commit = source.index("publisher.commit_terminal_once(")
    tail = source[commit:]

    assert source.count("publisher.commit_terminal_once(") == 1
    assert "publisher.publish_create_once(" not in source
    assert "_require_deadline_open(" not in tail
    assert "_validate_evidence_reference(" not in tail
    assert "_fail(" not in tail
    assert tail.count("return ActionOutcome(") == 1
    assert commit < source.index("return ActionOutcome(", commit)


def test_stage3_working_directory_does_not_precreate_controller_fixture(
    transport_module: Any,
) -> None:
    source = inspect.getsource(transport_module._build_stage3_launch_request)
    compact = re.sub(r"\s+", "", source)
    assert "working_directory=str(action.working_directory)" in compact
    assert "working_directory=str(action.fixture_root)" not in compact

    action = transport_module.decode_action(_canonical_json(_stage3_mapping()))
    assert str(action.working_directory) == PROJECT_ROOT_WINDOWS + r"\build"
    assert action.working_directory != action.fixture_root

    controller_source = _read_source(CONTROLLER_PATH)
    synthetic = _powershell_function(
        controller_source,
        "Invoke-EmbeddedSyntheticMatrix",
    )
    assert "phase3d-bootstrap-synthetic-rehearsal-" in synthetic
    assert "New-DirectDirectory" in synthetic


def test_accepted_manifest_can_represent_and_enforce_the_rule9_closure(
    transport_module: Any,
) -> None:
    source = _read_source(TRANSPORT_PATH)
    accepted_source = inspect.getsource(
        transport_module._accepted_closure_measurements
    )
    measurement_source = inspect.getsource(
        transport_module._manifest_file_measurement
    )
    role_path_source = inspect.getsource(
        transport_module._validate_closure_role_path
    )

    for field in (
        "canonical_root",
        "roles",
        "membership_kind",
        "architecture",
        "coff_machine",
        "coff_timestamp",
        "optional_header_magic",
        "image_version",
        "subsystem_version",
        "subsystem",
        "embedded_signature_disposition",
        "embedded_signature_bytes",
        "assembly_identity",
        "mvid",
        "file_version",
        "product_version",
        "offline_authenticode_disposition",
        "offline_authenticode_evidence_byte_count",
        "offline_authenticode_evidence_sha256",
        "security_provider_disposition",
        "security_provider_evidence_byte_count",
        "security_provider_evidence_sha256",
        "provider_kind",
        "managed_assembly",
        "pe",
        "bounds",
        "canonical_roots",
        "entry_count",
        "evidence_index",
        "evidence_index_entry_count",
        "evidence_index_sha256",
        "aggregate_byte_count",
        "activation_managed_count",
        "activation_native_count",
        "startup_resource_count",
        "security_provider_count",
        "role_counts",
        "closure_policy",
        "stage2_authenticode_policy",
        "stage2_authenticode_verifier_sha256",
        "stage2_authenticode_verifier_byte_count",
        "stage2_membership_evidence_byte_count",
        "stage2_membership_evidence_sha256",
        "stage2_membership_proof",
        "stage1_action_id",
        "stage1_acceptance_sha256",
        "stage1_acceptance_byte_count",
        "stage1_action_binding_sha256",
        "stage1_action_binding_byte_count",
        "stage1_candidate_byte_count",
        "stage2_action_sha256",
        "stage2_action_byte_count",
        "stage2_action_binding_sha256",
        "stage2_action_binding_byte_count",
        "stage2_invocation_binding_byte_count",
        "stage2_measuring_supervisor_runtime_identity_byte_count",
        "stage2_probe_byte_count",
        "stage2_process_tree_proof_byte_count",
        "stage2_security_provider_inventory_byte_count",
        "stage2_supervisor_source_byte_count",
    ):
        assert f'"{field}"' in source

    for file_class in (
        "AMSI_MODULE",
        "CLR_RUNTIME",
        "DOTNET_CONFIGURATION",
        "FILE_BACKED_MANAGED_ASSEMBLY",
        "GAC_ASSEMBLY",
        "HOST_EXECUTABLE",
        "LOADED_NATIVE_MODULE",
        "POWERSHELL_CONFIGURATION",
        "POWERSHELL_ENGINE_ASSEMBLY",
        "POWERSHELL_FORMAT_RESOURCE",
        "POWERSHELL_LOCALIZATION_RESOURCE",
        "POWERSHELL_TYPE_RESOURCE",
        "SATELLITE_RESOURCE",
        "SECURITY_PROVIDER_MODULE",
        "WINDOWS_LOADER",
    ):
        assert f'"{file_class}"' in source

    assert "mrie.phase3d_trusted_host_closure_manifest.v3" in source
    assert "mrie.phase3d_trusted_host_closure_acceptance.v2" in source
    assert "mrie.phase3d_trusted_host_evidence_index.v1" in source
    assert "mrie.phase3d_activation_binding.v1" in source
    assert "WINDOWS_TRUSTED_HOST_CLOSURE_V1" in source
    assert "ACCEPTED_EXACT_BYTES" in accepted_source
    assert "APPROVE_ZERO_P1_ZERO_P2_ZERO_P3" in accepted_source
    assert "USER_ACCEPTED_EXACT_CLOSURE_MANIFEST_BYTES" in accepted_source
    assert (
        "OFFLINE_DISPOSITION_ONLY__NO_TRUST_CHAIN_OR_CATALOG_OPEN"
        in accepted_source
    )
    assert "OFFLINE_CATALOG_SIGNATURE_NOT_INSPECTED_OUTSIDE_AUTHORITY" in source
    assert "EXACT_USER_ACCEPTED_COMPONENT__NOT_AUTHENTICATED" in source
    assert 'value["network_egress_protection"] is not False' in accepted_source
    assert "accepted_closure_acceptance_sha256" in source
    assert "activation_binding_sha256" in accepted_source
    assert "aggregate_byte_count" in accepted_source
    assert "maximum=0xFFFFFFFF" in measurement_source
    assert 'role == "GAC_ASSEMBLY"' in role_path_source
    assert '"WINDOWS_DOTNET"' in role_path_source
    assert "offline_authenticode_evidence_sha256" in measurement_source
    assert "is not None" in measurement_source
    assert "mandatory_minimums" in accepted_source
    assert "derived_role_counts" in accepted_source
    assert "activation_native_count" in accepted_source
    assert "activation_managed_count" in accepted_source
    assert "startup_resource_count" in accepted_source
    assert "security_provider_count" in accepted_source
    numeric_source = source.replace("_", "")
    assert "1073741824" in numeric_source
    assert "268435456" in numeric_source
    assert re.search(r"\b464\b", numeric_source)
    assert re.search(r"\b512\b", numeric_source)
    for root in (
        r"C:\Windows\System32",
        r"C:\Windows\WinSxS",
        r"C:\Windows\Microsoft.NET",
        r"C:\Windows\assembly",
    ):
        assert root.casefold() in source.casefold()


def test_test_double_closure_requires_exact_candidate_and_acceptance_binding(
    transport_module: Any,
) -> None:
    wrapped = _fake_accepted_closure_bundle()
    assert wrapped.evidence_class == TEST_DOUBLE
    assert wrapped.native_evidence == NOT_NATIVE_EVIDENCE
    action_mapping, manifest_payload, acceptance_payload = wrapped.payload
    action = transport_module.decode_action(_canonical_json(action_mapping))

    closure = transport_module._accepted_closure_measurements(
        manifest_payload,
        acceptance_payload,
        action=action,
    )

    assert len(closure.all_measurements) == 9
    assert len(closure.activation_measurements) == 5
    host_measurement = next(
        measurement
        for measurement in closure.all_measurements
        if measurement.identity.final_path == HOST_PATH_WINDOWS
    )
    assert host_measurement in closure.activation_measurements
    assert host_measurement.identity.link_count == 2
    assert host_measurement.sha256 == SHA_B

    decoded_manifest = json.loads(manifest_payload)
    evidence_index = decoded_manifest["evidence_index"]
    evidence_entries = evidence_index["entries"]
    assert evidence_index["schema_version"] == (
        "mrie.phase3d_trusted_host_evidence_index.v1"
    )
    assert len(evidence_entries) == decoded_manifest["evidence_index_entry_count"]
    assert 1 <= len(evidence_entries) <= (464 * 3) + 12
    assert all(
        set(entry) == {"byte_count", "path", "record_type", "sha256"}
        and type(entry["byte_count"]) is int
        and 1 <= entry["byte_count"] <= 1_048_576
        and isinstance(entry["path"], str)
        and entry["path"].startswith(PROJECT_ROOT_WINDOWS + "\\")
        and re.fullmatch(r"[0-9A-F]{64}", entry["sha256"]) is not None
        for entry in evidence_entries
    )
    ordering = [
        (
            entry["record_type"],
            entry["path"],
            entry["sha256"],
            entry["byte_count"],
        )
        for entry in evidence_entries
    ]
    assert ordering == sorted(ordering)
    assert len(
        {(entry["record_type"], entry["sha256"]) for entry in evidence_entries}
    ) == len(evidence_entries)
    assert len({entry["path"] for entry in evidence_entries}) == len(
        evidence_entries
    )
    activation_entries = [
        item
        for item in decoded_manifest["measurements"]
        if item["membership_kind"]
        in {"ACTIVATION_MANAGED_ASSEMBLY", "ACTIVATION_NATIVE_MODULE"}
    ]
    expected_activation_binding = hashlib.sha256(
        _canonical_json(
            {
                "entries": activation_entries,
                "schema_version": "mrie.phase3d_activation_binding.v1",
            }
        )
    ).hexdigest().upper()
    assert closure.activation_binding_sha256 == expected_activation_binding
    assert closure.evidence_index_sha256 == decoded_manifest["evidence_index_sha256"]
    assert (
        closure.evidence_index_entry_count
        == decoded_manifest["evidence_index_entry_count"]
    )

    tampered_manifest = manifest_payload.replace(
        b'"status":"COMPLETE_CANDIDATE"',
        b'"status":"REFUSAL"',
        1,
    )
    with pytest.raises(transport_module.TrustedHostProtocolError) as caught:
        transport_module._accepted_closure_measurements(
            tampered_manifest,
            acceptance_payload,
            action=action,
        )
    assert caught.value.code == "CLOSURE_MANIFEST_ACCEPTED_IDENTITY_MISMATCH"


@pytest.mark.parametrize(
    "mutation",
    [
        "missing",
        "orphan",
        "wrong_type",
        "wrong_path",
        "wrong_hash",
        "wrong_byte_count",
    ],
)
def test_test_double_closure_refuses_incomplete_or_inexact_evidence_index(
    transport_module: Any,
    mutation: str,
) -> None:
    wrapped = _fake_accepted_closure_bundle(
        evidence_index_mutation=mutation,
    )
    action_mapping, manifest_payload, acceptance_payload = wrapped.payload
    action = transport_module.decode_action(_canonical_json(action_mapping))

    with pytest.raises(transport_module.TrustedHostProtocolError):
        transport_module._accepted_closure_measurements(
            manifest_payload,
            acceptance_payload,
            action=action,
        )


def test_reused_derived_evidence_identity_requires_consistent_byte_count(
    transport_module: Any,
) -> None:
    shared_sha256 = _fake_sha("membership:1")
    consistent = _fake_accepted_closure_bundle(
        measurement_overrides={
            "stage2_membership_evidence_sha256": shared_sha256,
            "stage2_membership_evidence_byte_count": 101,
        }
    )
    action_mapping, manifest_payload, acceptance_payload = consistent.payload
    action = transport_module.decode_action(_canonical_json(action_mapping))
    closure = transport_module._accepted_closure_measurements(
        manifest_payload,
        acceptance_payload,
        action=action,
    )
    assert closure.evidence_index_entry_count >= 1

    conflicting = _fake_accepted_closure_bundle(
        measurement_overrides={
            "stage2_membership_evidence_sha256": shared_sha256,
            "stage2_membership_evidence_byte_count": 999,
        }
    )
    action_mapping, manifest_payload, acceptance_payload = conflicting.payload
    action = transport_module.decode_action(_canonical_json(action_mapping))
    with pytest.raises(transport_module.TrustedHostProtocolError) as caught:
        transport_module._accepted_closure_measurements(
            manifest_payload,
            acceptance_payload,
            action=action,
        )
    assert caught.value.code == "EVIDENCE_INDEX_DERIVED_BYTE_COUNT_CONFLICT"


def test_startup_resource_cannot_hide_satellite_or_other_activation_role(
    transport_module: Any,
) -> None:
    satellite = _fake_closure_entry(
        path=r"C:\Windows\System32\en-US\example.resources.dll",
        canonical_root="WINDOWS_SYSTEM32",
        roles=["SATELLITE_RESOURCE"],
        membership_kind="STARTUP_RESOURCE",
        file_index=99,
        sha256=_fake_sha("satellite"),
    )

    with pytest.raises(transport_module.TrustedHostProtocolError) as caught:
        transport_module._manifest_file_measurement(satellite)
    assert caught.value.code == "CLOSURE_MANIFEST_MEMBERSHIP_ROLE_MISMATCH"


@pytest.mark.parametrize(
    ("roles", "membership_kind"),
    [
        (["LOADED_NATIVE_MODULE"], "ACTIVATION_NATIVE_MODULE"),
        (
            ["FILE_BACKED_MANAGED_ASSEMBLY", "LOADED_NATIVE_MODULE"],
            "ACTIVATION_MANAGED_ASSEMBLY",
        ),
    ],
)
def test_i386_measurement_cannot_hide_a_native_closure_role(
    transport_module: Any,
    roles: list[str],
    membership_kind: str,
) -> None:
    entry = _fake_closure_entry(
        path=r"C:\Windows\System32\example.dll",
        canonical_root="WINDOWS_SYSTEM32",
        roles=roles,
        membership_kind=membership_kind,
        file_index=100,
        sha256=_fake_sha("i386-native-role"),
    )
    pe = dict(entry["pe"])
    pe.update(
        {
            "architecture": "I386",
            "coff_machine": 0x014C,
            "optional_header_magic": 0x10B,
        }
    )
    entry["pe"] = pe

    with pytest.raises(transport_module.TrustedHostProtocolError) as caught:
        transport_module._manifest_file_measurement(entry)
    assert caught.value.code == "CLOSURE_MANIFEST_NATIVE_ARCHITECTURE_INVALID"


def test_manifest_pe_signature_table_cannot_exceed_measured_file_size(
    transport_module: Any,
) -> None:
    entry = _fake_closure_entry(
        path=r"C:\Windows\System32\example.dll",
        canonical_root="WINDOWS_SYSTEM32",
        roles=["LOADED_NATIVE_MODULE"],
        membership_kind="ACTIVATION_NATIVE_MODULE",
        file_index=100,
        sha256=_fake_sha("signature-size"),
    )
    pe = dict(entry["pe"])
    pe["embedded_signature_disposition"] = (
        "EMBEDDED_SIGNATURE_TABLE_PRESENT_NOT_AUTHENTICATED"
    )
    pe["embedded_signature_bytes"] = 8
    entry["pe"] = pe
    entry["offline_authenticode_disposition"] = (
        "OFFLINE_EMBEDDED_SIGNATURE_PRESENT_NOT_AUTHENTICATED"
    )

    with pytest.raises(transport_module.TrustedHostProtocolError) as caught:
        transport_module._manifest_file_measurement(entry)
    assert caught.value.code == "CLOSURE_MANIFEST_FILE_TYPE_INVALID"


@pytest.mark.parametrize(
    "path",
    [
        r"c:\Windows\System32\example.dll",
        r"C:\windows\System32\example.dll",
        r"C:\Windows\system32\example.dll",
    ],
)
def test_manifest_refuses_case_aliases_of_frozen_os_roots(
    transport_module: Any,
    path: str,
) -> None:
    entry = _fake_closure_entry(
        path=path,
        canonical_root="WINDOWS_SYSTEM32",
        roles=["LOADED_NATIVE_MODULE"],
        membership_kind="ACTIVATION_NATIVE_MODULE",
        file_index=101,
        sha256=_fake_sha("root-case-alias"),
    )
    with pytest.raises(transport_module.TrustedHostProtocolError):
        transport_module._manifest_file_measurement(entry)


@pytest.mark.parametrize(
    "acceptance_overrides",
    [
        {"independent_review_disposition": "REJECT"},
        {"user_acceptance_disposition": "NOT_ACCEPTED"},
    ],
)
def test_test_double_closure_refuses_missing_external_acceptance(
    transport_module: Any,
    acceptance_overrides: dict[str, object],
) -> None:
    wrapped = _fake_accepted_closure_bundle(
        acceptance_overrides=acceptance_overrides
    )
    action_mapping, manifest_payload, acceptance_payload = wrapped.payload
    action = transport_module.decode_action(_canonical_json(action_mapping))

    with pytest.raises(transport_module.TrustedHostProtocolError) as caught:
        transport_module._accepted_closure_measurements(
            manifest_payload,
            acceptance_payload,
            action=action,
        )
    assert caught.value.code == "CLOSURE_ACCEPTANCE_RECORD_INVALID"


@pytest.mark.parametrize("invalid_count", [True, 1.0])
def test_test_double_closure_refuses_non_exact_integer_counts(
    transport_module: Any,
    invalid_count: object,
) -> None:
    wrapped = _fake_accepted_closure_bundle(
        manifest_overrides={"entry_count": invalid_count}
    )
    action_mapping, manifest_payload, acceptance_payload = wrapped.payload
    action = transport_module.decode_action(_canonical_json(action_mapping))

    with pytest.raises(transport_module.TrustedHostProtocolError):
        transport_module._accepted_closure_measurements(
            manifest_payload,
            acceptance_payload,
            action=action,
        )


def test_test_double_closure_refuses_arbitrary_c_drive_leaf(
    transport_module: Any,
) -> None:
    wrapped = _fake_accepted_closure_bundle(
        measurement_overrides={
            "final_path": r"C:\Users\Public\powershell.exe",
        }
    )
    action_mapping, manifest_payload, acceptance_payload = wrapped.payload
    action = transport_module.decode_action(_canonical_json(action_mapping))

    with pytest.raises(transport_module.TrustedHostProtocolError) as caught:
        transport_module._accepted_closure_measurements(
            manifest_payload,
            acceptance_payload,
            action=action,
        )
    assert caught.value.code == "CLOSURE_MANIFEST_PATH_OUTSIDE_FROZEN_ROOTS"


def _proved_atomic_result_test_double(transport_module: Any) -> FakeOutput:
    identity = transport_module.FileIdentity(
        final_path=HOST_PATH_WINDOWS,
        volume_serial=1,
        file_index=2,
        byte_count=3,
        link_count=1,
        attributes=32,
        file_type=1,
    )
    measurement = transport_module.FileMeasurement(identity=identity, sha256=SHA_A)
    return FakeOutput(
        payload=transport_module.AtomicLaunchResult(
            invocation_binding_sha256=SHA_B,
            closure_measurements_before=(measurement,),
            activation_closure_measurements=(measurement,),
            closure_measurements_after=(measurement,),
            activation_snapshot_status="EXACT_ACCEPTED_SET",
            activation_snapshot_independently_proved=True,
            observed_activation_inventory_payload=(
                b"TEST_DOUBLE_NOT_NATIVE_EVIDENCE\n"
            ),
            unexpected_closure_entries=0,
            application_measurement_before=measurement,
            application_measurement_after=measurement,
            controller_measurement_before=measurement,
            controller_measurement_after=measurement,
            exit_code=0,
            stdout=b'{}\n',
            stderr=b"",
            capture_status="COMPLETE",
            termination_reason=None,
            job_created=True,
            atomic_assignment_configured=True,
            job_membership_confirmed=True,
            job_limits_confirmed=True,
            inherited_handle_policy_confirmed=True,
            application_identity_confirmed=True,
            controller_identity_confirmed=True,
            project_directory_chain_non_reparse_confirmed=True,
            active_processes_after=0,
            total_processes=1,
            process_tree_status="EMPTY",
            final_empty_confirmed=True,
            native_release_complete=True,
        )
    )


def test_atomic_result_requires_complete_single_process_final_empty_proof(
    transport_module: Any,
) -> None:
    wrapped = _proved_atomic_result_test_double(transport_module)
    assert wrapped.evidence_class == TEST_DOUBLE
    assert wrapped.native_evidence == NOT_NATIVE_EVIDENCE
    proved = wrapped.payload
    assert proved.proves_exact_single_process_exit() is True

    for field in (
        "job_created",
        "atomic_assignment_configured",
        "job_membership_confirmed",
        "job_limits_confirmed",
        "inherited_handle_policy_confirmed",
        "application_identity_confirmed",
        "controller_identity_confirmed",
        "project_directory_chain_non_reparse_confirmed",
        "final_empty_confirmed",
        "native_release_complete",
    ):
        assert (
            replace(proved, **{field: False}).proves_exact_single_process_exit()
            is False
        )

    assert (
        replace(proved, active_processes_after=1).proves_exact_single_process_exit()
        is False
    )
    assert (
        replace(proved, total_processes=2).proves_exact_single_process_exit()
        is False
    )
    assert (
        replace(proved, activation_closure_measurements=())
        .proves_exact_single_process_exit()
        is False
    )
    assert (
        replace(proved, activation_snapshot_status="UNPROVED")
        .proves_exact_single_process_exit()
        is False
    )
    assert (
        replace(proved, activation_snapshot_independently_proved=False)
        .proves_exact_single_process_exit()
        is False
    )
    assert (
        replace(proved, observed_activation_inventory_payload=b"")
        .proves_exact_single_process_exit()
        is False
    )
    assert (
        replace(proved, unexpected_closure_entries=1)
        .proves_exact_single_process_exit()
        is False
    )
    assert (
        replace(
            proved,
            process_tree_status="UNKNOWN",
        ).proves_exact_single_process_exit()
        is False
    )
    assert (
        replace(proved, capture_status="TRUNCATED").proves_exact_single_process_exit()
        is False
    )
    assert (
        replace(
            proved,
            termination_reason="DEADLINE",
        ).proves_exact_single_process_exit()
        is False
    )
    assert replace(proved, exit_code=1).proves_exact_single_process_exit() is False


def test_native_source_is_atomic_bounded_and_activation_fail_closed(
    transport_module: Any,
) -> None:
    source = inspect.getsource(transport_module.WindowsNativeTransport._launch_native)
    full_source = _read_source(TRANSPORT_PATH)
    for token in (
        "CreateJobObjectW",
        "SetInformationJobObject",
        "CreateProcessW",
        "UpdateProcThreadAttribute",
        "QueryInformationJobObject",
        "TerminateJobObject",
        "0x0002000D",
        "0x00020002",
        "0x00002000",
        "0x00000008",
        "0x00000400",
        "ActiveProcessLimit",
    ):
        assert token in source or token in full_source
    assert "ActiveProcessLimit = JOB_ACTIVE_PROCESS_LIMIT" in source
    assert "deadline_monotonic" in source
    assert "maximum_capture_bytes" in source
    assert "active_processes_after" in source
    assert "total_processes" in source
    assert "activation_closure_measurements=()" in source
    assert 'activation_snapshot_status="UNPROVED"' in source
    assert "activation_snapshot_independently_proved=False" in source
    assert 'observed_activation_inventory_payload=b""' in source
    assert "unexpected_closure_entries=-1" in source
    assert "final_empty_confirmed" in source
    assert "native_release_complete" in source
    launcher_source = inspect.getsource(
        transport_module.WindowsNativeTransport.launch_atomic_job
    )
    for exact_guard in (
        "request.application_path != str(WINDOWS_POWERSHELL_HOST)",
        "request.controller_path != str(CONTROLLER_PATH)",
        "str(fixture) != request.fixture_root",
        "str(evidence) != request.evidence_root",
        "str(working) != request.working_directory",
        "str(temporary) != request.temporary_root",
        "type(request.job_active_process_limit) is not int",
        "type(request.job_limit_flags) is not int",
    ):
        assert exact_guard in re.sub(r"\s+", " ", launcher_source)


def test_probe_is_separate_candidate_only_incomplete_contract() -> None:
    source = _read_source(PROBE_PATH)
    for token in (
        "mrie.phase3d_host_closure_attestation.v1",
        PROJECT_ROOT_WINDOWS,
        "phase3d_host_closure_attestation.ps1",
        "CANDIDATE_OBSERVATION_ONLY",
        "CANDIDATE_CLAIMS_REPORTED_WITHOUT_FILE_OPEN",
        "INCOMPLETE_CLOSURE",
        "NATIVE_MODULE_UNPROVED",
        "MANAGED_ASSEMBLY_UNPROVED",
        "STARTUP_RESOURCE_UNPROVED",
        "PROBE_OBSERVATION_SUMMARY",
        "NOT_INDEPENDENTLY_PROVED",
    ):
        assert token in source
    assert re.search(r"outside_root_file_open_count\s*=\s*0", source)
    assert re.search(r"retained_handle_count\s*=\s*0", source)
    assert re.search(r"retained_handle_count_before_release\s*=\s*0", source)
    assert "[System.IO.Path]::IsPathRooted($ReportedPath)" in source
    assert "$fullPath -cne $ReportedPath" in source
    assert "CANDIDATE_PATH_NOT_CANONICAL" in source
    assert "CANDIDATE_PATH_OUTSIDE_FROZEN_OS_ROOTS" in source
    assert r"$NativeBaseAddress -cnotmatch '\A[0-9]+\z'" in source
    assert "$NativeImageBytes -lt 1" in source
    assert "$NativeImageBytes -gt $script:MaximumLeafBytes" in source
    for forbidden in (
        "Add-RetainedLeafCandidate",
        "CANDIDATE_HANDLES_RETAINED_AWAITING_SUPERVISOR_DUPLICATION",
        "FileStream",
        "SafeFileHandle",
        "GetAttributes",
        "DangerousGetHandle",
        "OpenRead",
        "ReadAllBytes",
        "ReadLine",
        "MRIE_PHASE3D_RELEASE_HANDLES_V1",
        "SUPERVISOR_DUPLICATION_CANDIDATE_ONLY",
        "[System.IO.File]",
    ):
        assert forbidden not in source
    assert re.search(r"complete_closure_manifest\s*=\s*\$false", source)
    assert re.search(r"network_egress_protection\s*=\s*\$false", source)
    assert re.search(r"success\s*=\s*\$false", source)
    assert re.search(r"rule2_satisfied\s*=\s*\$false", source)
    assert re.search(r"status\s*=\s*\"REFUSAL\"", source)
    assert "PASS_SYNTHETIC_NONSECURITY" not in source
    normalized = source.replace("_", "").casefold()
    for alternatives in (
        ("8192", "8kb"),
        ("1048576", "1mb"),
        ("16384", "16kb"),
        ("512",),
        ("2048", "2kb"),
        ("192",),
        ("256",),
        ("16",),
        ("268435456", "256mb"),
        ("120000",),
    ):
        assert any(value in normalized for value in alternatives)


def test_transport_has_no_permissive_fake_selection_or_forbidden_surface(
    transport_module: Any,
) -> None:
    source = _read_source(TRANSPORT_PATH)
    lower = source.casefold()
    assert TEST_DOUBLE not in source
    assert NOT_NATIVE_EVIDENCE not in source
    for forbidden in (
        "import subprocess",
        "from subprocess",
        "subprocess.",
        "shell=true",
        "os.environ",
        "tempfile",
        "winreg",
        "import socket",
        "import urllib",
        "import requests",
        "__main__",
    ):
        assert forbidden not in lower

    tree = ast.parse(source, filename=str(TRANSPORT_PATH))
    top_level_imports: set[str] = set()
    for node in tree.body:
        if isinstance(node, ast.Import):
            top_level_imports.update(
                alias.name.split(".", 1)[0] for alias in node.names
            )
        elif isinstance(node, ast.ImportFrom) and node.module:
            top_level_imports.add(node.module.split(".", 1)[0])
    assert "ctypes" not in top_level_imports
    assert "msvcrt" not in top_level_imports

    signature = inspect.signature(transport_module.execute_action)
    for name in ("leaf_reader", "job_launcher", "publisher"):
        parameter = signature.parameters[name]
        assert parameter.kind is inspect.Parameter.KEYWORD_ONLY
        assert parameter.default is inspect.Parameter.empty
