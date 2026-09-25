"""Offline contract tests for the dedicated IR-S1 verification gate."""

from __future__ import annotations

import ast
import base64
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path
from unittest import mock

from mrie import __version__
from mrie.doctor import (
    CURRENT_CANDIDATE_PHASE_ANCHORS,
    CURRENT_CANDIDATE_STATUS,
    CURRENT_CHECKPOINT,
    CURRENT_PHASE_SUBSTRING,
)

ROOT = Path(__file__).resolve().parents[1]
CHECK_SCRIPT = ROOT / "scripts/check.ps1"
SECURITY_SCRIPT = ROOT / "scripts/security_check.ps1"
COORDINATOR_SCRIPT = ROOT / "scripts/invoke_ir_r1_offline_verification.ps1"
BROKER_SCRIPT = ROOT / "scripts/ir_r1_no_egress_broker.ps1"
ADVERSARIAL_TEST = ROOT / "tests/test_ir_s1_boundary_adversarial.py"
CURRENT_PHASE = ROOT / "docs/CURRENT_PHASE.md"
POWERSHELL = (
    Path(os.environ["SYSTEMROOT"]) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
)
WINDOWS_POWERSHELL_ENV = {
    "PSModuleAnalysisCachePath": os.devnull,
    "SystemDrive": os.environ["SYSTEMDRIVE"],
    "SystemRoot": os.environ["SYSTEMROOT"],
    "WINDIR": os.environ["WINDIR"],
}
WINDOWS_PROCESS_COMMAND_LINE_LIMIT = 32_767
POWERSHELL_COMMAND_INVENTORY_PROGRAM = r"""
$path = [Console]::In.ReadToEnd()
if ([string]::IsNullOrWhiteSpace($path)) {
    throw "PowerShell parse path is unavailable."
}
$tokens = $null
$errors = $null
$tree = [System.Management.Automation.Language.Parser]::ParseFile(
    $path, [ref]$tokens, [ref]$errors
)
if (@($errors).Count -ne 0) {
    throw "PowerShell parse failed."
}
$commandAsts = @(
    $tree.FindAll(
        { param($node) $node -is [System.Management.Automation.Language.CommandAst] },
        $true
    )
)
if (@($commandAsts | Where-Object { $null -eq $_.GetCommandName() }).Count -ne 0) {
    throw "PowerShell command inventory contains an unresolved command."
}
$commands = @(
    $commandAsts | ForEach-Object { $_.GetCommandName() } | Sort-Object -Unique
)
$commands | ForEach-Object { [Console]::Out.WriteLine($_) }
"""
POWERSHELL_RUNTIME_GUARD_AST_PROGRAM = r"""
$source = [Console]::In.ReadToEnd()
$tokens = $null
$errors = $null
$tree = [System.Management.Automation.Language.Parser]::ParseInput(
    $source, [ref]$tokens, [ref]$errors
)
if (@($errors).Count -ne 0) {
    [Console]::Out.Write("PARSE_ERROR")
    return
}

$state = "EXACT"
$statements = @($tree.EndBlock.Statements)
$anchorText = '$script:retainedIdentityReuses = 0'
$anchors = @(
    $statements | Where-Object {
        $_ -is [System.Management.Automation.Language.AssignmentStatementAst] -and
        $_.Extent.Text -ceq $anchorText
    }
)
if ($anchors.Count -ne 1) {
    $state = "INEXACT"
}

$anchor = if ($anchors.Count -eq 1) { $anchors[0] } else { $null }
$anchorIndex = -1
if ($null -ne $anchor) {
    for ($index = 0; $index -lt $statements.Count; $index++) {
        if ([object]::ReferenceEquals($statements[$index], $anchor)) {
            $anchorIndex = $index
            break
        }
    }
}

$expectedTypes = @(
    "IfStatementAst",
    "AssignmentStatementAst",
    "IfStatementAst",
    "IfStatementAst",
    "IfStatementAst",
    "IfStatementAst"
)
if ($anchorIndex -ne 72 -or ($anchorIndex + 7) -ge $statements.Count) {
    $state = "INEXACT"
}
else {
    for ($offset = 0; $offset -lt $expectedTypes.Count; $offset++) {
        if (
            $statements[$anchorIndex + $offset + 1].GetType().Name -cne
            $expectedTypes[$offset]
        ) {
            $state = "INEXACT"
        }
    }
    $following = $statements[$anchorIndex + 7]
    if (
        $following -isnot [System.Management.Automation.Language.FunctionDefinitionAst] -or
        $following.Name -cne "Assert-NoReparseChain"
    ) {
        $state = "INEXACT"
    }
}

if ($null -ne $anchor) {
    $bypassTypeNames = @(
        "ReturnStatementAst",
        "ExitStatementAst",
        "BreakStatementAst",
        "ContinueStatementAst"
    )
    $bypassNodes = @(
        $tree.FindAll(
            {
                param($node)
                $node.Extent.StartOffset -lt $anchor.Extent.StartOffset -and
                $node.GetType().Name -in $bypassTypeNames
            },
            $true
        )
    )
    foreach ($node in $bypassNodes) {
        $ancestor = $node.Parent
        $insideFunction = $false
        while ($null -ne $ancestor) {
            if (
                $ancestor -is
                [System.Management.Automation.Language.FunctionDefinitionAst]
            ) {
                $insideFunction = $true
                break
            }
            $ancestor = $ancestor.Parent
        }
        if (-not $insideFunction) {
            $state = "INEXACT"
        }
    }
}

$traps = @(
    $tree.FindAll(
        { param($node) $node -is [System.Management.Automation.Language.TrapStatementAst] },
        $true
    )
)
foreach ($trap in $traps) {
    $ancestor = $trap.Parent
    $insideFunction = $false
    while ($null -ne $ancestor) {
        if ($ancestor -is [System.Management.Automation.Language.FunctionDefinitionAst]) {
            $insideFunction = $true
            break
        }
        $ancestor = $ancestor.Parent
    }
    if (-not $insideFunction) {
        $state = "INEXACT"
    }
}

[Console]::Out.Write($state)
"""

EXPECTED_CHECKPOINT = "IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof"
EXPECTED_TOOL_VERSION = "0.1.0a0"
FROZEN_CORE_IDENTITIES = {
    "scripts/invoke_ir_r1_offline_verification.ps1": (
        207381,
        "5D9D6866A81DA63822BCB319CDF5FF90876178882B7FA0DAC9B1B101A9C5407D",
    ),
    "scripts/ir_r1_no_egress_broker.ps1": (
        359237,
        "CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D",
    ),
    "tests/test_ir_s1_boundary_adversarial.py": (
        199841,
        "715508B3BC2D6588850AF4BB02C4778C857A6C44B18284D506FDCF7FDDF32F79",
    ),
}


def _entry_allowlist(security_script: str, relative_path: str) -> tuple[str, ...]:
    reviewed_path = relative_path.replace("/", "\\")
    entry_contract = re.search(
        rf'Path = Join-Path \$projectRoot "{re.escape(reviewed_path)}"'
        r"\s*Parameters = @\([^\n]+\)\s*"
        r"AllowedCommands = @\((?P<commands>.*?)\n\s*\)\n\s*}",
        security_script,
        flags=re.DOTALL,
    )
    assert entry_contract is not None
    commands = re.findall(
        r'^\s*"([A-Za-z][A-Za-z0-9-]+)",?\s*$',
        entry_contract.group("commands"),
        flags=re.MULTILINE,
    )
    return tuple(commands)


def _frozen_file_contracts(security_script: str) -> dict[str, tuple[int, str]]:
    pattern = re.compile(
        r'Path = Join-Path \$projectRoot "(?P<path>(?:scripts|tests)\\[^"]+)"\s*'
        r"ByteCount = \[long\](?P<byte_count>[0-9]+)\s*"
        r'Sha256 = "(?P<sha256>[A-F0-9]{64})"'
    )
    return {
        match.group("path").replace("\\", "/"): (
            int(match.group("byte_count")),
            match.group("sha256"),
        )
        for match in pattern.finditer(security_script)
    }


def _focused_test_inventory(check_script: str) -> tuple[str, ...]:
    inventory_block = re.search(
        r"\$irS1FocusedTests = @\((?P<nodes>.*?)\n\)",
        check_script,
        flags=re.DOTALL,
    )
    assert inventory_block is not None
    return tuple(
        re.findall(
            r'^\s*"([^"]+)",?\s*$',
            inventory_block.group("nodes"),
            flags=re.MULTILINE,
        )
    )


def _powershell_command_inventory(path: Path) -> tuple[str, ...]:
    completed = subprocess.run(
        [
            str(POWERSHELL),
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            POWERSHELL_COMMAND_INVENTORY_PROGRAM,
        ],
        cwd=ROOT,
        env=WINDOWS_POWERSHELL_ENV,
        input=str(path),
        capture_output=True,
        check=False,
        text=True,
        encoding="utf-8",
        timeout=10,
    )
    assert completed.returncode == 0, completed.stderr
    return tuple(line for line in completed.stdout.splitlines() if line)


def _run_windows_powershell_program(program: str) -> subprocess.CompletedProcess[str]:
    encoded_command = base64.b64encode(program.encode("utf-16-le")).decode("ascii")
    return subprocess.run(
        [
            str(POWERSHELL),
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-EncodedCommand",
            encoded_command,
        ],
        cwd=ROOT,
        env=WINDOWS_POWERSHELL_ENV,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        text=True,
        encoding="utf-8",
        timeout=10,
    )


def _windows_powershell_file_command(script_path: Path) -> tuple[str, ...]:
    return (
        str(POWERSHELL),
        "-NoLogo",
        "-NoProfile",
        "-NonInteractive",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        str(script_path),
    )


def _windows_process_command_line_length(command: tuple[str, ...]) -> int:
    command_line = subprocess.list2cmdline(command)
    return len(command_line.encode("utf-16-le", errors="strict")) // 2 + 1


def _run_windows_powershell_file(script_path: Path) -> subprocess.CompletedProcess[str]:
    command = _windows_powershell_file_command(script_path)
    command_line_length = _windows_process_command_line_length(command)
    if command_line_length > WINDOWS_PROCESS_COMMAND_LINE_LIMIT:
        raise AssertionError(
            "Windows PowerShell file command exceeds the Windows process command-line limit."
        )
    return subprocess.run(
        command,
        cwd=ROOT,
        env=WINDOWS_POWERSHELL_ENV,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        text=True,
        encoding="utf-8",
        timeout=10,
    )


def _entry_contract_function(security_source: str) -> str:
    start_marker = "function Test-IrS1EntryContracts {"
    end_marker = "\nfunction Compare-IrS1UnicodeScalarString {"
    assert security_source.count(start_marker) == 1
    assert security_source.count(end_marker) == 1
    start = security_source.index(start_marker)
    end = security_source.index(end_marker, start)
    return security_source[start:end]


def _captured_process_function(check_source: str) -> str:
    start_marker = "function Invoke-IrS1CapturedProcess {"
    end_marker = "\nfunction Invoke-IrS1FocusedPytestGate {"
    assert check_source.count(start_marker) == 1
    assert check_source.count(end_marker) == 1
    start = check_source.index(start_marker)
    end = check_source.index(end_marker, start)
    return check_source[start:end]


def _focused_pytest_gate_function(check_source: str) -> str:
    start_marker = "function Invoke-IrS1FocusedPytestGate {"
    end_marker = "\n$irS1FocusedTests = @("
    assert check_source.count(start_marker) == 1
    assert check_source.count(end_marker) == 1
    start = check_source.index(start_marker)
    end = check_source.index(end_marker, start)
    return check_source[start:end]


def _doctor_result_block(security_source: str) -> str:
    start_marker = "    if ($doctorInvocation.ExitCode -ne 0) {"
    end_marker = '\n\n    Write-Host "MRIE security and secret checks passed."'
    assert security_source.count(start_marker) == 1
    assert security_source.count(end_marker) == 1
    start = security_source.index(start_marker)
    end = security_source.index(end_marker, start)
    return security_source[start:end]


def _replace_once(source: str, old: str, new: str) -> str:
    assert source.count(old) == 1
    return source.replace(old, new, 1)


def _powershell_runtime_guard_ast_state(coordinator_source: str) -> str:
    encoded_command = base64.b64encode(
        POWERSHELL_RUNTIME_GUARD_AST_PROGRAM.encode("utf-16-le")
    ).decode("ascii")
    completed = subprocess.run(
        [
            str(POWERSHELL),
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-EncodedCommand",
            encoded_command,
        ],
        cwd=ROOT,
        env=WINDOWS_POWERSHELL_ENV,
        input=coordinator_source,
        capture_output=True,
        check=False,
        text=True,
        encoding="utf-8",
        timeout=10,
    )
    if completed.returncode != 0:
        return "PARSER_FAILURE"
    state = completed.stdout.strip()
    if state not in {"EXACT", "INEXACT", "PARSE_ERROR"}:
        return "PARSER_FAILURE"
    return state


