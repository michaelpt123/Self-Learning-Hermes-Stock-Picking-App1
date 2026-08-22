"""Governed, project-local MRIE configuration loading."""

from __future__ import annotations

import hashlib
import json
import os
import re
from collections.abc import Mapping
from io import StringIO
from pathlib import Path
from typing import Any, Final, cast
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import yaml  # type: ignore[import-untyped]
from dotenv import dotenv_values
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from mrie.errors import PathContainmentError, SettingsError
from mrie.paths import (
    AUTHORIZED_ROOT,
    discover_project_root,
    inspect_regular_file,
    resolve_project_path,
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
            raise ValueError(f"unknown IANA timezone: {value}") from exc
        return value


class PathSettings(BaseModel):
    """All governed project-local runtime locations."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    config: Path
    data: Path
    raw: Path
    silver: Path
    gold: Path
    warehouse: Path
    quarantine: Path
    logs: Path
    models: Path
    reports: Path
    tasks: Path
    future_database: Path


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
            raise ValueError(f"unsupported log level: {value}")
        return normalized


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


def _read_yaml(path: Path) -> dict[str, Any]:
    try:
        parsed = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        raise SettingsError(f"Cannot read governed base configuration: {path}") from exc
    if not isinstance(parsed, dict):
        raise SettingsError("Governed base configuration must be a mapping.")
    return parsed


def load_settings(
    *,
    root: Path | None = None,
    explicit: Mapping[str, Any] | None = None,
    environment: Mapping[str, str] | None = None,
    env_file: Path | None = None,
    expected_root: Path | None = AUTHORIZED_ROOT,
) -> Settings:
    """Load settings with explicit > environment > root .env > YAML precedence."""
    project_root = (
        discover_project_root()
        if root is None
        else validate_project_root(root, expected_root=expected_root)
    )
    base_path = resolve_project_path("config/base.yaml", project_root, require_exists=True)
    merged = _read_yaml(base_path)

    governed_env_file = project_root / ".env"
    selected_env_file = governed_env_file if env_file is None else env_file
    if os.path.normcase(os.path.abspath(selected_env_file)) != os.path.normcase(
        os.path.abspath(governed_env_file)
    ):
        raise SettingsError("Only the project-root .env file may be loaded.")
    try:
        safe_env_file = inspect_regular_file(selected_env_file, project_root, required=False)
    except PathContainmentError as exc:
        raise SettingsError(f"Unsafe project-root .env: {exc}") from exc
    if safe_env_file is not None:
        try:
            env_text = safe_env_file.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            raise SettingsError("Cannot read the verified project-root .env safely.") from exc
        merged = _deep_merge(
            merged,
            _environment_overrides(dotenv_values(stream=StringIO(env_text))),
        )

    process_environment = os.environ if environment is None else environment
    merged = _deep_merge(merged, _environment_overrides(process_environment))
    if explicit is not None:
        merged = _deep_merge(merged, explicit)

    try:
        settings = Settings.model_validate(merged)
    except ValidationError as exc:
        raise SettingsError(f"Invalid MRIE configuration: {exc}") from exc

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
            name: resolve_project_path(value, project_root)
            for name, value in settings.paths.model_dump().items()
        }
        resolved_log_path = resolve_project_path(settings.logging.jsonl_path, project_root)
    except PathContainmentError as exc:
        raise SettingsError(str(exc)) from exc

    return settings.model_copy(
        update={
            "paths": settings.paths.model_copy(update=resolved_paths),
            "logging": settings.logging.model_copy(update={"jsonl_path": resolved_log_path}),
        }
    )
