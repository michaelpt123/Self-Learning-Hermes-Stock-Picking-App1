import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import {
  link,
  lstat,
  mkdir,
  open,
  realpath,
  stat,
  unlink,
} from "node:fs/promises";
import { arch, platform } from "node:os";
import path from "node:path";
import { performance } from "node:perf_hooks";
import { fileURLToPath, pathToFileURL } from "node:url";

const AUTHORIZED_ROOT = "C:\\Projects\\Market Rotation Intelligence Engine";
const ACTION_ID = "1a941364b29647639684aa634667567c";
const ATTEMPT = "attempt-000001";
const MODE = "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL";
const HOST_EXECUTABLE =
  "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe";

const ENTRY_MARKER_SCHEMA =
  "mrie.rule193.public_official_document_text.entry_marker.v1";
const PLAN_SCHEMA =
  "mrie.rule193.public_official_document_text.inert_marker_plan.v1";
const TERMINAL_SCHEMA =
  "mrie.rule193.public_official_document_text.marker_terminal.v1";
const OUTCOME_SCHEMA =
  "mrie.rule99.public_official_document_text.entry_outcome.v3";

const ENTRY_MARKER_AGGREGATE_BYTE_COUNT = 489;
const ENTRY_MARKER_AGGREGATE_SHA256 =
  "9FCB7C873A54B50F8FA6D052325F75209BF23BC9CDC0A42048618BAA73F50760";
const ENTRY_MARKER_COUNT = 9;
const STREAM_OBSERVATION_SATURATION =
  ENTRY_MARKER_AGGREGATE_BYTE_COUNT + 1;

const PRE_FLIGHT_DEADLINE_SECONDS = 30;
const ENTRY_WORK_DEADLINE_SECONDS = 180;
const ENTRY_PUBLICATION_DEADLINE_SECONDS = 210;
const HOST_CANCELLATION_DEADLINE_SECONDS = 240;
const HOST_TERMINATION_DEADLINE_SECONDS = 270;
const OUTER_DEADLINE_SECONDS = 300;
const PUBLICATION_RESERVE_SECONDS = 30;
const TERMINATION_RESERVE_SECONDS = 30;
const HTTP_DEADLINE_SECONDS = 120;

const MAX_PLAN_BYTES = 131_072;
const MAX_OUTCOME_BYTES = 131_072;
const MAX_INTENT_BYTES = 131_072;
const MAX_TERMINAL_BYTES = 65_536;
const BODY_BYTE_LIMIT = 1_048_576;
const READ_BUFFER_BYTES = 65_536;
const RESPONSE_HEADER_BYTE_LIMIT = 65_536;
const URI_ASCII_BYTE_LIMIT = 4_096;

const INERT_NAMESPACE_SLUG = "inert-official-document-text-rehearsal";
const REPORT_NAMESPACE_ROOT = path.win32.join(
  AUTHORIZED_ROOT,
  "reports",
  "phase3d-rule99-public-official-document-text",
);
const PLAN_NAMESPACE_ROOT = path.win32.join(
  REPORT_NAMESPACE_ROOT,
  "plans",
  INERT_NAMESPACE_SLUG,
);
const ACTION_NAMESPACE_ROOT = path.win32.join(
  REPORT_NAMESPACE_ROOT,
  "actions",
  INERT_NAMESPACE_SLUG,
);
const EXACT_PLAN_PATH = path.win32.join(
  PLAN_NAMESPACE_ROOT,
  ACTION_ID,
  ATTEMPT,
  "action-plan.json",
);
const EXACT_ACTION_ROOT = path.win32.join(
  ACTION_NAMESPACE_ROOT,
  ACTION_ID,
  ATTEMPT,
);

const FRESH_ENTRY_PATH = path.win32.join(
  AUTHORIZED_ROOT,
  "scripts",
  "phase3d_rule193_public_official_document_text_marker_entry.ps1",
);
const FIXTURE_PATH = path.win32.join(
  AUTHORIZED_ROOT,
  "tests",
  "fixtures",
  "phase3d_rule99_public_official_document_text_inert_response.v1.json",
);
const FRESH_TRANSPORT_PATH = path.win32.join(
  AUTHORIZED_ROOT,
  "scripts",
  "phase3d_rule193_public_official_document_text_marker_transport.mjs",
);
const IMPORTED_TRANSPORT_PATH = fileURLToPath(import.meta.url);
const ONCE_GUARD = Symbol.for(
  "mrie.rule193.public_official_document_text.marker_transport.once",
);

const MARKER_BYTE_ARRAYS = Object.freeze([
  Object.freeze([
    77, 82, 73, 69, 95, 82, 85, 76, 69, 49, 57, 49, 95, 86, 49, 95, 48,
    48, 95, 83, 67, 82, 73, 80, 84, 95, 66, 79, 68, 89, 95, 69, 78, 84,
    69, 82, 69, 68, 95, 57, 70, 51, 67, 55, 65, 50, 49, 10,
  ]),
  Object.freeze([
    77, 82, 73, 69, 95, 82, 85, 76, 69, 49, 57, 49, 95, 86, 49, 95, 48,
    49, 95, 77, 65, 78, 85, 65, 76, 95, 65, 82, 71, 85, 77, 69, 78, 84,
    83, 95, 65, 67, 67, 69, 80, 84, 69, 68, 95, 54, 68, 56, 66, 50, 52,
    69, 53, 10,
  ]),
  Object.freeze([
    77, 82, 73, 69, 95, 82, 85, 76, 69, 49, 57, 49, 95, 86, 49, 95, 48,
    50, 95, 67, 79, 77, 77, 79, 78, 95, 73, 78, 73, 84, 73, 65, 76, 73,
    90, 65, 84, 73, 79, 78, 95, 82, 69, 65, 68, 89, 95, 66, 55, 65, 49,
    53, 67, 51, 57, 10,
  ]),
  Object.freeze([
    77, 82, 73, 69, 95, 82, 85, 76, 69, 49, 57, 49, 95, 86, 49, 95, 48,
    51, 95, 69, 78, 86, 73, 82, 79, 78, 77, 69, 78, 84, 95, 67, 79, 78,
    84, 82, 65, 67, 84, 95, 65, 67, 67, 69, 80, 84, 69, 68, 95, 51, 69,
    54, 50, 68, 56, 70, 52, 10,
  ]),
  Object.freeze([
    77, 82, 73, 69, 95, 82, 85, 76, 69, 49, 57, 49, 95, 86, 49, 95, 48,
    52, 95, 80, 76, 65, 78, 95, 65, 78, 68, 95, 73, 77, 80, 76, 69, 77,
    69, 78, 84, 65, 84, 73, 79, 78, 95, 65, 67, 67, 69, 80, 84, 69, 68,
    95, 56, 49, 67, 57, 65, 53, 55, 66, 10,
  ]),
  Object.freeze([
    77, 82, 73, 69, 95, 82, 85, 76, 69, 49, 57, 49, 95, 86, 49, 95, 48,
    53, 95, 73, 78, 69, 82, 84, 95, 87, 79, 82, 75, 95, 83, 85, 67, 67,
    69, 69, 68, 69, 68, 95, 52, 65, 55, 69, 50, 68, 49, 54, 10,
  ]),
  Object.freeze([
    77, 82, 73, 69, 95, 82, 85, 76, 69, 49, 57, 49, 95, 86, 49, 95, 48,
    54, 95, 79, 85, 84, 67, 79, 77, 69, 95, 80, 85, 66, 76, 73, 67, 65,
    84, 73, 79, 78, 95, 66, 69, 71, 73, 78, 95, 67, 53, 66, 56, 51, 70,
    57, 48, 10,
  ]),
  Object.freeze([
    77, 82, 73, 69, 95, 82, 85, 76, 69, 49, 57, 49, 95, 86, 49, 95, 48,
    55, 95, 79, 85, 84, 67, 79, 77, 69, 95, 80, 85, 66, 76, 73, 67, 65,
    84, 73, 79, 78, 95, 67, 79, 77, 80, 76, 69, 84, 69, 95, 70, 49, 50,
    68, 54, 65, 52, 56, 10,
  ]),
  Object.freeze([
    77, 82, 73, 69, 95, 82, 85, 76, 69, 49, 57, 49, 95, 86, 49, 95, 48,
    56, 95, 67, 79, 78, 84, 82, 79, 76, 76, 69, 68, 95, 82, 69, 84, 85,
    82, 78, 95, 82, 69, 65, 68, 89, 95, 55, 50, 69, 52, 66, 57, 67, 49,
    10,
  ]),
]);

const MARKER_RECORDS = MARKER_BYTE_ARRAYS.map((value) => Buffer.from(value));
const MARKER_STAGE_NAMES = Object.freeze([
  "SCRIPT_BODY_ENTERED",
  "MANUAL_ARGUMENTS_ACCEPTED",
  "COMMON_INITIALIZATION_READY",
  "ENVIRONMENT_CONTRACT_ACCEPTED",
  "PLAN_AND_IMPLEMENTATION_ACCEPTED",
  "INERT_WORK_SUCCEEDED",
  "OUTCOME_PUBLICATION_BEGIN",
  "OUTCOME_PUBLICATION_COMPLETE",
  "CONTROLLED_RETURN_READY",
]);

const PLAN_KEYS = Object.freeze([
  "action_id",
  "action_root",
  "allowed_content_encoding",
  "application_retry_count",
  "attempt",
  "body_byte_limit",
  "canonical_origin",
  "canonical_uri",
  "canonical_uri_allowlist",
  "capture_root",
  "connector_arguments",
  "connector_operation",
  "entry_byte_count",
  "entry_marker_aggregate_byte_count",
  "entry_marker_aggregate_sha256",
  "entry_marker_count",
  "entry_marker_schema",
  "entry_path",
  "entry_publication_deadline_seconds",
  "entry_sha256",
  "entry_work_deadline_seconds",
  "evidence_path",
  "evidence_pending_path",
  "exclusions",
  "expected_media_type",
  "fixture_byte_count",
  "fixture_path",
  "fixture_sha256",
  "freshness_not_after_utc",
  "freshness_not_before_utc",
  "host_cancellation_deadline_seconds",
  "host_termination_deadline_seconds",
  "http_deadline_seconds",
  "intent_path",
  "intent_pending_path",
  "intent_schema",
  "method",
  "mode",
  "outcome_path",
  "outcome_pending_path",
  "outcome_schema",
  "outer_deadline_seconds",
  "plan_path",
  "preflight_deadline_seconds",
  "product_label",
  "provider_label",
  "publication_reserve_seconds",
  "read_buffer_bytes",
  "redirect_policy",
  "request_headers",
  "request_schema",
  "response_header_byte_limit",
  "response_schema",
  "returned_text_schema",
  "schema",
  "stderr_capture_path",
  "stderr_capture_pending_path",
  "stdout_capture_path",
  "stdout_capture_pending_path",
  "temp_root",
  "terminal_path",
  "terminal_pending_path",
  "terminal_schema",
  "terminal_states",
  "termination_reserve_seconds",
  "transport_byte_count",
  "transport_path",
  "transport_sha256",
  "uri_ascii_byte_limit",
  "work_root",
]);

