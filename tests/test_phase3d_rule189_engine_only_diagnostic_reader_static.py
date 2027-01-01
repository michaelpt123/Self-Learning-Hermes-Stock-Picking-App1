from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
READER = ROOT / "scripts" / "phase3d_rule189_engine_only_diagnostic_reader.ps1"
FIXTURE = ROOT / "tests" / "fixtures" / "rule185_diagnostic_reader_inert_stderr.bin"
REHEARSAL_PLAN = (
    ROOT
    / "reports"
    / "phase3d-rule99-public-official-document-text"
    / "plans"
    / "rule189-engine-only-diagnostic-reader-rehearsal"
    / "8f6c2d14a9034be7b51d68c2f0749a3e"
    / "attempt-000001"
    / "action-plan.json"
)
DIAGNOSTIC_PLAN = (
    ROOT
    / "reports"
    / "phase3d-rule99-public-official-document-text"
    / "plans"
    / "rule189-engine-only-diagnostic-redacted-review"
    / "d3a94f7b1c684e20a65f09b27e318c4d"
    / "attempt-000001"
    / "action-plan.json"
)

IDENTITIES = {
    READER: (41972, "B8617F72D398503C83CDF7F899304197D8DB26B864AF62F2CA1B2540C54F3E62"),
    FIXTURE: (77, "5053A76D59237454F93AB47DC80A2B4356EA9A045ECA74F2105D3EF260070E45"),
    REHEARSAL_PLAN: (10031, "342E7CF9609371846FA13BFEDE452F8FEAD76F76C18C0239A00204538347F4F3"),
    DIAGNOSTIC_PLAN: (10291, "8ED95A1CFE9316FDCAD9F90EBB1F5B4EC83A64AF4F930806A81375A82787E282"),
}

LOCAL_FUNCTIONS = [
    "Assert-DirectoryAttributes",
    "Assert-ExactFileIdentity",
    "Assert-ExistingChain",
    "Assert-FileStateEqual",
    "Assert-InRoot",
    "Clear-SensitiveBuffers",
    "Format-JsonBoolean",
    "Format-JsonInteger",
    "Get-ActionContract",
    "Get-FullPathStrict",
    "Get-ReceiptJson",
    "Get-RedactedSummary",
    "Get-RefusalJson",
    "Get-RegularFileState",
    "Get-SummaryJson",
    "Get-TerminalJson",
    "Get-UpperSha256",
    "New-ExactTerminalParent",
    "Quote-JsonSafeString",
    "Test-AnyAsciiToken",
    "Test-ContainsAsciiToken",
    "Test-ExpectedSha256",
    "Write-BoundedStdoutJson",
    "Write-CanonicalTerminal",
]

