/**
 * MRIE Rule 214 branch-aware Stage A outcome-publication stage-prefix diagnostic.
 *
 * DORMANT STATIC SOURCE ONLY. Beyond normal module loading, its top-level logic
 * installs only the disclosed process-local nonconfigurable once guard; it
 * issues no child-process creation, filesystem I/O, or network contact. A later
 * separately frozen and accepted action must call the sole exported inert-only
 * runner. The active runner does not decode, hash, persist, reproduce, or
 * classify child stdout or stderr and never opens an entry-created artifact for
 * content. It is an UNAUTHENTICATED_ORCHESTRATION_ASSUMPTION /
 * NOT_ACCEPTED_SUPERVISOR / NOT_INDEPENDENT_EVIDENCE_SOURCE.
 */

import { Buffer } from "node:buffer";
import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import {
  closeSync,
  fstatSync,
  fsyncSync,
  linkSync,
  lstatSync,
  openSync,
  readSync,
  realpathSync,
  unlinkSync,
  writeSync,
} from "node:fs";
import { link, lstat, mkdir, open, realpath, unlink } from "node:fs/promises";
import { arch as hostArch, platform as hostPlatform } from "node:os";
import path from "node:path";
import { performance } from "node:perf_hooks";
import { clearTimeout, setTimeout } from "node:timers";
import { URL, fileURLToPath } from "node:url";

const PROJECT_ROOT = "C:\\Projects\\Market Rotation Intelligence Engine";
const POWERSHELL_HOST =
  "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe";
const ENTRYPOINT = path.win32.join(
  PROJECT_ROOT,
  "scripts",
  "phase3d_rule214_public_official_document_text_normal_publisher_stage_diagnostic_entry.ps1",
);
const TRANSPORT_SOURCE = fileURLToPath(import.meta.url);
const EXPECTED_TRANSPORT_SOURCE = path.win32.join(
  PROJECT_ROOT,
  "scripts",
  "phase3d_rule214_public_official_document_text_normal_publisher_stage_diagnostic_transport.mjs",
);
const FIXTURE_PATH = path.win32.join(
  PROJECT_ROOT,
  "tests",
  "fixtures",
  "phase3d_rule99_public_official_document_text_inert_response.v1.json",
);
const EXPECTED_ENTRYPOINT_SHA256 =
  "ED0AB31B5F58B4D9755950E1195820C16D185488510DC785EE97D7AF1F60BF7B";
const EXPECTED_ENTRYPOINT_BYTES = 105_620;
const EXPECTED_FIXTURE_SHA256 =
  "D5779BBD8DCF043D05F7B99BAD23503E435FF1738DAB91466AACE8D207DC80D1";
const EXPECTED_FIXTURE_BYTES = 352;
const NAMESPACE_ROOT = path.win32.join(
  PROJECT_ROOT,
  "reports",
  "phase3d-rule99-public-official-document-text",
);
const PLANS_ROOT = path.win32.join(NAMESPACE_ROOT, "plans");
const ACTIONS_ROOT = path.win32.join(NAMESPACE_ROOT, "actions");
const MAX_PLAN_BYTES = 131_072;
const MAX_ENTRY_BYTES = 4_194_304;
const MAX_TRANSPORT_BYTES = 4_194_304;
const MAX_FIXTURE_BYTES = 131_072;
const MAX_CAPTURE_BYTES = 262_144;
const MAX_AGGREGATE_CAPTURE_BYTES = 524_288;
const MAX_PREOUTCOME_DIAGNOSTIC_STDERR_BYTES = 32_768;
const MAX_OUTCOME_BYTES = 262_144;
const MAX_TERMINAL_BYTES = 262_144;
const PRESPAWN_DEADLINE_MS = 30_000;
const PREOUTCOME_CLASSIFIER_BUDGET_MS = 2_000;
const OUTER_DEADLINE_MS = 300_000;
const HOST_CANCELLATION_MS = 240_000;
const TERMINATION_OBSERVATION_MS = 270_000;
const CONNECTOR_OPERATION = "SYSTEM_NET_HTTP_HTTP11_GET_RESPONSE_HEADERS_READ_EXACT_BODY";
const REQUEST_SCHEMA = "mrie.rule99.public_official_document_text.request.v1";
const RESPONSE_SCHEMA = "mrie.rule99.public_official_document_text.response_metadata.v1";
const INTENT_SCHEMA = "mrie.rule99.public_official_document_text.source_intent.v1";
const RETURNED_TEXT_SCHEMA = "mrie.rule99.public_official_document_text.returned_text.v1";
const ENTRY_OUTCOME_SCHEMA = "mrie.rule99.public_official_document_text.entry_outcome.v4";
const TERMINAL_SCHEMA_V2 = "mrie.rule99.public_official_document_text.terminal.v2";
const TERMINAL_SCHEMA_V3 =
  "mrie.rule214.public_official_document_text.normal_publisher_stage_diagnostic.terminal.v1";
const TERMINAL_OWNERSHIP = "OUTER_TRANSPORT_SOLE_OWNER";
const PREOUTCOME_DIAGNOSTIC_ASSURANCE =
  "NONAUTHORITATIVE_MEMORY_ONLY_SIGNATURE_CLASSIFICATION / " +
  "NOT_RAW_CAPTURE_EVIDENCE / NOT_CAUSAL_PROOF / NOT_INDEPENDENT_ATTESTATION";
const RULE173_DIAGNOSTIC_ASSURANCE =
  "SENSITIVE_LOCAL_DIAGNOSTIC / UNTRUSTED_CHILD_STDERR / NOT_CAUSAL_PROOF / " +
  "NOT_INDEPENDENT_ATTESTATION / NOT_REHEARSAL_EVIDENCE";
const REDIRECT_POLICY = "REFUSE_ALL_REDIRECTS_AND_CROSS_ORIGIN";
const LIVE_PROVIDERS = new Set([
  "GITHUB_ACTIONS",
  "MICROSOFT_AZURE_PIPELINES",
  "AWS_CODEBUILD",
]);
const LIVE_PROVIDER_ORIGINS = new Map([
  ["GITHUB_ACTIONS", "https://docs.github.com"],
  ["MICROSOFT_AZURE_PIPELINES", "https://learn.microsoft.com"],
  ["AWS_CODEBUILD", "https://docs.aws.amazon.com"],
]);
const EXPECTED_ENVIRONMENT_NAMES = Object.freeze([
  "MRIE_RULE99_STAGEA_ACTION_ID",
  "MRIE_RULE99_STAGEA_ATTEMPT",
  "MRIE_RULE99_STAGEA_ENTRY_PATH",
  "MRIE_RULE99_STAGEA_ENTRY_SHA256",
  "MRIE_RULE99_STAGEA_MODE",
  "MRIE_RULE99_STAGEA_PLAN_PATH",
  "MRIE_RULE99_STAGEA_PLAN_SHA256",
  "MRIE_RULE99_STAGEA_TRANSPORT_PATH",
  "MRIE_RULE99_STAGEA_TRANSPORT_SHA256",
  "PATH",
  "PATHEXT",
  "PSEXECUTIONPOLICYPREFERENCE",
  "PSMODULEPATH",
  "SYSTEMDRIVE",
  "SYSTEMROOT",
  "TEMP",
  "TMP",
]);
const LITERAL_EMPTY_ENVIRONMENT_NAMES = Object.freeze([]);
const BINDING_EMPTY_ENVIRONMENT_NAMES = Object.freeze([
  "MRIE_RULE99_STAGEA_ENTRY_SHA256",
  "MRIE_RULE99_STAGEA_PLAN_PATH",
  "MRIE_RULE99_STAGEA_TRANSPORT_SHA256",
  "TEMP",
  "TMP",
]);
const NOT_REACHED_ENVIRONMENT_REFUSAL_CODES = new Set([
  "LAUNCH_SHA256_BINDING_INVALID",
  "EXPECTED_ENVIRONMENT_NAME_COUNT_MISMATCH",
  "STAGE_A_UNCLASSIFIED_REFUSAL",
]);
const RESERVED_ENVIRONMENT_REFUSAL_DISPOSITIONS = new Map([
  ["LAUNCH_SHA256_BINDING_INVALID", "NOT_REACHED"],
  ["EXPECTED_ENVIRONMENT_NAME_COUNT_MISMATCH", "NOT_REACHED"],
  ["ENVIRONMENT_NAME_COUNT_BOUND_EXCEEDED", "OBSERVED_ENVIRONMENT_OVER_LIMIT"],
  ["UNREPORTABLE_ENVIRONMENT_NAME", "LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME"],
  ["DUPLICATE_ENVIRONMENT_NAME", "LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME"],
  ["ENVIRONMENT_DIAGNOSTIC_NAME_BOUND_EXCEEDED", "OBSERVED_ENVIRONMENT_OVER_LIMIT"],
  ["UNKNOWN_ENVIRONMENT_NAME", "KEYSET_DRIFT"],
  ["MISSING_ENVIRONMENT_NAME", "KEYSET_DRIFT"],
  ["ENVIRONMENT_BINDING_EMPTY", "VALUE_DRIFT"],
  ["TEMP_TMP_MISMATCH", "VALUE_DRIFT"],
  ["ENVIRONMENT_VALUE_DRIFT", "VALUE_DRIFT"],
  ["CONFIGURATION_HOOK_PRESENT", null],
  ["CONFIGURATION_HOOK_PREFIX_PRESENT", null],
]);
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
const DIAGNOSTIC_STORAGE_STATES = Object.freeze([
  "FINAL_EXACT_DIAGNOSTIC",
  "FINAL_EXACT_FAILURE_MATERIAL",
  "PENDING_EXACT_FAILURE_MATERIAL",
  "FINAL_IDENTITY_UNPROVED_FAILURE_MATERIAL",
  "PENDING_IDENTITY_UNPROVED_FAILURE_MATERIAL",
  "LOCATION_OR_ABSENCE_UNPROVED_FAILURE_MATERIAL",
  "ABSENCE_PROVED_NO_RAW_LEAF",
]);
const TEXT_REPRESENTATION =
  "TEXT_REPRESENTATION_ONLY / ORIGINAL_PROVIDER_RESPONSE_BYTES_NOT_CAPTURED / " +
  "NOT_ORIGINAL_RESPONSE_OR_PACKAGE_EVIDENCE";
const LIVE_CANDIDATE_DISPOSITION =
  "RULE99_PUBLIC_OFFICIAL_DOCUMENT_EVIDENCE_CANDIDATE / TEXT_REPRESENTATION_ONLY / " +
  "ORIGINAL_PROVIDER_RESPONSE_BYTES_NOT_CAPTURED / NOT_PROVIDER_SELECTION / " +
  "NOT_ACCOUNT_EVIDENCE / NOT_BUILD_OR_PACKAGE_EVIDENCE / NOT_HELPER_INPUT / " +
  "NOT_OPERATIONAL_AUTHORITY";
const INERT_CANDIDATE_DISPOSITION =
  "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL_CANDIDATE / NO_LIVE_EVIDENCE_CREDIT / " +
  "NOT_RULE2_SATISFIED / NOT_ACCEPTED";
const REFUSAL_DISPOSITION = "NO_CANDIDATE / REFUSED / NO_EVIDENCE_ACCEPTED";
const REFUSAL_MARK = Symbol("MRIE_RULE136_NORMALIZED_REFUSAL");
const STAGE_A_ENTRY_COMPLETE_BYTES = Buffer.from("STAGE_A_ENTRY_COMPLETE", "ascii");
const PREOUTCOME_OUTCOME_PUBLICATION_PATTERNS = fixedDiagnosticPatterns([
  "ENTRY_OUTCOME_PUBLICATION_OR_READBACK_FAILED",
]);
const PREOUTCOME_SIGNATURE_FAMILIES = Object.freeze([
  fixedDiagnosticFamily("POWERSHELL_PARSE_OR_COMPILATION_SIGNATURE", [
    "ParserError",
    "ParseException",
    "IncompleteParseException",
  ]),
  fixedDiagnosticFamily("POWERSHELL_PARAMETER_BINDING_SIGNATURE", [
    "ParameterBindingException",
    "ParameterBindingValidationException",
    "ParameterBindingArgumentTransformationException",
  ]),
  fixedDiagnosticFamily("POWERSHELL_POLICY_OR_AUTHORIZATION_SIGNATURE", [
    "PSSecurityException",
    "AuthorizationManager",
    "UnauthorizedAccessException",
  ]),
  fixedDiagnosticFamily("POWERSHELL_SCRIPT_OR_COMMAND_RESOLUTION_SIGNATURE", [
    "CommandNotFoundException",
    "ItemNotFoundException",
  ]),
  fixedDiagnosticFamily("POWERSHELL_TYPE_OR_ASSEMBLY_RESOLUTION_SIGNATURE", [
    "TypeNotFound",
    "FileNotFoundException",
    "FileLoadException",
    "BadImageFormatException",
  ]),
  fixedDiagnosticFamily("POWERSHELL_HOST_OR_ENGINE_INITIALIZATION_SIGNATURE", [
    "TypeInitializationException",
    "HostException",
    "PSInvalidOperationException",
  ]),
  fixedDiagnosticFamily("POWERSHELL_SCRIPT_RUNTIME_SIGNATURE", [
    "MethodInvocationException",
    "PropertyNotFoundException",
  ]),
  fixedDiagnosticFamily("CLR_OR_NATIVE_FATAL_SIGNATURE", [
    "SEHException",
    "AccessViolationException",
    "StackOverflowException",
    "OutOfMemoryException",
  ]),
]);

const MODES = new Map([
  [
    "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL",
    Object.freeze({
      diagnosticEnabled: true,
      planSchema: "mrie.rule99.public_official_document_text.inert_plan.v1",
      slug: "inert-official-document-text-rehearsal",
      terminalSchema: TERMINAL_SCHEMA_V3,
    }),
  ],
  [
    "RULE99_PUBLIC_OFFICIAL_DOCUMENT_TEXT_EVIDENCE",
    Object.freeze({
      diagnosticEnabled: false,
      planSchema: "mrie.rule99.public_official_document_text.live_plan.v1",
      slug: "public-official-document-text-evidence",
      terminalSchema: TERMINAL_SCHEMA_V2,
    }),
  ],
]);

const INVOCATION_KEY = Symbol.for(
  "mrie.rule214.public-official-document-text.normal-publisher-stage-diagnostic.invocation.v1",
);
const existingInvocationDescriptor = Object.getOwnPropertyDescriptor(globalThis, INVOCATION_KEY);
let invocationGuard;
if (existingInvocationDescriptor === undefined) {
  let consumed = false;
  invocationGuard = Object.freeze({
    consume() {
      if (consumed) return false;
      consumed = true;
      return true;
    },
  });
  Object.defineProperty(globalThis, INVOCATION_KEY, {
    configurable: false,
    enumerable: false,
    value: invocationGuard,
    writable: false,
  });
} else {
  invocationGuard = Object.freeze({
    consume() {
      return false;
    },
  });
}

function fixedDiagnosticPatterns(literals) {
  return Object.freeze(literals.map((literal) => Object.freeze({
    ascii: Buffer.from(literal, "ascii"),
    utf16le: Buffer.from(literal, "utf16le"),
  })));
}

function fixedDiagnosticFamily(disposition, literals) {
  return Object.freeze({
    disposition,
    patterns: fixedDiagnosticPatterns(literals),
  });
}

function refuse(code) {
  const error = new Error(code);
  error.code = code;
  Object.defineProperty(error, REFUSAL_MARK, {
    configurable: false,
    enumerable: false,
    value: true,
    writable: false,
  });
  return error;
}

function preserveMarkedRefusal(error, fallback) {
  try {
    if (error !== null && (typeof error === "object" || typeof error === "function")) {
      const mark = Object.getOwnPropertyDescriptor(error, REFUSAL_MARK);
      const code = Object.getOwnPropertyDescriptor(error, "code");
      if (
        mark !== undefined &&
        Object.prototype.hasOwnProperty.call(mark, "value") &&
        mark.value === true &&
        code !== undefined &&
        Object.prototype.hasOwnProperty.call(code, "value") &&
        typeof code.value === "string"
      ) {
        return error;
      }
    }
  } catch {}
  return refuse(fallback);
}

function ownDataStringCode(error) {
  try {
    if (error === null || (typeof error !== "object" && typeof error !== "function")) return null;
    const descriptor = Object.getOwnPropertyDescriptor(error, "code");
    if (
      descriptor === undefined ||
      !Object.prototype.hasOwnProperty.call(descriptor, "value") ||
      typeof descriptor.value !== "string"
    ) {
      return null;
    }
    return descriptor.value;
  } catch {
    return null;
  }
}

function deadline(deadlineAt, stage) {
  if (!Number.isFinite(deadlineAt) || performance.now() >= deadlineAt) {
    throw refuse(`COOPERATIVE_DEADLINE_EXPIRED_${stage}`);
  }
}

function requireExactKeys(value, expected, label) {
  if (value === null || typeof value !== "object" || Array.isArray(value)) {
    throw refuse(`${label}_NOT_OBJECT`);
  }
  const actual = Object.keys(value).sort();
  const wanted = [...expected].sort();
  if (
    actual.length !== wanted.length ||
    actual.some((member, index) => member !== wanted[index])
  ) {
    throw refuse(`${label}_UNKNOWN_OR_MISSING_MEMBER`);
  }
}

function canonicalJson(value, depth = 0) {
  if (depth > 32) throw refuse("JSON_DEPTH_EXCEEDED");
  if (value === null) return "null";
  if (typeof value === "string") {
    let output = '"';
    for (let index = 0; index < value.length; index += 1) {
      const unit = value.charCodeAt(index);
      if (unit === 8) output += "\\b";
      else if (unit === 9) output += "\\t";
      else if (unit === 10) output += "\\n";
      else if (unit === 12) output += "\\f";
      else if (unit === 13) output += "\\r";
      else if (unit === 34) output += '\\"';
      else if (unit === 92) output += "\\\\";
      else if (unit < 32 || unit > 126) {
        output += `\\u${unit.toString(16).padStart(4, "0")}`;
      } else output += String.fromCharCode(unit);
    }
    return `${output}"`;
  }
  if (typeof value === "boolean") return value ? "true" : "false";
  if (typeof value === "number") {
    if (!Number.isSafeInteger(value)) throw refuse("JSON_NONINTEGER_NUMBER");
    return String(value);
  }
  if (Array.isArray(value)) {
    return `[${value.map((item) => canonicalJson(item, depth + 1)).join(",")}]`;
  }
  if (typeof value === "object") {
    return `{${Object.keys(value)
      .sort()
      .map(
        (key) =>
          `${canonicalJson(key, depth + 1)}:${canonicalJson(value[key], depth + 1)}`,
      )
      .join(",")}}`;
  }
  throw refuse("JSON_UNSUPPORTED_VALUE");
}

function parseCanonicalRecord(identity, label, deadlineAt) {
  let primaryFailure = null;
  let record = null;
  try {
    deadline(deadlineAt, `${label}_PARSE_IMMEDIATELY_BEFORE`);
  } catch (error) {
    primaryFailure = error;
  }
  if (primaryFailure === null) {
    try {
      if (
        identity.bytes.length < 2 ||
        identity.bytes.at(-1) !== 10 ||
        identity.bytes.subarray(0, -1).some((value) => value < 32 || value > 126)
      ) {
        throw refuse(`${label}_NOT_ASCII_SAFE_ONE_LF_JSON`);
      }
      try {
        record = JSON.parse(identity.bytes.toString("utf8"));
      } catch {
        throw refuse(`${label}_INVALID_JSON`);
      }
    } catch (error) {
      primaryFailure = preserveMarkedRefusal(error, `${label}_PARSE_FAILED`);
    }
  }
  try {
    deadline(deadlineAt, `${label}_PARSE_IMMEDIATELY_AFTER`);
  } catch (error) {
    if (primaryFailure === null) primaryFailure = error;
  }
  if (primaryFailure !== null) throw primaryFailure;

  let expected = null;
  try {
    deadline(deadlineAt, `${label}_CANONICALIZE_IMMEDIATELY_BEFORE`);
  } catch (error) {
    primaryFailure = error;
  }
  if (primaryFailure === null) {
    try {
      expected = Buffer.from(`${canonicalJson(record)}\n`, "utf8");
      if (!identity.bytes.equals(expected)) {
        throw refuse(`${label}_NONCANONICAL_JSON`);
      }
    } catch (error) {
      primaryFailure = preserveMarkedRefusal(error, `${label}_CANONICALIZE_FAILED`);
    }
  }
  try {
    deadline(deadlineAt, `${label}_CANONICALIZE_IMMEDIATELY_AFTER`);
  } catch (error) {
    if (primaryFailure === null) primaryFailure = error;
  }
  if (primaryFailure !== null) throw primaryFailure;
  return record;
}

function upperSha256(bytes, deadlineAt, label) {
  let primaryFailure = null;
  let result = null;
  try {
    deadline(deadlineAt, `${label}_HASH_BEFORE`);
  } catch (error) {
    primaryFailure = error;
  }
  if (primaryFailure === null) {
    try {
      result = createHash("sha256").update(bytes).digest("hex").toUpperCase();
    } catch (error) {
      primaryFailure = preserveMarkedRefusal(error, `${label}_HASH_FAILED`);
    }
  }
  try {
    deadline(deadlineAt, `${label}_HASH_AFTER`);
  } catch (error) {
    if (primaryFailure === null) primaryFailure = error;
  }
  if (primaryFailure !== null) throw primaryFailure;
  return result;
}

function requireSha256(value, label) {
  if (typeof value !== "string" || !/^[0-9A-F]{64}$/.test(value)) {
    throw refuse(`${label}_INVALID_SHA256`);
  }
  return value;
}

function requireString(value, label) {
  if (typeof value !== "string") throw refuse(`${label}_NOT_STRING`);
  return value;
}

function requireSafeInteger(value, label) {
  if (!Number.isSafeInteger(value)) throw refuse(`${label}_NOT_SAFE_INTEGER`);
  return value;
}

function requireExactStringArray(value, expected, label) {
  if (
    !Array.isArray(value) ||
    value.length !== expected.length ||
    value.some((member, index) => typeof member !== "string" || member !== expected[index])
  ) {
    throw refuse(`${label}_MISMATCH`);
  }
}

function validateEnvironmentNameArray(value, label) {
  if (!Array.isArray(value)) throw refuse(`${label}_NOT_ARRAY`);
  let previous = null;
  for (const name of value) {
    if (typeof name !== "string" || !/^[A-Z_][A-Z0-9_]{0,127}$/.test(name)) {
      throw refuse(`${label}_UNREPORTABLE_NAME`);
    }
    if (previous !== null && previous >= name) {
      throw refuse(`${label}_NOT_ORDINAL_SORTED_UNIQUE`);
    }
    previous = name;
  }
  return value;
}

function validateEnvironmentDiagnostic(record) {
  const dispositions = new Set([
    "NOT_REACHED",
    "EXACT_17_MEMBER_MATCH",
    "KEYSET_DRIFT",
    "VALUE_DRIFT",
    "LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME",
    "OBSERVED_ENVIRONMENT_OVER_LIMIT",
  ]);
  const disposition = record.environment_validation_disposition;
  if (!dispositions.has(disposition)) {
    throw refuse("ENTRY_OUTCOME_ENVIRONMENT_DISPOSITION_INVALID");
  }
  if (record.expected_name_count !== EXPECTED_ENVIRONMENT_NAMES.length) {
    throw refuse("ENTRY_OUTCOME_EXPECTED_ENVIRONMENT_COUNT_MISMATCH");
  }
  if (record.environment_values_persisted !== false) {
    throw refuse("ENTRY_OUTCOME_ENVIRONMENT_VALUE_DISCLOSURE_REFUSED");
  }
  const missing = validateEnvironmentNameArray(record.missing_names, "ENTRY_OUTCOME_MISSING_NAMES");
  const surplus = validateEnvironmentNameArray(record.surplus_names, "ENTRY_OUTCOME_SURPLUS_NAMES");
  const valueDrift = validateEnvironmentNameArray(
    record.value_drift_names,
    "ENTRY_OUTCOME_VALUE_DRIFT_NAMES",
  );
  if (missing.length + surplus.length + valueDrift.length > 64) {
    throw refuse("ENTRY_OUTCOME_ENVIRONMENT_DIAGNOSTIC_BOUND_EXCEEDED");
  }
  const expected = new Set(EXPECTED_ENVIRONMENT_NAMES);
  if (
    missing.some((name) => !expected.has(name)) ||
    surplus.some((name) => expected.has(name)) ||
    valueDrift.some((name) => !expected.has(name))
  ) {
    throw refuse("ENTRY_OUTCOME_ENVIRONMENT_NAME_POLARITY_MISMATCH");
  }
  const emptyArrays = missing.length === 0 && surplus.length === 0 && valueDrift.length === 0;
  if (disposition !== "EXACT_17_MEMBER_MATCH" && record.entry_status !== "ENTRY_REFUSED") {
    throw refuse("ENTRY_OUTCOME_NONEXACT_ENVIRONMENT_NOT_REFUSED");
  }
  const reservedDisposition = RESERVED_ENVIRONMENT_REFUSAL_DISPOSITIONS.get(
    record.refusal_code,
  );
  if (
    RESERVED_ENVIRONMENT_REFUSAL_DISPOSITIONS.has(record.refusal_code) &&
    (reservedDisposition === null || reservedDisposition !== disposition)
  ) {
    throw refuse("ENTRY_OUTCOME_ENVIRONMENT_REFUSAL_DISPOSITION_MISMATCH");
  }
  if (disposition === "NOT_REACHED") {
    if (
      record.actual_name_count !== -1 ||
      !emptyArrays ||
      !NOT_REACHED_ENVIRONMENT_REFUSAL_CODES.has(record.refusal_code)
    ) {
      throw refuse("ENTRY_OUTCOME_ENVIRONMENT_NOT_REACHED_POLARITY_MISMATCH");
    }
    return;
  }
  if (disposition === "EXACT_17_MEMBER_MATCH") {
    if (record.actual_name_count !== EXPECTED_ENVIRONMENT_NAMES.length || !emptyArrays) {
      throw refuse("ENTRY_OUTCOME_EXACT_ENVIRONMENT_POLARITY_MISMATCH");
    }
    return;
  }
  if (disposition === "KEYSET_DRIFT") {
    const expectedRefusal = surplus.length > 0
      ? "UNKNOWN_ENVIRONMENT_NAME"
      : "MISSING_ENVIRONMENT_NAME";
    if (
      record.actual_name_count < 0 ||
      record.actual_name_count > 64 ||
      missing.length + surplus.length < 1 ||
      valueDrift.length !== 0 ||
      record.actual_name_count !== EXPECTED_ENVIRONMENT_NAMES.length - missing.length + surplus.length ||
      record.refusal_code !== expectedRefusal
    ) {
      throw refuse("ENTRY_OUTCOME_KEYSET_DRIFT_POLARITY_MISMATCH");
    }
    return;
  }
  if (disposition === "VALUE_DRIFT") {
    const environmentValueDriftTuple =
      record.refusal_code === "ENVIRONMENT_VALUE_DRIFT";
    const bindingEmptyTuple =
      record.refusal_code === "ENVIRONMENT_BINDING_EMPTY" &&
      valueDrift.every((name) => BINDING_EMPTY_ENVIRONMENT_NAMES.includes(name));
    const tempTmpMismatchTuple =
      record.refusal_code === "TEMP_TMP_MISMATCH" &&
      valueDrift.length === 2 &&
      valueDrift[0] === "TEMP" &&
      valueDrift[1] === "TMP";
    if (
      record.actual_name_count !== EXPECTED_ENVIRONMENT_NAMES.length ||
      missing.length !== 0 ||
      surplus.length !== 0 ||
      valueDrift.length < 1 ||
      (!environmentValueDriftTuple && !bindingEmptyTuple && !tempTmpMismatchTuple)
    ) {
      throw refuse("ENTRY_OUTCOME_VALUE_DRIFT_POLARITY_MISMATCH");
    }
    return;
  }
  if (disposition === "LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME") {
    const unreportableNameTuple =
      record.refusal_code === "UNREPORTABLE_ENVIRONMENT_NAME" &&
      record.actual_name_count >= 1 &&
      record.actual_name_count <= 64;
    const duplicateNameTuple =
      record.refusal_code === "DUPLICATE_ENVIRONMENT_NAME" &&
      record.actual_name_count >= 2 &&
      record.actual_name_count <= 64;
    if (
      !emptyArrays ||
      (!unreportableNameTuple && !duplicateNameTuple)
    ) {
      throw refuse("ENTRY_OUTCOME_LOGICAL_ENVIRONMENT_POLARITY_MISMATCH");
    }
    return;
  }
  if (
    record.actual_name_count !== -1 ||
    !emptyArrays ||
    !new Set([
      "ENVIRONMENT_NAME_COUNT_BOUND_EXCEEDED",
      "ENVIRONMENT_DIAGNOSTIC_NAME_BOUND_EXCEEDED",
    ]).has(record.refusal_code)
  ) {
    throw refuse("ENTRY_OUTCOME_OVER_LIMIT_ENVIRONMENT_POLARITY_MISMATCH");
  }
}

