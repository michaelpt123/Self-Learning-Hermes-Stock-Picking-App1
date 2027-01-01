"""Focused Rule 97 contracts for the dormant CPython supply bootstrap.

These tests inspect project-local source and deterministic fixture bytes only. They do
not launch PowerShell, Node, Python, the supplied runtime, or any other process. Passing
these tests later is static implementation evidence, not bootstrap, runtime, native,
provenance, containment, rehearsal, activation, Rule 2, or acceptance evidence.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import io
import json
import re
import struct
import zipfile
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Final

import pytest


PROJECT_ROOT: Final = Path(__file__).resolve().parents[1]
TEST_PATH: Final = Path(__file__).resolve()
TRANSPORT_PATH: Final = (
    PROJECT_ROOT / "scripts" / "phase3d_cpython_supply_bootstrap_transport.mjs"
)
ENTRYPOINT_PATH: Final = PROJECT_ROOT / "scripts" / "phase3d_cpython_supply_bootstrap.ps1"
SUPPLY_EXECUTOR_PATH: Final = (
    PROJECT_ROOT / "scripts" / "phase3d_cpython_supply_executor.ps1"
)
ACTIVATION_EXECUTOR_PATH: Final = (
    PROJECT_ROOT / "scripts" / "phase3d_cpython_activation_executor.ps1"
)
FIXTURE_PATH: Final = (
    PROJECT_ROOT / "tests" / "fixtures" / "phase3d_cpython_supply_bootstrap_fixture.b64"
)

PROJECT_ROOT_WINDOWS: Final = r"C:\Projects\Market Rotation Intelligence Engine"
HOST_PATH_WINDOWS: Final = (
    r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
)
HOST_PATH_JAVASCRIPT: Final = HOST_PATH_WINDOWS.replace("\\", "\\\\")
ENTRYPOINT_PATH_WINDOWS: Final = (
    PROJECT_ROOT_WINDOWS + r"\scripts\phase3d_cpython_supply_bootstrap.ps1"
)
SUPPLY_EXECUTOR_PATH_WINDOWS: Final = (
    PROJECT_ROOT_WINDOWS + r"\scripts\phase3d_cpython_supply_executor.ps1"
)
ACTIVATION_EXECUTOR_PATH_WINDOWS: Final = (
    PROJECT_ROOT_WINDOWS + r"\scripts\phase3d_cpython_activation_executor.ps1"
)
FIXTURE_PATH_WINDOWS: Final = (
    PROJECT_ROOT_WINDOWS
    + r"\tests\fixtures\phase3d_cpython_supply_bootstrap_fixture.b64"
)

PUBLIC_MODES: Final = (
    "SYNTHETIC_REHEARSAL",
    "PREACTIVATION_SUPPLY",
    "CANONICAL_ACTIVATION",
)
SUPPLY_MODES: Final = PUBLIC_MODES[:2]
EXPECTED_HOST_ARGUMENT_PREFIX: Final = (
    "-NoLogo",
    "-NoProfile",
    "-NonInteractive",
    "-ExecutionPolicy",
    "Bypass",
    "-File",
    ENTRYPOINT_PATH_WINDOWS,
)

SUPPLY_PLAN_SCHEMA: Final = "mrie.phase3d_cpython_supply_plan.v1"
SOURCE_ADAPTER_SCHEMA: Final = "mrie.phase3d_cpython_source_adapter.v1"
SUPPLY_TERMINAL_SCHEMA: Final = "mrie.phase3d_cpython_supply_terminal.v1"
ACTIVATION_PLAN_SCHEMA: Final = "mrie.phase3d_cpython_activation_plan.v1"
ACTIVATION_TERMINAL_SCHEMA: Final = "mrie.phase3d_cpython_activation_terminal.v1"

# Replaced from exact byte readback before Rule 97 freeze. A placeholder is deliberately
# non-hex so a forgotten update fails closed instead of silently accepting mutable bytes.
TRANSPORT_SHA256: Final = "B2BBE286A9620063AD902FF9B9E05F8B0C89C1A50EAE0F6EE8BA9B6B757D607B"
ENTRYPOINT_SHA256: Final = "BD82A67E5FE9EE264DB54C8974B9F064C340AC55A4213E89EC09EDE6184D568F"
SUPPLY_EXECUTOR_SHA256: Final = "301D29F7F41EB01299832C301F4FF3D6C9CCE968E48F98502D89135E654CFE47"
ACTIVATION_EXECUTOR_SHA256: Final = (
    "2BAA469FD9563B8730B951B0B020A3FDA31CC197C780321D0C47019529AAC999"
)
FIXTURE_FILE_SHA256: Final = (
    "8BC072DF8C009A6E7B69DB905887E374A82766EA31405515772F3318793983C3"
)
FIXTURE_ARCHIVE_SHA256: Final = (
    "BC94AA25B1FFAB0E8A38F9CF985CE709B9DDF23CC28F5073E176A2744C329BA1"
)

MAX_ARCHIVE_BYTES: Final = 268_435_456
MAX_REGULAR_FILES: Final = 8_400
MAX_DIRECTORIES: Final = 2_100
MAX_EXPANDED_BYTES: Final = 2_147_483_648

REDUCED_DISCLOSURES: Final = {
    "bootstrap_host_identity": "UNAUTHENTICATED_PRETRUST_BOOTSTRAP_ASSUMPTION",
    "bootstrap_host_startup_closure": "UNATTESTED_TRUSTED_HOST_ASSUMPTION",
    "bootstrap_launch_transport": "UNATTESTED",
    "execution_policy_scope": "PROCESS_ONLY",
    "persistent_execution_policy_mutation": False,
    "script_trust_basis": "EXACT_ACCEPTED_IN_ROOT_IDENTITY_NOT_EXECUTION_POLICY",
    "outer_bootstrap_process_containment": "NOT_PROVIDED",
    "child_process_creation": "PROHIBITED",
    "child_process_absence": "NOT_INDEPENDENTLY_PROVED",
    "process_tree_proof": "NOT_INDEPENDENTLY_PROVIDED",
    "os_loader_closure": "UNATTESTED_TRUSTED_HOST_ASSUMPTION",
    "outside_root_loader_contact_extent": "NOT_INDEPENDENTLY_PROVED",
    "identity_assurance": "NOT_SEALED__DRIFT_DETECTION_ONLY",
    "same_account_concurrent_mutation_assumption": "ABSENT_DURING_GOVERNED_RUN",
    "same_account_concurrent_mutation_protection": False,
    "filesystem_containment": "NOT_PROVIDED",
    "filesystem_access_evidence": "INCOMPLETE__APPLICATION_DECLARED_ONLY",
    "network_egress_protection": False,
    "clean_environment_proof": False,
    "synchronous_operation_preemption": False,
    "hermeticity": False,
}


def _read_text(path: Path) -> str:
    raw = path.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf"), f"UTF-8 BOM is forbidden: {path}"
    assert b"\r" not in raw, f"source must use LF only: {path}"
    assert raw.endswith(b"\n"), f"source must end with LF: {path}"
    return raw.decode("utf-8", errors="strict")


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest().upper()


def _assert_tokens(source: str, tokens: tuple[str, ...], *, label: str) -> None:
    missing = [token for token in tokens if token not in source]
    assert not missing, f"{label} is missing: {missing}"


def _assert_in_order(source: str, tokens: tuple[str, ...], *, label: str) -> None:
    cursor = -1
    for token in tokens:
        position = source.find(token, cursor + 1)
        assert position >= 0, f"{label} is missing ordered token: {token}"
        assert position > cursor
        cursor = position


def _powershell_function_body(source: str, function_name: str) -> str:
    starts = list(re.finditer(r"(?im)^function\s+([A-Za-z0-9_-]+)\s*\{", source))
    for index, match in enumerate(starts):
        if match.group(1) != function_name:
            continue
        end = starts[index + 1].start() if index + 1 < len(starts) else len(source)
        return source[match.start() : end]
    raise AssertionError(f"PowerShell function is missing: {function_name}")


def _powershell_function_names(source: str) -> tuple[str, ...]:
    return tuple(
        match.group(1)
        for match in re.finditer(r"(?im)^function\s+([A-Za-z0-9_-]+)\s*\{", source)
    )


def _decode_fixture() -> tuple[bytes, bytes]:
    encoded = FIXTURE_PATH.read_bytes()
    assert not encoded.startswith(b"\xef\xbb\xbf")
    assert encoded.endswith(b"\n")
    assert b"\r" not in encoded
    compact = b"".join(encoded.splitlines())
    try:
        archive = base64.b64decode(compact, validate=True)
    except (binascii.Error, ValueError) as error:
        raise AssertionError("fixture is not strict canonical base64") from error
    assert base64.b64encode(archive) == compact
    return encoded, archive


def _assert_exact_pin(path: Path, expected_sha256: str) -> None:
    assert re.fullmatch(r"[0-9A-F]{64}", expected_sha256), (
        f"unreplaced Rule 97 hash placeholder for {path}"
    )
    assert _sha256(path.read_bytes()) == expected_sha256


def _json_number_lexemes(payload: bytes) -> tuple[str, ...]:
    text = payload.decode("utf-8", errors="strict")
    in_string = False
    escaped = False
    numbers: list[str] = []
    index = 0
    while index < len(text):
        character = text[index]
        if in_string:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == '"':
                in_string = False
            index += 1
            continue
        if character == '"':
            in_string = True
            index += 1
            continue
        if character == "-" or character.isdigit():
            end = index + 1
            while end < len(text) and text[end] in "0123456789+-.eE":
                end += 1
            numbers.append(text[index:end])
            index = end
            continue
        index += 1
    return tuple(numbers)


def test_rule97_surface_is_exact_project_local_regular_files() -> None:
    expected = {
        TRANSPORT_PATH,
        ENTRYPOINT_PATH,
        SUPPLY_EXECUTOR_PATH,
        ACTIVATION_EXECUTOR_PATH,
        FIXTURE_PATH,
        TEST_PATH,
    }
    assert len(expected) == 6
    for path in expected:
        assert path.is_file()
        assert not path.is_symlink()
        path.relative_to(PROJECT_ROOT)


def test_rule97_exact_file_and_fixture_pins() -> None:
    for path, expected in (
        (TRANSPORT_PATH, TRANSPORT_SHA256),
        (ENTRYPOINT_PATH, ENTRYPOINT_SHA256),
        (SUPPLY_EXECUTOR_PATH, SUPPLY_EXECUTOR_SHA256),
        (ACTIVATION_EXECUTOR_PATH, ACTIVATION_EXECUTOR_SHA256),
        (FIXTURE_PATH, FIXTURE_FILE_SHA256),
    ):
        _assert_exact_pin(path, expected)
    _, archive = _decode_fixture()
    assert _sha256(archive) == FIXTURE_ARCHIVE_SHA256


def test_transport_binds_exact_absolute_host_and_separated_argv() -> None:
    source = _read_text(TRANSPORT_PATH)
    _assert_tokens(
        source,
        (
            HOST_PATH_JAVASCRIPT,
            'const ENTRYPOINT = path.win32.join(',
            '"phase3d_cpython_supply_bootstrap.ps1"',
            *EXPECTED_HOST_ARGUMENT_PREFIX[:-1],
            "spawn(POWERSHELL_HOST, argv, {",
            "shell: false",
            "windowsHide: true",
        ),
        label="bootstrap transport",
    )
    _assert_in_order(
        source,
        EXPECTED_HOST_ARGUMENT_PREFIX[0:6],
        label="PowerShell command prefix",
    )
    assert "process.env" not in source
    assert "...env" not in source
    assert "shell: true" not in source
    assert "exec(" not in source
    assert "execFile(" not in source
    assert source.count("spawn(") == 1
    assert source.casefold().count("powershell.exe") == 1


def test_transport_rebuilds_environment_and_binds_exact_working_paths() -> None:
    source = _read_text(TRANSPORT_PATH)
    _assert_tokens(
        source,
        (
            PROJECT_ROOT_WINDOWS.replace("\\", "\\\\"),
            "MRIE_BOOTSTRAP_ACTION_ID",
            "MRIE_BOOTSTRAP_ATTEMPT_COUNT",
            "MRIE_BOOTSTRAP_ENTRYPOINT_SHA256",
            "MRIE_BOOTSTRAP_MODE",
            "MRIE_BOOTSTRAP_PLAN_SHA256",
            "MRIE_BOOTSTRAP_TRANSPORT_SHA256",
            "PSModulePath",
            "PSExecutionPolicyPreference",
            "Path",
            "PATHEXT",
            "TEMP",
            "TMP",
            "SystemRoot",
            "WINDIR",
        ),
        label="rebuilt bootstrap environment",
    )
    environment = re.search(
        r"const environment = Object\.freeze\(\{(?P<body>.*?)\n\s*\}\);",
        source,
        flags=re.DOTALL,
    )
    assert environment is not None
    keys = set(
        re.findall(r"(?m)^\s{6}([A-Za-z0-9_]+):", environment.group("body"))
    )
    assert keys == {
        "MRIE_BOOTSTRAP_ACTION_ID",
        "MRIE_BOOTSTRAP_ATTEMPT_COUNT",
        "MRIE_BOOTSTRAP_ENTRYPOINT_SHA256",
        "MRIE_BOOTSTRAP_MODE",
        "MRIE_BOOTSTRAP_PLAN_SHA256",
        "MRIE_BOOTSTRAP_TRANSPORT_SHA256",
        "PATHEXT",
        "Path",
        "PSExecutionPolicyPreference",
        "PSModulePath",
        "SystemRoot",
        "TEMP",
        "TMP",
        "WINDIR",
    }
    assert "process.env" not in source
    assert "cwd: PROJECT_ROOT" in source
    assert "TEMP: paths.tempRoot" in source
    assert "TMP: paths.tempRoot" in source
    assert 'PSExecutionPolicyPreference: "Bypass"' in source
    entrypoint = _read_text(ENTRYPOINT_PATH)
    assert "'PSExecutionPolicyPreference' = 'Bypass'" in entrypoint
    assert "Set-ExecutionPolicy" not in entrypoint


def test_transport_has_one_attempt_bounded_capture_and_observed_termination() -> None:
    source = _read_text(TRANSPORT_PATH)
    _assert_tokens(
        source,
        (
            "WORK_DEADLINE_SECONDS = 3_300",
            "RECOVERY_FINALIZATION_DEADLINE_SECONDS = 3_600",
            "MUTATION_ADMISSION_FLOOR_SECONDS = 300",
            "HOST_HARD_TERMINATION_SECONDS = 3_900",
            "PRESPAWN_DEADLINE_SECONDS = 300",
            "ENTRY_CLOCK_MARKER_DEADLINE_SECONDS = 30",
            "ENTRY_CLOCK_ACCEPTANCE_DEADLINE_SECONDS = 30",
            "TRANSPORT_ACTION_DEADLINE_SECONDS = 4_500",
            "TRANSPORT_FINALIZATION_RESERVE_SECONDS",
            "TERMINATION_OBSERVATION_SECONDS = 30",
            "setTimeout",
            "stdout",
            "stderr",
            "MAX_STDOUT_BYTES = 1_048_576",
            "MAX_STDERR_BYTES = 1_048_576",
            "close",
            "exit_code",
            "signal",
            "UNAUTHENTICATED_BOOTSTRAP_ORCHESTRATION_ASSUMPTION",
            "NOT_ACCEPTED_SUPERVISOR",
            "NOT_INDEPENDENT_EVIDENCE_SOURCE",
        ),
        label="bounded transport",
    )
    assert source.count("spawn(") == 1
    assert "detached: true" not in source
    assert "child.unref" not in source
    assert "stdio: \"inherit\"" not in source
    assert re.search(r"(?i)(capture|stdout|stderr).{0,80}(limit|maximum|bytes)", source)
    capture = source[
        source.index("function bindBoundedCapture") : source.index(
            "function validateScriptTerminal"
        )
    ]
    _assert_tokens(
        capture,
        (
            "while (acceptedOffset < accepted.length)",
            "write.bytesWritten <= 0",
            "CAPTURE_SHORT_WRITE",
            "acceptedOffset += write.bytesWritten",
            "totalBytes += write.bytesWritten",
            "await fileHandle.sync()",
            "await fileHandle.close()",
        ),
        label="bounded capture complete-write loop",
    )
    assert capture.find("write.bytesWritten <= 0") < capture.find(
        "acceptedOffset += write.bytesWritten"
    )
    _assert_tokens(
        source,
        (
            "const capturePersistedExact =",
            "stdout.size === stdoutResult.bytes",
            "stderr.size === stderrResult.bytes",
            "capturePersistedExact &&",
            "stdout_persisted_byte_count_exact:",
            "stderr_persisted_byte_count_exact:",
        ),
        label="bounded capture persisted-byte completion gate",
    )
    assert "const requestKill = () =>" in source
    assert "child.kill()" in source


def test_capture_faults_are_immediately_owned_and_kill_observed() -> None:
    source = _read_text(TRANSPORT_PATH)
    capture = source[
        source.index("function bindBoundedCapture") : source.index(
            "function validateScriptTerminal"
        )
    ]
    _assert_tokens(
        capture,
        (
            "let captureFault = null",
            "const failure = new Promise",
            "const signalCaptureFault = (error) =>",
            "const onStreamError = (error) =>",
            '"CAPTURE_STREAM_ERROR"',
            'stream.on("error", onStreamError)',
            ".catch((error) =>",
            "signalCaptureFault(error)",
            "if (captureFault !== null)",
            "throw captureFault",
            "let finishPromise = null",
        ),
        label="capture asynchronous-fault ownership",
    )
    assert capture.find(".catch((error) =>") < capture.find(".finally(() =>")
    lifecycle = source[
        source.index("const captureFailure = Promise.race") : source.index(
            "const stdoutResult = await stdoutSink.finish()"
        )
    ]
    _assert_tokens(
        lifecycle,
        (
            "stdoutSink.failure",
            "stderrSink.failure",
            'kind: "CAPTURE_ERROR"',
            "captureFailure,",
            "captureError = markerOutcome.error",
            "captureError = lifecycleOutcome.error",
            '"CAPTURE_FAILURE_HOST_TERMINATION_UNOBSERVED"',
            "requestKill();",
        ),
        label="capture-fault kill and observation lifecycle",
    )
    assert lifecycle.count("captureFailure,") == 2


def test_capture_overflow_preserves_the_inner_recovery_window() -> None:
    source = _read_text(TRANSPORT_PATH)
    capture_start = source.index("stdoutSink = bindBoundedCapture")
    hard_timer = source.index("const hardTerminationTimer = setTimeout")
    capture_callbacks = source[capture_start:hard_timer]
    assert capture_callbacks.count("captureOverflow = true") == 2
    assert "requestKill();" not in capture_callbacks
    hard_timer_body = source[hard_timer : source.index("const outerTimeout", hard_timer)]
    assert "requestKill();" in hard_timer_body


def test_transport_is_one_shot_and_durably_interlocks_host_lifetime() -> None:
    source = _read_text(TRANSPORT_PATH)
    _assert_tokens(
        source,
        (
            "AMBIGUOUS_HOST_TERMINATION_LATCH",
            '"ambiguous-host-termination-latch.json"',
            "HOST_IN_FLIGHT_MARKER",
            '"host-in-flight.json"',
            '"host-in-flight-retired.json"',
            "bootstrapTransportInvocationConsumed",
            "TRANSPORT_INVOCATION_ALREADY_CONSUMED",
            "assertNoHostInFlightMarker",
            "HOST_IN_FLIGHT_MARKER_PRESENT",
            "publishHostInFlightMarker",
            "HOST_LAUNCH_IMMINENT_OR_IN_FLIGHT",
            "retireHostInFlightMarker",
            "HOST_TERMINATION_OBSERVED_AND_MARKER_RETIRED",
            "assertNoAmbiguousHostTerminationLatch",
            "AMBIGUOUS_HOST_TERMINATION_LATCH_PRESENT",
            "publishAmbiguousHostTerminationLatch",
            "AMBIGUOUS_HOST_TERMINATION_LATCHED",
            "RETAINED__HOST_TERMINATION_UNOBSERVED",
            "RETAINED__FINALIZATION_INCOMPLETE",
            "writeCreateOnceAndReadBack",
        ),
        label="one-shot transport and durable host-lifetime interlocks",
    )
    body = source[source.index("export async function runBootstrapTransport") :]
    one_shot = body.find("bootstrapTransportInvocationConsumed = true")
    marker_preflight = body.find("await assertNoHostInFlightMarker()")
    latch_preflight = body.find("await assertNoAmbiguousHostTerminationLatch()")
    namespace = body.find("createActionDirectories(")
    marker_publish = body.find("hostInFlightMarker = await publishHostInFlightMarker")
    spawn = body.find("spawn(POWERSHELL_HOST, argv")
    close = body.find("closeOutcome = await Promise.race")
    capture_finish = body.find("const stdoutResult = await stdoutSink.finish()")
    marker_retire = body.find(
        "retiredHostInFlightMarker = await retireHostInFlightMarker"
    )
    terminal = body.find("const terminalRecord =", marker_retire)
    assert (
        0
        <= one_shot
        < marker_preflight
        < latch_preflight
        < namespace
        < marker_publish
        < spawn
        < close
        < capture_finish
        < marker_retire
        < terminal
    )

    latch_writer = source[
        source.index("async function publishAmbiguousHostTerminationLatch") :
        source.index("async function writeCreateOnceAndReadBack")
    ]
    assert "writeCreateOnceAndReadBack" in latch_writer
    assert 'status: "AMBIGUOUS_HOST_TERMINATION_LATCHED"' in latch_writer
    complete = source[source.index("const complete =") : source.index("const postCommitFault")]
    assert "closeOutcome !== null" in complete
    marker_retirement = source[
        source.index("async function retireHostInFlightMarker") :
        source.index("async function publishAmbiguousHostTerminationLatch")
    ]
    _assert_tokens(
        marker_retirement,
        (
            "rename(HOST_IN_FLIGHT_MARKER, retiredPath)",
            "HOST_MARKER_RETIREMENT_IDENTITY_MISMATCH",
            "HOST_MARKER_RETIREMENT_SOURCE_REMAINS",
        ),
        label="atomic host marker retirement",
    )


def test_transport_refuses_every_noncanonical_or_reused_module_route() -> None:
    source = _read_text(TRANSPORT_PATH)
    _assert_tokens(
        source,
        (
            "EXPECTED_TRANSPORT_SOURCE",
            "TRANSPORT_SOURCE_URL_DECORATED",
            'Symbol.for(\n  "mrie.phase3d.cpython-supply-bootstrap.transport-invocation.v1"',
            "mrie.phase3d_cpython_supply_bootstrap_transport_invocation.v1",
            "Object.freeze",
            "Object.defineProperty(globalThis, TRANSPORT_GLOBAL_INVOCATION_KEY",
            "configurable: false",
            "writable: false",
            "existingTransportGlobalInvocationState === undefined",
            "transportGlobalInvocationState = null",
            "ambient pre-population are indistinguishable and both refuse closed",
            "TRANSPORT_PROCESS_LATCH_INVALID",
            "TRANSPORT_INVOCATION_ALREADY_CONSUMED",
            "TRANSPORT_CANONICAL_SOURCE_PATH_REQUIRED",
            "TRANSPORT_SOURCE !== EXPECTED_TRANSPORT_SOURCE",
            "transport_source_path: TRANSPORT_SOURCE",
        ),
        label="exact transport module route and process latch",
    )
    body = source[source.index("export async function runBootstrapTransport") :]
    malformed = body.find("TRANSPORT_PROCESS_LATCH_INVALID")
    consume = body.find("!transportGlobalInvocationState.consume()")
    consumed = body.find("bootstrapTransportInvocationConsumed = true", consume)
    decorated = body.find("TRANSPORT_SOURCE_URL_DECORATED", consumed)
    copied = body.find("TRANSPORT_SOURCE !== EXPECTED_TRANSPORT_SOURCE", decorated)
    route_refusal = body.find("TRANSPORT_CANONICAL_SOURCE_PATH_REQUIRED", copied)
    option_validation = body.find("requireExactKeys(", route_refusal)
    assert 0 <= malformed < consume < consumed < decorated < copied
    assert copied < route_refusal < option_validation
    assert "TRANSPORT_SOURCE_URL.search !== \"\"" in source
    assert "TRANSPORT_SOURCE_URL.hash !== \"\"" in source
    assert "existingTransportGlobalInvocationState?.schema" not in source
    assert "Object.isFrozen(existingTransportGlobalInvocationState)" not in source
    prepopulated_branch = source[
        source.index("} else {", source.index("existingTransportGlobalInvocationState")) :
        source.index("// The module-local latch")
    ]
    assert "transportGlobalInvocationState = null" in prepopulated_branch
    assert "TRANSPORT_GLOBAL_INVOCATION_SCHEMA" not in prepopulated_branch
    assert ".consume()" not in prepopulated_branch


def test_deadline_layers_are_exact_cooperative_and_fail_closed() -> None:
    transport = _read_text(TRANSPORT_PATH)
    entrypoint = _read_text(ENTRYPOINT_PATH)
    activation = _read_text(ACTIVATION_EXECUTOR_PATH)

    _assert_tokens(
        transport,
        (
            "const WORK_DEADLINE_SECONDS = 3_300;",
            "const RECOVERY_FINALIZATION_DEADLINE_SECONDS = 3_600;",
            "const MUTATION_ADMISSION_FLOOR_SECONDS = 300;",
            "const HOST_HARD_TERMINATION_SECONDS = 3_900;",
            "const PRESPAWN_DEADLINE_SECONDS = 300;",
            "const ENTRY_CLOCK_MARKER_DEADLINE_SECONDS = 30;",
            "const ENTRY_CLOCK_ACCEPTANCE_DEADLINE_SECONDS = 30;",
            "const TRANSPORT_ACTION_DEADLINE_SECONDS = 4_500;",
            "const TRANSPORT_FINALIZATION_RESERVE_SECONDS =",
            "const TERMINATION_OBSERVATION_SECONDS = 30;",
            "hostHardTerminationDeadlineMilliseconds +",
            "TERMINATION_OBSERVATION_SECONDS * 1_000",
            "assertTransportActionDeadline",
            "hardTerminationExpired = true",
            "!hardTerminationExpired",
            "!captureOverflow",
            "action_deadline_expired:",
            "action_deadline_seconds: TRANSPORT_ACTION_DEADLINE_SECONDS",
            "host_hard_termination_seconds: HOST_HARD_TERMINATION_SECONDS",
            "termination_observation_seconds: TERMINATION_OBSERVATION_SECONDS",
            "transport_finalization_reserve_seconds:",
            "TRANSPORT_FINALIZATION_RESERVE_SECONDS",
        ),
        label="transport hard deadline",
    )
    assert "hard_termination_seconds: HARD_TERMINATION_SECONDS" not in transport
    assert 4_500 - 300 - 3_900 - 30 == 270
    hard_timer = transport.find("const hardTerminationTimer = setTimeout")
    kill = transport.find("requestKill();", hard_timer)
    observation_deadline = transport.find(
        "const hostObservationDeadlineMilliseconds", hard_timer
    )
    outer_bound = transport.find("const outerTimeout", observation_deadline)
    close_race = transport.find("closeOutcome = await Promise.race")
    complete = transport.find("const complete =")
    assert 0 <= hard_timer < kill < observation_deadline < outer_bound
    assert outer_bound < close_race < complete

    _assert_tokens(
        entrypoint,
        (
            "$WorkDeadlineSeconds = 3300",
            "$RecoveryFinalizationDeadlineSeconds = 3600",
            "$MutationAdmissionFloorSeconds = 300",
            "[System.Diagnostics.Stopwatch]::StartNew()",
            "COOPERATIVE_DEADLINE_EXPIRED",
            "RECOVERY_FINALIZATION_DEADLINE_EXPIRED",
            "work_deadline_seconds = $WorkDeadlineSeconds",
            "recovery_finalization_deadline_seconds = "
            "$RecoveryFinalizationDeadlineSeconds",
            "mutation_admission_floor_seconds = $MutationAdmissionFloorSeconds",
        ),
        label="shared monotonic cooperative deadline",
    )
    assert "synchronous_operation_preemption = $false" in entrypoint
    assert "guaranteed_300" not in entrypoint.casefold()

    verification_cutoff = _powershell_function_body(
        activation,
        "Get-MrieActivationPostMutationVerificationDeadlineElapsedMilliseconds",
    )
    _assert_tokens(
        activation,
        (
            "$script:MrieActivationRollbackReserveMilliseconds = 180000",
            "$script:MrieSupplyRecoveryDeadlineElapsedMilliseconds - [int64]"
            "$script:MrieActivationRollbackReserveMilliseconds",
            "POST_MUTATION_VERIFICATION_DEADLINE_INVALID",
        ),
        label="post-mutation verification cutoff",
    )
    assert "MrieActivationRollbackReserveMilliseconds" in verification_cutoff

    canonical = _powershell_function_body(
        activation, "Invoke-MriePhase3dCpythonCanonicalActivation"
    )
    cutoff = canonical.find(
        "Get-MrieActivationPostMutationVerificationDeadlineElapsedMilliseconds"
    )
    first_delta = canonical.find("Publish-MrieCpythonBaseCreateOnce")
    terminal_admission = canonical.find("ACTIVATION_SUCCESS_TERMINAL_ADMISSION")
    terminal_write = canonical.find("Write-MrieActivationTerminal")
    catch_start = canonical.find("catch {", terminal_write)
    recovery_deadline = canonical.find(
        "Get-MrieSupplyRecoveryDeadlineElapsedMilliseconds", catch_start
    )
    rollback = canonical.find("Invoke-MrieActivationRollbackToOriginal", catch_start)
    assert 0 <= cutoff < first_delta < terminal_admission < terminal_write < catch_start
    assert catch_start < recovery_deadline < rollback
    assert "-DeadlineUtcTicks $finalizationDeadline" in canonical[
        first_delta:terminal_write + len("Write-MrieActivationTerminal") + 500
    ]

    terminal = _powershell_function_body(activation, "Write-MrieActivationTerminal")
    _assert_in_order(
        terminal,
        (
            "ACTIVATION_TERMINAL_BEFORE_CONSTRUCTION",
            "ConvertTo-MrieCanonicalJsonBytes",
            "ACTIVATION_TERMINAL_BEFORE_PUBLICATION",
            "Write-MrieActivationCreateOnceFile",
            "ACTIVATION_TERMINAL_AFTER_PUBLICATION",
            "ACTIVATION_TERMINAL_FINAL_READBACK",
            "ACTIVATION_TERMINAL_AFTER_FINAL_READBACK",
        ),
        label="success-terminal verification cutoff coverage",
    )


def test_entry_clock_handshake_is_exact_two_way_and_precedes_governed_work() -> None:
    transport = _read_text(TRANSPORT_PATH)
    entrypoint = _read_text(ENTRYPOINT_PATH)

    marker_start = transport.index("async function waitForEntryClockMarker")
    marker_end = transport.index("\nasync function ", marker_start + 20)
    marker = transport[marker_start:marker_end]
    _assert_tokens(
        marker,
        (
            "requireExactKeys(",
            '"mrie.phase3d.cpython-supply-bootstrap-clock-start.v1"',
            'parsed.status !== "ENTRY_CLOCK_STARTED"',
            '"STOPWATCH_STARTED_BEFORE_MARKER_PUBLICATION"',
            "parsed.action_id !== binding.actionId",
            "parsed.attempt_count !== binding.attemptCount",
            "parsed.plan_sha256 !== binding.planSha256",
            "parsed.entrypoint_sha256 !== binding.entrypointSha256",
            "Number.isSafeInteger(parsed.stopwatch_elapsed_milliseconds)",
            "ENTRY_CLOCK_MARKER_DEADLINE_SECONDS * 1_000",
            "ENTRY_CLOCK_MARKER_NOT_CANONICAL",
            "ENTRY_CLOCK_MARKER_BINDING_MISMATCH",
            "ENTRY_CLOCK_MARKER_DEADLINE_EXPIRED",
        ),
        label="transport exact entry clock-start marker",
    )

    run = transport[transport.index("export async function runBootstrapTransport") :]
    _assert_tokens(
        run,
        (
            '"entry-clock-started.json"',
            '"entry-clock-accepted.json"',
            '"mrie.phase3d.cpython-supply-bootstrap-clock-accepted.v1"',
            "ack_commit_is_final_linearization: true",
            "ack_deadline_seconds: ENTRY_CLOCK_ACCEPTANCE_DEADLINE_SECONDS",
            "entry_clock_marker_byte_count: entryClockMarker.bytes",
            "entry_clock_marker_path: entryClockMarker.path",
            "entry_clock_marker_sha256: entryClockMarker.sha256",
            "staging_admission_elapsed_milliseconds:",
            'status: "ENTRY_CLOCK_ACCEPTED"',
            '"TRANSPORT_MONOTONIC_FROM_IMMEDIATELY_BEFORE_SPAWN"',
            "stageAndAtomicallyPublishCreateOnce(",
            'status: "ENTRY_CLOCK_ACCEPTED_AND_ATOMICALLY_PUBLISHED"',
            "ENTRY_CLOCK_ACCEPTANCE_DEADLINE_EXPIRED",
            "ENTRY_CLOCK_MARKER_MISSING_BEFORE_HOST_CLOSE",
        ),
        label="transport exact clock acceptance",
    )
    spawn = run.find("child = spawn(POWERSHELL_HOST, argv")
    marker_race = run.find("const markerOutcome = await Promise.race", spawn)
    marker_wait = run.find("waitForEntryClockMarker(", marker_race)
    acceptance_record = run.find("const acceptanceRecord =", marker_wait)
    acceptance_publish = run.find(
        "const accepted = await stageAndAtomicallyPublishCreateOnce",
        acceptance_record,
    )
    host_close = run.find("closeOutcome = await Promise.race", acceptance_publish)
    assert 0 <= spawn < marker_race < marker_wait < acceptance_record
    assert acceptance_record < acceptance_publish < host_close
    acceptance_failure = run.find("entryClockMarkerError = error", acceptance_publish)
    kill_after_failure = run.find("requestKill();", acceptance_failure)
    assert acceptance_publish < acceptance_failure < kill_after_failure < host_close

    complete = run[run.index("const scriptClockEvidenceExact =") : run.index(
        "const postCommitFault ="
    )]
    _assert_tokens(
        complete,
        (
            "scriptTerminal.entry_clock_marker.bytes === entryClockMarker.bytes",
            "scriptTerminal.entry_clock_marker.path === entryClockMarker.path",
            "scriptTerminal.entry_clock_marker.sha256 === entryClockMarker.sha256",
            '"STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMICALLY_PUBLISHED"',
            "scriptTerminal.entry_clock_acceptance.bytes ===",
            "entryClockAcceptance.bytes",
            "scriptTerminal.entry_clock_acceptance.pending_path ===",
            "entryClockAcceptancePendingPath",
            "scriptTerminal.entry_clock_acceptance.sha256 ===",
            "entryClockAcceptance.sha256",
            ".staging_admission_elapsed_milliseconds ===",
            "entryClockAcceptance.stagingAdmissionElapsedMilliseconds",
            '"ENTRY_CLOCK_ACCEPTANCE_EXACTLY_VALIDATED"',
            "entryClockMarker !== null",
            "entryClockAcceptance !== null",
            "entryClockMarkerError === null",
            "clockHandshakeExact &&",
            "scriptClockEvidenceExact &&",
        ),
        label="transport child-consumed clock-handshake completion gate",
    )
    _assert_tokens(
        run,
        (
            "entry_clock_handshake: {",
            "acceptance: entryClockAcceptance",
            "entry_consumption_exact: scriptClockEvidenceExact",
            "marker: entryClockMarker",
            "status: clockHandshakeExact && scriptClockEvidenceExact",
            '"EXACT_TWO_WAY_CLOCK_HANDSHAKE_COMMITTED"',
            '"CLOCK_HANDSHAKE_NOT_PROVED"',
        ),
        label="transport nested clock-handshake evidence",
    )

    acceptance = _powershell_function_body(
        entrypoint, "Wait-ExactEntryClockAcceptance"
    )
    _assert_tokens(
        acceptance,
        (
            "$AcceptanceDeadlineMilliseconds = 30000L",
            "ack_commit_is_final_linearization",
            "ack_deadline_seconds",
            "entry_clock_marker_byte_count",
            "entry_clock_marker_path",
            "entry_clock_marker_sha256",
            "staging_admission_elapsed_milliseconds",
            "[System.Text.RegularExpressions.Regex]::Matches",
            "'\"staging_admission_elapsed_milliseconds\":(0|[1-9][0-9]*)'",
            "$ElapsedMatches.Count -ne 1",
            "[int64]::TryParse",
            "[System.Globalization.NumberStyles]::None",
            "[System.Globalization.CultureInfo]::InvariantCulture",
            "ack_commit_is_final_linearization = $true",
            "ack_deadline_seconds = 30L",
            "entry_clock_marker_sha256 = [string] $MarkerIdentity.sha256",
            "mrie.phase3d.cpython-supply-bootstrap-clock-accepted.v1",
            "ENTRY_CLOCK_ACCEPTANCE_INTEGER_INVALID",
            "ENTRY_CLOCK_ACCEPTANCE_NOT_CANONICAL",
            "ENTRY_CLOCK_ACCEPTANCE_OBSERVATION_DEADLINE_EXPIRED",
            "ENTRY_CLOCK_ACCEPTANCE_PENDING_REMAINS",
            "ENTRY_CLOCK_ACCEPTANCE_DEADLINE_EXPIRED",
            "ENTRY_CLOCK_ACCEPTANCE_EXACTLY_VALIDATED",
        ),
        label="entry exact transport clock acceptance",
    )
    canonical = acceptance.find("$CanonicalBytes =")
    observation_deadline = acceptance.find(
        "ENTRY_CLOCK_ACCEPTANCE_OBSERVATION_DEADLINE_EXPIRED", canonical
    )
    pending_absence = acceptance.find(
        "ENTRY_CLOCK_ACCEPTANCE_PENDING_REMAINS", observation_deadline
    )
    success = acceptance.find(
        "ENTRY_CLOCK_ACCEPTANCE_EXACTLY_VALIDATED", pending_absence
    )
    assert 0 <= canonical < observation_deadline < pending_absence < success

    marker_path = entrypoint.find("$EntryClockMarkerPath =")
    collision_gate = entrypoint.find("ENTRY_CLOCK_HANDSHAKE_COLLISION", marker_path)
    marker_publish = entrypoint.find(
        "$EntryClockMarkerIdentity = Write-StagedAtomicCreateOnceRecord",
        collision_gate,
    )
    acceptance_wait = entrypoint.find(
        "$EntryClockAcceptanceIdentity = Wait-ExactEntryClockAcceptance",
        marker_publish,
    )
    plan_read = entrypoint.find("$PlanBytes = Read-BoundedDirectFile", acceptance_wait)
    helper_load = entrypoint.find(". $SupplyExecutorPath", plan_read)
    dispatch = entrypoint.find("Invoke-MrieCpythonTrustAnchor", helper_load)
    assert 0 <= marker_path < collision_gate < marker_publish < acceptance_wait
    assert acceptance_wait < plan_read < helper_load < dispatch
    context = entrypoint[entrypoint.index("$Context = [ordered] @{") :]
    assert "entry_clock_marker = $EntryClockMarkerIdentity" in context
    assert "entry_clock_acceptance = $EntryClockAcceptanceIdentity" in context

    supply = _read_text(SUPPLY_EXECUTOR_PATH)
    supply_dispatch = _powershell_function_body(
        supply, "Invoke-MriePhase3dCpythonSupply"
    )
    supply_clock = supply_dispatch.find(
        "Assert-MrieSupplyEntryClockEvidenceBinding"
    )
    accepted_rehearsal = supply_dispatch.find(
        "Assert-MrieSupplyAcceptedRehearsalBinding", supply_clock
    )
    source_open = supply_dispatch.find(
        "Open-MrieCpythonSourceAdapter", accepted_rehearsal
    )
    assert 0 <= supply_clock < accepted_rehearsal < source_open
    shared = _powershell_function_body(
        supply, "Invoke-MrieCpythonSharedSupplyPipeline"
    )
    assert "entry_clock_acceptance = $EntryClockEvidence.acceptance_identity" in shared
    assert "entry_clock_marker = $EntryClockEvidence.marker_identity" in shared


def test_executors_consume_one_shared_monotonic_stopwatch() -> None:
    supply = _read_text(SUPPLY_EXECUTOR_PATH)
    activation = _read_text(ACTIVATION_EXECUTOR_PATH)
    initializer = _powershell_function_body(
        supply, "Initialize-MrieSupplyMonotonicDeadlineContext"
    )
    _assert_tokens(
        initializer,
        (
            "work_deadline_seconds -ne 3300",
            "recovery_finalization_deadline_seconds -ne 3600",
            "mutation_admission_floor_seconds -ne 300",
            "$Context.stopwatch -isnot [Diagnostics.Stopwatch]",
            "$script:MrieSupplyActiveStopwatch = $Context.stopwatch",
            "$script:MrieSupplyWorkDeadlineElapsedMilliseconds",
            "$script:MrieSupplyRecoveryDeadlineElapsedMilliseconds",
        ),
        label="executor monotonic deadline initialization",
    )
    deadline = _powershell_function_body(supply, "Assert-MrieSupplyDeadline")
    assert "$script:MrieSupplyActiveStopwatch.ElapsedMilliseconds" in deadline
    deadline_from_context = _powershell_function_body(
        supply, "Get-MrieSupplyDeadlineFromContext"
    )
    _assert_tokens(
        deadline_from_context,
        (
            "MONOTONIC_STOPWATCH_BINDING_MISMATCH",
            "$script:MrieSupplyWorkDeadlineElapsedMilliseconds",
        ),
        label="work cutoff binding",
    )
    assert "UtcNow.AddMilliseconds" not in supply
    for source, public_function in (
        (supply, "Invoke-MrieCpythonTrustAnchorSupply"),
        (activation, "Invoke-MrieCpythonTrustAnchorActivation"),
    ):
        public = _powershell_function_body(source, public_function)
        assert "Initialize-MrieSupplyMonotonicDeadlineContext -Context $Context" in public


def test_transport_can_terminalize_identity_and_plan_refusals() -> None:
    source = _read_text(TRANSPORT_PATH)
    body = source[source.index("export async function runBootstrapTransport") :]
    namespace = body.find("createActionDirectories(")
    transport_read = body.find("readBoundedFile(\n      TRANSPORT_SOURCE")
    entrypoint_read = body.find("readBoundedFile(\n      ENTRYPOINT")
    plan_read = body.find("readBoundedFile(planPath")
    assert 0 <= namespace < transport_read < entrypoint_read < plan_read
    _assert_tokens(
        body,
        (
            "const publishFailure = async",
            "TRANSPORT_IDENTITY_DRIFT",
            "ENTRYPOINT_IDENTITY_DRIFT",
            "PLAN_IDENTITY_DRIFT",
            "PLAN_NOT_CANONICAL",
            "await publishFailure(",
            'status: "FAIL_CLOSED"',
            "writeCreateOnceAndReadBack",
        ),
        label="early transport refusal evidence",
    )


def test_transport_candidate_terminal_uses_final_atomic_linearization() -> None:
    source = _read_text(TRANSPORT_PATH)
    helper_start = source.index("async function stageAndAtomicallyPublishCreateOnce")
    helper_end = source.index("\nfunction validateScriptTerminal", helper_start)
    helper = source[helper_start:helper_end]
    _assert_tokens(
        helper,
        (
            'open(pendingPath, "wx+")',
            "while (offset < bytes.length)",
            "await handle.sync()",
            "const before = await handle.stat()",
            "while (readOffset < readback.length)",
            "const beyond = await handle.read",
            "await handle.close()",
            "await lstat(finalPath)",
            "assertTransportActionDeadline(`${label}:before-final-linearization`)",
            "performance.now() >= publicationDeadlineMilliseconds",
            "await rename(pendingPath, finalPath)",
            "return committedIdentity",
        ),
        label="staged transport terminal atomic final linearization",
    )
    final_admission = helper.find("before-final-linearization")
    rename = helper.find("await rename(pendingPath, finalPath)")
    returned = helper.find("return committedIdentity", rename)
    assert 0 <= final_admission < rename < returned
    assert "throw " not in helper[rename:]

    body = source[source.index("export async function runBootstrapTransport") :]
    completion_gate = body.find("const actionDeadlineExpiredAtTerminalConstruction")
    complete = body.find("const complete =", completion_gate)
    terminal_record = body.find("const terminalRecord =", complete)
    staged_commit = body.find(
        "const published = await stageAndAtomicallyPublishCreateOnce", terminal_record
    )
    candidate_return = body.find("return candidate", staged_commit)
    assert 0 <= completion_gate < complete < terminal_record < staged_commit
    assert staged_commit < candidate_return
    assert "assertTransportActionDeadline" not in body[staged_commit:candidate_return]
    assert "writeCreateOnceAndReadBack" not in body[terminal_record:candidate_return]


def test_transport_rechecks_its_own_identity_after_observed_termination() -> None:
    source = _read_text(TRANSPORT_PATH)
    body = source[source.index("export async function runBootstrapTransport") :]
    initial_read = body.find('"transport source",')
    spawn = body.find("spawn(POWERSHELL_HOST, argv")
    final_read = body.find('"transport source final identity",')
    complete_gate = body.find(
        "transportSourceAfter.sha256 === transportSource.sha256"
    )
    terminal_before = body.find("transport_source_sha256_before")
    terminal_after = body.find("transport_source_sha256_after")
    assert 0 <= initial_read < spawn < final_read < complete_gate
    assert complete_gate < terminal_after
    assert complete_gate < terminal_before


def test_transport_preserves_durable_activation_outcomes_across_outer_faults() -> None:
    transport = _read_text(TRANSPORT_PATH)
    activation = _read_text(ACTIVATION_EXECUTOR_PATH)
    _assert_tokens(
        transport,
        (
            "function validateDurableActivationTerminal",
            "$script:MrieActivationTerminalSchema",
            "value.action_id !== binding.actionId",
            "value.attempt_count !== binding.attemptCount",
            "value.mode !== binding.mode",
            "ACTIVATION_TERMINAL_BINDING_MISMATCH",
            'value.activation_operation === "NORMAL_ACTIVATION"',
            'value.status === "CANONICAL_ACTIVATION_CANDIDATE"',
            "value.durable_activation_commit === true",
            "value.durable_recovery_rollback === false",
            "value.canonical_delta_count === 2",
            "value.candidate_runtime_execution ===",
            '"CANDIDATE_RUNTIME_EXECUTION_PROHIBITED"',
            'value.activation_operation === "RECOVERY_ONLY_RECONCILIATION"',
            'value.status === "CANONICAL_ACTIVATION_RECOVERY_ROLLBACK_CANDIDATE"',
            "value.durable_activation_commit === false",
            "value.durable_recovery_rollback === true",
            "value.canonical_delta_count === 0",
            "value.recovery_only_no_normal_delta === true",
            "ACTIVATION_TERMINAL_OUTCOME_MISMATCH",
            "value.candidate_disposition !==",
            "ACTIVATION_TERMINAL_ASSURANCE_MISMATCH",
            "ACTIVATION_TERMINAL_DISCLOSURE_MISMATCH",
            "Object.entries(RESULT_DISCLOSURES)",
            '"activation-terminal.json"',
            "readDurableActivationOutcome",
            'mode !== "CANONICAL_ACTIVATION" ||',
            "durableActivationOutcome !== null",
            "const activationChainExact =",
            "scriptTerminal.executor_result.status === durableActivationOutcome.status",
            "const postCommitFault = !complete && durableActivationOutcome !== null",
            "CANONICAL_ACTIVATION_COMMITTED_POST_COMMIT_TRANSPORT_FAULT",
            "CANONICAL_ACTIVATION_RECOVERY_COMMITTED_POST_COMMIT_TRANSPORT_FAULT",
            "FAULT_OR_UNCERTAIN__COMMIT_NOT_RELABELED",
            "FAULT_OR_UNCERTAIN__RECOVERY_ROLLBACK_NOT_RELABELED",
            "BOOTSTRAP_TRANSPORT_POST_COMMIT_FAULT",
            "durable_activation_outcome",
            "durable_activation_outcome_error",
        ),
        label="transport durable activation outcomes",
    )
    validation = transport.find("function validateDurableActivationTerminal")
    durable_read = transport.find("durableActivationOutcome = await")
    complete = transport.find("const complete =")
    post_commit = transport.find("const postCommitFault =")
    publication = transport.find("const terminalRecord =", post_commit)
    assert 0 <= validation < durable_read < complete < post_commit < publication

    canonical = _powershell_function_body(
        activation, "Invoke-MriePhase3dCpythonCanonicalActivation"
    )
    _assert_tokens(
        canonical,
        (
            "action_id = [string]$Context.action_id",
            "attempt_count = [int64]$Context.attempt_count",
            "mode = 'CANONICAL_ACTIVATION'",
            "activation_operation = 'NORMAL_ACTIVATION'",
            "schema_version = $script:MrieActivationTerminalSchema",
            "status = 'CANONICAL_ACTIVATION_CANDIDATE'",
            "durable_activation_commit = $true",
            "durable_recovery_rollback = $false",
            "canonical_delta_count = [int64]2",
            "candidate_runtime_execution = 'CANDIDATE_RUNTIME_EXECUTION_PROHIBITED'",
            "candidate_disposition = "
            "'CPYTHON_TRUST_ANCHOR_SUPPLY_BOOTSTRAP_CANDIDATE / "
            "REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / "
            "NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED'",
            "Add-MrieActivationAssuranceFields -Record $record",
            "$terminalReadback = Write-MrieActivationTerminal",
            "Get-MrieActivationDurableCommitResult",
        ),
        label="inner durable activation terminal",
    )
    durable_field = canonical.find("durable_activation_commit = $true")
    terminal = canonical.find("Write-MrieActivationTerminal")
    assert 0 <= durable_field < terminal

    durable = _powershell_function_body(
        activation, "Get-MrieActivationDurableCommitResult"
    )
    _assert_tokens(
        durable,
        (
            "$record.activation_operation -cne 'NORMAL_ACTIVATION'",
            "$record.durable_activation_commit -isnot [bool]",
            "$record.durable_recovery_rollback -isnot [bool]",
            "$record.durable_activation_commit -ne $true",
            "$record.durable_recovery_rollback -ne $false",
            "Test-MrieSupplyExactInteger -Value $record.canonical_delta_count",
            "[int64]$record.canonical_delta_count -ne 2",
            "$record.candidate_runtime_execution -cne "
            "'CANDIDATE_RUNTIME_EXECUTION_PROHIBITED'",
        ),
        label="exact normal durable activation commit",
    )


def test_entrypoint_preserves_normal_commit_and_recovery_rollback_results() -> None:
    source = _read_text(ENTRYPOINT_PATH)
    _assert_tokens(
        source,
        (
            "$DurableActivationCommit = $false",
            "$DurableRecoveryRollback = $false",
            "CANONICAL_ACTIVATION_CANDIDATE",
            "ACTIVATION_COMMIT_RESULT_INVALID",
            "$DurableActivationCommit = $true",
            "CANONICAL_ACTIVATION_RECOVERY_ROLLBACK_CANDIDATE",
            "ACTIVATION_RECOVERY_RESULT_INVALID",
            "$DurableRecoveryRollback = $true",
            "CANONICAL_ACTIVATION_COMMITTED_POST_COMMIT_FAULT",
            "CANONICAL_ACTIVATION_RECOVERY_COMMITTED_POST_COMMIT_FAULT",
            "FAULT_OR_UNCERTAIN__COMMIT_NOT_RELABELED",
            "FAULT_OR_UNCERTAIN__RECOVERY_ROLLBACK_NOT_RELABELED",
        ),
        label="entrypoint durable activation outcome propagation",
    )
    normal = source.find(
        "if ($DurableActivationCommit -and $null -ne $TerminalPath"
    )
    recovery = source.find(
        "elseif ($DurableRecoveryRollback -and $null -ne $TerminalPath"
    )
    assert 0 <= normal < recovery


def test_entrypoint_catch_reconciles_durable_inner_terminal_before_relabeling() -> None:
    source = _read_text(ENTRYPOINT_PATH)
    helper = _powershell_function_body(
        source, "Get-DurableActivationOutcomeForBootstrapCatch"
    )
    _assert_tokens(
        source,
        (
            "$MaximumActivationTerminalBytes = 67108864",
            "$ActivationDispatchBegan = $false",
            "$ActivationDispatchBegan = $true",
            "Get-DurableActivationOutcomeForBootstrapCatch",
            "INNER_ACTIVATION_TERMINAL_RECONCILIATION_REQUIRED__NO_RELABEL",
            "NOT_RELABELED__INNER_ACTIVATION_TERMINAL_RECONCILIATION_REQUIRED",
        ),
        label="entrypoint catch-time activation reconciliation",
    )
    _assert_tokens(
        helper,
        (
            "PROVED_ABSENT",
            "DURABLE_NORMAL_COMMIT",
            "DURABLE_RECOVERY_ROLLBACK",
            "ACTIVATION_TERMINAL_NOT_DURABLE_OUTCOME",
            "Read-BoundedDirectFile",
            "ConvertFrom-MrieCanonicalJson",
            "CANONICAL_ACTIVATION_CANDIDATE",
            "CANONICAL_ACTIVATION_RECOVERY_ROLLBACK_CANDIDATE",
            "CANDIDATE_RUNTIME_EXECUTION_PROHIBITED",
            "terminal_path = $ActivationTerminalPath",
            "terminal_sha256 = $TerminalSha256",
            "terminal_byte_count = [int64] $Bytes.Length",
            "$Record.durable_activation_commit -is [bool]",
            "$Record.durable_recovery_rollback -is [bool]",
            "$Record.durable_recovery_rollback -eq $false",
            "durable_activation_commit = $true",
            "durable_recovery_rollback = $false",
            "durable_recovery_rollback = $true",
            "$Record.recovery_only_no_normal_delta -is [bool]",
        ),
        label="bounded durable inner-terminal outcomes",
    )
    dispatch_began = source.find("$ActivationDispatchBegan = $true")
    dispatch = source.find("Invoke-MrieCpythonTrustAnchorActivation", dispatch_began)
    catch_start = source.find("catch {", dispatch)
    reconcile = source.find("Get-DurableActivationOutcomeForBootstrapCatch", catch_start)
    normal = source.find(
        "if ($DurableActivationCommit -and $null -ne $TerminalPath", reconcile
    )
    recovery = source.find(
        "elseif ($DurableRecoveryRollback -and $null -ne $TerminalPath", normal
    )
    uncertain = source.find(
        "$InnerActivationTerminalReconciliationRequired -and", recovery
    )
    ordinary_failure = source.find(
        "elseif ($null -ne $TerminalPath -and -not $TerminalPublished)", uncertain
    )
    assert 0 <= dispatch_began < dispatch < catch_start < reconcile
    assert reconcile < normal < recovery < uncertain < ordinary_failure
    uncertain_branch = source[uncertain:ordinary_failure]
    assert "status = 'FAIL_CLOSED'" not in uncertain_branch
    assert "Absence is safer than a contradictory FAIL_CLOSED disposition" in uncertain_branch


def test_entrypoint_has_exact_modes_and_structurally_separate_executors() -> None:
    source = _read_text(ENTRYPOINT_PATH)
    supply = _read_text(SUPPLY_EXECUTOR_PATH)
    activation = _read_text(ACTIVATION_EXECUTOR_PATH)

    for mode in PUBLIC_MODES:
        assert mode in source
    for stale_mode in (
        "SYNTHETIC_BOOTSTRAP_REHEARSAL",
        "AUTHORIZED_OFFICIAL_METADATA_CAPTURE",
        "AUTHORIZED_OFFICIAL_PACKAGE_TRANSFER",
        "DIRECT_LEAF_IDENTITY_CAPTURE",
        "RUNTIME_CLOSURE_ATTESTATION",
        "IDENTITY_BOUND_SYNTHETIC_INVOCATION",
    ):
        assert stale_mode not in source

    assert "Invoke-MrieCpythonTrustAnchorSupply" in _powershell_function_names(supply)
    assert (
        "Invoke-MrieCpythonTrustAnchorActivation"
        in _powershell_function_names(activation)
    )
    assert "Invoke-MrieCpythonTrustAnchorActivation" not in supply
    assert "Invoke-MrieCpythonTrustAnchorSupply" not in activation
    _assert_tokens(
        source,
        (
            "Invoke-MrieCpythonTrustAnchorSupply",
            "Invoke-MrieCpythonTrustAnchorActivation",
            "phase3d_cpython_supply_executor.ps1",
            "phase3d_cpython_activation_executor.ps1",
        ),
        label="entrypoint executor binding",
    )


def test_entrypoint_hash_verifies_helpers_before_loading_or_dispatch() -> None:
    source = _read_text(ENTRYPOINT_PATH)
    _assert_tokens(
        source,
        (
            "SHA256",
            "Get-UpperSha256",
            "SupplyExecutor",
            "ActivationExecutor",
            "SUPPLY_EXECUTOR_IDENTITY_DRIFT",
            "ACTIVATION_EXECUTOR_IDENTITY_DRIFT",
            "HELPER_LOAD_TIME_DRIFT",
            "HELPER_PRE_DISPATCH_DRIFT",
            "HELPER_POST_EXECUTOR_DRIFT",
            "$PlanBytesBeforeDispatch",
            "$SupplyHashAfterLoad",
            "$ActivationHashAfterLoad",
            "$SupplyHashAfter",
            "$ActivationHashAfter",
            "Invoke-MrieCpythonTrustAnchorSupply",
            "Invoke-MrieCpythonTrustAnchorActivation",
        ),
        label="entrypoint helper identity binding",
    )
    supply_hash = source.find(SUPPLY_EXECUTOR_SHA256)
    activation_hash = source.find(ACTIVATION_EXECUTOR_SHA256)
    supply_dispatch = source.find("Invoke-MrieCpythonTrustAnchorSupply")
    activation_dispatch = source.find("Invoke-MrieCpythonTrustAnchorActivation")
    assert 0 <= supply_hash < supply_dispatch
    assert 0 <= activation_hash < activation_dispatch
    assert re.search(r"(?i)(hash|identity).{0,120}(refus|fault|throw)", source)
    assert "Import-Module" not in source


def test_entrypoint_argument_surface_is_bounded_canonical_and_fail_closed() -> None:
    source = _read_text(ENTRYPOINT_PATH)
    _assert_tokens(
        source,
        (
            "[CmdletBinding(PositionalBinding = $false)]",
            "ActionId",
            "AttemptCount",
            "PlanSha256",
            "Mode",
            "ValidateSet('SYNTHETIC_REHEARSAL'",
            "ValidatePattern('^[A-Z0-9][A-Z0-9_-]{7,39}$')",
            "ValidateRange(1, 999999)",
            "ValidatePattern('^[0-9A-F]{64}$')",
            "Set-StrictMode -Version Latest",
            "$ErrorActionPreference = 'Stop'",
            "$PSModuleAutoloadingPreference = 'None'",
            "Assert-ExactEnvironment",
        ),
        label="entrypoint argument contract",
    )
    assert "ValueFromRemainingArguments" not in source
    assert "UnmatchedArguments" not in source
    assert "Invoke-Expression" not in source
    assert "Invoke-Command" not in source
    assert "Start-Process" not in source
    assert "-EncodedCommand" not in source


def test_action_id_grammar_is_identical_across_every_public_layer() -> None:
    transport = _read_text(TRANSPORT_PATH)
    entrypoint = _read_text(ENTRYPOINT_PATH)
    supply = _read_text(SUPPLY_EXECUTOR_PATH)
    activation = _read_text(ACTIVATION_EXECUTOR_PATH)
    javascript_grammar = r"/^[A-Z0-9][A-Z0-9_-]{7,39}$/"
    powershell_grammar = r"'^[A-Z0-9][A-Z0-9_-]{7,39}$'"
    assert javascript_grammar in transport
    assert powershell_grammar in entrypoint
    assert powershell_grammar in supply
    assert (
        powershell_grammar in activation
        or "Assert-MrieSupplyActionId -Value $Context.action_id" in activation
    )
    for stale_grammar in (
        r"^[A-Z0-9][A-Z0-9_-]{7,63}$",
        r"^[a-z0-9]+(?:-[a-z0-9]+)*$",
        r"[a-z0-9][a-z0-9-]",
    ):
        assert stale_grammar not in "\n".join((transport, entrypoint, supply, activation))

    action_id_grammar = re.compile(r"^[A-Z0-9][A-Z0-9_-]{7,39}$")
    assert action_id_grammar.fullmatch("A" * 40)
    assert action_id_grammar.fullmatch("A" * 41) is None


def test_plan_schema_and_attempt_field_are_mode_exact_and_consistent() -> None:
    transport = _read_text(TRANSPORT_PATH)
    entrypoint = _read_text(ENTRYPOINT_PATH)
    supply = _read_text(SUPPLY_EXECUTOR_PATH)
    activation = _read_text(ACTIVATION_EXECUTOR_PATH)
    _assert_tokens(
        transport,
        (
            SUPPLY_PLAN_SCHEMA,
            ACTIVATION_PLAN_SCHEMA,
            "parsedPlan?.attempt_count",
        ),
        label="transport plan binding",
    )
    _assert_tokens(
        entrypoint,
        ("plan_bytes = $PlanBytes", "attempt_count = $AttemptCount"),
        label="entrypoint opaque plan and transport-attempt binding",
    )
    _assert_tokens(
        supply,
        (
            SUPPLY_PLAN_SCHEMA,
            "@('accepted_rehearsal','action_id','attempt_count','mode','schema_version',"
            "'source_adapter','synthetic_matrix_profile')",
            "Assert-MrieExactInteger -Value $plan.attempt_count",
            "FULL_RULE96_FAILURE_MATRIX_V1",
            "($Context.mode -ceq 'PREACTIVATION_SUPPLY' -and "
            "$plan.synthetic_matrix_profile -cne 'NONE')",
        ),
        label="supply plan contract",
    )
    _assert_tokens(
        activation,
        (
            ACTIVATION_PLAN_SCHEMA,
            "Get-MrieNormalActivationPlanKeys",
            "Get-MrieRecoveryActivationPlanKeys",
            "'activation_operation'",
            "'recovery_chain_depth'",
            "Assert-MrieExactInteger -Value $Plan.attempt_count",
        ),
        label="activation plan contract",
    )
    combined = "\n".join((transport, entrypoint, supply, activation))
    assert "mrie.phase3d.cpython-supply-bootstrap-plan.v1" not in combined


def test_supply_modes_share_one_post_source_pipeline() -> None:
    source = _read_text(SUPPLY_EXECUTOR_PATH)
    body = _powershell_function_body(source, "Invoke-MriePhase3dCpythonSupply")
    for mode in SUPPLY_MODES:
        assert mode in body
    _assert_tokens(
        source,
        (
            "Open-MrieCpythonSourceAdapter",
            "Invoke-MrieCpythonSharedSupplyPipeline",
            "Resolve-MrieCpythonPackageFormAndProvenance",
            "Expand-MrieCpythonArchiveBounded",
            "Get-MrieCpythonArchiveInventory",
            "Get-MrieCpythonStagedInventory",
            "Get-MrieCpythonPeClosureInventory",
            "Invoke-MriePhase3dCpythonDisposableActivationProof",
            "Write-MrieCpythonSupplyTerminal",
        ),
        label="shared supply pipeline",
    )
    shared_call = "Invoke-MrieCpythonSharedSupplyPipeline"
    assert body.count(shared_call) == 1
    assert source.count("function Invoke-MrieCpythonSharedSupplyPipeline") == 1
    assert re.search(
        r"(?s)Open-MrieCpythonSourceAdapter.*Invoke-MrieCpythonSharedSupplyPipeline",
        body,
    )


def test_source_adapter_has_exact_seams_without_ambient_fallback() -> None:
    source = _read_text(SUPPLY_EXECUTOR_PATH)
    _assert_tokens(
        source,
        (
            SOURCE_ADAPTER_SCHEMA,
            r"tests\fixtures\phase3d_cpython_supply_bootstrap_fixture.b64",
            "SYNTHETIC_REHEARSAL",
            "PREACTIVATION_SUPPLY",
            "source_route",
            "source_object",
            "source_byte_count",
            "source_sha256",
            "create-once",
            "non-reparse",
        ),
        label="source adapter",
    )
    assert "Invoke-WebRequest" not in source
    assert "Invoke-RestMethod" not in source
    assert "System.Net.WebClient" not in source
    assert "HttpClient" not in source
    assert "BITS" not in source
    assert "curl" not in source.casefold()
    assert "wget" not in source.casefold()
    assert "fallback" not in source.casefold()


def test_supply_plan_and_provenance_are_exact_and_hash_bound() -> None:
    source = _read_text(SUPPLY_EXECUTOR_PATH)
    _assert_tokens(
        source,
        (
            SUPPLY_PLAN_SCHEMA,
            SUPPLY_TERMINAL_SCHEMA,
            "UPSTREAM_AUTHENTICATED",
            "USER_SUPPLIED_EXACT_BYTES_EXPLICITLY_TRUSTED",
            "UNKNOWN",
            "PENDING_EXACT_FREEZE",
            "archive_byte_count",
            "archive_sha256",
            "provenance",
            "ActionId",
            "attempt_count",
        ),
        label="supply plan and provenance",
    )
    for weak_claim in (
        "FILENAME_AUTHENTICATED",
        "HTTPS_AUTHENTICATED",
        "HASH_ALONE_AUTHENTICATED",
        "PLACEMENT_AUTHENTICATED",
    ):
        assert weak_claim not in source
    assert re.search(r"(?i)byte.count.{0,120}sha256", source)
    assert re.search(r"(?i)provenance.{0,160}(conflict|refus|fault)", source)


def test_provenance_requires_disposition_specific_canonical_evidence() -> None:
    source = _read_text(SUPPLY_EXECUTOR_PATH)
    body = _powershell_function_body(source, "Assert-MrieSupplyProvenanceEvidence")
    _assert_tokens(
        body,
        (
            "mrie.phase3d_cpython_provenance_evidence.v1",
            "provenance_evidence_path",
            "provenance_evidence_byte_count",
            "provenance_evidence_sha256",
            "ConvertFrom-MrieCanonicalJson",
            "upstream_authenticity_status",
            "NOT_ESTABLISHED_AND_EXPLICITLY_ACKNOWLEDGED",
            "$record.upstream_authenticity_status -cne",
            "UPSTREAM_AUTHENTICATED",
            "UPSTREAM_AUTHENTICATION_MECHANISM_NOT_FROZEN_REFUSED",
            "EXACT_USER_RULE8_TRUST_DECISION",
            "EXPLICITLY_TRUSTED",
            "EXACT_USER_TRUST_DECISION_NOT_PROVED",
        ),
        label="provenance evidence semantics",
    )
    adapter = _powershell_function_body(source, "Invoke-MrieSupplySourceAdapter")
    evidence_check = adapter.find("Assert-MrieSupplyProvenanceEvidence")
    source_read = adapter.find(
        "Read-MrieSupplyBoundedFileBytes -LiteralPath $sourcePath"
    )
    source_copy = adapter.find("Copy-MrieSupplyBoundSource")
    assert 0 <= evidence_check < source_read
    assert 0 <= evidence_check < source_copy
    assert "[IO.File]::ReadAllBytes" not in adapter
    assert "HASH_ALONE_AUTHENTICATED" not in source
    upstream = body.find(
        "$Adapter.provenance_disposition -ceq 'UPSTREAM_AUTHENTICATED'"
    )
    upstream_refusal = body.find(
        "UPSTREAM_AUTHENTICATION_MECHANISM_NOT_FROZEN_REFUSED", upstream
    )
    user_route = body.find("USER_SUPPLIED_EXACT_BYTES_EXPLICITLY_TRUSTED", upstream)
    assert 0 <= upstream < upstream_refusal < user_route
    assert "FROZEN_UPSTREAM_AUTHENTICATION_RESULT" not in body
    assert "authority_kind -cne 'FROZEN_UPSTREAM" not in body


def test_external_contact_intent_is_last_gate_before_first_source_contact() -> None:
    source = _read_text(SUPPLY_EXECUTOR_PATH)
    adapter = _powershell_function_body(source, "Invoke-MrieSupplySourceAdapter")
    _assert_tokens(
        adapter,
        (
            "if ([bool]$Adapter.external_contact)",
            "$contactIntent = [ordered]@{",
            "source-contact-intent.json",
            "CONSUMED_OR_UNPROVABLE__NO_RETRY_AT_FIRST_EXTERNAL_METADATA_OR_OPEN",
            "Write-MrieSupplyEvidenceRecord",
            "Copy-MrieSupplyBoundSource",
        ),
        label="external source-contact intent boundary",
    )
    canonical_path = adapter.find(
        "$sourcePath = Get-MrieSupplyFullPath -LiteralPath $sourceText"
    )
    provenance = adapter.find("Assert-MrieSupplyProvenanceEvidence")
    contact_class = adapter.find("SOURCE_CONTACT_CLASS_MISMATCH")
    ingress_validation = adapter.find("PROJECT_LOCAL_SOURCE_OUTSIDE_INGRESS_ROOT")
    intent = adapter.find("$contactIntent = [ordered]@{")
    intent_publish = adapter.find("Write-MrieSupplyEvidenceRecord", intent)
    source_copy = adapter.find("Copy-MrieSupplyBoundSource", intent_publish)
    assert (
        0
        <= canonical_path
        < provenance
        < contact_class
        < ingress_validation
        < intent
        < intent_publish
        < source_copy
    )
    between_intent_and_contact = adapter[intent_publish:source_copy]
    assert "[IO.File]::" not in between_intent_and_contact
    assert "[IO.FileInfo]::" not in between_intent_and_contact

    copy = _powershell_function_body(source, "Copy-MrieSupplyBoundSource")
    attributes = copy.find("[IO.File]::GetAttributes($SourcePath)")
    metadata = copy.find("[IO.FileInfo]::new($SourcePath)")
    source_open = copy.find("[IO.File]::Open($SourcePath")
    assert 0 <= attributes < metadata < source_open

    outer = _powershell_function_body(source, "Invoke-MriePhase3dCpythonSupply")
    assert "source-contact-intent.json" not in outer


def test_preactivation_requires_exact_accepted_rehearsal_evidence() -> None:
    source = _read_text(SUPPLY_EXECUTOR_PATH)
    body = _powershell_function_body(
        source, "Assert-MrieSupplyAcceptedRehearsalBinding"
    )
    _assert_tokens(
        body,
        (
            "SYNTHETIC_MODE_MUST_NOT_CARRY_REHEARSAL_ACCEPTANCE",
            "PREACTIVATION_ACCEPTED_REHEARSAL_REQUIRED",
            "acceptance_evidence_path",
            "acceptance_evidence_sha256",
            "bootstrap_terminal_path",
            "bootstrap_terminal_sha256",
            "supply_terminal_path",
            "supply_terminal_sha256",
            "synthetic_failure_suite_path",
            "synthetic_failure_suite_sha256",
            "transport_terminal_path",
            "transport_terminal_sha256",
            "transport_source_sha256",
            "plan_sha256",
            "supply_executor_sha256",
            "activation_executor_sha256",
            "ACCEPTED_SYNTHETIC_REHEARSAL",
            "Get-MrieSupplyAcceptedActionNamespace",
            "synthetic-rehearsal",
            "ACCEPTED_REHEARSAL_EXACT_NAMESPACE_MISMATCH",
            "Get-MrieCanonicalPath",
            "Assert-MrieNonReparsePath",
            "ConvertFrom-MrieCanonicalJson",
            "mrie.phase3d_cpython_rehearsal_acceptance.v1",
            "mrie.phase3d_cpython_synthetic_failure_suite.v1",
            "mrie.phase3d.cpython-supply-bootstrap-terminal.v1",
            "mrie.phase3d.cpython-supply-bootstrap-transport.v1",
            "SYNTHETIC_REHEARSAL_CANDIDATE",
            "SYNTHETIC_FULL_FAILURE_SUITE_CANDIDATE",
            "FULL_RULE96_FAILURE_MATRIX_V1",
            "ACCEPTED_REHEARSAL_SYNTHETIC_FAILURE_SUITE_KEYS_INVALID",
            "ACCEPTED_REHEARSAL_SYNTHETIC_FAILURE_SUITE_CODE_KEYS_INVALID",
            "$failureSuiteRecord.code_identities.activation_executor_sha256 -cne "
            "$Binding.activation_executor_sha256",
            "$failureSuiteRecord.code_identities.entrypoint_sha256 -cne "
            "$Binding.entrypoint_sha256",
            "$failureSuiteRecord.code_identities.supply_executor_sha256 -cne "
            "$Binding.supply_executor_sha256",
            "$failureSuiteRecord.code_identities.transport_source_sha256 -cne "
            "$Binding.transport_source_sha256",
            "ACCEPTED_REHEARSAL_SYNTHETIC_FAILURE_SUITE_CODE_BINDING_MISMATCH",
            "Assert-MrieSupplyExactStringSequence",
            "ACCEPTED_REHEARSAL_ACTIVATION_TERMINAL_FAILURE_SEAMS_INCOMPLETE",
            "ACCEPTED_REHEARSAL_SUPPLY_FAILURE_MATRIX_READ",
            "ACCEPTED_REHEARSAL_ACTIVATION_FAILURE_MATRIX_READ",
            "[int64]$supplyMatrixBound.record.scenario_count -ne 8",
            "SOURCE_INTAKE_INTERRUPTION",
            "ARCHIVE_CATALOG_INTERRUPTION",
            "STAGED_EXTRACTION_INTERRUPTION",
            "DISPOSABLE_PROOF_HANDOFF_INTERRUPTION",
            "SUPPLY_TERMINAL_BEFORE_CONSTRUCTION",
            "SUPPLY_TERMINAL_BEFORE_PUBLICATION",
            "SUPPLY_TERMINAL_AFTER_PUBLICATION_BEFORE_FINAL_READBACK",
            "SUPPLY_TERMINAL_AFTER_FINAL_READBACK",
            "durable_candidate_reconciled",
            "terminal_file_disposition",
            "DURABLE_CANDIDATE_COMMIT_RECONCILED",
            "TERMINAL_ABSENT_BEFORE_PUBLICATION",
            "FAILURE_SEAM_REACHED_AND_RETAINED",
            "ACCEPTED_REHEARSAL_SUPPLY_FAILURE_SCENARIOS_INCOMPLETE",
            "ACCEPTED_REHEARSAL_SUPPLY_FAILURE_SCENARIO_RESULT_INVALID",
            "ACCEPTED_REHEARSAL_SHARED_CANONICAL_PATH_SCENARIOS_INCOMPLETE",
            "ACCEPTED_REHEARSAL_SHARED_CANONICAL_PATH_SCENARIO_RESULT_INVALID",
            "ACCEPTED_REHEARSAL_FILE_IDENTITY_DRIFT",
            "ACCEPTED_REHEARSAL_TERMINAL_BINDING_MISMATCH",
            "ACCEPTED_REHEARSAL_SYNTHETIC_FAILURE_SUITE_SEMANTIC_MISMATCH",
            "ACCEPTED_REHEARSAL_BOOTSTRAP_TERMINAL_BINDING_MISMATCH",
            "ACCEPTED_REHEARSAL_TRANSPORT_TERMINAL_STRUCTURE_INVALID",
            "ACCEPTED_REHEARSAL_TRANSPORT_TERMINAL_BINDING_MISMATCH",
            "entrypoint_sha256_before",
            "entrypoint_sha256_after",
            "host.exit_code",
            "host.absolute_path",
            "host.observed_termination",
            "host.signal",
            "host.spawn_error",
            "capture.stdout_overflow",
            "capture.stderr_overflow",
            "capture.stdout_persisted_byte_count_exact",
            "capture.stderr_persisted_byte_count_exact",
            "deadline.action_deadline_expired",
            "deadline.action_deadline_seconds",
            "$transportRecord.deadline.action_deadline_expired -ne $false",
            "[int64]$transportRecord.deadline.action_deadline_seconds -ne 4500",
            "deadline.hard_termination_expired",
            "deadline.work_deadline_seconds",
            "deadline.recovery_finalization_deadline_seconds",
            "deadline.mutation_admission_floor_seconds",
            "deadline.host_hard_termination_seconds",
            "[int64]$transportRecord.deadline.host_hard_termination_seconds "
            "-ne 3900",
            "deadline.termination_observation_seconds",
            "deadline.transport_finalization_reserve_seconds",
            "[int64]$transportRecord.deadline.transport_finalization_reserve_seconds "
            "-ne 270",
            "host_in_flight_marker_retired.status",
            "HOST_TERMINATION_OBSERVED_AND_MARKER_RETIRED",
            "host-in-flight-retired.json",
            "ACCEPTED_REHEARSAL_RETIRED_HOST_MARKER_HASH_INVALID",
            "activation_chain_exact",
            "REHEARSAL_ACCEPTANCE_EVIDENCE_SEMANTIC_MISMATCH",
        ),
        label="accepted synthetic rehearsal binding",
    )
    terminal_read = body.find("ACCEPTED_REHEARSAL_TERMINAL_READ")
    bootstrap_read = body.find("ACCEPTED_REHEARSAL_BOOTSTRAP_TERMINAL_READ")
    transport_read = body.find("ACCEPTED_REHEARSAL_TRANSPORT_TERMINAL_READ")
    acceptance_read = body.find("ACCEPTED_REHEARSAL_DECISION_READ")
    suite_read = body.find("ACCEPTED_REHEARSAL_SYNTHETIC_FAILURE_SUITE_READ")
    terminal_semantics = body.find("ACCEPTED_REHEARSAL_TERMINAL_BINDING_MISMATCH")
    suite_semantics = body.find(
        "ACCEPTED_REHEARSAL_SYNTHETIC_FAILURE_SUITE_SEMANTIC_MISMATCH"
    )
    bootstrap_semantics = body.find(
        "ACCEPTED_REHEARSAL_BOOTSTRAP_TERMINAL_BINDING_MISMATCH"
    )
    transport_semantics = body.find(
        "ACCEPTED_REHEARSAL_TRANSPORT_TERMINAL_BINDING_MISMATCH"
    )
    acceptance_semantics = body.find(
        "REHEARSAL_ACCEPTANCE_EVIDENCE_SEMANTIC_MISMATCH"
    )
    assert 0 <= terminal_read < bootstrap_read < transport_read < acceptance_read
    assert acceptance_read < suite_read < terminal_semantics < suite_semantics
    assert suite_semantics < bootstrap_semantics < transport_semantics
    assert transport_semantics < acceptance_semantics

    dispatch = _powershell_function_body(source, "Invoke-MriePhase3dCpythonSupply")
    acceptance = dispatch.find("Assert-MrieSupplyAcceptedRehearsalBinding")
    source_open = dispatch.find("Open-MrieCpythonSourceAdapter")
    assert 0 <= acceptance < source_open
    assert "accepted_rehearsal = $AcceptedRehearsal" in source


def test_accepted_rehearsal_rebinds_clock_evidence_and_transport_commit() -> None:
    source = _read_text(SUPPLY_EXECUTOR_PATH)
    accepted = _powershell_function_body(
        source, "Assert-MrieSupplyAcceptedRehearsalBinding"
    )
    _assert_tokens(
        accepted,
        (
            "$terminalRecord.entry_clock_marker -isnot [Collections.IDictionary]",
            "$terminalRecord.entry_clock_acceptance -isnot "
            "[Collections.IDictionary]",
            "$bootstrapRecord.entry_clock_marker -isnot "
            "[Collections.IDictionary]",
            "$bootstrapRecord.entry_clock_acceptance -isnot "
            "[Collections.IDictionary]",
            "Assert-MrieSupplyEntryClockEvidenceBinding",
            "ACCEPTED_REHEARSAL_BOOTSTRAP_CLOCK_MARKER_MISMATCH",
            "ACCEPTED_REHEARSAL_BOOTSTRAP_CLOCK_ACCEPTANCE_MISMATCH",
            "$transportRecord.entry_clock_handshake -isnot "
            "[Collections.IDictionary]",
            "$transportRecord.transport_terminal_commit -isnot "
            "[Collections.IDictionary]",
            "Assert-MrieSupplyTransportClockAndCommitBinding",
            "[int64]$transportRecord.deadline.action_deadline_seconds -ne 4500",
            "entry_clock_marker_deadline_seconds -ne 30",
            "entry_clock_acceptance_deadline_seconds -ne 30",
            "prespawn_deadline_seconds -ne 300",
            "work_deadline_seconds -ne 3300",
            "recovery_finalization_deadline_seconds -ne 3600",
            "mutation_admission_floor_seconds -ne 300",
            "host_hard_termination_seconds -ne 3900",
            "termination_observation_seconds -ne 30",
            "transport_finalization_reserve_seconds -ne 270",
        ),
        label="accepted rehearsal clock and deadline rebinding",
    )

    clock = _powershell_function_body(
        source, "Assert-MrieSupplyEntryClockEvidenceBinding"
    )
    _assert_tokens(
        clock,
        (
            "ENTRY_CLOCK_MARKER_IDENTITY_KEYS_INVALID",
            "ENTRY_CLOCK_ACCEPTANCE_IDENTITY_KEYS_INVALID",
            "STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMICALLY_PUBLISHED",
            "ENTRY_CLOCK_ACCEPTANCE_EXACTLY_VALIDATED",
            "entry-clock-started.json",
            "entry-clock-accepted.json",
            "ENTRY_CLOCK_ACCEPTANCE_PENDING_PATH_REMAINS",
            "ENTRY_CLOCK_ACCEPTANCE_PENDING_PATH_REAPPEARED",
            "ENTRY_CLOCK_EVIDENCE_IDENTITY_DRIFT",
            "mrie.phase3d.cpython-supply-bootstrap-clock-start.v1",
            "mrie.phase3d.cpython-supply-bootstrap-clock-accepted.v1",
            "ENTRY_CLOCK_MARKER_RECORD_BINDING_INVALID",
            "ENTRY_CLOCK_ACCEPTANCE_RECORD_BINDING_INVALID",
        ),
        label="accepted exact entry clock evidence",
    )

    transport = _powershell_function_body(
        source, "Assert-MrieSupplyTransportClockAndCommitBinding"
    )
    _assert_tokens(
        transport,
        (
            "'acceptance','entry_consumption_exact','marker','status'",
            "TRANSPORT_CLOCK_HANDSHAKE_BOOLEAN_INVALID",
            "$handshake.entry_consumption_exact -ne $true",
            "EXACT_TWO_WAY_CLOCK_HANDSHAKE_COMMITTED",
            "ENTRY_CLOCK_STARTED_AND_OBSERVED_WITHIN_BOUND",
            "$marker.stopwatchElapsedMilliseconds -ne "
            "[int64]$ClockEvidence.marker_record.stopwatch_elapsed_milliseconds",
            "ENTRY_CLOCK_ACCEPTED_AND_ATOMICALLY_PUBLISHED",
            "TRANSPORT_CLOCK_HANDSHAKE_BINDING_INVALID",
            "STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMIC_FINAL_PUBLICATION",
            "$commit.synchronous_operation_preemption -ne $false",
            "$commit.terminal_commit_is_final_linearization -ne $true",
            "[IO.File]::Exists($pendingPath)",
            "TRANSPORT_TERMINAL_COMMIT_BINDING_INVALID",
        ),
        label="accepted transport clock and final commit",
    )


def test_accepted_chains_bind_historical_code_to_the_current_same_entry() -> None:
    transport = _read_text(TRANSPORT_PATH)
    entrypoint = _read_text(ENTRYPOINT_PATH)
    supply = _read_text(SUPPLY_EXECUTOR_PATH)
    activation = _read_text(ACTIVATION_EXECUTOR_PATH)

    _assert_tokens(
        transport,
        (
            "MRIE_BOOTSTRAP_TRANSPORT_SHA256: expectedTransportSha256",
            "MRIE_BOOTSTRAP_ENTRYPOINT_SHA256: entrypointBefore.sha256",
            "entrypoint_sha256_before",
            "entrypoint_sha256_after",
        ),
        label="transport current code identities",
    )
    _assert_tokens(
        entrypoint,
        (
            "MRIE_BOOTSTRAP_TRANSPORT_SHA256",
            "MRIE_BOOTSTRAP_ENTRYPOINT_SHA256",
            "transport_source_sha256",
            "entrypoint_sha256",
            "supply_executor_sha256",
            "activation_executor_sha256",
        ),
        label="entrypoint current code context",
    )

    rehearsal = _powershell_function_body(
        supply, "Assert-MrieSupplyAcceptedRehearsalBinding"
    )
    for field in (
        "transport_source_sha256",
        "entrypoint_sha256",
        "supply_executor_sha256",
        "activation_executor_sha256",
    ):
        assert field in rehearsal
        assert f"$Context.{field}" in rehearsal
    assert "ACCEPTED_REHEARSAL_CURRENT_CODE_IDENTITY_MISMATCH" in rehearsal

    preactivation = _powershell_function_body(
        activation, "Assert-MrieAcceptedPreactivationCandidate"
    )
    for field in (
        "transport_source_sha256",
        "entrypoint_sha256",
        "supply_executor_sha256",
        "activation_executor_sha256",
    ):
        assert field in preactivation
        assert f"$Context.{field}" in preactivation
    assert "ACCEPTED_PREACTIVATION_CURRENT_CODE_IDENTITY_MISMATCH" in preactivation


def test_classic_zip32_validation_is_complete_and_bounded() -> None:
    source = _read_text(SUPPLY_EXECUTOR_PATH)
    for value in (
        MAX_ARCHIVE_BYTES,
        MAX_REGULAR_FILES,
        MAX_DIRECTORIES,
        MAX_EXPANDED_BYTES,
    ):
        assert str(value) in source
    _assert_tokens(
        source,
        (
            "ZIP32",
            "0x04034B50",
            "0x02014B50",
            "0x06054B50",
            "ZIP_CENTRAL_DIRECTORY_BOUNDARY_MISMATCH",
            "ZIP_LOCAL_CENTRAL_MISMATCH",
            "$method -ne 0",
            "Get-MrieSupplyCrc32Table",
            "compression",
            "expanded",
            "ZIP_EOCD_FIELDS_REFUSED",
            "ZIP64_EXTRA_FIELD_REFUSED",
            "ZIP_ENCRYPTION_EXTRA_FIELD_REFUSED",
            "ZIP_LOCAL_LAYOUT_GAP_OR_OVERLAP",
            "ZIP_EOCD_NOT_EXACT_FINAL_RECORD",
        ),
        label="classic ZIP32 validator",
    )
    assert "DeflateStream" not in source
    assert "CompressionMode]::Decompress" not in source
    _assert_tokens(
        source,
        (
            "ZIP_MEMBER_NAME_CANONICALIZATION_REFUSED",
            "ZIP_MEMBER_SEGMENT_REFUSED",
            "ZIP_MEMBER_DEVICE_NAME_REFUSED",
            "ZIP_MEMBER_DUPLICATE_OR_CASE_COLLISION",
            "$crc32 -ne 0",
            "ZIP_DIRECTORY_PAYLOAD_REFUSED",
            "ZIP_SPECIAL_LINK_SOCKET_FIFO_DEVICE_MEMBER_REFUSED",
            "ZIP_REPARSE_SPARSE_DEVICE_SPECIAL_ATTRIBUTE_REFUSED",
            "ZIP_MEMBER_CRC_OR_SIZE_MISMATCH",
        ),
        label="ZIP member safety contract",
    )


@pytest.mark.parametrize(
    "entries",
    (
        (("a", False), ("a/", True)),
        (("a", False), ("a/b", False)),
        (("a", False), ("a/b/", True)),
        (("A", False), ("a/", True)),
    ),
)
def test_zip_namespace_rejects_file_directory_and_ancestor_conflicts(
    entries: tuple[tuple[str, bool], ...],
) -> None:
    kinds: dict[str, str] = {}
    conflict = False
    for path_text, is_directory in entries:
        logical = path_text.rstrip("/").casefold()
        kind = "DIRECTORY" if is_directory else "FILE"
        if logical in kinds:
            conflict = True
        kinds[logical] = kind
    for logical in kinds:
        parts = logical.split("/")
        for index in range(1, len(parts)):
            if kinds.get("/".join(parts[:index])) == "FILE":
                conflict = True
    assert conflict

    source = _read_text(SUPPLY_EXECUTOR_PATH)
    topology = _powershell_function_body(
        source, "Assert-MrieSupplyZipNamespaceTopology"
    )
    _assert_tokens(
        topology,
        (
            "StringComparer]::OrdinalIgnoreCase",
            "TrimEnd('/')",
            "ZIP_FILE_DIRECTORY_LOGICAL_PATH_COLLISION_REFUSED",
            "ZIP_FILE_USED_AS_ANCESTOR_REFUSED",
        ),
        label="ZIP path-kind topology",
    )
    catalog = _powershell_function_body(source, "Read-MrieSupplyZip32Catalog")
    topology_call = catalog.find("Assert-MrieSupplyZipNamespaceTopology")
    catalog_return = catalog.find("return [ordered]@{")
    assert 0 <= topology_call < catalog_return


def test_archive_staged_and_activated_inventories_bind_every_object() -> None:
    source = _read_text(SUPPLY_EXECUTOR_PATH)
    _assert_tokens(
        source,
        (
            "archive_member_inventory",
            "staged_inventory",
            "activated_inventory",
            "normalized_relative_path",
            "byte_count",
            "sha256",
            "directory_count",
            "file_count",
            "total_bytes",
            "canonical_root_identity",
            "link_count",
            "reparse",
        ),
        label="complete inventories",
    )


def test_explicit_and_implicit_directories_have_non_null_identity_hashes() -> None:
    source = _read_text(SUPPLY_EXECUTOR_PATH)
    directory_hash = _powershell_function_body(
        source, "Get-MrieSupplyDirectoryIdentitySha256"
    )
    _assert_tokens(
        directory_hash,
        ("DIRECTORY_PATH_V1", "Get-MrieSupplySha256"),
        label="directory identity hash",
    )
    tree = _powershell_function_body(source, "Get-MrieSupplyTreeInventory")
    _assert_tokens(
        tree,
        (
            "Get-MrieSupplyDirectoryIdentitySha256",
            'sha256_basis = "SHA256_UTF8_DIRECTORY_PATH_V1"',
            'type = "DIRECTORY"',
        ),
        label="staged and activated directory inventory",
    )
    archive = _powershell_function_body(source, "Get-MrieCpythonArchiveInventory")
    _assert_tokens(
        archive,
        (
            "Get-MrieSupplyDirectoryIdentitySha256",
            "SHA256_UTF8_DIRECTORY_PATH_V1",
            "implicit_directories",
        ),
        label="explicit and implicit archive directories",
    )
    measurement = _powershell_function_body(
        source, "Measure-MrieSupplyZipCatalogPayloads"
    )
    assert "Get-MrieSupplyDirectoryIdentitySha256" in measurement


def test_python312_pth_is_the_only_archive_to_activation_omission() -> None:
    source = _read_text(SUPPLY_EXECUTOR_PATH)
    _assert_tokens(
        source,
        (
            "python312._pth",
            "SOLE_PERMITTED_ARCHIVE_TO_ACTIVATED_OMISSION",
            "._pth",
            ".pth",
            "sitecustomize",
            "usercustomize",
            "package manager",
            "installer",
            "resolver",
            "build-isolation",
        ),
        label="activated transform",
    )
    assert source.count("python312._pth") >= 2
    assert re.search(r"(?i)python312\._pth.{0,180}(omit|skip|exclude)", source)
    assert re.search(r"(?i)(no.other|sole).{0,180}(omit|rewrite|rename|substitut)", source)


def test_pe32_plus_amd64_closure_is_complete_and_project_local() -> None:
    source = _read_text(SUPPLY_EXECUTOR_PATH)
    _assert_tokens(
        source,
        (
            "AMD64",
            "PE32+",
            "0x8664",
            "0x20B",
            "version resources",
            "import closure",
            "non-system",
            "within the accepted base",
            "UNATTESTED_TRUSTED_HOST_ASSUMPTION",
        ),
        label="PE closure",
    )
    closure = _powershell_function_body(source, "Get-MrieSupplyPeClosure")
    _assert_tokens(
        closure,
        (
            "MrieSupplyMaximumPeFiles",
            "MrieSupplyMaximumImports",
            "PE_MAGIC_DISCOVERY",
            "$first -eq 0x4D",
            "$second -eq 0x5A",
            "PE_SUFFIX_WITHOUT_MZ_MAGIC_REFUSED",
            "PE_REQUIRED_RUNTIME_LEAF_MISSING",
            "PE_NON_SYSTEM_IMPORT_UNRESOLVED_",
            "WINDOWS_SYSTEM_ASSUMPTION",
            "Test-MrieSupplyApiSetContractName",
            "EXACT_ALLOWLIST_PLUS_STRICT_WINDOWS_API_SET_CONTRACT_GRAMMAR",
            "resolved_project_path",
        ),
        label="bounded non-system PE import closure",
    )
    api_set = _powershell_function_body(
        source, "Test-MrieSupplyApiSetContractName"
    )
    _assert_tokens(
        api_set,
        (
            "Regex]::IsMatch",
            r"\A(?:api|ext)-ms-win-",
            r"-l[0-9]+-[0-9]+-[0-9]+\.dll\z",
            "RegexOptions]::CultureInvariant",
        ),
        label="strict Windows API-set contract leaf grammar",
    )
    for malformed in (
        "api-ms-win-arbitrary",
        "api-ms-win-core.dll",
        "api-ms-win-core-file-l1-2.dll",
        "api-ms-win-core-file-l1-2-0.dll.extra",
        "ext-ms-win-core-file-l1-2-0",
    ):
        assert malformed not in source


def test_pe_parser_is_prebounded_to_raw_ranges_and_declared_directories() -> None:
    source = _read_text(SUPPLY_EXECUTOR_PATH)
    metadata = _powershell_function_body(source, "Read-MrieSupplyPeMetadata")
    size_check = metadata.find("PE_PRE_SIZE_BEFORE_READ_REFUSED")
    bounded_read = metadata.find("Read-MrieSupplyBoundedFileBytes")
    assert 0 <= size_check < bounded_read
    assert "[IO.File]::ReadAllBytes" not in metadata
    _assert_tokens(
        metadata,
        (
            "PE_SIZE_DRIFT_DURING_READ",
            "PE_SIZE_OF_HEADERS_BOUNDARY_REFUSED",
            "PE_SECTION_ARITHMETIC_OR_HEADER_BOUNDARY_REFUSED",
            "PE_SECTION_RAW_OR_VIRTUAL_OVERLAP_REFUSED",
            "PE_EXPORT_DIRECTORY_NOT_CONTIGUOUS_RAW_RANGE",
            "PE_EXPORT_FUNCTION_TABLE_NOT_CONTIGUOUS_RAW_RANGE",
            "PE_EXPORT_FORWARDER_SYNTAX_REFUSED",
            "PE_EXPORT_FORWARDER_MODULE_NOT_LEAF",
            "export_forwarders",
            "$importEnd",
            "$importSize",
            "PE_IMPORT_DIRECTORY_BOUNDARY_REFUSED",
            "PE_IMPORT_DIRECTORY_NOT_CONTIGUOUS_RAW_RANGE",
            "$delayEnd",
            "$delaySize",
            "PE_DELAY_IMPORT_DIRECTORY_BOUNDARY_REFUSED",
            "PE_DELAY_IMPORT_DIRECTORY_NOT_CONTIGUOUS_RAW_RANGE",
            "PE_RESOURCE_NOT_CONTIGUOUS_RAW_RANGE",
            "Get-MrieSupplyVersionResourceDataEntries",
            "PE_VERSION_DATA_OUTSIDE_EXACT_RESOURCE_RANGE",
            "PE_VERSION_DATA_NOT_CONTIGUOUS_RAW_RANGE",
            "PE_RT_VERSION_RESOURCE_REQUIRED_FOR_EVERY_DISCOVERED_PE",
            "data_sha256 = Get-MrieSupplySha256 -Bytes $versionBytes",
            "referenced_data_entries",
        ),
        label="bounded PE metadata parser",
    )
    rva = _powershell_function_body(source, "Convert-MrieSupplyRvaToOffset")
    _assert_tokens(
        rva,
        ("$delta", "$section.raw_size", "PE_RVA_OUTSIDE_RAW_SECTION"),
        label="raw-backed RVA mapper",
    )
    version_tree = _powershell_function_body(
        source, "Get-MrieSupplyVersionResourceDataEntries"
    )
    _assert_tokens(
        version_tree,
        (
            "0x7FFFFFFF",
            "PE_RT_VERSION_ROOT_COUNT_REFUSED",
            "PE_VERSION_RESOURCE_DIRECTORY_BOUNDARY_OR_CYCLE_REFUSED",
            "PE_VERSION_RESOURCE_ENTRY_LIMIT",
            "PE_RT_VERSION_DATA_LEAF_COUNT_REFUSED",
        ),
        label="RT_VERSION directory proof",
    )
    fixed = _powershell_function_body(
        source, "Get-MrieSupplyFixedVersionIdentity"
    )
    _assert_tokens(
        fixed,
        (
            "0xFEEF04BD",
            "PE_VS_FIXEDFILEINFO_EXACT_OFFSET_SIGNATURE_REQUIRED",
            "PE_VS_VERSION_INFO_VALUE_BOUNDARY_REFUSED",
            "PE_VS_VERSION_INFO_CHILD_BOUNDARY_REFUSED",
            "PE_VS_VERSION_INFO_CHILD_PADDING_REFUSED",
            "child_block_byte_count",
            "child_block_sha256",
            "sole_root_fixed_file_info_count = [int64]1",
            "$identity.file_version -cne '3.12.10150.1013'",
            "$identity.product_version -cne '3.12.10150.1013'",
            "PE_CPYTHON_RUNTIME_FIXED_VERSION_NOT_3_12_10150_1013",
            "$structureVersion -ne [uint32]0x00010000",
            "$fileFlagsMask -ne [uint32]0x0000003F",
            "$fileFlags -ne 0",
            "PE_CPYTHON_FINAL_RELEASE_FIXED_FILE_INFO_INVALID",
        ),
        label="exact referenced RT_VERSION blob proof",
    )
    assert "IndexOf" not in fixed
    assert "fixedInfoOffset + 52 -ne $declaredLength" not in fixed


def test_candidate_runtime_is_never_executed_or_loaded() -> None:
    combined = "\n".join(
        (_read_text(SUPPLY_EXECUTOR_PATH), _read_text(ACTIVATION_EXECUTOR_PATH))
    )
    for forbidden in (
        "Start-Process",
        "Invoke-Expression",
        "Invoke-Command",
        "[System.Diagnostics.Process]::Start",
        "CreateProcess",
        "LoadLibrary",
        "Assembly]::Load",
        "Add-Type",
    ):
        assert forbidden not in combined
    assert not re.search(r"(?im)^\s*&\s+", combined)
    assert not re.search(r"(?im)^\s*(?:cmd|pwsh|powershell|python|pip)(?:\.exe)?\s", combined)
    _assert_tokens(
        combined,
        (
            "CANDIDATE_RUNTIME_EXECUTION_PROHIBITED",
            "child_process_creation",
            "PROHIBITED",
        ),
        label="candidate non-execution",
    )
    forbidden_members = _powershell_function_body(
        _read_text(SUPPLY_EXECUTOR_PATH), "Test-MrieSupplyForbiddenRuntimeMember"
    )
    _assert_tokens(
        forbidden_members,
        (
            "ensurepip",
            "pip",
            "setuptools",
            "wheel",
            "easy_install",
            "pkg_resources",
            "_distutils_hack",
            "distlib",
            "virtualenv",
            "sitecustomize.py",
            "usercustomize.py",
            "python312._pth",
        ),
        label="forbidden startup and package surfaces",
    )

    package_component = re.compile(
        r"^(?:(?:pip|ensurepip|setuptools|wheel)|"
        r"(?:easy_install|pkg_resources|_distutils_hack)|"
        r"(?:distlib|virtualenv))(?:$|[0-9._-])"
    )
    for refused in (
        "pip",
        "pip3",
        "pip3.12.exe",
        "pip-script.py",
        "ensurepip",
        "setuptools-75.0.dist-info",
        "wheel.py",
        "easy_install.exe",
        "pkg_resources",
        "_distutils_hack",
        "distlib",
        "virtualenv.py",
    ):
        assert package_component.match(refused)
    for allowed in (
        "pipette.py",
        "wheelbarrow.py",
        "setup.py",
        "pkg_resourceful.py",
        "distliberate.py",
        "virtualenvironment.py",
        "venv",
        "activate",
        "pyvenv.cfg",
    ):
        assert package_component.match(allowed) is None
    assert ".Contains('pip')" not in forbidden_members


def test_every_terminal_preserves_reduced_assurance_disclosures() -> None:
    combined = "\n".join(
        (
            _read_text(ENTRYPOINT_PATH),
            _read_text(SUPPLY_EXECUTOR_PATH),
            _read_text(ACTIVATION_EXECUTOR_PATH),
        )
    )
    for key, value in REDUCED_DISCLOSURES.items():
        assert key in combined
        rendered = str(value).lower() if isinstance(value, bool) else value
        assert rendered in combined
    for status in (
        "CPYTHON_TRUST_ANCHOR_SUPPLY_BOOTSTRAP_CANDIDATE",
        "REDUCED_ASSURANCE",
        "SELF_REPORTED_BOOTSTRAP_EVIDENCE",
        "NOT_INDEPENDENT_ATTESTATION",
        "NOT_ACCEPTED",
    ):
        assert status in combined
    assert "ACCEPTED_TRUST_ANCHOR" not in combined
    assert "INDEPENDENT_ATTESTATION_PASS" not in combined


def test_supply_terminal_is_durable_bounded_and_finally_read_back() -> None:
    source = _read_text(SUPPLY_EXECUTOR_PATH)
    _assert_tokens(
        source,
        (
            SUPPLY_TERMINAL_SCHEMA,
            "Write-MrieCpythonSupplyTerminal",
            "create-once",
            "flush",
            "final readback",
            "terminal_sha256",
            "terminal_byte_count",
            "deadline",
            "capture",
            "FAIL_CLOSED",
        ),
        label="supply terminal",
    )
    terminal = _powershell_function_body(source, "Write-MrieCpythonSupplyTerminal")
    _assert_tokens(
        terminal,
        (
            "[Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks",
            "Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks "
            "-Stage 'SUPPLY_TERMINAL_CONSTRUCTION'",
            "-DeadlineUtcTicks $DeadlineUtcTicks "
            '-Stage "SUPPLY_TERMINAL_FINAL_READBACK"',
        ),
        label="supply terminal caller-owned deadline",
    )
    _assert_in_order(
        terminal,
        ("canonical", "create-once", "flush", "readback", "sha256"),
        label="supply terminal publication",
    )
    assert "MrieSupplyMaximumEvidenceBytes" in source
    assert "SUPPLY_TERMINAL_FINAL_READBACK_MISSING_MISMATCH_OR_UNCERTAIN" in source

    pipeline = _powershell_function_body(
        source, "Invoke-MrieCpythonSharedSupplyPipeline"
    )
    before_terminal = pipeline.find(
        "-Stage 'SUCCESS_TERMINAL_BEFORE_CONSTRUCTION'"
    )
    terminal_write = pipeline.find(
        "Write-MrieCpythonSupplyTerminal -ProjectRoot"
    )
    deadline_binding = pipeline.find(
        "-DeadlineUtcTicks $DeadlineUtcTicks", terminal_write
    )
    after_readback = pipeline.find(
        "-Stage 'SUCCESS_TERMINAL_AFTER_FINAL_READBACK'", deadline_binding
    )
    assert 0 <= before_terminal < terminal_write < deadline_binding < after_readback

    failure = _powershell_function_body(
        source, "Publish-MrieSupplyFailureTerminalPreservingPrimary"
    )
    assert (
        "-DeadlineUtcTicks "
        "(Get-MrieSupplyRecoveryDeadlineElapsedMilliseconds)" in failure
    )

    dispatch = _powershell_function_body(source, "Invoke-MriePhase3dCpythonSupply")
    work_deadline = dispatch.find(
        "$deadlineUtcTicks = Get-MrieSupplyDeadlineFromContext -Context $Context"
    )
    clock_binding = dispatch.find(
        "Assert-MrieSupplyEntryClockEvidenceBinding", work_deadline
    )
    shared_pipeline = dispatch.find(
        "Invoke-MrieCpythonSharedSupplyPipeline", clock_binding
    )
    shared_work_deadline = dispatch.find(
        "-DeadlineUtcTicks $deadlineUtcTicks", shared_pipeline
    )
    assert 0 <= work_deadline < clock_binding < shared_pipeline < shared_work_deadline


def test_failure_interrupt_cleanup_and_evidence_order_are_fail_closed() -> None:
    source = _read_text(SUPPLY_EXECUTOR_PATH)
    shared = _powershell_function_body(source, "Invoke-MrieCpythonSharedSupplyPipeline")
    _assert_tokens(
        shared,
        (
            "try",
            "catch",
            "finally",
            "PipelineStoppedException",
            "OperationCanceledException",
            "FAIL_CLOSED",
            "retention",
            "cleanup",
            "quarantine",
            "terminal",
            "readback",
        ),
        label="supply failure handling",
    )
    assert re.search(r"(?i)(uncertain|unknown).{0,180}(retain|quarantine|preserv)", shared)
    assert re.search(r"(?i)(interrupt|cancel).{0,180}(primary|original|precedence)", shared)
    _assert_in_order(
        shared,
        ("terminal", "readback", "cleanup"),
        label="terminal-before-cleanup evidence order",
    )
    assert re.search(r"(?i)cleanup.{0,160}(bounded|deadline|limit)", shared)


def test_synthetic_failure_suite_binds_supply_and_activation_matrices() -> None:
    source = _read_text(SUPPLY_EXECUTOR_PATH)
    injector = _powershell_function_body(
        source, "Invoke-MrieSyntheticFailureInjection"
    )
    early_injection_stages = (
        "AFTER_SOURCE_INTAKE",
        "AFTER_ARCHIVE_CATALOG",
        "AFTER_STAGED_EXTRACTION",
    )
    proof_handoff_stage = "AFTER_DISPOSABLE_PROOF_HANDOFF"
    terminal_injection_stages = (
        "BEFORE_TERMINAL_CONSTRUCTION",
        "BEFORE_TERMINAL_PUBLICATION",
        "AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK",
        "AFTER_TERMINAL_FINAL_READBACK",
    )
    _assert_tokens(
        injector,
        (
            "NONE",
            *early_injection_stages,
            "FAILURE_INJECTION_PROHIBITED_OUTSIDE_SYNTHETIC_REHEARSAL",
            "CONTROLLED_SYNTHETIC_FAILURE_INJECTION_",
        ),
        label="synthetic failure-injection matrix",
    )

    supply_matrix = _powershell_function_body(
        source, "Invoke-MrieSupplySyntheticStageFailureMatrix"
    )
    supply_scenarios = (
        "SOURCE_INTAKE_INTERRUPTION",
        "ARCHIVE_CATALOG_INTERRUPTION",
        "STAGED_EXTRACTION_INTERRUPTION",
        "DISPOSABLE_PROOF_HANDOFF_INTERRUPTION",
        "SUPPLY_TERMINAL_BEFORE_CONSTRUCTION",
        "SUPPLY_TERMINAL_BEFORE_PUBLICATION",
        "SUPPLY_TERMINAL_AFTER_PUBLICATION_BEFORE_FINAL_READBACK",
        "SUPPLY_TERMINAL_AFTER_FINAL_READBACK",
    )
    _assert_tokens(
        supply_matrix,
        (
            "FULL_RULE96_FAILURE_MATRIX_V1",
            *early_injection_stages,
            proof_handoff_stage,
            *terminal_injection_stages,
            *supply_scenarios,
            "FAILURE_SEAM_REACHED_AND_RETAINED",
            "mrie.phase3d_cpython_supply_stage_failure_matrix.v1",
            "SUPPLY_STAGE_FAILURE_MATRIX_CANDIDATE",
            "synthetic-supply-stage-failure-matrix.json",
        ),
        label="isolated supply-stage failure matrix",
    )
    assert supply_matrix.count("$results.Add([ordered]@{") == (
        len(early_injection_stages) + 2
    )
    _assert_in_order(
        supply_matrix,
        (*early_injection_stages, proof_handoff_stage, *terminal_injection_stages),
        label="isolated supply-stage failure order",
    )

    supply_terminal = _powershell_function_body(
        source, "Write-MrieCpythonSupplyTerminal"
    )
    _assert_in_order(
        supply_terminal,
        (
            "BEFORE_TERMINAL_CONSTRUCTION",
            "ConvertTo-MrieSupplyCanonicalJsonBytes",
            "BEFORE_TERMINAL_PUBLICATION",
            "Write-MrieSupplyCreateOnceFile",
            "AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK",
            "Read-MrieSupplyBoundedFileBytes",
            "AFTER_TERMINAL_FINAL_READBACK",
        ),
        label="supply terminal controlled-failure commit boundaries",
    )

    shared = _powershell_function_body(
        source, "Invoke-MrieCpythonSharedSupplyPipeline"
    )
    _assert_tokens(
        shared,
        (
            "Invoke-MrieSupplySyntheticStageFailureMatrix",
            "synthetic_matrix_profile = 'FULL_RULE96_FAILURE_MATRIX_V1'",
            "mrie.phase3d_cpython_synthetic_failure_suite.v1",
            "SYNTHETIC_FULL_FAILURE_SUITE_CANDIDATE",
            "supply_stage_failure_matrix_identity = $syntheticSupplyMatrix",
            "disposable_activation_failure_matrix_identity",
            "activation_terminal_failure_seams",
            "NO_PASS_OR_ACCEPTANCE__DURABLE_CANDIDATE_RECORD_ONLY",
            "synthetic-full-failure-suite.json",
            "synthetic_failure_suite_identity = $syntheticFailureSuite",
        ),
        label="aggregate synthetic failure suite",
    )
    matrix_call = shared.find("Invoke-MrieSupplySyntheticStageFailureMatrix")
    main_intake = shared.find("$intakePath = [string]$OpenedSource.intake_path")
    disposable_proof = shared.find(
        "Invoke-MriePhase3dCpythonDisposableActivationProof"
    )
    disposable_proof_validation = shared.find(
        "$proof = Assert-MrieSupplyDisposableProofHandoff -Proof $proof",
        disposable_proof,
    )
    suite_write = shared.find("synthetic-full-failure-suite.json")
    terminal_write = shared.find("Write-MrieCpythonSupplyTerminal")
    assert (
        0
        <= main_intake
        < disposable_proof
        < disposable_proof_validation
        < matrix_call
        < suite_write
        < terminal_write
    )
    assert shared.count("Invoke-MrieSupplySyntheticStageFailureMatrix") == 1
    assert "if ($mode -ceq 'SYNTHETIC_REHEARSAL')" in shared
    assert "failure_matrix_complete = $true" not in source.casefold()
    assert "all_failure_paths_proved = $true" not in source.casefold()


def test_activation_has_exact_two_canonical_deltas_in_order() -> None:
    source = _read_text(ACTIVATION_EXECUTOR_PATH)
    body = _powershell_function_body(source, "Invoke-MriePhase3dCpythonCanonicalActivation")
    _assert_tokens(
        source,
        (
            ACTIVATION_PLAN_SCHEMA,
            ACTIVATION_TERMINAL_SCHEMA,
            "atomic create-once",
            "_base",
            "cpython-3.12.10-amd64",
            "pyvenv.cfg",
            "before-image",
            "canonical_delta_count = [int64]2",
        ),
        label="canonical activation",
    )
    publication = body.find("Publish-MrieCpythonBaseCreateOnce")
    configuration = body.find("Replace-MriePyvenvConfigAtomic")
    assert 0 <= publication < configuration
    assert body.count("Publish-MrieCpythonBaseCreateOnce") == 1
    assert body.count("Replace-MriePyvenvConfigAtomic") == 1
    assert body.count("canonical_delta_count = [int64]2") == 1


def test_activation_proof_surface_is_dormant_fail_closed_before_mutation() -> None:
    source = _read_text(ACTIVATION_EXECUTOR_PATH)
    scenario = _powershell_function_body(
        source, "Invoke-MrieDisposableActivationScenario"
    )
    _assert_tokens(
        scenario,
        (
            "CONTROLLED_DISPOSABLE_FAILURE_",
            "AFTER_DELTA1",
            "AFTER_DELTA2",
            "BEFORE_CONFIG_RESTORE",
            "AFTER_CONFIG_RESTORE_BEFORE_BASE_QUARANTINE",
            "AFTER_BASE_QUARANTINE_BEFORE_FINAL_READBACK",
            "REPEATED_RECOVERY_INTERRUPTION",
            "RECOVERY_ATTEMPT_1",
            "RECOVERY_ATTEMPT_2",
            "DISPOSABLE_RECOVERY_ATTEMPT_LIMIT",
            "Restore-MriePyvenvConfigFromBeforeImage",
            "Set-MrieActivationRestorableFileMetadata",
            "DISPOSABLE_FINAL_ROLLBACK_STATE_MISMATCH",
            "BEFORE_TERMINAL_CONSTRUCTION",
            "BEFORE_TERMINAL_PUBLICATION",
            "AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK",
            "AFTER_TERMINAL_FINAL_READBACK",
            "THREE_HOP_RECOVERY_CARRY_FORWARD",
            "Move-MrieActivationRetainedCandidateToRecoveryQuarantine",
            "CONTROLLED_DISPOSABLE_FAILURE_AFTER_RECOVERY_HOP_",
            "DISPOSABLE_THREE_HOP_STALE_FIRST_QUARANTINE_REMAINED",
            "DISPOSABLE_PREPUBLICATION_FAILURE_LEFT_STALE_TERMINAL",
            "DISPOSABLE_POSTPUBLICATION_TERMINAL_MISSING",
            "DISPOSABLE_TERMINAL_COMMIT_RECONCILIATION",
            "DISPOSABLE_POSTPUBLICATION_TERMINAL_RECONCILIATION_FAILED",
            "durable_terminal_reconciled",
        ),
        label="dormant disposable activation scenario mechanics",
    )
    proof = _powershell_function_body(
        source, "Invoke-MriePhase3dCpythonDisposableActivationProof"
    )
    required_scenarios = (
        "SUCCESS",
        "AFTER_DELTA1",
        "AFTER_DELTA2",
        "BEFORE_CONFIG_RESTORE",
        "AFTER_CONFIG_RESTORE_BEFORE_BASE_QUARANTINE",
        "AFTER_BASE_QUARANTINE_BEFORE_FINAL_READBACK",
        "BEFORE_TERMINAL_CONSTRUCTION",
        "BEFORE_TERMINAL_PUBLICATION",
        "AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK",
        "AFTER_TERMINAL_FINAL_READBACK",
        "REPEATED_RECOVERY_INTERRUPTION",
        "THREE_HOP_RECOVERY_CARRY_FORWARD",
    )
    _assert_tokens(
        proof,
        (
            "FULL_RULE96_FAILURE_MATRIX_V1",
            *required_scenarios,
            "Invoke-MrieDisposableActivationScenario",
            "mrie.phase3d_cpython_disposable_activation_matrix.v1",
            "Invoke-MrieSharedCanonicalPathSyntheticScenario",
            "AFTER_INTENT_JOURNAL",
            "shared_canonical_path_function",
            "shared_canonical_path_scenarios",
            "failure_matrix_identity",
            "disposable-activation-matrix.json",
        ),
        label="dormant disposable activation matrix mechanics",
    )
    assert proof.count("$results.Add($result)") == 1
    assert proof.count("$sharedResults.Add($sharedResult)") == 1

    shared = _powershell_function_body(
        source, "Invoke-MrieSharedCanonicalPathSyntheticScenario"
    )
    _assert_tokens(
        shared,
        (
            "ISOLATED_RULE97_SHARED_CANONICAL_PATH",
            "Invoke-MriePhase3dCpythonCanonicalActivation",
            "SyntheticHarness",
            "entry_clock_context",
            "SYNTHETIC_SHARED_PATH_TERMINAL_READ",
            "FAIL_CLOSED",
        ),
        label="dormant same-function synthetic activation mechanics",
    )

    canonical = _powershell_function_body(
        source, "Invoke-MriePhase3dCpythonCanonicalActivation"
    )
    clock_gate = canonical.find("Assert-MrieSupplyEntryClockEvidenceBinding")
    normal_preflight = canonical.find("Assert-MrieActivationPreflight")
    synthetic_identity_gate = canonical.find(
        "Assert-MrieActivationDirectFileIdentityCompleteness"
    )
    synthetic_metadata_gate = canonical.find(
        "Assert-MrieActivationRestorableMetadataCompleteness"
    )
    mutation_journal = canonical.find("New-MrieActivationNormalIntentJournal")
    first_delta = canonical.find("Publish-MrieCpythonBaseCreateOnce")
    success_record = canonical.find("status = 'CANONICAL_ACTIVATION_CANDIDATE'")
    assert 0 <= clock_gate < normal_preflight < mutation_journal
    assert mutation_journal < first_delta < success_record
    assert clock_gate < synthetic_identity_gate < synthetic_metadata_gate
    assert synthetic_metadata_gate < mutation_journal
    _assert_tokens(
        canonical,
        (
            "activation_operation = 'NORMAL_ACTIVATION'",
            "durable_activation_commit = $false",
            "durable_recovery_rollback = $false",
            "entry_clock_acceptance = $entryClockEvidence.acceptance_identity",
            "entry_clock_marker = $entryClockEvidence.marker_identity",
            "failure_code = Get-MrieActivationFaultCode -ErrorRecord $primary",
            "status = 'FAIL_CLOSED'",
        ),
        label="inner fail-closed activation refusal terminal",
    )

    public = _powershell_function_body(
        source, "Invoke-MrieCpythonTrustAnchorActivation"
    )
    _assert_tokens(
        public,
        (
            "Invoke-MriePhase3dCpythonCanonicalActivation",
            "$result.durable_activation_commit -isnot [bool]",
            "$result.durable_recovery_rollback -isnot [bool]",
            "$result.durable_activation_commit -ne $true",
            "$result.durable_recovery_rollback -ne $false",
            "entry_clock_acceptance = "
            "Get-MrieSupplyContextClockIdentityForTerminal -Context $Context "
            "-Key 'entry_clock_acceptance'",
            "entry_clock_marker = "
            "Get-MrieSupplyContextClockIdentityForTerminal -Context $Context "
            "-Key 'entry_clock_marker'",
            "failure_code = Get-MrieActivationFaultCode -ErrorRecord $primary",
            "durable_activation_commit = $false",
            "durable_recovery_rollback = $false",
            "mutation_disposition = "
            "'PREFLIGHT_PREPARATION_OR_RECOVERY_REFUSAL__ACTUAL_STATE_MUST_BE_"
            "RECONCILED__NO_ZERO_MUTATION_CLAIM'",
            "status = 'FAIL_CLOSED'",
            "Publish-MrieActivationFailureTerminalPreservingPrimary",
        ),
        label="public fail-closed activation refusal terminal",
    )
    dispatch = public.find("Invoke-MriePhase3dCpythonCanonicalActivation")
    public_catch = public.find("catch {", dispatch)
    failure_terminal = public.find("$failure = [ordered]@{", public_catch)
    terminal_publish = public.find(
        "Publish-MrieActivationFailureTerminalPreservingPrimary", failure_terminal
    )
    assert 0 <= dispatch < public_catch < failure_terminal < terminal_publish


def test_activation_replacement_config_binds_home_executable_and_version() -> None:
    source = _read_text(ACTIVATION_EXECUTOR_PATH)
    body = _powershell_function_body(source, "Get-MrieReplacementPyvenvConfigBytes")
    _assert_tokens(
        body,
        (
            r".venv', '_base', 'cpython-3.12.10-amd64'",
            "home = ${runtimeRoot}`n",
            "include-system-site-packages = false`n",
            "version = 3.12.10`n",
            "executable = ${runtimeExecutable}`n",
            "'python.exe'",
            "UTF8Encoding",
        ),
        label="canonical pyvenv.cfg replacement",
    )


def test_pyvenv_before_image_binds_and_reapplies_restorable_metadata() -> None:
    source = _read_text(ACTIVATION_EXECUTOR_PATH)
    capture = _powershell_function_body(
        source, "Get-MrieActivationRestorableFileMetadata"
    )
    _assert_tokens(
        capture,
        (
            "Get-MrieSupplyFileSha256",
            "Encrypted",
            "Compressed",
            "SparseFile",
            "ReparsePoint",
            "Device",
            "LinkType",
            "Get-Item -LiteralPath $LiteralPath -Stream *",
            "GetAccessControl",
            "GetSecurityDescriptorSddlForm",
            "attributes",
            "creation_time_utc_ticks",
            "last_access_time_utc_ticks",
            "last_write_time_utc_ticks",
            "ToString([Globalization.CultureInfo]::InvariantCulture)",
            "length",
            "security_descriptor_sddl",
            "sha256",
            "object_id_assurance",
            "short_name_assurance",
            "ea_assurance",
            "UNPROVABLE_WITHIN_ACCEPTED_NO_NATIVE_BOUNDARY__ACTIVATION_REFUSED",
        ),
        label="restorable pyvenv metadata capture",
    )
    _assert_tokens(
        capture,
        (
            "PYVENV_RESTORABLE_METADATA_ATTRIBUTE_REFUSED",
            "PYVENV_RESTORABLE_METADATA_LINK_REFUSED",
            "PYVENV_RESTORABLE_METADATA_ALTERNATE_DATA_STREAM_REFUSED",
            "PYVENV_RESTORABLE_METADATA_SDDL_REFUSED",
        ),
        label="restorable pyvenv metadata refusal",
    )

    metadata_completeness = _powershell_function_body(
        source, "Assert-MrieActivationRestorableMetadataCompleteness"
    )
    _assert_tokens(
        metadata_completeness,
        (
            "ea_assurance -cne 'PROVED_ABSENT'",
            "object_id_assurance -cne 'PROVED_ABSENT'",
            "short_name_assurance -cne 'PROVED_ABSENT'",
            "RESTORABLE_METADATA_NATIVE_ONLY_FIELDS_UNPROVABLE__ACTIVATION_REFUSED",
        ),
        label="native-only restorable metadata completeness refusal",
    )
    direct_identity_completeness = _powershell_function_body(
        source, "Assert-MrieActivationDirectFileIdentityCompleteness"
    )
    _assert_tokens(
        direct_identity_completeness,
        (
            "FileId -ceq 'NOT_AVAILABLE_WITHOUT_PROHIBITED_DYNAMIC_NATIVE_BINDING'",
            "VolumeSerialNumber -ceq "
            "'NOT_AVAILABLE_WITHOUT_PROHIBITED_DYNAMIC_NATIVE_BINDING'",
            "DIRECT_FILE_IDENTITY_UNPROVABLE_WITHIN_NO_NATIVE_BOUNDARY__"
            "ACTIVATION_REFUSED",
        ),
        label="direct file identity completeness refusal",
    )

    restore = _powershell_function_body(
        source, "Set-MrieActivationRestorableFileMetadata"
    )
    _assert_tokens(
        restore,
        (
            "SetCreationTimeUtc",
            "SetLastAccessTimeUtc",
            "SetLastWriteTimeUtc",
            "ConvertFrom-MrieActivationTickText",
            "SetSecurityDescriptorSddlForm",
            "SetAccessControl",
            "SetAttributes",
            "Get-MrieActivationRestorableFileMetadata",
            "Assert-MrieActivationRestorableMetadataEqual",
        ),
        label="restorable pyvenv metadata reapply",
    )

    preflight = _powershell_function_body(source, "Assert-MrieActivationPreflight")
    _assert_tokens(
        preflight,
        (
            "$beforeIdentity = Assert-MrieExactIdentity",
            "$beforeRestorableMetadata = Get-MrieActivationRestorableFileMetadata",
            "Assert-MrieActivationDirectFileIdentityCompleteness",
            "Assert-MrieActivationRestorableMetadataCompleteness",
            "PYVENV_BEFORE_IDENTITY_METADATA_HASH_MISMATCH",
            "before_restorable_metadata = $beforeRestorableMetadata",
        ),
        label="restorable pyvenv metadata preflight binding",
    )
    identity_gate = preflight.find(
        "Assert-MrieActivationDirectFileIdentityCompleteness"
    )
    metadata_gate = preflight.find(
        "Assert-MrieActivationRestorableMetadataCompleteness"
    )
    preflight_return = preflight.find("return [ordered]@{")
    assert 0 <= identity_gate < metadata_gate < preflight_return

    activation = _powershell_function_body(
        source, "Invoke-MriePhase3dCpythonCanonicalActivation"
    )
    normal_preflight = activation.find("Assert-MrieActivationPreflight")
    journal = activation.find("New-MrieActivationNormalIntentJournal")
    first_delta = activation.find("Publish-MrieCpythonBaseCreateOnce")
    assert 0 <= normal_preflight < journal < first_delta
    rollback = _powershell_function_body(
        source, "Invoke-MrieActivationRollbackToOriginal"
    )
    _assert_tokens(
        rollback,
        (
            "$beforeMetadata = $OriginJournal.before_pyvenv_cfg_restorable_metadata",
            "Restore-MriePyvenvConfigFromBeforeImage",
            "Set-MrieActivationRestorableFileMetadata",
            "$configFinalMetadata = Get-MrieActivationRestorableFileMetadata",
            "Assert-MrieActivationRestorableMetadataEqual",
            "final_canonical_config_restorable_metadata",
        ),
        label="restorable pyvenv metadata rollback binding",
    )


def test_activation_reconciles_accepted_terminal_semantics_not_hash_alone() -> None:
    source = _read_text(ACTIVATION_EXECUTOR_PATH)
    body = _powershell_function_body(
        source, "Assert-MrieAcceptedPreactivationCandidate"
    )
    _assert_tokens(
        body,
        (
            "accepted_candidate_acceptance_path",
            "accepted_candidate_acceptance_sha256",
            "accepted_candidate_action_id",
            "accepted_candidate_attempt_count",
            "accepted_candidate_bootstrap_terminal_path",
            "accepted_candidate_bootstrap_terminal_sha256",
            "accepted_candidate_supply_terminal_path",
            "accepted_candidate_supply_terminal_sha256",
            "accepted_candidate_transport_terminal_path",
            "accepted_candidate_transport_terminal_sha256",
            "accepted_candidate_plan_sha256",
            "accepted_candidate_supply_executor_sha256",
            "accepted_candidate_activation_executor_sha256",
            "accepted_candidate_transport_source_sha256",
            "accepted_candidate_content_sha256",
            "accepted_provenance_sha256",
            "Get-MrieSupplyAcceptedActionNamespace",
            "preactivation-supply",
            "PREACTIVATION_CANDIDATE_EXACT_NAMESPACE_MISMATCH",
            "PREACTIVATION_EVIDENCE_EXACT_NAMESPACE_MISMATCH",
            "ConvertFrom-MrieCanonicalJson",
            SUPPLY_TERMINAL_SCHEMA,
            "mrie.phase3d.cpython-supply-bootstrap-terminal.v1",
            "mrie.phase3d.cpython-supply-bootstrap-transport.v1",
            "PREACTIVATION_SUPPLY",
            "PREACTIVATION_SUPPLY_CANDIDATE",
            "activated_candidate_base_container",
            "activated_candidate_content_sha256",
            "package_and_provenance.provenance_evidence_sha256",
            "ACCEPTED_CANDIDATE_TERMINAL_SEMANTIC_BINDING_MISMATCH",
            "ACCEPTED_CANDIDATE_BOOTSTRAP_TERMINAL_SEMANTIC_BINDING_MISMATCH",
            "ACCEPTED_CANDIDATE_TRANSPORT_TERMINAL_STRUCTURE_INVALID",
            "ACCEPTED_CANDIDATE_TRANSPORT_TERMINAL_SEMANTIC_BINDING_MISMATCH",
            "$terminalRecord.entry_clock_marker -isnot [Collections.IDictionary]",
            "$terminalRecord.entry_clock_acceptance -isnot "
            "[Collections.IDictionary]",
            "$bootstrapRecord.entry_clock_marker -isnot "
            "[Collections.IDictionary]",
            "$bootstrapRecord.entry_clock_acceptance -isnot "
            "[Collections.IDictionary]",
            "Assert-MrieSupplyEntryClockEvidenceBinding",
            "ACCEPTED_CANDIDATE_BOOTSTRAP_CLOCK_MARKER_MISMATCH",
            "ACCEPTED_CANDIDATE_BOOTSTRAP_CLOCK_ACCEPTANCE_MISMATCH",
            "Assert-MrieSupplyTransportClockAndCommitBinding",
            "[int64]$transportRecord.deadline.action_deadline_seconds -ne 4500",
            "entry_clock_marker_deadline_seconds -ne 30",
            "entry_clock_acceptance_deadline_seconds -ne 30",
            "prespawn_deadline_seconds -ne 300",
            "work_deadline_seconds -ne 3300",
            "recovery_finalization_deadline_seconds -ne 3600",
            "mutation_admission_floor_seconds -ne 300",
            "host_hard_termination_seconds -ne 3900",
            "termination_observation_seconds -ne 30",
            "transport_finalization_reserve_seconds -ne 270",
            "entrypoint_sha256_before",
            "entrypoint_sha256_after",
            "host.exit_code",
            "host.observed_termination",
            "host.spawn_error",
            "capture.stdout_overflow",
            "capture.stderr_overflow",
            "deadline.hard_termination_expired",
            "activation_chain_exact",
            "mrie.phase3d_cpython_preactivation_acceptance.v1",
            "ACCEPTED_PREACTIVATION_CANDIDATE",
            "PREACTIVATION_ACCEPTANCE_EVIDENCE_KEYS_INVALID",
            "PREACTIVATION_ACCEPTANCE_EVIDENCE_SEMANTIC_MISMATCH",
        ),
        label="accepted preactivation semantic binding",
    )
    terminal_read = body.find("ACCEPTED_PREACTIVATION_INNER_TERMINAL_READ")
    bootstrap_read = body.find("ACCEPTED_PREACTIVATION_BOOTSTRAP_TERMINAL_READ")
    transport_read = body.find("ACCEPTED_PREACTIVATION_TRANSPORT_TERMINAL_READ")
    acceptance_read = body.find("ACCEPTED_PREACTIVATION_DECISION_READ")
    semantic_refusal = body.find(
        "ACCEPTED_CANDIDATE_TERMINAL_SEMANTIC_BINDING_MISMATCH"
    )
    bootstrap_refusal = body.find(
        "ACCEPTED_CANDIDATE_BOOTSTRAP_TERMINAL_SEMANTIC_BINDING_MISMATCH"
    )
    transport_refusal = body.find(
        "ACCEPTED_CANDIDATE_TRANSPORT_TERMINAL_SEMANTIC_BINDING_MISMATCH"
    )
    acceptance_refusal = body.find(
        "PREACTIVATION_ACCEPTANCE_EVIDENCE_SEMANTIC_MISMATCH"
    )
    content_recheck = body.find("Get-MrieActivationCandidateBinding")
    assert 0 <= terminal_read < bootstrap_read < transport_read < acceptance_read
    assert acceptance_read < semantic_refusal < bootstrap_refusal < transport_refusal
    assert transport_refusal < acceptance_refusal < content_recheck


def test_activation_preserves_launcher_and_dependency_site_identities() -> None:
    source = _read_text(ACTIVATION_EXECUTOR_PATH)
    capture = _powershell_function_body(
        source, "Get-MrieActivationProtectedVenvIdentity"
    )
    compare = _powershell_function_body(
        source, "Assert-MrieActivationProtectedVenvIdentityUnchanged"
    )
    _assert_tokens(
        capture,
        (
            r"'Scripts', 'python.exe'",
            r"'Lib', 'site-packages'",
            "launcher_sha256",
            "dependency_site_content_sha256",
            "dependency_site_inventory_sha256",
            "MrieSupplyMaximumDependencyRegularFiles",
            "MrieSupplyMaximumDependencyDirectories",
            "protected_projection_content_sha256",
            "protected_projection_inventory_sha256",
            "ExcludedTopLevelNames @('_base','pyvenv.cfg')",
            "Assert-MrieNonReparsePath",
        ),
        label="protected venv identity capture",
    )
    _assert_tokens(
        compare,
        (
            "launcher_sha256",
            "dependency_site_content_sha256",
            "protected_projection_content_sha256",
            "protected_projection_inventory_sha256",
            "LAUNCHER_OR_DEPENDENCY_SITE_IDENTITY_CHANGED",
        ),
        label="protected venv identity comparison",
    )
    canonical = _powershell_function_body(
        source, "Invoke-MriePhase3dCpythonCanonicalActivation"
    )
    before = canonical.find("Assert-MrieActivationImmediatePreMutationRecheck")
    publication = canonical.find("Publish-MrieCpythonBaseCreateOnce")
    after = canonical.find("$protectedAfter = Get-MrieActivationProtectedVenvIdentity")
    comparison = canonical.find("Assert-MrieActivationProtectedVenvIdentityUnchanged")
    assert 0 <= before < publication < after < comparison


def test_dependency_tree_has_a_separate_bound_large_enough_for_the_frozen_site() -> None:
    supply = _read_text(SUPPLY_EXECUTOR_PATH)
    activation = _read_text(ACTIVATION_EXECUTOR_PATH)
    _assert_tokens(
        supply,
        (
            "$script:MrieSupplyMaximumRegularFiles = [int64]8400",
            "$script:MrieSupplyMaximumDirectories = [int64]2100",
            "$script:MrieSupplyMaximumDependencyRegularFiles = [int64]20000",
            "$script:MrieSupplyMaximumDependencyDirectories = [int64]10000",
        ),
        label="separate archive and dependency bounds",
    )
    protected = _powershell_function_body(
        activation, "Get-MrieActivationProtectedVenvIdentity"
    )
    assert protected.count("-MaximumRegularFiles") == 2
    assert protected.count("$script:MrieSupplyMaximumDependencyRegularFiles") == 2
    assert "-MaximumDirectories $script:MrieSupplyMaximumDependencyDirectories" in protected


def test_activation_refuses_drift_before_mutation_and_cannot_resupply() -> None:
    source = _read_text(ACTIVATION_EXECUTOR_PATH)
    body = _powershell_function_body(source, "Invoke-MriePhase3dCpythonCanonicalActivation")
    _assert_tokens(
        body,
        (
            "Assert-MrieAcceptedPreactivationCandidate",
            "Assert-MrieActivationPreflight",
            "Assert-MrieExactIdentity",
            "DRIFT_REFUSAL_BEFORE_MUTATION",
            "Publish-MrieCpythonBaseCreateOnce",
        ),
        label="activation preflight",
    )
    _assert_in_order(
        body,
        (
            "Assert-MrieAcceptedPreactivationCandidate",
            "Assert-MrieActivationPreflight",
            "DRIFT_REFUSAL_BEFORE_MUTATION",
            "Publish-MrieCpythonBaseCreateOnce",
        ),
        label="preflight-before-publication",
    )
    for forbidden in (
        "Open-MrieCpythonSourceAdapter",
        "Expand-MrieCpythonArchiveBounded",
        "Invoke-WebRequest",
        "PREACTIVATION_SUPPLY",
        "python.exe",
    ):
        assert forbidden not in body


def test_activation_rebinds_every_input_immediately_before_first_delta() -> None:
    source = _read_text(ACTIVATION_EXECUTOR_PATH)
    recheck = _powershell_function_body(
        source, "Assert-MrieActivationImmediatePreMutationRecheck"
    )
    _assert_tokens(
        recheck,
        (
            "Assert-MrieAcceptedPreactivationCandidate",
            "Assert-MrieActivationPreflight",
            "freshAccepted.binding.content_sha256",
            "freshAccepted.supply_terminal_identity.sha256",
            "IMMEDIATE_PRE_MUTATION_DRIFT_REFUSAL",
        ),
        label="immediate pre-mutation full rebind",
    )
    canonical = _powershell_function_body(
        source, "Invoke-MriePhase3dCpythonCanonicalActivation"
    )
    immediate = canonical.find("Assert-MrieActivationImmediatePreMutationRecheck")
    admission_one = canonical.find(
        'Assert-MrieActivationMutationAdmission -Context $Context -Stage "CANONICAL_DELTA1"'
    )
    publication = canonical.find("Publish-MrieCpythonBaseCreateOnce")
    admission_two = canonical.find(
        'Assert-MrieActivationMutationAdmission -Context $Context -Stage "CANONICAL_DELTA2"'
    )
    replacement = canonical.find("Replace-MriePyvenvConfigAtomic")
    assert 0 <= immediate < admission_one < publication < admission_two < replacement


def test_every_activation_delta_requires_the_recovery_admission_floor() -> None:
    source = _read_text(ACTIVATION_EXECUTOR_PATH)
    budget = _powershell_function_body(
        source, "Assert-MrieActivationMutationAdmissionBudget"
    )
    _assert_tokens(
        budget,
        (
            "$script:MrieSupplyRecoveryDeadlineElapsedMilliseconds",
            "$script:MrieSupplyActiveStopwatch.ElapsedMilliseconds",
            "$script:MrieSupplyMutationAdmissionFloorMilliseconds",
            "MUTATION_ADMISSION_FLOOR_REFUSED_",
        ),
        label="activation mutation admission floor",
    )
    assert budget.find("MrieSupplyRecoveryDeadlineElapsedMilliseconds") < budget.find(
        "MrieSupplyMutationAdmissionFloorMilliseconds"
    )

    canonical = _powershell_function_body(
        source, "Invoke-MriePhase3dCpythonCanonicalActivation"
    )
    _assert_tokens(
        canonical,
        (
            'Assert-MrieActivationMutationAdmission -Context $Context -Stage "CANONICAL_DELTA1"',
            'Assert-MrieActivationMutationAdmission -Context $Context -Stage "CANONICAL_DELTA2"',
            "Get-MrieSupplyRecoveryDeadlineElapsedMilliseconds",
        ),
        label="canonical activation mutation admission",
    )
    disposable = _powershell_function_body(
        source, "Invoke-MriePhase3dCpythonDisposableActivationProof"
    )
    _assert_tokens(
        disposable,
        (
            "recovery_deadline_elapsed_milliseconds",
        ),
        label="disposable activation mutation admission",
    )
    scenario = _powershell_function_body(
        source, "Invoke-MrieDisposableActivationScenario"
    )
    _assert_tokens(
        scenario,
        (
            "Assert-MrieActivationMutationAdmissionBudget -Stage "
            '("DISPOSABLE_" + $Scenario + "_DELTA1")',
            "Assert-MrieActivationMutationAdmissionBudget -Stage "
            '("DISPOSABLE_" + $Scenario + "_DELTA2")',
        ),
        label="disposable activation mutation admission",
    )


def test_activation_recovery_uses_observed_state_and_final_readback() -> None:
    source = _read_text(ACTIVATION_EXECUTOR_PATH)
    observed = _powershell_function_body(source, "Get-MrieActivationMutationState")
    _assert_tokens(
        observed,
        (
            "[IO.Directory]::Exists",
            "[IO.File]::Exists",
            "canonical_base_exists",
            "candidate_base_exists",
            "backup_exists",
            "replacement_exists",
            "canonical_config_sha256",
        ),
        label="observed activation mutation state",
    )
    canonical = _powershell_function_body(
        source, "Invoke-MriePhase3dCpythonCanonicalActivation"
    )
    catch_start = canonical.rfind("\n    catch {")
    assert catch_start >= 0
    recovery = canonical[catch_start:]
    _assert_tokens(
        recovery,
        (
            "Get-MrieActivationDurableCommitResult",
            "Get-MrieSupplyRecoveryDeadlineElapsedMilliseconds",
            "Invoke-MrieActivationRollbackToOriginal",
            "in-process-recovery-evidence.json",
            "ROLLBACK_OR_QUARANTINE_FINAL_READBACK_UNCERTAIN",
            "stale-uncommitted-activation-terminal.json",
            "Publish-MrieActivationFailureTerminalPreservingPrimary",
            "FAIL_CLOSED",
            "throw $primary",
        ),
        label="activation crash-window recovery",
    )
    assert "$basePublished" not in recovery
    assert "$configReplaced" not in recovery
    commit_index = recovery.find("Get-MrieActivationDurableCommitResult")
    recovery_index = recovery.find("Invoke-MrieActivationRollbackToOriginal")
    stale_index = recovery.find("stale-uncommitted-activation-terminal.json")
    failure_index = recovery.find("Publish-MrieActivationFailureTerminalPreservingPrimary")
    assert 0 <= commit_index < recovery_index < stale_index < failure_index


def test_activation_mutation_intent_is_durable_before_either_delta() -> None:
    source = _read_text(ACTIVATION_EXECUTOR_PATH)
    journal = _powershell_function_body(
        source, "New-MrieActivationNormalIntentJournal"
    )
    _assert_tokens(
        journal,
        (
            "Read-MrieSupplyBoundedFileBytes",
            "PYVENV_BEFORE_IMAGE_READBACK_HASH_MISMATCH",
            "pyvenv.cfg.before-image",
            "source-candidate-inventory-before.json",
            "protected-venv-inventory-before.json",
            "activation-mutation-journal.json",
            "before_pyvenv_cfg_restorable_metadata",
            "protected_venv_before_evidence_identity",
            "source_candidate_identity",
            "code_identities",
            "crash_window_state_machine",
            "recovery_recipe",
            "PRE_MUTATION_INTENT_DURABLE",
            "Write-MrieActivationEvidenceRecord",
        ),
        label="durable activation mutation intent",
    )
    canonical = _powershell_function_body(
        source, "Invoke-MriePhase3dCpythonCanonicalActivation"
    )
    journal_index = canonical.find("New-MrieActivationNormalIntentJournal")
    journal_recheck = canonical.find(
        "Assert-MrieActivationImmediatePreMutationRecheck", journal_index + 1
    )
    admission_one = canonical.find(
        'Assert-MrieActivationMutationAdmission -Context $Context -Stage "CANONICAL_DELTA1"'
    )
    publication = canonical.find("Publish-MrieCpythonBaseCreateOnce")
    admission_two = canonical.find(
        'Assert-MrieActivationMutationAdmission -Context $Context -Stage "CANONICAL_DELTA2"'
    )
    replacement = canonical.find("Replace-MriePyvenvConfigAtomic")
    assert (
        0
        <= journal_index
        < journal_recheck
        < admission_one
        < publication
        < admission_two
        < replacement
    )


def test_recovery_only_plan_is_chained_bounded_and_cannot_run_normal_deltas() -> None:
    source = _read_text(ACTIVATION_EXECUTOR_PATH)
    validator = _powershell_function_body(source, "Assert-MrieRecoveryActivationPlan")
    _assert_tokens(
        validator,
        (
            "Get-MrieRecoveryActivationPlanKeys",
            "RECOVERY_ONLY_RECONCILIATION",
            "CANONICAL_ROLLBACK_AND_QUARANTINE",
            "recovery_chain_depth -lt 1",
            "recovery_chain_depth -gt 64",
            "ACTIVATION_RECOVERY_REQUIRES_NEW_ACTION_ROOT",
            "ACTIVATION_RECOVERY_CURRENT_CODE_IDENTITY_MISMATCH",
            "ACTIVATION_RECOVERY_ORIGIN_NAMESPACE_MISMATCH",
            "PRE_MUTATION_INTENT_DURABLE",
            "NORMAL_ACTIVATION_MUTATION_JOURNAL",
            "RECOVERY_ONLY_MUTATION_JOURNAL",
            "RECOVERY_INTENT_DURABLE",
            "$predecessorBound.record.activation_operation -cne "
            "'RECOVERY_ONLY_RECONCILIATION'",
            "$predecessorBound.record.action_id -cne "
            "$Plan.recovery_predecessor_action_id",
            "[int64]$predecessorBound.record.attempt_count -ne "
            "[int64]$Plan.recovery_predecessor_attempt_count",
            "$predecessorBound.record.origin_plan_identity.sha256 -cne "
            "$Plan.recovery_origin_plan_sha256",
            "ACTIVATION_RECOVERY_PREDECESSOR_SEMANTIC_MISMATCH",
            "recovery_origin_terminal_disposition",
            "recovery_predecessor_terminal_disposition",
            "recovery_retained_candidate_path",
            "recovery_retained_candidate_sha256",
            "Get-MrieActivationRecoveryTerminalObservation",
            "Move-MrieActivationRetainedCandidateToRecoveryQuarantine",
            "RECOVERY_OF_DURABLE_ACTIVATION_COMMIT_PROHIBITED",
        ),
        label="bounded recovery-only plan chain",
    )
    recovery = _powershell_function_body(
        source, "Invoke-MriePhase3dCpythonRecoveryOnlyActivation"
    )
    _assert_tokens(
        recovery,
        (
            "Assert-MrieSupplyEntryClockEvidenceBinding",
            "activation-recovery-journal.json",
            "RECOVERY_ONLY_RECONCILIATION",
            "canonical_delta_count = [int64]0",
            "RECOVERY_INTENT_DURABLE",
            "Write-MrieActivationEvidenceRecord",
            "Invoke-MrieActivationRollbackToOriginal",
            "CANONICAL_ACTIVATION_RECOVERY_ROLLBACK_CANDIDATE",
            "recovery_only_no_normal_delta = $true",
            "durable_recovery_rollback = $true",
            "Get-MrieActivationDurableRecoveryResult",
            "durable_activation_commit = $false",
            "durable_recovery_rollback = $false",
            "entry_clock_acceptance = $entryClockEvidence.acceptance_identity",
            "entry_clock_marker = $entryClockEvidence.marker_identity",
            "failure_code = Get-MrieActivationFaultCode -ErrorRecord $primary",
            "status = 'FAIL_CLOSED'",
        ),
        label="recovery-only durable intent and terminal",
    )
    clock_index = recovery.find("Assert-MrieSupplyEntryClockEvidenceBinding")
    plan_index = recovery.find("Assert-MrieRecoveryActivationPlan", clock_index)
    intent_index = recovery.find("Write-MrieActivationEvidenceRecord", plan_index)
    rollback_index = recovery.find("Invoke-MrieActivationRollbackToOriginal")
    assert 0 <= clock_index < plan_index < intent_index < rollback_index
    assert "Publish-MrieCpythonBaseCreateOnce" not in recovery
    assert "Replace-MriePyvenvConfigAtomic" not in recovery

    terminal_observation = _powershell_function_body(
        source, "Get-MrieActivationRecoveryTerminalObservation"
    )
    _assert_tokens(
        terminal_observation,
        (
            "ABSENT",
            "PRESENT_NONCOMMIT_RETAINED",
            "RECOVERY_TERMINAL_ABSENCE_PLAN_BINDING_MISMATCH",
            "RECOVERY_TERMINAL_PRESENCE_PLAN_BINDING_MISMATCH",
            "RECOVERY_TERMINAL_PRESENT_IDENTITY_DRIFT",
            "NOT_A_VALID_DURABLE_COMMIT",
            "RECOVERY_OF_DURABLE_ACTIVATION_COMMIT_PROHIBITED",
            "RECOVERY_AFTER_DURABLE_RECOVERY_COMMIT_PROHIBITED",
            "RETAINED_AT_EXACT_PREDECESSOR_PATH__NOT_OVERWRITTEN",
        ),
        label="exact predecessor terminal observation",
    )
    carry = _powershell_function_body(
        source, "Move-MrieActivationRetainedCandidateToRecoveryQuarantine"
    )
    _assert_tokens(
        carry,
        (
            "RECOVERY_RETAINED_CANDIDATE_CARRY_SOURCE_ABSENT",
            "RECOVERY_RETAINED_CANDIDATE_CARRY_DESTINATION_COLLISION",
            "RECOVERY_RETAINED_CANDIDATE_CARRY_SOURCE_DRIFT",
            "[IO.Directory]::Move($SourcePath, $DestinationPath)",
            "RECOVERY_RETAINED_CANDIDATE_CARRY_READBACK_DRIFT",
            "ATOMIC_DIRECTORY_MOVE_TO_CURRENT_RECOVERY_QUARANTINE",
        ),
        label="retained candidate carry-forward",
    )

    durable = _powershell_function_body(
        source, "Get-MrieActivationDurableRecoveryResult"
    )
    _assert_tokens(
        durable,
        (
            "ACTIVATION_RECOVERY_COMMIT_TERMINAL_READBACK",
            "$script:MrieActivationTerminalSchema",
            "CANONICAL_ACTIVATION_RECOVERY_ROLLBACK_CANDIDATE",
            "RECOVERY_ONLY_RECONCILIATION",
            "$record.action_id -cne $Context.action_id",
            "[int64]$record.attempt_count -ne [int64]$Context.attempt_count",
            "$record.durable_activation_commit -ne $false",
            "$record.durable_recovery_rollback -ne $true",
            "[int64]$record.canonical_delta_count -ne 0",
            "CANDIDATE_RUNTIME_EXECUTION_PROHIBITED",
            "terminal_sha256 = Get-MrieSupplySha256 -Bytes $bytes",
        ),
        label="durable recovery terminal final readback",
    )
    terminal_write = recovery.find("Write-MrieActivationTerminal")
    success_return = recovery.find("return [ordered]@{", terminal_write)
    catch_start = recovery.find("catch {", success_return)
    durable_reconcile = recovery.find("Get-MrieActivationDurableRecoveryResult", catch_start)
    failure_terminal = recovery.find(
        "Publish-MrieActivationFailureTerminalPreservingPrimary", catch_start
    )
    assert 0 <= terminal_write < success_return < catch_start
    assert catch_start < durable_reconcile < failure_terminal

    public = _powershell_function_body(
        source, "Invoke-MrieCpythonTrustAnchorActivation"
    )
    _assert_tokens(
        public,
        (
            "NORMAL_ACTIVATION",
            "Invoke-MriePhase3dCpythonCanonicalActivation",
            "RECOVERY_ONLY_RECONCILIATION",
            "Invoke-MriePhase3dCpythonRecoveryOnlyActivation",
            "ACTIVATION_OPERATION_REFUSED",
        ),
        label="activation operation dispatch",
    )


def test_activation_outer_catch_never_invents_zero_mutation_state() -> None:
    source = _read_text(ACTIVATION_EXECUTOR_PATH)
    outer = _powershell_function_body(
        source, "Invoke-MrieCpythonTrustAnchorActivation"
    )
    _assert_tokens(
        outer,
        (
            "Get-MrieActivationDurableCommitResult",
            "PREFLIGHT_PREPARATION_OR_RECOVERY_REFUSAL",
            "ACTUAL_STATE_MUST_BE_RECONCILED",
            "NO_ZERO_MUTATION_CLAIM",
            "Publish-MrieActivationFailureTerminalPreservingPrimary",
            "throw $primary",
        ),
        label="activation outer failure disposition",
    )
    assert "ZERO_CANONICAL_MUTATION_EXPECTED" not in outer


@pytest.mark.parametrize(
    "path_text",
    (
        r"..\escape",
        r"C:\outside",
        r"\\server\share\archive.zip",
        "name:stream",
        "trailing. ",
        "CON",
        "aux.txt",
        "CONIN$",
        "conout$.txt",
        "CLOCK$.device",
        "a//b",
        "a/./b",
        "a/../b",
        "\x00bad",
    ),
)
def test_counterfactual_member_paths_are_not_canonical(path_text: str) -> None:
    normalized = path_text.replace("\\", "/")
    pure = PurePosixPath(normalized)
    parts = pure.parts
    reserved = {
        "CON",
        "PRN",
        "AUX",
        "NUL",
        "CLOCK$",
        "CONIN$",
        "CONOUT$",
        *(f"COM{index}" for index in range(1, 10)),
        *(f"LPT{index}" for index in range(1, 10)),
    }
    unsafe = (
        PureWindowsPath(path_text).is_absolute()
        or normalized.startswith("/")
        or any(part in {"", ".", ".."} for part in normalized.split("/"))
        or any(":" in part for part in parts)
        or any(part.endswith((".", " ")) for part in parts)
        or any(part.split(".", 1)[0].upper() in reserved for part in parts)
        or any(ord(character) < 32 for character in path_text)
    )
    assert unsafe


def test_exact_integer_contract_rejects_json_float_lexemes() -> None:
    exact = b'{"attempt_count":92,"byte_count":1,"schema_version":"test"}\n'
    float_form = b'{"attempt_count":92.0,"byte_count":1,"schema_version":"test"}\n'
    exponent_form = b'{"attempt_count":9.2e1,"byte_count":1,"schema_version":"test"}\n'
    assert _json_number_lexemes(exact) == ("92", "1")
    for payload in (float_form, exponent_form):
        assert any(
            not re.fullmatch(r"-?(?:0|[1-9][0-9]*)", item)
            for item in _json_number_lexemes(payload)
        )
        assert json.loads(payload)["attempt_count"] == 92

    combined = "\n".join(
        (
            _read_text(TRANSPORT_PATH),
            _read_text(ENTRYPOINT_PATH),
            _read_text(SUPPLY_EXECUTOR_PATH),
            _read_text(ACTIVATION_EXECUTOR_PATH),
        )
    )
    _assert_tokens(
        combined,
        (
            "ConvertFrom-MrieCanonicalJson",
            "Assert-MrieExactInteger",
            "NONCANONICAL_NUMBER_LEXEME",
            "canonicalPlanBytes",
            "PLAN_NOT_CANONICAL",
        ),
        label="exact integer and canonical JSON contract",
    )
    integer_helper = _powershell_function_body(
        _read_text(SUPPLY_EXECUTOR_PATH), "Test-MrieSupplyExactInteger"
    )
    for refused_type in ("[single]", "[double]", "[decimal]"):
        assert refused_type not in integer_helper.casefold()
    assert "parsedPlan?.attempt_count" in _read_text(TRANSPORT_PATH)


def test_canonical_json_contract_is_utf8_lf_sorted_and_bounded() -> None:
    transport = _read_text(TRANSPORT_PATH)
    entrypoint = _read_text(ENTRYPOINT_PATH)
    supply = _read_text(SUPPLY_EXECUTOR_PATH)
    combined = "\n".join(
        (supply, _read_text(ACTIVATION_EXECUTOR_PATH))
    )
    _assert_tokens(
        combined,
        (
            "ConvertTo-MrieCanonicalJsonBytes",
            "UTF8Encoding",
            "InvariantCulture",
            "Ordinal",
            "MaximumBytes",
            "allow_nan=false",
            "final LF",
            "duplicate key",
        ),
        label="canonical JSON",
    )
    assert "ConvertTo-Json" not in combined
    assert re.search(r"(?i)(sorted|sort).{0,100}(ordinal|key)", combined)
    assert re.search(r"(?i)(nan|infinity).{0,120}(refus|fault|invalid)", combined)

    powershell_string = _powershell_function_body(
        supply, "ConvertTo-MrieSupplyJsonString"
    )
    _assert_tokens(
        powershell_string,
        (
            "ToCharArray()",
            "$code -lt 32 -or $code -gt 126",
            "$builder.Append('\\u')",
            'ToString("x4", [Globalization.CultureInfo]::InvariantCulture)',
        ),
        label="PowerShell ASCII-only UTF-16 canonical string encoding",
    )
    entrypoint_string = _powershell_function_body(
        entrypoint, "ConvertTo-CanonicalJsonString"
    )
    _assert_tokens(
        entrypoint_string,
        (
            "$Depth -gt 32",
            "CANONICAL_JSON_DEPTH_LIMIT",
            "$Value.ToCharArray()",
            "$Code -lt 32 -or $Code -gt 126",
            "('\\u{0:x4}' -f $Code)",
            "$IntegerValue -lt -9007199254740991L",
            "$IntegerValue -gt 9007199254740991L",
            "CANONICAL_JSON_INTEGER_RANGE_REFUSED",
            "StringComparer]::Ordinal",
        ),
        label="entrypoint canonical codec parity",
    )
    exact_integer = _powershell_function_body(supply, "Test-MrieSupplyExactInteger")
    _assert_tokens(
        exact_integer,
        (
            "$integer -ge -9007199254740991",
            "$integer -le 9007199254740991",
        ),
        label="supply serializer safe-integer range",
    )
    canonical_parser = _powershell_function_body(
        supply, "Read-MrieCanonicalJsonValue"
    )
    _assert_tokens(
        canonical_parser,
        (
            "$Depth -gt 32",
            "$integer -lt -9007199254740991",
            "$integer -gt 9007199254740991",
            "CANONICAL_JSON_SAFE_INTEGER_RANGE_REFUSED",
        ),
        label="supply parser depth and safe-integer range",
    )
    _assert_tokens(
        transport,
        (
            "if (depth > 32)",
            "CANONICAL_JSON_DEPTH_LIMIT",
            "value.charCodeAt(index)",
            "codeUnit < 32 || codeUnit > 126",
            'codeUnit.toString(16).padStart(4, "0")',
            "Object.keys(value).sort()",
            "Number.isSafeInteger(value)",
        ),
        label="transport ASCII-only UTF-16 canonical string encoding",
    )


def test_executor_evidence_reads_are_bounded_and_never_read_all_bytes() -> None:
    combined = "\n".join(
        (_read_text(SUPPLY_EXECUTOR_PATH), _read_text(ACTIVATION_EXECUTOR_PATH))
    )
    assert "[IO.File]::ReadAllBytes" not in combined
    _assert_tokens(
        combined,
        (
            "Read-MrieSupplyBoundedFileBytes",
            "MaximumBytes",
            "DeadlineUtcTicks",
        ),
        label="bounded executor evidence reads",
    )


def test_path_contract_is_absolute_bounded_non_reparse_and_in_root() -> None:
    combined = "\n".join(
        (
            _read_text(ENTRYPOINT_PATH),
            _read_text(SUPPLY_EXECUTOR_PATH),
            _read_text(ACTIVATION_EXECUTOR_PATH),
        )
    )
    _assert_tokens(
        combined,
        (
            PROJECT_ROOT_WINDOWS,
            "Get-NormalizedInRootPath",
            "Assert-ExistingDirectPath",
            "Get-MrieCanonicalPath",
            "Assert-MrieExactProjectDescendant",
            "Assert-MrieNonReparsePath",
            "MaximumPathCharacters",
            "FileId",
            "VolumeSerialNumber",
            "link_count",
            "NOT_AVAILABLE_WITHOUT_PROHIBITED_DYNAMIC_NATIVE_BINDING",
            "NOT_SEALED__DRIFT_DETECTION_ONLY",
        ),
        label="path and identity contract",
    )
    _assert_tokens(
        combined,
        ("PATH_TEXT_REFUSED", "PATH_OUTSIDE_PROJECT_ROOT", "REPARSE_PATH_REFUSED"),
        label="path refusal surface",
    )
    assert "same_account_concurrent_mutation_protection" in combined
    assert "$false" in combined
    full_path = _powershell_function_body(
        _read_text(SUPPLY_EXECUTOR_PATH), "Get-MrieSupplyFullPath"
    )
    assert "$LiteralPath.Substring(2).IndexOf(':') -ge 0" in full_path


def test_fixture_is_canonical_classic_zip32_with_deterministic_members() -> None:
    encoded, archive = _decode_fixture()
    assert len(archive) <= MAX_ARCHIVE_BYTES
    assert _sha256(encoded) == FIXTURE_FILE_SHA256
    assert _sha256(archive) == FIXTURE_ARCHIVE_SHA256
    assert archive.startswith(b"PK\x03\x04")
    assert archive.rfind(b"PK\x05\x06") >= 0
    assert b"PK\x06\x06" not in archive
    assert b"PK\x06\x07" not in archive
    assert b"PK\x07\x08" not in archive

    with zipfile.ZipFile(io.BytesIO(archive), mode="r", allowZip64=False) as package:
        entries = package.infolist()
        assert package.testzip() is None
        assert entries
        assert len(entries) <= MAX_REGULAR_FILES + MAX_DIRECTORIES
        names = [entry.filename for entry in entries]
        assert names == [
            "python.exe",
            "python312._pth",
            "python312.dll",
            "python312.zip",
        ]
        assert names == sorted(names, key=lambda value: value.encode("utf-8"))
        assert len(names) == len(set(names))
        assert "python312._pth" in names
        assert all(not entry.flag_bits & 0x1 for entry in entries)
        assert all(not entry.flag_bits & 0x8 for entry in entries)
        assert all(entry.extract_version < 45 for entry in entries)
        assert all(entry.date_time == (1980, 1, 1, 0, 0, 0) for entry in entries)
        assert sum(entry.file_size for entry in entries) <= MAX_EXPANDED_BYTES
        payloads: dict[str, bytes] = {}
        for entry in entries:
            assert entry.filename.encode("utf-8").decode("utf-8") == entry.filename
            assert not entry.filename.startswith(("/", "\\"))
            assert ".." not in PurePosixPath(entry.filename).parts
            with package.open(entry, mode="r") as member:
                payload = member.read()
            assert len(payload) == entry.file_size
            assert _sha256(payload)
            payloads[entry.filename] = payload

    with zipfile.ZipFile(
        io.BytesIO(payloads["python312.zip"]), mode="r", allowZip64=False
    ) as nested:
        nested_entries = nested.infolist()
        assert nested.testzip() is None
        assert [entry.filename for entry in nested_entries] == [
            "encodings/__init__.py"
        ]
        assert nested_entries[0].date_time == (1980, 1, 1, 0, 0, 0)
        assert not nested_entries[0].flag_bits & 0x9


def test_fixture_central_directory_and_local_headers_reconcile() -> None:
    _, archive = _decode_fixture()
    eocd = archive.rfind(b"PK\x05\x06")
    assert eocd >= 0
    assert len(archive) - eocd >= 22
    (
        signature,
        disk_number,
        central_disk,
        entries_on_disk,
        entries_total,
        central_size,
        central_offset,
        comment_length,
    ) = struct.unpack_from("<IHHHHIIH", archive, eocd)
    assert signature == 0x06054B50
    assert disk_number == central_disk == 0
    assert entries_on_disk == entries_total
    assert central_offset + central_size == eocd
    assert eocd + 22 + comment_length == len(archive)

    cursor = central_offset
    observed = 0
    while cursor < eocd:
        assert struct.unpack_from("<I", archive, cursor)[0] == 0x02014B50
        name_length, extra_length, comment_size = struct.unpack_from("<HHH", archive, cursor + 28)
        local_offset = struct.unpack_from("<I", archive, cursor + 42)[0]
        assert local_offset < central_offset
        assert struct.unpack_from("<I", archive, local_offset)[0] == 0x04034B50
        local_name_length, local_extra_length = struct.unpack_from(
            "<HH", archive, local_offset + 26
        )
        central_name = archive[cursor + 46 : cursor + 46 + name_length]
        local_name = archive[
            local_offset + 30 : local_offset + 30 + local_name_length
        ]
        assert central_name == local_name
        assert extra_length == local_extra_length == 0
        observed += 1
        cursor += 46 + name_length + extra_length + comment_size
    assert cursor == eocd
    assert observed == entries_total


def test_static_forbidden_surfaces_are_absent() -> None:
    transport = _read_text(TRANSPORT_PATH)
    powershell = "\n".join(
        (
            _read_text(ENTRYPOINT_PATH),
            _read_text(SUPPLY_EXECUTOR_PATH),
            _read_text(ACTIVATION_EXECUTOR_PATH),
        )
    )
    for forbidden in (
        "Set-ExecutionPolicy",
        "-EncodedCommand",
        "Invoke-Expression",
        "Invoke-Command",
        "Start-Job",
        "Start-Process",
        "Register-ObjectEvent",
        "New-PSSession",
        "Enter-PSSession",
        "Invoke-WmiMethod",
        "Get-WmiObject",
        "Get-CimInstance",
        "New-Object -ComObject",
        "HKLM:",
        "HKCU:",
        "Registry::",
        "Add-Type",
        "Import-Module",
        "Install-Module",
        "Install-Package",
    ):
        assert forbidden not in powershell
    for forbidden in (
        "node:worker_threads",
        "node:cluster",
        "node:vm",
        "node:net",
        "node:http",
        "node:https",
        "node:dns",
        "node:dgram",
        "eval(",
        "new Function",
        "shell: true",
        "process.env",
    ):
        assert forbidden not in transport
    assert not re.search(r"(?im)^\s*(?:Get-ChildItem|dir|ls)\s+[A-Za-z]:\\", powershell)


def test_no_success_claim_can_precede_terminal_readback() -> None:
    supply = _powershell_function_body(
        _read_text(SUPPLY_EXECUTOR_PATH), "Invoke-MrieCpythonSharedSupplyPipeline"
    )
    supply_terminal = supply.find("Write-MrieCpythonSupplyTerminal")
    supply_commit = supply.find("$terminalCommitted = $true")
    supply_return = supply.find("return [ordered]@{")
    assert 0 <= supply_terminal < supply_commit < supply_return

    activation = _powershell_function_body(
        _read_text(ACTIVATION_EXECUTOR_PATH),
        "Invoke-MriePhase3dCpythonCanonicalActivation",
    )
    activation_terminal = activation.find("Write-MrieActivationTerminal")
    activation_return = activation.find("return [ordered]@{")
    assert 0 <= activation_terminal < activation_return
    for token in ("PASS", "SUCCESS", "COMPLETED"):
        assert token not in supply[:supply_terminal]
        assert token not in activation[:activation_terminal]


def test_dormant_tests_never_launch_or_import_implementation() -> None:
    own_source = _read_text(Path(__file__))
    assert not re.search(
        r"(?m)^\s*(?:from|import)\s+(?:subprocess|runpy|importlib|os)\b",
        own_source,
    )
    assert not re.search(
        r"\b(?:subprocess\.(?:run|Popen|call)|os\.system|runpy\.|importlib\.)",
        own_source,
    )
