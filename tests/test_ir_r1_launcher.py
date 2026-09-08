"""Offline root-of-trust tests for the future isolated IR-R1 launcher."""

from __future__ import annotations

import hashlib
import importlib.machinery
import importlib.util
import json
import os
import stat
import subprocess
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import cast

import pytest

from mrie.sources import incremental_run as incremental_run_module
from mrie.sources.calendar import xnys_sessions
from mrie.sources.incremental_acquisition import (
    IncrementalAcquisitionMode,
    build_incremental_plan,
)
from mrie.sources.universe import CORE_UNIVERSE_SYMBOLS
from mrie.sources.verification import (
    ADMITTED_RAW_BASELINE_ID,
    ADMITTED_RAW_INVENTORY,
    ADMITTED_RAW_SNAPSHOT_ID,
)
from scripts import ir_r1_run as launcher

LAUNCHER_SHA256 = "A" * 64
PYTHON_EXECUTABLE_SHA256 = "B" * 64
DEPENDENCY_RUNTIME_SHA256 = "C" * 64
PYTHON_RUNTIME_SHA256 = "D" * 64
BOOTSTRAP_ATTESTATION_SHA256 = "E" * 64
WINDOWS_ROOT = Path(os.environ.get("SYSTEMROOT") or r"C:\Windows")
CURRENT_PHASE_IR_R1_BYTES = (
    b"# MRIE Current Phase\n\n"
    b"**Active checkpoint:** `IR-R1 \xe2\x80\x94 Governed Incremental Refresh Live Retrieval`.\n"
)


def _source_tree(tmp_path: Path) -> tuple[Path, dict[str, bytes]]:
    root = tmp_path / "project"
    sources = {
        "src/mrie/__init__.py": b"VALUE = 'source-only'\n",
        "src/mrie/sources/__init__.py": b"",
        "src/mrie/sources/incremental_run.py": b"VALUE = 'reviewed-source'\n",
    }
    for relative, payload in sources.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
    return root, sources