BCL_ALLOWLIST = [
    "Microsoft.Win32.SafeHandles.SafeFileHandle::IsClosed",
    "Microsoft.Win32.SafeHandles.SafeFileHandle::IsInvalid",
    "System.Array::Clear",
    "System.Array::Length",
    "System.BitConverter::ToString",
    "System.Byte[]::.ctor",
    "System.Char[]::.ctor",
    "System.Collections.DictionaryEntry::Key",
    "System.Collections.DictionaryEntry::Value",
    "System.Collections.Generic.List[string]::.ctor",
    "System.Collections.Generic.List[string]::Add",
    "System.Collections.Generic.List[string]::Contains",
    "System.Collections.Generic.List[string]::ToArray",
    "System.Collections.Specialized.OrderedDictionary::GetEnumerator",
    "System.Console::OpenStandardOutput",
    "System.DateTime::Ticks",
    "System.Globalization.CultureInfo::InvariantCulture",
    "System.Int64::ToString(IFormatProvider)",
    "System.IO.Directory::CreateDirectory",
    "System.IO.Directory::Exists",
    "System.IO.File::Exists",
    "System.IO.File::GetAttributes",
    "System.IO.FileAccess::Read",
    "System.IO.FileAccess::Write",
    "System.IO.FileAttributes::Device",
    "System.IO.FileAttributes::Directory",
    "System.IO.FileAttributes::ReparsePoint",
    "System.IO.FileInfo::.ctor",
    "System.IO.FileInfo::Attributes",
    "System.IO.FileInfo::CreationTimeUtc",
    "System.IO.FileInfo::Exists",
    "System.IO.FileInfo::LastWriteTimeUtc",
    "System.IO.FileInfo::Length",
    "System.IO.FileInfo::Refresh",
    "System.IO.FileStream::.ctor",
    "System.IO.FileStream::CanRead",
    "System.IO.FileStream::CanWrite",
    "System.IO.FileStream::Dispose",
    "System.IO.FileStream::Flush",
    "System.IO.FileStream::Length",
    "System.IO.FileStream::Name",
    "System.IO.FileStream::Position",
    "System.IO.FileStream::Read",
    "System.IO.FileStream::SafeFileHandle",
    "System.IO.FileStream::Write",
    "System.IO.FileMode::CreateNew",
    "System.IO.FileMode::Open",
    "System.IO.FileOptions::SequentialScan",
    "System.IO.FileOptions::WriteThrough",
    "System.IO.FileShare::None",
    "System.IO.FileShare::Read",
    "System.IO.Path::Combine",
    "System.IO.Path::GetFullPath",
    "System.IO.Path::IsPathRooted",
    "System.Security.Cryptography.SHA256::ComputeHash",
    "System.Security.Cryptography.SHA256::Create",
    "System.Security.Cryptography.SHA256::Dispose",
    "System.String::IndexOf",
    "System.String::IsNullOrWhiteSpace",
    "System.String::Length",
    "System.String::Replace",
    "System.String::Split",
    "System.String::StartsWith",
    "System.String::Substring",
    "System.String::ToString",
    "System.String::TrimEnd",
    "System.String::TrimStart",
    "System.StringComparison::Ordinal",
    "System.StringComparison::OrdinalIgnoreCase",
    "System.StringSplitOptions::RemoveEmptyEntries",
    "System.Text.StringBuilder::.ctor",
    "System.Text.StringBuilder::Append",
    "System.Text.StringBuilder::ToString",
    "System.Text.UTF8Encoding::.ctor",
    "System.Text.UTF8Encoding::GetBytes",
    "System.Text.UTF8Encoding::GetChars",
    "System.Text.UTF8Encoding::GetMaxCharCount",
]

EXPLICIT_TYPE_ALLOWLIST = [
    "bool",
    "byte[]",
    "char",
    "char[]",
    "int",
    "int64",
    "ordered",
    "string",
    "string[]",
    "System.Array",
    "System.BitConverter",
    "System.Collections.Generic.List[string]",
    "System.Console",
    "System.Globalization.CultureInfo",
    "System.IO.Directory",
    "System.IO.File",
    "System.IO.FileAccess",
    "System.IO.FileAttributes",
    "System.IO.FileInfo",
    "System.IO.FileMode",
    "System.IO.FileOptions",
    "System.IO.FileShare",
    "System.IO.FileStream",
    "System.IO.Path",
    "System.Security.Cryptography.SHA256",
    "System.StringComparison",
    "System.StringSplitOptions",
    "System.Text.StringBuilder",
    "System.Text.UTF8Encoding",
    "void",
]

POWERSHELL_LANGUAGE_ALLOWLIST = [
    "ARRAY_LITERAL",
    "ASSIGNMENT",
    "ATTRIBUTE_PARAMETER",
    "ATTRIBUTE_VALIDATE_PATTERN",
    "ATTRIBUTE_VALIDATE_RANGE",
    "ATTRIBUTE_VALIDATE_SET",
    "BREAK",
    "CATCH",
    "COMPARISON_LOGICAL_AND_ARITHMETIC_OPERATORS",
    "EXIT",
    "FINALLY",
    "FOR",
    "FOREACH",
    "FUNCTION_DECLARATION",
    "IF_ELSEIF_ELSE",
    "INDEX_EXPRESSION",
    "MEMBER_ACCESS_AND_INVOCATION",
    "ORDERED_HASHTABLE_LITERAL",
    "PARAM_BLOCK",
    "RETURN",
    "SCRIPT_SCOPE_VARIABLE",
    "THROW",
    "TRY",
    "TYPE_CAST",
    "VARIABLE_EXPRESSION",
]

