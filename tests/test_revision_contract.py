"""Frozen baseline-policy binding and comparison-manifest tests."""

from __future__ import annotations

import hashlib
import importlib.machinery
import inspect
import json
import os
import subprocess
import sys
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any, cast

import pytest
from pydantic import ValidationError

import mrie.revision.contract as contract_module
import mrie.revision.paired as paired_module
import mrie.revision.run as run_module
import mrie.sources.incremental_rehearsal as incremental_rehearsal_module
from mrie.gold.policy import PHASE4_POLICY_V1_SHA256, Phase4Policy, load_phase4_policy
from mrie.paths import AUTHORIZED_ROOT, is_reparse_stat, safe_write_new_bytes
from mrie.revision import (
    FROZEN_ANALYTICAL_POLICY_SHA256,
    AnalyticalPolicyBinding,
    CanonicalComparisonKey,
    ComparisonStatus,
    ComparisonWindow,
    NotComparableReason,
    Phase4RevisionComparisonContract,
    RevisionComparisonArtifacts,
    RevisionComparisonResult,
    RevisionContractError,
    RevisionValue,
    RevisionValueArtifactReference,
    SidePresence,
    SilverIdentityState,
    SnapshotLineage,
    analytical_policy_document,
    build_contract_from_frozen_policy,
    build_revision_comparison_artifacts,
    build_revision_comparison_contract,
    canonical_comparison_result_bytes,
    canonical_contract_bytes,
    compare_revision_values,
    parse_comparison_result,
    parse_contract,
    parse_manifest,
    reconcile_revision_comparison_artifacts,
    revision_configuration_fingerprint,
    revision_dependency_lock_sha256,
    revision_value_bundle_identity,
    validate_contract_against_policy,
)
from mrie.revision.authority import (
    SYNTHETIC_AUTHORITY_PATH,
    RevisionExecutionPermit,
    canonical_synthetic_authority_bytes,
    issue_synthetic_revision_permit,
)
from mrie.revision.run import RevisionRunError, _canonical_run_bytes, parse_run_bytes
from mrie.settings import load_settings
from mrie.silver.manifests import load_silver_snapshot_manifest
from mrie.silver.publish import build_silver_snapshot
from mrie.sources.incremental_rehearsal import run_incremental_vintage
from tests.support import create_governed_root, skip_windows_symlink_privilege_error

CREATED = datetime(2026, 9, 7, 5, 0, tzinfo=UTC)
WINDOW = ComparisonWindow(
    first_session=date(2025, 1, 27),
    last_session=date(2026, 8, 28),
    session_count=400,
)


def _snapshot(letter: str) -> SnapshotLineage:
    return SnapshotLineage(
        raw_snapshot_id=f"raw-{letter}",
        raw_snapshot_manifest_sha256=letter * 64,
        silver_snapshot_id=f"silver-{letter}",
        silver_snapshot_manifest_sha256=letter * 64,
    )


PRIOR = _snapshot("A")
LATER = _snapshot("B")


def _policy() -> tuple[Phase4Policy, str]:
    return load_phase4_policy(AUTHORIZED_ROOT)


def _contract(
    *,
    root: Path = AUTHORIZED_ROOT,
    implementation_identity: str | None = None,
    configuration_fingerprint: str | None = None,
    dependency_lock_sha256: str | None = None,
) -> Phase4RevisionComparisonContract:
    policy, digest = _policy()
    return build_revision_comparison_contract(
        policy,
        digest,
        prior_snapshot=PRIOR,
        later_snapshot=LATER,
        comparison_window=WINDOW,
        implementation_identity=(
            "implementation-1" if implementation_identity is None else implementation_identity
        ),
        configuration_fingerprint=(
            revision_configuration_fingerprint(root)
            if configuration_fingerprint is None
            else configuration_fingerprint
        ),
        dependency_lock_sha256=(
            revision_dependency_lock_sha256(root)
            if dependency_lock_sha256 is None
            else dependency_lock_sha256
        ),
    )


def _value(snapshot: SnapshotLineage, value: str) -> RevisionValue:
    key = CanonicalComparisonKey(
        instrument_version_id="XLK:mrie.core19.v1",
        session_date=date(2026, 8, 28),
        field_name="price.adjusted_close",
        price_basis="TOTAL_RETURN_ADJUSTED",
        unit="currency_per_share",
        currency="USD",
    )
    return RevisionValue.create(
        key=key,
        value=value,
        snapshot=snapshot,
        observation_id=f"obs-{snapshot.raw_snapshot_id}",
        revision_id=f"rev-{snapshot.raw_snapshot_id}",
        source_record_id=f"src-{snapshot.raw_snapshot_id}",
        source_manifest_id=f"source-{snapshot.raw_snapshot_id}",
        raw_partition_sha256=("D" if snapshot == PRIOR else "E") * 64,
        retrieval_time=CREATED,
    )


def _result() -> RevisionComparisonResult:
    return compare_revision_values(
        [_value(PRIOR, "100")],
        [_value(LATER, "100.5")],
        prior_snapshot=PRIOR,
        later_snapshot=LATER,
        comparison_window=WINDOW,
        structural_changes=(),
    )


def test_analytical_binding_copies_every_governed_policy_section_canonically() -> None:
    policy, _ = _policy()
    document = analytical_policy_document(policy)
    assert set(document) == {
        "policy_identity",
        "input_semantics",
        "calendar_semantics",
        "universe",
        "measures",
        "leadership",
        "handoffs",
        "report_classification",
        "missing_data",
        "invalidation",
    }
    input_semantics = document["input_semantics"]
    calendar_semantics = document["calendar_semantics"]
    assert isinstance(input_semantics, dict)
    assert isinstance(calendar_semantics, dict)
    assert "raw_snapshot_id" not in input_semantics
    assert "first_session" not in calendar_semantics
    binding = AnalyticalPolicyBinding.from_policy(policy)
    assert (
        json.dumps(json.loads(binding.canonical_json), separators=(",", ":"), sort_keys=True)
        == binding.canonical_json
    )
    assert hashlib.sha256(binding.canonical_json.encode()).hexdigest().upper() == binding.sha256


def test_analytical_binding_rejects_invalid_noncanonical_and_mismatched_content() -> None:
    policy, _ = _policy()
    binding = AnalyticalPolicyBinding.from_policy(policy)
    with pytest.raises(ValidationError, match="valid JSON"):
        AnalyticalPolicyBinding(canonical_json="{{", sha256="A" * 64)
    with pytest.raises(ValidationError, match="canonical"):
        AnalyticalPolicyBinding(
            canonical_json=json.dumps(json.loads(binding.canonical_json), indent=2),
            sha256=binding.sha256,
        )
    with pytest.raises(ValidationError, match="hash"):
        AnalyticalPolicyBinding(canonical_json=binding.canonical_json, sha256="A" * 64)


