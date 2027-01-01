"""Dormant Rule 90 trusted-host transport protocol.

This module is deliberately inert when imported.  It does not open a handle,
inspect the host, create a process, read ambient configuration, or write
evidence.  The accepted measuring-supervisor executable and its runtime closure
do not yet exist, so every public execution entry point fails before a transport
capability can be used.

The source freezes the protocol that a later, separately reviewed correction
may activate:

* Stage 1 measures one exact leaf through one retained read handle and can
  publish only a trust-on-first-use candidate.
* Stage 2 remains a candidate/refusal path while complete runtime-closure proof
  is unavailable.
* Stage 3 treats the PowerShell controller as a nonterminal observer.  Only this
  external supervisor may own a final ``PASS_SYNTHETIC_NONSECURITY`` record,
  and only after exact closure reconciliation and complete atomic-Job proof.

Nothing in this file authorizes any stage, retry, host contact, rehearsal,
network access, source access, protected-data access, or Tier 1 action.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import struct
import threading
import time
from dataclasses import asdict, dataclass
from enum import StrEnum
from pathlib import PureWindowsPath
from typing import (
    Final,
    Literal,
    Mapping,
    NoReturn,
    Protocol,
    Sequence,
    runtime_checkable,
)


PROJECT_ROOT: Final = PureWindowsPath(
    r"C:\Projects\Market Rotation Intelligence Engine"
)
WINDOWS_POWERSHELL_HOST: Final = PureWindowsPath(
    r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
)
WINDOWS_POWERSHELL_ROOT: Final = WINDOWS_POWERSHELL_HOST.parent
CONTROLLER_PATH: Final = (
    PROJECT_ROOT / "scripts" / "bootstrap_phase3d_runtime_supplies.ps1"
)
TRANSPORT_SOURCE_PATH: Final = (
    PROJECT_ROOT / "scripts" / "phase3d_trusted_host_transport.py"
)
PROBE_PATH: Final = (
    PROJECT_ROOT / "scripts" / "phase3d_host_closure_attestation.ps1"
)

MEASURING_SUPERVISOR_RUNTIME_IDENTITY: Final[None] = None
MEASURING_SUPERVISOR_RUNTIME_STATUS: Final = (
    "MEASURING_SUPERVISOR_RUNTIME_IDENTITY_UNSET"
)
LIVE_TRANSPORT_STATUS: Final = "LIVE_TRANSPORT_BLOCKED"
LIVE_TRANSPORT_BLOCKED: Final = True

STAGE1_SCHEMA: Final = "mrie.phase3d_trusted_host_stage1_action.v2"
STAGE2_SCHEMA: Final = "mrie.phase3d_trusted_host_stage2_action.v2"
STAGE3_SCHEMA: Final = "mrie.phase3d_trusted_host_stage3_action.v2"
STAGE1_CANDIDATE_SCHEMA: Final = "mrie.phase3d_trusted_host_leaf_candidate.v2"
STAGE1_TERMINAL_SCHEMA: Final = "mrie.phase3d_trusted_host_leaf_terminal.v2"
STAGE1_ACCEPTANCE_SCHEMA: Final = "mrie.phase3d_trusted_host_leaf_acceptance.v1"
STAGE2_CANDIDATE_SCHEMA: Final = "mrie.phase3d_trusted_host_closure_candidate.v2"
STAGE3_TERMINAL_SCHEMA: Final = "mrie.phase3d_trusted_host_external_terminal.v2"
CLOSURE_MANIFEST_SCHEMA: Final = "mrie.phase3d_trusted_host_closure_manifest.v3"
CLOSURE_ACCEPTANCE_SCHEMA: Final = "mrie.phase3d_trusted_host_closure_acceptance.v2"
CLOSURE_INVENTORY_SCHEMA: Final = "mrie.phase3d_closure_inventory_binding.v1"
ACTIVATION_INVENTORY_SCHEMA: Final = "mrie.phase3d_activation_binding.v1"
EVIDENCE_INDEX_SCHEMA: Final = "mrie.phase3d_trusted_host_evidence_index.v1"
CLOSURE_POLICY: Final = "WINDOWS_TRUSTED_HOST_CLOSURE_V1"
CONTROLLER_SCHEMA: Final = "mrie.phase3d_runtime_bootstrap_controller.v1"

CONTROLLER_NONTERMINAL_STATUS: Final = "SYNTHETIC_MATRIX_COMPLETE_NONTERMINAL"
EXTERNAL_SUCCESS_STATUS: Final = "PASS_SYNTHETIC_NONSECURITY"
EXPECTED_CONTROLLER_MODE: Final = "SYNTHETIC_BOOTSTRAP_REHEARSAL"
EXPECTED_PROVIDER: Final = "IN_PROCESS_IMMUTABLE_STREAM_LOOPBACK_V1"

MAX_ACTION_BYTES: Final = 65_536
MAX_EVIDENCE_BYTES: Final = 1_048_576
MAX_LEAF_BYTES: Final = 268_435_456
MAX_CAPTURE_BYTES: Final = 1_048_576
MAX_ARGUMENT_CHARACTERS: Final = 4_096
MAX_ENVIRONMENT_CHARACTERS: Final = 8_192
MAX_DEADLINE_MILLISECONDS: Final = 900_000
MAX_PATH_CHARACTERS: Final = 512
EXPECTED_CASE_COUNT: Final = 40
MAX_CLOSURE_FILES: Final = 464
MAX_CLOSURE_AGGREGATE_BYTES: Final = 1_073_741_824
MAX_MANIFEST_TEXT_CHARACTERS: Final = 2_048
MAX_EVIDENCE_INDEX_ENTRIES: Final = (MAX_CLOSURE_FILES * 3) + 12

CLOSURE_ROOTS: Final[tuple[tuple[str, PureWindowsPath], ...]] = (
    ("WINDOWS_ASSEMBLY", PureWindowsPath(r"C:\Windows\assembly")),
    ("WINDOWS_DOTNET", PureWindowsPath(r"C:\Windows\Microsoft.NET")),
    ("WINDOWS_SYSTEM32", PureWindowsPath(r"C:\Windows\System32")),
    ("WINDOWS_WINSXS", PureWindowsPath(r"C:\Windows\WinSxS")),
)
CLOSURE_ROLES: Final = frozenset(
    {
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
)
PE_CLOSURE_CLASSES: Final = frozenset(
    {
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
)
MANAGED_CLOSURE_CLASSES: Final = frozenset(
    {
        "FILE_BACKED_MANAGED_ASSEMBLY",
        "GAC_ASSEMBLY",
        "POWERSHELL_ENGINE_ASSEMBLY",
        "SATELLITE_RESOURCE",
    }
)
NATIVE_CLOSURE_CLASSES: Final = frozenset(
    {
        "AMSI_MODULE",
        "CLR_RUNTIME",
        "HOST_EXECUTABLE",
        "LOADED_NATIVE_MODULE",
        "SECURITY_PROVIDER_MODULE",
        "WINDOWS_LOADER",
    }
)
SECURITY_PROVIDER_CLASSES: Final = frozenset(
    {"AMSI_MODULE", "SECURITY_PROVIDER_MODULE"}
)
ACCEPTED_PE_AUTHENTICODE_DISPOSITIONS: Final = frozenset(
    {
        "OFFLINE_CATALOG_SIGNATURE_NOT_INSPECTED_OUTSIDE_AUTHORITY",
        "OFFLINE_EMBEDDED_SIGNATURE_PRESENT_NOT_AUTHENTICATED",
    }
)
JOB_ACTIVE_PROCESS_LIMIT: Final = 1
JOB_LIMIT_FLAGS: Final = 0x00002000 | 0x00000008 | 0x00000400
ATOMIC_JOB_ASSIGNMENT_PROTOCOL: Final = "PROC_THREAD_ATTRIBUTE_JOB_LIST_V1"
INHERITED_HANDLE_POLICY: Final = "PROC_THREAD_ATTRIBUTE_HANDLE_LIST__STDIO_ONLY"
APPLICATION_NAME_PROTOCOL: Final = "ABSOLUTE_EXACT_LPAPPLICATIONNAME_V1"
EMPTY_ENVIRONMENT_POLICY: Final = "EXPLICIT_EMPTY_ENVIRONMENT_BLOCK_V1"
DEADLINE_PROTOCOL: Final = "FIXED_MONOTONIC_ABSOLUTE_DEADLINE_V1"
CAPTURE_PROTOCOL: Final = "AGGREGATE_STDOUT_STDERR_BOUND_V1"
BREAKAWAY_POLICY: Final = "BREAKAWAY_PROHIBITED"
PARENT_LOSS_POLICY: Final = "PRIVATE_KILL_ON_CLOSE_JOB_HELD_BY_PARENT"
FINAL_PROCESS_TREE_STATUS: Final = "EMPTY"
DIRECT_OPEN_PROTOCOL: Final = "CREATEFILEW_EXACT_RETAINED_READ_ONLY_V1"
STAGE1_EXCLUSION_POLICY: Final = (
    "NO_LAUNCH_ENUMERATION_PATH_RESOLUTION_NETWORK_OR_ALTERNATE_HOST_V1"
)
TERMINAL_COMMIT_PROTOCOL: Final = (
    "STAGED_VALIDATED_PRECOMMIT_DEADLINE_CHECK_ATOMIC_CREATE_ONCE_COMMIT_V1"
)
EVIDENCE_RECORD_TYPES: Final = frozenset(
    {
        "OFFLINE_AUTHENTICODE_EVIDENCE",
        "SECURITY_PROVIDER_EVIDENCE",
        "STAGE1_ACCEPTANCE",
        "STAGE1_ACTION_BINDING",
        "STAGE1_CANDIDATE",
        "STAGE2_ACTION",
        "STAGE2_ACTION_BINDING",
        "STAGE2_AUTHENTICODE_VERIFIER",
        "STAGE2_INVOCATION_BINDING",
        "STAGE2_MEMBERSHIP_EVIDENCE",
        "STAGE2_PROCESS_TREE_PROOF",
        "STAGE2_PROBE_SOURCE",
        "STAGE2_SECURITY_PROVIDER_INVENTORY",
        "STAGE2_SUPERVISOR_RUNTIME_IDENTITY",
        "STAGE2_SUPERVISOR_SOURCE",
    }
)

SHA256_PATTERN: Final = re.compile(r"[0-9A-F]{64}")
ACTION_ID_PATTERN: Final = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
MVID_PATTERN: Final = re.compile(
    r"[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}"
)

REDUCED_ASSURANCE: Final[tuple[tuple[str, object], ...]] = (
    ("accepted_data_access", "PROHIBITED"),
    ("assurance_profile", "TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1"),
    ("atomic_filesystem_capacity_enforcement", False),
    ("clean_environment_proof", False),
    ("filesystem_access_evidence", "INCOMPLETE__APPLICATION_DECLARED_ONLY"),
    ("filesystem_containment", "NOT_PROVIDED"),
    ("hermeticity", False),
    ("identity_assurance", "NOT_SEALED__DRIFT_DETECTION_ONLY"),
    ("native_egress", "NOT_VERIFIED"),
    ("network_egress_protection", False),
    ("outside_root_filesystem_effects", "NOT_VERIFIED"),
    ("process_tree_containment", "UNPROVABLE"),
    ("same_account_concurrent_mutation_assumption", "ABSENT_DURING_GOVERNED_RUN"),
    ("same_account_concurrent_mutation_protection", False),
)


class TrustedHostProtocolError(RuntimeError):
    """Bounded fail-closed protocol error."""

    def __init__(self, code: str) -> None:
        if not re.fullmatch(r"[A-Z0-9_]{1,96}", code):
            code = "INVALID_INTERNAL_ERROR_CODE"
        super().__init__(code)
        self.code = code


class ActionClass(StrEnum):
    """The three disjoint Rule 9 action classes."""

    DIRECT_LEAF_IDENTITY_CAPTURE = "DIRECT_LEAF_IDENTITY_CAPTURE"
    RUNTIME_CLOSURE_ATTESTATION = "RUNTIME_CLOSURE_ATTESTATION"
    IDENTITY_BOUND_SYNTHETIC_INVOCATION = "IDENTITY_BOUND_SYNTHETIC_INVOCATION"


def _fail(code: str) -> NoReturn:
    raise TrustedHostProtocolError(code)


def _require_exact_keys(
    value: Mapping[str, object],
    expected: frozenset[str],
    *,
    code: str,
) -> None:
    if type(value) is not dict:
        _fail(code)
    if frozenset(value) != expected:
        _fail(code)


def _require_string(value: object, *, code: str) -> str:
    if type(value) is not str or not value or "\x00" in value:
        _fail(code)
    return value


def _require_exact_int(value: object, *, minimum: int, maximum: int, code: str) -> int:
    if type(value) is not int or not minimum <= value <= maximum:
        _fail(code)
    return value


def _require_exact_bool(value: object, *, expected: bool, code: str) -> bool:
    if type(value) is not bool or value is not expected:
        _fail(code)
    return value


def _require_sha256(value: object, *, code: str) -> str:
    text = _require_string(value, code=code)
    if SHA256_PATTERN.fullmatch(text) is None:
        _fail(code)
    return text


def _require_action_id(value: object) -> str:
    text = _require_string(value, code="ACTION_ID_INVALID")
    if len(text) > 48 or ACTION_ID_PATTERN.fullmatch(text) is None:
        _fail("ACTION_ID_INVALID")
    return text


def _pure_path(value: object, *, code: str) -> PureWindowsPath:
    text = _require_string(value, code=code)
    if len(text) > MAX_PATH_CHARACTERS or "/" in text:
        _fail(code)
    path = PureWindowsPath(text)
    if (
        not path.is_absolute()
        or str(path) != text
        or any(part in {".", ".."} for part in path.parts)
    ):
        _fail(code)
    return path


def _require_project_descendant(value: object, *, code: str) -> PureWindowsPath:
    path = _pure_path(value, code=code)
    root_parts = tuple(part.casefold() for part in PROJECT_ROOT.parts)
    path_parts = tuple(part.casefold() for part in path.parts)
    if (
        len(path_parts) <= len(root_parts)
        or path_parts[: len(root_parts)] != root_parts
    ):
        _fail(code)
    return path


def _canonical_json_bytes(value: object, *, maximum: int) -> bytes:
    try:
        text = json.dumps(
            value,
            allow_nan=False,
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        )
    except (TypeError, ValueError) as exc:
        raise TrustedHostProtocolError("CANONICAL_JSON_INVALID") from exc
    payload = (text + "\n").encode("ascii", "strict")
    if not 0 < len(payload) <= maximum:
        _fail("CANONICAL_JSON_BOUND_REFUSED")
    return payload


def _sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest().upper()


def _reject_float(_value: str) -> NoReturn:
    _fail("JSON_FLOAT_REFUSED")


def _reject_constant(_value: str) -> NoReturn:
    _fail("JSON_NONFINITE_REFUSED")


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            _fail("JSON_DUPLICATE_KEY_REFUSED")
        result[key] = value
    return result


def _load_canonical_object(payload: bytes, *, maximum: int) -> dict[str, object]:
    if type(payload) is not bytes:
        _fail("JSON_BYTES_REQUIRED")
    if not 0 < len(payload) <= maximum or payload[-1:] != b"\n":
        _fail("JSON_BYTES_BOUND_OR_TERMINATOR_REFUSED")
    try:
        text = payload.decode("ascii", "strict")
        value = json.loads(
            text,
            object_pairs_hook=_unique_object,
            parse_float=_reject_float,
            parse_constant=_reject_constant,
        )
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise TrustedHostProtocolError("JSON_PARSE_REFUSED") from exc
    if not isinstance(value, dict):
        _fail("JSON_OBJECT_REQUIRED")
    if _canonical_json_bytes(value, maximum=maximum) != payload:
        _fail("JSON_NOT_CANONICAL")
    return value


def _expected_evidence_root(stage: ActionClass, action_id: str) -> PureWindowsPath:
    stage_token = {
        ActionClass.DIRECT_LEAF_IDENTITY_CAPTURE: "stage1",
        ActionClass.RUNTIME_CLOSURE_ATTESTATION: "stage2",
        ActionClass.IDENTITY_BOUND_SYNTHETIC_INVOCATION: "stage3",
    }[stage]
    return PROJECT_ROOT / "build" / f"phase3d-trusted-host-{stage_token}-{action_id}"


def _validate_common(
    *,
    action_class: object,
    action_id: object,
    attempt: object,
    project_root: object,
    evidence_root: object,
    governance_contract_sha256: object,
    supervisor_source_sha256: object,
    transport_source_sha256: object,
    measuring_supervisor_runtime_identity: object,
    live_transport: object,
    deadline_milliseconds: object,
    maximum_evidence_bytes: object,
    network_egress_protection: object,
) -> tuple[ActionClass, str, PureWindowsPath, int, int, str, str, str]:
    try:
        stage = ActionClass(_require_string(action_class, code="ACTION_CLASS_INVALID"))
    except ValueError as exc:
        raise TrustedHostProtocolError("ACTION_CLASS_INVALID") from exc
    identifier = _require_action_id(action_id)
    _require_exact_int(attempt, minimum=1, maximum=1, code="ATTEMPT_NOT_EXACT_ONE")
    project = _pure_path(project_root, code="PROJECT_ROOT_INVALID")
    if str(project) != str(PROJECT_ROOT):
        _fail("PROJECT_ROOT_INVALID")
    root = _require_project_descendant(evidence_root, code="EVIDENCE_ROOT_INVALID")
    if str(root) != str(_expected_evidence_root(stage, identifier)):
        _fail("EVIDENCE_ROOT_NOT_EXACT")
    governance = _require_sha256(
        governance_contract_sha256,
        code="GOVERNANCE_CONTRACT_IDENTITY_INVALID",
    )
    supervisor = _require_sha256(
        supervisor_source_sha256,
        code="SUPERVISOR_SOURCE_IDENTITY_INVALID",
    )
    transport = _require_sha256(
        transport_source_sha256,
        code="TRANSPORT_SOURCE_IDENTITY_INVALID",
    )
    if (
        measuring_supervisor_runtime_identity
        != MEASURING_SUPERVISOR_RUNTIME_STATUS
    ):
        _fail("MEASURING_SUPERVISOR_RUNTIME_IDENTITY_NOT_UNSET")
    if live_transport != LIVE_TRANSPORT_STATUS:
        _fail("LIVE_TRANSPORT_NOT_BLOCKED")
    deadline = _require_exact_int(
        deadline_milliseconds,
        minimum=1,
        maximum=MAX_DEADLINE_MILLISECONDS,
        code="DEADLINE_INVALID",
    )
    evidence_limit = _require_exact_int(
        maximum_evidence_bytes,
        minimum=1,
        maximum=MAX_EVIDENCE_BYTES,
        code="EVIDENCE_BOUND_INVALID",
    )
    _require_exact_bool(
        network_egress_protection,
        expected=False,
        code="NETWORK_EGRESS_DISCLOSURE_INVALID",
    )
    return (
        stage,
        identifier,
        root,
        deadline,
        evidence_limit,
        governance,
        supervisor,
        transport,
    )


@dataclass(frozen=True, slots=True)
class Stage1Action:
    schema_version: str
    action_class: ActionClass
    action_id: str
    attempt: int
    project_root: PureWindowsPath
    evidence_root: PureWindowsPath
    host_path: PureWindowsPath
    governance_contract_sha256: str
    supervisor_source_sha256: str
    transport_source_sha256: str
    measuring_supervisor_runtime_identity: str
    live_transport: str
    deadline_milliseconds: int
    maximum_leaf_bytes: int
    maximum_evidence_bytes: int
    direct_open_protocol: str
    exclusion_policy: str
    network_egress_protection: bool

    def __post_init__(self) -> None:
        if (
            self.schema_version != STAGE1_SCHEMA
            or type(self.action_class) is not ActionClass
            or self.action_class is not ActionClass.DIRECT_LEAF_IDENTITY_CAPTURE
            or _require_action_id(self.action_id) != self.action_id
            or type(self.attempt) is not int
            or self.attempt != 1
            or type(self.project_root) is not PureWindowsPath
            or str(self.project_root) != str(PROJECT_ROOT)
            or type(self.evidence_root) is not PureWindowsPath
            or str(self.evidence_root)
            != str(_expected_evidence_root(self.action_class, self.action_id))
            or type(self.host_path) is not PureWindowsPath
            or str(self.host_path) != str(WINDOWS_POWERSHELL_HOST)
            or _require_sha256(
                self.governance_contract_sha256,
                code="STAGE1_GOVERNANCE_IDENTITY_INVALID",
            )
            != self.governance_contract_sha256
            or _require_sha256(
                self.supervisor_source_sha256,
                code="STAGE1_SUPERVISOR_IDENTITY_INVALID",
            )
            != self.supervisor_source_sha256
            or _require_sha256(
                self.transport_source_sha256,
                code="STAGE1_TRANSPORT_IDENTITY_INVALID",
            )
            != self.transport_source_sha256
            or self.measuring_supervisor_runtime_identity
            != MEASURING_SUPERVISOR_RUNTIME_STATUS
            or self.live_transport != LIVE_TRANSPORT_STATUS
            or type(self.deadline_milliseconds) is not int
            or not 1 <= self.deadline_milliseconds <= MAX_DEADLINE_MILLISECONDS
            or type(self.maximum_leaf_bytes) is not int
            or not 1 <= self.maximum_leaf_bytes <= MAX_LEAF_BYTES
            or type(self.maximum_evidence_bytes) is not int
            or not 1 <= self.maximum_evidence_bytes <= MAX_EVIDENCE_BYTES
            or self.direct_open_protocol != DIRECT_OPEN_PROTOCOL
            or self.exclusion_policy != STAGE1_EXCLUSION_POLICY
            or self.network_egress_protection is not False
        ):
            _fail("STAGE1_INSTANCE_INVALID")

    @classmethod
    def from_mapping(cls, value: Mapping[str, object]) -> Stage1Action:
        expected = frozenset(
            {
                "schema_version",
                "action_class",
                "action_id",
                "attempt",
                "project_root",
                "evidence_root",
                "host_path",
                "governance_contract_sha256",
                "supervisor_source_sha256",
                "transport_source_sha256",
                "measuring_supervisor_runtime_identity",
                "live_transport",
                "deadline_milliseconds",
                "maximum_leaf_bytes",
                "maximum_evidence_bytes",
                "direct_open_protocol",
                "exclusion_policy",
                "network_egress_protection",
            }
        )
        _require_exact_keys(value, expected, code="STAGE1_ACTION_KEYS_INVALID")
        if value["schema_version"] != STAGE1_SCHEMA:
            _fail("STAGE1_SCHEMA_INVALID")
        common_keys = {
            "action_class",
            "action_id",
            "attempt",
            "deadline_milliseconds",
            "evidence_root",
            "governance_contract_sha256",
            "live_transport",
            "maximum_evidence_bytes",
            "measuring_supervisor_runtime_identity",
            "network_egress_protection",
            "project_root",
            "supervisor_source_sha256",
            "transport_source_sha256",
        }
        common = _validate_common(**{key: value[key] for key in common_keys})
        (
            stage,
            action_id,
            evidence_root,
            deadline,
            evidence_limit,
            governance,
            supervisor,
            transport,
        ) = common
        if stage is not ActionClass.DIRECT_LEAF_IDENTITY_CAPTURE:
            _fail("STAGE1_ACTION_CLASS_INVALID")
        host = _pure_path(value["host_path"], code="STAGE1_HOST_PATH_INVALID")
        if str(host) != str(WINDOWS_POWERSHELL_HOST):
            _fail("STAGE1_HOST_PATH_NOT_EXACT")
        if value["direct_open_protocol"] != DIRECT_OPEN_PROTOCOL:
            _fail("STAGE1_DIRECT_OPEN_PROTOCOL_INVALID")
        if value["exclusion_policy"] != STAGE1_EXCLUSION_POLICY:
            _fail("STAGE1_EXCLUSION_POLICY_INVALID")
        leaf_limit = _require_exact_int(
            value["maximum_leaf_bytes"],
            minimum=1,
            maximum=MAX_LEAF_BYTES,
            code="STAGE1_LEAF_BOUND_INVALID",
        )
        return cls(
            schema_version=STAGE1_SCHEMA,
            action_class=stage,
            action_id=action_id,
            attempt=1,
            project_root=PROJECT_ROOT,
            evidence_root=evidence_root,
            host_path=host,
            governance_contract_sha256=governance,
            supervisor_source_sha256=supervisor,
            transport_source_sha256=transport,
            measuring_supervisor_runtime_identity=MEASURING_SUPERVISOR_RUNTIME_STATUS,
            live_transport=LIVE_TRANSPORT_STATUS,
            deadline_milliseconds=deadline,
            maximum_leaf_bytes=leaf_limit,
            maximum_evidence_bytes=evidence_limit,
            direct_open_protocol=DIRECT_OPEN_PROTOCOL,
            exclusion_policy=STAGE1_EXCLUSION_POLICY,
            network_egress_protection=False,
        )


@dataclass(frozen=True, slots=True)
class Stage2Action:
    schema_version: str
    action_class: ActionClass
    action_id: str
    attempt: int
    project_root: PureWindowsPath
    evidence_root: PureWindowsPath
    host_path: PureWindowsPath
    probe_path: PureWindowsPath
    probe_sha256: str
    accepted_stage1_action_id: str
    accepted_stage1_candidate_sha256: str
    accepted_stage1_acceptance_sha256: str
    accepted_stage1_acceptance_path: PureWindowsPath
    accepted_stage1_action_binding_sha256: str
    expected_stage1_acceptance_schema: str
    expected_stage1_acceptance_status: str
    closure_completeness: Literal["UNPROVED"]
    governance_contract_sha256: str
    supervisor_source_sha256: str
    transport_source_sha256: str
    measuring_supervisor_runtime_identity: str
    live_transport: str
    arguments: tuple[str, ...]
    environment_allowlist: tuple[tuple[str, str], ...]
    environment_policy: str
    working_directory: PureWindowsPath
    temporary_root: PureWindowsPath
    deadline_milliseconds: int
    maximum_evidence_bytes: int
    maximum_capture_bytes: int
    application_name_protocol: str
    atomic_job_assignment_protocol: str
    job_active_process_limit: int
    job_limit_flags: int
    inherited_handle_policy: str
    deadline_protocol: str
    capture_protocol: str
    breakaway_policy: str
    parent_loss_policy: str
    expected_final_process_tree_status: str
    network_egress_protection: bool

    def __post_init__(self) -> None:
        if (
            self.schema_version != STAGE2_SCHEMA
            or type(self.action_class) is not ActionClass
            or self.action_class is not ActionClass.RUNTIME_CLOSURE_ATTESTATION
            or _require_action_id(self.action_id) != self.action_id
            or type(self.attempt) is not int
            or self.attempt != 1
            or type(self.project_root) is not PureWindowsPath
            or str(self.project_root) != str(PROJECT_ROOT)
            or type(self.evidence_root) is not PureWindowsPath
            or str(self.evidence_root)
            != str(_expected_evidence_root(self.action_class, self.action_id))
            or type(self.host_path) is not PureWindowsPath
            or str(self.host_path) != str(WINDOWS_POWERSHELL_HOST)
            or type(self.probe_path) is not PureWindowsPath
            or str(self.probe_path) != str(PROBE_PATH)
            or _require_sha256(
                self.probe_sha256,
                code="STAGE2_PROBE_IDENTITY_INVALID",
            )
            != self.probe_sha256
            or _require_action_id(self.accepted_stage1_action_id)
            != self.accepted_stage1_action_id
            or _require_sha256(
                self.accepted_stage1_candidate_sha256,
                code="STAGE2_PREDECESSOR_IDENTITY_INVALID",
            )
            != self.accepted_stage1_candidate_sha256
            or _require_sha256(
                self.accepted_stage1_acceptance_sha256,
                code="STAGE2_PREDECESSOR_ACCEPTANCE_IDENTITY_INVALID",
            )
            != self.accepted_stage1_acceptance_sha256
            or type(self.accepted_stage1_acceptance_path) is not PureWindowsPath
            or str(self.accepted_stage1_acceptance_path)
            != str(
                _expected_evidence_root(
                    ActionClass.DIRECT_LEAF_IDENTITY_CAPTURE,
                    self.accepted_stage1_action_id,
                )
                / "acceptance.json"
            )
            or _require_sha256(
                self.accepted_stage1_action_binding_sha256,
                code="STAGE2_PREDECESSOR_ACTION_BINDING_INVALID",
            )
            != self.accepted_stage1_action_binding_sha256
            or self.expected_stage1_acceptance_schema
            != STAGE1_ACCEPTANCE_SCHEMA
            or self.expected_stage1_acceptance_status != "ACCEPTED_EXACT_BYTES"
            or self.closure_completeness != "UNPROVED"
            or _require_sha256(
                self.governance_contract_sha256,
                code="STAGE2_GOVERNANCE_IDENTITY_INVALID",
            )
            != self.governance_contract_sha256
            or _require_sha256(
                self.supervisor_source_sha256,
                code="STAGE2_SUPERVISOR_IDENTITY_INVALID",
            )
            != self.supervisor_source_sha256
            or _require_sha256(
                self.transport_source_sha256,
                code="STAGE2_TRANSPORT_IDENTITY_INVALID",
            )
            != self.transport_source_sha256
            or self.measuring_supervisor_runtime_identity
            != MEASURING_SUPERVISOR_RUNTIME_STATUS
            or self.live_transport != LIVE_TRANSPORT_STATUS
            or self.arguments != _expected_stage2_arguments(self.action_id)
            or self.environment_allowlist != ()
            or self.environment_policy != EMPTY_ENVIRONMENT_POLICY
            or type(self.working_directory) is not PureWindowsPath
            or str(self.working_directory) != str(PROJECT_ROOT)
            or type(self.temporary_root) is not PureWindowsPath
            or str(self.temporary_root) != str(self.evidence_root / "temporary")
            or type(self.deadline_milliseconds) is not int
            or not 1 <= self.deadline_milliseconds <= MAX_DEADLINE_MILLISECONDS
            or type(self.maximum_evidence_bytes) is not int
            or not 1 <= self.maximum_evidence_bytes <= MAX_EVIDENCE_BYTES
            or type(self.maximum_capture_bytes) is not int
            or not 1 <= self.maximum_capture_bytes <= MAX_CAPTURE_BYTES
            or self.application_name_protocol != APPLICATION_NAME_PROTOCOL
            or self.atomic_job_assignment_protocol
            != ATOMIC_JOB_ASSIGNMENT_PROTOCOL
            or type(self.job_active_process_limit) is not int
            or self.job_active_process_limit != JOB_ACTIVE_PROCESS_LIMIT
            or type(self.job_limit_flags) is not int
            or self.job_limit_flags != JOB_LIMIT_FLAGS
            or self.inherited_handle_policy != INHERITED_HANDLE_POLICY
            or self.deadline_protocol != DEADLINE_PROTOCOL
            or self.capture_protocol != CAPTURE_PROTOCOL
            or self.breakaway_policy != BREAKAWAY_POLICY
            or self.parent_loss_policy != PARENT_LOSS_POLICY
            or self.expected_final_process_tree_status
            != FINAL_PROCESS_TREE_STATUS
            or self.network_egress_protection is not False
        ):
            _fail("STAGE2_INSTANCE_INVALID")

    @classmethod
    def from_mapping(cls, value: Mapping[str, object]) -> Stage2Action:
        expected = frozenset(
            {
                "schema_version",
                "action_class",
                "action_id",
                "attempt",
                "project_root",
                "evidence_root",
                "host_path",
                "probe_path",
                "probe_sha256",
                "accepted_stage1_action_id",
                "accepted_stage1_candidate_sha256",
                "accepted_stage1_acceptance_sha256",
                "accepted_stage1_acceptance_path",
                "accepted_stage1_action_binding_sha256",
                "expected_stage1_acceptance_schema",
                "expected_stage1_acceptance_status",
                "closure_completeness",
                "governance_contract_sha256",
                "supervisor_source_sha256",
                "transport_source_sha256",
                "measuring_supervisor_runtime_identity",
                "live_transport",
                "deadline_milliseconds",
                "maximum_evidence_bytes",
                "maximum_capture_bytes",
                "arguments",
                "environment_allowlist",
                "environment_policy",
                "working_directory",
                "temporary_root",
                "application_name_protocol",
                "atomic_job_assignment_protocol",
                "job_active_process_limit",
                "job_limit_flags",
                "inherited_handle_policy",
                "deadline_protocol",
                "capture_protocol",
                "breakaway_policy",
                "parent_loss_policy",
                "expected_final_process_tree_status",
                "network_egress_protection",
            }
        )
        _require_exact_keys(value, expected, code="STAGE2_ACTION_KEYS_INVALID")
        if value["schema_version"] != STAGE2_SCHEMA:
            _fail("STAGE2_SCHEMA_INVALID")
        common_keys = {
            "action_class",
            "action_id",
            "attempt",
            "deadline_milliseconds",
            "evidence_root",
            "governance_contract_sha256",
            "live_transport",
            "maximum_evidence_bytes",
            "measuring_supervisor_runtime_identity",
            "network_egress_protection",
            "project_root",
            "supervisor_source_sha256",
            "transport_source_sha256",
        }
        common = _validate_common(**{key: value[key] for key in common_keys})
        (
            stage,
            action_id,
            evidence_root,
            deadline,
            evidence_limit,
            governance,
            supervisor,
            transport,
        ) = common
        if stage is not ActionClass.RUNTIME_CLOSURE_ATTESTATION:
            _fail("STAGE2_ACTION_CLASS_INVALID")
        host = _pure_path(value["host_path"], code="STAGE2_HOST_PATH_INVALID")
        if str(host) != str(WINDOWS_POWERSHELL_HOST):
            _fail("STAGE2_HOST_PATH_NOT_EXACT")
        probe = _require_project_descendant(
            value["probe_path"],
            code="STAGE2_PROBE_PATH_INVALID",
        )
        if str(probe) != str(PROBE_PATH):
            _fail("STAGE2_PROBE_PATH_NOT_EXACT")
        if value["closure_completeness"] != "UNPROVED":
            _fail("STAGE2_COMPLETENESS_MUST_REMAIN_UNPROVED")
        accepted_stage1_action_id = _require_action_id(
            value["accepted_stage1_action_id"]
        )
        accepted_stage1_acceptance_path = _require_project_descendant(
            value["accepted_stage1_acceptance_path"],
            code="STAGE2_PREDECESSOR_ACCEPTANCE_PATH_INVALID",
        )
        expected_stage1_acceptance_path = (
            _expected_evidence_root(
                ActionClass.DIRECT_LEAF_IDENTITY_CAPTURE,
                accepted_stage1_action_id,
            )
            / "acceptance.json"
        )
        if str(accepted_stage1_acceptance_path) != str(
            expected_stage1_acceptance_path
        ):
            _fail("STAGE2_PREDECESSOR_ACCEPTANCE_PATH_NOT_EXACT")
        if (
            value["expected_stage1_acceptance_schema"]
            != STAGE1_ACCEPTANCE_SCHEMA
            or value["expected_stage1_acceptance_status"] != "ACCEPTED_EXACT_BYTES"
        ):
            _fail("STAGE2_PREDECESSOR_ACCEPTANCE_CONTRACT_INVALID")
        arguments = value["arguments"]
        if (
            type(arguments) is not list
            or any(type(item) is not str for item in arguments)
            or tuple(arguments) != _expected_stage2_arguments(action_id)
        ):
            _fail("STAGE2_ARGUMENTS_NOT_EXACT")
        if value["environment_allowlist"] != []:
            _fail("STAGE2_ENVIRONMENT_NOT_EMPTY")
        working_directory = _require_project_descendant(
            value["working_directory"],
            code="STAGE2_WORKING_DIRECTORY_INVALID",
        )
        if str(working_directory) != str(PROJECT_ROOT):
            _fail("STAGE2_WORKING_DIRECTORY_NOT_EXACT")
        temporary_root = _require_project_descendant(
            value["temporary_root"],
            code="STAGE2_TEMPORARY_ROOT_INVALID",
        )
        if str(temporary_root) != str(evidence_root / "temporary"):
            _fail("STAGE2_TEMPORARY_ROOT_NOT_EXACT")
        exact_contract = {
            "application_name_protocol": APPLICATION_NAME_PROTOCOL,
            "atomic_job_assignment_protocol": ATOMIC_JOB_ASSIGNMENT_PROTOCOL,
            "breakaway_policy": BREAKAWAY_POLICY,
            "capture_protocol": CAPTURE_PROTOCOL,
            "deadline_protocol": DEADLINE_PROTOCOL,
            "expected_final_process_tree_status": FINAL_PROCESS_TREE_STATUS,
            "environment_policy": EMPTY_ENVIRONMENT_POLICY,
            "inherited_handle_policy": INHERITED_HANDLE_POLICY,
            "parent_loss_policy": PARENT_LOSS_POLICY,
        }
        if any(value[key] != expected for key, expected in exact_contract.items()):
            _fail("STAGE2_LAUNCH_CONTRACT_INVALID")
        _require_exact_int(
            value["job_active_process_limit"],
            minimum=JOB_ACTIVE_PROCESS_LIMIT,
            maximum=JOB_ACTIVE_PROCESS_LIMIT,
            code="STAGE2_ACTIVE_PROCESS_LIMIT_INVALID",
        )
        _require_exact_int(
            value["job_limit_flags"],
            minimum=JOB_LIMIT_FLAGS,
            maximum=JOB_LIMIT_FLAGS,
            code="STAGE2_JOB_LIMIT_FLAGS_INVALID",
        )
        capture_limit = _require_exact_int(
            value["maximum_capture_bytes"],
            minimum=1,
            maximum=MAX_CAPTURE_BYTES,
            code="STAGE2_CAPTURE_BOUND_INVALID",
        )
        return cls(
            schema_version=STAGE2_SCHEMA,
            action_class=stage,
            action_id=action_id,
            attempt=1,
            project_root=PROJECT_ROOT,
            evidence_root=evidence_root,
            host_path=host,
            probe_path=probe,
            probe_sha256=_require_sha256(
                value["probe_sha256"],
                code="STAGE2_PROBE_IDENTITY_INVALID",
            ),
            accepted_stage1_action_id=accepted_stage1_action_id,
            accepted_stage1_candidate_sha256=_require_sha256(
                value["accepted_stage1_candidate_sha256"],
                code="STAGE2_PREDECESSOR_IDENTITY_INVALID",
            ),
            accepted_stage1_acceptance_sha256=_require_sha256(
                value["accepted_stage1_acceptance_sha256"],
                code="STAGE2_PREDECESSOR_ACCEPTANCE_IDENTITY_INVALID",
            ),
            accepted_stage1_acceptance_path=accepted_stage1_acceptance_path,
            accepted_stage1_action_binding_sha256=_require_sha256(
                value["accepted_stage1_action_binding_sha256"],
                code="STAGE2_PREDECESSOR_ACTION_BINDING_INVALID",
            ),
            expected_stage1_acceptance_schema=STAGE1_ACCEPTANCE_SCHEMA,
            expected_stage1_acceptance_status="ACCEPTED_EXACT_BYTES",
            closure_completeness="UNPROVED",
            governance_contract_sha256=governance,
            supervisor_source_sha256=supervisor,
            transport_source_sha256=transport,
            measuring_supervisor_runtime_identity=MEASURING_SUPERVISOR_RUNTIME_STATUS,
            live_transport=LIVE_TRANSPORT_STATUS,
            arguments=tuple(arguments),
            environment_allowlist=(),
            environment_policy=EMPTY_ENVIRONMENT_POLICY,
            working_directory=working_directory,
            temporary_root=temporary_root,
            deadline_milliseconds=deadline,
            maximum_evidence_bytes=evidence_limit,
            maximum_capture_bytes=capture_limit,
            application_name_protocol=APPLICATION_NAME_PROTOCOL,
            atomic_job_assignment_protocol=ATOMIC_JOB_ASSIGNMENT_PROTOCOL,
            job_active_process_limit=JOB_ACTIVE_PROCESS_LIMIT,
            job_limit_flags=JOB_LIMIT_FLAGS,
            inherited_handle_policy=INHERITED_HANDLE_POLICY,
            deadline_protocol=DEADLINE_PROTOCOL,
            capture_protocol=CAPTURE_PROTOCOL,
            breakaway_policy=BREAKAWAY_POLICY,
            parent_loss_policy=PARENT_LOSS_POLICY,
            expected_final_process_tree_status=FINAL_PROCESS_TREE_STATUS,
            network_egress_protection=False,
        )


@dataclass(frozen=True, slots=True)
class Stage3Action:
    schema_version: str
    action_class: ActionClass
    action_id: str
    attempt: int
    project_root: PureWindowsPath
    evidence_root: PureWindowsPath
    fixture_root: PureWindowsPath
    working_directory: PureWindowsPath
    host_path: PureWindowsPath
    host_sha256: str
    controller_path: PureWindowsPath
    controller_sha256: str
    accepted_closure_manifest_sha256: str
    accepted_closure_acceptance_sha256: str
    accepted_evidence_index_sha256: str
    accepted_evidence_index_entry_count: int
    expected_controller_status: str
    final_pass_owner: str
    governance_contract_sha256: str
    supervisor_source_sha256: str
    transport_source_sha256: str
    measuring_supervisor_runtime_identity: str
    live_transport: str
    arguments: tuple[str, ...]
    environment_allowlist: tuple[tuple[str, str], ...]
    environment_policy: str
    temporary_root: PureWindowsPath
    deadline_milliseconds: int
    maximum_evidence_bytes: int
    maximum_capture_bytes: int
    application_name_protocol: str
    atomic_job_assignment_protocol: str
    job_active_process_limit: int
    job_limit_flags: int
    inherited_handle_policy: str
    deadline_protocol: str
    capture_protocol: str
    breakaway_policy: str
    parent_loss_policy: str
    expected_final_process_tree_status: str
    terminal_commit_protocol: str
    expected_external_terminal_schema: str
    expected_external_terminal_status: str
    expected_external_terminal: bool
    expected_external_success: bool
    expected_rule2_satisfied: bool
    network_egress_protection: bool

    def __post_init__(self) -> None:
        if (
            self.schema_version != STAGE3_SCHEMA
            or type(self.action_class) is not ActionClass
            or self.action_class
            is not ActionClass.IDENTITY_BOUND_SYNTHETIC_INVOCATION
            or _require_action_id(self.action_id) != self.action_id
            or type(self.attempt) is not int
            or self.attempt != 1
            or type(self.project_root) is not PureWindowsPath
            or str(self.project_root) != str(PROJECT_ROOT)
            or type(self.evidence_root) is not PureWindowsPath
            or str(self.evidence_root)
            != str(_expected_evidence_root(self.action_class, self.action_id))
            or type(self.fixture_root) is not PureWindowsPath
            or str(self.fixture_root)
            != str(
                PROJECT_ROOT
                / "build"
                / f"phase3d-bootstrap-synthetic-rehearsal-{self.action_id}"
            )
            or type(self.working_directory) is not PureWindowsPath
            or str(self.working_directory) != str(PROJECT_ROOT / "build")
            or type(self.host_path) is not PureWindowsPath
            or str(self.host_path) != str(WINDOWS_POWERSHELL_HOST)
            or _require_sha256(
                self.host_sha256,
                code="STAGE3_HOST_IDENTITY_INVALID",
            )
            != self.host_sha256
            or type(self.controller_path) is not PureWindowsPath
            or str(self.controller_path) != str(CONTROLLER_PATH)
            or _require_sha256(
                self.controller_sha256,
                code="STAGE3_CONTROLLER_IDENTITY_INVALID",
            )
            != self.controller_sha256
            or _require_sha256(
                self.accepted_closure_manifest_sha256,
                code="STAGE3_CLOSURE_IDENTITY_INVALID",
            )
            != self.accepted_closure_manifest_sha256
            or _require_sha256(
                self.accepted_closure_acceptance_sha256,
                code="STAGE3_CLOSURE_ACCEPTANCE_IDENTITY_INVALID",
            )
            != self.accepted_closure_acceptance_sha256
            or _require_sha256(
                self.accepted_evidence_index_sha256,
                code="STAGE3_EVIDENCE_INDEX_IDENTITY_INVALID",
            )
            != self.accepted_evidence_index_sha256
            or type(self.accepted_evidence_index_entry_count) is not int
            or not 1
            <= self.accepted_evidence_index_entry_count
            <= MAX_EVIDENCE_INDEX_ENTRIES
            or self.expected_controller_status != CONTROLLER_NONTERMINAL_STATUS
            or self.final_pass_owner != "PYTHON_IN_PROCESS_SUPERVISOR_ONLY"
            or _require_sha256(
                self.governance_contract_sha256,
                code="STAGE3_GOVERNANCE_IDENTITY_INVALID",
            )
            != self.governance_contract_sha256
            or _require_sha256(
                self.supervisor_source_sha256,
                code="STAGE3_SUPERVISOR_IDENTITY_INVALID",
            )
            != self.supervisor_source_sha256
            or _require_sha256(
                self.transport_source_sha256,
                code="STAGE3_TRANSPORT_IDENTITY_INVALID",
            )
            != self.transport_source_sha256
            or self.measuring_supervisor_runtime_identity
            != MEASURING_SUPERVISOR_RUNTIME_STATUS
            or self.live_transport != LIVE_TRANSPORT_STATUS
            or self.arguments != _expected_stage3_arguments(self.action_id)
            or self.environment_allowlist != ()
            or self.environment_policy != EMPTY_ENVIRONMENT_POLICY
            or type(self.temporary_root) is not PureWindowsPath
            or str(self.temporary_root) != str(self.fixture_root / "temporary")
            or type(self.deadline_milliseconds) is not int
            or not 1 <= self.deadline_milliseconds <= MAX_DEADLINE_MILLISECONDS
            or type(self.maximum_evidence_bytes) is not int
            or not 1 <= self.maximum_evidence_bytes <= MAX_EVIDENCE_BYTES
            or type(self.maximum_capture_bytes) is not int
            or not 1 <= self.maximum_capture_bytes <= MAX_CAPTURE_BYTES
            or self.application_name_protocol != APPLICATION_NAME_PROTOCOL
            or self.atomic_job_assignment_protocol
            != ATOMIC_JOB_ASSIGNMENT_PROTOCOL
            or type(self.job_active_process_limit) is not int
            or self.job_active_process_limit != JOB_ACTIVE_PROCESS_LIMIT
            or type(self.job_limit_flags) is not int
            or self.job_limit_flags != JOB_LIMIT_FLAGS
            or self.inherited_handle_policy != INHERITED_HANDLE_POLICY
            or self.deadline_protocol != DEADLINE_PROTOCOL
            or self.capture_protocol != CAPTURE_PROTOCOL
            or self.breakaway_policy != BREAKAWAY_POLICY
            or self.parent_loss_policy != PARENT_LOSS_POLICY
            or self.expected_final_process_tree_status
            != FINAL_PROCESS_TREE_STATUS
            or self.terminal_commit_protocol != TERMINAL_COMMIT_PROTOCOL
            or self.expected_external_terminal_schema != STAGE3_TERMINAL_SCHEMA
            or self.expected_external_terminal_status != EXTERNAL_SUCCESS_STATUS
            or self.expected_external_terminal is not True
            or self.expected_external_success is not True
            or self.expected_rule2_satisfied is not True
            or self.network_egress_protection is not False
        ):
            _fail("STAGE3_INSTANCE_INVALID")

    @classmethod
    def from_mapping(cls, value: Mapping[str, object]) -> Stage3Action:
        expected = frozenset(
            {
                "schema_version",
                "action_class",
                "action_id",
                "attempt",
                "project_root",
                "evidence_root",
                "fixture_root",
                "working_directory",
                "host_path",
                "host_sha256",
                "controller_path",
                "controller_sha256",
                "accepted_closure_manifest_sha256",
                "accepted_closure_acceptance_sha256",
                "accepted_evidence_index_sha256",
                "accepted_evidence_index_entry_count",
                "expected_controller_status",
                "final_pass_owner",
                "governance_contract_sha256",
                "supervisor_source_sha256",
                "transport_source_sha256",
                "measuring_supervisor_runtime_identity",
                "live_transport",
                "arguments",
                "environment_allowlist",
                "environment_policy",
                "temporary_root",
                "deadline_milliseconds",
                "maximum_evidence_bytes",
                "maximum_capture_bytes",
                "application_name_protocol",
                "atomic_job_assignment_protocol",
                "job_active_process_limit",
                "job_limit_flags",
                "inherited_handle_policy",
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
                "network_egress_protection",
            }
        )
        _require_exact_keys(value, expected, code="STAGE3_ACTION_KEYS_INVALID")
        if value["schema_version"] != STAGE3_SCHEMA:
            _fail("STAGE3_SCHEMA_INVALID")
        common_keys = {
            "action_class",
            "action_id",
            "attempt",
            "deadline_milliseconds",
            "evidence_root",
            "governance_contract_sha256",
            "live_transport",
            "maximum_evidence_bytes",
            "measuring_supervisor_runtime_identity",
            "network_egress_protection",
            "project_root",
            "supervisor_source_sha256",
            "transport_source_sha256",
        }
        common = _validate_common(**{key: value[key] for key in common_keys})
        (
            stage,
            action_id,
            evidence_root,
            deadline,
            evidence_limit,
            governance,
            supervisor,
            transport,
        ) = common
        if stage is not ActionClass.IDENTITY_BOUND_SYNTHETIC_INVOCATION:
            _fail("STAGE3_ACTION_CLASS_INVALID")
        host = _pure_path(value["host_path"], code="STAGE3_HOST_PATH_INVALID")
        if str(host) != str(WINDOWS_POWERSHELL_HOST):
            _fail("STAGE3_HOST_PATH_NOT_EXACT")
        controller = _require_project_descendant(
            value["controller_path"],
            code="STAGE3_CONTROLLER_PATH_INVALID",
        )
        if str(controller) != str(CONTROLLER_PATH):
            _fail("STAGE3_CONTROLLER_PATH_NOT_EXACT")
        fixture = _require_project_descendant(
            value["fixture_root"],
            code="STAGE3_FIXTURE_ROOT_INVALID",
        )
        expected_fixture = (
            PROJECT_ROOT
            / "build"
            / f"phase3d-bootstrap-synthetic-rehearsal-{action_id}"
        )
        if str(fixture) != str(expected_fixture):
            _fail("STAGE3_FIXTURE_ROOT_NOT_EXACT")
        working_directory = _require_project_descendant(
            value["working_directory"],
            code="STAGE3_WORKING_DIRECTORY_INVALID",
        )
        if str(working_directory) != str(PROJECT_ROOT / "build"):
            _fail("STAGE3_WORKING_DIRECTORY_NOT_EXACT")
        temporary_root = _require_project_descendant(
            value["temporary_root"],
            code="STAGE3_TEMPORARY_ROOT_INVALID",
        )
        if str(temporary_root) != str(fixture / "temporary"):
            _fail("STAGE3_TEMPORARY_ROOT_NOT_EXACT")
        arguments = value["arguments"]
        if (
            type(arguments) is not list
            or any(type(item) is not str for item in arguments)
            or tuple(arguments) != _expected_stage3_arguments(action_id)
        ):
            _fail("STAGE3_ARGUMENTS_NOT_EXACT")
        if value["environment_allowlist"] != []:
            _fail("STAGE3_ENVIRONMENT_NOT_EMPTY")
        if value["environment_policy"] != EMPTY_ENVIRONMENT_POLICY:
            _fail("STAGE3_ENVIRONMENT_POLICY_INVALID")
        if value["expected_controller_status"] != CONTROLLER_NONTERMINAL_STATUS:
            _fail("STAGE3_CONTROLLER_STATUS_NOT_EXACT")
        if value["final_pass_owner"] != "PYTHON_IN_PROCESS_SUPERVISOR_ONLY":
            _fail("STAGE3_PASS_OWNER_NOT_EXACT")
        exact_contract = {
            "application_name_protocol": APPLICATION_NAME_PROTOCOL,
            "atomic_job_assignment_protocol": ATOMIC_JOB_ASSIGNMENT_PROTOCOL,
            "breakaway_policy": BREAKAWAY_POLICY,
            "capture_protocol": CAPTURE_PROTOCOL,
            "deadline_protocol": DEADLINE_PROTOCOL,
            "expected_external_terminal_schema": STAGE3_TERMINAL_SCHEMA,
            "expected_external_terminal_status": EXTERNAL_SUCCESS_STATUS,
            "expected_final_process_tree_status": FINAL_PROCESS_TREE_STATUS,
            "inherited_handle_policy": INHERITED_HANDLE_POLICY,
            "parent_loss_policy": PARENT_LOSS_POLICY,
            "terminal_commit_protocol": TERMINAL_COMMIT_PROTOCOL,
        }
        if any(value[key] != expected for key, expected in exact_contract.items()):
            _fail("STAGE3_TERMINAL_OR_LAUNCH_CONTRACT_INVALID")
        _require_exact_int(
            value["job_active_process_limit"],
            minimum=JOB_ACTIVE_PROCESS_LIMIT,
            maximum=JOB_ACTIVE_PROCESS_LIMIT,
            code="STAGE3_ACTIVE_PROCESS_LIMIT_INVALID",
        )
        _require_exact_int(
            value["job_limit_flags"],
            minimum=JOB_LIMIT_FLAGS,
            maximum=JOB_LIMIT_FLAGS,
            code="STAGE3_JOB_LIMIT_FLAGS_INVALID",
        )
        for key in (
            "expected_external_success",
            "expected_external_terminal",
            "expected_rule2_satisfied",
        ):
            _require_exact_bool(
                value[key],
                expected=True,
                code="STAGE3_TERMINAL_BOOLEAN_INVALID",
            )
        capture_limit = _require_exact_int(
            value["maximum_capture_bytes"],
            minimum=1,
            maximum=MAX_CAPTURE_BYTES,
            code="STAGE3_CAPTURE_BOUND_INVALID",
        )
        return cls(
            schema_version=STAGE3_SCHEMA,
            action_class=stage,
            action_id=action_id,
            attempt=1,
            project_root=PROJECT_ROOT,
            evidence_root=evidence_root,
            fixture_root=fixture,
            working_directory=working_directory,
            host_path=host,
            host_sha256=_require_sha256(
                value["host_sha256"],
                code="STAGE3_HOST_IDENTITY_INVALID",
            ),
            controller_path=controller,
            controller_sha256=_require_sha256(
                value["controller_sha256"],
                code="STAGE3_CONTROLLER_IDENTITY_INVALID",
            ),
            accepted_closure_manifest_sha256=_require_sha256(
                value["accepted_closure_manifest_sha256"],
                code="STAGE3_CLOSURE_IDENTITY_INVALID",
            ),
            accepted_closure_acceptance_sha256=_require_sha256(
                value["accepted_closure_acceptance_sha256"],
                code="STAGE3_CLOSURE_ACCEPTANCE_IDENTITY_INVALID",
            ),
            accepted_evidence_index_sha256=_require_sha256(
                value["accepted_evidence_index_sha256"],
                code="STAGE3_EVIDENCE_INDEX_IDENTITY_INVALID",
            ),
            accepted_evidence_index_entry_count=_require_exact_int(
                value["accepted_evidence_index_entry_count"],
                minimum=1,
                maximum=MAX_EVIDENCE_INDEX_ENTRIES,
                code="STAGE3_EVIDENCE_INDEX_COUNT_INVALID",
            ),
            expected_controller_status=CONTROLLER_NONTERMINAL_STATUS,
            final_pass_owner="PYTHON_IN_PROCESS_SUPERVISOR_ONLY",
            governance_contract_sha256=governance,
            supervisor_source_sha256=supervisor,
            transport_source_sha256=transport,
            measuring_supervisor_runtime_identity=MEASURING_SUPERVISOR_RUNTIME_STATUS,
            live_transport=LIVE_TRANSPORT_STATUS,
            arguments=tuple(arguments),
            environment_allowlist=(),
            environment_policy=EMPTY_ENVIRONMENT_POLICY,
            temporary_root=temporary_root,
            deadline_milliseconds=deadline,
            maximum_evidence_bytes=evidence_limit,
            maximum_capture_bytes=capture_limit,
            application_name_protocol=APPLICATION_NAME_PROTOCOL,
            atomic_job_assignment_protocol=ATOMIC_JOB_ASSIGNMENT_PROTOCOL,
            job_active_process_limit=JOB_ACTIVE_PROCESS_LIMIT,
            job_limit_flags=JOB_LIMIT_FLAGS,
            inherited_handle_policy=INHERITED_HANDLE_POLICY,
            deadline_protocol=DEADLINE_PROTOCOL,
            capture_protocol=CAPTURE_PROTOCOL,
            breakaway_policy=BREAKAWAY_POLICY,
            parent_loss_policy=PARENT_LOSS_POLICY,
            expected_final_process_tree_status=FINAL_PROCESS_TREE_STATUS,
            terminal_commit_protocol=TERMINAL_COMMIT_PROTOCOL,
            expected_external_terminal_schema=STAGE3_TERMINAL_SCHEMA,
            expected_external_terminal_status=EXTERNAL_SUCCESS_STATUS,
            expected_external_terminal=True,
            expected_external_success=True,
            expected_rule2_satisfied=True,
            network_egress_protection=False,
        )


Action = Stage1Action | Stage2Action | Stage3Action


def decode_action(payload: bytes) -> Action:
    """Decode one strict canonical dormant action without touching the host."""

    value = _load_canonical_object(payload, maximum=MAX_ACTION_BYTES)
    schema = value.get("schema_version")
    if schema == STAGE1_SCHEMA:
        return Stage1Action.from_mapping(value)
    if schema == STAGE2_SCHEMA:
        return Stage2Action.from_mapping(value)
    if schema == STAGE3_SCHEMA:
        return Stage3Action.from_mapping(value)
    _fail("ACTION_SCHEMA_UNRECOGNIZED")


def _stage1_action_binding_record(action: Stage1Action) -> dict[str, object]:
    if type(action) is not Stage1Action:
        _fail("STAGE1_ACTION_TYPE_INVALID")
    return {
        "action_class": action.action_class.value,
        "action_id": action.action_id,
        "attempt": action.attempt,
        "deadline_milliseconds": action.deadline_milliseconds,
        "direct_open_protocol": action.direct_open_protocol,
        "evidence_root": str(action.evidence_root),
        "exclusion_policy": action.exclusion_policy,
        "governance_contract_sha256": action.governance_contract_sha256,
        "host_path": str(action.host_path),
        "live_transport": action.live_transport,
        "maximum_evidence_bytes": action.maximum_evidence_bytes,
        "maximum_leaf_bytes": action.maximum_leaf_bytes,
        "measuring_supervisor_runtime_identity": (
            action.measuring_supervisor_runtime_identity
        ),
        "network_egress_protection": action.network_egress_protection,
        "project_root": str(action.project_root),
        "schema_version": action.schema_version,
        "supervisor_source_sha256": action.supervisor_source_sha256,
        "transport_source_sha256": action.transport_source_sha256,
    }


def _stage1_action_binding_sha256(action: Stage1Action) -> str:
    return _sha256(
        _canonical_json_bytes(
            _stage1_action_binding_record(action),
            maximum=MAX_ACTION_BYTES,
        )
    )


def _stage2_action_binding_record(action: Stage2Action) -> dict[str, object]:
    if type(action) is not Stage2Action:
        _fail("STAGE2_ACTION_TYPE_INVALID")
    return {
        "accepted_stage1_action_id": action.accepted_stage1_action_id,
        "accepted_stage1_acceptance_sha256": (
            action.accepted_stage1_acceptance_sha256
        ),
        "accepted_stage1_acceptance_path": str(
            action.accepted_stage1_acceptance_path
        ),
        "accepted_stage1_action_binding_sha256": (
            action.accepted_stage1_action_binding_sha256
        ),
        "accepted_stage1_candidate_sha256": action.accepted_stage1_candidate_sha256,
        "action_class": action.action_class.value,
        "action_id": action.action_id,
        "application_name_protocol": action.application_name_protocol,
        "arguments": list(action.arguments),
        "atomic_job_assignment_protocol": action.atomic_job_assignment_protocol,
        "attempt": action.attempt,
        "breakaway_policy": action.breakaway_policy,
        "capture_protocol": action.capture_protocol,
        "closure_completeness": action.closure_completeness,
        "deadline_milliseconds": action.deadline_milliseconds,
        "deadline_protocol": action.deadline_protocol,
        "environment_allowlist": [list(pair) for pair in action.environment_allowlist],
        "environment_policy": action.environment_policy,
        "evidence_root": str(action.evidence_root),
        "expected_stage1_acceptance_schema": (
            action.expected_stage1_acceptance_schema
        ),
        "expected_stage1_acceptance_status": (
            action.expected_stage1_acceptance_status
        ),
        "expected_final_process_tree_status": (
            action.expected_final_process_tree_status
        ),
        "governance_contract_sha256": action.governance_contract_sha256,
        "host_path": str(action.host_path),
        "inherited_handle_policy": action.inherited_handle_policy,
        "job_active_process_limit": action.job_active_process_limit,
        "job_limit_flags": action.job_limit_flags,
        "live_transport": action.live_transport,
        "maximum_capture_bytes": action.maximum_capture_bytes,
        "maximum_evidence_bytes": action.maximum_evidence_bytes,
        "measuring_supervisor_runtime_identity": (
            action.measuring_supervisor_runtime_identity
        ),
        "network_egress_protection": action.network_egress_protection,
        "parent_loss_policy": action.parent_loss_policy,
        "probe_path": str(action.probe_path),
        "probe_sha256": action.probe_sha256,
        "project_root": str(action.project_root),
        "schema_version": action.schema_version,
        "supervisor_source_sha256": action.supervisor_source_sha256,
        "temporary_root": str(action.temporary_root),
        "transport_source_sha256": action.transport_source_sha256,
        "working_directory": str(action.working_directory),
    }


def _stage2_action_binding_sha256(action: Stage2Action) -> str:
    return _sha256(
        _canonical_json_bytes(
            _stage2_action_binding_record(action),
            maximum=MAX_ACTION_BYTES,
        )
    )


def _stage3_action_binding_record(action: Stage3Action) -> dict[str, object]:
    if type(action) is not Stage3Action:
        _fail("STAGE3_ACTION_TYPE_INVALID")
    return {
        "accepted_closure_acceptance_sha256": (
            action.accepted_closure_acceptance_sha256
        ),
        "accepted_closure_manifest_sha256": action.accepted_closure_manifest_sha256,
        "accepted_evidence_index_entry_count": (
            action.accepted_evidence_index_entry_count
        ),
        "accepted_evidence_index_sha256": action.accepted_evidence_index_sha256,
        "action_class": action.action_class.value,
        "action_id": action.action_id,
        "application_name_protocol": action.application_name_protocol,
        "arguments": list(action.arguments),
        "atomic_job_assignment_protocol": action.atomic_job_assignment_protocol,
        "attempt": action.attempt,
        "breakaway_policy": action.breakaway_policy,
        "capture_protocol": action.capture_protocol,
        "controller_path": str(action.controller_path),
        "controller_sha256": action.controller_sha256,
        "deadline_milliseconds": action.deadline_milliseconds,
        "deadline_protocol": action.deadline_protocol,
        "environment_allowlist": [list(pair) for pair in action.environment_allowlist],
        "environment_policy": action.environment_policy,
        "evidence_root": str(action.evidence_root),
        "expected_controller_status": action.expected_controller_status,
        "expected_external_success": action.expected_external_success,
        "expected_external_terminal": action.expected_external_terminal,
        "expected_external_terminal_schema": action.expected_external_terminal_schema,
        "expected_external_terminal_status": action.expected_external_terminal_status,
        "expected_final_process_tree_status": (
            action.expected_final_process_tree_status
        ),
        "expected_rule2_satisfied": action.expected_rule2_satisfied,
        "final_pass_owner": action.final_pass_owner,
        "fixture_root": str(action.fixture_root),
        "governance_contract_sha256": action.governance_contract_sha256,
        "host_path": str(action.host_path),
        "host_sha256": action.host_sha256,
        "inherited_handle_policy": action.inherited_handle_policy,
        "job_active_process_limit": action.job_active_process_limit,
        "job_limit_flags": action.job_limit_flags,
        "live_transport": action.live_transport,
        "maximum_capture_bytes": action.maximum_capture_bytes,
        "maximum_evidence_bytes": action.maximum_evidence_bytes,
        "measuring_supervisor_runtime_identity": (
            action.measuring_supervisor_runtime_identity
        ),
        "network_egress_protection": action.network_egress_protection,
        "parent_loss_policy": action.parent_loss_policy,
        "project_root": str(action.project_root),
        "schema_version": action.schema_version,
        "supervisor_source_sha256": action.supervisor_source_sha256,
        "temporary_root": str(action.temporary_root),
        "terminal_commit_protocol": action.terminal_commit_protocol,
        "transport_source_sha256": action.transport_source_sha256,
        "working_directory": str(action.working_directory),
    }


def _stage3_action_binding_sha256(action: Stage3Action) -> str:
    return _sha256(
        _canonical_json_bytes(
            _stage3_action_binding_record(action),
            maximum=MAX_ACTION_BYTES,
        )
    )


@dataclass(frozen=True, slots=True)
class FileIdentity:
    final_path: str
    volume_serial: int
    file_index: int
    byte_count: int
    link_count: int
    attributes: int
    file_type: int


@dataclass(frozen=True, slots=True)
class PeMetadata:
    architecture: str
    coff_machine: int
    coff_timestamp: int
    optional_header_magic: int
    image_version: str
    subsystem_version: str
    subsystem: int
    embedded_signature_disposition: str
    embedded_signature_bytes: int


@dataclass(frozen=True, slots=True)
class FileMeasurement:
    identity: FileIdentity
    sha256: str


@dataclass(frozen=True, slots=True)
class AcceptedClosure:
    all_measurements: tuple[FileMeasurement, ...]
    activation_measurements: tuple[FileMeasurement, ...]
    all_inventory_payload: bytes
    activation_inventory_payload: bytes
    activation_binding_sha256: str
    evidence_index_sha256: str
    evidence_index_entry_count: int


@dataclass(frozen=True, slots=True)
class LeafMeasurement(FileMeasurement):
    pe: PeMetadata


@dataclass(frozen=True, slots=True)
class EvidenceReference:
    path: str
    byte_count: int
    sha256: str
    directory_chain_non_reparse_confirmed: bool
    create_new_confirmed: bool
    flush_confirmed: bool
    retained_readback_confirmed: bool


@dataclass(frozen=True, slots=True)
class AtomicLaunchRequest:
    action_id: str
    stage3_action_binding_sha256: str
    accepted_closure_manifest_sha256: str
    accepted_closure_acceptance_sha256: str
    accepted_evidence_index_sha256: str
    accepted_evidence_index_entry_count: int
    closure_measurements: tuple[FileMeasurement, ...]
    activation_measurements: tuple[FileMeasurement, ...]
    expected_closure_inventory_payload: bytes
    expected_activation_inventory_payload: bytes
    expected_activation_binding_sha256: str
    application_path: str
    application_sha256: str
    controller_path: str
    controller_sha256: str
    arguments: tuple[str, ...]
    fixture_root: str
    evidence_root: str
    working_directory: str
    temporary_root: str
    environment: tuple[tuple[str, str], ...]
    expected_controller_status: str
    deadline_milliseconds: int
    started_monotonic: float
    deadline_monotonic: float
    maximum_capture_bytes: int
    application_name_protocol: str
    environment_policy: str
    job_active_process_limit: int
    job_limit_flags: int
    atomic_job_assignment_protocol: str
    inherited_handle_policy: str
    deadline_protocol: str
    capture_protocol: str
    breakaway_policy: str
    parent_loss_policy: str
    expected_final_process_tree_status: str
    terminal_commit_protocol: str
    expected_external_terminal_schema: str
    expected_external_terminal_status: str
    expected_external_terminal: bool
    expected_external_success: bool
    expected_rule2_satisfied: bool

    def __post_init__(self) -> None:
        action_id = _require_action_id(self.action_id)
        _require_sha256(
            self.stage3_action_binding_sha256,
            code="ATOMIC_LAUNCH_ACTION_BINDING_INVALID",
        )
        _require_sha256(
            self.accepted_closure_manifest_sha256,
            code="ATOMIC_LAUNCH_CLOSURE_MANIFEST_IDENTITY_INVALID",
        )
        _require_sha256(
            self.accepted_closure_acceptance_sha256,
            code="ATOMIC_LAUNCH_CLOSURE_ACCEPTANCE_IDENTITY_INVALID",
        )
        _require_sha256(
            self.accepted_evidence_index_sha256,
            code="ATOMIC_LAUNCH_EVIDENCE_INDEX_IDENTITY_INVALID",
        )
        closure = _validated_closure_measurement_tuple(self.closure_measurements)
        activation = _validated_closure_measurement_tuple(self.activation_measurements)
        inventory_closure, closure_entry_payloads = _validated_inventory_payload(
            self.expected_closure_inventory_payload,
            activation_only=False,
        )
        inventory_activation, activation_entry_payloads = (
            _validated_inventory_payload(
                self.expected_activation_inventory_payload,
                activation_only=True,
            )
        )
        _require_sha256(
            self.expected_activation_binding_sha256,
            code="ATOMIC_LAUNCH_ACTIVATION_BINDING_INVALID",
        )
        if (
            type(self.application_path) is not str
            or self.application_path != str(WINDOWS_POWERSHELL_HOST)
            or _require_sha256(
                self.application_sha256,
                code="ATOMIC_LAUNCH_APPLICATION_IDENTITY_INVALID",
            )
            != self.application_sha256
            or type(self.controller_path) is not str
            or self.controller_path != str(CONTROLLER_PATH)
            or _require_sha256(
                self.controller_sha256,
                code="ATOMIC_LAUNCH_CONTROLLER_IDENTITY_INVALID",
            )
            != self.controller_sha256
            or self.arguments != _expected_stage3_arguments(action_id)
            or self.environment != ()
            or type(self.fixture_root) is not str
            or self.fixture_root
            != str(
                PROJECT_ROOT
                / "build"
                / f"phase3d-bootstrap-synthetic-rehearsal-{action_id}"
            )
            or type(self.evidence_root) is not str
            or self.evidence_root
            != str(
                _expected_evidence_root(
                    ActionClass.IDENTITY_BOUND_SYNTHETIC_INVOCATION,
                    action_id,
                )
            )
            or type(self.working_directory) is not str
            or self.working_directory != str(PROJECT_ROOT / "build")
            or type(self.temporary_root) is not str
            or self.temporary_root
            != str(
                PROJECT_ROOT
                / "build"
                / f"phase3d-bootstrap-synthetic-rehearsal-{action_id}"
                / "temporary"
            )
            or closure != self.closure_measurements
            or activation != self.activation_measurements
            or inventory_closure != closure
            or inventory_activation != activation
            or any(
                payload not in closure_entry_payloads
                for payload in activation_entry_payloads
            )
            or _sha256(self.expected_activation_inventory_payload)
            != self.expected_activation_binding_sha256
            or any(item not in closure for item in activation)
            or self.expected_controller_status != CONTROLLER_NONTERMINAL_STATUS
            or type(self.deadline_milliseconds) is not int
            or not 1 <= self.deadline_milliseconds <= MAX_DEADLINE_MILLISECONDS
            or type(self.started_monotonic) is not float
            or not math.isfinite(self.started_monotonic)
            or self.started_monotonic > time.monotonic()
            or type(self.deadline_monotonic) is not float
            or not math.isfinite(self.deadline_monotonic)
            or self.deadline_monotonic
            != self.started_monotonic + (self.deadline_milliseconds / 1_000)
            or type(self.maximum_capture_bytes) is not int
            or not 1 <= self.maximum_capture_bytes <= MAX_CAPTURE_BYTES
            or type(self.accepted_evidence_index_entry_count) is not int
            or not 1
            <= self.accepted_evidence_index_entry_count
            <= MAX_EVIDENCE_INDEX_ENTRIES
            or self.application_name_protocol != APPLICATION_NAME_PROTOCOL
            or self.environment_policy != EMPTY_ENVIRONMENT_POLICY
            or type(self.job_active_process_limit) is not int
            or self.job_active_process_limit != JOB_ACTIVE_PROCESS_LIMIT
            or type(self.job_limit_flags) is not int
            or self.job_limit_flags != JOB_LIMIT_FLAGS
            or self.atomic_job_assignment_protocol
            != ATOMIC_JOB_ASSIGNMENT_PROTOCOL
            or self.inherited_handle_policy != INHERITED_HANDLE_POLICY
            or self.deadline_protocol != DEADLINE_PROTOCOL
            or self.capture_protocol != CAPTURE_PROTOCOL
            or self.breakaway_policy != BREAKAWAY_POLICY
            or self.parent_loss_policy != PARENT_LOSS_POLICY
            or self.expected_final_process_tree_status
            != FINAL_PROCESS_TREE_STATUS
            or self.terminal_commit_protocol != TERMINAL_COMMIT_PROTOCOL
            or self.expected_external_terminal_schema != STAGE3_TERMINAL_SCHEMA
            or self.expected_external_terminal_status != EXTERNAL_SUCCESS_STATUS
            or self.expected_external_terminal is not True
            or self.expected_external_success is not True
            or self.expected_rule2_satisfied is not True
        ):
            _fail("ATOMIC_LAUNCH_REQUEST_INVALID")


@dataclass(frozen=True, slots=True)
class AtomicLaunchResult:
    invocation_binding_sha256: str
    closure_measurements_before: tuple[FileMeasurement, ...]
    activation_closure_measurements: tuple[FileMeasurement, ...]
    closure_measurements_after: tuple[FileMeasurement, ...]
    activation_snapshot_status: str
    activation_snapshot_independently_proved: bool
    observed_activation_inventory_payload: bytes
    unexpected_closure_entries: int
    application_measurement_before: FileMeasurement | None
    application_measurement_after: FileMeasurement | None
    controller_measurement_before: FileMeasurement | None
    controller_measurement_after: FileMeasurement | None
    exit_code: int | None
    stdout: bytes
    stderr: bytes
    capture_status: str
    termination_reason: str | None
    job_created: bool
    atomic_assignment_configured: bool
    job_membership_confirmed: bool
    job_limits_confirmed: bool
    inherited_handle_policy_confirmed: bool
    application_identity_confirmed: bool
    controller_identity_confirmed: bool
    project_directory_chain_non_reparse_confirmed: bool
    active_processes_after: int
    total_processes: int
    process_tree_status: str
    final_empty_confirmed: bool
    native_release_complete: bool

    def proves_exact_single_process_exit(self) -> bool:
        return (
            type(self.exit_code) is int
            and self.exit_code == 0
            and bool(self.closure_measurements_before)
            and bool(self.activation_closure_measurements)
            and all(
                item in self.closure_measurements_before
                for item in self.activation_closure_measurements
            )
            and self.closure_measurements_before == self.closure_measurements_after
            and self.activation_snapshot_status == "EXACT_ACCEPTED_SET"
            and self.activation_snapshot_independently_proved is True
            and type(self.observed_activation_inventory_payload) is bytes
            and 0
            < len(self.observed_activation_inventory_payload)
            <= MAX_EVIDENCE_BYTES
            and type(self.unexpected_closure_entries) is int
            and self.unexpected_closure_entries == 0
            and type(self.application_measurement_before) is FileMeasurement
            and self.application_measurement_before
            == self.application_measurement_after
            and type(self.controller_measurement_before) is FileMeasurement
            and self.controller_measurement_before == self.controller_measurement_after
            and self.capture_status == "COMPLETE"
            and self.termination_reason is None
            and self.job_created is True
            and self.atomic_assignment_configured is True
            and self.job_membership_confirmed is True
            and self.job_limits_confirmed is True
            and self.inherited_handle_policy_confirmed is True
            and self.application_identity_confirmed is True
            and self.controller_identity_confirmed is True
            and self.project_directory_chain_non_reparse_confirmed is True
            and type(self.active_processes_after) is int
            and self.active_processes_after == 0
            and type(self.total_processes) is int
            and self.total_processes == 1
            and self.process_tree_status == FINAL_PROCESS_TREE_STATUS
            and self.final_empty_confirmed is True
            and self.native_release_complete is True
        )


def _expected_stage2_arguments(action_id: str) -> tuple[str, ...]:
    return (
        "-NoLogo",
        "-NoProfile",
        "-NonInteractive",
        "-File",
        str(PROBE_PATH),
        "-ActionId",
        action_id,
    )


def _expected_stage3_arguments(action_id: str) -> tuple[str, ...]:
    return (
        "-NoLogo",
        "-NoProfile",
        "-NonInteractive",
        "-File",
        str(CONTROLLER_PATH),
        "-Mode",
        EXPECTED_CONTROLLER_MODE,
        "-ActionId",
        action_id,
    )


def _invocation_binding_record(request: AtomicLaunchRequest) -> dict[str, object]:
    return {
        "accepted_closure_acceptance_sha256": (
            request.accepted_closure_acceptance_sha256
        ),
        "accepted_closure_manifest_sha256": request.accepted_closure_manifest_sha256,
        "accepted_evidence_index_entry_count": (
            request.accepted_evidence_index_entry_count
        ),
        "accepted_evidence_index_sha256": request.accepted_evidence_index_sha256,
        "action_id": request.action_id,
        "application_name_protocol": request.application_name_protocol,
        "application_path": request.application_path,
        "application_sha256": request.application_sha256,
        "arguments": list(request.arguments),
        "atomic_job_assignment_protocol": request.atomic_job_assignment_protocol,
        "breakaway_policy": request.breakaway_policy,
        "capture_protocol": request.capture_protocol,
        "controller_path": request.controller_path,
        "controller_sha256": request.controller_sha256,
        "deadline_milliseconds": request.deadline_milliseconds,
        "deadline_monotonic_hex": request.deadline_monotonic.hex(),
        "deadline_protocol": request.deadline_protocol,
        "environment": [list(pair) for pair in request.environment],
        "environment_policy": request.environment_policy,
        "evidence_root": request.evidence_root,
        "expected_activation_binding_sha256": (
            request.expected_activation_binding_sha256
        ),
        "expected_closure_inventory_sha256": _sha256(
            request.expected_closure_inventory_payload
        ),
        "expected_controller_status": request.expected_controller_status,
        "expected_external_success": request.expected_external_success,
        "expected_external_terminal": request.expected_external_terminal,
        "expected_external_terminal_schema": (
            request.expected_external_terminal_schema
        ),
        "expected_external_terminal_status": (
            request.expected_external_terminal_status
        ),
        "expected_final_process_tree_status": (
            request.expected_final_process_tree_status
        ),
        "expected_rule2_satisfied": request.expected_rule2_satisfied,
        "fixture_root": request.fixture_root,
        "inherited_handle_policy": request.inherited_handle_policy,
        "job_active_process_limit": request.job_active_process_limit,
        "job_limit_flags": request.job_limit_flags,
        "maximum_capture_bytes": request.maximum_capture_bytes,
        "parent_loss_policy": request.parent_loss_policy,
        "stage3_action_binding_sha256": request.stage3_action_binding_sha256,
        "started_monotonic_hex": request.started_monotonic.hex(),
        "temporary_root": request.temporary_root,
        "terminal_commit_protocol": request.terminal_commit_protocol,
        "working_directory": request.working_directory,
    }


def _invocation_binding_sha256(request: AtomicLaunchRequest) -> str:
    payload = _canonical_json_bytes(
        _invocation_binding_record(request),
        maximum=MAX_ACTION_BYTES,
    )
    return _sha256(payload)


@dataclass(frozen=True, slots=True)
class ActionOutcome:
    record: Mapping[str, object]
    references: tuple[EvidenceReference, ...]


@runtime_checkable
class RetainedLeaf(Protocol):
    """One exact still-open read handle; never a path reopen."""

    def measure(self) -> LeafMeasurement:
        """Measure identity and bytes through the retained handle."""

    def close(self) -> None:
        """Close exactly this retained handle."""


@runtime_checkable
class ExactLeafReader(Protocol):
    """Capability limited to an exact leaf retained-handle open."""

    def open_exact_leaf(
        self,
        *,
        path: PureWindowsPath,
        maximum_bytes: int,
        deadline_monotonic: float,
    ) -> RetainedLeaf:
        """Open one exact non-reparse regular file read-only."""


@runtime_checkable
class AtomicJobLauncher(Protocol):
    """Capability limited to one atomic single-process private Job launch."""

    def launch_atomic_job(self, request: AtomicLaunchRequest) -> AtomicLaunchResult:
        """Launch exactly one application in an at-creation private Job."""


@runtime_checkable
class CandidatePublisher(Protocol):
    """Create-once, flush, retained-readback project-local evidence publisher."""

    def publish_create_once(
        self,
        *,
        path: PureWindowsPath,
        payload: bytes,
        maximum_bytes: int,
        deadline_monotonic: float,
    ) -> EvidenceReference:
        """Publish and exact-read one bounded record before the fixed deadline."""

    def commit_terminal_once(
        self,
        *,
        path: PureWindowsPath,
        payload: bytes,
        maximum_bytes: int,
        deadline_monotonic: float,
    ) -> EvidenceReference:
        """Commit an irrevocable terminal after all staging and precommit checks.

        The implementation must stage, flush, exact-read, and fully validate the
        payload and destination while the final path is absent; perform its last
        fixed-deadline check immediately before commit; atomically create the
        final path exactly once; and treat that successful create as the final
        success linearization.  It must perform no postcommit check that can
        invalidate success and must not raise after a successful commit.
        """


def _measurement_record(value: LeafMeasurement) -> dict[str, object]:
    return {
        "identity": asdict(value.identity),
        "pe": asdict(value.pe),
        "sha256": value.sha256,
    }


def _validated_leaf_measurement(
    value: object,
    *,
    action: Stage1Action,
) -> LeafMeasurement:
    if (
        type(value) is not LeafMeasurement
        or type(value.identity) is not FileIdentity
        or type(value.pe) is not PeMetadata
    ):
        _fail("STAGE1_LEAF_MEASUREMENT_TYPE_INVALID")
    identity = value.identity
    final_path = _pure_path(
        identity.final_path,
        code="STAGE1_LEAF_FINAL_PATH_INVALID",
    )
    pe = value.pe
    if (
        str(final_path) != str(action.host_path)
        or type(identity.volume_serial) is not int
        or not 0 <= identity.volume_serial <= 0xFFFFFFFF
        or type(identity.file_index) is not int
        or not 0 <= identity.file_index <= 0xFFFFFFFFFFFFFFFF
        or type(identity.byte_count) is not int
        or not 1 <= identity.byte_count <= action.maximum_leaf_bytes
        or type(identity.link_count) is not int
        or not 1 <= identity.link_count <= 0xFFFFFFFF
        or type(identity.attributes) is not int
        or not 0 <= identity.attributes <= 0xFFFFFFFF
        or identity.attributes & 0x10
        or identity.attributes & 0x400
        or type(identity.file_type) is not int
        or identity.file_type != 1
        or _require_sha256(value.sha256, code="STAGE1_LEAF_SHA256_INVALID")
        != value.sha256
        or pe.architecture != "AMD64"
        or type(pe.coff_machine) is not int
        or pe.coff_machine != 0x8664
        or type(pe.coff_timestamp) is not int
        or not 0 <= pe.coff_timestamp <= 0xFFFFFFFF
        or type(pe.optional_header_magic) is not int
        or pe.optional_header_magic != 0x20B
        or type(pe.image_version) is not str
        or re.fullmatch(r"[0-9]{1,5}\.[0-9]{1,5}", pe.image_version) is None
        or type(pe.subsystem_version) is not str
        or re.fullmatch(r"[0-9]{1,5}\.[0-9]{1,5}", pe.subsystem_version)
        is None
        or type(pe.subsystem) is not int
        or pe.subsystem != 3
        or pe.embedded_signature_disposition
        not in {
            "EMBEDDED_SIGNATURE_TABLE_ABSENT",
            "EMBEDDED_SIGNATURE_TABLE_PRESENT_NOT_AUTHENTICATED",
        }
        or type(pe.embedded_signature_bytes) is not int
        or not 0 <= pe.embedded_signature_bytes <= action.maximum_leaf_bytes
        or pe.embedded_signature_bytes > identity.byte_count
        or (
            pe.embedded_signature_disposition == "EMBEDDED_SIGNATURE_TABLE_ABSENT"
            and pe.embedded_signature_bytes != 0
        )
        or (
            pe.embedded_signature_disposition
            == "EMBEDDED_SIGNATURE_TABLE_PRESENT_NOT_AUTHENTICATED"
            and pe.embedded_signature_bytes < 8
        )
    ):
        _fail("STAGE1_LEAF_MEASUREMENT_INVALID")
    return value


def _validate_evidence_reference(
    reference: EvidenceReference,
    *,
    expected_path: PureWindowsPath,
    payload: bytes,
) -> None:
    if type(reference) is not EvidenceReference:
        _fail("EVIDENCE_REFERENCE_TYPE_INVALID")
    if reference.path != str(expected_path):
        _fail("EVIDENCE_REFERENCE_PATH_MISMATCH")
    if type(reference.byte_count) is not int or reference.byte_count != len(payload):
        _fail("EVIDENCE_REFERENCE_SIZE_MISMATCH")
    if reference.sha256 != _sha256(payload):
        _fail("EVIDENCE_REFERENCE_HASH_MISMATCH")
    if not (
        reference.directory_chain_non_reparse_confirmed is True
        and reference.create_new_confirmed is True
        and reference.flush_confirmed is True
        and reference.retained_readback_confirmed is True
    ):
        _fail("EVIDENCE_REFERENCE_PROOF_INCOMPLETE")


def _same_measurement(left: LeafMeasurement, right: LeafMeasurement) -> bool:
    return left == right


def _dormant_refusal(action: Action, *, reason_code: str) -> dict[str, object]:
    record: dict[str, object] = {
        "action_class": action.action_class.value,
        "action_id": action.action_id,
        "live_transport": LIVE_TRANSPORT_STATUS,
        "measuring_supervisor_runtime_identity": MEASURING_SUPERVISOR_RUNTIME_STATUS,
        "network_contact": "NOT_ATTEMPTED",
        "reason_code": reason_code,
        "rule2_satisfied": False,
        "schema_version": "mrie.phase3d_trusted_host_dormant_refusal.v1",
        "status": "REFUSED",
        "tier1_authority": "NONE",
    }
    record.update(REDUCED_ASSURANCE)
    return record


def dormant_refusal(action: Action) -> bytes:
    """Return the only currently public outcome; it performs no I/O."""

    return _canonical_json_bytes(
        _dormant_refusal(
            action,
            reason_code="MEASURING_SUPERVISOR_RUNTIME_IDENTITY_UNSET",
        ),
        maximum=action.maximum_evidence_bytes,
    )


def _require_live_transport() -> NoReturn:
    # This is intentionally unconditional in the Rule 90 freeze.  There is no
    # environment variable, argument, testing flag, or alternate constructor
    # that can turn the live path on.
    _fail("MEASURING_SUPERVISOR_RUNTIME_IDENTITY_UNSET")


def _require_deadline_open(deadline_monotonic: float, *, code: str) -> None:
    now = time.monotonic()
    if (
        type(deadline_monotonic) is not float
        or not math.isfinite(deadline_monotonic)
        or deadline_monotonic <= now
        or deadline_monotonic - now > (MAX_DEADLINE_MILLISECONDS / 1_000)
    ):
        _fail(code)


def execute_action(
    action: Action,
    *,
    leaf_reader: ExactLeafReader,
    job_launcher: AtomicJobLauncher,
    publisher: CandidatePublisher,
) -> ActionOutcome:
    """Fail before any supplied capability is used while the freeze is dormant."""

    del action, leaf_reader, job_launcher, publisher
    _require_live_transport()


def _stage1_candidate_flow(
    action: Stage1Action,
    *,
    leaf_reader: ExactLeafReader,
    publisher: CandidatePublisher,
    started_monotonic: float,
) -> ActionOutcome:
    """Frozen Stage 1 retained-handle state machine; not publicly executable."""

    _require_live_transport()
    if type(action) is not Stage1Action:
        _fail("STAGE1_ACTION_TYPE_INVALID")
    now = time.monotonic()
    if (
        type(started_monotonic) is not float
        or not math.isfinite(started_monotonic)
        or started_monotonic > now
        or now - started_monotonic > (action.deadline_milliseconds / 1_000)
    ):
        _fail("STAGE1_START_TIME_INVALID")
    deadline = started_monotonic + (action.deadline_milliseconds / 1_000)
    if now >= deadline:
        _fail("STAGE1_DEADLINE_EXPIRED_BEFORE_OPEN")
    retained = leaf_reader.open_exact_leaf(
        path=action.host_path,
        maximum_bytes=action.maximum_leaf_bytes,
        deadline_monotonic=deadline,
    )
    retained_open = True
    references: list[EvidenceReference] = []
    try:
        before = _validated_leaf_measurement(retained.measure(), action=action)
        _require_deadline_open(deadline, code="STAGE1_DEADLINE_EXPIRED_DURING_MEASURE")
        after = _validated_leaf_measurement(retained.measure(), action=action)
        _require_deadline_open(deadline, code="STAGE1_DEADLINE_EXPIRED_DURING_DRIFT")
        if not _same_measurement(before, after):
            _fail("STAGE1_RETAINED_HANDLE_DRIFT")
        retained_open = False
        retained.close()
        action_contract = _stage1_action_binding_record(action)
        action_binding_payload = _canonical_json_bytes(
            action_contract,
            maximum=action.maximum_evidence_bytes,
        )
        action_binding_sha256 = _sha256(action_binding_payload)
        if action_binding_sha256 != _stage1_action_binding_sha256(action):
            _fail("STAGE1_ACTION_BINDING_INTERNAL_MISMATCH")
        deadline_evidence = {
            "deadline_milliseconds": action.deadline_milliseconds,
            "deadline_monotonic_hex": deadline.hex(),
            "started_monotonic_hex": started_monotonic.hex(),
        }
        _require_deadline_open(
            deadline,
            code="STAGE1_DEADLINE_EXPIRED_BEFORE_ACTION_BINDING",
        )
        action_binding_reference = publisher.publish_create_once(
            path=action.evidence_root / "action-binding.json",
            payload=action_binding_payload,
            maximum_bytes=action.maximum_evidence_bytes,
            deadline_monotonic=deadline,
        )
        _require_deadline_open(
            deadline,
            code="STAGE1_DEADLINE_EXPIRED_AFTER_ACTION_BINDING",
        )
        _validate_evidence_reference(
            action_binding_reference,
            expected_path=action.evidence_root / "action-binding.json",
            payload=action_binding_payload,
        )
        references.append(action_binding_reference)
        candidate: dict[str, object] = {
            "action_binding_sha256": action_binding_sha256,
            "action_class": action.action_class.value,
            "action_contract": action_contract,
            "action_id": action.action_id,
            "authentication": "NOT_AUTHENTICATED",
            "deadline_evidence": deadline_evidence,
            "governance_contract_sha256": action.governance_contract_sha256,
            "host_measurement_after_stability": _measurement_record(after),
            "host_measurement_before_stability": _measurement_record(before),
            "host_path": str(action.host_path),
            "network_contact": "NOT_ATTEMPTED",
            "rule2_satisfied": False,
            "schema_version": STAGE1_CANDIDATE_SCHEMA,
            "status": "TRUST_ON_FIRST_USE_CANDIDATE",
            "retained_handle_before_after_match": True,
            "tier1_authority": "NONE",
            "user_acceptance": "NOT_ACCEPTED",
        }
        candidate.update(REDUCED_ASSURANCE)
        candidate_payload = _canonical_json_bytes(
            candidate,
            maximum=action.maximum_evidence_bytes,
        )
        _require_deadline_open(deadline, code="STAGE1_DEADLINE_EXPIRED_BEFORE_PUBLISH")
        candidate_reference = publisher.publish_create_once(
            path=action.evidence_root / "leaf-candidate.json",
            payload=candidate_payload,
            maximum_bytes=action.maximum_evidence_bytes,
            deadline_monotonic=deadline,
        )
        _require_deadline_open(deadline, code="STAGE1_DEADLINE_EXPIRED_AFTER_PUBLISH")
        _validate_evidence_reference(
            candidate_reference,
            expected_path=action.evidence_root / "leaf-candidate.json",
            payload=candidate_payload,
        )
        references.append(candidate_reference)
        terminal: dict[str, object] = {
            "action_binding": asdict(action_binding_reference),
            "action_binding_sha256": action_binding_sha256,
            "action_class": action.action_class.value,
            "action_contract": action_contract,
            "action_id": action.action_id,
            "candidate": asdict(candidate_reference),
            "deadline_evidence": deadline_evidence,
            "host_measurement_after_stability": _measurement_record(after),
            "network_contact": "NOT_ATTEMPTED",
            "retained_handle_before_after_match": True,
            "rule2_satisfied": False,
            "schema_version": STAGE1_TERMINAL_SCHEMA,
            "status": "CANDIDATE_CAPTURE_COMPLETE_NONTERMINAL",
            "tier1_authority": "NONE",
        }
        terminal.update(REDUCED_ASSURANCE)
        terminal_payload = _canonical_json_bytes(
            terminal,
            maximum=action.maximum_evidence_bytes,
        )
        _require_deadline_open(deadline, code="STAGE1_DEADLINE_EXPIRED_BEFORE_TERMINAL")
        terminal_reference = publisher.publish_create_once(
            path=action.evidence_root / "terminal.json",
            payload=terminal_payload,
            maximum_bytes=action.maximum_evidence_bytes,
            deadline_monotonic=deadline,
        )
        _require_deadline_open(deadline, code="STAGE1_DEADLINE_EXPIRED_AFTER_TERMINAL")
        _validate_evidence_reference(
            terminal_reference,
            expected_path=action.evidence_root / "terminal.json",
            payload=terminal_payload,
        )
        references.append(terminal_reference)
        return ActionOutcome(record=terminal, references=tuple(references))
    finally:
        if retained_open:
            retained.close()


def _stage2_candidate_or_refusal(
    action: Stage2Action,
    *,
    leaf_reader: ExactLeafReader,
    job_launcher: AtomicJobLauncher,
    publisher: CandidatePublisher,
) -> ActionOutcome:
    """Refuse before capability use while closure completeness is unproved."""

    del leaf_reader, job_launcher, publisher
    if action.closure_completeness != "UNPROVED":
        _fail("STAGE2_COMPLETENESS_STATE_INVALID")
    refusal: dict[str, object] = {
        "accepted_stage1_action_id": action.accepted_stage1_action_id,
        "accepted_stage1_acceptance_sha256": (
            action.accepted_stage1_acceptance_sha256
        ),
        "accepted_stage1_acceptance_path": str(
            action.accepted_stage1_acceptance_path
        ),
        "accepted_stage1_action_binding_sha256": (
            action.accepted_stage1_action_binding_sha256
        ),
        "accepted_stage1_candidate_sha256": action.accepted_stage1_candidate_sha256,
        "action_binding_sha256": _stage2_action_binding_sha256(action),
        "action_class": action.action_class.value,
        "action_contract": _stage2_action_binding_record(action),
        "action_id": action.action_id,
        "closure_completeness": "UNPROVED",
        "host_launch": "NOT_ATTEMPTED",
        "network_contact": "NOT_ATTEMPTED",
        "probe_contact": "NOT_ATTEMPTED",
        "reason_code": "RUNTIME_CLOSURE_COMPLETENESS_UNPROVED",
        "rule2_satisfied": False,
        "schema_version": STAGE2_CANDIDATE_SCHEMA,
        "status": "REFUSED",
        "tier1_authority": "NONE",
    }
    refusal.update(REDUCED_ASSURANCE)
    return ActionOutcome(record=refusal, references=())


CONTROLLER_RESULT_KEYS: Final = frozenset(
    {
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
)


def _validate_controller_nonterminal(
    payload: bytes,
    *,
    action_id: str,
) -> dict[str, object]:
    value = _load_canonical_object(payload, maximum=MAX_CAPTURE_BYTES)
    _require_exact_keys(
        value,
        CONTROLLER_RESULT_KEYS,
        code="CONTROLLER_RESULT_KEYS_INVALID",
    )
    exact_strings = {
        "accepted_data_access": "PROHIBITED",
        "action_id": action_id,
        "assurance_profile": "TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1",
        "filesystem_access_evidence": "INCOMPLETE__APPLICATION_DECLARED_ONLY",
        "filesystem_containment": "NOT_PROVIDED",
        "identity_assurance": "NOT_SEALED__DRIFT_DETECTION_ONLY",
        "mode": EXPECTED_CONTROLLER_MODE,
        "native_egress": "NOT_VERIFIED",
        "network_contact": "NO_NETWORK_CAPABLE_PROVIDER_CALLED",
        "outside_root_filesystem_effects": "NOT_VERIFIED",
        "process_tree_containment": "UNPROVABLE",
        "provider": EXPECTED_PROVIDER,
        "rule83_target_contact": "PROHIBITED_BY_SYNTHETIC_DESTINATION_BINDING",
        "same_account_concurrent_mutation_assumption": "ABSENT_DURING_GOVERNED_RUN",
        "schema_version": CONTROLLER_SCHEMA,
        "source_authentication": "NOT_ESTABLISHED",
        "status": CONTROLLER_NONTERMINAL_STATUS,
        "terminal_stage": "CONTROLLER_PROVISIONAL_MATRIX_COMPLETION",
        "tier1_authority": "NONE",
    }
    for key, expected in exact_strings.items():
        if type(value.get(key)) is not str or value[key] != expected:
            _fail("CONTROLLER_RESULT_STRING_INVALID")
    for key in (
        "atomic_filesystem_capacity_enforcement",
        "clean_environment_proof",
        "hermeticity",
        "network_egress_protection",
        "official_action_admitted",
        "rule2_satisfied",
        "same_account_concurrent_mutation_protection",
        "success",
        "terminal",
    ):
        _require_exact_bool(
            value.get(key),
            expected=False,
            code="CONTROLLER_RESULT_BOOLEAN_INVALID",
        )
    _require_exact_bool(
        value.get("official_modes_hard_refused"),
        expected=True,
        code="CONTROLLER_RESULT_OFFICIAL_REFUSAL_INVALID",
    )
    _require_exact_bool(
        value.get("supervisor_terminal_required"),
        expected=True,
        code="CONTROLLER_RESULT_SUPERVISOR_TERMINAL_INVALID",
    )
    case_count = _require_exact_int(
        value.get("case_count"),
        minimum=EXPECTED_CASE_COUNT,
        maximum=EXPECTED_CASE_COUNT,
        code="CONTROLLER_RESULT_CASE_COUNT_INVALID",
    )
    registry_count = _require_exact_int(
        value.get("registry_case_count"),
        minimum=EXPECTED_CASE_COUNT,
        maximum=EXPECTED_CASE_COUNT,
        code="CONTROLLER_RESULT_REGISTRY_COUNT_INVALID",
    )
    if case_count != registry_count:
        _fail("CONTROLLER_RESULT_COUNT_MISMATCH")
    _require_exact_int(
        value.get("registry_byte_count"),
        minimum=1,
        maximum=MAX_EVIDENCE_BYTES,
        code="CONTROLLER_RESULT_REGISTRY_BYTES_INVALID",
    )
    _require_sha256(
        value.get("registry_sha256"),
        code="CONTROLLER_RESULT_REGISTRY_HASH_INVALID",
    )
    return value


def _manifest_text(value: object, *, code: str, maximum: int) -> str:
    if (
        type(value) is not str
        or not value
        or len(value) > maximum
        or any(ord(character) < 32 for character in value)
    ):
        _fail(code)
    return value


def _closure_root_class(path: PureWindowsPath) -> str:
    rendered = str(path)
    if (
        not path.is_absolute()
        or path.anchor != "C:\\"
        or len(rendered) > MAX_PATH_CHARACTERS
        or any(part in {".", ".."} or ":" in part for part in path.parts[1:])
    ):
        _fail("CLOSURE_MANIFEST_PATH_INVALID")
    for root_class, root in CLOSURE_ROOTS:
        if (
            len(path.parts) > len(root.parts)
            and path.parts[: len(root.parts)] == root.parts
        ):
            return root_class
    _fail("CLOSURE_MANIFEST_PATH_OUTSIDE_FROZEN_ROOTS")


def _is_descendant(path: PureWindowsPath, root: PureWindowsPath) -> bool:
    path_parts = tuple(part.casefold() for part in path.parts)
    root_parts = tuple(part.casefold() for part in root.parts)
    return (
        len(path_parts) > len(root_parts)
        and path_parts[: len(root_parts)] == root_parts
    )


def _validate_closure_role_path(
    role: str,
    path: PureWindowsPath,
    root_class: str,
) -> None:
    suffix = path.suffix.casefold()
    if role == "HOST_EXECUTABLE":
        if str(path) != str(WINDOWS_POWERSHELL_HOST):
            _fail("CLOSURE_MANIFEST_HOST_CLASS_PATH_INVALID")
        return
    if role == "POWERSHELL_CONFIGURATION":
        if str(path) != str(WINDOWS_POWERSHELL_ROOT / "powershell.exe.config"):
            _fail("CLOSURE_MANIFEST_CLASS_PATH_INVALID")
        return
    if role == "DOTNET_CONFIGURATION":
        if root_class != "WINDOWS_DOTNET" or suffix != ".config":
            _fail("CLOSURE_MANIFEST_CLASS_PATH_INVALID")
        return
    if role == "POWERSHELL_TYPE_RESOURCE":
        if (
            not _is_descendant(path, WINDOWS_POWERSHELL_ROOT)
            or not path.name.casefold().endswith("types.ps1xml")
        ):
            _fail("CLOSURE_MANIFEST_CLASS_PATH_INVALID")
        return
    if role == "POWERSHELL_FORMAT_RESOURCE":
        if (
            not _is_descendant(path, WINDOWS_POWERSHELL_ROOT)
            or not path.name.casefold().endswith("format.ps1xml")
        ):
            _fail("CLOSURE_MANIFEST_CLASS_PATH_INVALID")
        return
    if role == "POWERSHELL_LOCALIZATION_RESOURCE":
        if not _is_descendant(path, WINDOWS_POWERSHELL_ROOT) or suffix not in {
            ".psd1",
            ".ps1xml",
        }:
            _fail("CLOSURE_MANIFEST_CLASS_PATH_INVALID")
        return
    if role == "POWERSHELL_ENGINE_ASSEMBLY":
        if (
            root_class
            not in {"WINDOWS_ASSEMBLY", "WINDOWS_DOTNET", "WINDOWS_SYSTEM32"}
            or path.name.casefold() != "system.management.automation.dll"
        ):
            _fail("CLOSURE_MANIFEST_CLASS_PATH_INVALID")
        return
    if role == "CLR_RUNTIME":
        if root_class != "WINDOWS_DOTNET" or path.name.casefold() not in {
            "clr.dll",
            "mscoree.dll",
            "mscorwks.dll",
        }:
            _fail("CLOSURE_MANIFEST_CLASS_PATH_INVALID")
        return
    if role == "GAC_ASSEMBLY":
        if root_class not in {
            "WINDOWS_ASSEMBLY",
            "WINDOWS_DOTNET",
            "WINDOWS_WINSXS",
        } or suffix != ".dll":
            _fail("CLOSURE_MANIFEST_CLASS_PATH_INVALID")
        return
    if role == "FILE_BACKED_MANAGED_ASSEMBLY":
        if root_class not in {
            "WINDOWS_ASSEMBLY",
            "WINDOWS_DOTNET",
            "WINDOWS_SYSTEM32",
            "WINDOWS_WINSXS",
        } or suffix not in {".dll", ".exe"}:
            _fail("CLOSURE_MANIFEST_CLASS_PATH_INVALID")
        return
    if role == "SATELLITE_RESOURCE":
        if root_class not in {
            "WINDOWS_ASSEMBLY",
            "WINDOWS_DOTNET",
            "WINDOWS_SYSTEM32",
            "WINDOWS_WINSXS",
        } or suffix != ".dll":
            _fail("CLOSURE_MANIFEST_CLASS_PATH_INVALID")
        return
    if role in {
        "AMSI_MODULE",
        "LOADED_NATIVE_MODULE",
        "SECURITY_PROVIDER_MODULE",
    }:
        if root_class not in {"WINDOWS_SYSTEM32", "WINDOWS_WINSXS"} or suffix not in {
            ".dll",
            ".exe",
        }:
            _fail("CLOSURE_MANIFEST_CLASS_PATH_INVALID")
        return
    if role == "WINDOWS_LOADER":
        if root_class not in {"WINDOWS_SYSTEM32", "WINDOWS_WINSXS"} or (
            path.name.casefold() != "ntdll.dll"
        ):
            _fail("CLOSURE_MANIFEST_CLASS_PATH_INVALID")
        return
    _fail("CLOSURE_MANIFEST_CLASS_PATH_INVALID")


def _manifest_pe_metadata(value: object) -> PeMetadata:
    if type(value) is not dict:
        _fail("CLOSURE_MANIFEST_PE_METADATA_INVALID")
    _require_exact_keys(
        value,
        frozenset(
            {
                "architecture",
                "coff_machine",
                "coff_timestamp",
                "embedded_signature_bytes",
                "embedded_signature_disposition",
                "image_version",
                "optional_header_magic",
                "subsystem",
                "subsystem_version",
            }
        ),
        code="CLOSURE_MANIFEST_PE_METADATA_KEYS_INVALID",
    )
    architecture = value["architecture"]
    if architecture not in {"AMD64", "I386"}:
        _fail("CLOSURE_MANIFEST_PE_ARCHITECTURE_INVALID")
    machine = _require_exact_int(
        value["coff_machine"],
        minimum=0,
        maximum=0xFFFF,
        code="CLOSURE_MANIFEST_PE_MACHINE_INVALID",
    )
    magic = _require_exact_int(
        value["optional_header_magic"],
        minimum=0,
        maximum=0xFFFF,
        code="CLOSURE_MANIFEST_PE_MAGIC_INVALID",
    )
    if (architecture, machine, magic) not in {
        ("AMD64", 0x8664, 0x20B),
        ("I386", 0x014C, 0x10B),
    }:
        _fail("CLOSURE_MANIFEST_PE_ARCHITECTURE_INVALID")
    signature = value["embedded_signature_disposition"]
    if signature not in {
        "EMBEDDED_SIGNATURE_TABLE_ABSENT",
        "EMBEDDED_SIGNATURE_TABLE_PRESENT_NOT_AUTHENTICATED",
    }:
        _fail("CLOSURE_MANIFEST_PE_SIGNATURE_DISPOSITION_INVALID")
    image_version = _manifest_text(
        value["image_version"],
        code="CLOSURE_MANIFEST_PE_IMAGE_VERSION_INVALID",
        maximum=32,
    )
    subsystem_version = _manifest_text(
        value["subsystem_version"],
        code="CLOSURE_MANIFEST_PE_SUBSYSTEM_VERSION_INVALID",
        maximum=32,
    )
    if not re.fullmatch(r"[0-9]{1,5}\.[0-9]{1,5}", image_version) or not re.fullmatch(
        r"[0-9]{1,5}\.[0-9]{1,5}",
        subsystem_version,
    ):
        _fail("CLOSURE_MANIFEST_PE_VERSION_INVALID")
    signature_bytes = _require_exact_int(
        value["embedded_signature_bytes"],
        minimum=0,
        maximum=MAX_LEAF_BYTES,
        code="CLOSURE_MANIFEST_PE_SIGNATURE_BYTES_INVALID",
    )
    if (
        signature == "EMBEDDED_SIGNATURE_TABLE_ABSENT"
        and signature_bytes != 0
    ) or (
        signature == "EMBEDDED_SIGNATURE_TABLE_PRESENT_NOT_AUTHENTICATED"
        and signature_bytes < 8
    ):
        _fail("CLOSURE_MANIFEST_PE_SIGNATURE_BYTES_INVALID")
    return PeMetadata(
        architecture=architecture,
        coff_machine=machine,
        coff_timestamp=_require_exact_int(
            value["coff_timestamp"],
            minimum=0,
            maximum=0xFFFFFFFF,
            code="CLOSURE_MANIFEST_PE_TIMESTAMP_INVALID",
        ),
        optional_header_magic=magic,
        image_version=image_version,
        subsystem_version=subsystem_version,
        subsystem=_require_exact_int(
            value["subsystem"],
            minimum=0,
            maximum=0xFFFF,
            code="CLOSURE_MANIFEST_PE_SUBSYSTEM_INVALID",
        ),
        embedded_signature_disposition=signature,
        embedded_signature_bytes=signature_bytes,
    )


def _manifest_managed_identity(value: object) -> tuple[str, str]:
    if type(value) is not dict:
        _fail("CLOSURE_MANIFEST_MANAGED_IDENTITY_INVALID")
    _require_exact_keys(
        value,
        frozenset({"assembly_identity", "mvid"}),
        code="CLOSURE_MANIFEST_MANAGED_IDENTITY_KEYS_INVALID",
    )
    identity = _manifest_text(
        value["assembly_identity"],
        code="CLOSURE_MANIFEST_ASSEMBLY_IDENTITY_INVALID",
        maximum=MAX_MANIFEST_TEXT_CHARACTERS,
    )
    mvid = value["mvid"]
    if type(mvid) is not str or MVID_PATTERN.fullmatch(mvid) is None:
        _fail("CLOSURE_MANIFEST_MVID_INVALID")
    return identity, mvid


def _manifest_file_measurement(value: object) -> FileMeasurement:
    if type(value) is not dict:
        _fail("CLOSURE_MANIFEST_MEASUREMENT_INVALID")
    expected = frozenset(
        {
            "attributes",
            "byte_count",
            "canonical_root",
            "file_index",
            "file_type",
            "file_version",
            "final_path",
            "link_count",
            "managed_assembly",
            "membership_kind",
            "observed_name",
            "offline_authenticode_disposition",
            "offline_authenticode_evidence_byte_count",
            "offline_authenticode_evidence_sha256",
            "pe",
            "product_version",
            "provider_kind",
            "roles",
            "security_provider_disposition",
            "security_provider_evidence_byte_count",
            "security_provider_evidence_sha256",
            "sha256",
            "stage2_membership_evidence_sha256",
            "stage2_membership_evidence_byte_count",
            "stage2_membership_proof",
            "volume_serial",
        }
    )
    _require_exact_keys(
        value,
        expected,
        code="CLOSURE_MANIFEST_MEASUREMENT_KEYS_INVALID",
    )
    path = _pure_path(value["final_path"], code="CLOSURE_MANIFEST_PATH_INVALID")
    root_class = _closure_root_class(path)
    if value["canonical_root"] != root_class:
        _fail("CLOSURE_MANIFEST_ROOT_CLASS_INVALID")
    roles_value = value["roles"]
    if (
        type(roles_value) is not list
        or not roles_value
        or any(
            type(role) is not str or role not in CLOSURE_ROLES
            for role in roles_value
        )
        or roles_value != sorted(set(roles_value))
    ):
        _fail("CLOSURE_MANIFEST_ROLES_INVALID")
    roles = frozenset(roles_value)
    for role in roles_value:
        _validate_closure_role_path(role, path, root_class)
    membership_kind = value["membership_kind"]
    if membership_kind not in {
        "ACTIVATION_MANAGED_ASSEMBLY",
        "ACTIVATION_NATIVE_MODULE",
        "STARTUP_RESOURCE",
    }:
        _fail("CLOSURE_MANIFEST_MEMBERSHIP_KIND_INVALID")
    if (
        membership_kind == "ACTIVATION_MANAGED_ASSEMBLY"
        and roles.isdisjoint(MANAGED_CLOSURE_CLASSES)
    ):
        _fail("CLOSURE_MANIFEST_MEMBERSHIP_ROLE_MISMATCH")
    if membership_kind == "ACTIVATION_NATIVE_MODULE" and roles.isdisjoint(
        PE_CLOSURE_CLASSES
    ):
        _fail("CLOSURE_MANIFEST_MEMBERSHIP_ROLE_MISMATCH")
    if membership_kind == "STARTUP_RESOURCE" and (
        not roles.isdisjoint(PE_CLOSURE_CLASSES)
        or not roles.isdisjoint(MANAGED_CLOSURE_CLASSES)
    ):
        _fail("CLOSURE_MANIFEST_MEMBERSHIP_ROLE_MISMATCH")
    if (
        value["stage2_membership_proof"]
        != "PARENT_SUPERVISOR_PROVED_PROCESS_CLOSURE_AND_RETAINED_HANDLE"
    ):
        _fail("CLOSURE_MANIFEST_STAGE2_MEMBERSHIP_PROOF_INVALID")
    _require_sha256(
        value["stage2_membership_evidence_sha256"],
        code="CLOSURE_MANIFEST_STAGE2_MEMBERSHIP_EVIDENCE_INVALID",
    )
    _require_exact_int(
        value["stage2_membership_evidence_byte_count"],
        minimum=1,
        maximum=MAX_EVIDENCE_BYTES,
        code="CLOSURE_MANIFEST_STAGE2_MEMBERSHIP_EVIDENCE_BYTES_INVALID",
    )
    observed_name = _manifest_text(
        value["observed_name"],
        code="CLOSURE_MANIFEST_OBSERVED_NAME_INVALID",
        maximum=260,
    )
    if observed_name != path.name:
        _fail("CLOSURE_MANIFEST_OBSERVED_NAME_INVALID")
    pe_value = value["pe"]
    pe_metadata: PeMetadata | None = None
    if not roles.isdisjoint(PE_CLOSURE_CLASSES):
        pe_metadata = _manifest_pe_metadata(pe_value)
        if not roles.isdisjoint(NATIVE_CLOSURE_CLASSES) and (
            pe_metadata.architecture != "AMD64"
            or pe_metadata.coff_machine != 0x8664
            or pe_metadata.optional_header_magic != 0x20B
        ):
            _fail("CLOSURE_MANIFEST_NATIVE_ARCHITECTURE_INVALID")
        authenticode = value["offline_authenticode_disposition"]
        _require_sha256(
            value["offline_authenticode_evidence_sha256"],
            code="CLOSURE_MANIFEST_AUTHENTICODE_EVIDENCE_INVALID",
        )
        _require_exact_int(
            value["offline_authenticode_evidence_byte_count"],
            minimum=1,
            maximum=MAX_EVIDENCE_BYTES,
            code="CLOSURE_MANIFEST_AUTHENTICODE_EVIDENCE_BYTES_INVALID",
        )
        if (
            authenticode not in ACCEPTED_PE_AUTHENTICODE_DISPOSITIONS
            or (
                pe_metadata.embedded_signature_disposition
                == "EMBEDDED_SIGNATURE_TABLE_ABSENT"
                and authenticode
                != "OFFLINE_CATALOG_SIGNATURE_NOT_INSPECTED_OUTSIDE_AUTHORITY"
            )
            or (
                pe_metadata.embedded_signature_disposition
                == "EMBEDDED_SIGNATURE_TABLE_PRESENT_NOT_AUTHENTICATED"
                and (
                    pe_metadata.embedded_signature_bytes < 8
                    or authenticode
                    != "OFFLINE_EMBEDDED_SIGNATURE_PRESENT_NOT_AUTHENTICATED"
                )
            )
        ):
            _fail("CLOSURE_MANIFEST_AUTHENTICODE_DISPOSITION_INVALID")
        _manifest_text(
            value["file_version"],
            code="CLOSURE_MANIFEST_FILE_VERSION_INVALID",
            maximum=256,
        )
        _manifest_text(
            value["product_version"],
            code="CLOSURE_MANIFEST_PRODUCT_VERSION_INVALID",
            maximum=256,
        )
    else:
        if pe_value is not None:
            _fail("CLOSURE_MANIFEST_NON_PE_METADATA_INVALID")
        if value["offline_authenticode_disposition"] != "NOT_APPLICABLE_NON_PE":
            _fail("CLOSURE_MANIFEST_AUTHENTICODE_DISPOSITION_INVALID")
        if value["offline_authenticode_evidence_sha256"] is not None:
            _fail("CLOSURE_MANIFEST_AUTHENTICODE_EVIDENCE_NOT_APPLICABLE")
        if value["offline_authenticode_evidence_byte_count"] is not None:
            _fail("CLOSURE_MANIFEST_AUTHENTICODE_EVIDENCE_NOT_APPLICABLE")
        if (
            value["file_version"] != "NOT_APPLICABLE"
            or value["product_version"] != "NOT_APPLICABLE"
        ):
            _fail("CLOSURE_MANIFEST_NON_PE_VERSION_INVALID")
    managed_value = value["managed_assembly"]
    if not roles.isdisjoint(MANAGED_CLOSURE_CLASSES):
        _manifest_managed_identity(managed_value)
    elif managed_value is not None:
        _fail("CLOSURE_MANIFEST_MANAGED_IDENTITY_NOT_APPLICABLE")
    security_disposition = value["security_provider_disposition"]
    provider_kind = value["provider_kind"]
    if not roles.isdisjoint(SECURITY_PROVIDER_CLASSES):
        if (
            provider_kind not in {"AMSI", "EXPECTED_USER_ACCEPTED_SECURITY_PROVIDER"}
            or security_disposition
            != "EXACT_USER_ACCEPTED_COMPONENT__NOT_AUTHENTICATED"
        ):
            _fail("CLOSURE_MANIFEST_SECURITY_PROVIDER_REFUSED")
        _require_sha256(
            value["security_provider_evidence_sha256"],
            code="CLOSURE_MANIFEST_SECURITY_PROVIDER_EVIDENCE_INVALID",
        )
        _require_exact_int(
            value["security_provider_evidence_byte_count"],
            minimum=1,
            maximum=MAX_EVIDENCE_BYTES,
            code="CLOSURE_MANIFEST_SECURITY_PROVIDER_EVIDENCE_BYTES_INVALID",
        )
        if provider_kind == "AMSI" and (
            "AMSI_MODULE" not in roles or path.name.casefold() != "amsi.dll"
        ):
            _fail("CLOSURE_MANIFEST_AMSI_BINDING_INVALID")
        if (
            provider_kind == "EXPECTED_USER_ACCEPTED_SECURITY_PROVIDER"
            and "SECURITY_PROVIDER_MODULE" not in roles
        ):
            _fail("CLOSURE_MANIFEST_SECURITY_PROVIDER_ROLE_INVALID")
    elif (
        provider_kind != "NOT_SECURITY_PROVIDER"
        or security_disposition != "NOT_A_SECURITY_PROVIDER"
        or value["security_provider_evidence_sha256"] is not None
        or value["security_provider_evidence_byte_count"] is not None
    ):
        _fail("CLOSURE_MANIFEST_SECURITY_PROVIDER_DISPOSITION_INVALID")
    measurement = FileMeasurement(
        identity=FileIdentity(
            final_path=str(path),
            volume_serial=_require_exact_int(
                value["volume_serial"],
                minimum=0,
                maximum=0xFFFFFFFF,
                code="CLOSURE_MANIFEST_VOLUME_INVALID",
            ),
            file_index=_require_exact_int(
                value["file_index"],
                minimum=0,
                maximum=0xFFFFFFFFFFFFFFFF,
                code="CLOSURE_MANIFEST_FILE_INDEX_INVALID",
            ),
            byte_count=_require_exact_int(
                value["byte_count"],
                minimum=1,
                maximum=MAX_LEAF_BYTES,
                code="CLOSURE_MANIFEST_SIZE_INVALID",
            ),
            link_count=_require_exact_int(
                value["link_count"],
                minimum=1,
                maximum=0xFFFFFFFF,
                code="CLOSURE_MANIFEST_LINK_COUNT_INVALID",
            ),
            attributes=_require_exact_int(
                value["attributes"],
                minimum=0,
                maximum=0xFFFFFFFF,
                code="CLOSURE_MANIFEST_ATTRIBUTES_INVALID",
            ),
            file_type=_require_exact_int(
                value["file_type"],
                minimum=1,
                maximum=0xFFFFFFFF,
                code="CLOSURE_MANIFEST_FILE_TYPE_INVALID",
            ),
        ),
        sha256=_require_sha256(
            value["sha256"],
            code="CLOSURE_MANIFEST_SHA256_INVALID",
        ),
    )
    if (
        measurement.identity.file_type != 1
        or measurement.identity.attributes & 0x10
        or measurement.identity.attributes & 0x400
        or (
            pe_metadata is not None
            and pe_metadata.embedded_signature_bytes
            > measurement.identity.byte_count
        )
    ):
        _fail("CLOSURE_MANIFEST_FILE_TYPE_INVALID")
    return measurement


def _inventory_payload(
    entries: Sequence[Mapping[str, object]],
    *,
    schema_version: str,
) -> bytes:
    return _canonical_json_bytes(
        {
            "entries": list(entries),
            "schema_version": schema_version,
        },
        maximum=MAX_EVIDENCE_BYTES,
    )


def _validated_evidence_index(
    value: object,
    *,
    stage2_evidence_root: PureWindowsPath,
    fixed_records: Mapping[str, tuple[PureWindowsPath, str, int]],
    raw_measurements: Sequence[Mapping[str, object]],
) -> tuple[str, int]:
    if type(value) is not dict:
        _fail("EVIDENCE_INDEX_INVALID")
    _require_exact_keys(
        value,
        frozenset({"entries", "schema_version"}),
        code="EVIDENCE_INDEX_KEYS_INVALID",
    )
    if value["schema_version"] != EVIDENCE_INDEX_SCHEMA:
        _fail("EVIDENCE_INDEX_SCHEMA_INVALID")
    expected_fixed_types = EVIDENCE_RECORD_TYPES.difference(
        {
            "OFFLINE_AUTHENTICODE_EVIDENCE",
            "SECURITY_PROVIDER_EVIDENCE",
            "STAGE2_MEMBERSHIP_EVIDENCE",
        }
    )
    if frozenset(fixed_records) != expected_fixed_types:
        _fail("EVIDENCE_INDEX_FIXED_RECORD_SET_INVALID")
    expected_pairs: set[tuple[str, str]] = set()
    expected_records: dict[tuple[str, str], tuple[PureWindowsPath, int]] = {}
    for record_type, fixed in fixed_records.items():
        if type(fixed) is not tuple or len(fixed) != 3:
            _fail("EVIDENCE_INDEX_FIXED_RECORD_INVALID")
        path, sha256, raw_byte_count = fixed
        if type(path) is not PureWindowsPath:
            _fail("EVIDENCE_INDEX_FIXED_RECORD_INVALID")
        digest = _require_sha256(sha256, code="EVIDENCE_INDEX_SHA256_INVALID")
        byte_count = _require_exact_int(
            raw_byte_count,
            minimum=1,
            maximum=MAX_EVIDENCE_BYTES,
            code="EVIDENCE_INDEX_BYTE_COUNT_INVALID",
        )
        pair = (record_type, digest)
        if pair in expected_pairs or path == PROJECT_ROOT:
            _fail("EVIDENCE_INDEX_EXPECTED_DUPLICATE")
        expected_pairs.add(pair)
        expected_records[pair] = (path, byte_count)
    derived_directories = {
        "OFFLINE_AUTHENTICODE_EVIDENCE": "authenticode-evidence",
        "SECURITY_PROVIDER_EVIDENCE": "security-provider-evidence",
        "STAGE2_MEMBERSHIP_EVIDENCE": "membership-evidence",
    }
    for raw in raw_measurements:
        if type(raw) is not dict:
            _fail("EVIDENCE_INDEX_MEASUREMENT_INVALID")
        derived_records: tuple[tuple[str, object, object], ...] = (
            (
                "STAGE2_MEMBERSHIP_EVIDENCE",
                raw.get("stage2_membership_evidence_sha256"),
                raw.get("stage2_membership_evidence_byte_count"),
            ),
            (
                "OFFLINE_AUTHENTICODE_EVIDENCE",
                raw.get("offline_authenticode_evidence_sha256"),
                raw.get("offline_authenticode_evidence_byte_count"),
            ),
            (
                "SECURITY_PROVIDER_EVIDENCE",
                raw.get("security_provider_evidence_sha256"),
                raw.get("security_provider_evidence_byte_count"),
            ),
        )
        for record_type, raw_digest, raw_byte_count in derived_records:
            if raw_digest is None:
                if raw_byte_count is not None:
                    _fail("EVIDENCE_INDEX_DERIVED_BYTE_COUNT_INVALID")
                continue
            digest = _require_sha256(
                raw_digest,
                code="EVIDENCE_INDEX_DERIVED_SHA256_INVALID",
            )
            byte_count = _require_exact_int(
                raw_byte_count,
                minimum=1,
                maximum=MAX_EVIDENCE_BYTES,
                code="EVIDENCE_INDEX_DERIVED_BYTE_COUNT_INVALID",
            )
            pair = (record_type, digest)
            if pair in expected_pairs:
                if expected_records[pair][1] != byte_count:
                    _fail("EVIDENCE_INDEX_DERIVED_BYTE_COUNT_CONFLICT")
                continue
            expected_pairs.add(pair)
            expected_records[pair] = (
                (
                    stage2_evidence_root
                    / derived_directories[record_type]
                    / f"{digest}.json"
                ),
                byte_count,
            )
    entries = value["entries"]
    if (
        type(entries) is not list
        or not 1 <= len(entries) <= MAX_EVIDENCE_INDEX_ENTRIES
        or len(entries) != len(expected_pairs)
    ):
        _fail("EVIDENCE_INDEX_ENTRY_COUNT_INVALID")
    observed_pairs: set[tuple[str, str]] = set()
    observed_paths: set[str] = set()
    ordering: list[tuple[str, str, str, int]] = []
    for entry in entries:
        if type(entry) is not dict:
            _fail("EVIDENCE_INDEX_ENTRY_INVALID")
        _require_exact_keys(
            entry,
            frozenset({"byte_count", "path", "record_type", "sha256"}),
            code="EVIDENCE_INDEX_ENTRY_KEYS_INVALID",
        )
        record_type = entry["record_type"]
        if type(record_type) is not str or record_type not in EVIDENCE_RECORD_TYPES:
            _fail("EVIDENCE_INDEX_RECORD_TYPE_INVALID")
        digest = _require_sha256(
            entry["sha256"],
            code="EVIDENCE_INDEX_SHA256_INVALID",
        )
        byte_count = _require_exact_int(
            entry["byte_count"],
            minimum=1,
            maximum=MAX_EVIDENCE_BYTES,
            code="EVIDENCE_INDEX_BYTE_COUNT_INVALID",
        )
        path = _require_project_descendant(
            entry["path"],
            code="EVIDENCE_INDEX_PATH_INVALID",
        )
        pair = (record_type, digest)
        expected_record = expected_records.get(pair)
        if (
            expected_record is None
            or str(path) != str(expected_record[0])
            or byte_count != expected_record[1]
        ):
            _fail("EVIDENCE_INDEX_PATH_OR_IDENTITY_MISMATCH")
        rendered = str(path)
        if pair in observed_pairs or rendered in observed_paths:
            _fail("EVIDENCE_INDEX_DUPLICATE_INVALID")
        observed_pairs.add(pair)
        observed_paths.add(rendered)
        ordering.append((record_type, rendered, digest, byte_count))
    if observed_pairs != expected_pairs or ordering != sorted(ordering):
        _fail("EVIDENCE_INDEX_RECONCILIATION_FAILED")
    payload = _canonical_json_bytes(value, maximum=MAX_EVIDENCE_BYTES)
    return _sha256(payload), len(entries)


def _validated_inventory_payload(
    payload: bytes,
    *,
    activation_only: bool,
) -> tuple[tuple[FileMeasurement, ...], tuple[bytes, ...]]:
    value = _load_canonical_object(payload, maximum=MAX_EVIDENCE_BYTES)
    _require_exact_keys(
        value,
        frozenset({"entries", "schema_version"}),
        code="CLOSURE_INVENTORY_KEYS_INVALID",
    )
    expected_schema = (
        ACTIVATION_INVENTORY_SCHEMA if activation_only else CLOSURE_INVENTORY_SCHEMA
    )
    if value["schema_version"] != expected_schema:
        _fail("CLOSURE_INVENTORY_SCHEMA_INVALID")
    entries = value["entries"]
    if type(entries) is not list or not 1 <= len(entries) <= MAX_CLOSURE_FILES:
        _fail("CLOSURE_INVENTORY_ENTRY_COUNT_INVALID")
    if any(type(entry) is not dict for entry in entries):
        _fail("CLOSURE_INVENTORY_ENTRY_INVALID")
    if activation_only and any(
        entry.get("membership_kind")
        not in {"ACTIVATION_MANAGED_ASSEMBLY", "ACTIVATION_NATIVE_MODULE"}
        for entry in entries
    ):
        _fail("ACTIVATION_INVENTORY_MEMBERSHIP_INVALID")
    measurements = tuple(_manifest_file_measurement(entry) for entry in entries)
    measurements = _validated_closure_measurement_tuple(measurements)
    entry_payloads = tuple(
        _canonical_json_bytes(entry, maximum=MAX_EVIDENCE_BYTES) for entry in entries
    )
    return measurements, entry_payloads


def _accepted_closure_measurements(
    manifest_payload: bytes,
    acceptance_payload: bytes,
    *,
    action: Stage3Action,
) -> AcceptedClosure:
    if _sha256(manifest_payload) != action.accepted_closure_manifest_sha256:
        _fail("CLOSURE_MANIFEST_ACCEPTED_IDENTITY_MISMATCH")
    if _sha256(acceptance_payload) != action.accepted_closure_acceptance_sha256:
        _fail("CLOSURE_ACCEPTANCE_IDENTITY_MISMATCH")
    acceptance = _load_canonical_object(
        acceptance_payload,
        maximum=MAX_ACTION_BYTES,
    )
    _require_exact_keys(
        acceptance,
        frozenset(
            {
                "closure_manifest_sha256",
                "evidence_index_entry_count",
                "evidence_index_sha256",
                "governance_contract_sha256",
                "independent_review_disposition",
                "schema_version",
                "status",
                "user_acceptance_disposition",
            }
        ),
        code="CLOSURE_ACCEPTANCE_KEYS_INVALID",
    )
    if (
        acceptance["schema_version"] != CLOSURE_ACCEPTANCE_SCHEMA
        or acceptance["status"] != "ACCEPTED_EXACT_BYTES"
        or acceptance["closure_manifest_sha256"]
        != action.accepted_closure_manifest_sha256
        or acceptance["evidence_index_sha256"]
        != action.accepted_evidence_index_sha256
        or _require_exact_int(
            acceptance["evidence_index_entry_count"],
            minimum=1,
            maximum=MAX_EVIDENCE_INDEX_ENTRIES,
            code="CLOSURE_ACCEPTANCE_EVIDENCE_INDEX_COUNT_INVALID",
        )
        != action.accepted_evidence_index_entry_count
        or acceptance["governance_contract_sha256"]
        != action.governance_contract_sha256
        or acceptance["independent_review_disposition"]
        != "APPROVE_ZERO_P1_ZERO_P2_ZERO_P3"
        or acceptance["user_acceptance_disposition"]
        != "USER_ACCEPTED_EXACT_CLOSURE_MANIFEST_BYTES"
    ):
        _fail("CLOSURE_ACCEPTANCE_RECORD_INVALID")
    value = _load_canonical_object(manifest_payload, maximum=MAX_EVIDENCE_BYTES)
    _require_exact_keys(
        value,
        frozenset(
            {
                "activation_managed_count",
                "activation_native_count",
                "aggregate_byte_count",
                "bounds",
                "canonical_roots",
                "closure_completeness",
                "closure_policy",
                "entry_count",
                "evidence_index",
                "evidence_index_entry_count",
                "evidence_index_sha256",
                "host_path",
                "host_sha256",
                "measurements",
                "network_egress_protection",
                "role_counts",
                "schema_version",
                "security_provider_policy",
                "security_provider_count",
                "stage1_acceptance_byte_count",
                "stage1_candidate_sha256",
                "stage1_candidate_byte_count",
                "stage1_acceptance_sha256",
                "stage1_action_binding_byte_count",
                "stage1_action_binding_sha256",
                "stage1_action_id",
                "stage2_action_binding_byte_count",
                "stage2_action_binding_sha256",
                "stage2_action_byte_count",
                "stage2_action_sha256",
                "stage2_action_id",
                "stage2_authenticode_policy",
                "stage2_authenticode_verifier_byte_count",
                "stage2_authenticode_verifier_sha256",
                "stage2_invocation_binding_byte_count",
                "stage2_invocation_binding_sha256",
                "stage2_measuring_supervisor_runtime_identity_byte_count",
                "stage2_measuring_supervisor_runtime_identity",
                "stage2_probe_byte_count",
                "stage2_probe_sha256",
                "stage2_process_tree_proof_byte_count",
                "stage2_process_tree_proof_sha256",
                "stage2_security_provider_inventory_byte_count",
                "stage2_security_provider_inventory_sha256",
                "stage2_supervisor_source_byte_count",
                "stage2_supervisor_source_sha256",
                "stage2_unexpected_security_provider_count",
                "stage2_unproved_claim_count",
                "status",
                "startup_resource_count",
            }
        ),
        code="CLOSURE_MANIFEST_KEYS_INVALID",
    )
    if value["schema_version"] != CLOSURE_MANIFEST_SCHEMA:
        _fail("CLOSURE_MANIFEST_SCHEMA_INVALID")
    if (
        value["status"] != "COMPLETE_CANDIDATE"
        or value["closure_policy"] != CLOSURE_POLICY
        or value["closure_completeness"] != "COMPLETE__ZERO_UNPROVED_CLAIMS"
        or value["security_provider_policy"]
        != (
            "EXACT_USER_ACCEPTED_PROVIDER_SET__UNEXPECTED_ENTRY_REFUSED__"
            "AUTHENTICATION_NOT_ESTABLISHED"
        )
        or value["stage2_authenticode_policy"]
        != "OFFLINE_DISPOSITION_ONLY__NO_TRUST_CHAIN_OR_CATALOG_OPEN"
        or value["network_egress_protection"] is not False
        or value["canonical_roots"]
        != [
            {"canonical_path": str(root), "root_class": root_class}
            for root_class, root in CLOSURE_ROOTS
        ]
        or value["bounds"]
        != {
            "max_aggregate_bytes": MAX_CLOSURE_AGGREGATE_BYTES,
            "max_entries": MAX_CLOSURE_FILES,
            "max_leaf_bytes": MAX_LEAF_BYTES,
            "max_path_characters": MAX_PATH_CHARACTERS,
        }
    ):
        _fail("CLOSURE_MANIFEST_POLICY_INVALID")
    _require_exact_int(
        value["stage2_unproved_claim_count"],
        minimum=0,
        maximum=0,
        code="CLOSURE_MANIFEST_UNPROVED_CLAIM_COUNT_INVALID",
    )
    _require_exact_int(
        value["stage2_unexpected_security_provider_count"],
        minimum=0,
        maximum=0,
        code="CLOSURE_MANIFEST_SECURITY_PROVIDER_COUNT_INVALID",
    )
    if value["host_path"] != str(action.host_path):
        _fail("CLOSURE_MANIFEST_HOST_PATH_MISMATCH")
    if value["host_sha256"] != action.host_sha256:
        _fail("CLOSURE_MANIFEST_HOST_IDENTITY_MISMATCH")
    provenance_keys = (
        "evidence_index_sha256",
        "stage1_acceptance_sha256",
        "stage1_action_binding_sha256",
        "stage1_candidate_sha256",
        "stage2_action_binding_sha256",
        "stage2_action_sha256",
        "stage2_authenticode_verifier_sha256",
        "stage2_invocation_binding_sha256",
        "stage2_measuring_supervisor_runtime_identity",
        "stage2_probe_sha256",
        "stage2_process_tree_proof_sha256",
        "stage2_security_provider_inventory_sha256",
        "stage2_supervisor_source_sha256",
    )
    provenance_sha256: dict[str, str] = {
        key: _require_sha256(
            value[key],
            code="CLOSURE_MANIFEST_PROVENANCE_INVALID",
        )
        for key in provenance_keys
    }
    provenance_byte_count_keys = (
        "stage1_acceptance_byte_count",
        "stage1_action_binding_byte_count",
        "stage1_candidate_byte_count",
        "stage2_action_binding_byte_count",
        "stage2_action_byte_count",
        "stage2_authenticode_verifier_byte_count",
        "stage2_invocation_binding_byte_count",
        "stage2_measuring_supervisor_runtime_identity_byte_count",
        "stage2_probe_byte_count",
        "stage2_process_tree_proof_byte_count",
        "stage2_security_provider_inventory_byte_count",
        "stage2_supervisor_source_byte_count",
    )
    provenance_byte_counts: dict[str, int] = {
        key: _require_exact_int(
            value[key],
            minimum=1,
            maximum=MAX_EVIDENCE_BYTES,
            code="CLOSURE_MANIFEST_PROVENANCE_BYTE_COUNT_INVALID",
        )
        for key in provenance_byte_count_keys
    }
    stage1_action_id = _require_action_id(value["stage1_action_id"])
    stage2_action_id = _require_action_id(value["stage2_action_id"])
    if value["stage2_supervisor_source_sha256"] != action.transport_source_sha256:
        _fail("CLOSURE_MANIFEST_TRANSPORT_SOURCE_IDENTITY_MISMATCH")
    raw_measurements = value["measurements"]
    if (
        type(raw_measurements) is not list
        or not 1 <= len(raw_measurements) <= MAX_CLOSURE_FILES
    ):
        _fail("CLOSURE_MANIFEST_MEASUREMENT_COUNT_INVALID")
    declared_count = _require_exact_int(
        value["entry_count"],
        minimum=1,
        maximum=MAX_CLOSURE_FILES,
        code="CLOSURE_MANIFEST_DECLARED_COUNT_INVALID",
    )
    if declared_count != len(raw_measurements):
        _fail("CLOSURE_MANIFEST_DECLARED_COUNT_MISMATCH")
    measurements = tuple(
        _manifest_file_measurement(item) for item in raw_measurements
    )
    stage1_root = _expected_evidence_root(
        ActionClass.DIRECT_LEAF_IDENTITY_CAPTURE,
        stage1_action_id,
    )
    stage2_root = _expected_evidence_root(
        ActionClass.RUNTIME_CLOSURE_ATTESTATION,
        stage2_action_id,
    )
    fixed_records = {
        "STAGE1_ACCEPTANCE": (
            stage1_root / "acceptance.json",
            provenance_sha256["stage1_acceptance_sha256"],
            provenance_byte_counts["stage1_acceptance_byte_count"],
        ),
        "STAGE1_ACTION_BINDING": (
            stage1_root / "action-binding.json",
            provenance_sha256["stage1_action_binding_sha256"],
            provenance_byte_counts["stage1_action_binding_byte_count"],
        ),
        "STAGE1_CANDIDATE": (
            stage1_root / "leaf-candidate.json",
            provenance_sha256["stage1_candidate_sha256"],
            provenance_byte_counts["stage1_candidate_byte_count"],
        ),
        "STAGE2_ACTION": (
            stage2_root / "action.json",
            provenance_sha256["stage2_action_sha256"],
            provenance_byte_counts["stage2_action_byte_count"],
        ),
        "STAGE2_ACTION_BINDING": (
            stage2_root / "action-binding.json",
            provenance_sha256["stage2_action_binding_sha256"],
            provenance_byte_counts["stage2_action_binding_byte_count"],
        ),
        "STAGE2_AUTHENTICODE_VERIFIER": (
            stage2_root / "authenticode-verifier.json",
            provenance_sha256["stage2_authenticode_verifier_sha256"],
            provenance_byte_counts["stage2_authenticode_verifier_byte_count"],
        ),
        "STAGE2_INVOCATION_BINDING": (
            stage2_root / "invocation-binding.json",
            provenance_sha256["stage2_invocation_binding_sha256"],
            provenance_byte_counts["stage2_invocation_binding_byte_count"],
        ),
        "STAGE2_PROCESS_TREE_PROOF": (
            stage2_root / "process-tree-proof.json",
            provenance_sha256["stage2_process_tree_proof_sha256"],
            provenance_byte_counts["stage2_process_tree_proof_byte_count"],
        ),
        "STAGE2_PROBE_SOURCE": (
            PROBE_PATH,
            provenance_sha256["stage2_probe_sha256"],
            provenance_byte_counts["stage2_probe_byte_count"],
        ),
        "STAGE2_SECURITY_PROVIDER_INVENTORY": (
            stage2_root / "security-provider-inventory.json",
            provenance_sha256["stage2_security_provider_inventory_sha256"],
            provenance_byte_counts[
                "stage2_security_provider_inventory_byte_count"
            ],
        ),
        "STAGE2_SUPERVISOR_RUNTIME_IDENTITY": (
            stage2_root / "supervisor-runtime-identity.json",
            provenance_sha256["stage2_measuring_supervisor_runtime_identity"],
            provenance_byte_counts[
                "stage2_measuring_supervisor_runtime_identity_byte_count"
            ],
        ),
        "STAGE2_SUPERVISOR_SOURCE": (
            TRANSPORT_SOURCE_PATH,
            provenance_sha256["stage2_supervisor_source_sha256"],
            provenance_byte_counts["stage2_supervisor_source_byte_count"],
        ),
    }
    evidence_index_sha256, evidence_index_entry_count = _validated_evidence_index(
        value["evidence_index"],
        stage2_evidence_root=stage2_root,
        fixed_records=fixed_records,
        raw_measurements=raw_measurements,
    )
    declared_evidence_index_count = _require_exact_int(
        value["evidence_index_entry_count"],
        minimum=1,
        maximum=MAX_EVIDENCE_INDEX_ENTRIES,
        code="CLOSURE_MANIFEST_EVIDENCE_INDEX_COUNT_INVALID",
    )
    if (
        evidence_index_sha256 != value["evidence_index_sha256"]
        or evidence_index_sha256 != action.accepted_evidence_index_sha256
        or evidence_index_entry_count != declared_evidence_index_count
        or evidence_index_entry_count != action.accepted_evidence_index_entry_count
    ):
        _fail("CLOSURE_MANIFEST_EVIDENCE_INDEX_RECONCILIATION_FAILED")
    activation_pairs = tuple(
        (measurement, raw)
        for measurement, raw in zip(measurements, raw_measurements, strict=True)
        if raw.get("membership_kind")
        in {"ACTIVATION_MANAGED_ASSEMBLY", "ACTIVATION_NATIVE_MODULE"}
    )
    activation_measurements = tuple(pair[0] for pair in activation_pairs)
    all_inventory_payload = _inventory_payload(
        raw_measurements,
        schema_version=CLOSURE_INVENTORY_SCHEMA,
    )
    activation_inventory_payload = _inventory_payload(
        [pair[1] for pair in activation_pairs],
        schema_version=ACTIVATION_INVENTORY_SCHEMA,
    )
    validated_all, all_entry_payloads = _validated_inventory_payload(
        all_inventory_payload,
        activation_only=False,
    )
    validated_activation, activation_entry_payloads = _validated_inventory_payload(
        activation_inventory_payload,
        activation_only=True,
    )
    if (
        validated_all != measurements
        or validated_activation != activation_measurements
        or any(
            payload not in all_entry_payloads for payload in activation_entry_payloads
        )
    ):
        _fail("CLOSURE_MANIFEST_INVENTORY_RECONCILIATION_FAILED")
    activation_binding_sha256 = _sha256(activation_inventory_payload)
    folded_paths = tuple(
        measurement.identity.final_path.casefold() for measurement in measurements
    )
    if folded_paths != tuple(sorted(folded_paths)) or len(set(folded_paths)) != len(
        folded_paths
    ):
        _fail("CLOSURE_MANIFEST_ORDER_OR_DUPLICATE_INVALID")
    identities = tuple(
        (measurement.identity.volume_serial, measurement.identity.file_index)
        for measurement in measurements
    )
    if len(set(identities)) != len(identities):
        _fail("CLOSURE_MANIFEST_DUPLICATE_FILE_IDENTITY")
    aggregate_bytes = sum(
        measurement.identity.byte_count for measurement in measurements
    )
    if aggregate_bytes > MAX_CLOSURE_AGGREGATE_BYTES:
        _fail("CLOSURE_MANIFEST_AGGREGATE_BOUND_EXCEEDED")
    declared_aggregate = _require_exact_int(
        value["aggregate_byte_count"],
        minimum=1,
        maximum=MAX_CLOSURE_AGGREGATE_BYTES,
        code="CLOSURE_MANIFEST_DECLARED_AGGREGATE_INVALID",
    )
    if declared_aggregate != aggregate_bytes:
        _fail("CLOSURE_MANIFEST_DECLARED_AGGREGATE_MISMATCH")
    activation_native_count = sum(
        1
        for raw in raw_measurements
        if raw.get("membership_kind") == "ACTIVATION_NATIVE_MODULE"
    )
    activation_managed_count = sum(
        1
        for raw in raw_measurements
        if raw.get("membership_kind") == "ACTIVATION_MANAGED_ASSEMBLY"
    )
    startup_resource_count = sum(
        1
        for raw in raw_measurements
        if raw.get("membership_kind") == "STARTUP_RESOURCE"
    )
    security_provider_count = sum(
        1
        for raw in raw_measurements
        if raw.get("provider_kind") != "NOT_SECURITY_PROVIDER"
    )
    for key, derived, minimum in (
        ("activation_native_count", activation_native_count, 1),
        ("activation_managed_count", activation_managed_count, 1),
        ("startup_resource_count", startup_resource_count, 1),
        ("security_provider_count", security_provider_count, 1),
    ):
        declared = _require_exact_int(
            value[key],
            minimum=minimum,
            maximum=MAX_CLOSURE_FILES,
            code="CLOSURE_MANIFEST_PARTITION_COUNT_INVALID",
        )
        if declared != derived:
            _fail("CLOSURE_MANIFEST_PARTITION_COUNT_MISMATCH")
    role_counts_value = value["role_counts"]
    if type(role_counts_value) is not dict:
        _fail("CLOSURE_MANIFEST_ROLE_COUNTS_INVALID")
    _require_exact_keys(
        role_counts_value,
        CLOSURE_ROLES,
        code="CLOSURE_MANIFEST_ROLE_COUNT_KEYS_INVALID",
    )
    derived_role_counts = {
        role: sum(1 for raw in raw_measurements if role in raw.get("roles", []))
        for role in CLOSURE_ROLES
    }
    for role, derived in derived_role_counts.items():
        declared = _require_exact_int(
            role_counts_value[role],
            minimum=0,
            maximum=MAX_CLOSURE_FILES,
            code="CLOSURE_MANIFEST_ROLE_COUNT_INVALID",
        )
        if declared != derived:
            _fail("CLOSURE_MANIFEST_ROLE_COUNT_MISMATCH")
    mandatory_minimums = {
        "AMSI_MODULE": 1,
        "CLR_RUNTIME": 1,
        "DOTNET_CONFIGURATION": 1,
        "FILE_BACKED_MANAGED_ASSEMBLY": 1,
        "HOST_EXECUTABLE": 1,
        "LOADED_NATIVE_MODULE": 1,
        "POWERSHELL_CONFIGURATION": 1,
        "POWERSHELL_ENGINE_ASSEMBLY": 1,
        "POWERSHELL_FORMAT_RESOURCE": 1,
        "POWERSHELL_TYPE_RESOURCE": 1,
        "WINDOWS_LOADER": 1,
    }
    if any(
        derived_role_counts[role] < minimum
        for role, minimum in mandatory_minimums.items()
    ):
        _fail("CLOSURE_MANIFEST_MANDATORY_ROLE_MISSING")
    host_matches = tuple(
        (measurement, raw)
        for measurement, raw in zip(measurements, raw_measurements, strict=True)
        if (
            measurement.identity.final_path == str(action.host_path)
        )
    )
    host_class_count = sum(
        1 for raw in raw_measurements if "HOST_EXECUTABLE" in raw.get("roles", [])
    )
    if (
        len(host_matches) != 1
        or host_matches[0][0].sha256 != action.host_sha256
        or "HOST_EXECUTABLE" not in host_matches[0][1].get("roles", [])
        or host_class_count != 1
    ):
        _fail("CLOSURE_MANIFEST_HOST_MEASUREMENT_MISSING")
    return AcceptedClosure(
        all_measurements=measurements,
        activation_measurements=activation_measurements,
        all_inventory_payload=all_inventory_payload,
        activation_inventory_payload=activation_inventory_payload,
        activation_binding_sha256=activation_binding_sha256,
        evidence_index_sha256=evidence_index_sha256,
        evidence_index_entry_count=evidence_index_entry_count,
    )


def _validated_closure_measurement_tuple(
    value: object,
) -> tuple[FileMeasurement, ...]:
    if type(value) is not tuple or not 1 <= len(value) <= MAX_CLOSURE_FILES:
        _fail("ATOMIC_LAUNCH_CLOSURE_COUNT_INVALID")
    measurements: list[FileMeasurement] = []
    for item in value:
        if type(item) is not FileMeasurement or type(item.identity) is not FileIdentity:
            _fail("ATOMIC_LAUNCH_CLOSURE_MEASUREMENT_INVALID")
        identity = item.identity
        path = _pure_path(
            identity.final_path,
            code="ATOMIC_LAUNCH_CLOSURE_PATH_INVALID",
        )
        _closure_root_class(path)
        if (
            type(identity.volume_serial) is not int
            or not 0 <= identity.volume_serial <= 0xFFFFFFFF
            or type(identity.file_index) is not int
            or not 0 <= identity.file_index <= 0xFFFFFFFFFFFFFFFF
            or type(identity.byte_count) is not int
            or not 1 <= identity.byte_count <= MAX_LEAF_BYTES
            or type(identity.link_count) is not int
            or not 1 <= identity.link_count <= 0xFFFFFFFF
            or type(identity.attributes) is not int
            or not 0 <= identity.attributes <= 0xFFFFFFFF
            or identity.attributes & 0x10
            or identity.attributes & 0x400
            or type(identity.file_type) is not int
            or identity.file_type != 1
            or _require_sha256(
                item.sha256,
                code="ATOMIC_LAUNCH_CLOSURE_SHA256_INVALID",
            )
            != item.sha256
        ):
            _fail("ATOMIC_LAUNCH_CLOSURE_MEASUREMENT_INVALID")
        measurements.append(item)
    result = tuple(measurements)
    folded_paths = tuple(
        measurement.identity.final_path.casefold() for measurement in result
    )
    if folded_paths != tuple(sorted(folded_paths)) or len(set(folded_paths)) != len(
        folded_paths
    ):
        _fail("ATOMIC_LAUNCH_CLOSURE_ORDER_OR_DUPLICATE_INVALID")
    identities = tuple(
        (measurement.identity.volume_serial, measurement.identity.file_index)
        for measurement in result
    )
    if len(set(identities)) != len(identities):
        _fail("ATOMIC_LAUNCH_CLOSURE_DUPLICATE_IDENTITY")
    if sum(measurement.identity.byte_count for measurement in result) > (
        MAX_CLOSURE_AGGREGATE_BYTES
    ):
        _fail("ATOMIC_LAUNCH_CLOSURE_AGGREGATE_BOUND_EXCEEDED")
    return result


def _build_stage3_launch_request(
    action: Stage3Action,
    *,
    accepted_closure_manifest_payload: bytes,
    accepted_closure_acceptance_payload: bytes,
    started_monotonic: float,
) -> AtomicLaunchRequest:
    _require_live_transport()
    if type(action) is not Stage3Action:
        _fail("STAGE3_ACTION_TYPE_INVALID")
    now = time.monotonic()
    if (
        type(started_monotonic) is not float
        or not math.isfinite(started_monotonic)
        or started_monotonic > now
        or now - started_monotonic > (action.deadline_milliseconds / 1_000)
    ):
        _fail("STAGE3_START_TIME_INVALID")
    closure_contract = _accepted_closure_measurements(
        accepted_closure_manifest_payload,
        accepted_closure_acceptance_payload,
        action=action,
    )
    deadline = started_monotonic + (action.deadline_milliseconds / 1_000)
    if not math.isfinite(deadline) or deadline <= now:
        _fail("STAGE3_DEADLINE_INVALID")
    return AtomicLaunchRequest(
        action_id=action.action_id,
        stage3_action_binding_sha256=_stage3_action_binding_sha256(action),
        accepted_closure_manifest_sha256=(
            action.accepted_closure_manifest_sha256
        ),
        accepted_closure_acceptance_sha256=(
            action.accepted_closure_acceptance_sha256
        ),
        accepted_evidence_index_sha256=closure_contract.evidence_index_sha256,
        accepted_evidence_index_entry_count=(
            closure_contract.evidence_index_entry_count
        ),
        closure_measurements=closure_contract.all_measurements,
        activation_measurements=closure_contract.activation_measurements,
        expected_closure_inventory_payload=closure_contract.all_inventory_payload,
        expected_activation_inventory_payload=(
            closure_contract.activation_inventory_payload
        ),
        expected_activation_binding_sha256=(
            closure_contract.activation_binding_sha256
        ),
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
        started_monotonic=started_monotonic,
        deadline_monotonic=deadline,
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


def _stage3_external_pass_finalization(
    action: Stage3Action,
    *,
    request: AtomicLaunchRequest,
    launch: AtomicLaunchResult,
    accepted_closure_manifest_payload: bytes,
    accepted_closure_acceptance_payload: bytes,
    publisher: CandidatePublisher,
) -> ActionOutcome:
    """Own final PASS externally; controller output is necessarily nonterminal."""

    _require_live_transport()
    if type(action) is not Stage3Action:
        _fail("STAGE3_ACTION_TYPE_INVALID")
    if type(request) is not AtomicLaunchRequest:
        _fail("STAGE3_LAUNCH_REQUEST_TYPE_INVALID")
    if type(launch) is not AtomicLaunchResult:
        _fail("STAGE3_LAUNCH_RESULT_TYPE_INVALID")
    _require_deadline_open(
        request.deadline_monotonic,
        code="STAGE3_DEADLINE_EXPIRED_BEFORE_FINALIZATION",
    )
    expected_action_binding = _stage3_action_binding_sha256(action)
    if (
        request.action_id != action.action_id
        or request.stage3_action_binding_sha256 != expected_action_binding
        or request.accepted_closure_manifest_sha256
        != action.accepted_closure_manifest_sha256
        or request.accepted_closure_acceptance_sha256
        != action.accepted_closure_acceptance_sha256
        or request.accepted_evidence_index_sha256
        != action.accepted_evidence_index_sha256
        or request.accepted_evidence_index_entry_count
        != action.accepted_evidence_index_entry_count
        or request.application_path != str(action.host_path)
        or request.application_sha256 != action.host_sha256
        or request.controller_path != str(action.controller_path)
        or request.controller_sha256 != action.controller_sha256
        or request.arguments != action.arguments
        or request.fixture_root != str(action.fixture_root)
        or request.evidence_root != str(action.evidence_root)
        or request.working_directory != str(action.working_directory)
        or request.temporary_root != str(action.temporary_root)
        or request.environment != action.environment_allowlist
        or request.expected_controller_status != action.expected_controller_status
        or request.deadline_milliseconds != action.deadline_milliseconds
        or type(request.started_monotonic) is not float
        or not math.isfinite(request.started_monotonic)
        or type(request.deadline_monotonic) is not float
        or not math.isfinite(request.deadline_monotonic)
        or request.deadline_monotonic
        != request.started_monotonic + (action.deadline_milliseconds / 1_000)
        or request.maximum_capture_bytes != action.maximum_capture_bytes
        or request.application_name_protocol != action.application_name_protocol
        or request.environment_policy != action.environment_policy
        or request.job_active_process_limit != action.job_active_process_limit
        or request.job_limit_flags != action.job_limit_flags
        or request.atomic_job_assignment_protocol
        != action.atomic_job_assignment_protocol
        or request.inherited_handle_policy != action.inherited_handle_policy
        or request.deadline_protocol != action.deadline_protocol
        or request.capture_protocol != action.capture_protocol
        or request.breakaway_policy != action.breakaway_policy
        or request.parent_loss_policy != action.parent_loss_policy
        or request.expected_final_process_tree_status
        != action.expected_final_process_tree_status
        or request.terminal_commit_protocol != action.terminal_commit_protocol
        or request.expected_external_terminal_schema
        != action.expected_external_terminal_schema
        or request.expected_external_terminal_status
        != action.expected_external_terminal_status
        or request.expected_external_terminal
        is not action.expected_external_terminal
        or request.expected_external_success is not action.expected_external_success
        or request.expected_rule2_satisfied is not action.expected_rule2_satisfied
    ):
        _fail("STAGE3_REQUEST_ACTION_BINDING_MISMATCH")
    if not launch.proves_exact_single_process_exit():
        _fail("STAGE3_ATOMIC_JOB_PROOF_INCOMPLETE")
    expected_closure = _accepted_closure_measurements(
        accepted_closure_manifest_payload,
        accepted_closure_acceptance_payload,
        action=action,
    )
    _require_deadline_open(
        request.deadline_monotonic,
        code="STAGE3_DEADLINE_EXPIRED_DURING_CLOSURE_VALIDATION",
    )
    if (
        request.closure_measurements != expected_closure.all_measurements
        or request.activation_measurements
        != expected_closure.activation_measurements
        or request.expected_closure_inventory_payload
        != expected_closure.all_inventory_payload
        or request.expected_activation_inventory_payload
        != expected_closure.activation_inventory_payload
        or request.expected_activation_binding_sha256
        != expected_closure.activation_binding_sha256
        or request.accepted_evidence_index_sha256
        != expected_closure.evidence_index_sha256
        or request.accepted_evidence_index_entry_count
        != expected_closure.evidence_index_entry_count
    ):
        _fail("STAGE3_REQUEST_CLOSURE_BINDING_MISMATCH")
    if launch.invocation_binding_sha256 != _invocation_binding_sha256(request):
        _fail("STAGE3_INVOCATION_BINDING_MISMATCH")
    if (
        launch.stderr
        or len(launch.stdout) + len(launch.stderr) > request.maximum_capture_bytes
    ):
        _fail("STAGE3_STDERR_NOT_EMPTY")
    observed_activation, _observed_entry_payloads = _validated_inventory_payload(
        launch.observed_activation_inventory_payload,
        activation_only=True,
    )
    observed_activation_binding = _sha256(
        launch.observed_activation_inventory_payload
    )
    if (
        launch.closure_measurements_before != expected_closure.all_measurements
        or launch.activation_closure_measurements
        != expected_closure.activation_measurements
        or launch.closure_measurements_after != expected_closure.all_measurements
        or observed_activation != expected_closure.activation_measurements
        or launch.observed_activation_inventory_payload
        != expected_closure.activation_inventory_payload
        or observed_activation_binding
        != expected_closure.activation_binding_sha256
    ):
        _fail("STAGE3_CLOSURE_RECONCILIATION_FAILED")
    controller_before = launch.controller_measurement_before
    if (
        type(controller_before) is not FileMeasurement
        or controller_before != launch.controller_measurement_after
        or controller_before.identity.final_path != str(action.controller_path)
        or controller_before.sha256 != action.controller_sha256
    ):
        _fail("STAGE3_CONTROLLER_IDENTITY_RECONCILIATION_FAILED")
    application_before = launch.application_measurement_before
    if (
        type(application_before) is not FileMeasurement
        or application_before != launch.application_measurement_after
        or application_before.identity.final_path != str(action.host_path)
        or application_before.sha256 != action.host_sha256
        or application_before not in expected_closure.all_measurements
    ):
        _fail("STAGE3_APPLICATION_IDENTITY_RECONCILIATION_FAILED")
    controller = _validate_controller_nonterminal(
        launch.stdout,
        action_id=action.action_id,
    )
    _require_deadline_open(
        request.deadline_monotonic,
        code="STAGE3_DEADLINE_EXPIRED_DURING_OUTPUT_VALIDATION",
    )
    elapsed_milliseconds = int(
        max(0.0, time.monotonic() - request.started_monotonic) * 1_000
    )
    if elapsed_milliseconds > request.deadline_milliseconds:
        _fail("STAGE3_DEADLINE_EXPIRED_BEFORE_TERMINAL")
    terminal: dict[str, object] = {
        "accepted_closure_acceptance_sha256": (
            action.accepted_closure_acceptance_sha256
        ),
        "accepted_closure_manifest_sha256": action.accepted_closure_manifest_sha256,
        "accepted_closure_inventory_sha256": _sha256(
            expected_closure.all_inventory_payload
        ),
        "accepted_evidence_index_entry_count": (
            expected_closure.evidence_index_entry_count
        ),
        "accepted_evidence_index_sha256": expected_closure.evidence_index_sha256,
        "accepted_activation_inventory_sha256": (
            expected_closure.activation_binding_sha256
        ),
        "action_class": action.action_class.value,
        "action_id": action.action_id,
        "capture_evidence": {
            "capture_status": launch.capture_status,
            "maximum_capture_bytes": request.maximum_capture_bytes,
            "stderr_byte_count": len(launch.stderr),
            "stdout_byte_count": len(launch.stdout),
        },
        "controller_observation": {
            "byte_count": len(launch.stdout),
            "controller_file_sha256": controller_before.sha256,
            "sha256": _sha256(launch.stdout),
            "status": controller["status"],
            "terminal": controller["terminal"],
        },
        "controller_record": controller,
        "closure_reconciliation": {
            "accepted_file_count": len(expected_closure.all_measurements),
            "before_after_match": (
                launch.closure_measurements_before
                == launch.closure_measurements_after
            ),
            "before_matches_accepted": (
                launch.closure_measurements_before
                == expected_closure.all_measurements
            ),
            "observed_after_file_count": len(launch.closure_measurements_after),
            "observed_before_file_count": len(launch.closure_measurements_before),
            "after_matches_accepted": (
                launch.closure_measurements_after
                == expected_closure.all_measurements
            ),
            "status": "EXACT_ACCEPTED_SET_BEFORE_AND_AFTER",
        },
        "deadline_evidence": {
            "deadline_milliseconds": request.deadline_milliseconds,
            "deadline_monotonic_hex": request.deadline_monotonic.hex(),
            "deadline_protocol": request.deadline_protocol,
            "enforcement": (
                "COOPERATIVE_BETWEEN_BOUNDED_OPERATIONS_WITH_FINAL_"
                "PUBLISHER_PRECOMMIT_CHECK"
            ),
            "post_commit_invalidating_checks": False,
            "prepublication_elapsed_milliseconds": elapsed_milliseconds,
            "started_monotonic_hex": request.started_monotonic.hex(),
            "terminal_commit_is_final_linearization": True,
            "terminal_commit_protocol": request.terminal_commit_protocol,
        },
        "execution_contract": {
            "application_name_protocol": request.application_name_protocol,
            "application_path": request.application_path,
            "application_sha256": request.application_sha256,
            "arguments": list(request.arguments),
            "atomic_job_assignment_protocol": (
                request.atomic_job_assignment_protocol
            ),
            "breakaway_policy": request.breakaway_policy,
            "capture_protocol": request.capture_protocol,
            "controller_path": request.controller_path,
            "controller_sha256": request.controller_sha256,
            "deadline_protocol": request.deadline_protocol,
            "environment": [list(pair) for pair in request.environment],
            "environment_policy": request.environment_policy,
            "evidence_root": request.evidence_root,
            "expected_controller_status": request.expected_controller_status,
            "expected_final_process_tree_status": (
                request.expected_final_process_tree_status
            ),
            "fixture_root": request.fixture_root,
            "inherited_handle_policy": request.inherited_handle_policy,
            "job_active_process_limit": request.job_active_process_limit,
            "job_limit_flags": request.job_limit_flags,
            "parent_loss_policy": request.parent_loss_policy,
            "temporary_root": request.temporary_root,
            "terminal_commit_protocol": request.terminal_commit_protocol,
            "working_directory": request.working_directory,
        },
        "invocation_binding_sha256": launch.invocation_binding_sha256,
        "external_pass_owner": "PYTHON_IN_PROCESS_SUPERVISOR_ONLY",
        "network_contact": "NO_NETWORK_CAPABLE_PROVIDER_CALLED",
        "process_tree_evidence": {
            "application_identity_confirmed": launch.application_identity_confirmed,
            "activation_snapshot_independently_proved": (
                launch.activation_snapshot_independently_proved
            ),
            "accepted_activation_file_count": len(
                expected_closure.activation_measurements
            ),
            "activation_binding_sha256": observed_activation_binding,
            "activation_snapshot_status": launch.activation_snapshot_status,
            "active_process_limit": request.job_active_process_limit,
            "active_processes_after": launch.active_processes_after,
            "atomic_job_assignment_protocol": (
                request.atomic_job_assignment_protocol
            ),
            "atomic_assignment_configured": launch.atomic_assignment_configured,
            "controller_identity_confirmed": (
                launch.controller_identity_confirmed
            ),
            "exit_code": launch.exit_code,
            "final_empty_confirmed": launch.final_empty_confirmed,
            "inherited_handle_policy": request.inherited_handle_policy,
            "inherited_handle_policy_confirmed": (
                launch.inherited_handle_policy_confirmed
            ),
            "job_created": launch.job_created,
            "job_limit_flags": request.job_limit_flags,
            "job_limits_confirmed": launch.job_limits_confirmed,
            "job_membership_confirmed": launch.job_membership_confirmed,
            "native_release_complete": launch.native_release_complete,
            "observed_activation_file_count": len(observed_activation),
            "process_tree_status": launch.process_tree_status,
            "project_directory_chain_non_reparse_confirmed": (
                launch.project_directory_chain_non_reparse_confirmed
            ),
            "termination_reason": launch.termination_reason,
            "total_processes": launch.total_processes,
            "unexpected_closure_entries": launch.unexpected_closure_entries,
        },
        "rule2_satisfied": action.expected_rule2_satisfied,
        "schema_version": action.expected_external_terminal_schema,
        "stage3_action_binding_sha256": expected_action_binding,
        "status": action.expected_external_terminal_status,
        "success": action.expected_external_success,
        "terminal": action.expected_external_terminal,
        "terminal_commit_is_final_linearization": True,
        "terminal_commit_protocol": request.terminal_commit_protocol,
        "tier1_authority": "NONE",
    }
    terminal.update(REDUCED_ASSURANCE)
    terminal["process_tree_containment"] = "WINDOWS_JOB_OBJECT_ENFORCED"
    _require_deadline_open(
        request.deadline_monotonic,
        code="STAGE3_DEADLINE_EXPIRED_BEFORE_TERMINAL_SERIALIZATION",
    )
    terminal_payload = _canonical_json_bytes(
        terminal,
        maximum=action.maximum_evidence_bytes,
    )
    _require_deadline_open(
        request.deadline_monotonic,
        code="STAGE3_DEADLINE_EXPIRED_BEFORE_TERMINAL_PUBLISH",
    )
    terminal_reference = publisher.commit_terminal_once(
        path=action.evidence_root / "terminal.json",
        payload=terminal_payload,
        maximum_bytes=action.maximum_evidence_bytes,
        deadline_monotonic=request.deadline_monotonic,
    )
    return ActionOutcome(record=terminal, references=(terminal_reference,))


def _parse_pe_metadata(payload: bytes) -> PeMetadata:
    if len(payload) < 64 or payload[:2] != b"MZ":
        _fail("PE_DOS_HEADER_INVALID")
    pe_offset = struct.unpack_from("<I", payload, 0x3C)[0]
    if (
        pe_offset < 64
        or pe_offset + 24 > len(payload)
        or payload[pe_offset : pe_offset + 4] != b"PE\0\0"
    ):
        _fail("PE_SIGNATURE_INVALID")
    coff_offset = pe_offset + 4
    (
        machine,
        _sections,
        timestamp,
        _symbols,
        _symbol_count,
        optional_size,
        _characteristics,
    ) = struct.unpack_from("<HHIIIHH", payload, coff_offset)
    optional_offset = coff_offset + 20
    if optional_size < 112 or optional_offset + optional_size > len(payload):
        _fail("PE_OPTIONAL_HEADER_INVALID")
    magic = struct.unpack_from("<H", payload, optional_offset)[0]
    if magic == 0x20B:
        architecture = "AMD64" if machine == 0x8664 else "UNEXPECTED"
        directory_count_offset = 108
        directory_offset = 112
    elif magic == 0x10B:
        architecture = "I386" if machine == 0x014C else "UNEXPECTED"
        directory_count_offset = 92
        directory_offset = 96
    else:
        _fail("PE_OPTIONAL_MAGIC_INVALID")
    major_image, minor_image, major_subsystem, minor_subsystem = struct.unpack_from(
        "<HHHH",
        payload,
        optional_offset + 44,
    )
    subsystem = struct.unpack_from("<H", payload, optional_offset + 68)[0]
    directory_count = struct.unpack_from(
        "<I",
        payload,
        optional_offset + directory_count_offset,
    )[0]
    certificate_offset = 0
    certificate_size = 0
    if directory_count > 4 and directory_offset + 40 <= optional_size:
        certificate_offset, certificate_size = struct.unpack_from(
            "<II",
            payload,
            optional_offset + directory_offset + 32,
        )
    if certificate_offset == 0 and certificate_size == 0:
        signature = "EMBEDDED_SIGNATURE_TABLE_ABSENT"
    elif (
        certificate_offset < 1
        or certificate_size < 8
        or certificate_offset > len(payload)
        or certificate_size > len(payload) - certificate_offset
    ):
        _fail("PE_EMBEDDED_SIGNATURE_TABLE_INVALID")
    else:
        signature = "EMBEDDED_SIGNATURE_TABLE_PRESENT_NOT_AUTHENTICATED"
    return PeMetadata(
        architecture=architecture,
        coff_machine=machine,
        coff_timestamp=timestamp,
        optional_header_magic=magic,
        image_version=f"{major_image}.{minor_image}",
        subsystem_version=f"{major_subsystem}.{minor_subsystem}",
        subsystem=subsystem,
        embedded_signature_disposition=signature,
        embedded_signature_bytes=certificate_size,
    )


def _quote_windows_argument(value: str) -> str:
    if "\x00" in value or any(ord(character) < 32 for character in value):
        _fail("LAUNCH_ARGUMENT_INVALID")
    if value and not any(character in " \t\"" for character in value):
        return value
    result = ['"']
    backslashes = 0
    for character in value:
        if character == "\\":
            backslashes += 1
        elif character == '"':
            result.append("\\" * ((backslashes * 2) + 1))
            result.append('"')
            backslashes = 0
        else:
            result.append("\\" * backslashes)
            result.append(character)
            backslashes = 0
    result.append("\\" * (backslashes * 2))
    result.append('"')
    return "".join(result)


def _command_line(application: str, arguments: Sequence[str]) -> str:
    values = (application, *arguments)
    if any(type(value) is not str or not value for value in values):
        _fail("LAUNCH_ARGUMENT_INVALID")
    if sum(len(value) for value in values) > MAX_ARGUMENT_CHARACTERS:
        _fail("LAUNCH_ARGUMENT_BOUND_REFUSED")
    command = " ".join(_quote_windows_argument(value) for value in values)
    if len(command) > 32_760:
        _fail("LAUNCH_COMMAND_LINE_BOUND_REFUSED")
    return command


def _explicit_environment(entries: Sequence[tuple[str, str]]) -> str:
    seen: set[str] = set()
    ordered: list[tuple[str, str]] = []
    for item in entries:
        if type(item) is not tuple or len(item) != 2:
            _fail("LAUNCH_ENVIRONMENT_INVALID")
        name, value = item
        if (
            type(name) is not str
            or type(value) is not str
            or not name
            or "=" in name
            or "\x00" in name
            or "\x00" in value
            or name.casefold() in {"path", "pathext", "psmodulepath"}
        ):
            _fail("LAUNCH_ENVIRONMENT_INVALID")
        folded = name.casefold()
        if folded in seen:
            _fail("LAUNCH_ENVIRONMENT_DUPLICATE")
        seen.add(folded)
        ordered.append((name, value))
    ordered.sort(key=lambda pair: pair[0].casefold())
    block = "\0".join(f"{name}={value}" for name, value in ordered) + "\0\0"
    if len(block) > MAX_ENVIRONMENT_CHARACTERS:
        _fail("LAUNCH_ENVIRONMENT_BOUND_REFUSED")
    return block


class _CaptureBudget:
    """One aggregate retained-byte bound shared by both output streams."""

    def __init__(self, limit: int) -> None:
        self._limit = limit
        self._retained = 0
        self._observed = 0
        self.exceeded = False
        self._lock = threading.Lock()

    def retain(self, payload: bytes) -> bytes:
        with self._lock:
            self._observed += len(payload)
            remaining = max(0, self._limit - self._retained)
            retained = payload[:remaining]
            self._retained += len(retained)
            if self._observed > self._limit:
                self.exceeded = True
            return retained


class _CaptureBuffer:
    def __init__(self, budget: _CaptureBudget) -> None:
        self._budget = budget
        self._buffer = bytearray()
        self.failed = False
        self._lock = threading.Lock()

    def add(self, payload: bytes) -> None:
        retained = self._budget.retain(payload)
        with self._lock:
            self._buffer.extend(retained)

    def bytes(self) -> bytes:
        with self._lock:
            return bytes(self._buffer)


class _WindowsBindings:
    """Lazy Win32 declarations; constructing this object loads native bindings."""

    def __init__(self) -> None:
        _require_live_transport()
        import ctypes
        from ctypes import wintypes

        self.ctypes = ctypes
        self.wintypes = wintypes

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
            _fields_ = [
                ("StartupInfo", StartupInfoW),
                ("lpAttributeList", wintypes.LPVOID),
            ]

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

        self.SecurityAttributes = SecurityAttributes
        self.StartupInfoExW = StartupInfoExW
        self.ProcessInformation = ProcessInformation
        self.ByHandleFileInformation = ByHandleFileInformation
        self.ExtendedLimits = ExtendedLimits
        self.Accounting = Accounting

        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        self.kernel32 = kernel32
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
        kernel32.GetFinalPathNameByHandleW.argtypes = [
            wintypes.HANDLE,
            wintypes.LPWSTR,
            wintypes.DWORD,
            wintypes.DWORD,
        ]
        kernel32.GetFinalPathNameByHandleW.restype = wintypes.DWORD
        kernel32.GetFileType.argtypes = [wintypes.HANDLE]
        kernel32.GetFileType.restype = wintypes.DWORD
        kernel32.SetFilePointerEx.argtypes = [
            wintypes.HANDLE,
            ctypes.c_longlong,
            ctypes.POINTER(ctypes.c_longlong),
            wintypes.DWORD,
        ]
        kernel32.SetFilePointerEx.restype = wintypes.BOOL
        kernel32.ReadFile.argtypes = [
            wintypes.HANDLE,
            wintypes.LPVOID,
            wintypes.DWORD,
            ctypes.POINTER(wintypes.DWORD),
            wintypes.LPVOID,
        ]
        kernel32.ReadFile.restype = wintypes.BOOL
        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel32.CloseHandle.restype = wintypes.BOOL
        kernel32.CreateJobObjectW.argtypes = [wintypes.LPVOID, wintypes.LPCWSTR]
        kernel32.CreateJobObjectW.restype = wintypes.HANDLE
        kernel32.SetInformationJobObject.argtypes = [
            wintypes.HANDLE,
            ctypes.c_int,
            wintypes.LPVOID,
            wintypes.DWORD,
        ]
        kernel32.SetInformationJobObject.restype = wintypes.BOOL
        kernel32.QueryInformationJobObject.argtypes = [
            wintypes.HANDLE,
            ctypes.c_int,
            wintypes.LPVOID,
            wintypes.DWORD,
            wintypes.LPVOID,
        ]
        kernel32.QueryInformationJobObject.restype = wintypes.BOOL
        kernel32.IsProcessInJob.argtypes = [
            wintypes.HANDLE,
            wintypes.HANDLE,
            ctypes.POINTER(wintypes.BOOL),
        ]
        kernel32.IsProcessInJob.restype = wintypes.BOOL
        kernel32.TerminateJobObject.argtypes = [wintypes.HANDLE, wintypes.UINT]
        kernel32.TerminateJobObject.restype = wintypes.BOOL
        kernel32.CreatePipe.argtypes = [
            ctypes.POINTER(wintypes.HANDLE),
            ctypes.POINTER(wintypes.HANDLE),
            ctypes.POINTER(SecurityAttributes),
            wintypes.DWORD,
        ]
        kernel32.CreatePipe.restype = wintypes.BOOL
        kernel32.SetHandleInformation.argtypes = [
            wintypes.HANDLE,
            wintypes.DWORD,
            wintypes.DWORD,
        ]
        kernel32.SetHandleInformation.restype = wintypes.BOOL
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
        kernel32.GetExitCodeProcess.argtypes = [
            wintypes.HANDLE,
            ctypes.POINTER(wintypes.DWORD),
        ]
        kernel32.GetExitCodeProcess.restype = wintypes.BOOL


class _WindowsRetainedLeaf:
    def __init__(
        self,
        bindings: _WindowsBindings,
        handle: object,
        expected_path: PureWindowsPath,
        maximum_bytes: int,
        deadline_monotonic: float,
    ) -> None:
        self._bindings = bindings
        self._handle = handle
        self._expected_path = expected_path
        self._maximum_bytes = maximum_bytes
        self._deadline_monotonic = deadline_monotonic
        self._closed = False

    def _identity(self) -> FileIdentity:
        if self._closed:
            _fail("RETAINED_LEAF_ALREADY_CLOSED")
        b = self._bindings
        information = b.ByHandleFileInformation()
        if not b.kernel32.GetFileInformationByHandle(
            self._handle,
            b.ctypes.byref(information),
        ):
            _fail("RETAINED_LEAF_IDENTITY_FAILED")
        attributes = int(information.dwFileAttributes)
        if attributes & 0x10 or attributes & 0x400:
            _fail("RETAINED_LEAF_TYPE_REFUSED")
        file_type = int(b.kernel32.GetFileType(self._handle))
        if file_type != 1:
            _fail("RETAINED_LEAF_NOT_DISK_FILE")
        buffer = b.ctypes.create_unicode_buffer(32_768)
        copied = int(
            b.kernel32.GetFinalPathNameByHandleW(
                self._handle,
                buffer,
                len(buffer),
                0,
            )
        )
        if copied < 1 or copied >= len(buffer):
            _fail("RETAINED_LEAF_FINAL_PATH_FAILED")
        final_path = buffer.value
        if final_path.startswith("\\\\?\\UNC\\"):
            _fail("RETAINED_LEAF_UNC_REFUSED")
        if final_path.startswith("\\\\?\\"):
            final_path = final_path[4:]
        if final_path != str(self._expected_path):
            _fail("RETAINED_LEAF_FINAL_PATH_MISMATCH")
        byte_count = (int(information.nFileSizeHigh) << 32) | int(
            information.nFileSizeLow
        )
        file_index = (int(information.nFileIndexHigh) << 32) | int(
            information.nFileIndexLow
        )
        return FileIdentity(
            final_path=final_path,
            volume_serial=int(information.dwVolumeSerialNumber),
            file_index=file_index,
            byte_count=byte_count,
            link_count=int(information.nNumberOfLinks),
            attributes=attributes,
            file_type=file_type,
        )

    def _measure_file(self) -> tuple[FileMeasurement, bytes]:
        if time.monotonic() >= self._deadline_monotonic:
            _fail("RETAINED_LEAF_DEADLINE_EXPIRED")
        before = self._identity()
        if before.byte_count < 1 or before.byte_count > self._maximum_bytes:
            _fail("RETAINED_LEAF_SIZE_REFUSED")
        b = self._bindings
        new_position = b.ctypes.c_longlong()
        if not b.kernel32.SetFilePointerEx(
            self._handle,
            0,
            b.ctypes.byref(new_position),
            0,
        ) or new_position.value != 0:
            _fail("RETAINED_LEAF_SEEK_FAILED")
        payload = bytearray()
        algorithm = hashlib.sha256()
        while True:
            if time.monotonic() >= self._deadline_monotonic:
                _fail("RETAINED_LEAF_DEADLINE_EXPIRED")
            buffer = b.ctypes.create_string_buffer(65_536)
            count = b.wintypes.DWORD()
            if not b.kernel32.ReadFile(
                self._handle,
                buffer,
                len(buffer),
                b.ctypes.byref(count),
                None,
            ):
                _fail("RETAINED_LEAF_READ_FAILED")
            if count.value == 0:
                break
            chunk = buffer.raw[: count.value]
            if len(payload) + len(chunk) > self._maximum_bytes:
                _fail("RETAINED_LEAF_SIZE_REFUSED")
            payload.extend(chunk)
            algorithm.update(chunk)
        after = self._identity()
        if before != after or len(payload) != before.byte_count:
            _fail("RETAINED_LEAF_CHANGED_DURING_READ")
        return (
            FileMeasurement(
                identity=after,
                sha256=algorithm.hexdigest().upper(),
            ),
            bytes(payload),
        )

    def measure_file(self) -> FileMeasurement:
        measurement, _payload = self._measure_file()
        return measurement

    def measure(self) -> LeafMeasurement:
        measurement, payload = self._measure_file()
        return LeafMeasurement(
            identity=measurement.identity,
            sha256=measurement.sha256,
            pe=_parse_pe_metadata(payload),
        )

    def close(self) -> None:
        if self._closed:
            _fail("RETAINED_LEAF_DOUBLE_CLOSE")
        self._closed = True
        if not self._bindings.kernel32.CloseHandle(self._handle):
            _fail("RETAINED_LEAF_CLOSE_FAILED")


class WindowsNativeTransport(ExactLeafReader, AtomicJobLauncher):
    """Dormant native source for exact reads and one-process atomic Jobs.

    Construction is unconditionally refused in this freeze.  A later reviewed
    source change must first bind the measuring-supervisor runtime identity.
    """

    def __init__(self) -> None:
        _require_live_transport()
        self._bindings = _WindowsBindings()

    def open_exact_leaf(
        self,
        *,
        path: PureWindowsPath,
        maximum_bytes: int,
        deadline_monotonic: float,
    ) -> RetainedLeaf:
        if str(path) != str(WINDOWS_POWERSHELL_HOST):
            _fail("NATIVE_LEAF_PATH_NOT_EXACT")
        return self._open_native_file(
            path=path,
            maximum_bytes=maximum_bytes,
            deadline_monotonic=deadline_monotonic,
        )

    def _open_native_file(
        self,
        *,
        path: PureWindowsPath,
        maximum_bytes: int,
        deadline_monotonic: float,
    ) -> _WindowsRetainedLeaf:
        if (
            type(path) is not PureWindowsPath
            or not path.is_absolute()
            or path.drive != "C:"
            or any(part in {".", ".."} for part in path.parts)
        ):
            _fail("NATIVE_LEAF_PATH_NOT_EXACT")
        if type(maximum_bytes) is not int or not 1 <= maximum_bytes <= MAX_LEAF_BYTES:
            _fail("NATIVE_LEAF_BOUND_INVALID")
        now = time.monotonic()
        if (
            type(deadline_monotonic) is not float
            or not math.isfinite(deadline_monotonic)
            or deadline_monotonic <= now
            or deadline_monotonic - now > (MAX_DEADLINE_MILLISECONDS / 1_000)
        ):
            _fail("NATIVE_LEAF_DEADLINE_INVALID")
        b = self._bindings
        handle = b.kernel32.CreateFileW(
            str(path),
            0x80000000,
            0x00000001,
            None,
            3,
            0x00200000 | 0x00000080 | 0x08000000,
            None,
        )
        invalid = b.ctypes.c_void_p(-1).value
        if getattr(handle, "value", handle) in {None, 0, invalid}:
            _fail("NATIVE_LEAF_OPEN_FAILED")
        return _WindowsRetainedLeaf(
            b,
            handle,
            path,
            maximum_bytes,
            deadline_monotonic,
        )

    def _open_non_reparse_directory_chain(
        self,
        path: PureWindowsPath,
        deadline_monotonic: float,
    ) -> tuple[object, ...]:
        if path != _require_project_descendant(
            str(path),
            code="NATIVE_DIRECTORY_PATH_INVALID",
        ):
            _fail("NATIVE_DIRECTORY_PATH_INVALID")
        root_parts = PROJECT_ROOT.parts
        path_parts = path.parts
        if path_parts[: len(root_parts)] != root_parts:
            _fail("NATIVE_DIRECTORY_PATH_INVALID")
        paths: list[PureWindowsPath] = [PROJECT_ROOT]
        current = PROJECT_ROOT
        for part in path_parts[len(root_parts) :]:
            current /= part
            paths.append(current)

        b = self._bindings
        invalid = b.ctypes.c_void_p(-1).value
        handles: list[object] = []
        try:
            for expected in paths:
                if time.monotonic() >= deadline_monotonic:
                    _fail("NATIVE_DIRECTORY_DEADLINE_EXPIRED")
                handle = b.kernel32.CreateFileW(
                    str(expected),
                    0x00000080,
                    0x00000001 | 0x00000002,
                    None,
                    3,
                    0x02000000 | 0x00200000,
                    None,
                )
                if getattr(handle, "value", handle) in {None, 0, invalid}:
                    _fail("NATIVE_DIRECTORY_OPEN_FAILED")
                handles.append(handle)
                information = b.ByHandleFileInformation()
                if not b.kernel32.GetFileInformationByHandle(
                    handle,
                    b.ctypes.byref(information),
                ):
                    _fail("NATIVE_DIRECTORY_IDENTITY_FAILED")
                attributes = int(information.dwFileAttributes)
                if (
                    not attributes & 0x10
                    or attributes & 0x400
                    or int(b.kernel32.GetFileType(handle)) != 1
                ):
                    _fail("NATIVE_DIRECTORY_TYPE_REFUSED")
                buffer = b.ctypes.create_unicode_buffer(32_768)
                copied = int(
                    b.kernel32.GetFinalPathNameByHandleW(
                        handle,
                        buffer,
                        len(buffer),
                        0,
                    )
                )
                if copied < 1 or copied >= len(buffer):
                    _fail("NATIVE_DIRECTORY_FINAL_PATH_FAILED")
                final_path = buffer.value
                if final_path.startswith("\\\\?\\UNC\\"):
                    _fail("NATIVE_DIRECTORY_UNC_REFUSED")
                if final_path.startswith("\\\\?\\"):
                    final_path = final_path[4:]
                if final_path != str(expected):
                    _fail("NATIVE_DIRECTORY_FINAL_PATH_MISMATCH")
                if time.monotonic() >= deadline_monotonic:
                    _fail("NATIVE_DIRECTORY_DEADLINE_EXPIRED")
            return tuple(handles)
        except BaseException:
            for handle in reversed(handles):
                b.kernel32.CloseHandle(handle)
            raise

    def launch_atomic_job(self, request: AtomicLaunchRequest) -> AtomicLaunchResult:
        if type(request) is not AtomicLaunchRequest:
            _fail("ATOMIC_LAUNCH_REQUEST_INVALID")
        action_id = _require_action_id(request.action_id)
        _require_sha256(
            request.stage3_action_binding_sha256,
            code="ATOMIC_LAUNCH_ACTION_BINDING_INVALID",
        )
        accepted_manifest_sha256 = _require_sha256(
            request.accepted_closure_manifest_sha256,
            code="ATOMIC_LAUNCH_CLOSURE_MANIFEST_IDENTITY_INVALID",
        )
        accepted_acceptance_sha256 = _require_sha256(
            request.accepted_closure_acceptance_sha256,
            code="ATOMIC_LAUNCH_CLOSURE_ACCEPTANCE_IDENTITY_INVALID",
        )
        accepted_evidence_index_sha256 = _require_sha256(
            request.accepted_evidence_index_sha256,
            code="ATOMIC_LAUNCH_EVIDENCE_INDEX_IDENTITY_INVALID",
        )
        closure_measurements = _validated_closure_measurement_tuple(
            request.closure_measurements
        )
        activation_measurements = _validated_closure_measurement_tuple(
            request.activation_measurements
        )
        inventory_closure, closure_entry_payloads = _validated_inventory_payload(
            request.expected_closure_inventory_payload,
            activation_only=False,
        )
        inventory_activation, activation_entry_payloads = (
            _validated_inventory_payload(
                request.expected_activation_inventory_payload,
                activation_only=True,
            )
        )
        expected_activation_binding_sha256 = _require_sha256(
            request.expected_activation_binding_sha256,
            code="ATOMIC_LAUNCH_ACTIVATION_BINDING_INVALID",
        )
        if (
            inventory_closure != closure_measurements
            or inventory_activation != activation_measurements
            or any(
                payload not in closure_entry_payloads
                for payload in activation_entry_payloads
            )
            or any(item not in closure_measurements for item in activation_measurements)
            or _sha256(request.expected_activation_inventory_payload)
            != expected_activation_binding_sha256
        ):
            _fail("ATOMIC_LAUNCH_ACTIVATION_NOT_CLOSURE_SUBSET")
        if type(request.application_path) is not str:
            _fail("ATOMIC_LAUNCH_APPLICATION_NOT_EXACT")
        if request.application_path != str(WINDOWS_POWERSHELL_HOST):
            _fail("ATOMIC_LAUNCH_APPLICATION_NOT_EXACT")
        application_sha256 = _require_sha256(
            request.application_sha256,
            code="ATOMIC_LAUNCH_APPLICATION_IDENTITY_INVALID",
        )
        if (
            type(request.controller_path) is not str
            or request.controller_path != str(CONTROLLER_PATH)
        ):
            _fail("ATOMIC_LAUNCH_CONTROLLER_NOT_EXACT")
        controller_sha256 = _require_sha256(
            request.controller_sha256,
            code="ATOMIC_LAUNCH_CONTROLLER_IDENTITY_INVALID",
        )
        if (
            type(request.arguments) is not tuple
            or type(request.environment) is not tuple
            or type(request.fixture_root) is not str
            or type(request.evidence_root) is not str
            or type(request.working_directory) is not str
        ):
            _fail("ATOMIC_LAUNCH_REQUEST_INVALID")
        if request.arguments != _expected_stage3_arguments(action_id):
            _fail("ATOMIC_LAUNCH_ARGUMENTS_NOT_EXACT")
        if request.environment != ():
            _fail("ATOMIC_LAUNCH_ENVIRONMENT_NOT_EMPTY")
        fixture = _require_project_descendant(
            request.fixture_root,
            code="ATOMIC_LAUNCH_FIXTURE_ROOT_INVALID",
        )
        expected_fixture = (
            PROJECT_ROOT
            / "build"
            / f"phase3d-bootstrap-synthetic-rehearsal-{action_id}"
        )
        if (
            str(fixture) != request.fixture_root
            or str(fixture) != str(expected_fixture)
        ):
            _fail("ATOMIC_LAUNCH_FIXTURE_ROOT_NOT_EXACT")
        evidence = _require_project_descendant(
            request.evidence_root,
            code="ATOMIC_LAUNCH_EVIDENCE_ROOT_INVALID",
        )
        if str(evidence) != request.evidence_root or str(evidence) != str(
            _expected_evidence_root(
                ActionClass.IDENTITY_BOUND_SYNTHETIC_INVOCATION,
                action_id,
            )
        ):
            _fail("ATOMIC_LAUNCH_EVIDENCE_ROOT_NOT_EXACT")
        if (
            type(request.maximum_capture_bytes) is not int
            or not 1 <= request.maximum_capture_bytes <= MAX_CAPTURE_BYTES
        ):
            _fail("ATOMIC_LAUNCH_CAPTURE_BOUND_INVALID")
        now = time.monotonic()
        if (
            type(request.deadline_milliseconds) is not int
            or not 1
            <= request.deadline_milliseconds
            <= MAX_DEADLINE_MILLISECONDS
            or type(request.started_monotonic) is not float
            or not math.isfinite(request.started_monotonic)
            or request.started_monotonic > now
            or type(request.deadline_monotonic) is not float
            or not math.isfinite(request.deadline_monotonic)
            or request.deadline_monotonic <= now
            or request.deadline_monotonic - now
            > (MAX_DEADLINE_MILLISECONDS / 1_000)
            or request.deadline_monotonic
            != request.started_monotonic
            + (request.deadline_milliseconds / 1_000)
        ):
            _fail("ATOMIC_LAUNCH_DEADLINE_INVALID")
        if (
            request.expected_controller_status != CONTROLLER_NONTERMINAL_STATUS
            or request.application_name_protocol != APPLICATION_NAME_PROTOCOL
            or request.environment_policy != EMPTY_ENVIRONMENT_POLICY
            or type(request.job_active_process_limit) is not int
            or request.job_active_process_limit != JOB_ACTIVE_PROCESS_LIMIT
            or type(request.job_limit_flags) is not int
            or request.job_limit_flags != JOB_LIMIT_FLAGS
            or request.atomic_job_assignment_protocol
            != ATOMIC_JOB_ASSIGNMENT_PROTOCOL
            or request.inherited_handle_policy != INHERITED_HANDLE_POLICY
            or request.deadline_protocol != DEADLINE_PROTOCOL
            or request.capture_protocol != CAPTURE_PROTOCOL
            or request.breakaway_policy != BREAKAWAY_POLICY
            or request.parent_loss_policy != PARENT_LOSS_POLICY
            or request.expected_final_process_tree_status
            != FINAL_PROCESS_TREE_STATUS
            or request.terminal_commit_protocol != TERMINAL_COMMIT_PROTOCOL
            or request.expected_external_terminal_schema != STAGE3_TERMINAL_SCHEMA
            or request.expected_external_terminal_status != EXTERNAL_SUCCESS_STATUS
            or request.expected_external_terminal is not True
            or request.expected_external_success is not True
            or request.expected_rule2_satisfied is not True
        ):
            _fail("ATOMIC_LAUNCH_POLICY_INVALID")
        working = _require_project_descendant(
            request.working_directory,
            code="ATOMIC_LAUNCH_WORKING_DIRECTORY_INVALID",
        )
        expected_working = PROJECT_ROOT / "build"
        if (
            str(working) != request.working_directory
            or str(working) != str(expected_working)
        ):
            _fail("ATOMIC_LAUNCH_WORKING_DIRECTORY_NOT_EXACT")
        temporary = _require_project_descendant(
            request.temporary_root,
            code="ATOMIC_LAUNCH_TEMPORARY_ROOT_INVALID",
        )
        if (
            str(temporary) != request.temporary_root
            or str(temporary) != str(expected_fixture / "temporary")
        ):
            _fail("ATOMIC_LAUNCH_TEMPORARY_ROOT_NOT_EXACT")
        if request.application_sha256 != application_sha256:
            _fail("ATOMIC_LAUNCH_APPLICATION_IDENTITY_INVALID")
        if request.controller_sha256 != controller_sha256:
            _fail("ATOMIC_LAUNCH_CONTROLLER_IDENTITY_INVALID")
        if (
            request.accepted_closure_manifest_sha256
            != accepted_manifest_sha256
        ):
            _fail("ATOMIC_LAUNCH_CLOSURE_MANIFEST_IDENTITY_INVALID")
        if (
            request.accepted_closure_acceptance_sha256
            != accepted_acceptance_sha256
        ):
            _fail("ATOMIC_LAUNCH_CLOSURE_ACCEPTANCE_IDENTITY_INVALID")
        if (
            request.accepted_evidence_index_sha256
            != accepted_evidence_index_sha256
            or type(request.accepted_evidence_index_entry_count) is not int
            or not 1
            <= request.accepted_evidence_index_entry_count
            <= MAX_EVIDENCE_INDEX_ENTRIES
        ):
            _fail("ATOMIC_LAUNCH_EVIDENCE_INDEX_IDENTITY_INVALID")
        if (
            request.expected_activation_binding_sha256
            != expected_activation_binding_sha256
        ):
            _fail("ATOMIC_LAUNCH_ACTIVATION_BINDING_INVALID")
        host_measurements = tuple(
            measurement
            for measurement in closure_measurements
            if measurement.identity.final_path == request.application_path
        )
        if (
            len(host_measurements) != 1
            or host_measurements[0].sha256 != request.application_sha256
        ):
            _fail("ATOMIC_LAUNCH_HOST_CLOSURE_BINDING_INVALID")
        command_line = _command_line(request.application_path, request.arguments)
        environment_block_text = _explicit_environment(request.environment)
        return self._launch_native(
            request=request,
            closure_measurements=closure_measurements,
            command_line=command_line,
            environment_block_text=environment_block_text,
            working_directory=str(working),
        )

    def _launch_native(
        self,
        *,
        request: AtomicLaunchRequest,
        closure_measurements: tuple[FileMeasurement, ...],
        command_line: str,
        environment_block_text: str,
        working_directory: str,
    ) -> AtomicLaunchResult:
        b = self._bindings
        ctypes = b.ctypes
        wintypes = b.wintypes
        kernel32 = b.kernel32
        invalid = ctypes.c_void_p(-1).value

        job = wintypes.HANDLE()
        process = b.ProcessInformation()
        stdin_read = wintypes.HANDLE()
        stdin_write = wintypes.HANDLE()
        stdout_read = wintypes.HANDLE()
        stdout_write = wintypes.HANDLE()
        stderr_read = wintypes.HANDLE()
        stderr_write = wintypes.HANDLE()
        attribute_storage: object | None = None
        attribute_list: object | None = None
        attribute_initialized = False
        process_created = False
        release_failures: list[str] = []
        capture_budget = _CaptureBudget(request.maximum_capture_bytes)
        stdout_capture = _CaptureBuffer(capture_budget)
        stderr_capture = _CaptureBuffer(capture_budget)
        stdout_thread: threading.Thread | None = None
        stderr_thread: threading.Thread | None = None
        termination_reason: str | None = None
        job_created = False
        atomic_assignment = False
        membership_confirmed = False
        limits_confirmed = False
        inherited_handles_confirmed = False
        application_identity_confirmed = False
        controller_identity_confirmed = False
        directory_chain_confirmed = False
        application_leaf: _WindowsRetainedLeaf | None = None
        controller_leaf: _WindowsRetainedLeaf | None = None
        application_before: FileMeasurement | None = None
        application_after: FileMeasurement | None = None
        controller_before: FileMeasurement | None = None
        controller_after: FileMeasurement | None = None
        closure_leaves: list[_WindowsRetainedLeaf] = []
        closure_before: tuple[FileMeasurement, ...] = ()
        closure_after: tuple[FileMeasurement, ...] = ()
        directory_handles: tuple[object, ...] = ()
        final_active = -1
        final_total = -1
        exit_code: int | None = None

        def valid(handle: object) -> bool:
            value = getattr(handle, "value", handle)
            return value not in {None, 0, invalid}

        def close(handle: object, label: str) -> None:
            if valid(handle) and not kernel32.CloseHandle(handle):
                release_failures.append(label)

        def terminate(code: int) -> None:
            nonlocal termination_reason
            if valid(job):
                kernel32.TerminateJobObject(job, code)

        def accounting() -> tuple[int, int]:
            if not valid(job):
                return -1, -1
            value = b.Accounting()
            if not kernel32.QueryInformationJobObject(
                job,
                1,
                ctypes.byref(value),
                ctypes.sizeof(value),
                None,
            ):
                return -1, -1
            return int(value.ActiveProcesses), int(value.TotalProcesses)

        def drain(handle: object, capture: _CaptureBuffer) -> None:
            try:
                while True:
                    buffer = ctypes.create_string_buffer(65_536)
                    count = wintypes.DWORD()
                    if not kernel32.ReadFile(
                        handle,
                        buffer,
                        len(buffer),
                        ctypes.byref(count),
                        None,
                    ):
                        if ctypes.get_last_error() == 109:
                            return
                        capture.failed = True
                        return
                    if count.value == 0:
                        return
                    capture.add(buffer.raw[: count.value])
            except BaseException:
                capture.failed = True

        try:
            directory_handles = self._open_non_reparse_directory_chain(
                PureWindowsPath(working_directory),
                request.deadline_monotonic,
            )
            directory_handles += self._open_non_reparse_directory_chain(
                CONTROLLER_PATH.parent,
                request.deadline_monotonic,
            )
            directory_chain_confirmed = True
            application_leaf = self._open_native_file(
                path=WINDOWS_POWERSHELL_HOST,
                maximum_bytes=MAX_LEAF_BYTES,
                deadline_monotonic=request.deadline_monotonic,
            )
            application_before = application_leaf.measure_file()
            if application_before.sha256 != request.application_sha256:
                _fail("ATOMIC_LAUNCH_APPLICATION_IDENTITY_MISMATCH")
            controller_leaf = self._open_native_file(
                path=CONTROLLER_PATH,
                maximum_bytes=MAX_EVIDENCE_BYTES,
                deadline_monotonic=request.deadline_monotonic,
            )
            controller_before = controller_leaf.measure_file()
            if controller_before.sha256 != request.controller_sha256:
                _fail("ATOMIC_LAUNCH_CONTROLLER_IDENTITY_MISMATCH")
            measured_closure_before: list[FileMeasurement] = []
            for expected in closure_measurements:
                closure_leaf = self._open_native_file(
                    path=PureWindowsPath(expected.identity.final_path),
                    maximum_bytes=expected.identity.byte_count,
                    deadline_monotonic=request.deadline_monotonic,
                )
                closure_leaves.append(closure_leaf)
                observed = closure_leaf.measure_file()
                if observed != expected:
                    _fail("ATOMIC_LAUNCH_CLOSURE_IDENTITY_MISMATCH")
                measured_closure_before.append(observed)
            closure_before = tuple(measured_closure_before)
            host_before = tuple(
                measurement
                for measurement in closure_before
                if measurement.identity.final_path == request.application_path
            )
            if len(host_before) != 1 or application_before != host_before[0]:
                _fail("ATOMIC_LAUNCH_APPLICATION_CLOSURE_IDENTITY_MISMATCH")
            job = wintypes.HANDLE(kernel32.CreateJobObjectW(None, None))
            if not valid(job):
                _fail("ATOMIC_JOB_CREATE_FAILED")
            job_created = True
            limits = b.ExtendedLimits()
            required_flags = JOB_LIMIT_FLAGS
            limits.BasicLimitInformation.LimitFlags = required_flags
            limits.BasicLimitInformation.ActiveProcessLimit = JOB_ACTIVE_PROCESS_LIMIT
            if not kernel32.SetInformationJobObject(
                job,
                9,
                ctypes.byref(limits),
                ctypes.sizeof(limits),
            ):
                _fail("ATOMIC_JOB_LIMIT_SET_FAILED")
            confirmed = b.ExtendedLimits()
            if (
                not kernel32.QueryInformationJobObject(
                    job,
                    9,
                    ctypes.byref(confirmed),
                    ctypes.sizeof(confirmed),
                    None,
                )
                or int(confirmed.BasicLimitInformation.LimitFlags) != required_flags
                or int(confirmed.BasicLimitInformation.ActiveProcessLimit) != 1
            ):
                _fail("ATOMIC_JOB_LIMIT_CONFIRMATION_FAILED")
            limits_confirmed = True

            security = b.SecurityAttributes(
                ctypes.sizeof(b.SecurityAttributes),
                None,
                True,
            )
            for read_handle, write_handle in (
                (ctypes.byref(stdin_read), ctypes.byref(stdin_write)),
                (ctypes.byref(stdout_read), ctypes.byref(stdout_write)),
                (ctypes.byref(stderr_read), ctypes.byref(stderr_write)),
            ):
                if not kernel32.CreatePipe(
                    read_handle,
                    write_handle,
                    ctypes.byref(security),
                    0,
                ):
                    _fail("ATOMIC_LAUNCH_PIPE_CREATE_FAILED")
            for parent_handle in (stdin_write, stdout_read, stderr_read):
                if not kernel32.SetHandleInformation(parent_handle, 1, 0):
                    _fail("ATOMIC_LAUNCH_PIPE_INHERITANCE_FAILED")

            startup = b.StartupInfoExW()
            startup.StartupInfo.cb = ctypes.sizeof(b.StartupInfoExW)
            startup.StartupInfo.dwFlags = 0x00000100
            startup.StartupInfo.hStdInput = stdin_read
            startup.StartupInfo.hStdOutput = stdout_write
            startup.StartupInfo.hStdError = stderr_write
            attribute_size = ctypes.c_size_t()
            kernel32.InitializeProcThreadAttributeList(
                None,
                2,
                0,
                ctypes.byref(attribute_size),
            )
            if attribute_size.value < 1:
                _fail("ATOMIC_ATTRIBUTE_SIZE_FAILED")
            attribute_storage = ctypes.create_string_buffer(attribute_size.value)
            attribute_list = ctypes.cast(attribute_storage, wintypes.LPVOID)
            if not kernel32.InitializeProcThreadAttributeList(
                attribute_list,
                2,
                0,
                ctypes.byref(attribute_size),
            ):
                _fail("ATOMIC_ATTRIBUTE_INITIALIZATION_FAILED")
            attribute_initialized = True
            job_values = (wintypes.HANDLE * 1)(job)
            if not kernel32.UpdateProcThreadAttribute(
                attribute_list,
                0,
                0x0002000D,
                ctypes.cast(job_values, wintypes.LPVOID),
                ctypes.sizeof(job_values),
                None,
                None,
            ):
                _fail("ATOMIC_JOB_ATTRIBUTE_FAILED")
            inherited = (wintypes.HANDLE * 3)(stdin_read, stdout_write, stderr_write)
            if not kernel32.UpdateProcThreadAttribute(
                attribute_list,
                0,
                0x00020002,
                ctypes.cast(inherited, wintypes.LPVOID),
                ctypes.sizeof(inherited),
                None,
                None,
            ):
                _fail("ATOMIC_HANDLE_ATTRIBUTE_FAILED")
            atomic_assignment = True
            inherited_handles_confirmed = True

            command_buffer = ctypes.create_unicode_buffer(command_line)
            environment_buffer = ctypes.create_unicode_buffer(environment_block_text)
            startup.lpAttributeList = attribute_list
            creation_flags = 0x00000004 | 0x08000000 | 0x00080000 | 0x00000400
            if time.monotonic() >= request.deadline_monotonic:
                _fail("ATOMIC_LAUNCH_DEADLINE_EXPIRED_BEFORE_CREATE")
            if not kernel32.CreateProcessW(
                request.application_path,
                command_buffer,
                None,
                None,
                True,
                creation_flags,
                ctypes.cast(environment_buffer, wintypes.LPVOID),
                working_directory,
                ctypes.byref(startup),
                ctypes.byref(process),
            ):
                _fail("ATOMIC_CREATE_PROCESS_FAILED")
            process_created = True
            in_job = wintypes.BOOL()
            if (
                not kernel32.IsProcessInJob(
                    process.hProcess,
                    job,
                    ctypes.byref(in_job),
                )
                or not in_job.value
            ):
                terminate(0xE101)
                _fail("ATOMIC_JOB_MEMBERSHIP_FAILED")
            membership_confirmed = True

            close(stdin_read, "stdin_child")
            stdin_read = wintypes.HANDLE()
            close(stdout_write, "stdout_child")
            stdout_write = wintypes.HANDLE()
            close(stderr_write, "stderr_child")
            stderr_write = wintypes.HANDLE()
            close(stdin_write, "stdin_parent")
            stdin_write = wintypes.HANDLE()

            stdout_thread = threading.Thread(
                target=drain,
                args=(stdout_read, stdout_capture),
                daemon=True,
            )
            stderr_thread = threading.Thread(
                target=drain,
                args=(stderr_read, stderr_capture),
                daemon=True,
            )
            stdout_thread.start()
            stderr_thread.start()
            if kernel32.ResumeThread(process.hThread) == 0xFFFFFFFF:
                termination_reason = "PROCESS_RESUME_FAILED"
                terminate(0xE102)
            close(process.hThread, "primary_thread")
            process.hThread = None

            while termination_reason is None:
                wait = int(kernel32.WaitForSingleObject(process.hProcess, 10))
                if wait == 0:
                    break
                if wait == 0xFFFFFFFF:
                    termination_reason = "PROCESS_WAIT_FAILED"
                elif stdout_capture.failed or stderr_capture.failed:
                    termination_reason = "CAPTURE_READ_FAILED"
                elif capture_budget.exceeded:
                    termination_reason = "CAPTURE_LIMIT_EXCEEDED"
                elif time.monotonic() >= request.deadline_monotonic:
                    termination_reason = "DEADLINE_EXPIRED"
                if termination_reason is not None:
                    terminate(0xE103)

            if int(kernel32.WaitForSingleObject(process.hProcess, 5_000)) != 0:
                termination_reason = termination_reason or "PROCESS_REAP_TIMEOUT"
                terminate(0xE104)
                kernel32.WaitForSingleObject(process.hProcess, 5_000)
            if stdout_thread is not None:
                stdout_thread.join(timeout=5)
            if stderr_thread is not None:
                stderr_thread.join(timeout=5)
            if (
                (stdout_thread is not None and stdout_thread.is_alive())
                or (stderr_thread is not None and stderr_thread.is_alive())
            ):
                termination_reason = termination_reason or "CAPTURE_DRAIN_TIMEOUT"
                terminate(0xE105)
            if application_leaf is None or application_before is None:
                _fail("ATOMIC_LAUNCH_APPLICATION_GUARD_MISSING")
            application_after = application_leaf.measure_file()
            if application_after != application_before:
                _fail("ATOMIC_LAUNCH_APPLICATION_DRIFT")
            application_identity_confirmed = True
            if controller_leaf is None or controller_before is None:
                _fail("ATOMIC_LAUNCH_CONTROLLER_GUARD_MISSING")
            controller_after = controller_leaf.measure_file()
            if controller_after != controller_before:
                _fail("ATOMIC_LAUNCH_CONTROLLER_DRIFT")
            controller_identity_confirmed = True
            measured_closure_after: list[FileMeasurement] = []
            for leaf, expected in zip(
                closure_leaves,
                closure_measurements,
                strict=True,
            ):
                observed = leaf.measure_file()
                if observed != expected:
                    _fail("ATOMIC_LAUNCH_CLOSURE_DRIFT")
                measured_closure_after.append(observed)
            closure_after = tuple(measured_closure_after)
            if closure_before != closure_after:
                _fail("ATOMIC_LAUNCH_CLOSURE_RECONCILIATION_FAILED")
            final_active, final_total = accounting()
            if final_active != 0:
                termination_reason = termination_reason or "PROCESS_TREE_NOT_EMPTY"
                terminate(0xE106)
            if final_total != 1:
                termination_reason = (
                    termination_reason
                    or "CHILD_PROCESS_CREATED_OR_ACCOUNTING_INVALID"
                )
                terminate(0xE107)
            code = wintypes.DWORD()
            if kernel32.GetExitCodeProcess(process.hProcess, ctypes.byref(code)):
                exit_code = int(code.value)
            else:
                termination_reason = termination_reason or "PROCESS_EXIT_QUERY_FAILED"
        except TrustedHostProtocolError:
            terminate(0xE108)
            raise
        except BaseException as exc:
            terminate(0xE109)
            raise TrustedHostProtocolError("ATOMIC_LAUNCH_INTERNAL_FAILURE") from exc
        finally:
            if process_created and valid(process.hProcess):
                if int(kernel32.WaitForSingleObject(process.hProcess, 0)) != 0:
                    terminate(0xE10A)
                    kernel32.WaitForSingleObject(process.hProcess, 5_000)
                final_active, final_total = accounting()
            if attribute_initialized and attribute_list is not None:
                kernel32.DeleteProcThreadAttributeList(attribute_list)
            for leaf, label in (
                (application_leaf, "application_guard"),
                (controller_leaf, "controller_guard"),
            ):
                if leaf is not None:
                    try:
                        leaf.close()
                    except TrustedHostProtocolError:
                        release_failures.append(label)
            for index, leaf in enumerate(closure_leaves):
                try:
                    leaf.close()
                except TrustedHostProtocolError:
                    release_failures.append(f"closure_guard_{index}")
            for index, handle in enumerate(reversed(directory_handles)):
                close(handle, f"directory_guard_{index}")
            for handle, label in (
                (process.hThread, "primary_thread"),
                (process.hProcess, "process"),
                (stdin_read, "stdin_child"),
                (stdin_write, "stdin_parent"),
                (stdout_read, "stdout_parent"),
                (stdout_write, "stdout_child"),
                (stderr_read, "stderr_parent"),
                (stderr_write, "stderr_child"),
                (job, "job"),
            ):
                close(handle, label)

        capture_status = "COMPLETE"
        if stdout_capture.failed or stderr_capture.failed:
            capture_status = "READ_FAILED"
        elif capture_budget.exceeded:
            capture_status = "LIMIT_EXCEEDED"
        elif (
            (stdout_thread is not None and stdout_thread.is_alive())
            or (stderr_thread is not None and stderr_thread.is_alive())
        ):
            capture_status = "DRAIN_TIMEOUT"
        return AtomicLaunchResult(
            invocation_binding_sha256=_invocation_binding_sha256(request),
            closure_measurements_before=closure_before,
            activation_closure_measurements=(),
            closure_measurements_after=closure_after,
            activation_snapshot_status="UNPROVED",
            activation_snapshot_independently_proved=False,
            observed_activation_inventory_payload=b"",
            unexpected_closure_entries=-1,
            application_measurement_before=application_before,
            application_measurement_after=application_after,
            controller_measurement_before=controller_before,
            controller_measurement_after=controller_after,
            exit_code=exit_code,
            stdout=stdout_capture.bytes(),
            stderr=stderr_capture.bytes(),
            capture_status=capture_status,
            termination_reason=termination_reason,
            job_created=job_created,
            atomic_assignment_configured=atomic_assignment,
            job_membership_confirmed=membership_confirmed,
            job_limits_confirmed=limits_confirmed,
            inherited_handle_policy_confirmed=inherited_handles_confirmed,
            application_identity_confirmed=application_identity_confirmed,
            controller_identity_confirmed=controller_identity_confirmed,
            project_directory_chain_non_reparse_confirmed=(
                directory_chain_confirmed
            ),
            active_processes_after=final_active,
            total_processes=final_total,
            process_tree_status="EMPTY" if final_active == 0 else "UNPROVABLE",
            final_empty_confirmed=final_active == 0,
            native_release_complete=not release_failures,
        )


__all__ = [
    "Action",
    "ActionClass",
    "ActionOutcome",
    "AtomicJobLauncher",
    "AtomicLaunchRequest",
    "AtomicLaunchResult",
    "CandidatePublisher",
    "EvidenceReference",
    "ExactLeafReader",
    "FileIdentity",
    "FileMeasurement",
    "LeafMeasurement",
    "LIVE_TRANSPORT_BLOCKED",
    "LIVE_TRANSPORT_STATUS",
    "MEASURING_SUPERVISOR_RUNTIME_IDENTITY",
    "MEASURING_SUPERVISOR_RUNTIME_STATUS",
    "PeMetadata",
    "RetainedLeaf",
    "Stage1Action",
    "Stage2Action",
    "Stage3Action",
    "TrustedHostProtocolError",
    "WindowsNativeTransport",
    "decode_action",
    "dormant_refusal",
    "execute_action",
]