function parseExactUtcTicks(value, label) {
  requireString(value, label);
  const match = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})\.(\d{7})Z$/.exec(value);
  if (match === null) throw refuse(`${label}_INVALID`);
  const [, yearText, monthText, dayText, hourText, minuteText, secondText, fraction] = match;
  const year = Number(yearText);
  const month = Number(monthText);
  const day = Number(dayText);
  const hour = Number(hourText);
  const minute = Number(minuteText);
  const second = Number(secondText);
  const millisecond = Number(fraction.slice(0, 3));
  const date = new Date(0);
  date.setUTCFullYear(year, month - 1, day);
  date.setUTCHours(hour, minute, second, millisecond);
  const expectedPrefix =
    `${yearText}-${monthText}-${dayText}T${hourText}:${minuteText}:${secondText}.` +
    `${fraction.slice(0, 3)}Z`;
  if (
    year < 1 ||
    year > 9999 ||
    !Number.isFinite(date.getTime()) ||
    date.toISOString() !== expectedPrefix
  ) {
    throw refuse(`${label}_INVALID`);
  }
  return value;
}

function requireActionId(value) {
  if (typeof value !== "string" || !/^[0-9a-f]{32}$/.test(value)) {
    throw refuse("INVALID_ACTION_ID");
  }
  return value;
}

function requireAttempt(value) {
  if (value !== "attempt-000001") throw refuse("INVALID_ATTEMPT");
  return value;
}

function normalizeInRoot(candidate, allowRoot = false) {
  if (
    typeof candidate !== "string" ||
    candidate.length === 0 ||
    candidate.includes("\0") ||
    candidate.startsWith("\\\\") ||
    candidate.startsWith("\\\\?\\") ||
    candidate.startsWith("\\\\.\\") ||
    candidate.includes("*") ||
    candidate.includes("?") ||
    candidate.indexOf(":", 3) >= 0 ||
    !path.win32.isAbsolute(candidate)
  ) {
    throw refuse("DEVICE_UNC_ADS_OR_WILDCARD_PATH_REFUSED");
  }
  const normalized = path.win32.normalize(candidate);
  if (normalized.toUpperCase() !== candidate.toUpperCase()) {
    throw refuse("NONCANONICAL_PATH");
  }
  const relative = path.win32.relative(PROJECT_ROOT, normalized);
  if (relative === "") {
    if (!allowRoot) throw refuse("ROOT_PATH_REFUSED");
    return normalized;
  }
  if (
    relative === ".." ||
    relative.startsWith(`..${path.win32.sep}`) ||
    path.win32.isAbsolute(relative)
  ) {
    throw refuse("PATH_ESCAPE");
  }
  for (const part of relative.split(path.win32.sep)) {
    const stem = part.split(".")[0].toUpperCase();
    if (
      part === "" ||
      part === "." ||
      part === ".." ||
      part.endsWith(" ") ||
      part.endsWith(".") ||
      /^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])$/.test(stem)
    ) {
      throw refuse("AMBIGUOUS_PATH_COMPONENT");
    }
  }
  return normalized;
}

function equalPath(left, right) {
  return path.win32.normalize(left).toUpperCase() === path.win32.normalize(right).toUpperCase();
}

async function assertDirectExisting(
  candidate,
  kind,
  deadlineAt,
  label,
  allowRoot = false,
) {
  const normalized = normalizeInRoot(candidate, allowRoot);
  deadline(deadlineAt, `${label}_ROOT_REALPATH_BEFORE`);
  let rootReal;
  try {
    rootReal = await realpath(PROJECT_ROOT);
  } catch (error) {
    throw preserveMarkedRefusal(error, `${label}_ROOT_REALPATH_FAILED`);
  }
  deadline(deadlineAt, `${label}_ROOT_REALPATH_AFTER`);
  if (!equalPath(rootReal, PROJECT_ROOT)) throw refuse("PROJECT_ROOT_ALIAS");
  const relative = path.win32.relative(PROJECT_ROOT, normalized);
  let current = PROJECT_ROOT;
  for (const part of relative === "" ? [] : relative.split(path.win32.sep)) {
    current = path.win32.join(current, part);
    deadline(deadlineAt, `${label}_LSTAT_BEFORE`);
    let metadata;
    try {
      metadata = await lstat(current);
    } catch (error) {
      throw preserveMarkedRefusal(error, `${label}_LSTAT_FAILED`);
    }
    deadline(deadlineAt, `${label}_LSTAT_AFTER`);
    if (metadata.isSymbolicLink()) throw refuse("REPARSE_PATH_REFUSED");
    deadline(deadlineAt, `${label}_REALPATH_BEFORE`);
    let direct;
    try {
      direct = await realpath(current);
    } catch (error) {
      throw preserveMarkedRefusal(error, `${label}_REALPATH_FAILED`);
    }
    deadline(deadlineAt, `${label}_REALPATH_AFTER`);
    if (!equalPath(direct, current)) throw refuse("PATH_ALIAS_REFUSED");
  }
  deadline(deadlineAt, `${label}_LEAF_LSTAT_BEFORE`);
  let leaf;
  try {
    leaf = await lstat(normalized);
  } catch (error) {
    throw preserveMarkedRefusal(error, `${label}_LEAF_LSTAT_FAILED`);
  }
  deadline(deadlineAt, `${label}_LEAF_LSTAT_AFTER`);
  if (kind === "file" && (!leaf.isFile() || leaf.nlink !== 1)) {
    throw refuse("DIRECT_ONE_LINK_FILE_REQUIRED");
  }
  if (
    kind === "sensitiveFile" &&
    (!leaf.isFile() || leaf.nlink < 1 || leaf.nlink > 2)
  ) {
    throw refuse("DIRECT_ONE_OR_TWO_LINK_SENSITIVE_FILE_REQUIRED");
  }
  if (kind === "directory" && !leaf.isDirectory()) {
    throw refuse("DIRECT_DIRECTORY_REQUIRED");
  }
  return normalized;
}

async function lstatOrNull(candidate, deadlineAt, label) {
  deadline(deadlineAt, `${label}_LSTAT_BEFORE`);
  let result = null;
  let operationFailure = null;
  try {
    result = await lstat(candidate);
  } catch (error) {
    operationFailure = error;
  }
  let deadlineFailure = null;
  try {
    deadline(
      deadlineAt,
      operationFailure === null ? `${label}_LSTAT_AFTER` : `${label}_LSTAT_ERROR_AFTER`,
    );
  } catch (error) {
    deadlineFailure = error;
  }
  if (operationFailure === null) {
    if (deadlineFailure !== null) throw deadlineFailure;
    return result;
  }
  if (ownDataStringCode(operationFailure) === "ENOENT") {
    if (deadlineFailure !== null) throw deadlineFailure;
    return null;
  }
  throw preserveMarkedRefusal(operationFailure, `${label}_LSTAT_FAILED`);
}

async function proveAbsent(candidate, deadlineAt, label) {
  normalizeInRoot(candidate);
  if ((await lstatOrNull(candidate, deadlineAt, label)) !== null) {
    throw refuse(`${label}_COLLISION`);
  }
}

async function ensureDirectDirectory(candidate, allowExisting, deadlineAt, label) {
  const normalized = normalizeInRoot(candidate);
  const existing = await lstatOrNull(normalized, deadlineAt, `${label}_EXISTENCE`);
  if (existing === null) {
    await assertDirectExisting(path.win32.dirname(normalized), "directory", deadlineAt, `${label}_PARENT`);
    deadline(deadlineAt, `${label}_MKDIR_BEFORE`);
    try {
      await mkdir(normalized, { recursive: false });
    } catch (error) {
      throw preserveMarkedRefusal(error, `${label}_MKDIR_FAILED`);
    }
    deadline(deadlineAt, `${label}_MKDIR_AFTER`);
  } else if (!allowExisting) {
    throw refuse(`${label}_DIRECTORY_COLLISION`);
  }
  return assertDirectExisting(normalized, "directory", deadlineAt, label);
}

async function closeHandle(handle, deadlineAt, label, primary) {
  if (handle === null || handle === undefined) return primary;
  let failure = primary;
  try {
    deadline(deadlineAt, `${label}_CLOSE_BEFORE`);
  } catch (error) {
    if (failure === null) failure = error;
  }
  try {
    await handle.close();
  } catch (error) {
    if (failure === null) failure = preserveMarkedRefusal(error, `${label}_CLOSE_FAILED`);
  }
  try {
    deadline(deadlineAt, `${label}_CLOSE_AFTER`);
  } catch (error) {
    if (failure === null) failure = error;
  }
  return failure;
}

async function readBoundedFile(
  candidate,
  maximum,
  deadlineAt,
  label,
  allowEmpty = false,
) {
  const normalized = await assertDirectExisting(candidate, "file", deadlineAt, label);
  let handle = null;
  let primary = null;
  let result = null;
  let rawOperation = `${label}_OPEN`;
  try {
    deadline(deadlineAt, `${label}_OPEN_BEFORE`);
    handle = await open(normalized, "r");
    deadline(deadlineAt, `${label}_OPEN_AFTER`);
    rawOperation = `${label}_STAT`;
    deadline(deadlineAt, `${label}_STAT_BEFORE`);
    const metadata = await handle.stat({ bigint: true });
    deadline(deadlineAt, `${label}_STAT_AFTER`);
    if (
      !metadata.isFile() ||
      metadata.nlink !== 1n ||
      metadata.size > BigInt(maximum) ||
      (!allowEmpty && metadata.size <= 0n)
    ) {
      throw refuse(`${label}_BOUND_REFUSED`);
    }
    const byteCount = Number(metadata.size);
    const bytes = Buffer.alloc(byteCount);
    let offset = 0;
    rawOperation = `${label}_READ`;
    while (offset < bytes.length) {
      deadline(deadlineAt, `${label}_READ_BEFORE`);
      const read = await handle.read(bytes, offset, bytes.length - offset, offset);
      deadline(deadlineAt, `${label}_READ_AFTER`);
      if (read.bytesRead <= 0) throw refuse(`${label}_PREMATURE_EOF`);
      offset += read.bytesRead;
    }
    const extra = Buffer.alloc(1);
    rawOperation = `${label}_EXTRA_READ`;
    deadline(deadlineAt, `${label}_EXTRA_READ_BEFORE`);
    const after = await handle.read(extra, 0, 1, offset);
    deadline(deadlineAt, `${label}_EXTRA_READ_AFTER`);
    if (after.bytesRead !== 0) throw refuse(`${label}_EXCESS_BYTES`);
    result = Object.freeze({
      bytes,
      dev: metadata.dev,
      ino: metadata.ino,
      nlink: metadata.nlink,
      path: normalized,
      sha256: upperSha256(bytes, deadlineAt, label),
      size: bytes.length,
    });
  } catch (error) {
    primary = preserveMarkedRefusal(error, `${rawOperation}_FAILED`);
  } finally {
    primary = await closeHandle(handle, deadlineAt, label, primary);
  }
  if (primary !== null) throw primary;
  return result;
}

function canonicalRecordBytes(record) {
  return Buffer.from(`${canonicalJson(record)}\n`, "utf8");
}

function normalizedFailureCode(error, fallback = "TRANSPORT_INTERNAL_REFUSAL") {
  const candidate = error?.[REFUSAL_MARK] === true && typeof error?.code === "string"
    ? error.code
    : "";
  return /^[A-Z0-9_]{1,96}$/.test(candidate) ? candidate : fallback;
}

async function publishCreateOnceBytes(
  pendingPath,
  finalPath,
  bytes,
  maximum,
  deadlineAt,
  label,
  allowEmpty = false,
) {
  if (
    !Buffer.isBuffer(bytes) ||
    bytes.length > maximum ||
    (!allowEmpty && bytes.length === 0)
  ) {
    throw refuse(`${label}_PUBLICATION_BOUND_REFUSED`);
  }
  const pending = normalizeInRoot(pendingPath);
  const final = normalizeInRoot(finalPath);
  if (equalPath(pending, final)) throw refuse(`${label}_PUBLICATION_PATH_COLLISION`);
  await assertDirectExisting(path.win32.dirname(pending), "directory", deadlineAt, `${label}_PENDING_PARENT`);
  await assertDirectExisting(path.win32.dirname(final), "directory", deadlineAt, `${label}_FINAL_PARENT`);
  await proveAbsent(pending, deadlineAt, `${label}_PENDING`);
  await proveAbsent(final, deadlineAt, `${label}_FINAL`);

  let handle = null;
  let primary = null;
  try {
    deadline(deadlineAt, `${label}_CREATE_BEFORE`);
    handle = await open(pending, "wx+");
    deadline(deadlineAt, `${label}_CREATE_AFTER`);
    let offset = 0;
    while (offset < bytes.length) {
      deadline(deadlineAt, `${label}_WRITE_BEFORE`);
      const written = await handle.write(bytes, offset, bytes.length - offset, offset);
      deadline(deadlineAt, `${label}_WRITE_AFTER`);
      if (written.bytesWritten <= 0 || written.bytesWritten > bytes.length - offset) {
        throw refuse(`${label}_WRITE_STALLED`);
      }
      offset += written.bytesWritten;
    }
    deadline(deadlineAt, `${label}_SYNC_BEFORE`);
    await handle.sync();
    deadline(deadlineAt, `${label}_SYNC_AFTER`);
  } catch (error) {
    primary = error;
  } finally {
    primary = await closeHandle(handle, deadlineAt, `${label}_PENDING_HANDLE`, primary);
  }
  if (primary !== null) throw primary;

  const pendingIdentity = await readBoundedFile(
    pending,
    maximum,
    deadlineAt,
    `${label}_PENDING_READBACK`,
    allowEmpty,
  );
  if (!pendingIdentity.bytes.equals(bytes)) throw refuse(`${label}_PENDING_READBACK_MISMATCH`);

  deadline(deadlineAt, `${label}_LINK_BEFORE`);
  await link(pending, final);
  deadline(deadlineAt, `${label}_LINK_AFTER`);
  deadline(deadlineAt, `${label}_LINKED_PENDING_LSTAT_BEFORE`);
  const linkedPending = await lstat(pending, { bigint: true });
  deadline(deadlineAt, `${label}_LINKED_PENDING_LSTAT_AFTER`);
  deadline(deadlineAt, `${label}_LINKED_FINAL_LSTAT_BEFORE`);
  const linkedFinal = await lstat(final, { bigint: true });
  deadline(deadlineAt, `${label}_LINKED_FINAL_LSTAT_AFTER`);
  if (
    !linkedPending.isFile() ||
    !linkedFinal.isFile() ||
    linkedPending.isSymbolicLink() ||
    linkedFinal.isSymbolicLink() ||
    linkedPending.nlink !== 2n ||
    linkedFinal.nlink !== 2n ||
    linkedPending.size !== BigInt(bytes.length) ||
    linkedFinal.size !== BigInt(bytes.length) ||
    linkedPending.dev !== pendingIdentity.dev ||
    linkedPending.ino !== pendingIdentity.ino ||
    linkedFinal.dev !== pendingIdentity.dev ||
    linkedFinal.ino !== pendingIdentity.ino
  ) {
    throw refuse(`${label}_LINK_PUBLICATION_PROOF_FAILED`);
  }
  deadline(deadlineAt, `${label}_UNLINK_PENDING_BEFORE`);
  await unlink(pending);
  deadline(deadlineAt, `${label}_UNLINK_PENDING_AFTER`);
  await proveAbsent(pending, deadlineAt, `${label}_PENDING_POSTPUBLICATION`);
  const finalIdentity = await readBoundedFile(
    final,
    maximum,
    deadlineAt,
    `${label}_FINAL_READBACK`,
    allowEmpty,
  );
  if (
    !finalIdentity.bytes.equals(bytes) ||
    finalIdentity.dev !== pendingIdentity.dev ||
    finalIdentity.ino !== pendingIdentity.ino
  ) {
    throw refuse(`${label}_FINAL_READBACK_MISMATCH`);
  }
  return finalIdentity;
}

function governedSyncOperation(deadlineAt, label, operation) {
  let operationFailure = null;
  let result;
  deadline(deadlineAt, `${label}_BEFORE`);
  try {
    result = operation();
  } catch (error) {
    operationFailure = error;
  }
  let deadlineFailure = null;
  try {
    deadline(
      deadlineAt,
      operationFailure === null ? `${label}_AFTER` : `${label}_ERROR_AFTER`,
    );
  } catch (error) {
    deadlineFailure = error;
  }
  if (operationFailure !== null) {
    throw preserveMarkedRefusal(operationFailure, `${label}_FAILED`);
  }
  if (deadlineFailure !== null) throw deadlineFailure;
  return result;
}

function lstatOrNullSync(candidate, deadlineAt, label) {
  let result = null;
  let operationFailure = null;
  try {
    deadline(deadlineAt, `${label}_LSTAT_BEFORE`);
  } catch (error) {
    operationFailure = error;
  }
  if (operationFailure === null) {
    try {
      result = lstatSync(candidate);
    } catch (error) {
      operationFailure = error;
    }
  }
  let deadlineFailure = null;
  try {
    deadline(
      deadlineAt,
      operationFailure === null
        ? `${label}_LSTAT_AFTER`
        : `${label}_LSTAT_ERROR_AFTER`,
    );
  } catch (error) {
    deadlineFailure = error;
  }
  if (operationFailure === null) {
    if (deadlineFailure !== null) throw deadlineFailure;
    return result;
  }
  if (ownDataStringCode(operationFailure) === "ENOENT") {
    if (deadlineFailure !== null) throw deadlineFailure;
    return null;
  }
  throw preserveMarkedRefusal(operationFailure, `${label}_LSTAT_FAILED`);
}

function assertDirectExistingSync(candidate, kind, deadlineAt, label, allowRoot = false) {
  const normalized = normalizeInRoot(candidate, allowRoot);
  const rootReal = governedSyncOperation(
    deadlineAt,
    `${label}_ROOT_REALPATH`,
    () => realpathSync(PROJECT_ROOT),
  );
  if (!equalPath(rootReal, PROJECT_ROOT)) throw refuse("PROJECT_ROOT_ALIAS");
  const relative = path.win32.relative(PROJECT_ROOT, normalized);
  let current = PROJECT_ROOT;
  for (const part of relative === "" ? [] : relative.split(path.win32.sep)) {
    current = path.win32.join(current, part);
    const metadata = governedSyncOperation(
      deadlineAt,
      `${label}_LSTAT`,
      () => lstatSync(current),
    );
    if (metadata.isSymbolicLink()) throw refuse("REPARSE_PATH_REFUSED");
    const direct = governedSyncOperation(
      deadlineAt,
      `${label}_REALPATH`,
      () => realpathSync(current),
    );
    if (!equalPath(direct, current)) throw refuse("PATH_ALIAS_REFUSED");
  }
  const leaf = governedSyncOperation(
    deadlineAt,
    `${label}_LEAF_LSTAT`,
    () => lstatSync(normalized),
  );
  if (kind === "file" && (!leaf.isFile() || leaf.nlink !== 1)) {
    throw refuse("DIRECT_ONE_LINK_FILE_REQUIRED");
  }
  if (
    kind === "sensitiveFile" &&
    (!leaf.isFile() || leaf.nlink < 1 || leaf.nlink > 2)
  ) {
    throw refuse("DIRECT_ONE_OR_TWO_LINK_SENSITIVE_FILE_REQUIRED");
  }
  if (kind === "directory" && !leaf.isDirectory()) {
    throw refuse("DIRECT_DIRECTORY_REQUIRED");
  }
  return normalized;
}

function proveAbsentSync(candidate, deadlineAt, label) {
  const normalized = normalizeInRoot(candidate);
  assertDirectExistingSync(
    path.win32.dirname(normalized),
    "directory",
    deadlineAt,
    `${label}_PARENT`,
  );
  if (lstatOrNullSync(normalized, deadlineAt, label) !== null) {
    throw refuse(`${label}_COLLISION`);
  }
}

function closeDescriptorSync(descriptor, deadlineAt, label, primary) {
  if (descriptor === null) return primary;
  let failure = primary;
  try {
    deadline(deadlineAt, `${label}_CLOSE_BEFORE`);
  } catch (error) {
    if (failure === null) failure = error;
  }
  try {
    closeSync(descriptor);
  } catch (error) {
    if (failure === null) {
      failure = preserveMarkedRefusal(error, `${label}_CLOSE_FAILED`);
    }
  }
  try {
    deadline(deadlineAt, `${label}_CLOSE_AFTER`);
  } catch (error) {
    if (failure === null) failure = error;
  }
  return failure;
}

function readSensitiveDiagnosticIdentitySync(
  candidate,
  maximum,
  deadlineAt,
  label,
  expectedBytes = null,
  allowEmpty = true,
) {
  const normalized = assertDirectExistingSync(candidate, "sensitiveFile", deadlineAt, label);
  let descriptor = null;
  let primary = null;
  let bytes = null;
  let extra = null;
  let result = null;
  try {
    descriptor = governedSyncOperation(
      deadlineAt,
      `${label}_OPEN`,
      () => openSync(normalized, "r"),
    );
    const metadata = governedSyncOperation(
      deadlineAt,
      `${label}_FSTAT`,
      () => fstatSync(descriptor, { bigint: true }),
    );
    if (
      !metadata.isFile() ||
      metadata.nlink < 1n ||
      metadata.nlink > 2n ||
      metadata.size > BigInt(maximum) ||
      (!allowEmpty && metadata.size <= 0n)
    ) {
      throw refuse(`${label}_BOUND_REFUSED`);
    }
    const byteCount = Number(metadata.size);
    bytes = Buffer.alloc(byteCount);
    let offset = 0;
    while (offset < bytes.length) {
      const bytesRead = governedSyncOperation(
        deadlineAt,
        `${label}_READ`,
        () => readSync(descriptor, bytes, offset, bytes.length - offset, offset),
      );
      if (bytesRead <= 0) throw refuse(`${label}_PREMATURE_EOF`);
      offset += bytesRead;
    }
    extra = Buffer.alloc(1);
    const extraRead = governedSyncOperation(
      deadlineAt,
      `${label}_EXTRA_READ`,
      () => readSync(descriptor, extra, 0, 1, offset),
    );
    if (extraRead !== 0) throw refuse(`${label}_EXCESS_BYTES`);
    const sha256 = upperSha256(bytes, deadlineAt, label);
    if (Buffer.isBuffer(expectedBytes) && !bytes.equals(expectedBytes)) {
      throw refuse(`${label}_CONTENT_MISMATCH`);
    }
    result = Object.freeze({
      dev: metadata.dev,
      ino: metadata.ino,
      nlink: metadata.nlink,
      path: normalized,
      sha256,
      size: byteCount,
    });
  } catch (error) {
    primary = preserveMarkedRefusal(error, `${label}_READBACK_FAILED`);
  } finally {
    primary = closeDescriptorSync(descriptor, deadlineAt, label, primary);
    let cleanupConfirmed = true;
    if (Buffer.isBuffer(bytes) && !overwriteMutableBufferAndVerify(bytes)) {
      cleanupConfirmed = false;
    }
    if (Buffer.isBuffer(extra) && !overwriteMutableBufferAndVerify(extra)) {
      cleanupConfirmed = false;
    }
    bytes = null;
    extra = null;
    if (!cleanupConfirmed && primary === null) {
      primary = refuse(`${label}_BUFFER_OVERWRITE_UNCONFIRMED`);
    }
  }
  if (primary !== null) throw primary;
  if (result === null) throw refuse(`${label}_IDENTITY_UNAVAILABLE`);
  return result;
}

