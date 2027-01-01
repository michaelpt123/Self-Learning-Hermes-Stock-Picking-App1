"""Transparent next-XNYS-session research hypotheses for the MRIE MVP.

The module deliberately separates two questions:

* ``close(T+1) / close(T) - 1`` is the forecast label used to resolve whether
  a close-of-session hypothesis was directionally correct.
* ``close(T+1) / open(T+1) - 1`` is an implementable next-regular-session
  proxy, but it is evaluated only when explicit OHLC bars are supplied.

The close-to-close label is not described as a capturable return.  All signal
inputs are available at or before the close of T; forward values are created
only inside the historical-evaluation branch and never enter a live signal.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date, timedelta
from itertools import pairwise
from typing import Any, Final, cast

import numpy as np
import pandas as pd  # type: ignore[import-untyped]

from mrie.mvp.config import BENCHMARK, SECTOR_NAMES, SECTORS
from mrie.mvp.validation import (
    DEFAULT_VALIDATION_POLICY,
    ValidationPolicy,
    build_chronological_validation_plan,
)
from mrie.sources.calendar import XNYS_CALENDAR_VERSION_ID, xnys_sessions

NEXT_DAY_SCHEMA_VERSION: Final = "mrie.next_trading_day_hypothesis.v1"
_SCENARIOS: Final = ("BULLISH", "MIXED_OR_FLAT", "BEARISH")
_SIGNAL_COLUMNS: Final = (
    "rank",
    "relative_strength_5",
    "momentum_acceleration",
    "trend",
    "volume_confirmation",
    "score_change_5",
)
_REQUIRED_COLUMNS: Final = frozenset(
    {"date", "symbol", "adjusted_close", "benchmark_close", *_SIGNAL_COLUMNS}
)


@dataclass(frozen=True, slots=True)
class NextDayPolicy:
    """Frozen, human-readable rules for the deterministic baseline."""

    version: str = "mrie.next_day_policy.v1"
    directional_vote_threshold: int = 4
    top_rank_max: int = 3
    bottom_rank_min: int = 9
    minimum_calibration_observations: int = 30
    minimum_retrospective_hit_rate: float = 0.5
    minimum_retrospective_lift: float = 1.05
    outcome_epsilon_pct: float = 1e-9
    wilson_z: float = 1.96
    calendar_lookahead_days: int = 14

    def __post_init__(self) -> None:
        if not self.version.strip():
            raise ValueError("policy version must be non-empty")
        if not 1 <= self.directional_vote_threshold <= len(_SIGNAL_COLUMNS):
            raise ValueError("directional_vote_threshold is outside the available vote range")
        if not 1 <= self.top_rank_max < self.bottom_rank_min <= len(SECTORS):
            raise ValueError("rank thresholds are invalid")
        if self.minimum_calibration_observations < 1:
            raise ValueError("minimum_calibration_observations must be positive")
        if not 0.0 <= self.minimum_retrospective_hit_rate <= 1.0:
            raise ValueError("minimum_retrospective_hit_rate must be between zero and one")
        if self.minimum_retrospective_lift < 0.0:
            raise ValueError("minimum_retrospective_lift must be non-negative")
        if self.outcome_epsilon_pct < 0.0:
            raise ValueError("outcome_epsilon_pct must be non-negative")
        if self.wilson_z <= 0.0:
            raise ValueError("wilson_z must be positive")
        if self.calendar_lookahead_days < 7:
            raise ValueError("calendar_lookahead_days must span at least seven calendar days")


def _normalized_date(value: object, *, field: str) -> pd.Timestamp:
    try:
        timestamp = pd.Timestamp(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field} must be a valid date") from None
    if timestamp is pd.NaT:
        raise ValueError(f"{field} must be a valid date")
    if timestamp.tzinfo is not None:
        timestamp = timestamp.tz_convert("UTC").tz_localize(None)
    return timestamp.normalize()


def _prepare_features(
    features: pd.DataFrame,
    *,
    as_of: date | str | pd.Timestamp | None,
) -> tuple[pd.DataFrame, pd.Timestamp]:
    if not isinstance(features, pd.DataFrame):
        raise TypeError("features must be a pandas DataFrame")
    missing = sorted(_REQUIRED_COLUMNS.difference(features.columns))
    if missing:
        raise ValueError(f"features are missing required columns: {', '.join(missing)}")
    if features.empty:
        raise ValueError("features are empty")

    data = features.loc[
        :, ["date", "symbol", "adjusted_close", "benchmark_close", *_SIGNAL_COLUMNS]
    ].copy()
    try:
        parsed_dates = pd.to_datetime(data["date"], errors="raise", utc=True)
    except (TypeError, ValueError):
        raise ValueError("feature dates must be valid timestamps") from None
    data["date"] = parsed_dates.dt.tz_localize(None).dt.normalize()
    if data["symbol"].isna().any():
        raise ValueError("feature symbols must be non-empty strings")
    data["symbol"] = data["symbol"].astype(str).str.strip().str.upper()
    if (data["symbol"] == "").any():
        raise ValueError("feature symbols must be non-empty strings")
    unexpected = sorted(set(data["symbol"]).difference(SECTORS))
    if unexpected:
        raise ValueError(f"features contain unexpected symbols: {', '.join(unexpected)}")
    if data.duplicated(["date", "symbol"]).any():
        raise ValueError("features contain duplicate date/symbol rows")

    for column in ("adjusted_close", "benchmark_close", *_SIGNAL_COLUMNS):
        try:
            data[column] = pd.to_numeric(data[column], errors="raise").astype(float)
        except (TypeError, ValueError):
            raise ValueError(f"feature column {column} must be numeric") from None
        finite_values = data[column].dropna().to_numpy(dtype=float)
        if not np.isfinite(finite_values).all():
            raise ValueError(f"feature column {column} must contain only finite values or nulls")
    if (data["adjusted_close"].dropna() <= 0.0).any():
        raise ValueError("adjusted_close must be positive")
    if (data["benchmark_close"].dropna() <= 0.0).any():
        raise ValueError("benchmark_close must be positive")

    requested_as_of = (
        data["date"].max() if as_of is None else _normalized_date(as_of, field="as_of")
    )
    data = data.loc[data["date"] <= requested_as_of].copy()
    if data.empty or not (data["date"] == requested_as_of).any():
        raise ValueError("as_of must be an exact feature date")
    current_symbols = set(data.loc[data["date"] == requested_as_of, "symbol"])
    if current_symbols != set(SECTORS):
        missing_current = sorted(set(SECTORS).difference(current_symbols))
        raise ValueError(
            "as_of feature cross-section is incomplete"
            + (f": {', '.join(missing_current)}" if missing_current else "")
        )
    counts = data.groupby("date", sort=False)["symbol"].nunique()
    if not (counts == len(SECTORS)).all():
        raise ValueError("every retained feature date must contain the complete sector universe")
    return data.sort_values(["symbol", "date"], kind="mergesort").reset_index(
        drop=True
    ), requested_as_of


def _vote_details(row: pd.Series, policy: NextDayPolicy) -> tuple[int, list[dict[str, object]]]:
    details: list[dict[str, object]] = []
    rank = float(row["rank"])
    rank_vote = 1 if rank <= policy.top_rank_max else -1 if rank >= policy.bottom_rank_min else 0
    rank_text = (
        "top-three leadership vote"
        if rank_vote > 0
        else "bottom-three weakness vote"
        if rank_vote < 0
        else "middle-rank non-directional vote"
    )
    details.append(
        {
            "factor": "rank",
            "value": int(rank),
            "vote": rank_vote,
            "interpretation": rank_text,
        }
    )
    for factor in _SIGNAL_COLUMNS[1:]:
        value = float(row[factor])
        vote = 1 if value > 0.0 else -1 if value < 0.0 else 0
        details.append(
            {
                "factor": factor,
                "value": round(value, 6),
                "vote": vote,
                "interpretation": (
                    "positive trailing evidence"
                    if vote > 0
                    else "negative trailing evidence"
                    if vote < 0
                    else "no directional vote"
                ),
            }
        )
    total_vote = rank_vote
    for item in details[1:]:
        total_vote += cast(int, item["vote"])
    return total_vote, details


def _scenario_from_votes(votes: int, policy: NextDayPolicy) -> str:
    if votes >= policy.directional_vote_threshold:
        return "BULLISH"
    if votes <= -policy.directional_vote_threshold:
        return "BEARISH"
    return "MIXED_OR_FLAT"


def _outcome_scenario(
    absolute_return_pct: float,
    relative_return_pct: float,
    *,
    epsilon_pct: float,
) -> str:
    if absolute_return_pct > epsilon_pct and relative_return_pct > epsilon_pct:
        return "BULLISH"
    if absolute_return_pct < -epsilon_pct and relative_return_pct < -epsilon_pct:
        return "BEARISH"
    return "MIXED_OR_FLAT"


def _attach_close_to_close_labels(data: pd.DataFrame, policy: NextDayPolicy) -> pd.DataFrame:
    labeled = data.copy()
    groups = labeled.groupby("symbol", sort=False)
    labeled["outcome_date"] = groups["date"].shift(-1)
    observed_dates = tuple(sorted(pd.Timestamp(item) for item in labeled["date"].unique()))
    calendar_sessions = xnys_sessions(observed_dates[0].date(), observed_dates[-1].date())
    calendar_dates = tuple(pd.Timestamp(session.session_date) for session in calendar_sessions)
    early_close_dates = {
        pd.Timestamp(session.session_date)
        for session in calendar_sessions
        if session.is_early_close
    }
    non_sessions = sorted(set(observed_dates).difference(calendar_dates))
    if non_sessions:
        invalid = ", ".join(item.date().isoformat() for item in non_sessions)
        raise ValueError(f"feature dates contain non-XNYS sessions: {invalid}")
    expected_next = dict(pairwise(calendar_dates))
    expected_outcome_date = labeled["date"].map(expected_next)
    labeled["t1_is_immediate_next_xnys"] = (
        labeled["outcome_date"].notna()
        & expected_outcome_date.notna()
        & labeled["outcome_date"].eq(expected_outcome_date)
    )
    labeled["t1_target_is_early_close"] = labeled["outcome_date"].isin(early_close_dates)
    next_close = groups["adjusted_close"].shift(-1)
    next_benchmark = groups["benchmark_close"].shift(-1)
    labeled["t1_close_to_close_return_pct"] = (next_close / labeled["adjusted_close"] - 1.0) * 100.0
    labeled["t1_close_to_close_relative_pct"] = (
        (next_close / labeled["adjusted_close"]) / (next_benchmark / labeled["benchmark_close"])
        - 1.0
    ) * 100.0
    nonconsecutive = ~labeled["t1_is_immediate_next_xnys"]
    labeled.loc[
        nonconsecutive,
        ["t1_close_to_close_return_pct", "t1_close_to_close_relative_pct"],
    ] = np.nan
    valid = (
        labeled[["t1_close_to_close_return_pct", "t1_close_to_close_relative_pct"]]
        .notna()
        .all(axis=1)
    )
    labeled["close_to_close_outcome"] = pd.Series(pd.NA, index=labeled.index, dtype="string")
    for index in labeled.index[valid]:
        labeled.at[index, "close_to_close_outcome"] = _outcome_scenario(
            float(labeled.at[index, "t1_close_to_close_return_pct"]),
            float(labeled.at[index, "t1_close_to_close_relative_pct"]),
            epsilon_pct=policy.outcome_epsilon_pct,
        )
    return labeled


def _attach_open_to_close_labels(
    data: pd.DataFrame,
    market_frame: pd.DataFrame | None,
    policy: NextDayPolicy,
) -> tuple[pd.DataFrame, dict[str, object]]:
    labeled = data.copy()
    labeled["t1_open_to_close_return_pct"] = np.nan
    labeled["t1_open_to_close_relative_pct"] = np.nan
    labeled["open_to_close_outcome"] = pd.Series(pd.NA, index=labeled.index, dtype="string")
    required = {"date", "symbol", "adjusted_open", "adjusted_close"}
    if market_frame is None:
        return labeled, {
            "status": "NOT_AVAILABLE",
            "reason": "No OHLC frame was supplied.",
            "eligible_historical_observations": 0,
        }
    if not isinstance(market_frame, pd.DataFrame):
        raise TypeError("market_frame must be a pandas DataFrame when supplied")
    missing = sorted(required.difference(market_frame.columns))
    if missing:
        return labeled, {
            "status": "NOT_AVAILABLE",
            "reason": f"OHLC frame is missing: {', '.join(missing)}.",
            "eligible_historical_observations": 0,
        }

    bars = market_frame.loc[:, ["date", "symbol", "adjusted_open", "adjusted_close"]].copy()
    try:
        bars["date"] = (
            pd.to_datetime(bars["date"], errors="raise", utc=True)
            .dt.tz_localize(None)
            .dt.normalize()
        )
        bars["adjusted_open"] = pd.to_numeric(bars["adjusted_open"], errors="raise").astype(float)
        bars["adjusted_close"] = pd.to_numeric(bars["adjusted_close"], errors="raise").astype(float)
    except (TypeError, ValueError):
        raise ValueError("OHLC dates and values must be valid") from None
    bars["symbol"] = bars["symbol"].astype(str).str.strip().str.upper()
    if bars.duplicated(["date", "symbol"]).any():
        raise ValueError("OHLC frame contains duplicate date/symbol rows")
    values = bars[["adjusted_open", "adjusted_close"]].to_numpy(dtype=float)
    if not np.isfinite(values).all() or (values <= 0.0).any():
        raise ValueError("OHLC adjusted_open and adjusted_close must be finite and positive")

    sector_bars = bars.loc[bars["symbol"].isin(SECTORS)].rename(
        columns={
            "date": "outcome_date",
            "adjusted_open": "t1_open",
            "adjusted_close": "t1_close",
        }
    )
    benchmark_bars = bars.loc[
        bars["symbol"] == BENCHMARK,
        ["date", "adjusted_open", "adjusted_close"],
    ].rename(
        columns={
            "date": "outcome_date",
            "adjusted_open": "t1_benchmark_open",
            "adjusted_close": "t1_benchmark_close",
        }
    )
    labeled = labeled.merge(
        sector_bars.loc[:, ["outcome_date", "symbol", "t1_open", "t1_close"]],
        on=["outcome_date", "symbol"],
        how="left",
        validate="many_to_one",
    ).merge(benchmark_bars, on="outcome_date", how="left", validate="many_to_one")
    complete = (
        labeled[["t1_open", "t1_close", "t1_benchmark_open", "t1_benchmark_close"]]
        .notna()
        .all(axis=1)
    )
    complete &= labeled["t1_is_immediate_next_xnys"].astype(bool)
    sector_factor = labeled.loc[complete, "t1_close"] / labeled.loc[complete, "t1_open"]
    benchmark_factor = (
        labeled.loc[complete, "t1_benchmark_close"] / labeled.loc[complete, "t1_benchmark_open"]
    )
    labeled.loc[complete, "t1_open_to_close_return_pct"] = (sector_factor - 1.0) * 100.0
    labeled.loc[complete, "t1_open_to_close_relative_pct"] = (
        sector_factor / benchmark_factor - 1.0
    ) * 100.0
    for index in labeled.index[complete]:
        labeled.at[index, "open_to_close_outcome"] = _outcome_scenario(
            float(labeled.at[index, "t1_open_to_close_return_pct"]),
            float(labeled.at[index, "t1_open_to_close_relative_pct"]),
            epsilon_pct=policy.outcome_epsilon_pct,
        )
    eligible = int(labeled["open_to_close_outcome"].notna().sum())
    return labeled, {
        "status": "AVAILABLE" if eligible else "NOT_AVAILABLE",
        "reason": (
            "Explicit adjusted regular-session open and close bars were supplied."
            if eligible
            else "No complete sector and SPY next-session OHLC pairs were available."
        ),
        "eligible_historical_observations": eligible,
    }


def _wilson(successes: int, denominator: int, z: float) -> tuple[float, float] | None:
    if denominator == 0:
        return None
    proportion = successes / denominator
    z_squared = z * z
    scale = 1.0 + z_squared / denominator
    center = (proportion + z_squared / (2.0 * denominator)) / scale
    radius = (
        z
        * np.sqrt(
            proportion * (1.0 - proportion) / denominator
            + z_squared / (4.0 * denominator * denominator)
        )
        / scale
    )
    return max(0.0, float(center - radius)), min(1.0, float(center + radius))


def _calibration(
    history: pd.DataFrame,
    *,
    signal_scenario: str,
    outcome_column: str,
    policy: NextDayPolicy,
    symbol: str | None = None,
) -> dict[str, object]:
    eligible = history.loc[history[outcome_column].notna()]
    if symbol is not None:
        eligible = eligible.loc[eligible["symbol"] == symbol]
    cohort = eligible.loc[eligible["signal_scenario"] == signal_scenario]
    successes = int((cohort[outcome_column] == signal_scenario).sum())
    denominator = len(cohort)
    base_successes = int((eligible[outcome_column] == signal_scenario).sum())
    base_denominator = len(eligible)
    hit_rate = successes / denominator if denominator else None
    base_rate = base_successes / base_denominator if base_denominator else None
    lift = (
        hit_rate / base_rate
        if hit_rate is not None and base_rate is not None and base_rate != 0.0
        else None
    )
    interval = _wilson(successes, denominator, policy.wilson_z)
    return {
        "raw_successes": successes,
        "raw_denominator": denominator,
        "empirical_hit_rate_pct": None if hit_rate is None else round(hit_rate * 100.0, 4),
        "naive_descriptive_wilson_95_pct": (
            None
            if interval is None
            else {"lower": round(interval[0] * 100.0, 4), "upper": round(interval[1] * 100.0, 4)}
        ),
        "unconditional_successes": base_successes,
        "unconditional_denominator": base_denominator,
        "unconditional_rate_pct": None if base_rate is None else round(base_rate * 100.0, 4),
        "lift_vs_unconditional": None if lift is None else round(lift, 6),
        "unit": "sector-session",
    }


def _confidence(
    calibration: dict[str, object],
    *,
    policy: NextDayPolicy,
    implementable_evidence_available: bool,
) -> dict[str, object]:
    denominator = cast(int, calibration["raw_denominator"])
    hit_rate = cast(float | None, calibration["empirical_hit_rate_pct"])
    lift = cast(float | None, calibration["lift_vs_unconditional"])
    if denominator < policy.minimum_calibration_observations:
        label = "WEAK"
        reason = "The matching historical cohort is below the declared minimum denominator."
    elif hit_rate is None or hit_rate <= policy.minimum_retrospective_hit_rate * 100.0:
        label = "WEAK"
        reason = "The matching cohort does not exceed the declared 50% directional hit-rate gate."
    elif lift is None or lift <= policy.minimum_retrospective_lift:
        label = "WEAK"
        reason = "The matching cohort does not beat the unconditional historical rate."
    else:
        label = "UNVALIDATED"
        reason = (
            "Retrospective calibration is positive, but it is not validation and no untouched "
            "holdout is supplied here."
        )
    if not implementable_evidence_available:
        reason += " Only the non-capturable close-to-close forecast label is available."
    return {
        "label": label,
        "retrospective_hit_rate_pct": hit_rate,
        "raw_successes": cast(int, calibration["raw_successes"]),
        "raw_denominator": denominator,
        "reason": reason,
        "holdout_status": "NOT_PROVIDED",
        "calibration_basis": (
            "NEXT_SESSION_OPEN_TO_CLOSE_PROXY"
            if implementable_evidence_available
            else "CLOSE_TO_CLOSE_FORECAST_LABEL_ONLY"
        ),
    }


def _passes_research_gate(calibration: dict[str, object], policy: NextDayPolicy) -> bool:
    denominator = cast(int, calibration["raw_denominator"])
    hit_rate = cast(float | None, calibration["empirical_hit_rate_pct"])
    lift = cast(float | None, calibration["lift_vs_unconditional"])
    return (
        denominator >= policy.minimum_calibration_observations
        and hit_rate is not None
        and hit_rate > policy.minimum_retrospective_hit_rate * 100.0
        and lift is not None
        and lift > policy.minimum_retrospective_lift
    )


def _selected_outcome_summary(
    selections: list[dict[str, object]],
    training: pd.DataFrame,
    *,
    outcome_column: str,
    policy: NextDayPolicy,
) -> dict[str, object]:
    available = [item for item in selections if isinstance(item.get(outcome_column), str)]
    successes = sum(item[outcome_column] == item["scenario"] for item in available)
    denominator = len(available)
    expected_successes = 0.0
    baseline_supported = 0
    breakdown: list[dict[str, object]] = []
    grouped: dict[tuple[str, str], list[dict[str, object]]] = {}
    for item in available:
        key = (cast(str, item["symbol"]), cast(str, item["scenario"]))
        grouped.setdefault(key, []).append(item)
    for (symbol, scenario), items in sorted(grouped.items()):
        calibration = _calibration(
            training,
            signal_scenario=scenario,
            outcome_column=outcome_column,
            policy=policy,
            symbol=symbol,
        )
        baseline_rate_pct = cast(float | None, calibration["unconditional_rate_pct"])
        selected_count = len(items)
        selected_successes = sum(item[outcome_column] == scenario for item in items)
        if baseline_rate_pct is not None:
            expected_successes += selected_count * baseline_rate_pct / 100.0
            baseline_supported += selected_count
        breakdown.append(
            {
                "symbol": symbol,
                "scenario": scenario,
                "selected_days": selected_count,
                "successes": selected_successes,
                "hit_rate_pct": round(selected_successes / selected_count * 100.0, 4),
                "training_baseline_successes": calibration["unconditional_successes"],
                "training_baseline_denominator": calibration["unconditional_denominator"],
                "training_baseline_rate_pct": baseline_rate_pct,
            }
        )
    hit_rate = successes / denominator if denominator else None
    baseline_rate = expected_successes / baseline_supported if baseline_supported else None
    lift = (
        hit_rate / baseline_rate
        if hit_rate is not None and baseline_rate is not None and baseline_rate > 0.0
        else None
    )
    return {
        "status": "AVAILABLE" if denominator else "NOT_AVAILABLE",
        "selected_days": len(selections),
        "outcomes_available": denominator,
        "successes": successes,
        "hit_rate_pct": None if hit_rate is None else round(hit_rate * 100.0, 4),
        "training_symbol_specific_baseline_supported_days": baseline_supported,
        "training_symbol_specific_baseline_expected_successes": round(expected_successes, 6),
        "training_symbol_specific_baseline_rate_pct": (
            None if baseline_rate is None else round(baseline_rate * 100.0, 4)
        ),
        "lift_vs_training_symbol_specific_baseline": (None if lift is None else round(lift, 6)),
        "symbol_specific_breakdown": breakdown,
        "unit": "one selected daily headline",
        "interpretation": "Descriptive retrospective research only; not probability or validation.",
    }


def _research_window_metrics(
    labeled: pd.DataFrame,
    *,
    training_dates: tuple[pd.Timestamp, ...],
    evaluation_dates: tuple[pd.Timestamp, ...],
    policy: NextDayPolicy,
) -> dict[str, object]:
    training = labeled.loc[
        labeled["date"].isin(training_dates) & labeled["signal_scenario"].notna()
    ]
    evaluation = labeled.loc[labeled["date"].isin(evaluation_dates)]
    calibrations: dict[tuple[str, str, str], dict[str, object]] = {}
    selections: list[dict[str, object]] = []
    no_directional_days = 0
    evidence_gate_abstentions = 0
    early_close_abstentions = 0
    for _, daily in evaluation.groupby("date", sort=True):
        candidates = daily.loc[daily["signal_scenario"].isin(("BULLISH", "BEARISH"))]
        if candidates.empty:
            no_directional_days += 1
            continue
        if bool(candidates["t1_target_is_early_close"].any()):
            early_close_abstentions += 1
            continue
        passed: list[pd.Series] = []
        for _, row in candidates.iterrows():
            symbol = str(row["symbol"])
            scenario = str(row["signal_scenario"])
            close_key = ("close_to_close_outcome", symbol, scenario)
            open_key = ("open_to_close_outcome", symbol, scenario)
            if close_key not in calibrations:
                calibrations[close_key] = _calibration(
                    training,
                    signal_scenario=scenario,
                    outcome_column="close_to_close_outcome",
                    policy=policy,
                    symbol=symbol,
                )
            if open_key not in calibrations:
                calibrations[open_key] = _calibration(
                    training,
                    signal_scenario=scenario,
                    outcome_column="open_to_close_outcome",
                    policy=policy,
                    symbol=symbol,
                )
            open_calibration = calibrations[open_key]
            calibration_basis = (
                open_calibration
                if cast(int, open_calibration["raw_denominator"]) > 0
                else calibrations[close_key]
            )
            if _passes_research_gate(calibration_basis, policy):
                passed.append(row)
        if not passed:
            evidence_gate_abstentions += 1
            continue
        chosen = sorted(
            passed,
            key=lambda row: (-abs(int(row["signal_votes"])), str(row["symbol"])),
        )[0]
        selections.append(
            {
                "origin_date": pd.Timestamp(chosen["date"]).date().isoformat(),
                "target_date": (
                    None
                    if pd.isna(chosen["outcome_date"])
                    else pd.Timestamp(chosen["outcome_date"]).date().isoformat()
                ),
                "symbol": str(chosen["symbol"]),
                "scenario": str(chosen["signal_scenario"]),
                "close_to_close_outcome": (
                    None
                    if pd.isna(chosen["close_to_close_outcome"])
                    else str(chosen["close_to_close_outcome"])
                ),
                "open_to_close_outcome": (
                    None
                    if pd.isna(chosen["open_to_close_outcome"])
                    else str(chosen["open_to_close_outcome"])
                ),
            }
        )
    return {
        "evaluation_session_count": len(evaluation_dates),
        "selected_headline_days": len(selections),
        "abstention_days": len(evaluation_dates) - len(selections),
        "no_directional_candidate_days": no_directional_days,
        "evidence_gate_abstention_days": evidence_gate_abstentions,
        "early_close_abstention_days": early_close_abstentions,
        "forecast_close_to_close": _selected_outcome_summary(
            selections,
            training,
            outcome_column="close_to_close_outcome",
            policy=policy,
        ),
        "implementable_open_to_close_proxy": _selected_outcome_summary(
            selections,
            training,
            outcome_column="open_to_close_outcome",
            policy=policy,
        ),
    }


def _chronological_research(
    labeled: pd.DataFrame,
    *,
    next_day_policy: NextDayPolicy,
    validation_policy: ValidationPolicy,
) -> dict[str, object]:
    if validation_policy.forecast_horizon != 1:
        raise ValueError("next-day chronological research requires a one-session forecast horizon")
    session_dates = tuple(sorted(pd.Timestamp(item) for item in labeled["date"].unique()))
    try:
        plan = build_chronological_validation_plan(session_dates, validation_policy)
    except ValueError as exc:
        if "insufficient" not in str(exc).lower():
            raise
        return {
            "status": "INSUFFICIENT_HISTORY",
            "epistemic_label": "RETROSPECTIVE_RESEARCH_ONLY",
            "reason": str(exc),
            "validation_policy": asdict(validation_policy),
            "session_count": len(session_dates),
            "used_to_alter_live_confidence": False,
        }

    folds: list[dict[str, object]] = []
    for fold in plan.folds:
        training_dates = session_dates[fold.train.start_position : fold.train.stop_position]
        evaluation_dates = session_dates[
            fold.validation.start_position : fold.validation.stop_position
        ]
        folds.append(
            {
                "fold_id": fold.fold_id,
                "epistemic_label": "RETROSPECTIVE_RESEARCH_ONLY",
                "train": fold.train.as_dict(),
                "one_session_purge": fold.train_validation_purge.as_dict(),
                "evaluation": fold.validation.as_dict(),
                "metrics": _research_window_metrics(
                    labeled,
                    training_dates=training_dates,
                    evaluation_dates=evaluation_dates,
                    policy=next_day_policy,
                ),
            }
        )
    terminal_training_dates = session_dates[
        plan.development.start_position : plan.development.stop_position
    ]
    terminal_dates = session_dates[
        plan.holdout.window.start_position : plan.holdout.window.stop_position
    ]
    plan_payload = plan.as_dict()
    plan_holdout = cast(dict[str, object], plan_payload["holdout"])
    plan_holdout["status"] = "TERMINAL_WINDOW_EXPOSED_NOT_UNTOUCHED"
    plan_holdout["purpose"] = "RETROSPECTIVE_TERMINAL_DESCRIPTION_ONLY"
    plan_holdout_window = cast(dict[str, object], plan_holdout["window"])
    plan_holdout_window["role"] = "terminal_exposed_window"
    terminal_window_payload = plan.holdout.window.as_dict()
    terminal_window_payload["role"] = "terminal_exposed_window"
    return {
        "status": "EXECUTED",
        "epistemic_label": "RETROSPECTIVE_RESEARCH_ONLY",
        "used_to_alter_live_confidence": False,
        "warning": (
            "These windows were executed after outcomes were available. They are descriptive "
            "research, not validation, probability calibration, or evidence of a tradable edge."
        ),
        "plan": plan_payload,
        "development_folds": folds,
        "terminal_window": {
            "epistemic_label": "TERMINAL_WINDOW_EXPOSED_NOT_UNTOUCHED",
            "window": terminal_window_payload,
            "one_session_boundary_purge": plan.holdout_boundary_purge.as_dict(),
            "metrics": _research_window_metrics(
                labeled,
                training_dates=terminal_training_dates,
                evaluation_dates=terminal_dates,
                policy=next_day_policy,
            ),
        },
    }


def _invalidation(
    scenario: str,
    *,
    close_value: float,
    relative_ratio: float,
) -> list[str]:
    if scenario == "BULLISH":
        return [
            f"At the target close, {scenario.lower()} is invalid if adjusted close is <= {close_value:.6f}.",
            "It is also invalid if the sector's close-to-close return does not exceed SPY's.",
            f"Equivalent relative-ratio boundary at T is {relative_ratio:.8f}.",
        ]
    if scenario == "BEARISH":
        return [
            f"At the target close, {scenario.lower()} is invalid if adjusted close is >= {close_value:.6f}.",
            "It is also invalid if the sector's close-to-close return is not below SPY's.",
            f"Equivalent relative-ratio boundary at T is {relative_ratio:.8f}.",
        ]
    return [
        "MIXED_OR_FLAT is invalid if absolute and relative close-to-close returns both resolve positive or both resolve negative.",
        "Any opening-gap or intraday claim remains outside this close-only hypothesis unless explicit OHLC evidence is supplied.",
    ]


def _next_session(as_of: pd.Timestamp, policy: NextDayPolicy) -> dict[str, object]:
    as_of_date = as_of.date()
    sessions = xnys_sessions(
        as_of_date + timedelta(days=1),
        as_of_date + timedelta(days=policy.calendar_lookahead_days),
    )
    if not sessions:
        raise ValueError("the next XNYS session could not be resolved")
    session = sessions[0]
    return {
        "session_date": session.session_date.isoformat(),
        "open_utc": session.open_time.isoformat(),
        "close_utc": session.close_time.isoformat(),
        "is_early_close": session.is_early_close,
        "comparability_warning": (
            "Early-close session: reduced session hours may make historical full-session "
            "calibration less comparable."
            if session.is_early_close
            else None
        ),
        "early_close_specific_validation": (
            "NOT_AVAILABLE" if session.is_early_close else "NOT_APPLICABLE"
        ),
        "calendar_version": session.calendar_version_id,
    }


def build_next_day_hypotheses(
    features: pd.DataFrame,
    *,
    market_frame: pd.DataFrame | None = None,
    policy: NextDayPolicy | None = None,
    validation_policy: ValidationPolicy | None = None,
    as_of: date | str | pd.Timestamp | None = None,
) -> dict[str, Any]:
    """Return JSON-safe, close-T research hypotheses for the next XNYS session.

    ``features`` should be the output of :func:`mrie.mvp.analysis.compute_features`.
    Forward-label columns, if present, are ignored.  ``market_frame`` is
    optional and is used only when it contains explicit ``adjusted_open`` and
    ``adjusted_close`` fields for the sector ETFs and SPY.
    """
    active_policy = NextDayPolicy() if policy is None else policy
    if not isinstance(active_policy, NextDayPolicy):
        raise TypeError("policy must be a NextDayPolicy")
    active_validation_policy = (
        DEFAULT_VALIDATION_POLICY if validation_policy is None else validation_policy
    )
    if not isinstance(active_validation_policy, ValidationPolicy):
        raise TypeError("validation_policy must be a ValidationPolicy")
    data, resolved_as_of = _prepare_features(features, as_of=as_of)
    signal_ready = data.loc[:, list(_SIGNAL_COLUMNS)].notna().all(axis=1)
    data["signal_votes"] = pd.Series(pd.NA, index=data.index, dtype="Int64")
    data["signal_scenario"] = pd.Series(pd.NA, index=data.index, dtype="string")
    for index in data.index[signal_ready]:
        votes, _details = _vote_details(data.loc[index], active_policy)
        data.at[index, "signal_votes"] = votes
        data.at[index, "signal_scenario"] = _scenario_from_votes(votes, active_policy)

    labeled = _attach_close_to_close_labels(data, active_policy)
    labeled, ohlc_status = _attach_open_to_close_labels(labeled, market_frame, active_policy)
    history = labeled.loc[
        (labeled["date"] < resolved_as_of) & labeled["signal_scenario"].notna()
    ].copy()
    current = labeled.loc[labeled["date"] == resolved_as_of].sort_values(
        ["rank", "symbol"], kind="mergesort"
    )
    next_session = _next_session(resolved_as_of, active_policy)
    target_is_early_close = cast(bool, next_session["is_early_close"])

    live: list[dict[str, object]] = []
    for _, row in current.iterrows():
        symbol = str(row["symbol"])
        if pd.isna(row["signal_scenario"]):
            live.append(
                {
                    "symbol": symbol,
                    "sector": SECTOR_NAMES[symbol],
                    "status": "NO_CLEAR_SETUP",
                    "scenario": "MIXED_OR_FLAT",
                    "reason": "One or more trailing signal inputs are unavailable.",
                    "evidence": [],
                    "confidence": {
                        "label": "WEAK",
                        "retrospective_hit_rate_pct": None,
                        "raw_successes": 0,
                        "raw_denominator": 0,
                        "reason": "The current signal is incomplete.",
                        "holdout_status": "NOT_PROVIDED",
                        "calibration_basis": "NONE",
                    },
                    "invalidation_conditions": _invalidation(
                        "MIXED_OR_FLAT",
                        close_value=float(row["adjusted_close"]),
                        relative_ratio=float(row["adjusted_close"] / row["benchmark_close"]),
                    ),
                }
            )
            continue

        votes, evidence = _vote_details(row, active_policy)
        scenario = str(row["signal_scenario"])
        close_calibration = _calibration(
            history,
            signal_scenario=scenario,
            outcome_column="close_to_close_outcome",
            policy=active_policy,
        )
        symbol_close_calibration = _calibration(
            history,
            signal_scenario=scenario,
            outcome_column="close_to_close_outcome",
            policy=active_policy,
            symbol=symbol,
        )
        open_calibration = _calibration(
            history,
            signal_scenario=scenario,
            outcome_column="open_to_close_outcome",
            policy=active_policy,
        )
        symbol_open_calibration = _calibration(
            history,
            signal_scenario=scenario,
            outcome_column="open_to_close_outcome",
            policy=active_policy,
            symbol=symbol,
        )
        open_available = cast(int, symbol_open_calibration["raw_denominator"]) > 0
        calibration_basis = symbol_open_calibration if open_available else symbol_close_calibration
        confidence = _confidence(
            calibration_basis,
            policy=active_policy,
            implementable_evidence_available=open_available,
        )
        directional = scenario in {"BULLISH", "BEARISH"}
        setup_passes = (
            directional
            and not target_is_early_close
            and _passes_research_gate(calibration_basis, active_policy)
        )
        live_status = (
            "EXPLORATORY_EARLY_CLOSE"
            if directional and target_is_early_close
            else "WORKING_HYPOTHESIS"
            if setup_passes
            else "EXPLORATORY_LEAN"
            if directional
            else "NO_CLEAR_SETUP"
        )
        live.append(
            {
                "symbol": symbol,
                "sector": SECTOR_NAMES[symbol],
                "status": live_status,
                "scenario": scenario,
                "signal_votes": votes,
                "signal_vote_threshold": active_policy.directional_vote_threshold,
                "reference_adjusted_close": round(float(row["adjusted_close"]), 6),
                "reference_relative_ratio_vs_spy": round(
                    float(row["adjusted_close"] / row["benchmark_close"]), 8
                ),
                "evidence": evidence,
                "confidence": confidence,
                "target_session_override": (
                    "Ordinary full-session calibration cannot promote an early-close target; "
                    "no early-close-specific validated cohort is available."
                    if target_is_early_close and directional
                    else None
                ),
                "historical_calibration_reference": {
                    "close_to_close_pooled": close_calibration,
                    "close_to_close_symbol_only": symbol_close_calibration,
                    "open_to_close_pooled": open_calibration,
                    "open_to_close_symbol_only": symbol_open_calibration,
                },
                "invalidation_conditions": _invalidation(
                    scenario,
                    close_value=float(row["adjusted_close"]),
                    relative_ratio=float(row["adjusted_close"] / row["benchmark_close"]),
                ),
            }
        )

    working = [item for item in live if item["status"] == "WORKING_HYPOTHESIS"]
    working.sort(
        key=lambda item: (
            -abs(cast(int, item.get("signal_votes", 0))),
            str(item["symbol"]),
        )
    )
    if working:
        first = working[0]
        headline: dict[str, object] = {
            "status": "WORKING_HYPOTHESIS",
            "scenario": first["scenario"],
            "target_symbol": first["symbol"],
            "target_sector": first["sector"],
            "confidence": first["confidence"],
        }
    else:
        headline = {
            "status": "NO_CLEAR_SETUP",
            "scenario": "MIXED_OR_FLAT",
            "target_symbol": None,
            "target_sector": None,
            "confidence": {
                "label": "WEAK",
                "retrospective_hit_rate_pct": None,
                "raw_successes": 0,
                "raw_denominator": 0,
                "reason": "No directional sector passed the deterministic evidence gate.",
                "holdout_status": "NOT_PROVIDED",
                "calibration_basis": "NONE",
            },
        }

    historical_by_scenario = {
        scenario: {
            "close_to_close": _calibration(
                history,
                signal_scenario=scenario,
                outcome_column="close_to_close_outcome",
                policy=active_policy,
            ),
            "open_to_close": _calibration(
                history,
                signal_scenario=scenario,
                outcome_column="open_to_close_outcome",
                policy=active_policy,
            ),
        }
        for scenario in _SCENARIOS
    }
    chronological_research = _chronological_research(
        labeled,
        next_day_policy=active_policy,
        validation_policy=active_validation_policy,
    )
    return {
        "schema_version": NEXT_DAY_SCHEMA_VERSION,
        "policy": asdict(active_policy),
        "as_of_date": resolved_as_of.date().isoformat(),
        "information_cutoff": f"Official close of XNYS session {resolved_as_of.date().isoformat()}",
        "target_session": next_session,
        "claim_boundary": {
            "product": "Research hypotheses only; not predictions, recommendations, or orders.",
            "forecast_label": "close(T+1) / close(T) - 1, plus the relative-to-SPY version.",
            "execution_boundary": (
                "A close-T signal cannot capture close(T)-to-open(T+1). The implementable proxy "
                "is adjusted_close(T+1) / adjusted_open(T+1) - 1 and is evaluated only with "
                "explicit adjusted OHLC bars."
            ),
            "after_hours_boundary": (
                "Daily bars do not identify after-hours activity or institutional actors."
            ),
            "materiality_and_cost_boundary": (
                "Directional labels use a near-zero sign epsilon and do not establish a material "
                "or tradable edge after spreads, slippage, taxes, or other costs. These are paper "
                "hypotheses only."
            ),
            "freshness_boundary": (
                "The caller must establish that as_of_date is the latest completed XNYS session; "
                "this pure analysis function does not compare the snapshot with wall-clock time."
            ),
        },
        "outcome_definition": {
            "BULLISH": "Both next-session absolute and relative-to-SPY return are positive.",
            "BEARISH": "Both next-session absolute and relative-to-SPY return are negative.",
            "MIXED_OR_FLAT": "The absolute and relative signs do not agree directionally.",
            "return_unit": "percent",
            "directional_epsilon_pct": active_policy.outcome_epsilon_pct,
        },
        "data_scope": {
            "signal_fields": ["adjusted_close", "benchmark_close", *_SIGNAL_COLUMNS],
            "ohlc": ohlc_status,
            "calendar": XNYS_CALENDAR_VERSION_ID,
        },
        "historical_evaluation": {
            "status": "RETROSPECTIVE_ONLY_NO_UNTOUCHED_HOLDOUT",
            "methodology": (
                "Same-rule retrospective description only. Chronological research windows use "
                "validation.py boundaries but remain exposed retrospective evidence, not "
                "walk-forward validation or an untouched holdout."
            ),
            "future_prospective_scoring_unit": (
                "One selected daily headline or explicit abstention per as-of date, not eleven "
                "correlated sector rows."
            ),
            "calendar_gap_censoring": {
                "status": (
                    "CENSORED_NONCONSECUTIVE_TRANSITIONS"
                    if bool(
                        (
                            labeled["outcome_date"].notna() & ~labeled["t1_is_immediate_next_xnys"]
                        ).any()
                    )
                    else "PASS"
                ),
                "censored_sector_transitions": int(
                    (labeled["outcome_date"].notna() & ~labeled["t1_is_immediate_next_xnys"]).sum()
                ),
                "rule": "Outcome date must equal the immediate next canonical XNYS session.",
            },
            "eligible_close_to_close_sector_sessions": int(
                history["close_to_close_outcome"].notna().sum()
            ),
            "eligible_open_to_close_sector_sessions": int(
                history["open_to_close_outcome"].notna().sum()
            ),
            "calibration_by_scenario": historical_by_scenario,
            "warning": (
                "Sector-session observations are correlated across dates and sectors; pooled "
                "Wilson intervals are naive descriptive intervals, not probability confidence, "
                "and do not establish an independently validated edge."
            ),
        },
        "headline": headline,
        "live_hypotheses": live,
        "chronological_research": chronological_research,
    }
