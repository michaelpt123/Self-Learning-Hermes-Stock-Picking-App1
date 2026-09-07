"""Dormant IR-A1 authority gate and non-production synthetic capability."""

from __future__ import annotations

import hashlib
import json
import os
import stat
import subprocess
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Final, Literal

from mrie.errors import MrieError
from mrie.paths import (
    AUTHORIZED_ROOT,
    is_reparse_stat,
    resolve_project_path,
    safe_read_bytes,
    validate_project_root,
)
from mrie.revision.models import SnapshotLineage

if TYPE_CHECKING:
    from mrie.revision.contract import Phase4RevisionComparisonContract

IR_A1_RUNTIME_AUTHORITY_PATH: Final[Path] = Path("docs/manifests/ir_a1_runtime_authority.json")
IR_A1_USER_AUTHORIZATION_PATH: Final[Path] = Path("docs/manifests/ir_a1_user_authorization.json")
IR_I1_INDEPENDENT_REVIEW_PATH: Final[Path] = Path("docs/manifests/ir_i1_independent_review.json")
CURRENT_PHASE_PATH: Final[Path] = Path("docs/CURRENT_PHASE.md")
SYNTHETIC_AUTHORITY_PATH: Final[Path] = Path("docs/manifests/ir_i1_synthetic_revision_runtime.json")
IR_D1_ACCEPTED_COMMIT: Final[str] = "5d2252f4e6bfe5b84bece5adacf66037b34b914a"
IR_D1_ACCEPTED_SHA256: Final[str] = (
    "9F6A130CFBC84DED15678A03A8896C1BFF87B0B394E655DA1EC696FD773244D7"
)
_FIXED_READ_ROOTS: Final[tuple[str, ...]] = ("data/raw/yahoo", "data/silver")
_FIXED_WRITE_ROOT: Final[str] = "data/gold/revision-evidence"
_REQUIRED_ACTIVATION_PATHS: Final[frozenset[str]] = frozenset(
    {
        CURRENT_PHASE_PATH.as_posix(),
        IR_A1_RUNTIME_AUTHORITY_PATH.as_posix(),
        IR_A1_USER_AUTHORIZATION_PATH.as_posix(),
        IR_I1_INDEPENDENT_REVIEW_PATH.as_posix(),
    }
)
_REVIEWED_RUNTIME_PATHS: Final[tuple[str, ...]] = (
    "src/mrie",
    "scripts/revision_run.py",
    "config",
    "requirements.lock",
    "pyproject.toml",
)
_REQUIRED_RUNTIME_FILES: Final[frozenset[str]] = frozenset(
    {
        "src/mrie/__init__.py",
        "scripts/revision_run.py",
        "config/research/phase4_baseline.v1.yaml",
        "requirements.lock",
        "pyproject.toml",
    }
)
_GIT_EXECUTABLE: Final[str] = r"C:\Program Files\Git\cmd\git.exe" if os.name == "nt" else "git"
_PERMIT_SEAL: Final[object] = object()


class RevisionAuthorityError(MrieError):
    """Raised before evidence access when IR-A1 authority is absent or inconsistent."""


@dataclass(frozen=True, slots=True)
class RevisionExecutionPermit:
    """Opaque, root- and contract-bound capability issued only by validated gates."""

    root: Path
    contract_id: str
    lineages: tuple[SnapshotLineage, SnapshotLineage]
    mode: Literal["IR_A1_PRODUCTION", "IR_I1_SYNTHETIC"]
    authority_sha256: str
    _seal: object


class _DuplicateAuthorityKeyError(ValueError):
    pass


def _reject_duplicate_authority_keys(
    pairs: list[tuple[str, object]],
) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise _DuplicateAuthorityKeyError
        result[key] = value
    return result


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


def _parse_canonical_document(payload: bytes, *, label: str) -> dict[str, object]:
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
    ) as exc:
        raise RevisionAuthorityError(f"{label} is not valid canonical JSON") from exc
    if type(document) is not dict or _canonical_json_bytes(document) != payload:
        raise RevisionAuthorityError(f"{label} is not valid canonical JSON")
    return document