def _runtime_path_guard_contract_state(coordinator_source: str) -> str:
    ast_state = _powershell_runtime_guard_ast_state(coordinator_source)
    if ast_state != "EXACT":
        return ast_state
    start_marker = "$script:retainedIdentityReuses = 0\n"
    end_marker = "\nfunction Assert-NoReparseChain {"
    if coordinator_source.count(start_marker) != 1:
        return "INEXACT"
    if coordinator_source.count(end_marker) != 1:
        return "INEXACT"
    start = coordinator_source.index(start_marker) + len(start_marker)
    end = coordinator_source.index(end_marker, start)
    reviewed_prefix = coordinator_source[:end].encode("utf-8")
    if len(reviewed_prefix) != 7142:
        return "INEXACT"
    if hashlib.sha256(reviewed_prefix).hexdigest().upper() != (
        "D0ED392D10CDB92E8D9728227B94BD2BD84CB566B2F4594724381E92C799824E"
    ):
        return "INEXACT"
    actual = coordinator_source[start:end]
    expected = r"""
if ($projectRoot -cne $expectedRoot) {
    throw "MRIE root mismatch."
}
$expectedWindowsPowerShell = Join-Path $env:SystemRoot "System32\WindowsPowerShell\v1.0\powershell.exe"
if (
    -not [string]::Equals(
        [System.IO.Path]::GetFullPath($brokerInterpreterPath),
        [System.IO.Path]::GetFullPath($expectedWindowsPowerShell),
        [System.StringComparison]::OrdinalIgnoreCase
    ) -or
    -not [string]::Equals(
        [System.IO.Path]::GetFullPath($syntheticChildPath),
        [System.IO.Path]::GetFullPath($expectedWindowsPowerShell),
        [System.StringComparison]::OrdinalIgnoreCase
    )
) {
    throw "The Windows PowerShell runtime identity is invalid."
}
if (-not [System.IO.File]::Exists($brokerPath)) {
    throw "The exact IR-S1 broker entry path is unavailable."
}
if (-not [System.IO.File]::Exists($brokerInterpreterPath)) {
    throw "The exact broker interpreter is unavailable."
}
if (-not [System.IO.File]::Exists($syntheticChildPath)) {
    throw "The exact synthetic-child executable is unavailable."
}
"""
    return "EXACT" if actual == expected else "INEXACT"


def _runtime_path_guard_contract_is_exact(coordinator_source: str) -> bool:
    return _runtime_path_guard_contract_state(coordinator_source) == "EXACT"


def _parent_death_cleanup_contract_is_exact(adversarial_source: str) -> bool:
    try:
        tree = ast.parse(adversarial_source)
    except SyntaxError:
        return False
    target_name = "test_parent_death_terminates_job_then_cleans_exact_fake_state"
    named_definitions = [
        node
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == target_name
    ]
    if len(named_definitions) != 1:
        return False
    function = named_definitions[0]
    if not isinstance(function, ast.FunctionDef):
        return False
    expected_prefix = ast.parse(
        """
rehearsal_id = f"ir-s1-test-{scenario.replace('_', '-')}"
state_root = _state_root(rehearsal_id, scenario)
process = subprocess.Popen(
    _coordinator_command(rehearsal_id, scenario),
    cwd=ROOT,
    env=_minimal_environment(),
    stdin=subprocess.DEVNULL,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
)
"""
    ).body
    if len(function.body) != len(expected_prefix) + 1:
        return False
    actual_prefix = ast.Module(body=function.body[:-1], type_ignores=[])
    expected_prefix_module = ast.Module(body=expected_prefix, type_ignores=[])
    if ast.dump(actual_prefix) != ast.dump(expected_prefix_module):
        return False
    if any(isinstance(node, ast.Return) for node in ast.walk(function)):
        return False
    outer_try = function.body[-1]
    if not isinstance(outer_try, ast.Try):
        return False
    if outer_try.handlers or outer_try.orelse:
        return False
    if any(
        isinstance(node, (ast.Try, ast.TryStar)) and (node.handlers or node.orelse)
        for node in ast.walk(function)
    ):
        return False
    expected = ast.parse(
        """
try:
    pass
finally:
    try:
        try:
            if process.poll() is None:
                process.kill()
        finally:
            process.wait(timeout=5)
    finally:
        try:
            if process.stdout is not None:
                process.stdout.close()
        finally:
            if process.stderr is not None:
                process.stderr.close()
"""
    ).body[0]
    assert isinstance(expected, ast.Try)
    actual_finally = ast.Module(body=outer_try.finalbody, type_ignores=[])
    expected_finally = ast.Module(body=expected.finalbody, type_ignores=[])
    return ast.dump(actual_finally) == ast.dump(expected_finally)


def _candidate27_security_contract_surface_is_exact(security_source: str) -> bool:
    if hashlib.sha256(security_source.encode("utf-8")).hexdigest().upper() != (
        "B19CCA643CC13DB00F4FF3D1FBC1C0A5D414DC3DEB1E06D99C48F522CAD34321"
    ):
        return False
    try:
        contract_function = _entry_contract_function(security_source)
    except (AssertionError, ValueError):
        return False
    if hashlib.sha256(contract_function.encode("utf-8")).hexdigest().upper() != (
        "6CF94DA402571F1A53D1EC1C93E708F693BB7657DD75AC2ED94E17F8E964E638"
    ):
        return False
    invocation = "\n        Test-IrS1EntryContracts\n"
    if security_source.count(invocation) != 1:
        return False
    known_answers = security_source.find("\n        Assert-IrS1CanonicalJsonKnownAnswers\n")
    invocation_index = security_source.find(invocation)
    clean_state = security_source.find("\n        Test-IrS1CleanState\n")
    return -1 < known_answers < invocation_index < clean_state


def _candidate24_focused_gate_surface_is_exact(check_source: str) -> bool:
    if hashlib.sha256(check_source.encode("utf-8")).hexdigest().upper() != (
        "16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2"
    ):
        return False
    try:
        captured_process_function = _captured_process_function(check_source)
        focused_gate_function = _focused_pytest_gate_function(check_source)
    except (AssertionError, ValueError):
        return False
    if hashlib.sha256(captured_process_function.encode("utf-8")).hexdigest().upper() != (
        "E6A9E593CC17325B9E27A26353B62D111C513EB1A35B4DF8FAEC1867A05E94B9"
    ):
        return False
    if hashlib.sha256(focused_gate_function.encode("utf-8")).hexdigest().upper() != (
        "F997C5A674B3E52253658F00CFF22EBF05D060F53A56A70B67611FD0FE0E46D6"
    ):
        return False
    invocation = (
        "            Invoke-IrS1FocusedPytestGate `\n"
        "                -FilePath $venvPython `\n"
        "                -WorkingDirectory $projectRoot `\n"
        "                -FocusedArguments $irS1FocusedArguments `\n"
        "                -ExpectedPassCount $irS1ExpectedPassCount\n"
    )
    if check_source.count(invocation) != 1:
        return False
    pip_gate = check_source.find("& $venvPython -I -m pip check")
    focused_gate = check_source.find(invocation)
    post_security = check_source.find(
        "& $securityScript -RequireClean -IrS1OfflineVerification",
        focused_gate + len(invocation),
    )
    complete_gate = check_source.find("& $venvPython -I -m pytest @pytestBoundaryArgs --cov=mrie")
    return -1 < pip_gate < focused_gate < post_security < complete_gate


def _entry_contract_harness_program(case_root: Path, contract_function: str) -> str:
    encoded_root = base64.b64encode(str(case_root).encode("utf-8")).decode("ascii")
    return f"""
$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false, $true)
$projectRoot = [System.Text.Encoding]::UTF8.GetString(
    [System.Convert]::FromBase64String("{encoded_root}")
)
{contract_function}
try {{
    Test-IrS1EntryContracts
    [Console]::Out.Write("PASS")
}}
catch {{
    [Console]::Error.Write($_.Exception.Message)
    exit 17
}}
"""


def _run_entry_contract_harness(
    case_root: Path,
    contract_function: str,
    coordinator_source: str,
    broker_source: str,
) -> subprocess.CompletedProcess[str]:
    scripts_root = case_root / "scripts"
    scripts_root.mkdir(parents=True)
    (scripts_root / COORDINATOR_SCRIPT.name).write_text(coordinator_source, encoding="utf-8")
    (scripts_root / BROKER_SCRIPT.name).write_text(broker_source, encoding="utf-8")
    harness_path = case_root / "entry-contract-harness.ps1"
    harness_path.write_text(
        _entry_contract_harness_program(case_root, contract_function),
        encoding="utf-8-sig",
        newline="\n",
    )
    return _run_windows_powershell_file(harness_path)


def test_ir_s1_gate_is_explicit_offline_and_mutually_exclusive() -> None:
    script = CHECK_SCRIPT.read_text(encoding="utf-8")

    assert "[switch]$IrS1OfflineVerification" in script
    assert "$IrI1OfflineVerification -and $IrS1OfflineVerification" in script
    assert 'throw "IR-I1 and IR-S1 offline verification modes are mutually exclusive."' in script
    assert '$doctorBoundaryArgs = @("--offline-no-protected-data")' in script
    assert '$pytestBoundaryArgs = @("-m", "not live_raw")' in script


def test_ir_s1_gate_executes_mutual_exclusion_before_verification() -> None:
    completed = subprocess.run(
        [
            str(POWERSHELL),
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-File",
            str(CHECK_SCRIPT),
            "-IrI1OfflineVerification",
            "-IrS1OfflineVerification",
        ],
        cwd=ROOT,
        env=WINDOWS_POWERSHELL_ENV,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=10,
    )

    assert completed.returncode != 0
    assert b"mutually exclusive" in completed.stderr


def test_ir_s1_powershell_inventory_transports_space_path_via_stdin() -> None:
    assert " " in str(COORDINATOR_SCRIPT)
    assert "[Console]::In.ReadToEnd()" in POWERSHELL_COMMAND_INVENTORY_PROGRAM
    assert "$args" not in POWERSHELL_COMMAND_INVENTORY_PROGRAM
    inventory = _powershell_command_inventory(COORDINATOR_SCRIPT)

    assert len(inventory) == len(set(inventory)) == 37
    assert "Set-StrictMode" in inventory