function publishSensitiveDiagnosticSync(
  pendingPath,
  finalPath,
  bytes,
  maximum,
  deadlineAt,
) {
  if (!Buffer.isBuffer(bytes) || bytes.length < 1 || bytes.length > maximum) {
    throw refuse("DIAGNOSTIC_STDERR_PUBLICATION_BOUND_REFUSED");
  }
  const pending = normalizeInRoot(pendingPath);
  const final = normalizeInRoot(finalPath);
  if (equalPath(pending, final)) {
    throw refuse("DIAGNOSTIC_STDERR_PUBLICATION_PATH_COLLISION");
  }
  assertDirectExistingSync(
    path.win32.dirname(pending),
    "directory",
    deadlineAt,
    "DIAGNOSTIC_STDERR_PENDING_PARENT",
  );
  assertDirectExistingSync(
    path.win32.dirname(final),
    "directory",
    deadlineAt,
    "DIAGNOSTIC_STDERR_FINAL_PARENT",
  );
  proveAbsentSync(pending, deadlineAt, "DIAGNOSTIC_STDERR_PENDING_PREPUBLICATION");
  proveAbsentSync(final, deadlineAt, "DIAGNOSTIC_STDERR_FINAL_PREPUBLICATION");

  let descriptor = null;
  let primary = null;
  try {
    descriptor = governedSyncOperation(
      deadlineAt,
      "DIAGNOSTIC_STDERR_CREATE",
      () => openSync(pending, "wx+"),
    );
    let offset = 0;
    while (offset < bytes.length) {
      const bytesWritten = governedSyncOperation(
        deadlineAt,
        "DIAGNOSTIC_STDERR_WRITE",
        () => writeSync(descriptor, bytes, offset, bytes.length - offset, offset),
      );
      if (bytesWritten <= 0 || bytesWritten > bytes.length - offset) {
        throw refuse("DIAGNOSTIC_STDERR_WRITE_STALLED");
      }
      offset += bytesWritten;
    }
    governedSyncOperation(
      deadlineAt,
      "DIAGNOSTIC_STDERR_FSYNC",
      () => fsyncSync(descriptor),
    );
  } catch (error) {
    primary = preserveMarkedRefusal(error, "DIAGNOSTIC_STDERR_PUBLICATION_FAILED");
  } finally {
    primary = closeDescriptorSync(
      descriptor,
      deadlineAt,
      "DIAGNOSTIC_STDERR_PENDING_HANDLE",
      primary,
    );
  }
  if (primary !== null) throw primary;

  const pendingIdentity = readSensitiveDiagnosticIdentitySync(
    pending,
    maximum,
    deadlineAt,
    "DIAGNOSTIC_STDERR_PENDING_READBACK",
    bytes,
    false,
  );
  governedSyncOperation(
    deadlineAt,
    "DIAGNOSTIC_STDERR_LINK",
    () => linkSync(pending, final),
  );
  const linkedPending = governedSyncOperation(
    deadlineAt,
    "DIAGNOSTIC_STDERR_LINKED_PENDING_LSTAT",
    () => lstatSync(pending, { bigint: true }),
  );
  const linkedFinal = governedSyncOperation(
    deadlineAt,
    "DIAGNOSTIC_STDERR_LINKED_FINAL_LSTAT",
    () => lstatSync(final, { bigint: true }),
  );
  if (
    !linkedPending.isFile() ||
    !linkedFinal.isFile() ||
    linkedPending.isSymbolicLink() ||
    linkedFinal.isSymbolicLink() ||
    linkedPending.nlink !== 2n ||
    linkedFinal.nlink !== 2n ||
    linkedPending.size !== BigInt(bytes.length) ||
    linkedFinal.size !== BigInt(bytes.length) ||
    linkedPending.dev !== pendingIdentity.dev ||
    linkedPending.ino !== pendingIdentity.ino ||
    linkedFinal.dev !== pendingIdentity.dev ||
    linkedFinal.ino !== pendingIdentity.ino
  ) {
    throw refuse("DIAGNOSTIC_STDERR_LINK_PUBLICATION_PROOF_FAILED");
  }
  governedSyncOperation(
    deadlineAt,
    "DIAGNOSTIC_STDERR_UNLINK_PENDING",
    () => unlinkSync(pending),
  );
  proveAbsentSync(pending, deadlineAt, "DIAGNOSTIC_STDERR_PENDING_POSTPUBLICATION");
  const finalIdentity = readSensitiveDiagnosticIdentitySync(
    final,
    maximum,
    deadlineAt,
    "DIAGNOSTIC_STDERR_FINAL_READBACK",
    bytes,
    false,
  );
  if (
    finalIdentity.dev !== pendingIdentity.dev ||
    finalIdentity.ino !== pendingIdentity.ino ||
    finalIdentity.nlink !== 1n ||
    finalIdentity.size !== pendingIdentity.size ||
    finalIdentity.sha256 !== pendingIdentity.sha256
  ) {
    throw refuse("DIAGNOSTIC_STDERR_FINAL_READBACK_MISMATCH");
  }
  return finalIdentity;
}

function inspectSensitiveDiagnosticPathSync(candidate, maximum, deadlineAt, label) {
  const normalized = normalizeInRoot(candidate);
  let presenceFailure = null;
  let metadata = null;
  try {
    assertDirectExistingSync(
      path.win32.dirname(normalized),
      "directory",
      deadlineAt,
      `${label}_PARENT`,
    );
    metadata = lstatOrNullSync(normalized, deadlineAt, label);
  } catch (error) {
    presenceFailure = error;
  }
  if (presenceFailure !== null) {
    return Object.freeze({
      exists: false,
      identity: null,
      identityFailure: null,
      presenceFailure,
      presenceProved: false,
    });
  }
  if (metadata === null) {
    return Object.freeze({
      exists: false,
      identity: null,
      identityFailure: null,
      presenceFailure: null,
      presenceProved: true,
    });
  }
  let identity = null;
  let identityFailure = null;
  try {
    identity = readSensitiveDiagnosticIdentitySync(
      normalized,
      maximum,
      deadlineAt,
      `${label}_IDENTITY`,
    );
  } catch (error) {
    identityFailure = error;
  }
  return Object.freeze({
    exists: true,
    identity,
    identityFailure,
    presenceFailure: null,
    presenceProved: true,
  });
}

function diagnosticInventoryRecord(storageState, pathValue, size, sha256) {
  const exactIdentity = new Set([
    "FINAL_EXACT_DIAGNOSTIC",
    "FINAL_EXACT_FAILURE_MATERIAL",
    "PENDING_EXACT_FAILURE_MATERIAL",
  ]).has(storageState);
  const absenceProved = storageState === "ABSENCE_PROVED_NO_RAW_LEAF";
  return Object.freeze({
    identityPersisted: exactIdentity,
    path: pathValue,
    persisted: !absenceProved,
    sha256,
    size,
    storageState,
  });
}

function inventorySensitiveDiagnosticSync({
  deadlineAt,
  expectedSha256,
  expectedSize,
  finalPath,
  maximum,
  pendingPath,
  publicationSucceeded,
}) {
  const final = inspectSensitiveDiagnosticPathSync(
    finalPath,
    maximum,
    deadlineAt,
    "DIAGNOSTIC_STDERR_INVENTORY_FINAL",
  );
  const pending = inspectSensitiveDiagnosticPathSync(
    pendingPath,
    maximum,
    deadlineAt,
    "DIAGNOSTIC_STDERR_INVENTORY_PENDING",
  );
  const inventoryFailure =
    final.presenceFailure ?? pending.presenceFailure ??
    final.identityFailure ?? pending.identityFailure;
  if (!final.presenceProved || !pending.presenceProved) {
    return Object.freeze({
      inventory: diagnosticInventoryRecord(
        "LOCATION_OR_ABSENCE_UNPROVED_FAILURE_MATERIAL",
        "UNPROVED",
        0,
        "UNPROVED",
      ),
      inventoryFailure,
    });
  }
  if (final.exists && pending.exists) {
    return Object.freeze({
      inventory: diagnosticInventoryRecord(
        "LOCATION_OR_ABSENCE_UNPROVED_FAILURE_MATERIAL",
        "UNPROVED",
        0,
        "UNPROVED",
      ),
      inventoryFailure: inventoryFailure ?? refuse(
        "DIAGNOSTIC_STDERR_MULTIPLE_DURABLE_PATHS_UNREPRESENTABLE",
      ),
    });
  }
  if (final.exists && final.identity === null) {
    return Object.freeze({
      inventory: diagnosticInventoryRecord(
        "FINAL_IDENTITY_UNPROVED_FAILURE_MATERIAL",
        normalizeInRoot(finalPath),
        0,
        "UNPROVED",
      ),
      inventoryFailure,
    });
  }
  if (pending.exists && pending.identity === null) {
    return Object.freeze({
      inventory: diagnosticInventoryRecord(
        "PENDING_IDENTITY_UNPROVED_FAILURE_MATERIAL",
        normalizeInRoot(pendingPath),
        0,
        "UNPROVED",
      ),
      inventoryFailure,
    });
  }
  if (final.exists) {
    if (final.identity.nlink !== 1n) {
      return Object.freeze({
        inventory: diagnosticInventoryRecord(
          "LOCATION_OR_ABSENCE_UNPROVED_FAILURE_MATERIAL",
          "UNPROVED",
          0,
          "UNPROVED",
        ),
        inventoryFailure: inventoryFailure ?? refuse(
          "DIAGNOSTIC_STDERR_FINAL_SECOND_LINK_LOCATION_UNPROVED",
        ),
      });
    }
    const exactDiagnostic = Boolean(
      publicationSucceeded &&
      !pending.exists &&
      Number.isSafeInteger(expectedSize) &&
      typeof expectedSha256 === "string" &&
      final.identity.size === expectedSize &&
      final.identity.sha256 === expectedSha256 &&
      final.identity.nlink === 1n
    );
    return Object.freeze({
      inventory: diagnosticInventoryRecord(
        exactDiagnostic ? "FINAL_EXACT_DIAGNOSTIC" : "FINAL_EXACT_FAILURE_MATERIAL",
        final.identity.path,
        final.identity.size,
        final.identity.sha256,
      ),
      inventoryFailure,
    });
  }
  if (pending.exists) {
    if (pending.identity.nlink !== 1n) {
      return Object.freeze({
        inventory: diagnosticInventoryRecord(
          "LOCATION_OR_ABSENCE_UNPROVED_FAILURE_MATERIAL",
          "UNPROVED",
          0,
          "UNPROVED",
        ),
        inventoryFailure: inventoryFailure ?? refuse(
          "DIAGNOSTIC_STDERR_PENDING_SECOND_LINK_LOCATION_UNPROVED",
        ),
      });
    }
    return Object.freeze({
      inventory: diagnosticInventoryRecord(
        "PENDING_EXACT_FAILURE_MATERIAL",
        pending.identity.path,
        pending.identity.size,
        pending.identity.sha256,
      ),
      inventoryFailure,
    });
  }
  return Object.freeze({
    inventory: diagnosticInventoryRecord(
      "ABSENCE_PROVED_NO_RAW_LEAF",
      "",
      0,
      "NOT_APPLICABLE",
    ),
    inventoryFailure,
  });
}

function attemptRule173DiagnosticSync({
  deadlineAt,
  plan,
  rawStderr,
}) {
  let primary = null;
  let publicationIdentity = null;
  let expectedSha256 = null;
  let expectedSize = null;
  try {
    for (const [candidate, label] of [
      [plan.intent_path, "RULE173_INTENT_FINAL_ABSENT"],
      [plan.intent_pending_path, "RULE173_INTENT_PENDING_ABSENT"],
      [plan.evidence_path, "RULE173_EVIDENCE_FINAL_ABSENT"],
      [plan.evidence_pending_path, "RULE173_EVIDENCE_PENDING_ABSENT"],
      [plan.outcome_path, "RULE173_OUTCOME_FINAL_ABSENT"],
      [plan.outcome_pending_path, "RULE173_OUTCOME_PENDING_ABSENT"],
    ]) {
      proveAbsentSync(candidate, deadlineAt, label);
    }
    proveAbsentSync(
      plan.diagnostic_stderr_path,
      deadlineAt,
      "RULE173_DIAGNOSTIC_FINAL_IMMEDIATE_PREPUBLICATION",
    );
    proveAbsentSync(
      plan.diagnostic_stderr_pending_path,
      deadlineAt,
      "RULE173_DIAGNOSTIC_PENDING_IMMEDIATE_PREPUBLICATION",
    );
    expectedSize = rawStderr.length;
    expectedSha256 = upperSha256(rawStderr, deadlineAt, "RULE173_DIAGNOSTIC_SOURCE");
    publicationIdentity = publishSensitiveDiagnosticSync(
      plan.diagnostic_stderr_pending_path,
      plan.diagnostic_stderr_path,
      rawStderr,
      plan.diagnostic_stderr_byte_limit,
      deadlineAt,
    );
  } catch (error) {
    primary = preserveMarkedRefusal(
      error,
      "DIAGNOSTIC_STDERR_PUBLICATION_OR_READBACK_FAILED",
    );
  }
  const inventoryResult = inventorySensitiveDiagnosticSync({
    deadlineAt,
    expectedSha256,
    expectedSize,
    finalPath: plan.diagnostic_stderr_path,
    maximum: plan.diagnostic_stderr_byte_limit,
    pendingPath: plan.diagnostic_stderr_pending_path,
    publicationSucceeded: publicationIdentity !== null,
  });
  if (primary === null && inventoryResult.inventoryFailure !== null) {
    primary = preserveMarkedRefusal(
      inventoryResult.inventoryFailure,
      "DIAGNOSTIC_STDERR_PUBLICATION_OR_READBACK_FAILED",
    );
  }
  if (
    primary === null &&
    inventoryResult.inventory.storageState !== "FINAL_EXACT_DIAGNOSTIC"
  ) {
    primary = refuse("DIAGNOSTIC_STDERR_PUBLICATION_OR_READBACK_FAILED");
  }
  return Object.freeze({
    failure: primary,
    inventory: inventoryResult.inventory,
  });
}

function exactPath(record, key, expected) {
  if (typeof record[key] !== "string" || record[key] !== expected) {
    throw refuse(`PLAN_${key.toUpperCase()}_MISMATCH`);
  }
  return normalizeInRoot(record[key]);
}

function validateCanonicalUri(value) {
  if (typeof value !== "string" || value.length < 1 || value.length > 4_096 || /[^\x00-\x7f]/.test(value)) {
    throw refuse("URI_BOUND_OR_ASCII_REFUSED");
  }
  if (!value.startsWith("https://") || value.includes("\\")) throw refuse("URI_SCHEME_REFUSED");
  let parsed;
  try {
    parsed = new URL(value);
  } catch {
    throw refuse("URI_MALFORMED");
  }
  if (
    parsed.protocol !== "https:" ||
    parsed.username !== "" ||
    parsed.password !== "" ||
    parsed.port !== "" ||
    parsed.search !== "" ||
    parsed.hash !== "" ||
    parsed.hostname !== parsed.hostname.toLowerCase() ||
    !/^(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)(?:\.(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?))+$/.test(parsed.hostname) ||
    /^(?:\d{1,3}\.){3}\d{1,3}$/.test(parsed.hostname) ||
    parsed.href !== value ||
    /\/\/(?:|.*)|(?:^|\/)\.{1,2}(?:\/|$)/.test(parsed.pathname)
  ) {
    throw refuse("URI_NOT_CANONICAL");
  }
  return parsed;
}

function validatePlan(record, options, identities) {
  const config = MODES.get(options.mode);
  const keys = [
    "action_id", "action_root", "allowed_content_encoding", "application_retry_count", "attempt",
    "body_byte_limit", "canonical_uri", "canonical_uri_allowlist", "capture_root",
    "canonical_origin",
    "connector_arguments", "connector_operation", "entry_byte_count", "entry_path", "entry_sha256", "evidence_path",
    "evidence_pending_path", "entry_publication_deadline_seconds", "entry_work_deadline_seconds",
    "expected_media_type", "fixture_byte_count", "fixture_path",
    "fixture_sha256", "freshness_not_after_utc", "freshness_not_before_utc",
    "host_cancellation_deadline_seconds", "host_termination_deadline_seconds",
    "http_deadline_seconds", "intent_path", "intent_pending_path", "intent_schema", "method", "mode",
    "outcome_path", "outcome_pending_path", "outcome_schema",
    "outer_deadline_seconds", "plan_path", "product_label", "provider_label",
    "preflight_deadline_seconds", "publication_reserve_seconds", "read_buffer_bytes", "request_headers",
    "redirect_policy", "request_schema", "response_header_byte_limit", "response_schema",
    "returned_text_schema", "schema",
    "stderr_capture_path", "stderr_capture_pending_path", "stdout_capture_path",
    "stdout_capture_pending_path",
    "temp_root", "terminal_path", "terminal_pending_path", "termination_reserve_seconds",
    "terminal_schema", "terminal_states",
    "transport_byte_count", "transport_path", "transport_sha256", "uri_ascii_byte_limit",
    "work_root", "exclusions",
  ];
  if (config.diagnosticEnabled) {
    keys.push(
      "diagnostic_stderr_byte_limit",
      "diagnostic_stderr_path",
      "diagnostic_stderr_pending_path",
    );
  }
  requireExactKeys(record, keys, "PLAN");
  const planStringKeys = [
    "action_id", "action_root", "allowed_content_encoding", "attempt", "canonical_origin",
    "canonical_uri", "capture_root", "connector_operation", "entry_path", "entry_sha256",
    "evidence_path", "evidence_pending_path", "expected_media_type", "fixture_path",
    "fixture_sha256", "freshness_not_after_utc", "freshness_not_before_utc", "intent_path",
    "intent_pending_path", "intent_schema", "method", "mode", "outcome_path",
    "outcome_pending_path", "outcome_schema", "plan_path", "product_label", "provider_label",
    "redirect_policy", "request_schema", "response_schema", "returned_text_schema", "schema",
    "stderr_capture_path", "stderr_capture_pending_path", "stdout_capture_path",
    "stdout_capture_pending_path", "temp_root", "terminal_path", "terminal_pending_path",
    "terminal_schema", "transport_path", "transport_sha256", "work_root",
  ];
  if (config.diagnosticEnabled) {
    planStringKeys.push("diagnostic_stderr_path", "diagnostic_stderr_pending_path");
  }
  for (const key of planStringKeys) {
    requireString(record[key], `PLAN_${key.toUpperCase()}`);
  }
  if (
    typeof record.schema !== "string" ||
    typeof record.action_id !== "string" ||
    typeof record.attempt !== "string" ||
    typeof record.mode !== "string" ||
    typeof record.method !== "string" ||
    record.schema !== config.planSchema ||
    record.action_id !== options.actionId ||
    record.attempt !== options.attempt ||
    record.mode !== options.mode ||
    record.method !== "GET"
  ) {
    throw refuse("PLAN_ACTION_BINDING_MISMATCH");
  }
  const planPath = path.win32.join(
    PLANS_ROOT,
    config.slug,
    options.actionId,
    options.attempt,
    "action-plan.json",
  );
  const actionRoot = path.win32.join(
    ACTIONS_ROOT,
    config.slug,
    options.actionId,
    options.attempt,
  );
  const workRoot = path.win32.join(actionRoot, "work");
  const tempRoot = path.win32.join(actionRoot, "temp");
  const captureRoot = path.win32.join(actionRoot, "capture");
  const evidenceRoot = path.win32.join(actionRoot, "evidence");
  const expected = {
    action_root: actionRoot,
    capture_root: captureRoot,
    entry_path: ENTRYPOINT,
    evidence_path: path.win32.join(evidenceRoot, "returned-text.bin"),
    evidence_pending_path: path.win32.join(evidenceRoot, "returned-text.bin.pending"),
    intent_path: path.win32.join(evidenceRoot, "source-intent.json"),
    intent_pending_path: path.win32.join(evidenceRoot, "source-intent.json.pending"),
    outcome_path: path.win32.join(evidenceRoot, "entry-outcome.json"),
    outcome_pending_path: path.win32.join(evidenceRoot, "entry-outcome.json.pending"),
    plan_path: planPath,
    stderr_capture_path: path.win32.join(captureRoot, "stderr.bin"),
    stderr_capture_pending_path: path.win32.join(captureRoot, "stderr.bin.pending"),
    stdout_capture_path: path.win32.join(captureRoot, "stdout.bin"),
    stdout_capture_pending_path: path.win32.join(captureRoot, "stdout.bin.pending"),
    temp_root: tempRoot,
    terminal_path: path.win32.join(evidenceRoot, "terminal.json"),
    terminal_pending_path: path.win32.join(evidenceRoot, "terminal.json.pending"),
    transport_path: EXPECTED_TRANSPORT_SOURCE,
    work_root: workRoot,
  };
  if (config.diagnosticEnabled) {
    expected.diagnostic_stderr_path = path.win32.join(
      evidenceRoot,
      "raw-child-stderr.bin",
    );
    expected.diagnostic_stderr_pending_path = path.win32.join(
      evidenceRoot,
      "raw-child-stderr.bin.pending",
    );
  }
  for (const [key, value] of Object.entries(expected)) exactPath(record, key, value);
  const collisionSet = new Set();
  const collisionPathKeys = [
    "plan_path", "action_root", "work_root", "temp_root", "capture_root",
    "stdout_capture_path", "stdout_capture_pending_path", "stderr_capture_path",
    "stderr_capture_pending_path", "evidence_path", "evidence_pending_path",
    "intent_path", "intent_pending_path", "outcome_path", "outcome_pending_path",
    "terminal_path", "terminal_pending_path",
    "entry_path", "transport_path",
  ];
  if (config.diagnosticEnabled) {
    collisionPathKeys.push("diagnostic_stderr_path", "diagnostic_stderr_pending_path");
  }
  for (const keyName of collisionPathKeys) {
    const value = record[keyName];
    const key = value.toUpperCase();
    if (collisionSet.has(key)) throw refuse("PLAN_PATH_COLLISION");
    collisionSet.add(key);
  }
  if (
    typeof record.entry_sha256 !== "string" ||
    typeof record.transport_sha256 !== "string" ||
    !Number.isSafeInteger(record.entry_byte_count) ||
    !Number.isSafeInteger(record.transport_byte_count) ||
    record.entry_sha256 !== identities.entry.sha256 ||
    record.entry_byte_count !== identities.entry.size ||
    record.transport_sha256 !== identities.transport.sha256 ||
    record.transport_byte_count !== identities.transport.size
  ) {
    throw refuse("PLAN_IMPLEMENTATION_IDENTITY_MISMATCH");
  }
  for (const [name, value] of Object.entries({
    application_retry_count: record.application_retry_count,
    body_byte_limit: record.body_byte_limit,
    entry_publication_deadline_seconds: record.entry_publication_deadline_seconds,
    entry_work_deadline_seconds: record.entry_work_deadline_seconds,
    fixture_byte_count: record.fixture_byte_count,
    host_cancellation_deadline_seconds: record.host_cancellation_deadline_seconds,
    host_termination_deadline_seconds: record.host_termination_deadline_seconds,
    http_deadline_seconds: record.http_deadline_seconds,
    outer_deadline_seconds: record.outer_deadline_seconds,
    preflight_deadline_seconds: record.preflight_deadline_seconds,
    publication_reserve_seconds: record.publication_reserve_seconds,
    read_buffer_bytes: record.read_buffer_bytes,
    response_header_byte_limit: record.response_header_byte_limit,
    termination_reserve_seconds: record.termination_reserve_seconds,
    uri_ascii_byte_limit: record.uri_ascii_byte_limit,
    ...(config.diagnosticEnabled
      ? { diagnostic_stderr_byte_limit: record.diagnostic_stderr_byte_limit }
      : {}),
  })) {
    requireSafeInteger(value, `PLAN_${name.toUpperCase()}`);
  }
  if (
    record.body_byte_limit < 1 ||
    record.body_byte_limit > 1_048_576 ||
    record.uri_ascii_byte_limit !== 4_096 ||
    record.response_header_byte_limit !== 65_536 ||
    record.read_buffer_bytes < 1 ||
    record.read_buffer_bytes > 65_536 ||
    record.http_deadline_seconds < 1 ||
    record.http_deadline_seconds > 120 ||
    record.preflight_deadline_seconds !== 30 ||
    record.entry_work_deadline_seconds !== 180 ||
    record.entry_publication_deadline_seconds !== 210 ||
    record.host_cancellation_deadline_seconds !== 240 ||
    record.host_termination_deadline_seconds !== 270 ||
    record.publication_reserve_seconds !== 30 ||
    record.termination_reserve_seconds !== 30 ||
    record.outer_deadline_seconds !== 300 ||
    record.entry_publication_deadline_seconds - record.entry_work_deadline_seconds !==
      record.publication_reserve_seconds ||
    record.preflight_deadline_seconds + record.entry_publication_deadline_seconds !==
      record.host_cancellation_deadline_seconds ||
    record.host_termination_deadline_seconds - record.host_cancellation_deadline_seconds !==
      record.termination_reserve_seconds ||
    record.outer_deadline_seconds - record.host_termination_deadline_seconds !== 30 ||
    record.allowed_content_encoding !== "ABSENT_OR_IDENTITY"
  ) {
    throw refuse("PLAN_LIMIT_MISMATCH");
  }
  if (
    config.diagnosticEnabled &&
    record.diagnostic_stderr_byte_limit !== MAX_PREOUTCOME_DIAGNOSTIC_STDERR_BYTES
  ) {
    throw refuse("PLAN_DIAGNOSTIC_STDERR_LIMIT_MISMATCH");
  }
  if (
    record.application_retry_count !== 0 ||
    record.connector_operation !== CONNECTOR_OPERATION ||
    record.intent_schema !== INTENT_SCHEMA ||
    record.outcome_schema !== ENTRY_OUTCOME_SCHEMA ||
    record.redirect_policy !== REDIRECT_POLICY ||
    record.request_schema !== REQUEST_SCHEMA ||
    record.response_schema !== RESPONSE_SCHEMA ||
    record.returned_text_schema !== RETURNED_TEXT_SCHEMA ||
    record.terminal_schema !== config.terminalSchema
  ) {
    throw refuse("PLAN_CONNECTOR_SCHEMA_OR_RETRY_MISMATCH");
  }
  requireExactKeys(
    record.connector_arguments,
    ["completion_option", "http_version", "request_body", "uri_source"],
    "CONNECTOR_ARGUMENTS",
  );
  if (
    record.connector_arguments.completion_option !== "RESPONSE_HEADERS_READ" ||
    record.connector_arguments.http_version !== "1.1" ||
    record.connector_arguments.request_body !== "NONE" ||
    record.connector_arguments.uri_source !== "EXACT_CANONICAL_URI"
  ) {
    throw refuse("CONNECTOR_ARGUMENTS_MISMATCH");
  }
  requireExactStringArray(record.exclusions, EXCLUSIONS, "PLAN_EXCLUSIONS");
  requireExactStringArray(record.terminal_states, TERMINAL_STATES, "PLAN_TERMINAL_STATES");
  requireExactKeys(
    record.request_headers,
    ["Accept", "Accept-Charset", "Accept-Encoding", "Cache-Control", "Connection", "User-Agent"],
    "REQUEST_HEADERS",
  );
  const expectedHeaders = {
    Accept: "text/html, text/plain, application/json",
    "Accept-Charset": "utf-8",
    "Accept-Encoding": "identity",
    "Cache-Control": "no-store, no-cache",
    Connection: "close",
    "User-Agent": "MRIE-Rule99-StageA/1.0",
  };
  for (const [name, value] of Object.entries(expectedHeaders)) {
    if (typeof record.request_headers[name] !== "string" || record.request_headers[name] !== value) {
      throw refuse("REQUEST_HEADER_CONTRACT_MISMATCH");
    }
  }
  if (
    typeof record.expected_media_type !== "string" ||
    !new Set(["text/html", "text/plain", "application/json"]).has(record.expected_media_type)
  ) {
    throw refuse("MEDIA_TYPE_REFUSED");
  }
  const canonicalUri = validateCanonicalUri(record.canonical_uri);
  if (record.canonical_origin !== canonicalUri.origin) {
    throw refuse("ORIGIN_BINDING_MISMATCH");
  }
  if (
    !Array.isArray(record.canonical_uri_allowlist) ||
    record.canonical_uri_allowlist.length !== 1 ||
    record.canonical_uri_allowlist[0] !== record.canonical_uri
  ) {
    throw refuse("URI_ALLOWLIST_NOT_SINGLETON");
  }
  if (
    typeof record.provider_label !== "string" ||
    typeof record.product_label !== "string" ||
    !/^[A-Z0-9_]{1,64}$/.test(record.provider_label) ||
    !/^[A-Z0-9_]{1,64}$/.test(record.product_label)
  ) {
    throw refuse("PROVIDER_OR_PRODUCT_LABEL_INVALID");
  }
  if (options.mode === "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL") {
    if (
      record.provider_label !== "INERT_FIXTURE" ||
      record.product_label !== "INERT_FIXTURE" ||
      record.canonical_origin !== "https://rule99-stage-a.invalid" ||
      record.canonical_uri !==
        "https://rule99-stage-a.invalid/inert-official-document-text" ||
      record.expected_media_type !== "text/plain" ||
      record.fixture_path !== FIXTURE_PATH ||
      record.fixture_sha256 !== identities.fixture.sha256 ||
      record.fixture_byte_count !== identities.fixture.size
    ) {
      throw refuse("INERT_FIXTURE_BINDING_MISMATCH");
    }
    if (collisionSet.has(FIXTURE_PATH.toUpperCase())) {
      throw refuse("INERT_FIXTURE_PATH_COLLISION");
    }
  } else if (
      record.fixture_path !== "" ||
      record.fixture_sha256 !== "NOT_APPLICABLE" ||
      record.fixture_byte_count !== 0 ||
      !LIVE_PROVIDERS.has(record.provider_label) ||
      record.product_label !== record.provider_label ||
      record.canonical_origin !== LIVE_PROVIDER_ORIGINS.get(record.provider_label)
  ) {
    throw refuse("LIVE_FIXTURE_SENTINEL_MISMATCH");
  }
  parseExactUtcTicks(record.freshness_not_before_utc, "FRESHNESS_NOT_BEFORE");
  parseExactUtcTicks(record.freshness_not_after_utc, "FRESHNESS_NOT_AFTER");
  if (record.freshness_not_before_utc >= record.freshness_not_after_utc) {
    throw refuse("FRESHNESS_POLICY_INVALID");
  }
  return Object.freeze({
    ...expected,
    actionRoot,
    captureRoot,
    diagnosticEnabled: config.diagnosticEnabled,
    evidenceRoot,
    tempRoot,
    terminalSchema: config.terminalSchema,
    workRoot,
  });
}

