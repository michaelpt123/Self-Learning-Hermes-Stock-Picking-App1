"""Pure startup classification and recovery-state transitions.

This module is intentionally incapable of mounting, detaching, deleting, moving,
or terminating anything.  Platform observation and any later operator-authorized
mutation live behind separate boundaries; startup receives facts and returns state.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from enum import StrEnum
from typing import Protocol

from mrie.sealed_evidence.contracts import (
    ArtifactRetention,
    CrashState,
    Eligibility,
    GenerationLifecycle,
    GenerationStateRecord,
    RuntimeResidue,
    canonical_residue,
    contract_sha256,
)

_IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,254}$")
_SHA256_PATTERN = re.compile(r"^[A-F0-9]{64}$")


class ActivationObservation(StrEnum):
    """Read-only startup observation of the protected activation slot."""

    ABSENT = "ABSENT"
    VALID = "VALID"
    SHARING_LOCKED = "SHARING_LOCKED"
    IDENTITY_UNVERIFIED = "IDENTITY_UNVERIFIED"
    CONFLICT = "CONFLICT"


class ImageObservation(StrEnum):
    """Read-only startup observation of the exact sealed image binding."""

    ABSENT = "ABSENT"
    VERIFIED = "VERIFIED"
    IDENTITY_UNVERIFIED = "IDENTITY_UNVERIFIED"
    CONFLICT = "CONFLICT"


class RecoveryVerification(StrEnum):
    """Status carried by a complete, identity-bound verification record."""

    EXACT = "EXACT"
    DATA_UNAVAILABLE = "DATA_UNAVAILABLE"
    CONFLICT = "CONFLICT"


@dataclass(frozen=True, slots=True)
class RecoveryVerificationEvidence:
    """Canonical identities produced by one non-mutating recovery verification."""

    status: RecoveryVerification
    # Unprefixed identities are the expected activation-bound values.
    generation_id: str
    observed_generation_id: str | None
    activation_id: str | None
    observed_activation_id: str | None
    activation_attestation_sha256: str | None
    observed_activation_attestation_sha256: str | None
    image_sha256: str | None
    observed_image_sha256: str | None
    storage_binding_sha256: str | None
    observed_storage_binding_sha256: str | None
    inventory_sha256: str | None
    observed_inventory_sha256: str | None
    verification_record_sha256: str | None
    complete: bool
    runtime_residue: tuple[RuntimeResidue, ...]

    def __post_init__(self) -> None:
        if type(self.status) is not RecoveryVerification:
            raise TypeError("recovery verification status must be typed")
        if _IDENTIFIER_PATTERN.fullmatch(self.generation_id) is None:
            raise ValueError("recovery verification generation identity is invalid")
        if self.observed_generation_id is not None and (
            type(self.observed_generation_id) is not str
            or _IDENTIFIER_PATTERN.fullmatch(self.observed_generation_id) is None
        ):
            raise ValueError("observed recovery generation identity is invalid")
        for label, activation_id in (
            ("expected", self.activation_id),
            ("observed", self.observed_activation_id),
        ):
            if activation_id is not None and (
                type(activation_id) is not str
                or _IDENTIFIER_PATTERN.fullmatch(activation_id) is None
            ):
                raise ValueError(f"{label} recovery activation identity is invalid")
        for label, digest in (
            ("expected activation attestation", self.activation_attestation_sha256),
            (
                "observed activation attestation",
                self.observed_activation_attestation_sha256,
            ),
            ("expected image", self.image_sha256),
            ("observed image", self.observed_image_sha256),
            ("expected storage binding", self.storage_binding_sha256),
            ("observed storage binding", self.observed_storage_binding_sha256),
            ("expected inventory", self.inventory_sha256),
            ("observed inventory", self.observed_inventory_sha256),
            ("verification record", self.verification_record_sha256),
        ):
            if digest is not None and (
                type(digest) is not str or _SHA256_PATTERN.fullmatch(digest) is None
            ):
                raise ValueError(f"recovery {label} digest is invalid")
        if (self.activation_id is None) != (self.activation_attestation_sha256 is None):
            raise ValueError("expected recovery activation identity and digest must be paired")
        if (self.observed_activation_id is None) != (
            self.observed_activation_attestation_sha256 is None
        ):
            raise ValueError("observed recovery activation identity and digest must be paired")
        if type(self.complete) is not bool:
            raise TypeError("recovery verification completeness must be Boolean")
        if type(self.runtime_residue) is not tuple or (
            self.runtime_residue != canonical_residue(self.runtime_residue)
        ):
            raise ValueError("recovery verification residue must be canonical")

        identity_pairs = (
            (self.generation_id, self.observed_generation_id),
            (self.activation_id, self.observed_activation_id),
            (
                self.activation_attestation_sha256,
                self.observed_activation_attestation_sha256,
            ),
            (self.image_sha256, self.observed_image_sha256),
            (self.storage_binding_sha256, self.observed_storage_binding_sha256),
            (self.inventory_sha256, self.observed_inventory_sha256),
        )
        if self.status is RecoveryVerification.EXACT and (
            not self.complete
            or self.activation_id is None
            or self.verification_record_sha256 is None
            or any(
                expected is None or expected != observed for expected, observed in identity_pairs
            )
            or self.runtime_residue != (RuntimeResidue.NONE,)
        ):
            raise ValueError("exact recovery verification evidence is incomplete or has residue")
        if self.status is not RecoveryVerification.EXACT and self.complete:
            raise ValueError("failed recovery verification evidence cannot be complete")
        if self.status is RecoveryVerification.CONFLICT and not any(
            observed is not None and expected != observed for expected, observed in identity_pairs
        ):
            raise ValueError("conflict recovery evidence must preserve an observed mismatch")


def recovery_verification_sha256(evidence: RecoveryVerificationEvidence) -> str:
    """Return the canonical digest bound by startup facts and recovery requests."""

    if type(evidence) is not RecoveryVerificationEvidence:
        raise TypeError("recovery verification evidence must be exact")
    payload = {
        "activation_attestation_sha256": evidence.activation_attestation_sha256,
        "activation_id": evidence.activation_id,
        "complete": evidence.complete,
        "generation_id": evidence.generation_id,
        "image_sha256": evidence.image_sha256,
        "inventory_sha256": evidence.inventory_sha256,
        "observed_activation_attestation_sha256": (evidence.observed_activation_attestation_sha256),
        "observed_activation_id": evidence.observed_activation_id,
        "observed_generation_id": evidence.observed_generation_id,
        "observed_image_sha256": evidence.observed_image_sha256,
        "observed_inventory_sha256": evidence.observed_inventory_sha256,
        "observed_storage_binding_sha256": evidence.observed_storage_binding_sha256,
        "runtime_residue": tuple(item.value for item in evidence.runtime_residue),
        "status": evidence.status.value,
        "storage_binding_sha256": evidence.storage_binding_sha256,
        "verification_record_sha256": evidence.verification_record_sha256,
    }
    encoded = json.dumps(
        payload,
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest().upper()


@dataclass(frozen=True, slots=True)
class StartupFacts:
    """Fully materialized facts supplied by a non-mutating host observer."""

    generation_id: str
    observed_at: datetime
    activation_id: str | None
    activation_attestation_sha256: str | None
    activation: ActivationObservation
    image: ImageObservation
    lifecycle_hint: GenerationLifecycle
    runtime_residue: tuple[RuntimeResidue, ...]
    artifact_retention: ArtifactRetention
    recovery_verification: RecoveryVerificationEvidence | None = None
    recovery_verification_sha256: str | None = None

    def __post_init__(self) -> None:
        if _IDENTIFIER_PATTERN.fullmatch(self.generation_id) is None:
            raise ValueError("startup generation identity is invalid")
        if self.activation_id is not None and (
            type(self.activation_id) is not str
            or _IDENTIFIER_PATTERN.fullmatch(self.activation_id) is None
        ):
            raise ValueError("startup activation identity is invalid")
        if self.observed_at.tzinfo is None or self.observed_at.utcoffset() is None:
            raise ValueError("startup observation time must be timezone-aware")
        if self.observed_at.utcoffset() != timedelta(0):
            raise ValueError("startup observation time must use UTC")
        if self.activation_attestation_sha256 is not None and (
            type(self.activation_attestation_sha256) is not str
            or _SHA256_PATTERN.fullmatch(self.activation_attestation_sha256) is None
        ):
            raise ValueError("startup activation attestation digest is invalid")
        has_activation_id = self.activation_id is not None
        has_activation_digest = self.activation_attestation_sha256 is not None
        if has_activation_id != has_activation_digest:
            raise ValueError("startup activation identity and digest must be present together")
        if self.activation is ActivationObservation.VALID and not has_activation_id:
            raise ValueError("valid startup activation requires its exact identity and digest")
        if self.activation is ActivationObservation.ABSENT and has_activation_id:
            raise ValueError("absent startup activation cannot retain activation authority")
        if type(self.activation) is not ActivationObservation:
            raise TypeError("startup activation observation must be typed")
        if type(self.image) is not ImageObservation:
            raise TypeError("startup image observation must be typed")
        if type(self.lifecycle_hint) is not GenerationLifecycle:
            raise TypeError("startup lifecycle hint must be typed")
        if type(self.artifact_retention) is not ArtifactRetention:
            raise TypeError("startup retention must be typed")
        canonical = _canonical_residue(self.runtime_residue)
        if canonical != self.runtime_residue:
            raise ValueError("startup residue must already be canonical")
        has_verification = self.recovery_verification is not None
        has_verification_digest = self.recovery_verification_sha256 is not None
        if has_verification != has_verification_digest:
            raise ValueError("startup recovery evidence and digest must be present together")
        if self.recovery_verification is not None:
            if type(self.recovery_verification) is not RecoveryVerificationEvidence:
                raise TypeError("startup recovery evidence must be exact")
            if self.recovery_verification_sha256 != recovery_verification_sha256(
                self.recovery_verification
            ):
                raise ValueError("startup recovery evidence digest does not match")
            if self.recovery_verification.generation_id != self.generation_id:
                raise ValueError("startup recovery evidence changed generation identity")
            if (
                self.recovery_verification.activation_id != self.activation_id
                or self.recovery_verification.activation_attestation_sha256
                != self.activation_attestation_sha256
            ):
                raise ValueError("startup recovery evidence changed activation identity")
            if self.recovery_verification.runtime_residue != self.runtime_residue:
                raise ValueError("startup recovery evidence changed runtime residue")


class StartupHostObserver(Protocol):
    """Read-only host boundary; deliberately exposes no mutation methods."""

    def observe_startup(self, generation_id: str) -> StartupFacts: ...


def _canonical_residue(values: tuple[RuntimeResidue, ...]) -> tuple[RuntimeResidue, ...]:
    """Isolate the contract helper's collection boundary in one adapter."""

    if type(values) is not tuple:
        raise TypeError("runtime residue must be an exact tuple")
    return canonical_residue(values)


