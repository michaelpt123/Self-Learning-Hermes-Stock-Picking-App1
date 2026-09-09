"""Frozen IR-R1 authority gate and production-shaped incremental publication.

The public gate is deliberately usable before settings, project-root, raw-storage,
client, or network construction.  The expected runtime authority artifact is not
part of IR-I1; until a later reviewed Tier 1 freeze creates it, every real ``RUN``
invocation stops at that first gate.
"""

from __future__ import annotations

import hashlib
import importlib.machinery
import json
import os
import random
import re
import stat
import subprocess
import sys
import time as time_module
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path, PurePosixPath
from types import ModuleType
from typing import Final, Literal, cast
from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator
from pydantic_core import PydanticSerializationError

from mrie.errors import (
    GovernedFileError,
    ImmutableWriteError,
    PathContainmentError,
    ProjectRootError,
    ReparsePointError,
    SourceAccessNotAuthorizedError,
    SourceConfigurationError,
    SourceResponseError,
)
from mrie.paths import (
    AUTHORIZED_ROOT,
    hold_governed_directory,
    hold_governed_directory_inventory,
    inspect_existing_components,
    is_reparse_stat,
    safe_read_bytes,
    validate_project_root,
)
from mrie.settings import Settings
from mrie.sources.acquisition import (
    _GIT_EXECUTABLE,
    _git_environment,
    _git_output,
    _validate_local_git_configuration,
)
from mrie.sources.adapter import parse_yfinance_payload
from mrie.sources.attempt_ledger import (
    ADAPTER_ATTEMPTS_PER_SYMBOL,
    ADAPTER_ATTEMPTS_TOTAL,
    AdapterAttemptReservation,
    AdapterOutcome,
    AttemptLedgerRecoveryKind,
    AttemptLedgerRecoveryState,
    EgressDisposition,
    ImmutableAttemptLedger,
    PublishedAttemptLedgerSummary,
    endpoint_identity_for,
)
from mrie.sources.calendar import XNYSSession, xnys_sessions
from mrie.sources.incremental_acquisition import (
    GovernedIncrementalHistoryClient,
    IncrementalAcquisitionMode,
    IncrementalAcquisitionPlan,
    IncrementalDestinationMode,
    IncrementalRunResult,
    _issue_incremental_run_permit,
    build_incremental_plan,
    run_incremental_acquisition,
)
from mrie.sources.incremental_rehearsal import (
    FROZEN_HISTORY_START,
    RAW_SCHEMA_VERSION,
    ChartReceiptLike,
    IncrementalRawDestination,
    IncrementalRehearsalPolicy,
    InstrumentPublication,
    PendingHistoryLike,
    _build_exact_child_inventory_entries,
    _DeterministicClock,
    _load_published_manifest,
    _PublishedGraph,
)
from mrie.sources.manifests import (
    ChildSnapshotManifest,
    DispositionCounts,
    ImmutableManifestStore,
    ManifestKind,
    ManifestModel,
    PublishedManifest,
    QualityFlagCount,
    QualityManifest,
    QualityMetric,
    QualityRuleDetails,
    QualityRuleResult,
    QualityScope,
    RunManifest,
    RunValidationSummary,
    SnapshotManifest,
    SnapshotPartition,
    YFinanceRequestManifest,
    canonical_manifest_bytes,
    run_manifest_identity,
)
from mrie.sources.models import (
    HistoryRequest,
    ParsedHistory,
    ProviderPage,
    SourceClientMode,
    SourceManifest,
    SourceManifestStatus,
)
from mrie.sources.retry import ProviderFailureKind, ProviderRequestFailure, RetryPolicy
from mrie.sources.security import safe_request_identity
from mrie.sources.storage import ImmutablePayloadStore, StoredPayload
from mrie.sources.universe import (
    CORE_UNIVERSE_SYMBOLS,
    CORE_UNIVERSE_VERSION_ID,
)
from mrie.sources.verification import (
    ADMITTED_RAW_BASELINE_ID,
    ADMITTED_RAW_INVENTORY,
    ADMITTED_RAW_SNAPSHOT_ID,
    AGGREGATE_RULE,
    RawInventoryEntry,
    RawInventoryReport,
    RawUnionInventoryManifest,
    RawVintageInventoryManifest,
    VersionedRawInventoryReport,
    build_raw_union_inventory,
    build_raw_vintage_inventory,
    inventory_raw_tree,
    load_versioned_raw_inventory,
    publish_versioned_raw_inventory,
    raw_inventory_file_identities,
    validate_admitted_live_baseline,
    verify_raw_inventory,
    verify_versioned_raw_inventory,
)
from mrie.sources.yahoo_chart import parse_yahoo_chart_v8, validate_yahoo_chart_v8
from mrie.warehouse import read_database_status