def revision_command_identity(argv: Sequence[str]) -> str:
    """Bind the exact fixed command arguments without accepting any path parameter."""
    values = tuple(argv)
    if any(type(value) is not str or not value or "\x00" in value for value in values):
        raise RevisionAuthorityError("revision command identity input is invalid")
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


def _git(root: Path, *arguments: str) -> bytes:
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
                _GIT_EXECUTABLE,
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
    except (OSError, subprocess.SubprocessError) as exc:
        raise RevisionAuthorityError("IR-A1 authority Git verification failed") from exc
    if completed.returncode != 0:
        raise RevisionAuthorityError("IR-A1 authority Git verification failed")
    return completed.stdout


def _regular_project_file(root: Path, relative_path: Path) -> tuple[Path, bytes]:
    try:
        path = resolve_project_path(relative_path, root, require_exists=True)
        metadata = path.lstat()
    except (OSError, MrieError) as exc:
        raise RevisionAuthorityError(
            f"required IR-A1 authority file is absent: {relative_path.as_posix()}"
        ) from exc
    if (
        not stat.S_ISREG(metadata.st_mode)
        or metadata.st_nlink != 1
        or path.is_symlink()
        or is_reparse_stat(metadata)
    ):
        raise RevisionAuthorityError(
            f"IR-A1 authority path is not a unique regular file: {relative_path.as_posix()}"
        )
    return path, safe_read_bytes(path, root)


def _tracked_head_bytes(root: Path, relative_path: Path) -> bytes:
    path, working = _regular_project_file(root, relative_path)
    del path
    relative = relative_path.as_posix()
    tracked = _git(root, "ls-files", "--error-unmatch", "--", relative).strip()
    try:
        tracked_path = tracked.decode("utf-8", errors="strict")
    except UnicodeError as exc:
        raise RevisionAuthorityError("IR-A1 authority file path is not UTF-8") from exc
    if tracked_path != relative:
        raise RevisionAuthorityError("IR-A1 authority file is not uniquely tracked")
    head = _git(root, "show", f"HEAD:{relative}")
    if working != head:
        raise RevisionAuthorityError("IR-A1 authority working bytes differ from HEAD")
    return working


def _git_line(root: Path, *arguments: str, label: str) -> str:
    try:
        value = _git(root, *arguments).decode("utf-8", errors="strict").strip()
    except UnicodeError as exc:
        raise RevisionAuthorityError(f"{label} is not canonical UTF-8") from exc
    if not value or "\x00" in value or "\n" in value or "\r" in value:
        raise RevisionAuthorityError(f"{label} is invalid")
    return value


def _require_commit_id(value: object, *, label: str) -> str:
    if (
        type(value) is not str
        or len(value) != 40
        or any(character not in "0123456789abcdef" for character in value)
    ):
        raise RevisionAuthorityError(f"{label} is not a canonical Git commit identity")
    return value


def _require_sha256(value: object, *, label: str) -> str:
    if (
        type(value) is not str
        or len(value) != 64
        or any(character not in "0123456789ABCDEF" for character in value)
    ):
        raise RevisionAuthorityError(f"{label} is not canonical uppercase SHA-256")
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
        except UnicodeError as exc:
            raise RevisionAuthorityError("activation diff path is not UTF-8") from exc
        if not path or path.startswith("/") or ".." in Path(path).parts:
            raise RevisionAuthorityError("activation diff path is invalid")
        paths.append(path)
    if len(paths) != len(set(paths)):
        raise RevisionAuthorityError("activation diff paths are ambiguous")
    return frozenset(paths)


def _runtime_tree(root: Path, revision: str) -> dict[str, str]:
    payload = _git(
        root,
        "ls-tree",
        "-rz",
        "--full-tree",
        revision,
        "--",
        *_REVIEWED_RUNTIME_PATHS,
    )
    blobs: dict[str, str] = {}
    for raw_entry in payload.split(b"\0"):
        if not raw_entry:
            continue
        try:
            header, raw_path = raw_entry.split(b"\t", 1)
            mode, kind, object_id = header.decode("ascii").split(" ")
            path = raw_path.decode("utf-8", errors="strict")
        except (UnicodeError, ValueError) as exc:
            raise RevisionAuthorityError("reviewed runtime tree is invalid") from exc
        if (
            mode not in {"100644", "100755"}
            or kind != "blob"
            or len(object_id) != 40
            or any(character not in "0123456789abcdef" for character in object_id)
            or path in blobs
        ):
            raise RevisionAuthorityError("reviewed runtime tree is invalid")
        blobs[path] = object_id
    return blobs