def _run_fixture_git(
    root: Path,
    *arguments: str,
    environment: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[bytes]:
    if not launcher.GIT_EXECUTABLE.is_file():
        pytest.skip("the frozen Git executable is unavailable")
    return subprocess.run(
        [str(launcher.GIT_EXECUTABLE), *arguments],
        cwd=root,
        env=environment,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=True,
        timeout=30,
    )


def _initialize_fixture_git(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    _run_fixture_git(root, "init", "--quiet", "-b", "main")
    _run_fixture_git(root, "config", "core.autocrlf", "false")


def _commit_fixture_git(root: Path, message: str) -> str:
    _run_fixture_git(root, "add", "--all")
    _run_fixture_git(
        root,
        "-c",
        "user.name=MRIE Test",
        "-c",
        "user.email=mrie-test@example.invalid",
        "commit",
        "--quiet",
        "-m",
        message,
    )
    return _run_fixture_git(root, "rev-parse", "HEAD").stdout.decode("ascii").strip()


def _implementation_surface_sha256(root: Path, revision: str) -> str:
    tree = launcher._tree_entries(root, revision)
    surface: list[dict[str, object]] = []
    for path in sorted(tree):
        if path in launcher._MUTABLE_GOVERNANCE_PATHS:
            continue
        mode, object_id = tree[path]
        payload = launcher._git(root, "cat-file", "blob", object_id)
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
    return hashlib.sha256(canonical).hexdigest().upper()


def _dependency_runtime(
    root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> launcher.DependencyRuntimeAttestation:
    files = {
        ".venv/Scripts/python.exe": b"synthetic-python-executable",
        ".venv/pyvenv.cfg": b"home = synthetic\n",
        ".venv/Lib/site-packages/example/__init__.py": b"VALUE = 'verified'\n",
        ".venv/Lib/site-packages/example/native.pyd": b"verified-native-bytes",
    }
    for relative, payload in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
    monkeypatch.setattr(sys, "executable", str(root / ".venv/Scripts/python.exe"))
    return launcher.attest_dependency_runtime(root)


def _predependency_payloads() -> tuple[bytes, bytes, bytes, bytes, bytes, dict[str, str]]:
    cutoff = date(2026, 9, 4)
    run_id = "ir-r1-offline-proof-20260904"
    launcher_bytes = b"# reviewed IR-R1 launcher\n"
    launcher_sha256 = hashlib.sha256(launcher_bytes).hexdigest().upper()
    implementation_commit = "e" * 40
    implementation_surface_sha256 = "F" * 64
    authorized_at = datetime(2026, 9, 5, 15, 0, tzinfo=UTC)
    command = launcher.exact_launcher_command(
        launcher_sha256=launcher_sha256,
        python_executable_sha256=PYTHON_EXECUTABLE_SHA256,
        dependency_runtime_inventory_sha256=DEPENDENCY_RUNTIME_SHA256,
        python_runtime_identity_sha256=PYTHON_RUNTIME_SHA256,
        cutoff=cutoff.isoformat(),
        run_id=run_id,
        destination="data/raw/yahoo",
        json_output=True,
    )
    plan = build_incremental_plan(
        run_id=run_id,
        mode=IncrementalAcquisitionMode.RUN,
        start=date(2025, 1, 27),
        end=cutoff + timedelta(days=1),
    )
    values: dict[str, object] = {
        "checkpoint_id": "IR-R1",
        "action_count": 1,
        "current_phase_sha256": hashlib.sha256(CURRENT_PHASE_IR_R1_BYTES).hexdigest().upper(),
        "command_identity": command,
        "launcher_relative_path": "scripts/ir_r1_run.py",
        "launcher_sha256": launcher_sha256,
        "source_import_policy": "EXACT_TRACKED_PY_SOURCE_ONLY",
        "dependency_runtime_schema_version": "mrie.ir_r1_dependency_runtime.v1",
        "python_executable_sha256": PYTHON_EXECUTABLE_SHA256,
        "dependency_runtime_inventory_sha256": DEPENDENCY_RUNTIME_SHA256,
        "python_runtime_identity_sha256": PYTHON_RUNTIME_SHA256,
        "configuration_fingerprint": "E" * 64,
        "run_id": run_id,
        "snapshot_id": f"snapshot-{run_id}",
        "quality_manifest_id": f"quality-{run_id}",
        "plan_sha256": plan.content_sha256,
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
        "universe_sha256": incremental_run_module.IR_R1_UNIVERSE_SHA256,
        "ordered_symbols": CORE_UNIVERSE_SYMBOLS,
        "first_session": date(2025, 1, 27),
        "cutoff": cutoff,
        "request_end": cutoff + timedelta(days=1),
        "xnys_session_count": len(xnys_sessions(date(2025, 1, 27), cutoff)),
        "allowed_hosts": incremental_run_module.IR_R1_ALLOWED_HOSTS,
        "allowed_path_prefixes": incremental_run_module.IR_R1_ALLOWED_PATHS,
        "logical_request_count": 19,
        "max_adapter_attempts_per_symbol": 3,
        "max_adapter_attempts_total": 57,
        "max_http_egresses_total": 57,
        "authority_consumption_hook": incremental_run_module.IR_R1_AUTHORITY_HOOK,
        "read_timeout_seconds": 30.0,
        "max_response_bytes": 10_000_000,
        "max_requests_per_minute": 30,
        "retry_policy": incremental_run_module.IRR1RetryPolicy(
            base_backoff_seconds=0.0,
            max_backoff_seconds=10.0,
            jitter_seconds=0.0,
        ),
        "disk_cache_policy": "DISABLED_IN_MEMORY_NO_PATH",
        "parent_snapshot_id": ADMITTED_RAW_SNAPSHOT_ID,
        "parent_snapshot_manifest_sha256": (incremental_run_module.IR_R1_PARENT_SNAPSHOT_SHA256),
        "parent_inventory_id": ADMITTED_RAW_BASELINE_ID,
        "parent_inventory_aggregate_sha256": (ADMITTED_RAW_INVENTORY.aggregate_sha256),
        "request_manifest_ids": tuple(
            f"request-{run_id}-{symbol.casefold()}" for symbol in CORE_UNIVERSE_SYMBOLS
        ),
    }
    execution_scope_sha256 = incremental_run_module.ir_r1_execution_scope_sha256(values)
    review = incremental_run_module.IRR1IndependentReviewRecord(
        implementation_commit=implementation_commit,
        implementation_surface_sha256=implementation_surface_sha256,
        execution_scope_sha256=execution_scope_sha256,
        reviewed_at=authorized_at - timedelta(hours=1),
    )
    user = incremental_run_module.IRR1UserAuthorizationRecord(
        execution_scope_sha256=execution_scope_sha256,
        authorized_at=authorized_at,
    )
    review_bytes = incremental_run_module.canonical_ir_r1_review_bytes(review)
    user_bytes = incremental_run_module.canonical_ir_r1_user_authorization_bytes(user)
    authority = incremental_run_module.FrozenIRR1Authority.model_validate(
        {
            **values,
            "accepted_design_commit": incremental_run_module.IR_R1_ACCEPTED_DESIGN_COMMIT,
            "implementation_commit": implementation_commit,
            "implementation_surface_sha256": implementation_surface_sha256,
            "execution_scope_sha256": execution_scope_sha256,
            "authorization_record_sha256": hashlib.sha256(user_bytes).hexdigest().upper(),
            "independent_review_record_sha256": hashlib.sha256(review_bytes).hexdigest().upper(),
            "dependency_lock_sha256": "9" * 64,
            "authorized_at": authorized_at,
        }
    )
    authority_bytes = incremental_run_module.canonical_ir_r1_authority_bytes(authority)
    expected = {
        "expected_command": command,
        "expected_python_executable_sha256": PYTHON_EXECUTABLE_SHA256,
        "expected_dependency_runtime_inventory_sha256": DEPENDENCY_RUNTIME_SHA256,
        "expected_python_runtime_identity_sha256": PYTHON_RUNTIME_SHA256,
    }
    return (
        authority_bytes,
        review_bytes,
        user_bytes,
        CURRENT_PHASE_IR_R1_BYTES,
        launcher_bytes,
        expected,
    )


def _rebind_predependency_records(
    authority_bytes: bytes,
    review_bytes: bytes,
    user_bytes: bytes,
    *,
    changes: dict[str, object],
) -> tuple[bytes, bytes, bytes, str]:
    """Recompute every early-gate hash without invoking canonical Pydantic models."""
    authority = json.loads(authority_bytes)
    review = json.loads(review_bytes)
    user = json.loads(user_bytes)
    authority.update(changes)
    scope = {field: authority[field] for field in launcher._EXECUTION_SCOPE_FIELDS}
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
    authority["execution_scope_sha256"] = scope_sha256
    review["execution_scope_sha256"] = scope_sha256
    user["execution_scope_sha256"] = scope_sha256
    rebound_review = json.dumps(
        review,
        allow_nan=False,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    rebound_user = json.dumps(
        user,
        allow_nan=False,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    authority["independent_review_record_sha256"] = (
        hashlib.sha256(rebound_review).hexdigest().upper()
    )
    authority["authorization_record_sha256"] = hashlib.sha256(rebound_user).hexdigest().upper()
    rebound_authority = json.dumps(
        authority,
        allow_nan=False,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return rebound_authority, rebound_review, rebound_user, authority["command_identity"]


def test_launcher_and_runtime_share_exact_v3_authority_and_phase_scope_schema() -> None:
    assert incremental_run_module.IR_R1_AUTHORITY_SCHEMA_VERSION == (
        "mrie.ir_r1_runtime_authority.v3"
    )
    assert frozenset(incremental_run_module.FrozenIRR1Authority.model_fields) == (
        launcher._AUTHORITY_KEYS
    )
    assert launcher._EXECUTION_SCOPE_FIELDS == (
        incremental_run_module._IR_R1_EXECUTION_SCOPE_FIELDS
    )
    assert "current_phase_sha256" in launcher._EXECUTION_SCOPE_FIELDS
    assert str(launcher.CURRENT_PHASE_RELATIVE_PATH) == (
        incremental_run_module.IR_R1_CURRENT_PHASE_RELATIVE_PATH.as_posix()
    )
    assert launcher._ACTIVE_IR_R1_CHECKPOINT_IDENTITY == (
        incremental_run_module._ACTIVE_IR_R1_CHECKPOINT_IDENTITY
    )


def test_dependency_runtime_inventory_matches_runtime_side_and_reports_exact_files(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, _sources = _source_tree(tmp_path)
    launcher_attestation = _dependency_runtime(root, monkeypatch)

    runtime_attestation = incremental_run_module._attest_ir_r1_dependency_runtime(root)
    report = json.loads(launcher.canonical_dependency_runtime_report(launcher_attestation))

    assert runtime_attestation.inventory == launcher_attestation.inventory
    assert runtime_attestation.inventory_sha256 == launcher_attestation.inventory_sha256
    assert runtime_attestation.python_executable_sha256 == (
        launcher_attestation.python_executable_sha256
    )
    assert runtime_attestation.python_identity_sha256 == (
        launcher_attestation.python_identity_sha256
    )
    assert report["schema_version"] == launcher.DEPENDENCY_RUNTIME_SCHEMA_VERSION
    assert report["file_count"] == len(launcher_attestation.inventory)
    assert report["byte_total"] == sum(
        byte_count for _path, byte_count, _sha256 in launcher_attestation.inventory
    )
    assert report["files"] == [
        {"path": path, "byte_count": byte_count, "sha256": sha256}
        for path, byte_count, sha256 in launcher_attestation.inventory
    ]


def test_dependency_runtime_inventory_rejects_casefold_collision() -> None:
    sha256 = "A" * 64
    inventory = (
        (".venv/Lib/site-packages/Example.py", 1, sha256),
        (".venv/Lib/site-packages/example.py", 1, sha256),
        (".venv/Scripts/python.exe", 1, sha256),
        (".venv/pyvenv.cfg", 1, sha256),
    )

    with pytest.raises(SystemExit, match="invalid or ambiguous"):
        launcher._canonical_dependency_inventory_sha256(inventory)


@pytest.mark.parametrize("mutation", ["addition", "removal"])
def test_dependency_runtime_revalidation_refuses_file_addition_or_removal(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutation: str,
) -> None:
    root, _sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    if mutation == "addition":
        (root / ".venv/Lib/site-packages/example/added.py").write_bytes(b"added")
    else:
        with pytest.raises(PermissionError):
            (root / ".venv/Lib/site-packages/example/native.pyd").unlink()
        attestation.close()
        (root / ".venv/Lib/site-packages/example/native.pyd").unlink()

    with pytest.raises(SystemExit, match="changed after attestation"):
        launcher.validate_dependency_runtime(root, attestation)


def test_dependency_runtime_refuses_mid_scan_directory_identity_change(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, _sources = _source_tree(tmp_path)
    _dependency_runtime(root, monkeypatch)
    site_root = root / ".venv/Lib/site-packages"
    original_lstat = os.lstat
    site_calls = 0

    def swapping_lstat(path: str | os.PathLike[str]) -> object:
        nonlocal site_calls
        observed = original_lstat(path)
        if os.path.normcase(os.path.abspath(path)) != os.path.normcase(os.path.abspath(site_root)):
            return observed
        site_calls += 1
        return SimpleNamespace(
            st_mode=observed.st_mode,
            st_dev=observed.st_dev,
            st_ino=observed.st_ino + (1 if site_calls > 1 else 0),
            st_size=observed.st_size,
            st_nlink=observed.st_nlink,
            st_mtime_ns=observed.st_mtime_ns,
            st_file_attributes=getattr(observed, "st_file_attributes", 0),
        )

    monkeypatch.setattr(os, "lstat", swapping_lstat)

    with pytest.raises(SystemExit, match="changed during enumeration"):
        launcher.attest_dependency_runtime(root)


def test_retained_handle_must_match_a_second_path_open(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    path = tmp_path / "runtime.py"
    path.write_bytes(b"verified")
    metadata = os.lstat(path)
    expected = launcher._metadata_identity(metadata)

    class FakeStream:
        def __init__(self, identity: tuple[int, int, int, int, int, int]) -> None:
            self._identity = identity
            self.closed = False

        def identity(self) -> tuple[int, int, int, int, int, int]:
            return self._identity

        def close(self) -> None:
            self.closed = True

    first = FakeStream((1, 2, 3, 4, 1, 5))
    second = FakeStream((1, 99, 3, 4, 1, 5))
    streams = iter((first, second))
    monkeypatch.setattr(
        launcher,
        "_open_frozen_windows_handle",
        lambda _path, *, directory: next(streams),
    )

    with pytest.raises(SystemExit, match="does not match its path"):
        launcher._retain_runtime_entry(
            path,
            directory=False,
            expected_metadata=expected,
        )

    assert first.closed is True
    assert second.closed is True


def test_attestation_failure_releases_every_retained_handle(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, _sources = _source_tree(tmp_path)
    initial = _dependency_runtime(root, monkeypatch)
    initial.close()

    def fail_after_retention(_inventory: object) -> str:
        raise SystemExit("synthetic canonicalization failure")

    monkeypatch.setattr(
        launcher,
        "_canonical_dependency_inventory_sha256",
        fail_after_retention,
    )
    with pytest.raises(SystemExit, match="canonicalization failure"):
        launcher.attest_dependency_runtime(root)

    runtime_file = root / ".venv/Lib/site-packages/example/__init__.py"
    runtime_file.write_bytes(b"released")
    site_root = root / ".venv/Lib/site-packages"
    renamed = root / ".venv/Lib/site-packages-released"
    site_root.rename(renamed)
    assert (renamed / "example/__init__.py").read_bytes() == b"released"


@pytest.mark.parametrize("kind", ["bytecode", "cache"])
def test_dependency_runtime_inventories_bytecode_and_cache_exactly(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    kind: str,
) -> None:
    root, _sources = _source_tree(tmp_path)
    initial = _dependency_runtime(root, monkeypatch)
    initial.close()
    package = root / ".venv/Lib/site-packages/example"
    if kind == "bytecode":
        (package / "rogue.pyc").write_bytes(b"bytecode")
    else:
        (package / "__pycache__").mkdir()

    attestation = launcher.attest_dependency_runtime(root)
    paths = {item[0] for item in attestation.inventory}
    if kind == "bytecode":
        assert ".venv/Lib/site-packages/example/rogue.pyc" in paths
    else:
        assert ".venv/Lib/site-packages/example/__pycache__" in (
            item[0]
            for item in attestation.guard.tree_snapshot  # type: ignore[union-attr]
        )
    attestation.close()


def test_dependency_runtime_refuses_unsafe_hard_link(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, _sources = _source_tree(tmp_path)
    _dependency_runtime(root, monkeypatch)
    original = root / ".venv/Lib/site-packages/example/__init__.py"
    os.link(original, root / ".venv/Lib/site-packages/example/alias.py")

    with pytest.raises(SystemExit, match="hard-link"):
        launcher.attest_dependency_runtime(root)


def test_dependency_runtime_refuses_special_file_entry(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, _sources = _source_tree(tmp_path)
    _dependency_runtime(root, monkeypatch)
    site_root = root / ".venv/Lib/site-packages"
    original_scandir = os.scandir

    class SpecialEntry:
        name = "special.pipe"
        path = str(site_root / name)

        def stat(self, *, follow_symlinks: bool = True) -> object:
            del follow_symlinks
            return SimpleNamespace(
                st_mode=stat.S_IFIFO,
                st_dev=1,
                st_ino=1,
                st_size=0,
                st_nlink=1,
                st_mtime_ns=0,
                st_file_attributes=0,
            )

    class SpecialScandir:
        def __enter__(self) -> object:
            return iter((SpecialEntry(),))

        def __exit__(
            self,
            _exc_type: object,
            _exc_value: object,
            _traceback: object,
        ) -> None:
            return None

    def special_scandir(path: str | os.PathLike[str]) -> object:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(site_root)):
            return SpecialScandir()
        return original_scandir(path)

    monkeypatch.setattr(os, "scandir", special_scandir)

    with pytest.raises(SystemExit, match="special file"):
        launcher.attest_dependency_runtime(root)


def test_dependency_runtime_refuses_reparse_root(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, _sources = _source_tree(tmp_path)
    _dependency_runtime(root, monkeypatch)
    site_root = root / ".venv/Lib/site-packages"
    original_lstat = os.lstat

    def reparse_lstat(path: str | os.PathLike[str]) -> object:
        observed = original_lstat(path)
        if os.path.normcase(os.path.abspath(path)) != os.path.normcase(os.path.abspath(site_root)):
            return observed
        return SimpleNamespace(
            st_mode=observed.st_mode,
            st_dev=observed.st_dev,
            st_ino=observed.st_ino,
            st_size=observed.st_size,
            st_nlink=observed.st_nlink,
            st_mtime_ns=observed.st_mtime_ns,
            st_file_attributes=(
                getattr(observed, "st_file_attributes", 0) | launcher._REPARSE_ATTRIBUTE
            ),
        )

    monkeypatch.setattr(os, "lstat", reparse_lstat)

    with pytest.raises(SystemExit, match="not direct and regular"):
        launcher.attest_dependency_runtime(root)


def test_dependency_runtime_refuses_interpreter_path_mismatch(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, _sources = _source_tree(tmp_path)
    _dependency_runtime(root, monkeypatch)
    monkeypatch.setattr(sys, "executable", str(root / ".venv/Scripts/other.exe"))

    with pytest.raises(SystemExit, match="outside the project-local executable"):
        launcher.attest_dependency_runtime(root)


def test_dependency_runtime_refuses_frozen_hash_mismatch(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, _sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    mismatched = launcher.DependencyRuntimeAttestation(
        schema_version=attestation.schema_version,
        inventory=attestation.inventory,
        inventory_sha256="0" * 64,
        python_executable_sha256=attestation.python_executable_sha256,
        python_identity_sha256=attestation.python_identity_sha256,
    )

    with pytest.raises(SystemExit, match="changed after attestation"):
        launcher.validate_dependency_runtime(root, mismatched)


def test_dependency_runtime_refuses_interpreter_metadata_change(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, _sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    monkeypatch.setattr(sys, "version", sys.version + " changed")

    with pytest.raises(SystemExit, match="changed after attestation"):
        launcher.validate_dependency_runtime(root, attestation)


@pytest.mark.parametrize(
    "relative",
    [
        ".venv/Scripts/adjacent-runtime.dll",
        ".venv/Lib/adjacent-runtime.pyd",
    ],
)
def test_complete_venv_boundary_detects_candidates_outside_site_packages(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    relative: str,
) -> None:
    root, _sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"new runtime candidate")

    with pytest.raises(SystemExit, match="changed after attestation"):
        launcher.validate_dependency_runtime(root, attestation)

    attestation.close()


def test_retained_runtime_blocks_transient_import_mutation_and_site_root_swap(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    finder = launcher.ExactMrieSourceFinder(
        root,
        sources,
        launcher_sha256=LAUNCHER_SHA256,
        dependency_runtime=attestation,
    )
    dependency_finder = finder.mrie_dependency_finder
    assert type(dependency_finder) is launcher.ExactDependencyFinder
    monkeypatch.setattr(
        sys,
        "meta_path",
        [finder, dependency_finder, *sys.meta_path],
    )
    monkeypatch.setattr(
        sys,
        "path",
        [*sys.path, str(root / ".venv/Lib/site-packages")],
    )
    finder.activate_dependency_runtime()
    original = root / ".venv/Lib/site-packages/example/__init__.py"
    site_root = root / ".venv/Lib/site-packages"
    spec = dependency_finder.find_spec("example")
    assert spec is not None and spec.loader is not None

    with pytest.raises(PermissionError):
        original.write_bytes(b"VALUE = 'transient attack'\n")
    with pytest.raises(PermissionError):
        site_root.rename(root / ".venv/Lib/site-packages-swapped")
    transient = site_root / "transient_shadow.py"
    transient.write_bytes(b"raise AssertionError('unlisted dependency executed')\n")
    with pytest.raises(SystemExit, match="outside the frozen runtime inventory"):
        dependency_finder.find_spec("transient_shadow")
    transient.unlink()

    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "example", module)
    spec.loader.exec_module(module)
    assert module.VALUE == "verified"
    assert module.__mrie_dependency_runtime_attestation__[1] == (
        ".venv/Lib/site-packages/example/__init__.py"
    )
    attestation.close()


def test_every_fetch_validation_has_one_full_scan_and_bounded_lightweight_checks(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    finder = launcher.ExactMrieSourceFinder(
        root,
        sources,
        launcher_sha256=LAUNCHER_SHA256,
        dependency_runtime=attestation,
    )
    dependency_finder = finder.mrie_dependency_finder
    assert type(dependency_finder) is launcher.ExactDependencyFinder
    monkeypatch.setattr(
        sys,
        "meta_path",
        [finder, dependency_finder, *sys.meta_path],
    )
    monkeypatch.setattr(
        sys,
        "path",
        [*sys.path, str(root / ".venv/Lib/site-packages")],
    )
    finder.activate_dependency_runtime()

    for _attempt in range(57):
        assert finder.mrie_validate_dependency_runtime()[-1] == 1

    assert attestation.guard is not None
    assert attestation.guard.full_scan_count == 1
    assert attestation.guard.lightweight_validation_count == 57
    attestation.close()


def test_predependency_surface_allows_canonical_docs_to_predate_runtime_records(
    tmp_path: Path,
) -> None:
    root = tmp_path / "production-shaped-project"
    _initialize_fixture_git(root)
    implementation_files = {
        "AGENTS.md": "# Permanent project rules\n",
        "docs/CURRENT_PHASE.md": "# Offline implementation checkpoint\n",
        "docs/PROJECT_MEMORY.md": "# Operational handoff\n",
        "docs/timeline/PROJECT_TIMELINE.md": "# Append-only timeline\n",
        "scripts/ir_r1_run.py": "# reviewed launcher\n",
        "src/mrie/__init__.py": "# reviewed package\n",
    }
    for relative, content in implementation_files.items():
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    implementation_commit = _commit_fixture_git(root, "reviewed implementation")
    surface_sha256 = _implementation_surface_sha256(root, implementation_commit)

    for relative in launcher._POST_IMPLEMENTATION_RUNTIME_RECORD_PATHS:
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("{}", encoding="utf-8")
    (root / "AGENTS.md").write_text("# Permanent rules plus live state\n", encoding="utf-8")
    (root / "docs/CURRENT_PHASE.md").write_text("# IR-R1 live checkpoint\n", encoding="utf-8")
    (root / "docs/PROJECT_MEMORY.md").write_text("# Updated handoff\n", encoding="utf-8")
    (root / "docs/timeline/PROJECT_TIMELINE.md").write_text(
        "# Append-only timeline\n\nIR-R1 governance recorded.\n",
        encoding="utf-8",
    )
    _commit_fixture_git(root, "post-review runtime governance")

    implementation_tree = launcher._tree_entries(root, implementation_commit)
    head_tree = launcher._tree_entries(root, "HEAD")
    assert {
        "AGENTS.md",
        "docs/CURRENT_PHASE.md",
        "docs/PROJECT_MEMORY.md",
        "docs/timeline/PROJECT_TIMELINE.md",
    }.issubset(implementation_tree)
    assert launcher._POST_IMPLEMENTATION_RUNTIME_RECORD_PATHS.isdisjoint(implementation_tree)
    assert launcher._POST_IMPLEMENTATION_RUNTIME_RECORD_PATHS.issubset(head_tree)

    launcher._validate_predependency_implementation_surface(
        root,
        {
            "implementation_commit": implementation_commit,
            "implementation_surface_sha256": surface_sha256,
        },
    )


def test_git_ignores_inherited_redirection_and_uses_exact_local_namespace(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "trusted-project"
    decoy = tmp_path / "outside-decoy"
    _initialize_fixture_git(root)
    _initialize_fixture_git(decoy)
    (root / "identity.txt").write_bytes(b"TRUSTED\n")
    trusted_head = _commit_fixture_git(root, "trusted identity")
    (decoy / "identity.txt").write_bytes(b"DECOY\n")
    _commit_fixture_git(decoy, "decoy identity")
    injected_excludes = tmp_path / "outside-excludes"
    injected_excludes.write_text("*\n", encoding="utf-8")
    injected_config = tmp_path / "outside-git-config"
    injected_config.write_text(
        "[core]\n"
        f"\texcludesFile = {injected_excludes.as_posix()}\n"
        f"\thooksPath = {(tmp_path / 'outside-hooks').as_posix()}\n",
        encoding="utf-8",
    )
    inherited_attacks = {
        "GIT_ALTERNATE_OBJECT_DIRECTORIES": str(decoy / ".git/objects"),
        "GIT_COMMON_DIR": str(decoy / ".git"),
        "GIT_CONFIG_COUNT": "1",
        "GIT_CONFIG_GLOBAL": str(injected_config),
        "GIT_CONFIG_KEY_0": "core.excludesFile",
        "GIT_CONFIG_NOSYSTEM": "0",
        "GIT_CONFIG_PARAMETERS": "'core.hooksPath=outside-hooks'",
        "GIT_CONFIG_SYSTEM": str(injected_config),
        "GIT_CONFIG_VALUE_0": str(injected_excludes),
        "GIT_DIR": str(decoy / ".git"),
        "GIT_INDEX_FILE": str(tmp_path / "outside-index"),
        "GIT_NAMESPACE": "outside",
        "GIT_OBJECT_DIRECTORY": str(decoy / ".git/objects"),
        "GIT_OPTIONAL_LOCKS": "1",
        "GIT_PAGER": str(tmp_path / "outside-pager.exe"),
        "GIT_REPLACE_REF_BASE": "refs/outside-replace",
        "GIT_WORK_TREE": str(decoy),
        "HOME": str(tmp_path / "outside-home"),
    }
    for name, value in inherited_attacks.items():
        monkeypatch.setenv(name, value)

    calls: list[tuple[list[str], Path, dict[str, str]]] = []
    original_run = subprocess.run

    def recording_run(
        command: list[str],
        *,
        cwd: Path,
        env: dict[str, str],
        stdin: int,
        stdout: int,
        stderr: int,
        check: bool,
        timeout: int,
    ) -> subprocess.CompletedProcess[bytes]:
        calls.append((command, cwd, env))
        return original_run(
            command,
            cwd=cwd,
            env=env,
            stdin=stdin,
            stdout=stdout,
            stderr=stderr,
            check=check,
            timeout=timeout,
        )

    monkeypatch.setattr(subprocess, "run", recording_run)
    observed_head = launcher._decode_git_line(
        launcher._git(root, "rev-parse", "HEAD"),
        label="trusted HEAD",
    )
    observed_blob_id = launcher._decode_git_line(
        launcher._git(root, "rev-parse", "HEAD:identity.txt"),
        label="trusted blob",
    )
    observed_payload = launcher._git(root, "cat-file", "blob", observed_blob_id)
    (root / "visible-untracked.txt").write_text("visible\n", encoding="utf-8")
    status = launcher._git(root, "status", "--porcelain=v1", "--untracked-files=all")

    assert observed_head == trusted_head
    assert observed_payload == b"TRUSTED\n"
    assert b"visible-untracked.txt" in status
    expected_environment_keys = set(launcher._GIT_FIXED_ENVIRONMENT)
    expected_environment_keys.update(
        name
        for name in launcher._GIT_HOST_ENVIRONMENT_ALLOWLIST
        if os.environ.get(name) is not None
    )
    assert calls
    for command, cwd, environment in calls:
        assert cwd == root
        assert set(environment) == expected_environment_keys
        assert environment["GIT_CONFIG_NOSYSTEM"] == "1"
        assert environment["GIT_CONFIG_GLOBAL"] == os.devnull
        assert environment["GIT_CONFIG_SYSTEM"] == os.devnull
        assert environment["GIT_NO_REPLACE_OBJECTS"] == "1"
        assert environment["GIT_PAGER"] == "cat"
        assert "HOME" not in environment
        assert "GIT_DIR" not in environment
        assert "GIT_WORK_TREE" not in environment
        assert "GIT_OBJECT_DIRECTORY" not in environment
        assert "GIT_ALTERNATE_OBJECT_DIRECTORIES" not in environment
        assert "GIT_CONFIG_COUNT" not in environment
        assert "GIT_CONFIG_PARAMETERS" not in environment
        assert "--no-pager" in command
        assert "--literal-pathspecs" in command
        assert "--no-replace-objects" in command
        assert f"--git-dir={root / '.git'}" in command
        assert f"--work-tree={root}" in command
        assert f"core.hooksPath={os.devnull}" in command
        assert f"core.attributesFile={os.devnull}" in command
        assert f"core.excludesFile={os.devnull}" in command
        assert str(decoy) not in command


def test_git_ignores_repository_replacement_refs_and_refuses_alternate_store(
    tmp_path: Path,
) -> None:
    root = tmp_path / "replace-proof"
    decoy = tmp_path / "alternate-store"
    _initialize_fixture_git(root)
    _initialize_fixture_git(decoy)
    (root / "identity.txt").write_bytes(b"ORIGINAL\n")
    original_commit = _commit_fixture_git(root, "original identity")
    (root / "identity.txt").write_bytes(b"REPLACEMENT\n")
    replacement_commit = _commit_fixture_git(root, "replacement identity")
    _run_fixture_git(root, "replace", original_commit, replacement_commit)

    assert _run_fixture_git(root, "show", f"{original_commit}:identity.txt").stdout == (
        b"REPLACEMENT\n"
    )
    assert launcher._git(root, "show", f"{original_commit}:identity.txt") == b"ORIGINAL\n"

    (decoy / "outside.txt").write_text("outside\n", encoding="utf-8")
    _commit_fixture_git(decoy, "outside object")
    alternates = root / ".git/objects/info/alternates"
    alternates.write_text(str(decoy / ".git/objects"), encoding="utf-8")
    with pytest.raises(SystemExit, match="Git redirection metadata is prohibited"):
        launcher._git(root, "rev-parse", "HEAD")


def test_git_refuses_repository_local_external_config_include(tmp_path: Path) -> None:
    root = tmp_path / "local-config-proof"
    _initialize_fixture_git(root)
    (root / "identity.txt").write_bytes(b"TRUSTED\n")
    _commit_fixture_git(root, "trusted identity")
    outside_config = tmp_path / "outside-included-config"
    outside_config.write_text("[core]\n\tbare = true\n", encoding="utf-8")
    local_config = root / ".git/config"
    local_config.write_bytes(
        local_config.read_bytes()
        + b"\n[include]\n\tpath = "
        + outside_config.as_posix().encode("utf-8")
        + b"\n"
    )

    with pytest.raises(SystemExit, match="external Git configuration includes are prohibited"):
        launcher._git(root, "rev-parse", "HEAD")


def test_read_unique_regular_refuses_mocked_ancestor_reparse_before_content(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "project"
    target = root / "docs/manifests/authority.json"
    target.parent.mkdir(parents=True)
    target.write_bytes(b"outside bytes must not be observed")
    reparsed_ancestor = root / "docs"
    original_lstat = os.lstat
    reads: list[Path] = []

    def reparse_lstat(path: str | os.PathLike[str]) -> object:
        observed = original_lstat(path)
        if os.path.normcase(os.path.abspath(path)) != os.path.normcase(
            os.path.abspath(reparsed_ancestor)
        ):
            return observed
        return SimpleNamespace(
            st_mode=observed.st_mode,
            st_dev=observed.st_dev,
            st_ino=observed.st_ino,
            st_file_attributes=(
                getattr(observed, "st_file_attributes", 0) | launcher._REPARSE_ATTRIBUTE
            ),
        )

    def forbidden_read(path: Path) -> bytes:
        reads.append(path)
        raise AssertionError("content access occurred through a reparsed ancestor")

    monkeypatch.setattr(os, "lstat", reparse_lstat)
    monkeypatch.setattr(Path, "read_bytes", forbidden_read)

    with pytest.raises(SystemExit, match="ancestor is not a direct regular directory"):
        launcher._read_unique_regular(target, root)

    assert reads == []


@pytest.mark.parametrize(
    "relative",
    [
        str(launcher.LAUNCHER_RELATIVE_PATH),
        str(launcher.AUTHORITY_RELATIVE_PATH),
        str(launcher.REVIEW_RELATIVE_PATH),
        str(launcher.USER_AUTHORIZATION_RELATIVE_PATH),
        str(launcher.CURRENT_PHASE_RELATIVE_PATH),
    ],
)
def test_every_predependency_worktree_read_refuses_reparsed_parent_without_content(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    relative: str,
) -> None:
    root = tmp_path / "project"
    target = root / relative
    target.parent.mkdir(parents=True)
    target.write_bytes(b"worktree bytes must not be observed")
    reparsed_parent = target.parent
    original_lstat = os.lstat
    reads: list[Path] = []

    def reparse_lstat(path: str | os.PathLike[str]) -> object:
        observed = original_lstat(path)
        if os.path.normcase(os.path.abspath(path)) != os.path.normcase(
            os.path.abspath(reparsed_parent)
        ):
            return observed
        return SimpleNamespace(
            st_mode=observed.st_mode,
            st_dev=observed.st_dev,
            st_ino=observed.st_ino,
            st_file_attributes=(
                getattr(observed, "st_file_attributes", 0) | launcher._REPARSE_ATTRIBUTE
            ),
        )

    def forbidden_read(path: Path) -> bytes:
        reads.append(path)
        raise AssertionError("a predependency worktree file was read through a reparse")

    monkeypatch.setattr(os, "lstat", reparse_lstat)
    monkeypatch.setattr(Path, "read_bytes", forbidden_read)
    monkeypatch.setattr(launcher, "_git", lambda _root, *_arguments: b"committed bytes")
    tree = {relative: ("100644", "a" * 40)}

    with pytest.raises(SystemExit, match="ancestor is not a direct regular directory"):
        launcher._verified_head_bytes(root, relative, tree)

    assert reads == []


def test_read_unique_regular_rechecks_ancestor_identity_after_content_read(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "project"
    target = root / "docs/manifests/authority.json"
    target.parent.mkdir(parents=True)
    target.write_bytes(b"reviewed authority")
    watched_ancestor = root / "docs"
    original_lstat = os.lstat
    ancestor_calls = 0

    def changing_lstat(path: str | os.PathLike[str]) -> object:
        nonlocal ancestor_calls
        observed = original_lstat(path)
        if os.path.normcase(os.path.abspath(path)) != os.path.normcase(
            os.path.abspath(watched_ancestor)
        ):
            return observed
        ancestor_calls += 1
        return SimpleNamespace(
            st_mode=observed.st_mode,
            st_dev=observed.st_dev,
            st_ino=observed.st_ino + (1 if ancestor_calls > 1 else 0),
            st_file_attributes=getattr(observed, "st_file_attributes", 0),
        )

    monkeypatch.setattr(os, "lstat", changing_lstat)

    with pytest.raises(SystemExit, match="changed during verification"):
        launcher._read_unique_regular(target, root)


@pytest.mark.skipif(os.name != "nt", reason="Windows directory-link proof")
def test_read_unique_regular_refuses_real_symlink_ancestor_before_content_when_supported(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "project"
    root.mkdir()
    outside = tmp_path / "outside-symlink-target"
    target = outside / "manifests/authority.json"
    target.parent.mkdir(parents=True)
    target.write_bytes(b"outside symlink bytes")
    linked_docs = root / "docs"
    try:
        os.symlink(outside, linked_docs, target_is_directory=True)
    except OSError as exc:
        pytest.skip(f"directory symlink capability unavailable: {exc}")
    reads: list[Path] = []

    def forbidden_read(path: Path) -> bytes:
        reads.append(path)
        raise AssertionError("content access occurred through a directory symlink")

    monkeypatch.setattr(Path, "read_bytes", forbidden_read)
    try:
        with pytest.raises(SystemExit, match="ancestor is not a direct regular directory"):
            launcher._read_unique_regular(root / "docs/manifests/authority.json", root)
        assert reads == []
    finally:
        os.unlink(linked_docs)


@pytest.mark.skipif(os.name != "nt", reason="Windows junction proof")
def test_read_unique_regular_refuses_real_junction_ancestor_before_content(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "project"
    root.mkdir()
    outside = tmp_path / "outside-junction-target"
    target = outside / "manifests/authority.json"
    target.parent.mkdir(parents=True)
    target.write_bytes(b"outside junction bytes")
    linked_docs = root / "docs"
    completed = subprocess.run(
        ["cmd.exe", "/d", "/c", "mklink", "/J", str(linked_docs), str(outside)],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=30,
    )
    if completed.returncode != 0:
        pytest.skip(
            "directory junction capability unavailable: "
            + completed.stderr.decode(errors="replace")
        )
    reads: list[Path] = []

    def forbidden_read(path: Path) -> bytes:
        reads.append(path)
        raise AssertionError("content access occurred through a directory junction")

    monkeypatch.setattr(Path, "read_bytes", forbidden_read)
    try:
        with pytest.raises(SystemExit, match="ancestor is not a direct regular directory"):
            launcher._read_unique_regular(root / "docs/manifests/authority.json", root)
        assert reads == []
    finally:
        os.rmdir(linked_docs)


@pytest.mark.parametrize(
    "mutation",
    ["authority_schema", "authority_noncanonical", "review", "user", "cross_hash"],
)
def test_invalid_governance_refuses_before_dependency_scan_or_import_exposure(
    monkeypatch: pytest.MonkeyPatch,
    mutation: str,
) -> None:
    (
        authority_bytes,
        review_bytes,
        user_bytes,
        current_phase_bytes,
        launcher_bytes,
        expected,
    ) = _predependency_payloads()

    def mutate(payload: bytes, key: str, value: object) -> bytes:
        document = json.loads(payload)
        document[key] = value
        return json.dumps(
            document,
            allow_nan=False,
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")

    if mutation == "authority_schema":
        authority_bytes = mutate(
            authority_bytes, "schema_version", "mrie.ir_r1_runtime_authority.v1"
        )
    elif mutation == "authority_noncanonical":
        authority_bytes += b"\n"
    elif mutation == "review":
        review_bytes = mutate(review_bytes, "decision", "REJECT")
    elif mutation == "user":
        user_bytes = mutate(user_bytes, "state", "AUTHORITY_CONSUMED")
    else:
        authority_bytes = mutate(authority_bytes, "independent_review_record_sha256", "0" * 64)
    scans: list[Path] = []
    path_before = tuple(sys.path)

    def forbidden_scan(root: Path) -> object:
        scans.append(root)
        raise AssertionError("invalid governance reached dependency scan")

    monkeypatch.setattr(launcher, "attest_dependency_runtime", forbidden_scan)
    with pytest.raises(SystemExit):
        launcher._validate_predependency_then_attest(
            Path(r"C:\synthetic-mrie-root"),
            authority_bytes=authority_bytes,
            review_bytes=review_bytes,
            user_authorization_bytes=user_bytes,
            current_phase_bytes=current_phase_bytes,
            launcher_bytes=launcher_bytes,
            **expected,
        )

    assert scans == []
    assert tuple(sys.path) == path_before


@pytest.mark.parametrize(
    ("case", "candidate", "rebind"),
    [
        ("missing", b"", False),
        ("tampered", b"**Active checkpoint:** `IR-R1`\xff\n", True),
        ("stale", CURRENT_PHASE_IR_R1_BYTES + b"# stale extra bytes\n", False),
        (
            "wrong",
            b"**Active checkpoint:** `IR-I1 \xe2\x80\x94 Offline Implementation`.\n",
            True,
        ),
        (
            "duplicate",
            CURRENT_PHASE_IR_R1_BYTES + b"**Active checkpoint:** `IR-R1`.\n",
            True,
        ),
        (
            "inline-duplicate",
            CURRENT_PHASE_IR_R1_BYTES
            + b"Note: **Active checkpoint:** `IR-I1 \xe2\x80\x94 Offline Implementation`.\n",
            True,
        ),
        (
            "indented-duplicate",
            CURRENT_PHASE_IR_R1_BYTES
            + b"  **Active checkpoint:** `IR-I1 \xe2\x80\x94 Offline Implementation`.\n",
            True,
        ),
        (
            "ambiguous",
            b"**Active checkpoint:** `IR-R1 or IR-R2`.\n",
            True,
        ),
        (
            "ambiguous-later-checkpoint",
            b"**Active checkpoint:** `IR-R1 or Checkpoint 3C`.\n",
            True,
        ),
        (
            "ambiguous-later-phase",
            b"**Active checkpoint:** `IR-R1 and Phase 6`.\n",
            True,
        ),
    ],
)
def test_current_phase_state_refuses_before_dependency_scan_or_import_exposure(
    monkeypatch: pytest.MonkeyPatch,
    case: str,
    candidate: bytes,
    rebind: bool,
) -> None:
    (
        authority_bytes,
        review_bytes,
        user_bytes,
        _current_phase_bytes,
        launcher_bytes,
        expected,
    ) = _predependency_payloads()
    if rebind:
        authority_bytes, review_bytes, user_bytes, expected_command = _rebind_predependency_records(
            authority_bytes,
            review_bytes,
            user_bytes,
            changes={"current_phase_sha256": hashlib.sha256(candidate).hexdigest().upper()},
        )
        expected["expected_command"] = expected_command
    reached: list[str] = []

    def forbidden_surface(_root: Path, _authority: object) -> None:
        reached.append("surface")

    def forbidden_scan(_root: Path) -> object:
        reached.append("dependency")
        raise AssertionError("invalid CURRENT_PHASE reached dependency scan")

    monkeypatch.setattr(
        launcher, "_validate_predependency_implementation_surface", forbidden_surface
    )
    monkeypatch.setattr(launcher, "attest_dependency_runtime", forbidden_scan)

    with pytest.raises(SystemExit):
        launcher._validate_predependency_then_attest(
            Path(r"C:\synthetic-mrie-root"),
            authority_bytes=authority_bytes,
            review_bytes=review_bytes,
            user_authorization_bytes=user_bytes,
            current_phase_bytes=candidate,
            launcher_bytes=launcher_bytes,
            **expected,
        )

    assert reached == [], case


@pytest.mark.parametrize("case", ["zero_timeout", "short_window"])
def test_canonical_model_rejections_also_stop_before_dependency_scan(
    monkeypatch: pytest.MonkeyPatch,
    case: str,
) -> None:
    """The stdlib gate must be at least as strict as the later canonical model."""
    (
        authority_bytes,
        review_bytes,
        user_bytes,
        current_phase_bytes,
        launcher_bytes,
        expected,
    ) = _predependency_payloads()
    if case == "zero_timeout":
        changes: dict[str, object] = {"read_timeout_seconds": 0.0}
    else:
        cutoff = date(2025, 3, 14)
        request_end = cutoff + timedelta(days=1)
        command = launcher.exact_launcher_command(
            launcher_sha256=hashlib.sha256(launcher_bytes).hexdigest().upper(),
            python_executable_sha256=PYTHON_EXECUTABLE_SHA256,
            dependency_runtime_inventory_sha256=DEPENDENCY_RUNTIME_SHA256,
            python_runtime_identity_sha256=PYTHON_RUNTIME_SHA256,
            cutoff=cutoff.isoformat(),
            run_id="ir-r1-offline-proof-20260904",
            destination="data/raw/yahoo",
            json_output=True,
        )
        changes = {
            "command_identity": command,
            "cutoff": cutoff.isoformat(),
            "request_end": request_end.isoformat(),
            "xnys_session_count": launcher._xnys_session_count(
                date(2025, 1, 27),
                cutoff,
            ),
            "plan_sha256": launcher._incremental_plan_sha256(
                "ir-r1-offline-proof-20260904",
                date(2025, 1, 27),
                request_end,
            ),
        }
    authority_bytes, review_bytes, user_bytes, expected_command = _rebind_predependency_records(
        authority_bytes,
        review_bytes,
        user_bytes,
        changes=changes,
    )
    expected["expected_command"] = expected_command

    def forbidden_surface(_root: Path, _authority: object) -> None:
        raise AssertionError("canonical rejection reached Git surface validation")

    def forbidden_scan(_root: Path) -> object:
        raise AssertionError("canonical rejection reached dependency scan")

    monkeypatch.setattr(
        launcher,
        "_validate_predependency_implementation_surface",
        forbidden_surface,
    )
    monkeypatch.setattr(launcher, "attest_dependency_runtime", forbidden_scan)

    with pytest.raises(SystemExit):
        launcher._validate_predependency_then_attest(
            Path(r"C:\synthetic-mrie-root"),
            authority_bytes=authority_bytes,
            review_bytes=review_bytes,
            user_authorization_bytes=user_bytes,
            current_phase_bytes=current_phase_bytes,
            launcher_bytes=launcher_bytes,
            **expected,
        )


@pytest.mark.parametrize(
    "cutoff",
    [date(2025, 3, 14), date(2026, 9, 4), date(2027, 6, 15)],
)
def test_stdlib_predependency_calendar_and_plan_match_canonical_runtime(
    cutoff: date,
) -> None:
    start = date(2025, 1, 27)
    end = cutoff + timedelta(days=1)
    sessions = xnys_sessions(start, cutoff)
    plan = build_incremental_plan(
        run_id="ir-r1-predependency-crosscheck",
        mode=IncrementalAcquisitionMode.RUN,
        start=start,
        end=end,
    )

    assert launcher._xnys_session_count(start, cutoff) == len(sessions)
    assert (
        launcher._incremental_plan_sha256("ir-r1-predependency-crosscheck", start, end)
        == plan.content_sha256
    )


def test_dependency_mutation_after_first_gate_is_blocked_before_client_or_egress(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    dependency_runtime = _dependency_runtime(root, monkeypatch)
    finder = launcher.ExactMrieSourceFinder(
        root,
        sources,
        launcher_sha256=LAUNCHER_SHA256,
        bootstrap_attestation_sha256=BOOTSTRAP_ATTESTATION_SHA256,
        dependency_runtime=dependency_runtime,
    )
    reached: list[str] = []
    monkeypatch.setattr(
        launcher,
        "_assert_isolated_interpreter_for_runtime",
        lambda: None,
    )
    dependency_finder = finder.mrie_dependency_finder
    assert type(dependency_finder) is launcher.ExactDependencyFinder
    monkeypatch.setattr(
        sys,
        "meta_path",
        [finder, dependency_finder, *sys.meta_path],
    )
    monkeypatch.setattr(
        sys,
        "path",
        [*sys.path, str(root / ".venv/Lib/site-packages")],
    )
    finder.activate_dependency_runtime()

    with pytest.raises(PermissionError):
        (root / ".venv/Lib/site-packages/example/__init__.py").write_bytes(
            b"VALUE = 'substituted'\n"
        )
    launcher._validate_loaded_source_runtime(
        root,
        finder,
        launcher_sha256=LAUNCHER_SHA256,
        bootstrap_attestation_sha256=BOOTSTRAP_ATTESTATION_SHA256,
        inventory_sha256=finder.mrie_source_only_inventory_sha256,
        dependency_runtime_inventory_sha256=dependency_runtime.inventory_sha256,
        python_executable_sha256=dependency_runtime.python_executable_sha256,
        python_runtime_identity_sha256=dependency_runtime.python_identity_sha256,
        loaded_modules={},
        meta_path=(finder, dependency_finder),
    )

    assert reached == []
    dependency_runtime.close()


def test_launcher_and_runtime_authority_construct_the_same_exact_command() -> None:
    launcher_sha256 = "1" * 64
    assert launcher._IN_MEMORY_BOOTSTRAP == incremental_run_module._IR_R1_IN_MEMORY_BOOTSTRAP
    assert (
        launcher._BOOTSTRAP_ATTESTATION_SCHEMA
        == incremental_run_module._IR_R1_BOOTSTRAP_ATTESTATION_SCHEMA
    )
    assert (
        launcher._BOOTSTRAP_PROFILE_SCHEMA == incremental_run_module._IR_R1_BOOTSTRAP_PROFILE_SCHEMA
    )
    expected = launcher.exact_launcher_command(
        launcher_sha256=launcher_sha256,
        python_executable_sha256=PYTHON_EXECUTABLE_SHA256,
        dependency_runtime_inventory_sha256=DEPENDENCY_RUNTIME_SHA256,
        python_runtime_identity_sha256=PYTHON_RUNTIME_SHA256,
        cutoff="2026-09-04",
        run_id="ir-r1-offline-proof-20260904",
        destination="data/raw/yahoo",
        json_output=True,
    )

    assert expected == incremental_run_module._exact_cli_command(
        launcher_sha256=launcher_sha256,
        python_executable_sha256=PYTHON_EXECUTABLE_SHA256,
        dependency_runtime_inventory_sha256=DEPENDENCY_RUNTIME_SHA256,
        python_runtime_identity_sha256=PYTHON_RUNTIME_SHA256,
        cutoff=date(2026, 9, 4),
        run_id="ir-r1-offline-proof-20260904",
        destination="data/raw/yahoo",
        json_output=True,
    )
    assert "-I -S -B -P -c" in expected
    assert "scripts\\ir_r1_run.py" in expected
    assert "[System.IO.File]::ReadAllBytes($launcher)" in expected
    assert "[System.IO.FileShare]::Read" in expected
    assert "$pythonAfterStart" in expected
    assert expected.index("$pythonAfterStart") > expected.index("$process.Start()")
    assert f"if ($actual -cne '{launcher_sha256}')" in expected
    assert "$psi.RedirectStandardInput=$true" in expected
    assert "$e=$psi.EnvironmentVariables;$e.Clear()" in expected
    assert "$e['SystemRoot']=$w;$e['WINDIR']=$w" in expected
    assert launcher._BOOTSTRAP_PROFILE_ENV in expected
    assert "$process.StandardInput.BaseStream.Write($bytes,0,$bytes.Length)" in expected
    assert "ToBase64String" not in expected
    assert len(expected) < 4_096
    assert len(expected.encode("utf-16-le")) // 2 < 4_096
    assert not expected.startswith("mrie ")


@pytest.mark.parametrize("json_output", [False, True], ids=["text", "json"])
def test_process_start_info_round_trip_attests_exact_scrubbed_child(
    tmp_path: Path,
    json_output: bool,
) -> None:
    launcher_path = tmp_path / "safe-bootstrap-probe.py"
    probe_payload = (
        b"import json,os,sys\n"
        b"s=__mrie_ir_r1_stage_zero__\n"
        b"print(json.dumps({"
        b"'active_argv':sys.argv,'base_executable':sys._base_executable,"
        b"'cwd':os.getcwd(),'entry_argv':s[2],'environment_snapshot':s[5],"
        b"'executable':sys.executable,'file':__file__,'flags':s[3],"
        b"'launcher_byte_count':__launcher_byte_count__,"
        b"'launcher_stdin_sha256':__launcher_stdin_sha256__,"
        b"'live_environment':dict(os.environ),"
        b"'main_identity':globals() is vars(sys.modules['__main__']),"
        b"'marker':s[4],'original_argv':sys.orig_argv,'schema':s[0]},sort_keys=True))\n"
    )
    launcher_path.write_bytes(probe_payload)
    launcher_sha256 = hashlib.sha256(probe_payload).hexdigest().upper()
    python_executable = Path(sys.executable)
    python_executable_sha256 = hashlib.sha256(python_executable.read_bytes()).hexdigest().upper()
    process_argv = launcher._launcher_process_argv(
        launcher_path=launcher_path,
        launcher_sha256=launcher_sha256,
        python_executable_sha256=python_executable_sha256,
        dependency_runtime_inventory_sha256=DEPENDENCY_RUNTIME_SHA256,
        python_runtime_identity_sha256=PYTHON_RUNTIME_SHA256,
        cutoff="2026-09-04",
        run_id="ir-r1-offline-proof-20260904",
        destination="data/raw/yahoo",
        json_output=json_output,
    )
    process_arguments = subprocess.list2cmdline(process_argv)
    expected_profile_sha256 = launcher._bootstrap_profile_sha256(
        python_executable=python_executable,
        launcher_path=launcher_path,
        working_directory=tmp_path,
        process_arguments=process_arguments,
    )
    command = launcher.verified_launcher_bootstrap_command(
        python_executable=python_executable,
        launcher_path=launcher_path,
        launcher_sha256=launcher_sha256,
        python_executable_sha256=python_executable_sha256,
        dependency_runtime_inventory_sha256=DEPENDENCY_RUNTIME_SHA256,
        python_runtime_identity_sha256=PYTHON_RUNTIME_SHA256,
        cutoff="2026-09-04",
        run_id="ir-r1-offline-proof-20260904",
        destination="data/raw/yahoo",
        json_output=json_output,
        working_directory=tmp_path,
    )
    parent_environment = dict(os.environ)
    parent_environment.update(
        {
            launcher._BOOTSTRAP_PROFILE_ENV: "PRESEEDED",
            "GIT_DIR": r"C:\hostile-git",
            "HTTPS_PROXY": "http://127.0.0.1:1",
            "MRIE_HOSTILE": "present",
            "PATH": r"C:\hostile-path",
            "PYTHONPATH": r"C:\hostile-python",
        }
    )
    powershell = WINDOWS_ROOT / "System32/WindowsPowerShell/v1.0/powershell.exe"

    completed = subprocess.run(
        [str(powershell), "-NoProfile", "-NonInteractive", "-Command", command],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        env=parent_environment,
        timeout=30,
    )

    assert completed.returncode == 0, completed.stderr.decode(errors="replace")
    observed = json.loads(completed.stdout)
    assert observed["main_identity"] is True
    assert observed["schema"] == launcher._BOOTSTRAP_ATTESTATION_SCHEMA
    assert observed["active_argv"] == ["-c", *process_argv[7:]]
    assert observed["entry_argv"] == ["-c", str(launcher_path), *process_argv[7:]]
    assert observed["original_argv"][1:] == list(process_argv)
    assert os.path.normcase(os.path.abspath(observed["base_executable"])) == os.path.normcase(
        os.path.abspath(sys._base_executable)
    )
    assert os.path.normcase(os.path.abspath(observed["executable"])) == os.path.normcase(
        os.path.abspath(python_executable)
    )
    assert os.path.normcase(os.path.abspath(observed["cwd"])) == os.path.normcase(
        os.path.abspath(tmp_path)
    )
    assert observed["file"] == str(launcher_path)
    assert observed["flags"] == [1, 1, 1, True]
    assert observed["launcher_byte_count"] == len(probe_payload)
    assert observed["launcher_stdin_sha256"] == launcher_sha256
    assert observed["marker"] == expected_profile_sha256
    assert {name.casefold() for name in observed["live_environment"]} == {
        "systemroot",
        "windir",
    }
    assert {name.casefold() for name, _value in observed["environment_snapshot"]} == {
        "systemroot",
        "windir",
        launcher._BOOTSTRAP_PROFILE_ENV.casefold(),
    }
    assert len(command.encode("utf-16-le")) // 2 < 4_096


def _exact_current_launcher_process() -> tuple[Path, str, tuple[str, ...]]:
    launcher_path = Path(launcher.__file__)
    launcher_sha256 = hashlib.sha256(launcher_path.read_bytes()).hexdigest().upper()
    process_argv = launcher._launcher_process_argv(
        launcher_path=launcher_path,
        launcher_sha256=launcher_sha256,
        python_executable_sha256=(
            hashlib.sha256(Path(sys.executable).read_bytes()).hexdigest().upper()
        ),
        dependency_runtime_inventory_sha256=DEPENDENCY_RUNTIME_SHA256,
        python_runtime_identity_sha256=PYTHON_RUNTIME_SHA256,
        cutoff="2026-09-04",
        run_id="ir-r1-offline-proof-20260904",
        destination="data/raw/yahoo",
        json_output=True,
    )
    return launcher_path, launcher_sha256, process_argv


def _run_current_launcher_bootstrap(
    *,
    executable: Path | None = None,
    observed_process_argv: tuple[str, ...] | None = None,
    marker: str | None = "expected",
    payload: bytes | None = None,
) -> subprocess.CompletedProcess[bytes]:
    launcher_path, _launcher_sha256, expected_process_argv = _exact_current_launcher_process()
    python_executable = Path(sys.executable)
    profile_sha256 = launcher._bootstrap_profile_sha256(
        python_executable=python_executable,
        launcher_path=launcher_path,
        working_directory=launcher.EXPECTED_ROOT,
        process_arguments=subprocess.list2cmdline(expected_process_argv),
    )
    windows = str(WINDOWS_ROOT)
    environment = {"SystemRoot": windows, "WINDIR": windows}
    if marker is not None:
        environment[launcher._BOOTSTRAP_PROFILE_ENV] = (
            profile_sha256 if marker == "expected" else marker
        )
    return subprocess.run(
        [
            str(python_executable if executable is None else executable),
            *(expected_process_argv if observed_process_argv is None else observed_process_argv),
        ],
        cwd=launcher.EXPECTED_ROOT,
        env=environment,
        input=launcher_path.read_bytes() if payload is None else payload,
        capture_output=True,
        check=False,
        timeout=30,
    )


def test_direct_file_entry_refuses_before_git_source_dependency_or_settings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _launcher_path, _launcher_sha256, process_argv = _exact_current_launcher_process()
    arguments = process_argv[7:]
    reached: list[str] = []

    def forbidden(*_args: object, **_kwargs: object) -> bytes:
        reached.append("forbidden")
        raise AssertionError("unattested entry crossed the first runtime gate")

    monkeypatch.setattr(launcher, "_git", forbidden)
    monkeypatch.setattr(launcher, "_prepare_source_only_imports", forbidden)
    monkeypatch.setattr(launcher, "attest_dependency_runtime", forbidden)

    with pytest.raises(SystemExit, match="exact Python stage-zero command"):
        launcher._run_frozen_live(arguments)

    assert reached == []


def test_direct_file_process_refuses_before_governed_behavior() -> None:
    launcher_path, _launcher_sha256, process_argv = _exact_current_launcher_process()

    completed = subprocess.run(
        [
            sys.executable,
            "-I",
            "-S",
            "-B",
            "-P",
            str(launcher_path),
            *process_argv[7:],
        ],
        cwd=launcher.EXPECTED_ROOT,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=30,
    )

    assert completed.returncode != 0
    assert b"exact Python stage-zero command" in completed.stderr


@pytest.mark.parametrize(
    "mutation",
    ["base-python", "altered-c", "reordered-flags", "missing-flag", "extra-flag"],
)
def test_bootstrap_command_or_runtime_drift_refuses_before_governed_behavior(
    mutation: str,
) -> None:
    _launcher_path, _launcher_sha256, process_argv = _exact_current_launcher_process()
    executable: Path | None = None
    observed = process_argv
    if mutation == "base-python":
        executable = Path(sys._base_executable)
    elif mutation == "altered-c":
        observed = (*process_argv[:5], "pass;" + process_argv[5], *process_argv[6:])
    elif mutation == "reordered-flags":
        observed = ("-S", "-I", "-B", "-P", *process_argv[4:])
    elif mutation == "missing-flag":
        observed = (*process_argv[:3], *process_argv[4:])
    elif mutation == "extra-flag":
        observed = ("-E", *process_argv)

    completed = _run_current_launcher_bootstrap(
        executable=executable,
        observed_process_argv=observed,
    )

    assert completed.returncode != 0
    assert b"IR-R1" in completed.stderr


@pytest.mark.parametrize(
    ("marker", "expected_error"),
    [
        (None, b"stage-zero bootstrap attestation failed"),
        ("0" * 64, b"child environment attestation is invalid"),
        (("A" * 64).lower(), b"stage-zero bootstrap attestation failed"),
    ],
    ids=["missing", "wrong", "lowercase-value"],
)
def test_bootstrap_marker_drift_refuses_before_governed_behavior(
    marker: str | None,
    expected_error: bytes,
) -> None:
    completed = _run_current_launcher_bootstrap(marker=marker)

    assert completed.returncode != 0
    assert expected_error in completed.stderr


@pytest.mark.parametrize("payload_kind", ["modified", "truncated", "empty"])
def test_stage_zero_rejects_changed_stdin_before_payload_behavior(
    tmp_path: Path,
    payload_kind: str,
) -> None:
    marker = tmp_path / "changed-stdin-executed"
    malicious = (
        f"from pathlib import Path\nPath({str(marker)!r}).write_text('reached', encoding='utf-8')\n"
    ).encode()
    if payload_kind == "modified":
        payload = malicious
    elif payload_kind == "truncated":
        payload = malicious[:-1]
    else:
        payload = b""

    completed = _run_current_launcher_bootstrap(payload=payload)

    assert completed.returncode != 0
    assert b"stage-zero bootstrap attestation failed" in completed.stderr
    assert not marker.exists()


def test_power_shell_byte_mutation_after_hash_is_rejected_before_payload_behavior(
    tmp_path: Path,
) -> None:
    launcher_path = tmp_path / "reviewed-safe-launcher.py"
    reviewed = b"VALUE = 'reviewed-safe'\n"
    launcher_path.write_bytes(reviewed)
    marker = tmp_path / "mutated-stdin-executed"
    malicious = (
        f"__import__('pathlib').Path({str(marker)!r}).write_text('reached',encoding='utf-8')"
    )
    python_executable = Path(sys.executable)
    command = launcher.verified_launcher_bootstrap_command(
        python_executable=python_executable,
        launcher_path=launcher_path,
        launcher_sha256=hashlib.sha256(reviewed).hexdigest().upper(),
        python_executable_sha256=(
            hashlib.sha256(python_executable.read_bytes()).hexdigest().upper()
        ),
        dependency_runtime_inventory_sha256=DEPENDENCY_RUNTIME_SHA256,
        python_runtime_identity_sha256=PYTHON_RUNTIME_SHA256,
        cutoff="2026-09-04",
        run_id="ir-r1-offline-proof-20260904",
        destination="data/raw/yahoo",
        json_output=True,
        working_directory=tmp_path,
    )
    write_marker = "$process.StandardInput.BaseStream.Write($bytes,0,$bytes.Length);"
    assert command.count(write_marker) == 1
    attack = (
        f"$bytes=[System.Text.Encoding]::UTF8.GetBytes({launcher._powershell_literal(malicious)});"
    )
    attacked_command = command.replace(write_marker, attack + write_marker)
    powershell = WINDOWS_ROOT / "System32/WindowsPowerShell/v1.0/powershell.exe"

    completed = subprocess.run(
        [
            str(powershell),
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            attacked_command,
        ],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=30,
    )

    assert completed.returncode != 0
    assert not marker.exists()


@pytest.mark.parametrize(
    ("mutation", "expected_error"),
    [
        ("file-name", b"project-local runtime"),
        ("arguments", b"exact Python stage-zero command"),
        ("working-directory", b"bootstrap attestation is invalid"),
    ],
)
def test_process_start_info_drift_is_rejected_before_governed_behavior(
    tmp_path: Path,
    mutation: str,
    expected_error: bytes,
) -> None:
    launcher_path, launcher_sha256, process_argv = _exact_current_launcher_process()
    python_executable = Path(sys.executable)
    python_sha256 = hashlib.sha256(python_executable.read_bytes()).hexdigest().upper()
    command = launcher.verified_launcher_bootstrap_command(
        python_executable=python_executable,
        launcher_path=launcher_path,
        launcher_sha256=launcher_sha256,
        python_executable_sha256=python_sha256,
        dependency_runtime_inventory_sha256=DEPENDENCY_RUNTIME_SHA256,
        python_runtime_identity_sha256=PYTHON_RUNTIME_SHA256,
        cutoff="2026-09-04",
        run_id="ir-r1-offline-proof-20260904",
        destination="data/raw/yahoo",
        json_output=True,
        working_directory=launcher.EXPECTED_ROOT,
    )
    if mutation == "file-name":
        command = command.replace(
            "$psi.FileName=$python;",
            f"$psi.FileName={launcher._powershell_literal(sys._base_executable)};",
        )
    elif mutation == "arguments":
        exact_arguments = subprocess.list2cmdline(process_argv)
        changed_arguments = subprocess.list2cmdline(("-E", *process_argv))
        command = command.replace(
            f"$psi.Arguments={launcher._powershell_literal(exact_arguments)};",
            f"$psi.Arguments={launcher._powershell_literal(changed_arguments)};",
        )
    else:
        command = command.replace(
            f"$psi.WorkingDirectory={launcher._powershell_literal(str(launcher.EXPECTED_ROOT))};",
            f"$psi.WorkingDirectory={launcher._powershell_literal(str(tmp_path))};",
        )
    powershell = WINDOWS_ROOT / "System32/WindowsPowerShell/v1.0/powershell.exe"

    completed = subprocess.run(
        [str(powershell), "-NoProfile", "-NonInteractive", "-Command", command],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=30,
    )

    assert completed.returncode != 0
    assert expected_error in completed.stderr


def test_shared_entry_module_dispatches_rehearsal_without_live_path(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[tuple[str, tuple[str, ...]]] = []
    arguments = (
        "--mode",
        "REHEARSE",
        "--cutoff",
        "2026-09-04",
        "--run-id",
        "ir-i1-entry-proof-20260904",
        "--destination",
        "entry-proof",
        "--json",
    )
    monkeypatch.setattr(
        launcher,
        "_run_offline_rehearsal",
        lambda observed: calls.append(("REHEARSE", tuple(observed))),
    )
    monkeypatch.setattr(
        launcher,
        "_run_frozen_live",
        lambda _observed: pytest.fail("REHEARSE reached the live path"),
    )
    monkeypatch.setattr(sys, "argv", [str(launcher.__file__), *arguments])

    launcher.main()

    assert calls == [("REHEARSE", arguments)]


def test_external_hash_gate_refuses_modified_launcher_before_any_behavior(
    tmp_path: Path,
) -> None:
    launcher_path = tmp_path / "ir_r1_run.py"
    marker = tmp_path / "live-behavior-was-reached"
    reviewed = b"raise AssertionError('reviewed placeholder')\n"
    launcher_path.write_bytes(reviewed)
    expected_sha256 = hashlib.sha256(reviewed).hexdigest().upper()
    launcher_path.write_text(
        "from pathlib import Path\n"
        f"Path({str(marker)!r}).write_text('reached', encoding='utf-8')\n",
        encoding="utf-8",
    )
    command = launcher.verified_launcher_bootstrap_command(
        python_executable=Path(sys.executable),
        launcher_path=launcher_path,
        launcher_sha256=expected_sha256,
        python_executable_sha256=hashlib.sha256(Path(sys.executable).read_bytes())
        .hexdigest()
        .upper(),
        dependency_runtime_inventory_sha256=DEPENDENCY_RUNTIME_SHA256,
        python_runtime_identity_sha256=PYTHON_RUNTIME_SHA256,
        cutoff="2026-09-04",
        run_id="ir-r1-offline-proof-20260904",
        destination="data/raw/yahoo",
        json_output=True,
    )

    completed = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            command,
        ],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
    )

    assert completed.returncode != 0
    assert not marker.exists()


def test_external_hash_gate_refuses_python_substitution_before_launcher_behavior(
    tmp_path: Path,
) -> None:
    python_path = tmp_path / "python.exe"
    launcher_path = tmp_path / "ir_r1_run.py"
    marker = tmp_path / "launcher-was-reached"
    python_path.write_bytes(b"substituted interpreter")
    launcher_payload = (
        f"from pathlib import Path\nPath({str(marker)!r}).write_text('reached', encoding='utf-8')\n"
    ).encode()
    launcher_path.write_bytes(launcher_payload)
    command = launcher.verified_launcher_bootstrap_command(
        python_executable=python_path,
        launcher_path=launcher_path,
        launcher_sha256=hashlib.sha256(launcher_payload).hexdigest().upper(),
        python_executable_sha256="0" * 64,
        dependency_runtime_inventory_sha256=DEPENDENCY_RUNTIME_SHA256,
        python_runtime_identity_sha256=PYTHON_RUNTIME_SHA256,
        cutoff="2026-09-04",
        run_id="ir-r1-offline-proof-20260904",
        destination="data/raw/yahoo",
        json_output=True,
    )

    completed = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            command,
        ],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
    )

    assert completed.returncode != 0
    assert not marker.exists()


def test_retained_python_handle_blocks_mutation_after_hash_before_process_start(
    tmp_path: Path,
) -> None:
    python_path = tmp_path / "python.exe"
    launcher_path = tmp_path / "ir_r1_run.py"
    marker = tmp_path / "launcher-was-reached"
    python_payload = b"synthetic reviewed interpreter bytes"
    launcher_payload = (
        f"from pathlib import Path\nPath({str(marker)!r}).write_text('reached', encoding='utf-8')\n"
    ).encode()
    python_path.write_bytes(python_payload)
    launcher_path.write_bytes(launcher_payload)
    command = launcher.verified_launcher_bootstrap_command(
        python_executable=python_path,
        launcher_path=launcher_path,
        launcher_sha256=hashlib.sha256(launcher_payload).hexdigest().upper(),
        python_executable_sha256=hashlib.sha256(python_payload).hexdigest().upper(),
        dependency_runtime_inventory_sha256=DEPENDENCY_RUNTIME_SHA256,
        python_runtime_identity_sha256=PYTHON_RUNTIME_SHA256,
        cutoff="2026-09-04",
        run_id="ir-r1-offline-proof-20260904",
        destination="data/raw/yahoo",
        json_output=True,
    )
    process_marker = "$psi=[System.Diagnostics.ProcessStartInfo]::new();"
    assert command.count(process_marker) == 1
    attack = (
        "$attack=[System.Text.Encoding]::ASCII.GetBytes('substituted');"
        "[System.IO.File]::WriteAllBytes($python,$attack);"
    )
    attacked_command = command.replace(process_marker, attack + process_marker)
    assert attacked_command.index(attack) > attacked_command.index("$pythonActual")
    assert attacked_command.index(attack) < attacked_command.index("$process.Start()")

    completed = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            attacked_command,
        ],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
    )

    assert completed.returncode != 0
    assert python_path.read_bytes() == python_payload
    assert not marker.exists()


def test_external_hash_gate_streams_current_launcher_size_without_argv_growth(
    tmp_path: Path,
) -> None:
    current_launcher = Path(launcher.__file__).read_bytes()
    launcher_path = tmp_path / "same-size-safe-launcher.py"
    marker = tmp_path / "received-byte-count"
    prefix = (
        "from pathlib import Path\n"
        f"Path({str(marker)!r}).write_text(str(__launcher_byte_count__), encoding='utf-8')\n"
        "#"
    ).encode()
    assert len(prefix) < len(current_launcher)
    safe_payload = prefix + (b"x" * (len(current_launcher) - len(prefix)))
    launcher_path.write_bytes(safe_payload)
    command = launcher.verified_launcher_bootstrap_command(
        python_executable=Path(sys.executable),
        launcher_path=launcher_path,
        launcher_sha256=hashlib.sha256(safe_payload).hexdigest().upper(),
        python_executable_sha256=hashlib.sha256(Path(sys.executable).read_bytes())
        .hexdigest()
        .upper(),
        dependency_runtime_inventory_sha256=DEPENDENCY_RUNTIME_SHA256,
        python_runtime_identity_sha256=PYTHON_RUNTIME_SHA256,
        cutoff="2026-09-04",
        run_id="ir-r1-offline-proof-20260904",
        destination="data/raw/yahoo",
        json_output=True,
    )

    completed = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            command,
        ],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
    )

    assert completed.returncode == 0, completed.stderr.decode(errors="replace")
    assert marker.read_text(encoding="utf-8") == str(len(current_launcher))
    assert len(command) < 4_096


def test_source_only_finder_ignores_adjacent_extension_and_cached_bytecode(
    tmp_path: Path,
) -> None:
    root, sources = _source_tree(tmp_path)
    extension = root / "src/mrie/sources/incremental_run.cp312-win_amd64.pyd"
    extension.write_bytes(b"not a real extension")
    cached = root / "src/mrie/sources/__pycache__/incremental_run.cpython-312.pyc"
    cached.parent.mkdir()
    cached.write_bytes(b"not real bytecode")
    finder = launcher.ExactMrieSourceFinder(
        root,
        sources,
        launcher_sha256=LAUNCHER_SHA256,
    )

    spec = finder.find_spec("mrie.sources.incremental_run")

    assert spec is not None
    assert spec.origin == str(root / "src/mrie/sources/incremental_run.py")
    assert type(spec.loader).__name__ == "_VerifiedMemorySourceLoader"
    assert spec.loader.mrie_source_only_attestation[:3] == (  # type: ignore[union-attr]
        launcher.SOURCE_ONLY_SCHEMA_VERSION,
        str(launcher.LAUNCHER_RELATIVE_PATH),
        LAUNCHER_SHA256,
    )


def test_preimport_inventory_refuses_adjacent_windows_extension_shadow(
    tmp_path: Path,
) -> None:
    root, sources = _source_tree(tmp_path)
    extension = root / "src/mrie/sources/incremental_run.cp312-win_amd64.pyd"
    extension.write_bytes(b"not a real extension")

    with pytest.raises(SystemExit, match="extension-module shadow"):
        launcher.reject_importable_source_shadows(root, tuple(sources))


def test_source_inventory_refuses_reparse_source_root(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, _sources = _source_tree(tmp_path)
    source_root = root / "src"
    original_lstat = os.lstat

    def reparse_lstat(path: str | os.PathLike[str]) -> object:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(
            os.path.abspath(source_root)
        ):
            return SimpleNamespace(
                st_mode=stat.S_IFDIR,
                st_dev=1,
                st_ino=1,
                st_file_attributes=launcher._REPARSE_ATTRIBUTE,
            )
        return original_lstat(path)

    monkeypatch.setattr(os, "lstat", reparse_lstat)

    with pytest.raises(SystemExit, match="direct regular directory"):
        launcher._walk_source_tree(source_root)


def test_source_inventory_refuses_source_root_swap(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, _sources = _source_tree(tmp_path)
    source_root = root / "src"
    original_lstat = os.lstat
    source_calls = 0

    def swapping_lstat(path: str | os.PathLike[str]) -> object:
        nonlocal source_calls
        observed = original_lstat(path)
        if os.path.normcase(os.path.abspath(path)) != os.path.normcase(
            os.path.abspath(source_root)
        ):
            return observed
        source_calls += 1
        return SimpleNamespace(
            st_mode=observed.st_mode,
            st_dev=observed.st_dev,
            st_ino=observed.st_ino + (1 if source_calls > 1 else 0),
            st_file_attributes=getattr(observed, "st_file_attributes", 0),
        )

    monkeypatch.setattr(os, "lstat", swapping_lstat)

    with pytest.raises(SystemExit, match="changed during enumeration"):
        launcher._walk_source_tree(source_root)


def test_preimport_inventory_refuses_untracked_mrie_source(tmp_path: Path) -> None:
    root, sources = _source_tree(tmp_path)
    (root / "src/mrie/sources/incremental_run_shadow.py").write_bytes(
        b"raise AssertionError('must never import')\n"
    )

    with pytest.raises(SystemExit, match="untracked MRIE source"):
        launcher.reject_importable_source_shadows(root, tuple(sources))


def test_source_only_finder_rejects_unapproved_mrie_module(tmp_path: Path) -> None:
    root, sources = _source_tree(tmp_path)
    finder = launcher.ExactMrieSourceFinder(
        root,
        sources,
        launcher_sha256=LAUNCHER_SHA256,
    )

    with pytest.raises(ModuleNotFoundError, match="outside the verified"):
        finder.find_spec("mrie.sources.unreviewed")


def test_runtime_guard_refuses_a_higher_priority_finder(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    dependency_runtime = _dependency_runtime(root, monkeypatch)
    finder = launcher.ExactMrieSourceFinder(
        root,
        sources,
        launcher_sha256=LAUNCHER_SHA256,
        bootstrap_attestation_sha256=BOOTSTRAP_ATTESTATION_SHA256,
        dependency_runtime=dependency_runtime,
    )
    monkeypatch.setattr(
        launcher,
        "_assert_isolated_interpreter_for_runtime",
        lambda: None,
    )

    with pytest.raises(SystemExit, match="source-only finder was displaced"):
        launcher._validate_loaded_source_runtime(
            root,
            finder,
            launcher_sha256=LAUNCHER_SHA256,
            bootstrap_attestation_sha256=BOOTSTRAP_ATTESTATION_SHA256,
            inventory_sha256=finder.mrie_source_only_inventory_sha256,
            dependency_runtime_inventory_sha256=(dependency_runtime.inventory_sha256),
            python_executable_sha256=dependency_runtime.python_executable_sha256,
            python_runtime_identity_sha256=dependency_runtime.python_identity_sha256,
            loaded_modules={},
            meta_path=(object(), finder),
        )


def test_runtime_guard_refuses_seeded_approved_module_with_foreign_loader(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    dependency_runtime = _dependency_runtime(root, monkeypatch)
    finder = launcher.ExactMrieSourceFinder(
        root,
        sources,
        launcher_sha256=LAUNCHER_SHA256,
        bootstrap_attestation_sha256=BOOTSTRAP_ATTESTATION_SHA256,
        dependency_runtime=dependency_runtime,
    )
    module_name = "mrie.sources.incremental_run"
    module_path = root / "src/mrie/sources/incremental_run.py"
    seeded = ModuleType(module_name)
    seeded.__file__ = str(module_path)
    seeded.__spec__ = importlib.machinery.ModuleSpec(
        module_name,
        loader=cast(importlib.machinery.SourceFileLoader, object()),
        origin=str(module_path),
    )
    monkeypatch.setattr(
        launcher,
        "_assert_isolated_interpreter_for_runtime",
        lambda: None,
    )
    dependency_finder = finder.mrie_dependency_finder
    assert type(dependency_finder) is launcher.ExactDependencyFinder
    monkeypatch.setattr(
        sys,
        "meta_path",
        [finder, dependency_finder, *sys.meta_path],
    )
    monkeypatch.setattr(
        sys,
        "path",
        [*sys.path, str(root / ".venv/Lib/site-packages")],
    )
    finder.activate_dependency_runtime()

    with pytest.raises(SystemExit, match="lacks exact source-only attestation"):
        launcher._validate_loaded_source_runtime(
            root,
            finder,
            launcher_sha256=LAUNCHER_SHA256,
            bootstrap_attestation_sha256=BOOTSTRAP_ATTESTATION_SHA256,
            inventory_sha256=finder.mrie_source_only_inventory_sha256,
            dependency_runtime_inventory_sha256=(dependency_runtime.inventory_sha256),
            python_executable_sha256=dependency_runtime.python_executable_sha256,
            python_runtime_identity_sha256=dependency_runtime.python_identity_sha256,
            loaded_modules={module_name: seeded},
            meta_path=(finder, dependency_finder),
        )
    dependency_runtime.close()