async function createActionDirectories(paths, mode, actionId, attempt, deadlineAt) {
  await ensureDirectDirectory(ACTIONS_ROOT, true, deadlineAt, "ACTIONS_ROOT");
  const modeRoot = path.win32.join(ACTIONS_ROOT, MODES.get(mode).slug);
  await ensureDirectDirectory(modeRoot, true, deadlineAt, "MODE_ROOT");
  const actionIdRoot = path.win32.join(modeRoot, actionId);
  await ensureDirectDirectory(actionIdRoot, false, deadlineAt, "ACTION_ID_ROOT");
  const actionRoot = path.win32.join(actionIdRoot, attempt);
  await ensureDirectDirectory(actionRoot, false, deadlineAt, "ACTION_ROOT");
  for (const [name, directory] of Object.entries({
    work: paths.workRoot,
    temp: paths.tempRoot,
    capture: paths.captureRoot,
    evidence: paths.evidenceRoot,
  })) {
    await ensureDirectDirectory(directory, false, deadlineAt, `${name.toUpperCase()}_ROOT`);
  }
}

function overwriteMutableBufferAndVerify(bytes) {
  if (!Buffer.isBuffer(bytes)) return false;
  try {
    bytes.fill(0);
  } catch {
    return false;
  }
  try {
    for (let index = 0; index < bytes.length; index += 1) {
      if (bytes[index] !== 0) return false;
    }
    return true;
  } catch {
    return false;
  }
}

function createCaptureConsumer(stream, maximum, cancel, deadlineAt, label) {
  const chunks = [];
  let bufferedBytes = 0;
  let observedBytes = 0;
  let bounded = true;
  let ended = false;
  let closed = false;
  let failure = null;
  let captured = null;
  let retain = true;
  let overwriteConfirmed = true;
  const overwriteOwned = (bytes) => {
    if (!overwriteMutableBufferAndVerify(bytes)) overwriteConfirmed = false;
  };
  const overwriteChunks = () => {
    for (const retained of chunks) overwriteOwned(retained);
    chunks.length = 0;
    bufferedBytes = 0;
  };
  const releaseAndVerify = () => {
    overwriteChunks();
    if (Buffer.isBuffer(captured)) overwriteOwned(captured);
    captured = null;
    return overwriteConfirmed;
  };
  stream.once("end", () => {
    ended = true;
  });
  stream.once("close", () => {
    closed = true;
  });
  const erase = () => {
    retain = false;
    bounded = false;
    if (failure === null) failure = refuse(`${label}_CAPTURE_ERASED_BEFORE_SETTLEMENT`);
    return releaseAndVerify();
  };
  const promise = (async () => {
    try {
      for await (const chunkValue of stream) {
        if (!Buffer.isBuffer(chunkValue)) {
          if (failure === null) failure = refuse(`${label}_NON_BUFFER_CHUNK_REFUSED`);
          overwriteChunks();
          bounded = false;
          cancel();
          continue;
        }
        let chunk;
        try {
          chunk = Buffer.from(chunkValue);
        } finally {
          overwriteOwned(chunkValue);
        }
        if (!retain) {
          overwriteOwned(chunk);
          continue;
        }
        if (performance.now() >= deadlineAt && failure === null) {
          failure = refuse(`COOPERATIVE_DEADLINE_EXPIRED_${label}_READ`);
          overwriteChunks();
          bounded = false;
          cancel();
        }
        if (!Number.isSafeInteger(observedBytes + chunk.length)) {
          if (failure === null) failure = refuse(`${label}_CAPTURE_COUNT_OVERFLOW`);
          overwriteChunks();
          bounded = false;
          cancel();
        } else {
          observedBytes += chunk.length;
        }
        if (bounded && bufferedBytes + chunk.length <= maximum) {
          chunks.push(chunk);
          bufferedBytes += chunk.length;
        } else {
          if (bounded && failure === null) failure = refuse(`${label}_CAPTURE_BOUND_EXCEEDED`);
          if (bounded) overwriteChunks();
          bounded = false;
          cancel();
          overwriteOwned(chunk);
        }
      }
    } catch (error) {
      if (failure === null) failure = error;
      overwriteChunks();
      bounded = false;
      cancel();
    }
    if (retain && bounded) {
      try {
        captured = Buffer.concat(chunks, bufferedBytes);
      } catch (error) {
        if (failure === null) failure = error;
        bounded = false;
      }
    }
    overwriteChunks();
    return Object.freeze({
      bounded: retain && bounded,
      get bytes() { return retain ? captured : null; },
      error: failure,
      get closed() { return closed; },
      get ended() { return ended; },
      get overwriteConfirmed() { return overwriteConfirmed; },
      releaseAndVerify,
    });
  })();
  return Object.freeze({ erase, promise });
}

function settleBy(promise, deadlineAt) {
  return new Promise((resolve, reject) => {
    const timer = setTimeout(
      () => resolve(null),
      Math.max(0, deadlineAt - performance.now()),
    );
    Promise.resolve(promise).then(
      (value) => {
        clearTimeout(timer);
        resolve(value);
      },
      (error) => {
        clearTimeout(timer);
        reject(error);
      },
    );
  });
}

function requireIdentityClaim(record, prefix, expectedPath, required) {
  const claimedPath = requireString(record[`${prefix}_path`], `${prefix.toUpperCase()}_PATH`);
  const claimedCount = requireSafeInteger(
    record[`${prefix}_byte_count`],
    `${prefix.toUpperCase()}_BYTE_COUNT`,
  );
  const claimedSha = requireString(record[`${prefix}_sha256`], `${prefix.toUpperCase()}_SHA256`);
  const absent = claimedPath === "" && claimedCount === 0 && claimedSha === "NOT_APPLICABLE";
  if (absent) {
    if (required) throw refuse(`${prefix.toUpperCase()}_REQUIRED`);
    return Object.freeze({ absent: true });
  }
  if (
    claimedCount < 1 ||
    claimedPath !== expectedPath ||
    requireSha256(claimedSha, prefix.toUpperCase()) !== claimedSha
  ) {
    throw refuse(`${prefix.toUpperCase()}_IDENTITY_CLAIM_INVALID`);
  }
  return Object.freeze({
    absent: false,
    path: normalizeInRoot(claimedPath),
    sha256: claimedSha,
    size: claimedCount,
  });
}

function validateEntryOutcome(record, binding, exitCode) {
  const keys = [
    "action_id", "actual_name_count", "attempt", "authority_consumed", "authority_disposition",
    "cleanup_disposition", "contact_phase", "content_encoding", "content_length",
    "content_type", "entry_sha256", "entry_status", "environment_validation_disposition",
    "environment_values_persisted", "evidence_byte_count", "evidence_path", "evidence_sha256",
    "expected_name_count", "intent_byte_count", "intent_path", "intent_sha256", "missing_names",
    "mode", "observed_status_code", "plan_sha256", "refusal_code",
    "retrieval_clock_assurance", "retrieval_time_disposition", "retrieval_time_utc",
    "schema", "surplus_names", "terminal_ownership", "transport_sha256", "value_drift_names",
  ];
  requireExactKeys(record, keys, "ENTRY_OUTCOME");
  for (const key of [
    "action_id", "attempt", "authority_disposition", "cleanup_disposition", "contact_phase",
    "content_encoding", "content_type", "entry_sha256", "entry_status", "evidence_path",
    "environment_validation_disposition", "evidence_sha256", "intent_path", "intent_sha256",
    "mode", "plan_sha256", "refusal_code", "retrieval_clock_assurance", "retrieval_time_disposition",
    "retrieval_time_utc", "schema", "terminal_ownership", "transport_sha256",
  ]) {
    requireString(record[key], `ENTRY_OUTCOME_${key.toUpperCase()}`);
  }
  if (typeof record.authority_consumed !== "boolean") {
    throw refuse("ENTRY_OUTCOME_AUTHORITY_CONSUMED_NOT_BOOLEAN");
  }
  if (typeof record.environment_values_persisted !== "boolean") {
    throw refuse("ENTRY_OUTCOME_ENVIRONMENT_VALUES_PERSISTED_NOT_BOOLEAN");
  }
  requireSafeInteger(record.actual_name_count, "ENTRY_OUTCOME_ACTUAL_NAME_COUNT");
  requireSafeInteger(record.content_length, "ENTRY_OUTCOME_CONTENT_LENGTH");
  requireSafeInteger(record.expected_name_count, "ENTRY_OUTCOME_EXPECTED_NAME_COUNT");
  requireSafeInteger(record.observed_status_code, "ENTRY_OUTCOME_STATUS_CODE");
  if (
    record.schema !== ENTRY_OUTCOME_SCHEMA ||
    record.action_id !== binding.actionId ||
    record.attempt !== binding.attempt ||
    record.mode !== binding.mode ||
    record.plan_sha256 !== binding.planSha256 ||
    record.terminal_ownership !== TERMINAL_OWNERSHIP ||
    !new Set(["CLEANUP_COMPLETE", "CLEANUP_FAILURE"]).has(record.cleanup_disposition) ||
    record.content_length < 0 ||
    record.observed_status_code < 0 ||
    record.observed_status_code > 599
  ) {
    throw refuse("ENTRY_OUTCOME_CROSSBINDING_MISMATCH");
  }

  const success = record.entry_status === "ENTRY_SUCCESS";
  if (
    (success && exitCode !== 0) ||
    (!success && (record.entry_status !== "ENTRY_REFUSED" || exitCode !== 2)) ||
    (success && record.refusal_code !== "NONE") ||
    (!success &&
      (record.refusal_code === "NONE" || !/^[A-Z0-9_]{1,96}$/.test(record.refusal_code)))
  ) {
    throw refuse("ENTRY_OUTCOME_EXIT_STATUS_MISMATCH");
  }
  validateEnvironmentDiagnostic(record);
  const exactMalformedLaunchDiagnostic =
    record.entry_status === "ENTRY_REFUSED" &&
    exitCode === 2 &&
    record.refusal_code === "LAUNCH_SHA256_BINDING_INVALID" &&
    record.environment_validation_disposition === "NOT_REACHED" &&
    record.expected_name_count === EXPECTED_ENVIRONMENT_NAMES.length &&
    record.actual_name_count === -1 &&
    record.environment_values_persisted === false &&
    record.missing_names.length === 0 &&
    record.surplus_names.length === 0 &&
    record.value_drift_names.length === 0;
  const unavailableMalformedLaunchHashes =
    record.entry_sha256 === "NOT_APPLICABLE" &&
    record.transport_sha256 === "NOT_APPLICABLE";
  const normalBoundHashes =
    record.entry_sha256 === binding.entrySha256 &&
    record.transport_sha256 === binding.transportSha256;
  if (
    (exactMalformedLaunchDiagnostic && !unavailableMalformedLaunchHashes) ||
    (!exactMalformedLaunchDiagnostic && !normalBoundHashes)
  ) {
    throw refuse("ENTRY_OUTCOME_CROSSBINDING_MISMATCH");
  }

  const intentClaim = requireIdentityClaim(
    record,
    "intent",
    binding.intentPath,
    success || record.authority_consumed,
  );
  const evidenceClaim = requireIdentityClaim(record, "evidence", binding.evidencePath, success);
  if (binding.mode === "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL") {
    if (
      record.authority_consumed !== false ||
      record.authority_disposition !== "NOT_APPLICABLE_INERT_NO_EXTERNAL_CONTACT" ||
      record.contact_phase !== "INERT_FIXTURE_ONLY"
    ) {
      throw refuse("INERT_OUTCOME_AUTHORITY_TUPLE_MISMATCH");
    }
  } else if (success) {
    if (
      record.authority_consumed !== true ||
      record.authority_disposition !== "CONSUMED" ||
      record.contact_phase !== "ENTITY_EOF_COMPLETED"
    ) {
      throw refuse("LIVE_SUCCESS_AUTHORITY_TUPLE_MISMATCH");
    }
  } else if (record.authority_consumed === false) {
    if (
      record.authority_disposition !== "NOT_CONSUMED_PROVED_PRECONTACT" ||
      record.contact_phase !== "PRECONTACT"
    ) {
      throw refuse("LIVE_PRECONTACT_AUTHORITY_TUPLE_MISMATCH");
    }
  } else {
    if (
      !new Set([
        "REQUEST_SEND_STARTED", "RESPONSE_HEADERS_RECEIVED", "ENTITY_READ_STARTED",
        "ENTITY_EOF_COMPLETED",
      ]).has(record.contact_phase) ||
      (record.contact_phase === "REQUEST_SEND_STARTED" &&
        record.authority_disposition !== "CONSUMED_OR_UNRESOLVED") ||
      (record.contact_phase !== "REQUEST_SEND_STARTED" &&
        record.authority_disposition !== "CONSUMED")
    ) {
      throw refuse("LIVE_CONSUMED_AUTHORITY_TUPLE_MISMATCH");
    }
  }

  const metadataAbsent =
    record.observed_status_code === 0 &&
    record.content_length === 0 &&
    record.content_type === "NOT_OBSERVED" &&
    record.content_encoding === "NOT_OBSERVED";
  const metadataPresent =
    record.observed_status_code === 200 &&
    record.content_length >= 1 &&
    record.content_length <= binding.bodyByteLimit &&
    record.content_type === binding.expectedMediaType &&
    new Set(["", "identity"]).has(record.content_encoding);
  const responseStatusOnly =
    record.observed_status_code >= 100 &&
    record.observed_status_code <= 599 &&
    record.content_length === 0 &&
    record.content_type === "NOT_OBSERVED" &&
    record.content_encoding === "NOT_OBSERVED";
  const responseLengthOnly =
    record.observed_status_code === 200 &&
    record.content_length >= 1 &&
    record.content_length <= binding.bodyByteLimit &&
    record.content_type === "NOT_OBSERVED" &&
    record.content_encoding === "NOT_OBSERVED";
  const responseHeadersTuple =
    metadataAbsent || responseStatusOnly || responseLengthOnly || metadataPresent;
  if (binding.mode === "RULE99_PUBLIC_OFFICIAL_DOCUMENT_TEXT_EVIDENCE") {
    const metadataPhaseValid =
      ((record.contact_phase === "PRECONTACT" ||
        record.contact_phase === "REQUEST_SEND_STARTED") && metadataAbsent) ||
      (record.contact_phase === "RESPONSE_HEADERS_RECEIVED" && responseHeadersTuple) ||
      (new Set(["ENTITY_READ_STARTED", "ENTITY_EOF_COMPLETED"])
        .has(record.contact_phase) && metadataPresent);
    if (!metadataPhaseValid) {
      throw refuse("LIVE_OUTCOME_METADATA_PHASE_MISMATCH");
    }
  } else if (!metadataAbsent && !metadataPresent) {
    throw refuse("INERT_OUTCOME_METADATA_TUPLE_MISMATCH");
  }
  if (!evidenceClaim.absent && !metadataPresent) {
    throw refuse("EVIDENCE_CLAIM_WITHOUT_EXACT_CONTENT_METADATA");
  }

  if (record.retrieval_time_utc === "") {
    const inertRetrieval = binding.mode === "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL";
    const expectedDisposition = inertRetrieval
      ? "NOT_APPLICABLE"
      : "NOT_CAPTURED_BEFORE_PROVED_ENTITY_EOF";
    const expectedAssurance = inertRetrieval ? "NOT_APPLICABLE" : "NOT_OBSERVED";
    if (
      record.retrieval_time_disposition !== expectedDisposition ||
      record.retrieval_clock_assurance !== expectedAssurance ||
      record.refusal_code === "FRESHNESS_POLICY_REFUSED"
    ) {
      throw refuse("ENTRY_OUTCOME_RETRIEVAL_ABSENCE_MISMATCH");
    }
    if (
      binding.mode === "RULE99_PUBLIC_OFFICIAL_DOCUMENT_TEXT_EVIDENCE" &&
      record.contact_phase === "ENTITY_EOF_COMPLETED"
    ) {
      throw refuse("LIVE_EOF_RETRIEVAL_TIME_REQUIRED");
    }
  } else {
    parseExactUtcTicks(record.retrieval_time_utc, "ENTRY_OUTCOME_RETRIEVAL_TIME");
    if (binding.mode === "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL") {
      throw refuse("INERT_RETRIEVAL_TIME_MUST_REMAIN_NOT_APPLICABLE");
    }
    const expectedRetrievalPhase = "ENTITY_EOF_COMPLETED";
    const retrievalOutsideFreshnessWindow =
      record.retrieval_time_utc < binding.freshnessNotBefore ||
      record.retrieval_time_utc > binding.freshnessNotAfter;
    // The entry captures this time at proved EOF, then performs its bounded
    // text/deadline checks before the freshness check. Those exact earlier
    // refusals therefore remain valid primaries for an outside-window EOF.
    const exactPreFreshnessRefusal = new Set([
      "COOPERATIVE_DEADLINE_EXPIRED",
      "MALFORMED_UTF8",
      "UTF8_BOM_REFUSED",
    ]).has(record.refusal_code);
    if (
      record.retrieval_time_disposition !== "CAPTURED_IMMEDIATELY_AFTER_PROVED_ENTITY_EOF" ||
      record.retrieval_clock_assurance !== "UNAUTHENTICATED_HOST_WALL_CLOCK" ||
      record.contact_phase !== expectedRetrievalPhase ||
      (success && retrievalOutsideFreshnessWindow) ||
      (!success && retrievalOutsideFreshnessWindow &&
        record.refusal_code !== "FRESHNESS_POLICY_REFUSED" &&
        !exactPreFreshnessRefusal) ||
      (!success && !retrievalOutsideFreshnessWindow &&
        record.refusal_code === "FRESHNESS_POLICY_REFUSED")
    ) {
      throw refuse("ENTRY_OUTCOME_RETRIEVAL_TUPLE_MISMATCH");
    }
  }

  if (success) {
    if (
      record.cleanup_disposition !== "CLEANUP_COMPLETE" ||
      record.observed_status_code !== 200 ||
      record.content_length < 1 ||
      record.content_length > binding.bodyByteLimit ||
      record.content_type !== binding.expectedMediaType ||
      !new Set(["", "identity"]).has(record.content_encoding) ||
      (binding.mode === "RULE99_PUBLIC_OFFICIAL_DOCUMENT_TEXT_EVIDENCE" &&
        record.retrieval_time_utc === "")
    ) {
      throw refuse("ENTRY_OUTCOME_SUCCESS_SEMANTICS_MISMATCH");
    }
  }
  return Object.freeze({ evidenceClaim, intentClaim, record, success });
}

async function readOutcomeArtifacts(outcome, binding, deadlineAt) {
  await proveAbsent(binding.intentPendingPath, deadlineAt, "INTENT_PENDING_FINAL");
  await proveAbsent(binding.evidencePendingPath, deadlineAt, "EVIDENCE_PENDING_FINAL");
  const empty = () => Object.freeze({
    bytes: Buffer.alloc(0), path: "", sha256: "NOT_APPLICABLE", size: 0,
  });
  let intent = empty();
  let evidence = empty();
  if (outcome.intentClaim.absent) {
    await proveAbsent(binding.intentPath, deadlineAt, "INTENT_FINAL_ABSENT");
  } else {
    intent = await readBoundedFile(binding.intentPath, MAX_OUTCOME_BYTES, deadlineAt, "INTENT_FINAL");
    if (
      intent.size !== outcome.intentClaim.size ||
      intent.sha256 !== outcome.intentClaim.sha256
    ) {
      throw refuse("INTENT_ACTUAL_IDENTITY_MISMATCH");
    }
    const intentRecord = parseCanonicalRecord(intent, "INTENT", deadlineAt);
    requireExactKeys(intentRecord, [
      "action_id", "attempt", "authority_disposition", "connector_operation", "contact_phase",
      "mode", "product_label", "provider_label", "schema", "source_identifier_sha256",
    ], "INTENT");
    const expectedAuthority = binding.mode === "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL"
      ? "NOT_APPLICABLE_INERT_NO_EXTERNAL_CONTACT"
      : "NOT_CONSUMED_PROVED_PRECONTACT";
    const expectedPhase = binding.mode === "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL"
      ? "INERT_FIXTURE_ONLY"
      : "PRECONTACT";
    if (
      intentRecord.schema !== INTENT_SCHEMA ||
      intentRecord.action_id !== binding.actionId ||
      intentRecord.attempt !== binding.attempt ||
      intentRecord.mode !== binding.mode ||
      intentRecord.connector_operation !== CONNECTOR_OPERATION ||
      intentRecord.provider_label !== binding.providerLabel ||
      intentRecord.product_label !== binding.productLabel ||
      intentRecord.source_identifier_sha256 !== binding.sourceIdentifierSha256 ||
      intentRecord.authority_disposition !== expectedAuthority ||
      intentRecord.contact_phase !== expectedPhase
    ) {
      throw refuse("INTENT_SEMANTIC_CROSSBINDING_MISMATCH");
    }
  }
  if (outcome.evidenceClaim.absent) {
    await proveAbsent(binding.evidencePath, deadlineAt, "EVIDENCE_FINAL_ABSENT");
  } else {
    evidence = await readBoundedFile(
      binding.evidencePath,
      binding.bodyByteLimit,
      deadlineAt,
      "EVIDENCE_FINAL",
    );
    if (
      evidence.size !== outcome.evidenceClaim.size ||
      evidence.sha256 !== outcome.evidenceClaim.sha256 ||
      evidence.size !== outcome.record.content_length
    ) {
      throw refuse("EVIDENCE_ACTUAL_IDENTITY_MISMATCH");
    }
  }
  return Object.freeze({ evidence, intent });
}

