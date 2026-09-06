"""Frozen Phase 4 policy loaded from the pre-registered configuration file."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Final, Literal

import yaml  # type: ignore[import-untyped]
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from mrie.errors import GovernedFileError, MrieError, PathContainmentError
from mrie.paths import safe_read_bytes

POLICY_RELATIVE_PATH: Final[Path] = Path("config/research/phase4_baseline.v1.yaml")
POLICY_ID: Final[str] = "mrie.phase4_baseline.v1"
EXPERIMENT_ID: Final[str] = "exp-phase4-baseline-v1"
PHASE4_POLICY_V1_SHA256: Final[str] = (
    "6EC2D636F8F7829F31711D21E6A6A2A0B9D03F3C84813046D2410C16483665C8"
)
"""SHA-256 of the pre-registered YAML as frozen on September 6, 2026 (never tuned)."""

LEADERSHIP_STATES: Final[tuple[str, ...]] = (
    "NOT_EVALUATED",
    "NEUTRAL",
    "EMERGING",
    "LEADING",
    "CO_LEADING",
    "WEAKENING",
    "EXITED",
)


class PolicyError(MrieError):
    """Raised when the frozen Phase 4 policy cannot be loaded or has drifted."""


class _Frozen(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class PolicyIdentity(_Frozen):
    id: Literal["mrie.phase4_baseline.v1"]
    experiment_id: Literal["exp-phase4-baseline-v1"]
    registered_on: str
    kind: Literal["deterministic_demand_proxy_reconstruction"]
    claim_ceiling: Literal["INFERRED"]


class PolicyInputs(_Frozen):
    raw_snapshot_id: str
    raw_snapshot_manifest_sha256: str = Field(pattern=r"^[A-F0-9]{64}$")
    silver_transformation_version: Literal["mrie.silver.yfinance.v1"]
    silver_record_version: Literal["mrie.observation.v1"]
    price_field: Literal["price.adjusted_close"]
    price_basis: Literal["TOTAL_RETURN_ADJUSTED"]
    volume_field: Literal["volume.shares"]
    history_basis: Literal["LATEST_REVISED_HISTORY"]
    availability_rule: Literal["availability_time_equals_retrieval_time"]
    admission_labels: tuple[str, ...]


class PolicyCalendar(_Frozen):
    id: str
    first_session: str
    last_session: str
    session_count: int = Field(ge=1)
    decision_time_local: str
    decision_timezone: Literal["America/New_York"]
    close_time_local: str
    feature_lag_sessions: Literal[0]


class PolicyUniverse(_Frozen):
    version_id: Literal["mrie.core19.v1"]
    benchmark: Literal["SPY"]
    ranked_sectors: tuple[str, ...] = Field(min_length=1)
    context_instruments: tuple[str, ...]
    tie_break: Literal["universe_order"]


class PolicyVolumeParticipation(_Frozen):
    numerator: str
    denominator: str
    numerator_sessions: int = Field(ge=1)
    denominator_sessions: int = Field(ge=1)
    confirmation_threshold: float


class PolicyStandardization(_Frozen):
    population: Literal["ranked_sectors"]
    statistic: Literal["sample_standard_deviation"]
    zero_dispersion_rule: Literal["z_equals_zero"]


class PolicyComposite(_Frozen):
    formula: str
    weights: tuple[int, ...]


class PolicyWarmUp(_Frozen):
    first_evaluable_session_index: int = Field(ge=0)
    state: Literal["NOT_EVALUATED"]


class PolicyFormula(_Frozen):
    formula: str


class PolicyMeasures(_Frozen):
    lookbacks_sessions: tuple[int, ...] = Field(min_length=1)
    log_return: PolicyFormula
    relative_strength: PolicyFormula
    volume_participation: PolicyVolumeParticipation
    cross_sectional_standardization: PolicyStandardization
    composite: PolicyComposite
    warm_up: PolicyWarmUp


class PolicyLeadership(_Frozen):
    rank_direction: Literal["descending_composite"]
    entry_rank_max: int = Field(ge=1)
    exit_rank_min: int = Field(ge=1)
    persistence_sessions: int = Field(ge=1)
    co_leadership_band_standard_deviations: float = Field(ge=0.0)
    states: tuple[str, ...]
    gap_rule: str
    open_at_cutoff_termination_reason: Literal["OPEN_AT_CUTOFF"]
    exit_termination_reason: Literal["EXIT_RULE_SUSTAINED"]


class PolicyHandoffs(_Frozen):
    window_sessions: int = Field(ge=0)
    dollar_movement_claim: Literal["prohibited"]


class PolicyReportClassification(_Frozen):
    strengthening_states: tuple[str, ...]
    strengthening_rank_max: int
    weakening_states: tuple[str, ...]
    weakening_rank_min: int
    breadth_sub_score: Literal["DATA_INSUFFICIENT"]
    flow_sub_score: Literal["DATA_INSUFFICIENT"]
    regime_context: Literal["NOT_EVALUATED"]
    narrative_sub_score: Literal["NOT_EVALUATED"]


class PolicyMissingData(_Frozen):
    required_valid_sectors_for_ranking: int = Field(ge=1)
    benchmark_required: Literal[True]
    sector_measure_status_when_input_missing: Literal["DATA_INSUFFICIENT"]
    session_state_when_ranking_impossible: Literal["NOT_EVALUATED"]
    zero_or_missing_volume_median: Literal["DATA_INSUFFICIENT"]


class Phase4Policy(_Frozen):
    """Typed, validated view of the frozen ``mrie.phase4_baseline.v1`` configuration."""

    policy: PolicyIdentity
    inputs: PolicyInputs
    calendar: PolicyCalendar
    universe: PolicyUniverse
    measures: PolicyMeasures
    leadership: PolicyLeadership
    handoffs: PolicyHandoffs
    report_classification: PolicyReportClassification
    missing_data: PolicyMissingData
    invalidation: tuple[str, ...]

    @model_validator(mode="after")
    def validate_binding_values(self) -> Phase4Policy:
        """Require the ADR 0011 binding values; any other value is a different policy."""
        if self.measures.lookbacks_sessions != (20, 60, 120):
            raise ValueError("policy v1 lookbacks must be 20, 60, and 120 sessions")
        if self.leadership.entry_rank_max != 3 or self.leadership.exit_rank_min != 6:
            raise ValueError("policy v1 entry and exit ranks must be 3 and 6")
        if self.leadership.persistence_sessions != 5:
            raise ValueError("policy v1 persistence must be 5 sessions")
        if self.leadership.co_leadership_band_standard_deviations != 0.25:
            raise ValueError("policy v1 co-leadership band must be 0.25 standard deviations")
        if (
            self.measures.volume_participation.numerator_sessions != 20
            or self.measures.volume_participation.denominator_sessions != 120
        ):
            raise ValueError("policy v1 volume participation must be 20 over 120 sessions")
        if self.measures.warm_up.first_evaluable_session_index != max(
            self.measures.lookbacks_sessions
        ):
            raise ValueError("policy v1 warm-up must equal the longest lookback")
        if self.leadership.states != LEADERSHIP_STATES:
            raise ValueError("policy v1 state vocabulary is fixed by Blueprint section 11")
        if len(self.measures.composite.weights) != len(self.measures.lookbacks_sessions) or any(
            weight != 1 for weight in self.measures.composite.weights
        ):
            raise ValueError("policy v1 composite must be equal-weighted")
        if self.universe.benchmark in self.universe.ranked_sectors:
            raise ValueError("the benchmark cannot be a ranked sector")
        overlap = set(self.universe.ranked_sectors) & set(self.universe.context_instruments)
        if overlap or self.universe.benchmark in self.universe.context_instruments:
            raise ValueError("ranked, benchmark, and context instruments must be disjoint")
        if self.missing_data.required_valid_sectors_for_ranking != len(
            self.universe.ranked_sectors
        ):
            raise ValueError("policy v1 ranking requires every ranked sector")
        return self

    @property
    def all_symbols(self) -> tuple[str, ...]:
        """Every instrument the baseline reads, in universe order."""
        return (
            *self.universe.ranked_sectors,
            self.universe.benchmark,
            *self.universe.context_instruments,
        )


def load_phase4_policy(
    root: Path,
    *,
    expected_sha256: str | None = PHASE4_POLICY_V1_SHA256,
) -> tuple[Phase4Policy, str]:
    """Read, hash, and validate the frozen policy; refuse drift from the registered bytes."""
    try:
        payload = safe_read_bytes(root / POLICY_RELATIVE_PATH, root)
    except (GovernedFileError, OSError, PathContainmentError) as exc:
        raise PolicyError("The frozen Phase 4 policy could not be read safely.") from exc
    digest = hashlib.sha256(payload).hexdigest().upper()
    if expected_sha256 is not None and digest != expected_sha256:
        raise PolicyError(
            "The Phase 4 policy bytes differ from the pre-registered v1 identity; "
            "a changed policy must be registered as a new version."
        )
    try:
        loaded = yaml.safe_load(payload)
        policy = Phase4Policy.model_validate(loaded)
    except (yaml.YAMLError, ValidationError, ValueError, TypeError) as exc:
        raise PolicyError(f"The Phase 4 policy is invalid: {exc}") from exc
    return policy, digest
