/**
 * MRIE Phase 3D CPython trust-anchor supply bootstrap transport.
 *
 * DORMANT STATIC SOURCE ONLY. Importing this module does not launch anything.
 * A later, separately authorized action must call runBootstrapTransport() with
 * the exact accepted transport identity. This source is deliberately an:
 *
 *   UNAUTHENTICATED_BOOTSTRAP_ORCHESTRATION_ASSUMPTION
 *   NOT_ACCEPTED_SUPERVISOR
 *   NOT_INDEPENDENT_EVIDENCE_SOURCE
 *
 * It does not authenticate Node, its caller, Windows PowerShell, the Windows
 * loader, CLR/.NET, or the PowerShell startup closure. It supplies only a
 * bounded, no-shell, absolute-application launch mechanism whose evidence is
 * self-reported and subject to later independent review.
 */

import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import {
  lstat,
  mkdir,
  open,
  realpath,
  rename,
} from "node:fs/promises";
import path from "node:path";
import { performance } from "node:perf_hooks";
import { fileURLToPath } from "node:url";

const PROJECT_ROOT = "C:\\Projects\\Market Rotation Intelligence Engine";
const POWERSHELL_HOST =
  "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe";
const ENTRYPOINT = path.win32.join(
  PROJECT_ROOT,
  "scripts",
  "phase3d_cpython_supply_bootstrap.ps1",
);
const EXPECTED_TRANSPORT_SOURCE = path.win32.join(
  PROJECT_ROOT,
  "scripts",
  "phase3d_cpython_supply_bootstrap_transport.mjs",
);
const TRANSPORT_SOURCE_URL = new URL(import.meta.url);
const TRANSPORT_SOURCE_URL_DECORATED =
  TRANSPORT_SOURCE_URL.search !== "" || TRANSPORT_SOURCE_URL.hash !== "";
const TRANSPORT_SOURCE = fileURLToPath(TRANSPORT_SOURCE_URL);

// Replaced only after the public entry point reaches its final reviewed bytes.
const EXPECTED_ENTRYPOINT_SHA256 =
  "BD82A67E5FE9EE264DB54C8974B9F064C340AC55A4213E89EC09EDE6184D568F";

const NAMESPACE_ROOT = path.win32.join(
  PROJECT_ROOT,
  "reports",
  "phase3d-cpython-supply-bootstrap",
);
const PLANS_ROOT = path.win32.join(NAMESPACE_ROOT, "plans");
const ACTIONS_ROOT = path.win32.join(NAMESPACE_ROOT, "actions");
const AMBIGUOUS_HOST_TERMINATION_LATCH = path.win32.join(
  NAMESPACE_ROOT,
  "ambiguous-host-termination-latch.json",
);
const HOST_IN_FLIGHT_MARKER = path.win32.join(
  NAMESPACE_ROOT,
  "host-in-flight.json",
);

// One process can represent only one separately presented action. The
// process-global closure prevents a query/fragment import from obtaining a
// fresh module-local latch. A malformed pre-existing global refuses closed.
const TRANSPORT_GLOBAL_INVOCATION_KEY = Symbol.for(
  "mrie.phase3d.cpython-supply-bootstrap.transport-invocation.v1",
);
const TRANSPORT_GLOBAL_INVOCATION_SCHEMA =
  "mrie.phase3d_cpython_supply_bootstrap_transport_invocation.v1";
const existingTransportGlobalInvocationState =
  globalThis[TRANSPORT_GLOBAL_INVOCATION_KEY];
let transportGlobalInvocationState;
if (existingTransportGlobalInvocationState === undefined) {
  let processInvocationConsumed = false;
  transportGlobalInvocationState = Object.freeze({
    consume() {
      if (processInvocationConsumed) {
        return false;
      }
      processInvocationConsumed = true;
      return true;
    },
    schema: TRANSPORT_GLOBAL_INVOCATION_SCHEMA,
  });
  Object.defineProperty(globalThis, TRANSPORT_GLOBAL_INVOCATION_KEY, {
    configurable: false,
    enumerable: false,
    value: transportGlobalInvocationState,
    writable: false,
  });
} else {
  // A second module instance (including a query/fragment import) and any
  // ambient pre-population are indistinguishable and both refuse closed.
  transportGlobalInvocationState = null;
}

// The module-local latch is retained as a second fail-closed guard.
let bootstrapTransportInvocationConsumed = false;

const WORK_DEADLINE_SECONDS = 3_300;
const RECOVERY_FINALIZATION_DEADLINE_SECONDS = 3_600;
const MUTATION_ADMISSION_FLOOR_SECONDS = 300;
const HOST_HARD_TERMINATION_SECONDS = 3_900;
const TERMINATION_OBSERVATION_SECONDS = 30;
const PRESPAWN_DEADLINE_SECONDS = 300;
const ENTRY_CLOCK_MARKER_DEADLINE_SECONDS = 30;
const ENTRY_CLOCK_ACCEPTANCE_DEADLINE_SECONDS = 30;
const TRANSPORT_ACTION_DEADLINE_SECONDS = 4_500;
const TRANSPORT_FINALIZATION_RESERVE_SECONDS =
  TRANSPORT_ACTION_DEADLINE_SECONDS -
  PRESPAWN_DEADLINE_SECONDS -
  HOST_HARD_TERMINATION_SECONDS -
  TERMINATION_OBSERVATION_SECONDS;
const MAX_STDOUT_BYTES = 1_048_576;
const MAX_STDERR_BYTES = 1_048_576;
const MAX_PLAN_BYTES = 1_048_576;
const MAX_SCRIPT_BYTES = 4_194_304;
const MAX_TRANSPORT_BYTES = 2_097_152;
const MAX_TERMINAL_BYTES = 4_194_304;
const MAX_INNER_ACTIVATION_TERMINAL_BYTES = 67_108_864;

const MODES = new Map([
  ["SYNTHETIC_REHEARSAL", "synthetic-rehearsal"],
  ["PREACTIVATION_SUPPLY", "preactivation-supply"],
  ["CANONICAL_ACTIVATION", "canonical-activation"],
]);

const PLAN_SCHEMAS = new Map([
  ["SYNTHETIC_REHEARSAL", "mrie.phase3d_cpython_supply_plan.v1"],
  ["PREACTIVATION_SUPPLY", "mrie.phase3d_cpython_supply_plan.v1"],
  ["CANONICAL_ACTIVATION", "mrie.phase3d_cpython_activation_plan.v1"],
]);

let activeTransportActionDeadlineMilliseconds = null;

function assertTransportActionDeadline(stage) {
  if (
    activeTransportActionDeadlineMilliseconds !== null &&
    performance.now() >= activeTransportActionDeadlineMilliseconds
  ) {
    throw refuse(
      "TRANSPORT_ACTION_DEADLINE_EXPIRED",
      `the fixed whole-action deadline expired at ${stage}`,
    );
  }
}

const RESULT_DISCLOSURES = Object.freeze({
  bootstrap_host_identity: "UNAUTHENTICATED_PRETRUST_BOOTSTRAP_ASSUMPTION",
  bootstrap_host_startup_closure: "UNATTESTED_TRUSTED_HOST_ASSUMPTION",
  bootstrap_launch_transport: "UNATTESTED",
  child_process_absence: "NOT_INDEPENDENTLY_PROVED",
  child_process_creation: "PROHIBITED",
  clean_environment_proof: false,
  execution_policy_scope: "PROCESS_ONLY",
  filesystem_access_evidence: "INCOMPLETE__APPLICATION_DECLARED_ONLY",
  filesystem_containment: "NOT_PROVIDED",
  hermeticity: false,
  identity_assurance: "NOT_SEALED__DRIFT_DETECTION_ONLY",
  network_egress_protection: false,
  os_loader_closure: "UNATTESTED_TRUSTED_HOST_ASSUMPTION",
  outer_bootstrap_process_containment: "NOT_PROVIDED",
  outside_root_loader_contact_extent: "NOT_INDEPENDENTLY_PROVED",
  persistent_execution_policy_mutation: false,
  process_tree_proof: "NOT_INDEPENDENTLY_PROVIDED",
  same_account_concurrent_mutation_assumption:
    "ABSENT_DURING_GOVERNED_RUN",
  same_account_concurrent_mutation_protection: false,
  script_trust_basis: "EXACT_ACCEPTED_IN_ROOT_IDENTITY_NOT_EXECUTION_POLICY",
  synchronous_operation_preemption: false,
});

function refuse(code, detail) {
  const error = new Error(`${code}: ${detail}`);
  error.code = code;
  return error;
}

function boundedText(value, maximum = 1_024) {
  const text = String(value ?? "");
  return text.length <= maximum ? text : `${text.slice(0, maximum)}[TRUNCATED]`;
}

function requireUpperSha256(value, field) {
  if (typeof value !== "string" || !/^[0-9A-F]{64}$/.test(value)) {
    throw refuse("INVALID_SHA256", `${field} must be 64 uppercase hex characters`);
  }
  return value;
}

function requireActionId(value) {
  if (
    typeof value !== "string" ||
    !/^[A-Z0-9][A-Z0-9_-]{7,39}$/.test(value)
  ) {
    throw refuse("INVALID_ACTION_ID", "ActionId violates the frozen grammar");
  }
  return value;
}

function requireAttemptCount(value) {
  if (!Number.isSafeInteger(value) || value < 1 || value > 999_999) {
    throw refuse(
      "INVALID_ATTEMPT_COUNT",
      "attemptCount must be an exact integer from 1 through 999999",
    );
  }
  return value;
}

function requireExactKeys(object, expectedKeys, label) {
  if (object === null || typeof object !== "object" || Array.isArray(object)) {
    throw refuse("INVALID_OBJECT", `${label} must be an object`);
  }
  const actual = Object.keys(object).sort();
  const expected = [...expectedKeys].sort();
  if (
    actual.length !== expected.length ||
    actual.some((key, index) => key !== expected[index])
  ) {
    throw refuse(
      "UNEXPECTED_ARGUMENT",
      `${label} keys differ from the frozen contract`,
    );
  }
}

function normalizeWindowsPath(value) {
  if (typeof value !== "string" || value.length === 0) {
    throw refuse("INVALID_PATH", "path must be a non-empty string");
  }
  return path.win32.normalize(value);
}

