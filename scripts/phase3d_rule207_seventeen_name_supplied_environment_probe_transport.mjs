import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import {
  link,
  lstat,
  mkdir,
  open,
  opendir,
  realpath,
  unlink,
} from "node:fs/promises";
import { arch, platform } from "node:os";
import path from "node:path";
import { performance } from "node:perf_hooks";
import { fileURLToPath, pathToFileURL } from "node:url";

const AUTHORIZED_ROOT = "C:\\Projects\\Market Rotation Intelligence Engine";
const ATTEMPT = "attempt-000001";
const MODE = "EXACT_EXIT_CLOSE_CODE_OBSERVATION_PROBE";
const HOST_EXECUTABLE =
  "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe";

const PLAN_SCHEMA =
  "mrie.rule207.seventeen_name_supplied_environment_probe.plan.v1";
const TERMINAL_SCHEMA =
  "mrie.rule207.seventeen_name_supplied_environment_probe.terminal.v1";
const RESULT_SCHEMA =
  "mrie.rule207.seventeen_name_supplied_environment_probe.result.v1";
const PREFLIGHT_SCHEMA =
  "mrie.rule207.seventeen_name_supplied_environment_probe.preflight_receipt.v1";
const ASSURANCE =
  "REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION";

const PRE_FLIGHT_DEADLINE_SECONDS = 30;
const HOST_CANCELLATION_DEADLINE_SECONDS = 240;
const HOST_TERMINATION_DEADLINE_SECONDS = 270;
const OUTER_DEADLINE_SECONDS = 300;
const MAX_PLAN_BYTES = 65_536;
const MAX_IMPLEMENTATION_BYTES = 262_144;
const MAX_TERMINAL_BYTES = 16_384;

const STDOUT_OBSERVATION_LIMIT = 1;
const EMPTY_ENTRY_SHA256 =
  "E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855";
const COMPARISON_BASELINE_RULE = 202;
const COMPARISON_BASELINE_TERMINAL_SHA256 =
  "A5B4CD751E35808B22052CB7D999DB1CF6B421D4E3E5961CB45F1020C5193FD7";
const COMPARISON_RESULT_CLASSES = Object.freeze([
  "NO_DIFFERENTIAL_OBSERVED",
  "DIFFERENTIAL_OBSERVED",
  "INDETERMINATE",
]);

const REPORT_ROOT = path.win32.join(
  AUTHORIZED_ROOT,
  "reports",
  "phase3d-rule207-seventeen-name-supplied-environment-probe",
);
const NAMESPACE_SLUG = "seventeen-name-supplied-environment-frontier";
const PLAN_ROOT = path.win32.join(REPORT_ROOT, "plans", NAMESPACE_SLUG);
const ACTION_ROOT_PARENT = path.win32.join(
  REPORT_ROOT,
  "actions",
  NAMESPACE_SLUG,
);
const ENTRY_PATH = path.win32.join(
  AUTHORIZED_ROOT,
  "scripts",
  "phase3d_rule207_seventeen_name_supplied_environment_probe_entry.ps1",
);
const TRANSPORT_PATH = path.win32.join(
  AUTHORIZED_ROOT,
  "scripts",
  "phase3d_rule207_seventeen_name_supplied_environment_probe_transport.mjs",
);
const IMPORTED_TRANSPORT_PATH = fileURLToPath(import.meta.url);
const ONCE_GUARD = Symbol.for(
  "mrie.rule207.seventeen_name_supplied_environment_probe.once",
);

const HOST_ARGUMENT_PREFIX = Object.freeze([
  "-NoLogo",
  "-NoProfile",
  "-NonInteractive",
  "-ExecutionPolicy",
  "Bypass",
  "-File",
]);

const ENVIRONMENT_NAMES = Object.freeze([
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
]);

const OMITTED_ENVIRONMENT_NAMES = Object.freeze([
  "HOMEDRIVE",
  "HOMEPATH",
  "USERDOMAIN",
  "USERNAME",
  "USERPROFILE",
]);

const PLAN_KEYS = Object.freeze([
  "action_id",
  "action_root",
  "attempt",
  "authority_basis",
  "authority_consumption_point",
  "authorized_root",
  "causal_inference",
  "clean_environment_proof",
  "code_observation_scope",
  "comparison_baseline_rule",
  "comparison_baseline_terminal_sha256",
  "comparison_result_classes",
  "effective_environment",
  "entry_byte_count",
  "entry_path",
  "entry_sha256",
  "environment_name_count",
  "environment_names",
  "environment_omitted_name_count",
  "environment_omitted_names",
  "external_contact_allowed",
  "exit_close_code_observation",
  "fixture_allowed",
  "host_argument_prefix",
  "host_cancellation_deadline_seconds",
  "host_executable",
  "host_spawn_limit",
  "host_termination_deadline_seconds",
  "hermeticity",
  "inference_scope",
  "mode",
  "namespace_slug",
  "network_allowed",
  "outcome_allowed",
  "outer_deadline_seconds",
  "plan_path",
  "preflight_deadline_seconds",
  "provider_contact_allowed",
  "production_correction",
  "rule2_credit",
  "rule202_baseline_status",
  "rule204_status",
  "rule205_status",
  "rule206_status",
  "rule207_execution_authority_reuse_allowed",
  "schema",
  "signal_observation",
  "stage_a_status",
  "static_payload_class",
  "stderr_observation",
  "success_claim",
  "stdout_observation",
  "stdout_observation_limit",
  "temp_root",
  "terminal_byte_limit",
  "terminal_path",
  "terminal_pending_path",
  "transport_byte_count",
  "transport_path",
  "transport_sha256",
  "transport_supplied_name_count",
  "working_directory",
]);

const OPTION_KEYS = Object.freeze([
  "actionId",
  "attempt",
  "mode",
  "planSha256",
]);

const TERMINAL_KEYS = Object.freeze([
  "action_id",
  "assurance",
  "attempt",
  "cancel_requested",
  "causal_inference",
  "child_process_absence",
  "child_process_creation",
  "clean_environment_proof",
  "code_observation_scope",
  "comparison_baseline_rule",
  "comparison_baseline_terminal_sha256",
  "comparison_result_class",
  "disposition",
  "entry_execution",
  "entry_file_open",
  "entry_interpretation",
  "effective_environment",
  "external_authority_consumed",
  "external_contact",
  "highest_completed_stage",
  "host_close_observed",
  "host_exit_disposition",
  "host_signal_observed",
  "host_spawn_error_observed",
  "host_spawn_observed",
  "hermeticity",
  "inference_scope",
  "mode",
  "namespace_state",
  "network_contact",
  "node_close_event_code_integer",
  "node_close_event_code_kind",
  "node_close_event_observed",
  "node_close_event_signal_observed",
  "node_exit_close_code_relation",
  "node_exit_event_code_integer",
  "node_exit_event_code_kind",
  "node_exit_event_observed",
  "node_exit_event_signal_observed",
  "os_exit_status_authenticated",
  "outer_deadline_expired",
  "plan_sha256",
  "post_run_identity_accepted",
  "production_correction",
  "provider_contact",
  "refusal_code",
  "rule2_credit",
  "rule207_execution_authority_consumed",
  "schema",
  "script_body_reachability",
  "stage_a_status",
  "static_payload_class",
  "stderr_close_observed",
  "stderr_end_observed",
  "stderr_presence",
  "stdout_observed_saturated",
  "stdout_status",
  "stdout_close_observed",
  "stdout_end_observed",
  "success_claim",
  "temp_root_empty",
  "termination_requested",
  "transport_supplied_name_count",
]);

