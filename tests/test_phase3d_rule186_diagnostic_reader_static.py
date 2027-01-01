from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(r"C:\Projects\Market Rotation Intelligence Engine")
READER = ROOT / "scripts" / "phase3d_rule185_diagnostic_reader.ps1"
FIXTURE = ROOT / "tests" / "fixtures" / "rule185_diagnostic_reader_inert_stderr.bin"
REHEARSAL_PLAN = (
    ROOT
    / "reports"
    / "phase3d-rule99-public-official-document-text"
    / "plans"
    / "rule186-diagnostic-reader-rehearsal"
    / "4c2e1a97d8b3406f9e51c72ab4830d65"
    / "attempt-000001"
    / "action-plan.json"
)
DIAGNOSTIC_PLAN = (
    ROOT
    / "reports"
    / "phase3d-rule99-public-official-document-text"
    / "plans"
    / "rule186-diagnostic-redacted-review"
    / "2b7e94c1a8d34f60b5c719e2036ad48f"
    / "attempt-000001"
    / "action-plan.json"
)

READER_IDENTITY = (
    34334,
    "03E3E684C9238AA17C52BAE1DC6076021B1A08974741513433F8EA6A6ECE430F",
)
FIXTURE_IDENTITY = (
    77,
    "5053A76D59237454F93AB47DC80A2B4356EA9A045ECA74F2105D3EF260070E45",
)
PLAN_IDENTITIES = {
    REHEARSAL_PLAN: (
        3074,
        "2D500ED2118611A5CED06EB6F615B102E87E2EBA2DED6A84AE861A66FA381A46",
    ),
    DIAGNOSTIC_PLAN: (
        3206,
        "66112816F242E540E4F544F0D7E1B9BDC5F4292A440F652F64BB725699D173D7",
    ),
}

PLAN_KEYS = [
    "action_id",
    "attempt",
    "authorized_root",
    "child_process_absence",
    "child_process_creation",
    "clean_environment_proof",
    "direct_file_id_proof",
    "environment_contract",
    "expected_input_byte_count",
    "expected_input_sha256",
    "expected_plan_sha256_source",
    "filesystem_access_evidence",
    "filesystem_containment",
    "final_handle_path_proof",
    "hermeticity",
    "host_assurance",
    "host_count_maximum",
    "host_path",
    "input_identity_assurance",
    "input_path",
    "input_role",
    "launch_argument_contract",
    "maximum_input_bytes",
    "maximum_summary_bytes",
    "maximum_terminal_bytes",
    "mode",
    "network_egress_protection",
    "no_raw_disclosure",
    "orchestration_assurance",
    "outer_deadline_ms",
    "plan_path",
    "pre_post_path_revalidation",
    "process_tree_containment",
    "reader_path",
    "reader_sha256",
    "redactor_schema",
    "retry_allowed",
    "same_account_concurrent_mutation_assumption",
    "same_account_concurrent_mutation_protection",
    "schema",
    "stderr_maximum_bytes",
    "stdout_maximum_bytes",
    "terminal_path",
    "transport_contract",
    "working_directory",
]


def identity(path: Path) -> tuple[int, str]:
    payload = path.read_bytes()
    return len(payload), hashlib.sha256(payload).hexdigest().upper()


def load_plan(path: Path) -> tuple[bytes, dict[str, object]]:
    payload = path.read_bytes()
    assert payload.endswith(b"\n")
    assert payload.count(b"\n") == 1
    assert b"\r" not in payload
    assert b"\x00" not in payload
    assert not payload.startswith(b"\xef\xbb\xbf")
    return payload, json.loads(payload.decode("utf-8"))


def test_rule186_candidate_exact_identities() -> None:
    assert identity(READER) == READER_IDENTITY
    assert identity(FIXTURE) == FIXTURE_IDENTITY
    for path, expected in PLAN_IDENTITIES.items():
        assert identity(path) == expected


def test_rule186_plans_are_canonical_closed_v2_contracts() -> None:
    for path in (REHEARSAL_PLAN, DIAGNOSTIC_PLAN):
        payload, plan = load_plan(path)
        assert list(plan) == PLAN_KEYS
        assert payload == (
            json.dumps(plan, ensure_ascii=True, separators=(",", ":"), sort_keys=False)
            + "\n"
        ).encode("utf-8")
        assert plan["schema"] == "mrie.rule186.diagnostic_reader_plan.v2"
        assert plan["plan_path"] == str(path)
        assert plan["reader_path"] == str(READER)
        assert plan["reader_sha256"] == READER_IDENTITY[1]
        assert plan["authorized_root"] == str(ROOT)
        assert plan["working_directory"] == str(ROOT)
        assert plan["host_path"] == (
            r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
        )
        assert plan["attempt"] == "attempt-000001"
        assert plan["retry_allowed"] is False
        assert plan["no_raw_disclosure"] is True
        assert plan["child_process_absence"] == "NOT_INDEPENDENTLY_PROVED"
        assert plan["clean_environment_proof"] is False
        assert plan["direct_file_id_proof"] is False
        assert plan["filesystem_access_evidence"] == (
            "INCOMPLETE__APPLICATION_DECLARED_ONLY"
        )
        assert plan["filesystem_containment"] == "NOT_PROVIDED"
        assert plan["final_handle_path_proof"] is False
        assert plan["hermeticity"] is False
        assert plan["network_egress_protection"] is False
        assert plan["pre_post_path_revalidation"] is True
        assert plan["process_tree_containment"] == "NOT_PROVIDED"
        assert plan["same_account_concurrent_mutation_protection"] is False
        assert plan["transport_contract"].endswith(
            "UNEXPECTED_YIELD_TERMINATE_WAIT10000_OUTPUT2048_V2"
        )