def _reviewed_runtime_surface(
    root: Path,
    *,
    reviewed_commit: str,
    launcher_sha256: str,
) -> tuple[str, tuple[dict[str, object], ...], str]:
    blobs = _runtime_tree(root, reviewed_commit)
    if not set(blobs) >= _REQUIRED_RUNTIME_FILES:
        raise RevisionAuthorityError("reviewed runtime surface is incomplete")
    head_blobs = _runtime_tree(root, "HEAD")
    if head_blobs != blobs:
        raise RevisionAuthorityError("activation HEAD changed the reviewed runtime surface")
    source_paths = tuple(
        sorted(path for path in blobs if path.startswith("src/mrie/") and path.endswith(".py"))
    )
    launcher_object = blobs.get("scripts/revision_run.py")
    assert launcher_object is not None
    launcher_bytes = _git(root, "cat-file", "blob", launcher_object)
    if hashlib.sha256(launcher_bytes).hexdigest().upper() != launcher_sha256:
        raise RevisionAuthorityError("reviewed revision launcher identity differs")
    launcher_path, working_launcher = _regular_project_file(
        root,
        Path("scripts/revision_run.py"),
    )
    del launcher_path
    if working_launcher != launcher_bytes:
        raise RevisionAuthorityError("executing revision launcher differs from reviewed bytes")
    runtime_files: list[dict[str, object]] = []
    source_files: list[dict[str, object]] = []
    for path in sorted(blobs):
        runtime_bytes = _git(root, "cat-file", "blob", blobs[path])
        _, working_bytes = _regular_project_file(root, Path(path))
        if working_bytes != runtime_bytes:
            raise RevisionAuthorityError("runtime input differs from reviewed implementation")
        item = {
            "path": path,
            "byte_count": len(runtime_bytes),
            "sha256": hashlib.sha256(runtime_bytes).hexdigest().upper(),
        }
        runtime_files.append(item)
        if path in source_paths:
            source_files.append(item)
    source_inventory_sha256 = (
        hashlib.sha256(_canonical_json_bytes(source_files)).hexdigest().upper()
    )
    runtime_surface_sha256 = (
        hashlib.sha256(_canonical_json_bytes(runtime_files)).hexdigest().upper()
    )
    return source_inventory_sha256, tuple(runtime_files), runtime_surface_sha256


def _validate_activation_commit(
    root: Path,
    *,
    reviewed_commit: str,
    launcher_sha256: str,
    source_inventory_sha256: str,
    reviewed_runtime_files: object,
    reviewed_runtime_surface_sha256: object,
) -> tuple[tuple[dict[str, object], ...], str]:
    reviewed_commit = _require_commit_id(
        reviewed_commit,
        label="reviewed implementation commit",
    )
    head = _require_commit_id(
        _git_line(root, "rev-parse", "HEAD", label="activation HEAD"),
        label="activation HEAD",
    )
    if reviewed_commit == head:
        raise RevisionAuthorityError(
            "activation governance must follow the reviewed implementation commit"
        )
    design_merge_base = _require_commit_id(
        _git_line(
            root,
            "merge-base",
            IR_D1_ACCEPTED_COMMIT,
            reviewed_commit,
            label="accepted IR-D1 ancestry",
        ),
        label="accepted IR-D1 ancestry",
    )
    if design_merge_base != IR_D1_ACCEPTED_COMMIT:
        raise RevisionAuthorityError("reviewed implementation does not descend from accepted IR-D1")
    merge_base = _require_commit_id(
        _git_line(
            root,
            "merge-base",
            reviewed_commit,
            head,
            label="reviewed implementation ancestry",
        ),
        label="reviewed implementation ancestry",
    )
    if merge_base != reviewed_commit:
        raise RevisionAuthorityError(
            "activation HEAD does not descend from reviewed implementation"
        )
    changed = _changed_paths(root, reviewed_commit)
    if not changed >= _REQUIRED_ACTIVATION_PATHS or any(
        path != "AGENTS.md" and not path.startswith("docs/") for path in changed
    ):
        raise RevisionAuthorityError(
            "activation changes are not limited to project governance paths"
        )
    actual_inventory, actual_files, actual_surface_sha256 = _reviewed_runtime_surface(
        root,
        reviewed_commit=reviewed_commit,
        launcher_sha256=launcher_sha256,
    )
    if actual_inventory != source_inventory_sha256:
        raise RevisionAuthorityError("reviewed source inventory identity differs")
    if reviewed_runtime_files != list(actual_files):
        raise RevisionAuthorityError("reviewed runtime surface list differs")
    if reviewed_runtime_surface_sha256 != actual_surface_sha256:
        raise RevisionAuthorityError("reviewed runtime surface identity differs")
    return actual_files, actual_surface_sha256