const RESULT_KEYS = Object.freeze([
  "actionId",
  "assurance",
  "attempt",
  "causalInference",
  "cleanEnvironmentProof",
  "codeObservationScope",
  "comparisonBaselineRule",
  "comparisonBaselineTerminalSha256",
  "comparisonResultClass",
  "disposition",
  "entryExecution",
  "entryFileOpen",
  "entryInterpretation",
  "effectiveEnvironment",
  "externalAuthorityConsumed",
  "highestCompletedStage",
  "hostCloseObserved",
  "hostExitDisposition",
  "hermeticity",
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
  "productionCorrection",
  "refusalCode",
  "rule2Credit",
  "rule207ExecutionAuthorityConsumed",
  "schema",
  "scriptBodyReachability",
  "stageAStatus",
  "staticPayloadClass",
  "stderrPresence",
  "stdoutObservedSaturated",
  "stdoutStatus",
  "successClaim",
  "terminalByteCount",
  "terminalSha256",
  "transportSuppliedNameCount",
]);

const PREFLIGHT_KEYS = Object.freeze([
  "actionId",
  "assurance",
  "attempt",
  "causalInference",
  "cleanEnvironmentProof",
  "comparisonBaselineRule",
  "comparisonBaselineTerminalSha256",
  "comparisonResultClass",
  "disposition",
  "entryExecution",
  "entryFileOpen",
  "entryInterpretation",
  "effectiveEnvironment",
  "externalAuthorityConsumed",
  "highestCompletedStage",
  "hermeticity",
  "inferenceScope",
  "kind",
  "mode",
  "namespaceState",
  "osExitStatusAuthenticated",
  "productionCorrection",
  "refusalCode",
  "rule2Credit",
  "rule207ExecutionAuthorityConsumed",
  "schema",
  "scriptBodyReachability",
  "stageAStatus",
  "staticPayloadClass",
  "successClaim",
  "transportSuppliedNameCount",
]);

const FORBIDDEN_PATH_SEGMENTS = new Set([
  ".git",
  ".venv",
  "data",
  "old stock app builds",
]);

class Rule207Refusal extends Error {
  constructor(code) {
    super("RULE207_SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_PROBE_REFUSED");
    this.name = "Rule207Refusal";
    this.code = code;
    this.stack =
      "Rule207Refusal: RULE207_SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_PROBE_REFUSED";
  }
}

function refuse(code) {
  throw new Rule207Refusal(code);
}

function normalizeRefusal(error, fallbackCode) {
  if (error instanceof Rule207Refusal) {
    return error;
  }
  return new Rule207Refusal(fallbackCode);
}

function isPlainObject(value) {
  if (value === null || typeof value !== "object" || Array.isArray(value)) {
    return false;
  }
  const prototype = Object.getPrototypeOf(value);
  return prototype === Object.prototype || prototype === null;
}

function sameStringArray(left, right) {
  return (
    Array.isArray(left) &&
    Array.isArray(right) &&
    left.length === right.length &&
    left.every((value, index) => value === right[index])
  );
}

function assertExactKeys(value, expected, code) {
  if (!isPlainObject(value)) {
    refuse(code);
  }
  const actual = Object.keys(value).sort();
  const wanted = [...expected].sort();
  if (!sameStringArray(actual, wanted)) {
    refuse(code);
  }
}

function canonicalize(value) {
  if (Array.isArray(value)) {
    return value.map((item) => canonicalize(item));
  }
  if (isPlainObject(value)) {
    const result = {};
    for (const key of Object.keys(value).sort()) {
      result[key] = canonicalize(value[key]);
    }
    return result;
  }
  return value;
}

function canonicalBytes(value) {
  return Buffer.from(`${JSON.stringify(canonicalize(value))}\n`, "utf8");
}

function sha256(buffer) {
  return createHash("sha256").update(buffer).digest("hex").toUpperCase();
}

function lowerPath(value) {
  return path.win32.normalize(value).toLowerCase();
}

function assertInAuthorizedRoot(candidate, code) {
  if (typeof candidate !== "string" || candidate.length === 0) {
    refuse(code);
  }
  const normalized = path.win32.normalize(candidate);
  if (!path.win32.isAbsolute(normalized)) {
    refuse(code);
  }
  const relative = path.win32.relative(AUTHORIZED_ROOT, normalized);
  if (
    relative === "" ||
    relative === "." ||
    relative.startsWith("..") ||
    path.win32.isAbsolute(relative)
  ) {
    refuse(code);
  }
  for (const segment of relative.split(path.win32.sep)) {
    if (FORBIDDEN_PATH_SEGMENTS.has(segment.toLowerCase())) {
      refuse(code);
    }
  }
}

function assertHash(value, code) {
  if (typeof value !== "string" || !/^[0-9A-F]{64}$/.test(value)) {
    refuse(code);
  }
}

function assertActionId(value, code) {
  if (typeof value !== "string" || !/^[0-9a-f]{32}$/.test(value)) {
    refuse(code);
  }
}

function assertPositiveInteger(value, maximum, code) {
  if (!Number.isInteger(value) || value <= 0 || value > maximum) {
    refuse(code);
  }
}

function assertExactZeroInteger(value, code) {
  if (!Number.isInteger(value) || value !== 0) {
    refuse(code);
  }
}

function deadlineExpired(started, seconds) {
  const now = performance.now();
  if (!Number.isFinite(now) || now < started) {
    refuse("MONOTONIC_CLOCK_REFUSED");
  }
  return now - started >= seconds * 1000;
}

function assertBeforeDeadline(started, seconds, code) {
  if (deadlineExpired(started, seconds)) {
    refuse(code);
  }
}

function absoluteRemainingMilliseconds(started, seconds) {
  const elapsed = performance.now() - started;
  if (!Number.isFinite(elapsed) || elapsed < 0) {
    return 0;
  }
  return Math.max(0, Math.ceil(seconds * 1000 - elapsed));
}

function consumeOnceGuard() {
  if (Object.prototype.hasOwnProperty.call(globalThis, ONCE_GUARD)) {
    refuse("TRANSPORT_ONCE_GUARD_ALREADY_CONSUMED");
  }
  try {
    Object.defineProperty(globalThis, ONCE_GUARD, {
      configurable: false,
      enumerable: false,
      value: "CONSUMED",
      writable: false,
    });
  } catch {
    refuse("TRANSPORT_ONCE_GUARD_UNAVAILABLE");
  }
}

function assertPlatformAndImportContract() {
  if (platform() !== "win32" || arch() !== "x64") {
    refuse("RUNTIME_PLATFORM_ARCH_REFUSED");
  }
  const parsed = new URL(import.meta.url);
  if (
    parsed.protocol !== "file:" ||
    parsed.search !== "" ||
    parsed.hash !== "" ||
    lowerPath(IMPORTED_TRANSPORT_PATH) !== lowerPath(TRANSPORT_PATH) ||
    lowerPath(import.meta.url) !== lowerPath(pathToFileURL(TRANSPORT_PATH).href)
  ) {
    refuse("TRANSPORT_IMPORT_IDENTITY_REFUSED");
  }
}

async function readBoundedRegularFile(candidate, maximum, code) {
  assertInAuthorizedRoot(candidate, code);
  await assertExactNonReparseParentChain(candidate, code);
  let before;
  try {
    before = await lstat(candidate);
  } catch {
    refuse(code);
  }
  if (
    before.isSymbolicLink() ||
    !before.isFile() ||
    before.size <= 0 ||
    before.size > maximum
  ) {
    refuse(code);
  }
  await assertCanonicalPath(candidate, code);
  let handle;
  try {
    handle = await open(candidate, "r");
    const opened = await handle.stat();
    if (
      !opened.isFile() ||
      opened.size !== before.size ||
      opened.dev !== before.dev ||
      opened.ino !== before.ino
    ) {
      refuse(code);
    }
    const buffer = Buffer.alloc(opened.size);
    let offset = 0;
    while (offset < buffer.length) {
      const result = await handle.read(
        buffer,
        offset,
        buffer.length - offset,
        offset,
      );
      if (result.bytesRead <= 0) {
        buffer.fill(0);
        refuse(code);
      }
      offset += result.bytesRead;
    }
    const after = await handle.stat();
    if (
      after.size !== opened.size ||
      after.dev !== opened.dev ||
      after.ino !== opened.ino
    ) {
      buffer.fill(0);
      refuse(code);
    }
    return buffer;
  } catch (error) {
    throw normalizeRefusal(error, code);
  } finally {
    if (handle !== undefined) {
      try {
        await handle.close();
      } catch {
        refuse(code);
      }
    }
  }
}

