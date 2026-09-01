"""One-shot Checkpoint 3B orchestration for the frozen core Yahoo backfill."""

from __future__ import annotations

import hashlib
import json
import os
import random
import re
import subprocess
import time as time_module
from collections.abc import Callable
from configparser import Error as ConfigParserError
from configparser import RawConfigParser
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from functools import partial
from pathlib import Path
from typing import Final, Literal, Protocol
from zoneinfo import ZoneInfo

from pydantic import ValidationError
from pydantic_core import PydanticSerializationError

from mrie.errors import (
    GovernedFileError,
    MrieError,
    PathContainmentError,
    SourceAccessNotAuthorizedError,
    SourceConfigurationError,
    SourceRequestError,
    SourceResponseError,
)
from mrie.paths import (
    ensure_governed_directory,
    hold_governed_directory,
    hold_governed_directory_inventory,
    safe_read_bytes,
    safe_write_new_bytes,
    validate_project_root,
)
from mrie.settings import Settings, load_settings
from mrie.sources.adapter import parse_yfinance_payload
from mrie.sources.calendar import XNYSSession, xnys_sessions
from mrie.sources.manifests import (
    DispositionCounts,
    ImmutableManifestStore,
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
)
from mrie.sources.models import (
    AdapterResult,
    HistoryRequest,
    ProviderPage,
    SourceManifest,
    SourceManifestStatus,
)
from mrie.sources.retry import RetryPolicy, execute_with_retry
from mrie.sources.security import safe_request_identity
from mrie.sources.storage import ImmutablePayloadStore, StoredPayload
from mrie.sources.universe import (
    CORE_UNIVERSE_SYMBOLS,
    CORE_UNIVERSE_VERSION_ID,
    validate_ordered_core_universe,
)
from mrie.sources.yahoo_chart import validate_yahoo_chart_v8
from mrie.warehouse import read_database_status

REQUIRED_SESSIONS: Final[int] = 400
COMMAND_PREFIX: Final[str] = "mrie source acquire-core"
ATTEMPT_MARKER_NAME: Final[str] = "checkpoint3b-initial-backfill-attempt.json"
RAW_SCHEMA_VERSION: Final[str] = "yahoo.finance.chart.v8.raw_json"
_SHA256_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[A-F0-9]{64}$")
_COMMIT_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[a-f0-9]{40}$")
_GIT_STAGE_ENTRY_PATTERN: Final[re.Pattern[str]] = re.compile(
    r"^(?P<mode>100644|100755) (?P<object>[0-9a-f]{40}|[0-9a-f]{64}) 0\t(?P<path>.+)$",
    re.DOTALL,
)
_CHECKPOINT3B_LOCK_SHA256: Final[str] = (
    "7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E"
)
_GIT_EXECUTABLE: Final[str] = r"C:\Program Files\Git\cmd\git.exe"
_SAFE_URL_HOSTS: Final[tuple[str, ...]] = ("query2.finance.yahoo.com",)
_SAFE_URL_PATHS: Final[tuple[str, ...]] = ("/v8/finance/chart/",)
_QUALITY_FIELDS: Final[tuple[str, ...]] = (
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


class ChartReceipt(Protocol):
    """Structural receipt returned only after one bounded chart response."""

    @property
    def symbol(self) -> str: ...

    @property
    def safe_url(self) -> str: ...

    @property
    def payload(self) -> bytes: ...

    @property
    def content_type(self) -> str: ...

    @property
    def content_sha256(self) -> str: ...

    @property
    def byte_count(self) -> int: ...

    @property
    def retrieval_started_at(self) -> datetime: ...

    @property
    def retrieval_time(self) -> datetime: ...


class PendingHistory(Protocol):
    """Raw-first live result that defers aligned parsing until after persistence."""

    @property
    def request(self) -> HistoryRequest: ...

    @property
    def receipt(self) -> ChartReceipt: ...

    def to_provider_page(self) -> ProviderPage: ...


class LiveHistoryClient(Protocol):
    """Minimal explicit live-client interface used by the orchestrator."""

    def fetch(self, request: HistoryRequest) -> PendingHistory: ...

    def close(self) -> None: ...


@dataclass(frozen=True, slots=True)
class RuntimeEvidence:
    """Clean implementation identity captured before the one live attempt."""

    code_identity: str
    dependency_lock_sha256: str
    warehouse_schema_version: Literal[1]

    def __post_init__(self) -> None:
        if _COMMIT_PATTERN.fullmatch(self.code_identity) is None:
            raise SourceConfigurationError("The implementation commit identity is invalid.")
        if _SHA256_PATTERN.fullmatch(self.dependency_lock_sha256) is None:
            raise SourceConfigurationError("The dependency-lock identity is invalid.")
        if self.warehouse_schema_version != 1:
            raise SourceConfigurationError("Checkpoint 3B requires warehouse Migration 1.")


@dataclass(frozen=True, slots=True)
class BackfillWindow:
    """Exact accepted XNYS window and end-exclusive provider request range."""

    cutoff: date
    request_start: date
    request_end: date
    sessions: tuple[XNYSSession, ...]
    data_cutoff_at: datetime


@dataclass(frozen=True, slots=True)
class BackfillResult:
    """Safe completion identity returned to the explicit CLI caller."""

    run_id: str
    snapshot_id: str
    cutoff: date
    first_session: date
    session_count_per_symbol: int
    instrument_count: int
    total_record_count: int
    total_raw_bytes: int
    quality_state: str
    snapshot_path: Path
    snapshot_sha256: str


@dataclass(frozen=True, slots=True)
class _CompletedSymbol:
    symbol: str
    request_manifest: PublishedManifest
    source_manifest: PublishedManifest
    source_model: SourceManifest
    stored_raw: StoredPayload
    partition: SnapshotPartition
    record_count: int


@dataclass(frozen=True, slots=True)
class _RawAttempt:
    """One received response with a stable future manifest timestamp."""

    attempt_number: int
    receipt: ChartReceipt
    stored_raw: StoredPayload
    manifest_created_at: datetime


def _unique_payloads(payloads: list[StoredPayload]) -> tuple[StoredPayload, ...]:
    """Return one exact identity per content-addressed path, preserving receive order."""
    unique: dict[Path, StoredPayload] = {}
    for payload in payloads:
        existing = unique.get(payload.path)
        if existing is None:
            unique[payload.path] = payload
            continue
        if (
            existing.content_sha256 != payload.content_sha256
            or existing.byte_count != payload.byte_count
        ):
            raise SourceResponseError("A received raw payload identity is inconsistent.")
    return tuple(unique.values())


def _now_utc(clock: Callable[[], datetime]) -> datetime:
    value = clock()
    if type(value) is not datetime or value.tzinfo is None or value.utcoffset() is None:
        raise SourceConfigurationError("The acquisition clock must return an aware datetime.")
    return value.astimezone(UTC)


def _git_environment() -> dict[str, str]:
    """Return the minimal inherited process environment with Git controls removed."""
    allowed = {"COMSPEC", "PATH", "PATHEXT", "SYSTEMROOT", "TEMP", "TMP", "WINDIR"}
    environment = {key: value for key, value in os.environ.items() if key.upper() in allowed}
    environment.update(
        {
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_SYSTEM": os.devnull,
            "GIT_OPTIONAL_LOCKS": "0",
            "GIT_TERMINAL_PROMPT": "0",
        }
    )
    return environment


def _validate_local_git_configuration(root: Path) -> Path:
    """Reject local Git redirections, includes, helpers, and object alternates."""
    git_dir = root / ".git"
    try:
        config_bytes = safe_read_bytes(git_dir / "config", root)
        alternates = safe_read_bytes(
            git_dir / "objects" / "info" / "alternates",
            root,
            required=False,
        )
        local_excludes = safe_read_bytes(
            git_dir / "info" / "exclude",
            root,
            required=False,
        )
        config_text = config_bytes.decode("utf-8", errors="strict")
        parser = RawConfigParser(interpolation=None, strict=True)
        parser.read_string(config_text)
    except (ConfigParserError, GovernedFileError, OSError, UnicodeError) as exc:
        raise SourceConfigurationError(
            "The project-local Git configuration could not be verified safely."
        ) from exc
    if alternates is not None:
        raise SourceConfigurationError("Git object alternates are prohibited.")
    if local_excludes is not None:
        try:
            exclude_lines = local_excludes.decode("utf-8", errors="strict").splitlines()
        except UnicodeError:
            raise SourceConfigurationError(
                "The project-local Git excludes could not be verified safely."
            ) from None
        if any(line.strip() and not line.lstrip().startswith("#") for line in exclude_lines):
            raise SourceConfigurationError("Project-local Git exclude patterns are prohibited.")
    prohibited_sections = (
        "alias",
        "credential",
        "diff ",
        "difftool",
        "filter ",
        "include",
        "includeif",
        "interactive",
        "mergetool",
        "pager",
        "submodule ",
    )
    if any(
        parser_section.casefold().startswith(prohibited_sections)
        for parser_section in parser.sections()
    ):
        raise SourceConfigurationError("Git helper or include configuration is prohibited.")
    prohibited_core_options = {
        "attributesfile",
        "excludesfile",
        "fsmonitor",
        "gitproxy",
        "hookspath",
        "sshcommand",
        "worktree",
    }
    if parser.has_section("core") and any(
        parser.has_option("core", option) for option in prohibited_core_options
    ):
        raise SourceConfigurationError("Git path or helper redirection is prohibited.")
    return git_dir


def _git_output(root: Path, git_dir: Path, *arguments: str) -> str:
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
                *arguments,
            ],
            cwd=root,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=_git_environment(),
        )
    except OSError as exc:
        raise SourceConfigurationError("Git runtime evidence could not be collected.") from exc
    if completed.returncode != 0:
        raise SourceConfigurationError("Git runtime evidence could not be collected.")
    return completed.stdout.strip()