const OUTCOME_KEYS = Object.freeze([
  "action_id",
  "actual_name_count",
  "attempt",
  "authority_consumed",
  "authority_disposition",
  "cleanup_disposition",
  "contact_phase",
  "content_encoding",
  "content_length",
  "content_type",
  "entry_sha256",
  "entry_status",
  "environment_validation_disposition",
  "environment_values_persisted",
  "evidence_byte_count",
  "evidence_path",
  "evidence_sha256",
  "expected_name_count",
  "intent_byte_count",
  "intent_path",
  "intent_sha256",
  "missing_names",
  "mode",
  "observed_status_code",
  "plan_sha256",
  "refusal_code",
  "retrieval_clock_assurance",
  "retrieval_time_disposition",
  "retrieval_time_utc",
  "schema",
  "surplus_names",
  "terminal_ownership",
  "transport_sha256",
  "value_drift_names",
]);

const ENVIRONMENT_NAMES = Object.freeze([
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
]);
const ENVIRONMENT_DIAGNOSTIC_NAMES = Object.freeze(
  ENVIRONMENT_NAMES.map((name) => name.toUpperCase()),
);

const EXCLUSIONS = Object.freeze([
  "AUTHENTICATED_OR_PRIVATE_SURFACE",
  "ACCOUNT_TENANT_PROJECT_REPOSITORY_OR_USER_DATA",
  "DISCOVERY_SEARCH_LISTING_PAGINATION_OR_METADATA_LOOKUP",
  "REDIRECT_CROSS_ORIGIN_RETRY_FALLBACK_OR_ALTERNATE_OBJECT",
  "PACKAGE_SOURCE_ATTACHMENT_ARTIFACT_OR_BUILD_OUTPUT_BYTES",
  "ACCOUNT_QUALIFICATION_BUILD_PACKAGE_RETURN_OR_PROVIDER_SELECTION",
]);

const TERMINAL_STATES = Object.freeze([
  "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL_CANDIDATE",
  "RULE99_PUBLIC_OFFICIAL_DOCUMENT_EVIDENCE_CANDIDATE",
  "REFUSED",
]);

const REQUEST_HEADERS = Object.freeze({
  Accept: "text/html, text/plain, application/json",
  "Accept-Charset": "utf-8",
  "Accept-Encoding": "identity",
  "Cache-Control": "no-store, no-cache",
  Connection: "close",
  "User-Agent": "MRIE-Rule99-StageA/1.0",
});

const CONNECTOR_ARGUMENTS = Object.freeze({
  completion_option: "RESPONSE_HEADERS_READ",
  http_version: "1.1",
  request_body: "NONE",
  uri_source: "EXACT_CANONICAL_URI",
});

const FORBIDDEN_PATH_SEGMENTS = new Set([
  ".git",
  ".venv",
  "data",
  "old stock app builds",
]);

class Rule193TransportRefusal extends Error {
  constructor(code) {
    super("RULE193_TRANSPORT_REFUSED");
    this.name = "Rule193TransportRefusal";
    this.code = code;
    this.stack = "Rule193TransportRefusal: RULE193_TRANSPORT_REFUSED";
  }
}

function refuse(code) {
  throw new Rule193TransportRefusal(code);
}

