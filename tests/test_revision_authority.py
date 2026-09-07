"""Dormant IR-A1 split-gate and authenticated synthetic-authority tests."""

from __future__ import annotations

import hashlib
import json
import subprocess
from dataclasses import dataclass, replace
from datetime import date
from pathlib import Path
from typing import Any, cast

import pytest

import mrie.revision.authority as authority_module
from mrie.gold.policy import load_phase4_policy
from mrie.paths import AUTHORIZED_ROOT
from mrie.revision.authority import (
    SYNTHETIC_AUTHORITY_PATH,
    RevisionAuthorityError,
    RevisionExecutionPermit,
    canonical_synthetic_authority_bytes,
    issue_synthetic_revision_permit,
    validate_revision_execution_permit,
    validate_revision_lineage_permit,
)
from mrie.revision.contract import (
    Phase4RevisionComparisonContract,
    build_revision_comparison_contract,
    revision_configuration_fingerprint,
    revision_dependency_lock_sha256,
)
from mrie.revision.models import ComparisonWindow, SnapshotLineage
from scripts import revision_run as launcher
from tests.support import create_governed_root


@dataclass(frozen=True, slots=True)
class ActivatedRoot:
    root: Path
    design_commit: str
    reviewed_commit: str
    activation_commit: str
    launcher_sha256: str
    source_inventory_sha256: str
    runtime_files: tuple[dict[str, object], ...]
    runtime_surface_sha256: str
    contract: Phase4RevisionComparisonContract
    arguments: tuple[str, ...]


def _git(root: Path, *arguments: str) -> str:
    completed = subprocess.run(
        ["git", *arguments],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    )
    return completed.stdout.strip()