def test_rule186_modes_are_disjoint_and_exact() -> None:
    _, rehearsal = load_plan(REHEARSAL_PLAN)
    _, diagnostic = load_plan(DIAGNOSTIC_PLAN)
    assert rehearsal["mode"] == "REHEARSAL"
    assert rehearsal["action_id"] == "4c2e1a97d8b3406f9e51c72ab4830d65"
    assert rehearsal["input_role"] == "INERT_REHEARSAL_FIXTURE"
    assert rehearsal["input_path"] == str(FIXTURE)
    assert rehearsal["expected_input_byte_count"] == FIXTURE_IDENTITY[0]
    assert rehearsal["expected_input_sha256"] == FIXTURE_IDENTITY[1]

    assert diagnostic["mode"] == "DIAGNOSTIC"
    assert diagnostic["action_id"] == "2b7e94c1a8d34f60b5c719e2036ad48f"
    assert diagnostic["input_role"] == "RULE178_FINAL_EXACT_DIAGNOSTIC"
    assert diagnostic["expected_input_byte_count"] == 284
    assert diagnostic["expected_input_sha256"] == (
        "5EDB30E3E3A9160A582232FA1DB99E9828FFF733375631DD639D9CAFAC789B28"
    )
    assert rehearsal["input_path"] != diagnostic["input_path"]
    assert rehearsal["terminal_path"] != diagnostic["terminal_path"]


def test_rule186_reader_contains_required_safety_controls() -> None:
    source = READER.read_text(encoding="utf-8")
    required = [
        "$PSCommandPath",
        "PLAN_PATH_NOT_ELIGIBLE",
        "FILE_STATE_DRIFT",
        "INPUT_SINGLE_READ",
        "RULE185_MANAGED_EQUIVALENT_FIXED_PATH_RETAINED_HANDLE_PRE_DURING_POST_REVALIDATION",
        "same_account_concurrent_mutation_protection = $false",
        "direct_file_id_proof = $false",
        "final_handle_path_proof = $false",
        "TERMINAL_READBACK_BYTES",
        "System.Array]::Clear",
        "UNTRUSTED_CHILD_DIAGNOSTIC / NONAUTHORITATIVE_CAUSE_CLUE / NOT_CAUSAL_PROOF / NOT_REHEARSAL_EVIDENCE / NOT_RULE2_CREDIT",
    ]
    for token in required:
        assert token in source

    prohibited = [
        "Add-Type",
        "DllImport",
        "GetFinalPathNameByHandle",
        "ToCharArray()",
        "Invoke-Expression",
        "Start-Process",
    ]
    for token in prohibited:
        assert token not in source


def test_rule186_inert_fixture_has_expected_closed_redaction() -> None:
    text = FIXTURE.read_bytes().decode("utf-8", errors="strict").lower()
    closed_tokens = [
        (
            "ACCESS_DENIED",
            ("access denied", "access_denied", "access-denied", "unauthorizedaccess"),
        ),
        ("BROKEN_PIPE", ("broken pipe", "broken_pipe", "broken-pipe")),
        (
            "CANNOT_WRITE",
            (
                "cannot write",
                "cannot_write",
                "cannot-write",
                "write failed",
                "write_failed",
                "write-failed",
            ),
        ),
        (
            "CLEANUP_FAILURE",
            ("cleanup failure", "cleanup_failure", "cleanup-failure"),
        ),
        ("COMMAND_NOT_FOUND", ("commandnotfound", "not recognized as the name")),
        (
            "ENTRY_OUTCOME_MISSING",
            (
                "entry outcome missing",
                "entry_outcome_missing",
                "entry-outcome-missing",
                "entry outcome unavailable",
            ),
        ),
        ("FILE_NOT_FOUND", ("filenotfound", "could not find file")),
        ("IDENTIFIER_ALREADY_DECLARED", ("identifier", "already been declared")),
        ("INVALID_OPERATION", ("invalidoperationexception",)),
        ("IO_EXCEPTION", ("ioexception",)),
        ("JS_KERNEL", ("js kernel", "js_kernel", "js-kernel")),
        ("NODE_REPL", ("node repl", "node_repl", "node-repl", "noderepl")),
        ("NULL_REFERENCE", ("nullreferenceexception",)),
        ("OBJECT_DISPOSED", ("objectdisposedexception",)),
        ("PARAMETER_BINDING", ("parameterbinding",)),
        ("PARSER_ERROR", ("parsererror", "parse error", "parse_error", "parse-error")),
        ("PIPE_ENDED", ("pipe has been ended", "pipe ended", "pipe closed")),
        ("REFERENCE_ERROR", ("referenceerror",)),
        ("RESET", ("reset",)),
        ("STDERR", ("stderr",)),
        ("STDIN_WRITE", ("stdin write", "stdin_write", "stdin-write")),
        ("STDOUT", ("stdout",)),
        ("SYNTAX_ERROR", ("syntaxerror",)),
        ("TIMEOUT", ("timed out", "timed_out", "timed-out", "timeout")),
        ("TYPE_ERROR", ("typeerror",)),
    ]
    labels = []
    for label, tokens in closed_tokens:
        is_match = any(token in text for token in tokens)
        if label == "IDENTIFIER_ALREADY_DECLARED":
            is_match = is_match and all(
                token in text for token in ("identifier", "already", "declared")
            )
        if is_match:
            labels.append(label)
    assert labels == [
        "CANNOT_WRITE",
        "IO_EXCEPTION",
        "PIPE_ENDED",
        "STDIN_WRITE",
    ]
    cause = (
        "STDIN_WRITE_PIPE_ENDED"
        if "STDIN_WRITE" in labels and "PIPE_ENDED" in labels
        else "UNCLASSIFIED_BOUNDED_DIAGNOSTIC"
    )
    assert cause == "STDIN_WRITE_PIPE_ENDED"