def test_ir_s1_security_transports_quoted_multiline_python_via_stdin() -> None:
    security_source = SECURITY_SCRIPT.read_text(encoding="utf-8")
    bootstrap_match = re.search(
        r"\$pythonEnvelopeBootstrap = @'\n(?P<program>.*?)\n'@",
        security_source,
        flags=re.DOTALL,
    )
    helper_match = re.search(
        r"^function Invoke-PythonInvocationEnvelope \{.*?^\}\n",
        security_source,
        flags=re.DOTALL | re.MULTILINE,
    )

    assert bootstrap_match is not None
    assert helper_match is not None
    bootstrap = bootstrap_match.group("program")
    helper = helper_match.group(0)
    doctor_result_block = _doctor_result_block(security_source)
    assert len(doctor_result_block.encode("utf-8")) == 3258
    assert hashlib.sha256(doctor_result_block.encode("utf-8")).hexdigest().upper() == (
        "278004A70F6129AB57AC07D3DE9A3D2B03F10DCB9F334CD52B82BB77FDB9E89C"
    )
    frozen_invocations = re.findall(
        r"\$(?P<result>[A-Za-z][A-Za-z0-9]*) = Invoke-PythonInvocationEnvelope `\n"
        r"\s+-PythonPath \$venvPython `\n"
        r"\s+-Bootstrap \$pythonEnvelopeBootstrap `\n"
        r"\s+-InvocationBase64 \$(?P<variable>[A-Za-z][A-Za-z0-9]*)",
        security_source,
    )
    assert frozen_invocations == [
        ("trackedInvocation", "trackedInvocationBase64"),
        ("networkInvocation", "networkInvocationBase64"),
        ("warehouseInvocation", "warehouseInvocationBase64"),
        ("doctorInvocation", "doctorInvocationBase64"),
    ]
    assert "-c $pythonEnvelopeBootstrap" not in security_source
    assert "$invocationProgram | & $PythonPath" not in security_source
    for stream_transport_fragment in (
        '$startInfo.Arguments = "-I -S -B -X utf8 -"',
        "$startInfo.RedirectStandardInput = $true",
        "$startInfo.RedirectStandardOutput = $true",
        "$startInfo.RedirectStandardError = $true",
        "$startInfo.StandardOutputEncoding = $utf8NoBom",
        "$startInfo.StandardErrorEncoding = $utf8NoBom",
        "$invocationBytes = $utf8NoBom.GetBytes($invocationProgram)",
        "$process.StandardInput.BaseStream.Write(",
        "$process.StandardInput.BaseStream.Flush()",
        "$process.StandardOutput.ReadToEndAsync()",
        "$process.StandardError.ReadToEndAsync()",
        "$process.StandardInput.Close()",
        "$process.WaitForExit()",
        "ExitCode = [int]$process.ExitCode",
    ):
        assert stream_transport_fragment in helper
    assert "StandardInputEncoding" not in helper
    assert helper.index("$invocationBytes = $utf8NoBom.GetBytes($invocationProgram)") < (
        helper.index("$process.Start()")
    )
    assert "\"_mrie_security_invocation_envelope_base64 = '$InvocationBase64'\"" in security_source
    assert "envelope_base64 = _mrie_security_invocation_envelope_base64" in bootstrap
    assert "sys.stdin.read()" not in bootstrap

    def invocation_base64(python_source: str) -> str:
        python_source_base64 = base64.b64encode(python_source.encode("utf-8")).decode("ascii")
        invocation_envelope = json.dumps(
            {
                "argv": [],
                "program_base64": python_source_base64,
                "schema": "mrie.security_python_invocation.v1",
                "stdin_text": "",
            },
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        )
        return base64.b64encode(invocation_envelope.encode("utf-8")).decode("ascii")

    success_source = '''import json
message = """line one
line two"""
payload = {"double": 'single', "message": message, "unicode": "em dash — café"}
print(json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")))
'''
    python_path = str(ROOT / ".venv" / "Scripts" / "python.exe").replace("'", "''")
    success_program = rf"""$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
{helper}
$pythonEnvelopeBootstrap = @'
{bootstrap}
'@
$result = Invoke-PythonInvocationEnvelope `
    -PythonPath '{python_path}' `
    -Bootstrap $pythonEnvelopeBootstrap `
    -InvocationBase64 '{invocation_base64(success_source)}'
if ($result.ExitCode -ne 0) {{ throw "Unexpected success-path exit code." }}
if ($result.StandardError.Length -ne 0) {{ throw "Unexpected success-path standard error." }}
[Console]::Out.Write(
    [Convert]::ToBase64String(
        [Text.Encoding]::UTF8.GetBytes($result.StandardOutput)
    )
)
"""
    success = _run_windows_powershell_program(success_program)

    assert success.returncode == 0, success.stderr
    assert success.stderr == ""
    success_output = base64.b64decode(success.stdout).decode("utf-8")
    assert json.loads(success_output) == {
        "double": "single",
        "message": "line one\nline two",
        "unicode": "em dash — café",
    }

    failure_source = """import sys
sys.stderr.write("failure — café")
raise SystemExit(23)
"""
    failure_program = rf"""$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
{helper}
$pythonEnvelopeBootstrap = @'
{bootstrap}
'@
$result = Invoke-PythonInvocationEnvelope `
    -PythonPath '{python_path}' `
    -Bootstrap $pythonEnvelopeBootstrap `
    -InvocationBase64 '{invocation_base64(failure_source)}'
if ($result.ExitCode -ne 23) {{ throw "Unexpected failure-path exit code." }}
if ($result.StandardOutput.Length -ne 0) {{ throw "Unexpected failure-path standard output." }}
if ($result.StandardError.Length -eq 0) {{ throw "Expected failure-path standard error." }}
[Console]::Error.Write(
    [Convert]::ToBase64String(
        [Text.Encoding]::UTF8.GetBytes($result.StandardError)
    )
)
exit $result.ExitCode
"""
    failure = _run_windows_powershell_program(failure_program)

    assert failure.returncode == 23
    assert failure.stdout == ""
    assert base64.b64decode(failure.stderr).decode("utf-8") == "failure — café"

    def run_doctor_result_block(
        result_block: str,
        standard_output: str,
        standard_error: str,
    ) -> subprocess.CompletedProcess[bytes]:
        encoded_output = base64.b64encode(standard_output.encode("utf-8")).decode("ascii")
        encoded_error = base64.b64encode(standard_error.encode("utf-8")).decode("ascii")
        program = (
            '$ErrorActionPreference = "Stop"\n'
            "Set-StrictMode -Version Latest\n"
            "[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false, $true)\n"
            "$doctorInvocation = [pscustomobject]@{\n"
            "    ExitCode = 23\n"
            "    StandardOutput = [Text.Encoding]::UTF8.GetString("
            f'[Convert]::FromBase64String("{encoded_output}"))\n'
            "    StandardError = [Text.Encoding]::UTF8.GetString("
            f'[Convert]::FromBase64String("{encoded_error}"))\n'
            "}\n"
            "try {\n" + result_block + '\n[Console]::Out.Write("CONTINUED-AFTER-NONZERO-DOCTOR")\n'
            "}\n"
            "catch {\n"
            '    [Console]::Error.Write("HARNESS-THROW:" + $_.Exception.Message + "`r`n")\n'
            "    exit 23\n"
            "}\n"
        )
        encoded_command = base64.b64encode(program.encode("utf-16-le")).decode("ascii")
        return subprocess.run(
            [
                str(POWERSHELL),
                "-NoLogo",
                "-NoProfile",
                "-NonInteractive",
                "-EncodedCommand",
                encoded_command,
            ],
            cwd=ROOT,
            env=WINDOWS_POWERSHELL_ENV,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            check=False,
            timeout=10,
        )

    doctor_stdout = (
        json.dumps(
            {
                "checks": [
                    {
                        "explanation": "phase anchor failed — café",
                        "identifier": "phase.current",
                        "status": "FAIL",
                    },
                    {
                        "explanation": "configuration failed 雪",
                        "identifier": "config.valid",
                        "status": "FAIL",
                    },
                ],
                "counts": {"FAIL": 2, "INFO": 0, "PASS": 34, "WARN": 0},
            },
            ensure_ascii=False,
            separators=(",", ":"),
        )
        + "\r\n"
    )
    doctor_stderr = "DOCTOR-STDERR-Ω\r\n"
    exact_doctor = run_doctor_result_block(
        doctor_result_block,
        doctor_stdout,
        doctor_stderr,
    )
    expected_diagnostic = (
        '\r\nDoctor failing check identifiers: ["phase.current","config.valid"]\r\n'
    )

    assert exact_doctor.returncode != 0
    assert exact_doctor.stdout == doctor_stdout.encode("utf-8")
    assert exact_doctor.stderr == (
        doctor_stderr
        + expected_diagnostic
        + "HARNESS-THROW:Doctor failed during security verification.\r\n"
    ).encode("utf-8")
    assert b"CONTINUED-AFTER-NONZERO-DOCTOR" not in exact_doctor.stdout

    stdout_replay = (
        "        if ($doctorInvocation.StandardOutput) {\n"
        "            [Console]::Out.Write($doctorInvocation.StandardOutput)\n"
        "        }\n"
    )
    without_stdout = _replace_once(doctor_result_block, stdout_replay, "")
    missing_stdout = run_doctor_result_block(without_stdout, doctor_stdout, doctor_stderr)
    assert missing_stdout.returncode != 0
    assert missing_stdout.stdout == b""

    stderr_replay = (
        "        if ($doctorInvocation.StandardError) {\n"
        "            [Console]::Error.Write($doctorInvocation.StandardError)\n"
        "        }\n"
    )
    without_stderr = _replace_once(doctor_result_block, stderr_replay, "")
    missing_stderr = run_doctor_result_block(without_stderr, doctor_stdout, doctor_stderr)
    assert missing_stderr.returncode != 0
    assert not missing_stderr.stderr.startswith(doctor_stderr.encode("utf-8"))

    without_identifier_collection = _replace_once(
        doctor_result_block,
        "                    $doctorFailIdentifiers += $doctorFailIdentifier\n",
        "",
    )
    missing_identifiers = run_doctor_result_block(
        without_identifier_collection,
        doctor_stdout,
        doctor_stderr,
    )
    assert missing_identifiers.returncode != 0
    assert b"Doctor failing check identifiers:" not in missing_identifiers.stderr
    assert b"Doctor failing-check diagnostics unavailable or invalid." in (
        missing_identifiers.stderr
    )

    bypassed_nonzero = _replace_once(
        doctor_result_block,
        "    if ($doctorInvocation.ExitCode -ne 0) {",
        "    if ($false) {",
    )
    healthy_stdout = '{"checks":[],"counts":{"FAIL":0}}\r\n'
    bypassed = run_doctor_result_block(bypassed_nonzero, healthy_stdout, "")
    assert bypassed.returncode == 0
    assert bypassed.stdout == b"CONTINUED-AFTER-NONZERO-DOCTOR"


def test_ir_s1_mode_is_propagated_through_security_gate() -> None:
    script = SECURITY_SCRIPT.read_text(encoding="utf-8")
    coordinator_source = COORDINATOR_SCRIPT.read_text(encoding="utf-8")
    coordinator_allowlist = _entry_allowlist(
        script, "scripts/invoke_ir_r1_offline_verification.ps1"
    )
    broker_allowlist = _entry_allowlist(script, "scripts/ir_r1_no_egress_broker.ps1")
    coordinator_inventory = _powershell_command_inventory(COORDINATOR_SCRIPT)
    broker_inventory = _powershell_command_inventory(BROKER_SCRIPT)

    assert "[switch]$IrS1OfflineVerification" in script
    assert "$IrI1OfflineVerification -and $IrS1OfflineVerification" in script
    assert "$IrI1OfflineVerification -or $IrS1OfflineVerification" in script
    assert '$doctorBoundaryArgs += "--offline-no-protected-data"' in script
    assert "Test-IrS1EntryContracts" in script
    assert "Test-IrS1CleanState" in script
    assert 'Parameters = @("Mode", "Scenario", "RehearsalId", "UnexpectedArguments")' in script
    assert 'Parameters = @("Mode", "RequestPath", "UnexpectedArguments")' in script
    assert "GuardTreeWithInventory($scriptsRoot)" in script
    assert "GuardTreeWithInventory($testsRoot)" in script
    assert "GuardTreeWithInventory($irS1BoundaryBase)" in script
    assert "dynamic or unresolved command invocation" in script
    assert _runtime_path_guard_contract_is_exact(coordinator_source)
    broker_operand = "[System.IO.Path]::GetFullPath($brokerInterpreterPath)"
    child_operand = "[System.IO.Path]::GetFullPath($syntheticChildPath)"
    expected_operand = "[System.IO.Path]::GetFullPath($expectedWindowsPowerShell)"
    guard_open = """if (
    -not [string]::Equals(
        [System.IO.Path]::GetFullPath($brokerInterpreterPath),
        [System.IO.Path]::GetFullPath($expectedWindowsPowerShell),
        [System.StringComparison]::OrdinalIgnoreCase
    ) -or
    -not [string]::Equals(
        [System.IO.Path]::GetFullPath($syntheticChildPath),
        [System.IO.Path]::GetFullPath($expectedWindowsPowerShell),
        [System.StringComparison]::OrdinalIgnoreCase
    )
) {
    throw "The Windows PowerShell runtime identity is invalid."
}"""
    indented_guard = "\n".join(f"    {line}" for line in guard_open.splitlines())
    guard_counterfactuals = {
        "self_comparison": _replace_once(
            coordinator_source,
            f"        {broker_operand},\n        {expected_operand},",
            f"        {expected_operand},\n        {expected_operand},",
        ),
        "duplicated_operand": _replace_once(
            coordinator_source,
            f"        {child_operand},\n        {expected_operand},",
            f"        {broker_operand},\n        {expected_operand},",
        ),
        "swapped_operand": _replace_once(
            coordinator_source,
            f"        {broker_operand},\n        {expected_operand},",
            f"        {expected_operand},\n        {broker_operand},",
        ),
        "missing_negation": _replace_once(
            coordinator_source,
            "    -not [string]::Equals(\n"
            "        [System.IO.Path]::GetFullPath($brokerInterpreterPath),\n",
            "    [string]::Equals(\n"
            "        [System.IO.Path]::GetFullPath($brokerInterpreterPath),\n",
        ),
        "and_instead_of_or": _replace_once(
            coordinator_source,
            "    ) -or\n"
            "    -not [string]::Equals(\n"
            "        [System.IO.Path]::GetFullPath($syntheticChildPath),\n",
            "    ) -and\n"
            "    -not [string]::Equals(\n"
            "        [System.IO.Path]::GetFullPath($syntheticChildPath),\n",
        ),
        "unconditional_acceptance": _replace_once(
            coordinator_source,
            guard_open,
            'if ($false) {\n    throw "The Windows PowerShell runtime identity is invalid."\n}',
        ),
        "unconditional_rejection": _replace_once(
            coordinator_source,
            guard_open,
            'if ($true) {\n    throw "The Windows PowerShell runtime identity is invalid."\n}',
        ),
        "moved_below_top_level": _replace_once(
            coordinator_source,
            guard_open,
            f"if ($true) {{\n{indented_guard}\n}}",
        ),
        "unreachable": _replace_once(
            coordinator_source,
            guard_open,
            f"if ($false) {{\n{indented_guard}\n}}",
        ),
        "pre_anchor_return": _replace_once(
            coordinator_source,
            "$script:retainedIdentityReuses = 0\n",
            "return\n$script:retainedIdentityReuses = 0\n",
        ),
        "pre_anchor_exit": _replace_once(
            coordinator_source,
            "$script:retainedIdentityReuses = 0\n",
            "exit 0\n$script:retainedIdentityReuses = 0\n",
        ),
        "pre_anchor_environment_exit": _replace_once(
            coordinator_source,
            "$script:retainedIdentityReuses = 0\n",
            "[System.Environment]::Exit(0)\n$script:retainedIdentityReuses = 0\n",
        ),
        "pre_anchor_subexpression_return": _replace_once(
            coordinator_source,
            "$script:retainedIdentityReuses = 0\n",
            "$null = $(return)\n$script:retainedIdentityReuses = 0\n",
        ),
        "pre_anchor_swallowing_trap": _replace_once(
            coordinator_source,
            "$script:retainedIdentityReuses = 0\n",
            "trap { continue }\n$script:retainedIdentityReuses = 0\n",
        ),
        "surrounding_false_block": _replace_once(
            _replace_once(
                coordinator_source,
                "$script:retainedIdentityReuses = 0\n",
                "if ($false) {\n$script:retainedIdentityReuses = 0\n",
            ),
            "\nfunction Assert-NoReparseChain {",
            "\n}\nfunction Assert-NoReparseChain {",
        ),
        "surrounding_true_block": _replace_once(
            _replace_once(
                coordinator_source,
                "$script:retainedIdentityReuses = 0\n",
                "if ($true) {\n$script:retainedIdentityReuses = 0\n",
            ),
            "\nfunction Assert-NoReparseChain {",
            "\n}\nfunction Assert-NoReparseChain {",
        ),
        "surrounding_swallowing_handler": _replace_once(
            _replace_once(
                coordinator_source,
                "$script:retainedIdentityReuses = 0\n",
                "try {\n$script:retainedIdentityReuses = 0\n",
            ),
            "\nfunction Assert-NoReparseChain {",
            "\n}\ncatch {\n    continue\n}\nfunction Assert-NoReparseChain {",
        ),
    }
    for case_name, mutated_coordinator in guard_counterfactuals.items():
        state = _runtime_path_guard_contract_state(mutated_coordinator)
        assert state == "INEXACT", f"{case_name}: {state}"
    assert len(coordinator_allowlist) == len(set(coordinator_allowlist)) == 37
    assert set(coordinator_allowlist) == set(coordinator_inventory)
    assert len(broker_allowlist) == len(set(broker_allowlist)) == 76
    assert set(broker_allowlist) == set(broker_inventory)
    assert "Get-IrS1RecordContractManifest" in coordinator_allowlist
    assert "New-GoverningIdentityRecord" in coordinator_allowlist
    assert "Add-CheckedMonotonicTicks" in coordinator_allowlist
    assert "ConvertTo-CheckedMonotonicTicks" in coordinator_allowlist
    assert "Assert-IrS1CapacityContract" in coordinator_allowlist
    assert "Assert-IrS1StateCapacity" in coordinator_allowlist
    assert "New-IrS1CanonicalCapacitySentinel" in coordinator_allowlist
    assert "Get-IrS1CapacityContract" in coordinator_allowlist
    assert {
        "Add-CheckedMonotonicTicks",
        "Add-CoordinatorCommandEvidence",
        "Add-EvidenceProvenance",
        "Assert-FakePolicyBackend",
        "Assert-IrS1BatchCapacity",
        "Assert-IrS1CapacityContract",
        "Assert-IrS1RetainedIdentityCapacity",
        "Assert-IrS1SampleCapacity",
        "Assert-IrS1StateCapacity",
        "Get-FakePolicyFingerprints",
        "Get-IrS1RecordContractManifest",
        "Get-IrS1CapacityContract",
        "Invoke-CommandTimeoutContainment",
        "Invoke-CommandTimeoutOutcome",
        "Assert-ValidStopRequest",
        "Invoke-ContinuousChildMonitoring",
        "Invoke-FakeDriftInjection",
        "Invoke-FakePolicyTamperProof",
        "Invoke-SyntheticCapacityBoundarySamples",
        "New-DriftedFakeBackend",
        "New-CommandTimeoutResult",
        "New-IrS1CanonicalCapacitySentinel",
        "New-ActiveCommandDeadlineContext",
        "New-FakeMutationOperation",
        "New-FakeRule",
        "Release-RetainedPathIdentity",
        "Remove-ExactSyntheticDestination",
        "Resolve-RecordContract",
        "Wait-ForCommandPathOrLoss",
        "Write-ContinuousRevalidationSample",
        "Write-ContinuousRevalidationBatch",
        "Resolve-ActiveCommandDeadline",
        "Use-DeadlineTransitionPermit",
        "Write-FakeRuleDisposition",
        "Write-MonitorOverrunEvidence",
    }.issubset(broker_allowlist)
    assert _frozen_file_contracts(script) == FROZEN_CORE_IDENTITIES
    for relative_path, (expected_byte_count, expected_sha256) in FROZEN_CORE_IDENTITIES.items():
        content = (ROOT / relative_path).read_bytes()
        assert len(content) == expected_byte_count
        assert hashlib.sha256(content).hexdigest().upper() == expected_sha256
    for current_schema in (
        "mrie.ir_s1_host_boundary_authorization_payload.v7",
        "mrie.ir_s1_candidate_identities.v2",
        "mrie.ir_s1_governing_identity_manifest.v1",
        "mrie.ir_s1_project_local_fake_policy.v2",
        "mrie.ir_s1_fake_active_store.v1",
        "mrie.ir_s1_fake_active_store_rule.v1",
        "mrie.ir_s1_fake_effective_policy.v1",
        "mrie.ir_s1_fake_mutation_intent.v3",
        "mrie.ir_s1_fake_rule_disposition.v3",
        "mrie.ir_s1_fake_rule_final_success.v1",
        "mrie.ir_s1_command_deadline.v5",
        "mrie.ir_s1_command_timeout_observed.v5",
        "mrie.ir_s1_bounded_command_output.v3",
        "mrie.ir_s1_command_complete.v3",
        "mrie.ir_s1_start_lease.v3",
        "mrie.ir_s1_fake_policy_cleanup.v4",
        "mrie.ir_s1_broker_cleanup_ready.v3",
        "mrie.ir_s1_continuous_revalidation_batch.v2",
        "mrie.ir_s1_evidence_inventory.v3",
        "mrie.ir_s1_monitor_overrun.v6",
        "mrie.ir_s1_boundary_tool_rehearsal.v6",
    ):
        assert current_schema in script
    assert "$payload.record_contract_count -ne 41" in script
    assert "$payload.governing_identity_count -ne 22" in script
    assert '"unexpected_evidence_artifact"' in script
    assert '"identity_manifest_mismatch"' in script
    assert '"parent_death_before_barrier"' in script
    assert '"continuous_profile_drift"' in script
    assert '$expectedRemaining = if ($scenario -ceq "mutate_then_throw")' in script
    assert '$pending.disposition -cne "PENDING_OR_UNKNOWN"' in script
    assert '$finalSuccess.disposition -cne "CREATED_EXACT_FAKE_RULE"' in script
    for deadline_verifier_fragment in (
        "$payload.command_maximum_duration_milliseconds -ne 10000",
        '$deadline.schema -cne "mrie.ir_s1_command_deadline.v5"',
        '$lease.schema -cne "mrie.ir_s1_start_lease.v3"',
        '$continuous.schema -cne "mrie.ir_s1_continuous_revalidation_batch.v2"',
        '$timeoutRecord.schema -cne "mrie.ir_s1_command_timeout_observed.v5"',
        "Get-IrS1CanonicalSha256 -Value $sequenceProof",
        "Assert-IrS1TimeoutPropagation -Record $terminal",
        '$terminal.schema -cne "mrie.ir_s1_boundary_tool_rehearsal.v6"',
        '$fakeCleanup.schema -cne "mrie.ir_s1_fake_policy_cleanup.v4"',
        '$brokerCleanupReady.schema -cne "mrie.ir_s1_broker_cleanup_ready.v3"',
        '$monitorOverrun.schema -cne "mrie.ir_s1_monitor_overrun.v6"',
    ):
        assert deadline_verifier_fragment in script