function buildTerminalRecord(binding, result) {
  const success = result.success;
  const inert = binding.mode === "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL";
  const outcome = result.outcome;
  const diagnostic = result.diagnosticInventory;
  if (
    binding.diagnosticEnabled &&
    !DIAGNOSTIC_STORAGE_STATES.includes(diagnostic?.storageState)
  ) {
    throw refuse("DIAGNOSTIC_STDERR_STORAGE_STATE_INVALID");
  }
  const record = {
    action_id: binding.actionId,
    attempt: binding.attempt,
    authority_consumed: outcome.authority_consumed,
    authority_disposition: outcome.authority_disposition,
    candidate_disposition: success
      ? (inert ? INERT_CANDIDATE_DISPOSITION : LIVE_CANDIDATE_DISPOSITION)
      : REFUSAL_DISPOSITION,
    certificate_contact_disposition:
      "CERTIFICATE_REVOCATION_RETRIEVAL_REQUESTED_DISABLED / " +
      "OS_ROOT_STORE_UNAUTHENTICATED / " +
      "AUXILIARY_OS_CERTIFICATE_CONTACT_ABSENCE_NOT_INDEPENDENTLY_PROVED",
    child_process_absence: "NOT_INDEPENDENTLY_PROVED",
    clean_environment_proof: false,
    cleanup_disposition: result.cleanupDisposition,
    contact_phase: outcome.contact_phase,
    content_encoding: outcome.content_encoding,
    content_length: outcome.content_length,
    content_type: outcome.content_type,
    deadline_epoch_disposition:
      "TRANSPORT_PHASES_SINGLE_PERFORMANCE_EPOCH / " +
      "ENTRY_PHASES_SEPARATE_ENTRY_STOPWATCH_BOUNDED_BY_HOST_CANCELLATION",
    entry_publication_deadline_seconds: binding.entryPublicationDeadlineSeconds,
    entry_exit_code: result.entryExitCode,
    entry_sha256: binding.entrySha256,
    entry_status: result.entryStatus,
    entry_work_deadline_seconds: binding.entryWorkDeadlineSeconds,
    evidence_byte_count: result.evidence.size,
    evidence_path: result.evidence.path,
    evidence_sha256: result.evidence.sha256,
    filesystem_access_evidence: "INCOMPLETE__APPLICATION_DECLARED_ONLY",
    filesystem_containment: "NOT_PROVIDED",
    fixture_sha256: binding.fixtureSha256,
    hermeticity: false,
    host_cancellation_accepted: result.hostCancellationAccepted,
    host_cancellation_requested: result.hostCancellationRequested,
    host_close_observed: result.hostCloseObserved,
    host_cancellation_deadline_seconds: binding.hostCancellationDeadlineSeconds,
    host_exit_observed: result.hostExitObserved,
    host_signal: result.hostSignal,
    host_spawn_observed: result.hostSpawnObserved,
    host_termination_deadline_seconds: binding.hostTerminationDeadlineSeconds,
    host_termination_disposition: result.hostTerminationDisposition,
    identity_assurance: "NOT_SEALED__DRIFT_DETECTION_ONLY",
    intent_byte_count: result.intent.size,
    intent_path: result.intent.path,
    intent_sha256: result.intent.sha256,
    mode: binding.mode,
    network_egress_protection: false,
    observed_status_code: outcome.observed_status_code,
    os_dns_tls_certificate_network_closure: "UNTESTED_TRUSTED_HOST_ASSUMPTION",
    outcome_byte_count: result.outcomeIdentity.size,
    outcome_path: result.outcomeIdentity.path,
    outcome_sha256: result.outcomeIdentity.sha256,
    outcome_validation_disposition: result.outcomeValidationDisposition,
    outside_root_contact_extent: "NOT_INDEPENDENTLY_PROVED",
    outer_deadline_seconds: binding.outerDeadlineSeconds,
    plan_sha256: binding.planSha256,
    process_tree_containment: "NOT_PROVIDED",
    preflight_deadline_seconds: binding.preflightDeadlineSeconds,
    preoutcome_diagnostic_assurance: binding.diagnosticEnabled
      ? RULE173_DIAGNOSTIC_ASSURANCE
      : PREOUTCOME_DIAGNOSTIC_ASSURANCE,
    preoutcome_diagnostic_disposition: result.preoutcomeDiagnosticDisposition,
    product_label: binding.productLabel,
    provider_label: binding.providerLabel,
    raw_child_capture_identity_persisted: binding.diagnosticEnabled
      ? diagnostic.identityPersisted
      : false,
    raw_child_capture_overwrite_disposition: result.rawChildCaptureOverwriteDisposition,
    raw_child_capture_persisted: binding.diagnosticEnabled ? diagnostic.persisted : false,
    raw_header_bytes: "RAW_HEADER_BYTES_NOT_CAPTURED",
    refusal_code: success ? "NONE" : result.refusalCode,
    retrieval_clock_assurance: outcome.retrieval_clock_assurance,
    retrieval_time_disposition: outcome.retrieval_time_disposition,
    retrieval_time_utc: outcome.retrieval_time_utc,
    returned_text_schema: binding.returnedTextSchema,
    result_assurance: "REDUCED_ASSURANCE / NOT_INDEPENDENT_ATTESTATION",
    schema: binding.terminalSchema,
    source_identifier_sha256: result.sourceIdentifierSha256,
    status: success
      ? (inert
        ? "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL_CANDIDATE"
        : "RULE99_PUBLIC_OFFICIAL_DOCUMENT_EVIDENCE_CANDIDATE")
      : "REFUSED",
    stderr_byte_count: result.stderr.size,
    stderr_path: result.stderr.path,
    stderr_sha256: result.stderr.sha256,
    stdout_byte_count: result.stdout.size,
    stdout_path: result.stdout.path,
    stdout_sha256: result.stdout.sha256,
    stage_a_assurance:
      "UNAUTHENTICATED_STAGE_A_PROCESS_HOST_ASSUMPTION / " +
      "UNATTESTED_TRUSTED_HOST_ASSUMPTION / REDUCED_ASSURANCE / " +
      "NOT_INDEPENDENT_ATTESTATION / NOT_SEALED__DRIFT_DETECTION_ONLY",
    terminal_ownership: TERMINAL_OWNERSHIP,
    terminal_self_publication_attestation: "NOT_CLAIMED",
    text_representation: TEXT_REPRESENTATION,
    tls_auxiliary:
      "CERTIFICATE_REVOCATION_RETRIEVAL_REQUESTED_DISABLED / " +
      "OS_ROOT_STORE_UNAUTHENTICATED / " +
      "AUXILIARY_OS_CERTIFICATE_CONTACT_ABSENCE_NOT_INDEPENDENTLY_PROVED",
    transport_assurance:
      "UNAUTHENTICATED_ORCHESTRATION_ASSUMPTION / NOT_ACCEPTED_SUPERVISOR / NOT_INDEPENDENT_EVIDENCE_SOURCE",
    transport_sha256: binding.transportSha256,
    truncation_disposition: success
      ? "NOT_TRUNCATED"
      : "NO_SUCCESSFUL_CANDIDATE__TRUNCATION_NOT_CLAIMED",
    trusted_host_assurance: "UNAUTHENTICATED_STAGE_A_PROCESS_HOST_ASSUMPTION",
    trusted_host_substrate_assurance: "UNATTESTED_TRUSTED_HOST_ASSUMPTION",
    wire_observation_disposition:
      "RAW_HEADER_BYTES_NOT_CAPTURED / WIRE_FRAMING_NOT_CAPTURED / " +
      "POST_CONTENT_LENGTH_WIRE_BYTES_NOT_OBSERVABLE / " +
      "DUPLICATE_OR_RAW_HEADER_FORMAT_NOT_INDEPENDENTLY_OBSERVED",
    wire_framing:
      "RAW_HEADER_BYTES_NOT_CAPTURED / WIRE_FRAMING_NOT_CAPTURED / " +
      "POST_CONTENT_LENGTH_WIRE_BYTES_NOT_OBSERVABLE / " +
      "DUPLICATE_OR_RAW_HEADER_FORMAT_NOT_INDEPENDENTLY_OBSERVED",
  };
  if (binding.diagnosticEnabled) {
    Object.assign(record, {
      diagnostic_stderr_byte_count: diagnostic.size,
      diagnostic_stderr_path: diagnostic.path,
      diagnostic_stderr_sha256: diagnostic.sha256,
      diagnostic_stderr_storage_state: diagnostic.storageState,
    });
  }
  return Object.freeze(record);
}

function validateCallerTerminalRecord(record, terminal, binding, diagnostic) {
  requireExactKeys(record, Object.keys(terminal), "CALLER_TERMINAL");
  const expectedKeyCount = binding.diagnosticEnabled ? 91 : 87;
  if (
    Object.keys(record).length !== expectedKeyCount ||
    record.schema !== binding.terminalSchema ||
    record.action_id !== binding.actionId ||
    record.attempt !== binding.attempt ||
    record.mode !== binding.mode ||
    canonicalJson(record) !== canonicalJson(terminal)
  ) {
    throw refuse("CALLER_TERMINAL_CROSSBINDING_FAILED");
  }
  if (!binding.diagnosticEnabled) return;
  const storageState = record.diagnostic_stderr_storage_state;
  if (
    !DIAGNOSTIC_STORAGE_STATES.includes(storageState) ||
    storageState !== diagnostic.storageState ||
    record.diagnostic_stderr_path !== diagnostic.path ||
    record.diagnostic_stderr_byte_count !== diagnostic.size ||
    record.diagnostic_stderr_sha256 !== diagnostic.sha256 ||
    record.raw_child_capture_persisted !== diagnostic.persisted ||
    record.raw_child_capture_identity_persisted !== diagnostic.identityPersisted
  ) {
    throw refuse("CALLER_DIAGNOSTIC_TERMINAL_CROSSBINDING_FAILED");
  }
  const exactFinalState = new Set([
    "FINAL_EXACT_DIAGNOSTIC",
    "FINAL_EXACT_FAILURE_MATERIAL",
  ]).has(storageState);
  const exactPendingState = storageState === "PENDING_EXACT_FAILURE_MATERIAL";
  const finalUnprovedState = storageState === "FINAL_IDENTITY_UNPROVED_FAILURE_MATERIAL";
  const pendingUnprovedState = storageState === "PENDING_IDENTITY_UNPROVED_FAILURE_MATERIAL";
  const locationUnprovedState =
    storageState === "LOCATION_OR_ABSENCE_UNPROVED_FAILURE_MATERIAL";
  const absenceState = storageState === "ABSENCE_PROVED_NO_RAW_LEAF";
  if (
    (exactFinalState && record.diagnostic_stderr_path !== binding.diagnosticStderrPath) ||
    (exactPendingState &&
      record.diagnostic_stderr_path !== binding.diagnosticStderrPendingPath) ||
    (finalUnprovedState &&
      (record.diagnostic_stderr_path !== binding.diagnosticStderrPath ||
        record.diagnostic_stderr_byte_count !== 0 ||
        record.diagnostic_stderr_sha256 !== "UNPROVED")) ||
    (pendingUnprovedState &&
      (record.diagnostic_stderr_path !== binding.diagnosticStderrPendingPath ||
        record.diagnostic_stderr_byte_count !== 0 ||
        record.diagnostic_stderr_sha256 !== "UNPROVED")) ||
    (locationUnprovedState &&
      (record.diagnostic_stderr_path !== "UNPROVED" ||
        record.diagnostic_stderr_byte_count !== 0 ||
        record.diagnostic_stderr_sha256 !== "UNPROVED")) ||
    (absenceState &&
      (record.diagnostic_stderr_path !== "" ||
        record.diagnostic_stderr_byte_count !== 0 ||
        record.diagnostic_stderr_sha256 !== "NOT_APPLICABLE"))
  ) {
    throw refuse("CALLER_DIAGNOSTIC_STORAGE_TUPLE_FAILED");
  }
}

function validateCallerDiagnosticInventorySync(record, binding, plan, deadlineAt) {
  const storageState = record.diagnostic_stderr_storage_state;
  if (storageState === "FINAL_EXACT_DIAGNOSTIC") {
    for (const [candidate, label] of [
      [plan.intent_path, "CALLER_RULE173_INTENT_FINAL_ABSENT"],
      [plan.intent_pending_path, "CALLER_RULE173_INTENT_PENDING_ABSENT"],
      [plan.evidence_path, "CALLER_RULE173_EVIDENCE_FINAL_ABSENT"],
      [plan.evidence_pending_path, "CALLER_RULE173_EVIDENCE_PENDING_ABSENT"],
      [plan.outcome_path, "CALLER_RULE173_OUTCOME_FINAL_ABSENT"],
      [plan.outcome_pending_path, "CALLER_RULE173_OUTCOME_PENDING_ABSENT"],
      [plan.diagnostic_stderr_pending_path, "CALLER_RULE173_DIAGNOSTIC_PENDING_ABSENT"],
    ]) {
      proveAbsentSync(candidate, deadlineAt, label);
    }
    const identity = readSensitiveDiagnosticIdentitySync(
      plan.diagnostic_stderr_path,
      binding.diagnosticStderrByteLimit,
      deadlineAt,
      "CALLER_RULE173_DIAGNOSTIC_FINAL_READBACK",
      null,
      false,
    );
    if (
      identity.path !== record.diagnostic_stderr_path ||
      identity.nlink !== 1n ||
      identity.size !== record.diagnostic_stderr_byte_count ||
      identity.sha256 !== record.diagnostic_stderr_sha256
    ) {
      throw refuse("CALLER_RULE173_DIAGNOSTIC_FINAL_IDENTITY_MISMATCH");
    }
    return;
  }
  if (storageState === "ABSENCE_PROVED_NO_RAW_LEAF") {
    proveAbsentSync(
      plan.diagnostic_stderr_path,
      deadlineAt,
      "CALLER_RULE173_DIAGNOSTIC_FINAL_ABSENT",
    );
    proveAbsentSync(
      plan.diagnostic_stderr_pending_path,
      deadlineAt,
      "CALLER_RULE173_DIAGNOSTIC_PENDING_ABSENT",
    );
    return;
  }
  const inspectLocation = (candidate, label) => {
    const normalized = normalizeInRoot(candidate);
    assertDirectExistingSync(
      path.win32.dirname(normalized),
      "directory",
      deadlineAt,
      `${label}_PARENT`,
    );
    if (lstatOrNullSync(normalized, deadlineAt, `${label}_PRESENCE`) === null) {
      return null;
    }
    assertDirectExistingSync(normalized, "sensitiveFile", deadlineAt, label);
    const metadata = governedSyncOperation(
      deadlineAt,
      `${label}_TOPOLOGY_LSTAT`,
      () => lstatSync(normalized, { bigint: true }),
    );
    if (
      !metadata.isFile() ||
      metadata.isSymbolicLink() ||
      metadata.nlink < 1n ||
      metadata.nlink > 2n
    ) {
      throw refuse(`${label}_TOPOLOGY_REFUSED`);
    }
    return Object.freeze({
      dev: metadata.dev,
      ino: metadata.ino,
      nlink: metadata.nlink,
      path: normalized,
      size: Number(metadata.size),
    });
  };
  if (storageState === "FINAL_EXACT_FAILURE_MATERIAL") {
    const final = inspectLocation(
      plan.diagnostic_stderr_path,
      "CALLER_RULE173_DIAGNOSTIC_FINAL_FAILURE_MATERIAL",
    );
    const pending = inspectLocation(
      plan.diagnostic_stderr_pending_path,
      "CALLER_RULE173_DIAGNOSTIC_PENDING_FAILURE_TOPOLOGY",
    );
    if (final === null) {
      throw refuse("CALLER_RULE173_DIAGNOSTIC_FINAL_LOCATION_MISSING");
    }
    if (
      pending !== null ||
      final.nlink !== 1n ||
      final.size !== record.diagnostic_stderr_byte_count
    ) {
      throw refuse("CALLER_RULE173_DIAGNOSTIC_FINAL_SINGLE_LINK_REQUIRED");
    }
    return;
  }
  if (storageState === "FINAL_IDENTITY_UNPROVED_FAILURE_MATERIAL") {
    const final = inspectLocation(
      plan.diagnostic_stderr_path,
      "CALLER_RULE173_DIAGNOSTIC_FINAL_UNPROVED",
    );
    const pending = inspectLocation(
      plan.diagnostic_stderr_pending_path,
      "CALLER_RULE173_DIAGNOSTIC_PENDING_ABSENCE_FOR_FINAL_UNPROVED",
    );
    if (final === null || final.nlink !== 1n || pending !== null) {
      throw refuse("CALLER_RULE173_DIAGNOSTIC_FINAL_UNPROVED_TOPOLOGY_MISMATCH");
    }
    return;
  }
  if (
    storageState === "PENDING_EXACT_FAILURE_MATERIAL" ||
    storageState === "PENDING_IDENTITY_UNPROVED_FAILURE_MATERIAL"
  ) {
    const final = inspectLocation(
      plan.diagnostic_stderr_path,
      "CALLER_RULE173_DIAGNOSTIC_FINAL_ABSENCE_FOR_PENDING",
    );
    const pending = inspectLocation(
      plan.diagnostic_stderr_pending_path,
      "CALLER_RULE173_DIAGNOSTIC_PENDING_FAILURE_MATERIAL",
    );
    if (
      pending === null ||
      pending.nlink !== 1n ||
      final !== null ||
      (storageState === "PENDING_EXACT_FAILURE_MATERIAL" &&
        pending.size !== record.diagnostic_stderr_byte_count)
    ) {
      throw refuse("CALLER_RULE173_DIAGNOSTIC_PENDING_TOPOLOGY_MISMATCH");
    }
    return;
  }
}

function absentIdentity() {
  return Object.freeze({
    bytes: Buffer.alloc(0),
    path: "",
    sha256: "NOT_APPLICABLE",
    size: 0,
  });
}

async function readOptionalKnownFile(candidate, maximum, deadlineAt, label) {
  const normalized = normalizeInRoot(candidate);
  if ((await lstatOrNull(normalized, deadlineAt, `${label}_OPTIONAL`)) === null) {
    return absentIdentity();
  }
  return readBoundedFile(normalized, maximum, deadlineAt, label);
}

async function reverifyKnownIdentity(candidate, identity, maximum, deadlineAt, label) {
  if (identity.size === 0 && identity.path === "" && identity.sha256 === "NOT_APPLICABLE") {
    await proveAbsent(candidate, deadlineAt, `${label}_ABSENT`);
    return;
  }
  const current = await readBoundedFile(
    candidate,
    maximum,
    deadlineAt,
    label,
    identity.size === 0,
  );
  if (current.size !== identity.size || current.sha256 !== identity.sha256) {
    throw refuse(`${label}_IDENTITY_DRIFT`);
  }
}

function syntheticRefusalOutcome(mode, hostMayHaveStarted) {
  const inert = mode === "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL";
  return Object.freeze({
    authority_consumed: inert ? false : hostMayHaveStarted,
    authority_disposition: inert
      ? "NOT_APPLICABLE_INERT_NO_EXTERNAL_CONTACT"
      : (hostMayHaveStarted ? "CONSUMED_OR_UNRESOLVED" : "NOT_CONSUMED_PROVED_PRECONTACT"),
    cleanup_disposition: "CLEANUP_FAILURE",
    contact_phase: inert
      ? "INERT_FIXTURE_ONLY"
      : (hostMayHaveStarted ? "UNRESOLVED_AFTER_POSSIBLE_HOST_START" : "PRECONTACT"),
    content_encoding: "NOT_OBSERVED",
    content_length: 0,
    content_type: "NOT_OBSERVED",
    observed_status_code: 0,
    retrieval_clock_assurance: inert ? "NOT_APPLICABLE" : "NOT_OBSERVED",
    retrieval_time_disposition: inert
      ? "NOT_APPLICABLE"
      : "NOT_CAPTURED_BEFORE_PROVED_ENTITY_EOF",
    retrieval_time_utc: "",
  });
}

function rawCaptureTupleIsSafe(stdoutResult, stderrResult) {
  return Boolean(
    stdoutResult?.bounded &&
    stderrResult?.bounded &&
    stdoutResult.error === null &&
    stderrResult.error === null &&
    stdoutResult.ended &&
    stdoutResult.closed &&
    stderrResult.ended &&
    stderrResult.closed &&
    Buffer.isBuffer(stdoutResult.bytes) &&
    Buffer.isBuffer(stderrResult.bytes) &&
    Number.isSafeInteger(stdoutResult.bytes.length + stderrResult.bytes.length) &&
    stdoutResult.bytes.length + stderrResult.bytes.length <= MAX_AGGREGATE_CAPTURE_BYTES,
  );
}

function zeroRawCapture(result) {
  try {
    if (typeof result?.releaseAndVerify === "function") {
      const confirmed = result.releaseAndVerify() === true;
      return confirmed && result.bytes === null;
    }
    if (!Buffer.isBuffer(result?.bytes)) return true;
    const confirmed = overwriteMutableBufferAndVerify(result.bytes);
    try {
      result.bytes = null;
    } catch {
      return false;
    }
    return confirmed && result.bytes === null;
  } catch {
    return false;
  }
}

function zeroRawCaptures(stdoutResult, stderrResult) {
  let stdoutConfirmed = false;
  let stderrConfirmed = false;
  try {
    stdoutConfirmed = zeroRawCapture(stdoutResult);
  } catch {}
  try {
    stderrConfirmed = zeroRawCapture(stderrResult);
  } catch {}
  return Object.freeze({
    confirmed: stdoutConfirmed && stderrConfirmed,
    stderrConfirmed,
    stdoutConfirmed,
  });
}

function exactRefusalCapture(bytes) {
  if (!Buffer.isBuffer(bytes) || bytes.length < 1 || bytes.length > 96) return null;
  for (const value of bytes) {
    const isDigit = value >= 48 && value <= 57;
    const isUpper = value >= 65 && value <= 90;
    if (!isDigit && !isUpper && value !== 95) return null;
  }
  return bytes.toString("ascii");
}

function fixedPatternAppears(bytes, pattern) {
  return bytes.indexOf(pattern.ascii) >= 0 || bytes.indexOf(pattern.utf16le) >= 0;
}

function fixedWholeBufferEquals(bytes, pattern) {
  return bytes.equals(pattern.ascii) || bytes.equals(pattern.utf16le);
}

function classifyFixedPreOutcomeStderr(bytes, outerDeadline) {
  let disposition = "CLASSIFIER_FAILURE_WITHHELD";
  let classifierStarted = null;
  let classifierFailed = false;
  try {
    deadline(outerDeadline, "PREOUTCOME_CLASSIFIER_IMMEDIATELY_BEFORE");
    classifierStarted = performance.now();
    let observedDisposition = null;
    let multipleFamilies = false;
    if (PREOUTCOME_OUTCOME_PUBLICATION_PATTERNS.some(
      (pattern) => fixedWholeBufferEquals(bytes, pattern),
    )) {
      observedDisposition = "ENTRY_OUTCOME_PUBLICATION_SIGNATURE";
    }
    for (const family of PREOUTCOME_SIGNATURE_FAMILIES) {
      if (!family.patterns.some((pattern) => fixedPatternAppears(bytes, pattern))) continue;
      if (observedDisposition === null) {
        observedDisposition = family.disposition;
      } else if (observedDisposition !== family.disposition) {
        multipleFamilies = true;
        break;
      }
    }
    disposition = multipleFamilies
      ? "MULTIPLE_SIGNATURE_FAMILIES_WITHHELD"
      : (observedDisposition ?? "NONEMPTY_UNCLASSIFIED_WITHHELD");
  } catch {
    classifierFailed = true;
  }
  try {
    if (
      classifierStarted === null ||
      performance.now() >= classifierStarted + PREOUTCOME_CLASSIFIER_BUDGET_MS
    ) {
      classifierFailed = true;
    }
    deadline(outerDeadline, "PREOUTCOME_CLASSIFIER_IMMEDIATELY_AFTER");
  } catch {
    classifierFailed = true;
  }
  return classifierFailed ? "CLASSIFIER_FAILURE_WITHHELD" : disposition;
}

function hostAndCaptureLifecycleIsProved({
  cancellationAccepted,
  cancellationRequested,
  closeObservedAt,
  closeOutcome,
  exitOutcome,
  lifecycleFailure,
  rawSafe,
  spawnError,
  spawnObserved,
  terminationDeadline,
}) {
  return Boolean(
    lifecycleFailure === null &&
    rawSafe &&
    spawnObserved &&
    spawnError === null &&
    Number.isSafeInteger(exitOutcome?.code) &&
    exitOutcome.code !== 0 &&
    exitOutcome.signal === null &&
    Number.isSafeInteger(closeOutcome?.code) &&
    closeOutcome.code === exitOutcome.code &&
    closeOutcome.signal === null &&
    closeObservedAt !== null &&
    closeObservedAt < terminationDeadline &&
    !cancellationRequested &&
    !cancellationAccepted
  );
}

function deriveProvisionalPreOutcomeDiagnostic({
  cancellationAccepted,
  cancellationRequested,
  closeObservedAt,
  closeOutcome,
  exitOutcome,
  lifecycleFailure,
  mode,
  outerDeadline,
  spawnError,
  spawnObserved,
  stderrResult,
  stdoutResult,
  terminationDeadline,
}) {
  const rawSafe = rawCaptureTupleIsSafe(stdoutResult, stderrResult);
  const stdoutShape = !rawSafe
    ? "UNAVAILABLE"
    : (stdoutResult.bytes.length === 0 ? "EMPTY" : "NONEMPTY");
  const stderrShape = !rawSafe
    ? "UNAVAILABLE"
    : (stderrResult.bytes.length === 0
      ? "EMPTY"
      : (stderrResult.bytes.length <= MAX_PREOUTCOME_DIAGNOSTIC_STDERR_BYTES
        ? "ELIGIBLE_1_TO_32768"
        : "OVER_LIMIT"));
  const hostCaptureLifecycleProved = hostAndCaptureLifecycleIsProved({
    cancellationAccepted,
    cancellationRequested,
    closeObservedAt,
    closeOutcome,
    exitOutcome,
    lifecycleFailure,
    rawSafe,
    spawnError,
    spawnObserved,
    terminationDeadline,
  });
  let classifierDisposition = null;
  if (
    mode === "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL" &&
    hostCaptureLifecycleProved &&
    stdoutShape === "EMPTY" &&
    stderrShape === "ELIGIBLE_1_TO_32768"
  ) {
    classifierDisposition = classifyFixedPreOutcomeStderr(stderrResult.bytes, outerDeadline);
  }
  return Object.freeze({
    classifierDisposition,
    hostCaptureLifecycleProved,
    rawRefusalCode: rawSafe ? exactRefusalCapture(stderrResult.bytes) : null,
    rawSafe,
    stderrShape,
    stdoutShape,
    successCaptureExact: Boolean(
      rawSafe &&
      stdoutResult.bytes.equals(STAGE_A_ENTRY_COMPLETE_BYTES) &&
      stderrResult.bytes.length === 0
    ),
  });
}

function unavailableProvisionalPreOutcomeDiagnostic() {
  return Object.freeze({
    classifierDisposition: null,
    hostCaptureLifecycleProved: false,
    rawRefusalCode: null,
    rawSafe: false,
    stderrShape: "UNAVAILABLE",
    stdoutShape: "UNAVAILABLE",
    successCaptureExact: false,
  });
}

function identityIsExactlyAbsent(identity) {
  return Boolean(
    Buffer.isBuffer(identity?.bytes) &&
    identity.bytes.length === 0 &&
    identity?.path === "" &&
    identity.sha256 === "NOT_APPLICABLE" &&
    identity.size === 0
  );
}