def test_contract_is_deterministic_and_binds_frozen_policy_without_lineage_in_projection() -> None:
    first = _contract()
    second = _contract()
    assert first == second
    assert first.contract_id.startswith("revision-contract-")
    assert first.baseline_policy_sha256 == PHASE4_POLICY_V1_SHA256
    assert first.analytical_parameters.sha256 == FROZEN_ANALYTICAL_POLICY_SHA256
    policy, digest = _policy()
    changed_inputs = policy.inputs.model_copy(
        update={
            "raw_snapshot_id": "different-raw",
            "raw_snapshot_manifest_sha256": "F" * 64,
        }
    )
    lineage_variant = policy.model_copy(update={"inputs": changed_inputs})
    assert AnalyticalPolicyBinding.from_policy(lineage_variant) == first.analytical_parameters
    validate_contract_against_policy(first, policy, digest)


def test_contract_rejects_policy_hash_and_analytical_drift() -> None:
    policy, digest = _policy()
    with pytest.raises(RevisionContractError, match="SHA-256"):
        build_revision_comparison_contract(
            policy,
            "A" * 64,
            prior_snapshot=PRIOR,
            later_snapshot=LATER,
            comparison_window=WINDOW,
            implementation_identity="implementation-1",
            configuration_fingerprint="configuration-1",
            dependency_lock_sha256="C" * 64,
        )
    document = policy.model_dump(mode="python")
    document["measures"]["log_return"]["formula"] = "drifted formula"
    drifted = Phase4Policy.model_validate(document)
    with pytest.raises(RevisionContractError, match="analytical parameters"):
        build_revision_comparison_contract(
            drifted,
            digest,
            prior_snapshot=PRIOR,
            later_snapshot=LATER,
            comparison_window=WINDOW,
            implementation_identity="implementation-1",
            configuration_fingerprint="configuration-1",
            dependency_lock_sha256="C" * 64,
        )
    with pytest.raises(RevisionContractError, match="analytical parameters"):
        validate_contract_against_policy(_contract(), drifted, digest)
    with pytest.raises(ValidationError, match="frozen analytical policy"):
        Phase4RevisionComparisonContract.create(
            baseline_policy_sha256=digest,
            analytical_parameters=AnalyticalPolicyBinding.from_policy(drifted),
            prior_snapshot=PRIOR,
            later_snapshot=LATER,
            comparison_window=WINDOW,
            implementation_identity="implementation-1",
            configuration_fingerprint="configuration-1",
            dependency_lock_sha256="C" * 64,
        )


def test_contract_model_rejects_wrong_window_same_vintage_hash_and_identity() -> None:
    contract = _contract()
    payload = contract.model_dump(mode="python")
    payload["comparison_window"] = ComparisonWindow(
        first_session=date(2025, 1, 27),
        last_session=date(2026, 8, 27),
        session_count=399,
    )
    with pytest.raises(ValidationError, match="400-session"):
        Phase4RevisionComparisonContract.model_validate(payload, strict=True)
    payload = contract.model_dump(mode="python")
    payload["later_snapshot"] = PRIOR
    with pytest.raises(ValidationError, match="distinct raw"):
        Phase4RevisionComparisonContract.model_validate(payload, strict=True)
    payload = contract.model_dump(mode="python")
    payload["later_snapshot"] = LATER.model_copy(update={"raw_snapshot_id": PRIOR.raw_snapshot_id})
    with pytest.raises(ValidationError, match="distinct raw"):
        Phase4RevisionComparisonContract.model_validate(payload, strict=True)
    payload = contract.model_dump(mode="python")
    payload["later_snapshot"] = LATER.model_copy(
        update={
            "raw_snapshot_manifest_sha256": PRIOR.raw_snapshot_manifest_sha256,
        }
    )
    with pytest.raises(ValidationError, match="distinct raw"):
        Phase4RevisionComparisonContract.model_validate(payload, strict=True)
    payload = contract.model_dump(mode="python")
    payload["later_snapshot"] = LATER.model_copy(
        update={"silver_snapshot_id": PRIOR.silver_snapshot_id}
    )
    with pytest.raises(ValidationError, match="distinct silver"):
        Phase4RevisionComparisonContract.model_validate(payload, strict=True)
    payload = contract.model_dump(mode="python")
    payload["later_snapshot"] = LATER.model_copy(
        update={
            "silver_snapshot_manifest_sha256": PRIOR.silver_snapshot_manifest_sha256,
        }
    )
    with pytest.raises(ValidationError, match="distinct silver"):
        Phase4RevisionComparisonContract.model_validate(payload, strict=True)
    payload = contract.model_dump(mode="python")
    payload["baseline_policy_sha256"] = "A" * 64
    with pytest.raises(ValidationError, match="frozen baseline"):
        Phase4RevisionComparisonContract.model_validate(payload, strict=True)
    payload = contract.model_dump(mode="python")
    payload["contract_id"] = "tampered"
    with pytest.raises(ValidationError, match="identity"):
        Phase4RevisionComparisonContract.model_validate(payload, strict=True)


def test_existing_strict_policy_loader_builds_the_same_contract() -> None:
    contract = build_contract_from_frozen_policy(
        AUTHORIZED_ROOT,
        prior_snapshot=PRIOR,
        later_snapshot=LATER,
        comparison_window=WINDOW,
        implementation_identity="implementation-1",
        configuration_fingerprint=revision_configuration_fingerprint(AUTHORIZED_ROOT),
        dependency_lock_sha256=revision_dependency_lock_sha256(AUTHORIZED_ROOT),
    )
    assert contract == _contract()


def test_configuration_fingerprint_has_no_caller_selected_read_namespace() -> None:
    parameters = inspect.signature(revision_configuration_fingerprint).parameters
    assert tuple(parameters) == ("root",)
    unsafe_fingerprint = cast(Any, revision_configuration_fingerprint)

    for name, forbidden in (
        ("raw_path", Path("data/private")),
        ("silver_path", Path("src/mrie")),
    ):
        with pytest.raises(TypeError):
            unsafe_fingerprint(AUTHORIZED_ROOT, **{name: forbidden})


def test_contract_canonical_round_trip_refuses_invalid_and_noncanonical_bytes() -> None:
    contract = _contract()
    payload = canonical_contract_bytes(contract)
    assert parse_contract(payload) == contract
    with pytest.raises(RevisionContractError, match="not canonical"):
        parse_contract(payload + b"\n")
    with pytest.raises(RevisionContractError, match="invalid"):
        parse_contract(b"{")


