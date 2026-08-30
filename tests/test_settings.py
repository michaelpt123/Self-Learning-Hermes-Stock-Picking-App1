"""Governed settings-source and validation tests."""

import logging
import os
import stat
from pathlib import Path
from types import SimpleNamespace

import pytest

from mrie.errors import SettingsError
from mrie.settings import load_settings
from tests.support import (
    create_governed_root,
    skip_windows_symlink_privilege_error,
)


def test_base_yaml_loads_and_resolves_paths(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    settings = load_settings(root=root, environment={}, expected_root=root)
    assert settings.project.abbreviation == "MRIE"
    assert settings.source.provider_id == "yahoo_finance"
    assert settings.source.network_enabled is False
    assert settings.source.credential_env_var is None
    assert settings.source.raw_path == root / "data/raw/yahoo"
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


def test_direct_mrie_process_override_wins_over_root_env(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    (root / ".env").write_text("MRIE_ENVIRONMENT=dotenv_value\n", encoding="utf-8")
    settings = load_settings(
        root=root,
        environment={"MRIE_ENVIRONMENT": "process_value"},
        expected_root=root,
    )
    assert settings.environment.name == "process_value"


def test_non_mrie_process_variable_has_no_direct_effect(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    settings = load_settings(
        root=root,
        environment={"OUTSIDE_NAME": "external_value"},
        expected_root=root,
    )
    assert settings.environment.name == "development"


def test_root_local_env_is_used_without_upward_search(tmp_path: Path) -> None:
    (tmp_path / ".env").write_text("MRIE_ENVIRONMENT=forbidden\n", encoding="utf-8")
    root = create_governed_root(tmp_path / "project")
    (root / ".env").write_text("MRIE_ENVIRONMENT=research\n", encoding="utf-8")
    settings = load_settings(root=root, environment={}, expected_root=root)
    assert settings.environment.name == "research"


def test_absent_root_local_env_is_accepted(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    assert not (root / ".env").exists()
    settings = load_settings(root=root, environment={}, expected_root=root)
    assert settings.environment.name == "development"


def test_dotenv_parser_is_called_with_interpolation_disabled(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    (root / ".env").write_text("MRIE_ENVIRONMENT=research\n", encoding="utf-8")
    observed: dict[str, object] = {}

    def fake_dotenv_values(*args: object, **kwargs: object) -> dict[str, str]:
        observed.update(kwargs)
        return {"MRIE_ENVIRONMENT": "research"}

    monkeypatch.setattr("mrie.settings.dotenv_values", fake_dotenv_values)
    settings = load_settings(root=root, environment={}, expected_root=root)
    assert settings.environment.name == "research"
    assert observed["interpolate"] is False


def test_dotenv_interpolation_expression_fails_without_external_value(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    external_value = "external_value_must_not_load"
    (root / ".env").write_text("MRIE_ENVIRONMENT=${OUTSIDE_NAME}\n", encoding="utf-8")
    with pytest.raises(SettingsError, match="interpolation syntax") as exc_info:
        load_settings(
            root=root,
            environment={"OUTSIDE_NAME": external_value},
            expected_root=root,
        )
    assert external_value not in str(exc_info.value)


def test_non_mrie_dotenv_key_fails_closed(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    (root / ".env").write_text("OUTSIDE_NAME=external_value\n", encoding="utf-8")
    with pytest.raises(SettingsError, match="non-MRIE assignment key"):
        load_settings(root=root, environment={}, expected_root=root)


def test_unsupported_mrie_dotenv_key_fails_closed(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    (root / ".env").write_text("MRIE_UNKNOWN=value\n", encoding="utf-8")
    with pytest.raises(SettingsError, match="unsupported MRIE setting"):
        load_settings(root=root, environment={}, expected_root=root)


def test_dotenv_assignment_without_value_fails_closed(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    (root / ".env").write_text("MRIE_ENVIRONMENT\n", encoding="utf-8")
    with pytest.raises(SettingsError, match="assignment without a value"):
        load_settings(root=root, environment={}, expected_root=root)


def test_dotenv_contents_are_absent_from_errors_and_logs(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    root = create_governed_root(tmp_path / "project")
    sentinel = "DOTENV_SECRET_SENTINEL_7f2d"
    dotenv_content = f"MRIE_ENVIRONMENT={sentinel}\n"
    (root / ".env").write_text(dotenv_content, encoding="utf-8")
    with (
        caplog.at_level(logging.DEBUG),
        pytest.raises(SettingsError, match="environment name") as exc_info,
    ):
        load_settings(root=root, environment={}, expected_root=root)
    assert sentinel not in str(exc_info.value)
    assert dotenv_content.strip() not in str(exc_info.value)
    assert sentinel not in caplog.text


def test_external_env_file_is_refused(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    external = tmp_path / "external.env"
    external.write_text("MRIE_LOG_LEVEL=DEBUG\n", encoding="utf-8")
    with pytest.raises(SettingsError, match=r"project-root \.env"):
        load_settings(root=root, env_file=external, expected_root=root)


def test_simulated_root_env_reparse_is_rejected_before_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    env_path = root / ".env"
    env_path.write_text("MRIE_ENVIRONMENT=external_value\n", encoding="utf-8")
    original_lstat = os.lstat
    dotenv_called = False

    def fake_lstat(path: os.PathLike[str] | str) -> os.stat_result | SimpleNamespace:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(env_path)):
            return SimpleNamespace(
                st_mode=stat.S_IFREG,
                st_file_attributes=getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400),
            )
        return original_lstat(path)

    def forbidden_dotenv_read(*args: object, **kwargs: object) -> dict[str, str]:
        nonlocal dotenv_called
        dotenv_called = True
        raise AssertionError(f"unsafe .env read attempted: {args!r} {kwargs!r}")

    monkeypatch.setattr(os, "lstat", fake_lstat)
    monkeypatch.setattr("mrie.settings.dotenv_values", forbidden_dotenv_read)
    with pytest.raises(SettingsError, match=r"Unsafe project-root \.env"):
        load_settings(root=root, environment={}, expected_root=root)
    assert dotenv_called is False


def test_real_root_env_link_to_external_file_is_rejected_when_supported(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    external = tmp_path / "external.env"
    external.write_text("MRIE_ENVIRONMENT=external_value\n", encoding="utf-8")
    env_path = root / ".env"
    try:
        env_path.symlink_to(external)
    except OSError as exc:
        skip_windows_symlink_privilege_error(exc, kind="file")
    with pytest.raises(SettingsError, match=r"Unsafe project-root \.env"):
        load_settings(root=root, environment={}, expected_root=root)


def test_inaccessible_root_env_fails_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    env_path = root / ".env"
    env_path.write_text("MRIE_ENVIRONMENT=must_not_load\n", encoding="utf-8")
    original_lstat = os.lstat

    def fail_env_lstat(path: os.PathLike[str] | str) -> os.stat_result:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(env_path)):
            raise PermissionError("synthetic env denial")
        return original_lstat(path)

    monkeypatch.setattr(os, "lstat", fail_env_lstat)
    with pytest.raises(SettingsError, match=r"Unsafe project-root \.env"):
        load_settings(root=root, environment={}, expected_root=root)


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


def test_configured_database_must_be_exact_governed_path(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    with pytest.raises(SettingsError, match="exact governed warehouse path"):
        load_settings(
            root=root,
            explicit={"paths": {"database": "data/warehouse/alternate.duckdb"}},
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
