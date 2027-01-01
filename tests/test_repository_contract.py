"""Repository-boundary tests for the authorized engineering foundation."""

import ast
import base64
import functools
import json
import re
import subprocess
import sys
import textwrap
import tomllib
from pathlib import Path
from typing import Any, cast

import pytest

from mrie.doctor import DoctorAccessMode, scan_project_tree

ROOT = Path(__file__).resolve().parents[1]
LIVE_RAW_NODEIDS = frozenset(
    {
        "tests/test_evidence_verification.py::test_admitted_raw_evidence_reconciles_on_this_machine",
        "tests/test_evidence_verification.py::test_doctor_raw_inventory_check_on_admitted_root",
    }
)

REQUIRED_FILES = {
    ".editorconfig",
    ".env.example",
    ".gitattributes",
    ".gitignore",
    ".python-version",
    "CHANGELOG.md",
    "config/base.yaml",
    "docs/CURRENT_PHASE.md",
    "docs/PHASE_1_EXECUTION_PLAN.md",
    "docs/adr/0001-python-packaging-and-locking.md",
    "docs/adr/0002-configuration-containment-logging-and-doctor.md",
    "docs/adr/0003-warehouse-migration-foundation.md",
    "docs/adr/0004-phase1-reproduction-and-security-verification.md",
    "docs/manifests/phase0_governance_v1.1.sha256",
    "docs/manifests/phase1a_baseline.sha256",
    "docs/manifests/phase1a_environment.md",
    "docs/manifests/phase3b_dependency_lock.md",
    "docs/manifests/phase1b_acceptance.md",
    "docs/manifests/phase1b_verification.md",
    "docs/manifests/phase1c_acceptance.md",
    "docs/manifests/phase1c_verification.md",
    "docs/manifests/phase1d_verification.md",
    "docs/manifests/phase1b_hardening_verification.md",
    "docs/manifests/phase1b_final_hardening_verification.md",
    "docs/manifests/phase1b_review_corrections_verification.md",
    "pyproject.toml",
    "requirements.lock",
    "scripts/bootstrap.ps1",
    "scripts/check.ps1",
    "scripts/ir_r1_run.py",
    "scripts/reproduce_phase1.ps1",
    "scripts/security_check.ps1",
    "config/sources/yfinance.v1.yaml",
    "src/mrie/__init__.py",
    "src/mrie/__main__.py",
    "src/mrie/cli.py",
    "src/mrie/doctor.py",
    "src/mrie/errors.py",
    "src/mrie/logging_config.py",
    "src/mrie/paths.py",
    "src/mrie/settings.py",
    "src/mrie/warehouse.py",
    "src/mrie/sources/__init__.py",
    "src/mrie/sources/adapter.py",
    "src/mrie/sources/mapping.py",
    "src/mrie/sources/models.py",
    "src/mrie/sources/retry.py",
    "src/mrie/sources/security.py",
    "src/mrie/sources/storage.py",
    "tests/test_sources.py",
    "tests/test_warehouse.py",
}

PROHIBITED_DIRECT_DEPENDENCIES = {
    "fastapi",
    "lightgbm",
    "openai",
    "plotly",
    "pytorch",
    "scikit-learn",
    "statsmodels",
    "streamlit",
    "tensorflow",
    "torch",
    "xgboost",
}


def _is_live_raw_marker(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.Attribute)
        and node.attr == "live_raw"
        and isinstance(node.value, ast.Attribute)
        and node.value.attr == "mark"
        and isinstance(node.value.value, ast.Name)
        and node.value.value.id == "pytest"
    )


def _decorated_live_raw_nodeids(path: Path) -> tuple[dict[str, int], int]:
    """Return exact pytest-style nodes and every AST reference to the live marker."""
    relative = path.relative_to(ROOT).as_posix()
    tree = ast.parse(path.read_bytes(), filename=relative)
    decorated: dict[str, int] = {}

    def visit(body: list[ast.stmt], parents: tuple[str, ...] = ()) -> None:
        for node in body:
            if isinstance(node, ast.ClassDef):
                marker_count = sum(
                    1
                    for decorator in node.decorator_list
                    for child in ast.walk(decorator)
                    if _is_live_raw_marker(child)
                )
                if marker_count:
                    nodeid = "::".join((relative, *parents, node.name))
                    decorated[nodeid] = marker_count
                visit(node.body, (*parents, node.name))
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                marker_count = sum(
                    1
                    for decorator in node.decorator_list
                    for child in ast.walk(decorator)
                    if _is_live_raw_marker(child)
                )
                if marker_count:
                    nodeid = "::".join((relative, *parents, node.name))
                    decorated[nodeid] = marker_count

    visit(tree.body)
    marker_reference_count = sum(1 for node in ast.walk(tree) if _is_live_raw_marker(node))
    return decorated, marker_reference_count