def _add_residue(
    values: tuple[RuntimeResidue, ...],
    added: RuntimeResidue,
) -> tuple[RuntimeResidue, ...]:
    return canonical_residue(
        (*tuple(value for value in values if value is not RuntimeResidue.NONE), added)
    )


def _reasons(*values: str) -> tuple[str, ...]:
    return tuple(sorted({value for value in values if value}))


def _verification_failure_reasons(
    evidence: RecoveryVerificationEvidence,
) -> tuple[str, ...]:
    """Preserve both sides of every observed identity conflict for operators."""

    if evidence.status is not RecoveryVerification.CONFLICT:
        return _reasons(f"RECOVERY_{evidence.status.value}")

    reasons = ["RECOVERY_CONFLICT"]
    identity_pairs = (
        ("GENERATION_ID", evidence.generation_id, evidence.observed_generation_id),
        ("ACTIVATION_ID", evidence.activation_id, evidence.observed_activation_id),
        (
            "ACTIVATION_ATTESTATION_SHA256",
            evidence.activation_attestation_sha256,
            evidence.observed_activation_attestation_sha256,
        ),
        ("IMAGE_SHA256", evidence.image_sha256, evidence.observed_image_sha256),
        (
            "STORAGE_BINDING_SHA256",
            evidence.storage_binding_sha256,
            evidence.observed_storage_binding_sha256,
        ),
        (
            "INVENTORY_SHA256",
            evidence.inventory_sha256,
            evidence.observed_inventory_sha256,
        ),
    )
    for label, expected, observed in identity_pairs:
        if expected != observed:
            reasons.extend(
                (
                    f"EXPECTED_{label}={expected or 'NONE'}",
                    f"OBSERVED_{label}={observed or 'NONE'}",
                )
            )
    return _reasons(*reasons)


