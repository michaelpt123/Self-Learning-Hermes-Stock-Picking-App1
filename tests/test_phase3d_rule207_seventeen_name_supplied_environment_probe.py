from __future__ import annotations

import hashlib
import re
import stat
import unittest
from pathlib import Path


ROOT = Path(r"C:\Projects\Market Rotation Intelligence Engine")
MODE = "EXACT_EXIT_CLOSE_CODE_OBSERVATION_PROBE"
ENTRY = ROOT / "scripts" / "phase3d_rule207_seventeen_name_supplied_environment_probe_entry.ps1"
TRANSPORT = ROOT / "scripts" / "phase3d_rule207_seventeen_name_supplied_environment_probe_transport.mjs"
EXPECTED_ENTRY_SHA256 = "E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855"
EXPECTED_TRANSPORT_BYTE_COUNT = 54644
EXPECTED_TRANSPORT_SHA256 = "B66AE4DE49E022C8B832D85D33C08F86FF1F989CD9CA133B4D3B12A9D77047B6"
COMPARISON_BASELINE_TERMINAL_SHA256 = "A5B4CD751E35808B22052CB7D999DB1CF6B421D4E3E5961CB45F1020C5193FD7"
ACTION_ID_TOKEN = "__MRIE_ACTION_ID_32_LOWER_HEX__"
PLAN_SHA256_TOKEN = "__MRIE_PLAN_SHA256_64_UPPER_HEX__"
ACTION_ID_TOKEN_BYTES = ACTION_ID_TOKEN.encode("ascii")
PLAN_SHA256_TOKEN_BYTES = PLAN_SHA256_TOKEN.encode("ascii")
CALLER_ACTION_ID_TOKEN_COUNT = 1
CALLER_PLAN_SHA256_TOKEN_COUNT = 1
OUTER_ACTION_ID_TOKEN_COUNT = 2
OUTER_PLAN_SHA256_TOKEN_COUNT = 1

ENVIRONMENT_NAMES = [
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
]
OMITTED_ENVIRONMENT_NAMES = [
    "HOMEDRIVE",
    "HOMEPATH",
    "USERDOMAIN",
    "USERNAME",
    "USERPROFILE",
]

RULE207_CALLER_TEMPLATE = r'''"use strict";
const AUTHORIZED_ROOT = "C:\\Projects\\Market Rotation Intelligence Engine";
const ACTION_ID = "__MRIE_ACTION_ID_32_LOWER_HEX__";
const ATTEMPT = "attempt-000001";
const MODE = "EXACT_EXIT_CLOSE_CODE_OBSERVATION_PROBE";
const PLAN_SHA256 = "__MRIE_PLAN_SHA256_64_UPPER_HEX__";
const ASSURANCE = "REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION";
const COMPARISON_BASELINE_RULE = 202;
const COMPARISON_BASELINE_TERMINAL_SHA256 = "A5B4CD751E35808B22052CB7D999DB1CF6B421D4E3E5961CB45F1020C5193FD7";
const COMPARISON_RESULT_CLASSES = Object.freeze(["NO_DIFFERENTIAL_OBSERVED","DIFFERENTIAL_OBSERVED","INDETERMINATE"]);
const INDETERMINATE_REFUSALS = Object.freeze(["HOST_DEADLINE_OR_TERMINATION_REFUSED","HOST_SPAWN_UNPROVED","HOST_CALLBACK_LIFECYCLE_UNPROVED","HOST_SIGNAL_OBSERVED","HOST_CODE_OBSERVATION_UNPROVED","STDOUT_LIFECYCLE_UNPROVED","STDERR_LIFECYCLE_UNPROVED","TEMP_ROOT_EMPTY_STATE_UNPROVED","POST_RUN_IDENTITY_REFUSED"]);
const TRANSPORT_URL = "file:///C:/Projects/Market%20Rotation%20Intelligence%20Engine/scripts/phase3d_rule207_seventeen_name_supplied_environment_probe_transport.mjs";
const ONCE_GUARD = Symbol.for("mrie.rule207.seventeen_name_supplied_environment_probe.once");
const RECEIPT_KEYS = Object.freeze(["actionId","assurance","attempt","causalInference","cleanEnvironmentProof","comparisonBaselineRule","comparisonBaselineTerminalSha256","comparisonResultClass","disposition","entryExecution","entryFileOpen","entryInterpretation","effectiveEnvironment","externalAuthorityConsumed","highestCompletedStage","hermeticity","inferenceScope","kind","mode","namespaceState","osExitStatusAuthenticated","productionCorrection","refusalCode","rule2Credit","rule207ExecutionAuthorityConsumed","schema","scriptBodyReachability","stageAStatus","staticPayloadClass","successClaim","transportSuppliedNameCount"]);
const RESULT_KEYS = Object.freeze(["actionId","assurance","attempt","causalInference","cleanEnvironmentProof","codeObservationScope","comparisonBaselineRule","comparisonBaselineTerminalSha256","comparisonResultClass","disposition","entryExecution","entryFileOpen","entryInterpretation","effectiveEnvironment","externalAuthorityConsumed","highestCompletedStage","hostCloseObserved","hostExitDisposition","hermeticity","kind","inferenceScope","mode","namespaceState","nodeCloseEventCodeInteger","nodeCloseEventCodeKind","nodeCloseEventObserved","nodeCloseEventSignalObserved","nodeExitCloseCodeRelation","nodeExitEventCodeInteger","nodeExitEventCodeKind","nodeExitEventObserved","nodeExitEventSignalObserved","osExitStatusAuthenticated","productionCorrection","refusalCode","rule2Credit","rule207ExecutionAuthorityConsumed","schema","scriptBodyReachability","stageAStatus","staticPayloadClass","stderrPresence","stdoutObservedSaturated","stdoutStatus","successClaim","terminalByteCount","terminalSha256","transportSuppliedNameCount"]);
const RECEIPT_TUPLES = Object.freeze([
  "ACTION_BINDING_DERIVED|NOT_CONTACTED|MONOTONIC_CLOCK_REFUSED",
  "ACTION_BINDING_DERIVED|NOT_CONTACTED|PREFLIGHT_DEADLINE_EXPIRED",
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
  "ACTION_BINDING_DERIVED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "PLAN_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "ENTRY_IDENTITY_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
]);
function fail() {
  throw new Error("RULE207_CALLER_REFUSED");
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
    value.causalInference !== "PROHIBITED" ||
    value.cleanEnvironmentProof !== false ||
    value.comparisonBaselineRule !== COMPARISON_BASELINE_RULE ||
    value.comparisonBaselineTerminalSha256 !== COMPARISON_BASELINE_TERMINAL_SHA256 ||
    !COMPARISON_RESULT_CLASSES.includes(value.comparisonResultClass) ||
    value.entryExecution !== "NOT_INDEPENDENTLY_PROVED" ||
    value.entryFileOpen !== "NOT_INDEPENDENTLY_PROVED" ||
    value.entryInterpretation !== "NOT_INDEPENDENTLY_PROVED" ||
    value.effectiveEnvironment !== "UNPROVED" ||
    value.externalAuthorityConsumed !== false ||
    value.hermeticity !== false ||
    value.inferenceScope !== "NONCAUSAL_PROCESS_OBSERVATION_ONLY" ||
    value.mode !== MODE ||
    value.osExitStatusAuthenticated !== false ||
    value.productionCorrection !== "NOT_ESTABLISHED" ||
    value.rule2Credit !== "NONE" ||
    value.rule207ExecutionAuthorityConsumed !== true ||
    value.scriptBodyReachability !== "UNPROVED" ||
    value.stageAStatus !== "NOT_EXECUTED" ||
    value.staticPayloadClass !== "STATICALLY_BOUND_ZERO_BYTE_REGULAR_FILE" ||
    value.successClaim !== "NONE" ||
    value.transportSuppliedNameCount !== 17
  ) fail();
}
function validateReceipt(value) {
  const admitted = admitFrozen(value, RECEIPT_KEYS);
  validateCommon(admitted);
  const tuple = admitted.highestCompletedStage + "|" + admitted.namespaceState + "|" + admitted.refusalCode;
  if (
    admitted.kind !== "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_PROBE_PREFLIGHT_RECEIPT" ||
    admitted.schema !== "mrie.rule207.seventeen_name_supplied_environment_probe.preflight_receipt.v1" ||
    admitted.disposition !== "PREFLIGHT_INDETERMINATE" ||
    admitted.comparisonResultClass !== "INDETERMINATE" ||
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
  const stdoutComparable = admitted.stdoutStatus === "EMPTY" || admitted.stdoutStatus === "PRESENT";
  const stderrComparable = admitted.stderrPresence === "ABSENT" || admitted.stderrPresence === "PRESENT";
  const callbacksComparable =
    admitted.nodeExitEventObserved &&
    admitted.nodeCloseEventObserved &&
    !admitted.nodeExitEventSignalObserved &&
    !admitted.nodeCloseEventSignalObserved &&
    admitted.nodeExitEventCodeKind === "INTEGER" &&
    admitted.nodeCloseEventCodeKind === "INTEGER" &&
    (admitted.nodeExitCloseCodeRelation === "EXACT_MATCH" || admitted.nodeExitCloseCodeRelation === "DIFFERENT");
  if (
    admitted.codeObservationScope !== "NODE_REPORTED_EXIT_AND_CLOSE_EVENT_ARGUMENTS_ONLY" ||
    !["EMPTY","PRESENT","UNPROVED"].includes(admitted.stdoutStatus) ||
    !["ABSENT","PRESENT","UNPROVED"].includes(admitted.stderrPresence) ||
    admitted.kind !== "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_PROBE_RESULT" ||
    admitted.schema !== "mrie.rule207.seventeen_name_supplied_environment_probe.result.v1" ||
    admitted.highestCompletedStage !== "TERMINAL_READBACK_ACCEPTED" ||
    admitted.namespaceState !== "TERMINAL_READBACK_ACCEPTED" ||
    !Number.isSafeInteger(admitted.stdoutObservedSaturated) ||
    admitted.stdoutObservedSaturated < 0 ||
    admitted.stdoutObservedSaturated > 1 ||
    (admitted.stdoutStatus === "EMPTY" && admitted.stdoutObservedSaturated !== 0) ||
    (admitted.stdoutStatus === "PRESENT" && admitted.stdoutObservedSaturated !== 1) ||
    !Number.isSafeInteger(admitted.terminalByteCount) ||
    admitted.terminalByteCount <= 0 ||
    admitted.terminalByteCount > 16384 ||
    typeof admitted.terminalSha256 !== "string" ||
    !/^[0-9A-F]{64}$/.test(admitted.terminalSha256)
  ) fail();
  if (admitted.comparisonResultClass === "INDETERMINATE") {
    if (admitted.disposition !== "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_COMPARISON_INDETERMINATE" || !INDETERMINATE_REFUSALS.includes(admitted.refusalCode)) fail();
  } else {
    if (!stdoutComparable || !stderrComparable || !callbacksComparable || admitted.disposition !== "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_COMPARISON_CLASSIFIED" || admitted.refusalCode !== "NONE") fail();
    const baselineMatches =
      admitted.nodeExitEventCodeInteger === 4294901760 &&
      admitted.nodeCloseEventCodeInteger === 4294901760 &&
      admitted.nodeExitCloseCodeRelation === "EXACT_MATCH" &&
      admitted.stdoutStatus === "EMPTY" &&
      admitted.stdoutObservedSaturated === 0 &&
      admitted.stderrPresence === "PRESENT";
    const expectedClass = baselineMatches ? "NO_DIFFERENTIAL_OBSERVED" : "DIFFERENTIAL_OBSERVED";
    if (admitted.comparisonResultClass !== expectedClass) fail();
  }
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
  assurance: ASSURANCE,
  attempt: ATTEMPT,
  causalInference: "PROHIBITED",
  cleanEnvironmentProof: false,
  comparisonBaselineRule: COMPARISON_BASELINE_RULE,
  comparisonBaselineTerminalSha256: COMPARISON_BASELINE_TERMINAL_SHA256,
  comparisonResultClass: "INDETERMINATE",
  effectiveEnvironment: "UNPROVED",
  entryExecution: "NOT_INDEPENDENTLY_PROVED",
  entryFileOpen: "NOT_INDEPENDENTLY_PROVED",
  entryInterpretation: "NOT_INDEPENDENTLY_PROVED",
  externalAuthorityConsumed: false,
  hermeticity: false,
  inferenceScope: "NONCAUSAL_PROCESS_OBSERVATION_ONLY",
  kind: "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_PROBE_CALLER_REFUSAL",
  mode: MODE,
  osExitStatusAuthenticated: false,
  productionCorrection: "NOT_ESTABLISHED",
  refusalCode: "CALLER_EXECUTION_REFUSED",
  rule2Credit: "NONE",
  rule207ExecutionAuthorityConsumed: true,
  schema: "mrie.rule207.node_repl_caller_result.v1",
  scriptBodyReachability: "UNPROVED",
  stageAStatus: "NOT_EXECUTED",
  staticPayloadClass: "STATICALLY_BOUND_ZERO_BYTE_REGULAR_FILE",
  successClaim: "NONE",
  transportSuppliedNameCount: 17
});
try {
  assertGuardAbsent();
  const moduleNamespace = await import(TRANSPORT_URL);
  assertGuardAbsent();
  const exportNames = Object.getOwnPropertyNames(moduleNamespace);
  if (!same(exportNames, ["runRule207SeventeenNameSuppliedEnvironmentProbe"])) fail();
  const exportDescriptors = Object.getOwnPropertyDescriptors(moduleNamespace);
  const runnerDescriptor = exportDescriptors.runRule207SeventeenNameSuppliedEnvironmentProbe;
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
      kind: "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_PROBE_CALLER_RECEIPT",
      receipt,
      schema: "mrie.rule207.node_repl_caller_result.v1"
    });
  } else if (same([...rawKeys].sort(), [...RESULT_KEYS].sort())) {
    const result = validateResult(raw);
    callerEnvelope = Object.freeze({
      kind: "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_PROBE_CALLER_RESULT",
      result,
      schema: "mrie.rule207.node_repl_caller_result.v1"
    });
  } else {
    fail();
  }
} catch {}
nodeRepl.write(JSON.stringify(callerEnvelope));
'''