def test_policy_validation_rejects_a_constructed_contract_that_bypassed_validation() -> None:
    policy, digest = _policy()
    contract = _contract()
    forged = Phase4RevisionComparisonContract.model_construct(
        **(contract.model_dump(mode="python") | {"contract_id": "revision-contract-forged"})
    )

    with pytest.raises(RevisionContractError, match="strict revalidation"):
        validate_contract_against_policy(forged, policy, digest)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("implementation_identity", "mrie.revision-runtime.v1:forged"),
        ("configuration_fingerprint", "A" * 64),
        ("dependency_lock_sha256", "B" * 64),
    ],
)
def test_manifest_rejects_runtime_binding_mismatch_before_loading_evidence(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    field: str,
    value: str,
) -> None:
    root, _, _ = _artifact_root(tmp_path)
    overrides = {field: value}
    contract = _contract(root=root, **overrides)
    permit = _permit_for(root, contract)
    evidence_opened = False

    def forbidden_evidence_load(**_kwargs: object) -> tuple[object, object, datetime]:
        nonlocal evidence_opened
        evidence_opened = True
        raise AssertionError("runtime mismatch reached evidence loading")

    monkeypatch.setattr(
        contract_module,
        "_load_verified_revision_side",
        forbidden_evidence_load,
    )
    monkeypatch.setattr(
        contract_module,
        "require_revision_source_only_runtime",
        lambda _root: "implementation-1",
    )
    with pytest.raises(RevisionContractError, match="runtime implementation/configuration/lock"):
        build_revision_comparison_artifacts(
            contract,
            root=root,
            permit=permit,
        )
    assert evidence_opened is False


def _artifact_root(
    tmp_path: Path,
) -> tuple[Path, Phase4RevisionComparisonContract, RevisionExecutionPermit]:
    root = create_governed_root(tmp_path / "artifact-project")
    (root / "requirements.lock").write_bytes(b"synthetic artifact lock\n")
    policy_relative = Path("config/research/phase4_baseline.v1.yaml")
    policy_destination = root / policy_relative
    policy_destination.parent.mkdir(parents=True, exist_ok=True)
    policy_destination.write_bytes((AUTHORIZED_ROOT / policy_relative).read_bytes())
    contract = _contract(root=root)
    return root, contract, _permit_for(root, contract)


def _permit_for(
    root: Path,
    contract: Phase4RevisionComparisonContract,
) -> RevisionExecutionPermit:
    authority_path = root / SYNTHETIC_AUTHORITY_PATH
    authority_path.parent.mkdir(parents=True, exist_ok=True)
    authority_path.write_bytes(canonical_synthetic_authority_bytes(root=root, contract=contract))
    return issue_synthetic_revision_permit(root=root, contract=contract)


def _published_side(lineage: SnapshotLineage, character: str) -> SimpleNamespace:
    content_sha256 = character * 64
    bundle_id = revision_value_bundle_identity(lineage)
    relative_path = (
        Path("data/gold/revision-evidence/revision-values")
        / bundle_id
        / f"revision-values-{content_sha256}.json"
    ).as_posix()
    return SimpleNamespace(
        bundle_id=bundle_id,
        relative_path=relative_path,
        content_sha256=content_sha256,
        byte_count=123,
        record_count=1,
    )


def _install_fake_recompute(
    monkeypatch: pytest.MonkeyPatch,
    result: RevisionComparisonResult,
    *,
    prior_eligible_at: datetime = CREATED - timedelta(minutes=2),
    later_eligible_at: datetime = CREATED - timedelta(minutes=1),
) -> list[SnapshotLineage]:
    loaded: list[SnapshotLineage] = []

    def fake_load_verified_side(**kwargs: object) -> tuple[object, object, datetime, object]:
        lineage = kwargs["lineage"]
        assert isinstance(lineage, SnapshotLineage)
        loaded.append(lineage)
        character = "C" if lineage == PRIOR else "D"
        return (
            object(),
            object(),
            prior_eligible_at if lineage == PRIOR else later_eligible_at,
            _published_side(lineage, character),
        )

    monkeypatch.setattr(
        contract_module,
        "require_revision_source_only_runtime",
        lambda _root: "implementation-1",
    )
    monkeypatch.setattr(contract_module, "_load_verified_revision_side", fake_load_verified_side)
    monkeypatch.setattr(
        paired_module,
        "compare_paired_revision_values",
        lambda *_args: SimpleNamespace(result=result),
    )
    return loaded