def _require_active_ir_a1(current_phase_bytes: bytes) -> None:
    try:
        text = current_phase_bytes.decode("utf-8", errors="strict")
    except UnicodeError as exc:
        raise RevisionAuthorityError("CURRENT_PHASE is not canonical UTF-8") from exc
    prefix = "**Active checkpoint:**"
    lines = tuple(line for line in text.splitlines() if line.startswith(prefix))
    if len(lines) != 1:
        raise RevisionAuthorityError(
            "CURRENT_PHASE must contain exactly one active checkpoint line"
        )
    value = lines[0][len(prefix) :].strip()
    if not (value.startswith("`IR-A1`") or value.startswith("`IR-A1 ")):
        raise RevisionAuthorityError("CURRENT_PHASE does not activate IR-A1")


def _snapshot_document(snapshot: SnapshotLineage) -> dict[str, object]:
    return snapshot.model_dump(mode="json", warnings="error")


def _execution_scope(
    *,
    root: Path,
    contract: Phase4RevisionComparisonContract,
    implementation_commit: str,
    launcher_sha256: str,
    source_inventory_sha256: str,
    reviewed_runtime_files: tuple[dict[str, object], ...],
    reviewed_runtime_surface_sha256: str,
    command_identity: str,
) -> dict[str, object]:
    return {
        "schema_version": "mrie.ir_a1_execution_scope.v1",
        "checkpoint_id": "IR-A1",
        "project_root": str(root),
        "tier": "TIER_2_PROJECT_LOCAL_REVERSIBLE",
        "retry_policy": "RETRY_PERMITTED_CREATE_ONCE_OUTPUTS",
        "accepted_ir_d1_commit": IR_D1_ACCEPTED_COMMIT,
        "accepted_ir_d1_sha256": IR_D1_ACCEPTED_SHA256,
        "reviewed_implementation_commit": implementation_commit,
        "contract_id": contract.contract_id,
        "baseline_policy_sha256": contract.baseline_policy_sha256,
        "analytical_policy_sha256": contract.analytical_parameters.sha256,
        "configuration_fingerprint": contract.configuration_fingerprint,
        "dependency_lock_sha256": contract.dependency_lock_sha256,
        "runtime_surface_identity": contract.implementation_identity,
        "source_inventory_sha256": source_inventory_sha256,
        "reviewed_runtime_files": list(reviewed_runtime_files),
        "reviewed_runtime_surface_sha256": reviewed_runtime_surface_sha256,
        "launcher_relative_path": "scripts/revision_run.py",
        "launcher_sha256": launcher_sha256,
        "source_only_policy": "EXACT_COMMITTED_SOURCE_ONLY",
        "prior_snapshot": _snapshot_document(contract.prior_snapshot),
        "later_snapshot": _snapshot_document(contract.later_snapshot),
        "comparison_window": contract.comparison_window.model_dump(mode="json", warnings="error"),
        "fixed_read_roots": list(_FIXED_READ_ROOTS),
        "fixed_write_root": _FIXED_WRITE_ROOT,
        "network_access": False,
        "private_data_access": False,
        "m_drive_access": False,
        "outside_root_access": False,
        "deletion": False,
        "overwrite": False,
        "command_identity": command_identity,
    }


