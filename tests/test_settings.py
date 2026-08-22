"""Governed settings-source and validation tests."""

import os
import stat
from pathlib import Path
from types import SimpleNamespace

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


def test_absent_root_local_env_is_accepted(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    assert not (root / ".env").exists()
    settings = load_settings(root=root, environment={}, expected_root=root)
    assert settings.environment.name == "development"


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
        pytest.skip(f"Windows file-symlink creation unavailable: {exc}")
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
