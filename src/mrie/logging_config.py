"""Project-local human and JSONL logging with recursive redaction."""

from __future__ import annotations

import json
import logging
import re
from collections.abc import Mapping
from datetime import UTC, datetime
from logging.handlers import RotatingFileHandler
from typing import Final, cast

from rich.logging import RichHandler

from mrie.errors import LoggingConfigurationError, PathContainmentError
from mrie.paths import resolve_project_path
from mrie.settings import Settings

_SENSITIVE_KEY: Final[re.Pattern[str]] = re.compile(
    r"(?i)(secret|token|password|api_?key|apikey|credential|private_?key|authorization)"
)
_BEARER: Final[re.Pattern[str]] = re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._~+/=-]+")
_HANDLER_MARKER: Final[str] = "_mrie_managed_handler"


def redact(value: object) -> object:
    """Recursively redact sensitive keys and obvious bearer credentials."""
    if isinstance(value, Mapping):
        mapping = cast(Mapping[object, object], value)
        return {
            str(key): "[REDACTED]" if _SENSITIVE_KEY.search(str(key)) else redact(item)
            for key, item in mapping.items()
        }
    if isinstance(value, list):
        return [redact(item) for item in cast(list[object], value)]
    if isinstance(value, tuple):
        return tuple(redact(item) for item in cast(tuple[object, ...], value))
    if isinstance(value, (set, frozenset)):
        return sorted((redact(item) for item in value), key=str)
    if isinstance(value, str):
        return _BEARER.sub("Bearer [REDACTED]", value)
    if value is None or isinstance(value, (bool, int, float)):
        return value
    return _BEARER.sub("Bearer [REDACTED]", str(value))


class RedactingConsoleFormatter(logging.Formatter):
    """Prevent obvious credentials from reaching human console output."""

    def format(self, record: logging.LogRecord) -> str:
        return str(redact(record.getMessage()))


class JsonLineFormatter(logging.Formatter):
    """Render one stable JSON object per log record."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, object] = {
            "timestamp": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
            "level": record.levelname,
            "logger": record.name,
            "event": redact(getattr(record, "event", "log")),
            "message": redact(record.getMessage()),
        }
        run_id = getattr(record, "run_id", None)
        if run_id is not None:
            payload["run_id"] = redact(run_id)
        data = getattr(record, "data", None)
        if data is not None:
            payload["data"] = redact(data)
        return json.dumps(payload, sort_keys=True, ensure_ascii=False)


def configure_logging(settings: Settings, *, logger_name: str = "mrie") -> logging.Logger:
    """Configure MRIE handlers idempotently and fail visibly on errors."""
    logger = logging.getLogger(logger_name)
    for handler in list(logger.handlers):
        if getattr(handler, _HANDLER_MARKER, False):
            logger.removeHandler(handler)
            handler.close()

    try:
        logger.setLevel(settings.logging.level)
        logger.propagate = False
        if settings.logging.console_enabled:
            console = RichHandler(show_path=False, markup=False, rich_tracebacks=False)
            console.setFormatter(RedactingConsoleFormatter())
            setattr(console, _HANDLER_MARKER, True)
            logger.addHandler(console)

        if settings.logging.file_enabled:
            log_path = resolve_project_path(
                settings.logging.jsonl_path,
                settings.project.authorized_root,
            )
            log_path.parent.mkdir(parents=True, exist_ok=True)
            file_handler = RotatingFileHandler(
                log_path,
                maxBytes=settings.logging.max_bytes,
                backupCount=settings.logging.backup_count,
                encoding="utf-8",
            )
            file_handler.setFormatter(JsonLineFormatter())
            setattr(file_handler, _HANDLER_MARKER, True)
            logger.addHandler(file_handler)
    except (OSError, PathContainmentError, ValueError) as exc:
        raise LoggingConfigurationError("Unable to configure project-local logging.") from exc
    return logger