def collect_runtime_evidence(settings: Settings) -> RuntimeEvidence:
    """Require a clean committed implementation, exact lock, and Migration 1."""
    root = validate_project_root(settings.project.authorized_root)
    git_dir = root / ".git"
    with (
        hold_governed_directory(root, root),
        hold_governed_directory_inventory(
            git_dir,
            root,
            recursive=True,
            hold_regular_files=True,
        ),
    ):
        if _validate_local_git_configuration(root) != git_dir:
            raise SourceConfigurationError("Git directory identity is outside the governed root.")
        if Path(_git_output(root, git_dir, "rev-parse", "--show-toplevel")) != root:
            raise SourceConfigurationError("Git worktree identity is outside the governed root.")
        if Path(_git_output(root, git_dir, "rev-parse", "--absolute-git-dir")) != git_dir:
            raise SourceConfigurationError("Git directory identity is outside the governed root.")
        if _git_output(root, git_dir, "rev-parse", "--is-inside-work-tree") != "true":
            raise SourceConfigurationError("The governed Git worktree identity is invalid.")
        if _git_output(root, git_dir, "branch", "--show-current") != "main":
            raise SourceConfigurationError(
                "The one-shot backfill requires the governed main branch."
            )
        if _git_output(root, git_dir, "remote"):
            raise SourceConfigurationError("The one-shot backfill requires no Git remote.")
        staged_output = _git_output(root, git_dir, "ls-files", "--stage", "-z")
        staged_entries = tuple(entry for entry in staged_output.split("\0") if entry)
        staged_paths: list[str] = []
        for entry in staged_entries:
            match = _GIT_STAGE_ENTRY_PATTERN.fullmatch(entry)
            if match is None:
                raise SourceConfigurationError(
                    "The one-shot backfill requires only regular tracked Git files."
                )
            staged_paths.append(match.group("path"))
        tracked_flag_output = _git_output(root, git_dir, "ls-files", "-v", "-z")
        tracked_entries = tuple(entry for entry in tracked_flag_output.split("\0") if entry)
        if not tracked_entries or any(not entry.startswith("H ") for entry in tracked_entries):
            raise SourceConfigurationError(
                "The one-shot backfill prohibits hidden tracked-file index flags."
            )
        tracked_paths = tuple(entry[2:] for entry in tracked_entries)
        if (
            not staged_paths
            or len(set(staged_paths)) != len(staged_paths)
            or set(staged_paths) != set(tracked_paths)
        ):
            raise SourceConfigurationError("Tracked Git file inventories do not reconcile.")
        status_arguments = (
            "status",
            "--porcelain=v1",
            "--untracked-files=all",
            "--ignore-submodules=all",
        )
        if _git_output(root, git_dir, *status_arguments):
            raise SourceConfigurationError(
                "The one-shot backfill requires a clean committed implementation."
            )
        code_identity = _git_output(root, git_dir, "rev-parse", "HEAD").casefold()
        try:
            lock_hash = hashlib.sha256(
                safe_read_bytes(root / "requirements.lock", root)
            ).hexdigest()
        except GovernedFileError as exc:
            raise SourceConfigurationError("The dependency lock could not be read safely.") from exc
        status = read_database_status(settings.paths.database, root)
        if not status.is_current or status.current_version != 1 or status.latest_version != 1:
            raise SourceConfigurationError("Checkpoint 3B requires the accepted Migration 1 state.")
        if (
            _git_output(root, git_dir, "rev-parse", "HEAD").casefold() != code_identity
            or _git_output(root, git_dir, *status_arguments)
            or _git_output(root, git_dir, "ls-files", "-v", "-z") != tracked_flag_output
            or _git_output(root, git_dir, "ls-files", "--stage", "-z") != staged_output
        ):
            raise SourceConfigurationError("Git evidence changed during runtime verification.")
    if lock_hash.upper() != _CHECKPOINT3B_LOCK_SHA256:
        raise SourceConfigurationError("The Checkpoint 3B dependency lock identity is invalid.")
    return RuntimeEvidence(
        code_identity=code_identity,
        dependency_lock_sha256=lock_hash.upper(),
        warehouse_schema_version=1,
    )