function equalPath(left, right) {
  return (
    normalizeWindowsPath(left).toUpperCase() ===
    normalizeWindowsPath(right).toUpperCase()
  );
}

function requireRootDescendant(candidate, { allowRoot = false } = {}) {
  const normalized = normalizeWindowsPath(candidate);
  const root = normalizeWindowsPath(PROJECT_ROOT);
  const relative = path.win32.relative(root, normalized);
  if (relative === "") {
    if (!allowRoot) {
      throw refuse("ROOT_PATH_REFUSED", "the project root is not a leaf path");
    }
    return normalized;
  }
  if (
    relative === ".." ||
    relative.startsWith(`..${path.win32.sep}`) ||
    path.win32.isAbsolute(relative)
  ) {
    throw refuse("PATH_ESCAPE", "path is not a project-root descendant");
  }
  return normalized;
}

async function sha256Bytes(bytes) {
  return createHash("sha256").update(bytes).digest("hex").toUpperCase();
}

async function readBoundedFile(filePath, maximumBytes, label) {
  assertTransportActionDeadline(`${label}:before-direct-path`);
  const directPath = await assertExistingDirectPath(filePath, "file");
  assertTransportActionDeadline(`${label}:before-open`);
  const handle = await open(directPath, "r");
  try {
    assertTransportActionDeadline(`${label}:before-stat`);
    const before = await handle.stat();
    assertTransportActionDeadline(`${label}:after-stat`);
    if (!before.isFile() || before.size < 0 || before.size > maximumBytes) {
      throw refuse("FILE_BOUND_REFUSED", `${label} violates its byte bound`);
    }
    const bytes = Buffer.alloc(before.size);
    let offset = 0;
    while (offset < bytes.length) {
      assertTransportActionDeadline(`${label}:before-read`);
      const read = await handle.read(bytes, offset, bytes.length - offset, offset);
      assertTransportActionDeadline(`${label}:after-read`);
      if (read.bytesRead === 0) {
        throw refuse("FILE_DRIFT", `${label} became shorter during read`);
      }
      offset += read.bytesRead;
    }
    const probe = Buffer.alloc(1);
    assertTransportActionDeadline(`${label}:before-growth-probe`);
    const beyond = await handle.read(probe, 0, 1, bytes.length);
    const after = await handle.stat();
    assertTransportActionDeadline(`${label}:after-growth-probe`);
    if (
      beyond.bytesRead !== 0 ||
      after.size !== before.size ||
      after.size !== bytes.length
    ) {
      throw refuse("FILE_DRIFT", `${label} size changed during read`);
    }
    return { bytes, sha256: await sha256Bytes(bytes), size: bytes.length };
  } finally {
    await handle.close().catch(() => undefined);
    assertTransportActionDeadline(`${label}:after-close`);
  }
}

async function assertExistingDirectPath(candidate, expectedKind) {
  assertTransportActionDeadline("direct-path:before-root-realpath");
  const normalized = requireRootDescendant(candidate, {
    allowRoot: equalPath(candidate, PROJECT_ROOT),
  });
  const rootReal = await realpath(PROJECT_ROOT);
  assertTransportActionDeadline("direct-path:after-root-realpath");
  if (!equalPath(rootReal, PROJECT_ROOT)) {
    throw refuse("PROJECT_ROOT_ALIAS", "project root canonicalization drifted");
  }

  const relative = path.win32.relative(PROJECT_ROOT, normalized);
  const parts = relative === "" ? [] : relative.split(path.win32.sep);
  let current = PROJECT_ROOT;
  for (const part of parts) {
    assertTransportActionDeadline("direct-path:before-component-check");
    current = path.win32.join(current, part);
    const metadata = await lstat(current);
    if (metadata.isSymbolicLink()) {
      throw refuse("REPARSE_PATH_REFUSED", "a governed path is symbolic/reparse-like");
    }
    const currentReal = await realpath(current);
    assertTransportActionDeadline("direct-path:after-component-check");
    if (!equalPath(currentReal, current)) {
      throw refuse("PATH_ALIAS_REFUSED", "a governed path canonicalizes elsewhere");
    }
  }

  const leaf = await lstat(normalized);
  assertTransportActionDeadline("direct-path:after-leaf-check");
  if (leaf.isSymbolicLink()) {
    throw refuse("REPARSE_PATH_REFUSED", "leaf is symbolic/reparse-like");
  }
  if (expectedKind === "file" && !leaf.isFile()) {
    throw refuse("EXPECTED_FILE", "governed leaf is not a regular file");
  }
  if (expectedKind === "file" && leaf.nlink !== 1) {
    throw refuse("MULTILINK_FILE_REFUSED", "governed file link count is not one");
  }
  if (expectedKind === "directory" && !leaf.isDirectory()) {
    throw refuse("EXPECTED_DIRECTORY", "governed leaf is not a directory");
  }
  return normalized;
}

async function ensureFixedDirectory(directoryPath) {
  const normalized = requireRootDescendant(directoryPath);
  assertTransportActionDeadline("ensure-directory:before-create");
  try {
    await mkdir(normalized, { recursive: false });
  } catch (error) {
    if (error?.code !== "EEXIST") {
      throw error;
    }
  }
  assertTransportActionDeadline("ensure-directory:after-create");
  await assertExistingDirectPath(normalized, "directory");
  return normalized;
}

async function createActionDirectories(modeSlug, actionId, attemptCount) {
  const fixedAncestors = [
    path.win32.join(PROJECT_ROOT, "reports"),
    NAMESPACE_ROOT,
    ACTIONS_ROOT,
    path.win32.join(ACTIONS_ROOT, modeSlug),
    path.win32.join(ACTIONS_ROOT, modeSlug, actionId),
  ];
  for (const directory of fixedAncestors) {
    await ensureFixedDirectory(directory);
  }

  const attemptName = `attempt-${String(attemptCount).padStart(6, "0")}`;
  const actionRoot = path.win32.join(
    ACTIONS_ROOT,
    modeSlug,
    actionId,
    attemptName,
  );
  try {
    assertTransportActionDeadline("action-root:before-create");
    await mkdir(actionRoot, { recursive: false });
  } catch (error) {
    if (error?.code === "EEXIST") {
      throw refuse("ACTION_ROOT_COLLISION", "action root must be create-once");
    }
    throw error;
  }
  assertTransportActionDeadline("action-root:after-create");
  await assertExistingDirectPath(actionRoot, "directory");

  const paths = {
    actionRoot,
    captureRoot: path.win32.join(actionRoot, "capture"),
    evidenceRoot: path.win32.join(actionRoot, "evidence"),
    tempRoot: path.win32.join(actionRoot, "temp"),
  };
  for (const leaf of [paths.captureRoot, paths.evidenceRoot, paths.tempRoot]) {
    assertTransportActionDeadline("action-leaf:before-create");
    await mkdir(leaf, { recursive: false });
    assertTransportActionDeadline("action-leaf:after-create");
    await assertExistingDirectPath(leaf, "directory");
  }
  return paths;
}

function canonicalJson(value, depth = 0) {
  if (depth > 32) {
    throw refuse("CANONICAL_JSON_DEPTH_LIMIT", "canonical JSON depth exceeds 32");
  }
  if (value === null) {
    return "null";
  }
  if (typeof value === "string") {
    let encoded = '"';
    for (let index = 0; index < value.length; index += 1) {
      const codeUnit = value.charCodeAt(index);
      if (codeUnit === 8) {
        encoded += "\\b";
      } else if (codeUnit === 9) {
        encoded += "\\t";
      } else if (codeUnit === 10) {
        encoded += "\\n";
      } else if (codeUnit === 12) {
        encoded += "\\f";
      } else if (codeUnit === 13) {
        encoded += "\\r";
      } else if (codeUnit === 34) {
        encoded += '\\"';
      } else if (codeUnit === 92) {
        encoded += "\\\\";
      } else if (codeUnit < 32 || codeUnit > 126) {
        encoded += `\\u${codeUnit.toString(16).padStart(4, "0")}`;
      } else {
        encoded += String.fromCharCode(codeUnit);
      }
    }
    return `${encoded}"`;
  }
  if (typeof value === "boolean") {
    return value ? "true" : "false";
  }
  if (typeof value === "number") {
    if (!Number.isSafeInteger(value)) {
      throw refuse("NON_INTEGER_JSON", "terminal JSON permits exact integers only");
    }
    return String(value);
  }
  if (Array.isArray(value)) {
    return `[${value.map((item) => canonicalJson(item, depth + 1)).join(",")}]`;
  }
  if (typeof value === "object") {
    const keys = Object.keys(value).sort();
    return `{${keys
      .map(
        (key) =>
          `${canonicalJson(key, depth + 1)}:${canonicalJson(value[key], depth + 1)}`,
      )
      .join(",")}}`;
  }
  throw refuse("UNSUPPORTED_JSON_VALUE", "terminal value is not canonicalizable");
}

async function assertNoAmbiguousHostTerminationLatch() {
  try {
    await lstat(AMBIGUOUS_HOST_TERMINATION_LATCH);
  } catch (error) {
    if (error?.code === "ENOENT") {
      return;
    }
    throw error;
  }
  await assertExistingDirectPath(AMBIGUOUS_HOST_TERMINATION_LATCH, "file");
  throw refuse(
    "AMBIGUOUS_HOST_TERMINATION_LATCH_PRESENT",
    "a prior bootstrap host was not observed to terminate; all later transport actions are refused",
  );
}

async function assertNoHostInFlightMarker() {
  try {
    await lstat(HOST_IN_FLIGHT_MARKER);
  } catch (error) {
    if (error?.code === "ENOENT") {
      return;
    }
    throw error;
  }
  await assertExistingDirectPath(HOST_IN_FLIGHT_MARKER, "file");
  throw refuse(
    "HOST_IN_FLIGHT_MARKER_PRESENT",
    "a prior transport did not durably retire its pre-spawn host marker; all later transport actions are refused",
  );
}