async function readExistingZeroByteRegularFile(candidate, code) {
  assertInAuthorizedRoot(candidate, code);
  await assertExactNonReparseParentChain(candidate, code);
  let before;
  try {
    before = await lstat(candidate);
  } catch {
    refuse(code);
  }
  if (before.isSymbolicLink() || !before.isFile() || before.size !== 0) {
    refuse(code);
  }
  await assertCanonicalPath(candidate, code);
  let handle;
  const eofProbe = Buffer.alloc(1);
  try {
    handle = await open(candidate, "r");
    const opened = await handle.stat();
    if (
      !opened.isFile() ||
      opened.size !== 0 ||
      opened.size !== before.size ||
      opened.dev !== before.dev ||
      opened.ino !== before.ino
    ) {
      refuse(code);
    }
    const result = await handle.read(eofProbe, 0, 1, 0);
    if (result.bytesRead !== 0) {
      refuse(code);
    }
    const after = await handle.stat();
    if (
      after.size !== 0 ||
      after.size !== opened.size ||
      after.dev !== opened.dev ||
      after.ino !== opened.ino
    ) {
      refuse(code);
    }
    return Buffer.alloc(0);
  } catch (error) {
    throw normalizeRefusal(error, code);
  } finally {
    eofProbe.fill(0);
    if (handle !== undefined) {
      try {
        await handle.close();
      } catch {
        refuse(code);
      }
    }
  }
}

async function assertCanonicalPath(candidate, code) {
  let resolved;
  try {
    resolved = await realpath(candidate);
  } catch {
    refuse(code);
  }
  if (lowerPath(resolved) !== lowerPath(candidate)) {
    refuse(code);
  }
}

async function assertExactDirectoryNode(candidate, code) {
  let metadata;
  try {
    metadata = await lstat(candidate);
  } catch {
    refuse(code);
  }
  if (metadata.isSymbolicLink() || !metadata.isDirectory()) {
    refuse(code);
  }
  await assertCanonicalPath(candidate, code);
}

async function assertExactNonReparseParentChain(candidate, code) {
  assertInAuthorizedRoot(candidate, code);
  await assertExactDirectoryNode(AUTHORIZED_ROOT, code);
  const relative = path.win32.relative(AUTHORIZED_ROOT, candidate);
  const components = relative.split(path.win32.sep);
  let current = AUTHORIZED_ROOT;
  for (const component of components.slice(0, -1)) {
    current = path.win32.join(current, component);
    await assertExactDirectoryNode(current, code);
  }
}

function parseCanonicalPlan(bytes) {
  if (
    bytes.length === 0 ||
    bytes[bytes.length - 1] !== 10 ||
    bytes.includes(0) ||
    bytes.includes(13) ||
    bytes.some((value) => value > 0x7f)
  ) {
    refuse("PLAN_ENCODING_REFUSED");
  }
  let plan;
  try {
    plan = JSON.parse(bytes.toString("utf8"));
  } catch {
    refuse("PLAN_JSON_REFUSED");
  }
  const rebuilt = canonicalBytes(plan);
  try {
    if (!rebuilt.equals(bytes)) {
      refuse("PLAN_CANONICAL_FORM_REFUSED");
    }
  } finally {
    rebuilt.fill(0);
  }
  return plan;
}

function assertPlan(plan, binding, options) {
  assertExactKeys(plan, PLAN_KEYS, "PLAN_KEY_INVENTORY_REFUSED");
  const exact = {
    action_id: options.actionId,
    action_root: binding.exactActionRoot,
    attempt: ATTEMPT,
    authority_basis:
      "ACCEPTED_RULE204_FRONTIER_UNDER_RULE184_190_205_206",
    authority_consumption_point:
      "FIRST_EXACT_FUNCTIONS_EXEC_DISPATCH_CONTAINING_ACCEPTED_RULE207_OUTER",
    authorized_root: AUTHORIZED_ROOT,
    causal_inference: "PROHIBITED",
    clean_environment_proof: false,
    code_observation_scope:
      "NODE_REPORTED_EXIT_AND_CLOSE_EVENT_ARGUMENTS_ONLY",
    comparison_baseline_rule: COMPARISON_BASELINE_RULE,
    comparison_baseline_terminal_sha256:
      COMPARISON_BASELINE_TERMINAL_SHA256,
    effective_environment: "UNPROVED",
    environment_name_count: 17,
    environment_omitted_name_count: 5,
    external_contact_allowed: false,
    exit_close_code_observation:
      "SEPARATE_NULL_OR_SAFE_INTEGER_WITHOUT_COERCION_OR_INTERPRETATION",
    fixture_allowed: false,
    host_cancellation_deadline_seconds: HOST_CANCELLATION_DEADLINE_SECONDS,
    host_executable: HOST_EXECUTABLE,
    host_spawn_limit: 1,
    host_termination_deadline_seconds: HOST_TERMINATION_DEADLINE_SECONDS,
    hermeticity: false,
    inference_scope: "NONCAUSAL_PROCESS_OBSERVATION_ONLY",
    mode: MODE,
    namespace_slug: NAMESPACE_SLUG,
    network_allowed: false,
    outcome_allowed: false,
    outer_deadline_seconds: OUTER_DEADLINE_SECONDS,
    plan_path: binding.exactPlanPath,
    preflight_deadline_seconds: PRE_FLIGHT_DEADLINE_SECONDS,
    provider_contact_allowed: false,
    production_correction: "NOT_ESTABLISHED",
    rule2_credit: "NONE",
    rule202_baseline_status: "CLOSED_COMPARISON_BASELINE_ONLY",
    rule204_status: "ACCEPTED_EXPANDED_DIFFERENTIAL_FRONTIER",
    rule205_status: "ACCEPTED_SEVENTEEN_NAME_EXCEPTION",
    rule206_status: "ACCEPTED_TWO_STAGE_STATIC_SEQUENCE",
    rule207_execution_authority_reuse_allowed: false,
    schema: PLAN_SCHEMA,
    signal_observation: "PRESENCE_ONLY_NO_SIGNAL_VALUE_RETENTION",
    stage_a_status: "NOT_EXECUTED",
    static_payload_class: "STATICALLY_BOUND_ZERO_BYTE_REGULAR_FILE",
    stderr_observation: "PRESENCE_ONLY_NO_CONTENT_RETENTION",
    success_claim: "NONE",
    stdout_observation: "PRESENCE_ONLY_NO_CONTENT_RETENTION",
    stdout_observation_limit: STDOUT_OBSERVATION_LIMIT,
    temp_root: binding.tempRoot,
    terminal_byte_limit: MAX_TERMINAL_BYTES,
    terminal_path: binding.terminalPath,
    terminal_pending_path: binding.terminalPendingPath,
    transport_supplied_name_count: 17,
    working_directory: AUTHORIZED_ROOT,
  };
  for (const [key, expected] of Object.entries(exact)) {
    if (plan[key] !== expected) {
      refuse("PLAN_CONTRACT_REFUSED");
    }
  }
  if (
    !sameStringArray(
      plan.comparison_result_classes,
      COMPARISON_RESULT_CLASSES,
    ) ||
    !sameStringArray(plan.environment_names, ENVIRONMENT_NAMES) ||
    !sameStringArray(
      plan.environment_omitted_names,
      OMITTED_ENVIRONMENT_NAMES,
    ) ||
    !sameStringArray(plan.host_argument_prefix, HOST_ARGUMENT_PREFIX) ||
    plan.entry_path !== ENTRY_PATH ||
    plan.transport_path !== TRANSPORT_PATH
  ) {
    refuse("PLAN_CONTRACT_REFUSED");
  }
  assertExactZeroInteger(plan.entry_byte_count, "ENTRY_IDENTITY_REFUSED");
  assertPositiveInteger(
    plan.transport_byte_count,
    MAX_IMPLEMENTATION_BYTES,
    "TRANSPORT_IDENTITY_REFUSED",
  );
  assertHash(plan.entry_sha256, "ENTRY_IDENTITY_REFUSED");
  if (plan.entry_sha256 !== EMPTY_ENTRY_SHA256) {
    refuse("ENTRY_IDENTITY_REFUSED");
  }
  assertHash(plan.transport_sha256, "TRANSPORT_IDENTITY_REFUSED");
  for (const candidate of [
    plan.action_root,
    plan.entry_path,
    plan.plan_path,
    plan.temp_root,
    plan.terminal_path,
    plan.terminal_pending_path,
    plan.transport_path,
  ]) {
    assertInAuthorizedRoot(candidate, "PLAN_PATH_REFUSED");
  }
}

