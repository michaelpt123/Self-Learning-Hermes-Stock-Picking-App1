/**
 * MRIE Phase 3D native-metadata-helper source-envelope transport.
 *
 * DORMANT STATIC SOURCE ONLY. Importing this module performs no action. A
 * later exact action accepted under Rule 8 or an effective Rule 10 grant
 * must call runNativeMetadataHelperSourceTransport() using the exact accepted bytes.
 *
 * This transport is deliberately an:
 *
 *   UNAUTHENTICATED_BOOTSTRAP_ORCHESTRATION_ASSUMPTION
 *   NOT_ACCEPTED_SUPERVISOR
 *   NOT_INDEPENDENT_EVIDENCE_SOURCE
 *
 * It launches exactly one absolute Windows PowerShell 5.1 host, without a
 * shell or PATH lookup, and never interprets or executes a helper payload.
 */

import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { link, lstat, mkdir, open, realpath, unlink } from "node:fs/promises";
import path from "node:path";
import { performance } from "node:perf_hooks";
import { fileURLToPath } from "node:url";

const PROJECT_ROOT = "C:\\Projects\\Market Rotation Intelligence Engine";
const POWERSHELL_HOST =
  "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe";
const ENTRYPOINT = path.win32.join(
  PROJECT_ROOT,
  "scripts",
  "phase3d_cpython_native_metadata_helper_source_entry.ps1",
);
const EXPECTED_TRANSPORT_SOURCE = path.win32.join(
  PROJECT_ROOT,
  "scripts",
  "phase3d_cpython_native_metadata_helper_source_transport.mjs",
);
const TRANSPORT_SOURCE_URL = new URL(import.meta.url);
const TRANSPORT_SOURCE_URL_DECORATED =
  TRANSPORT_SOURCE_URL.search !== "" || TRANSPORT_SOURCE_URL.hash !== "";
const TRANSPORT_SOURCE = fileURLToPath(TRANSPORT_SOURCE_URL);

// Rule 125 exact inert contract_sha256 sentinel-tuple correction candidate pin for exact review.
const EXPECTED_ENTRYPOINT_SHA256 =
  "12DE2703B18E872C9031FC1904771A9525E406F2CE43DA701FA57496A9C82975";

const NAMESPACE_ROOT = path.win32.join(
  PROJECT_ROOT,
  "reports",
  "phase3d-native-metadata-helper-source",
);
const PLANS_ROOT = path.win32.join(NAMESPACE_ROOT, "plans");
const ACTIONS_ROOT = path.win32.join(NAMESPACE_ROOT, "actions");

const MAX_PLAN_BYTES = 1_048_576;
const MAX_SOURCE_ENVELOPE_BYTES = 1_048_576;
const MAX_TRANSPORT_BYTES = 2_097_152;
const MAX_ENTRYPOINT_BYTES = 4_194_304;
const MAX_STDOUT_BYTES = 1_048_576;
const MAX_STDERR_BYTES = 1_048_576;
const MAX_RECORD_BYTES = 4_194_304;
const PRESPAWN_DEADLINE_SECONDS = 300;
const ENTRY_CLOCK_MARKER_SECONDS = 30;
const ENTRY_CLOCK_ACCEPTANCE_SECONDS = 30;
const FINALIZATION_RESERVE_SECONDS = 300;
const TERMINATION_OBSERVATION_SECONDS = 30;

const MODES = new Map([
  [
    "INERT_TOOLCHAIN_REHEARSAL",
    Object.freeze({
      expectedEntryStatus: "INERT_TOOLCHAIN_REHEARSAL_CANDIDATE",
      outerSeconds: 1_500,
      planSchema:
        "mrie.phase3d.native_metadata_helper_source_inert_rehearsal_plan.v1",
      slug: "inert-toolchain-rehearsal",
      workSeconds: 900,
    }),
  ],
  [
    "RAW_STATIC_VERIFICATION",
    Object.freeze({
      expectedEntryStatus: "SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE",
      outerSeconds: 2_400,
      planSchema:
        "mrie.phase3d.native_metadata_helper_source_verification_plan.v1",
      slug: "raw-static-verification",
      workSeconds: 1_800,
    }),
  ],
  [
    "CANONICAL_BYTE_IDENTICAL_PUBLICATION",
    Object.freeze({
      expectedEntryStatus: "CANONICAL_BYTE_IDENTICAL_PUBLICATION_CANDIDATE",
      outerSeconds: 1_200,
      planSchema:
        "mrie.phase3d.native_metadata_helper_source_publication_plan.v1",
      slug: "canonical-byte-identical-publication",
      workSeconds: 600,
    }),
  ],
]);

const RESULT_DISCLOSURES = Object.freeze({
  child_process_absence: "NOT_INDEPENDENTLY_PROVED",
  clean_environment_proof: false,
  execution_policy_scope: "PROCESS_ONLY",
  filesystem_access_evidence: "INCOMPLETE__APPLICATION_DECLARED_ONLY",
  filesystem_containment: "NOT_PROVIDED",
  hermeticity: false,
  identity_assurance: "NOT_SEALED__DRIFT_DETECTION_ONLY",
  network_egress_protection: false,
  os_loader_closure: "UNATTESTED_TRUSTED_HOST_ASSUMPTION",
  outer_transport_containment: "NOT_PROVIDED",
  outside_root_loader_contact_extent: "NOT_INDEPENDENTLY_PROVED",
  persistent_execution_policy_mutation: false,
  powershell_child_process_creation: "PROHIBITED",
  powershell_host_atomic_job_containment: "NOT_PROVIDED",
  process_tree_proof: "NOT_INDEPENDENTLY_PROVIDED",
  same_account_concurrent_mutation_assumption:
    "ABSENT_DURING_GOVERNED_RUN",
  same_account_concurrent_mutation_protection: false,
  script_trust_basis: "EXACT_ACCEPTED_IN_ROOT_IDENTITY_NOT_EXECUTION_POLICY",
  source_toolchain_host_identity:
    "UNAUTHENTICATED_PRETRUST_BOOTSTRAP_ASSUMPTION",
  source_toolchain_host_startup_closure:
    "UNATTESTED_TRUSTED_HOST_ASSUMPTION",
  source_toolchain_launch_transport: "UNATTESTED",
  static_verifier_evidence: "SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION",
  synchronous_operation_preemption: false,
  transport_runtime_identity: "UNAUTHENTICATED_AMBIENT_CODEX_NODE_ASSUMPTION",
  transport_source_identity: "EXACT_ACCEPTED_IN_ROOT_BYTES",
});

const TRANSPORT_INVOCATION_KEY = Symbol.for(
  "mrie.phase3d.native-metadata-helper-source.transport-invocation.v1",
);
const existingInvocationGuard = globalThis[TRANSPORT_INVOCATION_KEY];
let invocationGuard = null;
if (existingInvocationGuard === undefined) {
  let consumed = false;
  invocationGuard = Object.freeze({
    consume() {
      if (consumed) return false;
      consumed = true;
      return true;
    },
  });
  Object.defineProperty(globalThis, TRANSPORT_INVOCATION_KEY, {
    configurable: false,
    enumerable: false,
    value: invocationGuard,
    writable: false,
  });
}
let moduleInvocationConsumed = false;

function refuse(code, detail) {
  const error = new Error(`${code}: ${detail}`);
  error.code = code;
  return error;
}

function boundedText(value, maximum = 1_024) {
  const candidate = String(value ?? "");
  return candidate.length <= maximum
    ? candidate
    : `${candidate.slice(0, maximum)}[TRUNCATED]`;
}

function assertDeadline(deadline, stage) {
  if (
    typeof deadline !== "number" ||
    Number.isNaN(deadline) ||
    performance.now() >= deadline
  ) {
    throw refuse(
      "COOPERATIVE_DEADLINE_EXPIRED",
      `the cooperative deadline expired at ${stage}`,
    );
  }
}

async function closeFileHandleWithDeadline(
  handle,
  deadline,
  label,
  preservePrimary = false,
) {
  let firstFailure = null;
  try {
    assertDeadline(deadline, `${label} close immediately before`);
  } catch (error) {
    firstFailure = error;
  }
  try {
    await handle.close();
  } catch (error) {
    if (firstFailure === null) firstFailure = error;
  }
  try {
    assertDeadline(deadline, `${label} close immediately after`);
  } catch (error) {
    if (firstFailure === null) firstFailure = error;
  }
  if (!preservePrimary && firstFailure !== null) throw firstFailure;
}

async function closeFileHandlesWithDeadline(
  entries,
  deadline,
  preservePrimary = false,
) {
  let firstFailure = null;
  for (const entry of entries) {
    if (entry.handle === null || entry.handle === undefined) continue;
    try {
      await closeFileHandleWithDeadline(
        entry.handle,
        deadline,
        entry.label,
        preservePrimary,
      );
    } catch (error) {
      if (firstFailure === null) firstFailure = error;
    }
  }
  if (!preservePrimary && firstFailure !== null) throw firstFailure;
}

function destroyStreamWithDeadline(
  stream,
  deadline,
  label,
  preservePrimary = false,
) {
  let firstFailure = null;
  try {
    assertDeadline(deadline, `${label} destroy immediately before`);
  } catch (error) {
    firstFailure = error;
  }
  try {
    stream.destroy();
  } catch (error) {
    if (firstFailure === null) firstFailure = error;
  }
  try {
    assertDeadline(deadline, `${label} destroy immediately after`);
  } catch (error) {
    if (firstFailure === null) firstFailure = error;
  }
  if (!preservePrimary && firstFailure !== null) throw firstFailure;
}

function destroyStreamsWithDeadline(
  entries,
  deadline,
  preservePrimary = false,
) {
  let firstFailure = null;
  for (const entry of entries) {
    if (entry.stream === null || entry.stream === undefined) continue;
    try {
      destroyStreamWithDeadline(
        entry.stream,
        deadline,
        entry.label,
        preservePrimary,
      );
    } catch (error) {
      if (firstFailure === null) firstFailure = error;
    }
  }
  if (!preservePrimary && firstFailure !== null) throw firstFailure;
}

function requireExactKeys(value, expected, label) {
  if (value === null || typeof value !== "object" || Array.isArray(value)) {
    throw refuse("INVALID_OBJECT", `${label} must be one plain object`);
  }
  const actual = Object.keys(value).sort();
  const wanted = [...expected].sort();
  if (
    actual.length !== wanted.length ||
    actual.some((member, index) => member !== wanted[index])
  ) {
    throw refuse("UNKNOWN_OR_MISSING_MEMBER", `${label} key set is not exact`);
  }
}