def _state(
    *,
    generation_id: str,
    observed_at: datetime,
    activation_id: str | None,
    activation_attestation_sha256: str | None,
    lifecycle: GenerationLifecycle,
    crash_state: CrashState,
    runtime_residue: tuple[RuntimeResidue, ...],
    artifact_retention: ArtifactRetention,
    eligibility: Eligibility,
    reasons: tuple[str, ...],
) -> GenerationStateRecord:
    """Single adapter from pure decisions to the canonical contract."""

    return GenerationStateRecord(
        generation_id=generation_id,
        observed_at=observed_at,
        lifecycle=lifecycle,
        crash_state=crash_state,
        runtime_residue=runtime_residue,
        artifact_retention=artifact_retention,
        eligibility=eligibility,
        activation_id=activation_id,
        activation_attestation_sha256=activation_attestation_sha256,
        detail=";".join(reasons) if reasons else None,
    )


def classify_startup_facts(facts: StartupFacts) -> GenerationStateRecord:
    """Classify materialized startup facts without changing host state."""

    if type(facts) is not StartupFacts:
        raise TypeError("startup facts must be the exact typed record")

    residue = facts.runtime_residue
    has_residue = residue != (RuntimeResidue.NONE,)
    identity_unverified = RuntimeResidue.IDENTITY_UNVERIFIED in residue
    verification = facts.recovery_verification

    if verification is not None and verification.status in {
        RecoveryVerification.DATA_UNAVAILABLE,
        RecoveryVerification.CONFLICT,
    }:
        return _state(
            generation_id=facts.generation_id,
            observed_at=facts.observed_at,
            activation_id=facts.activation_id,
            activation_attestation_sha256=facts.activation_attestation_sha256,
            lifecycle=GenerationLifecycle.QUARANTINED,
            crash_state=CrashState.RECOVERY_CONFLICT,
            runtime_residue=residue,
            artifact_retention=ArtifactRetention.QUARANTINED,
            eligibility=Eligibility.DATA_INSUFFICIENT,
            reasons=_verification_failure_reasons(verification),
        )

    if (
        facts.activation
        in {
            ActivationObservation.CONFLICT,
            ActivationObservation.IDENTITY_UNVERIFIED,
        }
        or facts.image is ImageObservation.CONFLICT
    ):
        reasons = ["ACTIVATION_OR_IMAGE_CONFLICT"]
        if identity_unverified or facts.activation is ActivationObservation.IDENTITY_UNVERIFIED:
            reasons.append("IDENTITY_UNVERIFIED")
            residue = _add_residue(residue, RuntimeResidue.IDENTITY_UNVERIFIED)
        return _state(
            generation_id=facts.generation_id,
            observed_at=facts.observed_at,
            activation_id=facts.activation_id,
            activation_attestation_sha256=facts.activation_attestation_sha256,
            lifecycle=GenerationLifecycle.QUARANTINED,
            crash_state=CrashState.RECOVERY_CONFLICT,
            runtime_residue=residue,
            artifact_retention=ArtifactRetention.QUARANTINED,
            eligibility=Eligibility.DATA_INSUFFICIENT,
            reasons=_reasons(*reasons),
        )

    if facts.activation is ActivationObservation.SHARING_LOCKED:
        residue = _add_residue(residue, RuntimeResidue.IDENTITY_UNVERIFIED)
        return _state(
            generation_id=facts.generation_id,
            observed_at=facts.observed_at,
            activation_id=facts.activation_id,
            activation_attestation_sha256=facts.activation_attestation_sha256,
            lifecycle=GenerationLifecycle.PUBLISHING,
            crash_state=CrashState.LINEARIZATION_UNKNOWN,
            runtime_residue=residue,
            artifact_retention=facts.artifact_retention,
            eligibility=Eligibility.DATA_INSUFFICIENT,
            reasons=_reasons("ACTIVATION_SHARING_LOCKED", "IDENTITY_UNVERIFIED"),
        )

    if facts.activation is ActivationObservation.ABSENT:
        if facts.lifecycle_hint is GenerationLifecycle.ACTIVE:
            return _state(
                generation_id=facts.generation_id,
                observed_at=facts.observed_at,
                activation_id=None,
                activation_attestation_sha256=None,
                lifecycle=GenerationLifecycle.QUARANTINED,
                crash_state=CrashState.RECOVERY_CONFLICT,
                runtime_residue=residue,
                artifact_retention=ArtifactRetention.QUARANTINED,
                eligibility=Eligibility.DATA_INSUFFICIENT,
                reasons=_reasons("ACTIVE_HINT_WITHOUT_PROTECTED_ACTIVATION"),
            )
        if facts.image is ImageObservation.IDENTITY_UNVERIFIED or identity_unverified:
            residue = _add_residue(residue, RuntimeResidue.IDENTITY_UNVERIFIED)
            return _state(
                generation_id=facts.generation_id,
                observed_at=facts.observed_at,
                activation_id=None,
                activation_attestation_sha256=None,
                lifecycle=GenerationLifecycle.QUARANTINED,
                crash_state=CrashState.RECOVERY_CONFLICT,
                runtime_residue=residue,
                artifact_retention=ArtifactRetention.QUARANTINED,
                eligibility=Eligibility.DATA_INSUFFICIENT,
                reasons=_reasons("IDENTITY_UNVERIFIED", "NO_ACTIVATION"),
            )
        if (
            facts.image is ImageObservation.ABSENT
            and facts.lifecycle_hint is GenerationLifecycle.ABSENT
        ):
            if has_residue:
                return _state(
                    generation_id=facts.generation_id,
                    observed_at=facts.observed_at,
                    activation_id=None,
                    activation_attestation_sha256=None,
                    lifecycle=GenerationLifecycle.BUILDING,
                    crash_state=CrashState.PRE_L_ABORT,
                    runtime_residue=residue,
                    artifact_retention=facts.artifact_retention,
                    eligibility=Eligibility.INELIGIBLE,
                    reasons=_reasons("NO_ACTIVATION", "RUNTIME_RESIDUE_PRESENT"),
                )
            return _state(
                generation_id=facts.generation_id,
                observed_at=facts.observed_at,
                activation_id=None,
                activation_attestation_sha256=None,
                lifecycle=GenerationLifecycle.ABSENT,
                crash_state=CrashState.NONE,
                runtime_residue=residue,
                artifact_retention=ArtifactRetention.REMOVED,
                eligibility=Eligibility.INELIGIBLE,
                reasons=_reasons("NO_ACTIVATION", "NO_IMAGE"),
            )
        return _state(
            generation_id=facts.generation_id,
            observed_at=facts.observed_at,
            activation_id=None,
            activation_attestation_sha256=None,
            lifecycle=facts.lifecycle_hint,
            crash_state=CrashState.PRE_L_ABORT,
            runtime_residue=residue,
            artifact_retention=facts.artifact_retention,
            eligibility=(
                Eligibility.DATA_INSUFFICIENT if identity_unverified else Eligibility.INELIGIBLE
            ),
            reasons=_reasons("NO_ACTIVATION", "PRE_L_ARTIFACT_PRESERVED"),
        )

    if identity_unverified:
        return _state(
            generation_id=facts.generation_id,
            observed_at=facts.observed_at,
            activation_id=facts.activation_id,
            activation_attestation_sha256=facts.activation_attestation_sha256,
            lifecycle=GenerationLifecycle.QUARANTINED,
            crash_state=CrashState.RECOVERY_CONFLICT,
            runtime_residue=residue,
            artifact_retention=ArtifactRetention.QUARANTINED,
            eligibility=Eligibility.DATA_INSUFFICIENT,
            reasons=_reasons("IDENTITY_UNVERIFIED", "POST_L_RECOVERY_CONFLICT"),
        )

    # A syntactically valid protected activation never becomes usable unless its
    # bound image is independently verified.
    if facts.image is not ImageObservation.VERIFIED:
        residue = _add_residue(residue, RuntimeResidue.IDENTITY_UNVERIFIED)
        return _state(
            generation_id=facts.generation_id,
            observed_at=facts.observed_at,
            activation_id=facts.activation_id,
            activation_attestation_sha256=facts.activation_attestation_sha256,
            lifecycle=GenerationLifecycle.QUARANTINED,
            crash_state=CrashState.RECOVERY_CONFLICT,
            runtime_residue=residue,
            artifact_retention=ArtifactRetention.QUARANTINED,
            eligibility=Eligibility.DATA_INSUFFICIENT,
            reasons=_reasons("ACTIVATION_IMAGE_BINDING_UNVERIFIED", "IDENTITY_UNVERIFIED"),
        )

    if verification is not None and verification.status is RecoveryVerification.EXACT:
        return _state(
            generation_id=facts.generation_id,
            observed_at=facts.observed_at,
            activation_id=facts.activation_id,
            activation_attestation_sha256=facts.activation_attestation_sha256,
            lifecycle=GenerationLifecycle.ACTIVE,
            crash_state=CrashState.RECOVERED_ACTIVE,
            runtime_residue=residue,
            artifact_retention=ArtifactRetention.PASSIVE_PRESERVED,
            eligibility=Eligibility.ACTIVE_VERIFIED,
            reasons=_reasons("EXACT_RECOVERY_VERIFIED"),
        )

    return _state(
        generation_id=facts.generation_id,
        observed_at=facts.observed_at,
        activation_id=facts.activation_id,
        activation_attestation_sha256=facts.activation_attestation_sha256,
        lifecycle=GenerationLifecycle.ACTIVE,
        crash_state=CrashState.POST_L_REVALIDATION_REQUIRED,
        runtime_residue=residue,
        artifact_retention=facts.artifact_retention,
        eligibility=Eligibility.REVALIDATION_REQUIRED,
        reasons=_reasons(
            "POST_L_REVALIDATION_REQUIRED",
            *(("RUNTIME_RESIDUE_PRESENT",) if has_residue else ()),
        ),
    )