async function publishHostInFlightMarker(binding) {
  return writeCreateOnceAndReadBack(HOST_IN_FLIGHT_MARKER, {
    action_id: binding.actionId,
    attempt_count: binding.attemptCount,
    entrypoint_sha256: binding.entrypointSha256,
    mode: binding.mode,
    plan_sha256: binding.planSha256,
    schema_version: "mrie.phase3d.cpython-supply-bootstrap-host-in-flight.v1",
    status: "HOST_LAUNCH_IMMINENT_OR_IN_FLIGHT",
    transport_source_path: TRANSPORT_SOURCE,
    transport_source_sha256: binding.transportSourceSha256,
  });
}

async function waitForEntryClockMarker(
  markerPath,
  binding,
  markerDeadline,
  shouldCancel,
) {
  while (performance.now() < markerDeadline) {
    if (shouldCancel()) {
      return null;
    }
    assertTransportActionDeadline("entry-clock-marker:poll");
    let exists = false;
    try {
      await lstat(markerPath);
      exists = true;
    } catch (error) {
      if (error?.code !== "ENOENT") {
        throw error;
      }
    }
    if (exists) {
      try {
        const marker = await readBoundedFile(
          markerPath,
          MAX_TERMINAL_BYTES,
          "entry clock-start marker",
        );
        const parsed = JSON.parse(marker.bytes.toString("utf8"));
        requireExactKeys(
          parsed,
          [
            "action_id",
            "attempt_count",
            "entrypoint_sha256",
            "mode",
            "plan_sha256",
            "schema_version",
            "status",
            "stopwatch_elapsed_milliseconds",
            "stopwatch_semantics",
          ],
          "entry clock-start marker",
        );
        const canonicalBytes = Buffer.from(`${canonicalJson(parsed)}\n`, "utf8");
        if (!marker.bytes.equals(canonicalBytes)) {
          throw refuse(
            "ENTRY_CLOCK_MARKER_NOT_CANONICAL",
            "the entry clock-start marker is not exact canonical JSON",
          );
        }
        if (
          parsed.schema_version !==
            "mrie.phase3d.cpython-supply-bootstrap-clock-start.v1" ||
          parsed.status !== "ENTRY_CLOCK_STARTED" ||
          parsed.stopwatch_semantics !==
            "STOPWATCH_STARTED_BEFORE_MARKER_PUBLICATION" ||
          parsed.action_id !== binding.actionId ||
          parsed.attempt_count !== binding.attemptCount ||
          parsed.mode !== binding.mode ||
          parsed.plan_sha256 !== binding.planSha256 ||
          parsed.entrypoint_sha256 !== binding.entrypointSha256 ||
          !Number.isSafeInteger(parsed.stopwatch_elapsed_milliseconds) ||
          parsed.stopwatch_elapsed_milliseconds < 0 ||
          parsed.stopwatch_elapsed_milliseconds >
            ENTRY_CLOCK_MARKER_DEADLINE_SECONDS * 1_000
        ) {
          throw refuse(
            "ENTRY_CLOCK_MARKER_BINDING_MISMATCH",
            "the entry clock-start marker does not prove the exact action clock binding",
          );
        }
        return {
          bytes: marker.size,
          path: markerPath,
          sha256: marker.sha256,
          status: "ENTRY_CLOCK_STARTED_AND_OBSERVED_WITHIN_BOUND",
          stopwatchElapsedMilliseconds:
            parsed.stopwatch_elapsed_milliseconds,
        };
      } catch (error) {
        if (!["EACCES", "EBUSY", "ENOENT", "EPERM"].includes(error?.code)) {
          throw error;
        }
      }
    }
    const remaining = markerDeadline - performance.now();
    if (remaining > 0) {
      await new Promise((resolve) => setTimeout(resolve, Math.min(50, remaining)));
    }
  }
  throw refuse(
    "ENTRY_CLOCK_MARKER_DEADLINE_EXPIRED",
    "the entry point did not publish its exact clock-start marker within 30 seconds",
  );
}

async function retireHostInFlightMarker(markerIdentity, retiredPath) {
  try {
    await lstat(retiredPath);
    throw refuse(
      "HOST_MARKER_RETIREMENT_COLLISION",
      "the action-scoped retired host marker path already exists",
    );
  } catch (error) {
    if (error?.code !== "ENOENT") {
      throw error;
    }
  }
  assertTransportActionDeadline("host-marker:before-retirement");
  await rename(HOST_IN_FLIGHT_MARKER, retiredPath);
  assertTransportActionDeadline("host-marker:after-retirement");
  const retired = await readBoundedFile(
    retiredPath,
    MAX_TERMINAL_BYTES,
    "retired host-in-flight marker",
  );
  if (
    retired.sha256 !== markerIdentity.sha256 ||
    retired.size !== markerIdentity.size
  ) {
    throw refuse(
      "HOST_MARKER_RETIREMENT_IDENTITY_MISMATCH",
      "retired host marker differs from the durable pre-spawn marker",
    );
  }
  try {
    await lstat(HOST_IN_FLIGHT_MARKER);
    throw refuse(
      "HOST_MARKER_RETIREMENT_SOURCE_REMAINS",
      "global host-in-flight marker remained after atomic retirement",
    );
  } catch (error) {
    if (error?.code !== "ENOENT") {
      throw error;
    }
  }
  return {
    bytes: retired.size,
    path: retiredPath,
    sha256: retired.sha256,
    status: "HOST_TERMINATION_OBSERVED_AND_MARKER_RETIRED",
  };
}

async function publishAmbiguousHostTerminationLatch(binding, detail) {
  return writeCreateOnceAndReadBack(AMBIGUOUS_HOST_TERMINATION_LATCH, {
    action_id: binding.actionId,
    attempt_count: binding.attemptCount,
    completed_at_utc: new Date().toISOString(),
    error_detail: boundedText(detail),
    host_observed_termination: false,
    mode: binding.mode,
    schema_version:
      "mrie.phase3d.cpython-supply-bootstrap-ambiguous-host-termination.v1",
    status: "AMBIGUOUS_HOST_TERMINATION_LATCHED",
  });
}

async function writeCreateOnceAndReadBack(filePath, value) {
  assertTransportActionDeadline("create-once-record:before-canonicalization");
  requireRootDescendant(filePath);
  const bytes = Buffer.from(`${canonicalJson(value)}\n`, "utf8");
  const handle = await open(filePath, "wx");
  let closed = false;
  try {
    await handle.writeFile(bytes);
    assertTransportActionDeadline("create-once-record:after-write");
    await handle.sync();
    assertTransportActionDeadline("create-once-record:after-sync");
    await handle.close();
    closed = true;
  } finally {
    if (!closed) {
      await handle.close().catch(() => undefined);
    }
  }
  const readback = await readBoundedFile(
    filePath,
    MAX_TERMINAL_BYTES,
    "transport terminal readback",
  );
  if (!readback.bytes.equals(bytes)) {
    throw refuse("FINAL_READBACK_MISMATCH", "terminal bytes changed after publication");
  }
  assertTransportActionDeadline("create-once-record:after-final-readback");
  return readback;
}

async function stageAndAtomicallyPublishCreateOnce(
  pendingPath,
  finalPath,
  value,
  publicationDeadlineMilliseconds,
  label,
) {
  assertTransportActionDeadline(`${label}:before-canonicalization`);
  requireRootDescendant(pendingPath);
  requireRootDescendant(finalPath);
  if (equalPath(pendingPath, finalPath)) {
    throw refuse(
      "STAGED_PUBLICATION_PATH_COLLISION",
      `${label} pending and final paths must differ`,
    );
  }
  const bytes = Buffer.from(`${canonicalJson(value)}\n`, "utf8");
  if (bytes.length > MAX_TERMINAL_BYTES) {
    throw refuse(
      "STAGED_PUBLICATION_SIZE_LIMIT",
      `${label} exceeds its fixed byte bound`,
    );
  }
  const committedIdentity = Object.freeze({
    bytes,
    path: finalPath,
    sha256: await sha256Bytes(bytes),
    size: bytes.length,
  });
  assertTransportActionDeadline(`${label}:before-pending-create`);
  const handle = await open(pendingPath, "wx+");
  let closed = false;
  try {
    let offset = 0;
    while (offset < bytes.length) {
      const write = await handle.write(
        bytes,
        offset,
        bytes.length - offset,
        offset,
      );
      if (write.bytesWritten <= 0) {
        throw refuse(
          "STAGED_PUBLICATION_SHORT_WRITE",
          `${label} could not persist its complete staged record`,
        );
      }
      offset += write.bytesWritten;
    }
    await handle.sync();
    const before = await handle.stat();
    if (!before.isFile() || before.size !== bytes.length) {
      throw refuse(
        "STAGED_PUBLICATION_SIZE_MISMATCH",
        `${label} staged size changed before readback`,
      );
    }
    const readback = Buffer.alloc(bytes.length);
    let readOffset = 0;
    while (readOffset < readback.length) {
      const read = await handle.read(
        readback,
        readOffset,
        readback.length - readOffset,
        readOffset,
      );
      if (read.bytesRead <= 0) {
        throw refuse(
          "STAGED_PUBLICATION_SHORT_READ",
          `${label} staged readback ended early`,
        );
      }
      readOffset += read.bytesRead;
    }
    const probe = Buffer.alloc(1);
    const beyond = await handle.read(probe, 0, 1, readback.length);
    const after = await handle.stat();
    if (
      beyond.bytesRead !== 0 ||
      after.size !== before.size ||
      !readback.equals(bytes)
    ) {
      throw refuse(
        "STAGED_PUBLICATION_FINAL_READBACK_MISMATCH",
        `${label} staged bytes changed before atomic publication`,
      );
    }
    await handle.close();
    closed = true;
  } finally {
    if (!closed) {
      await handle.close().catch(() => undefined);
    }
  }

  try {
    await lstat(finalPath);
    throw refuse(
      "STAGED_PUBLICATION_DESTINATION_COLLISION",
      `${label} final path already exists`,
    );
  } catch (error) {
    if (error?.code !== "ENOENT") {
      throw error;
    }
  }
  assertTransportActionDeadline(`${label}:before-final-linearization`);
  if (performance.now() >= publicationDeadlineMilliseconds) {
    throw refuse(
      "STAGED_PUBLICATION_DEADLINE_EXPIRED",
      `${label} missed its fixed prepublication deadline`,
    );
  }
  await rename(pendingPath, finalPath);
  return committedIdentity;
}