def build_backfill_window(
    settings: Settings,
    cutoff: date,
    *,
    now: datetime,
) -> BackfillWindow:
    """Resolve the exact last 400 XNYS sessions after the governed cutoff gate."""
    if type(cutoff) is not date:
        raise SourceConfigurationError("The backfill cutoff must be an exact calendar date.")
    if type(now) is not datetime or now.tzinfo is None or now.utcoffset() is None:
        raise SourceConfigurationError("The backfill gate clock must be timezone-aware.")
    try:
        cutoff_clock = time.fromisoformat(settings.source.cutoff_time)
        cutoff_zone = ZoneInfo(settings.source.cutoff_timezone)
    except (ValueError, TypeError) as exc:
        raise SourceConfigurationError("The governed cutoff configuration is invalid.") from exc
    cutoff_gate = datetime.combine(cutoff, cutoff_clock, tzinfo=cutoff_zone)
    if now.astimezone(UTC) < cutoff_gate.astimezone(UTC):
        raise SourceAccessNotAuthorizedError(
            "The declared XNYS cutoff has not passed the governed retrieval gate."
        )
    calendar_start = cutoff - timedelta(days=1_100)
    sessions = xnys_sessions(calendar_start, cutoff)
    if not sessions or sessions[-1].session_date != cutoff:
        raise SourceConfigurationError("The declared cutoff is not an XNYS session.")
    if len(sessions) < REQUIRED_SESSIONS:
        raise SourceConfigurationError("The XNYS calendar contains too few backfill sessions.")
    accepted = sessions[-REQUIRED_SESSIONS:]
    return BackfillWindow(
        cutoff=cutoff,
        request_start=accepted[0].session_date,
        request_end=cutoff + timedelta(days=1),
        sessions=accepted,
        data_cutoff_at=accepted[-1].close_time,
    )


def _validate_live_settings(settings: Settings) -> None:
    if settings.source.network_enabled is not True:
        raise SourceAccessNotAuthorizedError(
            "The explicit one-shot command did not enable its in-memory live permit."
        )
    if settings.source.credential_env_var is not None:
        raise SourceAccessNotAuthorizedError("Yahoo credentials are outside Checkpoint 3B.")
    if settings.source.allowed_hosts != _SAFE_URL_HOSTS or (
        settings.source.allowed_path_prefixes != _SAFE_URL_PATHS
    ):
        raise SourceConfigurationError("The configured live endpoint boundary is not governed.")
    if settings.source.max_pages != 1:
        raise SourceConfigurationError("The governed daily-history request must be unpaginated.")
    default_settings = load_settings(root=settings.project.authorized_root, environment={})
    if default_settings.source.network_enabled is not False:
        raise SourceAccessNotAuthorizedError(
            "Committed source configuration must remain network-disabled."
        )


def _validate_receipt(receipt: ChartReceipt, request: HistoryRequest) -> ChartReceipt:
    try:
        symbol = object.__getattribute__(receipt, "symbol")
        safe_url = object.__getattribute__(receipt, "safe_url")
        payload = object.__getattribute__(receipt, "payload")
        content_type = object.__getattribute__(receipt, "content_type")
        digest = object.__getattribute__(receipt, "content_sha256")
        byte_count = object.__getattribute__(receipt, "byte_count")
        started = object.__getattribute__(receipt, "retrieval_started_at")
        retrieved = object.__getattribute__(receipt, "retrieval_time")
    except Exception:
        raise SourceResponseError("The live chart receipt is invalid.") from None
    if (
        symbol != request.symbol
        or type(payload) is not bytes
        or type(content_type) is not str
        or len(content_type) > 255
        or content_type != content_type.strip()
        or any(character.isspace() or ord(character) < 32 for character in content_type)
        or type(byte_count) is not int
        or byte_count != len(payload)
        or type(digest) is not str
        or _SHA256_PATTERN.fullmatch(digest) is None
        or hashlib.sha256(payload).hexdigest().upper() != digest
        or type(started) is not datetime
        or type(retrieved) is not datetime
        or started.tzinfo is None
        or retrieved.tzinfo is None
        or retrieved < started
    ):
        raise SourceResponseError("The live chart receipt is invalid.")
    canonical = safe_request_identity(
        safe_url,
        expected_symbol=request.symbol,
        allowed_hosts=_SAFE_URL_HOSTS,
        allowed_path_prefixes=_SAFE_URL_PATHS,
    )
    if canonical != safe_url:
        raise SourceResponseError("The live chart receipt URL is not canonical.")
    expected_url = f"https://query2.finance.yahoo.com/v8/finance/chart/{request.symbol}"
    if safe_url != expected_url:
        raise SourceResponseError("The live chart receipt URL does not match its request manifest.")
    return receipt