def _commit(root: Path, message: str) -> str:
    _git(root, "add", "--all")
    _git(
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
    return _git(root, "rev-parse", "HEAD")


def _canonical(document: object) -> bytes:
    return json.dumps(
        document,
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def _arguments() -> tuple[str, ...]:
    return (
        "--prior-raw-snapshot-id",
        "raw-prior",
        "--prior-raw-manifest-sha256",
        "A" * 64,
        "--prior-silver-snapshot-id",
        "silver-prior",
        "--prior-silver-manifest-sha256",
        "B" * 64,
        "--later-raw-snapshot-id",
        "raw-later",
        "--later-raw-manifest-sha256",
        "C" * 64,
        "--later-silver-snapshot-id",
        "silver-later",
        "--later-silver-manifest-sha256",
        "D" * 64,
    )


def _build_activated_root(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> ActivatedRoot:
    root = create_governed_root(tmp_path / "split-gate-project").resolve()
    (root / ".gitignore").write_bytes(b".venv/\n*.pyc\n*.pyd\n__pycache__/\n")
    _git(root, "init", "--quiet")
    _git(root, "config", "core.autocrlf", "false")
    design_commit = _commit(root, "synthetic accepted design")
    monkeypatch.setattr(authority_module, "IR_D1_ACCEPTED_COMMIT", design_commit)
    monkeypatch.setattr(launcher, "IR_D1_ACCEPTED_COMMIT", design_commit)

    launcher_payload = Path(launcher.__file__).read_bytes()
    launcher_path = root / launcher.LAUNCHER_RELATIVE_PATH
    launcher_path.parent.mkdir(parents=True, exist_ok=True)
    launcher_path.write_bytes(launcher_payload)
    for relative, payload in {
        "src/mrie/__init__.py": b'"""Synthetic reviewed MRIE package."""\n',
        "src/mrie/revision/__init__.py": b'"""Synthetic reviewed revision package."""\n',
        "src/mrie/revision/probe.py": b"VALUE = 'REVIEWED'\n",
    }.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
    policy_relative = Path("config/research/phase4_baseline.v1.yaml")
    policy_path = root / policy_relative
    policy_path.parent.mkdir(parents=True, exist_ok=True)
    policy_path.write_bytes((AUTHORIZED_ROOT / policy_relative).read_bytes())
    (root / "requirements.lock").write_bytes(b"synthetic reviewed lock\n")
    reviewed_commit = _commit(root, "reviewed offline implementation")

    launcher_sha256 = hashlib.sha256(launcher_payload).hexdigest().upper()
    (
        _sources,
        source_inventory_sha256,
        runtime_files,
        runtime_surface_sha256,
    ) = launcher._runtime_surface_from_reviewed_commit(
        root,
        reviewed_commit=reviewed_commit,
        launcher_sha256=launcher_sha256,
    )
    policy, policy_sha256 = load_phase4_policy(root)
    prior = SnapshotLineage(
        raw_snapshot_id="raw-prior",
        raw_snapshot_manifest_sha256="A" * 64,
        silver_snapshot_id="silver-prior",
        silver_snapshot_manifest_sha256="B" * 64,
    )
    later = SnapshotLineage(
        raw_snapshot_id="raw-later",
        raw_snapshot_manifest_sha256="C" * 64,
        silver_snapshot_id="silver-later",
        silver_snapshot_manifest_sha256="D" * 64,
    )
    contract = build_revision_comparison_contract(
        policy,
        policy_sha256,
        prior_snapshot=prior,
        later_snapshot=later,
        comparison_window=ComparisonWindow(
            first_session=date(2025, 1, 27),
            last_session=date(2026, 8, 28),
            session_count=400,
        ),
        implementation_identity="mrie.revision-runtime.v4:synthetic-reviewed",
        configuration_fingerprint=revision_configuration_fingerprint(root),
        dependency_lock_sha256=revision_dependency_lock_sha256(root),
    )
    arguments = _arguments()
    scope = authority_module._execution_scope(
        root=root,
        contract=contract,
        implementation_commit=reviewed_commit,
        launcher_sha256=launcher_sha256,
        source_inventory_sha256=source_inventory_sha256,
        reviewed_runtime_files=tuple(runtime_files),
        reviewed_runtime_surface_sha256=runtime_surface_sha256,
        command_identity=authority_module.revision_command_identity(arguments),
    )
    scope_sha256 = hashlib.sha256(_canonical(scope)).hexdigest().upper()
    review = {
        "schema_version": "mrie.ir_i1_independent_review.v1",
        "decision": "APPROVE",
        "p1_count": 0,
        "p2_count": 0,
        "p3_count": 0,
        "reviewed_implementation_commit": reviewed_commit,
        "contract_id": contract.contract_id,
        "runtime_surface_identity": contract.implementation_identity,
        "source_inventory_sha256": source_inventory_sha256,
        "reviewed_runtime_surface_sha256": runtime_surface_sha256,
        "execution_scope_sha256": scope_sha256,
    }
    user = {
        "schema_version": "mrie.ir_a1_user_authorization.v1",
        "checkpoint_id": "IR-A1",
        "state": "AUTHORIZED",
        "reviewed_implementation_commit": reviewed_commit,
        "contract_id": contract.contract_id,
        "runtime_surface_identity": contract.implementation_identity,
        "execution_scope_sha256": scope_sha256,
    }
    review_bytes = _canonical(review)
    user_bytes = _canonical(user)
    current_phase_bytes = (
        b"# Synthetic CURRENT_PHASE\n\n"
        b"**Active checkpoint:** `IR-A1 - Synthetic paired analysis`.\n"
    )
    for record_path, payload in (
        (authority_module.IR_I1_INDEPENDENT_REVIEW_PATH, review_bytes),
        (authority_module.IR_A1_USER_AUTHORIZATION_PATH, user_bytes),
        (authority_module.CURRENT_PHASE_PATH, current_phase_bytes),
    ):
        path = root / record_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
    authority = {
        "schema_version": "mrie.ir_a1_runtime_authority.v1",
        "checkpoint_id": "IR-A1",
        "state": "ACTIVE",
        "execution_scope": scope,
        "execution_scope_sha256": scope_sha256,
        "user_authorization_sha256": hashlib.sha256(user_bytes).hexdigest().upper(),
        "independent_review_sha256": hashlib.sha256(review_bytes).hexdigest().upper(),
        "current_phase_sha256": hashlib.sha256(current_phase_bytes).hexdigest().upper(),
    }
    authority_path = root / authority_module.IR_A1_RUNTIME_AUTHORITY_PATH
    authority_path.parent.mkdir(parents=True, exist_ok=True)
    authority_path.write_bytes(_canonical(authority))
    (root / "docs/manifests/ir_r1_outcome.md").write_bytes(
        b"# Legitimate intervening IR-R1 governance evidence\n"
    )
    activation_commit = _commit(root, "activate synthetic IR-A1")
    return ActivatedRoot(
        root=root,
        design_commit=design_commit,
        reviewed_commit=reviewed_commit,
        activation_commit=activation_commit,
        launcher_sha256=launcher_sha256,
        source_inventory_sha256=source_inventory_sha256,
        runtime_files=tuple(runtime_files),
        runtime_surface_sha256=runtime_surface_sha256,
        contract=contract,
        arguments=arguments,
    )


def test_valid_governance_descendant_passes_both_preimport_and_internal_gate(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    activated = _build_activated_root(tmp_path, monkeypatch)
    monkeypatch.setattr(authority_module, "AUTHORIZED_ROOT", activated.root)

    sources, inventory_sha256 = launcher._validate_production_authority_before_import(
        activated.root,
        launcher_sha256=activated.launcher_sha256,
        revision_arguments=activated.arguments,
    )
    permit = authority_module.issue_ir_a1_execution_permit(
        root=activated.root,
        contract=activated.contract,
        launcher_sha256=activated.launcher_sha256,
        source_inventory_sha256=activated.source_inventory_sha256,
        command_identity=authority_module.revision_command_identity(activated.arguments),
    )

    assert sources["src/mrie/revision/probe.py"] == b"VALUE = 'REVIEWED'\n"
    assert inventory_sha256 == activated.source_inventory_sha256
    assert isinstance(permit, RevisionExecutionPermit)
    assert permit.mode == "IR_A1_PRODUCTION"
    assert "--created-at" not in activated.arguments
    assert (activated.root / "docs/manifests/ir_r1_outcome.md").is_file()


def test_activation_cannot_be_the_reviewed_commit_it_contains(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    activated = _build_activated_root(tmp_path, monkeypatch)

    with pytest.raises(
        authority_module.RevisionAuthorityError,
        match="must follow the reviewed implementation",
    ):
        authority_module._validate_activation_commit(
            activated.root,
            reviewed_commit=activated.activation_commit,
            launcher_sha256=activated.launcher_sha256,
            source_inventory_sha256=activated.source_inventory_sha256,
            reviewed_runtime_files=list(activated.runtime_files),
            reviewed_runtime_surface_sha256=activated.runtime_surface_sha256,
        )


@pytest.mark.parametrize(
    "relative_path",
    (
        "src/mrie/revision/probe.py",
        "scripts/revision_run.py",
        "config/research/phase4_baseline.v1.yaml",
        "requirements.lock",
        "unrelated.bin",
    ),
)
def test_activation_rejects_any_postreview_runtime_or_nondocument_change(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    relative_path: str,
) -> None:
    activated = _build_activated_root(tmp_path, monkeypatch)
    path = activated.root / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("ab") as handle:
        handle.write(b"forbidden-postreview-change\n")
    _commit(activated.root, f"forbidden change {relative_path}")

    with pytest.raises(SystemExit, match="governance paths"):
        launcher._validate_production_authority_before_import(
            activated.root,
            launcher_sha256=activated.launcher_sha256,
            revision_arguments=activated.arguments,
        )


@pytest.mark.parametrize(
    "payload",
    (
        b"# no active checkpoint\n",
        b"**Active checkpoint:** `IR-I1`.\n",
        (b"**Active checkpoint:** `IR-A1`.\n**Active checkpoint:** `IR-I1`.\n"),
    ),
)
def test_active_checkpoint_parser_rejects_absent_stale_or_duplicate_lines(
    payload: bytes,
) -> None:
    with pytest.raises(SystemExit, match="CURRENT_PHASE"):
        launcher._require_active_ir_a1(payload)


def test_missing_authority_refuses_before_reviewed_runtime_access(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    activated = _build_activated_root(tmp_path, monkeypatch)
    (activated.root / launcher.AUTHORITY_RELATIVE_PATH).unlink()
    runtime_reached = False

    def forbidden_runtime(*_args: object, **_kwargs: object) -> object:
        nonlocal runtime_reached
        runtime_reached = True
        raise AssertionError("missing authority reached runtime source")

    monkeypatch.setattr(launcher, "_runtime_surface_from_reviewed_commit", forbidden_runtime)
    with pytest.raises(SystemExit, match="runtime file cannot be read safely"):
        launcher._validate_production_authority_before_import(
            activated.root,
            launcher_sha256=activated.launcher_sha256,
            revision_arguments=activated.arguments,
        )
    assert runtime_reached is False


def test_synthetic_launcher_authority_hard_rejects_production_root() -> None:
    with pytest.raises(SystemExit, match="cannot target the production root"):
        launcher.canonical_synthetic_launcher_authority_bytes(
            root=launcher.EXPECTED_ROOT,
            launcher_sha256="A" * 64,
        )


@pytest.mark.parametrize(
    "payload",
    (
        b"\xff",
        b"[]",
        b'{"key":1,"key":2}',
        b'{"key":NaN}',
        b'{ "key": 1 }',
    ),
)
def test_authority_document_parser_rejects_invalid_or_noncanonical_json(payload: bytes) -> None:
    with pytest.raises(RevisionAuthorityError, match="canonical JSON"):
        authority_module._parse_canonical_document(payload, label="synthetic authority")


def test_revision_command_identity_is_exact_and_rejects_ambiguous_arguments() -> None:
    arguments = _arguments()
    assert authority_module.revision_command_identity(arguments) == (
        authority_module.revision_command_identity(tuple(arguments))
    )
    assert authority_module.revision_command_identity(arguments) != (
        authority_module.revision_command_identity(arguments[:-2])
    )
    for invalid in (("",), ("embedded\x00null",), (cast(str, 1),)):
        with pytest.raises(RevisionAuthorityError, match="input is invalid"):
            authority_module.revision_command_identity(invalid)


@pytest.mark.parametrize(
    ("function", "value", "message"),
    (
        (authority_module._require_commit_id, "A" * 40, "Git commit"),
        (authority_module._require_commit_id, "a" * 39, "Git commit"),
        (authority_module._require_sha256, "a" * 64, "SHA-256"),
        (authority_module._require_sha256, "A" * 63, "SHA-256"),
    ),
)
def test_authority_identity_parsers_require_canonical_case_and_length(
    function: object,
    value: str,
    message: str,
) -> None:
    validator = cast(Any, function)
    with pytest.raises(RevisionAuthorityError, match=message):
        validator(value, label="test identity")


def test_active_checkpoint_parser_accepts_ir_a1_and_rejects_invalid_utf8() -> None:
    authority_module._require_active_ir_a1(b"**Active checkpoint:** `IR-A1`.\n")
    authority_module._require_active_ir_a1(
        b"**Active checkpoint:** `IR-A1 - Paired revision analysis`.\n"
    )
    with pytest.raises(RevisionAuthorityError, match="UTF-8"):
        authority_module._require_active_ir_a1(b"\xff")


def _write_synthetic_authority(activated: ActivatedRoot) -> RevisionExecutionPermit:
    payload = canonical_synthetic_authority_bytes(
        root=activated.root,
        contract=activated.contract,
    )
    path = activated.root / SYNTHETIC_AUTHORITY_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    return issue_synthetic_revision_permit(
        root=activated.root,
        contract=activated.contract,
    )


def test_synthetic_permit_is_opaque_root_contract_and_lineage_bound(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    activated = _build_activated_root(tmp_path, monkeypatch)
    permit = _write_synthetic_authority(activated)

    validate_revision_execution_permit(
        permit,
        root=activated.root,
        contract=activated.contract,
    )
    validate_revision_lineage_permit(
        permit,
        root=activated.root,
        lineage=activated.contract.prior_snapshot,
    )
    assert permit.mode == "IR_I1_SYNTHETIC"

    for forged in (
        replace(permit, contract_id="forged-contract"),
        replace(permit, lineages=(permit.lineages[1], permit.lineages[0])),
        replace(permit, _seal=object()),
    ):
        with pytest.raises(RevisionAuthorityError, match="permit"):
            validate_revision_execution_permit(
                forged,
                root=activated.root,
                contract=activated.contract,
            )

    foreign = SnapshotLineage(
        raw_snapshot_id="raw-foreign",
        raw_snapshot_manifest_sha256="E" * 64,
        silver_snapshot_id="silver-foreign",
        silver_snapshot_manifest_sha256="F" * 64,
    )
    with pytest.raises(RevisionAuthorityError, match="lineage permit"):
        validate_revision_lineage_permit(
            permit,
            root=activated.root,
            lineage=foreign,
        )

    authority_path = activated.root / SYNTHETIC_AUTHORITY_PATH
    authority_path.write_bytes(authority_path.read_bytes() + b"\n")
    with pytest.raises(RevisionAuthorityError, match="absent or inconsistent"):
        issue_synthetic_revision_permit(
            root=activated.root,
            contract=activated.contract,
        )


@pytest.mark.parametrize(
    ("case", "message"),
    (
        ("design_ancestry", "accepted IR-D1"),
        ("reviewed_ancestry", "does not descend"),
        ("governance_paths", "governance paths"),
        ("inventory", "inventory identity"),
        ("runtime_files", "surface list"),
        ("runtime_surface", "surface identity"),
    ),
)
def test_activation_commit_rejects_each_ancestry_scope_and_runtime_mismatch(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    case: str,
    message: str,
) -> None:
    design = "a" * 40
    reviewed = "b" * 40
    head = "c" * 40
    monkeypatch.setattr(authority_module, "IR_D1_ACCEPTED_COMMIT", design)

    def git_line(_root: Path, *arguments: str, label: str) -> str:
        del label
        if arguments[:2] == ("rev-parse", "HEAD"):
            return head
        if arguments[:2] == ("merge-base", design):
            return "d" * 40 if case == "design_ancestry" else design
        if arguments[:2] == ("merge-base", reviewed):
            return "d" * 40 if case == "reviewed_ancestry" else reviewed
        raise AssertionError(arguments)

    required_paths = frozenset(authority_module._REQUIRED_ACTIVATION_PATHS)
    changed_paths = (
        required_paths | {"src/mrie/forbidden.py"} if case == "governance_paths" else required_paths
    )
    actual_files = ({"path": "src/mrie/revision/probe.py"},)
    monkeypatch.setattr(authority_module, "_git_line", git_line)
    monkeypatch.setattr(authority_module, "_changed_paths", lambda *_: changed_paths)
    monkeypatch.setattr(
        authority_module,
        "_reviewed_runtime_surface",
        lambda *_args, **_kwargs: ("I" * 64, actual_files, "S" * 64),
    )

    source_inventory = "X" * 64 if case == "inventory" else "I" * 64
    reviewed_files: object = [] if case == "runtime_files" else list(actual_files)
    runtime_surface: object = "X" * 64 if case == "runtime_surface" else "S" * 64
    with pytest.raises(RevisionAuthorityError, match=message):
        authority_module._validate_activation_commit(
            tmp_path,
            reviewed_commit=reviewed,
            launcher_sha256="L" * 64,
            source_inventory_sha256=source_inventory,
            reviewed_runtime_files=reviewed_files,
            reviewed_runtime_surface_sha256=runtime_surface,
        )