function bindBoundedCapture(stream, fileHandle, maximumBytes, onOverflow) {
  let totalBytes = 0;
  let overflow = false;
  let captureFault = null;
  let finishPromise = null;
  let chain = Promise.resolve();
  let resolveCaptureFailure;
  const failure = new Promise((resolve) => {
    resolveCaptureFailure = resolve;
  });

  const signalCaptureFault = (error) => {
    if (captureFault !== null) {
      return;
    }
    captureFault =
      error instanceof Error
        ? error
        : refuse(
            "CAPTURE_ASYNC_FAILURE",
            boundedText(error, 512),
          );
    resolveCaptureFailure(captureFault);
  };

  const onStreamError = (error) => {
    signalCaptureFault(
      refuse(
        "CAPTURE_STREAM_ERROR",
        boundedText(error?.message ?? error, 512),
      ),
    );
  };

  const onData = (chunk) => {
    if (captureFault !== null) {
      return;
    }
    stream.pause();
    chain = chain
      .then(async () => {
        const bytes = Buffer.isBuffer(chunk) ? chunk : Buffer.from(chunk);
        const remaining = Math.max(0, maximumBytes - totalBytes);
        if (remaining > 0) {
          const accepted = bytes.subarray(0, remaining);
          let acceptedOffset = 0;
          while (acceptedOffset < accepted.length) {
            assertTransportActionDeadline("capture:before-write");
            const write = await fileHandle.write(
              accepted,
              acceptedOffset,
              accepted.length - acceptedOffset,
              null,
            );
            if (write.bytesWritten <= 0) {
              throw refuse(
                "CAPTURE_SHORT_WRITE",
                "bounded capture could not persist the complete retained slice",
              );
            }
            acceptedOffset += write.bytesWritten;
            totalBytes += write.bytesWritten;
            assertTransportActionDeadline("capture:after-write");
          }
        }
        if (bytes.length > remaining && !overflow) {
          overflow = true;
          onOverflow();
        }
      })
      .catch((error) => {
        // Attach the rejection handler in the same turn as the async write
        // chain. The outer lifecycle races this non-rejecting fault signal and
        // requests host termination before terminalization.
        signalCaptureFault(error);
      })
      .finally(() => {
        if (!stream.destroyed) {
          stream.resume();
        }
      });
  };
  stream.on("data", onData);
  stream.on("error", onStreamError);

  const finishCapture = async () => {
    stream.off("data", onData);
    stream.pause();
    let finalizationError = null;
    try {
      assertTransportActionDeadline("capture:before-finalization");
      await chain;
      if (captureFault !== null) {
        throw captureFault;
      }
      await fileHandle.sync();
      assertTransportActionDeadline("capture:after-sync");
    } catch (error) {
      finalizationError = error;
    }
    try {
      await fileHandle.close();
    } catch (error) {
      if (finalizationError === null) {
        finalizationError = error;
      }
    }
    if (finalizationError === null) {
      try {
        assertTransportActionDeadline("capture:after-close");
      } catch (error) {
        finalizationError = error;
      }
    }
    if (finalizationError !== null) {
      throw finalizationError;
    }
    return { bytes: totalBytes, overflow };
  };

  return {
    failure,
    finish() {
      if (finishPromise === null) {
        finishPromise = finishCapture();
      }
      return finishPromise;
    },
  };
}

function validateScriptTerminal(value, binding) {
  if (value === null || typeof value !== "object" || Array.isArray(value)) {
    throw refuse("INVALID_SCRIPT_TERMINAL", "script terminal is not an object");
  }
  if (
    value.schema_version !== "mrie.phase3d.cpython-supply-bootstrap-terminal.v1" ||
    value.action_id !== binding.actionId ||
    value.attempt_count !== binding.attemptCount ||
    value.mode !== binding.mode
  ) {
    throw refuse("SCRIPT_TERMINAL_BINDING_MISMATCH", "terminal binding is not exact");
  }
  const expectedStatuses =
    binding.mode === "CANONICAL_ACTIVATION"
      ? new Set([
          "CANONICAL_ACTIVATION_CANDIDATE",
          "CANONICAL_ACTIVATION_RECOVERY_ROLLBACK_CANDIDATE",
        ])
      : new Set([`${binding.mode}_CANDIDATE`]);
  if (!expectedStatuses.has(value.status)) {
    throw refuse("SCRIPT_TERMINAL_NOT_CANDIDATE", "script did not publish candidate status");
  }
  if (
    value.executor_result === null ||
    typeof value.executor_result !== "object" ||
    Array.isArray(value.executor_result) ||
    value.executor_result.status !== value.status
  ) {
    throw refuse(
      "SCRIPT_TERMINAL_EXECUTOR_RESULT_MISMATCH",
      "script status is not bound to the executor result",
    );
  }
  if (
    value.candidate_disposition !==
    "CPYTHON_TRUST_ANCHOR_SUPPLY_BOOTSTRAP_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED"
  ) {
    throw refuse(
      "SCRIPT_TERMINAL_ASSURANCE_MISMATCH",
      "script candidate disposition is missing or changed",
    );
  }
  if (
    value.disclosures === null ||
    typeof value.disclosures !== "object" ||
    Array.isArray(value.disclosures)
  ) {
    throw refuse(
      "SCRIPT_TERMINAL_DISCLOSURE_MISSING",
      "script reduced-assurance disclosures are missing",
    );
  }
  for (const [key, expected] of Object.entries(RESULT_DISCLOSURES)) {
    if (value.disclosures[key] !== expected) {
      throw refuse(
        "SCRIPT_TERMINAL_DISCLOSURE_MISMATCH",
        `script disclosure ${key} changed`,
      );
    }
  }
  return value;
}

function validateDurableActivationTerminal(value, binding) {
  if (value === null || typeof value !== "object" || Array.isArray(value)) {
    throw refuse("INVALID_ACTIVATION_TERMINAL", "activation terminal is not an object");
  }
  if (
    binding.mode !== "CANONICAL_ACTIVATION" ||
    value.schema_version !== "mrie.phase3d_cpython_activation_terminal.v1" ||
    value.action_id !== binding.actionId ||
    value.attempt_count !== binding.attemptCount ||
    value.mode !== binding.mode
  ) {
    throw refuse(
      "ACTIVATION_TERMINAL_BINDING_MISMATCH",
      "durable activation terminal binding is not exact",
    );
  }
  const normalCommit =
    value.activation_operation === "NORMAL_ACTIVATION" &&
    value.status === "CANONICAL_ACTIVATION_CANDIDATE" &&
    value.durable_activation_commit === true &&
    value.durable_recovery_rollback === false &&
    value.canonical_delta_count === 2 &&
    value.candidate_runtime_execution ===
      "CANDIDATE_RUNTIME_EXECUTION_PROHIBITED";
  const recoveryRollback =
    value.activation_operation === "RECOVERY_ONLY_RECONCILIATION" &&
    value.status === "CANONICAL_ACTIVATION_RECOVERY_ROLLBACK_CANDIDATE" &&
    value.durable_activation_commit === false &&
    value.durable_recovery_rollback === true &&
    value.canonical_delta_count === 0 &&
    value.recovery_only_no_normal_delta === true &&
    value.candidate_runtime_execution ===
      "CANDIDATE_RUNTIME_EXECUTION_PROHIBITED";
  if (!normalCommit && !recoveryRollback) {
    throw refuse(
      "ACTIVATION_TERMINAL_OUTCOME_MISMATCH",
      "activation terminal is neither an exact normal commit nor an exact recovery rollback",
    );
  }
  if (
    value.candidate_disposition !==
    "CPYTHON_TRUST_ANCHOR_SUPPLY_BOOTSTRAP_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED"
  ) {
    throw refuse(
      "ACTIVATION_TERMINAL_ASSURANCE_MISMATCH",
      "activation candidate disposition is missing or changed",
    );
  }
  for (const [key, expected] of Object.entries(RESULT_DISCLOSURES)) {
    if (value[key] !== expected) {
      throw refuse(
        "ACTIVATION_TERMINAL_DISCLOSURE_MISMATCH",
        `activation disclosure ${key} changed`,
      );
    }
  }
  return value;
}

/**
 * Launch the one accepted bootstrap host for one separately authorized action.
 *
 * The caller must pass only the exact accepted values. This function performs
 * no retry. A returned candidate is not acceptance, independent attestation,
 * Rule 2 evidence acceptance, or authority for a later action.
 */