RULE207_OUTER_TEMPLATE = r'''// @exec: {"yield_time_ms": 60000, "max_output_tokens": 3000}
const callerSource = String.raw`"use strict";
const AUTHORIZED_ROOT = "C:\\Projects\\Market Rotation Intelligence Engine";
const ACTION_ID = "__MRIE_ACTION_ID_32_LOWER_HEX__";
const ATTEMPT = "attempt-000001";
const MODE = "EXACT_EXIT_CLOSE_CODE_OBSERVATION_PROBE";
const PLAN_SHA256 = "__MRIE_PLAN_SHA256_64_UPPER_HEX__";
const ASSURANCE = "REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION";
const COMPARISON_BASELINE_RULE = 202;
const COMPARISON_BASELINE_TERMINAL_SHA256 = "A5B4CD751E35808B22052CB7D999DB1CF6B421D4E3E5961CB45F1020C5193FD7";
const COMPARISON_RESULT_CLASSES = Object.freeze(["NO_DIFFERENTIAL_OBSERVED","DIFFERENTIAL_OBSERVED","INDETERMINATE"]);
const INDETERMINATE_REFUSALS = Object.freeze(["HOST_DEADLINE_OR_TERMINATION_REFUSED","HOST_SPAWN_UNPROVED","HOST_CALLBACK_LIFECYCLE_UNPROVED","HOST_SIGNAL_OBSERVED","HOST_CODE_OBSERVATION_UNPROVED","STDOUT_LIFECYCLE_UNPROVED","STDERR_LIFECYCLE_UNPROVED","TEMP_ROOT_EMPTY_STATE_UNPROVED","POST_RUN_IDENTITY_REFUSED"]);
const TRANSPORT_URL = "file:///C:/Projects/Market%20Rotation%20Intelligence%20Engine/scripts/phase3d_rule207_seventeen_name_supplied_environment_probe_transport.mjs";
const ONCE_GUARD = Symbol.for("mrie.rule207.seventeen_name_supplied_environment_probe.once");
const RECEIPT_KEYS = Object.freeze(["actionId","assurance","attempt","causalInference","cleanEnvironmentProof","comparisonBaselineRule","comparisonBaselineTerminalSha256","comparisonResultClass","disposition","entryExecution","entryFileOpen","entryInterpretation","effectiveEnvironment","externalAuthorityConsumed","highestCompletedStage","hermeticity","inferenceScope","kind","mode","namespaceState","osExitStatusAuthenticated","productionCorrection","refusalCode","rule2Credit","rule207ExecutionAuthorityConsumed","schema","scriptBodyReachability","stageAStatus","staticPayloadClass","successClaim","transportSuppliedNameCount"]);
const RESULT_KEYS = Object.freeze(["actionId","assurance","attempt","causalInference","cleanEnvironmentProof","codeObservationScope","comparisonBaselineRule","comparisonBaselineTerminalSha256","comparisonResultClass","disposition","entryExecution","entryFileOpen","entryInterpretation","effectiveEnvironment","externalAuthorityConsumed","highestCompletedStage","hostCloseObserved","hostExitDisposition","hermeticity","kind","inferenceScope","mode","namespaceState","nodeCloseEventCodeInteger","nodeCloseEventCodeKind","nodeCloseEventObserved","nodeCloseEventSignalObserved","nodeExitCloseCodeRelation","nodeExitEventCodeInteger","nodeExitEventCodeKind","nodeExitEventObserved","nodeExitEventSignalObserved","osExitStatusAuthenticated","productionCorrection","refusalCode","rule2Credit","rule207ExecutionAuthorityConsumed","schema","scriptBodyReachability","stageAStatus","staticPayloadClass","stderrPresence","stdoutObservedSaturated","stdoutStatus","successClaim","terminalByteCount","terminalSha256","transportSuppliedNameCount"]);
const RECEIPT_TUPLES = Object.freeze([
  "ACTION_BINDING_DERIVED|NOT_CONTACTED|MONOTONIC_CLOCK_REFUSED",
  "ACTION_BINDING_DERIVED|NOT_CONTACTED|PREFLIGHT_DEADLINE_EXPIRED",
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
  "ACTION_BINDING_DERIVED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "PLAN_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "ENTRY_IDENTITY_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
]);
function fail() {
  throw new Error("RULE207_CALLER_REFUSED");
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
    value.causalInference !== "PROHIBITED" ||
    value.cleanEnvironmentProof !== false ||
    value.comparisonBaselineRule !== COMPARISON_BASELINE_RULE ||
    value.comparisonBaselineTerminalSha256 !== COMPARISON_BASELINE_TERMINAL_SHA256 ||
    !COMPARISON_RESULT_CLASSES.includes(value.comparisonResultClass) ||
    value.entryExecution !== "NOT_INDEPENDENTLY_PROVED" ||
    value.entryFileOpen !== "NOT_INDEPENDENTLY_PROVED" ||
    value.entryInterpretation !== "NOT_INDEPENDENTLY_PROVED" ||
    value.effectiveEnvironment !== "UNPROVED" ||
    value.externalAuthorityConsumed !== false ||
    value.hermeticity !== false ||
    value.inferenceScope !== "NONCAUSAL_PROCESS_OBSERVATION_ONLY" ||
    value.mode !== MODE ||
    value.osExitStatusAuthenticated !== false ||
    value.productionCorrection !== "NOT_ESTABLISHED" ||
    value.rule2Credit !== "NONE" ||
    value.rule207ExecutionAuthorityConsumed !== true ||
    value.scriptBodyReachability !== "UNPROVED" ||
    value.stageAStatus !== "NOT_EXECUTED" ||
    value.staticPayloadClass !== "STATICALLY_BOUND_ZERO_BYTE_REGULAR_FILE" ||
    value.successClaim !== "NONE" ||
    value.transportSuppliedNameCount !== 17
  ) fail();
}
function validateReceipt(value) {
  const admitted = admitFrozen(value, RECEIPT_KEYS);
  validateCommon(admitted);
  const tuple = admitted.highestCompletedStage + "|" + admitted.namespaceState + "|" + admitted.refusalCode;
  if (
    admitted.kind !== "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_PROBE_PREFLIGHT_RECEIPT" ||
    admitted.schema !== "mrie.rule207.seventeen_name_supplied_environment_probe.preflight_receipt.v1" ||
    admitted.disposition !== "PREFLIGHT_INDETERMINATE" ||
    admitted.comparisonResultClass !== "INDETERMINATE" ||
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
  const stdoutComparable = admitted.stdoutStatus === "EMPTY" || admitted.stdoutStatus === "PRESENT";
  const stderrComparable = admitted.stderrPresence === "ABSENT" || admitted.stderrPresence === "PRESENT";
  const callbacksComparable =
    admitted.nodeExitEventObserved &&
    admitted.nodeCloseEventObserved &&
    !admitted.nodeExitEventSignalObserved &&
    !admitted.nodeCloseEventSignalObserved &&
    admitted.nodeExitEventCodeKind === "INTEGER" &&
    admitted.nodeCloseEventCodeKind === "INTEGER" &&
    (admitted.nodeExitCloseCodeRelation === "EXACT_MATCH" || admitted.nodeExitCloseCodeRelation === "DIFFERENT");
  if (
    admitted.codeObservationScope !== "NODE_REPORTED_EXIT_AND_CLOSE_EVENT_ARGUMENTS_ONLY" ||
    !["EMPTY","PRESENT","UNPROVED"].includes(admitted.stdoutStatus) ||
    !["ABSENT","PRESENT","UNPROVED"].includes(admitted.stderrPresence) ||
    admitted.kind !== "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_PROBE_RESULT" ||
    admitted.schema !== "mrie.rule207.seventeen_name_supplied_environment_probe.result.v1" ||
    admitted.highestCompletedStage !== "TERMINAL_READBACK_ACCEPTED" ||
    admitted.namespaceState !== "TERMINAL_READBACK_ACCEPTED" ||
    !Number.isSafeInteger(admitted.stdoutObservedSaturated) ||
    admitted.stdoutObservedSaturated < 0 ||
    admitted.stdoutObservedSaturated > 1 ||
    (admitted.stdoutStatus === "EMPTY" && admitted.stdoutObservedSaturated !== 0) ||
    (admitted.stdoutStatus === "PRESENT" && admitted.stdoutObservedSaturated !== 1) ||
    !Number.isSafeInteger(admitted.terminalByteCount) ||
    admitted.terminalByteCount <= 0 ||
    admitted.terminalByteCount > 16384 ||
    typeof admitted.terminalSha256 !== "string" ||
    !/^[0-9A-F]{64}$/.test(admitted.terminalSha256)
  ) fail();
  if (admitted.comparisonResultClass === "INDETERMINATE") {
    if (admitted.disposition !== "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_COMPARISON_INDETERMINATE" || !INDETERMINATE_REFUSALS.includes(admitted.refusalCode)) fail();
  } else {
    if (!stdoutComparable || !stderrComparable || !callbacksComparable || admitted.disposition !== "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_COMPARISON_CLASSIFIED" || admitted.refusalCode !== "NONE") fail();
    const baselineMatches =
      admitted.nodeExitEventCodeInteger === 4294901760 &&
      admitted.nodeCloseEventCodeInteger === 4294901760 &&
      admitted.nodeExitCloseCodeRelation === "EXACT_MATCH" &&
      admitted.stdoutStatus === "EMPTY" &&
      admitted.stdoutObservedSaturated === 0 &&
      admitted.stderrPresence === "PRESENT";
    const expectedClass = baselineMatches ? "NO_DIFFERENTIAL_OBSERVED" : "DIFFERENTIAL_OBSERVED";
    if (admitted.comparisonResultClass !== expectedClass) fail();
  }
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
  assurance: ASSURANCE,
  attempt: ATTEMPT,
  causalInference: "PROHIBITED",
  cleanEnvironmentProof: false,
  comparisonBaselineRule: COMPARISON_BASELINE_RULE,
  comparisonBaselineTerminalSha256: COMPARISON_BASELINE_TERMINAL_SHA256,
  comparisonResultClass: "INDETERMINATE",
  effectiveEnvironment: "UNPROVED",
  entryExecution: "NOT_INDEPENDENTLY_PROVED",
  entryFileOpen: "NOT_INDEPENDENTLY_PROVED",
  entryInterpretation: "NOT_INDEPENDENTLY_PROVED",
  externalAuthorityConsumed: false,
  hermeticity: false,
  inferenceScope: "NONCAUSAL_PROCESS_OBSERVATION_ONLY",
  kind: "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_PROBE_CALLER_REFUSAL",
  mode: MODE,
  osExitStatusAuthenticated: false,
  productionCorrection: "NOT_ESTABLISHED",
  refusalCode: "CALLER_EXECUTION_REFUSED",
  rule2Credit: "NONE",
  rule207ExecutionAuthorityConsumed: true,
  schema: "mrie.rule207.node_repl_caller_result.v1",
  scriptBodyReachability: "UNPROVED",
  stageAStatus: "NOT_EXECUTED",
  staticPayloadClass: "STATICALLY_BOUND_ZERO_BYTE_REGULAR_FILE",
  successClaim: "NONE",
  transportSuppliedNameCount: 17
});
try {
  assertGuardAbsent();
  const moduleNamespace = await import(TRANSPORT_URL);
  assertGuardAbsent();
  const exportNames = Object.getOwnPropertyNames(moduleNamespace);
  if (!same(exportNames, ["runRule207SeventeenNameSuppliedEnvironmentProbe"])) fail();
  const exportDescriptors = Object.getOwnPropertyDescriptors(moduleNamespace);
  const runnerDescriptor = exportDescriptors.runRule207SeventeenNameSuppliedEnvironmentProbe;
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
      kind: "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_PROBE_CALLER_RECEIPT",
      receipt,
      schema: "mrie.rule207.node_repl_caller_result.v1"
    });
  } else if (same([...rawKeys].sort(), [...RESULT_KEYS].sort())) {
    const result = validateResult(raw);
    callerEnvelope = Object.freeze({
      kind: "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_PROBE_CALLER_RESULT",
      result,
      schema: "mrie.rule207.node_repl_caller_result.v1"
    });
  } else {
    fail();
  }
} catch {}
nodeRepl.write(JSON.stringify(callerEnvelope));
`;

const RECEIPT_KEYS = Object.freeze(["actionId","assurance","attempt","causalInference","cleanEnvironmentProof","comparisonBaselineRule","comparisonBaselineTerminalSha256","comparisonResultClass","disposition","entryExecution","entryFileOpen","entryInterpretation","effectiveEnvironment","externalAuthorityConsumed","highestCompletedStage","hermeticity","inferenceScope","kind","mode","namespaceState","osExitStatusAuthenticated","productionCorrection","refusalCode","rule2Credit","rule207ExecutionAuthorityConsumed","schema","scriptBodyReachability","stageAStatus","staticPayloadClass","successClaim","transportSuppliedNameCount"]);
const RESULT_KEYS = Object.freeze(["actionId","assurance","attempt","causalInference","cleanEnvironmentProof","codeObservationScope","comparisonBaselineRule","comparisonBaselineTerminalSha256","comparisonResultClass","disposition","entryExecution","entryFileOpen","entryInterpretation","effectiveEnvironment","externalAuthorityConsumed","highestCompletedStage","hostCloseObserved","hostExitDisposition","hermeticity","kind","inferenceScope","mode","namespaceState","nodeCloseEventCodeInteger","nodeCloseEventCodeKind","nodeCloseEventObserved","nodeCloseEventSignalObserved","nodeExitCloseCodeRelation","nodeExitEventCodeInteger","nodeExitEventCodeKind","nodeExitEventObserved","nodeExitEventSignalObserved","osExitStatusAuthenticated","productionCorrection","refusalCode","rule2Credit","rule207ExecutionAuthorityConsumed","schema","scriptBodyReachability","stageAStatus","staticPayloadClass","stderrPresence","stdoutObservedSaturated","stdoutStatus","successClaim","terminalByteCount","terminalSha256","transportSuppliedNameCount"]);
const ASSURANCE = "REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION";
const COMPARISON_BASELINE_RULE = 202;
const COMPARISON_BASELINE_TERMINAL_SHA256 = "A5B4CD751E35808B22052CB7D999DB1CF6B421D4E3E5961CB45F1020C5193FD7";
const COMPARISON_RESULT_CLASSES = Object.freeze(["NO_DIFFERENTIAL_OBSERVED","DIFFERENTIAL_OBSERVED","INDETERMINATE"]);
const INDETERMINATE_REFUSALS = Object.freeze(["HOST_DEADLINE_OR_TERMINATION_REFUSED","HOST_SPAWN_UNPROVED","HOST_CALLBACK_LIFECYCLE_UNPROVED","HOST_SIGNAL_OBSERVED","HOST_CODE_OBSERVATION_UNPROVED","STDOUT_LIFECYCLE_UNPROVED","STDERR_LIFECYCLE_UNPROVED","TEMP_ROOT_EMPTY_STATE_UNPROVED","POST_RUN_IDENTITY_REFUSED"]);
const RECEIPT_TUPLES = Object.freeze([
  "ACTION_BINDING_DERIVED|NOT_CONTACTED|MONOTONIC_CLOCK_REFUSED",
  "ACTION_BINDING_DERIVED|NOT_CONTACTED|PREFLIGHT_DEADLINE_EXPIRED",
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
  "ACTION_BINDING_DERIVED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "PLAN_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "ENTRY_IDENTITY_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
  "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|TRANSPORT_PREFLIGHT_REFUSED",
]);
const OUTER_FALLBACK = "{\"assurance\":\"REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION\",\"attempt\":\"attempt-000001\",\"causalInference\":\"PROHIBITED\",\"cleanEnvironmentProof\":false,\"comparisonBaselineRule\":202,\"comparisonBaselineTerminalSha256\":\"A5B4CD751E35808B22052CB7D999DB1CF6B421D4E3E5961CB45F1020C5193FD7\",\"comparisonResultClass\":\"INDETERMINATE\",\"effectiveEnvironment\":\"UNPROVED\",\"entryExecution\":\"NOT_INDEPENDENTLY_PROVED\",\"entryFileOpen\":\"NOT_INDEPENDENTLY_PROVED\",\"entryInterpretation\":\"NOT_INDEPENDENTLY_PROVED\",\"externalAuthorityConsumed\":false,\"hermeticity\":false,\"inferenceScope\":\"NONCAUSAL_PROCESS_OBSERVATION_ONLY\",\"kind\":\"SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_PROBE_OUTER_REFUSAL\",\"mode\":\"EXACT_EXIT_CLOSE_CODE_OBSERVATION_PROBE\",\"osExitStatusAuthenticated\":false,\"productionCorrection\":\"NOT_ESTABLISHED\",\"refusalCode\":\"OUTER_ENVELOPE_REFUSED\",\"rule2Credit\":\"NONE\",\"rule207ExecutionAuthorityConsumed\":true,\"schema\":\"mrie.rule207.outer_call_result.v1\",\"scriptBodyReachability\":\"UNPROVED\",\"stageAStatus\":\"NOT_EXECUTED\",\"staticPayloadClass\":\"STATICALLY_BOUND_ZERO_BYTE_REGULAR_FILE\",\"successClaim\":\"NONE\",\"transportSuppliedNameCount\":17}";
function failOuter() {
  throw new Error("RULE207_OUTER_REFUSED");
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
    value.actionId !== "__MRIE_ACTION_ID_32_LOWER_HEX__" ||
    value.assurance !== ASSURANCE ||
    value.attempt !== "attempt-000001" ||
    value.causalInference !== "PROHIBITED" ||
    value.cleanEnvironmentProof !== false ||
    value.comparisonBaselineRule !== COMPARISON_BASELINE_RULE ||
    value.comparisonBaselineTerminalSha256 !== COMPARISON_BASELINE_TERMINAL_SHA256 ||
    !COMPARISON_RESULT_CLASSES.includes(value.comparisonResultClass) ||
    value.entryExecution !== "NOT_INDEPENDENTLY_PROVED" ||
    value.entryFileOpen !== "NOT_INDEPENDENTLY_PROVED" ||
    value.entryInterpretation !== "NOT_INDEPENDENTLY_PROVED" ||
    value.effectiveEnvironment !== "UNPROVED" ||
    value.externalAuthorityConsumed !== false ||
    value.hermeticity !== false ||
    value.inferenceScope !== "NONCAUSAL_PROCESS_OBSERVATION_ONLY" ||
    value.mode !== "EXACT_EXIT_CLOSE_CODE_OBSERVATION_PROBE" ||
    value.osExitStatusAuthenticated !== false ||
    value.productionCorrection !== "NOT_ESTABLISHED" ||
    value.rule2Credit !== "NONE" ||
    value.rule207ExecutionAuthorityConsumed !== true ||
    value.scriptBodyReachability !== "UNPROVED" ||
    value.stageAStatus !== "NOT_EXECUTED" ||
    value.staticPayloadClass !== "STATICALLY_BOUND_ZERO_BYTE_REGULAR_FILE" ||
    value.successClaim !== "NONE" ||
    value.transportSuppliedNameCount !== 17
  ) failOuter();
}
function validateReceiptOuter(value) {
  const admitted = admitDataObject(value, RECEIPT_KEYS);
  validateCommonOuter(admitted);
  const tuple = admitted.highestCompletedStage + "|" + admitted.namespaceState + "|" + admitted.refusalCode;
  if (
    admitted.kind !== "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_PROBE_PREFLIGHT_RECEIPT" ||
    admitted.schema !== "mrie.rule207.seventeen_name_supplied_environment_probe.preflight_receipt.v1" ||
    admitted.disposition !== "PREFLIGHT_INDETERMINATE" ||
    admitted.comparisonResultClass !== "INDETERMINATE" ||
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
  const stdoutComparable = admitted.stdoutStatus === "EMPTY" || admitted.stdoutStatus === "PRESENT";
  const stderrComparable = admitted.stderrPresence === "ABSENT" || admitted.stderrPresence === "PRESENT";
  const callbacksComparable =
    admitted.nodeExitEventObserved &&
    admitted.nodeCloseEventObserved &&
    !admitted.nodeExitEventSignalObserved &&
    !admitted.nodeCloseEventSignalObserved &&
    admitted.nodeExitEventCodeKind === "INTEGER" &&
    admitted.nodeCloseEventCodeKind === "INTEGER" &&
    (admitted.nodeExitCloseCodeRelation === "EXACT_MATCH" || admitted.nodeExitCloseCodeRelation === "DIFFERENT");
  if (
    admitted.codeObservationScope !== "NODE_REPORTED_EXIT_AND_CLOSE_EVENT_ARGUMENTS_ONLY" ||
    !["EMPTY","PRESENT","UNPROVED"].includes(admitted.stdoutStatus) ||
    !["ABSENT","PRESENT","UNPROVED"].includes(admitted.stderrPresence) ||
    admitted.kind !== "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_PROBE_RESULT" ||
    admitted.schema !== "mrie.rule207.seventeen_name_supplied_environment_probe.result.v1" ||
    admitted.highestCompletedStage !== "TERMINAL_READBACK_ACCEPTED" ||
    admitted.namespaceState !== "TERMINAL_READBACK_ACCEPTED" ||
    !Number.isSafeInteger(admitted.stdoutObservedSaturated) ||
    admitted.stdoutObservedSaturated < 0 ||
    admitted.stdoutObservedSaturated > 1 ||
    (admitted.stdoutStatus === "EMPTY" && admitted.stdoutObservedSaturated !== 0) ||
    (admitted.stdoutStatus === "PRESENT" && admitted.stdoutObservedSaturated !== 1) ||
    !Number.isSafeInteger(admitted.terminalByteCount) ||
    admitted.terminalByteCount <= 0 ||
    admitted.terminalByteCount > 16384 ||
    typeof admitted.terminalSha256 !== "string" ||
    !/^[0-9A-F]{64}$/.test(admitted.terminalSha256)
  ) failOuter();
  if (admitted.comparisonResultClass === "INDETERMINATE") {
    if (admitted.disposition !== "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_COMPARISON_INDETERMINATE" || !INDETERMINATE_REFUSALS.includes(admitted.refusalCode)) failOuter();
  } else {
    if (!stdoutComparable || !stderrComparable || !callbacksComparable || admitted.disposition !== "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_COMPARISON_CLASSIFIED" || admitted.refusalCode !== "NONE") failOuter();
    const baselineMatches =
      admitted.nodeExitEventCodeInteger === 4294901760 &&
      admitted.nodeCloseEventCodeInteger === 4294901760 &&
      admitted.nodeExitCloseCodeRelation === "EXACT_MATCH" &&
      admitted.stdoutStatus === "EMPTY" &&
      admitted.stdoutObservedSaturated === 0 &&
      admitted.stderrPresence === "PRESENT";
    const expectedClass = baselineMatches ? "NO_DIFFERENTIAL_OBSERVED" : "DIFFERENTIAL_OBSERVED";
    if (admitted.comparisonResultClass !== expectedClass) failOuter();
  }
}
function validateCallerText(textValue) {
  if (typeof textValue !== "string" || textValue.length === 0 || textValue.length > 65536 || !/^[\x20-\x7E]+$/.test(textValue)) failOuter();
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
    if (envelope.kind !== "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_PROBE_CALLER_RECEIPT" || envelope.schema !== "mrie.rule207.node_repl_caller_result.v1") failOuter();
    validateReceiptOuter(envelope.receipt);
  } else if (sameOuter([...keys].sort(), ["kind","result","schema"])) {
    const envelope = admitDataObject(parsed, ["kind","result","schema"]);
    if (envelope.kind !== "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_PROBE_CALLER_RESULT" || envelope.schema !== "mrie.rule207.node_repl_caller_result.v1") failOuter();
    validateResultOuter(envelope.result);
  } else if (sameOuter([...keys].sort(), ["assurance","attempt","causalInference","cleanEnvironmentProof","comparisonBaselineRule","comparisonBaselineTerminalSha256","comparisonResultClass","effectiveEnvironment","entryExecution","entryFileOpen","entryInterpretation","externalAuthorityConsumed","hermeticity","inferenceScope","kind","mode","osExitStatusAuthenticated","productionCorrection","refusalCode","rule207ExecutionAuthorityConsumed","rule2Credit","schema","scriptBodyReachability","stageAStatus","staticPayloadClass","successClaim","transportSuppliedNameCount"])) {
    const envelope = admitDataObject(parsed, ["assurance","attempt","causalInference","cleanEnvironmentProof","comparisonBaselineRule","comparisonBaselineTerminalSha256","comparisonResultClass","effectiveEnvironment","entryExecution","entryFileOpen","entryInterpretation","externalAuthorityConsumed","hermeticity","inferenceScope","kind","mode","osExitStatusAuthenticated","productionCorrection","refusalCode","rule2Credit","rule207ExecutionAuthorityConsumed","schema","scriptBodyReachability","stageAStatus","staticPayloadClass","successClaim","transportSuppliedNameCount"]);
    if (
      envelope.assurance !== ASSURANCE ||
      envelope.attempt !== "attempt-000001" ||
      envelope.causalInference !== "PROHIBITED" ||
      envelope.cleanEnvironmentProof !== false ||
      envelope.comparisonBaselineRule !== COMPARISON_BASELINE_RULE ||
      envelope.comparisonBaselineTerminalSha256 !== COMPARISON_BASELINE_TERMINAL_SHA256 ||
      envelope.comparisonResultClass !== "INDETERMINATE" ||
      envelope.effectiveEnvironment !== "UNPROVED" ||
      envelope.entryExecution !== "NOT_INDEPENDENTLY_PROVED" ||
      envelope.entryFileOpen !== "NOT_INDEPENDENTLY_PROVED" ||
      envelope.entryInterpretation !== "NOT_INDEPENDENTLY_PROVED" ||
      envelope.externalAuthorityConsumed !== false ||
      envelope.hermeticity !== false ||
      envelope.inferenceScope !== "NONCAUSAL_PROCESS_OBSERVATION_ONLY" ||
      envelope.kind !== "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_PROBE_CALLER_REFUSAL" ||
      envelope.mode !== "EXACT_EXIT_CLOSE_CODE_OBSERVATION_PROBE" ||
      envelope.osExitStatusAuthenticated !== false ||
      envelope.productionCorrection !== "NOT_ESTABLISHED" ||
      envelope.refusalCode !== "CALLER_EXECUTION_REFUSED" ||
      envelope.rule2Credit !== "NONE" ||
      envelope.rule207ExecutionAuthorityConsumed !== true ||
      envelope.schema !== "mrie.rule207.node_repl_caller_result.v1" ||
      envelope.scriptBodyReachability !== "UNPROVED" ||
      envelope.stageAStatus !== "NOT_EXECUTED" ||
      envelope.staticPayloadClass !== "STATICALLY_BOUND_ZERO_BYTE_REGULAR_FILE" ||
      envelope.successClaim !== "NONE" ||
      envelope.transportSuppliedNameCount !== 17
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
    title: "MRIE Rule 207 seventeen-name supplied-environment probe"
  });
  const callResult = admitDataObject(rawResult, ["content","isError"]);
  if (callResult.isError !== false) failOuter();
  const resultBlock = admitOneTextBlock(callResult.content);
  if (resultBlock.type !== "text") failOuter();
  outerText = validateCallerText(resultBlock.text);
} catch {}
text(outerText);
'''