def test_rule186_reader_uses_one_mutable_strict_decode_path() -> None:
    source = READER.read_text(encoding="utf-8")
    assert "UTF8Encoding($false, $true)" in source
    assert "$encoding.GetChars(" in source
    assert "GetString($script:RawBytes" not in source
    assert "ToCharArray()" not in source
    assert source.count("$fileStream.Read(") == 1
    assert "INPUT_SINGLE_READ" in source
    assert "EXPECTED_IDENTITY_MISMATCH_WITHHELD" in source
    assert "input_sha256 = $terminalInputSha256" in source
    assert "input_sha256 = $candidateSha256" not in source


def test_rule186_cleanup_and_failure_output_are_non_disclosing() -> None:
    source = READER.read_text(encoding="utf-8")
    compact_source = "".join(source.split())
    assert source.count("Clear-SensitiveBuffers") >= 3
    assert (
        "[System.Array]::Clear($script:RawBytes,0,$script:RawBytes.Length)"
        in compact_source
    )
    assert (
        "[System.Array]::Clear($script:DecodedChars,0,$script:DecodedChars.Length)"
        in compact_source
    )
    assert "Write-Error" not in source
    assert "Write-Warning" not in source
    assert ".Exception" not in source
    assert "$_" not in source
    refusal = source[source.index("$refusal = [ordered]@{") :]
    assert "input_sha256" not in refusal
    assert "summary" not in refusal


def test_rule186_terminal_is_create_once_bounded_and_byte_compared() -> None:
    source = READER.read_text(encoding="utf-8")
    assert "[System.IO.FileMode]::CreateNew" in source
    assert "$stream.Flush($true)" in source
    assert "TERMINAL_BOUND" in source
    assert "TERMINAL_READBACK_BYTES" in source
    assert source.count("Get-RegularFileState -Path $Path") >= 2
    assert (
        "Assert-FileStateEqual -Expected $writtenState -Observed $finalState"
        in source
    )
    receipt = source[
        source.index("$receiptObject = [ordered]@{") : source.index(
            "Write-Output ($receiptObject"
        )
    ]
    assert "summary" not in receipt
    assert "input_sha256" not in receipt
    assert "terminal_sha256" in receipt


def test_rule186_terminal_has_exact_qualification_and_assurance_fields() -> None:
    source = READER.read_text(encoding="utf-8")
    exact = (
        "UNTRUSTED_CHILD_DIAGNOSTIC / NONAUTHORITATIVE_CAUSE_CLUE / "
        "NOT_CAUSAL_PROOF / NOT_REHEARSAL_EVIDENCE / NOT_RULE2_CREDIT"
    )
    assert f"qualification = '{exact}'" in source
    for field in (
        "child_process_absence",
        "clean_environment_proof",
        "filesystem_access_evidence",
        "filesystem_containment",
        "hermeticity",
        "network_egress_protection",
        "process_tree_containment",
    ):
        assert f"{field} =" in source


def test_rule186_static_test_never_reads_diagnostic_content() -> None:
    source = Path(__file__).read_text(encoding="utf-8")
    forbidden_expressions = [
        "".join(("DIAGNOSTIC_PLAN", ".read_bytes")),
        "".join(("Path(diagnostic", "[\"input_path\"])")),
        "".join(("open(diagnostic", "[\"input_path\"]")),
    ]
    for expression in forbidden_expressions:
        assert expression not in source