def test_full_artifacts_publish_contract_then_result_then_manifest_and_round_trip(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, contract, permit = _artifact_root(tmp_path)
    result = _result()
    loaded = _install_fake_recompute(monkeypatch, result)
    writes: list[str] = []
    real_write = safe_write_new_bytes

    def tracked_write(path: Path, payload: bytes, governed_root: Path) -> None:
        writes.append(path.name)
        real_write(path, payload, governed_root)

    monkeypatch.setattr(contract_module, "safe_write_new_bytes", tracked_write)
    artifacts = build_revision_comparison_artifacts(
        contract,
        root=root,
        permit=permit,
    )
    assert loaded == [contract.prior_snapshot, contract.later_snapshot]
    assert isinstance(artifacts, RevisionComparisonArtifacts)
    assert artifacts.result == result
    assert artifacts.manifest.created_at == CREATED - timedelta(minutes=1)
    assert writes == [
        Path(artifacts.contract_relative_path).name,
        Path(artifacts.result_relative_path).name,
        Path(artifacts.manifest_relative_path).name,
    ]
    assert parse_contract(artifacts.contract_payload) == contract
    assert parse_comparison_result(artifacts.result_payload) == result
    assert parse_manifest(artifacts.manifest_payload) == artifacts.manifest
    assert (
        reconcile_revision_comparison_artifacts(
            contract,
            manifest_payload=artifacts.manifest_payload,
            result_payload=artifacts.result_payload,
        )
        == artifacts
    )
    assert artifacts.manifest.prior_revision_values.bundle_id == revision_value_bundle_identity(
        PRIOR
    )
    assert artifacts.manifest.comparison_result_relative_path == artifacts.result_relative_path
    assert artifacts.manifest.contract_relative_path == artifacts.contract_relative_path
    assert Path(artifacts.contract_relative_path).name.endswith(
        f"{hashlib.sha256(artifacts.contract_payload).hexdigest().upper()}.json"
    )
    assert Path(artifacts.result_relative_path).name.endswith(
        f"{hashlib.sha256(artifacts.result_payload).hexdigest().upper()}.json"
    )
    assert Path(artifacts.manifest_relative_path).name.endswith(
        f"{hashlib.sha256(artifacts.manifest_payload).hexdigest().upper()}.json"
    )
    repeated = build_revision_comparison_artifacts(
        contract,
        root=root,
        permit=permit,
    )
    assert repeated == artifacts
    assert len(writes) == 3
    assert canonical_comparison_result_bytes(result) == artifacts.result_payload
    with pytest.raises(RevisionContractError, match="not canonical"):
        parse_comparison_result(artifacts.result_payload + b"\n")
    with pytest.raises(RevisionContractError, match="invalid"):
        parse_comparison_result(b"not-json")


def test_run_envelope_retains_and_reconciles_full_comparison_detail(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, contract, permit = _artifact_root(tmp_path)
    result = _result()
    _install_fake_recompute(monkeypatch, result)
    artifacts = build_revision_comparison_artifacts(
        contract,
        root=root,
        permit=permit,
    )
    payload = _canonical_run_bytes(
        contract_payload=artifacts.contract_payload,
        manifest_payload=artifacts.manifest_payload,
        result_payload=artifacts.result_payload,
    )
    parsed = parse_run_bytes(payload)
    document = json.loads(payload)

    assert parsed.contract == contract
    assert parsed.comparison == artifacts
    assert (
        document["comparison_result"]["records"] == json.loads(artifacts.result_payload)["records"]
    )
    assert document["comparison_result"]["instrument_window_status_summaries"]
    assert document["comparison_result"]["limitations"] == list(result.limitations)
    document["comparison_result"]["limitations"] = document["comparison_result"]["limitations"][:-1]
    tampered_result = json.dumps(
        document["comparison_result"],
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    document["comparison_result_sha256"] = hashlib.sha256(tampered_result).hexdigest().upper()
    document["comparison_result_byte_count"] = len(tampered_result)
    with pytest.raises(RevisionRunError, match="artifacts do not reconcile"):
        parse_run_bytes(
            json.dumps(
                document,
                allow_nan=False,
                ensure_ascii=False,
                separators=(",", ":"),
                sort_keys=True,
            ).encode("utf-8")
        )


def test_manifest_creation_time_is_exact_maximum_of_authenticated_parents(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, contract, permit = _artifact_root(tmp_path)
    prior_eligible_at = CREATED + timedelta(minutes=2)
    later_eligible_at = CREATED + timedelta(minutes=1)
    _install_fake_recompute(
        monkeypatch,
        _result(),
        prior_eligible_at=prior_eligible_at,
        later_eligible_at=later_eligible_at,
    )

    artifacts = build_revision_comparison_artifacts(
        contract,
        root=root,
        permit=permit,
    )

    assert artifacts.manifest.created_at == prior_eligible_at


def test_full_artifact_publication_resumes_contract_only_but_refuses_manifest_only(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, contract, permit = _artifact_root(tmp_path)
    result = _result()
    _install_fake_recompute(monkeypatch, result)
    real_write = safe_write_new_bytes
    failed = False

    def interrupted_write(path: Path, payload: bytes, governed_root: Path) -> None:
        nonlocal failed
        if path.name.startswith("comparison-result-") and not failed:
            failed = True
            raise OSError("synthetic interruption after contract publication")
        real_write(path, payload, governed_root)

    monkeypatch.setattr(contract_module, "safe_write_new_bytes", interrupted_write)
    with pytest.raises(OSError, match="synthetic interruption"):
        build_revision_comparison_artifacts(
            contract,
            root=root,
            permit=permit,
        )
    monkeypatch.setattr(contract_module, "safe_write_new_bytes", real_write)
    artifacts = build_revision_comparison_artifacts(
        contract,
        root=root,
        permit=permit,
    )
    contract_path = root / artifacts.contract_relative_path
    result_path = root / artifacts.result_relative_path
    manifest_path = root / artifacts.manifest_relative_path
    assert contract_path.is_file() and result_path.is_file() and manifest_path.is_file()
    contract_path.unlink()
    result_path.unlink()
    with pytest.raises(RevisionContractError, match="ambiguous or incomplete"):
        build_revision_comparison_artifacts(
            contract,
            root=root,
            permit=permit,
        )


def test_artifact_boundary_reloads_complete_parent_and_child_graphs(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original_fixture_documents = incremental_rehearsal_module._fixture_documents

    def fixture_documents_with_explicit_zero(
        symbol: str,
        sessions: tuple[Any, ...],
    ) -> tuple[bytes, bytes]:
        raw_payload, aligned_payload = original_fixture_documents(symbol, sessions)
        if symbol != "XLK":
            return raw_payload, aligned_payload
        document = json.loads(raw_payload)
        result = document["chart"]["result"][0]
        timestamp = result["timestamp"][-1]
        result["events"] = {"dividends": {str(timestamp): {"amount": 0, "date": timestamp}}}
        return (
            json.dumps(
                document,
                allow_nan=False,
                ensure_ascii=False,
                separators=(",", ":"),
                sort_keys=True,
            ).encode("utf-8"),
            aligned_payload,
        )

    monkeypatch.setattr(
        incremental_rehearsal_module,
        "_fixture_documents",
        fixture_documents_with_explicit_zero,
    )
    monkeypatch.setattr(
        contract_module,
        "require_revision_source_only_runtime",
        lambda root: "test-source-only-runtime",
    )
    outer_root = create_governed_root(tmp_path / "project")
    (outer_root / "requirements.lock").write_bytes(b"synthetic revision boundary lock\n")
    rehearsal = run_incremental_vintage(
        mode="REHEARSE",
        root=outer_root,
        cutoff=date(2026, 9, 4),
        run_id="ir-i1-revision-boundary",
        destination="revision-boundary",
    )
    evidence_root = rehearsal.destination_root
    (evidence_root / "requirements.lock").write_bytes(b"synthetic revision boundary lock\n")
    policy_relative_path = Path("config/research/phase4_baseline.v1.yaml")
    policy_destination = evidence_root / policy_relative_path
    policy_destination.parent.mkdir(parents=True)
    policy_destination.write_bytes((AUTHORIZED_ROOT / policy_relative_path).read_bytes())
    base_configuration = Path("config/base.yaml")
    (evidence_root / base_configuration).write_bytes(
        (AUTHORIZED_ROOT / base_configuration).read_bytes()
    )

    settings = load_settings(
        root=evidence_root,
        explicit={"project": {"authorized_root": str(evidence_root)}},
        environment={},
        expected_root=None,
    )
    prior_silver = build_silver_snapshot(
        settings,
        rehearsal.parent_snapshot_id,
        code_identity="synthetic-revision-boundary",
    )
    later_silver = build_silver_snapshot(
        settings,
        rehearsal.child_snapshot_id,
        code_identity="synthetic-revision-boundary",
    )
    policy, policy_sha256 = load_phase4_policy(evidence_root)
    contract = build_revision_comparison_contract(
        policy,
        policy_sha256,
        prior_snapshot=SnapshotLineage(
            raw_snapshot_id=rehearsal.parent_snapshot_id,
            raw_snapshot_manifest_sha256=rehearsal.parent_snapshot_sha256,
            silver_snapshot_id=prior_silver.snapshot_id,
            silver_snapshot_manifest_sha256=prior_silver.snapshot_manifest_sha256,
        ),
        later_snapshot=SnapshotLineage(
            raw_snapshot_id=rehearsal.child_snapshot_id,
            raw_snapshot_manifest_sha256=rehearsal.child_snapshot_sha256,
            silver_snapshot_id=later_silver.snapshot_id,
            silver_snapshot_manifest_sha256=later_silver.snapshot_manifest_sha256,
        ),
        comparison_window=WINDOW,
        implementation_identity="test-source-only-runtime",
        configuration_fingerprint=revision_configuration_fingerprint(evidence_root),
        dependency_lock_sha256=revision_dependency_lock_sha256(evidence_root),
    )

    permit = _permit_for(evidence_root, contract)
    artifacts = build_revision_comparison_artifacts(
        contract,
        root=evidence_root,
        permit=permit,
    )

    assert artifacts.manifest.contract_id == contract.contract_id
    assert artifacts.manifest.prior_snapshot == contract.prior_snapshot
    assert artifacts.manifest.later_snapshot == contract.later_snapshot
    assert artifacts.manifest.record_count > 0
    assert artifacts.manifest.extension_record_count > 0
    assert artifacts.result.records
    assert artifacts.result.extensions
    assert artifacts.result.instrument_window_status_summaries
    common_zero = next(
        record
        for record in artifacts.result.records
        if record.key.instrument_version_id == "XLK:mrie.core19.v1"
        and record.key.session_date == WINDOW.last_session
        and record.key.field_name == "distribution.cash_per_share"
    )
    assert common_zero.status is ComparisonStatus.NOT_COMPARABLE
    assert common_zero.not_comparable_reasons == (NotComparableReason.PRIOR_INELIGIBLE,)
    assert common_zero.prior.presence is SidePresence.PRESENT
    assert common_zero.prior.silver_identity_state is SilverIdentityState.RAW_ONLY_REPORTED_ZERO
    assert common_zero.prior.canonical_decimal == "0"
    assert common_zero.later.presence is SidePresence.ABSENT
    assert artifacts.result.partial_input_fields == ("distribution.cash_per_share",)
    extension_zero = next(
        record
        for record in artifacts.result.extensions
        if record.key.instrument_version_id == "XLK:mrie.core19.v1"
        and record.key.session_date > WINDOW.last_session
        and record.key.field_name == "distribution.cash_per_share"
    )
    assert extension_zero.status == "NEW_SESSION_OBSERVATION"
    assert extension_zero.later.presence is SidePresence.PRESENT
    assert extension_zero.later.silver_identity_state is SilverIdentityState.RAW_ONLY_REPORTED_ZERO
    assert extension_zero.later.canonical_decimal == "0"
    assert extension_zero.later.comparison_eligible is False
    prior_silver_manifest, _ = load_silver_snapshot_manifest(
        prior_silver.snapshot_manifest_path,
        evidence_root,
    )
    later_silver_manifest, _ = load_silver_snapshot_manifest(
        later_silver.snapshot_manifest_path,
        evidence_root,
    )
    assert artifacts.manifest.created_at == max(
        prior_silver_manifest.decision_eligible_at,
        later_silver_manifest.decision_eligible_at,
    )
    assert parse_manifest(artifacts.manifest_payload) == artifacts.manifest


def test_artifact_api_rejects_caller_supplied_result_or_paths_before_evidence(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    contract = _contract()
    evidence_opened = False

    def forbidden_evidence_load(**_kwargs: object) -> tuple[object, object, datetime]:
        nonlocal evidence_opened
        evidence_opened = True
        raise AssertionError("invalid path argument reached evidence loading")

    monkeypatch.setattr(
        contract_module,
        "_load_verified_revision_side",
        forbidden_evidence_load,
    )
    parameters = inspect.signature(build_revision_comparison_artifacts).parameters
    assert {
        "bound",
        "result",
        "prior_evidence",
        "later_evidence",
        "tables",
        "raw_path",
        "silver_path",
        "created_at",
    }.isdisjoint(parameters)
    unsafe_build = cast(Any, build_revision_comparison_artifacts)
    with pytest.raises(TypeError):
        unsafe_build(
            contract,
            _result(),
            root=AUTHORIZED_ROOT,
            created_at=CREATED,
            permit=object(),
        )
    for name, forbidden in (
        ("raw_path", Path("data/private")),
        ("silver_path", Path("src/mrie")),
    ):
        with pytest.raises(TypeError):
            unsafe_build(
                contract,
                root=AUTHORIZED_ROOT,
                created_at=CREATED,
                permit=object(),
                **{name: forbidden},
            )
    assert evidence_opened is False


def _tracked_runtime_root(tmp_path: Path) -> Path:
    root = create_governed_root(tmp_path / "runtime-project")
    (root / ".gitignore").write_text(
        "*.pyc\n*.pyd\n__pycache__/\nsrc/sitecustomize.py\n",
        encoding="utf-8",
    )
    sources = {
        "src/mrie/__init__.py": '"""Synthetic package."""\n',
        "src/mrie/gold/measures.py": "MEASURE = 1\n",
        "src/mrie/gold/states.py": "STATE = 1\n",
        "src/mrie/sources/models.py": "MODEL = 1\n",
    }
    for relative_path, payload in sources.items():
        destination = root / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(payload, encoding="utf-8")
    launcher = root / "scripts/revision_run.py"
    launcher.parent.mkdir(parents=True, exist_ok=True)
    launcher.write_text("# Synthetic source-only launcher.\n", encoding="utf-8")
    subprocess.run(
        ["git", "init", "--quiet"],
        cwd=root,
        check=True,
        capture_output=True,
    )
    subprocess.run(
        ["git", "add", "--", "src/mrie", "scripts/revision_run.py"],
        cwd=root,
        check=True,
        capture_output=True,
    )
    return root


def _stage_entry(
    path: str | bytes,
    *,
    mode: bytes = b"100644",
    stage: bytes = b"0",
) -> bytes:
    encoded = path if isinstance(path, bytes) else path.encode("utf-8")
    return mode + b" " + (b"a" * 40) + b" " + stage + b"\t" + encoded + b"\0"


def test_tracked_runtime_sources_accept_only_canonical_mrie_python_inventory() -> None:
    valid = _stage_entry("src/mrie/__init__.py") + _stage_entry("src/mrie/revision/contract.py")
    assert contract_module._tracked_runtime_sources(valid) == (
        "src/mrie/__init__.py",
        "src/mrie/revision/contract.py",
    )
    assert contract_module._tracked_runtime_sources(valid + _stage_entry("src/mrie/README.md")) == (
        "src/mrie/__init__.py",
        "src/mrie/revision/contract.py",
    )

    invalid_payloads = (
        b"not-a-stage-entry\0",
        _stage_entry(b"src/mrie/\xff.py"),
        _stage_entry("/src/mrie/__init__.py"),
        _stage_entry("src/../mrie/__init__.py"),
        _stage_entry(r"src\mrie\__init__.py"),
        _stage_entry("tests/mrie.py"),
        _stage_entry("src/adjacent.py") + _stage_entry("src/mrie/__init__.py"),
        _stage_entry("src/mrie/__init__.py", mode=b"120000"),
        _stage_entry("src/mrie/__init__.py", stage=b"1"),
        _stage_entry("src/mrie/only.py"),
        _stage_entry("src/mrie/__init__.py") * 2,
        _stage_entry("src/mrie/__init__.py")
        + _stage_entry("src/mrie/A.py")
        + _stage_entry("src/mrie/a.py"),
    )
    for payload in invalid_payloads:
        with pytest.raises(RevisionContractError, match=r"inventory|shadow|stage-zero"):
            contract_module._tracked_runtime_sources(payload)


def test_tracked_revision_launcher_accepts_one_exact_regular_stage_zero_entry() -> None:
    valid = _stage_entry("scripts/revision_run.py")
    assert contract_module._tracked_revision_launcher(valid) == "scripts/revision_run.py"
    for payload in (
        b"",
        valid + valid,
        b"not-a-stage-entry\0",
        _stage_entry(b"scripts/\xff.py"),
        _stage_entry("scripts/other.py"),
        _stage_entry("scripts/revision_run.py", mode=b"120000"),
        _stage_entry("scripts/revision_run.py", stage=b"1"),
    ):
        with pytest.raises(RevisionContractError, match="revision-launcher inventory"):
            contract_module._tracked_revision_launcher(payload)


def _isolated_runtime_namespace(root: Path) -> SimpleNamespace:
    launcher_sha256 = "A" * 64
    inventory_sha256 = "B" * 64
    source_sha256 = "C" * 64
    tracked = {
        "mrie": "src/mrie/__init__.py",
        "mrie.revision.contract": "src/mrie/revision/contract.py",
    }
    finder = SimpleNamespace(
        mrie_source_only_schema_version=contract_module._SOURCE_ONLY_SCHEMA_VERSION,
        mrie_source_only_launcher_sha256=launcher_sha256,
        mrie_source_only_inventory_sha256=inventory_sha256,
    )
    modules: dict[str, ModuleType] = {}
    for module_name, relative in tracked.items():
        path = root / relative
        loader = SimpleNamespace(
            mrie_source_only_attestation=(
                contract_module._SOURCE_ONLY_SCHEMA_VERSION,
                str(contract_module._REVISION_LAUNCHER_RELATIVE_PATH),
                launcher_sha256,
                inventory_sha256,
                relative,
                source_sha256,
            )
        )
        module = ModuleType(module_name)
        module.__file__ = str(path)
        module.__spec__ = importlib.machinery.ModuleSpec(
            module_name,
            cast(Any, loader),
            origin=str(path),
        )
        modules[module_name] = module
    modules["unrelated"] = ModuleType("unrelated")
    return SimpleNamespace(
        flags=SimpleNamespace(
            isolated=1,
            no_site=1,
            dont_write_bytecode=1,
            safe_path=True,
        ),
        meta_path=[finder],
        modules=modules,
        tracked=tuple(tracked.values()),
        source_sha256_by_path={relative: source_sha256 for relative in tracked.values()},
        launcher_sha256=launcher_sha256,
        inventory_sha256=inventory_sha256,
    )


def test_loaded_runtime_module_validation_accepts_exact_source_attestations(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = _tracked_runtime_root(tmp_path)
    namespace = _isolated_runtime_namespace(root)
    monkeypatch.setattr(contract_module, "sys", namespace)
    contract_module._validate_loaded_runtime_modules(
        root,
        namespace.tracked,
        source_sha256_by_path=namespace.source_sha256_by_path,
        inventory_sha256=namespace.inventory_sha256,
        launcher_sha256=namespace.launcher_sha256,
    )


@pytest.mark.parametrize(
    ("mutation", "message"),
    (
        ("no_finder", "finder is absent"),
        ("foreign_finder", "finder is absent"),
        ("missing_file", "exact source-only origin"),
        ("missing_origin", "exact source-only origin"),
        ("origin_mismatch", "exact Python source"),
        ("non_python", "exact Python source"),
        ("outside_root", "outside the governed source inventory"),
        ("untracked", "outside the governed source inventory"),
        ("missing_hash", "exact source-only attestation"),
        ("foreign_attestation", "exact source-only attestation"),
        ("missing_required", "Required MRIE source-only modules"),
    ),
)
def test_loaded_runtime_module_validation_rejects_every_identity_drift(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutation: str,
    message: str,
) -> None:
    root = _tracked_runtime_root(tmp_path)
    namespace = _isolated_runtime_namespace(root)
    contract = namespace.modules["mrie.revision.contract"]
    if mutation == "no_finder":
        namespace.meta_path = []
    elif mutation == "foreign_finder":
        namespace.meta_path[0].mrie_source_only_schema_version = "other"
    elif mutation == "missing_file":
        contract.__file__ = None
    elif mutation == "missing_origin":
        cast(Any, contract.__spec__).origin = None
    elif mutation == "origin_mismatch":
        cast(Any, contract.__spec__).origin = str(root / "src/mrie/revision/other.py")
    elif mutation == "non_python":
        path = root / "src/mrie/revision/contract.pyd"
        contract.__file__ = str(path)
        cast(Any, contract.__spec__).origin = str(path)
    elif mutation == "outside_root":
        path = tmp_path / "outside.py"
        contract.__file__ = str(path)
        cast(Any, contract.__spec__).origin = str(path)
    elif mutation == "untracked":
        path = root / "src/mrie/revision/untracked.py"
        contract.__file__ = str(path)
        cast(Any, contract.__spec__).origin = str(path)
    elif mutation == "missing_hash":
        namespace.source_sha256_by_path.pop("src/mrie/revision/contract.py")
    elif mutation == "foreign_attestation":
        cast(Any, contract.__spec__.loader).mrie_source_only_attestation = ("foreign",)
    else:
        assert mutation == "missing_required"
        del namespace.modules["mrie.revision.contract"]
    monkeypatch.setattr(contract_module, "sys", namespace)

    with pytest.raises(RevisionContractError, match=message):
        contract_module._validate_loaded_runtime_modules(
            root,
            namespace.tracked,
            source_sha256_by_path=namespace.source_sha256_by_path,
            inventory_sha256=namespace.inventory_sha256,
            launcher_sha256=namespace.launcher_sha256,
        )


@pytest.mark.parametrize(
    "relative_path",
    (
        "src/mrie/gold/measures.py",
        "src/mrie/gold/states.py",
        "src/mrie/sources/models.py",
        "scripts/revision_run.py",
    ),
)
def test_runtime_identity_binds_every_output_critical_source(
    tmp_path: Path,
    relative_path: str,
) -> None:
    root = _tracked_runtime_root(tmp_path)
    initial = contract_module._revision_implementation_identity_for_root(root)

    with (root / relative_path).open("a", encoding="utf-8") as handle:
        handle.write("MUTATED = True\n")

    changed = contract_module._revision_implementation_identity_for_root(root)
    assert initial.startswith("mrie.revision-runtime.v4:")
    assert changed != initial


def test_runtime_identity_rejects_untracked_or_missing_python_sources(
    tmp_path: Path,
) -> None:
    root = _tracked_runtime_root(tmp_path)
    contract_module._revision_implementation_identity_for_root(root)
    extra = root / "src/mrie/untracked.py"
    extra.write_text("EXTRA = True\n", encoding="utf-8")
    with pytest.raises(RevisionContractError, match="does not match Git"):
        contract_module._revision_implementation_identity_for_root(root)

    extra.unlink()
    (root / "src/mrie/gold/measures.py").unlink()
    with pytest.raises(RevisionContractError, match="does not match Git"):
        contract_module._revision_implementation_identity_for_root(root)


@pytest.mark.parametrize(
    ("relative_path", "payload", "message"),
    (
        (
            "src/mrie/gold/shadow.cp312-win_amd64.pyd",
            b"not-a-native-extension",
            "native-extension",
        ),
        (
            "src/mrie/gold/__pycache__/shadow.cpython-312.pyc",
            b"not-bytecode",
            "bytecode/cache",
        ),
        (
            "src/sitecustomize.py",
            b"raise AssertionError('must never execute')\n",
            "Adjacent Python source",
        ),
    ),
)
def test_runtime_identity_rejects_ignored_preimport_shadow_artifacts(
    tmp_path: Path,
    relative_path: str,
    payload: bytes,
    message: str,
) -> None:
    root = _tracked_runtime_root(tmp_path)
    shadow = root / relative_path
    shadow.parent.mkdir(parents=True, exist_ok=True)
    shadow.write_bytes(payload)
    ignored = subprocess.run(
        ["git", "check-ignore", "--quiet", "--", relative_path],
        cwd=root,
        check=False,
        capture_output=True,
    )
    assert ignored.returncode == 0

    with pytest.raises(RevisionContractError, match=message):
        contract_module._revision_implementation_identity_for_root(root)


def test_runtime_identity_rejects_even_an_empty_ignored_bytecode_cache(
    tmp_path: Path,
) -> None:
    root = _tracked_runtime_root(tmp_path)
    cache = root / "src/mrie/gold/__pycache__"
    cache.mkdir()

    with pytest.raises(RevisionContractError, match="bytecode/cache"):
        contract_module._revision_implementation_identity_for_root(root)


@pytest.mark.parametrize("module_name", ("sitecustomize", "usercustomize"))
def test_runtime_identity_rejects_loaded_startup_customization(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    module_name: str,
) -> None:
    root = _tracked_runtime_root(tmp_path)
    monkeypatch.setitem(sys.modules, module_name, ModuleType(module_name))

    with pytest.raises(RevisionContractError, match="startup customization"):
        contract_module._validate_loaded_runtime_modules(root, ())


def test_runtime_identity_rejects_normal_nonisolated_import_before_output(
    tmp_path: Path,
) -> None:
    root = _tracked_runtime_root(tmp_path)

    with pytest.raises(RevisionContractError, match="isolated source-only launcher"):
        contract_module._validate_loaded_runtime_modules(root, ())


def test_runtime_identity_rejects_reparse_python_source(tmp_path: Path) -> None:
    root = _tracked_runtime_root(tmp_path)
    link = root / "src/mrie/reparse.py"
    try:
        os.symlink(root / "src/mrie/gold/measures.py", link)
    except OSError as exc:
        skip_windows_symlink_privilege_error(exc, kind="runtime-source")

    with pytest.raises(RevisionContractError, match="reparse"):
        contract_module._revision_implementation_identity_for_root(root)


def test_runtime_identity_rejects_inventoried_reparse_flag_without_os_privilege(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = _tracked_runtime_root(tmp_path)
    target_stat = os.lstat(root / "src/mrie/gold/measures.py")
    real_is_reparse = is_reparse_stat

    def injected_reparse(stat_result: os.stat_result) -> bool:
        if (stat_result.st_dev, stat_result.st_ino) == (
            target_stat.st_dev,
            target_stat.st_ino,
        ):
            return True
        return real_is_reparse(stat_result)

    monkeypatch.setattr(contract_module, "is_reparse_stat", injected_reparse)
    with pytest.raises(RevisionContractError, match="reparse"):
        contract_module._revision_implementation_identity_for_root(root)


def _canonical_test_json(document: object) -> bytes:
    return json.dumps(
        document,
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def _build_test_artifacts(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> tuple[
    Path,
    Phase4RevisionComparisonContract,
    RevisionExecutionPermit,
    RevisionComparisonArtifacts,
]:
    root, contract, permit = _artifact_root(tmp_path)
    _install_fake_recompute(monkeypatch, _result())
    artifacts = build_revision_comparison_artifacts(contract, root=root, permit=permit)
    return root, contract, permit, artifacts


def test_run_parser_rejects_invalid_json_schema_canonicality_hash_and_paths(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, _, _, artifacts = _build_test_artifacts(tmp_path, monkeypatch)
    payload = _canonical_run_bytes(
        contract_payload=artifacts.contract_payload,
        manifest_payload=artifacts.manifest_payload,
        result_payload=artifacts.result_payload,
    )
    assert parse_run_bytes(payload).comparison == artifacts

    for invalid in (
        b"\xff",
        b'{"schema_version":"one","schema_version":"two"}',
        b'{"schema_version":NaN}',
    ):
        with pytest.raises(RevisionRunError, match="output is invalid"):
            parse_run_bytes(invalid)

    with pytest.raises(RevisionRunError, match="schema is invalid"):
        parse_run_bytes(b"[]")
    with pytest.raises(RevisionRunError, match="not canonical"):
        parse_run_bytes(payload + b"\n")

    document = json.loads(payload)
    wrong_version = dict(document)
    wrong_version["schema_version"] = "mrie.revision_run.v0"
    with pytest.raises(RevisionRunError, match="schema is invalid"):
        parse_run_bytes(_canonical_test_json(wrong_version))

    wrong_hash = dict(document)
    wrong_hash["contract_sha256"] = "A" * 64
    with pytest.raises(RevisionRunError, match="hashes do not reconcile"):
        parse_run_bytes(_canonical_test_json(wrong_hash))

    for field, value in (
        ("manifest_byte_count", document["manifest_byte_count"] + 1),
        ("comparison_result_byte_count", document["comparison_result_byte_count"] + 1),
        ("manifest_relative_path", "data/gold/revision-evidence/forged.json"),
        ("comparison_result_relative_path", "data/gold/revision-evidence/forged.json"),
    ):
        drifted = dict(document)
        drifted[field] = value
        with pytest.raises(RevisionRunError, match="paths or byte counts"):
            parse_run_bytes(_canonical_test_json(drifted))


def _revision_arguments() -> tuple[str, ...]:
    return (
        "--prior-raw-snapshot-id",
        PRIOR.raw_snapshot_id,
        "--prior-raw-manifest-sha256",
        PRIOR.raw_snapshot_manifest_sha256,
        "--prior-silver-snapshot-id",
        PRIOR.silver_snapshot_id,
        "--prior-silver-manifest-sha256",
        PRIOR.silver_snapshot_manifest_sha256,
        "--later-raw-snapshot-id",
        LATER.raw_snapshot_id,
        "--later-raw-manifest-sha256",
        LATER.raw_snapshot_manifest_sha256,
        "--later-silver-snapshot-id",
        LATER.silver_snapshot_id,
        "--later-silver-manifest-sha256",
        LATER.silver_snapshot_manifest_sha256,
    )


def test_run_argument_parser_accepts_only_the_fixed_complete_lineage_shape() -> None:
    arguments = _revision_arguments()
    assert run_module._parse_arguments(arguments) == (PRIOR, LATER)

    with pytest.raises(RevisionRunError, match="fixed command shape"):
        run_module._parse_arguments(())
    empty_value = list(arguments)
    empty_value[1] = ""
    with pytest.raises(RevisionRunError, match="fixed command shape"):
        run_module._parse_arguments(empty_value)
    invalid_lineage = list(arguments)
    invalid_lineage[3] = "not-a-sha256"
    with pytest.raises(RevisionRunError, match="lineage is invalid"):
        run_module._parse_arguments(invalid_lineage)


def test_run_cli_wires_fixed_lineage_policy_authority_and_artifact_graph(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, contract, permit, artifacts = _build_test_artifacts(tmp_path, monkeypatch)
    policy, policy_sha256 = _policy()
    observed: dict[str, object] = {}

    def build_contract(
        observed_policy: Phase4Policy,
        observed_policy_sha256: str,
        **kwargs: object,
    ) -> Phase4RevisionComparisonContract:
        observed["policy"] = observed_policy
        observed["policy_sha256"] = observed_policy_sha256
        observed["contract_kwargs"] = kwargs
        return contract

    def issue_permit(**kwargs: object) -> RevisionExecutionPermit:
        observed["permit_kwargs"] = kwargs
        return permit

    def build_artifacts(
        observed_contract: Phase4RevisionComparisonContract,
        **kwargs: object,
    ) -> RevisionComparisonArtifacts:
        observed["artifact_contract"] = observed_contract
        observed["artifact_kwargs"] = kwargs
        return artifacts

    monkeypatch.setattr(
        run_module, "require_revision_source_only_runtime", lambda _: "implementation-1"
    )
    monkeypatch.setattr(run_module, "load_phase4_policy", lambda _: (policy, policy_sha256))
    monkeypatch.setattr(run_module, "build_revision_comparison_contract", build_contract)
    monkeypatch.setattr(run_module, "issue_ir_a1_execution_permit", issue_permit)
    monkeypatch.setattr(run_module, "build_revision_comparison_artifacts", build_artifacts)
    monkeypatch.setattr(
        run_module,
        "revision_configuration_fingerprint",
        lambda _: contract.configuration_fingerprint,
    )
    monkeypatch.setattr(
        run_module,
        "revision_dependency_lock_sha256",
        lambda _: contract.dependency_lock_sha256,
    )

    payload = run_module.run_cli(
        _revision_arguments(),
        root=root,
        launcher_sha256="E" * 64,
        source_inventory_sha256="F" * 64,
    )

    assert parse_run_bytes(payload).comparison == artifacts
    contract_kwargs = cast(dict[str, object], observed["contract_kwargs"])
    assert contract_kwargs["prior_snapshot"] == PRIOR
    assert contract_kwargs["later_snapshot"] == LATER
    assert contract_kwargs["comparison_window"] == WINDOW
    permit_kwargs = cast(dict[str, object], observed["permit_kwargs"])
    assert permit_kwargs["contract"] == contract
    assert permit_kwargs["launcher_sha256"] == "E" * 64
    assert permit_kwargs["source_inventory_sha256"] == "F" * 64
    assert observed["artifact_contract"] == contract
    assert cast(dict[str, object], observed["artifact_kwargs"])["permit"] == permit


def test_artifact_container_revalidates_objects_bytes_bindings_and_paths(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, _, _, artifacts = _build_test_artifacts(tmp_path, monkeypatch)
    forged_contract = Phase4RevisionComparisonContract.model_construct(
        **(artifacts.contract.model_dump(mode="python") | {"contract_id": "forged"})
    )
    with pytest.raises(RevisionContractError, match="contract object"):
        replace(artifacts, contract=forged_contract)

    forged_result = RevisionComparisonResult.model_construct(
        **(artifacts.result.model_dump(mode="python") | {"comparison_id": "forged"})
    )
    with pytest.raises(RevisionContractError, match="result object"):
        replace(artifacts, result=forged_result)

    forged_manifest = artifacts.manifest.model_copy(update={"manifest_id": "forged"})
    with pytest.raises(RevisionContractError, match="manifest object"):
        replace(artifacts, manifest=forged_manifest)

    wrong_contract_size = type(artifacts.manifest).create(
        **(
            artifacts.manifest.model_dump(
                mode="python",
                exclude={
                    "claim_ceiling",
                    "contract_byte_count",
                    "limitations",
                    "manifest_id",
                    "schema_version",
                },
            )
            | {"contract_byte_count": artifacts.manifest.contract_byte_count + 1}
        )
    )
    with pytest.raises(RevisionContractError, match="bind exact contract bytes"):
        replace(
            artifacts,
            manifest=wrong_contract_size,
            manifest_payload=contract_module.canonical_manifest_bytes(wrong_contract_size),
        )

    with pytest.raises(RevisionContractError, match="content-addressed"):
        replace(artifacts, contract_relative_path="data/gold/forged.json")


@pytest.mark.parametrize(
    ("case", "message"),
    (
        ("limitations", "limitations"),
        ("prior_lineage", "artifact lineage"),
        ("later_lineage", "artifact lineage"),
        ("result_path", "comparison result path"),
        ("contract_path", "comparison contract path"),
        ("identity", "manifest identity"),
    ),
)
def test_comparison_manifest_rejects_lineage_path_and_identity_drift(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    case: str,
    message: str,
) -> None:
    _, _, _, artifacts = _build_test_artifacts(tmp_path, monkeypatch)
    payload = artifacts.manifest.model_dump(mode="python")
    if case == "limitations":
        payload["limitations"] = ()
    elif case == "prior_lineage":
        published = _published_side(LATER, "C")
        payload["prior_revision_values"] = RevisionValueArtifactReference(
            bundle_id=published.bundle_id,
            snapshot=LATER,
            relative_path=published.relative_path,
            content_sha256=published.content_sha256,
            byte_count=published.byte_count,
            record_count=published.record_count,
        ).model_dump(mode="python")
    elif case == "later_lineage":
        published = _published_side(PRIOR, "D")
        payload["later_revision_values"] = RevisionValueArtifactReference(
            bundle_id=published.bundle_id,
            snapshot=PRIOR,
            relative_path=published.relative_path,
            content_sha256=published.content_sha256,
            byte_count=published.byte_count,
            record_count=published.record_count,
        ).model_dump(mode="python")
    elif case == "result_path":
        payload["comparison_result_relative_path"] = "data/gold/forged-result.json"
    elif case == "contract_path":
        payload["contract_relative_path"] = "data/gold/forged-contract.json"
    elif case == "identity":
        payload["manifest_id"] = "forged"
    else:
        raise AssertionError(case)

    with pytest.raises(ValidationError, match=message):
        type(artifacts.manifest).model_validate(payload, strict=True)