function selectPreOutcomeDiagnosticDisposition({
  diagnosticCandidate,
  diagnosticStorageState,
  finalArtifactAbsenceProved,
  finalOutcomeAbsenceProved,
  mode,
  overwriteConfirmed,
  provisional,
}) {
  if (mode !== "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL") {
    return "NOT_APPLICABLE_NONINERT_MODE";
  }
  if (!overwriteConfirmed) return "RAW_BUFFER_OVERWRITE_UNCONFIRMED_WITHHELD";
  if (diagnosticCandidate) {
    if (!finalOutcomeAbsenceProved || !finalArtifactAbsenceProved) {
      return "DIAGNOSTIC_STDERR_PUBLICATION_OR_READBACK_FAILED";
    }
    return diagnosticStorageState === "FINAL_EXACT_DIAGNOSTIC"
      ? "NONEMPTY_UNCLASSIFIED_WITHHELD"
      : "DIAGNOSTIC_STDERR_PUBLICATION_OR_READBACK_FAILED";
  }
  if (!finalOutcomeAbsenceProved) return "NOT_RUN_ENTRY_OUTCOME_NOT_EXACTLY_ABSENT";
  if (!finalArtifactAbsenceProved) return "NOT_RUN_FINAL_ARTIFACT_ABSENCE_UNPROVED";
  if (
    !provisional.hostCaptureLifecycleProved ||
    provisional.stdoutShape === "UNAVAILABLE" ||
    provisional.stderrShape === "UNAVAILABLE"
  ) {
    return "NOT_RUN_HOST_OR_CAPTURE_LIFECYCLE_UNPROVED";
  }
  if (provisional.stdoutShape === "NONEMPTY") return "RAW_STDOUT_NONEMPTY_WITHHELD";
  if (provisional.stderrShape === "EMPTY") return "RAW_STDERR_EMPTY";
  if (provisional.stderrShape === "OVER_LIMIT") return "RAW_STDERR_OVER_LIMIT_WITHHELD";
  return provisional.classifierDisposition ?? "CLASSIFIER_FAILURE_WITHHELD";
}

async function runRule99PublicOfficialDocumentTextTransport(options) {
  if (!invocationGuard.consume()) throw refuse("TRANSPORT_INVOCATION_ALREADY_CONSUMED");
  const started = performance.now();
  const prespawnDeadline = started + PRESPAWN_DEADLINE_MS;
  const cancellationDeadline = started + HOST_CANCELLATION_MS;
  const terminationDeadline = started + TERMINATION_OBSERVATION_MS;
  const outerDeadline = started + OUTER_DEADLINE_MS;
  let observedPlatform;
  let observedArchitecture;
  try {
    observedPlatform = hostPlatform();
    observedArchitecture = hostArch();
  } catch (error) {
    throw preserveMarkedRefusal(error, "TRANSPORT_PLATFORM_ARCH_QUERY_FAILED");
  }
  if (observedPlatform !== "win32" || observedArchitecture !== "x64") {
    throw refuse("WINDOWS_X64_TRANSPORT_REQUIRED");
  }
  requireExactKeys(options, ["actionId", "attempt", "mode", "planPath", "planSha256"], "OPTIONS");
  const actionId = requireActionId(options.actionId);
  const attempt = requireAttempt(options.attempt);
  const mode = options.mode;
  if (!MODES.has(mode)) throw refuse("INVALID_MODE");
  const planSha256 = requireSha256(options.planSha256, "PLAN");
  if (new URL(import.meta.url).search !== "" || new URL(import.meta.url).hash !== "") {
    throw refuse("DECORATED_TRANSPORT_SOURCE_URL_REFUSED");
  }
  if (!equalPath(TRANSPORT_SOURCE, EXPECTED_TRANSPORT_SOURCE)) {
    throw refuse("TRANSPORT_SOURCE_PATH_MISMATCH");
  }
  await assertDirectExisting(PROJECT_ROOT, "directory", prespawnDeadline, "PROJECT_ROOT", true);
  const transport = await readBoundedFile(
    EXPECTED_TRANSPORT_SOURCE,
    MAX_TRANSPORT_BYTES,
    prespawnDeadline,
    "TRANSPORT_SOURCE",
  );
  const entry = await readBoundedFile(
    ENTRYPOINT,
    MAX_ENTRY_BYTES,
    prespawnDeadline,
    "ENTRYPOINT",
  );
  if (entry.size !== EXPECTED_ENTRYPOINT_BYTES || entry.sha256 !== EXPECTED_ENTRYPOINT_SHA256) {
    throw refuse("ENTRYPOINT_PIN_MISMATCH");
  }
  let fixture = Object.freeze({ bytes: Buffer.alloc(0), path: "", sha256: "NOT_APPLICABLE", size: 0 });
  if (mode === "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL") {
    fixture = await readBoundedFile(FIXTURE_PATH, MAX_FIXTURE_BYTES, prespawnDeadline, "FIXTURE");
    if (fixture.size !== EXPECTED_FIXTURE_BYTES || fixture.sha256 !== EXPECTED_FIXTURE_SHA256) {
      throw refuse("FIXTURE_PIN_MISMATCH");
    }
  }
  const config = MODES.get(mode);
  const expectedPlanPath = path.win32.join(
    PLANS_ROOT,
    config.slug,
    actionId,
    attempt,
    "action-plan.json",
  );
  if (options.planPath !== expectedPlanPath) throw refuse("PLAN_PATH_OPTION_MISMATCH");
  const planIdentity = await readBoundedFile(
    expectedPlanPath,
    MAX_PLAN_BYTES,
    prespawnDeadline,
    "PLAN",
  );
  if (planIdentity.sha256 !== planSha256) throw refuse("PLAN_SHA256_MISMATCH");
  const plan = parseCanonicalRecord(planIdentity, "PLAN", prespawnDeadline);
  let paths;
  try {
    paths = validatePlan(plan, { actionId, attempt, mode }, { entry, fixture, transport });
  } catch (error) {
    throw preserveMarkedRefusal(error, "PLAN_VALIDATION_FAILED");
  }
  const sourceIdentifierSha256 = upperSha256(
    Buffer.from(plan.canonical_uri, "utf8"),
    prespawnDeadline,
    "PREFLIGHT_SOURCE_IDENTIFIER",
  );
  const prespawnAbsentPlanKeys = [
    "stdout_capture_path", "stdout_capture_pending_path", "stderr_capture_path",
    "stderr_capture_pending_path", "evidence_path", "evidence_pending_path",
    "intent_path", "intent_pending_path", "outcome_path", "outcome_pending_path",
    "terminal_path", "terminal_pending_path",
  ];
  if (paths.diagnosticEnabled) {
    prespawnAbsentPlanKeys.push(
      "diagnostic_stderr_path",
      "diagnostic_stderr_pending_path",
    );
  }
  for (const key of prespawnAbsentPlanKeys) {
    await proveAbsent(plan[key], prespawnDeadline, key.toUpperCase());
  }
  await createActionDirectories(paths, mode, actionId, attempt, prespawnDeadline);

  let child = null;
  let spawnObserved = false;
  let spawnError = null;
  let exitOutcome = null;
  let closeOutcome = null;
  let closeObservedAt = null;
  let stdoutResult = null;
  let stderrResult = null;
  let lifecycleFailure = null;
  let cancellationRequested = false;
  let cancellationAccepted = false;
  deadline(prespawnDeadline, "CHILD_ENVIRONMENT_PREFLIGHT_BEFORE");
  const childEnvironmentPairs = Object.freeze([
    Object.freeze(["MRIE_RULE99_STAGEA_ACTION_ID", actionId]),
    Object.freeze(["MRIE_RULE99_STAGEA_ATTEMPT", attempt]),
    Object.freeze(["MRIE_RULE99_STAGEA_ENTRY_PATH", ENTRYPOINT]),
    Object.freeze(["MRIE_RULE99_STAGEA_ENTRY_SHA256", entry.sha256]),
    Object.freeze(["MRIE_RULE99_STAGEA_MODE", mode]),
    Object.freeze(["MRIE_RULE99_STAGEA_PLAN_PATH", expectedPlanPath]),
    Object.freeze(["MRIE_RULE99_STAGEA_PLAN_SHA256", planSha256]),
    Object.freeze(["MRIE_RULE99_STAGEA_TRANSPORT_PATH", EXPECTED_TRANSPORT_SOURCE]),
    Object.freeze(["MRIE_RULE99_STAGEA_TRANSPORT_SHA256", transport.sha256]),
    Object.freeze(["Path", ""]),
    Object.freeze(["PATHEXT", ""]),
    Object.freeze(["PSExecutionPolicyPreference", "Bypass"]),
    Object.freeze(["PSModulePath", ""]),
    Object.freeze(["SystemDrive", "C:"]),
    Object.freeze(["SystemRoot", "C:\\Windows"]),
    Object.freeze(["TEMP", paths.tempRoot]),
    Object.freeze(["TMP", paths.tempRoot]),
  ]);
  if (childEnvironmentPairs.length !== EXPECTED_ENVIRONMENT_NAMES.length) {
    throw refuse("CHILD_ENVIRONMENT_PAIR_COUNT_MISMATCH");
  }
  const observedEnvironmentNames = new Set();
  for (let index = 0; index < childEnvironmentPairs.length; index += 1) {
    const pair = childEnvironmentPairs[index];
    if (!Array.isArray(pair) || !Object.isFrozen(pair) || pair.length !== 2) {
      throw refuse("CHILD_ENVIRONMENT_PAIR_INVALID");
    }
    const [name, value] = pair;
    if (typeof name !== "string" || typeof value !== "string") {
      throw refuse("CHILD_ENVIRONMENT_PAIR_INVALID");
    }
    const normalizedName = name.toUpperCase();
    if (normalizedName !== EXPECTED_ENVIRONMENT_NAMES[index]) {
      throw refuse("CHILD_ENVIRONMENT_PAIR_ORDER_MISMATCH");
    }
    if (observedEnvironmentNames.has(normalizedName)) {
      throw refuse("CHILD_ENVIRONMENT_PAIR_DUPLICATE");
    }
    observedEnvironmentNames.add(normalizedName);
  }
  for (const name of LITERAL_EMPTY_ENVIRONMENT_NAMES) {
    const index = EXPECTED_ENVIRONMENT_NAMES.indexOf(name);
    if (index < 0 || childEnvironmentPairs[index][1] !== "") {
      throw refuse("CHILD_ENVIRONMENT_LITERAL_EMPTY_MISMATCH");
    }
  }
  const childEnvironment = Object.create(null);
  for (const [name, value] of childEnvironmentPairs) {
    Object.defineProperty(childEnvironment, name, {
      configurable: false,
      enumerable: true,
      value,
      writable: false,
    });
  }
  const environment = Object.freeze(childEnvironment);
  if (Object.getPrototypeOf(environment) !== null || Object.keys(environment).length !== 17) {
    throw refuse("CHILD_ENVIRONMENT_OBJECT_MISMATCH");
  }
  for (const name of LITERAL_EMPTY_ENVIRONMENT_NAMES) {
    if (!Object.hasOwn(environment, name) || environment[name] !== "") {
      throw refuse("CHILD_ENVIRONMENT_LITERAL_EMPTY_MISMATCH");
    }
  }
  deadline(prespawnDeadline, "CHILD_ENVIRONMENT_PREFLIGHT_AFTER");
  const argumentsVector = Object.freeze([
    "-NoLogo", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File",
    ENTRYPOINT, "-Mode", mode, "-ActionId", actionId, "-Attempt", attempt,
    "-PlanSha256", planSha256,
  ]);

  const binding = Object.freeze({
    actionId,
    attempt,
    bodyByteLimit: plan.body_byte_limit,
    canonicalUri: plan.canonical_uri,
    diagnosticEnabled: paths.diagnosticEnabled,
    diagnosticStderrByteLimit: paths.diagnosticEnabled
      ? plan.diagnostic_stderr_byte_limit
      : 0,
    diagnosticStderrPath: paths.diagnosticEnabled ? plan.diagnostic_stderr_path : "",
    diagnosticStderrPendingPath: paths.diagnosticEnabled
      ? plan.diagnostic_stderr_pending_path
      : "",
    entrySha256: entry.sha256,
    entryPublicationDeadlineSeconds: plan.entry_publication_deadline_seconds,
    entryWorkDeadlineSeconds: plan.entry_work_deadline_seconds,
    evidencePath: plan.evidence_path,
    evidencePendingPath: plan.evidence_pending_path,
    expectedMediaType: plan.expected_media_type,
    fixtureSha256: fixture.sha256,
    freshnessNotAfter: plan.freshness_not_after_utc,
    freshnessNotBefore: plan.freshness_not_before_utc,
    hostCancellationDeadlineSeconds: plan.host_cancellation_deadline_seconds,
    hostTerminationDeadlineSeconds: plan.host_termination_deadline_seconds,
    intentPath: plan.intent_path,
    intentPendingPath: plan.intent_pending_path,
    mode,
    outerDeadlineSeconds: plan.outer_deadline_seconds,
    planSha256,
    productLabel: plan.product_label,
    providerLabel: plan.provider_label,
    preflightDeadlineSeconds: plan.preflight_deadline_seconds,
    returnedTextSchema: plan.returned_text_schema,
    sourceIdentifierSha256,
    terminalSchema: paths.terminalSchema,
    transportSha256: transport.sha256,
  });

  let killTimer = null;
  let captureConsumers = null;
  let capturePromises = null;
  let captureSettlement = null;
  let exited = null;
  let closed = null;
  let cancel = () => {};
  let preDiagnosticOverwriteConfirmed = true;
  const eraseCaptureConsumers = () => {
    if (captureConsumers === null) return true;
    let confirmed = true;
    for (const consumer of captureConsumers) {
      try {
        if (consumer.erase() !== true) confirmed = false;
      } catch {
        confirmed = false;
      }
    }
    preDiagnosticOverwriteConfirmed = preDiagnosticOverwriteConfirmed && confirmed;
    return confirmed;
  };
  const eraseCaptureConsumersThroughSettlement = () => {
    eraseCaptureConsumers();
    preDiagnosticOverwriteConfirmed = false;
    if (capturePromises === null) return;
    void Promise.allSettled(capturePromises).then((settled) => {
      for (const result of settled) {
        if (result.status === "fulfilled") zeroRawCapture(result.value);
      }
    });
  };
  try {
    deadline(prespawnDeadline, "SPAWN_IMMEDIATELY_BEFORE");
    child = spawn(POWERSHELL_HOST, argumentsVector, {
      cwd: PROJECT_ROOT,
      env: environment,
      shell: false,
      stdio: ["ignore", "pipe", "pipe"],
      windowsHide: true,
    });
    child.once("spawn", () => {
      spawnObserved = true;
    });
    let resolveExit;
    exited = new Promise((resolve) => {
      resolveExit = resolve;
      child.once("exit", (code, signal) => {
        exitOutcome = Object.freeze({ code, signal });
        resolve(exitOutcome);
      });
    });
    child.once("error", (error) => {
      spawnError = error;
      resolveExit(null);
    });
    closed = new Promise((resolve) => {
      child.once("close", (code, signal) => {
        closeObservedAt = performance.now();
        closeOutcome = Object.freeze({ code, signal });
        resolve(closeOutcome);
      });
    });
    cancel = (repeat = false) => {
      if ((!repeat && cancellationRequested) || closeOutcome !== null) return;
      cancellationRequested = true;
      try {
        cancellationAccepted = child.kill() || cancellationAccepted;
      } catch {}
    };
    captureConsumers = [
      createCaptureConsumer(child.stdout, MAX_CAPTURE_BYTES, cancel, outerDeadline, "STDOUT"),
      createCaptureConsumer(child.stderr, MAX_CAPTURE_BYTES, cancel, outerDeadline, "STDERR"),
    ];
    capturePromises = captureConsumers.map((consumer) => consumer.promise);
    killTimer = setTimeout(cancel, Math.max(0, cancellationDeadline - performance.now()));
    deadline(prespawnDeadline, "SPAWN_IMMEDIATELY_AFTER");
  } catch (error) {
    lifecycleFailure = error;
    cancel();
  }

  if (child !== null) {
    let observedClose = await settleBy(closed, terminationDeadline);
    if (observedClose === null) {
      cancel(true);
      observedClose = await settleBy(closed, outerDeadline);
    }
    if (killTimer !== null) clearTimeout(killTimer);
    if (
      observedClose === null ||
      closeObservedAt === null ||
      closeObservedAt >= outerDeadline
    ) {
      eraseCaptureConsumersThroughSettlement();
      throw refuse("HOST_TERMINATION_UNOBSERVED_ACTION_REMAINS_OPEN");
    }
    if (lifecycleFailure === null && closeObservedAt >= cancellationDeadline) {
      lifecycleFailure = refuse("HOST_CANCELLATION_DEADLINE_EXCEEDED");
    }
    await settleBy(exited, outerDeadline);
    try {
      captureSettlement = capturePromises === null
        ? null
        : await settleBy(Promise.all(capturePromises), outerDeadline);
    } catch (error) {
      eraseCaptureConsumersThroughSettlement();
      lifecycleFailure ??= refuse(
        normalizedFailureCode(error, "CAPTURE_SETTLEMENT_FAILED"),
      );
    }
    if (captureSettlement === null) {
      eraseCaptureConsumersThroughSettlement();
      lifecycleFailure ??= refuse("CAPTURE_SETTLEMENT_UNOBSERVED");
      stdoutResult = {
        bounded: false, bytes: null, closed: false, ended: false,
        error: lifecycleFailure,
      };
      stderrResult = {
        bounded: false, bytes: null, closed: false, ended: false,
        error: lifecycleFailure,
      };
    } else {
      [stdoutResult, stderrResult] = captureSettlement;
    }
    if (lifecycleFailure === null && spawnError !== null) {
      lifecycleFailure = refuse(
        spawnObserved ? "HOST_PROCESS_ERROR_AFTER_START" : "HOST_PROCESS_CREATION_FAILED",
      );
    }
    if (
      lifecycleFailure === null &&
      ((!spawnObserved && spawnError === null) ||
        exitOutcome === null ||
        exitOutcome.code !== closeOutcome.code ||
        exitOutcome.signal !== closeOutcome.signal)
    ) {
      lifecycleFailure = refuse("HOST_EXIT_CLOSE_PROOF_FAILED");
    }
    if (lifecycleFailure === null && !rawCaptureTupleIsSafe(stdoutResult, stderrResult)) {
      lifecycleFailure = refuse("HOST_CAPTURE_UNSAFE_OR_UNCLASSIFIED");
    }
    if (lifecycleFailure === null && cancellationRequested) {
      lifecycleFailure = refuse(
        cancellationAccepted ? "HOST_CANCELLATION_REQUIRED" : "HOST_CANCELLATION_UNCONFIRMED",
      );
    }
  } else {
    stdoutResult = {
      bounded: true, bytes: Buffer.alloc(0), closed: true, ended: true, error: null,
    };
    stderrResult = {
      bounded: true, bytes: Buffer.alloc(0), closed: true, ended: true, error: null,
    };
    lifecycleFailure = refuse("HOST_PROCESS_CREATION_FAILED");
  }

  let provisionalPreOutcomeDiagnostic = unavailableProvisionalPreOutcomeDiagnostic();
  let rawCaptureOverwrite = Object.freeze({
    confirmed: false,
    stderrConfirmed: false,
    stdoutConfirmed: false,
  });
  try {
    provisionalPreOutcomeDiagnostic = deriveProvisionalPreOutcomeDiagnostic({
      cancellationAccepted,
      cancellationRequested,
      closeObservedAt,
      closeOutcome,
      exitOutcome,
      lifecycleFailure,
      mode,
      outerDeadline,
      spawnError,
      spawnObserved,
      stderrResult,
      stdoutResult,
      terminationDeadline,
    });
  } catch {
    provisionalPreOutcomeDiagnostic = unavailableProvisionalPreOutcomeDiagnostic();
  }
  const rule173DiagnosticCandidate = Boolean(
    binding.diagnosticEnabled &&
    lifecycleFailure === null &&
    provisionalPreOutcomeDiagnostic.hostCaptureLifecycleProved &&
    provisionalPreOutcomeDiagnostic.rawSafe &&
    provisionalPreOutcomeDiagnostic.stdoutShape === "EMPTY" &&
    provisionalPreOutcomeDiagnostic.stderrShape === "ELIGIBLE_1_TO_32768" &&
    provisionalPreOutcomeDiagnostic.classifierDisposition ===
      "NONEMPTY_UNCLASSIFIED_WITHHELD" &&
    Buffer.isBuffer(stderrResult?.bytes)
  );
  let diagnosticFailure = null;
  let diagnosticInventory = null;
  if (rule173DiagnosticCandidate) {
    try {
      const diagnosticAttempt = attemptRule173DiagnosticSync({
        deadlineAt: outerDeadline,
        plan,
        rawStderr: stderrResult.bytes,
      });
      diagnosticFailure = diagnosticAttempt.failure;
      diagnosticInventory = diagnosticAttempt.inventory;
    } catch (error) {
      diagnosticFailure = preserveMarkedRefusal(
        error,
        "DIAGNOSTIC_STDERR_PUBLICATION_OR_READBACK_FAILED",
      );
      try {
        const emergencyInventory = inventorySensitiveDiagnosticSync({
          deadlineAt: outerDeadline,
          expectedSha256: null,
          expectedSize: null,
          finalPath: plan.diagnostic_stderr_path,
          maximum: plan.diagnostic_stderr_byte_limit,
          pendingPath: plan.diagnostic_stderr_pending_path,
          publicationSucceeded: false,
        });
        diagnosticInventory = emergencyInventory.inventory;
      } catch {
        diagnosticInventory = diagnosticInventoryRecord(
          "LOCATION_OR_ABSENCE_UNPROVED_FAILURE_MATERIAL",
          "UNPROVED",
          0,
          "UNPROVED",
        );
      }
    } finally {
      rawCaptureOverwrite = zeroRawCaptures(stdoutResult, stderrResult);
    }
  } else {
    rawCaptureOverwrite = zeroRawCaptures(stdoutResult, stderrResult);
    if (binding.diagnosticEnabled) {
      try {
        const noncandidateInventory = inventorySensitiveDiagnosticSync({
          deadlineAt: outerDeadline,
          expectedSha256: null,
          expectedSize: null,
          finalPath: plan.diagnostic_stderr_path,
          maximum: plan.diagnostic_stderr_byte_limit,
          pendingPath: plan.diagnostic_stderr_pending_path,
          publicationSucceeded: false,
        });
        diagnosticInventory = noncandidateInventory.inventory;
        if (noncandidateInventory.inventoryFailure !== null) {
          diagnosticFailure = preserveMarkedRefusal(
            noncandidateInventory.inventoryFailure,
            "DIAGNOSTIC_STDERR_PUBLICATION_OR_READBACK_FAILED",
          );
        } else if (
          diagnosticInventory.storageState !== "ABSENCE_PROVED_NO_RAW_LEAF"
        ) {
          diagnosticFailure = refuse("DIAGNOSTIC_STDERR_PUBLICATION_OR_READBACK_FAILED");
        }
      } catch (error) {
        diagnosticFailure = preserveMarkedRefusal(
          error,
          "DIAGNOSTIC_STDERR_PUBLICATION_OR_READBACK_FAILED",
        );
        diagnosticInventory = diagnosticInventoryRecord(
          "LOCATION_OR_ABSENCE_UNPROVED_FAILURE_MATERIAL",
          "UNPROVED",
          0,
          "UNPROVED",
        );
      }
    }
  }
  if (binding.diagnosticEnabled && diagnosticInventory === null) {
    diagnosticInventory = diagnosticInventoryRecord(
      "LOCATION_OR_ABSENCE_UNPROVED_FAILURE_MATERIAL",
      "UNPROVED",
      0,
      "UNPROVED",
    );
    diagnosticFailure ??= refuse("DIAGNOSTIC_STDERR_PUBLICATION_OR_READBACK_FAILED");
  }
  {
    stdoutResult = null;
    stderrResult = null;
    captureSettlement = null;
    capturePromises = null;
    captureConsumers = null;
  }
  const allRawCaptureOverwriteConfirmed =
    preDiagnosticOverwriteConfirmed && rawCaptureOverwrite.confirmed;
  const rawChildCaptureOverwriteDisposition = !allRawCaptureOverwriteConfirmed
    ? "OVERWRITE_UNCONFIRMED_DIAGNOSTIC_WITHHELD"
    : (rule173DiagnosticCandidate
      ? (diagnosticInventory.storageState === "FINAL_EXACT_DIAGNOSTIC"
        ? "TRANSPORT_OWNED_CAPTURE_BUFFERS_FILLED_ZERO_AND_VERIFIED_AFTER_RULE173_DIAGNOSTIC_PERSISTENCE"
        : "TRANSPORT_OWNED_CAPTURE_BUFFERS_FILLED_ZERO_AND_VERIFIED_AFTER_RULE173_DIAGNOSTIC_ATTEMPT")
      : (provisionalPreOutcomeDiagnostic.rawSafe
        ? "TRANSPORT_OWNED_BUFFERS_FILLED_ZERO_AND_VERIFIED_BEFORE_PERSISTENCE"
        : "NO_SAFE_RAW_BUFFERS_AVAILABLE"));
  const rawOverwriteFailure =
    mode === "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL" && !allRawCaptureOverwriteConfirmed
      ? refuse("RAW_BUFFER_OVERWRITE_UNCONFIRMED")
      : null;

  let postChildFailure = null;
  const preservePostChildFailure = (error, fallback) => {
    if (postChildFailure === null) {
      postChildFailure = refuse(normalizedFailureCode(error, fallback));
    }
  };
  let outcomeValidationDisposition = "OUTCOME_RECORD_MISSING_OR_INVALID";
  for (const [pendingPath, label] of [
    [plan.intent_pending_path, "INTENT_PENDING_TERMINALIZATION"],
    [plan.evidence_pending_path, "EVIDENCE_PENDING_TERMINALIZATION"],
    [plan.outcome_pending_path, "OUTCOME_PENDING_TERMINALIZATION"],
  ]) {
    try {
      await proveAbsent(pendingPath, outerDeadline, label);
    } catch (error) {
      preservePostChildFailure(error, "ENTRY_PENDING_ARTIFACT_REMAINS");
      outcomeValidationDisposition = "OUTCOME_OR_ARTIFACT_VALIDATION_FAILED";
    }
  }

  let outcomeIdentity = absentIdentity();
  let outcomeInitialReadProved = false;
  let outcomeInitiallyExactlyAbsent = false;
  let validatedOutcome = null;
  let artifacts = Object.freeze({ evidence: absentIdentity(), intent: absentIdentity() });
  let outcomeFailure = null;
  let requiresUnverifiedArtifactRead = false;
  try {
    outcomeIdentity = await readOptionalKnownFile(
      plan.outcome_path,
      MAX_OUTCOME_BYTES,
      outerDeadline,
      "ENTRY_OUTCOME_FINAL",
    );
    outcomeInitialReadProved = true;
    outcomeInitiallyExactlyAbsent = identityIsExactlyAbsent(outcomeIdentity);
  } catch (error) {
    outcomeFailure = error;
    preservePostChildFailure(error, "ENTRY_OUTCOME_READBACK_FAILED");
    if (outcomeValidationDisposition !== "OUTCOME_OR_ARTIFACT_VALIDATION_FAILED") {
      outcomeValidationDisposition = "OUTCOME_RECORD_MISSING_OR_INVALID";
    }
    requiresUnverifiedArtifactRead = true;
  }
  if (!requiresUnverifiedArtifactRead) {
    try {
      if (outcomeIdentity.size === 0) throw refuse("ENTRY_OUTCOME_MISSING");
      const outcomeRecord = parseCanonicalRecord(outcomeIdentity, "ENTRY_OUTCOME", outerDeadline);
      const exitCode = closeOutcome?.code;
      validatedOutcome = validateEntryOutcome(outcomeRecord, binding, exitCode);
      artifacts = await readOutcomeArtifacts(validatedOutcome, binding, outerDeadline);
      if (outcomeValidationDisposition !== "OUTCOME_OR_ARTIFACT_VALIDATION_FAILED") {
        outcomeValidationDisposition = "OUTCOME_RECORD_VALIDATED";
      }
    } catch (error) {
      outcomeFailure = error;
      preservePostChildFailure(error, "ENTRY_OUTCOME_OR_ARTIFACT_VALIDATION_FAILED");
      outcomeValidationDisposition = "OUTCOME_OR_ARTIFACT_VALIDATION_FAILED";
      requiresUnverifiedArtifactRead = true;
    }
  }
  if (requiresUnverifiedArtifactRead) {
    let unverifiedEvidence = absentIdentity();
    let unverifiedIntent = absentIdentity();
    try {
      unverifiedEvidence = await readOptionalKnownFile(
        plan.evidence_path,
        plan.body_byte_limit,
        outerDeadline,
        "UNVERIFIED_EVIDENCE_FINAL",
      );
    } catch (error) {
      if (outcomeFailure === null) outcomeFailure = error;
      preservePostChildFailure(error, "ENTRY_EVIDENCE_READBACK_FAILED");
    }
    try {
      unverifiedIntent = await readOptionalKnownFile(
        plan.intent_path,
        MAX_OUTCOME_BYTES,
        outerDeadline,
        "UNVERIFIED_INTENT_FINAL",
      );
    } catch (error) {
      if (outcomeFailure === null) outcomeFailure = error;
      preservePostChildFailure(error, "ENTRY_INTENT_READBACK_FAILED");
    }
    artifacts = Object.freeze({ evidence: unverifiedEvidence, intent: unverifiedIntent });
  }

  let implementationFailure = null;
  try {
    const finalPlan = await readBoundedFile(
      expectedPlanPath,
      MAX_PLAN_BYTES,
      outerDeadline,
      "PLAN_FINAL_IDENTITY",
    );
    const finalEntry = await readBoundedFile(
      ENTRYPOINT,
      MAX_ENTRY_BYTES,
      outerDeadline,
      "ENTRYPOINT_FINAL_IDENTITY",
    );
    const finalTransport = await readBoundedFile(
      EXPECTED_TRANSPORT_SOURCE,
      MAX_TRANSPORT_BYTES,
      outerDeadline,
      "TRANSPORT_FINAL_IDENTITY",
    );
    if (
      finalPlan.size !== planIdentity.size || finalPlan.sha256 !== planIdentity.sha256 ||
      finalEntry.size !== entry.size || finalEntry.sha256 !== entry.sha256 ||
      finalTransport.size !== transport.size || finalTransport.sha256 !== transport.sha256
    ) {
      throw refuse("IMPLEMENTATION_OR_PLAN_IDENTITY_DRIFT");
    }
    if (mode === "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL") {
      const finalFixture = await readBoundedFile(
        FIXTURE_PATH,
        MAX_FIXTURE_BYTES,
        outerDeadline,
        "FIXTURE_FINAL_IDENTITY",
      );
      if (finalFixture.size !== fixture.size || finalFixture.sha256 !== fixture.sha256) {
        throw refuse("FIXTURE_IDENTITY_DRIFT");
      }
    }
  } catch (error) {
    implementationFailure = error;
    preservePostChildFailure(error, "IMPLEMENTATION_OR_PLAN_FINAL_RECHECK_FAILED");
  }

  let finalRelatedPendingAbsenceProved = true;
  for (const [pendingPath, label] of [
    [plan.intent_pending_path, "INTENT_PENDING_TERMINAL_RECHECK"],
    [plan.evidence_pending_path, "EVIDENCE_PENDING_TERMINAL_RECHECK"],
    [plan.outcome_pending_path, "OUTCOME_PENDING_TERMINAL_RECHECK"],
  ]) {
    try {
      await proveAbsent(pendingPath, outerDeadline, label);
    } catch (error) {
      finalRelatedPendingAbsenceProved = false;
      preservePostChildFailure(error, "ENTRY_ARTIFACT_PENDING_FINAL_RECHECK_FAILED");
      outcomeValidationDisposition = "OUTCOME_OR_ARTIFACT_FINAL_RECHECK_FAILED";
    }
  }
  let finalIntentIdentity = artifacts.intent;
  let finalEvidenceIdentity = artifacts.evidence;
  let finalIntentAbsenceProved = false;
  let finalEvidenceAbsenceProved = false;
  let finalOutcomeAbsenceProved = false;
  try {
    await reverifyKnownIdentity(
      plan.intent_path,
      finalIntentIdentity,
      MAX_OUTCOME_BYTES,
      outerDeadline,
      "INTENT_TERMINAL_RECHECK",
    );
    finalIntentAbsenceProved = identityIsExactlyAbsent(finalIntentIdentity);
  } catch (error) {
    preservePostChildFailure(error, "ENTRY_INTENT_FINAL_RECHECK_FAILED");
    finalIntentIdentity = absentIdentity();
    outcomeValidationDisposition = "OUTCOME_OR_ARTIFACT_FINAL_RECHECK_FAILED";
  }
  try {
    await reverifyKnownIdentity(
      plan.evidence_path,
      finalEvidenceIdentity,
      plan.body_byte_limit,
      outerDeadline,
      "EVIDENCE_TERMINAL_RECHECK",
    );
    finalEvidenceAbsenceProved = identityIsExactlyAbsent(finalEvidenceIdentity);
  } catch (error) {
    preservePostChildFailure(error, "ENTRY_EVIDENCE_FINAL_RECHECK_FAILED");
    finalEvidenceIdentity = absentIdentity();
    outcomeValidationDisposition = "OUTCOME_OR_ARTIFACT_FINAL_RECHECK_FAILED";
  }
  try {
    await reverifyKnownIdentity(
      plan.outcome_path,
      outcomeIdentity,
      MAX_OUTCOME_BYTES,
      outerDeadline,
      "OUTCOME_TERMINAL_RECHECK",
    );
    finalOutcomeAbsenceProved = Boolean(
      outcomeInitialReadProved &&
      outcomeInitiallyExactlyAbsent &&
      identityIsExactlyAbsent(outcomeIdentity)
    );
  } catch (error) {
    preservePostChildFailure(error, "ENTRY_OUTCOME_FINAL_RECHECK_FAILED");
    outcomeIdentity = absentIdentity();
    outcomeValidationDisposition = "OUTCOME_OR_ARTIFACT_FINAL_RECHECK_FAILED";
  }
  artifacts = Object.freeze({ evidence: finalEvidenceIdentity, intent: finalIntentIdentity });
  const finalArtifactAbsenceProved = Boolean(
    finalRelatedPendingAbsenceProved &&
    finalIntentAbsenceProved &&
    finalEvidenceAbsenceProved
  );
  const preoutcomeDiagnosticDisposition = selectPreOutcomeDiagnosticDisposition({
    diagnosticCandidate: rule173DiagnosticCandidate,
    diagnosticStorageState: diagnosticInventory?.storageState ?? null,
    finalArtifactAbsenceProved,
    finalOutcomeAbsenceProved,
    mode,
    overwriteConfirmed: allRawCaptureOverwriteConfirmed,
    provisional: provisionalPreOutcomeDiagnostic,
  });

  const rawSafe = provisionalPreOutcomeDiagnostic.rawSafe;
  const rawRefusalCode = provisionalPreOutcomeDiagnostic.rawRefusalCode;
  let success = false;
  let refusalCode = "TRANSPORT_INTERNAL_REFUSAL";
  let normalizedStdout = Buffer.alloc(0);
  let normalizedStderr = null;
  if (
    lifecycleFailure === null &&
    diagnosticFailure === null &&
    postChildFailure === null &&
    outcomeFailure === null &&
    implementationFailure === null &&
    rawOverwriteFailure === null &&
    validatedOutcome?.success === true &&
    rawSafe &&
    provisionalPreOutcomeDiagnostic.successCaptureExact
  ) {
    success = true;
    normalizedStdout = Buffer.from("STAGE_A_ENTRY_COMPLETE", "ascii");
    normalizedStderr = Buffer.alloc(0);
    refusalCode = "NONE";
  } else if (
    lifecycleFailure === null &&
    diagnosticFailure === null &&
    postChildFailure === null &&
    outcomeFailure === null &&
    implementationFailure === null &&
    rawOverwriteFailure === null &&
    validatedOutcome?.success === false &&
    rawSafe &&
    provisionalPreOutcomeDiagnostic.stdoutShape === "EMPTY" &&
    rawRefusalCode === validatedOutcome.record.refusal_code
  ) {
    refusalCode = validatedOutcome.record.refusal_code;
    normalizedStderr = Buffer.from(refusalCode, "ascii");
  } else {
    const failure = lifecycleFailure ?? diagnosticFailure ?? rawOverwriteFailure ??
      postChildFailure ?? outcomeFailure ??
      implementationFailure ??
      refuse("ENTRY_OUTCOME_OR_CAPTURE_CROSSBINDING_FAILED");
    refusalCode = normalizedFailureCode(
      failure,
      "ENTRY_OUTCOME_OR_CAPTURE_CROSSBINDING_FAILED",
    );
    normalizedStderr = Buffer.from(refusalCode, "ascii");
  }
  let normalizedPrimaryEstablished = !success;
  const registerTerminalizationFailure = (error, fallback) => {
    preservePostChildFailure(error, fallback);
    if (!normalizedPrimaryEstablished) {
      const failure = lifecycleFailure ?? diagnosticFailure ?? rawOverwriteFailure ??
        postChildFailure ?? outcomeFailure ??
        implementationFailure ?? refuse(fallback);
      refusalCode = normalizedFailureCode(failure, fallback);
      normalizedPrimaryEstablished = true;
    }
    success = false;
  };
  let stdout = absentIdentity();
  let stderr = absentIdentity();
  try {
    stdout = await publishCreateOnceBytes(
      plan.stdout_capture_pending_path,
      plan.stdout_capture_path,
      normalizedStdout,
      MAX_CAPTURE_BYTES,
      outerDeadline,
      "NORMALIZED_STDOUT",
      true,
    );
  } catch (error) {
    registerTerminalizationFailure(error, "NORMALIZED_STDOUT_PUBLICATION_OR_READBACK_FAILED");
    normalizedStderr = Buffer.from(refusalCode, "ascii");
  }
  try {
    stderr = await publishCreateOnceBytes(
      plan.stderr_capture_pending_path,
      plan.stderr_capture_path,
      normalizedStderr,
      MAX_CAPTURE_BYTES,
      outerDeadline,
      "NORMALIZED_STDERR",
      true,
    );
  } catch (error) {
    registerTerminalizationFailure(error, "NORMALIZED_STDERR_PUBLICATION_OR_READBACK_FAILED");
  }

  for (const [pendingPath, label] of [
    [plan.stdout_capture_pending_path, "STDOUT_PENDING_TERMINAL_RECHECK"],
    [plan.stderr_capture_pending_path, "STDERR_PENDING_TERMINAL_RECHECK"],
  ]) {
    try {
      await proveAbsent(pendingPath, outerDeadline, label);
    } catch (error) {
      registerTerminalizationFailure(error, "ARTIFACT_PENDING_FINAL_RECHECK_FAILED");
    }
  }
  try {
    await reverifyKnownIdentity(
      plan.stdout_capture_path,
      stdout,
      MAX_CAPTURE_BYTES,
      outerDeadline,
      "STDOUT_TERMINAL_RECHECK",
    );
  } catch (error) {
    registerTerminalizationFailure(error, "STDOUT_FINAL_RECHECK_FAILED");
    stdout = absentIdentity();
  }
  try {
    await reverifyKnownIdentity(
      plan.stderr_capture_path,
      stderr,
      MAX_CAPTURE_BYTES,
      outerDeadline,
      "STDERR_TERMINAL_RECHECK",
    );
  } catch (error) {
    registerTerminalizationFailure(error, "STDERR_FINAL_RECHECK_FAILED");
    stderr = absentIdentity();
  }

  const terminalOutcome = validatedOutcome?.record ?? syntheticRefusalOutcome(
    mode,
    spawnObserved || (child !== null && spawnError === null),
  );
  const terminal = buildTerminalRecord(binding, {
    cleanupDisposition: rawOverwriteFailure === null
      ? terminalOutcome.cleanup_disposition
      : "CLEANUP_FAILURE",
    entryExitCode: Number.isSafeInteger(closeOutcome?.code) ? closeOutcome.code : -1,
    entryStatus: validatedOutcome?.record.entry_status ?? "ENTRY_OUTCOME_UNAVAILABLE",
    diagnosticInventory,
    evidence: artifacts.evidence,
    hostCancellationAccepted: cancellationAccepted,
    hostCancellationRequested: cancellationRequested,
    hostCloseObserved: closeOutcome !== null,
    hostExitObserved: exitOutcome !== null,
    hostSignal: typeof closeOutcome?.signal === "string" ? closeOutcome.signal : "NONE",
    hostSpawnObserved: spawnObserved,
    hostTerminationDisposition: child === null
      ? "PROCESS_CREATION_THROWN_BEFORE_CHILD_OBJECT"
      : (!spawnObserved && spawnError !== null
        ? "PROCESS_CREATION_ERROR_CLOSE_OBSERVED"
        : (closeObservedAt !== null && closeObservedAt < terminationDeadline
          ? "CLOSE_OBSERVED_BY_TERMINATION_DEADLINE"
          : "CLOSE_OBSERVED_AFTER_TERMINATION_DEADLINE_BEFORE_OUTER_DEADLINE")),
    intent: artifacts.intent,
    outcome: terminalOutcome,
    outcomeIdentity,
    outcomeValidationDisposition,
    preoutcomeDiagnosticDisposition,
    rawChildCaptureOverwriteDisposition,
    refusalCode,
    sourceIdentifierSha256: binding.sourceIdentifierSha256,
    stderr,
    stdout,
    success,
  });
  let terminalIdentity;
  try {
    let terminalCanonicalFailure = null;
    let terminalBytes = null;
    try {
      deadline(outerDeadline, "TERMINAL_CANONICALIZE_IMMEDIATELY_BEFORE");
    } catch (error) {
      terminalCanonicalFailure = error;
    }
    if (terminalCanonicalFailure === null) {
      try {
        terminalBytes = canonicalRecordBytes(terminal);
      } catch (error) {
        terminalCanonicalFailure = error;
      }
    }
    try {
      deadline(outerDeadline, "TERMINAL_CANONICALIZE_IMMEDIATELY_AFTER");
    } catch (error) {
      if (terminalCanonicalFailure === null) terminalCanonicalFailure = error;
    }
    if (terminalCanonicalFailure !== null) throw terminalCanonicalFailure;
    terminalIdentity = await publishCreateOnceBytes(
      plan.terminal_pending_path,
      plan.terminal_path,
      terminalBytes,
      MAX_TERMINAL_BYTES,
      outerDeadline,
      "TERMINAL",
    );
  } catch {
    throw refuse("TERMINAL_PUBLICATION_OR_READBACK_FAILED");
  }

  try {
    const callerTerminalIdentity = await readBoundedFile(
      plan.terminal_path,
      MAX_TERMINAL_BYTES,
      outerDeadline,
      "CALLER_TERMINAL_FINAL_READBACK",
    );
    if (
      callerTerminalIdentity.size !== terminalIdentity.size ||
      callerTerminalIdentity.sha256 !== terminalIdentity.sha256
    ) {
      throw refuse("CALLER_TERMINAL_IDENTITY_MISMATCH");
    }
    const callerTerminalRecord = parseCanonicalRecord(
      callerTerminalIdentity,
      "CALLER_TERMINAL",
      outerDeadline,
    );
    validateCallerTerminalRecord(
      callerTerminalRecord,
      terminal,
      binding,
      diagnosticInventory,
    );
    if (binding.diagnosticEnabled) {
      validateCallerDiagnosticInventorySync(
        callerTerminalRecord,
        binding,
        plan,
        outerDeadline,
      );
    }
  } catch {
    throw refuse("ACTION_RESULT_UNAVAILABLE");
  }

  return Object.freeze({
    actionId,
    attempt,
    assurance:
      "UNAUTHENTICATED_ORCHESTRATION_ASSUMPTION / NOT_ACCEPTED_SUPERVISOR / NOT_INDEPENDENT_EVIDENCE_SOURCE",
    entryExitCode: closeOutcome?.code ?? null,
    mode,
    stderrByteCount: stderr.size,
    stderrSha256: stderr.sha256,
    stdoutByteCount: stdout.size,
    stdoutSha256: stdout.sha256,
    terminalByteCount: terminalIdentity.size,
    terminalPath: terminalIdentity.path,
    terminalSha256: terminalIdentity.sha256,
    terminalStatus: terminal.status,
  });
}

