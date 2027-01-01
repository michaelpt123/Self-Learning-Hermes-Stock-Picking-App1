"""Focused static and disposable tests for the Phase 3D reproduction successor.

These tests do not use the canonical virtual environment, protected data, a
network connection, or a real child process.  Disposable filesystem work stays
below the project-local ``build`` directory.
"""

from __future__ import annotations

import ast
import copy
import hashlib
import importlib.util
import json
import re
import shutil
import sys
import tempfile
from collections.abc import Iterator, Mapping, Sequence
from contextlib import suppress
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from types import ModuleType, SimpleNamespace

import pytest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/phase3d_silver_reproduction_successor.py"
RUNTIME_PROBE = ROOT / "scripts/phase3d_rule235_runtime_probe.ps1"
RUNTIME_PROBE_BYTES = 29_017
RUNTIME_PROBE_SHA256 = "405D356A5CD9CAA2C11EB3F89F850A0100202979738EEDFFBF61F0A34D8641A4"
DISPOSABLE_BASE = ROOT / "build/phase3d-silver-reproduction-successor-focused-tests"
MODULE_NAME = "phase3d_silver_reproduction_successor_focused_test"
ACTION_ID = "a" * 32
REPRODUCTION_ID = "successor-run-0001"
HASH_A = "A" * 64


def _load_entry() -> ModuleType:
    spec = importlib.util.spec_from_file_location(MODULE_NAME, SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[MODULE_NAME] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def entry() -> Iterator[ModuleType]:
    module = _load_entry()
    try:
        yield module
    finally:
        sys.modules.pop(MODULE_NAME, None)


@pytest.fixture
def disposable_root() -> Iterator[Path]:
    DISPOSABLE_BASE.mkdir(parents=True, exist_ok=True)
    root = Path(tempfile.mkdtemp(prefix="case-", dir=DISPOSABLE_BASE))
    assert root.parent == DISPOSABLE_BASE
    try:
        yield root
    finally:
        if root.parent != DISPOSABLE_BASE:
            raise AssertionError("disposable test root escaped its fixed in-root base")
        if root.exists():
            shutil.rmtree(root)
        with suppress(OSError):
            DISPOSABLE_BASE.rmdir()


def _assert_fault(
    entry: ModuleType,
    expected_code: str,
    operation: object,
) -> None:
    assert callable(operation)
    with pytest.raises(entry.ReproductionFault) as caught:
        operation()
    assert caught.value.code == expected_code


def _function(tree: ast.Module, name: str) -> ast.FunctionDef:
    matches = [
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == name
    ]
    assert len(matches) == 1
    return matches[0]


def _source_and_tree() -> tuple[str, ast.Module]:
    source = SCRIPT.read_text(encoding="utf-8")
    return source, ast.parse(source, filename=str(SCRIPT))


def _probe_text() -> str:
    payload = RUNTIME_PROBE.read_bytes()
    assert len(payload) == RUNTIME_PROBE_BYTES
    assert hashlib.sha256(payload).hexdigest().upper() == RUNTIME_PROBE_SHA256
    assert payload.endswith(b"\n")
    assert b"\r" not in payload
    return payload.decode("utf-8")


def _source_segment(source: str, node: ast.AST) -> str:
    segment = ast.get_source_segment(source, node)
    assert segment is not None
    return segment


def _run_argv(function: ast.FunctionDef, label: str) -> ast.List:
    matches = [
        node.args[1]
        for node in ast.walk(function)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "run"
        and len(node.args) >= 2
        and isinstance(node.args[0], ast.Constant)
        and node.args[0].value == label
        and isinstance(node.args[1], ast.List)
    ]
    assert len(matches) == 1
    return matches[0]


def _dict_list_value(
    function: ast.FunctionDef,
    assignment_name: str,
    key: str,
) -> ast.List:
    assignments = [
        node
        for node in ast.walk(function)
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name) and target.id == assignment_name
            for target in node.targets
        )
        and isinstance(node.value, ast.Dict)
    ]
    assert len(assignments) == 1
    mapping = assignments[0].value
    assert isinstance(mapping, ast.Dict)
    for item_key, item_value in zip(mapping.keys, mapping.values, strict=True):
        if isinstance(item_key, ast.Constant) and item_key.value == key:
            assert isinstance(item_value, ast.List)
            return item_value
    raise AssertionError(f"missing {key!r} in {assignment_name}")


def _literal_strings(node: ast.List) -> tuple[str, ...]:
    return tuple(
        item.value
        for item in node.elts
        if isinstance(item, ast.Constant) and isinstance(item.value, str)
    )


def _identity(path: str) -> dict[str, object]:
    return {"path": path, "utf8_bytes": 1, "sha256": HASH_A}


def _utc_text(value: datetime) -> str:
    return value.astimezone(UTC).isoformat().replace("+00:00", "Z")