def _validate_aligned_page(
    settings: Settings,
    request: HistoryRequest,
    page: ProviderPage,
) -> AdapterResult:
    try:
        validated_page = ProviderPage.model_validate(
            page.model_dump(mode="python", warnings=False), strict=True
        )
    except (
        AttributeError,
        PydanticSerializationError,
        TypeError,
        ValidationError,
        ValueError,
    ):
        raise SourceResponseError("The aligned live source page is invalid.") from None
    if (
        not validated_page.complete
        or validated_page.cursor is not None
        or validated_page.next_cursor is not None
        or validated_page.content_type.partition(";")[0].strip().casefold() != "application/json"
        or len(validated_page.payload) > settings.source.max_response_bytes
    ):
        raise SourceResponseError("The aligned live source page is incomplete or unapproved.")
    identity = safe_request_identity(
        validated_page.request_identity,
        expected_symbol=request.symbol,
        allowed_hosts=settings.source.allowed_hosts,
        allowed_path_prefixes=settings.source.allowed_path_prefixes,
    )
    final_identity = safe_request_identity(
        validated_page.final_url,
        expected_symbol=request.symbol,
        allowed_hosts=settings.source.allowed_hosts,
        allowed_path_prefixes=settings.source.allowed_path_prefixes,
    )
    if identity != final_identity:
        raise SourceResponseError("The aligned live source identities disagree.")
    parsed = parse_yfinance_payload(validated_page.payload)
    digest = hashlib.sha256(validated_page.payload).hexdigest().upper()
    return AdapterResult(
        request=request,
        page=validated_page,
        parsed=parsed,
        safe_request_identity=identity,
        content_sha256=digest,
    )


def _fetch_and_align_once(
    client: LiveHistoryClient,
    request: HistoryRequest,
    raw_store: ImmutablePayloadStore,
    raw_attempts: list[_RawAttempt],
    attempt_counter: list[int],
    settings: Settings,
    clock: Callable[[], datetime],
) -> tuple[ChartReceipt, StoredPayload, AdapterResult]:
    """Persist one exact response before invoking the aligned-parser boundary."""
    attempt_counter[0] += 1
    attempt_number = attempt_counter[0]
    pending = client.fetch(request)
    receipt = _validate_receipt(pending.receipt, request)
    suffix = ".json" if receipt.content_type == "application/json" else ".bin"
    stored = raw_store.write(receipt.payload, suffix=suffix)
    retrieval_time = receipt.retrieval_time.astimezone(UTC)
    try:
        manifest_created_at = max(_now_utc(clock), retrieval_time)
    except BaseException:
        raw_attempts.append(
            _RawAttempt(
                attempt_number=attempt_number,
                receipt=receipt,
                stored_raw=stored,
                manifest_created_at=retrieval_time,
            )
        )
        raise
    raw_attempts.append(
        _RawAttempt(
            attempt_number=attempt_number,
            receipt=receipt,
            stored_raw=stored,
            manifest_created_at=manifest_created_at,
        )
    )
    page = pending.to_provider_page()
    aligned = _validate_aligned_page(settings, request, page)
    return receipt, stored, aligned


def _request_manifest(
    settings: Settings,
    request: HistoryRequest,
    *,
    run_id: str,
    created_at: datetime,
) -> YFinanceRequestManifest:
    safe_url = f"https://query2.finance.yahoo.com/v8/finance/chart/{request.symbol}"
    return YFinanceRequestManifest(
        request_manifest_id=f"request-{run_id}-{request.symbol.lower()}",
        run_id=run_id,
        symbol=request.symbol,
        start=request.start,
        end=request.end,
        read_timeout_seconds=settings.source.read_timeout_seconds,
        max_response_bytes=settings.source.max_response_bytes,
        max_attempts=settings.source.retry.max_attempts,
        max_requests_per_minute=settings.source.max_requests_per_minute,
        safe_request_identity=safe_url,
        requested_at=created_at,
        created_at=created_at,
    )


def _source_manifest(
    *,
    run_id: str,
    symbol: str,
    request_manifest_id: str,
    receipt: ChartReceipt,
    attempt_number: int,
    status: SourceManifestStatus,
    record_count: int | None,
    coverage_start: datetime | None,
    coverage_end: datetime | None,
    created_at: datetime,
) -> SourceManifest:
    if type(attempt_number) is not int or not 1 <= attempt_number <= 5:
        raise SourceResponseError("The live source attempt identity is invalid.")
    suffix = "complete" if status is SourceManifestStatus.COMPLETE else status.value.casefold()
    return SourceManifest(
        source_manifest_id=(f"source-{run_id}-{symbol.lower()}-attempt-{attempt_number}-{suffix}"),
        source_name="Yahoo Finance via yfinance",
        source_version="1.7.0",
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
            else "yahoo.finance.http_response.raw"
        ),
        schema_mapping_version="mrie.yfinance.v1",
        licensing_status="UNKNOWN",
        licensing_notes=(
            "Yahoo/yfinance use is governed by the user-accepted ADR 0008 risk exception; "
            "provider licensing, correction history, and stable record identities remain unresolved."
        ),
        retention_constraints=(
            "PROJECT_LOCAL_RESEARCH_ONLY",
            "PROVIDER_RIGHTS_UNRESOLVED",
        ),
        run_id=run_id,
        status=status,
        created_at=max(created_at, receipt.retrieval_time.astimezone(UTC)),
    )