function assertOptions(options) {
  assertExactKeys(options, OPTION_KEYS, "OPTIONS_CONTRACT_REFUSED");
  if (
    options.attempt !== ATTEMPT ||
    options.mode !== MODE
  ) {
    refuse("OPTIONS_CONTRACT_REFUSED");
  }
  assertActionId(options.actionId, "OPTIONS_ACTION_ID_REFUSED");
  assertHash(options.planSha256, "OPTIONS_PLAN_IDENTITY_REFUSED");
}

function deriveBinding(options) {
  const actionIdRoot = path.win32.join(ACTION_ROOT_PARENT, options.actionId);
  const exactActionRoot = path.win32.join(actionIdRoot, ATTEMPT);
  return Object.freeze({
    actionIdRoot,
    exactActionRoot,
    exactPlanPath: path.win32.join(
      PLAN_ROOT,
      options.actionId,
      ATTEMPT,
      "action-plan.json",
    ),
    tempRoot: path.win32.join(exactActionRoot, "temp"),
    terminalPath: path.win32.join(exactActionRoot, "terminal.json"),
    terminalPendingPath: path.win32.join(
      exactActionRoot,
      "terminal.json.pending",
    ),
  });
}

async function expectAbsent(candidate, code) {
  assertInAuthorizedRoot(candidate, code);
  try {
    await lstat(candidate);
  } catch (error) {
    if (
      error !== null &&
      typeof error === "object" &&
      Object.prototype.hasOwnProperty.call(error, "code") &&
      error.code === "ENOENT"
    ) {
      return;
    }
    refuse(code);
  }
  refuse(code);
}

async function proveActionNamespaceAbsent(binding) {
  await assertExactDirectoryNode(
    AUTHORIZED_ROOT,
    "ACTION_NAMESPACE_ANCESTOR_REFUSED",
  );
  const exactDirectories = [
    path.win32.join(AUTHORIZED_ROOT, "reports"),
    REPORT_ROOT,
    path.win32.join(REPORT_ROOT, "actions"),
    ACTION_ROOT_PARENT,
    binding.actionIdRoot,
  ];
  for (const candidate of exactDirectories) {
    assertInAuthorizedRoot(candidate, "ACTION_NAMESPACE_ANCESTOR_REFUSED");
    let metadata;
    try {
      metadata = await lstat(candidate);
    } catch (error) {
      if (
        error !== null &&
        typeof error === "object" &&
        Object.prototype.hasOwnProperty.call(error, "code") &&
        error.code === "ENOENT"
      ) {
        return;
      }
      refuse("ACTION_NAMESPACE_ANCESTOR_REFUSED");
    }
    if (metadata.isSymbolicLink() || !metadata.isDirectory()) {
      refuse("ACTION_NAMESPACE_ANCESTOR_REFUSED");
    }
    await assertCanonicalPath(candidate, "ACTION_NAMESPACE_ANCESTOR_REFUSED");
  }
  refuse("ACTION_ID_ROOT_NOT_ABSENT");
}

async function ensureDirectory(candidate) {
  assertInAuthorizedRoot(candidate, "NAMESPACE_PATH_REFUSED");
  try {
    await mkdir(candidate, { recursive: false });
  } catch (error) {
    if (
      error === null ||
      typeof error !== "object" ||
      !Object.prototype.hasOwnProperty.call(error, "code") ||
      error.code !== "EEXIST"
    ) {
      refuse("NAMESPACE_PARENT_REFUSED");
    }
  }
  let metadata;
  try {
    metadata = await lstat(candidate);
  } catch {
    refuse("NAMESPACE_PARENT_REFUSED");
  }
  if (metadata.isSymbolicLink() || !metadata.isDirectory()) {
    refuse("NAMESPACE_PARENT_REFUSED");
  }
  await assertCanonicalPath(candidate, "NAMESPACE_PARENT_REFUSED");
}

async function createFreshDirectory(candidate, code) {
  assertInAuthorizedRoot(candidate, code);
  try {
    await mkdir(candidate, { recursive: false });
  } catch {
    refuse(code);
  }
  const metadata = await lstat(candidate);
  if (metadata.isSymbolicLink() || !metadata.isDirectory()) {
    refuse(code);
  }
  await assertCanonicalPath(candidate, code);
}

async function createActionNamespace(binding) {
  await assertExactDirectoryNode(AUTHORIZED_ROOT, "AUTHORIZED_ROOT_REFUSED");
  await ensureDirectory(path.win32.join(AUTHORIZED_ROOT, "reports"));
  await ensureDirectory(REPORT_ROOT);
  await ensureDirectory(path.win32.join(REPORT_ROOT, "actions"));
  await ensureDirectory(ACTION_ROOT_PARENT);
  await createFreshDirectory(
    binding.actionIdRoot,
    "ACTION_ID_ROOT_CREATE_REFUSED",
  );
  await createFreshDirectory(
    binding.exactActionRoot,
    "ACTION_ROOT_CREATE_REFUSED",
  );
  await createFreshDirectory(binding.tempRoot, "TEMP_ROOT_CREATE_REFUSED");
}

function buildExactEnvironment(plan, options) {
  const environment = {
    MRIE_RULE99_STAGEA_ACTION_ID: options.actionId,
    MRIE_RULE99_STAGEA_ATTEMPT: options.attempt,
    MRIE_RULE99_STAGEA_ENTRY_PATH: plan.entry_path,
    MRIE_RULE99_STAGEA_ENTRY_SHA256: plan.entry_sha256,
    MRIE_RULE99_STAGEA_MODE: options.mode,
    MRIE_RULE99_STAGEA_PLAN_PATH: plan.plan_path,
    MRIE_RULE99_STAGEA_PLAN_SHA256: options.planSha256,
    MRIE_RULE99_STAGEA_TRANSPORT_PATH: plan.transport_path,
    MRIE_RULE99_STAGEA_TRANSPORT_SHA256: plan.transport_sha256,
    Path: "",
    PATHEXT: "",
    PSExecutionPolicyPreference: "Bypass",
    PSModulePath: "",
    SystemDrive: "C:",
    SystemRoot: "C:\\Windows",
    TEMP: plan.temp_root,
    TMP: plan.temp_root,
  };
  const exactValues = Object.freeze([
    options.actionId,
    options.attempt,
    plan.entry_path,
    plan.entry_sha256,
    options.mode,
    plan.plan_path,
    options.planSha256,
    plan.transport_path,
    plan.transport_sha256,
    "",
    "",
    "Bypass",
    "",
    "C:",
    "C:\\Windows",
    plan.temp_root,
    plan.temp_root,
  ]);
  const ownKeys = Reflect.ownKeys(environment);
  const descriptors = Object.getOwnPropertyDescriptors(environment);
  const lowerNames = ownKeys.map((name) =>
    typeof name === "string" ? name.toLowerCase() : "",
  );
  const omittedLowerNames = OMITTED_ENVIRONMENT_NAMES.map((name) =>
    name.toLowerCase(),
  );
  if (
    ownKeys.length !== 17 ||
    !sameStringArray(ownKeys, ENVIRONMENT_NAMES) ||
    new Set(lowerNames).size !== 17 ||
    lowerNames.some((name) => omittedLowerNames.includes(name)) ||
    ownKeys.some((name, index) => {
      const descriptor = descriptors[name];
      return (
        typeof name !== "string" ||
        descriptor === undefined ||
        descriptor.enumerable !== true ||
        descriptor.get !== undefined ||
        descriptor.set !== undefined ||
        typeof descriptor.value !== "string" ||
        descriptor.value !== exactValues[index]
      );
    })
  ) {
    refuse("INTERNAL_ENVIRONMENT_INVENTORY_INVALID");
  }
  return Object.freeze(environment);
}

