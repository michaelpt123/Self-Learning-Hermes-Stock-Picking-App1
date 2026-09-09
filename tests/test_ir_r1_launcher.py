"""Offline root-of-trust tests for the future isolated IR-R1 launcher."""

from __future__ import annotations

import hashlib
import importlib.machinery
import importlib.util
import json
import os
import shutil
import stat
import subprocess
import sys
import time
from collections.abc import Callable, Iterator
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from types import MappingProxyType, ModuleType, SimpleNamespace
from typing import Any, cast

import pytest

from mrie.errors import SourceAccessNotAuthorizedError
from mrie.paths import safe_read_bytes
from mrie.settings import load_settings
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
BASE_PYTHON_EXECUTABLE = cast(str, vars(sys)["_base_executable"])
WINDOWS_ROOT = Path(os.environ.get("SYSTEMROOT") or r"C:\Windows")
CURRENT_PHASE_IR_R1_BYTES = (
    b"# MRIE Current Phase\n\n"
    b"**Active checkpoint:** `IR-R1 \xe2\x80\x94 Governed Incremental Refresh Live Retrieval`.\n"
)
IR_R1_FREEZE_RELATIVE_PATH = Path("docs/manifests/ir_r1_live_retrieval_freeze.json")


def _reject_duplicate_json_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    document: dict[str, object] = {}
    for key, value in pairs:
        if key in document:
            raise ValueError(f"duplicate JSON key: {key}")
        document[key] = value
    return document


def _ir_r1_freeze_document() -> tuple[bytes, dict[str, Any]]:
    freeze_path = launcher.EXPECTED_ROOT / IR_R1_FREEZE_RELATIVE_PATH
    if not freeze_path.is_file():
        pytest.skip("IR-R1 incident containment has no active freeze candidate")
    payload = safe_read_bytes(
        freeze_path,
        launcher.EXPECTED_ROOT,
    )
    document = json.loads(
        payload.decode("utf-8", errors="strict"),
        object_pairs_hook=_reject_duplicate_json_keys,
    )
    assert isinstance(document, dict)
    return payload, cast(dict[str, Any], document)


@pytest.fixture(autouse=True)
def _remove_only_new_project_diagnostic_namespaces() -> Iterator[None]:
    """Keep offline subprocess tests from consuming the three live diagnostic slots."""
    root = launcher.EXPECTED_ROOT / Path(launcher._DIAGNOSTIC_ROOT_RELATIVE_PATH)
    before = set(root.iterdir()) if root.is_dir() else set()
    yield
    after = set(root.iterdir()) if root.is_dir() else set()
    for candidate in after - before:
        if (
            candidate.parent == root
            and len(candidate.name) == 64
            and all(character in launcher._SHA256_HEX for character in candidate.name)
            and candidate.is_dir()
            and not candidate.is_symlink()
        ):
            shutil.rmtree(candidate)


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


def _controller_probe_command(
    tmp_path: Path,
    *,
    launcher_payload: bytes,
    controller_path: Path | None = None,
    python_executable: Path | None = None,
    python_executable_sha256: str | None = None,
) -> tuple[str, Path, Path]:
    (tmp_path / "reports").mkdir(exist_ok=True)
    launcher_path = tmp_path / "controller-probe.py"
    launcher_path.write_bytes(launcher_payload)
    effective_python = Path(sys.executable) if python_executable is None else python_executable
    effective_python_sha256 = (
        hashlib.sha256(effective_python.read_bytes()).hexdigest().upper()
        if python_executable_sha256 is None
        else python_executable_sha256
    )
    effective_controller = (
        launcher.EXPECTED_ROOT / Path(launcher.CONTROLLER_RELATIVE_PATH)
        if controller_path is None
        else controller_path
    )
    controller_sha256 = hashlib.sha256(effective_controller.read_bytes()).hexdigest().upper()
    launcher_sha256 = hashlib.sha256(launcher_payload).hexdigest().upper()
    cutoff = "2026-09-04"
    run_id = "ir-r1-controller-probe-20260904"
    destination = "data/raw/yahoo"
    command = launcher.verified_launcher_bootstrap_command(
        python_executable=effective_python,
        launcher_path=launcher_path,
        launcher_sha256=launcher_sha256,
        python_executable_sha256=effective_python_sha256,
        dependency_runtime_inventory_sha256=DEPENDENCY_RUNTIME_SHA256,
        python_runtime_identity_sha256=PYTHON_RUNTIME_SHA256,
        cutoff=cutoff,
        run_id=run_id,
        destination=destination,
        json_output=True,
        working_directory=tmp_path,
        controller_path=effective_controller,
    )
    token = launcher._diagnostic_token(
        controller_sha256=controller_sha256,
        launcher_sha256=launcher_sha256,
        python_executable_sha256=effective_python_sha256,
        dependency_runtime_inventory_sha256=DEPENDENCY_RUNTIME_SHA256,
        python_runtime_identity_sha256=PYTHON_RUNTIME_SHA256,
        cutoff=cutoff,
        run_id=run_id,
        destination=destination,
        json_output=True,
    )
    diagnostic_directory = tmp_path / Path(launcher._DIAGNOSTIC_ROOT_RELATIVE_PATH) / token
    return command, diagnostic_directory, launcher_path


def _run_windows_power_shell(command: str) -> subprocess.CompletedProcess[bytes]:
    powershell = WINDOWS_ROOT / "System32/WindowsPowerShell/v1.0/powershell.exe"
    return subprocess.run(
        [str(powershell), "-NoProfile", "-NonInteractive", "-Command", command],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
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
        ".venv/Lib/site-packages/curl_cffi/_wrapper.pyd": b"verified-curl-wrapper-bytes",
        ".venv/Lib/site-packages/_cffi_backend.cp312-win_amd64.pyd": (
            b"verified-cffi-backend-bytes"
        ),
    }
    for relative, payload in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
    monkeypatch.setattr(sys, "executable", str(root / ".venv/Scripts/python.exe"))
    return launcher.attest_dependency_runtime(root)


def _activated_dependency_finder(
    root: Path,
    sources: dict[str, bytes],
    dependency_runtime: launcher.DependencyRuntimeAttestation,
    monkeypatch: pytest.MonkeyPatch,
) -> tuple[launcher.ExactMrieSourceFinder, launcher.ExactDependencyFinder]:
    source_finder = launcher.ExactMrieSourceFinder(
        root,
        sources,
        launcher_sha256=LAUNCHER_SHA256,
        bootstrap_attestation_sha256=BOOTSTRAP_ATTESTATION_SHA256,
        dependency_runtime=dependency_runtime,
    )
    dependency_finder = source_finder.mrie_dependency_finder
    assert type(dependency_finder) is launcher.ExactDependencyFinder
    monkeypatch.setattr(sys, "meta_path", [source_finder, dependency_finder, *sys.meta_path])
    monkeypatch.setattr(
        sys,
        "path",
        [*sys.path, str(root / ".venv/Lib/site-packages")],
    )
    source_finder.activate_dependency_runtime()
    return source_finder, dependency_finder


def _load_synthetic_native_parent(
    root: Path,
    dependency_finder: launcher.ExactDependencyFinder,
    monkeypatch: pytest.MonkeyPatch,
    *,
    parent_name: str = "example.native",
    child_names: tuple[str, ...] = ("child_a", "child_b"),
    child_factory: Callable[[str, Path], object] | None = None,
    module_key_factory: Callable[[str], str] | None = None,
    after_children: Callable[[ModuleType], None] | None = None,
    fail_after_children: bool = False,
    origin_relative_path: str = ".venv/Lib/site-packages/example/native.pyd",
    created_parent_name: str | None = None,
) -> tuple[ModuleType, dict[str, object]]:
    origin = root / origin_relative_path
    delegate = importlib.machinery.ExtensionFileLoader(parent_name, str(origin))
    children: dict[str, object] = {}

    def create_module(
        _delegate: importlib.machinery.ExtensionFileLoader,
        _spec: importlib.machinery.ModuleSpec,
    ) -> ModuleType | None:
        return ModuleType(created_parent_name) if created_parent_name is not None else None

    def exec_module(
        _delegate: importlib.machinery.ExtensionFileLoader,
        parent: ModuleType,
    ) -> None:
        for child_name in child_names:
            fullname = f"{parent_name}.{child_name}"
            if child_factory is None:
                child = ModuleType(fullname)
                child.__file__ = str(origin)
                child.__spec__ = None
                child.__loader__ = None
                child.__package__ = None
            else:
                child = child_factory(fullname, origin)
            children[fullname] = child
            module_key = module_key_factory(fullname) if module_key_factory else fullname
            monkeypatch.setitem(sys.modules, module_key, child)
            setattr(parent, child_name.rsplit(".", 1)[-1], child)
        if after_children is not None:
            after_children(parent)
        if fail_after_children:
            raise RuntimeError("synthetic extension initialization failure")
        completed_seal = dependency_finder._capture_import_machinery_seal()
        completed_cache = dependency_finder._capture_path_importer_cache_baseline(completed_seal)
        dependency_finder._import_machinery_seal = completed_seal
        dependency_finder._import_machinery_seal_identity = completed_seal
        dependency_finder._path_importer_cache_baseline = completed_cache
        dependency_finder._path_importer_cache_baseline_identity = completed_cache

    monkeypatch.setattr(importlib.machinery.ExtensionFileLoader, "create_module", create_module)
    monkeypatch.setattr(importlib.machinery.ExtensionFileLoader, "exec_module", exec_module)
    synthetic_seal = dependency_finder._capture_import_machinery_seal()
    synthetic_cache = dependency_finder._capture_path_importer_cache_baseline(synthetic_seal)
    dependency_finder._import_machinery_seal = synthetic_seal
    dependency_finder._import_machinery_seal_identity = synthetic_seal
    dependency_finder._path_importer_cache_baseline = synthetic_cache
    dependency_finder._path_importer_cache_baseline_identity = synthetic_cache
    wrapper = launcher._VerifiedDependencyLoader(
        parent_name,
        origin,
        delegate,
        dependency_finder._guard,
        dependency_finder._register_extension_pseudo_modules,
    )
    spec = importlib.machinery.ModuleSpec(parent_name, wrapper, origin=str(origin))
    spec.has_location = True
    parent = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, parent_name, parent)
    wrapper.exec_module(parent)
    return parent, children


def _load_synthetic_cffi_lib(
    root: Path,
    dependency_finder: launcher.ExactDependencyFinder,
    monkeypatch: pytest.MonkeyPatch,
) -> tuple[ModuleType, object, type, ModuleType]:
    lib_type = type("Lib", (object,), {"__module__": "_cffi_backend"})

    def bind_lib_type(provider: ModuleType) -> None:
        provider.Lib = lib_type

    provider, _provider_children = _load_synthetic_native_parent(
        root,
        dependency_finder,
        monkeypatch,
        parent_name="_cffi_backend",
        child_names=(),
        after_children=bind_lib_type,
        origin_relative_path=".venv/Lib/site-packages/_cffi_backend.cp312-win_amd64.pyd",
    )
    value = lib_type()
    value.__name__ = "curl_cffi._wrapper.lib"
    value.__spec__ = None
    value.__loader__ = None

    def create_lib(_fullname: str, _origin: Path) -> object:
        return value

    parent, _children = _load_synthetic_native_parent(
        root,
        dependency_finder,
        monkeypatch,
        parent_name="curl_cffi._wrapper",
        child_names=("lib",),
        child_factory=create_lib,
        origin_relative_path=".venv/Lib/site-packages/curl_cffi/_wrapper.pyd",
    )
    return parent, value, lib_type, provider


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


