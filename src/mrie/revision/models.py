"""Strict, immutable contracts for received-vintage revision comparison."""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from collections.abc import Sequence
from datetime import UTC, date, datetime
from decimal import Decimal, InvalidOperation
from enum import StrEnum
from fractions import Fraction
from math import gcd
from pathlib import PurePosixPath
from typing import Final, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from mrie.errors import MrieError
from mrie.sources.manifests import Identifier, Sha256, UtcDateTime

REVISION_VALUE_VERSION: Final[str] = "mrie.revision_value.v1"
REVISION_COMPARISON_VERSION: Final[str] = "mrie.revision_comparison.v1"
REVISION_COMPARISON_MANIFEST_VERSION: Final[str] = "mrie.revision_comparison_manifest.v1"
REVISION_COMPARISON_CONTRACT_VERSION: Final[str] = "mrie.phase4_revision_comparison.v1"
USER_NUMERIC_TOLERANCE: Final[Fraction] = Fraction(1, 100)
REVISION_COMPARISON_LIMITATIONS: Final[tuple[str, ...]] = (
    "UNSEALED_HISTORICAL_EVIDENCE",
    "LATEST_REVISED_HISTORY",
    "AVAILABILITY_INFERRED",
    "LICENSING_UNKNOWN",
    "CAPITAL_GAINS_DATA_INSUFFICIENT",
    "PUBLICATION_NOT_PROVEN_LINEARIZABLE",
    "TWO_RECEIVED_VINTAGES_ONLY",
    "NO_PROVIDER_REVISION_ORDERING",
)


class RevisionComparisonError(MrieError):
    """Raised when received-vintage evidence cannot be compared safely."""


class ComparisonStatus(StrEnum):
    """The five exhaustive statuses for one common-window canonical key."""

    UNCHANGED = "UNCHANGED"
    ADDED_IN_LATER_VINTAGE = "ADDED_IN_LATER_VINTAGE"
    CHANGED_IN_LATER_VINTAGE = "CHANGED_IN_LATER_VINTAGE"
    OMITTED_IN_LATER_VINTAGE = "OMITTED_IN_LATER_VINTAGE"
    NOT_COMPARABLE = "NOT_COMPARABLE"


class SidePresence(StrEnum):
    """Whether one comparison side is absent, singular, or ambiguous."""

    ABSENT = "ABSENT"
    PRESENT = "PRESENT"
    AMBIGUOUS = "AMBIGUOUS"


class SilverIdentityState(StrEnum):
    """Whether an exact companion has a reconciled silver observation identity."""

    RECONCILED = "RECONCILED"
    RAW_ONLY_REPORTED_ZERO = "RAW_ONLY_REPORTED_ZERO"


class NotComparableReason(StrEnum):
    """Deterministic reasons a canonical value cannot be compared."""

    DUPLICATE_PRIOR_KEY = "DUPLICATE_PRIOR_KEY"
    DUPLICATE_LATER_KEY = "DUPLICATE_LATER_KEY"
    SEMANTIC_DRIFT = "SEMANTIC_DRIFT"
    PRIOR_INELIGIBLE = "PRIOR_INELIGIBLE"
    LATER_INELIGIBLE = "LATER_INELIGIBLE"


class NumericAnnotation(StrEnum):
    """User-directed numeric triage annotation for the paired result."""

    NOT_APPLICABLE = "NOT_APPLICABLE"
    USER_NUMERIC_TOLERANCE_MET = "USER_NUMERIC_TOLERANCE_MET"
    USER_NUMERIC_REVIEW_REQUIRED = "USER_NUMERIC_REVIEW_REQUIRED"
    USER_NUMERIC_TOLERANCE_NOT_EVALUABLE = "USER_NUMERIC_TOLERANCE_NOT_EVALUABLE"


class RevisionResultState(StrEnum):
    """Governed terminal states for one paired comparison."""

    NO_OBSERVED_REVISION = "NO_OBSERVED_REVISION"
    REVISION_OBSERVED_OUTPUT_STABLE = "REVISION_OBSERVED_OUTPUT_STABLE"
    REVISION_SENSITIVE = "REVISION_SENSITIVE"
    DATA_INSUFFICIENT = "DATA_INSUFFICIENT"


class StructuralChangeKind(StrEnum):
    """Governed outputs whose change overrides the numeric tolerance."""

    SECTOR_RANK = "SECTOR_RANK"
    THRESHOLD_RESULT = "THRESHOLD_RESULT"
    LEADERSHIP_STATE = "LEADERSHIP_STATE"
    EPISODE = "EPISODE"
    HANDOFF = "HANDOFF"
    ENTRY_DATE = "ENTRY_DATE"
    EXIT_DATE = "EXIT_DATE"
    DURATION = "DURATION"
    AS_OF_LEADER_SET = "AS_OF_LEADER_SET"
    REPORT_CLASSIFICATION = "REPORT_CLASSIFICATION"
    REPORT_VALUE = "REPORT_VALUE"
    ABSOLUTE_RETURN = "ABSOLUTE_RETURN"
    SPY_RELATIVE_RETURN = "SPY_RELATIVE_RETURN"


STRUCTURAL_POLICY_INPUT_FIELDS: Final[frozenset[str]] = frozenset(
    {"price.adjusted_close", "volume.shares"}
)
STRUCTURAL_OVERRIDE_KINDS: Final[frozenset[StructuralChangeKind]] = frozenset(
    {
        StructuralChangeKind.SECTOR_RANK,
        StructuralChangeKind.THRESHOLD_RESULT,
        StructuralChangeKind.LEADERSHIP_STATE,
        StructuralChangeKind.EPISODE,
        StructuralChangeKind.HANDOFF,
        StructuralChangeKind.ENTRY_DATE,
        StructuralChangeKind.EXIT_DATE,
        StructuralChangeKind.DURATION,
        StructuralChangeKind.AS_OF_LEADER_SET,
        StructuralChangeKind.REPORT_CLASSIFICATION,
    }
)


class NumericScope(StrEnum):
    """Grouping dimensions for exact revision-ratio summaries."""

    AGGREGATE = "AGGREGATE"
    FIELD = "FIELD"
    INSTRUMENT = "INSTRUMENT"
    SESSION = "SESSION"


class _FrozenRevisionModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


def canonical_decimal_text(value: Decimal | int | str) -> str:
    """Return one finite Decimal as non-exponent, minimal canonical text."""
    if isinstance(value, bool) or not isinstance(value, (Decimal, int, str)):
        raise ValueError("revision values must be Decimal, int, or decimal text")
    if isinstance(value, str) and (not value or value != value.strip()):
        raise ValueError("decimal text must be nonempty and whitespace-free")
    try:
        number = value if isinstance(value, Decimal) else Decimal(value)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("revision value is not valid decimal text") from exc
    if not number.is_finite():
        raise ValueError("revision values must be finite")
    if number == 0:
        return "0"
    rendered = format(number, "f")
    if "." in rendered:
        rendered = rendered.rstrip("0").rstrip(".")
    if rendered.startswith("+"):
        rendered = rendered[1:]
    return rendered


def canonical_decimal_fraction(value: str) -> Fraction:
    """Parse canonical finite-decimal text as an exact rational number."""
    if canonical_decimal_text(value) != value:
        raise ValueError("revision decimal text is not canonical")
    return Fraction(value)