def _publish_invalid_raw_attempts(
    manifest_store: ImmutableManifestStore,
    *,
    run_id: str,
    symbol: str,
    request_manifest_id: str,
    raw_attempts: list[_RawAttempt],
    published_by_attempt: dict[int, PublishedManifest],
) -> tuple[PublishedManifest, ...]:
    """Bind each not-yet-published response to one stable INVALID manifest."""
    publications: list[PublishedManifest] = []
    seen: set[int] = set()
    for attempt in raw_attempts:
        attempt_number = attempt.attempt_number
        if attempt_number in seen:
            raise SourceResponseError("The raw source attempt identity is duplicated.")
        seen.add(attempt_number)
        expected_id = f"source-{run_id}-{symbol.lower()}-attempt-{attempt_number}-invalid"
        existing = published_by_attempt.get(attempt_number)
        if existing is not None:
            if existing.manifest_id != expected_id:
                raise SourceResponseError(
                    "The published raw source attempt identity is inconsistent."
                )
            continue
        model = _source_manifest(
            run_id=run_id,
            symbol=symbol,
            request_manifest_id=request_manifest_id,
            receipt=attempt.receipt,
            attempt_number=attempt_number,
            status=SourceManifestStatus.INVALID,
            record_count=None,
            coverage_start=None,
            coverage_end=None,
            created_at=attempt.manifest_created_at,
        )
        publication = manifest_store.publish(model)
        published_by_attempt[attempt_number] = publication
        publications.append(publication)
    return tuple(publications)


def _failed_source_manifest(
    *,
    run_id: str,
    symbol: str,
    request_manifest_id: str,
    attempt_number: int,
    retrieval_started_at: datetime,
    retrieval_time: datetime,
) -> SourceManifest:
    """Represent a terminal request attempt that produced no response body."""
    if type(attempt_number) is not int or not 1 <= attempt_number <= 5:
        raise SourceResponseError("The failed live source attempt identity is invalid.")
    return SourceManifest(
        source_manifest_id=(f"source-{run_id}-{symbol.lower()}-attempt-{attempt_number}-failed"),
        source_name="Yahoo Finance via yfinance",
        source_version="1.7.0",
        source_type="VENDOR",
        request_or_document_identity=request_manifest_id,
        retrieval_started_at=retrieval_started_at,
        retrieval_time=retrieval_time,
        coverage_start=None,
        coverage_end=None,
        publication_time=None,
        content_sha256=hashlib.sha256(b"").hexdigest().upper(),
        byte_count=0,
        record_count=None,
        source_schema_version=None,
        schema_mapping_version="mrie.yfinance.v1",
        licensing_status="UNKNOWN",
        licensing_notes=(
            "Yahoo/yfinance use is governed by the user-accepted ADR 0008 risk exception; "
            "this terminal request attempt produced no response body."
        ),
        retention_constraints=(
            "PROJECT_LOCAL_RESEARCH_ONLY",
            "PROVIDER_RIGHTS_UNRESOLVED",
        ),
        run_id=run_id,
        status=SourceManifestStatus.FAILED,
        created_at=retrieval_time,
    )