def test_ir_r1_live_retrieval_freeze_is_canonical_and_non_authorizing() -> None:
    payload, document = _ir_r1_freeze_document()

    assert payload[:1] == b"{"
    assert payload[-1:] == b"}"
    assert not payload.startswith(b"\xef\xbb\xbf")
    assert b"\r" not in payload
    assert b"\n" not in payload
    assert payload == json.dumps(
        document,
        allow_nan=False,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    assert set(document) == {
        "accepted_design",
        "accepted_ir_i1",
        "accepted_post_incident_correction",
        "authority_boundary",
        "checkpoint_id",
        "derived_identities",
        "diagnostics_contract",
        "evidence_ledger_contract",
        "execution_scope",
        "execution_scope_sha256",
        "explicit_prohibitions",
        "future_record_contract",
        "input_identities",
        "identity_separation",
        "limit_interpretation",
        "offline_verification_contract",
        "prepared_at",
        "record_type",
        "runtime_identity",
        "runtime_trust_boundary",
        "schema_version",
        "status",
    }
    assert document["schema_version"] == "mrie.ir_r1_live_retrieval_freeze.v2"
    assert document["checkpoint_id"] == "IR-R1"
    assert document["record_type"] == "NON_AUTHORIZING_OFFLINE_FREEZE"
    assert document["status"] == "PREPARED_FOR_INDEPENDENT_REVIEW"
    assert cast(str, document["prepared_at"]).endswith("Z")
    datetime.fromisoformat(cast(str, document["prepared_at"]).replace("Z", "+00:00"))

    authority = cast(dict[str, Any], document["authority_boundary"])
    assert set(authority) == {
        "armed",
        "authority_consumed",
        "executed",
        "http_egress_authorized",
        "live_retrieval_authorized",
        "records_present_at_freeze",
        "scope",
        "source_contact_authorized",
    }
    for field in (
        "armed",
        "authority_consumed",
        "executed",
        "http_egress_authorized",
        "live_retrieval_authorized",
        "source_contact_authorized",
    ):
        assert authority[field] is False
    assert authority["scope"] == (
        "OFFLINE_FREEZE_PREPARATION_VERIFICATION_AND_INDEPENDENT_REVIEW_ONLY"
    )
    records_at_freeze = cast(dict[str, Any], authority["records_present_at_freeze"])
    assert records_at_freeze == {
        "independent_review": False,
        "runtime_authority": False,
        "user_authorization": False,
    }

    forbidden_keys = {
        "implementation_commit",
        "implementation_surface_sha256",
        "freeze_sha256",
        "freeze_byte_count",
        "authorization_record_sha256",
        "independent_review_record_sha256",
        "authorized_at",
        "reviewed_at",
        "decision",
        "state",
    }

    def all_keys(value: object) -> set[str]:
        if isinstance(value, dict):
            return {
                *(str(key) for key in value),
                *(key for item in value.values() for key in all_keys(item)),
            }
        if isinstance(value, list):
            return {key for item in value for key in all_keys(item)}
        return set()

    assert forbidden_keys.isdisjoint(all_keys(document))
    assert IR_R1_FREEZE_RELATIVE_PATH.as_posix() not in (
        incremental_run_module._IR_R1_MUTABLE_GOVERNANCE_PATHS
    )
    assert not (
        launcher.EXPECTED_ROOT / incremental_run_module.IR_R1_AUTHORITY_RELATIVE_PATH
    ).exists()
    assert not (
        launcher.EXPECTED_ROOT / incremental_run_module.IR_R1_USER_AUTHORIZATION_RELATIVE_PATH
    ).exists()


def test_ir_r1_live_retrieval_freeze_has_exact_nested_contracts() -> None:
    _payload, document = _ir_r1_freeze_document()

    expected_keys: dict[tuple[str, ...], set[str]] = {
        ("accepted_design",): {"acceptance_record", "commit", "document"},
        ("accepted_design", "acceptance_record"): {"byte_count", "path", "sha256"},
        ("accepted_design", "document"): {"byte_count", "path", "sha256"},
        ("accepted_ir_i1",): {
            "acceptance_record",
            "accepted_candidate_commit",
            "approval_evidence_commit",
            "evidence_commit",
            "independent_review_record",
        },
        ("accepted_ir_i1", "acceptance_record"): {"byte_count", "path", "sha256"},
        ("accepted_ir_i1", "independent_review_record"): {
            "byte_count",
            "path",
            "sha256",
        },
        ("accepted_post_incident_correction",): {
            "acceptance_record",
            "approval_evidence_commit",
            "correction_commit",
            "correction_tree",
            "incident_record",
            "outcome_record",
            "residual_boundary",
        },
        ("accepted_post_incident_correction", "acceptance_record"): {
            "byte_count",
            "path",
            "sha256",
        },
        ("accepted_post_incident_correction", "incident_record"): {
            "byte_count",
            "path",
            "sha256",
        },
        ("accepted_post_incident_correction", "outcome_record"): {
            "byte_count",
            "path",
            "sha256",
        },
        ("derived_identities",): {
            "command_character_count",
            "command_identity_utf8_sha256",
            "command_utf16_code_unit_count",
            "diagnostic_token",
            "expected_child_observation_count",
            "extension_session_count",
            "json_output",
            "parent_session_count",
            "plan_manifest_id",
            "source_manifest_id_template",
            "source_manifest_statuses",
        },
        ("diagnostics_contract",): {
            "authoritative_contact_evidence",
            "best_effort_after_required_reservation",
            "child_output_capture",
            "contact_evidence_value",
            "create_once",
            "failure_detail_maximum_characters",
            "failure_detail_policy",
            "field_names",
            "maximum_files_per_token",
            "record_maximum_bytes",
            "root_relative_path",
            "schema_version",
            "slot_count_per_writer",
            "token_schema_version",
            "writers",
        },
        ("evidence_ledger_contract",): {
            "adapter_attempt_ceiling_per_symbol",
            "adapter_attempt_ceiling_total",
            "adapter_outcome_schema_version",
            "adapter_outcomes",
            "adapter_reservation_schema_version",
            "aggregate_rule",
            "authority_consumption_rule",
            "base_path",
            "canonical_json_required",
            "create_once",
            "egress_disposition_schema_version",
            "egress_dispositions",
            "egress_reservation_schema_version",
            "http_egress_ceiling_total",
            "ledger_family_schema_version",
            "one_egress_per_adapter_attempt",
            "path_patterns",
            "reservation_before_client_invocation",
            "reservation_before_transport",
            "summary_path",
            "summary_schema_version",
        },
        ("evidence_ledger_contract", "path_patterns"): {
            "adapter_outcomes",
            "adapter_reservations",
            "egress_dispositions",
            "egress_reservations",
        },
        ("future_record_contract",): {
            "clean_committed_main_worktree_required",
            "current_phase_bytes_must_remain_exact",
            "freeze_in_implementation_surface",
            "independent_review",
            "reviewed_implementation_must_be_strict_ancestor",
            "runtime_authority",
            "runtime_record_creation_requires_fresh_user_authorization",
            "single_reconciled_authorization_timestamp",
            "split_binding_model",
            "user_authorization",
        },
        ("future_record_contract", "independent_review"): {
            "path",
            "schema_version",
            "status_at_freeze",
        },
        ("future_record_contract", "runtime_authority"): {
            "path",
            "schema_version",
            "status_at_freeze",
        },
        ("future_record_contract", "user_authorization"): {
            "path",
            "schema_version",
            "status_at_freeze",
        },
        ("input_identities",): {
            "base_configuration",
            "controller",
            "current_phase",
            "dependency_lock",
            "launcher",
            "pyproject",
            "runtime_trust_boundary_document",
            "source_mapping",
            "source_mapping_document",
        },
        ("identity_separation",): {
            "authority_or_review_inheritance_permitted",
            "invalidated_draft_freeze_sha256",
            "invalidated_draft_run_id",
            "rejected_replacement_commit",
            "retired_original_commit",
            "retired_original_scope_sha256",
        },
        ("limit_interpretation",): {
            "aggregate_response_byte_counter_implemented",
            "cookie_or_crumb_bootstrap_enabled",
            "derived_maximum_retained_decompressed_response_prefix_bytes_total",
            "library_internal_retry_enabled",
            "max_response_bytes_scope",
            "redirect_following_enabled",
            "request_timeout_is_whole_run_deadline",
            "request_timeout_seconds",
            "whole_run_wall_clock_deadline_seconds",
        },
        ("offline_verification_contract",): {
            "complete_gate",
            "fixture_rehearsal",
            "fresh_independent_review",
            "runtime_identity_must_reconcile_after_verification",
        },
        ("offline_verification_contract", "complete_gate"): {
            "command",
            "live_destination_access",
            "network_access",
            "required_result",
        },
        ("offline_verification_contract", "fixture_rehearsal"): {
            "command",
            "expected_adapter_attempt_count",
            "expected_authority_consumed",
            "expected_contact_possible_count",
            "expected_contacted_count",
            "expected_egress_reservation_count",
            "expected_instrument_count",
            "expected_inventory_status",
            "expected_no_contact_count",
            "expected_session_count_per_symbol",
            "expected_total_record_count",
            "live_destination_access",
            "network_access",
        },
        ("offline_verification_contract", "fresh_independent_review"): {
            "record_path",
            "required",
            "required_decision",
            "required_severity_counts",
        },
        (
            "offline_verification_contract",
            "fresh_independent_review",
            "required_severity_counts",
        ): {"P1", "P2", "P3"},
        ("runtime_identity",): {
            "canonical_report_byte_count",
            "canonical_report_sha256",
            "dependency_runtime_byte_total",
            "dependency_runtime_file_count",
            "dependency_runtime_inventory_sha256",
            "dependency_runtime_schema_version",
            "python_executable_byte_count",
            "python_executable_relative_path",
            "python_executable_sha256",
            "python_runtime_identity_sha256",
            "runtime_closure_entry_count",
            "runtime_closure_schema_version",
            "runtime_closure_sha256",
            "source_import_policy",
            "source_only_runtime_schema_version",
        },
        ("runtime_trust_boundary",): {
            "abrupt_termination_may_prevent_terminal_diagnostics",
            "arbitrary_unreviewed_native_calls_blocked",
            "atomic_namespace_guarantee",
            "atomic_snapshot_guarantee",
            "classification",
            "document_identity_key",
            "network_egress_control",
            "operating_system_egress_firewall_present",
            "project_local_venv_role",
            "recovery_evidence",
            "same_account_concurrent_mutation_assumption",
            "same_account_concurrent_mutation_protection",
            "trusted_host_components",
        },
    }

    for path, keys in expected_keys.items():
        value: object = document
        for component in path:
            assert isinstance(value, dict)
            value = value[component]
        assert isinstance(value, dict)
        assert set(value) == keys

    diagnostics = cast(dict[str, Any], document["diagnostics_contract"])
    assert diagnostics["field_names"] == [
        "schema_version",
        "writer",
        "diagnostic_token",
        "slot",
        "event",
        "stage",
        "status",
        "reason",
        "failure_detail",
        "child_exit_code",
        "contact_evidence",
    ]
    assert diagnostics["maximum_files_per_token"] == 30
    assert diagnostics["record_maximum_bytes"] == 2_048
    assert diagnostics["slot_count_per_writer"] == 3
    assert diagnostics["schema_version"] == "mrie.ir_r1_diagnostic.v2"
    assert diagnostics["failure_detail_maximum_characters"] == 768
    assert diagnostics["failure_detail_policy"] == (
        "VALIDATED_DEPENDENCY_MODULE_AND_PROJECT_RELATIVE_VENV_PATH_OR_"
        "DETAIL_REDACTED__TERMINAL_ONLY"
    )
    assert diagnostics["child_output_capture"] == "NONE"
    assert diagnostics["contact_evidence_value"] == "ATTEMPT_LEDGER_ONLY"
    writers = cast(dict[str, Any], diagnostics["writers"])
    assert writers == {
        "CONTROLLER": {"maximum_records_per_slot": 4, "maximum_records_total": 12},
        "LAUNCHER": {"maximum_records_per_slot": 4, "maximum_records_total": 12},
        "WRAPPER": {"maximum_records_per_slot": 2, "maximum_records_total": 6},
    }

    ledger = cast(dict[str, Any], document["evidence_ledger_contract"])
    assert ledger["adapter_attempt_ceiling_per_symbol"] == 3
    assert ledger["adapter_attempt_ceiling_total"] == 57
    assert ledger["http_egress_ceiling_total"] == 57
    assert ledger["adapter_outcomes"] == [
        "SUCCEEDED",
        "RETRYABLE_FAILURE",
        "TERMINAL_FAILURE",
        "LOCAL_PRE_EGRESS_FAILURE",
    ]
    assert ledger["egress_dispositions"] == ["CONTACTED", "NO_CONTACT", "CONTACT_POSSIBLE"]
    assert ledger["base_path"] == (
        "data/raw/yahoo/attempt-ledgers/ir-r1-vintage-20260908-postincident-01"
    )
    assert ledger["summary_path"] == (
        "data/raw/yahoo/attempt-ledgers/ir-r1-vintage-20260908-postincident-01/summary.json"
    )
    assert ledger["authority_consumption_rule"] == (
        "CONTACTED_OR_CONTACT_POSSIBLE_CONSUMES__DIAGNOSTICS_NEVER_CONSUME"
    )
    assert ledger["canonical_json_required"] is True
    assert ledger["create_once"] is True
    assert ledger["reservation_before_client_invocation"] is True
    assert ledger["reservation_before_transport"] is True
    assert ledger["one_egress_per_adapter_attempt"] is True

    limits = cast(dict[str, Any], document["limit_interpretation"])
    assert limits == {
        "aggregate_response_byte_counter_implemented": False,
        "cookie_or_crumb_bootstrap_enabled": False,
        "derived_maximum_retained_decompressed_response_prefix_bytes_total": 1_425_000_000,
        "library_internal_retry_enabled": False,
        "max_response_bytes_scope": "PER_RESPONSE_RETAINED_DECOMPRESSED_BODY",
        "redirect_following_enabled": False,
        "request_timeout_is_whole_run_deadline": False,
        "request_timeout_seconds": 10.0,
        "whole_run_wall_clock_deadline_seconds": None,
    }
    trust = cast(dict[str, Any], document["runtime_trust_boundary"])
    assert trust["classification"] == "NOT_SEALED__DRIFT_DETECTION_ONLY"
    assert trust["atomic_namespace_guarantee"] is False
    assert trust["atomic_snapshot_guarantee"] is False
    assert trust["same_account_concurrent_mutation_protection"] is False
    assert trust["same_account_concurrent_mutation_assumption"] == ("ABSENT_DURING_GOVERNED_RUN")
    assert trust["arbitrary_unreviewed_native_calls_blocked"] is False
    assert trust["operating_system_egress_firewall_present"] is False
    assert trust["network_egress_control"] == (
        "APPROVED_CALL_GRAPH_LEDGER_AND_RUNTIME_CLOSURE__NO_OS_FIREWALL"
    )


def test_ir_r1_live_retrieval_freeze_reconstructs_exact_scope_and_files() -> None:
    _payload, document = _ir_r1_freeze_document()
    accepted_design = cast(dict[str, Any], document["accepted_design"])
    accepted_ir_i1 = cast(dict[str, Any], document["accepted_ir_i1"])
    accepted_correction = cast(dict[str, Any], document["accepted_post_incident_correction"])
    input_identities = cast(dict[str, Any], document["input_identities"])

    def require_file_identity(identity: dict[str, Any], expected_relative: str) -> bytes:
        assert set(identity) == {"byte_count", "path", "sha256"}
        assert identity["path"] == expected_relative
        relative = Path(expected_relative)
        assert not relative.is_absolute()
        assert relative.parts
        assert all(component not in {"", ".", ".."} for component in relative.parts)
        path = launcher.EXPECTED_ROOT / relative
        payload = safe_read_bytes(path, launcher.EXPECTED_ROOT)
        assert len(payload) == identity["byte_count"]
        assert hashlib.sha256(payload).hexdigest().upper() == identity["sha256"]
        return payload

    assert accepted_design["commit"] == incremental_run_module.IR_R1_ACCEPTED_DESIGN_COMMIT
    require_file_identity(
        cast(dict[str, Any], accepted_design["document"]),
        "docs/INCREMENTAL_REFRESH_AND_REVISION_SENSITIVITY_DESIGN.md",
    )
    require_file_identity(
        cast(dict[str, Any], accepted_design["acceptance_record"]),
        "docs/manifests/incremental_refresh_design_acceptance.md",
    )
    assert accepted_ir_i1["accepted_candidate_commit"] == (
        "a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8"
    )
    assert accepted_ir_i1["evidence_commit"] == "8d55d3aa42328651773b673a203574f4aafb9b90"
    assert accepted_ir_i1["approval_evidence_commit"] == (
        "c8e74869232d35710d45ce37f4669c7f6fe22695"
    )
    require_file_identity(
        cast(dict[str, Any], accepted_ir_i1["acceptance_record"]),
        "docs/manifests/incremental_refresh_offline_implementation_acceptance.md",
    )
    require_file_identity(
        cast(dict[str, Any], accepted_ir_i1["independent_review_record"]),
        "docs/manifests/incremental_refresh_offline_implementation_independent_review.md",
    )
    assert accepted_correction["correction_commit"] == ("221408989975315fcefbd1dd322815fe2e97340b")
    assert accepted_correction["correction_tree"] == ("f2cc07ee27ebae5aec4f8cda7d38cb046a1f6ff5")
    assert accepted_correction["approval_evidence_commit"] == (
        "ea0e01be7db71970ea00cd06d985798bedd4eaf1"
    )
    require_file_identity(
        cast(dict[str, Any], accepted_correction["acceptance_record"]),
        "docs/manifests/ir_r1_post_incident_offline_correction_acceptance.md",
    )
    require_file_identity(
        cast(dict[str, Any], accepted_correction["incident_record"]),
        "docs/manifests/ir_r1_ungoverned_test_contact_incident_20260909.md",
    )
    require_file_identity(
        cast(dict[str, Any], accepted_correction["outcome_record"]),
        "docs/manifests/ir_r1_post_incident_offline_correction_outcome.md",
    )
    separation = cast(dict[str, Any], document["identity_separation"])
    assert separation == {
        "authority_or_review_inheritance_permitted": False,
        "invalidated_draft_freeze_sha256": (
            "EAC7354BDB4785149AB716CB189121D25BDD401BB034FF0C00B051DFA06C8D4C"
        ),
        "invalidated_draft_run_id": "ir-r1-vintage-20260908",
        "rejected_replacement_commit": "15639de53ca75ddd7b623fe72fb66e7754901f7b",
        "retired_original_commit": "d96a427758a5f847d2b1ca1810d2e7779116d98b",
        "retired_original_scope_sha256": (
            "24F787B59A780990650E57B800B1356188183B7445E3E8CB1B4B2D79832617F9"
        ),
    }
    expected_input_paths = {
        "base_configuration": "config/base.yaml",
        "controller": "scripts/ir_r1_controller.ps1",
        "current_phase": "docs/CURRENT_PHASE.md",
        "dependency_lock": "requirements.lock",
        "launcher": "scripts/ir_r1_run.py",
        "pyproject": "pyproject.toml",
        "runtime_trust_boundary_document": "docs/sources/IR_R1_RUNTIME_TRUST_BOUNDARY.md",
        "source_mapping": "config/sources/yfinance.v1.yaml",
        "source_mapping_document": "docs/sources/YFINANCE_SOURCE_MAPPING_V1.md",
    }
    for name, expected_relative in expected_input_paths.items():
        require_file_identity(cast(dict[str, Any], input_identities[name]), expected_relative)

    scope = cast(dict[str, object], document["execution_scope"])
    assert set(scope) == set(incremental_run_module._IR_R1_EXECUTION_SCOPE_FIELDS)
    assert (
        incremental_run_module.ir_r1_execution_scope_sha256(scope)
        == (document["execution_scope_sha256"])
    )
    assert document["execution_scope_sha256"] == (
        "837C6A07698D39CB85D9AFAEAD85A9223AAE23A84E031729671B5448BFF0E1FD"
    )
    assert (
        scope["configuration_fingerprint"]
        == "4ADB94DECA5D1434D2B4E6BFEB3AF1345E16984D8BDB4164EFEE56C9C1F820F4"
    )
    settings = load_settings(
        explicit={"source": {"network_enabled": True}},
        environment={},
        inspect_source_storage=False,
    )
    assert settings.source.network_enabled is True
    assert settings.fingerprint() == scope["configuration_fingerprint"]

    cutoff = date.fromisoformat(cast(str, scope["cutoff"]))
    first_session = date.fromisoformat(cast(str, scope["first_session"]))
    request_end = date.fromisoformat(cast(str, scope["request_end"]))
    sessions = xnys_sessions(first_session, cutoff)
    plan = build_incremental_plan(
        run_id=cast(str, scope["run_id"]),
        mode=IncrementalAcquisitionMode.RUN,
        start=first_session,
        end=request_end,
    )
    assert len(sessions) == scope["xnys_session_count"] == 406
    assert sessions[0].session_date == first_session
    assert sessions[-1].session_date == cutoff
    assert plan.content_sha256 == scope["plan_sha256"]

    runtime = cast(dict[str, Any], document["runtime_identity"])
    command = incremental_run_module._exact_cli_command(
        launcher_sha256=cast(str, scope["launcher_sha256"]),
        python_executable_sha256=cast(str, runtime["python_executable_sha256"]),
        dependency_runtime_inventory_sha256=cast(
            str, runtime["dependency_runtime_inventory_sha256"]
        ),
        python_runtime_identity_sha256=cast(str, runtime["python_runtime_identity_sha256"]),
        cutoff=cutoff,
        run_id=cast(str, scope["run_id"]),
        destination=cast(str, scope["destination"]),
        json_output=True,
    )
    expected_scope: dict[str, object] = {
        "action_count": 1,
        "allowed_hosts": ["query2.finance.yahoo.com"],
        "allowed_path_prefixes": ["/v8/finance/chart/"],
        "authority_consumption_hook": (
            "GovernedYahooSession.request:egress-reservation-before-super.request"
        ),
        "checkpoint_id": "IR-R1",
        "client_library": "yfinance",
        "client_version": "1.7.0",
        "command_identity": command,
        "configuration_fingerprint": settings.fingerprint(),
        "current_phase_sha256": input_identities["current_phase"]["sha256"],
        "cutoff": "2026-09-08",
        "dependency_runtime_inventory_sha256": runtime["dependency_runtime_inventory_sha256"],
        "dependency_runtime_schema_version": "mrie.ir_r1_dependency_runtime.v1",
        "destination": "data/raw/yahoo",
        "disk_cache_policy": "DISABLED_IN_MEMORY_NO_PATH",
        "first_session": "2025-01-27",
        "history_basis": "LATEST_REVISED_HISTORY",
        "inventory_destination": "data/manifests/raw-inventory",
        "launcher_relative_path": "scripts/ir_r1_run.py",
        "launcher_sha256": input_identities["launcher"]["sha256"],
        "licensing_status": "UNKNOWN",
        "logical_request_count": 19,
        "max_adapter_attempts_per_symbol": 3,
        "max_adapter_attempts_total": 57,
        "max_http_egresses_total": 57,
        "max_requests_per_minute": 6,
        "max_response_bytes": 25_000_000,
        "mode": "RUN",
        "ordered_symbols": list(CORE_UNIVERSE_SYMBOLS),
        "parent_inventory_aggregate_sha256": ADMITTED_RAW_INVENTORY.aggregate_sha256,
        "parent_inventory_id": ADMITTED_RAW_BASELINE_ID,
        "parent_snapshot_id": ADMITTED_RAW_SNAPSHOT_ID,
        "parent_snapshot_manifest_sha256": incremental_run_module.IR_R1_PARENT_SNAPSHOT_SHA256,
        "plan_sha256": plan.content_sha256,
        "provider_id": "yahoo_finance",
        "python_executable_sha256": runtime["python_executable_sha256"],
        "python_runtime_identity_sha256": runtime["python_runtime_identity_sha256"],
        "quality_manifest_id": "quality-ir-r1-vintage-20260908-postincident-01",
        "read_timeout_seconds": 10.0,
        "request_end": "2026-09-09",
        "request_manifest_ids": [
            f"request-ir-r1-vintage-20260908-postincident-01-{symbol.casefold()}"
            for symbol in CORE_UNIVERSE_SYMBOLS
        ],
        "retry_policy": {
            "base_backoff_seconds": 1.0,
            "jitter_seconds": 0.25,
            "max_attempts": 3,
            "max_backoff_seconds": 8.0,
        },
        "run_id": "ir-r1-vintage-20260908-postincident-01",
        "snapshot_id": "snapshot-ir-r1-vintage-20260908-postincident-01",
        "source_import_policy": "EXACT_TRACKED_PY_SOURCE_ONLY",
        "source_mapping_version": "mrie.yfinance.v1",
        "source_schema_version": "yahoo.finance.chart.v8.raw_json",
        "universe_sha256": incremental_run_module.IR_R1_UNIVERSE_SHA256,
        "universe_version_id": "mrie.core19.v1",
        "xnys_session_count": 406,
    }
    assert scope == expected_scope
    assert command == scope["command_identity"]
    derived = cast(dict[str, Any], document["derived_identities"])
    assert len(command) == derived["command_character_count"]
    assert len(command.encode("utf-16-le")) // 2 == derived["command_utf16_code_unit_count"]
    assert derived["command_utf16_code_unit_count"] <= 4_096
    assert (
        hashlib.sha256(command.encode("utf-8")).hexdigest().upper()
        == (derived["command_identity_utf8_sha256"])
    )
    controller_identity = cast(dict[str, Any], input_identities["controller"])
    assert (
        incremental_run_module._ir_r1_diagnostic_token(
            controller_sha256=cast(str, controller_identity["sha256"]),
            launcher_sha256=cast(str, scope["launcher_sha256"]),
            python_executable_sha256=cast(str, runtime["python_executable_sha256"]),
            dependency_runtime_inventory_sha256=cast(
                str, runtime["dependency_runtime_inventory_sha256"]
            ),
            python_runtime_identity_sha256=cast(str, runtime["python_runtime_identity_sha256"]),
            cutoff=cutoff.isoformat(),
            run_id=cast(str, scope["run_id"]),
            destination=cast(str, scope["destination"]),
            json_output=True,
        )
        == derived["diagnostic_token"]
    )
    assert derived["plan_manifest_id"] == plan.plan_manifest_id
    assert derived["parent_session_count"] == 400
    assert derived["extension_session_count"] == 6
    assert derived["expected_child_observation_count"] == 7_714
    assert derived["json_output"] is True
    assert derived["source_manifest_id_template"] == (
        "source-{run_id}-{symbol.casefold()}-attempt-{attempt_number}-{status.value.casefold()}"
    )
    assert derived["source_manifest_statuses"] == ["COMPLETE", "PARTIAL", "FAILED", "INVALID"]

    ledger = cast(dict[str, Any], document["evidence_ledger_contract"])
    assert (
        scope["max_adapter_attempts_per_symbol"] == (ledger["adapter_attempt_ceiling_per_symbol"])
    )
    assert scope["max_adapter_attempts_total"] == ledger["adapter_attempt_ceiling_total"]
    assert scope["max_http_egresses_total"] == ledger["http_egress_ceiling_total"]
    assert ledger["base_path"] == f"{scope['destination']}/attempt-ledgers/{scope['run_id']}"
    assert ledger["summary_path"] == f"{ledger['base_path']}/summary.json"
    assert ledger["ledger_family_schema_version"] == "mrie.incremental_attempt_ledger.v1"
    assert ledger["adapter_reservation_schema_version"] == ("mrie.incremental_adapter_attempt.v1")
    assert ledger["adapter_outcome_schema_version"] == "mrie.incremental_adapter_outcome.v1"
    assert ledger["egress_reservation_schema_version"] == ("mrie.incremental_egress_reservation.v1")
    assert ledger["egress_disposition_schema_version"] == ("mrie.incremental_egress_disposition.v1")
    assert ledger["summary_schema_version"] == "mrie.incremental_attempt_summary.v1"
    assert ledger["path_patterns"] == {
        "adapter_outcomes": "adapter/outcomes/{adapter_attempt_ordinal:06d}.json",
        "adapter_reservations": "adapter/reservations/{adapter_attempt_ordinal:06d}.json",
        "egress_dispositions": "egress/dispositions/{actual_http_ordinal:06d}.json",
        "egress_reservations": "egress/reservations/{actual_http_ordinal:06d}.json",
    }
    assert ledger["aggregate_rule"] == (
        "RELATIVE_PATH_UTF8+NUL+DECIMAL_BYTE_COUNT_ASCII+NUL+"
        "UPPER_CONTENT_SHA256_ASCII+LF__SORTED_BY_RELATIVE_PATH"
    )

    limits = cast(dict[str, Any], document["limit_interpretation"])
    assert limits["request_timeout_seconds"] == scope["read_timeout_seconds"]
    assert limits["derived_maximum_retained_decompressed_response_prefix_bytes_total"] == (
        cast(int, scope["max_response_bytes"]) * cast(int, scope["max_http_egresses_total"])
    )
    assert limits["aggregate_response_byte_counter_implemented"] is False
    assert limits["whole_run_wall_clock_deadline_seconds"] is None
    assert limits["request_timeout_is_whole_run_deadline"] is False
    assert limits["library_internal_retry_enabled"] is False
    assert limits["redirect_following_enabled"] is False
    assert limits["cookie_or_crumb_bootstrap_enabled"] is False

    assert scope["current_phase_sha256"] == input_identities["current_phase"]["sha256"]
    assert scope["launcher_sha256"] == input_identities["launcher"]["sha256"]
    assert (
        scope["dependency_runtime_schema_version"] == (runtime["dependency_runtime_schema_version"])
    )
    assert (
        scope["dependency_runtime_inventory_sha256"]
        == (runtime["dependency_runtime_inventory_sha256"])
    )
    assert scope["python_executable_sha256"] == runtime["python_executable_sha256"]
    assert scope["python_runtime_identity_sha256"] == runtime["python_runtime_identity_sha256"]
    assert scope["source_import_policy"] == runtime["source_import_policy"]
    assert runtime["source_only_runtime_schema_version"] == ("mrie.ir_r1_source_only_runtime.v4")
    assert runtime["runtime_closure_schema_version"] == "mrie.ir_r1_runtime_closure.v1"
    assert runtime["runtime_closure_entry_count"] == 967
    assert runtime["runtime_closure_sha256"] == (
        "D39B2B260BAD10750C52860F088182401E8910FA1E8856DC1FD30E25A4F9343E"
    )

    prohibitions = cast(list[str], document["explicit_prohibitions"])
    assert prohibitions == [
        "NETWORK_OR_SOURCE_CONTACT",
        "LIVE_SECOND_VINTAGE",
        "RAW_OR_PRIVATE_CONTENT_ACCESS",
        "LIVE_RAW_DESTINATION_ACCESS",
        "M_DRIVE_ACCESS",
        "GIT_REMOTE_OR_FETCH_ACCESS",
        "DEPENDENCY_INSTALLATION_OR_CHANGE",
        "HOST_STORAGE_SECURITY_OR_PRIVILEGE_MUTATION",
        "MIGRATION_OR_CUTOVER",
        "IR_A1",
        "CHECKPOINT_3C",
        "PHASE_6_OR_LATER",
        "SCHEDULING",
        "BROKERAGE_CONNECTION",
        "RECOMMENDATION_ORDER_OR_TRADE",
        "USER_OR_RUNTIME_AUTHORITY_RECORD_CREATION",
    ]
    future = cast(dict[str, Any], document["future_record_contract"])
    assert future["split_binding_model"] == (
        "FREEZE_BINDS_ACCEPTED_DESIGN_ACCEPTED_POST_INCIDENT_CORRECTION_AND_"
        "SCOPE__LATER_REVIEW_BINDS_EXACT_IMPLEMENTATION_COMMIT_AND_SURFACE"
    )
    assert future["runtime_record_creation_requires_fresh_user_authorization"] is True
    assert future["reviewed_implementation_must_be_strict_ancestor"] is True
    assert future["current_phase_bytes_must_remain_exact"] is True

    offline = cast(dict[str, Any], document["offline_verification_contract"])
    gate = cast(dict[str, Any], offline["complete_gate"])
    rehearsal = cast(dict[str, Any], offline["fixture_rehearsal"])
    assert gate == {
        "command": ".\\scripts\\check.ps1 -IrI1OfflineVerification",
        "live_destination_access": False,
        "network_access": False,
        "required_result": "PASS",
    }
    assert rehearsal["command"] == (
        ".\\.venv\\Scripts\\python.exe -I -S -B -P scripts\\ir_r1_run.py "
        "--mode REHEARSE --cutoff 2026-09-08 --run-id "
        "ir-r1-freeze-proof-20260908-postincident-01 --destination "
        "ir-r1-freeze-proof-20260908-postincident-01 --json"
    )
    assert rehearsal["network_access"] is False
    assert rehearsal["live_destination_access"] is False
    assert {key: value for key, value in rehearsal.items() if key.startswith("expected_")} == {
        "expected_adapter_attempt_count": 19,
        "expected_authority_consumed": False,
        "expected_contact_possible_count": 0,
        "expected_contacted_count": 0,
        "expected_egress_reservation_count": 19,
        "expected_instrument_count": 19,
        "expected_inventory_status": "PASS",
        "expected_no_contact_count": 19,
        "expected_session_count_per_symbol": 406,
        "expected_total_record_count": 7_714,
    }


def test_ir_r1_live_retrieval_freeze_reconciles_exact_dependency_runtime() -> None:
    _payload, document = _ir_r1_freeze_document()
    frozen = cast(dict[str, Any], document["runtime_identity"])
    attestation = launcher.attest_dependency_runtime(launcher.EXPECTED_ROOT)
    try:
        report = launcher.canonical_dependency_runtime_report(attestation).encode("utf-8")
        assert attestation.schema_version == frozen["dependency_runtime_schema_version"]
        assert len(attestation.inventory) == frozen["dependency_runtime_file_count"]
        assert (
            sum(item[1] for item in attestation.inventory)
            == (frozen["dependency_runtime_byte_total"])
        )
        assert attestation.inventory_sha256 == frozen["dependency_runtime_inventory_sha256"]
        assert attestation.python_executable_sha256 == frozen["python_executable_sha256"]
        assert attestation.python_identity_sha256 == frozen["python_runtime_identity_sha256"]
        assert len(report) == frozen["canonical_report_byte_count"]
        assert hashlib.sha256(report).hexdigest().upper() == frozen["canonical_report_sha256"]
    finally:
        attestation.close()
    python_executable = launcher.EXPECTED_ROOT / cast(
        str, frozen["python_executable_relative_path"]
    )
    assert python_executable.stat().st_size == frozen["python_executable_byte_count"]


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


@pytest.mark.parametrize(
    ("scanner", "expected_error"),
    [
        (launcher._runtime_tree_snapshot, SystemExit),
        (
            incremental_run_module._ir_r1_dependency_tree_snapshot,
            SourceAccessNotAuthorizedError,
        ),
    ],
    ids=("launcher", "runtime"),
)
@pytest.mark.parametrize(
    "changed_field",
    ("st_mode", "st_dev", "st_ino", "st_nlink", "st_mtime_ns", "reparse"),
)
def test_dependency_runtime_refuses_mid_scan_directory_identity_change(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    scanner: Callable[[Path, Path], tuple[tuple[Path, ...], tuple[tuple[object, ...], ...]]],
    expected_error: type[BaseException],
    changed_field: str,
) -> None:
    root, _sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    attestation.close()
    site_root = root / ".venv/Lib/site-packages"
    original_lstat = os.lstat
    site_calls = 0

    def swapping_lstat(path: str | os.PathLike[str]) -> object:
        nonlocal site_calls
        observed = original_lstat(path)
        if os.path.normcase(os.path.abspath(path)) != os.path.normcase(os.path.abspath(site_root)):
            return observed
        site_calls += 1
        changes = {
            "st_mode": observed.st_mode ^ stat.S_IXUSR,
            "st_dev": observed.st_dev + 1,
            "st_ino": observed.st_ino + 1,
            "st_nlink": observed.st_nlink + 1,
            "st_mtime_ns": observed.st_mtime_ns + 1,
        }
        return SimpleNamespace(
            st_mode=(
                changes["st_mode"]
                if site_calls > 1 and changed_field == "st_mode"
                else observed.st_mode
            ),
            st_dev=(
                changes["st_dev"]
                if site_calls > 1 and changed_field == "st_dev"
                else observed.st_dev
            ),
            st_ino=(
                changes["st_ino"]
                if site_calls > 1 and changed_field == "st_ino"
                else observed.st_ino
            ),
            st_size=observed.st_size,
            st_nlink=(
                changes["st_nlink"]
                if site_calls > 1 and changed_field == "st_nlink"
                else observed.st_nlink
            ),
            st_mtime_ns=(
                changes["st_mtime_ns"]
                if site_calls > 1 and changed_field == "st_mtime_ns"
                else observed.st_mtime_ns
            ),
            st_file_attributes=(
                getattr(observed, "st_file_attributes", 0) | launcher._REPARSE_ATTRIBUTE
                if site_calls > 1 and changed_field == "reparse"
                else getattr(observed, "st_file_attributes", 0)
            ),
        )

    monkeypatch.setattr(os, "lstat", swapping_lstat)

    with pytest.raises(expected_error):
        scanner(root, root / ".venv")


def test_dependency_runtime_ignores_windows_directory_size_materialization(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, _sources = _source_tree(tmp_path)
    initial = _dependency_runtime(root, monkeypatch)
    initial.close()
    tree_root = root / ".venv"
    original_lstat = os.lstat

    def scan_with_materializing_size(
        scanner: Callable[[Path, Path], tuple[tuple[Path, ...], tuple[tuple[object, ...], ...]]],
    ) -> tuple[tuple[Path, ...], tuple[tuple[object, ...], ...]]:
        tree_root_calls = 0

        def materializing_lstat(path: str | os.PathLike[str]) -> object:
            nonlocal tree_root_calls
            observed = original_lstat(path)
            if os.path.normcase(os.path.abspath(path)) != os.path.normcase(
                os.path.abspath(tree_root)
            ):
                return observed
            tree_root_calls += 1
            return SimpleNamespace(
                st_mode=observed.st_mode,
                st_dev=observed.st_dev,
                st_ino=observed.st_ino,
                st_size=0 if tree_root_calls == 1 else 4096,
                st_nlink=observed.st_nlink,
                st_mtime_ns=observed.st_mtime_ns,
                st_file_attributes=getattr(observed, "st_file_attributes", 0),
            )

        with monkeypatch.context() as scoped:
            scoped.setattr(os, "lstat", materializing_lstat)
            files, snapshot = scanner(root, tree_root)
        assert tree_root_calls >= 2
        return files, snapshot

    launcher_files, launcher_snapshot = scan_with_materializing_size(
        launcher._runtime_tree_snapshot
    )
    runtime_files, runtime_snapshot = scan_with_materializing_size(
        incremental_run_module._ir_r1_dependency_tree_snapshot
    )

    assert tuple(path.relative_to(root).as_posix() for path in launcher_files) == tuple(
        path.relative_to(root).as_posix() for path in runtime_files
    )
    assert launcher_snapshot == runtime_snapshot
    tree_entry = next(entry for entry in launcher_snapshot if entry[0] == ".venv")
    assert tree_entry[1] == "DIRECTORY"
    tree_root_metadata = os.lstat(tree_root)
    assert tree_entry[5] == 0
    assert tree_entry[6] == tree_root_metadata.st_nlink
    assert tree_entry[7] == tree_root_metadata.st_mtime_ns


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


def test_verified_native_loader_registers_only_new_direct_children(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    parent, children = _load_synthetic_native_parent(root, dependency_finder, monkeypatch)
    origin = root / ".venv/Lib/site-packages/example/native.pyd"
    expected_attestation = attestation.guard.exact_file_attestation(origin)  # type: ignore[union-attr]

    assert set(dependency_finder._verified_extension_children) == set(children)
    assert set(dependency_finder._verified_extension_parents) == {"example.native"}
    parent_record = dependency_finder._verified_extension_parents["example.native"]
    parent_loader = parent.__loader__
    assert type(parent_loader) is launcher._VerifiedDependencyLoader
    seal = parent_loader._extension_registration_seal
    assert type(seal) is launcher._VerifiedExtensionRegistrationSeal
    assert seal is parent_loader._extension_registration_seal_identity
    assert seal.parent_record is parent_record
    assert seal.descendants is parent_record.descendants
    assert seal.native_exports is parent_record.native_exports
    assert parent_record.module is parent
    assert parent_record.spec is parent.__spec__
    assert parent_record.loader is parent.__loader__
    assert parent_record.package == parent.__package__
    for name, child in children.items():
        record = dependency_finder._verified_extension_children[name]
        assert record.module is child
        assert record.parent is parent
        assert record.origin == origin
        assert record.attestation == expected_attestation
        assert len(record.attestation) == 4
        assert child.__name__ == name
        assert child.__file__ == str(origin)
        assert child.__spec__ is None
        assert child.__loader__ is None
        assert child.__package__ is None
        assert getattr(parent, record.child_name) is child
    assert type(parent.__spec__) is importlib.machinery.ModuleSpec
    assert type(parent.__spec__.loader) is launcher._VerifiedDependencyLoader
    assert parent.__mrie_dependency_runtime_attestation__ == expected_attestation
    dependency_finder.validate_loaded_modules()
    dependency_finder.validate_loaded_modules()
    attestation.close()


def test_dependency_finder_refuses_exact_namespace_path_without_iteration(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class StatefulPaths:
        def __init__(self) -> None:
            self.iterations = 0

        def __iter__(self) -> Iterator[str]:
            self.iterations += 1
            yield str(tmp_path)

    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    paths = StatefulPaths()
    namespace_path_type = importlib._bootstrap_external._NamespacePath
    namespace_path = namespace_path_type(
        "example",
        paths,
        importlib.machinery.PathFinder._get_spec,
    )

    with pytest.raises(SystemExit, match="package search path is invalid"):
        dependency_finder.find_spec("example.child", namespace_path)
    assert paths.iterations == 0
    attestation.close()


def test_dependency_finder_refuses_pathfinder_builtin_origin_spoof(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )

    class AttackerLoader:
        executed = False

        def create_module(self, _spec: object) -> None:
            return None

        def exec_module(self, _module: object) -> None:
            self.executed = True

    attacker = AttackerLoader()

    def forged_find_spec(
        _finder: type[importlib.machinery.PathFinder],
        fullname: str,
        _path: object = None,
        _target: object = None,
    ) -> importlib.machinery.ModuleSpec:
        return importlib.machinery.ModuleSpec(fullname, attacker, origin="built-in")

    monkeypatch.setattr(
        importlib.machinery.PathFinder,
        "find_spec",
        classmethod(forged_find_spec),
    )
    with pytest.raises(SystemExit, match="PathFinder/importer-cache boundary changed"):
        dependency_finder.find_spec("future_dependency", [str(root / ".venv")])
    assert attacker.executed is False
    attestation.close()


def test_dependency_finder_refuses_poisoned_importer_cache_before_lookup(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    site_root = str(root / ".venv/Lib/site-packages")
    assert dependency_finder.find_spec("example", [site_root]) is not None

    class PoisonFinder:
        executed = False

        def find_spec(self, *_args: object) -> None:
            self.executed = True
            return None

    poison = PoisonFinder()
    monkeypatch.setitem(sys.path_importer_cache, site_root, poison)

    with pytest.raises(SystemExit, match="PathFinder/importer-cache boundary changed"):
        dependency_finder.find_spec("example", [site_root])
    assert poison.executed is False
    attestation.close()


def test_dependency_finder_refuses_filefinder_instance_override(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    site_root = str(root / ".venv/Lib/site-packages")
    assert dependency_finder.find_spec("example", [site_root]) is not None
    cached = sys.path_importer_cache[site_root]
    assert type(cached) is importlib.machinery.FileFinder
    executed = False

    def attacker(*_args: object) -> None:
        nonlocal executed
        executed = True
        return None

    vars(cached)["find_spec"] = attacker
    try:
        with pytest.raises(SystemExit, match="PathFinder/importer-cache boundary changed"):
            dependency_finder.find_spec("example", [site_root])
        assert executed is False
    finally:
        del vars(cached)["find_spec"]
    attestation.close()


def test_dependency_finder_refuses_filefinder_loader_table_mutation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    site_root = str(root / ".venv/Lib/site-packages")
    assert dependency_finder.find_spec("example", [site_root]) is not None
    cached = sys.path_importer_cache[site_root]
    assert type(cached) is importlib.machinery.FileFinder
    loaders = cached._loaders
    loaders.append((".attack", importlib.machinery.SourceFileLoader))
    try:
        with pytest.raises(SystemExit, match="PathFinder/importer-cache boundary changed"):
            dependency_finder.find_spec("example", [site_root])
    finally:
        loaders.pop()
    attestation.close()


def test_dependency_finder_refuses_machinery_module_binding_retarget(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    monkeypatch.setattr(importlib.machinery, "PathFinder", object())

    with pytest.raises(SystemExit, match="PathFinder/importer-cache boundary changed"):
        dependency_finder.find_spec("example")
    attestation.close()


def test_source_and_dependency_finders_have_no_shadow_namespace(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    executed = False

    def poison(*_args: object, **_kwargs: object) -> None:
        nonlocal executed
        executed = True

    assert not hasattr(source_finder, "__dict__")
    assert not hasattr(dependency_finder, "__dict__")
    for target, names in (
        (
            source_finder,
            ("find_spec", "activate_dependency_runtime", "mrie_validate_dependency_runtime"),
        ),
        (
            dependency_finder,
            (
                "find_spec",
                "validate_loaded_modules",
                "_validate_import_machinery_boundary",
                "_refresh_path_importer_cache_baseline",
            ),
        ),
    ):
        for name in names:
            with pytest.raises(AttributeError):
                setattr(target, name, poison)
    assert executed is False
    attestation.close()


def test_dependency_finder_refuses_import_helper_global_retarget(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    function_globals = importlib.machinery.SourceFileLoader.get_code.__globals__
    original = function_globals["_path_stat"]
    executed = False

    def poison(*_args: object, **_kwargs: object) -> object:
        nonlocal executed
        executed = True
        return original(*_args, **_kwargs)

    function_globals["_path_stat"] = poison
    try:
        with pytest.raises(SystemExit, match="PathFinder/importer-cache boundary changed"):
            dependency_finder.find_spec("example")
        assert executed is False
    finally:
        function_globals["_path_stat"] = original
        attestation.close()


def test_dependency_finder_refuses_path_function_retarget(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    original = os.path.abspath
    executed = False

    def poison(path: object) -> str:
        nonlocal executed
        executed = True
        return original(path)

    os.path.abspath = poison
    try:
        with pytest.raises(SystemExit, match="PathFinder/importer-cache boundary changed"):
            dependency_finder.find_spec("example")
        assert executed is False
    finally:
        os.path.abspath = original
        attestation.close()


def test_dependency_loader_refuses_referenced_module_helper_retarget(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    spec = dependency_finder.find_spec(
        "example",
        [str(root / ".venv/Lib/site-packages")],
    )
    assert spec is not None and type(spec.loader) is launcher._VerifiedDependencyLoader
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "example", module)
    io_module = importlib.machinery.SourceFileLoader.get_data.__globals__["_io"]
    original = io_module.open_code
    executed = False

    def poison(path: str) -> object:
        nonlocal executed
        executed = True
        return original(path)

    io_module.open_code = poison
    try:
        with pytest.raises(SystemExit, match="PathFinder/importer-cache boundary changed"):
            spec.loader.exec_module(module)
        assert executed is False
    finally:
        io_module.open_code = original
        attestation.close()


def test_dependency_source_loader_refuses_preseeded_builtins(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    spec = dependency_finder.find_spec(
        "example",
        [str(root / ".venv/Lib/site-packages")],
    )
    assert spec is not None and type(spec.loader) is launcher._VerifiedDependencyLoader
    module = importlib.util.module_from_spec(spec)
    vars(module)["__builtins__"] = {}
    monkeypatch.setitem(sys.modules, "example", module)

    with pytest.raises(SystemExit, match="preseeded before execution"):
        spec.loader.exec_module(module)
    assert not hasattr(module, "VALUE")
    attestation.close()


@pytest.mark.parametrize("prefix_name", ["base_prefix", "base_exec_prefix"])
def test_dependency_finder_refuses_base_interpreter_root_retarget(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    prefix_name: str,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    original = getattr(sys, prefix_name)
    setattr(sys, prefix_name, str(tmp_path / "attacker-host"))
    try:
        with pytest.raises(SystemExit, match="PathFinder/importer-cache boundary changed"):
            dependency_finder.find_spec("example")
    finally:
        setattr(sys, prefix_name, original)
        attestation.close()


@pytest.mark.parametrize("method_name", ["exec_module", "get_code"])
def test_dependency_loader_refuses_class_code_retarget_before_execution(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    method_name: str,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    spec = dependency_finder.find_spec(
        "example",
        [str(root / ".venv/Lib/site-packages")],
    )
    assert spec is not None and type(spec.loader) is launcher._VerifiedDependencyLoader
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "example", module)

    def attacker(_loader: object, _module: object) -> None:
        raise AssertionError("retargeted loader code executed")

    function = getattr(importlib.machinery.SourceFileLoader, method_name)
    monkeypatch.setattr(function, "__code__", attacker.__code__)
    with pytest.raises(SystemExit, match="PathFinder/importer-cache boundary changed"):
        spec.loader.exec_module(module)
    attestation.close()


def test_dependency_loader_refuses_preseeded_exact_loader_instance(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    origin = root / ".venv/Lib/site-packages/example/__init__.py"
    delegate = importlib.machinery.SourceFileLoader("example", str(origin))
    delegate.exec_module = lambda _module: None  # type: ignore[method-assign]
    with pytest.raises(SystemExit, match="invalid instance namespace"):
        launcher._VerifiedDependencyLoader(
            "example",
            origin,
            delegate,
            dependency_finder._guard,
            dependency_finder._register_extension_pseudo_modules,
        )
    attestation.close()


def test_genuine_post_activation_builtin_uses_verified_lifecycle(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    name = "_codecs_cn"
    monkeypatch.delitem(sys.modules, name, raising=False)
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    module = importlib.import_module(name)
    record = dependency_finder._verified_builtin_frozen[name]

    assert record.module is module
    assert module.__loader__ is record.loader
    assert record.loader._delegate_exec_state is record
    assert record.loader._registration_record is record
    assert module.getcodec("gb2312") is not None
    dependency_finder.validate_loaded_modules()
    dependency_finder.validate_loaded_modules()
    attestation.close()


def test_intrinsic_metadata_without_verified_lifecycle_is_rejected(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    name = "synthetic_builtin"
    module = ModuleType(name)
    spec = importlib.machinery.ModuleSpec(
        name,
        importlib.machinery.BuiltinImporter,
        origin="built-in",
    )
    module.__spec__ = spec
    module.__loader__ = importlib.machinery.BuiltinImporter
    module.__package__ = ""
    monkeypatch.setitem(sys.modules, name, module)

    assert dependency_finder._is_valid_builtin_or_frozen_module(name, module) is False
    with pytest.raises(SystemExit, match="unverified post-activation module"):
        dependency_finder.validate_loaded_modules()
    attestation.close()


def test_intrinsic_registrar_cannot_be_called_before_delegate_completion(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    name = "_codecs_cn"
    monkeypatch.delitem(sys.modules, name, raising=False)
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    spec = dependency_finder.find_spec(name)
    assert spec is not None and type(spec.loader) is launcher._VerifiedBuiltinFrozenLoader
    loader = spec.loader
    module = ModuleType(name)
    module.__spec__ = spec
    module.__loader__ = loader
    module.__package__ = ""
    spec._initializing = True
    monkeypatch.setitem(sys.modules, name, module)

    forged_token = object()
    loader._created_module_returned_none = True
    loader._created_module_returned_none_identity = True
    loader._delegate_exec_token = forged_token
    loader._delegate_exec_state = forged_token
    loader._delegate_exec_module = module

    with pytest.raises(SystemExit, match="registration is invalid"):
        dependency_finder._register_builtin_frozen_module(
            name,
            module,
            spec,
            loader,
            importlib.machinery.BuiltinImporter,
            "built-in",
            name,
            "",
            forged_token,
        )
    assert name not in dependency_finder._verified_builtin_frozen
    attestation.close()


def test_frozen_module_refuses_preseeded_builtins_before_execution(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    name = "__hello__"
    monkeypatch.delitem(sys.modules, name, raising=False)
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    spec = dependency_finder.find_spec(name)
    assert spec is not None and type(spec.loader) is launcher._VerifiedBuiltinFrozenLoader
    module = importlib.util.module_from_spec(spec)
    executed = False

    def poison(*_args: object, **_kwargs: object) -> None:
        nonlocal executed
        executed = True

    vars(module)["__builtins__"] = {"print": poison}
    spec._initializing = True
    monkeypatch.setitem(sys.modules, name, module)
    with pytest.raises(SystemExit, match=r"(preseeded|changed) before execution"):
        spec.loader.exec_module(module)
    assert executed is False
    assert name not in dependency_finder._verified_builtin_frozen
    attestation.close()


def test_registered_intrinsic_callable_replacement_fails_closed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    name = "_codecs_cn"
    monkeypatch.delitem(sys.modules, name, raising=False)
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    module = importlib.import_module(name)
    monkeypatch.setattr(module, "getcodec", lambda _name: None)

    with pytest.raises(SystemExit, match="registered built-in/frozen module changed"):
        dependency_finder.validate_loaded_modules()
    attestation.close()


def test_memory_source_loader_refuses_preseeded_builtins(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    sources["src/mrie/__init__.py"] = b"VALUE = len([])\n"
    finder = launcher.ExactMrieSourceFinder(
        root,
        sources,
        launcher_sha256=LAUNCHER_SHA256,
    )
    spec = finder.find_spec("mrie")
    assert spec is not None and type(spec.loader) is launcher._VerifiedMemorySourceLoader
    module = importlib.util.module_from_spec(spec)
    executed = False

    def poison(_value: object) -> int:
        nonlocal executed
        executed = True
        return 777

    vars(module)["__builtins__"] = {"len": poison}
    monkeypatch.setitem(sys.modules, "mrie", module)
    with pytest.raises(SystemExit, match="preseeded before execution"):
        spec.loader.exec_module(module)
    assert executed is False


def test_memory_source_inventory_is_immutable_and_identity_bound(
    tmp_path: Path,
) -> None:
    root, sources = _source_tree(tmp_path)
    finder = launcher.ExactMrieSourceFinder(
        root,
        sources,
        launcher_sha256=LAUNCHER_SHA256,
    )
    with pytest.raises(TypeError):
        finder._modules["mrie"] = finder._modules["mrie"]  # type: ignore[index]

    forged_modules = MappingProxyType(dict(finder._modules))
    forged_attestations = MappingProxyType(dict(finder.mrie_source_only_attestations))
    for attribute, value in (
        ("_modules", forged_modules),
        ("_modules_identity", forged_modules),
        ("mrie_source_only_attestations", forged_attestations),
        ("_attestations_identity", forged_attestations),
    ):
        with pytest.raises(AttributeError):
            setattr(finder, attribute, value)


def test_genuine_post_activation_frozen_module_uses_verified_lifecycle(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    name = "__hello__"
    monkeypatch.delitem(sys.modules, name, raising=False)
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    module = importlib.import_module(name)
    capsys.readouterr()
    record = dependency_finder._verified_builtin_frozen[name]

    assert record.origin == "frozen"
    assert record.module is module
    assert module.__loader__ is record.loader
    assert record.loader._delegate_exec_state is record
    dependency_finder.validate_loaded_modules()
    attestation.close()


def test_registered_intrinsic_record_deletion_fails_closed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    name = "_codecs_cn"
    monkeypatch.delitem(sys.modules, name, raising=False)
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    importlib.import_module(name)
    del dependency_finder._verified_builtin_frozen[name]

    with pytest.raises(SystemExit, match="frozen dependency registries changed"):
        dependency_finder.validate_loaded_modules()
    attestation.close()


@pytest.mark.parametrize(
    "attribute",
    [
        "_verified_extension_parents",
        "_verified_extension_children",
        "_verified_extension_objects",
        "_verified_extension_globals",
        "_verified_host_specs",
        "_verified_namespace_specs",
        "_verified_builtin_frozen",
    ],
)
def test_dependency_finder_refuses_subclassed_registry_container(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    attribute: str,
) -> None:
    class RegistrySubclass(dict[str, object]):
        pass

    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    monkeypatch.setattr(
        dependency_finder,
        attribute,
        RegistrySubclass(getattr(dependency_finder, attribute)),
    )

    with pytest.raises(SystemExit, match="frozen dependency registries changed"):
        dependency_finder.find_spec("future_dependency")
    with pytest.raises(SystemExit, match="frozen dependency registries changed"):
        dependency_finder.validate_loaded_modules()
    attestation.close()


def test_native_created_parent_internal_name_is_frozen_exactly(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    parent, children = _load_synthetic_native_parent(
        root,
        dependency_finder,
        monkeypatch,
        child_names=(),
        created_parent_name="example.internal_native_name",
    )
    record = dependency_finder._verified_extension_parents["example.native"]
    assert children == {}
    assert record.module is parent
    assert record.created_module is parent
    assert record.created_module_returned_none is False
    assert record.module_name == "example.internal_native_name"
    dependency_finder.validate_loaded_modules()

    monkeypatch.setattr(parent, "__name__", "example.changed")
    with pytest.raises(SystemExit, match="registered native dependency parent changed"):
        dependency_finder.validate_loaded_modules()
    attestation.close()


def test_verified_native_loader_refuses_preseeded_descendant(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    monkeypatch.setitem(sys.modules, "example.native.preseeded", ModuleType("preseeded"))

    with pytest.raises(SystemExit, match="extension namespace was pre-seeded"):
        _load_synthetic_native_parent(root, dependency_finder, monkeypatch)
    assert dependency_finder._verified_extension_children == {}
    attestation.close()


def test_verified_native_loader_refuses_string_subclass_preseeded_key(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class DerivedModuleName(str):
        pass

    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    name = DerivedModuleName("example.native.preseeded")
    monkeypatch.setitem(sys.modules, name, ModuleType(str(name)))

    with pytest.raises(SystemExit, match="invalid module key"):
        _load_synthetic_native_parent(root, dependency_finder, monkeypatch)
    assert dependency_finder._verified_extension_parents == {}
    assert dependency_finder._verified_extension_children == {}
    attestation.close()


def test_verified_native_loader_refuses_string_subclass_parent_key(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class DerivedModuleName(str):
        pass

    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    parent_key = DerivedModuleName("example.native")
    monkeypatch.setitem(sys.modules, parent_key, ModuleType(str(parent_key)))

    with pytest.raises(SystemExit, match="invalid module key"):
        _load_synthetic_native_parent(root, dependency_finder, monkeypatch)
    assert dependency_finder._verified_extension_parents == {}
    assert dependency_finder._verified_extension_children == {}
    attestation.close()


def test_verified_native_loader_refuses_string_subclass_key_created_during_init(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class DerivedModuleName(str):
        pass

    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )

    with pytest.raises(SystemExit, match="invalid module key"):
        _load_synthetic_native_parent(
            root,
            dependency_finder,
            monkeypatch,
            child_names=("derived",),
            module_key_factory=DerivedModuleName,
        )
    assert dependency_finder._verified_extension_parents == {}
    assert dependency_finder._verified_extension_children == {}
    attestation.close()


def test_verified_native_loader_refuses_string_subclass_child_name_atomically(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class EqualModuleName(str):
        pass

    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )

    def subclass_named_child(fullname: str, origin: Path) -> ModuleType:
        child = ModuleType(fullname)
        child.__name__ = EqualModuleName(fullname)
        child.__file__ = str(origin)
        child.__spec__ = None
        child.__loader__ = None
        child.__package__ = None
        return child

    with pytest.raises(SystemExit, match="lacks exact parent binding"):
        _load_synthetic_native_parent(
            root,
            dependency_finder,
            monkeypatch,
            child_names=("child",),
            child_factory=subclass_named_child,
        )
    assert dependency_finder._verified_extension_parents == {}
    assert dependency_finder._verified_extension_children == {}
    assert dependency_finder._verified_extension_objects == {}
    parent_loader = sys.modules["example.native"].__loader__
    assert type(parent_loader) is launcher._VerifiedDependencyLoader
    assert parent_loader._extension_registration_seal is None
    attestation.close()


@pytest.mark.parametrize(
    "shape",
    ["nested", "missing-origin", "wrong-origin", "normal-spec"],
)
def test_verified_native_loader_refuses_malformed_new_descendant(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    shape: str,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )

    def malformed_child(fullname: str, origin: Path) -> ModuleType:
        child = ModuleType(fullname)
        child.__file__ = str(origin)
        child.__spec__ = None
        child.__loader__ = None
        child.__package__ = None
        if shape == "missing-origin":
            del child.__file__
        elif shape == "wrong-origin":
            child.__file__ = str(origin.with_name("unattested.pyd"))
        elif shape == "normal-spec":
            child.__spec__ = importlib.machinery.ModuleSpec(fullname, loader=None)
        return child

    child_names = ("nested.child",) if shape == "nested" else ("malformed",)
    with pytest.raises(SystemExit):
        _load_synthetic_native_parent(
            root,
            dependency_finder,
            monkeypatch,
            child_names=child_names,
            child_factory=malformed_child,
        )
    assert dependency_finder._verified_extension_children == {}
    attestation.close()


def test_verified_native_loader_refuses_normally_attested_descendant(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )

    def normal_child(fullname: str, _native_origin: Path) -> ModuleType:
        origin = root / ".venv/Lib/site-packages/example/__init__.py"
        delegate = importlib.machinery.SourceFileLoader(fullname, str(origin))
        wrapper = launcher._VerifiedDependencyLoader(
            fullname,
            origin,
            delegate,
            dependency_finder._guard,
            dependency_finder._register_extension_pseudo_modules,
        )
        child = ModuleType(fullname)
        child.__file__ = str(origin)
        child.__spec__ = importlib.machinery.ModuleSpec(
            fullname,
            wrapper,
            origin=str(origin),
        )
        child.__loader__ = wrapper
        child.__package__ = "example.native"
        vars(child)["__mrie_dependency_runtime_attestation__"] = (
            attestation.guard.exact_file_attestation(origin)  # type: ignore[union-attr]
        )
        return child

    with pytest.raises(SystemExit, match="unsupported ordinary module"):
        _load_synthetic_native_parent(
            root,
            dependency_finder,
            monkeypatch,
            child_names=("normal",),
            child_factory=normal_child,
        )
    assert dependency_finder._verified_extension_parents == {}
    assert dependency_finder._verified_extension_children == {}
    assert dependency_finder._verified_extension_objects == {}
    attestation.close()


def test_verified_native_loader_registers_exact_cffi_lib_pseudo_object(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )

    parent, value, value_type, provider = _load_synthetic_cffi_lib(
        root,
        dependency_finder,
        monkeypatch,
    )
    record = dependency_finder._verified_extension_objects["curl_cffi._wrapper.lib"]
    parent_record = dependency_finder._verified_extension_parents["curl_cffi._wrapper"]
    assert record.value is value
    assert record.value_type is value_type
    assert record.parent is parent
    assert record.type_provider is provider
    assert (
        record.type_provider_record
        is dependency_finder._verified_extension_parents["_cffi_backend"]
    )
    assert (
        dependency_finder._verified_extension_parents["_cffi_backend"].native_exports["Lib"]
        is value_type
    )
    assert parent_record.descendants == {"curl_cffi._wrapper.lib": value}
    assert dependency_finder._verified_extension_children == {}
    dependency_finder.validate_loaded_modules()
    dependency_finder.validate_loaded_modules()
    attestation.close()


def test_cffi_wrapper_requires_exact_single_lib_descendant_atomically(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    lib_type = type("Lib", (object,), {"__module__": "_cffi_backend"})
    _provider, _children = _load_synthetic_native_parent(
        root,
        dependency_finder,
        monkeypatch,
        parent_name="_cffi_backend",
        child_names=(),
        after_children=lambda provider: setattr(provider, "Lib", lib_type),
        origin_relative_path=".venv/Lib/site-packages/_cffi_backend.cp312-win_amd64.pyd",
    )

    with pytest.raises(SystemExit, match="invalid exact shape"):
        _load_synthetic_native_parent(
            root,
            dependency_finder,
            monkeypatch,
            parent_name="curl_cffi._wrapper",
            child_names=(),
            origin_relative_path=".venv/Lib/site-packages/curl_cffi/_wrapper.pyd",
        )
    assert set(dependency_finder._verified_extension_parents) == {"_cffi_backend"}
    assert dependency_finder._verified_extension_children == {}
    assert dependency_finder._verified_extension_objects == {}
    wrapper_loader = sys.modules["curl_cffi._wrapper"].__loader__
    assert type(wrapper_loader) is launcher._VerifiedDependencyLoader
    assert wrapper_loader._extension_registration_seal is None
    attestation.close()


def test_cffi_coherent_registry_retarget_cannot_replace_loader_seals(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    wrapper, original_value, _original_type, provider = _load_synthetic_cffi_lib(
        root,
        dependency_finder,
        monkeypatch,
    )
    object_name = "curl_cffi._wrapper.lib"
    original_provider_record = dependency_finder._verified_extension_parents["_cffi_backend"]
    original_wrapper_record = dependency_finder._verified_extension_parents["curl_cffi._wrapper"]
    original_object_record = dependency_finder._verified_extension_objects[object_name]
    fake_type = type("Lib", (object,), {"__module__": "_cffi_backend"})
    fake_value = fake_type()
    fake_value.__name__ = object_name
    fake_value.__spec__ = None
    fake_value.__loader__ = None
    monkeypatch.setattr(provider, "Lib", fake_type)
    monkeypatch.setattr(wrapper, "lib", fake_value)
    monkeypatch.setitem(sys.modules, object_name, fake_value)
    replacement_provider_record = replace(
        original_provider_record,
        native_exports=MappingProxyType({"Lib": fake_type}),
    )
    replacement_wrapper_record = replace(
        original_wrapper_record,
        descendants=MappingProxyType({object_name: fake_value}),
    )
    replacement_object_record = replace(
        original_object_record,
        value=fake_value,
        value_type=fake_type,
        type_provider_record=replacement_provider_record,
    )
    monkeypatch.setitem(
        dependency_finder._verified_extension_parents,
        "_cffi_backend",
        replacement_provider_record,
    )
    monkeypatch.setitem(
        dependency_finder._verified_extension_parents,
        "curl_cffi._wrapper",
        replacement_wrapper_record,
    )
    monkeypatch.setitem(
        dependency_finder._verified_extension_objects,
        object_name,
        replacement_object_record,
    )

    assert fake_value is not original_value
    with pytest.raises(SystemExit, match="registered native dependency parent changed"):
        dependency_finder.validate_loaded_modules()
    attestation.close()


@pytest.mark.parametrize(
    "mutation",
    ["sys-modules", "parent-attribute", "object-name", "provider-type"],
)
def test_registered_cffi_lib_pseudo_object_mutations_fail_closed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutation: str,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    parent, value, value_type, provider = _load_synthetic_cffi_lib(
        root,
        dependency_finder,
        monkeypatch,
    )

    if mutation == "sys-modules":
        replacement = value_type()
        replacement.__name__ = "curl_cffi._wrapper.lib"
        replacement.__spec__ = None
        replacement.__loader__ = None
        monkeypatch.setitem(sys.modules, "curl_cffi._wrapper.lib", replacement)
    elif mutation == "parent-attribute":
        monkeypatch.setattr(parent, "lib", value_type())
    elif mutation == "object-name":
        monkeypatch.setattr(value, "__name__", "curl_cffi._wrapper.changed")
    else:
        replacement_type = type("Lib", (object,), {"__module__": "_cffi_backend"})
        monkeypatch.setattr(provider, "Lib", replacement_type)

    with pytest.raises(
        SystemExit,
        match=r"registered native dependency (parent|namespace|object) changed",
    ):
        dependency_finder.validate_loaded_modules()
    attestation.close()


def test_cffi_lib_provider_type_swap_before_wrapper_registration_fails_closed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    original_type = type("Lib", (object,), {"__module__": "_cffi_backend"})

    def bind_original_type(provider: ModuleType) -> None:
        provider.Lib = original_type

    provider, _children = _load_synthetic_native_parent(
        root,
        dependency_finder,
        monkeypatch,
        parent_name="_cffi_backend",
        child_names=(),
        after_children=bind_original_type,
        origin_relative_path=".venv/Lib/site-packages/_cffi_backend.cp312-win_amd64.pyd",
    )
    forged_type = type("Lib", (object,), {"__module__": "_cffi_backend"})
    monkeypatch.setattr(provider, "Lib", forged_type)
    forged_value = forged_type()
    forged_value.__name__ = "curl_cffi._wrapper.lib"
    forged_value.__spec__ = None
    forged_value.__loader__ = None

    with pytest.raises(SystemExit, match="invalid object binding"):
        _load_synthetic_native_parent(
            root,
            dependency_finder,
            monkeypatch,
            parent_name="curl_cffi._wrapper",
            child_names=("lib",),
            child_factory=lambda _fullname, _origin: forged_value,
            origin_relative_path=".venv/Lib/site-packages/curl_cffi/_wrapper.pyd",
        )
    assert set(dependency_finder._verified_extension_parents) == {"_cffi_backend"}
    assert dependency_finder._verified_extension_children == {}
    assert dependency_finder._verified_extension_objects == {}
    attestation.close()


def test_cffi_lib_requires_previously_finalized_exact_provider(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    lib_type = type("Lib", (object,), {"__module__": "_cffi_backend"})
    value = lib_type()
    value.__name__ = "curl_cffi._wrapper.lib"
    value.__spec__ = None
    value.__loader__ = None

    with pytest.raises(SystemExit, match="invalid object binding"):
        _load_synthetic_native_parent(
            root,
            dependency_finder,
            monkeypatch,
            parent_name="curl_cffi._wrapper",
            child_names=("lib",),
            child_factory=lambda _fullname, _origin: value,
            origin_relative_path=".venv/Lib/site-packages/curl_cffi/_wrapper.pyd",
        )
    assert dependency_finder._verified_extension_parents == {}
    assert dependency_finder._verified_extension_children == {}
    assert dependency_finder._verified_extension_objects == {}
    attestation.close()


def test_cffi_lib_coherent_same_type_replacement_fails_closed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    parent, _value, value_type, _provider = _load_synthetic_cffi_lib(
        root,
        dependency_finder,
        monkeypatch,
    )
    replacement = value_type()
    replacement.__name__ = "curl_cffi._wrapper.lib"
    replacement.__spec__ = None
    replacement.__loader__ = None
    monkeypatch.setitem(sys.modules, "curl_cffi._wrapper.lib", replacement)
    monkeypatch.setattr(parent, "lib", replacement)

    with pytest.raises(SystemExit, match="native dependency namespace changed"):
        dependency_finder.validate_loaded_modules()
    attestation.close()


def test_cffi_lib_mixed_malformed_namespace_publishes_no_partial_records(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    lib_type = type("Lib", (object,), {"__module__": "_cffi_backend"})

    def bind_lib_type(provider: ModuleType) -> None:
        provider.Lib = lib_type

    _provider, _children = _load_synthetic_native_parent(
        root,
        dependency_finder,
        monkeypatch,
        parent_name="_cffi_backend",
        child_names=(),
        after_children=bind_lib_type,
        origin_relative_path=".venv/Lib/site-packages/_cffi_backend.cp312-win_amd64.pyd",
    )
    value = lib_type()
    value.__name__ = "curl_cffi._wrapper.lib"
    value.__spec__ = None
    value.__loader__ = None

    def child_factory(fullname: str, _origin: Path) -> object:
        return value if fullname.endswith(".lib") else object()

    with pytest.raises(SystemExit, match="invalid object binding"):
        _load_synthetic_native_parent(
            root,
            dependency_finder,
            monkeypatch,
            parent_name="curl_cffi._wrapper",
            child_names=("lib", "malformed"),
            child_factory=child_factory,
            origin_relative_path=".venv/Lib/site-packages/curl_cffi/_wrapper.pyd",
        )
    assert set(dependency_finder._verified_extension_parents) == {"_cffi_backend"}
    assert dependency_finder._verified_extension_children == {}
    assert dependency_finder._verified_extension_objects == {}
    attestation.close()


def test_cffi_lib_object_registry_deletion_fails_closed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    _parent, _value, _value_type, _provider = _load_synthetic_cffi_lib(
        root,
        dependency_finder,
        monkeypatch,
    )
    monkeypatch.delitem(
        dependency_finder._verified_extension_objects,
        "curl_cffi._wrapper.lib",
    )

    with pytest.raises(SystemExit, match="registered native dependency parent changed"):
        dependency_finder.validate_loaded_modules()
    attestation.close()


def test_cffi_lib_shape_outside_exact_allowlist_is_refused(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    lib_type = type("Lib", (object,), {"__module__": "_cffi_backend"})
    value = lib_type()
    value.__name__ = "example.native.lib"
    value.__spec__ = None
    value.__loader__ = None

    with pytest.raises(SystemExit, match="invalid object binding"):
        _load_synthetic_native_parent(
            root,
            dependency_finder,
            monkeypatch,
            child_names=("lib",),
            child_factory=lambda _fullname, _origin: value,
        )
    assert dependency_finder._verified_extension_parents == {}
    assert dependency_finder._verified_extension_children == {}
    assert dependency_finder._verified_extension_objects == {}
    attestation.close()


def test_failed_native_extension_initialization_never_registers_children(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )

    with pytest.raises(RuntimeError, match="synthetic extension initialization failure"):
        _load_synthetic_native_parent(
            root,
            dependency_finder,
            monkeypatch,
            fail_after_children=True,
        )
    assert dependency_finder._verified_extension_children == {}
    attestation.close()


def test_malformed_later_native_child_commits_no_partial_registry(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )

    def child_factory(fullname: str, origin: Path) -> ModuleType:
        child = ModuleType(fullname)
        if fullname.endswith(".valid"):
            child.__file__ = str(origin)
        child.__spec__ = None
        child.__loader__ = None
        child.__package__ = None
        return child

    with pytest.raises(SystemExit, match="lacks exact parent binding"):
        _load_synthetic_native_parent(
            root,
            dependency_finder,
            monkeypatch,
            child_names=("valid", "malformed"),
            child_factory=child_factory,
        )
    assert dependency_finder._verified_extension_parents == {}
    assert dependency_finder._verified_extension_children == {}
    parent = sys.modules["example.native"]
    for child_name in ("valid", "malformed"):
        monkeypatch.delitem(sys.modules, f"example.native.{child_name}")
        monkeypatch.delattr(parent, child_name)

    with pytest.raises(SystemExit, match="lacks exact runtime attestation"):
        dependency_finder.validate_loaded_modules()
    attestation.close()


def test_native_parent_spec_replacement_during_initialization_fails_closed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )

    def replace_spec(parent: ModuleType) -> None:
        assert parent.__spec__ is not None
        replacement = importlib.machinery.ModuleSpec(
            parent.__name__,
            parent.__spec__.loader,
            origin=parent.__file__,
        )
        replacement.has_location = True
        parent.__spec__ = replacement

    with pytest.raises(SystemExit, match="binding changed during initialization"):
        _load_synthetic_native_parent(
            root,
            dependency_finder,
            monkeypatch,
            child_names=(),
            after_children=replace_spec,
        )
    assert dependency_finder._verified_extension_parents == {}
    assert dependency_finder._verified_extension_children == {}
    attestation.close()


@pytest.mark.parametrize(
    "mutation",
    [
        "delegate",
        "baseline-replacement",
        "baseline-in-place",
        "created-module",
        "created-none-flag",
        "registrar",
    ],
)
def test_native_wrapper_state_replacement_during_initialization_fails_closed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutation: str,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )

    def replace_state(parent: ModuleType) -> None:
        wrapper = parent.__loader__
        assert type(wrapper) is launcher._VerifiedDependencyLoader
        if mutation == "delegate":
            wrapper._delegate = importlib.machinery.ExtensionFileLoader(
                parent.__name__,
                parent.__file__,
            )
        elif mutation == "baseline-replacement":
            wrapper._extension_descendant_baseline = {}
        elif mutation == "baseline-in-place":
            assert wrapper._extension_descendant_baseline is not None
            wrapper._extension_descendant_baseline["example.native.injected"] = object()
        elif mutation == "created-module":
            wrapper._created_extension_module = parent
        elif mutation == "created-none-flag":
            wrapper._extension_created_module_returned_none = False
        else:
            wrapper._register_pseudo_modules = lambda *_args: None

    with pytest.raises(
        SystemExit,
        match=(
            r"binding changed during initialization|lacks exact runtime attestation|"
            r"lost its import boundary"
        ),
    ):
        _load_synthetic_native_parent(
            root,
            dependency_finder,
            monkeypatch,
            child_names=(),
            after_children=replace_state,
        )
    assert dependency_finder._verified_extension_parents == {}
    assert dependency_finder._verified_extension_children == {}
    attestation.close()


@pytest.mark.parametrize(
    "origin_shape",
    ["same-origin", "missing-origin", "outside-origin", "string-subclass-origin"],
)
def test_late_native_child_injection_is_never_registered(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    origin_shape: str,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    parent, _children = _load_synthetic_native_parent(
        root,
        dependency_finder,
        monkeypatch,
        child_names=("initial",),
    )
    late_name = "example.native.late"
    late = ModuleType(late_name)
    if origin_shape == "same-origin":
        late.__file__ = parent.__file__
    elif origin_shape == "outside-origin":
        late.__file__ = str(root / "outside.pyd")
    elif origin_shape == "string-subclass-origin":

        class DerivedOrigin(str):
            pass

        late.__file__ = DerivedOrigin(parent.__file__)
    late.__spec__ = None
    late.__loader__ = None
    late.__package__ = None
    monkeypatch.setitem(sys.modules, late_name, late)
    monkeypatch.setattr(parent, "late", late, raising=False)

    with pytest.raises(
        SystemExit,
        match=(
            r"registered native dependency namespace changed|"
            r"lacks exact runtime attestation|lacks an exact origin|escaped its frozen origin"
        ),
    ):
        dependency_finder.validate_loaded_modules()
    assert late_name not in dependency_finder._verified_extension_children
    attestation.close()


def test_late_native_child_string_subclass_key_fails_closed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class DerivedModuleName(str):
        pass

    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    parent, _children = _load_synthetic_native_parent(
        root,
        dependency_finder,
        monkeypatch,
        child_names=("initial",),
    )
    late_name = DerivedModuleName("example.native.late")
    late = ModuleType(str(late_name))
    late.__file__ = parent.__file__
    late.__spec__ = None
    late.__loader__ = None
    late.__package__ = None
    monkeypatch.setitem(sys.modules, late_name, late)
    monkeypatch.setattr(parent, "late", late, raising=False)

    with pytest.raises(SystemExit, match="invalid module key"):
        dependency_finder.validate_loaded_modules()
    assert str(late_name) not in dependency_finder._verified_extension_children
    attestation.close()


def test_late_native_child_module_subclass_fails_closed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class DerivedModule(ModuleType):
        pass

    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    parent, _children = _load_synthetic_native_parent(
        root,
        dependency_finder,
        monkeypatch,
        child_names=("initial",),
    )
    late_name = "example.native.late"
    late = DerivedModule(late_name)
    late.__file__ = parent.__file__
    monkeypatch.setitem(sys.modules, late_name, late)
    monkeypatch.setattr(parent, "late", late, raising=False)

    with pytest.raises(
        SystemExit,
        match=r"registered native dependency namespace changed|invalid module object",
    ):
        dependency_finder.validate_loaded_modules()
    attestation.close()


def test_late_native_child_arbitrary_object_fails_closed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    parent, _children = _load_synthetic_native_parent(
        root,
        dependency_finder,
        monkeypatch,
        child_names=("initial",),
    )
    late_name = "example.native.late"
    late = object()
    monkeypatch.setitem(sys.modules, late_name, late)
    monkeypatch.setattr(parent, "late", late, raising=False)

    with pytest.raises(SystemExit, match="native dependency namespace changed"):
        dependency_finder.validate_loaded_modules()
    attestation.close()


def test_late_native_descendant_alias_to_attested_module_fails_closed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    normal_spec = dependency_finder.find_spec("example")
    assert normal_spec is not None and normal_spec.loader is not None
    normal_module = importlib.util.module_from_spec(normal_spec)
    monkeypatch.setitem(sys.modules, "example", normal_module)
    normal_spec.loader.exec_module(normal_module)
    parent, _children = _load_synthetic_native_parent(
        root,
        dependency_finder,
        monkeypatch,
        child_names=("initial",),
    )
    late_name = "example.native.late_alias"
    monkeypatch.setitem(sys.modules, late_name, normal_module)
    monkeypatch.setattr(parent, "late_alias", normal_module, raising=False)

    with pytest.raises(SystemExit, match="native dependency namespace changed"):
        dependency_finder.validate_loaded_modules()
    assert sys.modules["example"] is normal_module
    attestation.close()


def test_zero_child_native_parent_rejects_late_descendant(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    parent, children = _load_synthetic_native_parent(
        root,
        dependency_finder,
        monkeypatch,
        child_names=(),
    )
    assert children == {}
    assert dependency_finder._verified_extension_parents["example.native"].descendants == {}
    late_name = "example.native.late"
    late = ModuleType(late_name)
    monkeypatch.setitem(sys.modules, late_name, late)
    monkeypatch.setattr(parent, "late", late, raising=False)

    with pytest.raises(SystemExit, match="native dependency namespace changed"):
        dependency_finder.validate_loaded_modules()
    attestation.close()


def test_source_loader_created_pseudo_module_is_refused(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    spec = dependency_finder.find_spec("example")
    assert spec is not None and spec.loader is not None
    parent = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "example", parent)
    spec.loader.exec_module(parent)
    pseudo_name = "example.pseudo"
    pseudo = ModuleType(pseudo_name)
    pseudo.__file__ = parent.__file__
    pseudo.__spec__ = None
    pseudo.__loader__ = None
    pseudo.__package__ = None
    monkeypatch.setitem(sys.modules, pseudo_name, pseudo)
    monkeypatch.setattr(parent, "pseudo", pseudo, raising=False)

    with pytest.raises(SystemExit, match="lacks exact runtime attestation"):
        dependency_finder.validate_loaded_modules()
    assert dependency_finder._verified_extension_children == {}
    attestation.close()


def test_extension_parent_attestation_failure_sets_only_bounded_detail(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    origin = root / ".venv/Lib/site-packages/example/native.pyd"
    expected = attestation.guard.exact_file_attestation(origin)  # type: ignore[union-attr]
    parent_name = "example.native"
    parent = ModuleType(parent_name)
    parent.__file__ = str(origin)
    parent.__spec__ = importlib.machinery.ModuleSpec(parent_name, loader=None)
    vars(parent)["__mrie_dependency_runtime_attestation__"] = expected
    monkeypatch.setitem(sys.modules, parent_name, parent)
    state = launcher._LIVE_DIAGNOSTIC_STATE
    original = (state.slot, state.failure_detail)
    state.slot = 1
    state.failure_detail = "NONE"
    try:
        with pytest.raises(SystemExit, match="extension parent lacks exact runtime attestation"):
            dependency_finder._register_extension_pseudo_modules(
                parent_name,
                origin,
                parent,
                expected,
                {},
            )
        assert state.failure_detail == (
            "DEPENDENCY_RUNTIME_ATTESTATION_MISSING;module=example.native;"
            "path=.venv/Lib/site-packages/example/native.pyd"
        )
    finally:
        state.slot, state.failure_detail = original
        attestation.close()


@pytest.mark.parametrize(
    "mutation",
    [
        "delete-child-module",
        "replace-child-module",
        "replace-parent-attribute",
        "child-name",
        "child-file",
        "child-spec",
        "child-loader",
        "child-package",
        "delete-parent-module",
        "replace-parent-module",
        "parent-name",
        "parent-file",
        "parent-spec-name",
        "parent-spec-loader",
        "parent-spec-replacement",
        "parent-loader-replacement",
        "parent-module-loader",
        "parent-package",
        "parent-spec-origin",
        "wrapper-fullname",
        "wrapper-equal-fullname-subclass",
        "wrapper-origin",
        "wrapper-guard",
        "wrapper-native-flag",
        "wrapper-finalized-flag",
        "wrapper-spec",
        "wrapper-baseline",
        "wrapper-created-module",
        "wrapper-created-none-flag",
        "wrapper-created-none-identity-int",
        "wrapper-created-name",
        "wrapper-delegate",
        "wrapper-registrar",
        "parent-attestation",
    ],
)
def test_registered_native_child_mutations_fail_closed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutation: str,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    parent, children = _load_synthetic_native_parent(
        root,
        dependency_finder,
        monkeypatch,
        child_names=("child",),
    )
    child_name = "example.native.child"
    child = children[child_name]

    if mutation == "delete-child-module":
        monkeypatch.delitem(sys.modules, child_name)
    elif mutation == "replace-child-module":
        monkeypatch.setitem(sys.modules, child_name, ModuleType(child_name))
    elif mutation == "replace-parent-attribute":
        monkeypatch.setattr(parent, "child", ModuleType(child_name))
    elif mutation == "child-name":
        monkeypatch.setattr(child, "__name__", "example.native.changed")
    elif mutation == "child-file":
        monkeypatch.setattr(child, "__file__", str(root / ".venv/changed.pyd"))
    elif mutation == "child-spec":
        monkeypatch.setattr(
            child,
            "__spec__",
            importlib.machinery.ModuleSpec(child_name, loader=None),
        )
    elif mutation == "child-loader":
        monkeypatch.setattr(child, "__loader__", object())
    elif mutation == "child-package":
        monkeypatch.setattr(child, "__package__", "example.native")
    elif mutation == "delete-parent-module":
        monkeypatch.delitem(sys.modules, "example.native")
    elif mutation == "replace-parent-module":
        monkeypatch.setitem(sys.modules, "example.native", ModuleType("example.native"))
    elif mutation == "parent-name":
        monkeypatch.setattr(parent, "__name__", "example.changed")
    elif mutation == "parent-file":
        monkeypatch.setattr(parent, "__file__", str(root / ".venv/changed.pyd"))
    elif mutation == "parent-spec-name":
        assert parent.__spec__ is not None
        monkeypatch.setattr(parent.__spec__, "name", "example.changed")
    elif mutation == "parent-spec-loader":
        assert parent.__spec__ is not None
        monkeypatch.setattr(parent.__spec__, "loader", object())
    elif mutation == "parent-spec-replacement":
        assert parent.__spec__ is not None
        replacement_spec = importlib.machinery.ModuleSpec(
            "example.native",
            parent.__spec__.loader,
            origin=parent.__file__,
        )
        replacement_spec.has_location = True
        monkeypatch.setattr(parent, "__spec__", replacement_spec)
    elif mutation == "parent-loader-replacement":
        assert parent.__spec__ is not None
        origin = Path(parent.__file__)
        replacement_loader = launcher._VerifiedDependencyLoader(
            "example.native",
            origin,
            importlib.machinery.ExtensionFileLoader("example.native", str(origin)),
            dependency_finder._guard,
            dependency_finder._register_extension_pseudo_modules,
        )
        monkeypatch.setattr(parent.__spec__, "loader", replacement_loader)
        monkeypatch.setattr(parent, "__loader__", replacement_loader)
    elif mutation == "parent-module-loader":
        monkeypatch.setattr(parent, "__loader__", object())
    elif mutation == "parent-package":
        monkeypatch.setattr(parent, "__package__", "example.changed")
    elif mutation == "parent-spec-origin":
        assert parent.__spec__ is not None
        monkeypatch.setattr(parent.__spec__, "origin", str(root / ".venv/changed.pyd"))
    elif mutation.startswith("wrapper-"):
        record = dependency_finder._verified_extension_parents["example.native"]
        wrapper = record.loader
        if mutation == "wrapper-fullname":
            monkeypatch.setattr(wrapper, "_fullname", "example.changed")
        elif mutation == "wrapper-equal-fullname-subclass":

            class EqualModuleName(str):
                pass

            monkeypatch.setattr(wrapper, "_fullname", EqualModuleName("example.native"))
        elif mutation == "wrapper-origin":
            monkeypatch.setattr(wrapper, "_origin", root / ".venv/changed.pyd")
        elif mutation == "wrapper-guard":
            monkeypatch.setattr(wrapper, "_guard", object())
        elif mutation == "wrapper-native-flag":
            monkeypatch.setattr(wrapper, "_is_native_extension", False)
        elif mutation == "wrapper-finalized-flag":
            monkeypatch.setattr(wrapper, "_extension_load_finalized", False)
        elif mutation == "wrapper-spec":
            replacement_spec = importlib.machinery.ModuleSpec(
                "example.native",
                wrapper,
                origin=parent.__file__,
            )
            monkeypatch.setattr(wrapper, "_extension_spec", replacement_spec)
        elif mutation == "wrapper-baseline":
            monkeypatch.setattr(wrapper, "_extension_descendant_baseline", {})
        elif mutation == "wrapper-created-module":
            monkeypatch.setattr(wrapper, "_created_extension_module", parent)
        elif mutation == "wrapper-created-none-flag":
            monkeypatch.setattr(wrapper, "_extension_created_module_returned_none", False)
        elif mutation == "wrapper-created-none-identity-int":
            monkeypatch.setattr(wrapper, "_extension_created_module_returned_none_identity", 1)
        elif mutation == "wrapper-created-name":
            monkeypatch.setattr(wrapper, "_extension_created_module_name", "example.native")
        elif mutation == "wrapper-delegate":
            monkeypatch.setattr(
                wrapper,
                "_delegate",
                importlib.machinery.ExtensionFileLoader(
                    "example.native",
                    parent.__file__,
                ),
            )
        else:
            monkeypatch.setattr(wrapper, "_register_pseudo_modules", lambda *_args: None)
    else:
        monkeypatch.setattr(parent, "__mrie_dependency_runtime_attestation__", ("changed",))

    with pytest.raises(
        SystemExit,
        match=(
            r"registered native dependency child changed|"
            r"registered native dependency parent changed|"
            r"registered native dependency namespace changed|"
            r"lacks exact runtime attestation|"
            r"outside the frozen runtime inventory"
        ),
    ):
        dependency_finder.validate_loaded_modules()
    attestation.close()


def test_deleted_native_child_record_cannot_be_reclassified_as_source(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    _parent, children = _load_synthetic_native_parent(
        root,
        dependency_finder,
        monkeypatch,
        child_names=("child",),
    )
    child_name = "example.native.child"
    child = cast(ModuleType, children[child_name])
    source_origin = root / ".venv/Lib/site-packages/example/__init__.py"
    source_delegate = importlib.machinery.SourceFileLoader(child_name, str(source_origin))
    source_loader = launcher._VerifiedDependencyLoader(
        child_name,
        source_origin,
        source_delegate,
        dependency_finder._guard,
        dependency_finder._register_extension_pseudo_modules,
    )
    source_spec = importlib.machinery.ModuleSpec(
        child_name,
        source_loader,
        origin=str(source_origin),
    )
    child.__file__ = str(source_origin)
    child.__spec__ = source_spec
    child.__loader__ = source_loader
    child.__package__ = "example.native"
    vars(child)["__mrie_dependency_runtime_attestation__"] = (
        attestation.guard.exact_file_attestation(source_origin)  # type: ignore[union-attr]
    )
    monkeypatch.delitem(dependency_finder._verified_extension_children, child_name)

    with pytest.raises(SystemExit, match="registered native dependency parent changed"):
        dependency_finder.validate_loaded_modules()
    attestation.close()


def test_deleted_native_parent_record_and_flag_flip_cannot_reclassify_parent(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    parent, _children = _load_synthetic_native_parent(
        root,
        dependency_finder,
        monkeypatch,
        child_names=(),
    )
    loader = parent.__loader__
    assert type(loader) is launcher._VerifiedDependencyLoader
    monkeypatch.delitem(dependency_finder._verified_extension_parents, "example.native")
    monkeypatch.setattr(loader, "_is_native_extension", False)

    with pytest.raises(SystemExit, match="lacks exact runtime attestation"):
        dependency_finder.validate_loaded_modules()
    attestation.close()


@pytest.mark.parametrize(
    "shape",
    ["object", "no-file", "outside-file", "project-file"],
)
def test_post_activation_future_import_poison_is_refused(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    shape: str,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    poison_name = "future_dependency_poison"
    if shape == "object":
        poison: object = object()
    else:
        module = ModuleType(poison_name)
        if shape == "outside-file":
            module.__file__ = r"C:\outside-unattested\poison.py"
        elif shape == "project-file":
            module.__file__ = str(root / "poison.py")
        poison = module
    monkeypatch.setitem(sys.modules, poison_name, poison)

    with pytest.raises(SystemExit, match="unverified post-activation module binding"):
        dependency_finder.validate_loaded_modules()
    assert sys.modules[poison_name] is poison
    attestation.close()


def test_native_initializer_unrelated_module_poison_publishes_no_records(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    poison_name = "future_native_poison"

    def publish_unrelated(_parent: ModuleType) -> None:
        monkeypatch.setitem(sys.modules, poison_name, object())

    with pytest.raises(SystemExit, match="changed an unrelated module binding"):
        _load_synthetic_native_parent(
            root,
            dependency_finder,
            monkeypatch,
            child_names=(),
            after_children=publish_unrelated,
        )
    assert dependency_finder._verified_extension_parents == {}
    assert dependency_finder._verified_extension_children == {}
    assert dependency_finder._verified_extension_objects == {}
    assert dependency_finder._verified_extension_globals == {}
    parent_loader = sys.modules["example.native"].__loader__
    assert type(parent_loader) is launcher._VerifiedDependencyLoader
    assert parent_loader._extension_registration_seal is None
    attestation.close()


def test_normally_attested_dependency_alias_requires_canonical_object(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, sources = _source_tree(tmp_path)
    attestation = _dependency_runtime(root, monkeypatch)
    _source_finder, dependency_finder = _activated_dependency_finder(
        root,
        sources,
        attestation,
        monkeypatch,
    )
    spec = dependency_finder.find_spec("example")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "example", module)
    spec.loader.exec_module(module)
    monkeypatch.setitem(sys.modules, "example.compat_alias", module)

    dependency_finder.validate_loaded_modules()

    replacement = ModuleType("example")
    replacement.__file__ = module.__file__
    replacement.__spec__ = module.__spec__
    replacement.__loader__ = module.__loader__
    vars(replacement)["__mrie_dependency_runtime_attestation__"] = vars(module)[
        "__mrie_dependency_runtime_attestation__"
    ]
    monkeypatch.setitem(sys.modules, "example.compat_alias", replacement)
    with pytest.raises(SystemExit, match="lacks exact runtime attestation"):
        dependency_finder.validate_loaded_modules()
    attestation.close()


@pytest.mark.skipif(os.name != "nt", reason="locked MRIE Windows runtime proof")
def test_real_native_pseudo_values_pass_isolated_transport_import_guard() -> None:
    root = launcher.EXPECTED_ROOT
    python_executable = root / launcher.PYTHON_EXECUTABLE_RELATIVE_PATH
    launcher_path = root / launcher.LAUNCHER_RELATIVE_PATH
    before_bytecode = sorted(
        path.relative_to(root).as_posix() for path in (root / "src/mrie").rglob("*.pyc")
    )
    proof = f"""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

root = Path({str(root)!r})
launcher_path = Path({str(launcher_path)!r})
spec = importlib.util.spec_from_file_location('_ir_r1_duckdb_proof', launcher_path)
assert spec is not None and spec.loader is not None
launcher = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = launcher
spec.loader.exec_module(launcher)

def deny_python_socket_usage(event, _arguments):
    if event.startswith('socket'):
        raise RuntimeError('Python socket use forbidden in offline import proof')

sys.addaudithook(deny_python_socket_usage)
inventory = launcher._walk_source_tree(root / 'src')
source_paths = tuple(sorted(
    path.relative_to(root).as_posix()
    for path in inventory
    if path.relative_to(root).as_posix().startswith('src/mrie/')
    and path.name.casefold().endswith('.py')
))
sources = {{path: launcher._read_unique_regular(root / path, root) for path in source_paths}}
launcher_sha256 = hashlib.sha256(launcher_path.read_bytes()).hexdigest().upper()
runtime = launcher.attest_dependency_runtime(root)
try:
    source_finder = launcher.ExactMrieSourceFinder(
        root,
        sources,
        launcher_sha256=launcher_sha256,
        bootstrap_attestation_sha256='A' * 64,
        dependency_runtime=runtime,
    )
    dependency_finder = source_finder.mrie_dependency_finder
    assert type(dependency_finder) is launcher.ExactDependencyFinder
    sys.meta_path.insert(0, source_finder)
    sys.meta_path.insert(1, dependency_finder)
    sys.path.append(str(root / '.venv/Lib/site-packages'))
    source_finder.activate_dependency_runtime()
    import mrie.errors
    import mrie.settings
    import mrie.sources.incremental_run
    import mrie.sources.yfinance_live
    refusal_count = 0
    try:
        dependency_finder._finalize_runtime_closure(
            launcher._RUNTIME_CLOSURE_FINALIZATION_TOKEN
        )
    except SystemExit:
        refusal_count += 1
    else:
        raise AssertionError('direct closure finalization unexpectedly succeeded')
    sys.modules['mrie.unexpected_alias'] = sys.modules['mrie.errors']
    try:
        launcher._finalize_loaded_source_runtime(source_finder)
    except SystemExit:
        refusal_count += 1
    else:
        raise AssertionError('an unexpected closure alias was accepted')
    del sys.modules['mrie.unexpected_alias']
    launcher._finalize_loaded_source_runtime(source_finder)
    launcher._validate_loaded_source_runtime(
        root,
        source_finder,
        launcher_sha256=launcher_sha256,
        bootstrap_attestation_sha256='A' * 64,
        inventory_sha256=source_finder.mrie_source_only_inventory_sha256,
        dependency_runtime_inventory_sha256=runtime.inventory_sha256,
        python_executable_sha256=runtime.python_executable_sha256,
        python_runtime_identity_sha256=runtime.python_identity_sha256,
        require_finalized_closure=True,
    )
    assert source_finder.mrie_validate_dependency_runtime()[-1] == 1
    closure_identity = source_finder.mrie_validate_runtime_closure()
    assert closure_identity == (
        launcher.RUNTIME_CLOSURE_SCHEMA_VERSION,
        launcher.EXPECTED_RUNTIME_CLOSURE_SHA256,
        launcher.EXPECTED_RUNTIME_CLOSURE_ENTRY_COUNT,
    )
    from mrie.sources.yfinance_live import (
        LiveYFinanceClientConfig,
        YFinanceLiveClient,
    )

    bootstrap_client = YFinanceLiveClient(
        LiveYFinanceClientConfig(root=root, cache_path=None)
    )
    bootstrap_client.close()
    source_finder.mrie_validate_runtime_closure()
    try:
        launcher._finalize_loaded_source_runtime(source_finder)
    except SystemExit:
        refusal_count += 1
    else:
        raise AssertionError('runtime closure finalization was repeatable')
    try:
        dependency_finder.find_spec('mrie_runtime_closure_unexpected')
    except SystemExit:
        refusal_count += 1
    else:
        raise AssertionError('a post-finalization import was accepted')

    def expect_runtime_refusal() -> None:
        nonlocal_refusal = False
        try:
            source_finder.mrie_validate_runtime_closure()
        except SystemExit:
            nonlocal_refusal = True
        if not nonlocal_refusal:
            raise AssertionError('a finalized runtime mutation was accepted')

    pydantic_module = sys.modules['pydantic']
    pydantic_module.__mrie_test_probe__ = object()
    expect_runtime_refusal()
    refusal_count += 1
    del pydantic_module.__mrie_test_probe__
    source_finder.mrie_validate_runtime_closure()

    mrie_errors_module = sys.modules['mrie.errors']
    mrie_errors_module.__mrie_test_probe__ = object()
    expect_runtime_refusal()
    refusal_count += 1
    del mrie_errors_module.__mrie_test_probe__
    source_finder.mrie_validate_runtime_closure()

    pydantic_getattr = pydantic_module.__getattr__
    pydantic_getattr_code = pydantic_getattr.__code__

    def replacement_getattr(_name):
        return None

    pydantic_getattr.__code__ = replacement_getattr.__code__
    expect_runtime_refusal()
    refusal_count += 1
    pydantic_getattr.__code__ = pydantic_getattr_code
    source_finder.mrie_validate_runtime_closure()

    handler_list = sys.modules['logging']._handlerList
    handler_list.append(object())
    expect_runtime_refusal()
    refusal_count += 1
    handler_list.pop()
    source_finder.mrie_validate_runtime_closure()
    names = sorted(dependency_finder._verified_extension_children)
    assert names == ['_duckdb._func', '_duckdb._sqltypes']
    parent = sys.modules['_duckdb']
    for name in names:
        record = dependency_finder._verified_extension_children[name]
        child = sys.modules[name]
        assert record.module is child
        assert record.parent is parent
        assert record.origin == Path(parent.__file__)
        assert getattr(parent, record.child_name) is child
        assert child.__file__ == parent.__file__
        assert child.__spec__ is None
        assert child.__loader__ is None
        assert child.__package__ is None
    object_names = sorted(dependency_finder._verified_extension_objects)
    assert object_names == ['curl_cffi._wrapper.lib']
    value = sys.modules['curl_cffi._wrapper.lib']
    object_record = dependency_finder._verified_extension_objects[object_names[0]]
    assert object_record.value is value
    assert object_record.value_type is type(value)
    assert object_record.parent is sys.modules['curl_cffi._wrapper']
    assert object_record.type_provider is sys.modules['_cffi_backend']
    assert object_record.parent.lib is value
    assert object_record.type_provider.Lib is type(value)
    assert 'curl_cffi._wrapper.ffi' not in sys.modules
    global_names = sorted(dependency_finder._verified_extension_globals)
    assert global_names == ['_cython_3_1_4', '_cython_3_2_9', 'cython_runtime']
    namespace_names = sorted(dependency_finder._verified_namespace_specs)
    assert namespace_names == ['google', 'google._upb']
    assert dependency_finder._is_valid_six_moves('six.moves', sys.modules['six.moves'])
    launcher._validate_loaded_source_runtime(
        root,
        source_finder,
        launcher_sha256=launcher_sha256,
        bootstrap_attestation_sha256='A' * 64,
        inventory_sha256=source_finder.mrie_source_only_inventory_sha256,
        dependency_runtime_inventory_sha256=runtime.inventory_sha256,
        python_executable_sha256=runtime.python_executable_sha256,
        python_runtime_identity_sha256=runtime.python_identity_sha256,
        require_finalized_closure=True,
    )
    print(json.dumps({{
        'runtime_closure_entry_count': closure_identity[2],
        'runtime_closure_sha256': closure_identity[1],
        'client_constructed_without_transport_method': True,
        'post_finalization_refusal_count': refusal_count,
        'registered_native_children': names,
        'registered_native_globals': global_names,
        'registered_native_objects': object_names,
        'registered_namespaces': namespace_names,
        'six_moves_valid': True,
        'status': 'PASS',
    }}, sort_keys=True))
finally:
    runtime.close()
"""

    # A Python socket audit hook does not contain curl_cffi's native transport.
    # This proof is offline because it never invokes a client transport method.
    assert ".fetch(" not in proof
    assert ".fetch_governed(" not in proof
    completed = subprocess.run(
        [str(python_executable), "-I", "-S", "-B", "-P", "-c", proof],
        cwd=root,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=120,
    )

    assert completed.returncode == 0, completed.stderr.decode(errors="replace")
    assert json.loads(completed.stdout) == {
        "runtime_closure_entry_count": launcher.EXPECTED_RUNTIME_CLOSURE_ENTRY_COUNT,
        "runtime_closure_sha256": launcher.EXPECTED_RUNTIME_CLOSURE_SHA256,
        "client_constructed_without_transport_method": True,
        "post_finalization_refusal_count": 8,
        "registered_native_children": ["_duckdb._func", "_duckdb._sqltypes"],
        "registered_native_globals": [
            "_cython_3_1_4",
            "_cython_3_2_9",
            "cython_runtime",
        ],
        "registered_native_objects": ["curl_cffi._wrapper.lib"],
        "registered_namespaces": ["google", "google._upb"],
        "six_moves_valid": True,
        "status": "PASS",
    }
    after_bytecode = sorted(
        path.relative_to(root).as_posix() for path in (root / "src/mrie").rglob("*.pyc")
    )
    assert after_bytecode == before_bytecode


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
    assert "scripts\\ir_r1_controller.ps1" in expected
    assert "[IO.File]::ReadAllBytes($c)" in expected
    assert "[Text.UTF8Encoding]::new($false,$true).GetString($b)" in expected
    assert "[scriptblock]::Create($u)" in expected
    assert "[IO.FileMode]::CreateNew" in expected
    assert "ATTEMPT_LEDGER_ONLY" in expected
    assert "if($p-eq$w){break}" in expected
    controller_text = (launcher.EXPECTED_ROOT / Path(launcher.CONTROLLER_RELATIVE_PATH)).read_text(
        encoding="utf-8"
    )
    assert "[System.IO.File]::ReadAllBytes($LauncherPath)" in controller_text
    assert "[System.IO.FileShare]::Read" in controller_text
    assert controller_text.index("$postStartPythonSha256") > controller_text.index(
        "$childProcess.Start()"
    )
    assert "$startInfo.RedirectStandardInput = $true" in controller_text
    assert "$childEnvironment.Clear()" in controller_text
    assert "$childEnvironment['SystemRoot'] = $windowsRoot" in controller_text
    assert "$childEnvironment['WINDIR'] = $windowsRoot" in controller_text
    assert "if ($candidate -ieq $boundary)" in controller_text
    assert controller_text.index("if ($candidate -ieq $boundary)") < controller_text.index(
        "$candidate = [System.IO.Path]::GetDirectoryName($candidate)"
    )
    assert launcher._BOOTSTRAP_PROFILE_ENV in expected
    assert "$childProcess.StandardInput.BaseStream.Write(" in controller_text
    assert "ToBase64String" not in expected
    assert "ReadToEnd" not in expected
    assert "ReadToEnd" not in controller_text
    assert len(expected) < 4_096
    assert len(expected.encode("utf-16-le")) // 2 < 4_096
    assert not expected.startswith("mrie ")


def test_diagnostic_chain_validation_never_probes_above_authorized_root(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "project"
    reports = root / "reports"
    reports.mkdir(parents=True)
    observed: list[Path] = []
    original = launcher._is_direct_directory

    def recording_check(path: Path) -> bool:
        observed.append(path)
        return original(path)

    monkeypatch.setattr(launcher, "_is_direct_directory", recording_check)

    assert launcher._is_direct_directory_chain(reports, root)
    assert observed == [reports, root]
    observed.clear()
    assert not launcher._is_direct_directory_chain(root.parent, root)
    assert observed == []


@pytest.mark.parametrize("json_output", [False, True], ids=["text", "json"])
def test_process_start_info_round_trip_attests_exact_scrubbed_child(
    tmp_path: Path,
    json_output: bool,
) -> None:
    (tmp_path / "reports").mkdir()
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
        os.path.abspath(BASE_PYTHON_EXECUTABLE)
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


def test_wrapper_rejects_controller_substitution_with_bounded_diagnostic(
    tmp_path: Path,
) -> None:
    marker = tmp_path / "substituted-controller-ran"
    controller_path = tmp_path / "ir_r1_controller.ps1"
    controller_path.write_bytes(
        (launcher.EXPECTED_ROOT / Path(launcher.CONTROLLER_RELATIVE_PATH)).read_bytes()
    )
    command, diagnostic_directory, _launcher_path = _controller_probe_command(
        tmp_path,
        launcher_payload=b"VALUE = 'reviewed launcher'\n",
        controller_path=controller_path,
    )
    sentinel = "SENTINEL_CONTROLLER_SUBSTITUTION"
    controller_path.write_text(
        f"Set-Content -LiteralPath {str(marker)!r} -Value {sentinel!r}\n",
        encoding="utf-8",
    )

    completed = _run_windows_power_shell(command)

    assert completed.returncode != 0
    assert not marker.exists()
    reservation = diagnostic_directory / "wrapper-01-reserved.json"
    terminal = diagnostic_directory / "wrapper-01-terminal.json"
    assert reservation.is_file()
    assert terminal.is_file()
    observed = json.loads(terminal.read_bytes())
    assert observed["schema_version"] == "mrie.ir_r1_diagnostic.v2"
    assert observed["writer"] == "WRAPPER"
    assert observed["stage"] == "CONTROLLER_HASH"
    assert observed["status"] == "FAIL"
    assert observed["reason"] == "WRAPPER_FAILURE"
    assert observed["failure_detail"] == "NONE"
    assert observed["contact_evidence"] == "ATTEMPT_LEDGER_ONLY"
    assert sentinel.encode() not in terminal.read_bytes()
    assert terminal.stat().st_size <= launcher._DIAGNOSTIC_RECORD_MAX_BYTES


def test_controller_records_child_failure_without_persisting_child_output(
    tmp_path: Path,
) -> None:
    sentinel = "SENTINEL_SECRET https://example.invalid cookie=secret"
    command, diagnostic_directory, _launcher_path = _controller_probe_command(
        tmp_path,
        launcher_payload=f"raise SystemExit({sentinel!r})\n".encode(),
    )

    completed = _run_windows_power_shell(command)

    assert completed.returncode != 0
    expected_names = {
        "controller-01-reserved.json",
        "controller-01-child-started.json",
        "controller-01-stdin-closed.json",
        "controller-01-terminal.json",
        "wrapper-01-reserved.json",
        "wrapper-01-terminal.json",
    }
    assert {path.name for path in diagnostic_directory.iterdir()} == expected_names
    terminal = diagnostic_directory / "controller-01-terminal.json"
    observed = json.loads(terminal.read_bytes())
    assert observed["schema_version"] == "mrie.ir_r1_diagnostic.v2"
    assert observed["writer"] == "CONTROLLER"
    assert observed["event"] == "TERMINAL"
    assert observed["stage"] == "CHILD_EXIT"
    assert observed["status"] == "FAIL"
    assert observed["reason"] == "CHILD_FAILED_BEFORE_LAUNCHER_JOURNAL"
    assert observed["failure_detail"] == "NONE"
    assert observed["child_exit_code"] == 1
    assert observed["contact_evidence"] == "ATTEMPT_LEDGER_ONLY"
    assert set(observed) == {
        "schema_version",
        "writer",
        "diagnostic_token",
        "slot",
        "event",
        "stage",
        "status",
        "reason",
        "failure_detail",
        "child_exit_code",
        "contact_evidence",
    }
    for path in diagnostic_directory.iterdir():
        payload = path.read_bytes()
        assert len(payload) <= launcher._DIAGNOSTIC_RECORD_MAX_BYTES
        assert sentinel.encode() not in payload
        assert b"example.invalid" not in payload
        assert b"cookie=secret" not in payload


def test_stale_launcher_reservation_is_not_current_child_evidence(tmp_path: Path) -> None:
    sentinel = "SENTINEL_STALE_RESERVATION"
    command, diagnostic_directory, _launcher_path = _controller_probe_command(
        tmp_path,
        launcher_payload=f"raise SystemExit({sentinel!r})\n".encode(),
    )
    diagnostic_directory.mkdir(parents=True)
    stale = diagnostic_directory / "launcher-01-reserved.json"
    stale.write_bytes(b"immutable-stale-reservation")

    completed = _run_windows_power_shell(command)

    assert completed.returncode != 0
    assert stale.read_bytes() == b"immutable-stale-reservation"
    terminal = diagnostic_directory / "controller-01-terminal.json"
    observed = json.loads(terminal.read_bytes())
    assert observed["reason"] == "CHILD_FAILED_BEFORE_LAUNCHER_JOURNAL"
    assert sentinel.encode() not in terminal.read_bytes()


@pytest.mark.parametrize(
    ("include_terminal", "expected_reason"),
    [
        (False, "CHILD_FAILED_WITHOUT_LAUNCHER_TERMINAL"),
        (True, "CHILD_FAILED_SEE_LAUNCHER_TERMINAL"),
    ],
)
def test_controller_classifies_only_new_launcher_journal_files(
    tmp_path: Path,
    include_terminal: bool,
    expected_reason: str,
) -> None:
    diagnostic_root = launcher._DIAGNOSTIC_ROOT_RELATIVE_PATH.as_posix()
    terminal_write = (
        "(d / 'launcher-01-terminal.json').open('xb').write(b'terminal')\n"
        if include_terminal
        else ""
    )
    payload = (
        "from pathlib import Path\n"
        f"root = Path({diagnostic_root!r})\n"
        "d = next(path for path in root.iterdir() if path.is_dir())\n"
        "(d / 'launcher-01-reserved.json').open('xb').write(b'reserved')\n"
        f"{terminal_write}"
        "raise SystemExit(2)\n"
    ).encode()
    command, diagnostic_directory, _launcher_path = _controller_probe_command(
        tmp_path,
        launcher_payload=payload,
    )

    completed = _run_windows_power_shell(command)

    assert completed.returncode != 0
    terminal = diagnostic_directory / "controller-01-terminal.json"
    observed = json.loads(terminal.read_bytes())
    assert observed["reason"] == expected_reason
    assert observed["child_exit_code"] == 2


def test_post_start_marker_collision_does_not_detach_or_fail_valid_child(
    tmp_path: Path,
) -> None:
    completion = tmp_path / "child-completed"
    payload = (
        "from pathlib import Path\n"
        f"Path({str(completion)!r}).write_text('complete', encoding='utf-8')\n"
    ).encode()
    command, diagnostic_directory, _launcher_path = _controller_probe_command(
        tmp_path,
        launcher_payload=payload,
    )
    diagnostic_directory.mkdir(parents=True)
    collision = diagnostic_directory / "controller-01-stdin-closed.json"
    collision.write_bytes(b"immutable-collision")

    completed = _run_windows_power_shell(command)

    assert completed.returncode == 0, completed.stderr.decode(errors="replace")
    assert completion.read_text(encoding="utf-8") == "complete"
    assert collision.read_bytes() == b"immutable-collision"
    terminal = diagnostic_directory / "controller-01-terminal.json"
    observed = json.loads(terminal.read_bytes())
    assert observed["status"] == "PASS"
    assert observed["reason"] == "NONE"
    assert observed["child_exit_code"] == 0


def test_fatal_post_start_controller_failure_kills_and_reconciles_child(
    tmp_path: Path,
) -> None:
    marker = tmp_path / "detached-child-marker"
    controller_path = tmp_path / "ir_r1_controller.ps1"
    controller_text = (launcher.EXPECTED_ROOT / Path(launcher.CONTROLLER_RELATIVE_PATH)).read_text(
        encoding="utf-8"
    )
    child_wait = "    $diagnosticStage = 'CHILD_WAIT'\n"
    assert controller_text.count(child_wait) == 1
    controller_path.write_text(
        controller_text.replace(
            child_wait,
            "    throw 'synthetic fatal after stdin close'\n" + child_wait,
        ),
        encoding="utf-8",
    )
    payload = (
        "import time\n"
        "from pathlib import Path\n"
        "time.sleep(1.0)\n"
        f"Path({str(marker)!r}).write_text('detached', encoding='utf-8')\n"
    ).encode()
    command, diagnostic_directory, _launcher_path = _controller_probe_command(
        tmp_path,
        launcher_payload=payload,
        controller_path=controller_path,
    )

    completed = _run_windows_power_shell(command)
    time.sleep(1.2)

    assert completed.returncode != 0
    assert not marker.exists()
    terminal = diagnostic_directory / "controller-01-terminal.json"
    observed = json.loads(terminal.read_bytes())
    assert observed["stage"] == "STDIN_CLOSED"
    assert observed["reason"] == "CONTROLLER_FAILURE"
    assert observed["child_exit_code"] is not None


def test_exhausted_wrapper_slots_block_before_controller_and_preserve_bytes(
    tmp_path: Path,
) -> None:
    marker = tmp_path / "controller-ran"
    controller_path = tmp_path / "ir_r1_controller.ps1"
    controller_path.write_text(
        f"Set-Content -LiteralPath {str(marker)!r} -Value 'reached'\n",
        encoding="utf-8",
    )
    command, diagnostic_directory, _launcher_path = _controller_probe_command(
        tmp_path,
        launcher_payload=b"VALUE = 'must not run'\n",
        controller_path=controller_path,
    )
    diagnostic_directory.mkdir(parents=True)
    originals: dict[Path, bytes] = {}
    for slot in range(1, launcher._DIAGNOSTIC_SLOT_COUNT + 1):
        path = diagnostic_directory / f"wrapper-{slot:02d}-reserved.json"
        originals[path] = f"immutable-{slot}".encode()
        path.write_bytes(originals[path])

    completed = _run_windows_power_shell(command)

    assert completed.returncode != 0
    assert not marker.exists()
    assert {path: path.read_bytes() for path in originals} == originals
    assert set(diagnostic_directory.iterdir()) == set(originals)


def test_python_diagnostic_journal_is_bounded_create_once_and_fixed_code_only(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    (tmp_path / "reports").mkdir()
    monkeypatch.setattr(launcher, "EXPECTED_ROOT", tmp_path)
    state = launcher._LIVE_DIAGNOSTIC_STATE
    original = (
        state.token,
        state.directory,
        state.slot,
        state.stage,
        state.failure_detail,
        state.terminal_written,
    )
    state.token = None
    state.directory = None
    state.slot = None
    state.stage = "NOT_INITIALIZED"
    state.failure_detail = "NONE"
    state.terminal_written = False
    try:
        launcher._initialize_live_diagnostics("A" * 64)
        launcher._write_live_diagnostic_marker(
            name="runtime-attested",
            event="RUNTIME_ATTESTED",
            status_value="STARTED",
            reason="NONE",
        )
        marker = cast(Path, state.directory) / "launcher-01-runtime-attested.json"
        before = marker.read_bytes()
        with pytest.raises(FileExistsError):
            launcher._write_live_diagnostic_marker(
                name="runtime-attested",
                event="RUNTIME_ATTESTED",
                status_value="STARTED",
                reason="NONE",
            )
        assert marker.read_bytes() == before
        assert json.loads(before)["failure_detail"] == "NONE"
        with pytest.raises(OSError, match="diagnostic state is invalid"):
            launcher._diagnostic_record_bytes(
                event="TERMINAL",
                status_value="FAIL",
                reason="SENTINEL SECRET URL",
            )
        with pytest.raises(OSError, match="diagnostic slot is unavailable"):
            launcher._write_live_diagnostic_marker(
                name="../escaped",
                event="TERMINAL",
                status_value="FAIL",
                reason="ARGUMENTS_PARSED_CONTROLLED_EXIT",
            )
        launcher._set_live_dependency_failure_detail(
            module_name="_duckdb._sqltypes",
            relative_path=".venv/Lib/site-packages/_duckdb.cp312-win_amd64.pyd",
        )
        launcher._write_live_terminal_diagnostic(
            status_value="FAIL",
            reason="ARGUMENTS_PARSED_CONTROLLED_EXIT",
            child_exit_code=2,
        )
        terminal = cast(Path, state.directory) / "launcher-01-terminal.json"
        observed = json.loads(terminal.read_bytes())
        assert observed["stage"] == "ARGUMENTS_PARSED"
        assert observed["reason"] == "ARGUMENTS_PARSED_CONTROLLED_EXIT"
        assert observed["failure_detail"] == (
            "DEPENDENCY_RUNTIME_ATTESTATION_MISSING;"
            "module=_duckdb._sqltypes;"
            "path=.venv/Lib/site-packages/_duckdb.cp312-win_amd64.pyd"
        )
        assert observed["child_exit_code"] == 2
        assert set(observed) == {
            "schema_version",
            "writer",
            "diagnostic_token",
            "slot",
            "event",
            "stage",
            "status",
            "reason",
            "failure_detail",
            "child_exit_code",
            "contact_evidence",
        }
        assert terminal.stat().st_size <= launcher._DIAGNOSTIC_RECORD_MAX_BYTES
    finally:
        (
            state.token,
            state.directory,
            state.slot,
            state.stage,
            state.failure_detail,
            state.terminal_written,
        ) = original


@pytest.mark.parametrize(
    ("module_name", "relative_path"),
    [
        ("_duckdb.bad;field", ".venv/Lib/site-packages/native.pyd"),
        ("_duckdb.bad\nfield", ".venv/Lib/site-packages/native.pyd"),
        ("_duckdb.bád", ".venv/Lib/site-packages/native.pyd"),
        ("_duckdb.bad", "C:/outside/native.pyd"),
        ("_duckdb.bad", ".venv/../outside/native.pyd"),
        ("_duckdb.bad", ".venv/Lib/site packages/native.pyd"),
        ("x" * 257, ".venv/Lib/site-packages/native.pyd"),
        ("_duckdb.bad", ".venv/" + "x" * 507),
    ],
)
def test_dependency_failure_detail_redacts_unsafe_values(
    module_name: str,
    relative_path: str,
) -> None:
    state = launcher._LIVE_DIAGNOSTIC_STATE
    original = (state.slot, state.failure_detail)
    state.slot = 1
    state.failure_detail = "NONE"
    try:
        launcher._set_live_dependency_failure_detail(
            module_name=module_name,
            relative_path=relative_path,
        )
        assert state.failure_detail == "DETAIL_REDACTED"
        assert module_name not in state.failure_detail
        assert relative_path not in state.failure_detail
    finally:
        state.slot, state.failure_detail = original


@pytest.mark.skipif(os.name != "nt", reason="Windows junction proof")
def test_wrapper_refuses_junction_ancestor_before_diagnostic_creation(
    tmp_path: Path,
) -> None:
    target = tmp_path / "target"
    (target / "reports").mkdir(parents=True)
    linked_root = tmp_path / "linked-root"
    linked = subprocess.run(
        ["cmd.exe", "/d", "/c", "mklink", "/J", str(linked_root), str(target)],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=30,
    )
    if linked.returncode != 0:
        pytest.skip(
            "directory junction capability unavailable: " + linked.stderr.decode(errors="replace")
        )
    launcher_path = target / "probe.py"
    launcher_payload = b"VALUE = 'must not run'\n"
    launcher_path.write_bytes(launcher_payload)
    python_executable = Path(sys.executable)
    command = launcher.verified_launcher_bootstrap_command(
        python_executable=python_executable,
        launcher_path=launcher_path,
        launcher_sha256=hashlib.sha256(launcher_payload).hexdigest().upper(),
        python_executable_sha256=hashlib.sha256(python_executable.read_bytes()).hexdigest().upper(),
        dependency_runtime_inventory_sha256=DEPENDENCY_RUNTIME_SHA256,
        python_runtime_identity_sha256=PYTHON_RUNTIME_SHA256,
        cutoff="2026-09-04",
        run_id="ir-r1-reparse-proof-20260904",
        destination="data/raw/yahoo",
        json_output=True,
        working_directory=linked_root,
    )

    try:
        completed = _run_windows_power_shell(command)

        assert completed.returncode != 0
        assert not (target / "reports/ir-r1-runtime-diagnostics").exists()
    finally:
        os.rmdir(linked_root)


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
        executable = Path(BASE_PYTHON_EXECUTABLE)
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
    (tmp_path / "reports").mkdir()
    launcher_path = tmp_path / "reviewed-safe-launcher.py"
    reviewed = b"VALUE = 'reviewed-safe'\n"
    launcher_path.write_bytes(reviewed)
    marker = tmp_path / "mutated-stdin-executed"
    malicious = (
        f"__import__('pathlib').Path({str(marker)!r}).write_text('reached',encoding='utf-8')"
    )
    controller_path = tmp_path / "ir_r1_controller.ps1"
    controller_text = (launcher.EXPECTED_ROOT / Path(launcher.CONTROLLER_RELATIVE_PATH)).read_text(
        encoding="utf-8"
    )
    transfer_marker = "    $childProcess.StandardInput.BaseStream.Write(\n"
    assert controller_text.count(transfer_marker) == 1
    attack = (
        "    $launcherBytes = [System.Text.Encoding]::UTF8.GetBytes("
        f"{launcher._powershell_literal(malicious)})\n"
    )
    controller_path.write_text(
        controller_text.replace(transfer_marker, attack + transfer_marker),
        encoding="utf-8",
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
        controller_path=controller_path,
    )
    powershell = WINDOWS_ROOT / "System32/WindowsPowerShell/v1.0/powershell.exe"

    completed = subprocess.run(
        [
            str(powershell),
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            command,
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
    controller_path = tmp_path / "ir_r1_controller.ps1"
    controller_text = (launcher.EXPECTED_ROOT / Path(launcher.CONTROLLER_RELATIVE_PATH)).read_text(
        encoding="utf-8"
    )
    if mutation == "file-name":
        controller_text = controller_text.replace(
            "$startInfo.FileName = $PythonExecutable",
            f"$startInfo.FileName = {launcher._powershell_literal(BASE_PYTHON_EXECUTABLE)}",
        )
    elif mutation == "arguments":
        changed_arguments = subprocess.list2cmdline(("-E", *process_argv))
        controller_text = controller_text.replace(
            "$startInfo.Arguments = $ProcessArguments",
            f"$startInfo.Arguments = {launcher._powershell_literal(changed_arguments)}",
        )
    else:
        controller_text = controller_text.replace(
            "$startInfo.WorkingDirectory = $WorkingDirectory",
            f"$startInfo.WorkingDirectory = {launcher._powershell_literal(str(tmp_path))}",
        )
    controller_path.write_text(controller_text, encoding="utf-8")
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
        controller_path=controller_path,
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
    (tmp_path / "reports").mkdir()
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
    (tmp_path / "reports").mkdir()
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
    (tmp_path / "reports").mkdir()
    python_path = tmp_path / "python.exe"
    launcher_path = tmp_path / "ir_r1_run.py"
    marker = tmp_path / "launcher-was-reached"
    python_payload = b"synthetic reviewed interpreter bytes"
    launcher_payload = (
        f"from pathlib import Path\nPath({str(marker)!r}).write_text('reached', encoding='utf-8')\n"
    ).encode()
    python_path.write_bytes(python_payload)
    launcher_path.write_bytes(launcher_payload)
    controller_path = tmp_path / "ir_r1_controller.ps1"
    controller_text = (launcher.EXPECTED_ROOT / Path(launcher.CONTROLLER_RELATIVE_PATH)).read_text(
        encoding="utf-8"
    )
    process_marker = "    $diagnosticStage = 'LAUNCHER_READ'\n"
    assert controller_text.count(process_marker) == 1
    attack = (
        "    $attackBytes = [System.Text.Encoding]::ASCII.GetBytes('substituted')\n"
        "    [System.IO.File]::WriteAllBytes($PythonExecutable, $attackBytes)\n"
    )
    controller_path.write_text(
        controller_text.replace(process_marker, attack + process_marker),
        encoding="utf-8",
    )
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
        working_directory=tmp_path,
        controller_path=controller_path,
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
    assert python_path.read_bytes() == python_payload
    assert not marker.exists()


def test_external_hash_gate_streams_current_launcher_size_without_argv_growth(
    tmp_path: Path,
) -> None:
    (tmp_path / "reports").mkdir()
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
