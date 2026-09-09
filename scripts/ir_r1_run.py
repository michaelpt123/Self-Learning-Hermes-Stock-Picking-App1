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
from types import CodeType, FunctionType, MappingProxyType, ModuleType, SimpleNamespace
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
SOURCE_ONLY_SCHEMA_VERSION: Final[str] = "mrie.ir_r1_source_only_runtime.v4"
DEPENDENCY_RUNTIME_SCHEMA_VERSION: Final[str] = "mrie.ir_r1_dependency_runtime.v1"
PYTHON_RUNTIME_SCHEMA_VERSION: Final[str] = "mrie.ir_r1_python_runtime.v1"
RUNTIME_CLOSURE_SCHEMA_VERSION: Final[str] = "mrie.ir_r1_runtime_closure.v1"
EXPECTED_RUNTIME_CLOSURE_ENTRY_COUNT: Final[int] = 967
EXPECTED_RUNTIME_CLOSURE_SHA256: Final[str] = (
    "D39B2B260BAD10750C52860F088182401E8910FA1E8856DC1FD30E25A4F9343E"
)
PYTHON_EXECUTABLE_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath(".venv/Scripts/python.exe")
PYVENV_CONFIG_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath(".venv/pyvenv.cfg")
SITE_PACKAGES_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath(".venv/Lib/site-packages")
VENV_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath(".venv")
_CFFI_WRAPPER_RELATIVE_PATH: Final[str] = ".venv/Lib/site-packages/curl_cffi/_wrapper.pyd"
_CFFI_BACKEND_RELATIVE_PATH: Final[str] = (
    ".venv/Lib/site-packages/_cffi_backend.cp312-win_amd64.pyd"
)
_CYTHON_RUNTIME_MARKER_NAMES: Final[frozenset[str]] = frozenset(
    {"_cython_3_1_4", "_cython_3_2_9", "cython_runtime"}
)
_EXACT_PATH_FILE_LOADER_TYPES: Final[tuple[type, ...]] = (
    importlib.machinery.SourceFileLoader,
    importlib.machinery.SourcelessFileLoader,
    importlib.machinery.ExtensionFileLoader,
)
_REPARSE_ATTRIBUTE: Final[int] = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
_IMPORTABLE_EXTENSION_SUFFIXES: Final[tuple[str, ...]] = tuple(
    suffix.casefold() for suffix in importlib.machinery.EXTENSION_SUFFIXES
)
_BYTECODE_SUFFIXES: Final[tuple[str, ...]] = tuple(
    {*(suffix.casefold() for suffix in importlib.machinery.BYTECODE_SUFFIXES), ".pyo"}
)
_SHA256_HEX: Final[frozenset[str]] = frozenset("0123456789ABCDEF")
_GETFRAME: Final = sys._getframe
_COMPILE: Final = compile
_EXEC: Final = exec
_VARS: Final = vars
_SHA256: Final = hashlib.sha256
_BUILTINS: Final[dict[str, object]] = sys._getframe().f_builtins
_RUNTIME_CLOSURE_FINALIZATION_TOKEN: Final[object] = object()
_RUNTIME_CLOSURE_BOOTSTRAP_OPEN: Final[str] = "BOOTSTRAP_OPEN"
_RUNTIME_CLOSURE_FINALIZED: Final[str] = "FINALIZED"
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


@dataclass(frozen=True, slots=True)
class _VerifiedDependencyExtensionParent:
    """One native parent bound to the exact spec and loader that executed it."""

    name: str
    module: ModuleType
    origin: Path
    attestation: tuple[str, str, int, str]
    spec: importlib.machinery.ModuleSpec
    loader: _VerifiedDependencyLoader
    construction_identity: tuple[object, ...]
    delegate: importlib.machinery.ExtensionFileLoader
    package: str
    baseline: dict[str, object]
    created_module: ModuleType | None
    created_module_returned_none: bool
    module_name: str
    global_baseline: Mapping[str, object]
    native_exports: Mapping[str, object]
    descendants: Mapping[str, object]
    global_modules: Mapping[str, _VerifiedDependencyGlobalModule]


@dataclass(frozen=True, slots=True)
class _VerifiedDependencyPseudoObject:
    """One explicitly allowed native object bound to its exact parent and type owner."""

    name: str
    parent_name: str
    child_name: str
    value: object
    value_type: type
    parent: ModuleType
    origin: Path
    attestation: tuple[str, str, int, str]
    type_provider_name: str
    type_provider: ModuleType
    type_provider_record: _VerifiedDependencyExtensionParent


@dataclass(frozen=True, slots=True)
class _VerifiedDependencyGlobalModule:
    """One exact Cython runtime marker created by an attested native parent."""

    name: str
    module: ModuleType
    creator_name: str
    creator: ModuleType
    origin: Path
    attestation: tuple[str, str, int, str]


@dataclass(frozen=True, slots=True)
class _VerifiedHostModuleSpec:
    """One host module completed through an exact trusted-interpreter loader."""

    name: str
    module: ModuleType
    spec: importlib.machinery.ModuleSpec
    loader: _VerifiedHostLoader
    construction_identity: tuple[object, ...]
    delegate: importlib.abc.Loader
    loader_namespace: Mapping[str, object]
    origin: Path
    locations: tuple[str, ...] | None
    spec_state: _VerifiedIntrinsicSpecState
    created_module: ModuleType | None
    created_module_returned_none: bool
    module_name: str
    package: str
    file_present: bool
    module_file: _VerifiedExactValueState
    cached_present: bool
    module_cached: _VerifiedExactValueState
    path_present: bool
    module_path: _VerifiedExactValueState
    builtins_present: bool
    module_builtins: object
    module_namespace: Mapping[str, object]
    module_callables: tuple[_VerifiedCallableState, ...]
    lifecycle_token: object


@dataclass(frozen=True, slots=True)
class _VerifiedNamespaceSpec:
    """One exact immutable namespace-package result from PathFinder."""

    name: str
    spec: importlib.machinery.ModuleSpec
    locations: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class _VerifiedBuiltinFrozenModule:
    """One exact module completed through a genuine built-in/frozen importer."""

    name: str
    module: ModuleType
    spec: importlib.machinery.ModuleSpec
    loader: _VerifiedBuiltinFrozenLoader
    delegate: type
    origin: str
    module_name: str
    package: str
    spec_state: _VerifiedIntrinsicSpecState
    file_present: bool
    module_file: _VerifiedExactValueState
    path_present: bool
    module_path: _VerifiedExactValueState
    module_namespace: Mapping[str, object]
    module_callables: tuple[_VerifiedCallableState, ...]
    lifecycle_token: object


@dataclass(frozen=True, slots=True)
class _VerifiedRuntimeModuleSeal:
    """One exact post-bootstrap module namespace and callable-state seal."""

    name: str
    module: ModuleType
    namespace: Mapping[str, object]
    callables: tuple[_VerifiedCallableState, ...]


@dataclass(frozen=True, slots=True)
class _VerifiedExactValueState:
    """Identity-preserving snapshot of one small mutable import value."""

    value: object
    kind: str
    items: tuple[object, ...]


@dataclass(frozen=True, slots=True)
class _VerifiedIntrinsicSpecState:
    """Stable built-in/frozen ModuleSpec fields outside importlib's live flags."""

    loader_state: object
    loader_state_snapshot: _VerifiedExactValueState
    locations: object
    locations_snapshot: _VerifiedExactValueState


@dataclass(frozen=True, slots=True)
class _VerifiedCallableState:
    """Execution-relevant identity of one Python function used by import machinery."""

    function: FunctionType
    code: CodeType
    defaults_object: tuple[object, ...] | None
    defaults: _VerifiedExactValueState
    kwdefaults_object: dict[str, object] | None
    kwdefaults: _VerifiedExactValueState
    namespace_object: dict[str, object]
    namespace: Mapping[str, object]
    globals_object: dict[str, object]
    global_bindings: Mapping[str, object]
    builtins_object: dict[str, object]
    builtin_bindings: Mapping[str, object]
    closure_object: tuple[object, ...] | None
    closure: tuple[tuple[object, _VerifiedExactValueState], ...]


@dataclass(frozen=True, slots=True)
class _VerifiedModuleNamespaceState:
    """Exact attribute bindings of one module reached by sealed import callables."""

    module: ModuleType
    namespace_object: dict[str, object]
    namespace: Mapping[str, object]


@dataclass(frozen=True, slots=True)
class _VerifiedImporterCacheEntry:
    """One exact importer-cache value and any security-critical FileFinder state."""

    key: str
    value: object
    namespace_keys: tuple[str, ...] | None
    path: str | None
    loaders_object: list[tuple[str, type]] | None
    loaders: tuple[tuple[str, type], ...] | None


@dataclass(frozen=True, slots=True)
class _ImportMachinerySeal:
    """Exact base-import classes, hooks, and cache object trusted at activation."""

    class_namespaces: tuple[tuple[type, tuple[type, ...], Mapping[str, object]], ...]
    callable_states: tuple[_VerifiedCallableState, ...]
    module_states: tuple[_VerifiedModuleNamespaceState, ...]
    machinery_module: ModuleType
    machinery_bindings: Mapping[str, object]
    abc_module: ModuleType
    abc_bindings: Mapping[str, object]
    os_module: ModuleType
    os_bindings: Mapping[str, object]
    path_module: ModuleType
    path_bindings: Mapping[str, object]
    sys_module: ModuleType
    base_prefix: str
    base_exec_prefix: str
    trusted_host_roots: tuple[Path, ...]
    path_loader_types: tuple[type, ...]
    path_hooks_object: object
    path_hooks: tuple[object, ...]
    importer_cache_object: object


_EMPTY_CLOSURE_CELL: Final[object] = object()
_MISSING_CALLABLE_BINDING: Final[object] = object()


def _recursive_code_names(code: CodeType) -> frozenset[str]:
    """Collect names used by one function and every nested code object."""
    names = set(code.co_names)
    for constant in code.co_consts:
        if type(constant) is CodeType:
            names.update(_recursive_code_names(constant))
    return frozenset(names)


def _capture_exact_value_state(
    value: object,
    ancestors: frozenset[int] = frozenset(),
) -> _VerifiedExactValueState:
    """Capture exact identity plus nested state for small import-control values."""
    value_type = type(value)
    if value_type not in {list, tuple, dict, SimpleNamespace}:
        return _VerifiedExactValueState(value=value, kind="identity", items=())
    identity = id(value)
    if identity in ancestors:
        _refuse("the import machinery contains a cyclic mutable control value")
    descendants = ancestors | {identity}
    if value_type is list:
        items = tuple(
            _capture_exact_value_state(item, descendants) for item in cast(list[object], value)
        )
        return _VerifiedExactValueState(value=value, kind="list", items=items)
    if value_type is tuple:
        items = tuple(
            _capture_exact_value_state(item, descendants)
            for item in cast(tuple[object, ...], value)
        )
        return _VerifiedExactValueState(value=value, kind="tuple", items=items)
    if value_type is SimpleNamespace:
        namespace = vars(value)
        return _VerifiedExactValueState(
            value=value,
            kind="namespace",
            items=(_capture_exact_value_state(namespace, descendants),),
        )
    mapping_items: list[object] = []
    for key, item in cast(dict[object, object], value).items():
        mapping_items.append(
            (
                _capture_exact_value_state(key, descendants),
                _capture_exact_value_state(item, descendants),
            )
        )
    return _VerifiedExactValueState(value=value, kind="dict", items=tuple(mapping_items))


def _has_exact_value_state(value: object, state: _VerifiedExactValueState) -> bool:
    """Validate one identity-preserving control-value snapshot without callbacks."""
    if type(state) is not _VerifiedExactValueState or value is not state.value:
        return False
    if state.kind == "identity":
        return not state.items
    if state.kind in {"list", "tuple"}:
        expected_type = list if state.kind == "list" else tuple
        if type(value) is not expected_type or len(cast(Sequence[object], value)) != len(
            state.items
        ):
            return False
        return all(
            type(item_state) is _VerifiedExactValueState
            and _has_exact_value_state(item, item_state)
            for item, item_state in zip(
                cast(Sequence[object], value),
                state.items,
                strict=True,
            )
        )
    if state.kind == "namespace":
        return (
            type(value) is SimpleNamespace
            and len(state.items) == 1
            and type(state.items[0]) is _VerifiedExactValueState
            and _has_exact_value_state(vars(value), state.items[0])
        )
    if state.kind != "dict" or type(value) is not dict:
        return False
    current_items = tuple(cast(dict[object, object], value).items())
    if len(current_items) != len(state.items):
        return False
    for (key, item), pair in zip(current_items, state.items, strict=True):
        if type(pair) is not tuple or len(pair) != 2:
            return False
        key_state, item_state = pair
        if (
            type(key_state) is not _VerifiedExactValueState
            or type(item_state) is not _VerifiedExactValueState
            or not _has_exact_value_state(key, key_state)
            or not _has_exact_value_state(item, item_state)
        ):
            return False
    return True


def _capture_callable_state(function: FunctionType) -> _VerifiedCallableState:
    """Capture mutable attributes that can retarget an exact function object."""
    defaults = function.__defaults__
    kwdefaults = function.__kwdefaults__
    namespace = function.__dict__
    function_globals = function.__globals__
    function_builtins = cast(dict[str, object], cast(Any, function).__builtins__)
    referenced_names = _recursive_code_names(function.__code__)
    global_bindings = MappingProxyType(
        {name: function_globals.get(name, _MISSING_CALLABLE_BINDING) for name in referenced_names}
    )
    builtin_bindings = MappingProxyType(
        {name: function_builtins.get(name, _MISSING_CALLABLE_BINDING) for name in referenced_names}
    )
    closure_object = function.__closure__
    closure: list[tuple[object, _VerifiedExactValueState]] = []
    if closure_object is not None:
        for cell in closure_object:
            try:
                contents = cell.cell_contents
            except ValueError:
                contents = _EMPTY_CLOSURE_CELL
            closure.append((cell, _capture_exact_value_state(contents)))
    return _VerifiedCallableState(
        function=function,
        code=function.__code__,
        defaults_object=defaults,
        defaults=_capture_exact_value_state(defaults),
        kwdefaults_object=kwdefaults,
        kwdefaults=_capture_exact_value_state(kwdefaults),
        namespace_object=namespace,
        namespace=MappingProxyType(dict(namespace)),
        globals_object=function_globals,
        global_bindings=global_bindings,
        builtins_object=function_builtins,
        builtin_bindings=builtin_bindings,
        closure_object=cast(tuple[object, ...] | None, closure_object),
        closure=tuple(closure),
    )


def _has_exact_callable_state(state: _VerifiedCallableState) -> bool:
    """Reject code/default/closure/attribute retargeting of a sealed function."""
    if type(state) is not _VerifiedCallableState:
        return False
    function = state.function
    function_builtins = cast(dict[str, object], cast(Any, function).__builtins__)
    if (
        type(function) is not FunctionType
        or function.__code__ is not state.code
        or function.__defaults__ is not state.defaults_object
        or not _has_exact_value_state(function.__defaults__, state.defaults)
        or function.__kwdefaults__ is not state.kwdefaults_object
        or not _has_exact_value_state(function.__kwdefaults__, state.kwdefaults)
        or function.__dict__ is not state.namespace_object
        or type(state.namespace) is not MappingProxyType
        or set(function.__dict__) != set(state.namespace)
        or any(function.__dict__.get(key) is not value for key, value in state.namespace.items())
        or function.__globals__ is not state.globals_object
        or type(state.global_bindings) is not MappingProxyType
        or any(
            (
                key in function.__globals__
                if value is _MISSING_CALLABLE_BINDING
                else function.__globals__.get(key, _MISSING_CALLABLE_BINDING) is not value
            )
            for key, value in state.global_bindings.items()
        )
        or function_builtins is not state.builtins_object
        or type(state.builtin_bindings) is not MappingProxyType
        or any(
            (
                key in function_builtins
                if value is _MISSING_CALLABLE_BINDING
                else function_builtins.get(key, _MISSING_CALLABLE_BINDING) is not value
            )
            for key, value in state.builtin_bindings.items()
        )
        or function.__closure__ is not state.closure_object
    ):
        return False
    closure = function.__closure__
    if closure is None:
        return not state.closure
    if len(closure) != len(state.closure):
        return False
    for cell, (expected_cell, contents_state) in zip(closure, state.closure, strict=True):
        if cell is not expected_cell:
            return False
        try:
            contents = cell.cell_contents
        except ValueError:
            contents = _EMPTY_CLOSURE_CELL
        if not _has_exact_value_state(contents, contents_state):
            return False
    return True


def _has_exact_module_namespace_growth(
    module_name: str,
    namespace: dict[str, object],
    baseline: Mapping[str, object],
) -> bool:
    """Require every executable baseline binding to remain exact after loading."""
    if (
        type(module_name) is not str
        or not module_name
        or type(namespace) is not dict
        or type(baseline) is not MappingProxyType
        or any(
            namespace.get(key, _MISSING_CALLABLE_BINDING) is not value
            for key, value in baseline.items()
        )
    ):
        return False
    return all(type(key) is str for key in set(namespace) - set(baseline))


def _has_exact_runtime_module_seal(
    name: str,
    candidate: object,
    seal: _VerifiedRuntimeModuleSeal,
) -> bool:
    """Require the exact quiescent post-bootstrap module execution state."""
    if (
        type(name) is not str
        or type(candidate) is not ModuleType
        or type(seal) is not _VerifiedRuntimeModuleSeal
        or seal.name != name
        or seal.module is not candidate
        or type(seal.namespace) is not MappingProxyType
        or type(seal.callables) is not tuple
    ):
        return False
    namespace = vars(candidate)
    return (
        set(namespace) == set(seal.namespace)
        and all(namespace.get(key) is value for key, value in seal.namespace.items())
        and all(
            type(state) is _VerifiedCallableState and _has_exact_callable_state(state)
            for state in seal.callables
        )
    )


def _capture_intrinsic_spec_state(
    spec: importlib.machinery.ModuleSpec,
) -> _VerifiedIntrinsicSpecState:
    loader_state = spec.loader_state
    locations = spec.submodule_search_locations
    return _VerifiedIntrinsicSpecState(
        loader_state=loader_state,
        loader_state_snapshot=_capture_exact_value_state(loader_state),
        locations=locations,
        locations_snapshot=_capture_exact_value_state(locations),
    )


def _has_exact_intrinsic_spec_state(
    spec: importlib.machinery.ModuleSpec,
    state: _VerifiedIntrinsicSpecState,
) -> bool:
    return (
        type(state) is _VerifiedIntrinsicSpecState
        and spec.loader_state is state.loader_state
        and _has_exact_value_state(spec.loader_state, state.loader_state_snapshot)
        and spec.submodule_search_locations is state.locations
        and _has_exact_value_state(
            spec.submodule_search_locations,
            state.locations_snapshot,
        )
    )


@dataclass(frozen=True, slots=True)
class _VerifiedExtensionRegistrationSeal:
    """One native loader's exact, one-time finalized namespace authority."""

    parent_record: _VerifiedDependencyExtensionParent
    global_baseline: Mapping[str, object]
    descendants: Mapping[str, object]
    pseudo_modules: Mapping[str, _VerifiedDependencyPseudoModule]
    pseudo_objects: Mapping[str, _VerifiedDependencyPseudoObject]
    global_modules: Mapping[str, _VerifiedDependencyGlobalModule]
    native_exports: Mapping[str, object]


