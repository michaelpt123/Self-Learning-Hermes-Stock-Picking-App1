"""Isolated, source-only launcher for offline revision comparison.

The reviewed launcher is read once and hash-checked by the outer PowerShell
bootstrap.  This module then verifies the committed source inventory and
installs an exact in-memory finder before importing any ``mrie`` module.
"""

from __future__ import annotations

import hashlib
import importlib.abc
import importlib.machinery
import importlib.util
import json
import os
import stat
import subprocess
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path, PurePosixPath
from types import CodeType, ModuleType
from typing import Final, NoReturn

EXPECTED_ROOT: Final[Path] = Path(r"C:\Projects\Market Rotation Intelligence Engine")
LAUNCHER_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath("scripts/revision_run.py")
AUTHORITY_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath(
    "docs/manifests/ir_a1_runtime_authority.json"
)
USER_AUTHORIZATION_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath(
    "docs/manifests/ir_a1_user_authorization.json"
)
REVIEW_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath(
    "docs/manifests/ir_i1_independent_review.json"
)
CURRENT_PHASE_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath("docs/CURRENT_PHASE.md")
SYNTHETIC_AUTHORITY_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath(
    "docs/manifests/ir_i1_synthetic_revision_launcher.json"
)
IR_D1_ACCEPTED_COMMIT: Final[str] = "5d2252f4e6bfe5b84bece5adacf66037b34b914a"
IR_D1_ACCEPTED_SHA256: Final[str] = (
    "9F6A130CFBC84DED15678A03A8896C1BFF87B0B394E655DA1EC696FD773244D7"
)
FROZEN_ANALYTICAL_POLICY_SHA256: Final[str] = (
    "20AD8072FB572D6282E12DE8E6C2D585DA512F1A6C1A3943CB19FFE845C4CDF9"
)
REVIEWED_RUNTIME_PATHS: Final[tuple[str, ...]] = (
    "src/mrie",
    "scripts/revision_run.py",
    "config",
    "requirements.lock",
    "pyproject.toml",
)
REQUIRED_RUNTIME_FILES: Final[frozenset[str]] = frozenset(
    {
        "src/mrie/__init__.py",
        "scripts/revision_run.py",
        "config/research/phase4_baseline.v1.yaml",
        "requirements.lock",
        "pyproject.toml",
    }
)
GIT_EXECUTABLE: Final[Path] = Path(r"C:\Program Files\Git\cmd\git.exe")
SOURCE_ONLY_SCHEMA_VERSION: Final[str] = "mrie.revision_source_only_runtime.v1"
_REPARSE_ATTRIBUTE: Final[int] = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
_IMPORTABLE_EXTENSION_SUFFIXES: Final[tuple[str, ...]] = tuple(
    suffix.casefold() for suffix in importlib.machinery.EXTENSION_SUFFIXES
)
_BYTECODE_SUFFIXES: Final[tuple[str, ...]] = tuple(
    {*(suffix.casefold() for suffix in importlib.machinery.BYTECODE_SUFFIXES), ".pyo"}
)
_SHA256_HEX: Final[frozenset[str]] = frozenset("0123456789ABCDEF")
_IN_MEMORY_BOOTSTRAP: Final[str] = (
    "import sys;"
    "p=sys.argv.pop(1);"
    "b=sys.stdin.buffer.read();"
    "g={'__name__':'__main__','__file__':p,'__package__':None,'__cached__':None,"
    "'__launcher_byte_count__':len(b)};"
    "exec(compile(b,p,'exec',dont_inherit=True),g,g)"
)


def _refuse(message: str) -> NoReturn:
    raise SystemExit(f"MRIE revision source-only launcher refused: {message}")


def _powershell_literal(value: str) -> str:
    if type(value) is not str or not value or "\r" in value or "\n" in value:
        _refuse("the external launcher command contains an invalid value")
    return "'" + value.replace("'", "''") + "'"


def _validate_sha256(value: str, *, label: str) -> str:
    if (
        type(value) is not str
        or len(value) != 64
        or any(character not in _SHA256_HEX for character in value)
    ):
        _refuse(f"{label} is not canonical uppercase SHA-256")
    return value


class _DuplicateAuthorityKeyError(ValueError):
    pass


def _reject_duplicate_authority_keys(
    pairs: list[tuple[str, object]],
) -> dict[str, object]:
    document: dict[str, object] = {}
    for key, value in pairs:
        if key in document:
            raise _DuplicateAuthorityKeyError
        document[key] = value
    return document


def _reject_nonfinite_authority_constant(_value: str) -> object:
    raise ValueError