function createStdoutObserver() {
  return {
    closeObserved: false,
    endObserved: false,
    observedSaturated: 0,
    present: false,
    streamErrorObserved: false,
    unknownChunkType: false,
  };
}

function observeStdoutChunk(state, chunk) {
  if (!Buffer.isBuffer(chunk)) {
    state.unknownChunkType = true;
    if (ArrayBuffer.isView(chunk) && typeof chunk.fill === "function") {
      try {
        state.observedSaturated = Math.min(
          STDOUT_OBSERVATION_LIMIT,
          state.observedSaturated + chunk.byteLength,
        );
        if (chunk.byteLength > 0) {
          state.present = true;
        }
      } finally {
        chunk.fill(0);
      }
    }
    return;
  }
  try {
    state.observedSaturated = Math.min(
      STDOUT_OBSERVATION_LIMIT,
      state.observedSaturated + chunk.length,
    );
    if (chunk.length > 0) {
      state.present = true;
    }
  } finally {
    chunk.fill(0);
  }
}

function createStderrObserver() {
  return {
    closeObserved: false,
    endObserved: false,
    present: false,
    streamErrorObserved: false,
    unknownChunkType: false,
  };
}

function observeStderrChunk(state, chunk) {
  if (!Buffer.isBuffer(chunk)) {
    state.unknownChunkType = true;
    if (ArrayBuffer.isView(chunk) && typeof chunk.fill === "function") {
      try {
        if (chunk.byteLength > 0) {
          state.present = true;
        }
      } finally {
        chunk.fill(0);
      }
    }
    return;
  }
  try {
    if (chunk.length > 0) {
      state.present = true;
    }
  } finally {
    chunk.fill(0);
  }
}

function captureNodeExitCode(code) {
  if (code === null) {
    return Object.freeze({
      codeInteger: null,
      codeKind: "NULL",
    });
  }
  if (!Number.isSafeInteger(code) || Object.is(code, -0)) {
    return Object.freeze({
      codeInteger: null,
      codeKind: "INVALID",
    });
  }
  return Object.freeze({
    codeInteger: code,
    codeKind: "INTEGER",
  });
}

function storeExitCodeObservation(state, role, code) {
  const observed = captureNodeExitCode(code);
  state[`${role}CodeInteger`] = observed.codeInteger;
  state[`${role}CodeKind`] = observed.codeKind;
}

function createProcessState() {
  return {
    cancelRequested: false,
    closeCodeInteger: null,
    closeCodeKind: "NOT_OBSERVED",
    closeObserved: false,
    closeSignalObserved: false,
    exitCodeInteger: null,
    exitCodeKind: "NOT_OBSERVED",
    exitObserved: false,
    exitSignalObserved: false,
    outerDeadlineExpired: false,
    signalObserved: false,
    spawnErrorObserved: false,
    spawnObserved: false,
    stderr: createStderrObserver(),
    stdout: createStdoutObserver(),
    terminationRequested: false,
  };
}

function bindStreamCompletion(stream, observer, observeChunk) {
  if (stream === null) {
    observer.streamErrorObserved = true;
    observer.unknownChunkType = true;
    return {
      closePromise: Promise.resolve(),
      endPromise: Promise.resolve(),
    };
  }
  let closeResolver;
  let endResolver;
  let endCompleted = false;
  const closePromise = new Promise((resolve) => {
    closeResolver = resolve;
  });
  const endPromise = new Promise((resolve) => {
    endResolver = resolve;
  });
  const finishEnd = () => {
    if (!endCompleted) {
      endCompleted = true;
      endResolver();
    }
  };
  stream.on("data", (chunk) => observeChunk(observer, chunk));
  stream.once("end", () => {
    observer.endObserved = true;
    finishEnd();
  });
  stream.once("error", () => {
    observer.streamErrorObserved = true;
    finishEnd();
  });
  stream.once("close", () => {
    observer.closeObserved = true;
    closeResolver();
  });
  return { closePromise, endPromise };
}

async function runHost(plan, options, actionStarted) {
  const state = createProcessState();
  const environment = buildExactEnvironment(plan, options);
  const argumentsVector = [...HOST_ARGUMENT_PREFIX, plan.entry_path];
  let child;
  try {
    child = spawn(HOST_EXECUTABLE, argumentsVector, {
      cwd: AUTHORIZED_ROOT,
      env: environment,
      shell: false,
      stdio: ["ignore", "pipe", "pipe"],
      windowsHide: true,
    });
  } catch {
    state.spawnErrorObserved = true;
    return state;
  }

  let closeResolver;
  let outerResolver;
  const closePromise = new Promise((resolve) => {
    closeResolver = resolve;
  });
  const outerPromise = new Promise((resolve) => {
    outerResolver = resolve;
  });
  child.once("spawn", () => {
    state.spawnObserved = true;
  });
  child.once("error", () => {
    state.spawnErrorObserved = true;
  });
  child.once("exit", (code, signal) => {
    state.exitObserved = true;
    storeExitCodeObservation(state, "exit", code);
    state.exitSignalObserved = signal !== null;
    state.signalObserved = state.signalObserved || state.exitSignalObserved;
  });
  child.once("close", (code, signal) => {
    state.closeObserved = true;
    storeExitCodeObservation(state, "close", code);
    state.closeSignalObserved = signal !== null;
    state.signalObserved = state.signalObserved || state.closeSignalObserved;
    closeResolver();
  });

  const stdoutCompletion = bindStreamCompletion(
    child.stdout,
    state.stdout,
    observeStdoutChunk,
  );
  const stderrCompletion = bindStreamCompletion(
    child.stderr,
    state.stderr,
    observeStderrChunk,
  );
  if (child.stdin !== null || child.stdout === null || child.stderr === null) {
    state.spawnErrorObserved = true;
    state.terminationRequested = true;
    try {
      child.kill();
    } catch {
      // Closed state fields remain authoritative.
    }
  }

  const cancellationTimer = setTimeout(() => {
    if (!state.closeObserved) {
      state.cancelRequested = true;
      try {
        child.kill();
      } catch {
        // Closed state fields remain authoritative.
      }
    }
  }, absoluteRemainingMilliseconds(actionStarted, HOST_CANCELLATION_DEADLINE_SECONDS));
  const terminationTimer = setTimeout(() => {
    if (!state.closeObserved) {
      state.terminationRequested = true;
      try {
        child.kill();
      } catch {
        // Closed state fields remain authoritative.
      }
    }
  }, absoluteRemainingMilliseconds(actionStarted, HOST_TERMINATION_DEADLINE_SECONDS));
  const outerTimer = setTimeout(() => {
    const complete =
      state.closeObserved &&
      state.stdout.endObserved &&
      state.stdout.closeObserved &&
      state.stderr.endObserved &&
      state.stderr.closeObserved;
    if (!complete) {
      state.outerDeadlineExpired = true;
      if (!state.closeObserved) {
        try {
          child.kill();
        } catch {
          // Closed state fields remain authoritative.
        }
      }
      outerResolver();
    }
  }, absoluteRemainingMilliseconds(actionStarted, OUTER_DEADLINE_SECONDS));

  try {
    await Promise.race([
      Promise.all([
        closePromise,
        stdoutCompletion.endPromise,
        stdoutCompletion.closePromise,
        stderrCompletion.endPromise,
        stderrCompletion.closePromise,
      ]),
      outerPromise,
    ]);
    return state;
  } finally {
    clearTimeout(cancellationTimer);
    clearTimeout(terminationTimer);
    clearTimeout(outerTimer);
  }
}

