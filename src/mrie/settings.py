"""Governed, project-local MRIE configuration loading."""

from __future__ import annotations

import hashlib
import json
import os
import re
from collections.abc import Mapping
from io import StringIO
from pathlib import Path
from typing import Any, Final, Literal, cast
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import yaml  # type: ignore[import-untyped]
from dotenv import dotenv_values
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from mrie.errors import PathContainmentError, SettingsError
from mrie.paths import (
    AUTHORIZED_ROOT,
    WINDOWS_ROOT,
    discover_project_root,
    resolve_project_path,
    resolve_project_path_lexically,
    safe_read_text,
    validate_project_root,
)

PROJECT_NAME: Final[str] = "Market Rotation Intelligence Engine"
PROJECT_ABBREVIATION: Final[str] = "MRIE"
ENVIRONMENT_KEYS: Final[dict[str, tuple[str, str]]] = {
    "MRIE_ROOT": ("project", "authorized_root"),
    "MRIE_ENVIRONMENT": ("environment", "name"),
    "MRIE_TIMEZONE": ("environment", "timezone"),
    "MRIE_LOG_LEVEL": ("logging", "level"),
    "MRIE_LOG_CONSOLE_ENABLED": ("logging", "console_enabled"),
    "MRIE_LOG_FILE_ENABLED": ("logging", "file_enabled"),
}
_SENSITIVE_KEY = re.compile(
    r"(?i)(secret|token|password|api_?key|credential|private_?key|authorization)"
)


class ProjectSettings(BaseModel):
    """Immutable project identity settings."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    name: str
    abbreviation: str
    authorized_root: Path


class EnvironmentSettings(BaseModel):
    """Runtime-environment labels with no credentials."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    name: str = "development"
    timezone: str = "America/New_York"

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        if not re.fullmatch(r"[a-z][a-z0-9_-]*", value):
            raise ValueError("environment name must be a lowercase identifier")
        return value

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except ZoneInfoNotFoundError as exc:
            raise ValueError("unknown IANA timezone") from exc
        return value


class PathSettings(BaseModel):
    """All governed project-local runtime locations."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    config: Path
    data: Path
    cache: Path = Path("data/cache")
    raw: Path
    silver: Path
    gold: Path
    warehouse: Path
    quarantine: Path
    logs: Path
    models: Path
    reports: Path
    tasks: Path
    database: Path


class LoggingSettings(BaseModel):
    """Secret-free logging policy."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    level: str = "INFO"
    console_enabled: bool = True
    file_enabled: bool = False
    jsonl_path: Path = Path("logs/mrie.jsonl")
    max_bytes: int = Field(default=5_000_000, ge=1)
    backup_count: int = Field(default=3, ge=0)

    @field_validator("level")
    @classmethod
    def validate_level(cls, value: str) -> str:
        normalized = value.upper()
        if normalized not in {"CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG"}:
            raise ValueError("unsupported log level")
        return normalized


