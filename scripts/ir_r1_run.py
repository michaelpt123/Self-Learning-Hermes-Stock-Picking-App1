"""Isolated, source-only launcher for the future one-shot IR-R1 live action.

This file is executed directly by the reviewed PowerShell command.  It imports
only the standard library until it has verified the committed MRIE source tree,
rejected importable extension shadows, and installed an exact in-memory source
finder for every ``mrie`` module.
"""

from __future__ import annotations

import ctypes
import ctypes.wintypes
import hashlib
import importlib.abc
import importlib.machinery
import importlib.util
import json
import math
import os
import re
import stat
import subprocess
import sys
from collections.abc import Callable, Mapping, Sequence
from contextlib import suppress
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from pathlib import Path, PurePosixPath
from types import CodeType, MappingProxyType, ModuleType
from typing import Any, Final, NoReturn, cast

EXPECTED_ROOT: Final[Path] = Path(r"C:\Projects\Market Rotation Intelligence Engine")
LAUNCHER_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath("scripts/ir_r1_run.py")
CONTROLLER_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath("scripts/ir_r1_controller.ps1")
AUTHORITY_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath(
    "docs/manifests/ir_r1_runtime_authority.json"
)
REVIEW_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath(
    "docs/manifests/ir_r1_independent_review.json"
)
USER_AUTHORIZATION_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath(
    "docs/manifests/ir_r1_user_authorization.json"
)
CURRENT_PHASE_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath("docs/CURRENT_PHASE.md")
GIT_EXECUTABLE: Final[Path] = Path(r"C:\Program Files\Git\cmd\git.exe")
SOURCE_ONLY_SCHEMA_VERSION: Final[str] = "mrie.ir_r1_source_only_runtime.v2"
DEPENDENCY_RUNTIME_SCHEMA_VERSION: Final[str] = "mrie.ir_r1_dependency_runtime.v1"
PYTHON_RUNTIME_SCHEMA_VERSION: Final[str] = "mrie.ir_r1_python_runtime.v1"
PYTHON_EXECUTABLE_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath(".venv/Scripts/python.exe")
PYVENV_CONFIG_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath(".venv/pyvenv.cfg")
SITE_PACKAGES_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath(".venv/Lib/site-packages")
VENV_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath(".venv")
_REPARSE_ATTRIBUTE: Final[int] = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
_IMPORTABLE_EXTENSION_SUFFIXES: Final[tuple[str, ...]] = tuple(
    suffix.casefold() for suffix in importlib.machinery.EXTENSION_SUFFIXES
)
_BYTECODE_SUFFIXES: Final[tuple[str, ...]] = tuple(
    {*(suffix.casefold() for suffix in importlib.machinery.BYTECODE_SUFFIXES), ".pyo"}
)
_SHA256_HEX: Final[frozenset[str]] = frozenset("0123456789ABCDEF")
_COMMIT_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[a-f0-9]{40}$")
_RUN_ID_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_ACTIVE_CHECKPOINT_PREFIX: Final[str] = "**Active checkpoint:**"
_ACTIVE_CHECKPOINT_LINE_PATTERN: Final[re.Pattern[str]] = re.compile(
    r"^\*\*Active checkpoint:\*\*[ \t]+`(?P<identity>[^`\r\n]+)`\.(?:[ \t].*)?$"
)
_ACTIVE_IR_R1_CHECKPOINT_IDENTITY: Final[str] = (
    "IR-R1 — Governed Incremental Refresh Live Retrieval"
)
_CURRENT_PHASE_BYTES_LIMIT: Final[int] = 256 * 1024
_CORE_SYMBOLS: Final[tuple[str, ...]] = (
    "XLK",
    "XLF",
    "XLI",
    "XLE",
    "XLV",
    "XLY",
    "XLP",
    "XLU",
    "XLB",
    "XLRE",
    "XLC",
    "SPY",
    "QQQ",
    "IWM",
    "GDX",
    "GLD",
    "TLT",
    "HYG",
    "UUP",
)
_AUTHORITY_KEYS: Final[frozenset[str]] = frozenset(
    {
        "schema_version",
        "checkpoint_id",
        "state",
        "action_count",
        "accepted_design_commit",
        "implementation_commit",
        "implementation_surface_sha256",
        "current_phase_sha256",
        "clean_worktree_required",
        "execution_scope_sha256",
        "authorization_record_path",
        "independent_review_record_path",
        "authorization_record_sha256",
        "independent_review_record_sha256",
        "command_identity",
        "launcher_relative_path",
        "launcher_sha256",
        "source_import_policy",
        "dependency_runtime_schema_version",
        "python_executable_sha256",
        "dependency_runtime_inventory_sha256",
        "python_runtime_identity_sha256",
        "configuration_fingerprint",
        "dependency_lock_sha256",
        "run_id",
        "snapshot_id",
        "quality_manifest_id",
        "plan_sha256",
        "mode",
        "destination",
        "inventory_destination",
        "provider_id",
        "client_library",
        "client_version",
        "source_mapping_version",
        "source_schema_version",
        "history_basis",
        "licensing_status",
        "universe_version_id",
        "universe_sha256",
        "ordered_symbols",
        "first_session",
        "cutoff",
        "request_end",
        "xnys_session_count",
        "allowed_hosts",
        "allowed_path_prefixes",
        "logical_request_count",
        "max_adapter_attempts_per_symbol",
        "max_adapter_attempts_total",
        "max_http_egresses_total",
        "authority_consumption_hook",
        "read_timeout_seconds",
        "max_response_bytes",
        "max_requests_per_minute",
        "retry_policy",
        "disk_cache_policy",
        "parent_snapshot_id",
        "parent_snapshot_manifest_sha256",
        "parent_inventory_id",
        "parent_inventory_aggregate_sha256",
        "request_manifest_ids",
        "authorized_at",
    }
)
_REVIEW_KEYS: Final[frozenset[str]] = frozenset(
    {
        "schema_version",
        "checkpoint_id",
        "review_type",
        "decision",
        "accepted_design_commit",
        "implementation_commit",
        "implementation_surface_sha256",
        "execution_scope_sha256",
        "complete_gate",
        "fixture_rehearsal",
        "p1_findings",
        "p2_findings",
        "p3_findings",
        "reviewed_at",
    }
)
_USER_AUTHORIZATION_KEYS: Final[frozenset[str]] = frozenset(
    {
        "schema_version",
        "checkpoint_id",
        "decision",
        "state",
        "action_count",
        "execution_scope_sha256",
        "authority_consumption_hook",
        "authorized_at",
    }
)
_POST_IMPLEMENTATION_RUNTIME_RECORD_PATHS: Final[frozenset[str]] = frozenset(
    {
        str(AUTHORITY_RELATIVE_PATH),
        str(REVIEW_RELATIVE_PATH),
        str(USER_AUTHORIZATION_RELATIVE_PATH),
    }
)
_MUTABLE_GOVERNANCE_PATHS: Final[frozenset[str]] = frozenset(
    {
        "AGENTS.md",
        "docs/CURRENT_PHASE.md",
        "docs/PROJECT_MEMORY.md",
        "docs/timeline/PROJECT_TIMELINE.md",
        *_POST_IMPLEMENTATION_RUNTIME_RECORD_PATHS,
    }
)
_GIT_HOST_ENVIRONMENT_ALLOWLIST: Final[tuple[str, ...]] = (
    "COMSPEC",
    "PATH",
    "PATHEXT",
    "SYSTEMROOT",
    "TEMP",
    "TMP",
    "WINDIR",
)
_GIT_FIXED_ENVIRONMENT: Final[Mapping[str, str]] = MappingProxyType(
    {
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_SYSTEM": os.devnull,
        "GIT_LITERAL_PATHSPECS": "1",
        "GIT_NO_REPLACE_OBJECTS": "1",
        "GIT_OPTIONAL_LOCKS": "0",
        "GIT_PAGER": "cat",
        "GIT_TERMINAL_PROMPT": "0",
        "LANG": "C",
        "LC_ALL": "C",
    }
)
_GIT_LOCAL_CONFIG_BYTES_LIMIT: Final[int] = 64 * 1024
_GIT_INCLUDE_SECTION_PATTERN: Final[re.Pattern[str]] = re.compile(
    r'(?im)^[ \t]*\[[ \t]*include(?:if)?(?:[ \t]+"[^\r\n]*")?[ \t]*\]'
)
_EXECUTION_SCOPE_FIELDS: Final[tuple[str, ...]] = (
    "checkpoint_id",
    "action_count",
    "current_phase_sha256",
    "command_identity",
    "launcher_relative_path",
    "launcher_sha256",
    "source_import_policy",
    "dependency_runtime_schema_version",
    "python_executable_sha256",
    "dependency_runtime_inventory_sha256",
    "python_runtime_identity_sha256",
    "configuration_fingerprint",
    "run_id",
    "snapshot_id",
    "quality_manifest_id",
    "plan_sha256",
    "mode",
    "destination",
    "inventory_destination",
    "provider_id",
    "client_library",
    "client_version",
    "source_mapping_version",
    "source_schema_version",
    "history_basis",
    "licensing_status",
    "universe_version_id",
    "universe_sha256",
    "ordered_symbols",
    "first_session",
    "cutoff",
    "request_end",
    "xnys_session_count",
    "allowed_hosts",
    "allowed_path_prefixes",
    "logical_request_count",
    "max_adapter_attempts_per_symbol",
    "max_adapter_attempts_total",
    "max_http_egresses_total",
    "authority_consumption_hook",
    "read_timeout_seconds",
    "max_response_bytes",
    "max_requests_per_minute",
    "retry_policy",
    "disk_cache_policy",
    "parent_snapshot_id",
    "parent_snapshot_manifest_sha256",
    "parent_inventory_id",
    "parent_inventory_aggregate_sha256",
    "request_manifest_ids",
)
_AUTHORITY_HOOK: Final[str] = "GovernedYahooSession.request:egress-reservation-before-super.request"
_ACCEPTED_DESIGN_COMMIT: Final[str] = "5d2252f4e6bfe5b84bece5adacf66037b34b914a"
_UNIVERSE_SHA256: Final[str] = "9E0F16DF488EC7122927D73BE21F1176BC1869FA04067B9BF27B842CF2278C0B"
_PARENT_SNAPSHOT_ID: Final[str] = "snapshot-c3b-20260828-20260831t023624z-8bcd4e003943"
_PARENT_SNAPSHOT_SHA256: Final[str] = (
    "4CD1702FD4236B70A29104C7367BD82FF84947630D0D00C32AD97C63AEE61CA1"
)
_PARENT_INVENTORY_ID: Final[str] = (
    "raw-inventory-snapshot-c3b-20260828-20260831t023624z-8bcd4e003943"
)
_PARENT_AGGREGATE_SHA256: Final[str] = (
    "E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B"
)
_HISTORY_START: Final[date] = date(2025, 1, 27)
_BOOTSTRAP_ATTESTATION_SCHEMA: Final[str] = "mrie.ir_r1_bootstrap_attestation.v1"
_BOOTSTRAP_PROFILE_SCHEMA: Final[str] = "mrie.ir_r1_process_start_profile.v1"
_BOOTSTRAP_PROFILE_ENV: Final[str] = "MRIE_IR_R1_BOOTSTRAP_PROFILE_SHA256"
_DIAGNOSTIC_SCOPE_SCHEMA: Final[str] = "mrie.ir_r1_diagnostic_scope.v1"
_DIAGNOSTIC_RECORD_SCHEMA: Final[str] = "mrie.ir_r1_diagnostic.v2"
_DIAGNOSTIC_ROOT_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath(
    "reports/ir-r1-runtime-diagnostics"
)
_DIAGNOSTIC_RECORD_MAX_BYTES: Final[int] = 2_048
_DIAGNOSTIC_DETAIL_MAX_CHARACTERS: Final[int] = 768
_DIAGNOSTIC_SLOT_COUNT: Final[int] = 3
_DIAGNOSTIC_EVENTS: Final[frozenset[str]] = frozenset(
    {"RESERVED", "RUNTIME_ATTESTED", "EXECUTION_ENTERED", "TERMINAL"}
)
_DIAGNOSTIC_STATUSES: Final[frozenset[str]] = frozenset({"STARTED", "PASS", "FAIL"})
_DIAGNOSTIC_STAGES: Final[frozenset[str]] = frozenset(
    {
        "ARGUMENTS_PARSED",
        "BOOTSTRAP_VALIDATION",
        "COMMAND_RECONSTRUCTION",
        "PREDEPENDENCY_GOVERNANCE",
        "SOURCE_RUNTIME_VALIDATION",
        "RUNTIME_AUTHORITY",
        "SETTINGS",
        "SOURCE_PERMIT",
        "EXECUTION_ENTERED",
        "RESULT_RENDER",
    }
)
_DIAGNOSTIC_MARKER_NAMES: Final[frozenset[str]] = frozenset(
    {"reserved", "runtime-attested", "execution-entered", "terminal"}
)
_DIAGNOSTIC_FAILURE_KINDS: Final[frozenset[str]] = frozenset(
    {"CONTROLLED_EXIT", "UNHANDLED_EXCEPTION"}
)
_DIAGNOSTIC_REASONS: Final[frozenset[str]] = frozenset(
    {"NONE"}
    | {f"{stage}_{kind}" for stage in _DIAGNOSTIC_STAGES for kind in _DIAGNOSTIC_FAILURE_KINDS}
)
_IN_MEMORY_BOOTSTRAP: Final[str] = (
    "import hashlib,os,sys;"
    "a=tuple(sys.argv);o=tuple(sys.orig_argv);F=sys.flags;"
    "f=(F.isolated,F.no_site,F.dont_write_bytecode,bool(getattr(F,'safe_path',0)));"
    "p=a[1] if len(a)>1 else '';b=sys.stdin.buffer.read();"
    "h=hashlib.sha256(b).hexdigest().upper();"
    "z='MRIE_IR_R1_BOOTSTRAP_PROFILE_SHA256';e=os.environ.pop(z,None);"
    "v=tuple(os.environ.items())+((z,e),);q={k.casefold() for k in os.environ};"
    "(len(a)in(18,19) and a[0]=='-c' and a[10]=='--launcher-sha256' and "
    "h==a[11] and type(e)is str and len(e)==64 and "
    "set(e)<=set('0123456789ABCDEF') and q=={'systemroot','windir'} and "
    "f==(1,1,1,True)) or "
    "sys.exit('IR-R1 stage-zero bootstrap attestation failed');"
    "sys.argv.pop(1);g=vars(sys.modules['__main__']);"
    "s='mrie.ir_r1_bootstrap_attestation.v1';"
    "g.update(__file__=p,__package__=None,__cached__=None,"
    "__launcher_byte_count__=len(b),__launcher_stdin_sha256__=h,"
    "__mrie_ir_r1_stage_zero__=(s,o,a,f,e,v,os.getcwd(),p,len(b),h));"
    "c=compile(b,p,'exec',dont_inherit=True);del b;exec(c,g,g)"
)


@dataclass(slots=True)
class _LiveDiagnosticState:
    """In-process state for one bounded create-once launcher journal."""

    token: str | None = None
    directory: Path | None = None
    slot: int | None = None
    stage: str = "NOT_INITIALIZED"
    failure_detail: str = "NONE"
    terminal_written: bool = False


_LIVE_DIAGNOSTIC_STATE: Final[_LiveDiagnosticState] = _LiveDiagnosticState()


@dataclass(frozen=True, slots=True)
class DependencyRuntimeAttestation:
    """Exact project-local executable dependency bytes and interpreter identity."""

    schema_version: str
    inventory: tuple[tuple[str, int, str], ...]
    inventory_sha256: str
    python_executable_sha256: str
    python_identity_sha256: str
    guard: DependencyRuntimeGuard | None = field(default=None, compare=False, repr=False)

    def close(self) -> None:
        """Release retained namespace handles after the one process ends."""
        if self.guard is not None:
            self.guard.close()


@dataclass(frozen=True, slots=True)
class _VerifiedDependencyPseudoModule:
    """One loader-created native child bound to its exact attested parent object."""

    name: str
    parent_name: str
    child_name: str
    module: ModuleType
    parent: ModuleType
    origin: Path
    attestation: tuple[str, str, int, str]


_PseudoModuleRegistrar = Callable[
    [str, Path, ModuleType, tuple[str, str, int, str], Mapping[str, object]],
    None,
]


@dataclass(slots=True)
class _RetainedRuntimeHandle:
    """One non-write/non-delete shared Windows handle retained for the run."""

    path: Path
    stream: object
    metadata_identity: tuple[int, int, int, int, int, int]
    handle_identity: tuple[int, int, int, int, int, int]
    closed: bool = False

    def close(self) -> None:
        if self.closed:
            return
        close = getattr(self.stream, "close", None)
        if callable(close):
            close()
        self.closed = True