const rule99PublicOfficialDocumentTextTransportContract = Object.freeze({
  actionNamespace: NAMESPACE_ROOT,
  assurance:
    "UNAUTHENTICATED_ORCHESTRATION_ASSUMPTION / NOT_ACCEPTED_SUPERVISOR / NOT_INDEPENDENT_EVIDENCE_SOURCE",
  entrypoint: ENTRYPOINT,
  expectedEntrypointBytes: EXPECTED_ENTRYPOINT_BYTES,
  expectedEntrypointSha256: EXPECTED_ENTRYPOINT_SHA256,
  expectedFixtureBytes: EXPECTED_FIXTURE_BYTES,
  expectedFixtureSha256: EXPECTED_FIXTURE_SHA256,
  expectedTransportSource: EXPECTED_TRANSPORT_SOURCE,
  host: POWERSHELL_HOST,
  hostArgumentsPrefix: Object.freeze([
    "-NoLogo", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File",
  ]),
  hostCancellationDeadlineSeconds: 240,
  hostTerminationDeadlineSeconds: 270,
  liveProviderOrigins: Object.freeze(Object.fromEntries(LIVE_PROVIDER_ORIGINS)),
  maximumOutcomeBytes: MAX_OUTCOME_BYTES,
  maximumPlanBytes: MAX_PLAN_BYTES,
  maximumStderrBytes: MAX_CAPTURE_BYTES,
  maximumStdoutBytes: MAX_CAPTURE_BYTES,
  modes: Object.freeze([...MODES.keys()]),
  outerDeadlineSeconds: 300,
  preflightDeadlineSeconds: 30,
  publicationReserveSeconds: 30,
  terminalOwnership: TERMINAL_OWNERSHIP,
  terminationObservationSeconds: 30,
});

/* RULE214_STAGE_PREFIX_DIAGNOSTIC_IMPLEMENTATION_START */

const RULE214_PROTOCOL_VERSION = "MRIE_RULE214_NORMAL_PUBLISHER_STAGE_PREFIX_V1";
const RULE214_RECORD_WIDTH = 12;
const RULE214_ACTIVE_MODE = "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL";
const RULE214_ASSURANCE =
  "UNAUTHENTICATED_ORCHESTRATION_ASSUMPTION / NOT_ACCEPTED_SUPERVISOR / " +
  "NOT_INDEPENDENT_EVIDENCE_SOURCE";
const RULE214_RECORDS = Object.freeze([
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 213, 1, 0, 33, 165, 90, 195, 10]), name: "SCRIPT_BODY_ENTRY_REACHED" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 213, 1, 0, 34, 165, 90, 195, 10]), name: "ARGUMENTS_ACCEPTED_AND_EMERGENCY_ARMED" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 213, 1, 1, 65, 165, 90, 195, 10]), name: "EMERGENCY_PUBLISHER_ENTRY_REACHED" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 213, 1, 1, 66, 165, 90, 195, 10]), name: "EMERGENCY_RECORD_AND_PATHS_READY" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 213, 1, 1, 67, 165, 90, 195, 10]), name: "EMERGENCY_PRECREATE_CHECKS_COMPLETE" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 213, 1, 1, 68, 165, 90, 195, 10]), name: "EMERGENCY_PENDING_HANDLE_ACQUIRED" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 213, 1, 1, 69, 165, 90, 195, 10]), name: "EMERGENCY_WRITE_FLUSH_CLOSE_COMPLETE" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 213, 1, 1, 70, 165, 90, 195, 10]), name: "EMERGENCY_PENDING_READBACK_COMPLETE" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 213, 1, 1, 71, 165, 90, 195, 10]), name: "EMERGENCY_ATOMIC_MOVE_COMPLETE" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 213, 1, 1, 72, 165, 90, 195, 10]), name: "EMERGENCY_FINAL_READBACK_COMPLETE" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 213, 1, 2, 81, 165, 90, 195, 10]), name: "NORMAL_PUBLISHER_READY" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 213, 1, 2, 82, 165, 90, 195, 10]), name: "NORMAL_PUBLISHER_ENTRY_REACHED" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 214, 1, 2, 90, 165, 90, 195, 10]), name: "NORMAL_OUTCOME_ATTEMPT_FLAG_SET" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 214, 1, 2, 91, 165, 90, 195, 10]), name: "NORMAL_STOPWATCH_PREPARATION_BLOCK_COMPLETED" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 214, 1, 2, 92, 165, 90, 195, 10]), name: "NORMAL_DISPOSITION_ASSIGNMENT_BLOCK_COMPLETED" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 214, 1, 2, 93, 165, 90, 195, 10]), name: "NORMAL_OUTCOME_RECORD_CONSTRUCTOR_RETURNED" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 214, 1, 2, 94, 165, 90, 195, 10]), name: "NORMAL_OUTCOME_BYTE_CONSTRUCTION_RETURNED" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 214, 1, 2, 95, 165, 90, 195, 10]), name: "NORMAL_FINAL_PATH_SELECTION_RETURNED" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 213, 1, 2, 83, 165, 90, 195, 10]), name: "NORMAL_RECORD_AND_PATHS_READY" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 213, 1, 2, 84, 165, 90, 195, 10]), name: "NORMAL_PRECREATE_CHECKS_COMPLETE" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 213, 1, 2, 85, 165, 90, 195, 10]), name: "NORMAL_PENDING_HANDLE_ACQUIRED" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 213, 1, 2, 86, 165, 90, 195, 10]), name: "NORMAL_WRITE_FLUSH_CLOSE_COMPLETE" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 213, 1, 2, 87, 165, 90, 195, 10]), name: "NORMAL_PENDING_READBACK_COMPLETE" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 213, 1, 2, 88, 165, 90, 195, 10]), name: "NORMAL_ATOMIC_MOVE_COMPLETE" }),
  Object.freeze({ bytes: Object.freeze([77, 82, 73, 69, 213, 1, 2, 89, 165, 90, 195, 10]), name: "NORMAL_FINAL_READBACK_COMPLETE" }),
]);

function rule214RecordMatches(bytes, expected) {
  if (!Buffer.isBuffer(bytes) || bytes.length !== RULE214_RECORD_WIDTH) return false;
  if (!Array.isArray(expected) || expected.length !== RULE214_RECORD_WIDTH) return false;
  for (let index = 0; index < RULE214_RECORD_WIDTH; index += 1) {
    if (bytes[index] !== expected[index]) return false;
  }
  return true;
}

function classifyRule214ProcessValue(value) {
  if (value === null) return Object.freeze({ kind: "NULL" });
  if (typeof value === "number" && Number.isSafeInteger(value) && !Object.is(value, -0)) {
    return Object.freeze({ kind: "INTEGER", value });
  }
  return Object.freeze({ kind: "INVALID" });
}

function classifyRule214Signal(value) {
  if (value === null) return "ABSENT";
  if (typeof value === "string") return "PRESENT";
  return "INVALID";
}

function buildRule214CallbackRecord(count, code, signal) {
  if (count === 0) {
    return Object.freeze({
      callback_observed: false,
      duplicate_observed: false,
      signal_disposition: "NOT_OBSERVED",
    });
  }
  return Object.freeze({
    callback_observed: true,
    code: classifyRule214ProcessValue(code),
    duplicate_observed: count > 1,
    signal_disposition: classifyRule214Signal(signal),
  });
}