def canonical_fraction_decimal_text(value: Fraction) -> str:
    """Render an exact rational only when it has a finite decimal expansion."""
    if type(value) is not Fraction:
        raise ValueError("revision arithmetic requires an exact Fraction")
    numerator = value.numerator
    denominator = value.denominator
    power_of_two = 0
    power_of_five = 0
    while denominator % 2 == 0:
        denominator //= 2
        power_of_two += 1
    while denominator % 5 == 0:
        denominator //= 5
        power_of_five += 1
    if denominator != 1:
        raise ValueError("exact rational does not have a finite decimal representation")
    if numerator == 0:
        return "0"

    decimal_places = max(power_of_two, power_of_five)
    scaled = abs(numerator)
    scaled *= 2 ** (decimal_places - power_of_two)
    scaled *= 5 ** (decimal_places - power_of_five)
    digits = str(scaled)
    if decimal_places:
        digits = digits.zfill(decimal_places + 1)
        rendered = f"{digits[:-decimal_places]}.{digits[-decimal_places:]}"
        rendered = rendered.rstrip("0").rstrip(".")
    else:
        rendered = digits
    return f"-{rendered}" if numerator < 0 else rendered


def canonical_model_bytes(model: BaseModel) -> bytes:
    """Serialize one validated model as deterministic compact UTF-8 JSON."""
    payload = model.model_dump(mode="json", warnings="error")
    return json.dumps(
        payload,
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def _identity(prefix: str, payload: object) -> str:
    serialized = json.dumps(
        payload,
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return f"{prefix}-{hashlib.sha256(serialized).hexdigest().upper()[:40]}"


class ComparisonWindow(_FrozenRevisionModel):
    """Exact common window within which received vintages are comparable."""

    first_session: date
    last_session: date
    session_count: int = Field(ge=1)

    @model_validator(mode="after")
    def validate_order(self) -> ComparisonWindow:
        if self.last_session < self.first_session:
            raise ValueError("comparison window is reversed")
        return self

    def contains(self, session_date: date) -> bool:
        """Return whether a session belongs to the common comparison window."""
        return self.first_session <= session_date <= self.last_session


class CanonicalComparisonKey(_FrozenRevisionModel):
    """Canonical comparison key frozen by IR-D1 section 6."""

    instrument_version_id: Identifier
    session_date: date
    field_name: Identifier
    price_basis: Identifier | None
    unit: Identifier
    currency: Identifier | None

    @property
    def logical_key(self) -> tuple[str, date, str]:
        """Return the identity used to detect cross-vintage semantic drift."""
        return (self.instrument_version_id, self.session_date, self.field_name)

    @property
    def sort_key(self) -> tuple[str, str, str, str, str, str]:
        """Return the total deterministic order of canonical keys."""
        return (
            self.instrument_version_id,
            self.session_date.isoformat(),
            self.field_name,
            self.price_basis or "",
            self.unit,
            self.currency or "",
        )


class SnapshotLineage(_FrozenRevisionModel):
    """The raw and silver identities of one complete received vintage."""

    raw_snapshot_id: Identifier
    raw_snapshot_manifest_sha256: Sha256
    silver_snapshot_id: Identifier
    silver_snapshot_manifest_sha256: Sha256


def revision_value_bundle_identity(snapshot: SnapshotLineage) -> str:
    """Return the deterministic exact-companion artifact identity for one lineage."""
    payload = json.dumps(
        snapshot.model_dump(mode="json", warnings="error"),
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return f"revision-value-bundle-{hashlib.sha256(payload).hexdigest().upper()}"


def revision_comparison_artifact_identity(contract_id: str, comparison_id: str) -> str:
    """Return a full-SHA directory identity for one contract/result pair."""
    payload = json.dumps(
        {"comparison_id": comparison_id, "contract_id": contract_id},
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return f"revision-comparison-artifacts-{hashlib.sha256(payload).hexdigest().upper()}"


def _revision_value_payload(
    *,
    key: CanonicalComparisonKey,
    canonical_decimal: str,
    snapshot: SnapshotLineage,
    silver_identity_state: SilverIdentityState,
    observation_id: str | None,
    revision_id: str | None,
    source_record_id: str,
    source_manifest_id: str,
    raw_partition_sha256: str,
    retrieval_time: object,
    comparison_eligible: bool,
    ineligibility_reason: str | None,
) -> dict[str, object]:
    return {
        "schema_version": REVISION_VALUE_VERSION,
        "key": key.model_dump(mode="json"),
        "canonical_decimal": canonical_decimal,
        "presence_semantics": "REPORTED_VALUE",
        "snapshot": snapshot.model_dump(mode="json"),
        "silver_identity_state": silver_identity_state.value,
        "observation_id": observation_id,
        "revision_id": revision_id,
        "source_record_id": source_record_id,
        "source_manifest_id": source_manifest_id,
        "raw_partition_sha256": raw_partition_sha256.upper(),
        "retrieval_time": retrieval_time,
        "comparison_eligible": comparison_eligible,
        "ineligibility_reason": ineligibility_reason,
    }


class RevisionValue(_FrozenRevisionModel):
    """Exact-decimal companion bound to verified raw and silver parents."""

    schema_version: Literal["mrie.revision_value.v1"] = "mrie.revision_value.v1"
    revision_value_id: Identifier
    key: CanonicalComparisonKey
    canonical_decimal: str
    presence_semantics: Literal["REPORTED_VALUE"] = "REPORTED_VALUE"
    snapshot: SnapshotLineage
    silver_identity_state: SilverIdentityState = SilverIdentityState.RECONCILED
    observation_id: Identifier | None
    revision_id: Identifier | None
    source_record_id: Identifier
    source_manifest_id: Identifier
    raw_partition_sha256: Sha256
    retrieval_time: UtcDateTime
    comparison_eligible: bool = True
    ineligibility_reason: Identifier | None = None

    @field_validator("canonical_decimal")
    @classmethod
    def require_canonical_decimal(cls, value: str) -> str:
        if canonical_decimal_text(value) != value:
            raise ValueError("revision decimal text is not canonical")
        return value

    @model_validator(mode="after")
    def validate_value(self) -> RevisionValue:
        if self.comparison_eligible == (self.ineligibility_reason is not None):
            raise ValueError(
                "ineligibility reason must exist exactly when comparison is ineligible"
            )
        if self.silver_identity_state is SilverIdentityState.RECONCILED:
            if self.observation_id is None or self.revision_id is None:
                raise ValueError("reconciled revision value requires silver identities")
        else:
            if self.observation_id is not None or self.revision_id is not None:
                raise ValueError("raw-only revision value cannot invent silver identities")
            if (
                self.key.field_name != "distribution.cash_per_share"
                or self.canonical_decimal != "0"
                or self.comparison_eligible
                or self.ineligibility_reason != "RAW_REPORTED_ZERO_WITHOUT_SILVER_OBSERVATION"
            ):
                raise ValueError(
                    "raw-only revision value must be an ineligible reported zero distribution"
                )
        expected = _identity(
            "revision-value",
            _revision_value_payload(
                key=self.key,
                canonical_decimal=self.canonical_decimal,
                snapshot=self.snapshot,
                silver_identity_state=self.silver_identity_state,
                observation_id=self.observation_id,
                revision_id=self.revision_id,
                source_record_id=self.source_record_id,
                source_manifest_id=self.source_manifest_id,
                raw_partition_sha256=self.raw_partition_sha256,
                retrieval_time=self.retrieval_time.isoformat(),
                comparison_eligible=self.comparison_eligible,
                ineligibility_reason=self.ineligibility_reason,
            ),
        )
        if self.revision_value_id != expected:
            raise ValueError("revision value identity does not match its canonical evidence")
        return self

    @classmethod
    def create(
        cls,
        *,
        key: CanonicalComparisonKey,
        value: Decimal | int | str,
        snapshot: SnapshotLineage,
        silver_identity_state: SilverIdentityState = SilverIdentityState.RECONCILED,
        observation_id: str | None,
        revision_id: str | None,
        source_record_id: str,
        source_manifest_id: str,
        raw_partition_sha256: str,
        retrieval_time: datetime,
        comparison_eligible: bool = True,
        ineligibility_reason: str | None = None,
    ) -> RevisionValue:
        """Build a companion with canonical Decimal text and deterministic identity."""
        canonical = canonical_decimal_text(value)
        payload = _revision_value_payload(
            key=key,
            canonical_decimal=canonical,
            snapshot=snapshot,
            silver_identity_state=silver_identity_state,
            observation_id=observation_id,
            revision_id=revision_id,
            source_record_id=source_record_id,
            source_manifest_id=source_manifest_id,
            raw_partition_sha256=raw_partition_sha256,
            retrieval_time=retrieval_time.astimezone(UTC).isoformat(),
            comparison_eligible=comparison_eligible,
            ineligibility_reason=ineligibility_reason,
        )
        return cls(
            revision_value_id=_identity("revision-value", payload),
            key=key,
            canonical_decimal=canonical,
            snapshot=snapshot,
            silver_identity_state=silver_identity_state,
            observation_id=observation_id,
            revision_id=revision_id,
            source_record_id=source_record_id,
            source_manifest_id=source_manifest_id,
            raw_partition_sha256=raw_partition_sha256,
            retrieval_time=retrieval_time,
            comparison_eligible=comparison_eligible,
            ineligibility_reason=ineligibility_reason,
        )


class ComparisonSide(_FrozenRevisionModel):
    """Nullable, side-specific lineage without invented absent-side identities."""

    snapshot: SnapshotLineage
    presence: SidePresence
    comparison_key: CanonicalComparisonKey | None = None
    revision_value_id: Identifier | None = None
    canonical_decimal: str | None = None
    silver_identity_state: SilverIdentityState | None = None
    observation_id: Identifier | None = None
    revision_id: Identifier | None = None
    source_record_id: Identifier | None = None
    source_manifest_id: Identifier | None = None
    raw_partition_sha256: Sha256 | None = None
    retrieval_time: UtcDateTime | None = None
    comparison_eligible: bool | None = None
    ineligibility_reason: Identifier | None = None
    candidate_revision_value_ids: tuple[Identifier, ...] = ()

    @field_validator("canonical_decimal")
    @classmethod
    def validate_optional_decimal(cls, value: str | None) -> str | None:
        if value is not None and canonical_decimal_text(value) != value:
            raise ValueError("comparison-side decimal text is not canonical")
        return value

    @model_validator(mode="after")
    def validate_presence(self) -> ComparisonSide:
        exact = (
            self.comparison_key,
            self.revision_value_id,
            self.canonical_decimal,
            self.silver_identity_state,
            self.source_record_id,
            self.source_manifest_id,
            self.raw_partition_sha256,
            self.retrieval_time,
            self.comparison_eligible,
        )
        if self.presence is SidePresence.PRESENT:
            if any(value is None for value in exact) or self.candidate_revision_value_ids:
                raise ValueError("present side requires exact lineage and no ambiguous candidates")
            if self.silver_identity_state is SilverIdentityState.RECONCILED:
                if self.observation_id is None or self.revision_id is None:
                    raise ValueError("reconciled present side requires silver identities")
            else:
                if self.observation_id is not None or self.revision_id is not None:
                    raise ValueError("raw-only present side cannot invent silver identities")
                if (
                    self.comparison_key is None
                    or self.comparison_key.field_name != "distribution.cash_per_share"
                    or self.canonical_decimal != "0"
                    or self.comparison_eligible
                    or self.ineligibility_reason != "RAW_REPORTED_ZERO_WITHOUT_SILVER_OBSERVATION"
                ):
                    raise ValueError(
                        "raw-only present side must be an ineligible reported zero distribution"
                    )
            if self.comparison_eligible == (self.ineligibility_reason is not None):
                raise ValueError(
                    "present-side ineligibility reason must exist exactly when ineligible"
                )
        elif self.presence is SidePresence.ABSENT:
            if (
                any(value is not None for value in exact)
                or self.observation_id is not None
                or self.revision_id is not None
                or self.ineligibility_reason is not None
                or self.candidate_revision_value_ids
            ):
                raise ValueError("absent side may bind only its complete snapshot")
        else:
            if (
                any(value is not None for value in exact)
                or self.observation_id is not None
                or self.revision_id is not None
                or self.ineligibility_reason is not None
            ):
                raise ValueError("ambiguous side cannot select one candidate by row order")
            if len(self.candidate_revision_value_ids) < 2:
                raise ValueError("ambiguous side requires every duplicate candidate identity")
            if len(set(self.candidate_revision_value_ids)) != len(
                self.candidate_revision_value_ids
            ):
                raise ValueError("ambiguous candidate identities must be unique")
            if self.candidate_revision_value_ids != tuple(
                sorted(self.candidate_revision_value_ids)
            ):
                raise ValueError("ambiguous candidate identities must be sorted")
        return self

    @classmethod
    def absent(cls, snapshot: SnapshotLineage) -> ComparisonSide:
        return cls(snapshot=snapshot, presence=SidePresence.ABSENT)

    @classmethod
    def present(cls, value: RevisionValue, expected: SnapshotLineage) -> ComparisonSide:
        if value.snapshot != expected:
            raise RevisionComparisonError("revision value does not belong to the expected snapshot")
        return cls(
            snapshot=expected,
            presence=SidePresence.PRESENT,
            comparison_key=value.key,
            revision_value_id=value.revision_value_id,
            canonical_decimal=value.canonical_decimal,
            silver_identity_state=value.silver_identity_state,
            observation_id=value.observation_id,
            revision_id=value.revision_id,
            source_record_id=value.source_record_id,
            source_manifest_id=value.source_manifest_id,
            raw_partition_sha256=value.raw_partition_sha256,
            retrieval_time=value.retrieval_time,
            comparison_eligible=value.comparison_eligible,
            ineligibility_reason=value.ineligibility_reason,
        )

    @classmethod
    def ambiguous(
        cls, values: tuple[RevisionValue, ...], expected: SnapshotLineage
    ) -> ComparisonSide:
        if len(values) < 2 or any(value.snapshot != expected for value in values):
            raise RevisionComparisonError("ambiguous values must share the expected snapshot")
        return cls(
            snapshot=expected,
            presence=SidePresence.AMBIGUOUS,
            candidate_revision_value_ids=tuple(sorted(value.revision_value_id for value in values)),
        )


class ExactRatio(_FrozenRevisionModel):
    """A normalized, nonnegative exact rational number."""

    numerator: int = Field(ge=0)
    denominator: int = Field(ge=1)

    @model_validator(mode="after")
    def validate_reduced(self) -> ExactRatio:
        if gcd(self.numerator, self.denominator) != 1:
            raise ValueError("exact ratio must be reduced")
        return self

    @classmethod
    def from_fraction(cls, value: Fraction) -> ExactRatio:
        if value < 0:
            raise ValueError("revision ratios cannot be negative")
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> Fraction:
        """Return the lossless standard-library representation."""
        return Fraction(self.numerator, self.denominator)


class RevisionComparisonRecord(_FrozenRevisionModel):
    """One exhaustive common-window comparison record."""

    schema_version: Literal["mrie.revision_comparison.v1"] = "mrie.revision_comparison.v1"
    comparison_record_id: Identifier
    key: CanonicalComparisonKey
    status: ComparisonStatus
    prior: ComparisonSide
    later: ComparisonSide
    absolute_difference: str | None = None
    absolute_revision_ratio: ExactRatio | None = None
    not_comparable_reasons: tuple[NotComparableReason, ...] = ()

    @field_validator("absolute_difference")
    @classmethod
    def validate_difference(cls, value: str | None) -> str | None:
        if value is not None and canonical_decimal_text(value) != value:
            raise ValueError("absolute difference is not canonical decimal text")
        return value

    @model_validator(mode="after")
    def validate_status(self) -> RevisionComparisonRecord:
        prior_present = self.prior.presence is SidePresence.PRESENT
        later_present = self.later.presence is SidePresence.PRESENT
        if prior_present and self.prior.comparison_key != self.key:
            raise ValueError("prior-side comparison key does not match the record key")
        if later_present and self.later.comparison_key != self.key:
            raise ValueError("later-side comparison key does not match the record key")
        expected_presence = {
            ComparisonStatus.UNCHANGED: (True, True),
            ComparisonStatus.CHANGED_IN_LATER_VINTAGE: (True, True),
            ComparisonStatus.ADDED_IN_LATER_VINTAGE: (False, True),
            ComparisonStatus.OMITTED_IN_LATER_VINTAGE: (True, False),
        }
        if self.status is ComparisonStatus.NOT_COMPARABLE:
            if not self.not_comparable_reasons:
                raise ValueError("not-comparable records require a reason")
        else:
            if (prior_present, later_present) != expected_presence[self.status]:
                raise ValueError("comparison status conflicts with side presence")
            if self.not_comparable_reasons:
                raise ValueError("comparable records cannot carry not-comparable reasons")
            if (prior_present and not self.prior.comparison_eligible) or (
                later_present and not self.later.comparison_eligible
            ):
                raise ValueError("ineligible evidence cannot produce a comparable record")
        if self.not_comparable_reasons != tuple(sorted(set(self.not_comparable_reasons), key=str)):
            raise ValueError("not-comparable reasons must be sorted and unique")
        expected_local_reasons: set[NotComparableReason] = set()
        if self.prior.presence is SidePresence.AMBIGUOUS:
            expected_local_reasons.add(NotComparableReason.DUPLICATE_PRIOR_KEY)
        if self.later.presence is SidePresence.AMBIGUOUS:
            expected_local_reasons.add(NotComparableReason.DUPLICATE_LATER_KEY)
        if prior_present and self.prior.comparison_eligible is False:
            expected_local_reasons.add(NotComparableReason.PRIOR_INELIGIBLE)
        if later_present and self.later.comparison_eligible is False:
            expected_local_reasons.add(NotComparableReason.LATER_INELIGIBLE)
        actual_reasons = set(self.not_comparable_reasons)
        if expected_local_reasons.difference(actual_reasons):
            raise ValueError("not-comparable record omits a side-derived reason")
        if actual_reasons.difference(expected_local_reasons | {NotComparableReason.SEMANTIC_DRIFT}):
            raise ValueError("not-comparable record carries a reason unsupported by its sides")
        if self.status is ComparisonStatus.CHANGED_IN_LATER_VINTAGE:
            if self.absolute_difference is None:
                raise ValueError("changed record requires an exact absolute difference")
            assert self.prior.canonical_decimal is not None
            assert self.later.canonical_decimal is not None
            prior_fraction = canonical_decimal_fraction(self.prior.canonical_decimal)
            later_fraction = canonical_decimal_fraction(self.later.canonical_decimal)
            if prior_fraction == later_fraction:
                raise ValueError("changed record requires distinct canonical values")
            exact_difference = abs(later_fraction - prior_fraction)
            expected_difference = canonical_fraction_decimal_text(exact_difference)
            if self.absolute_difference != expected_difference:
                raise ValueError("changed record absolute difference is not derived from its sides")
            expected_ratio = (
                None
                if prior_fraction == 0
                else ExactRatio.from_fraction(exact_difference / abs(prior_fraction))
            )
            if self.absolute_revision_ratio != expected_ratio:
                raise ValueError("changed record revision ratio is not derived from its sides")
        elif self.status is ComparisonStatus.UNCHANGED:
            if self.absolute_difference != "0" or self.absolute_revision_ratio is not None:
                raise ValueError("unchanged record must retain only an exact zero difference")
            if self.prior.canonical_decimal != self.later.canonical_decimal:
                raise ValueError("unchanged record requires identical canonical values")
        elif self.status is ComparisonStatus.NOT_COMPARABLE and prior_present and later_present:
            assert self.prior.canonical_decimal is not None
            assert self.later.canonical_decimal is not None
            exact_difference = abs(
                canonical_decimal_fraction(self.later.canonical_decimal)
                - canonical_decimal_fraction(self.prior.canonical_decimal)
            )
            expected_difference = canonical_fraction_decimal_text(exact_difference)
            if self.absolute_difference is None:
                raise ValueError("not-comparable exact pair requires an exact absolute difference")
            if self.absolute_difference != expected_difference:
                raise ValueError("not-comparable absolute difference is not derived from its sides")
            if self.absolute_revision_ratio is not None:
                raise ValueError("not-comparable record cannot carry a revision ratio")
        elif self.absolute_difference is not None or self.absolute_revision_ratio is not None:
            raise ValueError("record without an exact pair cannot carry a numeric difference")
        expected = _identity(
            "revision-record",
            self.model_dump(mode="json", exclude={"comparison_record_id"}, warnings="error"),
        )
        if self.comparison_record_id != expected:
            raise ValueError("comparison record identity does not match its evidence")
        return self

    @classmethod
    def create(
        cls,
        *,
        key: CanonicalComparisonKey,
        status: ComparisonStatus,
        prior: ComparisonSide,
        later: ComparisonSide,
        absolute_difference: str | None,
        absolute_revision_ratio: ExactRatio | None,
        not_comparable_reasons: tuple[NotComparableReason, ...],
    ) -> RevisionComparisonRecord:
        """Create a record and derive its deterministic content identity."""
        payload = {
            "schema_version": REVISION_COMPARISON_VERSION,
            "key": key,
            "status": status,
            "prior": prior,
            "later": later,
            "absolute_difference": absolute_difference,
            "absolute_revision_ratio": absolute_revision_ratio,
            "not_comparable_reasons": not_comparable_reasons,
        }
        return cls(
            comparison_record_id=_identity("revision-record", _jsonable(payload)),
            key=key,
            status=status,
            prior=prior,
            later=later,
            absolute_difference=absolute_difference,
            absolute_revision_ratio=absolute_revision_ratio,
            not_comparable_reasons=not_comparable_reasons,
        )


class ExtensionRecord(_FrozenRevisionModel):
    """One later-vintage observation outside the revision-comparison window."""

    schema_version: Literal["mrie.revision_extension.v1"] = "mrie.revision_extension.v1"
    extension_record_id: Identifier
    status: Literal["NEW_SESSION_OBSERVATION"] = "NEW_SESSION_OBSERVATION"
    key: CanonicalComparisonKey
    later: ComparisonSide

    @model_validator(mode="after")
    def validate_extension(self) -> ExtensionRecord:
        if self.later.presence is not SidePresence.PRESENT:
            raise ValueError("extension record requires one exact later-side value")
        if self.later.comparison_key != self.key:
            raise ValueError("extension record is not bound to its canonical key")
        if (
            not self.later.comparison_eligible
            and self.later.silver_identity_state is not SilverIdentityState.RAW_ONLY_REPORTED_ZERO
        ):
            raise ValueError("extension record contains unsupported ineligible evidence")
        expected = _identity(
            "revision-extension",
            self.model_dump(mode="json", exclude={"extension_record_id"}, warnings="error"),
        )
        if self.extension_record_id != expected:
            raise ValueError("extension record identity does not match its evidence")
        return self

    @classmethod
    def create(cls, *, key: CanonicalComparisonKey, later: ComparisonSide) -> ExtensionRecord:
        payload = {
            "schema_version": "mrie.revision_extension.v1",
            "status": "NEW_SESSION_OBSERVATION",
            "key": key.model_dump(mode="json"),
            "later": later.model_dump(mode="json"),
        }
        return cls(
            extension_record_id=_identity("revision-extension", payload),
            key=key,
            later=later,
        )


class StructuralChange(_FrozenRevisionModel):
    """One deterministic governed-output change that overrides numeric tolerance."""

    structural_change_id: Identifier
    kind: StructuralChangeKind
    output_identity: Identifier
    prior_value: str | None
    later_value: str | None

    @model_validator(mode="after")
    def validate_change(self) -> StructuralChange:
        if self.prior_value == self.later_value:
            raise ValueError("structural change values must differ")
        expected = _identity(
            "structural-change",
            self.model_dump(mode="json", exclude={"structural_change_id"}, warnings="error"),
        )
        if self.structural_change_id != expected:
            raise ValueError("structural change identity does not match its evidence")
        return self

    @classmethod
    def create(
        cls,
        *,
        kind: StructuralChangeKind,
        output_identity: str,
        prior_value: str | None,
        later_value: str | None,
    ) -> StructuralChange:
        payload = {
            "kind": kind.value,
            "output_identity": output_identity,
            "prior_value": prior_value,
            "later_value": later_value,
        }
        return cls(
            structural_change_id=_identity("structural-change", payload),
            kind=kind,
            output_identity=output_identity,
            prior_value=prior_value,
            later_value=later_value,
        )


class NumericRevisionStats(_FrozenRevisionModel):
    """Exact changed-record revision statistics for one deterministic subgroup."""

    scope: NumericScope
    group_value: Identifier | None
    record_count: int = Field(ge=0)
    unchanged_count: int = Field(ge=0)
    changed_count: int = Field(ge=0)
    denominator_count: int = Field(ge=0)
    prior_zero_excluded_count: int = Field(ge=0)
    added_excluded_count: int = Field(ge=0)
    omitted_excluded_count: int = Field(ge=0)
    not_comparable_excluded_count: int = Field(ge=0)
    mean_absolute_revision_ratio: ExactRatio | None
    max_absolute_revision_ratio: ExactRatio | None

    @model_validator(mode="after")
    def validate_stats(self) -> NumericRevisionStats:
        if (self.scope is NumericScope.AGGREGATE) != (self.group_value is None):
            raise ValueError("only aggregate statistics omit a group value")
        if self.denominator_count > self.changed_count:
            raise ValueError("numeric denominator cannot exceed changed records")
        if self.denominator_count + self.prior_zero_excluded_count != self.changed_count:
            raise ValueError("changed records must reconcile to the numeric denominator")
        if self.denominator_count == 0:
            if self.mean_absolute_revision_ratio is not None or self.max_absolute_revision_ratio:
                raise ValueError("empty denominator must retain exact NOT_EVALUABLE null ratios")
        elif self.mean_absolute_revision_ratio is None or self.max_absolute_revision_ratio is None:
            raise ValueError("nonempty denominator requires exact mean and maximum ratios")
        elif (
            self.mean_absolute_revision_ratio.as_fraction()
            > self.max_absolute_revision_ratio.as_fraction()
        ):
            raise ValueError("numeric mean cannot exceed the subgroup maximum")
        classified = (
            self.unchanged_count
            + self.changed_count
            + self.added_excluded_count
            + self.omitted_excluded_count
            + self.not_comparable_excluded_count
        )
        if classified != self.record_count:
            raise ValueError("numeric subgroup counts do not reconcile")
        return self

    @property
    def sort_key(self) -> tuple[str, str]:
        return (self.scope.value, self.group_value or "")


class InstrumentWindowStatusSummary(_FrozenRevisionModel):
    """Per-instrument common/extension coverage and exhaustive status counts."""

    instrument_version_id: Identifier
    prior_session_count: int = Field(ge=0)
    later_session_count: int = Field(ge=0)
    overlap_session_count: int = Field(ge=0)
    non_comparable_session_count: int = Field(ge=0)
    extension_session_count: int = Field(ge=0)
    comparison_record_count: int = Field(ge=0)
    extension_record_count: int = Field(ge=0)
    unchanged_count: int = Field(ge=0)
    added_count: int = Field(ge=0)
    changed_count: int = Field(ge=0)
    omitted_count: int = Field(ge=0)
    not_comparable_count: int = Field(ge=0)

    @model_validator(mode="after")
    def validate_counts(self) -> InstrumentWindowStatusSummary:
        classified = (
            self.unchanged_count
            + self.added_count
            + self.changed_count
            + self.omitted_count
            + self.not_comparable_count
        )
        if classified != self.comparison_record_count:
            raise ValueError("instrument status counts do not reconcile to comparison records")
        if self.overlap_session_count > min(
            self.prior_session_count,
            self.later_session_count,
        ):
            raise ValueError("instrument overlap sessions exceed side-specific presence")
        if self.non_comparable_session_count > max(
            self.prior_session_count,
            self.later_session_count,
        ):
            raise ValueError("instrument non-comparable sessions exceed observed sessions")
        return self


def _derive_numeric_stats(
    records: Sequence[RevisionComparisonRecord],
    *,
    scope: NumericScope,
    group_value: str | None,
) -> NumericRevisionStats:
    unchanged = sum(record.status is ComparisonStatus.UNCHANGED for record in records)
    changed_records = tuple(
        record for record in records if record.status is ComparisonStatus.CHANGED_IN_LATER_VINTAGE
    )
    ratios = tuple(
        record.absolute_revision_ratio.as_fraction()
        for record in changed_records
        if record.absolute_revision_ratio is not None
    )
    mean = ExactRatio.from_fraction(sum(ratios, Fraction()) / len(ratios)) if ratios else None
    maximum = ExactRatio.from_fraction(max(ratios)) if ratios else None
    return NumericRevisionStats(
        scope=scope,
        group_value=group_value,
        record_count=len(records),
        unchanged_count=unchanged,
        changed_count=len(changed_records),
        denominator_count=len(ratios),
        prior_zero_excluded_count=sum(
            record.status is ComparisonStatus.CHANGED_IN_LATER_VINTAGE
            and record.absolute_revision_ratio is None
            for record in records
        ),
        added_excluded_count=sum(
            record.status is ComparisonStatus.ADDED_IN_LATER_VINTAGE for record in records
        ),
        omitted_excluded_count=sum(
            record.status is ComparisonStatus.OMITTED_IN_LATER_VINTAGE for record in records
        ),
        not_comparable_excluded_count=sum(
            record.status is ComparisonStatus.NOT_COMPARABLE for record in records
        ),
        mean_absolute_revision_ratio=mean,
        max_absolute_revision_ratio=maximum,
    )


def derive_numeric_statistics(
    records: tuple[RevisionComparisonRecord, ...],
) -> tuple[NumericRevisionStats, ...]:
    """Recompute every exact aggregate, field, instrument, and session statistic."""
    stats = [_derive_numeric_stats(records, scope=NumericScope.AGGREGATE, group_value=None)]
    fields = sorted({record.key.field_name for record in records})
    instruments = sorted({record.key.instrument_version_id for record in records})
    sessions = sorted({record.key.session_date for record in records})
    stats.extend(
        _derive_numeric_stats(
            tuple(record for record in records if record.key.field_name == field),
            scope=NumericScope.FIELD,
            group_value=field,
        )
        for field in fields
    )
    stats.extend(
        _derive_numeric_stats(
            tuple(record for record in records if record.key.instrument_version_id == instrument),
            scope=NumericScope.INSTRUMENT,
            group_value=instrument,
        )
        for instrument in instruments
    )
    stats.extend(
        _derive_numeric_stats(
            tuple(record for record in records if record.key.session_date == session),
            scope=NumericScope.SESSION,
            group_value=session.isoformat(),
        )
        for session in sessions
    )
    return tuple(sorted(stats, key=lambda item: item.sort_key))


def derive_instrument_window_status_summaries(
    records: tuple[RevisionComparisonRecord, ...],
    extensions: tuple[ExtensionRecord, ...],
) -> tuple[InstrumentWindowStatusSummary, ...]:
    """Recompute per-instrument common/extension coverage and status counts."""
    instruments = sorted(
        {record.key.instrument_version_id for record in records}
        | {extension.key.instrument_version_id for extension in extensions}
    )
    summaries: list[InstrumentWindowStatusSummary] = []
    for instrument in instruments:
        selected_records = tuple(
            record for record in records if record.key.instrument_version_id == instrument
        )
        selected_extensions = tuple(
            extension
            for extension in extensions
            if extension.key.instrument_version_id == instrument
        )
        prior_sessions = {
            record.key.session_date
            for record in selected_records
            if record.prior.presence is not SidePresence.ABSENT
        }
        later_sessions = {
            record.key.session_date
            for record in selected_records
            if record.later.presence is not SidePresence.ABSENT
        }
        summaries.append(
            InstrumentWindowStatusSummary(
                instrument_version_id=instrument,
                prior_session_count=len(prior_sessions),
                later_session_count=len(later_sessions),
                overlap_session_count=len(prior_sessions & later_sessions),
                non_comparable_session_count=len(
                    {
                        record.key.session_date
                        for record in selected_records
                        if record.status is ComparisonStatus.NOT_COMPARABLE
                    }
                ),
                extension_session_count=len(
                    {extension.key.session_date for extension in selected_extensions}
                ),
                comparison_record_count=len(selected_records),
                extension_record_count=len(selected_extensions),
                unchanged_count=sum(
                    record.status is ComparisonStatus.UNCHANGED for record in selected_records
                ),
                added_count=sum(
                    record.status is ComparisonStatus.ADDED_IN_LATER_VINTAGE
                    for record in selected_records
                ),
                changed_count=sum(
                    record.status is ComparisonStatus.CHANGED_IN_LATER_VINTAGE
                    for record in selected_records
                ),
                omitted_count=sum(
                    record.status is ComparisonStatus.OMITTED_IN_LATER_VINTAGE
                    for record in selected_records
                ),
                not_comparable_count=sum(
                    record.status is ComparisonStatus.NOT_COMPARABLE for record in selected_records
                ),
            )
        )
    return tuple(summaries)


class RevisionComparisonResult(_FrozenRevisionModel):
    """Deterministic comparison result independent of input iteration order."""

    schema_version: Literal["mrie.revision_comparison_result.v1"] = (
        "mrie.revision_comparison_result.v1"
    )
    comparison_id: Identifier
    prior_snapshot: SnapshotLineage
    later_snapshot: SnapshotLineage
    comparison_window: ComparisonWindow
    records: tuple[RevisionComparisonRecord, ...]
    extensions: tuple[ExtensionRecord, ...]
    numeric_statistics: tuple[NumericRevisionStats, ...]
    instrument_window_status_summaries: tuple[InstrumentWindowStatusSummary, ...]
    structural_changes: tuple[StructuralChange, ...]
    result_state: RevisionResultState
    numeric_annotation: NumericAnnotation
    claim_ceiling: Literal["INFERRED"] = "INFERRED"
    limitations: tuple[str, ...] = REVISION_COMPARISON_LIMITATIONS
    incomplete_input_fields: tuple[Identifier, ...] = ()
    partial_input_fields: tuple[Identifier, ...] = ()

    @model_validator(mode="after")
    def validate_result(self) -> RevisionComparisonResult:
        if self.limitations != REVISION_COMPARISON_LIMITATIONS:
            raise ValueError("comparison result limitations are not the frozen inherited set")
        if (
            self.prior_snapshot.raw_snapshot_id == self.later_snapshot.raw_snapshot_id
            or self.prior_snapshot.raw_snapshot_manifest_sha256
            == self.later_snapshot.raw_snapshot_manifest_sha256
        ):
            raise ValueError("comparison requires distinct raw received-vintage identities")
        if (
            self.prior_snapshot.silver_snapshot_id == self.later_snapshot.silver_snapshot_id
            or self.prior_snapshot.silver_snapshot_manifest_sha256
            == self.later_snapshot.silver_snapshot_manifest_sha256
        ):
            raise ValueError("comparison requires distinct silver received-vintage identities")
        record_keys = [record.key.sort_key for record in self.records]
        if record_keys != sorted(record_keys) or len(record_keys) != len(set(record_keys)):
            raise ValueError("comparison records must be sorted with one record per key")
        extension_keys = [record.key.sort_key for record in self.extensions]
        if extension_keys != sorted(extension_keys) or len(extension_keys) != len(
            set(extension_keys)
        ):
            raise ValueError("extension records must be sorted with one record per key")
        if any(
            record.key.session_date <= self.comparison_window.last_session
            for record in self.extensions
        ):
            raise ValueError("extension records must follow the comparison window")
        if any(
            not self.comparison_window.contains(record.key.session_date) for record in self.records
        ):
            raise ValueError("comparison records cannot leave the common window")
        for record in self.records:
            if (
                record.prior.snapshot != self.prior_snapshot
                or record.later.snapshot != self.later_snapshot
            ):
                raise ValueError("comparison record carries foreign snapshot lineage")
        for extension in self.extensions:
            if (
                extension.later.snapshot != self.later_snapshot
                or extension.later.comparison_key != extension.key
            ):
                raise ValueError("extension record carries foreign snapshot lineage")
        expected_statistics = derive_numeric_statistics(self.records)
        if self.numeric_statistics != expected_statistics:
            raise ValueError("numeric statistics are not derived from comparison records")
        expected_window_summaries = derive_instrument_window_status_summaries(
            self.records,
            self.extensions,
        )
        if self.instrument_window_status_summaries != expected_window_summaries:
            raise ValueError(
                "instrument window/status summaries are not derived from comparison records"
            )
        if self.structural_changes != tuple(
            sorted(self.structural_changes, key=lambda item: item.structural_change_id)
        ):
            raise ValueError("structural changes must be sorted")
        if len({item.structural_change_id for item in self.structural_changes}) != len(
            self.structural_changes
        ):
            raise ValueError("structural change identities must be unique")
        if self.incomplete_input_fields != tuple(sorted(set(self.incomplete_input_fields))):
            raise ValueError("incomplete-input fields must be sorted and unique")
        if self.partial_input_fields != tuple(sorted(set(self.partial_input_fields))):
            raise ValueError("partial-input fields must be sorted and unique")
        prior_semantics: dict[tuple[str, date, str], set[CanonicalComparisonKey]] = defaultdict(set)
        later_semantics: dict[tuple[str, date, str], set[CanonicalComparisonKey]] = defaultdict(set)
        for record in self.records:
            if record.prior.presence is not SidePresence.ABSENT:
                prior_semantics[record.key.logical_key].add(record.key)
            if record.later.presence is not SidePresence.ABSENT:
                later_semantics[record.key.logical_key].add(record.key)
        drift_keys: set[CanonicalComparisonKey] = set()
        for logical_key in prior_semantics.keys() & later_semantics.keys():
            if prior_semantics[logical_key] != later_semantics[logical_key]:
                drift_keys.update(prior_semantics[logical_key])
                drift_keys.update(later_semantics[logical_key])
        for record in self.records:
            expected_reasons: set[NotComparableReason] = set()
            if record.prior.presence is SidePresence.AMBIGUOUS:
                expected_reasons.add(NotComparableReason.DUPLICATE_PRIOR_KEY)
            if record.later.presence is SidePresence.AMBIGUOUS:
                expected_reasons.add(NotComparableReason.DUPLICATE_LATER_KEY)
            if (
                record.prior.presence is SidePresence.PRESENT
                and record.prior.comparison_eligible is False
            ):
                expected_reasons.add(NotComparableReason.PRIOR_INELIGIBLE)
            if (
                record.later.presence is SidePresence.PRESENT
                and record.later.comparison_eligible is False
            ):
                expected_reasons.add(NotComparableReason.LATER_INELIGIBLE)
            if record.key in drift_keys:
                expected_reasons.add(NotComparableReason.SEMANTIC_DRIFT)
            if set(record.not_comparable_reasons) != expected_reasons:
                raise ValueError("comparison record reasons do not reconcile across the result")
            if bool(expected_reasons) != (record.status is ComparisonStatus.NOT_COMPARABLE):
                raise ValueError("comparison status does not reconcile to its result-wide reasons")
        expected_partial = tuple(
            sorted(
                set(self.incomplete_input_fields)
                | {
                    record.key.field_name
                    for record in self.records
                    if record.status is ComparisonStatus.NOT_COMPARABLE
                }
            )
        )
        if self.partial_input_fields != expected_partial:
            raise ValueError("partial-input fields are not derived from comparison evidence")
        critical_incomplete = bool(STRUCTURAL_POLICY_INPUT_FIELDS.intersection(expected_partial))
        if not self.records or critical_incomplete:
            expected_state = RevisionResultState.DATA_INSUFFICIENT
        elif any(change.kind in STRUCTURAL_OVERRIDE_KINDS for change in self.structural_changes):
            expected_state = RevisionResultState.REVISION_SENSITIVE
        elif all(record.status is ComparisonStatus.UNCHANGED for record in self.records):
            expected_state = RevisionResultState.NO_OBSERVED_REVISION
        else:
            expected_state = RevisionResultState.REVISION_OBSERVED_OUTPUT_STABLE
        if self.result_state is not expected_state:
            raise ValueError("result state is not derived from comparison evidence")
        aggregate = next(
            item for item in expected_statistics if item.scope is NumericScope.AGGREGATE
        )
        if expected_state is RevisionResultState.NO_OBSERVED_REVISION:
            expected_annotation = NumericAnnotation.NOT_APPLICABLE
        elif aggregate.mean_absolute_revision_ratio is None:
            expected_annotation = NumericAnnotation.USER_NUMERIC_TOLERANCE_NOT_EVALUABLE
        elif aggregate.mean_absolute_revision_ratio.as_fraction() < USER_NUMERIC_TOLERANCE:
            expected_annotation = NumericAnnotation.USER_NUMERIC_TOLERANCE_MET
        else:
            expected_annotation = NumericAnnotation.USER_NUMERIC_REVIEW_REQUIRED
        if self.numeric_annotation is not expected_annotation:
            raise ValueError("numeric annotation is not derived from exact revision statistics")
        expected = _identity(
            "revision-comparison",
            self.model_dump(mode="json", exclude={"comparison_id"}, warnings="error"),
        )
        if self.comparison_id != expected:
            raise ValueError("comparison identity does not match its exact result")
        return self

    @classmethod
    def create(
        cls,
        *,
        prior_snapshot: SnapshotLineage,
        later_snapshot: SnapshotLineage,
        comparison_window: ComparisonWindow,
        records: tuple[RevisionComparisonRecord, ...],
        extensions: tuple[ExtensionRecord, ...],
        numeric_statistics: tuple[NumericRevisionStats, ...],
        structural_changes: tuple[StructuralChange, ...],
        incomplete_input_fields: tuple[str, ...] = (),
    ) -> RevisionComparisonResult:
        ordered_incomplete = tuple(sorted(set(incomplete_input_fields)))
        partial_input_fields = tuple(
            sorted(
                set(ordered_incomplete)
                | {
                    record.key.field_name
                    for record in records
                    if record.status is ComparisonStatus.NOT_COMPARABLE
                }
            )
        )
        critical_incomplete = bool(
            STRUCTURAL_POLICY_INPUT_FIELDS.intersection(partial_input_fields)
        )
        if not records or critical_incomplete:
            result_state = RevisionResultState.DATA_INSUFFICIENT
        elif any(change.kind in STRUCTURAL_OVERRIDE_KINDS for change in structural_changes):
            result_state = RevisionResultState.REVISION_SENSITIVE
        elif all(record.status is ComparisonStatus.UNCHANGED for record in records):
            result_state = RevisionResultState.NO_OBSERVED_REVISION
        else:
            result_state = RevisionResultState.REVISION_OBSERVED_OUTPUT_STABLE
        aggregate = next(
            item for item in numeric_statistics if item.scope is NumericScope.AGGREGATE
        )
        if result_state is RevisionResultState.NO_OBSERVED_REVISION:
            numeric_annotation = NumericAnnotation.NOT_APPLICABLE
        elif aggregate.mean_absolute_revision_ratio is None:
            numeric_annotation = NumericAnnotation.USER_NUMERIC_TOLERANCE_NOT_EVALUABLE
        elif aggregate.mean_absolute_revision_ratio.as_fraction() < USER_NUMERIC_TOLERANCE:
            numeric_annotation = NumericAnnotation.USER_NUMERIC_TOLERANCE_MET
        else:
            numeric_annotation = NumericAnnotation.USER_NUMERIC_REVIEW_REQUIRED
        payload = {
            "schema_version": "mrie.revision_comparison_result.v1",
            "prior_snapshot": prior_snapshot,
            "later_snapshot": later_snapshot,
            "comparison_window": comparison_window,
            "records": records,
            "extensions": extensions,
            "numeric_statistics": numeric_statistics,
            "instrument_window_status_summaries": (
                derive_instrument_window_status_summaries(records, extensions)
            ),
            "structural_changes": structural_changes,
            "result_state": result_state,
            "numeric_annotation": numeric_annotation,
            "claim_ceiling": "INFERRED",
            "limitations": REVISION_COMPARISON_LIMITATIONS,
            "incomplete_input_fields": ordered_incomplete,
            "partial_input_fields": partial_input_fields,
        }
        return cls(
            comparison_id=_identity("revision-comparison", _jsonable(payload)),
            prior_snapshot=prior_snapshot,
            later_snapshot=later_snapshot,
            comparison_window=comparison_window,
            records=records,
            extensions=extensions,
            numeric_statistics=numeric_statistics,
            instrument_window_status_summaries=(
                derive_instrument_window_status_summaries(records, extensions)
            ),
            structural_changes=structural_changes,
            result_state=result_state,
            numeric_annotation=numeric_annotation,
            claim_ceiling="INFERRED",
            limitations=REVISION_COMPARISON_LIMITATIONS,
            incomplete_input_fields=ordered_incomplete,
            partial_input_fields=partial_input_fields,
        )


class RevisionValueArtifactReference(_FrozenRevisionModel):
    """Fixed-path canonical companion artifact bound to one snapshot lineage."""

    bundle_id: Identifier
    snapshot: SnapshotLineage
    relative_path: str
    content_sha256: Sha256
    byte_count: int = Field(gt=0)
    record_count: int = Field(gt=0)

    @model_validator(mode="after")
    def validate_reference(self) -> RevisionValueArtifactReference:
        if self.bundle_id != revision_value_bundle_identity(self.snapshot):
            raise ValueError("revision-value artifact identity does not match snapshot lineage")
        path = PurePosixPath(self.relative_path)
        expected = (
            PurePosixPath("data/gold/revision-evidence/revision-values")
            / self.bundle_id
            / f"revision-values-{self.content_sha256}.json"
        )
        if path.is_absolute() or path != expected:
            raise ValueError("revision-value artifact path is not the fixed lineage path")
        return self


class RevisionComparisonManifest(_FrozenRevisionModel):
    """Compact immutable manifest binding a contract to a comparison result."""

    schema_version: Literal["mrie.revision_comparison_manifest.v1"] = (
        "mrie.revision_comparison_manifest.v1"
    )
    manifest_id: Identifier
    contract_id: Identifier
    comparison_id: Identifier
    prior_revision_values: RevisionValueArtifactReference
    later_revision_values: RevisionValueArtifactReference
    prior_snapshot: SnapshotLineage
    later_snapshot: SnapshotLineage
    comparison_window: ComparisonWindow
    result_state: RevisionResultState
    numeric_annotation: NumericAnnotation
    record_count: int = Field(ge=0)
    extension_record_count: int = Field(ge=0)
    structural_change_count: int = Field(ge=0)
    instrument_window_status_summary_count: int = Field(ge=0)
    contract_byte_count: int = Field(gt=0)
    contract_sha256: Sha256
    contract_relative_path: str
    comparison_result_byte_count: int = Field(gt=0)
    comparison_result_sha256: Sha256
    comparison_result_relative_path: str
    records_sha256: Sha256
    extensions_sha256: Sha256
    numeric_statistics_sha256: Sha256
    structural_changes_sha256: Sha256
    instrument_window_status_summaries_sha256: Sha256
    claim_ceiling: Literal["INFERRED"] = "INFERRED"
    limitations: tuple[str, ...] = REVISION_COMPARISON_LIMITATIONS
    created_at: UtcDateTime

    @model_validator(mode="after")
    def validate_identity(self) -> RevisionComparisonManifest:
        if self.limitations != REVISION_COMPARISON_LIMITATIONS:
            raise ValueError("comparison manifest limitations are not the frozen inherited set")
        if self.prior_revision_values.snapshot != self.prior_snapshot:
            raise ValueError("prior revision-value artifact lineage does not match manifest")
        if self.later_revision_values.snapshot != self.later_snapshot:
            raise ValueError("later revision-value artifact lineage does not match manifest")
        result_path = PurePosixPath(self.comparison_result_relative_path)
        artifact_id = revision_comparison_artifact_identity(
            self.contract_id,
            self.comparison_id,
        )
        expected_result_path = (
            PurePosixPath("data/gold/revision-evidence/comparisons")
            / artifact_id
            / f"comparison-result-{self.comparison_result_sha256}.json"
        )
        if result_path.is_absolute() or result_path != expected_result_path:
            raise ValueError("comparison result path is not its fixed content-addressed path")
        contract_path = PurePosixPath(self.contract_relative_path)
        expected_contract_path = (
            PurePosixPath("data/gold/revision-evidence/comparisons")
            / artifact_id
            / f"comparison-contract-{self.contract_sha256}.json"
        )
        if contract_path.is_absolute() or contract_path != expected_contract_path:
            raise ValueError("comparison contract path is not its fixed content-addressed path")
        expected = _identity(
            "revision-manifest",
            self.model_dump(mode="json", exclude={"manifest_id"}, warnings="error"),
        )
        if self.manifest_id != expected:
            raise ValueError("comparison manifest identity does not match its evidence")
        return self

    @classmethod
    def create(
        cls,
        *,
        contract_id: str,
        comparison_id: str,
        prior_revision_values: RevisionValueArtifactReference,
        later_revision_values: RevisionValueArtifactReference,
        prior_snapshot: SnapshotLineage,
        later_snapshot: SnapshotLineage,
        comparison_window: ComparisonWindow,
        result_state: RevisionResultState,
        numeric_annotation: NumericAnnotation,
        record_count: int,
        extension_record_count: int,
        structural_change_count: int,
        instrument_window_status_summary_count: int,
        contract_byte_count: int,
        contract_sha256: str,
        contract_relative_path: str,
        comparison_result_byte_count: int,
        comparison_result_sha256: str,
        comparison_result_relative_path: str,
        records_sha256: str,
        extensions_sha256: str,
        numeric_statistics_sha256: str,
        structural_changes_sha256: str,
        instrument_window_status_summaries_sha256: str,
        created_at: datetime,
    ) -> RevisionComparisonManifest:
        payload = {
            "schema_version": REVISION_COMPARISON_MANIFEST_VERSION,
            "contract_id": contract_id,
            "comparison_id": comparison_id,
            "prior_revision_values": prior_revision_values,
            "later_revision_values": later_revision_values,
            "prior_snapshot": prior_snapshot,
            "later_snapshot": later_snapshot,
            "comparison_window": comparison_window,
            "result_state": result_state,
            "numeric_annotation": numeric_annotation,
            "record_count": record_count,
            "extension_record_count": extension_record_count,
            "structural_change_count": structural_change_count,
            "instrument_window_status_summary_count": instrument_window_status_summary_count,
            "contract_byte_count": contract_byte_count,
            "contract_sha256": contract_sha256,
            "contract_relative_path": contract_relative_path,
            "comparison_result_byte_count": comparison_result_byte_count,
            "comparison_result_sha256": comparison_result_sha256,
            "comparison_result_relative_path": comparison_result_relative_path,
            "records_sha256": records_sha256,
            "extensions_sha256": extensions_sha256,
            "numeric_statistics_sha256": numeric_statistics_sha256,
            "structural_changes_sha256": structural_changes_sha256,
            "instrument_window_status_summaries_sha256": (
                instrument_window_status_summaries_sha256
            ),
            "claim_ceiling": "INFERRED",
            "limitations": REVISION_COMPARISON_LIMITATIONS,
            "created_at": created_at,
        }
        return cls(
            manifest_id=_identity("revision-manifest", _jsonable(payload)),
            contract_id=contract_id,
            comparison_id=comparison_id,
            prior_revision_values=prior_revision_values,
            later_revision_values=later_revision_values,
            prior_snapshot=prior_snapshot,
            later_snapshot=later_snapshot,
            comparison_window=comparison_window,
            result_state=result_state,
            numeric_annotation=numeric_annotation,
            record_count=record_count,
            extension_record_count=extension_record_count,
            structural_change_count=structural_change_count,
            instrument_window_status_summary_count=instrument_window_status_summary_count,
            contract_byte_count=contract_byte_count,
            contract_sha256=contract_sha256,
            contract_relative_path=contract_relative_path,
            comparison_result_byte_count=comparison_result_byte_count,
            comparison_result_sha256=comparison_result_sha256,
            comparison_result_relative_path=comparison_result_relative_path,
            records_sha256=records_sha256,
            extensions_sha256=extensions_sha256,
            numeric_statistics_sha256=numeric_statistics_sha256,
            structural_changes_sha256=structural_changes_sha256,
            instrument_window_status_summaries_sha256=(instrument_window_status_summaries_sha256),
            limitations=REVISION_COMPARISON_LIMITATIONS,
            created_at=created_at,
        )


def _jsonable(payload: object) -> object:
    """Round-trip arbitrary nested model input into deterministic JSON-compatible values."""
    if isinstance(payload, BaseModel):
        return payload.model_dump(mode="json", warnings="error")
    if isinstance(payload, dict):
        return {str(key): _jsonable(value) for key, value in payload.items()}
    if isinstance(payload, (tuple, list)):
        return [_jsonable(value) for value in payload]
    if isinstance(payload, StrEnum):
        return payload.value
    if isinstance(payload, datetime):
        if payload.tzinfo is None or payload.utcoffset() is None:
            raise ValueError("identity timestamps must be timezone-aware")
        return payload.astimezone(UTC).isoformat().replace("+00:00", "Z")
    if isinstance(payload, date):
        return payload.isoformat()
    return payload


def digest_models(models: tuple[BaseModel, ...]) -> str:
    """Hash one ordered model sequence without introducing display rounding."""
    payload = b"[" + b",".join(canonical_model_bytes(model) for model in models) + b"]"
    return hashlib.sha256(payload).hexdigest().upper()