REDACTOR = {
    "ACCESS_DENIED": ("access denied", "access_denied", "access-denied", "unauthorizedaccess"),
    "BROKEN_PIPE": ("broken pipe", "broken_pipe", "broken-pipe"),
    "CANNOT_WRITE": ("cannot write", "cannot_write", "cannot-write", "write failed", "write_failed", "write-failed"),
    "CLEANUP_FAILURE": ("cleanup failure", "cleanup_failure", "cleanup-failure"),
    "COMMAND_NOT_FOUND": ("commandnotfound", "not recognized as the name"),
    "ENTRY_OUTCOME_MISSING": ("entry outcome missing", "entry_outcome_missing", "entry-outcome-missing", "entry outcome unavailable"),
    "FILE_NOT_FOUND": ("filenotfound", "could not find file"),
    "IDENTIFIER_ALREADY_DECLARED": ("identifier", "already been declared"),
    "INVALID_OPERATION": ("invalidoperationexception",),
    "IO_EXCEPTION": ("ioexception",),
    "JS_KERNEL": ("js kernel", "js_kernel", "js-kernel"),
    "NODE_REPL": ("node repl", "node_repl", "node-repl", "noderepl"),
    "NULL_REFERENCE": ("nullreferenceexception",),
    "OBJECT_DISPOSED": ("objectdisposedexception",),
    "PARAMETER_BINDING": ("parameterbinding",),
    "PARSER_ERROR": ("parsererror", "parse error", "parse_error", "parse-error"),
    "PIPE_ENDED": ("pipe has been ended", "pipe ended", "pipe closed"),
    "REFERENCE_ERROR": ("referenceerror",),
    "RESET": ("reset",),
    "STDERR": ("stderr",),
    "STDIN_WRITE": ("stdin write", "stdin_write", "stdin-write"),
    "STDOUT": ("stdout",),
    "SYNTAX_ERROR": ("syntaxerror",),
    "TIMEOUT": ("timed out", "timed_out", "timed-out", "timeout"),
    "TYPE_ERROR": ("typeerror",),
}


def _bytes(path: Path) -> bytes:
    return path.read_bytes()


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest().upper()


