"""Leakage-resistant chronological validation primitives for the MRIE MVP.

The default policy is sized for the MVP's roughly 773-session history. It
partitions the latest 126 *eligible forecast origins* into a terminal evaluation
window and builds expanding-window development folds from earlier sessions.
That window is only epistemically untouched when it was frozen before anyone
inspected its outcomes; this module does not make that historical claim.

Dates supplied to :func:`build_chronological_validation_plan` are ordered
market sessions, not already-labelled rows.  The final ``forecast_horizon``
sessions are therefore terminally censored because their outcomes are not
present.  Purge windows ensure that a development label cannot reach into the
next validation block or the locked holdout.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import asdict, dataclass
from datetime import date
from math import sqrt
from statistics import NormalDist

import pandas as pd  # type: ignore[import-untyped]

VALIDATION_POLICY_VERSION = "mrie.chronological_validation.v1"


@dataclass(frozen=True, slots=True)
class ValidationPolicy:
    """Deterministic chronological split policy.

    ``forecast_horizon`` is measured in sessions.  For next-session
    hypotheses it remains one.  Holdout observations are final-evaluation-only
    and must never be used to choose features, thresholds, or decision rules.
    """

    version: str = VALIDATION_POLICY_VERSION
    forecast_horizon: int = 1
    min_train_sessions: int = 252
    validation_sessions: int = 63
    holdout_sessions: int = 126
    min_development_folds: int = 3

    def validate(self) -> None:
        """Reject invalid or ambiguous split settings."""
        if not self.version:
            raise ValueError("validation policy version must be non-empty")
        for name, value in (
            ("forecast_horizon", self.forecast_horizon),
            ("min_train_sessions", self.min_train_sessions),
            ("validation_sessions", self.validation_sessions),
            ("holdout_sessions", self.holdout_sessions),
            ("min_development_folds", self.min_development_folds),
        ):
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise ValueError(f"{name} must be a positive integer")


DEFAULT_VALIDATION_POLICY = ValidationPolicy()


@dataclass(frozen=True, slots=True)
class FrozenHoldoutBoundary:
    """Absolute inclusive dates for forecast origins in a frozen terminal window.

    Supplying this binding prevents a growing dataset from silently sliding a
    previously selected final evaluation window forward. Dates must use canonical
    ``YYYY-MM-DD`` form and describe forecast origins, not their target dates.
    """

    start_date: str
    end_date: str

    def validate(self) -> None:
        """Reject missing, noncanonical, or reversed boundary dates."""
        parsed: list[date] = []
        for name, value in (("start_date", self.start_date), ("end_date", self.end_date)):
            if not isinstance(value, str) or not value:
                raise ValueError(f"frozen holdout {name} must be a canonical date string")
            try:
                parsed_value = date.fromisoformat(value)
            except ValueError as exc:
                raise ValueError(
                    f"frozen holdout {name} must use canonical YYYY-MM-DD form"
                ) from exc
            if parsed_value.isoformat() != value:
                raise ValueError(f"frozen holdout {name} must use canonical YYYY-MM-DD form")
            parsed.append(parsed_value)
        if parsed[0] > parsed[1]:
            raise ValueError("frozen holdout start_date must not follow end_date")

    def as_dict(self) -> dict[str, str]:
        """Return JSON-compatible frozen boundary metadata."""
        return asdict(self)


@dataclass(frozen=True, slots=True)
class TemporalWindow:
    """One contiguous half-open range of chronological session positions."""

    role: str
    start_position: int
    stop_position: int
    start_date: str
    end_date: str
    sample_size: int

    @property
    def index_slice(self) -> slice:
        """Return the half-open positional slice represented by this window."""
        return slice(self.start_position, self.stop_position)

    def as_dict(self) -> dict[str, object]:
        """Return JSON-compatible window metadata."""
        return asdict(self)


@dataclass(frozen=True, slots=True)
class DevelopmentFold:
    """One expanding training window and its forward validation block."""

    fold_id: str
    train: TemporalWindow
    train_validation_purge: TemporalWindow
    validation: TemporalWindow
    forecast_horizon: int

    @property
    def max_train_target_position(self) -> int:
        """Last outcome position referenced by any training forecast origin."""
        return self.train.stop_position - 1 + self.forecast_horizon

    def as_dict(self) -> dict[str, object]:
        """Return JSON-compatible fold metadata."""
        return {
            "fold_id": self.fold_id,
            "train": self.train.as_dict(),
            "train_validation_purge": self.train_validation_purge.as_dict(),
            "validation": self.validation.as_dict(),
            "forecast_horizon": self.forecast_horizon,
            "max_train_target_position": self.max_train_target_position,
        }


@dataclass(frozen=True, slots=True)
class LockedHoldout:
    """Metadata for a no-tuning terminal evaluation range.

    The lock is a research contract rather than an access-control mechanism.
    It prevents tuning on the terminal window, but it does not prove that its
    outcomes were unseen before the boundary was defined.
    """

    window: TemporalWindow
    status: str = "RESERVED_FINAL_EVALUATION"
    purpose: str = "NO_TUNING_TERMINAL_EVALUATION"
    tuning_allowed: bool = False

    def as_dict(self) -> dict[str, object]:
        """Return JSON-compatible holdout metadata."""
        return {
            "window": self.window.as_dict(),
            "status": self.status,
            "purpose": self.purpose,
            "tuning_allowed": self.tuning_allowed,
        }


@dataclass(frozen=True, slots=True)
class ChronologicalValidationPlan:
    """Complete development/holdout split with auditable date boundaries."""

    policy: ValidationPolicy
    session_count: int
    eligible_forecast_origins: int
    development: TemporalWindow
    folds: tuple[DevelopmentFold, ...]
    holdout_boundary_purge: TemporalWindow
    holdout: LockedHoldout
    terminal_label_censor: TemporalWindow
    frozen_holdout_boundary: FrozenHoldoutBoundary | None = None

    def assert_no_leakage(self) -> None:
        """Raise if any target or split crosses a protected temporal boundary."""
        assert_temporal_integrity(self)

    def as_dict(self) -> dict[str, object]:
        """Return JSON-compatible plan and fold metadata."""
        return {
            "policy": asdict(self.policy),
            "session_count": self.session_count,
            "eligible_forecast_origins": self.eligible_forecast_origins,
            "development": self.development.as_dict(),
            "folds": [fold.as_dict() for fold in self.folds],
            "holdout_boundary_purge": self.holdout_boundary_purge.as_dict(),
            "holdout": self.holdout.as_dict(),
            "terminal_label_censor": self.terminal_label_censor.as_dict(),
            "frozen_holdout_boundary": (
                None
                if self.frozen_holdout_boundary is None
                else self.frozen_holdout_boundary.as_dict()
            ),
        }


def _normalize_dates(dates: Iterable[object]) -> tuple[pd.Timestamp, ...]:
    supplied = tuple(dates)
    if not supplied:
        raise ValueError("session dates must be non-empty")
    try:
        index = pd.DatetimeIndex(pd.to_datetime(supplied, errors="raise", utc=True))
    except (TypeError, ValueError) as exc:
        raise ValueError("session dates must be valid timestamps") from exc
    index = index.tz_localize(None).normalize()
    if index.has_duplicates:
        raise ValueError("session dates must be unique after date normalization")
    if not index.is_monotonic_increasing:
        raise ValueError("session dates must already be strictly increasing")
    return tuple(pd.Timestamp(value) for value in index)


def _window(
    role: str,
    start: int,
    stop: int,
    dates: Sequence[pd.Timestamp],
) -> TemporalWindow:
    if start < 0 or stop > len(dates) or start >= stop:
        raise ValueError(f"{role} must be a non-empty in-range temporal window")
    return TemporalWindow(
        role=role,
        start_position=start,
        stop_position=stop,
        start_date=dates[start].date().isoformat(),
        end_date=dates[stop - 1].date().isoformat(),
        sample_size=stop - start,
    )


def build_chronological_validation_plan(
    dates: Iterable[object],
    policy: ValidationPolicy = DEFAULT_VALIDATION_POLICY,
    *,
    frozen_holdout_boundary: FrozenHoldoutBoundary | None = None,
) -> ChronologicalValidationPlan:
    """Build expanding development folds and one no-tuning terminal window.

    The split is deterministic and never shuffles observations.  Validation
    blocks are contiguous and non-overlapping.  Training starts at the first
    supplied session and expands through prior development history.  The final
    development block absorbs any remainder so all safe development forecast
    origins are evaluated.
    """
    if not isinstance(policy, ValidationPolicy):
        raise TypeError("policy must be a ValidationPolicy")
    policy.validate()
    if frozen_holdout_boundary is not None:
        if not isinstance(frozen_holdout_boundary, FrozenHoldoutBoundary):
            raise TypeError("frozen_holdout_boundary must be a FrozenHoldoutBoundary")
        frozen_holdout_boundary.validate()
    normalized_dates = _normalize_dates(dates)
    session_count = len(normalized_dates)
    eligible_stop = session_count - policy.forecast_horizon
    holdout_start = eligible_stop - policy.holdout_sessions
    development_stop = holdout_start - policy.forecast_horizon
    first_validation_start = policy.min_train_sessions + policy.forecast_horizon
    validation_origin_count = development_stop - first_validation_start

    minimum_validation_origins = policy.validation_sessions * policy.min_development_folds
    if validation_origin_count < minimum_validation_origins:
        required = (
            policy.forecast_horizon
            + policy.holdout_sessions
            + policy.forecast_horizon
            + policy.min_train_sessions
            + policy.forecast_horizon
            + minimum_validation_origins
        )
        raise ValueError(
            "insufficient sessions for chronological validation: "
            f"received {session_count}, require at least {required} under policy "
            f"{policy.version}"
        )

    fold_count, remainder = divmod(validation_origin_count, policy.validation_sessions)
    if fold_count < policy.min_development_folds:
        raise ValueError("insufficient complete development folds")
    computed_holdout_start_date = normalized_dates[holdout_start].date().isoformat()
    computed_holdout_end_date = normalized_dates[eligible_stop - 1].date().isoformat()
    if frozen_holdout_boundary is not None and (
        frozen_holdout_boundary.start_date != computed_holdout_start_date
        or frozen_holdout_boundary.end_date != computed_holdout_end_date
    ):
        raise ValueError(
            "frozen holdout boundary mismatch: expected forecast origins "
            f"{frozen_holdout_boundary.start_date} through "
            f"{frozen_holdout_boundary.end_date}, computed "
            f"{computed_holdout_start_date} through {computed_holdout_end_date}; "
            "refusing to slide the frozen terminal evaluation window"
        )
    validation_sizes = [policy.validation_sessions] * fold_count
    validation_sizes[-1] += remainder

    folds: list[DevelopmentFold] = []
    validation_start = first_validation_start
    for fold_number, validation_size in enumerate(validation_sizes, start=1):
        train_stop = validation_start - policy.forecast_horizon
        validation_stop = validation_start + validation_size
        fold_id = f"development_fold_{fold_number:02d}"
        folds.append(
            DevelopmentFold(
                fold_id=fold_id,
                train=_window(f"{fold_id}:train", 0, train_stop, normalized_dates),
                train_validation_purge=_window(
                    f"{fold_id}:train_validation_purge",
                    train_stop,
                    validation_start,
                    normalized_dates,
                ),
                validation=_window(
                    f"{fold_id}:validation",
                    validation_start,
                    validation_stop,
                    normalized_dates,
                ),
                forecast_horizon=policy.forecast_horizon,
            )
        )
        validation_start = validation_stop

    plan = ChronologicalValidationPlan(
        policy=policy,
        session_count=session_count,
        eligible_forecast_origins=eligible_stop,
        development=_window("development", 0, development_stop, normalized_dates),
        folds=tuple(folds),
        holdout_boundary_purge=_window(
            "holdout_boundary_purge",
            development_stop,
            holdout_start,
            normalized_dates,
        ),
        holdout=LockedHoldout(
            window=_window("locked_holdout", holdout_start, eligible_stop, normalized_dates)
        ),
        terminal_label_censor=_window(
            "terminal_label_censor",
            eligible_stop,
            session_count,
            normalized_dates,
        ),
        frozen_holdout_boundary=frozen_holdout_boundary,
    )
    plan.assert_no_leakage()
    return plan


def assert_temporal_integrity(plan: ChronologicalValidationPlan) -> None:
    """Verify strict ordering, purges, expansion, and holdout isolation."""
    if not isinstance(plan, ChronologicalValidationPlan):
        raise TypeError("plan must be a ChronologicalValidationPlan")
    plan.policy.validate()
    if len(plan.folds) < plan.policy.min_development_folds:
        raise ValueError("plan contains too few development folds")
    if plan.holdout.status != "RESERVED_FINAL_EVALUATION":
        raise ValueError("terminal evaluation window must remain reserved")
    if plan.holdout.tuning_allowed:
        raise ValueError("holdout cannot permit tuning")
    if plan.holdout.window.sample_size < plan.policy.holdout_sessions:
        raise ValueError("holdout does not satisfy the policy minimum")
    if plan.frozen_holdout_boundary is not None:
        plan.frozen_holdout_boundary.validate()
        if (
            plan.holdout.window.start_date != plan.frozen_holdout_boundary.start_date
            or plan.holdout.window.end_date != plan.frozen_holdout_boundary.end_date
        ):
            raise ValueError("plan holdout does not match its frozen holdout boundary")
    if plan.holdout_boundary_purge.stop_position != plan.holdout.window.start_position:
        raise ValueError("holdout boundary purge must immediately precede holdout")
    if plan.holdout_boundary_purge.sample_size < plan.policy.forecast_horizon:
        raise ValueError("holdout boundary purge is shorter than forecast horizon")
    if plan.holdout.window.stop_position != plan.terminal_label_censor.start_position:
        raise ValueError("terminal censor must immediately follow holdout origins")
    if plan.terminal_label_censor.sample_size != plan.policy.forecast_horizon:
        raise ValueError("terminal censor must equal forecast horizon")
    if plan.terminal_label_censor.stop_position != plan.session_count:
        raise ValueError("terminal censor must end at the final supplied session")

    previous_train_stop = -1
    previous_validation_stop: int | None = None
    for fold in plan.folds:
        if fold.forecast_horizon != plan.policy.forecast_horizon:
            raise ValueError("fold forecast horizon differs from policy")
        if fold.train.start_position != 0:
            raise ValueError("every development training window must start at zero")
        if fold.train.stop_position <= previous_train_stop:
            raise ValueError("training windows must expand monotonically")
        if fold.train.stop_position != fold.train_validation_purge.start_position:
            raise ValueError("fold purge must immediately follow training")
        if fold.train_validation_purge.stop_position != fold.validation.start_position:
            raise ValueError("validation must immediately follow fold purge")
        if fold.train_validation_purge.sample_size < fold.forecast_horizon:
            raise ValueError("fold purge is shorter than forecast horizon")
        if fold.max_train_target_position >= fold.validation.start_position:
            raise ValueError("training targets overlap the validation block")
        if (
            previous_validation_stop is not None
            and fold.validation.start_position != previous_validation_stop
        ):
            raise ValueError("development validation blocks must be contiguous")
        previous_train_stop = fold.train.stop_position
        previous_validation_stop = fold.validation.stop_position

    final_validation = plan.folds[-1].validation
    if final_validation.stop_position != plan.holdout_boundary_purge.start_position:
        raise ValueError("development validation must end at the holdout purge")
    max_development_target = final_validation.stop_position - 1 + plan.policy.forecast_horizon
    if max_development_target >= plan.holdout.window.start_position:
        raise ValueError("development targets overlap the locked holdout")
    max_holdout_target = plan.holdout.window.stop_position - 1 + plan.policy.forecast_horizon
    if max_holdout_target >= plan.session_count:
        raise ValueError("holdout contains forecast origins without observable targets")


@dataclass(frozen=True, slots=True)
class ProportionInterval:
    """Two-sided Wilson score interval for a binomial proportion."""

    confidence: float
    low: float
    high: float

    def as_dict(self) -> dict[str, float]:
        """Return JSON-compatible interval metadata."""
        return asdict(self)


def wilson_score_interval(
    successes: int,
    trials: int,
    confidence: float = 0.95,
) -> ProportionInterval | None:
    """Return a Wilson interval, or ``None`` for an empty denominator."""
    if isinstance(successes, bool) or not isinstance(successes, int):
        raise TypeError("successes must be an integer")
    if isinstance(trials, bool) or not isinstance(trials, int):
        raise TypeError("trials must be an integer")
    if trials < 0 or successes < 0 or successes > trials:
        raise ValueError("successes and trials must satisfy 0 <= successes <= trials")
    if not 0.0 < confidence < 1.0:
        raise ValueError("confidence must be between zero and one")
    if trials == 0:
        return None
    z = NormalDist().inv_cdf(0.5 + confidence / 2.0)
    proportion = successes / trials
    z_squared = z * z
    denominator = 1.0 + z_squared / trials
    center = (proportion + z_squared / (2.0 * trials)) / denominator
    margin = (
        z
        * sqrt(proportion * (1.0 - proportion) / trials + z_squared / (4.0 * trials * trials))
        / denominator
    )
    return ProportionInterval(
        confidence=confidence,
        low=max(0.0, center - margin),
        high=min(1.0, center + margin),
    )


@dataclass(frozen=True, slots=True)
class BinaryHypothesisOutcome:
    """One eligible next-session outcome and an optional issued hypothesis."""

    actual: bool
    prediction: bool | None


@dataclass(frozen=True, slots=True)
class BinaryHypothesisPerformance:
    """Aggregate binary forecast performance with abstention-aware coverage."""

    eligible_count: int
    issued_count: int
    abstained_count: int
    actual_positive_count: int
    predicted_positive_count: int
    true_positive: int
    false_positive: int
    true_negative: int
    false_negative: int
    accuracy: float | None
    precision: float | None
    coverage: float
    base_rate: float
    precision_lift: float | None
    accuracy_interval: ProportionInterval | None
    precision_interval: ProportionInterval | None
    coverage_interval: ProportionInterval
    base_rate_interval: ProportionInterval

    def as_dict(self) -> dict[str, object]:
        """Return JSON-compatible counts, rates, and interval metadata."""
        payload = asdict(self)
        return payload


def _coerce_binary(value: bool | int, label: str) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, int) and value in (0, 1):
        return bool(value)
    raise ValueError(f"{label} values must be booleans or integer zero/one")


def summarize_binary_hypotheses(
    outcomes: Iterable[BinaryHypothesisOutcome],
    confidence: float = 0.95,
) -> BinaryHypothesisPerformance:
    """Aggregate binary outcomes; ``None`` predictions count as abstentions.

    Accuracy and precision are calculated only from issued hypotheses.  The
    base rate uses every eligible observation, so precision lift answers
    whether positive calls beat the unconditional positive outcome rate.
    """
    rows = tuple(outcomes)
    if not rows:
        raise ValueError("at least one binary hypothesis outcome is required")
    if not all(isinstance(row, BinaryHypothesisOutcome) for row in rows):
        raise TypeError("outcomes must contain BinaryHypothesisOutcome records")

    eligible_count = len(rows)
    issued = tuple(row for row in rows if row.prediction is not None)
    issued_count = len(issued)
    actual_positive_count = sum(row.actual for row in rows)
    predicted_positive = tuple(row for row in issued if row.prediction is True)
    predicted_positive_count = len(predicted_positive)
    true_positive = sum(row.actual for row in predicted_positive)
    false_positive = predicted_positive_count - true_positive
    true_negative = sum(not row.actual for row in issued if row.prediction is False)
    false_negative = sum(row.actual for row in issued if row.prediction is False)
    correct_count = true_positive + true_negative
    accuracy = correct_count / issued_count if issued_count else None
    precision = true_positive / predicted_positive_count if predicted_positive_count else None
    coverage = issued_count / eligible_count
    base_rate = actual_positive_count / eligible_count
    precision_lift = precision / base_rate if precision is not None and base_rate > 0.0 else None

    coverage_interval = wilson_score_interval(issued_count, eligible_count, confidence)
    base_rate_interval = wilson_score_interval(
        actual_positive_count,
        eligible_count,
        confidence,
    )
    if coverage_interval is None or base_rate_interval is None:
        raise RuntimeError("non-empty outcome set unexpectedly produced an empty interval")
    return BinaryHypothesisPerformance(
        eligible_count=eligible_count,
        issued_count=issued_count,
        abstained_count=eligible_count - issued_count,
        actual_positive_count=actual_positive_count,
        predicted_positive_count=predicted_positive_count,
        true_positive=true_positive,
        false_positive=false_positive,
        true_negative=true_negative,
        false_negative=false_negative,
        accuracy=accuracy,
        precision=precision,
        coverage=coverage,
        base_rate=base_rate,
        precision_lift=precision_lift,
        accuracy_interval=wilson_score_interval(correct_count, issued_count, confidence),
        precision_interval=wilson_score_interval(
            true_positive,
            predicted_positive_count,
            confidence,
        ),
        coverage_interval=coverage_interval,
        base_rate_interval=base_rate_interval,
    )


def aggregate_binary_hypothesis_performance(
    actual: Sequence[bool | int],
    predictions: Sequence[bool | int | None],
    confidence: float = 0.95,
) -> BinaryHypothesisPerformance:
    """Convenience adapter for parallel actual/prediction sequences."""
    if len(actual) != len(predictions):
        raise ValueError("actual and predictions must have equal lengths")
    outcomes: list[BinaryHypothesisOutcome] = []
    for position, (actual_value, prediction_value) in enumerate(
        zip(actual, predictions, strict=True)
    ):
        normalized_actual = _coerce_binary(actual_value, f"actual[{position}]")
        normalized_prediction = (
            None
            if prediction_value is None
            else _coerce_binary(prediction_value, f"predictions[{position}]")
        )
        outcomes.append(
            BinaryHypothesisOutcome(
                actual=normalized_actual,
                prediction=normalized_prediction,
            )
        )
    return summarize_binary_hypotheses(outcomes, confidence)