class SourceRetrySettings(BaseModel):
    """Bounded retry settings with deterministic-testable timing."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    max_attempts: int = Field(ge=1, le=5)
    base_backoff_seconds: float = Field(ge=0.0, le=60.0)
    max_backoff_seconds: float = Field(ge=0.0, le=300.0)
    jitter_seconds: float = Field(ge=0.0, le=10.0)

    @model_validator(mode="after")
    def validate_backoff_order(self) -> SourceRetrySettings:
        if self.max_backoff_seconds < self.base_backoff_seconds:
            raise ValueError("maximum backoff must not be below base backoff")
        return self


class SourceSettings(BaseModel):
    """Governed source identity with a committed network-disabled default."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    provider_id: Literal["yahoo_finance"]
    client_library: Literal["yfinance"]
    provider_endpoint: Literal["yfinance.Ticker.history"]
    mapping_version: Literal["mrie.yfinance.v1"]
    history_basis: Literal["LATEST_REVISED_HISTORY"]
    network_enabled: bool = Field(strict=True)
    credential_env_var: None = None
    allowed_hosts: tuple[str, ...]
    allowed_path_prefixes: tuple[str, ...]
    cutoff_time: str
    cutoff_timezone: str
    max_requests_per_minute: int = Field(ge=1, le=60)
    read_timeout_seconds: float = Field(gt=0.0, le=60.0)
    max_response_bytes: int = Field(ge=1_024, le=100_000_000)
    max_pages: int = Field(ge=1, le=100)
    raw_path: Path
    cache_path: Path = Path("data/cache/yfinance")
    retry: SourceRetrySettings

    @field_validator("allowed_hosts")
    @classmethod
    def validate_allowed_hosts(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        if not value or len(set(value)) != len(value):
            raise ValueError("source hosts must be nonempty and unique")
        for host in value:
            if host != host.lower() or not re.fullmatch(r"[a-z0-9.-]+", host):
                raise ValueError("source hosts must be lowercase DNS names")
        return value

    @field_validator("allowed_path_prefixes")
    @classmethod
    def validate_path_prefixes(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        if not value or any(not item.startswith("/") or ".." in item for item in value):
            raise ValueError("source path prefixes must be absolute URL paths")
        return value

    @field_validator("cutoff_time")
    @classmethod
    def validate_cutoff_time(cls, value: str) -> str:
        if not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d", value):
            raise ValueError("source cutoff time must use HH:MM:SS")
        return value

    @field_validator("cutoff_timezone")
    @classmethod
    def validate_cutoff_timezone(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except ZoneInfoNotFoundError as exc:
            raise ValueError("unknown source cutoff timezone") from exc
        return value

    @model_validator(mode="after")
    def validate_endpoint_boundary(self) -> SourceSettings:
        if self.allowed_hosts != ("query2.finance.yahoo.com",):
            raise ValueError("source hosts must match the governed Yahoo chart boundary")
        if self.allowed_path_prefixes != ("/v8/finance/chart/",):
            raise ValueError("source paths must match the governed Yahoo chart boundary")
        if self.max_pages != 1:
            raise ValueError("the governed yfinance daily-history mapping is unpaginated")
        return self


class Settings(BaseSettings):
    """Validated MRIE settings after governed source precedence is applied."""

    model_config = SettingsConfigDict(
        extra="forbid",
        frozen=True,
        env_prefix="MRIE_",
        env_file=None,
    )
    project: ProjectSettings
    environment: EnvironmentSettings
    paths: PathSettings
    logging: LoggingSettings
    source: SourceSettings

    def redacted_dict(self) -> dict[str, object]:
        """Return a recursively redacted, JSON-compatible representation."""
        return cast(dict[str, object], _redact(self.model_dump(mode="json")))

    def fingerprint(self) -> str:
        """Return a deterministic SHA-256 for the validated secret-free settings."""
        payload = json.dumps(self.redacted_dict(), sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(payload.encode("utf-8")).hexdigest().upper()


def _redact(value: object) -> object:
    if isinstance(value, Mapping):
        mapping = cast(Mapping[object, object], value)
        return {
            str(key): "[REDACTED]" if _SENSITIVE_KEY.search(str(key)) else _redact(item)
            for key, item in mapping.items()
        }
    if isinstance(value, list):
        return [_redact(item) for item in cast(list[object], value)]
    return value


def _deep_merge(base: dict[str, Any], override: Mapping[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for key, value in override.items():
        current = merged.get(key)
        if isinstance(current, dict) and isinstance(value, Mapping):
            merged[key] = _deep_merge(current, value)
        else:
            merged[key] = value
    return merged


def _environment_overrides(values: Mapping[str, str | None]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for variable, (section, key) in ENVIRONMENT_KEYS.items():
        value = values.get(variable)
        if value is not None:
            result.setdefault(section, {})[key] = value
    return result


def _read_yaml(path: Path, root: Path) -> dict[str, Any]:
    try:
        parsed = yaml.safe_load(safe_read_text(path, root))
    except (OSError, UnicodeError, yaml.YAMLError, PathContainmentError) as exc:
        raise SettingsError(f"Cannot read governed base configuration: {path}") from exc
    if not isinstance(parsed, dict):
        raise SettingsError("Governed base configuration must be a mapping.")
    return parsed


def _read_governed_env(path: Path, root: Path) -> Mapping[str, str | None]:
    """Read a root-local dotenv without interpolation or ungoverned keys."""
    try:
        env_text = safe_read_text(path, root, required=False)
    except PathContainmentError as exc:
        raise SettingsError("Unsafe project-root .env.") from exc
    if env_text is None:
        return {}
    if "${" in env_text:
        raise SettingsError("Project-root .env interpolation syntax is prohibited.")
    try:
        parsed = dotenv_values(stream=StringIO(env_text), interpolate=False)
    except Exception:
        raise SettingsError("Cannot parse the project-root .env safely.") from None
    for key, value in parsed.items():
        if not key.startswith("MRIE_"):
            raise SettingsError("Project-root .env contains a non-MRIE assignment key.")
        if key not in ENVIRONMENT_KEYS:
            raise SettingsError("Project-root .env contains an unsupported MRIE setting.")
        if value is None:
            raise SettingsError("Project-root .env contains an assignment without a value.")
    return parsed


def _validation_summary(exc: ValidationError) -> str:
    """Summarize validation errors without including source values."""
    details: list[str] = []
    for error in exc.errors(include_url=False, include_input=False):
        location = ".".join(str(part) for part in error["loc"])
        details.append(f"{location}: {error['msg']} [{error['type']}]")
    return "; ".join(details)


def load_settings(
    *,
    root: Path | None = None,
    explicit: Mapping[str, Any] | None = None,
    environment: Mapping[str, str] | None = None,
    env_file: Path | None = None,
    expected_root: Path | None = AUTHORIZED_ROOT,
    inspect_source_storage: bool = True,
) -> Settings:
    """Load settings with explicit > environment > root .env > YAML precedence."""
    if type(inspect_source_storage) is not bool:
        raise SettingsError("Source-storage inspection mode must be boolean.")
    project_root = (
        discover_project_root()
        if root is None
        else validate_project_root(root, expected_root=expected_root)
    )
    base_path = project_root / "config/base.yaml"
    merged = _read_yaml(base_path, project_root)
    # Translate only the committed Windows default, before explicit overrides.
    project = merged.get("project")
    if (
        project_root == AUTHORIZED_ROOT
        and isinstance(project, dict)
        and project.get("authorized_root") == str(WINDOWS_ROOT)
    ):
        project["authorized_root"] = str(project_root)

    governed_env_file = project_root / ".env"
    selected_env_file = governed_env_file if env_file is None else env_file
    if os.path.normcase(os.path.abspath(selected_env_file)) != os.path.normcase(
        os.path.abspath(governed_env_file)
    ):
        raise SettingsError("Only the project-root .env file may be loaded.")
    merged = _deep_merge(
        merged,
        _environment_overrides(_read_governed_env(selected_env_file, project_root)),
    )

    process_environment = os.environ if environment is None else environment
    merged = _deep_merge(merged, _environment_overrides(process_environment))
    if explicit is not None:
        merged = _deep_merge(merged, explicit)

    try:
        settings = Settings.model_validate(merged)
    except ValidationError as exc:
        raise SettingsError(f"Invalid MRIE configuration: {_validation_summary(exc)}") from None

    if (
        settings.project.name != PROJECT_NAME
        or settings.project.abbreviation != PROJECT_ABBREVIATION
    ):
        raise SettingsError("Project identity does not match MRIE governance.")
    expected = project_root if expected_root is None else expected_root
    if os.path.normcase(os.path.abspath(settings.project.authorized_root)) != os.path.normcase(
        os.path.abspath(expected)
    ):
        raise SettingsError("Configured root does not match the governed root.")

    try:
        resolved_paths = {
            name: (
                resolve_project_path_lexically(value, project_root)
                if not inspect_source_storage and name == "raw"
                else resolve_project_path(value, project_root)
            )
            for name, value in settings.paths.model_dump().items()
        }
        resolved_log_path = resolve_project_path(settings.logging.jsonl_path, project_root)
        source_resolver = (
            resolve_project_path if inspect_source_storage else resolve_project_path_lexically
        )
        resolved_source_path = source_resolver(settings.source.raw_path, project_root)
        resolved_source_cache_path = source_resolver(settings.source.cache_path, project_root)
    except PathContainmentError as exc:
        raise SettingsError(str(exc)) from exc
    intended_database = project_root / "data/warehouse/mrie.duckdb"
    if os.path.normcase(os.path.abspath(resolved_paths["database"])) != os.path.normcase(
        os.path.abspath(intended_database)
    ):
        raise SettingsError("Configured database must be the exact governed warehouse path.")
    intended_cache = project_root / "data/cache"
    if os.path.normcase(os.path.abspath(resolved_paths["cache"])) != os.path.normcase(
        os.path.abspath(intended_cache)
    ):
        raise SettingsError("Configured cache must be the exact governed project-local path.")
    intended_source_cache = intended_cache / "yfinance"
    if os.path.normcase(os.path.abspath(resolved_source_cache_path)) != os.path.normcase(
        os.path.abspath(intended_source_cache)
    ):
        raise SettingsError("Configured source cache must be the exact governed yfinance path.")
    intended_source_raw = project_root / "data/raw/yahoo"
    if os.path.normcase(os.path.abspath(resolved_source_path)) != os.path.normcase(
        os.path.abspath(intended_source_raw)
    ):
        raise SettingsError("Configured source raw path must be the exact governed Yahoo path.")

    return settings.model_copy(
        update={
            "paths": settings.paths.model_copy(update=resolved_paths),
            "logging": settings.logging.model_copy(update={"jsonl_path": resolved_log_path}),
            "source": settings.source.model_copy(
                update={
                    "raw_path": resolved_source_path,
                    "cache_path": resolved_source_cache_path,
                }
            ),
        }
    )