def _canonical_plan(path: Path) -> dict[str, object]:
    raw = _bytes(path)
    assert raw.endswith(b"\n")
    assert raw.count(b"\n") == 1
    assert b"\r" not in raw
    assert raw[:3] != b"\xef\xbb\xbf"
    raw.decode("ascii")
    parsed = json.loads(raw)
    regenerated = json.dumps(
        parsed,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("ascii") + b"\n"
    assert raw == regenerated
    return parsed


def _model_redactor(raw: bytes) -> tuple[list[str], str]:
    text = raw.decode("utf-8", errors="strict").lower()
    labels: list[str] = []
    for label, tokens in REDACTOR.items():
        matched = any(token in text for token in tokens)
        if label == "IDENTIFIER_ALREADY_DECLARED":
            matched = all(token in text for token in ("identifier", "already", "declared"))
        if matched:
            labels.append(label)
    if "STDIN_WRITE" in labels and ({"PIPE_ENDED", "BROKEN_PIPE"} & set(labels)):
        cause = "STDIN_WRITE_PIPE_ENDED"
    elif "IO_EXCEPTION" in labels and ({"PIPE_ENDED", "BROKEN_PIPE"} & set(labels)):
        cause = "IO_PIPE_ENDED"
    elif "IDENTIFIER_ALREADY_DECLARED" in labels and "SYNTAX_ERROR" in labels:
        cause = "TOP_LEVEL_BINDING_REDECLARATION"
    elif "OBJECT_DISPOSED" in labels:
        cause = "OBJECT_DISPOSED"
    elif "ACCESS_DENIED" in labels:
        cause = "ACCESS_DENIED"
    elif "FILE_NOT_FOUND" in labels:
        cause = "FILE_NOT_FOUND"
    elif {"PARSER_ERROR", "SYNTAX_ERROR"} & set(labels):
        cause = "PARSER_OR_SYNTAX_ERROR"
    elif "TYPE_ERROR" in labels:
        cause = "TYPE_ERROR"
    elif {"REFERENCE_ERROR", "NULL_REFERENCE"} & set(labels):
        cause = "REFERENCE_ERROR"
    elif "TIMEOUT" in labels:
        cause = "TIMEOUT"
    elif "ENTRY_OUTCOME_MISSING" in labels:
        cause = "ENTRY_OUTCOME_MISSING"
    else:
        cause = "UNCLASSIFIED_BOUNDED_DIAGNOSTIC"
    return labels, cause


def test_rule189_artifact_identities_are_exact() -> None:
    for path, (expected_count, expected_hash) in IDENTITIES.items():
        raw = _bytes(path)
        assert len(raw) == expected_count
        assert _sha256(raw) == expected_hash


def test_rule189_plans_are_canonical_and_crossbound() -> None:
    rehearsal = _canonical_plan(REHEARSAL_PLAN)
    diagnostic = _canonical_plan(DIAGNOSTIC_PLAN)
    common = {
        "attempt": "attempt-000001",
        "authority_consumption_point": "IMMEDIATELY_BEFORE_FIRST_INPUT_METADATA_OR_CONTENT_OPERATION",
        "authorized_root": r"C:\Projects\Market Rotation Intelligence Engine",
        "bcl_allowlist": BCL_ALLOWLIST,
        "child_process_absence": "NOT_INDEPENDENTLY_PROVED",
        "child_process_creation": "PROHIBITED",
        "clean_environment_proof": False,
        "closed_redactor_labels": list(REDACTOR),
        "direct_file_id_proof": False,
        "expected_plan_byte_count_source": "EXTERNAL_ACCEPTED_PLAN_IDENTITY",
        "expected_plan_sha256_source": "EXTERNAL_ACCEPTED_PLAN_IDENTITY",
        "expected_reader_byte_count": IDENTITIES[READER][0],
        "expected_reader_sha256": IDENTITIES[READER][1],
        "filesystem_access_evidence": "INCOMPLETE__APPLICATION_DECLARED_ONLY",
        "filesystem_containment": "NOT_PROVIDED",
        "final_handle_path_proof": False,
        "hermeticity": False,
        "host_count_maximum": 1,
        "host_path": r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe",
        "input_identity_assurance": "EXACT_FIXED_PATH_AND_EXPECTED_BYTES_WITH_PRE_DURING_POST_REVALIDATION_UNDER_NO_CONCURRENT_MUTATION_ASSUMPTION",
        "input_identity_disposition_allowlist": [
            "EXPECTED_CONTENT_MATCHED_POST_STATE_REVALIDATION_REFUSED",
            "EXPECTED_IDENTITY_MATCHED",
            "EXPECTED_IDENTITY_MISMATCH_WITHHELD",
            "NOT_OBSERVED",
        ],
        "json_writer_schema": "mrie.rule189.closed_ascii_json_writer.v1",
        "local_function_allowlist": LOCAL_FUNCTIONS,
        "location_identity_assurance_allowlist": [
            "NOT_ESTABLISHED",
            "POST_READ_REVALIDATION_REFUSED",
            "PRE_POST_STATE_ONLY_RETAINED_HANDLE_PROOF_INCOMPLETE",
            "RULE185_MANAGED_EQUIVALENT_FIXED_PATH_RETAINED_HANDLE_PRE_DURING_POST_REVALIDATION",
        ],
        "maximum_input_bytes": 284,
        "maximum_stderr_bytes": 4096,
        "maximum_stdout_bytes": 4096,
        "maximum_summary_bytes": 1024,
        "maximum_terminal_bytes": 4096,
        "network_egress_protection": False,
        "outer_deadline_ms": 30000,
        "outer_functions_exec_pragma": '// @exec: {"yield_time_ms": 45000, "max_output_tokens": 2048}',
        "outer_running_cell_containment": "EXACTLY_ONE_FUNCTIONS_WAIT_TERMINATE_TRUE_YIELD_10000_MAX_TOKENS_2048_THEN_REFUSE_AND_BURN",
        "plan_interpretation": "IDENTITY_ONLY__NEVER_PARSED__NEVER_CONFIGURATION",
        "post_read_revalidation_failure_hash_disposition": "PREVIOUSLY_MATCHED_EXPECTED_INPUT_HASH_REMAINS_REPORTABLE__OVERALL_LOCATION_IDENTITY_REFUSED",
        "powershell_language_allowlist": POWERSHELL_LANGUAGE_ALLOWLIST,
        "pre_during_held_post_revalidation": True,
        "process_tree_containment": "NOT_PROVIDED",
        "reader_path": str(READER),
        "reader_runtime_surface": "ENGINE_ONLY_LOCAL_FUNCTIONS_AND_ACCEPTED_BCL_ALLOWLIST",
        "receipt_value_contract": "FIXED_KEYS_ENUMS_BOUNDED_INTEGERS_LOWERCASE_BOOLEANS_ACTION_ID__NO_DYNAMIC_TERMINAL_HASH",
        "redactor_schema": "mrie.rule189.closed_dictionary_redactor.v1",
        "retry_allowed": False,
        "same_account_concurrent_mutation_assumption": "ABSENT_DURING_ACTION_NOT_ENFORCED",
        "same_account_concurrent_mutation_protection": False,
        "schema": "mrie.rule189.engine_only_diagnostic_reader_plan.v1",
        "terminal_identity_disposition": "ROOT_CONTROLLED_POST_ACTION_READBACK_ESTABLISHES_TERMINAL_COUNT_AND_SHA256",
        "transport_contract": "mrie.rule189.functions_exec_shell_command_transport.v1",
        "working_directory": str(ROOT),
    }
    for plan in (rehearsal, diagnostic):
        for key, value in common.items():
            assert plan[key] == value
        assert plan["launch_vector"][:9] == [
            common["host_path"],
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            common["reader_path"],
            "-PlanPath",
        ]
        assert plan["launch_vector"][-8:] == [
            "-ExpectedPlanByteCount",
            "EXTERNALLY_FROZEN_PLAN_BYTE_COUNT",
            "-ExpectedPlanSha256",
            "EXTERNALLY_FROZEN_PLAN_SHA256",
            "-ExpectedReaderByteCount",
            str(IDENTITIES[READER][0]),
            "-ExpectedReaderSha256",
            IDENTITIES[READER][1],
        ]
        assert plan["launch_vector"][9] == plan["plan_path"]

    assert rehearsal["action_id"] == "8f6c2d14a9034be7b51d68c2f0749a3e"
    assert rehearsal["mode"] == "REHEARSAL"
    assert rehearsal["input_role"] == "INERT_REHEARSAL_FIXTURE"
    assert rehearsal["expected_input_byte_count"] == IDENTITIES[FIXTURE][0]
    assert rehearsal["expected_input_sha256"] == IDENTITIES[FIXTURE][1]
    assert rehearsal["input_path"] == str(FIXTURE)

    assert diagnostic["action_id"] == "d3a94f7b1c684e20a65f09b27e318c4d"
    assert diagnostic["mode"] == "DIAGNOSTIC"
    assert diagnostic["input_role"] == "RULE178_FINAL_EXACT_DIAGNOSTIC"
    assert diagnostic["expected_input_byte_count"] == 284
    assert diagnostic["expected_input_sha256"] == "5EDB30E3E3A9160A582232FA1DB99E9828FFF733375631DD639D9CAFAC789B28"
    assert "EXACT_RULE189_REHEARSAL_TERMINAL_RECEIPT_THREE_REVIEWS" in diagnostic["rehearsal_precondition"]


def test_rule189_reader_is_engine_only_and_closed() -> None:
    raw = _bytes(READER)
    assert raw[:3] != b"\xef\xbb\xbf"
    assert b"\r" not in raw
    text = raw.decode("utf-8", errors="strict")
    lowered = text.lower()
    declared = sorted(re.findall(r"(?m)^function ([A-Za-z][A-Za-z0-9-]*) \{$", text))
    assert declared == LOCAL_FUNCTIONS
    explicit_types = sorted(
        set(
            re.findall(
                r"\[([A-Za-z][A-Za-z0-9_.]*(?:\[[A-Za-z]+\])?(?:\[\])?)\]",
                text,
            )
        )
    )
    assert explicit_types == sorted(EXPLICIT_TYPE_ALLOWLIST)
    assert "$PSModuleAutoLoadingPreference = 'None'" in text
    assert "|" not in text
    assert "&" not in text
    for prohibited in (
        "convertfrom-json",
        "convertto-json",
        "new-object",
        "write-output",
        "out-null",
        "set-strictmode",
        "import-module",
        "invoke-expression",
        "add-type",
        "start-process",
        "$env:",
        "get-childitem",
        "get-content",
        "set-content",
        "reflection.emit",
        "getprocaddress",
        "loadlibrary",
    ):
        assert prohibited not in lowered
    assert text.count("[System.Console]::OpenStandardOutput()") == 1
    assert text.count("$fileStream.Read(") == 1
    assert "[System.IO.FileMode]::CreateNew" in text
    assert "[System.IO.FileOptions]::WriteThrough" in text
    assert "$stream.Flush($true)" in text
    assert "[System.Text.UTF8Encoding]::new($false, $true)" in text
    assert "EXPECTED_IDENTITY_MISMATCH_WITHHELD" in text
    assert "EXPECTED_CONTENT_MATCHED_POST_STATE_REVALIDATION_REFUSED" in text
    assert "POST_READ_REVALIDATION_REFUSED" in text
    assert "PRE_POST_STATE_ONLY_RETAINED_HANDLE_PROOF_INCOMPLETE" in text
    assert "candidateSha256" not in text
    assert "$Value.ToString([System.Globalization.CultureInfo]::InvariantCulture)" in text
    assert "System.Int64::ToString(IFormatProvider)" in BCL_ALLOWLIST
    assert text.count("$script:AuthorityConsumed = $true") == 1
    assert text.index("$script:AuthorityConsumed = $true") < text.index(
        "$beforeState = Get-RegularFileState -Path $input"
    )
    assert "if ($script:AuthorityConsumed -and $null -ne $beforeState)" in text
    assert text.count("[byte[]]::new(") == 3
    assert text.count("[char[]]::new(") == 1
    assert "$Summary.matched_labels.Length" in text
    assert "$Summary.matched_labels.Count" not in text
    assert "Test-ExpectedSha256" in text
    assert "[System.Array]::Clear($hashBytes, 0, $hashBytes.Length)" in text
    assert "IDENTITY_ONLY__NEVER_PARSED__NEVER_CONFIGURATION" in text
    assert "mrie.rule189.engine_only_diagnostic_reader_terminal.v1" in text
    assert "mrie.rule189.engine_only_diagnostic_reader_receipt.v1" in text
    assert "mrie.rule189.engine_only_diagnostic_reader_refusal.v1" in text
    assert "RULE189_REFUSED_WITHOUT_RAW_DISCLOSURE" in text
    assert "terminal_sha256" not in text
    assert "terminal_hash_computed" in text
    assert "terminal_readback_verified" in text


def test_rule189_closed_redactor_matches_only_expected_inert_labels() -> None:
    fixture = _bytes(FIXTURE)
    labels, cause = _model_redactor(fixture)
    assert labels == ["CANNOT_WRITE", "IO_EXCEPTION", "PIPE_ENDED", "STDIN_WRITE"]
    assert cause == "STDIN_WRITE_PIPE_ENDED"


def test_rule189_static_test_never_reads_diagnostic_content() -> None:
    source = Path(__file__).read_text(encoding="utf-8")
    diagnostic_leaf = "raw-child-" + "stderr.bin"
    assert diagnostic_leaf not in source