function consumeProcessGlobalOnceGuard() {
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

function assertRuntimePlatformArchContract() {
  if (
    typeof process !== "object" ||
    process === null ||
    platform() !== "win32" ||
    arch() !== "x64"
  ) {
    refuse("RUNTIME_PLATFORM_REFUSED");
  }
}

function assertImportUrlAndPathContract() {
  const parsedImportUrl = new URL(import.meta.url);
  if (
    parsedImportUrl.protocol !== "file:" ||
    parsedImportUrl.search !== "" ||
    parsedImportUrl.hash !== "" ||
    lowerPath(import.meta.url) !==
      lowerPath(pathToFileURL(FRESH_TRANSPORT_PATH).href) ||
    lowerPath(path.win32.normalize(IMPORTED_TRANSPORT_PATH)) !==
      lowerPath(path.win32.normalize(FRESH_TRANSPORT_PATH))
  ) {
    refuse("TRANSPORT_IMPORT_IDENTITY_REFUSED");
  }
}

function transportRefusalCodeForStage(highestCompletedStage) {
  switch (highestCompletedStage) {
    case "TRANSPORT_ENTERED": return "TRANSPORT_CLOCK_REFUSED";
    case "CLOCK_ACCEPTED": return "TRANSPORT_ONCE_GUARD_REFUSED";
    case "ONCE_GUARD_CONSUMED": return "RUNTIME_PLATFORM_ARCH_REFUSED";
    case "RUNTIME_PLATFORM_ARCH_ACCEPTED": return "IMPORT_URL_PATH_REFUSED";
    case "IMPORT_URL_PATH_ACCEPTED": return "OPTIONS_CONTRACT_REFUSED";
    case "OPTIONS_CONTRACT_ACCEPTED": return "PREFLIGHT_START_DEADLINE_EXCEEDED";
    case "PREFLIGHT_START_DEADLINE_ACCEPTED": return "PLAN_OPEN_OR_READ_REFUSED";
    case "PLAN_BYTES_ACCEPTED": return "PLAN_SHA256_REFUSED";
    case "PLAN_SHA256_ACCEPTED": return "PLAN_CANONICAL_REFUSED";
    case "PLAN_CANONICAL_ACCEPTED": return "PLAN_CONTRACT_REFUSED";
    case "PLAN_CONTRACT_ACCEPTED": return "FIXTURE_IDENTITY_REFUSED";
    case "FIXTURE_IDENTITY_ACCEPTED": return "FIXTURE_DEADLINE_EXCEEDED";
    case "FIXTURE_DEADLINE_ACCEPTED": return "ENTRY_IDENTITY_REFUSED";
    case "ENTRY_IDENTITY_ACCEPTED": return "ENTRY_DEADLINE_EXCEEDED";
    case "ENTRY_DEADLINE_ACCEPTED": return "TRANSPORT_IDENTITY_REFUSED";
    case "TRANSPORT_IDENTITY_ACCEPTED": return "PREFLIGHT_DEADLINE_EXCEEDED";
    case "PREFLIGHT_DEADLINE_ACCEPTED": return "NAMESPACE_START_DEADLINE_EXCEEDED";
    case "NAMESPACE_START_DEADLINE_ACCEPTED": return "NAMESPACE_PARENT_REFUSED";
    case "NAMESPACE_PARENT_ACCEPTED": return "ACTION_ROOT_NOT_ABSENT";
    default: refuse("TRANSPORT_PREFLIGHT_STAGE_INVALID");
  }
}

function makeTransportPreflightReceipt(
  highestCompletedStage,
  refusalCode,
  namespaceState = "NOT_CONTACTED",
) {
  const receipt = {};
  Object.defineProperties(receipt, {
    actionId: { enumerable: true, value: ACTION_ID },
    assurance: {
      enumerable: true,
      value: "REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION",
    },
    attempt: { enumerable: true, value: ATTEMPT },
    disposition: { enumerable: true, value: "PREFLIGHT_REFUSAL" },
    highestCompletedStage: { enumerable: true, value: highestCompletedStage },
    mode: { enumerable: true, value: MODE },
    namespaceState: { enumerable: true, value: namespaceState },
    origin: { enumerable: true, value: "TRANSPORT" },
    refusalCode: { enumerable: true, value: refusalCode },
    schema: {
      enumerable: true,
      value: "mrie.rule193.public_official_document_text.preflight_receipt.v1",
    },
  });
  return Object.freeze(receipt);
}

function normalizeRefusal(error, fallbackCode) {
  if (error instanceof Rule193TransportRefusal) {
    return error;
  }
  return new Rule193TransportRefusal(fallbackCode);
}

function isPlainObject(value) {
  if (value === null || typeof value !== "object" || Array.isArray(value)) {
    return false;
  }
  const prototype = Object.getPrototypeOf(value);
  return prototype === Object.prototype || prototype === null;
}

function assertPlainObject(value, code) {
  if (!isPlainObject(value)) {
    refuse(code);
  }
}

function sameStringArray(left, right) {
  return (
    Array.isArray(left) &&
    left.length === right.length &&
    left.every((value, index) => value === right[index])
  );
}

function assertExactKeys(value, expected, code) {
  assertPlainObject(value, code);
  const actual = Object.keys(value).sort();
  if (!sameStringArray(actual, expected)) {
    refuse(code);
  }
}

function assertExactObject(value, expected, code) {
  assertPlainObject(value, code);
  const keys = Object.keys(expected).sort();
  assertExactKeys(value, keys, code);
  for (const key of keys) {
    if (value[key] !== expected[key]) {
      refuse(code);
    }
  }
}

function assertSafeInteger(value, minimum, maximum, code) {
  if (!Number.isSafeInteger(value) || value < minimum || value > maximum) {
    refuse(code);
  }
}

function assertUpperSha256(value, code) {
  if (typeof value !== "string" || !/^[0-9A-F]{64}$/.test(value)) {
    refuse(code);
  }
}

function assertAsciiString(value, maximumBytes, code, allowEmpty = true) {
  if (
    typeof value !== "string" ||
    (!allowEmpty && value.length === 0) ||
    value.length > maximumBytes ||
    !/^[\x20-\x7E]*$/.test(value)
  ) {
    refuse(code);
  }
}

function assertClosedCode(value, code, allowNone = true) {
  assertAsciiString(value, 96, code, allowNone);
  if (!/^[A-Z0-9_]{1,96}$/.test(value)) {
    refuse(code);
  }
}

function assertSortedUniqueStrings(value, maximumItems, code) {
  if (!Array.isArray(value) || value.length > maximumItems) {
    refuse(code);
  }
  const copy = [];
  for (const item of value) {
    assertAsciiString(item, 128, code, false);
    if (!/^[A-Za-z0-9_]{1,128}$/.test(item)) {
      refuse(code);
    }
    copy.push(item);
  }
  const sorted = [...copy].sort();
  if (!sameStringArray(copy, sorted) || new Set(copy).size !== copy.length) {
    refuse(code);
  }
}

function recursivelySorted(value) {
  if (Array.isArray(value)) {
    return value.map((item) => recursivelySorted(item));
  }
  if (isPlainObject(value)) {
    const result = Object.create(null);
    for (const key of Object.keys(value).sort()) {
      result[key] = recursivelySorted(value[key]);
    }
    return result;
  }
  if (
    value === null ||
    typeof value === "string" ||
    typeof value === "boolean" ||
    (typeof value === "number" && Number.isSafeInteger(value))
  ) {
    return value;
  }
  refuse("NON_CANONICAL_JSON_VALUE");
}

function canonicalJsonBytes(value) {
  const text = `${JSON.stringify(recursivelySorted(value))}\n`;
  if (!/^[\x20-\x7E]*\n$/.test(text)) {
    refuse("NON_ASCII_CANONICAL_JSON");
  }
  return Buffer.from(text, "ascii");
}

function parseCanonicalJsonBytes(bytes, code) {
  if (!Buffer.isBuffer(bytes) || bytes.length < 3 || bytes.at(-1) !== 10) {
    refuse(code);
  }
  for (let index = 0; index < bytes.length - 1; index += 1) {
    const value = bytes[index];
    if (value < 0x20 || value > 0x7e) {
      refuse(code);
    }
  }
  let parsed;
  try {
    parsed = JSON.parse(bytes.subarray(0, bytes.length - 1).toString("ascii"));
  } catch {
    refuse(code);
  }
  const canonical = canonicalJsonBytes(parsed);
  try {
    if (!canonical.equals(bytes)) {
      refuse(code);
    }
  } finally {
    canonical.fill(0);
  }
  return parsed;
}

function sha256Upper(bytes) {
  return createHash("sha256").update(bytes).digest("hex").toUpperCase();
}

function lowerPath(value) {
  return value.toLocaleLowerCase("en-US");
}

function assertAbsoluteInRoot(candidate, code) {
  if (
    typeof candidate !== "string" ||
    candidate.length === 0 ||
    candidate.includes("\0") ||
    candidate.includes("/") ||
    !path.win32.isAbsolute(candidate) ||
    path.win32.normalize(candidate) !== candidate
  ) {
    refuse(code);
  }
  const relative = path.win32.relative(AUTHORIZED_ROOT, candidate);
  if (
    relative.length === 0 ||
    relative === ".." ||
    relative.startsWith(`..${path.win32.sep}`) ||
    path.win32.isAbsolute(relative)
  ) {
    refuse(code);
  }
  const segments = relative.split(path.win32.sep);
  if (
    segments.some(
      (segment) =>
        segment.length === 0 ||
        segment === "." ||
        segment === ".." ||
        segment.endsWith(" ") ||
        segment.endsWith(".") ||
        segment.includes(":"),
    )
  ) {
    refuse(code);
  }
  if (
    segments.some((segment) =>
      FORBIDDEN_PATH_SEGMENTS.has(segment.toLocaleLowerCase("en-US")),
    ) ||
    candidate.toLocaleLowerCase("en-US").endsWith(".lnk")
  ) {
    refuse(code);
  }
}

function sameDirectIdentity(left, right) {
  return left.dev === right.dev && left.ino === right.ino;
}

function sameStableFileState(left, right) {
  return (
    sameDirectIdentity(left, right) &&
    left.size === right.size &&
    left.mtimeNs === right.mtimeNs &&
    left.ctimeNs === right.ctimeNs
  );
}

async function assertNoReparseExistingPath(candidate, expectDirectory, code) {
  assertAbsoluteInRoot(candidate, code);
  const relative = path.win32.relative(AUTHORIZED_ROOT, candidate);
  let current = AUTHORIZED_ROOT;
  const rootState = await lstat(current, { bigint: true });
  if (!rootState.isDirectory() || rootState.isSymbolicLink()) {
    refuse(code);
  }
  for (const segment of relative.split(path.win32.sep)) {
    current = path.win32.join(current, segment);
    const state = await lstat(current, { bigint: true });
    if (state.isSymbolicLink()) {
      refuse(code);
    }
  }
  const finalState = await lstat(candidate, { bigint: true });
  if (
    (expectDirectory && !finalState.isDirectory()) ||
    (!expectDirectory && !finalState.isFile())
  ) {
    refuse(code);
  }
  const resolved = await realpath(candidate);
  if (lowerPath(path.win32.normalize(resolved)) !== lowerPath(candidate)) {
    refuse(code);
  }
  return finalState;
}

async function assertExistingDirectory(candidate, code) {
  return assertNoReparseExistingPath(candidate, true, code);
}

async function expectAbsent(candidate, code) {
  assertAbsoluteInRoot(candidate, code);
  await assertExistingDirectory(path.win32.dirname(candidate), code);
  try {
    await lstat(candidate, { bigint: true });
  } catch (error) {
    if (error && error.code === "ENOENT") {
      return;
    }
    refuse(code);
  }
  refuse(code);
}

async function readRegularFileStable(candidate, maximumBytes, code) {
  const pathState = await assertNoReparseExistingPath(candidate, false, code);
  if (
    pathState.nlink !== 1n ||
    pathState.size < 0n ||
    pathState.size > BigInt(maximumBytes)
  ) {
    refuse(code);
  }
  let handle;
  try {
    handle = await open(candidate, "r");
    const before = await handle.stat({ bigint: true });
    if (
      !before.isFile() ||
      before.nlink !== 1n ||
      !sameDirectIdentity(pathState, before)
    ) {
      refuse(code);
    }
    const size = Number(before.size);
    const bytes = Buffer.alloc(size);
    let offset = 0;
    while (offset < size) {
      const result = await handle.read(bytes, offset, size - offset, offset);
      if (result.bytesRead <= 0) {
        bytes.fill(0);
        refuse(code);
      }
      offset += result.bytesRead;
    }
    const extra = Buffer.alloc(1);
    const extraResult = await handle.read(extra, 0, 1, size);
    extra.fill(0);
    if (extraResult.bytesRead !== 0) {
      bytes.fill(0);
      refuse(code);
    }
    const after = await handle.stat({ bigint: true });
    if (after.nlink !== 1n || !sameStableFileState(before, after)) {
      bytes.fill(0);
      refuse(code);
    }
    return { bytes, state: after };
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

async function verifyFileIdentity(
  candidate,
  expectedByteCount,
  expectedSha256,
  maximumBytes,
  code,
) {
  assertSafeInteger(expectedByteCount, 1, maximumBytes, code);
  assertUpperSha256(expectedSha256, code);
  const receipt = await readRegularFileStable(candidate, maximumBytes, code);
  try {
    if (
      receipt.bytes.length !== expectedByteCount ||
      sha256Upper(receipt.bytes) !== expectedSha256
    ) {
      refuse(code);
    }
  } finally {
    receipt.bytes.fill(0);
  }
}

function deadlineExpired(started, seconds) {
  return performance.now() - started > seconds * 1_000;
}

function absoluteRemainingMilliseconds(started, seconds) {
  return Math.max(0, seconds * 1_000 - (performance.now() - started));
}

function assertBeforeDeadline(started, seconds, code) {
  if (deadlineExpired(started, seconds)) {
    refuse(code);
  }
}

function assertPlanScalarContract(plan) {
  const exactValues = {
    action_id: ACTION_ID,
    allowed_content_encoding: "ABSENT_OR_IDENTITY",
    application_retry_count: 0,
    attempt: ATTEMPT,
    body_byte_limit: BODY_BYTE_LIMIT,
    canonical_origin: "https://rule99-stage-a.invalid",
    canonical_uri:
      "https://rule99-stage-a.invalid/inert-official-document-text",
    connector_operation:
      "SYSTEM_NET_HTTP_HTTP11_GET_RESPONSE_HEADERS_READ_EXACT_BODY",
    entry_marker_aggregate_byte_count: ENTRY_MARKER_AGGREGATE_BYTE_COUNT,
    entry_marker_aggregate_sha256: ENTRY_MARKER_AGGREGATE_SHA256,
    entry_marker_count: ENTRY_MARKER_COUNT,
    entry_marker_schema: ENTRY_MARKER_SCHEMA,
    entry_publication_deadline_seconds: ENTRY_PUBLICATION_DEADLINE_SECONDS,
    entry_work_deadline_seconds: ENTRY_WORK_DEADLINE_SECONDS,
    expected_media_type: "text/plain",
    fixture_byte_count: 352,
    fixture_sha256:
      "D5779BBD8DCF043D05F7B99BAD23503E435FF1738DAB91466AACE8D207DC80D1",
    freshness_not_after_utc: "2027-01-01T00:00:00.0000000Z",
    freshness_not_before_utc: "2026-01-01T00:00:00.0000000Z",
    host_cancellation_deadline_seconds: HOST_CANCELLATION_DEADLINE_SECONDS,
    host_termination_deadline_seconds: HOST_TERMINATION_DEADLINE_SECONDS,
    http_deadline_seconds: HTTP_DEADLINE_SECONDS,
    intent_schema: "mrie.rule99.public_official_document_text.source_intent.v1",
    method: "GET",
    mode: MODE,
    outcome_schema: OUTCOME_SCHEMA,
    outer_deadline_seconds: OUTER_DEADLINE_SECONDS,
    preflight_deadline_seconds: PRE_FLIGHT_DEADLINE_SECONDS,
    product_label: "INERT_FIXTURE",
    provider_label: "INERT_FIXTURE",
    publication_reserve_seconds: PUBLICATION_RESERVE_SECONDS,
    read_buffer_bytes: READ_BUFFER_BYTES,
    redirect_policy: "REFUSE_ALL_REDIRECTS_AND_CROSS_ORIGIN",
    request_schema: "mrie.rule99.public_official_document_text.request.v1",
    response_header_byte_limit: RESPONSE_HEADER_BYTE_LIMIT,
    response_schema:
      "mrie.rule99.public_official_document_text.response_metadata.v1",
    returned_text_schema:
      "mrie.rule99.public_official_document_text.returned_text.v1",
    schema: PLAN_SCHEMA,
    terminal_schema: TERMINAL_SCHEMA,
    termination_reserve_seconds: TERMINATION_RESERVE_SECONDS,
    uri_ascii_byte_limit: URI_ASCII_BYTE_LIMIT,
  };
  for (const [key, expected] of Object.entries(exactValues)) {
    if (plan[key] !== expected) {
      refuse("PLAN_SCALAR_CONTRACT_MISMATCH");
    }
  }
  if (!sameStringArray(plan.canonical_uri_allowlist, [plan.canonical_uri])) {
    refuse("PLAN_ALLOWLIST_MISMATCH");
  }
  if (!sameStringArray(plan.exclusions, EXCLUSIONS)) {
    refuse("PLAN_EXCLUSIONS_MISMATCH");
  }
  if (!sameStringArray(plan.terminal_states, TERMINAL_STATES)) {
    refuse("PLAN_TERMINAL_STATES_MISMATCH");
  }
  assertExactObject(
    plan.connector_arguments,
    CONNECTOR_ARGUMENTS,
    "PLAN_CONNECTOR_ARGUMENTS_MISMATCH",
  );
  assertExactObject(
    plan.request_headers,
    REQUEST_HEADERS,
    "PLAN_REQUEST_HEADERS_MISMATCH",
  );
  if (
    ENTRY_WORK_DEADLINE_SECONDS + PUBLICATION_RESERVE_SECONDS !==
      ENTRY_PUBLICATION_DEADLINE_SECONDS ||
    ENTRY_PUBLICATION_DEADLINE_SECONDS + PUBLICATION_RESERVE_SECONDS !==
      HOST_CANCELLATION_DEADLINE_SECONDS ||
    HOST_CANCELLATION_DEADLINE_SECONDS + TERMINATION_RESERVE_SECONDS !==
      HOST_TERMINATION_DEADLINE_SECONDS ||
    HOST_TERMINATION_DEADLINE_SECONDS + PUBLICATION_RESERVE_SECONDS !==
      OUTER_DEADLINE_SECONDS
  ) {
    refuse("INTERNAL_DEADLINE_CONTRACT_INVALID");
  }
}

function assertPathRoleContract(plan, options) {
  const pathKeys = [
    "action_root",
    "capture_root",
    "entry_path",
    "evidence_path",
    "evidence_pending_path",
    "fixture_path",
    "intent_path",
    "intent_pending_path",
    "outcome_path",
    "outcome_pending_path",
    "plan_path",
    "stderr_capture_path",
    "stderr_capture_pending_path",
    "stdout_capture_path",
    "stdout_capture_pending_path",
    "temp_root",
    "terminal_path",
    "terminal_pending_path",
    "transport_path",
    "work_root",
  ];
  for (const key of pathKeys) {
    assertAbsoluteInRoot(plan[key], "PLAN_PATH_OUTSIDE_CONTRACT");
  }
  const expected = {
    capture_root: path.win32.join(plan.action_root, "capture"),
    entry_path: FRESH_ENTRY_PATH,
    evidence_path: path.win32.join(
      plan.action_root,
      "evidence",
      "returned-text.bin",
    ),
    evidence_pending_path: path.win32.join(
      plan.action_root,
      "evidence",
      "returned-text.bin.pending",
    ),
    fixture_path: FIXTURE_PATH,
    intent_path: path.win32.join(
      plan.action_root,
      "evidence",
      "source-intent.json",
    ),
    intent_pending_path: path.win32.join(
      plan.action_root,
      "evidence",
      "source-intent.json.pending",
    ),
    outcome_path: path.win32.join(
      plan.action_root,
      "evidence",
      "entry-outcome.json",
    ),
    outcome_pending_path: path.win32.join(
      plan.action_root,
      "evidence",
      "entry-outcome.json.pending",
    ),
    stderr_capture_path: path.win32.join(
      plan.action_root,
      "capture",
      "stderr.bin",
    ),
    stderr_capture_pending_path: path.win32.join(
      plan.action_root,
      "capture",
      "stderr.bin.pending",
    ),
    stdout_capture_path: path.win32.join(
      plan.action_root,
      "capture",
      "stdout.bin",
    ),
    stdout_capture_pending_path: path.win32.join(
      plan.action_root,
      "capture",
      "stdout.bin.pending",
    ),
    temp_root: path.win32.join(plan.action_root, "temp"),
    terminal_path: path.win32.join(
      plan.action_root,
      "evidence",
      "terminal.json",
    ),
    terminal_pending_path: path.win32.join(
      plan.action_root,
      "evidence",
      "terminal.json.pending",
    ),
    transport_path: FRESH_TRANSPORT_PATH,
    work_root: path.win32.join(plan.action_root, "work"),
  };
  for (const [key, expectedValue] of Object.entries(expected)) {
    if (lowerPath(plan[key]) !== lowerPath(expectedValue)) {
      refuse("PLAN_PATH_ROLE_MISMATCH");
    }
  }
  if (
    plan.plan_path !== EXACT_PLAN_PATH ||
    options.planPath !== EXACT_PLAN_PATH
  ) {
    refuse("PLAN_PATH_BINDING_MISMATCH");
  }
  if (plan.action_root !== EXACT_ACTION_ROOT) {
    refuse("ACTION_ROOT_BINDING_MISMATCH");
  }
  const collisionSet = new Set();
  for (const key of pathKeys) {
    if (["action_root", "capture_root", "temp_root", "work_root"].includes(key)) {
      continue;
    }
    const normalized = lowerPath(plan[key]);
    if (collisionSet.has(normalized)) {
      refuse("PLAN_PATH_COLLISION");
    }
    collisionSet.add(normalized);
  }
}

async function validatePlanAndPreflight(options, actionStarted, advanceStage) {
  assertExactKeys(
    options,
    ["actionId", "attempt", "mode", "planPath", "planSha256"],
    "OPTIONS_SHAPE_INVALID",
  );
  if (
    options.actionId !== ACTION_ID ||
    options.attempt !== ATTEMPT ||
    options.mode !== MODE ||
    options.planPath !== EXACT_PLAN_PATH
  ) {
    refuse("OPTIONS_BINDING_MISMATCH");
  }
  assertUpperSha256(options.planSha256, "PLAN_SHA_OPTION_INVALID");
  assertAbsoluteInRoot(options.planPath, "PLAN_PATH_OPTION_INVALID");
  advanceStage("OPTIONS_CONTRACT_ACCEPTED");
  assertBeforeDeadline(
    actionStarted,
    PRE_FLIGHT_DEADLINE_SECONDS,
    "PREFLIGHT_DEADLINE_EXPIRED",
  );
  advanceStage("PREFLIGHT_START_DEADLINE_ACCEPTED");
  const planReceipt = await readRegularFileStable(
    options.planPath,
    MAX_PLAN_BYTES,
    "PLAN_READ_FAILED",
  );
  advanceStage("PLAN_BYTES_ACCEPTED");
  let plan;
  try {
    if (sha256Upper(planReceipt.bytes) !== options.planSha256) {
      refuse("PLAN_SHA_MISMATCH");
    }
    advanceStage("PLAN_SHA256_ACCEPTED");
    plan = parseCanonicalJsonBytes(planReceipt.bytes, "PLAN_CANONICAL_INVALID");
    advanceStage("PLAN_CANONICAL_ACCEPTED");
  } finally {
    planReceipt.bytes.fill(0);
  }
  assertExactKeys(plan, PLAN_KEYS, "PLAN_KEY_INVENTORY_INVALID");
  assertPlanScalarContract(plan);
  assertPathRoleContract(plan, options);
  assertSafeInteger(plan.entry_byte_count, 1, 4_194_304, "ENTRY_IDENTITY_INVALID");
  assertUpperSha256(plan.entry_sha256, "ENTRY_IDENTITY_INVALID");
  assertSafeInteger(
    plan.transport_byte_count,
    1,
    4_194_304,
    "TRANSPORT_IDENTITY_INVALID",
  );
  assertUpperSha256(plan.transport_sha256, "TRANSPORT_IDENTITY_INVALID");
  advanceStage("PLAN_CONTRACT_ACCEPTED");
  await verifyFileIdentity(
    plan.fixture_path,
    plan.fixture_byte_count,
    plan.fixture_sha256,
    1_024,
    "FIXTURE_IDENTITY_MISMATCH",
  );
  advanceStage("FIXTURE_IDENTITY_ACCEPTED");
  assertBeforeDeadline(
    actionStarted,
    PRE_FLIGHT_DEADLINE_SECONDS,
    "PREFLIGHT_DEADLINE_EXPIRED",
  );
  advanceStage("FIXTURE_DEADLINE_ACCEPTED");
  await verifyFileIdentity(
    plan.entry_path,
    plan.entry_byte_count,
    plan.entry_sha256,
    4_194_304,
    "ENTRY_IDENTITY_MISMATCH",
  );
  advanceStage("ENTRY_IDENTITY_ACCEPTED");
  assertBeforeDeadline(
    actionStarted,
    PRE_FLIGHT_DEADLINE_SECONDS,
    "PREFLIGHT_DEADLINE_EXPIRED",
  );
  advanceStage("ENTRY_DEADLINE_ACCEPTED");
  await verifyFileIdentity(
    plan.transport_path,
    plan.transport_byte_count,
    plan.transport_sha256,
    4_194_304,
    "TRANSPORT_IDENTITY_MISMATCH",
  );
  advanceStage("TRANSPORT_IDENTITY_ACCEPTED");
  assertBeforeDeadline(
    actionStarted,
    PRE_FLIGHT_DEADLINE_SECONDS,
    "PREFLIGHT_DEADLINE_EXPIRED",
  );
  advanceStage("PREFLIGHT_DEADLINE_ACCEPTED");
  return { options, plan };
}

async function verifyPostRunBindings(context, actionStarted) {
  try {
    assertBeforeDeadline(
      actionStarted,
      HOST_TERMINATION_DEADLINE_SECONDS,
      "POST_RUN_BINDING_DEADLINE_EXPIRED",
    );
    const planReceipt = await readRegularFileStable(
      context.plan.plan_path,
      MAX_PLAN_BYTES,
      "POST_RUN_PLAN_READ_FAILED",
    );
    try {
      if (
        sha256Upper(planReceipt.bytes) !== context.options.planSha256 ||
        parseCanonicalJsonBytes(
          planReceipt.bytes,
          "POST_RUN_PLAN_CANONICAL_INVALID",
        ).action_id !== ACTION_ID
      ) {
        return false;
      }
    } finally {
      planReceipt.bytes.fill(0);
    }
    assertBeforeDeadline(
      actionStarted,
      HOST_TERMINATION_DEADLINE_SECONDS,
      "POST_RUN_BINDING_DEADLINE_EXPIRED",
    );
    await verifyFileIdentity(
      context.plan.entry_path,
      context.plan.entry_byte_count,
      context.plan.entry_sha256,
      4_194_304,
      "POST_RUN_ENTRY_IDENTITY_MISMATCH",
    );
    assertBeforeDeadline(
      actionStarted,
      HOST_TERMINATION_DEADLINE_SECONDS,
      "POST_RUN_BINDING_DEADLINE_EXPIRED",
    );
    await verifyFileIdentity(
      context.plan.transport_path,
      context.plan.transport_byte_count,
      context.plan.transport_sha256,
      4_194_304,
      "POST_RUN_TRANSPORT_IDENTITY_MISMATCH",
    );
    assertBeforeDeadline(
      actionStarted,
      HOST_TERMINATION_DEADLINE_SECONDS,
      "POST_RUN_BINDING_DEADLINE_EXPIRED",
    );
    await verifyFileIdentity(
      context.plan.fixture_path,
      context.plan.fixture_byte_count,
      context.plan.fixture_sha256,
      1_024,
      "POST_RUN_FIXTURE_IDENTITY_MISMATCH",
    );
    assertBeforeDeadline(
      actionStarted,
      HOST_TERMINATION_DEADLINE_SECONDS,
      "POST_RUN_BINDING_DEADLINE_EXPIRED",
    );
    return true;
  } catch {
    return false;
  }
}

async function createActionNamespace(plan, actionStarted, advanceStage) {
  let highestCompletedStage = "PREFLIGHT_DEADLINE_ACCEPTED";
  const completeStage = (stage) => {
    highestCompletedStage = stage;
    advanceStage(stage);
  };
  let actionIdRoot;
  try {
    assertBeforeDeadline(
      actionStarted,
      PRE_FLIGHT_DEADLINE_SECONDS,
      "PREFLIGHT_DEADLINE_EXPIRED",
    );
    completeStage("NAMESPACE_START_DEADLINE_ACCEPTED");
    actionIdRoot = path.win32.dirname(plan.action_root);
    const expectedActionIdRoot = path.win32.join(ACTION_NAMESPACE_ROOT, ACTION_ID);
    if (lowerPath(actionIdRoot) !== lowerPath(expectedActionIdRoot)) {
      refuse("ACTION_ID_ROOT_BINDING_MISMATCH");
    }
    await assertExistingDirectory(ACTION_NAMESPACE_ROOT, "ACTION_PARENT_INVALID");
    completeStage("NAMESPACE_PARENT_ACCEPTED");
    await expectAbsent(actionIdRoot, "ACTION_ID_ROOT_NOT_FRESH");
    completeStage("ACTION_ROOT_ABSENCE_ACCEPTED");
  } catch {
    return makeTransportPreflightReceipt(
      highestCompletedStage,
      transportRefusalCodeForStage(highestCompletedStage),
    );
  }
  try {
    await mkdir(actionIdRoot, { recursive: false });
  } catch {
    try {
      await expectAbsent(actionIdRoot, "ACTION_ID_ROOT_CREATE_STATE_UNPROVED");
    } catch {
      return makeTransportPreflightReceipt(
        "ACTION_ROOT_ABSENCE_ACCEPTED",
        "ACTION_ROOT_CREATE_REFUSED_STATE_UNPROVED",
        "STATE_UNPROVED_AFTER_CREATE_REFUSAL",
      );
    }
    return makeTransportPreflightReceipt(
      "ACTION_ROOT_ABSENCE_ACCEPTED",
      "ACTION_ROOT_CREATE_REFUSED_ABSENCE_PROVED",
      "ABSENCE_PROVED_AFTER_CREATE_REFUSAL",
    );
  }
  try {
    await expectAbsent(plan.action_root, "ACTION_ROOT_NOT_FRESH");
    await mkdir(plan.action_root, { recursive: false });
    await mkdir(plan.work_root, { recursive: false });
    await mkdir(plan.temp_root, { recursive: false });
    await mkdir(plan.capture_root, { recursive: false });
    await mkdir(path.win32.dirname(plan.evidence_path), { recursive: false });
  } catch (error) {
    throw normalizeRefusal(error, "ACTION_NAMESPACE_CREATE_FAILED");
  }
  await assertExistingDirectory(actionIdRoot, "ACTION_ID_ROOT_INVALID");
  await assertExistingDirectory(plan.action_root, "ACTION_ROOT_INVALID");
  await assertExistingDirectory(plan.work_root, "WORK_ROOT_INVALID");
  await assertExistingDirectory(plan.temp_root, "TEMP_ROOT_INVALID");
  await assertExistingDirectory(plan.capture_root, "CAPTURE_ROOT_INVALID");
  await assertExistingDirectory(
    path.win32.dirname(plan.evidence_path),
    "EVIDENCE_ROOT_INVALID",
  );
  const leaves = [
    plan.evidence_path,
    plan.evidence_pending_path,
    plan.intent_path,
    plan.intent_pending_path,
    plan.outcome_path,
    plan.outcome_pending_path,
    plan.stdout_capture_path,
    plan.stdout_capture_pending_path,
    plan.stderr_capture_path,
    plan.stderr_capture_pending_path,
    plan.terminal_path,
    plan.terminal_pending_path,
  ];
  for (const leaf of leaves) {
    await expectAbsent(leaf, "ACTION_LEAF_NOT_FRESH");
  }
  assertBeforeDeadline(
    actionStarted,
    PRE_FLIGHT_DEADLINE_SECONDS,
    "PREFLIGHT_DEADLINE_EXPIRED",
  );
  return null;
}

function createRule191StdoutObserver() {
  return {
    present: false,
    overflow: false,
    unexpected: false,
    invalid: false,
    unknownChunkType: false,
    recordIndex: 0,
    recordOffset: 0,
    observedSaturated: 0,
    endObserved: false,
    closeObserved: false,
    streamErrorObserved: false,
    finalized: false,
  };
}

function addSaturatedObservation(state, length) {
  if (length <= 0) {
    return;
  }
  state.present = true;
  const remaining = STREAM_OBSERVATION_SATURATION - state.observedSaturated;
  if (length >= remaining) {
    state.observedSaturated = STREAM_OBSERVATION_SATURATION;
  } else {
    state.observedSaturated += length;
  }
  if (state.observedSaturated > ENTRY_MARKER_AGGREGATE_BYTE_COUNT) {
    state.overflow = true;
  }
}

function observeRule191StdoutChunk(state, chunk) {
  if (!Buffer.isBuffer(chunk)) {
    state.invalid = true;
    state.unexpected = true;
    state.unknownChunkType = true;
    if (ArrayBuffer.isView(chunk) && typeof chunk.fill === "function") {
      try {
        addSaturatedObservation(state, chunk.byteLength);
      } finally {
        chunk.fill(0);
      }
    }
    return;
  }
  try {
    addSaturatedObservation(state, chunk.length);
    if (state.invalid) {
      return;
    }
    for (let index = 0; index < chunk.length; index += 1) {
      if (state.recordIndex >= MARKER_RECORDS.length) {
        state.invalid = true;
        state.unexpected = true;
        state.overflow = true;
        break;
      }
      const record = MARKER_RECORDS[state.recordIndex];
      if (chunk[index] !== record[state.recordOffset]) {
        state.invalid = true;
        state.unexpected = true;
        break;
      }
      state.recordOffset += 1;
      if (state.recordOffset === record.length) {
        state.recordIndex += 1;
        state.recordOffset = 0;
      }
    }
  } finally {
    chunk.fill(0);
  }
}

function finalizeRule191StdoutObserver(state) {
  if (!state.finalized) {
    state.finalized = true;
    if (
      state.recordOffset !== 0 ||
      !state.endObserved ||
      state.streamErrorObserved ||
      state.unknownChunkType
    ) {
      state.invalid = true;
      state.unexpected = true;
    }
  }
  let sequence;
  if (state.invalid) {
    sequence = "INVALID";
  } else if (state.recordIndex === ENTRY_MARKER_COUNT) {
    sequence = "COMPLETE";
  } else if (state.recordIndex === 0) {
    sequence = "EMPTY_PREFIX";
  } else {
    sequence = "VALID_WHOLE_RECORD_PREFIX";
  }
  return {
    sequence,
    verifiedCount: state.recordIndex,
    highestStage:
      state.recordIndex === 0
        ? "NONE"
        : MARKER_STAGE_NAMES[state.recordIndex - 1],
  };
}

function createRule191StderrObserver() {
  return {
    present: false,
    overflow: false,
    unknownChunkType: false,
    observedSaturated: 0,
    endObserved: false,
    closeObserved: false,
    streamErrorObserved: false,
  };
}

function observeRule191StderrChunk(state, chunk) {
  if (!Buffer.isBuffer(chunk)) {
    state.unknownChunkType = true;
    if (ArrayBuffer.isView(chunk) && typeof chunk.fill === "function") {
      try {
        addSaturatedObservation(state, chunk.byteLength);
      } finally {
        chunk.fill(0);
      }
    }
    return;
  }
  try {
    addSaturatedObservation(state, chunk.length);
  } finally {
    chunk.fill(0);
  }
}

function buildExactEnvironment(plan, options) {
  const environment = {
    HOMEDRIVE: "",
    HOMEPATH: "",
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
    USERDOMAIN: "",
    USERNAME: "",
    USERPROFILE: "",
  };
  if (
    Object.keys(environment).length !== 22 ||
    !sameStringArray(Object.keys(environment), ENVIRONMENT_NAMES)
  ) {
    refuse("INTERNAL_ENVIRONMENT_INVENTORY_INVALID");
  }
  return environment;
}

function createProcessState() {
  return {
    spawnAttempted: false,
    spawnObserved: false,
    spawnErrorObserved: false,
    exitObserved: false,
    exitCode: null,
    signalObserved: false,
    closeObserved: false,
    cancelRequested: false,
    cancelAccepted: false,
    terminationRequested: false,
    terminationAccepted: false,
    outerDeadlineExpired: false,
    stdout: createRule191StdoutObserver(),
    stderr: createRule191StderrObserver(),
  };
}

function classifyExit(state) {
  if (!state.exitObserved) {
    return "NOT_OBSERVED";
  }
  if (state.signalObserved && state.exitCode !== null) {
    return "AMBIGUOUS";
  }
  if (state.signalObserved) {
    return "SIGNAL_ONLY";
  }
  if (state.exitCode === 0) {
    return "CODE_0";
  }
  if (state.exitCode === 2) {
    return "CODE_2";
  }
  if (state.exitCode === 70) {
    return "CODE_70";
  }
  return "OTHER_CODE";
}

async function runHost(plan, options, actionStarted) {
  const state = createProcessState();
  const environment = buildExactEnvironment(plan, options);
  const argumentsVector = [
    "-NoLogo",
    "-NoProfile",
    "-NonInteractive",
    "-ExecutionPolicy",
    "Bypass",
    "-File",
    plan.entry_path,
    "-Mode",
    MODE,
    "-ActionId",
    ACTION_ID,
    "-Attempt",
    ATTEMPT,
    "-PlanSha256",
    options.planSha256,
  ];
  let child;
  state.spawnAttempted = true;
  try {
    child = spawn(HOST_EXECUTABLE, argumentsVector, {
      cwd: AUTHORIZED_ROOT,
      env: environment,
      shell: false,
      windowsHide: true,
      stdio: ["ignore", "pipe", "pipe"],
    });
  } catch {
    state.spawnErrorObserved = true;
    return state;
  }

  let closeResolver;
  let outerRejecter;
  const closePromise = new Promise((resolve) => {
    closeResolver = resolve;
  });
  const outerPromise = new Promise((resolve, reject) => {
    void resolve;
    outerRejecter = reject;
  });
  child.once("spawn", () => {
    state.spawnObserved = true;
  });
  child.once("error", () => {
    state.spawnErrorObserved = true;
  });
  child.once("exit", (code, signal) => {
    state.exitObserved = true;
    state.exitCode = Number.isInteger(code) ? code : null;
    state.signalObserved = signal !== null;
  });
  child.once("close", () => {
    state.closeObserved = true;
    closeResolver();
  });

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
    const completeEnd = () => {
      if (!endCompleted) {
        endCompleted = true;
        endResolver();
      }
    };
    stream.on("data", (chunk) => observeChunk(observer, chunk));
    stream.once("end", () => {
      observer.endObserved = true;
      completeEnd();
    });
    stream.once("error", () => {
      observer.streamErrorObserved = true;
      completeEnd();
    });
    stream.once("close", () => {
      observer.closeObserved = true;
      closeResolver();
    });
    return { closePromise, endPromise };
  }

  const stdoutCompletion = bindStreamCompletion(
    child.stdout,
    state.stdout,
    observeRule191StdoutChunk,
  );
  const stderrCompletion = bindStreamCompletion(
    child.stderr,
    state.stderr,
    observeRule191StderrChunk,
  );
  const stdoutEndPromise = stdoutCompletion.endPromise;
  const stdoutClosePromise = stdoutCompletion.closePromise;
  const stderrEndPromise = stderrCompletion.endPromise;
  const stderrClosePromise = stderrCompletion.closePromise;
  const invalidStdioShape =
    child.stdin !== null || child.stdout === null || child.stderr === null;
  if (invalidStdioShape) {
    state.spawnErrorObserved = true;
    state.terminationRequested = true;
    try {
      state.terminationAccepted = child.kill();
    } catch {
      state.terminationAccepted = false;
    }
  }

  const cancellationTimer = setTimeout(() => {
    if (!state.closeObserved) {
      state.cancelRequested = true;
      try {
        state.cancelAccepted = child.kill();
      } catch {
        state.cancelAccepted = false;
      }
    }
  }, absoluteRemainingMilliseconds(actionStarted, HOST_CANCELLATION_DEADLINE_SECONDS));
  const terminationTimer = setTimeout(() => {
    if (!state.closeObserved) {
      state.terminationRequested = true;
      try {
        state.terminationAccepted = child.kill();
      } catch {
        state.terminationAccepted = false;
      }
    }
  }, absoluteRemainingMilliseconds(actionStarted, HOST_TERMINATION_DEADLINE_SECONDS));
  const outerTimer = setTimeout(() => {
    if (!state.closeObserved) {
      state.outerDeadlineExpired = true;
      try {
        child.kill();
      } catch {
        // The deadline and missing close facts remain authoritative.
      }
      outerRejecter(new Rule193TransportRefusal("HOST_TERMINATION_UNPROVED"));
    }
  }, absoluteRemainingMilliseconds(actionStarted, OUTER_DEADLINE_SECONDS));

  try {
    await Promise.race([
      Promise.all([
        closePromise,
        stdoutEndPromise,
        stdoutClosePromise,
        stderrEndPromise,
        stderrClosePromise,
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

async function captureSentinelsAbsent(plan) {
  const sentinels = [
    plan.stdout_capture_path,
    plan.stdout_capture_pending_path,
    plan.stderr_capture_path,
    plan.stderr_capture_pending_path,
  ];
  try {
    for (const candidate of sentinels) {
      await expectAbsent(candidate, "CAPTURE_SENTINEL_PRESENT");
    }
    return true;
  } catch {
    return false;
  }
}

function validateOutcomeCommon(outcome, plan, options) {
  assertExactKeys(outcome, OUTCOME_KEYS, "OUTCOME_KEY_INVENTORY_INVALID");
  const exact = {
    action_id: ACTION_ID,
    attempt: ATTEMPT,
    authority_consumed: false,
    authority_disposition: "NOT_APPLICABLE_INERT_NO_EXTERNAL_CONTACT",
    contact_phase: "INERT_FIXTURE_ONLY",
    environment_values_persisted: false,
    expected_name_count: 22,
    mode: MODE,
    plan_sha256: options.planSha256,
    schema: OUTCOME_SCHEMA,
    terminal_ownership: "OUTER_TRANSPORT_SOLE_OWNER",
  };
  for (const [key, expected] of Object.entries(exact)) {
    if (outcome[key] !== expected) {
      refuse("OUTCOME_BINDING_MISMATCH");
    }
  }
  assertSafeInteger(outcome.actual_name_count, -1, 64, "OUTCOME_COUNT_INVALID");
  assertSafeInteger(outcome.content_length, 0, BODY_BYTE_LIMIT, "OUTCOME_COUNT_INVALID");
  assertSafeInteger(
    outcome.evidence_byte_count,
    0,
    BODY_BYTE_LIMIT,
    "OUTCOME_COUNT_INVALID",
  );
  assertSafeInteger(
    outcome.intent_byte_count,
    0,
    MAX_INTENT_BYTES,
    "OUTCOME_COUNT_INVALID",
  );
  assertSafeInteger(outcome.observed_status_code, 0, 599, "OUTCOME_STATUS_INVALID");
  assertAsciiString(outcome.content_type, 256, "OUTCOME_TEXT_FIELD_INVALID");
  assertAsciiString(outcome.content_encoding, 64, "OUTCOME_TEXT_FIELD_INVALID");
  assertAsciiString(outcome.retrieval_time_utc, 64, "OUTCOME_TEXT_FIELD_INVALID");
  assertAsciiString(outcome.evidence_path, 1_024, "OUTCOME_TEXT_FIELD_INVALID");
  assertAsciiString(outcome.intent_path, 1_024, "OUTCOME_TEXT_FIELD_INVALID");
  assertAsciiString(outcome.evidence_sha256, 64, "OUTCOME_TEXT_FIELD_INVALID");
  assertAsciiString(outcome.intent_sha256, 64, "OUTCOME_TEXT_FIELD_INVALID");
  assertAsciiString(outcome.entry_sha256, 64, "OUTCOME_TEXT_FIELD_INVALID");
  assertAsciiString(outcome.transport_sha256, 64, "OUTCOME_TEXT_FIELD_INVALID");
  assertClosedCode(outcome.cleanup_disposition, "OUTCOME_CODE_INVALID");
  assertClosedCode(outcome.entry_status, "OUTCOME_CODE_INVALID");
  assertClosedCode(
    outcome.environment_validation_disposition,
    "OUTCOME_CODE_INVALID",
  );
  assertClosedCode(outcome.refusal_code, "OUTCOME_CODE_INVALID");
  assertClosedCode(outcome.retrieval_clock_assurance, "OUTCOME_CODE_INVALID");
  assertClosedCode(outcome.retrieval_time_disposition, "OUTCOME_CODE_INVALID");
  assertSortedUniqueStrings(outcome.missing_names, 22, "OUTCOME_NAMES_INVALID");
  assertSortedUniqueStrings(outcome.surplus_names, 42, "OUTCOME_NAMES_INVALID");
  assertSortedUniqueStrings(outcome.value_drift_names, 22, "OUTCOME_NAMES_INVALID");
  for (const name of [...outcome.missing_names, ...outcome.value_drift_names]) {
    if (!ENVIRONMENT_DIAGNOSTIC_NAMES.includes(name)) {
      refuse("OUTCOME_NAMES_INVALID");
    }
  }
  for (const name of outcome.surplus_names) {
    if (
      !/^[A-Z_][A-Z0-9_]{0,127}$/.test(name) ||
      ENVIRONMENT_DIAGNOSTIC_NAMES.includes(name)
    ) {
      refuse("OUTCOME_NAMES_INVALID");
    }
  }
  if (
    new Set([...outcome.missing_names, ...outcome.value_drift_names]).size !==
    outcome.missing_names.length + outcome.value_drift_names.length
  ) {
    refuse("OUTCOME_NAMES_INVALID");
  }
}

function validateClosedEnvironmentTuple(outcome) {
  const missingEmpty = outcome.missing_names.length === 0;
  const surplusEmpty = outcome.surplus_names.length === 0;
  const valueDriftEmpty = outcome.value_drift_names.length === 0;
  switch (outcome.environment_validation_disposition) {
    case "NOT_REACHED":
    case "OBSERVED_ENVIRONMENT_OVER_LIMIT":
      if (
        outcome.actual_name_count !== -1 ||
        !missingEmpty ||
        !surplusEmpty ||
        !valueDriftEmpty
      ) {
        refuse("OUTCOME_ENVIRONMENT_TUPLE_INVALID");
      }
      return false;
    case "LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME":
      if (
        outcome.actual_name_count < 0 ||
        !missingEmpty ||
        !surplusEmpty ||
        !valueDriftEmpty
      ) {
        refuse("OUTCOME_ENVIRONMENT_TUPLE_INVALID");
      }
      return false;
    case "KEYSET_DRIFT":
      if (
        valueDriftEmpty === false ||
        outcome.missing_names.length + outcome.surplus_names.length === 0 ||
        outcome.actual_name_count !==
          22 - outcome.missing_names.length + outcome.surplus_names.length
      ) {
        refuse("OUTCOME_ENVIRONMENT_TUPLE_INVALID");
      }
      return false;
    case "VALUE_DRIFT":
      if (
        outcome.actual_name_count !== 22 ||
        !missingEmpty ||
        !surplusEmpty ||
        valueDriftEmpty
      ) {
        refuse("OUTCOME_ENVIRONMENT_TUPLE_INVALID");
      }
      return false;
    case "EXACT_22_MEMBER_MATCH":
      if (
        outcome.actual_name_count !== 22 ||
        !missingEmpty ||
        !surplusEmpty ||
        !valueDriftEmpty
      ) {
        refuse("OUTCOME_ENVIRONMENT_TUPLE_INVALID");
      }
      return true;
    default:
      refuse("OUTCOME_ENVIRONMENT_TUPLE_INVALID");
  }
}

function validateClosedInertOutcomeTuple(outcome) {
  if (
    !["CLEANUP_COMPLETE", "CLEANUP_FAILURE"].includes(
      outcome.cleanup_disposition,
    ) ||
    outcome.retrieval_clock_assurance !== "NOT_APPLICABLE" ||
    outcome.retrieval_time_disposition !== "NOT_APPLICABLE" ||
    outcome.retrieval_time_utc !== ""
  ) {
    refuse("OUTCOME_INERT_TUPLE_INVALID");
  }
  const environmentExact = validateClosedEnvironmentTuple(outcome);
  const unobserved =
    outcome.observed_status_code === 0 &&
    outcome.content_length === 0 &&
    outcome.content_type === "NOT_OBSERVED" &&
    outcome.content_encoding === "NOT_OBSERVED";
  const observed =
    outcome.observed_status_code === 200 &&
    outcome.content_length >= 1 &&
    outcome.content_type === "text/plain" &&
    (outcome.content_encoding === "" || outcome.content_encoding === "identity");
  if (!unobserved && !observed) {
    refuse("OUTCOME_OBSERVATION_TUPLE_INVALID");
  }
  const intentPresent = outcome.intent_byte_count > 0;
  const evidencePresent = outcome.evidence_byte_count > 0;
  if (
    (!intentPresent && (observed || evidencePresent)) ||
    ((intentPresent || evidencePresent) && !environmentExact) ||
    (evidencePresent &&
      (!observed || outcome.evidence_byte_count !== outcome.content_length))
  ) {
    refuse("OUTCOME_PROGRESS_TUPLE_INVALID");
  }
  return { environmentExact, evidencePresent, intentPresent, observed };
}

async function validateClaimedFile(
  claimedPath,
  finalPath,
  pendingPath,
  byteCount,
  sha256,
  maximumBytes,
) {
  await expectAbsent(pendingPath, "OUTCOME_PENDING_PRESENT");
  if (byteCount === 0) {
    if (claimedPath !== "" || sha256 !== "NOT_APPLICABLE") {
      refuse("OUTCOME_EMPTY_IDENTITY_INVALID");
    }
    await expectAbsent(finalPath, "OUTCOME_EMPTY_CLAIM_PRESENT");
    return;
  }
  if (claimedPath !== finalPath) {
    refuse("OUTCOME_CLAIM_PATH_INVALID");
  }
  assertUpperSha256(sha256, "OUTCOME_CLAIM_SHA_INVALID");
  await verifyFileIdentity(
    finalPath,
    byteCount,
    sha256,
    maximumBytes,
    "OUTCOME_CLAIM_IDENTITY_MISMATCH",
  );
}

async function observeOutcomeReceipt(plan, options, exitClass) {
  try {
    await expectAbsent(plan.outcome_pending_path, "OUTCOME_PENDING_PRESENT");
  } catch {
    return "PRESENT_UNPROVED";
  }
  let receipt;
  try {
    receipt = await readRegularFileStable(
      plan.outcome_path,
      MAX_OUTCOME_BYTES,
      "OUTCOME_READ_FAILED",
    );
  } catch {
    try {
      await lstat(plan.outcome_path, { bigint: true });
    } catch (stateError) {
      if (stateError && stateError.code === "ENOENT") {
        return "ABSENT";
      }
    }
    return "READ_FAILURE";
  }
  try {
    const outcome = parseCanonicalJsonBytes(
      receipt.bytes,
      "OUTCOME_CANONICAL_INVALID",
    );
    validateOutcomeCommon(outcome, plan, options);
    const closedTuple = validateClosedInertOutcomeTuple(outcome);
    await validateClaimedFile(
      outcome.intent_path,
      plan.intent_path,
      plan.intent_pending_path,
      outcome.intent_byte_count,
      outcome.intent_sha256,
      MAX_INTENT_BYTES,
    );
    await validateClaimedFile(
      outcome.evidence_path,
      plan.evidence_path,
      plan.evidence_pending_path,
      outcome.evidence_byte_count,
      outcome.evidence_sha256,
      BODY_BYTE_LIMIT,
    );
    const exactLaunchBindings =
      outcome.entry_sha256 === plan.entry_sha256 &&
      outcome.transport_sha256 === plan.transport_sha256;
    const unavailableLaunchBindings =
      outcome.entry_sha256 === "NOT_APPLICABLE" &&
      outcome.transport_sha256 === "NOT_APPLICABLE";
    const success =
      exitClass === "CODE_0" &&
      exactLaunchBindings &&
      outcome.entry_status === "ENTRY_SUCCESS" &&
      outcome.refusal_code === "NONE" &&
      outcome.cleanup_disposition === "CLEANUP_COMPLETE" &&
      closedTuple.environmentExact &&
      closedTuple.observed &&
      closedTuple.intentPresent &&
      closedTuple.evidencePresent;
    if (success) {
      return "EXACT_BOUND_SUCCESS";
    }
    const unavailableLaunchRefusal =
      unavailableLaunchBindings &&
      outcome.refusal_code === "LAUNCH_SHA256_BINDING_INVALID" &&
      outcome.cleanup_disposition === "CLEANUP_COMPLETE" &&
      outcome.environment_validation_disposition === "NOT_REACHED" &&
      !closedTuple.environmentExact &&
      !closedTuple.observed &&
      !closedTuple.intentPresent &&
      !closedTuple.evidencePresent;
    const exactLaunchRefusal =
      exactLaunchBindings &&
      outcome.refusal_code !== "LAUNCH_SHA256_BINDING_INVALID";
    const controlledRefusal =
      exitClass === "CODE_2" &&
      outcome.entry_status === "ENTRY_REFUSED" &&
      outcome.refusal_code !== "NONE" &&
      (exactLaunchRefusal || unavailableLaunchRefusal);
    if (controlledRefusal) {
      return "EXACT_BOUND_REFUSAL";
    }
    return "PRESENT_UNPROVED";
  } catch {
    return "PRESENT_UNPROVED";
  } finally {
    receipt.bytes.fill(0);
  }
}

function buildRule191TerminalRecord(
  processState,
  marker,
  outcomeReceipt,
  sentinelsAbsent,
  postRunBindingsVerified,
) {
  const exitClass = classifyExit(processState);
  const markerComplete =
    marker.sequence === "COMPLETE" &&
    marker.verifiedCount === ENTRY_MARKER_COUNT &&
    marker.highestStage === "CONTROLLED_RETURN_READY";
  const stdoutComplete =
    markerComplete &&
    processState.stdout.endObserved &&
    processState.stdout.closeObserved &&
    !processState.stdout.streamErrorObserved &&
    !processState.stdout.overflow &&
    !processState.stdout.unexpected;
  const streamContractComplete =
    processState.stdout.endObserved &&
    processState.stdout.closeObserved &&
    !processState.stdout.streamErrorObserved &&
    !processState.stdout.overflow &&
    !processState.stdout.unexpected &&
    processState.stderr.endObserved &&
    processState.stderr.closeObserved &&
    !processState.stderr.streamErrorObserved &&
    !processState.stderr.present &&
    !processState.stderr.overflow &&
    !processState.stderr.unknownChunkType;
  const processContractComplete =
    processState.spawnObserved &&
    !processState.spawnErrorObserved &&
    processState.exitObserved &&
    processState.closeObserved &&
    !processState.signalObserved &&
    !processState.cancelRequested &&
    !processState.terminationRequested &&
    !processState.outerDeadlineExpired;
  let terminalDisposition = "TRANSPORT_REFUSAL";
  if (
    markerComplete &&
    streamContractComplete &&
    processContractComplete &&
    exitClass === "CODE_0" &&
    outcomeReceipt === "EXACT_BOUND_SUCCESS" &&
    sentinelsAbsent &&
    postRunBindingsVerified
  ) {
    terminalDisposition = "INERT_REHEARSAL_SUCCESS";
  } else if (
    markerComplete &&
    streamContractComplete &&
    processContractComplete &&
    exitClass === "CODE_2" &&
    outcomeReceipt === "EXACT_BOUND_REFUSAL" &&
    sentinelsAbsent &&
    postRunBindingsVerified
  ) {
    terminalDisposition = "CONTROLLED_REFUSAL";
  }
  return {
    action_id: ACTION_ID,
    assurance:
      "REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION",
    attempt: ATTEMPT,
    highest_verified_stage: marker.highestStage,
    host_close_observed: processState.closeObserved,
    host_exit_observed: processState.exitObserved,
    host_exit_class: exitClass,
    host_spawn_observed: processState.spawnObserved,
    marker_sequence: marker.sequence,
    mode: MODE,
    outcome_receipt: outcomeReceipt,
    post_run_bindings_verified: postRunBindingsVerified,
    reserved_capture_paths_absent: sentinelsAbsent,
    schema: TERMINAL_SCHEMA,
    stderr_overflow: processState.stderr.overflow,
    stderr_present: processState.stderr.present,
    stdout_complete: stdoutComplete,
    stdout_overflow: processState.stdout.overflow,
    stdout_present: processState.stdout.present,
    stdout_unexpected: processState.stdout.unexpected,
    terminal_disposition: terminalDisposition,
    verified_record_count: marker.verifiedCount,
  };
}

async function writeAllAndSync(handle, bytes, code) {
  let offset = 0;
  while (offset < bytes.length) {
    const result = await handle.write(bytes, offset, bytes.length - offset, offset);
    if (result.bytesWritten <= 0) {
      refuse(code);
    }
    offset += result.bytesWritten;
  }
  await handle.sync();
}

async function publishTerminalCreateOnce(plan, terminalRecord, actionStarted) {
  const bytes = canonicalJsonBytes(terminalRecord);
  if (bytes.length > MAX_TERMINAL_BYTES) {
    bytes.fill(0);
    refuse("TERMINAL_TOO_LARGE");
  }
  const byteCount = bytes.length;
  const sha256 = sha256Upper(bytes);
  let handle;
  try {
    assertBeforeDeadline(
      actionStarted,
      OUTER_DEADLINE_SECONDS,
      "TERMINAL_PUBLICATION_DEADLINE_EXPIRED",
    );
    await expectAbsent(plan.terminal_pending_path, "TERMINAL_PATH_NOT_FRESH");
    await expectAbsent(plan.terminal_path, "TERMINAL_PATH_NOT_FRESH");
    handle = await open(plan.terminal_pending_path, "wx");
    await writeAllAndSync(handle, bytes, "TERMINAL_PENDING_WRITE_FAILED");
    await handle.close();
    handle = undefined;
    const pendingReadback = await readRegularFileStable(
      plan.terminal_pending_path,
      MAX_TERMINAL_BYTES,
      "TERMINAL_PENDING_READBACK_FAILED",
    );
    try {
      if (
        pendingReadback.bytes.length !== byteCount ||
        sha256Upper(pendingReadback.bytes) !== sha256 ||
        !pendingReadback.bytes.equals(bytes)
      ) {
        refuse("TERMINAL_PENDING_READBACK_MISMATCH");
      }
    } finally {
      pendingReadback.bytes.fill(0);
    }
    assertBeforeDeadline(
      actionStarted,
      OUTER_DEADLINE_SECONDS,
      "TERMINAL_PUBLICATION_DEADLINE_EXPIRED",
    );
    const pendingBeforeLink = await assertNoReparseExistingPath(
      plan.terminal_pending_path,
      false,
      "TERMINAL_PENDING_INVALID",
    );
    if (pendingBeforeLink.nlink !== 1n) {
      refuse("TERMINAL_PENDING_LINK_COUNT_INVALID");
    }
    await link(plan.terminal_pending_path, plan.terminal_path);
    const pendingTwoLink = await assertNoReparseExistingPath(
      plan.terminal_pending_path,
      false,
      "TERMINAL_TWO_LINK_PROOF_FAILED",
    );
    const finalTwoLink = await assertNoReparseExistingPath(
      plan.terminal_path,
      false,
      "TERMINAL_TWO_LINK_PROOF_FAILED",
    );
    if (
      pendingTwoLink.nlink !== 2n ||
      finalTwoLink.nlink !== 2n ||
      !sameDirectIdentity(pendingTwoLink, finalTwoLink)
    ) {
      refuse("TERMINAL_TWO_LINK_PROOF_FAILED");
    }
    assertBeforeDeadline(
      actionStarted,
      OUTER_DEADLINE_SECONDS,
      "TERMINAL_PUBLICATION_DEADLINE_EXPIRED",
    );
    await unlink(plan.terminal_pending_path);
    assertBeforeDeadline(
      actionStarted,
      OUTER_DEADLINE_SECONDS,
      "TERMINAL_PUBLICATION_DEADLINE_EXPIRED",
    );
    const finalSingleLink = await assertNoReparseExistingPath(
      plan.terminal_path,
      false,
      "TERMINAL_FINAL_LINK_PROOF_FAILED",
    );
    if (
      finalSingleLink.nlink !== 1n ||
      !sameDirectIdentity(finalTwoLink, finalSingleLink)
    ) {
      refuse("TERMINAL_FINAL_LINK_PROOF_FAILED");
    }
    await expectAbsent(
      plan.terminal_pending_path,
      "TERMINAL_PENDING_REMOVAL_UNPROVED",
    );
    const readback = await readRegularFileStable(
      plan.terminal_path,
      MAX_TERMINAL_BYTES,
      "TERMINAL_READBACK_FAILED",
    );
    try {
      if (!readback.bytes.equals(bytes)) {
        refuse("TERMINAL_READBACK_MISMATCH");
      }
    } finally {
      readback.bytes.fill(0);
    }
    assertBeforeDeadline(
      actionStarted,
      OUTER_DEADLINE_SECONDS,
      "TERMINAL_PUBLICATION_DEADLINE_EXPIRED",
    );
    return { byteCount, sha256 };
  } catch (error) {
    throw normalizeRefusal(error, "TERMINAL_PUBLICATION_FAILED");
  } finally {
    bytes.fill(0);
    if (handle !== undefined) {
      try {
        await handle.close();
      } catch {
        // Failure material is deliberately retained; no cleanup or retry follows.
      }
    }
  }
}

function deepFreeze(value) {
  if (value && typeof value === "object" && !Object.isFrozen(value)) {
    Object.freeze(value);
    for (const member of Object.values(value)) {
      deepFreeze(member);
    }
  }
  return value;
}

export const rule193PublicOfficialDocumentTextMarkerTransportContract =
  deepFreeze({
    actionId: ACTION_ID,
    attempt: ATTEMPT,
    entryMarkerAggregateByteCount: ENTRY_MARKER_AGGREGATE_BYTE_COUNT,
    entryMarkerAggregateSha256: ENTRY_MARKER_AGGREGATE_SHA256,
    entryMarkerCount: ENTRY_MARKER_COUNT,
    entryMarkerSchema: ENTRY_MARKER_SCHEMA,
    environmentMemberCount: ENVIRONMENT_NAMES.length,
    hostExecutable: HOST_EXECUTABLE,
    mode: MODE,
    planKeyCount: PLAN_KEYS.length,
    planSchema: PLAN_SCHEMA,
    terminalSchema: TERMINAL_SCHEMA,
  });

export async function runRule193PublicOfficialDocumentTextTransport(options) {
  let highestCompletedStage = "TRANSPORT_ENTERED";
  const advanceStage = (stage) => {
    highestCompletedStage = stage;
  };
  let actionStarted;
  try {
    actionStarted = performance.now();
    if (
      typeof actionStarted !== "number" ||
      !Number.isFinite(actionStarted) ||
      actionStarted < 0
    ) {
      refuse("TRANSPORT_CLOCK_INVALID");
    }
    advanceStage("CLOCK_ACCEPTED");
    consumeProcessGlobalOnceGuard();
    advanceStage("ONCE_GUARD_CONSUMED");
    assertRuntimePlatformArchContract();
    advanceStage("RUNTIME_PLATFORM_ARCH_ACCEPTED");
    assertImportUrlAndPathContract();
    advanceStage("IMPORT_URL_PATH_ACCEPTED");
  } catch {
    return makeTransportPreflightReceipt(
      highestCompletedStage,
      transportRefusalCodeForStage(highestCompletedStage),
    );
  }
  let context;
  try {
    context = await validatePlanAndPreflight(
      options,
      actionStarted,
      advanceStage,
    );
  } catch {
    return makeTransportPreflightReceipt(
      highestCompletedStage,
      transportRefusalCodeForStage(highestCompletedStage),
    );
  }
  const namespaceReceipt = await createActionNamespace(
    context.plan,
    actionStarted,
    advanceStage,
  );
  if (namespaceReceipt !== null) {
    return namespaceReceipt;
  }

  let processState;
  try {
    processState = await runHost(
      context.plan,
      context.options,
      actionStarted,
    );
  } catch (error) {
    throw normalizeRefusal(error, "HOST_RUN_REFUSED");
  }

  assertBeforeDeadline(
    actionStarted,
    HOST_TERMINATION_DEADLINE_SECONDS,
    "POST_RUN_DEADLINE_EXPIRED",
  );
  const postRunBindingsVerified = await verifyPostRunBindings(context, actionStarted);
  assertBeforeDeadline(
    actionStarted,
    HOST_TERMINATION_DEADLINE_SECONDS,
    "POST_RUN_DEADLINE_EXPIRED",
  );
  const marker = finalizeRule191StdoutObserver(processState.stdout);
  const exitClass = classifyExit(processState);
  const outcomeReceipt = await observeOutcomeReceipt(
    context.plan,
    context.options,
    exitClass,
  );
  assertBeforeDeadline(
    actionStarted,
    HOST_TERMINATION_DEADLINE_SECONDS,
    "POST_RUN_DEADLINE_EXPIRED",
  );
  const sentinelsAbsent = await captureSentinelsAbsent(context.plan);
  assertBeforeDeadline(
    actionStarted,
    HOST_TERMINATION_DEADLINE_SECONDS,
    "TERMINAL_PUBLICATION_RESERVE_UNAVAILABLE",
  );
  const terminalRecord = buildRule191TerminalRecord(
    processState,
    marker,
    outcomeReceipt,
    sentinelsAbsent,
    postRunBindingsVerified,
  );
  let terminalIdentity;
  try {
    terminalIdentity = await publishTerminalCreateOnce(
      context.plan,
      terminalRecord,
      actionStarted,
    );
  } catch (error) {
    throw normalizeRefusal(error, "TERMINALIZATION_REFUSED");
  }
  return deepFreeze({
    actionId: ACTION_ID,
    assurance:
      "REDUCED_ASSURANCE_SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION",
    attempt: ATTEMPT,
    exitClass,
    highestVerifiedStage: marker.highestStage,
    markerSequence: marker.sequence,
    mode: MODE,
    outcomeReceiptClass: outcomeReceipt,
    terminalByteCount: terminalIdentity.byteCount,
    terminalDisposition: terminalRecord.terminal_disposition,
    terminalSha256: terminalIdentity.sha256,
    verifiedMarkerCount: marker.verifiedCount,
  });
}