_PseudoModuleRegistrar = Callable[
    [str, Path, ModuleType, tuple[str, str, int, str], Mapping[str, object]],
    _VerifiedExtensionRegistrationSeal,
]
_BuiltinFrozenRegistrar = Callable[
    [
        str,
        ModuleType,
        importlib.machinery.ModuleSpec,
        "_VerifiedBuiltinFrozenLoader",
        type,
        str,
        str,
        str,
        object,
    ],
    _VerifiedBuiltinFrozenModule,
]
_HostModuleRegistrar = Callable[
    [
        str,
        ModuleType,
        importlib.machinery.ModuleSpec,
        "_VerifiedHostLoader",
        importlib.abc.Loader,
        Path,
        str,
        str,
        object,
    ],
    _VerifiedHostModuleSpec,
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


def _exact_sys_module_items() -> tuple[tuple[str, object], ...]:
    """Snapshot only the interpreter's exact built-in module namespace shape."""
    if type(sys.modules) is not dict:
        _refuse("the loaded dependency namespace is not an exact dictionary")
    items = tuple(sys.modules.items())
    if any(type(name) is not str for name, _candidate in items):
        _refuse("the loaded dependency namespace contains an invalid module key")
    return cast(tuple[tuple[str, object], ...], items)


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


class _VerifiedMemorySourceLoader:
    """Execute one verified source blob and carry its runtime attestation."""

    _IMMUTABLE_FIELDS = frozenset(
        {
            "_fullname",
            "_path",
            "_payload",
            "_payload_sha256",
            "_validate_runtime",
            "mrie_source_only_attestation",
        }
    )

    __slots__ = (
        "_fullname",
        "_loaded_callables",
        "_loaded_module",
        "_loaded_module_identity",
        "_loaded_namespace",
        "_loaded_namespace_identity",
        "_path",
        "_payload",
        "_payload_sha256",
        "_spec",
        "_spec_identity",
        "_validate_runtime",
        "mrie_source_only_attestation",
    )

    def __setattr__(self, name: str, value: object) -> None:
        if name in self._IMMUTABLE_FIELDS and hasattr(self, name):
            raise AttributeError("the verified MRIE source loader identity is read-only")
        if name in {"_spec", "_spec_identity"} and getattr(self, name, None) is not None:
            raise AttributeError("the verified MRIE source loader lifecycle is read-only")
        if (
            name
            in {
                "_loaded_callables",
                "_loaded_module",
                "_loaded_module_identity",
                "_loaded_namespace",
                "_loaded_namespace_identity",
            }
            and getattr(self, name, None) is not None
        ):
            raise AttributeError("the verified MRIE source module seal is read-only")
        object.__setattr__(self, name, value)

    def __init__(
        self,
        fullname: str,
        path: Path,
        payload: bytes,
        attestation: tuple[str, str, str, str, str, str],
        validate_runtime: Callable[[], None] | None = None,
    ) -> None:
        self._fullname = fullname
        self._path = path
        self._payload = payload
        if validate_runtime is not None and (
            type(getattr(validate_runtime, "__self__", None)) is not ExactDependencyFinder
            or getattr(validate_runtime, "__func__", None)
            is not ExactDependencyFinder._validate_import_machinery_boundary
        ):
            _refuse("the verified MRIE source runtime validator is invalid")
        self._validate_runtime = validate_runtime
        if (
            type(attestation) is not tuple
            or len(attestation) != 6
            or any(type(item) is not str for item in attestation)
            or not path.as_posix().casefold().endswith(attestation[4].casefold())
            or len(attestation[5]) != 64
            or any(character not in _SHA256_HEX for character in attestation[5])
            or hashlib.sha256(payload).hexdigest().upper() != attestation[5]
        ):
            _refuse("the verified MRIE source loader attestation is invalid")
        self._payload_sha256 = attestation[5]
        self._spec: importlib.machinery.ModuleSpec | None = None
        self._spec_identity: importlib.machinery.ModuleSpec | None = None
        self._loaded_module: ModuleType | None = None
        self._loaded_module_identity: ModuleType | None = None
        self._loaded_namespace: Mapping[str, object] | None = None
        self._loaded_namespace_identity: Mapping[str, object] | None = None
        self._loaded_callables: tuple[_VerifiedCallableState, ...] | None = None
        self.mrie_source_only_attestation = attestation

    def create_module(self, spec: importlib.machinery.ModuleSpec) -> None:
        if (
            type(cast(object, spec)) is not importlib.machinery.ModuleSpec
            or type(spec.name) is not str
            or spec.name != self._fullname
            or cast(Any, spec).loader is not self
            or self._spec is not None
            or self._spec_identity is not None
        ):
            _refuse("a verified MRIE source loader lifecycle is invalid")
        self._spec = spec
        self._spec_identity = spec
        return None

    def exec_module(self, module: ModuleType) -> None:
        validator = self._validate_runtime
        if validator is not None:
            validator()
        namespace = _VARS(module) if type(module) is ModuleType else {}
        spec_object = self._spec
        if spec_object is None:
            _refuse("a verified MRIE source loader lifecycle is invalid")
        spec = spec_object
        if type(cast(object, spec)) is not importlib.machinery.ModuleSpec:
            _refuse("a verified MRIE source loader lifecycle is invalid")
        expected_keys = {
            "__cached__",
            "__doc__",
            "__file__",
            "__loader__",
            "__name__",
            "__package__",
            "__spec__",
        }
        if spec.submodule_search_locations is not None:
            expected_keys.add("__path__")
        if (
            spec is not self._spec_identity
            or type(spec.name) is not str
            or spec.name != self._fullname
            or cast(Any, spec).loader is not self
            or type(cast(object, module)) is not ModuleType
            or set(namespace) != expected_keys
            or namespace.get("__name__") != self._fullname
            or namespace.get("__doc__") is not None
            or namespace.get("__package__") != spec.parent
            or namespace.get("__loader__") is not self
            or namespace.get("__spec__") is not spec
            or namespace.get("__file__") != spec.origin
            or namespace.get("__cached__") != spec.cached
            or (
                spec.submodule_search_locations is not None
                and namespace.get("__path__") is not spec.submodule_search_locations
            )
            or "__builtins__" in namespace
            or sys.modules.get(self._fullname) is not module
            or type(self._payload) is not bytes
            or type(self._payload_sha256) is not str
            or hashlib.sha256(self._payload).hexdigest().upper() != self._payload_sha256
            or self.mrie_source_only_attestation[5] != self._payload_sha256
            or self._loaded_module is not None
            or self._loaded_module_identity is not None
            or self._loaded_namespace is not None
            or self._loaded_namespace_identity is not None
            or self._loaded_callables is not None
        ):
            _refuse("a verified MRIE source module was preseeded before execution")
        code: CodeType = _COMPILE(
            self._payload,
            str(self._path),
            "exec",
            dont_inherit=True,
        )
        _EXEC(code, namespace)
        if validator is not None:
            validator()
        if namespace.get("__builtins__") is not _BUILTINS:
            _refuse("a verified MRIE source module has invalid builtins")
        frozen_namespace = MappingProxyType(dict(namespace))
        self._loaded_module = module
        self._loaded_module_identity = module
        self._loaded_namespace = frozen_namespace
        self._loaded_namespace_identity = frozen_namespace
        self._loaded_callables = tuple(
            _capture_callable_state(value)
            for value in namespace.values()
            if type(value) is FunctionType
        )

    def _has_exact_loaded_namespace(self, module: ModuleType) -> bool:
        namespace = _VARS(module) if type(module) is ModuleType else {}
        baseline = self._loaded_namespace
        callables = self._loaded_callables
        return (
            self._loaded_module is module
            and self._loaded_module is self._loaded_module_identity
            and type(baseline) is MappingProxyType
            and baseline is self._loaded_namespace_identity
            and _has_exact_module_namespace_growth(self._fullname, namespace, baseline)
            and namespace.get("__builtins__") is _BUILTINS
            and type(callables) is tuple
            and all(
                type(state) is _VerifiedCallableState and _has_exact_callable_state(state)
                for state in callables
            )
        )


class _VerifiedBuiltinFrozenLoader:
    """Bind a post-activation built-in/frozen module to its real importer lifecycle."""

    __slots__ = (
        "_construction_identity",
        "_created_module",
        "_created_module_identity",
        "_created_module_name",
        "_created_module_name_identity",
        "_created_module_namespace",
        "_created_module_namespace_identity",
        "_created_module_returned_none",
        "_created_module_returned_none_identity",
        "_delegate",
        "_delegate_exec_module",
        "_delegate_exec_state",
        "_delegate_exec_token",
        "_exec_code",
        "_exec_function",
        "_fullname",
        "_load_finalized",
        "_origin",
        "_register_module",
        "_registration_record",
        "_registration_record_identity",
        "_spec",
        "_spec_identity",
        "_spec_state",
        "_spec_state_identity",
        "_validate_import_machinery",
    )

    def __init__(
        self,
        fullname: str,
        spec: importlib.machinery.ModuleSpec,
        delegate: type,
        origin: str,
        validate_import_machinery: Callable[[], None],
        register_module: _BuiltinFrozenRegistrar,
    ) -> None:
        self._fullname = fullname
        self._spec = spec
        self._spec_identity = spec
        spec_state = _capture_intrinsic_spec_state(spec)
        self._spec_state = spec_state
        self._spec_state_identity = spec_state
        self._delegate = delegate
        self._origin = origin
        self._validate_import_machinery = validate_import_machinery
        self._register_module = register_module
        exec_function = vars(_VerifiedBuiltinFrozenLoader).get("exec_module")
        if type(exec_function) is not FunctionType:
            _refuse("the built-in/frozen wrapper execution function is invalid")
        self._exec_function = exec_function
        self._exec_code = exec_function.__code__
        self._created_module: ModuleType | None = None
        self._created_module_identity: ModuleType | None = None
        self._created_module_returned_none: bool | None = None
        self._created_module_returned_none_identity: bool | None = None
        self._created_module_name: str | None = None
        self._created_module_name_identity: str | None = None
        self._created_module_namespace: Mapping[str, object] | None = None
        self._created_module_namespace_identity: Mapping[str, object] | None = None
        self._registration_record: _VerifiedBuiltinFrozenModule | None = None
        self._registration_record_identity: _VerifiedBuiltinFrozenModule | None = None
        self._delegate_exec_token: object | None = None
        self._delegate_exec_state: object | None = None
        self._delegate_exec_module: ModuleType | None = None
        self._load_finalized = False
        self._construction_identity: tuple[object, ...] = (
            fullname,
            spec,
            delegate,
            origin,
            validate_import_machinery,
            register_module,
            spec_state,
            exec_function,
            self._exec_code,
        )

    def _has_exact_construction_identity(self) -> bool:
        (
            fullname,
            spec,
            delegate,
            origin,
            validator,
            registrar,
            spec_state,
            exec_function,
            exec_code,
        ) = self._construction_identity
        finder = getattr(validator, "__self__", None)
        machinery_seal = getattr(finder, "_import_machinery_seal", None)
        if type(machinery_seal) is not _ImportMachinerySeal:
            return False
        expected_delegate = machinery_seal.machinery_bindings.get(
            "BuiltinImporter" if origin == "built-in" else "FrozenImporter"
        )
        expected_spec_type = machinery_seal.machinery_bindings.get("ModuleSpec")
        return (
            type(fullname) is str
            and self._fullname is fullname
            and self._spec is spec
            and self._spec_identity is spec
            and type(spec) is cast(Any, expected_spec_type)
            and type(spec.name) is str
            and spec.name == fullname
            and cast(Any, spec).loader is self
            and type(spec.origin) is str
            and spec.origin == origin
            and type(origin) is str
            and origin in {"built-in", "frozen"}
            and self._delegate is delegate
            and delegate is expected_delegate
            and self._origin is origin
            and self._validate_import_machinery is validator
            and self._register_module is registrar
            and type(finder) is ExactDependencyFinder
            and registrar is finder._builtin_frozen_registrar
            and finder._builtin_frozen_registrar is finder._builtin_frozen_registrar_identity
            and spec_state is self._spec_state
            and self._spec_state is self._spec_state_identity
            and _has_exact_intrinsic_spec_state(spec, spec_state)
            and exec_function is self._exec_function
            and exec_code is self._exec_code
            and vars(_VerifiedBuiltinFrozenLoader).get("exec_module") is exec_function
            and type(exec_function) is FunctionType
            and exec_function.__code__ is exec_code
            and type(self._construction_identity) is tuple
        )

    def _validate_boundary(self) -> None:
        validator = self._validate_import_machinery
        finder = getattr(validator, "__self__", None)
        if (
            type(finder) is not ExactDependencyFinder
            or getattr(validator, "__func__", None)
            is not ExactDependencyFinder._validate_import_machinery_boundary
            or not self._has_exact_construction_identity()
        ):
            _refuse("a built-in/frozen loader lost its exact import boundary")
        validator()

    def create_module(self, spec: importlib.machinery.ModuleSpec) -> ModuleType | None:
        self._validate_boundary()
        if (
            spec is not self._spec
            or self._created_module_returned_none is not None
            or self._registration_record is not None
            or self._delegate_exec_state is not None
            or self._delegate_exec_module is not None
            or self._load_finalized
        ):
            _refuse("a built-in/frozen loader lifecycle is invalid")
        descriptor = vars(self._delegate).get("create_module")
        if type(descriptor) is not staticmethod or type(descriptor.__func__) is not FunctionType:
            _refuse("a built-in/frozen importer create function changed")
        try:
            created = descriptor.__func__(spec)
        except BaseException:
            self._delegate_exec_state = False
            raise
        if created is not None and type(created) is not ModuleType:
            self._delegate_exec_state = False
            _refuse("a built-in/frozen importer created an invalid module")
        created_name = vars(created).get("__name__") if created is not None else None
        if created is not None and type(created_name) is not str:
            _refuse("a built-in/frozen importer created an unnamed module")
        self._created_module = created
        self._created_module_identity = created
        returned_none = created is None
        self._created_module_returned_none = returned_none
        self._created_module_returned_none_identity = returned_none
        self._created_module_name = created_name
        self._created_module_name_identity = created_name
        created_namespace = None if created is None else MappingProxyType(dict(vars(created)))
        self._created_module_namespace = created_namespace
        self._created_module_namespace_identity = created_namespace
        self._validate_boundary()
        return created

    def exec_module(self, module: ModuleType) -> None:
        self._validate_boundary()
        spec_object = self._spec
        if type(cast(object, spec_object)) is not importlib.machinery.ModuleSpec:
            _refuse("a built-in/frozen loader lifecycle is invalid")
        spec = spec_object
        returned_none = self._created_module_returned_none
        namespace = vars(module) if type(module) is ModuleType else {}
        created_namespace = self._created_module_namespace
        if (
            type(returned_none) is not bool
            or returned_none is not self._created_module_returned_none_identity
            or self._created_module is not self._created_module_identity
            or self._created_module_name is not self._created_module_name_identity
            or self._created_module_namespace is not self._created_module_namespace_identity
            or self._registration_record is not None
            or self._registration_record_identity is not None
            or self._delegate_exec_state is not None
            or self._delegate_exec_module is not None
            or self._load_finalized
            or type(cast(object, module)) is not ModuleType
            or (not returned_none and self._created_module is not module)
            or namespace.get("__spec__") is not spec
            or namespace.get("__loader__") is not self
            or sys.modules.get(self._fullname) is not module
            or getattr(spec, "_initializing", None) is not True
        ):
            _refuse("a built-in/frozen loader lifecycle is invalid")
        if returned_none:
            expected_keys = {
                "__doc__",
                "__loader__",
                "__name__",
                "__package__",
                "__spec__",
            }
            if self._origin == "frozen":
                expected_keys.add("__file__")
            if self._spec_state.locations is not None:
                expected_keys.add("__path__")
            loader_state = self._spec_state.loader_state
            expected_file = (
                vars(loader_state).get("filename")
                if type(loader_state) is SimpleNamespace
                else None
            )
            if (
                set(namespace) != expected_keys
                or namespace.get("__name__") != self._fullname
                or namespace.get("__doc__") is not None
                or namespace.get("__package__") != spec.parent
                or namespace.get("__loader__") is not self
                or namespace.get("__spec__") is not spec
                or (
                    self._origin == "frozen"
                    and (
                        type(expected_file) is not str
                        or namespace.get("__file__") is not expected_file
                    )
                )
                or (
                    self._spec_state.locations is not None
                    and namespace.get("__path__") is not self._spec_state.locations
                )
            ):
                _refuse("a built-in/frozen module was preseeded before execution")
        else:
            initialized_metadata = {"__loader__", "__package__", "__spec__"}
            if (
                type(created_namespace) is not MappingProxyType
                or set(namespace) != set(created_namespace)
                or any(
                    key not in initialized_metadata and namespace.get(key) is not value
                    for key, value in created_namespace.items()
                )
                or namespace.get("__name__") != self._fullname
                or namespace.get("__package__") != spec.parent
                or namespace.get("__loader__") is not self
                or namespace.get("__spec__") is not spec
                or "__builtins__" in namespace
            ):
                _refuse("a built-in/frozen module changed before execution")
        descriptor = vars(self._delegate).get("exec_module")
        if type(descriptor) is not staticmethod or type(descriptor.__func__) is not FunctionType:
            _refuse("a built-in/frozen importer execution function changed")
        self._delegate_exec_state = self
        self._delegate_exec_module = module
        try:
            descriptor.__func__(module)
            self._validate_boundary()
        except BaseException:
            self._delegate_exec_state = False
            raise
        if self._delegate_exec_state is not self or self._delegate_exec_module is not module:
            self._delegate_exec_state = False
            _refuse("a built-in/frozen importer lifecycle changed during execution")
        delegate_completed = True
        if delegate_completed is not True:
            _refuse("a built-in/frozen importer did not complete")
        lifecycle_token = object()
        self._delegate_exec_token = lifecycle_token
        self._delegate_exec_state = lifecycle_token
        module_name = namespace.get("__name__")
        package = namespace.get("__package__")
        if type(module_name) is not str or type(package) is not str:
            _refuse("a built-in/frozen module has invalid exact metadata")
        registrar = cast(Any, self._register_module)
        record_object = registrar(
            self._fullname,
            module,
            spec,
            self,
            self._delegate,
            self._origin,
            module_name,
            package,
            lifecycle_token,
        )
        if (
            type(record_object) is not _VerifiedBuiltinFrozenModule  # type: ignore[unreachable]
            or record_object.loader is not self
            or self._registration_record is not record_object
            or self._registration_record_identity is not record_object
            or self._delegate_exec_state is not record_object
            or record_object.lifecycle_token is not lifecycle_token
            or self._delegate_exec_module is not module
            or self._load_finalized is not True
        ):
            self._delegate_exec_state = False
            _refuse("a built-in/frozen registration record is invalid")


def _sealed_path_loader_function(
    loader_type: type,
    name: str,
    seal: _ImportMachinerySeal,
) -> tuple[type, FunctionType] | None:
    """Return one exact path-loader function retained by the machinery seal."""
    if loader_type not in seal.path_loader_types:
        return None
    sealed_namespaces = {
        machinery_class: (expected_mro, namespace)
        for machinery_class, expected_mro, namespace in seal.class_namespaces
    }
    for owner in loader_type.__mro__:
        sealed = sealed_namespaces.get(owner)
        if sealed is None:
            continue
        expected_mro, namespace = sealed
        if owner.__mro__ != expected_mro or type(namespace) is not MappingProxyType:
            return None
        descriptor = namespace.get(name)
        if descriptor is None:
            continue
        if type(descriptor) is not FunctionType or not any(
            state.function is descriptor for state in seal.callable_states
        ):
            return None
        return owner, descriptor
    return None


class _VerifiedHostLoader:
    """Execute one base-interpreter module through an exact retained loader."""

    __slots__ = (
        "_construction_identity",
        "_create_code",
        "_create_function",
        "_create_owner",
        "_created_module",
        "_created_module_identity",
        "_created_module_name",
        "_created_module_name_identity",
        "_created_module_namespace",
        "_created_module_namespace_identity",
        "_created_module_returned_none",
        "_created_module_returned_none_identity",
        "_delegate",
        "_delegate_exec_module",
        "_delegate_exec_state",
        "_delegate_exec_token",
        "_delegate_namespace",
        "_delegate_namespace_identity",
        "_exec_code",
        "_exec_function",
        "_exec_owner",
        "_fullname",
        "_load_finalized",
        "_origin",
        "_register_module",
        "_registration_record",
        "_registration_record_identity",
        "_spec",
        "_spec_cached",
        "_spec_has_location",
        "_spec_identity",
        "_spec_origin",
        "_spec_state",
        "_spec_state_identity",
        "_validate_import_machinery",
        "_wrapper_exec_code",
        "_wrapper_exec_function",
    )

    def __init__(
        self,
        fullname: str,
        spec: importlib.machinery.ModuleSpec,
        origin: Path,
        delegate: importlib.abc.Loader,
        validate_import_machinery: Callable[[], None],
        register_module: _HostModuleRegistrar,
    ) -> None:
        finder = getattr(validate_import_machinery, "__self__", None)
        seal = getattr(finder, "_import_machinery_seal", None)
        delegate_type = type(delegate)
        create_binding = (
            _sealed_path_loader_function(delegate_type, "create_module", seal)
            if type(seal) is _ImportMachinerySeal
            else None
        )
        exec_binding = (
            _sealed_path_loader_function(delegate_type, "exec_module", seal)
            if type(seal) is _ImportMachinerySeal
            else None
        )
        delegate_namespace = (
            vars(delegate)
            if delegate_type
            in getattr(
                seal,
                "path_loader_types",
                (),
            )
            else {}
        )
        if (
            type(finder) is not ExactDependencyFinder
            or type(seal) is not _ImportMachinerySeal
            or create_binding is None
            or exec_binding is None
            or type(delegate_namespace) is not dict
            or set(delegate_namespace) != {"name", "path"}
            or type(spec.origin) is not str
            or type(spec.has_location) is not bool
            or (spec.cached is not None and type(spec.cached) is not str)
        ):
            _refuse("a trusted-host loader construction is invalid")
        create_owner, create_function = create_binding
        exec_owner, exec_function = exec_binding
        wrapper_exec_function = vars(_VerifiedHostLoader).get("exec_module")
        if type(wrapper_exec_function) is not FunctionType:
            _refuse("the trusted-host wrapper execution function is invalid")
        frozen_delegate_namespace = MappingProxyType(dict(delegate_namespace))
        spec_state = _capture_intrinsic_spec_state(spec)
        self._fullname = fullname
        self._spec = spec
        self._spec_identity = spec
        self._spec_origin = spec.origin
        self._spec_has_location = spec.has_location
        self._spec_cached = spec.cached
        self._spec_state = spec_state
        self._spec_state_identity = spec_state
        self._origin = origin
        self._delegate = delegate
        self._delegate_namespace = frozen_delegate_namespace
        self._delegate_namespace_identity = frozen_delegate_namespace
        self._validate_import_machinery = validate_import_machinery
        self._register_module = register_module
        self._create_owner = create_owner
        self._create_function = create_function
        self._create_code = create_function.__code__
        self._exec_owner = exec_owner
        self._exec_function = exec_function
        self._exec_code = exec_function.__code__
        self._wrapper_exec_function = wrapper_exec_function
        self._wrapper_exec_code = wrapper_exec_function.__code__
        self._created_module: ModuleType | None = None
        self._created_module_identity: ModuleType | None = None
        self._created_module_returned_none: bool | None = None
        self._created_module_returned_none_identity: bool | None = None
        self._created_module_name: str | None = None
        self._created_module_name_identity: str | None = None
        self._created_module_namespace: Mapping[str, object] | None = None
        self._created_module_namespace_identity: Mapping[str, object] | None = None
        self._delegate_exec_state: object | None = None
        self._delegate_exec_token: object | None = None
        self._delegate_exec_module: ModuleType | None = None
        self._registration_record: _VerifiedHostModuleSpec | None = None
        self._registration_record_identity: _VerifiedHostModuleSpec | None = None
        self._load_finalized = False
        self._construction_identity: tuple[object, ...] = (
            fullname,
            spec,
            self._spec_origin,
            self._spec_has_location,
            self._spec_cached,
            spec_state,
            origin,
            delegate,
            frozen_delegate_namespace,
            validate_import_machinery,
            register_module,
            create_owner,
            create_function,
            self._create_code,
            exec_owner,
            exec_function,
            self._exec_code,
            wrapper_exec_function,
            self._wrapper_exec_code,
        )

    def _has_exact_construction_identity(self) -> bool:
        (
            fullname,
            spec,
            spec_origin,
            spec_has_location,
            spec_cached,
            spec_state,
            origin,
            delegate,
            delegate_namespace,
            validator,
            registrar,
            create_owner,
            create_function,
            create_code,
            exec_owner,
            exec_function,
            exec_code,
            wrapper_exec_function,
            wrapper_exec_code,
        ) = self._construction_identity
        finder = getattr(validator, "__self__", None)
        seal = getattr(finder, "_import_machinery_seal", None)
        if type(finder) is not ExactDependencyFinder or type(seal) is not _ImportMachinerySeal:
            return False
        current_create = _sealed_path_loader_function(type(delegate), "create_module", seal)
        current_exec = _sealed_path_loader_function(type(delegate), "exec_module", seal)
        delegate_values = vars(delegate) if type(delegate) in seal.path_loader_types else {}
        return (
            type(fullname) is str
            and self._fullname is fullname
            and self._spec is spec
            and self._spec_identity is spec
            and type(spec) is cast(Any, seal.machinery_bindings.get("ModuleSpec"))
            and type(spec.name) is str
            and spec.name == fullname
            and cast(Any, spec).loader is self
            and type(spec_origin) is str
            and spec.origin is spec_origin
            and type(spec_has_location) is bool
            and spec.has_location is spec_has_location
            and spec.cached is spec_cached
            and spec_state is self._spec_state
            and self._spec_state is self._spec_state_identity
            and _has_exact_intrinsic_spec_state(spec, spec_state)
            and type(origin) is type(EXPECTED_ROOT)
            and self._origin is origin
            and type(spec.origin) is str
            and os.path.normcase(os.path.abspath(spec.origin))
            == os.path.normcase(os.path.abspath(origin))
            and self._delegate is delegate
            and type(delegate) in seal.path_loader_types
            and type(delegate_namespace) is MappingProxyType
            and delegate_namespace is self._delegate_namespace
            and self._delegate_namespace is self._delegate_namespace_identity
            and type(delegate_values) is dict
            and set(delegate_values) == set(delegate_namespace)
            and all(delegate_values.get(key) is value for key, value in delegate_namespace.items())
            and self._validate_import_machinery is validator
            and self._register_module is registrar
            and registrar is finder._host_module_registrar
            and finder._host_module_registrar is finder._host_module_registrar_identity
            and current_create is not None
            and current_create[0] is create_owner
            and current_create[1] is create_function
            and self._create_owner is create_owner
            and self._create_function is create_function
            and type(create_function) is FunctionType
            and create_function.__code__ is create_code
            and self._create_code is create_code
            and current_exec is not None
            and current_exec[0] is exec_owner
            and current_exec[1] is exec_function
            and self._exec_owner is exec_owner
            and self._exec_function is exec_function
            and type(exec_function) is FunctionType
            and exec_function.__code__ is exec_code
            and self._exec_code is exec_code
            and self._wrapper_exec_function is wrapper_exec_function
            and self._wrapper_exec_code is wrapper_exec_code
            and vars(_VerifiedHostLoader).get("exec_module") is wrapper_exec_function
            and type(wrapper_exec_function) is FunctionType
            and wrapper_exec_function.__code__ is wrapper_exec_code
            and finder._trusted_host_origin(origin)
            and type(self._construction_identity) is tuple
        )

    def _validate_boundary(self) -> None:
        validator = self._validate_import_machinery
        finder = getattr(validator, "__self__", None)
        if (
            type(finder) is not ExactDependencyFinder
            or getattr(validator, "__func__", None)
            is not ExactDependencyFinder._validate_import_machinery_boundary
        ):
            _refuse("a trusted-host loader lost its exact import boundary")
        validator()
        if not self._has_exact_construction_identity():
            _refuse("a trusted-host loader lost its exact construction identity")

    def _has_exact_pre_exec_binding(self, module: ModuleType) -> bool:
        namespace = vars(module) if type(module) is ModuleType else {}
        returned_none = self._created_module_returned_none
        created_namespace = self._created_module_namespace
        expected_module_name = (
            self._fullname if returned_none is True else self._created_module_name
        )
        base_keys = {"__doc__", "__loader__", "__name__", "__package__", "__spec__"}
        if self._spec_has_location:
            base_keys.add("__file__")
        if self._spec_cached is not None:
            base_keys.add("__cached__")
        if self._spec_state.locations is not None:
            base_keys.add("__path__")
        expected_keys = set(base_keys)
        if type(created_namespace) is MappingProxyType:
            expected_keys.update(created_namespace)
        managed_keys = {
            "__cached__",
            "__doc__",
            "__file__",
            "__loader__",
            "__name__",
            "__package__",
            "__path__",
            "__spec__",
        }
        return (
            type(returned_none) is bool
            and returned_none is self._created_module_returned_none_identity
            and self._created_module is self._created_module_identity
            and self._created_module_name is self._created_module_name_identity
            and self._created_module_namespace is self._created_module_namespace_identity
            and type(cast(object, module)) is ModuleType
            and (returned_none or self._created_module is module)
            and type(namespace) is dict
            and set(namespace) == expected_keys
            and "__builtins__" not in namespace
            and type(expected_module_name) is str
            and type(namespace.get("__name__")) is str
            and namespace.get("__name__") == expected_module_name
            and namespace.get("__package__") == self._spec.parent
            and namespace.get("__loader__") is self
            and namespace.get("__spec__") is self._spec
            and (
                not self._spec_has_location
                or (
                    namespace.get("__file__") is self._spec_origin
                    and namespace.get("__cached__") is self._spec_cached
                )
            )
            and (
                self._spec_state.locations is None
                or namespace.get("__path__") is self._spec_state.locations
            )
            and (
                returned_none
                or (
                    type(created_namespace) is MappingProxyType
                    and "__builtins__" not in created_namespace
                    and all(
                        key in managed_keys or namespace.get(key) is value
                        for key, value in created_namespace.items()
                    )
                )
            )
            and sys.modules.get(self._fullname) is module
            and getattr(self._spec, "_initializing", None) is True
        )

    def _has_exact_loaded_binding(self, module: ModuleType) -> bool:
        namespace = vars(module) if type(module) is ModuleType else {}
        returned_none = self._created_module_returned_none
        expected_module_name = (
            self._fullname if returned_none is True else self._created_module_name
        )
        return (
            self._has_exact_construction_identity()
            and type(namespace) is dict
            and type(expected_module_name) is str
            and type(namespace.get("__name__")) is str
            and namespace.get("__name__") == expected_module_name
            and type(namespace.get("__package__")) is str
            and namespace.get("__package__") == self._spec.parent
            and namespace.get("__loader__") is self
            and namespace.get("__spec__") is self._spec
            and (
                not self._spec_has_location
                or (
                    namespace.get("__file__") is self._spec_origin
                    and namespace.get("__cached__") is self._spec_cached
                )
            )
            and (
                self._spec_state.locations is None
                or namespace.get("__path__") is self._spec_state.locations
            )
            and sys.modules.get(self._fullname) is module
            and getattr(self._spec, "_initializing", None) is True
        )

    def create_module(self, spec: importlib.machinery.ModuleSpec) -> ModuleType | None:
        self._validate_boundary()
        if (
            spec is not self._spec
            or self._created_module_returned_none is not None
            or self._registration_record is not None
            or self._delegate_exec_state is not None
            or self._delegate_exec_module is not None
            or self._load_finalized
        ):
            _refuse("a trusted-host loader lifecycle is invalid")
        try:
            created = self._create_function(self._delegate, spec)
            self._validate_boundary()
        except BaseException:
            self._delegate_exec_state = False
            raise
        if created is not None and type(created) is not ModuleType:
            self._delegate_exec_state = False
            _refuse("a trusted-host loader created an invalid module")
        created_namespace = vars(created) if created is not None else None
        if created_namespace is not None and "__builtins__" in created_namespace:
            self._delegate_exec_state = False
            _refuse("a trusted-host module was preseeded before execution")
        created_name = created_namespace.get("__name__") if created_namespace is not None else None
        if created is not None and type(created_name) is not str:
            self._delegate_exec_state = False
            _refuse("a trusted-host loader created an unnamed module")
        returned_none = created is None
        frozen_namespace = (
            None if created_namespace is None else MappingProxyType(dict(created_namespace))
        )
        self._created_module = created
        self._created_module_identity = created
        self._created_module_returned_none = returned_none
        self._created_module_returned_none_identity = returned_none
        self._created_module_name = created_name
        self._created_module_name_identity = created_name
        self._created_module_namespace = frozen_namespace
        self._created_module_namespace_identity = frozen_namespace
        return created

    def exec_module(self, module: ModuleType) -> None:
        self._validate_boundary()
        if (
            self._registration_record is not None
            or self._registration_record_identity is not None
            or self._delegate_exec_state is not None
            or self._delegate_exec_token is not None
            or self._delegate_exec_module is not None
            or self._load_finalized
            or not self._has_exact_pre_exec_binding(module)
        ):
            _refuse("a trusted-host loader lifecycle is invalid")
        self._delegate_exec_state = self
        self._delegate_exec_module = module
        try:
            self._exec_function(self._delegate, module)
            self._validate_boundary()
            if (
                self._delegate_exec_state is not self
                or self._delegate_exec_module is not module
                or not self._has_exact_loaded_binding(module)
            ):
                _refuse("a trusted-host loader binding changed during execution")
        except BaseException:
            self._delegate_exec_state = False
            raise
        delegate_completed = True
        if delegate_completed is not True:
            _refuse("a trusted-host loader did not complete")
        lifecycle_token = object()
        self._delegate_exec_token = lifecycle_token
        self._delegate_exec_state = lifecycle_token
        namespace = vars(module)
        module_name = namespace.get("__name__")
        package = namespace.get("__package__")
        if type(module_name) is not str or type(package) is not str:
            self._delegate_exec_state = False
            _refuse("a trusted-host module has invalid exact metadata")
        registrar = cast(Any, self._register_module)
        try:
            record_object = registrar(
                self._fullname,
                module,
                self._spec,
                self,
                self._delegate,
                self._origin,
                module_name,
                package,
                lifecycle_token,
            )
        except BaseException:
            self._delegate_exec_state = False
            raise
        if (
            type(record_object) is not _VerifiedHostModuleSpec  # type: ignore[unreachable]
            or record_object.loader is not self
            or self._registration_record is not record_object
            or self._registration_record_identity is not record_object
            or self._delegate_exec_state is not record_object
            or record_object.lifecycle_token is not lifecycle_token
            or self._delegate_exec_module is not module
            or self._load_finalized is not True
        ):
            self._delegate_exec_state = False
            _refuse("a trusted-host registration record is invalid")

    def __getattr__(self, name: str) -> object:
        return getattr(self._delegate, name)


class _VerifiedDependencyLoader:
    """Wrap one normal loader while a retained handle freezes its exact origin."""

    __slots__ = (
        "_construction_identity",
        "_created_extension_module",
        "_created_extension_module_identity",
        "_created_module",
        "_created_module_identity",
        "_created_module_namespace",
        "_created_module_namespace_identity",
        "_created_module_returned_none",
        "_created_module_returned_none_identity",
        "_delegate",
        "_delegate_namespace",
        "_delegate_namespace_identity",
        "_extension_created_module_name",
        "_extension_created_module_name_identity",
        "_extension_created_module_returned_none",
        "_extension_created_module_returned_none_identity",
        "_extension_descendant_baseline",
        "_extension_descendant_baseline_identity",
        "_extension_global_baseline",
        "_extension_global_baseline_identity",
        "_extension_load_finalized",
        "_extension_registration_seal",
        "_extension_registration_seal_identity",
        "_extension_spec",
        "_extension_spec_identity",
        "_fullname",
        "_guard",
        "_is_native_extension",
        "_loaded_callables",
        "_loaded_module",
        "_loaded_module_identity",
        "_loaded_namespace",
        "_loaded_namespace_identity",
        "_origin",
        "_register_pseudo_modules",
        "mrie_dependency_runtime_attestation",
    )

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
        finder = getattr(register_pseudo_modules, "__self__", None)
        machinery_seal = getattr(finder, "_import_machinery_seal", None)
        if (
            type(finder) is not ExactDependencyFinder
            or type(machinery_seal) is not _ImportMachinerySeal
        ):
            _refuse("a frozen dependency loader lacks an exact import machinery seal")
        self._is_native_extension = type(delegate) is machinery_seal.machinery_bindings.get(
            "ExtensionFileLoader"
        )
        if type(vars(delegate)) is not dict or set(vars(delegate)) != {"name", "path"}:
            _refuse("a frozen dependency loader has an invalid instance namespace")
        delegate_namespace = MappingProxyType(dict(vars(delegate)))
        self._delegate_namespace = delegate_namespace
        self._delegate_namespace_identity = delegate_namespace
        self._construction_identity: tuple[object, ...] = (
            fullname,
            origin,
            delegate,
            guard,
            register_pseudo_modules,
            self._is_native_extension,
            delegate_namespace,
        )
        self._created_module: ModuleType | None = None
        self._created_module_identity: ModuleType | None = None
        self._created_module_namespace: Mapping[str, object] | None = None
        self._created_module_namespace_identity: Mapping[str, object] | None = None
        self._created_module_returned_none: bool | None = None
        self._created_module_returned_none_identity: bool | None = None
        self._loaded_module: ModuleType | None = None
        self._loaded_module_identity: ModuleType | None = None
        self._loaded_namespace: Mapping[str, object] | None = None
        self._loaded_namespace_identity: Mapping[str, object] | None = None
        self._loaded_callables: tuple[_VerifiedCallableState, ...] | None = None
        self._extension_spec: importlib.machinery.ModuleSpec | None = None
        self._extension_spec_identity: importlib.machinery.ModuleSpec | None = None
        self._extension_descendant_baseline: dict[str, object] | None = None
        self._extension_descendant_baseline_identity: dict[str, object] | None = None
        self._extension_global_baseline: Mapping[str, object] | None = None
        self._extension_global_baseline_identity: Mapping[str, object] | None = None
        self._created_extension_module: ModuleType | None = None
        self._created_extension_module_identity: ModuleType | None = None
        self._extension_created_module_returned_none: bool | None = None
        self._extension_created_module_returned_none_identity: bool | None = None
        self._extension_created_module_name: str | None = None
        self._extension_created_module_name_identity: str | None = None
        self._extension_registration_seal: _VerifiedExtensionRegistrationSeal | None = None
        self._extension_registration_seal_identity: _VerifiedExtensionRegistrationSeal | None = None
        self._extension_load_finalized = False
        self.mrie_dependency_runtime_attestation = guard.exact_file_attestation(origin)

    def _has_exact_construction_identity(self) -> bool:
        (
            fullname,
            origin,
            delegate,
            guard,
            registrar,
            is_native,
            delegate_namespace,
        ) = self._construction_identity
        finder = getattr(registrar, "__self__", None)
        machinery_seal = getattr(finder, "_import_machinery_seal", None)
        return (
            type(fullname) is str
            and self._fullname is fullname
            and self._origin is origin
            and self._delegate is delegate
            and self._guard is guard
            and self._register_pseudo_modules is registrar
            and self._is_native_extension is is_native
            and type(finder) is ExactDependencyFinder
            and type(machinery_seal) is _ImportMachinerySeal
            and type(self._delegate) in machinery_seal.path_loader_types
            and type(getattr(self._delegate, "name", None)) is str
            and getattr(self._delegate, "name", None) == fullname
            and type(getattr(self._delegate, "path", None)) is str
            and os.path.normcase(os.path.abspath(getattr(self._delegate, "path", "")))
            == os.path.normcase(os.path.abspath(origin))
            and type(delegate_namespace) is MappingProxyType
            and set(delegate_namespace) == {"name", "path"}
            and delegate_namespace is self._delegate_namespace
            and self._delegate_namespace is self._delegate_namespace_identity
            and type(vars(self._delegate)) is dict
            and set(vars(self._delegate)) == set(delegate_namespace)
            and all(
                vars(self._delegate).get(key) is value for key, value in delegate_namespace.items()
            )
        )

    def _validate_import_machinery(self) -> None:
        finder = getattr(self._register_pseudo_modules, "__self__", None)
        if type(finder) is not ExactDependencyFinder or not self._has_exact_construction_identity():
            _refuse("the frozen dependency loader lost its import boundary")
        finder._validate_import_machinery_boundary()

    def _validate_extension_parent_binding(
        self,
        module: ModuleType,
        *,
        require_initial_package: bool,
    ) -> None:
        spec = self._extension_spec
        namespace = vars(module) if type(module) is ModuleType else {}
        module_file = namespace.get("__file__")
        spec_origin = getattr(spec, "origin", None)
        package = namespace.get("__package__")
        created_returned_none = self._extension_created_module_returned_none
        expected_module_name = (
            self._fullname if created_returned_none is True else self._extension_created_module_name
        )
        try:
            file_matches = type(module_file) is str and os.path.normcase(
                os.path.abspath(module_file)
            ) == os.path.normcase(os.path.abspath(self._origin))
            origin_matches = type(spec_origin) is str and os.path.normcase(
                os.path.abspath(spec_origin)
            ) == os.path.normcase(os.path.abspath(self._origin))
        except (OSError, TypeError, ValueError):
            file_matches = False
            origin_matches = False
        _exact_sys_module_items()
        if (
            type(cast(object, module)) is not ModuleType
            or not self._has_exact_construction_identity()
            or type(spec) is not importlib.machinery.ModuleSpec
            or spec is not self._extension_spec_identity
            or self._extension_spec is not self._extension_spec_identity
            or self._extension_descendant_baseline
            is not self._extension_descendant_baseline_identity
            or self._extension_global_baseline is not self._extension_global_baseline_identity
            or self._created_extension_module is not self._created_extension_module_identity
            or self._extension_created_module_returned_none
            is not self._extension_created_module_returned_none_identity
            or self._extension_created_module_name
            is not self._extension_created_module_name_identity
            or type(expected_module_name) is not str
            or type(spec.name) is not str
            or spec.name != self._fullname
            or cast(Any, spec).loader is not self
            or not origin_matches
            or namespace.get("__spec__") is not spec
            or namespace.get("__loader__") is not self
            or type(namespace.get("__name__")) is not str
            or namespace.get("__name__") != expected_module_name
            or not file_matches
            or type(package) is not str
            or (require_initial_package and package != getattr(spec, "parent", None))
            or sys.modules.get(self._fullname) is not module
        ):
            _set_live_dependency_failure_detail(
                module_name=self._fullname,
                relative_path=self.mrie_dependency_runtime_attestation[1],
            )
            _refuse("a frozen extension parent binding changed during initialization")

    def create_module(self, spec: importlib.machinery.ModuleSpec) -> ModuleType | None:
        self._validate_import_machinery()
        if (
            self._created_module_returned_none is not None
            or self._created_module is not None
            or self._created_module_namespace is not None
        ):
            _refuse("a frozen dependency loader was reused during module creation")
        if self._is_native_extension:
            if (
                not self._has_exact_construction_identity()
                or self._extension_descendant_baseline is not None
                or self._extension_spec is not None
                or self._extension_created_module_returned_none is not None
                or self._extension_created_module_name is not None
                or self._extension_global_baseline is not None
                or self._extension_global_baseline_identity is not None
                or self._extension_registration_seal is not None
                or self._extension_registration_seal_identity is not None
            ):
                _refuse("a frozen extension loader was reused during module creation")
            spec_origin = getattr(spec, "origin", None)
            try:
                origin_matches = type(spec_origin) is str and os.path.normcase(
                    os.path.abspath(spec_origin)
                ) == os.path.normcase(os.path.abspath(self._origin))
            except (OSError, TypeError, ValueError):
                origin_matches = False
            if (
                type(spec) is not importlib.machinery.ModuleSpec
                or type(spec.name) is not str
                or spec.name != self._fullname
                or cast(Any, spec).loader is not self
                or not origin_matches
            ):
                _refuse("a frozen extension module specification is invalid")
            self._extension_spec = spec
            self._extension_spec_identity = spec
            module_items = _exact_sys_module_items()
            global_baseline = MappingProxyType(dict(module_items))
            self._extension_global_baseline = global_baseline
            self._extension_global_baseline_identity = global_baseline
            prefix = self._fullname + "."
            self._extension_descendant_baseline = {
                name: candidate for name, candidate in module_items if name.startswith(prefix)
            }
            self._extension_descendant_baseline_identity = self._extension_descendant_baseline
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
            self._validate_import_machinery()
            if created is not None and type(created) is not ModuleType:
                _refuse("a frozen dependency loader created an invalid module")
            created_namespace = None if created is None else MappingProxyType(dict(vars(created)))
            self._created_module = created
            self._created_module_identity = created
            self._created_module_namespace = created_namespace
            self._created_module_namespace_identity = created_namespace
            returned_none = created is None
            self._created_module_returned_none = returned_none
            self._created_module_returned_none_identity = returned_none
            if self._is_native_extension:
                if created is not None and type(created) is not ModuleType:
                    _refuse("a frozen extension loader created an invalid parent module")
                created_name = vars(created).get("__name__") if created is not None else None
                if created is not None and type(created_name) is not str:
                    _refuse("a frozen extension loader created an unnamed parent module")
                self._created_extension_module = created
                self._created_extension_module_identity = created
                self._extension_created_module_returned_none = created is None
                self._extension_created_module_returned_none_identity = created is None
                self._extension_created_module_name = created_name
                self._extension_created_module_name_identity = created_name
            return created
        self._created_module_returned_none = True
        self._created_module_returned_none_identity = True
        if self._is_native_extension:
            self._extension_created_module_returned_none = True
            self._extension_created_module_returned_none_identity = True
        return None

    def exec_module(self, module: ModuleType) -> None:
        self._validate_import_machinery()
        returned_none = self._created_module_returned_none
        created_namespace = self._created_module_namespace
        namespace = vars(module) if type(module) is ModuleType else {}
        spec = namespace.get("__spec__")
        expected_module_name = (
            self._extension_created_module_name
            if self._is_native_extension and returned_none is False
            else self._fullname
        )
        if (
            type(returned_none) is not bool
            or returned_none is not self._created_module_returned_none_identity
            or self._created_module is not self._created_module_identity
            or self._created_module_namespace is not self._created_module_namespace_identity
            or type(spec) is not importlib.machinery.ModuleSpec
            or type(spec.name) is not str
            or spec.name != self._fullname
            or cast(Any, spec).loader is not self
            or namespace.get("__loader__") is not self
            or type(expected_module_name) is not str
            or namespace.get("__name__") != expected_module_name
            or namespace.get("__package__") != spec.parent
            or sys.modules.get(self._fullname) is not module
            or "__builtins__" in namespace
        ):
            _refuse("a frozen dependency module was preseeded before execution")
        expected_keys = {
            "__doc__",
            "__loader__",
            "__name__",
            "__package__",
            "__spec__",
        }
        if spec.has_location:
            expected_keys.add("__file__")
        if spec.cached is not None:
            expected_keys.add("__cached__")
        if spec.submodule_search_locations is not None:
            expected_keys.add("__path__")
        if returned_none:
            if (
                set(namespace) != expected_keys
                or namespace.get("__doc__") is not None
                or (
                    spec.has_location
                    and (
                        namespace.get("__file__") != spec.origin
                        or namespace.get("__cached__") != spec.cached
                    )
                )
                or (
                    spec.submodule_search_locations is not None
                    and namespace.get("__path__") is not spec.submodule_search_locations
                )
            ):
                _refuse("a frozen dependency module was preseeded before execution")
        else:
            allowed_metadata = {
                "__cached__",
                "__file__",
                "__loader__",
                "__package__",
                "__path__",
                "__spec__",
            }
            if (
                type(created_namespace) is not MappingProxyType
                or set(namespace)
                != set(created_namespace) | (expected_keys - set(created_namespace))
                or any(
                    key not in allowed_metadata and namespace.get(key) is not value
                    for key, value in created_namespace.items()
                )
                or (
                    spec.has_location
                    and (
                        namespace.get("__file__") != spec.origin
                        or namespace.get("__cached__") != spec.cached
                    )
                )
                or (
                    spec.submodule_search_locations is not None
                    and namespace.get("__path__") is not spec.submodule_search_locations
                )
            ):
                _refuse("a frozen dependency module changed before execution")
        if self._is_native_extension and (
            self._extension_descendant_baseline is None
            or self._extension_spec is None
            or self._extension_created_module_returned_none is None
            or self._extension_global_baseline is None
            or self._extension_global_baseline_identity is None
            or self._extension_registration_seal is not None
            or self._extension_registration_seal_identity is not None
            or self._extension_load_finalized
        ):
            _refuse("a frozen extension loader lifecycle is invalid")
        if (
            self._is_native_extension
            and self._created_extension_module is not None
            and self._created_extension_module is not module
        ):
            _refuse("a frozen extension loader changed its parent module object")
        if self._is_native_extension:
            self._validate_extension_parent_binding(
                module,
                require_initial_package=True,
            )
        self._guard.validate_file(self._origin)
        execute = getattr(self._delegate, "exec_module", None)
        if not callable(execute):
            _refuse("a frozen dependency loader cannot execute its module")
        execute(module)
        self._validate_import_machinery()
        self._guard.validate_file(self._origin)
        if self._is_native_extension:
            self._validate_extension_parent_binding(
                module,
                require_initial_package=False,
            )
            baseline = self._extension_descendant_baseline
            if baseline is None:
                _refuse("a frozen extension loader lifecycle is invalid")
            registration_seal = self._register_pseudo_modules(
                self._fullname,
                self._origin,
                module,
                self.mrie_dependency_runtime_attestation,
                MappingProxyType(baseline),
            )
            if (
                type(registration_seal) is not _VerifiedExtensionRegistrationSeal
                or registration_seal.parent_record.loader is not self
                or self._extension_registration_seal is not None
                or self._extension_registration_seal_identity is not None
            ):
                _refuse("a frozen extension registration seal is invalid")
            self._extension_registration_seal = registration_seal
            self._extension_registration_seal_identity = registration_seal
            vars(module)["__mrie_dependency_runtime_attestation__"] = (
                self.mrie_dependency_runtime_attestation
            )
            self._extension_load_finalized = True
        else:
            vars(module)["__mrie_dependency_runtime_attestation__"] = (
                self.mrie_dependency_runtime_attestation
            )
        loaded_namespace = vars(module)
        if not self._is_native_extension and loaded_namespace.get("__builtins__") is not _BUILTINS:
            _refuse("a frozen dependency module has invalid builtins")
        frozen_namespace = MappingProxyType(dict(loaded_namespace))
        self._loaded_module = module
        self._loaded_module_identity = module
        self._loaded_namespace = frozen_namespace
        self._loaded_namespace_identity = frozen_namespace
        self._loaded_callables = tuple(
            _capture_callable_state(value)
            for value in loaded_namespace.values()
            if type(value) is FunctionType
        )

    def _has_exact_loaded_namespace(self, module: ModuleType) -> bool:
        namespace = vars(module) if type(module) is ModuleType else {}
        baseline = self._loaded_namespace
        callables = self._loaded_callables
        return (
            self._loaded_module is module
            and self._loaded_module is self._loaded_module_identity
            and type(baseline) is MappingProxyType
            and baseline is self._loaded_namespace_identity
            and _has_exact_module_namespace_growth(self._fullname, namespace, baseline)
            and (self._is_native_extension or namespace.get("__builtins__") is _BUILTINS)
            and type(callables) is tuple
            and all(
                type(state) is _VerifiedCallableState and _has_exact_callable_state(state)
                for state in callables
            )
        )

    def __getattr__(self, name: str) -> object:
        return getattr(self._delegate, name)


class ExactDependencyFinder:
    """Mediate every import resolved from the complete retained `.venv` tree."""

    __slots__ = (
        "_activation_modules",
        "_activation_modules_identity",
        "_builtin_frozen_registrar",
        "_builtin_frozen_registrar_identity",
        "_expected_sys_path",
        "_guard",
        "_host_module_registrar",
        "_host_module_registrar_identity",
        "_import_machinery_seal",
        "_import_machinery_seal_identity",
        "_owner",
        "_path_importer_cache_baseline",
        "_path_importer_cache_baseline_identity",
        "_root",
        "_runtime_closure_bindings",
        "_runtime_closure_bindings_identity",
        "_runtime_closure_module_seals",
        "_runtime_closure_module_seals_identity",
        "_runtime_closure_seal_sequence",
        "_runtime_closure_seal_sequence_identity",
        "_runtime_closure_sha256",
        "_runtime_closure_state",
        "_runtime_closure_state_identity",
        "_runtime_closure_token",
        "_runtime_closure_token_identity",
        "_site_root",
        "_venv_root",
        "_verified_builtin_frozen",
        "_verified_builtin_frozen_seals",
        "_verified_builtin_frozen_seals_identity",
        "_verified_extension_children",
        "_verified_extension_globals",
        "_verified_extension_objects",
        "_verified_extension_parents",
        "_verified_host_spec_seals",
        "_verified_host_spec_seals_identity",
        "_verified_host_specs",
        "_verified_namespace_spec_seals",
        "_verified_namespace_spec_seals_identity",
        "_verified_namespace_specs",
    )

    def __init__(self, root: Path, guard: DependencyRuntimeGuard) -> None:
        self._root = root
        self._venv_root = root / Path(VENV_RELATIVE_PATH)
        self._site_root = root / Path(SITE_PACKAGES_RELATIVE_PATH)
        self._guard = guard
        self._owner: ExactMrieSourceFinder | None = None
        self._runtime_closure_token = _RUNTIME_CLOSURE_FINALIZATION_TOKEN
        self._runtime_closure_token_identity = _RUNTIME_CLOSURE_FINALIZATION_TOKEN
        self._runtime_closure_state = _RUNTIME_CLOSURE_BOOTSTRAP_OPEN
        self._runtime_closure_state_identity = _RUNTIME_CLOSURE_BOOTSTRAP_OPEN
        self._runtime_closure_bindings: Mapping[str, object] | None = None
        self._runtime_closure_bindings_identity: Mapping[str, object] | None = None
        self._runtime_closure_module_seals: Mapping[str, _VerifiedRuntimeModuleSeal] | None = None
        self._runtime_closure_module_seals_identity: (
            Mapping[str, _VerifiedRuntimeModuleSeal] | None
        ) = None
        self._runtime_closure_seal_sequence: tuple[_VerifiedRuntimeModuleSeal, ...] | None = None
        self._runtime_closure_seal_sequence_identity: (
            tuple[_VerifiedRuntimeModuleSeal, ...] | None
        ) = None
        self._runtime_closure_sha256: str | None = None
        self._expected_sys_path: tuple[str, ...] | None = None
        self._activation_modules: Mapping[str, object] | None = None
        self._activation_modules_identity: Mapping[str, object] | None = None
        self._import_machinery_seal: _ImportMachinerySeal | None = None
        self._import_machinery_seal_identity: _ImportMachinerySeal | None = None
        self._path_importer_cache_baseline: Mapping[str, _VerifiedImporterCacheEntry] | None = None
        self._path_importer_cache_baseline_identity: (
            Mapping[str, _VerifiedImporterCacheEntry] | None
        ) = None
        builtin_frozen_registrar = self._register_builtin_frozen_module
        self._builtin_frozen_registrar = builtin_frozen_registrar
        self._builtin_frozen_registrar_identity = builtin_frozen_registrar
        host_module_registrar = self._register_host_module
        self._host_module_registrar = host_module_registrar
        self._host_module_registrar_identity = host_module_registrar
        self._verified_extension_parents: dict[str, _VerifiedDependencyExtensionParent] = {}
        self._verified_extension_children: dict[str, _VerifiedDependencyPseudoModule] = {}
        self._verified_extension_objects: dict[str, _VerifiedDependencyPseudoObject] = {}
        self._verified_extension_globals: dict[str, _VerifiedDependencyGlobalModule] = {}
        self._verified_host_specs: dict[str, _VerifiedHostModuleSpec] = {}
        self._verified_namespace_specs: dict[str, _VerifiedNamespaceSpec] = {}
        self._verified_builtin_frozen: dict[str, _VerifiedBuiltinFrozenModule] = {}
        empty_host_seals: tuple[_VerifiedHostModuleSpec, ...] = ()
        self._verified_host_spec_seals = empty_host_seals
        self._verified_host_spec_seals_identity = empty_host_seals
        empty_namespace_seals: tuple[_VerifiedNamespaceSpec, ...] = ()
        self._verified_namespace_spec_seals = empty_namespace_seals
        self._verified_namespace_spec_seals_identity = empty_namespace_seals
        empty_builtin_frozen_seals: tuple[_VerifiedBuiltinFrozenModule, ...] = ()
        self._verified_builtin_frozen_seals = empty_builtin_frozen_seals
        self._verified_builtin_frozen_seals_identity = empty_builtin_frozen_seals

    @staticmethod
    def _import_machinery_classes(
        machinery_bindings: Mapping[str, object],
        abc_bindings: Mapping[str, object],
        path_hooks: tuple[object, ...],
    ) -> tuple[type, ...]:
        roots = (
            *machinery_bindings.values(),
            *abc_bindings.values(),
            *(hook for hook in path_hooks if type(hook) is type),
        )
        classes: list[type] = []
        for root_class in roots:
            if not isinstance(root_class, type):
                _refuse("the base import machinery contains a non-class binding")
            for candidate in root_class.__mro__:
                if candidate is object or candidate in classes:
                    continue
                classes.append(candidate)
        return tuple(classes)

    @staticmethod
    def _callable_functions(value: object) -> tuple[FunctionType, ...]:
        functions: list[FunctionType] = []
        if type(value) is FunctionType:
            functions.append(value)
        elif type(value) in {classmethod, staticmethod}:
            function = cast(Any, value).__func__
            if type(function) is FunctionType:
                functions.append(function)
        elif type(value) is property:
            for function in (value.fget, value.fset, value.fdel):
                if type(function) is FunctionType:
                    functions.append(function)
        return tuple(functions)

    @classmethod
    def _capture_import_machinery_seal(cls) -> _ImportMachinerySeal:
        if type(sys.path_hooks) is not list or type(sys.path_importer_cache) is not dict:
            _refuse("the base import machinery has an invalid container")
        if any(type(key) is not str for key in sys.path_importer_cache):
            _refuse("the base importer cache has an invalid key")
        machinery_names = (
            "ModuleSpec",
            "PathFinder",
            "FileFinder",
            "NamespaceLoader",
            "SourceFileLoader",
            "SourcelessFileLoader",
            "ExtensionFileLoader",
            "BuiltinImporter",
            "FrozenImporter",
        )
        abc_names = ("Loader", "MetaPathFinder")
        machinery_module = importlib.machinery
        abc_module = importlib.abc
        os_module = os
        path_module = os.path
        sys_module = sys
        if (
            type(machinery_module) is not ModuleType
            or type(abc_module) is not ModuleType
            or type(os_module) is not ModuleType
            or type(path_module) is not ModuleType
            or type(sys_module) is not ModuleType
            or type(sys.base_prefix) is not str
            or type(sys.base_exec_prefix) is not str
        ):
            _refuse("the base import machinery modules are invalid")
        machinery_bindings = MappingProxyType(
            {name: getattr(machinery_module, name, None) for name in machinery_names}
        )
        abc_bindings = MappingProxyType(
            {name: getattr(abc_module, name, None) for name in abc_names}
        )
        os_bindings = MappingProxyType(dict(vars(os_module)))
        path_bindings = MappingProxyType(dict(vars(path_module)))
        base_prefix = sys.base_prefix
        base_exec_prefix = sys.base_exec_prefix
        trusted_host_roots = tuple(
            dict.fromkeys(
                (
                    Path(os.path.abspath(base_prefix)),
                    Path(os.path.abspath(base_exec_prefix)),
                )
            )
        )
        if any(not isinstance(value, type) for value in machinery_bindings.values()) or any(
            not isinstance(value, type) for value in abc_bindings.values()
        ):
            _refuse("the base import machinery class bindings are invalid")
        path_loader_types = tuple(
            cast(type, machinery_bindings[name])
            for name in (
                "SourceFileLoader",
                "SourcelessFileLoader",
                "ExtensionFileLoader",
            )
        )
        path_hooks = tuple(sys.path_hooks)
        class_namespaces: list[tuple[type, tuple[type, ...], Mapping[str, object]]] = []
        callable_states: list[_VerifiedCallableState] = []
        module_states: list[_VerifiedModuleNamespaceState] = []
        callable_identities: set[int] = set()
        module_identities: set[int] = set()
        pending_callables: list[FunctionType] = []
        pending_modules: list[ModuleType] = []

        def enqueue(function: FunctionType) -> None:
            if id(function) not in callable_identities:
                callable_identities.add(id(function))
                pending_callables.append(function)

        def enqueue_module(module: ModuleType) -> None:
            if id(module) not in module_identities:
                module_identities.add(id(module))
                pending_modules.append(module)

        for machinery_class in cls._import_machinery_classes(
            machinery_bindings,
            abc_bindings,
            path_hooks,
        ):
            namespace = MappingProxyType(dict(vars(machinery_class)))
            class_namespaces.append((machinery_class, machinery_class.__mro__, namespace))
            for value in namespace.values():
                for function in cls._callable_functions(value):
                    enqueue(function)
        for hook in path_hooks:
            for function in cls._callable_functions(hook):
                enqueue(function)
        for module_bindings in (os_bindings, path_bindings):
            for value in module_bindings.values():
                for function in cls._callable_functions(value):
                    enqueue(function)
        enqueue_module(os_module)
        enqueue_module(path_module)
        while pending_callables or pending_modules:
            while pending_callables:
                function = pending_callables.pop()
                state = _capture_callable_state(function)
                callable_states.append(state)
                for value in state.global_bindings.values():
                    if type(value) is FunctionType:
                        enqueue(value)
                    elif type(value) is ModuleType:
                        enqueue_module(value)
            while pending_modules:
                module = pending_modules.pop()
                namespace_object = vars(module)
                namespace = MappingProxyType(dict(namespace_object))
                module_states.append(
                    _VerifiedModuleNamespaceState(
                        module=module,
                        namespace_object=namespace_object,
                        namespace=namespace,
                    )
                )
                for value in namespace.values():
                    for function in cls._callable_functions(value):
                        enqueue(function)
        return _ImportMachinerySeal(
            class_namespaces=tuple(class_namespaces),
            callable_states=tuple(callable_states),
            module_states=tuple(module_states),
            machinery_module=machinery_module,
            machinery_bindings=machinery_bindings,
            abc_module=abc_module,
            abc_bindings=abc_bindings,
            os_module=os_module,
            os_bindings=os_bindings,
            path_module=path_module,
            path_bindings=path_bindings,
            sys_module=sys_module,
            base_prefix=base_prefix,
            base_exec_prefix=base_exec_prefix,
            trusted_host_roots=trusted_host_roots,
            path_loader_types=path_loader_types,
            path_hooks_object=sys.path_hooks,
            path_hooks=path_hooks,
            importer_cache_object=sys.path_importer_cache,
        )

    def _has_exact_import_machinery_core(self) -> bool:
        seal = self._import_machinery_seal
        if (
            type(seal) is not _ImportMachinerySeal
            or seal is not self._import_machinery_seal_identity
            or type(seal.class_namespaces) is not tuple
            or type(seal.callable_states) is not tuple
            or type(seal.module_states) is not tuple
            or importlib.machinery is not seal.machinery_module
            or importlib.abc is not seal.abc_module
            or type(seal.machinery_bindings) is not MappingProxyType
            or type(seal.abc_bindings) is not MappingProxyType
            or os is not seal.os_module
            or os.path is not seal.path_module
            or type(seal.os_bindings) is not MappingProxyType
            or type(seal.path_bindings) is not MappingProxyType
            or sys is not seal.sys_module
            or type(seal.base_prefix) is not str
            or type(seal.base_exec_prefix) is not str
            or sys.base_prefix is not seal.base_prefix
            or sys.base_exec_prefix is not seal.base_exec_prefix
            or type(seal.trusted_host_roots) is not tuple
            or not seal.trusted_host_roots
            or any(
                type(root) is not type(EXPECTED_ROOT) or not root.is_absolute()
                for root in seal.trusted_host_roots
            )
            or set(vars(seal.os_module)) != set(seal.os_bindings)
            or any(
                vars(seal.os_module).get(name) is not expected
                for name, expected in seal.os_bindings.items()
            )
            or set(vars(seal.path_module)) != set(seal.path_bindings)
            or any(
                vars(seal.path_module).get(name) is not expected
                for name, expected in seal.path_bindings.items()
            )
            or any(
                getattr(seal.machinery_module, name, None) is not expected
                for name, expected in seal.machinery_bindings.items()
            )
            or any(
                getattr(seal.abc_module, name, None) is not expected
                for name, expected in seal.abc_bindings.items()
            )
            or seal.path_loader_types
            != tuple(
                cast(type, seal.machinery_bindings[name])
                for name in (
                    "SourceFileLoader",
                    "SourcelessFileLoader",
                    "ExtensionFileLoader",
                )
            )
            or type(sys.path_hooks) is not list
            or sys.path_hooks is not seal.path_hooks_object
            or len(sys.path_hooks) != len(seal.path_hooks)
            or any(
                current is not expected
                for current, expected in zip(sys.path_hooks, seal.path_hooks, strict=True)
            )
            or type(sys.path_importer_cache) is not dict
            or sys.path_importer_cache is not seal.importer_cache_object
            or any(type(key) is not str for key in sys.path_importer_cache)
        ):
            return False
        for machinery_class, expected_mro, namespace in seal.class_namespaces:
            current_namespace = vars(machinery_class)
            if (
                type(expected_mro) is not tuple
                or machinery_class.__mro__ != expected_mro
                or type(namespace) is not MappingProxyType
                or set(current_namespace) != set(namespace)
                or any(current_namespace.get(key) is not value for key, value in namespace.items())
            ):
                return False
        for module_state in seal.module_states:
            if type(module_state) is not _VerifiedModuleNamespaceState:
                return False
            module_namespace_values = vars(module_state.module)
            if (
                module_namespace_values is not module_state.namespace_object
                or type(module_state.namespace) is not MappingProxyType
                or set(module_namespace_values) != set(module_state.namespace)
                or any(
                    module_namespace_values.get(key) is not value
                    for key, value in module_state.namespace.items()
                )
            ):
                return False
        return not any(not _has_exact_callable_state(state) for state in seal.callable_states)

    @staticmethod
    def _capture_importer_cache_entry(
        key: str,
        value: object,
        seal: _ImportMachinerySeal,
    ) -> _VerifiedImporterCacheEntry:
        if type(key) is not str:
            _refuse("the base importer cache has an invalid key")
        if value is None:
            return _VerifiedImporterCacheEntry(
                key=key,
                value=None,
                namespace_keys=None,
                path=None,
                loaders_object=None,
                loaders=None,
            )
        file_finder_type = seal.machinery_bindings.get("FileFinder")
        if type(value) is not file_finder_type:
            _refuse("the base importer cache contains an unsupported finder")
        namespace = vars(value)
        expected_keys = {
            "_loaders",
            "path",
            "_path_mtime",
            "_path_cache",
            "_relaxed_path_cache",
        }
        path = namespace.get("path")
        loaders = namespace.get("_loaders")
        path_mtime = namespace.get("_path_mtime")
        path_cache = namespace.get("_path_cache")
        relaxed_path_cache = namespace.get("_relaxed_path_cache")
        try:
            path_matches = type(path) is str and os.path.normcase(os.path.abspath(path)) == (
                os.path.normcase(os.path.abspath(key))
            )
        except (OSError, TypeError, ValueError):
            path_matches = False
        if (
            type(namespace) is not dict
            or set(namespace) != expected_keys
            or not path_matches
            or type(loaders) is not list
            or not loaders
            or type(path_mtime) not in {int, float}
            or type(path_cache) is not set
            or any(type(item) is not str for item in path_cache)
            or type(relaxed_path_cache) is not set
            or any(type(item) is not str for item in relaxed_path_cache)
        ):
            _refuse("the base FileFinder cache state is invalid")
        frozen_loaders: list[tuple[str, type]] = []
        for entry in loaders:
            if (
                type(entry) is not tuple
                or len(entry) != 2
                or type(entry[0]) is not str
                or not entry[0]
                or type(entry[1]) is not type
                or entry[1] not in seal.path_loader_types
            ):
                _refuse("the base FileFinder loader table is invalid")
            frozen_loaders.append(cast(tuple[str, type], entry))
        return _VerifiedImporterCacheEntry(
            key=key,
            value=value,
            namespace_keys=tuple(sorted(expected_keys)),
            path=cast(str, path),
            loaders_object=cast(list[tuple[str, type]], loaders),
            loaders=tuple(frozen_loaders),
        )

    @staticmethod
    def _is_valid_importer_cache_entry(
        key: str,
        value: object,
        record: _VerifiedImporterCacheEntry,
        seal: _ImportMachinerySeal,
    ) -> bool:
        if (
            type(record) is not _VerifiedImporterCacheEntry
            or record.key is not key
            or record.value is not value
        ):
            return False
        if value is None:
            return (
                record.namespace_keys is None
                and record.path is None
                and record.loaders_object is None
                and record.loaders is None
            )
        if type(value) is not seal.machinery_bindings.get("FileFinder"):
            return False
        namespace = vars(value)
        if (
            type(namespace) is not dict
            or record.namespace_keys is None
            or tuple(sorted(namespace)) != record.namespace_keys
            or namespace.get("path") is not record.path
            or namespace.get("_loaders") is not record.loaders_object
            or type(namespace.get("_path_mtime")) not in {int, float}
            or type(namespace.get("_path_cache")) is not set
            or any(
                type(item) is not str for item in cast(set[object], namespace.get("_path_cache"))
            )
            or type(namespace.get("_relaxed_path_cache")) is not set
            or any(
                type(item) is not str
                for item in cast(set[object], namespace.get("_relaxed_path_cache"))
            )
            or type(record.loaders_object) is not list
            or type(record.loaders) is not tuple
            or len(record.loaders_object) != len(record.loaders)
        ):
            return False
        try:
            if os.path.normcase(os.path.abspath(cast(str, record.path))) != os.path.normcase(
                os.path.abspath(key)
            ):
                return False
        except (OSError, TypeError, ValueError):
            return False
        return all(
            current is expected
            and type(current) is tuple
            and len(current) == 2
            and type(current[0]) is str
            and type(current[1]) is type
            and current[1] in seal.path_loader_types
            for current, expected in zip(
                record.loaders_object,
                record.loaders,
                strict=True,
            )
        )

    @classmethod
    def _capture_path_importer_cache_baseline(
        cls,
        seal: _ImportMachinerySeal,
    ) -> Mapping[str, _VerifiedImporterCacheEntry]:
        records = {
            key: cls._capture_importer_cache_entry(key, value, seal)
            for key, value in sys.path_importer_cache.items()
        }
        return MappingProxyType(records)

    def _validate_import_machinery_boundary(self) -> None:
        baseline = self._path_importer_cache_baseline
        seal = self._import_machinery_seal
        if (
            not self._has_exact_import_machinery_core()
            or type(seal) is not _ImportMachinerySeal
            or type(baseline) is not MappingProxyType
            or baseline is not self._path_importer_cache_baseline_identity
            or set(sys.path_importer_cache) != set(baseline)
            or any(
                not self._is_valid_importer_cache_entry(
                    key,
                    sys.path_importer_cache.get(key),
                    record,
                    seal,
                )
                for key, record in baseline.items()
            )
        ):
            _refuse("the frozen PathFinder/importer-cache boundary changed")

    def _refresh_path_importer_cache_baseline(
        self,
        permitted_paths: tuple[str, ...],
    ) -> None:
        seal = self._import_machinery_seal
        baseline = self._path_importer_cache_baseline
        if (
            not self._has_exact_import_machinery_core()
            or type(seal) is not _ImportMachinerySeal
            or type(baseline) is not MappingProxyType
            or baseline is not self._path_importer_cache_baseline_identity
            or any(type(path) is not str for path in permitted_paths)
        ):
            _refuse("the frozen PathFinder/importer-cache boundary changed")
        current = sys.path_importer_cache
        if not set(baseline).issubset(current) or any(
            not self._is_valid_importer_cache_entry(
                key,
                current.get(key),
                record,
                seal,
            )
            for key, record in baseline.items()
        ):
            _refuse("the frozen PathFinder/importer-cache boundary changed")
        try:
            permitted_keys = {os.getcwd() if path == "" else path for path in permitted_paths}
        except (OSError, TypeError, ValueError):
            _refuse("the dependency import search path is invalid")
        added_keys = set(current).difference(baseline)
        if not added_keys.issubset(permitted_keys):
            _refuse("the frozen PathFinder/importer-cache boundary changed")
        published = dict(baseline)
        for key in current:
            if key in published:
                continue
            published[key] = self._capture_importer_cache_entry(key, current[key], seal)
        refreshed: Mapping[str, _VerifiedImporterCacheEntry] = MappingProxyType(published)
        self._path_importer_cache_baseline = refreshed
        self._path_importer_cache_baseline_identity = refreshed

    def _has_exact_registry_shapes(self) -> bool:
        """Require exact containers and identity-bound append-only spec seals."""
        closure_open = (
            self._runtime_closure_state == _RUNTIME_CLOSURE_BOOTSTRAP_OPEN
            and self._runtime_closure_state_identity is _RUNTIME_CLOSURE_BOOTSTRAP_OPEN
            and self._runtime_closure_bindings is None
            and self._runtime_closure_bindings_identity is None
            and self._runtime_closure_module_seals is None
            and self._runtime_closure_module_seals_identity is None
            and self._runtime_closure_seal_sequence is None
            and self._runtime_closure_seal_sequence_identity is None
            and self._runtime_closure_sha256 is None
        )
        closure_bindings = self._runtime_closure_bindings
        closure_module_seals = self._runtime_closure_module_seals
        closure_seal_sequence = self._runtime_closure_seal_sequence
        closure_finalized = (
            self._runtime_closure_state == _RUNTIME_CLOSURE_FINALIZED
            and self._runtime_closure_state_identity is _RUNTIME_CLOSURE_FINALIZED
            and type(closure_bindings) is MappingProxyType
            and closure_bindings is self._runtime_closure_bindings_identity
            and type(closure_module_seals) is MappingProxyType
            and closure_module_seals is self._runtime_closure_module_seals_identity
            and type(closure_seal_sequence) is tuple
            and closure_seal_sequence is self._runtime_closure_seal_sequence_identity
            and self._runtime_closure_sha256 == EXPECTED_RUNTIME_CLOSURE_SHA256
            and len(closure_bindings) == EXPECTED_RUNTIME_CLOSURE_ENTRY_COUNT
            and len(closure_module_seals) == len(closure_seal_sequence)
            and all(type(name) is str for name in closure_bindings)
            and all(
                type(name) is str
                and type(record) is _VerifiedRuntimeModuleSeal
                and record.name == name
                and closure_bindings.get(name) is record.module
                for name, record in closure_module_seals.items()
            )
            and all(
                closure_module_seals.get(record.name) is record for record in closure_seal_sequence
            )
        )
        if (
            self._runtime_closure_token is not _RUNTIME_CLOSURE_FINALIZATION_TOKEN
            or self._runtime_closure_token is not self._runtime_closure_token_identity
            or not (closure_open or closure_finalized)
            or type(self._verified_extension_parents) is not dict
            or type(self._verified_extension_children) is not dict
            or type(self._verified_extension_objects) is not dict
            or type(self._verified_extension_globals) is not dict
            or type(self._verified_host_specs) is not dict
            or type(self._verified_namespace_specs) is not dict
            or type(self._verified_builtin_frozen) is not dict
            or type(self._verified_host_spec_seals) is not tuple
            or self._verified_host_spec_seals is not self._verified_host_spec_seals_identity
            or type(self._verified_namespace_spec_seals) is not tuple
            or self._verified_namespace_spec_seals
            is not self._verified_namespace_spec_seals_identity
            or type(self._verified_builtin_frozen_seals) is not tuple
            or self._verified_builtin_frozen_seals
            is not self._verified_builtin_frozen_seals_identity
            or self._builtin_frozen_registrar is not self._builtin_frozen_registrar_identity
            or getattr(self._builtin_frozen_registrar, "__self__", None) is not self
            or getattr(self._builtin_frozen_registrar, "__func__", None)
            is not ExactDependencyFinder._register_builtin_frozen_module
            or self._host_module_registrar is not self._host_module_registrar_identity
            or getattr(self._host_module_registrar, "__self__", None) is not self
            or getattr(self._host_module_registrar, "__func__", None)
            is not ExactDependencyFinder._register_host_module
        ):
            return False
        typed_registries: tuple[tuple[dict[str, object], type], ...] = (
            (
                cast(dict[str, object], self._verified_extension_parents),
                _VerifiedDependencyExtensionParent,
            ),
            (
                cast(dict[str, object], self._verified_extension_children),
                _VerifiedDependencyPseudoModule,
            ),
            (
                cast(dict[str, object], self._verified_extension_objects),
                _VerifiedDependencyPseudoObject,
            ),
            (
                cast(dict[str, object], self._verified_extension_globals),
                _VerifiedDependencyGlobalModule,
            ),
            (cast(dict[str, object], self._verified_host_specs), _VerifiedHostModuleSpec),
            (cast(dict[str, object], self._verified_namespace_specs), _VerifiedNamespaceSpec),
            (
                cast(dict[str, object], self._verified_builtin_frozen),
                _VerifiedBuiltinFrozenModule,
            ),
        )
        if any(
            type(name) is not str or type(record) is not record_type
            for registry, record_type in typed_registries
            for name, record in registry.items()
        ):
            return False
        return (
            len(self._verified_host_specs) == len(self._verified_host_spec_seals)
            and all(
                self._verified_host_specs.get(record.name) is record
                for record in self._verified_host_spec_seals
            )
            and len(self._verified_namespace_specs) == len(self._verified_namespace_spec_seals)
            and all(
                self._verified_namespace_specs.get(record.name) is record
                for record in self._verified_namespace_spec_seals
            )
            and len(self._verified_builtin_frozen) == len(self._verified_builtin_frozen_seals)
            and all(
                self._verified_builtin_frozen.get(record.name) is record
                for record in self._verified_builtin_frozen_seals
            )
        )

    @staticmethod
    def _is_within(path: Path, root: Path) -> bool:
        try:
            path.relative_to(root)
        except ValueError:
            return False
        return True

    def _trusted_host_origin(self, path: Path) -> bool:
        seal = self._import_machinery_seal
        if type(seal) is not _ImportMachinerySeal:
            _refuse("the trusted-host roots are unavailable")
        return any(self._is_within(path, root) for root in seal.trusted_host_roots)

    def activate(self, owner: ExactMrieSourceFinder) -> None:
        if (
            self._owner is not None
            or owner is None
            or self._activation_modules is not None
            or self._activation_modules_identity is not None
            or self._import_machinery_seal is not None
            or self._import_machinery_seal_identity is not None
            or self._path_importer_cache_baseline is not None
            or self._path_importer_cache_baseline_identity is not None
            or self._builtin_frozen_registrar is not self._builtin_frozen_registrar_identity
            or getattr(self._builtin_frozen_registrar, "__self__", None) is not self
            or getattr(self._builtin_frozen_registrar, "__func__", None)
            is not ExactDependencyFinder._register_builtin_frozen_module
            or self._host_module_registrar is not self._host_module_registrar_identity
            or getattr(self._host_module_registrar, "__self__", None) is not self
            or getattr(self._host_module_registrar, "__func__", None)
            is not ExactDependencyFinder._register_host_module
            or not self._has_exact_registry_shapes()
        ):
            _refuse("the dependency import guard cannot be rebound")
        machinery_seal = self._capture_import_machinery_seal()
        importer_cache_baseline = self._capture_path_importer_cache_baseline(machinery_seal)
        activation_modules = MappingProxyType(dict(_exact_sys_module_items()))
        (
            self._owner,
            self._expected_sys_path,
            self._activation_modules,
            self._activation_modules_identity,
            self._import_machinery_seal,
            self._import_machinery_seal_identity,
            self._path_importer_cache_baseline,
            self._path_importer_cache_baseline_identity,
        ) = (
            owner,
            tuple(sys.path),
            activation_modules,
            activation_modules,
            machinery_seal,
            machinery_seal,
            importer_cache_baseline,
            importer_cache_baseline,
        )
        self._validate_import_machinery_boundary()

    def _validate_search_path(self, value: object) -> None:
        if type(value) is not str:
            _refuse("a dependency import search path is invalid")
        path = Path(os.path.abspath(value))
        if self._is_within(path, self._venv_root):
            self._guard.validate_directory(path)
        elif not self._trusted_host_origin(path):
            _refuse("a dependency import search path is outside the frozen runtime")

    def _register_host_module(
        self,
        name: str,
        module: ModuleType,
        spec: importlib.machinery.ModuleSpec,
        loader: _VerifiedHostLoader,
        delegate: importlib.abc.Loader,
        origin: Path,
        module_name: str,
        package: str,
        lifecycle_token: object,
    ) -> _VerifiedHostModuleSpec:
        """Publish one host module only from its completed wrapper call frame."""
        self._validate_import_machinery_boundary()
        try:
            caller_frame = _GETFRAME(1)
        except (ValueError, RuntimeError):
            _refuse("a trusted-host module registration lacks its loader lifecycle")
        caller_locals = caller_frame.f_locals
        machinery_seal = self._import_machinery_seal
        namespace = vars(module) if type(module) is ModuleType else {}
        spec_state = loader._spec_state if type(loader) is _VerifiedHostLoader else None
        returned_none = (
            loader._created_module_returned_none if type(loader) is _VerifiedHostLoader else None
        )
        expected_module_name = (
            name if returned_none is True else getattr(loader, "_created_module_name", None)
        )
        file_present = "__file__" in namespace
        module_file = namespace.get("__file__")
        cached_present = "__cached__" in namespace
        module_cached = namespace.get("__cached__")
        path_present = "__path__" in namespace
        module_path = namespace.get("__path__")
        builtins_present = "__builtins__" in namespace
        module_builtins = namespace.get("__builtins__")
        delegate_namespace = (
            vars(delegate)
            if type(delegate)
            in getattr(
                machinery_seal,
                "path_loader_types",
                (),
            )
            else {}
        )
        if (
            type(machinery_seal) is not _ImportMachinerySeal
            or not self._has_exact_registry_shapes()
            or type(name) is not str
            or not name
            or type(cast(object, module)) is not ModuleType
            or type(spec) is not cast(Any, machinery_seal.machinery_bindings.get("ModuleSpec"))
            or type(loader) is not _VerifiedHostLoader
            or not loader._has_exact_construction_identity()
            or not loader._has_exact_loaded_binding(module)
            or caller_frame.f_code is not loader._wrapper_exec_code
            or caller_frame.f_globals is not loader._wrapper_exec_function.__globals__
            or caller_frame.f_builtins is not cast(Any, loader._wrapper_exec_function).__builtins__
            or type(caller_locals) is not dict
            or caller_locals.get("self") is not loader
            or caller_locals.get("module") is not module
            or caller_locals.get("lifecycle_token") is not lifecycle_token
            or caller_locals.get("delegate_completed") is not True
            or spec is not loader._spec
            or spec is not loader._spec_identity
            or cast(Any, spec).loader is not loader
            or type(spec.name) is not str
            or spec.name != name
            or type(spec.origin) is not str
            or spec.origin is not loader._spec_origin
            or type(origin) is not type(EXPECTED_ROOT)
            or origin is not loader._origin
            or not self._trusted_host_origin(origin)
            or not self._same_path(spec.origin, origin)
            or delegate is not loader._delegate
            or type(delegate) not in machinery_seal.path_loader_types
            or type(delegate_namespace) is not dict
            or type(loader._delegate_namespace) is not MappingProxyType
            or loader._delegate_namespace is not loader._delegate_namespace_identity
            or set(delegate_namespace) != set(loader._delegate_namespace)
            or any(
                delegate_namespace.get(key) is not value
                for key, value in loader._delegate_namespace.items()
            )
            or type(module_name) is not str
            or type(expected_module_name) is not str
            or module_name != expected_module_name
            or namespace.get("__name__") is not module_name
            or type(package) is not str
            or package != spec.parent
            or namespace.get("__package__") is not package
            or namespace.get("__spec__") is not spec
            or namespace.get("__loader__") is not loader
            or sys.modules.get(name) is not module
            or getattr(spec, "_initializing", None) is not True
            or spec_state is not loader._spec_state_identity
            or type(spec_state) is not _VerifiedIntrinsicSpecState
            or not _has_exact_intrinsic_spec_state(spec, spec_state)
            or lifecycle_token is not loader._delegate_exec_token
            or loader._delegate_exec_state is not lifecycle_token
            or loader._delegate_exec_module is not module
            or type(returned_none) is not bool
            or returned_none is not loader._created_module_returned_none_identity
            or loader._created_module is not loader._created_module_identity
            or (
                not returned_none
                and (
                    loader._created_module is not module
                    or loader._created_module_name is not loader._created_module_name_identity
                )
            )
            or (returned_none and loader._created_module is not None)
            or file_present is not loader._spec_has_location
            or (
                file_present
                and (
                    module_file is not loader._spec_origin
                    or not self._same_path(module_file, origin)
                )
            )
            or cached_present is not (loader._spec_cached is not None)
            or (cached_present and module_cached is not loader._spec_cached)
            or (spec_state.locations is None and path_present)
            or (
                spec_state.locations is not None
                and (
                    not path_present
                    or module_path is not spec_state.locations
                    or type(module_path) is not tuple
                )
            )
            or name in self._verified_host_specs
            or loader._registration_record is not None
            or loader._registration_record_identity is not None
            or loader._load_finalized
        ):
            _refuse("a trusted-host module registration is invalid")
        record = _VerifiedHostModuleSpec(
            name=name,
            module=module,
            spec=spec,
            loader=loader,
            construction_identity=loader._construction_identity,
            delegate=delegate,
            loader_namespace=loader._delegate_namespace,
            origin=origin,
            locations=(
                None
                if spec_state.locations is None
                else cast(tuple[str, ...], spec_state.locations)
            ),
            spec_state=spec_state,
            created_module=loader._created_module,
            created_module_returned_none=returned_none,
            module_name=module_name,
            package=package,
            file_present=file_present,
            module_file=_capture_exact_value_state(module_file),
            cached_present=cached_present,
            module_cached=_capture_exact_value_state(module_cached),
            path_present=path_present,
            module_path=_capture_exact_value_state(module_path),
            builtins_present=builtins_present,
            module_builtins=module_builtins,
            module_namespace=MappingProxyType(dict(namespace)),
            module_callables=tuple(
                _capture_callable_state(value)
                for value in namespace.values()
                if type(value) is FunctionType
            ),
            lifecycle_token=lifecycle_token,
        )
        published = dict(self._verified_host_specs)
        published[name] = record
        seals = (*self._verified_host_spec_seals, record)
        (
            self._verified_host_specs,
            self._verified_host_spec_seals,
            self._verified_host_spec_seals_identity,
        ) = (published, seals, seals)
        loader._registration_record = record
        loader._registration_record_identity = record
        loader._delegate_exec_state = record
        loader._load_finalized = True
        return record

    def _register_builtin_frozen_module(
        self,
        name: str,
        module: ModuleType,
        spec: importlib.machinery.ModuleSpec,
        loader: _VerifiedBuiltinFrozenLoader,
        delegate: type,
        origin: str,
        module_name: str,
        package: str,
        lifecycle_token: object,
    ) -> _VerifiedBuiltinFrozenModule:
        self._validate_import_machinery_boundary()
        try:
            caller_frame = _GETFRAME(1)
        except (ValueError, RuntimeError):
            _refuse("a built-in/frozen module registration lacks its loader lifecycle")
        caller_locals = caller_frame.f_locals
        machinery_seal = self._import_machinery_seal
        if type(machinery_seal) is not _ImportMachinerySeal:
            _refuse("a built-in/frozen module registration lost its machinery seal")
        expected_delegate = machinery_seal.machinery_bindings.get(
            "BuiltinImporter" if origin == "built-in" else "FrozenImporter"
        )
        expected_spec_type = machinery_seal.machinery_bindings.get("ModuleSpec")
        namespace = vars(module) if type(module) is ModuleType else {}
        file_present = "__file__" in namespace
        module_file = namespace.get("__file__")
        path_present = "__path__" in namespace
        module_path = namespace.get("__path__")
        spec_state = loader._spec_state if type(loader) is _VerifiedBuiltinFrozenLoader else None
        returned_none = (
            loader._created_module_returned_none
            if type(loader) is _VerifiedBuiltinFrozenLoader
            else None
        )
        if (
            not self._has_exact_registry_shapes()
            or type(name) is not str
            or not name
            or type(cast(object, module)) is not ModuleType
            or type(spec) is not cast(Any, expected_spec_type)
            or type(loader) is not _VerifiedBuiltinFrozenLoader
            or not loader._has_exact_construction_identity()
            or caller_frame.f_code is not loader._exec_code
            or caller_frame.f_globals is not loader._exec_function.__globals__
            or caller_frame.f_builtins is not cast(Any, loader._exec_function).__builtins__
            or type(caller_locals) is not dict
            or caller_locals.get("self") is not loader
            or caller_locals.get("module") is not module
            or caller_locals.get("lifecycle_token") is not lifecycle_token
            or caller_locals.get("delegate_completed") is not True
            or spec is not loader._spec
            or cast(Any, spec).loader is not loader
            or type(spec.name) is not str
            or spec.name != name
            or type(origin) is not str
            or origin not in {"built-in", "frozen"}
            or type(spec.origin) is not str
            or spec.origin != origin
            or delegate is not expected_delegate
            or loader._delegate is not delegate
            or type(module_name) is not str
            or module_name != name
            or namespace.get("__name__") is not module_name
            or type(package) is not str
            or package != spec.parent
            or namespace.get("__package__") is not package
            or namespace.get("__spec__") is not spec
            or namespace.get("__loader__") is not loader
            or sys.modules.get(name) is not module
            or getattr(spec, "_initializing", None) is not True
            or spec_state is not loader._spec_state_identity
            or type(spec_state) is not _VerifiedIntrinsicSpecState
            or not _has_exact_intrinsic_spec_state(spec, spec_state)
            or lifecycle_token is not loader._delegate_exec_token
            or loader._delegate_exec_state is not lifecycle_token
            or loader._delegate_exec_module is not module
            or type(returned_none) is not bool
            or returned_none is not loader._created_module_returned_none_identity
            or (
                not returned_none
                and (
                    loader._created_module is not module
                    or loader._created_module_identity is not module
                )
            )
            or (returned_none and loader._created_module is not None)
            or (spec_state.locations is None and path_present)
            or (
                spec_state.locations is not None
                and (
                    not path_present
                    or module_path is not spec_state.locations
                    or type(module_path) is not tuple
                )
            )
            or name in self._verified_builtin_frozen
            or loader._registration_record is not None
            or loader._registration_record_identity is not None
            or loader._load_finalized
        ):
            _refuse("a built-in/frozen module registration is invalid")
        record = _VerifiedBuiltinFrozenModule(
            name=name,
            module=module,
            spec=spec,
            loader=loader,
            delegate=delegate,
            origin=origin,
            module_name=module_name,
            package=package,
            spec_state=spec_state,
            file_present=file_present,
            module_file=_capture_exact_value_state(module_file),
            path_present=path_present,
            module_path=_capture_exact_value_state(module_path),
            module_namespace=MappingProxyType(dict(namespace)),
            module_callables=tuple(
                _capture_callable_state(value)
                for value in namespace.values()
                if type(value) is FunctionType
            ),
            lifecycle_token=lifecycle_token,
        )
        published = dict(self._verified_builtin_frozen)
        published[name] = record
        seals = (*self._verified_builtin_frozen_seals, record)
        (
            self._verified_builtin_frozen,
            self._verified_builtin_frozen_seals,
            self._verified_builtin_frozen_seals_identity,
        ) = (published, seals, seals)
        loader._registration_record = record
        loader._registration_record_identity = record
        loader._delegate_exec_state = record
        loader._load_finalized = True
        return record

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
    ) -> _VerifiedExtensionRegistrationSeal:
        """Bind native-created direct children only after exact parent execution."""
        module_items = _exact_sys_module_items()
        if not self._has_exact_registry_shapes() or any(type(name) is not str for name in baseline):
            _set_live_dependency_failure_detail(
                module_name=parent_name,
                relative_path=attestation[1],
            )
            _refuse("the frozen extension baseline contains an invalid module key")
        parent_namespace = vars(parent)
        parent_module_name = parent_namespace.get("__name__")
        parent_spec_value = parent_namespace.get("__spec__")
        parent_loader_value = getattr(parent_spec_value, "loader", None)
        parent_module_loader = parent_namespace.get("__loader__")
        parent_package = parent_namespace.get("__package__")
        parent_spec_origin = getattr(parent_spec_value, "origin", None)
        expected_attestation = self._guard.exact_file_attestation(origin)
        if (
            type(parent_spec_value) is not importlib.machinery.ModuleSpec
            or type(parent_loader_value) is not _VerifiedDependencyLoader
        ):
            _set_live_dependency_failure_detail(
                module_name=parent_name,
                relative_path=expected_attestation[1],
            )
            _refuse("a frozen extension parent lacks exact runtime attestation")
        parent_spec = parent_spec_value
        parent_loader = parent_loader_value
        global_baseline = parent_loader._extension_global_baseline
        registrar = getattr(parent_loader, "_register_pseudo_modules", None)
        if (
            type(parent_name) is not str
            or not parent_name
            or type(parent) is not ModuleType
            or not origin.name.casefold().endswith(_IMPORTABLE_EXTENSION_SUFFIXES)
            or attestation != expected_attestation
            or type(parent_module_name) is not str
            or not self._same_path(parent_namespace.get("__file__", ""), origin)
            or type(parent_spec.name) is not str
            or parent_spec.name != parent_name
            or type(parent_spec_origin) is not str
            or not self._same_path(parent_spec_origin, origin)
            or not parent_loader._has_exact_construction_identity()
            or type(parent_loader._extension_created_module_returned_none) is not bool
            or (
                parent_loader._extension_created_module_returned_none
                and parent_module_name != parent_name
            )
            or (
                not parent_loader._extension_created_module_returned_none
                and parent_module_name != parent_loader._extension_created_module_name
            )
            or parent_module_loader is not parent_loader
            or type(parent_package) is not str
            or parent_loader._fullname != parent_name
            or parent_loader._origin != origin
            or parent_loader._guard is not self._guard
            or parent_loader._is_native_extension is not True
            or type(parent_loader._delegate) is not importlib.machinery.ExtensionFileLoader
            or type(parent_loader._delegate.name) is not str
            or parent_loader._delegate.name != parent_name
            or type(parent_loader._delegate.path) is not str
            or not self._same_path(parent_loader._delegate.path, origin)
            or getattr(registrar, "__self__", None) is not self
            or getattr(registrar, "__func__", None)
            is not ExactDependencyFinder._register_extension_pseudo_modules
            or parent_loader.mrie_dependency_runtime_attestation != attestation
            or parent_loader._extension_spec is not parent_spec
            or type(parent_loader._extension_descendant_baseline) is not dict
            or type(global_baseline) is not MappingProxyType
            or global_baseline is not parent_loader._extension_global_baseline_identity
            or parent_name in global_baseline
            or dict(baseline) != parent_loader._extension_descendant_baseline
            or bool(parent_loader._extension_descendant_baseline)
            or parent_loader._extension_load_finalized is not False
            or (
                parent_loader._extension_created_module_returned_none
                and parent_loader._created_extension_module is not None
            )
            or (
                not parent_loader._extension_created_module_returned_none
                and parent_loader._created_extension_module is not parent
            )
            or sys.modules.get(parent_name) is not parent
            or parent_name in self._verified_extension_parents
            or any(
                parent_name.startswith(existing_name + ".")
                or existing_name.startswith(parent_name + ".")
                for existing_name in self._verified_extension_parents
            )
        ):
            _set_live_dependency_failure_detail(
                module_name=parent_name,
                relative_path=expected_attestation[1],
            )
            _refuse("a frozen extension parent lacks exact runtime attestation")

        prefix = parent_name + "."
        new_children: dict[str, _VerifiedDependencyPseudoModule] = {}
        new_objects: dict[str, _VerifiedDependencyPseudoObject] = {}
        new_descendants: dict[str, object] = {}
        new_global_modules: dict[str, _VerifiedDependencyGlobalModule] = {}
        independently_verified_names: set[str] = set()
        for name, candidate in module_items:
            if not name.startswith(prefix):
                continue
            child_name = name[len(prefix) :]
            if name in baseline:
                _set_live_dependency_failure_detail(
                    module_name=name,
                    relative_path=attestation[1],
                )
                _refuse("a native dependency child was not created by its parent")
            if type(candidate) is not ModuleType:
                provider = self._exact_cffi_lib_type_provider()
                if provider is None:
                    _set_live_dependency_failure_detail(
                        module_name=name,
                        relative_path=attestation[1],
                    )
                    _refuse("a native dependency child has an invalid object binding")
                provider_module, value_type, provider_record = provider
                if (
                    parent_name != "curl_cffi._wrapper"
                    or name != "curl_cffi._wrapper.lib"
                    or child_name != "lib"
                    or attestation[1] != _CFFI_WRAPPER_RELATIVE_PATH
                    or type(candidate) is not value_type
                    or type(value_type) is not type
                    or type(value_type.__module__) is not str
                    or value_type.__module__ != "_cffi_backend"
                    or type(value_type.__name__) is not str
                    or value_type.__name__ != "Lib"
                    or type(value_type.__qualname__) is not str
                    or value_type.__qualname__ != "Lib"
                    or type(getattr(candidate, "__name__", None)) is not str
                    or getattr(candidate, "__name__", None) != name
                    or getattr(candidate, "__spec__", object()) is not None
                    or getattr(candidate, "__loader__", object()) is not None
                    or hasattr(candidate, "__file__")
                    or hasattr(candidate, "__package__")
                    or parent_namespace.get(child_name) is not candidate
                    or name in self._verified_extension_objects
                    or name in new_objects
                    or name in self._verified_extension_children
                    or name in new_children
                    or name in new_descendants
                    or any(
                        name in record.descendants
                        for record in self._verified_extension_parents.values()
                    )
                ):
                    _set_live_dependency_failure_detail(
                        module_name=name,
                        relative_path=attestation[1],
                    )
                    _refuse("a native dependency child has an invalid object binding")
                new_objects[name] = _VerifiedDependencyPseudoObject(
                    name=name,
                    parent_name=parent_name,
                    child_name=child_name,
                    value=candidate,
                    value_type=value_type,
                    parent=parent,
                    origin=origin,
                    attestation=attestation,
                    type_provider_name="_cffi_backend",
                    type_provider=provider_module,
                    type_provider_record=provider_record,
                )
                new_descendants[name] = candidate
                continue
            candidate_module = candidate
            namespace = vars(candidate_module)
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
                        and type(child_spec.name) is str
                        and child_spec.name == name
                        and type(namespace.get("__name__")) is str
                        and namespace.get("__name__") == name
                        and sys.modules.get(name) is candidate_module
                        and not child_loader._is_native_extension
                    )
            if normally_attested:
                _set_live_dependency_failure_detail(
                    module_name=name,
                    relative_path=attestation[1],
                )
                _refuse("a native dependency created an unsupported ordinary module")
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
                or type(namespace.get("__name__")) is not str
                or namespace.get("__name__") != name
                or parent_namespace.get(child_name) is not candidate
                or name in self._verified_extension_children
                or name in new_children
                or name in new_descendants
                or any(
                    name in record.descendants
                    for record in self._verified_extension_parents.values()
                )
            ):
                _set_live_dependency_failure_detail(
                    module_name=name,
                    relative_path=attestation[1],
                )
                _refuse("a native dependency child lacks exact parent binding")
            new_children[name] = _VerifiedDependencyPseudoModule(
                name=name,
                parent_name=parent_name,
                child_name=child_name,
                module=candidate_module,
                parent=parent,
                origin=origin,
                attestation=attestation,
            )
            new_descendants[name] = candidate_module
        for name, candidate in module_items:
            if name in global_baseline or name == parent_name or name.startswith(prefix):
                continue
            if self._is_valid_independent_native_delta(name, candidate):
                independently_verified_names.add(name)
                continue
            namespace = vars(candidate) if type(candidate) is ModuleType else {}
            if (
                name not in _CYTHON_RUNTIME_MARKER_NAMES
                or type(candidate) is not ModuleType
                or type(namespace.get("__name__")) is not str
                or namespace.get("__name__") != name
                or "__file__" in namespace
                or namespace.get("__spec__") is not None
                or namespace.get("__loader__") is not None
                or namespace.get("__package__") is not None
                or name in self._verified_extension_globals
                or name in new_global_modules
            ):
                _set_live_dependency_failure_detail(
                    module_name=name,
                    relative_path=attestation[1],
                )
                _refuse(f"a native dependency changed an unrelated module binding: {name}")
            new_global_modules[name] = _VerifiedDependencyGlobalModule(
                name=name,
                module=candidate,
                creator_name=parent_name,
                creator=parent,
                origin=origin,
                attestation=attestation,
            )
        baseline_record = parent_loader._extension_descendant_baseline
        if type(baseline_record) is not dict:
            _refuse("a frozen extension loader lost its descendant baseline")
        if parent_name == "curl_cffi._wrapper" and (
            set(new_descendants) != {"curl_cffi._wrapper.lib"}
            or set(new_objects) != {"curl_cffi._wrapper.lib"}
            or bool(new_children)
        ):
            _set_live_dependency_failure_detail(
                module_name=parent_name,
                relative_path=attestation[1],
            )
            _refuse("the CFFI wrapper native namespace has an invalid exact shape")
        current_modules = dict(module_items)
        allowed_new_names = {
            parent_name,
            *new_descendants,
            *new_global_modules,
            *independently_verified_names,
        }
        expected_names = set(global_baseline) | allowed_new_names
        changed_names = (
            (set(current_modules) ^ expected_names)
            | {
                module_name
                for module_name, baseline_candidate in global_baseline.items()
                if current_modules.get(module_name) is not baseline_candidate
            }
            | {
                module_name
                for module_name, descendant in new_descendants.items()
                if current_modules.get(module_name) is not descendant
            }
        )
        if current_modules.get(parent_name) is not parent:
            changed_names.add(parent_name)
        if changed_names:
            changed_name = sorted(changed_names)[0]
            _set_live_dependency_failure_detail(
                module_name=changed_name,
                relative_path=attestation[1],
            )
            _refuse(f"a native dependency changed an unrelated module binding: {changed_name}")
        native_exports: dict[str, object] = {}
        if parent_name == "_cffi_backend":
            lib_type = parent_namespace.get("Lib")
            if (
                attestation[1] != _CFFI_BACKEND_RELATIVE_PATH
                or type(lib_type) is not type
                or type(lib_type.__module__) is not str
                or lib_type.__module__ != parent_name
                or type(lib_type.__name__) is not str
                or lib_type.__name__ != "Lib"
                or type(lib_type.__qualname__) is not str
                or lib_type.__qualname__ != "Lib"
            ):
                _set_live_dependency_failure_detail(
                    module_name=parent_name,
                    relative_path=attestation[1],
                )
                _refuse("the CFFI native type owner lacks its exact Lib export")
            native_exports["Lib"] = lib_type
        native_exports_record = MappingProxyType(dict(native_exports))
        descendants_record = MappingProxyType(dict(new_descendants))
        pseudo_modules_record = MappingProxyType(dict(new_children))
        pseudo_objects_record = MappingProxyType(dict(new_objects))
        global_modules_record = MappingProxyType(dict(new_global_modules))
        parent_record = _VerifiedDependencyExtensionParent(
            name=parent_name,
            module=parent,
            origin=origin,
            attestation=attestation,
            spec=parent_spec,
            loader=parent_loader,
            construction_identity=parent_loader._construction_identity,
            delegate=parent_loader._delegate,
            package=parent_package,
            baseline=baseline_record,
            created_module=parent_loader._created_extension_module,
            created_module_returned_none=parent_loader._extension_created_module_returned_none,
            module_name=parent_module_name,
            global_baseline=global_baseline,
            native_exports=native_exports_record,
            descendants=descendants_record,
            global_modules=global_modules_record,
        )
        registration_seal = _VerifiedExtensionRegistrationSeal(
            parent_record=parent_record,
            global_baseline=global_baseline,
            descendants=descendants_record,
            pseudo_modules=pseudo_modules_record,
            pseudo_objects=pseudo_objects_record,
            global_modules=global_modules_record,
            native_exports=native_exports_record,
        )
        published_parents = dict(self._verified_extension_parents)
        published_children = dict(self._verified_extension_children)
        published_objects = dict(self._verified_extension_objects)
        published_globals = dict(self._verified_extension_globals)
        published_parents[parent_name] = parent_record
        published_children.update(new_children)
        published_objects.update(new_objects)
        published_globals.update(new_global_modules)
        (
            self._verified_extension_parents,
            self._verified_extension_children,
            self._verified_extension_objects,
            self._verified_extension_globals,
        ) = (published_parents, published_children, published_objects, published_globals)
        return registration_seal

    def _exact_cffi_lib_type_provider(
        self,
    ) -> tuple[ModuleType, type, _VerifiedDependencyExtensionParent] | None:
        """Return the one attested native owner/type allowed to create a pseudo-object."""
        provider_name = "_cffi_backend"
        provider_record = self._verified_extension_parents.get(provider_name)
        if provider_record is None or provider_record.attestation[1] != _CFFI_BACKEND_RELATIVE_PATH:
            return None
        expected = self._guard.exact_file_attestation(provider_record.origin)
        if not self._is_valid_extension_parent(provider_name, provider_record, expected):
            return None
        provider = provider_record.module
        value_type_value = provider_record.native_exports.get("Lib")
        if type(value_type_value) is not type:
            return None
        value_type = value_type_value
        if (
            vars(provider).get("Lib") is not value_type
            or type(value_type.__module__) is not str
            or value_type.__module__ != provider_name
            or type(value_type.__name__) is not str
            or value_type.__name__ != "Lib"
            or type(value_type.__qualname__) is not str
            or value_type.__qualname__ != "Lib"
        ):
            return None
        return provider, value_type, provider_record

    def _is_valid_extension_parent(
        self,
        name: str,
        record: _VerifiedDependencyExtensionParent,
        expected: tuple[str, str, int, str],
    ) -> bool:
        parent = sys.modules.get(name)
        if type(parent) is not ModuleType or parent is not record.module:
            return False
        namespace = vars(parent)
        spec = namespace.get("__spec__")
        loader = namespace.get("__loader__")
        registrar = getattr(record.loader, "_register_pseudo_modules", None)
        registration_seal = record.loader._extension_registration_seal
        created = record.loader._created_extension_module
        created_returned_none = record.loader._extension_created_module_returned_none
        return (
            type(record) is _VerifiedDependencyExtensionParent
            and type(registration_seal) is _VerifiedExtensionRegistrationSeal
            and registration_seal is record.loader._extension_registration_seal_identity
            and registration_seal.parent_record is record
            and registration_seal.global_baseline is record.global_baseline
            and registration_seal.descendants is record.descendants
            and registration_seal.global_modules is record.global_modules
            and registration_seal.native_exports is record.native_exports
            and type(registration_seal.global_baseline) is MappingProxyType
            and type(registration_seal.descendants) is MappingProxyType
            and type(registration_seal.pseudo_modules) is MappingProxyType
            and type(registration_seal.pseudo_objects) is MappingProxyType
            and type(registration_seal.global_modules) is MappingProxyType
            and type(registration_seal.native_exports) is MappingProxyType
            and set(registration_seal.descendants)
            == set(registration_seal.pseudo_modules) | set(registration_seal.pseudo_objects)
            and not (set(registration_seal.pseudo_modules) & set(registration_seal.pseudo_objects))
            and all(
                registration_seal.descendants.get(child_name) is child_record.module
                and self._verified_extension_children.get(child_name) is child_record
                for child_name, child_record in registration_seal.pseudo_modules.items()
            )
            and all(
                registration_seal.descendants.get(object_name) is object_record.value
                and self._verified_extension_objects.get(object_name) is object_record
                for object_name, object_record in registration_seal.pseudo_objects.items()
            )
            and all(
                global_record.creator is record.module
                and global_record.creator_name == name
                and self._verified_extension_globals.get(global_name) is global_record
                for global_name, global_record in registration_seal.global_modules.items()
            )
            and self._verified_extension_parents.get(name) is record
            and type(name) is str
            and name == record.name
            and record.attestation == expected
            and self._guard.exact_file_attestation(record.origin) == expected
            and type(record.module_name) is str
            and type(namespace.get("__name__")) is str
            and namespace.get("__name__") == record.module_name
            and type(namespace.get("__file__")) is str
            and self._same_path(namespace.get("__file__", ""), record.origin)
            and spec is record.spec
            and type(spec) is importlib.machinery.ModuleSpec
            and type(spec.name) is str
            and spec.name == name
            and type(spec.origin) is str
            and self._same_path(spec.origin, record.origin)
            and cast(Any, spec).loader is record.loader
            and loader is record.loader
            and type(namespace.get("__package__")) is str
            and namespace.get("__package__") == record.package
            and record.loader._construction_identity is record.construction_identity
            and record.loader._has_exact_construction_identity()
            and record.loader._fullname == name
            and record.loader._origin == record.origin
            and record.loader._guard is self._guard
            and record.loader._is_native_extension
            and record.loader._extension_spec is record.spec
            and record.loader._extension_spec_identity is record.spec
            and record.loader._extension_descendant_baseline is record.baseline
            and record.loader._extension_descendant_baseline_identity is record.baseline
            and record.loader._extension_global_baseline is record.global_baseline
            and record.loader._extension_global_baseline_identity is record.global_baseline
            and not record.baseline
            and record.loader._extension_load_finalized is True
            and type(created_returned_none) is bool
            and type(record.created_module_returned_none) is bool
            and created_returned_none is record.created_module_returned_none
            and record.loader._extension_created_module_returned_none_identity
            is record.created_module_returned_none
            and (
                (
                    record.created_module_returned_none
                    and record.module_name == name
                    and record.loader._extension_created_module_name is None
                    and record.loader._extension_created_module_name_identity is None
                )
                or (
                    not record.created_module_returned_none
                    and record.loader._extension_created_module_name is record.module_name
                    and record.loader._extension_created_module_name_identity is record.module_name
                )
            )
            and record.loader._created_extension_module_identity is record.created_module
            and (
                (created_returned_none and created is None and record.created_module is None)
                or (
                    not created_returned_none
                    and created is parent
                    and record.created_module is parent
                )
            )
            and record.loader._delegate is record.delegate
            and type(record.delegate) is importlib.machinery.ExtensionFileLoader
            and type(record.delegate.name) is str
            and record.delegate.name == name
            and type(record.delegate.path) is str
            and self._same_path(record.delegate.path, record.origin)
            and getattr(registrar, "__self__", None) is self
            and getattr(registrar, "__func__", None)
            is ExactDependencyFinder._register_extension_pseudo_modules
            and record.loader.mrie_dependency_runtime_attestation == expected
            and namespace.get("__mrie_dependency_runtime_attestation__") == expected
            and self._has_valid_native_exports(name, record)
        )

    @staticmethod
    def _has_valid_native_exports(
        name: str,
        record: _VerifiedDependencyExtensionParent,
    ) -> bool:
        exports = record.native_exports
        if type(exports) is not MappingProxyType:
            return False
        if name != "_cffi_backend":
            return not exports
        lib_type_value = exports.get("Lib")
        if type(lib_type_value) is not type:
            return False
        lib_type = lib_type_value
        return (
            record.attestation[1] == _CFFI_BACKEND_RELATIVE_PATH
            and set(exports) == {"Lib"}
            and vars(record.module).get("Lib") is lib_type
            and type(lib_type.__module__) is str
            and lib_type.__module__ == name
            and type(lib_type.__name__) is str
            and lib_type.__name__ == "Lib"
            and type(lib_type.__qualname__) is str
            and lib_type.__qualname__ == "Lib"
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
        parent_record = self._verified_extension_parents.get(record.parent_name)
        if (
            parent_record is None
            or parent_record.module is not record.parent
            or not self._is_valid_extension_parent(
                record.parent_name,
                parent_record,
                expected,
            )
        ):
            return False
        parent_namespace = vars(record.parent)
        namespace = vars(candidate)
        current_attestation = self._guard.exact_file_attestation(record.origin)
        registration_seal = parent_record.loader._extension_registration_seal
        return (
            current_attestation == expected
            and type(record) is _VerifiedDependencyPseudoModule
            and type(registration_seal) is _VerifiedExtensionRegistrationSeal
            and registration_seal.pseudo_modules.get(name) is record
            and registration_seal.descendants.get(name) is candidate
            and self._verified_extension_children.get(name) is record
            and type(name) is str
            and type(record.name) is str
            and type(record.parent_name) is str
            and type(record.child_name) is str
            and name == record.name == f"{record.parent_name}.{record.child_name}"
            and sys.modules.get(name) is candidate
            and record.child_name.isascii()
            and record.child_name.isidentifier()
            and type(namespace.get("__name__")) is str
            and namespace.get("__name__") == name
            and type(namespace.get("__file__")) is str
            and self._same_path(namespace.get("__file__", ""), record.origin)
            and namespace.get("__spec__") is None
            and namespace.get("__loader__") is None
            and namespace.get("__package__") is None
            and parent_namespace.get(record.child_name) is candidate
        )

    def _is_valid_extension_pseudo_object(
        self,
        name: str,
        candidate: object,
        expected: tuple[str, str, int, str],
    ) -> bool:
        record = self._verified_extension_objects.get(name)
        if (
            type(record) is not _VerifiedDependencyPseudoObject
            or record.value is not candidate
            or record.attestation != expected
            or name != "curl_cffi._wrapper.lib"
            or record.name != name
            or record.parent_name != "curl_cffi._wrapper"
            or record.child_name != "lib"
            or record.type_provider_name != "_cffi_backend"
            or record.attestation[1] != _CFFI_WRAPPER_RELATIVE_PATH
        ):
            return False
        parent_record = self._verified_extension_parents.get(record.parent_name)
        provider_record = self._verified_extension_parents.get(record.type_provider_name)
        if parent_record is None or provider_record is None:
            return False
        parent_seal = parent_record.loader._extension_registration_seal
        provider_seal = provider_record.loader._extension_registration_seal
        if provider_record.attestation[1] != _CFFI_BACKEND_RELATIVE_PATH:
            return False
        provider_expected = self._guard.exact_file_attestation(provider_record.origin)
        if (
            parent_record.module is not record.parent
            or provider_record.module is not record.type_provider
            or provider_record is not record.type_provider_record
            or type(parent_seal) is not _VerifiedExtensionRegistrationSeal
            or type(provider_seal) is not _VerifiedExtensionRegistrationSeal
            or parent_seal.pseudo_objects.get(name) is not record
            or parent_seal.descendants.get(name) is not candidate
            or provider_seal.parent_record is not record.type_provider_record
            or provider_seal.native_exports.get("Lib") is not record.value_type
            or self._verified_extension_objects.get(name) is not record
            or not self._is_valid_extension_parent(
                record.parent_name,
                parent_record,
                expected,
            )
            or not self._is_valid_extension_parent(
                record.type_provider_name,
                provider_record,
                provider_expected,
            )
        ):
            return False
        value_type = vars(record.type_provider).get("Lib")
        return (
            sys.modules.get(name) is candidate
            and vars(record.parent).get(record.child_name) is candidate
            and value_type is record.value_type
            and type(value_type) is type
            and type(candidate) is value_type
            and type(value_type.__module__) is str
            and value_type.__module__ == record.type_provider_name
            and type(value_type.__name__) is str
            and value_type.__name__ == "Lib"
            and type(value_type.__qualname__) is str
            and value_type.__qualname__ == "Lib"
            and type(getattr(candidate, "__name__", None)) is str
            and getattr(candidate, "__name__", None) == name
            and getattr(candidate, "__spec__", object()) is None
            and getattr(candidate, "__loader__", object()) is None
            and not hasattr(candidate, "__file__")
            and not hasattr(candidate, "__package__")
        )

    def _is_valid_extension_global_module(
        self,
        name: str,
        candidate: ModuleType,
    ) -> bool:
        record = self._verified_extension_globals.get(name)
        if (
            type(record) is not _VerifiedDependencyGlobalModule
            or record.module is not candidate
            or name not in _CYTHON_RUNTIME_MARKER_NAMES
            or record.name != name
        ):
            return False
        parent_record = self._verified_extension_parents.get(record.creator_name)
        if parent_record is None:
            return False
        expected = self._guard.exact_file_attestation(parent_record.origin)
        registration_seal = parent_record.loader._extension_registration_seal
        namespace = vars(candidate)
        return (
            type(name) is str
            and type(registration_seal) is _VerifiedExtensionRegistrationSeal
            and registration_seal.global_modules.get(name) is record
            and parent_record.module is record.creator
            and record.origin == parent_record.origin
            and record.attestation == expected
            and self._is_valid_extension_parent(record.creator_name, parent_record, expected)
            and sys.modules.get(name) is candidate
            and type(namespace.get("__name__")) is str
            and namespace.get("__name__") == name
            and "__file__" not in namespace
            and namespace.get("__spec__") is None
            and namespace.get("__loader__") is None
            and namespace.get("__package__") is None
        )

    @staticmethod
    def _has_exact_loaded_module_lifecycle(
        loader: _VerifiedDependencyLoader | _VerifiedMemorySourceLoader,
        module: ModuleType,
    ) -> bool:
        return (
            loader._loaded_module is module
            and loader._loaded_module is loader._loaded_module_identity
            and type(loader._loaded_namespace) is MappingProxyType
            and loader._loaded_namespace is loader._loaded_namespace_identity
            and type(loader._loaded_callables) is tuple
        )

    def _has_exact_module_execution_state(
        self,
        name: str,
        module: ModuleType,
        initial_namespace: Mapping[str, object] | None,
        initial_callables: tuple[_VerifiedCallableState, ...] | None,
    ) -> bool:
        final_seals = self._runtime_closure_module_seals
        if final_seals is None:
            return (
                self._runtime_closure_state == _RUNTIME_CLOSURE_BOOTSTRAP_OPEN
                and type(initial_namespace) is MappingProxyType
                and _has_exact_module_namespace_growth(
                    name,
                    vars(module),
                    initial_namespace,
                )
                and type(initial_callables) is tuple
                and all(
                    type(state) is _VerifiedCallableState and _has_exact_callable_state(state)
                    for state in initial_callables
                )
            )
        if (
            self._runtime_closure_state != _RUNTIME_CLOSURE_FINALIZED
            or type(final_seals) is not MappingProxyType
            or final_seals is not self._runtime_closure_module_seals_identity
        ):
            return False
        final_seal = final_seals.get(name)
        return type(final_seal) is _VerifiedRuntimeModuleSeal and (
            _has_exact_runtime_module_seal(name, module, final_seal)
        )

    def _is_valid_normal_dependency_module(
        self,
        candidate: object,
        *,
        check_execution_state: bool = True,
    ) -> bool:
        if type(candidate) is not ModuleType:
            return False
        namespace = vars(candidate)
        module_file = namespace.get("__file__")
        if type(module_file) is not str:
            return False
        module_path = Path(os.path.abspath(module_file))
        if not self._is_within(module_path, self._venv_root):
            return False
        expected = self._guard.exact_file_attestation(module_path)
        spec_value = namespace.get("__spec__")
        loader = namespace.get("__loader__")
        machinery_seal = self._import_machinery_seal
        if (
            type(machinery_seal) is not _ImportMachinerySeal
            or importlib.machinery.ModuleSpec
            is not machinery_seal.machinery_bindings.get("ModuleSpec")
            or type(spec_value) is not importlib.machinery.ModuleSpec
            or type(loader) is not _VerifiedDependencyLoader
            or cast(Any, spec_value).loader is not loader
            or not loader._has_exact_construction_identity()
            or type(spec_value.name) is not str
            or type(namespace.get("__name__")) is not str
            or (
                namespace.get("__name__") != spec_value.name
                and loader._is_native_extension is not True
            )
            or type(spec_value.origin) is not str
            or not self._same_path(spec_value.origin, module_path)
            or loader._fullname != spec_value.name
            or loader._origin != module_path
            or loader._guard is not self._guard
            or loader.mrie_dependency_runtime_attestation != expected
            or namespace.get("__mrie_dependency_runtime_attestation__") != expected
            or (not loader._is_native_extension and namespace.get("__builtins__") is not _BUILTINS)
            or sys.modules.get(spec_value.name) is not candidate
            or not self._has_exact_loaded_module_lifecycle(loader, candidate)
        ):
            return False
        spec = spec_value
        if check_execution_state and not self._has_exact_module_execution_state(
            spec.name,
            candidate,
            loader._loaded_namespace,
            loader._loaded_callables,
        ):
            return False
        if loader._is_native_extension:
            parent_record = self._verified_extension_parents.get(spec.name)
            return (
                parent_record is not None
                and parent_record.module is candidate
                and self._is_valid_extension_parent(spec.name, parent_record, expected)
            )
        return (
            loader._extension_registration_seal is None
            and loader._extension_registration_seal_identity is None
            and loader._created_module_returned_none is True
            and loader._created_module_returned_none
            is loader._created_module_returned_none_identity
            and loader._created_module is None
            and loader._created_module is loader._created_module_identity
            and loader._created_module_namespace is None
            and loader._created_module_namespace is loader._created_module_namespace_identity
        )

    def _is_valid_host_module(
        self,
        candidate: object,
        *,
        check_execution_state: bool = True,
    ) -> bool:
        if type(candidate) is not ModuleType:
            return False
        namespace = vars(candidate)
        spec_value = namespace.get("__spec__")
        machinery_seal = self._import_machinery_seal
        if (
            type(machinery_seal) is not _ImportMachinerySeal
            or importlib.machinery.ModuleSpec
            is not machinery_seal.machinery_bindings.get("ModuleSpec")
            or type(spec_value) is not importlib.machinery.ModuleSpec
            or type(spec_value.name) is not str
        ):
            return False
        spec = spec_value
        record = self._verified_host_specs.get(spec.name)
        if type(record) is not _VerifiedHostModuleSpec:
            return False
        module_file = namespace.get("__file__")
        module_cached = namespace.get("__cached__")
        module_path = namespace.get("__path__")
        module_builtins = namespace.get("__builtins__")
        loader = namespace.get("__loader__")
        if type(loader) is not _VerifiedHostLoader:
            return False
        delegate = loader._delegate
        delegate_namespace = (
            vars(delegate) if type(delegate) in machinery_seal.path_loader_types else {}
        )
        returned_none = loader._created_module_returned_none
        expected_module_name = spec.name if returned_none is True else loader._created_module_name
        return (
            record.name == spec.name
            and record.module is candidate
            and record.spec is spec
            and record.loader is loader
            and cast(Any, spec).loader is loader
            and record.construction_identity is loader._construction_identity
            and loader._has_exact_construction_identity()
            and loader._registration_record is record
            and loader._registration_record_identity is record
            and loader._delegate_exec_state is record
            and loader._delegate_exec_module is candidate
            and loader._delegate_exec_token is record.lifecycle_token
            and loader._load_finalized is True
            and record.delegate is delegate
            and type(delegate) in machinery_seal.path_loader_types
            and type(record.loader_namespace) is MappingProxyType
            and record.loader_namespace is loader._delegate_namespace
            and loader._delegate_namespace is loader._delegate_namespace_identity
            and type(delegate_namespace) is dict
            and set(delegate_namespace) == set(record.loader_namespace)
            and all(
                delegate_namespace.get(key) is value
                for key, value in record.loader_namespace.items()
            )
            and type(record.spec_state) is _VerifiedIntrinsicSpecState
            and record.spec_state is loader._spec_state
            and loader._spec_state is loader._spec_state_identity
            and _has_exact_intrinsic_spec_state(spec, record.spec_state)
            and type(returned_none) is bool
            and returned_none is loader._created_module_returned_none_identity
            and record.created_module_returned_none is returned_none
            and record.created_module is loader._created_module
            and loader._created_module is loader._created_module_identity
            and (
                (returned_none and record.created_module is None)
                or (
                    not returned_none
                    and record.created_module is candidate
                    and loader._created_module_name is record.module_name
                    and loader._created_module_name is loader._created_module_name_identity
                )
            )
            and ("__file__" in namespace) is record.file_present
            and record.file_present is loader._spec_has_location
            and _has_exact_value_state(module_file, record.module_file)
            and type(module_file) is str
            and self._same_path(module_file, record.origin)
            and module_file is loader._spec_origin
            and ("__cached__" in namespace) is record.cached_present
            and record.cached_present is (loader._spec_cached is not None)
            and _has_exact_value_state(module_cached, record.module_cached)
            and module_cached is loader._spec_cached
            and type(spec.origin) is str
            and spec.origin is loader._spec_origin
            and self._same_path(spec.origin, record.origin)
            and self._trusted_host_origin(record.origin)
            and type(namespace.get("__name__")) is str
            and namespace.get("__name__") is record.module_name
            and type(expected_module_name) is str
            and record.module_name is expected_module_name
            and type(namespace.get("__package__")) is str
            and namespace.get("__package__") is record.package
            and record.package == spec.parent
            and sys.modules.get(spec.name) is candidate
            and type(getattr(delegate, "name", None)) is str
            and getattr(delegate, "name", None) == spec.name
            and type(getattr(delegate, "path", None)) is str
            and self._same_path(getattr(delegate, "path", ""), record.origin)
            and getattr(spec, "_initializing", None) is False
            and (
                (record.locations is None and spec.submodule_search_locations is None)
                or (
                    record.locations is not None
                    and cast(object, spec.submodule_search_locations) is record.locations
                    and record.spec_state.locations is record.locations
                )
            )
            and ("__path__" in namespace) is record.path_present
            and _has_exact_value_state(module_path, record.module_path)
            and (
                (record.locations is None and not record.path_present)
                or (
                    record.locations is not None
                    and record.path_present
                    and module_path is record.locations
                )
            )
            and ("__builtins__" in namespace) is record.builtins_present
            and module_builtins is record.module_builtins
            and (
                not check_execution_state
                or self._has_exact_module_execution_state(
                    spec.name,
                    cast(ModuleType, candidate),
                    record.module_namespace,
                    record.module_callables,
                )
            )
        )

    def _is_valid_namespace_module(self, candidate: object) -> bool:
        if type(candidate) is not ModuleType:
            return False
        namespace = vars(candidate)
        spec = namespace.get("__spec__")
        if type(spec) is not importlib.machinery.ModuleSpec or type(spec.name) is not str:
            return False
        record = self._verified_namespace_specs.get(spec.name)
        loader = namespace.get("__loader__")
        loader_namespace = (
            vars(loader) if type(loader) is importlib.machinery.NamespaceLoader else {}
        )
        return (
            type(record) is _VerifiedNamespaceSpec
            and record.name == spec.name
            and record.spec is spec
            and spec.origin is None
            and cast(object, spec.submodule_search_locations) is record.locations
            and type(record.locations) is tuple
            and bool(record.locations)
            and all(type(location) is str for location in record.locations)
            and type(loader) is importlib.machinery.NamespaceLoader
            and cast(Any, spec).loader is loader
            and loader_namespace.get("_path") is record.locations
            and namespace.get("__path__") is record.locations
            and type(namespace.get("__name__")) is str
            and namespace.get("__name__") == spec.name
            and type(namespace.get("__package__")) is str
            and namespace.get("__package__") == spec.parent
            and namespace.get("__file__") is None
            and sys.modules.get(spec.name) is candidate
        )

    def _is_valid_six_moves(self, name: str, candidate: object) -> bool:
        if name != "six.moves" or not isinstance(candidate, ModuleType):
            return False
        parent = sys.modules.get("six")
        if not self._is_valid_normal_dependency_module(parent):
            return False
        parent_namespace = vars(cast(ModuleType, parent))
        namespace = vars(candidate)
        moved_type = parent_namespace.get("_MovedItems")
        importer_type = parent_namespace.get("_SixMetaPathImporter")
        importer = parent_namespace.get("_importer")
        spec = namespace.get("__spec__")
        return (
            type(moved_type) is type
            and type(candidate) is moved_type
            and type(importer_type) is type
            and type(importer) is importer_type
            and type(spec) is importlib.machinery.ModuleSpec
            and type(spec.name) is str
            and spec.name == name
            and spec.loader is importer
            and spec.origin is None
            and type(spec.submodule_search_locations) is list
            and not spec.submodule_search_locations
            and type(namespace.get("__name__")) is str
            and namespace.get("__name__") == name
            and type(namespace.get("__package__")) is str
            and namespace.get("__package__") == name
            and namespace.get("__loader__") is importer
            and "__file__" not in namespace
            and parent_namespace.get("moves") is candidate
            and sys.modules.get(name) is candidate
            and sum(entry is importer for entry in sys.meta_path) == 1
        )

    def _is_valid_builtin_or_frozen_module(
        self,
        name: str,
        candidate: object,
        *,
        check_execution_state: bool = True,
    ) -> bool:
        if type(candidate) is not ModuleType:
            return False
        machinery_seal = self._import_machinery_seal
        if type(machinery_seal) is not _ImportMachinerySeal:
            return False
        namespace = vars(candidate)
        spec = namespace.get("__spec__")
        loader = namespace.get("__loader__")
        record = self._verified_builtin_frozen.get(name)
        expected_delegate = (
            machinery_seal.machinery_bindings.get("BuiltinImporter")
            if type(record) is _VerifiedBuiltinFrozenModule and record.origin == "built-in"
            else machinery_seal.machinery_bindings.get("FrozenImporter")
        )
        if (
            type(record) is not _VerifiedBuiltinFrozenModule
            or record.module is not candidate
            or record.name != name
            or spec is not record.spec
            or type(spec) is not cast(Any, machinery_seal.machinery_bindings.get("ModuleSpec"))
            or type(loader) is not _VerifiedBuiltinFrozenLoader
            or loader is not record.loader
            or cast(Any, spec).loader is not loader
            or not loader._has_exact_construction_identity()
            or loader._registration_record is not record
            or loader._registration_record_identity is not record
            or loader._load_finalized is not True
            or loader._delegate_exec_state is not record
            or loader._delegate_exec_module is not candidate
            or loader._delegate_exec_token is not record.lifecycle_token
            or loader._delegate is not record.delegate
            or record.delegate is not expected_delegate
            or type(spec.name) is not str
            or spec.name != name
            or type(spec.origin) is not str
            or spec.origin != record.origin
            or record.origin not in {"built-in", "frozen"}
            or type(namespace.get("__name__")) is not str
            or namespace.get("__name__") is not record.module_name
            or type(namespace.get("__package__")) is not str
            or namespace.get("__package__") is not record.package
            or record.package != spec.parent
            or record.spec_state is not loader._spec_state
            or record.spec_state is not loader._spec_state_identity
            or not _has_exact_intrinsic_spec_state(spec, record.spec_state)
            or (
                check_execution_state
                and not self._has_exact_module_execution_state(
                    name,
                    candidate,
                    record.module_namespace,
                    record.module_callables,
                )
            )
            or ("__file__" in namespace) is not record.file_present
            or not _has_exact_value_state(namespace.get("__file__"), record.module_file)
            or ("__path__" in namespace) is not record.path_present
            or not _has_exact_value_state(namespace.get("__path__"), record.module_path)
            or (
                record.path_present and namespace.get("__path__") is not record.spec_state.locations
            )
            or getattr(spec, "_initializing", None) is not False
            or sys.modules.get(name) is not candidate
        ):
            return False
        returned_none = loader._created_module_returned_none
        return (
            type(returned_none) is bool
            and returned_none is loader._created_module_returned_none_identity
            and loader._created_module is loader._created_module_identity
            and loader._created_module_name is loader._created_module_name_identity
            and loader._created_module_namespace is loader._created_module_namespace_identity
            and (
                (returned_none and loader._created_module is None)
                or (
                    not returned_none
                    and loader._created_module is candidate
                    and loader._created_module_name is record.module_name
                )
            )
        )

    def _is_valid_mrie_source_module(
        self,
        candidate: object,
        *,
        check_execution_state: bool = True,
    ) -> bool:
        owner = self._owner
        if type(owner) is not ExactMrieSourceFinder or type(candidate) is not ModuleType:
            return False
        namespace = vars(candidate)
        spec = namespace.get("__spec__")
        loader = namespace.get("__loader__")
        if (
            type(spec) is not importlib.machinery.ModuleSpec
            or type(spec.name) is not str
            or type(loader) is not _VerifiedMemorySourceLoader
        ):
            return False
        binding = owner._modules.get(spec.name)
        expected = owner.mrie_source_only_attestations.get(spec.name)
        if binding is None or expected is None:
            return False
        source_path, _is_package, payload, attestation = binding
        return (
            attestation is expected
            and loader._fullname == spec.name
            and loader._path == source_path
            and loader._payload is payload
            and loader.mrie_source_only_attestation is expected
            and loader._validate_runtime is not None
            and getattr(loader._validate_runtime, "__self__", None) is self
            and getattr(loader._validate_runtime, "__func__", None)
            is ExactDependencyFinder._validate_import_machinery_boundary
            and self._has_exact_loaded_module_lifecycle(loader, candidate)
            and namespace.get("__builtins__") is _BUILTINS
            and (
                not check_execution_state
                or self._has_exact_module_execution_state(
                    spec.name,
                    candidate,
                    loader._loaded_namespace,
                    loader._loaded_callables,
                )
            )
            and cast(Any, spec).loader is loader
            and type(spec.origin) is str
            and self._same_path(spec.origin, source_path)
            and type(namespace.get("__file__")) is str
            and self._same_path(namespace.get("__file__", ""), source_path)
            and type(namespace.get("__name__")) is str
            and namespace.get("__name__") == spec.name
            and type(namespace.get("__package__")) is str
            and namespace.get("__package__") == spec.parent
            and sys.modules.get(spec.name) is candidate
        )

    @staticmethod
    def _is_valid_mp_main_alias(name: str, candidate: object) -> bool:
        if name != "__mp_main__" or type(candidate) is not ModuleType:
            return False
        namespace = vars(candidate)
        return (
            candidate is sys.modules.get("__main__")
            and type(namespace.get("__name__")) is str
            and namespace.get("__name__") == "__main__"
            and namespace.get("__spec__") is None
        )

    def _is_valid_post_activation_binding(
        self,
        name: str,
        candidate: object,
        *,
        check_execution_state: bool = True,
    ) -> bool:
        return (
            self._is_valid_independent_native_delta(
                name,
                candidate,
                check_execution_state=check_execution_state,
            )
            or self._is_valid_mrie_source_module(
                candidate,
                check_execution_state=check_execution_state,
            )
            or self._is_valid_mp_main_alias(name, candidate)
        )

    def _is_valid_independent_native_delta(
        self,
        name: str,
        candidate: object,
        *,
        check_execution_state: bool = True,
    ) -> bool:
        global_record = self._verified_extension_globals.get(name)
        if global_record is not None:
            return type(candidate) is ModuleType and self._is_valid_extension_global_module(
                name,
                candidate,
            )
        extension_parent = self._registered_extension_parent_for_descendant(name)
        if extension_parent is not None:
            expected = self._guard.exact_file_attestation(extension_parent.origin)
            if type(candidate) is ModuleType:
                return self._is_valid_extension_pseudo_module(name, candidate, expected)
            return self._is_valid_extension_pseudo_object(name, candidate, expected)
        return (
            self._is_valid_normal_dependency_module(
                candidate,
                check_execution_state=check_execution_state,
            )
            or self._is_valid_host_module(
                candidate,
                check_execution_state=check_execution_state,
            )
            or self._is_valid_namespace_module(candidate)
            or self._is_valid_six_moves(name, candidate)
            or self._is_valid_builtin_or_frozen_module(
                name,
                candidate,
                check_execution_state=check_execution_state,
            )
        )

    def _registered_extension_parent_for_descendant(
        self,
        name: str,
    ) -> _VerifiedDependencyExtensionParent | None:
        matches = tuple(
            record
            for parent_name, record in self._verified_extension_parents.items()
            if name.startswith(parent_name + ".")
        )
        if not matches:
            return None
        return max(matches, key=lambda record: len(record.name))

    def _runtime_binding_descriptor(
        self,
        name: str,
        candidate: object,
    ) -> tuple[str, str, str]:
        """Describe one already provenance-verified closure binding canonically."""
        global_record = self._verified_extension_globals.get(name)
        if type(global_record) is _VerifiedDependencyGlobalModule:
            return (name, "NATIVE_GLOBAL", global_record.attestation[1])
        child_record = self._verified_extension_children.get(name)
        if type(child_record) is _VerifiedDependencyPseudoModule:
            return (name, "NATIVE_CHILD", child_record.attestation[1])
        object_record = self._verified_extension_objects.get(name)
        if type(object_record) is _VerifiedDependencyPseudoObject:
            return (name, "NATIVE_OBJECT", object_record.attestation[1])
        if self._is_valid_mp_main_alias(name, candidate):
            return (name, "MAIN_ALIAS", "__main__")
        if name == "six.moves" and self._is_valid_six_moves(name, candidate):
            return (name, "SIX_MOVES", "six")
        if type(candidate) is not ModuleType:
            _refuse("the runtime closure contains an unclassified non-module binding")
        namespace = vars(candidate)
        loader = namespace.get("__loader__")
        if type(loader) is _VerifiedMemorySourceLoader:
            return (name, "MRIE_SOURCE", loader.mrie_source_only_attestation[4])
        if type(loader) is _VerifiedDependencyLoader:
            category = (
                "DEPENDENCY_EXTENSION" if loader._is_native_extension else "DEPENDENCY_SOURCE"
            )
            return (name, category, loader.mrie_dependency_runtime_attestation[1])
        host_record = self._verified_host_specs.get(name)
        if type(host_record) is _VerifiedHostModuleSpec:
            return (name, "TRUSTED_HOST", host_record.origin.as_posix())
        namespace_record = self._verified_namespace_specs.get(name)
        if type(namespace_record) is _VerifiedNamespaceSpec:
            return (name, "NAMESPACE", "\n".join(namespace_record.locations))
        builtin_record = self._verified_builtin_frozen.get(name)
        if type(builtin_record) is _VerifiedBuiltinFrozenModule:
            return (name, builtin_record.origin.upper(), builtin_record.origin)
        _refuse("the runtime closure contains an unclassified module binding")

    def _runtime_closure_snapshot(
        self,
    ) -> tuple[
        tuple[tuple[str, object], ...],
        tuple[tuple[str, str, str], ...],
        str,
    ]:
        """Capture the exact structurally verified post-activation import closure."""
        activation_modules = self._activation_modules
        if (
            type(activation_modules) is not MappingProxyType
            or activation_modules is not self._activation_modules_identity
        ):
            _refuse("the dependency activation namespace changed")
        module_items = _exact_sys_module_items()
        module_map = dict(module_items)
        if set(activation_modules) - set(module_map) or any(
            module_map.get(name) is not value for name, value in activation_modules.items()
        ):
            _refuse("an activation-time module binding changed")
        post_activation = tuple(
            (name, candidate) for name, candidate in module_items if name not in activation_modules
        )
        descriptors: list[tuple[str, str, str]] = []
        for name, candidate in post_activation:
            if not self._is_valid_post_activation_binding(
                name,
                candidate,
                check_execution_state=False,
            ):
                _refuse("the runtime closure contains an unverified module binding")
            if type(candidate) is ModuleType:
                spec = vars(candidate).get("__spec__")
                if type(spec) is importlib.machinery.ModuleSpec and (
                    getattr(spec, "_initializing", None) is not False
                ):
                    _refuse("the runtime closure contains an in-flight module")
            descriptors.append(self._runtime_binding_descriptor(name, candidate))
        required_modules = {
            "mrie",
            "mrie.errors",
            "mrie.settings",
            "mrie.sources.incremental_run",
            "mrie.sources.yfinance_live",
            "yfinance",
        }
        if not required_modules.issubset(module_map):
            _refuse("the reviewed runtime closure is incomplete")
        canonical_descriptors = tuple(sorted(descriptors))
        canonical_bytes = json.dumps(
            [
                {"category": category, "name": name, "origin": origin}
                for name, category, origin in canonical_descriptors
            ],
            allow_nan=False,
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
        closure_sha256 = hashlib.sha256(canonical_bytes).hexdigest().upper()
        return post_activation, canonical_descriptors, closure_sha256

    def _finalize_runtime_closure(self, token: object) -> None:
        """Atomically seal the one exact quiescent pre-authority import closure."""
        finalizer = globals().get("_finalize_loaded_source_runtime")
        try:
            caller_frame = _GETFRAME(1)
        except (ValueError, RuntimeError):
            _refuse("the runtime closure finalizer lacks its launcher lifecycle")
        if (
            token is not _RUNTIME_CLOSURE_FINALIZATION_TOKEN
            or token is not self._runtime_closure_token
            or self._runtime_closure_token is not self._runtime_closure_token_identity
            or type(finalizer) is not FunctionType
            or caller_frame.f_code is not finalizer.__code__
            or caller_frame.f_globals is not finalizer.__globals__
            or caller_frame.f_builtins is not _BUILTINS
            or self._runtime_closure_state != _RUNTIME_CLOSURE_BOOTSTRAP_OPEN
            or self._runtime_closure_state_identity is not _RUNTIME_CLOSURE_BOOTSTRAP_OPEN
            or self._runtime_closure_bindings is not None
            or self._runtime_closure_bindings_identity is not None
            or self._runtime_closure_module_seals is not None
            or self._runtime_closure_module_seals_identity is not None
            or self._runtime_closure_seal_sequence is not None
            or self._runtime_closure_seal_sequence_identity is not None
            or self._runtime_closure_sha256 is not None
            or not self._has_exact_registry_shapes()
        ):
            _refuse("the runtime closure cannot be finalized")
        self._validate_import_machinery_boundary()
        post_activation, _descriptors, closure_sha256 = self._runtime_closure_snapshot()
        if (
            len(post_activation) != EXPECTED_RUNTIME_CLOSURE_ENTRY_COUNT
            or closure_sha256 != EXPECTED_RUNTIME_CLOSURE_SHA256
        ):
            _refuse("the runtime closure does not match the reviewed identity")
        binding_map: Mapping[str, object] = MappingProxyType(dict(post_activation))
        seals: list[_VerifiedRuntimeModuleSeal] = []
        for name, candidate in post_activation:
            if type(candidate) is not ModuleType or self._is_valid_mp_main_alias(name, candidate):
                continue
            namespace = vars(candidate)
            if any(type(key) is not str for key in namespace):
                _refuse("a runtime module namespace contains an invalid key")
            seals.append(
                _VerifiedRuntimeModuleSeal(
                    name=name,
                    module=candidate,
                    namespace=MappingProxyType(dict(namespace)),
                    callables=tuple(
                        _capture_callable_state(value)
                        for value in namespace.values()
                        if type(value) is FunctionType
                    ),
                )
            )
        seal_sequence = tuple(seals)
        seal_map: Mapping[str, _VerifiedRuntimeModuleSeal] = MappingProxyType(
            {seal.name: seal for seal in seal_sequence}
        )
        self._validate_import_machinery_boundary()
        second_post_activation, second_descriptors, second_sha256 = self._runtime_closure_snapshot()
        if (
            len(second_post_activation) != len(post_activation)
            or any(
                second_name != first_name or second_value is not first_value
                for (second_name, second_value), (first_name, first_value) in zip(
                    second_post_activation,
                    post_activation,
                    strict=True,
                )
            )
            or second_descriptors != _descriptors
            or second_sha256 != closure_sha256
        ):
            _refuse("the runtime closure changed while it was being finalized")
        (
            self._runtime_closure_bindings,
            self._runtime_closure_bindings_identity,
            self._runtime_closure_module_seals,
            self._runtime_closure_module_seals_identity,
            self._runtime_closure_seal_sequence,
            self._runtime_closure_seal_sequence_identity,
            self._runtime_closure_sha256,
            self._runtime_closure_state,
            self._runtime_closure_state_identity,
        ) = (
            binding_map,
            binding_map,
            seal_map,
            seal_map,
            seal_sequence,
            seal_sequence,
            closure_sha256,
            _RUNTIME_CLOSURE_FINALIZED,
            _RUNTIME_CLOSURE_FINALIZED,
        )
        self.validate_loaded_modules()

    def find_spec(
        self,
        fullname: str,
        path: object = None,
        target: object = None,
    ) -> importlib.machinery.ModuleSpec | None:
        if not self._has_exact_registry_shapes():
            _refuse("the frozen dependency registries changed")
        if self._runtime_closure_state != _RUNTIME_CLOSURE_BOOTSTRAP_OPEN:
            _refuse("the finalized runtime closure prohibits additional imports")
        self._validate_import_machinery_boundary()
        machinery_seal = self._import_machinery_seal
        if type(machinery_seal) is not _ImportMachinerySeal:
            _refuse("the frozen import machinery seal is unavailable")
        if type(fullname) is not str or not fullname:
            _refuse("a dependency import name is invalid")
        if path is not None:
            if type(path) not in {list, tuple}:
                _refuse("a dependency package search path is invalid")
            try:
                search_path = tuple(cast(Sequence[str], path))
            except (OSError, RuntimeError, TypeError, ValueError):
                _refuse("a dependency package search path is invalid")
            for entry in search_path:
                self._validate_search_path(entry)
        else:
            search_path = None
        if target is not None and type(target) is not ModuleType:
            _refuse("a dependency import target is invalid")
        for delegate, expected_origin in (
            (machinery_seal.machinery_bindings.get("BuiltinImporter"), "built-in"),
            (machinery_seal.machinery_bindings.get("FrozenImporter"), "frozen"),
        ):
            if type(delegate) is not type:
                _refuse("a built-in/frozen importer binding is invalid")
            descriptor = vars(delegate).get("find_spec")
            if type(descriptor) is not classmethod or type(descriptor.__func__) is not FunctionType:
                _refuse("a built-in/frozen importer finder changed")
            spec_object: object = descriptor.__func__(delegate, fullname, search_path, target)
            self._validate_import_machinery_boundary()
            if spec_object is None:
                continue
            if (
                importlib.machinery.ModuleSpec
                is not machinery_seal.machinery_bindings.get("ModuleSpec")
                or type(spec_object) is not importlib.machinery.ModuleSpec
            ):
                _refuse("a built-in/frozen module specification is invalid")
            spec = spec_object
            locations = spec.submodule_search_locations
            loader_state = spec.loader_state
            if (
                type(spec.name) is not str
                or spec.name != fullname
                or cast(Any, spec).loader is not delegate
                or type(spec.origin) is not str
                or spec.origin != expected_origin
                or fullname in self._verified_builtin_frozen
                or (
                    expected_origin == "built-in"
                    and (loader_state is not None or locations is not None)
                )
                or (
                    expected_origin == "frozen"
                    and (
                        type(loader_state) is not SimpleNamespace
                        or set(vars(loader_state)) != {"filename", "origname"}
                        or any(type(value) is not str for value in vars(loader_state).values())
                        or type(locations) not in {type(None), list}
                    )
                )
            ):
                _refuse("a built-in/frozen module specification is invalid")
            if type(locations) is list:
                frozen_locations = tuple(locations)
                for location in frozen_locations:
                    self._validate_search_path(location)
                cast(Any, spec).submodule_search_locations = frozen_locations
            cast(Any, spec).loader = _VerifiedBuiltinFrozenLoader(
                fullname,
                spec,
                delegate,
                expected_origin,
                self._validate_import_machinery_boundary,
                self._builtin_frozen_registrar,
            )
            return spec
        if search_path is None:
            permitted_paths = self._expected_sys_path
            if permitted_paths is None or tuple(sys.path) != permitted_paths:
                _refuse("the frozen dependency import path changed")
        else:
            permitted_paths = search_path
        pathfinder = machinery_seal.machinery_bindings.get("PathFinder")
        if type(pathfinder) is not type:
            _refuse("the frozen PathFinder binding is invalid")
        pathfinder_descriptor = vars(pathfinder).get("find_spec")
        if (
            type(pathfinder_descriptor) is not classmethod
            or type(pathfinder_descriptor.__func__) is not FunctionType
        ):
            _refuse("the frozen PathFinder function changed")
        try:
            path_spec_object: object = pathfinder_descriptor.__func__(
                pathfinder,
                fullname,
                search_path,
                target,
            )
        except BaseException:
            self._refresh_path_importer_cache_baseline(permitted_paths)
            raise
        self._refresh_path_importer_cache_baseline(permitted_paths)
        self._validate_import_machinery_boundary()
        if path_spec_object is None:
            return None
        if (
            importlib.machinery.ModuleSpec
            is not machinery_seal.machinery_bindings.get("ModuleSpec")
            or type(path_spec_object) is not importlib.machinery.ModuleSpec
        ):
            _refuse("a dependency module specification is invalid")
        spec = path_spec_object
        if type(spec.name) is not str or spec.name != fullname:
            _refuse("a dependency module specification is invalid")
        locations = spec.submodule_search_locations
        if locations is not None:
            try:
                frozen_locations = tuple(locations)
            except (OSError, RuntimeError, TypeError, ValueError):
                _refuse("a dependency package location is invalid")
            for location in frozen_locations:
                self._validate_search_path(location)
            cast(Any, spec).submodule_search_locations = frozen_locations
        origin = spec.origin
        if origin is None:
            if spec.loader is not None or locations is None or not frozen_locations:
                _refuse("a dependency namespace specification is invalid")
            if fullname in self._verified_namespace_specs:
                _refuse("a dependency namespace specification was reused")
            namespace_record = _VerifiedNamespaceSpec(
                name=fullname,
                spec=spec,
                locations=frozen_locations,
            )
            published_namespace_specs = dict(self._verified_namespace_specs)
            published_namespace_specs[fullname] = namespace_record
            namespace_seals = (*self._verified_namespace_spec_seals, namespace_record)
            (
                self._verified_namespace_specs,
                self._verified_namespace_spec_seals,
                self._verified_namespace_spec_seals_identity,
            ) = (published_namespace_specs, namespace_seals, namespace_seals)
            return spec
        if type(origin) is not str:
            _refuse("a dependency module origin is invalid")
        if origin in {"built-in", "frozen"}:
            _refuse("a path-based dependency cannot claim a built-in origin")
        origin_path = Path(os.path.abspath(origin))
        if self._is_within(origin_path, self._venv_root):
            self._guard.validate_file(origin_path)
            loader = spec.loader
            if (
                type(loader) not in machinery_seal.path_loader_types
                or type(vars(loader)) is not dict
                or set(vars(loader)) != {"name", "path"}
                or type(getattr(loader, "name", None)) is not str
                or getattr(loader, "name", None) != fullname
                or type(getattr(loader, "path", None)) is not str
                or not self._same_path(getattr(loader, "path", ""), origin_path)
            ):
                _refuse("a project-local dependency module lacks a governed loader")
            cast(Any, spec).loader = _VerifiedDependencyLoader(
                fullname,
                origin_path,
                cast(importlib.abc.Loader, loader),
                self._guard,
                self._register_extension_pseudo_modules,
            )
            return spec
        if self._is_within(origin_path, self._root) or not self._trusted_host_origin(origin_path):
            _refuse("a dependency module origin is outside the frozen runtime")
        host_loader: object = cast(Any, spec).loader
        if (
            type(host_loader) not in machinery_seal.path_loader_types
            or type(vars(host_loader)) is not dict
            or set(vars(host_loader)) != {"name", "path"}
            or type(getattr(host_loader, "name", None)) is not str
            or getattr(host_loader, "name", None) != fullname
            or type(getattr(host_loader, "path", None)) is not str
            or not self._same_path(getattr(host_loader, "path", ""), origin_path)
            or fullname in self._verified_host_specs
        ):
            _refuse("a trusted-host dependency specification is invalid")
        cast(Any, spec).loader = _VerifiedHostLoader(
            fullname,
            spec,
            origin_path,
            cast(importlib.abc.Loader, host_loader),
            self._validate_import_machinery_boundary,
            self._host_module_registrar,
        )
        return spec

    def validate_loaded_modules(self) -> None:
        """Lightweight loaded-module and retained-handle validation; no tree scan/hash."""
        if not self._has_exact_registry_shapes():
            _refuse("the frozen dependency registries changed")
        self._validate_import_machinery_boundary()
        if (
            self._owner is None
            or self._expected_sys_path is None
            or type(self._activation_modules) is not MappingProxyType
            or self._activation_modules is not self._activation_modules_identity
            or len(sys.meta_path) < 2
            or sys.meta_path[0] is not self._owner
            or sys.meta_path[1] is not self
            or tuple(sys.path) != self._expected_sys_path
        ):
            _refuse("the frozen dependency import boundary changed")
        self._guard.lightweight_validate()
        module_items = _exact_sys_module_items()
        activation_modules = self._activation_modules
        current_modules = dict(module_items)
        baseline_changes = (set(activation_modules) - set(current_modules)) | {
            module_name
            for module_name, baseline_candidate in activation_modules.items()
            if current_modules.get(module_name) is not baseline_candidate
        }
        if baseline_changes:
            changed_name = sorted(baseline_changes)[0]
            _set_live_dependency_failure_detail(
                module_name=changed_name,
                relative_path="DETAIL_REDACTED",
            )
            _refuse("a baseline Python module binding changed")
        closure_bindings = self._runtime_closure_bindings
        closure_seals = self._runtime_closure_module_seals
        if closure_bindings is not None or closure_seals is not None:
            if (
                self._runtime_closure_state != _RUNTIME_CLOSURE_FINALIZED
                or type(closure_bindings) is not MappingProxyType
                or closure_bindings is not self._runtime_closure_bindings_identity
                or type(closure_seals) is not MappingProxyType
                or closure_seals is not self._runtime_closure_module_seals_identity
            ):
                _refuse("the finalized runtime closure identity changed")
            post_activation_modules = {
                name: candidate
                for name, candidate in module_items
                if name not in activation_modules
            }
            closure_changes = set(post_activation_modules) ^ set(closure_bindings)
            closure_changes.update(
                name
                for name, candidate in closure_bindings.items()
                if post_activation_modules.get(name) is not candidate
            )
            if closure_changes:
                changed_name = sorted(closure_changes)[0]
                _set_live_dependency_failure_detail(
                    module_name=changed_name,
                    relative_path="DETAIL_REDACTED",
                )
                _refuse("the finalized runtime closure binding set changed")
            for name, seal in closure_seals.items():
                if not _has_exact_runtime_module_seal(
                    name,
                    post_activation_modules.get(name),
                    seal,
                ):
                    _set_live_dependency_failure_detail(
                        module_name=name,
                        relative_path="DETAIL_REDACTED",
                    )
                    _refuse(f"a finalized runtime module execution state changed: {name}")
        for name, record in tuple(self._verified_extension_parents.items()):
            expected = self._guard.exact_file_attestation(record.origin)
            if not self._is_valid_extension_parent(name, record, expected):
                _set_live_dependency_failure_detail(
                    module_name=name,
                    relative_path=record.attestation[1],
                )
                _refuse("a registered native dependency parent changed")
            current_descendants = {
                module_name: candidate
                for module_name, candidate in module_items
                if module_name.startswith(name + ".")
            }
            if set(current_descendants) != set(record.descendants) or any(
                current_descendants[module_name] is not expected_candidate
                for module_name, expected_candidate in record.descendants.items()
            ):
                _set_live_dependency_failure_detail(
                    module_name=name,
                    relative_path=record.attestation[1],
                )
                _refuse("a registered native dependency namespace changed")
        for name, candidate in module_items:
            global_record = self._verified_extension_globals.get(name)
            if global_record is not None:
                if type(candidate) is not ModuleType or not self._is_valid_extension_global_module(
                    name,
                    candidate,
                ):
                    _set_live_dependency_failure_detail(
                        module_name=name,
                        relative_path=global_record.attestation[1],
                    )
                    _refuse("a registered native global module changed")
                continue
            if name in _CYTHON_RUNTIME_MARKER_NAMES and name not in activation_modules:
                _set_live_dependency_failure_detail(
                    module_name=name,
                    relative_path="DETAIL_REDACTED",
                )
                _refuse("an unregistered native global module appeared")
            extension_parent = self._registered_extension_parent_for_descendant(name)
            if extension_parent is not None and (
                name not in extension_parent.descendants
                or extension_parent.descendants[name] is not candidate
            ):
                _set_live_dependency_failure_detail(
                    module_name=name,
                    relative_path=extension_parent.attestation[1],
                )
                _refuse("an unregistered native dependency descendant appeared")
            if extension_parent is not None:
                expected = self._guard.exact_file_attestation(extension_parent.origin)
                if type(candidate) is ModuleType:
                    valid_descendant = self._is_valid_extension_pseudo_module(
                        name,
                        candidate,
                        expected,
                    )
                    failure_message = "a registered native dependency child changed"
                else:
                    valid_descendant = self._is_valid_extension_pseudo_object(
                        name,
                        candidate,
                        expected,
                    )
                    failure_message = "a registered native dependency object changed"
                if not valid_descendant:
                    _set_live_dependency_failure_detail(
                        module_name=name,
                        relative_path=extension_parent.attestation[1],
                    )
                    _refuse(failure_message)
                continue
            pseudo_object = self._verified_extension_objects.get(name)
            if pseudo_object is not None:
                _set_live_dependency_failure_detail(
                    module_name=name,
                    relative_path=pseudo_object.attestation[1],
                )
                _refuse("a registered native dependency object lost its parent")
            if type(candidate) is not ModuleType:
                if isinstance(candidate, ModuleType):
                    subclass_file = vars(candidate).get("__file__")
                    if isinstance(subclass_file, str) and self._is_within(
                        Path(os.path.abspath(subclass_file)),
                        self._venv_root,
                    ):
                        _set_live_dependency_failure_detail(
                            module_name=name,
                            relative_path="DETAIL_REDACTED",
                        )
                        _refuse("a project-local dependency has an invalid module object")
                continue
            module_file = vars(candidate).get("__file__")
            if type(module_file) is not str:
                if isinstance(module_file, str):
                    _set_live_dependency_failure_detail(
                        module_name=name,
                        relative_path="DETAIL_REDACTED",
                    )
                    _refuse("a native dependency descendant lacks an exact origin")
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
            native_parent_is_valid = True
            loader_has_exact_identity = (
                type(loader) is _VerifiedDependencyLoader
                and loader._has_exact_construction_identity()
            )
            native_parent_required = type(loader) is _VerifiedDependencyLoader and (
                loader._is_native_extension is True
                or loader._extension_registration_seal is not None
                or loader._extension_registration_seal_identity is not None
            )
            if type(spec) is importlib.machinery.ModuleSpec and native_parent_required:
                native_parent_record = self._verified_extension_parents.get(spec.name)
                native_parent_is_valid = (
                    native_parent_record is not None
                    and native_parent_record.module is candidate
                    and self._is_valid_extension_parent(
                        spec.name,
                        native_parent_record,
                        expected,
                    )
                )
            normally_attested = (
                type(spec) is importlib.machinery.ModuleSpec
                and type(loader) is _VerifiedDependencyLoader
                and loader_has_exact_identity
                and vars(candidate).get("__mrie_dependency_runtime_attestation__") == expected
                and loader.mrie_dependency_runtime_attestation == expected
                and type(spec.name) is str
                and type(vars(candidate).get("__name__")) is str
                and sys.modules.get(spec.name) is candidate
                and native_parent_is_valid
            )
            if not normally_attested:
                _set_live_dependency_failure_detail(
                    module_name=name,
                    relative_path=relative,
                )
                _refuse("a loaded project-local dependency lacks exact runtime attestation")
        for name, child_record in tuple(self._verified_extension_children.items()):
            expected = self._guard.exact_file_attestation(child_record.origin)
            if not self._is_valid_extension_pseudo_module(
                name,
                child_record.module,
                expected,
            ):
                _set_live_dependency_failure_detail(
                    module_name=name,
                    relative_path=child_record.attestation[1],
                )
                _refuse("a registered native dependency child changed")
        for name, object_record in tuple(self._verified_extension_objects.items()):
            expected = self._guard.exact_file_attestation(object_record.origin)
            if not self._is_valid_extension_pseudo_object(
                name,
                object_record.value,
                expected,
            ):
                _set_live_dependency_failure_detail(
                    module_name=name,
                    relative_path=object_record.attestation[1],
                )
                _refuse("a registered native dependency object changed")
        for name, global_record in tuple(self._verified_extension_globals.items()):
            if not self._is_valid_extension_global_module(name, global_record.module):
                _set_live_dependency_failure_detail(
                    module_name=name,
                    relative_path=global_record.attestation[1],
                )
                _refuse("a registered native global module changed")
        for host_record in self._verified_host_spec_seals:
            if not self._is_valid_host_module(sys.modules.get(host_record.name)):
                _set_live_dependency_failure_detail(
                    module_name=host_record.name,
                    relative_path="DETAIL_REDACTED",
                )
                _refuse("a registered trusted-host module changed")
        for namespace_record in self._verified_namespace_spec_seals:
            if not self._is_valid_namespace_module(sys.modules.get(namespace_record.name)):
                _set_live_dependency_failure_detail(
                    module_name=namespace_record.name,
                    relative_path="DETAIL_REDACTED",
                )
                _refuse("a registered namespace module changed")
        for builtin_frozen_record in self._verified_builtin_frozen_seals:
            if not self._is_valid_builtin_or_frozen_module(
                builtin_frozen_record.name,
                sys.modules.get(builtin_frozen_record.name),
            ):
                _set_live_dependency_failure_detail(
                    module_name=builtin_frozen_record.name,
                    relative_path="DETAIL_REDACTED",
                )
                _refuse("a registered built-in/frozen module changed")
        for name, candidate in module_items:
            if name in activation_modules:
                continue
            if not self._is_valid_post_activation_binding(name, candidate):
                _set_live_dependency_failure_detail(
                    module_name=name,
                    relative_path="DETAIL_REDACTED",
                )
                _refuse(f"an unverified post-activation module binding appeared: {name}")


class ExactMrieSourceFinder:
    """Bind every ``mrie`` import to one verified, attested source blob."""

    __slots__ = (
        "_attestations_identity",
        "_modules",
        "_modules_identity",
        "_mrie_dependency_runtime_attestation",
        "_root",
        "_root_identity",
        "_sealed",
        "mrie_bootstrap_attestation_sha256",
        "mrie_dependency_finder",
        "mrie_dependency_runtime_inventory",
        "mrie_dependency_runtime_inventory_sha256",
        "mrie_dependency_runtime_schema_version",
        "mrie_python_executable_sha256",
        "mrie_python_runtime_identity_sha256",
        "mrie_source_only_attestations",
        "mrie_source_only_inventory",
        "mrie_source_only_inventory_sha256",
        "mrie_source_only_launcher_sha256",
        "mrie_source_only_schema_version",
    )

    def __setattr__(self, name: str, value: object) -> None:
        if name != "_sealed" and getattr(self, "_sealed", False) is True:
            raise AttributeError("the verified MRIE source finder is read-only")
        object.__setattr__(self, name, value)

    def __init__(
        self,
        root: Path,
        sources: Mapping[str, bytes],
        *,
        launcher_sha256: str,
        bootstrap_attestation_sha256: str | None = None,
        dependency_runtime: DependencyRuntimeAttestation | None = None,
    ) -> None:
        if type(root) is not type(EXPECTED_ROOT) or not root.is_absolute():
            _refuse("the verified MRIE source root is invalid")
        self._root = root
        self._root_identity = root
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
        frozen_modules = MappingProxyType(dict(modules))
        frozen_attestations = MappingProxyType(dict(attestations))
        self._modules = frozen_modules
        self._modules_identity = frozen_modules
        self.mrie_source_only_attestations = frozen_attestations
        self._attestations_identity = frozen_attestations
        self._sealed = True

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

    def mrie_validate_runtime_closure(self) -> tuple[str, str, int]:
        """Validate and report the irreversible quiescent runtime-closure seal."""
        dependency_finder = self.mrie_dependency_finder
        if type(dependency_finder) is not ExactDependencyFinder:
            _refuse("the retained dependency import finder is absent")
        dependency_finder.validate_loaded_modules()
        bindings = dependency_finder._runtime_closure_bindings
        if (
            dependency_finder._runtime_closure_state != _RUNTIME_CLOSURE_FINALIZED
            or type(bindings) is not MappingProxyType
            or bindings is not dependency_finder._runtime_closure_bindings_identity
            or dependency_finder._runtime_closure_sha256 != EXPECTED_RUNTIME_CLOSURE_SHA256
            or len(bindings) != EXPECTED_RUNTIME_CLOSURE_ENTRY_COUNT
        ):
            _refuse("the finalized runtime closure is absent")
        return (
            RUNTIME_CLOSURE_SCHEMA_VERSION,
            EXPECTED_RUNTIME_CLOSURE_SHA256,
            EXPECTED_RUNTIME_CLOSURE_ENTRY_COUNT,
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
        dependency_finder = self.mrie_dependency_finder
        validate_runtime: Callable[[], None] | None = None
        if dependency_finder is not None:
            if type(dependency_finder) is not ExactDependencyFinder:
                _refuse("the verified MRIE dependency finder changed")
            if dependency_finder._runtime_closure_state != _RUNTIME_CLOSURE_BOOTSTRAP_OPEN:
                _refuse("the finalized runtime closure prohibits additional MRIE imports")
            validate_runtime = dependency_finder._validate_import_machinery_boundary
            validate_runtime()
        if (
            self._root is not self._root_identity
            or type(self._modules) is not MappingProxyType
            or self._modules is not self._modules_identity
            or type(self.mrie_source_only_attestations) is not MappingProxyType
            or self.mrie_source_only_attestations is not self._attestations_identity
        ):
            _refuse("the verified MRIE source inventory changed")
        binding = self._modules.get(fullname)
        if binding is None:
            raise ModuleNotFoundError(
                "Unapproved MRIE module is outside the verified source-only inventory."
            )
        if type(binding) is not tuple or len(binding) != 4:
            _refuse("the verified MRIE source binding changed")
        source_path, is_package, payload, attestation = binding
        expected_attestation = self.mrie_source_only_attestations.get(fullname)
        if (
            type(source_path) is not type(EXPECTED_ROOT)
            or type(is_package) is not bool
            or type(payload) is not bytes
            or type(attestation) is not tuple
            or len(attestation) != 6
            or any(type(item) is not str for item in attestation)
            or attestation is not expected_attestation
            or source_path != self._root / Path(PurePosixPath(attestation[4]))
            or hashlib.sha256(payload).hexdigest().upper() != attestation[5]
        ):
            _refuse("the verified MRIE source binding changed")
        loader = _VerifiedMemorySourceLoader(
            fullname,
            source_path,
            payload,
            attestation,
            validate_runtime,
        )
        spec = importlib.util.spec_from_loader(
            fullname,
            cast(Any, loader),
            origin=str(source_path),
            is_package=is_package,
        )
        if spec is None:
            _refuse("a verified MRIE module spec could not be constructed")
        spec.has_location = True
        return spec


def _finalize_loaded_source_runtime(finder: ExactMrieSourceFinder) -> None:
    """Close the exact trusted bootstrap window before any live authority use."""
    if type(finder) is not ExactMrieSourceFinder:
        _refuse("the verified source finder is invalid")
    dependency_finder = finder.mrie_dependency_finder
    if type(dependency_finder) is not ExactDependencyFinder:
        _refuse("the retained dependency import finder is absent")
    dependency_finder._finalize_runtime_closure(_RUNTIME_CLOSURE_FINALIZATION_TOKEN)
    if finder.mrie_validate_runtime_closure() != (
        RUNTIME_CLOSURE_SCHEMA_VERSION,
        EXPECTED_RUNTIME_CLOSURE_SHA256,
        EXPECTED_RUNTIME_CLOSURE_ENTRY_COUNT,
    ):
        _refuse("the finalized runtime closure identity is invalid")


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
    require_finalized_closure: bool = False,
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
    closure_validator = getattr(finder, "mrie_validate_runtime_closure", None)
    if require_finalized_closure and (
        not callable(closure_validator)
        or closure_validator()
        != (
            RUNTIME_CLOSURE_SCHEMA_VERSION,
            EXPECTED_RUNTIME_CLOSURE_SHA256,
            EXPECTED_RUNTIME_CLOSURE_ENTRY_COUNT,
        )
    ):
        _refuse("the finalized runtime closure identity changed")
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
        loader: object = cast(Any, spec).loader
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
    from mrie.sources import yfinance_live as reviewed_yfinance_live
    from mrie.sources.incremental_run import (
        _issue_ir_r1_source_runtime_permit,
        execute_frozen_ir_r1,
        render_ir_r1_result,
        validate_ir_r1_cli_authority,
    )

    if reviewed_yfinance_live.__name__ != "mrie.sources.yfinance_live":
        _refuse("the reviewed live provider module identity is invalid")
    _finalize_loaded_source_runtime(finder)

    required_modules = (
        "mrie",
        "mrie.errors",
        "mrie.settings",
        "mrie.sources.incremental_run",
        "mrie.sources.yfinance_live",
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
            require_finalized_closure=True,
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