def classify_startup(observer: StartupHostObserver, generation_id: str) -> GenerationStateRecord:
    """Observe once and classify; this function has no mutating host capability."""

    if _IDENTIFIER_PATTERN.fullmatch(generation_id) is None:
        raise ValueError("startup generation identity is invalid")
    facts = observer.observe_startup(generation_id)
    if facts.generation_id != generation_id:
        raise ValueError("startup observer changed the requested generation identity")
    return classify_startup_facts(facts)


class RecoveryAction(StrEnum):
    """Pure logical recovery decisions; none performs host cleanup."""

    REVALIDATE_ACTIVE = "REVALIDATE_ACTIVE"
    PRESERVE_PASSIVE = "PRESERVE_PASSIVE"
    QUARANTINE = "QUARANTINE"


@dataclass(frozen=True, slots=True)
class RecoveryRequest:
    operation_id: str
    generation_id: str
    expected_state_sha256: str
    recovery_verification_sha256: str
    action: RecoveryAction

    def __post_init__(self) -> None:
        if _IDENTIFIER_PATTERN.fullmatch(self.operation_id) is None:
            raise ValueError("recovery operation identity is invalid")
        if _IDENTIFIER_PATTERN.fullmatch(self.generation_id) is None:
            raise ValueError("recovery generation identity is invalid")
        if _SHA256_PATTERN.fullmatch(self.expected_state_sha256) is None:
            raise ValueError("expected state digest must be uppercase SHA-256")
        if _SHA256_PATTERN.fullmatch(self.recovery_verification_sha256) is None:
            raise ValueError("recovery verification digest must be uppercase SHA-256")
        if type(self.action) is not RecoveryAction:
            raise TypeError("recovery action must be typed")