function classifyStdout(stdout) {
  if (
    stdout.unknownChunkType ||
    stdout.streamErrorObserved ||
    !stdout.endObserved ||
    !stdout.closeObserved
  ) {
    return "UNPROVED";
  }
  if (stdout.observedSaturated === 0) {
    return "EMPTY";
  }
  return "PRESENT";
}

function classifyStderr(stderr) {
  if (
    stderr.unknownChunkType ||
    stderr.streamErrorObserved ||
    !stderr.endObserved ||
    !stderr.closeObserved
  ) {
    return "UNPROVED";
  }
  return stderr.present ? "PRESENT" : "ABSENT";
}

function classifyExit(state) {
  if (!state.exitObserved) {
    return "NOT_OBSERVED";
  }
  if (state.exitSignalObserved || state.exitCodeKind !== "INTEGER") {
    return "SIGNAL_OR_AMBIGUOUS";
  }
  if (state.exitCodeInteger === 0) {
    return "CODE_0";
  }
  return "OTHER_CODE";
}

function classifyExitCloseCodes(state) {
  if (
    !state.exitObserved ||
    !state.closeObserved ||
    state.exitSignalObserved ||
    state.closeSignalObserved ||
    state.exitCodeKind !== "INTEGER" ||
    state.closeCodeKind !== "INTEGER"
  ) {
    return "UNPROVED";
  }
  return state.exitCodeInteger === state.closeCodeInteger
    ? "EXACT_MATCH"
    : "DIFFERENT";
}

async function isTempRootEmpty(binding) {
  let directory;
  try {
    directory = await opendir(binding.tempRoot);
    const first = await directory.read();
    return first === null;
  } catch {
    return false;
  } finally {
    if (directory !== undefined) {
      try {
        await directory.close();
      } catch {
        // The false or already-established result remains conservative.
      }
    }
  }
}

function classifyObservation(state, tempRootEmpty, postRunIdentityAccepted) {
  const stdoutStatus = classifyStdout(state.stdout);
  const stderrPresence = classifyStderr(state.stderr);
  const exitDisposition = classifyExit(state);
  const exitCloseCodeRelation = classifyExitCloseCodes(state);
  let refusalCode = "NONE";
  if (state.outerDeadlineExpired || state.cancelRequested || state.terminationRequested) {
    refusalCode = "HOST_DEADLINE_OR_TERMINATION_REFUSED";
  } else if (!state.spawnObserved || state.spawnErrorObserved) {
    refusalCode = "HOST_SPAWN_UNPROVED";
  } else if (!state.exitObserved || !state.closeObserved) {
    refusalCode = "HOST_CALLBACK_LIFECYCLE_UNPROVED";
  } else if (state.exitSignalObserved || state.closeSignalObserved) {
    refusalCode = "HOST_SIGNAL_OBSERVED";
  } else if (
    state.exitCodeKind !== "INTEGER" ||
    state.closeCodeKind !== "INTEGER" ||
    exitCloseCodeRelation === "UNPROVED"
  ) {
    refusalCode = "HOST_CODE_OBSERVATION_UNPROVED";
  } else if (stdoutStatus === "UNPROVED") {
    refusalCode = "STDOUT_LIFECYCLE_UNPROVED";
  } else if (stderrPresence === "UNPROVED") {
    refusalCode = "STDERR_LIFECYCLE_UNPROVED";
  } else if (!tempRootEmpty) {
    refusalCode = "TEMP_ROOT_EMPTY_STATE_UNPROVED";
  } else if (!postRunIdentityAccepted) {
    refusalCode = "POST_RUN_IDENTITY_REFUSED";
  }
  let comparisonResultClass = "INDETERMINATE";
  if (refusalCode === "NONE") {
    const baselineMatches =
      state.exitCodeInteger === 4294901760 &&
      state.closeCodeInteger === 4294901760 &&
      exitCloseCodeRelation === "EXACT_MATCH" &&
      stdoutStatus === "EMPTY" &&
      state.stdout.observedSaturated === 0 &&
      stderrPresence === "PRESENT";
    comparisonResultClass = baselineMatches
      ? "NO_DIFFERENTIAL_OBSERVED"
      : "DIFFERENTIAL_OBSERVED";
  }
  return Object.freeze({
    disposition:
      comparisonResultClass === "INDETERMINATE"
        ? "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_COMPARISON_INDETERMINATE"
        : "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_COMPARISON_CLASSIFIED",
    comparisonResultClass,
    exitDisposition,
    exitCloseCodeRelation,
    refusalCode,
    stderrPresence,
    stdoutStatus,
  });
}

function buildTerminal(
  options,
  state,
  observation,
  tempRootEmpty,
  postRunIdentityAccepted,
) {
  const terminal = {
    action_id: options.actionId,
    assurance: ASSURANCE,
    attempt: ATTEMPT,
    cancel_requested: state.cancelRequested,
    causal_inference: "PROHIBITED",
    child_process_absence: "NOT_INDEPENDENTLY_PROVED",
    child_process_creation: "PROHIBITED",
    clean_environment_proof: false,
    code_observation_scope:
      "NODE_REPORTED_EXIT_AND_CLOSE_EVENT_ARGUMENTS_ONLY",
    comparison_baseline_rule: COMPARISON_BASELINE_RULE,
    comparison_baseline_terminal_sha256:
      COMPARISON_BASELINE_TERMINAL_SHA256,
    comparison_result_class: observation.comparisonResultClass,
    disposition: observation.disposition,
    entry_execution: "NOT_INDEPENDENTLY_PROVED",
    entry_file_open: "NOT_INDEPENDENTLY_PROVED",
    entry_interpretation: "NOT_INDEPENDENTLY_PROVED",
    effective_environment: "UNPROVED",
    external_authority_consumed: false,
    external_contact: false,
    highest_completed_stage: "HOST_OBSERVATION_CLASSIFIED",
    host_close_observed: state.closeObserved,
    host_exit_disposition: observation.exitDisposition,
    host_signal_observed: state.signalObserved,
    host_spawn_error_observed: state.spawnErrorObserved,
    host_spawn_observed: state.spawnObserved,
    hermeticity: false,
    inference_scope: "NONCAUSAL_PROCESS_OBSERVATION_ONLY",
    mode: MODE,
    namespace_state: "ACTION_ROOT_CREATED",
    network_contact: false,
    node_close_event_code_integer: state.closeCodeInteger,
    node_close_event_code_kind: state.closeCodeKind,
    node_close_event_observed: state.closeObserved,
    node_close_event_signal_observed: state.closeSignalObserved,
    node_exit_close_code_relation: observation.exitCloseCodeRelation,
    node_exit_event_code_integer: state.exitCodeInteger,
    node_exit_event_code_kind: state.exitCodeKind,
    node_exit_event_observed: state.exitObserved,
    node_exit_event_signal_observed: state.exitSignalObserved,
    os_exit_status_authenticated: false,
    outer_deadline_expired: state.outerDeadlineExpired,
    plan_sha256: options.planSha256,
    post_run_identity_accepted: postRunIdentityAccepted,
    production_correction: "NOT_ESTABLISHED",
    provider_contact: false,
    refusal_code: observation.refusalCode,
    rule2_credit: "NONE",
    rule207_execution_authority_consumed: true,
    schema: TERMINAL_SCHEMA,
    script_body_reachability: "UNPROVED",
    stage_a_status: "NOT_EXECUTED",
    static_payload_class: "STATICALLY_BOUND_ZERO_BYTE_REGULAR_FILE",
    stderr_close_observed: state.stderr.closeObserved,
    stderr_end_observed: state.stderr.endObserved,
    stderr_presence: observation.stderrPresence,
    stdout_observed_saturated: state.stdout.observedSaturated,
    stdout_status: observation.stdoutStatus,
    stdout_close_observed: state.stdout.closeObserved,
    stdout_end_observed: state.stdout.endObserved,
    success_claim: "NONE",
    temp_root_empty: tempRootEmpty,
    termination_requested: state.terminationRequested,
    transport_supplied_name_count: 17,
  };
  assertExactKeys(terminal, TERMINAL_KEYS, "TERMINAL_INTERNAL_SHAPE_INVALID");
  return Object.freeze(terminal);
}

