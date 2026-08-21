"""Structured logging, redaction, and handler-governance tests."""

from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path

import pytest

from mrie.errors import LoggingConfigurationError
from mrie.logging_config import (
    JsonLineFormatter,
    RedactingConsoleFormatter,
    configure_logging,
    redact,
)
from mrie.settings import Settings, load_settings
from tests.support import create_governed_root


def test_nested_and_bearer_redaction() -> None:
    value = {
        "outer": [{"apiKey": "abc", "safe": "Bearer abc.def-123"}],
        "private_key": "material",
    }
    assert redact(value) == {
        "outer": [{"apiKey": "[REDACTED]", "safe": "Bearer [REDACTED]"}],
        "private_key": "[REDACTED]",
    }


def test_json_lines_are_valid_and_use_utc_timestamp() -> None:
    record = logging.LogRecord("mrie.test", logging.INFO, __file__, 1, "hello", (), None)
    record.event = "test.event"
    record.run_id = "run-1"
    record.data = {"password": "hidden", "safe": 3}
    payload = json.loads(JsonLineFormatter().format(record))
    assert payload["level"] == "INFO"
    assert payload["event"] == "test.event"
    assert payload["run_id"] == "run-1"
    assert payload["data"]["password"] == "[REDACTED]"
    assert payload["timestamp"].endswith("Z")
    parsed = datetime.fromisoformat(payload["timestamp"].replace("Z", "+00:00"))
    assert parsed.utcoffset() is not None


def test_console_formatter_redacts_bearer_values() -> None:
    record = logging.LogRecord(
        "mrie.test",
        logging.INFO,
        __file__,
        1,
        "authorization is Bearer abc.def-123",
        (),
        None,
    )
    assert RedactingConsoleFormatter().format(record) == "authorization is Bearer [REDACTED]"


def test_redaction_makes_arbitrary_values_json_safe() -> None:
    redacted = redact({"values": {Path("safe"), Path("other")}, "none": None})
    json.dumps(redacted)


def test_logging_is_idempotent_and_file_output_is_jsonl(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    settings = load_settings(
        root=root,
        environment={},
        explicit={"logging": {"file_enabled": True}},
        expected_root=root,
    )
    logger = configure_logging(settings, logger_name="mrie.test.idempotent")
    logger = configure_logging(settings, logger_name="mrie.test.idempotent")
    assert len(logger.handlers) == 1
    logger.info(
        "Bearer sensitive-value",
        extra={"event": "unit.test", "data": {"token": "secret-value"}},
    )
    for handler in logger.handlers:
        handler.flush()
    lines = settings.logging.jsonl_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    payload = json.loads(lines[0])
    assert payload["message"] == "Bearer [REDACTED]"
    assert payload["data"]["token"] == "[REDACTED]"
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()


def test_file_logging_disabled_does_not_create_logs_directory(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    settings = load_settings(root=root, environment={}, expected_root=root)
    logger = configure_logging(settings, logger_name="mrie.test.disabled")
    assert not (root / "logs").exists()
    assert logger.handlers == []


def test_logging_path_containment_is_enforced(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    settings = load_settings(root=root, environment={}, expected_root=root)
    unsafe = Settings.model_validate(
        {
            **settings.model_dump(),
            "logging": {
                **settings.logging.model_dump(),
                "file_enabled": True,
                "jsonl_path": tmp_path / "outside/log.jsonl",
            },
        }
    )
    with pytest.raises(LoggingConfigurationError, match="Unable to configure"):
        configure_logging(unsafe, logger_name="mrie.test.unsafe")