@dataclass(frozen=True, slots=True)
class RecoveryResult:
    operation_id: str
    request_sha256: str
    verification_evidence_sha256: str
    state: GenerationStateRecord
    result_sha256: str
    idempotent: bool = False

    def __post_init__(self) -> None:
        if type(self.operation_id) is not str or (
            _IDENTIFIER_PATTERN.fullmatch(self.operation_id) is None
        ):
            raise ValueError("recovery result operation identity is invalid")
        if type(self.request_sha256) is not str or (
            _SHA256_PATTERN.fullmatch(self.request_sha256) is None
        ):
            raise ValueError("recovery result request digest is invalid")
        if type(self.verification_evidence_sha256) is not str or (
            _SHA256_PATTERN.fullmatch(self.verification_evidence_sha256) is None
        ):
            raise ValueError("recovery result verification digest is invalid")
        if type(self.state) is not GenerationStateRecord:
            raise TypeError("recovery result state must be the exact contract type")
        if type(self.result_sha256) is not str or (
            _SHA256_PATTERN.fullmatch(self.result_sha256) is None
        ):
            raise ValueError("recovery result digest is invalid")
        if type(self.idempotent) is not bool:
            raise TypeError("recovery idempotence marker must be Boolean")
        if self.result_sha256 != _recovery_result_sha256_fields(
            operation_id=self.operation_id,
            request_sha256=self.request_sha256,
            verification_evidence_sha256=self.verification_evidence_sha256,
            state=self.state,
        ):
            raise ValueError("recovery result digest does not match canonical fields")

    @classmethod
    def create(
        cls,
        *,
        operation_id: str,
        request_sha256: str,
        verification_evidence_sha256: str,
        state: GenerationStateRecord,
    ) -> RecoveryResult:
        """Create one digest-bound terminal result."""

        return cls(
            operation_id=operation_id,
            request_sha256=request_sha256,
            verification_evidence_sha256=verification_evidence_sha256,
            state=state,
            result_sha256=_recovery_result_sha256_fields(
                operation_id=operation_id,
                request_sha256=request_sha256,
                verification_evidence_sha256=verification_evidence_sha256,
                state=state,
            ),
        )


