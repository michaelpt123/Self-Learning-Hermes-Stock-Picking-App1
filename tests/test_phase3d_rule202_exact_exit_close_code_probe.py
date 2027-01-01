from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(r"C:\Projects\Market Rotation Intelligence Engine")
ACTION_ID = "db8f724dce034b0cba709031d9d0e25a"
ATTEMPT = "attempt-000001"
MODE = "EXACT_EXIT_CLOSE_CODE_OBSERVATION_PROBE"
PLAN_SHA256 = "63F8376DB69139EB268039FF1CBF0C6FCF75D4680932DE5D8CCB8BA52FF08223"
ENTRY = ROOT / "scripts" / "phase3d_rule202_exact_exit_close_code_probe_entry.ps1"
TRANSPORT = ROOT / "scripts" / "phase3d_rule202_exact_exit_close_code_probe_transport.mjs"
PLAN = (
    ROOT
    / "reports"
    / "phase3d-rule202-exact-exit-close-code-probe"
    / "plans"
    / "exact-exit-close-code-observation-frontier"
    / ACTION_ID
    / ATTEMPT
    / "action-plan.json"
)

EXPECTED_ENTRY = b""
EXPECTED_ENTRY_SHA256 = "E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855"

RECEIPT_KEYS = [
    "actionId",
    "assurance",
    "attempt",
    "disposition",
    "externalAuthorityConsumed",
    "highestCompletedStage",
    "kind",
    "mode",
    "namespaceState",
    "refusalCode",
    "rule2Credit",
    "rule202ExecutionAuthorityConsumed",
    "schema",
    "stageAStatus",
]
RESULT_KEYS = [
    "actionId",
    "assurance",
    "attempt",
    "causalInference",
    "codeObservationScope",
    "disposition",
    "entryExecution",
    "entryFileOpen",
    "entryInterpretation",
    "externalAuthorityConsumed",
    "highestCompletedStage",
    "hostCloseObserved",
    "hostExitDisposition",
    "kind",
    "inferenceScope",
    "mode",
    "namespaceState",
    "nodeCloseEventCodeInteger",
    "nodeCloseEventCodeKind",
    "nodeCloseEventObserved",
    "nodeCloseEventSignalObserved",
    "nodeExitCloseCodeRelation",
    "nodeExitEventCodeInteger",
    "nodeExitEventCodeKind",
    "nodeExitEventObserved",
    "nodeExitEventSignalObserved",
    "osExitStatusAuthenticated",
    "refusalCode",
    "rule2Credit",
    "rule202ExecutionAuthorityConsumed",
    "schema",
    "scriptBodyReachability",
    "stageAStatus",
    "staticPayloadClass",
    "stderrPresence",
    "stdoutStatus",
    "successClaim",
    "terminalByteCount",
    "terminalSha256",
]