function requireActionId(value) {
  if (typeof value !== "string" || !/^[0-9a-f]{32}$/.test(value)) {
    throw refuse(
      "INVALID_ACTION_ID",
      "actionId must be exactly 32 lowercase hexadecimal characters",
    );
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

function requireSha256(value, label) {
  if (typeof value !== "string" || !/^[0-9A-F]{64}$/.test(value) || value.length !== 64) {
    throw refuse("INVALID_SHA256", `${label} bad hash`);
  }
  return value;
}

function normalizePath(value) {
  if (typeof value !== "string" || value.length === 0 || value.includes("\0")) {
    throw refuse("INVALID_PATH", "a governed path is empty or malformed");
  }
  return path.win32.normalize(value);
}

function equalPath(left, right) {
  return normalizePath(left).toUpperCase() === normalizePath(right).toUpperCase();
}

function requireRootDescendant(candidate, { allowRoot = false } = {}) {
  const normalized = normalizePath(candidate);
  const relative = path.win32.relative(PROJECT_ROOT, normalized);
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
    throw refuse("PATH_ESCAPE", "a governed path escaped the project root");
  }
  if (
    relative
      .split(path.win32.sep)
      .some((part) => part === "" || part === "." || part === "..")
  ) {
    throw refuse("NONCANONICAL_PATH", "a governed path is not canonical");
  }
  return normalized;
}

function sha256(bytes, deadline = Number.POSITIVE_INFINITY, label = "SHA-256") {
  assertDeadline(deadline, `${label} before`);
  const digest = createHash("sha256")
    .update(bytes)
    .digest("hex")
    .toUpperCase();
  assertDeadline(deadline, `${label} after`);
  return digest;
}

async function assertExistingDirectPath(
  candidate,
  kind,
  allowRoot = false,
  deadline = Number.POSITIVE_INFINITY,
  label = "direct path",
  expectedLinkCount = 1,
) {
  assertDeadline(deadline, `${label} normalization before`);
  const normalized = requireRootDescendant(candidate, { allowRoot });
  assertDeadline(deadline, `${label} root realpath before`);
  const rootReal = await realpath(PROJECT_ROOT);
  assertDeadline(deadline, `${label} root realpath after`);
  if (!equalPath(rootReal, PROJECT_ROOT)) {
    throw refuse("PROJECT_ROOT_ALIAS", "the project root canonicalized elsewhere");
  }
  const relative = path.win32.relative(PROJECT_ROOT, normalized);
  let current = PROJECT_ROOT;
  for (const part of relative === "" ? [] : relative.split(path.win32.sep)) {
    current = path.win32.join(current, part);
    assertDeadline(deadline, `${label} component lstat before`);
    const metadata = await lstat(current);
    assertDeadline(deadline, `${label} component lstat after`);
    if (metadata.isSymbolicLink()) {
      throw refuse("REPARSE_PATH_REFUSED", "a governed component is a link");
    }
    assertDeadline(deadline, `${label} component realpath before`);
    const direct = await realpath(current);
    assertDeadline(deadline, `${label} component realpath after`);
    if (!equalPath(direct, current)) {
      throw refuse("PATH_ALIAS_REFUSED", "a governed component aliases elsewhere");
    }
  }
  assertDeadline(deadline, `${label} leaf lstat before`);
  const leaf = await lstat(normalized);
  assertDeadline(deadline, `${label} leaf lstat after`);
  if (leaf.isSymbolicLink()) {
    throw refuse("REPARSE_PATH_REFUSED", "a governed leaf is a link");
  }
  if (
    kind === "file" &&
    (!leaf.isFile() || leaf.nlink !== expectedLinkCount)
  ) {
    throw refuse(
      "DIRECT_FILE_REQUIRED",
      `a governed leaf is not a regular ${expectedLinkCount}-link file`,
    );
  }
  if (kind === "directory" && !leaf.isDirectory()) {
    throw refuse("DIRECT_DIRECTORY_REQUIRED", "a governed leaf is not a directory");
  }
  assertDeadline(deadline, `${label} complete`);
  return normalized;
}

async function ensureDirectDirectory(
  directoryPath,
  deadline = Number.POSITIVE_INFINITY,
  label = "directory",
) {
  assertDeadline(deadline, `${label} create before`);
  const direct = requireRootDescendant(directoryPath);
  try {
    await mkdir(direct, { recursive: false });
  } catch (error) {
    if (error?.code !== "EEXIST") throw error;
  }
  assertDeadline(deadline, `${label} create after`);
  return assertExistingDirectPath(direct, "directory", false, deadline, label);
}

async function readBoundedFile(
  filePath,
  maximumBytes,
  label,
  deadline = Number.POSITIVE_INFINITY,
  expectedLinkCount = 1,
) {
  assertDeadline(deadline, `${label} read before`);
  const direct = await assertExistingDirectPath(
    filePath,
    "file",
    false,
    deadline,
    label,
    expectedLinkCount,
  );
  let primaryError = null;
  assertDeadline(deadline, `${label} open before`);
  const handle = await open(direct, "r");
  try {
    assertDeadline(deadline, `${label} open after`);
    assertDeadline(deadline, `${label} initial stat before`);
    const before = await handle.stat();
    assertDeadline(deadline, `${label} initial stat after`);
    if (
      !before.isFile() ||
      before.nlink !== expectedLinkCount ||
      before.size < 0 ||
      before.size > maximumBytes
    ) {
      throw refuse("FILE_BOUND_REFUSED", `${label} violates its byte bound`);
    }
    const bytes = Buffer.alloc(before.size);
    let offset = 0;
    while (offset < bytes.length) {
      assertDeadline(deadline, `${label} chunk read before`);
      const read = await handle.read(bytes, offset, bytes.length - offset, offset);
      assertDeadline(deadline, `${label} chunk read after`);
      if (read.bytesRead === 0) {
        throw refuse("SHORT_READ", `${label} ended before its declared length`);
      }
      offset += read.bytesRead;
    }
    const probe = Buffer.alloc(1);
    assertDeadline(deadline, `${label} EOF probe before`);
    const beyond = await handle.read(probe, 0, 1, bytes.length);
    assertDeadline(deadline, `${label} EOF probe after`);
    const after = await handle.stat();
    assertDeadline(deadline, `${label} final stat after`);
    if (
      beyond.bytesRead !== 0 ||
      !after.isFile() ||
      after.dev !== before.dev ||
      after.ino !== before.ino ||
      after.nlink !== expectedLinkCount ||
      after.size !== before.size ||
      after.size !== bytes.length
    ) {
      throw refuse("FILE_DRIFT", `${label} changed during its retained read`);
    }
    return Object.freeze({
      bytes,
      dev: before.dev,
      ino: before.ino,
      nlink: before.nlink,
      path: direct,
      sha256: sha256(bytes, deadline, `${label} hash`),
      size: bytes.length,
    });
  } catch (error) {
    primaryError = error;
    throw error;
  } finally {
    await closeFileHandleWithDeadline(
      handle,
      deadline,
      label,
      primaryError !== null,
    );
  }
}

async function bindExactPlanInputMetadata(
  filePath,
  declaredByteCount,
  declaredSha256,
  maximumBytes,
  label,
  deadline,
) {
  if (
    !Number.isSafeInteger(declaredByteCount) ||
    declaredByteCount <= 0 ||
    declaredByteCount > maximumBytes
  ) {
    throw refuse(
      "PLAN_INPUT_BYTE_COUNT_REFUSED",
      `${label} declared byte count violates its exact bound`,
    );
  }
  requireSha256(declaredSha256, `${label} declared SHA-256`);
  const direct = await assertExistingDirectPath(
    filePath,
    "file",
    false,
    deadline,
    label,
    1,
  );
  assertDeadline(deadline, `${label} metadata reproof before`);
  const metadata = await lstat(direct);
  assertDeadline(deadline, `${label} metadata reproof after`);
  if (
    !metadata.isFile() ||
    metadata.nlink !== 1 ||
    metadata.size !== declaredByteCount
  ) {
    throw refuse(
      "PLAN_INPUT_IDENTITY_DRIFT",
      `${label} differs from its exact plan-bound type, size, or link count`,
    );
  }
  return Object.freeze({
    declaredSha256,
    dev: metadata.dev,
    ino: metadata.ino,
    nlink: metadata.nlink,
    path: direct,
    size: metadata.size,
  });
}

async function bindExactActionInputsBeforeAcceptance(
  actionPlan,
  boundPlanPaths,
  mode,
  deadline,
) {
  const verifier =
    mode === "CANONICAL_BYTE_IDENTICAL_PUBLICATION"
      ? null
      : await bindExactPlanInputMetadata(
          boundPlanPaths.verifier,
          actionPlan.verifier_byte_count,
          actionPlan.verifier_sha256,
          MAX_ENTRYPOINT_BYTES,
          "raw-verifier source",
          deadline,
        );
  const publisher =
    mode === "RAW_STATIC_VERIFICATION"
      ? null
      : await bindExactPlanInputMetadata(
          boundPlanPaths.publisher,
          actionPlan.publisher_byte_count,
          actionPlan.publisher_sha256,
          MAX_ENTRYPOINT_BYTES,
          "publisher source",
          deadline,
        );
  const sourceReview =
    mode === "RAW_STATIC_VERIFICATION"
      ? await bindExactPlanInputMetadata(
          boundPlanPaths.sourceReview,
          actionPlan.source_review_byte_count,
          actionPlan.source_review_sha256,
          MAX_RECORD_BYTES,
          "accepted source review",
          deadline,
        )
      : null;
  const acceptedVerificationResult =
    mode === "CANONICAL_BYTE_IDENTICAL_PUBLICATION"
      ? await bindExactPlanInputMetadata(
          boundPlanPaths.acceptedVerificationResult,
          actionPlan.accepted_verification_result_byte_count,
          actionPlan.accepted_verification_result_sha256,
          MAX_RECORD_BYTES,
          "accepted verification result",
          deadline,
        )
      : null;
  const acceptedEntryTerminal =
    mode === "CANONICAL_BYTE_IDENTICAL_PUBLICATION"
      ? await bindExactPlanInputMetadata(
          boundPlanPaths.acceptedEntryTerminal,
          actionPlan.accepted_entry_terminal_byte_count,
          actionPlan.accepted_entry_terminal_sha256,
          MAX_RECORD_BYTES,
          "accepted entry terminal",
          deadline,
        )
      : null;
  const acceptedTransportTerminal =
    mode === "CANONICAL_BYTE_IDENTICAL_PUBLICATION"
      ? await bindExactPlanInputMetadata(
          boundPlanPaths.acceptedTransportTerminal,
          actionPlan.accepted_transport_terminal_byte_count,
          actionPlan.accepted_transport_terminal_sha256,
          MAX_RECORD_BYTES,
          "accepted transport terminal",
          deadline,
        )
      : null;
  const acceptedHelperInputEvidence =
    mode === "CANONICAL_BYTE_IDENTICAL_PUBLICATION"
      ? await bindExactPlanInputMetadata(
          boundPlanPaths.acceptedHelperInputEvidence,
          actionPlan.accepted_helper_input_evidence_byte_count,
          actionPlan.accepted_helper_input_evidence_sha256,
          MAX_RECORD_BYTES,
          "accepted helper-input evidence",
          deadline,
        )
      : null;
  const sourceEnvelope = await bindExactPlanInputMetadata(
    boundPlanPaths.sourceEnvelope,
    actionPlan.source_envelope_byte_count,
    actionPlan.source_envelope_sha256,
    MAX_SOURCE_ENVELOPE_BYTES,
    "source envelope authority",
    deadline,
  );
  return Object.freeze({
    acceptedEntryTerminal,
    acceptedHelperInputEvidence,
    acceptedTransportTerminal,
    acceptedVerificationResult,
    publisher,
    sourceEnvelope,
    sourceReview,
    verifier,
  });
}

function canonicalJson(value, depth = 0) {
  if (depth > 32) {
    throw refuse("CANONICAL_JSON_DEPTH_LIMIT", "JSON depth exceeds 32");
  }
  if (value === null) return "null";
  if (typeof value === "string") {
    let encoded = '"';
    for (let index = 0; index < value.length; index += 1) {
      const unit = value.charCodeAt(index);
      if (unit === 8) encoded += "\\b";
      else if (unit === 9) encoded += "\\t";
      else if (unit === 10) encoded += "\\n";
      else if (unit === 12) encoded += "\\f";
      else if (unit === 13) encoded += "\\r";
      else if (unit === 34) encoded += '\\"';
      else if (unit === 92) encoded += "\\\\";
      else if (unit < 32 || unit > 126) {
        encoded += `\\u${unit.toString(16).padStart(4, "0")}`;
      } else encoded += String.fromCharCode(unit);
    }
    return `${encoded}"`;
  }
  if (typeof value === "boolean") return value ? "true" : "false";
  if (typeof value === "number") {
    if (!Number.isSafeInteger(value)) {
      throw refuse("NON_INTEGER_JSON", "canonical records use exact integers only");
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
  throw refuse("UNSUPPORTED_JSON_VALUE", "record is not canonicalizable");
}

function parseCanonicalRecord(identity, label) {
  let value;
  try {
    value = JSON.parse(identity.bytes.toString("utf8"));
  } catch (error) {
    throw refuse("INVALID_JSON", `${label} is not strict UTF-8 JSON: ${error}`);
  }
  const expected = Buffer.from(`${canonicalJson(value)}\n`, "utf8");
  if (!identity.bytes.equals(expected)) {
    throw refuse(
      "NONCANONICAL_JSON",
      `${label} is not one-line canonical ASCII-safe JSON with one LF`,
    );
  }
  return value;
}

function requireExactBoundPlanPath(record, key, expected) {
  if (
    record === null ||
    typeof record !== "object" ||
    Array.isArray(record) ||
    !Object.prototype.hasOwnProperty.call(record, key) ||
    typeof record[key] !== "string" ||
    record[key] !== expected
  ) {
    throw refuse(
      "PLAN_PATH_BINDING_MISMATCH",
      `${key} is not the exact derived governed path`,
    );
  }
  return record[key];
}

function requireCanonicalBoundPlanPath(record, key) {
  if (
    record === null ||
    typeof record !== "object" ||
    Array.isArray(record) ||
    !Object.prototype.hasOwnProperty.call(record, key) ||
    typeof record[key] !== "string" ||
    record[key].length === 0
  ) {
    throw refuse(
      "PLAN_PATH_BINDING_MISMATCH",
      `${key} is not one nonempty governed path`,
    );
  }
  const canonical = requireRootDescendant(record[key]);
  if (canonical !== record[key]) {
    throw refuse(
      "PLAN_PATH_TEXT_MISMATCH",
      `${key} is not exact canonical path text`,
    );
  }
  return canonical;
}

async function writeCreateOnceBytes(
  filePath,
  bytes,
  label,
  deadline = Number.POSITIVE_INFINITY,
  recoveryDeadline = deadline,
) {
  if (
    recoveryDeadline < deadline ||
    (!Number.isFinite(recoveryDeadline) &&
      recoveryDeadline !== Number.POSITIVE_INFINITY)
  ) {
    throw refuse(
      "WRITE_RECOVERY_DEADLINE_INVALID",
      `${label} recovery deadline is earlier than its operation deadline`,
    );
  }
  assertDeadline(deadline, `${label} create-once before`);
  const direct = requireRootDescendant(filePath);
  await assertExistingDirectPath(
    path.win32.dirname(direct),
    "directory",
    false,
    deadline,
    `${label} parent`,
  );
  let initialMetadata = null;
  let writtenMetadata;
  let operationError = null;
  let closeError = null;
  let closeWasLate = false;
  assertDeadline(deadline, `${label} open before`);
  const handle = await open(direct, "wx+");
  try {
    assertDeadline(recoveryDeadline, `${label} initial identity before`);
    initialMetadata = await handle.stat();
    assertDeadline(recoveryDeadline, `${label} initial identity after`);
    assertDeadline(deadline, `${label} open after`);
    if (
      !initialMetadata.isFile() ||
      initialMetadata.nlink !== 1 ||
      initialMetadata.size !== 0
    ) {
      throw refuse(
        "WRITE_INITIAL_IDENTITY_INVALID",
        `${label} create-once leaf was not one empty one-link regular file`,
      );
    }
    let writeOffset = 0;
    while (writeOffset < bytes.length) {
      assertDeadline(deadline, `${label} partial write immediately before`);
      const remaining = bytes.length - writeOffset;
      const writeResult = await handle.write(
        bytes,
        writeOffset,
        remaining,
        writeOffset,
      );
      assertDeadline(deadline, `${label} partial write immediately after`);
      if (
        !Number.isSafeInteger(writeResult.bytesWritten) ||
        writeResult.bytesWritten <= 0 ||
        writeResult.bytesWritten > remaining
      ) {
        throw refuse(
          "WRITE_PARTIAL_COUNT_INVALID",
          `${label} write returned a zero, non-integer, or out-of-range byte count`,
        );
      }
      writeOffset += writeResult.bytesWritten;
    }
    await handle.sync();
    assertDeadline(deadline, `${label} flush after`);
    const metadata = await handle.stat();
    writtenMetadata = metadata;
    assertDeadline(deadline, `${label} stat after`);
    if (
      !metadata.isFile() ||
      metadata.dev !== initialMetadata.dev ||
      metadata.ino !== initialMetadata.ino ||
      metadata.nlink !== 1 ||
      metadata.size !== bytes.length
    ) {
      throw refuse("WRITE_SIZE_MISMATCH", `${label} staged size changed`);
    }
    const readback = Buffer.alloc(bytes.length);
    let offset = 0;
    while (offset < readback.length) {
      assertDeadline(deadline, `${label} readback before`);
      const read = await handle.read(
        readback,
        offset,
        readback.length - offset,
        offset,
      );
      assertDeadline(deadline, `${label} readback after`);
      if (read.bytesRead === 0) {
        throw refuse("WRITE_READBACK_SHORT", `${label} readback ended early`);
      }
      offset += read.bytesRead;
    }
    if (!readback.equals(bytes)) {
      throw refuse("WRITE_READBACK_MISMATCH", `${label} readback changed`);
    }
  } catch (error) {
    operationError = error;
  } finally {
    closeWasLate = performance.now() >= deadline;
    try {
      await closeFileHandleWithDeadline(
        handle,
        recoveryDeadline,
        `${label} staged`,
        operationError !== null,
      );
    } catch (error) {
      closeError = error;
    }
  }
  const pendingIdentity =
    initialMetadata === null
      ? null
      : Object.freeze({
          dev: initialMetadata.dev,
          ino: initialMetadata.ino,
          nlink: initialMetadata.nlink,
        });
  if (operationError !== null || closeError !== null || closeWasLate) {
    const failure =
      operationError ??
      (closeWasLate
        ? refuse(
            "COOPERATIVE_DEADLINE_EXPIRED",
            `the cooperative deadline expired before ${label} close`,
          )
        : closeError);
    if (pendingIdentity !== null && failure !== null && typeof failure === "object") {
      try {
        Object.defineProperty(failure, "pendingIdentity", {
          configurable: false,
          enumerable: false,
          value: pendingIdentity,
          writable: false,
        });
      } catch {
        const wrappedFailure = refuse(
          "WRITE_FAILURE_WITH_RETAINED_PENDING",
          `${label} failed after creating its exact pending file object: ${boundedText(failure?.message ?? failure)}`,
        );
        Object.defineProperty(wrappedFailure, "pendingIdentity", {
          configurable: false,
          enumerable: false,
          value: pendingIdentity,
          writable: false,
        });
        throw wrappedFailure;
      }
    }
    throw failure;
  }
  return Object.freeze({
    dev: writtenMetadata.dev,
    ino: writtenMetadata.ino,
    nlink: writtenMetadata.nlink,
    path: direct,
    sha256: sha256(bytes, deadline, `${label} hash`),
    size: bytes.length,
  });
}

async function lstatOrNull(
  filePath,
  deadline = Number.POSITIVE_INFINITY,
  label = "path",
) {
  assertDeadline(deadline, `${label} lstat before`);
  try {
    const metadata = await lstat(filePath);
    assertDeadline(deadline, `${label} lstat after`);
    return metadata;
  } catch (error) {
    assertDeadline(deadline, `${label} lstat refusal after`);
    if (error?.code === "ENOENT") return null;
    throw error;
  }
}

async function provePathAbsent(
  filePath,
  deadline = Number.POSITIVE_INFINITY,
  label = "path",
) {
  const metadata = await lstatOrNull(filePath, deadline, label);
  if (metadata !== null) {
    throw refuse("PATH_ABSENCE_UNPROVED", `${label} is still present`);
  }
}

function sameFileObject(metadata, identity) {
  return (
    metadata !== null &&
    identity !== null &&
    typeof identity === "object" &&
    metadata.isFile() &&
    !metadata.isSymbolicLink() &&
    metadata.dev === identity.dev &&
    metadata.ino === identity.ino
  );
}

async function restoreOwnedPendingBytes(
  pendingPath,
  pendingIdentity,
  bytes,
  label,
  recoveryDeadline,
) {
  const before = await lstatOrNull(
    pendingPath,
    recoveryDeadline,
    `${label} repair path`,
  );
  if (!sameFileObject(before, pendingIdentity) || before.nlink !== 1) {
    throw refuse(
      "RECOVERY_PENDING_REPAIR_OWNERSHIP_UNPROVED",
      `${label} pending repair ownership changed`,
    );
  }
  let primaryError = null;
  assertDeadline(recoveryDeadline, `${label} repair open before`);
  const handle = await open(pendingPath, "r+");
  try {
    assertDeadline(recoveryDeadline, `${label} repair open after`);
    const opened = await handle.stat();
    assertDeadline(recoveryDeadline, `${label} repair identity after`);
    if (!sameFileObject(opened, pendingIdentity) || opened.nlink !== 1) {
      throw refuse(
        "RECOVERY_PENDING_REPAIR_HANDLE_DRIFT",
        `${label} pending repair handle changed`,
      );
    }
    assertDeadline(recoveryDeadline, `${label} repair truncate before`);
    await handle.truncate(0);
    assertDeadline(recoveryDeadline, `${label} repair truncate after`);
    let writeOffset = 0;
    while (writeOffset < bytes.length) {
      assertDeadline(recoveryDeadline, `${label} repair write before`);
      const remaining = bytes.length - writeOffset;
      const writeResult = await handle.write(
        bytes,
        writeOffset,
        remaining,
        writeOffset,
      );
      assertDeadline(recoveryDeadline, `${label} repair write after`);
      if (
        !Number.isSafeInteger(writeResult.bytesWritten) ||
        writeResult.bytesWritten <= 0 ||
        writeResult.bytesWritten > remaining
      ) {
        throw refuse(
          "RECOVERY_PENDING_REPAIR_WRITE_INVALID",
          `${label} pending repair returned an invalid write count`,
        );
      }
      writeOffset += writeResult.bytesWritten;
    }
    await handle.sync();
    assertDeadline(recoveryDeadline, `${label} repair flush after`);
    const readback = Buffer.alloc(bytes.length);
    let readOffset = 0;
    while (readOffset < readback.length) {
      assertDeadline(recoveryDeadline, `${label} repair readback before`);
      const readResult = await handle.read(
        readback,
        readOffset,
        readback.length - readOffset,
        readOffset,
      );
      assertDeadline(recoveryDeadline, `${label} repair readback after`);
      if (
        !Number.isSafeInteger(readResult.bytesRead) ||
        readResult.bytesRead <= 0 ||
        readResult.bytesRead > readback.length - readOffset
      ) {
        throw refuse(
          "RECOVERY_PENDING_REPAIR_READ_INVALID",
          `${label} pending repair returned an invalid read count`,
        );
      }
      readOffset += readResult.bytesRead;
    }
    const probe = Buffer.alloc(1);
    const beyond = await handle.read(probe, 0, 1, readback.length);
    assertDeadline(recoveryDeadline, `${label} repair EOF after`);
    const after = await handle.stat();
    assertDeadline(recoveryDeadline, `${label} repair final identity after`);
    if (
      beyond.bytesRead !== 0 ||
      !sameFileObject(after, pendingIdentity) ||
      after.nlink !== 1 ||
      after.size !== bytes.length ||
      !readback.equals(bytes)
    ) {
      throw refuse(
        "RECOVERY_PENDING_REPAIR_READBACK_MISMATCH",
        `${label} pending repair readback changed`,
      );
    }
  } catch (error) {
    primaryError = error;
    throw error;
  } finally {
    await closeFileHandleWithDeadline(
      handle,
      recoveryDeadline,
      `${label} repair`,
      primaryError !== null,
    );
  }
}

async function recoverFailedCanonicalPublication({
  bytes,
  finalPath,
  finalWasLinked,
  label,
  pendingIdentity,
  pendingPath,
  recoveryDeadline,
}) {
  assertDeadline(recoveryDeadline, `${label} recovery admission`);
  let pendingMetadata = await lstatOrNull(
    pendingPath,
    recoveryDeadline,
    `${label} recovery pending`,
  );
  let finalMetadata = await lstatOrNull(
    finalPath,
    recoveryDeadline,
    `${label} recovery final`,
  );

  if (finalMetadata !== null) {
    if (!finalWasLinked || !sameFileObject(finalMetadata, pendingIdentity)) {
      throw refuse(
        "UNSAFE_FINAL_REMOVAL_REFUSED",
        `${label} final path is not the exact linked pending file object`,
      );
    }
    if (pendingMetadata === null) {
      if (finalMetadata.nlink !== 1) {
        throw refuse(
          "RECOVERY_LINK_COUNT_REFUSED",
          `${label} final link count is not one before pending reconstruction`,
        );
      }
      assertDeadline(recoveryDeadline, `${label} pending reconstruction before`);
      await link(finalPath, pendingPath);
      assertDeadline(recoveryDeadline, `${label} pending reconstruction after`);
      pendingMetadata = await lstatOrNull(
        pendingPath,
        recoveryDeadline,
        `${label} reconstructed pending`,
      );
      finalMetadata = await lstatOrNull(
        finalPath,
        recoveryDeadline,
        `${label} final after pending reconstruction`,
      );
    }
    if (
      !sameFileObject(pendingMetadata, pendingIdentity) ||
      !sameFileObject(finalMetadata, pendingIdentity) ||
      pendingMetadata.nlink !== 2 ||
      finalMetadata.nlink !== 2
    ) {
      throw refuse(
        "RECOVERY_SHARED_IDENTITY_UNPROVED",
        `${label} pending/final shared identity was not proved`,
      );
    }
    assertDeadline(recoveryDeadline, `${label} unsafe final unlink before`);
    await unlink(finalPath);
    assertDeadline(recoveryDeadline, `${label} unsafe final unlink after`);
  }

  await provePathAbsent(
    finalPath,
    recoveryDeadline,
    `${label} recovery final absence`,
  );
  pendingMetadata = await lstatOrNull(
    pendingPath,
    recoveryDeadline,
    `${label} retained pending`,
  );
  if (pendingMetadata === null) {
    pendingIdentity = await writeCreateOnceBytes(
      pendingPath,
      bytes,
      `${label} reconstructed pending`,
      recoveryDeadline,
    );
  } else if (
    !sameFileObject(pendingMetadata, pendingIdentity) ||
    pendingMetadata.nlink !== 1
  ) {
    throw refuse(
      "RECOVERY_PENDING_IDENTITY_UNPROVED",
      `${label} retained pending identity or link count changed`,
    );
  }
  const expectedSha256 = sha256(
    bytes,
    recoveryDeadline,
    `${label} recovery expected hash`,
  );
  let retainedPending = null;
  try {
    retainedPending = await readBoundedFile(
      pendingPath,
      MAX_RECORD_BYTES,
      `${label} retained pending proof`,
      recoveryDeadline,
      1,
    );
  } catch {
    retainedPending = null;
  }
  if (
    retainedPending === null ||
    retainedPending.path !== pendingPath ||
    !retainedPending.bytes.equals(bytes) ||
    retainedPending.sha256 !== expectedSha256
  ) {
    await restoreOwnedPendingBytes(
      pendingPath,
      pendingIdentity,
      bytes,
      label,
      recoveryDeadline,
    );
    retainedPending = await readBoundedFile(
      pendingPath,
      MAX_RECORD_BYTES,
      `${label} repaired pending proof`,
      recoveryDeadline,
      1,
    );
  }
  if (
    retainedPending.path !== pendingPath ||
    retainedPending.dev !== pendingIdentity.dev ||
    retainedPending.ino !== pendingIdentity.ino ||
    retainedPending.nlink !== 1 ||
    !retainedPending.bytes.equals(bytes) ||
    retainedPending.sha256 !== expectedSha256
  ) {
    throw refuse(
      "RECOVERY_PENDING_BYTES_UNPROVED",
      `${label} retained pending bytes changed`,
    );
  }
  await provePathAbsent(
    finalPath,
    recoveryDeadline,
    `${label} recovery final absence reproof`,
  );
}

async function publishCanonicalRecord(
  pendingPath,
  finalPath,
  value,
  label,
  publicationDeadline,
  recoveryDeadline,
) {
  if (
    !Number.isFinite(publicationDeadline) ||
    !Number.isFinite(recoveryDeadline) ||
    publicationDeadline >= recoveryDeadline ||
    recoveryDeadline - publicationDeadline >
      FINALIZATION_RESERVE_SECONDS * 1_000
  ) {
    throw refuse(
      "PUBLICATION_DEADLINE_BINDING_REFUSED",
      `${label} publication/recovery deadlines are not finite, ordered, and bounded`,
    );
  }
  assertDeadline(publicationDeadline, `${label} serialization before`);
  const bytes = Buffer.from(`${canonicalJson(value)}\n`, "utf8");
  assertDeadline(publicationDeadline, `${label} serialization after`);
  if (bytes.length > MAX_RECORD_BYTES) {
    throw refuse("RECORD_BOUND_REFUSED", `${label} exceeds its byte bound`);
  }
  const pending = requireRootDescendant(pendingPath);
  const finalPathExact = requireRootDescendant(finalPath);
  if (
    pending === finalPathExact ||
    path.win32.dirname(pending) !== path.win32.dirname(finalPathExact)
  ) {
    throw refuse(
      "PUBLICATION_PATH_PAIR_REFUSED",
      `${label} pending/final paths are not distinct same-directory paths`,
    );
  }
  let pendingIdentity = null;
  let finalWasLinked = false;
  try {
    pendingIdentity = await writeCreateOnceBytes(
      pending,
      bytes,
      `${label} pending`,
      publicationDeadline,
      recoveryDeadline,
    );
    await provePathAbsent(
      finalPathExact,
      publicationDeadline,
      `${label} final preflight absence`,
    );
    assertDeadline(
      publicationDeadline - 1_000,
      `${label} final link admission`,
    );
    await link(pending, finalPathExact);
    finalWasLinked = true;
    assertDeadline(publicationDeadline, `${label} final link after`);

    const pendingLinkedMetadata = await lstatOrNull(
      pending,
      publicationDeadline,
      `${label} linked pending`,
    );
    const finalLinkedMetadata = await lstatOrNull(
      finalPathExact,
      publicationDeadline,
      `${label} linked final`,
    );
    if (
      !sameFileObject(pendingLinkedMetadata, pendingIdentity) ||
      !sameFileObject(finalLinkedMetadata, pendingIdentity) ||
      pendingLinkedMetadata.nlink !== 2 ||
      finalLinkedMetadata.nlink !== 2
    ) {
      throw refuse(
        "LINKED_PUBLICATION_IDENTITY_UNPROVED",
        `${label} pending/final identity or two-link state changed`,
      );
    }

    const linkedFinal = await readBoundedFile(
      finalPathExact,
      MAX_RECORD_BYTES,
      `${label} linked final readback`,
      publicationDeadline,
      2,
    );
    if (
      linkedFinal.path !== finalPathExact ||
      linkedFinal.dev !== pendingIdentity.dev ||
      linkedFinal.ino !== pendingIdentity.ino ||
      linkedFinal.nlink !== 2 ||
      !linkedFinal.bytes.equals(bytes) ||
      linkedFinal.sha256 !== pendingIdentity.sha256
    ) {
      throw refuse(
        "LINKED_FINAL_READBACK_MISMATCH",
        `${label} linked final readback changed`,
      );
    }

    assertDeadline(publicationDeadline, `${label} pending unlink before`);
    await unlink(pending);
    assertDeadline(publicationDeadline, `${label} pending unlink after`);
    await provePathAbsent(
      pending,
      publicationDeadline,
      `${label} pending absence`,
    );
    const final = await readBoundedFile(
      finalPathExact,
      MAX_RECORD_BYTES,
      `${label} final one-link readback`,
      publicationDeadline,
      1,
    );
    if (
      final.path !== finalPathExact ||
      final.dev !== pendingIdentity.dev ||
      final.ino !== pendingIdentity.ino ||
      final.nlink !== 1 ||
      !final.bytes.equals(bytes) ||
      final.sha256 !== pendingIdentity.sha256
    ) {
      throw refuse(
        "FINAL_ONE_LINK_READBACK_MISMATCH",
        `${label} final one-link readback changed`,
      );
    }
    await provePathAbsent(
      pending,
      publicationDeadline,
      `${label} pending absence reproof`,
    );
    return Object.freeze({
      path: final.path,
      sha256: final.sha256,
      size: final.size,
    });
  } catch (primaryError) {
    if (pendingIdentity === null && primaryError?.pendingIdentity !== undefined) {
      pendingIdentity = primaryError.pendingIdentity;
    }
    try {
      assertDeadline(recoveryDeadline, `${label} recovery window admission`);
      await recoverFailedCanonicalPublication({
        bytes,
        finalPath: finalPathExact,
        finalWasLinked,
        label,
        pendingIdentity,
        pendingPath: pending,
        recoveryDeadline,
      });
    } catch (rollbackError) {
      throw refuse(
        "PUBLICATION_ROLLBACK_UNRESOLVED",
        `${label} failed and final absence/pending retention was not proved: ${boundedText(primaryError?.message ?? primaryError)} | ${boundedText(rollbackError?.message ?? rollbackError)}`,
      );
    }
    throw primaryError;
  }
}

async function createActionDirectories(mode, actionId, attemptCount, deadline) {
  const config = MODES.get(mode);
  const ancestors = [
    path.win32.join(PROJECT_ROOT, "reports"),
    NAMESPACE_ROOT,
    ACTIONS_ROOT,
    path.win32.join(ACTIONS_ROOT, config.slug),
    path.win32.join(ACTIONS_ROOT, config.slug, actionId),
  ];
  for (const ancestor of ancestors) {
    await ensureDirectDirectory(ancestor, deadline, "action namespace ancestor");
  }

  const attemptName = `attempt-${String(attemptCount).padStart(6, "0")}`;
  const actionRoot = path.win32.join(
    ACTIONS_ROOT,
    config.slug,
    actionId,
    attemptName,
  );
  try {
    assertDeadline(deadline, "action root create before");
    await mkdir(actionRoot, { recursive: false });
    assertDeadline(deadline, "action root create after");
  } catch (error) {
    if (error?.code === "EEXIST") {
      throw refuse("ACTION_ROOT_COLLISION", "the action root must be create-once");
    }
    throw error;
  }
  await assertExistingDirectPath(
    actionRoot,
    "directory",
    false,
    deadline,
    "action root",
  );
  const result = {
    actionRoot,
    captureRoot: path.win32.join(actionRoot, "capture"),
    evidenceRoot: path.win32.join(actionRoot, "evidence"),
    tempRoot: path.win32.join(actionRoot, "temp"),
    workRoot: path.win32.join(actionRoot, "work"),
  };
  for (const leaf of [
    result.workRoot,
    result.tempRoot,
    result.captureRoot,
    result.evidenceRoot,
  ]) {
    assertDeadline(deadline, "action leaf create before");
    await mkdir(leaf, { recursive: false });
    assertDeadline(deadline, "action leaf create after");
    await assertExistingDirectPath(
      leaf,
      "directory",
      false,
      deadline,
      "action leaf",
    );
  }
  if (mode === "INERT_TOOLCHAIN_REHEARSAL") {
    result.disposableRoot = path.win32.join(actionRoot, "disposable");
    assertDeadline(deadline, "disposable root create before");
    await mkdir(result.disposableRoot, { recursive: false });
    assertDeadline(deadline, "disposable root create after");
    await assertExistingDirectPath(
      result.disposableRoot,
      "directory",
      false,
      deadline,
      "disposable root",
    );
  } else {
    result.disposableRoot = null;
  }
  return Object.freeze(result);
}

async function consumeCapture(stream, destination, maximum, cancel, deadline) {
  let bytes = 0;
  let overflow = false;
  let primaryError = null;
  try {
    assertDeadline(deadline, "capture initial stat before");
    const initial = await destination.stat();
    assertDeadline(deadline, "capture initial stat after");
    if (!initial.isFile() || initial.nlink !== 1 || initial.size !== 0) {
      throw refuse(
        "CAPTURE_INITIAL_IDENTITY_INVALID",
        "capture destination was not one empty one-link regular file",
      );
    }
    for await (const chunk of stream) {
      assertDeadline(deadline, "capture chunk before");
      if (!Buffer.isBuffer(chunk)) {
        throw refuse("CAPTURE_TYPE_INVALID", "child capture was not binary data");
      }
      if (bytes + chunk.length > maximum) {
        overflow = true;
        cancel();
        break;
      }
      let chunkOffset = 0;
      while (chunkOffset < chunk.length) {
        assertDeadline(deadline, "capture partial write immediately before");
        const remaining = chunk.length - chunkOffset;
        const writeResult = await destination.write(
          chunk,
          chunkOffset,
          remaining,
          bytes,
        );
        assertDeadline(deadline, "capture partial write immediately after");
        if (
          !Number.isSafeInteger(writeResult.bytesWritten) ||
          writeResult.bytesWritten <= 0 ||
          writeResult.bytesWritten > remaining
        ) {
          throw refuse(
            "CAPTURE_PARTIAL_WRITE_INVALID",
            "capture write returned a zero, non-integer, or out-of-range byte count",
          );
        }
        chunkOffset += writeResult.bytesWritten;
        bytes += writeResult.bytesWritten;
      }
      assertDeadline(deadline, "capture chunk after");
    }
    assertDeadline(deadline, "capture flush before");
    await destination.sync();
    assertDeadline(deadline, "capture flush after");
    const stat = await destination.stat();
    assertDeadline(deadline, "capture stat after");
    if (
      !stat.isFile() ||
      stat.dev !== initial.dev ||
      stat.ino !== initial.ino ||
      stat.nlink !== initial.nlink ||
      stat.nlink !== 1 ||
      stat.size !== bytes
    ) {
      throw refuse(
        "CAPTURE_IDENTITY_MISMATCH",
        "persisted capture identity, link count, or size changed",
      );
    }
    const readback = Buffer.alloc(bytes);
    let readOffset = 0;
    while (readOffset < readback.length) {
      assertDeadline(deadline, "capture readback immediately before");
      const readResult = await destination.read(
        readback,
        readOffset,
        readback.length - readOffset,
        readOffset,
      );
      assertDeadline(deadline, "capture readback immediately after");
      if (
        !Number.isSafeInteger(readResult.bytesRead) ||
        readResult.bytesRead <= 0 ||
        readResult.bytesRead > readback.length - readOffset
      ) {
        throw refuse(
          "CAPTURE_READBACK_COUNT_INVALID",
          "capture readback returned a zero, non-integer, or out-of-range byte count",
        );
      }
      readOffset += readResult.bytesRead;
    }
    const probe = Buffer.alloc(1);
    assertDeadline(deadline, "capture EOF probe immediately before");
    const beyond = await destination.read(probe, 0, 1, readback.length);
    assertDeadline(deadline, "capture EOF probe immediately after");
    const final = await destination.stat();
    assertDeadline(deadline, "capture final stat after");
    if (
      beyond.bytesRead !== 0 ||
      !final.isFile() ||
      final.dev !== initial.dev ||
      final.ino !== initial.ino ||
      final.nlink !== 1 ||
      final.size !== bytes
    ) {
      throw refuse(
        "CAPTURE_RETAINED_READBACK_DRIFT",
        "capture changed during its same-handle final readback",
      );
    }
    return Object.freeze({
      bytes,
      dev: initial.dev,
      ino: initial.ino,
      nlink: initial.nlink,
      overflow,
      sha256: sha256(readback, deadline, "capture final hash"),
    });
  } catch (error) {
    primaryError = error;
    throw error;
  } finally {
    await closeFileHandleWithDeadline(
      destination,
      deadline,
      "capture destination",
      primaryError !== null,
    );
  }
}

async function readFinalIdentity(filePath, maximumBytes, label, deadline) {
  try {
    return Object.freeze({
      error: null,
      identity: await readBoundedFile(filePath, maximumBytes, label, deadline),
    });
  } catch (error) {
    return Object.freeze({
      error: boundedText(error?.message ?? error),
      identity: null,
    });
  }
}

function requireExactPayloadIdentities(value, expected, label) {
  const names = [
    "phase3d_cpython_native_metadata_helper.cs",
    "phase3d_cpython_native_metadata_helper.dll",
    "phase3d_cpython_native_metadata_helper_build_provenance.json",
  ];
  const maximumBytes = [131_072, 262_144, 131_072];
  if (!Array.isArray(value) || value.length !== names.length) {
    throw refuse(
      "PAYLOAD_IDENTITY_COUNT",
      `${label} must contain exactly three payload identities`,
    );
  }
  value.forEach((identity, index) => {
    requireExactKeys(
      identity,
      ["byte_count", "name", "sha256"],
      `${label}[${index}]`,
    );
    if (
      !Number.isSafeInteger(identity.byte_count) ||
      identity.byte_count <= 0 ||
      identity.byte_count > maximumBytes[index] ||
      identity.name !== names[index]
    ) {
      throw refuse(
        "PAYLOAD_IDENTITY_BINDING",
        `${label}[${index}] count or fixed name changed`,
      );
    }
    requireSha256(identity.sha256, `${label}[${index}].sha256`);
  });
  if (expected !== null && canonicalJson(value) !== canonicalJson(expected)) {
    throw refuse(
      "PAYLOAD_IDENTITY_CROSSBIND",
      `${label} differs from its expected payload identities`,
    );
  }
}

function requireExactPublicationOutputs(value, expected, label) {
  const names = [
    "phase3d_cpython_native_metadata_helper.cs",
    "phase3d_cpython_native_metadata_helper_build_provenance.json",
    "phase3d_cpython_native_metadata_helper.dll",
  ];
  if (
    !Array.isArray(value) ||
    value.length !== names.length ||
    !Array.isArray(expected) ||
    expected.length !== names.length
  ) {
    throw refuse(
      "PUBLICATION_OUTPUT_COUNT",
      `${label} must contain exactly three output identities`,
    );
  }
  value.forEach((identity, index) => {
    requireExactKeys(
      identity,
      ["byte_count", "name", "path", "sha256"],
      `${label}[${index}]`,
    );
    if (
      !Number.isSafeInteger(identity.byte_count) ||
      identity.byte_count <= 0 ||
      identity.name !== names[index] ||
      identity.path !== expected[index].path ||
      identity.byte_count !== expected[index].byte_count ||
      identity.sha256 !== expected[index].sha256
    ) {
      throw refuse(
        "PUBLICATION_OUTPUT_BINDING",
        `${label}[${index}] path, identity, or fixed order changed`,
      );
    }
    requireSha256(identity.sha256, `${label}[${index}].sha256`);
  });
  if (canonicalJson(value) !== canonicalJson(expected)) {
    throw refuse(
      "PUBLICATION_OUTPUT_CROSSBIND",
      `${label} differs from the exact plan-bound outputs`,
    );
  }
}

async function verifyExecutorResultArtifact(
  result,
  expectedKeys,
  finalPath,
  pendingPath,
  label,
  deadline,
  artifactKind,
  expectedStatus,
  expectedRefusal,
  binding,
  sourceBinding,
  expectedPayloadIdentities = null,
  expectedPublicationOutputs = null,
) {
  requireExactKeys(result, expectedKeys, label);
  if (
    result.result_path !== finalPath ||
    !Number.isSafeInteger(result.result_byte_count) ||
    result.result_byte_count <= 0 ||
    result.result_byte_count > MAX_RECORD_BYTES
  ) {
    throw refuse(
      "EXECUTOR_RESULT_BINDING_MISMATCH",
      `${label} returned path or byte count changed`,
    );
  }
  requireSha256(result.result_sha256, `${label}.result_sha256`);
  await provePathAbsent(
    pendingPath,
    deadline,
    `${label} pending absence before readback`,
  );
  const finalIdentity = await readBoundedFile(
    finalPath,
    MAX_RECORD_BYTES,
    `${label} final readback`,
    deadline,
    1,
  );
  if (
    finalIdentity.path !== finalPath ||
    finalIdentity.size !== result.result_byte_count ||
    finalIdentity.sha256 !== result.result_sha256
  ) {
    throw refuse(
      "EXECUTOR_RESULT_IDENTITY_MISMATCH",
      `${label} returned identity differs from its exact final leaf`,
    );
  }
  await provePathAbsent(
    pendingPath,
    deadline,
    `${label} pending absence after readback`,
  );
  assertDeadline(deadline, `${label} durable parse immediately before`);
  const durableRecord = parseCanonicalRecord(finalIdentity, `${label} durable record`);
  assertDeadline(deadline, `${label} durable parse immediately after`);
  if (artifactKind === "RAW") {
    requireExactKeys(
      durableRecord,
      [
        "action_id",
        "assurance_disclosures",
        "attempt_count",
        "contract_sha256",
        "expected_refusal",
        "mode",
        "payload_identities",
        "rule98_summary",
        "schema",
        "source_envelope_byte_count",
        "source_envelope_path",
        "source_envelope_sha256",
        "status",
      ],
      `${label} durable raw result`,
    );
    if (
      durableRecord.schema !==
        "mrie.phase3d.native_metadata_helper_raw_verification_result.v1" ||
      durableRecord.action_id !== binding.actionId ||
      durableRecord.attempt_count !== binding.attemptCount ||
      durableRecord.mode !== binding.mode ||
      durableRecord.status !== expectedStatus ||
      durableRecord.expected_refusal !== expectedRefusal ||
      result.status !== expectedStatus ||
      result.expected_refusal !== expectedRefusal ||
      durableRecord.source_envelope_path !== sourceBinding.path ||
      durableRecord.source_envelope_byte_count !== sourceBinding.byteCount ||
      durableRecord.source_envelope_sha256 !== sourceBinding.sha256 ||
      durableRecord.assurance_disclosures === null ||
      typeof durableRecord.assurance_disclosures !== "object" ||
      Array.isArray(durableRecord.assurance_disclosures) ||
      durableRecord.rule98_summary === null ||
      typeof durableRecord.rule98_summary !== "object" ||
      Array.isArray(durableRecord.rule98_summary)
    ) {
      throw refuse(
        "EXECUTOR_DURABLE_RAW_BINDING",
        `${label} durable raw-result semantics changed`,
      );
    }
    verifyRawSha(durableRecord,binding,expectedStatus,expectedRefusal,label);
    requireExactPayloadIdentities(
      result.payload_identities,
      expectedPayloadIdentities,
      `${label} returned payload identities`,
    );
    requireExactPayloadIdentities(
      durableRecord.payload_identities,
      result.payload_identities,
      `${label} durable payload identities`,
    );
  } else if (artifactKind === "PUBLICATION") {
    requireExactKeys(
      durableRecord,
      [
        "accepted_entry_terminal",
        "accepted_helper_input_evidence",
        "accepted_transport_terminal",
        "accepted_verification_result",
        "action_id",
        "attempt_count",
        "byte_identical",
        "compile_load_reflect_invoke",
        "expected_outcome",
        "mode",
        "outputs",
        "payload_identities",
        "schema_version",
        "source_envelope",
        "status",
      ],
      `${label} durable publication manifest`,
    );
    requireExactKeys(
      durableRecord.source_envelope,
      ["byte_count", "path", "sha256"],
      `${label} durable source envelope`,
    );
    const expectedOutcome =
      binding.mode === "INERT_TOOLCHAIN_REHEARSAL"
        ? "EXPECTED_NON_PE_REFUSAL_WITH_DISPOSABLE_PUBLICATION_MECHANICS"
        : "CANONICAL_BYTE_IDENTICAL_PUBLICATION_COMPLETE";
    if (
      durableRecord.schema_version !==
        "mrie.phase3d.native_metadata_helper_publication_manifest.v1" ||
      durableRecord.action_id !== binding.actionId ||
      durableRecord.attempt_count !== binding.attemptCount ||
      durableRecord.mode !== binding.mode ||
      durableRecord.status !== expectedStatus ||
      result.status !== expectedStatus ||
      result.expected_refusal !== expectedRefusal ||
      durableRecord.expected_outcome !== expectedOutcome ||
      durableRecord.byte_identical !== true ||
      durableRecord.compile_load_reflect_invoke !== false ||
      durableRecord.source_envelope.path !== sourceBinding.path ||
      durableRecord.source_envelope.byte_count !== sourceBinding.byteCount ||
      durableRecord.source_envelope.sha256 !== sourceBinding.sha256
    ) {
      throw refuse(
        "EXECUTOR_DURABLE_PUBLICATION_BINDING",
        `${label} durable publication semantics changed`,
      );
    }
    requireExactPayloadIdentities(
      durableRecord.payload_identities,
      expectedPayloadIdentities,
      `${label} durable payload identities`,
    );
    requireExactPublicationOutputs(
      durableRecord.outputs,
      expectedPublicationOutputs,
      `${label} durable outputs`,
    );
    requireExactPublicationOutputs(
      result.publication_outputs,
      expectedPublicationOutputs,
      `${label} returned publication outputs`,
    );
    if (
      canonicalJson(durableRecord.outputs) !==
      canonicalJson(result.publication_outputs)
    ) {
      throw refuse(
        "EXECUTOR_DURABLE_OUTPUT_CROSSBIND",
        `${label} durable and returned publication outputs differ`,
      );
    }
  } else {
    throw refuse(
      "EXECUTOR_ARTIFACT_KIND_INVALID",
      `${label} artifact kind is not exact`,
    );
  }
  assertDeadline(deadline, `${label} semantic binding after`);
  return Object.freeze({ identity: finalIdentity, record: durableRecord });
}

async function waitForClockMarker(
  markerPath,
  binding,
  getObservedHostTerminationOutcome,
  deadline,
) {
  while (performance.now() < deadline) {
    const hostTerminationObservedBeforeProbe =
      getObservedHostTerminationOutcome() !== null;
    try {
      const identity = await readBoundedFile(
        markerPath,
        MAX_RECORD_BYTES,
        "entry clock-start marker",
        deadline,
      );
      assertDeadline(deadline, "entry clock marker parse before");
      const record = parseCanonicalRecord(identity, "entry clock-start marker");
      assertDeadline(deadline, "entry clock marker parse after");
      requireExactKeys(
        record,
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
      if (
        record.schema_version !==
          "mrie.phase3d.native_metadata_helper_source_entry_clock_started.v1" ||
        record.status !== "ENTRY_CLOCK_STARTED" ||
        record.stopwatch_semantics !==
          "STOPWATCH_STARTED_BEFORE_MARKER_PUBLICATION" ||
        record.action_id !== binding.actionId ||
        record.attempt_count !== binding.attemptCount ||
        record.mode !== binding.mode ||
        record.plan_sha256 !== binding.planSha256 ||
        record.entrypoint_sha256 !== binding.entrypointSha256 ||
        !Number.isSafeInteger(record.stopwatch_elapsed_milliseconds) ||
        record.stopwatch_elapsed_milliseconds < 0 ||
        record.stopwatch_elapsed_milliseconds >
          ENTRY_CLOCK_MARKER_SECONDS * 1_000
      ) {
        throw refuse("CLOCK_MARKER_BINDING_MISMATCH", "clock marker changed");
      }
      return Object.freeze({
        bytes: identity.size,
        path: markerPath,
        sha256: identity.sha256,
      });
    } catch (error) {
      if (error?.code !== "ENOENT") throw error;
      if (hostTerminationObservedBeforeProbe) {
        throw refuse(
          "HOST_EXITED_BEFORE_CLOCK_MARKER",
          "PowerShell host exited before the entry clock marker became durable",
        );
      }
      if (getObservedHostTerminationOutcome() !== null) continue;
    }
    await new Promise((resolve) => setTimeout(resolve, 25));
  }
  throw refuse("CLOCK_MARKER_DEADLINE", "entry clock marker missed 30 seconds");
}

async function publishClockAcceptance(
  paths,
  binding,
  marker,
  spawnStart,
  publicationDeadline,
  recoveryDeadline,
) {
  assertDeadline(publicationDeadline, "clock acceptance construction before");
  const elapsed = Math.trunc(performance.now() - spawnStart);
  if (elapsed > ENTRY_CLOCK_ACCEPTANCE_SECONDS * 1_000) {
    throw refuse(
      "CLOCK_ACCEPTANCE_DEADLINE",
      "transport clock acceptance missed 30 seconds",
    );
  }
  const record = {
    ack_commit_is_final_linearization: true,
    ack_deadline_seconds: ENTRY_CLOCK_ACCEPTANCE_SECONDS,
    action_id: binding.actionId,
    attempt_count: binding.attemptCount,
    commit_semantics:
      "STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMIC_FINAL_PUBLICATION",
    entry_clock_marker_byte_count: marker.bytes,
    entry_clock_marker_path: marker.path,
    entry_clock_marker_sha256: marker.sha256,
    entrypoint_sha256: binding.entrypointSha256,
    mode: binding.mode,
    plan_sha256: binding.planSha256,
    schema_version:
      "mrie.phase3d.native_metadata_helper_source_entry_clock_accepted.v1",
    staging_admission_elapsed_milliseconds: elapsed,
    status: "ENTRY_CLOCK_ACCEPTED",
    stopwatch_semantics: "TRANSPORT_MONOTONIC_FROM_IMMEDIATELY_BEFORE_SPAWN",
    transport_source_sha256: binding.transportSourceSha256,
  };
  return publishCanonicalRecord(
    paths.clockAcceptancePending,
    paths.clockAcceptance,
    record,
    "entry clock acceptance",
    publicationDeadline,
    recoveryDeadline,
  );
}

/**
 * Run one separately authorized class 0C action.
 *
 * options has exactly { actionId, attemptCount, mode, planSha256 }. The plan is
 * a pre-existing create-once object at the Rule 102 derived path. This function
 * creates only the action namespace and evidence for that one attempt.
 */
export async function runNativeMetadataHelperSourceTransport(options) {
  if (
    moduleInvocationConsumed ||
    invocationGuard === null ||
    !invocationGuard.consume()
  ) {
    throw refuse(
      "TRANSPORT_INVOCATION_REUSED",
      "one ambient Node process may represent only one governed action",
    );
  }
  moduleInvocationConsumed = true;
  requireExactKeys(
    options,
    ["actionId", "attemptCount", "mode", "planSha256"],
    "transport options",
  );
  const actionId = requireActionId(options.actionId);
  const attemptCount = requireAttemptCount(options.attemptCount);
  const planSha256 = requireSha256(options.planSha256, "planSha256");
  const mode = options.mode;
  const config = MODES.get(mode);
  if (config === undefined) {
    throw refuse("INVALID_MODE", "transport mode is not one of the exact three");
  }

  const admissionStart = performance.now();
  const prespawnDeadline =
    admissionStart + PRESPAWN_DEADLINE_SECONDS * 1_000;
  if (
    TRANSPORT_SOURCE_URL_DECORATED ||
    !equalPath(TRANSPORT_SOURCE, EXPECTED_TRANSPORT_SOURCE)
  ) {
    throw refuse(
      "TRANSPORT_SOURCE_PATH_DRIFT",
      "transport source URL/path is not the exact accepted path",
    );
  }
  if (/^0{64}$/.test(EXPECTED_ENTRYPOINT_SHA256)) {
    throw refuse(
      "ENTRYPOINT_IDENTITY_UNSET",
      "the entry-point hash placeholder has not been reconciled",
    );
  }
  await assertExistingDirectPath(
    PROJECT_ROOT,
    "directory",
    true,
    prespawnDeadline,
    "project root",
  );
  const transportBefore = await readBoundedFile(
    TRANSPORT_SOURCE,
    MAX_TRANSPORT_BYTES,
    "transport source",
    prespawnDeadline,
  );
  const entrypointBefore = await readBoundedFile(
    ENTRYPOINT,
    MAX_ENTRYPOINT_BYTES,
    "public entry point",
    prespawnDeadline,
  );
  if (entrypointBefore.sha256 !== EXPECTED_ENTRYPOINT_SHA256) {
    throw refuse("ENTRYPOINT_IDENTITY_DRIFT", "entry-point bytes changed");
  }

  const attemptName = `attempt-${String(attemptCount).padStart(6, "0")}`;
  const planPath = path.win32.join(
    PLANS_ROOT,
    config.slug,
    actionId,
    attemptName,
    "plan.json",
  );
  const planBefore = await readBoundedFile(
    planPath,
    MAX_PLAN_BYTES,
    "action plan",
    prespawnDeadline,
  );
  if (planBefore.sha256 !== planSha256) {
    throw refuse("PLAN_IDENTITY_DRIFT", "action-plan SHA-256 changed");
  }
  assertDeadline(prespawnDeadline, "action plan parse immediately before");
  const actionPlan = parseCanonicalRecord(planBefore, "action plan");
  assertDeadline(prespawnDeadline, "action plan parse immediately after");
  const commonPlanKeys = [
    "action_id",
    "action_root",
    "assurance_acknowledgements",
    "attempt_count",
    "bounds",
    "capture_root",
    "clock_acceptance_deadline_seconds",
    "clock_acceptance_path",
    "clock_acceptance_pending_path",
    "clock_marker_deadline_seconds",
    "clock_started_path",
    "clock_started_pending_path",
    "disposable_root",
    "entry_terminal_path",
    "entry_terminal_pending_path",
    "entrypoint_byte_count",
    "entrypoint_path",
    "entrypoint_sha256",
    "evidence_root",
    "expected_outcome",
    "finalization_reserve_seconds",
    "mode",
    "outer_hard_deadline_seconds",
    "plan_path",
    "prespawn_deadline_seconds",
    "project_root",
    "publisher_byte_count",
    "publisher_path",
    "publisher_sha256",
    "schema_version",
    "source_envelope_byte_count",
    "source_envelope_path",
    "source_envelope_sha256",
    "stderr_capture_path",
    "stdout_capture_path",
    "temp_root",
    "termination_observation_seconds",
    "transport_byte_count",
    "transport_path",
    "transport_sha256",
    "transport_terminal_path",
    "transport_terminal_pending_path",
    "verifier_byte_count",
    "verifier_path",
    "verifier_sha256",
    "work_deadline_seconds",
    "work_root",
  ];
  const modePlanKeys =
    mode === "INERT_TOOLCHAIN_REHEARSAL"
      ? [
          "disposable_binary_output_path",
          "disposable_provenance_output_path",
          "disposable_source_output_path",
          "expected_raw_verifier_status",
          "publication_manifest_path",
          "publication_manifest_pending_path",
          "raw_verification_result_path",
          "raw_verification_result_pending_path",
        ]
      : mode === "RAW_STATIC_VERIFICATION"
        ? [
            "helper_contract",
            "raw_verification_result_path",
            "raw_verification_result_pending_path",
            "source_review_byte_count",
            "source_review_path",
            "source_review_sha256",
          ]
        : [
            "accepted_entry_terminal_byte_count",
            "accepted_entry_terminal_path",
            "accepted_entry_terminal_sha256",
            "accepted_helper_input_evidence_byte_count",
            "accepted_helper_input_evidence_path",
            "accepted_helper_input_evidence_sha256",
            "accepted_helper_input_status",
            "accepted_transport_terminal_byte_count",
            "accepted_transport_terminal_path",
            "accepted_transport_terminal_sha256",
            "accepted_verification_result_byte_count",
            "accepted_verification_result_path",
            "accepted_verification_result_sha256",
            "binary_payload_byte_count",
            "binary_payload_sha256",
            "output_binary_byte_count",
            "output_binary_path",
            "output_binary_sha256",
            "output_provenance_byte_count",
            "output_provenance_path",
            "output_provenance_sha256",
            "output_source_byte_count",
            "output_source_path",
            "output_source_sha256",
            "provenance_payload_byte_count",
            "provenance_payload_sha256",
            "publication_manifest_path",
            "publication_manifest_pending_path",
            "source_payload_byte_count",
            "source_payload_sha256",
          ];
  requireExactKeys(actionPlan, [...commonPlanKeys, ...modePlanKeys], "action plan");
  if (
    actionPlan === null ||
    typeof actionPlan !== "object" ||
    Array.isArray(actionPlan) ||
    actionPlan.schema_version !== config.planSchema ||
    actionPlan.mode !== mode ||
    actionPlan.action_id !== actionId ||
    !Number.isSafeInteger(actionPlan.attempt_count) ||
    actionPlan.attempt_count !== attemptCount ||
    actionPlan.project_root !== PROJECT_ROOT ||
    actionPlan.expected_outcome !== config.expectedEntryStatus ||
    actionPlan.clock_marker_deadline_seconds !== ENTRY_CLOCK_MARKER_SECONDS ||
    actionPlan.clock_acceptance_deadline_seconds !==
      ENTRY_CLOCK_ACCEPTANCE_SECONDS ||
    actionPlan.prespawn_deadline_seconds !== PRESPAWN_DEADLINE_SECONDS ||
    actionPlan.finalization_reserve_seconds !==
      FINALIZATION_RESERVE_SECONDS ||
    actionPlan.termination_observation_seconds !==
      TERMINATION_OBSERVATION_SECONDS ||
    actionPlan.work_deadline_seconds !== config.workSeconds ||
    actionPlan.outer_hard_deadline_seconds !== config.outerSeconds
  ) {
    throw refuse(
      "PLAN_BINDING_MISMATCH",
      "action-plan header, root, outcome, or deadline contract changed",
    );
  }

  const expectedActionRoot = path.win32.join(
    ACTIONS_ROOT,
    config.slug,
    actionId,
    attemptName,
  );
  const expectedWorkRoot = path.win32.join(expectedActionRoot, "work");
  const expectedTempRoot = path.win32.join(expectedActionRoot, "temp");
  const expectedCaptureRoot = path.win32.join(expectedActionRoot, "capture");
  const expectedEvidenceRoot = path.win32.join(expectedActionRoot, "evidence");
  const expectedDisposableRoot =
    mode === "INERT_TOOLCHAIN_REHEARSAL"
      ? path.win32.join(expectedActionRoot, "disposable")
      : "";
  const expectedSourceEnvelope = path.win32.join(
    PROJECT_ROOT,
    mode === "INERT_TOOLCHAIN_REHEARSAL" ? "tests" : "docs",
    mode === "INERT_TOOLCHAIN_REHEARSAL" ? "fixtures" : "manifests",
    mode === "INERT_TOOLCHAIN_REHEARSAL"
      ? "phase3d_cpython_native_metadata_helper_inert_envelope.v1.json"
      : "phase3d_cpython_native_metadata_helper_project_source.v1.json",
  );
  const expectedVerifier = path.win32.join(
    PROJECT_ROOT,
    "scripts",
    "phase3d_cpython_native_metadata_helper_raw_verifier.ps1",
  );
  const expectedPublisher = path.win32.join(
    PROJECT_ROOT,
    "scripts",
    "phase3d_cpython_native_metadata_helper_publisher.ps1",
  );
  const expectedOutputSource = path.win32.join(
    PROJECT_ROOT,
    "scripts",
    "phase3d_cpython_native_metadata_helper.cs",
  );
  const expectedOutputBinary = path.win32.join(
    PROJECT_ROOT,
    "scripts",
    "phase3d_cpython_native_metadata_helper.dll",
  );
  const expectedOutputProvenance = path.win32.join(
    PROJECT_ROOT,
    "docs",
    "manifests",
    "phase3d_cpython_native_metadata_helper_build_provenance.json",
  );
  const boundPlanPaths = Object.freeze({
    actionRoot: requireExactBoundPlanPath(
      actionPlan,
      "action_root",
      expectedActionRoot,
    ),
    clockAcceptance: requireExactBoundPlanPath(
      actionPlan,
      "clock_acceptance_path",
      path.win32.join(expectedEvidenceRoot, "entry-clock-accepted.json"),
    ),
    clockAcceptancePending: requireExactBoundPlanPath(
      actionPlan,
      "clock_acceptance_pending_path",
      path.win32.join(expectedEvidenceRoot, "entry-clock-accepted.json.pending"),
    ),
    clockStarted: requireExactBoundPlanPath(
      actionPlan,
      "clock_started_path",
      path.win32.join(expectedEvidenceRoot, "entry-clock-started.json"),
    ),
    clockStartedPending: requireExactBoundPlanPath(
      actionPlan,
      "clock_started_pending_path",
      path.win32.join(expectedEvidenceRoot, "entry-clock-started.json.pending"),
    ),
    captureRoot: requireExactBoundPlanPath(
      actionPlan,
      "capture_root",
      expectedCaptureRoot,
    ),
    disposableRoot: requireExactBoundPlanPath(
      actionPlan,
      "disposable_root",
      expectedDisposableRoot,
    ),
    disposableBinaryOutput:
      mode === "INERT_TOOLCHAIN_REHEARSAL"
        ? requireExactBoundPlanPath(
            actionPlan,
            "disposable_binary_output_path",
            path.win32.join(
              expectedDisposableRoot,
              "phase3d_cpython_native_metadata_helper.dll",
            ),
          )
        : null,
    disposableProvenanceOutput:
      mode === "INERT_TOOLCHAIN_REHEARSAL"
        ? requireExactBoundPlanPath(
            actionPlan,
            "disposable_provenance_output_path",
            path.win32.join(
              expectedDisposableRoot,
              "phase3d_cpython_native_metadata_helper_build_provenance.json",
            ),
          )
        : null,
    disposableSourceOutput:
      mode === "INERT_TOOLCHAIN_REHEARSAL"
        ? requireExactBoundPlanPath(
            actionPlan,
            "disposable_source_output_path",
            path.win32.join(
              expectedDisposableRoot,
              "phase3d_cpython_native_metadata_helper.cs",
            ),
          )
        : null,
    entryTerminal: requireExactBoundPlanPath(
      actionPlan,
      "entry_terminal_path",
      path.win32.join(expectedEvidenceRoot, "entry-terminal.json"),
    ),
    entryTerminalPending: requireExactBoundPlanPath(
      actionPlan,
      "entry_terminal_pending_path",
      path.win32.join(expectedEvidenceRoot, "entry-terminal.json.pending"),
    ),
    evidenceRoot: requireExactBoundPlanPath(
      actionPlan,
      "evidence_root",
      expectedEvidenceRoot,
    ),
    entrypoint: requireExactBoundPlanPath(
      actionPlan,
      "entrypoint_path",
      ENTRYPOINT,
    ),
    outputBinary:
      mode === "CANONICAL_BYTE_IDENTICAL_PUBLICATION"
        ? requireExactBoundPlanPath(
            actionPlan,
            "output_binary_path",
            expectedOutputBinary,
          )
        : null,
    outputProvenance:
      mode === "CANONICAL_BYTE_IDENTICAL_PUBLICATION"
        ? requireExactBoundPlanPath(
            actionPlan,
            "output_provenance_path",
            expectedOutputProvenance,
          )
        : null,
    outputSource:
      mode === "CANONICAL_BYTE_IDENTICAL_PUBLICATION"
        ? requireExactBoundPlanPath(
            actionPlan,
            "output_source_path",
            expectedOutputSource,
          )
        : null,
    planPath: requireExactBoundPlanPath(actionPlan, "plan_path", planPath),
    publicationManifest:
      mode === "RAW_STATIC_VERIFICATION"
        ? null
        : requireExactBoundPlanPath(
            actionPlan,
            "publication_manifest_path",
            path.win32.join(expectedEvidenceRoot, "publication-manifest.json"),
          ),
    publicationManifestPending:
      mode === "RAW_STATIC_VERIFICATION"
        ? null
        : requireExactBoundPlanPath(
            actionPlan,
            "publication_manifest_pending_path",
            path.win32.join(
              expectedEvidenceRoot,
              "publication-manifest.json.pending",
            ),
          ),
    rawVerificationResult:
      mode === "CANONICAL_BYTE_IDENTICAL_PUBLICATION"
        ? null
        : requireExactBoundPlanPath(
            actionPlan,
            "raw_verification_result_path",
            path.win32.join(expectedEvidenceRoot, "raw-verification-result.json"),
          ),
    rawVerificationResultPending:
      mode === "CANONICAL_BYTE_IDENTICAL_PUBLICATION"
        ? null
        : requireExactBoundPlanPath(
            actionPlan,
            "raw_verification_result_pending_path",
            path.win32.join(
              expectedEvidenceRoot,
              "raw-verification-result.json.pending",
            ),
          ),
    sourceEnvelope: requireExactBoundPlanPath(
      actionPlan,
      "source_envelope_path",
      expectedSourceEnvelope,
    ),
    sourceReview:
      mode === "RAW_STATIC_VERIFICATION"
        ? requireCanonicalBoundPlanPath(actionPlan, "source_review_path")
        : null,
    stderr: requireExactBoundPlanPath(
      actionPlan,
      "stderr_capture_path",
      path.win32.join(expectedCaptureRoot, "stderr.bin"),
    ),
    stdout: requireExactBoundPlanPath(
      actionPlan,
      "stdout_capture_path",
      path.win32.join(expectedCaptureRoot, "stdout.bin"),
    ),
    tempRoot: requireExactBoundPlanPath(
      actionPlan,
      "temp_root",
      expectedTempRoot,
    ),
    transportTerminal: requireExactBoundPlanPath(
      actionPlan,
      "transport_terminal_path",
      path.win32.join(expectedEvidenceRoot, "transport-terminal.json"),
    ),
    transportTerminalPending: requireExactBoundPlanPath(
      actionPlan,
      "transport_terminal_pending_path",
      path.win32.join(expectedEvidenceRoot, "transport-terminal.json.pending"),
    ),
    transportSource: requireExactBoundPlanPath(
      actionPlan,
      "transport_path",
      EXPECTED_TRANSPORT_SOURCE,
    ),
    verifier: requireExactBoundPlanPath(
      actionPlan,
      "verifier_path",
      mode === "CANONICAL_BYTE_IDENTICAL_PUBLICATION"
        ? ""
        : expectedVerifier,
    ),
    publisher: requireExactBoundPlanPath(
      actionPlan,
      "publisher_path",
      mode === "RAW_STATIC_VERIFICATION" ? "" : expectedPublisher,
    ),
    acceptedEntryTerminal:
      mode === "CANONICAL_BYTE_IDENTICAL_PUBLICATION"
        ? requireCanonicalBoundPlanPath(actionPlan, "accepted_entry_terminal_path")
        : null,
    acceptedHelperInputEvidence:
      mode === "CANONICAL_BYTE_IDENTICAL_PUBLICATION"
        ? requireCanonicalBoundPlanPath(
            actionPlan,
            "accepted_helper_input_evidence_path",
          )
        : null,
    acceptedTransportTerminal:
      mode === "CANONICAL_BYTE_IDENTICAL_PUBLICATION"
        ? requireCanonicalBoundPlanPath(
            actionPlan,
            "accepted_transport_terminal_path",
          )
        : null,
    acceptedVerificationResult:
      mode === "CANONICAL_BYTE_IDENTICAL_PUBLICATION"
        ? requireCanonicalBoundPlanPath(
            actionPlan,
            "accepted_verification_result_path",
          )
        : null,
    workRoot: requireExactBoundPlanPath(
      actionPlan,
      "work_root",
      expectedWorkRoot,
    ),
  });
  const governedPathSet = new Set();
  for (const governedPath of Object.values(boundPlanPaths)) {
    if (typeof governedPath !== "string" || governedPath.length === 0) continue;
    const comparisonKey = governedPath.toUpperCase();
    if (governedPathSet.has(comparisonKey)) {
      throw refuse(
        "PLAN_PATH_COLLISION",
        "two governed plan paths collide before process creation",
      );
    }
    governedPathSet.add(comparisonKey);
  }
  if (
    actionPlan.entrypoint_byte_count !== entrypointBefore.size ||
    actionPlan.entrypoint_sha256 !== entrypointBefore.sha256 ||
    actionPlan.transport_byte_count !== transportBefore.size ||
    actionPlan.transport_sha256 !== transportBefore.sha256 ||
    !Number.isSafeInteger(actionPlan.source_envelope_byte_count) ||
    actionPlan.source_envelope_byte_count <= 0 ||
    actionPlan.source_envelope_byte_count > 1_048_576
  ) {
    throw refuse(
      "PLAN_SOURCE_IDENTITY_BINDING",
      "plan source byte counts or accepted source identities changed",
    );
  }
  requireSha256(
    actionPlan.source_envelope_sha256,
    "actionPlan.source_envelope_sha256",
  );
  const roots = await createActionDirectories(
    mode,
    actionId,
    attemptCount,
    prespawnDeadline,
  );
  if (
    roots.actionRoot !== boundPlanPaths.actionRoot ||
    roots.workRoot !== boundPlanPaths.workRoot ||
    roots.tempRoot !== boundPlanPaths.tempRoot ||
    roots.captureRoot !== boundPlanPaths.captureRoot ||
    roots.evidenceRoot !== boundPlanPaths.evidenceRoot ||
    (roots.disposableRoot ?? "") !== boundPlanPaths.disposableRoot
  ) {
    throw refuse(
      "ACTION_ROOT_BINDING_MISMATCH",
      "created action directories differ from the exact plan-bound roots",
    );
  }
  assertDeadline(prespawnDeadline, "pre-spawn admission after directories");

  const paths = Object.freeze({
    clockAcceptance: boundPlanPaths.clockAcceptance,
    clockAcceptancePending: boundPlanPaths.clockAcceptancePending,
    clockStarted: boundPlanPaths.clockStarted,
    clockStartedPending: boundPlanPaths.clockStartedPending,
    entryTerminal: boundPlanPaths.entryTerminal,
    entryTerminalPending: boundPlanPaths.entryTerminalPending,
    publicationManifest: boundPlanPaths.publicationManifest,
    publicationManifestPending: boundPlanPaths.publicationManifestPending,
    rawVerificationResult: boundPlanPaths.rawVerificationResult,
    rawVerificationResultPending: boundPlanPaths.rawVerificationResultPending,
    stderr: boundPlanPaths.stderr,
    stdout: boundPlanPaths.stdout,
    transportTerminal: boundPlanPaths.transportTerminal,
    transportTerminalPending: boundPlanPaths.transportTerminalPending,
  });
  let stderrHandle;
  assertDeadline(prespawnDeadline, "stdout capture open before");
  const stdoutHandle = await open(paths.stdout, "wx+");
  try {
    assertDeadline(prespawnDeadline, "stdout capture open after");
    assertDeadline(prespawnDeadline, "stderr capture open before");
    stderrHandle = await open(paths.stderr, "wx+");
    try {
      assertDeadline(prespawnDeadline, "stderr capture open after");
    } catch (error) {
      await closeFileHandleWithDeadline(
        stderrHandle,
        prespawnDeadline,
        "stderr capture",
        true,
      );
      throw error;
    }
  } catch (error) {
    await closeFileHandleWithDeadline(
      stdoutHandle,
      prespawnDeadline,
      "stdout capture",
      true,
    );
    throw error;
  }

  const binding = Object.freeze({
    actionId,
    attemptCount,
    entrypointSha256: entrypointBefore.sha256,
    mode,
    planSha256,
    transportSourceSha256: transportBefore.sha256,
  });
  const environment = Object.freeze({
    MRIE_HELPER_SOURCE_ACTION_ID: actionId,
    MRIE_HELPER_SOURCE_ATTEMPT_COUNT: String(attemptCount),
    MRIE_HELPER_SOURCE_ENTRYPOINT_SHA256: entrypointBefore.sha256,
    MRIE_HELPER_SOURCE_MODE: mode,
    MRIE_HELPER_SOURCE_PLAN_SHA256: planSha256,
    MRIE_HELPER_SOURCE_TRANSPORT_SHA256: transportBefore.sha256,
    PATHEXT: ".MRIE_DISABLED",
    Path: roots.tempRoot,
    PSExecutionPolicyPreference: "Bypass",
    PSModulePath: roots.tempRoot,
    SystemDrive: "C:",
    SystemRoot: "C:\\Windows",
    TEMP: roots.tempRoot,
    TMP: roots.tempRoot,
    WINDIR: "C:\\Windows",
  });
  const argumentsVector = [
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
  ];

  if (performance.now() >= prespawnDeadline) {
    const prespawnError = refuse(
      "PRESPAWN_DEADLINE",
      "pre-spawn admission exceeded 300 seconds immediately before launch",
    );
    await closeFileHandlesWithDeadline(
      [
        { handle: stdoutHandle, label: "stdout capture" },
        { handle: stderrHandle, label: "stderr capture" },
      ],
      prespawnDeadline,
      true,
    );
    throw prespawnError;
  }

  const spawnStart = performance.now();
  const outerDeadline = spawnStart + config.outerSeconds * 1_000;
  const hostTerminationDeadline =
    outerDeadline - FINALIZATION_RESERVE_SECONDS * 1_000;
  const hostCancellationDeadline =
    hostTerminationDeadline - TERMINATION_OBSERVATION_SECONDS * 1_000;
  const terminalPublicationDeadline =
    outerDeadline - TERMINATION_OBSERVATION_SECONDS * 1_000;
  const terminalRecoveryDeadline = outerDeadline;
  let child;
  try {
    assertDeadline(prespawnDeadline, "PowerShell spawn immediately before");
    child = spawn(POWERSHELL_HOST, argumentsVector, {
      cwd: PROJECT_ROOT,
      env: environment,
      shell: false,
      stdio: ["ignore", "pipe", "pipe"],
      windowsHide: true,
    });
    assertDeadline(outerDeadline, "PowerShell spawn immediately after");
  } catch (error) {
    await closeFileHandlesWithDeadline(
      [
        { handle: stdoutHandle, label: "stdout capture" },
        { handle: stderrHandle, label: "stderr capture" },
      ],
      prespawnDeadline,
      true,
    );
    throw error;
  }

  let spawnError = null;
  child.once("error", (error) => {
    spawnError = error;
  });
  let observedExitOutcome = null;
  let observedCloseOutcome = null;
  child.once("exit", (code, signal) => {
    observedExitOutcome = Object.freeze({ code, signal });
  });
  const closed = new Promise((resolve) => {
    child.once("close", (code, signal) => {
      observedCloseOutcome = Object.freeze({ code, signal });
      resolve(observedCloseOutcome);
    });
  });
  let cancellationRequested = false;
  let cancellationObservationTimer = null;
  let resolveCancellationObservation;
  const cancellationObservationExpired = new Promise((resolve) => {
    resolveCancellationObservation = resolve;
  });
  const cancel = () => {
    if (observedExitOutcome !== null || observedCloseOutcome !== null) return;
    if (cancellationRequested) return;
    cancellationRequested = true;
    try {
      child.kill();
    } catch {
      // Ambiguous termination is handled below; no containment is claimed.
    }
    cancellationObservationTimer = setTimeout(
      () => resolveCancellationObservation(null),
      TERMINATION_OBSERVATION_SECONDS * 1_000,
    );
  };
  const stdoutCapture = consumeCapture(
    child.stdout,
    stdoutHandle,
    MAX_STDOUT_BYTES,
    cancel,
    hostTerminationDeadline,
  );
  const stderrCapture = consumeCapture(
    child.stderr,
    stderrHandle,
    MAX_STDERR_BYTES,
    cancel,
    hostTerminationDeadline,
  );
  const hardTimer = setTimeout(
    cancel,
    Math.max(0, hostCancellationDeadline - performance.now()),
  );

  let marker = null;
  let acceptance = null;
  let actionInputBindings = null;
  let handshakeError = null;
  try {
    marker = await waitForClockMarker(
      paths.clockStarted,
      binding,
      () => observedCloseOutcome ?? observedExitOutcome,
      spawnStart + ENTRY_CLOCK_MARKER_SECONDS * 1_000,
    );
    actionInputBindings = await bindExactActionInputsBeforeAcceptance(
      actionPlan,
      boundPlanPaths,
      mode,
      spawnStart + ENTRY_CLOCK_ACCEPTANCE_SECONDS * 1_000,
    );
    acceptance = await publishClockAcceptance(
      paths,
      binding,
      marker,
      spawnStart,
      spawnStart + ENTRY_CLOCK_ACCEPTANCE_SECONDS * 1_000,
      spawnStart +
        (ENTRY_CLOCK_ACCEPTANCE_SECONDS + TERMINATION_OBSERVATION_SECONDS) * 1_000,
    );
  } catch (error) {
    handshakeError = error;
    if (observedExitOutcome === null && observedCloseOutcome === null) cancel();
  }

  let hostTerminationDeadlineTimer;
  const hostTerminationDeadlineExpired = new Promise((resolve) => {
    hostTerminationDeadlineTimer = setTimeout(
      () => resolve(null),
      Math.max(0, hostTerminationDeadline - performance.now()),
    );
  });
  const closeOutcome = await Promise.race([
    closed,
    cancellationObservationExpired,
    hostTerminationDeadlineExpired,
  ]);
  clearTimeout(hardTimer);
  clearTimeout(hostTerminationDeadlineTimer);
  if (cancellationObservationTimer !== null) {
    clearTimeout(cancellationObservationTimer);
  }
  if (closeOutcome === null) {
    const terminationError = refuse(
      "AMBIGUOUS_HOST_TERMINATION",
      "PowerShell termination was not observed before the exact 300-second finalization reserve; no transport terminal may claim completion",
    );
    destroyStreamsWithDeadline(
      [
        { stream: child.stdout, label: "stdout capture stream" },
        { stream: child.stderr, label: "stderr capture stream" },
      ],
      terminalRecoveryDeadline,
      true,
    );
    await Promise.allSettled([stdoutCapture, stderrCapture]);
    throw terminationError;
  }

  let captureDeadlineTimer;
  const captureSettled = await Promise.race([
    Promise.allSettled([stdoutCapture, stderrCapture]),
    new Promise((resolve) => {
      captureDeadlineTimer = setTimeout(
        () => resolve(null),
        Math.max(0, hostTerminationDeadline - performance.now()),
      );
    }),
  ]);
  clearTimeout(captureDeadlineTimer);
  if (captureSettled === null) {
    const captureError = refuse(
      "CAPTURE_FINALIZATION_DEADLINE",
      "capture finalization did not complete before the exact 300-second finalization reserve",
    );
    destroyStreamsWithDeadline(
      [
        { stream: child.stdout, label: "stdout capture stream" },
        { stream: child.stderr, label: "stderr capture stream" },
      ],
      terminalRecoveryDeadline,
      true,
    );
    await Promise.allSettled([stdoutCapture, stderrCapture]);
    throw captureError;
  }
  const stdoutResult =
    captureSettled[0].status === "fulfilled"
      ? captureSettled[0].value
      : Object.freeze({
          bytes: 0,
          dev: null,
          ino: null,
          nlink: null,
          overflow: true,
          sha256: null,
        });
  const stderrResult =
    captureSettled[1].status === "fulfilled"
      ? captureSettled[1].value
      : Object.freeze({
          bytes: 0,
          dev: null,
          ino: null,
          nlink: null,
          overflow: true,
          sha256: null,
        });
  const captureError =
    captureSettled[0].status === "rejected" ||
    captureSettled[1].status === "rejected"
      ? boundedText(
          captureSettled
            .filter((item) => item.status === "rejected")
            .map((item) => item.reason?.message ?? item.reason)
            .join(" | "),
        )
      : null;
  const finalizationReserveViolated =
    performance.now() >= hostTerminationDeadline;
  const stdoutRead = await readFinalIdentity(
    paths.stdout,
    MAX_STDOUT_BYTES,
    "stdout",
    terminalPublicationDeadline,
  );
  const stderrRead = await readFinalIdentity(
    paths.stderr,
    MAX_STDERR_BYTES,
    "stderr",
    terminalPublicationDeadline,
  );
  const transportAfterRead = await readFinalIdentity(
    TRANSPORT_SOURCE,
    MAX_TRANSPORT_BYTES,
    "transport source final",
    terminalPublicationDeadline,
  );
  const entrypointAfterRead = await readFinalIdentity(
    ENTRYPOINT,
    MAX_ENTRYPOINT_BYTES,
    "entry point final",
    terminalPublicationDeadline,
  );
  const planAfterRead = await readFinalIdentity(
    boundPlanPaths.planPath,
    MAX_PLAN_BYTES,
    "plan final",
    terminalPublicationDeadline,
  );
  const stdout = stdoutRead.identity;
  const stderr = stderrRead.identity;
  const transportAfter = transportAfterRead.identity;
  const entrypointAfter = entrypointAfterRead.identity;
  const planAfter = planAfterRead.identity;

  let entryTerminal = null;
  let entryTerminalIdentity = null;
  let entryTerminalError = null;
  try {
    entryTerminalIdentity = await readBoundedFile(
      paths.entryTerminal,
      MAX_RECORD_BYTES,
      "entry terminal",
      terminalPublicationDeadline,
    );
    assertDeadline(terminalPublicationDeadline, "entry terminal parse before");
    entryTerminal = parseCanonicalRecord(entryTerminalIdentity, "entry terminal");
    assertDeadline(terminalPublicationDeadline, "entry terminal parse after");
    if (entryTerminal.status === config.expectedEntryStatus) {
      requireExactKeys(
        entryTerminal,
        [
          "action_id",
          "attempt_count",
          "candidate_disposition",
          "completed_at_utc",
          "disclosures",
          "elapsed_milliseconds",
          "entry_clock_acceptance",
          "entry_clock_marker",
          "entrypoint_sha256",
          "executor_result",
          "executor_source_identities",
          "mode",
          "plan_sha256",
          "schema_version",
          "status",
          "terminal_commit",
          "transport_source_sha256",
          "work_deadline_seconds",
        ],
        "successful entry terminal",
      );
    } else if (entryTerminal.status === "FAIL_CLOSED") {
      requireExactKeys(
        entryTerminal,
        [
          "action_id",
          "attempt_count",
          "candidate_disposition",
          "completed_at_utc",
          "disclosures",
          "elapsed_milliseconds",
          "entry_clock_acceptance",
          "entry_clock_marker",
          "error_detail",
          "error_type",
          "executor_result",
          "mode",
          "plan_sha256",
          "schema_version",
          "status",
        ],
        "fail-closed entry terminal",
      );
    } else {
      throw refuse(
        "ENTRY_TERMINAL_STATUS_MISMATCH",
        "entry terminal status is neither the exact mode success status nor FAIL_CLOSED",
      );
    }
    if (
      entryTerminal.schema_version !==
        "mrie.phase3d.native_metadata_helper_source_entry_terminal.v1" ||
      entryTerminal.action_id !== actionId ||
      entryTerminal.attempt_count !== attemptCount ||
      entryTerminal.mode !== mode ||
      entryTerminal.plan_sha256 !== planSha256
    ) {
      throw refuse("ENTRY_TERMINAL_BINDING_MISMATCH", "entry terminal changed");
    }
    if (entryTerminal.status === "FAIL_CLOSED") {
      const failureMarkerExact =
        marker === null
          ? entryTerminal.entry_clock_marker === null
          : entryTerminal.entry_clock_marker !== null &&
            typeof entryTerminal.entry_clock_marker === "object" &&
            !Array.isArray(entryTerminal.entry_clock_marker) &&
            entryTerminal.entry_clock_marker.bytes === marker.bytes &&
            entryTerminal.entry_clock_marker.path === marker.path &&
            entryTerminal.entry_clock_marker.sha256 === marker.sha256 &&
            entryTerminal.entry_clock_marker.status ===
              "STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMICALLY_PUBLISHED";
      const failureAcceptanceExact =
        acceptance === null
          ? entryTerminal.entry_clock_acceptance === null
          : entryTerminal.entry_clock_acceptance !== null &&
            typeof entryTerminal.entry_clock_acceptance === "object" &&
            !Array.isArray(entryTerminal.entry_clock_acceptance) &&
            entryTerminal.entry_clock_acceptance.bytes === acceptance.size &&
            entryTerminal.entry_clock_acceptance.path === acceptance.path &&
            entryTerminal.entry_clock_acceptance.sha256 === acceptance.sha256 &&
            entryTerminal.entry_clock_acceptance.status ===
              "ENTRY_CLOCK_ACCEPTANCE_EXACTLY_VALIDATED";
      if (
        entryTerminal.candidate_disposition !==
          "NATIVE_METADATA_HELPER_SOURCE_TOOLCHAIN_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED" ||
        canonicalJson(entryTerminal.disclosures) !==
          canonicalJson(RESULT_DISCLOSURES) ||
        typeof entryTerminal.completed_at_utc !== "string" ||
        entryTerminal.completed_at_utc.length === 0 ||
        entryTerminal.completed_at_utc.length > 64 ||
        !Number.isSafeInteger(entryTerminal.elapsed_milliseconds) ||
        entryTerminal.elapsed_milliseconds < 0 ||
        entryTerminal.elapsed_milliseconds >
          (config.workSeconds + FINALIZATION_RESERVE_SECONDS) * 1_000 ||
        typeof entryTerminal.error_detail !== "string" ||
        entryTerminal.error_detail.length === 0 ||
        entryTerminal.error_detail.length > 1_024 ||
        typeof entryTerminal.error_type !== "string" ||
        entryTerminal.error_type.length === 0 ||
        entryTerminal.error_type.length > 1_024 ||
        !(
          entryTerminal.executor_result === null ||
          (typeof entryTerminal.executor_result === "object" &&
            !Array.isArray(entryTerminal.executor_result))
        ) ||
        !failureMarkerExact ||
        !failureAcceptanceExact
      ) {
        throw refuse(
          "ENTRY_FAILURE_TERMINAL_BINDING_MISMATCH",
          "fail-closed entry terminal semantics or clock bindings changed",
        );
      }
      entryTerminalError = boundedText(
        `${entryTerminal.error_type}: ${entryTerminal.error_detail}`,
      );
    }
  } catch (error) {
    entryTerminal = null;
    entryTerminalIdentity = null;
    entryTerminalError = boundedText(error?.message ?? error);
  }

  let entryExecutorEvidenceExact = false;
  if (
    entryTerminal !== null &&
    entryTerminal.status === config.expectedEntryStatus
  ) {
    try {
      if (actionInputBindings === null) {
        throw refuse(
          "ACTION_INPUT_BINDING_MISSING",
          "the exact post-marker input binding did not complete",
        );
      }
      const sourceBinding = Object.freeze({
        byteCount: actionInputBindings.sourceEnvelope.size,
        path: actionInputBindings.sourceEnvelope.path,
        sha256: actionInputBindings.sourceEnvelope.declaredSha256,
      });
      const canonicalPayloadIdentities =
        mode === "CANONICAL_BYTE_IDENTICAL_PUBLICATION"
          ? Object.freeze([
              Object.freeze({
                byte_count: actionPlan.source_payload_byte_count,
                name: "phase3d_cpython_native_metadata_helper.cs",
                sha256: actionPlan.source_payload_sha256,
              }),
              Object.freeze({
                byte_count: actionPlan.binary_payload_byte_count,
                name: "phase3d_cpython_native_metadata_helper.dll",
                sha256: actionPlan.binary_payload_sha256,
              }),
              Object.freeze({
                byte_count: actionPlan.provenance_payload_byte_count,
                name:
                  "phase3d_cpython_native_metadata_helper_build_provenance.json",
                sha256: actionPlan.provenance_payload_sha256,
              }),
            ])
          : null;
      const rawResultKeys = [
        "expected_refusal",
        "payload_identities",
        "result_byte_count",
        "result_path",
        "result_sha256",
        "status",
      ];
      const publicationResultKeys = [
        "expected_refusal",
        "publication_outputs",
        "result_byte_count",
        "result_path",
        "result_sha256",
        "status",
      ];
      if (mode === "INERT_TOOLCHAIN_REHEARSAL") {
        requireExactKeys(
          entryTerminal.executor_result,
          ["publication", "raw_verification", "status"],
          "inert executor result",
        );
        await verifyExecutorResultArtifact(
          entryTerminal.executor_result.raw_verification,
          rawResultKeys,
          paths.rawVerificationResult,
          paths.rawVerificationResultPending,
          "inert raw-verification result",
          terminalPublicationDeadline,
          "RAW",
          "EXPECTED_NON_PE_REFUSAL",
          true,
          binding,
          sourceBinding,
        );
        const inertPayloadIdentities =
          entryTerminal.executor_result.raw_verification.payload_identities;
        const inertPublicationOutputs = Object.freeze([
          Object.freeze({
            byte_count: inertPayloadIdentities[0].byte_count,
            name: "phase3d_cpython_native_metadata_helper.cs",
            path: boundPlanPaths.disposableSourceOutput,
            sha256: inertPayloadIdentities[0].sha256,
          }),
          Object.freeze({
            byte_count: inertPayloadIdentities[2].byte_count,
            name:
              "phase3d_cpython_native_metadata_helper_build_provenance.json",
            path: boundPlanPaths.disposableProvenanceOutput,
            sha256: inertPayloadIdentities[2].sha256,
          }),
          Object.freeze({
            byte_count: inertPayloadIdentities[1].byte_count,
            name: "phase3d_cpython_native_metadata_helper.dll",
            path: boundPlanPaths.disposableBinaryOutput,
            sha256: inertPayloadIdentities[1].sha256,
          }),
        ]);
        await verifyExecutorResultArtifact(
          entryTerminal.executor_result.publication,
          publicationResultKeys,
          paths.publicationManifest,
          paths.publicationManifestPending,
          "inert publication manifest",
          terminalPublicationDeadline,
          "PUBLICATION",
          "INERT_PUBLICATION_PROVED",
          false,
          binding,
          sourceBinding,
          inertPayloadIdentities,
          inertPublicationOutputs,
        );
        if (
          entryTerminal.executor_result.status !== config.expectedEntryStatus ||
          entryTerminal.executor_result.raw_verification.status !==
            "EXPECTED_NON_PE_REFUSAL" ||
          entryTerminal.executor_result.raw_verification.expected_refusal !== true ||
          entryTerminal.executor_result.publication.status !==
            "INERT_PUBLICATION_PROVED" ||
          entryTerminal.executor_result.publication.expected_refusal !== false
        ) {
          throw refuse(
            "INERT_EXECUTOR_RESULT_MISMATCH",
            "inert executor status or refusal disposition changed",
          );
        }
      } else if (mode === "RAW_STATIC_VERIFICATION") {
        await verifyExecutorResultArtifact(
          entryTerminal.executor_result,
          rawResultKeys,
          paths.rawVerificationResult,
          paths.rawVerificationResultPending,
          "raw-verification result",
          terminalPublicationDeadline,
          "RAW",
          "SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE",
          false,
          binding,
          sourceBinding,
        );
        if (
          entryTerminal.executor_result.status !== config.expectedEntryStatus ||
          entryTerminal.executor_result.expected_refusal !== false
        ) {
          throw refuse(
            "RAW_EXECUTOR_RESULT_MISMATCH",
            "raw executor status or refusal disposition changed",
          );
        }
      } else {
        requireExactKeys(
          entryTerminal.executor_result,
          ["publication", "status"],
          "canonical publication executor result",
        );
        const canonicalPublicationOutputs = Object.freeze([
          Object.freeze({
            byte_count: actionPlan.output_source_byte_count,
            name: "phase3d_cpython_native_metadata_helper.cs",
            path: boundPlanPaths.outputSource,
            sha256: actionPlan.output_source_sha256,
          }),
          Object.freeze({
            byte_count: actionPlan.output_provenance_byte_count,
            name:
              "phase3d_cpython_native_metadata_helper_build_provenance.json",
            path: boundPlanPaths.outputProvenance,
            sha256: actionPlan.output_provenance_sha256,
          }),
          Object.freeze({
            byte_count: actionPlan.output_binary_byte_count,
            name: "phase3d_cpython_native_metadata_helper.dll",
            path: boundPlanPaths.outputBinary,
            sha256: actionPlan.output_binary_sha256,
          }),
        ]);
        await verifyExecutorResultArtifact(
          entryTerminal.executor_result.publication,
          publicationResultKeys,
          paths.publicationManifest,
          paths.publicationManifestPending,
          "canonical publication manifest",
          terminalPublicationDeadline,
          "PUBLICATION",
          "CANONICAL_BYTE_IDENTICAL_PUBLICATION_COMPLETE",
          false,
          binding,
          sourceBinding,
          canonicalPayloadIdentities,
          canonicalPublicationOutputs,
        );
        if (
          entryTerminal.executor_result.status !== config.expectedEntryStatus ||
          entryTerminal.executor_result.publication.status !==
            "CANONICAL_BYTE_IDENTICAL_PUBLICATION_COMPLETE" ||
          entryTerminal.executor_result.publication.expected_refusal !== false
        ) {
          throw refuse(
            "CANONICAL_EXECUTOR_RESULT_MISMATCH",
            "canonical publisher status or refusal disposition changed",
          );
        }
      }
      entryExecutorEvidenceExact = true;
    } catch (error) {
      entryTerminalError = boundedText(error?.message ?? error);
    }
  }

  const entryClockEvidenceExact =
    entryTerminal !== null &&
    entryExecutorEvidenceExact &&
    marker !== null &&
    acceptance !== null &&
    entryTerminal.entrypoint_sha256 === entrypointBefore.sha256 &&
    entryTerminal.transport_source_sha256 === transportBefore.sha256 &&
    entryTerminal.entry_clock_marker !== null &&
    typeof entryTerminal.entry_clock_marker === "object" &&
    !Array.isArray(entryTerminal.entry_clock_marker) &&
    entryTerminal.entry_clock_marker.bytes === marker.bytes &&
    entryTerminal.entry_clock_marker.path === marker.path &&
    entryTerminal.entry_clock_marker.sha256 === marker.sha256 &&
    entryTerminal.entry_clock_marker.status ===
      "STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMICALLY_PUBLISHED" &&
    entryTerminal.entry_clock_acceptance !== null &&
    typeof entryTerminal.entry_clock_acceptance === "object" &&
    !Array.isArray(entryTerminal.entry_clock_acceptance) &&
    entryTerminal.entry_clock_acceptance.bytes === acceptance.size &&
    entryTerminal.entry_clock_acceptance.path === acceptance.path &&
    entryTerminal.entry_clock_acceptance.sha256 === acceptance.sha256 &&
    entryTerminal.entry_clock_acceptance.status ===
      "ENTRY_CLOCK_ACCEPTANCE_EXACTLY_VALIDATED" &&
    entryTerminal.executor_result !== null &&
    typeof entryTerminal.executor_result === "object" &&
    !Array.isArray(entryTerminal.executor_result) &&
    entryTerminal.executor_result.status === config.expectedEntryStatus &&
    Number.isSafeInteger(entryTerminal.elapsed_milliseconds) &&
    entryTerminal.elapsed_milliseconds >= 0 &&
    entryTerminal.elapsed_milliseconds <=
      (config.workSeconds + FINALIZATION_RESERVE_SECONDS) * 1_000 &&
    entryTerminal.work_deadline_seconds === config.workSeconds &&
    entryTerminal.terminal_commit !== null &&
    typeof entryTerminal.terminal_commit === "object" &&
    !Array.isArray(entryTerminal.terminal_commit) &&
    entryTerminal.terminal_commit.commit_semantics ===
      "STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMIC_FINAL_PUBLICATION" &&
    entryTerminal.terminal_commit.final_path === paths.entryTerminal &&
    entryTerminal.terminal_commit.pending_path === paths.entryTerminalPending &&
    entryTerminal.terminal_commit.synchronous_operation_preemption === false &&
    entryTerminal.terminal_commit.terminal_commit_is_final_linearization ===
      false;

  const outerDeadlineExpiredAtTerminal =
    performance.now() - spawnStart >= config.outerSeconds * 1_000;
  const complete =
    closeOutcome.code === 0 &&
    closeOutcome.signal === null &&
    spawnError === null &&
    !cancellationRequested &&
    !finalizationReserveViolated &&
    !outerDeadlineExpiredAtTerminal &&
    handshakeError === null &&
    marker !== null &&
    acceptance !== null &&
    captureError === null &&
    !stdoutResult.overflow &&
    !stderrResult.overflow &&
    stdout !== null &&
    stderr !== null &&
    stdout.size === stdoutResult.bytes &&
    stdout.dev === stdoutResult.dev &&
    stdout.ino === stdoutResult.ino &&
    stdout.nlink === stdoutResult.nlink &&
    stdout.sha256 === stdoutResult.sha256 &&
    stderr.size === stderrResult.bytes &&
    stderr.dev === stderrResult.dev &&
    stderr.ino === stderrResult.ino &&
    stderr.nlink === stderrResult.nlink &&
    stderr.sha256 === stderrResult.sha256 &&
    transportAfter !== null &&
    entrypointAfter !== null &&
    planAfter !== null &&
    transportAfter.sha256 === transportBefore.sha256 &&
    entrypointAfter.sha256 === entrypointBefore.sha256 &&
    planAfter.sha256 === planBefore.sha256 &&
    planAfter.bytes.equals(planBefore.bytes) &&
    entryTerminal !== null &&
    entryClockEvidenceExact &&
    entryTerminal.status === config.expectedEntryStatus;

  assertDeadline(
    terminalPublicationDeadline,
    "transport terminal construction before",
  );
  const terminal = {
    action_id: actionId,
    assurance: {
      classification: "UNAUTHENTICATED_BOOTSTRAP_ORCHESTRATION_ASSUMPTION",
      evidence_source: "NOT_INDEPENDENT_EVIDENCE_SOURCE",
      supervisor_status: "NOT_ACCEPTED_SUPERVISOR",
    },
    attempt_count: attemptCount,
    candidate_disposition:
      "NATIVE_METADATA_HELPER_SOURCE_TOOLCHAIN_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED",
    capture: {
      capture_error: captureError,
      stderr_byte_count: stderr === null ? null : stderr.size,
      stderr_final_read_error: stderrRead.error,
      stderr_overflow: stderrResult.overflow,
      stderr_sha256: stderr === null ? null : stderr.sha256,
      stdout_byte_count: stdout === null ? null : stdout.size,
      stdout_final_read_error: stdoutRead.error,
      stdout_overflow: stdoutResult.overflow,
      stdout_sha256: stdout === null ? null : stdout.sha256,
    },
    completed_at_utc: new Date().toISOString(),
    deadlines: {
      entry_clock_acceptance_seconds: ENTRY_CLOCK_ACCEPTANCE_SECONDS,
      entry_clock_marker_seconds: ENTRY_CLOCK_MARKER_SECONDS,
      finalization_reserve_seconds: FINALIZATION_RESERVE_SECONDS,
      outer_hard_seconds: config.outerSeconds,
      outer_hard_expired_at_terminal: outerDeadlineExpiredAtTerminal,
      prespawn_seconds: PRESPAWN_DEADLINE_SECONDS,
      termination_observation_seconds: TERMINATION_OBSERVATION_SECONDS,
      work_seconds: config.workSeconds,
    },
    disclosures: RESULT_DISCLOSURES,
    entry_clock_acceptance:
      acceptance === null
        ? null
        : {
            byte_count: acceptance.size,
            path: acceptance.path,
            sha256: acceptance.sha256,
          },
    entry_clock_marker: marker,
    entry_clock_error:
      handshakeError === null ? null : boundedText(handshakeError.message),
    entry_clock_consumption_exact: entryClockEvidenceExact,
    entry_terminal_error: entryTerminalError,
    entry_terminal_identity:
      entryTerminalIdentity === null
        ? null
        : {
            byte_count: entryTerminalIdentity.size,
            path: paths.entryTerminal,
            sha256: entryTerminalIdentity.sha256,
          },
    entrypoint_final_read_error: entrypointAfterRead.error,
    entrypoint_sha256_after:
      entrypointAfter === null ? null : entrypointAfter.sha256,
    entrypoint_sha256_before: entrypointBefore.sha256,
    host: {
      absolute_path: POWERSHELL_HOST,
      exit_code: closeOutcome.code,
      observed_termination: true,
      termination_requested: cancellationRequested,
      signal: closeOutcome.signal,
      spawn_error: spawnError === null ? null : boundedText(spawnError.message),
    },
    mode,
    plan_final_read_error: planAfterRead.error,
    plan_sha256_after: planAfter === null ? null : planAfter.sha256,
    plan_sha256_before: planBefore.sha256,
    schema_version:
      "mrie.phase3d.native_metadata_helper_source_transport_terminal.v1",
    status: complete ? config.expectedEntryStatus : "FAIL_CLOSED",
    transport_source_final_read_error: transportAfterRead.error,
    transport_source_sha256_after:
      transportAfter === null ? null : transportAfter.sha256,
    transport_source_sha256_before: transportBefore.sha256,
    transport_terminal_commit: {
      commit_semantics:
        "STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMIC_FINAL_PUBLICATION",
      final_path: paths.transportTerminal,
      pending_path: paths.transportTerminalPending,
      synchronous_operation_preemption: false,
      terminal_commit_is_final_linearization: true,
    },
  };
  const published = await publishCanonicalRecord(
    paths.transportTerminalPending,
    paths.transportTerminal,
    terminal,
    "transport terminal",
    terminalPublicationDeadline,
    terminalRecoveryDeadline,
  );
  if (!complete) {
    throw refuse(
      "SOURCE_TOOLCHAIN_TRANSPORT_FAIL_CLOSED",
      `transport terminal ${published.sha256} records the refusal`,
    );
  }
  return Object.freeze({
    actionId,
    attemptCount,
    candidateDisposition:
      "NATIVE_METADATA_HELPER_SOURCE_TOOLCHAIN_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED",
    mode,
    transportTerminalBytes: published.size,
    transportTerminalPath: published.path,
    transportTerminalSha256: published.sha256,
  });
}

export const nativeMetadataHelperSourceTransportContract = Object.freeze({
  actionNamespace: NAMESPACE_ROOT,
  assurance:
    "UNAUTHENTICATED_BOOTSTRAP_ORCHESTRATION_ASSUMPTION / NOT_ACCEPTED_SUPERVISOR / NOT_INDEPENDENT_EVIDENCE_SOURCE",
  entryClockAcceptanceSeconds: ENTRY_CLOCK_ACCEPTANCE_SECONDS,
  entryClockMarkerSeconds: ENTRY_CLOCK_MARKER_SECONDS,
  entrypoint: ENTRYPOINT,
  expectedEntrypointSha256: EXPECTED_ENTRYPOINT_SHA256,
  expectedTransportSource: EXPECTED_TRANSPORT_SOURCE,
  finalizationReserveSeconds: FINALIZATION_RESERVE_SECONDS,
  host: POWERSHELL_HOST,
  hostArgumentsPrefix: Object.freeze([
    "-NoLogo",
    "-NoProfile",
    "-NonInteractive",
    "-ExecutionPolicy",
    "Bypass",
    "-File",
  ]),
  maximumStderrBytes: MAX_STDERR_BYTES,
  maximumStdoutBytes: MAX_STDOUT_BYTES,
  modes: Object.freeze([...MODES.keys()]),
  outerDeadlinesSeconds: Object.freeze(
    Object.fromEntries([...MODES].map(([mode, value]) => [mode, value.outerSeconds])),
  ),
  preSpawnDeadlineSeconds: PRESPAWN_DEADLINE_SECONDS,
  terminationObservationSeconds: TERMINATION_OBSERVATION_SECONDS,
  terminalCommitSemantics:
    "STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMIC_FINAL_PUBLICATION",
  workDeadlinesSeconds: Object.freeze(
    Object.fromEntries([...MODES].map(([mode, value]) => [mode, value.workSeconds])),
  ),
});

function verifyRawSha(
  durableRecord,
  binding,
  expectedStatus,
  expectedRefusal,
  label,
) {
  const inertExpectedNonPeSentinelExact =
    binding.mode === "INERT_TOOLCHAIN_REHEARSAL" &&
    expectedStatus === "EXPECTED_NON_PE_REFUSAL" &&
    expectedRefusal === true &&
    durableRecord.mode === "INERT_TOOLCHAIN_REHEARSAL" &&
    durableRecord.status === "EXPECTED_NON_PE_REFUSAL" &&
    durableRecord.expected_refusal === true &&
    durableRecord.contract_sha256 ===
      "NOT_APPLICABLE_INERT_EXPECTED_NON_PE";
  if (!inertExpectedNonPeSentinelExact) {
    const rawStaticCandidateExact =
      binding.mode === "RAW_STATIC_VERIFICATION" &&
      expectedStatus === "SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE" &&
      expectedRefusal === false &&
      durableRecord.mode === "RAW_STATIC_VERIFICATION" &&
      durableRecord.status === "SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE" &&
      durableRecord.expected_refusal === false;
    if (!rawStaticCandidateExact) {
      throw refuse(
        "EXECUTOR_DURABLE_RAW_BINDING",
        `${label} contract SHA-256 tuple changed`,
      );
    }
    requireSha256(durableRecord.contract_sha256, `${label}.contract_sha256`);
  }
}
