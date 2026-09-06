"""Pure coordination for protected, create-once activation attestations.

The platform-specific writer owns the native Windows linearization primitive.  This
module deliberately knows nothing about paths, VHDX attachment, mounts, or source
evidence; it only validates the typed catalog outcome and makes retries explicit.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum
from itertools import pairwise
from typing import Protocol

from mrie.sealed_evidence.contracts import (
    ActivationAttestation,
    canonical_contract_bytes,
    contract_sha256,
)

_SHA256_PATTERN = re.compile(r"^[A-F0-9]{64}$")


class ActivationCatalogOutcome(StrEnum):
    """Exhaustive outcomes from the protected native create-once boundary."""

    CREATED = "CREATED"
    EXACT_ALREADY_PRESENT = "EXACT_ALREADY_PRESENT"
    LINEARIZATION_UNKNOWN = "LINEARIZATION_UNKNOWN"
    CONFLICT = "CONFLICT"


@dataclass(frozen=True, slots=True)
class ActivationCatalogResult:
    """Identity-bearing result returned by a protected catalog implementation."""

    outcome: ActivationCatalogOutcome
    catalog_key: str
    requested_sha256: str
    observed_sha256: str | None

    def __post_init__(self) -> None:
        if type(self.outcome) is not ActivationCatalogOutcome:
            raise TypeError("activation catalog outcome must be typed")
        if type(self.catalog_key) is not str or not self.catalog_key:
            raise ValueError("activation catalog key must be non-empty")
        if _SHA256_PATTERN.fullmatch(self.requested_sha256) is None:
            raise ValueError("requested activation digest must be uppercase SHA-256")
        if self.observed_sha256 is not None and (
            type(self.observed_sha256) is not str
            or _SHA256_PATTERN.fullmatch(self.observed_sha256) is None
        ):
            raise ValueError("observed activation digest must be uppercase SHA-256")


class ProtectedActivationWriter(Protocol):
    """Platform boundary for one protected create-once catalog slot.

    Implementations must interpret ``catalog_key`` as a logical identity, create
    with no replacement, and return ``EXACT_ALREADY_PRESENT`` only after protected
    byte-for-byte verification.  They must never repair or overwrite a conflict.
    """

    def create_once(
        self,
        *,
        catalog_key: str,
        payload: bytes,
        content_sha256: str,
    ) -> ActivationCatalogResult: ...


class ActivationFailurePoint(StrEnum):
    """Injectable process-failure boundaries around the native writer call."""

    BEFORE_CREATE_ONCE = "BEFORE_CREATE_ONCE"
    AFTER_CREATE_ONCE = "AFTER_CREATE_ONCE"


class ActivationFailureInjector(Protocol):
    """Synthetic-only fault hook; production callers use ``None``."""

    def hit(self, point: ActivationFailurePoint) -> None: ...


@dataclass(frozen=True, slots=True)
class ActivationDecision:
    """Pure interpretation of one create-once catalog attempt."""

    attestation: ActivationAttestation
    catalog_key: str
    attestation_sha256: str
    outcome: ActivationCatalogOutcome
    linearized: bool
    idempotent: bool


@dataclass(frozen=True, slots=True)
class ActivationChain:
    """Canonical append-only activation chain and its current head."""

    attestations: tuple[ActivationAttestation, ...]
    head: ActivationAttestation


def validate_activation_chain(attestations: Iterable[ActivationAttestation]) -> ActivationChain:
    """Validate and canonically order one unforked append-only activation chain."""

    try:
        frozen = tuple(attestations)
    except TypeError:
        raise TypeError("activation chain must be iterable") from None
    if not frozen:
        raise ValueError("activation chain requires exactly one genesis")
    if any(type(attestation) is not ActivationAttestation for attestation in frozen):
        raise TypeError("activation chain contains an invalid attestation")

    canonical = tuple(sorted(frozen, key=lambda item: item.binding.activation_sequence))
    ordinals = tuple(item.binding.activation_sequence for item in canonical)
    expected_ordinals = tuple(range(1, len(canonical) + 1))
    if ordinals != expected_ordinals:
        raise ValueError("activation sequence must be unique and contiguous from one")

    generation_ids = tuple(item.binding.generation.generation_id for item in canonical)
    if len(generation_ids) != len(set(generation_ids)):
        raise ValueError("activation chain repeats a generation identity")
    activation_ids = tuple(item.activation_id for item in canonical)
    if len(activation_ids) != len(set(activation_ids)):
        raise ValueError("activation chain repeats an activation identity")

    genesis = canonical[0].binding.generation.lineage
    if (
        genesis.generation_sequence != 1
        or genesis.parent_generation_id is not None
        or genesis.predecessor_activation_id is not None
    ):
        raise ValueError("activation chain requires exactly one genesis")

    for predecessor, successor in pairwise(canonical):
        successor_lineage = successor.binding.generation.lineage
        if successor_lineage.parent_generation_id != (predecessor.binding.generation.generation_id):
            raise ValueError("activation chain parent generation does not match its predecessor")
        if successor_lineage.predecessor_activation_id != predecessor.activation_id:
            raise ValueError("activation chain predecessor activation does not match")
        if successor.binding.activated_at < predecessor.binding.activated_at:
            raise ValueError("activation timestamps must be monotonic nondecreasing")

    return ActivationChain(attestations=canonical, head=canonical[-1])


def publish_activation(
    *,
    generation_catalog_key: str,
    attestation: ActivationAttestation,
    writer: ProtectedActivationWriter,
    failure_injector: ActivationFailureInjector | None = None,
) -> ActivationDecision:
    """Attempt exactly one typed protected activation publication.

    ``CREATED`` and an exact pre-existing object are the only successful results.
    Unknown and conflicting outcomes remain operator-visible return values instead
    of being retried, repaired, or promoted here.
    """

    if type(generation_catalog_key) is not str or not generation_catalog_key:
        raise ValueError("generation catalog key must be non-empty")
    if type(attestation) is not ActivationAttestation:
        raise TypeError("activation attestation must be the exact contract type")
    if generation_catalog_key != attestation.binding.generation.generation_id:
        raise ValueError("generation catalog key does not bind the activation attestation")

    payload = canonical_contract_bytes(attestation)
    digest = contract_sha256(attestation)
    if _SHA256_PATTERN.fullmatch(digest) is None:
        raise ValueError("activation contract returned an invalid digest")

    if failure_injector is not None:
        failure_injector.hit(ActivationFailurePoint.BEFORE_CREATE_ONCE)
    result = writer.create_once(
        catalog_key=generation_catalog_key,
        payload=payload,
        content_sha256=digest,
    )
    if type(result) is not ActivationCatalogResult:
        raise TypeError("protected activation writer returned an invalid result")
    if failure_injector is not None:
        failure_injector.hit(ActivationFailurePoint.AFTER_CREATE_ONCE)

    if result.catalog_key != generation_catalog_key or result.requested_sha256 != digest:
        raise ValueError("protected activation writer changed the requested identity")

    exact = result.observed_sha256 == digest
    if (
        result.outcome
        in {
            ActivationCatalogOutcome.CREATED,
            ActivationCatalogOutcome.EXACT_ALREADY_PRESENT,
        }
        and not exact
    ):
        raise ValueError("successful activation outcome lacks exact observed bytes")
    if result.outcome is ActivationCatalogOutcome.CONFLICT and exact:
        raise ValueError("conflicting activation outcome reported exact observed bytes")

    return ActivationDecision(
        attestation=attestation,
        catalog_key=generation_catalog_key,
        attestation_sha256=digest,
        outcome=result.outcome,
        linearized=result.outcome
        in {
            ActivationCatalogOutcome.CREATED,
            ActivationCatalogOutcome.EXACT_ALREADY_PRESENT,
        },
        idempotent=result.outcome is ActivationCatalogOutcome.EXACT_ALREADY_PRESENT,
    )