RULE202_CALLER_SOURCE = r'''"use strict";
const AUTHORIZED_ROOT = "C:\\Projects\\Market Rotation Intelligence Engine";
const ACTION_ID = "db8f724dce034b0cba709031d9d0e25a";
const ATTEMPT = "attempt-000001";
const MODE = "EXACT_EXIT_CLOSE_CODE_OBSERVATION_PROBE";
const PLAN_SHA256 = "63F8376DB69139EB268039FF1CBF0C6FCF75D4680932DE5D8CCB8BA52FF08223";
const ASSURANCE = "REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION";
const TRANSPORT_URL = "file:///C:/Projects/Market%20Rotation%20Intelligence%20Engine/scripts/phase3d_rule202_exact_exit_close_code_probe_transport.mjs";
const ONCE_GUARD = Symbol.for("mrie.rule202.exact_exit_close_code_probe.once");
const RECEIPT_KEYS = Object.freeze(["actionId","assurance","attempt","disposition","externalAuthorityConsumed","highestCompletedStage","kind","mode","namespaceState","refusalCode","rule2Credit","rule202ExecutionAuthorityConsumed","schema","stageAStatus"]);
const RESULT_KEYS = Object.freeze(["actionId","assurance","attempt","causalInference","codeObservationScope","disposition","entryExecution","entryFileOpen","entryInterpretation","externalAuthorityConsumed","highestCompletedStage","hostCloseObserved","hostExitDisposition","inferenceScope","kind","mode","namespaceState","nodeCloseEventCodeInteger","nodeCloseEventCodeKind","nodeCloseEventObserved","nodeCloseEventSignalObserved","nodeExitCloseCodeRelation","nodeExitEventCodeInteger","nodeExitEventCodeKind","nodeExitEventObserved","nodeExitEventSignalObserved","osExitStatusAuthenticated","refusalCode","rule2Credit","rule202ExecutionAuthorityConsumed","schema","scriptBodyReachability","stageAStatus","staticPayloadClass","stderrPresence","stdoutStatus","successClaim","terminalByteCount","terminalSha256"]);
const RECEIPT_TUPLES = Object.freeze([
  "TRANSPORT_ENTERED|NOT_CONTACTED|MONOTONIC_CLOCK_REFUSED",
  "CLOCK_ACCEPTED|NOT_CONTACTED|TRANSPORT_ONCE_GUARD_ALREADY_CONSUMED",
  "CLOCK_ACCEPTED|NOT_CONTACTED|TRANSPORT_ONCE_GUARD_UNAVAILABLE",
  "ONCE_GUARD_CONSUMED|NOT_CONTACTED|RUNTIME_PLATFORM_ARCH_REFUSED",
  "ONCE_GUARD_CONSUMED|NOT_CONTACTED|TRANSPORT_IMPORT_IDENTITY_REFUSED",
  "RUNTIME_AND_IMPORT_ACCEPTED|NOT_CONTACTED|OPTIONS_CONTRACT_REFUSED",
  "RUNTIME_AND_IMPORT_ACCEPTED|NOT_CONTACTED|OPTIONS_PLAN_IDENTITY_REFUSED",
  "OPTIONS_ACCEPTED|NOT_CONTACTED|MONOTONIC_CLOCK_REFUSED",
  "OPTIONS_ACCEPTED|NOT_CONTACTED|PREFLIGHT_DEADLINE_EXPIRED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_READ_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_SHA256_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_ENCODING_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_JSON_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_CANONICAL_FORM_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_KEY_INVENTORY_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_CONTRACT_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|ENTRY_IDENTITY_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|TRANSPORT_IDENTITY_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_PATH_REFUSED",
  "PLAN_ACCEPTED|NOT_CONTACTED|ENTRY_IDENTITY_REFUSED",
  "ENTRY_IDENTITY_ACCEPTED|NOT_CONTACTED|TRANSPORT_IDENTITY_REFUSED",
  "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|MONOTONIC_CLOCK_REFUSED",
  "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|PREFLIGHT_DEADLINE_EXPIRED",
  "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|ACTION_NAMESPACE_ANCESTOR_REFUSED",
  "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|ACTION_ID_ROOT_NOT_ABSENT",
  "TRANSPORT_ENTERED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "CLOCK_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "ONCE_GUARD_CONSUMED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "RUNTIME_AND_IMPORT_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "OPTIONS_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "PLAN_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "ENTRY_IDENTITY_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED"
]);
const RESULT_TUPLES = Object.freeze([
  "ZERO_BYTE_BOUND_ARGUMENT_OBSERVATION_COMPLETED|EMPTY|ABSENT|NONE",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|ABSENT|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|PRESENT|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|UNPROVED|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|ABSENT|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|PRESENT|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|UNPROVED|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|ABSENT|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|PRESENT|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|UNPROVED|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|ABSENT|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|PRESENT|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|UNPROVED|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|ABSENT|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|PRESENT|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|UNPROVED|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|ABSENT|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|PRESENT|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|UNPROVED|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|ABSENT|STDOUT_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|PRESENT|STDOUT_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|UNPROVED|STDOUT_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|ABSENT|STDOUT_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|PRESENT|STDOUT_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|UNPROVED|STDOUT_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|PRESENT|STDERR_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|UNPROVED|STDERR_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|ABSENT|CONTROLLED_EXIT_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|ABSENT|TEMP_ROOT_EMPTY_STATE_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|ABSENT|POST_RUN_IDENTITY_REFUSED"
]);
function fail() {
  throw new Error("RULE202_CALLER_REFUSED");
}
function same(left, right) {
  return left.length === right.length && left.every((value, index) => value === right[index]);
}
function admitFrozen(value, expected) {
  if (value === null || typeof value !== "object" || Array.isArray(value) || !Object.isFrozen(value)) fail();
  const prototype = Object.getPrototypeOf(value);
  if (prototype !== Object.prototype && prototype !== null) fail();
  const ownKeys = Reflect.ownKeys(value);
  if (ownKeys.some((key) => typeof key !== "string")) fail();
  if (!same([...ownKeys].sort(), [...expected].sort())) fail();
  const descriptors = Object.getOwnPropertyDescriptors(value);
  const admitted = Object.create(null);
  for (const key of expected) {
    const descriptor = descriptors[key];
    if (
      descriptor === undefined ||
      !("value" in descriptor) ||
      descriptor.get !== undefined ||
      descriptor.set !== undefined ||
      descriptor.enumerable !== true ||
      descriptor.configurable !== false ||
      descriptor.writable !== false
    ) fail();
    admitted[key] = descriptor.value;
  }
  return admitted;
}
function validateCommon(value) {
  if (
    value.actionId !== ACTION_ID ||
    value.assurance !== ASSURANCE ||
    value.attempt !== ATTEMPT ||
    value.mode !== MODE ||
    value.externalAuthorityConsumed !== false ||
    value.rule2Credit !== "NONE" ||
    value.rule202ExecutionAuthorityConsumed !== true ||
    value.stageAStatus !== "NOT_EXECUTED"
  ) fail();
}
function validateReceipt(value) {
  const admitted = admitFrozen(value, RECEIPT_KEYS);
  validateCommon(admitted);
  const tuple = admitted.highestCompletedStage + "|" + admitted.namespaceState + "|" + admitted.refusalCode;
  if (
    admitted.kind !== "EXACT_EXIT_CLOSE_CODE_PROBE_PREFLIGHT_RECEIPT" ||
    admitted.schema !== "mrie.rule202.exact_exit_close_code_probe.preflight_receipt.v1" ||
    admitted.disposition !== "PREFLIGHT_REFUSAL" ||
    !RECEIPT_TUPLES.includes(tuple)
  ) fail();
  return admitted;
}
function validateNodeEventCode(kind, integerValue, observed, signalObserved) {
  if (typeof observed !== "boolean" || typeof signalObserved !== "boolean") fail();
  if (kind === "NOT_OBSERVED") {
    if (observed || signalObserved || integerValue !== null) fail();
    return;
  }
  if (!observed) fail();
  if (kind === "NULL" || kind === "INVALID") {
    if (integerValue !== null) fail();
    return;
  }
  if (
    kind !== "INTEGER" ||
    !Number.isSafeInteger(integerValue) ||
    Object.is(integerValue, -0)
  ) fail();
}
function validateExitCloseObservation(value) {
  validateNodeEventCode(
    value.nodeExitEventCodeKind,
    value.nodeExitEventCodeInteger,
    value.nodeExitEventObserved,
    value.nodeExitEventSignalObserved,
  );
  validateNodeEventCode(
    value.nodeCloseEventCodeKind,
    value.nodeCloseEventCodeInteger,
    value.nodeCloseEventObserved,
    value.nodeCloseEventSignalObserved,
  );
  if (value.hostCloseObserved !== value.nodeCloseEventObserved) fail();
  let expectedRelation = "UNPROVED";
  if (
    value.nodeExitEventCodeKind === "INTEGER" &&
    value.nodeCloseEventCodeKind === "INTEGER" &&
    !value.nodeExitEventSignalObserved &&
    !value.nodeCloseEventSignalObserved
  ) {
    expectedRelation =
      value.nodeExitEventCodeInteger === value.nodeCloseEventCodeInteger
        ? "EXACT_MATCH"
        : "DIFFERENT";
  }
  if (value.nodeExitCloseCodeRelation !== expectedRelation) fail();
  let expectedExitDisposition = "NOT_OBSERVED";
  if (value.nodeExitEventObserved) {
    if (
      value.nodeExitEventSignalObserved ||
      value.nodeExitEventCodeKind !== "INTEGER"
    ) {
      expectedExitDisposition = "SIGNAL_OR_AMBIGUOUS";
    } else {
      expectedExitDisposition =
        value.nodeExitEventCodeInteger === 0 ? "CODE_0" : "OTHER_CODE";
    }
  }
  if (value.hostExitDisposition !== expectedExitDisposition) fail();
}
function validateResult(value) {
  const admitted = admitFrozen(value, RESULT_KEYS);
  validateCommon(admitted);
  validateExitCloseObservation(admitted);
  const tuple = admitted.disposition + "|" + admitted.stdoutStatus + "|" + admitted.stderrPresence + "|" + admitted.refusalCode;
  if (
    admitted.entryExecution !== "NOT_INDEPENDENTLY_PROVED" ||
    admitted.entryFileOpen !== "NOT_INDEPENDENTLY_PROVED" ||
    admitted.entryInterpretation !== "NOT_INDEPENDENTLY_PROVED" ||
    admitted.causalInference !== "PROHIBITED" ||
    admitted.codeObservationScope !== "NODE_REPORTED_EXIT_AND_CLOSE_EVENT_ARGUMENTS_ONLY" ||
    admitted.inferenceScope !== "NONCAUSAL_PROCESS_OBSERVATION_ONLY" ||
    admitted.scriptBodyReachability !== "UNPROVED" ||
    admitted.staticPayloadClass !== "STATICALLY_BOUND_ZERO_BYTE_REGULAR_FILE" ||
    admitted.kind !== "EXACT_EXIT_CLOSE_CODE_PROBE_RESULT" ||
    admitted.schema !== "mrie.rule202.exact_exit_close_code_probe.result.v1" ||
    admitted.highestCompletedStage !== "TERMINAL_READBACK_ACCEPTED" ||
    admitted.namespaceState !== "TERMINAL_READBACK_ACCEPTED" ||
    admitted.osExitStatusAuthenticated !== false ||
    admitted.successClaim !== "NONE" ||
    !RESULT_TUPLES.includes(tuple) ||
    !Number.isSafeInteger(admitted.terminalByteCount) ||
    admitted.terminalByteCount <= 0 ||
    admitted.terminalByteCount > 16384 ||
    typeof admitted.terminalSha256 !== "string" ||
    !/^[0-9A-F]{64}$/.test(admitted.terminalSha256)
  ) fail();
  if (
    admitted.disposition === "ZERO_BYTE_BOUND_ARGUMENT_OBSERVATION_COMPLETED" &&
    (
      admitted.stdoutStatus !== "EMPTY" ||
      admitted.stderrPresence !== "ABSENT" ||
      admitted.refusalCode !== "NONE"
    )
  ) fail();
  if (
    admitted.disposition === "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED" &&
    admitted.refusalCode === "NONE"
  ) fail();
  return admitted;
}
function assertGuardAbsent() {
  if (Object.prototype.hasOwnProperty.call(globalThis, ONCE_GUARD)) fail();
}
function assertGuardConsumed() {
  const descriptor = Object.getOwnPropertyDescriptor(globalThis, ONCE_GUARD);
  if (
    descriptor === undefined ||
    !("value" in descriptor) ||
    descriptor.value !== "CONSUMED" ||
    descriptor.enumerable !== false ||
    descriptor.configurable !== false ||
    descriptor.writable !== false
  ) fail();
}
if (nodeRepl === null || typeof nodeRepl !== "object") fail();
const nodeReplDescriptors = Object.getOwnPropertyDescriptors(nodeRepl);
const cwdDescriptor = nodeReplDescriptors.cwd;
const writeDescriptor = nodeReplDescriptors.write;
if (
  cwdDescriptor === undefined ||
  !("value" in cwdDescriptor) ||
  cwdDescriptor.value !== AUTHORIZED_ROOT ||
  writeDescriptor === undefined ||
  !("value" in writeDescriptor) ||
  typeof writeDescriptor.value !== "function"
) fail();
let callerEnvelope = Object.freeze({
  externalAuthorityConsumed: false,
  kind: "EXACT_EXIT_CLOSE_CODE_PROBE_CALLER_REFUSAL",
  refusalCode: "CALLER_EXECUTION_REFUSED",
  rule202ExecutionAuthorityConsumed: true,
  schema: "mrie.rule202.node_repl_caller_result.v1"
});
try {
  assertGuardAbsent();
  const moduleNamespace = await import(TRANSPORT_URL);
  assertGuardAbsent();
  const exportNames = Object.getOwnPropertyNames(moduleNamespace);
  if (!same(exportNames, ["runRule202ExactExitCloseCodeProbe"])) fail();
  const exportDescriptors = Object.getOwnPropertyDescriptors(moduleNamespace);
  const runnerDescriptor = exportDescriptors.runRule202ExactExitCloseCodeProbe;
  if (
    runnerDescriptor === undefined ||
    !("value" in runnerDescriptor) ||
    runnerDescriptor.get !== undefined ||
    runnerDescriptor.set !== undefined ||
    runnerDescriptor.enumerable !== true ||
    runnerDescriptor.configurable !== false ||
    typeof runnerDescriptor.value !== "function"
  ) fail();
  const options = Object.freeze({
    actionId: ACTION_ID,
    attempt: ATTEMPT,
    mode: MODE,
    planSha256: PLAN_SHA256
  });
  if (!Object.isFrozen(options)) fail();
  const raw = await runnerDescriptor.value(options);
  assertGuardConsumed();
  const rawKeys = Reflect.ownKeys(raw);
  if (rawKeys.some((key) => typeof key !== "string")) fail();
  if (same([...rawKeys].sort(), [...RECEIPT_KEYS].sort())) {
    const receipt = validateReceipt(raw);
    callerEnvelope = Object.freeze({
      kind: "EXACT_EXIT_CLOSE_CODE_PROBE_CALLER_RECEIPT",
      receipt,
      schema: "mrie.rule202.node_repl_caller_result.v1"
    });
  } else if (same([...rawKeys].sort(), [...RESULT_KEYS].sort())) {
    const result = validateResult(raw);
    callerEnvelope = Object.freeze({
      kind: "EXACT_EXIT_CLOSE_CODE_PROBE_CALLER_RESULT",
      result,
      schema: "mrie.rule202.node_repl_caller_result.v1"
    });
  } else {
    fail();
  }
} catch {}
nodeRepl.write(JSON.stringify(callerEnvelope));
'''

