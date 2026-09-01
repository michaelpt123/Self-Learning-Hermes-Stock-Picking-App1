"""Pure tests for startup classification and logical recovery transitions."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from mrie.sealed_evidence.contracts import (
    ArtifactRetention,
    CrashState,
    Eligibility,
    GenerationLifecycle,
    GenerationStateRecord,
    RuntimeResidue,
)
from mrie.sealed_evidence.recovery import (
    ActivationObservation,
    ImageObservation,
    RecoveryAction,
    RecoveryConflictError,
    RecoveryFailurePoint,
    RecoveryRequest,
    RecoveryResult,
    RecoveryVerification,
    RecoveryVerificationEvidence,
    StartupFacts,
    apply_recovery_transition,
    classify_startup,
    classify_startup_facts,
    recovery_result_sha256,
    recovery_verification_sha256,
    state_sha256,
)

_ACTIVATION_ID = f"activation-{'A' * 64}"
_ACTIVATION_SHA256 = "B" * 64
_IMAGE_SHA256 = "C" * 64
_STORAGE_SHA256 = "D" * 64
_INVENTORY_SHA256 = "E" * 64
_VERIFICATION_SHA256 = "F" * 64
_OBSERVED_AT = datetime(2026, 9, 1, 12, 0, tzinfo=UTC)


def _verification(
    *,
    status: RecoveryVerification = RecoveryVerification.EXACT,
    generation_id: str = "synthetic-generation-1",
    activation_id: str | None = _ACTIVATION_ID,
    activation_attestation_sha256: str | None = _ACTIVATION_SHA256,
    observed_generation_id: str | None = None,
    observed_activation_id: str | None = None,
    observed_activation_attestation_sha256: str | None = None,
    observed_image_sha256: str | None = None,
    observed_storage_binding_sha256: str | None = None,
    observed_inventory_sha256: str | None = None,
    complete: bool | None = None,
    residue: tuple[RuntimeResidue, ...] = (RuntimeResidue.NONE,),
) -> RecoveryVerificationEvidence:
    is_exact = status is RecoveryVerification.EXACT
    is_conflict = status is RecoveryVerification.CONFLICT
    has_expected_artifact_identities = is_exact or is_conflict
    expected_image_sha256 = _IMAGE_SHA256 if has_expected_artifact_identities else None
    expected_storage_sha256 = _STORAGE_SHA256 if has_expected_artifact_identities else None
    expected_inventory_sha256 = _INVENTORY_SHA256 if has_expected_artifact_identities else None
    if is_exact:
        observed_generation_id = observed_generation_id or generation_id
        observed_activation_id = observed_activation_id or activation_id
        observed_activation_attestation_sha256 = (
            observed_activation_attestation_sha256 or activation_attestation_sha256
        )
        observed_image_sha256 = observed_image_sha256 or expected_image_sha256
        observed_storage_binding_sha256 = observed_storage_binding_sha256 or expected_storage_sha256
        observed_inventory_sha256 = observed_inventory_sha256 or expected_inventory_sha256
    elif is_conflict:
        observed_generation_id = observed_generation_id or generation_id
        observed_activation_id = observed_activation_id or f"activation-{'9' * 64}"
        observed_activation_attestation_sha256 = observed_activation_attestation_sha256 or "1" * 64
        observed_image_sha256 = observed_image_sha256 or expected_image_sha256
        observed_storage_binding_sha256 = observed_storage_binding_sha256 or expected_storage_sha256
        observed_inventory_sha256 = observed_inventory_sha256 or expected_inventory_sha256
    return RecoveryVerificationEvidence(
        status=status,
        generation_id=generation_id,
        observed_generation_id=observed_generation_id,
        activation_id=activation_id,
        observed_activation_id=observed_activation_id,
        activation_attestation_sha256=activation_attestation_sha256,
        observed_activation_attestation_sha256=(observed_activation_attestation_sha256),
        image_sha256=expected_image_sha256,
        observed_image_sha256=observed_image_sha256,
        storage_binding_sha256=expected_storage_sha256,
        observed_storage_binding_sha256=observed_storage_binding_sha256,
        inventory_sha256=expected_inventory_sha256,
        observed_inventory_sha256=observed_inventory_sha256,
        verification_record_sha256=_VERIFICATION_SHA256 if is_exact else None,
        complete=is_exact if complete is None else complete,
        runtime_residue=residue,
    )


def _facts(
    *,
    activation: ActivationObservation = ActivationObservation.VALID,
    image: ImageObservation = ImageObservation.VERIFIED,
    lifecycle_hint: GenerationLifecycle = GenerationLifecycle.PUBLISHING,
    residue: tuple[RuntimeResidue, ...] = (RuntimeResidue.NONE,),
    retention: ArtifactRetention = ArtifactRetention.REMOVED,
    recovery_verification: RecoveryVerificationEvidence | None = None,
    recovery_verification_digest: str | None = None,
    observed_at: datetime = _OBSERVED_AT,
) -> StartupFacts:
    has_activation = activation is not ActivationObservation.ABSENT
    return StartupFacts(
        generation_id="synthetic-generation-1",
        observed_at=observed_at,
        activation_id=_ACTIVATION_ID if has_activation else None,
        activation_attestation_sha256=_ACTIVATION_SHA256 if has_activation else None,
        activation=activation,
        image=image,
        lifecycle_hint=lifecycle_hint,
        runtime_residue=residue,
        artifact_retention=retention,
        recovery_verification=recovery_verification,
        recovery_verification_sha256=(
            recovery_verification_digest or recovery_verification_sha256(recovery_verification)
            if recovery_verification is not None
            else None
        ),
    )


class _StartupHostSpy:
    def __init__(self, facts: StartupFacts) -> None:
        self.facts = facts
        self.observe_calls = 0
        self.mutation_calls = 0

    def observe_startup(self, generation_id: str) -> StartupFacts:
        assert generation_id == self.facts.generation_id
        self.observe_calls += 1
        return self.facts

    # These intentionally are not part of StartupHostObserver. If classification
    # reaches any one, the non-mutating startup boundary has regressed.
    def mount(self) -> None:
        self.mutation_calls += 1

    def detach(self) -> None:
        self.mutation_calls += 1

    def delete(self) -> None:
        self.mutation_calls += 1


def test_startup_host_boundary_observes_once_and_never_mutates() -> None:
    spy = _StartupHostSpy(_facts())
    state = classify_startup(spy, "synthetic-generation-1")
    assert state.lifecycle is GenerationLifecycle.ACTIVE
    assert state.crash_state is CrashState.POST_L_REVALIDATION_REQUIRED
    assert state.eligibility is Eligibility.REVALIDATION_REQUIRED
    assert spy.observe_calls == 1
    assert spy.mutation_calls == 0


def test_startup_facts_reject_non_utc_observation_time_before_classification() -> None:
    with pytest.raises(ValueError, match="must use UTC"):
        _facts(observed_at=datetime.fromisoformat("2026-09-01T08:00:00-04:00"))


def test_exact_recovery_with_no_residue_is_active_verified() -> None:
    state = classify_startup_facts(_facts(recovery_verification=_verification()))
    assert state.lifecycle is GenerationLifecycle.ACTIVE
    assert state.crash_state is CrashState.RECOVERED_ACTIVE
    assert state.runtime_residue == (RuntimeResidue.NONE,)
    assert state.eligibility is Eligibility.ACTIVE_VERIFIED
    assert state.activation_id == _ACTIVATION_ID


@pytest.mark.parametrize(
    "status",
    [RecoveryVerification.DATA_UNAVAILABLE, RecoveryVerification.CONFLICT],
)
def test_failed_startup_verification_evidence_is_quarantined(
    status: RecoveryVerification,
) -> None:
    state = classify_startup_facts(_facts(recovery_verification=_verification(status=status)))
    assert state.lifecycle is GenerationLifecycle.QUARANTINED
    assert state.crash_state is CrashState.RECOVERY_CONFLICT
    assert state.artifact_retention is ArtifactRetention.QUARANTINED
    assert state.eligibility is Eligibility.DATA_INSUFFICIENT


def test_startup_conflict_preserves_expected_and_observed_identities() -> None:
    observed_activation_id = f"activation-{'8' * 64}"
    observed_attestation_sha256 = "7" * 64
    evidence = _verification(
        status=RecoveryVerification.CONFLICT,
        observed_activation_id=observed_activation_id,
        observed_activation_attestation_sha256=observed_attestation_sha256,
    )
    state = classify_startup_facts(_facts(recovery_verification=evidence))

    assert state.lifecycle is GenerationLifecycle.QUARANTINED
    assert state.detail is not None
    assert f"EXPECTED_ACTIVATION_ID={_ACTIVATION_ID}" in state.detail
    assert f"OBSERVED_ACTIVATION_ID={observed_activation_id}" in state.detail
    assert f"EXPECTED_ACTIVATION_ATTESTATION_SHA256={_ACTIVATION_SHA256}" in state.detail
    assert f"OBSERVED_ACTIVATION_ATTESTATION_SHA256={observed_attestation_sha256}" in state.detail


def test_startup_rejects_forged_recovery_evidence_digest() -> None:
    with pytest.raises(ValueError, match="evidence digest does not match"):
        _facts(
            recovery_verification=_verification(),
            recovery_verification_digest="0" * 64,
        )


def test_startup_rejects_recovery_evidence_for_another_activation() -> None:
    with pytest.raises(ValueError, match="changed activation identity"):
        _facts(
            recovery_verification=_verification(
                activation_id=f"activation-{'9' * 64}",
            )
        )


def test_exact_evidence_rejects_incomplete_or_residual_assertions() -> None:
    with pytest.raises(ValueError, match="incomplete or has residue"):
        _verification(complete=False)
    with pytest.raises(ValueError, match="incomplete or has residue"):
        _verification(residue=(RuntimeResidue.ATTACHED_IMAGE,))


def test_exact_evidence_rejects_observed_identity_mismatch() -> None:
    with pytest.raises(ValueError, match="incomplete or has residue"):
        _verification(
            observed_activation_id=f"activation-{'8' * 64}",
            observed_activation_attestation_sha256="7" * 64,
        )


def test_valid_activation_with_runtime_residue_requires_revalidation() -> None:
    state = classify_startup_facts(
        _facts(
            residue=(RuntimeResidue.ATTACHED_IMAGE, RuntimeResidue.MOUNT_PATH),
            retention=ArtifactRetention.PASSIVE_PRESERVED,
        )
    )
    assert state.lifecycle is GenerationLifecycle.ACTIVE
    assert state.crash_state is CrashState.POST_L_REVALIDATION_REQUIRED
    assert state.eligibility is Eligibility.REVALIDATION_REQUIRED
    assert state.runtime_residue == (
        RuntimeResidue.ATTACHED_IMAGE,
        RuntimeResidue.MOUNT_PATH,
    )


def test_unverified_identity_is_quarantined_and_data_insufficient() -> None:
    state = classify_startup_facts(_facts(residue=(RuntimeResidue.IDENTITY_UNVERIFIED,)))
    assert state.lifecycle is GenerationLifecycle.QUARANTINED
    assert state.crash_state is CrashState.RECOVERY_CONFLICT
    assert state.artifact_retention is ArtifactRetention.QUARANTINED
    assert state.eligibility is Eligibility.DATA_INSUFFICIENT


def test_no_activation_or_image_is_absent_not_active() -> None:
    state = classify_startup_facts(
        _facts(
            activation=ActivationObservation.ABSENT,
            image=ImageObservation.ABSENT,
            lifecycle_hint=GenerationLifecycle.ABSENT,
        )
    )
    assert state.lifecycle is GenerationLifecycle.ABSENT
    assert state.crash_state is CrashState.NONE
    assert state.artifact_retention is ArtifactRetention.REMOVED
    assert state.eligibility is Eligibility.INELIGIBLE
    assert state.activation_id is None


def test_no_activation_with_active_lifecycle_hint_is_quarantined() -> None:
    state = classify_startup_facts(
        _facts(
            activation=ActivationObservation.ABSENT,
            image=ImageObservation.VERIFIED,
            lifecycle_hint=GenerationLifecycle.ACTIVE,
        )
    )
    assert state.lifecycle is GenerationLifecycle.QUARANTINED
    assert state.crash_state is CrashState.RECOVERY_CONFLICT
    assert state.artifact_retention is ArtifactRetention.QUARANTINED
    assert state.eligibility is Eligibility.DATA_INSUFFICIENT


def test_sealed_image_without_activation_is_pre_l_passive_orphan() -> None:
    state = classify_startup_facts(
        _facts(
            activation=ActivationObservation.ABSENT,
            image=ImageObservation.VERIFIED,
            lifecycle_hint=GenerationLifecycle.SEALED_UNPUBLISHED,
            retention=ArtifactRetention.PASSIVE_PRESERVED,
        )
    )
    assert state.lifecycle is GenerationLifecycle.SEALED_UNPUBLISHED
    assert state.crash_state is CrashState.PRE_L_ABORT
    assert state.artifact_retention is ArtifactRetention.PASSIVE_PRESERVED
    assert state.eligibility is Eligibility.INELIGIBLE


def test_sharing_locked_activation_is_linearization_unknown() -> None:
    state = classify_startup_facts(_facts(activation=ActivationObservation.SHARING_LOCKED))
    assert state.lifecycle is GenerationLifecycle.PUBLISHING
    assert state.crash_state is CrashState.LINEARIZATION_UNKNOWN
    assert state.runtime_residue == (RuntimeResidue.IDENTITY_UNVERIFIED,)
    assert state.eligibility is Eligibility.DATA_INSUFFICIENT


def test_missing_bound_image_after_activation_is_recovery_conflict() -> None:
    state = classify_startup_facts(_facts(image=ImageObservation.ABSENT))
    assert state.lifecycle is GenerationLifecycle.QUARANTINED
    assert state.crash_state is CrashState.RECOVERY_CONFLICT
    assert state.artifact_retention is ArtifactRetention.QUARANTINED
    assert state.eligibility is Eligibility.DATA_INSUFFICIENT


def _recovery_request(
    state_sha: str,
    verification: RecoveryVerificationEvidence,
    *,
    action: RecoveryAction,
) -> RecoveryRequest:
    return RecoveryRequest(
        operation_id="recovery-operation-1",
        generation_id="synthetic-generation-1",
        expected_state_sha256=state_sha,
        recovery_verification_sha256=recovery_verification_sha256(verification),
        action=action,
    )


def test_exact_logical_recovery_is_deterministic_and_idempotent() -> None:
    current = classify_startup_facts(_facts())
    verification = _verification()
    request = _recovery_request(
        state_sha256(current),
        verification,
        action=RecoveryAction.REVALIDATE_ACTIVE,
    )
    result = apply_recovery_transition(
        current=current,
        request=request,
        verification_evidence=verification,
    )
    repeated = apply_recovery_transition(
        current=current,
        request=request,
        verification_evidence=verification,
        existing_result=result,
    )

    assert result.state.crash_state is CrashState.RECOVERED_ACTIVE
    assert result.state.eligibility is Eligibility.ACTIVE_VERIFIED
    assert result.idempotent is False
    assert repeated.idempotent is True
    assert repeated.state == result.state
    assert repeated.request_sha256 == result.request_sha256
    assert result.verification_evidence_sha256 == recovery_verification_sha256(verification)
    assert result.result_sha256 == recovery_result_sha256(result)


def test_recovery_request_rejects_forged_verification_digest() -> None:
    current = classify_startup_facts(_facts())
    verification = _verification()
    request = RecoveryRequest(
        operation_id="recovery-operation-1",
        generation_id=current.generation_id,
        expected_state_sha256=state_sha256(current),
        recovery_verification_sha256="0" * 64,
        action=RecoveryAction.REVALIDATE_ACTIVE,
    )
    with pytest.raises(RecoveryConflictError, match="does not bind"):
        apply_recovery_transition(
            current=current,
            request=request,
            verification_evidence=verification,
        )


def test_recovery_rejects_generation_or_activation_evidence_mismatch() -> None:
    current = classify_startup_facts(_facts())
    wrong_generation = _verification(generation_id="synthetic-generation-2")
    generation_request = _recovery_request(
        state_sha256(current),
        wrong_generation,
        action=RecoveryAction.REVALIDATE_ACTIVE,
    )
    with pytest.raises(RecoveryConflictError, match="changed generation"):
        apply_recovery_transition(
            current=current,
            request=generation_request,
            verification_evidence=wrong_generation,
        )

    wrong_activation = _verification(activation_id=f"activation-{'9' * 64}")
    activation_request = _recovery_request(
        state_sha256(current),
        wrong_activation,
        action=RecoveryAction.REVALIDATE_ACTIVE,
    )
    with pytest.raises(RecoveryConflictError, match="changed activation"):
        apply_recovery_transition(
            current=current,
            request=activation_request,
            verification_evidence=wrong_activation,
        )


def test_exact_evidence_cannot_promote_wrong_current_state_axes() -> None:
    current = GenerationStateRecord(
        generation_id="synthetic-generation-1",
        observed_at=_OBSERVED_AT,
        lifecycle=GenerationLifecycle.ACTIVE,
        crash_state=CrashState.NONE,
        runtime_residue=(RuntimeResidue.NONE,),
        artifact_retention=ArtifactRetention.PASSIVE_PRESERVED,
        eligibility=Eligibility.REVALIDATION_REQUIRED,
        activation_id=_ACTIVATION_ID,
        activation_attestation_sha256=_ACTIVATION_SHA256,
    )
    verification = _verification()
    request = _recovery_request(
        state_sha256(current),
        verification,
        action=RecoveryAction.REVALIDATE_ACTIVE,
    )
    with pytest.raises(RecoveryConflictError, match="prerequisites"):
        apply_recovery_transition(
            current=current,
            request=request,
            verification_evidence=verification,
        )


def test_stale_recovery_request_fails_before_transition() -> None:
    current = classify_startup_facts(_facts())
    verification = _verification()
    request = _recovery_request(
        "C" * 64,
        verification,
        action=RecoveryAction.REVALIDATE_ACTIVE,
    )
    with pytest.raises(RecoveryConflictError, match="stale"):
        apply_recovery_transition(
            current=current,
            request=request,
            verification_evidence=verification,
        )


def test_reused_operation_id_with_different_request_is_conflict() -> None:
    current = classify_startup_facts(_facts())
    exact_verification = _verification()
    exact_request = _recovery_request(
        state_sha256(current),
        exact_verification,
        action=RecoveryAction.REVALIDATE_ACTIVE,
    )
    result = apply_recovery_transition(
        current=current,
        request=exact_request,
        verification_evidence=exact_verification,
    )
    conflicting_verification = _verification(status=RecoveryVerification.CONFLICT)
    conflicting_request = _recovery_request(
        state_sha256(current),
        conflicting_verification,
        action=RecoveryAction.QUARANTINE,
    )
    with pytest.raises(RecoveryConflictError, match="reused"):
        apply_recovery_transition(
            current=current,
            request=conflicting_request,
            verification_evidence=conflicting_verification,
            existing_result=result,
        )


@pytest.mark.parametrize(
    "verification",
    [RecoveryVerification.CONFLICT, RecoveryVerification.DATA_UNAVAILABLE],
)
def test_conflict_or_unavailable_recovery_fails_closed(
    verification: RecoveryVerification,
) -> None:
    current = classify_startup_facts(_facts())
    evidence = _verification(status=verification)
    request = _recovery_request(
        state_sha256(current),
        evidence,
        action=RecoveryAction.REVALIDATE_ACTIVE,
    )
    result = apply_recovery_transition(
        current=current,
        request=request,
        verification_evidence=evidence,
    )
    assert result.state.lifecycle is GenerationLifecycle.QUARANTINED
    assert result.state.crash_state is CrashState.RECOVERY_CONFLICT
    assert result.state.artifact_retention is ArtifactRetention.QUARANTINED
    assert result.state.eligibility is Eligibility.DATA_INSUFFICIENT


def test_observed_activation_conflict_quarantines_with_both_identities() -> None:
    current = classify_startup_facts(_facts())
    observed_activation_id = f"activation-{'8' * 64}"
    observed_attestation_sha256 = "7" * 64
    evidence = _verification(
        status=RecoveryVerification.CONFLICT,
        observed_activation_id=observed_activation_id,
        observed_activation_attestation_sha256=observed_attestation_sha256,
    )
    request = _recovery_request(
        state_sha256(current),
        evidence,
        action=RecoveryAction.REVALIDATE_ACTIVE,
    )

    result = apply_recovery_transition(
        current=current,
        request=request,
        verification_evidence=evidence,
    )

    assert result.state.lifecycle is GenerationLifecycle.QUARANTINED
    assert result.state.crash_state is CrashState.RECOVERY_CONFLICT
    assert result.state.detail is not None
    assert f"EXPECTED_ACTIVATION_ID={_ACTIVATION_ID}" in result.state.detail
    assert f"OBSERVED_ACTIVATION_ID={observed_activation_id}" in result.state.detail
    assert f"EXPECTED_ACTIVATION_ATTESTATION_SHA256={_ACTIVATION_SHA256}" in result.state.detail
    assert (
        f"OBSERVED_ACTIVATION_ATTESTATION_SHA256={observed_attestation_sha256}"
        in result.state.detail
    )


def test_existing_recovery_result_rejects_forged_stored_digest() -> None:
    current = classify_startup_facts(_facts())
    verification = _verification()
    request = _recovery_request(
        state_sha256(current),
        verification,
        action=RecoveryAction.REVALIDATE_ACTIVE,
    )
    result = apply_recovery_transition(
        current=current,
        request=request,
        verification_evidence=verification,
    )
    object.__setattr__(result, "result_sha256", "0" * 64)

    with pytest.raises(RecoveryConflictError, match="digest does not match"):
        apply_recovery_transition(
            current=current,
            request=request,
            verification_evidence=verification,
            existing_result=result,
        )


def test_existing_recovery_result_must_match_recomputed_transition() -> None:
    current = classify_startup_facts(_facts())
    verification = _verification()
    request = _recovery_request(
        state_sha256(current),
        verification,
        action=RecoveryAction.REVALIDATE_ACTIVE,
    )
    result = apply_recovery_transition(
        current=current,
        request=request,
        verification_evidence=verification,
    )
    self_consistent_wrong_result = RecoveryResult.create(
        operation_id=request.operation_id,
        request_sha256=result.request_sha256,
        verification_evidence_sha256=result.verification_evidence_sha256,
        state=current,
    )

    with pytest.raises(RecoveryConflictError, match="canonical transition"):
        apply_recovery_transition(
            current=current,
            request=request,
            verification_evidence=verification,
            existing_result=self_consistent_wrong_result,
        )


def test_preserve_passive_changes_retention_without_promoting() -> None:
    current = classify_startup_facts(
        _facts(
            activation=ActivationObservation.ABSENT,
            image=ImageObservation.VERIFIED,
            lifecycle_hint=GenerationLifecycle.SEALED_UNPUBLISHED,
            retention=ArtifactRetention.REMOVED,
        )
    )
    verification = _verification(
        status=RecoveryVerification.DATA_UNAVAILABLE,
        activation_id=None,
        activation_attestation_sha256=None,
    )
    request = _recovery_request(
        state_sha256(current),
        verification,
        action=RecoveryAction.PRESERVE_PASSIVE,
    )
    result = apply_recovery_transition(
        current=current,
        request=request,
        verification_evidence=verification,
    )
    assert result.state.lifecycle is GenerationLifecycle.SEALED_UNPUBLISHED
    assert result.state.crash_state is CrashState.PRE_L_ABORT
    assert result.state.artifact_retention is ArtifactRetention.PASSIVE_PRESERVED
    assert result.state.eligibility is Eligibility.INELIGIBLE


def test_absent_generation_cannot_be_reclassified_as_passively_preserved() -> None:
    current = classify_startup_facts(
        _facts(
            activation=ActivationObservation.ABSENT,
            image=ImageObservation.ABSENT,
            lifecycle_hint=GenerationLifecycle.ABSENT,
        )
    )
    verification = _verification(
        status=RecoveryVerification.DATA_UNAVAILABLE,
        activation_id=None,
        activation_attestation_sha256=None,
    )
    request = _recovery_request(
        state_sha256(current),
        verification,
        action=RecoveryAction.PRESERVE_PASSIVE,
    )
    with pytest.raises(RecoveryConflictError, match="cannot become passive"):
        apply_recovery_transition(
            current=current,
            request=request,
            verification_evidence=verification,
        )


class _InjectedRecoveryCrash(RuntimeError):
    pass


class _RecoveryCrashInjector:
    def __init__(self, target: RecoveryFailurePoint) -> None:
        self.target = target
        self.points: list[RecoveryFailurePoint] = []

    def hit(self, point: RecoveryFailurePoint) -> None:
        self.points.append(point)
        if point is self.target:
            raise _InjectedRecoveryCrash(point.value)


@pytest.mark.parametrize("point", list(RecoveryFailurePoint))
def test_recovery_failure_points_are_explicit_and_have_no_host_capability(
    point: RecoveryFailurePoint,
) -> None:
    current = classify_startup_facts(_facts())
    verification = _verification()
    request = _recovery_request(
        state_sha256(current),
        verification,
        action=RecoveryAction.REVALIDATE_ACTIVE,
    )
    injector = _RecoveryCrashInjector(point)
    with pytest.raises(_InjectedRecoveryCrash, match=point.value):
        apply_recovery_transition(
            current=current,
            request=request,
            verification_evidence=verification,
            failure_injector=injector,
        )
    assert point in injector.points
