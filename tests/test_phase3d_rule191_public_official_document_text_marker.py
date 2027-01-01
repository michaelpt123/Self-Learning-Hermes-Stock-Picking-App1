"""Static-only Rule 191 fixed-marker contract tests.

These tests read source, fixture, and plan bytes.  They never import or execute
the PowerShell entry point, JavaScript transport, a provider connector, or any
other project runtime component.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ENTRY = (
    ROOT
    / "scripts"
    / "phase3d_rule191_public_official_document_text_marker_entry.ps1"
)
TRANSPORT = (
    ROOT
    / "scripts"
    / "phase3d_rule191_public_official_document_text_marker_transport.mjs"
)
FOCUSED_TEST = ROOT / "tests" / "test_phase3d_rule99_public_official_document_text.py"
FIXTURE = (
    ROOT
    / "tests"
    / "fixtures"
    / "phase3d_rule99_public_official_document_text_inert_response.v1.json"
)
RULE174_ENTRY = (
    ROOT / "scripts" / "phase3d_rule99_public_official_document_text_entry.ps1"
)
RULE174_TRANSPORT = (
    ROOT / "scripts" / "phase3d_rule99_public_official_document_text_transport.mjs"
)
RULE177_PLAN = ROOT / (
    "reports/phase3d-rule99-public-official-document-text/plans/"
    "inert-official-document-text-rehearsal/"
    "f1763d9a4b2c4e08a7516d0c9e2b483f/attempt-000001/action-plan.json"
)
RULE191_PLAN = ROOT / (
    "reports/phase3d-rule99-public-official-document-text/plans/"
    "inert-official-document-text-rehearsal/"
    "71c6e2a94b3d508f8a1e47c2d9650b3f/attempt-000001/action-plan.json"
)
RULE191_ACTION_ROOT = ROOT / (
    "reports/phase3d-rule99-public-official-document-text/actions/"
    "inert-official-document-text-rehearsal/"
    "71c6e2a94b3d508f8a1e47c2d9650b3f/attempt-000001"
)
RULE191_ACTION_ID_ROOT = RULE191_ACTION_ROOT.parent

ACTION_ID = "71c6e2a94b3d508f8a1e47c2d9650b3f"
ATTEMPT = "attempt-000001"
MODE = "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL"
MARKER_SCHEMA = "mrie.rule191.public_official_document_text.entry_marker.v1"
PLAN_SCHEMA = "mrie.rule191.public_official_document_text.inert_marker_plan.v1"
TERMINAL_SCHEMA = "mrie.rule191.public_official_document_text.marker_terminal.v1"

# Frozen Rule 191 bundle identities.  Never infer an identity from a partial
# source or carry one forward after any source change.
RULE191_ENTRY_IDENTITY: tuple[int, str] | None = (
    82_121,
    "A697F0A8635B26697ED714C370778E4DCC6C7AEB8E19F74B63964AF1E6AA5067",
)
RULE191_TRANSPORT_IDENTITY: tuple[int, str] | None = (
    64_479,
    "BD8315E52FB8DD613D522205852F1A2353D0576DC2CBC39344FD5492C37A02D9",
)
RULE191_PLAN_IDENTITY: tuple[int, str] | None = (
    7_846,
    "ADB4D5329A288EF76514BECD0FCD6E205B3AFFFE272E5A84EEE07F92240187E4",
)

RULE177_PLAN_IDENTITY = (
    8_150,
    "46A68D30AC5D69A02B6326D06053624A50EBC77330F34A3B8AC7C20DE6F0445E",
)
LEGACY_IDENTITIES = {
    FOCUSED_TEST: (
        499_014,
        "FE521176096F3258A5293F7680BFEE067D725F32241975A2C251CCB19C67F0AC",
    ),
    RULE174_ENTRY: (
        102_263,
        "39901F9781610037355BC0AC210110ACC00B3496779456D07A15EEF884971604",
    ),
    RULE174_TRANSPORT: (
        150_288,
        "B74DD905032B44B347056D2A1D8148377C2F3CCECD3BDEC062CFAF0BEF603F12",
    ),
    FIXTURE: (
        352,
        "D5779BBD8DCF043D05F7B99BAD23503E435FF1738DAB91466AACE8D207DC80D1",
    ),
    RULE177_PLAN: RULE177_PLAN_IDENTITY,
}

MARKER_RECORDS = (
    b"MRIE_RULE191_V1_00_SCRIPT_BODY_ENTERED_9F3C7A21\n",
    b"MRIE_RULE191_V1_01_MANUAL_ARGUMENTS_ACCEPTED_6D8B24E5\n",
    b"MRIE_RULE191_V1_02_COMMON_INITIALIZATION_READY_B7A15C39\n",
    b"MRIE_RULE191_V1_03_ENVIRONMENT_CONTRACT_ACCEPTED_3E62D8F4\n",
    b"MRIE_RULE191_V1_04_PLAN_AND_IMPLEMENTATION_ACCEPTED_81C9A57B\n",
    b"MRIE_RULE191_V1_05_INERT_WORK_SUCCEEDED_4A7E2D16\n",
    b"MRIE_RULE191_V1_06_OUTCOME_PUBLICATION_BEGIN_C5B83F90\n",
    b"MRIE_RULE191_V1_07_OUTCOME_PUBLICATION_COMPLETE_F12D6A48\n",
    b"MRIE_RULE191_V1_08_CONTROLLED_RETURN_READY_72E4B9C1\n",
)
MARKER_RECORD_LENGTHS = (48, 54, 56, 58, 61, 49, 54, 57, 52)
MARKER_PREFIX_BOUNDARIES = (0, 48, 102, 158, 216, 277, 326, 380, 437, 489)
MARKER_STREAM = b"".join(MARKER_RECORDS)
MARKER_STREAM_IDENTITY = (
    489,
    "9FCB7C873A54B50F8FA6D052325F75209BF23BC9CDC0A42048618BAA73F50760",
)
MARKER_STAGES = (
    "SCRIPT_BODY_ENTERED",
    "MANUAL_ARGUMENTS_ACCEPTED",
    "COMMON_INITIALIZATION_READY",
    "ENVIRONMENT_CONTRACT_ACCEPTED",
    "PLAN_AND_IMPLEMENTATION_ACCEPTED",
    "INERT_WORK_SUCCEEDED",
    "OUTCOME_PUBLICATION_BEGIN",
    "OUTCOME_PUBLICATION_COMPLETE",
    "CONTROLLED_RETURN_READY",
)
MARKER_SEQUENCE_STATES = {
    "EMPTY_PREFIX",
    "VALID_WHOLE_RECORD_PREFIX",
    "COMPLETE",
    "INVALID",
}
PROTECTED_PATH_SEGMENTS = (".git", ".venv", "data", "old stock app builds")

RULE191_REMOVED_PLAN_KEYS = {
    "diagnostic_stderr_byte_limit",
    "diagnostic_stderr_path",
    "diagnostic_stderr_pending_path",
}
RULE191_ADDED_PLAN_KEYS = {
    "entry_marker_aggregate_byte_count",
    "entry_marker_aggregate_sha256",
    "entry_marker_count",
    "entry_marker_schema",
}
RULE191_CHANGED_SHARED_PLAN_KEYS = {
    "action_id",
    "action_root",
    "capture_root",
    "entry_byte_count",
    "entry_path",
    "entry_sha256",
    "evidence_path",
    "evidence_pending_path",
    "intent_path",
    "intent_pending_path",
    "outcome_path",
    "outcome_pending_path",
    "plan_path",
    "schema",
    "stderr_capture_path",
    "stderr_capture_pending_path",
    "stdout_capture_path",
    "stdout_capture_pending_path",
    "temp_root",
    "terminal_path",
    "terminal_pending_path",
    "terminal_schema",
    "transport_byte_count",
    "transport_path",
    "transport_sha256",
    "work_root",
}
RULE191_RESERVED_CAPTURE_KEYS = (
    "stdout_capture_path",
    "stdout_capture_pending_path",
    "stderr_capture_path",
    "stderr_capture_pending_path",
)
RULE191_PATH_KEYS = (
    "action_root",
    "capture_root",
    "entry_path",
    "evidence_path",
    "evidence_pending_path",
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
)
EXPECTED_ENVIRONMENT_NAME_ORDER = (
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
)


def _identity(path: Path) -> tuple[int, str]:
    raw = path.read_bytes()
    return len(raw), hashlib.sha256(raw).hexdigest().upper()


def _text(path: Path) -> str:
    raw = path.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")
    assert b"\x00" not in raw
    assert b"\r" not in raw
    assert raw.endswith(b"\n")
    return raw.decode("utf-8", errors="strict")


def _balanced_region(
    source: str,
    opening: int,
    opening_character: str,
    closing_character: str,
    *,
    powershell: bool,
) -> str:
    assert source[opening] == opening_character
    depth = 0
    quote: str | None = None
    escaped = False
    index = opening
    while index < len(source):
        character = source[index]
        following = source[index + 1] if index + 1 < len(source) else ""
        if quote is not None:
            if powershell and quote == "'" and character == "'" and following == "'":
                index += 2
                continue
            if escaped:
                escaped = False
            elif (powershell and quote == '"' and character == "`") or (
                not powershell and character == "\\"
            ):
                escaped = True
            elif character == quote:
                quote = None
            index += 1
            continue
        if character in {"'", '"'} or (not powershell and character == "`"):
            quote = character
        elif character == opening_character:
            depth += 1
        elif character == closing_character:
            depth -= 1
            if depth == 0:
                return source[opening : index + 1]
        index += 1
    raise AssertionError("unbalanced source region")


def _function_block(source: str, name: str) -> str:
    pattern = re.compile(rf"(?m)^(?:async\s+)?function\s+{re.escape(name)}\b")
    matches = list(pattern.finditer(source))
    assert len(matches) == 1, name
    start = matches[0].start()
    opening = source.index("{", matches[0].end())
    region = _balanced_region(
        source,
        opening,
        "{",
        "}",
        powershell="$ErrorActionPreference" in source,
    )
    return source[start : opening + len(region)]


def _ordered(source: str, *tokens: str) -> None:
    cursor = -1
    for token in tokens:
        position = source.find(token, cursor + 1)
        assert position > cursor, token
        cursor = position


def _numeric_array_literals(source: str) -> tuple[tuple[int, ...], ...]:
    arrays: list[tuple[int, ...]] = []
    for match in re.finditer(r"\[byte\[\]\]\s*@\(([^)]*)\)", source):
        body = match.group(1)
        assert re.fullmatch(r"[0-9,\s]+", body)
        arrays.append(tuple(int(value) for value in body.split(",")))
    return tuple(arrays)


def _js_numeric_array_literals(source: str) -> tuple[tuple[int, ...], ...]:
    arrays: list[tuple[int, ...]] = []
    for match in re.finditer(r"\[((?:\s*[0-9]+\s*,)+\s*[0-9]+\s*)\]", source):
        arrays.append(tuple(int(value.strip()) for value in match.group(1).split(",")))
    return tuple(arrays)


def _load_canonical_ascii_plan(path: Path) -> tuple[bytes, dict[str, object]]:
    raw = path.read_bytes()
    assert raw.isascii()
    assert not raw.startswith(b"\xef\xbb\xbf")
    assert b"\r" not in raw and b"\x00" not in raw
    assert raw.endswith(b"\n") and not raw.endswith(b"\n\n")
    assert raw.count(b"\n") == 1
    value = json.loads(raw.decode("ascii"))
    assert isinstance(value, dict)
    assert raw == (
        json.dumps(value, ensure_ascii=True, separators=(",", ":"), sort_keys=True)
        + "\n"
    ).encode("ascii")
    assert list(value) == sorted(value)
    return raw, value


def _reference_marker_observation(
    chunks: tuple[bytes, ...],
    *,
    stream_lost: bool = False,
) -> dict[str, object]:
    matched = 0
    observed = 0
    unexpected = False
    overflow = False
    for chunk in chunks:
        for byte in chunk:
            observed = min(490, observed + 1)
            if observed > 489:
                overflow = True
                unexpected = True
                continue
            if unexpected:
                continue
            if matched >= len(MARKER_STREAM) or byte != MARKER_STREAM[matched]:
                unexpected = True
                continue
            matched += 1

    verified = max(
        index
        for index, boundary in enumerate(MARKER_PREFIX_BOUNDARIES)
        if boundary <= matched
    )
    whole_prefix = matched in MARKER_PREFIX_BOUNDARIES
    structurally_valid = (
        not stream_lost
        and not unexpected
        and not overflow
        and whole_prefix
        and matched == observed
    )
    if not structurally_valid:
        sequence = "INVALID"
    elif matched == 0:
        sequence = "EMPTY_PREFIX"
    elif matched == len(MARKER_STREAM):
        sequence = "COMPLETE"
    else:
        sequence = "VALID_WHOLE_RECORD_PREFIX"
    return {
        "highest_verified_stage": "NONE" if verified == 0 else MARKER_STAGES[verified - 1],
        "marker_sequence": sequence,
        "stderr_overflow": False,
        "stderr_present": False,
        "stdout_overflow": overflow,
        "stdout_present": observed > 0,
        "stdout_unexpected_material": unexpected,
        "verified_marker_count": verified,
    }


def _reference_stderr_observation(chunks: tuple[bytes, ...]) -> dict[str, bool]:
    observed = 0
    present = False
    overflow = False
    for chunk in chunks:
        for _ in chunk:
            present = True
            observed = min(490, observed + 1)
            if observed > 489:
                overflow = True
    return {"stderr_present": present, "stderr_overflow": overflow}


def test_frozen_rule191_identities_are_exact() -> None:
    assert RULE191_ENTRY_IDENTITY is not None, "PENDING_RULE191_ENTRY_IDENTITY"
    assert RULE191_TRANSPORT_IDENTITY is not None, "PENDING_RULE191_TRANSPORT_IDENTITY"
    assert RULE191_PLAN_IDENTITY is not None, "PENDING_RULE191_PLAN_IDENTITY"
    assert _identity(ENTRY) == RULE191_ENTRY_IDENTITY
    assert _identity(TRANSPORT) == RULE191_TRANSPORT_IDENTITY
    assert _identity(RULE191_PLAN) == RULE191_PLAN_IDENTITY


def test_rule191_scope_paths_are_exact() -> None:
    bundle = {
        ENTRY.relative_to(ROOT).as_posix(),
        TRANSPORT.relative_to(ROOT).as_posix(),
        Path(__file__).resolve().relative_to(ROOT).as_posix(),
        RULE191_PLAN.relative_to(ROOT).as_posix(),
    }
    assert bundle == {
        "scripts/phase3d_rule191_public_official_document_text_marker_entry.ps1",
        "scripts/phase3d_rule191_public_official_document_text_marker_transport.mjs",
        "tests/test_phase3d_rule191_public_official_document_text_marker.py",
        (
            "reports/phase3d-rule99-public-official-document-text/plans/"
            "inert-official-document-text-rehearsal/"
            "71c6e2a94b3d508f8a1e47c2d9650b3f/attempt-000001/action-plan.json"
        ),
    }
    # The 17-tracked/37-untracked aggregate is a root-controlled Git readback
    # fact.  This static-only test deliberately does not pretend arithmetic is
    # an observation of repository state.


def test_rule191_marker_records_lengths_boundaries_and_identity_are_exact() -> None:
    assert len(MARKER_RECORDS) == 9
    assert tuple(len(record) for record in MARKER_RECORDS) == MARKER_RECORD_LENGTHS
    boundaries = [0]
    for record in MARKER_RECORDS:
        assert record.isascii()
        assert record.endswith(b"\n") and record.count(b"\n") == 1
        boundaries.append(boundaries[-1] + len(record))
    assert tuple(boundaries) == MARKER_PREFIX_BOUNDARIES
    assert (
        len(MARKER_STREAM),
        hashlib.sha256(MARKER_STREAM).hexdigest().upper(),
    ) == MARKER_STREAM_IDENTITY


def test_entry_numeric_markers_are_exact_and_text_literals_are_absent() -> None:
    raw = ENTRY.read_bytes()
    source = _text(ENTRY)
    arrays = _numeric_array_literals(source)
    expected = tuple(tuple(record) for record in MARKER_RECORDS)
    for marker in expected:
        assert arrays.count(marker) == 1
        assert marker[-1] == 10
        assert all(0 <= value <= 127 for value in marker)
    marker_like = tuple(array for array in arrays if array[:16] == expected[0][:16])
    assert marker_like == expected
    for record in MARKER_RECORDS:
        assert record.rstrip(b"\n") not in raw
    assert b"MRIE_RULE191_V1_" not in raw
    marker_emission_source = source[
        : source.index("$script:EmergencyOutcomePublicationArmed")
    ]
    for forbidden in (
        "Write-Output",
        "Write-Host",
        "WriteLine(",
        "Console.Out",
        "Console]::Write(",
        "[System.Text.Encoding]",
        "[Text.Encoding]",
        "GetBytes(",
        "ToBase64String",
    ):
        assert forbidden not in marker_emission_source


def test_entry_first_marker_and_monotonic_emitter_are_exact() -> None:
    source = _text(ENTRY)
    first_function = source.index("function Write-MrieRule191Marker")
    prefix = source[:first_function]
    _ordered(
        prefix,
        "try {",
        "$script:Rule191MarkerStream = [System.Console]::OpenStandardOutput()",
        "$Rule191MarkerZero = [byte[]] @(",
        "$script:Rule191MarkerStream.Write($Rule191MarkerZero, 0, $Rule191MarkerZero.Length)",
        "$script:Rule191MarkerStream.Flush()",
        "$script:Rule191MarkerStage = 0",
        "$Rule191MarkerZero = $null",
        "catch {",
        "exit 70",
    )
    before_write = prefix[: prefix.index("$script:Rule191MarkerStream.Write(")]
    for forbidden in (
        "[System.Environment]",
        "[System.IO.File]",
        "[System.IO.Directory]",
        "[System.Diagnostics.Stopwatch]::StartNew",
        "Get-Item",
        "Resolve-Path",
        "$args",
    ):
        assert forbidden not in before_write

    emitter = _function_block(source, "Write-MrieRule191Marker")
    _ordered(
        emitter,
        "$script:Rule191MarkerStage -ne ($MarkerIndex - 1)",
        "$MarkerBytes = switch ($MarkerIndex)",
        "$script:Rule191MarkerStream.Write($MarkerBytes, 0, $MarkerBytes.Length)",
        "$script:Rule191MarkerStream.Flush()",
        "$script:Rule191MarkerStage = $MarkerIndex",
    )
    assert emitter.count(".Write(") == 1
    assert emitter.count(".Flush()") == 1
    assert ".Close(" not in emitter and ".Dispose(" not in emitter
    assert "RULE191_MARKER_ORDER_REFUSED" in emitter
    assert "RULE191_MARKER_INDEX_REFUSED" in emitter


def test_entry_marker_calls_and_controlled_return_order_are_exact() -> None:
    source = _text(ENTRY)
    assert source.count("Write-MrieRule191Marker 1") == 1
    for index in range(2, 8):
        assert source.count(f"Write-MrieRule191Marker {index}") == 1
    assert source.count("Write-MrieRule191Marker 8") == 2
    _ordered(
        source,
        "$RawEntryArguments = $null",
        "Write-MrieRule191Marker 1",
        "$script:NormalOutcomePublicationReady = $true",
        "Write-MrieRule191Marker 2",
        "Write-MrieRule191Marker 3",
        "Write-MrieRule191Marker 4",
        "Write-MrieRule191Marker 5",
        "Write-MrieRule191Marker 6",
        "Write-MrieRule191Marker 7",
        "Write-MrieRule191Marker 8",
    )
    assert re.search(
        r"if \(\$script:Rule191MarkerStage -eq 7\) \{\s*"
        r"try \{ Write-MrieRule191Marker 8 \}\s*"
        r"catch \{ exit 70 \}\s*\}\s*exit 2",
        source,
    )
    assert re.search(
        r"try \{ Write-MrieRule191Marker 8 \}\s*"
        r"catch \{ exit 70 \}\s*exit 0",
        source,
    )
    assert "$EmitOutcomeMarkers = ($script:Rule191MarkerStage -eq 5)" in source
    assert "if ($EmitOutcomeMarkers) { Write-MrieRule191Marker 6 }" in source
    assert "if ($EmitOutcomeMarkers) { Write-MrieRule191Marker 7 }" in source
    _ordered(
        source,
        "Write-MrieRule191Marker 5",
        "Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'POST_WORK_HANDOFF'",
        "catch {\n    $Failure = $_",
        "$EmitOutcomeMarkers = ($script:Rule191MarkerStage -eq 5)",
    )
    assert "$PublicationDeadlineMilliseconds = 210000L" in source
    assert "$WorkDeadlineMilliseconds = 180000L" in source
    exit_codes = {int(value) for value in re.findall(r"(?m)^\s*exit\s+([0-9]+)\s*$", source)}
    assert exit_codes <= {0, 2, 70}
    assert {0, 2, 70} <= exit_codes
    assert "STAGE_A_ENTRY_COMPLETE" not in source


def test_entry_is_inert_only_and_has_no_legacy_or_diagnostic_surface() -> None:
    source = _text(ENTRY)
    for forbidden in (
        "RULE99_PUBLIC_OFFICIAL_DOCUMENT_TEXT_EVIDENCE",
        "GITHUB_ACTIONS",
        "MICROSOFT_AZURE_PIPELINES",
        "AWS_CODEBUILD",
        "https://docs.github.com",
        "https://learn.microsoft.com",
        "https://docs.aws.amazon.com",
        "Get-MrieLiveSource",
        "Wait-MrieHttpTask",
        "Assert-MrieHttpDeadline",
        "New-MrieConfiguredHttpObjects",
        "System.Net.Http",
        "HttpClient",
        "HttpClientHandler",
        "HttpRequestMessage",
        "HttpResponseMessage",
        "SendAsync",
        "ReadAsStreamAsync",
        "CancellationToken",
        "CancelAfter",
        "diagnostic_stderr_",
        "raw-child-stderr.bin",
        "phase3d_rule99_public_official_document_text_entry.ps1",
        "phase3d_rule99_public_official_document_text_transport.mjs",
        "BREAKOUT (live).lnk",
    ):
        assert forbidden not in source
    assert source.count("$args") == 1
    assert source.count(MODE) >= 1
    assert MARKER_SCHEMA in source
    assert PLAN_SCHEMA in source
    assert TERMINAL_SCHEMA in source
    assert "Get-MrieInertSource" in source
    assert "[System.IO.MemoryStream]" in source
    assert ".Read(" in source and ".ReadByte(" in source


def test_reference_dfa_accepts_exactly_the_ten_whole_prefixes() -> None:
    for count, boundary in enumerate(MARKER_PREFIX_BOUNDARIES):
        expected_sequence = (
            "EMPTY_PREFIX"
            if count == 0
            else "COMPLETE"
            if count == 9
            else "VALID_WHOLE_RECORD_PREFIX"
        )
        expected_stage = "NONE" if count == 0 else MARKER_STAGES[count - 1]
        observation = _reference_marker_observation((MARKER_STREAM[:boundary],))
        assert observation == {
            "highest_verified_stage": expected_stage,
            "marker_sequence": expected_sequence,
            "stderr_overflow": False,
            "stderr_present": False,
            "stdout_overflow": False,
            "stdout_present": count > 0,
            "stdout_unexpected_material": False,
            "verified_marker_count": count,
        }


def test_reference_dfa_is_chunk_boundary_invariant() -> None:
    expected = _reference_marker_observation((MARKER_STREAM,))
    for split in range(len(MARKER_STREAM) + 1):
        assert _reference_marker_observation(
            (MARKER_STREAM[:split], MARKER_STREAM[split:])
        ) == expected
    assert _reference_marker_observation(
        tuple(MARKER_STREAM[index : index + 1] for index in range(len(MARKER_STREAM)))
    ) == expected


def test_reference_dfa_rejects_every_partial_final_record() -> None:
    prefix = b""
    for record_index, record in enumerate(MARKER_RECORDS):
        for cut in range(1, len(record)):
            observation = _reference_marker_observation((prefix + record[:cut],))
            assert observation["marker_sequence"] == "INVALID"
            assert observation["verified_marker_count"] == record_index
            assert observation["highest_verified_stage"] == (
                "NONE" if record_index == 0 else MARKER_STAGES[record_index - 1]
            )
            assert observation["stdout_overflow"] is False
        prefix += record


def test_reference_dfa_rejects_duplicate_skip_reorder_unknown_and_extra() -> None:
    prefix = b""
    for index, record in enumerate(MARKER_RECORDS):
        duplicate = _reference_marker_observation((prefix + record + record,))
        assert duplicate["marker_sequence"] == "INVALID"
        assert duplicate["verified_marker_count"] == index + 1
        prefix += record

    for index in range(len(MARKER_RECORDS) - 1):
        skipped = b"".join(MARKER_RECORDS[:index] + MARKER_RECORDS[index + 1 :])
        assert _reference_marker_observation((skipped,))["marker_sequence"] == "INVALID"
        reordered_records = list(MARKER_RECORDS)
        reordered_records[index], reordered_records[index + 1] = (
            reordered_records[index + 1],
            reordered_records[index],
        )
        assert (
            _reference_marker_observation((b"".join(reordered_records),))[
                "marker_sequence"
            ]
            == "INVALID"
        )

    for boundary in MARKER_PREFIX_BOUNDARIES[:-1]:
        unknown = MARKER_STREAM[:boundary] + b"UNKNOWN_RULE191_RECORD\n"
        assert _reference_marker_observation((unknown,))["marker_sequence"] == "INVALID"
    extra = _reference_marker_observation((MARKER_STREAM + b"X",))
    assert extra["marker_sequence"] == "INVALID"
    assert extra["stdout_overflow"] is True
    assert extra["verified_marker_count"] == 9


def test_reference_dfa_rejects_altered_binary_overflow_and_stream_loss() -> None:
    for index in range(len(MARKER_STREAM)):
        altered = bytearray(MARKER_STREAM)
        altered[index] ^= 0x01
        assert (
            _reference_marker_observation((bytes(altered),))["marker_sequence"]
            == "INVALID"
        )
    for payload in (b"\xff\xfe\xfd", bytes(range(256)), MARKER_STREAM + b"X" * 100_000):
        assert _reference_marker_observation((payload,))["marker_sequence"] == "INVALID"
    for boundary in MARKER_PREFIX_BOUNDARIES:
        lost = _reference_marker_observation(
            (MARKER_STREAM[:boundary],), stream_lost=True
        )
        assert lost["marker_sequence"] == "INVALID"


def test_reference_stderr_is_presence_and_overflow_only() -> None:
    assert _reference_stderr_observation(tuple()) == {
        "stderr_present": False,
        "stderr_overflow": False,
    }
    for payload in (b"X", b"\xff\xfe\xfd", bytes(range(256)), b"X" * 489):
        assert _reference_stderr_observation((payload,)) == {
            "stderr_present": True,
            "stderr_overflow": False,
        }
    assert _reference_stderr_observation((b"X" * 490,)) == {
        "stderr_present": True,
        "stderr_overflow": True,
    }
    assert _reference_stderr_observation(tuple(b"X" for _ in range(100_000))) == {
        "stderr_present": True,
        "stderr_overflow": True,
    }


def test_transport_contains_exact_binary_protocol_and_streaming_observers() -> None:
    source = _text(TRANSPORT)
    arrays = _js_numeric_array_literals(source)
    expected = tuple(tuple(record) for record in MARKER_RECORDS)
    for marker in expected:
        assert arrays.count(marker) == 1
    assert MARKER_SCHEMA in source
    assert PLAN_SCHEMA in source
    assert TERMINAL_SCHEMA in source
    assert MARKER_STREAM_IDENTITY[1] in source
    for value in ("9", "489", "490"):
        assert value in source
    for helper in (
        "createRule191StdoutObserver",
        "observeRule191StdoutChunk",
        "finalizeRule191StdoutObserver",
        "createRule191StderrObserver",
        "observeRule191StderrChunk",
        "buildRule191TerminalRecord",
    ):
        assert source.count(f"function {helper}") == 1

    stdout_observer = _function_block(source, "observeRule191StdoutChunk")
    stderr_observer = _function_block(source, "observeRule191StderrChunk")
    for block in (stdout_observer, stderr_observer):
        assert "finally" in block
        assert ".fill(0)" in block
        for forbidden in (
            "setEncoding",
            ".toString(",
            "StringDecoder",
            "Buffer.concat",
            "JSON.parse",
            "createHash",
            "writeFile",
            "appendFile",
            "open(",
            "rename(",
            "link(",
        ):
            assert forbidden not in block
    for required in (
        "state.recordIndex >= MARKER_RECORDS.length",
        "const record = MARKER_RECORDS[state.recordIndex]",
        "chunk[index] !== record[state.recordOffset]",
        "state.recordOffset === record.length",
        "state.recordIndex += 1",
        "state.recordOffset = 0",
    ):
        assert required in stdout_observer


def test_transport_process_host_environment_and_argument_vector_are_exact() -> None:
    source = _text(TRANSPORT)
    assert source.count("spawn(") == 1
    assert r"C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" in source
    for token in (
        '"-NoLogo"',
        '"-NoProfile"',
        '"-NonInteractive"',
        '"-ExecutionPolicy"',
        '"Bypass"',
        '"-File"',
        "plan.entry_path",
        '"-Mode"',
        '"-ActionId"',
        '"-Attempt"',
        '"-PlanSha256"',
        "cwd: AUTHORIZED_ROOT",
        "env: environment",
        "shell: false",
        'stdio: ["ignore", "pipe", "pipe"]',
        "windowsHide: true",
    ):
        assert token in source
    for name in EXPECTED_ENVIRONMENT_NAME_ORDER:
        assert name in source
    assert "sameStringArray(Object.keys(environment), ENVIRONMENT_NAMES)" in source
    inventory = re.search(
        r"const ENVIRONMENT_NAMES = Object\.freeze\(\[\s*(.*?)\s*\]\);",
        source,
        flags=re.DOTALL,
    )
    assert inventory is not None
    assert tuple(re.findall(r'"([^"]+)"', inventory.group(1))) == (
        EXPECTED_ENVIRONMENT_NAME_ORDER
    )
    assert (
        "const ENVIRONMENT_DIAGNOSTIC_NAMES = Object.freeze(\n"
        "  ENVIRONMENT_NAMES.map((name) => name.toUpperCase()),\n"
        ");"
    ) in source
    outcome_validator = _function_block(source, "validateOutcomeCommon")
    assert outcome_validator.count(
        "ENVIRONMENT_DIAGNOSTIC_NAMES.includes(name)"
    ) == 2
    assert "ENVIRONMENT_NAMES.includes(name)" not in outcome_validator
    assert "process.env" not in source
    assert ACTION_ID in source
    assert ATTEMPT in source


def test_transport_binds_plan_before_read_and_creates_both_fresh_action_levels() -> None:
    source = _text(TRANSPORT)
    preflight = _function_block(source, "validatePlanAndPreflight")
    _ordered(
        preflight,
        "options.planPath !== EXACT_PLAN_PATH",
        "const planReceipt = await readRegularFileStable(",
    )
    namespace = _function_block(source, "createActionNamespace")
    for required in (
        "const actionIdRoot = path.win32.dirname(plan.action_root)",
        "const expectedActionIdRoot = path.win32.join(ACTION_NAMESPACE_ROOT, ACTION_ID)",
        'await expectAbsent(actionIdRoot, "ACTION_ID_ROOT_NOT_FRESH")',
        "await mkdir(actionIdRoot, { recursive: false })",
        'await expectAbsent(plan.action_root, "ACTION_ROOT_NOT_FRESH")',
        "await mkdir(plan.action_root, { recursive: false })",
    ):
        assert required in namespace
    _ordered(
        namespace,
        'await expectAbsent(actionIdRoot, "ACTION_ID_ROOT_NOT_FRESH")',
        "await mkdir(actionIdRoot, { recursive: false })",
        'await expectAbsent(plan.action_root, "ACTION_ROOT_NOT_FRESH")',
        "await mkdir(plan.action_root, { recursive: false })",
    )


def test_transport_is_inert_only_and_has_no_diagnostic_or_external_surface() -> None:
    source = _text(TRANSPORT)
    for forbidden in (
        "diagnostic_stderr_byte_limit",
        "diagnostic_stderr_path",
        "diagnostic_stderr_pending_path",
        "raw-child-stderr.bin",
        "PREOUTCOME_DIAGNOSTIC",
        "publishSensitiveDiagnostic",
        "f1763d9a4b2c4e08a7516d0c9e2b483f",
        "phase3d_rule99_public_official_document_text_transport.mjs",
        'from "node:dns"',
        'from "node:http"',
        'from "node:https"',
        'from "node:net"',
        'from "node:tls"',
        'from "node:dgram"',
        'from "undici"',
        "fetch(",
        "WebSocket",
        "Worker(",
        "eval(",
        "new Function(",
        "BREAKOUT (live).lnk",
    ):
        assert forbidden not in source
    forbidden_segments = re.search(
        r"const FORBIDDEN_PATH_SEGMENTS = new Set\(\[\s*(.*?)\s*\]\);",
        source,
        flags=re.DOTALL,
    )
    assert forbidden_segments is not None
    assert tuple(re.findall(r'"([^"]+)"', forbidden_segments.group(1))) == (
        PROTECTED_PATH_SEGMENTS
    )
    assert source.count('"old stock app builds"') == 1
    for forbidden_call in ("exec", "execFile", "spawnSync", "fork"):
        assert re.search(
            rf"(?m)^\s*(?:await\s+)?{re.escape(forbidden_call)}\s*\(", source
        ) is None


def test_transport_terminal_is_closed_and_raw_material_cannot_escape() -> None:
    source = _text(TRANSPORT)
    builder = _function_block(source, "buildRule191TerminalRecord")
    expected_fields = {
        "action_id",
        "assurance",
        "attempt",
        "highest_verified_stage",
        "host_close_observed",
        "host_exit_class",
        "host_exit_observed",
        "host_spawn_observed",
        "marker_sequence",
        "mode",
        "outcome_receipt",
        "post_run_bindings_verified",
        "reserved_capture_paths_absent",
        "schema",
        "stderr_overflow",
        "stderr_present",
        "stdout_complete",
        "stdout_present",
        "stdout_overflow",
        "stdout_unexpected",
        "terminal_disposition",
        "verified_record_count",
    }
    for required in expected_fields:
        assert required in builder
    returned = builder[builder.rindex("return {") : builder.rindex("};")]
    actual_fields = set(re.findall(r"(?m)^\s{4}([a-z_]+):", returned))
    assert actual_fields == expected_fields
    for value in MARKER_SEQUENCE_STATES | set(MARKER_STAGES) | {"NONE"}:
        assert value in source
    for value in (
        "CODE_0",
        "CODE_2",
        "CODE_70",
        "OTHER_CODE",
        "SIGNAL_ONLY",
        "AMBIGUOUS",
        "NOT_OBSERVED",
        "ABSENT",
        "EXACT_BOUND_SUCCESS",
        "EXACT_BOUND_REFUSAL",
        "PRESENT_UNPROVED",
        "READ_FAILURE",
    ):
        assert value in source
    for forbidden in (
        "stdout_byte_count",
        "stdout_sha256",
        "stdout_path",
        "stderr_byte_count",
        "stderr_sha256",
        "stderr_path",
        "child_pid",
        "exception_message",
        "stack",
        "duration",
        "timestamp",
    ):
        assert forbidden not in builder


def test_transport_success_predicate_requires_markers_outcome_close_and_absence() -> None:
    source = _text(TRANSPORT)
    builder = _function_block(source, "buildRule191TerminalRecord")
    for required in (
        'marker.sequence === "COMPLETE"',
        "marker.verifiedCount === ENTRY_MARKER_COUNT",
        'marker.highestStage === "CONTROLLED_RETURN_READY"',
        "processState.stdout.endObserved",
        "processState.stdout.closeObserved",
        "!processState.stdout.streamErrorObserved",
        "!processState.stdout.unexpected",
        "!processState.stdout.overflow",
        "processState.stderr.endObserved",
        "processState.stderr.closeObserved",
        "!processState.stderr.streamErrorObserved",
        "!processState.stderr.present",
        "!processState.stderr.overflow",
        "processState.spawnObserved",
        "!processState.spawnErrorObserved",
        "processState.exitObserved",
        "processState.closeObserved",
        "!processState.signalObserved",
        "!processState.cancelRequested",
        "!processState.terminationRequested",
        "!processState.outerDeadlineExpired",
        'exitClass === "CODE_0"',
        'outcomeReceipt === "EXACT_BOUND_SUCCESS"',
        'exitClass === "CODE_2"',
        'outcomeReceipt === "EXACT_BOUND_REFUSAL"',
        "sentinelsAbsent",
        "postRunBindingsVerified",
    ):
        assert required in builder
    _ordered(
        builder,
        "const markerComplete",
        "const streamContractComplete",
        "const processContractComplete",
        'let terminalDisposition = "TRANSPORT_REFUSAL"',
        "return {",
    )


def test_entry_and_transport_bind_absent_claims_as_exact_not_applicable_tuples() -> None:
    entry = _text(ENTRY)
    emergency = entry[
        entry.index("$OutcomeJson = (") : entry.index("$OutcomeBytes =", entry.index("$OutcomeJson = ("))
    ]
    for required in (
        '\"evidence_byte_count\":0',
        '\"evidence_path\":\"\"',
        '\"evidence_sha256\":\"NOT_APPLICABLE\"',
        '\"intent_byte_count\":0',
        '\"intent_path\":\"\"',
        '\"intent_sha256\":\"NOT_APPLICABLE\"',
    ):
        assert required in emergency
    for required in (
        "$EvidencePathValue = ''; $EvidenceCount = 0L; $EvidenceSha = 'NOT_APPLICABLE'",
        "$IntentPathValue = ''; $IntentCount = 0L; $IntentSha = 'NOT_APPLICABLE'",
    ):
        assert required in entry

    transport = _text(TRANSPORT)
    common = _function_block(transport, "validateOutcomeCommon")
    exact_bindings = common[common.index("const exact = {") : common.index("};", common.index("const exact = {"))]
    assert "evidence_path:" not in exact_bindings
    assert "intent_path:" not in exact_bindings
    claimed = _function_block(transport, "validateClaimedFile")
    for required in (
        "claimedPath",
        "finalPath",
        "byteCount === 0",
        'claimedPath !== ""',
        'sha256 !== "NOT_APPLICABLE"',
        "await expectAbsent(finalPath",
        "claimedPath !== finalPath",
        "assertUpperSha256(sha256",
        "await verifyFileIdentity(",
    ):
        assert required in claimed
    receipt = _function_block(transport, "observeOutcomeReceipt")
    for required in (
        "outcome.intent_path",
        "plan.intent_path",
        "outcome.intent_byte_count",
        "outcome.intent_sha256",
        "outcome.evidence_path",
        "plan.evidence_path",
        "outcome.evidence_byte_count",
        "outcome.evidence_sha256",
    ):
        assert required in receipt
    for required in (
        "validateClosedEnvironmentTuple",
        "validateClosedInertOutcomeTuple",
        "const exactLaunchRefusal",
        "const unavailableLaunchRefusal",
        "const controlledRefusal",
        'outcome.refusal_code !== "LAUNCH_SHA256_BINDING_INVALID"',
        'return "EXACT_BOUND_REFUSAL"',
    ):
        assert required in receipt or required in transport
    assert "earlyRefusalTuple" not in receipt


def test_transport_uses_one_absolute_epoch_and_waits_for_all_stream_completion() -> None:
    source = _text(TRANSPORT)
    runner = _function_block(source, "runRule99PublicOfficialDocumentTextTransport")
    host = _function_block(source, "runHost")
    assert runner.count("performance.now()") == 1
    for required in (
        "validatePlanAndPreflight(options, actionStarted)",
        "createActionNamespace(context.plan, actionStarted)",
        "context.options,\n      actionStarted,",
    ):
        assert required in runner
    for required in (
        "absoluteRemainingMilliseconds(actionStarted, HOST_CANCELLATION_DEADLINE_SECONDS)",
        "absoluteRemainingMilliseconds(actionStarted, HOST_TERMINATION_DEADLINE_SECONDS)",
        "absoluteRemainingMilliseconds(actionStarted, OUTER_DEADLINE_SECONDS)",
        "stdoutEndPromise",
        "stdoutClosePromise",
        "stderrEndPromise",
        "stderrClosePromise",
        "Promise.all([",
    ):
        assert required in host
    completion = host[host.index("Promise.all([") :]
    for required in (
        "closePromise",
        "stdoutEndPromise",
        "stdoutClosePromise",
        "stderrEndPromise",
        "stderrClosePromise",
    ):
        assert required in completion
    assert "await Promise.resolve()" not in host


def test_transport_revalidates_all_bound_inputs_after_host_before_terminalization() -> None:
    source = _text(TRANSPORT)
    revalidation = _function_block(source, "verifyPostRunBindings")
    for required in (
        "actionStarted",
        "context.plan.plan_path",
        "context.options.planSha256",
        "context.plan.entry_path",
        "context.plan.entry_byte_count",
        "context.plan.entry_sha256",
        "context.plan.transport_path",
        "context.plan.transport_byte_count",
        "context.plan.transport_sha256",
        "context.plan.fixture_path",
        "context.plan.fixture_byte_count",
        "context.plan.fixture_sha256",
    ):
        assert required in revalidation
    assert re.search(
        r"assertBeforeDeadline\(\s*actionStarted,\s*"
        r"HOST_TERMINATION_DEADLINE_SECONDS,",
        revalidation,
    )
    runner = _function_block(source, "runRule99PublicOfficialDocumentTextTransport")
    _ordered(
        runner,
        "await runHost(",
        "verifyPostRunBindings(context, actionStarted)",
        "finalizeRule191StdoutObserver",
        "observeOutcomeReceipt(",
        "captureSentinelsAbsent(",
        "buildRule191TerminalRecord(",
        "publishTerminalCreateOnce(",
    )
    assert "postRunBindingsVerified" in runner
    publisher = _function_block(source, "publishTerminalCreateOnce")
    assert "actionStarted" in publisher
    assert re.search(
        r"assertBeforeDeadline\(\s*actionStarted,\s*OUTER_DEADLINE_SECONDS,",
        publisher,
    )
    post_unlink = publisher[publisher.index("await unlink(plan.terminal_pending_path)") :]
    assert post_unlink.count("assertBeforeDeadline(") == 2
    _ordered(
        post_unlink,
        "await unlink(plan.terminal_pending_path)",
        "assertBeforeDeadline(",
        "const finalSingleLink",
        "const readback",
        "assertBeforeDeadline(",
        "return { byteCount, sha256 }",
    )
    assert "publishTerminalCreateOnce(\n      context.plan,\n      terminalRecord,\n      actionStarted," in runner


def test_rule191_plan_is_exact_canonical_rule177_successor() -> None:
    current_raw, current = _load_canonical_ascii_plan(RULE191_PLAN)
    predecessor_raw, predecessor = _load_canonical_ascii_plan(RULE177_PLAN)
    assert (
        len(predecessor_raw),
        hashlib.sha256(predecessor_raw).hexdigest().upper(),
    ) == RULE177_PLAN_IDENTITY
    assert RULE191_PLAN_IDENTITY is not None, "PENDING_RULE191_PLAN_IDENTITY"
    assert (
        len(current_raw),
        hashlib.sha256(current_raw).hexdigest().upper(),
    ) == RULE191_PLAN_IDENTITY
    assert len(predecessor) == 69
    assert len(current) == 70
    assert set(current) == (
        set(predecessor) - RULE191_REMOVED_PLAN_KEYS | RULE191_ADDED_PLAN_KEYS
    )
    assert set(predecessor) - set(current) == RULE191_REMOVED_PLAN_KEYS
    assert set(current) - set(predecessor) == RULE191_ADDED_PLAN_KEYS
    changed_shared = {
        key
        for key in set(predecessor) & set(current)
        if predecessor[key] != current[key]
    }
    assert changed_shared == RULE191_CHANGED_SHARED_PLAN_KEYS
    for key in RULE191_REMOVED_PLAN_KEYS:
        assert key not in current

    assert current["action_id"] == ACTION_ID
    assert current["attempt"] == ATTEMPT
    assert current["mode"] == MODE
    assert current["schema"] == PLAN_SCHEMA
    assert current["terminal_schema"] == TERMINAL_SCHEMA
    assert current["entry_marker_schema"] == MARKER_SCHEMA
    assert current["entry_marker_count"] == 9
    assert current["entry_marker_aggregate_byte_count"] == 489
    assert current["entry_marker_aggregate_sha256"] == MARKER_STREAM_IDENTITY[1]
    assert current["entry_work_deadline_seconds"] == 180
    assert current["entry_publication_deadline_seconds"] == 210
    assert (
        current["entry_publication_deadline_seconds"]
        - current["entry_work_deadline_seconds"]
        == 30
    )
    assert current["plan_path"] == str(RULE191_PLAN)
    assert current["action_root"] == str(RULE191_ACTION_ROOT)
    assert current["entry_path"] == str(ENTRY)
    assert current["transport_path"] == str(TRANSPORT)
    assert RULE191_ENTRY_IDENTITY is not None, "PENDING_RULE191_ENTRY_IDENTITY"
    assert RULE191_TRANSPORT_IDENTITY is not None, "PENDING_RULE191_TRANSPORT_IDENTITY"
    assert (current["entry_byte_count"], current["entry_sha256"]) == RULE191_ENTRY_IDENTITY
    assert (
        current["transport_byte_count"],
        current["transport_sha256"],
    ) == RULE191_TRANSPORT_IDENTITY
    assert (current["fixture_byte_count"], current["fixture_sha256"]) == LEGACY_IDENTITIES[
        FIXTURE
    ]
    assert _identity(FIXTURE) == LEGACY_IDENTITIES[FIXTURE]

    path_values = [current[key] for key in RULE191_PATH_KEYS]
    assert len(RULE191_PATH_KEYS) == 19
    assert len({str(value).casefold() for value in path_values}) == 19
    assert current["fixture_path"].casefold() not in {
        str(value).casefold() for value in path_values
    }
    for key in RULE191_RESERVED_CAPTURE_KEYS:
        assert not Path(str(current[key])).exists()
    assert not RULE191_ACTION_ID_ROOT.exists()
    assert not RULE191_ACTION_ROOT.exists()


def test_plan_and_transport_reserve_capture_paths_without_opening_them() -> None:
    _, plan = _load_canonical_ascii_plan(RULE191_PLAN)
    source = _text(TRANSPORT)
    for key in RULE191_RESERVED_CAPTURE_KEYS:
        assert key in source
        value = str(plan[key])
        assert value.endswith(".bin") or value.endswith(".bin.pending")
        assert not Path(value).exists()
        for operation in (
            "open",
            "writeFile",
            "appendFile",
            "rename",
            "link",
            "unlink",
        ):
            assert re.search(
                rf"{operation}\s*\([^;]{{0,512}}plan\.{re.escape(key)}\b",
                source,
                flags=re.DOTALL,
            ) is None
    sentinel_check = _function_block(source, "captureSentinelsAbsent")
    for key in RULE191_RESERVED_CAPTURE_KEYS:
        assert f"plan.{key}" in sentinel_check
    assert "await expectAbsent(candidate" in sentinel_check
    assert "reserved_capture_paths_absent" in source


def test_legacy_rule174_rule177_and_fixture_objects_remain_byte_exact() -> None:
    for path, expected in LEGACY_IDENTITIES.items():
        assert _identity(path) == expected
    fresh_entry = _text(ENTRY)
    fresh_transport = _text(TRANSPORT)
    for source in (fresh_entry, fresh_transport):
        assert "f1763d9a4b2c4e08a7516d0c9e2b483f" not in source
        assert "5EDB30E3E3A9160A582232FA1DB99E9828FFF733375631DD639D9CAFAC789B28" not in source