def test_ir_s1_security_initializes_strict_utf8_before_canonical_use() -> None:
    source = SECURITY_SCRIPT.read_text(encoding="utf-8")
    initialization = "$utf8 = New-Object System.Text.UTF8Encoding($false, $true)"

    assert source.count(initialization) == 1
    assert source.count("$utf8.GetBytes") == 1
    assert source.count("Assert-IrS1CanonicalJsonKnownAnswers") == 2

    strict_mode = source.index("Set-StrictMode -Version Latest")
    utf8_initialization = source.index(initialization)
    canonical_byte_use = source.index("$utf8.GetBytes")
    known_answer_evaluation = source.index(
        "\n        Assert-IrS1CanonicalJsonKnownAnswers\n",
        canonical_byte_use,
    )

    assert strict_mode < utf8_initialization < canonical_byte_use < known_answer_evaluation


def test_ir_s1_security_preserves_distinct_unicode_keys_and_all_serializers_use_exclusive_escapes() -> (
    None
):
    security_source = SECURITY_SCRIPT.read_text(encoding="utf-8")
    coordinator_source = COORDINATOR_SCRIPT.read_text(encoding="utf-8")
    broker_source = BROKER_SCRIPT.read_text(encoding="utf-8")
    ordinal_dictionary = (
        "$unicodeVector = [System.Collections.Generic.Dictionary[string, object]]::new(\n"
        "        [System.StringComparer]::Ordinal\n"
        "    )"
    )

    assert security_source.count(ordinal_dictionary) == 1
    assert '$unicodeVector = [ordered]@{ A = "ascii" }' not in security_source
    assert security_source.count('$unicodeVector["A"] = "ascii"') == 1
    assert security_source.count('$unicodeVector[$decomposedEAcute] = "decomposed"') == 1
    assert security_source.count('$unicodeVector[$precomposedEAcute] = "precomposed"') == 1

    serializers = []
    for source in (security_source, coordinator_source, broker_source):
        string_start = source.index("    if ($Value -is [string]) {")
        string_end = source.index(
            "    if (\n        $Value -is [sbyte]",
            string_start,
        )
        string_serializer = source[string_start:string_end]
        serializers.append(re.sub(r"\s+", "", string_serializer))
        assert "switch ($unit)" not in string_serializer
        for unit in (8, 9, 10, 12, 13, 34, 92):
            assert string_serializer.count(f"if ($unit -eq {unit})") == 1
        assert string_serializer.count("continue") == 8
    assert serializers[1:] == serializers[:1] * 2


def test_ir_s1_candidate24_focused_gate_failure_path_is_behaviorally_bound(
    tmp_path: Path,
) -> None:
    check_source = CHECK_SCRIPT.read_text(encoding="utf-8")
    captured_process_function = _captured_process_function(check_source)
    focused_gate_function = _focused_pytest_gate_function(check_source)
    assert _candidate24_focused_gate_surface_is_exact(check_source)

    # Bind strict UTF-8 decoding and the explicit Windows CRLF-preservation contract
    # directly through the exact production capture helper.
    probe_path = tmp_path / "native stderr probe.py"
    probe_path.write_text(
        "import sys\n"
        'sys.stdout.write("STDOUT-雪\\nSTDOUT-TAIL\\n")\n'
        'sys.stderr.write("  + Exception Group Traceback Ω\\n")\n'
        'sys.stderr.write("STDERR-TAIL\\n")\n'
        "raise SystemExit(23)\n",
        encoding="utf-8",
        newline="\n",
    )
    harness_path = tmp_path / "captured process harness.ps1"
    encoded_python = base64.b64encode(str(ROOT / ".venv/Scripts/python.exe").encode()).decode()
    encoded_probe = base64.b64encode(str(probe_path).encode()).decode()
    encoded_root = base64.b64encode(str(ROOT).encode()).decode()
    harness_path.write_text(
        '$ErrorActionPreference = "Stop"\n'
        "Set-StrictMode -Version Latest\n"
        + captured_process_function
        + "\n"
        + f'$pythonPath = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("{encoded_python}"))\n'
        + f'$probePath = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("{encoded_probe}"))\n'
        + f'$workingDirectory = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("{encoded_root}"))\n'
        + "$result = Invoke-IrS1CapturedProcess -FilePath $pythonPath "
        + "-Arguments ('-I -X utf8 \"' + $probePath + '\"') -WorkingDirectory $workingDirectory\n"
        + "$payload = [ordered]@{\n"
        + "    exit_code = [int]$result.ExitCode\n"
        + "    stdout_base64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes([string]$result.StandardOutput))\n"
        + "    stderr_base64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes([string]$result.StandardError))\n"
        + "}\n"
        + "$payload | ConvertTo-Json -Compress\n",
        encoding="utf-8-sig",
        newline="\n",
    )
    completed = _run_windows_powershell_file(harness_path)

    assert completed.returncode == 0, completed.stderr
    assert completed.stderr == ""
    payload = json.loads(completed.stdout)
    assert payload["exit_code"] == 23
    assert base64.b64decode(payload["stdout_base64"]).decode() == ("STDOUT-雪\r\nSTDOUT-TAIL\r\n")
    assert base64.b64decode(payload["stderr_base64"]).decode() == (
        "  + Exception Group Traceback Ω\r\nSTDERR-TAIL\r\n"
    )

    assert check_source.count('$ErrorActionPreference = "Stop"') == 1
    assert "RedirectStandardOutput = $true" in captured_process_function
    assert "RedirectStandardError = $true" in captured_process_function
    assert captured_process_function.count("ReadToEndAsync()") == 2
    assert "WaitForExit()" in captured_process_function
    assert "ExitCode = [int]$process.ExitCode" in captured_process_function
    assert "StandardOutput = [string]$standardOutputTask.GetAwaiter().GetResult()" in (
        captured_process_function
    )
    assert "StandardError = [string]$standardErrorTask.GetAwaiter().GetResult()" in (
        captured_process_function
    )
    assert focused_gate_function.count("$focusedProcess = Invoke-IrS1CapturedProcess") == 1
    assert "& $venvPython -I -m pytest -q -r a" not in check_source
    assert "[System.IO.FileMode]::CreateNew" in focused_gate_function
    assert '".mrie-ir-s1-focused-"' in focused_gate_function
    assert "-I -X utf8 -m pytest" in focused_gate_function
    assert "Remove-Item -LiteralPath $focusedArgumentsPath -Force" in focused_gate_function
    assert focused_gate_function.count("$focusedExitCode = [int]$focusedProcess.ExitCode") == 1
    assert focused_gate_function.count("$focusedProcess.StandardOutput") == 1
    assert focused_gate_function.count("$focusedProcess.StandardError") == 1
    assert focused_gate_function.index("Write-Host -NoNewline $focusedStandardOutput") < (
        focused_gate_function.index("if ($focusedExitCode -ne 0)")
    )
    assert focused_gate_function.index("Write-Host -NoNewline $focusedStandardError") < (
        focused_gate_function.index("if ($focusedExitCode -ne 0)")
    )

    def run_focused_success_summary(
        case_root: Path,
        summary: str,
    ) -> subprocess.CompletedProcess[str]:
        case_root.mkdir(parents=True)
        case_harness = case_root / "focused success summary harness.ps1"
        encoded_case_root = base64.b64encode(str(case_root).encode()).decode()
        encoded_summary = base64.b64encode(summary.encode()).decode()
        case_harness.write_text(
            '$ErrorActionPreference = "Stop"\n'
            "Set-StrictMode -Version Latest\n"
            + "[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false, $true)\n"
            + "function Invoke-IrS1CapturedProcess {\n"
            + "    [CmdletBinding()]\n"
            + "    param(\n"
            + "        [Parameter(Mandatory = $true)][string]$FilePath,\n"
            + "        [Parameter(Mandatory = $true)][string]$Arguments,\n"
            + "        [Parameter(Mandatory = $true)][string]$WorkingDirectory\n"
            + "    )\n"
            + f'    $standardOutput = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("{encoded_summary}"))\n'
            + "    return [pscustomobject]@{\n"
            + "        ExitCode = 0\n"
            + "        StandardOutput = $standardOutput\n"
            + '        StandardError = ""\n'
            + "    }\n"
            + "}\n"
            + focused_gate_function
            + "\n"
            + f'$caseRoot = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("{encoded_case_root}"))\n'
            + "Invoke-IrS1FocusedPytestGate -FilePath 'stubbed-python.exe' "
            + "-WorkingDirectory $caseRoot -FocusedArguments @('-q') -ExpectedPassCount 1\n"
            + '[Console]::Out.Write("SUMMARY-ACCEPTED")\n',
            encoding="utf-8-sig",
            newline="\n",
        )
        return _run_windows_powershell_file(case_harness)

    for case_name, summary in (
        ("short duration", "1 passed in 0.01s\r\n"),
        ("long duration", "1 passed in 60.00s (0:01:00)\r\n"),
    ):
        success_root = tmp_path / case_name
        success = run_focused_success_summary(success_root, summary)
        assert success.returncode == 0, success.stderr
        assert success.stderr == ""
        assert "SUMMARY-ACCEPTED" in success.stdout
        assert not tuple(success_root.glob(".mrie-ir-s1-focused-*.args"))

    def run_focused_gate(case_root: Path, function_source: str) -> subprocess.CompletedProcess[str]:
        case_root.mkdir(parents=True)
        failing_test = case_root / "test_focused_failure_雪.py"
        failing_test.write_text(
            "import sys\n\n"
            "def test_focused_failure() -> None:\n"
            '    print("FOCUSED-STDOUT-雪", flush=True)\n'
            '    print("FOCUSED-STDERR-Ω", file=sys.stderr, flush=True)\n'
            '    raise AssertionError("candidate24 expected failure")\n',
            encoding="utf-8",
            newline="\n",
        )
        case_harness = case_root / "focused gate harness.ps1"
        encoded_case_python = base64.b64encode(
            str(ROOT / ".venv/Scripts/python.exe").encode()
        ).decode()
        encoded_case_root = base64.b64encode(str(case_root).encode()).decode()
        encoded_failing_test = base64.b64encode(str(failing_test).encode()).decode()
        case_harness.write_text(
            '$ErrorActionPreference = "Stop"\n'
            "Set-StrictMode -Version Latest\n"
            + "[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false, $true)\n"
            + captured_process_function
            + "\n"
            + function_source
            + "\n"
            + f'$pythonPath = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("{encoded_case_python}"))\n'
            + f'$caseRoot = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("{encoded_case_root}"))\n'
            + f'$failingTest = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("{encoded_failing_test}"))\n'
            + "$focusedArguments = @(\n"
            + '    "-q", "-s", "--color=no", "--noconftest",\n'
            + '    "-p", "no:cacheprovider", "-W", "error", $failingTest\n'
            + ")\n"
            + "Invoke-IrS1FocusedPytestGate -FilePath $pythonPath "
            + "-WorkingDirectory $caseRoot -FocusedArguments $focusedArguments "
            + "-ExpectedPassCount 1\n"
            + '[Console]::Out.Write("CONTINUED-AFTER-FAILED-FOCUSED-GATE")\n',
            encoding="utf-8-sig",
            newline="\n",
        )
        return _run_windows_powershell_file(case_harness)

    exact = run_focused_gate(tmp_path / "exact outer failure", focused_gate_function)
    assert exact.returncode == 1
    assert "FOCUSED-STDOUT-雪" in exact.stdout
    assert "FOCUSED-STDERR-Ω" in exact.stdout
    assert "CONTINUED-AFTER-FAILED-FOCUSED-GATE" not in exact.stdout
    assert "failed with exit code 1." in exact.stderr
    assert not tuple((tmp_path / "exact outer failure").glob(".mrie-ir-s1-focused-*.args"))

    exit_assignment = "$focusedExitCode = [int]$focusedProcess.ExitCode"
    overwritten_gate = _replace_once(
        focused_gate_function,
        exit_assignment,
        exit_assignment + "\n    $focusedExitCode = 0",
    )
    overwritten_source = check_source.replace(
        focused_gate_function,
        overwritten_gate,
        1,
    )
    assert not _candidate24_focused_gate_surface_is_exact(overwritten_source)
    overwritten = run_focused_gate(tmp_path / "overwritten exit", overwritten_gate)
    assert overwritten.returncode == 1
    assert "failed with exit code 1." not in overwritten.stderr
    assert "did not pass its exact frozen test inventory" in overwritten.stderr
    assert "CONTINUED-AFTER-FAILED-FOCUSED-GATE" not in overwritten.stdout
    assert not tuple((tmp_path / "overwritten exit").glob(".mrie-ir-s1-focused-*.args"))

    nonzero_guard = (
        "    if ($focusedExitCode -ne 0) {\n"
        '        throw "IR-S1 synthetic rehearsal or adversarial pre-gate failed with exit code '
        '$focusedExitCode."\n'
        "    }\n"
    )
    bypassed_gate = _replace_once(focused_gate_function, nonzero_guard, "")
    bypassed_source = check_source.replace(focused_gate_function, bypassed_gate, 1)
    assert not _candidate24_focused_gate_surface_is_exact(bypassed_source)
    bypassed = run_focused_gate(tmp_path / "bypassed guard", bypassed_gate)
    assert bypassed.returncode == 1
    assert "failed with exit code 1." not in bypassed.stderr
    assert "did not pass its exact frozen test inventory" in bypassed.stderr
    assert "CONTINUED-AFTER-FAILED-FOCUSED-GATE" not in bypassed.stdout
    assert not tuple((tmp_path / "bypassed guard").glob(".mrie-ir-s1-focused-*.args"))