async function writeAll(handle, bytes) {
  let offset = 0;
  while (offset < bytes.length) {
    const result = await handle.write(
      bytes,
      offset,
      bytes.length - offset,
      offset,
    );
    if (result.bytesWritten <= 0) {
      refuse("TERMINAL_WRITE_REFUSED");
    }
    offset += result.bytesWritten;
  }
}

async function publishTerminal(terminal, binding) {
  const bytes = canonicalBytes(terminal);
  if (bytes.length <= 0 || bytes.length > MAX_TERMINAL_BYTES) {
    bytes.fill(0);
    refuse("TERMINAL_SIZE_REFUSED");
  }
  const identity = Object.freeze({
    byteCount: bytes.length,
    sha256: sha256(bytes),
  });
  let handle;
  try {
    await expectAbsent(
      binding.terminalPendingPath,
      "TERMINAL_PENDING_NOT_ABSENT",
    );
    await expectAbsent(binding.terminalPath, "TERMINAL_NOT_ABSENT");
    handle = await open(binding.terminalPendingPath, "wx", 0o600);
    await writeAll(handle, bytes);
    await handle.sync();
    await handle.close();
    handle = undefined;
    await link(binding.terminalPendingPath, binding.terminalPath);
    const pendingMetadata = await lstat(binding.terminalPendingPath);
    const finalMetadata = await lstat(binding.terminalPath);
    if (
      pendingMetadata.isSymbolicLink() ||
      finalMetadata.isSymbolicLink() ||
      !pendingMetadata.isFile() ||
      !finalMetadata.isFile() ||
      pendingMetadata.dev !== finalMetadata.dev ||
      pendingMetadata.ino !== finalMetadata.ino ||
      pendingMetadata.nlink !== 2 ||
      finalMetadata.nlink !== 2
    ) {
      refuse("TERMINAL_TWO_LINK_PROOF_REFUSED");
    }
    const readback = await readBoundedRegularFile(
      binding.terminalPath,
      MAX_TERMINAL_BYTES,
      "TERMINAL_READBACK_REFUSED",
    );
    try {
      if (!readback.equals(bytes) || sha256(readback) !== identity.sha256) {
        refuse("TERMINAL_READBACK_REFUSED");
      }
    } finally {
      readback.fill(0);
    }
    await unlink(binding.terminalPendingPath);
    const finalAfterUnlink = await lstat(binding.terminalPath);
    if (
      finalAfterUnlink.isSymbolicLink() ||
      !finalAfterUnlink.isFile() ||
      finalAfterUnlink.nlink !== 1 ||
      finalAfterUnlink.dev !== finalMetadata.dev ||
      finalAfterUnlink.ino !== finalMetadata.ino
    ) {
      refuse("TERMINAL_FINAL_LINK_PROOF_REFUSED");
    }
    await expectAbsent(
      binding.terminalPendingPath,
      "TERMINAL_PENDING_ABSENCE_UNPROVED",
    );
    return identity;
  } catch (error) {
    throw normalizeRefusal(error, "TERMINAL_PUBLICATION_REFUSED");
  } finally {
    bytes.fill(0);
    if (handle !== undefined) {
      try {
        await handle.close();
      } catch {
        // Failure material remains in place.
      }
    }
  }
}

function makePreflightReceipt(
  options,
  highestCompletedStage,
  refusalCode,
  namespaceState,
) {
  const receipt = Object.freeze({
    actionId: options.actionId,
    assurance: ASSURANCE,
    attempt: ATTEMPT,
    causalInference: "PROHIBITED",
    cleanEnvironmentProof: false,
    comparisonBaselineRule: COMPARISON_BASELINE_RULE,
    comparisonBaselineTerminalSha256:
      COMPARISON_BASELINE_TERMINAL_SHA256,
    comparisonResultClass: "INDETERMINATE",
    disposition: "PREFLIGHT_INDETERMINATE",
    entryExecution: "NOT_INDEPENDENTLY_PROVED",
    entryFileOpen: "NOT_INDEPENDENTLY_PROVED",
    entryInterpretation: "NOT_INDEPENDENTLY_PROVED",
    effectiveEnvironment: "UNPROVED",
    externalAuthorityConsumed: false,
    highestCompletedStage,
    hermeticity: false,
    inferenceScope: "NONCAUSAL_PROCESS_OBSERVATION_ONLY",
    kind: "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_PROBE_PREFLIGHT_RECEIPT",
    mode: MODE,
    namespaceState,
    osExitStatusAuthenticated: false,
    productionCorrection: "NOT_ESTABLISHED",
    refusalCode,
    rule2Credit: "NONE",
    rule207ExecutionAuthorityConsumed: true,
    schema: PREFLIGHT_SCHEMA,
    scriptBodyReachability: "UNPROVED",
    stageAStatus: "NOT_EXECUTED",
    staticPayloadClass: "STATICALLY_BOUND_ZERO_BYTE_REGULAR_FILE",
    successClaim: "NONE",
    transportSuppliedNameCount: 17,
  });
  assertExactKeys(receipt, PREFLIGHT_KEYS, "PREFLIGHT_RECEIPT_SHAPE_INVALID");
  return receipt;
}

function makeResult(terminal, terminalIdentity) {
  const result = Object.freeze({
    actionId: terminal.action_id,
    assurance: ASSURANCE,
    attempt: ATTEMPT,
    causalInference: terminal.causal_inference,
    cleanEnvironmentProof: terminal.clean_environment_proof,
    codeObservationScope: terminal.code_observation_scope,
    comparisonBaselineRule: terminal.comparison_baseline_rule,
    comparisonBaselineTerminalSha256:
      terminal.comparison_baseline_terminal_sha256,
    comparisonResultClass: terminal.comparison_result_class,
    disposition: terminal.disposition,
    entryExecution: terminal.entry_execution,
    entryFileOpen: terminal.entry_file_open,
    entryInterpretation: terminal.entry_interpretation,
    effectiveEnvironment: terminal.effective_environment,
    externalAuthorityConsumed: terminal.external_authority_consumed,
    highestCompletedStage: "TERMINAL_READBACK_ACCEPTED",
    hostCloseObserved: terminal.host_close_observed,
    hostExitDisposition: terminal.host_exit_disposition,
    hermeticity: terminal.hermeticity,
    kind: "SEVENTEEN_NAME_SUPPLIED_ENVIRONMENT_PROBE_RESULT",
    inferenceScope: terminal.inference_scope,
    mode: MODE,
    namespaceState: "TERMINAL_READBACK_ACCEPTED",
    nodeCloseEventCodeInteger: terminal.node_close_event_code_integer,
    nodeCloseEventCodeKind: terminal.node_close_event_code_kind,
    nodeCloseEventObserved: terminal.node_close_event_observed,
    nodeCloseEventSignalObserved: terminal.node_close_event_signal_observed,
    nodeExitCloseCodeRelation: terminal.node_exit_close_code_relation,
    nodeExitEventCodeInteger: terminal.node_exit_event_code_integer,
    nodeExitEventCodeKind: terminal.node_exit_event_code_kind,
    nodeExitEventObserved: terminal.node_exit_event_observed,
    nodeExitEventSignalObserved: terminal.node_exit_event_signal_observed,
    osExitStatusAuthenticated: terminal.os_exit_status_authenticated,
    productionCorrection: terminal.production_correction,
    refusalCode: terminal.refusal_code,
    rule2Credit: "NONE",
    rule207ExecutionAuthorityConsumed:
      terminal.rule207_execution_authority_consumed,
    schema: RESULT_SCHEMA,
    scriptBodyReachability: terminal.script_body_reachability,
    stageAStatus: "NOT_EXECUTED",
    staticPayloadClass: terminal.static_payload_class,
    stderrPresence: terminal.stderr_presence,
    stdoutObservedSaturated: terminal.stdout_observed_saturated,
    stdoutStatus: terminal.stdout_status,
    successClaim: terminal.success_claim,
    terminalByteCount: terminalIdentity.byteCount,
    terminalSha256: terminalIdentity.sha256,
    transportSuppliedNameCount: terminal.transport_supplied_name_count,
  });
  assertExactKeys(result, RESULT_KEYS, "RESULT_SHAPE_INVALID");
  return result;
}

