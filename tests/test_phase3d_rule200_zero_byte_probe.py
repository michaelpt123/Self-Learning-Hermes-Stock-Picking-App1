from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(r"C:\Projects\Market Rotation Intelligence Engine")
ACTION_ID = "f5ef6fff73024bfc9c66c4ac41a706e1"
ATTEMPT = "attempt-000001"
MODE = "ZERO_BYTE_FINAL_TRIVIA_REMOVAL_CLEAN_COMPLETION_PROBE"
PLAN_SHA256 = "1B66CAE9F385BA3C3C2457B3380A1C991720D9BCE8C257668E05D331524C49B6"
ENTRY = ROOT / "scripts" / "phase3d_rule200_zero_byte_probe_entry.ps1"
TRANSPORT = ROOT / "scripts" / "phase3d_rule200_zero_byte_probe_transport.mjs"
PLAN = (
    ROOT
    / "reports"
    / "phase3d-rule200-zero-byte-probe"
    / "plans"
    / "zero-byte-final-trivia-removal-frontier"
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
    "highestCompletedStage",
    "kind",
    "mode",
    "namespaceState",
    "refusalCode",
    "rule2Credit",
    "schema",
    "stageAStatus",
]
RESULT_KEYS = [
    "actionId",
    "assurance",
    "attempt",
    "disposition",
    "entryExecution",
    "entryFileOpen",
    "entryInterpretation",
    "highestCompletedStage",
    "inferenceScope",
    "kind",
    "mode",
    "namespaceState",
    "refusalCode",
    "rule2Credit",
    "schema",
    "scriptBodyReachability",
    "stageAStatus",
    "staticPayloadClass",
    "stderrPresence",
    "stdoutStatus",
    "terminalByteCount",
    "terminalSha256",
]

RULE200_CALLER_SOURCE = r'''"use strict";
const AUTHORIZED_ROOT = "C:\\Projects\\Market Rotation Intelligence Engine";
const ACTION_ID = "f5ef6fff73024bfc9c66c4ac41a706e1";
const ATTEMPT = "attempt-000001";
const MODE = "ZERO_BYTE_FINAL_TRIVIA_REMOVAL_CLEAN_COMPLETION_PROBE";
const PLAN_SHA256 = "1B66CAE9F385BA3C3C2457B3380A1C991720D9BCE8C257668E05D331524C49B6";
const ASSURANCE = "REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION";
const TRANSPORT_URL = "file:///C:/Projects/Market%20Rotation%20Intelligence%20Engine/scripts/phase3d_rule200_zero_byte_probe_transport.mjs";
const ONCE_GUARD = Symbol.for("mrie.rule200.zero_byte_probe.once");
const RECEIPT_KEYS = Object.freeze(["actionId","assurance","attempt","disposition","highestCompletedStage","kind","mode","namespaceState","refusalCode","rule2Credit","schema","stageAStatus"]);
const RESULT_KEYS = Object.freeze(["actionId","assurance","attempt","disposition","entryExecution","entryFileOpen","entryInterpretation","highestCompletedStage","inferenceScope","kind","mode","namespaceState","refusalCode","rule2Credit","schema","scriptBodyReachability","stageAStatus","staticPayloadClass","stderrPresence","stdoutStatus","terminalByteCount","terminalSha256"]);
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
  "HOST_ZERO_CLEAN_COMPLETION_WITH_ZERO_BYTE_BOUND_ARGUMENT|EMPTY|ABSENT|NONE",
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
  throw new Error("RULE200_CALLER_REFUSED");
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
    value.rule2Credit !== "NONE" ||
    value.stageAStatus !== "NOT_EXECUTED"
  ) fail();
}
function validateReceipt(value) {
  const admitted = admitFrozen(value, RECEIPT_KEYS);
  validateCommon(admitted);
  const tuple = admitted.highestCompletedStage + "|" + admitted.namespaceState + "|" + admitted.refusalCode;
  if (
    admitted.kind !== "ZERO_BYTE_PROBE_PREFLIGHT_RECEIPT" ||
    admitted.schema !== "mrie.rule200.zero_byte_probe.preflight_receipt.v1" ||
    admitted.disposition !== "PREFLIGHT_REFUSAL" ||
    !RECEIPT_TUPLES.includes(tuple)
  ) fail();
  return admitted;
}
function validateResult(value) {
  const admitted = admitFrozen(value, RESULT_KEYS);
  validateCommon(admitted);
  const tuple = admitted.disposition + "|" + admitted.stdoutStatus + "|" + admitted.stderrPresence + "|" + admitted.refusalCode;
  if (
    admitted.entryExecution !== "NOT_INDEPENDENTLY_PROVED" ||
    admitted.entryFileOpen !== "NOT_INDEPENDENTLY_PROVED" ||
    admitted.entryInterpretation !== "NOT_INDEPENDENTLY_PROVED" ||
    admitted.inferenceScope !== "NONCAUSAL_PROCESS_OBSERVATION_ONLY" ||
    admitted.scriptBodyReachability !== "UNPROVED" ||
    admitted.staticPayloadClass !== "STATICALLY_BOUND_ZERO_BYTE_REGULAR_FILE" ||
    admitted.kind !== "ZERO_BYTE_PROBE_RESULT" ||
    admitted.schema !== "mrie.rule200.zero_byte_probe.result.v1" ||
    admitted.highestCompletedStage !== "TERMINAL_READBACK_ACCEPTED" ||
    admitted.namespaceState !== "TERMINAL_READBACK_ACCEPTED" ||
    !RESULT_TUPLES.includes(tuple) ||
    !Number.isSafeInteger(admitted.terminalByteCount) ||
    admitted.terminalByteCount <= 0 ||
    admitted.terminalByteCount > 16384 ||
    typeof admitted.terminalSha256 !== "string" ||
    !/^[0-9A-F]{64}$/.test(admitted.terminalSha256)
  ) fail();
  if (
    admitted.disposition === "HOST_ZERO_CLEAN_COMPLETION_WITH_ZERO_BYTE_BOUND_ARGUMENT" &&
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
  kind: "ZERO_BYTE_PROBE_CALLER_REFUSAL",
  refusalCode: "CALLER_EXECUTION_REFUSED",
  schema: "mrie.rule200.node_repl_caller_result.v1"
});
try {
  assertGuardAbsent();
  const moduleNamespace = await import(TRANSPORT_URL);
  assertGuardAbsent();
  const exportNames = Object.getOwnPropertyNames(moduleNamespace);
  if (!same(exportNames, ["runRule200ZeroByteProbe"])) fail();
  const exportDescriptors = Object.getOwnPropertyDescriptors(moduleNamespace);
  const runnerDescriptor = exportDescriptors.runRule200ZeroByteProbe;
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
      kind: "ZERO_BYTE_PROBE_CALLER_RECEIPT",
      receipt,
      schema: "mrie.rule200.node_repl_caller_result.v1"
    });
  } else if (same([...rawKeys].sort(), [...RESULT_KEYS].sort())) {
    const result = validateResult(raw);
    callerEnvelope = Object.freeze({
      kind: "ZERO_BYTE_PROBE_CALLER_RESULT",
      result,
      schema: "mrie.rule200.node_repl_caller_result.v1"
    });
  } else {
    fail();
  }
} catch {}
nodeRepl.write(JSON.stringify(callerEnvelope));
'''