def _canonical_json_bytes(document: object) -> bytes:
    return json.dumps(
        document,
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def _parse_canonical_authority(payload: bytes, *, label: str) -> dict[str, object]:
    try:
        document = json.loads(
            payload.decode("utf-8", errors="strict"),
            object_pairs_hook=_reject_duplicate_authority_keys,
            parse_constant=_reject_nonfinite_authority_constant,
        )
    except (
        UnicodeError,
        json.JSONDecodeError,
        _DuplicateAuthorityKeyError,
        TypeError,
        ValueError,
    ):
        _refuse(f"{label} is not canonical JSON")
    if type(document) is not dict or _canonical_json_bytes(document) != payload:
        _refuse(f"{label} is not canonical JSON")
    return document


def _command_identity(arguments: Sequence[str]) -> str:
    values = tuple(arguments)
    if any(type(value) is not str or not value or "\x00" in value for value in values):
        _refuse("revision command identity is invalid")
    return (
        hashlib.sha256(
            _canonical_json_bytes(
                {
                    "schema_version": "mrie.ir_a1_command.v1",
                    "arguments": list(values),
                }
            )
        )
        .hexdigest()
        .upper()
    )


def canonical_synthetic_launcher_authority_bytes(
    *,
    root: Path,
    launcher_sha256: str,
) -> bytes:
    """Return exact non-production launcher authority; never valid for production."""
    try:
        resolved_root = root.resolve(strict=True)
    except OSError:
        _refuse("the synthetic root is unavailable")
    if resolved_root == EXPECTED_ROOT:
        _refuse("synthetic launcher authority cannot target the production root")
    launcher_sha256 = _validate_sha256(launcher_sha256, label="launcher identity")
    return _canonical_json_bytes(
        {
            "schema_version": "mrie.ir_i1_synthetic_revision_launcher.v1",
            "mode": "SYNTHETIC_ONLY",
            "project_root": str(resolved_root),
            "launcher_relative_path": str(LAUNCHER_RELATIVE_PATH),
            "launcher_sha256": launcher_sha256,
            "network_access": False,
            "production_evidence_access": False,
        }
    )


def verified_launcher_bootstrap_command(
    *,
    python_executable: Path,
    launcher_path: Path,
    launcher_sha256: str,
    prior_raw_snapshot_id: str,
    prior_raw_manifest_sha256: str,
    prior_silver_snapshot_id: str,
    prior_silver_manifest_sha256: str,
    later_raw_snapshot_id: str,
    later_raw_manifest_sha256: str,
    later_silver_snapshot_id: str,
    later_silver_manifest_sha256: str,
) -> str:
    """Build a size-independent read-once, hash-before-execution command."""
    if (
        not isinstance(python_executable, Path)
        or not isinstance(launcher_path, Path)
        or not python_executable.is_absolute()
        or not launcher_path.is_absolute()
    ):
        _refuse("the external launcher identity is invalid")
    launcher_sha256 = _validate_sha256(launcher_sha256, label="launcher identity")
    prior_raw_manifest_sha256 = _validate_sha256(
        prior_raw_manifest_sha256,
        label="prior raw manifest identity",
    )
    prior_silver_manifest_sha256 = _validate_sha256(
        prior_silver_manifest_sha256,
        label="prior silver manifest identity",
    )
    later_raw_manifest_sha256 = _validate_sha256(
        later_raw_manifest_sha256,
        label="later raw manifest identity",
    )
    later_silver_manifest_sha256 = _validate_sha256(
        later_silver_manifest_sha256,
        label="later silver manifest identity",
    )
    values = (
        prior_raw_snapshot_id,
        prior_silver_snapshot_id,
        later_raw_snapshot_id,
        later_silver_snapshot_id,
    )
    if any(type(value) is not str or not value for value in values):
        _refuse("the external launcher arguments are invalid")
    process_arguments = subprocess.list2cmdline(
        [
            "-I",
            "-S",
            "-B",
            "-P",
            "-c",
            _IN_MEMORY_BOOTSTRAP,
            str(launcher_path),
            "--prior-raw-snapshot-id",
            prior_raw_snapshot_id,
            "--prior-raw-manifest-sha256",
            prior_raw_manifest_sha256,
            "--prior-silver-snapshot-id",
            prior_silver_snapshot_id,
            "--prior-silver-manifest-sha256",
            prior_silver_manifest_sha256,
            "--later-raw-snapshot-id",
            later_raw_snapshot_id,
            "--later-raw-manifest-sha256",
            later_raw_manifest_sha256,
            "--later-silver-snapshot-id",
            later_silver_snapshot_id,
            "--later-silver-manifest-sha256",
            later_silver_manifest_sha256,
            "--launcher-sha256",
            launcher_sha256,
        ]
    )
    command = (
        "& {$launcher="
        f"{_powershell_literal(str(launcher_path))};"
        "$bytes=[IO.File]::ReadAllBytes($launcher);"
        "$sha=[Security.Cryptography.SHA256]::Create();"
        "try {$actual=([BitConverter]::ToString($sha.ComputeHash($bytes)))."
        "Replace('-','')} finally {$sha.Dispose()};"
        f"if ($actual -cne {_powershell_literal(launcher_sha256)}) "
        "{throw 'MRIE revision launcher hash mismatch'};"
        "$psi=New-Object System.Diagnostics.ProcessStartInfo;"
        f"$psi.FileName={_powershell_literal(str(python_executable))};"
        f"$psi.Arguments={_powershell_literal(process_arguments)};"
        "$psi.UseShellExecute=$false;$psi.RedirectStandardInput=$true;"
        "$process=New-Object System.Diagnostics.Process;$process.StartInfo=$psi;"
        "if (-not $process.Start()) "
        "{throw 'MRIE revision Python process did not start'};"
        "$exitCode=$null;try {"
        "$process.StandardInput.BaseStream.Write($bytes,0,$bytes.Length);"
        "$process.StandardInput.BaseStream.Flush();$process.StandardInput.Close();"
        "$process.WaitForExit();$exitCode=$process.ExitCode"
        "} finally {$process.Dispose()};"
        'if ($exitCode -ne 0) {throw "MRIE revision launcher exited $exitCode"}'
    )
    return command + "}"


def exact_launcher_command(
    *,
    launcher_sha256: str,
    prior_raw_snapshot_id: str,
    prior_raw_manifest_sha256: str,
    prior_silver_snapshot_id: str,
    prior_silver_manifest_sha256: str,
    later_raw_snapshot_id: str,
    later_raw_manifest_sha256: str,
    later_silver_snapshot_id: str,
    later_silver_manifest_sha256: str,
) -> str:
    """Return the only supported external revision-comparison command."""
    return verified_launcher_bootstrap_command(
        python_executable=EXPECTED_ROOT / ".venv/Scripts/python.exe",
        launcher_path=EXPECTED_ROOT / Path(LAUNCHER_RELATIVE_PATH),
        launcher_sha256=launcher_sha256,
        prior_raw_snapshot_id=prior_raw_snapshot_id,
        prior_raw_manifest_sha256=prior_raw_manifest_sha256,
        prior_silver_snapshot_id=prior_silver_snapshot_id,
        prior_silver_manifest_sha256=prior_silver_manifest_sha256,
        later_raw_snapshot_id=later_raw_snapshot_id,
        later_raw_manifest_sha256=later_raw_manifest_sha256,
        later_silver_snapshot_id=later_silver_snapshot_id,
        later_silver_manifest_sha256=later_silver_manifest_sha256,
    )


def _parse_exact_arguments(argv: Sequence[str]) -> tuple[tuple[str, ...], str]:
    values = tuple(argv)
    labels = (
        "--prior-raw-snapshot-id",
        "--prior-raw-manifest-sha256",
        "--prior-silver-snapshot-id",
        "--prior-silver-manifest-sha256",
        "--later-raw-snapshot-id",
        "--later-raw-manifest-sha256",
        "--later-silver-snapshot-id",
        "--later-silver-manifest-sha256",
        "--launcher-sha256",
    )
    if len(values) != len(labels) * 2 or values[::2] != labels:
        _refuse("arguments do not match the fixed revision command shape")
    arguments = values[1::2]
    if any(not value or "\x00" in value for value in arguments):
        _refuse("arguments do not match the fixed revision command shape")
    for offset, label in (
        (1, "prior raw manifest identity"),
        (3, "prior silver manifest identity"),
        (5, "later raw manifest identity"),
        (7, "later silver manifest identity"),
    ):
        _validate_sha256(arguments[offset], label=label)
    launcher_sha256 = _validate_sha256(arguments[-1], label="launcher identity")
    return values[:-2], launcher_sha256


def _assert_isolated_interpreter() -> None:
    flags = sys.flags
    if (
        flags.isolated != 1
        or flags.no_site != 1
        or flags.dont_write_bytecode != 1
        or not bool(getattr(flags, "safe_path", False))
    ):
        _refuse("Python must use the exact -I -S -B -P isolation flags")
    if "sitecustomize" in sys.modules or "usercustomize" in sys.modules:
        _refuse("Python startup customization ran before the source-only gate")
    if any(name == "mrie" or name.startswith("mrie.") for name in sys.modules):
        _refuse("MRIE was imported before the source-only gate")


def _git(root: Path, *arguments: str) -> bytes:
    if not GIT_EXECUTABLE.is_file():
        _refuse("the exact Git executable is unavailable")
    environment = {
        key: value
        for key, value in os.environ.items()
        if key.upper() in {"COMSPEC", "PATH", "PATHEXT", "SYSTEMROOT", "TEMP", "TMP", "WINDIR"}
    }
    environment.update(
        {
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_SYSTEM": os.devnull,
            "GIT_OPTIONAL_LOCKS": "0",
            "GIT_TERMINAL_PROMPT": "0",
        }
    )
    try:
        completed = subprocess.run(
            [
                str(GIT_EXECUTABLE),
                "--no-pager",
                "--literal-pathspecs",
                "-c",
                "core.fsmonitor=false",
                "-c",
                f"core.hooksPath={os.devnull}",
                "-c",
                "core.autocrlf=false",
                *arguments,
            ],
            cwd=root,
            env=environment,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            check=False,
            timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired):
        _refuse("committed Git evidence could not be verified")
    if completed.returncode != 0:
        _refuse("committed Git evidence could not be verified")
    return completed.stdout


def _decode_git_line(payload: bytes, *, label: str) -> str:
    try:
        decoded = payload.decode("utf-8").strip()
    except UnicodeDecodeError:
        _refuse(f"{label} is not canonical UTF-8")
    if not decoded or "\x00" in decoded or "\n" in decoded or "\r" in decoded:
        _refuse(f"{label} is invalid")
    return decoded


def _tree_entries(root: Path, revision: str, *paths: str) -> dict[str, tuple[str, str]]:
    payload = _git(root, "ls-tree", "-rz", "--full-tree", revision, "--", *paths)
    entries: dict[str, tuple[str, str]] = {}
    for raw_entry in payload.split(b"\0"):
        if not raw_entry:
            continue
        try:
            header, raw_path = raw_entry.split(b"\t", 1)
            mode, kind, object_id = header.decode("ascii").split(" ")
            path = raw_path.decode("utf-8")
        except (UnicodeDecodeError, ValueError):
            _refuse("the committed runtime tree is invalid")
        relative = PurePosixPath(path)
        if (
            mode not in {"100644", "100755"}
            or kind != "blob"
            or len(object_id) != 40
            or any(character not in "0123456789abcdef" for character in object_id)
            or relative.is_absolute()
            or relative.as_posix() != path
            or ".." in relative.parts
            or path in entries
        ):
            _refuse("the committed runtime tree is invalid")
        entries[path] = (mode, object_id)
    return entries


def _require_commit_id(value: object, *, label: str) -> str:
    if (
        type(value) is not str
        or len(value) != 40
        or any(character not in "0123456789abcdef" for character in value)
    ):
        _refuse(f"{label} is not a canonical Git commit identity")
    return value


def _changed_paths(root: Path, reviewed_commit: str) -> frozenset[str]:
    payload = _git(
        root,
        "diff",
        "--name-only",
        "-z",
        "--no-renames",
        reviewed_commit,
        "HEAD",
        "--",
    )
    paths: list[str] = []
    for raw_path in payload.split(b"\0"):
        if not raw_path:
            continue
        try:
            path = raw_path.decode("utf-8", errors="strict")
        except UnicodeError:
            _refuse("an activation diff path is not canonical UTF-8")
        relative = PurePosixPath(path)
        if relative.is_absolute() or relative.as_posix() != path or ".." in relative.parts:
            _refuse("an activation diff path is invalid")
        paths.append(path)
    if len(paths) != len(set(paths)):
        _refuse("activation diff paths are ambiguous")
    return frozenset(paths)


def _require_active_ir_a1(current_phase_bytes: bytes) -> None:
    try:
        text = current_phase_bytes.decode("utf-8", errors="strict")
    except UnicodeError:
        _refuse("CURRENT_PHASE is not canonical UTF-8")
    prefix = "**Active checkpoint:**"
    lines = tuple(line for line in text.splitlines() if line.startswith(prefix))
    if len(lines) != 1:
        _refuse("CURRENT_PHASE must contain exactly one active checkpoint line")
    value = lines[0][len(prefix) :].strip()
    if not (value.startswith("`IR-A1`") or value.startswith("`IR-A1 ")):
        _refuse("CURRENT_PHASE does not activate IR-A1")


def _runtime_surface_from_reviewed_commit(
    root: Path,
    *,
    reviewed_commit: str,
    launcher_sha256: str,
) -> tuple[dict[str, bytes], str, list[dict[str, object]], str]:
    reviewed_tree = _tree_entries(root, reviewed_commit, *REVIEWED_RUNTIME_PATHS)
    head_tree = _tree_entries(root, "HEAD", *REVIEWED_RUNTIME_PATHS)
    if reviewed_tree != head_tree or not set(reviewed_tree) >= REQUIRED_RUNTIME_FILES:
        _refuse("activation HEAD changed or omitted the reviewed runtime surface")
    source_paths = tuple(
        sorted(
            path for path in reviewed_tree if path.startswith("src/mrie/") and path.endswith(".py")
        )
    )
    if not source_paths:
        _refuse("the reviewed MRIE source inventory is empty")
    reject_importable_source_shadows(root, source_paths)
    runtime_files: list[dict[str, object]] = []
    sources: dict[str, bytes] = {}
    source_files: list[dict[str, object]] = []
    for path in sorted(reviewed_tree):
        payload = _verified_head_bytes(root, path, reviewed_tree)
        item = {
            "path": path,
            "byte_count": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest().upper(),
        }
        runtime_files.append(item)
        if path in source_paths:
            sources[path] = payload
            source_files.append(item)
    launcher_item = next(
        item for item in runtime_files if item["path"] == str(LAUNCHER_RELATIVE_PATH)
    )
    if launcher_item["sha256"] != launcher_sha256:
        _refuse("the executing launcher differs from the reviewed launcher")
    source_inventory_sha256 = (
        hashlib.sha256(_canonical_json_bytes(source_files)).hexdigest().upper()
    )
    runtime_surface_sha256 = (
        hashlib.sha256(_canonical_json_bytes(runtime_files)).hexdigest().upper()
    )
    return sources, source_inventory_sha256, runtime_files, runtime_surface_sha256


def _governance_head_bytes(root: Path) -> dict[str, bytes]:
    required = (
        str(AUTHORITY_RELATIVE_PATH),
        str(USER_AUTHORIZATION_RELATIVE_PATH),
        str(REVIEW_RELATIVE_PATH),
        str(CURRENT_PHASE_RELATIVE_PATH),
    )
    tree = _tree_entries(root, "HEAD", *required)
    if set(tree) != set(required):
        _refuse("required IR-A1 activation records are not all committed at HEAD")
    return {path: _verified_head_bytes(root, path, tree) for path in required}


def _validate_production_authority_before_import(
    root: Path,
    *,
    launcher_sha256: str,
    revision_arguments: Sequence[str],
) -> tuple[dict[str, bytes], str]:
    governance = _governance_head_bytes(root)
    authority_bytes = governance[str(AUTHORITY_RELATIVE_PATH)]
    user_bytes = governance[str(USER_AUTHORIZATION_RELATIVE_PATH)]
    review_bytes = governance[str(REVIEW_RELATIVE_PATH)]
    current_phase_bytes = governance[str(CURRENT_PHASE_RELATIVE_PATH)]
    _require_active_ir_a1(current_phase_bytes)
    authority = _parse_canonical_authority(
        authority_bytes,
        label="IR-A1 runtime authority",
    )
    user = _parse_canonical_authority(user_bytes, label="IR-A1 user authorization")
    review = _parse_canonical_authority(review_bytes, label="IR-I1 independent review")
    if set(authority) != {
        "schema_version",
        "checkpoint_id",
        "state",
        "execution_scope",
        "execution_scope_sha256",
        "user_authorization_sha256",
        "independent_review_sha256",
        "current_phase_sha256",
    }:
        _refuse("IR-A1 runtime authority schema is invalid")
    scope = authority.get("execution_scope")
    if type(scope) is not dict:
        _refuse("IR-A1 execution scope is invalid")
    reviewed_commit = _require_commit_id(
        scope.get("reviewed_implementation_commit"),
        label="reviewed implementation commit",
    )
    head = _require_commit_id(
        _decode_git_line(_git(root, "rev-parse", "HEAD"), label="activation HEAD"),
        label="activation HEAD",
    )
    if reviewed_commit == head:
        _refuse("activation governance must follow the reviewed implementation commit")
    design_base = _require_commit_id(
        _decode_git_line(
            _git(root, "merge-base", IR_D1_ACCEPTED_COMMIT, reviewed_commit),
            label="accepted IR-D1 ancestry",
        ),
        label="accepted IR-D1 ancestry",
    )
    if design_base != IR_D1_ACCEPTED_COMMIT:
        _refuse("reviewed implementation does not descend from accepted IR-D1")
    activation_base = _require_commit_id(
        _decode_git_line(
            _git(root, "merge-base", reviewed_commit, head),
            label="reviewed implementation ancestry",
        ),
        label="reviewed implementation ancestry",
    )
    if activation_base != reviewed_commit:
        _refuse("activation HEAD does not descend from reviewed implementation")
    changed = _changed_paths(root, reviewed_commit)
    required_activation_paths = {
        str(AUTHORITY_RELATIVE_PATH),
        str(USER_AUTHORIZATION_RELATIVE_PATH),
        str(REVIEW_RELATIVE_PATH),
        str(CURRENT_PHASE_RELATIVE_PATH),
    }
    if not required_activation_paths <= changed or any(
        path != "AGENTS.md" and not path.startswith("docs/") for path in changed
    ):
        _refuse("activation changes are not limited to project governance paths")
    sources, source_inventory_sha256, runtime_files, runtime_surface_sha256 = (
        _runtime_surface_from_reviewed_commit(
            root,
            reviewed_commit=reviewed_commit,
            launcher_sha256=launcher_sha256,
        )
    )
    runtime_by_path = {str(item["path"]): item for item in runtime_files}
    scope_sha256 = hashlib.sha256(_canonical_json_bytes(scope)).hexdigest().upper()
    expected_scope_keys = {
        "schema_version",
        "checkpoint_id",
        "project_root",
        "tier",
        "retry_policy",
        "accepted_ir_d1_commit",
        "accepted_ir_d1_sha256",
        "reviewed_implementation_commit",
        "contract_id",
        "baseline_policy_sha256",
        "analytical_policy_sha256",
        "configuration_fingerprint",
        "dependency_lock_sha256",
        "runtime_surface_identity",
        "source_inventory_sha256",
        "reviewed_runtime_files",
        "reviewed_runtime_surface_sha256",
        "launcher_relative_path",
        "launcher_sha256",
        "source_only_policy",
        "prior_snapshot",
        "later_snapshot",
        "comparison_window",
        "fixed_read_roots",
        "fixed_write_root",
        "network_access",
        "private_data_access",
        "m_drive_access",
        "outside_root_access",
        "deletion",
        "overwrite",
        "command_identity",
    }
    policy_sha256 = runtime_by_path["config/research/phase4_baseline.v1.yaml"]["sha256"]
    dependency_sha256 = runtime_by_path["requirements.lock"]["sha256"]
    if (
        set(scope) != expected_scope_keys
        or authority.get("schema_version") != "mrie.ir_a1_runtime_authority.v1"
        or authority.get("checkpoint_id") != "IR-A1"
        or authority.get("state") != "ACTIVE"
        or authority.get("execution_scope_sha256") != scope_sha256
        or authority.get("user_authorization_sha256")
        != hashlib.sha256(user_bytes).hexdigest().upper()
        or authority.get("independent_review_sha256")
        != hashlib.sha256(review_bytes).hexdigest().upper()
        or authority.get("current_phase_sha256")
        != hashlib.sha256(current_phase_bytes).hexdigest().upper()
        or scope.get("schema_version") != "mrie.ir_a1_execution_scope.v1"
        or scope.get("checkpoint_id") != "IR-A1"
        or scope.get("project_root") != str(root)
        or scope.get("tier") != "TIER_2_PROJECT_LOCAL_REVERSIBLE"
        or scope.get("retry_policy") != "RETRY_PERMITTED_CREATE_ONCE_OUTPUTS"
        or scope.get("accepted_ir_d1_commit") != IR_D1_ACCEPTED_COMMIT
        or scope.get("accepted_ir_d1_sha256") != IR_D1_ACCEPTED_SHA256
        or scope.get("source_inventory_sha256") != source_inventory_sha256
        or scope.get("reviewed_runtime_files") != runtime_files
        or scope.get("reviewed_runtime_surface_sha256") != runtime_surface_sha256
        or scope.get("launcher_relative_path") != str(LAUNCHER_RELATIVE_PATH)
        or scope.get("launcher_sha256") != launcher_sha256
        or scope.get("source_only_policy") != "EXACT_COMMITTED_SOURCE_ONLY"
        or scope.get("baseline_policy_sha256") != policy_sha256
        or scope.get("analytical_policy_sha256") != FROZEN_ANALYTICAL_POLICY_SHA256
        or scope.get("dependency_lock_sha256") != dependency_sha256
        or scope.get("fixed_read_roots") != ["data/raw/yahoo", "data/silver"]
        or scope.get("fixed_write_root") != "data/gold/revision-evidence"
        or any(
            scope.get(key) is not False
            for key in (
                "network_access",
                "private_data_access",
                "m_drive_access",
                "outside_root_access",
                "deletion",
                "overwrite",
            )
        )
        or scope.get("command_identity") != _command_identity(revision_arguments)
    ):
        _refuse("IR-A1 runtime authority does not bind this execution")
    expected_review = {
        "schema_version": "mrie.ir_i1_independent_review.v1",
        "decision": "APPROVE",
        "p1_count": 0,
        "p2_count": 0,
        "p3_count": 0,
        "reviewed_implementation_commit": reviewed_commit,
        "contract_id": scope.get("contract_id"),
        "runtime_surface_identity": scope.get("runtime_surface_identity"),
        "source_inventory_sha256": source_inventory_sha256,
        "reviewed_runtime_surface_sha256": runtime_surface_sha256,
        "execution_scope_sha256": scope_sha256,
    }
    expected_user = {
        "schema_version": "mrie.ir_a1_user_authorization.v1",
        "checkpoint_id": "IR-A1",
        "state": "AUTHORIZED",
        "reviewed_implementation_commit": reviewed_commit,
        "contract_id": scope.get("contract_id"),
        "runtime_surface_identity": scope.get("runtime_surface_identity"),
        "execution_scope_sha256": scope_sha256,
    }
    if review != expected_review or user != expected_user:
        _refuse("IR-A1 review or user authorization is not exact")
    return sources, source_inventory_sha256


def _directory_identity(path: Path) -> tuple[int, int]:
    try:
        metadata = os.lstat(path)
    except OSError:
        _refuse("a runtime directory cannot be inspected")
    if not stat.S_ISDIR(metadata.st_mode) or bool(
        getattr(metadata, "st_file_attributes", 0) & _REPARSE_ATTRIBUTE
    ):
        _refuse("a runtime directory is not a direct regular directory")
    return metadata.st_dev, metadata.st_ino


def _read_unique_regular(path: Path, root: Path) -> bytes:
    try:
        path.relative_to(root)
        before = path.lstat()
        if (
            not stat.S_ISREG(before.st_mode)
            or before.st_nlink != 1
            or bool(getattr(before, "st_file_attributes", 0) & _REPARSE_ATTRIBUTE)
        ):
            _refuse("a runtime file lacks a unique regular-file identity")
        payload = path.read_bytes()
        after = path.lstat()
    except (OSError, ValueError):
        _refuse("a runtime file cannot be read safely")
    if (
        before.st_dev != after.st_dev
        or before.st_ino != after.st_ino
        or before.st_size != after.st_size
        or after.st_size != len(payload)
        or after.st_nlink != 1
        or not stat.S_ISREG(after.st_mode)
        or bool(getattr(after, "st_file_attributes", 0) & _REPARSE_ATTRIBUTE)
    ):
        _refuse("a runtime file changed during verification")
    return payload


def _verified_head_bytes(
    root: Path,
    path: str,
    tree: Mapping[str, tuple[str, str]],
) -> bytes:
    entry = tree.get(path)
    if entry is None:
        _refuse("a required runtime file is not committed")
    expected = _git(root, "cat-file", "blob", entry[1])
    observed = _read_unique_regular(root / Path(PurePosixPath(path)), root)
    if observed != expected:
        _refuse("runtime bytes differ from the committed source")
    return expected


def _walk_source_tree(source_root: Path) -> tuple[tuple[Path, ...], tuple[Path, ...]]:
    pending = [source_root]
    directories: list[Path] = []
    files: list[Path] = []
    while pending:
        directory = pending.pop()
        before = _directory_identity(directory)
        directories.append(directory)
        try:
            entries = tuple(os.scandir(directory))
        except OSError:
            _refuse("the runtime source inventory cannot be enumerated")
        for entry in entries:
            try:
                metadata = entry.stat(follow_symlinks=False)
            except OSError:
                _refuse("the runtime source inventory cannot be inspected")
            if bool(getattr(metadata, "st_file_attributes", 0) & _REPARSE_ATTRIBUTE):
                _refuse("the runtime source inventory contains a reparse point")
            path = Path(entry.path)
            if stat.S_ISDIR(metadata.st_mode):
                pending.append(path)
            elif stat.S_ISREG(metadata.st_mode):
                files.append(path)
            else:
                _refuse("the runtime source inventory contains a special file")
        if _directory_identity(directory) != before:
            _refuse("a runtime source directory changed during enumeration")
    return tuple(directories), tuple(files)


def reject_importable_source_shadows(
    root: Path,
    tracked_source_paths: Sequence[str],
) -> None:
    """Reject all import-capable source-tree artifacts before any MRIE import."""
    expected = set(tracked_source_paths)
    if not expected or len(expected) != len(tuple(tracked_source_paths)):
        _refuse("the tracked source inventory is invalid")
    directories, files = _walk_source_tree(root / "src")
    if any(path.name.casefold() == "__pycache__" for path in directories):
        _refuse("a bytecode cache exists in the source tree")
    actual: set[str] = set()
    for path in files:
        relative = path.relative_to(root).as_posix()
        name = path.name.casefold()
        if any(name.endswith(suffix) for suffix in _IMPORTABLE_EXTENSION_SUFFIXES):
            _refuse("an importable extension-module shadow exists in the source tree")
        if any(name.endswith(suffix) for suffix in _BYTECODE_SUFFIXES):
            _refuse("a bytecode shadow exists in the source tree")
        if name.endswith(".py"):
            if not relative.startswith("src/mrie/"):
                _refuse("adjacent Python source exists outside the MRIE package")
            actual.add(relative)
    if actual != expected:
        _refuse("the runtime source inventory differs from committed MRIE source")


class _VerifiedMemorySourceLoader(importlib.abc.Loader):
    """Execute one verified source blob and carry its runtime attestation."""

    def __init__(
        self,
        fullname: str,
        path: Path,
        payload: bytes,
        attestation: tuple[str, str, str, str, str, str],
    ) -> None:
        self._fullname = fullname
        self._path = path
        self._payload = payload
        self.mrie_source_only_attestation = attestation

    def create_module(self, spec: importlib.machinery.ModuleSpec) -> None:
        del spec
        return None

    def exec_module(self, module: ModuleType) -> None:
        code: CodeType = compile(
            self._payload,
            str(self._path),
            "exec",
            dont_inherit=True,
        )
        exec(code, vars(module))


class ExactMrieSourceFinder(importlib.abc.MetaPathFinder):
    """Bind every MRIE import to one verified, attested in-memory source blob."""

    def __init__(
        self,
        root: Path,
        sources: Mapping[str, bytes],
        *,
        launcher_sha256: str,
    ) -> None:
        files = [
            {
                "path": path,
                "byte_count": len(payload),
                "sha256": hashlib.sha256(payload).hexdigest().upper(),
            }
            for path, payload in sorted(sources.items())
        ]
        inventory_sha256 = (
            hashlib.sha256(
                json.dumps(
                    files,
                    allow_nan=False,
                    ensure_ascii=False,
                    separators=(",", ":"),
                    sort_keys=True,
                ).encode("utf-8")
            )
            .hexdigest()
            .upper()
        )
        self.mrie_source_only_schema_version = SOURCE_ONLY_SCHEMA_VERSION
        self.mrie_source_only_launcher_sha256 = launcher_sha256
        self.mrie_source_only_inventory_sha256 = inventory_sha256
        modules: dict[str, tuple[Path, bool, bytes, tuple[str, str, str, str, str, str]]] = {}
        for path, payload in sources.items():
            relative = PurePosixPath(path)
            if (
                not path.startswith("src/mrie/")
                or not path.endswith(".py")
                or relative.as_posix() != path
                or ".." in relative.parts
                or type(payload) is not bytes
            ):
                _refuse("the verified MRIE source inventory is invalid")
            module_parts = list(relative.parts[2:])
            is_package = module_parts[-1] == "__init__.py"
            name_parts = (
                module_parts[:-1] if is_package else [*module_parts[:-1], module_parts[-1][:-3]]
            )
            if any(not part.isidentifier() for part in name_parts):
                _refuse("the verified MRIE module name is invalid")
            fullname = ".".join(("mrie", *name_parts))
            if fullname in modules:
                _refuse("the verified MRIE module inventory is ambiguous")
            source_sha256 = hashlib.sha256(payload).hexdigest().upper()
            attestation = (
                SOURCE_ONLY_SCHEMA_VERSION,
                str(LAUNCHER_RELATIVE_PATH),
                launcher_sha256,
                inventory_sha256,
                path,
                source_sha256,
            )
            modules[fullname] = (root / Path(relative), is_package, payload, attestation)
        if "mrie" not in modules:
            _refuse("the verified MRIE package root is absent")
        self._modules = modules

    def find_spec(
        self,
        fullname: str,
        path: object = None,
        target: object = None,
    ) -> importlib.machinery.ModuleSpec | None:
        del path, target
        if fullname != "mrie" and not fullname.startswith("mrie."):
            return None
        binding = self._modules.get(fullname)
        if binding is None:
            raise ModuleNotFoundError(
                "Unapproved MRIE module is outside the verified source-only inventory."
            )
        source_path, is_package, payload, attestation = binding
        loader = _VerifiedMemorySourceLoader(fullname, source_path, payload, attestation)
        spec = importlib.util.spec_from_loader(
            fullname,
            loader,
            origin=str(source_path),
            is_package=is_package,
        )
        if spec is None:
            _refuse("a verified MRIE module spec could not be constructed")
        spec.has_location = True
        return spec


def _prepare_source_only_imports(
    *,
    root: Path,
    launcher_sha256: str,
    revision_arguments: Sequence[str],
) -> ExactMrieSourceFinder:
    """Authenticate dormant production authority before installing any MRIE importer."""
    _assert_isolated_interpreter()
    launcher_sha256 = _validate_sha256(launcher_sha256, label="launcher identity")
    try:
        resolved_root = root.resolve(strict=True)
        resolved_launcher = Path(__file__).resolve(strict=True)
    except OSError:
        _refuse("the exact project root or launcher is unavailable")
    expected_launcher = resolved_root / Path(LAUNCHER_RELATIVE_PATH)
    if resolved_launcher != expected_launcher or resolved_root != EXPECTED_ROOT:
        _refuse("the launcher is outside the exact authorized MRIE root")
    root_identity = _directory_identity(resolved_root)
    source_identity = _directory_identity(resolved_root / "src")
    try:
        git_root = Path(
            _decode_git_line(
                _git(resolved_root, "rev-parse", "--show-toplevel"),
                label="Git root",
            )
        ).resolve(strict=True)
    except OSError:
        _refuse("the Git worktree root cannot be resolved")
    if git_root != resolved_root:
        _refuse("the Git worktree is outside the selected MRIE root")
    flags = tuple(item for item in _git(resolved_root, "ls-files", "-v", "-z").split(b"\0") if item)
    if not flags or any(not item.startswith(b"H ") for item in flags):
        _refuse("hidden tracked-file index flags are prohibited")
    if _git(
        resolved_root,
        "status",
        "--porcelain=v1",
        "--untracked-files=all",
        "--ignore-submodules=all",
    ):
        _refuse("the revision launcher requires a clean committed worktree")

    sources, source_inventory_sha256 = _validate_production_authority_before_import(
        resolved_root,
        launcher_sha256=launcher_sha256,
        revision_arguments=revision_arguments,
    )
    if (
        _directory_identity(resolved_root) != root_identity
        or _directory_identity(resolved_root / "src") != source_identity
    ):
        _refuse("the selected runtime root changed during source verification")
    finder = ExactMrieSourceFinder(
        resolved_root,
        sources,
        launcher_sha256=launcher_sha256,
    )
    if finder.mrie_source_only_inventory_sha256 != source_inventory_sha256:
        _refuse("the source-only finder differs from reviewed authority")
    sys.meta_path.insert(0, finder)
    site_packages = resolved_root / ".venv/Lib/site-packages"
    if not site_packages.is_dir():
        _refuse("the project-local dependency environment is unavailable")
    sys.path.append(str(site_packages))
    return finder


def _prepare_synthetic_source_only_imports(
    *,
    root: Path,
    launcher_sha256: str,
) -> ExactMrieSourceFinder:
    """Install a source-only importer under authenticated non-production evidence."""
    _assert_isolated_interpreter()
    launcher_sha256 = _validate_sha256(launcher_sha256, label="launcher identity")
    try:
        resolved_root = root.resolve(strict=True)
        resolved_launcher = Path(__file__).resolve(strict=True)
    except OSError:
        _refuse("the exact synthetic root or launcher is unavailable")
    if resolved_root == EXPECTED_ROOT:
        _refuse("synthetic launcher authority cannot target the production root")
    if resolved_launcher != resolved_root / Path(LAUNCHER_RELATIVE_PATH):
        _refuse("the launcher is outside the selected synthetic root")
    root_identity = _directory_identity(resolved_root)
    source_identity = _directory_identity(resolved_root / "src")
    try:
        git_root = Path(
            _decode_git_line(
                _git(resolved_root, "rev-parse", "--show-toplevel"),
                label="Git root",
            )
        ).resolve(strict=True)
    except OSError:
        _refuse("the synthetic Git worktree root cannot be resolved")
    if git_root != resolved_root:
        _refuse("the Git worktree is outside the selected synthetic root")
    if _git(
        resolved_root,
        "status",
        "--porcelain=v1",
        "--untracked-files=all",
        "--ignore-submodules=all",
    ):
        _refuse("the synthetic revision launcher requires a clean committed worktree")
    launcher_relative = str(LAUNCHER_RELATIVE_PATH)
    authority_relative = str(SYNTHETIC_AUTHORITY_RELATIVE_PATH)
    tree = _tree_entries(
        resolved_root,
        "HEAD",
        "src",
        launcher_relative,
        authority_relative,
    )
    if authority_relative not in tree:
        _refuse("synthetic launcher authority is absent")
    launcher_bytes = _verified_head_bytes(resolved_root, launcher_relative, tree)
    if hashlib.sha256(launcher_bytes).hexdigest().upper() != launcher_sha256:
        _refuse("the executing launcher differs from the committed launcher")
    authority_bytes = _verified_head_bytes(resolved_root, authority_relative, tree)
    if authority_bytes != canonical_synthetic_launcher_authority_bytes(
        root=resolved_root,
        launcher_sha256=launcher_sha256,
    ):
        _refuse("synthetic launcher authority is inconsistent")
    source_paths = tuple(
        sorted(path for path in tree if path.startswith("src/mrie/") and path.endswith(".py"))
    )
    tracked_adjacent_python = tuple(
        path
        for path in tree
        if path.startswith("src/") and path.endswith(".py") and not path.startswith("src/mrie/")
    )
    if tracked_adjacent_python:
        _refuse("adjacent Python source exists outside the MRIE package")
    reject_importable_source_shadows(resolved_root, source_paths)
    sources = {path: _verified_head_bytes(resolved_root, path, tree) for path in source_paths}
    if (
        _directory_identity(resolved_root) != root_identity
        or _directory_identity(resolved_root / "src") != source_identity
    ):
        _refuse("the selected synthetic runtime root changed during source verification")
    finder = ExactMrieSourceFinder(
        resolved_root,
        sources,
        launcher_sha256=launcher_sha256,
    )
    sys.meta_path.insert(0, finder)
    site_packages = resolved_root / ".venv/Lib/site-packages"
    if not site_packages.is_dir():
        _refuse("the project-local dependency environment is unavailable")
    sys.path.append(str(site_packages))
    return finder


def main() -> None:
    """Verify the runtime root, then run one offline revision comparison."""
    revision_arguments, launcher_sha256 = _parse_exact_arguments(sys.argv[1:])
    finder = _prepare_source_only_imports(
        root=EXPECTED_ROOT,
        launcher_sha256=launcher_sha256,
        revision_arguments=revision_arguments,
    )

    from mrie.errors import MrieError
    from mrie.revision.run import run_cli

    try:
        payload = run_cli(
            revision_arguments,
            root=EXPECTED_ROOT,
            launcher_sha256=launcher_sha256,
            source_inventory_sha256=finder.mrie_source_only_inventory_sha256,
        )
    except MrieError as exc:
        print(f"MRIE revision comparison refused: {exc}", file=sys.stderr)
        raise SystemExit(2) from None
    sys.stdout.buffer.write(payload)


if __name__ == "__main__":
    main()