IR_R1_AUTHORITY_RELATIVE_PATH: Final[Path] = Path("docs/manifests/ir_r1_runtime_authority.json")
IR_R1_INDEPENDENT_REVIEW_RELATIVE_PATH: Final[Path] = Path(
    "docs/manifests/ir_r1_independent_review.json"
)
IR_R1_USER_AUTHORIZATION_RELATIVE_PATH: Final[Path] = Path(
    "docs/manifests/ir_r1_user_authorization.json"
)
IR_R1_CURRENT_PHASE_RELATIVE_PATH: Final[Path] = Path("docs/CURRENT_PHASE.md")
IR_R1_LAUNCHER_RELATIVE_PATH: Final[Path] = Path("scripts/ir_r1_run.py")
IR_R1_CONTROLLER_RELATIVE_PATH: Final[Path] = Path("scripts/ir_r1_controller.ps1")
IR_R1_SOURCE_IMPORT_POLICY: Final[Literal["EXACT_TRACKED_PY_SOURCE_ONLY"]] = (
    "EXACT_TRACKED_PY_SOURCE_ONLY"
)
IR_R1_AUTHORITY_SCHEMA_VERSION: Final[str] = "mrie.ir_r1_runtime_authority.v3"
IR_R1_DEPENDENCY_RUNTIME_SCHEMA_VERSION: Final[str] = "mrie.ir_r1_dependency_runtime.v1"
IR_R1_PYTHON_RUNTIME_SCHEMA_VERSION: Final[str] = "mrie.ir_r1_python_runtime.v1"
IR_R1_RUNTIME_CLOSURE_SCHEMA_VERSION: Final[str] = "mrie.ir_r1_runtime_closure.v1"
IR_R1_RUNTIME_CLOSURE_ENTRY_COUNT: Final[int] = 967
IR_R1_RUNTIME_CLOSURE_SHA256: Final[str] = (
    "D39B2B260BAD10750C52860F088182401E8910FA1E8856DC1FD30E25A4F9343E"
)
IR_R1_PYTHON_EXECUTABLE_RELATIVE_PATH: Final[Path] = Path(".venv/Scripts/python.exe")
IR_R1_PYVENV_CONFIG_RELATIVE_PATH: Final[Path] = Path(".venv/pyvenv.cfg")
IR_R1_SITE_PACKAGES_RELATIVE_PATH: Final[Path] = Path(".venv/Lib/site-packages")
IR_R1_VENV_RELATIVE_PATH: Final[Path] = Path(".venv")
IR_R1_REVIEW_SCHEMA_VERSION: Final[str] = "mrie.ir_r1_independent_review.v1"
IR_R1_USER_AUTHORIZATION_SCHEMA_VERSION: Final[str] = "mrie.ir_r1_user_authorization.v1"
IR_R1_ACCEPTED_DESIGN_COMMIT: Final[str] = "5d2252f4e6bfe5b84bece5adacf66037b34b914a"
IR_R1_PARENT_SNAPSHOT_ID: Final[str] = ADMITTED_RAW_SNAPSHOT_ID
IR_R1_PARENT_SNAPSHOT_SHA256: Final[str] = (
    "4CD1702FD4236B70A29104C7367BD82FF84947630D0D00C32AD97C63AEE61CA1"
)
IR_R1_UNIVERSE_SHA256: Final[str] = (
    "9E0F16DF488EC7122927D73BE21F1176BC1869FA04067B9BF27B842CF2278C0B"
)
IR_R1_SOURCE_NAME: Final[str] = "Yahoo Finance via yfinance"
IR_R1_CLIENT_VERSION: Final[str] = "1.7.0"
IR_R1_MAPPING_VERSION: Final[str] = "mrie.yfinance.v1"
IR_R1_ALLOWED_HOSTS: Final[tuple[str, ...]] = ("query2.finance.yahoo.com",)
IR_R1_ALLOWED_PATHS: Final[tuple[str, ...]] = ("/v8/finance/chart/",)
IR_R1_RAW_DESTINATION: Final[str] = "data/raw/yahoo"
IR_R1_INVENTORY_DESTINATION: Final[str] = "data/manifests/raw-inventory"
IR_R1_BASELINE_UNION_ID: Final[str] = "raw-union-admitted-live-baseline-v1"
IR_R1_AUTHORITY_HOOK: Final[
    Literal["GovernedYahooSession.request:egress-reservation-before-super.request"]
] = "GovernedYahooSession.request:egress-reservation-before-super.request"
IR_R1_CODE_IDENTITY_PREFIX: Final[str] = "mrie.ir_r1.incremental_vintage.v1"
_AUTHORITY_BYTES_LIMIT: Final[int] = 64 * 1024
_CURRENT_PHASE_BYTES_LIMIT: Final[int] = 256 * 1024
_SHA256_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[A-F0-9]{64}$")
_COMMIT_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[a-f0-9]{40}$")
_ACTIVE_CHECKPOINT_PREFIX: Final[str] = "**Active checkpoint:**"
_ACTIVE_CHECKPOINT_LINE_PATTERN: Final[re.Pattern[str]] = re.compile(
    r"^\*\*Active checkpoint:\*\*[ \t]+`(?P<identity>[^`\r\n]+)`\.(?:[ \t].*)?$"
)
_ACTIVE_IR_R1_CHECKPOINT_IDENTITY: Final[str] = (
    "IR-R1 — Governed Incremental Refresh Live Retrieval"
)
_IR_R1_BOOTSTRAP_ATTESTATION_SCHEMA: Final[str] = "mrie.ir_r1_bootstrap_attestation.v1"
_IR_R1_BOOTSTRAP_PROFILE_SCHEMA: Final[str] = "mrie.ir_r1_process_start_profile.v1"
_IR_R1_BOOTSTRAP_PROFILE_ENV: Final[str] = "MRIE_IR_R1_BOOTSTRAP_PROFILE_SHA256"
_IR_R1_DIAGNOSTIC_SCOPE_SCHEMA: Final[str] = "mrie.ir_r1_diagnostic_scope.v1"
_IR_R1_DIAGNOSTIC_ROOT_RELATIVE_PATH: Final[Path] = Path("reports/ir-r1-runtime-diagnostics")
_IR_R1_IN_MEMORY_BOOTSTRAP: Final[str] = (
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
_GIT_TREE_ENTRY_PATTERN: Final[re.Pattern[str]] = re.compile(
    r"^(?P<mode>100644|100755) blob (?P<object>[a-f0-9]{40})\t(?P<path>.+)$",
    re.DOTALL,
)
_GIT_STAGE_ENTRY_PATTERN: Final[re.Pattern[str]] = re.compile(
    r"^(?P<mode>100644|100755) (?P<object>[a-f0-9]{40}) 0\t(?P<path>.+)$",
    re.DOTALL,
)
_AUTHORITY_SEAL: Final[object] = object()
_SOURCE_RUNTIME_PERMIT_SEAL: Final[object] = object()
_SYNTHETIC_EXECUTION_PERMIT_SEAL: Final[object] = object()
_WIP_RECOVERY_ANCHOR_SEAL: Final[object] = object()
_IR_R1_SOURCE_RUNTIME_SCHEMA_VERSION: Final[str] = "mrie.ir_r1_source_only_runtime.v4"
_IR_R1_BYTECODE_SUFFIXES: Final[frozenset[str]] = frozenset(
    {
        *(suffix.casefold() for suffix in importlib.machinery.BYTECODE_SUFFIXES),
        ".pyo",
    }
)
_IR_R1_REQUIRED_SOURCE_MODULES: Final[tuple[str, ...]] = (
    "mrie",
    "mrie.errors",
    "mrie.settings",
    "mrie.sources.incremental_run",
    "mrie.sources.yfinance_live",
)
_IR_R1_SYNTHETIC_ROOT_MARKERS: Final[tuple[tuple[str, bytes], ...]] = (
    ("AGENTS.md", b"# MRIE disposable incremental-refresh rehearsal root\n"),
    ("pyproject.toml", b"[project]\nname='mrie-incremental-rehearsal'\n"),
    (
        "docs/ARCHITECTURE_BLUEPRINT.md",
        b"# Disposable MRIE IR-I1 synthetic rehearsal marker\n",
    ),
)
_EASTERN: Final[ZoneInfo] = ZoneInfo("America/New_York")
_IR_R1_MUTABLE_GOVERNANCE_PATHS: Final[frozenset[str]] = frozenset(
    {
        "AGENTS.md",
        "docs/CURRENT_PHASE.md",
        "docs/PROJECT_MEMORY.md",
        "docs/timeline/PROJECT_TIMELINE.md",
        IR_R1_AUTHORITY_RELATIVE_PATH.as_posix(),
        IR_R1_INDEPENDENT_REVIEW_RELATIVE_PATH.as_posix(),
        IR_R1_USER_AUTHORIZATION_RELATIVE_PATH.as_posix(),
    }
)
_IR_R1_EXECUTION_SCOPE_FIELDS: Final[tuple[str, ...]] = (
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
_LIVE_QUALITY_FIELDS: Final[tuple[str, ...]] = (
    "price.open",
    "price.high",
    "price.low",
    "price.close",
    "price.adjusted_close",
    "volume.shares",
    "distribution.cash_per_share",
    "corporate_action.split_factor",
    "capital_gains.raw",
)


class IRR1RetryPolicy(BaseModel):
    """Exact bounded retry policy carried by a future one-run authority."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    max_attempts: Literal[3] = 3
    base_backoff_seconds: float = Field(ge=0.0, le=60.0)
    max_backoff_seconds: float = Field(ge=0.0, le=300.0)
    jitter_seconds: float = Field(ge=0.0, le=10.0)

    @model_validator(mode="after")
    def validate_order(self) -> IRR1RetryPolicy:
        if self.max_backoff_seconds < self.base_backoff_seconds:
            raise ValueError("IR-R1 maximum backoff precedes its base backoff")
        return self


def _scope_json_value(value: object) -> object:
    """Normalize only the closed IR-R1 scope graph to canonical JSON values."""
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json", warnings="error")
    if isinstance(value, datetime):
        return value.astimezone(UTC).isoformat().replace("+00:00", "Z")
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, tuple | list):
        return [_scope_json_value(item) for item in value]
    if isinstance(value, Mapping):
        return {str(key): _scope_json_value(item) for key, item in value.items()}
    if value is None or type(value) in {str, int, float, bool}:
        return value
    raise SourceAccessNotAuthorizedError("The IR-R1 execution scope is not canonical.")


def ir_r1_execution_scope_sha256(values: Mapping[str, object]) -> str:
    """Hash only the externally authorized action, independently of reviewed code."""
    if not isinstance(values, Mapping):
        raise SourceAccessNotAuthorizedError("The IR-R1 execution scope is invalid.")
    missing = tuple(field for field in _IR_R1_EXECUTION_SCOPE_FIELDS if field not in values)
    if missing:
        raise SourceAccessNotAuthorizedError("The IR-R1 execution scope is incomplete.")
    normalized = {
        field: _scope_json_value(values[field]) for field in _IR_R1_EXECUTION_SCOPE_FIELDS
    }
    try:
        payload = json.dumps(
            normalized,
            allow_nan=False,
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise SourceAccessNotAuthorizedError(
            "The IR-R1 execution scope cannot be serialized canonically."
        ) from exc
    return hashlib.sha256(payload).hexdigest().upper()


class IRR1IndependentReviewRecord(BaseModel):
    """Tracked fresh review binding the exact implementation and external scope."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    schema_version: Literal["mrie.ir_r1_independent_review.v1"] = "mrie.ir_r1_independent_review.v1"
    checkpoint_id: Literal["IR-R1"] = "IR-R1"
    review_type: Literal["FRESH_INDEPENDENT_PRE_EXECUTION"] = "FRESH_INDEPENDENT_PRE_EXECUTION"
    decision: Literal["APPROVE"] = "APPROVE"
    accepted_design_commit: Literal["5d2252f4e6bfe5b84bece5adacf66037b34b914a"] = (
        "5d2252f4e6bfe5b84bece5adacf66037b34b914a"
    )
    implementation_commit: str
    implementation_surface_sha256: str
    execution_scope_sha256: str
    complete_gate: Literal["PASS"] = "PASS"
    fixture_rehearsal: Literal["PASS"] = "PASS"
    p1_findings: Literal[0] = 0
    p2_findings: Literal[0] = 0
    p3_findings: Literal[0] = 0
    reviewed_at: datetime

    @field_validator("implementation_commit")
    @classmethod
    def validate_review_commit(cls, value: str) -> str:
        if _COMMIT_PATTERN.fullmatch(value) is None:
            raise ValueError("IR-R1 review implementation commit is invalid")
        return value

    @field_validator("implementation_surface_sha256", "execution_scope_sha256")
    @classmethod
    def validate_review_hash(cls, value: str) -> str:
        if _SHA256_PATTERN.fullmatch(value) is None:
            raise ValueError("IR-R1 review SHA-256 identity is invalid")
        return value

    @field_validator("reviewed_at")
    @classmethod
    def validate_reviewed_at(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("IR-R1 review time must be timezone-aware")
        return value.astimezone(UTC)


class IRR1UserAuthorizationRecord(BaseModel):
    """Tracked user decision binding exactly one external action scope."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    schema_version: Literal["mrie.ir_r1_user_authorization.v1"] = "mrie.ir_r1_user_authorization.v1"
    checkpoint_id: Literal["IR-R1"] = "IR-R1"
    decision: Literal["EXPLICITLY_AUTHORIZED"] = "EXPLICITLY_AUTHORIZED"
    state: Literal["AUTHORIZED_UNCONSUMED"] = "AUTHORIZED_UNCONSUMED"
    action_count: Literal[1] = 1
    execution_scope_sha256: str
    authority_consumption_hook: Literal[
        "GovernedYahooSession.request:egress-reservation-before-super.request"
    ] = IR_R1_AUTHORITY_HOOK
    authorized_at: datetime

    @field_validator("execution_scope_sha256")
    @classmethod
    def validate_authorization_hash(cls, value: str) -> str:
        if _SHA256_PATTERN.fullmatch(value) is None:
            raise ValueError("IR-R1 authorization scope SHA-256 is invalid")
        return value

    @field_validator("authorized_at")
    @classmethod
    def validate_user_authorized_at(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("IR-R1 authorization time must be timezone-aware")
        return value.astimezone(UTC)


class FrozenIRR1Authority(BaseModel):
    """Canonical exact-scope authority record required before a live setting is read."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    schema_version: Literal["mrie.ir_r1_runtime_authority.v3"] = "mrie.ir_r1_runtime_authority.v3"
    checkpoint_id: Literal["IR-R1"] = "IR-R1"
    state: Literal["AUTHORIZED_UNCONSUMED"] = "AUTHORIZED_UNCONSUMED"
    action_count: Literal[1] = 1
    accepted_design_commit: str
    implementation_commit: str
    implementation_surface_sha256: str
    current_phase_sha256: str
    clean_worktree_required: Literal[True] = True
    execution_scope_sha256: str
    authorization_record_path: Literal["docs/manifests/ir_r1_user_authorization.json"] = (
        "docs/manifests/ir_r1_user_authorization.json"
    )
    independent_review_record_path: Literal["docs/manifests/ir_r1_independent_review.json"] = (
        "docs/manifests/ir_r1_independent_review.json"
    )
    authorization_record_sha256: str
    independent_review_record_sha256: str
    command_identity: str = Field(min_length=1, max_length=4_096)
    launcher_relative_path: Literal["scripts/ir_r1_run.py"] = "scripts/ir_r1_run.py"
    launcher_sha256: str
    source_import_policy: Literal["EXACT_TRACKED_PY_SOURCE_ONLY"] = "EXACT_TRACKED_PY_SOURCE_ONLY"
    dependency_runtime_schema_version: Literal["mrie.ir_r1_dependency_runtime.v1"] = (
        "mrie.ir_r1_dependency_runtime.v1"
    )
    python_executable_sha256: str
    dependency_runtime_inventory_sha256: str
    python_runtime_identity_sha256: str
    configuration_fingerprint: str
    dependency_lock_sha256: str
    run_id: str
    snapshot_id: str
    quality_manifest_id: str
    plan_sha256: str
    mode: Literal["RUN"] = "RUN"
    destination: Literal["data/raw/yahoo"] = "data/raw/yahoo"
    inventory_destination: Literal["data/manifests/raw-inventory"] = "data/manifests/raw-inventory"
    provider_id: Literal["yahoo_finance"] = "yahoo_finance"
    client_library: Literal["yfinance"] = "yfinance"
    client_version: Literal["1.7.0"] = "1.7.0"
    source_mapping_version: Literal["mrie.yfinance.v1"] = "mrie.yfinance.v1"
    source_schema_version: Literal["yahoo.finance.chart.v8.raw_json"] = (
        "yahoo.finance.chart.v8.raw_json"
    )
    history_basis: Literal["LATEST_REVISED_HISTORY"] = "LATEST_REVISED_HISTORY"
    licensing_status: Literal["UNKNOWN"] = "UNKNOWN"
    universe_version_id: Literal["mrie.core19.v1"] = "mrie.core19.v1"
    universe_sha256: str
    ordered_symbols: tuple[str, ...]
    first_session: date
    cutoff: date
    request_end: date
    xnys_session_count: int = Field(ge=401)
    allowed_hosts: tuple[str, ...]
    allowed_path_prefixes: tuple[str, ...]
    logical_request_count: Literal[19] = 19
    max_adapter_attempts_per_symbol: Literal[3] = 3
    max_adapter_attempts_total: Literal[57] = 57
    max_http_egresses_total: Literal[57] = 57
    authority_consumption_hook: str = IR_R1_AUTHORITY_HOOK
    read_timeout_seconds: float = Field(gt=0.0, le=60.0)
    max_response_bytes: int = Field(ge=1_024, le=100_000_000)
    max_requests_per_minute: int = Field(ge=1, le=60)
    retry_policy: IRR1RetryPolicy
    disk_cache_policy: Literal["DISABLED_IN_MEMORY_NO_PATH"] = "DISABLED_IN_MEMORY_NO_PATH"
    parent_snapshot_id: str
    parent_snapshot_manifest_sha256: str
    parent_inventory_id: str
    parent_inventory_aggregate_sha256: Literal[
        "E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B"
    ]
    request_manifest_ids: tuple[str, ...]
    authorized_at: datetime

    @field_validator(
        "configuration_fingerprint",
        "dependency_lock_sha256",
        "plan_sha256",
        "implementation_surface_sha256",
        "current_phase_sha256",
        "execution_scope_sha256",
        "authorization_record_sha256",
        "independent_review_record_sha256",
        "launcher_sha256",
        "python_executable_sha256",
        "dependency_runtime_inventory_sha256",
        "python_runtime_identity_sha256",
    )
    @classmethod
    def validate_sha256(cls, value: str) -> str:
        if _SHA256_PATTERN.fullmatch(value) is None:
            raise ValueError("IR-R1 SHA-256 identity must be uppercase hexadecimal")
        return value

    @field_validator("implementation_commit")
    @classmethod
    def validate_commit(cls, value: str) -> str:
        if _COMMIT_PATTERN.fullmatch(value) is None:
            raise ValueError("IR-R1 implementation commit must be full lowercase SHA-1")
        return value

    @field_validator("authorized_at")
    @classmethod
    def validate_authorized_at(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("IR-R1 authorization time must be timezone-aware")
        return value.astimezone(UTC)

    @model_validator(mode="after")
    def validate_frozen_scope(self) -> FrozenIRR1Authority:
        if (
            self.accepted_design_commit != IR_R1_ACCEPTED_DESIGN_COMMIT
            or self.universe_sha256 != IR_R1_UNIVERSE_SHA256
            or self.authority_consumption_hook != IR_R1_AUTHORITY_HOOK
            or self.launcher_relative_path != IR_R1_LAUNCHER_RELATIVE_PATH.as_posix()
            or self.source_import_policy != IR_R1_SOURCE_IMPORT_POLICY
            or self.dependency_runtime_schema_version != IR_R1_DEPENDENCY_RUNTIME_SCHEMA_VERSION
            or self.parent_snapshot_id != ADMITTED_RAW_SNAPSHOT_ID
            or self.parent_snapshot_manifest_sha256 != IR_R1_PARENT_SNAPSHOT_SHA256
            or self.parent_inventory_id != ADMITTED_RAW_BASELINE_ID
        ):
            raise ValueError("IR-R1 accepted design, universe, hook, or parent binding changed")
        if self.ordered_symbols != CORE_UNIVERSE_SYMBOLS:
            raise ValueError("IR-R1 ordered universe is not exact mrie.core19.v1")
        if (
            self.first_session != FROZEN_HISTORY_START
            or self.request_end != self.cutoff + timedelta(days=1)
        ):
            raise ValueError("IR-R1 full-overlap window is not exact")
        if self.allowed_hosts != IR_R1_ALLOWED_HOSTS or (
            self.allowed_path_prefixes != IR_R1_ALLOWED_PATHS
        ):
            raise ValueError("IR-R1 Yahoo host/path scope is not exact")
        if self.snapshot_id != f"snapshot-{self.run_id}" or (
            self.quality_manifest_id != f"quality-{self.run_id}"
        ):
            raise ValueError("IR-R1 terminal manifest identities do not bind the run")
        expected_requests = tuple(
            f"request-{self.run_id}-{symbol.casefold()}" for symbol in CORE_UNIVERSE_SYMBOLS
        )
        if self.request_manifest_ids != expected_requests:
            raise ValueError("IR-R1 request manifest identities are not exact core19")
        if ir_r1_execution_scope_sha256(self.model_dump(mode="python")) != (
            self.execution_scope_sha256
        ):
            raise ValueError("IR-R1 execution-scope SHA-256 does not bind the frozen action")
        plan = build_incremental_plan(
            run_id=self.run_id,
            mode=IncrementalAcquisitionMode.RUN,
            start=self.first_session,
            end=self.request_end,
        )
        if plan.content_sha256 != self.plan_sha256:
            raise ValueError("IR-R1 plan SHA-256 does not bind the frozen request plan")
        sessions = xnys_sessions(self.first_session, self.cutoff)
        if (
            not sessions
            or sessions[0].session_date != self.first_session
            or sessions[-1].session_date != self.cutoff
            or len(sessions) != self.xnys_session_count
        ):
            raise ValueError("IR-R1 XNYS session count does not bind its exact cutoff")
        return self


def canonical_ir_r1_authority_bytes(authority: FrozenIRR1Authority) -> bytes:
    """Return the only accepted exact-byte representation of a runtime authority."""
    if type(authority) is not FrozenIRR1Authority:
        raise SourceAccessNotAuthorizedError("The frozen IR-R1 authority type is invalid.")
    try:
        validated = FrozenIRR1Authority.model_validate(
            authority.model_dump(mode="python", warnings="error"), strict=True
        )
    except (PydanticSerializationError, TypeError, ValidationError, ValueError) as exc:
        raise SourceAccessNotAuthorizedError("The frozen IR-R1 authority is invalid.") from exc
    return json.dumps(
        validated.model_dump(mode="json"),
        allow_nan=False,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def _canonical_ir_r1_record_bytes[RecordT: BaseModel](
    record: RecordT,
    record_type: type[RecordT],
    *,
    label: str,
) -> bytes:
    if type(record) is not record_type:
        raise SourceAccessNotAuthorizedError(f"The frozen IR-R1 {label} type is invalid.")
    try:
        validated = record_type.model_validate(
            record.model_dump(mode="python", warnings="error"), strict=True
        )
        return json.dumps(
            validated.model_dump(mode="json"),
            allow_nan=False,
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
    except (PydanticSerializationError, TypeError, ValidationError, ValueError) as exc:
        raise SourceAccessNotAuthorizedError(f"The frozen IR-R1 {label} is invalid.") from exc


def canonical_ir_r1_review_bytes(record: IRR1IndependentReviewRecord) -> bytes:
    """Return the only accepted exact-byte independent-review representation."""
    return _canonical_ir_r1_record_bytes(
        record,
        IRR1IndependentReviewRecord,
        label="independent review record",
    )


def canonical_ir_r1_user_authorization_bytes(
    record: IRR1UserAuthorizationRecord,
) -> bytes:
    """Return the only accepted exact-byte user-authorization representation."""
    return _canonical_ir_r1_record_bytes(
        record,
        IRR1UserAuthorizationRecord,
        label="user authorization record",
    )


@dataclass(frozen=True, slots=True)
class TrackedIRR1Governance:
    """Verified tracked records plus the immutable reviewed implementation surface."""

    head_commit: str
    implementation_surface_sha256: str
    current_phase_sha256: str
    review_record: IRR1IndependentReviewRecord
    review_record_sha256: str
    authorization_record: IRR1UserAuthorizationRecord
    authorization_record_sha256: str


@dataclass(frozen=True, slots=True)
class ValidatedIRR1Authority:
    """Exact authority bytes and plan retained across the pre-settings gate."""

    authority: FrozenIRR1Authority
    content_sha256: str
    canonical_bytes: bytes
    source_path: Path | None
    plan: IncrementalAcquisitionPlan
    governance: TrackedIRR1Governance | None
    _seal: object


@dataclass(frozen=True, slots=True)
class IRR1SourceRuntimePermit:
    """Opaque capability issued only inside an exact attested launcher runtime."""

    run_id: str
    authority_sha256: str
    launcher_sha256: str
    bootstrap_attestation_sha256: str
    inventory_sha256: str
    dependency_runtime_schema_version: str
    python_executable_sha256: str
    dependency_runtime_inventory_sha256: str
    python_runtime_identity_sha256: str
    finder: object
    _seal: object


@dataclass(frozen=True, slots=True)
class IRR1SyntheticExecutionPermit:
    """Opaque capability binding test-only injection to one disposable root."""

    root: Path
    root_device: int
    root_inode: int
    authority_sha256: str
    _seal: object


def _ir_r1_launcher_process_argv(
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
        _IR_R1_IN_MEMORY_BOOTSTRAP,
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


def _ir_r1_bootstrap_profile_sha256(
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
        "schema_version": _IR_R1_BOOTSTRAP_PROFILE_SCHEMA,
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


def _ir_r1_diagnostic_token(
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
    """Derive the exact filesystem-safe diagnostic namespace for one launch scope."""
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
        "schema_version": _IR_R1_DIAGNOSTIC_SCOPE_SCHEMA,
    }
    canonical = json.dumps(
        document,
        allow_nan=False,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest().upper()


def _ir_r1_bootstrap_attestation_sha256(
    *,
    active_argv: tuple[str, ...],
    base_executable: str,
    entry_argv: tuple[str, ...],
    flags: tuple[int, int, int, bool],
    launcher_byte_count: int,
    launcher_path: Path,
    launcher_sha256: str,
    original_argv: tuple[str, ...],
    post_pop_environment: Mapping[str, str],
    profile_environment: Mapping[str, str],
    profile_sha256: str,
    python_executable: Path,
    working_directory: Path,
) -> str:
    document = {
        "active_argv": active_argv,
        "base_executable": base_executable,
        "entry_argv": entry_argv,
        "flags": flags,
        "launcher_byte_count": launcher_byte_count,
        "launcher_path": str(launcher_path),
        "launcher_stdin_sha256": launcher_sha256,
        "original_argv": original_argv,
        "post_pop_environment": tuple(sorted(post_pop_environment.items())),
        "profile_environment": tuple(sorted(profile_environment.items())),
        "profile_marker_sha256": profile_sha256,
        "process_profile_sha256": profile_sha256,
        "python_executable": os.path.normcase(os.path.abspath(python_executable)),
        "schema_version": _IR_R1_BOOTSTRAP_ATTESTATION_SCHEMA,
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


def _exact_cli_command(
    *,
    launcher_sha256: str,
    python_executable_sha256: str,
    dependency_runtime_inventory_sha256: str,
    python_runtime_identity_sha256: str,
    cutoff: date,
    run_id: str,
    destination: str,
    json_output: bool,
) -> str:
    if any(
        _SHA256_PATTERN.fullmatch(value) is None
        for value in (
            launcher_sha256,
            python_executable_sha256,
            dependency_runtime_inventory_sha256,
            python_runtime_identity_sha256,
        )
    ):
        raise SourceAccessNotAuthorizedError("An IR-R1 runtime SHA-256 is invalid.")

    def powershell_literal(value: str) -> str:
        if type(value) is not str or not value or "\r" in value or "\n" in value:
            raise SourceAccessNotAuthorizedError(
                "The IR-R1 external launcher command contains an invalid value."
            )
        return "'" + value.replace("'", "''") + "'"

    python_executable = AUTHORIZED_ROOT / ".venv/Scripts/python.exe"
    launcher_path = AUTHORIZED_ROOT / IR_R1_LAUNCHER_RELATIVE_PATH
    controller_path = AUTHORIZED_ROOT / IR_R1_CONTROLLER_RELATIVE_PATH
    try:
        controller_bytes = controller_path.read_bytes()
        controller_bytes.decode("utf-8", errors="strict")
    except (OSError, UnicodeError) as exc:
        raise SourceAccessNotAuthorizedError(
            "The IR-R1 external launcher controller is invalid."
        ) from exc
    if not controller_bytes or len(controller_bytes) > 128 * 1024:
        raise SourceAccessNotAuthorizedError("The IR-R1 external launcher controller is invalid.")
    controller_sha256 = hashlib.sha256(controller_bytes).hexdigest().upper()
    launcher_hash_literal = powershell_literal(launcher_sha256)
    python_hash_literal = powershell_literal(python_executable_sha256)
    process_argv = _ir_r1_launcher_process_argv(
        launcher_path=launcher_path,
        launcher_sha256=launcher_sha256,
        python_executable_sha256=python_executable_sha256,
        dependency_runtime_inventory_sha256=dependency_runtime_inventory_sha256,
        python_runtime_identity_sha256=python_runtime_identity_sha256,
        cutoff=cutoff.isoformat(),
        run_id=run_id,
        destination=destination,
        json_output=json_output,
    )
    process_arguments = subprocess.list2cmdline(process_argv)
    profile_sha256 = _ir_r1_bootstrap_profile_sha256(
        python_executable=python_executable,
        launcher_path=launcher_path,
        working_directory=AUTHORIZED_ROOT,
        process_arguments=process_arguments,
    )
    diagnostic_token = _ir_r1_diagnostic_token(
        controller_sha256=controller_sha256,
        launcher_sha256=launcher_sha256,
        python_executable_sha256=python_executable_sha256,
        dependency_runtime_inventory_sha256=dependency_runtime_inventory_sha256,
        python_runtime_identity_sha256=python_runtime_identity_sha256,
        cutoff=cutoff.isoformat(),
        run_id=run_id,
        destination=destination,
        json_output=json_output,
    )
    command = (
        "& {$ErrorActionPreference='Stop';"
        f"$w={powershell_literal(str(AUTHORIZED_ROOT))};"
        "$p=Join-Path $w '.venv\\Scripts\\python.exe';"
        "$l=Join-Path $w 'scripts\\ir_r1_run.py';"
        f"$x={powershell_literal(diagnostic_token)};"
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
        "$c=Join-Path $w 'scripts\\ir_r1_controller.ps1';"
        "$b=[IO.File]::ReadAllBytes($c);$g='CONTROLLER_HASH';"
        "$s=[Security.Cryptography.SHA256]::Create();"
        "try{$h=([BitConverter]::ToString($s.ComputeHash($b))).Replace('-','')}"
        "finally{$s.Dispose()};"
        f"if($h-cne{powershell_literal(controller_sha256)})"
        "{throw 'IR-R1 controller hash'};"
        "$g='CONTROLLER_DECODE';"
        "$u=[Text.UTF8Encoding]::new($false,$true).GetString($b);"
        "$g='CONTROLLER_INVOKE';"
        "&([scriptblock]::Create($u)) "
        f"$p {python_hash_literal} $l {launcher_hash_literal} "
        f"{powershell_literal(process_arguments)} "
        "$w "
        f"{powershell_literal(profile_sha256)} $x"
        "}catch{if($null-ne$n){try{q 'TERMINAL' 'FAIL' 'terminal'}catch{}};throw}"
    )
    return command + "}"


def _validate_latest_prior_session(cutoff: date, now: datetime) -> None:
    if type(now) is not datetime or now.tzinfo is None or now.utcoffset() is None:
        raise SourceAccessNotAuthorizedError("The IR-R1 authority gate clock is invalid.")
    prior_date = now.astimezone(_EASTERN).date() - timedelta(days=1)
    sessions = xnys_sessions(prior_date - timedelta(days=14), prior_date)
    if not sessions or sessions[-1].session_date != cutoff:
        raise SourceAccessNotAuthorizedError(
            "The frozen IR-R1 cutoff is not the latest completed XNYS session no later than "
            "the prior trading day."
        )


def _same_lexical_path(first: Path, second: Path) -> bool:
    try:
        return os.path.normcase(os.path.abspath(first)) == os.path.normcase(os.path.abspath(second))
    except (OSError, TypeError, ValueError):
        return False


def _read_governance_candidate(
    path: Path,
    root: Path,
    *,
    label: str,
    max_bytes: int = _AUTHORITY_BYTES_LIMIT,
) -> bytes:
    """Read one exact in-root governance file through the governed byte reader."""
    try:
        inspect_existing_components(path, root)
        info = os.lstat(path)
        if (
            is_reparse_stat(info)
            or not stat.S_ISREG(info.st_mode)
            or info.st_nlink != 1
            or info.st_size > max_bytes
        ):
            raise SourceAccessNotAuthorizedError(f"The frozen IR-R1 {label} artifact is invalid.")
        payload = safe_read_bytes(path, root)
    except FileNotFoundError:
        raise SourceAccessNotAuthorizedError(
            f"RUN is not authorized: the frozen IR-R1 {label} artifact is absent."
        ) from None
    except SourceAccessNotAuthorizedError:
        raise
    except (GovernedFileError, OSError, PathContainmentError, ReparsePointError) as exc:
        raise SourceAccessNotAuthorizedError(
            f"The frozen IR-R1 {label} artifact cannot be read safely."
        ) from exc
    if len(payload) != info.st_size:
        raise SourceAccessNotAuthorizedError(
            f"The frozen IR-R1 {label} artifact changed during the gate."
        )
    return payload


def _read_authority_candidate(path: Path, root: Path) -> bytes:
    """Read only the exact in-root authority file through the governed byte reader."""
    return _read_governance_candidate(path, root, label="runtime authority")


def _read_current_phase_candidate(path: Path, root: Path) -> bytes:
    """Read the exact in-root phase record with a bounded governed byte reader."""
    return _read_governance_candidate(
        path,
        root,
        label="CURRENT_PHASE",
        max_bytes=_CURRENT_PHASE_BYTES_LIMIT,
    )


def _validate_ir_r1_current_phase_bytes(
    payload: bytes,
    *,
    expected_sha256: str,
) -> str:
    """Bind exact phase bytes to one anchored active IR-R1 checkpoint declaration."""
    if (
        type(payload) is not bytes
        or not payload
        or len(payload) > _CURRENT_PHASE_BYTES_LIMIT
        or _SHA256_PATTERN.fullmatch(expected_sha256) is None
    ):
        raise SourceAccessNotAuthorizedError("The IR-R1 CURRENT_PHASE binding is invalid.")
    observed_sha256 = hashlib.sha256(payload).hexdigest().upper()
    if observed_sha256 != expected_sha256:
        raise SourceAccessNotAuthorizedError(
            "The tracked CURRENT_PHASE bytes do not match frozen IR-R1 authority."
        )
    try:
        decoded = payload.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SourceAccessNotAuthorizedError(
            "The tracked CURRENT_PHASE bytes are not strict UTF-8."
        ) from exc
    declarations = tuple(
        line for line in decoded.splitlines() if line.startswith(_ACTIVE_CHECKPOINT_PREFIX)
    )
    if decoded.count(_ACTIVE_CHECKPOINT_PREFIX) != 1 or len(declarations) != 1:
        raise SourceAccessNotAuthorizedError(
            "CURRENT_PHASE must declare exactly one active implementation checkpoint."
        )
    matched = _ACTIVE_CHECKPOINT_LINE_PATTERN.fullmatch(declarations[0])
    if matched is None or (matched.group("identity") != _ACTIVE_IR_R1_CHECKPOINT_IDENTITY):
        raise SourceAccessNotAuthorizedError("CURRENT_PHASE does not unambiguously activate IR-R1.")
    return observed_sha256


@dataclass(frozen=True, slots=True)
class _GitTreeEntry:
    mode: str
    object_id: str
    path: str


def _git_tree_entries(root: Path, git_dir: Path, commit: str) -> dict[str, _GitTreeEntry]:
    if _COMMIT_PATTERN.fullmatch(commit) is None:
        raise SourceAccessNotAuthorizedError("The reviewed IR-R1 commit is invalid.")
    output = _git_output(root, git_dir, "ls-tree", "-r", "-z", "--full-tree", commit)
    entries: dict[str, _GitTreeEntry] = {}
    for raw_entry in (item for item in output.split("\0") if item):
        matched = _GIT_TREE_ENTRY_PATTERN.fullmatch(raw_entry)
        if matched is None:
            raise SourceAccessNotAuthorizedError(
                "The IR-R1 Git tree contains an unsupported entry."
            )
        path = matched.group("path")
        if (
            not path
            or path.startswith("/")
            or "\\" in path
            or any(part in {"", ".", ".."} for part in path.split("/"))
            or any(ord(character) < 32 for character in path)
            or path in entries
        ):
            raise SourceAccessNotAuthorizedError(
                "The IR-R1 Git tree contains an unsafe or duplicate path."
            )
        entries[path] = _GitTreeEntry(
            mode=matched.group("mode"),
            object_id=matched.group("object"),
            path=path,
        )
    if not entries:
        raise SourceAccessNotAuthorizedError("The reviewed IR-R1 Git tree is empty.")
    return entries


def _git_blob_bytes(root: Path, git_dir: Path, object_id: str) -> bytes:
    if _COMMIT_PATTERN.fullmatch(object_id) is None:
        raise SourceAccessNotAuthorizedError("The reviewed IR-R1 Git blob is invalid.")
    try:
        completed = subprocess.run(
            [
                _GIT_EXECUTABLE,
                "--no-pager",
                "--literal-pathspecs",
                f"--git-dir={git_dir}",
                f"--work-tree={root}",
                "-c",
                "core.fsmonitor=false",
                "-c",
                f"core.hooksPath={os.devnull}",
                "-c",
                f"core.excludesFile={os.devnull}",
                "-c",
                f"core.attributesFile={os.devnull}",
                "-c",
                "credential.helper=",
                "-c",
                "diff.external=",
                "cat-file",
                "blob",
                object_id,
            ],
            cwd=root,
            check=False,
            capture_output=True,
            env=_git_environment(),
        )
    except OSError as exc:
        raise SourceAccessNotAuthorizedError(
            "The reviewed IR-R1 Git blob could not be read."
        ) from exc
    if completed.returncode != 0:
        raise SourceAccessNotAuthorizedError("The reviewed IR-R1 Git blob could not be read.")
    return completed.stdout


def _git_blob_sha1(payload: bytes) -> str:
    header = f"blob {len(payload)}\0".encode("ascii")
    return hashlib.sha1(header + payload, usedforsecurity=False).hexdigest()


def _implementation_surface_sha256(
    root: Path,
    git_dir: Path,
    entries: Mapping[str, _GitTreeEntry],
) -> str:
    surface: list[dict[str, object]] = []
    for path in sorted(entries):
        entry = entries[path]
        payload = _git_blob_bytes(root, git_dir, entry.object_id)
        if _git_blob_sha1(payload) != entry.object_id:
            raise SourceAccessNotAuthorizedError(
                "The reviewed IR-R1 Git blob identity did not verify."
            )
        surface.append(
            {
                "byte_count": len(payload),
                "mode": entry.mode,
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
    return hashlib.sha256(canonical).hexdigest().upper()


def _parse_canonical_governance_record[RecordT: BaseModel](
    payload: bytes,
    record_type: type[RecordT],
    canonicalizer: Callable[[RecordT], bytes],
    *,
    label: str,
) -> RecordT:
    try:
        record = record_type.model_validate_json(payload, strict=True)
    except (ValidationError, ValueError) as exc:
        raise SourceAccessNotAuthorizedError(
            f"The frozen IR-R1 {label} artifact is invalid."
        ) from exc
    if canonicalizer(record) != payload:
        raise SourceAccessNotAuthorizedError(f"The frozen IR-R1 {label} artifact is not canonical.")
    return record


def _validate_tracked_ir_r1_governance(
    root: Path,
    authority: FrozenIRR1Authority,
    authority_payload: bytes,
) -> TrackedIRR1Governance:
    """Prove runtime records and the active phase are tracked and exact."""
    validated_root = validate_project_root(root)
    git_dir = validated_root / ".git"
    reread_authority = _read_governance_candidate(
        validated_root / IR_R1_AUTHORITY_RELATIVE_PATH,
        validated_root,
        label="runtime authority",
    )
    if reread_authority != authority_payload:
        raise SourceAccessNotAuthorizedError(
            "The frozen IR-R1 runtime authority changed during tracked verification."
        )
    current_phase_payload = _read_current_phase_candidate(
        validated_root / IR_R1_CURRENT_PHASE_RELATIVE_PATH,
        validated_root,
    )
    current_phase_sha256 = _validate_ir_r1_current_phase_bytes(
        current_phase_payload,
        expected_sha256=authority.current_phase_sha256,
    )
    runtime_record_paths = {
        IR_R1_AUTHORITY_RELATIVE_PATH.as_posix(): reread_authority,
        IR_R1_INDEPENDENT_REVIEW_RELATIVE_PATH.as_posix(): _read_governance_candidate(
            validated_root / IR_R1_INDEPENDENT_REVIEW_RELATIVE_PATH,
            validated_root,
            label="independent review",
        ),
        IR_R1_USER_AUTHORIZATION_RELATIVE_PATH.as_posix(): _read_governance_candidate(
            validated_root / IR_R1_USER_AUTHORIZATION_RELATIVE_PATH,
            validated_root,
            label="user authorization",
        ),
    }
    expected_paths = {
        **runtime_record_paths,
        IR_R1_CURRENT_PHASE_RELATIVE_PATH.as_posix(): current_phase_payload,
    }
    review_payload = expected_paths[IR_R1_INDEPENDENT_REVIEW_RELATIVE_PATH.as_posix()]
    authorization_payload = expected_paths[IR_R1_USER_AUTHORIZATION_RELATIVE_PATH.as_posix()]
    review = _parse_canonical_governance_record(
        review_payload,
        IRR1IndependentReviewRecord,
        canonical_ir_r1_review_bytes,
        label="independent review",
    )
    authorization = _parse_canonical_governance_record(
        authorization_payload,
        IRR1UserAuthorizationRecord,
        canonical_ir_r1_user_authorization_bytes,
        label="user authorization",
    )
    review_sha256 = hashlib.sha256(review_payload).hexdigest().upper()
    authorization_sha256 = hashlib.sha256(authorization_payload).hexdigest().upper()
    if (
        review_sha256 != authority.independent_review_record_sha256
        or authorization_sha256 != authority.authorization_record_sha256
        or review.implementation_commit != authority.implementation_commit
        or review.implementation_surface_sha256 != authority.implementation_surface_sha256
        or review.execution_scope_sha256 != authority.execution_scope_sha256
        or authorization.execution_scope_sha256 != authority.execution_scope_sha256
        or authorization.authority_consumption_hook != authority.authority_consumption_hook
        or authorization.authorized_at != authority.authorized_at
        or review.reviewed_at > authorization.authorized_at
    ):
        raise SourceAccessNotAuthorizedError(
            "The tracked IR-R1 review, authorization, and runtime authority do not reconcile."
        )

    try:
        with (
            hold_governed_directory(validated_root, validated_root),
            hold_governed_directory_inventory(
                git_dir,
                validated_root,
                recursive=True,
                hold_regular_files=True,
            ),
        ):
            if _validate_local_git_configuration(validated_root) != git_dir:
                raise SourceAccessNotAuthorizedError(
                    "The IR-R1 Git directory is outside the governed root."
                )
            if (
                Path(_git_output(validated_root, git_dir, "rev-parse", "--show-toplevel"))
                != validated_root
                or Path(_git_output(validated_root, git_dir, "rev-parse", "--absolute-git-dir"))
                != git_dir
            ):
                raise SourceAccessNotAuthorizedError("The IR-R1 Git worktree identity is invalid.")
            if (
                _git_output(validated_root, git_dir, "rev-parse", "--is-inside-work-tree") != "true"
                or _git_output(validated_root, git_dir, "branch", "--show-current") != "main"
                or _git_output(validated_root, git_dir, "remote")
            ):
                raise SourceAccessNotAuthorizedError(
                    "IR-R1 requires the isolated local main worktree with no Git remote."
                )
            staged_output = _git_output(validated_root, git_dir, "ls-files", "--stage", "-z")
            staged_entries = tuple(item for item in staged_output.split("\0") if item)
            staged_paths: list[str] = []
            for item in staged_entries:
                match = _GIT_STAGE_ENTRY_PATTERN.fullmatch(item)
                if match is None:
                    raise SourceAccessNotAuthorizedError(
                        "IR-R1 requires only regular tracked Git files."
                    )
                staged_paths.append(match.group("path"))
            flags_output = _git_output(validated_root, git_dir, "ls-files", "-v", "-z")
            flag_entries = tuple(item for item in flags_output.split("\0") if item)
            if not flag_entries or any(not item.startswith("H ") for item in flag_entries):
                raise SourceAccessNotAuthorizedError(
                    "IR-R1 prohibits hidden tracked-file index flags."
                )
            tracked_paths = tuple(item[2:] for item in flag_entries)
            if (
                not staged_paths
                or len(set(staged_paths)) != len(staged_paths)
                or set(staged_paths) != set(tracked_paths)
            ):
                raise SourceAccessNotAuthorizedError(
                    "IR-R1 tracked Git file inventories do not reconcile."
                )
            ignored_output = _git_output(
                validated_root,
                git_dir,
                "ls-files",
                "--cached",
                "--ignored",
                "--exclude-standard",
                "-z",
            )
            ignored_tracked = {item for item in ignored_output.split("\0") if item}
            if ignored_tracked.intersection(expected_paths):
                raise SourceAccessNotAuthorizedError(
                    "IR-R1 governance records cannot occupy ignored Git paths."
                )
            status_arguments = (
                "status",
                "--porcelain=v1",
                "--untracked-files=all",
                "--ignore-submodules=all",
            )
            if _git_output(validated_root, git_dir, *status_arguments):
                raise SourceAccessNotAuthorizedError("IR-R1 requires a clean committed worktree.")
            head = _git_output(validated_root, git_dir, "rev-parse", "HEAD").casefold()
            implementation_commit = authority.implementation_commit
            if (
                head == implementation_commit
                or _git_output(validated_root, git_dir, "cat-file", "-t", implementation_commit)
                != "commit"
                or _git_output(
                    validated_root,
                    git_dir,
                    "merge-base",
                    implementation_commit,
                    head,
                ).casefold()
                != implementation_commit
            ):
                raise SourceAccessNotAuthorizedError(
                    "The reviewed IR-R1 implementation is not a strict ancestor of governance."
                )
            implementation_tree = _git_tree_entries(validated_root, git_dir, implementation_commit)
            head_tree = _git_tree_entries(validated_root, git_dir, head)
            if any(path in implementation_tree for path in runtime_record_paths):
                raise SourceAccessNotAuthorizedError(
                    "IR-R1 runtime records must postdate the reviewed implementation."
                )
            implementation_surface = {
                path: entry
                for path, entry in implementation_tree.items()
                if path not in _IR_R1_MUTABLE_GOVERNANCE_PATHS
            }
            head_surface = {
                path: entry
                for path, entry in head_tree.items()
                if path not in _IR_R1_MUTABLE_GOVERNANCE_PATHS
            }
            if implementation_surface != head_surface:
                raise SourceAccessNotAuthorizedError(
                    "IR-R1 runtime code, configuration, or lock differs from review."
                )
            launcher_entry = implementation_surface.get(IR_R1_LAUNCHER_RELATIVE_PATH.as_posix())
            if (
                launcher_entry is None
                or hashlib.sha256(
                    _git_blob_bytes(validated_root, git_dir, launcher_entry.object_id)
                )
                .hexdigest()
                .upper()
                != authority.launcher_sha256
            ):
                raise SourceAccessNotAuthorizedError(
                    "IR-R1 reviewed source-only launcher identity does not match runtime."
                )
            surface_sha256 = _implementation_surface_sha256(
                validated_root,
                git_dir,
                implementation_surface,
            )
            if surface_sha256 != authority.implementation_surface_sha256:
                raise SourceAccessNotAuthorizedError(
                    "IR-R1 reviewed implementation-surface SHA-256 does not match runtime."
                )
            for path, entry in head_surface.items():
                candidate = validated_root / Path(path)
                info = os.lstat(candidate)
                payload = safe_read_bytes(candidate, validated_root)
                if (
                    is_reparse_stat(info)
                    or not stat.S_ISREG(info.st_mode)
                    or info.st_nlink != 1
                    or _git_blob_sha1(payload) != entry.object_id
                ):
                    raise SourceAccessNotAuthorizedError(
                        "IR-R1 runtime working bytes differ from the reviewed implementation."
                    )
            for path, payload in expected_paths.items():
                record_entry = head_tree.get(path)
                if (
                    record_entry is None
                    or record_entry.mode != "100644"
                    or path not in tracked_paths
                    or _git_blob_sha1(payload) != record_entry.object_id
                ):
                    raise SourceAccessNotAuthorizedError(
                        "IR-R1 governance records are untracked, stale, or changed."
                    )
            if (
                _git_output(validated_root, git_dir, "rev-parse", "HEAD").casefold() != head
                or _git_output(validated_root, git_dir, *status_arguments)
                or _git_output(validated_root, git_dir, "ls-files", "-v", "-z") != flags_output
                or _git_output(validated_root, git_dir, "ls-files", "--stage", "-z")
                != staged_output
            ):
                raise SourceAccessNotAuthorizedError(
                    "IR-R1 Git evidence changed during runtime verification."
                )
    except SourceAccessNotAuthorizedError:
        raise
    except (GovernedFileError, OSError, PathContainmentError, SourceConfigurationError) as exc:
        raise SourceAccessNotAuthorizedError(
            "The tracked IR-R1 governance root could not be verified safely."
        ) from exc
    return TrackedIRR1Governance(
        head_commit=head,
        implementation_surface_sha256=surface_sha256,
        current_phase_sha256=current_phase_sha256,
        review_record=review,
        review_record_sha256=review_sha256,
        authorization_record=authorization,
        authorization_record_sha256=authorization_sha256,
    )


def _validate_live_current_phase_binding(validated: ValidatedIRR1Authority) -> None:
    """Freshly bind live phase bytes to the same tracked HEAD at each live gate."""
    authority = _require_validated_authority(validated)
    governance = validated.governance
    if validated.source_path is None:
        return
    if governance is None:
        raise SourceAccessNotAuthorizedError(
            "A live IR-R1 authority lacks tracked CURRENT_PHASE evidence."
        )
    root = validate_project_root(AUTHORIZED_ROOT)
    git_dir = root / ".git"
    payload = _read_current_phase_candidate(root / IR_R1_CURRENT_PHASE_RELATIVE_PATH, root)
    observed_sha256 = _validate_ir_r1_current_phase_bytes(
        payload,
        expected_sha256=authority.current_phase_sha256,
    )
    head = _git_output(root, git_dir, "rev-parse", "HEAD").casefold()
    if head != governance.head_commit:
        raise SourceAccessNotAuthorizedError(
            "The tracked CURRENT_PHASE governance commit changed after authority validation."
        )
    entry = _git_tree_entries(root, git_dir, head).get(IR_R1_CURRENT_PHASE_RELATIVE_PATH.as_posix())
    if (
        entry is None
        or entry.mode != "100644"
        or _git_blob_bytes(root, git_dir, entry.object_id) != payload
        or _git_blob_sha1(payload) != entry.object_id
        or observed_sha256 != governance.current_phase_sha256
    ):
        raise SourceAccessNotAuthorizedError(
            "The live CURRENT_PHASE bytes are missing, stale, or not the exact tracked HEAD blob."
        )


def validate_ir_r1_cli_authority(
    *,
    cutoff_text: str,
    run_id: str,
    destination: str,
    json_output: bool,
    now: datetime,
    authority_bytes: bytes | None = None,
    authority_path: Path | None = None,
) -> ValidatedIRR1Authority:
    """Validate exact RUN authority before any settings or raw path is inspected."""
    if authority_bytes is None:
        expected_root = AUTHORIZED_ROOT
        expected_path = expected_root / IR_R1_AUTHORITY_RELATIVE_PATH
        if authority_path is not None and (
            type(authority_path) is not Path
            or not _same_lexical_path(authority_path, expected_path)
        ):
            raise SourceAccessNotAuthorizedError(
                "RUN authority may be read only from the exact authorized MRIE root."
            )
        selected = expected_path
        payload = _read_authority_candidate(selected, expected_root)
        source_path: Path | None = selected
    else:
        if type(authority_bytes) is not bytes or authority_path is not None:
            raise SourceAccessNotAuthorizedError("Injected IR-R1 authority input is invalid.")
        payload = authority_bytes
        source_path = None
    if not payload or len(payload) > _AUTHORITY_BYTES_LIMIT:
        raise SourceAccessNotAuthorizedError("The frozen IR-R1 authority bytes are invalid.")
    try:
        authority = FrozenIRR1Authority.model_validate_json(payload, strict=True)
    except (ValidationError, ValueError) as exc:
        raise SourceAccessNotAuthorizedError(
            "The frozen IR-R1 runtime authority artifact is invalid."
        ) from exc
    canonical = canonical_ir_r1_authority_bytes(authority)
    if canonical != payload:
        raise SourceAccessNotAuthorizedError(
            "The frozen IR-R1 runtime authority artifact is not canonical."
        )
    try:
        cutoff = date.fromisoformat(cutoff_text)
    except (TypeError, ValueError):
        raise SourceAccessNotAuthorizedError(
            "The RUN cutoff does not match the frozen IR-R1 authority."
        ) from None
    if (
        type(cutoff_text) is not str
        or cutoff_text != cutoff.isoformat()
        or type(run_id) is not str
        or type(destination) is not str
        or type(json_output) is not bool
        or authority.cutoff != cutoff
        or authority.run_id != run_id
        or authority.destination != destination
        or authority.command_identity
        != _exact_cli_command(
            launcher_sha256=authority.launcher_sha256,
            python_executable_sha256=authority.python_executable_sha256,
            dependency_runtime_inventory_sha256=(authority.dependency_runtime_inventory_sha256),
            python_runtime_identity_sha256=authority.python_runtime_identity_sha256,
            cutoff=cutoff,
            run_id=run_id,
            destination=destination,
            json_output=json_output,
        )
    ):
        raise SourceAccessNotAuthorizedError(
            "The RUN command does not match the frozen IR-R1 authority."
        )
    if authority.authorized_at > now.astimezone(UTC):
        raise SourceAccessNotAuthorizedError("The frozen IR-R1 authorization time is invalid.")
    plan = build_incremental_plan(
        run_id=run_id,
        mode=IncrementalAcquisitionMode.RUN,
        start=FROZEN_HISTORY_START,
        end=cutoff + timedelta(days=1),
    )
    if plan.content_sha256 != authority.plan_sha256:
        raise SourceAccessNotAuthorizedError("The RUN plan does not match its frozen authority.")
    canonical_hash = hashlib.sha256(canonical).hexdigest().upper()
    governance = (
        None
        if source_path is None
        else _validate_tracked_ir_r1_governance(
            AUTHORIZED_ROOT,
            authority,
            canonical,
        )
    )
    return ValidatedIRR1Authority(
        authority=authority,
        content_sha256=canonical_hash,
        canonical_bytes=canonical,
        source_path=source_path,
        plan=plan,
        governance=governance,
        _seal=_AUTHORITY_SEAL,
    )


def _require_validated_authority(value: ValidatedIRR1Authority) -> FrozenIRR1Authority:
    if (
        type(value) is not ValidatedIRR1Authority
        or value._seal is not _AUTHORITY_SEAL
        or type(value.authority) is not FrozenIRR1Authority
        or canonical_ir_r1_authority_bytes(value.authority) != value.canonical_bytes
        or hashlib.sha256(value.canonical_bytes).hexdigest().upper() != value.content_sha256
        or value.plan.content_sha256 != value.authority.plan_sha256
        or ((value.source_path is None) != (value.governance is None))
    ):
        raise SourceAccessNotAuthorizedError("The validated IR-R1 authority changed.")
    return value.authority


def _resolved_root(path: Path) -> Path:
    try:
        return Path(os.path.abspath(path)).resolve(strict=True)
    except OSError as exc:
        raise SourceAccessNotAuthorizedError(
            "The IR-R1 execution root cannot be resolved safely."
        ) from exc


def _is_production_root(path: Path) -> bool:
    return os.path.normcase(str(_resolved_root(path))) == os.path.normcase(
        str(_resolved_root(AUTHORIZED_ROOT))
    )


def _validate_synthetic_root(path: Path) -> tuple[Path, os.stat_result]:
    try:
        root = validate_project_root(path)
        production = _resolved_root(AUTHORIZED_ROOT)
        canonical_root = os.path.normcase(str(root))
        canonical_production = os.path.normcase(str(production))
        common = os.path.commonpath((canonical_root, canonical_production))
        if common in {canonical_root, canonical_production}:
            raise SourceAccessNotAuthorizedError(
                "An IR-R1 synthetic root must be disjoint from the production root."
            )
        for relative, expected in _IR_R1_SYNTHETIC_ROOT_MARKERS:
            if safe_read_bytes(root / relative, root) != expected:
                raise SourceAccessNotAuthorizedError(
                    "The IR-R1 synthetic root markers are not authenticated."
                )
        root_stat = os.lstat(root)
    except SourceAccessNotAuthorizedError:
        raise
    except (
        GovernedFileError,
        OSError,
        PathContainmentError,
        ProjectRootError,
    ) as exc:
        raise SourceAccessNotAuthorizedError(
            "The IR-R1 synthetic root cannot be authenticated."
        ) from exc
    if is_reparse_stat(root_stat) or not stat.S_ISDIR(root_stat.st_mode):
        raise SourceAccessNotAuthorizedError("The IR-R1 synthetic root identity is invalid.")
    return root, root_stat


def _issue_ir_r1_synthetic_execution_permit(
    root: Path,
    authority: ValidatedIRR1Authority,
) -> IRR1SyntheticExecutionPermit:
    """Authenticate one disposable non-production root for injected test clients."""
    _require_validated_authority(authority)
    if authority.source_path is not None or authority.governance is not None:
        raise SourceAccessNotAuthorizedError(
            "Tracked production authority cannot issue a synthetic execution permit."
        )
    validated_root, root_stat = _validate_synthetic_root(root)
    return IRR1SyntheticExecutionPermit(
        root=validated_root,
        root_device=root_stat.st_dev,
        root_inode=root_stat.st_ino,
        authority_sha256=authority.content_sha256,
        _seal=_SYNTHETIC_EXECUTION_PERMIT_SEAL,
    )


def _validate_ir_r1_synthetic_execution_permit(
    root: Path,
    authority: ValidatedIRR1Authority,
    permit: IRR1SyntheticExecutionPermit | None,
) -> None:
    _require_validated_authority(authority)
    if (
        type(permit) is not IRR1SyntheticExecutionPermit
        or permit._seal is not _SYNTHETIC_EXECUTION_PERMIT_SEAL
        or permit.authority_sha256 != authority.content_sha256
        or authority.source_path is not None
        or authority.governance is not None
    ):
        raise SourceAccessNotAuthorizedError(
            "Injected IR-R1 clients require an exact synthetic execution permit."
        )
    validated_root, root_stat = _validate_synthetic_root(permit.root)
    if (
        os.path.normcase(str(validated_root)) != os.path.normcase(str(_resolved_root(root)))
        or root_stat.st_dev != permit.root_device
        or root_stat.st_ino != permit.root_inode
    ):
        raise SourceAccessNotAuthorizedError("The IR-R1 synthetic execution root identity changed.")


@dataclass(frozen=True, slots=True)
class _IRR1DependencyRuntimeAttestation:
    schema_version: str
    inventory: tuple[tuple[str, int, str], ...]
    inventory_sha256: str
    python_executable_sha256: str
    python_identity_sha256: str


def _ir_r1_runtime_metadata_identity(
    metadata: os.stat_result,
) -> tuple[int, int, int, int, int, int]:
    return (
        metadata.st_mode,
        metadata.st_dev,
        metadata.st_ino,
        metadata.st_size,
        metadata.st_nlink,
        metadata.st_mtime_ns,
    )


def _ir_r1_runtime_directory_metadata_identity(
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


def _ir_r1_runtime_directory_identity(path: Path) -> tuple[int, int]:
    try:
        metadata = os.lstat(path)
    except OSError as exc:
        raise SourceAccessNotAuthorizedError(
            "An IR-R1 dependency runtime directory cannot be inspected."
        ) from exc
    if not stat.S_ISDIR(metadata.st_mode) or is_reparse_stat(metadata):
        raise SourceAccessNotAuthorizedError(
            "An IR-R1 dependency runtime directory is not direct and regular."
        )
    return metadata.st_dev, metadata.st_ino


def _ir_r1_dependency_tree_snapshot(
    project_root: Path,
    tree_root: Path,
) -> tuple[
    tuple[Path, ...],
    tuple[tuple[str, str, int, int, int, int, int, int], ...],
]:
    try:
        tree_root.relative_to(project_root)
    except ValueError as exc:
        raise SourceAccessNotAuthorizedError(
            "The IR-R1 dependency runtime tree escapes the project root."
        ) from exc
    pending = [tree_root]
    files: list[Path] = []
    snapshots: dict[str, tuple[str, int, int, int, int, int, int]] = {}
    casefold_paths: dict[str, str] = {}

    def remember(relative: str, kind: str, metadata: os.stat_result) -> None:
        folded = relative.casefold()
        prior_path = casefold_paths.get(folded)
        if prior_path is not None and prior_path != relative:
            raise SourceAccessNotAuthorizedError(
                "The IR-R1 dependency runtime contains a case-fold path collision."
            )
        casefold_paths[folded] = relative
        metadata_identity = (
            _ir_r1_runtime_directory_metadata_identity(metadata)
            if kind == "DIRECTORY"
            else _ir_r1_runtime_metadata_identity(metadata)
        )
        identity = (kind, *metadata_identity)
        prior_identity = snapshots.get(relative)
        if prior_identity is not None and prior_identity != identity:
            raise SourceAccessNotAuthorizedError(
                "An IR-R1 dependency runtime entry changed during enumeration."
            )
        snapshots[relative] = identity

    while pending:
        directory = pending.pop()
        try:
            before = os.lstat(directory)
            relative_directory = directory.relative_to(project_root).as_posix()
        except (OSError, ValueError) as exc:
            raise SourceAccessNotAuthorizedError(
                "An IR-R1 dependency runtime directory cannot be inspected."
            ) from exc
        if not stat.S_ISDIR(before.st_mode) or is_reparse_stat(before):
            raise SourceAccessNotAuthorizedError(
                "An IR-R1 dependency runtime directory is not direct and regular."
            )
        remember(relative_directory, "DIRECTORY", before)
        try:
            with os.scandir(directory) as iterator:
                entries = tuple(iterator)
        except OSError as exc:
            raise SourceAccessNotAuthorizedError(
                "The IR-R1 dependency runtime cannot be enumerated."
            ) from exc
        for entry in sorted(entries, key=lambda item: (item.name.casefold(), item.name)):
            try:
                metadata = entry.stat(follow_symlinks=False)
                path = Path(entry.path)
                relative = path.relative_to(project_root).as_posix()
            except (OSError, ValueError) as exc:
                raise SourceAccessNotAuthorizedError(
                    "An IR-R1 dependency runtime entry cannot be inspected."
                ) from exc
            if is_reparse_stat(metadata):
                raise SourceAccessNotAuthorizedError(
                    "The IR-R1 dependency runtime contains a reparse point."
                )
            if stat.S_ISDIR(metadata.st_mode):
                try:
                    direct_metadata = os.lstat(path)
                except OSError as exc:
                    raise SourceAccessNotAuthorizedError(
                        "An IR-R1 dependency runtime directory cannot be inspected."
                    ) from exc
                if not stat.S_ISDIR(direct_metadata.st_mode) or is_reparse_stat(direct_metadata):
                    raise SourceAccessNotAuthorizedError(
                        "An IR-R1 dependency runtime directory is not direct and regular."
                    )
                remember(relative, "DIRECTORY", direct_metadata)
                pending.append(path)
            elif stat.S_ISREG(metadata.st_mode):
                try:
                    direct_metadata = os.lstat(path)
                except OSError as exc:
                    raise SourceAccessNotAuthorizedError(
                        "An IR-R1 dependency runtime file cannot be inspected."
                    ) from exc
                if (
                    not stat.S_ISREG(direct_metadata.st_mode)
                    or is_reparse_stat(direct_metadata)
                    or direct_metadata.st_nlink != 1
                ):
                    raise SourceAccessNotAuthorizedError(
                        "An IR-R1 dependency runtime file has an unsafe hard-link identity."
                    )
                remember(relative, "FILE", direct_metadata)
                files.append(path)
            else:
                raise SourceAccessNotAuthorizedError(
                    "The IR-R1 dependency runtime contains a special file."
                )
        try:
            after = os.lstat(directory)
        except OSError as exc:
            raise SourceAccessNotAuthorizedError(
                "An IR-R1 dependency runtime directory changed during enumeration."
            ) from exc
        if (
            not stat.S_ISDIR(after.st_mode)
            or is_reparse_stat(after)
            or _ir_r1_runtime_directory_metadata_identity(before)
            != _ir_r1_runtime_directory_metadata_identity(after)
        ):
            raise SourceAccessNotAuthorizedError(
                "An IR-R1 dependency runtime directory changed during enumeration."
            )
    ordered_files = tuple(sorted(files, key=lambda path: path.relative_to(project_root).as_posix()))
    ordered_snapshot = tuple(
        (relative, *identity)
        for relative, identity in sorted(snapshots.items(), key=lambda item: item[0])
    )
    return ordered_files, ordered_snapshot


def _read_ir_r1_unique_runtime_file(path: Path, root: Path) -> bytes:
    try:
        path.relative_to(root)
        before = os.lstat(path)
        if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1 or is_reparse_stat(before):
            raise SourceAccessNotAuthorizedError(
                "An IR-R1 dependency runtime file lacks a unique regular identity."
            )
        payload = path.read_bytes()
        after = os.lstat(path)
    except SourceAccessNotAuthorizedError:
        raise
    except (OSError, ValueError) as exc:
        raise SourceAccessNotAuthorizedError(
            "An IR-R1 dependency runtime file cannot be read safely."
        ) from exc
    if (
        _ir_r1_runtime_metadata_identity(before) != _ir_r1_runtime_metadata_identity(after)
        or after.st_size != len(payload)
        or after.st_nlink != 1
        or not stat.S_ISREG(after.st_mode)
        or is_reparse_stat(after)
    ):
        raise SourceAccessNotAuthorizedError(
            "An IR-R1 dependency runtime file changed during verification."
        )
    return payload


def _canonical_ir_r1_dependency_inventory_sha256(
    inventory: tuple[tuple[str, int, str], ...],
) -> str:
    canonical: list[dict[str, object]] = []
    paths: list[str] = []
    folded_paths: set[str] = set()
    required_fixed = {
        IR_R1_PYTHON_EXECUTABLE_RELATIVE_PATH.as_posix(),
        IR_R1_PYVENV_CONFIG_RELATIVE_PATH.as_posix(),
    }
    venv_prefix = IR_R1_VENV_RELATIVE_PATH.as_posix() + "/"
    for entry in inventory:
        if type(entry) is not tuple or len(entry) != 3:
            raise SourceAccessNotAuthorizedError(
                "An IR-R1 dependency runtime inventory entry is invalid."
            )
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
            or _SHA256_PATTERN.fullmatch(sha256) is None
            or relative.casefold() in folded_paths
        ):
            raise SourceAccessNotAuthorizedError(
                "An IR-R1 dependency runtime inventory entry is invalid or ambiguous."
            )
        folded_paths.add(relative.casefold())
        paths.append(relative)
        canonical.append({"path": relative, "byte_count": byte_count, "sha256": sha256})
    if paths != sorted(paths) or set(required_fixed) - set(paths):
        raise SourceAccessNotAuthorizedError(
            "The IR-R1 dependency runtime inventory is incomplete or non-canonical."
        )
    payload = json.dumps(
        {
            "schema_version": IR_R1_DEPENDENCY_RUNTIME_SCHEMA_VERSION,
            "files": canonical,
        },
        allow_nan=False,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest().upper()


def _ir_r1_python_runtime_identity_sha256(
    root: Path,
    inventory: tuple[tuple[str, int, str], ...],
) -> str:
    expected_executable = root / IR_R1_PYTHON_EXECUTABLE_RELATIVE_PATH
    try:
        current_executable = Path(os.path.abspath(sys.executable))
    except (OSError, TypeError, ValueError) as exc:
        raise SourceAccessNotAuthorizedError(
            "The IR-R1 Python runtime executable identity is invalid."
        ) from exc
    if not _same_lexical_path(current_executable, expected_executable):
        raise SourceAccessNotAuthorizedError(
            "The IR-R1 Python runtime is outside the project-local executable."
        )
    by_path = {relative: (byte_count, sha256) for relative, byte_count, sha256 in inventory}
    executable = by_path.get(IR_R1_PYTHON_EXECUTABLE_RELATIVE_PATH.as_posix())
    pyvenv = by_path.get(IR_R1_PYVENV_CONFIG_RELATIVE_PATH.as_posix())
    implementation = sys.implementation
    implementation_version = implementation.version
    if (
        executable is None
        or pyvenv is None
        or implementation.name != "cpython"
        or type(implementation.cache_tag) is not str
        or not implementation.cache_tag
    ):
        raise SourceAccessNotAuthorizedError("The IR-R1 Python runtime identity is incomplete.")
    identity = {
        "schema_version": IR_R1_PYTHON_RUNTIME_SCHEMA_VERSION,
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
            "path": IR_R1_PYTHON_EXECUTABLE_RELATIVE_PATH.as_posix(),
            "byte_count": executable[0],
            "sha256": executable[1],
        },
        "pyvenv_config": {
            "path": IR_R1_PYVENV_CONFIG_RELATIVE_PATH.as_posix(),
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


def _attest_ir_r1_dependency_runtime(root: Path) -> _IRR1DependencyRuntimeAttestation:
    if not isinstance(root, Path) or not root.is_absolute():
        raise SourceAccessNotAuthorizedError("The IR-R1 dependency runtime root is invalid.")
    root_identity = _ir_r1_runtime_directory_identity(root)
    venv_root = root / IR_R1_VENV_RELATIVE_PATH
    files, tree_before = _ir_r1_dependency_tree_snapshot(root, venv_root)
    folded = [path.relative_to(root).as_posix().casefold() for path in files]
    if len(folded) != len(set(folded)):
        raise SourceAccessNotAuthorizedError(
            "The IR-R1 dependency runtime contains a case-fold path collision."
        )
    inventory = tuple(
        (
            path.relative_to(root).as_posix(),
            len(payload),
            hashlib.sha256(payload).hexdigest().upper(),
        )
        for path in files
        for payload in (_read_ir_r1_unique_runtime_file(path, root),)
    )
    files_after, tree_after = _ir_r1_dependency_tree_snapshot(root, venv_root)
    if (
        _ir_r1_runtime_directory_identity(root) != root_identity
        or tree_after != tree_before
        or tuple(path.relative_to(root).as_posix() for path in files_after)
        != tuple(path.relative_to(root).as_posix() for path in files)
    ):
        raise SourceAccessNotAuthorizedError(
            "The IR-R1 dependency runtime changed during verification."
        )
    inventory_sha256 = _canonical_ir_r1_dependency_inventory_sha256(inventory)
    by_path = {relative: sha256 for relative, _byte_count, sha256 in inventory}
    python_executable_sha256 = by_path[IR_R1_PYTHON_EXECUTABLE_RELATIVE_PATH.as_posix()]
    return _IRR1DependencyRuntimeAttestation(
        schema_version=IR_R1_DEPENDENCY_RUNTIME_SCHEMA_VERSION,
        inventory=inventory,
        inventory_sha256=inventory_sha256,
        python_executable_sha256=python_executable_sha256,
        python_identity_sha256=_ir_r1_python_runtime_identity_sha256(root, inventory),
    )


def _retained_ir_r1_dependency_identity(
    finder: object,
    *,
    schema_version: str,
    inventory_sha256: str,
    python_executable_sha256: str,
    python_identity_sha256: str,
) -> tuple[str, str, str, str, int]:
    """Validate the launcher's retained snapshot without scanning or hashing it again."""
    validator = getattr(finder, "mrie_validate_dependency_runtime", None)
    if not callable(validator):
        raise SourceAccessNotAuthorizedError(
            "The retained IR-R1 dependency runtime validator is absent."
        )
    observed = validator()
    expected = (
        schema_version,
        inventory_sha256,
        python_executable_sha256,
        python_identity_sha256,
        1,
    )
    if observed != expected:
        raise SourceAccessNotAuthorizedError(
            "The verified IR-R1 dependency runtime changed after attestation."
        )
    closure_validator = getattr(finder, "mrie_validate_runtime_closure", None)
    expected_closure = (
        IR_R1_RUNTIME_CLOSURE_SCHEMA_VERSION,
        IR_R1_RUNTIME_CLOSURE_SHA256,
        IR_R1_RUNTIME_CLOSURE_ENTRY_COUNT,
    )
    if not callable(closure_validator) or closure_validator() != expected_closure:
        raise SourceAccessNotAuthorizedError(
            "The finalized IR-R1 runtime closure is absent or changed."
        )
    return expected


def _module_name_for_source_path(path: str) -> str:
    relative = PurePosixPath(path)
    if (
        not path.startswith("src/mrie/")
        or not path.endswith(".py")
        or relative.as_posix() != path
        or ".." in relative.parts
    ):
        raise SourceAccessNotAuthorizedError("The IR-R1 source-runtime inventory is invalid.")
    module_parts = list(relative.parts[2:])
    is_package = module_parts[-1] == "__init__.py"
    name_parts = module_parts[:-1] if is_package else [*module_parts[:-1], module_parts[-1][:-3]]
    if any(not part.isidentifier() for part in name_parts):
        raise SourceAccessNotAuthorizedError("The IR-R1 source-runtime module identity is invalid.")
    return ".".join(("mrie", *name_parts))


def _validate_ir_r1_source_runtime_environment(
    permit: IRR1SourceRuntimePermit,
    *,
    required_modules: tuple[str, ...],
) -> None:
    """Re-attest the exact finder, inventory, launcher, and loaded MRIE modules."""

    _require_ir_r1_isolated_interpreter()
    if not sys.meta_path or sys.meta_path[0] is not permit.finder:
        raise SourceAccessNotAuthorizedError("The verified IR-R1 source-only finder was displaced.")
    finder = permit.finder
    observed_dependency_runtime = _retained_ir_r1_dependency_identity(
        finder,
        schema_version=permit.dependency_runtime_schema_version,
        inventory_sha256=permit.dependency_runtime_inventory_sha256,
        python_executable_sha256=permit.python_executable_sha256,
        python_identity_sha256=permit.python_runtime_identity_sha256,
    )
    if (
        permit.dependency_runtime_schema_version != IR_R1_DEPENDENCY_RUNTIME_SCHEMA_VERSION
        or observed_dependency_runtime[-1] != 1
        or getattr(finder, "mrie_dependency_runtime_schema_version", None)
        != permit.dependency_runtime_schema_version
        or getattr(finder, "mrie_python_executable_sha256", None) != permit.python_executable_sha256
        or getattr(finder, "mrie_dependency_runtime_inventory_sha256", None)
        != permit.dependency_runtime_inventory_sha256
        or getattr(finder, "mrie_python_runtime_identity_sha256", None)
        != permit.python_runtime_identity_sha256
    ):
        raise SourceAccessNotAuthorizedError(
            "The verified IR-R1 dependency runtime changed after attestation."
        )
    if (
        getattr(finder, "mrie_source_only_schema_version", None)
        != _IR_R1_SOURCE_RUNTIME_SCHEMA_VERSION
        or getattr(finder, "mrie_source_only_launcher_sha256", None) != permit.launcher_sha256
        or getattr(finder, "mrie_bootstrap_attestation_sha256", None)
        != permit.bootstrap_attestation_sha256
        or getattr(finder, "mrie_source_only_inventory_sha256", None) != permit.inventory_sha256
    ):
        raise SourceAccessNotAuthorizedError(
            "The verified IR-R1 source-only finder identity changed."
        )
    inventory = getattr(finder, "mrie_source_only_inventory", None)
    attestations = getattr(finder, "mrie_source_only_attestations", None)
    if type(inventory) is not tuple or not isinstance(attestations, Mapping):
        raise SourceAccessNotAuthorizedError("The verified IR-R1 source-only inventory is absent.")
    canonical_files: list[dict[str, object]] = []
    expected_by_module: dict[str, tuple[str, str, str, str, str, str]] = {}
    observed_paths: list[str] = []
    for entry in inventory:
        if type(entry) is not tuple or len(entry) != 3:
            raise SourceAccessNotAuthorizedError(
                "The verified IR-R1 source-only inventory is invalid."
            )
        relative, byte_count, source_sha256 = entry
        if (
            type(relative) is not str
            or type(byte_count) is not int
            or byte_count < 0
            or type(source_sha256) is not str
            or _SHA256_PATTERN.fullmatch(source_sha256) is None
        ):
            raise SourceAccessNotAuthorizedError(
                "The verified IR-R1 source-only inventory is invalid."
            )
        module_name = _module_name_for_source_path(relative)
        if relative in observed_paths or module_name in expected_by_module:
            raise SourceAccessNotAuthorizedError(
                "The verified IR-R1 source-only inventory is ambiguous."
            )
        attestation = (
            _IR_R1_SOURCE_RUNTIME_SCHEMA_VERSION,
            IR_R1_LAUNCHER_RELATIVE_PATH.as_posix(),
            permit.launcher_sha256,
            permit.inventory_sha256,
            relative,
            source_sha256,
        )
        if attestations.get(module_name) != attestation:
            raise SourceAccessNotAuthorizedError(
                "The verified IR-R1 module inventory attestation changed."
            )
        expected_by_module[module_name] = attestation
        observed_paths.append(relative)
        canonical_files.append(
            {
                "path": relative,
                "byte_count": byte_count,
                "sha256": source_sha256,
            }
        )
    if observed_paths != sorted(observed_paths) or set(attestations) != set(expected_by_module):
        raise SourceAccessNotAuthorizedError(
            "The verified IR-R1 source-only inventory is not canonical."
        )
    computed_inventory_sha256 = (
        hashlib.sha256(
            json.dumps(
                canonical_files,
                allow_nan=False,
                ensure_ascii=False,
                separators=(",", ":"),
                sort_keys=True,
            ).encode("utf-8")
        )
        .hexdigest()
        .upper()
    )
    if computed_inventory_sha256 != permit.inventory_sha256:
        raise SourceAccessNotAuthorizedError(
            "The verified IR-R1 source-only inventory hash changed."
        )

    main_module = sys.modules.get("__main__")
    if type(main_module) is not ModuleType:
        raise SourceAccessNotAuthorizedError("The exact IR-R1 launcher runtime is absent.")
    main_namespace = vars(main_module)
    launcher_file = main_namespace.get("__file__")
    launcher_byte_count = main_namespace.get("__launcher_byte_count__")
    launcher_stdin_sha256 = main_namespace.get("__launcher_stdin_sha256__")
    bootstrap_attestation_sha256 = main_namespace.get("__mrie_ir_r1_bootstrap_attestation_sha256__")
    stage_zero = main_namespace.get("__mrie_ir_r1_stage_zero__")
    launcher_path = AUTHORIZED_ROOT / IR_R1_LAUNCHER_RELATIVE_PATH
    launcher_payload = safe_read_bytes(launcher_path, AUTHORIZED_ROOT)
    original_argv = getattr(sys, "orig_argv", None)
    active_argv = getattr(sys, "argv", None)
    base_executable = getattr(sys, "_base_executable", None)
    flags = (
        sys.flags.isolated,
        sys.flags.no_site,
        sys.flags.dont_write_bytecode,
        bool(getattr(sys.flags, "safe_path", False)),
    )
    if type(stage_zero) is not tuple or len(stage_zero) != 10:
        raise SourceAccessNotAuthorizedError("The retained IR-R1 bootstrap attestation is invalid.")
    environment_snapshot = stage_zero[5]
    if type(environment_snapshot) is not tuple or any(
        type(item) is not tuple
        or len(item) != 2
        or type(item[0]) is not str
        or type(item[1]) is not str
        for item in environment_snapshot
    ):
        raise SourceAccessNotAuthorizedError("The retained IR-R1 bootstrap environment is invalid.")
    environment_by_name = {name.casefold(): value for name, value in environment_snapshot}
    active_environment_by_name = {name.casefold(): value for name, value in os.environ.items()}
    expected_environment_names = {
        _IR_R1_BOOTSTRAP_PROFILE_ENV.casefold(),
        "systemroot",
        "windir",
    }
    try:
        current_executable = Path(os.path.abspath(sys.executable))
        current_working_directory = Path(os.path.abspath(os.getcwd()))
    except (OSError, TypeError, ValueError) as exc:
        raise SourceAccessNotAuthorizedError(
            "The retained IR-R1 bootstrap process identity is invalid."
        ) from exc
    if (
        type(original_argv) is not list
        or type(active_argv) is not list
        or type(base_executable) is not str
        or not base_executable
        or not os.path.isabs(base_executable)
        or not original_argv
        or original_argv[0] != base_executable
        or not active_argv
        or active_argv[0] != "-c"
        or tuple(original_argv[1:])
        != (
            "-I",
            "-S",
            "-B",
            "-P",
            "-c",
            _IR_R1_IN_MEMORY_BOOTSTRAP,
            str(launcher_path),
            *tuple(active_argv[1:]),
        )
        or not _same_lexical_path(
            current_executable,
            AUTHORIZED_ROOT / IR_R1_PYTHON_EXECUTABLE_RELATIVE_PATH,
        )
        or not _same_lexical_path(current_working_directory, AUTHORIZED_ROOT)
        or main_namespace.get("__name__") != "__main__"
        or stage_zero[0] != _IR_R1_BOOTSTRAP_ATTESTATION_SCHEMA
        or stage_zero[1] != tuple(original_argv)
        or stage_zero[2] != ("-c", str(launcher_path), *tuple(active_argv[1:]))
        or stage_zero[3] != flags
        or type(stage_zero[4]) is not str
        or _SHA256_PATTERN.fullmatch(stage_zero[4]) is None
        or len(environment_by_name) != len(environment_snapshot)
        or set(environment_by_name) != expected_environment_names
        or set(active_environment_by_name) != {"systemroot", "windir"}
        or environment_by_name[_IR_R1_BOOTSTRAP_PROFILE_ENV.casefold()] != stage_zero[4]
        or active_environment_by_name
        != {
            "systemroot": environment_by_name["systemroot"],
            "windir": environment_by_name["windir"],
        }
        or not os.path.isabs(environment_by_name["systemroot"])
        or not _same_lexical_path(
            Path(environment_by_name["systemroot"]),
            Path(environment_by_name["windir"]),
        )
        or stage_zero[6] != str(AUTHORIZED_ROOT)
        or stage_zero[7] != str(launcher_path)
        or stage_zero[8] != launcher_byte_count
        or stage_zero[9] != permit.launcher_sha256
    ):
        raise SourceAccessNotAuthorizedError("The retained IR-R1 bootstrap attestation changed.")
    process_argv = tuple(original_argv[1:])
    computed_profile_sha256 = _ir_r1_bootstrap_profile_sha256(
        python_executable=current_executable,
        launcher_path=launcher_path,
        working_directory=AUTHORIZED_ROOT,
        process_arguments=subprocess.list2cmdline(process_argv),
    )
    if stage_zero[4] != computed_profile_sha256:
        raise SourceAccessNotAuthorizedError(
            "The retained IR-R1 bootstrap process profile changed."
        )
    computed_bootstrap_attestation_sha256 = _ir_r1_bootstrap_attestation_sha256(
        active_argv=tuple(active_argv),
        base_executable=base_executable,
        entry_argv=stage_zero[2],
        flags=flags,
        launcher_byte_count=launcher_byte_count,
        launcher_path=launcher_path,
        launcher_sha256=permit.launcher_sha256,
        original_argv=tuple(original_argv),
        post_pop_environment=active_environment_by_name,
        profile_environment=environment_by_name,
        profile_sha256=computed_profile_sha256,
        python_executable=current_executable,
        working_directory=AUTHORIZED_ROOT,
    )
    if (
        type(launcher_file) is not str
        or not _same_lexical_path(Path(launcher_file), launcher_path)
        or type(launcher_byte_count) is not int
        or launcher_byte_count != len(launcher_payload)
        or launcher_stdin_sha256 != permit.launcher_sha256
        or bootstrap_attestation_sha256 != computed_bootstrap_attestation_sha256
        or computed_bootstrap_attestation_sha256 != permit.bootstrap_attestation_sha256
        or _IR_R1_BOOTSTRAP_PROFILE_ENV in os.environ
        or hashlib.sha256(launcher_payload).hexdigest().upper() != permit.launcher_sha256
    ):
        raise SourceAccessNotAuthorizedError(
            "The exact IR-R1 launcher identity changed after attestation."
        )

    loaded_mrie: set[str] = set()
    for module_name, candidate in tuple(sys.modules.items()):
        if type(module_name) is not str or (
            module_name != "mrie" and not module_name.startswith("mrie.")
        ):
            continue
        loaded_mrie.add(module_name)
        if type(candidate) is not ModuleType:
            raise SourceAccessNotAuthorizedError(
                "A loaded IR-R1 module has an invalid runtime identity."
            )
        namespace = vars(candidate)
        module_file = namespace.get("__file__")
        spec = namespace.get("__spec__")
        if type(module_file) is not str or type(spec) is not importlib.machinery.ModuleSpec:
            raise SourceAccessNotAuthorizedError(
                "A loaded IR-R1 module lacks an exact source-only origin."
            )
        expected_attestation = expected_by_module.get(module_name)
        loader = spec.loader
        origin = spec.origin
        if (
            expected_attestation is None
            or type(origin) is not str
            or not _same_lexical_path(Path(module_file), Path(origin))
            or not _same_lexical_path(
                Path(module_file),
                AUTHORIZED_ROOT / Path(PurePosixPath(expected_attestation[4])),
            )
            or getattr(loader, "mrie_source_only_attestation", None) != expected_attestation
        ):
            raise SourceAccessNotAuthorizedError(
                "A loaded IR-R1 module lacks exact source-only attestation."
            )
    if not set(required_modules).issubset(loaded_mrie):
        raise SourceAccessNotAuthorizedError("A required IR-R1 source-only module is absent.")
    if not sys.meta_path or sys.meta_path[0] is not finder:
        raise SourceAccessNotAuthorizedError(
            "The verified IR-R1 source-only finder changed during validation."
        )


def _require_ir_r1_isolated_interpreter() -> None:
    if (
        sys.flags.isolated != 1
        or sys.flags.no_site != 1
        or sys.flags.dont_write_bytecode != 1
        or not bool(getattr(sys.flags, "safe_path", False))
        or "sitecustomize" in sys.modules
        or "usercustomize" in sys.modules
    ):
        raise SourceAccessNotAuthorizedError(
            "IR-R1 requires its exact isolated source-only interpreter."
        )


def _issue_ir_r1_source_runtime_permit(
    authority: ValidatedIRR1Authority,
    *,
    launcher_sha256: str,
    bootstrap_attestation_sha256: str,
    inventory_sha256: str,
    dependency_runtime_inventory_sha256: str,
    python_executable_sha256: str,
    python_runtime_identity_sha256: str,
) -> IRR1SourceRuntimePermit:
    """Issue the official live-runtime capability after internal attestation."""
    frozen = _require_validated_authority(authority)
    if (
        frozen.launcher_sha256 != launcher_sha256
        or _SHA256_PATTERN.fullmatch(bootstrap_attestation_sha256) is None
        or _SHA256_PATTERN.fullmatch(inventory_sha256) is None
        or frozen.dependency_runtime_schema_version != IR_R1_DEPENDENCY_RUNTIME_SCHEMA_VERSION
        or frozen.python_executable_sha256 != python_executable_sha256
        or frozen.dependency_runtime_inventory_sha256 != dependency_runtime_inventory_sha256
        or frozen.python_runtime_identity_sha256 != python_runtime_identity_sha256
        or not sys.meta_path
        or getattr(sys.meta_path[0], "mrie_bootstrap_attestation_sha256", None)
        != bootstrap_attestation_sha256
    ):
        raise SourceAccessNotAuthorizedError("The IR-R1 source-runtime permit request is invalid.")
    permit = IRR1SourceRuntimePermit(
        run_id=frozen.run_id,
        authority_sha256=authority.content_sha256,
        launcher_sha256=launcher_sha256,
        bootstrap_attestation_sha256=bootstrap_attestation_sha256,
        inventory_sha256=inventory_sha256,
        dependency_runtime_schema_version=frozen.dependency_runtime_schema_version,
        python_executable_sha256=python_executable_sha256,
        dependency_runtime_inventory_sha256=dependency_runtime_inventory_sha256,
        python_runtime_identity_sha256=python_runtime_identity_sha256,
        finder=sys.meta_path[0],
        _seal=_SOURCE_RUNTIME_PERMIT_SEAL,
    )
    _validate_live_current_phase_binding(authority)
    _validate_ir_r1_source_runtime_environment(
        permit,
        required_modules=_IR_R1_REQUIRED_SOURCE_MODULES,
    )
    return permit


def _validate_ir_r1_source_runtime_permit(
    authority: ValidatedIRR1Authority,
    permit: IRR1SourceRuntimePermit | None,
    *,
    required_modules: tuple[str, ...] = _IR_R1_REQUIRED_SOURCE_MODULES,
) -> None:
    frozen = _require_validated_authority(authority)
    if (
        type(permit) is not IRR1SourceRuntimePermit
        or permit._seal is not _SOURCE_RUNTIME_PERMIT_SEAL
        or permit.run_id != frozen.run_id
        or permit.authority_sha256 != authority.content_sha256
        or permit.launcher_sha256 != frozen.launcher_sha256
        or _SHA256_PATTERN.fullmatch(permit.bootstrap_attestation_sha256) is None
        or _SHA256_PATTERN.fullmatch(permit.inventory_sha256) is None
        or permit.dependency_runtime_schema_version != frozen.dependency_runtime_schema_version
        or permit.python_executable_sha256 != frozen.python_executable_sha256
        or permit.dependency_runtime_inventory_sha256 != frozen.dependency_runtime_inventory_sha256
        or permit.python_runtime_identity_sha256 != frozen.python_runtime_identity_sha256
    ):
        raise SourceAccessNotAuthorizedError(
            "IR-R1 production execution requires its exact source-runtime permit."
        )
    _validate_live_current_phase_binding(authority)
    _validate_ir_r1_source_runtime_environment(
        permit,
        required_modules=required_modules,
    )


@dataclass(slots=True)
class _RuntimeValidatedIRR1Client:
    """Re-attest executable dependency bytes at the last pre-egress boundary."""

    client: GovernedIncrementalHistoryClient[PendingHistoryLike]
    authority: ValidatedIRR1Authority
    permit: IRR1SourceRuntimePermit

    @property
    def mode(self) -> SourceClientMode:
        return self.client.mode

    def fetch_governed(
        self,
        request: HistoryRequest,
        adapter_reservation: AdapterAttemptReservation,
    ) -> PendingHistoryLike:
        _validate_ir_r1_source_runtime_permit(
            self.authority,
            self.permit,
            required_modules=(
                *_IR_R1_REQUIRED_SOURCE_MODULES,
                "mrie.sources.yfinance_live",
            ),
        )
        return self.client.fetch_governed(request, adapter_reservation)

    def close(self) -> None:
        close = getattr(self.client, "close", None)
        if callable(close):
            close()


@dataclass(frozen=True, slots=True)
class ReceivedResponseAttempt:
    """One exact returned response and its immutable source evidence."""

    adapter_reservation: AdapterAttemptReservation
    request_manifest: PublishedManifest
    source_manifest: PublishedManifest
    source_model: SourceManifest
    stored_raw: StoredPayload
    successful_publication: InstrumentPublication | None


@dataclass(frozen=True, slots=True)
class _StoredChartReceipt:
    """Transport metadata rebound to the exact bytes stored by MRIE."""

    symbol: str
    safe_url: str
    payload: bytes
    content_type: str
    content_sha256: str
    byte_count: int
    retrieval_started_at: datetime
    retrieval_time: datetime
    status_code: int | None
    retry_after_seconds: float | None
    body_truncated: bool


@dataclass(frozen=True, slots=True)
class LiveChildCompletion:
    """Exact terminal child and active-union identities."""

    snapshot_model: ChildSnapshotManifest
    snapshot_manifest: PublishedManifest
    child_inventory: RawVintageInventoryManifest
    inventory_report: VersionedRawInventoryReport


def _live_source_manifest(
    *,
    run_id: str,
    request_manifest_id: str,
    symbol: str,
    attempt_number: int,
    receipt: ChartReceiptLike,
    status: SourceManifestStatus,
    record_count: int | None,
    coverage_start: datetime | None,
    coverage_end: datetime | None,
    created_at: datetime,
) -> SourceManifest:
    """Build one exact Yahoo/yfinance source record for a returned response."""
    body_truncated = getattr(receipt, "body_truncated", False) is True
    return SourceManifest(
        source_manifest_id=(
            f"source-{run_id}-{symbol.casefold()}-attempt-{attempt_number}-"
            f"{status.value.casefold()}"
        ),
        source_name=IR_R1_SOURCE_NAME,
        source_version=IR_R1_CLIENT_VERSION,
        source_type="VENDOR",
        request_or_document_identity=request_manifest_id,
        retrieval_started_at=receipt.retrieval_started_at,
        retrieval_time=receipt.retrieval_time,
        coverage_start=coverage_start,
        coverage_end=coverage_end,
        publication_time=None,
        content_sha256=receipt.content_sha256,
        byte_count=receipt.byte_count,
        record_count=record_count,
        source_schema_version=(
            RAW_SCHEMA_VERSION
            if status is SourceManifestStatus.COMPLETE
            else (
                "yahoo.finance.http_response.truncated_prefix"
                if body_truncated
                else "yahoo.finance.http_response.raw"
            )
        ),
        schema_mapping_version=IR_R1_MAPPING_VERSION,
        licensing_status="UNKNOWN",
        licensing_notes=(
            "Yahoo/yfinance use is governed by the user-accepted ADR 0008 risk exception; "
            "provider licensing and authoritative revision ordering remain unresolved."
        ),
        retention_constraints=(
            "PROJECT_LOCAL_RESEARCH_ONLY",
            "PROVIDER_RIGHTS_UNRESOLVED",
            "LATEST_REVISED_HISTORY",
            *(("BOUNDED_PREFIX_TRUNCATED",) if body_truncated else ()),
        ),
        run_id=run_id,
        status=status,
        created_at=max(created_at, receipt.retrieval_time.astimezone(UTC)),
    )


def _response_failure_status(exc: BaseException) -> SourceManifestStatus:
    if type(exc) is ProviderRequestFailure:
        if exc.kind is ProviderFailureKind.MALFORMED:
            return SourceManifestStatus.INVALID
        if exc.kind in {ProviderFailureKind.THROTTLED, ProviderFailureKind.TIMEOUT}:
            return SourceManifestStatus.PARTIAL
        return SourceManifestStatus.FAILED
    if isinstance(exc, SourceResponseError):
        return SourceManifestStatus.INVALID
    return SourceManifestStatus.FAILED


def _run_manifest_command_identity(command: str) -> str:
    """Bind the full frozen command through the v1 manifest's 512-char field."""
    if type(command) is not str or not command:
        raise SourceConfigurationError("IR-R1 command identity is invalid.")
    digest = hashlib.sha256(command.encode("utf-8")).hexdigest().upper()
    return f"IR-R1_COMMAND_SHA256:{digest}"


class LiveIncrementalRawDestination(IncrementalRawDestination):
    """Raw-first live destination retaining every returned response attempt."""

    def __init__(
        self,
        root: Path,
        *,
        authority: ValidatedIRR1Authority,
        sessions: tuple[XNYSSession, ...],
        policy: IncrementalRehearsalPolicy,
        clock: Callable[[], datetime],
        parent: _PublishedGraph,
        baseline_inventory: RawVintageInventoryManifest,
        baseline_report: RawInventoryReport | None,
        attempt_plan_manifest: PublishedManifest,
        recovered_publications: tuple[InstrumentPublication, ...] = (),
        recovered_attempts: tuple[ReceivedResponseAttempt, ...] = (),
        recovered_requests: tuple[tuple[str, PublishedManifest], ...] = (),
        recovered_first_adapter_reserved_at: datetime | None = None,
        synthetic_execution_permit: IRR1SyntheticExecutionPermit | None = None,
    ) -> None:
        frozen = _require_validated_authority(authority)
        if synthetic_execution_permit is not None:
            _validate_ir_r1_synthetic_execution_permit(
                root,
                authority,
                synthetic_execution_permit,
            )
        elif baseline_report is None:
            raise SourceConfigurationError(
                "Production IR-R1 completion requires the independently verified "
                "admitted baseline report."
            )
        super().__init__(
            root,
            run_id=frozen.run_id,
            sessions=sessions,
            policy=policy,
            clock=cast(_DeterministicClock, clock),
            dependency_lock_sha256=frozen.dependency_lock_sha256,
            configuration_fingerprint=frozen.configuration_fingerprint,
            command_identity=_run_manifest_command_identity(frozen.command_identity),
            attempt_plan_manifest=attempt_plan_manifest,
            parent=parent,
            baseline_inventory=baseline_inventory,
            recovered_publications=recovered_publications,
        )
        object.__setattr__(self, "mode", IncrementalDestinationMode.LIVE_RAW)
        self._authority = authority
        self._synthetic_execution_permit = synthetic_execution_permit
        self._baseline_report = baseline_report
        self._requests: dict[str, PublishedManifest] = dict(recovered_requests)
        self._response_attempts = list(recovered_attempts)
        if recovered_first_adapter_reserved_at is not None and (
            type(recovered_first_adapter_reserved_at) is not datetime
            or recovered_first_adapter_reserved_at.tzinfo is None
            or recovered_first_adapter_reserved_at.utcoffset() is None
        ):
            raise SourceConfigurationError("Recovered IR-R1 first adapter timestamp is invalid.")
        self._first_adapter_reserved_at = (
            None
            if recovered_first_adapter_reserved_at is None
            else recovered_first_adapter_reserved_at.astimezone(UTC)
        )
        self.live_completion: LiveChildCompletion | None = None

    def prepare_attempt(
        self,
        request: HistoryRequest,
        *,
        adapter_reservation: AdapterAttemptReservation,
    ) -> None:
        """Publish one logical request before its first possible client invocation."""
        if (
            adapter_reservation.run_id != self._run_id
            or adapter_reservation.symbol != request.symbol
            or adapter_reservation.endpoint_identity != endpoint_identity_for(request.symbol)
        ):
            raise SourceResponseError("IR-R1 adapter reservation is foreign.")
        reserved_at = adapter_reservation.reserved_at.astimezone(UTC)
        if self._first_adapter_reserved_at is None or reserved_at < self._first_adapter_reserved_at:
            self._first_adapter_reserved_at = reserved_at
        existing = self._requests.get(request.symbol)
        if existing is not None:
            return
        model = YFinanceRequestManifest(
            request_manifest_id=f"request-{self._run_id}-{request.symbol.casefold()}",
            run_id=self._run_id,
            symbol=request.symbol,
            start=request.start,
            end=request.end,
            read_timeout_seconds=self._policy.read_timeout_seconds,
            max_response_bytes=self._policy.max_response_bytes,
            max_attempts=ADAPTER_ATTEMPTS_PER_SYMBOL,
            max_requests_per_minute=self._policy.max_requests_per_minute,
            safe_request_identity=endpoint_identity_for(request.symbol),
            requested_at=adapter_reservation.reserved_at,
            created_at=adapter_reservation.reserved_at,
        )
        self._requests[request.symbol] = self._manifest_store.publish(model)

    def _receipt_before_alignment(
        self,
        request: HistoryRequest,
        pending: PendingHistoryLike,
    ) -> tuple[ChartReceiptLike, StoredPayload]:
        """Store returned bytes before inspecting any fallible response metadata."""
        try:
            pending_request = pending.request
            handoff = getattr(pending, "raw_response_for_persistence", None)
            response = handoff() if callable(handoff) else pending.receipt
            payload = object.__getattribute__(response, "payload")
        except Exception:
            raise SourceResponseError("IR-R1 pending history receipt is invalid.") from None
        if type(payload) is not bytes or len(payload) > self._policy.max_response_bytes:
            raise SourceResponseError("IR-R1 chart response bytes are invalid.")

        # The immutable store, not a caller-supplied digest, establishes the raw
        # object's identity.  Every metadata/parser/clock failure below therefore
        # occurs only after the exact returned bytes are durable.
        stored = self._raw_store.write(payload, suffix=".json")
        try:
            symbol = object.__getattribute__(response, "symbol")
            safe_url = object.__getattribute__(response, "safe_url")
            content_type = object.__getattribute__(response, "content_type")
            started_at = object.__getattribute__(response, "retrieval_started_at")
            retrieved_at = object.__getattribute__(response, "retrieval_time")
            status_code = object.__getattribute__(response, "status_code")
            retry_after_seconds = object.__getattribute__(
                response,
                "retry_after_seconds",
            )
            body_truncated = object.__getattribute__(response, "body_truncated")
            supplied_sha256 = getattr(response, "content_sha256", stored.content_sha256)
            supplied_byte_count = getattr(response, "byte_count", stored.byte_count)
        except Exception:
            raise SourceResponseError("IR-R1 response metadata is incomplete.") from None
        receipt = _StoredChartReceipt(
            symbol=symbol,
            safe_url=safe_url,
            payload=payload,
            content_type=content_type,
            content_sha256=stored.content_sha256,
            byte_count=stored.byte_count,
            retrieval_started_at=started_at,
            retrieval_time=retrieved_at,
            status_code=status_code,
            retry_after_seconds=retry_after_seconds,
            body_truncated=body_truncated,
        )
        expected_url = endpoint_identity_for(request.symbol)
        if (
            pending_request != request
            or symbol != request.symbol
            or safe_url != expected_url
            or safe_request_identity(
                safe_url,
                expected_symbol=request.symbol,
                allowed_hosts=IR_R1_ALLOWED_HOSTS,
                allowed_path_prefixes=IR_R1_ALLOWED_PATHS,
            )
            != expected_url
            or supplied_sha256 != stored.content_sha256
            or supplied_byte_count != stored.byte_count
            or type(started_at) is not datetime
            or type(retrieved_at) is not datetime
            or started_at.tzinfo is None
            or retrieved_at.tzinfo is None
            or retrieved_at < started_at
        ):
            raise SourceResponseError("IR-R1 chart receipt is invalid.")
        return receipt, stored

    @staticmethod
    def _acknowledge_response_evidence(pending: PendingHistoryLike) -> None:
        acknowledge = getattr(pending, "acknowledge_response_evidence", None)
        if not callable(acknowledge):
            return
        try:
            acknowledge()
        except BaseException as exc:
            if not isinstance(exc, Exception):
                raise
            raise ImmutableWriteError(
                "IR-R1 response evidence is durable but its ownership lease did not close."
            ) from exc

    @staticmethod
    def _validate_receipt_metadata(receipt: ChartReceiptLike) -> None:
        """Classify response metadata only after exact returned bytes are durable."""
        try:
            content_type = object.__getattribute__(receipt, "content_type")
            status_code = object.__getattribute__(receipt, "status_code")
            retry_after = object.__getattribute__(receipt, "retry_after_seconds")
            body_truncated = object.__getattribute__(receipt, "body_truncated")
        except Exception:
            raise SourceResponseError("IR-R1 response metadata is incomplete.") from None
        if (
            type(content_type) is not str
            or not content_type
            or len(content_type) > 255
            or type(body_truncated) is not bool
            or body_truncated
            or type(status_code) is not int
            or not 100 <= status_code <= 599
            or (
                retry_after is not None
                and (type(retry_after) is not float or retry_after < 0.0 or retry_after > 300.0)
            )
        ):
            raise SourceResponseError("IR-R1 response metadata is invalid.")

    def _validated_complete_page(
        self,
        request: HistoryRequest,
        receipt: ChartReceiptLike,
        page: ProviderPage,
    ) -> ParsedHistory:
        try:
            validated = ProviderPage.model_validate(
                page.model_dump(mode="python", warnings="error"), strict=True
            )
        except (
            AttributeError,
            PydanticSerializationError,
            TypeError,
            ValidationError,
            ValueError,
        ):
            raise SourceResponseError("IR-R1 aligned provider page is invalid.") from None
        expected_url = endpoint_identity_for(request.symbol)
        status_code = object.__getattribute__(receipt, "status_code")
        if (
            status_code != 200
            or receipt.content_type.partition(";")[0].strip().casefold() != "application/json"
            or validated.cursor is not None
            or validated.next_cursor is not None
            or not validated.complete
            or validated.content_type.partition(";")[0].strip().casefold() != "application/json"
            or len(validated.payload) > self._policy.max_response_bytes
            or validated.request_identity != expected_url
            or validated.final_url != expected_url
            or validated.retrieval_started_at.astimezone(UTC)
            != receipt.retrieval_started_at.astimezone(UTC)
            or validated.retrieval_time.astimezone(UTC) != receipt.retrieval_time.astimezone(UTC)
        ):
            raise SourceResponseError("IR-R1 aligned provider page is incomplete.")
        aligned = parse_yfinance_payload(validated.payload)
        raw = parse_yahoo_chart_v8(receipt.payload, request)
        validate_yahoo_chart_v8(receipt.payload, request, aligned)
        expected_dates = tuple(item.session_date for item in self._sessions)
        if (
            raw != aligned
            or tuple(record.session_date for record in aligned.records) != expected_dates
        ):
            raise SourceResponseError("IR-R1 response does not contain the exact XNYS window.")
        return aligned

    def _publish_response_source(
        self,
        *,
        request: HistoryRequest,
        reservation: AdapterAttemptReservation,
        receipt: ChartReceiptLike,
        stored: StoredPayload,
        status: SourceManifestStatus,
        parsed: ParsedHistory | None,
    ) -> ReceivedResponseAttempt:
        request_publication = self._requests.get(request.symbol)
        if request_publication is None:
            raise ImmutableWriteError("IR-R1 response has no pre-contact request manifest.")
        complete = status is SourceManifestStatus.COMPLETE
        source_model = _live_source_manifest(
            run_id=self._run_id,
            request_manifest_id=request_publication.manifest_id,
            symbol=request.symbol,
            attempt_number=reservation.symbol_attempt_ordinal,
            receipt=receipt,
            status=status,
            record_count=len(parsed.records) if parsed is not None else None,
            coverage_start=self._sessions[0].close_time if complete else None,
            coverage_end=self._sessions[-1].close_time if complete else None,
            created_at=max(
                reservation.reserved_at.astimezone(UTC),
                receipt.retrieval_time.astimezone(UTC),
            ),
        )
        source_publication = self._manifest_store.publish(source_model)
        successful: InstrumentPublication | None = None
        if parsed is not None:
            partition = SnapshotPartition(
                path=self._raw_store.project_relative_path(stored),
                sha256=stored.content_sha256,
                byte_count=stored.byte_count,
                record_count=len(parsed.records),
                schema_version=RAW_SCHEMA_VERSION,
                min_event_time=self._sessions[0].close_time,
                max_event_time=self._sessions[-1].close_time,
                min_availability_time=receipt.retrieval_time,
                max_availability_time=receipt.retrieval_time,
            )
            successful = InstrumentPublication(
                symbol=request.symbol,
                requested_at=reservation.reserved_at.astimezone(UTC),
                request_manifest=request_publication,
                source_manifest=source_publication,
                source_model=source_model,
                stored_raw=stored,
                partition=partition,
                record_count=len(parsed.records),
            )
        evidence = ReceivedResponseAttempt(
            adapter_reservation=reservation,
            request_manifest=request_publication,
            source_manifest=source_publication,
            source_model=source_model,
            stored_raw=stored,
            successful_publication=successful,
        )
        self._response_attempts.append(evidence)
        return evidence

    def publish_instrument(
        self,
        request: HistoryRequest,
        fetched: PendingHistoryLike,
        *,
        adapter_reservation: AdapterAttemptReservation,
    ) -> InstrumentPublication:
        """Persist raw bytes first, then classify and manifest this exact response."""
        receipt, stored = self._receipt_before_alignment(request, fetched)
        try:
            page = fetched.to_provider_page()
            self._validate_receipt_metadata(receipt)
            parsed = self._validated_complete_page(request, receipt, page)
        except BaseException as exc:
            self._publish_response_source(
                request=request,
                reservation=adapter_reservation,
                receipt=receipt,
                stored=stored,
                status=_response_failure_status(exc),
                parsed=None,
            )
            try:
                self._acknowledge_response_evidence(fetched)
            except BaseException as acknowledgement_failure:
                if not isinstance(exc, Exception):
                    exc.add_note(
                        "The durable response-evidence ownership lease also failed to close."
                    )
                    raise exc from acknowledgement_failure
                raise
            raise
        evidence = self._publish_response_source(
            request=request,
            reservation=adapter_reservation,
            receipt=receipt,
            stored=stored,
            status=SourceManifestStatus.COMPLETE,
            parsed=parsed,
        )
        self._acknowledge_response_evidence(fetched)
        publication = evidence.successful_publication
        if publication is None:
            raise ImmutableWriteError("IR-R1 complete response did not produce a partition.")
        self._publications.append(publication)
        return publication

    def _complete_run_manifest(
        self,
        *,
        source_ids: tuple[str, ...],
        snapshot_id: str,
        finalized_at: datetime,
    ) -> RunManifest:
        authority = _require_validated_authority(self._authority)
        started_at = self._first_adapter_reserved_at
        if started_at is None:
            raise ImmutableWriteError("IR-R1 run has no first adapter-attempt timestamp.")
        return RunManifest(
            run_id=self._run_id,
            started_at=started_at,
            completed_at=finalized_at,
            data_cutoff_at=self._sessions[-1].close_time,
            decision_eligible_at=finalized_at,
            code_identity=authority.implementation_commit,
            configuration_fingerprint=authority.configuration_fingerprint,
            dependency_lock_sha256=authority.dependency_lock_sha256,
            warehouse_schema_version=1,
            command_identity=self._command_identity,
            input_source_manifest_ids=source_ids,
            output_snapshot_id=snapshot_id,
            status="COMPLETE",
            validation_summary=RunValidationSummary(
                expected_instrument_count=len(CORE_UNIVERSE_SYMBOLS),
                complete_source_manifest_count=len(source_ids),
                partial_source_manifest_count=0,
                failed_source_manifest_count=0,
                invalid_source_manifest_count=0,
                warning_count=3,
            ),
            created_at=finalized_at,
        )

    def publish_complete(
        self,
        plan: IncrementalAcquisitionPlan,
        publications: tuple[InstrumentPublication, ...],
        attempt_summary: PublishedAttemptLedgerSummary,
    ) -> str:
        """Publish only the successful partitions while inventorying every response."""
        authority = _require_validated_authority(self._authority)
        ordered_attempts = tuple(
            sorted(
                self._response_attempts,
                key=lambda item: item.adapter_reservation.adapter_attempt_ordinal,
            )
        )
        request_publications = tuple(self._requests.get(symbol) for symbol in CORE_UNIVERSE_SYMBOLS)
        if (
            self._parent is None
            or self._baseline_inventory is None
            or self._attempt_plan_manifest is None
            or plan != self._authority.plan
            or plan.run_id != self._run_id
            or plan.content_sha256 != attempt_summary.summary.plan_sha256
            or publications != tuple(self._publications)
            or tuple(item.symbol for item in publications) != CORE_UNIVERSE_SYMBOLS
            or any(item is None for item in request_publications)
            or not ordered_attempts
        ):
            raise ImmutableWriteError("IR-R1 child completion prerequisites disagree.")
        requests = cast(tuple[PublishedManifest, ...], request_publications)
        source_manifests = tuple(item.source_manifest for item in ordered_attempts)
        received_payloads = _unique_stored_payloads(
            tuple(item.stored_raw for item in ordered_attempts)
        )
        selected_payloads = _unique_stored_payloads(tuple(item.stored_raw for item in publications))
        finalized_at = attempt_summary.summary.recorded_at.astimezone(UTC)
        snapshot_id = authority.snapshot_id
        quality_model = _live_quality_manifest(
            run_id=self._run_id,
            snapshot_id=snapshot_id,
            sessions=self._sessions,
            evaluated_at=finalized_at,
        )
        quality_publication = self._manifest_store.publish(quality_model)
        source_ids = tuple(item.source_manifest.manifest_id for item in publications)
        run_publication = self._manifest_store.publish(
            self._complete_run_manifest(
                source_ids=source_ids,
                snapshot_id=snapshot_id,
                finalized_at=finalized_at,
            )
        )
        snapshot_model = ChildSnapshotManifest(
            snapshot_id=snapshot_id,
            parent_snapshot_id=self._parent.snapshot_model.snapshot_id,
            run_id=self._run_id,
            code_identity=authority.implementation_commit,
            configuration_fingerprint=authority.configuration_fingerprint,
            data_cutoff_at=self._sessions[-1].close_time,
            decision_eligible_at=finalized_at,
            universe_version_id=CORE_UNIVERSE_VERSION_ID,
            source_manifest_ids=source_ids,
            partitions=tuple(item.partition for item in publications),
            quality_manifest_id=quality_model.quality_manifest_id,
            quality_state="WARN",
            created_at=finalized_at,
            parent_snapshot_manifest_sha256=(
                self._parent.snapshot_manifest.content_sha256
                if self._synthetic_execution_permit is not None
                else authority.parent_snapshot_manifest_sha256
            ),
            attempt_ledger_summary_id=attempt_summary.summary.summary_id,
            attempt_ledger_summary_sha256=attempt_summary.content_sha256,
            attempt_ledger_summary_byte_count=attempt_summary.byte_count,
            attempt_plan_sha256=plan.content_sha256,
        )
        snapshot_publication = self._manifest_store.publish_child_snapshot_last(
            snapshot_model,
            parent_snapshot_manifest=self._parent.snapshot_manifest,
            attempt_plan_manifest=self._attempt_plan_manifest,
            attempt_ledger_summary=attempt_summary,
            permitted_ancestor_manifests=self._parent.ancestor_manifests,
            permitted_ancestor_payloads=self._parent.payloads,
            request_manifests=requests,
            source_manifests=source_manifests,
            run_manifest=run_publication,
            quality_manifest=quality_publication,
            received_payloads=received_payloads,
            selected_partitions=selected_payloads,
            raw_store=self._raw_store,
            ancestor_raw_inventory=self._baseline_inventory,
            admitted_baseline_report=(
                None if self._synthetic_execution_permit is not None else self._baseline_report
            ),
        )
        child_entries = _build_exact_child_inventory_entries(
            self._root,
            self._raw_path,
            baseline_inventory=self._baseline_inventory,
            attempt_summary=attempt_summary,
            child_artifacts=(
                self._attempt_plan_manifest,
                *requests,
                *source_manifests,
                run_publication,
                quality_publication,
                snapshot_publication,
                *received_payloads,
            ),
        )
        child_inventory = build_raw_vintage_inventory(
            inventory_id=f"raw-inventory-{snapshot_id}",
            snapshot_id=snapshot_id,
            snapshot_manifest_sha256=snapshot_publication.content_sha256,
            entries=child_entries,
        )
        union = build_raw_union_inventory(
            union_inventory_id=f"raw-union-{self._run_id}",
            vintages=(self._baseline_inventory, child_inventory),
        )
        publish_versioned_raw_inventory(
            self._root,
            Path(IR_R1_INVENTORY_DESTINATION),
            raw_path=self._raw_path,
            activation_mode=(
                "SYNTHETIC_REHEARSAL"
                if self._synthetic_execution_permit is not None
                else "ADMITTED_LIVE"
            ),
            vintages=(self._baseline_inventory, child_inventory),
            union=union,
            admitted_baseline_report=(
                None if self._synthetic_execution_permit is not None else self._baseline_report
            ),
        )
        report = verify_versioned_raw_inventory(
            self._root,
            self._raw_path,
            vintages=(self._baseline_inventory, child_inventory),
            union=union,
        )
        if report.status not in {"PASS", "WARN"}:
            raise ImmutableWriteError("IR-R1 active raw inventory did not verify.")
        self.live_completion = LiveChildCompletion(
            snapshot_model=snapshot_model,
            snapshot_manifest=snapshot_publication,
            child_inventory=child_inventory,
            inventory_report=report,
        )
        return snapshot_id


def _unique_stored_payloads(payloads: tuple[StoredPayload, ...]) -> tuple[StoredPayload, ...]:
    unique: dict[Path, StoredPayload] = {}
    for payload in payloads:
        previous = unique.get(payload.path)
        if previous is not None and (
            previous.content_sha256 != payload.content_sha256
            or previous.byte_count != payload.byte_count
        ):
            raise ImmutableWriteError("IR-R1 raw payload identities conflict.")
        unique[payload.path] = payload
    return tuple(unique[path] for path in sorted(unique))


def _live_quality_manifest(
    *,
    run_id: str,
    snapshot_id: str,
    sessions: tuple[XNYSSession, ...],
    evaluated_at: datetime,
) -> QualityManifest:
    expected_records = len(CORE_UNIVERSE_SYMBOLS) * len(sessions)
    fingerprint = (
        hashlib.sha256(
            json.dumps(
                {
                    "schema_version": "mrie.ir_r1.quality.v1",
                    "universe_version_id": CORE_UNIVERSE_VERSION_ID,
                    "first_session": sessions[0].session_date.isoformat(),
                    "last_session": sessions[-1].session_date.isoformat(),
                    "session_count": len(sessions),
                },
                ensure_ascii=True,
                separators=(",", ":"),
                sort_keys=True,
            ).encode("utf-8")
        )
        .hexdigest()
        .upper()
    )
    return QualityManifest(
        quality_manifest_id=f"quality-{run_id}",
        run_id=run_id,
        snapshot_id=snapshot_id,
        evaluated_at=evaluated_at,
        data_cutoff_at=sessions[-1].close_time,
        scope=QualityScope(
            dataset="yahoo_incremental_full_overlap_vintage",
            fields=_LIVE_QUALITY_FIELDS,
            instruments=CORE_UNIVERSE_SYMBOLS,
            session_dates=tuple(item.session_date for item in sessions),
        ),
        expected_record_count=expected_records,
        observed_record_count=expected_records,
        disposition_counts=DispositionCounts(
            ACCEPT=0,
            ACCEPT_WITH_WARNING=expected_records,
            QUARANTINE=0,
            REJECT=0,
        ),
        flag_counts=(
            QualityFlagCount(code="LATEST_REVISED_HISTORY", count=expected_records),
            QualityFlagCount(code="AVAILABILITY_INFERRED", count=expected_records),
            QualityFlagCount(code="LICENSING_UNKNOWN", count=expected_records),
        ),
        rule_results=(
            QualityRuleResult(
                rule_id="core19.identity",
                status="PASS",
                affected_count=0,
                details=QualityRuleDetails(
                    summary="The exact ordered mrie.core19.v1 universe is complete."
                ),
            ),
            QualityRuleResult(
                rule_id="xnys.full_overlap",
                status="PASS",
                affected_count=0,
                details=QualityRuleDetails(
                    summary="Every instrument contains the exact frozen full-overlap XNYS window.",
                    metrics=(QualityMetric(name="sessions_per_instrument", value=len(sessions)),),
                ),
            ),
            QualityRuleResult(
                rule_id="source.schema",
                status="PASS",
                affected_count=0,
                details=QualityRuleDetails(
                    summary="Raw Yahoo chart bytes and source-aligned records reconcile exactly."
                ),
            ),
            QualityRuleResult(
                rule_id="availability.inferred",
                status="WARN",
                affected_count=expected_records,
                details=QualityRuleDetails(
                    summary="Values become decision-eligible no earlier than MRIE retrieval.",
                    affected_symbols=CORE_UNIVERSE_SYMBOLS,
                ),
            ),
            QualityRuleResult(
                rule_id="revision.ordering",
                status="DATA_INSUFFICIENT",
                affected_count=expected_records,
                details=QualityRuleDetails(
                    summary="Yahoo does not expose authoritative revision ordering.",
                    affected_symbols=CORE_UNIVERSE_SYMBOLS,
                ),
            ),
            QualityRuleResult(
                rule_id="licensing.status",
                status="WARN",
                affected_count=expected_records,
                details=QualityRuleDetails(
                    summary="Provider licensing remains UNKNOWN under ADR 0008.",
                    affected_symbols=CORE_UNIVERSE_SYMBOLS,
                ),
            ),
        ),
        thresholds_fingerprint=fingerprint,
        exceptions=(),
        final_state="WARN",
    )


@dataclass(frozen=True, slots=True)
class LiveParentEvidence:
    """Fully reverified admitted parent graph plus its exact 62-file baseline."""

    graph: _PublishedGraph
    baseline_inventory: RawVintageInventoryManifest
    baseline_report: RawInventoryReport | None


@dataclass(frozen=True, slots=True)
class _AuthenticatedIRR1WIPAnchor:
    """Exact baseline-only activation and current-run raw WIP inventory."""

    root: Path
    baseline_inventory: RawVintageInventoryManifest
    union: RawUnionInventoryManifest
    entries: tuple[RawInventoryEntry, ...]
    _seal: object


def _parent_payload(
    raw_store: ImmutablePayloadStore,
    partition: SnapshotPartition,
) -> StoredPayload:
    candidate = StoredPayload(
        path=raw_store.governed_root / Path(partition.path),
        content_sha256=partition.sha256,
        byte_count=partition.byte_count,
        created=False,
    )
    verified = raw_store.verify(candidate)
    if raw_store.project_relative_path(verified) != partition.path:
        raise ImmutableWriteError("Admitted parent payload path changed.")
    return verified


def _load_live_parent_evidence(
    root: Path,
    *,
    allow_child_evidence: bool,
    wip_anchor: _AuthenticatedIRR1WIPAnchor | None = None,
) -> LiveParentEvidence:
    """Reconstruct the exact admitted parent without trusting later child files."""
    if wip_anchor is not None and not allow_child_evidence:
        raise ImmutableWriteError("IR-R1 WIP recovery requires continuation mode.")
    validated_root = validate_project_root(root)
    raw_path = validated_root / Path(IR_R1_RAW_DESTINATION)
    production_parent = _is_production_root(validated_root)
    expected_parent_snapshot_id = IR_R1_PARENT_SNAPSHOT_ID
    expected_parent_snapshot_sha256 = IR_R1_PARENT_SNAPSHOT_SHA256
    expected_baseline_inventory_id = ADMITTED_RAW_BASELINE_ID
    if not production_parent and allow_child_evidence:
        try:
            synthetic_active = load_versioned_raw_inventory(
                validated_root,
                Path(IR_R1_INVENTORY_DESTINATION),
            )
        except (TypeError, ValueError) as exc:
            raise ImmutableWriteError(
                "IR-R1 synthetic recovery active raw-inventory chain is invalid."
            ) from exc
        if synthetic_active is None:
            raise ImmutableWriteError(
                "IR-R1 synthetic recovery requires an existing active baseline."
            )
        synthetic_vintages, _synthetic_union = synthetic_active
        synthetic_parent_candidates = tuple(
            vintage
            for vintage in synthetic_vintages
            if any(
                "/manifests/snapshots/identity-sha256/" in f"/{entry.relative_path}"
                for entry in vintage.entries
            )
        )
        if len(synthetic_parent_candidates) != 1:
            raise ImmutableWriteError(
                "IR-R1 synthetic recovery lacks one initial parent inventory."
            )
        synthetic_parent = synthetic_parent_candidates[0]
        expected_parent_snapshot_id = synthetic_parent.snapshot_id
        expected_parent_snapshot_sha256 = synthetic_parent.snapshot_manifest_sha256
        expected_baseline_inventory_id = synthetic_parent.inventory_id
    raw_store = ImmutablePayloadStore(validated_root, raw_path / "responses")
    manifest_store = ImmutableManifestStore(validated_root, raw_path / "manifests")
    snapshot_publication, snapshot = _load_published_manifest(
        validated_root,
        raw_path,
        manifest_store,
        kind=ManifestKind.SNAPSHOT,
        identity=expected_parent_snapshot_id,
        model_class=SnapshotManifest,
        identity_of=lambda model: model.snapshot_id,
    )
    if (
        snapshot_publication.content_sha256 != expected_parent_snapshot_sha256
        or snapshot.publication_status != "COMPLETE"
        or snapshot.parent_snapshot_id is not None
        or snapshot.snapshot_id != expected_parent_snapshot_id
        or snapshot.universe_version_id != CORE_UNIVERSE_VERSION_ID
        or len(snapshot.source_manifest_ids) != len(CORE_UNIVERSE_SYMBOLS)
        or len(snapshot.partitions) != len(CORE_UNIVERSE_SYMBOLS)
    ):
        raise ImmutableWriteError("The admitted IR-R1 parent snapshot identity changed.")

    source_pairs = tuple(
        _load_published_manifest(
            validated_root,
            raw_path,
            manifest_store,
            kind=ManifestKind.SOURCE,
            identity=identity,
            model_class=SourceManifest,
            identity_of=lambda model: model.source_manifest_id,
        )
        for identity in snapshot.source_manifest_ids
    )
    source_publications = tuple(item[0] for item in source_pairs)
    source_models = tuple(item[1] for item in source_pairs)
    request_pairs: list[tuple[PublishedManifest, YFinanceRequestManifest]] = []
    for source in source_models:
        if source.request_or_document_identity is None:
            raise ImmutableWriteError("Admitted parent source has no request identity.")
        request_pairs.append(
            _load_published_manifest(
                validated_root,
                raw_path,
                manifest_store,
                kind=ManifestKind.REQUEST,
                identity=source.request_or_document_identity,
                model_class=YFinanceRequestManifest,
                identity_of=lambda model: model.request_manifest_id,
            )
        )
    request_publications = tuple(item[0] for item in request_pairs)
    request_models = tuple(item[1] for item in request_pairs)
    if (
        tuple(item.symbol for item in request_models) != CORE_UNIVERSE_SYMBOLS
        or any(item.status is not SourceManifestStatus.COMPLETE for item in source_models)
        or any(item.run_id != snapshot.run_id for item in source_models)
    ):
        raise ImmutableWriteError("Admitted parent request/source graph changed.")

    quality_publication, quality = _load_published_manifest(
        validated_root,
        raw_path,
        manifest_store,
        kind=ManifestKind.QUALITY,
        identity=cast(str, snapshot.quality_manifest_id),
        model_class=QualityManifest,
        identity_of=lambda model: model.quality_manifest_id,
    )
    run_identity = run_manifest_identity(snapshot.run_id, "COMPLETE")
    run_publication, run = _load_published_manifest(
        validated_root,
        raw_path,
        manifest_store,
        kind=ManifestKind.RUN,
        identity=run_identity,
        model_class=RunManifest,
        identity_of=lambda model: run_manifest_identity(model.run_id, model.status),
    )
    payloads = tuple(_parent_payload(raw_store, item) for item in snapshot.partitions)
    if (
        quality.snapshot_id != snapshot.snapshot_id
        or quality.final_state != snapshot.quality_state
        or run.output_snapshot_id != snapshot.snapshot_id
        or run.input_source_manifest_ids != snapshot.source_manifest_ids
        or tuple(item.content_sha256 for item in source_models)
        != tuple(item.sha256 for item in snapshot.partitions)
    ):
        raise ImmutableWriteError("Admitted parent terminal graph changed.")
    graph = _PublishedGraph(
        snapshot_model=snapshot,
        snapshot_manifest=snapshot_publication,
        request_manifests=request_publications,
        source_manifests=source_publications,
        run_manifest=run_publication,
        quality_manifest=quality_publication,
        payloads=payloads,
    )

    parent_paths = {
        *(
            item.path.relative_to(validated_root).as_posix()
            for item in (
                *graph.request_manifests,
                *graph.source_manifests,
                graph.run_manifest,
                graph.quality_manifest,
                graph.snapshot_manifest,
            )
        ),
        *(item.path.relative_to(validated_root).as_posix() for item in graph.payloads),
        f"{IR_R1_RAW_DESTINATION}/{ADMITTED_RAW_INVENTORY.attempt_marker_name}",
    }
    with hold_governed_directory_inventory(
        raw_path,
        validated_root,
        recursive=True,
        hold_regular_files=True,
    ):
        if not allow_child_evidence:
            baseline_report = verify_raw_inventory(
                validated_root,
                raw_path,
                ADMITTED_RAW_INVENTORY,
            )
            if baseline_report.status not in {"PASS", "WARN"} or baseline_report.findings:
                raise ImmutableWriteError(
                    "The admitted parent failed independent raw-inventory verification."
                )
            entry_by_path = {item.relative_path: item for item in baseline_report.entries}
            if set(entry_by_path) != parent_paths:
                raise ImmutableWriteError(
                    "IR-R1 fresh run found evidence outside the exact admitted parent."
                )
            baseline = build_raw_vintage_inventory(
                inventory_id=ADMITTED_RAW_BASELINE_ID,
                snapshot_id=ADMITTED_RAW_SNAPSHOT_ID,
                snapshot_manifest_sha256=ADMITTED_RAW_INVENTORY.snapshot_manifest_sha256,
                entries=raw_inventory_file_identities(baseline_report.entries),
            )
            if production_parent:
                validate_admitted_live_baseline(baseline, baseline_report)
            if (
                load_versioned_raw_inventory(validated_root, Path(IR_R1_INVENTORY_DESTINATION))
                is not None
            ):
                raise ImmutableWriteError("IR-R1 live raw inventory is already active.")
        else:
            try:
                loaded = load_versioned_raw_inventory(
                    validated_root,
                    Path(IR_R1_INVENTORY_DESTINATION),
                )
            except (TypeError, ValueError) as exc:
                raise ImmutableWriteError(
                    "IR-R1 recovery active raw-inventory chain is invalid."
                ) from exc
            if loaded is None:
                raise ImmutableWriteError(
                    "IR-R1 recovery requires an existing ADMITTED_LIVE baseline activation."
                )
            vintages, union = loaded
            if wip_anchor is None:
                active_report = verify_versioned_raw_inventory(
                    validated_root,
                    raw_path,
                    vintages=vintages,
                    union=union,
                )
                if active_report.status not in {"PASS", "WARN"} or active_report.findings:
                    raise ImmutableWriteError(
                        "IR-R1 recovery active raw-inventory chain did not verify."
                    )
            else:
                if (
                    type(wip_anchor) is not _AuthenticatedIRR1WIPAnchor
                    or wip_anchor._seal is not _WIP_RECOVERY_ANCHOR_SEAL
                    or wip_anchor.root != validated_root
                    or vintages != (wip_anchor.baseline_inventory,)
                    or union != wip_anchor.union
                ):
                    raise ImmutableWriteError("IR-R1 recovery WIP anchor is foreign or changed.")
                observed_entries, observed_findings = inventory_raw_tree(
                    validated_root,
                    raw_path,
                )
                if observed_findings or observed_entries != wip_anchor.entries:
                    raise ImmutableWriteError(
                        "IR-R1 recovery WIP raw tree changed after authentication."
                    )
                active_report = VersionedRawInventoryReport(
                    root=str(validated_root),
                    raw_path=str(raw_path),
                    status="PASS",
                    union_inventory_id=union.union_inventory_id,
                    file_count=len(observed_entries),
                    byte_total=sum(item.byte_count for item in observed_entries),
                    aggregate_sha256=None,
                    findings=(),
                    warnings=(),
                    entries=observed_entries,
                )
            baseline_matches = tuple(
                item for item in vintages if item.inventory_id == expected_baseline_inventory_id
            )
            if len(baseline_matches) != 1:
                raise ImmutableWriteError(
                    "IR-R1 recovery lacks one exact admitted baseline inventory."
                )
            baseline = baseline_matches[0]
            if baseline.snapshot_manifest_sha256 != graph.snapshot_manifest.content_sha256:
                raise ImmutableWriteError(
                    "IR-R1 recovery baseline does not bind the admitted parent manifest."
                )
            observed_by_path = {item.relative_path: item for item in active_report.entries}
            if any(item.relative_path not in observed_by_path for item in baseline.entries):
                raise ImmutableWriteError("IR-R1 recovery admitted parent evidence is incomplete.")
            parent_entries = tuple(
                observed_by_path[item.relative_path] for item in baseline.entries
            )
            warnings = tuple(
                f"Link count {entry.link_count} for {entry.relative_path}"
                for entry in parent_entries
                if entry.link_count != 1
            )
            baseline_report = RawInventoryReport(
                root=str(validated_root),
                raw_path=str(raw_path),
                status="WARN" if warnings else "PASS",
                aggregate_rule=AGGREGATE_RULE,
                file_count=baseline.file_count,
                byte_total=baseline.byte_total,
                aggregate_sha256=baseline.aggregate_sha256,
                expected=ADMITTED_RAW_INVENTORY,
                findings=(),
                warnings=warnings,
                entries=parent_entries,
            )
            if production_parent:
                validate_admitted_live_baseline(baseline, baseline_report)
    return LiveParentEvidence(graph, baseline, baseline_report)


def _manifest_identity_path(raw_path: Path, kind: str, identity: str) -> Path:
    digest = hashlib.sha256(identity.encode("utf-8")).hexdigest().upper()
    return raw_path / "manifests" / kind / "identity-sha256" / digest[:2] / f"{digest}.json"


def _load_response_source_for_attempt(
    root: Path,
    raw_path: Path,
    manifest_store: ImmutableManifestStore,
    *,
    run_id: str,
    symbol: str,
    attempt_number: int,
    allowed_statuses: tuple[SourceManifestStatus, ...],
) -> tuple[PublishedManifest, SourceManifest] | None:
    candidates: list[tuple[PublishedManifest, SourceManifest]] = []
    for status in allowed_statuses:
        identity = (
            f"source-{run_id}-{symbol.casefold()}-attempt-{attempt_number}-"
            f"{status.value.casefold()}"
        )
        if (
            safe_read_bytes(
                _manifest_identity_path(raw_path, ManifestKind.SOURCE, identity),
                root,
                required=False,
            )
            is None
        ):
            continue
        candidates.append(
            _load_published_manifest(
                root,
                raw_path,
                manifest_store,
                kind=ManifestKind.SOURCE,
                identity=identity,
                model_class=SourceManifest,
                identity_of=lambda model: model.source_manifest_id,
            )
        )
    if len(candidates) > 1:
        raise ImmutableWriteError("Recovered IR-R1 attempt has ambiguous source evidence.")
    return candidates[0] if candidates else None


def _load_response_payload(
    root: Path,
    raw_store: ImmutablePayloadStore,
    source: SourceManifest,
) -> StoredPayload:
    path = (
        raw_store.base_path / "sha256" / source.content_sha256[:2] / f"{source.content_sha256}.json"
    )
    if safe_read_bytes(path, root, required=False) is None:
        raise ImmutableWriteError("Recovered IR-R1 response payload is missing.")
    return raw_store.verify(
        StoredPayload(path, source.content_sha256, source.byte_count, created=False)
    )


def _validate_recovered_live_source(
    source: SourceManifest,
    *,
    request: YFinanceRequestManifest,
    reservation: AdapterAttemptReservation,
) -> None:
    if (
        source.run_id != reservation.run_id
        or source.request_or_document_identity != request.request_manifest_id
        or source.source_name != IR_R1_SOURCE_NAME
        or source.source_version != IR_R1_CLIENT_VERSION
        or source.source_type != "VENDOR"
        or source.schema_mapping_version != IR_R1_MAPPING_VERSION
        or source.licensing_status != "UNKNOWN"
        or source.licensing_notes is None
        or "ADR 0008" not in source.licensing_notes
        or source.retrieval_started_at.astimezone(UTC) < reservation.reserved_at
    ):
        raise ImmutableWriteError("Recovered IR-R1 source metadata changed.")


def _recover_live_responses(
    root: Path,
    *,
    authority: ValidatedIRR1Authority,
    sessions: tuple[XNYSSession, ...],
    ledger: ImmutableAttemptLedger,
) -> tuple[
    tuple[InstrumentPublication, ...],
    tuple[ReceivedResponseAttempt, ...],
    tuple[tuple[str, PublishedManifest], ...],
    PublishedAttemptLedgerSummary,
    datetime,
]:
    """Recover one sealed complete 1-3-attempt lifecycle without constructing a client."""
    frozen = _require_validated_authority(authority)
    raw_path = root / Path(IR_R1_RAW_DESTINATION)
    raw_store = ImmutablePayloadStore(root, raw_path / "responses")
    manifest_store = ImmutableManifestStore(root, raw_path / "manifests")
    summary = ledger.summarize(require_complete=True, recorded_at=frozen.authorized_at)
    ledger.verify_summary(summary, require_complete=True)
    attempts = ledger.verified_adapter_attempts(require_complete=True)
    if (
        not summary.summary.complete
        or summary.summary.logical_request_count != len(CORE_UNIVERSE_SYMBOLS)
        or not 19 <= len(attempts) <= ADAPTER_ATTEMPTS_TOTAL
        or tuple(item.symbol for item in summary.summary.per_symbol_adapter_counts)
        != CORE_UNIVERSE_SYMBOLS
        or any(
            not 1 <= item.adapter_attempt_count <= ADAPTER_ATTEMPTS_PER_SYMBOL
            for item in summary.summary.per_symbol_adapter_counts
        )
    ):
        raise ImmutableWriteError("Sealed IR-R1 attempt summary is not complete core19.")

    request_publications: dict[str, PublishedManifest] = {}
    request_models: dict[str, YFinanceRequestManifest] = {}
    for request in authority.plan.requests:
        identity = f"request-{frozen.run_id}-{request.symbol.casefold()}"
        publication, model = _load_published_manifest(
            root,
            raw_path,
            manifest_store,
            kind=ManifestKind.REQUEST,
            identity=identity,
            model_class=YFinanceRequestManifest,
            identity_of=lambda item: item.request_manifest_id,
        )
        if (
            model.run_id != frozen.run_id
            or model.symbol != request.symbol
            or model.start != request.start
            or model.end != request.end
            or model.client_version != IR_R1_CLIENT_VERSION
            or model.mapping_version != IR_R1_MAPPING_VERSION
            or model.read_timeout_seconds != frozen.read_timeout_seconds
            or model.max_response_bytes != frozen.max_response_bytes
            or model.max_attempts != ADAPTER_ATTEMPTS_PER_SYMBOL
            or model.max_requests_per_minute != frozen.max_requests_per_minute
            or model.safe_request_identity != endpoint_identity_for(request.symbol)
        ):
            raise ImmutableWriteError("Recovered IR-R1 request manifest changed.")
        request_publications[request.symbol] = publication
        request_models[request.symbol] = model

    response_attempts: list[ReceivedResponseAttempt] = []
    successes: dict[str, InstrumentPublication] = {}
    for verified in attempts:
        reservation = verified.reservation
        outcome = verified.outcome.outcome
        if outcome is AdapterOutcome.SUCCEEDED:
            allowed: tuple[SourceManifestStatus, ...] = (SourceManifestStatus.COMPLETE,)
        elif outcome is AdapterOutcome.RETRYABLE_FAILURE:
            allowed = (SourceManifestStatus.PARTIAL, SourceManifestStatus.INVALID)
        elif outcome is AdapterOutcome.TERMINAL_FAILURE:
            allowed = (SourceManifestStatus.FAILED,)
        else:
            allowed = ()
        loaded = _load_response_source_for_attempt(
            root,
            raw_path,
            manifest_store,
            run_id=frozen.run_id,
            symbol=reservation.symbol,
            attempt_number=reservation.symbol_attempt_ordinal,
            allowed_statuses=allowed,
        )
        if loaded is None:
            if outcome is AdapterOutcome.SUCCEEDED:
                raise ImmutableWriteError("Recovered successful IR-R1 attempt has no source.")
            continue
        source_publication, source_model = loaded
        if (
            verified.egress_disposition is None
            or verified.egress_disposition.disposition is not EgressDisposition.CONTACTED
        ):
            raise ImmutableWriteError("Recovered response has no exact CONTACTED evidence.")
        request_model = request_models[reservation.symbol]
        _validate_recovered_live_source(
            source_model,
            request=request_model,
            reservation=reservation,
        )
        stored = _load_response_payload(root, raw_store, source_model)
        successful: InstrumentPublication | None = None
        if source_model.status is SourceManifestStatus.COMPLETE:
            request = HistoryRequest(
                symbol=request_model.symbol,
                start=request_model.start,
                end=request_model.end,
            )
            parsed = parse_yahoo_chart_v8(safe_read_bytes(stored.path, root), request)
            if source_model.record_count != len(parsed.records) or tuple(
                item.session_date for item in parsed.records
            ) != tuple(item.session_date for item in sessions):
                raise ImmutableWriteError("Recovered IR-R1 complete source window changed.")
            partition = SnapshotPartition(
                path=raw_store.project_relative_path(stored),
                sha256=stored.content_sha256,
                byte_count=stored.byte_count,
                record_count=len(parsed.records),
                schema_version=RAW_SCHEMA_VERSION,
                min_event_time=sessions[0].close_time,
                max_event_time=sessions[-1].close_time,
                min_availability_time=source_model.retrieval_time,
                max_availability_time=source_model.retrieval_time,
            )
            successful = InstrumentPublication(
                symbol=reservation.symbol,
                requested_at=reservation.reserved_at.astimezone(UTC),
                request_manifest=request_publications[reservation.symbol],
                source_manifest=source_publication,
                source_model=source_model,
                stored_raw=stored,
                partition=partition,
                record_count=len(parsed.records),
            )
            if reservation.symbol in successes:
                raise ImmutableWriteError("Recovered IR-R1 symbol has multiple complete sources.")
            successes[reservation.symbol] = successful
        response_attempts.append(
            ReceivedResponseAttempt(
                adapter_reservation=reservation,
                request_manifest=request_publications[reservation.symbol],
                source_manifest=source_publication,
                source_model=source_model,
                stored_raw=stored,
                successful_publication=successful,
            )
        )
    ordered_successes = tuple(successes.get(symbol) for symbol in CORE_UNIVERSE_SYMBOLS)
    if any(item is None for item in ordered_successes):
        raise ImmutableWriteError("Recovered IR-R1 lifecycle lacks one success per symbol.")
    for symbol in CORE_UNIVERSE_SYMBOLS:
        symbol_attempts = tuple(item for item in attempts if item.reservation.symbol == symbol)
        if (
            not symbol_attempts
            or symbol_attempts[-1].outcome.outcome is not AdapterOutcome.SUCCEEDED
        ):
            raise ImmutableWriteError("Recovered IR-R1 final symbol attempt is not complete.")
    return (
        cast(tuple[InstrumentPublication, ...], ordered_successes),
        tuple(response_attempts),
        tuple((symbol, request_publications[symbol]) for symbol in CORE_UNIVERSE_SYMBOLS),
        summary,
        min(item.reservation.reserved_at for item in attempts),
    )


def _recover_precontact_requests(
    root: Path,
    *,
    authority: ValidatedIRR1Authority,
    ledger: ImmutableAttemptLedger,
) -> tuple[tuple[str, PublishedManifest], ...]:
    """Recover only request manifests justified by durable adapter reservations."""
    frozen = _require_validated_authority(authority)
    raw_path = root / Path(IR_R1_RAW_DESTINATION)
    manifest_store = ImmutableManifestStore(root, raw_path / "manifests")
    reservations = ledger.verified_adapter_reservations()
    recovered: list[tuple[str, PublishedManifest]] = []
    for request in authority.plan.requests:
        symbol_reservations = tuple(item for item in reservations if item.symbol == request.symbol)
        if not symbol_reservations:
            continue
        identity = f"request-{frozen.run_id}-{request.symbol.casefold()}"
        if (
            safe_read_bytes(
                _manifest_identity_path(raw_path, ManifestKind.REQUEST, identity),
                root,
                required=False,
            )
            is None
        ):
            continue
        publication, model = _load_published_manifest(
            root,
            raw_path,
            manifest_store,
            kind=ManifestKind.REQUEST,
            identity=identity,
            model_class=YFinanceRequestManifest,
            identity_of=lambda item: item.request_manifest_id,
        )
        if (
            model.run_id != frozen.run_id
            or model.symbol != request.symbol
            or model.start != request.start
            or model.end != request.end
            or model.client_version != IR_R1_CLIENT_VERSION
            or model.mapping_version != IR_R1_MAPPING_VERSION
            or model.read_timeout_seconds != frozen.read_timeout_seconds
            or model.max_response_bytes != frozen.max_response_bytes
            or model.max_attempts != ADAPTER_ATTEMPTS_PER_SYMBOL
            or model.max_requests_per_minute != frozen.max_requests_per_minute
            or model.safe_request_identity != endpoint_identity_for(request.symbol)
            or model.requested_at not in {item.reserved_at for item in symbol_reservations}
            or model.created_at != model.requested_at
        ):
            raise ImmutableWriteError("Recovered pre-contact IR-R1 request changed.")
        recovered.append((request.symbol, publication))
    return tuple(recovered)


def _validate_precontact_raw_namespace(
    root: Path,
    raw_path: Path,
    *,
    baseline_inventory: RawVintageInventoryManifest,
    plan_publication: PublishedManifest,
    request_publications: tuple[tuple[str, PublishedManifest], ...],
    ledger: ImmutableAttemptLedger,
    state: AttemptLedgerRecoveryState,
) -> None:
    """Refuse any raw artifact not justified before a resumed possible contact."""
    expected_paths = {item.relative_path for item in baseline_inventory.entries}
    exclusive_paths = {
        plan_publication.path.relative_to(root).as_posix(),
        *(publication.path.relative_to(root).as_posix() for _, publication in request_publications),
    }
    ledger_base = ledger.base_path.relative_to(root).as_posix()
    exclusive_paths.update(
        f"{ledger_base}/adapter/reservations/{ordinal:06d}.json"
        for ordinal in range(1, state.adapter_reservation_count + 1)
    )
    exclusive_paths.update(
        f"{ledger_base}/adapter/outcomes/{ordinal:06d}.json"
        for ordinal in range(1, state.adapter_outcome_count + 1)
    )
    exclusive_paths.update(
        f"{ledger_base}/egress/reservations/{ordinal:06d}.json"
        for ordinal in range(1, state.egress_reservation_count + 1)
    )
    exclusive_paths.update(
        f"{ledger_base}/egress/dispositions/{ordinal:06d}.json"
        for ordinal in range(1, state.egress_disposition_count + 1)
    )
    expected_paths.update(exclusive_paths)
    entries, findings = inventory_raw_tree(root, raw_path)
    if findings:
        raise ImmutableWriteError("IR-R1 pre-contact raw tree cannot be enumerated safely.")
    entry_by_path = {item.relative_path: item for item in entries}
    if set(entry_by_path) != expected_paths:
        raise ImmutableWriteError(
            "IR-R1 pre-contact raw tree contains foreign, missing, or changed evidence."
        )
    if any(entry_by_path[path].link_count != 1 for path in exclusive_paths):
        raise ImmutableWriteError("IR-R1 pre-contact child evidence lacks a unique file identity.")


def _load_exact_ir_r1_plan_publication(
    root: Path,
    raw_path: Path,
    manifest_store: ImmutableManifestStore,
    authority: ValidatedIRR1Authority,
) -> PublishedManifest:
    """Authenticate the exact frozen plan before using it as recovery lineage."""
    publication, model = _load_published_manifest(
        root,
        raw_path,
        manifest_store,
        kind=ManifestKind.PLAN,
        identity=authority.plan.plan_manifest_id,
        model_class=IncrementalAcquisitionPlan,
        identity_of=lambda item: item.plan_manifest_id,
    )
    if (
        model != authority.plan
        or publication.content_sha256 != authority.plan.content_sha256
        or publication.byte_count != len(authority.plan.canonical_bytes())
    ):
        raise ImmutableWriteError("Recovered IR-R1 plan does not bind its authority.")
    return publication


def _ledger_wip_paths(
    root: Path,
    ledger: ImmutableAttemptLedger,
    state: AttemptLedgerRecoveryState,
) -> set[str]:
    """Derive every immutable ledger file justified by its verified state."""
    ledger_base = ledger.base_path.relative_to(root).as_posix()
    paths = {
        *(
            f"{ledger_base}/adapter/reservations/{ordinal:06d}.json"
            for ordinal in range(1, state.adapter_reservation_count + 1)
        ),
        *(
            f"{ledger_base}/adapter/outcomes/{ordinal:06d}.json"
            for ordinal in range(1, state.adapter_outcome_count + 1)
        ),
        *(
            f"{ledger_base}/egress/reservations/{ordinal:06d}.json"
            for ordinal in range(1, state.egress_reservation_count + 1)
        ),
        *(
            f"{ledger_base}/egress/dispositions/{ordinal:06d}.json"
            for ordinal in range(1, state.egress_disposition_count + 1)
        ),
    }
    if state.kind in {
        AttemptLedgerRecoveryKind.SEALED_COMPLETE,
        AttemptLedgerRecoveryKind.SEALED_INCOMPLETE,
    }:
        paths.add(f"{ledger_base}/summary.json")
    return paths


def _expected_recovered_terminal_models(
    authority: ValidatedIRR1Authority,
    *,
    sessions: tuple[XNYSSession, ...],
    baseline_inventory: RawVintageInventoryManifest,
    publications: tuple[InstrumentPublication, ...],
    summary: PublishedAttemptLedgerSummary,
    first_adapter_reserved_at: datetime,
) -> tuple[QualityManifest, RunManifest, ChildSnapshotManifest]:
    """Rebuild the exact publish-last terminal graph without writing it."""
    frozen = _require_validated_authority(authority)
    finalized_at = summary.summary.recorded_at.astimezone(UTC)
    source_ids = tuple(item.source_manifest.manifest_id for item in publications)
    quality = _live_quality_manifest(
        run_id=frozen.run_id,
        snapshot_id=frozen.snapshot_id,
        sessions=sessions,
        evaluated_at=finalized_at,
    )
    run = RunManifest(
        run_id=frozen.run_id,
        started_at=first_adapter_reserved_at.astimezone(UTC),
        completed_at=finalized_at,
        data_cutoff_at=sessions[-1].close_time,
        decision_eligible_at=finalized_at,
        code_identity=frozen.implementation_commit,
        configuration_fingerprint=frozen.configuration_fingerprint,
        dependency_lock_sha256=frozen.dependency_lock_sha256,
        warehouse_schema_version=1,
        command_identity=_run_manifest_command_identity(frozen.command_identity),
        input_source_manifest_ids=source_ids,
        output_snapshot_id=frozen.snapshot_id,
        status="COMPLETE",
        validation_summary=RunValidationSummary(
            expected_instrument_count=len(CORE_UNIVERSE_SYMBOLS),
            complete_source_manifest_count=len(source_ids),
            partial_source_manifest_count=0,
            failed_source_manifest_count=0,
            invalid_source_manifest_count=0,
            warning_count=3,
        ),
        created_at=finalized_at,
    )
    child = ChildSnapshotManifest(
        snapshot_id=frozen.snapshot_id,
        parent_snapshot_id=baseline_inventory.snapshot_id,
        run_id=frozen.run_id,
        code_identity=frozen.implementation_commit,
        configuration_fingerprint=frozen.configuration_fingerprint,
        data_cutoff_at=sessions[-1].close_time,
        decision_eligible_at=finalized_at,
        universe_version_id=CORE_UNIVERSE_VERSION_ID,
        source_manifest_ids=source_ids,
        partitions=tuple(item.partition for item in publications),
        quality_manifest_id=quality.quality_manifest_id,
        quality_state="WARN",
        created_at=finalized_at,
        parent_snapshot_manifest_sha256=baseline_inventory.snapshot_manifest_sha256,
        attempt_ledger_summary_id=summary.summary.summary_id,
        attempt_ledger_summary_sha256=summary.content_sha256,
        attempt_ledger_summary_byte_count=summary.byte_count,
        attempt_plan_sha256=authority.plan.content_sha256,
    )
    return quality, run, child


def _load_optional_exact_terminal_manifest[ModelT: BaseModel](
    root: Path,
    raw_path: Path,
    manifest_store: ImmutableManifestStore,
    *,
    kind: str,
    identity: str,
    model_class: type[ModelT],
    identity_of: Callable[[ModelT], str],
    expected_model: ModelT,
) -> PublishedManifest | None:
    """Authenticate one optional terminal WIP publication by canonical bytes."""
    terminal_path = _manifest_identity_path(raw_path, kind, identity)
    if safe_read_bytes(terminal_path, root, required=False) is None:
        return None
    publication, _model = _load_published_manifest(
        root,
        raw_path,
        manifest_store,
        kind=kind,
        identity=identity,
        model_class=model_class,
        identity_of=identity_of,
    )
    if safe_read_bytes(publication.path, root) != canonical_manifest_bytes(
        cast(ManifestModel, expected_model)
    ):
        raise ImmutableWriteError(f"IR-R1 WIP terminal {kind} manifest changed.")
    return publication


def _authenticate_ir_r1_baseline_wip(
    root: Path,
    *,
    authority: ValidatedIRR1Authority,
    sessions: tuple[XNYSSession, ...],
    loaded_inventory: tuple[
        tuple[RawVintageInventoryManifest, ...],
        RawUnionInventoryManifest,
    ],
    plan_publication: PublishedManifest | None,
    ledger: ImmutableAttemptLedger | None,
    state: AttemptLedgerRecoveryState,
) -> _AuthenticatedIRR1WIPAnchor:
    """Authenticate one exact run-specific WIP tree over the immutable baseline."""
    frozen = _require_validated_authority(authority)
    vintages, union = loaded_inventory
    if type(vintages) is not tuple or len(vintages) != 1:
        raise ImmutableWriteError("IR-R1 WIP recovery requires one baseline-only activation.")
    baseline = vintages[0]
    try:
        rebuilt = build_raw_union_inventory(
            union_inventory_id=union.union_inventory_id,
            vintages=(baseline,),
        )
    except ValueError as exc:
        raise ImmutableWriteError("IR-R1 WIP active baseline is invalid.") from exc
    production_execution = _is_production_root(root)
    production_parent_binding_changed = production_execution and (
        baseline.inventory_id != frozen.parent_inventory_id
        or baseline.snapshot_id != frozen.parent_snapshot_id
        or baseline.snapshot_manifest_sha256 != frozen.parent_snapshot_manifest_sha256
        or baseline.aggregate_sha256 != frozen.parent_inventory_aggregate_sha256
    )
    if (
        type(baseline) is not RawVintageInventoryManifest
        or type(union) is not RawUnionInventoryManifest
        or (production_execution and baseline.inventory_id != ADMITTED_RAW_BASELINE_ID)
        or (production_execution and baseline.snapshot_id != ADMITTED_RAW_SNAPSHOT_ID)
        or (
            production_execution
            and baseline.snapshot_manifest_sha256 != ADMITTED_RAW_INVENTORY.snapshot_manifest_sha256
        )
        or (
            production_execution
            and baseline.aggregate_sha256 != ADMITTED_RAW_INVENTORY.aggregate_sha256
        )
        or production_parent_binding_changed
        or union.union_inventory_id != IR_R1_BASELINE_UNION_ID
        or rebuilt != union
        or union.entries != baseline.entries
    ):
        raise ImmutableWriteError("IR-R1 WIP active baseline anchor changed.")
    raw_path = root / Path(IR_R1_RAW_DESTINATION)
    if plan_publication is not None and (
        plan_publication.path
        != _manifest_identity_path(
            raw_path,
            ManifestKind.PLAN,
            authority.plan.plan_manifest_id,
        )
        or plan_publication.content_sha256 != authority.plan.content_sha256
    ):
        raise ImmutableWriteError("IR-R1 WIP plan publication is foreign.")

    expected_paths = {item.relative_path for item in baseline.entries}
    if plan_publication is not None:
        expected_paths.add(plan_publication.path.relative_to(root).as_posix())
    manifest_store = ImmutableManifestStore(root, raw_path / "manifests")
    reservations: tuple[AdapterAttemptReservation, ...] = ()
    request_publications: tuple[tuple[str, PublishedManifest], ...] = ()
    if ledger is None:
        if state.kind is not AttemptLedgerRecoveryKind.EMPTY or any(
            (
                state.adapter_reservation_count,
                state.adapter_outcome_count,
                state.egress_reservation_count,
                state.egress_disposition_count,
            )
        ):
            raise ImmutableWriteError("IR-R1 WIP ledger state is missing its exact namespace.")
    else:
        if plan_publication is None:
            raise ImmutableWriteError("IR-R1 WIP ledger exists without its exact frozen plan.")
        expected_ledger_path = raw_path / "attempt-ledgers" / frozen.run_id
        if ledger.base_path != expected_ledger_path or ledger.recovery_state() != state:
            raise ImmutableWriteError("IR-R1 WIP ledger identity changed.")
        expected_paths.update(_ledger_wip_paths(root, ledger, state))
        reservations = ledger.verified_adapter_reservations()
        request_publications = _recover_precontact_requests(
            root,
            authority=authority,
            ledger=ledger,
        )
        expected_paths.update(
            publication.path.relative_to(root).as_posix()
            for _symbol, publication in request_publications
        )

    request_models: dict[str, YFinanceRequestManifest] = {}
    for symbol, expected_publication in request_publications:
        publication, model = _load_published_manifest(
            root,
            raw_path,
            manifest_store,
            kind=ManifestKind.REQUEST,
            identity=f"request-{frozen.run_id}-{symbol.casefold()}",
            model_class=YFinanceRequestManifest,
            identity_of=lambda item: item.request_manifest_id,
        )
        if publication != expected_publication:
            raise ImmutableWriteError("IR-R1 WIP request publication identity changed.")
        request_models[symbol] = model

    all_source_statuses = (
        SourceManifestStatus.COMPLETE,
        SourceManifestStatus.PARTIAL,
        SourceManifestStatus.INVALID,
        SourceManifestStatus.FAILED,
    )
    for reservation in reservations:
        loaded_source = _load_response_source_for_attempt(
            root,
            raw_path,
            manifest_store,
            run_id=frozen.run_id,
            symbol=reservation.symbol,
            attempt_number=reservation.symbol_attempt_ordinal,
            allowed_statuses=all_source_statuses,
        )
        if loaded_source is None:
            continue
        request_model = request_models.get(reservation.symbol)
        if (
            request_model is None
            or ledger is None
            or ledger.egress_disposition_for(reservation) is not EgressDisposition.CONTACTED
        ):
            raise ImmutableWriteError(
                "IR-R1 WIP response lacks exact request and CONTACTED lineage."
            )
        source_publication, source_model = loaded_source
        _validate_recovered_live_source(
            source_model,
            request=request_model,
            reservation=reservation,
        )
        raw_store = ImmutablePayloadStore(root, raw_path / "responses")
        stored = _load_response_payload(root, raw_store, source_model)
        expected_paths.update(
            {
                source_publication.path.relative_to(root).as_posix(),
                stored.path.relative_to(root).as_posix(),
            }
        )

    if state.kind is AttemptLedgerRecoveryKind.SEALED_COMPLETE:
        if ledger is None:  # pragma: no cover - excluded by state validation above
            raise ImmutableWriteError("IR-R1 COMPLETE WIP lacks its ledger.")
        (
            publications,
            _response_attempts,
            recovered_requests,
            summary,
            first_adapter_reserved_at,
        ) = _recover_live_responses(
            root,
            authority=authority,
            sessions=sessions,
            ledger=ledger,
        )
        if recovered_requests != request_publications:
            raise ImmutableWriteError("IR-R1 COMPLETE WIP request graph changed.")
        quality, run, child = _expected_recovered_terminal_models(
            authority,
            sessions=sessions,
            baseline_inventory=baseline,
            publications=publications,
            summary=summary,
            first_adapter_reserved_at=first_adapter_reserved_at,
        )
        quality_publication = _load_optional_exact_terminal_manifest(
            root,
            raw_path,
            manifest_store,
            kind=ManifestKind.QUALITY,
            identity=quality.quality_manifest_id,
            model_class=QualityManifest,
            identity_of=lambda item: item.quality_manifest_id,
            expected_model=quality,
        )
        run_publication = _load_optional_exact_terminal_manifest(
            root,
            raw_path,
            manifest_store,
            kind=ManifestKind.RUN,
            identity=run_manifest_identity(frozen.run_id, "COMPLETE"),
            model_class=RunManifest,
            identity_of=lambda item: run_manifest_identity(item.run_id, item.status),
            expected_model=run,
        )
        child_publication = _load_optional_exact_terminal_manifest(
            root,
            raw_path,
            manifest_store,
            kind=ManifestKind.CHILD_SNAPSHOT,
            identity=child.snapshot_id,
            model_class=ChildSnapshotManifest,
            identity_of=lambda item: item.snapshot_id,
            expected_model=child,
        )
        terminal_publications = tuple(
            publication
            for publication in (
                quality_publication,
                run_publication,
                child_publication,
            )
            if publication is not None
        )
        expected_paths.update(
            publication.path.relative_to(root).as_posix() for publication in terminal_publications
        )
        if (run_publication is not None and quality_publication is None) or (
            child_publication is not None
            and (quality_publication is None or run_publication is None)
        ):
            raise ImmutableWriteError("IR-R1 WIP terminal publication order is invalid.")

    entries, findings = inventory_raw_tree(root, raw_path)
    if findings:
        raise ImmutableWriteError("IR-R1 WIP raw tree cannot be enumerated safely.")
    entry_by_path = {item.relative_path: item for item in entries}
    if set(entry_by_path) != expected_paths:
        raise ImmutableWriteError(
            "IR-R1 WIP raw tree contains foreign, missing, or unbound evidence."
        )
    baseline_by_path = {item.relative_path: item for item in baseline.entries}
    for relative_path, identity in baseline_by_path.items():
        observed = entry_by_path[relative_path]
        if observed.byte_count != identity.byte_count or observed.sha256 != identity.sha256:
            raise ImmutableWriteError("IR-R1 WIP admitted baseline identity changed.")
    if any(entry_by_path[path].link_count != 1 for path in expected_paths - set(baseline_by_path)):
        raise ImmutableWriteError("IR-R1 WIP evidence lacks a unique file identity.")
    return _AuthenticatedIRR1WIPAnchor(
        root=root,
        baseline_inventory=baseline,
        union=union,
        entries=entries,
        _seal=_WIP_RECOVERY_ANCHOR_SEAL,
    )


def _authenticate_ir_r1_active_completion(
    root: Path,
    *,
    authority: ValidatedIRR1Authority,
    sessions: tuple[XNYSSession, ...],
    loaded_inventory: tuple[
        tuple[RawVintageInventoryManifest, ...],
        RawUnionInventoryManifest,
    ],
    plan_publication: PublishedManifest,
    ledger: ImmutableAttemptLedger,
    state: AttemptLedgerRecoveryState,
) -> None:
    """Bind an already-active union to this authority's exact completed child."""
    frozen = _require_validated_authority(authority)
    vintages, union = loaded_inventory
    if len(vintages) != 2 or state.kind is not AttemptLedgerRecoveryKind.SEALED_COMPLETE:
        raise ImmutableWriteError(
            "IR-R1 active inventory is not the exact current completed union."
        )
    baseline_candidates = tuple(
        vintage
        for vintage in vintages
        if any(
            "/manifests/snapshots/identity-sha256/" in f"/{entry.relative_path}"
            for entry in vintage.entries
        )
    )
    if len(baseline_candidates) != 1:
        raise ImmutableWriteError("IR-R1 active inventory lacks one exact initial parent vintage.")
    baseline = baseline_candidates[0]
    try:
        baseline_union = build_raw_union_inventory(
            union_inventory_id=IR_R1_BASELINE_UNION_ID,
            vintages=(baseline,),
        )
    except ValueError as exc:
        raise ImmutableWriteError("IR-R1 active parent vintage is invalid.") from exc
    anchor = _authenticate_ir_r1_baseline_wip(
        root,
        authority=authority,
        sessions=sessions,
        loaded_inventory=((baseline,), baseline_union),
        plan_publication=plan_publication,
        ledger=ledger,
        state=state,
    )

    raw_path = root / Path(IR_R1_RAW_DESTINATION)
    child_path = _manifest_identity_path(
        raw_path,
        ManifestKind.CHILD_SNAPSHOT,
        frozen.snapshot_id,
    )
    child_payload = safe_read_bytes(child_path, root, required=False)
    if child_payload is None:
        raise ImmutableWriteError(
            "IR-R1 active inventory lacks the exact current child publication."
        )
    child_sha256 = hashlib.sha256(child_payload).hexdigest().upper()
    baseline_paths = {entry.relative_path for entry in baseline.entries}
    child_entries = raw_inventory_file_identities(
        tuple(entry for entry in anchor.entries if entry.relative_path not in baseline_paths)
    )
    expected_child = build_raw_vintage_inventory(
        inventory_id=f"raw-inventory-{frozen.snapshot_id}",
        snapshot_id=frozen.snapshot_id,
        snapshot_manifest_sha256=child_sha256,
        entries=child_entries,
    )
    expected_union = build_raw_union_inventory(
        union_inventory_id=f"raw-union-{frozen.run_id}",
        vintages=(baseline, expected_child),
    )
    observed_by_id = {vintage.inventory_id: vintage for vintage in vintages}
    expected_by_id = {
        baseline.inventory_id: baseline,
        expected_child.inventory_id: expected_child,
    }
    if observed_by_id != expected_by_id or union != expected_union:
        raise ImmutableWriteError("IR-R1 active inventory is not bound to the exact current child.")
    report = verify_versioned_raw_inventory(
        root,
        raw_path,
        vintages=vintages,
        union=union,
    )
    if report.status not in {"PASS", "WARN"} or report.findings:
        raise ImmutableWriteError("IR-R1 exact current completed inventory did not verify.")


def _authenticate_ir_r1_existing_activation(
    root: Path,
    *,
    authority: ValidatedIRR1Authority,
    sessions: tuple[XNYSSession, ...],
    loaded_inventory: tuple[
        tuple[RawVintageInventoryManifest, ...],
        RawUnionInventoryManifest,
    ]
    | None,
    plan_publication: PublishedManifest | None,
    ledger: ImmutableAttemptLedger | None,
    state: AttemptLedgerRecoveryState,
) -> _AuthenticatedIRR1WIPAnchor | None:
    """Classify NONE, exact baseline-only, or exact completed activation."""
    if loaded_inventory is None:
        if plan_publication is not None or ledger is not None:
            raise ImmutableWriteError(
                "IR-R1 current-run evidence exists without its active baseline."
            )
        return None
    vintages, _union = loaded_inventory
    if len(vintages) == 1:
        return _authenticate_ir_r1_baseline_wip(
            root,
            authority=authority,
            sessions=sessions,
            loaded_inventory=loaded_inventory,
            plan_publication=plan_publication,
            ledger=ledger,
            state=state,
        )
    if plan_publication is None or ledger is None:
        raise ImmutableWriteError(
            "IR-R1 foreign active inventory lacks exact current completion evidence."
        )
    _authenticate_ir_r1_active_completion(
        root,
        authority=authority,
        sessions=sessions,
        loaded_inventory=loaded_inventory,
        plan_publication=plan_publication,
        ledger=ledger,
        state=state,
    )
    return None


@dataclass(frozen=True, slots=True)
class IRR1RunResult:
    """Secret-free result of a completed or recovered frozen IR-R1 run."""

    run_id: str
    snapshot_id: str
    cutoff: date
    session_count_per_symbol: int
    instrument_count: int
    response_attempt_count: int
    adapter_attempt_count: int
    http_egress_count: int
    authority_consumed: bool
    snapshot_sha256: str
    inventory_status: str
    recovered_without_contact: bool

    def as_dict(self) -> dict[str, object]:
        return {
            "mode": "RUN",
            "run_id": self.run_id,
            "snapshot_id": self.snapshot_id,
            "cutoff": self.cutoff.isoformat(),
            "session_count_per_symbol": self.session_count_per_symbol,
            "instrument_count": self.instrument_count,
            "response_attempt_count": self.response_attempt_count,
            "adapter_attempt_count": self.adapter_attempt_count,
            "http_egress_count": self.http_egress_count,
            "authority_consumed": self.authority_consumed,
            "snapshot_sha256": self.snapshot_sha256,
            "inventory_status": self.inventory_status,
            "recovered_without_contact": self.recovered_without_contact,
        }

    def to_json(self) -> str:
        return json.dumps(self.as_dict(), indent=2, ensure_ascii=True, sort_keys=True)


def render_ir_r1_result(result: IRR1RunResult) -> str:
    return (
        f"IR-R1 second raw vintage complete: run={result.run_id}; "
        f"snapshot={result.snapshot_id}; instruments={result.instrument_count}; "
        f"sessions={result.session_count_per_symbol}; attempts={result.adapter_attempt_count}; "
        f"responses={result.response_attempt_count}; http_egresses={result.http_egress_count}; "
        f"inventory={result.inventory_status}; sha256={result.snapshot_sha256}; "
        f"recovered_without_contact={str(result.recovered_without_contact).lower()}."
    )


def _policy_from_authority(authority: FrozenIRR1Authority) -> IncrementalRehearsalPolicy:
    return IncrementalRehearsalPolicy(
        read_timeout_seconds=authority.read_timeout_seconds,
        max_response_bytes=authority.max_response_bytes,
        max_requests_per_minute=authority.max_requests_per_minute,
        base_backoff_seconds=authority.retry_policy.base_backoff_seconds,
        max_backoff_seconds=authority.retry_policy.max_backoff_seconds,
        jitter_seconds=authority.retry_policy.jitter_seconds,
    )


@dataclass(frozen=True, slots=True)
class IRR1RuntimeEvidence:
    """Second-pass tracked-code, dependency, and warehouse evidence for execution."""

    governance: TrackedIRR1Governance
    dependency_lock_sha256: str
    dependency_runtime_schema_version: str
    python_executable_sha256: str
    dependency_runtime_inventory_sha256: str
    python_runtime_identity_sha256: str
    warehouse_schema_version: Literal[1]


def collect_ir_r1_runtime_evidence(
    settings: Settings,
    validated: ValidatedIRR1Authority,
) -> IRR1RuntimeEvidence:
    """Re-prove governance and bind the launcher's retained runtime after settings."""
    authority = _require_validated_authority(validated)
    root = validate_project_root(settings.project.authorized_root)
    expected_path = root / IR_R1_AUTHORITY_RELATIVE_PATH
    if (
        validated.source_path is None
        or validated.governance is None
        or not _same_lexical_path(validated.source_path, expected_path)
    ):
        raise SourceAccessNotAuthorizedError(
            "A real IR-R1 RUN requires the exact tracked project-local authority records."
        )
    authority_payload = _read_authority_candidate(expected_path, root)
    if authority_payload != validated.canonical_bytes:
        raise SourceAccessNotAuthorizedError(
            "The tracked IR-R1 runtime authority changed after the CLI gate."
        )
    governance = _validate_tracked_ir_r1_governance(
        root,
        authority,
        authority_payload,
    )
    if governance != validated.governance:
        raise SourceAccessNotAuthorizedError(
            "The tracked IR-R1 governance commit changed after the CLI gate."
        )
    try:
        lock_payload = safe_read_bytes(root / "requirements.lock", root)
        lock_sha256 = hashlib.sha256(lock_payload).hexdigest().upper()
        finder = sys.meta_path[0] if sys.meta_path else None
        dependency_runtime = _retained_ir_r1_dependency_identity(
            finder,
            schema_version=authority.dependency_runtime_schema_version,
            inventory_sha256=authority.dependency_runtime_inventory_sha256,
            python_executable_sha256=authority.python_executable_sha256,
            python_identity_sha256=authority.python_runtime_identity_sha256,
        )
        status = read_database_status(settings.paths.database, root)
    except (GovernedFileError, OSError, PathContainmentError) as exc:
        raise SourceAccessNotAuthorizedError(
            "IR-R1 runtime dependency or warehouse evidence could not be read safely."
        ) from exc
    if (
        lock_sha256 != authority.dependency_lock_sha256
        or dependency_runtime[-1] != 1
        or not status.is_current
        or status.current_version != 1
        or status.latest_version != 1
    ):
        raise SourceAccessNotAuthorizedError(
            "IR-R1 dependency lock or warehouse Migration 1 state changed."
        )
    return IRR1RuntimeEvidence(
        governance=governance,
        dependency_lock_sha256=lock_sha256,
        dependency_runtime_schema_version=dependency_runtime[0],
        dependency_runtime_inventory_sha256=dependency_runtime[1],
        python_executable_sha256=dependency_runtime[2],
        python_runtime_identity_sha256=dependency_runtime[3],
        warehouse_schema_version=1,
    )


def _validate_runtime_binding(
    settings: Settings,
    validated: ValidatedIRR1Authority,
    runtime: IRR1RuntimeEvidence,
) -> Path:
    authority = _require_validated_authority(validated)
    root = validate_project_root(settings.project.authorized_root)
    if validated.source_path is None:
        raise SourceAccessNotAuthorizedError(
            "A real IR-R1 RUN requires the exact project-local runtime authority artifact."
        )
    expected_authority_path = root / IR_R1_AUTHORITY_RELATIVE_PATH
    try:
        authority_path = Path(os.path.abspath(validated.source_path))
    except OSError as exc:
        raise SourceAccessNotAuthorizedError("The IR-R1 authority path is invalid.") from exc
    if authority_path != expected_authority_path or (
        safe_read_bytes(expected_authority_path, root) != validated.canonical_bytes
    ):
        raise SourceAccessNotAuthorizedError(
            "The project-local IR-R1 authority artifact changed after its first gate."
        )
    _validate_live_current_phase_binding(validated)
    source = settings.source
    if (
        settings.fingerprint() != authority.configuration_fingerprint
        or validated.governance is None
        or runtime.governance != validated.governance
        or runtime.governance.review_record.implementation_commit != authority.implementation_commit
        or runtime.governance.implementation_surface_sha256
        != authority.implementation_surface_sha256
        or runtime.dependency_lock_sha256 != authority.dependency_lock_sha256
        or runtime.dependency_runtime_schema_version != authority.dependency_runtime_schema_version
        or runtime.python_executable_sha256 != authority.python_executable_sha256
        or runtime.dependency_runtime_inventory_sha256
        != authority.dependency_runtime_inventory_sha256
        or runtime.python_runtime_identity_sha256 != authority.python_runtime_identity_sha256
        or runtime.warehouse_schema_version != 1
        or source.network_enabled is not True
        or source.credential_env_var is not None
        or source.provider_id != "yahoo_finance"
        or source.client_library != "yfinance"
        or source.mapping_version != IR_R1_MAPPING_VERSION
        or source.history_basis != "LATEST_REVISED_HISTORY"
        or source.allowed_hosts != IR_R1_ALLOWED_HOSTS
        or source.allowed_path_prefixes != IR_R1_ALLOWED_PATHS
        or source.max_pages != 1
        or source.read_timeout_seconds != authority.read_timeout_seconds
        or source.max_response_bytes != authority.max_response_bytes
        or source.max_requests_per_minute != authority.max_requests_per_minute
        or source.retry.max_attempts != ADAPTER_ATTEMPTS_PER_SYMBOL
        or source.retry.base_backoff_seconds != authority.retry_policy.base_backoff_seconds
        or source.retry.max_backoff_seconds != authority.retry_policy.max_backoff_seconds
        or source.retry.jitter_seconds != authority.retry_policy.jitter_seconds
        or source.raw_path != root / Path(IR_R1_RAW_DESTINATION)
    ):
        raise SourceAccessNotAuthorizedError(
            "Runtime settings or implementation do not match the frozen IR-R1 authority."
        )
    return root


def run_authorized_incremental_acquisition(
    authority: ValidatedIRR1Authority,
    *,
    client: GovernedIncrementalHistoryClient[PendingHistoryLike],
    destination: LiveIncrementalRawDestination,
    ledger: ImmutableAttemptLedger,
    clock: Callable[[], datetime],
    sleep: Callable[[float], None],
    jitter_fraction: Callable[[], float],
) -> IncrementalRunResult[InstrumentPublication]:
    """Exercise the exact common executor after a separately validated authority gate."""
    frozen = _require_validated_authority(authority)
    if (
        ledger.run_id != frozen.run_id
        or ledger.plan_sha256 != authority.plan.content_sha256
        or destination._authority != authority
    ):
        raise SourceAccessNotAuthorizedError("IR-R1 composition inputs are not authority-bound.")
    permit = _issue_incremental_run_permit(
        authority.plan,
        authority_sha256=authority.content_sha256,
    )
    policy = RetryPolicy(
        max_attempts=ADAPTER_ATTEMPTS_PER_SYMBOL,
        base_backoff_seconds=frozen.retry_policy.base_backoff_seconds,
        max_backoff_seconds=frozen.retry_policy.max_backoff_seconds,
        jitter_seconds=frozen.retry_policy.jitter_seconds,
    )
    return run_incremental_acquisition(
        authority.plan,
        client=client,
        destination=destination,
        ledger=ledger,
        retry_policy=policy,
        clock=clock,
        sleep=sleep,
        jitter_fraction=jitter_fraction,
        run_permit=permit,
    )


def _result_from_completion(
    authority: ValidatedIRR1Authority,
    destination: LiveIncrementalRawDestination,
    summary: PublishedAttemptLedgerSummary,
    *,
    recovered: bool,
) -> IRR1RunResult:
    frozen = _require_validated_authority(authority)
    completion = destination.live_completion
    if completion is None:
        raise ImmutableWriteError("IR-R1 terminal child completion was not retained.")
    return IRR1RunResult(
        run_id=frozen.run_id,
        snapshot_id=completion.snapshot_model.snapshot_id,
        cutoff=frozen.cutoff,
        session_count_per_symbol=frozen.xnys_session_count,
        instrument_count=len(CORE_UNIVERSE_SYMBOLS),
        response_attempt_count=len(destination._response_attempts),
        adapter_attempt_count=summary.summary.adapter_reservation_count,
        http_egress_count=summary.summary.egress_reservation_count,
        authority_consumed=summary.summary.authority_consumed,
        snapshot_sha256=completion.snapshot_manifest.content_sha256,
        inventory_status=completion.inventory_report.status,
        recovered_without_contact=recovered,
    )


def _ir_r1_clock_utc(clock: Callable[[], datetime]) -> datetime:
    observed = clock()
    if type(observed) is not datetime or observed.tzinfo is None or observed.utcoffset() is None:
        raise SourceConfigurationError("IR-R1 clock must return an aware datetime.")
    return observed.astimezone(UTC)


def _validate_contact_capable_start(
    *,
    cutoff: date,
    execution_started_at: datetime,
    recovery_kind: AttemptLedgerRecoveryKind,
) -> None:
    """Revalidate freshness only for a lifecycle that can still contact Yahoo."""
    if recovery_kind not in {
        AttemptLedgerRecoveryKind.EMPTY,
        AttemptLedgerRecoveryKind.RESUMABLE_NO_CONTACT,
    }:
        raise SourceAccessNotAuthorizedError(
            "IR-R1 non-contact recovery state cannot enter the live transport path."
        )
    _validate_latest_prior_session(cutoff, execution_started_at)


def execute_frozen_ir_r1(
    settings: Settings,
    authority: ValidatedIRR1Authority,
    *,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
    sleep: Callable[[float], None] = time_module.sleep,
    jitter_fraction: Callable[[], float] = random.random,
    runtime_collector: Callable[
        [Settings, ValidatedIRR1Authority], IRR1RuntimeEvidence
    ] = collect_ir_r1_runtime_evidence,
    client_factory: Callable[
        [ImmutableAttemptLedger], GovernedIncrementalHistoryClient[PendingHistoryLike]
    ]
    | None = None,
    source_runtime_permit: IRR1SourceRuntimePermit | None = None,
    synthetic_execution_permit: IRR1SyntheticExecutionPermit | None = None,
) -> IRR1RunResult:
    """Execute or finalize one exact live second vintage after every frozen gate."""
    execution_started_at = _ir_r1_clock_utc(clock)
    frozen = _require_validated_authority(authority)
    runtime = runtime_collector(settings, authority)
    root = _validate_runtime_binding(settings, authority, runtime)
    production_execution = _is_production_root(root)
    if production_execution:
        if client_factory is not None or synthetic_execution_permit is not None:
            raise SourceAccessNotAuthorizedError(
                "IR-R1 production execution prohibits injected clients or test permits."
            )
        _validate_ir_r1_source_runtime_permit(authority, source_runtime_permit)
    else:
        if client_factory is None or source_runtime_permit is not None:
            raise SourceAccessNotAuthorizedError(
                "Non-production IR-R1 execution requires an injected test client only."
            )
        _validate_ir_r1_synthetic_execution_permit(
            root,
            authority,
            synthetic_execution_permit,
        )
    sessions = xnys_sessions(FROZEN_HISTORY_START, frozen.cutoff)
    if len(sessions) != frozen.xnys_session_count:
        raise SourceAccessNotAuthorizedError("IR-R1 runtime XNYS window changed.")
    raw_path = root / Path(IR_R1_RAW_DESTINATION)
    ledger_path = raw_path / "attempt-ledgers" / frozen.run_id
    summary_exists = safe_read_bytes(ledger_path / "summary.json", root, required=False) is not None
    first_adapter_exists = (
        safe_read_bytes(
            ledger_path / "adapter/reservations/000001.json",
            root,
            required=False,
        )
        is not None
    )
    plan_identity_path = _manifest_identity_path(
        raw_path,
        ManifestKind.PLAN,
        authority.plan.plan_manifest_id,
    )
    plan_exists = safe_read_bytes(plan_identity_path, root, required=False) is not None
    manifest_store = ImmutableManifestStore(root, raw_path / "manifests")
    plan_publication = (
        _load_exact_ir_r1_plan_publication(
            root,
            raw_path,
            manifest_store,
            authority,
        )
        if plan_exists
        else None
    )
    try:
        active_inventory = load_versioned_raw_inventory(
            root,
            Path(IR_R1_INVENTORY_DESTINATION),
        )
    except (TypeError, ValueError) as exc:
        raise ImmutableWriteError("IR-R1 active raw-inventory chain is invalid.") from exc
    active_inventory_exists = active_inventory is not None
    ledger_has_events = summary_exists or first_adapter_exists
    run_specific_continuation = ledger_has_events or plan_exists
    if not ledger_has_events:
        _validate_latest_prior_session(frozen.cutoff, execution_started_at)
    ledger_namespace_exists = os.path.lexists(ledger_path)
    if ledger_namespace_exists and plan_publication is None:
        raise ImmutableWriteError("IR-R1 WIP ledger exists without its exact frozen plan.")
    ledger: ImmutableAttemptLedger | None = None
    recovery = AttemptLedgerRecoveryState(
        kind=AttemptLedgerRecoveryKind.EMPTY,
        adapter_reservation_count=0,
        adapter_outcome_count=0,
        egress_reservation_count=0,
        egress_disposition_count=0,
    )
    if ledger_namespace_exists:
        ledger = ImmutableAttemptLedger(
            root,
            ledger_path,
            run_id=frozen.run_id,
            plan_sha256=authority.plan.content_sha256,
            create_missing_directories=False,
        )
        recovery = ledger.recovery_state()

    continuation_evidence = run_specific_continuation or active_inventory_exists
    wip_anchor = _authenticate_ir_r1_existing_activation(
        root,
        authority=authority,
        sessions=sessions,
        loaded_inventory=active_inventory,
        plan_publication=plan_publication,
        ledger=ledger,
        state=recovery,
    )
    if wip_anchor is None:
        parent = _load_live_parent_evidence(
            root,
            allow_child_evidence=continuation_evidence,
        )
    else:
        parent = _load_live_parent_evidence(
            root,
            allow_child_evidence=True,
            wip_anchor=wip_anchor,
        )
    if not continuation_evidence:
        baseline_union = build_raw_union_inventory(
            union_inventory_id=IR_R1_BASELINE_UNION_ID,
            vintages=(parent.baseline_inventory,),
        )
        publish_versioned_raw_inventory(
            root,
            Path(IR_R1_INVENTORY_DESTINATION),
            raw_path=raw_path,
            activation_mode=("ADMITTED_LIVE" if production_execution else "SYNTHETIC_REHEARSAL"),
            vintages=(parent.baseline_inventory,),
            union=baseline_union,
            admitted_baseline_report=(parent.baseline_report if production_execution else None),
        )
    if plan_publication is None:
        plan_publication = manifest_store.publish(authority.plan)
    if (
        plan_publication.content_sha256 != authority.plan.content_sha256
        or plan_publication.byte_count != len(authority.plan.canonical_bytes())
    ):
        raise ImmutableWriteError("IR-R1 plan publication does not bind its authority.")
    if ledger is None:
        ledger = ImmutableAttemptLedger(
            root,
            ledger_path,
            run_id=frozen.run_id,
            plan_sha256=authority.plan.content_sha256,
        )
    policy = _policy_from_authority(frozen)
    recovery = ledger.recovery_state()

    def finalize_recovered() -> IRR1RunResult:
        (
            publications,
            response_attempts,
            requests,
            summary,
            first_adapter_reserved_at,
        ) = _recover_live_responses(
            root,
            authority=authority,
            sessions=sessions,
            ledger=ledger,
        )
        destination = LiveIncrementalRawDestination(
            root,
            authority=authority,
            sessions=sessions,
            policy=policy,
            clock=clock,
            parent=parent.graph,
            baseline_inventory=parent.baseline_inventory,
            baseline_report=parent.baseline_report,
            attempt_plan_manifest=plan_publication,
            recovered_publications=publications,
            recovered_attempts=response_attempts,
            recovered_requests=requests,
            recovered_first_adapter_reserved_at=first_adapter_reserved_at,
            synthetic_execution_permit=synthetic_execution_permit,
        )
        destination.publish_complete(authority.plan, publications, summary)
        return _result_from_completion(
            authority,
            destination,
            summary,
            recovered=True,
        )

    if recovery.kind is AttemptLedgerRecoveryKind.SEALED_COMPLETE:
        return finalize_recovered()
    if recovery.kind is AttemptLedgerRecoveryKind.UNSEALED_COMPLETE:
        ledger.summarize(
            require_complete=True,
            recorded_at=_ir_r1_clock_utc(clock),
        )
        return finalize_recovered()
    if recovery.kind is AttemptLedgerRecoveryKind.SEALED_INCOMPLETE:
        raise SourceAccessNotAuthorizedError(
            "IR-R1 has a sealed incomplete lifecycle; no re-contact is authorized."
        )
    if recovery.kind is AttemptLedgerRecoveryKind.CONTACT_OR_UNKNOWN:
        ledger.summarize(
            require_complete=False,
            recorded_at=_ir_r1_clock_utc(clock),
        )
        raise SourceAccessNotAuthorizedError(
            "IR-R1 has contacted or contact-possible evidence; no re-contact is authorized."
        )
    if recovery.kind is AttemptLedgerRecoveryKind.RESUMABLE_NO_CONTACT:
        _validate_contact_capable_start(
            cutoff=frozen.cutoff,
            execution_started_at=execution_started_at,
            recovery_kind=recovery.kind,
        )
        recovery = ledger.reconcile_proven_no_contact_interruption(
            recorded_at=_ir_r1_clock_utc(clock),
        )
        if recovery.kind is AttemptLedgerRecoveryKind.EXHAUSTED_NO_CONTACT:
            ledger.summarize(
                require_complete=False,
                recorded_at=_ir_r1_clock_utc(clock),
            )
            raise SourceAccessNotAuthorizedError(
                "IR-R1 proved no contact, but its frozen adapter-attempt scope is exhausted."
            )
        if recovery.kind is not AttemptLedgerRecoveryKind.RESUMABLE_NO_CONTACT:
            raise SourceAccessNotAuthorizedError(
                "IR-R1 prior attempt evidence cannot be resumed safely."
            )
    elif recovery.kind is AttemptLedgerRecoveryKind.EXHAUSTED_NO_CONTACT:
        recovery = ledger.reconcile_proven_no_contact_interruption(
            recorded_at=_ir_r1_clock_utc(clock),
        )
        if recovery.kind is not AttemptLedgerRecoveryKind.EXHAUSTED_NO_CONTACT:
            raise SourceAccessNotAuthorizedError(
                "IR-R1 exhausted attempt evidence cannot be finalized safely."
            )
        ledger.summarize(
            require_complete=False,
            recorded_at=_ir_r1_clock_utc(clock),
        )
        raise SourceAccessNotAuthorizedError(
            "IR-R1 proved no contact, but its frozen adapter-attempt scope is exhausted."
        )
    elif recovery.kind is not AttemptLedgerRecoveryKind.EMPTY:
        raise SourceAccessNotAuthorizedError("IR-R1 recovery state is invalid.")

    if recovery.kind is AttemptLedgerRecoveryKind.EMPTY:
        _validate_contact_capable_start(
            cutoff=frozen.cutoff,
            execution_started_at=execution_started_at,
            recovery_kind=recovery.kind,
        )

    recovered_requests = _recover_precontact_requests(
        root,
        authority=authority,
        ledger=ledger,
    )
    _validate_precontact_raw_namespace(
        root,
        raw_path,
        baseline_inventory=parent.baseline_inventory,
        plan_publication=plan_publication,
        request_publications=recovered_requests,
        ledger=ledger,
        state=recovery,
    )
    destination = LiveIncrementalRawDestination(
        root,
        authority=authority,
        sessions=sessions,
        policy=policy,
        clock=clock,
        parent=parent.graph,
        baseline_inventory=parent.baseline_inventory,
        baseline_report=parent.baseline_report,
        attempt_plan_manifest=plan_publication,
        recovered_requests=recovered_requests,
        synthetic_execution_permit=synthetic_execution_permit,
    )
    if production_execution:
        _validate_ir_r1_source_runtime_permit(authority, source_runtime_permit)
        from mrie.sources.yfinance_live import LiveYFinanceClientConfig, YFinanceLiveClient

        _validate_ir_r1_source_runtime_permit(
            authority,
            source_runtime_permit,
            required_modules=(
                *_IR_R1_REQUIRED_SOURCE_MODULES,
                "mrie.sources.yfinance_live",
            ),
        )

        config = LiveYFinanceClientConfig(
            root=root,
            cache_path=None,
            max_requests_per_minute=frozen.max_requests_per_minute,
            read_timeout_seconds=frozen.read_timeout_seconds,
            max_response_bytes=frozen.max_response_bytes,
        )

        def default_client_factory(
            bound_ledger: ImmutableAttemptLedger,
        ) -> GovernedIncrementalHistoryClient[PendingHistoryLike]:
            return YFinanceLiveClient(
                config,
                attempt_ledger=bound_ledger,
                utc_now=clock,
                sleep=sleep,
            )

        selected_factory: Callable[
            [ImmutableAttemptLedger], GovernedIncrementalHistoryClient[PendingHistoryLike]
        ] = default_client_factory
    else:
        if client_factory is None:
            raise SourceAccessNotAuthorizedError(
                "IR-R1 synthetic execution lost its injected test client."
            )
        _validate_ir_r1_synthetic_execution_permit(
            root,
            authority,
            synthetic_execution_permit,
        )
        selected_factory = client_factory
    if production_execution:
        _validate_ir_r1_source_runtime_permit(
            authority,
            source_runtime_permit,
            required_modules=(
                *_IR_R1_REQUIRED_SOURCE_MODULES,
                "mrie.sources.yfinance_live",
            ),
        )
    else:
        _validate_ir_r1_synthetic_execution_permit(
            root,
            authority,
            synthetic_execution_permit,
        )
    client = selected_factory(ledger)
    if production_execution:
        client = _RuntimeValidatedIRR1Client(
            client=client,
            authority=authority,
            permit=cast(IRR1SourceRuntimePermit, source_runtime_permit),
        )
    failure: BaseException | None = None
    acquisition: IncrementalRunResult[InstrumentPublication] | None = None
    try:
        if production_execution:
            _validate_ir_r1_source_runtime_permit(
                authority,
                source_runtime_permit,
                required_modules=(
                    *_IR_R1_REQUIRED_SOURCE_MODULES,
                    "mrie.sources.yfinance_live",
                ),
            )
        else:
            _validate_ir_r1_synthetic_execution_permit(
                root,
                authority,
                synthetic_execution_permit,
            )
        acquisition = run_authorized_incremental_acquisition(
            authority,
            client=client,
            destination=destination,
            ledger=ledger,
            clock=clock,
            sleep=sleep,
            jitter_fraction=jitter_fraction,
        )
    except BaseException as exc:
        failure = exc
    finally:
        close = getattr(client, "close", None)
        if callable(close):
            try:
                close()
            except BaseException as close_exc:
                if failure is None:
                    failure = close_exc
                elif not isinstance(close_exc, Exception) and isinstance(failure, Exception):
                    close_exc.add_note("An earlier IR-R1 failure preceded close interruption.")
                    failure = close_exc
                else:
                    failure.add_note("The IR-R1 live client also failed during close.")
    if failure is not None:
        raise failure
    if acquisition is None:
        raise ImmutableWriteError("IR-R1 acquisition returned no result.")
    return _result_from_completion(
        authority,
        destination,
        acquisition.attempt_summary,
        recovered=False,
    )