export async function runBootstrapTransport(options) {
  if (transportGlobalInvocationState === null) {
    throw refuse(
      "TRANSPORT_PROCESS_LATCH_INVALID",
      "the process-global invocation latch was pre-populated or malformed",
    );
  }
  if (
    bootstrapTransportInvocationConsumed ||
    !transportGlobalInvocationState.consume()
  ) {
    throw refuse(
      "TRANSPORT_INVOCATION_ALREADY_CONSUMED",
      "one process may present exactly one bootstrap action",
    );
  }
  bootstrapTransportInvocationConsumed = true;

  if (
    TRANSPORT_SOURCE_URL_DECORATED ||
    TRANSPORT_SOURCE !== EXPECTED_TRANSPORT_SOURCE
  ) {
    throw refuse(
      "TRANSPORT_CANONICAL_SOURCE_PATH_REQUIRED",
      "the transport must be imported from its exact undecorated governed path",
    );
  }

  const actionAdmissionMilliseconds = performance.now();
  activeTransportActionDeadlineMilliseconds =
    actionAdmissionMilliseconds + TRANSPORT_ACTION_DEADLINE_SECONDS * 1_000;
  const preSpawnDeadlineMilliseconds =
    actionAdmissionMilliseconds + PRESPAWN_DEADLINE_SECONDS * 1_000;
  let hostHardTerminationDeadlineMilliseconds = null;
  assertTransportActionDeadline("action-admission");

  requireExactKeys(
    options,
    [
      "actionId",
      "attemptCount",
      "expectedTransportSha256",
      "mode",
      "planSha256",
    ],
    "transport options",
  );

  const mode = options.mode;
  const modeSlug = MODES.get(mode);
  if (modeSlug === undefined) {
    throw refuse("INVALID_MODE", "mode is not one of the three frozen modes");
  }
  const actionId = requireActionId(options.actionId);
  const attemptCount = requireAttemptCount(options.attemptCount);
  const expectedTransportSha256 = requireUpperSha256(
    options.expectedTransportSha256,
    "expectedTransportSha256",
  );
  const planSha256 = requireUpperSha256(options.planSha256, "planSha256");
  requireUpperSha256(EXPECTED_ENTRYPOINT_SHA256, "frozen entry-point identity");

  await assertExistingDirectPath(PROJECT_ROOT, "directory");
  await assertNoHostInFlightMarker();
  await assertNoAmbiguousHostTerminationLatch();
  const attemptName = `attempt-${String(attemptCount).padStart(6, "0")}`;
  const planPath = path.win32.join(
    PLANS_ROOT,
    modeSlug,
    actionId,
    `${attemptName}.plan.json`,
  );
  const paths = await createActionDirectories(modeSlug, actionId, attemptCount);
  assertTransportActionDeadline("action-directories-created");
  const stdoutPath = path.win32.join(paths.captureRoot, "stdout.bin");
  const stderrPath = path.win32.join(paths.captureRoot, "stderr.bin");
  const scriptTerminalPath = path.win32.join(
    paths.evidenceRoot,
    "bootstrap-terminal.json",
  );
  const transportTerminalPath = path.win32.join(
    paths.evidenceRoot,
    "transport-terminal.json",
  );
  const transportTerminalPendingPath = `${transportTerminalPath}.pending`;
  const activationTerminalPath = path.win32.join(
    paths.evidenceRoot,
    "activation-terminal.json",
  );
  const entryClockMarkerPath = path.win32.join(
    paths.evidenceRoot,
    "entry-clock-started.json",
  );
  const entryClockAcceptancePath = path.win32.join(
    paths.evidenceRoot,
    "entry-clock-accepted.json",
  );
  const entryClockAcceptancePendingPath = `${entryClockAcceptancePath}.pending`;
  const retiredHostInFlightPath = path.win32.join(
    paths.evidenceRoot,
    "host-in-flight-retired.json",
  );

  let stdoutHandle;
  let stderrHandle;
  let child;
  let stdoutSink;
  let stderrSink;
  let captureOverflow = false;
  let hardTerminationExpired = false;
  let killRequested = false;
  let spawnError = null;
  let closeOutcome = null;
  let transportSource;
  let entrypointBefore;
  let plan;
  let childClosed = null;
  let terminationObservationExhausted = false;
  let transportTerminalPublished = false;
  let hostInFlightMarker = null;
  let retiredHostInFlightMarker = null;
  let entryClockMarker = null;
  let entryClockAcceptance = null;
  let entryClockMarkerError = null;
  let captureError = null;
  let entryClockMarkerPollingCancelled = false;

  const readDurableActivationOutcome = async () => {
    if (mode !== "CANONICAL_ACTIVATION") {
      return null;
    }
    const terminal = await readBoundedFile(
      activationTerminalPath,
      MAX_INNER_ACTIVATION_TERMINAL_BYTES,
      "durable activation terminal",
    );
    const parsed = JSON.parse(terminal.bytes.toString("utf8"));
    const canonicalBytes = Buffer.from(`${canonicalJson(parsed)}\n`, "utf8");
    if (!terminal.bytes.equals(canonicalBytes)) {
      throw refuse(
        "ACTIVATION_TERMINAL_NOT_CANONICAL",
        "activation terminal must use canonical JSON with exact integers",
      );
    }
    validateDurableActivationTerminal(parsed, { actionId, attemptCount, mode });
    return {
      activationOperation: parsed.activation_operation,
      bytes: terminal.size,
      durableActivationCommit: parsed.durable_activation_commit,
      durableRecoveryRollback: parsed.durable_recovery_rollback === true,
      path: activationTerminalPath,
      sha256: terminal.sha256,
      status: parsed.status,
    };
  };

  const publishFailure = async (code, detail, extra = {}) => {
    const record = {
      action_id: actionId,
      assurance: {
        classification: "UNAUTHENTICATED_BOOTSTRAP_ORCHESTRATION_ASSUMPTION",
        evidence_source: "NOT_INDEPENDENT_EVIDENCE_SOURCE",
        supervisor_status: "NOT_ACCEPTED_SUPERVISOR",
      },
      attempt_count: attemptCount,
      candidate_disposition:
        "CPYTHON_TRUST_ANCHOR_SUPPLY_BOOTSTRAP_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED",
      completed_at_utc: new Date().toISOString(),
      disclosures: RESULT_DISCLOSURES,
      error_code: code,
      error_detail: boundedText(detail),
      mode,
      schema_version: "mrie.phase3d.cpython-supply-bootstrap-transport.v1",
      status: "FAIL_CLOSED",
      transport_terminal_commit: {
        commit_semantics:
          "STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMIC_FINAL_PUBLICATION",
        final_path: transportTerminalPath,
        pending_path: transportTerminalPendingPath,
        synchronous_operation_preemption: false,
        terminal_commit_is_final_linearization: true,
      },
      ...extra,
    };
    return stageAndAtomicallyPublishCreateOnce(
      transportTerminalPendingPath,
      transportTerminalPath,
      record,
      activeTransportActionDeadlineMilliseconds,
      "transport failure terminal",
    );
  };

  try {
    transportSource = await readBoundedFile(
      TRANSPORT_SOURCE,
      MAX_TRANSPORT_BYTES,
      "transport source",
    );
    if (transportSource.sha256 !== expectedTransportSha256) {
      throw refuse("TRANSPORT_IDENTITY_DRIFT", "transport source identity changed");
    }
    entrypointBefore = await readBoundedFile(
      ENTRYPOINT,
      MAX_SCRIPT_BYTES,
      "bootstrap entry point",
    );
    if (entrypointBefore.sha256 !== EXPECTED_ENTRYPOINT_SHA256) {
      throw refuse(
        "ENTRYPOINT_IDENTITY_DRIFT",
        "public entry-point identity changed",
      );
    }

    plan = await readBoundedFile(planPath, MAX_PLAN_BYTES, "action plan");
    if (plan.sha256 !== planSha256) {
      throw refuse("PLAN_IDENTITY_DRIFT", "action plan identity changed");
    }
    let parsedPlan;
    try {
      parsedPlan = JSON.parse(plan.bytes.toString("utf8"));
    } catch {
      throw refuse("PLAN_JSON_INVALID", "action plan is not valid UTF-8 JSON");
    }
    if (
      parsedPlan?.schema_version !== PLAN_SCHEMAS.get(mode) ||
      parsedPlan?.mode !== mode ||
      parsedPlan?.action_id !== actionId ||
      parsedPlan?.attempt_count !== attemptCount
    ) {
      throw refuse("PLAN_BINDING_MISMATCH", "action plan binding is not exact");
    }
    const canonicalPlanBytes = Buffer.from(`${canonicalJson(parsedPlan)}\n`, "utf8");
    if (!plan.bytes.equals(canonicalPlanBytes)) {
      throw refuse(
        "PLAN_NOT_CANONICAL",
        "action plan must use exact canonical JSON with exact integers",
      );
    }
    assertTransportActionDeadline("plan-canonicalization-complete");

    assertTransportActionDeadline("capture:before-handle-open");
    stdoutHandle = await open(stdoutPath, "wx");
    stderrHandle = await open(stderrPath, "wx");
    assertTransportActionDeadline("capture:after-handle-open");

    const environment = Object.freeze({
      MRIE_BOOTSTRAP_ACTION_ID: actionId,
      MRIE_BOOTSTRAP_ATTEMPT_COUNT: String(attemptCount),
      MRIE_BOOTSTRAP_ENTRYPOINT_SHA256: entrypointBefore.sha256,
      MRIE_BOOTSTRAP_MODE: mode,
      MRIE_BOOTSTRAP_PLAN_SHA256: planSha256,
      MRIE_BOOTSTRAP_TRANSPORT_SHA256: expectedTransportSha256,
      PATHEXT: "",
      Path: "",
      PSModulePath: "",
      PSExecutionPolicyPreference: "Bypass",
      SystemRoot: "C:\\Windows",
      TEMP: paths.tempRoot,
      TMP: paths.tempRoot,
      WINDIR: "C:\\Windows",
    });
    const argv = Object.freeze([
      "-NoLogo",
      "-NoProfile",
      "-NonInteractive",
      "-ExecutionPolicy",
      "Bypass",
      "-File",
      ENTRYPOINT,
      "-Mode",
      mode,
      "-ActionId",
      actionId,
      "-AttemptCount",
      String(attemptCount),
      "-PlanSha256",
      planSha256,
    ]);

    if (performance.now() >= preSpawnDeadlineMilliseconds) {
      throw refuse(
        "PRESPAWN_DEADLINE_EXPIRED",
        "pre-spawn work exceeded the fixed 300-second allowance",
      );
    }
    for (const [collisionPath, collisionCode] of [
      [entryClockMarkerPath, "ENTRY_CLOCK_MARKER_COLLISION"],
      [entryClockAcceptancePendingPath, "ENTRY_CLOCK_ACCEPTANCE_PENDING_COLLISION"],
      [entryClockAcceptancePath, "ENTRY_CLOCK_ACCEPTANCE_COLLISION"],
      [transportTerminalPendingPath, "TRANSPORT_TERMINAL_PENDING_COLLISION"],
      [transportTerminalPath, "TRANSPORT_TERMINAL_COLLISION"],
    ]) {
      try {
        await lstat(collisionPath);
        throw refuse(
          collisionCode,
          "a create-once clock-handshake or terminal path already exists",
        );
      } catch (error) {
        if (error?.code !== "ENOENT") {
          throw error;
        }
      }
    }

    hostInFlightMarker = await publishHostInFlightMarker({
      actionId,
      attemptCount,
      entrypointSha256: entrypointBefore.sha256,
      mode,
      planSha256,
      transportSourceSha256: expectedTransportSha256,
    });

    const requestKill = () => {
      if (child !== undefined && !killRequested) {
        killRequested = true;
        try {
          child.kill();
        } catch {
          // The later terminal record reports that termination was uncertain.
        }
      }
    };

    if (performance.now() >= preSpawnDeadlineMilliseconds) {
      throw refuse(
        "PRESPAWN_DEADLINE_EXPIRED",
        "host-marker publication exhausted the fixed pre-spawn allowance",
      );
    }
    const hostLaunchCallMilliseconds = performance.now();
    hostHardTerminationDeadlineMilliseconds =
      hostLaunchCallMilliseconds + HOST_HARD_TERMINATION_SECONDS * 1_000;
    const entryClockMarkerDeadlineMilliseconds =
      hostLaunchCallMilliseconds + ENTRY_CLOCK_MARKER_DEADLINE_SECONDS * 1_000;
    const entryClockAcceptanceDeadlineMilliseconds =
      hostLaunchCallMilliseconds +
      ENTRY_CLOCK_ACCEPTANCE_DEADLINE_SECONDS * 1_000;
    child = spawn(POWERSHELL_HOST, argv, {
      cwd: PROJECT_ROOT,
      env: environment,
      shell: false,
      stdio: ["ignore", "pipe", "pipe"],
      windowsHide: true,
    });

    stdoutSink = bindBoundedCapture(
      child.stdout,
      stdoutHandle,
      MAX_STDOUT_BYTES,
      () => {
        // Continue draining and discarding beyond the retained bound so the
        // in-host recovery/finalization window is not interrupted by capture
        // overflow. Overflow still makes the action ineligible for success.
        captureOverflow = true;
      },
    );
    stderrSink = bindBoundedCapture(
      child.stderr,
      stderrHandle,
      MAX_STDERR_BYTES,
      () => {
        captureOverflow = true;
      },
    );
    const captureFailure = Promise.race([
      stdoutSink.failure,
      stderrSink.failure,
    ]).then((error) => ({ error, kind: "CAPTURE_ERROR" }));

    childClosed = new Promise((resolve) => {
      child.once("error", (error) => {
        spawnError = error;
      });
      child.once("close", (code, signal) => {
        resolve({ code, signal });
      });
    });
    const hardTerminationTimer = setTimeout(() => {
      hardTerminationExpired = true;
      requestKill();
    }, Math.max(0, hostHardTerminationDeadlineMilliseconds - performance.now()));
    const hostObservationDeadlineMilliseconds =
      hostHardTerminationDeadlineMilliseconds +
      TERMINATION_OBSERVATION_SECONDS * 1_000;
    let outerTimer;
    const outerTimeout = new Promise((resolve) => {
      outerTimer = setTimeout(
        () => resolve(null),
        Math.max(0, hostObservationDeadlineMilliseconds - performance.now()),
      );
    });
    const markerOutcome = await Promise.race([
      waitForEntryClockMarker(
        entryClockMarkerPath,
        {
          actionId,
          attemptCount,
          entrypointSha256: entrypointBefore.sha256,
          mode,
          planSha256,
        },
        entryClockMarkerDeadlineMilliseconds,
        () => entryClockMarkerPollingCancelled,
      ).then(
        (marker) => ({ kind: "MARKER", marker }),
        (error) => ({ error, kind: "ERROR" }),
      ),
      childClosed.then((outcome) => ({ kind: "CLOSED", outcome })),
      captureFailure,
    ]);
    if (markerOutcome.kind === "MARKER" && markerOutcome.marker !== null) {
      entryClockMarker = markerOutcome.marker;
      try {
        const prepublicationElapsedMilliseconds = Math.trunc(
          performance.now() - hostLaunchCallMilliseconds,
        );
        if (
          !Number.isSafeInteger(prepublicationElapsedMilliseconds) ||
          prepublicationElapsedMilliseconds < 0 ||
          prepublicationElapsedMilliseconds >
            ENTRY_CLOCK_ACCEPTANCE_DEADLINE_SECONDS * 1_000
        ) {
          throw refuse(
            "ENTRY_CLOCK_ACCEPTANCE_DEADLINE_EXPIRED",
            "the exact clock acceptance could not be admitted within 30 seconds of host launch",
          );
        }
        const acceptanceRecord = {
          ack_commit_is_final_linearization: true,
          ack_deadline_seconds: ENTRY_CLOCK_ACCEPTANCE_DEADLINE_SECONDS,
          action_id: actionId,
          attempt_count: attemptCount,
          commit_semantics:
            "STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMIC_FINAL_PUBLICATION",
          entry_clock_marker_byte_count: entryClockMarker.bytes,
          entry_clock_marker_path: entryClockMarker.path,
          entry_clock_marker_sha256: entryClockMarker.sha256,
          entrypoint_sha256: entrypointBefore.sha256,
          mode,
          plan_sha256: planSha256,
          staging_admission_elapsed_milliseconds:
            prepublicationElapsedMilliseconds,
          schema_version:
            "mrie.phase3d.cpython-supply-bootstrap-clock-accepted.v1",
          status: "ENTRY_CLOCK_ACCEPTED",
          stopwatch_semantics:
            "TRANSPORT_MONOTONIC_FROM_IMMEDIATELY_BEFORE_SPAWN",
          transport_source_sha256: expectedTransportSha256,
        };
        const accepted = await stageAndAtomicallyPublishCreateOnce(
          entryClockAcceptancePendingPath,
          entryClockAcceptancePath,
          acceptanceRecord,
          entryClockAcceptanceDeadlineMilliseconds,
          "entry clock acceptance",
        );
        entryClockAcceptance = Object.freeze({
          bytes: accepted.size,
          path: accepted.path,
          stagingAdmissionElapsedMilliseconds:
            prepublicationElapsedMilliseconds,
          sha256: accepted.sha256,
          status: "ENTRY_CLOCK_ACCEPTED_AND_ATOMICALLY_PUBLISHED",
        });
      } catch (error) {
        entryClockMarkerError = error;
        requestKill();
      }
    } else {
      entryClockMarkerPollingCancelled = true;
      if (markerOutcome.kind === "CLOSED") {
        closeOutcome = markerOutcome.outcome;
        entryClockMarkerError = refuse(
          "ENTRY_CLOCK_MARKER_MISSING_BEFORE_HOST_CLOSE",
          "the host closed before its exact clock-start marker was observed",
        );
      } else if (markerOutcome.kind === "CAPTURE_ERROR") {
        captureError = markerOutcome.error;
      } else {
        entryClockMarkerError = markerOutcome.error;
      }
      requestKill();
    }
    if (
      (entryClockMarkerError !== null || captureError !== null) &&
      closeOutcome === null
    ) {
      let clockFailureObservationTimer;
      const clockFailureObservationDeadlineMilliseconds = Math.min(
        performance.now() + TERMINATION_OBSERVATION_SECONDS * 1_000,
        hostObservationDeadlineMilliseconds,
      );
      const clockFailureObservationTimeout = new Promise((resolve) => {
        clockFailureObservationTimer = setTimeout(
          () => resolve(null),
          Math.max(
            0,
            clockFailureObservationDeadlineMilliseconds - performance.now(),
          ),
        );
      });
      closeOutcome = await Promise.race([
        childClosed,
        clockFailureObservationTimeout,
      ]);
      clearTimeout(clockFailureObservationTimer);
    } else if (closeOutcome === null) {
      const lifecycleOutcome = await Promise.race([
        childClosed.then((outcome) => ({ kind: "CLOSED", outcome })),
        outerTimeout.then(() => ({ kind: "TIMEOUT" })),
        captureFailure,
      ]);
      if (lifecycleOutcome.kind === "CLOSED") {
        closeOutcome = lifecycleOutcome.outcome;
      } else if (lifecycleOutcome.kind === "CAPTURE_ERROR") {
        captureError = lifecycleOutcome.error;
        requestKill();
        let captureFailureObservationTimer;
        const captureFailureObservationDeadlineMilliseconds = Math.min(
          performance.now() + TERMINATION_OBSERVATION_SECONDS * 1_000,
          hostObservationDeadlineMilliseconds,
        );
        const captureFailureObservationTimeout = new Promise((resolve) => {
          captureFailureObservationTimer = setTimeout(
            () => resolve(null),
            Math.max(
              0,
              captureFailureObservationDeadlineMilliseconds - performance.now(),
            ),
          );
        });
        closeOutcome = await Promise.race([
          childClosed,
          captureFailureObservationTimeout,
        ]);
        clearTimeout(captureFailureObservationTimer);
      }
    }
    entryClockMarkerPollingCancelled = true;
    clearTimeout(hardTerminationTimer);
    clearTimeout(outerTimer);
    assertTransportActionDeadline("host-close-observation");

    if (closeOutcome === null) {
      terminationObservationExhausted = true;
      throw refuse(
        entryClockMarkerError === null
          ? captureError === null
            ? "HOST_TERMINATION_UNOBSERVED"
            : "CAPTURE_FAILURE_HOST_TERMINATION_UNOBSERVED"
          : "CLOCK_HANDSHAKE_FAILURE_HOST_TERMINATION_UNOBSERVED",
        entryClockMarkerError === null
          ? captureError === null
            ? "the bootstrap host did not emit a close event within the fixed hard-termination observation window"
            : "the bootstrap host did not emit a close event within 30 seconds after the capture-failure kill request"
          : "the bootstrap host did not emit a close event within 30 seconds after the clock-handshake kill request",
      );
    }

    const stdoutResult = await stdoutSink.finish();
    const stderrResult = await stderrSink.finish();
    assertTransportActionDeadline("capture-finalization-complete");
    stdoutHandle = undefined;
    stderrHandle = undefined;
    captureOverflow =
      captureOverflow || stdoutResult.overflow || stderrResult.overflow;
    retiredHostInFlightMarker = await retireHostInFlightMarker(
      hostInFlightMarker,
      retiredHostInFlightPath,
    );
    if (entryClockMarkerError !== null) {
      throw entryClockMarkerError;
    }
    if (captureError !== null) {
      throw captureError;
    }

    const stdout = await readBoundedFile(
      stdoutPath,
      MAX_STDOUT_BYTES,
      "stdout capture",
    );
    const stderr = await readBoundedFile(
      stderrPath,
      MAX_STDERR_BYTES,
      "stderr capture",
    );
    const capturePersistedExact =
      stdout.size === stdoutResult.bytes && stderr.size === stderrResult.bytes;
    const transportSourceAfter = await readBoundedFile(
      TRANSPORT_SOURCE,
      MAX_TRANSPORT_BYTES,
      "transport source final identity",
    );
    const entrypointAfter = await readBoundedFile(
      ENTRYPOINT,
      MAX_SCRIPT_BYTES,
      "bootstrap entry point final identity",
    );
    const planAfter = await readBoundedFile(
      planPath,
      MAX_PLAN_BYTES,
      "action plan final identity",
    );

    let scriptTerminal = null;
    let scriptTerminalIdentity = null;
    let scriptTerminalError = null;
    try {
      const terminal = await readBoundedFile(
        scriptTerminalPath,
        MAX_TERMINAL_BYTES,
        "bootstrap terminal",
      );
      const parsed = JSON.parse(terminal.bytes.toString("utf8"));
      const canonicalBytes = Buffer.from(`${canonicalJson(parsed)}\n`, "utf8");
      if (!terminal.bytes.equals(canonicalBytes)) {
        throw refuse(
          "SCRIPT_TERMINAL_NOT_CANONICAL",
          "bootstrap terminal must use canonical JSON with exact integers",
        );
      }
      scriptTerminal = validateScriptTerminal(parsed, {
        actionId,
        attemptCount,
        mode,
      });
      scriptTerminalIdentity = {
        bytes: terminal.size,
        sha256: terminal.sha256,
      };
      assertTransportActionDeadline("bootstrap-terminal-validation-complete");
    } catch (error) {
      scriptTerminalError = boundedText(error?.message ?? error);
    }

    let durableActivationOutcome = null;
    let durableActivationOutcomeError = null;
    try {
      durableActivationOutcome = await readDurableActivationOutcome();
    } catch (error) {
      durableActivationOutcomeError = boundedText(error?.message ?? error);
    }

    const activationChainExact =
      mode !== "CANONICAL_ACTIVATION" ||
      (scriptTerminal !== null &&
        durableActivationOutcome !== null &&
        scriptTerminal.executor_result !== null &&
        typeof scriptTerminal.executor_result === "object" &&
        !Array.isArray(scriptTerminal.executor_result) &&
        scriptTerminal.executor_result.status === durableActivationOutcome.status &&
        scriptTerminal.status === durableActivationOutcome.status &&
        typeof scriptTerminal.executor_result.terminal_path === "string" &&
        typeof scriptTerminal.executor_result.terminal_sha256 === "string" &&
        Number.isSafeInteger(
          scriptTerminal.executor_result.terminal_byte_count,
        ) &&
        equalPath(
          scriptTerminal.executor_result.terminal_path,
          activationTerminalPath,
        ) &&
        scriptTerminal.executor_result.terminal_sha256 ===
          durableActivationOutcome.sha256 &&
        scriptTerminal.executor_result.terminal_byte_count ===
          durableActivationOutcome.bytes &&
        ((durableActivationOutcome.activationOperation === "NORMAL_ACTIVATION" &&
          scriptTerminal.executor_result.durable_activation_commit === true &&
          durableActivationOutcome.durableActivationCommit === true &&
          durableActivationOutcome.durableRecoveryRollback === false) ||
          (durableActivationOutcome.activationOperation ===
            "RECOVERY_ONLY_RECONCILIATION" &&
            scriptTerminal.executor_result.durable_activation_commit === false &&
            scriptTerminal.executor_result.durable_recovery_rollback === true &&
            durableActivationOutcome.durableActivationCommit === false &&
            durableActivationOutcome.durableRecoveryRollback === true)));

    const scriptClockEvidenceExact =
      scriptTerminal !== null &&
      entryClockMarker !== null &&
      entryClockAcceptance !== null &&
      scriptTerminal.entry_clock_marker !== null &&
      typeof scriptTerminal.entry_clock_marker === "object" &&
      !Array.isArray(scriptTerminal.entry_clock_marker) &&
      scriptTerminal.entry_clock_marker.bytes === entryClockMarker.bytes &&
      scriptTerminal.entry_clock_marker.path === entryClockMarker.path &&
      scriptTerminal.entry_clock_marker.sha256 === entryClockMarker.sha256 &&
      scriptTerminal.entry_clock_marker.status ===
        "STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMICALLY_PUBLISHED" &&
      scriptTerminal.entry_clock_acceptance !== null &&
      typeof scriptTerminal.entry_clock_acceptance === "object" &&
      !Array.isArray(scriptTerminal.entry_clock_acceptance) &&
      scriptTerminal.entry_clock_acceptance.bytes ===
        entryClockAcceptance.bytes &&
      scriptTerminal.entry_clock_acceptance.path ===
        entryClockAcceptance.path &&
      scriptTerminal.entry_clock_acceptance.pending_path ===
        entryClockAcceptancePendingPath &&
      scriptTerminal.entry_clock_acceptance.sha256 ===
        entryClockAcceptance.sha256 &&
      scriptTerminal.entry_clock_acceptance
        .staging_admission_elapsed_milliseconds ===
        entryClockAcceptance.stagingAdmissionElapsedMilliseconds &&
      scriptTerminal.entry_clock_acceptance.status ===
        "ENTRY_CLOCK_ACCEPTANCE_EXACTLY_VALIDATED";

    const terminalPrepublicationAdmissionElapsedMilliseconds = Math.trunc(
      performance.now() - actionAdmissionMilliseconds,
    );
    const actionDeadlineExpiredAtTerminalConstruction =
      performance.now() >= activeTransportActionDeadlineMilliseconds;
    const clockHandshakeExact =
      entryClockMarker !== null &&
      entryClockAcceptance !== null &&
      entryClockMarkerError === null;
    const complete =
      closeOutcome !== null &&
      closeOutcome.code === 0 &&
      closeOutcome.signal === null &&
      spawnError === null &&
      !hardTerminationExpired &&
      !actionDeadlineExpiredAtTerminalConstruction &&
      clockHandshakeExact &&
      scriptClockEvidenceExact &&
      !captureOverflow &&
      capturePersistedExact &&
      transportSourceAfter.sha256 === transportSource.sha256 &&
      entrypointAfter.sha256 === entrypointBefore.sha256 &&
      planAfter.sha256 === plan.sha256 &&
      scriptTerminal !== null &&
      activationChainExact;
    const postCommitFault = !complete && durableActivationOutcome !== null;
    const completeStatus =
      mode === "CANONICAL_ACTIVATION"
        ? durableActivationOutcome?.status
        : `${mode}_CANDIDATE`;
    const postCommitFaultStatus =
      durableActivationOutcome?.activationOperation ===
      "RECOVERY_ONLY_RECONCILIATION"
        ? "CANONICAL_ACTIVATION_RECOVERY_COMMITTED_POST_COMMIT_TRANSPORT_FAULT"
        : "CANONICAL_ACTIVATION_COMMITTED_POST_COMMIT_TRANSPORT_FAULT";

    const terminalRecord = {
      action_id: actionId,
      assurance: {
        classification: "UNAUTHENTICATED_BOOTSTRAP_ORCHESTRATION_ASSUMPTION",
        evidence_source: "NOT_INDEPENDENT_EVIDENCE_SOURCE",
        supervisor_status: "NOT_ACCEPTED_SUPERVISOR",
      },
      attempt_count: attemptCount,
      candidate_disposition:
        "CPYTHON_TRUST_ANCHOR_SUPPLY_BOOTSTRAP_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED",
      capture: {
        stderr_bytes: stderr.size,
        stderr_overflow: stderrResult.overflow,
        stderr_persisted_byte_count_exact:
          stderr.size === stderrResult.bytes,
        stderr_sha256: stderr.sha256,
        stdout_bytes: stdout.size,
        stdout_overflow: stdoutResult.overflow,
        stdout_persisted_byte_count_exact:
          stdout.size === stdoutResult.bytes,
        stdout_sha256: stdout.sha256,
      },
      completed_at_utc: new Date().toISOString(),
      deadline: {
        action_deadline_expired: actionDeadlineExpiredAtTerminalConstruction,
        action_deadline_seconds: TRANSPORT_ACTION_DEADLINE_SECONDS,
        entry_clock_acceptance_deadline_seconds:
          ENTRY_CLOCK_ACCEPTANCE_DEADLINE_SECONDS,
        entry_clock_marker_deadline_seconds:
          ENTRY_CLOCK_MARKER_DEADLINE_SECONDS,
        hard_termination_expired: hardTerminationExpired,
        host_hard_termination_seconds: HOST_HARD_TERMINATION_SECONDS,
        mutation_admission_floor_seconds: MUTATION_ADMISSION_FLOOR_SECONDS,
        prespawn_deadline_seconds: PRESPAWN_DEADLINE_SECONDS,
        recovery_finalization_deadline_seconds:
          RECOVERY_FINALIZATION_DEADLINE_SECONDS,
        terminal_prepublication_admission_elapsed_milliseconds:
          terminalPrepublicationAdmissionElapsedMilliseconds,
        termination_observation_seconds: TERMINATION_OBSERVATION_SECONDS,
        transport_finalization_reserve_seconds:
          TRANSPORT_FINALIZATION_RESERVE_SECONDS,
        work_deadline_seconds: WORK_DEADLINE_SECONDS,
      },
      disclosures: RESULT_DISCLOSURES,
      activation_chain_exact: activationChainExact,
      durable_activation_outcome: durableActivationOutcome,
      durable_activation_outcome_error: durableActivationOutcomeError,
      entry_clock_handshake: {
        acceptance: entryClockAcceptance,
        entry_consumption_exact: scriptClockEvidenceExact,
        marker: entryClockMarker,
        status: clockHandshakeExact && scriptClockEvidenceExact
          ? "EXACT_TWO_WAY_CLOCK_HANDSHAKE_COMMITTED"
          : "CLOCK_HANDSHAKE_NOT_PROVED",
      },
      entrypoint_sha256_after: entrypointAfter.sha256,
      entrypoint_sha256_before: entrypointBefore.sha256,
      host: {
        absolute_path: POWERSHELL_HOST,
        exit_code: closeOutcome?.code ?? null,
        observed_termination: closeOutcome !== null,
        signal: closeOutcome?.signal ?? null,
        spawn_error: spawnError === null ? null : boundedText(spawnError.message),
      },
      host_in_flight_marker_retired: retiredHostInFlightMarker,
      mode,
      plan_sha256_after: planAfter.sha256,
      plan_sha256_before: plan.sha256,
      post_commit_consistency: postCommitFault
        ? durableActivationOutcome?.activationOperation ===
          "RECOVERY_ONLY_RECONCILIATION"
          ? "FAULT_OR_UNCERTAIN__RECOVERY_ROLLBACK_NOT_RELABELED"
          : "FAULT_OR_UNCERTAIN__COMMIT_NOT_RELABELED"
        : complete
          ? "CONSISTENT_AT_FINAL_READBACK"
          : "NOT_APPLICABLE_OR_NOT_PROVED",
      schema_version: "mrie.phase3d.cpython-supply-bootstrap-transport.v1",
      script_terminal_error: scriptTerminalError,
      script_terminal_identity: scriptTerminalIdentity,
      status: complete
        ? completeStatus
        : postCommitFault
          ? postCommitFaultStatus
          : "FAIL_CLOSED",
      transport_source_sha256_after: transportSourceAfter.sha256,
      transport_source_sha256_before: transportSource.sha256,
      transport_terminal_commit: {
        commit_semantics:
          "STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMIC_FINAL_PUBLICATION",
        final_path: transportTerminalPath,
        pending_path: transportTerminalPendingPath,
        synchronous_operation_preemption: false,
        terminal_commit_is_final_linearization: true,
      },
    };
    const published = await stageAndAtomicallyPublishCreateOnce(
      transportTerminalPendingPath,
      transportTerminalPath,
      terminalRecord,
      activeTransportActionDeadlineMilliseconds,
      "transport terminal",
    );
    transportTerminalPublished = true;

    if (!complete) {
      throw refuse(
        postCommitFault
          ? "BOOTSTRAP_TRANSPORT_POST_COMMIT_FAULT"
          : "BOOTSTRAP_TRANSPORT_FAIL_CLOSED",
        postCommitFault
          ? `transport terminal ${published.sha256} preserves the durable activation commit and records a post-commit fault`
          : `transport terminal ${published.sha256} records a refusal`,
      );
    }

    const candidate = Object.freeze({
      actionId,
      attemptCount,
      candidateDisposition:
        "CPYTHON_TRUST_ANCHOR_SUPPLY_BOOTSTRAP_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED",
      mode,
      transportTerminalBytes: published.size,
      transportTerminalPath,
      transportTerminalSha256: published.sha256,
    });
    return candidate;
  } catch (error) {
    if (child !== undefined && closeOutcome === null) {
      try {
        child.kill();
      } catch {
        // Failure remains explicit; no containment assurance is claimed.
      }
      if (childClosed !== null && !terminationObservationExhausted) {
        let observationTimer;
        const boundedObservation = new Promise((resolve) => {
          observationTimer = setTimeout(
            () => resolve(null),
            TERMINATION_OBSERVATION_SECONDS * 1_000,
          );
        });
        closeOutcome = await Promise.race([childClosed, boundedObservation]);
        clearTimeout(observationTimer);
      }
    }
    if (child !== undefined && closeOutcome === null) {
      child.stdout?.destroy();
      child.stderr?.destroy();
      if (stdoutSink !== undefined && stdoutHandle !== undefined) {
        await stdoutSink.finish().catch(() => undefined);
        stdoutHandle = undefined;
      }
      if (stderrSink !== undefined && stderrHandle !== undefined) {
        await stderrSink.finish().catch(() => undefined);
        stderrHandle = undefined;
      }
      let latchIdentity = null;
      let latchError = null;
      try {
        latchIdentity = await publishAmbiguousHostTerminationLatch(
          { actionId, attemptCount, mode },
          error?.message ?? error,
        );
      } catch (latchFault) {
        latchError = boundedText(latchFault?.message ?? latchFault);
      }
      if (!transportTerminalPublished) {
        try {
          await publishFailure(
            "AMBIGUOUS_HOST_TERMINATION_LATCHED",
            error?.message ?? error,
            {
              ambiguous_host_termination_latch:
                latchIdentity === null
                  ? null
                  : {
                      bytes: latchIdentity.size,
                      path: AMBIGUOUS_HOST_TERMINATION_LATCH,
                      sha256: latchIdentity.sha256,
                    },
              ambiguous_host_termination_latch_error: latchError,
              host_in_flight_marker:
                hostInFlightMarker === null
                  ? null
                  : {
                      bytes: hostInFlightMarker.size,
                      path: HOST_IN_FLIGHT_MARKER,
                      sha256: hostInFlightMarker.sha256,
                      status: "RETAINED__HOST_TERMINATION_UNOBSERVED",
                    },
              host_observed_termination: false,
              status: "AMBIGUOUS_HOST_TERMINATION_LATCHED",
            },
          );
          transportTerminalPublished = true;
        } catch {
          // The global latch remains the durable refusal when publication of
          // the action-scoped terminal is missing or conflicting.
        }
      }
      throw refuse(
        "AMBIGUOUS_HOST_TERMINATION_LATCHED",
        latchIdentity === null
          ? `host termination was not observed and the durable latch could not be proved: ${latchError}`
          : `host termination was not observed; durable latch ${latchIdentity.sha256} blocks every later transport action`,
      );
    }
    if (stdoutHandle !== undefined) {
      await stdoutHandle.close().catch(() => undefined);
    }
    if (stderrHandle !== undefined) {
      await stderrHandle.close().catch(() => undefined);
    }
    let durableActivationOutcome = null;
    let durableActivationOutcomeError = null;
    try {
      durableActivationOutcome = await readDurableActivationOutcome();
    } catch (commitError) {
      durableActivationOutcomeError = boundedText(
        commitError?.message ?? commitError,
      );
    }
    try {
      if (!transportTerminalPublished) {
        await publishFailure(
          error?.code ?? "TRANSPORT_EXCEPTION",
          error?.message ?? error,
          {
            host_observed_termination: closeOutcome !== null,
            host_in_flight_marker:
              hostInFlightMarker === null
                ? null
                : retiredHostInFlightMarker === null
                  ? {
                      bytes: hostInFlightMarker.size,
                      path: HOST_IN_FLIGHT_MARKER,
                      sha256: hostInFlightMarker.sha256,
                      status: "RETAINED__FINALIZATION_INCOMPLETE",
                    }
                  : retiredHostInFlightMarker,
            durable_activation_outcome: durableActivationOutcome,
            durable_activation_outcome_error: durableActivationOutcomeError,
            post_commit_consistency:
              durableActivationOutcome === null
                ? "NOT_APPLICABLE_OR_NOT_PROVED"
                : durableActivationOutcome.activationOperation ===
                    "RECOVERY_ONLY_RECONCILIATION"
                  ? "FAULT_OR_UNCERTAIN__RECOVERY_ROLLBACK_NOT_RELABELED"
                  : "FAULT_OR_UNCERTAIN__COMMIT_NOT_RELABELED",
            status:
              durableActivationOutcome === null
                ? "FAIL_CLOSED"
                : durableActivationOutcome.activationOperation ===
                    "RECOVERY_ONLY_RECONCILIATION"
                  ? "CANONICAL_ACTIVATION_RECOVERY_COMMITTED_POST_COMMIT_TRANSPORT_FAULT"
                  : "CANONICAL_ACTIVATION_COMMITTED_POST_COMMIT_TRANSPORT_FAULT",
          },
        );
      }
    } catch {
      // A missing or conflicting terminal is itself a hard refusal.
    }
    throw error;
  }
}