RULE207_CALLER_TEMPLATE_BYTE_COUNT = 16259
RULE207_CALLER_TEMPLATE_SHA256 = "59A96397F86E791009D85FAEA0279C3A3E27C9C4AE0CD4DB633C8043B0A6228B"
RULE207_OUTER_TEMPLATE_BYTE_COUNT = 35368
RULE207_OUTER_TEMPLATE_SHA256 = "181A22E5C230692ECCA8986C9CDEF6AF2B07307CB91CA82BA25BF8CFFC5364E3"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def read_ascii_lf(path: Path) -> tuple[bytes, str]:
    data = path.read_bytes()
    if not data or not data.endswith(b"\n"):
        raise AssertionError(f"{path.name}: terminal LF required")
    if b"\x00" in data or b"\r" in data or data.startswith(b"\xef\xbb\xbf"):
        raise AssertionError(f"{path.name}: noncanonical bytes")
    return data, data.decode("ascii")


def _validated_action_id_bytes(action_id: str) -> bytes:
    if (
        type(action_id) is not str
        or len(action_id) != 32
        or any(character not in "0123456789abcdef" for character in action_id)
    ):
        raise ValueError("invalid action_id")
    return action_id.encode("ascii")


def _validated_plan_sha256_bytes(plan_sha256: str) -> bytes:
    if (
        type(plan_sha256) is not str
        or len(plan_sha256) != 64
        or any(character not in "0123456789ABCDEF" for character in plan_sha256)
    ):
        raise ValueError("invalid plan_sha256")
    return plan_sha256.encode("ascii")