RULE200_OUTER_SOURCE = r'''// @exec: {"yield_time_ms": 60000, "max_output_tokens": 3000}
const callerSource = String.raw`"use strict";
const AUTHORIZED_ROOT = "C:\\Projects\\Market Rotation Intelligence Engine";
const ACTION_ID = "f5ef6fff73024bfc9c66c4ac41a706e1";
const ATTEMPT = "attempt-000001";
const MODE = "ZERO_BYTE_FINAL_TRIVIA_REMOVAL_CLEAN_COMPLETION_PROBE";
const PLAN_SHA256 = "1B66CAE9F385BA3C3C2457B3380A1C991720D9BCE8C257668E05D331524C49B6";
const ASSURANCE = "REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION";
const TRANSPORT_URL = "file:///C:/Projects/Market%20Rotation%20Intelligence%20Engine/scripts/phase3d_rule200_zero_byte_probe_transport.mjs";
const ONCE_GUARD = Symbol.for("mrie.rule200.zero_byte_probe.once");
const RECEIPT_KEYS = Object.freeze(["actionId","assurance","attempt","disposition","highestCompletedStage","kind","mode","namespaceState","refusalCode","rule2Credit","schema","stageAStatus"]);
const RESULT_KEYS = Object.freeze(["actionId","assurance","attempt","disposition","entryExecution","entryFileOpen","entryInterpretation","highestCompletedStage","inferenceScope","kind","mode","namespaceState","refusalCode","rule2Credit","schema","scriptBodyReachability","stageAStatus","staticPayloadClass","stderrPresence","stdoutStatus","terminalByteCount","terminalSha256"]);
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
  "HOST_ZERO_CLEAN_COMPLETION_WITH_ZERO_BYTE_BOUND_ARGUMENT|EMPTY|ABSENT|NONE",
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
  throw new Error("RULE200_CALLER_REFUSED");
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
    value.rule2Credit !== "NONE" ||
    value.stageAStatus !== "NOT_EXECUTED"
  ) fail();
}
function validateReceipt(value) {
  const admitted = admitFrozen(value, RECEIPT_KEYS);
  validateCommon(admitted);
  const tuple = admitted.highestCompletedStage + "|" + admitted.namespaceState + "|" + admitted.refusalCode;
  if (
    admitted.kind !== "ZERO_BYTE_PROBE_PREFLIGHT_RECEIPT" ||
    admitted.schema !== "mrie.rule200.zero_byte_probe.preflight_receipt.v1" ||
    admitted.disposition !== "PREFLIGHT_REFUSAL" ||
    !RECEIPT_TUPLES.includes(tuple)
  ) fail();
  return admitted;
}
function validateResult(value) {
  const admitted = admitFrozen(value, RESULT_KEYS);
  validateCommon(admitted);
  const tuple = admitted.disposition + "|" + admitted.stdoutStatus + "|" + admitted.stderrPresence + "|" + admitted.refusalCode;
  if (
    admitted.entryExecution !== "NOT_INDEPENDENTLY_PROVED" ||
    admitted.entryFileOpen !== "NOT_INDEPENDENTLY_PROVED" ||
    admitted.entryInterpretation !== "NOT_INDEPENDENTLY_PROVED" ||
    admitted.inferenceScope !== "NONCAUSAL_PROCESS_OBSERVATION_ONLY" ||
    admitted.scriptBodyReachability !== "UNPROVED" ||
    admitted.staticPayloadClass !== "STATICALLY_BOUND_ZERO_BYTE_REGULAR_FILE" ||
    admitted.kind !== "ZERO_BYTE_PROBE_RESULT" ||
    admitted.schema !== "mrie.rule200.zero_byte_probe.result.v1" ||
    admitted.highestCompletedStage !== "TERMINAL_READBACK_ACCEPTED" ||
    admitted.namespaceState !== "TERMINAL_READBACK_ACCEPTED" ||
    !RESULT_TUPLES.includes(tuple) ||
    !Number.isSafeInteger(admitted.terminalByteCount) ||
    admitted.terminalByteCount <= 0 ||
    admitted.terminalByteCount > 16384 ||
    typeof admitted.terminalSha256 !== "string" ||
    !/^[0-9A-F]{64}$/.test(admitted.terminalSha256)
  ) fail();
  if (
    admitted.disposition === "HOST_ZERO_CLEAN_COMPLETION_WITH_ZERO_BYTE_BOUND_ARGUMENT" &&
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
  kind: "ZERO_BYTE_PROBE_CALLER_REFUSAL",
  refusalCode: "CALLER_EXECUTION_REFUSED",
  schema: "mrie.rule200.node_repl_caller_result.v1"
});
try {
  assertGuardAbsent();
  const moduleNamespace = await import(TRANSPORT_URL);
  assertGuardAbsent();
  const exportNames = Object.getOwnPropertyNames(moduleNamespace);
  if (!same(exportNames, ["runRule200ZeroByteProbe"])) fail();
  const exportDescriptors = Object.getOwnPropertyDescriptors(moduleNamespace);
  const runnerDescriptor = exportDescriptors.runRule200ZeroByteProbe;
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
      kind: "ZERO_BYTE_PROBE_CALLER_RECEIPT",
      receipt,
      schema: "mrie.rule200.node_repl_caller_result.v1"
    });
  } else if (same([...rawKeys].sort(), [...RESULT_KEYS].sort())) {
    const result = validateResult(raw);
    callerEnvelope = Object.freeze({
      kind: "ZERO_BYTE_PROBE_CALLER_RESULT",
      result,
      schema: "mrie.rule200.node_repl_caller_result.v1"
    });
  } else {
    fail();
  }
} catch {}
nodeRepl.write(JSON.stringify(callerEnvelope));
`;
const RECEIPT_KEYS = Object.freeze(["actionId","assurance","attempt","disposition","highestCompletedStage","kind","mode","namespaceState","refusalCode","rule2Credit","schema","stageAStatus"]);
const RESULT_KEYS = Object.freeze(["actionId","assurance","attempt","disposition","entryExecution","entryFileOpen","entryInterpretation","highestCompletedStage","inferenceScope","kind","mode","namespaceState","refusalCode","rule2Credit","schema","scriptBodyReachability","stageAStatus","staticPayloadClass","stderrPresence","stdoutStatus","terminalByteCount","terminalSha256"]);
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
  "HOST_ZERO_CLEAN_COMPLETION_WITH_ZERO_BYTE_BOUND_ARGUMENT|EMPTY|ABSENT|NONE",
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
const OUTER_FALLBACK = "{\"kind\":\"ZERO_BYTE_PROBE_OUTER_REFUSAL\",\"refusalCode\":\"OUTER_ENVELOPE_REFUSED\",\"schema\":\"mrie.rule200.outer_call_result.v1\"}";
function failOuter() {
  throw new Error("RULE200_OUTER_REFUSED");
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
    value.actionId !== "f5ef6fff73024bfc9c66c4ac41a706e1" ||
    value.assurance !== ASSURANCE ||
    value.attempt !== "attempt-000001" ||
    value.mode !== "ZERO_BYTE_FINAL_TRIVIA_REMOVAL_CLEAN_COMPLETION_PROBE" ||
    value.rule2Credit !== "NONE" ||
    value.stageAStatus !== "NOT_EXECUTED"
  ) failOuter();
}
function validateReceiptOuter(value) {
  const admitted = admitDataObject(value, RECEIPT_KEYS);
  validateCommonOuter(admitted);
  const tuple = admitted.highestCompletedStage + "|" + admitted.namespaceState + "|" + admitted.refusalCode;
  if (
    admitted.kind !== "ZERO_BYTE_PROBE_PREFLIGHT_RECEIPT" ||
    admitted.schema !== "mrie.rule200.zero_byte_probe.preflight_receipt.v1" ||
    admitted.disposition !== "PREFLIGHT_REFUSAL" ||
    !RECEIPT_TUPLES.includes(tuple)
  ) failOuter();
}
function validateResultOuter(value) {
  const admitted = admitDataObject(value, RESULT_KEYS);
  validateCommonOuter(admitted);
  const tuple = admitted.disposition + "|" + admitted.stdoutStatus + "|" + admitted.stderrPresence + "|" + admitted.refusalCode;
  if (
    admitted.entryExecution !== "NOT_INDEPENDENTLY_PROVED" ||
    admitted.entryFileOpen !== "NOT_INDEPENDENTLY_PROVED" ||
    admitted.entryInterpretation !== "NOT_INDEPENDENTLY_PROVED" ||
    admitted.inferenceScope !== "NONCAUSAL_PROCESS_OBSERVATION_ONLY" ||
    admitted.scriptBodyReachability !== "UNPROVED" ||
    admitted.staticPayloadClass !== "STATICALLY_BOUND_ZERO_BYTE_REGULAR_FILE" ||
    admitted.kind !== "ZERO_BYTE_PROBE_RESULT" ||
    admitted.schema !== "mrie.rule200.zero_byte_probe.result.v1" ||
    admitted.highestCompletedStage !== "TERMINAL_READBACK_ACCEPTED" ||
    admitted.namespaceState !== "TERMINAL_READBACK_ACCEPTED" ||
    !RESULT_TUPLES.includes(tuple) ||
    !Number.isSafeInteger(admitted.terminalByteCount) ||
    admitted.terminalByteCount <= 0 ||
    admitted.terminalByteCount > 16384 ||
    typeof admitted.terminalSha256 !== "string" ||
    !/^[0-9A-F]{64}$/.test(admitted.terminalSha256)
  ) failOuter();
  if (
    admitted.disposition === "HOST_ZERO_CLEAN_COMPLETION_WITH_ZERO_BYTE_BOUND_ARGUMENT" &&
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
      envelope.kind !== "ZERO_BYTE_PROBE_CALLER_RECEIPT" ||
      envelope.schema !== "mrie.rule200.node_repl_caller_result.v1"
    ) failOuter();
    validateReceiptOuter(envelope.receipt);
  } else if (sameOuter([...keys].sort(), ["kind","result","schema"])) {
    const envelope = admitDataObject(parsed, ["kind","result","schema"]);
    if (
      envelope.kind !== "ZERO_BYTE_PROBE_CALLER_RESULT" ||
      envelope.schema !== "mrie.rule200.node_repl_caller_result.v1"
    ) failOuter();
    validateResultOuter(envelope.result);
  } else if (sameOuter([...keys].sort(), ["kind","refusalCode","schema"])) {
    const envelope = admitDataObject(parsed, ["kind","refusalCode","schema"]);
    if (
      envelope.kind !== "ZERO_BYTE_PROBE_CALLER_REFUSAL" ||
      envelope.refusalCode !== "CALLER_EXECUTION_REFUSED" ||
      envelope.schema !== "mrie.rule200.node_repl_caller_result.v1"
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
    title: "MRIE Rule 200 zero-byte probe"
  });
  const callResult = admitDataObject(rawResult, ["content","isError"]);
  if (callResult.isError !== false) failOuter();
  const resultBlock = admitOneTextBlock(callResult.content);
  if (resultBlock.type !== "text") failOuter();
  outerText = validateCallerText(resultBlock.text);
} catch {}
text(outerText);
'''