def _normalized_requirement_name(requirement: str) -> str:
    name = re.split(r"[<>=!~;\[ ]", requirement, maxsplit=1)[0]
    return name.casefold().replace("_", "-")


def _powershell_literal_block(security: str, variable_name: str) -> str:
    start_marker = f"${variable_name} = @'\n"
    end_marker = "\n'@"
    _, separator, remainder = security.partition(start_marker)
    assert separator, f"security check contains no {variable_name} block"
    block, separator, _ = remainder.partition(end_marker)
    assert separator, f"security check {variable_name} block is unterminated"
    return block


@functools.cache
def _project_import_inventory_json() -> str:
    result = subprocess.run(
        ["git", "ls-files", "--", "src/mrie"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    inventory = [line for line in result.stdout.splitlines() if line.endswith(".py")]
    assert inventory
    site_root = ROOT / ".venv/Lib/site-packages"
    site_entries = [
        {
            "path": path.relative_to(site_root).as_posix(),
            "directory": path.is_dir(),
        }
        for path in site_root.rglob("*")
    ]
    assert site_entries
    return json.dumps(
        {
            "mrie": inventory,
            "tracked_mrie": inventory,
            "site_packages": site_entries,
        }
    )


def _import_inventory_json(
    *,
    mrie_inventory: list[str] | None = None,
    tracked_mrie_inventory: list[str] | None = None,
    site_package_entries: list[dict[str, object]] | None = None,
) -> str:
    if mrie_inventory is None and tracked_mrie_inventory is None and site_package_entries is None:
        return _project_import_inventory_json()
    effective_mrie_inventory = mrie_inventory or []
    effective_tracked_mrie_inventory = (
        effective_mrie_inventory if tracked_mrie_inventory is None else tracked_mrie_inventory
    )
    return json.dumps(
        {
            "mrie": effective_mrie_inventory,
            "tracked_mrie": effective_tracked_mrie_inventory,
            "site_packages": site_package_entries or [],
        }
    )


def _network_import_scanner() -> str:
    security = (ROOT / "scripts/security_check.ps1").read_text(encoding="utf-8")
    bootstrap = _powershell_literal_block(security, "exactMrieImportBootstrap")
    scanner = _powershell_literal_block(security, "networkImportScannerBody")
    return f"{bootstrap}\n{scanner}"


def _exact_import_bootstrap() -> str:
    security = (ROOT / "scripts/security_check.ps1").read_text(encoding="utf-8")
    return _powershell_literal_block(security, "exactMrieImportBootstrap")


def _python_envelope_bootstrap() -> str:
    security = (ROOT / "scripts/security_check.ps1").read_text(encoding="utf-8")
    return _powershell_literal_block(security, "pythonEnvelopeBootstrap")


def _run_network_import_scanner(
    tmp_path: Path,
    source: str,
    *,
    relative_path: str = "runtime_probe.py",
    relative_argument: bool = False,
) -> subprocess.CompletedProcess[str]:
    probe = tmp_path / relative_path
    probe.parent.mkdir(parents=True, exist_ok=True)
    probe.write_text(textwrap.dedent(source), encoding="utf-8")
    return subprocess.run(
        [
            sys.executable,
            "-B",
            "-c",
            _network_import_scanner(),
            str(ROOT),
            str(tmp_path),
            relative_path if relative_argument else str(probe),
        ],
        cwd=tmp_path if relative_argument else ROOT,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        input=_import_inventory_json(),
    )


def test_required_engineering_foundation_files_exist() -> None:
    missing = sorted(path for path in REQUIRED_FILES if not (ROOT / path).is_file())
    assert missing == []


def test_expected_project_metadata() -> None:
    parsed = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    project = cast(dict[str, Any], parsed["project"])
    assert project["name"] == "market-rotation-intelligence-engine"
    assert project["version"] == "0.1.0a0"
    assert project["requires-python"] == ">=3.12,<3.13"


def test_live_raw_marker_is_limited_to_exact_reviewed_test_nodes() -> None:
    decorated: dict[str, int] = {}
    marker_reference_count = 0
    for path in sorted((ROOT / "tests").rglob("*.py")):
        file_nodes, file_reference_count = _decorated_live_raw_nodeids(path)
        decorated.update(file_nodes)
        marker_reference_count += file_reference_count

    assert frozenset(decorated) == LIVE_RAW_NODEIDS
    assert all(count == 1 for count in decorated.values())
    assert marker_reference_count == len(LIVE_RAW_NODEIDS)


def test_pytest_collects_only_the_exact_reviewed_live_raw_nodes() -> None:
    completed = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q", "-m", "live_raw"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert completed.returncode == 0, completed.stderr
    collected = frozenset(
        line.strip().replace("\\", "/")
        for line in completed.stdout.splitlines()
        if line.strip().startswith("tests") and "::" in line
    )
    assert collected == LIVE_RAW_NODEIDS


def test_legacy_acquire_core_is_a_preinspection_echo_and_exit_tombstone() -> None:
    tree = ast.parse((ROOT / "src/mrie/cli.py").read_bytes(), filename="src/mrie/cli.py")
    function = next(
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "source_acquire_core"
    )
    body = ast.Module(body=function.body, type_ignores=[])
    assert not any(isinstance(node, (ast.Import, ast.ImportFrom)) for node in ast.walk(body))
    calls = {ast.unparse(node.func) for node in ast.walk(body) if isinstance(node, ast.Call)}
    assert calls == {"typer.echo", "typer.Exit"}


def test_no_prohibited_runtime_dependency_is_declared() -> None:
    parsed = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    project = cast(dict[str, Any], parsed["project"])
    dependencies = cast(list[str], project["dependencies"])
    declared = {_normalized_requirement_name(item) for item in dependencies}
    assert declared.isdisjoint(PROHIBITED_DIRECT_DEPENDENCIES)


def test_env_example_contains_no_obvious_secret_or_sensitive_field() -> None:
    content = (ROOT / ".env.example").read_text(encoding="utf-8")
    assignments = [
        line for line in content.splitlines() if line.strip() and not line.lstrip().startswith("#")
    ]
    assert assignments
    for assignment in assignments:
        key, separator, value = assignment.partition("=")
        assert separator == "="
        assert not re.search(r"(?i)(api.?key|brokerage|password|secret|token)", key)
        assert not re.search(r"(?i)(-----BEGIN|sk-[a-z0-9]|password|secret|token)", value)


def test_only_governed_nonprotected_data_artifact_exists() -> None:
    scan = scan_project_tree(ROOT, access_mode=DoctorAccessMode.OFFLINE_NO_PROTECTED_DATA)
    assert ROOT / "data/warehouse/mrie.duckdb" in scan.artifacts
    # Besides the warehouse, only manifested silver or gold artifacts may exist (ADR 0011 6b/6c).
    for artifact in scan.artifacts:
        if artifact != ROOT / "data/warehouse/mrie.duckdb":
            assert artifact.suffix == ".parquet"
            layer = artifact.parent.parent
            assert layer in {ROOT / "data/silver", ROOT / "data/gold"}
            manifest_name = "snapshot.json" if layer == ROOT / "data/silver" else "gold.json"
            assert (artifact.parent / "manifests" / manifest_name).is_file()
    assert scan.errors == ()


def test_governed_database_is_ignored_and_untracked() -> None:
    ignored = subprocess.run(
        ["git", "check-ignore", "--quiet", "--no-index", "--", "data/warehouse/mrie.duckdb"],
        cwd=ROOT,
        check=False,
    )
    tracked = subprocess.run(
        ["git", "ls-files", "--", "data/warehouse/mrie.duckdb"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert ignored.returncode == 0
    assert tracked.stdout.strip() == ""


def test_python_cache_ignores_do_not_hide_windows_extension_modules() -> None:
    ignored_bytecode = subprocess.run(
        [
            "git",
            "check-ignore",
            "--quiet",
            "--no-index",
            "--",
            "src/mrie/__pycache__/probe.pyc",
        ],
        cwd=ROOT,
        check=False,
    )
    ignored_optimized = subprocess.run(
        ["git", "check-ignore", "--quiet", "--no-index", "--", "src/mrie/probe.pyo"],
        cwd=ROOT,
        check=False,
    )
    visible_extension = subprocess.run(
        [
            "git",
            "check-ignore",
            "--quiet",
            "--no-index",
            "--",
            "src/mrie/sources/incremental_run.cp312-win_amd64.pyd",
        ],
        cwd=ROOT,
        check=False,
    )

    assert ignored_bytecode.returncode == 0
    assert ignored_optimized.returncode == 0
    assert visible_extension.returncode == 1
    assert "*.py[cod]" not in (ROOT / ".gitignore").read_text(encoding="utf-8")


def test_source_surface_is_limited_to_checkpoint_1c_modules() -> None:
    expected = {
        "__init__.py",
        "__main__.py",
        "cli.py",
        "doctor.py",
        "errors.py",
        "logging_config.py",
        "paths.py",
        "settings.py",
        "warehouse.py",
    }
    actual = {path.name for path in (ROOT / "src/mrie").glob("*.py")}
    assert actual == expected


def test_only_app1_https_origin_is_permitted() -> None:
    result = subprocess.run(
        ["git", "remote"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if result.stdout.strip():
        assert result.stdout.strip() == "origin"
        for flags in ([], ["--push"]):
            url = subprocess.check_output(
                ["git", "remote", "get-url", *flags, "--all", "origin"], cwd=ROOT, text=True
            )
            matches = url.strip().removesuffix(".git") == (
                "https://github.com/michaelpt123/Self-Learning-Hermes-Stock-Picking-App1"
            )
            assert matches, "Unexpected Git origin"


def test_dependency_contract_matches_the_authorized_phase3a_hash() -> None:
    import hashlib

    lock_hash = hashlib.sha256((ROOT / "requirements.lock").read_bytes()).hexdigest().upper()
    assert lock_hash == "7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E"


def test_phase_1d_reproduction_and_security_scripts_are_fail_closed() -> None:
    bootstrap = (ROOT / "scripts/bootstrap.ps1").read_text(encoding="utf-8")
    reproduction = (ROOT / "scripts/reproduce_phase1.ps1").read_text(encoding="utf-8")
    security = (ROOT / "scripts/security_check.ps1").read_text(encoding="utf-8")
    check = (ROOT / "scripts/check.ps1").read_text(encoding="utf-8")

    assert "--require-hashes" in bootstrap
    assert "--no-cache-dir" in bootstrap
    assert "--isolated" in bootstrap
    assert "https://pypi.org/simple" in bootstrap
    assert "SupportsShouldProcess" in reproduction
    assert "git status --porcelain=v1" in reproduction
    assert ".venv.phase1d-previous" in reproduction
    assert "security_check.ps1" in reproduction
    assert "git log --all" in security
    assert "requirements.lock" in security
    assert "$doctorInvocationArguments = @($projectRoot) + @($doctorBoundaryArgs)" in security
    assert "[switch]$IrI1OfflineVerification" in security
    assert '"--offline-no-protected-data"' in security
    assert "[switch]$IrI1OfflineVerification" in check
    assert "not live_raw" in check
    assert "-IrI1OfflineVerification:$IrI1OfflineVerification" in check
    assert '".mrie-coverage-check.json"' in check
    assert '".coverage.check.json"' not in check
    assert "-I -S -B" in security
    assert "MriePathGuard" in security
    assert "OpenReparsePoint" in security
    assert "information.NumberOfLinks != 1" in security
    assert "GuardTreeWithInventory($venvRoot)" in security
    assert "GuardTreeWithInventory($sourceRoot)" in security
    assert "GuardTree($sourceRoot)" not in security
    assert "tracked_mrie" in security
    assert "Guarded MRIE runtime-source inventory does not match Git" in security
    assert "class _ExactMrieFinder" in security
    assert "class _ExactSitePackagesFinder" in security
    assert "def _trusted_system_roots" in security
    assert "self.allowed_system_roots = set(sys.stdlib_module_names)" not in security
    assert "Unapproved MRIE module is outside the fixed inventory" in security
    assert "Unapproved project dependency module is outside the fixed inventory" in security
    assert "Unapproved top-level dependency is outside the fixed inventory" in security
    assert "$importInventoryJson" in security
    assert "tracked_files = @($trackedFiles)" in security
    assert 'tracked_paths = _import_inventory["tracked_files"]' in security
    assert "$expectedLockHash @trackedFiles" not in security
    python_invocations = [
        line.strip() for line in security.splitlines() if "& $venvPython -I -S -B -c" in line
    ]
    assert len(python_invocations) == 4
    assert all(line.endswith("$pythonEnvelopeBootstrap") for line in python_invocations)
    assert "$pythonCodeBootstrap" not in security
    assert "New-PythonInvocationEnvelopeBase64" in security
    assert "mrie.security_python_invocation.v1" in security
    assert "safe_read_bytes" in security
    assert "safe_read_text" in security
    assert "Get-ChildItem" not in security
    assert "Get-FileHash" not in security
    assert "ReadAllText" not in security


def test_security_python_invocation_envelope_keeps_large_data_off_process_argv() -> None:
    stdin_text = '{"fixed":"inventory\u2713"}'
    long_argument = "x" * 40_000
    program = 'import json,sys\nprint(json.dumps({"stdin": sys.stdin.read(), "argv": sys.argv}))\n'
    envelope = json.dumps(
        {
            "schema": "mrie.security_python_invocation.v1",
            "program_base64": base64.b64encode(program.encode("utf-8")).decode("ascii"),
            "stdin_text": stdin_text,
            "argv": [long_argument, "tail\u2713"],
        },
        ensure_ascii=False,
    )
    envelope_base64 = base64.b64encode(envelope.encode("utf-8")).decode("ascii")

    completed = subprocess.run(
        [sys.executable, "-I", "-S", "-B", "-c", _python_envelope_bootstrap()],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        input=envelope_base64,
    )

    assert completed.returncode == 0, completed.stderr
    result = json.loads(completed.stdout)
    assert result == {
        "stdin": stdin_text,
        "argv": ["mrie-security-check", long_argument, "tail\u2713"],
    }


@pytest.mark.parametrize(
    "envelope",
    [
        {
            "schema": "wrong-schema",
            "program_base64": "cGFzcw==",
            "stdin_text": "",
            "argv": [],
        },
        {
            "schema": "mrie.security_python_invocation.v1",
            "program_base64": "cGFzcw==",
            "stdin_text": "",
            "argv": "not-a-list",
        },
        {
            "schema": "mrie.security_python_invocation.v1",
            "program_base64": "not-base64!",
            "stdin_text": "",
            "argv": [],
        },
    ],
)
def test_security_python_invocation_envelope_rejects_invalid_input(
    envelope: dict[str, object],
) -> None:
    envelope_base64 = base64.b64encode(
        json.dumps(envelope, ensure_ascii=False).encode("utf-8")
    ).decode("ascii")
    completed = subprocess.run(
        [sys.executable, "-I", "-S", "-B", "-c", _python_envelope_bootstrap()],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        input=envelope_base64,
    )

    assert completed.returncode == 1
    assert "Security Python invocation" in completed.stderr


def test_security_python_invocation_envelope_rejects_invalid_outer_base64() -> None:
    completed = subprocess.run(
        [sys.executable, "-I", "-S", "-B", "-c", _python_envelope_bootstrap()],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        input="not-base64!",
    )

    assert completed.returncode == 1
    assert "Security Python invocation envelope could not be decoded" in completed.stderr


def test_security_python_invocation_envelope_rejects_duplicate_members() -> None:
    duplicate_envelope = (
        '{"schema":"wrong-schema",'
        '"schema":"mrie.security_python_invocation.v1",'
        '"program_base64":"cGFzcw==","stdin_text":"","argv":[]}'
    )
    envelope_base64 = base64.b64encode(duplicate_envelope.encode("utf-8")).decode("ascii")
    completed = subprocess.run(
        [sys.executable, "-I", "-S", "-B", "-c", _python_envelope_bootstrap()],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        input=envelope_base64,
    )

    assert completed.returncode == 1
    assert "Security Python invocation envelope could not be decoded" in completed.stderr


@pytest.mark.parametrize(
    "source",
    [
        "import yfinance\n",
        "from yfinance import (\n    Ticker,\n)\n",
        "import curl_cffi as curl\n",
        "from curl_cffi import requests as curl_requests\n",
        "import websockets\n",
        "import socket, json\n",
        "import socketserver\n",
        "import smtplib\n",
        "import ftplib\n",
        "import imaplib\n",
        "import poplib\n",
        "from xmlrpc import client\n",
        "import http.client as http_client\n",
        "from http import client\n",
        "import urllib.request\n",
        "from urllib import request\n",
        "from urllib.robotparser import RobotFileParser\n",
        "import importlib\nimportlib.import_module('yfinance')\n",
        "import importlib as loader\nloader.import_module('socket')\n",
        "from importlib import import_module as load\nload('urllib.request')\n",
        "__import__('websockets')\n",
        "import builtins\nbuiltins.__import__('requests')\n",
        "from builtins import __import__ as load\nload('yfinance')\n",
        "loader = __import__\nloader('httpx')\n",
        "import importlib\nloader = importlib.import_module\nloader('urllib3')\n",
        "import builtins\nloader = getattr(builtins, '__import__')\nloader('socket')\n",
        "import importlib\nmodule_name = 'json'\nimportlib.import_module(module_name)\n",
    ],
)
def test_security_scanner_rejects_static_and_dynamic_network_imports(
    tmp_path: Path, source: str
) -> None:
    completed = _run_network_import_scanner(tmp_path, source)
    assert completed.returncode == 1
    assert "Unauthorized runtime import" in completed.stderr


def test_security_scanner_allows_nonnetwork_and_url_parsing_imports(tmp_path: Path) -> None:
    completed = _run_network_import_scanner(
        tmp_path,
        """
        import importlib
        import json
        from pathlib import Path
        from urllib.parse import urlsplit

        importlib.import_module("json")
        """,
    )
    assert completed.returncode == 0
    assert completed.stderr == ""


def test_security_scanner_allows_only_static_live_client_imports_in_exact_module(
    tmp_path: Path,
) -> None:
    completed = _run_network_import_scanner(
        tmp_path,
        """
        import yfinance
        from curl_cffi import requests
        """,
        relative_path="src/mrie/sources/yfinance_live.py",
    )
    assert completed.returncode == 0
    assert completed.stderr == ""


def test_security_scanner_allows_relative_static_live_client_inventory_path(
    tmp_path: Path,
) -> None:
    completed = _run_network_import_scanner(
        tmp_path,
        """
        import yfinance
        from curl_cffi import requests
        """,
        relative_path="src/mrie/sources/yfinance_live.py",
        relative_argument=True,
    )
    assert completed.returncode == 0
    assert completed.stderr == ""


def test_security_scanner_rejects_dynamic_import_in_exact_live_module(tmp_path: Path) -> None:
    completed = _run_network_import_scanner(
        tmp_path,
        "import importlib\nimportlib.import_module('yfinance')\n",
        relative_path="src/mrie/sources/yfinance_live.py",
    )
    assert completed.returncode == 1
    assert "Unauthorized runtime import" in completed.stderr


def test_security_scanner_fails_closed_on_unparseable_runtime_source(tmp_path: Path) -> None:
    completed = _run_network_import_scanner(tmp_path, "def broken(:\n")
    assert completed.returncode == 1
    assert "could not parse" in completed.stderr


def test_source_package_import_does_not_eagerly_load_calendar_stack() -> None:
    command = "\n".join(
        (
            "import sys",
            f"sys.path.insert(0, {str(ROOT / 'src')!r})",
            "import mrie.sources",
            "assert 'pandas' not in sys.modules",
            "assert 'exchange_calendars' not in sys.modules",
        )
    )
    completed = subprocess.run(
        [sys.executable, "-I", "-B", "-c", command],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert completed.returncode == 0, completed.stderr


def test_exact_mrie_import_inventory_prevents_package_shadowing(tmp_path: Path) -> None:
    package = tmp_path / "src/mrie"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text("", encoding="utf-8")
    (package / "errors.py").write_text("ORIGIN = 'tracked-file'\n", encoding="utf-8")
    injected_package = package / "errors"
    injected_package.mkdir()
    (injected_package / "__init__.py").write_text("ORIGIN = 'injected-package'\n", encoding="utf-8")
    inventory = ["src/mrie/__init__.py", "src/mrie/errors.py"]
    site_package = tmp_path / ".venv/Lib/site-packages/placeholder"
    site_package.mkdir(parents=True)
    import_inventory = _import_inventory_json(
        mrie_inventory=inventory,
        site_package_entries=[{"path": "placeholder", "directory": True}],
    )
    completed = subprocess.run(
        [
            sys.executable,
            "-B",
            "-c",
            f"{_exact_import_bootstrap()}\nfrom mrie.errors import ORIGIN\nprint(ORIGIN)",
            str(tmp_path),
        ],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        input=import_inventory,
    )
    assert completed.returncode == 0
    assert completed.stdout.strip() == "tracked-file"


def test_exact_mrie_import_inventory_rejects_untracked_module(tmp_path: Path) -> None:
    package = tmp_path / "src/mrie"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text("", encoding="utf-8")
    injected_package = package / "untracked"
    injected_package.mkdir()
    (injected_package / "__init__.py").write_text("", encoding="utf-8")
    inventory = ["src/mrie/__init__.py"]
    site_package = tmp_path / ".venv/Lib/site-packages/placeholder"
    site_package.mkdir(parents=True)
    import_inventory = _import_inventory_json(
        mrie_inventory=inventory,
        site_package_entries=[{"path": "placeholder", "directory": True}],
    )
    completed = subprocess.run(
        [
            sys.executable,
            "-B",
            "-c",
            f"{_exact_import_bootstrap()}\nimport mrie.untracked",
            str(tmp_path),
        ],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        input=import_inventory,
    )
    assert completed.returncode == 1
    assert "Unapproved MRIE module is outside the fixed inventory" in completed.stderr


@pytest.mark.parametrize(
    ("guarded_inventory", "tracked_inventory"),
    [
        (
            ["src/mrie/__init__.py"],
            ["src/mrie/__init__.py", "src/mrie/missing.py"],
        ),
        (
            ["src/mrie/__init__.py", "src/mrie/injected.py"],
            ["src/mrie/__init__.py"],
        ),
    ],
)
def test_exact_mrie_import_inventory_rejects_guarded_git_discrepancy(
    tmp_path: Path,
    guarded_inventory: list[str],
    tracked_inventory: list[str],
) -> None:
    package = tmp_path / "src/mrie"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text("", encoding="utf-8")
    site_package = tmp_path / ".venv/Lib/site-packages/placeholder"
    site_package.mkdir(parents=True)
    completed = subprocess.run(
        [
            sys.executable,
            "-B",
            "-c",
            f"{_exact_import_bootstrap()}\nprint('unreachable')",
            str(tmp_path),
        ],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        input=_import_inventory_json(
            mrie_inventory=guarded_inventory,
            tracked_mrie_inventory=tracked_inventory,
            site_package_entries=[{"path": "placeholder", "directory": True}],
        ),
    )
    assert completed.returncode == 1
    assert "Guarded MRIE runtime-source inventory does not match Git" in completed.stderr


def test_exact_dependency_inventory_prevents_package_shadowing(tmp_path: Path) -> None:
    package = tmp_path / "src/mrie"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text("", encoding="utf-8")
    site_root = tmp_path / ".venv/Lib/site-packages"
    site_root.mkdir(parents=True)
    tracked_module = site_root / "typing_extensions.py"
    tracked_module.write_text("ORIGIN = 'tracked-file'\n", encoding="utf-8")
    injected_package = site_root / "typing_extensions"
    injected_package.mkdir()
    (injected_package / "__init__.py").write_text("ORIGIN = 'injected-package'\n", encoding="utf-8")
    import_inventory = _import_inventory_json(
        mrie_inventory=["src/mrie/__init__.py"],
        site_package_entries=[{"path": "typing_extensions.py", "directory": False}],
    )
    completed = subprocess.run(
        [
            sys.executable,
            "-B",
            "-c",
            f"{_exact_import_bootstrap()}\nimport typing_extensions\nprint(typing_extensions.ORIGIN)",
            str(tmp_path),
        ],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        input=import_inventory,
    )
    assert completed.returncode == 0
    assert completed.stdout.strip() == "tracked-file"


def test_exact_dependency_inventory_rejects_untracked_submodule(tmp_path: Path) -> None:
    package = tmp_path / "src/mrie"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text("", encoding="utf-8")
    dependency = tmp_path / ".venv/Lib/site-packages/dependency"
    dependency.mkdir(parents=True)
    (dependency / "__init__.py").write_text("", encoding="utf-8")
    (dependency / "injected.py").write_text("", encoding="utf-8")
    import_inventory = _import_inventory_json(
        mrie_inventory=["src/mrie/__init__.py"],
        site_package_entries=[
            {"path": "dependency", "directory": True},
            {"path": "dependency/__init__.py", "directory": False},
        ],
    )
    completed = subprocess.run(
        [
            sys.executable,
            "-B",
            "-c",
            f"{_exact_import_bootstrap()}\nimport dependency.injected",
            str(tmp_path),
        ],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        input=import_inventory,
    )
    assert completed.returncode == 1
    assert "Unapproved project dependency module is outside the fixed inventory" in completed.stderr


def test_exact_dependency_inventory_rejects_untracked_top_level(tmp_path: Path) -> None:
    package = tmp_path / "src/mrie"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text("", encoding="utf-8")
    site_root = tmp_path / ".venv/Lib/site-packages"
    approved = site_root / "approved"
    approved.mkdir(parents=True)
    (approved / "__init__.py").write_text("", encoding="utf-8")
    (site_root / "evil.py").write_text("", encoding="utf-8")
    import_inventory = _import_inventory_json(
        mrie_inventory=["src/mrie/__init__.py"],
        site_package_entries=[
            {"path": "approved", "directory": True},
            {"path": "approved/__init__.py", "directory": False},
        ],
    )
    completed = subprocess.run(
        [
            sys.executable,
            "-B",
            "-c",
            f"{_exact_import_bootstrap()}\nimport evil",
            str(tmp_path),
        ],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        input=import_inventory,
    )
    assert completed.returncode == 1
    assert "Unapproved top-level dependency is outside the fixed inventory" in completed.stderr


@pytest.mark.skipif(sys.platform != "win32", reason="fcntl is absent only on Windows")
def test_exact_dependency_inventory_rejects_absent_stdlib_name_collision(
    tmp_path: Path,
) -> None:
    import importlib.util

    assert "fcntl" in sys.stdlib_module_names
    assert importlib.util.find_spec("fcntl") is None

    package = tmp_path / "src/mrie"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text("", encoding="utf-8")
    site_root = tmp_path / ".venv/Lib/site-packages"
    approved = site_root / "approved"
    approved.mkdir(parents=True)
    (approved / "__init__.py").write_text("", encoding="utf-8")
    injected = site_root / "fcntl.py"
    injected.write_text("print('INJECTED_STDLIB_NAME')\n", encoding="utf-8")
    completed = subprocess.run(
        [
            sys.executable,
            "-B",
            "-c",
            (f"{_exact_import_bootstrap()}\nsys.path.append({str(site_root)!r})\nimport fcntl"),
            str(tmp_path),
        ],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        input=_import_inventory_json(
            mrie_inventory=["src/mrie/__init__.py"],
            site_package_entries=[
                {"path": "approved", "directory": True},
                {"path": "approved/__init__.py", "directory": False},
            ],
        ),
    )
    assert completed.returncode == 1
    assert "Unapproved top-level dependency is outside the fixed inventory" in completed.stderr
    assert "INJECTED_STDLIB_NAME" not in completed.stdout


def test_security_scanner_rejects_out_of_root_source_without_reading_it(
    tmp_path: Path,
) -> None:
    scan_root = tmp_path / "scan-root"
    scan_root.mkdir()
    external = tmp_path / "external.py"
    sentinel = "EXTERNAL_SECURITY_SENTINEL_4f9c"
    external.write_text(f"# {sentinel}\nimport requests\n", encoding="utf-8")
    completed = subprocess.run(
        [
            sys.executable,
            "-B",
            "-c",
            _network_import_scanner(),
            str(ROOT),
            str(scan_root),
            str(external),
        ],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        input=_import_inventory_json(),
    )
    assert completed.returncode == 1
    assert "GovernedFileError" in completed.stderr
    assert sentinel not in completed.stderr