def test_ir_s1_candidate23_harness_transport_is_windows_safe(tmp_path: Path) -> None:
    security_source = SECURITY_SCRIPT.read_text(encoding="utf-8")
    contract_function = _entry_contract_function(security_source)
    behavior_contract_function = _replace_once(
        contract_function,
        "    foreach ($frozenFileContract in $irS1FrozenFileContracts) {",
        "    foreach ($frozenFileContract in @()) {",
    )
    coordinator_source = COORDINATOR_SCRIPT.read_text(encoding="utf-8")
    broker_source = BROKER_SCRIPT.read_text(encoding="utf-8")
    case_root = tmp_path / "transport \U0001f680 path with spaces"
    harness_path = case_root / "entry-contract-harness.ps1"
    program = _entry_contract_harness_program(case_root, behavior_contract_function)
    command = _windows_powershell_file_command(harness_path)
    expected_command = (
        str(POWERSHELL),
        "-NoLogo",
        "-NoProfile",
        "-NonInteractive",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        str(harness_path),
    )
    command_line = subprocess.list2cmdline(command)
    expected_command_line_length = len(command_line.encode("utf-16-le", errors="strict")) // 2 + 1

    assert len(base64.b64encode(program.encode("utf-16-le"))) > (WINDOWS_PROCESS_COMMAND_LINE_LIMIT)
    assert command == expected_command
    assert " " in str(harness_path)
    assert command_line.count("\U0001f680") == 1
    assert command[-2:] == ("-File", str(harness_path))
    assert "-EncodedCommand" not in command
    assert all(behavior_contract_function not in argument for argument in command)
    assert expected_command_line_length == len(command_line) + 2
    assert _windows_process_command_line_length(command) == expected_command_line_length
    assert expected_command_line_length <= WINDOWS_PROCESS_COMMAND_LINE_LIMIT

    astral_count = WINDOWS_PROCESS_COMMAND_LINE_LIMIT // 2 + 17
    overlimit_path = Path("C:/") / ("\U0001f680" * astral_count + ".ps1")
    overlimit_command = _windows_powershell_file_command(overlimit_path)
    overlimit_command_line = subprocess.list2cmdline(overlimit_command)
    legacy_code_point_length = len(overlimit_command_line) + 1
    exact_code_unit_length = (
        len(overlimit_command_line.encode("utf-16-le", errors="strict")) // 2 + 1
    )
    assert legacy_code_point_length <= WINDOWS_PROCESS_COMMAND_LINE_LIMIT
    assert exact_code_unit_length > WINDOWS_PROCESS_COMMAND_LINE_LIMIT
    assert _windows_process_command_line_length(overlimit_command) == exact_code_unit_length

    captured_result = subprocess.CompletedProcess(
        args=expected_command,
        returncode=0,
        stdout="",
        stderr="",
    )
    with mock.patch.object(subprocess, "run", return_value=captured_result) as process_run:
        result = _run_entry_contract_harness(
            case_root,
            behavior_contract_function,
            coordinator_source,
            broker_source,
        )
        assert result is captured_result
        process_run.assert_called_once_with(
            expected_command,
            cwd=ROOT,
            env=WINDOWS_POWERSHELL_ENV,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            check=False,
            text=True,
            encoding="utf-8",
            timeout=10,
        )
        process_run.reset_mock()
        try:
            _run_windows_powershell_file(overlimit_path)
        except AssertionError as error:
            assert "exceeds the Windows process command-line limit" in str(error)
        else:
            raise AssertionError("Over-limit UTF-16 file command was not rejected.")
        process_run.assert_not_called()

    harness_bytes = harness_path.read_bytes()
    assert harness_bytes == b"\xef\xbb\xbf" + program.encode("utf-8")
    assert b"\r\n" not in harness_bytes

    synthetic_tree = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    functions = {
        node.name: node for node in synthetic_tree.body if isinstance(node, ast.FunctionDef)
    }
    harness_function = functions["_run_entry_contract_harness"]
    harness_direct_calls = [
        node.func.id
        for node in ast.walk(harness_function)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    ]
    assert harness_direct_calls.count("_entry_contract_harness_program") == 1
    assert harness_direct_calls.count("_run_windows_powershell_file") == 1
    assert "_run_windows_powershell_program" not in harness_direct_calls
    harness_runner_calls = [
        node
        for node in ast.walk(harness_function)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "_run_windows_powershell_file"
    ]
    assert len(harness_runner_calls) == 1
    assert isinstance(harness_runner_calls[0].args[0], ast.Name)
    assert harness_runner_calls[0].args[0].id == "harness_path"
    harness_writes = [
        node
        for node in ast.walk(harness_function)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "harness_path"
        and node.func.attr == "write_text"
    ]
    assert len(harness_writes) == 1
    assert isinstance(harness_writes[0].args[0], ast.Call)
    assert isinstance(harness_writes[0].args[0].func, ast.Name)
    assert harness_writes[0].args[0].func.id == "_entry_contract_harness_program"
    assert [argument.id for argument in harness_writes[0].args[0].args] == [
        "case_root",
        "contract_function",
    ]
    write_keywords = {keyword.arg: keyword.value for keyword in harness_writes[0].keywords}
    assert ast.literal_eval(write_keywords["encoding"]) == "utf-8-sig"
    assert ast.literal_eval(write_keywords["newline"]) == "\n"

    runner_function = functions["_run_windows_powershell_file"]
    assert tuple(type(statement) for statement in runner_function.body) == (
        ast.Assign,
        ast.Assign,
        ast.If,
        ast.Return,
    )
    runner_direct_calls = [
        node.func.id
        for node in ast.walk(runner_function)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    ]
    assert runner_direct_calls.count("_windows_powershell_file_command") == 1
    assert runner_direct_calls.count("_windows_process_command_line_length") == 1
    command_assignments = [
        node
        for node in ast.walk(runner_function)
        if isinstance(node, ast.Assign)
        and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id == "command"
    ]
    assert len(command_assignments) == 1
    assert isinstance(command_assignments[0].value, ast.Call)
    assert isinstance(command_assignments[0].value.func, ast.Name)
    assert command_assignments[0].value.func.id == "_windows_powershell_file_command"
    assert isinstance(command_assignments[0].value.args[0], ast.Name)
    assert command_assignments[0].value.args[0].id == "script_path"

    def expression_root(node: ast.expr) -> ast.expr:
        while isinstance(node, (ast.Attribute, ast.Subscript)):
            node = node.value
        return node

    command_bindings = [
        node
        for node in ast.walk(runner_function)
        if isinstance(node, ast.Name)
        and node.id == "command"
        and isinstance(node.ctx, (ast.Store, ast.Del))
    ]
    assert command_bindings == [command_assignments[0].targets[0]]
    assert not any(
        isinstance(node, ast.AugAssign)
        and isinstance(expression_root(node.target), ast.Name)
        and expression_root(node.target).id == "command"
        for node in ast.walk(runner_function)
    )
    assert not any(
        isinstance(node, (ast.Attribute, ast.Subscript))
        and isinstance(node.ctx, (ast.Store, ast.Del))
        and isinstance(expression_root(node), ast.Name)
        and expression_root(node).id == "command"
        for node in ast.walk(runner_function)
    )

    length_assignment = runner_function.body[1]
    assert isinstance(length_assignment, ast.Assign)
    assert len(length_assignment.targets) == 1
    assert isinstance(length_assignment.targets[0], ast.Name)
    assert length_assignment.targets[0].id == "command_line_length"
    assert isinstance(length_assignment.value, ast.Call)
    assert isinstance(length_assignment.value.func, ast.Name)
    assert length_assignment.value.func.id == "_windows_process_command_line_length"
    assert len(length_assignment.value.args) == 1
    assert isinstance(length_assignment.value.args[0], ast.Name)
    assert length_assignment.value.args[0].id == "command"

    length_guard = runner_function.body[2]
    assert isinstance(length_guard, ast.If)
    assert isinstance(length_guard.test, ast.Compare)
    assert isinstance(length_guard.test.left, ast.Name)
    assert length_guard.test.left.id == "command_line_length"
    assert len(length_guard.test.ops) == 1
    assert isinstance(length_guard.test.ops[0], ast.Gt)
    assert len(length_guard.test.comparators) == 1
    assert isinstance(length_guard.test.comparators[0], ast.Name)
    assert length_guard.test.comparators[0].id == "WINDOWS_PROCESS_COMMAND_LINE_LIMIT"
    assert len(length_guard.body) == 1
    assert isinstance(length_guard.body[0], ast.Raise)
    assert not length_guard.orelse

    runner_return = runner_function.body[3]
    assert isinstance(runner_return, ast.Return)
    assert isinstance(runner_return.value, ast.Call)
    process_runs = [
        node
        for node in ast.walk(runner_function)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "subprocess"
        and node.func.attr == "run"
    ]
    assert len(process_runs) == 1
    assert process_runs[0] is runner_return.value
    assert isinstance(process_runs[0].args[0], ast.Name)
    assert process_runs[0].args[0].id == "command"


