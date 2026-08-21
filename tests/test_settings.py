"""Governed settings-source and validation tests."""

from pathlib import Path

import pytest

from mrie.errors import SettingsError
from mrie.settings import load_settings
from tests.support import create_governed_root


def test_base_yaml_loads_and_resolves_paths(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    settings = load_settings(root=root, environment={}, expected_root=root)
    assert settings.project.abbreviation == "MRIE"
    assert settings.paths.raw == root / "data/raw"
    assert settings.logging.level == "INFO"


def test_environment_and_explicit_override_precedence(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    (root / ".env").write_text("MRIE_LOG_LEVEL=WARNING\n", encoding="utf-8")
    settings = load_settings(
        root=root,
        environment={"MRIE_LOG_LEVEL": "DEBUG"},
        explicit={"logging": {"level": "ERROR"}},
        expected_root=root,
    )
    assert settings.logging.level == "ERROR"


def test_root_local_env_is_used_without_upward_search(tmp_path: Path) -> None:
    (tmp_path / ".env").write_text("MRIE_ENVIRONMENT=forbidden\n", encoding="utf-8")
    root = create_governed_root(tmp_path / "project")
    (root / ".env").write_text("MRIE_ENVIRONMENT=research\n", encoding="utf-8")
    settings = load_settings(root=root, environment={}, expected_root=root)
    assert settings.environment.name == "research"


def test_external_env_file_is_refused(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    external = tmp_path / "external.env"
    external.write_text("MRIE_LOG_LEVEL=DEBUG\n", encoding="utf-8")
    with pytest.raises(SettingsError, match=r"project-root \.env"):
        load_settings(root=root, env_file=external, expected_root=root)


def test_invalid_root_configuration_is_refused(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    with pytest.raises(SettingsError, match="Configured root"):
        load_settings(
            root=root,
            environment={"MRIE_ROOT": str(tmp_path / "outside")},
            expected_root=root,
        )


@pytest.mark.parametrize("level", ["TRACE", "verbose", ""])
def test_invalid_log_level_is_refused(tmp_path: Path, level: str) -> None:
    root = create_governed_root(tmp_path / "project")
    with pytest.raises(SettingsError, match="unsupported log level"):
        load_settings(
            root=root,
            explicit={"logging": {"level": level}},
            environment={},
            expected_root=root,
        )


def test_invalid_timezone_is_refused(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    with pytest.raises(SettingsError, match="unknown IANA timezone"):
        load_settings(
            root=root,
            environment={"MRIE_TIMEZONE": "Mars/Olympus"},
            expected_root=root,
        )


def test_configured_path_containment_is_enforced(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    with pytest.raises(SettingsError, match="escapes"):
        load_settings(
            root=root,
            explicit={"paths": {"reports": str(tmp_path / "outside")}},
            environment={},
            expected_root=root,
        )


def test_unknown_critical_configuration_is_refused(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    with pytest.raises(SettingsError, match="extra_forbidden"):
        load_settings(
            root=root,
            explicit={"brokerage": {"token": "not-allowed"}},
            environment={},
            expected_root=root,
        )


def test_redacted_dictionary_and_fingerprint_are_safe_and_deterministic(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    first = load_settings(root=root, environment={}, expected_root=root)
    second = load_settings(root=root, environment={}, expected_root=root)
    redacted = first.redacted_dict()
    assert redacted["project"] == first.model_dump(mode="json")["project"]
    assert len(first.fingerprint()) == 64
    assert first.fingerprint() == second.fingerprint()
    changed = load_settings(
        root=root,
        environment={"MRIE_LOG_LEVEL": "DEBUG"},
        expected_root=root,
    )
    assert changed.fingerprint() != first.fingerprint()