class RecoveryFailurePoint(StrEnum):
    BEFORE_TRANSITION = "BEFORE_TRANSITION"
    AFTER_TRANSITION = "AFTER_TRANSITION"


class RecoveryFailureInjector(Protocol):
    def hit(self, point: RecoveryFailurePoint) -> None: ...


class RecoveryConflictError(ValueError):
    """A stale or reused recovery identity conflicts with protected state."""


def state_sha256(state: GenerationStateRecord) -> str:
    """Return a deterministic digest of all independent state axes."""

    if type(state) is not GenerationStateRecord:
        raise TypeError("generation state must be the exact typed record")
    return contract_sha256(state)


def _recovery_result_sha256_fields(
    *,
    operation_id: str,
    request_sha256: str,
    verification_evidence_sha256: str,
    state: GenerationStateRecord,
) -> str:
    if type(state) is not GenerationStateRecord:
        raise TypeError("recovery result state must be the exact contract type")
    payload = {
        "operation_id": operation_id,
        "request_sha256": request_sha256,
        "schema_version": 1,
        "state_sha256": state_sha256(state),
        "verification_evidence_sha256": verification_evidence_sha256,
    }
    encoded = json.dumps(
        payload,
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest().upper()


def recovery_result_sha256(result: RecoveryResult) -> str:
    """Recompute a terminal result digest without trusting its stored digest."""

    if type(result) is not RecoveryResult:
        raise TypeError("recovery result must be exact")
    return _recovery_result_sha256_fields(
        operation_id=result.operation_id,
        request_sha256=result.request_sha256,
        verification_evidence_sha256=result.verification_evidence_sha256,
        state=result.state,
    )


def recovery_request_sha256(request: RecoveryRequest) -> str:
    payload = {
        "action": request.action.value,
        "expected_state_sha256": request.expected_state_sha256,
        "generation_id": request.generation_id,
        "operation_id": request.operation_id,
        "recovery_verification_sha256": request.recovery_verification_sha256,
    }
    encoded = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest().upper()


def apply_recovery_transition(
    *,
    current: GenerationStateRecord,
    request: RecoveryRequest,
    verification_evidence: RecoveryVerificationEvidence,
    existing_result: RecoveryResult | None = None,
    failure_injector: RecoveryFailureInjector | None = None,
) -> RecoveryResult:
    """Apply one deterministic, idempotent logical recovery transition."""

    if type(current) is not GenerationStateRecord:
        raise TypeError("current generation state must be exact")
    if type(request) is not RecoveryRequest:
        raise TypeError("recovery request must be exact")
    if type(verification_evidence) is not RecoveryVerificationEvidence:
        raise TypeError("recovery verification evidence must be exact")
    if request.generation_id != current.generation_id:
        raise RecoveryConflictError("recovery request generation conflicts with current state")
    if request.expected_state_sha256 != state_sha256(current):
        raise RecoveryConflictError("recovery request is stale")
    evidence_digest = recovery_verification_sha256(verification_evidence)
    if request.recovery_verification_sha256 != evidence_digest:
        raise RecoveryConflictError("recovery request does not bind verification evidence")
    if verification_evidence.generation_id != current.generation_id:
        raise RecoveryConflictError("recovery verification changed generation identity")
    if (
        verification_evidence.activation_id != current.activation_id
        or verification_evidence.activation_attestation_sha256
        != current.activation_attestation_sha256
    ):
        raise RecoveryConflictError("recovery verification changed activation identity")
    if verification_evidence.runtime_residue != current.runtime_residue:
        raise RecoveryConflictError("recovery verification changed runtime residue")

    request_digest = recovery_request_sha256(request)
    if existing_result is not None:
        if type(existing_result) is not RecoveryResult:
            raise TypeError("existing recovery result must be exact")
        try:
            stored_result_digest = recovery_result_sha256(existing_result)
        except (TypeError, ValueError) as error:
            raise RecoveryConflictError("existing recovery result is not canonical") from error
        if existing_result.result_sha256 != stored_result_digest:
            raise RecoveryConflictError("existing recovery result digest does not match")
        if (
            existing_result.operation_id != request.operation_id
            or existing_result.request_sha256 != request_digest
            or existing_result.verification_evidence_sha256 != evidence_digest
            or existing_result.state.generation_id != current.generation_id
        ):
            raise RecoveryConflictError("recovery operation identity was reused with a conflict")

    if existing_result is None and failure_injector is not None:
        failure_injector.hit(RecoveryFailurePoint.BEFORE_TRANSITION)

    if request.action is RecoveryAction.QUARANTINE or (
        verification_evidence.status is RecoveryVerification.CONFLICT
    ):
        next_state = _state(
            generation_id=current.generation_id,
            observed_at=current.observed_at,
            activation_id=current.activation_id,
            activation_attestation_sha256=current.activation_attestation_sha256,
            lifecycle=GenerationLifecycle.QUARANTINED,
            crash_state=CrashState.RECOVERY_CONFLICT,
            runtime_residue=current.runtime_residue,
            artifact_retention=ArtifactRetention.QUARANTINED,
            eligibility=Eligibility.DATA_INSUFFICIENT,
            reasons=(
                _verification_failure_reasons(verification_evidence)
                if verification_evidence.status is RecoveryVerification.CONFLICT
                else _reasons(*(current.detail or "").split(";"), "RECOVERY_CONFLICT")
            ),
        )
    elif request.action is RecoveryAction.PRESERVE_PASSIVE:
        if current.lifecycle in {
            GenerationLifecycle.ABSENT,
            GenerationLifecycle.ACTIVE,
            GenerationLifecycle.QUARANTINED,
        }:
            raise RecoveryConflictError("generation cannot become passive by inference")
        next_state = _state(
            generation_id=current.generation_id,
            observed_at=current.observed_at,
            activation_id=current.activation_id,
            activation_attestation_sha256=current.activation_attestation_sha256,
            lifecycle=current.lifecycle,
            crash_state=current.crash_state,
            runtime_residue=current.runtime_residue,
            artifact_retention=ArtifactRetention.PASSIVE_PRESERVED,
            eligibility=(
                Eligibility.DATA_INSUFFICIENT
                if RuntimeResidue.IDENTITY_UNVERIFIED in current.runtime_residue
                else Eligibility.INELIGIBLE
            ),
            reasons=_reasons(*(current.detail or "").split(";"), "PASSIVE_ARTIFACT_PRESERVED"),
        )
    elif verification_evidence.status is RecoveryVerification.DATA_UNAVAILABLE:
        next_state = _state(
            generation_id=current.generation_id,
            observed_at=current.observed_at,
            activation_id=current.activation_id,
            activation_attestation_sha256=current.activation_attestation_sha256,
            lifecycle=GenerationLifecycle.QUARANTINED,
            crash_state=CrashState.RECOVERY_CONFLICT,
            runtime_residue=current.runtime_residue,
            artifact_retention=ArtifactRetention.QUARANTINED,
            eligibility=Eligibility.DATA_INSUFFICIENT,
            reasons=_reasons(*(current.detail or "").split(";"), "RECOVERY_DATA_UNAVAILABLE"),
        )
    else:
        if (
            current.activation_id is None
            or current.activation_attestation_sha256 is None
            or current.lifecycle is not GenerationLifecycle.ACTIVE
            or current.crash_state is not CrashState.POST_L_REVALIDATION_REQUIRED
            or current.eligibility is not Eligibility.REVALIDATION_REQUIRED
            or current.runtime_residue != (RuntimeResidue.NONE,)
            or verification_evidence.status is not RecoveryVerification.EXACT
            or not verification_evidence.complete
        ):
            raise RecoveryConflictError("exact active recovery prerequisites are not satisfied")
        next_state = _state(
            generation_id=current.generation_id,
            observed_at=current.observed_at,
            activation_id=current.activation_id,
            activation_attestation_sha256=current.activation_attestation_sha256,
            lifecycle=GenerationLifecycle.ACTIVE,
            crash_state=CrashState.RECOVERED_ACTIVE,
            runtime_residue=current.runtime_residue,
            artifact_retention=ArtifactRetention.PASSIVE_PRESERVED,
            eligibility=Eligibility.ACTIVE_VERIFIED,
            reasons=_reasons("EXACT_RECOVERY_VERIFIED"),
        )

    expected_result = RecoveryResult.create(
        operation_id=request.operation_id,
        request_sha256=request_digest,
        verification_evidence_sha256=evidence_digest,
        state=next_state,
    )
    if existing_result is not None:
        if (
            existing_result.result_sha256 != expected_result.result_sha256
            or existing_result.state != expected_result.state
        ):
            raise RecoveryConflictError(
                "existing recovery result conflicts with canonical transition"
            )
        return replace(existing_result, idempotent=True)

    if failure_injector is not None:
        failure_injector.hit(RecoveryFailurePoint.AFTER_TRANSITION)
    return expected_result