RULE202_OUTER_SOURCE = r'''// @exec: {"yield_time_ms": 60000, "max_output_tokens": 3000}
const callerSource = String.raw`"use strict";
const AUTHORIZED_ROOT = "C:\\Projects\\Market Rotation Intelligence Engine";
const ACTION_ID = "db8f724dce034b0cba709031d9d0e25a";
const ATTEMPT = "attempt-000001";
const MODE = "EXACT_EXIT_CLOSE_CODE_OBSERVATION_PROBE";
const PLAN_SHA256 = "63F8376DB69139EB268039FF1CBF0C6FCF75D4680932DE5D8CCB8BA52FF08223";
const ASSURANCE = "REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION";
const TRANSPORT_URL = "file:///C:/Projects/Market%20Rotation%20Intelligence%20Engine/scripts/phase3d_rule202_exact_exit_close_code_probe_transport.mjs";
const ONCE_GUARD = Symbol.for("mrie.rule202.exact_exit_close_code_probe.once");
const RECEIPT_KEYS = Object.freeze(["actionId","assurance","attempt","disposition","externalAuthorityConsumed","highestCompletedStage","kind","mode","namespaceState","refusalCode","rule2Credit","rule202ExecutionAuthorityConsumed","schema","stageAStatus"]);
const RESULT_KEYS = Object.freeze(["actionId","assurance","attempt","causalInference","codeObservationScope","disposition","entryExecution","entryFileOpen","entryInterpretation","externalAuthorityConsumed","highestCompletedStage","hostCloseObserved","hostExitDisposition","inferenceScope","kind","mode","namespaceState","nodeCloseEventCodeInteger","nodeCloseEventCodeKind","nodeCloseEventObserved","nodeCloseEventSignalObserved","nodeExitCloseCodeRelation","nodeExitEventCodeInteger","nodeExitEventCodeKind","nodeExitEventObserved","nodeExitEventSignalObserved","osExitStatusAuthenticated","refusalCode","rule2Credit","rule202ExecutionAuthorityConsumed","schema","scriptBodyReachability","stageAStatus","staticPayloadClass","stderrPresence","stdoutStatus","successClaim","terminalByteCount","terminalSha256"]);
const RECEIPT_TUPLES = Object.freeze([
  "TRANSPORT_ENTERED|NOT_CONTACTED|MONOTONIC_CLOCK_REFUSED",
  "CLOCK_ACCEPTED|NOT_CONTACTED|TRANSPORT_ONCE_GUARD_ALREADY_CONSUMED",
  "CLOCK_ACCEPTED|NOT_CONTACTED|TRANSPORT_ONCE_GUARD_UNAVAILABLE",
  "ONCE_GUARD_CONSUMED|NOT_CONTACTED|RUNTIME_PLATFORM_ARCH_REFUSED",
  "ONCE_GUARD_CONSUMED|NOT_CONTACTED|TRANSPORT_IMPORT_IDENTITY_REFUSED",
  "RUNTIME_AND_IMPORT_ACCEPTED|NOT_CONTACTED|OPTIONS_CONTRACT_REFUSED",
  "RUNTIME_AND_IMPORT_ACCEPTED|NOT_CONTACTED|OPTIONS_PLAN_IDENTITY_REFUSED",
  "OPTIONS_ACCEPTED|NOT_CONTACTED|MONOTONIC_CLOCK_REFUSED",
  "OPTIONS_ACCEPTED|NOT_CONTACTED|PREFLIGHT_DEADLINE_EXPIRED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_READ_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_SHA256_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_ENCODING_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_JSON_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_CANONICAL_FORM_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_KEY_INVENTORY_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_CONTRACT_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|ENTRY_IDENTITY_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|TRANSPORT_IDENTITY_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_PATH_REFUSED",
  "PLAN_ACCEPTED|NOT_CONTACTED|ENTRY_IDENTITY_REFUSED",
  "ENTRY_IDENTITY_ACCEPTED|NOT_CONTACTED|TRANSPORT_IDENTITY_REFUSED",
  "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|MONOTONIC_CLOCK_REFUSED",
  "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|PREFLIGHT_DEADLINE_EXPIRED",
  "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|ACTION_NAMESPACE_ANCESTOR_REFUSED",
  "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|ACTION_ID_ROOT_NOT_ABSENT",
  "TRANSPORT_ENTERED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "CLOCK_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "ONCE_GUARD_CONSUMED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "RUNTIME_AND_IMPORT_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "OPTIONS_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "PLAN_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "ENTRY_IDENTITY_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED"
]);
const RESULT_TUPLES = Object.freeze([
  "ZERO_BYTE_BOUND_ARGUMENT_OBSERVATION_COMPLETED|EMPTY|ABSENT|NONE",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|ABSENT|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|PRESENT|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|UNPROVED|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|ABSENT|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|PRESENT|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|UNPROVED|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|ABSENT|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|PRESENT|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|UNPROVED|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|ABSENT|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|PRESENT|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|UNPROVED|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|ABSENT|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|PRESENT|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|UNPROVED|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|ABSENT|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|PRESENT|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|UNPROVED|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|ABSENT|STDOUT_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|PRESENT|STDOUT_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|UNPROVED|STDOUT_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|ABSENT|STDOUT_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|PRESENT|STDOUT_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|UNPROVED|STDOUT_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|PRESENT|STDERR_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|UNPROVED|STDERR_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|ABSENT|CONTROLLED_EXIT_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|ABSENT|TEMP_ROOT_EMPTY_STATE_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|ABSENT|POST_RUN_IDENTITY_REFUSED"
]);
function fail() {
  throw new Error("RULE202_CALLER_REFUSED");
}
function same(left, right) {
  return left.length === right.length && left.every((value, index) => value === right[index]);
}
function admitFrozen(value, expected) {
  if (value === null || typeof value !== "object" || Array.isArray(value) || !Object.isFrozen(value)) fail();
  const prototype = Object.getPrototypeOf(value);
  if (prototype !== Object.prototype && prototype !== null) fail();
  const ownKeys = Reflect.ownKeys(value);
  if (ownKeys.some((key) => typeof key !== "string")) fail();
  if (!same([...ownKeys].sort(), [...expected].sort())) fail();
  const descriptors = Object.getOwnPropertyDescriptors(value);
  const admitted = Object.create(null);
  for (const key of expected) {
    const descriptor = descriptors[key];
    if (
      descriptor === undefined ||
      !("value" in descriptor) ||
      descriptor.get !== undefined ||
      descriptor.set !== undefined ||
      descriptor.enumerable !== true ||
      descriptor.configurable !== false ||
      descriptor.writable !== false
    ) fail();
    admitted[key] = descriptor.value;
  }
  return admitted;
}
function validateCommon(value) {
  if (
    value.actionId !== ACTION_ID ||
    value.assurance !== ASSURANCE ||
    value.attempt !== ATTEMPT ||
    value.mode !== MODE ||
    value.externalAuthorityConsumed !== false ||
    value.rule2Credit !== "NONE" ||
    value.rule202ExecutionAuthorityConsumed !== true ||
    value.stageAStatus !== "NOT_EXECUTED"
  ) fail();
}
function validateReceipt(value) {
  const admitted = admitFrozen(value, RECEIPT_KEYS);
  validateCommon(admitted);
  const tuple = admitted.highestCompletedStage + "|" + admitted.namespaceState + "|" + admitted.refusalCode;
  if (
    admitted.kind !== "EXACT_EXIT_CLOSE_CODE_PROBE_PREFLIGHT_RECEIPT" ||
    admitted.schema !== "mrie.rule202.exact_exit_close_code_probe.preflight_receipt.v1" ||
    admitted.disposition !== "PREFLIGHT_REFUSAL" ||
    !RECEIPT_TUPLES.includes(tuple)
  ) fail();
  return admitted;
}
function validateNodeEventCode(kind, integerValue, observed, signalObserved) {
  if (typeof observed !== "boolean" || typeof signalObserved !== "boolean") fail();
  if (kind === "NOT_OBSERVED") {
    if (observed || signalObserved || integerValue !== null) fail();
    return;
  }
  if (!observed) fail();
  if (kind === "NULL" || kind === "INVALID") {
    if (integerValue !== null) fail();
    return;
  }
  if (
    kind !== "INTEGER" ||
    !Number.isSafeInteger(integerValue) ||
    Object.is(integerValue, -0)
  ) fail();
}
function validateExitCloseObservation(value) {
  validateNodeEventCode(
    value.nodeExitEventCodeKind,
    value.nodeExitEventCodeInteger,
    value.nodeExitEventObserved,
    value.nodeExitEventSignalObserved,
  );
  validateNodeEventCode(
    value.nodeCloseEventCodeKind,
    value.nodeCloseEventCodeInteger,
    value.nodeCloseEventObserved,
    value.nodeCloseEventSignalObserved,
  );
  if (value.hostCloseObserved !== value.nodeCloseEventObserved) fail();
  let expectedRelation = "UNPROVED";
  if (
    value.nodeExitEventCodeKind === "INTEGER" &&
    value.nodeCloseEventCodeKind === "INTEGER" &&
    !value.nodeExitEventSignalObserved &&
    !value.nodeCloseEventSignalObserved
  ) {
    expectedRelation =
      value.nodeExitEventCodeInteger === value.nodeCloseEventCodeInteger
        ? "EXACT_MATCH"
        : "DIFFERENT";
  }
  if (value.nodeExitCloseCodeRelation !== expectedRelation) fail();
  let expectedExitDisposition = "NOT_OBSERVED";
  if (value.nodeExitEventObserved) {
    if (
      value.nodeExitEventSignalObserved ||
      value.nodeExitEventCodeKind !== "INTEGER"
    ) {
      expectedExitDisposition = "SIGNAL_OR_AMBIGUOUS";
    } else {
      expectedExitDisposition =
        value.nodeExitEventCodeInteger === 0 ? "CODE_0" : "OTHER_CODE";
    }
  }
  if (value.hostExitDisposition !== expectedExitDisposition) fail();
}
function validateResult(value) {
  const admitted = admitFrozen(value, RESULT_KEYS);
  validateCommon(admitted);
  validateExitCloseObservation(admitted);
  const tuple = admitted.disposition + "|" + admitted.stdoutStatus + "|" + admitted.stderrPresence + "|" + admitted.refusalCode;
  if (
    admitted.entryExecution !== "NOT_INDEPENDENTLY_PROVED" ||
    admitted.entryFileOpen !== "NOT_INDEPENDENTLY_PROVED" ||
    admitted.entryInterpretation !== "NOT_INDEPENDENTLY_PROVED" ||
    admitted.causalInference !== "PROHIBITED" ||
    admitted.codeObservationScope !== "NODE_REPORTED_EXIT_AND_CLOSE_EVENT_ARGUMENTS_ONLY" ||
    admitted.inferenceScope !== "NONCAUSAL_PROCESS_OBSERVATION_ONLY" ||
    admitted.scriptBodyReachability !== "UNPROVED" ||
    admitted.staticPayloadClass !== "STATICALLY_BOUND_ZERO_BYTE_REGULAR_FILE" ||
    admitted.kind !== "EXACT_EXIT_CLOSE_CODE_PROBE_RESULT" ||
    admitted.schema !== "mrie.rule202.exact_exit_close_code_probe.result.v1" ||
    admitted.highestCompletedStage !== "TERMINAL_READBACK_ACCEPTED" ||
    admitted.namespaceState !== "TERMINAL_READBACK_ACCEPTED" ||
    admitted.osExitStatusAuthenticated !== false ||
    admitted.successClaim !== "NONE" ||
    !RESULT_TUPLES.includes(tuple) ||
    !Number.isSafeInteger(admitted.terminalByteCount) ||
    admitted.terminalByteCount <= 0 ||
    admitted.terminalByteCount > 16384 ||
    typeof admitted.terminalSha256 !== "string" ||
    !/^[0-9A-F]{64}$/.test(admitted.terminalSha256)
  ) fail();
  if (
    admitted.disposition === "ZERO_BYTE_BOUND_ARGUMENT_OBSERVATION_COMPLETED" &&
    (
      admitted.stdoutStatus !== "EMPTY" ||
      admitted.stderrPresence !== "ABSENT" ||
      admitted.refusalCode !== "NONE"
    )
  ) fail();
  if (
    admitted.disposition === "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED" &&
    admitted.refusalCode === "NONE"
  ) fail();
  return admitted;
}
function assertGuardAbsent() {
  if (Object.prototype.hasOwnProperty.call(globalThis, ONCE_GUARD)) fail();
}
function assertGuardConsumed() {
  const descriptor = Object.getOwnPropertyDescriptor(globalThis, ONCE_GUARD);
  if (
    descriptor === undefined ||
    !("value" in descriptor) ||
    descriptor.value !== "CONSUMED" ||
    descriptor.enumerable !== false ||
    descriptor.configurable !== false ||
    descriptor.writable !== false
  ) fail();
}
if (nodeRepl === null || typeof nodeRepl !== "object") fail();
const nodeReplDescriptors = Object.getOwnPropertyDescriptors(nodeRepl);
const cwdDescriptor = nodeReplDescriptors.cwd;
const writeDescriptor = nodeReplDescriptors.write;
if (
  cwdDescriptor === undefined ||
  !("value" in cwdDescriptor) ||
  cwdDescriptor.value !== AUTHORIZED_ROOT ||
  writeDescriptor === undefined ||
  !("value" in writeDescriptor) ||
  typeof writeDescriptor.value !== "function"
) fail();
let callerEnvelope = Object.freeze({
  externalAuthorityConsumed: false,
  kind: "EXACT_EXIT_CLOSE_CODE_PROBE_CALLER_REFUSAL",
  refusalCode: "CALLER_EXECUTION_REFUSED",
  rule202ExecutionAuthorityConsumed: true,
  schema: "mrie.rule202.node_repl_caller_result.v1"
});
try {
  assertGuardAbsent();
  const moduleNamespace = await import(TRANSPORT_URL);
  assertGuardAbsent();
  const exportNames = Object.getOwnPropertyNames(moduleNamespace);
  if (!same(exportNames, ["runRule202ExactExitCloseCodeProbe"])) fail();
  const exportDescriptors = Object.getOwnPropertyDescriptors(moduleNamespace);
  const runnerDescriptor = exportDescriptors.runRule202ExactExitCloseCodeProbe;
  if (
    runnerDescriptor === undefined ||
    !("value" in runnerDescriptor) ||
    runnerDescriptor.get !== undefined ||
    runnerDescriptor.set !== undefined ||
    runnerDescriptor.enumerable !== true ||
    runnerDescriptor.configurable !== false ||
    typeof runnerDescriptor.value !== "function"
  ) fail();
  const options = Object.freeze({
    actionId: ACTION_ID,
    attempt: ATTEMPT,
    mode: MODE,
    planSha256: PLAN_SHA256
  });
  if (!Object.isFrozen(options)) fail();
  const raw = await runnerDescriptor.value(options);
  assertGuardConsumed();
  const rawKeys = Reflect.ownKeys(raw);
  if (rawKeys.some((key) => typeof key !== "string")) fail();
  if (same([...rawKeys].sort(), [...RECEIPT_KEYS].sort())) {
    const receipt = validateReceipt(raw);
    callerEnvelope = Object.freeze({
      kind: "EXACT_EXIT_CLOSE_CODE_PROBE_CALLER_RECEIPT",
      receipt,
      schema: "mrie.rule202.node_repl_caller_result.v1"
    });
  } else if (same([...rawKeys].sort(), [...RESULT_KEYS].sort())) {
    const result = validateResult(raw);
    callerEnvelope = Object.freeze({
      kind: "EXACT_EXIT_CLOSE_CODE_PROBE_CALLER_RESULT",
      result,
      schema: "mrie.rule202.node_repl_caller_result.v1"
    });
  } else {
    fail();
  }
} catch {}
nodeRepl.write(JSON.stringify(callerEnvelope));
`;
const RECEIPT_KEYS = Object.freeze(["actionId","assurance","attempt","disposition","externalAuthorityConsumed","highestCompletedStage","kind","mode","namespaceState","refusalCode","rule2Credit","rule202ExecutionAuthorityConsumed","schema","stageAStatus"]);
const RESULT_KEYS = Object.freeze(["actionId","assurance","attempt","causalInference","codeObservationScope","disposition","entryExecution","entryFileOpen","entryInterpretation","externalAuthorityConsumed","highestCompletedStage","hostCloseObserved","hostExitDisposition","inferenceScope","kind","mode","namespaceState","nodeCloseEventCodeInteger","nodeCloseEventCodeKind","nodeCloseEventObserved","nodeCloseEventSignalObserved","nodeExitCloseCodeRelation","nodeExitEventCodeInteger","nodeExitEventCodeKind","nodeExitEventObserved","nodeExitEventSignalObserved","osExitStatusAuthenticated","refusalCode","rule2Credit","rule202ExecutionAuthorityConsumed","schema","scriptBodyReachability","stageAStatus","staticPayloadClass","stderrPresence","stdoutStatus","successClaim","terminalByteCount","terminalSha256"]);
const ASSURANCE = "REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION";
const RECEIPT_TUPLES = Object.freeze([
  "TRANSPORT_ENTERED|NOT_CONTACTED|MONOTONIC_CLOCK_REFUSED",
  "CLOCK_ACCEPTED|NOT_CONTACTED|TRANSPORT_ONCE_GUARD_ALREADY_CONSUMED",
  "CLOCK_ACCEPTED|NOT_CONTACTED|TRANSPORT_ONCE_GUARD_UNAVAILABLE",
  "ONCE_GUARD_CONSUMED|NOT_CONTACTED|RUNTIME_PLATFORM_ARCH_REFUSED",
  "ONCE_GUARD_CONSUMED|NOT_CONTACTED|TRANSPORT_IMPORT_IDENTITY_REFUSED",
  "RUNTIME_AND_IMPORT_ACCEPTED|NOT_CONTACTED|OPTIONS_CONTRACT_REFUSED",
  "RUNTIME_AND_IMPORT_ACCEPTED|NOT_CONTACTED|OPTIONS_PLAN_IDENTITY_REFUSED",
  "OPTIONS_ACCEPTED|NOT_CONTACTED|MONOTONIC_CLOCK_REFUSED",
  "OPTIONS_ACCEPTED|NOT_CONTACTED|PREFLIGHT_DEADLINE_EXPIRED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_READ_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_SHA256_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_ENCODING_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_JSON_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_CANONICAL_FORM_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_KEY_INVENTORY_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_CONTRACT_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|ENTRY_IDENTITY_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|TRANSPORT_IDENTITY_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_PATH_REFUSED",
  "PLAN_ACCEPTED|NOT_CONTACTED|ENTRY_IDENTITY_REFUSED",
  "ENTRY_IDENTITY_ACCEPTED|NOT_CONTACTED|TRANSPORT_IDENTITY_REFUSED",
  "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|MONOTONIC_CLOCK_REFUSED",
  "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|PREFLIGHT_DEADLINE_EXPIRED",
  "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|ACTION_NAMESPACE_ANCESTOR_REFUSED",
  "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|ACTION_ID_ROOT_NOT_ABSENT",
  "TRANSPORT_ENTERED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "CLOCK_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "ONCE_GUARD_CONSUMED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "RUNTIME_AND_IMPORT_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "OPTIONS_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "PLAN_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "ENTRY_IDENTITY_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED"
]);
const RESULT_TUPLES = Object.freeze([
  "ZERO_BYTE_BOUND_ARGUMENT_OBSERVATION_COMPLETED|EMPTY|ABSENT|NONE",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|ABSENT|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|PRESENT|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|UNPROVED|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|ABSENT|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|PRESENT|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|UNPROVED|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|ABSENT|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|PRESENT|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|UNPROVED|HOST_DEADLINE_OR_TERMINATION_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|ABSENT|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|PRESENT|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|UNPROVED|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|ABSENT|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|PRESENT|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|UNPROVED|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|ABSENT|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|PRESENT|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|UNPROVED|HOST_SPAWN_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|ABSENT|STDOUT_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|PRESENT|STDOUT_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|PRESENT|UNPROVED|STDOUT_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|ABSENT|STDOUT_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|PRESENT|STDOUT_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|UNPROVED|UNPROVED|STDOUT_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|PRESENT|STDERR_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|UNPROVED|STDERR_PRESENCE_OR_STRUCTURE_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|ABSENT|CONTROLLED_EXIT_REFUSED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|ABSENT|TEMP_ROOT_EMPTY_STATE_UNPROVED",
  "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|ABSENT|POST_RUN_IDENTITY_REFUSED"
]);
const OUTER_FALLBACK = "{\"externalAuthorityConsumed\":false,\"kind\":\"EXACT_EXIT_CLOSE_CODE_PROBE_OUTER_REFUSAL\",\"refusalCode\":\"OUTER_ENVELOPE_REFUSED\",\"rule202ExecutionAuthorityConsumed\":true,\"schema\":\"mrie.rule202.outer_call_result.v1\"}";
function failOuter() {
  throw new Error("RULE202_OUTER_REFUSED");
}
function sameOuter(left, right) {
  return left.length === right.length && left.every((value, index) => value === right[index]);
}
function admitDataObject(value, expected) {
  if (value === null || typeof value !== "object" || Array.isArray(value)) failOuter();
  const prototype = Object.getPrototypeOf(value);
  if (prototype !== Object.prototype && prototype !== null) failOuter();
  const ownKeys = Reflect.ownKeys(value);
  if (ownKeys.some((key) => typeof key !== "string")) failOuter();
  if (!sameOuter([...ownKeys].sort(), [...expected].sort())) failOuter();
  const descriptors = Object.getOwnPropertyDescriptors(value);
  const admitted = Object.create(null);
  for (const key of expected) {
    const descriptor = descriptors[key];
    if (
      descriptor === undefined ||
      !("value" in descriptor) ||
      descriptor.get !== undefined ||
      descriptor.set !== undefined ||
      descriptor.enumerable !== true ||
      descriptor.configurable !== true ||
      descriptor.writable !== true
    ) failOuter();
    admitted[key] = descriptor.value;
  }
  return admitted;
}
function admitOneTextBlock(value) {
  if (!Array.isArray(value)) failOuter();
  const ownKeys = Reflect.ownKeys(value);
  if (ownKeys.some((key) => typeof key !== "string")) failOuter();
  if (!sameOuter([...ownKeys].sort(), ["0","length"])) failOuter();
  const descriptors = Object.getOwnPropertyDescriptors(value);
  if (
    descriptors.length === undefined ||
    !("value" in descriptors.length) ||
    descriptors.length.value !== 1 ||
    descriptors.length.enumerable !== false ||
    descriptors.length.configurable !== false ||
    descriptors.length.writable !== true ||
    descriptors["0"] === undefined ||
    !("value" in descriptors["0"]) ||
    descriptors["0"].enumerable !== true ||
    descriptors["0"].configurable !== true ||
    descriptors["0"].writable !== true
  ) failOuter();
  return admitDataObject(descriptors["0"].value, ["text","type"]);
}
function validateCommonOuter(value) {
  if (
    value.actionId !== "db8f724dce034b0cba709031d9d0e25a" ||
    value.assurance !== ASSURANCE ||
    value.attempt !== "attempt-000001" ||
    value.mode !== "EXACT_EXIT_CLOSE_CODE_OBSERVATION_PROBE" ||
    value.externalAuthorityConsumed !== false ||
    value.rule2Credit !== "NONE" ||
    value.rule202ExecutionAuthorityConsumed !== true ||
    value.stageAStatus !== "NOT_EXECUTED"
  ) failOuter();
}
function validateReceiptOuter(value) {
  const admitted = admitDataObject(value, RECEIPT_KEYS);
  validateCommonOuter(admitted);
  const tuple = admitted.highestCompletedStage + "|" + admitted.namespaceState + "|" + admitted.refusalCode;
  if (
    admitted.kind !== "EXACT_EXIT_CLOSE_CODE_PROBE_PREFLIGHT_RECEIPT" ||
    admitted.schema !== "mrie.rule202.exact_exit_close_code_probe.preflight_receipt.v1" ||
    admitted.disposition !== "PREFLIGHT_REFUSAL" ||
    !RECEIPT_TUPLES.includes(tuple)
  ) failOuter();
}
function validateNodeEventCodeOuter(kind, integerValue, observed, signalObserved) {
  if (typeof observed !== "boolean" || typeof signalObserved !== "boolean") failOuter();
  if (kind === "NOT_OBSERVED") {
    if (observed || signalObserved || integerValue !== null) failOuter();
    return;
  }
  if (!observed) failOuter();
  if (kind === "NULL" || kind === "INVALID") {
    if (integerValue !== null) failOuter();
    return;
  }
  if (
    kind !== "INTEGER" ||
    !Number.isSafeInteger(integerValue) ||
    Object.is(integerValue, -0)
  ) failOuter();
}
function validateExitCloseObservationOuter(value) {
  validateNodeEventCodeOuter(
    value.nodeExitEventCodeKind,
    value.nodeExitEventCodeInteger,
    value.nodeExitEventObserved,
    value.nodeExitEventSignalObserved,
  );
  validateNodeEventCodeOuter(
    value.nodeCloseEventCodeKind,
    value.nodeCloseEventCodeInteger,
    value.nodeCloseEventObserved,
    value.nodeCloseEventSignalObserved,
  );
  if (value.hostCloseObserved !== value.nodeCloseEventObserved) failOuter();
  let expectedRelation = "UNPROVED";
  if (
    value.nodeExitEventCodeKind === "INTEGER" &&
    value.nodeCloseEventCodeKind === "INTEGER" &&
    !value.nodeExitEventSignalObserved &&
    !value.nodeCloseEventSignalObserved
  ) {
    expectedRelation =
      value.nodeExitEventCodeInteger === value.nodeCloseEventCodeInteger
        ? "EXACT_MATCH"
        : "DIFFERENT";
  }
  if (value.nodeExitCloseCodeRelation !== expectedRelation) failOuter();
  let expectedExitDisposition = "NOT_OBSERVED";
  if (value.nodeExitEventObserved) {
    if (
      value.nodeExitEventSignalObserved ||
      value.nodeExitEventCodeKind !== "INTEGER"
    ) {
      expectedExitDisposition = "SIGNAL_OR_AMBIGUOUS";
    } else {
      expectedExitDisposition =
        value.nodeExitEventCodeInteger === 0 ? "CODE_0" : "OTHER_CODE";
    }
  }
  if (value.hostExitDisposition !== expectedExitDisposition) failOuter();
}
function validateResultOuter(value) {
  const admitted = admitDataObject(value, RESULT_KEYS);
  validateCommonOuter(admitted);
  validateExitCloseObservationOuter(admitted);
  const tuple = admitted.disposition + "|" + admitted.stdoutStatus + "|" + admitted.stderrPresence + "|" + admitted.refusalCode;
  if (
    admitted.entryExecution !== "NOT_INDEPENDENTLY_PROVED" ||
    admitted.entryFileOpen !== "NOT_INDEPENDENTLY_PROVED" ||
    admitted.entryInterpretation !== "NOT_INDEPENDENTLY_PROVED" ||
    admitted.causalInference !== "PROHIBITED" ||
    admitted.codeObservationScope !== "NODE_REPORTED_EXIT_AND_CLOSE_EVENT_ARGUMENTS_ONLY" ||
    admitted.inferenceScope !== "NONCAUSAL_PROCESS_OBSERVATION_ONLY" ||
    admitted.scriptBodyReachability !== "UNPROVED" ||
    admitted.staticPayloadClass !== "STATICALLY_BOUND_ZERO_BYTE_REGULAR_FILE" ||
    admitted.kind !== "EXACT_EXIT_CLOSE_CODE_PROBE_RESULT" ||
    admitted.schema !== "mrie.rule202.exact_exit_close_code_probe.result.v1" ||
    admitted.highestCompletedStage !== "TERMINAL_READBACK_ACCEPTED" ||
    admitted.namespaceState !== "TERMINAL_READBACK_ACCEPTED" ||
    admitted.osExitStatusAuthenticated !== false ||
    admitted.successClaim !== "NONE" ||
    !RESULT_TUPLES.includes(tuple) ||
    !Number.isSafeInteger(admitted.terminalByteCount) ||
    admitted.terminalByteCount <= 0 ||
    admitted.terminalByteCount > 16384 ||
    typeof admitted.terminalSha256 !== "string" ||
    !/^[0-9A-F]{64}$/.test(admitted.terminalSha256)
  ) failOuter();
  if (
    admitted.disposition === "ZERO_BYTE_BOUND_ARGUMENT_OBSERVATION_COMPLETED" &&
    (
      admitted.stdoutStatus !== "EMPTY" ||
      admitted.stderrPresence !== "ABSENT" ||
      admitted.refusalCode !== "NONE"
    )
  ) failOuter();
  if (
    admitted.disposition === "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED" &&
    admitted.refusalCode === "NONE"
  ) failOuter();
}
function validateCallerText(textValue) {
  if (
    typeof textValue !== "string" ||
    textValue.length === 0 ||
    textValue.length > 65536 ||
    !/^[\x20-\x7E]+$/.test(textValue)
  ) failOuter();
  let parsed;
  try {
    parsed = JSON.parse(textValue);
  } catch {
    failOuter();
  }
  if (JSON.stringify(parsed) !== textValue) failOuter();
  const keys = Reflect.ownKeys(parsed);
  if (keys.some((key) => typeof key !== "string")) failOuter();
  if (sameOuter([...keys].sort(), ["kind","receipt","schema"])) {
    const envelope = admitDataObject(parsed, ["kind","receipt","schema"]);
    if (
      envelope.kind !== "EXACT_EXIT_CLOSE_CODE_PROBE_CALLER_RECEIPT" ||
      envelope.schema !== "mrie.rule202.node_repl_caller_result.v1"
    ) failOuter();
    validateReceiptOuter(envelope.receipt);
  } else if (sameOuter([...keys].sort(), ["kind","result","schema"])) {
    const envelope = admitDataObject(parsed, ["kind","result","schema"]);
    if (
      envelope.kind !== "EXACT_EXIT_CLOSE_CODE_PROBE_CALLER_RESULT" ||
      envelope.schema !== "mrie.rule202.node_repl_caller_result.v1"
    ) failOuter();
    validateResultOuter(envelope.result);
  } else if (sameOuter([...keys].sort(), ["externalAuthorityConsumed","kind","refusalCode","rule202ExecutionAuthorityConsumed","schema"])) {
    const envelope = admitDataObject(parsed, ["externalAuthorityConsumed","kind","refusalCode","rule202ExecutionAuthorityConsumed","schema"]);
    if (
      envelope.externalAuthorityConsumed !== false ||
      envelope.kind !== "EXACT_EXIT_CLOSE_CODE_PROBE_CALLER_REFUSAL" ||
      envelope.refusalCode !== "CALLER_EXECUTION_REFUSED" ||
      envelope.rule202ExecutionAuthorityConsumed !== true ||
      envelope.schema !== "mrie.rule202.node_repl_caller_result.v1"
    ) failOuter();
  } else {
    failOuter();
  }
  return textValue;
}
let outerText = OUTER_FALLBACK;
try {
  const rawReset = await tools.mcp__node_repl__js_reset({});
  const resetResult = admitDataObject(rawReset, ["content","isError"]);
  if (resetResult.isError !== false) failOuter();
  const resetBlock = admitOneTextBlock(resetResult.content);
  if (resetBlock.type !== "text" || resetBlock.text !== "js kernel reset") failOuter();
  const rawResult = await tools.mcp__node_repl__js({
    code: callerSource,
    timeout_ms: 360000,
    title: "MRIE Rule 202 exact exit/close-code probe"
  });
  const callResult = admitDataObject(rawResult, ["content","isError"]);
  if (callResult.isError !== false) failOuter();
  const resultBlock = admitOneTextBlock(callResult.content);
  if (resultBlock.type !== "text") failOuter();
  outerText = validateCallerText(resultBlock.text);
} catch {}
text(outerText);
'''