def issue_ir_a1_execution_permit(
    *,
    root: Path,
    contract: Phase4RevisionComparisonContract,
    launcher_sha256: str,
    source_inventory_sha256: str,
    command_identity: str,
) -> RevisionExecutionPermit:
    """Issue a production permit only from exact committed, cross-bound IR-A1 records."""
    governed_root = validate_project_root(root)
    if governed_root != AUTHORIZED_ROOT.resolve(strict=True):
        raise RevisionAuthorityError("IR-A1 production authority requires the authorized root")
    launcher_sha256 = _require_sha256(launcher_sha256, label="launcher identity")
    source_inventory_sha256 = _require_sha256(
        source_inventory_sha256,
        label="source inventory identity",
    )
    if _git(
        governed_root,
        "status",
        "--porcelain=v1",
        "--untracked-files=all",
        "--ignore-submodules=all",
    ):
        raise RevisionAuthorityError("IR-A1 production authority requires a clean worktree")
    authority_bytes = _tracked_head_bytes(governed_root, IR_A1_RUNTIME_AUTHORITY_PATH)
    user_bytes = _tracked_head_bytes(governed_root, IR_A1_USER_AUTHORIZATION_PATH)
    review_bytes = _tracked_head_bytes(governed_root, IR_I1_INDEPENDENT_REVIEW_PATH)
    current_phase_bytes = _tracked_head_bytes(governed_root, CURRENT_PHASE_PATH)
    _require_active_ir_a1(current_phase_bytes)
    authority = _parse_canonical_document(authority_bytes, label="IR-A1 runtime authority")
    user = _parse_canonical_document(user_bytes, label="IR-A1 user authorization")
    review = _parse_canonical_document(review_bytes, label="IR-I1 independent review")
    expected_authority_keys = {
        "schema_version",
        "checkpoint_id",
        "state",
        "execution_scope",
        "execution_scope_sha256",
        "user_authorization_sha256",
        "independent_review_sha256",
        "current_phase_sha256",
    }
    if set(authority) != expected_authority_keys:
        raise RevisionAuthorityError("IR-A1 runtime authority schema is invalid")
    scope = authority.get("execution_scope")
    if type(scope) is not dict:
        raise RevisionAuthorityError("IR-A1 execution scope is invalid")
    implementation_commit = _require_commit_id(
        scope.get("reviewed_implementation_commit"),
        label="reviewed implementation commit",
    )
    actual_runtime_files, actual_runtime_surface_sha256 = _validate_activation_commit(
        governed_root,
        reviewed_commit=implementation_commit,
        launcher_sha256=launcher_sha256,
        source_inventory_sha256=source_inventory_sha256,
        reviewed_runtime_files=scope.get("reviewed_runtime_files"),
        reviewed_runtime_surface_sha256=scope.get("reviewed_runtime_surface_sha256"),
    )
    expected_scope = _execution_scope(
        root=governed_root,
        contract=contract,
        implementation_commit=implementation_commit,
        launcher_sha256=launcher_sha256,
        source_inventory_sha256=source_inventory_sha256,
        reviewed_runtime_files=actual_runtime_files,
        reviewed_runtime_surface_sha256=actual_runtime_surface_sha256,
        command_identity=command_identity,
    )
    scope_sha256 = hashlib.sha256(_canonical_json_bytes(expected_scope)).hexdigest().upper()
    if (
        authority["schema_version"] != "mrie.ir_a1_runtime_authority.v1"
        or authority["checkpoint_id"] != "IR-A1"
        or authority["state"] != "ACTIVE"
        or authority["execution_scope"] != expected_scope
        or authority["execution_scope_sha256"] != scope_sha256
        or authority["user_authorization_sha256"] != hashlib.sha256(user_bytes).hexdigest().upper()
        or authority["independent_review_sha256"]
        != hashlib.sha256(review_bytes).hexdigest().upper()
        or authority["current_phase_sha256"]
        != hashlib.sha256(current_phase_bytes).hexdigest().upper()
    ):
        raise RevisionAuthorityError("IR-A1 runtime authority does not match execution scope")
    expected_review = {
        "schema_version": "mrie.ir_i1_independent_review.v1",
        "decision": "APPROVE",
        "p1_count": 0,
        "p2_count": 0,
        "p3_count": 0,
        "reviewed_implementation_commit": implementation_commit,
        "contract_id": contract.contract_id,
        "runtime_surface_identity": contract.implementation_identity,
        "source_inventory_sha256": source_inventory_sha256,
        "reviewed_runtime_surface_sha256": actual_runtime_surface_sha256,
        "execution_scope_sha256": scope_sha256,
    }
    expected_user = {
        "schema_version": "mrie.ir_a1_user_authorization.v1",
        "checkpoint_id": "IR-A1",
        "state": "AUTHORIZED",
        "reviewed_implementation_commit": implementation_commit,
        "contract_id": contract.contract_id,
        "runtime_surface_identity": contract.implementation_identity,
        "execution_scope_sha256": scope_sha256,
    }
    if review != expected_review or user != expected_user:
        raise RevisionAuthorityError("IR-A1 review or user authorization is not exact")
    return RevisionExecutionPermit(
        root=governed_root,
        contract_id=contract.contract_id,
        lineages=(contract.prior_snapshot, contract.later_snapshot),
        mode="IR_A1_PRODUCTION",
        authority_sha256=hashlib.sha256(authority_bytes).hexdigest().upper(),
        _seal=_PERMIT_SEAL,
    )