def test_ir_s1_candidate23_security_contract_is_behaviorally_bound(tmp_path: Path) -> None:
    security_source = SECURITY_SCRIPT.read_text(encoding="utf-8")
    contract_function = _entry_contract_function(security_source)
    behavior_contract_function = _replace_once(
        contract_function,
        "    foreach ($frozenFileContract in $irS1FrozenFileContracts) {",
        "    foreach ($frozenFileContract in @()) {",
    )
    coordinator_source = COORDINATOR_SCRIPT.read_text(encoding="utf-8")
    broker_source = BROKER_SCRIPT.read_text(encoding="utf-8")

    assert _candidate27_security_contract_surface_is_exact(security_source)
    exact = _run_entry_contract_harness(
        tmp_path / "exact",
        behavior_contract_function,
        coordinator_source,
        broker_source,
    )
    assert exact.returncode == 0, exact.stderr
    assert exact.stdout == "PASS"
    assert exact.stderr == ""

    guard = (
        "if ($UnexpectedArguments.Count -ne 0) {\n"
        '    throw "Unexpected positional arguments are prohibited."\n'
        "}\n"
    )
    guard_after_root = _replace_once(coordinator_source, guard + "\n", "")
    guard_after_root = _replace_once(
        guard_after_root,
        '$expectedRoot = "C:\\Projects\\Market Rotation Intelligence Engine"\n',
        '$expectedRoot = "C:\\Projects\\Market Rotation Intelligence Engine"\n\n' + guard,
    )
    entry_mutations = (
        (
            "parameter_count",
            _replace_once(
                coordinator_source,
                "    [Parameter(ValueFromRemainingArguments = $true)]",
                "    [string]$UnexpectedExtra,\n\n"
                "    [Parameter(ValueFromRemainingArguments = $true)]",
            ),
            "exposes an unexpected caller parameter",
        ),
        (
            "parameter_order",
            _replace_once(
                coordinator_source,
                "[object[]]$UnexpectedArguments = @()",
                "[object[]]$UnexpectedArgumentsDrift = @()",
            ),
            "parameter order differs from the reviewed contract",
        ),
        (
            "attribute_count",
            _replace_once(
                coordinator_source,
                "[Parameter(ValueFromRemainingArguments = $true)]\n    [object[]]",
                "[Parameter(ValueFromRemainingArguments = $true)]\n"
                "    [ValidateNotNull()]\n    [object[]]",
            ),
            "attributes differ from the reviewed object-array contract",
        ),
        (
            "type_count",
            _replace_once(
                coordinator_source,
                "[object[]]$UnexpectedArguments = @()",
                "[object][object[]]$UnexpectedArguments = @()",
            ),
            "attributes differ from the reviewed object-array contract",
        ),
        (
            "remaining_arguments_false",
            _replace_once(
                coordinator_source,
                "[Parameter(ValueFromRemainingArguments = $true)]",
                "[Parameter(ValueFromRemainingArguments = $false)]",
            ),
            "must use the one exact remaining-arguments attribute",
        ),
        (
            "default_nonempty",
            _replace_once(
                coordinator_source,
                "[object[]]$UnexpectedArguments = @()",
                '[object[]]$UnexpectedArguments = @("drift")',
            ),
            "must use the exact empty-array default",
        ),
        (
            "alias",
            _replace_once(
                coordinator_source,
                "    [string]$Mode,",
                '    [Alias("ModeAlias")]\n    [string]$Mode,',
            ),
            "exposes a prohibited parameter alias",
        ),
        (
            "second_catch_all",
            _replace_once(
                coordinator_source,
                '[Parameter(Mandatory = $true)]\n    [ValidateSet("REHEARSE_TOOL")]',
                "[Parameter(Mandatory = $true, ValueFromRemainingArguments = $true)]\n"
                '    [ValidateSet("REHEARSE_TOOL")]',
            ),
            "exposes an unreviewed catch-all input surface",
        ),
        (
            "automatic_args_case_variant",
            _replace_once(
                coordinator_source,
                guard,
                guard + "\n$ArGs.Count | Out-Null\n",
            ),
            "may not read the strict-mode-unsafe automatic args variable",
        ),
        (
            "guard_position",
            guard_after_root,
            "residual-input guard differs from the reviewed pre-state contract",
        ),
        (
            "guard_condition",
            _replace_once(
                coordinator_source,
                "$UnexpectedArguments.Count -ne 0",
                "$UnexpectedArguments.Count -gt 0",
            ),
            "residual-input guard differs from the reviewed pre-state contract",
        ),
        (
            "guard_else",
            _replace_once(
                coordinator_source,
                guard,
                guard.rstrip() + "\nelse {\n    $null = $UnexpectedArguments\n}\n",
            ),
            "residual-input guard differs from the reviewed pre-state contract",
        ),
        (
            "guard_body_count",
            _replace_once(
                coordinator_source,
                '    throw "Unexpected positional arguments are prohibited."',
                '    throw "Unexpected positional arguments are prohibited."\n'
                "    $null = $UnexpectedArguments",
            ),
            "residual-input guard differs from the reviewed pre-state contract",
        ),
        (
            "guard_throw_type",
            _replace_once(
                coordinator_source,
                '    throw "Unexpected positional arguments are prohibited."',
                '    $null = "Unexpected positional arguments are prohibited."',
            ),
            "residual-input guard differs from the reviewed pre-state contract",
        ),
    )
    for case_name, mutated_coordinator, expected_error in entry_mutations:
        completed = _run_entry_contract_harness(
            tmp_path / case_name,
            behavior_contract_function,
            mutated_coordinator,
            broker_source,
        )
        assert completed.returncode == 17
        assert completed.stdout == ""
        assert expected_error in completed.stderr

    stale_predicate = (
        "        $entryText = [System.IO.File]::ReadAllText($entryPath, "
        "[System.Text.Encoding]::UTF8)\n"
    )
    stale_contract_function = _replace_once(
        behavior_contract_function,
        stale_predicate,
        stale_predicate
        + "        if ([regex]::IsMatch($entryText, "
        + "'(?i)ValueFromRemainingArguments')) {\n"
        + '            throw "Alternate stale catch-all rejection."\n'
        + "        }\n",
    )
    stale = _run_entry_contract_harness(
        tmp_path / "alternate_stale_predicate",
        stale_contract_function,
        coordinator_source,
        broker_source,
    )
    assert stale.returncode == 17
    assert stale.stdout == ""
    assert "Alternate stale catch-all rejection." in stale.stderr

    assert not _candidate27_security_contract_surface_is_exact(
        security_source.replace("\n        Test-IrS1EntryContracts\n", "\n", 1)
    )
    assert not _candidate27_security_contract_surface_is_exact(
        security_source.replace(contract_function, stale_contract_function, 1)
    )


