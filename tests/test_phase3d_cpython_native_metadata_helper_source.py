from __future__ import annotations

import base64
import hashlib
import json
import re
import pytest
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType


ROOT = Path(__file__).resolve().parents[1]
TRANSPORT = ROOT / "scripts" / "phase3d_cpython_native_metadata_helper_source_transport.mjs"
ENTRY = ROOT / "scripts" / "phase3d_cpython_native_metadata_helper_source_entry.ps1"
VERIFIER = ROOT / "scripts" / "phase3d_cpython_native_metadata_helper_raw_verifier.ps1"
PUBLISHER = ROOT / "scripts" / "phase3d_cpython_native_metadata_helper_publisher.ps1"
FIXTURE = (
    ROOT
    / "tests"
    / "fixtures"
    / "phase3d_cpython_native_metadata_helper_inert_envelope.v1.json"
)
ATTRIBUTES = ROOT / ".gitattributes"
SECURITY_GATE = ROOT / "scripts" / "security_check.ps1"

_GOVERNED_SOURCE_IDENTITIES = MappingProxyType(
    {
        ATTRIBUTES: (
            543,
            "A6087FDFB73BA5745B623DDE6059ABF43059E382B9888A486609D26E309D37B1",
        ),
        SECURITY_GATE: (
            640_800,
            "CD40DF8164E89FA17B5CC2750152D050CB5B7038D7A411F6CD8A588713EA0DB0",
        ),
        FIXTURE: (
            587,
            "3C5BBD5F96D29C6822A82B7EBAC78BA3126E4673C3B42723339F8A7B061EAC47",
        ),
        ENTRY: (
            179_213,
            "12DE2703B18E872C9031FC1904771A9525E406F2CE43DA701FA57496A9C82975",
        ),
        TRANSPORT: (
            115_821,
            "2FA1ADBE13AF1A7F0D828D2E7A6E9310E93A8FF74A272DC685E9B557F8EDB642",
        ),
        VERIFIER: (
            382_120,
            "E3990EB748CB5D286C0A55E55318EB35E0CA7D6D8FBBBEA39FB1F38EEF25FB8D",
        ),
        PUBLISHER: (
            121_746,
            "B840EE528B5BC9A627BD162FBDD48AB08C882E81D71DF48D3AA01CF5D40C0EB8",
        ),
    }
)


@dataclass(frozen=True, slots=True)
class _FrozenSourceSnapshot:
    path: Path
    raw: bytes
    text: str
    byte_count: int
    sha256: str


def _read_initial_source_snapshot(path: Path) -> _FrozenSourceSnapshot:
    expected_byte_count, expected_sha256 = _GOVERNED_SOURCE_IDENTITIES[path]
    with path.open("rb") as stream:
        raw = stream.read(expected_byte_count + 1)
    assert len(raw) == expected_byte_count, (path, len(raw), expected_byte_count)
    sha256 = hashlib.sha256(raw).hexdigest().upper()
    assert sha256 == expected_sha256, (path, sha256, expected_sha256)
    assert not raw.startswith(b"\xef\xbb\xbf"), path
    assert b"\x00" not in raw, path
    text = raw.decode("utf-8", errors="strict")
    assert text.encode("utf-8", errors="strict") == raw, path
    return _FrozenSourceSnapshot(
        path=path,
        raw=raw,
        text=text,
        byte_count=expected_byte_count,
        sha256=expected_sha256,
    )


_FROZEN_SOURCE_SNAPSHOTS = MappingProxyType(
    {
        path: _read_initial_source_snapshot(path)
        for path in _GOVERNED_SOURCE_IDENTITIES
    }
)

SCHEMA = "mrie.phase3d.native_metadata_helper_project_source.v1"
RECORD_NAMES = [
    "phase3d_cpython_native_metadata_helper.cs",
    "phase3d_cpython_native_metadata_helper.dll",
    "phase3d_cpython_native_metadata_helper_build_provenance.json",
]
SCRIPT_PATHS = (TRANSPORT, ENTRY, VERIFIER, PUBLISHER)
EXACT_EVIDENCE_LEAVES = (
    "entry-clock-started.json",
    "entry-clock-accepted.json",
    "raw-verification-result.json",
    "publication-manifest.json",
    "entry-terminal.json",
    "transport-terminal.json",
)
STALE_EVIDENCE_LEAVES = (
    "source-" + "entry-clock-started.json",
    "source-" + "entry-clock-accepted.json",
    "raw_" + "verification_result.json",
    "publication_" + "manifest.json",
    "source-" + "entry-terminal.json",
    "source-" + "transport-terminal.json",
)


def _source(path: Path) -> str:
    return _FROZEN_SOURCE_SNAPSHOTS[path].text


def _source_bytes(path: Path) -> bytes:
    return _FROZEN_SOURCE_SNAPSHOTS[path].raw


def _read_final_drift_snapshot(path: Path) -> bytes:
    """Perform the sole closing reread for final identity drift detection."""

    expected_byte_count, _ = _GOVERNED_SOURCE_IDENTITIES[path]
    with path.open("rb") as stream:
        return stream.read(expected_byte_count + 1)


def _powershell_newline_length(source: str, index: int) -> int:
    """Return one physical newline width at ``index`` or zero."""

    if source.startswith("\r\n", index):
        return 2
    if source.startswith("\r", index) or source.startswith("\n", index):
        return 1
    return 0


def _powershell_lexical_inventory(
    source: str,
) -> tuple[
    str,
    list[tuple[str, int, int]],
    list[tuple[str, int, int]],
    list[tuple[str, str, str, int, int]],
]:
    """Lex PowerShell without hiding executable interpolation subexpressions.

    The returned executable view preserves every source offset and physical
    newline.  Ordinary string text and comments are masked, but ``$(...)`` in
    double-quoted strings and expandable here-strings is recursively lexed as
    code.  Literal here-strings and single-quoted strings remain wholly inert.
    The companion inventories bind exact literal, interpolation, and variable
    token offsets so a quoted command target or braced variable cannot vanish
    behind the executable view.
    """

    output = [character if character in "\r\n" else " " for character in source]
    literals: list[tuple[str, int, int]] = []
    subexpressions: list[tuple[str, int, int]] = []
    variables: list[tuple[str, str, str, int, int]] = []

    def emit(index: int) -> None:
        folded = source[index].casefold()
        assert len(folded) == 1, (
            "Executable PowerShell contains a non-layout-preserving case fold.",
            index,
            source[index],
        )
        output[index] = folded

    def emit_range(start: int, end: int) -> None:
        for offset in range(start, end):
            if source[offset] not in "\r\n":
                emit(offset)

    def record_variable(index: int, context: str) -> int:
        if source.startswith("$(", index):
            return index
        if source.startswith("${", index):
            closing = source.find("}", index + 2)
            assert closing >= 0, ("Unterminated braced PowerShell variable", index)
            name = source[index + 2 : closing]
            assert re.fullmatch(
                r"(?:[A-Za-z_][A-Za-z0-9_]*:)?[A-Za-z_][A-Za-z0-9_]*",
                name,
                re.ASCII,
            ), ("Noncanonical braced PowerShell variable", index, name)
            end = closing + 1
            variables.append((source[index:end], name, context, index, end))
            return end
        match = re.match(
            r"\$(?:(?:[A-Za-z_][A-Za-z0-9_]*:)?[A-Za-z_][A-Za-z0-9_]*|[_?\$^])",
            source[index:],
            re.ASCII,
        )
        if match is None:
            return index
        end = index + match.end()
        raw = source[index:end]
        variables.append((raw, raw[1:], context, index, end))
        return end

    def scan_block_comment(index: int) -> int:
        depth = 1
        index += 2
        while index < len(source):
            if source.startswith("<#", index):
                depth += 1
                index += 2
                continue
            if source.startswith("#>", index):
                depth -= 1
                index += 2
                if depth == 0:
                    return index
                continue
            index += 1
        raise AssertionError(("Unterminated PowerShell block comment", index))

    def scan_single_quoted(index: int) -> int:
        start = index
        index += 1
        while index < len(source):
            if source.startswith("''", index):
                index += 2
                continue
            if source[index] == "'":
                index += 1
                literals.append(("SINGLE_QUOTED_STRING", start, index))
                return index
            index += 1
        raise AssertionError(("Unterminated PowerShell single-quoted string", start))

    def scan_code(
        index: int,
        parenthesis_depth: int = 0,
        context: str = "CODE",
    ) -> int:
        while index < len(source):
            character = source[index]
            if character in "\r\n":
                index += 1
                continue
            if character == "`":
                emit(index)
                assert index + 1 < len(source), (
                    "Unterminated PowerShell executable escape.",
                    index,
                )
                newline_length = _powershell_newline_length(source, index + 1)
                index += 1 + (newline_length if newline_length else 1)
                continue
            if source.startswith("<#", index):
                index = scan_block_comment(index)
                continue
            if character == "#":
                newline = index
                while newline < len(source) and source[newline] not in "\r\n":
                    newline += 1
                index = newline
                continue
            if source.startswith("@'", index) or source.startswith('@"', index):
                index = scan_here_string(index, source[index + 1] == '"')
                continue
            if character == "'":
                index = scan_single_quoted(index)
                continue
            if character == '"':
                index = scan_double_quoted(index)
                continue
            if character == "$":
                record_variable(index, context)
            if parenthesis_depth > 0 and character == "(":
                parenthesis_depth += 1
            elif parenthesis_depth > 0 and character == ")":
                parenthesis_depth -= 1
                emit(index)
                index += 1
                if parenthesis_depth == 0:
                    return index
                continue
            emit(index)
            index += 1
        assert parenthesis_depth == 0, ("Unterminated PowerShell subexpression", context)
        return index

    def scan_double_quoted(index: int) -> int:
        start = index
        index += 1
        while index < len(source):
            character = source[index]
            if character == "`":
                assert index + 1 < len(source), (
                    "Unterminated PowerShell double-quoted escape.",
                    index,
                )
                newline_length = _powershell_newline_length(source, index + 1)
                index += 1 + (newline_length if newline_length else 1)
                continue
            if source.startswith('""', index):
                index += 2
                continue
            if character == '"':
                index += 1
                literals.append(("DOUBLE_QUOTED_STRING", start, index))
                return index
            if source.startswith("$(", index):
                subexpression_start = index
                emit_range(index, index + 2)
                index = scan_code(
                    index + 2,
                    1,
                    "DOUBLE_QUOTED_STRING_SUBEXPRESSION",
                )
                subexpressions.append(
                    ("DOUBLE_QUOTED_STRING", subexpression_start, index)
                )
                continue
            if character == "$":
                variable_end = record_variable(index, "DOUBLE_QUOTED_STRING")
                if variable_end > index:
                    index = variable_end
                    continue
            index += 1
        raise AssertionError(("Unterminated PowerShell double-quoted string", start))

    def scan_here_string(index: int, expandable: bool) -> int:
        start = index
        assert _powershell_newline_length(source, index + 2) > 0, (
            "PowerShell here-string opener must end at its physical line.",
            index,
        )
        terminator = '"@' if expandable else "'@"
        index += 2
        while index < len(source):
            terminator_end = index + 2
            if (
                (index == 0 or source[index - 1] in "\r\n")
                and source.startswith(terminator, index)
                and (
                    terminator_end == len(source)
                    or _powershell_newline_length(source, terminator_end) > 0
                )
            ):
                kind = "EXPANDABLE_HERE_STRING" if expandable else "LITERAL_HERE_STRING"
                literals.append((kind, start, terminator_end))
                return terminator_end
            if expandable and source[index] == "`":
                assert index + 1 < len(source), (
                    "Unterminated PowerShell expandable-here escape.",
                    index,
                )
                newline_length = _powershell_newline_length(source, index + 1)
                index += 1 + (newline_length if newline_length else 1)
                continue
            if expandable and source.startswith("$(", index):
                subexpression_start = index
                emit_range(index, index + 2)
                index = scan_code(
                    index + 2,
                    1,
                    "EXPANDABLE_HERE_STRING_SUBEXPRESSION",
                )
                subexpressions.append(
                    ("EXPANDABLE_HERE_STRING", subexpression_start, index)
                )
                continue
            if expandable and source[index] == "$":
                variable_end = record_variable(index, "EXPANDABLE_HERE_STRING")
                if variable_end > index:
                    index = variable_end
                    continue
            index += 1
        raise AssertionError(("Unterminated PowerShell here-string", start, terminator))

    assert scan_code(0) == len(source)
    literals.sort(key=lambda item: (item[1], item[2]))
    subexpressions.sort(key=lambda item: (item[1], item[2]))
    variables.sort(key=lambda item: (item[3], item[4]))
    return "".join(output), literals, subexpressions, variables


def _powershell_code_view(source: str) -> str:
    """Return the layout-preserving executable PowerShell surface."""

    return _powershell_lexical_inventory(source)[0]


def _powershell_literal_tokens(source: str) -> list[tuple[str, int, int]]:
    return _powershell_lexical_inventory(source)[1]


def _powershell_interpolation_subexpressions(
    source: str,
) -> list[tuple[str, str, int, int]]:
    return [
        (kind, source[start:end], start, end)
        for kind, start, end in _powershell_lexical_inventory(source)[2]
    ]


def _powershell_variable_tokens(
    source: str,
) -> list[tuple[str, str, str, int, int]]:
    return _powershell_lexical_inventory(source)[3]


def _powershell_structural_view(source: str) -> str:
    """Collapse code whitespace while preserving exact literal-token identities."""

    code = _powershell_joined_code_view(source)
    output: list[str] = []
    cursor = 0
    for kind, start, end in _powershell_literal_tokens(source):
        if start < cursor:
            assert end <= cursor, ("Partially overlapping PowerShell literals", start, end)
            continue
        output.append(code[cursor:start])
        encoded = source[start:end].encode("utf-8").hex().upper()
        output.append(f"<MRIE_{kind}:{encoded}>")
        cursor = end
    output.append(code[cursor:])
    return re.sub(r"\s+", "", "".join(output))


def _powershell_structural_count(source: str, fragment: str) -> int:
    """Count one code-plus-literal fragment without treating literals as code."""

    structural_fragment = _powershell_structural_view(fragment)
    assert structural_fragment, fragment
    return _powershell_structural_view(source).count(structural_fragment)


def _powershell_exact_literal_inventory(
    source: str,
) -> list[tuple[str, str, int, int]]:
    return [
        (kind, source[start:end], start, end)
        for kind, start, end in _powershell_literal_tokens(source)
    ]


def _powershell_invocation_inventory(
    source: str,
) -> list[tuple[str, str, str, int]]:
    """Return every executable call or dot-source operator and its exact target."""

    code = _powershell_joined_code_view(source)
    literals = {start: (kind, end) for kind, start, end in _powershell_literal_tokens(source)}

    def assert_target_terminated(end: int, operator: str, offset: int) -> None:
        assert end >= len(source) or source[end].isspace() or source[end] in ";|&)}", (
            "Compound invocation target",
            operator,
            source[offset : min(len(source), end + 80)],
        )

    def is_dot_source(offset: int) -> bool:
        line_start = source.rfind("\n", 0, offset) + 1
        previous = offset - 1
        while previous >= line_start and code[previous].isspace():
            previous -= 1
        if previous < line_start:
            continuation = line_start - 2
            if continuation >= 0 and source[continuation] == "\r":
                continuation -= 1
            while continuation >= 0 and source[continuation] in " \t":
                continuation -= 1
            if continuation < 0 or source[continuation] != chr(96):
                return True
            previous = continuation - 1
            while previous >= 0 and code[previous].isspace():
                previous -= 1
            line_start = code.rfind("\n", 0, previous + 1) + 1
        if previous < 0:
            return True
        if code[previous] in "=;|{(,":
            return True
        word_end = previous + 1
        while previous >= line_start and re.match(
            r"[A-Za-z0-9_-]", code[previous], re.ASCII
        ):
            previous -= 1
        return code[previous + 1 : word_end].casefold() in {"return", "throw"}

    operators: list[tuple[str, int]] = [
        ("CALL", match.start())
        for match in re.finditer(r"&", code, re.ASCII)
    ]
    operators.extend(
        (
            "DOT_SOURCE",
            match.start("operator"),
        )
        for match in re.finditer(
            r"(?<![.0-9])(?P<operator>\.)(?=\s)",
            code,
            re.ASCII,
        )
        if is_dot_source(match.start("operator"))
    )
    inventory: list[tuple[str, str, str, int]] = []
    for operator, offset in sorted(operators, key=lambda item: item[1]):
        target = offset + 1
        while target < len(source):
            if source[target].isspace():
                target += 1
                continue
            if source[target] == chr(96):
                newline_length = _powershell_newline_length(source, target + 1)
                assert newline_length > 0, (
                    "Non-continuation escape before invocation target",
                    operator,
                    offset,
                )
                target += 1 + newline_length
                continue
            break
        assert target < len(source), ("Invocation target missing", operator, offset)
        if target in literals:
            kind, end = literals[target]
            assert_target_terminated(end, operator, offset)
            inventory.append((operator, "LITERAL", source[target:end], offset))
            continue
        variable = re.match(
            r"\$(?:\{(?:(?:[A-Za-z_][A-Za-z0-9_]*):)?"
            r"[A-Za-z_][A-Za-z0-9_]*\}|"
            r"(?:(?:[A-Za-z_][A-Za-z0-9_]*):)?[A-Za-z_][A-Za-z0-9_]*)",
            source[target:],
            re.ASCII,
        )
        if variable is not None:
            assert_target_terminated(target + variable.end(), operator, offset)
            inventory.append((operator, "VARIABLE", variable.group(0), offset))
            continue
        bare = re.match(
            r"[A-Za-z_][A-Za-z0-9_.-]*(?:\\"
            r"[A-Za-z_][A-Za-z0-9_.-]*)?",
            source[target:],
            re.ASCII,
        )
        assert bare is not None, ("Dynamic invocation target", operator, source[target:target + 80])
        assert target + bare.end() >= len(source) or source[target + bare.end()] not in "\\/:", (
            "Multi-qualified or path invocation target",
            operator,
            source[target : target + 80],
        )
        assert_target_terminated(target + bare.end(), operator, offset)
        inventory.append((operator, "BARE", bare.group(0), offset))
    return inventory


def _powershell_executable_word_offsets(source: str, word: str) -> list[int]:
    """Return every executable occurrence of one exact PowerShell word."""

    assert re.fullmatch(r"[A-Za-z_][A-Za-z0-9_-]*", word, re.ASCII)
    code = _powershell_joined_code_view(source)
    return [
        match.start()
        for match in re.finditer(
            rf"(?<![A-Za-z0-9_:-]){re.escape(word)}(?![A-Za-z0-9_:-])",
            code,
            re.IGNORECASE | re.ASCII,
        )
    ]


def _powershell_bare_command_head_inventory(
    source: str,
) -> list[tuple[str, str, str, int]]:
    """Inventory every bare word occupying an accepted command-head position."""

    code = _powershell_joined_code_view(source)
    callables = _powershell_callable_spans(source)
    language_words = {
        "begin",
        "break",
        "catch",
        "class",
        "continue",
        "data",
        "do",
        "dynamicparam",
        "else",
        "elseif",
        "end",
        "exit",
        "filter",
        "finally",
        "for",
        "foreach",
        "from",
        "function",
        "if",
        "in",
        "param",
        "process",
        "return",
        "switch",
        "throw",
        "trap",
        "try",
        "until",
        "using",
        "while",
    }
    previous_nonspace: list[int] = []
    physical_line_start: list[int] = []
    last_nonspace = -1
    current_line_start = 0
    for offset, character in enumerate(code):
        previous_nonspace.append(last_nonspace)
        physical_line_start.append(current_line_start)
        if not character.isspace():
            last_nonspace = offset
        if character == "\n":
            current_line_start = offset + 1
    records: list[tuple[str, str, str, int]] = []
    for match in re.finditer(
        r"(?:[A-Za-z_][A-Za-z0-9_.-]*\\"
        r"[A-Za-z_][A-Za-z0-9_-]*|[A-Za-z_][A-Za-z0-9_-]*)",
        code,
        re.ASCII,
    ):
        start = match.start()
        if start > 0 and code[start - 1] in "$.:[]'\"":
            continue
        line_start = physical_line_start[start]
        previous_offset = previous_nonspace[start]
        at_line_start = previous_offset < line_start
        previous = code[previous_offset] if previous_offset >= 0 else ""
        previous_word = ""
        if previous and re.match(r"[A-Za-z0-9_-]", previous, re.ASCII):
            word_start = previous_offset
            while word_start > 0 and re.match(
                r"[A-Za-z0-9_-]", code[word_start - 1], re.ASCII
            ):
                word_start -= 1
            previous_word = code[word_start : previous_offset + 1]
        doubled_operator = (
            previous_offset > 0
            and previous in "&|"
            and code[previous_offset - 1] == previous
        )
        collection_expression = (
            previous == "("
            and previous_offset > 0
            and code[previous_offset - 1] in "$@"
        )
        command_position = (
            at_line_start
            or previous in ";|{}=(,"
            or doubled_operator
            or collection_expression
            or (
                previous_word.casefold() in {"return", "throw"}
            )
        )
        if not command_position:
            continue
        if previous == "&" and not doubled_operator:
            continue
        if previous == ".":
            continue
        containing = [
            record for record in callables if record[4] < start < record[5]
        ]
        owner = (
            min(containing, key=lambda record: record[5] - record[4])[2]
            if containing
            else "<TOP_LEVEL>"
        )
        head = source[match.start() : match.end()]
        kind = "LANGUAGE" if head.casefold() in language_words else "BARE"
        records.append((head, kind, owner, start))
    return records


def _powershell_noncanonical_command_head_records(
    source: str,
) -> list[tuple[str, str, int]]:
    """Report command-position spellings outside the accepted head grammar."""

    code = _powershell_joined_code_view(source)
    language_words = {
        "begin",
        "break",
        "catch",
        "class",
        "continue",
        "data",
        "do",
        "dynamicparam",
        "else",
        "elseif",
        "end",
        "exit",
        "filter",
        "finally",
        "for",
        "foreach",
        "from",
        "function",
        "if",
        "in",
        "param",
        "process",
        "return",
        "switch",
        "throw",
        "trap",
        "try",
        "until",
        "using",
        "while",
    }
    previous_nonspace: list[int] = []
    physical_line_start: list[int] = []
    last_nonspace = -1
    current_line_start = 0
    for offset, character in enumerate(code):
        previous_nonspace.append(last_nonspace)
        physical_line_start.append(current_line_start)
        if not character.isspace():
            last_nonspace = offset
        if character == "\n":
            current_line_start = offset + 1

    square_depth: list[int] = []
    current_square_depth = 0
    for character in code:
        square_depth.append(current_square_depth)
        if character == "[":
            current_square_depth += 1
        elif character == "]" and current_square_depth > 0:
            current_square_depth -= 1

    def is_command_position(start: int) -> bool:
        previous_offset = previous_nonspace[start]
        line_start = physical_line_start[start]
        at_line_start = previous_offset < line_start
        previous = code[previous_offset] if previous_offset >= 0 else ""
        previous_word = ""
        if previous and re.match(r"[A-Za-z0-9_-]", previous, re.ASCII):
            word_start = previous_offset
            while word_start > 0 and re.match(
                r"[A-Za-z0-9_-]", code[word_start - 1], re.ASCII
            ):
                word_start -= 1
            previous_word = code[word_start : previous_offset + 1]
        doubled_operator = (
            previous_offset > 0
            and previous in "&|"
            and code[previous_offset - 1] == previous
        )
        collection_expression = (
            previous == "("
            and previous_offset > 0
            and code[previous_offset - 1] in "$@"
        )
        if not (
            at_line_start
            or previous in ";|{}=(,"
            or doubled_operator
            or collection_expression
            or previous_word.casefold() in {"return", "throw"}
        ):
            return False
        if previous == "&" and not doubled_operator:
            return False
        if previous == "," and square_depth[start] > 0:
            return False
        return previous != "."

    records: list[tuple[str, str, int]] = []
    for match in re.finditer(r"[%?]", code, re.ASCII):
        if is_command_position(match.start()):
            records.append(
                (
                    "PUNCTUATION_ALIAS",
                    source[match.start() : match.end()],
                    match.start(),
                )
            )

    for match in re.finditer(
        r"(?<![$A-Za-z0-9_])(?P<head>[0-9][A-Za-z0-9_.-]*)",
        code,
        re.ASCII,
    ):
        start, end = match.span("head")
        if not is_command_position(start):
            continue
        raw = source[start:end]
        numeric = re.fullmatch(
            r"(?i)(?:0x[0-9a-f]+|0b[01]+|"
            r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:e[+-]?[0-9]+)?)"
            r"(?:[dfl]|u?l|[kmgtp]b)?",
            raw,
            re.ASCII,
        )
        if numeric is None:
            records.append(("DIGIT_LEADING_HEAD", raw, start))

    accepted = re.compile(
        r"(?:[A-Za-z_][A-Za-z0-9_.-]*\\"
        r"[A-Za-z_][A-Za-z0-9_-]*|[A-Za-z_][A-Za-z0-9_-]*)",
        re.ASCII,
    )
    for match in accepted.finditer(code):
        start, end = match.span()
        if start > 0 and code[start - 1] in "$.:[]'\"":
            continue
        if not is_command_position(start):
            continue
        head = source[start:end]
        language = head.casefold() in language_words
        terminators = " \t\r\n;|&)}<>"
        if language:
            terminators += "({"
        if end == len(code) or code[end] in terminators:
            continue
        token_end = end
        while token_end < len(code) and code[token_end] not in " \t\r\n;|{}":
            token_end += 1
        records.append(
            (
                "CANONICAL_PREFIX_NONCANONICAL_SUFFIX",
                source[start:token_end],
                start,
            )
        )
    return sorted(records, key=lambda record: record[2])


def _powershell_direct_path_command_records(
    source: str,
) -> list[tuple[str, int]]:
    """Find direct relative, drive-qualified, or UNC command heads."""

    code = _powershell_joined_code_view(source)
    records: list[tuple[str, int]] = []
    pattern = re.compile(
        r"(?im)(?:^|[;|{}=(,&]|\b(?:return|throw)\s+)\s*"
        r"(?P<path>(?:(?:\.{1,2}|~)[\\/]|[\\/]{1,2}|"
        r"[A-Za-z_][A-Za-z0-9_.-]*:{1,2})"
        r"[^\s;|(){}]+)",
        re.ASCII,
    )
    for match in pattern.finditer(code):
        start = match.start("path")
        records.append((source[start : match.end("path")], start))
    return records


def _powershell_joined_code_view(source: str) -> str:
    """Blank legal continuations while retaining exact source offsets."""

    joined = list(_powershell_code_view(source))
    for continuation in re.finditer(r"`(?:\r\n|\r|\n)", "".join(joined)):
        for offset in range(continuation.start(), continuation.end()):
            joined[offset] = " "
    return "".join(joined)


def _powershell_semantic_code_view(source: str) -> str:
    """Return continuation-joined executable code at preserved source offsets."""

    return _powershell_joined_code_view(source)


def _powershell_source_and_code_lines(source: str) -> tuple[list[str], list[str]]:
    source_lines = source.splitlines()
    code_lines = _powershell_code_view(source).splitlines()
    assert len(source_lines) == len(code_lines)
    return source_lines, code_lines


def _powershell_code_matches(source: str, pattern: str) -> list[re.Match[str]]:
    """Find ASCII-insensitive, position-preserving PowerShell code tokens.

    The code view preserves every source offset, so each returned match can be
    used to slice the original source without re-tokenizing it.
    """

    return list(
        re.finditer(
            pattern,
            _powershell_joined_code_view(source),
            re.IGNORECASE | re.ASCII,
        )
    )


def _powershell_semantic_matches(source: str, pattern: str) -> list[re.Match[str]]:
    """Find global executable tokens after legal continuation joining."""

    return list(
        re.finditer(
            pattern,
            _powershell_semantic_code_view(source),
            re.IGNORECASE | re.ASCII,
        )
    )


def _powershell_code_capture_values(source: str, pattern: str, group: int = 1) -> list[str]:
    """Return original-source captures from a position-preserving code match."""

    return [
        source[match.start(group) : match.end(group)]
        for match in _powershell_code_matches(source, pattern)
    ]


def _powershell_delimited_end(
    code: str, start: int, opening: str, closing: str
) -> int:
    """Return the matching close delimiter in a masked code view."""

    assert len(opening) == len(closing) == 1
    assert code[start] == opening, (opening, start, code[start : start + 32])
    depth = 0
    for index in range(start, len(code)):
        character = code[index]
        if character == opening:
            depth += 1
        elif character == closing:
            depth -= 1
            assert depth >= 0, (opening, closing, index)
            if depth == 0:
                return index
    raise AssertionError(("Unclosed PowerShell delimiter", opening, start))


def _powershell_brace_depth_at(code: str, start: int, position: int) -> int:
    """Return the brace depth at ``position`` relative to ``start``."""

    assert 0 <= start <= position <= len(code)
    depth = 0
    for character in code[start:position]:
        if character == "{":
            depth += 1
        elif character == "}":
            depth -= 1
            assert depth >= 0, (start, position)
    return depth


def _powershell_callable_spans(
    source: str,
) -> list[tuple[str, str, str, int, int, int]]:
    """Enumerate every executable ``function``/``filter`` declaration.

    Each tuple is ``(kind, scope, name, token_start, body_open, body_close)``.
    This intentionally includes nested definitions: an indented or inline
    callable must not evade the source-envelope proof merely by nesting.
    """

    code = _powershell_code_view(source)
    declaration = re.compile(
        r"(?<![$A-Za-z0-9_-])(?P<kind>function|filter)(?![A-Za-z0-9_-])\s+"
        r"(?:(?P<scope>global|script|local|private):)?"
        r"(?P<name>[A-Za-z][A-Za-z0-9_-]*)\s*(?P<brace>\{)",
        re.IGNORECASE | re.ASCII,
    )
    spans: list[tuple[str, str, str, int, int, int]] = []
    for match in declaration.finditer(code):
        body_open = match.start("brace")
        body_close = _powershell_delimited_end(code, body_open, "{", "}")
        spans.append(
            (
                match.group("kind").casefold(),
                (match.group("scope") or "").casefold(),
                source[match.start("name") : match.end("name")],
                match.start(),
                body_open,
                body_close,
            )
        )
    executable_keywords = list(
        re.finditer(
            r"(?<![$A-Za-z0-9_-])"
            r"(?:function|filter|workflow|class|configuration)"
            r"(?![A-Za-z0-9_-])",
            _powershell_semantic_code_view(source),
            re.IGNORECASE | re.ASCII,
        )
    )
    assert len(executable_keywords) == len(spans) and all(
        keyword.group(0).casefold() == "function" for keyword in executable_keywords
    ), (
        "Every executable callable token must be one canonical function declaration.",
        [(match.group(0), match.start()) for match in executable_keywords],
        spans,
    )
    return spans


def _powershell_function_span(
    source: str, name: str
) -> tuple[str, str, str, int, int, int]:
    matches = [
        span
        for span in _powershell_callable_spans(source)
        if span[2].casefold() == name.casefold()
    ]
    assert len(matches) == 1, (name, matches)
    return matches[0]


def _powershell_owner_name(
    spans: list[tuple[str, str, str, int, int, int]], offset: int
) -> str:
    containing = [span for span in spans if span[4] < offset < span[5]]
    assert containing, (offset, spans)
    return min(containing, key=lambda span: span[5] - span[4])[2]


def _powershell_code_owner_names(source: str, pattern: str) -> list[str]:
    """Map every executable token matching ``pattern`` to its owning callable."""

    callables = _powershell_callable_spans(source)
    return [
        _powershell_owner_name(callables, match.start())
        for match in _powershell_code_matches(source, pattern)
    ]


def _powershell_code_owner_inventory(source: str, pattern: str) -> dict[str, int]:
    """Return the exact callable-owner multiplicity for executable tokens."""

    owners = _powershell_code_owner_names(source, pattern)
    return {owner: owners.count(owner) for owner in sorted(set(owners))}


def _powershell_top_level_partition(
    source: str,
) -> tuple[list[tuple[str, str, str, int, int, int]], str]:
    code = _powershell_code_view(source)
    top_level = [
        span
        for span in _powershell_callable_spans(source)
        if _powershell_brace_depth_at(code, 0, span[3]) == 0
    ]
    assert top_level
    for left, right in zip(top_level, top_level[1:], strict=False):
        assert left[5] < right[3], (left, right)
    pieces: list[str] = []
    cursor = 0
    for span in top_level:
        pieces.append(source[cursor : span[3]])
        cursor = span[5] + 1
    pieces.append(source[cursor:])
    return top_level, "".join(pieces)


def _powershell_assignment_array_spans(source: str, variable: str) -> list[tuple[int, int]]:
    code = _powershell_code_view(source)
    assignments = list(
        re.finditer(
            rf"\${re.escape(variable)}\s*=\s*@\s*\(",
            code,
            re.IGNORECASE | re.ASCII,
        )
    )
    spans: list[tuple[int, int]] = []
    for assignment in assignments:
        opening = code.index("(", assignment.start(), assignment.end())
        spans.append((opening, _powershell_delimited_end(code, opening, "(", ")")))
    return spans


def _powershell_foreach_array_spans(source: str, variable: str) -> list[tuple[int, int]]:
    code = _powershell_code_view(source)
    loops = list(
        re.finditer(
            rf"\bforeach\s*\(\s*\${re.escape(variable)}\s+in\s+@\s*\(",
            code,
            re.IGNORECASE | re.ASCII,
        )
    )
    spans: list[tuple[int, int]] = []
    for loop in loops:
        opening = code.rfind("(", loop.start(), loop.end())
        assert opening >= loop.start(), (variable, loop.group(0))
        spans.append((opening, _powershell_delimited_end(code, opening, "(", ")")))
    return spans


def _powershell_array_variable_values(source: str, span: tuple[int, int]) -> list[str]:
    """Return one exact comma-separated array of canonical variable tokens.

    This deliberately parses the original bytes rather than the masked code
    view.  A quoted value, comment, braced variable, subexpression, splat, or
    any other expression is therefore not silently reduced to whitespace.
    """

    body = source[span[0] + 1 : span[1]]
    values: list[str] = []
    index = 0
    while True:
        while index < len(body) and body[index].isspace():
            index += 1
        if index == len(body):
            break
        variable = re.match(r"\$([A-Za-z][A-Za-z0-9_]*)\b", body[index:], re.ASCII)
        assert variable is not None, ("Non-variable array expression", body[index:])
        values.append(variable.group(1))
        index += variable.end()
        while index < len(body) and body[index].isspace():
            index += 1
        if index == len(body):
            break
        assert body[index] == ",", ("Missing variable-array separator", body[index:])
        index += 1
        separator_end = index
        while separator_end < len(body) and body[separator_end].isspace():
            separator_end += 1
        assert separator_end < len(body), ("Trailing variable-array separator", body)
        index = separator_end
    assert values, ("Empty variable array", body)
    return values


def _powershell_literal_array_values(
    source: str, span: tuple[int, int], expected_quote: str
) -> list[str]:
    """Return exact PowerShell string-literal bodies from one ``@(...)`` span.

    The executable view proves that the array body contains only comma-separated
    string tokens.  Parsing the original offsets then preserves the literal
    delimiter, case, and PowerShell escape spelling rather than accepting a
    broad text search or a decoded approximation.
    """

    assert expected_quote in ("'", '"')
    code = _powershell_code_view(source)
    raw_body = source[span[0] + 1 : span[1]]
    code_body = code[span[0] + 1 : span[1]]
    assert re.fullmatch(r"[\s,]*", code_body), ("Non-literal string array", raw_body)

    values: list[str] = []
    index = 0
    expect_literal = True
    while index < len(raw_body):
        while index < len(raw_body) and raw_body[index] in " \t\r\n,":
            assert not (expect_literal and raw_body[index] == ","), raw_body[index:]
            index += 1
        if index == len(raw_body):
            assert not expect_literal or not values, raw_body
            break
        assert expect_literal, raw_body[index:]
        assert raw_body[index] == expected_quote, (
            "Unexpected PowerShell literal delimiter",
            expected_quote,
            raw_body[index : index + 80],
        )
        index += 1
        value_start = index
        parts: list[str] = []
        while index < len(raw_body):
            character = raw_body[index]
            if expected_quote == "'" and character == "'":
                if index + 1 < len(raw_body) and raw_body[index + 1] == "'":
                    parts.append("''")
                    index += 2
                    continue
                break
            if expected_quote == '"' and character == "`":
                assert index + 1 < len(raw_body), raw_body[value_start:]
                parts.append(raw_body[index : index + 2])
                index += 2
                continue
            if character == expected_quote:
                break
            parts.append(character)
            index += 1
        assert index < len(raw_body) and raw_body[index] == expected_quote, raw_body[
            value_start:
        ]
        values.append("".join(parts))
        index += 1
        while index < len(raw_body) and raw_body[index] in " \t\r\n":
            index += 1
        if index < len(raw_body):
            assert raw_body[index] == ",", raw_body[index:]
            index += 1
            trailing_index = index
            while (
                trailing_index < len(raw_body)
                and raw_body[trailing_index] in " \t\r\n"
            ):
                trailing_index += 1
            assert trailing_index < len(raw_body), (
                "Trailing literal-array separator",
                raw_body,
            )
            expect_literal = True
        else:
            expect_literal = False

    assert values, raw_body
    return values


def _powershell_integer_array_values(source: str, span: tuple[int, int]) -> list[int]:
    """Return one exact comma-separated non-negative integer ``@(...)`` array."""

    code = _powershell_code_view(source)
    raw_body = source[span[0] + 1 : span[1]]
    code_body = code[span[0] + 1 : span[1]]
    assert raw_body.casefold() == code_body, ("Non-integer literal array", raw_body)
    values = re.findall(r"[0-9]+", raw_body, re.ASCII)
    assert values and re.fullmatch(
        r"\s*[0-9]+(?:\s*,\s*[0-9]+)*\s*", raw_body, re.ASCII
    ), raw_body
    return [int(value) for value in values]


def _powershell_switch_arm_labels(source: str, function_name: str) -> list[str]:
    block = _top_level_function_block(source, function_name)
    code = _powershell_code_view(block)
    switches = list(
        re.finditer(r"\bswitch\s+-casesensitive\s*\(", code, re.IGNORECASE | re.ASCII)
    )
    assert len(switches) == 1, (function_name, switches)
    condition_open = code.rfind("(", switches[0].start(), switches[0].end())
    condition_close = _powershell_delimited_end(code, condition_open, "(", ")")
    body_open = condition_close + 1
    while body_open < len(code) and code[body_open].isspace():
        body_open += 1
    assert body_open < len(code) and code[body_open] == "{", function_name
    body_close = _powershell_delimited_end(code, body_open, "{", "}")
    labels: list[str] = []
    for line in re.finditer(r"(?m)^[^\r\n]*", block[body_open + 1 : body_close]):
        absolute = body_open + 1 + line.start()
        if _powershell_brace_depth_at(code, body_open + 1, absolute) != 0:
            continue
        raw_line = line.group(0)
        if not raw_line.strip():
            continue
        label = re.match(
            r"\s*(?P<label>default|'(?:''|[^'])*'|"
            r'"[^"\r\n]*")\s*\{',
            raw_line,
            re.IGNORECASE | re.ASCII,
        )
        assert label is not None, ("Unexpected direct switch statement", raw_line)
        labels.append(label.group("label"))
    assert labels and labels[-1].casefold() == "default", (function_name, labels)
    return labels


def _powershell_static_member_records(
    source: str,
) -> list[tuple[str, str, str, int, str]]:
    code = _powershell_code_view(source)
    callables = _powershell_callable_spans(source)
    records: list[tuple[str, str, str, int, str]] = []
    for match in re.finditer(
        r"\[\s*(?P<type>(?:system\.)?io\.[A-Za-z][A-Za-z0-9.]*)\s*\]"
        r"\s*::\s*(?P<member>[A-Za-z][A-Za-z0-9]*)",
        code,
        re.IGNORECASE | re.ASCII,
    ):
        containing = [
            span for span in callables if span[4] < match.start() < span[5]
        ]
        owner = (
            min(containing, key=lambda span: span[5] - span[4])[2]
            if containing
            else "<TOP_LEVEL>"
        )
        records.append(
            (
                source[match.start("type") : match.end("type")],
                source[match.start("member") : match.end("member")],
                owner,
                match.start(),
                source[match.start() : match.end()],
            )
        )
    return records


def _powershell_complete_instance_call_records(
    source: str,
) -> list[tuple[str, str, str, int, str]]:
    """Inventory every executable PowerShell ``.Member(...)`` call.

    The receiver is the complete same-physical-line source prefix ending at the
    member dot (bounded only to keep failure output finite).  This deliberately
    includes braced, scoped, parenthesized, property-chain, and indexed
    receivers that a ``$simple.Member`` recognizer would otherwise miss.
    """

    code = _powershell_code_view(source)
    callable_spans = _powershell_callable_spans(source)
    records: list[tuple[str, str, str, int, str]] = []
    for match in re.finditer(
        r"\.\s*(?P<member>[A-Za-z_][A-Za-z0-9_]*)\s*\(",
        code,
    ):
        dot_offset = match.start()
        open_offset = code.index("(", match.start(), match.end())
        close_offset = _powershell_delimited_end(
            code,
            open_offset,
            "(",
            ")",
        )
        containing = [
            record
            for record in callable_spans
            if record[4] < dot_offset < record[5]
        ]
        owner = (
            min(containing, key=lambda record: record[5] - record[4])[2]
            if containing
            else "<TOP_LEVEL>"
        )
        line_start = source.rfind("\n", 0, dot_offset) + 1
        receiver = source[max(line_start, dot_offset - 200) : dot_offset].strip()
        member = source[match.start("member") : match.end("member")]
        arguments = source[open_offset + 1 : close_offset]
        records.append((receiver, member, owner, dot_offset, arguments))
    return records


def _powershell_complete_member_records(
    source: str,
) -> list[tuple[str, str, str, str, int, str]]:
    """Inventory every executable instance member access and its full receiver."""

    code = _powershell_code_view(source)
    callable_spans = _powershell_callable_spans(source)
    records: list[tuple[str, str, str, str, int, str]] = []
    for match in re.finditer(
        r"\.\s*(?P<member>[A-Za-z_][A-Za-z0-9_]*)\b",
        code,
        re.ASCII,
    ):
        dot_offset = match.start()
        line_start = source.rfind("\n", 0, dot_offset) + 1
        receiver = source[max(line_start, dot_offset - 200) : dot_offset].strip()
        if not receiver or receiver[-1] in "=;|&{([,":
            continue
        containing = [
            record
            for record in callable_spans
            if record[4] < dot_offset < record[5]
        ]
        owner = (
            min(containing, key=lambda record: record[5] - record[4])[2]
            if containing
            else "<TOP_LEVEL>"
        )
        member = source[match.start("member") : match.end("member")]
        next_offset = match.end()
        while next_offset < len(code) and code[next_offset].isspace():
            next_offset += 1
        if next_offset < len(code) and code[next_offset] == "(":
            close_offset = _powershell_delimited_end(code, next_offset, "(", ")")
            records.append(
                (
                    receiver,
                    member,
                    "CALL",
                    owner,
                    dot_offset,
                    source[next_offset + 1 : close_offset],
                )
            )
        else:
            records.append((receiver, member, "PROPERTY", owner, dot_offset, ""))
    return records


def _powershell_dynamic_member_selector_records(
    source: str,
) -> list[tuple[str, str, int]]:
    """Find quoted, variable, or parenthesized PowerShell member selectors."""

    code = _powershell_code_view(source)
    literal_tokens = list(_powershell_literal_tokens(source))
    literal_ends = {end for _, _, end in literal_tokens}
    records: list[tuple[str, str, int]] = []

    def has_receiver(operator_offset: int) -> bool:
        line_start = code.rfind("\n", 0, operator_offset) + 1
        raw_previous = operator_offset - 1
        while raw_previous >= line_start and source[raw_previous].isspace():
            raw_previous -= 1
        if raw_previous + 1 in literal_ends:
            return True
        receiver = code[line_start:operator_offset].strip()
        if receiver:
            if receiver[-1] in ".=;|&{([,":
                return False
            return re.fullmatch(
                r"(?i)(?:return|throw)", receiver, re.ASCII
            ) is None
        return False

    for match in re.finditer(
        r"(?P<operator>(?<!\.)\.(?!\.)|::)\s*"
        r"(?P<selector>\$(?:\{(?:(?:[A-Za-z_][A-Za-z0-9_]*):)?"
        r"[A-Za-z_][A-Za-z0-9_]*\}|"
        r"[?$^]|[0-9]+|"
        r"(?:(?:[A-Za-z_][A-Za-z0-9_]*):)?[A-Za-z_][A-Za-z0-9_]*))",
        code,
        re.ASCII,
    ):
        if has_receiver(match.start("operator")):
            records.append(
                (
                    f"{match.group('operator')}_VARIABLE",
                    source[match.start("selector") : match.end("selector")],
                    match.start("operator"),
                )
            )
    for match in re.finditer(
        r"(?P<operator>(?<!\.)\.(?!\.)|::)\s*(?P<selector>\$\(|\()",
        code,
        re.ASCII,
    ):
        if has_receiver(match.start("operator")):
            selector = source[match.start("selector") : match.end("selector")]
            records.append(
                (
                    f"{match.group('operator')}_"
                    + ("SUBEXPRESSION" if selector == "$(" else "PARENTHESIZED"),
                    selector,
                    match.start("operator"),
                )
            )
    for _, start, end in literal_tokens:
        selector_operator_end = start - 1
        while selector_operator_end >= 0 and code[selector_operator_end].isspace():
            selector_operator_end -= 1
        if selector_operator_end < 0:
            continue
        if code[selector_operator_end] == ".":
            if (
                selector_operator_end > 0
                and code[selector_operator_end - 1] == "."
            ):
                continue
            operator_offset = selector_operator_end
            operator = "."
        elif (
            code[selector_operator_end] == ":"
            and selector_operator_end > 0
            and code[selector_operator_end - 1] == ":"
        ):
            operator_offset = selector_operator_end - 1
            operator = "::"
        else:
            continue
        if has_receiver(operator_offset):
            records.append(
                (f"{operator}_QUOTED", source[start:end], operator_offset)
            )
    return sorted(records, key=lambda record: record[2])


def _powershell_instance_call_records(
    source: str,
) -> list[tuple[str, str, str, int]]:
    code = _powershell_code_view(source)
    callables = _powershell_callable_spans(source)
    records: list[tuple[str, str, str, int]] = []
    for match in re.finditer(
        r"\$(?P<receiver>[A-Za-z_][A-Za-z0-9_]*)\s*\.\s*"
        r"(?P<member>[A-Za-z_][A-Za-z0-9_]*)\s*\(",
        code,
        re.IGNORECASE | re.ASCII,
    ):
        containing = [
            span for span in callables if span[4] < match.start() < span[5]
        ]
        owner = (
            min(containing, key=lambda span: span[5] - span[4])[2]
            if containing
            else "<TOP_LEVEL>"
        )
        records.append(
            (
                source[match.start("receiver") : match.end("receiver")],
                source[match.start("member") : match.end("member")],
                owner,
                match.start(),
            )
        )
    return records


def _powershell_enclosing_brace_stack(
    code: str, start: int, position: int
) -> list[int]:
    stack: list[int] = []
    for offset in range(start, position):
        if code[offset] == "{":
            stack.append(offset)
        elif code[offset] == "}":
            assert stack, (start, position, offset)
            stack.pop()
    return stack


def _powershell_control_brace_kind(code: str, opening: int) -> str:
    cursor = opening - 1
    while cursor >= 0 and code[cursor].isspace():
        cursor -= 1
    if cursor >= 0 and code[cursor] == ")":
        depth = 1
        cursor -= 1
        while cursor >= 0 and depth:
            if code[cursor] == ")":
                depth += 1
            elif code[cursor] == "(":
                depth -= 1
            cursor -= 1
        assert depth == 0, ("Unclosed control condition", opening)
        while cursor >= 0 and code[cursor].isspace():
            cursor -= 1
    word_end = cursor + 1
    while cursor >= 0 and (code[cursor].isalnum() or code[cursor] in "_-"):
        cursor -= 1
    kind = code[cursor + 1 : word_end].casefold()
    assert kind in {
        "catch",
        "do",
        "else",
        "finally",
        "for",
        "foreach",
        "if",
        "switch",
        "try",
        "while",
    }, ("Anonymous or unrecognized executable script block", opening, kind)
    return kind


def _powershell_direct_ordered_return_keys(
    source: str, span: tuple[str, str, str, int, int, int]
) -> list[str]:
    code = _powershell_code_view(source)
    callables = _powershell_callable_spans(source)
    owned_returns = [
        match
        for match in _powershell_code_matches(source, r"\breturn\b")
        if span[4] < match.start() < span[5]
        and _powershell_owner_name(callables, match.start()).casefold()
        == span[2].casefold()
    ]
    assert len(owned_returns) == 1, (span[2], owned_returns)
    return_start = owned_returns[0].start()
    line_start = max(code.rfind("\n", 0, return_start), code.rfind("\r", 0, return_start)) + 1
    assert not code[line_start:return_start].strip(), (
        "Ordered return is not a direct physical statement",
        span[2],
        source[line_start:return_start],
    )
    enclosing_braces = _powershell_enclosing_brace_stack(
        code, span[4] + 1, return_start
    )
    for enclosing_open in enclosing_braces:
        _powershell_control_brace_kind(code, enclosing_open)
    ordered_return = re.match(
        r"return\s+\[ordered\]\s*@\s*\{",
        code[return_start : span[5]],
        re.IGNORECASE | re.ASCII,
    )
    assert ordered_return is not None, source[
        return_start : return_start + 160
    ]
    opening = code.index(
        "{",
        return_start,
        return_start + ordered_return.end(),
    )
    closing = _powershell_delimited_end(code, opening, "{", "}")
    containing_close = (
        _powershell_delimited_end(code, enclosing_braces[-1], "{", "}")
        if enclosing_braces
        else span[5]
    )
    assert not code[closing + 1 : containing_close].strip(), (
        "Ordered return is not the final direct statement in its containing block",
        span[2],
        source[closing + 1 : containing_close],
    )
    keys: list[str] = []
    for line in re.finditer(r"(?m)^[^\r\n]*", source[opening + 1 : closing]):
        absolute = opening + 1 + line.start()
        if _powershell_brace_depth_at(code, opening + 1, absolute) != 0:
            continue
        raw_line = line.group(0)
        if not raw_line.strip():
            continue
        line_code = code[absolute : absolute + len(raw_line)]
        assert ";" not in line_code, (
            "Multiple direct ordered-return statements on one line",
            raw_line,
        )
        key = re.match(
            r"\s*(?:[A-Za-z_][A-Za-z0-9_]*|'(?:''|[^'])*'|"
            r'"[^"\r\n]*")\s*=',
            raw_line,
            re.ASCII,
        )
        assert key is not None, ("Noncanonical ordered-return member", raw_line)
        assert raw_line[key.end() :].strip(), (
            "Ordered-return member has no value",
            raw_line,
        )
        keys.append(key.group(0).rsplit("=", 1)[0].strip())
    assert keys, ("Empty ordered return", span[2])
    return keys


def _powershell_param_names_from_opening(source: str, opening: int) -> list[str]:
    code = _powershell_code_view(source)
    closing = _powershell_delimited_end(code, opening, "(", ")")
    body_start = opening + 1
    body = code[body_start:closing]
    variables_by_start = {
        start: (raw, name, end)
        for raw, name, _, start, end in _powershell_variable_tokens(source)
        if opening < start < closing
    }
    segment_bounds: list[tuple[int, int]] = []
    segment_start = body_start
    round_depth = 0
    square_depth = 0
    for absolute in range(body_start, closing):
        character = code[absolute]
        if character == "(":
            round_depth += 1
        elif character == ")":
            round_depth -= 1
            assert round_depth >= 0, body
        elif character == "[":
            square_depth += 1
        elif character == "]":
            square_depth -= 1
            assert square_depth >= 0, body
        elif character == ";" and round_depth == 0 and square_depth == 0:
            raise AssertionError(("Semicolon-separated public parameter", body))
        elif character == "=" and round_depth == 0 and square_depth == 0:
            raise AssertionError(("Defaulted public parameter is not allowed", body))
        elif character == "," and round_depth == 0 and square_depth == 0:
            segment_bounds.append((segment_start, absolute))
            segment_start = absolute + 1
    assert round_depth == 0 and square_depth == 0, body
    segment_bounds.append((segment_start, closing))
    assert all(code[start:end].strip() for start, end in segment_bounds), (
        "Empty or trailing public parameter segment",
        body,
    )

    allowed_types = {
        "collections.idictionary",
        "int",
        "int64",
        "long",
        "string",
        "system.collections.idictionary",
    }
    allowed_attributes = {
        "allownull()",
        "parameter(mandatory=$false)",
        "parameter(mandatory=$true)",
        "validatepattern('^[0-9a-f]{32}$')",
        "validatepattern('^[0-9a-f]{64}$')",
        "validaterange(1,999999)",
        "validateset('inert_toolchain_rehearsal',"
        "'raw_static_verification',"
        "'canonical_byte_identical_publication')",
    }
    names: list[str] = []
    for start, end in segment_bounds:
        top_level_variables: list[int] = []
        local_round = 0
        local_square = 0
        for absolute in range(start, end):
            character = code[absolute]
            if character == "(":
                local_round += 1
            elif character == ")":
                local_round -= 1
            elif character == "[":
                local_square += 1
            elif character == "]":
                local_square -= 1
            elif character == "$" and local_round == 0 and local_square == 0:
                top_level_variables.append(absolute)
        assert len(top_level_variables) == 1, (
            "Public parameter segment must contain exactly one parameter",
            source[start:end],
        )
        variable_start = top_level_variables[0]
        assert variable_start in variables_by_start, (
            "Unrecognized public parameter variable spelling",
            source[variable_start : variable_start + 80],
        )
        raw, name, variable_end = variables_by_start[variable_start]
        assert re.fullmatch(r"\$[A-Za-z][A-Za-z0-9_]*", raw, re.ASCII), (
            "Braced or scoped public parameter is forbidden",
            raw,
        )
        assert name == raw[1:]
        assert code[variable_end:end].strip() == "", (
            "Executable syntax follows public parameter name",
            source[variable_end:end],
        )

        annotations: list[str] = []
        cursor = start
        while cursor < variable_start:
            while cursor < variable_start and code[cursor].isspace():
                cursor += 1
            if cursor == variable_start:
                break
            assert code[cursor] == "[", (
                "Non-annotation syntax precedes public parameter",
                source[cursor:variable_start],
            )
            annotation_end = _powershell_delimited_end(code, cursor, "[", "]")
            assert annotation_end < variable_start
            annotation = re.sub(
                r"\s+", "", source[cursor + 1 : annotation_end]
            ).casefold()
            assert annotation in allowed_types | allowed_attributes, (
                "Unapproved public parameter annotation",
                annotation,
            )
            annotations.append(annotation)
            cursor = annotation_end + 1
        assert sum(annotation in allowed_types for annotation in annotations) == 1
        assert sum(annotation.startswith("parameter(") for annotation in annotations) == 1
        names.append(source[variable_start + 1 : variable_end])
    assert len(names) == len(set(names)), ("Duplicate public parameter", names)
    return names


def _powershell_param_contract_records(
    source: str, opening: int
) -> list[tuple[str, tuple[str, ...]]]:
    """Return each public name bound to its exact ordered annotation vector."""

    names = _powershell_param_names_from_opening(source, opening)
    code = _powershell_code_view(source)
    closing = _powershell_delimited_end(code, opening, "(", ")")
    bounds: list[tuple[int, int]] = []
    start = opening + 1
    round_depth = 0
    square_depth = 0
    for offset in range(start, closing):
        character = code[offset]
        if character == "(":
            round_depth += 1
        elif character == ")":
            round_depth -= 1
        elif character == "[":
            square_depth += 1
        elif character == "]":
            square_depth -= 1
        elif character == "," and round_depth == 0 and square_depth == 0:
            bounds.append((start, offset))
            start = offset + 1
    bounds.append((start, closing))
    assert len(bounds) == len(names)
    records: list[tuple[str, tuple[str, ...]]] = []
    for name, (start, end) in zip(names, bounds, strict=True):
        annotations: list[str] = []
        cursor = start
        while cursor < end:
            while cursor < end and code[cursor].isspace():
                cursor += 1
            if cursor >= end or code[cursor] == "$":
                break
            assert code[cursor] == "["
            annotation_end = _powershell_delimited_end(code, cursor, "[", "]")
            annotations.append(
                re.sub(r"\s+", "", source[cursor + 1 : annotation_end]).casefold()
            )
            cursor = annotation_end + 1
        expected_variable = "$" + name
        assert source[cursor:end].strip() == expected_variable
        records.append((name, tuple(annotations)))
    return records


def _powershell_outer_param_names(
    source: str, span: tuple[str, str, str, int, int, int]
) -> list[str]:
    code = _powershell_code_view(source)
    body_start = span[4] + 1
    matches = [
        match
        for match in re.finditer(
            r"\bparam\s*\(",
            code[body_start : span[5]],
            re.IGNORECASE | re.ASCII,
        )
        if _powershell_brace_depth_at(
            code, body_start, body_start + match.start()
        )
        == 0
    ]
    assert len(matches) == 1, (span, matches)
    prefix = code[body_start : body_start + matches[0].start()]
    assert re.fullmatch(
        r"\s*(?:\[\s*cmdletbinding\s*\([^)]*\)\s*\]\s*)?",
        prefix,
        re.IGNORECASE | re.ASCII,
    ), ("Executable code precedes the public param block", span[2], prefix)
    opening = code.index(
        "(", body_start + matches[0].start(), body_start + matches[0].end()
    )
    return _powershell_param_names_from_opening(source, opening)


def _powershell_top_level_param_names(source: str) -> list[str]:
    code = _powershell_code_view(source)
    matches = [
        match
        for match in re.finditer(r"\bparam\s*\(", code, re.IGNORECASE | re.ASCII)
        if _powershell_brace_depth_at(code, 0, match.start()) == 0
    ]
    assert len(matches) == 1, matches
    prefix = code[: matches[0].start()]
    assert re.fullmatch(
        r"\s*(?:\[\s*cmdletbinding\s*\([^)]*\)\s*\]\s*)?",
        prefix,
        re.IGNORECASE | re.ASCII,
    ), ("Executable code precedes the script param block", prefix)
    opening = code.index("(", matches[0].start(), matches[0].end())
    return _powershell_param_names_from_opening(source, opening)


def _powershell_top_level_param_contract_records(
    source: str,
) -> list[tuple[str, tuple[str, ...]]]:
    code = _powershell_code_view(source)
    matches = [
        match
        for match in re.finditer(r"\bparam\s*\(", code, re.IGNORECASE | re.ASCII)
        if _powershell_brace_depth_at(code, 0, match.start()) == 0
    ]
    assert len(matches) == 1
    opening = code.index("(", matches[0].start(), matches[0].end())
    return _powershell_param_contract_records(source, opening)


def _powershell_outer_param_contract_records(
    source: str, span: tuple[str, str, str, int, int, int]
) -> list[tuple[str, tuple[str, ...]]]:
    code = _powershell_code_view(source)
    body_start = span[4] + 1
    matches = [
        match
        for match in re.finditer(
            r"\bparam\s*\(", code[body_start : span[5]], re.IGNORECASE | re.ASCII
        )
        if _powershell_brace_depth_at(
            code, body_start, body_start + match.start()
        )
        == 0
    ]
    assert len(matches) == 1
    opening = code.index(
        "(", body_start + matches[0].start(), body_start + matches[0].end()
    )
    return _powershell_param_contract_records(source, opening)


def _normalize_powershell_code(source: str) -> str:
    # Several assertion helpers normalize one physical line or an expected
    # call-token fragment.  Supply a synthetic physical newline only for a
    # trailing continuation in those fragments; full source surfaces still
    # fail closed on an unterminated executable backtick.
    code_view = _powershell_code_view(source + "\n" if source.endswith("`") else source)
    without_continuations = code_view.replace("`\r\n", "").replace("`\n", "")
    return re.sub(r"\s+", "", without_continuations)


def _powershell_cleanup_control_inventory(source: str) -> list[str]:
    control = re.compile(
        r"\b(?:return|break|continue|throw|exit)\b|"
        r"\.dispose\s*\(|\.close\s*\(|"
        r"\[environment\]\s*::\s*exit\s*\(|"
        r"\$host\s*\.\s*setshouldexit\s*\(",
        re.IGNORECASE,
    )
    source_lines, code_lines = _powershell_source_and_code_lines(source)
    return [
        source_line.strip().casefold()
        for source_line, code_line in zip(source_lines, code_lines, strict=True)
        if control.search(code_line)
    ]


def _javascript_lexical_inventory(
    source: str,
) -> tuple[str, list[tuple[str, int, int]], list[tuple[int, int]]]:
    """Return an offset-preserving JavaScript code view and literal inventory.

    Comments, quoted strings, regex bodies, and template text are masked.
    Template interpolation expressions are recursively surfaced as code.  The
    scanner fails closed on every unterminated lexical state.
    """

    output = [character if character in "\r\n" else " " for character in source]
    literals: list[tuple[str, int, int]] = []
    template_expressions: list[tuple[int, int]] = []

    def emit(index: int) -> None:
        output[index] = source[index]

    def regex_is_possible(index: int) -> bool:
        prefix = "".join(output[:index]).rstrip()
        if not prefix:
            return True
        if prefix.endswith("..."):
            return True
        if prefix.endswith(("++", "--")):
            return False
        if prefix[-1] == ")":
            depth = 0
            open_offset: int | None = None
            for candidate in range(len(prefix) - 1, -1, -1):
                if prefix[candidate] == ")":
                    depth += 1
                elif prefix[candidate] == "(":
                    depth -= 1
                    if depth == 0:
                        open_offset = candidate
                        break
            if open_offset is None:
                return False
            control_head = re.search(
                r"([A-Za-z_$][A-Za-z0-9_$]*)\s*$",
                prefix[:open_offset],
                re.ASCII,
            )
            if control_head is None:
                return False
            before_control = prefix[:open_offset][
                : control_head.start(1)
            ].rstrip()
            if before_control.endswith((".", "?.")):
                return False
            return control_head.group(1) in {
                "catch",
                "for",
                "if",
                "switch",
                "while",
                "with",
            }
        if prefix[-1] == "]":
            return False
        if prefix[-1] == "}":
            depth = 0
            open_offset: int | None = None
            for candidate in range(len(prefix) - 1, -1, -1):
                if prefix[candidate] == "}":
                    depth += 1
                elif prefix[candidate] == "{":
                    depth -= 1
                    if depth == 0:
                        open_offset = candidate
                        break
            if open_offset is None:
                return False
            before_block = prefix[:open_offset].rstrip()
            if not before_block:
                return True
            if before_block[-1] in ";{}":
                return True
            if re.search(r"\b(?:do|else|finally|try)\s*$", before_block, re.ASCII):
                return True
            line_start = before_block.rfind("\n") + 1
            statement_prefix = before_block[line_start:]
            if re.fullmatch(
                r"\s*(?:async\s+)?function(?:\s*\*)?\s+"
                r"[A-Za-z_$][A-Za-z0-9_$]*\s*\([^)]*\)\s*",
                statement_prefix,
                re.ASCII,
            ) is not None:
                return True
            if re.fullmatch(
                r"\s*class\s+[A-Za-z_$][A-Za-z0-9_$]*"
                r"(?:\s+extends\s+[^{}]+)?\s*",
                statement_prefix,
                re.ASCII,
            ) is not None:
                return True
            if not before_block.endswith(")"):
                return False
            paren_depth = 0
            paren_open: int | None = None
            for candidate in range(len(before_block) - 1, -1, -1):
                if before_block[candidate] == ")":
                    paren_depth += 1
                elif before_block[candidate] == "(":
                    paren_depth -= 1
                    if paren_depth == 0:
                        paren_open = candidate
                        break
            if paren_open is None:
                return False
            control_head = re.search(
                r"([A-Za-z_$][A-Za-z0-9_$]*)\s*$",
                before_block[:paren_open],
                re.ASCII,
            )
            return control_head is not None and control_head.group(1) in {
                "catch",
                "for",
                "if",
                "switch",
                "while",
                "with",
            }
        if prefix[-1] in "([{:;,=!?&|+-*%^~<>":
            return True
        word = re.search(r"([A-Za-z_$][A-Za-z0-9_$]*)$", prefix, re.ASCII)
        if word is None:
            return False
        before_word = prefix[: word.start(1)].rstrip()
        if before_word.endswith((".", "?.")):
            return False
        return word.group(1) in {
            "case",
            "await",
            "delete",
            "else",
            "in",
            "instanceof",
            "new",
            "of",
            "return",
            "throw",
            "typeof",
            "void",
            "yield",
        }

    def scan_string(index: int, quote: str) -> int:
        start = index
        index += 1
        while index < len(source):
            character = source[index]
            if character == "\\":
                assert index + 1 < len(source), ("Unterminated JavaScript escape", start)
                index += 2
                continue
            assert character not in "\r\n", ("JavaScript string crosses newline", start)
            if character == quote:
                index += 1
                literals.append(
                    ("SINGLE_QUOTED_STRING" if quote == "'" else "DOUBLE_QUOTED_STRING", start, index)
                )
                return index
            index += 1
        raise AssertionError(("Unterminated JavaScript string", start))

    def scan_regex(index: int) -> int:
        start = index
        index += 1
        in_class = False
        while index < len(source):
            character = source[index]
            assert character not in "\r\n", ("JavaScript regex crosses newline", start)
            if character == "\\":
                assert index + 1 < len(source), ("Unterminated JavaScript regex escape", start)
                assert source[index + 1] not in "\r\n", (
                    "JavaScript regex escape crosses newline",
                    start,
                )
                index += 2
                continue
            if character == "[":
                in_class = True
                index += 1
                continue
            if character == "]" and in_class:
                in_class = False
                index += 1
                continue
            if character == "/" and not in_class:
                index += 1
                flags: list[str] = []
                while index < len(source) and re.match(r"[A-Za-z]", source[index], re.ASCII):
                    flag = source[index]
                    assert flag in "dgimsuvy", (
                        "Unknown JavaScript regex flag",
                        flag,
                        start,
                    )
                    assert flag not in flags, (
                        "Duplicate JavaScript regex flag",
                        flag,
                        start,
                    )
                    flags.append(flag)
                    index += 1
                assert not ({"u", "v"} <= set(flags)), (
                    "Mutually exclusive JavaScript regex flags",
                    start,
                )
                if index < len(source):
                    trailing = source[index]
                    assert not (
                        trailing.isalnum()
                        or trailing in "_$\\"
                        or ord(trailing) > 127
                    ), (
                        "Invalid JavaScript regex flag IdentifierPart",
                        trailing,
                        start,
                    )
                literals.append(("REGEX_LITERAL", start, index))
                return index
            index += 1
        raise AssertionError(("Unterminated JavaScript regex", start))

    def scan_template(index: int) -> int:
        start = index
        index += 1
        delimiter = chr(96)
        while index < len(source):
            character = source[index]
            if character == "\\":
                assert index + 1 < len(source), ("Unterminated template escape", start)
                index += 2
                continue
            if character == delimiter:
                index += 1
                literals.append(("TEMPLATE_LITERAL", start, index))
                return index
            if source.startswith("$" + "{", index):
                expression_start = index
                emit(index)
                emit(index + 1)
                index = scan_code(index + 2, 1)
                template_expressions.append((expression_start, index))
                continue
            index += 1
        raise AssertionError(("Unterminated JavaScript template", start))

    def scan_code(index: int, template_brace_depth: int = 0) -> int:
        while index < len(source):
            character = source[index]
            if source.startswith("//", index):
                index += 2
                while index < len(source) and source[index] not in "\r\n":
                    index += 1
                continue
            if source.startswith("/*", index):
                closing = source.find("*/", index + 2)
                assert closing >= 0, ("Unterminated JavaScript block comment", index)
                index = closing + 2
                continue
            if character in ("'", '"'):
                index = scan_string(index, character)
                continue
            if character == chr(96):
                index = scan_template(index)
                continue
            if character == "/" and regex_is_possible(index):
                index = scan_regex(index)
                continue
            if template_brace_depth and character == "{":
                template_brace_depth += 1
            elif template_brace_depth and character == "}":
                template_brace_depth -= 1
                emit(index)
                index += 1
                if template_brace_depth == 0:
                    return index
                continue
            emit(index)
            index += 1
        assert template_brace_depth == 0, ("Unterminated template expression", index)
        return index

    assert scan_code(0) == len(source)
    literals.sort(key=lambda item: (item[1], item[2]))
    template_expressions.sort()
    return "".join(output), literals, template_expressions


def _decode_javascript_static_string(raw: str) -> str:
    """Decode a quoted JavaScript property key, refusing legacy ambiguity."""

    assert len(raw) >= 2 and raw[0] in "'\"`" and raw[-1] == raw[0]
    if raw[0] == "`":
        assert "${" not in raw, "Dynamic JavaScript template key is not static"
    output: list[str] = []
    index = 1
    while index < len(raw) - 1:
        character = raw[index]
        assert character not in "\r\n", "JavaScript string key crosses newline"
        if character != "\\":
            output.append(character)
            index += 1
            continue
        index += 1
        assert index < len(raw) - 1, "Unterminated JavaScript string-key escape"
        escape = raw[index]
        simple = {
            "'": "'",
            '"': '"',
            "\\": "\\",
            "`": "`",
            "b": "\b",
            "f": "\f",
            "n": "\n",
            "r": "\r",
            "t": "\t",
            "v": "\v",
            "0": "\0",
        }
        if escape in simple:
            if escape == "0":
                assert index + 1 >= len(raw) - 1 or not raw[index + 1].isdigit()
            output.append(simple[escape])
            index += 1
            continue
        if escape == "x":
            digits = raw[index + 1 : index + 3]
            assert re.fullmatch(r"[0-9A-Fa-f]{2}", digits, re.ASCII)
            output.append(chr(int(digits, 16)))
            index += 3
            continue
        if escape == "u":
            if index + 1 < len(raw) - 1 and raw[index + 1] == "{":
                close = raw.find("}", index + 2, len(raw) - 1)
                assert close >= 0
                digits = raw[index + 2 : close]
                assert re.fullmatch(r"[0-9A-Fa-f]{1,6}", digits, re.ASCII)
                value = int(digits, 16)
                assert value <= 0x10FFFF
                output.append(chr(value))
                index = close + 1
                continue
            digits = raw[index + 1 : index + 5]
            assert re.fullmatch(r"[0-9A-Fa-f]{4}", digits, re.ASCII)
            output.append(chr(int(digits, 16)))
            index += 5
            continue
        raise AssertionError(("Unsupported JavaScript string-key escape", escape))
    return "".join(output)


def _javascript_bracket_pair_records(
    source: str,
) -> list[tuple[str, int, int]]:
    """Pair every executable bracket or refuse structurally ambiguous source."""

    code = _javascript_code_view(source)
    stack: list[int] = []
    records: list[tuple[str, int, int]] = []
    for offset, character in enumerate(code):
        if character == "[":
            stack.append(offset)
            continue
        if character != "]":
            continue
        assert stack, ("Unmatched JavaScript closing bracket", offset)
        opening = stack.pop()
        records.append((source[opening + 1 : offset], opening, offset))
    assert not stack, ("Unmatched JavaScript opening brackets", tuple(stack))
    return sorted(records, key=lambda record: record[1])


def _javascript_computed_member_records(
    source: str,
) -> list[tuple[str, str, int]]:
    """Inventory every executable bracket access with a value-like receiver."""

    code = _javascript_code_view(source)
    literal_ends = sorted({
        end
        for _kind, _literal, _start, end in _javascript_literal_inventory(source)
    })
    records: list[tuple[str, str, int]] = []
    for expression, opening, offset in _javascript_bracket_pair_records(source):
        previous = opening - 1
        while previous >= 0 and code[previous].isspace():
            previous -= 1
        word_start = previous
        while word_start >= 0 and re.match(
            r"[A-Za-z0-9_$]", code[word_start], re.ASCII
        ):
            word_start -= 1
        word_start += 1
        if (
            code[word_start : previous + 1] == "of"
            and re.search(
                r"\bfor\s*\(\s*(?:const|let|var)\s+"
                r"[A-Za-z_$][A-Za-z0-9_$]*\s+of\s*$",
                code[max(0, word_start - 500) : previous + 1],
                re.ASCII,
            )
            is not None
        ):
            continue
        preceding_literal_end = next(
            (
                end
                for end in reversed(literal_ends)
                if end <= opening and not code[end:opening].strip()
            ),
            None,
        )
        follows_literal = preceding_literal_end is not None
        follows_optional_chain = False
        if previous >= 0 and code[previous] == ".":
            optional = previous - 1
            while optional >= 0 and code[optional].isspace():
                optional -= 1
            follows_optional_chain = optional >= 0 and code[optional] == "?"
        follows_value_token = previous >= 0 and (
            code[previous] in ")]"
            or re.match(r"[A-Za-z0-9_$]", code[previous], re.ASCII)
        )
        if not (follows_literal or follows_optional_chain or follows_value_token):
            continue
        line_start = source.rfind("\n", 0, opening) + 1
        receiver = source[max(line_start, opening - 200) : opening].strip()
        records.append((receiver, expression, opening))
    return sorted(records, key=lambda record: record[2])


def _javascript_runtime_key_construction_records(
    source: str,
) -> list[tuple[str, str, int]]:
    """Supplement the exact computed-member allowlist with known key builders."""

    code = _javascript_code_view(source)
    synthesized: set[str] = set()
    for match in re.finditer(
        r"\b(?:const|let|var)\s+"
        r"(?P<name>[A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*"
        r"(?P<rhs>[^;\r\n]+)",
        code,
        re.ASCII,
    ):
        rhs = match.group("rhs").strip()
        if re.search(
            r"(?:\.\s*join\s*\(|"
            r"\bString\s*\.\s*(?:fromCharCode|fromCodePoint)\s*\(|"
            r"\+|`|\{)",
            rhs,
            re.ASCII,
        ):
            synthesized.add(match.group("name"))
    records: list[tuple[str, str, int]] = []
    for receiver, expression, offset in _javascript_computed_member_records(source):
        expression_code = _javascript_code_view(expression).strip()
        if expression_code in synthesized:
            records.append(("SYNTHESIZED_ALIAS", expression_code, offset))
        elif re.search(
            r"(?:\.\s*join\s*\(|"
            r"\bString\s*\.\s*(?:fromCharCode|fromCodePoint)\s*\()",
            expression_code,
            re.ASCII,
        ):
            records.append(("CALL_DERIVED", expression, offset))
        elif re.search(r"\.\s*[A-Za-z_$]", expression_code, re.ASCII):
            records.append(("MEMBER_DERIVED", expression, offset))
    return records


def _javascript_sensitive_capability_inventory(
    source: str,
) -> list[tuple[str, str, int]]:
    """Find forbidden executable identifiers and decoded computed member keys."""

    forbidden = {
        "__proto__",
        "Bun",
        "Deno",
        "Function",
        "Reflect",
        "WebAssembly",
        "Worker",
        "apply",
        "bind",
        "call",
        "constructor",
        "createRequire",
        "eval",
        "fetch",
        "getBuiltinModule",
        "module",
        "process",
        "prototype",
        "require",
    }
    code = _javascript_code_view(source)
    records: list[tuple[str, str, int]] = []
    for match in re.finditer(r"[A-Za-z_$][A-Za-z0-9_$]*", code, re.ASCII):
        value = match.group(0)
        if value in forbidden:
            records.append(("IDENTIFIER", value, match.start()))
    records.extend(
        ("DYNAMIC_IMPORT", "import", match.start())
        for match in re.finditer(r"\bimport\s*\(", code, re.ASCII)
    )
    javascript_literals = _javascript_literal_inventory(source)
    key_literals = [
        record
        for record in javascript_literals
        if record[0] in {"SINGLE_QUOTED_STRING", "DOUBLE_QUOTED_STRING"}
        or (record[0] == "TEMPLATE_LITERAL" and "${" not in record[1])
    ]
    for kind, raw, start, end in javascript_literals:
        if kind != "TEMPLATE_LITERAL" or "${" not in raw:
            continue
        before = start - 1
        while before >= 0 and code[before].isspace():
            before -= 1
        after = end
        while after < len(code) and code[after].isspace():
            after += 1
        if (
            before >= 0
            and code[before] == "["
            and after < len(code)
            and code[after] == "]"
        ):
            records.append(("DYNAMIC_TEMPLATE_KEY", raw, start))
    sensitive_static_values: list[tuple[str, int, int]] = []
    for kind, raw, start, end in key_literals:
        if kind == "TEMPLATE_LITERAL" and "${" in raw:
            continue
        value = _decode_javascript_static_string(raw)
        if value in forbidden:
            sensitive_static_values.append((value, start, end))
    for _, raw, start, end in key_literals:
        before = start - 1
        while before >= 0 and code[before].isspace():
            before -= 1
        after = end
        while after < len(code) and code[after].isspace():
            after += 1
        if before < 0 or code[before] != "[" or after >= len(code) or code[after] != "]":
            continue
        value = _decode_javascript_static_string(raw)
        if value in forbidden:
            records.append(("COMPUTED_KEY", value, start))
    concatenated_sensitive_values: list[tuple[str, int, int]] = []
    for literal_index, (_, raw, start, end) in enumerate(key_literals):
        before = start - 1
        while before >= 0 and code[before].isspace():
            before -= 1
        direct_bracket = before >= 0 and code[before] == "["
        parts = [_decode_javascript_static_string(raw)]
        cursor = end
        next_index = literal_index + 1
        while next_index < len(key_literals):
            while cursor < len(code) and code[cursor].isspace():
                cursor += 1
            if cursor >= len(code) or code[cursor] != "+":
                break
            cursor += 1
            _, next_raw, next_start, next_end = key_literals[next_index]
            while cursor < next_start and code[cursor].isspace():
                cursor += 1
            if cursor != next_start:
                break
            parts.append(_decode_javascript_static_string(next_raw))
            cursor = next_end
            next_index += 1
        if len(parts) < 2:
            continue
        concatenation_end = cursor
        while cursor < len(code) and code[cursor].isspace():
            cursor += 1
        value = "".join(parts)
        if value in forbidden:
            concatenated_sensitive_values.append(
                (value, start, concatenation_end)
            )
            if direct_bracket and cursor < len(code) and code[cursor] == "]":
                records.append(("CONCATENATED_KEY", value, start))
    sensitive_value_spans = sensitive_static_values + concatenated_sensitive_values
    sensitive_aliases: dict[str, str] = {}
    for value, start, _ in sensitive_value_spans:
        assignment = re.search(
            r"(?:\b(?:const|let|var)\s+)?"
            r"(?P<name>[A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*$",
            code[max(0, start - 256) : start],
            re.ASCII,
        )
        if assignment is not None:
            sensitive_aliases[assignment.group("name")] = value
    changed = True
    while changed:
        changed = False
        for match in re.finditer(
            r"(?:\b(?:const|let|var)\s+)?"
            r"(?P<target>[A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*"
            r"(?P<source>[A-Za-z_$][A-Za-z0-9_$]*)\b",
            code,
            re.ASCII,
        ):
            source_name = match.group("source")
            target_name = match.group("target")
            if source_name in sensitive_aliases and target_name not in sensitive_aliases:
                sensitive_aliases[target_name] = sensitive_aliases[source_name]
                changed = True
    for alias, value in sensitive_aliases.items():
        for match in re.finditer(
            rf"\[\s*{re.escape(alias)}\s*\]", code, re.ASCII
        ):
            records.append(("ALIASED_KEY", value, match.start()))
    return sorted(records, key=lambda record: record[2])


def _javascript_slash_inventory(
    source: str,
) -> list[tuple[str, int, int, str]]:
    """Classify every executable JavaScript slash token without ambiguity."""

    code, literals, _ = _javascript_lexical_inventory(source)
    records: list[tuple[str, int, int, str]] = [
        ("REGEX", start, end, source[start:end])
        for kind, start, end in literals
        if kind == "REGEX_LITERAL"
    ]
    index = 0
    while index < len(code):
        if code[index] != "/":
            index += 1
            continue
        if index + 1 < len(code) and code[index + 1] == "=":
            records.append(("DIVIDE_ASSIGN", index, index + 2, source[index : index + 2]))
            index += 2
            continue
        records.append(("DIVIDE", index, index + 1, source[index]))
        index += 1
    return sorted(records, key=lambda record: record[1])


def _javascript_code_view(source: str) -> str:
    return _javascript_lexical_inventory(source)[0]


def _javascript_literal_inventory(
    source: str,
) -> list[tuple[str, str, int, int]]:
    return [
        (kind, source[start:end], start, end)
        for kind, start, end in _javascript_lexical_inventory(source)[1]
    ]


def _javascript_structural_view(source: str) -> str:
    code = _javascript_code_view(source)
    output: list[str] = []
    cursor = 0
    for kind, start, end in _javascript_lexical_inventory(source)[1]:
        if start < cursor:
            assert end <= cursor, ("Partially overlapping JavaScript literals", start, end)
            continue
        output.append(code[cursor:start])
        encoded = source[start:end].encode("utf-8").hex().upper()
        output.append(f"<MRIE_{kind}:{encoded}>")
        cursor = end
    output.append(code[cursor:])
    return re.sub(r"\s+", "", "".join(output))


def _javascript_function_spans(source: str) -> list[tuple[str, int, int, int]]:
    code = _javascript_code_view(source)
    spans: list[tuple[str, int, int, int]] = []
    for match in re.finditer(
        r"\b(?:async\s+)?function\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*\(",
        code,
        re.ASCII,
    ):
        parameter_open = code.rfind("(", match.start(), match.end())
        parameter_close = _powershell_delimited_end(code, parameter_open, "(", ")")
        body_open = parameter_close + 1
        while body_open < len(code) and code[body_open].isspace():
            body_open += 1
        assert body_open < len(code) and code[body_open] == "{", (
            "JavaScript function body missing",
            match.group(1),
        )
        body_close = _powershell_delimited_end(code, body_open, "{", "}")
        spans.append((match.group(1), match.start(), body_open, body_close))
    return spans


def _javascript_owner_name(
    spans: list[tuple[str, int, int, int]], offset: int
) -> str:
    containing = [span for span in spans if span[2] < offset < span[3]]
    if not containing:
        return "<TOP_LEVEL>"
    return min(containing, key=lambda span: span[3] - span[2])[0]


def _javascript_direct_call_records(
    source: str, name: str
) -> list[tuple[str, str, int]]:
    code = _javascript_code_view(source)
    spans = _javascript_function_spans(source)
    records: list[tuple[str, str, int]] = []
    for match in re.finditer(
        rf"(?<![A-Za-z0-9_$?.])\b{re.escape(name)}\s*\(",
        code,
        re.ASCII,
    ):
        prefix = code[max(0, match.start() - 32) : match.start()]
        if re.search(r"\bfunction\s*$", prefix, re.ASCII):
            continue
        records.append((name, _javascript_owner_name(spans, match.start()), match.start()))
    return records


def _javascript_member_call_records(
    source: str,
) -> list[tuple[str, str, str, str, int]]:
    code = _javascript_code_view(source)
    spans = _javascript_function_spans(source)
    records: list[tuple[str, str, str, str, int]] = []
    pattern = re.compile(
        r"(?P<receiver>[A-Za-z_$][A-Za-z0-9_$]*(?:\s*\.\s*[A-Za-z_$][A-Za-z0-9_$]*)*)"
        r"\s*(?P<operator>\?\.|\.)\s*(?P<member>[A-Za-z_$][A-Za-z0-9_$]*)\s*\(",
        re.ASCII,
    )
    for match in pattern.finditer(code):
        records.append(
            (
                re.sub(r"\s+", "", match.group("receiver")),
                match.group("operator"),
                match.group("member"),
                _javascript_owner_name(spans, match.start()),
                match.start(),
            )
        )
    return records


def _javascript_bracket_access_records(
    source: str,
) -> list[tuple[str, str, str, int]]:
    """Return literal and dynamic bracket-member access records."""

    code = _javascript_code_view(source)
    literal_by_start = {
        start: (kind, raw, end)
        for kind, raw, start, end in _javascript_literal_inventory(source)
    }
    records: list[tuple[str, str, str, int]] = []
    for match in re.finditer(
        r"(?P<receiver>[A-Za-z_$][A-Za-z0-9_$]*)\s*(?P<optional>\?\.)?\s*\[",
        code,
        re.ASCII,
    ):
        opening = code.index("[", match.start(), match.end())
        closing = _powershell_delimited_end(code, opening, "[", "]")
        member_start = opening + 1
        while member_start < closing and source[member_start].isspace():
            member_start += 1
        if member_start in literal_by_start:
            kind, raw, literal_end = literal_by_start[member_start]
            assert not code[literal_end:closing].strip(), (
                "Compound JavaScript literal member expression",
                source[opening : closing + 1],
            )
            records.append(
                (
                    match.group("receiver"),
                    "OPTIONAL_LITERAL" if match.group("optional") else kind,
                    raw,
                    match.start(),
                )
            )
        else:
            records.append(
                (
                    match.group("receiver"),
                    "OPTIONAL_DYNAMIC" if match.group("optional") else "DYNAMIC",
                    source[member_start:closing].strip(),
                    match.start(),
                )
            )
    return records


def _javascript_cleanup_control_inventory(source: str) -> list[str]:
    control = re.compile(
        r"\b(?:return|break|continue|throw)\b|"
        r"\bprocess\s*\.\s*exit\s*\(",
        re.IGNORECASE,
    )
    return [
        line.strip()
        for line in _javascript_code_view(source).splitlines()
        if control.search(line)
    ]


def _assert_no_indirect_powershell_mutator(source: str) -> None:
    code = _powershell_semantic_code_view(source)
    banned_commands = (
        r"(?:get|set|new|clear|remove)-(?:variable|item|content|alias)|"
        r"(?:copy|move|rename)-(?:item|property)|"
        r"(?:get|set|new)-alias|"
        r"invoke-expression|invoke-command|get-command|"
        r"start-process|stop-process|start-job|wait-job|receive-job|remove-job|"
        r"new-pssession|enter-pssession|exit-pssession|import-module|"
        r"new-module|add-type|"
        r"(?:gv|sv|set|nv|clv|rv|gi|si|ni|cli|ri|gal|sal|nal|"
        r"gc|sc|ac|clc|rc|copy|cp|cpi|move|mv|mi|ren|rni|iex|icm|gcm)"
    )
    assert re.search(rf"\b(?:{banned_commands})\b", code, re.IGNORECASE | re.ASCII) is None
    assert re.search(
        r"\b(?:variable|alias|env|function|filesystem|registry|cert|wsman):",
        code,
        re.IGNORECASE | re.ASCII,
    ) is None
    assert re.search(
        r"\$executioncontext\s*\.\s*(?:sessionstate|invokecommand)\b|"
        r"\$[A-Za-z_][A-Za-z0-9_]*\s*\.\s*"
        r"(?:invoke|invokewithcontext|addscript|addcommand|getnewclosure)\s*\(|"
        r"\[\s*scriptblock\s*\]\s*::\s*create\s*\(|"
        r"\[\s*(?:system\.management\.automation\.)?powershell\s*\]\s*::\s*"
        r"(?:create|new)\s*\(|"
        r"\[\s*(?:system\.management\.automation\.runspaces\.)?"
        r"runspacefactory\s*\]\s*::|"
        r"\b(?:scriptblock|runspace|runspacepool|pssession|job)\b",
        code,
        re.IGNORECASE | re.ASCII,
    ) is None
    assert re.search(
        r"(?m)(?:^|[;|{}])\s*\.\s*[^\s;|{}]+|"
        r"&\s*(?:\$|\(|\[|\{)|--%",
        code,
        re.IGNORECASE | re.ASCII,
    ) is None
    assert re.search(r"\bdynamicparam\b", code, re.IGNORECASE | re.ASCII) is None


def _powershell_function_block(source: str, name: str) -> str:
    span = _powershell_function_span(source, name)
    return source[span[3] : span[5] + 1]


def _top_level_function_block(source: str, name: str) -> str:
    span = _powershell_function_span(source, name)
    code = _powershell_code_view(source)
    assert _powershell_brace_depth_at(code, 0, span[3]) == 0, (name, span)
    return source[span[3] : span[5] + 1]


def _source_slice(source: str, start_token: str, end_token: str) -> str:
    start = source.index(start_token)
    end = source.index(end_token, start + len(start_token))
    return source[start:end]


def _canonical_inventory_sha256(records: object) -> str:
    encoded = json.dumps(
        records,
        ensure_ascii=True,
        separators=(",", ":"),
    ).encode("utf-8", errors="strict")
    return hashlib.sha256(encoded).hexdigest().upper()


def _source_line_record(source: str, offset: int) -> tuple[int, str]:
    line_number = source.count("\n", 0, offset) + 1
    line_start = source.rfind("\n", 0, offset) + 1
    line_end = source.find("\n", offset)
    if line_end < 0:
        line_end = len(source)
    return line_number, source[line_start:line_end].removesuffix("\r").strip()


def _powershell_variable_leaf_name(name: str) -> str:
    """Return the variable name after any explicit scope/provider prefix."""

    assert name
    return name.rsplit(":", 1)[-1]


def _powershell_sensitive_splat_inventory(
    source: str, variable: str
) -> list[tuple[str, str, int, int, str]]:
    """Inventory every executable splat whose leaf matches a sensitive name."""

    code = _powershell_joined_code_view(source)
    callables = _powershell_callable_spans(source)
    records: list[tuple[str, str, int, int, str]] = []
    for match in re.finditer(
        r"(?<![A-Za-z0-9_@$])@"
        r"(?P<name>(?:(?:[A-Za-z_][A-Za-z0-9_]*):)?"
        r"[A-Za-z_][A-Za-z0-9_]*)",
        code,
        re.ASCII,
    ):
        name = match.group("name")
        if _powershell_variable_leaf_name(name).casefold() != variable.casefold():
            continue
        start = match.start()
        containing = [
            record for record in callables if record[4] < start < record[5]
        ]
        owner = (
            min(containing, key=lambda record: record[5] - record[4])[2]
            if containing
            else "<TOP_LEVEL>"
        )
        line_number, line_text = _source_line_record(source, start)
        records.append(
            (source[start : match.end()], owner, start, line_number, line_text)
        )
    return records


def _powershell_sensitive_variable_inventory(
    source: str, variable: str
) -> list[tuple[str, str, int, int, str]]:
    callables = _powershell_callable_spans(source)
    records: list[tuple[str, str, int, int, str]] = []
    for raw, name, _, start, _ in _powershell_variable_tokens(source):
        if _powershell_variable_leaf_name(name).casefold() != variable.casefold():
            continue
        line_number, line_text = _source_line_record(source, start)
        containing = [
            record for record in callables if record[4] < start < record[5]
        ]
        owner = (
            min(containing, key=lambda record: record[5] - record[4])[2]
            if containing
            else "<TOP_LEVEL>"
        )
        records.append(
            (
                raw,
                owner,
                start,
                line_number,
                line_text,
            )
        )
    return records


def _assert_tokens_in_order(source: str, tokens: tuple[str, ...]) -> None:
    positions = [source.index(token) for token in tokens]
    assert positions == sorted(positions)


def _assert_powershell_call_bracket(
    source: str,
    call_token: str,
    before_token: str,
    after_token: str,
) -> None:
    lines = source.splitlines()
    folded_call = _normalize_powershell_code(call_token)
    call_indexes = [
        index
        for index, line in enumerate(lines)
        if folded_call in _normalize_powershell_code(line)
        and not line.lstrip().casefold().startswith("function ")
    ]
    assert len(call_indexes) == 1, (call_token, call_indexes)
    call_index = call_indexes[0]
    assert before_token in lines[call_index - 1], (call_token, lines[call_index - 1])
    call_end = call_index
    while lines[call_end].rstrip().endswith("`"):
        call_end += 1
    assert after_token in lines[call_end + 1], (call_token, lines[call_end + 1])


def _assert_javascript_call_bracket(
    source: str,
    call_token: str,
    before_token: str,
    after_token: str,
) -> None:
    lines = source.splitlines()
    call_view = _javascript_structural_view(call_token)
    line_views = [_javascript_structural_view(line) for line in lines]
    call_indexes = [
        index for index, line_view in enumerate(line_views) if call_view in line_view
    ]
    assert len(call_indexes) == 1, (call_token, call_indexes)
    call_index = call_indexes[0]
    assert _javascript_structural_view(f'"{before_token}"') in line_views[
        call_index - 1
    ]
    assert _javascript_structural_view(f'"{after_token}"') in line_views[
        call_index + 1
    ]


def _powershell_call_blocks(source: str, call_token: str) -> list[str]:
    lines = source.splitlines()
    blocks: list[str] = []
    folded_call = _normalize_powershell_code(call_token)
    for index, line in enumerate(lines):
        if folded_call not in _normalize_powershell_code(line):
            continue
        block_lines = [line.strip().removesuffix("`").rstrip()]
        while lines[index].rstrip().endswith("`"):
            index += 1
            block_lines.append(lines[index].strip().removesuffix("`").rstrip())
        blocks.append(" ".join(block_lines))
    return blocks


def _assert_powershell_call_followed_by_try(source: str, call_token: str) -> None:
    lines = source.splitlines()
    folded_call = _normalize_powershell_code(call_token)
    call_indexes = [
        index
        for index, line in enumerate(lines)
        if folded_call in _normalize_powershell_code(line)
    ]
    assert len(call_indexes) == 1, (call_token, call_indexes)
    call_end = call_indexes[0]
    while lines[call_end].rstrip().endswith("`"):
        call_end += 1
    assert lines[call_end + 1].strip().casefold() == "try {"


def _assert_parenthesized_assignment_followed_by_try(
    source: str, assignment_token: str
) -> None:
    lines = source.splitlines()
    folded_assignment = _normalize_powershell_code(assignment_token)
    assignments = [
        index
        for index, line in enumerate(lines)
        if folded_assignment in _normalize_powershell_code(line)
    ]
    assert len(assignments) == 1, (assignment_token, assignments)
    assignment_end = assignments[0]
    parenthesis_depth = 0
    while assignment_end < len(lines):
        parenthesis_depth += lines[assignment_end].count("(")
        parenthesis_depth -= lines[assignment_end].count(")")
        assert parenthesis_depth >= 0, (assignment_token, lines[assignment_end])
        if parenthesis_depth == 0:
            break
        assignment_end += 1
    assert assignment_end < len(lines) and parenthesis_depth == 0
    following = assignment_end + 1
    while following < len(lines) and not lines[following].strip():
        following += 1
    assert following < len(lines)
    assert lines[following].strip().casefold() == "try {"


def _assert_primitive_immediately_deadline_bracketed(
    source: str, primitive: str
) -> None:
    lines = source.splitlines()
    folded_primitive = _normalize_powershell_code(primitive)
    assert _normalize_powershell_code(source).count(folded_primitive) == 1
    primitive_lines = [
        index
        for index, line in enumerate(lines)
        if folded_primitive in _normalize_powershell_code(line)
    ]
    assert len(primitive_lines) == 1, (primitive, primitive_lines)
    operation_start = primitive_lines[0]
    previous = operation_start - 1
    while previous >= 0 and not lines[previous].strip():
        previous -= 1
    assert previous >= 0
    assert lines[previous].strip().casefold() == "assert-mriepublicationdeadline"

    parenthesis_depth = 0
    operation_end = operation_start
    while operation_end < len(lines):
        parenthesis_depth += lines[operation_end].count("(")
        parenthesis_depth -= lines[operation_end].count(")")
        assert parenthesis_depth >= 0, (primitive, lines[operation_end])
        if parenthesis_depth == 0:
            break
        operation_end += 1
    assert operation_end < len(lines) and parenthesis_depth == 0
    following = operation_end + 1
    while following < len(lines) and not lines[following].strip():
        following += 1
    assert following < len(lines)
    assert lines[following].strip().casefold() == "assert-mriepublicationdeadline"


def test_rule103_static_surfaces_are_present_and_bounded() -> None:
    maximums = {
        TRANSPORT: 2_097_152,
        ENTRY: 4_194_304,
        VERIFIER: 4_194_304,
        PUBLISHER: 4_194_304,
    }
    for path, maximum in maximums.items():
        raw = _source_bytes(path)
        assert 0 < len(raw) <= maximum
        assert not raw.startswith(b"\xef\xbb\xbf")
        assert b"\x00" not in raw


def test_powershell_callable_definitions_are_unscoped_unique_functions() -> None:
    expected_counts = {
        ENTRY: (43, 37),
        VERIFIER: (124, 124),
        PUBLISHER: (52, 1),
        SECURITY_GATE: (29, 29),
    }
    expected_top_level_identities = {
        ENTRY: (
            "A2650D9AD7A2350F83D96809E8063FFCF51D8F7E371296D3B6428DA1E61E6709",
            76_805,
            "A1B4277115E05E1D0333ACC5E19B9632F2651A7219899AB3CB8C9F8F227667D4",
        ),
        VERIFIER: (
            "E532AAFC4BFFEB88C690E87D8CE8DC43EDF01E300538F1AC7DBCE40DC1E0DA43",
            2_387,
            "BB2ED6E3D86D2B683AF8A4D96958D0D60E84C4DB5688880744A302892327F06E",
        ),
        PUBLISHER: (
            "30CF9786DFC239DA893D984140B91EE47BEA36FD3D208CEF8D4FEBC4FD60A779",
            189,
            "E7ADA74AE9F002B5B0C12F87DB290539CF8E9B5C61E3403C11D83D2150AC4CBA",
        ),
        SECURITY_GATE: (
            "1B8516AD7A079BF875E4598B748CF4136C957F7A03D528B5A0E71EBF0929EFDA",
            69_830,
            "38904B3F9AF603B74E2122FD53EB334EFAA7F770D6D4CAAC3EE25AF633875E6E",
        ),
    }
    for path, (expected_total, expected_top_level) in expected_counts.items():
        source = _source(path)
        callables = _powershell_callable_spans(source)
        assert callables
        assert all(kind == "function" and not scope for kind, scope, *_ in callables)
        function_names = [name for _, _, name, *_ in callables]
        assert len(function_names) == len({name.casefold() for name in function_names})
        assert len(callables) == expected_total
        top_level, remainder = _powershell_top_level_partition(source)
        assert len(top_level) == expected_top_level
        expected_name_sha256, expected_remainder_bytes, expected_remainder_sha256 = (
            expected_top_level_identities[path]
        )
        assert _canonical_inventory_sha256([span[2] for span in top_level]) == (
            expected_name_sha256
        )
        remainder_bytes = remainder.encode("utf-8", errors="strict")
        assert len(remainder_bytes) == expected_remainder_bytes
        assert hashlib.sha256(remainder_bytes).hexdigest().upper() == (
            expected_remainder_sha256
        )

        if path in {VERIFIER, PUBLISHER}:
            for left, right in zip(top_level, top_level[1:], strict=False):
                assert not _powershell_code_view(
                    source[left[5] + 1 : right[3]]
                ).strip()
            assert not _powershell_code_view(source[top_level[-1][5] + 1 :]).strip()
        if path == PUBLISHER:
            assert not _powershell_code_view(source[: top_level[0][3]]).strip()


def test_rule103_lexers_surface_hidden_executable_syntax_without_decoys() -> None:
    powershell_sample = (
        "'& literal-only'\n"
        "@'\n$( & literal-here-only )\n'@\n"
        '@"\nraw $( & "expandable-call" ) and $(. $'
        + "{dotTarget})\n"
        + '"@\n'
        + '"outer $( & $script:callTarget )"\n'
        + "& "
        + chr(96)
        + "\n git status\n"
    )
    powershell_code = _powershell_code_view(powershell_sample)
    assert "literal-only" not in powershell_code
    assert "literal-here-only" not in powershell_code
    assert _powershell_invocation_inventory(powershell_sample) == [
        ("CALL", "LITERAL", '"expandable-call"', 58),
        ("DOT_SOURCE", "VARIABLE", "$" + "{dotTarget}", 86),
        ("CALL", "VARIABLE", "$script:callTarget", 115),
        ("CALL", "BARE", "git", 139),
    ]
    assert [
        (raw, name, context)
        for raw, name, context, _, _ in _powershell_variable_tokens(
            powershell_sample
        )
    ] == [
        (
            "$" + "{dotTarget}",
            "dotTarget",
            "EXPANDABLE_HERE_STRING_SUBEXPRESSION",
        ),
        (
            "$script:callTarget",
            "script:callTarget",
            "DOUBLE_QUOTED_STRING_SUBEXPRESSION",
        ),
    ]

    javascript_sample = (
        'const decoy = /process\\?\\.exit\\(\\)/g;\n'
        'const text = "eval(process.exit())";\n'
        "const nested = "
        + chr(96)
        + "raw $"
        + "{outer?.ok("
        + chr(96)
        + "inner $"
        + "{process?.exit()}"
        + chr(96)
        + ")}"
        + chr(96)
        + ";\n"
        'child_process["exec"]();\n'
        "const ratio = total / count;\n"
        "pr\\u006fcess.exit();\n"
    )
    javascript_code = _javascript_code_view(javascript_sample)
    assert javascript_code.count("process?.exit()") == 1
    assert "eval" not in javascript_code
    assert "total / count" in javascript_code
    assert "\\u006f" in javascript_code
    assert _javascript_bracket_access_records(javascript_sample) == [
        ("child_process", "DOUBLE_QUOTED_STRING", '"exec"', 138)
    ]
    for division_sample in (
        "x++ / process.exit() / y;",
        'x-- / globalThis["process"]["exit"]() / y;',
        "(x) / process.exit() / z;",
        "const value = {} / process.exit() / z;",
        "object.if(value) / process.exit() / z;",
        "object.await / process.exit() / z;",
    ):
        division_code = _javascript_code_view(division_sample)
        assert "process" in division_code
        assert [
            kind for kind, _, _, _ in _javascript_slash_inventory(division_sample)
        ] == ["DIVIDE", "DIVIDE"]
    assert [
        kind
        for kind, _, _, _ in _javascript_slash_inventory("value /= divisor;")
    ] == ["DIVIDE_ASSIGN"]
    for regex_sample in (
        "if (ok) /process\\.exit/.test(value);",
        "if (ok) {} /process[.]exit/.test(value);",
        "function f() {} /process[.]exit/.test(value);",
        "class C {} /process[.]exit/.test(value);",
        "{} /process[.]exit/.test(value);",
        "function f() { return /process[.]exit/.test(value); }",
        "async function f() { await /process[.]exit/.test(value); }",
        "const values = [.../process/.exec(value)];",
        r"const accepted = /[/\\]process[.]exit/i.test(value);",
    ):
        assert "process" not in _javascript_code_view(regex_sample)
        assert [
            kind for kind, _, _, _ in _javascript_slash_inventory(regex_sample)
        ] == ["REGEX"]
    with pytest.raises(AssertionError):
        _javascript_code_view("if (ok) /unterminated[;")
    for invalid_regex in (
        "/accepted/gg;",
        "/accepted/z;",
        "/accepted/uv;",
        "/accepted/g1;",
        "/accepted/g_;",
        "/accepted/g$;",
        r"/accepted/g\u0069;",
        "/accepted/g" + chr(233) + ";",
        "/accepted\\\ncontinued/;",
    ):
        with pytest.raises(AssertionError):
            _javascript_code_view(invalid_regex)
    for capability_sample in (
        '(process)["exit"]();',
        '(globalThis)["pr\\u006fcess"]["exit"]();',
        'globalThis?.["process"]?.["exit"]?.();',
        "const p = process; p.exit(1);",
        "const { exit } = process;",
        'process.getBuiltinModule("node:fs");',
        'await import("node:fs");',
        '(0, eval)("ignored");',
        'spawn.call(null, "ignored");',
        'Reflect["apply"](fn, null, []);',
        'object["constr\\u0075ctor"];',
        'object["con" + "structor"];',
        "object[`constructor`];",
        'const key = "constructor"; object[key];',
        'const key = "con" + "structor"; object[key];',
    ):
        assert _javascript_sensitive_capability_inventory(capability_sample)
    for computed_member_sample in (
        "object?.[key];",
        '"masked"[key];',
        '"masked"/* comment */[key];',
        "object.return[key];",
        "const of = {}; of[key];",
        "object.of[key];",
        "for (const item of of[key]) {}",
        'object[parts.join("")];',
        'const key = parts.join(""); object?.[key];',
        "const key = String.fromCharCode(99, 111, 110, 115, 116, 114, 117, 99, 116, 111, 114); object[key];",
        "object[makeKey()];",
    ):
        assert _javascript_bracket_pair_records(computed_member_sample)
        assert _javascript_computed_member_records(computed_member_sample)
    contextual_array_sample = "for (const leaf of [a, b]) {}"
    assert len(_javascript_bracket_pair_records(contextual_array_sample)) == 1
    assert _javascript_computed_member_records(contextual_array_sample) == []
    with pytest.raises(AssertionError, match="Unmatched JavaScript opening brackets"):
        _javascript_bracket_pair_records("const value = [1, 2;")
    with pytest.raises(AssertionError, match="Unmatched JavaScript closing bracket"):
        _javascript_bracket_pair_records("const value = 1];")
    for runtime_key_sample in (
        'const parts = ["con", "structor"]; '
        'const key = parts.join(""); object[key];',
        'const box = { key: "constructor" }; object[box.key];',
        'object[parts.join("")];',
        "const key = String.fromCharCode(99, 111, 110); object[key];",
        "object[String.fromCodePoint(99, 111, 110)];",
    ):
        assert _javascript_runtime_key_construction_records(runtime_key_sample)

    canonical_variable_array = "@($First,\n  $Second)"
    canonical_variable_open = canonical_variable_array.index("(")
    canonical_variable_span = (
        canonical_variable_open,
        _powershell_delimited_end(
            _powershell_code_view(canonical_variable_array),
            canonical_variable_open,
            "(",
            ")",
        ),
    )
    assert _powershell_array_variable_values(
        canonical_variable_array, canonical_variable_span
    ) == ["First", "Second"]
    for rejected_variable_array in (
        "@($First,)",
        "@(${First})",
        "@($First, 'Second')",
        "@($First; $Second)",
    ):
        rejected_open = rejected_variable_array.index("(")
        rejected_span = (
            rejected_open,
            _powershell_delimited_end(
                _powershell_code_view(rejected_variable_array),
                rejected_open,
                "(",
                ")",
            ),
        )
        try:
            _powershell_array_variable_values(rejected_variable_array, rejected_span)
        except AssertionError:
            pass
        else:
            raise AssertionError(
                ("Noncanonical variable array was accepted", rejected_variable_array)
            )

    canonical_literal_array = "@('First',\n  'Second')"
    canonical_literal_open = canonical_literal_array.index("(")
    canonical_literal_span = (
        canonical_literal_open,
        _powershell_delimited_end(
            _powershell_code_view(canonical_literal_array),
            canonical_literal_open,
            "(",
            ")",
        ),
    )
    assert _powershell_literal_array_values(
        canonical_literal_array, canonical_literal_span, "'"
    ) == ["First", "Second"]
    for rejected_literal_array in (
        "@('First',)",
        '@("First")',
        "@('First', $Second)",
    ):
        rejected_open = rejected_literal_array.index("(")
        rejected_span = (
            rejected_open,
            _powershell_delimited_end(
                _powershell_code_view(rejected_literal_array),
                rejected_open,
                "(",
                ")",
            ),
        )
        try:
            _powershell_literal_array_values(
                rejected_literal_array, rejected_span, "'"
            )
        except AssertionError:
            pass
        else:
            raise AssertionError(
                ("Noncanonical literal array was accepted", rejected_literal_array)
            )

    canonical_return = (
        "function Invoke-Sample {\n"
        "    param()\n"
        "    return [ordered]@{\n"
        "        first = $First\n"
        "        second = $Second\n"
        "    }\n"
        "}\n"
    )
    canonical_return_span = _powershell_callable_spans(canonical_return)[0]
    assert _powershell_direct_ordered_return_keys(
        canonical_return, canonical_return_span
    ) == ["first", "second"]
    injected_return = canonical_return.replace(
        "first = $First", "first = $First; injected = $Second"
    )
    try:
        _powershell_direct_ordered_return_keys(
            injected_return, _powershell_callable_spans(injected_return)[0]
        )
    except AssertionError:
        pass
    else:
        raise AssertionError("Same-line ordered-return injection was accepted")


def test_powershell_executable_views_reject_hidden_routes_and_alternate_exits() -> None:
    entry = _source(ENTRY)
    verifier = _source(VERIFIER)
    publisher = _source(PUBLISHER)
    gate = _source(SECURITY_GATE)

    for source in (entry, verifier, publisher, gate):
        code = _powershell_code_view(source)
        assert len(code) == len(source)
        assert [index for index, char in enumerate(code) if char in "\r\n"] == [
            index for index, char in enumerate(source) if char in "\r\n"
        ]
        assert "<#" not in code and "#>" not in code
        assert all(ord(character) < 128 for character in code)

    # A backtick can only be an immediately adjacent physical line
    # continuation.  Escaped command/route tokens cannot disappear into a
    # benign-looking executable identifier.
    for source in (entry, verifier, publisher, gate):
        code = _powershell_code_view(source)
        for match in re.finditer("`", code):
            assert match.start() > 0 and source[match.start() - 1] in " \t", (
                source[max(0, match.start() - 16) : match.start() + 16],
            )
            assert source.startswith("`\r\n", match.start()) or source.startswith(
                "`\n", match.start()
            ), source[match.start() : match.start() + 16]

    # Entry has exactly two structurally admitted dot-sourced executor loads;
    # every other mutable/dynamic route is refused from the executable view.
    entry_source_lines, entry_code_lines = _powershell_source_and_code_lines(entry)
    dot_source_lines = [
        source_line.strip()
        for source_line, code_line in zip(
            entry_source_lines, entry_code_lines, strict=True
        )
        if re.fullmatch(r"\s*\.\s*\$[A-Za-z][A-Za-z0-9_]*\s*", code_line, re.ASCII)
    ]
    assert dot_source_lines == [
        ". $VerifierExecutorPath",
        ". $PublisherExecutorPath",
    ]
    assert [
        source_line.strip()
        for source_line, code_line in zip(
            entry_source_lines, entry_code_lines, strict=True
        )
        if "executorpath" in code_line.casefold() and "=" in code_line
    ] == [
        "$VerifierExecutorPath = [string] $VerifierLease.path",
        "$PublisherExecutorPath = [string] $PublisherLease.path",
    ]
    entry_without_admitted_dot_source = re.sub(
        r"(?im)^\s*\.\s*\$(?:verifier|publisher)executorpath\s*$",
        "",
        entry,
    )
    admitted_session_state_lookup = (
        "$Command = $ExecutionContext.SessionState.InvokeCommand.GetCommand(\n"
        "        $Name,\n"
        "        [System.Management.Automation.CommandTypes]::Function\n"
        "    )"
    )
    assert entry.count(admitted_session_state_lookup) == 1
    assert _powershell_code_owner_names(
        entry,
        r"\$executioncontext\s*\.\s*sessionstate\s*\.\s*invokecommand\s*\.\s*"
        r"getcommand\s*\(",
    ) == ["Assert-ExecutorCommandContract"]
    assert not _powershell_semantic_matches(entry, r"\bget-command\b")
    entry_without_admitted_routes = entry_without_admitted_dot_source.replace(
        admitted_session_state_lookup, ""
    )
    _assert_no_indirect_powershell_mutator(entry_without_admitted_routes)
    for source in (verifier, publisher):
        _assert_no_indirect_powershell_mutator(source)

    # A command hidden in an assignment, subexpression, comma expression,
    # script block, provider drive, or inline statement must remain visible in
    # the code view and therefore fail these global inventories.
    forbidden_dynamic_routes = (
        r"\b(?:invoke-expression|iex|invoke-command|icm|get-command|gcm|"
        r"start-process|saps|stop-process|add-type|new-object|"
        r"start-job|wait-job|receive-job|remove-job|new-pssession|"
        r"enter-pssession|exit-pssession|import-module|new-module)\b|"
        r"\$executioncontext\s*\.\s*(?:sessionstate|invokecommand)\b|"
        r"\$[A-Za-z_][A-Za-z0-9_]*\s*\.\s*"
        r"(?:invoke|invokewithcontext|addscript|addcommand|getnewclosure)\s*\(|"
        r"\[\s*scriptblock\s*\]\s*::\s*create\s*\(|"
        r"\[\s*(?:system\.management\.automation\.)?powershell\s*\]\s*::\s*"
        r"(?:create|new)\s*\(|"
        r"\[\s*(?:system\.management\.automation\.runspaces\.)?"
        r"runspacefactory\s*\]\s*::|"
        r"\b(?:variable|alias|env|function|filesystem|registry|cert|wsman):|"
        r"&\s*(?:\$|\(|\[|\{)|"
        r"(?m:(?:^|[;|{}])\s*\.\s*[^\s;|{}]+)|--%"
    )
    for source in (entry_without_admitted_routes, verifier, publisher):
        assert not _powershell_semantic_matches(source, forbidden_dynamic_routes)
        assert "&" not in _powershell_semantic_code_view(source)

    # The corrected entry and raw verifier resolve no pipeline command.  The
    # unchanged publisher retains its one exact host-core projection.
    foreach_object_inventory = (
        (entry, []),
        (verifier, []),
        (publisher, ["Invoke-MrieHelperPublication"]),
    )
    for source, expected_owners in foreach_object_inventory:
        assert len(_powershell_semantic_matches(source, r"\bforeach-object\b")) == len(
            expected_owners
        )
        assert _powershell_code_owner_names(
            source, r"\|\s*foreach-object\s*\{"
        ) == expected_owners

    # No corrected child surface may depend on a module-backed filesystem or
    # ordering command.  Module import stays forbidden everywhere; the only
    # accepted externally resolved command in each script is host-core.
    for source in (entry, verifier, publisher):
        assert not _powershell_semantic_matches(
            source, r"\b(?:get-item|sort-object|import-module)\b"
        )
        assert len(_powershell_semantic_matches(source, r"\bset-strictmode\b")) == 1
    for source in (entry, verifier):
        assert not _powershell_semantic_matches(
            source, r"\b(?:get-command|foreach-object)\b"
        )

    # Resolve every executable canonical Verb-Noun command head against the
    # exact governed declaration surface. Entry may additionally reach only
    # the two executor functions supplied by its exact dot-sourced leases; raw
    # may reach only its own declarations. Set-StrictMode is the sole
    # host-core command admitted on either surface.
    canonical_command_head = re.compile(
        r"[A-Za-z][A-Za-z0-9]*-[A-Za-z][A-Za-z0-9-]*",
        re.ASCII,
    )
    entry_declarations = {
        name.casefold() for _, _, name, *_ in _powershell_callable_spans(entry)
    }
    raw_declarations = {
        name.casefold() for _, _, name, *_ in _powershell_callable_spans(verifier)
    }
    publisher_declarations = {
        name.casefold() for _, _, name, *_ in _powershell_callable_spans(publisher)
    }
    assert all(
        canonical_command_head.fullmatch(name)
        for name in entry_declarations | raw_declarations | publisher_declarations
    )
    exact_loaded_entry_commands = {
        "invoke-mriehelperrawverification",
        "invoke-mriehelperpublication",
    }
    assert exact_loaded_entry_commands <= raw_declarations | publisher_declarations
    semantic_command_surfaces = (
        (
            entry,
            entry_declarations | exact_loaded_entry_commands | {"set-strictmode"},
            entry_declarations,
            exact_loaded_entry_commands,
        ),
        (verifier, raw_declarations | {"set-strictmode"}, raw_declarations, set()),
    )
    for (
        surface,
        allowed_commands,
        locally_declared,
        expected_loaded_commands,
    ) in semantic_command_surfaces:
        reachable_command_heads = [
            record
            for record in _powershell_bare_command_head_inventory(surface)
            if record[1] == "BARE"
        ]
        assert reachable_command_heads
        assert all(
            head.casefold() in allowed_commands
            for head, _, _, _ in reachable_command_heads
        )
        reachable_names = {head.casefold() for head, _, _, _ in reachable_command_heads}
        assert (
            reachable_names - locally_declared - {"set-strictmode"}
        ) == expected_loaded_commands
        assert [
            (head, kind, owner)
            for head, kind, owner, _ in reachable_command_heads
            if head.casefold() == "set-strictmode"
        ] == [("Set-StrictMode", "BARE", "<TOP_LEVEL>")]

    alternate_exit_routes = (
        r"\[\s*(?:system\.)?environment\s*\]\s*::\s*(?:exit|failfast)\s*\(|"
        r"\$host\s*\.\s*setshouldexit\s*\(|"
        r"\[\s*system\.diagnostics\.process\s*\]\s*::\s*"
        r"getcurrentprocess\s*\(\s*\)\s*\.\s*kill\s*\(|"
        r"\b(?:stop-process|taskkill)\b"
    )
    for source in (entry, verifier, publisher):
        assert not _powershell_semantic_matches(source, alternate_exit_routes)
    entry_exit_matches = _powershell_code_matches(entry, r"\bexit\b")
    assert len(_powershell_semantic_matches(entry, r"\bexit\b")) == 1
    assert len(entry_exit_matches) == 1
    exit_start = entry_exit_matches[0].start()
    exit_line_end = entry.find("\n", exit_start)
    if exit_line_end == -1:
        exit_line_end = len(entry)
    assert re.fullmatch(
        r"(?i)exit\s+\$exitcode\s*", entry[exit_start:exit_line_end]
    )
    assert _powershell_brace_depth_at(_powershell_code_view(entry), 0, exit_start) == 0
    assert not _powershell_code_view(entry[exit_line_end:]).strip()
    for source in (verifier, publisher):
        assert not _powershell_semantic_matches(source, r"\bexit\b")

    publisher_code = _powershell_code_view(publisher)
    publisher_execution_or_network = (
        r"\b(?:new-object|invoke-webrequest|iwr|invoke-restmethod|irm|"
        r"start-bitstransfer|start-process|saps|stop-process|"
        r"invoke-expression|iex|invoke-command|icm|add-type)\b|"
        r"\[\s*(?:system\.)?net(?:\.|\])|"
        r"\[\s*uri\s*\]|\b(?:webclient|httpclient|socket|tcpclient|"
        r"udpclient|dns|runspace|pssession|job)\b|"
        r"\[\s*system\.diagnostics\.process\s*\]"
    )
    assert re.search(
        publisher_execution_or_network,
        publisher_code,
        re.IGNORECASE | re.ASCII,
    ) is None

    assert _powershell_invocation_inventory(entry) == [
        ("DOT_SOURCE", "VARIABLE", "$VerifierExecutorPath", 151425),
        ("DOT_SOURCE", "VARIABLE", "$PublisherExecutorPath", 151843),
    ]
    assert _powershell_invocation_inventory(verifier) == []
    assert _powershell_invocation_inventory(publisher) == []
    gate_invocations = _powershell_invocation_inventory(gate)
    assert gate_invocations == [
        ("CALL", "BARE", "git", 583143),
        ("CALL", "BARE", "git", 583380),
        ("CALL", "BARE", "git", 583558),
        ("CALL", "BARE", "git", 585612),
        ("CALL", "BARE", "git", 586809),
        ("CALL", "BARE", "git", 587430),
        ("CALL", "BARE", "git", 592310),
        ("CALL", "BARE", "git", 592439),
        ("CALL", "BARE", "git", 621979),
        ("CALL", "BARE", "git", 624369),
    ]
    assert [
        re.match(r"&\s+git\s+([A-Za-z-]+)", gate[offset:]).group(1)
        for _, _, _, offset in gate_invocations
    ] == [
        "status",
        "branch",
        "remote",
        "check-attr",
        "worktree",
        "ls-files",
        "check-ignore",
        "check-ignore",
        "log",
        "rev-list",
    ]

    assert [
        (kind, raw, start)
        for kind, raw, start, _ in _powershell_interpolation_subexpressions(entry)
    ] == [
        ("DOUBLE_QUOTED_STRING", "$($Lease.role)", 21603),
        ("DOUBLE_QUOTED_STRING", "$($Lease.role)", 21816),
        ("DOUBLE_QUOTED_STRING", "$($Lease.role)", 22109),
        ("DOUBLE_QUOTED_STRING", "$($Lease.role)", 22309),
        ("DOUBLE_QUOTED_STRING", "$($Lease.role)", 22439),
        ("DOUBLE_QUOTED_STRING", "$($Lease.role)", 22589),
        ("DOUBLE_QUOTED_STRING", "$($Lease.role)", 22747),
        ("DOUBLE_QUOTED_STRING", "$($Lease.role)", 22911),
        ("DOUBLE_QUOTED_STRING", "$($Lease.role)", 23056),
        ("DOUBLE_QUOTED_STRING", "$($Lease.role)", 23190),
        ("DOUBLE_QUOTED_STRING", "$($Names[$RecordIndex])", 45594),
        (
            "DOUBLE_QUOTED_STRING",
            "$(Get-SafeErrorText -Value $_.Exception.Message)",
            50514,
        ),
        (
            "DOUBLE_QUOTED_STRING",
            "$(Get-SafeErrorText -Value $PrimaryPublicationFailure.Message)",
            72734,
        ),
        (
            "DOUBLE_QUOTED_STRING",
            "$(Get-SafeErrorText -Value $_.Exception.Message)",
            72799,
        ),
        ("DOUBLE_QUOTED_STRING", "$($Missing -join ',')", 76446),
        ("DOUBLE_QUOTED_STRING", "$($Surplus -join ',')", 76479),
    ]
    assert _powershell_interpolation_subexpressions(verifier) == []
    assert _powershell_interpolation_subexpressions(publisher) == []
    assert [
        (raw, start)
        for _, raw, start, _ in _powershell_interpolation_subexpressions(gate)
    ] == [
        ("$($BoundMilliseconds)", 83186),
        ("$($aggregateContract.Candidate)", 409261),
        ("$($aggregateContract.Candidate)", 409451),
        ("$($aggregateContract.Candidate)", 415817),
        ("$($authorizationPayloadSha256.ToLowerInvariant())", 429435),
        ("$($batchSequence.ToString('0000'))", 476512),
        ("$((($continuousPaths.Count) + 1).ToString('0000'))", 495809),
        ("$($forbiddenTracked -join ', ')", 588147),
        ("$($signature.Name)", 622357),
        ("$($trackedFiles.Count)", 640613),
    ]
    for surface in (entry, verifier, publisher, gate):
        assert not _powershell_semantic_matches(surface, r"\bdynamicparam\b")


def test_publisher_wrapper_callables_and_actual_interface_are_exact() -> None:
    entry = _source(ENTRY)
    publisher = _source(PUBLISHER)
    publisher_code = _powershell_code_view(publisher)
    publisher_callables = _powershell_callable_spans(publisher)
    expected_publisher_callables = [
        "Invoke-MrieHelperPublication",
        "Assert-MriePublicationDeadline",
        "Close-MrieDisposable",
        "Join-MriePath",
        "Get-MrieParentPath",
        "Test-MrieFileExists",
        "Test-MrieDirectoryExists",
        "Get-MrieFileAttributes",
        "Open-MrieFileStream",
        "Get-MrieStreamLength",
        "Set-MrieStreamPosition",
        "Read-MrieStreamChunk",
        "Read-MrieStreamByte",
        "Write-MrieStreamBytes",
        "Flush-MrieStreamDurably",
        "Move-MrieFileNoReplace",
        "ConvertTo-MrieUtf8Bytes",
        "ConvertFrom-MrieUtf8Bytes",
        "ConvertTo-MrieAsciiBytes",
        "ConvertFrom-MrieAsciiBytes",
        "ConvertFrom-MrieBase64",
        "ConvertTo-MrieBase64",
        "Invoke-MrieRegexEscape",
        "Invoke-MrieRegexMatch",
        "ConvertTo-MrieListArray",
        "Join-MrieStringList",
        "Get-MriePlanValue",
        "Get-MrieFullPath",
        "Resolve-MrieFullPath",
        "Test-MriePathUnderRoot",
        "Assert-MrieNoReparseAncestors",
        "Get-MrieSha256HexFromBytes",
        "Read-MrieBoundedStreamBytes",
        "Open-MrieRetainedReadLease",
        "Assert-MrieRetainedReadLeaseIdentity",
        "ConvertFrom-MrieCanonicalEnvelope",
        "ConvertTo-MrieJsonString",
        "ConvertTo-MrieJsonInteger",
        "Test-MrieByteEquality",
        "ConvertTo-MrieCanonicalJson",
        "ConvertFrom-MrieCanonicalRecord",
        "Read-MrieCanonicalJsonString",
        "Read-MrieCanonicalJsonValue",
        "Assert-MrieExactObjectKeys",
        "Assert-MrieExactPayloadIdentityArray",
        "Test-MrieExactSha256",
        "Assert-MriePublishedIdentity",
        "Assert-MrieAcceptedVerificationRecord",
        "Assert-MrieAcceptedEntryTerminalRecord",
        "Assert-MrieAcceptedTransportTerminalRecord",
        "New-MrieCreateOnceOutput",
        "Publish-MrieTerminalManifest",
    ]
    assert [name for _, _, name, *_ in publisher_callables] == expected_publisher_callables
    assert all(kind == "function" and not scope for kind, scope, *_ in publisher_callables)

    outer = publisher_callables[0]
    assert outer[2] == "Invoke-MrieHelperPublication"
    top_level_callables = [
        span
        for span in publisher_callables
        if _powershell_brace_depth_at(publisher_code, 0, span[3]) == 0
    ]
    assert [(kind, scope, name) for kind, scope, name, *_ in top_level_callables] == [
        ("function", "", "Invoke-MrieHelperPublication")
    ]
    assert not publisher_code[: outer[3]].strip()
    assert not publisher_code[outer[5] + 1 :].strip()
    assert _powershell_outer_param_names(publisher, outer) == [
        "SourceEnvelopePath",
        "Plan",
        "AttemptRoot",
        "WorkRoot",
        "DisposableRoot",
        "EvidenceRoot",
        "MonotonicDeadlineTicks",
    ]
    assert _powershell_direct_ordered_return_keys(publisher, outer) == [
        "expected_refusal",
        "publication_outputs",
        "result_byte_count",
        "result_path",
        "result_sha256",
        "status",
    ]

    assert _powershell_top_level_param_names(entry) == [
        "Mode",
        "ActionId",
        "AttemptCount",
        "PlanSha256",
    ]
    verifier = _source(VERIFIER)
    raw_outer = _powershell_function_span(verifier, "Invoke-MrieHelperRawVerification")
    assert _powershell_outer_param_names(verifier, raw_outer) == [
        "SourceEnvelopePath",
        "Plan",
        "AttemptRoot",
        "WorkRoot",
        "EvidenceRoot",
        "MonotonicDeadlineTicks",
    ]
    assert _powershell_direct_ordered_return_keys(verifier, raw_outer) == [
        "expected_refusal",
        "payload_identities",
        "result_byte_count",
        "result_path",
        "result_sha256",
        "status",
    ]

    entry_callables = _powershell_callable_spans(entry)
    publisher_path_definition = (
        "$PublisherPath = [System.IO.Path]::Combine(\n"
        "    $ProjectRoot,\n"
        "    'scripts',\n"
        "    'phase3d_cpython_native_metadata_helper_publisher.ps1'\n"
        ")"
    )
    assert entry.count(publisher_path_definition) == 1
    publisher_path_matches = _powershell_code_matches(
        entry,
        r"\$publisherpath\s*=\s*\[system\.io\.path\]\s*::\s*combine\s*\(",
    )
    assert len(publisher_path_matches) == 1
    assert not [
        span
        for span in entry_callables
        if span[4] < publisher_path_matches[0].start() < span[5]
    ]
    publisher_lease_block = (
        "if ($Mode -ne 'RAW_STATIC_VERIFICATION') {\n"
        "        Assert-ExactPathValue -Value $Plan.publisher_path -Expected "
        "$PublisherPath -Label 'publisher_path'\n"
        "        $PublisherLease = Open-RetainedExecutorLease `\n"
        "            -Path $PublisherPath `\n"
        "            -ExpectedByteCount ([int64] $Plan.publisher_byte_count) `\n"
        "            -ExpectedSha256 ([string] $Plan.publisher_sha256) `\n"
        "            -Role 'publisher'\n"
        "    }"
    )
    assert entry.count(publisher_lease_block) == 1
    exact_dot_source_loads = (
        (
            "Verifier",
            "if ($null -ne $VerifierLease) {\n"
            "        $VerifierExecutorPath = [string] $VerifierLease.path\n"
            "        Assert-SourceToolchainDeadline -DeadlineMilliseconds "
            "$script:EntryOperationDeadlineMilliseconds -Stage "
            "'VERIFIER_DOT_SOURCE_BEFORE'\n"
            "        . $VerifierExecutorPath\n"
            "        Assert-SourceToolchainDeadline -DeadlineMilliseconds "
            "$script:EntryOperationDeadlineMilliseconds -Stage "
            "'VERIFIER_DOT_SOURCE_AFTER'\n"
            "    }",
        ),
        (
            "Publisher",
            "if ($null -ne $PublisherLease) {\n"
            "        $PublisherExecutorPath = [string] $PublisherLease.path\n"
            "        Assert-SourceToolchainDeadline -DeadlineMilliseconds "
            "$script:EntryOperationDeadlineMilliseconds -Stage "
            "'PUBLISHER_DOT_SOURCE_BEFORE'\n"
            "        . $PublisherExecutorPath\n"
            "        Assert-SourceToolchainDeadline -DeadlineMilliseconds "
            "$script:EntryOperationDeadlineMilliseconds -Stage "
            "'PUBLISHER_DOT_SOURCE_AFTER'\n"
            "    }",
        ),
    )
    for executor_name, exact_load in exact_dot_source_loads:
        assert entry.count(exact_load) == 1
        dot_matches = _powershell_code_matches(
            entry, rf"(?m)^\s*\.\s*\${executor_name.lower()}executorpath\s*$"
        )
        assert len(dot_matches) == 1
        assert not [
            span for span in entry_callables if span[4] < dot_matches[0].start() < span[5]
        ]

    assert _powershell_call_blocks(
        entry, "$PublicationResult = Invoke-MrieHelperPublication `"
    ) == [
        "$PublicationResult = Invoke-MrieHelperPublication "
        "-SourceEnvelopePath $SourceEnvelopePath -Plan $PublisherPlan "
        "-AttemptRoot $ActionRoot -WorkRoot $WorkRoot -DisposableRoot $DisposableRoot "
        "-EvidenceRoot $EvidenceRoot -MonotonicDeadlineTicks $DeadlineTicks",
        "$PublicationResult = Invoke-MrieHelperPublication "
        "-SourceEnvelopePath $SourceEnvelopePath -Plan $PublisherPlan "
        "-AttemptRoot $ActionRoot -WorkRoot $WorkRoot -DisposableRoot $null "
        "-EvidenceRoot $EvidenceRoot -MonotonicDeadlineTicks $DeadlineTicks",
    ]
    raw_verifier_contract = (
        "Assert-ExecutorCommandContract -Name 'Invoke-MrieHelperRawVerification' -Parameters @(\n"
        "            'SourceEnvelopePath', 'Plan', 'AttemptRoot', 'WorkRoot', 'EvidenceRoot',\n"
        "            'MonotonicDeadlineTicks'\n"
        "        )"
    )
    publication_contract = (
        "Assert-ExecutorCommandContract -Name 'Invoke-MrieHelperPublication' -Parameters @(\n"
        "            'SourceEnvelopePath', 'Plan', 'AttemptRoot', 'WorkRoot', 'DisposableRoot',\n"
        "            'EvidenceRoot', 'MonotonicDeadlineTicks'\n"
        "        )"
    )
    entry_code = _powershell_code_view(entry)
    executor_contracts = (
        (
            raw_verifier_contract,
            [
                "SourceEnvelopePath",
                "Plan",
                "AttemptRoot",
                "WorkRoot",
                "EvidenceRoot",
                "MonotonicDeadlineTicks",
            ],
        ),
        (
            publication_contract,
            [
                "SourceEnvelopePath",
                "Plan",
                "AttemptRoot",
                "WorkRoot",
                "DisposableRoot",
                "EvidenceRoot",
                "MonotonicDeadlineTicks",
            ],
        ),
    )
    for exact_contract, expected_parameters in executor_contracts:
        assert entry.count(exact_contract) == 1
        contract_start = entry.index(exact_contract)
        contract_opening = contract_start + exact_contract.index("@(") + 1
        assert _powershell_literal_array_values(
            entry,
            (
                contract_opening,
                _powershell_delimited_end(entry_code, contract_opening, "(", ")"),
            ),
            "'",
        ) == expected_parameters
    executor_contract_matches = _powershell_code_matches(
        entry,
        r"\bassert-executorcommandcontract\b\s+-name\s+-parameters\s+@\s*\(",
    )
    assert [match.start() for match in executor_contract_matches] == [
        entry.index(raw_verifier_contract),
        entry.index(publication_contract),
    ]
    assert _normalize_powershell_code(entry).count(
        _normalize_powershell_code("Invoke-MrieHelperPublication")
    ) == 2
    publication_call_matches = _powershell_code_matches(
        entry, r"\$publicationresult\s*=\s*invoke-mriehelperpublication\b"
    )
    assert len(publication_call_matches) == 2
    assert not [
        span
        for match in publication_call_matches
        for span in entry_callables
        if span[4] < match.start() < span[5]
    ]
    publication_result_fields = (
        "$PublicationResult = Get-StrictResultDictionary -Value $PublicationResult -Expected @(\n"
        "            'status', 'result_path', 'result_byte_count', 'result_sha256',\n"
        "            'expected_refusal', 'publication_outputs'\n"
        "        ) -Label 'publisher result'"
    )
    assert entry.count(publication_result_fields) == 2
    publication_result_matches = _powershell_code_matches(
        entry,
        r"\$publicationresult\s*=\s*get-strictresultdictionary\b"
        r"[\s\S]*?-expected\s+@\s*\(",
    )
    assert len(publication_result_matches) == 2
    for publication_result_match in publication_result_matches:
        result_opening = entry_code.rfind(
            "(", publication_result_match.start(), publication_result_match.end()
        )
        assert result_opening >= publication_result_match.start()
        assert _powershell_literal_array_values(
            entry,
            (
                result_opening,
                _powershell_delimited_end(entry_code, result_opening, "(", ")"),
            ),
            "'",
        ) == [
            "status",
            "result_path",
            "result_byte_count",
            "result_sha256",
            "expected_refusal",
            "publication_outputs",
        ]


def test_corrected_rule103_sources_match_frozen_review_identities() -> None:
    assert set(_FROZEN_SOURCE_SNAPSHOTS) == set(_GOVERNED_SOURCE_IDENTITIES)
    for path, (byte_count, sha256) in _GOVERNED_SOURCE_IDENTITIES.items():
        snapshot = _FROZEN_SOURCE_SNAPSHOTS[path]
        assert snapshot.path == path
        assert snapshot.byte_count == byte_count == len(snapshot.raw)
        assert snapshot.sha256 == sha256
        assert hashlib.sha256(snapshot.raw).hexdigest().upper() == sha256
        assert snapshot.text.encode("utf-8", errors="strict") == snapshot.raw


def test_transport_entry_pin_matches_frozen_rule125_entry_identity() -> None:
    transport = _source(TRANSPORT)
    _, entry_sha256 = _GOVERNED_SOURCE_IDENTITIES[ENTRY]
    exact_pin = (
        "const EXPECTED_ENTRYPOINT_SHA256 =\n"
        f'  "{entry_sha256}";'
    )
    assert transport.count("const EXPECTED_ENTRYPOINT_SHA256 =") == 1
    assert transport.count(exact_pin) == 1
    assert transport.count(entry_sha256) == 1
    assert transport.count(
        "entrypointBefore.sha256 !== EXPECTED_ENTRYPOINT_SHA256"
    ) == 1
    assert transport.count(
        "expectedEntrypointSha256: EXPECTED_ENTRYPOINT_SHA256"
    ) == 1


def test_inert_envelope_is_exact_canonical_one_line_lf() -> None:
    raw = _source_bytes(FIXTURE)
    assert 0 < len(raw) <= 1_048_576
    assert raw.endswith(b"\n") and not raw.endswith(b"\r\n")
    assert raw.count(b"\n") == 1
    assert not raw.startswith(b"\xef\xbb\xbf")

    envelope = json.loads(raw.decode("utf-8"))
    assert list(envelope) == ["schema", "records"]
    assert envelope["schema"] == SCHEMA
    records = envelope["records"]
    assert [list(record) for record in records] == [
        ["name", "byte_count", "sha256", "base64"],
        ["name", "byte_count", "sha256", "base64"],
        ["name", "byte_count", "sha256", "base64"],
    ]
    assert [record["name"] for record in records] == RECORD_NAMES

    aggregate = 0
    decoded_payloads: list[bytes] = []
    for record, maximum in zip(records, (131_072, 262_144, 131_072), strict=True):
        assert type(record["byte_count"]) is int
        assert 0 < record["byte_count"] <= maximum
        assert re.fullmatch(r"[0-9A-F]{64}", record["sha256"])
        decoded = base64.b64decode(record["base64"], validate=True)
        assert base64.b64encode(decoded).decode("ascii") == record["base64"]
        assert len(decoded) == record["byte_count"]
        assert hashlib.sha256(decoded).hexdigest().upper() == record["sha256"]
        aggregate += len(decoded)
        decoded_payloads.append(decoded)
    assert aggregate <= 524_288
    assert not decoded_payloads[1].startswith(b"MZ")

    canonical = json.dumps(envelope, ensure_ascii=False, separators=(",", ":"))
    assert raw == canonical.encode("utf-8") + b"\n"


def test_transport_is_direct_exact_host_launch_without_shell_resolution() -> None:
    source = _source(TRANSPORT)
    required = (
        "System32",
        "WindowsPowerShell",
        "powershell.exe",
        "-NoLogo",
        "-NoProfile",
        "-NonInteractive",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        "shell: false",
        "windowsHide: true",
        "MRIE_HELPER_SOURCE_ACTION_ID",
        "MRIE_HELPER_SOURCE_ATTEMPT_COUNT",
        "MRIE_HELPER_SOURCE_ENTRYPOINT_SHA256",
        "MRIE_HELPER_SOURCE_MODE",
        "MRIE_HELPER_SOURCE_PLAN_SHA256",
        "MRIE_HELPER_SOURCE_TRANSPORT_SHA256",
        "PATHEXT",
        "Path",
        "PSExecutionPolicyPreference",
        "PSModulePath",
        "SystemDrive",
        "SystemRoot",
        "TEMP",
        "TMP",
        "WINDIR",
    )
    for token in required:
        assert token in source
    assert re.search(r"\bspawn(?:Sync)?\s*\(", source)
    assert "exec(" not in source and "execSync(" not in source
    assert "process.env" not in source


def test_entry_scrubs_and_normalizes_only_name_bounded_pretrust_startup_environment_before_project_work() -> None:
    entry = _source(ENTRY)
    project_root_assignment = (
        "$ProjectRoot = 'C:\\Projects\\Market Rotation Intelligence Engine'"
    )
    startup = _source_slice(
        entry,
        "Set-StrictMode -Version Latest",
        project_root_assignment,
    ).rstrip()
    assert startup == (
        "Set-StrictMode -Version Latest\n"
        "$ErrorActionPreference = 'Stop'\n"
        "$ProgressPreference = 'SilentlyContinue'\n"
        "$PSModuleAutoloadingPreference = 'None'\n"
        "\n"
        "$PretrustStartupEnvironmentNamesToRemove = @(\n"
        "    'HOMEDRIVE'\n"
        "    'HOMEPATH'\n"
        "    'USERDOMAIN'\n"
        "    'USERNAME'\n"
        "    'USERPROFILE'\n"
        ")\n"
        "\n"
        "foreach ($PretrustStartupEnvironmentNameToRemove in "
        "$PretrustStartupEnvironmentNamesToRemove) {\n"
        "    [System.Environment]::SetEnvironmentVariable(\n"
        "        $PretrustStartupEnvironmentNameToRemove,\n"
        "        $null,\n"
        "        [System.EnvironmentVariableTarget]::Process\n"
        "    )\n"
        "}"
    )

    startup_names = (
        "HOMEDRIVE",
        "HOMEPATH",
        "USERDOMAIN",
        "USERNAME",
        "USERPROFILE",
    )
    assert len(startup_names) == 5 == len(
        set(name.casefold() for name in startup_names)
    )
    assert entry.count("[System.Environment]::SetEnvironmentVariable(") == 2
    assert entry.count("$PretrustStartupEnvironmentNamesToRemove") == 2
    assert entry.count("$PretrustStartupEnvironmentNameToRemove") == 2
    for name in startup_names:
        exact_name_uses = re.findall(
            rf"(?i)(?<![A-Z0-9_]){name}(?![A-Z0-9_])",
            entry,
        )
        assert len(exact_name_uses) == 1
        assert not re.search(rf"(?i)\$env\s*:\s*{name}(?![A-Z0-9_])", entry)
        assert not re.search(rf"(?i)env:\\{name}(?![A-Z0-9_])", entry)

    assert entry.index("[System.Environment]::SetEnvironmentVariable(") < entry.index(
        project_root_assignment
    )
    assert entry.index(project_root_assignment) < entry.index(
        "function Assert-ExactEnvironment"
    )
    assert entry.index("function Assert-ExactEnvironment") < entry.index(
        "$PretrustExpectedTempRoot = [System.IO.Path]::Combine("
    )
    pretrust_temp_binding = "$PretrustExpectedTempRoot = [System.IO.Path]::Combine("
    pretrust_normalization_binding = "$PretrustNormalizedEnvironment = [ordered] @{"
    pretrust_environment_assertion = (
        "Assert-ExactEnvironment -ExpectedTempRoot $PretrustExpectedTempRoot"
    )
    assert entry.index(pretrust_temp_binding) < entry.index(
        pretrust_normalization_binding
    ) < entry.index(
        pretrust_environment_assertion
    )
    pretrust_normalization = _source_slice(
        entry,
        pretrust_temp_binding,
        pretrust_environment_assertion,
    ).rstrip()
    assert pretrust_normalization == (
        "$PretrustExpectedTempRoot = [System.IO.Path]::Combine(\n"
        "    $NamespaceRoot,\n"
        "    'actions',\n"
        "    $ModeContract.slug,\n"
        "    $ActionId,\n"
        "    ('attempt-{0:D6}' -f $AttemptCount),\n"
        "    'temp'\n"
        ")\n"
        "$PretrustNormalizedEnvironment = [ordered] @{\n"
        "    'PATHEXT' = '.MRIE_DISABLED'\n"
        "    'Path' = $PretrustExpectedTempRoot\n"
        "    'PSModulePath' = $PretrustExpectedTempRoot\n"
        "}\n"
        "foreach ($PretrustNormalizedEnvironmentName in "
        "$PretrustNormalizedEnvironment.Keys) {\n"
        "    [System.Environment]::SetEnvironmentVariable(\n"
        "        [string] $PretrustNormalizedEnvironmentName,\n"
        "        [string] $PretrustNormalizedEnvironment[$PretrustNormalizedEnvironmentName],\n"
        "        [System.EnvironmentVariableTarget]::Process\n"
        "    )\n"
        "}"
    )
    normalized_names = ("PATHEXT", "Path", "PSModulePath")
    pre_normalization_source = entry[: entry.index(pretrust_normalization_binding)]
    for name in startup_names + normalized_names:
        assert not re.search(
            rf"(?i)GetEnvironmentVariable\(\s*['\"]{name}['\"]\s*\)",
            pre_normalization_source,
        )
        assert not re.search(
            rf"(?i)\$env\s*:\s*{name}(?![A-Z0-9_])",
            pre_normalization_source,
        )
        assert not re.search(
            rf"(?i)env:\\{name}(?![A-Z0-9_])",
            pre_normalization_source,
        )
    assert "GetEnvironmentVariable" not in pretrust_normalization
    assert "$env:" not in pretrust_normalization.casefold()
    assert "env:\\" not in pretrust_normalization.casefold()
    assert entry.count("$PretrustNormalizedEnvironment = [ordered] @{") == 1
    assert entry.count("$PretrustNormalizedEnvironmentName") == 3
    environment_static_calls = re.findall(
        r"(?i)\[\s*(?:System\.)?Environment\s*\]\s*::\s*"
        r"([A-Z][A-Z0-9]*)\b",
        entry,
    )
    assert [member.casefold() for member in environment_static_calls] == [
        "setenvironmentvariable",
        "getenvironmentvariable",
        "getenvironmentvariable",
        "getenvironmentvariables",
        "setenvironmentvariable",
        "getenvironmentvariable",
        "getenvironmentvariable",
        "currentdirectory",
    ]
    assert entry.count("[System.Environment]::") == 8
    assert "ExpandEnvironmentVariables" not in entry
    assert entry.index(
        pretrust_environment_assertion
    ) < entry.index(
        "$EntryTerminalPath = $null"
    )
    assert entry.index(pretrust_environment_assertion) < entry.index(
        "[System.Environment]::CurrentDirectory"
    )
    assert entry.count("[System.Environment]::CurrentDirectory") == 1
    assert entry.index("$EntryTerminalPath = $null") < entry.index(
        "    $Root = Assert-ExistingDirectPath -Path $ProjectRoot -Kind Directory -AllowRoot"
    )
    assert entry.count("Assert-ExactEnvironment -ExpectedTempRoot") == 1
    assert (
        "if (-not $TempRoot.Equals($PretrustExpectedTempRoot, "
        "[System.StringComparison]::Ordinal)) {"
    ) in entry
    assert "ENVIRONMENT_TEMP_ROOT_BINDING" in entry


def test_transport_and_entry_exact_windows_environment_contract_is_crossbound() -> None:
    transport = _source(TRANSPORT)
    entry = _source(ENTRY)

    transport_block = _source_slice(
        transport,
        "  const environment = Object.freeze({",
        "  const argumentsVector = [",
    ).rstrip()
    transport_lines = transport_block.splitlines()
    assert transport_lines[0] == "  const environment = Object.freeze({"
    assert transport_lines[-1] == "  });"
    transport_records: list[tuple[str, str]] = []
    for line in transport_lines[1:-1]:
        match = re.fullmatch(
            r"    ([A-Za-z_][A-Za-z0-9_]*): (.+),",
            line,
            re.ASCII,
        )
        assert match is not None, line
        transport_records.append((match.group(1), match.group(2)))
    assert transport_records == [
        ("MRIE_HELPER_SOURCE_ACTION_ID", "actionId"),
        ("MRIE_HELPER_SOURCE_ATTEMPT_COUNT", "String(attemptCount)"),
        ("MRIE_HELPER_SOURCE_ENTRYPOINT_SHA256", "entrypointBefore.sha256"),
        ("MRIE_HELPER_SOURCE_MODE", "mode"),
        ("MRIE_HELPER_SOURCE_PLAN_SHA256", "planSha256"),
        ("MRIE_HELPER_SOURCE_TRANSPORT_SHA256", "transportBefore.sha256"),
        ("PATHEXT", '".MRIE_DISABLED"'),
        ("Path", "roots.tempRoot"),
        ("PSExecutionPolicyPreference", '"Bypass"'),
        ("PSModulePath", "roots.tempRoot"),
        ("SystemDrive", '"C:"'),
        ("SystemRoot", '"C:\\\\Windows"'),
        ("TEMP", "roots.tempRoot"),
        ("TMP", "roots.tempRoot"),
        ("WINDIR", '"C:\\\\Windows"'),
    ]

    entry_function = _top_level_function_block(entry, "Assert-ExactEnvironment")
    entry_block = _source_slice(
        entry_function,
        "    $Expected = [ordered] @{",
        "    $Actual = [System.Environment]::GetEnvironmentVariables(",
    ).rstrip()
    entry_lines = entry_block.splitlines()
    assert entry_lines[0] == "    $Expected = [ordered] @{"
    assert entry_lines[-1] == "    }"
    entry_records: list[tuple[str, str]] = []
    for line in entry_lines[1:-1]:
        match = re.fullmatch(r"        '([^']+)' = (.+)", line, re.ASCII)
        assert match is not None, line
        entry_records.append((match.group(1), match.group(2)))
    assert entry_records == [
        ("MRIE_HELPER_SOURCE_ACTION_ID", "$ActionId"),
        ("MRIE_HELPER_SOURCE_ATTEMPT_COUNT", "[string] $AttemptCount"),
        (
            "MRIE_HELPER_SOURCE_ENTRYPOINT_SHA256",
            "[System.Environment]::GetEnvironmentVariable('MRIE_HELPER_SOURCE_ENTRYPOINT_SHA256')",
        ),
        ("MRIE_HELPER_SOURCE_MODE", "$Mode"),
        ("MRIE_HELPER_SOURCE_PLAN_SHA256", "$PlanSha256"),
        (
            "MRIE_HELPER_SOURCE_TRANSPORT_SHA256",
            "[System.Environment]::GetEnvironmentVariable('MRIE_HELPER_SOURCE_TRANSPORT_SHA256')",
        ),
        ("PATHEXT", "'.MRIE_DISABLED'"),
        ("Path", "$ExpectedTempRoot"),
        ("PSExecutionPolicyPreference", "'Bypass'"),
        ("PSModulePath", "$ExpectedTempRoot"),
        ("SystemDrive", "'C:'"),
        ("SystemRoot", "'C:\\Windows'"),
        ("TEMP", "$ExpectedTempRoot"),
        ("TMP", "$ExpectedTempRoot"),
        ("WINDIR", "'C:\\Windows'"),
    ]

    transport_names = [name.casefold() for name, _ in transport_records]
    entry_names = [name.casefold() for name, _ in entry_records]
    assert transport_names == entry_names
    assert len(transport_names) == 15 == len(set(transport_names))
    assert not {
        "homedrive",
        "homepath",
        "userdomain",
        "username",
        "userprofile",
    }.intersection(entry_names)
    assert "    env: environment," in transport
    assert transport.count('\n    PATHEXT: ".MRIE_DISABLED",\n') == 1
    assert transport.count("\n    Path: roots.tempRoot,\n") == 1
    assert transport.count("\n    PSModulePath: roots.tempRoot,\n") == 1
    assert ".CPL" not in transport and ".CPL" not in entry
    assert not re.search(r"(?i)WindowsPowerShell[^\n]*Modules", transport)
    assert not re.search(r"(?i)WindowsPowerShell[^\n]*Modules", entry)
    assert transport.count("clean_environment_proof: false,") == 1
    assert entry.count("clean_environment_proof = $false") == 1

    exact_environment_retrieval = (
        "$Actual = [System.Environment]::GetEnvironmentVariables("
        "[System.EnvironmentVariableTarget]::Process)"
    )
    assert entry.count(exact_environment_retrieval) == 1
    assert entry_function.count(exact_environment_retrieval) == 1
    exact_key_count_bound = (
        "if ($Actual.Count -gt 64) {\n"
        "        throw (New-SourceToolchainRefusal 'ENVIRONMENT_KEYSET_BOUND' "
        "'Process environment key count exceeds the bounded diagnostic limit.')\n"
        "    }"
    )
    assert entry_function.count(exact_key_count_bound) == 1

    exact_expected_name_admission = (
        "$ExpectedNames = [System.Collections.Generic.HashSet[string]]::new("
        "[System.StringComparer]::OrdinalIgnoreCase)\n"
        "    foreach ($Key in $Expected.Keys) {\n"
        "        if (-not $ExpectedNames.Add([string] $Key)) {\n"
        "            throw (New-SourceToolchainRefusal "
        "'ENVIRONMENT_EXPECTED_LOGICAL_DUPLICATE' "
        "'Expected environment names are not unique under Windows comparison "
        "semantics.')\n"
        "        }\n"
        "    }"
    )
    assert entry_function.count(exact_expected_name_admission) == 1
    exact_actual_key_admission = (
        "$ActualValues = [System.Collections.Generic.Dictionary[string,string]]"
        "::new([System.StringComparer]::OrdinalIgnoreCase)\n"
        "    $Surplus = [System.Collections.Generic.List[string]]::new()\n"
        "    foreach ($ActualKeyObject in $Actual.Keys) {\n"
        "        if ($ActualKeyObject -isnot [string]) {\n"
        "            throw (New-SourceToolchainRefusal 'ENVIRONMENT_KEY_TYPE' "
        "'Process environment contains a non-string key.')\n"
        "        }\n"
        "        $ActualKey = [string] $ActualKeyObject\n"
        "        if (\n"
        "            $ActualKey.Length -eq 0 -or\n"
        "            $ActualKey.Length -gt 128 -or\n"
        "            -not [System.Text.RegularExpressions.Regex]::IsMatch("
        "$ActualKey, '\\A[A-Za-z_][A-Za-z0-9_]*\\z')\n"
        "        ) {\n"
        "            throw (New-SourceToolchainRefusal "
        "'ENVIRONMENT_KEY_NAME_BOUND' "
        "'Process environment contains an unreportable key name.')\n"
        "        }\n"
        "        if ($ActualValues.ContainsKey($ActualKey)) {\n"
        "            throw (New-SourceToolchainRefusal "
        "'ENVIRONMENT_ACTUAL_LOGICAL_DUPLICATE' "
        "'Process environment names are not unique under Windows comparison "
        "semantics.')\n"
        "        }\n"
        "        $ActualValues.Add($ActualKey, [string] $Actual[$ActualKeyObject])\n"
        "        if (-not $ExpectedNames.Contains($ActualKey)) { "
        "$Surplus.Add($ActualKey) }\n"
        "    }"
    )
    assert entry_function.count(exact_actual_key_admission) == 1
    exact_missing_admission = (
        "$Missing = [System.Collections.Generic.List[string]]::new()\n"
        "    foreach ($Key in $Expected.Keys) {\n"
        "        if (-not $ActualValues.ContainsKey([string] $Key)) { "
        "$Missing.Add([string] $Key) }\n"
        "    }"
    )
    assert entry_function.count(exact_missing_admission) == 1

    exact_keyset_refusal = (
        "if ($Missing.Count -ne 0 -or $Surplus.Count -ne 0) {\n"
        "        $Missing.Sort([System.StringComparer]::OrdinalIgnoreCase)\n"
        "        $Surplus.Sort([System.StringComparer]::OrdinalIgnoreCase)\n"
        "        throw (New-SourceToolchainRefusal 'ENVIRONMENT_KEYSET_DRIFT' "
        '"Process environment keyset changed; missing=[$($Missing -join \',\')]; '
        'surplus=[$($Surplus -join \',\')].")\n'
        "    }"
    )
    assert entry_function.count(exact_keyset_refusal) == 1
    keyset_drift_lines = [
        line
        for line in entry_function.splitlines()
        if "'ENVIRONMENT_KEYSET_DRIFT'" in line
    ]
    assert keyset_drift_lines == [
        "        throw (New-SourceToolchainRefusal 'ENVIRONMENT_KEYSET_DRIFT' "
        '"Process environment keyset changed; missing=[$($Missing -join \',\')]; '
        'surplus=[$($Surplus -join \',\')].")'
    ]
    keyset_drift_line = keyset_drift_lines[0]
    assert "$Actual" not in keyset_drift_line
    assert "$ActualValues" not in keyset_drift_line
    assert "$Expected" not in keyset_drift_line
    assert "$($Missing -join ',')" in keyset_drift_line
    assert "$($Surplus -join ',')" in keyset_drift_line

    exact_value_comparison = (
        "foreach ($Key in $Expected.Keys) {\n"
        "        if (-not ([string] $ActualValues[[string] $Key]).Equals(\n"
        "            [string] $Expected[$Key],\n"
        "            [System.StringComparison]::Ordinal\n"
        "        )) { throw (New-SourceToolchainRefusal 'ENVIRONMENT_DRIFT' "
        '"Environment member ${Key} changed.") }\n'
        "    }"
    )
    assert entry_function.count(exact_value_comparison) == 1
    assert entry_function.index(exact_keyset_refusal) < entry_function.index(
        exact_value_comparison
    )

    _assert_tokens_in_order(
        entry_function,
        (
            "$Actual.Count -gt 64",
            "[System.StringComparer]::OrdinalIgnoreCase",
            "ENVIRONMENT_EXPECTED_LOGICAL_DUPLICATE",
            "$ActualValues = [System.Collections.Generic.Dictionary[string,string]]::new([System.StringComparer]::OrdinalIgnoreCase)",
            "ENVIRONMENT_ACTUAL_LOGICAL_DUPLICATE",
            "$Missing.Sort([System.StringComparer]::OrdinalIgnoreCase)",
            "$Surplus.Sort([System.StringComparer]::OrdinalIgnoreCase)",
            "ENVIRONMENT_KEYSET_DRIFT",
            "missing=[$($Missing -join ',')]; surplus=[$($Surplus -join ',')]",
        ),
    )
    assert entry_function.count("[System.StringComparer]::OrdinalIgnoreCase") == 4
    assert entry_function.count("[System.StringComparison]::Ordinal") == 1
    assert "[string] $ActualValues[[string] $Key]" in entry_function
    assert "ActualValues.Values" not in entry_function


def test_transport_clock_marker_wait_is_close_aware_without_post_exit_cancel() -> None:
    source = _source(TRANSPORT)
    waiter = _source_slice(
        source,
        "async function waitForClockMarker(",
        "async function publishClockAcceptance(",
    )
    assert (
        "async function waitForClockMarker(\n"
        "  markerPath,\n"
        "  binding,\n"
        "  getObservedHostTerminationOutcome,\n"
        "  deadline,\n"
        ") {"
    ) in waiter
    termination_sample = waiter.index(
        "const hostTerminationObservedBeforeProbe =\n"
        "      getObservedHostTerminationOutcome() !== null;"
    )
    marker_read = waiter.index("const identity = await readBoundedFile(")
    marker_return = waiter.index("return Object.freeze({")
    close_check = waiter.index("if (hostTerminationObservedBeforeProbe) {")
    immediate_retry = waiter.index(
        "if (getObservedHostTerminationOutcome() !== null) continue;"
    )
    poll_sleep = waiter.index(
        "await new Promise((resolve) => setTimeout(resolve, 25));"
    )
    assert (
        termination_sample
        < marker_read
        < marker_return
        < close_check
        < immediate_retry
        < poll_sleep
    )
    assert waiter.count("getObservedHostTerminationOutcome") == 3
    assert waiter.count('"HOST_EXITED_BEFORE_CLOCK_MARKER"') == 1
    assert waiter.count('"CLOCK_MARKER_DEADLINE"') == 1

    lifecycle = _source_slice(
        source,
        "  let spawnError = null;",
        "  let hostTerminationDeadlineTimer;",
    )
    _assert_tokens_in_order(
        lifecycle,
        (
            "let spawnError = null;",
            'child.once("error", (error) => {',
            "let observedExitOutcome = null;",
            "let observedCloseOutcome = null;",
            'child.once("exit", (code, signal) => {',
            "observedExitOutcome = Object.freeze({ code, signal });",
            'child.once("close", (code, signal) => {',
            "observedCloseOutcome = Object.freeze({ code, signal });",
            "resolve(observedCloseOutcome);",
            "if (observedExitOutcome !== null || observedCloseOutcome !== null) return;",
            "marker = await waitForClockMarker(",
            "() => observedCloseOutcome ?? observedExitOutcome,",
            "} catch (error) {",
            "handshakeError = error;",
            "if (observedExitOutcome === null && observedCloseOutcome === null) cancel();",
        ),
    )
    assert lifecycle.count("observedExitOutcome") == 5
    assert lifecycle.count("observedCloseOutcome") == 6
    assert lifecycle.count("waitForClockMarker(") == 1
    assert lifecycle.count("cancel();") == 1
    assert "termination_requested: cancellationRequested," in source


def test_transport_tokenized_capability_inventory_is_exact_and_noncompensable() -> None:
    source = _source(TRANSPORT)
    code = _javascript_code_view(source)
    assert len(code) == len(source)
    assert "\\u" not in code and "\\x" not in code

    import_lines = [
        'import { spawn } from "node:child_process";',
        'import { createHash } from "node:crypto";',
        'import { link, lstat, mkdir, open, realpath, unlink } from "node:fs/promises";',
        'import path from "node:path";',
        'import { performance } from "node:perf_hooks";',
        'import { fileURLToPath } from "node:url";',
    ]
    assert len(re.findall(r"\bimport\b", code, re.ASCII)) == len(import_lines)
    assert re.search(r"\bimport\s*\(", code, re.ASCII) is None
    for import_line in import_lines:
        assert _javascript_structural_view(source).count(
            _javascript_structural_view(import_line)
        ) == 1
    node_modules = [
        raw
        for _, raw, _, _ in _javascript_literal_inventory(source)
        if raw.startswith('"node:')
    ]
    assert node_modules == [
        '"node:child_process"',
        '"node:crypto"',
        '"node:fs/promises"',
        '"node:path"',
        '"node:perf_hooks"',
        '"node:url"',
    ]

    exact_direct_calls = {
        "spawn": [("spawn", "runNativeMetadataHelperSourceTransport", 84758)],
        "createHash": [("createHash", "sha256", 10955)],
        "link": [
            ("link", "recoverFailedCanonicalPublication", 34577),
            ("link", "publishCanonicalRecord", 39244),
        ],
        "lstat": [
            ("lstat", "assertExistingDirectPath", 12021),
            ("lstat", "assertExistingDirectPath", 12613),
            ("lstat", "bindExactPlanInputMetadata", 16846),
            ("lstat", "lstatOrNull", 29081),
        ],
        "mkdir": [
            ("mkdir", "ensureDirectDirectory", 13483),
            ("mkdir", "createActionDirectories", 43218),
            ("mkdir", "createActionDirectories", 44048),
            ("mkdir", "createActionDirectories", 44459),
        ],
        "open": [
            ("open", "readBoundedFile", 14157),
            ("open", "writeCreateOnceBytes", 24563),
            ("open", "restoreOwnedPendingBytes", 30429),
            ("open", "runNativeMetadataHelperSourceTransport", 81984),
            ("open", "runNativeMetadataHelperSourceTransport", 82179),
        ],
        "realpath": [
            ("realpath", "assertExistingDirectPath", 11493),
            ("realpath", "assertExistingDirectPath", 12315),
        ],
        "unlink": [
            ("unlink", "recoverFailedCanonicalPublication", 35419),
            ("unlink", "publishCanonicalRecord", 40701),
        ],
        "fileURLToPath": [("fileURLToPath", "<TOP_LEVEL>", 1555)],
    }
    for name, expected in exact_direct_calls.items():
        assert _javascript_direct_call_records(source, name) == expected
        expected_identifier_count = len(expected) + 1
        assert len(re.findall(rf"\b{re.escape(name)}\b", code, re.ASCII)) == (
            expected_identifier_count
        )

    spawn_call = (
        "spawn(POWERSHELL_HOST, argumentsVector, {\n"
        "      cwd: PROJECT_ROOT,\n"
        "      env: environment,\n"
        "      shell: false,\n"
        '      stdio: ["ignore", "pipe", "pipe"],\n'
        "      windowsHide: true,\n"
        "    })"
    )
    assert _javascript_structural_view(source).count(
        _javascript_structural_view(spawn_call)
    ) == 1
    inert_outputs = """
const inertPublicationOutputs = Object.freeze([
  Object.freeze({
    byte_count: inertPayloadIdentities[0].byte_count,
    name: "phase3d_cpython_native_metadata_helper.cs",
    path: boundPlanPaths.disposableSourceOutput,
    sha256: inertPayloadIdentities[0].sha256,
  }),
  Object.freeze({
    byte_count: inertPayloadIdentities[2].byte_count,
    name: "phase3d_cpython_native_metadata_helper_build_provenance.json",
    path: boundPlanPaths.disposableProvenanceOutput,
    sha256: inertPayloadIdentities[2].sha256,
  }),
  Object.freeze({
    byte_count: inertPayloadIdentities[1].byte_count,
    name: "phase3d_cpython_native_metadata_helper.dll",
    path: boundPlanPaths.disposableBinaryOutput,
    sha256: inertPayloadIdentities[1].sha256,
  }),
])
""".strip()
    canonical_outputs = """
const canonicalPublicationOutputs = Object.freeze([
  Object.freeze({
    byte_count: actionPlan.output_source_byte_count,
    name: "phase3d_cpython_native_metadata_helper.cs",
    path: boundPlanPaths.outputSource,
    sha256: actionPlan.output_source_sha256,
  }),
  Object.freeze({
    byte_count: actionPlan.output_provenance_byte_count,
    name: "phase3d_cpython_native_metadata_helper_build_provenance.json",
    path: boundPlanPaths.outputProvenance,
    sha256: actionPlan.output_provenance_sha256,
  }),
  Object.freeze({
    byte_count: actionPlan.output_binary_byte_count,
    name: "phase3d_cpython_native_metadata_helper.dll",
    path: boundPlanPaths.outputBinary,
    sha256: actionPlan.output_binary_sha256,
  }),
])
""".strip()
    assert _javascript_structural_view(source).count(
        _javascript_structural_view(inert_outputs)
    ) == 1
    assert _javascript_structural_view(source).count(
        _javascript_structural_view(canonical_outputs)
    ) == 1
    assert [
        match.start()
        for match in re.finditer(r"\binertPublicationOutputs\b", code, re.ASCII)
    ] == [99923, 101301]
    assert [
        match.start()
        for match in re.finditer(
            r"\bcanonicalPublicationOutputs\b", code, re.ASCII
        )
    ] == [102975, 104358]
    for name, declaration_offset in (
        ("inertPublicationOutputs", 99923),
        ("canonicalPublicationOutputs", 102975),
    ):
        assert [
            match.start()
            for match in re.finditer(
                rf"\b{re.escape(name)}\s*=", code, re.ASCII
            )
        ] == [declaration_offset]
        assert re.search(
            rf"\b{re.escape(name)}\s*(?:\+=|-=|\*=|/=|\+\+|--|"
            r"\.\s*(?:push|splice|sort)\s*\()",
            code,
            re.ASCII,
        ) is None

    invocation_guard = """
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
""".strip()
    assert _javascript_structural_view(source).count(
        _javascript_structural_view(invocation_guard)
    ) == 1
    assert [
        record
        for record in _javascript_bracket_access_records(source)
        if record[0] == "globalThis"
    ] == [("globalThis", "DYNAMIC", "TRANSPORT_INVOCATION_KEY", 5169)]
    assert [
        record
        for record in _javascript_member_call_records(source)
        if record[0] == "Object" and record[2] == "defineProperty"
    ] == [
        ("Object", ".", "defineProperty", "<TOP_LEVEL>", 5447),
        ("Object", ".", "defineProperty", "writeCreateOnceBytes", 27982),
        ("Object", ".", "defineProperty", "writeCreateOnceBytes", 28409),
    ]
    assert _javascript_direct_call_records(source, "eval") == []

    governed_members = {
        "close",
        "destroy",
        "kill",
        "read",
        "stat",
        "sync",
        "truncate",
        "write",
    }
    observed_members = [
        (receiver, operator, member, owner, offset)
        for receiver, operator, member, owner, offset in _javascript_member_call_records(
            source
        )
        if member in governed_members
    ]
    assert observed_members == [
        ("handle", ".", "close", "closeFileHandleWithDeadline", 6525),
        ("stream", ".", "destroy", "destroyStreamWithDeadline", 7640),
        ("handle", ".", "stat", "readBoundedFile", 14324),
        ("handle", ".", "read", "readBoundedFile", 14817),
        ("handle", ".", "read", "readBoundedFile", 15217),
        ("handle", ".", "stat", "readBoundedFile", 15339),
        ("handle", ".", "stat", "writeCreateOnceBytes", 24694),
        ("handle", ".", "write", "writeCreateOnceBytes", 25338),
        ("handle", ".", "sync", "writeCreateOnceBytes", 25909),
        ("handle", ".", "stat", "writeCreateOnceBytes", 26005),
        ("handle", ".", "read", "writeCreateOnceBytes", 26583),
        ("handle", ".", "stat", "restoreOwnedPendingBytes", 30555),
        ("handle", ".", "truncate", "restoreOwnedPendingBytes", 30932),
        ("handle", ".", "write", "restoreOwnedPendingBytes", 31246),
        ("handle", ".", "sync", "restoreOwnedPendingBytes", 31806),
        ("handle", ".", "read", "restoreOwnedPendingBytes", 32112),
        ("handle", ".", "read", "restoreOwnedPendingBytes", 32744),
        ("handle", ".", "stat", "restoreOwnedPendingBytes", 32878),
        ("destination", ".", "stat", "consumeCapture", 45045),
        ("destination", ".", "write", "consumeCapture", 45919),
        ("destination", ".", "sync", "consumeCapture", 46683),
        ("destination", ".", "stat", "consumeCapture", 46779),
        ("destination", ".", "read", "consumeCapture", 47400),
        ("destination", ".", "read", "consumeCapture", 48116),
        ("destination", ".", "stat", "consumeCapture", 48257),
        ("child", ".", "kill", "runNativeMetadataHelperSourceTransport", 86173),
    ]

    forbidden_code = (
        r"\b(?:eval|Function|Reflect|require|Worker|WebAssembly)\b|"
        r"\b(?:exec|execFile|execSync|fork|spawnSync)\s*\(|"
        r"\b(?:fetch|XMLHttpRequest|WebSocket)\s*\(|"
        r"\b(?:process\s*(?:\?\.|\.)\s*"
        r"(?:exit|kill|abort|reallyExit))\b|"
        r"\b(?:__proto__|prototype)\s*(?:=|\[)"
    )
    assert re.search(forbidden_code, code, re.ASCII) is None
    for receiver, access_kind, raw_member, _ in _javascript_bracket_access_records(
        source
    ):
        if receiver in {
            "process",
            "Reflect",
            "Object",
            "child_process",
            "fs",
        }:
            assert access_kind not in {"DYNAMIC", "OPTIONAL_DYNAMIC"}
            assert "\\" not in raw_member
            assert raw_member.strip("'\"") not in {
                "abort",
                "apply",
                "call",
                "constructor",
                "defineProperty",
                "exec",
                "exit",
                "kill",
                "prototype",
                "reallyExit",
                "spawn",
                "writeFile",
            }


def test_transport_plan_parse_and_deadlines_are_immediately_bound() -> None:
    source = _source(TRANSPORT)
    parse_lines = source.splitlines()
    parse_index = parse_lines.index(
        '  const actionPlan = parseCanonicalRecord(planBefore, "action plan");'
    )
    assert parse_lines[parse_index - 1] == (
        '  assertDeadline(prespawnDeadline, "action plan parse immediately before");'
    )
    assert parse_lines[parse_index + 1] == (
        '  assertDeadline(prespawnDeadline, "action plan parse immediately after");'
    )

    for constant in (
        "const ENTRY_CLOCK_MARKER_SECONDS = 30;",
        "const ENTRY_CLOCK_ACCEPTANCE_SECONDS = 30;",
        "const FINALIZATION_RESERVE_SECONDS = 300;",
        "const TERMINATION_OBSERVATION_SECONDS = 30;",
    ):
        assert source.count(constant) == 1

    clock_block = _source_slice(
        source,
        "marker = await waitForClockMarker(",
        "} catch (error) {",
    )
    clock_tokens = (
        "() => observedCloseOutcome ?? observedExitOutcome,",
        "spawnStart + ENTRY_CLOCK_MARKER_SECONDS * 1_000",
        "actionInputBindings = await bindExactActionInputsBeforeAcceptance(",
        "acceptance = await publishClockAcceptance(",
        "spawnStart + ENTRY_CLOCK_ACCEPTANCE_SECONDS * 1_000",
        "(ENTRY_CLOCK_ACCEPTANCE_SECONDS + TERMINATION_OBSERVATION_SECONDS)"
        " * 1_000",
    )
    clock_positions = [clock_block.index(token) for token in clock_tokens]
    assert clock_positions == sorted(clock_positions)
    assert (
        "marker = await waitForClockMarker(\n"
        "      paths.clockStarted,\n"
        "      binding,\n"
        "      () => observedCloseOutcome ?? observedExitOutcome,\n"
        "      spawnStart + ENTRY_CLOCK_MARKER_SECONDS * 1_000,\n"
        "    );"
    ) in clock_block
    assert (
        "actionInputBindings = await bindExactActionInputsBeforeAcceptance(\n"
        "      actionPlan,\n"
        "      boundPlanPaths,\n"
        "      mode,\n"
        "      spawnStart + ENTRY_CLOCK_ACCEPTANCE_SECONDS * 1_000,\n"
        "    );"
    ) in clock_block
    assert (
        "acceptance = await publishClockAcceptance(\n"
        "      paths,\n"
        "      binding,\n"
        "      marker,\n"
        "      spawnStart,\n"
        "      spawnStart + ENTRY_CLOCK_ACCEPTANCE_SECONDS * 1_000,\n"
        "      spawnStart +\n"
        "        (ENTRY_CLOCK_ACCEPTANCE_SECONDS + TERMINATION_OBSERVATION_SECONDS)"
        " * 1_000,\n"
        "    );"
    ) in clock_block

    clock_acceptance = _source_slice(
        source,
        "async function publishClockAcceptance(",
        "/**\n * Run one separately authorized class 0C action.",
    )
    assert (
        "return publishCanonicalRecord(\n"
        "    paths.clockAcceptancePending,\n"
        "    paths.clockAcceptance,\n"
        "    record,\n"
        '    "entry clock acceptance",\n'
        "    publicationDeadline,\n"
        "    recoveryDeadline,\n"
        "  );"
    ) in clock_acceptance

    deadline_block = _source_slice(source, "const outerDeadline =", "let child;")
    assert (
        "const hostTerminationDeadline =\n"
        "    outerDeadline - FINALIZATION_RESERVE_SECONDS * 1_000;"
    ) in deadline_block
    assert (
        "const terminalPublicationDeadline =\n"
        "    outerDeadline - TERMINATION_OBSERVATION_SECONDS * 1_000;"
    ) in deadline_block
    assert "const terminalRecoveryDeadline = outerDeadline;" in deadline_block
    assert "Math.max(0, hostTerminationDeadline - performance.now())" in source
    assert "exact 300-second finalization reserve" in source

    terminal_block = _source_slice(
        source,
        "const published = await publishCanonicalRecord(",
        "if (!complete) {",
    )
    terminal_tokens = (
        "paths.transportTerminalPending",
        "paths.transportTerminal",
        "terminalPublicationDeadline",
        "terminalRecoveryDeadline",
    )
    terminal_positions = [terminal_block.index(token) for token in terminal_tokens]
    assert terminal_positions == sorted(terminal_positions)
    assert (
        "const published = await publishCanonicalRecord(\n"
        "    paths.transportTerminalPending,\n"
        "    paths.transportTerminal,\n"
        "    terminal,\n"
        '    "transport terminal",\n'
        "    terminalPublicationDeadline,\n"
        "    terminalRecoveryDeadline,\n"
        "  );"
    ) in terminal_block


def test_entry_safe_error_text_is_always_nonempty_and_at_most_1024_chars() -> None:
    entry = _source(ENTRY)
    implementation = _source_slice(
        entry,
        "function Get-SafeErrorText {",
        "function Test-ExactSha256 {",
    ).strip()
    assert implementation == """
function Get-SafeErrorText {
param([AllowNull()][object]$Value)
$Text=[string]$Value
if(!$Text){return '[N/A]'}
if($Text.Length -le 1024){return $Text}
return $Text.Substring(0,1013)+'[TRUNCATED]'
}
""".strip()

    maximum_length = 1024
    truncation_marker = "[TRUNCATED]"
    fallback = "[N/A]"
    prefix_length = maximum_length - len(truncation_marker)
    assert prefix_length == 1013
    assert 1 <= len(fallback) <= maximum_length

    def safe_error_text(value: str | None) -> str:
        text = "" if value is None else value
        if not text:
            return fallback
        if len(text) <= maximum_length:
            return text
        return text[:prefix_length] + truncation_marker

    assert safe_error_text(None) == fallback
    assert safe_error_text("") == fallback
    assert safe_error_text("A") == "A"
    assert safe_error_text("A" * maximum_length) == "A" * maximum_length
    truncated = safe_error_text("A" * (maximum_length + 1))
    assert truncated == "A" * prefix_length + truncation_marker
    assert len(truncated) == maximum_length
    for value in (None, "", "A", "A" * maximum_length, "A" * 1025):
        assert 1 <= len(safe_error_text(value)) <= maximum_length


def test_rule125_raw_contract_sha256_sentinel_is_tuple_exact_end_to_end() -> None:
    entry = _source(ENTRY)
    transport = _source(TRANSPORT)
    verifier = _source(VERIFIER)
    sentinel = "NOT_APPLICABLE_INERT_EXPECTED_NON_PE"

    entry_raw_consumer = _source_slice(
        entry,
        "if ($ArtifactKind -ceq 'RAW') {",
        "    else {",
    )
    assert entry_raw_consumer.count(
        "-not (Test-RawContractSha256 -Record $DurableRecord "
        "-Kind $ArtifactKind -Mode $Mode -Status $ExpectedStatus "
        "-Refusal $ExpectedRefusal ) -or"
    ) == 1
    assert (
        "Test-ExactSha256 -Value ([string] $DurableRecord.contract_sha256)"
        not in entry_raw_consumer
    )
    entry_contract_helper = _source_slice(
        entry,
        "function Test-RawContractSha256 {",
        "$PretrustExpectedTempRoot =",
    )
    _assert_tokens_in_order(
        entry_contract_helper,
        (
            "$Kind -ceq 'RAW' -and",
            "$Mode -ceq 'INERT_TOOLCHAIN_REHEARSAL' -and",
            "$Status -ceq 'EXPECTED_NON_PE_REFUSAL' -and",
            "$Refusal -eq $true -and",
            "$Record.mode -ceq 'INERT_TOOLCHAIN_REHEARSAL' -and",
            "$Record.status -ceq 'EXPECTED_NON_PE_REFUSAL' -and",
            "$Record.expected_refusal -is [bool] -and",
            "$Record.expected_refusal -eq $true -and",
            "$Record.contract_sha256 -is [string] -and",
            "([string] $Record.contract_sha256) -ceq "
            "'NOT_APPLICABLE_INERT_EXPECTED_NON_PE'",
            "if ($InertExpectedNonPeSentinelExact) { return $true }",
            "$Kind -ceq 'RAW' -and",
            "$Mode -ceq 'RAW_STATIC_VERIFICATION' -and",
            "$Status -ceq 'SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE' -and",
            "$Refusal -eq $false -and",
            "$Record.mode -ceq 'RAW_STATIC_VERIFICATION' -and",
            "$Record.status -ceq 'SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE' -and",
            "$Record.expected_refusal -is [bool] -and",
            "$Record.expected_refusal -eq $false",
            "$RawStaticCandidateExact -and",
        ),
    )
    assert entry_contract_helper.count(sentinel) == 1
    assert entry.count(sentinel) == 1
    assert entry_contract_helper.count(
        "$Record.contract_sha256 -is [string] -and"
    ) == 2
    entry_strict_fallback = entry_contract_helper[
        entry_contract_helper.index("    return (") :
    ]
    _assert_tokens_in_order(
        entry_strict_fallback,
        (
            "$Record.contract_sha256 -is [string] -and",
            "$Record.contract_sha256.Length -eq 64 -and",
            "(Test-ExactSha256 -Value ([string] $Record.contract_sha256))",
        ),
    )

    transport_raw_consumer = _source_slice(
        transport,
        'if (artifactKind === "RAW") {',
        '} else if (artifactKind === "PUBLICATION") {',
    )
    assert transport_raw_consumer.count(
        "verifyRawSha(durableRecord,binding,expectedStatus,"
        "expectedRefusal,label);"
    ) == 1
    assert "requireSha256(durableRecord.contract_sha256" not in (
        transport_raw_consumer
    )
    transport_contract_helper = transport[
        transport.index("function verifyRawSha(") :
    ].strip()
    _assert_tokens_in_order(
        transport_contract_helper,
        (
            'binding.mode === "INERT_TOOLCHAIN_REHEARSAL" &&',
            'expectedStatus === "EXPECTED_NON_PE_REFUSAL" &&',
            "expectedRefusal === true &&",
            'durableRecord.mode === "INERT_TOOLCHAIN_REHEARSAL" &&',
            'durableRecord.status === "EXPECTED_NON_PE_REFUSAL" &&',
            "durableRecord.expected_refusal === true &&",
            "durableRecord.contract_sha256 ===",
            '"NOT_APPLICABLE_INERT_EXPECTED_NON_PE";',
            "if (!inertExpectedNonPeSentinelExact) {",
            'binding.mode === "RAW_STATIC_VERIFICATION" &&',
            'expectedStatus === "SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE" &&',
            "expectedRefusal === false &&",
            'durableRecord.mode === "RAW_STATIC_VERIFICATION" &&',
            'durableRecord.status === "SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE" &&',
            "durableRecord.expected_refusal === false;",
            "if (!rawStaticCandidateExact) {",
            '"EXECUTOR_DURABLE_RAW_BINDING",',
            "`${label} contract SHA-256 tuple changed`,",
            "requireSha256(durableRecord.contract_sha256, "
            "`${label}.contract_sha256`);",
        ),
    )
    assert transport_contract_helper.count(sentinel) == 1
    assert transport.count(sentinel) == 1
    transport_sha_helper = _source_slice(
        transport,
        "function requireSha256(value, label) {",
        "function normalizePath(value) {",
    )
    _assert_tokens_in_order(
        transport_sha_helper,
        (
            'typeof value !== "string" ||',
            "!/^[0-9A-F]{64}$/.test(value) ||",
            "value.length !== 64",
        ),
    )

    producer_mode = _source_slice(
        verifier,
        '$mode = [string]$Plan["mode"]',
        "$attempt = Assert-MrieRawInRootNonReparsePath",
    )
    assert producer_mode.count(
        '$expectedOutcome = if ($mode -ceq "INERT_TOOLCHAIN_REHEARSAL") '
        '{ "EXPECTED_NON_PE_REFUSAL" } else '
        '{ "SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE" }'
    ) == 1
    producer = _source_slice(
        verifier,
        '$expectedRefusal = ($mode -ceq "INERT_TOOLCHAIN_REHEARSAL")',
        "$resultBytes = ConvertTo-MrieRawCanonicalJsonBytes",
    )
    _assert_tokens_in_order(
        producer,
        (
            '$expectedRefusal = ($mode -ceq "INERT_TOOLCHAIN_REHEARSAL")',
            '$contractHash = "NOT_APPLICABLE_INERT_EXPECTED_NON_PE"',
            "if ($expectedRefusal) {",
            "else {",
            "$contractHash = Get-MrieRawSha256 -Bytes $contractBytes",
            "contract_sha256 = $contractHash",
            "expected_refusal = $expectedRefusal",
            "mode = $mode",
            "status = $expectedOutcome",
        ),
    )
    inert_producer = _source_slice(
        producer,
        "if ($expectedRefusal) {",
        "        else {",
    )
    strict_producer = _source_slice(
        producer,
        "        else {",
        "$result = [ordered]@{",
    )
    assert "Get-MrieRawSha256 -Bytes $contractBytes" not in inert_producer
    assert strict_producer.count(
        "$contractHash = Get-MrieRawSha256 -Bytes $contractBytes"
    ) == 1
    assert verifier.count(sentinel) == 1

    accepted_evidence_reader = _source_slice(
        entry,
        "function Read-AcceptedCanonicalEvidence {",
        "function Assert-ExactPublishedIdentity {",
    )
    assert sentinel not in accepted_evidence_reader
    _assert_tokens_in_order(
        accepted_evidence_reader,
        (
            "$Sha256 -isnot [string] -or",
            "-not (Test-ExactSha256 -Value ([string] $Sha256))",
            "$DirectPath = Assert-ExistingDirectPath",
        ),
    )
    accepted_verification_validator = _source_slice(
        entry,
        "function Assert-AcceptedVerificationRecord {",
        "function Assert-AcceptedEntryTerminalRecord {",
    )
    assert sentinel not in accepted_verification_validator
    _assert_tokens_in_order(
        accepted_verification_validator,
        (
            "$Record.status -cne 'SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE' -or",
            "$Record.mode -cne 'RAW_STATIC_VERIFICATION' -or",
            "$Record.expected_refusal -ne $false -or",
            "$Record.contract_sha256 -isnot [string] -or",
            "-not (Test-ExactSha256 -Value ([string] $Record.contract_sha256))",
        ),
    )
    plan_input_binder = _source_slice(
        transport,
        "async function bindExactPlanInputMetadata(",
        "async function bindExactActionInputsBeforeAcceptance(",
    )
    assert sentinel not in plan_input_binder
    _assert_tokens_in_order(
        plan_input_binder,
        (
            "requireSha256(declaredSha256, `${label} declared SHA-256`);",
            "const direct = await assertExistingDirectPath(",
        ),
    )
    accepted_helper_binding = _source_slice(
        transport,
        "const acceptedHelperInputEvidence =",
        "const sourceEnvelope = await bindExactPlanInputMetadata(",
    )
    _assert_tokens_in_order(
        accepted_helper_binding,
        (
            "await bindExactPlanInputMetadata(",
            "boundPlanPaths.acceptedHelperInputEvidence,",
            "actionPlan.accepted_helper_input_evidence_byte_count,",
            "actionPlan.accepted_helper_input_evidence_sha256,",
            '"accepted helper-input evidence",',
        ),
    )

    def accepts_contract_sha256(
        *,
        kind: str,
        mode: str,
        status: str,
        refusal: bool,
        record_mode: str,
        record_status: str,
        record_refusal: bool,
        value: str,
    ) -> bool:
        inert_sentinel_exact = (
            kind == "RAW"
            and mode == "INERT_TOOLCHAIN_REHEARSAL"
            and status == "EXPECTED_NON_PE_REFUSAL"
            and refusal is True
            and record_mode == "INERT_TOOLCHAIN_REHEARSAL"
            and record_status == "EXPECTED_NON_PE_REFUSAL"
            and record_refusal is True
            and value == sentinel
        )
        raw_static_candidate_exact = (
            kind == "RAW"
            and mode == "RAW_STATIC_VERIFICATION"
            and status == "SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE"
            and refusal is False
            and record_mode == "RAW_STATIC_VERIFICATION"
            and record_status == "SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE"
            and record_refusal is False
        )
        strict_sha256 = (
            len(value) == 64
            and re.fullmatch(r"[0-9A-F]{64}", value) is not None
        )
        return inert_sentinel_exact or (raw_static_candidate_exact and strict_sha256)

    inert_tuple = {
        "kind": "RAW",
        "mode": "INERT_TOOLCHAIN_REHEARSAL",
        "status": "EXPECTED_NON_PE_REFUSAL",
        "refusal": True,
        "record_mode": "INERT_TOOLCHAIN_REHEARSAL",
        "record_status": "EXPECTED_NON_PE_REFUSAL",
        "record_refusal": True,
    }
    raw_tuple = {
        "kind": "RAW",
        "mode": "RAW_STATIC_VERIFICATION",
        "status": "SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE",
        "refusal": False,
        "record_mode": "RAW_STATIC_VERIFICATION",
        "record_status": "SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE",
        "record_refusal": False,
    }
    wrong_inert_members = dict(raw_tuple)
    wrong_inert_members["kind"] = "PUBLICATION"
    wrong_raw_members = dict(inert_tuple)
    wrong_raw_members["kind"] = "PUBLICATION"
    strict_hash = "A" * 64
    consumer_contracts = (
        (
            "entry",
            entry_contract_helper,
            entry_contract_helper,
            "$InertExpectedNonPeSentinelExact",
            "$RawStaticCandidateExact",
            "$Record.contract_sha256.Length -eq 64 -and",
            "(Test-ExactSha256 -Value ([string] $Record.contract_sha256))",
        ),
        (
            "transport",
            transport_contract_helper,
            transport_sha_helper,
            "inertExpectedNonPeSentinelExact",
            "rawStaticCandidateExact",
            "value.length !== 64",
            "!/^[0-9A-F]{64}$/.test(value)",
        ),
    )
    for (
        consumer,
        tuple_surface,
        sha_surface,
        inert_tuple_token,
        raw_tuple_token,
        exact_length_token,
        strict_sha_token,
    ) in consumer_contracts:
        assert tuple_surface.count(sentinel) == 1, consumer
        assert tuple_surface.count(inert_tuple_token) == 2, consumer
        assert tuple_surface.count(raw_tuple_token) == 2, consumer
        assert sha_surface.count(exact_length_token) == 1, consumer
        assert sha_surface.count(strict_sha_token) == 1, consumer
        assert accepts_contract_sha256(**inert_tuple, value=sentinel)
        assert not accepts_contract_sha256(**inert_tuple, value=strict_hash)
        assert not accepts_contract_sha256(**raw_tuple, value=sentinel)
        assert accepts_contract_sha256(**raw_tuple, value=strict_hash)
        assert not accepts_contract_sha256(**raw_tuple, value="A" * 63)
        assert not accepts_contract_sha256(**raw_tuple, value="a" * 64)
        for invalid_raw_sha256 in (
            strict_hash + "\n",
            strict_hash + "\r",
            strict_hash + "\r\n",
            strict_hash + "\t",
            strict_hash + " ",
            " " + strict_hash,
        ):
            assert not accepts_contract_sha256(
                **raw_tuple,
                value=invalid_raw_sha256,
            )
        for invalid_sentinel in (
            sentinel + "\n",
            sentinel + "\r",
            sentinel + "\r\n",
            sentinel + "\t",
            sentinel + " ",
            " " + sentinel,
            sentinel.lower(),
            sentinel.replace("INERT", "inert", 1),
        ):
            assert not accepts_contract_sha256(
                **inert_tuple,
                value=invalid_sentinel,
            )
        for member, wrong_value in wrong_inert_members.items():
            mutated = dict(inert_tuple)
            mutated[member] = wrong_value
            assert not accepts_contract_sha256(**mutated, value=sentinel)
            assert not accepts_contract_sha256(**mutated, value=strict_hash)
        for member, wrong_value in wrong_raw_members.items():
            mutated = dict(raw_tuple)
            mutated[member] = wrong_value
            assert not accepts_contract_sha256(**mutated, value=sentinel)
            assert not accepts_contract_sha256(**mutated, value=strict_hash)

        raw_expected_inert_record = dict(raw_tuple)
        raw_expected_inert_record.update(
            record_mode="INERT_TOOLCHAIN_REHEARSAL",
            record_status="EXPECTED_NON_PE_REFUSAL",
            record_refusal=True,
        )
        inert_expected_raw_record = dict(inert_tuple)
        inert_expected_raw_record.update(
            record_mode="RAW_STATIC_VERIFICATION",
            record_status="SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE",
            record_refusal=False,
        )
        for cross_mode_tuple in (
            raw_expected_inert_record,
            inert_expected_raw_record,
        ):
            assert not accepts_contract_sha256(**cross_mode_tuple, value=sentinel)
            assert not accepts_contract_sha256(**cross_mode_tuple, value=strict_hash)


def test_transport_status_discriminates_exact_entry_terminal_schemas() -> None:
    transport = _source(TRANSPORT)
    entry = _source(ENTRY)
    validation = _source_slice(
        transport,
        "let entryTerminal = null;",
        "let entryExecutorEvidenceExact = false;",
    )
    success_branch = _source_slice(
        validation,
        "if (entryTerminal.status === config.expectedEntryStatus) {",
        '} else if (entryTerminal.status === "FAIL_CLOSED") {',
    )
    failure_branch = _source_slice(
        validation,
        '} else if (entryTerminal.status === "FAIL_CLOSED") {',
        "} else {",
    )

    def exact_schema_keys(branch: str) -> list[str]:
        array_start = branch.index("[", branch.index("requireExactKeys("))
        array_end = branch.index("],", array_start)
        return re.findall(
            r'^\s+"([a-z0-9_]+)",$',
            branch[array_start + 1 : array_end],
            re.MULTILINE | re.ASCII,
        )

    success_keys = exact_schema_keys(success_branch)
    failure_keys = exact_schema_keys(failure_branch)
    assert success_keys == [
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
    ]
    assert failure_keys == [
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
    ]
    success_record = _source_slice(
        entry,
        "$Terminal = [ordered] @{",
        "[void] (Write-StagedAtomicCreateOnceRecord",
    )
    assert re.findall(
        r"^[ ]{8}([a-z0-9_]+)[ ]*=",
        success_record,
        re.MULTILINE | re.ASCII,
    ) == success_keys
    failure_record = _source_slice(
        entry,
        "$FailureTerminal = [ordered] @{",
        "[void] (Write-StagedAtomicCreateOnceRecord",
    )
    assert re.findall(
        r"^[ ]{16}([a-z0-9_]+)[ ]*=",
        failure_record,
        re.MULTILINE | re.ASCII,
    ) == failure_keys
    assert '"successful entry terminal"' in success_branch
    assert '"fail-closed entry terminal"' in failure_branch
    assert "entryTerminalIdentity = null;" not in failure_branch
    _assert_tokens_in_order(
        validation,
        (
            '"successful entry terminal"',
            '"fail-closed entry terminal"',
            '"ENTRY_TERMINAL_STATUS_MISMATCH"',
            '"ENTRY_TERMINAL_BINDING_MISMATCH"',
            "const failureMarkerExact =",
            "const failureAcceptanceExact =",
            "canonicalJson(entryTerminal.disclosures)",
            "canonicalJson(RESULT_DISCLOSURES)",
            "!failureMarkerExact",
            "!failureAcceptanceExact",
            '"ENTRY_FAILURE_TERMINAL_BINDING_MISMATCH"',
            "entryTerminalError = boundedText(",
        ),
    )
    for token in (
        "entryTerminal.entry_clock_marker.bytes === marker.bytes",
        "entryTerminal.entry_clock_marker.path === marker.path",
        "entryTerminal.entry_clock_marker.sha256 === marker.sha256",
        "entryTerminal.entry_clock_acceptance.bytes === acceptance.size",
        "entryTerminal.entry_clock_acceptance.path === acceptance.path",
        "entryTerminal.entry_clock_acceptance.sha256 === acceptance.sha256",
        'entryTerminal.status === "FAIL_CLOSED"',
        "entryTerminal.status === config.expectedEntryStatus",
    ):
        assert token in validation
    for token in (
        'typeof entryTerminal.error_detail !== "string"',
        "entryTerminal.error_detail.length === 0",
        "entryTerminal.error_detail.length > 1_024",
        'typeof entryTerminal.error_type !== "string"',
        "entryTerminal.error_type.length === 0",
        "entryTerminal.error_type.length > 1_024",
    ):
        assert validation.count(token) == 1

    success_evidence = _source_slice(
        transport,
        "let entryExecutorEvidenceExact = false;",
        "const entryClockEvidenceExact =",
    )
    assert (
        "if (\n"
        "    entryTerminal !== null &&\n"
        "    entryTerminal.status === config.expectedEntryStatus\n"
        "  ) {"
    ) in success_evidence
    assert 'entryTerminal.status === "FAIL_CLOSED"' not in success_evidence
    assert success_evidence.count("entryExecutorEvidenceExact = true;") == 1

    clock_evidence = _source_slice(
        transport,
        "const entryClockEvidenceExact =",
        "const outerDeadlineExpiredAtTerminal =",
    )
    _assert_tokens_in_order(
        clock_evidence,
        (
            "entryTerminal !== null &&",
            "entryExecutorEvidenceExact &&",
            "entryTerminal.executor_result.status === config.expectedEntryStatus &&",
        ),
    )
    assert clock_evidence.count("entryExecutorEvidenceExact") == 1
    assert 'entryTerminal.status === "FAIL_CLOSED"' not in clock_evidence

    complete_evidence = _source_slice(
        transport,
        "const complete =",
        "assertDeadline(",
    )
    _assert_tokens_in_order(
        complete_evidence,
        (
            "entryTerminal !== null &&",
            "entryClockEvidenceExact &&",
            "entryTerminal.status === config.expectedEntryStatus;",
        ),
    )
    assert complete_evidence.count("entryClockEvidenceExact") == 1
    assert "entryExecutorEvidenceExact" not in complete_evidence
    assert 'entryTerminal.status === "FAIL_CLOSED"' not in complete_evidence

    terminal_outcome = _source_slice(
        transport,
        "const terminal = {",
        "const published = await publishCanonicalRecord(",
    )
    assert terminal_outcome.count(
        'status: complete ? config.expectedEntryStatus : "FAIL_CLOSED",'
    ) == 1
    post_publication = _source_slice(
        transport,
        "const published = await publishCanonicalRecord(",
        "return Object.freeze({",
    )
    assert "if (!complete) {" in post_publication
    assert '"SOURCE_TOOLCHAIN_TRANSPORT_FAIL_CLOSED"' in post_publication


def test_transport_binds_every_plan_input_after_marker_before_acceptance() -> None:
    source = _source(TRANSPORT)
    metadata = _source_slice(
        source,
        "async function bindExactPlanInputMetadata(",
        "async function bindExactActionInputsBeforeAcceptance(",
    )
    _assert_tokens_in_order(
        metadata,
        (
            "!Number.isSafeInteger(declaredByteCount)",
            "declaredByteCount <= 0",
            "declaredByteCount > maximumBytes",
            "PLAN_INPUT_BYTE_COUNT_REFUSED",
            "requireSha256(declaredSha256, `${label} declared SHA-256`);",
            "const direct = await assertExistingDirectPath(",
            '    "file",',
            "    false,",
            "    deadline,",
            "    label,",
            "    1,",
            "`${label} metadata reproof before`",
            "const metadata = await lstat(direct);",
            "`${label} metadata reproof after`",
            "!metadata.isFile()",
            "metadata.nlink !== 1",
            "metadata.size !== declaredByteCount",
            "PLAN_INPUT_IDENTITY_DRIFT",
            "return Object.freeze({",
            "declaredSha256,",
            "dev: metadata.dev,",
            "ino: metadata.ino,",
            "nlink: metadata.nlink,",
            "path: direct,",
            "size: metadata.size,",
        ),
    )
    assert metadata.count("await lstat(direct)") == 1
    assert metadata.count("metadata.nlink !== 1") == 1
    assert metadata.count("metadata.size !== declaredByteCount") == 1

    binder = _source_slice(
        source,
        "async function bindExactActionInputsBeforeAcceptance(",
        "function canonicalJson(",
    )
    assert binder.count("await bindExactPlanInputMetadata(") == 8
    exact_mode_predicates = (
        (
            "const verifier =\n"
            '    mode === "CANONICAL_BYTE_IDENTICAL_PUBLICATION"\n'
            "      ? null\n"
            "      : await bindExactPlanInputMetadata("
        ),
        (
            "const publisher =\n"
            '    mode === "RAW_STATIC_VERIFICATION"\n'
            "      ? null\n"
            "      : await bindExactPlanInputMetadata("
        ),
        (
            "const sourceReview =\n"
            '    mode === "RAW_STATIC_VERIFICATION"\n'
            "      ? await bindExactPlanInputMetadata("
        ),
        *(
            (
                f"const {binding_name} =\n"
                '    mode === "CANONICAL_BYTE_IDENTICAL_PUBLICATION"\n'
                "      ? await bindExactPlanInputMetadata("
            )
            for binding_name in (
                "acceptedVerificationResult",
                "acceptedEntryTerminal",
                "acceptedTransportTerminal",
                "acceptedHelperInputEvidence",
            )
        ),
    )
    for exact_mode_predicate in exact_mode_predicates:
        assert binder.count(exact_mode_predicate) == 1
    assert binder.count("      : null;") == 5
    binding_tokens = (
        "const verifier =",
        "boundPlanPaths.verifier",
        "actionPlan.verifier_byte_count",
        "actionPlan.verifier_sha256",
        "MAX_ENTRYPOINT_BYTES",
        '"raw-verifier source"',
        "const publisher =",
        "boundPlanPaths.publisher",
        "actionPlan.publisher_byte_count",
        "actionPlan.publisher_sha256",
        "MAX_ENTRYPOINT_BYTES",
        '"publisher source"',
        "const sourceReview =",
        "boundPlanPaths.sourceReview",
        "actionPlan.source_review_byte_count",
        "actionPlan.source_review_sha256",
        "MAX_RECORD_BYTES",
        '"accepted source review"',
        "const acceptedVerificationResult =",
        "boundPlanPaths.acceptedVerificationResult",
        "actionPlan.accepted_verification_result_byte_count",
        "actionPlan.accepted_verification_result_sha256",
        "MAX_RECORD_BYTES",
        '"accepted verification result"',
        "const acceptedEntryTerminal =",
        "boundPlanPaths.acceptedEntryTerminal",
        "actionPlan.accepted_entry_terminal_byte_count",
        "actionPlan.accepted_entry_terminal_sha256",
        "MAX_RECORD_BYTES",
        '"accepted entry terminal"',
        "const acceptedTransportTerminal =",
        "boundPlanPaths.acceptedTransportTerminal",
        "actionPlan.accepted_transport_terminal_byte_count",
        "actionPlan.accepted_transport_terminal_sha256",
        "MAX_RECORD_BYTES",
        '"accepted transport terminal"',
        "const acceptedHelperInputEvidence =",
        "boundPlanPaths.acceptedHelperInputEvidence",
        "actionPlan.accepted_helper_input_evidence_byte_count",
        "actionPlan.accepted_helper_input_evidence_sha256",
        "MAX_RECORD_BYTES",
        '"accepted helper-input evidence"',
        "const sourceEnvelope = await bindExactPlanInputMetadata(",
        "boundPlanPaths.sourceEnvelope",
        "actionPlan.source_envelope_byte_count",
        "actionPlan.source_envelope_sha256",
        "MAX_SOURCE_ENVELOPE_BYTES",
        '"source envelope authority"',
        "return Object.freeze({",
        "acceptedEntryTerminal,",
        "acceptedHelperInputEvidence,",
        "acceptedTransportTerminal,",
        "acceptedVerificationResult,",
        "publisher,",
        "sourceEnvelope,",
        "sourceReview,",
        "verifier,",
    )
    _assert_tokens_in_order(binder, binding_tokens)
    assert binder.index("const sourceEnvelope =") > binder.index(
        "const acceptedHelperInputEvidence ="
    )
    for metadata_only_surface in (metadata, binder):
        metadata_only_code = _javascript_code_view(metadata_only_surface)
        assert "readBoundedFile(" not in metadata_only_code
        assert re.search(r"\.\s*read\s*\(", metadata_only_code, re.ASCII) is None
        assert re.search(r"\bopen\s*\(", metadata_only_code, re.ASCII) is None
        assert re.search(r"\bcreateHash\s*\(", metadata_only_code, re.ASCII) is None

    handshake = _source_slice(
        source,
        "marker = await waitForClockMarker(",
        "} catch (error) {",
    )
    _assert_tokens_in_order(
        handshake,
        (
            "marker = await waitForClockMarker(",
            "actionInputBindings = await bindExactActionInputsBeforeAcceptance(",
            "acceptance = await publishClockAcceptance(",
        ),
    )
    source_binding = _source_slice(
        source,
        "if (actionInputBindings === null)",
        "const canonicalPayloadIdentities =",
    )
    _assert_tokens_in_order(
        source_binding,
        (
            "ACTION_INPUT_BINDING_MISSING",
            "const sourceBinding = Object.freeze({",
            "byteCount: actionInputBindings.sourceEnvelope.size,",
            "path: actionInputBindings.sourceEnvelope.path,",
            "sha256: actionInputBindings.sourceEnvelope.declaredSha256,",
        ),
    )


def test_canonical_json_escape_control_flow_and_vectors_are_exact() -> None:
    entry = _source(ENTRY)
    verifier = _source(VERIFIER)
    publisher = _source(PUBLISHER)

    entry_encoder = _top_level_function_block(
        entry, "ConvertTo-CanonicalJsonString"
    )
    _assert_tokens_in_order(
        entry_encoder,
        (
            r"if ($Code -eq 8) { [void] $Builder.Append('\b') }",
            r"elseif ($Code -eq 9) { [void] $Builder.Append('\t') }",
            r"elseif ($Code -eq 10) { [void] $Builder.Append('\n') }",
            r"elseif ($Code -eq 12) { [void] $Builder.Append('\f') }",
            r"elseif ($Code -eq 13) { [void] $Builder.Append('\r') }",
            r"""elseif ($Code -eq 34) { [void] $Builder.Append('\"') }""",
            r"elseif ($Code -eq 92) { [void] $Builder.Append('\\') }",
            r"elseif ($Code -lt 32 -or $Code -gt 126) {",
            r"[void] $Builder.Append(('\u{0:x4}' -f $Code))",
            "else { [void] $Builder.Append($Character) }",
        ),
    )
    entry_encoder_code = _powershell_code_view(entry_encoder)
    assert re.search(r"\b(?:switch|continue)\b", entry_encoder_code, re.I) is None

    raw_encoder = _top_level_function_block(verifier, "Add-MrieRawJsonString")
    _assert_tokens_in_order(
        raw_encoder,
        (
            "$code = [int][char]$character",
            'if ($code -gt 127) { Throw-MrieRawVerifierFault '
            '-Code "JSON_OUTPUT_NON_ASCII_REFUSED" }',
            r"if ($code -eq 8) { $null = $Builder.Append('\b') }",
            r"elseif ($code -eq 9) { $null = $Builder.Append('\t') }",
            r"elseif ($code -eq 10) { $null = $Builder.Append('\n') }",
            r"elseif ($code -eq 12) { $null = $Builder.Append('\f') }",
            r"elseif ($code -eq 13) { $null = $Builder.Append('\r') }",
            r"""elseif ($code -eq 34) { $null = $Builder.Append('\"') }""",
            r"elseif ($code -eq 92) { $null = $Builder.Append('\\') }",
            r"elseif ($code -lt 32 -or $code -gt 126) { $null = $Builder.Append(('\u{0:x4}' -f $code)) }",
            "else { $null = $Builder.Append($character) }",
        ),
    )
    raw_encoder_code = _powershell_code_view(raw_encoder)
    assert re.search(r"\b(?:switch|continue)\b", raw_encoder_code, re.I) is None
    assert (
        raw_encoder.count(
            'if ($code -gt 127) { Throw-MrieRawVerifierFault '
            '-Code "JSON_OUTPUT_NON_ASCII_REFUSED" }'
        )
        == 1
    )

    raw_decoder = _top_level_function_block(verifier, "Read-MrieRawJsonString")
    assert (
        raw_decoder.count(
            "if ([int][char]$character -lt 32 -or "
            "[int][char]$character -gt 126) {"
        )
        == 1
    )
    assert "[int][char]$character -gt 127" not in raw_decoder
    assert raw_decoder.count("if ($value -gt 127)") == 1
    assert raw_decoder.count("switch -CaseSensitive ($escape) {") == 1
    raw_terminal_switch = (
        '            default { Throw-MrieRawVerifierFault '
        '-Code "JSON_ESCAPE_REFUSED" }\n'
        "        }\n"
        "    }\n"
        '    Throw-MrieRawVerifierFault -Code "JSON_STRING_UNTERMINATED"'
    )
    assert raw_decoder.count(raw_terminal_switch) == 1
    raw_terminal_start = raw_decoder.index(raw_terminal_switch)
    raw_switch_close = raw_decoder.index(
        "\n        }\n", raw_terminal_start
    ) + len("\n        }\n")
    raw_unterminated_fault = raw_decoder.index(
        'Throw-MrieRawVerifierFault -Code "JSON_STRING_UNTERMINATED"',
        raw_switch_close,
    )
    raw_post_switch = raw_decoder[raw_switch_close:raw_unterminated_fault]
    assert raw_post_switch == "    }\n    "
    assert "$builder.Append" not in raw_post_switch

    raw_canonical_parser = _top_level_function_block(
        verifier, "ConvertFrom-MrieRawCanonicalJsonBytes"
    )
    assert (
        raw_canonical_parser.count(
            "if ($Bytes[$index] -eq 10 -or $Bytes[$index] -eq 13 -or "
            "$Bytes[$index] -gt 126) {"
        )
        == 1
    )
    assert "$Bytes[$index] -gt 127" not in raw_canonical_parser

    publisher_encoder = _powershell_function_block(
        publisher, "ConvertTo-MrieJsonString"
    )
    _assert_tokens_in_order(
        publisher_encoder,
        (
            r"if ($number -eq 8) { [void] $builder.Append('\b') }",
            r"elseif ($number -eq 9) { [void] $builder.Append('\t') }",
            r"elseif ($number -eq 10) { [void] $builder.Append('\n') }",
            r"elseif ($number -eq 12) { [void] $builder.Append('\f') }",
            r"elseif ($number -eq 13) { [void] $builder.Append('\r') }",
            r"""elseif ($number -eq 34) { [void] $builder.Append('\"') }""",
            r"elseif ($number -eq 92) { [void] $builder.Append('\\') }",
            r"elseif ($number -ge 0xD800 -and $number -le 0xDFFF) {",
            "throw 'MRIE_HELPER_PUBLICATION_JSON_SURROGATE_REFUSED'",
            r"elseif ($number -lt 0x20 -or $number -gt 0x7E) {",
            r"[void] $builder.Append(('\u{0:x4}' -f $number))",
            "else {",
            "[void] $builder.Append($character)",
        ),
    )
    publisher_encoder_code = _powershell_code_view(publisher_encoder)
    assert (
        re.search(r"\b(?:switch|continue)\b", publisher_encoder_code, re.I)
        is None
    )

    entry_decoder = _powershell_function_block(entry, "Read-MrieJsonString")
    _assert_tokens_in_order(
        entry_decoder,
        (
            r"""if ($Escape -ceq '"') { [void] $Builder.Append('"') }""",
            r"elseif ($Escape -ceq '\') { [void] $Builder.Append('\') }",
            "elseif ($Escape -ceq 'b') { [void] $Builder.Append([char] 8) }",
            "elseif ($Escape -ceq 'f') { [void] $Builder.Append([char] 12) }",
            "elseif ($Escape -ceq 'n') { [void] $Builder.Append([char] 10) }",
            "elseif ($Escape -ceq 'r') { [void] $Builder.Append([char] 13) }",
            "elseif ($Escape -ceq 't') { [void] $Builder.Append([char] 9) }",
            "elseif ($Escape -ceq 'u') {",
            "$script:JsonIndex += 4",
            "else { throw (New-SourceToolchainRefusal 'JSON_ESCAPE_INVALID' "
            "'JSON escape is unsupported.') }",
            "continue",
            "if ($Byte -lt 32 -or $Byte -gt 126)",
        ),
    )
    entry_decoder_code = _powershell_code_view(entry_decoder)
    assert re.search(r"\bswitch\b", entry_decoder_code, re.I) is None
    assert len(re.findall(r"\bcontinue\b", entry_decoder_code, re.I)) == 1
    entry_backslash_branch = _source_slice(
        entry_decoder,
        "if ($Byte -eq 92) {",
        "if ($Byte -lt 32 -or $Byte -gt 126)",
    )
    assert entry_backslash_branch.count("continue") == 1
    assert entry_backslash_branch.rstrip().endswith(
        "else { throw (New-SourceToolchainRefusal "
        "'JSON_ESCAPE_INVALID' 'JSON escape is unsupported.') }\n"
        "                continue\n"
        "            }"
    )
    assert "$Builder.Append" not in entry_backslash_branch[
        entry_backslash_branch.index("continue") + len("continue") :
    ]

    publisher_decoder = _powershell_function_block(
        publisher, "Read-MrieCanonicalJsonString"
    )
    _assert_tokens_in_order(
        publisher_decoder,
        (
            r"""if ($escape -ceq '"') { [void] $stringBuilder.Append('"') }""",
            r"elseif ($escape -ceq '\') { [void] $stringBuilder.Append('\') }",
            "elseif ($escape -ceq 'b') { "
            "[void] $stringBuilder.Append([char] 8) }",
            "elseif ($escape -ceq 'f') { "
            "[void] $stringBuilder.Append([char] 12) }",
            "elseif ($escape -ceq 'n') { "
            "[void] $stringBuilder.Append([char] 10) }",
            "elseif ($escape -ceq 'r') { "
            "[void] $stringBuilder.Append([char] 13) }",
            "elseif ($escape -ceq 't') { "
            "[void] $stringBuilder.Append([char] 9) }",
            "elseif ($escape -ceq 'u') {",
            "$jsonIndex[0] += 4",
            'throw "MRIE_HELPER_PUBLICATION_JSON_ESCAPE_REFUSED:$Label"',
            "continue",
            "if ($byte -lt 0x20 -or $byte -gt 0x7E)",
        ),
    )
    publisher_decoder_code = _powershell_code_view(publisher_decoder)
    assert re.search(r"\bswitch\b", publisher_decoder_code, re.I) is None
    assert len(re.findall(r"\bcontinue\b", publisher_decoder_code, re.I)) == 1
    publisher_backslash_branch = _source_slice(
        publisher_decoder,
        "if ($byte -eq 0x5C) {",
        "if ($byte -lt 0x20 -or $byte -gt 0x7E)",
    )
    assert publisher_backslash_branch.count("continue") == 1
    assert publisher_backslash_branch.rstrip().endswith(
        "else {\n"
        '                        throw "MRIE_HELPER_PUBLICATION_JSON_ESCAPE_REFUSED:$Label"\n'
        "                    }\n"
        "                    continue\n"
        "                }"
    )
    assert "$stringBuilder.Append" not in publisher_backslash_branch[
        publisher_backslash_branch.index("continue") + len("continue") :
    ]

    entry_round_trip = _top_level_function_block(
        entry, "ConvertFrom-MrieSourceCanonicalJson"
    )
    _assert_tokens_in_order(
        entry_round_trip,
        (
            "$Value = Read-MrieJsonValue -Depth 0",
            "$Reencoded = $Utf8NoBom.GetBytes(",
            "Test-ByteEquality -Left $Bytes -Right $Reencoded",
            "'JSON_REENCODE_MISMATCH'",
        ),
    )
    assert entry_round_trip.count("'JSON_REENCODE_MISMATCH'") == 1

    _assert_tokens_in_order(
        raw_canonical_parser,
        (
            "$value = Read-MrieRawJsonValue",
            "$roundTrip = ConvertTo-MrieRawCanonicalJsonBytes",
            "$roundTrip.Length -ne $Bytes.Length",
            "Get-MrieRawSha256 -Bytes $roundTrip",
            '"CANONICAL_JSON_ROUNDTRIP_MISMATCH"',
        ),
    )
    assert (
        raw_canonical_parser.count('"CANONICAL_JSON_ROUNDTRIP_MISMATCH"') == 1
    )

    publisher_round_trip = _powershell_function_block(
        publisher, "ConvertFrom-MrieCanonicalRecord"
    )
    _assert_tokens_in_order(
        publisher_round_trip,
        (
            "$value = Read-MrieCanonicalJsonValue -Depth 0",
            "$canonicalText = (ConvertTo-MrieCanonicalJson -Value $value)",
            "$canonicalBytes = ConvertTo-MrieUtf8Bytes -Value $canonicalText",
            '"MRIE_HELPER_PUBLICATION_JSON_REENCODE_MISMATCH:$Label"',
        ),
    )
    assert (
        publisher_round_trip.count(
            '"MRIE_HELPER_PUBLICATION_JSON_REENCODE_MISMATCH:$Label"'
        )
        == 1
    )

    escape_value = "".join(chr(code) for code in (8, 9, 10, 12, 13, 34, 92, 1, 127))
    canonical_escape_value = r'"\b\t\n\f\r\"\\\u0001\u007f"'
    assert (
        json.dumps(escape_value, ensure_ascii=True, separators=(",", ":"))
        == canonical_escape_value
    )
    assert json.loads(canonical_escape_value) == escape_value

    path_value = r"C:\Projects\Market Rotation Intelligence Engine"
    canonical_path_record = (
        json.dumps(
            {"path": path_value},
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        )
        + "\n"
    )
    assert canonical_path_record == (
        r'{"path":"C:\\Projects\\Market Rotation Intelligence Engine"}' + "\n"
    )
    assert (
        json.dumps(
            json.loads(canonical_path_record),
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        )
        + "\n"
        == canonical_path_record
    )
    for invalid_escape in ("B", "F", "N", "R", "T", "U"):
        with pytest.raises(json.JSONDecodeError):
            json.loads('"' + "\\" + invalid_escape + '"')


def test_every_canonical_parse_site_is_immediately_deadline_bracketed() -> None:
    entry = _source(ENTRY)
    transport = _source(TRANSPORT)
    verifier = _source(VERIFIER)
    publisher = _source(PUBLISHER)

    entry_parser_name = "ConvertFrom-MrieSourceCanonicalJson"
    assert _normalize_powershell_code(entry).count(
        _normalize_powershell_code(entry_parser_name)
    ) == 6
    entry_source_lines, entry_code_lines = _powershell_source_and_code_lines(entry)
    assert [
        source_line.strip().casefold()
        for source_line, code_line in zip(
            entry_source_lines, entry_code_lines, strict=True
        )
        if entry_parser_name.casefold() in code_line.casefold()
    ] == [
        "function convertfrom-mriesourcecanonicaljson {",
        "$durablerecord = convertfrom-mriesourcecanonicaljson `",
        "$record = convertfrom-mriesourcecanonicaljson -bytes $bytes "
        "-maximumbytes $maximumrecordbytes -deadlinemilliseconds 30000l "
        "-stage 'entry_clock_acceptance_canonical_json'",
        "$record = convertfrom-mriesourcecanonicaljson -bytes $bytes "
        "-maximumbytes $maximumrecordbytes -deadlinemilliseconds "
        "$script:entryoperationdeadlinemilliseconds "
        '-stage "${label}_canonical_json"',
        "$planbeforeclock = convertfrom-mriesourcecanonicaljson `",
        "$plan = convertfrom-mriesourcecanonicaljson `",
    ]
    for call_token, before_stage, after_stage in (
        (
            "$DurableRecord = ConvertFrom-MrieSourceCanonicalJson",
            "${Label}_DURABLE_PARSE_BEFORE",
            "${Label}_DURABLE_PARSE_AFTER",
        ),
        (
            "$Record = ConvertFrom-MrieSourceCanonicalJson -Bytes $Bytes "
            "-MaximumBytes $MaximumRecordBytes -DeadlineMilliseconds 30000L",
            "ENTRY_CLOCK_ACCEPTANCE_PARSE_BEFORE",
            "ENTRY_CLOCK_ACCEPTANCE_PARSE_AFTER",
        ),
        (
            "$Record = ConvertFrom-MrieSourceCanonicalJson -Bytes $Bytes "
            "-MaximumBytes $MaximumRecordBytes -DeadlineMilliseconds "
            "$script:EntryOperationDeadlineMilliseconds",
            "${Label}_PARSE_BEFORE",
            "${Label}_PARSE_AFTER",
        ),
        (
            "$PlanBeforeClock = ConvertFrom-MrieSourceCanonicalJson",
            "PLAN_BEFORE_CLOCK_PARSE_BEFORE",
            "PLAN_BEFORE_CLOCK_PARSE_AFTER",
        ),
        (
            "$Plan = ConvertFrom-MrieSourceCanonicalJson",
            "PLAN_PARSE_BEFORE",
            "PLAN_PARSE_AFTER",
        ),
    ):
        _assert_powershell_call_bracket(
            entry,
            call_token,
            before_stage,
            after_stage,
        )

    assert transport.count("parseCanonicalRecord(") == 5
    for call_token, before_label, after_label in (
        (
            "parseCanonicalRecord(finalIdentity, `${label} durable record`)",
            "durable parse immediately before",
            "durable parse immediately after",
        ),
        (
            'parseCanonicalRecord(identity, "entry clock-start marker")',
            "entry clock marker parse before",
            "entry clock marker parse after",
        ),
        (
            'parseCanonicalRecord(planBefore, "action plan")',
            "action plan parse immediately before",
            "action plan parse immediately after",
        ),
        (
            'parseCanonicalRecord(entryTerminalIdentity, "entry terminal")',
            "entry terminal parse before",
            "entry terminal parse after",
        ),
    ):
        _assert_javascript_call_bracket(
            transport,
            call_token,
            before_label,
            after_label,
        )

    raw_parser_name = "ConvertFrom-MrieRawCanonicalJsonBytes"
    assert _normalize_powershell_code(verifier).count(
        _normalize_powershell_code(raw_parser_name)
    ) == 3
    verifier_source_lines, verifier_code_lines = _powershell_source_and_code_lines(
        verifier
    )
    assert [
        source_line.strip().casefold()
        for source_line, code_line in zip(
            verifier_source_lines, verifier_code_lines, strict=True
        )
        if raw_parser_name.casefold() in code_line.casefold()
    ] == [
        "function convertfrom-mrierawcanonicaljsonbytes {",
        "$envelope = convertfrom-mrierawcanonicaljsonbytes -bytes "
        "$envelopebytes -maximumbytes ([int]$envelopemaximum)",
        "$provenance = convertfrom-mrierawcanonicaljsonbytes -bytes "
        "$provenancebytes -maximumbytes 131072",
    ]
    _assert_powershell_call_bracket(
        verifier,
        "$envelope = ConvertFrom-MrieRawCanonicalJsonBytes",
        "ENVELOPE_PARSE_BEFORE",
        "ENVELOPE_PARSE_AFTER",
    )
    _assert_powershell_call_bracket(
        verifier,
        "$provenance = ConvertFrom-MrieRawCanonicalJsonBytes",
        "PROVENANCE_PARSE_BEFORE",
        "PROVENANCE_PARSE_AFTER",
    )

    publisher_parser_names = (
        "ConvertFrom-MrieCanonicalEnvelope",
        "ConvertFrom-MrieCanonicalRecord",
    )
    assert [
        _normalize_powershell_code(publisher).count(
            _normalize_powershell_code(name)
        )
        for name in publisher_parser_names
    ] == [3, 6]
    publisher_source_lines, publisher_code_lines = _powershell_source_and_code_lines(
        publisher
    )
    assert [
        source_line.strip().casefold()
        for source_line, code_line in zip(
            publisher_source_lines, publisher_code_lines, strict=True
        )
        if any(name.casefold() in code_line.casefold() for name in publisher_parser_names)
    ] == [
        "function convertfrom-mriecanonicalenvelope {",
        "function convertfrom-mriecanonicalrecord {",
        "$records = convertfrom-mriecanonicalenvelope "
        "-envelopebytes $sourcelease.bytes",
        "$verificationrecord = convertfrom-mriecanonicalrecord `",
        "$entryterminalrecord = convertfrom-mriecanonicalrecord `",
        "$transportterminalrecord = convertfrom-mriecanonicalrecord `",
        "$helperinputrecord = convertfrom-mriecanonicalrecord `",
        "$finalsourcerecords = convertfrom-mriecanonicalenvelope "
        "-envelopebytes $sourcereadback",
        "[void] (convertfrom-mriecanonicalrecord `",
    ]
    for call_token in (
        "$records = ConvertFrom-MrieCanonicalEnvelope",
        "$verificationRecord = ConvertFrom-MrieCanonicalRecord",
        "$entryTerminalRecord = ConvertFrom-MrieCanonicalRecord",
        "$transportTerminalRecord = ConvertFrom-MrieCanonicalRecord",
        "$helperInputRecord = ConvertFrom-MrieCanonicalRecord",
        "$finalSourceRecords = ConvertFrom-MrieCanonicalEnvelope",
        "[void] (ConvertFrom-MrieCanonicalRecord",
    ):
        _assert_powershell_call_bracket(
            publisher,
            call_token,
            "Assert-MriePublicationDeadline",
            "Assert-MriePublicationDeadline",
        )


def test_entry_exposes_only_governed_modes_and_structurally_separate_executors() -> None:
    source = _source(ENTRY)
    for mode in (
        "INERT_TOOLCHAIN_REHEARSAL",
        "RAW_STATIC_VERIFICATION",
        "CANONICAL_BYTE_IDENTICAL_PUBLICATION",
    ):
        assert mode in source
    for schema in (
        "mrie.phase3d.native_metadata_helper_source_entry_clock_started.v1",
        "mrie.phase3d.native_metadata_helper_source_entry_clock_accepted.v1",
        "mrie.phase3d.native_metadata_helper_source_entry_terminal.v1",
    ):
        assert schema in source
    assert "Invoke-MrieHelperRawVerification" in source
    assert "Invoke-MrieHelperPublication" in source
    assert "phase3d_cpython_native_metadata_helper_raw_verifier.ps1" in source
    assert "phase3d_cpython_native_metadata_helper_publisher.ps1" in source


def test_entry_io_and_instance_capability_inventories_are_exact() -> None:
    source = _source(ENTRY)
    static_records = _powershell_static_member_records(source)
    assert all(
        raw == f"[{type_name}]::{member}"
        for type_name, member, _, _, raw in static_records
    )
    static_counts: dict[str, int] = {}
    for type_name, member, _, _, _ in static_records:
        key = f"{type_name}.{member}"
        static_counts[key] = static_counts.get(key, 0) + 1
    assert static_counts == {
        "System.IO.Directory.Exists": 1,
        "System.IO.File.Exists": 2,
        "System.IO.File.GetAttributes": 3,
        "System.IO.File.Move": 2,
        "System.IO.FileAccess.Read": 2,
        "System.IO.FileAccess.ReadWrite": 1,
        "System.IO.FileAttributes.Directory": 1,
        "System.IO.FileAttributes.ReparsePoint": 2,
        "System.IO.FileMode.CreateNew": 1,
        "System.IO.FileMode.Open": 2,
        "System.IO.FileOptions.SequentialScan": 2,
        "System.IO.FileOptions.WriteThrough": 1,
        "System.IO.FileShare.None": 1,
        "System.IO.FileShare.Read": 2,
        "System.IO.FileStream.new": 3,
        "System.IO.Path.Combine": 47,
        "System.IO.Path.DirectorySeparatorChar": 8,
        "System.IO.Path.GetDirectoryName": 2,
        "System.IO.Path.GetFullPath": 3,
        "System.IO.Path.IsPathRooted": 1,
    }
    stream_constructor_tuples = (
        """
[System.IO.FileStream]::new(
    $DirectPath,
    [System.IO.FileMode]::Open,
    [System.IO.FileAccess]::Read,
    [System.IO.FileShare]::Read,
    65536,
    [System.IO.FileOptions]::SequentialScan
)
""".strip(),
        """
[System.IO.FileStream]::new(
    $Direct,
    [System.IO.FileMode]::Open,
    [System.IO.FileAccess]::Read,
    [System.IO.FileShare]::Read,
    65536,
    [System.IO.FileOptions]::SequentialScan
)
""".strip(),
        """
[System.IO.FileStream]::new(
    $Pending,
    [System.IO.FileMode]::CreateNew,
    [System.IO.FileAccess]::ReadWrite,
    [System.IO.FileShare]::None,
    65536,
    [System.IO.FileOptions]::WriteThrough
)
""".strip(),
    )
    for constructor in stream_constructor_tuples:
        assert _powershell_structural_count(source, constructor) == 1
    governed_members = {
        "dispose",
        "flush",
        "read",
        "readbyte",
        "write",
    }
    assert [
        record
        for record in _powershell_instance_call_records(source)
        if record[1].casefold() in governed_members
    ] == [
        ("Disposable", "Dispose", "Close-SourceToolchainDisposable", 6233),
        ("Stream", "Read", "Read-BoundedDirectFile", 17289),
        ("Stream", "ReadByte", "Read-BoundedDirectFile", 17757),
        ("Stream", "Read", "Open-RetainedExecutorLease", 20136),
        ("Stream", "Read", "Assert-RetainedExecutorLeaseUnchanged", 22163),
        ("Stream", "ReadByte", "Assert-RetainedExecutorLeaseUnchanged", 22641),
        ("Stream", "Write", "Write-StagedAtomicCreateOnceRecord", 64771),
        ("Stream", "Flush", "Write-StagedAtomicCreateOnceRecord", 64951),
        ("Stream", "Read", "Write-StagedAtomicCreateOnceRecord", 65451),
        ("Stream", "ReadByte", "Write-StagedAtomicCreateOnceRecord", 65846),
    ]
    assert _powershell_code_capture_values(
        source, r"\$(Failure|Stopwatch)\s*\.\s*(?:GetType|Stop)\s*\("
    ) == ["Failure", "Stopwatch"]
    assert _powershell_brace_depth_at(
        _powershell_code_view(source),
        0,
        _powershell_code_matches(source, r"\$Failure\s*\.\s*GetType\s*\(")[0].start(),
    ) == 0
    assert _powershell_brace_depth_at(
        _powershell_code_view(source),
        0,
        _powershell_code_matches(source, r"\$Stopwatch\s*\.\s*Stop\s*\(")[0].start(),
    ) == 0
    assert _powershell_structural_count(
        source, "$Failure.GetType().FullName"
    ) == 1
    assert _powershell_structural_count(source, "$Stopwatch.Stop()") == 1
    assert _powershell_code_owner_names(
        source, r"\.\s*psobject\s*\.\s*properties\b"
    ) == ["Get-StrictResultDictionary"]
    assert _powershell_structural_count(
        source, "$Item.PSObject.Properties['LinkType']"
    ) == 0
    assert not _powershell_semantic_matches(source, r"\bget-item\b")
    assert _powershell_structural_count(
        source, "$Value.PSObject.Properties"
    ) == 1

    direct_path = _top_level_function_block(source, "Assert-ExistingDirectPath")
    assert "Get-Item" not in direct_path
    assert "LinkType" not in direct_path
    _assert_tokens_in_order(
        direct_path,
        (
            "[System.IO.File]::GetAttributes($Current)",
            "[System.IO.FileAttributes]::ReparsePoint",
            "[System.IO.File]::GetAttributes($Full)",
            "$IsDirectory =",
            "The exact transport lstat-binds every pre-existing mode input",
            "regular nlink=1 file of the plan-declared size",
            "before the transport publishes acceptance",
            "entry then retained-reads",
            "Create-once leaves remain bound by their retained handles",
            "no provider cmdlet",
        ),
    )

    command_contract = _top_level_function_block(
        source, "Assert-ExecutorCommandContract"
    )
    exact_session_state_lookup_bracket = (
        "Assert-SourceToolchainDeadline -DeadlineMilliseconds "
        "$script:EntryOperationDeadlineMilliseconds "
        "-Stage 'EXECUTOR_FUNCTION_LOOKUP_BEFORE'\n"
        "    $Command = $ExecutionContext.SessionState.InvokeCommand.GetCommand(\n"
        "        $Name,\n"
        "        [System.Management.Automation.CommandTypes]::Function\n"
        "    )\n"
        "    Assert-SourceToolchainDeadline -DeadlineMilliseconds "
        "$script:EntryOperationDeadlineMilliseconds "
        "-Stage 'EXECUTOR_FUNCTION_LOOKUP_AFTER'"
    )
    assert command_contract.count(exact_session_state_lookup_bracket) == 1
    _assert_tokens_in_order(
        command_contract,
        (
            "EXECUTOR_FUNCTION_LOOKUP_BEFORE",
            "$Command = $ExecutionContext.SessionState.InvokeCommand.GetCommand(",
            "$Name,",
            "[System.Management.Automation.CommandTypes]::Function",
            "EXECUTOR_FUNCTION_LOOKUP_AFTER",
            "if ($null -eq $Command)",
            "EXECUTOR_FUNCTION_CONTRACT",
        ),
    )
    session_lookup_matches = _powershell_code_matches(
        source,
        r"\$executioncontext\s*\.\s*sessionstate\s*\.\s*invokecommand\s*\.\s*"
        r"getcommand\s*\(",
    )
    assert [match.start() for match in session_lookup_matches] == [104970]


def test_entry_pure_path_and_collision_admission_precedes_source_authority() -> None:
    source = _source(ENTRY)
    authority = "-Stage 'SOURCE_ENVELOPE_AUTHORITY'"
    assert source.count(authority) == 1
    assert _powershell_structural_count(source, authority) == 1
    authority_call = "$SourceEnvelopePath = Assert-ExistingDirectPath"
    pure_admission = _source_slice(
        source, "$PlanBytesBeforeClock =", authority_call
    )

    parse_brackets = (
        (
            "PLAN_BEFORE_CLOCK_PARSE_BEFORE",
            "$PlanBeforeClock = ConvertFrom-MrieSourceCanonicalJson",
            "PLAN_BEFORE_CLOCK_PARSE_AFTER",
        ),
        (
            "PLAN_PARSE_BEFORE",
            "$Plan = ConvertFrom-MrieSourceCanonicalJson",
            "PLAN_PARSE_AFTER",
        ),
    )
    pure_lines = pure_admission.splitlines()
    for before, operation, after in parse_brackets:
        positions = [pure_admission.index(token) for token in (before, operation, after)]
        assert positions == sorted(positions)
        bracket = pure_admission[positions[0] : positions[2]]
        assert _normalize_powershell_code(bracket).count(
            _normalize_powershell_code("ConvertFrom-MrieSourceCanonicalJson")
        ) == 1
        operation_index = next(
            index
            for index, line in enumerate(pure_lines)
            if operation in line
        )
        assert before in pure_lines[operation_index - 1]
        assert pure_lines[operation_index + 1].lstrip().casefold().startswith("-bytes ")
        assert pure_lines[operation_index + 2].lstrip().casefold().startswith(
            "-maximumbytes "
        )
        assert pure_lines[operation_index + 3].lstrip().casefold().startswith(
            "-deadlinemilliseconds "
        )
        assert after in pure_lines[operation_index + 4]

    common_match = re.search(
        r"foreach \(\$CommonGovernedPath in @\((.*?)\n\s*\)\) \{ "
        r"\[void\] \$PureModePaths\.Add\(\[string\] "
        r"\$CommonGovernedPath\) \}",
        pure_admission,
        re.IGNORECASE | re.DOTALL,
    )
    assert common_match is not None
    assert [
        variable.casefold()
        for variable in re.findall(
            r"\$[A-Za-z][A-Za-z0-9]*", common_match.group(1)
        )
    ] == [
        variable.casefold()
        for variable in [
        "$PlanPath",
        "$ActionRoot",
        "$WorkRoot",
        "$TempRoot",
        "$CaptureRoot",
        "$EvidenceRoot",
        "$ExpectedStdoutCapturePath",
        "$ExpectedStderrCapturePath",
        "$ExpectedClockStartedPath",
        "$ExpectedClockStartedPendingPath",
        "$ExpectedClockAcceptancePath",
        "$ExpectedClockAcceptancePendingPath",
        "$ExpectedEntryTerminalPath",
        "$ExpectedEntryTerminalPendingPath",
        "$ExpectedTransportTerminalPath",
        "$ExpectedTransportTerminalPendingPath",
        "$ObservedEntryPath",
        "$TransportPath",
        "$ExpectedSourceEnvelopePath",
        ]
    ]

    mode_loop_pattern = (
        r"foreach \(\$ModePath in @\((.*?)\n\s*\)\) \{ "
        r"\[void\] \$PureModePaths\.Add\(\[string\] \$ModePath\) \}"
    )
    mode_matches = re.findall(
        mode_loop_pattern,
        pure_admission,
        re.IGNORECASE | re.DOTALL,
    )
    expected_mode_paths = [
        [
            "$ExpectedRawResultPath",
            "$ExpectedRawResultPendingPath",
            "$ExpectedPublicationManifestPath",
            "$ExpectedPublicationManifestPendingPath",
            "$DisposableRoot",
            "$ExpectedDisposableSource",
            "$ExpectedDisposableProvenance",
            "$ExpectedDisposableBinary",
        ],
        [
            "$ExpectedRawResultPath",
            "$ExpectedRawResultPendingPath",
            "$PreflightSourceReviewPath",
        ],
        [
            "$ExpectedPublicationManifestPath",
            "$ExpectedPublicationManifestPendingPath",
            "$ExpectedOutputSource",
            "$ExpectedOutputBinary",
            "$ExpectedOutputProvenance",
            "$PreflightAcceptedVerificationPath",
            "$PreflightAcceptedEntryTerminalPath",
            "$PreflightAcceptedTransportTerminalPath",
            "$PreflightAcceptedHelperInputPath",
        ],
    ]
    common_path_arrays = _powershell_foreach_array_spans(
        source, "CommonGovernedPath"
    )
    assert len(common_path_arrays) == 1
    assert [
        "$" + value
        for value in _powershell_array_variable_values(
            source, common_path_arrays[0]
        )
    ] == [
        "$PlanPath",
        "$ActionRoot",
        "$WorkRoot",
        "$TempRoot",
        "$CaptureRoot",
        "$EvidenceRoot",
        "$ExpectedStdoutCapturePath",
        "$ExpectedStderrCapturePath",
        "$ExpectedClockStartedPath",
        "$ExpectedClockStartedPendingPath",
        "$ExpectedClockAcceptancePath",
        "$ExpectedClockAcceptancePendingPath",
        "$ExpectedEntryTerminalPath",
        "$ExpectedEntryTerminalPendingPath",
        "$ExpectedTransportTerminalPath",
        "$ExpectedTransportTerminalPendingPath",
        "$ObservedEntryPath",
        "$TransportPath",
        "$ExpectedSourceEnvelopePath",
    ]
    mode_path_arrays = _powershell_foreach_array_spans(source, "ModePath")
    assert len(mode_path_arrays) == 3
    assert [
        ["$" + value for value in _powershell_array_variable_values(source, span)]
        for span in mode_path_arrays
    ] == expected_mode_paths
    assert [
        [
            variable.casefold()
            for variable in re.findall(r"\$[A-Za-z][A-Za-z0-9]*", block)
        ]
        for block in mode_matches
    ] == [[variable.casefold() for variable in paths] for paths in expected_mode_paths]
    inert_mode_start = pure_admission.index(
        "if ($Mode -ceq 'INERT_TOOLCHAIN_REHEARSAL') {"
    )
    raw_mode_start = pure_admission.index(
        "elseif ($Mode -ceq 'RAW_STATIC_VERIFICATION') {", inert_mode_start
    )
    publication_mode_start = pure_admission.index("\n    else {\n", raw_mode_start)
    collision_start = pure_admission.index("$PurePathSet =", publication_mode_start)
    mode_blocks = (
        pure_admission[inert_mode_start:raw_mode_start],
        pure_admission[raw_mode_start:publication_mode_start],
        pure_admission[publication_mode_start:collision_start],
    )
    assert [block.lstrip().splitlines()[0] for block in mode_blocks] == [
        "if ($Mode -ceq 'INERT_TOOLCHAIN_REHEARSAL') {",
        "elseif ($Mode -ceq 'RAW_STATIC_VERIFICATION') {",
        "else {",
    ]
    assert [
        [
            variable.casefold()
            for variable in re.findall(r"\$[A-Za-z][A-Za-z0-9]*", matches[0])
        ]
        for matches in (
            re.findall(
                mode_loop_pattern,
                block,
                re.IGNORECASE | re.DOTALL,
            )
            for block in mode_blocks
        )
        if len(matches) == 1
    ] == [[variable.casefold() for variable in paths] for paths in expected_mode_paths]
    assert all(
        len(
            re.findall(
                mode_loop_pattern,
                block,
                re.IGNORECASE | re.DOTALL,
            )
        )
        == 1
        for block in mode_blocks
    )
    pure_mode_add_sites = [
        line.strip().casefold()
        for line in pure_admission.splitlines()
        if "$puremodepaths.add(" in _normalize_powershell_code(line)
    ]
    assert pure_mode_add_sites == [
        ")) { [void] $puremodepaths.add([string] $commongovernedpath) }",
        "[void] $puremodepaths.add($verifierpath)",
        "[void] $puremodepaths.add($publisherpath)",
        ")) { [void] $puremodepaths.add([string] $modepath) }",
        ")) { [void] $puremodepaths.add([string] $modepath) }",
        ")) { [void] $puremodepaths.add([string] $modepath) }",
    ]
    global_pure_mode_add_sites = [
        line.strip().casefold()
        for line in source.splitlines()
        if "$puremodepaths.add(" in _normalize_powershell_code(line)
    ]
    assert global_pure_mode_add_sites == pure_mode_add_sites
    pure_mode_code = _powershell_code_view(source)
    pure_mode_variable_offsets = [
        match.start()
        for match in re.finditer(
            r"\$puremodepaths\b", pure_mode_code, re.IGNORECASE | re.ASCII
        )
    ]
    assert len(pure_mode_variable_offsets) == 8
    pure_admission_start = source.index("$PlanBytesBeforeClock =")
    pure_admission_end = source.index(authority_call, pure_admission_start)
    assert all(
        pure_admission_start <= offset < pure_admission_end
        for offset in pure_mode_variable_offsets
    )
    assert [
        member.casefold()
        for member in re.findall(
            r"\$puremodepaths\s*\.\s*([A-Za-z][A-Za-z0-9_]*)",
            pure_mode_code,
            re.IGNORECASE | re.ASCII,
        )
    ] == ["add"] * 6
    pure_mode_rebindings = list(
        re.finditer(
            r"(?im)^\s*\$puremodepaths\s*(?:[+*/-]?=)",
            pure_mode_code,
            re.ASCII,
        )
    )
    assert len(pure_mode_rebindings) == 1
    assert source[
        pure_mode_rebindings[0].start() : source.find("\n", pure_mode_rebindings[0].start())
    ].strip() == "$PureModePaths = [System.Collections.Generic.List[string]]::new()"
    assert not re.search(
        r"(?i)\b(?:set|new|clear|remove)-variable\b[^\r\n]*"
        r"puremodepaths|\b(?:variable|alias):[^\r\n]*puremodepaths",
        pure_mode_code,
    )
    global_add_offsets = [
        match.start()
        for match in re.finditer(
            r"\$puremodepaths\s*\.\s*add\s*\(",
            source,
            re.IGNORECASE,
        )
    ]
    assert len(global_add_offsets) == 6
    assert all(
        pure_admission_start <= offset < pure_admission_end
        for offset in global_add_offsets
    )
    pure_mode_path_mentions = [
        line.strip()
        for line in source.splitlines()
        if "puremodepaths" in line.casefold()
    ]
    assert pure_mode_path_mentions == [
        "$PureModePaths = [System.Collections.Generic.List[string]]::new()",
        ")) { [void] $PureModePaths.Add([string] $CommonGovernedPath) }",
        "[void] $PureModePaths.Add($VerifierPath)",
        "[void] $PureModePaths.Add($PublisherPath)",
        ")) { [void] $PureModePaths.Add([string] $ModePath) }",
        ")) { [void] $PureModePaths.Add([string] $ModePath) }",
        ")) { [void] $PureModePaths.Add([string] $ModePath) }",
        "foreach ($PureModePath in $PureModePaths) {",
    ]
    assert len(
        re.findall(
            r"(?im)^\s*\$puremodepaths\s*=",
            source,
        )
    ) == 1
    _assert_no_indirect_powershell_mutator(pure_admission)
    normalized_pure_admission = _normalize_powershell_code(pure_admission)
    assert normalized_pure_admission.count(
        _normalize_powershell_code(
            ")) { [void] $PureModePaths.Add([string] $CommonGovernedPath) }"
        )
    ) == 1
    assert normalized_pure_admission.count(
        _normalize_powershell_code(
            ")) { [void] $PureModePaths.Add([string] $ModePath) }"
        )
    ) == 3
    assert normalized_pure_admission.count(
        _normalize_powershell_code("[void] $PureModePaths.Add($VerifierPath)")
    ) == 1
    assert normalized_pure_admission.count(
        _normalize_powershell_code("[void] $PureModePaths.Add($PublisherPath)")
    ) == 1

    collision_block = pure_admission[
        pure_admission.index(
            "$PurePathSet = [System.Collections.Generic.HashSet[string]]::new("
        ) :
    ]
    exact_collision_constructor = (
        "$PurePathSet = [System.Collections.Generic.HashSet[string]]::new("
        "[System.StringComparer]::OrdinalIgnoreCase)"
    )
    normalized_collision_block = _normalize_powershell_code(collision_block)
    assert normalized_collision_block.startswith(
        _normalize_powershell_code(exact_collision_constructor)
    )
    assert normalized_collision_block.count(
        _normalize_powershell_code(exact_collision_constructor)
    ) == 1
    assert normalized_collision_block.count(
        "foreach($puremodepathin$puremodepaths)"
    ) == 1
    assert len(
        re.findall(
            r"\$purepathset\s*\.\s*add\s*\(\s*\$puremodepath\s*\)",
            collision_block,
            re.IGNORECASE,
        )
    ) == 1
    assert collision_block.count("'PLAN_PATH_COLLISION'") == 1
    assert (
        "foreach ($PureModePath in $PureModePaths) {\n"
        "        if (-not $PurePathSet.Add($PureModePath)) {\n"
        "            throw (New-SourceToolchainRefusal 'PLAN_PATH_COLLISION' "
        "'Two governed plan paths collide before source authority admission.')\n"
        "        }\n"
        "    }"
    ) in collision_block
    _assert_tokens_in_order(
        pure_admission,
        (
            "$PureModePaths = [System.Collections.Generic.List[string]]::new()",
            "foreach ($CommonGovernedPath in @(",
            "[void] $PureModePaths.Add($VerifierPath)",
            "[void] $PureModePaths.Add($PublisherPath)",
            "foreach ($ModePath in @(",
            "$PurePathSet = [System.Collections.Generic.HashSet[string]]::new(",
            "foreach ($PureModePath in $PureModePaths)",
            "$PurePathSet.Add($PureModePath)",
            "'PLAN_PATH_COLLISION'",
        ),
    )
    assert source.index(authority_call) < source.index(authority)

    terminal_calls = _powershell_call_blocks(
        source, "[void] (Write-StagedAtomicCreateOnceRecord"
    )
    assert len(terminal_calls) == 2
    for call in terminal_calls:
        _assert_tokens_in_order(
            call,
            (
                "-PendingPath $EntryTerminalPendingPath",
                "-FinalPath $EntryTerminalPath",
                "-Record ",
                "-PublicationDeadlineMilliseconds "
                "(($ModeContract.work_seconds + 270L) * 1000L)",
                "-RecoveryDeadlineMilliseconds "
                "(($ModeContract.work_seconds + 300L) * 1000L)",
                "-Label ",
            ),
        )


def test_entry_terminal_recovery_is_owned_and_exactly_reproved() -> None:
    source = _source(ENTRY)
    block = _top_level_function_block(source, "Write-StagedAtomicCreateOnceRecord")
    normalized_block = _normalize_powershell_code(block)
    ordered_tokens = (
        "$FinalMoveReturned = $false",
        "[System.IO.File]::Move($Pending, $Final)",
        "$FinalMoveReturned = $true",
        "PENDING_AFTER_PUBLICATION",
        "PENDING_FINAL_REPROOF",
        "if (-not $FinalMoveReturned)",
        "[System.IO.File]::Move($Final, $Pending)",
        "RECOVERY_FINAL_ABSENCE",
        "$RecoveredPending = Assert-ExistingDirectPath",
        "$RecoveredPendingBytes = Read-BoundedDirectFile",
        "$RecoveredPendingHash = Get-UpperSha256",
        "PUBLICATION_RECOVERY_PENDING_IDENTITY",
        "RECOVERY_FINAL_ABSENCE_REPROOF",
    )
    positions = [block.index(token) for token in ordered_tokens]
    assert positions == sorted(positions)
    expected_moves = (
        "[System.IO.File]::Move($Pending, $Final)",
        "[System.IO.File]::Move($Final, $Pending)",
    )
    assert re.findall(
        r"\[system\.io\.file\]\s*::\s*move\s*\([^\r\n]+\)",
        block,
        re.IGNORECASE,
    ) == list(expected_moves)
    assert normalized_block.count(
        _normalize_powershell_code("[System.IO.File]::Move(")
    ) == 2
    for expected_move in expected_moves:
        assert normalized_block.count(_normalize_powershell_code(expected_move)) == 1
    assert block.index("if (-not $FinalMoveReturned)") < block.index(
        "[System.IO.File]::Move($Final, $Pending)"
    )
    assert (
        "-not (Test-ByteEquality -Left $Bytes -Right $RecoveredPendingBytes)"
        " -or"
    ) in block
    assert "$RecoveredPendingHash -cne $ExpectedHash" in block


def test_transport_hard_link_publication_and_rollback_reprove_exact_state() -> None:
    source = _source(TRANSPORT)
    publication = _source_slice(
        source,
        "async function publishCanonicalRecord(",
        "async function createActionDirectories(",
    )
    _assert_tokens_in_order(
        publication,
        (
            "writeCreateOnceBytes(",
            "`${label} final preflight absence`",
            "await link(pending, finalPathExact);",
            "finalWasLinked = true;",
            "pendingLinkedMetadata.nlink !== 2",
            "finalLinkedMetadata.nlink !== 2",
            "`${label} linked final readback`",
            "linkedFinal.nlink !== 2",
            "await unlink(pending);",
            "`${label} pending absence`",
            "`${label} final one-link readback`",
            "final.nlink !== 1",
            "`${label} pending absence reproof`",
            "await recoverFailedCanonicalPublication({",
            '"PUBLICATION_ROLLBACK_UNRESOLVED"',
        ),
    )
    assert publication.count("sameFileObject(") == 2
    assert publication.count("provePathAbsent(") == 3

    recovery = _source_slice(
        source,
        "async function recoverFailedCanonicalPublication({",
        "async function publishCanonicalRecord(",
    )
    _assert_tokens_in_order(
        recovery,
        (
            "if (finalMetadata !== null)",
            "!finalWasLinked || !sameFileObject(finalMetadata, pendingIdentity)",
            "await link(finalPath, pendingPath);",
            "!sameFileObject(pendingMetadata, pendingIdentity)",
            "!sameFileObject(finalMetadata, pendingIdentity)",
            "pendingMetadata.nlink !== 2",
            "finalMetadata.nlink !== 2",
            "await unlink(finalPath);",
            "`${label} recovery final absence`",
            "`${label} retained pending`",
            "restoreOwnedPendingBytes(",
            "`${label} repaired pending proof`",
            "retainedPending.dev !== pendingIdentity.dev",
            "retainedPending.ino !== pendingIdentity.ino",
            "retainedPending.nlink !== 1",
            "!retainedPending.bytes.equals(bytes)",
            "retainedPending.sha256 !== expectedSha256",
            "`${label} recovery final absence reproof`",
        ),
    )
    assert "RECOVERY_PENDING_REPAIR_OWNERSHIP_UNPROVED" in source
    assert "RECOVERY_PENDING_REPAIR_HANDLE_DRIFT" in source
    assert "RECOVERY_PENDING_BYTES_UNPROVED" in recovery


def test_all_surfaces_use_only_rule102_exact_evidence_leaf_names() -> None:
    combined = "\n".join(_source(path) for path in SCRIPT_PATHS)
    combined_casefold = combined.casefold()
    for leaf in EXACT_EVIDENCE_LEAVES:
        assert leaf in combined
    for stale_leaf in STALE_EVIDENCE_LEAVES:
        assert stale_leaf.casefold() not in combined_casefold


def test_outer_and_inner_plans_bind_every_capture_and_pending_final_path() -> None:
    transport = _source(TRANSPORT)
    entry = _source(ENTRY)
    verifier = _source(VERIFIER)
    publisher = _source(PUBLISHER)
    common_outer_fields = (
        "stdout_capture_path",
        "stderr_capture_path",
        "clock_started_pending_path",
        "clock_acceptance_pending_path",
        "entry_terminal_pending_path",
        "transport_terminal_path",
        "transport_terminal_pending_path",
    )
    mode_outer_fields = (
        "raw_verification_result_pending_path",
        "publication_manifest_pending_path",
    )
    for field in (*common_outer_fields, *mode_outer_fields):
        assert field in transport
        assert field in entry

    for final_leaf in EXACT_EVIDENCE_LEAVES:
        assert f'"{final_leaf}"' in transport
        assert f'"{final_leaf}.pending"' in transport

    normalized_entry = _normalize_powershell_code(entry)
    normalized_verifier = _normalize_powershell_code(verifier)
    normalized_publisher = _normalize_powershell_code(publisher)
    assert normalized_entry.count(
        _normalize_powershell_code(
            "result_pending_path = [string] "
            "$Plan.raw_verification_result_pending_path"
        )
    ) == 2
    assert entry.count(
        "result_pending_path = [string] "
        "$Plan.raw_verification_result_pending_path"
    ) == 2
    assert normalized_entry.count(
        _normalize_powershell_code(
            "result_pending_path = [string] $Plan.publication_manifest_pending_path"
        )
    ) == 2
    assert entry.count(
        "result_pending_path = [string] $Plan.publication_manifest_pending_path"
    ) == 2
    assert _powershell_structural_count(verifier, '"result_pending_path"') == 3
    assert verifier.count('"result_pending_path"') == 3
    assert _powershell_structural_count(
        verifier, '-ResultPendingPath ([string]$Plan["result_pending_path"])'
    ) == 1
    assert "-ResultPendingPath ([string]$Plan[\"result_pending_path\"])" in verifier
    assert _powershell_structural_count(
        publisher, "Get-MriePlanValue -Name 'result_pending_path'"
    ) == 1
    assert "Get-MriePlanValue -Name 'result_pending_path'" in publisher
    assert normalized_publisher.count(
        _normalize_powershell_code("-PendingPath $plannedResultPendingPath")
    ) == 1
    assert "-PendingPath $plannedResultPendingPath" in publisher


def test_transport_writers_and_capture_identity_are_lossless_and_crossbound() -> None:
    source = _source(TRANSPORT)
    create_once = _source_slice(
        source,
        "async function writeCreateOnceBytes(",
        "async function lstatOrNull(",
    )
    create_tokens = (
        "while (writeOffset < bytes.length) {",
        "partial write immediately before",
        "const remaining = bytes.length - writeOffset;",
        "const writeResult = await handle.write(",
        "partial write immediately after",
        "!Number.isSafeInteger(writeResult.bytesWritten)",
        "writeResult.bytesWritten <= 0",
        "writeResult.bytesWritten > remaining",
        "writeOffset += writeResult.bytesWritten;",
    )
    create_positions = [create_once.index(token) for token in create_tokens]
    assert create_positions == sorted(create_positions)
    assert create_once.count("const writeResult = await handle.write(") == 1
    assert create_once.count("const remaining = bytes.length - writeOffset;") == 1
    assert (
        "const writeResult = await handle.write(\n"
        "        bytes,\n"
        "        writeOffset,\n"
        "        remaining,\n"
        "        writeOffset,\n"
        "      );"
    ) in create_once
    assert (
        "if (\n"
        "        !Number.isSafeInteger(writeResult.bytesWritten) ||\n"
        "        writeResult.bytesWritten <= 0 ||\n"
        "        writeResult.bytesWritten > remaining\n"
        "      ) {"
    ) in create_once
    assert create_once.count("writeOffset += writeResult.bytesWritten;") == 1

    repair = _source_slice(
        source,
        "async function restoreOwnedPendingBytes(",
        "async function recoverFailedCanonicalPublication(",
    )
    repair_tokens = (
        "while (writeOffset < bytes.length) {",
        "repair write before",
        "const remaining = bytes.length - writeOffset;",
        "const writeResult = await handle.write(",
        "repair write after",
        "!Number.isSafeInteger(writeResult.bytesWritten)",
        "writeResult.bytesWritten <= 0",
        "writeResult.bytesWritten > remaining",
        "writeOffset += writeResult.bytesWritten;",
    )
    repair_positions = [repair.index(token) for token in repair_tokens]
    assert repair_positions == sorted(repair_positions)
    assert repair.count("const writeResult = await handle.write(") == 1
    assert repair.count("const remaining = bytes.length - writeOffset;") == 1
    assert (
        "const writeResult = await handle.write(\n"
        "        bytes,\n"
        "        writeOffset,\n"
        "        remaining,\n"
        "        writeOffset,\n"
        "      );"
    ) in repair
    assert (
        "if (\n"
        "        !Number.isSafeInteger(writeResult.bytesWritten) ||\n"
        "        writeResult.bytesWritten <= 0 ||\n"
        "        writeResult.bytesWritten > remaining\n"
        "      ) {"
    ) in repair
    assert repair.count("writeOffset += writeResult.bytesWritten;") == 1

    capture = _source_slice(
        source,
        "async function consumeCapture(",
        "async function readFinalIdentity(",
    )
    capture_tokens = (
        "while (chunkOffset < chunk.length) {",
        "capture partial write immediately before",
        "const remaining = chunk.length - chunkOffset;",
        "const writeResult = await destination.write(",
        "capture partial write immediately after",
        "!Number.isSafeInteger(writeResult.bytesWritten)",
        "writeResult.bytesWritten <= 0",
        "writeResult.bytesWritten > remaining",
        "chunkOffset += writeResult.bytesWritten;",
        "bytes += writeResult.bytesWritten;",
    )
    capture_positions = [capture.index(token) for token in capture_tokens]
    assert capture_positions == sorted(capture_positions)
    assert capture.count("const writeResult = await destination.write(") == 1
    assert capture.count("const remaining = chunk.length - chunkOffset;") == 1
    assert (
        "const writeResult = await destination.write(\n"
        "          chunk,\n"
        "          chunkOffset,\n"
        "          remaining,\n"
        "          bytes,\n"
        "        );"
    ) in capture
    assert (
        "if (\n"
        "          !Number.isSafeInteger(writeResult.bytesWritten) ||\n"
        "          writeResult.bytesWritten <= 0 ||\n"
        "          writeResult.bytesWritten > remaining\n"
        "        ) {"
    ) in capture
    assert capture.count("chunkOffset += writeResult.bytesWritten;") == 1
    assert capture.count("bytes += writeResult.bytesWritten;") == 1
    for identity_check in (
        "stat.dev !== initial.dev",
        "stat.ino !== initial.ino",
        "stat.nlink !== initial.nlink",
        "final.dev !== initial.dev",
        "final.ino !== initial.ino",
        "final.nlink !== 1",
        'sha256: sha256(readback, deadline, "capture final hash")',
    ):
        assert identity_check in capture

    completion = _source_slice(
        source,
        "const complete =",
        "assertDeadline(\n    terminalPublicationDeadline,",
    )
    for comparison in (
        "stdout.size === stdoutResult.bytes",
        "stdout.dev === stdoutResult.dev",
        "stdout.ino === stdoutResult.ino",
        "stdout.nlink === stdoutResult.nlink",
        "stdout.sha256 === stdoutResult.sha256",
        "stderr.size === stderrResult.bytes",
        "stderr.dev === stderrResult.dev",
        "stderr.ino === stderrResult.ino",
        "stderr.nlink === stderrResult.nlink",
        "stderr.sha256 === stderrResult.sha256",
    ):
        assert comparison in completion


def test_entry_validates_exactly_four_durable_executor_artifacts() -> None:
    source = _source(ENTRY)
    assert _normalize_powershell_code(source).count(
        _normalize_powershell_code("[void] (Assert-ExecutorResultArtifact")
    ) == 4
    artifact_calls = _powershell_call_blocks(
        source, "[void] (Assert-ExecutorResultArtifact"
    )
    assert artifact_calls == [
        "[void] (Assert-ExecutorResultArtifact -Result $RawResult "
        "-ExpectedFinalPath ([string] $Plan.raw_verification_result_path) "
        "-ExpectedPendingPath ([string] $Plan.raw_verification_result_pending_path) "
        "-ArtifactKind 'RAW' -ExpectedStatus 'EXPECTED_NON_PE_REFUSAL' "
        "-ExpectedRefusal $true -ExpectedPayloadIdentities $SourcePayloadIdentities "
        "-ExpectedSourcePath $SourceEnvelopePath "
        "-ExpectedSourceByteCount ([int64] $Plan.source_envelope_byte_count) "
        "-ExpectedSourceSha256 ([string] $Plan.source_envelope_sha256) "
        "-Label 'inert raw verifier result')",
        "[void] (Assert-ExecutorResultArtifact -Result $PublicationResult "
        "-ExpectedFinalPath ([string] $Plan.publication_manifest_path) "
        "-ExpectedPendingPath ([string] $Plan.publication_manifest_pending_path) "
        "-ArtifactKind 'PUBLICATION' -ExpectedStatus 'INERT_PUBLICATION_PROVED' "
        "-ExpectedRefusal $false -ExpectedPayloadIdentities $SourcePayloadIdentities "
        "-ExpectedSourcePath $SourceEnvelopePath "
        "-ExpectedSourceByteCount ([int64] $Plan.source_envelope_byte_count) "
        "-ExpectedSourceSha256 ([string] $Plan.source_envelope_sha256) "
        "-ExpectedPublicationOutputs $ExpectedPublicationOutputs "
        "-Label 'inert publisher result')",
        "[void] (Assert-ExecutorResultArtifact -Result $RawResult "
        "-ExpectedFinalPath ([string] $Plan.raw_verification_result_path) "
        "-ExpectedPendingPath ([string] $Plan.raw_verification_result_pending_path) "
        "-ArtifactKind 'RAW' "
        "-ExpectedStatus 'SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE' "
        "-ExpectedRefusal $false -ExpectedPayloadIdentities $SourcePayloadIdentities "
        "-ExpectedSourcePath $SourceEnvelopePath "
        "-ExpectedSourceByteCount ([int64] $Plan.source_envelope_byte_count) "
        "-ExpectedSourceSha256 ([string] $Plan.source_envelope_sha256) "
        "-Label 'raw verifier result')",
        "[void] (Assert-ExecutorResultArtifact -Result $PublicationResult "
        "-ExpectedFinalPath ([string] $Plan.publication_manifest_path) "
        "-ExpectedPendingPath ([string] $Plan.publication_manifest_pending_path) "
        "-ArtifactKind 'PUBLICATION' "
        "-ExpectedStatus 'CANONICAL_BYTE_IDENTICAL_PUBLICATION_COMPLETE' "
        "-ExpectedRefusal $false -ExpectedPayloadIdentities $SourcePayloadIdentities "
        "-ExpectedSourcePath $SourceEnvelopePath "
        "-ExpectedSourceByteCount ([int64] $Plan.source_envelope_byte_count) "
        "-ExpectedSourceSha256 ([string] $Plan.source_envelope_sha256) "
        "-ExpectedPublicationOutputs $ExpectedPublicationOutputs "
        "-Label 'canonical publisher result')",
    ]

    validator = _top_level_function_block(source, "Assert-ExecutorResultArtifact")
    ordered_tokens = (
        "PENDING_BEFORE_READBACK",
        "$FinalBytes = Read-BoundedDirectFile",
        "PENDING_AFTER_READBACK",
        "$DurableRecord = ConvertFrom-MrieSourceCanonicalJson",
        "EXECUTOR_DURABLE_RAW_BINDING",
        "EXECUTOR_DURABLE_PAYLOAD_CROSSBIND",
        "EXECUTOR_DURABLE_PUBLICATION_BINDING",
        "EXECUTOR_DURABLE_OUTPUT_CROSSBIND",
        "RESULT_BINDING_AFTER",
    )
    positions = [validator.index(token) for token in ordered_tokens]
    assert positions == sorted(positions)
    assert (
        "(ConvertTo-CanonicalJsonString -Value "
        "$DurableRecord.payload_identities) -cne"
    ) in validator
    assert (
        "(ConvertTo-CanonicalJsonString -Value "
        "$Result.payload_identities)"
    ) in validator
    assert "(ConvertTo-CanonicalJsonString -Value $DurableRecord.outputs) -cne" in (
        validator
    )
    assert "(ConvertTo-CanonicalJsonString -Value $Result.publication_outputs)" in (
        validator
    )

    output_validator = _top_level_function_block(
        source, "Assert-ExactPublicationOutputs"
    )
    assert "$Items.Count -ne 3 -or $Expected.Count -ne 3" in output_validator
    assert (
        "'byte_count', 'name', 'path', 'sha256'" in output_validator
    )
    for field in ("byte_count", "name", "path", "sha256"):
        assert f"$Identity.{field}" in output_validator

    publication_starts = list(
        re.finditer(
            re.escape("$ExpectedPublicationOutputs = @("),
            source,
            re.IGNORECASE,
        )
    )
    assert len(publication_starts) == 2
    expected_names = [
        "phase3d_cpython_native_metadata_helper.cs",
        "phase3d_cpython_native_metadata_helper_build_provenance.json",
        "phase3d_cpython_native_metadata_helper.dll",
    ]
    for publication_start in publication_starts:
        section = source[publication_start.end() :]
        publisher_plan = re.search(
            re.escape("$PublisherPlan = [ordered] @"),
            section,
            re.IGNORECASE,
        )
        assert publisher_plan is not None
        block = section[: publisher_plan.start()]
        records = re.findall(
            r"\[ordered\]\s*@\{(.*?)\n\s*\}",
            block,
            re.IGNORECASE | re.DOTALL,
        )
        assert len(records) == 3
        observed_names = []
        for record in records:
            name_match = re.search(r"name\s*=\s*'([^']+)'", record)
            assert name_match is not None
            observed_names.append(name_match.group(1))
        assert observed_names == expected_names
        for record in records:
            assert re.findall(r"(?m)^\s*(\w+)\s*=", record) == [
                "byte_count",
                "name",
                "path",
                "sha256",
            ]


def test_cleanup_contracts_preserve_primary_and_attempt_every_resource() -> None:
    entry = _source(ENTRY)
    transport = _source(TRANSPORT)
    verifier = _source(VERIFIER)
    publisher = _source(PUBLISHER)

    entry_dispose = _top_level_function_block(
        entry, "Close-SourceToolchainDisposable"
    )
    assert len(re.findall(r"\.dispose\s*\(", entry, re.IGNORECASE)) == 1
    assert re.search(r"\.close\s*\(", entry, re.IGNORECASE) is None
    _assert_tokens_in_order(
        entry_dispose,
        (
            "$FirstFailure = $null",
            "${Stage}_DISPOSE_BEFORE",
            "$FirstFailure = $_.Exception",
            "$Disposable.Dispose()",
            "${Stage}_DISPOSE_AFTER",
            "if (-not $PreservePrimary -and $null -ne $FirstFailure)",
            "throw $FirstFailure",
        ),
    )
    assert (
        "try {\n"
        "        Assert-SourceToolchainDeadline `\n"
        "            -DeadlineMilliseconds $DeadlineMilliseconds `\n"
        '            -Stage "${Stage}_DISPOSE_BEFORE"\n'
        "    }\n"
        "    catch {\n"
        "        $FirstFailure = $_.Exception\n"
        "    }\n"
        "    try {\n"
        "        $Disposable.Dispose()\n"
        "    }\n"
        "    catch {\n"
        "        if ($null -eq $FirstFailure) {\n"
        "            $FirstFailure = $_.Exception\n"
        "        }\n"
        "    }\n"
        "    try {\n"
        "        Assert-SourceToolchainDeadline `\n"
        "            -DeadlineMilliseconds $DeadlineMilliseconds `\n"
        '            -Stage "${Stage}_DISPOSE_AFTER"\n'
        "    }\n"
        "    catch {\n"
        "        if ($null -eq $FirstFailure) {\n"
        "            $FirstFailure = $_.Exception\n"
        "        }\n"
        "    }"
    ) in entry_dispose
    assert re.search(
        r"\b(?:return|break|continue|exit)\b|"
        r"\[environment\]\s*::\s*exit\s*\(|"
        r"\$host\s*\.\s*setshouldexit\s*\(",
        entry_dispose,
        re.IGNORECASE,
    ) is None
    assert _normalize_powershell_code(entry_dispose).count(
        "if($null-eq$firstfailure)"
    ) == 2
    assert len(re.findall(r"\bthrow\b", entry_dispose, re.IGNORECASE)) == 1
    entry_dispose_control_inventory = _powershell_cleanup_control_inventory(
        entry_dispose
    )
    assert entry_dispose_control_inventory == [
        "$disposable.dispose()",
        "throw $firstfailure",
    ]
    assert (
        "if (-not $PreservePrimary -and $null -ne $FirstFailure) {\n"
        "        throw $FirstFailure\n"
        "    }"
    ) in entry_dispose
    entry_leases = _top_level_function_block(
        entry, "Close-SourceToolchainExecutorLeases"
    )
    normalized_entry_leases = _normalize_powershell_code(entry_leases)
    assert normalized_entry_leases.count("close-sourcetoolchaindisposable") == 2
    assert normalized_entry_leases.count(
        _normalize_powershell_code("-PreservePrimary:$PreservePrimary")
    ) == 2
    assert normalized_entry_leases.count("if($null-eq$firstfailure)") == 2
    assert re.search(
        r"\b(?:return|break|continue|exit)\b|"
        r"\[environment\]\s*::\s*exit\s*\(|"
        r"\$host\s*\.\s*setshouldexit\s*\(",
        entry_leases,
        re.IGNORECASE,
    ) is None
    assert len(re.findall(r"\bthrow\b", entry_leases, re.IGNORECASE)) == 1
    entry_lease_control_inventory = _powershell_cleanup_control_inventory(entry_leases)
    assert entry_lease_control_inventory == ["throw $firstfailure"]
    assert (
        "if (-not $PreservePrimary -and $null -ne $FirstFailure) {\n"
        "        throw $FirstFailure\n"
        "    }"
    ) in entry_leases
    for exact_entry_lease_cleanup in (
        (
            "    if ($null -ne $VerifierLease -and $null -ne "
            "$VerifierLease.stream) {\n"
            "        try {\n"
            "            Close-SourceToolchainDisposable `\n"
            "                -Disposable $VerifierLease.stream `\n"
            "                -DeadlineMilliseconds $DeadlineMilliseconds `\n"
            "                -Stage 'VERIFIER_LEASE_STREAM' `\n"
            "                -PreservePrimary:$PreservePrimary\n"
            "        }\n"
            "        catch {\n"
            "            if ($null -eq $FirstFailure) {\n"
            "                $FirstFailure = $_.Exception\n"
            "            }\n"
            "        }\n"
            "    }"
        ),
        (
            "    if ($null -ne $PublisherLease -and $null -ne "
            "$PublisherLease.stream) {\n"
            "        try {\n"
            "            Close-SourceToolchainDisposable `\n"
            "                -Disposable $PublisherLease.stream `\n"
            "                -DeadlineMilliseconds $DeadlineMilliseconds `\n"
            "                -Stage 'PUBLISHER_LEASE_STREAM' `\n"
            "                -PreservePrimary:$PreservePrimary\n"
            "        }\n"
            "        catch {\n"
            "            if ($null -eq $FirstFailure) {\n"
            "                $FirstFailure = $_.Exception\n"
            "            }\n"
            "        }\n"
            "    }"
        ),
    ):
        assert _normalize_powershell_code(entry_leases).count(
            _normalize_powershell_code(exact_entry_lease_cleanup)
        ) == 1
    assert _powershell_call_blocks(
        entry, "Close-SourceToolchainDisposable `"
    ) == [
        "Close-SourceToolchainDisposable -Disposable $VerifierLease.stream "
        "-DeadlineMilliseconds $DeadlineMilliseconds "
        "-Stage 'VERIFIER_LEASE_STREAM' -PreservePrimary:$PreservePrimary",
        "Close-SourceToolchainDisposable -Disposable $PublisherLease.stream "
        "-DeadlineMilliseconds $DeadlineMilliseconds "
        "-Stage 'PUBLISHER_LEASE_STREAM' -PreservePrimary:$PreservePrimary",
        "Close-SourceToolchainDisposable -Disposable $Algorithm "
        "-DeadlineMilliseconds $DeadlineMilliseconds "
        '-Stage "${Stage}_ALGORITHM" '
        "-PreservePrimary:$AlgorithmPrimaryFailure",
        "Close-SourceToolchainDisposable -Disposable $Stream "
        "-DeadlineMilliseconds $DeadlineMilliseconds "
        '-Stage "${Label}_STREAM" -PreservePrimary:$StreamPrimaryFailure',
        "Close-SourceToolchainDisposable -Disposable $Stream "
        "-DeadlineMilliseconds $DeadlineMilliseconds "
        '-Stage "${Role}_LEASE_STREAM" -PreservePrimary',
        "Close-SourceToolchainDisposable -Disposable $Stream "
        "-DeadlineMilliseconds $PublicationDeadlineMilliseconds "
        '-Stage "${Label}_STAGED_STREAM" '
        "-PreservePrimary:$StreamPrimaryFailure",
    ]
    assert _powershell_call_blocks(
        entry, "Close-SourceToolchainExecutorLeases `"
    ) == [
        "Close-SourceToolchainExecutorLeases -VerifierLease $VerifierLease "
        "-PublisherLease $PublisherLease "
        "-DeadlineMilliseconds $script:EntryOperationDeadlineMilliseconds",
        "Close-SourceToolchainExecutorLeases -VerifierLease $VerifierLease "
        "-PublisherLease $PublisherLease "
        "-DeadlineMilliseconds $script:EntryOperationDeadlineMilliseconds "
        "-PreservePrimary",
    ]
    normalized_entry = _normalize_powershell_code(entry)
    assert normalized_entry.count("close-sourcetoolchaindisposable") == 7
    assert normalized_entry.count("close-sourcetoolchainexecutorleases") == 3
    assert normalized_entry.count("[system.io.filestream]::new(") == 3
    assert normalized_entry.count(
        "[system.security.cryptography.sha256]::create()"
    ) == 1
    _assert_tokens_in_order(
        entry_leases,
        (
            "$FirstFailure = $null",
            "$VerifierLease.stream",
            "$FirstFailure = $_.Exception",
            "$PublisherLease.stream",
            "if (-not $PreservePrimary -and $null -ne $FirstFailure)",
        ),
    )
    success_preterminal = _source_slice(
        entry,
        "Assert-EntryWorkDeadline -Stage 'after executor return'",
        "$Terminal = [ordered] @{",
    )
    _assert_tokens_in_order(
        success_preterminal,
        (
            "Close-SourceToolchainExecutorLeases",
            "-VerifierLease $VerifierLease",
            "-PublisherLease $PublisherLease",
            "$VerifierLease = $null",
            "$PublisherLease = $null",
            "if ($null -ne $LeaseCloseFailure)",
            "throw $LeaseCloseFailure",
        ),
    )
    entry_failure_cleanup = _source_slice(
        entry,
        "catch {\n    $Failure = $_.Exception",
        "if ($null -ne $EntryTerminalPath -and -not $EntryTerminalPublished)",
    )
    assert _normalize_powershell_code(entry_failure_cleanup).count(
        "close-sourcetoolchainexecutorleases"
    ) == 1
    assert "-PreservePrimary" in entry_failure_cleanup
    assert "$VerifierLease = $null" in entry_failure_cleanup
    assert "$PublisherLease = $null" in entry_failure_cleanup
    for function_name, acquisition in (
        ("Get-UpperSha256", "$Algorithm = [System.Security.Cryptography.SHA256]::Create()"),
        ("Read-BoundedDirectFile", "$Stream = [System.IO.FileStream]::new("),
        ("Open-RetainedExecutorLease", "$Stream = [System.IO.FileStream]::new("),
    ):
        block = _top_level_function_block(entry, function_name)
        if "FileStream]::new(" in acquisition:
            _assert_parenthesized_assignment_followed_by_try(block, acquisition)
        else:
            assert _normalize_powershell_code(block).count(
                _normalize_powershell_code(acquisition + "\n    try {")
            ) == 1
    staged_writer = _top_level_function_block(
        entry, "Write-StagedAtomicCreateOnceRecord"
    )
    assert (
        "        try {\n"
        "            $Stream = [System.IO.FileStream]::new("
    ) in staged_writer
    top_level_exit_lines = [
        line.strip().casefold()
        for line in entry.splitlines()
        if re.search(r"(?i)^\s*exit\b", line)
    ]
    assert top_level_exit_lines == ["exit $exitcode"]
    assert entry.rstrip().casefold().endswith("exit $exitcode")
    for powershell_surface in (entry, verifier, publisher):
        assert re.search(
            r"\[environment\]\s*::\s*exit\s*\(|"
            r"\$host\s*\.\s*setshouldexit\s*\(",
            powershell_surface,
            re.IGNORECASE,
        ) is None
    for no_exit_surface in (verifier, publisher):
        assert re.search(r"(?im)^\s*exit\b", no_exit_surface) is None

    transport_close = _source_slice(
        transport,
        "async function closeFileHandleWithDeadline(",
        "async function closeFileHandlesWithDeadline(",
    )
    assert transport.count(".close()") == 1
    _assert_tokens_in_order(
        transport_close,
        (
            "let firstFailure = null;",
            "close immediately before",
            "firstFailure = error;",
            "await handle.close();",
            "close immediately after",
            "if (!preservePrimary && firstFailure !== null) throw firstFailure;",
        ),
    )
    assert (
        "try {\n"
        "    assertDeadline(deadline, `${label} close immediately before`);\n"
        "  } catch (error) {\n"
        "    firstFailure = error;\n"
        "  }\n"
        "  try {\n"
        "    await handle.close();\n"
        "  } catch (error) {\n"
        "    if (firstFailure === null) firstFailure = error;\n"
        "  }\n"
        "  try {\n"
        "    assertDeadline(deadline, `${label} close immediately after`);\n"
        "  } catch (error) {\n"
        "    if (firstFailure === null) firstFailure = error;\n"
        "  }"
    ) in transport_close
    assert _javascript_cleanup_control_inventory(transport_close) == [
        "if (!preservePrimary && firstFailure !== null) throw firstFailure;"
    ]
    assert transport_close.count(
        "if (firstFailure === null) firstFailure = error;"
    ) == 2
    assert transport_close.count("throw") == 1
    assert (
        "if (!preservePrimary && firstFailure !== null) throw firstFailure;"
    ) in transport_close
    transport_multi_close = _source_slice(
        transport,
        "async function closeFileHandlesWithDeadline(",
        "function destroyStreamWithDeadline(",
    )
    _assert_tokens_in_order(
        transport_multi_close,
        (
            "let firstFailure = null;",
            "for (const entry of entries)",
            "await closeFileHandleWithDeadline(",
            "if (firstFailure === null) firstFailure = error;",
            "if (!preservePrimary && firstFailure !== null) throw firstFailure;",
        ),
    )
    assert (
        "entry.handle,\n"
        "        deadline,\n"
        "        entry.label,\n"
        "        preservePrimary,"
    ) in transport_multi_close
    assert transport_multi_close.count(
        "if (firstFailure === null) firstFailure = error;"
    ) == 1
    assert _javascript_cleanup_control_inventory(transport_multi_close) == [
        "if (entry.handle === null || entry.handle === undefined) continue;",
        "if (!preservePrimary && firstFailure !== null) throw firstFailure;",
    ]
    assert len(re.findall(r"\bcontinue\b", transport_multi_close)) == 1
    assert (
        "if (entry.handle === null || entry.handle === undefined) continue;"
    ) in transport_multi_close
    assert transport_multi_close.count("throw") == 1
    assert (
        "  for (const entry of entries) {\n"
        "    if (entry.handle === null || entry.handle === undefined) continue;\n"
        "    try {\n"
        "      await closeFileHandleWithDeadline(\n"
        "        entry.handle,\n"
        "        deadline,\n"
        "        entry.label,\n"
        "        preservePrimary,\n"
        "      );\n"
        "    } catch (error) {\n"
        "      if (firstFailure === null) firstFailure = error;\n"
        "    }\n"
        "  }"
    ) in transport_multi_close
    destroy_one = _source_slice(
        transport,
        "function destroyStreamWithDeadline(",
        "function destroyStreamsWithDeadline(",
    )
    _assert_tokens_in_order(
        destroy_one,
        (
            "let firstFailure = null;",
            "destroy immediately before",
            "firstFailure = error;",
            "stream.destroy();",
            "destroy immediately after",
            "if (!preservePrimary && firstFailure !== null) throw firstFailure;",
        ),
    )
    assert (
        "try {\n"
        "    assertDeadline(deadline, `${label} destroy immediately before`);\n"
        "  } catch (error) {\n"
        "    firstFailure = error;\n"
        "  }\n"
        "  try {\n"
        "    stream.destroy();\n"
        "  } catch (error) {\n"
        "    if (firstFailure === null) firstFailure = error;\n"
        "  }\n"
        "  try {\n"
        "    assertDeadline(deadline, `${label} destroy immediately after`);\n"
        "  } catch (error) {\n"
        "    if (firstFailure === null) firstFailure = error;\n"
        "  }"
    ) in destroy_one
    assert _javascript_cleanup_control_inventory(destroy_one) == [
        "if (!preservePrimary && firstFailure !== null) throw firstFailure;"
    ]
    assert destroy_one.count(
        "if (firstFailure === null) firstFailure = error;"
    ) == 2
    assert destroy_one.count("throw") == 1
    assert (
        "if (!preservePrimary && firstFailure !== null) throw firstFailure;"
    ) in destroy_one
    destroy_many = _source_slice(
        transport,
        "function destroyStreamsWithDeadline(",
        "function requireExactKeys(",
    )
    assert transport.count(".destroy()") == 1
    _assert_tokens_in_order(
        destroy_many,
        (
            "let firstFailure = null;",
            "for (const entry of entries)",
            "destroyStreamWithDeadline(",
            "if (firstFailure === null) firstFailure = error;",
            "if (!preservePrimary && firstFailure !== null) throw firstFailure;",
        ),
    )
    assert (
        "entry.stream,\n"
        "        deadline,\n"
        "        entry.label,\n"
        "        preservePrimary,"
    ) in destroy_many
    assert destroy_many.count(
        "if (firstFailure === null) firstFailure = error;"
    ) == 1
    assert _javascript_cleanup_control_inventory(destroy_many) == [
        "if (entry.stream === null || entry.stream === undefined) continue;",
        "if (!preservePrimary && firstFailure !== null) throw firstFailure;",
    ]
    assert len(re.findall(r"\bcontinue\b", destroy_many)) == 1
    assert (
        "if (entry.stream === null || entry.stream === undefined) continue;"
    ) in destroy_many
    assert destroy_many.count("throw") == 1
    assert (
        "  for (const entry of entries) {\n"
        "    if (entry.stream === null || entry.stream === undefined) continue;\n"
        "    try {\n"
        "      destroyStreamWithDeadline(\n"
        "        entry.stream,\n"
        "        deadline,\n"
        "        entry.label,\n"
        "        preservePrimary,\n"
        "      );\n"
        "    } catch (error) {\n"
        "      if (firstFailure === null) firstFailure = error;\n"
        "    }\n"
        "  }"
    ) in destroy_many
    transport_cleanup = "\n".join(
        (transport_close, transport_multi_close, destroy_one, destroy_many)
    )
    assert re.search(r"\b(?:return|break)\b", transport_cleanup) is None
    assert re.search(
        r"\bprocess\s*\.\s*exit\s*\(", transport_cleanup, re.IGNORECASE
    ) is None
    assert len(re.findall(r"\bcontinue\b", transport_cleanup)) == 2
    assert [
        line.strip()
        for line in transport_cleanup.splitlines()
        if re.search(r"\bcontinue\b", line)
    ] == [
        "if (entry.handle === null || entry.handle === undefined) continue;",
        "if (entry.stream === null || entry.stream === undefined) continue;",
    ]
    assert transport.count("await closeFileHandleWithDeadline(") == 7
    for exact_close in (
        "await closeFileHandleWithDeadline(\n"
        "      handle,\n"
        "      deadline,\n"
        "      label,\n"
        "      primaryError !== null,\n"
        "    );",
        "await closeFileHandleWithDeadline(\n"
        "        handle,\n"
        "        recoveryDeadline,\n"
        "        `${label} staged`,\n"
        "        operationError !== null,\n"
        "      );",
        "await closeFileHandleWithDeadline(\n"
        "      handle,\n"
        "      recoveryDeadline,\n"
        "      `${label} repair`,\n"
        "      primaryError !== null,\n"
        "    );",
        "await closeFileHandleWithDeadline(\n"
        "      destination,\n"
        "      deadline,\n"
        '      "capture destination",\n'
        "      primaryError !== null,\n"
        "    );",
        "await closeFileHandleWithDeadline(\n"
        "        stderrHandle,\n"
        "        prespawnDeadline,\n"
        '        "stderr capture",\n'
        "        true,\n"
        "      );",
        "await closeFileHandleWithDeadline(\n"
        "      stdoutHandle,\n"
        "      prespawnDeadline,\n"
        '      "stdout capture",\n'
        "      true,\n"
        "    );",
    ):
        assert exact_close in transport
    exact_multi_close = (
        "await closeFileHandlesWithDeadline(\n"
        "      [\n"
        '        { handle: stdoutHandle, label: "stdout capture" },\n'
        '        { handle: stderrHandle, label: "stderr capture" },\n'
        "      ],\n"
        "      prespawnDeadline,\n"
        "      true,\n"
        "    );"
    )
    assert transport.count(exact_multi_close) == 2
    exact_destroy_many = (
        "destroyStreamsWithDeadline(\n"
        "      [\n"
        '        { stream: child.stdout, label: "stdout capture stream" },\n'
        '        { stream: child.stderr, label: "stderr capture stream" },\n'
        "      ],\n"
        "      terminalRecoveryDeadline,\n"
        "      true,\n"
        "    );"
    )
    assert transport.count(exact_destroy_many) == 2
    ambiguous_settlement = _source_slice(
        transport,
        "if (closeOutcome === null) {",
        "let captureDeadlineTimer;",
    )
    timeout_settlement = _source_slice(
        transport,
        "if (captureSettled === null) {",
        "const stdoutResult =",
    )
    for settlement, expected_error in (
        (ambiguous_settlement, "throw terminationError;"),
        (timeout_settlement, "throw captureError;"),
    ):
        _assert_tokens_in_order(
            settlement,
            (
                "destroyStreamsWithDeadline(",
                "{ stream: child.stdout, label: \"stdout capture stream\" }",
                "{ stream: child.stderr, label: \"stderr capture stream\" }",
                "terminalRecoveryDeadline",
                "true",
                "await Promise.allSettled([stdoutCapture, stderrCapture]);",
                expected_error,
            ),
        )
    for acquisition in (
        'const handle = await open(direct, "r");',
        'const handle = await open(direct, "wx+");',
        'const handle = await open(pendingPath, "r+");',
        'const stdoutHandle = await open(paths.stdout, "wx+");',
        'stderrHandle = await open(paths.stderr, "wx+");',
    ):
        acquisition_index = transport.index(acquisition)
        line_end = transport.index("\n", acquisition_index)
        assert transport[line_end + 1 :].lstrip().startswith("try {")

    raw_dispose = _top_level_function_block(verifier, "Close-MrieRawDisposable")
    assert len(re.findall(r"\.dispose\s*\(", verifier, re.IGNORECASE)) == 1
    assert re.search(r"\.close\s*\(", verifier, re.IGNORECASE) is None
    _assert_tokens_in_order(
        raw_dispose,
        (
            "$firstFailure = $null",
            "_DISPOSE_BEFORE",
            "$firstFailure = $_",
            "$Disposable.Dispose()",
            "_DISPOSE_AFTER",
            "if (-not $PreservePrimary -and $null -ne $firstFailure)",
        ),
    )
    assert (
        "try {\n"
        "        if ($UseActiveDeadline) { Assert-MrieRawActiveDeadline "
        '-Stage ($Stage + "_DISPOSE_BEFORE") }\n'
        "        else { Assert-MrieRawDeadline -MonotonicDeadlineTicks "
        '$MonotonicDeadlineTicks -Stage ($Stage + "_DISPOSE_BEFORE") }\n'
        "    }\n"
        "    catch { $firstFailure = $_ }\n"
        "    try { $Disposable.Dispose() }\n"
        "    catch { if ($null -eq $firstFailure) { $firstFailure = $_ } }\n"
        "    try {\n"
        "        if ($UseActiveDeadline) { Assert-MrieRawActiveDeadline "
        '-Stage ($Stage + "_DISPOSE_AFTER") }\n'
        "        else { Assert-MrieRawDeadline -MonotonicDeadlineTicks "
        '$MonotonicDeadlineTicks -Stage ($Stage + "_DISPOSE_AFTER") }\n'
        "    }\n"
        "    catch { if ($null -eq $firstFailure) { $firstFailure = $_ } }"
    ) in raw_dispose
    assert re.search(
        r"\b(?:return|break|continue|exit)\b|"
        r"\[environment\]\s*::\s*exit\s*\(|"
        r"\$host\s*\.\s*setshouldexit\s*\(",
        raw_dispose,
        re.IGNORECASE,
    ) is None
    assert _normalize_powershell_code(raw_dispose).count(
        "if($null-eq$firstfailure)"
    ) == 2
    assert len(re.findall(r"\bthrow\b", raw_dispose, re.IGNORECASE)) == 1
    raw_dispose_control_inventory = _powershell_cleanup_control_inventory(raw_dispose)
    assert raw_dispose_control_inventory == [
        "try { $disposable.dispose() }",
        "if (-not $preserveprimary -and $null -ne $firstfailure) "
        "{ throw $firstfailure }",
    ]
    assert (
        "if (-not $PreservePrimary -and $null -ne $firstFailure) { "
        "throw $firstFailure }"
    ) in raw_dispose
    normalized_verifier = _normalize_powershell_code(verifier)
    assert normalized_verifier.count("close-mrierawdisposable") == 6
    assert normalized_verifier.count("close-mrierawdisposable-disposable") == 5
    assert normalized_verifier.count(
        "[security.cryptography.sha256]::create()"
    ) == 2
    assert _powershell_call_blocks(
        verifier, "Close-MrieRawDisposable -Disposable"
    ) == [
        "Close-MrieRawDisposable -Disposable $algorithm "
        '-Stage "SHA256_ALGORITHM" -UseActiveDeadline '
        "-PreservePrimary:($null -ne $primaryError)",
        "Close-MrieRawDisposable -Disposable $algorithm "
        '-Stage ($Stage + "_ALGORITHM") '
        "-MonotonicDeadlineTicks $MonotonicDeadlineTicks "
        "-PreservePrimary:($null -ne $primaryError -or $null -ne $restoreError)",
        "Close-MrieRawDisposable -Disposable $stream "
        '-Stage "RESULT_PENDING_STREAM" '
        "-MonotonicDeadlineTicks $MonotonicDeadlineTicks "
        "-PreservePrimary:($null -ne $pendingPrimaryError)",
        "Close-MrieRawDisposable -Disposable $final "
        '-Stage "RESULT_FINAL_STREAM" '
        "-MonotonicDeadlineTicks $MonotonicDeadlineTicks "
        "-PreservePrimary:($null -ne $finalPrimaryError)",
        "Close-MrieRawDisposable -Disposable $sourceStream "
        '-Stage "SOURCE_STREAM" '
        "-MonotonicDeadlineTicks $MonotonicDeadlineTicks "
        "-PreservePrimary:($null -ne $sourcePrimaryError -or "
        "$null -ne $sourceCleanupError)",
    ]
    for exact_raw_close in (
        "Close-MrieRawDisposable -Disposable $stream "
        '-Stage "RESULT_PENDING_STREAM" '
        "-MonotonicDeadlineTicks $MonotonicDeadlineTicks "
        "-PreservePrimary:($null -ne $pendingPrimaryError)",
        "Close-MrieRawDisposable -Disposable $final "
        '-Stage "RESULT_FINAL_STREAM" '
        "-MonotonicDeadlineTicks $MonotonicDeadlineTicks "
        "-PreservePrimary:($null -ne $finalPrimaryError)",
        "Close-MrieRawDisposable -Disposable $sourceStream "
        '-Stage "SOURCE_STREAM" '
        "-MonotonicDeadlineTicks $MonotonicDeadlineTicks "
        "-PreservePrimary:($null -ne $sourcePrimaryError -or "
        "$null -ne $sourceCleanupError)",
    ):
        assert normalized_verifier.count(
            _normalize_powershell_code(exact_raw_close)
        ) == 1
    assert normalized_verifier.count(
        _normalize_powershell_code("if ($null -ne $algorithm)")
    ) == 2
    raw_byte_hash = _top_level_function_block(verifier, "Get-MrieRawSha256")
    _assert_tokens_in_order(
        raw_byte_hash,
        (
            "$algorithm = $null",
            "try {",
            "SHA256_ALGORITHM_CREATE_BEFORE",
            "$algorithm = [Security.Cryptography.SHA256]::Create()",
            "SHA256_ALGORITHM_CREATE_AFTER",
            "finally {",
            "if ($null -ne $algorithm)",
            "Close-MrieRawDisposable",
        ),
    )
    assert "-PreservePrimary:($null -ne $primaryError)" in raw_byte_hash
    raw_stream_hash = _top_level_function_block(
        verifier, "Get-MrieRawBoundedStreamSha256"
    )
    _assert_tokens_in_order(
        raw_stream_hash,
        (
            "$algorithm = $null",
            "try {",
            "_ALGORITHM_CREATE_BEFORE",
            "$algorithm = [Security.Cryptography.SHA256]::Create()",
            "_ALGORITHM_CREATE_AFTER",
            "finally {",
            "if ($null -ne $algorithm)",
            "Close-MrieRawDisposable",
        ),
    )
    assert (
        "-PreservePrimary:($null -ne $primaryError -or "
        "$null -ne $restoreError)"
    ) in raw_stream_hash
    assert normalized_verifier.count("[io.file]::open(") == 3
    for open_line in (
        "$stream = [IO.File]::Open($pending,",
        "$final = [IO.File]::Open($canonicalResult,",
        "$sourceStream = [IO.File]::Open($source,",
    ):
        open_matches = list(
            re.finditer(re.escape(open_line), verifier, re.IGNORECASE)
        )
        assert len(open_matches) == 1
        open_index = open_matches[0].start()
        line_end = verifier.index("\n", open_index)
        assert verifier[line_end + 1 :].lstrip().casefold().startswith("try {")
    raw_source_cleanup = _source_slice(
        verifier,
        "    catch { $sourcePrimaryError = $_ }\n    finally {",
        "    if ($null -ne $sourcePrimaryError) { throw $sourcePrimaryError }",
    )
    _assert_tokens_in_order(
        raw_source_cleanup,
        (
            "catch { $sourcePrimaryError = $_ }",
            "finally {",
            'foreach ($payload in @($envelope["payloads"]))',
            "[Array]::Clear([byte[]]$payload[\"bytes\"]",
            "catch { $sourceCleanupError = $_ }",
            "try { if ($null -ne $envelopeBytes) { "
            "[Array]::Clear($envelopeBytes, 0, $envelopeBytes.Length) } }",
            "catch { if ($null -eq $sourceCleanupError) { "
            "$sourceCleanupError = $_ } }",
            "if ($null -ne $sourceStream)",
            "Close-MrieRawDisposable -Disposable $sourceStream",
            "-PreservePrimary:($null -ne $sourcePrimaryError -or "
            "$null -ne $sourceCleanupError)",
            "if ($null -eq $sourcePrimaryError -and $null -ne $sourceCleanupError)",
        ),
    )
    assert re.search(
        r"\b(?:return|break|continue|exit)\b|"
        r"\[environment\]\s*::\s*exit\s*\(|"
        r"\$host\s*\.\s*setshouldexit\s*\(",
        raw_source_cleanup,
        re.IGNORECASE,
    ) is None
    assert (
        "        try {\n"
        "            if ($null -ne $envelope) {\n"
        "                foreach ($payload in @($envelope[\"payloads\"])) { "
        "if ($payload[\"bytes\"] -is [byte[]]) { "
        "[Array]::Clear([byte[]]$payload[\"bytes\"], 0, "
        "([byte[]]$payload[\"bytes\"]).Length) } }\n"
        "            }\n"
        "        }\n"
        "        catch { $sourceCleanupError = $_ }"
    ) in raw_source_cleanup
    assert (
        "        try { if ($null -ne $envelopeBytes) { "
        "[Array]::Clear($envelopeBytes, 0, $envelopeBytes.Length) } }\n"
        "        catch { if ($null -eq $sourceCleanupError) { "
        "$sourceCleanupError = $_ } }"
    ) in raw_source_cleanup
    assert len(
        re.findall(r"\bthrow\b", raw_source_cleanup, re.IGNORECASE)
    ) == 1
    raw_source_control_inventory = _powershell_cleanup_control_inventory(
        raw_source_cleanup
    )
    assert raw_source_control_inventory == [
        "if ($null -eq $sourceprimaryerror -and $null -ne "
        "$sourcecleanuperror) { throw $sourcecleanuperror }"
    ]
    assert (
        "if ($null -eq $sourcePrimaryError -and "
        "$null -ne $sourceCleanupError) { throw $sourceCleanupError }"
    ) in raw_source_cleanup

    publisher_dispose = _powershell_function_block(publisher, "Close-MrieDisposable")
    assert len(re.findall(r"\.dispose\s*\(", publisher, re.IGNORECASE)) == 1
    assert re.search(r"\.close\s*\(", publisher, re.IGNORECASE) is None
    _assert_tokens_in_order(
        publisher_dispose,
        (
            "$firstFailure = $null",
            "Assert-MriePublicationDeadline",
            "$firstFailure = $_.Exception",
            "$Disposable.Dispose()",
            "Assert-MriePublicationDeadline",
            "if (-not $PreservePrimary -and $null -ne $firstFailure)",
        ),
    )
    assert (
        "try {\n"
        "            Assert-MriePublicationDeadline\n"
        "        }\n"
        "        catch {\n"
        "            $firstFailure = $_.Exception\n"
        "        }\n"
        "        try {\n"
        "            $Disposable.Dispose()\n"
        "        }\n"
        "        catch {\n"
        "            if ($null -eq $firstFailure) {\n"
        "                $firstFailure = $_.Exception\n"
        "            }\n"
        "        }\n"
        "        try {\n"
        "            Assert-MriePublicationDeadline\n"
        "        }\n"
        "        catch {\n"
        "            if ($null -eq $firstFailure) {\n"
        "                $firstFailure = $_.Exception\n"
        "            }\n"
        "        }"
    ) in publisher_dispose
    assert re.search(
        r"\b(?:return|break|continue|exit)\b|"
        r"\[environment\]\s*::\s*exit\s*\(|"
        r"\$host\s*\.\s*setshouldexit\s*\(",
        publisher_dispose,
        re.IGNORECASE,
    ) is None
    assert _normalize_powershell_code(publisher_dispose).count(
        "if($null-eq$firstfailure)"
    ) == 2
    assert len(
        re.findall(r"\bthrow\b", publisher_dispose, re.IGNORECASE)
    ) == 1
    publisher_dispose_control_inventory = _powershell_cleanup_control_inventory(
        publisher_dispose
    )
    assert publisher_dispose_control_inventory == [
        "$disposable.dispose()",
        "throw $firstfailure",
    ]
    assert (
        "if (-not $PreservePrimary -and $null -ne $firstFailure) {\n"
        "            throw $firstFailure\n"
        "        }"
    ) in publisher_dispose
    publisher_lifecycle = publisher[
        publisher.index("$publisherPrimaryFailure = $false"):
    ]
    _assert_tokens_in_order(
        publisher_lifecycle,
        (
            "$publisherPrimaryFailure = $false",
            "    catch {\n"
            "        $publisherPrimaryFailure = $true\n"
            "        throw\n"
            "    }\n"
            "    finally {\n"
            "        $cleanupFailure = $null",
        ),
    )
    publisher_cleanup = publisher_lifecycle[
        publisher_lifecycle.index("$cleanupFailure = $null"):
    ]
    normalized_publisher_cleanup = _normalize_powershell_code(publisher_cleanup)
    assert normalized_publisher_cleanup.count(
        "if($null-eq$cleanupfailure)"
    ) == 6
    assert normalized_publisher_cleanup.count(
        "-preserveprimary:$publisherprimaryfailure"
    ) == 6
    assert re.search(
        r"\b(?:return|break|continue|exit)\b|"
        r"\[environment\]\s*::\s*exit\s*\(|"
        r"\$host\s*\.\s*setshouldexit\s*\(",
        publisher_cleanup,
        re.IGNORECASE,
    ) is None
    assert len(
        re.findall(r"\bthrow\b", publisher_cleanup, re.IGNORECASE)
    ) == 1
    publisher_cleanup_control_inventory = _powershell_cleanup_control_inventory(
        publisher_cleanup
    )
    assert publisher_cleanup_control_inventory == ["throw $cleanupfailure"]
    normalized_publisher = _normalize_powershell_code(publisher)
    assert normalized_publisher.count("close-mriedisposable") == 15
    assert normalized_publisher.count("close-mriedisposable-disposable") == 14
    assert normalized_publisher.count("[system.io.filestream]::new(") == 1
    assert normalized_publisher.count(
        "[system.security.cryptography.sha256]::create()"
    ) == 1
    assert normalized_publisher_cleanup.count("close-mriedisposable-disposable") == 6
    assert _powershell_call_blocks(
        publisher, "Close-MrieDisposable -Disposable"
    ) == [
        "Close-MrieDisposable -Disposable $opened -PreservePrimary",
        "Close-MrieDisposable -Disposable $sha "
        "-PreservePrimary:$shaPrimaryFailure",
        "Close-MrieDisposable -Disposable $stream -PreservePrimary",
        "Close-MrieDisposable -Disposable $stream -PreservePrimary",
        "Close-MrieDisposable -Disposable $pendingStream "
        "-PreservePrimary:$pendingPrimaryFailure",
        "Close-MrieDisposable -Disposable $finalStream -PreservePrimary",
        "Close-MrieDisposable -Disposable $createdStream -PreservePrimary",
    ]
    assert _powershell_call_blocks(publisher, "Close-MrieDisposable `") == [
        "Close-MrieDisposable -Disposable $manifest.stream "
        "-PreservePrimary:$manifestPrimaryFailure",
        "Close-MrieDisposable -Disposable $output.stream "
        "-PreservePrimary:$publisherPrimaryFailure",
        "Close-MrieDisposable -Disposable $sourceLease.stream "
        "-PreservePrimary:$publisherPrimaryFailure",
        "Close-MrieDisposable -Disposable $helperInputLease.stream "
        "-PreservePrimary:$publisherPrimaryFailure",
        "Close-MrieDisposable -Disposable $transportTerminalLease.stream "
        "-PreservePrimary:$publisherPrimaryFailure",
        "Close-MrieDisposable -Disposable $entryTerminalLease.stream "
        "-PreservePrimary:$publisherPrimaryFailure",
        "Close-MrieDisposable -Disposable $verificationLease.stream "
        "-PreservePrimary:$publisherPrimaryFailure",
    ]
    assert (
        "        foreach ($output in $retainedOutputs) {\n"
        "            if ($null -ne $output.stream) {\n"
        "                try {\n"
        "                    Close-MrieDisposable `\n"
        "                        -Disposable $output.stream `\n"
        "                        -PreservePrimary:$publisherPrimaryFailure\n"
        "                }\n"
        "                catch {\n"
        "                    if ($null -eq $cleanupFailure) {\n"
        "                        $cleanupFailure = $_.Exception\n"
        "                    }\n"
        "                }\n"
        "            }\n"
        "        }"
    ) in publisher_cleanup
    for retained_lease_name in (
        "sourceLease",
        "helperInputLease",
        "transportTerminalLease",
        "entryTerminalLease",
        "verificationLease",
    ):
        exact_retained_lease_cleanup = (
            f"        if ($null -ne ${retained_lease_name}) {{\n"
            "            try {\n"
            "                Close-MrieDisposable `\n"
            f"                    -Disposable ${retained_lease_name}.stream `\n"
            "                    -PreservePrimary:$publisherPrimaryFailure\n"
            "            }\n"
            "            catch {\n"
            "                if ($null -eq $cleanupFailure) {\n"
            "                    $cleanupFailure = $_.Exception\n"
            "                }\n"
            "            }\n"
            "        }"
        )
        assert normalized_publisher_cleanup.count(
            _normalize_powershell_code(exact_retained_lease_cleanup)
        ) == 1
    _assert_tokens_in_order(
        publisher_cleanup,
        (
            "foreach ($output in $retainedOutputs)",
            "-Disposable $output.stream",
            "if ($null -ne $sourceLease)",
            "-Disposable $sourceLease.stream",
            "if ($null -ne $helperInputLease)",
            "-Disposable $helperInputLease.stream",
            "if ($null -ne $transportTerminalLease)",
            "-Disposable $transportTerminalLease.stream",
            "if ($null -ne $entryTerminalLease)",
            "-Disposable $entryTerminalLease.stream",
            "if ($null -ne $verificationLease)",
            "-Disposable $verificationLease.stream",
            "if (-not $publisherPrimaryFailure -and $null -ne $cleanupFailure)",
            "throw $cleanupFailure",
        ),
    )
    publisher_open = _powershell_function_block(publisher, "Open-MrieFileStream")
    assert (
        "        try {\n"
        "            Assert-MriePublicationDeadline\n"
        "            $opened = [System.IO.FileStream]::new("
    ) in publisher_open
    publisher_hash = _powershell_function_block(
        publisher, "Get-MrieSha256HexFromBytes"
    )
    assert (
        "        try {\n"
        "            Assert-MriePublicationDeadline\n"
        "            $sha = [System.Security.Cryptography.SHA256]::Create()"
    ) in publisher_hash
    for function_name, call_token in (
        ("Open-MrieRetainedReadLease", "$stream = Open-MrieFileStream"),
        ("New-MrieCreateOnceOutput", "$stream = Open-MrieFileStream"),
        ("Publish-MrieTerminalManifest", "$pendingStream = Open-MrieFileStream"),
        ("Publish-MrieTerminalManifest", "$finalStream = Open-MrieFileStream"),
    ):
        _assert_powershell_call_followed_by_try(
            _powershell_function_block(publisher, function_name), call_token
        )


def test_raw_verifier_is_byte_level_and_never_loads_or_executes_payload() -> None:
    source = _source(VERIFIER)
    code = _powershell_semantic_code_view(source)
    required = (
        "Invoke-MrieHelperRawVerification",
        "mrie.phase3d.native_metadata_helper_raw_verification_result.v1",
        "EXPECTED_NON_PE_REFUSAL",
        "SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE",
        "FileMode]::Open",
        "FileAccess]::Read",
        "FileShare]::Read",
        "COMIMAGE_FLAGS_ILONLY",
        "ImplMap",
        "MethodDef",
        "TypeDef",
        "calli",
    )
    for token in required:
        assert token in source
    forbidden_semantic_surface = (
        r"\[\s*(?:system\.)?reflection\.assembly\s*\]\s*::\s*"
        r"(?:load|loadfrom|loadfile|unsafeloadfrom|loadmodule)\b|"
        r"\bassemblyloadcontext\b|\bappdomain\b|"
        r"\[\s*(?:system\.)?activator\s*\]\s*::|"
        r"\[\s*(?:system\.)?type\s*\]\s*::\s*gettype\b|"
        r"\.\s*(?:invoke|createdelegate)\s*\(|"
        r"\[\s*(?:system\.runtime\.interopservices\.)?marshal\s*\]\s*::\s*"
        r"(?:getdelegateforfunctionpointer|getfunctionpointerfordelegate)\b|"
        r"\b(?:nativelibrary|loadlibrary|getprocaddress)\b|"
        r"\b(?:scriptblock|powershell|runspace|runspacepool)\b|"
        r"\b(?:add-type|invoke-expression|iex|start-process|saps)\b|"
        r"\[\s*system\.diagnostics\.process\b|"
        r"\[\s*system\.net\.|\b(?:webclient|httpclient|socket|tcpclient|"
        r"udpclient|dns)\b|"
        r"\b(?:new-object\s+-comobject|wmi|wmiclass|managementobject|"
        r"registrykey)\b|"
        r"\bconvertfrom-json\b"
    )
    assert re.search(
        forbidden_semantic_surface,
        code,
        re.IGNORECASE | re.ASCII,
    ) is None
    get_type_calls = _powershell_code_matches(
        source, r"\$\w+\s*\.\s*gettype\s*\(\s*\)\s*\.\s*fullname\b"
    )
    assert [
        (source[match.start() : match.end()], match.start())
        for match in get_type_calls
    ] == [("$Value.GetType().FullName", 29398)]
    assert _powershell_code_owner_names(
        source, r"\$\w+\s*\.\s*gettype\s*\("
    ) == ["Add-MrieRawJsonValue"]


def test_raw_verifier_types_literals_and_managed_arrays_are_exact() -> None:
    source = _source(VERIFIER)
    signature_types = _top_level_function_block(source, "Read-MrieRawSignatureType")
    observed_primitives = {
        int(code, 16): name
        for code, name in re.findall(
            r"0x([0-9A-F]+)\s*=\s*\"([A-Z0-9]+)\"",
            signature_types,
            re.IGNORECASE,
        )
    }
    assert observed_primitives == {
        0x02: "BOOLEAN",
        0x03: "CHAR",
        0x04: "I1",
        0x05: "U1",
        0x06: "I2",
        0x07: "U2",
        0x08: "I4",
        0x09: "U4",
        0x0A: "I8",
        0x0B: "U8",
        0x0C: "R4",
        0x0D: "R8",
        0x0E: "STRING",
        0x18: "I",
        0x19: "U",
        0x1C: "OBJECT",
    }
    assert 'if ($element -eq 0x01) { return [ordered]@{ element = "VOID" } }' in (
        signature_types
    )
    assert '$element -eq 0x1D' in signature_types
    assert 'return [ordered]@{ element = "SZARRAY"; target = $inner }' in (
        signature_types
    )

    stack_types = _top_level_function_block(source, "ConvertTo-MrieRawStackTypeKey")
    stack_types_code = _powershell_code_view(stack_types)
    accepted_matches = list(
        re.finditer(
            r"\$element\s*-in\s*@\s*\(",
            stack_types_code,
            re.IGNORECASE | re.ASCII,
        )
    )
    assert len(accepted_matches) == 1
    accepted_opening = stack_types_code.rfind(
        "(", accepted_matches[0].start(), accepted_matches[0].end()
    )
    assert accepted_opening >= accepted_matches[0].start()
    assert _powershell_literal_array_values(
        stack_types,
        (
            accepted_opening,
            _powershell_delimited_end(stack_types_code, accepted_opening, "(", ")"),
        ),
        '"',
    ) == [
        "BOOLEAN",
        "CHAR",
        "I1",
        "U1",
        "I2",
        "U2",
        "I4",
        "U4",
        "I8",
        "U8",
        "I",
        "U",
        "VOID",
        "R4",
        "R8",
        "STRING",
        "OBJECT",
    ]

    typed_il = _top_level_function_block(source, "Assert-MrieRawTypedIlMethod")
    ldstr = _source_slice(
        typed_il,
        'elseif ($name -ceq "ldstr") {',
        "elseif ($name -match '^ldc",
    )
    assert "CANONICAL_LITERAL_OUTSIDE_PROBE_REFUSED" in ldstr
    assert "Get-MrieRawUserString" in ldstr
    assert '$NativeState["used_user_strings"].Add($literal)' in ldstr
    assert (
        '$stack.Add((New-MrieRawAbstractValue -Type "STRING" '
        '-Origin "CANONICAL_LITERAL"'
    ) in ldstr
    assert "ALL_MANAGED_ARRAY_ELEMENT_MUTATION_REFUSED" in typed_il
    assert "MANAGED_ARRAY_ARGUMENT_CONSUMER_REFUSED" in typed_il
    assert "MANAGED_ARRAY_RECEIVER_REFUSED" in typed_il


def test_raw_verifier_security_and_builder_state_are_path_local() -> None:
    source = _source(VERIFIER)
    typed_il = _top_level_function_block(source, "Assert-MrieRawTypedIlMethod")
    for equality_token in (
        '$name -cne "ceq"',
        "NATIVE_STATUS_EXACT_EQUALITY_REQUIRED",
        "REPEATED_FILE_ID_EXACT_EQUALITY_REQUIRED",
        '$comparisonIsEquality = $name -in @("beq", "beq.s")',
        '$comparisonIsInequality = $name -in @("bne.un", "bne.un.s")',
        "NATIVE_STATUS_DIRECT_BRANCH_EQUALITY_REFUSED",
        "REPEATED_FILE_ID_DIRECT_BRANCH_EQUALITY_REFUSED",
    ):
        assert equality_token in typed_il

    successor_tokens = (
        "$targetFacts = Copy-MrieRawSecurityFacts -Facts $securityFacts",
        "$targetMustRefuse = $mustRefuse",
        "$targetFacts.Add($securityBranchFact)",
        "$targetMustRefuse = $true",
        "$fallthroughFacts = Copy-MrieRawSecurityFacts -Facts $securityFacts",
        "$fallthroughMustRefuse = $mustRefuse",
        "$fallthroughFacts.Add($securityBranchFact)",
        "$fallthroughMustRefuse = $true",
    )
    successor_positions = [typed_il.index(token) for token in successor_tokens]
    assert successor_positions == sorted(successor_positions)

    state_key = _top_level_function_block(source, "Get-MrieRawTypedStateKey")
    for token in (
        '$parts.Add("R" + [string]$MustRefuse)',
        '$parts.Add("B:" + [string]$builderId',
        '$parts.Add("P:" + [string]$part)',
        '$parts.Add("O:" + [string][int64]$appendOffset)',
    ):
        assert token in state_key
    enqueue = _top_level_function_block(source, "Add-MrieRawTypedPendingState")
    assert (
        "Get-MrieRawTypedStateKey -Stack $Stack -Locals $Locals "
        "-SecurityFacts $factsCopy -MustRefuse $MustRefuse "
        "-Builders $buildersCopy"
    ) in enqueue
    _assert_tokens_in_order(
        enqueue,
        (
            'Assert-MrieRawActiveDeadline -Stage "TYPED_IL_STATE_ENQUEUE"',
            "$key = [string]$Offset",
            "$existingState = $StateByOffset.ContainsKey($key)",
            "if (-not $existingState -and $EnqueueCount.Value -ge "
            "$MaximumEnqueues)",
            "TYPED_IL_ENQUEUE_BOUND_REFUSED",
            "$factsCopy = Copy-MrieRawSecurityFacts",
            "$buildersCopy = Copy-MrieRawBuilderStates",
            "$stateKey = Get-MrieRawTypedStateKey",
            "if ($existingState)",
            'if ([string]$StateByOffset[$key]["state_key"] -cne $stateKey)',
            "TYPED_IL_JOIN_VALUE_OR_TYPE_MISMATCH",
            "return",
            "$state = [ordered]@{",
            "$StateByOffset[$key] = $state",
            "$Pending.Add([ordered]@{ offset = $Offset; state = $state })",
            "$EnqueueCount.Value += 1",
        ),
    )
    assert _normalize_powershell_code(enqueue).count("$enqueuecount.value+=1") == 1

    builder_copy = _top_level_function_block(source, "Copy-MrieRawBuilderStates")
    _assert_tokens_in_order(
        builder_copy,
        (
            "$Builders.Count -gt 1",
            "RESULT_BUILDER_CARDINALITY_REFUSED",
            "$copy = [ordered]@{}",
            "foreach ($builderId in $Builders.Keys)",
            '$record = $Builders[$builderId]',
            '$parts = [Collections.Generic.List[string]]::new(13)',
            'foreach ($part in $record["parts"]) { $parts.Add([string]$part) }',
            '$appendOffsets = [Collections.Generic.List[int64]]::new(13)',
            'foreach ($appendOffset in $record["append_offsets"]) { '
            '$appendOffsets.Add([int64]$appendOffset) }',
            "$copy.Add([string]$builderId",
            "append_offsets = $appendOffsets",
            'capacity = [int64]$record["capacity"]',
            "parts = $parts",
        ),
    )
    assert _normalize_powershell_code(builder_copy).count(
        "$copy.add([string]$builderid"
    ) == 1
    assert 'builders = $buildersCopy' in enqueue
    _assert_tokens_in_order(
        typed_il,
        (
            '$work = $pending[$pendingIndex]',
            '$builderStates = Copy-MrieRawBuilderStates '
            '-Builders $work["state"]["builders"]',
        ),
    )
    _assert_tokens_in_order(
        typed_il,
        (
            "$builderStates.Count -ne 0",
            "RESULT_BUILDER_CARDINALITY_REFUSED",
            '$builderId = "BUILDER:{0:X8}:{1}" -f $CallerToken, $offset',
            '-not $NativeState["result_builder_constructor_ids"].Contains($builderId) '
            "-and",
            '$NativeState["result_builder_constructor_ids"].Count -ge 1',
            "RESULT_BUILDER_GLOBAL_CARDINALITY_REFUSED",
            '$null = $NativeState["result_builder_constructor_ids"].Add($builderId)',
            "$builderStates.Contains($builderId)",
            "$builderStates.Add($builderId, [ordered]@{",
            "append_offsets = [Collections.Generic.List[int64]]::new(13)",
            "parts = [Collections.Generic.List[string]]::new(13)",
            '$stack.Add((New-MrieRawAbstractValue -Type $declaringType '
            '-Origin "RESULT_BUILDER"',
        ),
    )
    target_successor = (
        "Add-MrieRawTypedPendingState -StateByOffset $stateByOffset "
        "-Pending $pending -EnqueueCount ([ref]$enqueueCount) "
        "-MaximumEnqueues $maximumEnqueues -Offset ([int64]$targetValue) "
        "-Stack $stack.ToArray() -Locals $localValues "
        "-SecurityFacts $targetFacts -MustRefuse $targetMustRefuse "
        "-Builders $builderStates -LastCallOffset $lastCallOffset "
        "-NativePhase $targetNativePhase"
    )
    fallthrough_successor = (
        "Add-MrieRawTypedPendingState -StateByOffset $stateByOffset "
        "-Pending $pending -EnqueueCount ([ref]$enqueueCount) "
        "-MaximumEnqueues $maximumEnqueues -Offset $nextOffset "
        "-Stack $stack.ToArray() -Locals $localValues "
        "-SecurityFacts $fallthroughFacts -MustRefuse $fallthroughMustRefuse "
        "-Builders $builderStates -LastCallOffset $lastCallOffset "
        "-NativePhase $fallthroughNativePhase"
    )
    normalized_typed_il = _normalize_powershell_code(typed_il)
    assert normalized_typed_il.count(
        _normalize_powershell_code(target_successor)
    ) == 1
    assert normalized_typed_il.count(
        _normalize_powershell_code(fallthrough_successor)
    ) == 1
    assert normalized_typed_il.count("-builders$builderstates") == 2
    assert normalized_typed_il.count("add-mrierawtypedpendingstate-") == 3
    assert normalized_typed_il.count("$pendingindex+=1") == 1
    for exact_builder_mutation in (
        '$null=$nativestate["result_builder_constructor_ids"].add($builderid)',
        "$builderstates.add($builderid,[ordered]@{",
        '$builderrecord["parts"].add($partkey)',
        '$builderrecord["append_offsets"].add($offset)',
        '$nativestate["successful_builder_append_offsets"].add([int64]$appendoffset)',
    ):
        assert _powershell_structural_count(typed_il, exact_builder_mutation) == 1
    _assert_tokens_in_order(
        typed_il,
        (
            "$returnBuilderId = [string]$returnValue[\"identity\"]",
            "$builderStates.Count -ne 1 -or "
            "-not $builderStates.Contains($returnBuilderId)",
            "PROBE_RETURN_BUILDER_STATE_MISSING",
            "$returnBuilder = $builderStates[$returnBuilderId]",
            '$NativeState["successful_builder_count"] = '
            "[int64]$builderStates.Count",
            '$NativeState["successful_builder_id"] = $returnBuilderId',
        ),
    )
    native_summary = _top_level_function_block(
        source, "Assert-MrieRawTypedNativeSummary"
    )
    _assert_tokens_in_order(
        native_summary,
        (
            '[int64]$NativeState["successful_builder_count"] -ne 1',
            "EXACT_SINGLE_RESULT_BUILDER_NOT_PROVED",
            '$NativeState["result_builder_constructor_ids"].Count -ne 1',
            '-not $NativeState["result_builder_constructor_ids"].Contains('
            '[string]$NativeState["successful_builder_id"])',
            "EXACT_SINGLE_GLOBAL_RESULT_BUILDER_NOT_PROVED",
        ),
    )
    method_bodies = _top_level_function_block(source, "Read-MrieRawMethodBodies")
    _assert_tokens_in_order(
        method_bodies,
        (
            "normalization_offsets = [ordered]@{}",
            "probe_return_offsets = [Collections.Generic.List[int64]]::new()",
            "result_builder_constructor_ids = "
            "[Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)",
            "repeat_comparisons = "
            "[Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)",
            "successful_builder_count = [int64]0",
            'successful_builder_id = ""',
        ),
    )

    expected_parts_arrays = _powershell_assignment_array_spans(
        source, "expectedParts"
    )
    assert len(expected_parts_arrays) == 1
    assert _powershell_owner_name(
        _powershell_callable_spans(source), expected_parts_arrays[0][0]
    ) == "Assert-MrieRawTypedIlMethod"
    ps_newline = chr(96) + "n"
    assert _powershell_literal_array_values(
        source, expected_parts_arrays[0], '"'
    ) == [
        "LITERAL:alternate_short_name=",
        "LITERAL:ABSENT",
        f"LITERAL:{ps_newline}extended_attributes=",
        "LITERAL:ABSENT",
        f"LITERAL:{ps_newline}file_id_128=",
        "FILE_ID_128_HEX",
        f"LITERAL:{ps_newline}final_handle_path=",
        "HANDLE_PATH",
        f"LITERAL:{ps_newline}object_id=",
        "LITERAL:ABSENT",
        f"LITERAL:{ps_newline}volume_serial=",
        "VOLUME_SERIAL_HEX",
        f"LITERAL:{ps_newline}",
    ]
    assert "$appendCount -ne 13" in typed_il
    dominance = _top_level_function_block(source, "Assert-MrieRawProbeDominance")
    assert "$appendOffsets.Count -ne 13" in dominance
    assert "RESULT_BUILDER_APPEND_DOES_NOT_DOMINATE_PROBE_RETURN" in dominance


def test_raw_verifier_mapping_ranges_and_deadlines_fail_closed() -> None:
    source = _source(VERIFIER)
    rva = _top_level_function_block(source, "Convert-MrieRawRvaToOffset")
    rva_tokens = (
        '$Rva -lt [uint32]$Pe["size_of_headers"]',
        "RVA_HEADER_ALIAS_REFUSED",
        "$candidateEnd -le ($startRva + $rawReach)",
        "$matches.Count -ne 1",
        "RVA_UNMAPPED_OR_AMBIGUOUS",
    )
    rva_positions = [rva.index(token) for token in rva_tokens]
    assert rva_positions == sorted(rva_positions)

    ranges = _top_level_function_block(source, "Assert-MrieRawDirectoryRangesDisjoint")
    assert (
        '$offset -lt ([int64]$range["offset"] + [int64]$range["count"])'
    ) in ranges
    assert (
        '[int64]$range["offset"] -lt '
        '($offset + [int64]$directory["size"])'
    ) in ranges
    assert "OVERLAPPING_PE_DATA_DIRECTORIES" in ranges

    coded_null = (
        'if ([uint64]$value -ne 0) { Throw-MrieRawVerifierFault '
        '-Code "CODED_INDEX_NONCANONICAL_TAGGED_NULL_REFUSED"'
    )
    assert coded_null in source

    collection = _top_level_function_block(source, "Get-MrieRawCollectionArray")
    collection_source_lines, collection_code_lines = _powershell_source_and_code_lines(
        collection
    )
    to_array_indexes = [
        index
        for index, line in enumerate(collection_code_lines)
        if re.search(r"\.\s*toarray\s*\(", line, re.IGNORECASE | re.ASCII)
    ]
    assert len(to_array_indexes) == 1
    to_array_index = to_array_indexes[0]
    assert "_BEFORE" in collection_source_lines[to_array_index - 1]
    assert "_AFTER" in collection_source_lines[to_array_index + 1]

    source_lines, code_lines = _powershell_source_and_code_lines(source)
    to_array_lines = [
        source_line.strip().casefold()
        for source_line, code_line in zip(source_lines, code_lines, strict=True)
        if re.search(r"\.\s*toarray\s*\(", code_line, re.IGNORECASE | re.ASCII)
    ]
    assert to_array_lines == [
        "$array = $collection.toarray()",
        "[object[]]$rawordered = $sections.toarray()",
        "[object[]]$virtualordered = $sections.toarray()",
        "[object[]]$ordered = $streams.toarray()",
        'return ($declaringtype + "::" + $name + "|" + $dispatch + "|" + '
        '$returnkey + "(" + [string]::join(",", $parameterkeys.toarray()) + ")")',
        'return [string]::join("|", $parts.toarray())',
        'return [string]::join(";", $parts.toarray())',
        "add-mrierawtypedpendingstate -statebyoffset $statebyoffset -pending "
        "$pending -enqueuecount ([ref]$enqueuecount) -maximumenqueues "
        "$maximumenqueues -offset 0 -stack @() -locals $initiallocals.toarray() "
        "-securityfacts $initialsecurityfacts -mustrefuse $false -builders "
        "$initialbuilders -lastcalloffset ([int64]-1) -nativephase ([int64]0)",
        "add-mrierawtypedpendingstate -statebyoffset $statebyoffset -pending "
        "$pending -enqueuecount ([ref]$enqueuecount) -maximumenqueues "
        "$maximumenqueues -offset ([int64]$targetvalue) -stack $stack.toarray() "
        "-locals $localvalues -securityfacts $targetfacts -mustrefuse "
        "$targetmustrefuse -builders $builderstates -lastcalloffset "
        "$lastcalloffset -nativephase $targetnativephase",
        "add-mrierawtypedpendingstate -statebyoffset $statebyoffset -pending "
        "$pending -enqueuecount ([ref]$enqueuecount) -maximumenqueues "
        "$maximumenqueues -offset $nextoffset -stack $stack.toarray() -locals "
        "$localvalues -securityfacts $fallthroughfacts -mustrefuse "
        "$fallthroughmustrefuse -builders $builderstates -lastcalloffset "
        "$lastcalloffset -nativephase $fallthroughnativephase",
        "[string[]]$observedsorted = $observedkeys.toarray()",
        "[string[]]$expectedsorted = $expectedkeys.toarray()",
    ]
    assert _powershell_code_owner_names(source, r"\|\s*sort-object\b") == []
    assert _powershell_code_owner_names(source, r"\|\s*foreach-object\b") == []

    array_sort_indexes = [
        index
        for index, line in enumerate(code_lines)
        if re.search(
            r"\[\s*array\s*\]\s*::\s*sort\s*\(",
            line,
            re.IGNORECASE | re.ASCII,
        )
    ]
    assert [source_lines[index].strip().casefold() for index in array_sort_indexes] == [
        "[array]::sort($sortedpinvokemethodtokens)",
        "[array]::sort($allowedopcodenames, [stringcomparer]::ordinal)",
        "[array]::sort($observedopcodenames, [stringcomparer]::ordinal)",
        "[array]::sort($observedsorted, [stringcomparer]::ordinal)",
        "[array]::sort($expectedsorted, [stringcomparer]::ordinal)",
    ]
    assert _powershell_code_owner_names(
        source, r"\[\s*array\s*\]\s*::\s*sort\s*\("
    ) == [
        "Assert-MrieRawMetadataSemantics",
        "Read-MrieRawMethodBodies",
        "Read-MrieRawMethodBodies",
        "Assert-MrieRawCallGraph",
        "Assert-MrieRawCallGraph",
    ]
    for index in array_sort_indexes:
        assert "_SORT_BEFORE" in source_lines[index - 1]
        assert "_SORT_AFTER" in source_lines[index + 1]

    managed_sort_specs = (
        (
            "Read-MrieRawPeHeaders",
            "[object[]]$rawOrdered = $sections.ToArray()",
            'Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "SECTION_RAW_SORT_BEFORE"',
            '[int64]$candidateKey = $candidate["raw_offset"]',
            '[int64]$priorKey = $rawOrdered[$sortCursor]["raw_offset"]',
            "OVERLAPPING_SECTION_RAW_RANGES",
            "$rawOrdered[$sortCursor + 1] = $rawOrdered[$sortCursor]",
            "$rawOrdered[$sortCursor + 1] = $candidate",
            'Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "SECTION_RAW_SORT_AFTER"',
        ),
        (
            "Read-MrieRawPeHeaders",
            "[object[]]$virtualOrdered = $sections.ToArray()",
            'Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "SECTION_VIRTUAL_SORT_BEFORE"',
            '[int64]$candidateKey = $candidate["virtual_address"]',
            '[int64]$priorKey = $virtualOrdered[$sortCursor]["virtual_address"]',
            "OVERLAPPING_SECTION_VIRTUAL_RANGES",
            "$virtualOrdered[$sortCursor + 1] = $virtualOrdered[$sortCursor]",
            "$virtualOrdered[$sortCursor + 1] = $candidate",
            'Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "SECTION_VIRTUAL_SORT_AFTER"',
        ),
        (
            "Read-MrieRawMetadataRoot",
            "[object[]]$ordered = $streams.ToArray()",
            'Assert-MrieRawActiveDeadline -Stage "METADATA_STREAM_SORT_BEFORE"',
            '[int64]$candidateKey = $candidate["offset"]',
            '[int64]$priorKey = $ordered[$sortCursor]["offset"]',
            "METADATA_STREAM_OVERLAP_OR_HEADER_COLLISION",
            "$ordered[$sortCursor + 1] = $ordered[$sortCursor]",
            "$ordered[$sortCursor + 1] = $candidate",
            'Assert-MrieRawActiveDeadline -Stage "METADATA_STREAM_SORT_AFTER"',
        ),
    )
    for (
        owner,
        declaration,
        before,
        candidate_key,
        prior_key,
        refusal,
        shift,
        placement,
        after,
    ) in managed_sort_specs:
        owner_block = _top_level_function_block(source, owner)
        sort_block = _source_slice(owner_block, declaration, after) + after
        _assert_tokens_in_order(
            sort_block,
            (
                declaration,
                before,
                "for ($sortIndex = 1; $sortIndex -lt",
                "$candidate =",
                candidate_key,
                "$sortCursor = $sortIndex - 1",
                "while ($sortCursor -ge 0)",
                prior_key,
                "$priorKey -eq $candidateKey",
                refusal,
                "$priorKey -lt $candidateKey",
                shift,
                "$sortCursor -= 1",
                placement,
                after,
            ),
        )

    metadata_semantics = _top_level_function_block(
        source, "Assert-MrieRawMetadataSemantics"
    )
    _assert_tokens_in_order(
        metadata_semantics,
        (
            "[uint32[]]$sortedPInvokeMethodTokens = @($pinvokeMethodTokens)",
            'Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "PINVOKE_TOKEN_SORT_BEFORE"',
            "[Array]::Sort($sortedPInvokeMethodTokens)",
            'Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "PINVOKE_TOKEN_SORT_AFTER"',
            "pinvoke_method_tokens = $sortedPInvokeMethodTokens",
        ),
    )
    method_bodies = _top_level_function_block(source, "Read-MrieRawMethodBodies")
    _assert_tokens_in_order(
        method_bodies,
        (
            '[string[]]$allowedOpcodeNames = @(Get-MrieRawRequiredMember -Dictionary $Contract -Name "allowed_il_opcodes" -Context "helper_contract")',
            'Assert-MrieRawActiveDeadline -Stage "ALLOWED_OPCODE_SORT_BEFORE"',
            "[Array]::Sort($allowedOpcodeNames, [StringComparer]::Ordinal)",
            'Assert-MrieRawActiveDeadline -Stage "ALLOWED_OPCODE_SORT_AFTER"',
            "[string[]]$observedOpcodeNames = @($observedOpcodes)",
            'Assert-MrieRawActiveDeadline -Stage "OBSERVED_OPCODE_SORT_BEFORE"',
            "[Array]::Sort($observedOpcodeNames, [StringComparer]::Ordinal)",
            'Assert-MrieRawActiveDeadline -Stage "OBSERVED_OPCODE_SORT_AFTER"',
        ),
    )
    collection_calls = [
        source_line.strip().casefold()
        for source_line, code_line in zip(source_lines, code_lines, strict=True)
        if re.search(
            r"\bget-mrierawcollectionarray\s+-collection\b",
            code_line,
            re.IGNORECASE | re.ASCII,
        )
    ]
    assert collection_calls == [
        'return ,(get-mrierawcollectionarray -collection $items -stage "json_array_empty_inventory")',
        "if ($text[$offset.value] -ceq ']') { $offset.value += 1; return "
        ',(get-mrierawcollectionarray -collection $items -stage '
        '"json_array_item_inventory") }',
        '$payloadarray = get-mrierawcollectionarray -collection $payloads -stage "envelope_payload_inventory"',
        'data_directories = get-mrierawcollectionarray -collection $directories -stage "pe_directory_inventory"',
        'sections = get-mrierawcollectionarray -collection $sections -stage "pe_section_inventory"',
        '$observedarray = @(get-mrierawcollectionarray -collection $observed -stage "relocation_inventory")',
        'streams = get-mrierawcollectionarray -collection $streams -stage "metadata_stream_inventory"',
        '$tables.add([string]$tableindex, (get-mrierawcollectionarray -collection '
        '$rows -stage ("metadata_table_" + [string]$tableindex + "_row_inventory")))',
        'parameters = get-mrierawcollectionarray -collection $parameters -stage "method_signature_parameter_inventory"',
        'return ,(get-mrierawcollectionarray -collection $locals -stage "local_signature_inventory")',
        'branch_targets = get-mrierawcollectionarray -collection $branches -stage "il_branch_target_inventory"',
        '$instructionarray = get-mrierawcollectionarray -collection $instructions -stage "il_instruction_inventory"',
        '$clausearray = get-mrierawcollectionarray -collection $clauses -stage "exception_clause_inventory"',
        '$calledgearray = get-mrierawcollectionarray -collection $calledges -stage "call_edge_inventory"',
        'bodies = get-mrierawcollectionarray -collection $bodysummaries -stage "method_body_summary_inventory"',
        '$payloadidentityarray = get-mrierawcollectionarray -collection '
        '$payloadidentities -stage "payload_identity_inventory"',
    ]
    assert _powershell_code_owner_names(source, r"\.\s*toarray\s*\(") == [
        "Get-MrieRawCollectionArray",
        "Read-MrieRawPeHeaders",
        "Read-MrieRawPeHeaders",
        "Read-MrieRawMetadataRoot",
        "Get-MrieRawMethodSignatureKey",
        "Get-MrieRawIlRegionSignature",
        "Get-MrieRawTypedStateKey",
        "Assert-MrieRawTypedIlMethod",
        "Assert-MrieRawTypedIlMethod",
        "Assert-MrieRawTypedIlMethod",
        "Assert-MrieRawCallGraph",
        "Assert-MrieRawCallGraph",
    ]
    assert _powershell_code_owner_names(source, r"\|\s*sort-object\b") == []
    assert _powershell_code_owner_names(
        source, r"\bget-mrierawcollectionarray\s+-collection\b"
    ) == [
        "Read-MrieRawJsonValue",
        "Read-MrieRawJsonValue",
        "Read-MrieRawEnvelope",
        "Read-MrieRawPeHeaders",
        "Read-MrieRawPeHeaders",
        "Read-MrieRawPeRelocations",
        "Read-MrieRawMetadataRoot",
        "Read-MrieRawMetadataTables",
        "Read-MrieRawMethodSignature",
        "Read-MrieRawLocalSignature",
        "Read-MrieRawIlInstructions",
        "Read-MrieRawIlInstructions",
        "Read-MrieRawExceptionSections",
        "Read-MrieRawMethodBodies",
        "Read-MrieRawMethodBodies",
        "Invoke-MrieHelperRawVerification",
    ]


def test_raw_verifier_global_state_and_file_open_inventories_are_exact() -> None:
    source = _source(VERIFIER)
    assert _powershell_static_member_records(source) == [
        ("IO.Path", "IsPathRooted", "Get-MrieRawFullPath", 15524, "[IO.Path]::IsPathRooted"),
        ("IO.Path", "GetFullPath", "Get-MrieRawFullPath", 15726, "[IO.Path]::GetFullPath"),
        ("IO.File", "Exists", "Get-MrieRawPathPresence", 16271, "[IO.File]::Exists"),
        ("IO.Directory", "Exists", "Get-MrieRawPathPresence", 16452, "[IO.Directory]::Exists"),
        ("IO.File", "GetAttributes", "Get-MrieRawPathAttributes", 16813, "[IO.File]::GetAttributes"),
        ("IO.Path", "DirectorySeparatorChar", "Assert-MrieRawInRootNonReparsePath", 17307, "[IO.Path]::DirectorySeparatorChar"),
        ("IO.Path", "DirectorySeparatorChar", "Assert-MrieRawInRootNonReparsePath", 17344, "[IO.Path]::DirectorySeparatorChar"),
        ("IO.FileAttributes", "ReparsePoint", "Assert-MrieRawInRootNonReparsePath", 17847, "[IO.FileAttributes]::ReparsePoint"),
        ("IO.Path", "DirectorySeparatorChar", "Assert-MrieRawInRootNonReparsePath", 18167, "[IO.Path]::DirectorySeparatorChar"),
        ("IO.Path", "Combine", "Assert-MrieRawInRootNonReparsePath", 18504, "[IO.Path]::Combine"),
        ("IO.FileAttributes", "ReparsePoint", "Assert-MrieRawInRootNonReparsePath", 19080, "[IO.FileAttributes]::ReparsePoint"),
        ("IO.Path", "GetDirectoryName", "Write-MrieRawCreateOnceResult", 363443, "[IO.Path]::GetDirectoryName"),
        ("IO.Path", "GetFileName", "Write-MrieRawCreateOnceResult", 363529, "[IO.Path]::GetFileName"),
        ("IO.Path", "GetDirectoryName", "Write-MrieRawCreateOnceResult", 363626, "[IO.Path]::GetDirectoryName"),
        ("IO.Path", "GetFileName", "Write-MrieRawCreateOnceResult", 363713, "[IO.Path]::GetFileName"),
        ("IO.File", "Open", "Write-MrieRawCreateOnceResult", 364781, "[IO.File]::Open"),
        ("IO.FileMode", "CreateNew", "Write-MrieRawCreateOnceResult", 364807, "[IO.FileMode]::CreateNew"),
        ("IO.FileAccess", "ReadWrite", "Write-MrieRawCreateOnceResult", 364833, "[IO.FileAccess]::ReadWrite"),
        ("IO.FileShare", "Read", "Write-MrieRawCreateOnceResult", 364861, "[IO.FileShare]::Read"),
        ("IO.File", "Move", "Write-MrieRawCreateOnceResult", 367393, "[IO.File]::Move"),
        ("IO.File", "Open", "Write-MrieRawCreateOnceResult", 367694, "[IO.File]::Open"),
        ("IO.FileMode", "Open", "Write-MrieRawCreateOnceResult", 367728, "[IO.FileMode]::Open"),
        ("IO.FileAccess", "Read", "Write-MrieRawCreateOnceResult", 367749, "[IO.FileAccess]::Read"),
        ("IO.FileShare", "Read", "Write-MrieRawCreateOnceResult", 367772, "[IO.FileShare]::Read"),
        ("IO.Path", "Combine", "Invoke-MrieHelperRawVerification", 372574, "[IO.Path]::Combine"),
        ("IO.Path", "Combine", "Invoke-MrieHelperRawVerification", 372630, "[IO.Path]::Combine"),
        ("IO.Path", "Combine", "Invoke-MrieHelperRawVerification", 372769, "[IO.Path]::Combine"),
        ("IO.Path", "Combine", "Invoke-MrieHelperRawVerification", 372864, "[IO.Path]::Combine"),
        ("IO.Path", "Combine", "Invoke-MrieHelperRawVerification", 373769, "[IO.Path]::Combine"),
        ("IO.Path", "Combine", "Invoke-MrieHelperRawVerification", 373927, "[IO.Path]::Combine"),
        ("IO.FileAttributes", "Directory", "Invoke-MrieHelperRawVerification", 374488, "[IO.FileAttributes]::Directory"),
        ("IO.FileAttributes", "ReparsePoint", "Invoke-MrieHelperRawVerification", 374524, "[IO.FileAttributes]::ReparsePoint"),
        ("IO.FileAttributes", "Device", "Invoke-MrieHelperRawVerification", 374563, "[IO.FileAttributes]::Device"),
        ("IO.FileAttributes", "Offline", "Invoke-MrieHelperRawVerification", 374596, "[IO.FileAttributes]::Offline"),
        ("IO.File", "Open", "Invoke-MrieHelperRawVerification", 375336, "[IO.File]::Open"),
        ("IO.FileMode", "Open", "Invoke-MrieHelperRawVerification", 375361, "[IO.FileMode]::Open"),
        ("IO.FileAccess", "Read", "Invoke-MrieHelperRawVerification", 375382, "[IO.FileAccess]::Read"),
        ("IO.FileShare", "Read", "Invoke-MrieHelperRawVerification", 375405, "[IO.FileShare]::Read"),
    ]
    assert len(_powershell_code_matches(source, r"\[io\.filestream\]")) == 3
    assert not _powershell_code_matches(
        source,
        r"\[\s*system\.io\.|"
        r"\[\s*io\.filestream\s*\]\s*::|"
        r"\bnew-object\b|"
        r"\[\s*io\.fileinfo\s*\]|"
        r"\b(?:get|set|add|clear|copy|move|remove|rename)-content\b",
    )
    governed_instance_members = {
        "dispose",
        "flush",
        "read",
        "readbyte",
        "write",
    }
    assert [
        record
        for record in _powershell_instance_call_records(source)
        if record[1].casefold() in governed_instance_members
    ] == [
        ("Disposable", "Dispose", "Close-MrieRawDisposable", 3922),
        ("Stream", "Read", "Get-MrieRawBoundedStreamSha256", 10023),
        ("Stream", "Read", "Read-MrieRawRetainedStreamBytes", 14252),
        ("Stream", "ReadByte", "Read-MrieRawRetainedStreamBytes", 14666),
        ("stream", "Write", "Write-MrieRawCreateOnceResult", 365131),
        ("stream", "Flush", "Write-MrieRawCreateOnceResult", 365422),
    ]
    exact_native_state_construction = """
$nativeCounts = [ordered]@{
    GetFinalPathNameByHandleW = [int64]0
    GetFileInformationByHandleEx = [int64]0
    DeviceIoControl = [int64]0
    NtQueryEaFile = [int64]0
    NtQueryInformationFile = [int64]0
}
$nativeMaximumCounts = [ordered]@{
    GetFinalPathNameByHandleW = [int64]2
    GetFileInformationByHandleEx = [int64]2
    DeviceIoControl = [int64]1
    NtQueryEaFile = [int64]1
    NtQueryInformationFile = [int64]1
}
$nativeBuffers = [ordered]@{
    GetFinalPathNameByHandleW = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    GetFileInformationByHandleEx = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
}
$nativeState = [ordered]@{
    aggregate_array_elements = [int64]0
    arrays = [ordered]@{}
    canonical_returns = [int64]0
    counts = $nativeCounts
    device_io_call_offset = [int64]-1
    last_error_reads = [int64]0
    maximum_counts = $nativeMaximumCounts
    native_call_offsets = [ordered]@{}
    native_buffers = $nativeBuffers
    normalizations = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    normalization_offsets = [ordered]@{}
    probe_return_offsets = [Collections.Generic.List[int64]]::new()
    result_builder_constructor_ids = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    repeat_comparisons = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    repeat_comparison_offsets = [ordered]@{}
    successful_builder_append_offsets = [Collections.Generic.List[int64]]::new()
    successful_builder_count = [int64]0
    successful_builder_id = ""
    successful_security_facts = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    used_user_strings = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
}
""".strip()
    assert _powershell_structural_count(
        source, exact_native_state_construction
    ) == 1
    enqueue_records = [
        (owner, match.start())
        for match, owner in zip(
            _powershell_code_matches(source, r"\.\s*enqueue\s*\("),
            _powershell_code_owner_names(source, r"\.\s*enqueue\s*\("),
            strict=True,
        )
    ]
    assert enqueue_records == [
        ("Assert-MrieRawIlControlFlow", 224428),
        ("Assert-MrieRawIlControlFlow", 224638),
        ("Assert-MrieRawIlControlFlow", 224900),
        ("Assert-MrieRawIlControlFlow", 225937),
        ("Assert-MrieRawIlControlFlow", 226312),
        ("Assert-MrieRawCallGraph", 348716),
        ("Assert-MrieRawCallGraph", 349192),
        ("Assert-MrieRawCallGraph", 349793),
        ("Assert-MrieRawCallGraph", 350443),
    ]
    assert _powershell_code_owner_names(
        source, r"\[io\.file\]\s*::\s*open\s*\("
    ) == [
        "Write-MrieRawCreateOnceResult",
        "Write-MrieRawCreateOnceResult",
        "Invoke-MrieHelperRawVerification",
    ]
    for type_name, values in (
        ("filemode", ["CreateNew", "Open", "Open"]),
        ("fileaccess", ["ReadWrite", "Read", "Read"]),
        ("fileshare", ["Read", "Read", "Read"]),
    ):
        pattern = rf"\[io\.{type_name}\]\s*::\s*([A-Za-z]+)"
        assert _powershell_code_capture_values(source, pattern) == values
        assert _powershell_code_owner_names(source, pattern) == [
            "Write-MrieRawCreateOnceResult",
            "Write-MrieRawCreateOnceResult",
            "Invoke-MrieHelperRawVerification",
        ]

    sensitive_variable_identities = {
        "NativeState": (85, "F5E64965C12825E942EAC047650D3B6A779DAB961FCB7CFBF5B68DDCFCEFB8DD"),
        "nativeCounts": (2, "FA48D1FD568AA081CE314E3E581AD5D9F70BB73E80FC7349953A3544A8A09C2C"),
        "nativeMaximumCounts": (2, "7698641246586CB62DCE22E0B8F664E4B71907DF5A7D857542257C5E8F55EA3F"),
        "nativeBuffers": (2, "542EF25631FCD09EBB00FAE1583D369A42DF9D02DE2B3E76D25AE940098A2203"),
        "arrayRecord": (13, "8A3EBEAEFF6243A9816E837BE860D7B9FA8806B7CB8E51B408F52B7B2746FEE5"),
        "evidenceMap": (3, "5614DB1EF32647223B4BBDDEF8F70D4B8E45C4AB33FACFB0BF8AE4967C5CF3D9"),
        "Builders": (9, "44B54277D767EEF8AE61B21B82819745CD448609E900CA65DC6CA2DC3504D70C"),
        "buildersCopy": (3, "6E085BDE399DFAF8B2F76D71E4E5296BE4D671E23A5C0C682FC1E82F75E0CD55"),
        "builderStates": (14, "7CBA4904005513A903AE9A142C22F3061B68A784A0E8D514859144D5DF43F06D"),
        "builderRecord": (7, "7452A28E6AB86549FE507F49A5A97D8F47489B22FCD1CD0CA39359928CBD4AAA"),
        "returnBuilder": (5, "F42365F4BB8C80FDEC5ABB942D833C77B848B55FF5A428230CD2E9A54BCD2CA0"),
        "returnBuilderId": (4, "A0FA9A76FFA386F2F8BB5AF66B18EAB3B93BE7B24AE12370003057B52043B32C"),
        "initialBuilders": (2, "8B89B721F62261975DB59BBAE4B4F2B12AD8EAAECBD0001BC09B96FB923E0AFF"),
        "StateByOffset": (9, "C0A797236E350EB6DAB2402F61FCA7E8A02AB2FF24337B0120EA4B57DCF1C7D2"),
        "Pending": (21, "7D221CE0E79B223ACF2820BC4B103696EBF3F65D73CC36AA849FE0A656D93399"),
        "EnqueueCount": (29, "83AD53B7A4EEC2577257ED5ACD47F5E55AB97ACEF11F3A0C6A1D54F2782E06CA"),
        "MaximumEnqueues": (26, "F35EE63ABC225F3BC9C025F074FF1972E02BC023C46B73BCF53054DE7790FA15"),
        "nativePhase": (13, "9741DDD728ACA6F49C9EDDA0712D193B809885D48586473706F370CB2108CF19"),
        "targetNativePhase": (4, "0D9D2E1B353A35B6AADB029AACEBC859E64474BB9E1C885642D2E1889D998433"),
        "fallthroughNativePhase": (4, "AA70A828D5B77E5A3DB8BA939CF939A95CE61240E714ED3142856A4E5B495C3A"),
        "pinvokeContracts": (3, "703F33A2CD0323D1AE9FBFF87210AC5587BB19888AAAFF796FAE7D38907BC828"),
        "pinvokeMethodTokens": (5, "28F9FAF653C6ECA572A379B7EF18DCCF4D357B352300DF08D2BBBC5BF43C77F3"),
        "pinvokeNamesByToken": (3, "712A10C394C3C1334C2912B85BE669D45D16C2A3139C8D2B7FAA347469C97461"),
        "pinvokeParameterFlagsByMethodToken": (7, "316F0915FB35D2F5587824A2458AF42B92A3C4725CC65122A1198D1B87888820"),
        "pinvokeTokens": (4, "34634261E7DDEEC6B68FD1C8D28941F89C9C44855EBAEA284A9670F967F2B344"),
        "pinvokeFlags": (4, "19CC2E279081449B5A11CF438E46C9A3C9358B7A0DA8F3752000CF21CA0829DF"),
        "successfulSecurityFacts": (3, "670E72A9A58F8D4170C90EB853FDCCE47F48DD17FF5FD25818DC8A483CF28BC2"),
    }
    for variable, (expected_count, expected_sha256) in (
        sensitive_variable_identities.items()
    ):
        records = _powershell_sensitive_variable_inventory(source, variable)
        assert len(records) == expected_count, (variable, records)
        assert _canonical_inventory_sha256(records) == expected_sha256, variable
        assert _powershell_sensitive_splat_inventory(source, variable) == []

    native_state_owners = {
        record[1]
        for record in _powershell_sensitive_variable_inventory(source, "NativeState")
    }
    assert native_state_owners == {
        "Add-MrieRawNativeNormalization",
        "Assert-MrieRawProbeDominance",
        "Assert-MrieRawTypedArray",
        "Assert-MrieRawTypedIlMethod",
        "Assert-MrieRawTypedNativeCall",
        "Assert-MrieRawTypedNativeSummary",
        "Read-MrieRawMethodBodies",
    }
    exact_count_error_buffer_lines = [
        (4169, 'if (-not $NativeState["counts"].Contains($NativeName)) { Throw-MrieRawVerifierFault -Code "TYPED_NATIVE_CALL_NAME_REFUSED" -Detail $NativeName }'),
        (4170, '[int64]$count = [int64]$NativeState["counts"][$NativeName] + 1'),
        (4171, '[int64]$maximum = [int64]$NativeState["maximum_counts"][$NativeName]'),
        (4173, '$NativeState["counts"][$NativeName] = $count'),
        (4186, 'if (-not $NativeState["native_buffers"][$NativeName].Add($arrayId)) { Throw-MrieRawVerifierFault -Code "REPEATED_NATIVE_READ_MUST_USE_DISTINCT_BUFFER" -Detail $NativeName }'),
        (4197, 'if (-not $NativeState["native_buffers"][$NativeName].Add($arrayId)) { Throw-MrieRawVerifierFault -Code "REPEATED_NATIVE_READ_MUST_USE_DISTINCT_BUFFER" -Detail $NativeName }'),
        (4214, '$NativeState["device_io_call_offset"] = $InstructionOffset'),
        (4594, '[int64]$NativeState["counts"]["DeviceIoControl"] -ne 1 -or'),
        (4595, '[int64]$NativeState["last_error_reads"] -ne 0 -or'),
        (4596, '[int64]$NativeState["device_io_call_offset"] -lt 0 -or'),
        (4597, '$lastCallOffset -ne [int64]$NativeState["device_io_call_offset"]'),
        (4602, '$NativeState["last_error_reads"] = [int64]1'),
        (4782, '$NativeState["canonical_returns"] = [int64]$NativeState["canonical_returns"] + 1'),
        (4929, 'foreach ($name in $NativeState["maximum_counts"].Keys) {'),
        (4930, 'if ([int64]$NativeState["counts"][$name] -ne [int64]$NativeState["maximum_counts"][$name]) { Throw-MrieRawVerifierFault -Code "NATIVE_CALL_EXACT_COUNT_NOT_PROVED" -Detail ([string]$name) }'),
        (4932, 'if ($NativeState["native_buffers"]["GetFinalPathNameByHandleW"].Count -ne 2 -or $NativeState["native_buffers"]["GetFileInformationByHandleEx"].Count -ne 2) {'),
        (4939, 'if ([int64]$NativeState["canonical_returns"] -ne 1) { Throw-MrieRawVerifierFault -Code "EXACT_SINGLE_CANONICAL_PROBE_RETURN_NOT_PROVED" }'),
        (4945, 'if ([int64]$NativeState["last_error_reads"] -ne 1) { Throw-MrieRawVerifierFault -Code "DEVICE_IO_LAST_ERROR_READ_NOT_PROVED" }'),
    ]
    native_state_records = _powershell_sensitive_variable_inventory(
        source, "NativeState"
    )
    observed_count_error_buffer_lines: list[tuple[int, str]] = []
    expected_line_numbers = {line for line, _ in exact_count_error_buffer_lines}
    for _, _, _, line_number, line_text in native_state_records:
        record = (line_number, line_text)
        if (
            line_number in expected_line_numbers
            and record not in observed_count_error_buffer_lines
        ):
            observed_count_error_buffer_lines.append(record)
    assert observed_count_error_buffer_lines == exact_count_error_buffer_lines


def test_raw_materialization_and_quadratic_work_bounds_precede_allocations() -> None:
    source = _source(VERIFIER)
    expected_constants = {
        "MrieRawJsonNodeMaximum": 16_384,
        "MrieRawMaterializedMetadataRowMaximum": 8_192,
        "MrieRawMaterializedHeapRecordMaximum": 8_192,
        "MrieRawMaterializedMethodMaximum": 256,
        "MrieRawIlInstructionMaximumPerMethod": 4_096,
        "MrieRawIlInstructionMaximumAggregate": 8_192,
        "MrieRawIlBranchTargetMaximumPerMethod": 8_192,
        "MrieRawIlBranchTargetMaximumAggregate": 16_384,
        "MrieRawAnalysisWorkItemMaximumPerMethod": 16_385,
        "MrieRawStructureMaximumCount": 64,
        "MrieRawStructureFieldMaximumPerType": 256,
        "MrieRawStructureAggregateFieldMaximum": 2_048,
        "MrieRawStructureOwnershipScanMaximum": 262_144,
        "MrieRawStructureOverlapComparisonMaximumPerType": 32_640,
        "MrieRawExceptionClauseMaximumPerMethod": 256,
        "MrieRawExceptionPairMaximumPerMethod": 32_640,
        "MrieRawMethodBodyPairMaximum": 32_640,
    }
    for name, expected in expected_constants.items():
        matches = re.findall(
            rf"(?im)^\$script:{re.escape(name)}\s*=\s*(\d+)\s*$",
            source,
        )
        assert matches == [str(expected)]
    assert expected_constants["MrieRawAnalysisWorkItemMaximumPerMethod"] == (
        expected_constants["MrieRawIlInstructionMaximumPerMethod"] * 4 + 1
    )
    exact_pair_ceiling = 256 * 255 // 2
    assert expected_constants["MrieRawStructureOverlapComparisonMaximumPerType"] == (
        exact_pair_ceiling
    )
    assert expected_constants["MrieRawExceptionPairMaximumPerMethod"] == (
        exact_pair_ceiling
    )
    assert expected_constants["MrieRawMethodBodyPairMaximum"] == exact_pair_ceiling

    json_parser = _top_level_function_block(
        source, "ConvertFrom-MrieRawCanonicalJsonBytes"
    )
    _assert_tokens_in_order(
        json_parser,
        (
            "$script:MrieRawJsonNodeBudget = [Math]::Min("
            "[int64]$MaximumBytes, $script:MrieRawJsonNodeMaximum)",
            "$script:MrieRawJsonNodeCount = [int64]0",
            "$value = Read-MrieRawJsonValue",
        ),
    )
    json_value = _top_level_function_block(source, "Read-MrieRawJsonValue")
    _assert_tokens_in_order(
        json_value,
        (
            "$script:MrieRawJsonNodeCount += 1",
            "$script:MrieRawJsonNodeCount -gt $script:MrieRawJsonNodeBudget",
            "JSON_NODE_BUDGET_EXCEEDED",
            "$record = [ordered]@{}",
            "$items = [Collections.Generic.List[object]]::new()",
        ),
    )

    metadata = _top_level_function_block(source, "Read-MrieRawMetadataTables")
    _assert_tokens_in_order(
        metadata,
        (
            "[int64]$aggregateRows = 0",
            "$aggregateRows += $rowCount",
            "$aggregateRows -gt $script:MrieRawMaterializedMetadataRowMaximum",
            "METADATA_MATERIALIZED_ROW_BOUND_REFUSED",
            '[int64]$rowCounts["6"] -gt '
            "$script:MrieRawMaterializedMethodMaximum",
            "METHOD_MATERIALIZATION_BOUND_REFUSED",
            "$tableNames = Get-MrieRawMetadataTableNames",
            "$tables = [ordered]@{}",
            "$rows = [Collections.Generic.List[object]]::new(",
        ),
    )
    heaps = _top_level_function_block(source, "Read-MrieRawMetadataHeaps")
    _assert_tokens_in_order(
        heaps,
        (
            "[int64]$heapRecordMaximum = [Math]::Min(",
            "$script:MrieRawMaterializedHeapRecordMaximum",
            '[int64]$TableData["aggregate_rows"] + 8',
            "HEAP_RECORD_BOUND_REFUSED",
            "$stringRanges = [Collections.Generic.List[object]]::new(",
            "$blobRanges = [Collections.Generic.List[object]]::new(",
            '$strings = [ordered]@{ "0" = "" }',
            "$blobs = [ordered]@{",
        ),
    )
    string_heap_scan = _source_slice(
        heaps, 'if ($kind -ceq "string") {', 'elseif ($kind -ceq "blob") {'
    )
    _assert_tokens_in_order(
        string_heap_scan,
        (
            "if ($stringRanges.Count -ge $heapRecordMaximum) { "
            "Throw-MrieRawVerifierFault -Code \"HEAP_RECORD_COUNT_REFUSED\" "
            '-Detail "STRING" }',
            '$absolute = [int64]$stringStream["offset"] + $heapIndex',
            "$result = Read-MrieRawAsciiZ",
        ),
    )
    blob_heap_scan = _source_slice(
        heaps, 'elseif ($kind -ceq "blob") {', 'elseif ($kind -ceq "guid") {'
    )
    _assert_tokens_in_order(
        blob_heap_scan,
        (
            "if ($blobRanges.Count -ge $heapRecordMaximum) { "
            "Throw-MrieRawVerifierFault -Code \"HEAP_RECORD_COUNT_REFUSED\" "
            '-Detail "BLOB" }',
            '$absolute = [int64]$blobStream["offset"] + $heapIndex',
            "$lengthRecord = Read-MrieRawCompressedUInt32",
        ),
    )
    heap_insertion = _top_level_function_block(
        source, "Add-MrieRawHeapRecordRange"
    )
    _assert_tokens_in_order(
        heap_insertion,
        (
            "$Ranges.Count -ge $MaximumRecords",
            "HEAP_RECORD_COUNT_REFUSED",
            'Stage ("HEAP_RANGE_OVERLAP_" + $Kind)',
            "$Ranges.Add([ordered]@{",
        ),
    )

    decode = _top_level_function_block(source, "Read-MrieRawIlInstructions")
    _assert_tokens_in_order(
        decode,
        (
            "[int64]$MaximumCallEdges,",
            "[int64]$MaximumInstructions,",
            "[int64]$MaximumBranchTargets",
            "$MaximumInstructions -lt 1 -or $MaximumInstructions -gt "
            "$script:MrieRawIlInstructionMaximumPerMethod",
            "IL_INSTRUCTION_BUDGET_REFUSED",
            "$MaximumBranchTargets -lt 0 -or $MaximumBranchTargets -gt "
            "$script:MrieRawIlBranchTargetMaximumPerMethod",
            "IL_BRANCH_TARGET_BUDGET_REFUSED",
            "$opcodeMap = Get-MrieRawOpcodeMap",
            "$instructions = [Collections.Generic.List[object]]::new("
            "[int][Math]::Min($CodeBytes.Length, $MaximumInstructions))",
            "[int64]$aggregateBranchTargets = 0",
            "while ($offset -lt $CodeBytes.Length)",
            "$instructions.Count -ge $MaximumInstructions",
            "IL_INSTRUCTION_COUNT_BOUND_REFUSED",
            'Assert-MrieRawDeadline -MonotonicDeadlineTicks '
            '$MonotonicDeadlineTicks -Stage "IL_DECODE"',
            "$first = $CodeBytes[$offset]",
            "$instructions.Add([ordered]@{",
        ),
    )
    short_branch = _source_slice(decode, '"ShortBranch" {', '"Branch" {')
    _assert_tokens_in_order(
        short_branch,
        (
            "$aggregateBranchTargets -ge $MaximumBranchTargets",
            "IL_AGGREGATE_BRANCH_TARGET_BOUND_REFUSED",
            'Context "il.short_branch"',
            "$delta = Get-MrieRawSignedByte",
            "$branches.Add([int64]($offset + $delta))",
            "$aggregateBranchTargets += 1",
        ),
    )
    long_branch = _source_slice(decode, '"Branch" {', '"Switch" {')
    _assert_tokens_in_order(
        long_branch,
        (
            "$aggregateBranchTargets -ge $MaximumBranchTargets",
            "IL_AGGREGATE_BRANCH_TARGET_BOUND_REFUSED",
            "$delta = Get-MrieRawSignedInt32",
            "$branches.Add([int64]($offset + $delta))",
            "$aggregateBranchTargets += 1",
        ),
    )
    switch_branch = _source_slice(decode, '"Switch" {', '"String" {')
    _assert_tokens_in_order(
        switch_branch,
        (
            '$count = [uint32](Get-MrieRawUInt32 -Bytes $CodeBytes '
            '-Offset $offset -Context "il.switch_count")',
            "IL_SWITCH_BOUND_OR_TRUNCATION",
            "[int64]$count -gt "
            "($MaximumBranchTargets - $aggregateBranchTargets)",
            "IL_AGGREGATE_BRANCH_TARGET_BOUND_REFUSED",
            "$baseOffset = $offset + (4 * [int64]$count)",
            "for ($switchIndex = 0; $switchIndex -lt $count; "
            "$switchIndex += 1)",
            "$branches.Add([int64]($baseOffset + $delta))",
            "$aggregateBranchTargets += $count",
        ),
    )
    assert decode.count("IL_AGGREGATE_BRANCH_TARGET_BOUND_REFUSED") == 4
    method_bodies = _top_level_function_block(source, "Read-MrieRawMethodBodies")
    _assert_tokens_in_order(
        method_bodies,
        (
            "$methods.Count -gt $script:MrieRawMaterializedMethodMaximum",
            "METHOD_MATERIALIZATION_BOUND_OR_CONTRACT_COUNT_REFUSED",
            "[int64]$projectedMethodBodyPairs = "
            "([int64]$methods.Count * ([int64]$methods.Count - 1L)) / 2L",
            "$projectedMethodBodyPairs -gt $script:MrieRawMethodBodyPairMaximum",
            "METHOD_BODY_PAIR_COMPARISON_BOUND_REFUSED",
            "$pinvokeTokens = [Collections.Generic.HashSet[uint32]]::new()",
            "$bodyRanges = [Collections.Generic.List[object]]::new(",
        ),
    )
    _assert_tokens_in_order(
        method_bodies,
        (
            '$aggregateInstructions += @($decoded["instructions"]).Count',
            '$aggregateBranchTargets += [int64]$decoded["branch_target_count"]',
            "$aggregateInstructions -gt "
            "$script:MrieRawIlInstructionMaximumAggregate",
            "IL_AGGREGATE_INSTRUCTION_BOUND_REFUSED",
            "$aggregateBranchTargets -gt "
            "$script:MrieRawIlBranchTargetMaximumAggregate",
            "IL_AGGREGATE_BRANCH_TARGET_BOUND_REFUSED",
            'foreach ($instruction in @($decoded["instructions"]))',
            "$locals = @()",
        ),
    )
    _assert_tokens_in_order(
        method_bodies,
        (
            'Assert-MrieRawByteRange -Bytes $bytes -Offset $codeOffset '
            '-Count $codeSize -Context "method_il"',
            "[int64]$remainingInstructionBudget = "
            "$script:MrieRawIlInstructionMaximumAggregate - "
            "$aggregateInstructions",
            "[int64]$remainingBranchTargetBudget = "
            "$script:MrieRawIlBranchTargetMaximumAggregate - "
            "$aggregateBranchTargets",
            "$remainingInstructionBudget -lt 1",
            "IL_AGGREGATE_INSTRUCTION_BOUND_REFUSED",
            "$remainingBranchTargetBudget -lt 0",
            "IL_AGGREGATE_BRANCH_TARGET_BOUND_REFUSED",
            "[int64]$methodInstructionBudget = [Math]::Min("
            "$script:MrieRawIlInstructionMaximumPerMethod, "
            "$remainingInstructionBudget)",
            "[int64]$methodBranchTargetBudget = [Math]::Min("
            "$script:MrieRawIlBranchTargetMaximumPerMethod, "
            "$remainingBranchTargetBudget)",
            "$codeBytes = Get-MrieRawBytes",
            "$decoded = Read-MrieRawIlInstructions",
            "-MaximumInstructions $methodInstructionBudget",
            "-MaximumBranchTargets $methodBranchTargetBudget",
        ),
    )
    assert (
        'Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks '
        '-Stage "METHOD_BODY_OVERLAP_SCAN"'
    ) in method_bodies
    _assert_tokens_in_order(
        method_bodies,
        (
            "$projectedMethodBodyPairs -gt $script:MrieRawMethodBodyPairMaximum",
            "METHOD_BODY_PAIR_COMPARISON_BOUND_REFUSED",
            "$bodyRanges = [Collections.Generic.List[object]]::new(",
            "foreach ($range in $bodyRanges)",
            'Assert-MrieRawDeadline -MonotonicDeadlineTicks '
            '$MonotonicDeadlineTicks -Stage "METHOD_BODY_OVERLAP_SCAN"',
        ),
    )
    assert (
        "foreach ($range in $bodyRanges) {\n"
        "            Assert-MrieRawDeadline -MonotonicDeadlineTicks "
        '$MonotonicDeadlineTicks -Stage "METHOD_BODY_OVERLAP_SCAN"'
    ) in method_bodies

    control = _top_level_function_block(source, "Assert-MrieRawIlControlFlow")
    _assert_tokens_in_order(
        control,
        (
            "[int64]$maximumEnqueues = ([int64]$Instructions.Count * 4) + "
            "([int64]$Clauses.Count * 3) + 1",
            "$maximumEnqueues -gt $script:MrieRawAnalysisWorkItemMaximumPerMethod",
            "IL_CONTROL_FLOW_WORK_ITEM_BOUND_REFUSED",
            "$map = @{}",
            "$roots = [Collections.Generic.Queue[int64]]::new()",
            "$visited = [Collections.Generic.HashSet[int64]]::new()",
        ),
    )
    stack = _top_level_function_block(source, "Assert-MrieRawIlStackHeights")
    _assert_tokens_in_order(
        stack,
        (
            "[int64]$maximumEnqueues = ([int64]$Instructions.Count * 4) + "
            "([int64]$Clauses.Count * 3) + 1",
            "$maximumEnqueues -gt $script:MrieRawAnalysisWorkItemMaximumPerMethod",
            "IL_STACK_WORK_ITEM_BOUND_REFUSED",
            "$instructionByOffset = @{}",
            "$exceptionEntries = [Collections.Generic.HashSet[int64]]::new()",
            "$pending = [Collections.Generic.List[object]]::new(",
        ),
    )
    typed = _top_level_function_block(source, "Assert-MrieRawTypedIlMethod")
    _assert_tokens_in_order(
        typed,
        (
            "[int64]$maximumEnqueues = ([int64]$Instructions.Count * 4) + 1",
            "$maximumEnqueues -gt $script:MrieRawAnalysisWorkItemMaximumPerMethod",
            "TYPED_IL_WORK_ITEM_BOUND_REFUSED",
            "$argumentValues = [Collections.Generic.List[object]]::new(",
            "$initialLocals = [Collections.Generic.List[object]]::new(",
            "$instructionByOffset = @{}",
            "$pending = [Collections.Generic.List[object]]::new(",
            "$stateByOffset = @{}",
        ),
    )

    structures = _top_level_function_block(
        source, "Assert-MrieRawConstantsAndStructures"
    )
    _assert_tokens_in_order(
        structures,
        (
            "$structureContracts.Count -le 0 -or "
            "$structureContracts.Count -gt $script:MrieRawStructureMaximumCount",
            "STRUCTURE_COUNT_BOUND_REFUSED",
            "[int64]$projectedOwnershipScans = "
            "[int64]$structureContracts.Count * [int64]$fields.Count",
            "$projectedOwnershipScans -gt "
            "$script:MrieRawStructureOwnershipScanMaximum",
            "STRUCTURE_OWNERSHIP_SCAN_BOUND_REFUSED",
            "$layoutByType = @{}",
            "$fieldOffsetByToken = @{}",
            "[int64]$aggregateStructureFields = 0",
            "$aggregateStructureFields += $boundedStructureFieldCount",
            "$boundedStructureFieldCount -gt "
            "$script:MrieRawStructureFieldMaximumPerType",
            "$aggregateStructureFields -gt "
            "$script:MrieRawStructureAggregateFieldMaximum",
            "STRUCTURE_FIELD_COUNT_BOUND_REFUSED",
        ),
    )
    _assert_tokens_in_order(
        structures,
        (
            "[int64]$projectedFieldOverlapComparisons = "
            "([int64]$expectedFields.Count * "
            "([int64]$expectedFields.Count - 1L)) / 2L",
            "$projectedFieldOverlapComparisons -gt "
            "$script:MrieRawStructureOverlapComparisonMaximumPerType",
            "STRUCTURE_FIELD_OVERLAP_COMPARISON_BOUND_REFUSED",
            "$ranges = [Collections.Generic.List[object]]::new()",
            "foreach ($range in $ranges)",
            'Assert-MrieRawActiveDeadline -Stage "STRUCTURE_FIELD_OVERLAP_SCAN"',
        ),
    )
    _assert_tokens_in_order(
        structures,
        (
            "for ($fieldIndex = 0; $fieldIndex -lt $fields.Count; "
            "$fieldIndex += 1)",
            'Assert-MrieRawActiveDeadline -Stage '
            '"STRUCTURE_FIELD_OWNERSHIP_SCAN"',
        ),
    )
    assert (
        "for ($fieldIndex = 0; $fieldIndex -lt $fields.Count; "
        "$fieldIndex += 1) {\n"
        '            Assert-MrieRawActiveDeadline -Stage '
        '"STRUCTURE_FIELD_OWNERSHIP_SCAN"'
    ) in structures
    assert (
        "foreach ($range in $ranges) {\n"
        '                Assert-MrieRawActiveDeadline -Stage '
        '"STRUCTURE_FIELD_OVERLAP_SCAN"'
    ) in structures

    exceptions = _top_level_function_block(source, "Read-MrieRawExceptionSections")
    _assert_tokens_in_order(
        exceptions,
        (
            "$clauses = [Collections.Generic.List[object]]::new("
            "[int][Math]::Min(256, $MaximumClauses))",
            "($clauses.Count + $clauseCount) -gt $MaximumClauses",
            "($clauses.Count + $clauseCount) -gt "
            "$script:MrieRawExceptionClauseMaximumPerMethod",
            "EXCEPTION_CLAUSE_BOUND_REFUSED",
            "$clauses.Add([ordered]@{",
            "[int64]$projectedExceptionPairs = "
            "([int64]$clauses.Count * ([int64]$clauses.Count - 1L)) / 2L",
            "$projectedExceptionPairs -gt "
            "$script:MrieRawExceptionPairMaximumPerMethod",
            "EXCEPTION_PAIR_COMPARISON_BOUND_REFUSED",
            "for ($left = 0; $left -lt $clauses.Count; $left += 1)",
            "for ($right = $left + 1; $right -lt $clauses.Count; $right += 1)",
            'Assert-MrieRawDeadline -MonotonicDeadlineTicks '
            '$MonotonicDeadlineTicks -Stage "EXCEPTION_PAIR_SCAN"',
        ),
    )
    _assert_tokens_in_order(
        method_bodies,
        (
            "$eh = Read-MrieRawExceptionSections",
            '$clauses = @($eh["clauses"])',
            "$clauses.Count -ne 0",
            "METHOD_EXCEPTION_CLAUSES_REFUSED",
            "$aggregateClauses += $clauses.Count",
            "Assert-MrieRawIlControlFlow",
            "Assert-MrieRawIlStackHeights",
            "Assert-MrieRawTypedIlMethod",
        ),
    )
    assert (
        '$clauses = @($eh["clauses"])\n'
        '            $bodyEnd = [int64]$eh["end_offset"]\n'
        "            if ($clauses.Count -ne 0) { "
        'Throw-MrieRawVerifierFault -Code "METHOD_EXCEPTION_CLAUSES_REFUSED" }'
    ) in method_bodies
    assert (
        "for ($left = 0; $left -lt $clauses.Count; $left += 1) {\n"
        "        for ($right = $left + 1; $right -lt $clauses.Count; "
        "$right += 1) {\n"
        "            Assert-MrieRawDeadline -MonotonicDeadlineTicks "
        '$MonotonicDeadlineTicks -Stage "EXCEPTION_PAIR_SCAN"'
    ) in exceptions


def test_raw_native_phase_final_repeat_parameter_flags_and_ownership_are_exact() -> None:
    source = _source(VERIFIER)
    exact_phase_function_identities = {
        "Move-MrieRawNativePhaseForCall": (
            1_609,
            "DBEEA980B14CBDA4BE209AECDE26FC882D996B0685BA23D526602889C11C5136",
        ),
        "Move-MrieRawNativePhaseForFact": (
            3_319,
            "3D9796638DD4E1FE46CCDD8672FEB5410D2BD46C901DD9EC192894F4EA3A1381",
        ),
        "Move-MrieRawNativePhaseForLastErrorRead": (
            197,
            "72862A7FD68ACB92DF9D9B6DCA5D44D9E21F5529B78A1F6EA437897EF7F8C89A",
        ),
    }
    for function_name, (expected_bytes, expected_sha256) in (
        exact_phase_function_identities.items()
    ):
        function_bytes = _top_level_function_block(source, function_name).encode(
            "utf-8", errors="strict"
        )
        assert len(function_bytes) == expected_bytes
        assert hashlib.sha256(function_bytes).hexdigest().upper() == expected_sha256

    exact_builder_part_switch = """
                $partKey = switch -CaseSensitive ([string]$part["origin"]) {
                    "CANONICAL_LITERAL" { "LITERAL:" + [string]$part["identity"] }
                    "FILE_ID_128_HEX" { "FILE_ID_128_HEX" }
                    "HANDLE_PATH" { "HANDLE_PATH" }
                    "VOLUME_SERIAL_HEX" { "VOLUME_SERIAL_HEX" }
                    default { Throw-MrieRawVerifierFault -Code "RESULT_BUILDER_APPEND_VALUE_REFUSED" }
                }
""".strip("\n")
    builder_switch_start = source.index(
        '                $partKey = switch -CaseSensitive ([string]$part["origin"]) {'
    )
    builder_switch_end = source.index(
        '\n                $builderRecord["parts"].Add($partKey)',
        builder_switch_start,
    )
    observed_builder_part_switch = source[builder_switch_start:builder_switch_end]
    assert observed_builder_part_switch == exact_builder_part_switch
    assert len(observed_builder_part_switch.encode("utf-8")) == 456
    assert hashlib.sha256(observed_builder_part_switch.encode("utf-8")).hexdigest().upper() == (
        "79AFEA235CCB69C4979407D7F860A076D63069BAB153831543D44BFF641FA7FD"
    )
    assert _powershell_switch_arm_labels(
        source, "Move-MrieRawNativePhaseForCall"
    ) == [
        '"GetFinalPathNameByHandleW#1"',
        '"GetFileInformationByHandleEx#1"',
        '"DeviceIoControl#1"',
        '"NtQueryEaFile#1"',
        '"NtQueryInformationFile#1"',
        '"GetFinalPathNameByHandleW#2"',
        '"GetFileInformationByHandleEx#2"',
        "default",
    ]
    assert _powershell_switch_arm_labels(
        source, "Move-MrieRawNativePhaseForFact"
    ) == [
        '"GetFinalPathNameByHandleW#1|ZERO"',
        '"GetFinalPathNameByHandleW#1|BOUND"',
        '"GetFileInformationByHandleEx#1|BOOL"',
        '"DeviceIoControl#1|BOOL"',
        '"DeviceIoControl#1|ERROR_FILE_NOT_FOUND"',
        '"NtQueryEaFile#1|SUCCESS"',
        '"NtQueryEaFile#1|NO_EAS"',
        '"NtQueryInformationFile#1|SUCCESS"',
        '"NtQueryInformationFile#1|NO_ALT_NAME"',
        '"GetFinalPathNameByHandleW#2|ZERO"',
        '"GetFinalPathNameByHandleW#2|BOUND"',
        '"GetFileInformationByHandleEx#2|BOOL"',
        '"FINAL_PATH"',
        '"FILE_ID:0"',
        '"FILE_ID:8"',
        '"FILE_ID:16"',
        "default",
    ]
    call_phase = _top_level_function_block(source, "Move-MrieRawNativePhaseForCall")
    call_transitions = [
        (identity, int(before), int(after))
        for identity, before, after in re.findall(
            r'"([^"]+)" \{\s*if \(\$Phase -ne (\d+)\).*?'
            r"return \[int64\](\d+)",
            call_phase,
            re.IGNORECASE | re.DOTALL,
        )
    ]
    assert call_transitions == [
        ("GetFinalPathNameByHandleW#1", 0, 1),
        ("GetFileInformationByHandleEx#1", 3, 4),
        ("DeviceIoControl#1", 5, 6),
        ("NtQueryEaFile#1", 9, 10),
        ("NtQueryInformationFile#1", 12, 13),
        ("GetFinalPathNameByHandleW#2", 15, 16),
        ("GetFileInformationByHandleEx#2", 18, 19),
    ]

    fact_phase = _top_level_function_block(source, "Move-MrieRawNativePhaseForFact")
    fact_transitions = [
        (fact, int(before), int(after))
        for fact, before, after in re.findall(
            r'"([^"]+)" \{\s*if \(\$Phase -ne (\d+)\).*?'
            r"return \[int64\](\d+)",
            fact_phase,
            re.IGNORECASE | re.DOTALL,
        )
    ]
    assert fact_transitions == [
        ("GetFinalPathNameByHandleW#1|ZERO", 1, 2),
        ("GetFinalPathNameByHandleW#1|BOUND", 2, 3),
        ("GetFileInformationByHandleEx#1|BOOL", 4, 5),
        ("DeviceIoControl#1|BOOL", 6, 7),
        ("DeviceIoControl#1|ERROR_FILE_NOT_FOUND", 8, 9),
        ("NtQueryEaFile#1|SUCCESS", 10, 11),
        ("NtQueryEaFile#1|NO_EAS", 11, 12),
        ("NtQueryInformationFile#1|SUCCESS", 13, 14),
        ("NtQueryInformationFile#1|NO_ALT_NAME", 14, 15),
        ("GetFinalPathNameByHandleW#2|ZERO", 16, 17),
        ("GetFinalPathNameByHandleW#2|BOUND", 17, 18),
        ("GetFileInformationByHandleEx#2|BOOL", 19, 20),
        ("FINAL_PATH", 20, 21),
        ("FILE_ID:0", 21, 22),
        ("FILE_ID:8", 22, 23),
        ("FILE_ID:16", 23, 24),
    ]

    typed_il = _top_level_function_block(source, "Assert-MrieRawTypedIlMethod")
    _assert_tokens_in_order(
        typed_il,
        (
            "$nativeValue = Assert-MrieRawTypedNativeCall",
            "$nativePhase = Move-MrieRawNativePhaseForCall",
            "$targetNativePhase = Move-MrieRawNativePhaseForFact",
            "$fallthroughNativePhase = Move-MrieRawNativePhaseForFact",
        ),
    )
    normalized_typed_il = _normalize_powershell_code(typed_il)
    assert normalized_typed_il.count("if($nativephase-ne24)") == 1
    assert "PROBE_RETURN_NATIVE_PHASE_INCOMPLETE" in typed_il
    assert _powershell_structural_count(
        typed_il, '$guardFact = "file_id:" + $leftParts[1]'
    ) == 1
    assert _powershell_structural_count(
        typed_il, '$securityBranchFact = "file_id:" + $leftParts[1]'
    ) == 1
    assert "REPEATED_FILE_ID_EXACT_EQUALITY_REQUIRED" in typed_il
    assert "REPEATED_FILE_ID_DIRECT_BRANCH_EQUALITY_REFUSED" in typed_il
    assert (
        '-Origin "SECURITY_GUARD" -HasConstant $true -Constant 1 '
        '-Identity "FINAL_PATH"'
    ) in typed_il

    pinvoke_ceiling = _top_level_function_block(
        source, "Get-MrieRawNativePInvokeCeiling"
    )
    expected_pinvoke_ceiling = """
function Get-MrieRawNativePInvokeCeiling {
    return @(
        [ordered]@{
            managed_name = "GetFinalPathNameByHandleW"; mapping_flags = [int64]0x0145; module = "kernel32.dll"; native_name = "GetFinalPathNameByHandleW"
            parameter_flags = @(0, 0, 0, 0)
            signature = "NATIVE::GetFinalPathNameByHandleW|S|U4(CLASS:Microsoft.Win32.SafeHandles.SafeFileHandle,SZARRAY<CHAR>,U4,U4)"
        },
        [ordered]@{
            managed_name = "GetFileInformationByHandleEx"; mapping_flags = [int64]0x0141; module = "kernel32.dll"; native_name = "GetFileInformationByHandleEx"
            parameter_flags = @(0, 0, 0, 0)
            signature = "NATIVE::GetFileInformationByHandleEx|S|BOOLEAN(CLASS:Microsoft.Win32.SafeHandles.SafeFileHandle,I4,SZARRAY<U1>,U4)"
        },
        [ordered]@{
            managed_name = "DeviceIoControl"; mapping_flags = [int64]0x0141; module = "kernel32.dll"; native_name = "DeviceIoControl"
            parameter_flags = @(0, 0, 0, 0, 0, 0, 0, 0)
            signature = "NATIVE::DeviceIoControl|S|BOOLEAN(CLASS:Microsoft.Win32.SafeHandles.SafeFileHandle,U4,I,U4,SZARRAY<U1>,U4,BYREF<U4>,I)"
        },
        [ordered]@{
            managed_name = "NtQueryEaFile"; mapping_flags = [int64]0x0101; module = "ntdll.dll"; native_name = "NtQueryEaFile"
            parameter_flags = @(0, 0, 0, 0, 0, 0, 0, 0, 0)
            signature = "NATIVE::NtQueryEaFile|S|I4(CLASS:Microsoft.Win32.SafeHandles.SafeFileHandle,SZARRAY<U1>,SZARRAY<U1>,U4,BOOLEAN,I,U4,I,BOOLEAN)"
        },
        [ordered]@{
            managed_name = "NtQueryInformationFile"; mapping_flags = [int64]0x0101; module = "ntdll.dll"; native_name = "NtQueryInformationFile"
            parameter_flags = @(0, 0, 0, 0, 0)
            signature = "NATIVE::NtQueryInformationFile|S|I4(CLASS:Microsoft.Win32.SafeHandles.SafeFileHandle,SZARRAY<U1>,SZARRAY<U1>,U4,I4)"
        }
    )
}
""".strip()
    assert _powershell_structural_view(pinvoke_ceiling) == (
        _powershell_structural_view(expected_pinvoke_ceiling)
    )
    pinvoke_records = re.findall(
        r"\[ordered\]\s*@\{(.*?)\n\s*\}",
        pinvoke_ceiling,
        re.IGNORECASE | re.DOTALL,
    )
    assert len(pinvoke_records) == 5
    observed_pinvoke_flags = []
    for record in pinvoke_records:
        name_match = re.search(
            r'managed_name\s*=\s*"([^"]+)"', record, re.IGNORECASE
        )
        flags_match = re.search(
            r"parameter_flags\s*=\s*@\(([^)]*)\)", record, re.IGNORECASE
        )
        assert name_match is not None and flags_match is not None
        observed_pinvoke_flags.append(
            (
                name_match.group(1),
                [int(value.strip()) for value in flags_match.group(1).split(",")],
            )
        )
    assert observed_pinvoke_flags == [
        ("GetFinalPathNameByHandleW", [0, 0, 0, 0]),
        ("GetFileInformationByHandleEx", [0, 0, 0, 0]),
        ("DeviceIoControl", [0, 0, 0, 0, 0, 0, 0, 0]),
        ("NtQueryEaFile", [0, 0, 0, 0, 0, 0, 0, 0, 0]),
        ("NtQueryInformationFile", [0, 0, 0, 0, 0]),
    ]
    metadata = _top_level_function_block(source, "Assert-MrieRawMetadataSemantics")
    assert (
        "$pinvokeParameterFlagsByMethodToken.Add([string]$methodToken, "
        "$hardParameterFlags)"
    ) in metadata
    parameter_ownership = _top_level_function_block(
        source, "Assert-MrieRawParameterOwnership"
    )
    for token in (
        "PINVOKE_PARAMETER_FLAG_CONTRACT_COUNT_REFUSED",
        "PINVOKE_PARAMETER_FLAG_COUNT_MISMATCH",
        "$parameterFlags -ne $expectedFlags[$expectedSequence - 1]",
        "PARAMETER_FLAGS_EXACT_CONTRACT_MISMATCH",
    ):
        assert token in parameter_ownership


def test_raw_call_graph_is_unique_logical_graph_with_typed_multiplicity() -> None:
    source = _source(VERIFIER)
    call_graph = _top_level_function_block(source, "Assert-MrieRawCallGraph")
    assert _normalize_powershell_code(
        "$expectedEdges.Count -ne $CallEdges.Count"
    ) not in _normalize_powershell_code(call_graph)
    _assert_tokens_in_order(
        call_graph,
        (
            '$expectedEdges = @(Get-MrieRawRequiredMember -Dictionary $Contract '
            '-Name "allowed_call_edges" -Context "helper_contract")',
            "$expectedEdges.Count -le 0 -or $expectedEdges.Count -gt 65536",
            "CALL_GRAPH_CONTRACT_EDGE_COUNT_BOUND_REFUSED",
            "$CallEdges.Count -gt 65536",
            "CALL_GRAPH_EDGE_COUNT_BOUND_REFUSED",
            "$observedKeys = [Collections.Generic.List[string]]::new(",
            "$observedSet = [Collections.Generic.HashSet[string]]::new(",
            "if ($observedSet.Add($key)) { $observedKeys.Add($key) }",
            "$expectedKeys = [Collections.Generic.List[string]]::new(",
            "$expectedSet = [Collections.Generic.HashSet[string]]::new(",
            "if (-not $expectedSet.Add($key))",
            "DUPLICATE_CONTRACT_CALL_EDGE_REFUSED",
            "if ($expectedSet.Count -ne $observedSet.Count)",
            "CALL_GRAPH_LOGICAL_EDGE_COUNT_MISMATCH",
            "[string[]]$observedSorted = $observedKeys.ToArray()",
            'Assert-MrieRawActiveDeadline -Stage "CALL_GRAPH_OBSERVED_SORT_BEFORE"',
            "[Array]::Sort($observedSorted, [StringComparer]::Ordinal)",
            'Assert-MrieRawActiveDeadline -Stage "CALL_GRAPH_OBSERVED_SORT_AFTER"',
            "[string[]]$expectedSorted = $expectedKeys.ToArray()",
            'Assert-MrieRawActiveDeadline -Stage "CALL_GRAPH_EXPECTED_SORT_BEFORE"',
            "[Array]::Sort($expectedSorted, [StringComparer]::Ordinal)",
            'Assert-MrieRawActiveDeadline -Stage "CALL_GRAPH_EXPECTED_SORT_AFTER"',
            "CALL_GRAPH_EDGE_CONTRACT_MISMATCH",
            "$adjacency[[string]$token] = "
            "[Collections.Generic.HashSet[uint32]]::new()",
            "if ($adjacency[[string]$caller].Add($callee))",
        ),
    )
    assert "duplicate_call_edge_refused" not in call_graph.casefold()
    exact_logical_key = (
        '$key = "{0:X8}>{1:X8}:{2}" -f [uint32]$edge["caller"], '
        '[uint32]$edge["callee"], [string]$edge["opcode"]'
    )
    normalized_call_graph = _normalize_powershell_code(call_graph)
    normalized_logical_key = _normalize_powershell_code(exact_logical_key)
    assert normalized_call_graph.count(normalized_logical_key) == 2
    observed_edge_loop = _source_slice(
        call_graph,
        "foreach ($edge in $CallEdges)",
        "$expectedKeys = [Collections.Generic.List[string]]::new(",
    )
    expected_edge_loop = _source_slice(
        call_graph,
        "foreach ($edge in $expectedEdges)",
        "if ($expectedSet.Count -ne $observedSet.Count)",
    )
    assert _normalize_powershell_code(observed_edge_loop).count(
        normalized_logical_key
    ) == 1
    assert _normalize_powershell_code(expected_edge_loop).count(
        normalized_logical_key
    ) == 1
    observed_key_flow = [
        line.strip()
        for line in observed_edge_loop.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    assert observed_key_flow == [
        "foreach ($edge in $CallEdges) {",
        'Assert-MrieRawActiveDeadline -Stage "CALL_GRAPH_OBSERVED_EDGE"',
        exact_logical_key,
        "if ($observedSet.Add($key)) { $observedKeys.Add($key) }",
        "}",
    ]
    expected_key_flow = [
        line.strip()
        for line in expected_edge_loop.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    assert expected_key_flow == [
        "foreach ($edge in $expectedEdges) {",
        'Assert-MrieRawActiveDeadline -Stage "CALL_GRAPH_EXPECTED_EDGE"',
        "if ($edge -isnot [Collections.IDictionary]) { "
        'Throw-MrieRawVerifierFault -Code "CALL_EDGE_CONTRACT_OBJECT_REQUIRED" }',
        "Assert-MrieRawExactMembers -Dictionary $edge -Expected "
        '@("callee", "caller", "opcode") '
        '-Context "contract.allowed_call_edges"',
        "if ([string]$edge[\"opcode\"] -notin "
        '@("call", "callvirt", "newobj")) { '
        'Throw-MrieRawVerifierFault -Code "CALL_EDGE_OPCODE_REFUSED" }',
        exact_logical_key,
        "if (-not $expectedSet.Add($key)) { Throw-MrieRawVerifierFault "
        '-Code "DUPLICATE_CONTRACT_CALL_EDGE_REFUSED" -Detail $key }',
        "$expectedKeys.Add($key)",
        "}",
    ]
    assert observed_key_flow[2:4] == [
        exact_logical_key,
        "if ($observedSet.Add($key)) { $observedKeys.Add($key) }",
    ]
    assert expected_key_flow[5:8] == [
        exact_logical_key,
        "if (-not $expectedSet.Add($key)) { Throw-MrieRawVerifierFault "
        '-Code "DUPLICATE_CONTRACT_CALL_EDGE_REFUSED" -Detail $key }',
        "$expectedKeys.Add($key)",
    ]
    call_key_loops = observed_edge_loop + "\n" + expected_edge_loop
    _assert_no_indirect_powershell_mutator(call_key_loops)
    assert _powershell_structural_count(
        call_graph,
        "if ($reachabilityEnqueues -ge $reachabilityEnqueueMaximum) { "
        'Throw-MrieRawVerifierFault -Code '
        '"CALL_GRAPH_REACHABILITY_ENQUEUE_BOUND_REFUSED" }',
    ) == 2
    assert _powershell_structural_count(
        call_graph,
        "if ($topologicalEnqueues -ge $topologicalEnqueueMaximum) { "
        'Throw-MrieRawVerifierFault -Code '
        '"CALL_GRAPH_TOPOLOGICAL_ENQUEUE_BOUND_REFUSED" }',
    ) == 2
    enqueue_lines = [
        (index, line.strip())
        for index, line in enumerate(call_graph.splitlines())
        if re.search(r"\.\s*enqueue\s*\(", line, re.IGNORECASE)
    ]
    assert [line.casefold() for _, line in enqueue_lines] == [
        "$queue.enqueue($probetoken)",
        "$queue.enqueue($target)",
        "$topological.enqueue([uint32]$key)",
        "$topological.enqueue($target)",
    ]
    assert normalized_call_graph.count(".enqueue(") == 4
    reachability_guard = (
        "if ($reachabilityEnqueues -ge $reachabilityEnqueueMaximum) { "
        "Throw-MrieRawVerifierFault -Code "
        '"CALL_GRAPH_REACHABILITY_ENQUEUE_BOUND_REFUSED" }'
    )
    topological_guard = (
        "if ($topologicalEnqueues -ge $topologicalEnqueueMaximum) { "
        "Throw-MrieRawVerifierFault -Code "
        '"CALL_GRAPH_TOPOLOGICAL_ENQUEUE_BOUND_REFUSED" }'
    )
    call_graph_lines = call_graph.splitlines()
    for ordinal, (enqueue_index, _) in enumerate(enqueue_lines):
        previous = enqueue_index - 1
        while previous >= 0 and not call_graph_lines[previous].strip():
            previous -= 1
        assert previous >= 0
        expected_guard = reachability_guard if ordinal < 2 else topological_guard
        assert _powershell_structural_view(
            call_graph_lines[previous]
        ) == _powershell_structural_view(expected_guard)
    _assert_tokens_in_order(
        call_graph,
        (
            "[int64]$reachabilityEnqueueMaximum = [int64]$CallEdges.Count + "
            "[int64]$methodCount + 1",
            "[int64]$reachabilityEnqueues = 0",
            "if ($reachabilityEnqueues -ge $reachabilityEnqueueMaximum)",
            "$queue.Enqueue($ProbeToken)",
            "$reachabilityEnqueues += 1",
            "while ($queue.Count -gt 0)",
            "foreach ($target in $adjacency[[string]$token])",
        ),
    )
    reachability_loop = _source_slice(
        call_graph,
        "while ($queue.Count -gt 0)",
        "if ($reachable.Count -ne $methodCount)",
    )
    _assert_tokens_in_order(
        reachability_loop,
        (
            "foreach ($target in $adjacency[[string]$token])",
            "if ($reachabilityEnqueues -ge $reachabilityEnqueueMaximum)",
            "$queue.Enqueue($target)",
            "$reachabilityEnqueues += 1",
        ),
    )
    topological_setup = _source_slice(
        call_graph,
        "$topological = [Collections.Generic.Queue[uint32]]::new()",
        "$processed = 0",
    )
    _assert_tokens_in_order(
        topological_setup,
        (
            "[int64]$topologicalEnqueueMaximum = [int64]$methodCount",
            "[int64]$topologicalEnqueues = 0",
            "foreach ($key in $indegree.Keys)",
            "if ($topologicalEnqueues -ge $topologicalEnqueueMaximum)",
            "$topological.Enqueue([uint32]$key)",
            "$topologicalEnqueues += 1",
        ),
    )
    topological_scan = _source_slice(
        call_graph,
        "while ($topological.Count -gt 0)",
        "if ($processed -ne $methodCount)",
    )
    _assert_tokens_in_order(
        topological_scan,
        (
            "if ([int]$indegree[[string]$target] -eq 0)",
            "if ($topologicalEnqueues -ge $topologicalEnqueueMaximum)",
            "$topological.Enqueue($target)",
            "$topologicalEnqueues += 1",
        ),
    )

    method_bodies = _top_level_function_block(source, "Read-MrieRawMethodBodies")
    assert (
        '[string]$expected["body_sha256"] -cnotmatch '
        "'^[0-9A-F]{64}$' -or $bodyHash -cne "
        '[string]$expected["body_sha256"]'
    ) in method_bodies
    assert "METHOD_BODY_HASH_CONTRACT_MISMATCH" in method_bodies

    maximum_counts_block = _source_slice(
        method_bodies,
        "$nativeMaximumCounts = [ordered]@{",
        "$nativeBuffers = [ordered]@{",
    )
    assert re.findall(
        r"(?m)^\s*([A-Za-z0-9]+)\s*=\s*\[int64\](\d+)\s*$",
        maximum_counts_block,
        re.IGNORECASE,
    ) == [
        ("GetFinalPathNameByHandleW", "2"),
        ("GetFileInformationByHandleEx", "2"),
        ("DeviceIoControl", "1"),
        ("NtQueryEaFile", "1"),
        ("NtQueryInformationFile", "1"),
    ]
    native_summary = _top_level_function_block(
        source, "Assert-MrieRawTypedNativeSummary"
    )
    for token in (
        '$NativeState["counts"][$name] -ne '
        '[int64]$NativeState["maximum_counts"][$name]',
        "NATIVE_CALL_EXACT_COUNT_NOT_PROVED",
        '$NativeState["native_buffers"]["GetFinalPathNameByHandleW"].Count -ne 2',
        '$NativeState["native_buffers"]["GetFileInformationByHandleEx"].Count -ne 2',
        "REPEATED_NATIVE_READ_BUFFER_BIJECTION_NOT_PROVED",
        '$NativeState["canonical_returns"] -ne 1',
        "EXACT_SINGLE_CANONICAL_PROBE_RETURN_NOT_PROVED",
    ):
        assert token in native_summary
    typed_il = _top_level_function_block(source, "Assert-MrieRawTypedIlMethod")
    assert "$appendCount -ne 13" in typed_il
    _assert_tokens_in_order(
        typed_il,
        (
            'Assert-MrieRawActiveDeadline -Stage "TYPED_IL_METHOD_BEFORE"',
            '$probeToken = [uint32]$Semantics["probe_method_token"]',
            "$CallerToken -eq $probeToken -and",
            "$Instructions.Count -le 0 -or $Instructions.Count -gt "
            "$script:MrieRawProbeDominanceMaximumInstructions",
            "PROBE_TYPED_IL_INSTRUCTION_BOUND_REFUSED",
            "$argumentValues = [Collections.Generic.List[object]]::new(",
            "$initialLocals = [Collections.Generic.List[object]]::new(",
            "$instructionByOffset = @{}",
            "[int64]$maximumEnqueues = ",
            "$pending = [Collections.Generic.List[object]]::new(",
            "$stateByOffset = @{}",
        ),
    )
    dominance = _top_level_function_block(source, "Assert-MrieRawProbeDominance")
    assert "$appendOffsets.Count -ne 13" in dominance
    maximum_instructions_matches = re.findall(
        r"(?im)^\$script:MrieRawProbeDominanceMaximumInstructions\s*=\s*(\d+)\s*$",
        source,
    )
    maximum_entries_matches = re.findall(
        r"(?im)^\$script:MrieRawProbeDominanceMaximumEntries\s*=\s*(\d+)\s*$",
        source,
    )
    assert maximum_instructions_matches == ["1024"]
    assert maximum_entries_matches == ["524800"]
    maximum_instructions = int(maximum_instructions_matches[0])
    maximum_entries = int(maximum_entries_matches[0])
    assert maximum_instructions == 1_024
    assert maximum_entries == 524_800
    assert maximum_entries == maximum_instructions * (maximum_instructions + 1) // 2
    _assert_tokens_in_order(
        dominance,
        (
            "[int64]$instructionCount = $Instructions.Count",
            "$instructionCount -le 0 -or "
            "$instructionCount -gt $script:MrieRawProbeDominanceMaximumInstructions",
            "PROBE_DOMINANCE_INSTRUCTION_BOUND_REFUSED",
            "[int64]$projectedDominanceEntries = "
            "($instructionCount * ($instructionCount + 1L)) / 2L",
            "$projectedDominanceEntries -gt "
            "$script:MrieRawProbeDominanceMaximumEntries",
            "PROBE_DOMINANCE_AGGREGATE_ENTRY_BOUND_REFUSED",
            "$predecessors = @{}",
            "$dominators = @{}",
        ),
    )


def test_publisher_is_create_once_byte_identical_and_dll_last() -> None:
    source = _source(PUBLISHER)
    required = (
        "function Invoke-MrieHelperPublication",
        "mrie.phase3d.native_metadata_helper_source_publication_plan.v1",
        "mrie.phase3d.native_metadata_helper_project_source.v1",
        "mrie.phase3d.native_metadata_helper_publication_manifest.v1",
        "phase3d_cpython_native_metadata_helper_project_source.v1.json",
        "phase3d_cpython_native_metadata_helper_inert_envelope.v1.json",
        "ACCEPTED_NATIVE_METADATA_HELPER_INPUT_CANDIDATE",
        "FileMode]::Open",
        "FileAccess]::Read",
        "FileShare]::Read",
        "FileMode]::CreateNew",
        "FileAccess]::ReadWrite",
        "FileShare]::None",
        "FileOptions]::WriteThrough",
        "Flush($true)",
        "ConvertFrom-MrieCanonicalRecord",
        "mrie.phase3d.native_metadata_helper_raw_verification_result.v1",
        "mrie.phase3d.native_metadata_helper_source_entry_terminal.v1",
        "mrie.phase3d.native_metadata_helper_source_transport_terminal.v1",
        "raw-static-verification",
        "raw-verification-result.json",
        "publication-manifest.json",
        "entry-terminal.json",
        "transport-terminal.json",
        "entry-clock-started.json",
        "entry-clock-accepted.json",
        "accepted_entry_terminal_path",
        "accepted_entry_terminal_byte_count",
        "accepted_entry_terminal_sha256",
        "accepted_transport_terminal_path",
        "accepted_transport_terminal_byte_count",
        "accepted_transport_terminal_sha256",
        "source_payload_byte_count",
        "source_payload_sha256",
        "binary_payload_byte_count",
        "binary_payload_sha256",
        "provenance_payload_byte_count",
        "provenance_payload_sha256",
        "output_source_byte_count",
        "output_source_sha256",
        "output_binary_byte_count",
        "output_binary_sha256",
        "output_provenance_byte_count",
        "output_provenance_sha256",
        "FINAL_SOURCE_REPROOF_FAILED",
        "FINAL_EVIDENCE_REPROOF_FAILED",
        "POST_WRITE_PATH_OR_IDENTITY_REPROOF_FAILED",
        "PRE_MANIFEST_OUTPUT_REPROOF_FAILED",
        "This does not claim atomic OPEN_REPARSE_POINT safety",
        "not atomic no-follow or concurrent-mutation sealing",
    )
    for token in required:
        assert token in source
    assert source.index("$payloadIndexes = @(0, 2, 1)") < source.index("$manifestText = ")
    manifest_source = source[source.index("$manifestText = ") :]
    manifest_members = (
        '{"accepted_entry_terminal":',
        ',"accepted_helper_input_evidence":',
        ',"accepted_transport_terminal":',
        ',"accepted_verification_result":',
        ',"action_id":',
        ',"attempt_count":',
        ',"byte_identical":',
        ',"compile_load_reflect_invoke":',
        ',"expected_outcome":',
        ',"mode":',
        ',"outputs":',
        ',"payload_identities":',
        ',"schema_version":',
        ',"source_envelope":',
    )
    member_positions = [manifest_source.index(member) for member in manifest_members]
    member_positions.append(manifest_source.rindex(',"status":'))
    assert member_positions == sorted(member_positions)
    assert '"schema":"mrie.phase3d.native_metadata_helper_publication_manifest.v1"' not in source
    assert (
        '"schema_version":"mrie.phase3d.native_metadata_helper_publication_manifest.v1"'
        in source
    )
    output_object_source = source[
        source.index("$outputJson.Add(") : source.index("$status = if")
    ]
    output_members = ('{"byte_count":', ',"name":', ',"path":', ',"sha256":')
    output_positions = [output_object_source.index(member) for member in output_members]
    assert output_positions == sorted(output_positions)
    payload_object_source = source[
        source.index("$payloadJson.Add(") : source.index("$status = if")
    ]
    payload_members = ('{"byte_count":', ',"name":', ',"sha256":')
    payload_positions = [payload_object_source.index(member) for member in payload_members]
    assert payload_positions == sorted(payload_positions)

    expected_plan_key_arrays = _powershell_assignment_array_spans(
        source, "expectedPlanKeys"
    )
    assert len(expected_plan_key_arrays) == 1
    assert _powershell_owner_name(
        _powershell_callable_spans(source), expected_plan_key_arrays[0][0]
    ) == "Invoke-MrieHelperPublication"
    assert _powershell_literal_array_values(
        source, expected_plan_key_arrays[0], "'"
    ) == [
        "schema_version",
        "action_id",
        "attempt_count",
        "mode",
        "source_envelope_path",
        "source_envelope_byte_count",
        "source_envelope_sha256",
        "accepted_verification_result_path",
        "accepted_verification_result_byte_count",
        "accepted_verification_result_sha256",
        "accepted_entry_terminal_path",
        "accepted_entry_terminal_byte_count",
        "accepted_entry_terminal_sha256",
        "accepted_transport_terminal_path",
        "accepted_transport_terminal_byte_count",
        "accepted_transport_terminal_sha256",
        "accepted_helper_input_evidence_path",
        "accepted_helper_input_evidence_byte_count",
        "accepted_helper_input_evidence_sha256",
        "accepted_helper_input_status",
        "source_payload_byte_count",
        "source_payload_sha256",
        "binary_payload_byte_count",
        "binary_payload_sha256",
        "provenance_payload_byte_count",
        "provenance_payload_sha256",
        "output_source_path",
        "output_source_byte_count",
        "output_source_sha256",
        "output_provenance_path",
        "output_provenance_byte_count",
        "output_provenance_sha256",
        "output_binary_path",
        "output_binary_byte_count",
        "output_binary_sha256",
        "result_path",
        "result_pending_path",
        "expected_outcome",
        "bounds",
    ]
    payload_index_arrays = _powershell_assignment_array_spans(source, "payloadIndexes")
    assert len(payload_index_arrays) == 1
    assert _powershell_owner_name(
        _powershell_callable_spans(source), payload_index_arrays[0][0]
    ) == "Invoke-MrieHelperPublication"
    assert _powershell_integer_array_values(source, payload_index_arrays[0]) == [0, 2, 1]
    exact_retained_output_record = """
$retainedOutputs.Add([ordered]@{
    stream = $createdStream
    name = $record.name
    path = $created.path
    byte_count = $created.byte_count
    sha256 = $created.sha256
})
""".strip()
    exact_publication_record = """
$publications.Add([ordered]@{
    byte_count = $output.byte_count
    name = $output.name
    path = $output.path
    sha256 = $output.sha256
})
""".strip()
    assert _powershell_structural_count(source, exact_retained_output_record) == 1
    assert _powershell_structural_count(source, exact_publication_record) == 1
    assert _powershell_code_owner_inventory(
        source, r"\$retainedoutputs\b"
    ) == {"Invoke-MrieHelperPublication": 6}
    assert _powershell_code_owner_inventory(
        source, r"\$publications\b"
    ) == {"Invoke-MrieHelperPublication": 3}
    _assert_tokens_in_order(
        source,
        (
            "$payloadIndexes = @(0, 2, 1)",
            "$created = New-MrieCreateOnceOutput",
            "$retainedOutputs.Add([ordered]@{",
            "$outputReadback = Read-MrieBoundedStreamBytes -Stream $output.stream",
            "$publications.Add([ordered]@{",
            "$publicationOutputArray = ConvertTo-MrieListArray -List $publications",
            "publication_outputs = $publicationOutputArray",
        ),
    )
    for lease_name in (
        "verificationLease",
        "entryTerminalLease",
        "transportTerminalLease",
        "helperInputLease",
    ):
        assert f"${lease_name}.bytes" in source
        assert re.search(
            rf"lease\s*=\s*\${re.escape(lease_name)}\b",
            source,
            re.IGNORECASE,
        )
        assert f"-Disposable ${lease_name}.stream" in source
    assert "-Stream $evidenceReproof.lease.stream" in source
    assert "terminal_commit_is_final_linearization -ne $false" in source
    assert "terminal_commit_is_final_linearization -ne $true" in source
    folded_source = source.casefold()
    assert "convertfrom-json" not in folded_source
    for token in (
        "Assembly]::Load",
        "Assembly.Load",
        "LoadFrom(",
        "LoadFile(",
        "Add-Type",
        "Invoke-Expression",
        "Start-Process",
        "Remove-Item",
        "Set-Content",
        "Out-File",
        "Compiler",
    ):
        assert token.casefold() not in folded_source
    assert re.search(
        r"(?im)(?:^|[|;&])\s*(?:&\s*)?['\"]?"
        r"(?:[A-Za-z0-9_.-]+\\)?"
        r"(?:add-type|invoke-expression|iex|start-process|saps|"
        r"remove-item|rm|del|erase|rd|ri|set-content|sc|out-file)"
        r"['\"]?(?=\s|$)",
        source,
    ) is None
    assert re.search(
        r"\[\s*system\.net\.[^\]]+\]",
        source,
        re.IGNORECASE,
    ) is None


def test_publisher_manifest_uses_pending_flush_move_and_final_readback() -> None:
    source = _source(PUBLISHER)
    terminal = _powershell_function_block(source, "Publish-MrieTerminalManifest")
    normalized_source = _normalize_powershell_code(source)
    normalized_terminal = _normalize_powershell_code(terminal)
    file_mode_inventory = _powershell_code_capture_values(
        source, r"\[system\.io\.filemode\]\s*::\s*([A-Za-z]+)"
    )
    assert file_mode_inventory == ["Open", "CreateNew", "CreateNew", "Open"]
    ordered = (
        "$pendingPath = Get-MrieFullPath -Path $PendingPath",
        "$expectedPendingPath = Get-MrieFullPath -Path ($FinalPath + '.pending')",
        "-Mode ([System.IO.FileMode]::CreateNew)",
        "Write-MrieStreamBytes -Stream $pendingStream -Bytes $Bytes",
        "Flush-MrieStreamDurably -Stream $pendingStream",
        "MRIE_HELPER_PUBLICATION_TERMINAL_PENDING_READBACK_MISMATCH",
        "Move-MrieFileNoReplace -Source $pendingPath -Destination $FinalPath",
        "-Mode ([System.IO.FileMode]::Open)",
        "MRIE_HELPER_PUBLICATION_TERMINAL_FINAL_READBACK_MISMATCH",
        "MRIE_HELPER_PUBLICATION_TERMINAL_FINAL_STATE_UNPROVED",
    )
    positions = [terminal.index(token) for token in ordered]
    assert positions == sorted(positions)
    for exact_token, expected_count in (
        ("[System.IO.File]::Move($Source, $Destination)", 1),
        ("-PendingPath $plannedResultPendingPath", 1),
        ("Test-MrieFileExists -Path $pendingPath", 2),
        ("Test-MrieFileExists -Path $FinalPath", 3),
    ):
        owner = normalized_terminal if "Test-MrieFileExists" in exact_token else normalized_source
        assert owner.count(_normalize_powershell_code(exact_token)) == expected_count
    assert _powershell_structural_count(source, '"result_pending_path"') == 3
    assert (
        "if ($pendingLength -ne $Bytes.LongLength -or\n"
        "                (Test-MrieFileExists -Path $FinalPath) -or\n"
        "                (Test-MrieDirectoryExists -Path $FinalPath))"
    ) in terminal
    exact_post_move_state = (
        "if ((Test-MrieFileExists -Path $pendingPath) -or\n"
        "            (Test-MrieDirectoryExists -Path $pendingPath) -or\n"
        "            -not (Test-MrieFileExists -Path $FinalPath) -or\n"
        "            (Test-MrieDirectoryExists -Path $FinalPath))"
    )
    exact_final_state = (
        "if ((Test-MrieFileExists -Path $pendingPath) -or\n"
        "                (Test-MrieDirectoryExists -Path $pendingPath) -or\n"
        "                -not (Test-MrieFileExists -Path $FinalPath) -or\n"
        "                (Test-MrieDirectoryExists -Path $FinalPath))"
    )
    assert normalized_terminal.count(
        _normalize_powershell_code(exact_post_move_state)
    ) == 1
    assert normalized_terminal.count(
        _normalize_powershell_code(exact_final_state)
    ) == 1
    _assert_tokens_in_order(
        terminal,
        (
            "MRIE_HELPER_PUBLICATION_TERMINAL_PRE_MOVE_REPROOF_FAILED",
            "Move-MrieFileNoReplace -Source $pendingPath -Destination $FinalPath",
            exact_post_move_state,
            "MRIE_HELPER_PUBLICATION_TERMINAL_MOVE_STATE_REFUSED",
            "$finalReadback = Read-MrieBoundedStreamBytes",
            exact_final_state,
            "MRIE_HELPER_PUBLICATION_TERMINAL_FINAL_STATE_UNPROVED",
        ),
    )
    assert "remove-item" not in terminal.casefold()
    assert re.search(
        r"filemode\]\s*::\s*create\s*\)", terminal, re.IGNORECASE
    ) is None
    assert _normalize_powershell_code(
        "New-MrieCreateOnceOutput -Path $plannedResultPath"
    ) not in normalized_source
    assert terminal.index(
        "MRIE_HELPER_PUBLICATION_TERMINAL_FINAL_STATE_UNPROVED"
    ) < terminal.index("return [ordered]@{")


def test_publisher_deadline_brackets_every_direct_synchronous_primitive() -> None:
    source = _source(PUBLISHER)
    assert _powershell_invocation_inventory(source) == []
    static_records = _powershell_static_member_records(source)
    assert all(
        raw == f"[{type_name}]::{member}"
        for type_name, member, _, _, raw in static_records
    )
    static_counts: dict[str, int] = {}
    for type_name, member, _, _, _ in static_records:
        key = f"{type_name}.{member}"
        static_counts[key] = static_counts.get(key, 0) + 1
    assert static_counts == {
        "System.IO.Directory.Exists": 1,
        "System.IO.File.Exists": 1,
        "System.IO.File.GetAttributes": 1,
        "System.IO.File.Move": 1,
        "System.IO.FileAccess.Read": 2,
        "System.IO.FileAccess.ReadWrite": 2,
        "System.IO.FileAttributes.Directory": 9,
        "System.IO.FileAttributes.ReparsePoint": 8,
        "System.IO.FileMode.CreateNew": 2,
        "System.IO.FileMode.Open": 2,
        "System.IO.FileOptions.SequentialScan": 2,
        "System.IO.FileOptions.WriteThrough": 2,
        "System.IO.FileShare.None": 2,
        "System.IO.FileShare.Read": 2,
        "System.IO.FileStream.new": 1,
        "System.IO.Path.Combine": 1,
        "System.IO.Path.DirectorySeparatorChar": 5,
        "System.IO.Path.GetDirectoryName": 1,
        "System.IO.Path.GetFullPath": 2,
        "System.IO.Path.IsPathRooted": 1,
    }
    assert _powershell_code_owner_inventory(
        source, r"\[system\.io\.fileattributes\]\s*::\s*directory\b"
    ) == {
        "Assert-MrieNoReparseAncestors": 3,
        "Assert-MrieRetainedReadLeaseIdentity": 1,
        "Invoke-MrieHelperPublication": 1,
        "New-MrieCreateOnceOutput": 2,
        "Publish-MrieTerminalManifest": 2,
    }
    assert _powershell_code_owner_inventory(
        source, r"\[system\.io\.fileattributes\]\s*::\s*reparsepoint\b"
    ) == {
        "Assert-MrieNoReparseAncestors": 2,
        "Assert-MrieRetainedReadLeaseIdentity": 1,
        "Invoke-MrieHelperPublication": 1,
        "New-MrieCreateOnceOutput": 2,
        "Publish-MrieTerminalManifest": 2,
    }
    complete_instance_records = _powershell_complete_instance_call_records(source)
    assert len(complete_instance_records) == 58
    assert _canonical_inventory_sha256(complete_instance_records) == (
        "10CDC8DF90AE7D37EF3A15FEF8DC9C09AD20396F30844618B98F6BFDE0F5FBCC"
    )
    instance_members = [
        member for _, member, _, _, _ in complete_instance_records
    ]
    instance_member_counts = {
        member: instance_members.count(member) for member in sorted(set(instance_members))
    }
    assert instance_member_counts == {
        "Add": 10,
        "Append": 20,
        "Compare": 1,
        "ComputeHash": 1,
        "Contains": 2,
        "Dispose": 1,
        "Flush": 1,
        "GetBytes": 2,
        "GetString": 2,
        "IsInstanceOfType": 1,
        "Read": 1,
        "ReadByte": 1,
        "Replace": 1,
        "Sort": 1,
        "Split": 1,
        "StartsWith": 1,
        "Substring": 1,
        "ToArray": 1,
        "ToCharArray": 1,
        "ToString": 4,
        "TrimEnd": 2,
        "TrimStart": 1,
        "Write": 1,
    }
    publisher_code = _powershell_semantic_code_view(source)
    assert re.search(
        r"\[\s*(?:io|system\.io)\.(?:fileinfo|filesysteminfo)\s*\]|"
        r"\bnew-object\b|"
        r"\bpsobject\b|"
        r"\[\s*(?:system\.)?(?:reflection|activator|type)\b|"
        r"\.\s*(?:invoke|createdelegate)\s*\(|"
        r"\b(?:assemblyloadcontext|appdomain|nativelibrary|loadlibrary|"
        r"getprocaddress|scriptblock|powershell|runspace|add-type|iex|"
        r"start-process|invoke-webrequest|invoke-restmethod)\b|"
        r"\[\s*system\.net\.",
        publisher_code,
        re.IGNORECASE | re.ASCII,
    ) is None
    direct_primitives = {
        "Join-MriePath": "[System.IO.Path]::Combine($Parts)",
        "Get-MrieParentPath": "[System.IO.Path]::GetDirectoryName($Path)",
        "Test-MrieFileExists": "[System.IO.File]::Exists($Path)",
        "Test-MrieDirectoryExists": "[System.IO.Directory]::Exists($Path)",
        "Get-MrieFileAttributes": "[System.IO.File]::GetAttributes($Path)",
        "Open-MrieFileStream": "[System.IO.FileStream]::new(",
        "Get-MrieStreamLength": "$Stream.Length",
        "Set-MrieStreamPosition": "$Stream.Position = $Position",
        "Read-MrieStreamChunk": "$Stream.Read($Buffer, $Offset, $Count)",
        "Read-MrieStreamByte": "$Stream.ReadByte()",
        "Write-MrieStreamBytes": "$Stream.Write($Bytes, 0, $Bytes.Length)",
        "Flush-MrieStreamDurably": "$Stream.Flush($true)",
        "Move-MrieFileNoReplace": "[System.IO.File]::Move($Source, $Destination)",
        "ConvertTo-MrieUtf8Bytes": ".GetBytes($Value)",
        "ConvertFrom-MrieUtf8Bytes": ".GetString($Bytes)",
        "ConvertTo-MrieAsciiBytes": "ASCII.GetBytes($Value)",
        "ConvertFrom-MrieAsciiBytes": "ASCII.GetString($Bytes, $Offset, $Count)",
        "ConvertFrom-MrieBase64": "[System.Convert]::FromBase64String($Value)",
        "ConvertTo-MrieBase64": "[System.Convert]::ToBase64String($Bytes)",
        "Invoke-MrieRegexEscape": "[regex]::Escape($Value)",
        "Invoke-MrieRegexMatch": "[regex]::Match(",
        "ConvertTo-MrieListArray": "$List.ToArray()",
        "Join-MrieStringList": "[string]::Join(',', $array)",
        "Get-MrieSha256HexFromBytes": "$sha.ComputeHash($Bytes)",
    }
    assert len(direct_primitives) == 24
    for function_name, primitive in direct_primitives.items():
        block = _powershell_function_block(source, function_name)
        _assert_primitive_immediately_deadline_bracketed(
            block,
            primitive,
        )

    additional_primitives = (
        ("Get-MrieFullPath", "[System.IO.Path]::IsPathRooted($Path)"),
        ("Get-MrieFullPath", "[System.IO.Path]::GetFullPath($Path)"),
        ("Resolve-MrieFullPath", "[System.IO.Path]::GetFullPath($Path)"),
        ("ConvertFrom-MrieCanonicalEnvelope", "[long]::TryParse("),
        ("Read-MrieCanonicalJsonValue", "[long]::TryParse("),
        ("ConvertTo-MrieJsonString", "$builder.ToString()"),
        ("ConvertTo-MrieJsonInteger", "$Value.ToString("),
        ("ConvertTo-MrieCanonicalJson", "$integer.ToString("),
        ("Read-MrieCanonicalJsonString", "$stringBuilder.ToString()"),
    )
    assert len(additional_primitives) == 9
    assert len(direct_primitives) + len(additional_primitives) == 33
    for function_name, primitive in additional_primitives:
        block = _powershell_function_block(source, function_name)
        _assert_primitive_immediately_deadline_bracketed(
            block,
            primitive,
        )

    direct_operation_owners = {
        "[System.IO.Path]::Combine(": "Join-MriePath",
        "[System.IO.Path]::GetDirectoryName(": "Get-MrieParentPath",
        "[System.IO.File]::Exists(": "Test-MrieFileExists",
        "[System.IO.Directory]::Exists(": "Test-MrieDirectoryExists",
        "[System.IO.File]::GetAttributes(": "Get-MrieFileAttributes",
        "[System.IO.FileStream]::new(": "Open-MrieFileStream",
        "[System.IO.File]::Move(": "Move-MrieFileNoReplace",
        ".ReadByte()": "Read-MrieStreamByte",
        "$Stream.Read(": "Read-MrieStreamChunk",
        "$Stream.Write(": "Write-MrieStreamBytes",
        "$Stream.Position =": "Set-MrieStreamPosition",
        "$Stream.Length": "Get-MrieStreamLength",
        ".Flush($true)": "Flush-MrieStreamDurably",
        "[System.Convert]::FromBase64String(": "ConvertFrom-MrieBase64",
        "[System.Convert]::ToBase64String(": "ConvertTo-MrieBase64",
        "[regex]::Escape(": "Invoke-MrieRegexEscape",
        "[regex]::Match(": "Invoke-MrieRegexMatch",
        ".ToArray()": "ConvertTo-MrieListArray",
        "[string]::Join(": "Join-MrieStringList",
        ".ComputeHash(": "Get-MrieSha256HexFromBytes",
        "[System.Text.UTF8Encoding]::new($false, $true).GetBytes(": (
            "ConvertTo-MrieUtf8Bytes"
        ),
        "[System.Text.UTF8Encoding]::new($false, $true).GetString(": (
            "ConvertFrom-MrieUtf8Bytes"
        ),
        "[System.Text.Encoding]::ASCII.GetBytes(": "ConvertTo-MrieAsciiBytes",
        "[System.Text.Encoding]::ASCII.GetString(": "ConvertFrom-MrieAsciiBytes",
    }
    assert len(direct_operation_owners) == 24
    for primitive, owner in direct_operation_owners.items():
        owner_block = _powershell_function_block(source, owner)
        normalized_primitive = _normalize_powershell_code(primitive)
        assert _normalize_powershell_code(source).count(
            normalized_primitive
        ) == _normalize_powershell_code(owner_block).count(normalized_primitive)
    full_path_owners = (
        _powershell_function_block(source, "Get-MrieFullPath")
        + _powershell_function_block(source, "Resolve-MrieFullPath")
    )
    normalized_full_path = _normalize_powershell_code(
        "[System.IO.Path]::GetFullPath("
    )
    assert _normalize_powershell_code(source).count(
        normalized_full_path
    ) == _normalize_powershell_code(full_path_owners).count(normalized_full_path)
    assert len(direct_operation_owners) + 1 == 25

    # The per-helper brackets above are not enough: each governed primitive
    # must have one complete executable-surface owner inventory, including the
    # two shared primitive forms.  This closes the decoy-helper loophole.
    primitive_owner_inventory = {
        r"\[system\.io\.path\]\s*::\s*combine\s*\(": ["Join-MriePath"],
        r"\[system\.io\.path\]\s*::\s*getdirectoryname\s*\(": [
            "Get-MrieParentPath"
        ],
        r"\[system\.io\.file\]\s*::\s*exists\s*\(": ["Test-MrieFileExists"],
        r"\[system\.io\.directory\]\s*::\s*exists\s*\(": [
            "Test-MrieDirectoryExists"
        ],
        r"\[system\.io\.file\]\s*::\s*getattributes\s*\(": [
            "Get-MrieFileAttributes"
        ],
        r"\[system\.io\.filestream\]\s*::\s*new\s*\(": [
            "Open-MrieFileStream"
        ],
        r"\$stream\s*\.\s*length\b": ["Get-MrieStreamLength"],
        r"\$stream\s*\.\s*position\s*=": ["Set-MrieStreamPosition"],
        r"\$stream\s*\.\s*read\s*\(": ["Read-MrieStreamChunk"],
        r"\$stream\s*\.\s*readbyte\s*\(": ["Read-MrieStreamByte"],
        r"\$stream\s*\.\s*write\s*\(": ["Write-MrieStreamBytes"],
        r"\$stream\s*\.\s*flush\s*\(\s*\$true\s*\)": [
            "Flush-MrieStreamDurably"
        ],
        r"\[system\.io\.file\]\s*::\s*move\s*\(": [
            "Move-MrieFileNoReplace"
        ],
        r"\[system\.text\.utf8encoding\]\s*::\s*new\s*\(\s*\$false\s*,\s*\$true\s*\)\s*\.\s*getbytes\s*\(": [
            "ConvertTo-MrieUtf8Bytes"
        ],
        r"\[system\.text\.utf8encoding\]\s*::\s*new\s*\(\s*\$false\s*,\s*\$true\s*\)\s*\.\s*getstring\s*\(": [
            "ConvertFrom-MrieUtf8Bytes"
        ],
        r"\[system\.text\.encoding\]\s*::\s*ascii\s*\.\s*getbytes\s*\(": [
            "ConvertTo-MrieAsciiBytes"
        ],
        r"\[system\.text\.encoding\]\s*::\s*ascii\s*\.\s*getstring\s*\(": [
            "ConvertFrom-MrieAsciiBytes"
        ],
        r"\[system\.convert\]\s*::\s*frombase64string\s*\(": [
            "ConvertFrom-MrieBase64"
        ],
        r"\[system\.convert\]\s*::\s*tobase64string\s*\(": [
            "ConvertTo-MrieBase64"
        ],
        r"\[regex\]\s*::\s*escape\s*\(": ["Invoke-MrieRegexEscape"],
        r"\[regex\]\s*::\s*match\s*\(": ["Invoke-MrieRegexMatch"],
        r"\.\s*toarray\s*\(": ["ConvertTo-MrieListArray"],
        r"\[string\]\s*::\s*join\s*\(": ["Join-MrieStringList"],
        r"\.\s*computehash\s*\(": ["Get-MrieSha256HexFromBytes"],
        r"\[system\.io\.path\]\s*::\s*ispathrooted\s*\(": [
            "Get-MrieFullPath"
        ],
        r"\[system\.io\.path\]\s*::\s*getfullpath\s*\(": [
            "Get-MrieFullPath",
            "Resolve-MrieFullPath",
        ],
        r"\[long\]\s*::\s*tryparse\s*\(": [
            "ConvertFrom-MrieCanonicalEnvelope",
            "Read-MrieCanonicalJsonValue",
        ],
        r"\$builder\s*\.\s*tostring\s*\(": ["ConvertTo-MrieJsonString"],
        r"\$value\s*\.\s*tostring\s*\(": ["ConvertTo-MrieJsonInteger"],
        r"\$integer\s*\.\s*tostring\s*\(": ["ConvertTo-MrieCanonicalJson"],
        r"\$stringbuilder\s*\.\s*tostring\s*\(": [
            "Read-MrieCanonicalJsonString"
        ],
    }
    assert sum(len(owners) for owners in primitive_owner_inventory.values()) == 33
    for primitive, owners in primitive_owner_inventory.items():
        assert _powershell_code_owner_names(source, primitive) == owners

    file_api_owners = [
        "Open-MrieRetainedReadLease",
        "New-MrieCreateOnceOutput",
        "Publish-MrieTerminalManifest",
        "Publish-MrieTerminalManifest",
    ]
    for type_name, values in (
        ("filemode", ["Open", "CreateNew", "CreateNew", "Open"]),
        ("fileaccess", ["Read", "ReadWrite", "ReadWrite", "Read"]),
        ("fileshare", ["Read", "None", "None", "Read"]),
        ("fileoptions", ["SequentialScan", "WriteThrough", "WriteThrough", "SequentialScan"]),
    ):
        pattern = rf"\[system\.io\.{type_name}\]\s*::\s*([A-Za-z]+)"
        assert _powershell_code_capture_values(source, pattern) == values
        assert _powershell_code_owner_names(source, pattern) == file_api_owners

    open_block = _powershell_function_block(source, "Open-MrieFileStream")
    assert open_block.index("[System.IO.FileStream]::new(") < open_block.index(
        "Assert-MriePublicationDeadline\n            return $opened"
    )
    assert "Close-MrieDisposable -Disposable $opened -PreservePrimary" in open_block
    for parser_name in (
        "ConvertFrom-MrieCanonicalEnvelope",
        "ConvertFrom-MrieCanonicalRecord",
        "ConvertTo-MrieCanonicalJson",
    ):
        parser_block = _powershell_function_block(source, parser_name)
        assert _normalize_powershell_code(parser_block).count(
            "assert-mriepublicationdeadline"
        ) >= 4


def test_publisher_interface_matches_entry_contract() -> None:
    source = _source(PUBLISHER)
    callables = _powershell_callable_spans(source)
    top_level_callables = [
        span
        for span in callables
        if _powershell_brace_depth_at(_powershell_code_view(source), 0, span[3]) == 0
    ]
    assert [(kind, scope, name) for kind, scope, name, *_ in top_level_callables] == [
        ("function", "", "Invoke-MrieHelperPublication")
    ]
    outer = top_level_callables[0]
    import_prefix = source[: outer[3]]
    assert all(
        not line.strip() or line.lstrip().startswith("#")
        for line in import_prefix.splitlines()
    )
    assert _powershell_outer_param_names(source, outer) == [
        "SourceEnvelopePath",
        "Plan",
        "AttemptRoot",
        "WorkRoot",
        "DisposableRoot",
        "EvidenceRoot",
        "MonotonicDeadlineTicks",
    ]
    assert _powershell_direct_ordered_return_keys(source, outer) == [
        "expected_refusal",
        "publication_outputs",
        "result_byte_count",
        "result_path",
        "result_sha256",
        "status",
    ]


def test_git_and_security_gate_are_exact_path_scoped_for_binary() -> None:
    attributes = _source(ATTRIBUTES)
    gate = _source(SECURITY_GATE)
    dll_path = "/scripts/phase3d_cpython_native_metadata_helper.dll"
    envelope_path = (
        "/docs/manifests/phase3d_cpython_native_metadata_helper_project_source.v1.json"
    )
    dll_attribute_lines = [
        line for line in attributes.splitlines() if line.startswith(dll_path + " ")
    ]
    envelope_attribute_lines = [
        line for line in attributes.splitlines() if line.startswith(envelope_path + " ")
    ]
    assert len(dll_attribute_lines) == 1
    exact_attributes = [
        "-text",
        "-eol",
        "-filter",
        "-diff",
        "-merge",
        "-ident",
        "-working-tree-encoding",
    ]
    assert dll_attribute_lines[0].split() == [dll_path, *exact_attributes]
    assert len(envelope_attribute_lines) == 1
    assert envelope_attribute_lines[0].split() == [envelope_path, *exact_attributes]
    helper_attribute_block = _source_slice(
        gate,
        "$helperAttributeNames = @(",
        "$effectiveHelperAttributes = @(",
    )
    assert _normalize_powershell_code(gate).count("$helperattributenames=@(") == 1
    assert _normalize_powershell_code(gate).count(
        "$effectivehelperattributes=@("
    ) == 1
    assert _normalize_powershell_code(gate).count(
        "$expectedeffectivehelperattributes=@("
    ) == 1
    helper_attribute_names = [
        "text",
        "eol",
        "filter",
        "diff",
        "merge",
        "ident",
        "working-tree-encoding",
    ]
    helper_attribute_name_arrays = _powershell_assignment_array_spans(
        gate, "helperAttributeNames"
    )
    assert len(helper_attribute_name_arrays) == 1
    assert _powershell_literal_array_values(
        gate, helper_attribute_name_arrays[0], '"'
    ) == helper_attribute_names
    helper_attribute_flow = _source_slice(
        gate,
        "$helperAttributeNames = @(",
        "$worktreeOutput = @(",
    )
    helper_attribute_variable_mentions = [
        line.strip()
        for line in helper_attribute_flow.splitlines()
        if any(
            name.casefold() in line.casefold()
            for name in (
                "helperAttributeNames",
                "effectiveHelperAttributes",
                "expectedEffectiveHelperAttributes",
            )
        )
    ]
    assert helper_attribute_variable_mentions == [
        "$helperAttributeNames = @(",
        "$effectiveHelperAttributes = @(",
        "& git check-attr @helperAttributeNames -- `",
        "$expectedEffectiveHelperAttributes = @(",
        "foreach ($helperAttributeName in $helperAttributeNames) {",
        "if ($effectiveHelperAttributes.Count -ne "
        "$expectedEffectiveHelperAttributes.Count) {",
        "for ($attributeIndex = 0; "
        "$attributeIndex -lt $expectedEffectiveHelperAttributes.Count; "
        "$attributeIndex += 1) {",
        "[string]$effectiveHelperAttributes[$attributeIndex],",
        "[string]$expectedEffectiveHelperAttributes[$attributeIndex],",
    ]
    global_helper_attribute_variable_mentions = [
        line.strip()
        for line in gate.splitlines()
        if any(
            name.casefold() in line.casefold()
            for name in (
                "helperAttributeNames",
                "effectiveHelperAttributes",
                "expectedEffectiveHelperAttributes",
            )
        )
    ]
    assert global_helper_attribute_variable_mentions == (
        helper_attribute_variable_mentions
    )
    for helper_attribute_variable in (
        "helperAttributeNames",
        "effectiveHelperAttributes",
        "expectedEffectiveHelperAttributes",
    ):
        assert len(
            re.findall(
                rf"(?im)^\s*\${re.escape(helper_attribute_variable)}\s*=",
                gate,
            )
        ) == 1
    _assert_no_indirect_powershell_mutator(helper_attribute_flow)
    _assert_tokens_in_order(
        helper_attribute_flow,
        (
            "$helperAttributeNames = @(",
            "$effectiveHelperAttributes = @(",
            "& git check-attr @helperAttributeNames -- `",
            "$expectedEffectiveHelperAttributes = @(",
            "if ($effectiveHelperAttributes.Count -ne "
            "$expectedEffectiveHelperAttributes.Count)",
            "for ($attributeIndex = 0; "
            "$attributeIndex -lt $expectedEffectiveHelperAttributes.Count",
            "[string]$effectiveHelperAttributes[$attributeIndex]",
            "[string]$expectedEffectiveHelperAttributes[$attributeIndex]",
        ),
    )
    effective_block = _source_slice(
        gate,
        "$effectiveHelperAttributes = @(",
        "$worktreeOutput = @(",
    )
    assert (
        "& git check-attr @helperAttributeNames -- `\n"
        "            $helperEnvelopeRelativePath `\n"
        "            $helperDllRelativePath"
    ) in effective_block
    assert (
        "foreach ($helperAttributePath in "
        "@($helperEnvelopeRelativePath, $helperDllRelativePath))"
    ) in effective_block
    assert "foreach ($helperAttributeName in $helperAttributeNames)" in effective_block
    assert '"${helperAttributePath}: ${helperAttributeName}: unset"' in effective_block
    exact_expected_attribute_order = (
        "$expectedEffectiveHelperAttributes = @(\n"
        "        foreach ($helperAttributePath in "
        "@($helperEnvelopeRelativePath, $helperDllRelativePath)) {\n"
        "            foreach ($helperAttributeName in $helperAttributeNames) {\n"
        '                "${helperAttributePath}: ${helperAttributeName}: unset"\n'
        "            }\n"
        "        }\n"
        "    )"
    )
    assert effective_block.count(exact_expected_attribute_order) == 1
    exact_effective_attribute_comparison = (
        "for ($attributeIndex = 0; "
        "$attributeIndex -lt $expectedEffectiveHelperAttributes.Count; "
        "$attributeIndex += 1) {\n"
        "        if (-not [string]::Equals(\n"
        "                [string]$effectiveHelperAttributes[$attributeIndex],\n"
        "                [string]$expectedEffectiveHelperAttributes[$attributeIndex],\n"
        "                [StringComparison]::Ordinal\n"
        "            )) {\n"
        '            throw "A later Git-attribute rule overrides the exact helper '
        'path contract."\n'
        "        }\n"
        "    }"
    )
    assert effective_block.count(exact_effective_attribute_comparison) == 1
    assert (
        "$effectiveHelperAttributes.Count -ne "
        "$expectedEffectiveHelperAttributes.Count"
    ) in effective_block
    assert "[StringComparison]::Ordinal" in effective_block
    expected_effective_results = [
        f"{path}: {attribute}: unset"
        for path in (
            envelope_path.removeprefix("/"),
            dll_path.removeprefix("/"),
        )
        for attribute in helper_attribute_names
    ]
    assert expected_effective_results == [
        "docs/manifests/phase3d_cpython_native_metadata_helper_project_source.v1.json: text: unset",
        "docs/manifests/phase3d_cpython_native_metadata_helper_project_source.v1.json: eol: unset",
        "docs/manifests/phase3d_cpython_native_metadata_helper_project_source.v1.json: filter: unset",
        "docs/manifests/phase3d_cpython_native_metadata_helper_project_source.v1.json: diff: unset",
        "docs/manifests/phase3d_cpython_native_metadata_helper_project_source.v1.json: merge: unset",
        "docs/manifests/phase3d_cpython_native_metadata_helper_project_source.v1.json: ident: unset",
        "docs/manifests/phase3d_cpython_native_metadata_helper_project_source.v1.json: working-tree-encoding: unset",
        "scripts/phase3d_cpython_native_metadata_helper.dll: text: unset",
        "scripts/phase3d_cpython_native_metadata_helper.dll: eol: unset",
        "scripts/phase3d_cpython_native_metadata_helper.dll: filter: unset",
        "scripts/phase3d_cpython_native_metadata_helper.dll: diff: unset",
        "scripts/phase3d_cpython_native_metadata_helper.dll: merge: unset",
        "scripts/phase3d_cpython_native_metadata_helper.dll: ident: unset",
        "scripts/phase3d_cpython_native_metadata_helper.dll: working-tree-encoding: unset",
    ]
    assert len(set(expected_effective_results)) == 14
    helper_envelope_assignments = re.findall(
        r'(?im)^\s*\$helperenveloperelativepath\s*=\s*"([^"]+)"\s*$',
        gate,
    )
    helper_dll_assignments = re.findall(
        r'(?im)^\s*\$helperdllrelativepath\s*=\s*"([^"]+)"\s*$',
        gate,
    )
    assert helper_envelope_assignments == [
        "docs/manifests/phase3d_cpython_native_metadata_helper_project_source.v1.json"
    ]
    assert helper_dll_assignments == [
        "scripts/phase3d_cpython_native_metadata_helper.dll"
    ]
    exact_path_variable_code_counts = {
        "helperEnvelopeRelativePath": 5,
        "helperDllRelativePath": 8,
        "helperAttributeNames": 2,
        "effectiveHelperAttributes": 3,
        "expectedEffectiveHelperAttributes": 4,
    }
    for variable, expected_count in exact_path_variable_code_counts.items():
        assert len(
            _powershell_code_matches(gate, rf"\${re.escape(variable)}\b")
        ) == expected_count
        assert len(
            _powershell_code_matches(
                gate,
                rf"(?m)^\s*\${re.escape(variable)}\s*(?:[+*/-]?=|\+\+|--)",
            )
        ) == 1
    assert len(_powershell_code_matches(gate, r"@helperattributenames\b")) == 1
    # The two canonical attribute path interpolations and the later Git
    # exclusion are executable double-quoted strings, so the lexer correctly
    # masks their interiors; bind their raw spellings separately and exactly.
    assert gate.count('"/$helperEnvelopeRelativePath "') == 1
    assert gate.count('"/$helperDllRelativePath "') == 1
    assert gate.count('":(exclude)$helperDllRelativePath"') == 1
    assert not re.search(
        r"\b(?:set|new|clear|remove)-variable\b|"
        r"\b(?:variable|alias):",
        _powershell_semantic_code_view(gate),
        re.IGNORECASE | re.ASCII,
    )
    assert not re.search(
        r"(?m)&\s*(?:\$|\(|\[|\{)|(?:^|[;|{}])\s*\.\s*[^\s;|{}]+",
        _powershell_semantic_code_view(gate),
        re.IGNORECASE | re.ASCII,
    )
    gate_contract_scope = _powershell_code_view(gate)[
        gate.index("$helperEnvelopeRelativePath =") : gate.index("$worktreeOutput = @(")
    ]
    assert not re.search(
        r"\b(?:set|new|clear|remove)-variable\b|\b(?:variable|alias):",
        gate_contract_scope,
        re.IGNORECASE | re.ASCII,
    )
    assert dll_path.removeprefix("/") in gate
    assert envelope_path.removeprefix("/") in gate
    assert re.search(r"\*\.dll", gate, re.IGNORECASE) is None
    assert SCHEMA in gate
    assert "base64.b64decode" in gate
    assert "base64.b64encode" in gate
    assert "SHA256" in gate.upper()
    for token in (
        "git check-attr",
        "expectedEffectiveHelperAttributes",
        "A tracked DLL outside the exact helper path is prohibited.",
        "git log --all --format=fuller --patch --no-ext-diff --text --",
        ":(exclude)$helperDllRelativePath",
        "git rev-list --objects --all --",
        "cat-file blob",
        "helperHistoryBinaryScannerBody",
        "scan_binary",
    ):
        assert token in gate
    dll_scanner_branch = gate[
        gate.index("if normalized_path == helper_dll_path:") : gate.index(
            'if normalized_path == "requirements.lock":'
        )
    ]
    assert dll_scanner_branch.index("scan_binary") < dll_scanner_branch.index("continue")
    assert dll_scanner_branch.index("continue") < dll_scanner_branch.index(
        'payload.decode("utf-8", errors="strict")'
    )
    pin_mentions = [
        match.start()
        for match in re.finditer(r"helpergatepins", gate, re.IGNORECASE)
    ]
    assert pin_mentions
    assert any("UNSET" in gate[max(0, offset - 2_000) : offset + 2_000] for offset in pin_mentions)

    exact_path_bindings = (
        '$helperEnvelopeRelativePath = "docs/manifests/'
        'phase3d_cpython_native_metadata_helper_project_source.v1.json"\n'
        '$helperSourceRelativePath = "scripts/'
        'phase3d_cpython_native_metadata_helper.cs"\n'
        '$helperDllRelativePath = "scripts/'
        'phase3d_cpython_native_metadata_helper.dll"\n'
        '$helperProvenanceRelativePath = "docs/manifests/'
        'phase3d_cpython_native_metadata_helper_build_provenance.json"'
    )
    assert _powershell_structural_count(gate, exact_path_bindings) == 1
    exact_pin_block = (
        "$helperGatePins = [ordered]@{\n"
        '    schema = "mrie.phase3d.native_metadata_helper_gate_pins.v1"\n'
        '    state = "UNSET"\n'
        '    envelope_sha256 = "UNSET"\n'
        '    source_sha256 = "UNSET"\n'
        '    dll_sha256 = "UNSET"\n'
        '    provenance_sha256 = "UNSET"\n'
        '    verification_result_sha256 = "UNSET"\n'
        '    entry_terminal_sha256 = "UNSET"\n'
        '    transport_terminal_sha256 = "UNSET"\n'
        '    helper_input_acceptance_sha256 = "UNSET"\n'
        '    publication_manifest_sha256 = "UNSET"\n'
        '    published_source_sha256 = "UNSET"\n'
        '    published_provenance_sha256 = "UNSET"\n'
        '    published_dll_sha256 = "UNSET"\n'
        "}"
    )
    assert _powershell_structural_count(gate, exact_pin_block) == 1

    controlled_arrays = _powershell_assignment_array_spans(
        gate, "helperControlledPaths"
    )
    assert len(controlled_arrays) == 1
    assert _powershell_array_variable_values(gate, controlled_arrays[0]) == [
        "helperEnvelopeRelativePath",
        "helperSourceRelativePath",
        "helperDllRelativePath",
        "helperProvenanceRelativePath",
    ]
    immutable_variables = (
        "helperEnvelopeRelativePath",
        "helperSourceRelativePath",
        "helperDllRelativePath",
        "helperProvenanceRelativePath",
        "helperAttributeNames",
        "helperControlledPaths",
        "helperGatePins",
    )
    gate_code = _powershell_joined_code_view(gate)
    for variable in immutable_variables:
        token = rf"\$(?:{re.escape(variable)}|\{{{re.escape(variable)}\}})"
        assignments = re.findall(
            rf"{token}\s*(?:=|\+=|-=|\*=|/=|%=|\+\+|--)",
            gate_code,
            re.IGNORECASE | re.ASCII,
        )
        assert assignments == [("$" + variable + " =").casefold()], (
            variable,
            assignments,
        )
        assert re.search(
            rf"{token}\s*(?:\[|\.)[^\r\n=]*(?:=|\+=|-=|\*=|/=|\.add\s*\()|"
            rf"\b(?:foreach|param)\s*\([^)]*{token}",
            gate_code,
            re.IGNORECASE | re.ASCII,
        ) is None
        assert all(
            raw.casefold() == ("$" + variable).casefold()
            for raw, name, _, _, _ in _powershell_variable_tokens(gate)
            if _powershell_variable_leaf_name(name).casefold() == variable.casefold()
        )
        splat_records = _powershell_sensitive_splat_inventory(gate, variable)
        if variable == "helperAttributeNames":
            assert splat_records == [
                (
                    "@helperAttributeNames",
                    "<TOP_LEVEL>",
                    585_629,
                    11_765,
                    "& git check-attr @helperAttributeNames -- `",
                )
            ]
        else:
            assert splat_records == []
    assert re.search(
        r"(?m)(?:^|[;|{}])\s*(?:set-variable|sv|set)\b[^\r\n]*"
        r"(?:helperEnvelopeRelativePath|helperSourceRelativePath|"
        r"helperDllRelativePath|helperProvenanceRelativePath|"
        r"helperAttributeNames|helperControlledPaths|helperGatePins)",
        gate_code,
        re.IGNORECASE | re.ASCII,
    ) is None


def test_all_four_surfaces_refuse_expansive_execution_primitives() -> None:
    entry = _source(ENTRY)
    verifier = _source(VERIFIER)
    publisher = _source(PUBLISHER)
    powershell_forbidden = (
        r"\b(?:invoke-webrequest|iwr|invoke-restmethod|irm|"
        r"set-executionpolicy|start-bitstransfer|invoke-expression|iex|"
        r"invoke-command|icm|start-process|saps|stop-process|add-type|"
        r"new-object|import-module|new-module|start-job|wait-job|"
        r"receive-job|remove-job|new-pssession|enter-pssession|"
        r"exit-pssession)\b|"
        r"\[\s*(?:system\.)?environment\s*\]\s*::\s*"
        r"(?:exit|failfast)\s*\(|"
        r"\$host\s*\.\s*setshouldexit\s*\(|"
        r"\$executioncontext\s*\.\s*host\s*\.\s*setshouldexit\s*\(|"
        r"\[\s*system\.diagnostics\.process\s*\]|"
        r"\[\s*system\.net\.|\[\s*uri\s*\]|"
        r"\b(?:webclient|httpclient|socket|tcpclient|udpclient|dns)\b|"
        r"\[\s*(?:system\.)?reflection\.assembly\s*\]\s*::\s*"
        r"(?:load|loadfrom|loadfile|unsafeloadfrom|loadmodule)\b|"
        r"\b(?:assemblyloadcontext|appdomain|activator|nativelibrary|"
        r"loadlibrary|getprocaddress|scriptblock|runspace|runspacepool|"
        r"pssession|managementobject|wmiclass|registrykey)\b|"
        r"\.\s*(?:invoke|createdelegate|getnewclosure|"
        r"invokewithcontext|addscript|addcommand)\s*\("
    )
    for source in (entry, verifier, publisher):
        assert re.search(
            powershell_forbidden,
            _powershell_semantic_code_view(source),
            re.IGNORECASE | re.ASCII,
        ) is None
        assert all(
            ord(character) < 128 for character in _powershell_code_view(source)
        )

    entry_exits = _powershell_code_matches(entry, r"\bexit\b")
    assert len(entry_exits) == 1
    exit_start = entry_exits[0].start()
    exit_end = entry.find("\n", exit_start)
    if exit_end < 0:
        exit_end = len(entry)
    assert re.fullmatch(
        r"(?i)exit\s+\$ExitCode\s*", entry[exit_start:exit_end]
    )
    assert not _powershell_code_view(entry[exit_end:]).strip()
    assert not _powershell_code_matches(verifier, r"\bexit\b")
    assert not _powershell_code_matches(publisher, r"\bexit\b")

    transport = _source(TRANSPORT)
    javascript_code = _javascript_code_view(transport)
    assert re.search(
        r"\b(?:eval|Function|Reflect|require|Worker|WebAssembly)\b|"
        r"\b(?:exec|execFile|execSync|fork|spawnSync)\s*\(|"
        r"\b(?:fetch|XMLHttpRequest|WebSocket)\s*\(|"
        r"\bprocess\s*(?:\?\.|\.)\s*(?:exit|abort|reallyExit)\s*\(|"
        r"\b(?:__proto__|prototype)\s*(?:=|\[)",
        javascript_code,
        re.ASCII,
    ) is None
    assert "\\u" not in javascript_code and "\\x" not in javascript_code


def test_rule103_noncanonical_command_heads_and_compound_invocations_refuse() -> None:
    for path in (ENTRY, VERIFIER, PUBLISHER, SECURITY_GATE):
        assert _powershell_noncanonical_command_head_records(_source(path)) == []

    for sample, expected_kind in (
        ("% { $_ }", "PUNCTUATION_ALIAS"),
        ("? { $_ }", "PUNCTUATION_ALIAS"),
        ("7z.exe archive.7z", "DIGIT_LEADING_HEAD"),
        ("7-zip.exe archive.7z", "DIGIT_LEADING_HEAD"),
        ("tool.exe argument", "CANONICAL_PREFIX_NONCANONICAL_SUFFIX"),
        ("tool@name argument", "CANONICAL_PREFIX_NONCANONICAL_SUFFIX"),
        ("tool/child argument", "CANONICAL_PREFIX_NONCANONICAL_SUFFIX"),
        ("tool(argument)", "CANONICAL_PREFIX_NONCANONICAL_SUFFIX"),
        ("tool[0]", "CANONICAL_PREFIX_NONCANONICAL_SUFFIX"),
    ):
        records = _powershell_noncanonical_command_head_records(sample)
        assert records
        assert records[0][0] == expected_kind

    assert _powershell_noncanonical_command_head_records("$value = 7") == []
    assert _powershell_noncanonical_command_head_records("$items[0] % 2") == []
    assert _powershell_noncanonical_command_head_records("$flag ? 1 : 0") == []

    for sample in (
        "& $commands[0]",
        ". $path\\child.ps1",
        "& 'git'suffix",
        "& $object.Path",
        '& "git".ToString()',
    ):
        with pytest.raises(AssertionError):
            _powershell_invocation_inventory(sample)

    scoped_variable_sample = (
        "function Test-MrieScopedVariable {\n"
        "    param($NativeState, $helperGatePins)\n"
        "    $local:NativeState['counts'] = 1\n"
        "    $script:helperGatePins['state'] = 'changed'\n"
        "}\n"
    )
    assert [
        record[0]
        for record in _powershell_sensitive_variable_inventory(
            scoped_variable_sample, "NativeState"
        )
    ] == ["$NativeState", "$local:NativeState"]
    assert [
        record[0]
        for record in _powershell_sensitive_variable_inventory(
            scoped_variable_sample, "helperGatePins"
        )
    ] == ["$helperGatePins", "$script:helperGatePins"]
    splat_sample = (
        "Invoke-MrieInternal @NativeState\n"
        "Invoke-MrieInternal @local:NativeState\n"
    )
    assert [
        record[0]
        for record in _powershell_sensitive_splat_inventory(
            splat_sample, "NativeState"
        )
    ] == ["@NativeState", "@local:NativeState"]


def test_rule103_command_grammar_and_transport_capabilities_are_globally_closed() -> None:
    entry_param_contract = _powershell_top_level_param_contract_records(
        _source(ENTRY)
    )
    assert entry_param_contract == [
        (
            "Mode",
            (
                "parameter(mandatory=$true)",
                "validateset('inert_toolchain_rehearsal',"
                "'raw_static_verification',"
                "'canonical_byte_identical_publication')",
                "string",
            ),
        ),
        (
            "ActionId",
            (
                "parameter(mandatory=$true)",
                "validatepattern('^[0-9a-f]{32}$')",
                "string",
            ),
        ),
        (
            "AttemptCount",
            (
                "parameter(mandatory=$true)",
                "validaterange(1,999999)",
                "int",
            ),
        ),
        (
            "PlanSha256",
            (
                "parameter(mandatory=$true)",
                "validatepattern('^[0-9a-f]{64}$')",
                "string",
            ),
        ),
    ]
    verifier_source = _source(VERIFIER)
    verifier_span = next(
        span
        for span in _powershell_callable_spans(verifier_source)
        if span[2] == "Invoke-MrieHelperRawVerification"
    )
    assert _powershell_outer_param_contract_records(
        verifier_source, verifier_span
    ) == [
        ("SourceEnvelopePath", ("parameter(mandatory=$true)", "string")),
        ("Plan", ("parameter(mandatory=$true)", "collections.idictionary")),
        ("AttemptRoot", ("parameter(mandatory=$true)", "string")),
        ("WorkRoot", ("parameter(mandatory=$true)", "string")),
        ("EvidenceRoot", ("parameter(mandatory=$true)", "string")),
        (
            "MonotonicDeadlineTicks",
            ("parameter(mandatory=$true)", "int64"),
        ),
    ]
    publisher_source = _source(PUBLISHER)
    publisher_span = next(
        span
        for span in _powershell_callable_spans(publisher_source)
        if span[2] == "Invoke-MrieHelperPublication"
    )
    assert _powershell_outer_param_contract_records(
        publisher_source, publisher_span
    ) == [
        ("SourceEnvelopePath", ("parameter(mandatory=$true)", "string")),
        (
            "Plan",
            ("parameter(mandatory=$true)", "system.collections.idictionary"),
        ),
        ("AttemptRoot", ("parameter(mandatory=$true)", "string")),
        ("WorkRoot", ("parameter(mandatory=$true)", "string")),
        (
            "DisposableRoot",
            ("parameter(mandatory=$false)", "allownull()", "string"),
        ),
        ("EvidenceRoot", ("parameter(mandatory=$true)", "string")),
        (
            "MonotonicDeadlineTicks",
            ("parameter(mandatory=$true)", "long"),
        ),
    ]

    for invalid_param_block in (
        "param($Expected, ${Injected})",
        "param($Expected, $script:Injected)",
        "param($Expected, $Injected = 1)",
        "param([ValidateScript({ throw 'changed' })][string]$Expected)",
        "param([Parameter(Mandatory=$true)][Alias('Injected')]"
        "[string]$Expected)",
        "param([Parameter(Mandatory=$true)]"
        "[System.Management.Automation.AliasAttribute('Injected')]"
        "[string]$Expected)",
        "param([Parameter(Mandatory=$true)][string]$Expected "
        "[string]$Injected)",
        "param([Parameter(Mandatory=$true)][string]$Expected; "
        "[Parameter(Mandatory=$true)][string]$Injected)",
    ):
        with pytest.raises(AssertionError):
            _powershell_param_names_from_opening(
                invalid_param_block,
                invalid_param_block.index("("),
            )
    anonymous_return = (
        "function Test-MrieReturn {\n"
        "    & {\n"
        "        return [ordered]@{ A = 1 }\n"
        "    }\n"
        "}\n"
    )
    anonymous_span = _powershell_callable_spans(anonymous_return)[0]
    with pytest.raises(
        AssertionError,
        match="Anonymous or unrecognized executable script block",
    ):
        _powershell_direct_ordered_return_keys(anonymous_return, anonymous_span)
    for dynamic_member in (
        "$x.'Add'(1)\n",
        "$x.$member(1)\n",
        "$x.$?\n",
        "$x.$$\n",
        "$x.$^\n",
        "$x.$1\n",
        "$x.$($member)(1)\n",
        "$x.($member)(1)\n",
        "'abc'.'GetType'()\n",
        "return 'abc'.'GetType'()\n",
        '"abc".\'GetType\'()\n',
        "[DateTime]::$member\n",
        "[DateTime]::$($member)\n",
        "[DateTime]::'Now'\n",
        "[DateTime]::($member)\n",
    ):
        assert _powershell_dynamic_member_selector_records(dynamic_member)
    assert _powershell_dynamic_member_selector_records("$x = . $path\n") == []
    assert _powershell_dynamic_member_selector_records("return . $path\n") == []
    assert _powershell_dynamic_member_selector_records("1..($count)\n") == []

    for governed_path, expected_count, expected_sha256 in (
        (
            ENTRY,
            115,
            "07F6A49BAC2CF5CD5C471CD559D240536C815527DD705CBDBCBF9B0808F7B95C",
        ),
        (
            VERIFIER,
            348,
            "79DE02AD13F5A3FD61C7D74BDA5EF8CCED4CC9788A38EA60F08920576553DA64",
        ),
        (
            SECURITY_GATE,
            555,
            "F94D2B21A4381FEC2B3C5B1C8339F6B8366EE7260B99B08437C3072EA7BB0336",
        ),
    ):
        complete_calls = _powershell_complete_instance_call_records(
            _source(governed_path)
        )
        assert len(complete_calls) == expected_count
        assert _canonical_inventory_sha256(complete_calls) == expected_sha256
    bare_head_identities = {
        ENTRY: (
            1731,
            "BB8B1AA8329EE4460D66A0C358E69AE819A452F21DAFAF5F64F06D6487CA4511",
        ),
        VERIFIER: (
            3978,
            "42897B953CBF26DD7C9DF71345EE188D73FDBF994E28E5210191F69C0A65A984",
        ),
        PUBLISHER: (
            1323,
            "A237F36B565E1014169601005B34F9FEEF0A37108798C13D0B1F226ED2A6D4DD",
        ),
        SECURITY_GATE: (
            2958,
            "C46982F7A5542F6BBA90EBB5B85EBFDF8B7F646E3E1F6BBF2874D537E8042DAE",
        ),
    }
    complete_member_identities = {
        ENTRY: (
            1288,
            "0EA9FB079AAC2A51F6EEED8ACA312B291DA0751D577380919D018796E5A19F90",
        ),
        VERIFIER: (
            1204,
            "A6A725682A0E350C102C5BA455BE2C2EB5EE61F8F08712C8E2C68B99AFF1A5EA",
        ),
        PUBLISHER: (
            757,
            "57A2BD4388A9C887B12EB122867AE5E58FF3C270FE44CE67982F3C23A42B45B5",
        ),
        SECURITY_GATE: (
            2898,
            "2139512F1B8B2B963C37B9D5507F49E39601541668ACCD6F868BCD63DF5B5267",
        ),
    }
    for governed_path, (expected_count, expected_sha256) in bare_head_identities.items():
        records = _powershell_bare_command_head_inventory(_source(governed_path))
        assert len(records) == expected_count
        assert _canonical_inventory_sha256(records) == expected_sha256
    for governed_path, (
        expected_count,
        expected_sha256,
    ) in complete_member_identities.items():
        records = _powershell_complete_member_records(_source(governed_path))
        assert len(records) == expected_count
        assert _canonical_inventory_sha256(records) == expected_sha256
    for governed_path in (ENTRY, VERIFIER, PUBLISHER, SECURITY_GATE):
        assert _powershell_dynamic_member_selector_records(
            _source(governed_path)
        ) == []

    assert _powershell_invocation_inventory("$x = . $path\n") == [
        ("DOT_SOURCE", "VARIABLE", "$path", 5)
    ]
    assert _powershell_invocation_inventory("return . ${script:path}\n") == [
        ("DOT_SOURCE", "VARIABLE", "${script:path}", 7)
    ]
    continued_pathspec = "& git -- path `\n    .\n"
    assert _powershell_invocation_inventory(continued_pathspec) == [
        ("CALL", "BARE", "git", 0)
    ]
    assert _powershell_invocation_inventory("$x = git status\n") == []
    assert _powershell_executable_word_offsets("$x = git status\n", "git") == [5]
    assert _powershell_bare_command_head_inventory("$x = git status\n") == [
        ("git", "BARE", "<TOP_LEVEL>", 5)
    ]
    assert _powershell_invocation_inventory("git clean -fd\n") == []
    assert _powershell_executable_word_offsets("git clean -fd\n", "git") == [0]
    assert _powershell_bare_command_head_inventory("git clean -fd\n") == [
        ("git", "BARE", "<TOP_LEVEL>", 0)
    ]
    assert _powershell_bare_command_head_inventory("return git status\n") == [
        ("return", "LANGUAGE", "<TOP_LEVEL>", 0),
        ("git", "BARE", "<TOP_LEVEL>", 7),
    ]
    qualified_mutator = "Microsoft.PowerShell.Utility\\Set-Variable"
    assert _powershell_bare_command_head_inventory(
        qualified_mutator + " -Name x -Value y\n"
    ) == [(qualified_mutator, "BARE", "<TOP_LEVEL>", 0)]
    assert _powershell_invocation_inventory("& " + qualified_mutator + " x y\n") == [
        ("CALL", "BARE", qualified_mutator, 0)
    ]
    for direct_path_command in (
        ".\\tool.ps1",
        "./tool.ps1",
        "C:\\path\\tool.exe",
        "\\\\server\\share\\tool.exe",
        "//server/share/tool.exe",
        "\\Windows\\System32\\tool.exe",
        "/Windows/System32/tool.exe",
        "~\\tool.ps1",
        "~/tool.ps1",
        "C:tool.exe",
        "C:folder\\tool.exe",
        "FileSystem::C:\\path\\tool.exe",
        "Env:tool.exe",
    ):
        assert _powershell_direct_path_command_records(
            direct_path_command + " argument\n"
        ) == [(direct_path_command, 0)]
        with pytest.raises(AssertionError):
            _powershell_invocation_inventory("& " + direct_path_command + "\n")

    gate = _source(SECURITY_GATE)
    assert _powershell_direct_path_command_records(gate) == []
    gate_sensitive_identities = {
        "helperEnvelopeRelativePath": (
            6,
            "F09A4B7333F9062EC98B123B0B2F6E40878E23B42722BE9C583888F57B0A288E",
        ),
        "helperSourceRelativePath": (
            3,
            "482A59A2C8F436AACCB63CF766A324CD8C83AFAEA147A61BDDF85B7A89A8C700",
        ),
        "helperDllRelativePath": (
            10,
            "EC55ECB49433EE5B47A96ED2B7AB7D4625231412F70E559DF53FB6BFB31271BB",
        ),
        "helperProvenanceRelativePath": (
            3,
            "AC559D4755A4A47C3FDEFF6829840331BE20E2CD44DE9906950332D9EE18C68E",
        ),
        "helperAttributeNames": (
            2,
            "001FDEF3B54DBBA95401D6952042CAADC412F6FBE961278F385A135AA0C76F0A",
        ),
        "effectiveHelperAttributes": (
            3,
            "ACA61188F004EC0061F514F10CBF40F82CFE6FDB3D4F60B31AAB3EE4F488CC02",
        ),
        "expectedEffectiveHelperAttributes": (
            4,
            "BC2B8E9DDC704C606017002B5C448F0C49F488F684BE783DA7D58FD5838341A2",
        ),
        "helperControlledPaths": (
            2,
            "509805A1BF2E37181A1415EE4C4CB59EC7D8A596B7F665295CF47B4340E79CAA",
        ),
        "helperGatePins": (
            3,
            "6C66A1F4DBFBBE751945400FE6C09BBF626D87DC032853C6548A0E0266533678",
        ),
    }
    for variable, (expected_count, expected_sha256) in gate_sensitive_identities.items():
        records = _powershell_sensitive_variable_inventory(gate, variable)
        assert len(records) == expected_count
        assert _canonical_inventory_sha256(records) == expected_sha256
    gate_invocations = _powershell_invocation_inventory(gate)
    gate_bare_heads = _powershell_bare_command_head_inventory(gate)
    gate_git_words = _powershell_executable_word_offsets(gate, "git")
    gate_git_invocations = [
        record
        for record in gate_invocations
        if record[2].strip("'\"").casefold() == "git"
    ]
    assert len(gate_git_words) == 10
    assert len(gate_git_invocations) == 10
    assert all(record[0] == "CALL" for record in gate_git_invocations)
    assert all(
        not (head.casefold() == "git" and kind == "BARE")
        for head, kind, _, _ in gate_bare_heads
    )
    gate_code = _powershell_joined_code_view(gate)
    assert all(
        re.search(r"&\s*$", gate_code[max(0, offset - 16) : offset], re.ASCII)
        is not None
        for offset in gate_git_words
    )
    for forbidden_command in (
        "set-variable",
        "sv",
        "set",
        "new-variable",
        "nv",
        "remove-variable",
        "rv",
        "clear-variable",
        "clv",
    ):
        assert all(
            head.rsplit("\\", 1)[-1].casefold() != forbidden_command.casefold()
            for head, _, _, _ in gate_bare_heads
        )
        assert all(
            target.strip("'\"").rsplit("\\", 1)[-1].casefold()
            != forbidden_command.casefold()
            for _, _, target, _ in gate_invocations
        )
    assert re.search(r"(?i)(?:alias|variable):", gate_code) is None
    assert re.search(
        r"(?i)\[\s*ref\s*\]\s*\$(?:helperControlledPaths|helperGatePins)\b",
        gate_code,
    ) is None
    assert re.search(
        r"(?i)\$(?:helperControlledPaths|helperGatePins)\s*\.\s*"
        r"(?:Add|Clear|Insert|Remove|RemoveAt|Reverse|Sort)\s*\(",
        gate_code,
    ) is None
    assert re.search(
        r"(?i)\$(?:helperControlledPaths|helperGatePins)\s*\[[^\]]+\]\s*=",
        gate_code,
    ) is None

    transport = _source(TRANSPORT)
    transport_code = _javascript_code_view(transport)
    bracket_pairs = _javascript_bracket_pair_records(transport)
    assert len(bracket_pairs) == 79
    assert _canonical_inventory_sha256(bracket_pairs) == (
        "3C6D184C74F8FA1C0D25F9B3BB84BAF663394F39ECB24901E40DB5782D5A8262"
    )
    computed_members = _javascript_computed_member_records(transport)
    assert len(computed_members) == 28
    assert _canonical_inventory_sha256(computed_members) == (
        "4AED2FD243C1CD13D3DA97DCA930AA49717DAD0D96C27D48870F733B7C18FFC9"
    )
    runtime_keys = _javascript_runtime_key_construction_records(transport)
    assert runtime_keys == []
    assert _canonical_inventory_sha256(runtime_keys) == (
        "4F53CDA18C2BAA0C0354BB5F9A3ECBE5ED12AB4D8E11BA873C2F11161202B945"
    )
    assert _javascript_sensitive_capability_inventory(transport) == [
        ("IDENTIFIER", "prototype", 22794),
        ("IDENTIFIER", "call", 22819),
        ("IDENTIFIER", "prototype", 23218),
        ("IDENTIFIER", "call", 23243),
    ]
    for chain_offset in (22787, 23211):
        assert transport[
            chain_offset : chain_offset + len("Object.prototype.hasOwnProperty.call")
        ] == "Object.prototype.hasOwnProperty.call"
    assert _javascript_slash_inventory(transport) == [
        ("REGEX", 9038, 9054, "/^[0-9a-f]{32}$/"),
        ("REGEX", 9546, 9562, "/^[0-9A-F]{64}$/"),
        ("REGEX", 64125, 64134, "/^0{64}$/"),
    ]
    for forbidden_identifier in (
        "process",
        "module",
        "require",
        "getBuiltinModule",
        "createRequire",
        "eval",
        "Function",
        "Reflect",
        "WebAssembly",
        "Worker",
        "fetch",
        "Deno",
        "Bun",
    ):
        assert re.findall(
            rf"(?<![A-Za-z0-9_$]){re.escape(forbidden_identifier)}"
            rf"(?![A-Za-z0-9_$])",
            transport_code,
            re.ASCII,
        ) == []
    assert [
        match.start()
        for match in re.finditer(r"\bglobalThis\b", transport_code, re.ASCII)
    ] == [5169, 5469]
    assert transport[5169 : 5169 + len("globalThis")] == "globalThis"
    assert transport[5469 : 5469 + len("globalThis")] == "globalThis"
    assert [
        match.start()
        for match in re.finditer(
            r"\bimport\s*\.\s*meta\b", transport_code, re.ASCII
        )
    ] == [1399]
    assert transport[1399 : 1399 + len("import.meta.url")] == "import.meta.url"
    assert re.search(r"\bimport\s*\(", transport_code, re.ASCII) is None
    assert "node:module" not in transport
    assert [
        (match.group("member"), match.start("member"))
        for match in re.finditer(
            r"\.\s*(?P<member>call|apply|bind)\s*\(",
            transport_code,
            re.ASCII,
        )
    ] == [("call", 22819), ("call", 23243)]
    assert re.search(
        r"[\"'](?:constructor|prototype|__proto__)[\"']",
        transport,
        re.IGNORECASE | re.ASCII,
    ) is None


@pytest.fixture(scope="module", autouse=True)
def _rule103_frozen_source_snapshots_have_no_closing_identity_drift():
    yield
    for path, (expected_byte_count, expected_sha256) in (
        _GOVERNED_SOURCE_IDENTITIES.items()
    ):
        closing_raw = _read_final_drift_snapshot(path)
        snapshot = _FROZEN_SOURCE_SNAPSHOTS[path]
        assert len(closing_raw) == expected_byte_count
        assert closing_raw == snapshot.raw
        assert hashlib.sha256(closing_raw).hexdigest().upper() == expected_sha256
        assert closing_raw.decode("utf-8", errors="strict") == snapshot.text