@dataclass(slots=True)
class DependencyRuntimeGuard:
    """Retain inventoried `.venv` objects and mediate Python imports.

    This is drift detection under an explicit no-concurrent-local-mutation
    assumption, not a sealed namespace or atomic operating-system snapshot.
    """

    root: Path
    inventory: tuple[tuple[str, int, str], ...]
    tree_snapshot: tuple[tuple[str, str, int, int, int, int, int, int], ...]
    retained: tuple[_RetainedRuntimeHandle, ...]
    full_scan_count: int = 1
    lightweight_validation_count: int = 0
    closed: bool = False
    inventory_by_path: Mapping[str, tuple[int, str]] = field(init=False, repr=False)
    retained_by_path: Mapping[str, _RetainedRuntimeHandle] = field(init=False, repr=False)
    directory_paths: frozenset[str] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.inventory_by_path = MappingProxyType(
            {relative: (byte_count, sha256) for relative, byte_count, sha256 in self.inventory}
        )
        self.retained_by_path = MappingProxyType(
            {item.path.relative_to(self.root).as_posix(): item for item in self.retained}
        )
        self.directory_paths = frozenset(
            relative for relative, kind, *_identity in self.tree_snapshot if kind == "DIRECTORY"
        )

    def close(self) -> None:
        if self.closed:
            return
        for retained in reversed(self.retained):
            retained.close()
        self.closed = True

    def __del__(self) -> None:
        self.close()

    def _relative(self, path: Path) -> str:
        try:
            absolute = Path(os.path.abspath(path))
            return absolute.relative_to(self.root).as_posix()
        except (OSError, TypeError, ValueError):
            _refuse("a dependency runtime path escaped the frozen project-local environment")

    def validate_file(self, path: Path) -> tuple[str, int, str]:
        """Validate a retained file identity without reading or hashing it again."""
        if self.closed:
            _refuse("the retained dependency runtime guard is closed")
        relative = self._relative(path)
        expected = self.inventory_by_path.get(relative)
        retained = self.retained_by_path.get(relative)
        if expected is None or retained is None or retained.closed:
            _refuse("a dependency import is outside the frozen runtime inventory")
        try:
            observed = os.lstat(path)
        except OSError:
            _refuse("a frozen dependency runtime file is no longer addressable")
        if (
            not stat.S_ISREG(observed.st_mode)
            or bool(getattr(observed, "st_file_attributes", 0) & _REPARSE_ATTRIBUTE)
            or observed.st_nlink != 1
            or _metadata_identity(observed) != retained.metadata_identity
        ):
            _refuse("a frozen dependency runtime file identity changed")
        stream = retained.stream
        if (
            type(stream) is not _WindowsFrozenStream
            or stream.identity() != retained.handle_identity
        ):
            _refuse("a frozen dependency runtime file handle identity changed")
        return relative, expected[0], expected[1]

    def exact_file_attestation(self, path: Path) -> tuple[str, str, int, str]:
        """Return one schema-tagged identity for a retained dependency file."""
        relative, byte_count, sha256 = self.validate_file(path)
        return (
            DEPENDENCY_RUNTIME_SCHEMA_VERSION,
            relative,
            byte_count,
            sha256,
        )

    def validate_directory(self, path: Path) -> str:
        """Validate one retained directory identity without enumerating its children."""
        if self.closed:
            _refuse("the retained dependency runtime guard is closed")
        relative = self._relative(path)
        retained = self.retained_by_path.get(relative)
        if relative not in self.directory_paths or retained is None or retained.closed:
            _refuse("a dependency import search path is outside the frozen runtime namespace")
        try:
            observed = os.lstat(path)
        except OSError:
            _refuse("a frozen dependency runtime directory is no longer addressable")
        if (
            not stat.S_ISDIR(observed.st_mode)
            or bool(getattr(observed, "st_file_attributes", 0) & _REPARSE_ATTRIBUTE)
            or _directory_metadata_identity(observed) != retained.metadata_identity
        ):
            _refuse("a frozen dependency runtime directory identity changed")
        stream = retained.stream
        if (
            type(stream) is not _WindowsFrozenStream
            or stream.identity() != retained.handle_identity
        ):
            _refuse("a frozen dependency runtime directory handle identity changed")
        return relative

    def lightweight_validate(self) -> None:
        """Perform bounded anchor checks; never enumerate or re-hash the tree."""
        anchors = (
            self.root / Path(VENV_RELATIVE_PATH),
            self.root / Path(SITE_PACKAGES_RELATIVE_PATH),
            self.root / Path(PYTHON_EXECUTABLE_RELATIVE_PATH),
            self.root / Path(PYVENV_CONFIG_RELATIVE_PATH),
        )
        for path in anchors[:2]:
            self.validate_directory(path)
        for path in anchors[2:]:
            self.validate_file(path)
        self.lightweight_validation_count += 1


def _refuse(message: str) -> NoReturn:
    raise SystemExit(f"IR-R1 source-only launcher refused: {message}")


def _set_live_dependency_failure_detail(*, module_name: str, relative_path: str) -> None:
    """Retain one bounded, project-relative dependency identity for diagnostics."""
    state = _LIVE_DIAGNOSTIC_STATE
    if state.slot is None:
        return
    safe_module = (
        type(module_name) is str
        and len(module_name) <= 256
        and module_name.isascii()
        and all(part.isidentifier() and part.isascii() for part in module_name.split("."))
    )
    try:
        relative = PurePosixPath(relative_path)
    except (TypeError, ValueError):
        relative = PurePosixPath(".")
    safe_path = (
        type(relative_path) is str
        and len(relative_path) <= 512
        and relative_path.isascii()
        and relative.as_posix() == relative_path
        and relative.parts[:1] == (".venv",)
        and ".." not in relative.parts
        and all(character.isalnum() or character in "._/+-" for character in relative_path)
    )
    if safe_module and safe_path:
        detail = f"DEPENDENCY_RUNTIME_ATTESTATION_MISSING;module={module_name};path={relative_path}"
        if len(detail) <= _DIAGNOSTIC_DETAIL_MAX_CHARACTERS:
            state.failure_detail = detail
            return
    state.failure_detail = "DETAIL_REDACTED"


def _powershell_literal(value: str) -> str:
    if type(value) is not str or not value or "\r" in value or "\n" in value:
        _refuse("the external launcher command contains an invalid value")
    return "'" + value.replace("'", "''") + "'"


def _launcher_process_argv(
    *,
    launcher_path: Path,
    launcher_sha256: str,
    python_executable_sha256: str,
    dependency_runtime_inventory_sha256: str,
    python_runtime_identity_sha256: str,
    cutoff: str,
    run_id: str,
    destination: str,
    json_output: bool,
) -> tuple[str, ...]:
    return (
        "-I",
        "-S",
        "-B",
        "-P",
        "-c",
        _IN_MEMORY_BOOTSTRAP,
        str(launcher_path),
        "--mode",
        "RUN",
        "--cutoff",
        cutoff,
        "--run-id",
        run_id,
        "--destination",
        destination,
        "--launcher-sha256",
        launcher_sha256,
        "--python-executable-sha256",
        python_executable_sha256,
        "--dependency-runtime-sha256",
        dependency_runtime_inventory_sha256,
        "--python-runtime-sha256",
        python_runtime_identity_sha256,
        *(("--json",) if json_output else ()),
    )