def materialize_rule207_templates(
    action_id: str,
    plan_sha256: str,
) -> tuple[bytes, int, str, bytes, int, str]:
    action_id_bytes = _validated_action_id_bytes(action_id)
    plan_sha256_bytes = _validated_plan_sha256_bytes(plan_sha256)
    caller = RULE207_CALLER_TEMPLATE.encode("ascii")
    outer = RULE207_OUTER_TEMPLATE.encode("ascii")
    counts = (
        (caller.count(ACTION_ID_TOKEN_BYTES), CALLER_ACTION_ID_TOKEN_COUNT),
        (caller.count(PLAN_SHA256_TOKEN_BYTES), CALLER_PLAN_SHA256_TOKEN_COUNT),
        (outer.count(ACTION_ID_TOKEN_BYTES), OUTER_ACTION_ID_TOKEN_COUNT),
        (outer.count(PLAN_SHA256_TOKEN_BYTES), OUTER_PLAN_SHA256_TOKEN_COUNT),
    )
    if any(actual != expected for actual, expected in counts):
        raise AssertionError("template token cardinality mismatch")

    caller = caller.replace(ACTION_ID_TOKEN_BYTES, action_id_bytes)
    outer = outer.replace(ACTION_ID_TOKEN_BYTES, action_id_bytes)
    caller = caller.replace(PLAN_SHA256_TOKEN_BYTES, plan_sha256_bytes)
    outer = outer.replace(PLAN_SHA256_TOKEN_BYTES, plan_sha256_bytes)

    if any(
        token in value
        for token in (ACTION_ID_TOKEN_BYTES, PLAN_SHA256_TOKEN_BYTES)
        for value in (caller, outer)
    ):
        raise AssertionError("materialization token remained")
    for value in (caller, outer):
        if (
            not value.endswith(b"\n")
            or b"\r" in value
            or b"\x00" in value
            or value.startswith(b"\xef\xbb\xbf")
        ):
            raise AssertionError("materialized bytes are not canonical ASCII/LF")
        value.decode("ascii")
    if outer.count(caller) != 1:
        raise AssertionError("materialized caller embedding mismatch")
    return caller, len(caller), sha256(caller), outer, len(outer), sha256(outer)