function createRule214StagePrefixConsumer(stream, maximum, cancel, deadlineAt) {
  const scratch = Buffer.alloc(RULE214_RECORD_WIDTH);
  let scratchLength = 0;
  let processedByteCount = 0;
  let presence = false;
  let overflow = false;
  let ended = false;
  let closed = false;
  let streamError = false;
  let protocolInvalid = false;
  let abandoned = false;
  let verifiedRecordCount = 0;
  let highestVerifiedRecord = "NONE";
  let selectedBranch = "UNCLASSIFIED";

  const eraseScratch = () => {
    if (!overwriteMutableBufferAndVerify(scratch)) streamError = true;
    scratchLength = 0;
  };
  const abandon = () => {
    abandoned = true;
    protocolInvalid = true;
    eraseScratch();
  };
  stream.once("end", () => { ended = true; });
  stream.once("close", () => { closed = true; });
  stream.on("error", () => { streamError = true; });

  const acceptCompleteRecord = () => {
    let expectedIndex = -1;
    if (verifiedRecordCount < 2) {
      expectedIndex = verifiedRecordCount;
    } else if (verifiedRecordCount === 2 && selectedBranch === "UNCLASSIFIED") {
      if (rule214RecordMatches(scratch, RULE214_RECORDS[2].bytes)) {
        selectedBranch = "EMERGENCY";
        expectedIndex = 2;
      } else if (rule214RecordMatches(scratch, RULE214_RECORDS[10].bytes)) {
        selectedBranch = "NORMAL";
        expectedIndex = 10;
      }
    } else if (selectedBranch === "EMERGENCY" && verifiedRecordCount < 10) {
      expectedIndex = verifiedRecordCount;
    } else if (selectedBranch === "NORMAL" && verifiedRecordCount < 17) {
      expectedIndex = 10 + (verifiedRecordCount - 2);
    }
    if (expectedIndex < 0 || !rule214RecordMatches(scratch, RULE214_RECORDS[expectedIndex].bytes)) {
      protocolInvalid = true;
      return;
    }
    verifiedRecordCount += 1;
    highestVerifiedRecord = RULE214_RECORDS[expectedIndex].name;
  };

  const promise = (async () => {
    try {
      for await (const chunk of stream) {
        if (!Buffer.isBuffer(chunk)) {
          streamError = true;
          cancel();
          continue;
        }
        try {
          if (chunk.length > 0) presence = true;
          for (let index = 0; index < chunk.length; index += 1) {
            if (!Number.isSafeInteger(processedByteCount + 1)) {
              overflow = true;
              protocolInvalid = true;
              cancel();
              break;
            }
            processedByteCount += 1;
            if (processedByteCount > maximum) {
              overflow = true;
              protocolInvalid = true;
              cancel();
              break;
            }
            if (abandoned || protocolInvalid) continue;
            if (
              (selectedBranch === "EMERGENCY" && verifiedRecordCount >= 10) ||
              (selectedBranch === "NORMAL" && verifiedRecordCount >= 17)
            ) {
              protocolInvalid = true;
              continue;
            }
            scratch[scratchLength] = chunk[index];
            scratchLength += 1;
            if (scratchLength === RULE214_RECORD_WIDTH) {
              acceptCompleteRecord();
              eraseScratch();
            }
          }
          if (performance.now() >= deadlineAt) {
            streamError = true;
            protocolInvalid = true;
            cancel();
          }
        } finally {
          if (!overwriteMutableBufferAndVerify(chunk)) {
            streamError = true;
            protocolInvalid = true;
            cancel();
          }
        }
      }
    } catch {
      streamError = true;
      protocolInvalid = true;
      cancel();
    } finally {
      if (scratchLength !== 0) protocolInvalid = true;
      eraseScratch();
    }
    return Object.freeze({
      finalize() {
        let sequenceValidity;
        if (protocolInvalid || overflow || streamError || !ended || !closed) {
          sequenceValidity = "INVALID";
        } else if (verifiedRecordCount === 0) {
          sequenceValidity = "VALID_EMPTY_PREFIX";
        } else if (selectedBranch === "UNCLASSIFIED") {
          sequenceValidity = "VALID_COMMON_PREFIX";
        } else if (selectedBranch === "EMERGENCY") {
          sequenceValidity = "VALID_EMERGENCY_PREFIX";
        } else {
          sequenceValidity = "VALID_NORMAL_PREFIX";
        }
        return Object.freeze({
          highest_verified_record: highestVerifiedRecord,
          overflow,
          presence,
          sequence_validity: sequenceValidity,
          stream_close: closed,
          stream_end: ended,
          stream_error: streamError,
          verified_record_count: verifiedRecordCount,
        });
      },
    });
  })();
  return Object.freeze({ abandon, promise });
}

function createRule214StderrDrain(stream, maximum, cancel, deadlineAt) {
  let processedByteCount = 0;
  let presence = false;
  let overflow = false;
  let ended = false;
  let closed = false;
  let streamError = false;
  let abandoned = false;
  const abandon = () => { abandoned = true; };
  stream.once("end", () => { ended = true; });
  stream.once("close", () => { closed = true; });
  stream.on("error", () => { streamError = true; });
  const promise = (async () => {
    try {
      for await (const chunk of stream) {
        if (!Buffer.isBuffer(chunk)) {
          streamError = true;
          cancel();
          continue;
        }
        try {
          if (chunk.length > 0) presence = true;
          if (
            !Number.isSafeInteger(processedByteCount + chunk.length) ||
            processedByteCount + chunk.length > maximum
          ) {
            overflow = true;
            cancel();
          } else {
            processedByteCount += chunk.length;
          }
          if (performance.now() >= deadlineAt) {
            streamError = true;
            cancel();
          }
        } finally {
          if (!overwriteMutableBufferAndVerify(chunk)) {
            streamError = true;
            cancel();
          }
        }
      }
    } catch {
      streamError = true;
      cancel();
    }
    return Object.freeze({
      finalize() {
        return Object.freeze({
          overflow,
          presence,
          stream_close: closed,
          stream_end: ended,
          stream_error: streamError || abandoned,
        });
      },
    });
  })();
  return Object.freeze({ abandon, promise });
}

async function observeRule214ArtifactPresence(candidate, deadlineAt, label) {
  try {
    const normalized = normalizeInRoot(candidate);
    const metadata = await lstatOrNull(normalized, deadlineAt, label);
    return metadata === null ? "ABSENT" : "PRESENT";
  } catch {
    return "UNPROVED";
  }
}

async function collectRule214ArtifactPresence(plan, deadlineAt) {
  const bindings = Object.freeze([
    Object.freeze(["diagnostic_stderr_final", plan.diagnostic_stderr_path]),
    Object.freeze(["diagnostic_stderr_pending", plan.diagnostic_stderr_pending_path]),
    Object.freeze(["entry_outcome_final", plan.outcome_path]),
    Object.freeze(["entry_outcome_pending", plan.outcome_pending_path]),
    Object.freeze(["returned_text_final", plan.evidence_path]),
    Object.freeze(["returned_text_pending", plan.evidence_pending_path]),
    Object.freeze(["source_intent_final", plan.intent_path]),
    Object.freeze(["source_intent_pending", plan.intent_pending_path]),
    Object.freeze(["stderr_capture_final", plan.stderr_capture_path]),
    Object.freeze(["stderr_capture_pending", plan.stderr_capture_pending_path]),
    Object.freeze(["stdout_capture_final", plan.stdout_capture_path]),
    Object.freeze(["stdout_capture_pending", plan.stdout_capture_pending_path]),
  ]);
  const result = Object.create(null);
  for (const [name, candidate] of bindings) {
    Object.defineProperty(result, name, {
      configurable: false,
      enumerable: true,
      value: await observeRule214ArtifactPresence(candidate, deadlineAt, `RULE214_${name.toUpperCase()}`),
      writable: false,
    });
  }
  return Object.freeze(result);
}

async function assertRule214IdentityUnchanged(candidate, original, maximum, deadlineAt, label) {
  const observed = await readBoundedFile(candidate, maximum, deadlineAt, label);
  if (observed.size !== original.size || observed.sha256 !== original.sha256) {
    throw refuse(`${label}_IDENTITY_DRIFT`);
  }
}

export async function runRule214PublicOfficialDocumentTextNormalPublisherStageDiagnosticTransport(options) {
  if (!invocationGuard.consume()) throw refuse("TRANSPORT_INVOCATION_ALREADY_CONSUMED");
  const started = performance.now();
  const prespawnDeadline = started + PRESPAWN_DEADLINE_MS;
  const cancellationDeadline = started + HOST_CANCELLATION_MS;
  const terminationDeadline = started + TERMINATION_OBSERVATION_MS;
  const outerDeadline = started + OUTER_DEADLINE_MS;

  let observedPlatform;
  let observedArchitecture;
  try {
    observedPlatform = hostPlatform();
    observedArchitecture = hostArch();
  } catch (error) {
    throw preserveMarkedRefusal(error, "TRANSPORT_PLATFORM_ARCH_QUERY_FAILED");
  }
  if (observedPlatform !== "win32" || observedArchitecture !== "x64") {
    throw refuse("WINDOWS_X64_TRANSPORT_REQUIRED");
  }
  requireExactKeys(options, ["actionId", "attempt", "mode", "planPath", "planSha256"], "OPTIONS");
  const actionId = requireActionId(options.actionId);
  const attempt = requireAttempt(options.attempt);
  if (options.mode !== RULE214_ACTIVE_MODE) throw refuse("RULE214_INERT_MODE_REQUIRED");
  const mode = RULE214_ACTIVE_MODE;
  const planSha256 = requireSha256(options.planSha256, "PLAN");
  const sourceUrl = new URL(import.meta.url);
  if (sourceUrl.search !== "" || sourceUrl.hash !== "") {
    throw refuse("DECORATED_TRANSPORT_SOURCE_URL_REFUSED");
  }
  if (!equalPath(TRANSPORT_SOURCE, EXPECTED_TRANSPORT_SOURCE)) {
    throw refuse("TRANSPORT_SOURCE_PATH_MISMATCH");
  }

  await assertDirectExisting(PROJECT_ROOT, "directory", prespawnDeadline, "PROJECT_ROOT", true);
  const transport = await readBoundedFile(
    EXPECTED_TRANSPORT_SOURCE,
    MAX_TRANSPORT_BYTES,
    prespawnDeadline,
    "TRANSPORT_SOURCE",
  );
  const entry = await readBoundedFile(
    ENTRYPOINT,
    MAX_ENTRY_BYTES,
    prespawnDeadline,
    "ENTRYPOINT",
  );
  if (entry.size !== EXPECTED_ENTRYPOINT_BYTES || entry.sha256 !== EXPECTED_ENTRYPOINT_SHA256) {
    throw refuse("ENTRYPOINT_PIN_MISMATCH");
  }
  const fixture = await readBoundedFile(
    FIXTURE_PATH,
    MAX_FIXTURE_BYTES,
    prespawnDeadline,
    "FIXTURE",
  );
  if (fixture.size !== EXPECTED_FIXTURE_BYTES || fixture.sha256 !== EXPECTED_FIXTURE_SHA256) {
    throw refuse("FIXTURE_PIN_MISMATCH");
  }

  const config = MODES.get(mode);
  const expectedPlanPath = path.win32.join(
    PLANS_ROOT,
    config.slug,
    actionId,
    attempt,
    "action-plan.json",
  );
  if (options.planPath !== expectedPlanPath) throw refuse("PLAN_PATH_OPTION_MISMATCH");
  const planIdentity = await readBoundedFile(
    expectedPlanPath,
    MAX_PLAN_BYTES,
    prespawnDeadline,
    "PLAN",
  );
  if (planIdentity.sha256 !== planSha256) throw refuse("PLAN_SHA256_MISMATCH");
  const plan = parseCanonicalRecord(planIdentity, "PLAN", prespawnDeadline);
  let paths;
  try {
    paths = validatePlan(plan, { actionId, attempt, mode }, { entry, fixture, transport });
  } catch (error) {
    throw preserveMarkedRefusal(error, "PLAN_VALIDATION_FAILED");
  }

  const prespawnAbsentPlanKeys = Object.freeze([
    "diagnostic_stderr_path",
    "diagnostic_stderr_pending_path",
    "evidence_path",
    "evidence_pending_path",
    "intent_path",
    "intent_pending_path",
    "outcome_path",
    "outcome_pending_path",
    "stderr_capture_path",
    "stderr_capture_pending_path",
    "stdout_capture_path",
    "stdout_capture_pending_path",
    "terminal_path",
    "terminal_pending_path",
  ]);
  for (const key of prespawnAbsentPlanKeys) {
    await proveAbsent(plan[key], prespawnDeadline, `RULE214_${key.toUpperCase()}`);
  }
  await createActionDirectories(paths, mode, actionId, attempt, prespawnDeadline);

  deadline(prespawnDeadline, "RULE214_CHILD_ENVIRONMENT_PREFLIGHT_BEFORE");
  const childEnvironmentPairs = Object.freeze([
    Object.freeze(["MRIE_RULE99_STAGEA_ACTION_ID", actionId]),
    Object.freeze(["MRIE_RULE99_STAGEA_ATTEMPT", attempt]),
    Object.freeze(["MRIE_RULE99_STAGEA_ENTRY_PATH", ENTRYPOINT]),
    Object.freeze(["MRIE_RULE99_STAGEA_ENTRY_SHA256", entry.sha256]),
    Object.freeze(["MRIE_RULE99_STAGEA_MODE", mode]),
    Object.freeze(["MRIE_RULE99_STAGEA_PLAN_PATH", expectedPlanPath]),
    Object.freeze(["MRIE_RULE99_STAGEA_PLAN_SHA256", planSha256]),
    Object.freeze(["MRIE_RULE99_STAGEA_TRANSPORT_PATH", EXPECTED_TRANSPORT_SOURCE]),
    Object.freeze(["MRIE_RULE99_STAGEA_TRANSPORT_SHA256", transport.sha256]),
    Object.freeze(["Path", ""]),
    Object.freeze(["PATHEXT", ""]),
    Object.freeze(["PSExecutionPolicyPreference", "Bypass"]),
    Object.freeze(["PSModulePath", ""]),
    Object.freeze(["SystemDrive", "C:"]),
    Object.freeze(["SystemRoot", "C:\\Windows"]),
    Object.freeze(["TEMP", paths.tempRoot]),
    Object.freeze(["TMP", paths.tempRoot]),
  ]);
  if (childEnvironmentPairs.length !== EXPECTED_ENVIRONMENT_NAMES.length) {
    throw refuse("CHILD_ENVIRONMENT_PAIR_COUNT_MISMATCH");
  }
  const observedEnvironmentNames = new Set();
  for (let index = 0; index < childEnvironmentPairs.length; index += 1) {
    const pair = childEnvironmentPairs[index];
    if (!Array.isArray(pair) || !Object.isFrozen(pair) || pair.length !== 2) {
      throw refuse("CHILD_ENVIRONMENT_PAIR_INVALID");
    }
    const [name, value] = pair;
    if (typeof name !== "string" || typeof value !== "string") {
      throw refuse("CHILD_ENVIRONMENT_PAIR_INVALID");
    }
    const normalizedName = name.toUpperCase();
    if (normalizedName !== EXPECTED_ENVIRONMENT_NAMES[index]) {
      throw refuse("CHILD_ENVIRONMENT_PAIR_ORDER_MISMATCH");
    }
    if (observedEnvironmentNames.has(normalizedName)) {
      throw refuse("CHILD_ENVIRONMENT_PAIR_DUPLICATE");
    }
    observedEnvironmentNames.add(normalizedName);
  }
  const childEnvironment = Object.create(null);
  for (const [name, value] of childEnvironmentPairs) {
    Object.defineProperty(childEnvironment, name, {
      configurable: false,
      enumerable: true,
      value,
      writable: false,
    });
  }
  const environment = Object.freeze(childEnvironment);
  if (Object.getPrototypeOf(environment) !== null || Object.keys(environment).length !== 17) {
    throw refuse("CHILD_ENVIRONMENT_OBJECT_MISMATCH");
  }
  deadline(prespawnDeadline, "RULE214_CHILD_ENVIRONMENT_PREFLIGHT_AFTER");

  const argumentsVector = Object.freeze([
    "-NoLogo", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File",
    ENTRYPOINT, "-Mode", mode, "-ActionId", actionId, "-Attempt", attempt,
    "-PlanSha256", planSha256,
  ]);

  let child = null;
  let stdoutConsumer = null;
  let stderrConsumer = null;
  let killTimer = null;
  let spawnCallbackCount = 0;
  let spawnErrorCount = 0;
  let spawnCallThrew = false;
  let setupUncertaintyObserved = false;
  let exitCallbackCount = 0;
  let exitCode;
  let exitSignal;
  let closeCallbackCount = 0;
  let closeCode;
  let closeSignal;
  let closeObservedAt = null;
  let cancellationRequested = false;
  let cancellationAccepted = false;
  let cancellationDeadlineCrossed = false;
  let terminationDeadlineCrossed = false;
  let exitFirstPromise = null;
  let closeFirstPromise = null;
  let resolveExitFirst;
  let resolveCloseFirst;

  const requestCancellation = (repeat = false) => {
    if ((!repeat && cancellationRequested) || child === null || closeCallbackCount > 0) return;
    cancellationRequested = true;
    try {
      cancellationAccepted = child.kill() === true || cancellationAccepted;
    } catch {
      cancellationAccepted = cancellationAccepted || false;
    }
  };

  try {
    deadline(prespawnDeadline, "RULE214_SPAWN_IMMEDIATELY_BEFORE");
    child = spawn(POWERSHELL_HOST, argumentsVector, {
      cwd: PROJECT_ROOT,
      env: environment,
      shell: false,
      stdio: ["ignore", "pipe", "pipe"],
      windowsHide: true,
    });
    exitFirstPromise = new Promise((resolve) => { resolveExitFirst = resolve; });
    closeFirstPromise = new Promise((resolve) => { resolveCloseFirst = resolve; });
    child.on("spawn", () => { spawnCallbackCount += 1; });
    child.on("error", () => {
      spawnErrorCount += 1;
      if (exitCallbackCount === 0) resolveExitFirst(null);
    });
    child.on("exit", (code, signal) => {
      exitCallbackCount += 1;
      if (exitCallbackCount === 1) {
        exitCode = code;
        exitSignal = signal;
        resolveExitFirst(true);
      }
    });
    child.on("close", (code, signal) => {
      closeCallbackCount += 1;
      if (closeCallbackCount === 1) {
        closeCode = code;
        closeSignal = signal;
        closeObservedAt = performance.now();
        resolveCloseFirst(true);
      }
    });
    if (child.stdout === null || child.stderr === null) {
      throw refuse("RULE214_PIPE_UNAVAILABLE");
    }
    stdoutConsumer = createRule214StagePrefixConsumer(
      child.stdout,
      MAX_CAPTURE_BYTES,
      requestCancellation,
      outerDeadline,
    );
    stderrConsumer = createRule214StderrDrain(
      child.stderr,
      MAX_CAPTURE_BYTES,
      requestCancellation,
      outerDeadline,
    );
    killTimer = setTimeout(() => {
      cancellationDeadlineCrossed = true;
      requestCancellation();
    }, Math.max(0, cancellationDeadline - performance.now()));
    deadline(prespawnDeadline, "RULE214_SPAWN_IMMEDIATELY_AFTER");
  } catch {
    if (child === null) {
      spawnCallThrew = true;
    } else {
      setupUncertaintyObserved = true;
      requestCancellation();
    }
  }

  let stdoutFacts = Object.freeze({
    highest_verified_record: "NONE",
    overflow: false,
    presence: false,
    sequence_validity: "INVALID",
    stream_close: false,
    stream_end: false,
    stream_error: false,
    stream_attached: false,
    verified_record_count: 0,
  });
  let stderrFacts = Object.freeze({
    overflow: false,
    presence: false,
    stream_close: false,
    stream_end: false,
    stream_error: false,
    stream_attached: false,
  });

  if (child !== null) {
    let closeObserved = await settleBy(closeFirstPromise, terminationDeadline);
    if (closeObserved === null) {
      terminationDeadlineCrossed = true;
      requestCancellation(true);
      closeObserved = await settleBy(closeFirstPromise, outerDeadline);
    }
    if (killTimer !== null) clearTimeout(killTimer);
    if (closeObserved === null || closeObservedAt === null || closeObservedAt >= outerDeadline) {
      stdoutConsumer?.abandon();
      stderrConsumer?.abandon();
      throw refuse("HOST_TERMINATION_UNOBSERVED_ACTION_REMAINS_OPEN");
    }
    if (closeObservedAt >= cancellationDeadline) cancellationDeadlineCrossed = true;
    if (closeObservedAt >= terminationDeadline) terminationDeadlineCrossed = true;
    await settleBy(exitFirstPromise, outerDeadline);
    if (stdoutConsumer === null || stderrConsumer === null) {
      throw refuse("RULE214_STREAM_CONSUMER_UNAVAILABLE");
    }
    const settledConsumers = await settleBy(
      Promise.all([stdoutConsumer.promise, stderrConsumer.promise]),
      outerDeadline,
    );
    if (settledConsumers === null) {
      stdoutConsumer.abandon();
      stderrConsumer.abandon();
      throw refuse("RULE214_STREAM_SETTLEMENT_UNOBSERVED_ACTION_REMAINS_OPEN");
    }
    const [stdoutSettlement, stderrSettlement] = settledConsumers;
    stdoutFacts = Object.freeze({ ...stdoutSettlement.finalize(), stream_attached: true });
    stderrFacts = Object.freeze({ ...stderrSettlement.finalize(), stream_attached: true });
  }

  await assertRule214IdentityUnchanged(
    expectedPlanPath,
    planIdentity,
    MAX_PLAN_BYTES,
    outerDeadline,
    "RULE214_PLAN_FINAL",
  );
  await assertRule214IdentityUnchanged(
    ENTRYPOINT,
    entry,
    MAX_ENTRY_BYTES,
    outerDeadline,
    "RULE214_ENTRY_FINAL",
  );
  await assertRule214IdentityUnchanged(
    EXPECTED_TRANSPORT_SOURCE,
    transport,
    MAX_TRANSPORT_BYTES,
    outerDeadline,
    "RULE214_TRANSPORT_FINAL",
  );
  await assertRule214IdentityUnchanged(
    FIXTURE_PATH,
    fixture,
    MAX_FIXTURE_BYTES,
    outerDeadline,
    "RULE214_FIXTURE_FINAL",
  );

  const artifactPresence = await collectRule214ArtifactPresence(plan, outerDeadline);
  const terminal = Object.freeze({
    artifact_presence: artifactPresence,
    assurance: RULE214_ASSURANCE,
    authority_disposition: "NOT_APPLICABLE_INERT_NO_EXTERNAL_CONTACT",
    callback_facts: Object.freeze({
      close: buildRule214CallbackRecord(closeCallbackCount, closeCode, closeSignal),
      exit: buildRule214CallbackRecord(exitCallbackCount, exitCode, exitSignal),
    }),
    cancellation_facts: Object.freeze({
      accepted: cancellationAccepted,
      requested: cancellationRequested,
    }),
    candidate_disposition: "DIAGNOSTIC_ONLY / NO_CANDIDATE / NOT_ACCEPTED",
    causal_disposition: "UNPROVED / NO_CAUSAL_CLAIM / NO_CORRECTION_INFERRED",
    deadline_facts: Object.freeze({
      cancellation_deadline_crossed: cancellationDeadlineCrossed,
      outer_deadline_crossed: false,
      termination_deadline_crossed: terminationDeadlineCrossed,
    }),
    external_contact: false,
    protocol_version: RULE214_PROTOCOL_VERSION,
    rule2_credit: "NONE",
    schema: TERMINAL_SCHEMA_V3,
    spawn_facts: Object.freeze({
      callback_observed: spawnCallbackCount > 0,
      duplicate_callback_observed: spawnCallbackCount > 1,
      error_observed: spawnErrorCount > 0,
      error_duplicate_observed: spawnErrorCount > 1,
      invocation_threw: spawnCallThrew,
      setup_uncertainty_observed: setupUncertaintyObserved,
    }),
    stage_a_credit: "NONE",
    stderr: stderrFacts,
    stdout: Object.freeze({
      overflow: stdoutFacts.overflow,
      presence: stdoutFacts.presence,
      stream_attached: stdoutFacts.stream_attached,
      stream_close: stdoutFacts.stream_close,
      stream_end: stdoutFacts.stream_end,
      stream_error: stdoutFacts.stream_error,
    }),
    stdout_sequence: Object.freeze({
      highest_verified_record: stdoutFacts.highest_verified_record,
      sequence_validity: stdoutFacts.sequence_validity,
      verified_record_count: stdoutFacts.verified_record_count,
    }),
    termination_facts: Object.freeze({
      child_object_created: child !== null,
      close_observed: closeCallbackCount > 0,
      close_observed_before_cancellation_deadline:
        closeObservedAt !== null && closeObservedAt < cancellationDeadline,
      close_observed_before_outer_deadline:
        closeObservedAt !== null && closeObservedAt < outerDeadline,
      close_observed_before_termination_deadline:
        closeObservedAt !== null && closeObservedAt < terminationDeadline,
    }),
    tier1_authority_consumed: false,
  });
  const terminalBytes = canonicalRecordBytes(terminal);
  const terminalIdentity = await publishCreateOnceBytes(
    plan.terminal_pending_path,
    plan.terminal_path,
    terminalBytes,
    MAX_TERMINAL_BYTES,
    outerDeadline,
    "RULE214_TERMINAL",
  );
  return Object.freeze({
    assurance: RULE214_ASSURANCE,
    terminalByteCount: terminalIdentity.size,
    terminalPath: terminalIdentity.path,
    terminalSha256: terminalIdentity.sha256,
  });
}

export const rule214PublicOfficialDocumentTextNormalPublisherStageDiagnosticTransportContract = Object.freeze({
  actionNamespace: NAMESPACE_ROOT,
  assurance: RULE214_ASSURANCE,
  entrypoint: ENTRYPOINT,
  expectedEntrypointBytes: EXPECTED_ENTRYPOINT_BYTES,
  expectedEntrypointSha256: EXPECTED_ENTRYPOINT_SHA256,
  expectedFixtureBytes: EXPECTED_FIXTURE_BYTES,
  expectedFixtureSha256: EXPECTED_FIXTURE_SHA256,
  expectedTransportSource: EXPECTED_TRANSPORT_SOURCE,
  host: POWERSHELL_HOST,
  hostArgumentsPrefix: Object.freeze([
    "-NoLogo", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File",
  ]),
  hostCancellationDeadlineSeconds: 240,
  hostTerminationDeadlineSeconds: 270,
  maximumPlanBytes: MAX_PLAN_BYTES,
  maximumStderrDrainBytes: MAX_CAPTURE_BYTES,
  maximumStdoutDrainBytes: MAX_CAPTURE_BYTES,
  modes: Object.freeze([RULE214_ACTIVE_MODE]),
  outerDeadlineSeconds: 300,
  preflightDeadlineSeconds: 30,
  protocolRecords: RULE214_RECORDS,
  protocolVersion: RULE214_PROTOCOL_VERSION,
  publicationReserveSeconds: 30,
  terminalOwnership: TERMINAL_OWNERSHIP,
  terminalSchema: TERMINAL_SCHEMA_V3,
  terminationObservationSeconds: 30,
});

/* RULE214_STAGE_PREFIX_DIAGNOSTIC_IMPLEMENTATION_END */
