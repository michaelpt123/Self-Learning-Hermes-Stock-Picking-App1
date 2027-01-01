"""Static-only Rule 194 closed-preflight marker contract tests.

The suite reads source bytes and models the future one-shot caller/outer
envelope.  It never imports or executes either project runtime, starts a host,
contacts a provider, performs a reset, or creates an action namespace.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import ntpath
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RULE191_ENTRY = (
    ROOT / "scripts" / "phase3d_rule191_public_official_document_text_marker_entry.ps1"
)
RULE191_TRANSPORT = (
    ROOT / "scripts" / "phase3d_rule191_public_official_document_text_marker_transport.mjs"
)
RULE191_TEST = (
    ROOT / "tests" / "test_phase3d_rule191_public_official_document_text_marker.py"
)
RULE191_PLAN = ROOT / (
    "reports/phase3d-rule99-public-official-document-text/plans/"
    "inert-official-document-text-rehearsal/"
    "71c6e2a94b3d508f8a1e47c2d9650b3f/attempt-000001/action-plan.json"
)
ENTRY = (
    ROOT / "scripts" / "phase3d_rule194_public_official_document_text_marker_entry.ps1"
)
TRANSPORT = (
    ROOT / "scripts" / "phase3d_rule194_public_official_document_text_marker_transport.mjs"
)
RULE194_PLAN = ROOT / (
    "reports/phase3d-rule99-public-official-document-text/plans/"
    "inert-official-document-text-rehearsal/"
    "e3c8bdb3268449c9bc41740f8873edb4/attempt-000001/action-plan.json"
)

OLD_ACTION_ID = "71c6e2a94b3d508f8a1e47c2d9650b3f"
ACTION_ID = "e3c8bdb3268449c9bc41740f8873edb4"
ATTEMPT = "attempt-000001"
MODE = "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL"
AUTHORIZED_ROOT = r"C:\Projects\Market Rotation Intelligence Engine"
PLAN_PATH = (
    AUTHORIZED_ROOT
    + r"\reports\phase3d-rule99-public-official-document-text\plans"
    + r"\inert-official-document-text-rehearsal\"
    + ACTION_ID
    + r"\attempt-000001\action-plan.json"
)
ACTION_ROOT = (
    ROOT
    / "reports"
    / "phase3d-rule99-public-official-document-text"
    / "actions"
    / "inert-official-document-text-rehearsal"
    / ACTION_ID
    / ATTEMPT
)

MARKER_SCHEMA = "mrie.rule194.public_official_document_text.entry_marker.v1"
PLAN_SCHEMA = "mrie.rule194.public_official_document_text.inert_marker_plan.v1"
TERMINAL_SCHEMA = "mrie.rule194.public_official_document_text.marker_terminal.v1"
RECEIPT_SCHEMA = "mrie.rule194.public_official_document_text.preflight_receipt.v1"
CALLER_SCHEMA = "mrie.rule194.node_repl_caller_result.v1"
ASSURANCE = "REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION"
REFUSAL_DISPOSITION = (
    "REFUSED / INNER_ACTION_EVIDENCE_STATUS_UNDETERMINED_PENDING_EXACT_ROOT_READBACK / "
    "NO_RULE2_CREDIT"
)

RULE191_IDENTITIES = {
    RULE191_ENTRY: (
        82_121,
        "A697F0A8635B26697ED714C370778E4DCC6C7AEB8E19F74B63964AF1E6AA5067",
    ),
    RULE191_TRANSPORT: (
        64_479,
        "BD8315E52FB8DD613D522205852F1A2353D0576DC2CBC39344FD5492C37A02D9",
    ),
    RULE191_TEST: (
        45_388,
        "A21A4FFB22474003C21C46EDF4AC2E4DDB36795D484819B7FDB5792A573B99A7",
    ),
    RULE191_PLAN: (
        7_846,
        "ADB4D5329A288EF76514BECD0FCD6E205B3AFFFE272E5A84EEE07F92240187E4",
    ),
}

RULE194_IDENTITIES = {
    ENTRY: (
        82_121,
        "66819CF465EC3DACF8CD4A9023376C995FC4CD1FCAA2222A411B4B76FCB2C963",
    ),
    TRANSPORT: (
        69_628,
        "93CAA80987F8074431BCFBF217D74BFC4B862E9CA62512C0B3EF3DD1A143C89C",
    ),
    RULE194_PLAN: (
        7_846,
        "DB7725FF2AD5032546828EA78803B0DC76A873E0AE122183CE63FC86C964376E",
    ),
}

# The accepted design rebinds 27 identity/path/schema fields.  The serialized
# plan has only 26 unequal values because both accepted entries are 82,121
# bytes, so entry_byte_count is an intentional length-neutral rebinding.
PLAN_REBINDING_FIELDS = (
    "action_id",
    "action_root",
    "capture_root",
    "entry_byte_count",
    "entry_marker_schema",
    "entry_path",
    "entry_sha256",
    "evidence_path",
    "evidence_pending_path",
    "intent_path",
    "intent_pending_path",
    "outcome_path",
    "outcome_pending_path",
    "plan_path",
    "schema",
    "stderr_capture_path",
    "stderr_capture_pending_path",
    "stdout_capture_path",
    "stdout_capture_pending_path",
    "temp_root",
    "terminal_path",
    "terminal_pending_path",
    "terminal_schema",
    "transport_byte_count",
    "transport_path",
    "transport_sha256",
    "work_root",
)

MARKER_RECORDS = (
    b"MRIE_RULE191_V1_00_SCRIPT_BODY_ENTERED_9F3C7A21\n",
    b"MRIE_RULE191_V1_01_MANUAL_ARGUMENTS_ACCEPTED_6D8B24E5\n",
    b"MRIE_RULE191_V1_02_COMMON_INITIALIZATION_READY_B7A15C39\n",
    b"MRIE_RULE191_V1_03_ENVIRONMENT_CONTRACT_ACCEPTED_3E62D8F4\n",
    b"MRIE_RULE191_V1_04_PLAN_AND_IMPLEMENTATION_ACCEPTED_81C9A57B\n",
    b"MRIE_RULE191_V1_05_INERT_WORK_SUCCEEDED_4A7E2D16\n",
    b"MRIE_RULE191_V1_06_OUTCOME_PUBLICATION_BEGIN_C5B83F90\n",
    b"MRIE_RULE191_V1_07_OUTCOME_PUBLICATION_COMPLETE_F12D6A48\n",
    b"MRIE_RULE191_V1_08_CONTROLLED_RETURN_READY_72E4B9C1\n",
)
MARKER_STREAM = b"".join(MARKER_RECORDS)
MARKER_STREAM_IDENTITY = (
    489,
    "9FCB7C873A54B50F8FA6D052325F75209BF23BC9CDC0A42048618BAA73F50760",
)

RECEIPT_KEYS = (
    "actionId",
    "assurance",
    "attempt",
    "disposition",
    "highestCompletedStage",
    "mode",
    "namespaceState",
    "origin",
    "refusalCode",
    "schema",
)
NAMESPACE_STATES = {
    "NOT_CONTACTED",
    "STATE_UNPROVED",
    "ABSENCE_PROVED_AFTER_CREATE_REFUSAL",
    "STATE_UNPROVED_AFTER_CREATE_REFUSAL",
}

# Each tuple is (highest completed stage, fixed refusal code, namespace state).
# The values are intentionally coarse.  They cannot carry an exception, path,
# message, stack, provider datum, or other raw diagnostic material.
CALLER_FAILURE_TUPLES = (
    ("CALLER_ENTERED", "CALLER_CWD_REFUSED", "NOT_CONTACTED"),
    (
        "CALLER_CWD_ACCEPTED",
        "CALLER_ONCE_PREIMPORT_STATE_REFUSED",
        "NOT_CONTACTED",
    ),
    (
        "CALLER_ONCE_PREIMPORT_ABSENCE_ACCEPTED",
        "CALLER_IMPORT_REFUSED",
        "NOT_CONTACTED",
    ),
    (
        "CALLER_IMPORT_ACCEPTED",
        "CALLER_EXPORT_SURFACE_REFUSED",
        "NOT_CONTACTED",
    ),
    (
        "CALLER_EXPORT_SURFACE_ACCEPTED",
        "CALLER_ONCE_POSTIMPORT_STATE_REFUSED",
        "NOT_CONTACTED",
    ),
    (
        "CALLER_ONCE_POSTIMPORT_ABSENCE_ACCEPTED",
        "CALLER_RUNNER_TYPE_REFUSED",
        "NOT_CONTACTED",
    ),
    (
        "CALLER_RUNNER_TYPE_ACCEPTED",
        "TRANSPORT_INVOCATION_REFUSED",
        "STATE_UNPROVED",
    ),
    (
        "CALLER_RUNNER_RETURNED",
        "CALLER_ONCE_POSTRUN_STATE_REFUSED",
        "STATE_UNPROVED",
    ),
    (
        "CALLER_ONCE_POSTRUN_ACCEPTED",
        "CALLER_RESULT_ENVELOPE_REFUSED",
        "STATE_UNPROVED",
    ),
    (
        "CALLER_RESULT_ACCEPTED",
        "CALLER_SERIALIZATION_REFUSED",
        "STATE_UNPROVED",
    ),
)

TRANSPORT_FAILURE_TUPLES = (
    ("TRANSPORT_ENTERED", "TRANSPORT_CLOCK_REFUSED", "NOT_CONTACTED"),
    ("CLOCK_ACCEPTED", "TRANSPORT_ONCE_GUARD_REFUSED", "NOT_CONTACTED"),
    ("ONCE_GUARD_CONSUMED", "RUNTIME_PLATFORM_ARCH_REFUSED", "NOT_CONTACTED"),
    (
        "RUNTIME_PLATFORM_ARCH_ACCEPTED",
        "IMPORT_URL_PATH_REFUSED",
        "NOT_CONTACTED",
    ),
    ("IMPORT_URL_PATH_ACCEPTED", "OPTIONS_CONTRACT_REFUSED", "NOT_CONTACTED"),
    (
        "OPTIONS_CONTRACT_ACCEPTED",
        "PREFLIGHT_START_DEADLINE_EXCEEDED",
        "NOT_CONTACTED",
    ),
    (
        "PREFLIGHT_START_DEADLINE_ACCEPTED",
        "PLAN_OPEN_OR_READ_REFUSED",
        "NOT_CONTACTED",
    ),
    ("PLAN_BYTES_ACCEPTED", "PLAN_SHA256_REFUSED", "NOT_CONTACTED"),
    ("PLAN_SHA256_ACCEPTED", "PLAN_CANONICAL_REFUSED", "NOT_CONTACTED"),
    ("PLAN_CANONICAL_ACCEPTED", "PLAN_CONTRACT_REFUSED", "NOT_CONTACTED"),
    ("PLAN_CONTRACT_ACCEPTED", "FIXTURE_IDENTITY_REFUSED", "NOT_CONTACTED"),
    (
        "FIXTURE_IDENTITY_ACCEPTED",
        "FIXTURE_DEADLINE_EXCEEDED",
        "NOT_CONTACTED",
    ),
    ("FIXTURE_DEADLINE_ACCEPTED", "ENTRY_IDENTITY_REFUSED", "NOT_CONTACTED"),
    (
        "ENTRY_IDENTITY_ACCEPTED",
        "ENTRY_DEADLINE_EXCEEDED",
        "NOT_CONTACTED",
    ),
    ("ENTRY_DEADLINE_ACCEPTED", "TRANSPORT_IDENTITY_REFUSED", "NOT_CONTACTED"),
    (
        "TRANSPORT_IDENTITY_ACCEPTED",
        "PREFLIGHT_DEADLINE_EXCEEDED",
        "NOT_CONTACTED",
    ),
    (
        "PREFLIGHT_DEADLINE_ACCEPTED",
        "NAMESPACE_START_DEADLINE_EXCEEDED",
        "NOT_CONTACTED",
    ),
    (
        "NAMESPACE_START_DEADLINE_ACCEPTED",
        "NAMESPACE_PARENT_REFUSED",
        "NOT_CONTACTED",
    ),
    (
        "NAMESPACE_PARENT_ACCEPTED",
        "ACTION_ROOT_NOT_ABSENT",
        "NOT_CONTACTED",
    ),
    (
        "ACTION_ROOT_ABSENCE_ACCEPTED",
        "ACTION_ROOT_CREATE_REFUSED_ABSENCE_PROVED",
        "ABSENCE_PROVED_AFTER_CREATE_REFUSAL",
    ),
    (
        "ACTION_ROOT_ABSENCE_ACCEPTED",
        "ACTION_ROOT_CREATE_REFUSED_STATE_UNPROVED",
        "STATE_UNPROVED_AFTER_CREATE_REFUSAL",
    ),
)

SUCCESS_RESULT_KEYS = (
    "actionId",
    "assurance",
    "attempt",
    "exitClass",
    "highestVerifiedStage",
    "markerSequence",
    "mode",
    "outcomeReceiptClass",
    "terminalByteCount",
    "terminalDisposition",
    "terminalSha256",
    "verifiedMarkerCount",
)
TRANSPORT_CONTRACT_KEYS = (
    "actionId",
    "attempt",
    "entryMarkerAggregateByteCount",
    "entryMarkerAggregateSha256",
    "entryMarkerCount",
    "entryMarkerSchema",
    "environmentMemberCount",
    "hostExecutable",
    "mode",
    "planKeyCount",
    "planSchema",
    "terminalSchema",
)
TRANSPORT_CONTRACT_VALUES = {
    "actionId": ACTION_ID,
    "attempt": ATTEMPT,
    "entryMarkerAggregateByteCount": 489,
    "entryMarkerAggregateSha256": MARKER_STREAM_IDENTITY[1],
    "entryMarkerCount": 9,
    "entryMarkerSchema": MARKER_SCHEMA,
    "environmentMemberCount": 22,
    "hostExecutable": r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe",
    "mode": MODE,
    "planKeyCount": 70,
    "planSchema": PLAN_SCHEMA,
    "terminalSchema": TERMINAL_SCHEMA,
}
WRAPPER_KEYS = ("kind", "receipt", "schema")
RESULT_WRAPPER_KEYS = ("kind", "result", "schema")
FALLBACK_KEYS = ("code", "disposition", "kind", "schema")
CALLER_WRAPPER_KINDS = {
    "CALLER_PREFLIGHT_RECEIPT",
    "TRANSPORT_PREFLIGHT_RECEIPT",
    "TRANSPORT_RESULT",
}


def _identity(path: Path) -> tuple[int, str]:
    raw = path.read_bytes()
    return len(raw), hashlib.sha256(raw).hexdigest().upper()


def _text(path: Path) -> str:
    raw = path.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")
    assert b"\x00" not in raw and b"\r" not in raw
    assert raw.endswith(b"\n")
    return raw.decode("utf-8", errors="strict")


def _direct_raw_literal(name: str) -> str:
    source = _text(Path(__file__))
    start_token = f"{name} = r" + "'''"
    identity_name = name.removesuffix("_SOURCE") + "_IDENTITY"
    end_token = "'''\n" + identity_name
    assert source.count(start_token) == 1
    start = source.index(start_token) + len(start_token)
    assert source.count(end_token, start) == 1
    end = source.index(end_token, start)
    return source[start:end]


def _balanced_region(source: str, opening: int) -> str:
    assert source[opening] == "{"
    depth = 0
    quote: str | None = None
    escaped = False
    index = opening
    while index < len(source):
        character = source[index]
        if quote is not None:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == quote:
                quote = None
            index += 1
            continue
        if character in {"'", '"', "`"}:
            quote = character
        elif character == "{":
            depth += 1
        elif character == "}":
            depth -= 1
            if depth == 0:
                return source[opening : index + 1]
        index += 1
    raise AssertionError("unbalanced source region")


def _function_block(source: str, name: str) -> str:
    matches = list(
        re.finditer(rf"(?m)^(?:export\s+)?(?:async\s+)?function\s+{re.escape(name)}\b", source)
    )
    assert len(matches) == 1, name
    opening = source.index("{", matches[0].end())
    region = _balanced_region(source, opening)
    return source[matches[0].start() : opening + len(region)]


def _ordered(source: str, *tokens: str) -> None:
    cursor = -1
    for token in tokens:
        position = source.find(token, cursor + 1)
        assert position > cursor, token
        cursor = position


def _numeric_arrays(source: str) -> tuple[tuple[int, ...], ...]:
    arrays: list[tuple[int, ...]] = []
    for match in re.finditer(r"\[byte\[\]\]\s*@\(([^)]*)\)", source):
        body = match.group(1)
        if re.fullmatch(r"[0-9,\s]+", body):
            arrays.append(tuple(int(value) for value in body.split(",")))
    return tuple(arrays)


def _canonical_ascii(value: object, *, terminal_lf: bool = False) -> bytes:
    suffix = "\n" if terminal_lf else ""
    return (
        json.dumps(value, ensure_ascii=True, separators=(",", ":"), sort_keys=True)
        + suffix
    ).encode("ascii")


def _receipt(
    origin: str,
    correlation: tuple[str, str, str],
) -> dict[str, object]:
    stage, code, namespace_state = correlation
    assert origin in {"CALLER", "TRANSPORT"}
    assert namespace_state in NAMESPACE_STATES
    return {
        "actionId": ACTION_ID,
        "assurance": ASSURANCE,
        "attempt": ATTEMPT,
        "disposition": "PREFLIGHT_REFUSAL",
        "highestCompletedStage": stage,
        "mode": MODE,
        "namespaceState": namespace_state,
        "origin": origin,
        "refusalCode": code,
        "schema": RECEIPT_SCHEMA,
    }


@dataclass(frozen=True)
class _OwnData:
    value: object
    enumerable: bool = True
    configurable: bool = False
    writable: bool = False
    accessor: bool = False


@dataclass(frozen=True)
class _SymbolKey:
    label: str


def _accept_exact_frozen_own_data(
    entries: tuple[tuple[object, _OwnData], ...],
    expected_keys: tuple[str, ...],
) -> bool:
    if tuple(key for key, _ in entries) != expected_keys:
        return False
    for key, descriptor in entries:
        if not isinstance(key, str) or descriptor.accessor:
            return False
        if (
            not descriptor.enumerable
            or descriptor.configurable
            or descriptor.writable
        ):
            return False
    return True


def _accept_exact_transport_contract(
    entries: tuple[tuple[object, _OwnData], ...],
) -> bool:
    if not _accept_exact_frozen_own_data(entries, TRANSPORT_CONTRACT_KEYS):
        return False
    return all(
        descriptor.value == TRANSPORT_CONTRACT_VALUES[key]
        for key, descriptor in entries
        if isinstance(key, str)
    )


def _accept_raw_mcp_keys(keys: tuple[object, ...]) -> bool:
    return (
        len(keys) == 2
        and all(isinstance(key, str) for key in keys)
        and set(keys) == {"content", "isError"}
    )


def _accept_case_only_import_equivalence(
    observed_url: str,
    expected_url: str,
    observed_path: str,
    expected_path: str,
) -> bool:
    return (
        observed_url.casefold() == expected_url.casefold()
        and ntpath.normpath(observed_path).casefold()
        == ntpath.normpath(expected_path).casefold()
    )


def _terminal_record(*, controlled_refusal: bool) -> dict[str, object]:
    return {
        "action_id": ACTION_ID,
        "assurance": ASSURANCE,
        "attempt": ATTEMPT,
        "highest_verified_stage": "CONTROLLED_RETURN_READY",
        "host_close_observed": True,
        "host_exit_class": "CODE_2" if controlled_refusal else "CODE_0",
        "host_exit_observed": True,
        "host_spawn_observed": True,
        "marker_sequence": "COMPLETE",
        "mode": MODE,
        "outcome_receipt": (
            "EXACT_BOUND_REFUSAL" if controlled_refusal else "EXACT_BOUND_SUCCESS"
        ),
        "post_run_bindings_verified": True,
        "reserved_capture_paths_absent": True,
        "schema": TERMINAL_SCHEMA,
        "stderr_overflow": False,
        "stderr_present": False,
        "stdout_complete": True,
        "stdout_overflow": False,
        "stdout_present": True,
        "stdout_unexpected": False,
        "terminal_disposition": (
            "CONTROLLED_REFUSAL" if controlled_refusal else "INERT_REHEARSAL_SUCCESS"
        ),
        "verified_record_count": 9,
    }


def _success_result(*, controlled_refusal: bool) -> dict[str, object]:
    return {
        "actionId": ACTION_ID,
        "assurance": ASSURANCE,
        "attempt": ATTEMPT,
        "exitClass": "CODE_2" if controlled_refusal else "CODE_0",
        "highestVerifiedStage": "CONTROLLED_RETURN_READY",
        "markerSequence": "COMPLETE",
        "mode": MODE,
        "outcomeReceiptClass": (
            "EXACT_BOUND_REFUSAL" if controlled_refusal else "EXACT_BOUND_SUCCESS"
        ),
        "terminalByteCount": 781 if controlled_refusal else 786,
        "terminalDisposition": (
            "CONTROLLED_REFUSAL" if controlled_refusal else "INERT_REHEARSAL_SUCCESS"
        ),
        "terminalSha256": (
            "2524CBAA5AB95E0951BAC74692297FFC03DC87CEDCB9BE61FE2D56161A514220"
            if controlled_refusal
            else "4FA3F637C7ECDA563CE7C919385FC0CD973ECF5826B5DBB75EC728789E6348DF"
        ),
        "verifiedMarkerCount": 9,
    }


def _fallback(*, outer: bool) -> dict[str, str]:
    return {
        "code": (
            "OUTER_RESPONSE_ENVELOPE_REFUSED"
            if outer
            else "CALLER_ENVELOPE_REFUSED"
        ),
        "disposition": REFUSAL_DISPOSITION,
        "kind": "OUTER_REFUSAL" if outer else "CALLER_REFUSAL",
        "schema": CALLER_SCHEMA,
    }


RULE194_CALLER_SOURCE = r'''{
  const actionId = "e3c8bdb3268449c9bc41740f8873edb4";
  const attempt = "attempt-000001";
  const mode = "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL";
  const assurance = "REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION";
  const receiptSchema = "mrie.rule194.public_official_document_text.preflight_receipt.v1";
  const callerSchema = "mrie.rule194.node_repl_caller_result.v1";
  const hasOwn = Object.prototype.hasOwnProperty;
  const correlations = Object.freeze({"CALLER_CWD_ACCEPTED":["CALLER_ONCE_PREIMPORT_STATE_REFUSED","NOT_CONTACTED"],"CALLER_ENTERED":["CALLER_CWD_REFUSED","NOT_CONTACTED"],"CALLER_EXPORT_SURFACE_ACCEPTED":["CALLER_ONCE_POSTIMPORT_STATE_REFUSED","NOT_CONTACTED"],"CALLER_IMPORT_ACCEPTED":["CALLER_EXPORT_SURFACE_REFUSED","NOT_CONTACTED"],"CALLER_ONCE_POSTIMPORT_ABSENCE_ACCEPTED":["CALLER_RUNNER_TYPE_REFUSED","NOT_CONTACTED"],"CALLER_ONCE_POSTRUN_ACCEPTED":["CALLER_RESULT_ENVELOPE_REFUSED","STATE_UNPROVED"],"CALLER_ONCE_PREIMPORT_ABSENCE_ACCEPTED":["CALLER_IMPORT_REFUSED","NOT_CONTACTED"],"CALLER_RESULT_ACCEPTED":["CALLER_SERIALIZATION_REFUSED","STATE_UNPROVED"],"CALLER_RUNNER_RETURNED":["CALLER_ONCE_POSTRUN_STATE_REFUSED","STATE_UNPROVED"],"CALLER_RUNNER_TYPE_ACCEPTED":["TRANSPORT_INVOCATION_REFUSED","STATE_UNPROVED"]});
  const transportCorrelations = Object.freeze([["TRANSPORT_ENTERED","TRANSPORT_CLOCK_REFUSED","NOT_CONTACTED"],["CLOCK_ACCEPTED","TRANSPORT_ONCE_GUARD_REFUSED","NOT_CONTACTED"],["ONCE_GUARD_CONSUMED","RUNTIME_PLATFORM_ARCH_REFUSED","NOT_CONTACTED"],["RUNTIME_PLATFORM_ARCH_ACCEPTED","IMPORT_URL_PATH_REFUSED","NOT_CONTACTED"],["IMPORT_URL_PATH_ACCEPTED","OPTIONS_CONTRACT_REFUSED","NOT_CONTACTED"],["OPTIONS_CONTRACT_ACCEPTED","PREFLIGHT_START_DEADLINE_EXCEEDED","NOT_CONTACTED"],["PREFLIGHT_START_DEADLINE_ACCEPTED","PLAN_OPEN_OR_READ_REFUSED","NOT_CONTACTED"],["PLAN_BYTES_ACCEPTED","PLAN_SHA256_REFUSED","NOT_CONTACTED"],["PLAN_SHA256_ACCEPTED","PLAN_CANONICAL_REFUSED","NOT_CONTACTED"],["PLAN_CANONICAL_ACCEPTED","PLAN_CONTRACT_REFUSED","NOT_CONTACTED"],["PLAN_CONTRACT_ACCEPTED","FIXTURE_IDENTITY_REFUSED","NOT_CONTACTED"],["FIXTURE_IDENTITY_ACCEPTED","FIXTURE_DEADLINE_EXCEEDED","NOT_CONTACTED"],["FIXTURE_DEADLINE_ACCEPTED","ENTRY_IDENTITY_REFUSED","NOT_CONTACTED"],["ENTRY_IDENTITY_ACCEPTED","ENTRY_DEADLINE_EXCEEDED","NOT_CONTACTED"],["ENTRY_DEADLINE_ACCEPTED","TRANSPORT_IDENTITY_REFUSED","NOT_CONTACTED"],["TRANSPORT_IDENTITY_ACCEPTED","PREFLIGHT_DEADLINE_EXCEEDED","NOT_CONTACTED"],["PREFLIGHT_DEADLINE_ACCEPTED","NAMESPACE_START_DEADLINE_EXCEEDED","NOT_CONTACTED"],["NAMESPACE_START_DEADLINE_ACCEPTED","NAMESPACE_PARENT_REFUSED","NOT_CONTACTED"],["NAMESPACE_PARENT_ACCEPTED","ACTION_ROOT_NOT_ABSENT","NOT_CONTACTED"],["ACTION_ROOT_ABSENCE_ACCEPTED","ACTION_ROOT_CREATE_REFUSED_ABSENCE_PROVED","ABSENCE_PROVED_AFTER_CREATE_REFUSAL"],["ACTION_ROOT_ABSENCE_ACCEPTED","ACTION_ROOT_CREATE_REFUSED_STATE_UNPROVED","STATE_UNPROVED_AFTER_CREATE_REFUSAL"]]);
  const receiptKeys = Object.freeze(["actionId","assurance","attempt","disposition","highestCompletedStage","mode","namespaceState","origin","refusalCode","schema"]);
  const resultKeys = Object.freeze(["actionId","assurance","attempt","exitClass","highestVerifiedStage","markerSequence","mode","outcomeReceiptClass","terminalByteCount","terminalDisposition","terminalSha256","verifiedMarkerCount"]);
  const contractKeys = Object.freeze(["actionId","attempt","entryMarkerAggregateByteCount","entryMarkerAggregateSha256","entryMarkerCount","entryMarkerSchema","environmentMemberCount","hostExecutable","mode","planKeyCount","planSchema","terminalSchema"]);
  const exactTransportContract = Object.freeze({"actionId":"e3c8bdb3268449c9bc41740f8873edb4","attempt":"attempt-000001","entryMarkerAggregateByteCount":489,"entryMarkerAggregateSha256":"9FCB7C873A54B50F8FA6D052325F75209BF23BC9CDC0A42048618BAA73F50760","entryMarkerCount":9,"entryMarkerSchema":"mrie.rule194.public_official_document_text.entry_marker.v1","environmentMemberCount":22,"hostExecutable":"C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe","mode":"INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL","planKeyCount":70,"planSchema":"mrie.rule194.public_official_document_text.inert_marker_plan.v1","terminalSchema":"mrie.rule194.public_official_document_text.marker_terminal.v1"});
  const exactSuccessResult = Object.freeze({"actionId":"e3c8bdb3268449c9bc41740f8873edb4","assurance":"REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION","attempt":"attempt-000001","exitClass":"CODE_0","highestVerifiedStage":"CONTROLLED_RETURN_READY","markerSequence":"COMPLETE","mode":"INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL","outcomeReceiptClass":"EXACT_BOUND_SUCCESS","terminalByteCount":786,"terminalDisposition":"INERT_REHEARSAL_SUCCESS","terminalSha256":"4FA3F637C7ECDA563CE7C919385FC0CD973ECF5826B5DBB75EC728789E6348DF","verifiedMarkerCount":9});
  const exactControlledRefusalResult = Object.freeze({"actionId":"e3c8bdb3268449c9bc41740f8873edb4","assurance":"REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION","attempt":"attempt-000001","exitClass":"CODE_2","highestVerifiedStage":"CONTROLLED_RETURN_READY","markerSequence":"COMPLETE","mode":"INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL","outcomeReceiptClass":"EXACT_BOUND_REFUSAL","terminalByteCount":781,"terminalDisposition":"CONTROLLED_REFUSAL","terminalSha256":"2524CBAA5AB95E0951BAC74692297FFC03DC87CEDCB9BE61FE2D56161A514220","verifiedMarkerCount":9});
  const callerFallbackText = '{"code":"CALLER_ENVELOPE_REFUSED","disposition":"REFUSED / INNER_ACTION_EVIDENCE_STATUS_UNDETERMINED_PENDING_EXACT_ROOT_READBACK / NO_RULE2_CREDIT","kind":"CALLER_REFUSAL","schema":"mrie.rule194.node_repl_caller_result.v1"}';
  const onceKey = Symbol.for("mrie.rule194.public_official_document_text.marker_transport.once");
  const describe = (value, expectedKeys, requireFrozen) => {
    if (value === null || typeof value !== "object" || Array.isArray(value) ||
        Object.getPrototypeOf(value) !== Object.prototype ||
        (requireFrozen && !Object.isFrozen(value))) throw 0;
    const keys = Reflect.ownKeys(value);
    if (keys.length !== expectedKeys.length) throw 0;
    for (let index = 0; index < expectedKeys.length; index += 1) {
      if (keys[index] !== expectedKeys[index]) throw 0;
      const descriptor = Object.getOwnPropertyDescriptor(value, expectedKeys[index]);
      if (!descriptor || !hasOwn.call(descriptor, "value") ||
          descriptor.enumerable !== true || descriptor.configurable !== false ||
          descriptor.writable !== false) throw 0;
    }
    return value;
  };
  const makeReceipt = (stage) => {
    const pair = correlations[stage];
    if (!Array.isArray(pair) || pair.length !== 2) throw 0;
    return Object.freeze({
      actionId, assurance, attempt, disposition: "PREFLIGHT_REFUSAL",
      highestCompletedStage: stage, mode, namespaceState: pair[1],
      origin: "CALLER", refusalCode: pair[0], schema: receiptSchema,
    });
  };
  const guardState = () => {
    if (!Reflect.has(globalThis, onceKey) && !hasOwn.call(globalThis, onceKey)) return "ABSENT";
    const descriptor = Object.getOwnPropertyDescriptor(globalThis, onceKey);
    if (descriptor && hasOwn.call(descriptor, "value") &&
        descriptor.value === "CONSUMED" && descriptor.enumerable === false &&
        descriptor.configurable === false && descriptor.writable === false) return "CONSUMED";
    return "INVALID";
  };
  const exactObject = (value, expected, keys) => {
    describe(value, keys, true);
    for (const key of keys) if (value[key] !== expected[key]) throw 0;
    return value;
  };
  const validateTransportReceipt = (value) => {
    describe(value, receiptKeys, true);
    if (value.actionId !== actionId || value.assurance !== assurance ||
        value.attempt !== attempt || value.disposition !== "PREFLIGHT_REFUSAL" ||
        value.mode !== mode || value.origin !== "TRANSPORT" ||
        value.schema !== receiptSchema) throw 0;
    const accepted = transportCorrelations.some((item) =>
      item[0] === value.highestCompletedStage && item[1] === value.refusalCode &&
      item[2] === value.namespaceState);
    if (!accepted) throw 0;
    return value;
  };
  let stage = "CALLER_ENTERED";
  let wrapper = Object.freeze({kind: "CALLER_PREFLIGHT_RECEIPT", receipt: makeReceipt(stage), schema: callerSchema});
  try {
    if (nodeRepl.cwd !== "C:\\Projects\\Market Rotation Intelligence Engine") throw 0;
    stage = "CALLER_CWD_ACCEPTED";
    if (Reflect.has(globalThis, onceKey) || hasOwn.call(globalThis, onceKey)) throw 0;
    stage = "CALLER_ONCE_PREIMPORT_ABSENCE_ACCEPTED";
    const module = await import("file:///C:/Projects/Market%20Rotation%20Intelligence%20Engine/scripts/phase3d_rule194_public_official_document_text_marker_transport.mjs");
    stage = "CALLER_IMPORT_ACCEPTED";
    const names = Object.getOwnPropertyNames(module);
    if (names.length !== 2 ||
        names[0] !== "rule194PublicOfficialDocumentTextMarkerTransportContract" ||
        names[1] !== "runRule194PublicOfficialDocumentTextTransport") throw 0;
    exactObject(module.rule194PublicOfficialDocumentTextMarkerTransportContract,
      exactTransportContract, contractKeys);
    stage = "CALLER_EXPORT_SURFACE_ACCEPTED";
    if (Reflect.has(globalThis, onceKey) || hasOwn.call(globalThis, onceKey)) throw 0;
    stage = "CALLER_ONCE_POSTIMPORT_ABSENCE_ACCEPTED";
    const runner = module.runRule194PublicOfficialDocumentTextTransport;
    if (typeof runner !== "function") throw 0;
    stage = "CALLER_RUNNER_TYPE_ACCEPTED";
    let result;
    try {
      result = await runner(Object.freeze({
        actionId, attempt, mode,
        planPath: "C:\\Projects\\Market Rotation Intelligence Engine\\reports\\phase3d-rule99-public-official-document-text\\plans\\inert-official-document-text-rehearsal\\e3c8bdb3268449c9bc41740f8873edb4\\attempt-000001\\action-plan.json",
        planSha256: "DB7725FF2AD5032546828EA78803B0DC76A873E0AE122183CE63FC86C964376E",
      }));
    } catch {
      if (!guardState().match(/^(ABSENT|CONSUMED)$/)) stage = "CALLER_RUNNER_RETURNED";
      throw 0;
    }
    stage = "CALLER_RUNNER_RETURNED";
    const keys = Reflect.ownKeys(result);
    if (keys.length === receiptKeys.length && keys[0] === "actionId") {
      const receipt = describe(result, receiptKeys, true);
      const observedGuard = guardState();
      if (receipt.refusalCode === "TRANSPORT_CLOCK_REFUSED") {
        if (observedGuard !== "ABSENT") throw 0;
      } else if (receipt.refusalCode === "TRANSPORT_ONCE_GUARD_REFUSED") {
        if (!/^(ABSENT|CONSUMED)$/.test(observedGuard)) throw 0;
      } else if (observedGuard !== "CONSUMED") throw 0;
      stage = "CALLER_ONCE_POSTRUN_ACCEPTED";
      validateTransportReceipt(receipt);
      wrapper = Object.freeze({kind: "TRANSPORT_PREFLIGHT_RECEIPT", receipt, schema: callerSchema});
    } else {
      if (guardState() !== "CONSUMED") throw 0;
      stage = "CALLER_ONCE_POSTRUN_ACCEPTED";
      let accepted = false;
      try { exactObject(result, exactSuccessResult, resultKeys); accepted = true; } catch {}
      if (!accepted) {
        exactObject(result, exactControlledRefusalResult, resultKeys);
      }
      wrapper = Object.freeze({kind: "TRANSPORT_RESULT", result, schema: callerSchema});
    }
    stage = "CALLER_RESULT_ACCEPTED";
  } catch {
    wrapper = Object.freeze({kind: "CALLER_PREFLIGHT_RECEIPT", receipt: makeReceipt(stage), schema: callerSchema});
  }
  let callerText = "";
  try {
    callerText = JSON.stringify(wrapper);
    if (typeof callerText !== "string" || callerText.length < 1 || callerText.length > 4096 ||
        !/^[\x20-\x7E]+$/.test(callerText)) throw 0;
  } catch {
    callerText = callerFallbackText;
  }
  try { nodeRepl.write(callerText); } catch {}
}'''
RULE194_CALLER_IDENTITY = (
    11_750,
    "514ACD6CF5DDC8A63ABD08AAF78B84CD2ED2BA7B65574131D1CAE15C15D9EB25",
)

RULE194_OUTER_SOURCE = r'''// @exec: {"yield_time_ms": 60000, "max_output_tokens": 3000}
const callerSource = String.raw`{
  const actionId = "e3c8bdb3268449c9bc41740f8873edb4";
  const attempt = "attempt-000001";
  const mode = "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL";
  const assurance = "REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION";
  const receiptSchema = "mrie.rule194.public_official_document_text.preflight_receipt.v1";
  const callerSchema = "mrie.rule194.node_repl_caller_result.v1";
  const hasOwn = Object.prototype.hasOwnProperty;
  const correlations = Object.freeze({"CALLER_CWD_ACCEPTED":["CALLER_ONCE_PREIMPORT_STATE_REFUSED","NOT_CONTACTED"],"CALLER_ENTERED":["CALLER_CWD_REFUSED","NOT_CONTACTED"],"CALLER_EXPORT_SURFACE_ACCEPTED":["CALLER_ONCE_POSTIMPORT_STATE_REFUSED","NOT_CONTACTED"],"CALLER_IMPORT_ACCEPTED":["CALLER_EXPORT_SURFACE_REFUSED","NOT_CONTACTED"],"CALLER_ONCE_POSTIMPORT_ABSENCE_ACCEPTED":["CALLER_RUNNER_TYPE_REFUSED","NOT_CONTACTED"],"CALLER_ONCE_POSTRUN_ACCEPTED":["CALLER_RESULT_ENVELOPE_REFUSED","STATE_UNPROVED"],"CALLER_ONCE_PREIMPORT_ABSENCE_ACCEPTED":["CALLER_IMPORT_REFUSED","NOT_CONTACTED"],"CALLER_RESULT_ACCEPTED":["CALLER_SERIALIZATION_REFUSED","STATE_UNPROVED"],"CALLER_RUNNER_RETURNED":["CALLER_ONCE_POSTRUN_STATE_REFUSED","STATE_UNPROVED"],"CALLER_RUNNER_TYPE_ACCEPTED":["TRANSPORT_INVOCATION_REFUSED","STATE_UNPROVED"]});
  const transportCorrelations = Object.freeze([["TRANSPORT_ENTERED","TRANSPORT_CLOCK_REFUSED","NOT_CONTACTED"],["CLOCK_ACCEPTED","TRANSPORT_ONCE_GUARD_REFUSED","NOT_CONTACTED"],["ONCE_GUARD_CONSUMED","RUNTIME_PLATFORM_ARCH_REFUSED","NOT_CONTACTED"],["RUNTIME_PLATFORM_ARCH_ACCEPTED","IMPORT_URL_PATH_REFUSED","NOT_CONTACTED"],["IMPORT_URL_PATH_ACCEPTED","OPTIONS_CONTRACT_REFUSED","NOT_CONTACTED"],["OPTIONS_CONTRACT_ACCEPTED","PREFLIGHT_START_DEADLINE_EXCEEDED","NOT_CONTACTED"],["PREFLIGHT_START_DEADLINE_ACCEPTED","PLAN_OPEN_OR_READ_REFUSED","NOT_CONTACTED"],["PLAN_BYTES_ACCEPTED","PLAN_SHA256_REFUSED","NOT_CONTACTED"],["PLAN_SHA256_ACCEPTED","PLAN_CANONICAL_REFUSED","NOT_CONTACTED"],["PLAN_CANONICAL_ACCEPTED","PLAN_CONTRACT_REFUSED","NOT_CONTACTED"],["PLAN_CONTRACT_ACCEPTED","FIXTURE_IDENTITY_REFUSED","NOT_CONTACTED"],["FIXTURE_IDENTITY_ACCEPTED","FIXTURE_DEADLINE_EXCEEDED","NOT_CONTACTED"],["FIXTURE_DEADLINE_ACCEPTED","ENTRY_IDENTITY_REFUSED","NOT_CONTACTED"],["ENTRY_IDENTITY_ACCEPTED","ENTRY_DEADLINE_EXCEEDED","NOT_CONTACTED"],["ENTRY_DEADLINE_ACCEPTED","TRANSPORT_IDENTITY_REFUSED","NOT_CONTACTED"],["TRANSPORT_IDENTITY_ACCEPTED","PREFLIGHT_DEADLINE_EXCEEDED","NOT_CONTACTED"],["PREFLIGHT_DEADLINE_ACCEPTED","NAMESPACE_START_DEADLINE_EXCEEDED","NOT_CONTACTED"],["NAMESPACE_START_DEADLINE_ACCEPTED","NAMESPACE_PARENT_REFUSED","NOT_CONTACTED"],["NAMESPACE_PARENT_ACCEPTED","ACTION_ROOT_NOT_ABSENT","NOT_CONTACTED"],["ACTION_ROOT_ABSENCE_ACCEPTED","ACTION_ROOT_CREATE_REFUSED_ABSENCE_PROVED","ABSENCE_PROVED_AFTER_CREATE_REFUSAL"],["ACTION_ROOT_ABSENCE_ACCEPTED","ACTION_ROOT_CREATE_REFUSED_STATE_UNPROVED","STATE_UNPROVED_AFTER_CREATE_REFUSAL"]]);
  const receiptKeys = Object.freeze(["actionId","assurance","attempt","disposition","highestCompletedStage","mode","namespaceState","origin","refusalCode","schema"]);
  const resultKeys = Object.freeze(["actionId","assurance","attempt","exitClass","highestVerifiedStage","markerSequence","mode","outcomeReceiptClass","terminalByteCount","terminalDisposition","terminalSha256","verifiedMarkerCount"]);
  const contractKeys = Object.freeze(["actionId","attempt","entryMarkerAggregateByteCount","entryMarkerAggregateSha256","entryMarkerCount","entryMarkerSchema","environmentMemberCount","hostExecutable","mode","planKeyCount","planSchema","terminalSchema"]);
  const exactTransportContract = Object.freeze({"actionId":"e3c8bdb3268449c9bc41740f8873edb4","attempt":"attempt-000001","entryMarkerAggregateByteCount":489,"entryMarkerAggregateSha256":"9FCB7C873A54B50F8FA6D052325F75209BF23BC9CDC0A42048618BAA73F50760","entryMarkerCount":9,"entryMarkerSchema":"mrie.rule194.public_official_document_text.entry_marker.v1","environmentMemberCount":22,"hostExecutable":"C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe","mode":"INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL","planKeyCount":70,"planSchema":"mrie.rule194.public_official_document_text.inert_marker_plan.v1","terminalSchema":"mrie.rule194.public_official_document_text.marker_terminal.v1"});
  const exactSuccessResult = Object.freeze({"actionId":"e3c8bdb3268449c9bc41740f8873edb4","assurance":"REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION","attempt":"attempt-000001","exitClass":"CODE_0","highestVerifiedStage":"CONTROLLED_RETURN_READY","markerSequence":"COMPLETE","mode":"INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL","outcomeReceiptClass":"EXACT_BOUND_SUCCESS","terminalByteCount":786,"terminalDisposition":"INERT_REHEARSAL_SUCCESS","terminalSha256":"4FA3F637C7ECDA563CE7C919385FC0CD973ECF5826B5DBB75EC728789E6348DF","verifiedMarkerCount":9});
  const exactControlledRefusalResult = Object.freeze({"actionId":"e3c8bdb3268449c9bc41740f8873edb4","assurance":"REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION","attempt":"attempt-000001","exitClass":"CODE_2","highestVerifiedStage":"CONTROLLED_RETURN_READY","markerSequence":"COMPLETE","mode":"INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL","outcomeReceiptClass":"EXACT_BOUND_REFUSAL","terminalByteCount":781,"terminalDisposition":"CONTROLLED_REFUSAL","terminalSha256":"2524CBAA5AB95E0951BAC74692297FFC03DC87CEDCB9BE61FE2D56161A514220","verifiedMarkerCount":9});
  const callerFallbackText = '{"code":"CALLER_ENVELOPE_REFUSED","disposition":"REFUSED / INNER_ACTION_EVIDENCE_STATUS_UNDETERMINED_PENDING_EXACT_ROOT_READBACK / NO_RULE2_CREDIT","kind":"CALLER_REFUSAL","schema":"mrie.rule194.node_repl_caller_result.v1"}';
  const onceKey = Symbol.for("mrie.rule194.public_official_document_text.marker_transport.once");
  const describe = (value, expectedKeys, requireFrozen) => {
    if (value === null || typeof value !== "object" || Array.isArray(value) ||
        Object.getPrototypeOf(value) !== Object.prototype ||
        (requireFrozen && !Object.isFrozen(value))) throw 0;
    const keys = Reflect.ownKeys(value);
    if (keys.length !== expectedKeys.length) throw 0;
    for (let index = 0; index < expectedKeys.length; index += 1) {
      if (keys[index] !== expectedKeys[index]) throw 0;
      const descriptor = Object.getOwnPropertyDescriptor(value, expectedKeys[index]);
      if (!descriptor || !hasOwn.call(descriptor, "value") ||
          descriptor.enumerable !== true || descriptor.configurable !== false ||
          descriptor.writable !== false) throw 0;
    }
    return value;
  };
  const makeReceipt = (stage) => {
    const pair = correlations[stage];
    if (!Array.isArray(pair) || pair.length !== 2) throw 0;
    return Object.freeze({
      actionId, assurance, attempt, disposition: "PREFLIGHT_REFUSAL",
      highestCompletedStage: stage, mode, namespaceState: pair[1],
      origin: "CALLER", refusalCode: pair[0], schema: receiptSchema,
    });
  };
  const guardState = () => {
    if (!Reflect.has(globalThis, onceKey) && !hasOwn.call(globalThis, onceKey)) return "ABSENT";
    const descriptor = Object.getOwnPropertyDescriptor(globalThis, onceKey);
    if (descriptor && hasOwn.call(descriptor, "value") &&
        descriptor.value === "CONSUMED" && descriptor.enumerable === false &&
        descriptor.configurable === false && descriptor.writable === false) return "CONSUMED";
    return "INVALID";
  };
  const exactObject = (value, expected, keys) => {
    describe(value, keys, true);
    for (const key of keys) if (value[key] !== expected[key]) throw 0;
    return value;
  };
  const validateTransportReceipt = (value) => {
    describe(value, receiptKeys, true);
    if (value.actionId !== actionId || value.assurance !== assurance ||
        value.attempt !== attempt || value.disposition !== "PREFLIGHT_REFUSAL" ||
        value.mode !== mode || value.origin !== "TRANSPORT" ||
        value.schema !== receiptSchema) throw 0;
    const accepted = transportCorrelations.some((item) =>
      item[0] === value.highestCompletedStage && item[1] === value.refusalCode &&
      item[2] === value.namespaceState);
    if (!accepted) throw 0;
    return value;
  };
  let stage = "CALLER_ENTERED";
  let wrapper = Object.freeze({kind: "CALLER_PREFLIGHT_RECEIPT", receipt: makeReceipt(stage), schema: callerSchema});
  try {
    if (nodeRepl.cwd !== "C:\\Projects\\Market Rotation Intelligence Engine") throw 0;
    stage = "CALLER_CWD_ACCEPTED";
    if (Reflect.has(globalThis, onceKey) || hasOwn.call(globalThis, onceKey)) throw 0;
    stage = "CALLER_ONCE_PREIMPORT_ABSENCE_ACCEPTED";
    const module = await import("file:///C:/Projects/Market%20Rotation%20Intelligence%20Engine/scripts/phase3d_rule194_public_official_document_text_marker_transport.mjs");
    stage = "CALLER_IMPORT_ACCEPTED";
    const names = Object.getOwnPropertyNames(module);
    if (names.length !== 2 ||
        names[0] !== "rule194PublicOfficialDocumentTextMarkerTransportContract" ||
        names[1] !== "runRule194PublicOfficialDocumentTextTransport") throw 0;
    exactObject(module.rule194PublicOfficialDocumentTextMarkerTransportContract,
      exactTransportContract, contractKeys);
    stage = "CALLER_EXPORT_SURFACE_ACCEPTED";
    if (Reflect.has(globalThis, onceKey) || hasOwn.call(globalThis, onceKey)) throw 0;
    stage = "CALLER_ONCE_POSTIMPORT_ABSENCE_ACCEPTED";
    const runner = module.runRule194PublicOfficialDocumentTextTransport;
    if (typeof runner !== "function") throw 0;
    stage = "CALLER_RUNNER_TYPE_ACCEPTED";
    let result;
    try {
      result = await runner(Object.freeze({
        actionId, attempt, mode,
        planPath: "C:\\Projects\\Market Rotation Intelligence Engine\\reports\\phase3d-rule99-public-official-document-text\\plans\\inert-official-document-text-rehearsal\\e3c8bdb3268449c9bc41740f8873edb4\\attempt-000001\\action-plan.json",
        planSha256: "DB7725FF2AD5032546828EA78803B0DC76A873E0AE122183CE63FC86C964376E",
      }));
    } catch {
      if (!guardState().match(/^(ABSENT|CONSUMED)$/)) stage = "CALLER_RUNNER_RETURNED";
      throw 0;
    }
    stage = "CALLER_RUNNER_RETURNED";
    const keys = Reflect.ownKeys(result);
    if (keys.length === receiptKeys.length && keys[0] === "actionId") {
      const receipt = describe(result, receiptKeys, true);
      const observedGuard = guardState();
      if (receipt.refusalCode === "TRANSPORT_CLOCK_REFUSED") {
        if (observedGuard !== "ABSENT") throw 0;
      } else if (receipt.refusalCode === "TRANSPORT_ONCE_GUARD_REFUSED") {
        if (!/^(ABSENT|CONSUMED)$/.test(observedGuard)) throw 0;
      } else if (observedGuard !== "CONSUMED") throw 0;
      stage = "CALLER_ONCE_POSTRUN_ACCEPTED";
      validateTransportReceipt(receipt);
      wrapper = Object.freeze({kind: "TRANSPORT_PREFLIGHT_RECEIPT", receipt, schema: callerSchema});
    } else {
      if (guardState() !== "CONSUMED") throw 0;
      stage = "CALLER_ONCE_POSTRUN_ACCEPTED";
      let accepted = false;
      try { exactObject(result, exactSuccessResult, resultKeys); accepted = true; } catch {}
      if (!accepted) {
        exactObject(result, exactControlledRefusalResult, resultKeys);
      }
      wrapper = Object.freeze({kind: "TRANSPORT_RESULT", result, schema: callerSchema});
    }
    stage = "CALLER_RESULT_ACCEPTED";
  } catch {
    wrapper = Object.freeze({kind: "CALLER_PREFLIGHT_RECEIPT", receipt: makeReceipt(stage), schema: callerSchema});
  }
  let callerText = "";
  try {
    callerText = JSON.stringify(wrapper);
    if (typeof callerText !== "string" || callerText.length < 1 || callerText.length > 4096 ||
        !/^[\x20-\x7E]+$/.test(callerText)) throw 0;
  } catch {
    callerText = callerFallbackText;
  }
  try { nodeRepl.write(callerText); } catch {}
}`;
const hasOwn = Object.prototype.hasOwnProperty;
const refuse = () => { throw 0; };
const schema = "mrie.rule194.node_repl_caller_result.v1";
const receiptSchema = "mrie.rule194.public_official_document_text.preflight_receipt.v1";
const receiptKeys = Object.freeze(["actionId","assurance","attempt","disposition","highestCompletedStage","mode","namespaceState","origin","refusalCode","schema"]);
const resultKeys = Object.freeze(["actionId","assurance","attempt","exitClass","highestVerifiedStage","markerSequence","mode","outcomeReceiptClass","terminalByteCount","terminalDisposition","terminalSha256","verifiedMarkerCount"]);
const callerCorrelations = Object.freeze({"CALLER_CWD_ACCEPTED":["CALLER_ONCE_PREIMPORT_STATE_REFUSED","NOT_CONTACTED"],"CALLER_ENTERED":["CALLER_CWD_REFUSED","NOT_CONTACTED"],"CALLER_EXPORT_SURFACE_ACCEPTED":["CALLER_ONCE_POSTIMPORT_STATE_REFUSED","NOT_CONTACTED"],"CALLER_IMPORT_ACCEPTED":["CALLER_EXPORT_SURFACE_REFUSED","NOT_CONTACTED"],"CALLER_ONCE_POSTIMPORT_ABSENCE_ACCEPTED":["CALLER_RUNNER_TYPE_REFUSED","NOT_CONTACTED"],"CALLER_ONCE_POSTRUN_ACCEPTED":["CALLER_RESULT_ENVELOPE_REFUSED","STATE_UNPROVED"],"CALLER_ONCE_PREIMPORT_ABSENCE_ACCEPTED":["CALLER_IMPORT_REFUSED","NOT_CONTACTED"],"CALLER_RESULT_ACCEPTED":["CALLER_SERIALIZATION_REFUSED","STATE_UNPROVED"],"CALLER_RUNNER_RETURNED":["CALLER_ONCE_POSTRUN_STATE_REFUSED","STATE_UNPROVED"],"CALLER_RUNNER_TYPE_ACCEPTED":["TRANSPORT_INVOCATION_REFUSED","STATE_UNPROVED"]});
const transportCorrelations = Object.freeze([["TRANSPORT_ENTERED","TRANSPORT_CLOCK_REFUSED","NOT_CONTACTED"],["CLOCK_ACCEPTED","TRANSPORT_ONCE_GUARD_REFUSED","NOT_CONTACTED"],["ONCE_GUARD_CONSUMED","RUNTIME_PLATFORM_ARCH_REFUSED","NOT_CONTACTED"],["RUNTIME_PLATFORM_ARCH_ACCEPTED","IMPORT_URL_PATH_REFUSED","NOT_CONTACTED"],["IMPORT_URL_PATH_ACCEPTED","OPTIONS_CONTRACT_REFUSED","NOT_CONTACTED"],["OPTIONS_CONTRACT_ACCEPTED","PREFLIGHT_START_DEADLINE_EXCEEDED","NOT_CONTACTED"],["PREFLIGHT_START_DEADLINE_ACCEPTED","PLAN_OPEN_OR_READ_REFUSED","NOT_CONTACTED"],["PLAN_BYTES_ACCEPTED","PLAN_SHA256_REFUSED","NOT_CONTACTED"],["PLAN_SHA256_ACCEPTED","PLAN_CANONICAL_REFUSED","NOT_CONTACTED"],["PLAN_CANONICAL_ACCEPTED","PLAN_CONTRACT_REFUSED","NOT_CONTACTED"],["PLAN_CONTRACT_ACCEPTED","FIXTURE_IDENTITY_REFUSED","NOT_CONTACTED"],["FIXTURE_IDENTITY_ACCEPTED","FIXTURE_DEADLINE_EXCEEDED","NOT_CONTACTED"],["FIXTURE_DEADLINE_ACCEPTED","ENTRY_IDENTITY_REFUSED","NOT_CONTACTED"],["ENTRY_IDENTITY_ACCEPTED","ENTRY_DEADLINE_EXCEEDED","NOT_CONTACTED"],["ENTRY_DEADLINE_ACCEPTED","TRANSPORT_IDENTITY_REFUSED","NOT_CONTACTED"],["TRANSPORT_IDENTITY_ACCEPTED","PREFLIGHT_DEADLINE_EXCEEDED","NOT_CONTACTED"],["PREFLIGHT_DEADLINE_ACCEPTED","NAMESPACE_START_DEADLINE_EXCEEDED","NOT_CONTACTED"],["NAMESPACE_START_DEADLINE_ACCEPTED","NAMESPACE_PARENT_REFUSED","NOT_CONTACTED"],["NAMESPACE_PARENT_ACCEPTED","ACTION_ROOT_NOT_ABSENT","NOT_CONTACTED"],["ACTION_ROOT_ABSENCE_ACCEPTED","ACTION_ROOT_CREATE_REFUSED_ABSENCE_PROVED","ABSENCE_PROVED_AFTER_CREATE_REFUSAL"],["ACTION_ROOT_ABSENCE_ACCEPTED","ACTION_ROOT_CREATE_REFUSED_STATE_UNPROVED","STATE_UNPROVED_AFTER_CREATE_REFUSAL"]]);
const exactCallerFallback = Object.freeze({"code":"CALLER_ENVELOPE_REFUSED","disposition":"REFUSED / INNER_ACTION_EVIDENCE_STATUS_UNDETERMINED_PENDING_EXACT_ROOT_READBACK / NO_RULE2_CREDIT","kind":"CALLER_REFUSAL","schema":"mrie.rule194.node_repl_caller_result.v1"});
const exactSuccessResult = Object.freeze({"actionId":"e3c8bdb3268449c9bc41740f8873edb4","assurance":"REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION","attempt":"attempt-000001","exitClass":"CODE_0","highestVerifiedStage":"CONTROLLED_RETURN_READY","markerSequence":"COMPLETE","mode":"INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL","outcomeReceiptClass":"EXACT_BOUND_SUCCESS","terminalByteCount":786,"terminalDisposition":"INERT_REHEARSAL_SUCCESS","terminalSha256":"4FA3F637C7ECDA563CE7C919385FC0CD973ECF5826B5DBB75EC728789E6348DF","verifiedMarkerCount":9});
const exactControlledRefusalResult = Object.freeze({"actionId":"e3c8bdb3268449c9bc41740f8873edb4","assurance":"REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION","attempt":"attempt-000001","exitClass":"CODE_2","highestVerifiedStage":"CONTROLLED_RETURN_READY","markerSequence":"COMPLETE","mode":"INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL","outcomeReceiptClass":"EXACT_BOUND_REFUSAL","terminalByteCount":781,"terminalDisposition":"CONTROLLED_REFUSAL","terminalSha256":"2524CBAA5AB95E0951BAC74692297FFC03DC87CEDCB9BE61FE2D56161A514220","verifiedMarkerCount":9});
const outerFallbackText = '{"code":"OUTER_RESPONSE_ENVELOPE_REFUSED","disposition":"REFUSED / INNER_ACTION_EVIDENCE_STATUS_UNDETERMINED_PENDING_EXACT_ROOT_READBACK / NO_RULE2_CREDIT","kind":"OUTER_REFUSAL","schema":"mrie.rule194.node_repl_caller_result.v1"}';
const describeParsed = (value, expectedKeys) => {
  if (value === null || typeof value !== "object" || Array.isArray(value) ||
      Object.getPrototypeOf(value) !== Object.prototype) refuse();
  const keys = Reflect.ownKeys(value);
  if (keys.length !== expectedKeys.length) refuse();
  const descriptors = {};
  for (let index = 0; index < expectedKeys.length; index += 1) {
    if (keys[index] !== expectedKeys[index]) refuse();
    const descriptor = Object.getOwnPropertyDescriptor(value, expectedKeys[index]);
    if (!descriptor || !hasOwn.call(descriptor, "value") ||
        descriptor.enumerable !== true || descriptor.configurable !== true ||
        descriptor.writable !== true) refuse();
    descriptors[expectedKeys[index]] = descriptor;
  }
  return descriptors;
};
const exactParsedObject = (value, expected, keys) => {
  describeParsed(value, keys);
  for (const key of keys) if (value[key] !== expected[key]) refuse();
};
const validateReceipt = (value, origin) => {
  const fields = describeParsed(value, receiptKeys);
  if (fields.actionId.value !== "e3c8bdb3268449c9bc41740f8873edb4" ||
      fields.assurance.value !== "REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION" ||
      fields.attempt.value !== "attempt-000001" || fields.disposition.value !== "PREFLIGHT_REFUSAL" ||
      fields.mode.value !== "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL" ||
      fields.origin.value !== origin || fields.schema.value !== receiptSchema) refuse();
  if (origin === "CALLER") {
    const pair = callerCorrelations[fields.highestCompletedStage.value];
    if (!Array.isArray(pair) || pair.length !== 2 || pair[0] !== fields.refusalCode.value ||
        pair[1] !== fields.namespaceState.value) refuse();
  } else {
    const accepted = transportCorrelations.some((item) =>
      item[0] === fields.highestCompletedStage.value && item[1] === fields.refusalCode.value &&
      item[2] === fields.namespaceState.value);
    if (!accepted) refuse();
  }
};
const validateCallerText = (value) => {
  if (typeof value !== "string" || value.length < 1 || value.length > 4096 ||
      !/^[\x20-\x7E]+$/.test(value)) refuse();
  let parsed;
  try { parsed = JSON.parse(value); } catch { refuse(); }
  if (JSON.stringify(parsed) !== value) refuse();
  const keys = Reflect.ownKeys(parsed);
  if (keys.length === 4 && keys[0] === "code") {
    exactParsedObject(parsed, exactCallerFallback, ["code", "disposition", "kind", "schema"]);
    return;
  }
  if (keys.length !== 3 || keys[0] !== "kind") refuse();
  if (parsed.kind === "CALLER_PREFLIGHT_RECEIPT") {
    const fields = describeParsed(parsed, ["kind", "receipt", "schema"]);
    if (fields.schema.value !== schema) refuse();
    validateReceipt(fields.receipt.value, "CALLER");
  } else if (parsed.kind === "TRANSPORT_PREFLIGHT_RECEIPT") {
    const fields = describeParsed(parsed, ["kind", "receipt", "schema"]);
    if (fields.schema.value !== schema) refuse();
    validateReceipt(fields.receipt.value, "TRANSPORT");
  } else if (parsed.kind === "TRANSPORT_RESULT") {
    const fields = describeParsed(parsed, ["kind", "result", "schema"]);
    if (fields.schema.value !== schema) refuse();
    let accepted = true;
    try { exactParsedObject(fields.result.value, exactSuccessResult, resultKeys); }
    catch { accepted = false; }
    if (!accepted) exactParsedObject(fields.result.value, exactControlledRefusalResult, resultKeys);
  } else refuse();
};
const readToolText = (response) => {
  if (response === null || typeof response !== "object" || Array.isArray(response) ||
      Object.getPrototypeOf(response) !== Object.prototype) refuse();
  const keys = Reflect.ownKeys(response);
  if (keys.length !== 2 || !keys.includes("content") || !keys.includes("isError")) refuse();
  const errorDescriptor = Object.getOwnPropertyDescriptor(response, "isError");
  const contentDescriptor = Object.getOwnPropertyDescriptor(response, "content");
  for (const descriptor of [errorDescriptor, contentDescriptor]) {
    if (!descriptor || !hasOwn.call(descriptor, "value") || descriptor.enumerable !== true ||
        descriptor.configurable !== true || descriptor.writable !== true) refuse();
  }
  if (errorDescriptor.value !== false) refuse();
  const content = contentDescriptor.value;
  if (!Array.isArray(content) || Object.getPrototypeOf(content) !== Array.prototype) refuse();
  const contentKeys = Reflect.ownKeys(content);
  if (contentKeys.length !== 2 || contentKeys[0] !== "0" || contentKeys[1] !== "length") refuse();
  const lengthDescriptor = Object.getOwnPropertyDescriptor(content, "length");
  const itemDescriptor = Object.getOwnPropertyDescriptor(content, "0");
  if (!lengthDescriptor || !hasOwn.call(lengthDescriptor, "value") ||
      lengthDescriptor.value !== 1 || lengthDescriptor.enumerable !== false ||
      lengthDescriptor.configurable !== false || lengthDescriptor.writable !== true ||
      !itemDescriptor || !hasOwn.call(itemDescriptor, "value") ||
      itemDescriptor.enumerable !== true || itemDescriptor.configurable !== true ||
      itemDescriptor.writable !== true) refuse();
  const item = itemDescriptor.value;
  if (item === null || typeof item !== "object" || Array.isArray(item) ||
      Object.getPrototypeOf(item) !== Object.prototype) refuse();
  const itemKeys = Reflect.ownKeys(item);
  if (itemKeys.length !== 2 || !itemKeys.includes("text") || !itemKeys.includes("type")) refuse();
  const textDescriptor = Object.getOwnPropertyDescriptor(item, "text");
  const typeDescriptor = Object.getOwnPropertyDescriptor(item, "type");
  for (const descriptor of [textDescriptor, typeDescriptor]) {
    if (!descriptor || !hasOwn.call(descriptor, "value") || descriptor.enumerable !== true ||
        descriptor.configurable !== true || descriptor.writable !== true) refuse();
  }
  if (typeDescriptor.value !== "text" || typeof textDescriptor.value !== "string") refuse();
  return textDescriptor.value;
};
let outerText = outerFallbackText;
try {
  const resetResponse = await tools.mcp__node_repl__js_reset({});
  if (readToolText(resetResponse) !== "js kernel reset") refuse();
  const jsResponse = await tools.mcp__node_repl__js({
    code: callerSource,
    timeout_ms: 360000,
    title: "Execute accepted MRIE Rule 194 closed-preflight inert rehearsal",
  });
  const candidateText = readToolText(jsResponse);
  validateCallerText(candidateText);
  outerText = candidateText;
} catch {}
try { text(outerText); } catch {}'''
RULE194_OUTER_IDENTITY = (
    23_067,
    "E574B294B12691F85025CA3CF94EB81D4B26B1B1651854436BEB518641750DFD",
)

def test_rule191_bundle_is_immutable_and_rule194_never_reuses_it() -> None:
    for path, identity in RULE191_IDENTITIES.items():
        assert _identity(path) == identity
    for path, identity in RULE194_IDENTITIES.items():
        assert _identity(path) == identity
    entry = _text(ENTRY)
    transport = _text(TRANSPORT)
    assert OLD_ACTION_ID not in entry
    assert OLD_ACTION_ID not in transport
    assert "phase3d_rule191_public_official_document_text_marker_transport.mjs" not in entry
    assert "phase3d_rule191_public_official_document_text_marker_transport.mjs" not in transport
    assert ACTION_ID in transport
    assert not ACTION_ROOT.parent.exists()


def test_rule194_plan_has_exact_27_field_rebinding_and_26_value_delta() -> None:
    old_raw = RULE191_PLAN.read_bytes()
    new_raw = RULE194_PLAN.read_bytes()
    for raw in (old_raw, new_raw):
        assert raw.isascii() and raw.endswith(b"\n") and b"\r" not in raw
    old = json.loads(old_raw)
    new = json.loads(new_raw)
    assert isinstance(old, dict) and isinstance(new, dict)
    assert len(old) == len(new) == 70
    assert tuple(old) == tuple(sorted(old))
    assert tuple(new) == tuple(sorted(new))
    assert old_raw == _canonical_ascii(old, terminal_lf=True)
    assert new_raw == _canonical_ascii(new, terminal_lf=True)
    changed = {key for key in old if old[key] != new[key]}
    assert changed == set(PLAN_REBINDING_FIELDS) - {"entry_byte_count"}
    assert len(PLAN_REBINDING_FIELDS) == 27
    assert len(changed) == 26
    assert old["entry_byte_count"] == new["entry_byte_count"] == 82_121
    assert old["attempt"] == new["attempt"] == ATTEMPT
    assert new["action_id"] == ACTION_ID
    assert new["entry_marker_schema"] == MARKER_SCHEMA
    assert new["schema"] == PLAN_SCHEMA
    assert new["terminal_schema"] == TERMINAL_SCHEMA
    assert new["entry_sha256"] == RULE194_IDENTITIES[ENTRY][1]
    assert new["transport_byte_count"] == RULE194_IDENTITIES[TRANSPORT][0]
    assert new["transport_sha256"] == RULE194_IDENTITIES[TRANSPORT][1]


def test_rule194_entry_preserves_the_exact_rule191_marker_protocol() -> None:
    current = _text(ENTRY)
    predecessor = _text(RULE191_ENTRY)
    expected = tuple(tuple(record) for record in MARKER_RECORDS)
    assert MARKER_STREAM_IDENTITY == (
        len(MARKER_STREAM),
        hashlib.sha256(MARKER_STREAM).hexdigest().upper(),
    )
    assert _numeric_arrays(current)[:9] == expected
    assert _numeric_arrays(predecessor)[:9] == expected
    assert current.count("Write-MrieRule194Marker") == predecessor.count(
        "Write-MrieRule191Marker"
    )
    for record in MARKER_RECORDS:
        assert record.decode("ascii").strip() not in current
    assert MARKER_SCHEMA in current
    assert "RULE194_MARKER_ORDER_REFUSED" in current
    assert "RULE194_MARKER_INDEX_REFUSED" in current


def test_closed_receipt_domains_are_exact_unique_ascii_and_bounded() -> None:
    all_codes: set[str] = set()
    all_pairs: set[tuple[str, str, str, str]] = set()
    for origin, correlations in (
        ("CALLER", CALLER_FAILURE_TUPLES),
        ("TRANSPORT", TRANSPORT_FAILURE_TUPLES),
    ):
        for correlation in correlations:
            receipt = _receipt(origin, correlation)
            assert tuple(receipt) == RECEIPT_KEYS
            assert receipt["namespaceState"] in NAMESPACE_STATES
            assert receipt["refusalCode"] not in all_codes
            all_codes.add(str(receipt["refusalCode"]))
            pair = (origin, *correlation)
            assert pair not in all_pairs
            all_pairs.add(pair)
            raw = _canonical_ascii(receipt)
            assert raw.isascii() and b"\n" not in raw and len(raw) <= 768
            assert all(
                forbidden not in receipt
                for forbidden in (
                    "error",
                    "message",
                    "stack",
                    "path",
                    "sha256",
                    "bytes",
                    "diagnostic",
                )
            )


def test_descriptor_model_rejects_extra_symbol_accessor_and_mutable_members() -> None:
    valid = tuple((key, _OwnData(key)) for key in RECEIPT_KEYS)
    assert _accept_exact_frozen_own_data(valid, RECEIPT_KEYS)
    assert not _accept_exact_frozen_own_data(
        valid + (("extra", _OwnData(1)),), RECEIPT_KEYS
    )
    assert not _accept_exact_frozen_own_data(
        valid[:-1] + ((_SymbolKey("hidden"), _OwnData(1)),), RECEIPT_KEYS
    )
    assert not _accept_exact_frozen_own_data(
        valid[:-1] + ((RECEIPT_KEYS[-1], _OwnData(1, accessor=True)),),
        RECEIPT_KEYS,
    )
    for replacement in (
        _OwnData(1, enumerable=False),
        _OwnData(1, configurable=True),
        _OwnData(1, writable=True),
    ):
        assert not _accept_exact_frozen_own_data(
            valid[:-1] + ((RECEIPT_KEYS[-1], replacement),), RECEIPT_KEYS
        )


def test_transport_contract_model_rejects_order_value_and_descriptor_drift() -> None:
    valid = tuple(
        (key, _OwnData(TRANSPORT_CONTRACT_VALUES[key]))
        for key in TRANSPORT_CONTRACT_KEYS
    )
    assert _accept_exact_transport_contract(valid)
    assert not _accept_exact_transport_contract(valid[::-1])
    assert not _accept_exact_transport_contract(
        valid + (("extra", _OwnData("extra")),)
    )
    assert not _accept_exact_transport_contract(
        valid[:-1] + ((_SymbolKey("hidden"), _OwnData("hidden")),)
    )
    assert not _accept_exact_transport_contract(
        valid[:-1]
        + ((TRANSPORT_CONTRACT_KEYS[-1], _OwnData("wrong-schema")),)
    )
    for replacement in (
        _OwnData(TERMINAL_SCHEMA, accessor=True),
        _OwnData(TERMINAL_SCHEMA, enumerable=False),
        _OwnData(TERMINAL_SCHEMA, configurable=True),
        _OwnData(TERMINAL_SCHEMA, writable=True),
    ):
        assert not _accept_exact_transport_contract(
            valid[:-1] + ((TRANSPORT_CONTRACT_KEYS[-1], replacement),)
        )


def test_raw_mcp_validator_accepts_both_orders_and_rejects_every_surplus_key() -> None:
    assert _accept_raw_mcp_keys(("content", "isError"))
    assert _accept_raw_mcp_keys(("isError", "content"))
    assert not _accept_raw_mcp_keys(("content",))
    assert not _accept_raw_mcp_keys(("content", "isError", "extra"))
    assert not _accept_raw_mcp_keys(("content", _SymbolKey("hidden")))
    assert not _accept_raw_mcp_keys(("content", "content"))


def test_transport_uses_proven_node_os_and_closed_pre_namespace_gates() -> None:
    source = _text(TRANSPORT)
    assert 'import { arch, platform } from "node:os";' in source
    assert "arch()" in source and "platform()" in source
    assert "process.arch" not in source and "process.platform" not in source
    assert "pathToFileURL" in source
    assert (
        "lowerPath(import.meta.url) !==\n"
        "      lowerPath(pathToFileURL(FRESH_TRANSPORT_PATH).href)"
    ) in source
    assert "lowerPath(path.win32.normalize(IMPORTED_TRANSPORT_PATH))" in source
    assert "lowerPath(path.win32.normalize(FRESH_TRANSPORT_PATH))" in source
    for name in (
        "consumeProcessGlobalOnceGuard",
        "assertRuntimePlatformArchContract",
        "assertImportUrlAndPathContract",
        "transportRefusalCodeForStage",
        "makeTransportPreflightReceipt",
        "validatePlanAndPreflight",
        "createActionNamespace",
        "runRule194PublicOfficialDocumentTextTransport",
    ):
        assert _function_block(source, name)
    runtime_gate = _function_block(source, "assertRuntimePlatformArchContract")
    assert 'platform() !== "win32"' in runtime_gate
    assert 'arch() !== "x64"' in runtime_gate
    mapping = _function_block(source, "transportRefusalCodeForStage")
    assert 'default: refuse("TRANSPORT_PREFLIGHT_STAGE_INVALID")' in mapping
    receipt_builder = _function_block(source, "makeTransportPreflightReceipt")
    assert "Reflect.ownKeys" not in receipt_builder
    assert "Object.defineProperties(receipt" in receipt_builder
    assert "return Object.freeze(receipt)" in receipt_builder
    assert "configurable:" not in receipt_builder
    assert "writable:" not in receipt_builder
    for forbidden in (
        "error",
        "message",
        "stack",
        "path",
        "diagnostic",
        "cause",
    ):
        assert forbidden not in receipt_builder.casefold()
    for stage, code, state in TRANSPORT_FAILURE_TUPLES:
        assert stage in source
        assert code in source
        assert state in source
    for key in RECEIPT_KEYS:
        assert key in receipt_builder


def test_import_identity_reference_accepts_case_only_and_refuses_real_drift() -> None:
    expected_url = (
        "file:///C:/Projects/Market%20Rotation%20Intelligence%20Engine/scripts/"
        "phase3d_rule194_public_official_document_text_marker_transport.mjs"
    )
    expected_path = str(TRANSPORT)
    assert _accept_case_only_import_equivalence(
        expected_url.swapcase(),
        expected_url,
        expected_path.swapcase(),
        expected_path,
    )
    assert _accept_case_only_import_equivalence(
        expected_url,
        expected_url,
        expected_path.replace("\\", "\\\\"),
        expected_path,
    )
    assert not _accept_case_only_import_equivalence(
        expected_url.replace("rule194", "rule194"),
        expected_url,
        expected_path,
        expected_path,
    )
    assert not _accept_case_only_import_equivalence(
        expected_url,
        expected_url,
        expected_path + ".other",
        expected_path,
    )


def test_first_action_root_mkdir_has_closed_absence_or_unproved_readback() -> None:
    source = _text(TRANSPORT)
    runner = _function_block(source, "runRule194PublicOfficialDocumentTextTransport")
    namespace = _function_block(source, "createActionNamespace")
    _ordered(
        runner,
        "assertRuntimePlatformArchContract",
        "assertImportUrlAndPathContract",
        "validatePlanAndPreflight",
        "createActionNamespace",
        "runHost(",
    )
    _ordered(
        namespace,
        'completeStage("NAMESPACE_START_DEADLINE_ACCEPTED")',
        'completeStage("NAMESPACE_PARENT_ACCEPTED")',
        'completeStage("ACTION_ROOT_ABSENCE_ACCEPTED")',
        "await mkdir(actionIdRoot",
    )
    prefix = namespace[: namespace.index("await mkdir(actionIdRoot")]
    assert "spawn(" not in prefix
    assert "publishTerminalCreateOnce" not in prefix
    assert "runHost(" not in prefix
    suffix = namespace[namespace.index("await mkdir(actionIdRoot") :]
    for required in (
        "ACTION_ROOT_CREATE_REFUSED_ABSENCE_PROVED",
        "ABSENCE_PROVED_AFTER_CREATE_REFUSAL",
        "ACTION_ROOT_CREATE_REFUSED_STATE_UNPROVED",
        "STATE_UNPROVED_AFTER_CREATE_REFUSAL",
    ):
        assert required in suffix
    assert 'throw normalizeRefusal(error, "ACTION_NAMESPACE_CREATE_FAILED")' in suffix
    assert "retry" not in namespace.casefold()
    assert namespace.count("mkdir(actionIdRoot") == 1
    assert source.index("mkdir(actionIdRoot") < source.index("mkdir(plan.action_root")


def test_success_path_continues_original_host_and_terminal_predicates() -> None:
    source = _text(TRANSPORT)
    runner = _function_block(source, "runRule194PublicOfficialDocumentTextTransport")
    _ordered(
        runner,
        "createActionNamespace(",
        "runHost(",
        "verifyPostRunBindings",
        "buildRule191TerminalRecord",
        "publishTerminalCreateOnce",
    )
    terminal = _function_block(source, "buildRule191TerminalRecord")
    for required in (
        'marker.sequence === "COMPLETE"',
        "marker.verifiedCount === ENTRY_MARKER_COUNT",
        'marker.highestStage === "CONTROLLED_RETURN_READY"',
        "processState.stdout.endObserved",
        "processState.stdout.closeObserved",
        "!processState.stdout.unexpected",
        "!processState.stderr.present",
        "processState.spawnObserved",
        "processState.exitObserved",
        "processState.closeObserved",
        'exitClass === "CODE_0"',
        'outcomeReceipt === "EXACT_BOUND_SUCCESS"',
        'exitClass === "CODE_2"',
        'outcomeReceipt === "EXACT_BOUND_REFUSAL"',
        "sentinelsAbsent",
        "postRunBindingsVerified",
    ):
        assert required in terminal
    for forbidden in (
        "stdout_byte_count",
        "stdout_sha256",
        "stderr_byte_count",
        "stderr_sha256",
        "exception_message",
        "stack",
        "timestamp",
    ):
        assert forbidden not in terminal


def test_terminal_success_and_controlled_refusal_tuples_are_deterministic() -> None:
    success = _canonical_ascii(_terminal_record(controlled_refusal=False), terminal_lf=True)
    refusal = _canonical_ascii(_terminal_record(controlled_refusal=True), terminal_lf=True)
    assert (
        len(success),
        hashlib.sha256(success).hexdigest().upper(),
    ) == (
        786,
        "4FA3F637C7ECDA563CE7C919385FC0CD973ECF5826B5DBB75EC728789E6348DF",
    )
    assert (
        len(refusal),
        hashlib.sha256(refusal).hexdigest().upper(),
    ) == (
        781,
        "2524CBAA5AB95E0951BAC74692297FFC03DC87CEDCB9BE61FE2D56161A514220",
    )
    assert success.endswith(b"\n") and success.count(b"\n") == 1
    assert refusal.endswith(b"\n") and refusal.count(b"\n") == 1
    assert success == _canonical_ascii(
        _terminal_record(controlled_refusal=False), terminal_lf=True
    )
    assert refusal == _canonical_ascii(
        _terminal_record(controlled_refusal=True), terminal_lf=True
    )
    success_result = _success_result(controlled_refusal=False)
    refusal_result = _success_result(controlled_refusal=True)
    assert tuple(success_result) == SUCCESS_RESULT_KEYS
    assert tuple(refusal_result) == SUCCESS_RESULT_KEYS
    assert success_result["terminalByteCount"] == len(success)
    assert refusal_result["terminalByteCount"] == len(refusal)
    assert success_result["terminalSha256"] == hashlib.sha256(success).hexdigest().upper()
    assert refusal_result["terminalSha256"] == hashlib.sha256(refusal).hexdigest().upper()


def test_fixed_caller_and_outer_fallbacks_are_exact_canonical_closed_objects() -> None:
    caller = _fallback(outer=False)
    outer = _fallback(outer=True)
    assert tuple(caller) == FALLBACK_KEYS
    assert tuple(outer) == FALLBACK_KEYS
    assert caller == {
        "code": "CALLER_ENVELOPE_REFUSED",
        "disposition": REFUSAL_DISPOSITION,
        "kind": "CALLER_REFUSAL",
        "schema": CALLER_SCHEMA,
    }
    assert outer == {
        "code": "OUTER_RESPONSE_ENVELOPE_REFUSED",
        "disposition": REFUSAL_DISPOSITION,
        "kind": "OUTER_REFUSAL",
        "schema": CALLER_SCHEMA,
    }
    for value in (caller, outer):
        raw = _canonical_ascii(value)
        assert raw.isascii() and b"\n" not in raw and len(raw) < 512


def test_caller_literal_is_exact_one_import_one_runner_and_bare_catch_only() -> None:
    source = RULE194_CALLER_SOURCE
    assert _direct_raw_literal("RULE194_CALLER_SOURCE") == source
    raw = source.encode("ascii")
    assert (len(raw), hashlib.sha256(raw).hexdigest().upper()) == (
        RULE194_CALLER_IDENTITY
    )
    assert not raw.endswith(b"\n") and b"\r" not in raw
    assert source.count("await import(") == 1
    assert source.count("await runner(") == 1
    assert source.count("nodeRepl.write(") == 1
    assert source.count(OLD_ACTION_ID) == 0
    assert source.count(ACTION_ID) >= 4
    assert re.search(r"catch\s*\(", source) is None
    assert source.count("catch {") >= 5
    for forbidden in (
        ".message",
        ".stack",
        "String(error",
        "JSON.stringify(error",
        "error.code",
    ):
        assert forbidden not in source
    for stage, code, state in CALLER_FAILURE_TUPLES:
        assert stage in source
        assert code in source
        assert state in source
    for stage, code, state in TRANSPORT_FAILURE_TUPLES:
        assert stage in source
        assert code in source
        assert state in source
    for token in (
        "CALLER_PREFLIGHT_RECEIPT",
        "TRANSPORT_PREFLIGHT_RECEIPT",
        "TRANSPORT_RESULT",
        "CALLER_ENVELOPE_REFUSED",
        'receipt.refusalCode === "TRANSPORT_CLOCK_REFUSED"',
        'receipt.refusalCode === "TRANSPORT_ONCE_GUARD_REFUSED"',
        'observedGuard !== "CONSUMED"',
        "exactSuccessResult",
        "exactControlledRefusalResult",
    ):
        assert token in source
    assert "Reflect.ownKeys" in source
    assert "Object.getOwnPropertyDescriptor" in source
    contract_keys_json = json.dumps(TRANSPORT_CONTRACT_KEYS, separators=(",", ":"))
    contract_values_json = json.dumps(
        TRANSPORT_CONTRACT_VALUES,
        ensure_ascii=True,
        separators=(",", ":"),
    )
    assert f"const contractKeys = Object.freeze({contract_keys_json});" in source
    assert f"const exactTransportContract = Object.freeze({contract_values_json});" in source
    _ordered(
        source,
        "const names = Object.getOwnPropertyNames(module)",
        'names[0] !== "rule194PublicOfficialDocumentTextMarkerTransportContract"',
        'names[1] !== "runRule194PublicOfficialDocumentTextTransport"',
        "exactObject(module.rule194PublicOfficialDocumentTextMarkerTransportContract",
        'stage = "CALLER_EXPORT_SURFACE_ACCEPTED"',
        'stage = "CALLER_ONCE_POSTIMPORT_ABSENCE_ACCEPTED"',
    )
    assert "exactTransportContract, contractKeys" in source
    assert "describe(value, keys, true)" in source
    assert "Object.isFrozen(value)" in source
    assert PLAN_PATH.replace("\\", "\\\\") in source
    assert RULE194_IDENTITIES[RULE194_PLAN][1] in source


def test_outer_literal_is_exact_one_reset_one_js_and_accepts_both_key_orders() -> None:
    source = RULE194_OUTER_SOURCE
    assert _direct_raw_literal("RULE194_OUTER_SOURCE") == source
    raw = source.encode("ascii")
    assert (len(raw), hashlib.sha256(raw).hexdigest().upper()) == (
        RULE194_OUTER_IDENTITY
    )
    assert not raw.endswith(b"\n") and b"\r" not in raw
    assert source.count(RULE194_CALLER_SOURCE) == 1
    assert source.count("tools.mcp__node_repl__js_reset(") == 1
    assert source.count("tools.mcp__node_repl__js({") == 1
    assert source.count("await import(") == 1
    assert source.count("await runner(") == 1
    assert source.count("timeout_ms: 360000") == 1
    assert re.search(r"catch\s*\(", source) is None
    assert 'keys.includes("content")' in source
    assert 'keys.includes("isError")' in source
    assert 'keys[0] === "content"' not in source
    assert 'keys[0] === "isError"' not in source
    for token in (
        "CALLER_PREFLIGHT_RECEIPT",
        "TRANSPORT_PREFLIGHT_RECEIPT",
        "TRANSPORT_RESULT",
        "CALLER_REFUSAL",
        "OUTER_RESPONSE_ENVELOPE_REFUSED",
        "OUTER_REFUSAL",
        "JSON.parse(value)",
        "JSON.stringify(parsed) !== value",
        'descriptor.configurable !== true',
        'descriptor.writable !== true',
        'lengthDescriptor.configurable !== false',
        'lengthDescriptor.writable !== true',
    ):
        assert token in source
    for forbidden in (
        ".message",
        ".stack",
        "String(error",
        "JSON.stringify(error",
        "error.code",
    ):
        assert forbidden not in source


def test_rule194_is_inert_and_has_no_retry_external_or_protected_surface() -> None:
    combined = _text(ENTRY) + _text(TRANSPORT)
    assert "application_retry_count" in combined
    assert re.search(r"application_retry_count\s*[:=]\s*0", combined)
    for forbidden in (
        "diagnostic_stderr_path",
        "raw-child-stderr",
        "Invoke-WebRequest",
        "Invoke-RestMethod",
        "fetch(",
        "https://api.",
        "https://github.com",
        "old stock app builds/BREAKOUT (live).lnk",
    ):
        assert forbidden not in combined
    assert combined.casefold().count('"old stock app builds"') == 2
    assert '".venv"' in combined and '"data"' in combined

def test_rule194_printable_ascii_guard_has_runtime_range_semantics():
    direct = RULE194_CALLER_SOURCE
    outer = RULE194_OUTER_SOURCE
    good_guard = r'!/^[\x20-\x7E]+$/.test(callerText)'
    good_range = r'/^[\x20-\x7E]+$/'
    broken_guard = r'!/^[\\x20-\\x7E]+$/.test(callerText)'
    broken_range = r'/^[\\x20-\\x7E]+$/'
    assert direct.count(good_guard) == 1
    assert outer.count(good_guard) == 1
    assert direct.count(good_range) == 1
    assert outer.count(good_range) == 2
    assert broken_guard not in direct
    assert broken_guard not in outer
    assert broken_range not in direct
    assert broken_range not in outer
    assert "`" not in direct
    assert "${" not in direct
    assert f"const callerSource = String.raw`{direct}`;" in outer

    def admitted(value: str) -> bool:
        return bool(value) and all(0x20 <= ord(character) <= 0x7E for character in value)

    printable = "".join(chr(value) for value in range(0x20, 0x7F))
    assert admitted(printable)
    for rejected in ("", chr(0), chr(0x1F), chr(0x7F), chr(10), chr(13), chr(0x80), chr(0xE9)):
        assert not admitted(rejected)


def test_rule194_receipt_descriptors_precede_every_receipt_value_observation():
    branch_token = 'if (keys.length === receiptKeys.length && keys[0] === "actionId") {'
    wrapper_token = 'wrapper = Object.freeze({kind: "TRANSPORT_PREFLIGHT_RECEIPT"'
    describe_token = "const receipt = describe(result, receiptKeys, true);"
    guard_token = "const observedGuard = guardState();"
    read_token = "receipt.refusalCode"
    stage_token = 'stage = "CALLER_ONCE_POSTRUN_ACCEPTED";'
    validate_token = "validateTransportReceipt(receipt);"
    for source in (RULE194_CALLER_SOURCE, RULE194_OUTER_SOURCE):
        start = source.index(branch_token)
        end = source.index(wrapper_token, start)
        branch = source[start:end]
        assert branch.count(describe_token) == 1
        assert branch.count("result") == 1
        assert "result." not in branch
        assert "result[" not in branch
        assert branch.index(describe_token) < branch.index(guard_token)
        assert branch.index(guard_token) < branch.index(read_token)
        assert branch.index(read_token) < branch.index(stage_token)
        assert branch.index(stage_token) < branch.index(validate_token)

def test_rule194_transport_is_exact_rule193_successor_with_only_process_gate_deletion():
    predecessor_path = ROOT / "scripts" / "phase3d_rule193_public_official_document_text_marker_transport.mjs"
    predecessor = predecessor_path.read_text(encoding="utf-8")
    source = TRANSPORT_PATH.read_text(encoding="utf-8")
    old_predicate = "\n".join((
        "  if (",
        '    typeof process !== "object" ||',
        "    process === null ||",
        '    platform() !== "win32" ||',
        '    arch() !== "x64"',
        "  ) {",
    ))
    new_predicate = "\n".join((
        "  if (",
        '    platform() !== "win32" ||',
        '    arch() !== "x64"',
        "  ) {",
    ))
    assert predecessor.count(old_predicate) == 1
    expected = (
        predecessor
        .replace("Rule 193", "Rule 194")
        .replace("RULE193", "RULE194")
        .replace("Rule193", "Rule194")
        .replace("rule193", "rule194")
        .replace("1a941364b29647639684aa634667567c", "e3c8bdb3268449c9bc41740f8873edb4")
        .replace(old_predicate, new_predicate)
    )
    assert source == expected


def test_rule194_runtime_gate_uses_only_imported_node_os_and_preserves_refusal_frontier():
    source = TRANSPORT_PATH.read_text(encoding="utf-8")
    assert 'import { arch, platform } from "node:os";' in source
    start = source.index("function assertRuntimePlatformArchContract()")
    end = source.index("function assertImportUrlAndPathContract()", start)
    gate = source[start:end]
    assert gate.count("platform()") == 1
    assert gate.count("arch()") == 1
    assert 'platform() !== "win32"' in gate
    assert 'arch() !== "x64"' in gate
    assert 'refuse("RUNTIME_PLATFORM_REFUSED")' in gate
    assert "typeof process" not in gate
    assert "process === null" not in gate
    assert "process.platform" not in source
    assert "process.arch" not in source
    assert 'from "node:process"' not in source
    assert re.search(r"\bprocess\b", gate) is None
    _ordered(
        source,
        "consumeProcessGlobalOnceGuard();",
        'advanceStage("ONCE_GUARD_CONSUMED");',
        "assertRuntimePlatformArchContract();",
        'advanceStage("RUNTIME_PLATFORM_ARCH_ACCEPTED");',
        "assertImportUrlAndPathContract();",
    )
    assert 'case "ONCE_GUARD_CONSUMED": return "RUNTIME_PLATFORM_ARCH_REFUSED";' in source

    def accepted(platform_value: str, arch_value: str, ambient_process: object) -> bool:
        del ambient_process
        return platform_value == "win32" and arch_value == "x64"

    for ambient in (None, object(), "hidden", 0):
        assert accepted("win32", "x64", ambient)
        assert not accepted("win32", "arm64", ambient)
        assert not accepted("linux", "x64", ambient)
        assert not accepted("darwin", "x64", ambient)