RULE200_CALLER_BYTE_COUNT = 12792
RULE200_CALLER_SHA256 = "BAC687A0ED6A3696E5552D23F927154004045D4CDD33B6C9D1572638A1CFF43D"
RULE200_OUTER_BYTE_COUNT = 25900
RULE200_OUTER_SHA256 = "87FF92EADDEA823EBDA71945FE0BFECE05AC7F61C74256BFE58893C19DB4AB80"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def read_ascii_lf(path: Path) -> tuple[bytes, str]:
    data = path.read_bytes()
    if not data or not data.endswith(b"\n"):
        raise AssertionError(f"{path.name}: terminal LF required")
    if b"\x00" in data or b"\r" in data or data.startswith(b"\xef\xbb\xbf"):
        raise AssertionError(f"{path.name}: noncanonical bytes")
    return data, data.decode("ascii")


class Rule200StaticCandidateTests(unittest.TestCase):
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

    def test_success_predicate_is_exact_and_noncausal(self) -> None:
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
        self.assertIn('"HOST_ZERO_CLEAN_COMPLETION_WITH_ZERO_BYTE_BOUND_ARGUMENT"', classifier)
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
        runner = source[source.index("export async function runRule200") :]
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
        self.assertIn("RULE200_CALLER_SOURCE = r'''", test_source)
        self.assertIn("RULE200_OUTER_SOURCE = r'''", test_source)
        self.assertNotIn("def caller_source", test_source)
        self.assertNotIn("def outer_call_source", test_source)
        self.assertTrue(RULE200_CALLER_SOURCE.endswith("\n"))
        self.assertTrue(RULE200_OUTER_SOURCE.endswith("\n"))
        self.assertTrue(
            RULE200_OUTER_SOURCE.startswith(
                '// @exec: {"yield_time_ms": 60000, "max_output_tokens": 3000}\n'
            )
        )
        RULE200_CALLER_SOURCE.encode("ascii")
        RULE200_OUTER_SOURCE.encode("ascii")
        prefix = "const callerSource = String.raw`"
        suffix = "`;\nconst RECEIPT_KEYS"
        self.assertEqual(RULE200_OUTER_SOURCE.count(prefix), 1)
        start = RULE200_OUTER_SOURCE.index(prefix) + len(prefix)
        end = RULE200_OUTER_SOURCE.index(suffix, start)
        self.assertEqual(RULE200_OUTER_SOURCE[start:end], RULE200_CALLER_SOURCE)

    def test_frozen_source_identities(self) -> None:
        caller = RULE200_CALLER_SOURCE.encode("ascii")
        outer = RULE200_OUTER_SOURCE.encode("ascii")
        self.assertEqual(len(caller), RULE200_CALLER_BYTE_COUNT)
        self.assertEqual(sha256(caller), RULE200_CALLER_SHA256)
        self.assertEqual(len(outer), RULE200_OUTER_BYTE_COUNT)
        self.assertEqual(sha256(outer), RULE200_OUTER_SHA256)

    def test_caller_exact_runtime_envelope(self) -> None:
        source = RULE200_CALLER_SOURCE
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
            'if (!same(exportNames, ["runRule200ZeroByteProbe"])) fail();',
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
        valid_result = "HOST_ZERO_CLEAN_COMPLETION_WITH_ZERO_BYTE_BOUND_ARGUMENT|EMPTY|ABSENT|NONE"
        invalid_results = (
            "HOST_ZERO_CLEAN_COMPLETION_WITH_ZERO_BYTE_BOUND_ARGUMENT|PRESENT|ABSENT|NONE",
            "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|ABSENT|NONE",
            "ZERO_BYTE_BOUND_ARGUMENT_INVOCATION_REFUSED|EMPTY|ABSENT|HOST_CLOSE_UNPROVED",
        )
        for source in (RULE200_CALLER_SOURCE, RULE200_OUTER_SOURCE):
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
        source = RULE200_OUTER_SOURCE
        self.assertEqual(source.count("await tools.mcp__node_repl__js_reset("), 1)
        self.assertEqual(source.count("await tools.mcp__node_repl__js("), 1)
        self.assertEqual(source.count("text(outerText);"), 1)
        self.assertIn("code: callerSource", source)
        self.assertIn("timeout_ms: 360000", source)
        self.assertIn('title: "MRIE Rule 200 zero-byte probe"', source)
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