def canonical_synthetic_authority_bytes(
    *,
    root: Path,
    contract: Phase4RevisionComparisonContract,
) -> bytes:
    """Build authenticated IR-I1 synthetic-root evidence; never valid for production."""
    governed_root = validate_project_root(root)
    if governed_root == AUTHORIZED_ROOT.resolve(strict=True):
        raise RevisionAuthorityError("synthetic authority can never target production root")
    return _canonical_json_bytes(
        {
            "schema_version": "mrie.ir_i1_synthetic_revision_runtime.v1",
            "mode": "SYNTHETIC_ONLY",
            "project_root": str(governed_root),
            "contract_id": contract.contract_id,
            "prior_snapshot": _snapshot_document(contract.prior_snapshot),
            "later_snapshot": _snapshot_document(contract.later_snapshot),
            "fixed_read_roots": list(_FIXED_READ_ROOTS),
            "fixed_write_root": _FIXED_WRITE_ROOT,
            "network_access": False,
            "outside_root_access": False,
        }
    )


def issue_synthetic_revision_permit(
    *,
    root: Path,
    contract: Phase4RevisionComparisonContract,
) -> RevisionExecutionPermit:
    """Issue a test capability only from exact evidence in a non-production root."""
    governed_root = validate_project_root(root)
    if governed_root == AUTHORIZED_ROOT.resolve(strict=True):
        raise RevisionAuthorityError("synthetic authority can never target production root")
    _, retained = _regular_project_file(governed_root, SYNTHETIC_AUTHORITY_PATH)
    expected = canonical_synthetic_authority_bytes(root=governed_root, contract=contract)
    if retained != expected:
        raise RevisionAuthorityError("synthetic revision authority is absent or inconsistent")
    return RevisionExecutionPermit(
        root=governed_root,
        contract_id=contract.contract_id,
        lineages=(contract.prior_snapshot, contract.later_snapshot),
        mode="IR_I1_SYNTHETIC",
        authority_sha256=hashlib.sha256(retained).hexdigest().upper(),
        _seal=_PERMIT_SEAL,
    )


def validate_revision_execution_permit(
    permit: RevisionExecutionPermit,
    *,
    root: Path,
    contract: Phase4RevisionComparisonContract,
) -> None:
    """Fail before evidence access unless an opaque permit matches root and contract."""
    governed_root = validate_project_root(root)
    if (
        not isinstance(permit, RevisionExecutionPermit)
        or permit._seal is not _PERMIT_SEAL
        or permit.root != governed_root
        or permit.contract_id != contract.contract_id
        or permit.lineages != (contract.prior_snapshot, contract.later_snapshot)
    ):
        raise RevisionAuthorityError("revision execution permit is absent or does not match")


def validate_revision_lineage_permit(
    permit: RevisionExecutionPermit,
    *,
    root: Path,
    lineage: SnapshotLineage,
) -> None:
    """Restrict companion publication to either exact side of an issued permit."""
    governed_root = validate_project_root(root)
    if (
        not isinstance(permit, RevisionExecutionPermit)
        or permit._seal is not _PERMIT_SEAL
        or permit.root != governed_root
        or lineage not in permit.lineages
    ):
        raise RevisionAuthorityError("revision lineage permit is absent or does not match")