class Rule207StaticCandidateTests(unittest.TestCase):
    def test_three_files_and_frozen_transport_identity(self) -> None:
        transport, _ = read_ascii_lf(TRANSPORT)
        test_bytes, _ = read_ascii_lf(Path(__file__))
        self.assertGreater(len(test_bytes), 0)
        self.assertEqual(len(transport), EXPECTED_TRANSPORT_BYTE_COUNT)
        self.assertEqual(sha256(transport), EXPECTED_TRANSPORT_SHA256)
        self.assertTrue(ENTRY.exists())
        self.assertTrue(ENTRY.is_file())
        self.assertFalse(ENTRY.is_symlink())
        self.assertEqual(
            getattr(ENTRY.lstat(), "st_file_attributes", 0)
            & stat.FILE_ATTRIBUTE_REPARSE_POINT,
            0,
        )
        entry = ENTRY.read_bytes()
        self.assertEqual(entry, b"")
        self.assertEqual(sha256(entry), EXPECTED_ENTRY_SHA256)

    def test_transport_is_action_independent_and_plan_parameterized(self) -> None:
        _, source = read_ascii_lf(TRANSPORT)
        self.assertNotRegex(source, r"(?<![0-9a-f])[0-9a-f]{32}(?![0-9a-f])")
        self.assertNotIn(ACTION_ID_TOKEN, source)
        self.assertNotIn(PLAN_SHA256_TOKEN, source)
        for required in (
            'const ATTEMPT = "attempt-000001";',
            'const MODE = "EXACT_EXIT_CLOSE_CODE_OBSERVATION_PROBE";',
            "function deriveBinding(options)",
            "binding.exactPlanPath",
            "sha256(planBytes) !== options.planSha256",
            "runRule207SeventeenNameSuppliedEnvironmentProbe(options)",
        ):
            self.assertIn(required, source)
        self.assertNotIn("latest", source.lower())
        self.assertNotIn("discover", source.lower())

    def test_exact_seventeen_name_environment_and_omissions(self) -> None:
        _, source = read_ascii_lf(TRANSPORT)
        function = source[
            source.index("function buildExactEnvironment")
            : source.index("function createStdoutObserver")
        ]
        start = function.index("  const environment = {")
        end = function.index("\n  };", start)
        object_literal = function[start:end]
        names = re.findall(
            r"^    ([A-Za-z_][A-Za-z0-9_]*):",
            object_literal,
            flags=re.MULTILINE,
        )
        self.assertEqual(names, ENVIRONMENT_NAMES)
        for omitted in OMITTED_ENVIRONMENT_NAMES:
            self.assertNotIn(f"    {omitted}:", object_literal)
            self.assertIn(f'  "{omitted}",', source)
        for required in (
            "ownKeys.length !== 17",
            "!sameStringArray(ownKeys, ENVIRONMENT_NAMES)",
            "new Set(lowerNames).size !== 17",
            "lowerNames.some((name) => omittedLowerNames.includes(name))",
            "return Object.freeze(environment);",
            "env: environment",
        ):
            self.assertIn(required, source)
        for forbidden in (
            "process.env",
            'process["env"]',
            "process['env']",
            "globalThis.process",
            "import.meta.env",
            "Object.assign",
            "Object.fromEntries",
        ):
            self.assertNotIn(forbidden, source)
        self.assertNotIn("...", object_literal)

    def test_launch_capture_and_deadlines_are_exact(self) -> None:
        _, source = read_ascii_lf(TRANSPORT)
        self.assertEqual(source.count("child = spawn("), 1)
        for required in (
            '"C:\\\\Windows\\\\System32\\\\WindowsPowerShell\\\\v1.0\\\\powershell.exe"',
            "const argumentsVector = [...HOST_ARGUMENT_PREFIX, plan.entry_path];",
            "cwd: AUTHORIZED_ROOT",
            "env: environment",
            "shell: false",
            'stdio: ["ignore", "pipe", "pipe"]',
            "windowsHide: true",
            "const PRE_FLIGHT_DEADLINE_SECONDS = 30;",
            "const HOST_CANCELLATION_DEADLINE_SECONDS = 240;",
            "const HOST_TERMINATION_DEADLINE_SECONDS = 270;",
            "const OUTER_DEADLINE_SECONDS = 300;",
            "const STDOUT_OBSERVATION_LIMIT = 1;",
        ):
            self.assertIn(required, source)
        self.assertEqual(source.count('child.once("exit", (code, signal) => {'), 1)
        self.assertEqual(source.count('child.once("close", (code, signal) => {'), 1)

    def test_streams_and_exit_close_observations_are_content_free(self) -> None:
        _, source = read_ascii_lf(TRANSPORT)
        stdout = source[
            source.index("function observeStdoutChunk")
            : source.index("function createStderrObserver")
        ]
        stderr = source[
            source.index("function observeStderrChunk")
            : source.index("function captureNodeExitCode")
        ]
        for observer in (stdout, stderr):
            self.assertIn("chunk.fill(0)", observer)
            for forbidden in (
                "toString(",
                "sha256(",
                "createHash",
                "decode",
                "writeFile",
                "appendFile",
                "JSON.stringify",
            ):
                self.assertNotIn(forbidden, observer)
        capture = source[
            source.index("function captureNodeExitCode")
            : source.index("function storeExitCodeObservation")
        ]
        for required in (
            "Number.isSafeInteger(code)",
            "Object.is(code, -0)",
            'codeKind: "NULL"',
            'codeKind: "INVALID"',
            'codeKind: "INTEGER"',
            "codeInteger: code",
        ):
            self.assertIn(required, capture)
        for forbidden in ("Number(code)", "parseInt(", ">>>", "codeHex", "codeUnsigned"):
            self.assertNotIn(forbidden, capture)

    def test_exhaustive_differential_classifier_rejects_old_success_gate(self) -> None:
        _, source = read_ascii_lf(TRANSPORT)
        classifier = source[
            source.index("function classifyObservation")
            : source.index("function buildTerminal")
        ]
        for forbidden in (
            'stdoutStatus !== "EMPTY"',
            'stderrPresence !== "ABSENT"',
            'exitDisposition !== "CODE_0"',
            '"STDOUT_PRESENCE_OR_STRUCTURE_REFUSED"',
            '"STDERR_PRESENCE_OR_STRUCTURE_REFUSED"',
            '"CONTROLLED_EXIT_REFUSED"',
        ):
            self.assertNotIn(forbidden, classifier)
        order = [
            "state.outerDeadlineExpired || state.cancelRequested || state.terminationRequested",
            "!state.spawnObserved || state.spawnErrorObserved",
            "!state.exitObserved || !state.closeObserved",
            "state.exitSignalObserved || state.closeSignalObserved",
            'state.exitCodeKind !== "INTEGER"',
            'stdoutStatus === "UNPROVED"',
            'stderrPresence === "UNPROVED"',
            "!tempRootEmpty",
            "!postRunIdentityAccepted",
        ]
        positions = [classifier.index(value) for value in order]
        self.assertEqual(positions, sorted(positions))
        for required in (
            "state.exitCodeInteger === 4294901760",
            "state.closeCodeInteger === 4294901760",
            'exitCloseCodeRelation === "EXACT_MATCH"',
            'stdoutStatus === "EMPTY"',
            "state.stdout.observedSaturated === 0",
            'stderrPresence === "PRESENT"',
            '"NO_DIFFERENTIAL_OBSERVED"',
            '"DIFFERENTIAL_OBSERVED"',
            '"INDETERMINATE"',
        ):
            self.assertIn(required, classifier)

    def test_terminal_receipt_result_nonclaims_are_complete(self) -> None:
        _, source = read_ascii_lf(TRANSPORT)
        for required in (
            "comparison_baseline_rule: COMPARISON_BASELINE_RULE",
            "comparison_result_class: observation.comparisonResultClass",
            "clean_environment_proof: false",
            'effective_environment: "UNPROVED"',
            "hermeticity: false",
            'production_correction: "NOT_ESTABLISHED"',
            "rule207_execution_authority_consumed: true",
            "stdout_observed_saturated: state.stdout.observedSaturated",
            "transport_supplied_name_count: 17",
            'causalInference: "PROHIBITED"',
            'entryExecution: "NOT_INDEPENDENTLY_PROVED"',
            'entryFileOpen: "NOT_INDEPENDENTLY_PROVED"',
            'entryInterpretation: "NOT_INDEPENDENTLY_PROVED"',
            'inferenceScope: "NONCAUSAL_PROCESS_OBSERVATION_ONLY"',
            "osExitStatusAuthenticated: false",
            'scriptBodyReachability: "UNPROVED"',
            'staticPayloadClass: "STATICALLY_BOUND_ZERO_BYTE_REGULAR_FILE"',
            'successClaim: "NONE"',
        ):
            self.assertIn(required, source)
        self.assertIn(COMPARISON_BASELINE_TERMINAL_SHA256, source)

    def test_terminal_publication_and_once_order_are_closed(self) -> None:
        _, source = read_ascii_lf(TRANSPORT)
        for required in (
            "await proveActionNamespaceAbsent(binding);",
            "await link(binding.terminalPendingPath, binding.terminalPath)",
            "pendingMetadata.nlink !== 2",
            "finalMetadata.nlink !== 2",
            "await unlink(binding.terminalPendingPath)",
            "finalAfterUnlink.nlink !== 1",
        ):
            self.assertIn(required, source)
        runner = source[source.index("export async function runRule207") :]
        order = [
            "consumeOnceGuard();",
            "assertPlatformAndImportContract();",
            "assertOptions(options);",
            "binding = deriveBinding(options);",
            "const plan = await preflight",
            "await createActionNamespace(binding);",
            "const processState = await runHost",
            "await reverifyBoundIdentities",
            "const terminalIdentity = await publishTerminal",
        ]
        positions = [runner.index(value) for value in order]
        self.assertEqual(positions, sorted(positions))

    def test_templates_are_exact_non_dispatchable_constants(self) -> None:
        source = Path(__file__).read_text(encoding="ascii")
        self.assertIn("RULE207_CALLER_TEMPLATE = r'''", source)
        self.assertIn("RULE207_OUTER_TEMPLATE = r'''", source)
        self.assertTrue(RULE207_CALLER_TEMPLATE.endswith("\n"))
        self.assertTrue(RULE207_OUTER_TEMPLATE.endswith("\n"))
        self.assertNotIn(chr(96), RULE207_CALLER_TEMPLATE)
        self.assertNotIn("$" + "{", RULE207_CALLER_TEMPLATE)
        self.assertEqual(RULE207_CALLER_TEMPLATE.count(ACTION_ID_TOKEN), 1)
        self.assertEqual(RULE207_CALLER_TEMPLATE.count(PLAN_SHA256_TOKEN), 1)
        self.assertEqual(RULE207_OUTER_TEMPLATE.count(ACTION_ID_TOKEN), 2)
        self.assertEqual(RULE207_OUTER_TEMPLATE.count(PLAN_SHA256_TOKEN), 1)
        prefix = "const callerSource = String.raw" + chr(96)
        suffix = chr(96) + ";\n\nconst RECEIPT_KEYS"
        start = RULE207_OUTER_TEMPLATE.index(prefix) + len(prefix)
        end = RULE207_OUTER_TEMPLATE.index(suffix, start)
        self.assertEqual(RULE207_OUTER_TEMPLATE[start:end], RULE207_CALLER_TEMPLATE)

    def test_frozen_template_identities(self) -> None:
        caller = RULE207_CALLER_TEMPLATE.encode("ascii")
        outer = RULE207_OUTER_TEMPLATE.encode("ascii")
        self.assertEqual(len(caller), RULE207_CALLER_TEMPLATE_BYTE_COUNT)
        self.assertEqual(sha256(caller), RULE207_CALLER_TEMPLATE_SHA256)
        self.assertEqual(len(outer), RULE207_OUTER_TEMPLATE_BYTE_COUNT)
        self.assertEqual(sha256(outer), RULE207_OUTER_TEMPLATE_SHA256)

    def test_materializer_is_pure_exact_and_two_input(self) -> None:
        action_id = "a" * 32
        plan_sha256 = "B" * 64
        caller, caller_count, caller_hash, outer, outer_count, outer_hash = (
            materialize_rule207_templates(action_id, plan_sha256)
        )
        self.assertEqual((caller_count, caller_hash), (len(caller), sha256(caller)))
        self.assertEqual((outer_count, outer_hash), (len(outer), sha256(outer)))
        self.assertRegex(caller_hash, r"^[0-9A-F]{64}$")
        self.assertRegex(outer_hash, r"^[0-9A-F]{64}$")
        self.assertEqual(outer.count(caller), 1)
        for token in (ACTION_ID_TOKEN_BYTES, PLAN_SHA256_TOKEN_BYTES):
            self.assertNotIn(token, caller)
            self.assertNotIn(token, outer)
        self.assertEqual(caller.count(action_id.encode("ascii")), 1)
        self.assertEqual(outer.count(action_id.encode("ascii")), 2)
        self.assertEqual(caller.count(plan_sha256.encode("ascii")), 1)
        self.assertEqual(outer.count(plan_sha256.encode("ascii")), 1)
        self.assertEqual(
            caller.replace(action_id.encode(), ACTION_ID_TOKEN_BYTES).replace(
                plan_sha256.encode(), PLAN_SHA256_TOKEN_BYTES
            ),
            RULE207_CALLER_TEMPLATE.encode(),
        )
        self.assertEqual(
            outer.replace(action_id.encode(), ACTION_ID_TOKEN_BYTES).replace(
                plan_sha256.encode(), PLAN_SHA256_TOKEN_BYTES
            ),
            RULE207_OUTER_TEMPLATE.encode(),
        )

    def test_materializer_rejects_invalid_inputs(self) -> None:
        invalid = (
            ("a" * 31, "B" * 64),
            ("A" * 32, "B" * 64),
            ("g" * 32, "B" * 64),
            ("a" * 32, "B" * 63),
            ("a" * 32, "b" * 64),
            ("a" * 32, "G" * 64),
        )
        for action_id, plan_sha256 in invalid:
            with self.assertRaises(ValueError):
                materialize_rule207_templates(action_id, plan_sha256)

    def test_materializer_source_has_no_io_or_dispatch(self) -> None:
        source = Path(__file__).read_text(encoding="ascii")
        start = source.index("def materialize_rule207_templates(")
        end = source.index("\n\nclass Rule207StaticCandidateTests", start)
        materializer = source[start:end]
        checks = [
            materializer.index(
                "action_id_bytes = _validated_action_id_bytes(action_id)"
            ),
            materializer.index(
                "plan_sha256_bytes = _validated_plan_sha256_bytes(plan_sha256)"
            ),
            materializer.index(
                "caller = caller.replace(ACTION_ID_TOKEN_BYTES, action_id_bytes)"
            ),
            materializer.index(
                "outer = outer.replace(ACTION_ID_TOKEN_BYTES, action_id_bytes)"
            ),
            materializer.index(
                "caller = caller.replace(PLAN_SHA256_TOKEN_BYTES, plan_sha256_bytes)"
            ),
            materializer.index(
                "outer = outer.replace(PLAN_SHA256_TOKEN_BYTES, plan_sha256_bytes)"
            ),
        ]
        self.assertEqual(checks, sorted(checks))
        for forbidden in (
            "open(",
            "write",
            "import ",
            "subprocess",
            "socket",
            "eval(",
            "exec(",
            "compile(",
            "__import__",
            "nodeRepl",
            "tools.",
            "spawn",
            "await ",
        ):
            self.assertNotIn(forbidden, materializer)

    def test_caller_outer_schemas_nonclaims_and_fallbacks_are_exact(self) -> None:
        for source in (RULE207_CALLER_TEMPLATE, RULE207_OUTER_TEMPLATE):
            self.assertIn(
                "mrie.rule207.seventeen_name_supplied_environment_probe."
                "preflight_receipt.v1",
                source,
            )
            self.assertIn(
                "mrie.rule207.seventeen_name_supplied_environment_probe.result.v1",
                source,
            )
            for required in (
                'value.causalInference !== "PROHIBITED"',
                "value.cleanEnvironmentProof !== false",
                "value.comparisonBaselineRule !== COMPARISON_BASELINE_RULE",
                "value.comparisonBaselineTerminalSha256 !== "
                "COMPARISON_BASELINE_TERMINAL_SHA256",
                'value.entryExecution !== "NOT_INDEPENDENTLY_PROVED"',
                'value.entryFileOpen !== "NOT_INDEPENDENTLY_PROVED"',
                'value.entryInterpretation !== "NOT_INDEPENDENTLY_PROVED"',
                "value.hermeticity !== false",
                'value.inferenceScope !== "NONCAUSAL_PROCESS_OBSERVATION_ONLY"',
                "value.osExitStatusAuthenticated !== false",
                'value.scriptBodyReachability !== "UNPROVED"',
                'value.staticPayloadClass !== '
                '"STATICALLY_BOUND_ZERO_BYTE_REGULAR_FILE"',
                'value.successClaim !== "NONE"',
                '"NO_DIFFERENTIAL_OBSERVED"',
                '"DIFFERENTIAL_OBSERVED"',
                '"INDETERMINATE"',
            ):
                self.assertIn(required, source)
            self.assertNotIn("mrie.rule202.", source)
            self.assertNotIn("rule202ExecutionAuthorityConsumed", source)
            self.assertNotIn("console.", source)
            self.assertNotIn("error.message", source)
            self.assertNotIn("error.stack", source)
        self.assertIn('causalInference: "PROHIBITED"', RULE207_CALLER_TEMPLATE)
        self.assertIn("assurance: ASSURANCE", RULE207_CALLER_TEMPLATE)
        self.assertIn("attempt: ATTEMPT", RULE207_CALLER_TEMPLATE)
        self.assertIn(
            'comparisonResultClass: "INDETERMINATE"',
            RULE207_CALLER_TEMPLATE,
        )
        self.assertIn(
            'entryExecution: "NOT_INDEPENDENTLY_PROVED"',
            RULE207_CALLER_TEMPLATE,
        )
        self.assertIn('successClaim: "NONE"', RULE207_CALLER_TEMPLATE)

    def test_caller_runtime_envelope_is_single_use(self) -> None:
        source = RULE207_CALLER_TEMPLATE
        self.assertIn(f'const ACTION_ID = "{ACTION_ID_TOKEN}";', source)
        self.assertIn(f'const PLAN_SHA256 = "{PLAN_SHA256_TOKEN}";', source)
        self.assertEqual(source.count("await import(TRANSPORT_URL)"), 1)
        self.assertEqual(
            source.count("await runnerDescriptor.value(options)"),
            1,
        )
        self.assertEqual(source.count("nodeRepl.write("), 1)
        self.assertIn(
            '["runRule207SeventeenNameSuppliedEnvironmentProbe"]',
            source,
        )
        self.assertIn("const options = Object.freeze({", source)
        self.assertIn("function validateNodeEventCode(", source)
        self.assertIn("function validateExitCloseObservation(", source)
        self.assertEqual(source.count("catch {}"), 1)

    def test_outer_runtime_envelope_is_single_reset_and_call(self) -> None:
        source = RULE207_OUTER_TEMPLATE
        self.assertTrue(
            source.startswith(
                '// @exec: {"yield_time_ms": 60000, "max_output_tokens": 3000}\n'
            )
        )
        self.assertEqual(source.count("await tools.mcp__node_repl__js_reset("), 1)
        self.assertEqual(source.count("await tools.mcp__node_repl__js("), 1)
        self.assertEqual(source.count("text(outerText);"), 1)
        self.assertIn("code: callerSource", source)
        self.assertIn("timeout_ms: 360000", source)
        self.assertIn(
            'title: "MRIE Rule 207 seventeen-name supplied-environment probe"',
            source,
        )
        self.assertIn("validateReceiptOuter(envelope.receipt);", source)
        self.assertIn("validateResultOuter(envelope.result);", source)
        self.assertIn("envelope.assurance !== ASSURANCE", source)
        self.assertIn('envelope.attempt !== "attempt-000001"', source)
        self.assertIn(
            '\\"assurance\\":\\"REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION\\"',
            source,
        )
        self.assertIn('\\"attempt\\":\\"attempt-000001\\"', source)
        self.assertIn('comparisonResultClass !== "INDETERMINATE"', source)
        self.assertIn("outerText = validateCallerText(resultBlock.text);", source)
        self.assertEqual(source.count("catch {}"), 2)

    def test_receipt_tuple_matrix_does_not_admit_invalid_cross_products(self) -> None:
        valid = (
            "ACTION_BINDING_DERIVED|NOT_CONTACTED|MONOTONIC_CLOCK_REFUSED",
            "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_READ_REFUSED",
            "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|PLAN_PATH_REFUSED",
            "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|"
            "MONOTONIC_CLOCK_REFUSED",
            "PREFLIGHT_DEADLINE_ACCEPTED|NOT_CONTACTED|"
            "TRANSPORT_PREFLIGHT_REFUSED",
            "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|"
            "ACTION_ID_ROOT_NOT_ABSENT",
        )
        invalid = (
            "ACTION_BINDING_DERIVED|ABSENCE_PROVED|PLAN_READ_REFUSED",
            "ACTION_BINDING_DERIVED|NOT_CONTACTED|PLAN_READ_REFUSED",
            "PLAN_ACCEPTED|NOT_CONTACTED|PLAN_READ_REFUSED",
            "IMPLEMENTATION_IDENTITIES_ACCEPTED|NOT_CONTACTED|"
            "ENTRY_IDENTITY_REFUSED",
        )
        for source in (RULE207_CALLER_TEMPLATE, RULE207_OUTER_TEMPLATE):
            for value in valid:
                self.assertIn(value, source)
            for value in invalid:
                self.assertNotIn(value, source)


if __name__ == "__main__":
    unittest.main()