async function reverifyBoundIdentities(plan, options, binding) {
  const planBytes = await readBoundedRegularFile(
    binding.exactPlanPath,
    MAX_PLAN_BYTES,
    "POST_RUN_PLAN_IDENTITY_REFUSED",
  );
  try {
    if (sha256(planBytes) !== options.planSha256) {
      refuse("POST_RUN_PLAN_IDENTITY_REFUSED");
    }
    const reboundPlan = parseCanonicalPlan(planBytes);
    assertPlan(reboundPlan, binding, options);
    if (
      reboundPlan.entry_byte_count !== plan.entry_byte_count ||
      reboundPlan.entry_sha256 !== plan.entry_sha256 ||
      reboundPlan.transport_byte_count !== plan.transport_byte_count ||
      reboundPlan.transport_sha256 !== plan.transport_sha256
    ) {
      refuse("POST_RUN_PLAN_IDENTITY_REFUSED");
    }
  } finally {
    planBytes.fill(0);
  }
  const entryBytes = await readExistingZeroByteRegularFile(
    ENTRY_PATH,
    "POST_RUN_ENTRY_IDENTITY_REFUSED",
  );
  try {
    if (
      entryBytes.length !== plan.entry_byte_count ||
      sha256(entryBytes) !== plan.entry_sha256
    ) {
      refuse("POST_RUN_ENTRY_IDENTITY_REFUSED");
    }
  } finally {
    entryBytes.fill(0);
  }
  const transportBytes = await readBoundedRegularFile(
    TRANSPORT_PATH,
    MAX_IMPLEMENTATION_BYTES,
    "POST_RUN_TRANSPORT_IDENTITY_REFUSED",
  );
  try {
    if (
      transportBytes.length !== plan.transport_byte_count ||
      sha256(transportBytes) !== plan.transport_sha256
    ) {
      refuse("POST_RUN_TRANSPORT_IDENTITY_REFUSED");
    }
  } finally {
    transportBytes.fill(0);
  }
}

async function preflight(options, binding, actionStarted, progress) {
  assertBeforeDeadline(
    actionStarted,
    PRE_FLIGHT_DEADLINE_SECONDS,
    "PREFLIGHT_DEADLINE_EXPIRED",
  );
  progress.highest = "PREFLIGHT_DEADLINE_ACCEPTED";
  const planBytes = await readBoundedRegularFile(
    binding.exactPlanPath,
    MAX_PLAN_BYTES,
    "PLAN_READ_REFUSED",
  );
  let plan;
  try {
    if (sha256(planBytes) !== options.planSha256) {
      refuse("PLAN_SHA256_REFUSED");
    }
    plan = parseCanonicalPlan(planBytes);
  } finally {
    planBytes.fill(0);
  }
  assertPlan(plan, binding, options);
  progress.highest = "PLAN_ACCEPTED";
  const entryBytes = await readExistingZeroByteRegularFile(
    ENTRY_PATH,
    "ENTRY_IDENTITY_REFUSED",
  );
  try {
    if (
      entryBytes.length !== plan.entry_byte_count ||
      sha256(entryBytes) !== plan.entry_sha256
    ) {
      refuse("ENTRY_IDENTITY_REFUSED");
    }
  } finally {
    entryBytes.fill(0);
  }
  progress.highest = "ENTRY_IDENTITY_ACCEPTED";
  const transportBytes = await readBoundedRegularFile(
    TRANSPORT_PATH,
    MAX_IMPLEMENTATION_BYTES,
    "TRANSPORT_IDENTITY_REFUSED",
  );
  try {
    if (
      transportBytes.length !== plan.transport_byte_count ||
      sha256(transportBytes) !== plan.transport_sha256
    ) {
      refuse("TRANSPORT_IDENTITY_REFUSED");
    }
  } finally {
    transportBytes.fill(0);
  }
  progress.highest = "IMPLEMENTATION_IDENTITIES_ACCEPTED";
  assertBeforeDeadline(
    actionStarted,
    PRE_FLIGHT_DEADLINE_SECONDS,
    "PREFLIGHT_DEADLINE_EXPIRED",
  );
  await proveActionNamespaceAbsent(binding);
  progress.namespaceState = "ABSENCE_PROVED";
  progress.highest = "ACTION_NAMESPACE_ABSENCE_PROVED";
  return plan;
}

export async function runRule207SeventeenNameSuppliedEnvironmentProbe(options) {
  const progress = {
    highest: "TRANSPORT_ENTERED",
    namespaceState: "NOT_CONTACTED",
  };
  let actionStarted;
  let binding;
  try {
    actionStarted = performance.now();
    if (!Number.isFinite(actionStarted) || actionStarted < 0) {
      refuse("MONOTONIC_CLOCK_REFUSED");
    }
    progress.highest = "CLOCK_ACCEPTED";
    consumeOnceGuard();
    progress.highest = "ONCE_GUARD_CONSUMED";
    assertPlatformAndImportContract();
    progress.highest = "RUNTIME_AND_IMPORT_ACCEPTED";
    assertOptions(options);
    progress.highest = "OPTIONS_ACCEPTED";
    binding = deriveBinding(options);
    progress.highest = "ACTION_BINDING_DERIVED";
    const plan = await preflight(options, binding, actionStarted, progress);
    progress.highest = "PREFLIGHT_ACCEPTED";

    progress.namespaceState = "CONTACT_STARTED";
    await createActionNamespace(binding);
    progress.namespaceState = "ACTION_ROOT_CREATED";
    progress.highest = "ACTION_NAMESPACE_CREATED";
    const processState = await runHost(plan, options, actionStarted);
    progress.highest = "HOST_ATTEMPT_COMPLETED";
    let postRunIdentityAccepted = false;
    try {
      await reverifyBoundIdentities(plan, options, binding);
      postRunIdentityAccepted = true;
    } catch {
      postRunIdentityAccepted = false;
    }
    progress.highest = "POST_RUN_IDENTITIES_OBSERVED";
    const tempRootEmpty = await isTempRootEmpty(binding);
    const observation = classifyObservation(
      processState,
      tempRootEmpty,
      postRunIdentityAccepted,
    );
    const terminal = buildTerminal(
      options,
      processState,
      observation,
      tempRootEmpty,
      postRunIdentityAccepted,
    );
    const terminalIdentity = await publishTerminal(terminal, binding);
    progress.highest = "TERMINAL_READBACK_ACCEPTED";
    if (!processState.closeObserved) {
      refuse("HOST_LIFECYCLE_UNPROVED_AFTER_TERMINAL");
    }
    return makeResult(terminal, terminalIdentity);
  } catch (error) {
    const refusal = normalizeRefusal(error, "TRANSPORT_PREFLIGHT_REFUSED");
    if (progress.namespaceState === "NOT_CONTACTED" && binding !== undefined) {
      return makePreflightReceipt(
        options,
        progress.highest,
        refusal.code,
        progress.namespaceState,
      );
    }
    throw refusal;
  }
}