export const bootstrapTransportContract = Object.freeze({
  actionNamespace: NAMESPACE_ROOT,
  ambiguousHostTerminationLatch: AMBIGUOUS_HOST_TERMINATION_LATCH,
  assurance:
    "UNAUTHENTICATED_BOOTSTRAP_ORCHESTRATION_ASSUMPTION / NOT_ACCEPTED_SUPERVISOR / NOT_INDEPENDENT_EVIDENCE_SOURCE",
  entrypoint: ENTRYPOINT,
  expectedTransportSource: EXPECTED_TRANSPORT_SOURCE,
  expectedEntrypointSha256: EXPECTED_ENTRYPOINT_SHA256,
  host: POWERSHELL_HOST,
  hostInFlightMarker: HOST_IN_FLIGHT_MARKER,
  hostArgumentsPrefix: Object.freeze([
    "-NoLogo",
    "-NoProfile",
    "-NonInteractive",
    "-ExecutionPolicy",
    "Bypass",
    "-File",
  ]),
  maxStderrBytes: MAX_STDERR_BYTES,
  maxStdoutBytes: MAX_STDOUT_BYTES,
  maxInnerActivationTerminalBytes: MAX_INNER_ACTIVATION_TERMINAL_BYTES,
  modes: Object.freeze([...MODES.keys()]),
  actionDeadlineSeconds: TRANSPORT_ACTION_DEADLINE_SECONDS,
  entryClockAcceptanceDeadlineSeconds:
    ENTRY_CLOCK_ACCEPTANCE_DEADLINE_SECONDS,
  entryClockMarkerDeadlineSeconds: ENTRY_CLOCK_MARKER_DEADLINE_SECONDS,
  hardTerminationSeconds: HOST_HARD_TERMINATION_SECONDS,
  mutationAdmissionFloorSeconds: MUTATION_ADMISSION_FLOOR_SECONDS,
  preSpawnDeadlineSeconds: PRESPAWN_DEADLINE_SECONDS,
  recoveryFinalizationDeadlineSeconds:
    RECOVERY_FINALIZATION_DEADLINE_SECONDS,
  terminationObservationSeconds: TERMINATION_OBSERVATION_SECONDS,
  terminalCommitSemantics:
    "STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMIC_FINAL_PUBLICATION",
  transportFinalizationReserveSeconds:
    TRANSPORT_FINALIZATION_RESERVE_SECONDS,
  transportInvocationSchema: TRANSPORT_GLOBAL_INVOCATION_SCHEMA,
  workDeadlineSeconds: WORK_DEADLINE_SECONDS,
});