def _valid_plan(
    entry: ModuleType,
    disposable_root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> dict[str, object]:
    project = disposable_root / "project"
    project.mkdir()
    runtime = disposable_root / "outside-runtime/python.exe"
    runtime.parent.mkdir()
    runtime_payload = b"bounded synthetic runtime identity"
    runtime.write_bytes(runtime_payload)
    monkeypatch.setattr(entry, "AUTHORIZED_ROOT", project)
    monkeypatch.setattr(
        entry,
        "sys",
        SimpleNamespace(
            implementation=SimpleNamespace(name="cpython"),
            version_info=(3, 12, 0),
            flags=SimpleNamespace(isolated=1, no_site=1, no_user_site=1),
            executable=str(runtime),
        ),
    )
    now = datetime.now(UTC).replace(microsecond=0)
    scratch = f"build/phase3d-reproduction-successor/{ACTION_ID}"
    plan: dict[str, object] = {
        "schema": "mrie.phase3d.silver_reproduction_successor.plan.v2",
        "action_id": ACTION_ID,
        "mode": entry.PUBLIC_MODE,
        "reproduction_id": REPRODUCTION_ID,
        "authority": "DIRECT_USER_MEANINGFUL_PHASE3_ONE_SHOT_AUTHORITY",
        "accepted_at_utc": _utc_text(now - timedelta(minutes=1)),
        "expires_at_utc": _utc_text(now + timedelta(hours=2)),
        "launch_consumption": _identity(
            f"reports/phase3d-reproduction-authorities/{ACTION_ID}.consumed.json"
        ),
        "entrypoint": _identity(
            "scripts/phase3d_silver_reproduction_successor.py"
        ),
        "runtime": {
            "base_python_path": str(runtime),
            "base_python_bytes": len(runtime_payload),
            "base_python_sha256": hashlib.sha256(runtime_payload).hexdigest().upper(),
            "implementation": "CPython",
            "version": "3.12",
        },
        "source_manifest": _identity(
            "docs/manifests/phase3d_reproduction_source_manifest.v1.json"
        ),
        "dependency_lock": _identity("requirements.lock"),
        "config_base": _identity("config/base.yaml"),
        "phase3_spec": _identity("docs/PHASE_3_SPECIFICATION.md"),
        "inputs": {
            "raw_snapshot_id": entry.RAW_SNAPSHOT_ID,
            "raw_manifest_sha256": entry.RAW_MANIFEST_SHA256,
            "raw_file_count": entry.RAW_FILE_COUNT,
            "raw_byte_total": entry.RAW_BYTE_TOTAL,
            "raw_aggregate_sha256": entry.RAW_AGGREGATE_SHA256,
            "accepted_silver_snapshot_id": entry.ACCEPTED_SILVER_SNAPSHOT_ID,
            "accepted_silver_manifest_sha256": (
                entry.ACCEPTED_SILVER_MANIFEST_SHA256
            ),
            "accepted_silver_partition_bytes": (
                entry.ACCEPTED_SILVER_PARTITION_BYTES
            ),
            "accepted_silver_partition_sha256": (
                entry.ACCEPTED_SILVER_PARTITION_SHA256
            ),
            "accepted_record_count": entry.ACCEPTED_RECORD_COUNT,
        },
        "scratch_root": scratch,
        "rehearsal_output_root": (
            f"{scratch}/rehearsal-project/data/silver/reproductions/"
            f"{REPRODUCTION_ID}"
        ),
        "output_root": f"data/silver/reproductions/{REPRODUCTION_ID}",
        "terminal_path": (
            f"reports/phase3d-reproduction-authorities/{ACTION_ID}.terminal.json"
        ),
        "deadline_seconds": 600,
        "capture_limit_bytes": 1_048_576,
        "filesystem_assurance": "USER_ACCEPTED_REDUCED_ASSURANCE_ONE_RUN",
        "network": {
            "index_url": entry.ALLOWED_INDEX_URL,
            "intended_hosts": list(entry.ALLOWED_NETWORK_HOSTS),
            "require_hashes": True,
            "fallback": "PROHIBITED",
            "egress_enforcement": (
                "APPLICATION_DECLARED_ONLY__NO_INDEPENDENT_NETWORK_CONTAINMENT"
            ),
            "redirect_enforcement": "NOT_PROVIDED",
        },
        "hard_exclusions": list(entry.HARD_EXCLUSIONS),
    }
    assert tuple(plan) == entry.PLAN_KEYS
    return plan


def test_public_and_worker_arguments_are_closed_and_modes_are_disjoint(
    entry: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert entry.PUBLIC_MODE == "AUTHORIZED_REHEARSAL_THEN_REPRODUCTION"
    parser = entry._parser()
    actions = {
        action.dest: tuple(action.option_strings)
        for action in parser._actions
    }
    assert actions == {
        "action_id": ("--action-id",),
        "authority_plan_sha256": ("--authority-plan-sha256",),
        "worker_action_id": ("--worker-action-id",),
        "worker_plan_sha256": ("--worker-plan-sha256",),
    }
    assert parser.allow_abbrev is False
    public = parser.parse_args(
        ["--action-id", ACTION_ID, "--authority-plan-sha256", HASH_A]
    )
    assert vars(public) == {
        "action_id": ACTION_ID,
        "authority_plan_sha256": HASH_A,
        "worker_action_id": None,
        "worker_plan_sha256": None,
    }
    private = parser.parse_args(
        ["--worker-action-id", ACTION_ID, "--worker-plan-sha256", HASH_A]
    )
    assert vars(private) == {
        "action_id": None,
        "authority_plan_sha256": None,
        "worker_action_id": ACTION_ID,
        "worker_plan_sha256": HASH_A,
    }
    _assert_fault(
        entry,
        "ARGUMENT_PARSE_REFUSED",
        lambda: parser.parse_args(["--mode", entry.PUBLIC_MODE]),
    )

    calls: list[tuple[str, str, str]] = []
    monkeypatch.setattr(
        entry,
        "_controller",
        lambda action, digest: calls.append(("controller", action, digest)) or 11,
    )
    monkeypatch.setattr(
        entry,
        "_worker",
        lambda action, digest: calls.append(("worker", action, digest)) or 12,
    )
    assert entry.main(
        ["--action-id", ACTION_ID, "--authority-plan-sha256", HASH_A]
    ) == 11
    assert entry.main(
        ["--worker-action-id", ACTION_ID, "--worker-plan-sha256", HASH_A]
    ) == 12
    assert calls == [
        ("controller", ACTION_ID, HASH_A),
        ("worker", ACTION_ID, HASH_A),
    ]


def test_plan_schema_is_closed_mode_exact_and_key_order_independent(
    entry: ModuleType,
    disposable_root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    plan = _valid_plan(entry, disposable_root, monkeypatch)
    reordered = dict(reversed(tuple(plan.items())))
    assert entry._validate_plan(reordered, expected_mode=entry.PUBLIC_MODE) == reordered

    extra = copy.deepcopy(plan)
    extra["unexpected"] = "refuse"
    _assert_fault(
        entry,
        "CLOSED_OBJECT_REFUSED",
        lambda: entry._validate_plan(extra, expected_mode=entry.PUBLIC_MODE),
    )
    missing = copy.deepcopy(plan)
    missing.pop("config_base")
    _assert_fault(
        entry,
        "CLOSED_OBJECT_REFUSED",
        lambda: entry._validate_plan(missing, expected_mode=entry.PUBLIC_MODE),
    )
    wrong_mode = copy.deepcopy(plan)
    wrong_mode["mode"] = "DISPOSABLE_REHEARSAL"
    _assert_fault(
        entry,
        "PLAN_MODE_REFUSED",
        lambda: entry._validate_plan(wrong_mode, expected_mode=entry.PUBLIC_MODE),
    )


def test_plan_authority_window_cannot_exceed_twelve_hours(
    entry: ModuleType,
    disposable_root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    plan = _valid_plan(entry, disposable_root, monkeypatch)
    accepted = datetime.now(UTC).replace(microsecond=0) - timedelta(minutes=1)
    plan["accepted_at_utc"] = _utc_text(accepted)
    plan["expires_at_utc"] = _utc_text(accepted + timedelta(hours=12, seconds=1))
    _assert_fault(
        entry,
        "AUTHORITY_WINDOW_REFUSED",
        lambda: entry._validate_plan(plan, expected_mode=entry.PUBLIC_MODE),
    )


@pytest.mark.parametrize("field", ["deadline_seconds", "capture_limit_bytes"])
def test_boolean_is_never_accepted_as_a_plan_integer(
    entry: ModuleType,
    disposable_root: Path,
    monkeypatch: pytest.MonkeyPatch,
    field: str,
) -> None:
    plan = _valid_plan(entry, disposable_root, monkeypatch)
    plan[field] = True
    _assert_fault(
        entry,
        "INTEGER_BOUND_REFUSED",
        lambda: entry._validate_plan(plan, expected_mode=entry.PUBLIC_MODE),
    )
    _assert_fault(
        entry,
        "INTEGER_BOUND_REFUSED",
        lambda: entry._exact_int(True, minimum=0, maximum=1, label="strict"),
    )


def test_integer_is_never_accepted_as_network_boolean(
    entry: ModuleType,
    disposable_root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    plan = _valid_plan(entry, disposable_root, monkeypatch)
    network = plan["network"]
    assert isinstance(network, dict)
    network["require_hashes"] = 1
    _assert_fault(
        entry,
        "NETWORK_BOUNDARY_REFUSED",
        lambda: entry._validate_plan(plan, expected_mode=entry.PUBLIC_MODE),
    )


def test_hard_exclusions_are_exact_and_plan_bound(
    entry: ModuleType,
    disposable_root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert entry.HARD_EXCLUSIONS == [
        "CANONICAL_DOT_VENV",
        "CANONICAL_DATA_GOLD_AND_GOLD_ARTIFACTS",
        "ANALYTICAL_REPORT_OUTPUT",
        "LIVE_MARKET_DATA",
        "BROKERAGE",
        "PRIVATE_ACCOUNT",
        "CREDENTIAL",
        "EXCLUDED_SHORTCUT",
        "PHASE4",
    ]
    plan = _valid_plan(entry, disposable_root, monkeypatch)
    plan["hard_exclusions"] = [*entry.HARD_EXCLUSIONS, "EXTRA"]
    _assert_fault(
        entry,
        "HARD_EXCLUSIONS_REFUSED",
        lambda: entry._validate_plan(plan, expected_mode=entry.PUBLIC_MODE),
    )


def test_controller_cross_checks_consumption_before_runtime_identity_and_child_creation() -> None:
    source, tree = _source_and_tree()
    controller = _function(tree, "_controller_inner")
    calls = {
        node.func.id: node.lineno
        for node in ast.walk(controller)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id
        in {
            "_validate_plan",
            "_verify_launch_consumption",
            "_verify_runtime_identity",
        }
    }
    # Plan validation may canonicalize the already selected outside runtime.
    # The Rule 235 outer probe, not this controller ordering, proves that the
    # durable consumption readback preceded first candidate contact.
    assert calls["_validate_plan"] < calls["_verify_launch_consumption"]
    assert calls["_verify_launch_consumption"] < calls["_verify_runtime_identity"]
    venv_argv = _run_argv(controller, "venv")
    assert calls["_verify_runtime_identity"] < venv_argv.lineno

    verify_consumption = _function(tree, "_verify_launch_consumption")
    text = _source_segment(source, verify_consumption)
    assert "BEFORE_FIRST_OUTSIDE_RUNTIME_CANDIDATE_CONTACT" in text
    assert 'record["automatic_retry"] is not False' in text
    assert "LAUNCH_CONSUMPTION_REFUSED" in text


def test_locked_install_disables_pip_transport_retries() -> None:
    source, tree = _source_and_tree()
    controller = _function(tree, "_controller_inner")
    worker = _function(tree, "_worker")
    locked_install = _literal_strings(_run_argv(controller, "locked-install"))
    locked_install_ledger = _literal_strings(
        _dict_list_value(worker, "expected_argvs", "locked-install")
    )
    assert locked_install == locked_install_ledger
    assert "--retries" in locked_install
    retries_index = locked_install.index("--retries")
    assert locked_install[retries_index + 1] == "0"
    assert "--resume-retries" in locked_install
    resume_retries_index = locked_install.index("--resume-retries")
    assert locked_install[resume_retries_index + 1] == "0"
    assert '"PIP_RETRIES": "0"' in source
    assert '"PIP_RESUME_RETRIES": "0"' in source


def test_launch_consumption_record_is_exact_and_nonretryable(
    entry: ModuleType,
    disposable_root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    project = disposable_root / "project"
    project.mkdir()
    monkeypatch.setattr(entry, "AUTHORIZED_ROOT", project)
    record_path = (
        project
        / "reports/phase3d-reproduction-authorities"
        / f"{ACTION_ID}.consumed.json"
    )
    record_path.parent.mkdir(parents=True)
    now = datetime.now(UTC).replace(microsecond=0)
    record = {
        "schema": "mrie.phase3d.silver_reproduction_successor.launch_consumption.v1",
        "action_id": ACTION_ID,
        "mode": entry.PUBLIC_MODE,
        "consumed_at_utc": _utc_text(now - timedelta(seconds=1)),
        "consumption_point": "BEFORE_FIRST_OUTSIDE_RUNTIME_CANDIDATE_CONTACT",
        "automatic_retry": False,
    }
    payload = entry._canonical_json_bytes(record)
    record_path.write_bytes(payload)
    plan = {
        "action_id": ACTION_ID,
        "accepted_at_utc": _utc_text(now - timedelta(minutes=1)),
        "launch_consumption": {
            "path": (
                f"reports/phase3d-reproduction-authorities/"
                f"{ACTION_ID}.consumed.json"
            ),
            "utf8_bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest().upper(),
        },
    }
    assert entry._verify_launch_consumption(plan) == {
        "path": plan["launch_consumption"]["path"],
        "bytes": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest().upper(),
    }

    retryable = {**record, "automatic_retry": True}
    retryable_payload = entry._canonical_json_bytes(retryable)
    record_path.write_bytes(retryable_payload)
    plan["launch_consumption"] = {
        **plan["launch_consumption"],
        "utf8_bytes": len(retryable_payload),
        "sha256": hashlib.sha256(retryable_payload).hexdigest().upper(),
    }
    _assert_fault(
        entry,
        "LAUNCH_CONSUMPTION_REFUSED",
        lambda: entry._verify_launch_consumption(plan),
    )


def test_isolation_flags_and_no_compile_are_symmetric() -> None:
    source, tree = _source_and_tree()
    controller = _function(tree, "_controller_inner")
    worker = _function(tree, "_worker")
    worker_dispatch = _run_argv(controller, "worker")
    assert _literal_strings(worker_dispatch) == (
        "-I",
        "-S",
        "--worker-action-id",
        "--worker-plan-sha256",
    )

    controller_install = _run_argv(controller, "project-install")
    worker_install = _dict_list_value(worker, "expected_argvs", "project-install")
    assert _literal_strings(controller_install) == _literal_strings(worker_install)
    assert _literal_strings(controller_install).count("--no-compile") == 1

    validate_plan = _source_segment(source, _function(tree, "_validate_plan"))
    assert "sys.flags.isolated != 1" in validate_plan
    assert "sys.flags.no_site != 1" in validate_plan
    assert "sys.flags.no_user_site != 1" in validate_plan
    worker_text = _source_segment(source, worker)
    assert "type(item.get(\"returncode\")) is not int" in worker_text
    assert "isinstance(item.get(\"elapsed_seconds\"), bool)" in worker_text


def test_source_manifest_is_a_complete_exact_mrie_source_closure(
    entry: ModuleType,
) -> None:
    plan = {
        "source_manifest": {
            "path": entry.SOURCE_MANIFEST_RELATIVE.as_posix(),
            "utf8_bytes": entry.SOURCE_MANIFEST_BYTES,
            "sha256": entry.SOURCE_MANIFEST_SHA256,
        }
    }
    manifest, payload = entry._load_source_manifest(plan)
    assert len(payload) == entry.SOURCE_MANIFEST_BYTES
    assert hashlib.sha256(payload).hexdigest().upper() == entry.SOURCE_MANIFEST_SHA256
    assert set(manifest) == set(entry.SOURCE_MANIFEST_KEYS)
    rows = manifest["files"]
    assert isinstance(rows, list)
    declared = [row["path"] for row in rows]
    actual = [
        "README.md",
        "pyproject.toml",
        *sorted(
            path.relative_to(ROOT).as_posix()
            for path in (ROOT / "src/mrie").rglob("*.py")
        ),
    ]
    assert declared == actual
    assert len(rows) == entry.SOURCE_FILE_COUNT
    for row in rows:
        assert set(row) == set(entry.SOURCE_FILE_KEYS)
        file_payload = (ROOT / row["path"]).read_bytes()
        assert len(file_payload) == row["bytes"]
        assert hashlib.sha256(file_payload).hexdigest().upper() == row["sha256"]


def _installed_fixture(
    entry: ModuleType,
    disposable_root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> tuple[dict[str, object], Path, dict[str, bytes]]:
    project = disposable_root / "project"
    site_packages = project / "build/runtime/Lib/site-packages"
    package = site_packages / "mrie"
    package.mkdir(parents=True)
    monkeypatch.setattr(entry, "AUTHORIZED_ROOT", project)
    payloads = {
        "src/mrie/__init__.py": b"IDENTITY = 'focused'\n",
        "src/mrie/feature.py": b"VALUE = 'alpha'\n",
    }
    rows: list[dict[str, object]] = [
        {"path": "README.md", "bytes": 1, "sha256": HASH_A},
        {"path": "pyproject.toml", "bytes": 1, "sha256": HASH_A},
    ]
    for relative, payload in payloads.items():
        target = site_packages / relative.removeprefix("src/")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
        rows.append(
            {
                "path": relative,
                "bytes": len(payload),
                "sha256": hashlib.sha256(payload).hexdigest().upper(),
            }
        )
    return {"files": rows}, site_packages, payloads


def test_installed_source_requires_the_complete_exact_python_inventory(
    entry: ModuleType,
    disposable_root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    manifest, site_packages, payloads = _installed_fixture(
        entry,
        disposable_root,
        monkeypatch,
    )
    result = entry._verify_installed_source(manifest, site_packages)
    assert result["file_count"] == len(payloads)
    assert result["total_bytes"] == sum(map(len, payloads.values()))
    assert len(result["files_sha256"]) == 64


@pytest.mark.parametrize(
    ("mutation", "expected_code"),
    [
        ("missing", "FILE_OBSERVATION_REFUSED"),
        ("hash", "FILE_HASH_REFUSED"),
        ("extra-source", "INSTALLED_SOURCE_COVERAGE_REFUSED"),
        ("extra-artifact", "INSTALLED_SOURCE_EXTRA_ARTIFACT_REFUSED"),
        ("top-level-collision", "INSTALLED_TOP_LEVEL_IMPORT_COLLISION_REFUSED"),
    ],
)
def test_installed_source_refuses_missing_hash_artifact_and_collision_cases(
    entry: ModuleType,
    disposable_root: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutation: str,
    expected_code: str,
) -> None:
    manifest, site_packages, _ = _installed_fixture(
        entry,
        disposable_root,
        monkeypatch,
    )
    feature = site_packages / "mrie/feature.py"
    if mutation == "missing":
        feature.unlink()
    elif mutation == "hash":
        feature.write_bytes(b"VALUE = 'ALPHA'\n")
    elif mutation == "extra-source":
        (site_packages / "mrie/extra.py").write_bytes(b"EXTRA = True\n")
    elif mutation == "extra-artifact":
        (site_packages / "mrie/cache.pyc").write_bytes(b"not bytecode")
    else:
        (site_packages / "mrie.py").write_bytes(b"collision = True\n")
    _assert_fault(
        entry,
        expected_code,
        lambda: entry._verify_installed_source(manifest, site_packages),
    )


@pytest.mark.parametrize(
    ("mutation", "expected_code"),
    [
        ("pass", None),
        ("origin-mismatch", "LOADED_PROJECT_MODULE_ORIGIN_REFUSED"),
        ("outside-origin", "LOADED_PROJECT_MODULE_PATH_REFUSED"),
        ("hash", "FILE_HASH_REFUSED"),
    ],
)
def test_loaded_project_modules_are_origin_and_hash_bound(
    entry: ModuleType,
    disposable_root: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutation: str,
    expected_code: str | None,
) -> None:
    manifest, site_packages, _ = _installed_fixture(
        entry,
        disposable_root,
        monkeypatch,
    )
    init_path = site_packages / "mrie/__init__.py"
    feature_path = site_packages / "mrie/feature.py"
    modules = {
        "mrie": SimpleNamespace(
            __file__=str(init_path),
            __spec__=SimpleNamespace(origin=str(init_path)),
        ),
        "mrie.feature": SimpleNamespace(
            __file__=str(feature_path),
            __spec__=SimpleNamespace(origin=str(feature_path)),
        ),
    }
    if mutation == "origin-mismatch":
        modules["mrie.feature"].__spec__.origin = str(init_path)
    elif mutation == "outside-origin":
        outside = disposable_root / "outside.py"
        outside.write_bytes(b"outside = True\n")
        modules["mrie.feature"].__file__ = str(outside)
        modules["mrie.feature"].__spec__.origin = str(outside)
    elif mutation == "hash":
        feature_path.write_bytes(b"VALUE = 'ALPHA'\n")
    monkeypatch.setattr(entry, "sys", SimpleNamespace(modules=modules))

    def operation() -> None:
        entry._verify_loaded_project_modules(manifest, site_packages)

    if expected_code is None:
        operation()
    else:
        _assert_fault(entry, expected_code, operation)


def test_one_worker_completes_rehearsal_before_any_protected_live_contact() -> None:
    source, tree = _source_and_tree()
    worker = _function(tree, "_worker")
    rehearsal_assignments = [
        node
        for node in ast.walk(worker)
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name) and target.id == "rehearsal"
            for target in node.targets
        )
        and isinstance(node.value, ast.Dict)
        and any(
            isinstance(key, ast.Constant)
            and key.value == "status"
            and isinstance(value, ast.Constant)
            and value.value == "PASS"
            for key, value in zip(node.value.keys, node.value.values, strict=True)
        )
    ]
    assert len(rehearsal_assignments) == 1
    rehearsal_pass_line = rehearsal_assignments[0].lineno

    synthetic_calls = [
        node.lineno
        for node in ast.walk(worker)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "_publish_synthetic_raw"
    ]
    assert len(synthetic_calls) == 1
    assert synthetic_calls[0] < rehearsal_pass_line

    protected_calls = [
        node.lineno
        for node in ast.walk(worker)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "_live_reference_identity"
    ]
    live_output_subscripts = [
        node.lineno
        for node in ast.walk(worker)
        if isinstance(node, ast.Subscript)
        and isinstance(node.slice, ast.Constant)
        and node.slice.value == "output_root"
    ]
    live_settings_calls = [
        node.lineno
        for node in ast.walk(worker)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "_settings_from_config"
        and node.args
        and isinstance(node.args[0], ast.Name)
        and node.args[0].id == "AUTHORIZED_ROOT"
    ]
    assert len(protected_calls) == 2
    assert live_output_subscripts
    assert len(live_settings_calls) == 1
    assert all(
        line > rehearsal_pass_line
        for line in protected_calls + live_output_subscripts + live_settings_calls
    )
    worker_text = _source_segment(source, worker)
    assert worker_text.count("deps = _dependencies()") == 1
    validate_plan_text = _source_segment(source, _function(tree, "_validate_plan"))
    assert 'plan["output_root"], label="output_root", inspect=False' in validate_plan_text


def test_pending_root_readback_is_the_only_success_terminal_semantics(
    entry: ModuleType,
) -> None:
    plan = {"action_id": ACTION_ID, "reproduction_id": REPRODUCTION_ID}
    terminal = entry._terminal_value(
        plan,
        status="PASS_CANDIDATE_PENDING_ROOT_READBACK",
        stage="COMPLETE",
        reason_code=None,
        consumed=True,
        worker_returncode=0,
        worker_result={"path": "build/worker-result.json", "bytes": 1, "sha256": HASH_A},
        commands=[],
    )
    assert tuple(terminal) == entry.TERMINAL_KEYS
    assert terminal["status"] == "PASS_CANDIDATE_PENDING_ROOT_READBACK"
    assert terminal["status"] != "PASS"
    assert terminal["authority_disposition"] == "CONSUMED"
    assert terminal["output_disposition"] == "RETAINED_CANDIDATE"
    assert terminal["failure_material_disposition"] == "PENDING_ROOT_READBACK"
    assert terminal["cleanup_disposition"] == "NO_AUTOMATIC_DELETION"
    assert terminal["retry_disposition"] == "NO_AUTOMATIC_RETRY"

    source, tree = _source_and_tree()
    publisher = _function(tree, "_publish_terminal")
    publisher_text = _source_segment(source, publisher)
    assert 'f"{path.name}.pending"' in publisher_text
    write_lines = [
        node.lineno
        for node in ast.walk(publisher)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "_write_new"
    ]
    rename_lines = [
        node.lineno
        for node in ast.walk(publisher)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "rename"
    ]
    readback_lines = [
        node.lineno
        for node in ast.walk(publisher)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "_read_exact_file"
    ]
    assert len(write_lines) == len(rename_lines) == len(readback_lines) == 1
    assert write_lines[0] < rename_lines[0] < readback_lines[0]
    controller_text = _source_segment(source, _function(tree, "_controller_inner"))
    assert 'status="PASS_CANDIDATE_PENDING_ROOT_READBACK"' in controller_text
    assert 'status="PASS"' not in controller_text


def test_partition_path_is_exactly_bound_before_partition_read(
    entry: ModuleType,
    disposable_root: Path,
) -> None:
    root = disposable_root / "project"
    directory = root / "data/silver/snapshot"
    reads: list[Path] = []
    manifest = SimpleNamespace(
        partitions=[SimpleNamespace(path="data/silver/other/observations.parquet")]
    )
    deps = {
        "safe_read_bytes": lambda path, _root: reads.append(path) or b"unexpected",
        "load_silver_snapshot_manifest": lambda _path, _root: (manifest, HASH_A),
        "read_observation_table": lambda _payload: None,
        "QualityManifest": object,
        "RunManifest": object,
        "canonical_manifest_bytes": lambda _value: b"",
    }
    _assert_fault(
        entry,
        "SILVER_PARTITION_PATH_REFUSED",
        lambda: entry._load_silver_bundle(root, directory, deps),
    )
    assert reads == []


class _SchemaBytes:
    def to_pybytes(self) -> bytes:
        return b"focused-schema"


class _Schema:
    def serialize(self) -> _SchemaBytes:
        return _SchemaBytes()


class _Table:
    def __init__(self, rows: Sequence[dict[str, object]]) -> None:
        self.schema = _Schema()
        self._rows = list(rows)

    def to_pylist(self) -> list[dict[str, object]]:
        return copy.deepcopy(self._rows)


class _DecisionManifest:
    def __init__(self, payload: dict[str, object], **attributes: object) -> None:
        self._mapping = payload
        for name, value in attributes.items():
            setattr(self, name, value)

    def model_dump(self, *, mode: str) -> dict[str, object]:
        assert mode == "json"
        return copy.deepcopy(self._mapping)


class _SupportType:
    def __init__(self, values: Mapping[bytes, object]) -> None:
        self._values = values

    def model_validate_json(self, payload: bytes, *, strict: bool) -> object:
        assert strict is False
        return self._values[payload]


def _support_bundle_dependencies(
    root: Path,
    directory: Path,
    *,
    quality_snapshot_id: str = "silver-focused",
) -> dict[str, object]:
    quality_bytes = b'{"kind":"quality"}\n'
    run_bytes = b'{"kind":"run"}\n'
    partition_bytes = b"physical parquet placeholder"
    manifest = SimpleNamespace(
        partitions=[
            SimpleNamespace(
                path=(directory / "observations.parquet").relative_to(root).as_posix()
            )
        ],
        quality_manifest_id="quality-focused",
        snapshot_id="silver-focused",
        run_id="run-focused",
    )
    quality = _DecisionManifest(
        {
            "quality_manifest_id": "quality-focused",
            "snapshot_id": quality_snapshot_id,
            "run_id": "run-focused",
        },
        quality_manifest_id="quality-focused",
        snapshot_id=quality_snapshot_id,
        run_id="run-focused",
        _payload=quality_bytes,
    )
    run = _DecisionManifest(
        {
            "run_id": "run-focused",
            "output_snapshot_id": "silver-focused",
        },
        run_id="run-focused",
        output_snapshot_id="silver-focused",
        _payload=run_bytes,
    )
    payloads = {
        directory / "observations.parquet": partition_bytes,
        directory / "manifests/quality.json": quality_bytes,
        directory / "manifests/run.json": run_bytes,
    }

    def safe_read(path: Path, governed_root: Path) -> bytes:
        assert governed_root == root
        return payloads[path]

    return {
        "safe_read_bytes": safe_read,
        "load_silver_snapshot_manifest": lambda _path, _root: (manifest, HASH_A),
        "read_observation_table": lambda payload: (
            _Table([{"symbol": "XLK", "close": Decimal("101.25")}])
            if payload == partition_bytes
            else None
        ),
        "QualityManifest": _SupportType({quality_bytes: quality}),
        "RunManifest": _SupportType({run_bytes: run}),
        "canonical_manifest_bytes": lambda value: value._payload,
    }


def test_quality_and_run_are_retained_as_baseline_decision_inputs(
    entry: ModuleType,
    disposable_root: Path,
) -> None:
    root = disposable_root / "project"
    directory = root / "data/silver/snapshot"
    deps = _support_bundle_dependencies(root, directory)
    bundle = entry._load_silver_bundle(root, directory, deps)
    assert set(bundle) == {
        "directory",
        "manifest",
        "manifest_sha256",
        "quality",
        "quality_sha256",
        "run",
        "run_sha256",
        "partition",
        "rows",
        "schema_sha256",
    }
    assert bundle["quality"] == {
        "quality_manifest_id": "quality-focused",
        "snapshot_id": "silver-focused",
        "run_id": "run-focused",
    }
    assert bundle["run"] == {
        "run_id": "run-focused",
        "output_snapshot_id": "silver-focused",
    }
    assert bundle["quality_sha256"] == hashlib.sha256(b'{"kind":"quality"}\n').hexdigest().upper()
    assert bundle["run_sha256"] == hashlib.sha256(b'{"kind":"run"}\n').hexdigest().upper()

    inconsistent = _support_bundle_dependencies(
        root,
        directory,
        quality_snapshot_id="different-snapshot",
    )
    _assert_fault(
        entry,
        "MANIFEST_CROSS_BINDING_REFUSED",
        lambda: entry._load_silver_bundle(root, directory, inconsistent),
    )


def _accepted_reference_identity(entry: ModuleType) -> dict[str, object]:
    return {
        "raw": {
            "file_count": entry.RAW_FILE_COUNT,
            "byte_total": entry.RAW_BYTE_TOTAL,
            "aggregate_sha256": entry.RAW_AGGREGATE_SHA256,
        },
        "silver": {
            "manifest_sha256": entry.ACCEPTED_SILVER_MANIFEST_SHA256,
            "quality_manifest_sha256": "B" * 64,
            "run_manifest_sha256": "C" * 64,
            "partition_bytes": entry.ACCEPTED_SILVER_PARTITION_BYTES,
            "partition_sha256": entry.ACCEPTED_SILVER_PARTITION_SHA256,
            "record_count": entry.ACCEPTED_RECORD_COUNT,
            "schema_sha256": "D" * 64,
        },
    }


def _accepted_live_physical_hashes() -> dict[str, object]:
    return {
        "accepted_quality_manifest_sha256": "B" * 64,
        "accepted_run_manifest_sha256": "C" * 64,
    }


@pytest.mark.parametrize(
    "field",
    ["quality_manifest_sha256", "run_manifest_sha256"],
)
def test_reference_identity_requires_exact_quality_and_run_hashes(
    entry: ModuleType,
    field: str,
) -> None:
    reference = _accepted_reference_identity(entry)
    assert entry._validate_reference_identity(reference, label="reference") == reference
    silver = reference["silver"]
    assert isinstance(silver, dict)
    silver[field] = "not-a-sha256"
    _assert_fault(
        entry,
        "WORKER_RESULT_HASH_REFUSED",
        lambda: entry._validate_reference_identity(reference, label="reference"),
    )


@pytest.mark.parametrize(
    "field",
    ["quality_manifest_sha256", "run_manifest_sha256"],
)
def test_post_read_quality_or_run_drift_is_refused(
    entry: ModuleType,
    field: str,
) -> None:
    before = _accepted_reference_identity(entry)
    after = copy.deepcopy(before)
    after_silver = after["silver"]
    assert isinstance(after_silver, dict)
    after_silver[field] = "E" * 64
    _assert_fault(
        entry,
        "WORKER_REFERENCE_DRIFT_REFUSED",
        lambda: entry._validate_live_reference_binding(
            before,
            after,
            _accepted_live_physical_hashes(),
        ),
    )


@pytest.mark.parametrize(
    "field",
    ["accepted_quality_manifest_sha256", "accepted_run_manifest_sha256"],
)
def test_controller_refuses_live_quality_or_run_cross_binding_mismatch(
    entry: ModuleType,
    field: str,
) -> None:
    reference = _accepted_reference_identity(entry)
    live_hashes = _accepted_live_physical_hashes()
    live_hashes[field] = "E" * 64
    _assert_fault(
        entry,
        "WORKER_LIVE_CROSS_BINDING_REFUSED",
        lambda: entry._validate_live_reference_binding(
            reference,
            copy.deepcopy(reference),
            live_hashes,
        ),
    )
    source, tree = _source_and_tree()
    validator = _source_segment(source, _function(tree, "_validate_worker_pass_result"))
    assert "_validate_live_reference_binding(before, after, live_equivalence)" in validator


class _Manifest:
    def __init__(
        self,
        payload: dict[str, object],
        *,
        parent_snapshot_id: str,
        parent_snapshot_manifest_sha256: str,
    ) -> None:
        self._payload = payload
        self.parent_snapshot_id = parent_snapshot_id
        self.parent_snapshot_manifest_sha256 = parent_snapshot_manifest_sha256

    def model_dump(self, *, mode: str) -> dict[str, object]:
        assert mode == "json"
        return copy.deepcopy(self._payload)


def _bundle_pair() -> tuple[dict[str, object], dict[str, object]]:
    rows = [
        {
            "symbol": "XLK",
            "session": date(2026, 8, 28),
            "close": Decimal("101.25"),
            "run_id": "accepted-run",
            "processing_time": datetime(2026, 9, 1, 12, tzinfo=UTC),
            "created_at": datetime(2026, 9, 1, 12, 1, tzinfo=UTC),
        },
        {
            "symbol": "XLF",
            "session": date(2026, 8, 28),
            "close": Decimal("99.50"),
            "run_id": "accepted-run",
            "processing_time": datetime(2026, 9, 1, 12, tzinfo=UTC),
            "created_at": datetime(2026, 9, 1, 12, 1, tzinfo=UTC),
        },
    ]
    reproduced_rows = copy.deepcopy(list(reversed(rows)))
    for row in reproduced_rows:
        row["run_id"] = "reproduced-run"
        row["processing_time"] = datetime(2026, 9, 2, 12, tzinfo=UTC)
        row["created_at"] = datetime(2026, 9, 2, 12, 1, tzinfo=UTC)
    common = {
        "snapshot_id": "silver-snapshot",
        "parent_snapshot_id": "raw-snapshot",
        "parent_snapshot_manifest_sha256": HASH_A,
        "partitions": [
            {
                "path": "data/silver/accepted/observations.parquet",
                "sha256": "B" * 64,
                "byte_count": 100,
                "record_count": 2,
                "min_event_time": "2026-08-28T20:00:00Z",
                "max_event_time": "2026-08-28T20:00:00Z",
            }
        ],
        "quality_state": "WARN",
    }
    accepted_payload = {
        **common,
        "code_identity": "accepted",
        "configuration_fingerprint": "accepted-config",
        "created_at": "2026-09-01T12:01:00Z",
        "quality_manifest_id": "quality-accepted",
        "run_id": "accepted-run",
    }
    reproduced_payload = copy.deepcopy(accepted_payload)
    reproduced_payload.update(
        {
            "code_identity": "reproduced",
            "configuration_fingerprint": "reproduced-config",
            "created_at": "2026-09-02T12:01:00Z",
            "quality_manifest_id": "quality-reproduced",
            "run_id": "reproduced-run",
        }
    )
    reproduced_partition = reproduced_payload["partitions"]
    assert isinstance(reproduced_partition, list)
    assert isinstance(reproduced_partition[0], dict)
    reproduced_partition[0].update(
        {
            "path": "data/silver/reproduced/observations.parquet",
            "sha256": "C" * 64,
            "byte_count": 120,
        }
    )
    accepted_quality = {
        "schema_version": "mrie.quality_manifest.v1",
        "contract_version": "mrie.contracts.v1",
        "quality_rule_version": "mrie.quality.v1",
        "quality_manifest_id": "quality-accepted",
        "run_id": "accepted-run",
        "snapshot_id": "silver-snapshot",
        "evaluated_at": "2026-09-01T12:00:00Z",
        "data_cutoff_at": "2026-08-31T23:59:59Z",
        "scope": {
            "dataset": "silver",
            "fields": ["close"],
            "instruments": ["XLF", "XLK"],
            "session_dates": ["2026-08-28"],
        },
        "expected_record_count": 2,
        "observed_record_count": 2,
        "disposition_counts": {
            "ACCEPT": 2,
            "ACCEPT_WITH_WARNING": 0,
            "QUARANTINE": 0,
            "REJECT": 0,
        },
        "flag_counts": {},
        "rule_results": [
            {
                "rule_id": "coverage",
                "status": "PASS",
                "affected_count": 0,
                "details": {
                    "summary": "complete",
                    "affected_symbols": [],
                    "affected_session_dates": [],
                    "metrics": {"observed": 2},
                },
            }
        ],
        "thresholds_fingerprint": "quality-thresholds-v1",
        "exceptions": [],
        "final_state": "PASS",
    }
    reproduced_quality = copy.deepcopy(accepted_quality)
    reproduced_quality.update(
        {
            "quality_manifest_id": "quality-reproduced",
            "run_id": "reproduced-run",
            "evaluated_at": "2026-09-02T12:00:00Z",
        }
    )
    accepted_run = {
        "schema_version": "mrie.run_manifest.v1",
        "contract_version": "mrie.contracts.v1",
        "quality_rule_version": "mrie.quality.v1",
        "run_id": "accepted-run",
        "experiment_id": None,
        "started_at": "2026-09-01T11:00:00Z",
        "completed_at": "2026-09-01T12:01:00Z",
        "data_cutoff_at": "2026-08-31T23:59:59Z",
        "decision_eligible_at": "2026-09-01T00:00:00Z",
        "code_identity": "accepted",
        "configuration_fingerprint": "accepted-config",
        "dependency_lock_sha256": HASH_A,
        "warehouse_schema_version": 1,
        "command_identity": "mrie normalize",
        "deterministic_seed": None,
        "input_source_manifest_ids": ["source-xlf", "source-xlk"],
        "output_snapshot_id": "silver-snapshot",
        "status": "COMPLETE",
        "validation_summary": {
            "expected_instrument_count": 2,
            "complete_source_manifest_count": 2,
            "partial_source_manifest_count": 0,
            "failed_source_manifest_count": 0,
            "invalid_source_manifest_count": 0,
            "warning_count": 0,
        },
        "created_at": "2026-09-01T12:01:00Z",
    }
    reproduced_run = copy.deepcopy(accepted_run)
    reproduced_run.update(
        {
            "run_id": "reproduced-run",
            "started_at": "2026-09-02T11:00:00Z",
            "completed_at": "2026-09-02T12:01:00Z",
            "code_identity": "reproduced",
            "configuration_fingerprint": "reproduced-config",
            "created_at": "2026-09-02T12:01:00Z",
        }
    )
    accepted = {
        "rows": rows,
        "manifest": _Manifest(
            accepted_payload,
            parent_snapshot_id="raw-snapshot",
            parent_snapshot_manifest_sha256=HASH_A,
        ),
        "manifest_sha256": "D" * 64,
        "partition": b"accepted physical bytes",
        "schema_sha256": "E" * 64,
        "quality": accepted_quality,
        "quality_sha256": "1" * 64,
        "run": accepted_run,
        "run_sha256": "3" * 64,
    }
    reproduced = {
        "rows": reproduced_rows,
        "manifest": _Manifest(
            reproduced_payload,
            parent_snapshot_id="raw-snapshot",
            parent_snapshot_manifest_sha256=HASH_A,
        ),
        "manifest_sha256": "F" * 64,
        "partition": b"reproduced physical bytes",
        "schema_sha256": "E" * 64,
        "quality": reproduced_quality,
        "quality_sha256": "2" * 64,
        "run": reproduced_run,
        "run_sha256": "4" * 64,
    }
    return accepted, reproduced


def test_stable_comparison_projects_only_the_frozen_volatile_fields(
    entry: ModuleType,
) -> None:
    accepted, reproduced = _bundle_pair()
    result = entry._compare_bundles(accepted, reproduced, expected_count=2)
    assert set(result) == set(entry.STABLE_EQUIVALENCE_KEYS)
    assert result["result"] == "STABLE_EQUIVALENCE_CONFIRMED"
    assert result["schema_equal"] is True
    assert result["stable_rows_equal"] is True
    assert result["stable_manifest_equal"] is True
    assert result["quality_decisions_equal"] is True
    assert result["run_decisions_equal"] is True
    assert result["coverage_equal"] is True
    assert result["parent_raw_identity_equal"] is True
    assert result["physical_partition_hashes_equal"] is False
    assert result["row_volatile_fields"] == list(entry.ROW_VOLATILE_FIELDS)
    assert result["manifest_volatile_fields"] == list(
        entry.MANIFEST_VOLATILE_FIELDS
    )
    assert result["partition_volatile_fields"] == list(
        entry.PARTITION_VOLATILE_FIELDS
    )
    assert result["quality_volatile_fields"] == list(entry.QUALITY_VOLATILE_FIELDS)
    assert result["run_volatile_fields"] == list(entry.RUN_VOLATILE_FIELDS)
    assert (
        result["accepted_stable_quality_sha256"]
        == result["reproduced_stable_quality_sha256"]
    )
    assert (
        result["accepted_stable_run_sha256"]
        == result["reproduced_stable_run_sha256"]
    )
    assert (
        result["accepted_quality_manifest_sha256"]
        != result["reproduced_quality_manifest_sha256"]
    )
    assert (
        result["accepted_run_manifest_sha256"]
        != result["reproduced_run_manifest_sha256"]
    )


def test_stable_comparison_refuses_semantic_row_schema_quality_or_run_change(
    entry: ModuleType,
) -> None:
    accepted, reproduced = _bundle_pair()
    rows = reproduced["rows"]
    assert isinstance(rows, list) and isinstance(rows[0], dict)
    rows[0]["close"] = Decimal("500.00")
    _assert_fault(
        entry,
        "STABLE_EQUIVALENCE_REFUSED",
        lambda: entry._compare_bundles(accepted, reproduced, expected_count=2),
    )
    accepted, reproduced = _bundle_pair()
    quality = reproduced["quality"]
    assert isinstance(quality, dict)
    quality["thresholds_fingerprint"] = "changed-thresholds"
    _assert_fault(
        entry,
        "STABLE_EQUIVALENCE_REFUSED",
        lambda: entry._compare_bundles(accepted, reproduced, expected_count=2),
    )
    accepted, reproduced = _bundle_pair()
    run = reproduced["run"]
    assert isinstance(run, dict)
    run["dependency_lock_sha256"] = "0" * 64
    _assert_fault(
        entry,
        "STABLE_EQUIVALENCE_REFUSED",
        lambda: entry._compare_bundles(accepted, reproduced, expected_count=2),
    )


@pytest.mark.parametrize(
    ("field", "replacement"),
    [
        ("schema_version", "mrie.quality_manifest.v2"),
        ("contract_version", "mrie.contracts.v2"),
        ("quality_rule_version", "mrie.quality.v2"),
        ("snapshot_id", "different-snapshot"),
        ("data_cutoff_at", "2026-08-30T23:59:59Z"),
        ("scope", {"dataset": "changed"}),
        ("expected_record_count", 3),
        ("observed_record_count", 3),
        ("disposition_counts", {"ACCEPT": 1}),
        ("flag_counts", {"CHANGED": 1}),
        ("rule_results", []),
        ("thresholds_fingerprint", "changed-thresholds"),
        ("exceptions", [{"exception_id": "changed"}]),
        ("final_state", "WARN"),
    ],
)
def test_quality_comparison_refuses_every_mandatory_decision_group(
    entry: ModuleType,
    field: str,
    replacement: object,
) -> None:
    accepted, reproduced = _bundle_pair()
    quality = reproduced["quality"]
    assert isinstance(quality, dict)
    quality[field] = replacement
    _assert_fault(
        entry,
        "STABLE_EQUIVALENCE_REFUSED",
        lambda: entry._compare_bundles(accepted, reproduced, expected_count=2),
    )


@pytest.mark.parametrize(
    ("field", "replacement"),
    [
        ("schema_version", "mrie.run_manifest.v2"),
        ("contract_version", "mrie.contracts.v2"),
        ("quality_rule_version", "mrie.quality.v2"),
        ("experiment_id", "changed-experiment"),
        ("data_cutoff_at", "2026-08-30T23:59:59Z"),
        ("decision_eligible_at", "2026-08-31T00:00:00Z"),
        ("dependency_lock_sha256", "0" * 64),
        ("warehouse_schema_version", 2),
        ("command_identity", "changed command"),
        ("deterministic_seed", 99),
        ("input_source_manifest_ids", ["changed-source"]),
        ("output_snapshot_id", "different-snapshot"),
        ("status", "FAILED"),
        ("validation_summary", {"warning_count": 1}),
    ],
)
def test_run_comparison_refuses_every_mandatory_decision_group(
    entry: ModuleType,
    field: str,
    replacement: object,
) -> None:
    accepted, reproduced = _bundle_pair()
    run = reproduced["run"]
    assert isinstance(run, dict)
    run[field] = replacement
    _assert_fault(
        entry,
        "STABLE_EQUIVALENCE_REFUSED",
        lambda: entry._compare_bundles(accepted, reproduced, expected_count=2),
    )


def test_stable_result_validator_requires_manifest_decisions_and_hash_evidence(
    entry: ModuleType,
) -> None:
    accepted, reproduced = _bundle_pair()
    result = entry._compare_bundles(accepted, reproduced, expected_count=2)
    assert entry._validate_stable_equivalence(
        result,
        label="focused",
        expected_count=2,
    ) == result

    for key in ("quality_decisions_equal", "run_decisions_equal"):
        altered = copy.deepcopy(result)
        altered[key] = False
        _assert_fault(
            entry,
            "WORKER_EQUIVALENCE_REFUSED",
            lambda altered=altered: entry._validate_stable_equivalence(
                altered,
                label="focused",
                expected_count=2,
            ),
        )

    for key in ("quality_volatile_fields", "run_volatile_fields"):
        altered = copy.deepcopy(result)
        observed = altered[key]
        assert isinstance(observed, list)
        altered[key] = [*observed, "broadened"]
        _assert_fault(
            entry,
            "WORKER_EQUIVALENCE_REFUSED",
            lambda altered=altered: entry._validate_stable_equivalence(
                altered,
                label="focused",
                expected_count=2,
            ),
        )

    for key in (
        "reproduced_stable_quality_sha256",
        "reproduced_stable_run_sha256",
    ):
        altered = copy.deepcopy(result)
        altered[key] = "0" * 64
        _assert_fault(
            entry,
            "WORKER_STABLE_HASH_REFUSED",
            lambda altered=altered: entry._validate_stable_equivalence(
                altered,
                label="focused",
                expected_count=2,
            ),
        )

    for key in (
        "accepted_stable_quality_sha256",
        "reproduced_stable_quality_sha256",
        "accepted_stable_run_sha256",
        "reproduced_stable_run_sha256",
    ):
        altered = copy.deepcopy(result)
        altered[key] = "not-a-hash"
        _assert_fault(
            entry,
            "WORKER_RESULT_HASH_REFUSED",
            lambda altered=altered: entry._validate_stable_equivalence(
                altered,
                label="focused",
                expected_count=2,
            ),
        )
    accepted, reproduced = _bundle_pair()
    reproduced["schema_sha256"] = "0" * 64
    _assert_fault(
        entry,
        "STABLE_EQUIVALENCE_REFUSED",
        lambda: entry._compare_bundles(accepted, reproduced, expected_count=2),
    )


def test_create_once_write_preserves_first_exact_bytes(
    entry: ModuleType,
    disposable_root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(entry, "AUTHORIZED_ROOT", disposable_root)
    target = disposable_root / "build/evidence/terminal.json"
    first = b'{"status":"PASS_CANDIDATE_PENDING_ROOT_READBACK"}\n'
    identity = entry._write_new(target, first, label="focused_terminal")
    assert identity == {
        "path": "build/evidence/terminal.json",
        "bytes": len(first),
        "sha256": hashlib.sha256(first).hexdigest().upper(),
    }
    _assert_fault(
        entry,
        "CREATE_ONCE_COLLISION",
        lambda: entry._write_new(target, b"replacement\n", label="focused_terminal"),
    )
    assert target.read_bytes() == first


def test_sanitized_environment_is_in_root_and_mode_specific(
    entry: ModuleType,
    disposable_root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(entry, "AUTHORIZED_ROOT", disposable_root)
    monkeypatch.setattr(
        entry.os,
        "environ",
        {
            "SYSTEMROOT": r"C:\Windows",
            "WINDIR": r"C:\Windows",
            "PATH": "must-not-pass",
            "PYTHONPATH": "must-not-pass",
            "PIP_INDEX_URL": "https://private.invalid/simple",
            "AWS_SECRET_ACCESS_KEY": "must-not-pass",
        },
    )
    offline = entry._sanitized_environment(
        allow_network=False,
        ambient_root=disposable_root / "offline",
    )
    online = entry._sanitized_environment(
        allow_network=True,
        ambient_root=disposable_root / "online",
    )
    for name in ("PATH", "PYTHONPATH", "PIP_INDEX_URL", "AWS_SECRET_ACCESS_KEY"):
        assert name not in offline
        assert name not in online
    assert offline["HTTP_PROXY"] == "http://127.0.0.1:9"
    assert offline["HTTPS_PROXY"] == "http://127.0.0.1:9"
    assert offline["ALL_PROXY"] == "http://127.0.0.1:9"
    assert online["HTTP_PROXY"] == ""
    assert online["HTTPS_PROXY"] == ""
    assert online["ALL_PROXY"] == ""
    for environment, root in (
        (offline, disposable_root / "offline"),
        (online, disposable_root / "online"),
    ):
        for name in ("TEMP", "TMP", "TMPDIR", "HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA"):
            assert Path(environment[name]).is_relative_to(root)


def test_run_command_retains_exact_argv_exit_code_and_closed_captures(
    entry: ModuleType,
    disposable_root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(entry, "AUTHORIZED_ROOT", disposable_root)
    captured: dict[str, object] = {}
    exit_close_code = 0xC000013A

    class FakeStream:
        def __init__(self, descriptor: int) -> None:
            self.descriptor = descriptor
            self.closed = False

        def fileno(self) -> int:
            return self.descriptor

        def close(self) -> None:
            self.closed = True

    class FakePopen:
        def __init__(self, argv: list[str], **kwargs: object) -> None:
            captured["argv"] = argv
            captured.update(kwargs)
            self.stdout = FakeStream(101)
            self.stderr = FakeStream(102)
            self.returncode = exit_close_code

        def poll(self) -> int:
            return self.returncode

    chunks = {
        101: iter((b"bounded stdout", b"")),
        102: iter((b"bounded stderr", b"")),
    }
    ticks = iter((100.0, 100.1, 100.25))
    monkeypatch.setattr(entry.subprocess, "Popen", FakePopen)
    monkeypatch.setattr(entry.os, "read", lambda descriptor, _size: next(chunks[descriptor]))
    monkeypatch.setattr(entry.os, "set_blocking", lambda _descriptor, _value: None)
    monkeypatch.setattr(entry.time, "monotonic", lambda: next(ticks))
    monkeypatch.setattr(
        entry,
        "_sanitized_environment",
        lambda *, allow_network, ambient_root: {
            "NETWORK": "YES" if allow_network else "NO",
            "AMBIENT": str(ambient_root),
        },
    )
    argv = [str(disposable_root / "python.exe"), "-I", "-m", "pip", "check"]
    result = entry._run_command(
        argv,
        label="focused-command",
        cwd=disposable_root,
        deadline=110.0,
        capture_limit=1_024,
        allow_network=False,
        ambient_root=disposable_root / "ambient",
        capture_root=disposable_root / "captures",
    )
    assert result.argv == tuple(argv)
    assert result.returncode == exit_close_code
    assert result.termination == "EXITED"
    assert result.capture_handles_closed is True
    assert result.stdout_bytes == len(b"bounded stdout")
    assert result.stderr_bytes == len(b"bounded stderr")
    assert result.stdout_sha256 == hashlib.sha256(b"bounded stdout").hexdigest().upper()
    assert result.stderr_sha256 == hashlib.sha256(b"bounded stderr").hexdigest().upper()
    assert result.elapsed_seconds == pytest.approx(0.25)
    assert captured["argv"] == argv
    assert captured["cwd"] == disposable_root
    assert captured["stdin"] is entry.subprocess.DEVNULL
    assert captured["stdout"] is entry.subprocess.PIPE
    assert captured["stderr"] is entry.subprocess.PIPE
    assert captured["shell"] is False
    assert captured["close_fds"] is True


def test_failure_contract_retains_material_and_prohibits_retry(
    entry: ModuleType,
) -> None:
    fault = entry.ReproductionFault(
        "WORKER_FAILED",
        "WORKER",
        "worker refused",
        authority_consumed=True,
    )
    record = entry._failure_record(fault, mode=entry.PUBLIC_MODE)
    assert record == {
        "schema": "mrie.phase3d.silver_reproduction_successor.refusal.v1",
        "status": "REFUSED",
        "mode": entry.PUBLIC_MODE,
        "stage": "WORKER",
        "reason_code": "WORKER_FAILED",
        "authority_disposition": "CONSUMED_OR_UNPROVABLE",
        "output_disposition": "RETAINED_IF_MATERIALIZED",
        "failure_material_disposition": "IMMUTABLE_REVIEW_REQUIRED",
        "cleanup_disposition": "NO_AUTOMATIC_DELETION",
        "retry_disposition": "NO_AUTOMATIC_RETRY",
    }
    _, tree = _source_and_tree()
    destructive = {"rmtree", "unlink", "remove", "removedirs", "rmdir"}
    for function_name in ("_controller_inner", "_controller", "_worker"):
        function = _function(tree, function_name)
        assert not [
            node
            for node in ast.walk(function)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr in destructive
        ]


def test_runtime_probe_has_four_exact_ordered_literal_candidates() -> None:
    source = _probe_text()
    definitions = source[
        source.index("$CandidateDefinitions =") : source.index(
            "function Get-DeepestException"
        )
    ]
    assert re.findall(r"^\s*ordinal = ([1-4])$", definitions, re.MULTILINE) == [
        "1",
        "2",
        "3",
        "4",
    ]
    assert re.findall(r'^\s*path = "([^"]+)"$', definitions, re.MULTILINE) == [
        r"C:\Users\Michael\AppData\Local\Programs\Python\Python312\python.exe",
        r"C:\Program Files\Python312\python.exe",
        r"C:\Program Files\Python 3.12\python.exe",
        r"C:\Python312\python.exe",
    ]
    assert re.findall(r'^\s+"(C:\\[^"]*)",?$', definitions, re.MULTILINE) == [
        "C:\\",
        r"C:\Users",
        r"C:\Users\Michael",
        r"C:\Users\Michael\AppData",
        r"C:\Users\Michael\AppData\Local",
        r"C:\Users\Michael\AppData\Local\Programs",
        r"C:\Users\Michael\AppData\Local\Programs\Python",
        r"C:\Users\Michael\AppData\Local\Programs\Python\Python312",
        "C:\\",
        r"C:\Program Files",
        r"C:\Program Files\Python312",
        "C:\\",
        r"C:\Program Files",
        r"C:\Program Files\Python 3.12",
        "C:\\",
        r"C:\Python312",
    ]
    candidate_projection = source[
        source.index("$candidatePaths =") : source.index("$candidateListBytes =")
    ]
    assert re.findall(r"\$CandidateDefinitions\[([0-3])\]\[\"path\"\]", candidate_projection) == [
        "0",
        "1",
        "2",
        "3",
    ]


def test_runtime_probe_consumption_gate_is_canonical_and_precedes_contact() -> None:
    source = _probe_text()
    schema_start = source.index("$consumptionPattern =")
    schema_end = source.index("$parsedConsumedAt =")
    schema_gate = source[schema_start:schema_end]
    timestamp_gate = source.index("$consumptionWindowNowUtc =")
    result_absence_gate = source.index("$earlyResultObservation =")
    candidate_loop = source.index(":CandidateLoop")
    first_candidate_observation = source.index(
        "Get-ExactPathObservation -LiteralPath $ancestor",
        candidate_loop,
    )
    first_candidate_open = source.index(
        "$measurement = Open-AndMeasureCandidate",
        candidate_loop,
    )
    assert schema_start < schema_end < timestamp_gate < result_absence_gate < candidate_loop
    assert result_absence_gate < first_candidate_observation < first_candidate_open
    expected_fields = (
        "action_id",
        "automatic_retry",
        "consumed_at_utc",
        "consumption_point",
        "mode",
        "schema",
    )
    field_positions = [schema_gate.index(f'"{field}') for field in expected_fields]
    assert field_positions == sorted(field_positions)
    assert schema_gate.count('\":') == len(expected_fields)
    assert '"automatic_retry":false' in schema_gate
    assert "\\A\\{" in schema_gate
    assert "\\}\\n\\z" in schema_gate
    assert "if (-not $consumptionMatch.Success)" in schema_gate
    for literal in (
        "$ActionId",
        "$ConsumptionPoint",
        "$PublicMode",
        "$ConsumptionSchema",
    ):
        assert f"[System.Text.RegularExpressions.Regex]::Escape({literal})" in source
    assert "[System.TimeSpan]::FromHours(12)" in source
    assert "$parsedConsumedAt -gt $consumptionWindowNowUtc" in source
    assert "$parsedConsumedAt -lt $consumptionWindowFloorUtc" in source
    result_preflight = source[result_absence_gate:candidate_loop]
    assert '$earlyResultObservation["state"] -ne "ABSENT"' in result_preflight
    assert "before candidate contact" in result_preflight
    assert "$MaximumConsumptionBytes = 100000" in source
    assert "$consumption[\"sha256\"] -cne $ConsumptionSha256" in source


def test_runtime_probe_advances_only_on_absence_and_stops_on_uncertainty() -> None:
    source = _probe_text()
    loop = source[source.index(":CandidateLoop") : source.index("$completedAtUtc =")]
    lines = loop.splitlines()
    continuation_indexes = [
        index for index, line in enumerate(lines) if "continue CandidateLoop" in line
    ]
    assert len(continuation_indexes) == 2
    for index in continuation_indexes:
        context = "\n".join(lines[max(0, index - 8) : index + 1])
        assert '["state"] -eq "ABSENT"' in context
    assert loop.count("continue CandidateLoop") == 2
    for refusal in (
        "ANCESTOR_OBSERVATION_UNPROVED",
        "PRESENT_INELIGIBLE_ANCESTOR",
        "CANDIDATE_OBSERVATION_UNPROVED",
        "PRESENT_INELIGIBLE_CANDIDATE",
        "PRESENT_INELIGIBLE_CANDIDATE_LENGTH",
        "CANDIDATE_OPEN_OR_MEASUREMENT_UNPROVED",
    ):
        assert refusal in loop
    assert loop.count("break CandidateLoop") >= 6
    assert 'fallback = "PROHIBITED_AFTER_ANY_PRESENT_OR_UNPROVED_CANDIDATE"' in source
    assert 'candidate_selection = "ORDERED_FIRST_ELIGIBLE__EXACT_ABSENCE_ADVANCES_ONLY"' in source
    assert '"NOT_PROBED_AFTER_REFUSAL"' in loop


def test_runtime_probe_uses_exact_nonreparse_paths_without_discovery() -> None:
    source = _probe_text()
    assert "[System.IO.File]::GetAttributes($LiteralPath)" in source
    assert "[System.IO.FileAttributes]::ReparsePoint" in source
    assert "Get-ExactPathObservation -LiteralPath $ancestor" in source
    assert "Get-ExactPathObservation -LiteralPath $candidatePath" in source
    assert "Test-DirectoryAttributes -Attributes" in source
    assert "Test-RegularFileAttributes -Attributes" in source
    forbidden_patterns = (
        r"\bGet-ChildItem\b",
        r"\bResolve-Path\b",
        r"\bGet-Command\b",
        r"\bwhere(?:\.exe)?\b",
        r"\$env:PATH\b",
        r"\bGet-CimInstance\b",
        r"\bGet-WmiObject\b",
        r"\bNew-Object\s+-ComObject\b",
        r"\[Microsoft\.Win32\.Registry",
        r"\bInvoke-WebRequest\b",
        r"\bInvoke-RestMethod\b",
        r"\[System\.Net\.",
        r"\bStart-Process\b",
        r"\[System\.Diagnostics\.Process",
        r"\bImport-Module\b",
        r"\bInvoke-Expression\b",
        r"\[System\.IO\.Directory\]::(?:Enumerate|GetFiles|GetDirectories)",
    )
    for pattern in forbidden_patterns:
        assert re.search(pattern, source, re.IGNORECASE) is None
    assert 'path_enumeration = "PROHIBITED_AND_NOT_PERFORMED"' in source
    assert 'registry_wmi_com_contact = "PROHIBITED_AND_NOT_PERFORMED"' in source
    assert 'network_contact = "PROHIBITED_AND_NOT_PERFORMED"' in source


def test_runtime_probe_measurement_is_bounded_and_retains_read_handle() -> None:
    source = _probe_text()
    measurement = source[
        source.index("function Open-AndMeasureCandidate") : source.index(
            "function ConvertTo-CanonicalJsonString"
        )
    ]
    assert "$MaximumCandidateBytes = 100000000" in source
    assert "[System.IO.FileMode]::Open" in measurement
    assert "[System.IO.FileAccess]::Read" in measurement
    assert "[System.IO.FileShare]::Read" in measurement
    assert "[System.IO.FileShare]::Write" not in measurement
    assert "[System.IO.FileShare]::Delete" not in measurement
    assert "$initialLength -gt $MaximumCandidateBytes" in measurement
    assert "$total + $read -gt $MaximumCandidateBytes" in measurement
    assert "$stream.Length -ne $total" in measurement
    assert "handle = $stream" in measurement
    assert "$stream = $null" in measurement
    publish_call = source.index(
        "Publish-CreateOnceResult -LiteralPath $ResultPath"
    )
    assert publish_call < source.index(
        "$selectedHandle.Dispose()",
        source.index("finally {", publish_call),
    )


def test_runtime_probe_publishes_one_verified_result_and_never_launches() -> None:
    source = _probe_text()
    publisher = source[
        source.index("function Publish-CreateOnceResult") : source.index(
            "# The in-root authority directory"
        )
    ]
    assert 'if ($prior["state"] -ne "ABSENT")' in publisher
    assert publisher.count("[System.IO.FileMode]::CreateNew") == 1
    assert publisher.count("[System.IO.FileAccess]::Write") == 1
    assert "[System.IO.FileOptions]::WriteThrough" in publisher
    assert "$stream.Flush($true)" in publisher
    assert publisher.index("$stream.Dispose()") < publisher.index(
        "$readback = Read-BoundedExactFile"
    )
    assert "Test-ByteEquality -Left $Payload -Right $readback[\"payload\"]" in publisher
    assert source.count("Publish-CreateOnceResult") == 2
    assert source.count("[System.IO.FileMode]::CreateNew") == 1
    assert source.count("[System.IO.FileAccess]::Write") == 1
    assert 'runtime_launch = "NOT_PERFORMED"' in source
    assert 'child_process_creation = "PROHIBITED_AND_NOT_PERFORMED"' in source
    assert 'runtime_authentication = "NOT_PERFORMED"' in source
    assert re.search(r"\bStart-Process\b", source, re.IGNORECASE) is None
    assert re.search(r"\.Start\s*\(", source) is None


def test_canonical_json_is_sorted_compact_utf8_with_one_final_lf(
    entry: ModuleType,
) -> None:
    value = {
        "status": "PASS_CANDIDATE_PENDING_ROOT_READBACK",
        "mode": entry.PUBLIC_MODE,
        "details": {"z": 2, "a": 1},
    }
    payload = entry._canonical_json_bytes(value)
    expected = (
        json.dumps(
            value,
            ensure_ascii=False,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
        + b"\n"
    )
    assert payload == expected
    assert payload.endswith(b"\n")
    assert not payload.endswith(b"\n\n")
    assert b"\r" not in payload
    assert json.loads(payload) == value