RULE202_CALLER_BYTE_COUNT = 15729
RULE202_CALLER_SHA256 = "E89B9D1A8B9DE5DC672FB8B52609BA101AD3A11CF18334F81976E3ECB4423F3F"
RULE202_OUTER_BYTE_COUNT = 32062
RULE202_OUTER_SHA256 = "C23DDF448D71080FBA0BA2AA0F7609663ADBE8FDB761DC4B78759D8F2DB314BC"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def read_ascii_lf(path: Path) -> tuple[bytes, str]:
    data = path.read_bytes()
    if not data or not data.endswith(b"\n"):
        raise AssertionError(f"{path.name}: terminal LF required")
    if b"\x00" in data or b"\r" in data or data.startswith(b"\xef\xbb\xbf"):
        raise AssertionError(f"{path.name}: noncanonical bytes")
    return data, data.decode("ascii")


class Rule202StaticCandidateTests(unittest.TestCase):
    def test_three_textual_leaves_are_ascii_lf(self) -> None:
        for candidate in (TRANSPORT, PLAN, Path(__file__)):
            data, _ = read_ascii_lf(candidate)
            self.assertGreater(len(data), 0)

    def test_zero_byte_entry_identity_and_shape(self) -> None:
        self.assertTrue(ENTRY.exists())
        self.assertTrue(ENTRY.is_file())
        self.assertFalse(ENTRY.is_symlink())
        entry = ENTRY.read_bytes()
        self.assertEqual(entry, EXPECTED_ENTRY)
        self.assertEqual(len(entry), 0)
        self.assertEqual(sha256(entry), EXPECTED_ENTRY_SHA256)
        self.assertEqual(entry.decode("ascii"), "")

    def test_plan_is_canonical_and_identity_bound(self) -> None:
        plan_bytes, _ = read_ascii_lf(PLAN)
        self.assertEqual(sha256(plan_bytes), PLAN_SHA256)
        plan = json.loads(plan_bytes)
        rebuilt = (
            json.dumps(plan, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
            + "\n"
        ).encode("ascii")
        self.assertEqual(plan_bytes, rebuilt)
        self.assertEqual(plan["action_id"], ACTION_ID)
        self.assertEqual(plan["attempt"], ATTEMPT)
        self.assertEqual(plan["mode"], MODE)
        self.assertEqual(
            plan["authority_basis"],
            "USER_DIRECTED_ONE_SHOT_RULE202_EXCEPTION_TO_RULE201_TERMINALITY",
        )
        self.assertEqual(
            plan["authority_consumption_point"],
            "FIRST_EXACT_FUNCTIONS_EXEC_DISPATCH_CONTAINING_ACCEPTED_RULE202_OUTER",
        )
        self.assertEqual(
            plan["rule201_status"], "UNCHANGED_NO_UNIQUE_SUPPORTED_CORRECTION"
        )
        self.assertIs(plan["rule202_execution_authority_reuse_allowed"], False)
        self.assertEqual(plan["causal_inference"], "PROHIBITED")
        self.assertEqual(
            plan["code_observation_scope"],
            "NODE_REPORTED_EXIT_AND_CLOSE_EVENT_ARGUMENTS_ONLY",
        )
        self.assertEqual(
            plan["exit_close_code_observation"],
            "SEPARATE_NULL_OR_SAFE_INTEGER_WITHOUT_COERCION_OR_INTERPRETATION",
        )
        self.assertEqual(
            plan["signal_observation"],
            "PRESENCE_ONLY_NO_SIGNAL_VALUE_RETENTION",
        )
        self.assertEqual(plan["success_claim"], "NONE")
        self.assertEqual(
            plan["inference_scope"], "NONCAUSAL_PROCESS_OBSERVATION_ONLY"
        )
        self.assertEqual(
            plan["static_payload_class"],
            "STATICALLY_BOUND_ZERO_BYTE_REGULAR_FILE",
        )
        self.assertEqual(plan["stage_a_status"], "NOT_EXECUTED")
        self.assertEqual(plan["rule2_credit"], "NONE")
        entry = ENTRY.read_bytes()
        transport = TRANSPORT.read_bytes()
        self.assertIs(type(plan["entry_byte_count"]), int)
        self.assertEqual(plan["entry_byte_count"], 0)
        self.assertEqual(plan["entry_byte_count"], len(entry))
        self.assertEqual(plan["entry_sha256"], sha256(entry))
        self.assertEqual(plan["transport_byte_count"], len(transport))
        self.assertEqual(plan["transport_sha256"], sha256(transport))

    def test_transport_remains_narrow_and_static(self) -> None:
        _, source = read_ascii_lf(TRANSPORT)
        self.assertEqual(source.count("child = spawn("), 1)
        self.assertIn(
            'const argumentsVector = [...HOST_ARGUMENT_PREFIX, plan.entry_path];',
            source,
        )
        self.assertIn('stdio: ["ignore", "pipe", "pipe"]', source)
        self.assertIn("shell: false", source)
        self.assertIn("windowsHide: true", source)
        self.assertEqual(source.count('child.once("exit", (code, signal) => {'), 1)
        self.assertEqual(source.count('child.once("close", (code, signal) => {'), 1)
        self.assertIn('stdoutStatus !== "EMPTY"', source)
        self.assertIn('"STDOUT_PRESENCE_OR_STRUCTURE_REFUSED"', source)
        self.assertIn('stderrPresence !== "ABSENT"', source)
        self.assertIn('"STDERR_PRESENCE_OR_STRUCTURE_REFUSED"', source)
        self.assertIn("await assertExactNonReparseParentChain(candidate, code);", source)
        self.assertEqual(source.count("function assertExactZeroInteger"), 1)
        self.assertEqual(
            source.count("assertExactZeroInteger(plan.entry_byte_count"), 1
        )
        self.assertNotIn(
            "assertPositiveInteger(\n    plan.entry_byte_count", source
        )
        self.assertEqual(source.count("readExistingZeroByteRegularFile("), 3)
        self.assertIn("before.size !== 0", source)
        self.assertIn("opened.size !== 0", source)
        self.assertIn("handle.read(eofProbe, 0, 1, 0)", source)
        self.assertIn("result.bytesRead !== 0", source)
        self.assertIn("after.size !== 0", source)
        self.assertIn("plan.entry_sha256 !== EMPTY_ENTRY_SHA256", source)
        self.assertIn("await reverifyBoundIdentities(plan, options);", source)
        self.assertIn("post_run_identity_accepted: postRunIdentityAccepted", source)
        self.assertIn(
            'if (!processState.closeObserved) {\n'
            '      refuse("HOST_LIFECYCLE_UNPROVED_AFTER_TERMINAL");\n'
            "    }",
            source,
        )
        for forbidden in (
            'from "node:http"',
            'from "node:https"',
            'from "node:net"',
            'from "node:tls"',
            "fetch(",
            "fixture_path",
            "outcome_path",
            "INERT_REHEARSAL_SUCCESS",
            "ENTRY_SUCCESS",
            "EXACT_BOUND_SUCCESS",
            "BREAKOUT (live).lnk",
        ):
            self.assertNotIn(forbidden, source)

    def test_spawn_environment_capture_and_deadlines_are_exact(self) -> None:
        _, source = read_ascii_lf(TRANSPORT)
        self.assertIn(
            '"C:\\\\Windows\\\\System32\\\\WindowsPowerShell\\\\v1.0\\\\powershell.exe"',
            source,
        )
        prefix = [
            '"-NoLogo"',
            '"-NoProfile"',
            '"-NonInteractive"',
            '"-ExecutionPolicy"',
            '"Bypass"',
            '"-File"',
        ]
        prefix_positions = [source.index(value) for value in prefix]
        self.assertEqual(prefix_positions, sorted(prefix_positions))
        self.assertIn("Object.keys(environment).length !== 22", source)
        for name in (
            "HOMEDRIVE",
            "HOMEPATH",
            "MRIE_RULE99_STAGEA_ACTION_ID",
            "MRIE_RULE99_STAGEA_ATTEMPT",
            "MRIE_RULE99_STAGEA_ENTRY_PATH",
            "MRIE_RULE99_STAGEA_ENTRY_SHA256",
            "MRIE_RULE99_STAGEA_MODE",
            "MRIE_RULE99_STAGEA_PLAN_PATH",
            "MRIE_RULE99_STAGEA_PLAN_SHA256",
            "MRIE_RULE99_STAGEA_TRANSPORT_PATH",
            "MRIE_RULE99_STAGEA_TRANSPORT_SHA256",
            "Path",
            "PATHEXT",
            "PSExecutionPolicyPreference",
            "PSModulePath",
            "SystemDrive",
            "SystemRoot",
            "TEMP",
            "TMP",
            "USERDOMAIN",
            "USERNAME",
            "USERPROFILE",
        ):
            self.assertIn(json.dumps(name), source)
        self.assertNotIn("process.env", source)
        self.assertNotIn('from "node:process"', source)
        complete = (
            "state.closeObserved &&\n"
            "      state.stdout.endObserved &&\n"
            "      state.stdout.closeObserved &&\n"
            "      state.stderr.endObserved &&\n"
            "      state.stderr.closeObserved"
        )
        self.assertIn(complete, source)
        self.assertIn("state.outerDeadlineExpired = true", source)
        self.assertIn("outerResolver();", source)

    def test_stdout_and_stderr_observers_never_retain_content(self) -> None:
        _, source = read_ascii_lf(TRANSPORT)
        stdout_observer = source[
            source.index("function observeStdoutChunk") : source.index(
                "function createStderrObserver"
            )
        ]
        stderr_observer = source[
            source.index("function observeStderrChunk") : source.index(
                "function createProcessState"
            )
        ]
        self.assertIn("chunk.fill(0)", stdout_observer)
        self.assertIn("state.present = true", stdout_observer)
        self.assertNotIn("for (const value of chunk)", stdout_observer)
        self.assertIn("chunk.fill(0)", stderr_observer)
        self.assertIn("state.present = true", stderr_observer)
        for observer in (stdout_observer, stderr_observer):
            for forbidden in (
                "toString(",
                "sha256(",
                "createHash",
                "decode",
                "writeFile",
                "appendFile",
                "JSON.stringify",
                "includes(",
                "match(",
            ):
                self.assertNotIn(forbidden, observer)

    def test_exit_and_close_codes_are_separate_raw_node_observations(self) -> None:
        _, source = read_ascii_lf(TRANSPORT)
        capture = source[
            source.index("function captureNodeExitCode") : source.index(
                "function createProcessState"
            )
        ]
        self.assertIn("Number.isSafeInteger(code)", capture)
        self.assertIn("Object.is(code, -0)", capture)
        self.assertIn('codeKind: "NULL"', capture)
        self.assertIn('codeKind: "INVALID"', capture)
        self.assertIn('codeKind: "INTEGER"', capture)
        self.assertIn("codeInteger: code", capture)
        for forbidden in (
            "Number(code)",
            "parseInt(",
            ">>>",
            "codeHex",
            "codeUnsigned",
            "4294967296",
        ):
            self.assertNotIn(forbidden, capture)

        handlers = source[
            source.index('child.once("exit"') : source.index(
                "const stdoutCompletion"
            )
        ]
        self.assertIn('storeExitCodeObservation(state, "exit", code);', handlers)
        self.assertIn('storeExitCodeObservation(state, "close", code);', handlers)
        self.assertIn("state.exitSignalObserved = signal !== null;", handlers)
        self.assertIn("state.closeSignalObserved = signal !== null;", handlers)
        self.assertNotIn("child.exitCode", source)
        self.assertNotIn("child.signalCode", source)

        classifier = source[
            source.index("function classifyObservation") : source.index(
                "function buildTerminal"
            )
        ]
        refusal_section = classifier[
            classifier.index("let refusalCode") : classifier.index(
                "return Object.freeze"
            )
        ]
        self.assertNotIn("exitCloseCodeRelation", refusal_section)
        for required in (
            "node_close_event_code_integer: state.closeCodeInteger",
            "node_close_event_code_kind: state.closeCodeKind",
            "node_close_event_observed: state.closeObserved",
            "node_close_event_signal_observed: state.closeSignalObserved",
            "node_exit_close_code_relation: observation.exitCloseCodeRelation",
            "node_exit_event_code_integer: state.exitCodeInteger",
            "node_exit_event_code_kind: state.exitCodeKind",
            "node_exit_event_observed: state.exitObserved",
            "node_exit_event_signal_observed: state.exitSignalObserved",
            'causal_inference: "PROHIBITED"',
            "external_authority_consumed: false",
            "os_exit_status_authenticated: false",
            "rule202_execution_authority_consumed: true",
            'success_claim: "NONE"',
        ):
            self.assertIn(required, source)

    def test_completion_predicate_is_exact_and_noncausal(self) -> None:
        _, source = read_ascii_lf(TRANSPORT)
        classifier = source[
            source.index("function classifyObservation") : source.index(
                "function buildTerminal"
            )
        ]
        required_in_order = [
            "state.outerDeadlineExpired || state.cancelRequested || state.terminationRequested",
            "!state.spawnObserved || state.spawnErrorObserved",
            "!state.closeObserved",
            'stdoutStatus !== "EMPTY"',
            'stderrPresence !== "ABSENT"',
            'exitDisposition !== "CODE_0"',
            "!tempRootEmpty",
            "!postRunIdentityAccepted",
        ]
        positions = [classifier.index(value) for value in required_in_order]
        self.assertEqual(positions, sorted(positions))
        self.assertIn('"ZERO_BYTE_BOUND_ARGUMENT_OBSERVATION_COMPLETED"', classifier)
        self.assertIn('entry_execution: "NOT_INDEPENDENTLY_PROVED"', source)
        self.assertIn('entry_file_open: "NOT_INDEPENDENTLY_PROVED"', source)
        self.assertIn('entry_interpretation: "NOT_INDEPENDENTLY_PROVED"', source)
        self.assertIn('inference_scope: "NONCAUSAL_PROCESS_OBSERVATION_ONLY"', source)
        self.assertIn('script_body_reachability: "UNPROVED"', source)
        self.assertIn(
            'static_payload_class: "STATICALLY_BOUND_ZERO_BYTE_REGULAR_FILE"',
            source,
        )
        for forbidden in (
            "FILE_OPEN_PROVED",
            "ENTRY_FILE_OPENED",
            "SCRIPT_BODY_REACHED",
            "SCRIPT_BODY_EXECUTION_PROVED",
            "ENTRY_EXECUTED",
            "ENTRY_EXECUTION_PROVED",
            "ENTRY_INTERPRETED",
            "HOST_FIRST_SCRIPT_BODY_REACHED",
            "LF_FILE_PROCESSED",
            "HOST_FILE_OPEN_PROVED",
            "EMPTY_FILE_EXECUTED",
            "PARSER_REACHED",
            "ZERO_BYTE_FILE_ACCEPTED",
            "HOST_SCRIPT_NOT_EXECUTED",
        ):
            self.assertNotIn(forbidden, source)

    def test_namespace_terminal_and_once_order_are_closed(self) -> None:
        _, source = read_ascii_lf(TRANSPORT)
        for required in (
            "await proveActionNamespaceAbsent();",
            "await createFreshDirectory(ACTION_ID_ROOT",
            "await createFreshDirectory(EXACT_ACTION_ROOT",
            "await createFreshDirectory(TEMP_ROOT",
            "await link(TERMINAL_PENDING_PATH, TERMINAL_PATH)",
            "pendingMetadata.nlink !== 2",
            "finalMetadata.nlink !== 2",
            "await unlink(TERMINAL_PENDING_PATH)",
            "finalAfterUnlink.nlink !== 1",
            'rule2_credit: "NONE"',
            'stage_a_status: "NOT_EXECUTED"',
        ):
            self.assertIn(required, source)
        runner = source[source.index("export async function runRule202") :]
        positions = [
            runner.index("consumeOnceGuard();"),
            runner.index("assertPlatformAndImportContract();"),
            runner.index("const plan = await preflight"),
            runner.index("await createActionNamespace();"),
            runner.index("const processState = await runHost"),
            runner.index("await reverifyBoundIdentities(plan, options);"),
            runner.index("const terminalIdentity = await publishTerminal(terminal);"),
        ]
        self.assertEqual(positions, sorted(positions))

    def test_caller_and_outer_are_exact_raw_constants(self) -> None:
        test_source = Path(__file__).read_text(encoding="ascii")
        self.assertIn("RULE202_CALLER_SOURCE = r'''", test_source)
        self.assertIn("RULE202_OUTER_SOURCE = r'''", test_source)
        self.assertNotIn("def caller_source", test_source)
        self.assertNotIn("def outer_call_source", test_source)
        self.assertTrue(RULE202_CALLER_SOURCE.endswith("\n"))
        self.assertTrue(RULE202_OUTER_SOURCE.endswith("\n"))
        self.assertTrue(
            RULE202_OUTER_SOURCE.startswith(
                '// @exec: {"yield_time_ms": 60000, "max_output_tokens": 3000}\n'
            )
        )
        RULE202_CALLER_SOURCE.encode("ascii")
        RULE202_OUTER_SOURCE.encode("ascii")
        prefix = "const callerSource = String.raw`"
        suffix = "`;\nconst RECEIPT_KEYS"
        self.assertEqual(RULE202_OUTER_SOURCE.count(prefix), 1)
        start = RULE202_OUTER_SOURCE.index(prefix) + len(prefix)
        end = RULE202_OUTER_SOURCE.index(suffix, start)
        self.assertEqual(RULE202_OUTER_SOURCE[start:end], RULE202_CALLER_SOURCE)

    def test_frozen_source_identities(self) -> None:
        caller = RULE202_CALLER_SOURCE.encode("ascii")
        outer = RULE202_OUTER_SOURCE.encode("ascii")
        self.assertEqual(len(caller), RULE202_CALLER_BYTE_COUNT)
        self.assertEqual(sha256(caller), RULE202_CALLER_SHA256)
        self.assertEqual(len(outer), RULE202_OUTER_BYTE_COUNT)
        self.assertEqual(sha256(outer), RULE202_OUTER_SHA256)

    def test_caller_exact_runtime_envelope(self) -> None:
        source = RULE202_CALLER_SOURCE
        self.assertIn(f'const PLAN_SHA256 = "{PLAN_SHA256}";', source)
        self.assertIn(
            'const AUTHORIZED_ROOT = "C:\\\\Projects\\\\Market Rotation Intelligence Engine";',
            source,
        )
        self.assertIn("cwdDescriptor.value !== AUTHORIZED_ROOT", source)
        self.assertEqual(source.count("await import(TRANSPORT_URL)"), 1)
        self.assertEqual(
            source.count("await runnerDescriptor.value(options)"), 1
        )
        self.assertEqual(source.count("nodeRepl.write("), 1)
        self.assertIn("assertGuardAbsent();", source)
        self.assertIn("assertGuardConsumed();", source)
        self.assertIn(
            'if (!same(exportNames, ["runRule202ExactExitCloseCodeProbe"])) fail();',
            source,
        )
        self.assertIn("const options = Object.freeze({", source)
        self.assertIn("Object.getOwnPropertyDescriptors(moduleNamespace)", source)
        self.assertIn("Object.getOwnPropertyDescriptors(value)", source)
        self.assertIn("descriptor.get !== undefined", source)
        self.assertIn("descriptor.set !== undefined", source)
        self.assertIn("descriptor.configurable !== false", source)
        self.assertIn("descriptor.writable !== false", source)
        self.assertIn("!RECEIPT_TUPLES.includes(tuple)", source)
        self.assertIn("!RESULT_TUPLES.includes(tuple)", source)
        self.assertIn("function validateNodeEventCode(", source)
        self.assertIn("function validateExitCloseObservation(", source)
        self.assertIn("validateExitCloseObservation(admitted);", source)
        self.assertIn("Number.isSafeInteger(integerValue)", source)
        self.assertIn("Object.is(integerValue, -0)", source)
        self.assertIn('expectedRelation = "UNPROVED"', source)
        self.assertIn('? "EXACT_MATCH"\n        : "DIFFERENT"', source)
        self.assertIn('causalInference !== "PROHIBITED"', source)
        self.assertIn('osExitStatusAuthenticated !== false', source)
        self.assertIn('externalAuthorityConsumed !== false', source)
        self.assertIn('rule202ExecutionAuthorityConsumed !== true', source)
        self.assertIn('successClaim !== "NONE"', source)
        self.assertIn("externalAuthorityConsumed: false", source)
        self.assertIn("rule202ExecutionAuthorityConsumed: true", source)
        self.assertNotIn("RECEIPT_STAGES", source)
        self.assertNotIn("RECEIPT_NAMESPACES", source)
        self.assertNotIn("RECEIPT_REFUSALS", source)
        self.assertNotIn("RESULT_DISPOSITIONS", source)
        self.assertNotIn("STDOUT_STATUSES", source)
        self.assertNotIn("STDERR_PRESENCES", source)
        self.assertNotIn("RESULT_REFUSALS", source)
        self.assertIn('refusalCode: "CALLER_EXECUTION_REFUSED"', source)
        self.assertEqual(source.count("catch {}"), 1)
        self.assertNotIn("console.", source)
        self.assertNotIn("error.message", source)
        self.assertNotIn("error.stack", source)

    def test_envelope_tuple_matrices_reject_invalid_cross_products(self) -> None:
        valid_receipt = (
            "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|"
            "ACTION_ID_ROOT_NOT_ABSENT"
        )
        invalid_receipts = (
            "PREFLIGHT_ACCEPTED|ABSENCE_PROVED|TRANSPORT_PREFLIGHT_REFUSED",
            "TRANSPORT_ENTERED|NOT_CONTACTED|ACTION_ID_ROOT_NOT_ABSENT",
            "PLAN_ACCEPTED|ABSENCE_PROVED|ENTRY_IDENTITY_REFUSED",
        )
        valid_result = "ZERO_BYTE_BOUND_ARGUMENT_OBSERVATION_COMPLETED|EMPTY|ABSENT|NONE"
        invalid_results = (
            "ZERO_BYTE_BOUND_ARGUMENT_OBSERVATION_COMPLETED|PRESENT|ABSENT|NONE",
            "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|ABSENT|NONE",
            "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|ABSENT|HOST_CLOSE_UNPROVED",
        )
        for source in (RULE202_CALLER_SOURCE, RULE202_OUTER_SOURCE):
            self.assertIn(valid_receipt, source)
            self.assertIn(valid_result, source)
            for invalid in (*invalid_receipts, *invalid_results):
                self.assertNotIn(invalid, source)
        _, transport_source = read_ascii_lf(TRANSPORT)
        self.assertIn(
            'if (progress.namespaceState === "NOT_CONTACTED") {',
            transport_source,
        )
        self.assertNotIn(
            'progress.namespaceState === "ABSENCE_PROVED"',
            transport_source,
        )

    def test_outer_exact_tool_and_response_envelope(self) -> None:
        source = RULE202_OUTER_SOURCE
        self.assertEqual(source.count("await tools.mcp__node_repl__js_reset("), 1)
        self.assertEqual(source.count("await tools.mcp__node_repl__js("), 1)
        self.assertEqual(source.count("text(outerText);"), 1)
        self.assertIn("code: callerSource", source)
        self.assertIn("timeout_ms: 360000", source)
        self.assertIn('title: "MRIE Rule 202 exact exit/close-code probe"', source)
        self.assertIn(
            'const resetResult = admitDataObject(rawReset, ["content","isError"]);',
            source,
        )
        self.assertIn("resetResult.isError !== false", source)
        self.assertIn(
            'resetBlock.type !== "text" || resetBlock.text !== "js kernel reset"',
            source,
        )
        self.assertIn(
            'const callResult = admitDataObject(rawResult, ["content","isError"]);',
            source,
        )
        self.assertIn("callResult.isError !== false", source)
        self.assertIn('"externalAuthorityConsumed":false', source)
        self.assertIn('"rule202ExecutionAuthorityConsumed":true', source)
        self.assertIn("function validateNodeEventCodeOuter(", source)
        self.assertIn("function validateExitCloseObservationOuter(", source)
        self.assertIn("validateExitCloseObservationOuter(admitted);", source)
        self.assertIn("const resultBlock = admitOneTextBlock(callResult.content);", source)
        self.assertIn("const ownKeys = Reflect.ownKeys(value);", source)
        self.assertIn("const descriptors = Object.getOwnPropertyDescriptors(value);", source)
        self.assertIn("descriptor.configurable !== true", source)
        self.assertIn("descriptor.writable !== true", source)
        self.assertIn("descriptors.length.configurable !== false", source)
        self.assertIn('descriptors["0"].configurable !== true', source)
        self.assertIn("validateReceiptOuter(envelope.receipt);", source)
        self.assertIn("validateResultOuter(envelope.result);", source)
        self.assertEqual(source.count("!RECEIPT_TUPLES.includes(tuple)"), 2)
        self.assertEqual(source.count("!RESULT_TUPLES.includes(tuple)"), 2)
        self.assertIn('envelope.refusalCode !== "CALLER_EXECUTION_REFUSED"', source)
        self.assertIn("outerText = validateCallerText(resultBlock.text);", source)
        self.assertEqual(source.count("catch {}"), 2)
        self.assertNotIn("console.", source)
        self.assertNotIn("error.message", source)
        self.assertNotIn("error.stack", source)


if __name__ == "__main__":
    unittest.main()