def _thresholds_fingerprint() -> str:
    payload = json.dumps(
        {
            "calendar": "mrie.calendar.xnys.exchange_calendars.4.13.2.v1",
            "history_basis": "LATEST_REVISED_HISTORY",
            "minimum_sessions": REQUIRED_SESSIONS,
            "universe": CORE_UNIVERSE_VERSION_ID,
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest().upper()


def _quality_manifest(
    *,
    run_id: str,
    snapshot_id: str,
    window: BackfillWindow,
    evaluated_at: datetime,
) -> QualityManifest:
    expected_records = len(CORE_UNIVERSE_SYMBOLS) * len(window.sessions)
    session_dates = tuple(item.session_date for item in window.sessions)
    return QualityManifest(
        quality_manifest_id=f"quality-{run_id}",
        run_id=run_id,
        snapshot_id=snapshot_id,
        evaluated_at=evaluated_at,
        data_cutoff_at=window.data_cutoff_at,
        scope=QualityScope(
            dataset="yahoo_core19_raw_backfill",
            fields=_QUALITY_FIELDS,
            instruments=CORE_UNIVERSE_SYMBOLS,
            session_dates=session_dates,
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
            QualityFlagCount(code="AVAILABILITY_INFERRED", count=expected_records),
            QualityFlagCount(code="REVISION_UNKNOWN", count=expected_records),
            QualityFlagCount(code="LICENSING_UNKNOWN", count=expected_records),
            QualityFlagCount(
                code="CAPITAL_GAINS_DATA_INSUFFICIENT",
                count=len(CORE_UNIVERSE_SYMBOLS),
            ),
        ),
        rule_results=(
            QualityRuleResult(
                rule_id="core19.identity",
                status="PASS",
                affected_count=0,
                details=QualityRuleDetails(
                    summary="All frozen core instruments were acquired without substitution.",
                    metrics=(QualityMetric(name="instrument_count", value=19),),
                ),
            ),
            QualityRuleResult(
                rule_id="xnys.coverage",
                status="PASS",
                affected_count=0,
                details=QualityRuleDetails(
                    summary="Every instrument contains the same exact 400-session XNYS window.",
                    metrics=(QualityMetric(name="sessions_per_instrument", value=400),),
                ),
            ),
            QualityRuleResult(
                rule_id="source.schema",
                status="PASS",
                affected_count=0,
                details=QualityRuleDetails(
                    summary="Raw chart evidence and aligned OHLCV/action rows passed strict validation."
                ),
            ),
            QualityRuleResult(
                rule_id="availability.inferred",
                status="WARN",
                affected_count=expected_records,
                details=QualityRuleDetails(
                    summary=(
                        "Exact revised values become eligible only at their MRIE retrieval times."
                    ),
                    affected_symbols=CORE_UNIVERSE_SYMBOLS,
                ),
            ),
            QualityRuleResult(
                rule_id="revision.history",
                status="DATA_INSUFFICIENT",
                affected_count=expected_records,
                details=QualityRuleDetails(
                    summary="Only one received vintage exists; revision sensitivity is unavailable.",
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
            QualityRuleResult(
                rule_id="capital_gains.mapping",
                status="DATA_INSUFFICIENT",
                affected_count=len(CORE_UNIVERSE_SYMBOLS),
                details=QualityRuleDetails(
                    summary="Capital-gains values remain preserved raw and unmapped under v1.",
                    affected_symbols=CORE_UNIVERSE_SYMBOLS,
                ),
            ),
        ),
        thresholds_fingerprint=_thresholds_fingerprint(),
        exceptions=(),
        final_state="WARN",
    )


def _attempt_marker_bytes(
    *,
    run_id: str,
    runtime: RuntimeEvidence,
    cutoff: date,
    started_at: datetime,
) -> bytes:
    return json.dumps(
        {
            "schema_version": "mrie.checkpoint3b_attempt.v1",
            "run_id": run_id,
            "code_identity": runtime.code_identity,
            "dependency_lock_sha256": runtime.dependency_lock_sha256,
            "cutoff": cutoff.isoformat(),
            "started_at": started_at.isoformat().replace("+00:00", "Z"),
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _publish_attempt_marker(
    settings: Settings,
    *,
    run_id: str,
    runtime: RuntimeEvidence,
    cutoff: date,
    started_at: datetime,
) -> Path:
    root = settings.project.authorized_root
    try:
        ensure_governed_directory(settings.source.raw_path, root)
        target = settings.source.raw_path / ATTEMPT_MARKER_NAME
        return safe_write_new_bytes(
            target,
            _attempt_marker_bytes(
                run_id=run_id,
                runtime=runtime,
                cutoff=cutoff,
                started_at=started_at,
            ),
            root,
        )
    except FileExistsError:
        raise SourceAccessNotAuthorizedError(
            "The authorized initial Checkpoint 3B backfill has already been attempted."
        ) from None
    except (GovernedFileError, OSError, PathContainmentError) as exc:
        raise SourceConfigurationError(
            "The one-shot attempt marker could not be published."
        ) from exc


def _run_id(cutoff: date, started_at: datetime, code_identity: str) -> str:
    stamp = started_at.strftime("%Y%m%dT%H%M%SZ").lower()
    return f"c3b-{cutoff:%Y%m%d}-{stamp}-{code_identity[:12]}"


def run_core_backfill(
    settings: Settings,
    cutoff: date,
    *,
    confirm_yahoo_risk: bool,
    client_factory: Callable[[], LiveHistoryClient],
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
    sleep: Callable[[float], None] = time_module.sleep,
    jitter_fraction: Callable[[], float] = random.random,
) -> BackfillResult:
    """Execute the single authorized raw backfill and publish a snapshot last."""
    if confirm_yahoo_risk is not True:
        raise SourceAccessNotAuthorizedError(
            "The explicit Yahoo risk acknowledgement is required before live access."
        )
    _validate_live_settings(settings)
    validate_ordered_core_universe(CORE_UNIVERSE_SYMBOLS)
    root = validate_project_root(settings.project.authorized_root)
    started_at = _now_utc(clock)
    runtime = collect_runtime_evidence(settings)
    window = build_backfill_window(settings, cutoff, now=started_at)
    run_id = _run_id(cutoff, started_at, runtime.code_identity)
    snapshot_id = f"snapshot-{run_id}"
    configuration_fingerprint = settings.fingerprint()
    command_identity = f"{COMMAND_PREFIX} --cutoff {cutoff.isoformat()} --confirm-yahoo-risk"

    raw_store = ImmutablePayloadStore(root, settings.source.raw_path / "responses")
    manifest_store = ImmutableManifestStore(root, settings.source.raw_path / "manifests")
    initial_run = RunManifest(
        run_id=run_id,
        started_at=started_at,
        data_cutoff_at=window.data_cutoff_at,
        code_identity=runtime.code_identity,
        configuration_fingerprint=configuration_fingerprint,
        dependency_lock_sha256=runtime.dependency_lock_sha256,
        warehouse_schema_version=runtime.warehouse_schema_version,
        command_identity=command_identity,
        input_source_manifest_ids=(),
        status="STARTED",
        validation_summary=RunValidationSummary(
            expected_instrument_count=len(CORE_UNIVERSE_SYMBOLS),
            complete_source_manifest_count=0,
            partial_source_manifest_count=0,
            failed_source_manifest_count=0,
            invalid_source_manifest_count=0,
            warning_count=0,
        ),
        created_at=started_at,
    )

    completed: list[_CompletedSymbol] = []
    request_publications: list[PublishedManifest] = []
    received_source_publications: list[PublishedManifest] = []
    received_payloads: list[StoredPayload] = []
    terminal_source_publications: list[PublishedManifest] = []
    client: LiveHistoryClient | None = None
    attempt_started = False
    active_symbol: str | None = None
    active_request_publication: PublishedManifest | None = None
    active_request_started_at: datetime | None = None
    raw_attempts: list[_RawAttempt] = []
    invalid_attempt_publications: dict[int, PublishedManifest] = {}
    attempt_counter = [0]
    failure: BaseException | None = None

    def publish_failed_state(
        *,
        finished: datetime,
        failed_count: int,
        invalid_count: int,
    ) -> PublishedManifest:
        failed_run = RunManifest(
            run_id=run_id,
            started_at=started_at,
            completed_at=finished,
            data_cutoff_at=window.data_cutoff_at,
            code_identity=runtime.code_identity,
            configuration_fingerprint=configuration_fingerprint,
            dependency_lock_sha256=runtime.dependency_lock_sha256,
            warehouse_schema_version=runtime.warehouse_schema_version,
            command_identity=command_identity,
            input_source_manifest_ids=tuple(
                item.manifest_id for item in terminal_source_publications
            ),
            status="FAILED",
            validation_summary=RunValidationSummary(
                expected_instrument_count=len(CORE_UNIVERSE_SYMBOLS),
                complete_source_manifest_count=len(completed),
                partial_source_manifest_count=0,
                failed_source_manifest_count=failed_count,
                invalid_source_manifest_count=invalid_count,
                warning_count=0,
            ),
            created_at=finished,
        )
        return manifest_store.publish(failed_run)

    try:
        _publish_attempt_marker(
            settings,
            run_id=run_id,
            runtime=runtime,
            cutoff=cutoff,
            started_at=started_at,
        )
        attempt_started = True
        manifest_store.publish(initial_run)
        client = client_factory()
        expected_dates = tuple(session.session_date for session in window.sessions)
        policy = RetryPolicy(
            max_attempts=settings.source.retry.max_attempts,
            base_backoff_seconds=settings.source.retry.base_backoff_seconds,
            max_backoff_seconds=settings.source.retry.max_backoff_seconds,
            jitter_seconds=settings.source.retry.jitter_seconds,
        )

        for symbol in CORE_UNIVERSE_SYMBOLS:
            active_symbol = symbol
            raw_attempts = []
            invalid_attempt_publications = {}
            attempt_counter = [0]
            request = HistoryRequest(
                symbol=symbol,
                start=window.request_start,
                end=window.request_end,
            )
            active_request_started_at = _now_utc(clock)
            request_model = _request_manifest(
                settings,
                request,
                run_id=run_id,
                created_at=active_request_started_at,
            )
            active_request_publication = manifest_store.publish(request_model)
            request_publications.append(active_request_publication)

            receipt, stored_raw, result = execute_with_retry(
                partial(
                    _fetch_and_align_once,
                    client,
                    request,
                    raw_store,
                    raw_attempts,
                    attempt_counter,
                    settings,
                    clock,
                ),
                policy=policy,
                sleep=sleep,
                jitter_fraction=jitter_fraction,
            )
            if len(raw_attempts) > 1:
                invalid_publications = _publish_invalid_raw_attempts(
                    manifest_store,
                    run_id=run_id,
                    symbol=symbol,
                    request_manifest_id=active_request_publication.manifest_id,
                    raw_attempts=raw_attempts[:-1],
                    published_by_attempt=invalid_attempt_publications,
                )
                received_source_publications.extend(invalid_publications)
                received_payloads.extend(item.stored_raw for item in raw_attempts[:-1])
            observed_dates = tuple(record.session_date for record in result.parsed.records)
            if observed_dates != expected_dates:
                missing = len(set(expected_dates) - set(observed_dates))
                extra = len(set(observed_dates) - set(expected_dates))
                raise SourceResponseError(
                    "The live source did not contain the exact XNYS acceptance window "
                    f"(missing={missing}, extra={extra})."
                )
            validate_yahoo_chart_v8(receipt.payload, request, result.parsed)
            partition = SnapshotPartition(
                path=raw_store.project_relative_path(stored_raw),
                sha256=stored_raw.content_sha256,
                byte_count=stored_raw.byte_count,
                record_count=len(result.parsed.records),
                schema_version=RAW_SCHEMA_VERSION,
                min_event_time=window.sessions[0].close_time,
                max_event_time=window.sessions[-1].close_time,
                min_availability_time=receipt.retrieval_time,
                max_availability_time=receipt.retrieval_time,
            )
            final_attempt = raw_attempts[-1]
            source_model = _source_manifest(
                run_id=run_id,
                symbol=symbol,
                request_manifest_id=active_request_publication.manifest_id,
                receipt=receipt,
                attempt_number=final_attempt.attempt_number,
                status=SourceManifestStatus.COMPLETE,
                record_count=len(result.parsed.records),
                coverage_start=window.sessions[0].close_time,
                coverage_end=window.sessions[-1].close_time,
                created_at=final_attempt.manifest_created_at,
            )
            source_publication = manifest_store.publish(source_model)
            received_source_publications.append(source_publication)
            received_payloads.append(stored_raw)
            completed.append(
                _CompletedSymbol(
                    symbol=symbol,
                    request_manifest=active_request_publication,
                    source_manifest=source_publication,
                    source_model=source_model,
                    stored_raw=stored_raw,
                    partition=partition,
                    record_count=len(result.parsed.records),
                )
            )
            terminal_source_publications.append(source_publication)
            active_request_publication = None
            active_request_started_at = None
    except BaseException as exc:
        failure = exc
    finally:
        if client is not None:
            try:
                client.close()
            except BaseException as close_exc:
                if failure is None:
                    failure = close_exc
                elif not isinstance(close_exc, Exception) and isinstance(failure, Exception):
                    close_exc.add_note(
                        "An earlier source operation also failed before close interruption."
                    )
                    failure = close_exc
                else:
                    failure.add_note("The live source client also failed during close.")

    if failure is not None:
        if not attempt_started and isinstance(failure, SourceAccessNotAuthorizedError):
            raise failure
        if attempt_started:
            time_floor = max(
                (
                    started_at,
                    active_request_started_at or started_at,
                    *(item.source_model.created_at for item in completed),
                    *(item.manifest_created_at for item in raw_attempts),
                )
            )
            try:
                finished = max(_now_utc(clock), time_floor)
            except (MrieError, OSError, TypeError, ValueError) as time_failure:
                finished = time_floor
                failure.add_note(
                    f"The terminal evidence clock failed safely ({type(time_failure).__name__})."
                )

            failed_count = 0
            invalid_count = 0
            try:
                if (
                    active_symbol is not None
                    and active_request_publication is not None
                    and raw_attempts
                ):
                    previously_published = set(invalid_attempt_publications)
                    invalid_publications = _publish_invalid_raw_attempts(
                        manifest_store,
                        run_id=run_id,
                        symbol=active_symbol,
                        request_manifest_id=active_request_publication.manifest_id,
                        raw_attempts=raw_attempts,
                        published_by_attempt=invalid_attempt_publications,
                    )
                    received_source_publications.extend(invalid_publications)
                    newly_published = set(invalid_attempt_publications) - previously_published
                    received_payloads.extend(
                        item.stored_raw
                        for item in raw_attempts
                        if item.attempt_number in newly_published
                    )
                    terminal_publication = invalid_attempt_publications[
                        raw_attempts[-1].attempt_number
                    ]
                    terminal_source_publications.append(terminal_publication)
                    invalid_count = 1
                elif (
                    active_symbol is not None
                    and active_request_publication is not None
                    and attempt_counter[0] > 0
                ):
                    failed_source = _failed_source_manifest(
                        run_id=run_id,
                        symbol=active_symbol,
                        request_manifest_id=active_request_publication.manifest_id,
                        attempt_number=attempt_counter[0],
                        retrieval_started_at=active_request_started_at or started_at,
                        retrieval_time=finished,
                    )
                    terminal_source_publications.append(manifest_store.publish(failed_source))
                    failed_count = 1
            except (MrieError, OSError, TypeError, ValueError) as evidence_failure:
                failure.add_note(
                    "Terminal source evidence could not be published safely "
                    f"({type(evidence_failure).__name__})."
                )

            if len(completed) == len(CORE_UNIVERSE_SYMBOLS):
                failed_count = 0
                invalid_count = 0
            try:
                publish_failed_state(
                    finished=finished,
                    failed_count=failed_count,
                    invalid_count=invalid_count,
                )
            except (MrieError, OSError, TypeError, ValueError) as run_failure:
                failure.add_note(
                    "The terminal FAILED run record could not be published safely "
                    f"({type(run_failure).__name__})."
                )
        if not isinstance(failure, Exception):
            raise failure
        raise SourceRequestError(
            f"The initial core backfill failed safely; run_id={run_id}."
        ) from failure

    finalized_at: datetime | None = None
    try:
        if len(completed) != len(CORE_UNIVERSE_SYMBOLS):
            raise SourceResponseError(
                "The complete core backfill did not reconcile all instruments."
            )

        finalized_at = _now_utc(clock)
        source_ids = tuple(item.source_manifest.manifest_id for item in completed)
        quality_model = _quality_manifest(
            run_id=run_id,
            snapshot_id=snapshot_id,
            window=window,
            evaluated_at=finalized_at,
        )
        quality_publication = manifest_store.publish(quality_model)
        complete_run = RunManifest(
            run_id=run_id,
            started_at=started_at,
            completed_at=finalized_at,
            data_cutoff_at=window.data_cutoff_at,
            decision_eligible_at=finalized_at,
            code_identity=runtime.code_identity,
            configuration_fingerprint=configuration_fingerprint,
            dependency_lock_sha256=runtime.dependency_lock_sha256,
            warehouse_schema_version=runtime.warehouse_schema_version,
            command_identity=command_identity,
            input_source_manifest_ids=source_ids,
            output_snapshot_id=snapshot_id,
            status="COMPLETE",
            validation_summary=RunValidationSummary(
                expected_instrument_count=len(CORE_UNIVERSE_SYMBOLS),
                complete_source_manifest_count=len(completed),
                partial_source_manifest_count=0,
                failed_source_manifest_count=0,
                invalid_source_manifest_count=0,
                warning_count=4,
            ),
            created_at=finalized_at,
        )
        complete_run_publication = manifest_store.publish(complete_run)
        snapshot_model = SnapshotManifest(
            snapshot_id=snapshot_id,
            parent_snapshot_id=None,
            run_id=run_id,
            code_identity=runtime.code_identity,
            configuration_fingerprint=configuration_fingerprint,
            data_cutoff_at=window.data_cutoff_at,
            decision_eligible_at=finalized_at,
            universe_version_id=CORE_UNIVERSE_VERSION_ID,
            source_manifest_ids=source_ids,
            partitions=tuple(item.partition for item in completed),
            quality_manifest_id=quality_model.quality_manifest_id,
            quality_state="WARN",
            publication_status="COMPLETE",
            created_at=finalized_at,
        )
        unique_received_payloads = _unique_payloads(received_payloads)
        snapshot_publication = manifest_store.publish_snapshot_last(
            snapshot_model,
            request_manifests=tuple(request_publications),
            source_manifests=tuple(received_source_publications),
            run_manifest=complete_run_publication,
            quality_manifest=quality_publication,
            received_payloads=unique_received_payloads,
            selected_partitions=tuple(item.stored_raw for item in completed),
            raw_store=raw_store,
        )
        total_records = sum(item.record_count for item in completed)
        total_bytes = sum(item.byte_count for item in unique_received_payloads)
        return BackfillResult(
            run_id=run_id,
            snapshot_id=snapshot_id,
            cutoff=cutoff,
            first_session=window.request_start,
            session_count_per_symbol=len(window.sessions),
            instrument_count=len(completed),
            total_record_count=total_records,
            total_raw_bytes=total_bytes,
            quality_state="WARN",
            snapshot_path=snapshot_publication.path,
            snapshot_sha256=snapshot_publication.content_sha256,
        )
    except BaseException as finalization_failure:
        base_time = finalized_at or started_at
        try:
            failure_time = max(_now_utc(clock), base_time + timedelta(microseconds=1))
        except (MrieError, OSError, TypeError, ValueError):
            failure_time = base_time + timedelta(microseconds=1)
        try:
            publish_failed_state(
                finished=failure_time,
                failed_count=0,
                invalid_count=0,
            )
        except BaseException as record_failure:
            if not isinstance(record_failure, Exception) and isinstance(
                finalization_failure, Exception
            ):
                record_failure.add_note(
                    "The terminal snapshot publication also failed before interruption."
                )
                raise record_failure from None
            finalization_failure.add_note(
                "The terminal snapshot failure record could not be published safely."
            )
        if not isinstance(finalization_failure, Exception):
            raise
        raise SourceRequestError(
            f"The initial core backfill failed during terminal publication; run_id={run_id}."
        ) from None