def _bootstrap_profile_sha256(
    *,
    python_executable: Path,
    launcher_path: Path,
    working_directory: Path,
    process_arguments: str,
) -> str:
    profile = {
        "arguments": process_arguments,
        "environment_keys": ["MRIE_IR_R1_BOOTSTRAP_PROFILE_SHA256", "SYSTEMROOT", "WINDIR"],
        "environment_policy": "CLEAR_THEN_WINDOWS_ESSENTIALS_AND_RESERVED_PROFILE_MARKER",
        "file_name": str(python_executable),
        "load_user_profile": False,
        "redirect_standard_input": True,
        "schema_version": _BOOTSTRAP_PROFILE_SCHEMA,
        "stdin_protocol": "EXACT_LAUNCHER_BYTES_TO_EOF",
        "use_shell_execute": False,
        "working_directory": str(working_directory),
    }
    payload = json.dumps(
        profile,
        allow_nan=False,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest().upper()


def _diagnostic_token(
    *,
    controller_sha256: str,
    launcher_sha256: str,
    python_executable_sha256: str,
    dependency_runtime_inventory_sha256: str,
    python_runtime_identity_sha256: str,
    cutoff: str,
    run_id: str,
    destination: str,
    json_output: bool,
) -> str:
    """Derive one filesystem-safe diagnostic namespace from the exact launch scope."""
    document = {
        "controller_sha256": controller_sha256,
        "cutoff": cutoff,
        "dependency_runtime_inventory_sha256": dependency_runtime_inventory_sha256,
        "destination": destination,
        "json_output": json_output,
        "launcher_sha256": launcher_sha256,
        "python_executable_sha256": python_executable_sha256,
        "python_runtime_identity_sha256": python_runtime_identity_sha256,
        "run_id": run_id,
        "schema_version": _DIAGNOSTIC_SCOPE_SCHEMA,
    }
    canonical = json.dumps(
        document,
        allow_nan=False,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest().upper()


def _is_direct_directory(path: Path) -> bool:
    try:
        metadata = os.lstat(path)
    except OSError:
        return False
    return stat.S_ISDIR(metadata.st_mode) and not bool(
        getattr(metadata, "st_file_attributes", 0) & _REPARSE_ATTRIBUTE
    )


def _is_direct_directory_chain(path: Path, root: Path) -> bool:
    try:
        candidate = Path(os.path.abspath(path))
        boundary = Path(os.path.abspath(root))
    except (OSError, TypeError, ValueError):
        return False
    try:
        candidate.relative_to(boundary)
    except ValueError:
        return False
    while True:
        if not _is_direct_directory(candidate):
            return False
        if candidate == boundary:
            return True
        candidate = candidate.parent


def _ensure_direct_diagnostic_directory(path: Path, parent: Path) -> None:
    if not _is_direct_directory_chain(parent, EXPECTED_ROOT):
        raise OSError("diagnostic parent is unavailable")
    with suppress(FileExistsError):
        os.mkdir(path)
    if not _is_direct_directory_chain(path, EXPECTED_ROOT):
        raise OSError("diagnostic directory is unavailable")


def _diagnostic_record_bytes(
    *,
    event: str,
    status_value: str,
    reason: str,
    child_exit_code: int | None = None,
) -> bytes:
    state = _LIVE_DIAGNOSTIC_STATE
    failure_detail = state.failure_detail if event == "TERMINAL" else "NONE"
    if (
        state.token is None
        or state.slot is None
        or event not in _DIAGNOSTIC_EVENTS
        or status_value not in _DIAGNOSTIC_STATUSES
        or reason not in _DIAGNOSTIC_REASONS
        or state.stage not in _DIAGNOSTIC_STAGES
        or (child_exit_code is not None and type(child_exit_code) is not int)
        or (child_exit_code is not None and not (-(2**31) <= child_exit_code < 2**31))
        or type(failure_detail) is not str
        or not failure_detail.isascii()
        or not failure_detail.isprintable()
        or not (1 <= len(failure_detail) <= _DIAGNOSTIC_DETAIL_MAX_CHARACTERS)
    ):
        raise OSError("diagnostic state is invalid")
    record = {
        "schema_version": _DIAGNOSTIC_RECORD_SCHEMA,
        "writer": "LAUNCHER",
        "diagnostic_token": state.token,
        "slot": state.slot,
        "event": event,
        "stage": state.stage,
        "status": status_value,
        "reason": reason,
        "failure_detail": failure_detail,
        "child_exit_code": child_exit_code,
        "contact_evidence": "ATTEMPT_LEDGER_ONLY",
    }
    payload = json.dumps(
        record,
        allow_nan=False,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=False,
    ).encode("utf-8")
    if len(payload) > _DIAGNOSTIC_RECORD_MAX_BYTES:
        raise OSError("diagnostic record exceeds its byte bound")
    return payload


def _write_create_new_diagnostic(path: Path, payload: bytes) -> None:
    parent = path.parent
    if not _is_direct_directory_chain(parent, EXPECTED_ROOT):
        raise OSError("diagnostic record parent is unavailable")
    descriptor: int | None = None
    try:
        descriptor = os.open(
            path,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0),
            0o600,
        )
        offset = 0
        while offset < len(payload):
            written = os.write(descriptor, payload[offset:])
            if written < 1:
                raise OSError("diagnostic record write stopped")
            offset += written
        os.fsync(descriptor)
    finally:
        if descriptor is not None:
            os.close(descriptor)
        if not _is_direct_directory_chain(parent, EXPECTED_ROOT):
            raise OSError("diagnostic record parent changed")


def _initialize_live_diagnostics(token: str) -> None:
    state = _LIVE_DIAGNOSTIC_STATE
    if (
        state.slot is not None
        or len(token) != 64
        or any(character not in _SHA256_HEX for character in token)
    ):
        raise OSError("diagnostic initialization is invalid")
    reports = EXPECTED_ROOT / "reports"
    diagnostic_root = EXPECTED_ROOT / Path(_DIAGNOSTIC_ROOT_RELATIVE_PATH)
    diagnostic_directory = diagnostic_root / token
    if not _is_direct_directory_chain(
        EXPECTED_ROOT, EXPECTED_ROOT
    ) or not _is_direct_directory_chain(reports, EXPECTED_ROOT):
        raise OSError("diagnostic root is unavailable")
    _ensure_direct_diagnostic_directory(diagnostic_root, reports)
    _ensure_direct_diagnostic_directory(diagnostic_directory, diagnostic_root)
    state.token = token
    state.directory = diagnostic_directory
    state.stage = "ARGUMENTS_PARSED"
    state.failure_detail = "NONE"
    for slot in range(1, _DIAGNOSTIC_SLOT_COUNT + 1):
        state.slot = slot
        payload = _diagnostic_record_bytes(
            event="RESERVED",
            status_value="STARTED",
            reason="NONE",
        )
        try:
            _write_create_new_diagnostic(
                diagnostic_directory / f"launcher-{slot:02d}-reserved.json",
                payload,
            )
        except FileExistsError:
            state.slot = None
            continue
        return
    raise OSError("diagnostic slots are exhausted")


def _write_live_diagnostic_marker(
    *,
    name: str,
    event: str,
    status_value: str,
    reason: str,
    child_exit_code: int | None = None,
) -> None:
    state = _LIVE_DIAGNOSTIC_STATE
    if state.directory is None or state.slot is None or name not in _DIAGNOSTIC_MARKER_NAMES:
        raise OSError("diagnostic slot is unavailable")
    payload = _diagnostic_record_bytes(
        event=event,
        status_value=status_value,
        reason=reason,
        child_exit_code=child_exit_code,
    )
    _write_create_new_diagnostic(
        state.directory / f"launcher-{state.slot:02d}-{name}.json",
        payload,
    )


def _write_live_terminal_diagnostic(
    *,
    status_value: str,
    reason: str,
    child_exit_code: int | None,
) -> None:
    state = _LIVE_DIAGNOSTIC_STATE
    if state.slot is None or state.terminal_written:
        return
    try:
        _write_live_diagnostic_marker(
            name="terminal",
            event="TERMINAL",
            status_value=status_value,
            reason=reason,
            child_exit_code=child_exit_code,
        )
    except OSError:
        return
    state.terminal_written = True


def _live_failure_reason(exc: BaseException) -> str:
    """Return one fixed, non-sensitive stage/classification code."""
    state = _LIVE_DIAGNOSTIC_STATE
    kind = "CONTROLLED_EXIT" if isinstance(exc, SystemExit) else "UNHANDLED_EXCEPTION"
    reason = f"{state.stage}_{kind}"
    if kind not in _DIAGNOSTIC_FAILURE_KINDS or reason not in _DIAGNOSTIC_REASONS:
        return "ARGUMENTS_PARSED_UNHANDLED_EXCEPTION"
    return reason


def _bootstrap_attestation_sha256(
    *,
    active_argv: Sequence[str],
    base_executable: str,
    entry_argv: Sequence[str],
    flags: tuple[int, int, int, bool],
    launcher_byte_count: int,
    launcher_path: Path,
    launcher_sha256: str,
    original_argv: Sequence[str],
    post_pop_environment: Mapping[str, str],
    profile_environment: Mapping[str, str],
    profile_sha256: str,
    python_executable: Path,
    working_directory: Path,
) -> str:
    document = {
        "active_argv": tuple(active_argv),
        "base_executable": base_executable,
        "entry_argv": tuple(entry_argv),
        "flags": flags,
        "launcher_byte_count": launcher_byte_count,
        "launcher_path": str(launcher_path),
        "launcher_stdin_sha256": launcher_sha256,
        "original_argv": tuple(original_argv),
        "post_pop_environment": tuple(sorted(post_pop_environment.items())),
        "profile_environment": tuple(sorted(profile_environment.items())),
        "profile_marker_sha256": profile_sha256,
        "process_profile_sha256": profile_sha256,
        "python_executable": os.path.normcase(os.path.abspath(python_executable)),
        "schema_version": _BOOTSTRAP_ATTESTATION_SCHEMA,
        "working_directory": str(working_directory),
    }
    payload = json.dumps(
        document,
        allow_nan=False,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest().upper()


def verified_launcher_bootstrap_command(
    *,
    python_executable: Path,
    launcher_path: Path,
    launcher_sha256: str,
    python_executable_sha256: str,
    dependency_runtime_inventory_sha256: str,
    python_runtime_identity_sha256: str,
    cutoff: str,
    run_id: str,
    destination: str,
    json_output: bool,
    working_directory: Path | None = None,
    controller_path: Path | None = None,
) -> str:
    """Build the hash-verified in-memory PowerShell controller command."""
    if (
        not isinstance(python_executable, Path)
        or not isinstance(launcher_path, Path)
        or not python_executable.is_absolute()
        or not launcher_path.is_absolute()
        or any(
            type(value) is not str
            or len(value) != 64
            or any(character not in _SHA256_HEX for character in value)
            for value in (
                launcher_sha256,
                python_executable_sha256,
                dependency_runtime_inventory_sha256,
                python_runtime_identity_sha256,
            )
        )
        or type(json_output) is not bool
    ):
        _refuse("the external launcher identity is invalid")
    effective_working_directory = (
        launcher_path.parent if working_directory is None else working_directory
    )
    effective_controller_path = (
        EXPECTED_ROOT / Path(CONTROLLER_RELATIVE_PATH)
        if controller_path is None
        else controller_path
    )
    if (
        not isinstance(effective_working_directory, Path)
        or not effective_working_directory.is_absolute()
        or not isinstance(effective_controller_path, Path)
        or not effective_controller_path.is_absolute()
    ):
        _refuse("the external launcher working directory is invalid")
    try:
        controller_bytes = effective_controller_path.read_bytes()
        controller_bytes.decode("utf-8", errors="strict")
    except (OSError, UnicodeError):
        _refuse("the external launcher controller is invalid")
    if not controller_bytes or len(controller_bytes) > 128 * 1024:
        _refuse("the external launcher controller is invalid")
    controller_sha256 = hashlib.sha256(controller_bytes).hexdigest().upper()
    values = tuple(
        _powershell_literal(value)
        for value in (
            launcher_sha256,
            python_executable_sha256,
            dependency_runtime_inventory_sha256,
            python_runtime_identity_sha256,
            cutoff,
            run_id,
            destination,
        )
    )
    process_argv = _launcher_process_argv(
        launcher_path=launcher_path,
        launcher_sha256=launcher_sha256,
        python_executable_sha256=python_executable_sha256,
        dependency_runtime_inventory_sha256=dependency_runtime_inventory_sha256,
        python_runtime_identity_sha256=python_runtime_identity_sha256,
        cutoff=cutoff,
        run_id=run_id,
        destination=destination,
        json_output=json_output,
    )
    process_arguments = subprocess.list2cmdline(process_argv)
    profile_sha256 = _bootstrap_profile_sha256(
        python_executable=python_executable,
        launcher_path=launcher_path,
        working_directory=effective_working_directory,
        process_arguments=process_arguments,
    )
    diagnostic_token = _diagnostic_token(
        controller_sha256=controller_sha256,
        launcher_sha256=launcher_sha256,
        python_executable_sha256=python_executable_sha256,
        dependency_runtime_inventory_sha256=dependency_runtime_inventory_sha256,
        python_runtime_identity_sha256=python_runtime_identity_sha256,
        cutoff=cutoff,
        run_id=run_id,
        destination=destination,
        json_output=json_output,
    )
    use_root_relative_runtime_paths = (
        python_executable == effective_working_directory / Path(PYTHON_EXECUTABLE_RELATIVE_PATH)
        and launcher_path == effective_working_directory / Path(LAUNCHER_RELATIVE_PATH)
        and effective_controller_path
        == effective_working_directory / Path(CONTROLLER_RELATIVE_PATH)
    )
    runtime_path_declarations = (
        "$p=Join-Path $w '.venv\\Scripts\\python.exe';$l=Join-Path $w 'scripts\\ir_r1_run.py';"
        if use_root_relative_runtime_paths
        else ""
    )
    controller_path_declaration = (
        "$c=Join-Path $w 'scripts\\ir_r1_controller.ps1';"
        if use_root_relative_runtime_paths
        else f"$c={_powershell_literal(str(effective_controller_path))};"
    )
    runtime_path_arguments = (
        f"$p {values[1]} $l {values[0]} "
        if use_root_relative_runtime_paths
        else (
            f"{_powershell_literal(str(python_executable))} {values[1]} "
            f"{_powershell_literal(str(launcher_path))} {values[0]} "
        )
    )
    command = (
        "& {$ErrorActionPreference='Stop';"
        f"$w={_powershell_literal(str(effective_working_directory))};"
        f"{runtime_path_declarations}"
        f"$x={_powershell_literal(diagnostic_token)};"
        "$r=Join-Path $w 'reports';"
        "$k=Join-Path $r 'ir-r1-runtime-diagnostics';$d=Join-Path $k $x;"
        "$n=$null;$g='WRAPPER_ENTRY';"
        "function e($p){while(1){if(-not[IO.Directory]::Exists($p)-or"
        "([IO.File]::GetAttributes($p)-band1024)){throw 1};"
        "if($p-eq$w){break};$p=[IO.Path]::GetDirectoryName($p);if(!$p){throw 1}}};"
        "function q($v,$t,$m){$z=if($t-eq'FAIL'){'WRAPPER_FAILURE'}else{'NONE'};"
        "$o=[ordered]@{schema_version='mrie.ir_r1_diagnostic.v2';"
        "writer='WRAPPER';diagnostic_token=$x;"
        "slot=$n;event=$v;stage=$g;status=$t;reason=$z;failure_detail='NONE';"
        "child_exit_code=$null;"
        "contact_evidence='ATTEMPT_LEDGER_ONLY'};"
        "$b=[Text.UTF8Encoding]::new($false).GetBytes(($o|ConvertTo-Json -Compress));"
        "if($b.Length-gt2048){throw 'IR-R1 wrapper diagnostic bound'};"
        "e $d;"
        "$f=[IO.File]::Open((Join-Path $d (('wrapper-{0:D2}-'-f$n)+$m+'.json')),"
        "[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read);"
        "try{$f.Write($b,0,$b.Length);$f.Flush($true)}finally{$f.Dispose()};e $d};"
        "try{e $r;[IO.Directory]::CreateDirectory($k)|Out-Null;e $k;"
        "[IO.Directory]::CreateDirectory($d)|Out-Null;e $d;"
        "foreach($n in 1..3){try{q 'RESERVED' 'STARTED' 'reserved';break}"
        "catch [IO.IOException]{$n=$null}};"
        "if($null-eq$n){throw 'IR-R1 wrapper diagnostic slots'};"
        "$g='CONTROLLER_READ';"
        f"{controller_path_declaration}"
        "$b=[IO.File]::ReadAllBytes($c);$g='CONTROLLER_HASH';"
        "$s=[Security.Cryptography.SHA256]::Create();"
        "try{$h=([BitConverter]::ToString($s.ComputeHash($b))).Replace('-','')}"
        "finally{$s.Dispose()};"
        f"if($h-cne{_powershell_literal(controller_sha256)})"
        "{throw 'IR-R1 controller hash'};"
        "$g='CONTROLLER_DECODE';"
        "$u=[Text.UTF8Encoding]::new($false,$true).GetString($b);"
        "$g='CONTROLLER_INVOKE';"
        "&([scriptblock]::Create($u)) "
        f"{runtime_path_arguments}"
        f"{_powershell_literal(process_arguments)} "
        "$w "
        f"{_powershell_literal(profile_sha256)} $x"
        "}catch{if($null-ne$n){try{q 'TERMINAL' 'FAIL' 'terminal'}catch{}};throw}"
    )
    return command + "}"


def exact_launcher_command(
    *,
    launcher_sha256: str,
    python_executable_sha256: str,
    dependency_runtime_inventory_sha256: str,
    python_runtime_identity_sha256: str,
    cutoff: str,
    run_id: str,
    destination: str,
    json_output: bool,
) -> str:
    """Return the only external PowerShell command eligible for IR-R1 authority."""
    return verified_launcher_bootstrap_command(
        python_executable=EXPECTED_ROOT / ".venv/Scripts/python.exe",
        launcher_path=EXPECTED_ROOT / Path(LAUNCHER_RELATIVE_PATH),
        launcher_sha256=launcher_sha256,
        python_executable_sha256=python_executable_sha256,
        dependency_runtime_inventory_sha256=dependency_runtime_inventory_sha256,
        python_runtime_identity_sha256=python_runtime_identity_sha256,
        cutoff=cutoff,
        run_id=run_id,
        destination=destination,
        json_output=json_output,
        working_directory=EXPECTED_ROOT,
    )


def _parse_exact_arguments(
    argv: Sequence[str],
) -> tuple[str, str, str, str, str, str, str, bool]:
    values = tuple(argv)
    if len(values) not in {16, 17} or values[:2] != ("--mode", "RUN"):
        _refuse("arguments do not match the frozen command shape")
    if (
        values[2:3] != ("--cutoff",)
        or values[4:5] != ("--run-id",)
        or values[6:7] != ("--destination",)
        or values[8:9] != ("--launcher-sha256",)
        or values[10:11] != ("--python-executable-sha256",)
        or values[12:13] != ("--dependency-runtime-sha256",)
        or values[14:15] != ("--python-runtime-sha256",)
    ):
        _refuse("arguments do not match the frozen command shape")
    json_output = len(values) == 17
    if json_output and values[16] != "--json":
        _refuse("arguments do not match the frozen command shape")
    (
        cutoff,
        run_id,
        destination,
        launcher_sha256,
        python_executable_sha256,
        dependency_runtime_inventory_sha256,
        python_runtime_identity_sha256,
    ) = (
        values[3],
        values[5],
        values[7],
        values[9],
        values[11],
        values[13],
        values[15],
    )
    if (
        not cutoff
        or not run_id
        or not destination
        or any(
            len(value) != 64 or any(character not in _SHA256_HEX for character in value)
            for value in (
                launcher_sha256,
                python_executable_sha256,
                dependency_runtime_inventory_sha256,
                python_runtime_identity_sha256,
            )
        )
    ):
        _refuse("arguments do not match the frozen command shape")
    return (
        cutoff,
        run_id,
        destination,
        launcher_sha256,
        python_executable_sha256,
        dependency_runtime_inventory_sha256,
        python_runtime_identity_sha256,
        json_output,
    )


def _validate_bootstrap_attestation(
    argv: Sequence[str],
    *,
    launcher_sha256: str,
    python_executable_sha256: str,
    dependency_runtime_inventory_sha256: str,
    python_runtime_identity_sha256: str,
    cutoff: str,
    run_id: str,
    destination: str,
    json_output: bool,
) -> str:
    """Bind the live entry to the exact observable stage-zero protocol."""
    arguments = tuple(argv)
    launcher_path = EXPECTED_ROOT / Path(LAUNCHER_RELATIVE_PATH)
    python_executable = EXPECTED_ROOT / Path(PYTHON_EXECUTABLE_RELATIVE_PATH)
    try:
        current_executable = Path(os.path.abspath(sys.executable))
    except (OSError, TypeError, ValueError):
        _refuse("the stage-zero Python executable identity is invalid")
    if os.path.normcase(str(current_executable)) != os.path.normcase(str(python_executable)):
        _refuse("the stage-zero Python executable is not the exact project-local runtime")
    process_argv = _launcher_process_argv(
        launcher_path=launcher_path,
        launcher_sha256=launcher_sha256,
        python_executable_sha256=python_executable_sha256,
        dependency_runtime_inventory_sha256=dependency_runtime_inventory_sha256,
        python_runtime_identity_sha256=python_runtime_identity_sha256,
        cutoff=cutoff,
        run_id=run_id,
        destination=destination,
        json_output=json_output,
    )
    process_arguments = subprocess.list2cmdline(process_argv)
    profile_sha256 = _bootstrap_profile_sha256(
        python_executable=python_executable,
        launcher_path=launcher_path,
        working_directory=EXPECTED_ROOT,
        process_arguments=process_arguments,
    )
    base_executable = getattr(sys, "_base_executable", None)
    original_argv = getattr(sys, "orig_argv", None)
    flags = (
        sys.flags.isolated,
        sys.flags.no_site,
        sys.flags.dont_write_bytecode,
        bool(getattr(sys.flags, "safe_path", False)),
    )
    expected_entry_argv = ("-c", str(launcher_path), *arguments)
    expected_active_argv = ("-c", *arguments)
    if (
        type(base_executable) is not str
        or not base_executable
        or not os.path.isabs(base_executable)
        or type(original_argv) is not list
        or tuple(original_argv) != (base_executable, *process_argv)
        or tuple(sys.argv) != expected_active_argv
        or flags != (1, 1, 1, True)
        or _BOOTSTRAP_PROFILE_ENV in os.environ
    ):
        _refuse("the exact Python stage-zero command was not retained")

    main_module = sys.modules.get("__main__")
    stage_zero = globals().get("__mrie_ir_r1_stage_zero__")
    launcher_byte_count = globals().get("__launcher_byte_count__")
    launcher_stdin_sha256 = globals().get("__launcher_stdin_sha256__")
    if type(stage_zero) is not tuple or len(stage_zero) != 10:
        _refuse("the in-memory launcher bootstrap attestation is invalid")
    environment_snapshot = stage_zero[5]
    if type(environment_snapshot) is not tuple or any(
        type(item) is not tuple
        or len(item) != 2
        or type(item[0]) is not str
        or type(item[1]) is not str
        for item in environment_snapshot
    ):
        _refuse("the stage-zero child environment attestation is invalid")
    environment_by_name = {name.casefold(): value for name, value in environment_snapshot}
    active_environment_by_name = {name.casefold(): value for name, value in os.environ.items()}
    expected_environment_names = {
        _BOOTSTRAP_PROFILE_ENV.casefold(),
        "systemroot",
        "windir",
    }
    if (
        len(environment_by_name) != len(environment_snapshot)
        or set(environment_by_name) != expected_environment_names
        or set(active_environment_by_name) != {"systemroot", "windir"}
        or environment_by_name[_BOOTSTRAP_PROFILE_ENV.casefold()] != profile_sha256
        or active_environment_by_name
        != {
            "systemroot": environment_by_name["systemroot"],
            "windir": environment_by_name["windir"],
        }
        or not os.path.isabs(environment_by_name["systemroot"])
        or os.path.normcase(os.path.abspath(environment_by_name["systemroot"]))
        != os.path.normcase(os.path.abspath(environment_by_name["windir"]))
    ):
        _refuse("the stage-zero child environment attestation is invalid")
    if (
        type(main_module) is not ModuleType
        or vars(main_module) is not globals()
        or stage_zero[:5]
        != (
            _BOOTSTRAP_ATTESTATION_SCHEMA,
            (base_executable, *process_argv),
            expected_entry_argv,
            flags,
            profile_sha256,
        )
        or stage_zero[6:]
        != (
            str(EXPECTED_ROOT),
            str(launcher_path),
            launcher_byte_count,
            launcher_sha256,
        )
        or globals().get("__file__") != str(launcher_path)
        or type(launcher_byte_count) is not int
        or launcher_byte_count <= 0
        or launcher_stdin_sha256 != launcher_sha256
        or os.path.normcase(os.path.abspath(os.getcwd()))
        != os.path.normcase(os.path.abspath(EXPECTED_ROOT))
    ):
        _refuse("the in-memory launcher bootstrap attestation is invalid")

    attestation_sha256 = _bootstrap_attestation_sha256(
        active_argv=expected_active_argv,
        base_executable=base_executable,
        entry_argv=expected_entry_argv,
        flags=flags,
        launcher_byte_count=launcher_byte_count,
        launcher_path=launcher_path,
        launcher_sha256=launcher_sha256,
        original_argv=(base_executable, *process_argv),
        post_pop_environment=active_environment_by_name,
        profile_environment=environment_by_name,
        profile_sha256=profile_sha256,
        python_executable=current_executable,
        working_directory=EXPECTED_ROOT,
    )
    globals()["__mrie_ir_r1_bootstrap_attestation_sha256__"] = attestation_sha256
    return attestation_sha256


def _canonical_json_document(payload: bytes, *, label: str) -> dict[str, object]:
    """Parse one duplicate-free canonical JSON object with the standard library only."""
    if type(payload) is not bytes or not payload or len(payload) > 64 * 1024:
        _refuse(f"the committed {label} bytes are invalid")

    def object_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
        result: dict[str, object] = {}
        for key, value in pairs:
            if type(key) is not str or key in result:
                raise ValueError("duplicate or non-string JSON key")
            result[key] = value
        return result

    def reject_constant(value: str) -> NoReturn:
        raise ValueError(f"non-finite JSON number {value}")

    try:
        decoded = payload.decode("utf-8")
        document = json.loads(
            decoded,
            object_pairs_hook=object_pairs,
            parse_constant=reject_constant,
        )
        canonical = json.dumps(
            document,
            allow_nan=False,
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
    except (UnicodeDecodeError, ValueError, TypeError):
        _refuse(f"the committed {label} is invalid JSON")
    if type(document) is not dict or canonical != payload:
        _refuse(f"the committed {label} is not canonical")
    return document


def _validate_current_phase_bytes(payload: bytes, *, expected_sha256: object) -> str:
    """Bind exact tracked phase bytes to one unambiguous active IR-R1 checkpoint."""
    if (
        type(payload) is not bytes
        or not payload
        or len(payload) > _CURRENT_PHASE_BYTES_LIMIT
        or not _is_sha256(expected_sha256)
    ):
        _refuse("the committed CURRENT_PHASE binding is invalid")
    observed_sha256 = hashlib.sha256(payload).hexdigest().upper()
    if observed_sha256 != expected_sha256:
        _refuse("the committed CURRENT_PHASE bytes do not match frozen authority")
    try:
        decoded = payload.decode("utf-8")
    except UnicodeDecodeError:
        _refuse("the committed CURRENT_PHASE bytes are not strict UTF-8")
    declarations = tuple(
        line for line in decoded.splitlines() if line.startswith(_ACTIVE_CHECKPOINT_PREFIX)
    )
    if decoded.count(_ACTIVE_CHECKPOINT_PREFIX) != 1 or len(declarations) != 1:
        _refuse("CURRENT_PHASE must declare exactly one active implementation checkpoint")
    matched = _ACTIVE_CHECKPOINT_LINE_PATTERN.fullmatch(declarations[0])
    if matched is None or matched.group("identity") != _ACTIVE_IR_R1_CHECKPOINT_IDENTITY:
        _refuse("CURRENT_PHASE does not unambiguously activate IR-R1")
    return observed_sha256


def _is_sha256(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and all(character in _SHA256_HEX for character in value)
    )


def _canonical_utc_datetime(value: object, *, label: str) -> datetime:
    if type(value) is not str or not value.endswith("Z"):
        _refuse(f"the committed {label} time is invalid")
    try:
        observed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError:
        _refuse(f"the committed {label} time is invalid")
    if observed.utcoffset() != timedelta(0) or observed.isoformat().replace("+00:00", "Z") != value:
        _refuse(f"the committed {label} time is not canonical UTC")
    return observed.astimezone(UTC)


def _canonical_date(value: object, *, label: str) -> date:
    if type(value) is not str:
        _refuse(f"the committed {label} date is invalid")
    try:
        observed = date.fromisoformat(value)
    except ValueError:
        _refuse(f"the committed {label} date is invalid")
    if observed.isoformat() != value:
        _refuse(f"the committed {label} date is not canonical")
    return observed


def _gregorian_easter(year: int) -> date:
    """Meeus/Jones/Butcher Gregorian Easter, used only for Good Friday."""
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    ell = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * ell) // 451
    month = (h + ell - 7 * m + 114) // 31
    day = ((h + ell - 7 * m + 114) % 31) + 1
    return date(year, month, day)


def _observed_fixed(year: int, month: int, day: int) -> date:
    observed = date(year, month, day)
    if observed.weekday() == 5:
        return observed - timedelta(days=1)
    if observed.weekday() == 6:
        return observed + timedelta(days=1)
    return observed


def _nth_weekday(year: int, month: int, weekday: int, ordinal: int) -> date:
    first = date(year, month, 1)
    return first + timedelta(days=(weekday - first.weekday()) % 7 + 7 * (ordinal - 1))


def _last_weekday(year: int, month: int, weekday: int) -> date:
    next_month = date(year + (month == 12), 1 if month == 12 else month + 1, 1)
    last = next_month - timedelta(days=1)
    return last - timedelta(days=(last.weekday() - weekday) % 7)


def _xnys_holidays(year: int) -> frozenset[date]:
    new_year = date(year, 1, 1)
    new_year_observed = new_year + timedelta(days=1) if new_year.weekday() == 6 else new_year
    holidays = {
        new_year_observed,
        _nth_weekday(year, 1, 0, 3),
        _nth_weekday(year, 2, 0, 3),
        _gregorian_easter(year) - timedelta(days=2),
        _last_weekday(year, 5, 0),
        _observed_fixed(year, 6, 19),
        _observed_fixed(year, 7, 4),
        _nth_weekday(year, 9, 0, 1),
        _nth_weekday(year, 11, 3, 4),
        _observed_fixed(year, 12, 25),
    }
    # Known exchange-wide special closure; it predates the frozen history start.
    if year == 2025:
        holidays.add(date(2025, 1, 9))
    return frozenset(holidays)


def _is_xnys_session(value: date) -> bool:
    return value.weekday() < 5 and value not in _xnys_holidays(value.year)


def _xnys_session_count(start: date, end: date) -> int:
    if end < start or start.year < 2025 or end.year > 2030:
        _refuse("the committed IR-R1 calendar window is outside the reviewed launcher range")
    count = 0
    cursor = start
    while cursor <= end:
        count += _is_xnys_session(cursor)
        cursor += timedelta(days=1)
    return count


def _incremental_plan_sha256(run_id: str, start: date, end: date) -> str:
    requests = [
        {
            "actions": True,
            "auto_adjust": False,
            "end": end.isoformat(),
            "interval": "1d",
            "keepna": True,
            "prepost": False,
            "repair": False,
            "start": start.isoformat(),
            "symbol": symbol,
        }
        for symbol in _CORE_SYMBOLS
    ]
    document = {
        "logical_request_count": 19,
        "max_adapter_attempts_per_symbol": 3,
        "max_adapter_attempts_total": 57,
        "max_http_egresses_total": 57,
        "mode": "RUN",
        "requests": requests,
        "run_id": run_id,
        "schema_version": "mrie.incremental_acquisition_plan.v1",
        "universe_version_id": "mrie.core19.v1",
    }
    canonical = json.dumps(
        document,
        allow_nan=False,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest().upper()


def _validate_predependency_governance(
    *,
    authority_bytes: bytes,
    review_bytes: bytes,
    user_authorization_bytes: bytes,
    current_phase_bytes: bytes,
    launcher_bytes: bytes,
    expected_command: str,
    expected_python_executable_sha256: str,
    expected_dependency_runtime_inventory_sha256: str,
    expected_python_runtime_identity_sha256: str,
    now: datetime | None = None,
) -> dict[str, object]:
    """Validate all semantic and cross-record authority before dependency contact."""
    authority = _canonical_json_document(authority_bytes, label="runtime authority")
    review = _canonical_json_document(review_bytes, label="independent review")
    user = _canonical_json_document(user_authorization_bytes, label="user authorization")
    if set(authority) != _AUTHORITY_KEYS:
        _refuse("the committed runtime authority schema is not exact v3")
    if set(review) != _REVIEW_KEYS:
        _refuse("the committed independent review schema is not exact")
    if set(user) != _USER_AUTHORIZATION_KEYS:
        _refuse("the committed user authorization schema is not exact")
    if (
        type(authority.get("action_count")) is not int
        or type(authority.get("clean_worktree_required")) is not bool
        or any(
            type(authority.get(name)) is not int
            for name in (
                "xnys_session_count",
                "logical_request_count",
                "max_adapter_attempts_per_symbol",
                "max_adapter_attempts_total",
                "max_http_egresses_total",
            )
        )
        or type(user.get("action_count")) is not int
        or any(
            type(review.get(name)) is not int
            for name in ("p1_findings", "p2_findings", "p3_findings")
        )
    ):
        _refuse("the committed authority record types are not strict")

    hashes = (
        "implementation_surface_sha256",
        "current_phase_sha256",
        "execution_scope_sha256",
        "authorization_record_sha256",
        "independent_review_record_sha256",
        "launcher_sha256",
        "python_executable_sha256",
        "dependency_runtime_inventory_sha256",
        "python_runtime_identity_sha256",
        "configuration_fingerprint",
        "dependency_lock_sha256",
        "plan_sha256",
        "universe_sha256",
        "parent_snapshot_manifest_sha256",
        "parent_inventory_aggregate_sha256",
    )
    if any(not _is_sha256(authority.get(name)) for name in hashes):
        _refuse("the committed runtime authority contains an invalid SHA-256")
    _validate_current_phase_bytes(
        current_phase_bytes,
        expected_sha256=authority["current_phase_sha256"],
    )
    implementation_commit = authority.get("implementation_commit")
    if type(implementation_commit) is not str or (
        _COMMIT_PATTERN.fullmatch(implementation_commit) is None
    ):
        _refuse("the committed runtime authority implementation commit is invalid")
    run_id = authority.get("run_id")
    if type(run_id) is not str or _RUN_ID_PATTERN.fullmatch(run_id) is None:
        _refuse("the committed runtime authority run identity is invalid")

    fixed_values: Mapping[str, object] = {
        "schema_version": "mrie.ir_r1_runtime_authority.v3",
        "checkpoint_id": "IR-R1",
        "state": "AUTHORIZED_UNCONSUMED",
        "action_count": 1,
        "accepted_design_commit": _ACCEPTED_DESIGN_COMMIT,
        "clean_worktree_required": True,
        "authorization_record_path": str(USER_AUTHORIZATION_RELATIVE_PATH),
        "independent_review_record_path": str(REVIEW_RELATIVE_PATH),
        "command_identity": expected_command,
        "launcher_relative_path": str(LAUNCHER_RELATIVE_PATH),
        "source_import_policy": "EXACT_TRACKED_PY_SOURCE_ONLY",
        "dependency_runtime_schema_version": DEPENDENCY_RUNTIME_SCHEMA_VERSION,
        "mode": "RUN",
        "destination": "data/raw/yahoo",
        "inventory_destination": "data/manifests/raw-inventory",
        "provider_id": "yahoo_finance",
        "client_library": "yfinance",
        "client_version": "1.7.0",
        "source_mapping_version": "mrie.yfinance.v1",
        "source_schema_version": "yahoo.finance.chart.v8.raw_json",
        "history_basis": "LATEST_REVISED_HISTORY",
        "licensing_status": "UNKNOWN",
        "universe_version_id": "mrie.core19.v1",
        "universe_sha256": _UNIVERSE_SHA256,
        "ordered_symbols": list(_CORE_SYMBOLS),
        "first_session": _HISTORY_START.isoformat(),
        "allowed_hosts": ["query2.finance.yahoo.com"],
        "allowed_path_prefixes": ["/v8/finance/chart/"],
        "logical_request_count": 19,
        "max_adapter_attempts_per_symbol": 3,
        "max_adapter_attempts_total": 57,
        "max_http_egresses_total": 57,
        "authority_consumption_hook": _AUTHORITY_HOOK,
        "disk_cache_policy": "DISABLED_IN_MEMORY_NO_PATH",
        "parent_snapshot_id": _PARENT_SNAPSHOT_ID,
        "parent_snapshot_manifest_sha256": _PARENT_SNAPSHOT_SHA256,
        "parent_inventory_id": _PARENT_INVENTORY_ID,
        "parent_inventory_aggregate_sha256": _PARENT_AGGREGATE_SHA256,
    }
    if any(authority.get(key) != value for key, value in fixed_values.items()):
        _refuse("the committed runtime authority semantic scope is not exact")
    if (
        authority.get("launcher_sha256") != hashlib.sha256(launcher_bytes).hexdigest().upper()
        or authority.get("python_executable_sha256") != expected_python_executable_sha256
        or authority.get("dependency_runtime_inventory_sha256")
        != expected_dependency_runtime_inventory_sha256
        or authority.get("python_runtime_identity_sha256")
        != expected_python_runtime_identity_sha256
    ):
        _refuse("the committed runtime authority does not bind this launcher/runtime")

    cutoff = _canonical_date(authority.get("cutoff"), label="authority cutoff")
    request_end = _canonical_date(authority.get("request_end"), label="authority request-end")
    if request_end != cutoff + timedelta(days=1) or not _is_xnys_session(cutoff):
        _refuse("the committed runtime authority history window is not exact")
    if (
        authority.get("snapshot_id") != f"snapshot-{run_id}"
        or authority.get("quality_manifest_id") != f"quality-{run_id}"
        or authority.get("request_manifest_ids")
        != [f"request-{run_id}-{symbol.casefold()}" for symbol in _CORE_SYMBOLS]
    ):
        _refuse("the committed runtime authority manifest identities are not exact")
    count = authority.get("xnys_session_count")
    if (
        type(count) is not int
        or count < 401
        or count != _xnys_session_count(_HISTORY_START, cutoff)
    ):
        _refuse("the committed runtime authority XNYS session count is not exact")
    if authority.get("plan_sha256") != _incremental_plan_sha256(
        run_id, _HISTORY_START, request_end
    ):
        _refuse("the committed runtime authority plan identity is not exact")

    retry = authority.get("retry_policy")
    if type(retry) is not dict or set(retry) != {
        "max_attempts",
        "base_backoff_seconds",
        "max_backoff_seconds",
        "jitter_seconds",
    }:
        _refuse("the committed runtime authority retry policy is invalid")
    if type(retry.get("max_attempts")) is not int or retry.get("max_attempts") != 3:
        _refuse("the committed runtime authority retry ceiling is invalid")
    integer_ranges: tuple[tuple[object, int, int], ...] = (
        (authority.get("max_response_bytes"), 1_024, 100_000_000),
        (authority.get("max_requests_per_minute"), 1, 60),
    )
    for integer_value, integer_minimum, integer_maximum in integer_ranges:
        if (
            type(integer_value) is not int
            or integer_value < integer_minimum
            or integer_value > integer_maximum
        ):
            _refuse("the committed runtime authority numeric policy is invalid")
    float_ranges: tuple[tuple[object, float, float], ...] = (
        (authority.get("read_timeout_seconds"), 0.0, 60.0),
        (retry.get("base_backoff_seconds"), 0.0, 60.0),
        (retry.get("max_backoff_seconds"), 0.0, 300.0),
        (retry.get("jitter_seconds"), 0.0, 10.0),
    )
    for float_value, float_minimum, float_maximum in float_ranges:
        if type(float_value) is not float or not math.isfinite(float_value):
            _refuse("the committed runtime authority numeric policy is invalid")
        if float_value < float_minimum or float_value > float_maximum:
            _refuse("the committed runtime authority numeric policy is invalid")
    if cast(float, authority["read_timeout_seconds"]) <= 0.0:
        _refuse("the committed runtime authority read timeout is invalid")
    if cast(float, retry["max_backoff_seconds"]) < cast(float, retry["base_backoff_seconds"]):
        _refuse("the committed runtime authority retry order is invalid")

    scope = {field: authority[field] for field in _EXECUTION_SCOPE_FIELDS}
    scope_sha256 = (
        hashlib.sha256(
            json.dumps(
                scope,
                allow_nan=False,
                ensure_ascii=True,
                separators=(",", ":"),
                sort_keys=True,
            ).encode("utf-8")
        )
        .hexdigest()
        .upper()
    )
    if authority.get("execution_scope_sha256") != scope_sha256:
        _refuse("the committed runtime authority execution-scope hash is invalid")

    review_fixed: Mapping[str, object] = {
        "schema_version": "mrie.ir_r1_independent_review.v1",
        "checkpoint_id": "IR-R1",
        "review_type": "FRESH_INDEPENDENT_PRE_EXECUTION",
        "decision": "APPROVE",
        "accepted_design_commit": _ACCEPTED_DESIGN_COMMIT,
        "complete_gate": "PASS",
        "fixture_rehearsal": "PASS",
        "p1_findings": 0,
        "p2_findings": 0,
        "p3_findings": 0,
    }
    user_fixed: Mapping[str, object] = {
        "schema_version": "mrie.ir_r1_user_authorization.v1",
        "checkpoint_id": "IR-R1",
        "decision": "EXPLICITLY_AUTHORIZED",
        "state": "AUTHORIZED_UNCONSUMED",
        "action_count": 1,
        "authority_consumption_hook": _AUTHORITY_HOOK,
    }
    if any(review.get(key) != value for key, value in review_fixed.items()) or any(
        user.get(key) != value for key, value in user_fixed.items()
    ):
        _refuse("the committed review or user authorization semantics are invalid")
    review_hash_fields = (
        "implementation_surface_sha256",
        "execution_scope_sha256",
    )
    review_commit = review.get("implementation_commit")
    if (
        type(review_commit) is not str
        or _COMMIT_PATTERN.fullmatch(review_commit) is None
        or any(not _is_sha256(review.get(name)) for name in review_hash_fields)
        or not _is_sha256(user.get("execution_scope_sha256"))
    ):
        _refuse("the committed review or user authorization identity is invalid")
    reviewed_at = _canonical_utc_datetime(review.get("reviewed_at"), label="review")
    authorized_at = _canonical_utc_datetime(
        authority.get("authorized_at"), label="runtime authority"
    )
    user_authorized_at = _canonical_utc_datetime(
        user.get("authorized_at"), label="user authorization"
    )
    current = datetime.now(UTC) if now is None else now.astimezone(UTC)
    if authorized_at > current:
        _refuse("the committed runtime authority time is in the future")
    if (
        hashlib.sha256(review_bytes).hexdigest().upper()
        != authority["independent_review_record_sha256"]
        or hashlib.sha256(user_authorization_bytes).hexdigest().upper()
        != authority["authorization_record_sha256"]
        or review["implementation_commit"] != authority["implementation_commit"]
        or review["implementation_surface_sha256"] != authority["implementation_surface_sha256"]
        or review["execution_scope_sha256"] != scope_sha256
        or user["execution_scope_sha256"] != scope_sha256
        or user["authority_consumption_hook"] != authority["authority_consumption_hook"]
        or user_authorized_at != authorized_at
        or reviewed_at > authorized_at
    ):
        _refuse("the committed authority, review, and user records do not reconcile")
    return authority


def _validate_predependency_implementation_surface(
    root: Path,
    authority: Mapping[str, object],
) -> None:
    """Prove reviewed Git lineage and the full non-governance surface pre-import."""
    implementation = authority.get("implementation_commit")
    expected_surface_sha256 = authority.get("implementation_surface_sha256")
    if type(implementation) is not str or type(expected_surface_sha256) is not str:
        _refuse("the reviewed implementation identity is invalid")
    head = _decode_git_line(_git(root, "rev-parse", "HEAD"), label="Git HEAD").casefold()
    if (
        head == implementation
        or _decode_git_line(
            _git(root, "cat-file", "-t", implementation),
            label="implementation object type",
        )
        != "commit"
        or _decode_git_line(
            _git(root, "merge-base", implementation, head),
            label="implementation merge base",
        ).casefold()
        != implementation
    ):
        _refuse("the reviewed implementation is not a strict ancestor of governance")

    implementation_tree = _tree_entries(root, implementation)
    head_tree = _tree_entries(root, head)
    if any(path in implementation_tree for path in _POST_IMPLEMENTATION_RUNTIME_RECORD_PATHS):
        _refuse("runtime authority records must postdate the reviewed implementation")
    implementation_surface = {
        path: entry
        for path, entry in implementation_tree.items()
        if path not in _MUTABLE_GOVERNANCE_PATHS
    }
    head_surface = {
        path: entry for path, entry in head_tree.items() if path not in _MUTABLE_GOVERNANCE_PATHS
    }
    if implementation_surface != head_surface:
        _refuse("runtime code, configuration, or lock differs from independent review")

    surface: list[dict[str, object]] = []
    for path in sorted(implementation_surface):
        mode, object_id = implementation_surface[path]
        payload = _git(root, "cat-file", "blob", object_id)
        surface.append(
            {
                "byte_count": len(payload),
                "mode": mode,
                "path": path,
                "sha256": hashlib.sha256(payload).hexdigest().upper(),
            }
        )
    canonical = json.dumps(
        surface,
        allow_nan=False,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    if hashlib.sha256(canonical).hexdigest().upper() != expected_surface_sha256:
        _refuse("the reviewed implementation-surface SHA-256 is invalid")


def _validate_predependency_then_attest(
    root: Path,
    *,
    authority_bytes: bytes,
    review_bytes: bytes,
    user_authorization_bytes: bytes,
    current_phase_bytes: bytes,
    launcher_bytes: bytes,
    expected_command: str,
    expected_python_executable_sha256: str,
    expected_dependency_runtime_inventory_sha256: str,
    expected_python_runtime_identity_sha256: str,
) -> tuple[dict[str, object], DependencyRuntimeAttestation]:
    """Keep the complete dependency tree untouched until governance is valid."""
    authority = _validate_predependency_governance(
        authority_bytes=authority_bytes,
        review_bytes=review_bytes,
        user_authorization_bytes=user_authorization_bytes,
        current_phase_bytes=current_phase_bytes,
        launcher_bytes=launcher_bytes,
        expected_command=expected_command,
        expected_python_executable_sha256=expected_python_executable_sha256,
        expected_dependency_runtime_inventory_sha256=(expected_dependency_runtime_inventory_sha256),
        expected_python_runtime_identity_sha256=expected_python_runtime_identity_sha256,
    )
    _validate_predependency_implementation_surface(root, authority)
    return authority, attest_dependency_runtime(root)


def _parse_rehearsal_arguments(argv: Sequence[str]) -> tuple[str, str, str, bool]:
    values = tuple(argv)
    if len(values) not in {8, 9} or values[:2] != ("--mode", "REHEARSE"):
        _refuse("rehearsal arguments do not match the offline command shape")
    if (
        values[2:3] != ("--cutoff",)
        or values[4:5] != ("--run-id",)
        or values[6:7] != ("--destination",)
    ):
        _refuse("rehearsal arguments do not match the offline command shape")
    json_output = len(values) == 9
    if json_output and values[8] != "--json":
        _refuse("rehearsal arguments do not match the offline command shape")
    cutoff, run_id, destination = values[3], values[5], values[7]
    if not cutoff or not run_id or not destination:
        _refuse("rehearsal arguments do not match the offline command shape")
    return cutoff, run_id, destination, json_output


def _assert_isolated_interpreter() -> None:
    flags = sys.flags
    if (
        flags.isolated != 1
        or flags.no_site != 1
        or flags.dont_write_bytecode != 1
        or not bool(getattr(flags, "safe_path", False))
    ):
        _refuse("Python must use the exact -I -S -B -P isolation flags")
    if any(name == "mrie" or name.startswith("mrie.") for name in sys.modules):
        _refuse("MRIE was imported before the source-only gate")


def _direct_ancestor_identities(
    path: Path,
    root: Path,
) -> tuple[tuple[str, int, int, int], ...]:
    """Reject existing ancestor redirection and retain its lexical identity."""
    try:
        absolute_root = Path(os.path.abspath(root))
        absolute_path = Path(os.path.abspath(path))
        relative = absolute_path.relative_to(absolute_root)
    except (OSError, ValueError):
        _refuse("a runtime path is outside the exact project root")
    if not relative.parts or any(part in {"", ".", ".."} for part in relative.parts):
        _refuse("a runtime path is outside the exact project root")

    identities: list[tuple[str, int, int, int]] = []
    ancestor = absolute_root
    for component in relative.parts[:-1]:
        try:
            metadata = os.lstat(ancestor)
        except OSError:
            _refuse("a runtime path ancestor cannot be inspected")
        attributes = getattr(metadata, "st_file_attributes", 0)
        if not stat.S_ISDIR(metadata.st_mode) or bool(attributes & _REPARSE_ATTRIBUTE):
            _refuse("a runtime path ancestor is not a direct regular directory")
        identities.append(
            (
                os.path.normcase(str(ancestor)),
                metadata.st_dev,
                metadata.st_ino,
                metadata.st_mode,
            )
        )
        ancestor /= component

    try:
        metadata = os.lstat(ancestor)
    except OSError:
        _refuse("a runtime path ancestor cannot be inspected")
    attributes = getattr(metadata, "st_file_attributes", 0)
    if not stat.S_ISDIR(metadata.st_mode) or bool(attributes & _REPARSE_ATTRIBUTE):
        _refuse("a runtime path ancestor is not a direct regular directory")
    identities.append(
        (
            os.path.normcase(str(ancestor)),
            metadata.st_dev,
            metadata.st_ino,
            metadata.st_mode,
        )
    )
    return tuple(identities)


def _git_environment() -> dict[str, str]:
    """Build Git's environment from an exact host-essential allowlist."""
    environment = {
        name: value
        for name in _GIT_HOST_ENVIRONMENT_ALLOWLIST
        if (value := os.environ.get(name)) is not None
    }
    environment.update(_GIT_FIXED_ENVIRONMENT)
    return environment


def _validate_git_local_metadata(root: Path, git_directory: Path) -> None:
    """Refuse repository-local routes to external config or object stores."""
    config = _read_unique_regular(git_directory / "config", root)
    if (
        len(config) > _GIT_LOCAL_CONFIG_BYTES_LIMIT
        or config.startswith(b"\xef\xbb\xbf")
        or b"\x00" in config
    ):
        _refuse("the project-local Git configuration is invalid")
    try:
        decoded_config = config.decode("utf-8")
    except UnicodeDecodeError:
        _refuse("the project-local Git configuration is not canonical UTF-8")
    if _GIT_INCLUDE_SECTION_PATTERN.search(decoded_config) is not None:
        _refuse("external Git configuration includes are prohibited")

    prohibited_paths = (
        git_directory / "config.worktree",
        git_directory / "objects/info/alternates",
        git_directory / "objects/info/http-alternates",
    )
    for prohibited in prohibited_paths:
        _direct_ancestor_identities(prohibited, root)
        try:
            os.lstat(prohibited)
        except FileNotFoundError:
            continue
        except OSError:
            _refuse("Git redirection metadata cannot be inspected")
        _refuse("project-local Git redirection metadata is prohibited")


def _git(root: Path, *arguments: str) -> bytes:
    if not GIT_EXECUTABLE.is_file():
        _refuse("the exact Git executable is unavailable")
    absolute_root = Path(os.path.abspath(root))
    git_directory = absolute_root / ".git"
    _direct_ancestor_identities(git_directory, absolute_root)
    root_identity = _directory_identity(absolute_root)
    git_identity = _directory_identity(git_directory)
    _validate_git_local_metadata(absolute_root, git_directory)

    try:
        completed = subprocess.run(
            [
                str(GIT_EXECUTABLE),
                "--no-pager",
                "--literal-pathspecs",
                "--no-replace-objects",
                f"--git-dir={git_directory}",
                f"--work-tree={absolute_root}",
                "-c",
                "core.fsmonitor=false",
                "-c",
                "core.untrackedCache=false",
                "-c",
                f"core.hooksPath={os.devnull}",
                "-c",
                f"core.attributesFile={os.devnull}",
                "-c",
                f"core.excludesFile={os.devnull}",
                "-c",
                "core.autocrlf=false",
                "-c",
                "extensions.worktreeConfig=false",
                "-c",
                "protocol.allow=never",
                *arguments,
            ],
            cwd=absolute_root,
            env=_git_environment(),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            check=False,
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        _refuse("committed Git evidence could not be verified")
    if completed.returncode != 0:
        _refuse("committed Git evidence could not be verified")
    if (
        _directory_identity(absolute_root) != root_identity
        or _directory_identity(git_directory) != git_identity
    ):
        _refuse("the project-local Git namespace changed during verification")
    return completed.stdout


def _decode_git_line(payload: bytes, *, label: str) -> str:
    try:
        decoded = payload.decode("utf-8").strip()
    except UnicodeDecodeError:
        _refuse(f"{label} is not canonical UTF-8")
    if not decoded or "\x00" in decoded or "\n" in decoded or "\r" in decoded:
        _refuse(f"{label} is invalid")
    return decoded


def _tree_entries(root: Path, revision: str, *paths: str) -> dict[str, tuple[str, str]]:
    payload = _git(root, "ls-tree", "-rz", "--full-tree", revision, "--", *paths)
    entries: dict[str, tuple[str, str]] = {}
    for raw_entry in payload.split(b"\0"):
        if not raw_entry:
            continue
        try:
            header, raw_path = raw_entry.split(b"\t", 1)
            mode, kind, object_id = header.decode("ascii").split(" ")
            path = raw_path.decode("utf-8")
        except (UnicodeDecodeError, ValueError):
            _refuse("the committed runtime tree is invalid")
        relative = PurePosixPath(path)
        if (
            mode not in {"100644", "100755"}
            or kind != "blob"
            or len(object_id) != 40
            or any(character not in "0123456789abcdef" for character in object_id)
            or relative.is_absolute()
            or relative.as_posix() != path
            or ".." in relative.parts
            or path in entries
        ):
            _refuse("the committed runtime tree is invalid")
        entries[path] = (mode, object_id)
    return entries


def _read_unique_regular(path: Path, root: Path) -> bytes:
    try:
        before_ancestors = _direct_ancestor_identities(path, root)
        before = os.lstat(path)
        if (
            not stat.S_ISREG(before.st_mode)
            or before.st_nlink != 1
            or bool(getattr(before, "st_file_attributes", 0) & _REPARSE_ATTRIBUTE)
        ):
            _refuse("a runtime file lacks a unique regular-file identity")
        payload = path.read_bytes()
        after = os.lstat(path)
        after_ancestors = _direct_ancestor_identities(path, root)
    except (OSError, ValueError):
        _refuse("a runtime file cannot be read safely")
    if (
        before_ancestors != after_ancestors
        or before.st_mode != after.st_mode
        or before.st_dev != after.st_dev
        or before.st_ino != after.st_ino
        or before.st_size != after.st_size
        or after.st_size != len(payload)
        or after.st_nlink != 1
        or not stat.S_ISREG(after.st_mode)
        or bool(getattr(after, "st_file_attributes", 0) & _REPARSE_ATTRIBUTE)
    ):
        _refuse("a runtime file changed during verification")
    return payload


def _directory_identity(path: Path) -> tuple[int, int]:
    try:
        metadata = os.lstat(path)
    except OSError:
        _refuse("a runtime directory cannot be inspected")
    if not stat.S_ISDIR(metadata.st_mode) or bool(
        getattr(metadata, "st_file_attributes", 0) & _REPARSE_ATTRIBUTE
    ):
        _refuse("a runtime directory is not a direct regular directory")
    return metadata.st_dev, metadata.st_ino


def _metadata_identity(metadata: os.stat_result) -> tuple[int, int, int, int, int, int]:
    return (
        metadata.st_mode,
        metadata.st_dev,
        metadata.st_ino,
        metadata.st_size,
        metadata.st_nlink,
        metadata.st_mtime_ns,
    )


def _directory_metadata_identity(
    metadata: os.stat_result,
) -> tuple[int, int, int, int, int, int]:
    """Exclude only Windows' enumeration-dependent directory size."""
    return (
        metadata.st_mode,
        metadata.st_dev,
        metadata.st_ino,
        0,
        metadata.st_nlink,
        metadata.st_mtime_ns,
    )


@dataclass(slots=True)
class _WindowsFrozenStream:
    """Minimal owner for one CreateFileW handle opened with only FILE_SHARE_READ."""

    handle: int
    kernel32: Any
    closed: bool = False

    def identity(self) -> tuple[int, int, int, int, int, int]:
        """Return volume/file identity and stable size/link/time metadata."""
        information = _ByHandleFileInformation()
        get_information = getattr(self.kernel32, "GetFileInformationByHandle")  # noqa: B009
        get_information.argtypes = (
            ctypes.wintypes.HANDLE,
            ctypes.POINTER(_ByHandleFileInformation),
        )
        get_information.restype = ctypes.wintypes.BOOL
        if not get_information(
            ctypes.wintypes.HANDLE(self.handle),
            ctypes.byref(information),
        ):
            _refuse("a retained dependency runtime handle has no stable identity")
        file_index = (information.file_index_high << 32) | information.file_index_low
        byte_count = (information.file_size_high << 32) | information.file_size_low
        modified = (information.last_write_time_high << 32) | information.last_write_time_low
        return (
            information.volume_serial_number,
            file_index,
            information.file_attributes,
            byte_count,
            information.number_of_links,
            modified,
        )

    def read_bytes(self) -> bytes:
        """Read exact file bytes through the already identity-bound retained handle."""
        identity = self.identity()
        expected_size = identity[3]
        set_pointer = getattr(self.kernel32, "SetFilePointerEx")  # noqa: B009
        set_pointer.argtypes = (
            ctypes.wintypes.HANDLE,
            ctypes.c_longlong,
            ctypes.POINTER(ctypes.c_longlong),
            ctypes.wintypes.DWORD,
        )
        set_pointer.restype = ctypes.wintypes.BOOL
        if not set_pointer(
            ctypes.wintypes.HANDLE(self.handle),
            0,
            None,
            0,
        ):
            _refuse("a retained dependency runtime file could not be rewound")
        read_file = getattr(self.kernel32, "ReadFile")  # noqa: B009
        read_file.argtypes = (
            ctypes.wintypes.HANDLE,
            ctypes.c_void_p,
            ctypes.wintypes.DWORD,
            ctypes.POINTER(ctypes.wintypes.DWORD),
            ctypes.c_void_p,
        )
        read_file.restype = ctypes.wintypes.BOOL
        parts: list[bytes] = []
        remaining = expected_size
        while remaining:
            requested = min(remaining, 1_048_576)
            buffer = ctypes.create_string_buffer(requested)
            received = ctypes.wintypes.DWORD()
            if not read_file(
                ctypes.wintypes.HANDLE(self.handle),
                buffer,
                requested,
                ctypes.byref(received),
                None,
            ):
                _refuse("a retained dependency runtime file could not be read")
            count = int(received.value)
            if count < 1 or count > requested:
                _refuse("a retained dependency runtime file ended unexpectedly")
            parts.append(buffer.raw[:count])
            remaining -= count
        payload = b"".join(parts)
        if len(payload) != expected_size or self.identity() != identity:
            _refuse("a retained dependency runtime file changed while being read")
        return payload

    def close(self) -> None:
        if self.closed:
            return
        close_handle = getattr(self.kernel32, "CloseHandle")  # noqa: B009
        close_handle(ctypes.wintypes.HANDLE(self.handle))
        self.closed = True


class _ByHandleFileInformation(ctypes.Structure):
    _fields_ = (
        ("file_attributes", ctypes.wintypes.DWORD),
        ("creation_time_low", ctypes.wintypes.DWORD),
        ("creation_time_high", ctypes.wintypes.DWORD),
        ("last_access_time_low", ctypes.wintypes.DWORD),
        ("last_access_time_high", ctypes.wintypes.DWORD),
        ("last_write_time_low", ctypes.wintypes.DWORD),
        ("last_write_time_high", ctypes.wintypes.DWORD),
        ("volume_serial_number", ctypes.wintypes.DWORD),
        ("file_size_high", ctypes.wintypes.DWORD),
        ("file_size_low", ctypes.wintypes.DWORD),
        ("number_of_links", ctypes.wintypes.DWORD),
        ("file_index_high", ctypes.wintypes.DWORD),
        ("file_index_low", ctypes.wintypes.DWORD),
    )


def _open_frozen_windows_handle(path: Path, *, directory: bool) -> _WindowsFrozenStream:
    """Open a retained read handle that denies concurrent write/delete sharing."""
    if os.name != "nt":
        _refuse("the retained IR-R1 runtime guard requires Windows")
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    create_file = kernel32.CreateFileW
    create_file.argtypes = (
        ctypes.wintypes.LPCWSTR,
        ctypes.wintypes.DWORD,
        ctypes.wintypes.DWORD,
        ctypes.c_void_p,
        ctypes.wintypes.DWORD,
        ctypes.wintypes.DWORD,
        ctypes.wintypes.HANDLE,
    )
    create_file.restype = ctypes.wintypes.HANDLE
    desired_access = 0x0001 if directory else 0x80000000  # LIST_DIRECTORY / GENERIC_READ
    flags = 0x02000000 if directory else 0x08000000  # BACKUP_SEMANTICS / SEQUENTIAL_SCAN
    handle = create_file(
        str(path),
        desired_access,
        0x00000001,  # FILE_SHARE_READ only: no write or delete sharing
        None,
        3,  # OPEN_EXISTING
        flags,
        None,
    )
    value = ctypes.cast(handle, ctypes.c_void_p).value
    invalid = ctypes.c_void_p(-1).value
    if value is None or value == invalid:
        _refuse("a dependency runtime entry could not be retained read-only")
    return _WindowsFrozenStream(handle=value, kernel32=kernel32)


def _retain_runtime_entry(
    path: Path,
    *,
    directory: bool,
    expected_metadata: tuple[int, int, int, int, int, int],
) -> _RetainedRuntimeHandle:
    """Open and retain one exact entry, proving its path identity did not move."""
    stream = _open_frozen_windows_handle(path, directory=directory)
    verification_stream: _WindowsFrozenStream | None = None
    try:
        observed = os.lstat(path)
        if directory:
            if not stat.S_ISDIR(observed.st_mode) or bool(
                getattr(observed, "st_file_attributes", 0) & _REPARSE_ATTRIBUTE
            ):
                _refuse("a dependency runtime directory changed before it could be retained")
        elif (
            not stat.S_ISREG(observed.st_mode)
            or bool(getattr(observed, "st_file_attributes", 0) & _REPARSE_ATTRIBUTE)
            or observed.st_nlink != 1
        ):
            _refuse("a dependency runtime file changed before it could be retained")
        observed_identity = (
            _directory_metadata_identity(observed) if directory else _metadata_identity(observed)
        )
        if observed_identity != expected_metadata:
            _refuse("a dependency runtime entry changed before it could be retained")
        verification_stream = _open_frozen_windows_handle(path, directory=directory)
        if stream.identity() != verification_stream.identity():
            _refuse("a retained dependency runtime handle does not match its path")
    except OSError:
        stream.close()
        _refuse("a dependency runtime entry changed before it could be retained")
    except BaseException:
        stream.close()
        raise
    finally:
        if verification_stream is not None:
            verification_stream.close()
    return _RetainedRuntimeHandle(
        path=path,
        stream=stream,
        metadata_identity=expected_metadata,
        handle_identity=stream.identity(),
    )


def _runtime_tree_snapshot(
    project_root: Path,
    tree_root: Path,
) -> tuple[
    tuple[Path, ...],
    tuple[tuple[str, str, int, int, int, int, int, int], ...],
]:
    """Enumerate one direct tree without following aliases or ambiguous files."""
    try:
        tree_root.relative_to(project_root)
    except ValueError:
        _refuse("the dependency runtime tree escapes the project root")
    pending = [tree_root]
    files: list[Path] = []
    snapshots: dict[str, tuple[str, int, int, int, int, int, int]] = {}
    casefold_paths: dict[str, str] = {}

    def remember(
        relative: str,
        kind: str,
        metadata: os.stat_result,
    ) -> None:
        folded = relative.casefold()
        prior_path = casefold_paths.get(folded)
        if prior_path is not None and prior_path != relative:
            _refuse("the dependency runtime contains a case-fold path collision")
        casefold_paths[folded] = relative
        metadata_identity = (
            _directory_metadata_identity(metadata)
            if kind == "DIRECTORY"
            else _metadata_identity(metadata)
        )
        identity = (kind, *metadata_identity)
        prior_identity = snapshots.get(relative)
        if prior_identity is not None and prior_identity != identity:
            _refuse("a dependency runtime entry changed during enumeration")
        snapshots[relative] = identity

    while pending:
        directory = pending.pop()
        try:
            before = os.lstat(directory)
            relative_directory = directory.relative_to(project_root).as_posix()
        except (OSError, ValueError):
            _refuse("a dependency runtime directory cannot be inspected")
        if not stat.S_ISDIR(before.st_mode) or bool(
            getattr(before, "st_file_attributes", 0) & _REPARSE_ATTRIBUTE
        ):
            _refuse("a dependency runtime directory is not direct and regular")
        remember(relative_directory, "DIRECTORY", before)
        try:
            with os.scandir(directory) as iterator:
                entries = tuple(iterator)
        except OSError:
            _refuse("the dependency runtime cannot be enumerated")
        for entry in sorted(entries, key=lambda item: (item.name.casefold(), item.name)):
            try:
                metadata = entry.stat(follow_symlinks=False)
                path = Path(entry.path)
                relative = path.relative_to(project_root).as_posix()
            except (OSError, ValueError):
                _refuse("a dependency runtime entry cannot be inspected")
            if bool(getattr(metadata, "st_file_attributes", 0) & _REPARSE_ATTRIBUTE):
                _refuse("the dependency runtime contains a reparse point")
            if stat.S_ISDIR(metadata.st_mode):
                try:
                    direct_metadata = os.lstat(path)
                except OSError:
                    _refuse("a dependency runtime directory cannot be inspected")
                if not stat.S_ISDIR(direct_metadata.st_mode) or bool(
                    getattr(direct_metadata, "st_file_attributes", 0) & _REPARSE_ATTRIBUTE
                ):
                    _refuse("a dependency runtime directory is not direct and regular")
                remember(relative, "DIRECTORY", direct_metadata)
                pending.append(path)
            elif stat.S_ISREG(metadata.st_mode):
                try:
                    direct_metadata = os.lstat(path)
                except OSError:
                    _refuse("a dependency runtime file cannot be inspected")
                if (
                    not stat.S_ISREG(direct_metadata.st_mode)
                    or bool(getattr(direct_metadata, "st_file_attributes", 0) & _REPARSE_ATTRIBUTE)
                    or direct_metadata.st_nlink != 1
                ):
                    _refuse("a dependency runtime file has an unsafe hard-link identity")
                remember(relative, "FILE", direct_metadata)
                files.append(path)
            else:
                _refuse("the dependency runtime contains a special file")
        try:
            after = os.lstat(directory)
        except OSError:
            _refuse("a dependency runtime directory changed during enumeration")
        if (
            not stat.S_ISDIR(after.st_mode)
            or bool(getattr(after, "st_file_attributes", 0) & _REPARSE_ATTRIBUTE)
            or _directory_metadata_identity(before) != _directory_metadata_identity(after)
        ):
            _refuse("a dependency runtime directory changed during enumeration")
    ordered_files = tuple(sorted(files, key=lambda path: path.relative_to(project_root).as_posix()))
    ordered_snapshot = tuple(
        (relative, *identity)
        for relative, identity in sorted(snapshots.items(), key=lambda item: item[0])
    )
    return ordered_files, ordered_snapshot


def _canonical_dependency_inventory_sha256(
    inventory: Sequence[tuple[str, int, str]],
) -> str:
    entries = tuple(inventory)
    canonical: list[dict[str, object]] = []
    paths: list[str] = []
    folded_paths: set[str] = set()
    required_fixed = {
        PYTHON_EXECUTABLE_RELATIVE_PATH.as_posix(),
        PYVENV_CONFIG_RELATIVE_PATH.as_posix(),
    }
    venv_prefix = VENV_RELATIVE_PATH.as_posix() + "/"
    for entry in entries:
        if type(entry) is not tuple or len(entry) != 3:
            _refuse("the dependency runtime inventory entry is invalid")
        relative, byte_count, sha256 = entry
        path = PurePosixPath(relative) if type(relative) is str else PurePosixPath(".")
        if (
            type(relative) is not str
            or path.as_posix() != relative
            or path.is_absolute()
            or ".." in path.parts
            or not relative.startswith(venv_prefix)
            or type(byte_count) is not int
            or byte_count < 0
            or type(sha256) is not str
            or len(sha256) != 64
            or any(character not in _SHA256_HEX for character in sha256)
            or relative.casefold() in folded_paths
        ):
            _refuse("the dependency runtime inventory entry is invalid or ambiguous")
        folded_paths.add(relative.casefold())
        paths.append(relative)
        canonical.append(
            {
                "path": relative,
                "byte_count": byte_count,
                "sha256": sha256,
            }
        )
    if paths != sorted(paths) or set(required_fixed) - set(paths):
        _refuse("the dependency runtime inventory is incomplete or non-canonical")
    payload = json.dumps(
        {
            "schema_version": DEPENDENCY_RUNTIME_SCHEMA_VERSION,
            "files": canonical,
        },
        allow_nan=False,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest().upper()


def _python_runtime_identity_sha256(
    root: Path,
    inventory: Sequence[tuple[str, int, str]],
) -> str:
    expected_executable = root / Path(PYTHON_EXECUTABLE_RELATIVE_PATH)
    try:
        current_executable = Path(os.path.abspath(sys.executable))
    except (OSError, TypeError, ValueError):
        _refuse("the Python runtime executable identity is invalid")
    if os.path.normcase(str(current_executable)) != os.path.normcase(str(expected_executable)):
        _refuse("the Python runtime is outside the project-local executable")
    by_path = {relative: (byte_count, sha256) for relative, byte_count, sha256 in inventory}
    executable = by_path.get(PYTHON_EXECUTABLE_RELATIVE_PATH.as_posix())
    pyvenv = by_path.get(PYVENV_CONFIG_RELATIVE_PATH.as_posix())
    implementation = sys.implementation
    implementation_version = implementation.version
    if (
        executable is None
        or pyvenv is None
        or implementation.name != "cpython"
        or type(implementation.cache_tag) is not str
        or not implementation.cache_tag
    ):
        _refuse("the Python runtime identity is incomplete")
    identity = {
        "schema_version": PYTHON_RUNTIME_SCHEMA_VERSION,
        "implementation": implementation.name,
        "implementation_version": {
            "major": implementation_version.major,
            "minor": implementation_version.minor,
            "micro": implementation_version.micro,
            "releaselevel": implementation_version.releaselevel,
            "serial": implementation_version.serial,
        },
        "cache_tag": implementation.cache_tag,
        "hexversion": sys.hexversion,
        "version": sys.version,
        "platform": sys.platform,
        "byteorder": sys.byteorder,
        "pointer_bits": sys.maxsize.bit_length() + 1,
        "api_version": sys.api_version,
        "executable": {
            "path": PYTHON_EXECUTABLE_RELATIVE_PATH.as_posix(),
            "byte_count": executable[0],
            "sha256": executable[1],
        },
        "pyvenv_config": {
            "path": PYVENV_CONFIG_RELATIVE_PATH.as_posix(),
            "byte_count": pyvenv[0],
            "sha256": pyvenv[1],
        },
    }
    payload = json.dumps(
        identity,
        allow_nan=False,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest().upper()


def attest_dependency_runtime(root: Path) -> DependencyRuntimeAttestation:
    """Inventory `.venv` once and retain exact existing object identities."""
    if not isinstance(root, Path) or not root.is_absolute():
        _refuse("the dependency runtime root is invalid")
    root_identity = _directory_identity(root)
    venv_root = root / Path(VENV_RELATIVE_PATH)
    files, tree_before = _runtime_tree_snapshot(root, venv_root)
    folded = [path.relative_to(root).as_posix().casefold() for path in files]
    if len(folded) != len(set(folded)):
        _refuse("the dependency runtime contains a case-fold path collision")
    retained: list[_RetainedRuntimeHandle] = []
    ownership_transferred = False
    try:
        for relative, kind, mode, device, inode, size, links, modified_ns in sorted(
            tree_before,
            key=lambda item: (item[1] != "DIRECTORY", item[0]),
        ):
            retained.append(
                _retain_runtime_entry(
                    root / Path(PurePosixPath(relative)),
                    directory=kind == "DIRECTORY",
                    expected_metadata=(mode, device, inode, size, links, modified_ns),
                )
            )
        retained_by_path = {item.path: item for item in retained}
        inventory_items: list[tuple[str, int, str]] = []
        for path in files:
            retained_file = retained_by_path.get(path)
            stream = None if retained_file is None else retained_file.stream
            if type(stream) is not _WindowsFrozenStream:
                _refuse("a dependency runtime file lacks its retained handle")
            payload = stream.read_bytes()
            inventory_items.append(
                (
                    path.relative_to(root).as_posix(),
                    len(payload),
                    hashlib.sha256(payload).hexdigest().upper(),
                )
            )
        inventory = tuple(inventory_items)
        files_after, tree_after = _runtime_tree_snapshot(root, venv_root)
        if (
            _directory_identity(root) != root_identity
            or tree_after != tree_before
            or tuple(path.relative_to(root).as_posix() for path in files_after)
            != tuple(path.relative_to(root).as_posix() for path in files)
        ):
            _refuse("the dependency runtime changed during verification")
        inventory_sha256 = _canonical_dependency_inventory_sha256(inventory)
        by_path = {relative: sha256 for relative, _byte_count, sha256 in inventory}
        python_executable_sha256 = by_path[PYTHON_EXECUTABLE_RELATIVE_PATH.as_posix()]
        guard = DependencyRuntimeGuard(
            root=root,
            inventory=inventory,
            tree_snapshot=tree_before,
            retained=tuple(retained),
        )
        attestation = DependencyRuntimeAttestation(
            schema_version=DEPENDENCY_RUNTIME_SCHEMA_VERSION,
            inventory=inventory,
            inventory_sha256=inventory_sha256,
            python_executable_sha256=python_executable_sha256,
            python_identity_sha256=_python_runtime_identity_sha256(root, inventory),
            guard=guard,
        )
        ownership_transferred = True
        return attestation
    finally:
        if not ownership_transferred:
            for handle in reversed(retained):
                handle.close()


def validate_dependency_runtime(
    root: Path,
    expected: DependencyRuntimeAttestation,
) -> None:
    """Recompute the executable environment and require the original exact proof."""
    if type(expected) is not DependencyRuntimeAttestation:
        _refuse("the expected dependency runtime attestation is invalid")
    observed = attest_dependency_runtime(root)
    try:
        if observed != expected:
            _refuse("the dependency runtime changed after attestation")
    finally:
        observed.close()


def canonical_dependency_runtime_report(
    attestation: DependencyRuntimeAttestation,
) -> str:
    """Return the deterministic read-only freeze report for future review."""
    if type(attestation) is not DependencyRuntimeAttestation:
        _refuse("the dependency runtime report input is invalid")
    report = {
        "schema_version": attestation.schema_version,
        "file_count": len(attestation.inventory),
        "byte_total": sum(item[1] for item in attestation.inventory),
        "inventory_sha256": attestation.inventory_sha256,
        "python_executable_sha256": attestation.python_executable_sha256,
        "python_identity_sha256": attestation.python_identity_sha256,
        "files": [
            {"path": path, "byte_count": byte_count, "sha256": sha256}
            for path, byte_count, sha256 in attestation.inventory
        ],
    }
    return json.dumps(
        report,
        allow_nan=False,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    )


def _verified_head_bytes(
    root: Path,
    path: str,
    tree: Mapping[str, tuple[str, str]],
) -> bytes:
    entry = tree.get(path)
    if entry is None:
        _refuse("a required runtime file is not committed")
    expected = _git(root, "cat-file", "blob", entry[1])
    observed = _read_unique_regular(root / Path(PurePosixPath(path)), root)
    if observed != expected:
        _refuse("runtime bytes differ from the committed source")
    return expected


def _walk_source_tree(source_root: Path) -> tuple[Path, ...]:
    pending = [source_root]
    files: list[Path] = []
    while pending:
        directory = pending.pop()
        before = _directory_identity(directory)
        try:
            entries = tuple(os.scandir(directory))
        except OSError:
            _refuse("the runtime source inventory cannot be enumerated")
        for entry in entries:
            try:
                metadata = entry.stat(follow_symlinks=False)
            except OSError:
                _refuse("the runtime source inventory cannot be inspected")
            if bool(getattr(metadata, "st_file_attributes", 0) & _REPARSE_ATTRIBUTE):
                _refuse("the runtime source inventory contains a reparse point")
            path = Path(entry.path)
            if stat.S_ISDIR(metadata.st_mode):
                pending.append(path)
            elif stat.S_ISREG(metadata.st_mode):
                files.append(path)
            else:
                _refuse("the runtime source inventory contains a special file")
        if _directory_identity(directory) != before:
            _refuse("a runtime source directory changed during enumeration")
    return tuple(files)


def reject_importable_source_shadows(
    root: Path,
    tracked_source_paths: Sequence[str],
) -> None:
    """Reject extension modules and untracked Python source before any MRIE import."""
    expected = set(tracked_source_paths)
    if not expected or len(expected) != len(tuple(tracked_source_paths)):
        _refuse("the tracked source inventory is invalid")
    for path in _walk_source_tree(root / "src"):
        relative = path.relative_to(root).as_posix()
        name = path.name.casefold()
        if any(name.endswith(suffix) for suffix in _IMPORTABLE_EXTENSION_SUFFIXES):
            _refuse("an importable extension-module shadow exists in the source tree")
        if any(name.endswith(suffix) for suffix in _BYTECODE_SUFFIXES):
            _refuse("a bytecode shadow exists in the source tree")
        if relative.startswith("src/mrie/") and name.endswith(".py") and relative not in expected:
            _refuse("an untracked MRIE source module exists in the source tree")


class _VerifiedMemorySourceLoader(importlib.abc.Loader):
    """Execute one verified source blob and carry its runtime attestation."""

    def __init__(
        self,
        fullname: str,
        path: Path,
        payload: bytes,
        attestation: tuple[str, str, str, str, str, str],
    ) -> None:
        self._fullname = fullname
        self._path = path
        self._payload = payload
        self.mrie_source_only_attestation = attestation

    def create_module(self, spec: importlib.machinery.ModuleSpec) -> None:
        del spec
        return None

    def exec_module(self, module: ModuleType) -> None:
        code: CodeType = compile(
            self._payload,
            str(self._path),
            "exec",
            dont_inherit=True,
        )
        exec(code, vars(module))


class _VerifiedDependencyLoader(importlib.abc.Loader):
    """Wrap one normal loader while a retained handle freezes its exact origin."""

    def __init__(
        self,
        fullname: str,
        origin: Path,
        delegate: importlib.abc.Loader,
        guard: DependencyRuntimeGuard,
        register_pseudo_modules: _PseudoModuleRegistrar,
    ) -> None:
        self._fullname = fullname
        self._origin = origin
        self._delegate = delegate
        self._guard = guard
        self._register_pseudo_modules = register_pseudo_modules
        self._is_native_extension = type(delegate) is importlib.machinery.ExtensionFileLoader
        self._extension_descendant_baseline: dict[str, object] | None = None
        self._created_extension_module: ModuleType | None = None
        self._extension_load_finalized = False
        self.mrie_dependency_runtime_attestation = guard.exact_file_attestation(origin)

    def create_module(self, spec: importlib.machinery.ModuleSpec) -> ModuleType | None:
        if self._is_native_extension:
            if self._extension_descendant_baseline is not None:
                _refuse("a frozen extension loader was reused during module creation")
            prefix = self._fullname + "."
            self._extension_descendant_baseline = {
                name: candidate
                for name, candidate in tuple(sys.modules.items())
                if type(name) is str and name.startswith(prefix)
            }
            if self._extension_descendant_baseline:
                first_name = sorted(self._extension_descendant_baseline)[0]
                _set_live_dependency_failure_detail(
                    module_name=first_name,
                    relative_path=self.mrie_dependency_runtime_attestation[1],
                )
                _refuse("a frozen extension namespace was pre-seeded")
        create = getattr(self._delegate, "create_module", None)
        if callable(create):
            created = create(spec)
            if created is not None and not isinstance(created, ModuleType):
                _refuse("a frozen dependency loader created an invalid module")
            if self._is_native_extension:
                self._created_extension_module = created
            return created
        return None

    def exec_module(self, module: ModuleType) -> None:
        if self._is_native_extension and (
            self._extension_descendant_baseline is None or self._extension_load_finalized
        ):
            _refuse("a frozen extension loader lifecycle is invalid")
        if (
            self._is_native_extension
            and self._created_extension_module is not None
            and self._created_extension_module is not module
        ):
            _refuse("a frozen extension loader changed its parent module object")
        self._guard.validate_file(self._origin)
        execute = getattr(self._delegate, "exec_module", None)
        if not callable(execute):
            _refuse("a frozen dependency loader cannot execute its module")
        execute(module)
        self._guard.validate_file(self._origin)
        vars(module)["__mrie_dependency_runtime_attestation__"] = (
            self.mrie_dependency_runtime_attestation
        )
        if self._is_native_extension:
            baseline = self._extension_descendant_baseline
            if baseline is None:
                _refuse("a frozen extension loader lifecycle is invalid")
            self._register_pseudo_modules(
                self._fullname,
                self._origin,
                module,
                self.mrie_dependency_runtime_attestation,
                MappingProxyType(dict(baseline)),
            )
            self._extension_load_finalized = True

    def __getattr__(self, name: str) -> object:
        return getattr(self._delegate, name)


class ExactDependencyFinder(importlib.abc.MetaPathFinder):
    """Mediate every import resolved from the complete retained `.venv` tree."""

    def __init__(self, root: Path, guard: DependencyRuntimeGuard) -> None:
        self._root = root
        self._venv_root = root / Path(VENV_RELATIVE_PATH)
        self._site_root = root / Path(SITE_PACKAGES_RELATIVE_PATH)
        self._guard = guard
        self._owner: ExactMrieSourceFinder | None = None
        self._expected_sys_path: tuple[str, ...] | None = None
        self._verified_extension_children: dict[str, _VerifiedDependencyPseudoModule] = {}

    @staticmethod
    def _is_within(path: Path, root: Path) -> bool:
        try:
            path.relative_to(root)
        except ValueError:
            return False
        return True

    def _trusted_host_origin(self, path: Path) -> bool:
        roots = {
            Path(os.path.abspath(sys.base_prefix)),
            Path(os.path.abspath(sys.base_exec_prefix)),
        }
        return any(self._is_within(path, root) for root in roots)

    def activate(self, owner: ExactMrieSourceFinder) -> None:
        if self._owner is not None or owner is None:
            _refuse("the dependency import guard cannot be rebound")
        self._owner = owner
        self._expected_sys_path = tuple(sys.path)

    def _validate_search_path(self, value: object) -> None:
        if type(value) is not str:
            _refuse("a dependency import search path is invalid")
        path = Path(os.path.abspath(value))
        if self._is_within(path, self._venv_root):
            self._guard.validate_directory(path)
        elif not self._trusted_host_origin(path):
            _refuse("a dependency import search path is outside the frozen runtime")

    @staticmethod
    def _same_path(left: Path | str, right: Path | str) -> bool:
        try:
            left_path = os.path.normcase(os.path.abspath(left))
            right_path = os.path.normcase(os.path.abspath(right))
        except (OSError, TypeError, ValueError):
            return False
        return left_path == right_path

    def _register_extension_pseudo_modules(
        self,
        parent_name: str,
        origin: Path,
        parent: ModuleType,
        attestation: tuple[str, str, int, str],
        baseline: Mapping[str, object],
    ) -> None:
        """Bind native-created direct children only after exact parent execution."""
        parent_namespace = vars(parent)
        parent_spec = parent_namespace.get("__spec__")
        parent_loader = getattr(parent_spec, "loader", None)
        expected_attestation = self._guard.exact_file_attestation(origin)
        if (
            type(parent_name) is not str
            or not parent_name
            or type(parent) is not ModuleType
            or not origin.name.casefold().endswith(_IMPORTABLE_EXTENSION_SUFFIXES)
            or attestation != expected_attestation
            or parent_namespace.get("__name__") != parent_name
            or not self._same_path(parent_namespace.get("__file__", ""), origin)
            or type(parent_spec) is not importlib.machinery.ModuleSpec
            or parent_spec.name != parent_name
            or type(parent_loader) is not _VerifiedDependencyLoader
            or parent_loader.mrie_dependency_runtime_attestation != attestation
            or parent_namespace.get("__mrie_dependency_runtime_attestation__") != attestation
            or sys.modules.get(parent_name) is not parent
        ):
            _set_live_dependency_failure_detail(
                module_name=parent_name,
                relative_path=expected_attestation[1],
            )
            _refuse("a frozen extension parent lacks exact runtime attestation")

        prefix = parent_name + "."
        for name, candidate in tuple(sys.modules.items()):
            if type(name) is not str or not name.startswith(prefix):
                continue
            child_name = name[len(prefix) :]
            if name in baseline or type(candidate) is not ModuleType:
                _set_live_dependency_failure_detail(
                    module_name=name,
                    relative_path=attestation[1],
                )
                _refuse("a native dependency child was not created by its parent")
            namespace = vars(candidate)
            module_file = namespace.get("__file__")
            child_spec = namespace.get("__spec__")
            child_loader = getattr(child_spec, "loader", None)
            normally_attested = False
            if type(module_file) is str:
                module_path = Path(os.path.abspath(module_file))
                if self._is_within(module_path, self._venv_root):
                    child_attestation = self._guard.exact_file_attestation(module_path)
                    normally_attested = (
                        type(child_spec) is importlib.machinery.ModuleSpec
                        and type(child_loader) is _VerifiedDependencyLoader
                        and namespace.get("__mrie_dependency_runtime_attestation__")
                        == child_attestation
                        and child_loader.mrie_dependency_runtime_attestation == child_attestation
                        and child_spec.name == name
                        and sys.modules.get(name) is candidate
                    )
            if normally_attested:
                continue
            is_same_origin_pseudo_module = (
                type(module_file) is str
                and self._same_path(module_file, origin)
                and namespace.get("__spec__") is None
                and namespace.get("__loader__") is None
                and namespace.get("__package__") is None
            )
            if (
                not is_same_origin_pseudo_module
                or "." in child_name
                or not child_name
                or not child_name.isascii()
                or not child_name.isidentifier()
                or namespace.get("__name__") != name
                or parent_namespace.get(child_name) is not candidate
                or name in self._verified_extension_children
            ):
                _set_live_dependency_failure_detail(
                    module_name=name,
                    relative_path=attestation[1],
                )
                _refuse("a native dependency child lacks exact parent binding")
            self._verified_extension_children[name] = _VerifiedDependencyPseudoModule(
                name=name,
                parent_name=parent_name,
                child_name=child_name,
                module=candidate,
                parent=parent,
                origin=origin,
                attestation=attestation,
            )

    def _is_valid_extension_pseudo_module(
        self,
        name: str,
        candidate: ModuleType,
        expected: tuple[str, str, int, str],
    ) -> bool:
        record = self._verified_extension_children.get(name)
        if record is None or record.module is not candidate or record.attestation != expected:
            return False
        parent = sys.modules.get(record.parent_name)
        if type(parent) is not ModuleType or parent is not record.parent:
            return False
        parent_namespace = vars(parent)
        parent_spec = parent_namespace.get("__spec__")
        parent_loader = getattr(parent_spec, "loader", None)
        namespace = vars(candidate)
        current_attestation = self._guard.exact_file_attestation(record.origin)
        return (
            current_attestation == expected
            and name == record.name == f"{record.parent_name}.{record.child_name}"
            and sys.modules.get(name) is candidate
            and record.child_name.isascii()
            and record.child_name.isidentifier()
            and namespace.get("__name__") == name
            and self._same_path(namespace.get("__file__", ""), record.origin)
            and namespace.get("__spec__") is None
            and namespace.get("__loader__") is None
            and namespace.get("__package__") is None
            and parent_namespace.get(record.child_name) is candidate
            and parent_namespace.get("__name__") == record.parent_name
            and self._same_path(parent_namespace.get("__file__", ""), record.origin)
            and type(parent_spec) is importlib.machinery.ModuleSpec
            and parent_spec.name == record.parent_name
            and type(parent_loader) is _VerifiedDependencyLoader
            and parent_loader.mrie_dependency_runtime_attestation == expected
            and parent_namespace.get("__mrie_dependency_runtime_attestation__") == expected
        )

    def find_spec(
        self,
        fullname: str,
        path: object = None,
        target: object = None,
    ) -> importlib.machinery.ModuleSpec | None:
        if path is not None:
            if not isinstance(path, Sequence) or isinstance(path, str | bytes):
                _refuse("a dependency package search path is invalid")
            for entry in path:
                self._validate_search_path(entry)
        if target is not None and type(target) is not ModuleType:
            _refuse("a dependency import target is invalid")
        spec = importlib.machinery.PathFinder.find_spec(fullname, path, target)
        if spec is None:
            return None
        locations = spec.submodule_search_locations
        if locations is not None:
            for location in tuple(locations):
                self._validate_search_path(location)
        origin = spec.origin
        if origin in {None, "built-in", "frozen"}:
            return spec
        if type(origin) is not str:
            _refuse("a dependency module origin is invalid")
        origin_path = Path(os.path.abspath(origin))
        if self._is_within(origin_path, self._venv_root):
            self._guard.validate_file(origin_path)
            loader = spec.loader
            if not isinstance(loader, importlib.abc.Loader):
                _refuse("a project-local dependency module lacks a governed loader")
            spec.loader = _VerifiedDependencyLoader(
                fullname,
                origin_path,
                loader,
                self._guard,
                self._register_extension_pseudo_modules,
            )
            return spec
        if self._is_within(origin_path, self._root) or not self._trusted_host_origin(origin_path):
            _refuse("a dependency module origin is outside the frozen runtime")
        return spec

    def validate_loaded_modules(self) -> None:
        """Lightweight loaded-module and retained-handle validation; no tree scan/hash."""
        if (
            self._owner is None
            or self._expected_sys_path is None
            or len(sys.meta_path) < 2
            or sys.meta_path[0] is not self._owner
            or sys.meta_path[1] is not self
            or tuple(sys.path) != self._expected_sys_path
        ):
            _refuse("the frozen dependency import boundary changed")
        self._guard.lightweight_validate()
        for name, candidate in tuple(sys.modules.items()):
            if type(name) is not str or type(candidate) is not ModuleType:
                continue
            module_file = vars(candidate).get("__file__")
            if type(module_file) is not str:
                continue
            module_path = Path(os.path.abspath(module_file))
            if not self._is_within(module_path, self._venv_root):
                continue
            relative, byte_count, sha256 = self._guard.validate_file(module_path)
            expected = (
                DEPENDENCY_RUNTIME_SCHEMA_VERSION,
                relative,
                byte_count,
                sha256,
            )
            spec = vars(candidate).get("__spec__")
            loader = getattr(spec, "loader", None)
            normally_attested = (
                type(spec) is importlib.machinery.ModuleSpec
                and type(loader) is _VerifiedDependencyLoader
                and vars(candidate).get("__mrie_dependency_runtime_attestation__") == expected
                and loader.mrie_dependency_runtime_attestation == expected
                and type(spec.name) is str
                and sys.modules.get(spec.name) is candidate
            )
            if not normally_attested and not self._is_valid_extension_pseudo_module(
                name,
                candidate,
                expected,
            ):
                _set_live_dependency_failure_detail(
                    module_name=name,
                    relative_path=relative,
                )
                _refuse("a loaded project-local dependency lacks exact runtime attestation")
        for name, record in tuple(self._verified_extension_children.items()):
            expected = self._guard.exact_file_attestation(record.origin)
            if not self._is_valid_extension_pseudo_module(name, record.module, expected):
                _set_live_dependency_failure_detail(
                    module_name=name,
                    relative_path=record.attestation[1],
                )
                _refuse("a registered native dependency child changed")


class ExactMrieSourceFinder(importlib.abc.MetaPathFinder):
    """Bind every ``mrie`` import to one verified, attested source blob."""

    def __init__(
        self,
        root: Path,
        sources: Mapping[str, bytes],
        *,
        launcher_sha256: str,
        bootstrap_attestation_sha256: str | None = None,
        dependency_runtime: DependencyRuntimeAttestation | None = None,
    ) -> None:
        if (
            type(launcher_sha256) is not str
            or len(launcher_sha256) != 64
            or any(character not in _SHA256_HEX for character in launcher_sha256)
        ):
            _refuse("the verified launcher identity is invalid")
        if bootstrap_attestation_sha256 is not None and (
            type(bootstrap_attestation_sha256) is not str
            or len(bootstrap_attestation_sha256) != 64
            or any(character not in _SHA256_HEX for character in bootstrap_attestation_sha256)
        ):
            _refuse("the verified bootstrap attestation is invalid")
        files = [
            {
                "path": path,
                "byte_count": len(payload),
                "sha256": hashlib.sha256(payload).hexdigest().upper(),
            }
            for path, payload in sorted(sources.items())
        ]
        inventory_sha256 = (
            hashlib.sha256(
                json.dumps(
                    files,
                    allow_nan=False,
                    ensure_ascii=False,
                    separators=(",", ":"),
                    sort_keys=True,
                ).encode("utf-8")
            )
            .hexdigest()
            .upper()
        )
        self.mrie_source_only_schema_version = SOURCE_ONLY_SCHEMA_VERSION
        self.mrie_source_only_launcher_sha256 = launcher_sha256
        self.mrie_bootstrap_attestation_sha256 = bootstrap_attestation_sha256
        self.mrie_source_only_inventory_sha256 = inventory_sha256
        self.mrie_source_only_inventory = tuple(
            (item["path"], item["byte_count"], item["sha256"]) for item in files
        )
        if dependency_runtime is None:
            self.mrie_dependency_runtime_schema_version = None
            self.mrie_dependency_runtime_inventory_sha256 = None
            self.mrie_python_executable_sha256 = None
            self.mrie_python_runtime_identity_sha256 = None
            self.mrie_dependency_runtime_inventory = None
            self._mrie_dependency_runtime_attestation = None
        else:
            if (
                type(dependency_runtime) is not DependencyRuntimeAttestation
                or dependency_runtime.schema_version != DEPENDENCY_RUNTIME_SCHEMA_VERSION
                or _canonical_dependency_inventory_sha256(dependency_runtime.inventory)
                != dependency_runtime.inventory_sha256
            ):
                _refuse("the verified dependency runtime attestation is invalid")
            self.mrie_dependency_runtime_schema_version = dependency_runtime.schema_version
            self.mrie_dependency_runtime_inventory_sha256 = dependency_runtime.inventory_sha256
            self.mrie_python_executable_sha256 = dependency_runtime.python_executable_sha256
            self.mrie_python_runtime_identity_sha256 = dependency_runtime.python_identity_sha256
            self.mrie_dependency_runtime_inventory = dependency_runtime.inventory
            self._mrie_dependency_runtime_attestation = dependency_runtime
        self.mrie_dependency_finder = (
            None
            if dependency_runtime is None or dependency_runtime.guard is None
            else ExactDependencyFinder(root, dependency_runtime.guard)
        )
        modules: dict[
            str,
            tuple[
                Path,
                bool,
                bytes,
                tuple[str, str, str, str, str, str],
            ],
        ] = {}
        attestations: dict[str, tuple[str, str, str, str, str, str]] = {}
        for path, payload in sources.items():
            relative = PurePosixPath(path)
            if (
                not path.startswith("src/mrie/")
                or not path.endswith(".py")
                or relative.as_posix() != path
                or ".." in relative.parts
                or type(payload) is not bytes
            ):
                _refuse("the verified MRIE source inventory is invalid")
            module_parts = list(relative.parts[2:])
            is_package = module_parts[-1] == "__init__.py"
            name_parts = (
                module_parts[:-1]
                if is_package
                else [
                    *module_parts[:-1],
                    module_parts[-1][:-3],
                ]
            )
            if any(not part.isidentifier() for part in name_parts):
                _refuse("the verified MRIE module name is invalid")
            fullname = ".".join(("mrie", *name_parts))
            if fullname in modules:
                _refuse("the verified MRIE module inventory is ambiguous")
            attestation = (
                SOURCE_ONLY_SCHEMA_VERSION,
                str(LAUNCHER_RELATIVE_PATH),
                launcher_sha256,
                inventory_sha256,
                path,
                hashlib.sha256(payload).hexdigest().upper(),
            )
            modules[fullname] = (
                root / Path(relative),
                is_package,
                payload,
                attestation,
            )
            attestations[fullname] = attestation
        if "mrie" not in modules:
            _refuse("the verified MRIE package root is absent")
        self._modules = modules
        self.mrie_source_only_attestations = MappingProxyType(attestations)

    def activate_dependency_runtime(self) -> None:
        dependency_finder = self.mrie_dependency_finder
        if type(dependency_finder) is not ExactDependencyFinder:
            _refuse("the retained dependency import finder is absent")
        dependency_finder.activate(self)

    def mrie_validate_dependency_runtime(self) -> tuple[str, str, str, str, int]:
        dependency_runtime = self._mrie_dependency_runtime_attestation
        dependency_finder = self.mrie_dependency_finder
        if (
            type(dependency_runtime) is not DependencyRuntimeAttestation
            or type(dependency_finder) is not ExactDependencyFinder
            or dependency_runtime.guard is None
        ):
            _refuse("the retained dependency runtime is absent")
        dependency_finder.validate_loaded_modules()
        return (
            dependency_runtime.schema_version,
            dependency_runtime.inventory_sha256,
            dependency_runtime.python_executable_sha256,
            dependency_runtime.python_identity_sha256,
            dependency_runtime.guard.full_scan_count,
        )

    def find_spec(
        self,
        fullname: str,
        path: object = None,
        target: object = None,
    ) -> importlib.machinery.ModuleSpec | None:
        del path, target
        if fullname != "mrie" and not fullname.startswith("mrie."):
            return None
        binding = self._modules.get(fullname)
        if binding is None:
            raise ModuleNotFoundError(
                "Unapproved MRIE module is outside the verified source-only inventory."
            )
        source_path, is_package, payload, attestation = binding
        loader = _VerifiedMemorySourceLoader(
            fullname,
            source_path,
            payload,
            attestation,
        )
        spec = importlib.util.spec_from_loader(
            fullname,
            loader,
            origin=str(source_path),
            is_package=is_package,
        )
        if spec is None:
            _refuse("a verified MRIE module spec could not be constructed")
        spec.has_location = True
        return spec


def _validate_loaded_source_runtime(
    root: Path,
    finder: ExactMrieSourceFinder,
    *,
    launcher_sha256: str,
    bootstrap_attestation_sha256: str,
    inventory_sha256: str,
    dependency_runtime_inventory_sha256: str,
    python_executable_sha256: str,
    python_runtime_identity_sha256: str,
    required_modules: Sequence[str] = (),
    loaded_modules: Mapping[str, object] | None = None,
    meta_path: Sequence[object] | None = None,
) -> None:
    """Require the exact finder and attested loader for every loaded MRIE module."""
    if "sitecustomize" in sys.modules or "usercustomize" in sys.modules:
        _refuse("Python startup customization is incompatible with source-only execution")
    _assert_isolated_interpreter_for_runtime()
    active_meta_path = tuple(sys.meta_path if meta_path is None else meta_path)
    if not active_meta_path or active_meta_path[0] is not finder:
        _refuse("the verified MRIE source-only finder was displaced")
    if (
        getattr(finder, "mrie_source_only_schema_version", None) != SOURCE_ONLY_SCHEMA_VERSION
        or getattr(finder, "mrie_source_only_launcher_sha256", None) != launcher_sha256
        or getattr(finder, "mrie_bootstrap_attestation_sha256", None)
        != bootstrap_attestation_sha256
        or getattr(finder, "mrie_source_only_inventory_sha256", None) != inventory_sha256
        or getattr(finder, "mrie_dependency_runtime_schema_version", None)
        != DEPENDENCY_RUNTIME_SCHEMA_VERSION
        or getattr(finder, "mrie_dependency_runtime_inventory_sha256", None)
        != dependency_runtime_inventory_sha256
        or getattr(finder, "mrie_python_executable_sha256", None) != python_executable_sha256
        or getattr(finder, "mrie_python_runtime_identity_sha256", None)
        != python_runtime_identity_sha256
    ):
        _refuse("the verified MRIE source or dependency runtime identity changed")
    dependency_runtime = getattr(finder, "_mrie_dependency_runtime_attestation", None)
    runtime_validator = getattr(finder, "mrie_validate_dependency_runtime", None)
    if (
        type(dependency_runtime) is not DependencyRuntimeAttestation
        or not callable(runtime_validator)
        or runtime_validator()
        != (
            DEPENDENCY_RUNTIME_SCHEMA_VERSION,
            dependency_runtime_inventory_sha256,
            python_executable_sha256,
            python_runtime_identity_sha256,
            1,
        )
    ):
        _refuse("the retained dependency runtime attestation changed")
    modules = sys.modules if loaded_modules is None else loaded_modules
    loaded_mrie: set[str] = set()
    for module_name, candidate in tuple(modules.items()):
        if module_name != "mrie" and not module_name.startswith("mrie."):
            continue
        loaded_mrie.add(module_name)
        if type(candidate) is not ModuleType:
            _refuse("a loaded MRIE module has an invalid runtime identity")
        namespace = vars(candidate)
        module_file = namespace.get("__file__")
        spec = namespace.get("__spec__")
        if type(module_file) is not str or type(spec) is not importlib.machinery.ModuleSpec:
            _refuse("a loaded MRIE module lacks an exact source-only origin")
        origin = spec.origin
        if type(origin) is not str:
            _refuse("a loaded MRIE module lacks an exact source-only origin")
        module_path = Path(os.path.abspath(module_file))
        origin_path = Path(os.path.abspath(origin))
        if (
            os.path.normcase(module_path) != os.path.normcase(origin_path)
            or module_path.suffix.casefold() != ".py"
        ):
            _refuse("a loaded MRIE module did not originate from exact Python source")
        try:
            relative = module_path.relative_to(root).as_posix()
        except ValueError:
            _refuse("a loaded MRIE module is outside the verified source inventory")
        expected_attestation = finder.mrie_source_only_attestations.get(module_name)
        loader = spec.loader
        if (
            expected_attestation is None
            or expected_attestation[4] != relative
            or type(loader) is not _VerifiedMemorySourceLoader
            or getattr(loader, "mrie_source_only_attestation", None) != expected_attestation
        ):
            _refuse("a loaded MRIE module lacks exact source-only attestation")
    if not set(required_modules).issubset(loaded_mrie):
        _refuse("a required MRIE source-only module is absent")


def _assert_isolated_interpreter_for_runtime() -> None:
    flags = sys.flags
    if (
        flags.isolated != 1
        or flags.no_site != 1
        or flags.dont_write_bytecode != 1
        or not bool(getattr(flags, "safe_path", False))
    ):
        _refuse("Python must retain the exact -I -S -B -P isolation flags")


def _prepare_source_only_imports(
    *,
    root: Path,
    bootstrap_attestation_sha256: str,
    expected_command: str,
    expected_python_executable_sha256: str,
    expected_dependency_runtime_inventory_sha256: str,
    expected_python_runtime_identity_sha256: str,
) -> tuple[dict[str, object], ExactMrieSourceFinder]:
    _assert_isolated_interpreter()
    try:
        resolved_root = root.resolve(strict=True)
        resolved_launcher = Path(__file__).resolve(strict=True)
    except OSError:
        _refuse("the exact project root or launcher is unavailable")
    if resolved_root != EXPECTED_ROOT or resolved_launcher != (
        EXPECTED_ROOT / Path(LAUNCHER_RELATIVE_PATH)
    ):
        _refuse("the launcher is outside the exact authorized MRIE root")
    root_identity = _directory_identity(root)
    source_identity = _directory_identity(root / "src")
    try:
        git_root = Path(
            _decode_git_line(_git(root, "rev-parse", "--show-toplevel"), label="Git root")
        ).resolve(strict=True)
    except OSError:
        _refuse("the Git worktree root cannot be resolved")
    if git_root != root:
        _refuse("the Git worktree is outside the exact authorized MRIE root")
    if _decode_git_line(_git(root, "branch", "--show-current"), label="Git branch") != "main":
        _refuse("the live launcher requires the local main branch")
    if _git(root, "remote").strip():
        _refuse("the live launcher requires an isolated repository with no remote")
    flags = tuple(item for item in _git(root, "ls-files", "-v", "-z").split(b"\0") if item)
    if not flags or any(not item.startswith(b"H ") for item in flags):
        _refuse("hidden tracked-file index flags are prohibited")
    if _git(
        root,
        "status",
        "--porcelain=v1",
        "--untracked-files=all",
        "--ignore-submodules=all",
    ):
        _refuse("the live launcher requires a clean committed worktree")

    required = (
        str(LAUNCHER_RELATIVE_PATH),
        str(AUTHORITY_RELATIVE_PATH),
        str(REVIEW_RELATIVE_PATH),
        str(USER_AUTHORIZATION_RELATIVE_PATH),
        str(CURRENT_PHASE_RELATIVE_PATH),
    )
    tree = _tree_entries(root, "HEAD", "src/mrie", *required)
    launcher_bytes = _verified_head_bytes(root, str(LAUNCHER_RELATIVE_PATH), tree)
    authority_bytes = _verified_head_bytes(root, str(AUTHORITY_RELATIVE_PATH), tree)
    review_bytes = _verified_head_bytes(root, str(REVIEW_RELATIVE_PATH), tree)
    user_authorization_bytes = _verified_head_bytes(
        root, str(USER_AUTHORIZATION_RELATIVE_PATH), tree
    )
    current_phase_bytes = _verified_head_bytes(root, str(CURRENT_PHASE_RELATIVE_PATH), tree)
    authority, dependency_runtime = _validate_predependency_then_attest(
        root,
        authority_bytes=authority_bytes,
        review_bytes=review_bytes,
        user_authorization_bytes=user_authorization_bytes,
        current_phase_bytes=current_phase_bytes,
        launcher_bytes=launcher_bytes,
        expected_command=expected_command,
        expected_python_executable_sha256=expected_python_executable_sha256,
        expected_dependency_runtime_inventory_sha256=(expected_dependency_runtime_inventory_sha256),
        expected_python_runtime_identity_sha256=expected_python_runtime_identity_sha256,
    )
    if (
        dependency_runtime.python_executable_sha256 != expected_python_executable_sha256
        or dependency_runtime.inventory_sha256 != expected_dependency_runtime_inventory_sha256
        or dependency_runtime.python_identity_sha256 != expected_python_runtime_identity_sha256
    ):
        _refuse("the installed dependency runtime does not match frozen authority")

    # Re-read both HEAD and worktree phase bytes after dependency attestation and
    # immediately before exposing the verified source/import runtime.
    current_phase_tree = _tree_entries(root, "HEAD", str(CURRENT_PHASE_RELATIVE_PATH))
    current_phase_bytes = _verified_head_bytes(
        root,
        str(CURRENT_PHASE_RELATIVE_PATH),
        current_phase_tree,
    )
    _validate_current_phase_bytes(
        current_phase_bytes,
        expected_sha256=authority["current_phase_sha256"],
    )

    source_paths = tuple(
        sorted(path for path in tree if path.startswith("src/mrie/") and path.endswith(".py"))
    )
    reject_importable_source_shadows(root, source_paths)
    sources = {path: _verified_head_bytes(root, path, tree) for path in source_paths}
    if (
        _directory_identity(root) != root_identity
        or _directory_identity(root / "src") != source_identity
    ):
        _refuse("the project or source root changed during verification")
    launcher_sha256 = hashlib.sha256(launcher_bytes).hexdigest().upper()
    finder = ExactMrieSourceFinder(
        root,
        sources,
        launcher_sha256=launcher_sha256,
        bootstrap_attestation_sha256=bootstrap_attestation_sha256,
        dependency_runtime=dependency_runtime,
    )
    sys.meta_path.insert(0, finder)
    dependency_finder = finder.mrie_dependency_finder
    if type(dependency_finder) is not ExactDependencyFinder:
        _refuse("the retained dependency import finder is absent")
    sys.meta_path.insert(1, dependency_finder)
    site_packages = root / ".venv/Lib/site-packages"
    if not site_packages.is_dir():
        _refuse("the project-local dependency environment is unavailable")
    sys.path.append(str(site_packages))
    finder.activate_dependency_runtime()
    return authority, finder


def _prepare_rehearsal_imports(root: Path) -> None:
    """Bind the offline rehearsal to in-memory project source, without live authority."""
    _assert_isolated_interpreter()
    try:
        resolved_root = root.resolve(strict=True)
        resolved_launcher = Path(__file__).resolve(strict=True)
    except OSError:
        _refuse("the exact project root or rehearsal launcher is unavailable")
    if resolved_root != EXPECTED_ROOT or resolved_launcher != (
        EXPECTED_ROOT / Path(LAUNCHER_RELATIVE_PATH)
    ):
        _refuse("the rehearsal launcher is outside the exact authorized MRIE root")
    root_identity = _directory_identity(root)
    source_identity = _directory_identity(root / "src")
    inventory = _walk_source_tree(root / "src")
    extension_shadows = tuple(
        path
        for path in inventory
        if any(path.name.casefold().endswith(suffix) for suffix in _IMPORTABLE_EXTENSION_SUFFIXES)
    )
    if extension_shadows:
        _refuse("an importable extension-module shadow exists in the rehearsal source tree")
    source_paths = tuple(
        sorted(
            path.relative_to(root).as_posix()
            for path in inventory
            if path.relative_to(root).as_posix().startswith("src/mrie/")
            and path.name.casefold().endswith(".py")
        )
    )
    sources = {
        path: _read_unique_regular(root / Path(PurePosixPath(path)), root) for path in source_paths
    }
    if (
        _directory_identity(root) != root_identity
        or _directory_identity(root / "src") != source_identity
    ):
        _refuse("the project or rehearsal source root changed during verification")
    launcher_sha256 = (
        hashlib.sha256(_read_unique_regular(root / Path(LAUNCHER_RELATIVE_PATH), root))
        .hexdigest()
        .upper()
    )
    sys.meta_path.insert(
        0,
        ExactMrieSourceFinder(
            root,
            sources,
            launcher_sha256=launcher_sha256,
        ),
    )
    site_packages = root / ".venv/Lib/site-packages"
    if not site_packages.is_dir():
        _refuse("the project-local dependency environment is unavailable")
    sys.path.append(str(site_packages))


def _run_offline_rehearsal(argv: Sequence[str]) -> None:
    cutoff_text, run_id, destination, json_output = _parse_rehearsal_arguments(argv)
    _prepare_rehearsal_imports(EXPECTED_ROOT)

    from datetime import date

    from mrie.errors import MrieError
    from mrie.settings import load_settings
    from mrie.sources.incremental_rehearsal import (
        IncrementalRehearsalPolicy,
        render_incremental_rehearsal,
        run_incremental_vintage,
    )

    try:
        cutoff = date.fromisoformat(cutoff_text)
        if cutoff.isoformat() != cutoff_text:
            raise ValueError
        settings = load_settings(
            explicit={"source": {"network_enabled": False}},
            inspect_source_storage=False,
        )
        if settings.source.network_enabled:
            _refuse("the rehearsal cannot enable source network access")
        policy = IncrementalRehearsalPolicy(
            read_timeout_seconds=settings.source.read_timeout_seconds,
            max_response_bytes=settings.source.max_response_bytes,
            max_requests_per_minute=settings.source.max_requests_per_minute,
            base_backoff_seconds=settings.source.retry.base_backoff_seconds,
            max_backoff_seconds=settings.source.retry.max_backoff_seconds,
            jitter_seconds=settings.source.retry.jitter_seconds,
        )
        result = run_incremental_vintage(
            mode="REHEARSE",
            root=settings.project.authorized_root,
            cutoff=cutoff,
            run_id=run_id,
            destination=destination,
            policy=policy,
        )
    except (MrieError, ValueError) as exc:
        print(f"MRIE incremental vintage rehearsal failed: {exc}", file=sys.stderr)
        raise SystemExit(2) from None
    print(result.to_json() if json_output else render_incremental_rehearsal(result))


def _run_dependency_runtime_audit(argv: Sequence[str]) -> None:
    """Report the exact read-only installed-runtime inventory candidate."""
    if tuple(argv) != ("--mode", "RUNTIME-AUDIT"):
        _refuse("runtime-audit arguments do not match the read-only command shape")
    _assert_isolated_interpreter()
    try:
        resolved_root = EXPECTED_ROOT.resolve(strict=True)
        resolved_launcher = Path(__file__).resolve(strict=True)
    except OSError:
        _refuse("the runtime-audit root or launcher is unavailable")
    if resolved_root != EXPECTED_ROOT or resolved_launcher != (
        EXPECTED_ROOT / Path(LAUNCHER_RELATIVE_PATH)
    ):
        _refuse("the runtime audit is outside the exact authorized MRIE root")
    attestation = attest_dependency_runtime(EXPECTED_ROOT)
    try:
        print(canonical_dependency_runtime_report(attestation))
    finally:
        attestation.close()


def _run_frozen_live(argv: Sequence[str]) -> None:
    (
        cutoff,
        run_id,
        destination,
        launcher_sha256,
        python_executable_sha256,
        dependency_runtime_inventory_sha256,
        python_runtime_identity_sha256,
        json_output,
    ) = _parse_exact_arguments(argv)
    controller_bytes = _read_unique_regular(
        EXPECTED_ROOT / Path(CONTROLLER_RELATIVE_PATH),
        EXPECTED_ROOT,
    )
    controller_sha256 = hashlib.sha256(controller_bytes).hexdigest().upper()
    diagnostic_token = _diagnostic_token(
        controller_sha256=controller_sha256,
        launcher_sha256=launcher_sha256,
        python_executable_sha256=python_executable_sha256,
        dependency_runtime_inventory_sha256=dependency_runtime_inventory_sha256,
        python_runtime_identity_sha256=python_runtime_identity_sha256,
        cutoff=cutoff,
        run_id=run_id,
        destination=destination,
        json_output=json_output,
    )
    _initialize_live_diagnostics(diagnostic_token)
    _LIVE_DIAGNOSTIC_STATE.stage = "BOOTSTRAP_VALIDATION"
    bootstrap_attestation_sha256 = _validate_bootstrap_attestation(
        argv,
        launcher_sha256=launcher_sha256,
        python_executable_sha256=python_executable_sha256,
        dependency_runtime_inventory_sha256=dependency_runtime_inventory_sha256,
        python_runtime_identity_sha256=python_runtime_identity_sha256,
        cutoff=cutoff,
        run_id=run_id,
        destination=destination,
        json_output=json_output,
    )
    _LIVE_DIAGNOSTIC_STATE.stage = "COMMAND_RECONSTRUCTION"
    expected_command = exact_launcher_command(
        launcher_sha256=launcher_sha256,
        python_executable_sha256=python_executable_sha256,
        dependency_runtime_inventory_sha256=dependency_runtime_inventory_sha256,
        python_runtime_identity_sha256=python_runtime_identity_sha256,
        cutoff=cutoff,
        run_id=run_id,
        destination=destination,
        json_output=json_output,
    )
    _LIVE_DIAGNOSTIC_STATE.stage = "PREDEPENDENCY_GOVERNANCE"
    _authority_document, finder = _prepare_source_only_imports(
        root=EXPECTED_ROOT,
        bootstrap_attestation_sha256=bootstrap_attestation_sha256,
        expected_command=expected_command,
        expected_python_executable_sha256=python_executable_sha256,
        expected_dependency_runtime_inventory_sha256=(dependency_runtime_inventory_sha256),
        expected_python_runtime_identity_sha256=python_runtime_identity_sha256,
    )
    _LIVE_DIAGNOSTIC_STATE.stage = "SOURCE_RUNTIME_VALIDATION"
    inventory_sha256 = finder.mrie_source_only_inventory_sha256
    _validate_loaded_source_runtime(
        EXPECTED_ROOT,
        finder,
        launcher_sha256=launcher_sha256,
        bootstrap_attestation_sha256=bootstrap_attestation_sha256,
        inventory_sha256=inventory_sha256,
        dependency_runtime_inventory_sha256=dependency_runtime_inventory_sha256,
        python_executable_sha256=python_executable_sha256,
        python_runtime_identity_sha256=python_runtime_identity_sha256,
    )
    _write_live_diagnostic_marker(
        name="runtime-attested",
        event="RUNTIME_ATTESTED",
        status_value="STARTED",
        reason="NONE",
    )

    from datetime import UTC, datetime

    from mrie.errors import MrieError
    from mrie.settings import load_settings
    from mrie.sources.incremental_run import (
        _issue_ir_r1_source_runtime_permit,
        execute_frozen_ir_r1,
        render_ir_r1_result,
        validate_ir_r1_cli_authority,
    )

    required_modules = (
        "mrie",
        "mrie.errors",
        "mrie.settings",
        "mrie.sources.incremental_run",
    )

    def require_source_only_runtime() -> None:
        _validate_loaded_source_runtime(
            EXPECTED_ROOT,
            finder,
            launcher_sha256=launcher_sha256,
            bootstrap_attestation_sha256=bootstrap_attestation_sha256,
            inventory_sha256=inventory_sha256,
            dependency_runtime_inventory_sha256=(dependency_runtime_inventory_sha256),
            python_executable_sha256=python_executable_sha256,
            python_runtime_identity_sha256=python_runtime_identity_sha256,
            required_modules=required_modules,
        )

    require_source_only_runtime()

    try:
        _LIVE_DIAGNOSTIC_STATE.stage = "RUNTIME_AUTHORITY"
        authority = validate_ir_r1_cli_authority(
            cutoff_text=cutoff,
            run_id=run_id,
            destination=destination,
            json_output=json_output,
            now=datetime.now(UTC),
        )
        require_source_only_runtime()
        _LIVE_DIAGNOSTIC_STATE.stage = "SETTINGS"
        settings = load_settings(
            explicit={"source": {"network_enabled": True}},
            inspect_source_storage=False,
        )
        require_source_only_runtime()
        _LIVE_DIAGNOSTIC_STATE.stage = "SOURCE_PERMIT"
        runtime_permit = _issue_ir_r1_source_runtime_permit(
            authority,
            launcher_sha256=launcher_sha256,
            bootstrap_attestation_sha256=bootstrap_attestation_sha256,
            inventory_sha256=inventory_sha256,
            dependency_runtime_inventory_sha256=(dependency_runtime_inventory_sha256),
            python_executable_sha256=python_executable_sha256,
            python_runtime_identity_sha256=python_runtime_identity_sha256,
        )
        require_source_only_runtime()
        _LIVE_DIAGNOSTIC_STATE.stage = "EXECUTION_ENTERED"
        _write_live_diagnostic_marker(
            name="execution-entered",
            event="EXECUTION_ENTERED",
            status_value="STARTED",
            reason="NONE",
        )
        result = execute_frozen_ir_r1(
            settings,
            authority,
            source_runtime_permit=runtime_permit,
        )
    except MrieError as exc:
        print(f"MRIE incremental vintage RUN refused: {exc}", file=sys.stderr)
        raise SystemExit(2) from None
    _LIVE_DIAGNOSTIC_STATE.stage = "RESULT_RENDER"
    print(result.to_json() if json_output else render_ir_r1_result(result))


def main() -> None:
    """Dispatch one exact offline rehearsal or externally verified live action."""
    arguments = tuple(sys.argv[1:])
    if arguments[:2] == ("--mode", "REHEARSE"):
        _run_offline_rehearsal(arguments)
        return
    if arguments[:2] == ("--mode", "RUNTIME-AUDIT"):
        _run_dependency_runtime_audit(arguments)
        return
    if arguments[:2] == ("--mode", "RUN"):
        _run_frozen_live(arguments)
        return
    _refuse("mode must be exactly REHEARSE or RUN")


if __name__ == "__main__":
    live_entry = tuple(sys.argv[1:3]) == ("--mode", "RUN")
    try:
        main()
    except BaseException as exc:
        if live_entry:
            exit_code = exc.code if isinstance(exc, SystemExit) and type(exc.code) is int else None
            _write_live_terminal_diagnostic(
                status_value="FAIL",
                reason=_live_failure_reason(exc),
                child_exit_code=exit_code,
            )
        raise
    else:
        if live_entry:
            _write_live_terminal_diagnostic(
                status_value="PASS",
                reason="NONE",
                child_exit_code=0,
            )