def test_ir_s1_candidate23_exact_contracts_are_frozen() -> None:
    adversarial_source = ADVERSARIAL_TEST.read_text(encoding="utf-8")
    security_source = SECURITY_SCRIPT.read_text(encoding="utf-8")
    coordinator_source = COORDINATOR_SCRIPT.read_text(encoding="utf-8")
    broker_source = BROKER_SCRIPT.read_text(encoding="utf-8")
    tree = ast.parse(adversarial_source)
    functions = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    parent_death_source = ast.get_source_segment(
        adversarial_source,
        functions["test_parent_death_terminates_job_then_cleans_exact_fake_state"],
    )
    assert parent_death_source is not None
    assert _parent_death_cleanup_contract_is_exact(adversarial_source)
    cleanup_counterfactuals = {
        "return_before_try": _replace_once(
            adversarial_source,
            """        stderr=subprocess.PIPE,
    )
    try:
        _wait_for_path(state_root / wait_marker)
""",
            """        stderr=subprocess.PIPE,
    )
    return
    try:
        _wait_for_path(state_root / wait_marker)
""",
        ),
        "return_inside_try": _replace_once(
            adversarial_source,
            """    try:
        _wait_for_path(state_root / wait_marker)
""",
            """    try:
        return
        _wait_for_path(state_root / wait_marker)
""",
        ),
        "swallowing_outer_handler": _replace_once(
            adversarial_source,
            """        _assert_recorded_processes_exited(state_root)
    finally:
""",
            """        _assert_recorded_processes_exited(state_root)
    except BaseException:
        pass
    finally:
""",
        ),
        "outer_else": _replace_once(
            adversarial_source,
            """        _assert_recorded_processes_exited(state_root)
    finally:
""",
            """        _assert_recorded_processes_exited(state_root)
    except BaseException:
        raise
    else:
        pass
    finally:
""",
        ),
        "missing_wait": _replace_once(
            adversarial_source,
            "                process.wait(timeout=5)\n",
            "                pass\n",
        ),
        "conditional_wait": _replace_once(
            adversarial_source,
            "                process.wait(timeout=5)\n",
            "                if process.poll() is None:\n"
            "                    process.wait(timeout=5)\n",
        ),
        "already_closed_only": _replace_once(
            _replace_once(
                adversarial_source,
                "                if process.stdout is not None:\n",
                "                if process.stdout is not None and process.stdout.closed:\n",
            ),
            "                if process.stderr is not None:\n",
            "                if process.stderr is not None and process.stderr.closed:\n",
        ),
        "reordered_closes": _replace_once(
            adversarial_source,
            """            try:
                if process.stdout is not None:
                    process.stdout.close()
            finally:
                if process.stderr is not None:
                    process.stderr.close()
""",
            """            try:
                if process.stderr is not None:
                    process.stderr.close()
            finally:
                if process.stdout is not None:
                    process.stdout.close()
""",
        ),
        "unreachable_wait": _replace_once(
            adversarial_source,
            "                process.wait(timeout=5)\n",
            "                if False:\n                    process.wait(timeout=5)\n",
        ),
        "misnested_wait": _replace_once(
            adversarial_source,
            """            try:
                if process.poll() is None:
                    process.kill()
            finally:
                process.wait(timeout=5)
""",
            """            if process.poll() is None:
                process.kill()
            process.wait(timeout=5)
""",
        ),
        "misnested_closes": _replace_once(
            adversarial_source,
            """            try:
                if process.stdout is not None:
                    process.stdout.close()
            finally:
                if process.stderr is not None:
                    process.stderr.close()
""",
            """            if process.stdout is not None:
                process.stdout.close()
            if process.stderr is not None:
                process.stderr.close()
""",
        ),
        "missing_stderr_close": _replace_once(
            adversarial_source,
            "                process.stderr.close()\n",
            "                pass\n",
        ),
    }
    for case_name, mutated_adversarial in cleanup_counterfactuals.items():
        ast.parse(mutated_adversarial)
        assert not _parent_death_cleanup_contract_is_exact(mutated_adversarial), case_name
    assignments = {
        target.id: node.value
        for node in tree.body
        if isinstance(node, ast.Assign)
        for target in node.targets
        if isinstance(target, ast.Name)
    }
    specifications = ast.literal_eval(assignments["RECORD_CONTRACT_SPECIFICATIONS"])
    compact_bytes = json.dumps(
        specifications,
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(specifications) == 41
    assert len(compact_bytes) == 5076
    assert hashlib.sha256(compact_bytes).hexdigest().upper() == (
        "ED8114A7A43AD5A7DF731A032BB16A374BBA5B86C7CBE219F41F7F4A3762C082"
    )
    expanded_records = []
    for name_template, schema, writer, transition in specifications:
        publication_stage = {
            "evidence-inventory.json": "INVENTORY_SEALED",
            "terminal.json": "TERMINAL_WRITTEN",
            "rehearsal-output-manifest.json": "OUTPUT_WRITTEN",
        }.get(name_template, "PRE_INVENTORY")
        max_count = (
            40
            if name_template == "continuous-revalidation-batch-{batch4}.json"
            else 2
            if "{ordinal4}" in name_template
            else 1
        )
        expanded_records.append(
            {
                "inventory_member": publication_stage == "PRE_INVENTORY",
                "max_count": max_count,
                "max_bytes": 65536,
                "name_template": name_template,
                "publication_stage": publication_stage,
                "schema": schema,
                "transition": transition,
                "writer": writer,
            }
        )
    expanded_bytes = json.dumps(
        {
            "records": expanded_records,
            "schema": "mrie.ir_s1_record_contract_manifest.v3",
        },
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(expanded_bytes) == 10848
    assert hashlib.sha256(expanded_bytes).hexdigest().upper() == (
        "2C42DC06254BF21E7F2B2DD4AA585BFC0E8E27BB371C7B433345FD8052E6D183"
    )
    timeout_registry_bytes = json.dumps(
        ast.literal_eval(assignments["TIMEOUT_SCENARIO_REGISTRY"]),
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(timeout_registry_bytes) == 276
    assert hashlib.sha256(timeout_registry_bytes).hexdigest().upper() == (
        "28D90DA8ED9D46B5F7C371859877D7332430166B9432732927480D327334D052"
    )

    def literal_registry(name: str) -> set[str]:
        node = assignments[name]
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
            assert isinstance(node.left, ast.Name)
            return set(ast.literal_eval(assignments[node.left.id])) | set(
                ast.literal_eval(node.right)
            )
        return set(ast.literal_eval(node))

    for registry_name, expected_count, expected_sha256 in (
        (
            "JOB_RECONCILIATION_RECEIPT_KEYS",
            18,
            "7833057F3D09AFCE24B526F7C98A222E2480DE1D7FB4F8E5C32CDF4C735C8498",
        ),
        (
            "COMMAND_TIMEOUT_KEYS",
            32,
            "71067DDD2A355E98E96B37BC8C771F1A5A3B45B21B3ABBC86F02366A9CCD7D4B",
        ),
        (
            "TERMINAL_KEYS",
            87,
            "3258998EC10C9B0EF5765D1ABF29D0D2BCBB1D4E11593E528EF919FFB4CF83E0",
        ),
    ):
        registry = sorted(literal_registry(registry_name))
        registry_bytes = json.dumps(
            registry,
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode("utf-8")
        assert len(registry) == expected_count
        assert hashlib.sha256(registry_bytes).hexdigest().upper() == expected_sha256
    for known_answer_sha256 in (
        "ACAC0830B9848FEC0803EC6952409BF685EACA1414CBCF7D6E235527AF234AA7",
        "AFC1DA737C115E68849EFAE90E42153522ABB60916A9F4EFFDAB01964FF9B253",
        "96226E942AB30B789228669400EA4150F988E573C54B323201DAAC172EEB82F5",
        "F0312149245BC3A9766E8FE6E878016C359B5B8EA0BB65CF054F49ED68900F99",
    ):
        assert known_answer_sha256 in adversarial_source
        assert known_answer_sha256 in security_source

    def canonical_serializer(source: str) -> str:
        start = source.index("function Compare-IrS1UnicodeScalarString")
        canonical_bytes = source.index("function ConvertTo-CanonicalBytes", start)
        end = source.index("\n}\n", canonical_bytes) + 3
        return re.sub(r"\s+", "", source[start:end])

    reviewed_serializer = canonical_serializer(security_source)
    assert canonical_serializer(coordinator_source) == reviewed_serializer
    assert canonical_serializer(broker_source) == reviewed_serializer
    for frozen_identity in (
        "ED8114A7A43AD5A7DF731A032BB16A374BBA5B86C7CBE219F41F7F4A3762C082",
        "2C42DC06254BF21E7F2B2DD4AA585BFC0E8E27BB371C7B433345FD8052E6D183",
        "28D90DA8ED9D46B5F7C371859877D7332430166B9432732927480D327334D052",
        "7833057F3D09AFCE24B526F7C98A222E2480DE1D7FB4F8E5C32CDF4C735C8498",
        "71067DDD2A355E98E96B37BC8C771F1A5A3B45B21B3ABBC86F02366A9CCD7D4B",
        "3258998EC10C9B0EF5765D1ABF29D0D2BCBB1D4E11593E528EF919FFB4CF83E0",
    ):
        assert frozen_identity in adversarial_source
        assert frozen_identity in security_source
    assert "0F579F" not in "\n".join((security_source, coordinator_source, broker_source))


def test_ir_s1_python_harness_has_exact_non_skippable_inventory() -> None:
    adversarial_source = ADVERSARIAL_TEST.read_text(encoding="utf-8")
    broker_source = BROKER_SCRIPT.read_text(encoding="utf-8")
    tree = ast.parse(adversarial_source)
    assignments = {
        target.id: node.value
        for node in tree.body
        if isinstance(node, ast.Assign)
        for target in node.targets
        if isinstance(target, ast.Name)
    }

    def literal_frozenset(name: str, registry_name: str) -> frozenset[str]:
        value = assignments[name]
        assert isinstance(value, ast.Call)
        assert isinstance(value.func, ast.Name)
        assert value.func.id == "frozenset"
        assert not value.keywords
        assert len(value.args) == 1
        argument = value.args[0]
        assert isinstance(argument, ast.Name)
        assert argument.id == registry_name
        registry = ast.literal_eval(assignments[registry_name])
        assert isinstance(registry, tuple)
        return frozenset(registry)

    scenarios = ast.literal_eval(assignments["SCENARIOS"])
    assert scenarios == (
        "success",
        "mutate_then_throw",
        "rule_drift",
        "filter_drift",
        "service_drift",
        "profile_drift",
        "command_timeout",
        "hung_ordinary_command",
        "deadline_cadence_collision",
        "fast_schedule_capacity_boundary",
        "completion_handoff_deadline_crossing",
        "deadline_revalidation_crossing",
        "delayed_permit_consumption",
        "deadline_permit_binding_mismatch",
        "batch_flush_deadline_crossing",
        "next_deadline_transition_pause",
        "posttermination_observation_failure",
        "stale_lease",
        "replayed_lease",
        "stale_state",
        "child_before_start",
        "cleanup_while_active",
        "fingerprint_mismatch",
        "skipped_revalidation",
        "duplicate_revalidation",
        "final_boundary_expiry",
        "continuous_rule_drift",
        "continuous_filter_drift",
        "continuous_service_drift",
        "continuous_profile_drift",
        "monitor_overrun",
        "policy_shape_tamper",
    )
    assert ast.literal_eval(assignments["COMMAND_MAXIMUM_DURATION_MILLISECONDS"]) == 10_000
    assert ast.literal_eval(assignments["SHORT_FIXTURE_DEADLINE_MILLISECONDS"]) == 1_000
    assert literal_frozenset(
        "SHORT_FIXTURE_DEADLINE_SCENARIOS",
        "SHORT_FIXTURE_DEADLINE_SCENARIO_REGISTRY",
    ) == {
        "command_timeout",
        "deadline_cadence_collision",
        "completion_handoff_deadline_crossing",
        "deadline_revalidation_crossing",
        "delayed_permit_consumption",
        "batch_flush_deadline_crossing",
        "next_deadline_transition_pause",
        "posttermination_observation_failure",
    }
    assert literal_frozenset("TIMEOUT_SCENARIOS", "TIMEOUT_SCENARIO_REGISTRY") == {
        "command_timeout",
        "hung_ordinary_command",
        "deadline_cadence_collision",
        "completion_handoff_deadline_crossing",
        "deadline_revalidation_crossing",
        "delayed_permit_consumption",
        "batch_flush_deadline_crossing",
        "next_deadline_transition_pause",
        "posttermination_observation_failure",
    }
    assert ast.literal_eval(assignments["IMMEDIATE_DRIFT_SCENARIOS"]) == {
        "rule_drift": "RULES",
        "filter_drift": "FILTERS",
        "service_drift": "SERVICES",
        "profile_drift": "PROFILES",
    }
    assert ast.literal_eval(assignments["CONTINUOUS_DRIFT_SCENARIOS"]) == {
        "continuous_rule_drift": "RULES",
        "continuous_filter_drift": "FILTERS",
        "continuous_service_drift": "SERVICES",
        "continuous_profile_drift": "PROFILES",
    }
    bounded_failure_scenarios = ast.literal_eval(assignments["BOUNDED_FAILURE_SCENARIOS"])
    assert bounded_failure_scenarios == (
        "authorization_file_mismatch",
        "identity_manifest_mismatch",
        "consumed_record_mismatch",
        "mutable_backend_replacement",
        "unexpected_evidence_artifact",
        "command_descriptor_mutation",
        "child_identity_replay",
        "job_reconciliation_nonconvergence",
    )
    assert ast.literal_eval(assignments["BOUNDED_FAILURE_DETAILS"]) == {
        "authorization_file_mismatch": "AUTHORIZATION_FILE_MISMATCH",
        "identity_manifest_mismatch": "GOVERNING_IDENTITY_MISMATCH",
        "consumed_record_mismatch": "CONSUMED_RECORD_MISMATCH",
        "mutable_backend_replacement": "MUTABLE_BACKEND_IDENTITY_MISMATCH",
        "unexpected_evidence_artifact": "UNEXPECTED_EVIDENCE_ARTIFACT",
        "command_descriptor_mutation": "BOUNDED_BROKER_FAILURE",
        "child_identity_replay": "BOUNDED_BROKER_FAILURE",
        "job_reconciliation_nonconvergence": "JOB_RECONCILIATION_NONCONVERGENCE",
    }
    assert ast.literal_eval(assignments["AUTHORIZATION_BINDING_KEYS"]) == {
        "authorization_envelope_sha256",
        "authorization_id",
        "authorization_payload_sha256",
    }
    governing_identity_paths = assignments["GOVERNING_IDENTITY_PATHS"]
    assert isinstance(governing_identity_paths, ast.Tuple)
    governing_identity_roles = tuple(
        ast.literal_eval(identity.elts[0]) for identity in governing_identity_paths.elts
    )
    assert len(governing_identity_roles) == len(set(governing_identity_roles)) == 22
    assert governing_identity_roles == tuple(sorted(governing_identity_roles))
    parent_death_cases = ast.literal_eval(assignments["PARENT_DEATH_CASES"])
    assert parent_death_cases == (
        (
            "parent_death_before_barrier",
            "broker-started.json",
            "COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED",
        ),
        (
            "parent_death_after_barrier",
            "barrier-ready.json",
            "COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED",
        ),
        (
            "parent_death_after_lease",
            "start-lease-0001.json",
            "COORDINATOR_LOSS_AFTER_LEASE_CONTAINED",
        ),
        (
            "parent_death",
            "child-running-0001.json",
            "COORDINATOR_LOSS_CONTAINED",
        ),
    )
    record_contract_specifications = ast.literal_eval(assignments["RECORD_CONTRACT_SPECIFICATIONS"])
    assert len(record_contract_specifications) == 41
    assert len({contract[0] for contract in record_contract_specifications}) == 41
    encoded_record_contracts = json.dumps(
        record_contract_specifications,
        ensure_ascii=True,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(encoded_record_contracts) == 5076
    assert hashlib.sha256(encoded_record_contracts).hexdigest().upper() == (
        "ED8114A7A43AD5A7DF731A032BB16A374BBA5B86C7CBE219F41F7F4A3762C082"
    )
    assert {
        (
            "candidate-identities.json",
            "mrie.ir_s1_candidate_identities.v2",
            "COORDINATOR",
            "CREATE_ONCE_BEFORE_BROKER",
        ),
        (
            "command-deadline-{ordinal4}.json",
            "mrie.ir_s1_command_deadline.v5",
            "BROKER",
            "CREATE_ONCE_AFTER_RETAINED_CHILD_READINESS_BINDING",
        ),
        (
            "command-timeout-observed-{ordinal4}.json",
            "mrie.ir_s1_command_timeout_observed.v5",
            "BROKER",
            "CREATE_ONCE_AFTER_TERMINATE_FIRST_BOUNDED_RECONCILIATION",
        ),
        (
            "continuous-revalidation-batch-{batch4}.json",
            "mrie.ir_s1_continuous_revalidation_batch.v2",
            "BROKER",
            "CREATE_ONCE_FOR_TEN_PREDEADLINE_SAMPLES_IN_GLOBAL_HASH_CHAIN",
        ),
        (
            "drift-injection-{ordinal4}.json",
            "mrie.ir_s1_drift_injection.v1",
            "BROKER",
            "CREATE_ONCE_BEFORE_SYNTHETIC_DRIFT_INJECTION",
        ),
        (
            "fake-policy-backend.json",
            "mrie.ir_s1_project_local_fake_policy.v2",
            "BROKER",
            "EXACT_REPLACEMENT_FAKE_POLICY_TRANSITION",
        ),
        (
            "fake-policy-cleanup.json",
            "mrie.ir_s1_fake_policy_cleanup.v4",
            "BROKER",
            "CREATE_ONCE_AFTER_ZERO_PROCESS_RECONCILIATION",
        ),
        (
            "mutation-intent.json",
            "mrie.ir_s1_fake_mutation_intent.v3",
            "BROKER",
            "CREATE_ONCE_BEFORE_FIRST_FAKE_MUTATION",
        ),
        (
            "monitor-overrun-observed-{ordinal4}.json",
            "mrie.ir_s1_monitor_overrun.v6",
            "BROKER",
            "CREATE_ONCE_BEFORE_COMMAND_DEADLINE_ON_FIRST_MISSED_MONOTONIC_CADENCE",
        ),
        (
            "policy-tamper-observed.json",
            "mrie.ir_s1_fake_policy_tamper_proof.v1",
            "BROKER",
            "CREATE_ONCE_AFTER_ALL_IN_MEMORY_TAMPERS_REJECTED",
        ),
        (
            "rule-disposition-ipv4.json",
            "mrie.ir_s1_fake_rule_disposition.v3",
            "BROKER",
            "CREATE_ONCE_BEFORE_FAKE_IPV4_MUTATION",
        ),
        (
            "rule-disposition-ipv6.json",
            "mrie.ir_s1_fake_rule_disposition.v3",
            "BROKER",
            "CREATE_ONCE_BEFORE_FAKE_IPV6_MUTATION",
        ),
        (
            "rule-final-success-ipv4.json",
            "mrie.ir_s1_fake_rule_final_success.v1",
            "BROKER",
            "CREATE_ONCE_AFTER_FAKE_IPV4_MUTATION_VALIDATION",
        ),
        (
            "rule-final-success-ipv6.json",
            "mrie.ir_s1_fake_rule_final_success.v1",
            "BROKER",
            "CREATE_ONCE_AFTER_FAKE_IPV6_MUTATION_VALIDATION",
        ),
        (
            "start-lease-{ordinal4}.json",
            "mrie.ir_s1_start_lease.v3",
            "BROKER",
            "CREATE_ONCE_AFTER_MONOTONIC_REVALIDATION_AND_BOUND_DEADLINE",
        ),
        (
            "terminal.json",
            "mrie.ir_s1_boundary_tool_rehearsal.v6",
            "BROKER",
            "CREATE_ONCE_AFTER_EVIDENCE_INVENTORY",
        ),
    }.issubset(record_contract_specifications)
    assert '"schema": "mrie.ir_s1_host_boundary_authorization_payload.v7"' in (adversarial_source)
    assert '"schema": "mrie.ir_s1_governing_identity_manifest.v1"' in adversarial_source
    assert 'assert payload["governing_identity_count"] == len(' in adversarial_source
    assert '== identities["governing_identity_manifest_sha256"]' in adversarial_source
    assert "operation_sequences = (2, 4)" in adversarial_source
    assert 'pending["disposition"] == "PENDING_OR_UNKNOWN"' in adversarial_source
    assert 'final["ledger_sequence"] == pending["ledger_sequence"] + 1' in adversarial_source
    assert 'final["disposition"] == "CREATED_EXACT_FAKE_RULE"' in adversarial_source
    assert "pending_disposition_sha256" in adversarial_source
    assert 'expected_count = 1 if scenario == "mutate_then_throw" else 2' in (adversarial_source)
    assert 'if scenario in {"stale_state", "parent_death_before_barrier"}' in (adversarial_source)
    assert 'overrun["schema"] == "mrie.ir_s1_monitor_overrun.v6"' in adversarial_source
    assert 'overrun["sample_admitted"] is False' in adversarial_source
    assert "COMMAND_MAXIMUM_DURATION_MILLISECONDS = 10_000" in adversarial_source
    assert "SHORT_FIXTURE_DEADLINE_MILLISECONDS = 1_000" in adversarial_source
    assert "assert set(deadline) == COMMAND_DEADLINE_KEYS" in adversarial_source
    assert "assert set(timeout) == COMMAND_TIMEOUT_KEYS" in adversarial_source
    assert 'timeout["no_post_deadline_sequence_proof_sha256"]' in adversarial_source
    assert "assert set(fake_cleanup) == FAKE_CLEANUP_KEYS" in adversarial_source
    for candidate_23_fragment in (
        'COMMAND_DESCRIPTOR_SCHEMA = "mrie.ir_s1_command_descriptor.v1"',
        'DEADLINE_TRANSITION_PERMIT_SCHEMA = "mrie.ir_s1_deadline_transition_permit.v2"',
        'CHILD_IDENTITY_SCHEME = "PID_AND_PROCESS_CREATION_FILETIME_UTC"',
        '"mrie.ir_s1_suspended_child.v2"',
        '"mrie.ir_s1_synthetic_cleanup.v2"',
        '"command_descriptor_mutation"',
        '"child_identity_replay"',
        '"next_deadline_transition_pause"',
        '"posttermination_observation_failure"',
        '"job_reconciliation_nonconvergence"',
        'synthetic_cleanup["coordinator_preinventory_writes_closed"] is True',
    ):
        assert candidate_23_fragment in adversarial_source
    for retained_child_liveness_fragment in (
        "public void RevalidateActiveIdentity()",
        "WaitForSingleObject(retained, 0)",
        "child.RevalidateActiveIdentity()",
        "$childProcessIdentity.RevalidateActiveIdentity()",
        "$script:pendingNextCommandBinding.ChildProcessIdentity.RevalidateActiveIdentity()",
        "$commandBinding.ChildProcessIdentity.RevalidateActiveIdentity()",
    ):
        assert retained_child_liveness_fragment in broker_source
    assert broker_source.count(".RevalidateActiveIdentity()") == 4
    assert 'terminal["schema"] == "mrie.ir_s1_boundary_tool_rehearsal.v6"' in (adversarial_source)
    assert "unadmitted_names=frozenset({artifact_name})" in adversarial_source
    functions = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    assert {
        "test_canonical_json_v1_and_candidate23_exact_registries_are_frozen",
        "test_exact_entry_paths_contain_every_rehearsal_scenario",
        "test_invariant_specific_broker_failures_are_bounded",
        "test_capacity_cap_plus_one_is_rejected_before_state_or_authority",
        "test_inventory_seal_failure_is_nonterminal_and_leaves_no_postseal_evidence",
        "test_parent_death_terminates_job_then_cleans_exact_fake_state",
        "test_terminal_is_semantically_deterministic_for_equivalent_rehearsals",
        "test_create_once_state_and_broker_request_replay_fail_closed",
        "test_broker_rejects_non_derived_and_reparse_request_paths",
        "test_entry_surface_is_rehearsal_only_and_contains_no_forbidden_operation",
        "test_command_deadline_policy_has_no_optional_or_scenario_only_path",
        "test_unknown_mode_scenario_and_extra_argument_are_rejected_before_state",
    }.issubset(functions)
    expected_synthetic_functions = (
        "test_ir_s1_gate_is_explicit_offline_and_mutually_exclusive",
        "test_ir_s1_gate_executes_mutual_exclusion_before_verification",
        "test_ir_s1_powershell_inventory_transports_space_path_via_stdin",
        "test_ir_s1_security_transports_quoted_multiline_python_via_stdin",
        "test_ir_s1_mode_is_propagated_through_security_gate",
        "test_ir_s1_security_initializes_strict_utf8_before_canonical_use",
        "test_ir_s1_security_preserves_distinct_unicode_keys_and_all_serializers_use_exclusive_escapes",
        "test_ir_s1_candidate24_focused_gate_failure_path_is_behaviorally_bound",
        "test_ir_s1_candidate23_harness_transport_is_windows_safe",
        "test_ir_s1_candidate23_security_contract_is_behaviorally_bound",
        "test_ir_s1_candidate23_exact_contracts_are_frozen",
        "test_ir_s1_python_harness_has_exact_non_skippable_inventory",
        "test_ir_s1_gate_runs_focused_proof_before_complete_gate",
        "test_ir_s1_gate_preserves_security_and_current_checkpoint_checks",
        "test_ir_s1_gate_contains_no_real_boundary_or_network_command",
    )
    synthetic_tree = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    synthetic_functions = tuple(
        node.name
        for node in synthetic_tree.body
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
    )
    assert synthetic_functions == expected_synthetic_functions
    adversarial_prefix = "tests/test_ir_s1_boundary_adversarial.py::"
    expected_adversarial_nodes = (
        f"{adversarial_prefix}test_canonical_json_v1_and_candidate23_exact_registries_are_frozen",
        *(
            f"{adversarial_prefix}test_exact_entry_paths_contain_every_rehearsal_scenario"
            f"[{scenario}]"
            for scenario in scenarios
        ),
        *(
            f"{adversarial_prefix}test_invariant_specific_broker_failures_are_bounded[{scenario}]"
            for scenario in bounded_failure_scenarios
        ),
        f"{adversarial_prefix}test_capacity_cap_plus_one_is_rejected_before_state_or_authority",
        f"{adversarial_prefix}test_inventory_seal_failure_is_nonterminal_and_leaves_no_postseal_evidence",
        *(
            f"{adversarial_prefix}test_parent_death_terminates_job_then_cleans_exact_fake_state"
            f"[{case[0]}]"
            for case in parent_death_cases
        ),
        *(
            f"{adversarial_prefix}{function_name}"
            for function_name in (
                "test_terminal_is_semantically_deterministic_for_equivalent_rehearsals",
                "test_create_once_state_and_broker_request_replay_fail_closed",
                "test_broker_rejects_non_derived_and_reparse_request_paths",
                "test_entry_surface_is_rehearsal_only_and_contains_no_forbidden_operation",
                "test_command_deadline_policy_has_no_optional_or_scenario_only_path",
                "test_unknown_mode_scenario_and_extra_argument_are_rejected_before_state",
            )
        ),
    )
    synthetic_prefix = "tests/test_ir_s1_synthetic_gate.py::"
    expected_focused_nodes = (
        tuple(
            f"{synthetic_prefix}{function_name}" for function_name in expected_synthetic_functions
        )
        + expected_adversarial_nodes
    )
    assert len(scenarios) + len(bounded_failure_scenarios) + len(parent_death_cases) == 44
    assert len(expected_adversarial_nodes) == 53
    assert len(expected_focused_nodes) == 68
    assert _focused_test_inventory(CHECK_SCRIPT.read_text(encoding="utf-8")) == (
        expected_focused_nodes
    )
    assert all(
        argument.arg != "tmp_path"
        for function in functions.values()
        for argument in (*function.args.posonlyargs, *function.args.args, *function.args.kwonlyargs)
    )
    prohibited_pytest_calls = {"skip", "skipif", "xfail"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            assert not (node.value.id == "pytest" and node.attr in prohibited_pytest_calls)


def test_ir_s1_gate_runs_focused_proof_before_complete_gate() -> None:
    script = CHECK_SCRIPT.read_text(encoding="utf-8")

    focused_gate = script.index("Invoke-IrS1FocusedPytestGate `")
    pip_gate = script.index("& $venvPython -I -m pip check")
    complete_gate = script.index("& $venvPython -I -m pytest @pytestBoundaryArgs --cov=mrie")
    clean_checks = [
        offset
        for offset in range(len(script))
        if script.startswith("& $securityScript -RequireClean -IrS1OfflineVerification", offset)
    ]
    assert len(clean_checks) == 2
    assert clean_checks[0] < pip_gate < focused_gate < clean_checks[1] < complete_gate
    assert focused_gate < complete_gate
    assert "$irS1ExpectedPassCount = 68" in script
    assert "test_ir_s1_gate_executes_mutual_exclusion_before_verification" in script
    assert "test_exact_entry_paths_contain_every_rehearsal_scenario[success]" in script
    assert (
        "test_exact_entry_paths_contain_every_rehearsal_scenario[final_boundary_expiry]" in script
    )
    assert "continuous_profile_drift" in script
    assert "hung_ordinary_command" in script
    assert "deadline_cadence_collision" in script
    assert "monitor_overrun" in script
    assert "policy_shape_tamper" in script
    assert "test_invariant_specific_broker_failures_are_bounded" in script
    assert "identity_manifest_mismatch" in script
    assert "unexpected_evidence_artifact" in script
    assert "parent_death_after_lease" in script
    assert "test_parent_death_terminates_job_then_cleans_exact_fake_state" in script
    assert "test_terminal_is_semantically_deterministic_for_equivalent_rehearsals" in script
    assert "test_command_deadline_policy_has_no_optional_or_scenario_only_path" in script
    assert "@($irS1FocusedTests | Sort-Object -Unique).Count" in script
    assert '@("-m", "not live_raw")' in script
    assert "PYTEST_DISABLE_PLUGIN_AUTOLOAD" in script
    assert "COVERAGE_PROCESS_START" in script
    assert "COVERAGE_RCFILE" in script
    assert "--noconftest" in script
    assert '                "-p",\n                "no:cacheprovider",\n' in script
    assert '"(?i)\\b\\d+ (skipped|xfailed|xpassed|deselected)\\b"' in script
    assert "IR-S1 focused lifecycle proof may not skip, xfail, or deselect any test." in script
    assert "IR-S1 focused lifecycle proof did not pass its exact frozen test inventory." in script


def test_ir_s1_gate_preserves_security_and_current_checkpoint_checks() -> None:
    script = CHECK_SCRIPT.read_text(encoding="utf-8")
    phase = CURRENT_PHASE.read_text(encoding="utf-8")
    canonical_candidate_22 = (
        "Candidate 22 is rejected, unexecuted, not accepted, and must never be executed."
    )
    stale_candidate_22 = "Candidate 22 is rejected and must never be executed."
    candidate_24_retired = (
        "Candidate 24 is not runtime approved, is retired, and must not be rerun."
    )
    candidate_25_frozen = (
        "Candidate 25 is frozen for fresh independent exact-byte static review only and "
        "remains unexecuted, not accepted, and not executable."
    )
    candidate_25_retired = (
        "Candidate 25 is not runtime approved, is retired, and must not be rerun."
    )
    candidate_26_frozen = (
        "Candidate 26 is frozen for fresh independent exact-byte static review only and "
        "remains unexecuted, not accepted, and not executable."
    )
    candidate_26_rejected = (
        "Candidate 26 is rejected, unexecuted, not accepted, and must never be executed."
    )
    candidate_27_frozen = (
        "Candidate 27 is frozen for fresh independent exact-byte static review only and "
        "remains unexecuted, not accepted, and not executable."
    )
    candidate_27_rejected = (
        "Candidate 27 is rejected, unexecuted, not accepted, and must never be executed."
    )
    candidate_28_frozen = (
        "Candidate 28 is frozen for fresh independent exact-byte static review only and "
        "remains unexecuted, not accepted, and not executable."
    )

    assert CURRENT_CHECKPOINT == EXPECTED_CHECKPOINT
    assert CURRENT_PHASE_SUBSTRING in phase
    assert canonical_candidate_22 in CURRENT_CANDIDATE_PHASE_ANCHORS
    assert stale_candidate_22 not in CURRENT_CANDIDATE_PHASE_ANCHORS
    assert phase.count(canonical_candidate_22) == 1
    assert candidate_24_retired in CURRENT_CANDIDATE_PHASE_ANCHORS
    assert candidate_25_frozen in CURRENT_CANDIDATE_PHASE_ANCHORS
    assert candidate_25_retired in CURRENT_CANDIDATE_PHASE_ANCHORS
    assert candidate_26_frozen in CURRENT_CANDIDATE_PHASE_ANCHORS
    assert candidate_26_rejected in CURRENT_CANDIDATE_PHASE_ANCHORS
    assert candidate_27_frozen in CURRENT_CANDIDATE_PHASE_ANCHORS
    assert candidate_27_rejected in CURRENT_CANDIDATE_PHASE_ANCHORS
    assert candidate_28_frozen in CURRENT_CANDIDATE_PHASE_ANCHORS
    assert all(anchor in phase for anchor in CURRENT_CANDIDATE_PHASE_ANCHORS)
    assert CURRENT_CANDIDATE_STATUS == (
        "IR-S1 Replacement Full Candidate 28 — OFFLINE / UNEXECUTED / STATIC_CANDIDATE / "
        "PENDING_FRESH_INDEPENDENT_REVIEW / NOT_ACCEPTED / NOT_EXECUTABLE"
    )
    assert __version__ == EXPECTED_TOOL_VERSION
    assert "security_check.ps1" in script
    assert "-IrS1OfflineVerification" in script
    assert "-RequireClean" in script
    assert '$expectedCheckpoint = "IR-S1 " + [char]0x2014 +' in script
    assert '" Safe Rehearsal Boundary Offline Design and Synthetic Proof"' in script
    assert "$moduleDoctor.current_checkpoint -cne $expectedCheckpoint" in script
    assert "$consoleDoctor.current_checkpoint -cne $expectedCheckpoint" in script
    assert '$moduleDoctor.tool_version -cne "0.1.0a0"' in script
    assert '$consoleDoctor.tool_version -cne "0.1.0a0"' in script
    assert "ConvertFrom-Json-AsHashtable" not in script.replace(" ", "")


def test_ir_s1_gate_contains_no_real_boundary_or_network_command() -> None:
    script = CHECK_SCRIPT.read_text(encoding="utf-8")
    forbidden_commands = (
        "New-NetFirewallRule",
        "Remove-NetFirewallRule",
        "Get-NetFirewallRule",
        "Get-NetFirewallProfile",
        "Get-NetFirewallPortFilter",
        "Get-NetFirewallAddressFilter",
        "Invoke-WebRequest",
        "Invoke-RestMethod",
        "curl.exe",
    )

    for command in forbidden_commands:
        assert command not in script
