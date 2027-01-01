"""Transparent, trailing-only analytics for the market-rotation MVP.

The score is deliberately deterministic.  Forward returns are evaluation labels
only: no column beginning with ``forward_`` participates in a feature, score,
rank, or leadership state.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

import numpy as np
import pandas as pd  # type: ignore[import-untyped]

from mrie.mvp.backtest import evaluate_rotation_precursors
from mrie.mvp.config import (
    ALL_SYMBOLS,
    BENCHMARK,
    CLAIM_LABEL,
    CONTEXT_NAMES,
    CONTEXT_SYMBOLS,
    ENTRY_RANK_MAX,
    EXIT_RANK_MIN,
    FORWARD_HORIZONS,
    HANDOFF_WINDOW,
    HISTORY_SESSIONS,
    LOOKBACKS,
    PRICE_BASIS,
    SCHEMA_VERSION,
    SCORE_WEIGHTS,
    SECTOR_NAMES,
    SECTORS,
    SOURCE_NAME,
    STATE_PERSISTENCE,
)
from mrie.mvp.next_day import build_next_day_hypotheses

_REQUIRED_COLUMNS = frozenset({"date", "symbol", "adjusted_close", "volume"})
_MINIMUM_SESSIONS = max(LOOKBACKS) + 1
_STATE_ORDER = ("NOT_EVALUATED", "NEUTRAL", "EMERGING", "LEADING", "WEAKENING", "EXITED")
_BUCKET_ORDER = ("Leader", "Strong", "Middle", "Weak")
_BAR_CONTEXT_COLUMNS = ("opening_gap", "intraday_range", "close_location")


def _prepare_panel(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, int]:
    """Validate input and return complete price and volume panels."""
    if not isinstance(frame, pd.DataFrame):
        raise TypeError("frame must be a pandas DataFrame")
    missing_columns = sorted(_REQUIRED_COLUMNS.difference(frame.columns))
    if missing_columns:
        raise ValueError(f"missing required columns: {', '.join(missing_columns)}")
    if frame.empty:
        raise ValueError("market data is empty")

    data = frame.loc[:, ["date", "symbol", "adjusted_close", "volume"]].copy()
    try:
        data["date"] = pd.to_datetime(data["date"], errors="raise", utc=True).dt.tz_localize(None)
    except (TypeError, ValueError) as exc:
        raise ValueError("date values must be valid timestamps") from exc
    data["date"] = data["date"].dt.normalize()

    if (
        data["symbol"].isna().any()
        or not data["symbol"].map(lambda value: isinstance(value, str)).all()
    ):
        raise ValueError("symbol values must be non-empty strings")
    data["symbol"] = data["symbol"].str.strip().str.upper()
    if (data["symbol"] == "").any():
        raise ValueError("symbol values must be non-empty strings")

    for column in ("adjusted_close", "volume"):
        try:
            data[column] = pd.to_numeric(data[column], errors="raise").astype(float)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{column} values must be numeric") from exc
        if not np.isfinite(data[column].to_numpy()).all():
            raise ValueError(f"{column} values must be finite")
    if (data["adjusted_close"] <= 0).any():
        raise ValueError("adjusted_close values must be positive")
    if (data["volume"] < 0).any():
        raise ValueError("volume values must be non-negative")
    if data.duplicated(["date", "symbol"]).any():
        raise ValueError("market data contains duplicate date/symbol rows")

    supplied_symbols = set(data["symbol"])
    missing_symbols = sorted(set(ALL_SYMBOLS).difference(supplied_symbols))
    if missing_symbols:
        raise ValueError(f"market data is missing required symbols: {', '.join(missing_symbols)}")
    unexpected_symbols = sorted(supplied_symbols.difference(ALL_SYMBOLS))
    if unexpected_symbols:
        raise ValueError(
            f"market data contains unexpected symbols: {', '.join(unexpected_symbols)}"
        )

    prices = data.pivot(index="date", columns="symbol", values="adjusted_close")
    volumes = data.pivot(index="date", columns="symbol", values="volume")
    candidate_sessions = len(prices.index.union(volumes.index))
    complete = prices.notna().all(axis=1) & volumes.notna().all(axis=1)
    prices = prices.loc[complete, list(ALL_SYMBOLS)].sort_index()
    volumes = volumes.loc[prices.index, list(ALL_SYMBOLS)].sort_index()
    if len(prices) < _MINIMUM_SESSIONS:
        raise ValueError(
            "market data must contain at least "
            f"{_MINIMUM_SESSIONS} complete sessions for every required symbol"
        )
    if not prices.index.is_unique or not prices.index.is_monotonic_increasing:
        raise ValueError("complete market sessions must have unique increasing dates")
    return prices, volumes, candidate_sessions


def _cross_sectional_percentile(values: pd.Series) -> pd.Series:
    """Map one cross-section to a stable zero-to-100 percentile."""
    output = pd.Series(np.nan, index=values.index, dtype=float)
    valid = values.dropna()
    if valid.empty:
        return output
    if len(valid) == 1 or valid.nunique() == 1:
        output.loc[valid.index] = 50.0
        return output
    ranks = valid.rank(method="average", ascending=True)
    output.loc[valid.index] = (ranks - 1.0) / (len(valid) - 1.0) * 100.0
    return output


def _optional_bar_context(frame: pd.DataFrame, dates: pd.Index) -> dict[str, pd.DataFrame]:
    """Return optional same-session adjusted-OHLC context aligned to complete dates."""
    present = [column for column in _BAR_CONTEXT_COLUMNS if column in frame.columns]
    if not present:
        return {
            column: pd.DataFrame(np.nan, index=dates, columns=list(ALL_SYMBOLS))
            for column in _BAR_CONTEXT_COLUMNS
        }
    if len(present) != len(_BAR_CONTEXT_COLUMNS):
        missing = sorted(set(_BAR_CONTEXT_COLUMNS).difference(present))
        raise ValueError("market data is missing OHLC context columns: " + ", ".join(missing))

    context = frame.loc[:, ["date", "symbol", *_BAR_CONTEXT_COLUMNS]].copy()
    context["date"] = pd.to_datetime(context["date"], errors="raise", utc=True).dt.tz_localize(None)
    context["date"] = context["date"].dt.normalize()
    context["symbol"] = context["symbol"].astype(str).str.strip().str.upper()
    panels: dict[str, pd.DataFrame] = {}
    for column in _BAR_CONTEXT_COLUMNS:
        numeric = pd.to_numeric(context[column], errors="coerce")
        invalid = context[column].notna() & numeric.isna()
        if invalid.any():
            raise ValueError(f"{column} values must be numeric when present")
        finite = numeric.dropna().to_numpy(dtype=float)
        if not np.isfinite(finite).all():
            raise ValueError(f"{column} values must be finite when present")
        context[column] = numeric
        panel = context.pivot(index="date", columns="symbol", values=column)
        panels[column] = panel.reindex(index=dates, columns=list(ALL_SYMBOLS))
    return panels


def _assign_ranks(features: pd.DataFrame) -> pd.Series:
    """Rank scores descending with symbol as the deterministic tie breaker."""
    ranks = pd.Series(pd.NA, index=features.index, dtype="Int64")
    valid = features.loc[features["rotation_score"].notna(), ["date", "symbol", "rotation_score"]]
    ordered = valid.sort_values(
        ["date", "rotation_score", "symbol"],
        ascending=[True, False, True],
        kind="mergesort",
    )
    ordered_ranks = ordered.groupby("date", sort=False).cumcount() + 1
    ranks.loc[ordered.index] = ordered_ranks.astype("Int64")
    return ranks


def _assign_states(features: pd.DataFrame) -> pd.Series:
    """Apply the trailing-only leadership state machine independently by sector."""
    states = pd.Series("NOT_EVALUATED", index=features.index, dtype="string")
    for symbol in SECTORS:
        subset = features.loc[features["symbol"] == symbol].sort_values("date")
        active = False
        entry_streak = 0
        exit_streak = 0
        for index, rank_value in subset["rank"].items():
            if pd.isna(rank_value):
                states.at[index] = "NOT_EVALUATED"
                active = False
                entry_streak = 0
                exit_streak = 0
                continue
            rank = int(rank_value)
            if active:
                if rank >= EXIT_RANK_MIN:
                    exit_streak += 1
                    if exit_streak >= STATE_PERSISTENCE:
                        states.at[index] = "EXITED"
                        active = False
                        entry_streak = 0
                        exit_streak = 0
                    else:
                        states.at[index] = "WEAKENING"
                else:
                    states.at[index] = "LEADING"
                    exit_streak = 0
                continue

            if rank <= ENTRY_RANK_MAX:
                entry_streak += 1
                if entry_streak >= STATE_PERSISTENCE:
                    states.at[index] = "LEADING"
                    active = True
                    exit_streak = 0
                else:
                    states.at[index] = "EMERGING"
            else:
                states.at[index] = "NEUTRAL"
                entry_streak = 0
    return states


def compute_features(frame: pd.DataFrame) -> pd.DataFrame:
    """Compute explainable sector features, score, states, and evaluation labels.

    All score inputs use information at or before each row's date.  Columns
    prefixed with ``forward_`` deliberately use future prices and exist only
    for evaluation.
    """
    prices, volumes, _ = _prepare_panel(frame)
    bar_context = _optional_bar_context(frame, prices.index)
    benchmark = prices[BENCHMARK]
    rows: list[pd.DataFrame] = []
    for symbol in SECTORS:
        price = prices[symbol]
        relative_ratio = price / benchmark
        sector = pd.DataFrame(
            {
                "date": prices.index,
                "symbol": symbol,
                "adjusted_close": price.to_numpy(),
                "benchmark_close": benchmark.to_numpy(),
            }
        ).set_index("date")
        for horizon in LOOKBACKS:
            sector[f"return_{horizon}"] = (
                price.pct_change(
                    horizon,
                    fill_method=None,
                )
                * 100.0
            )
            sector[f"relative_strength_{horizon}"] = (
                relative_ratio.pct_change(
                    horizon,
                    fill_method=None,
                )
                * 100.0
            )
        sector["momentum_acceleration"] = sector["relative_strength_5"] - sector[
            "relative_strength_5"
        ].shift(5)
        distance_20 = price / price.rolling(20, min_periods=20).mean() - 1.0
        distance_60 = price / price.rolling(60, min_periods=60).mean() - 1.0
        sector["trend"] = (distance_20 + distance_60) * 50.0
        volume_mean_5 = volumes[symbol].rolling(5, min_periods=5).mean()
        volume_median_60 = volumes[symbol].rolling(60, min_periods=60).median()
        sector["volume_ratio"] = volume_mean_5 / volume_median_60.replace(0.0, np.nan)
        return_direction = np.sign(sector["return_20"])
        sector["volume_confirmation"] = return_direction * (sector["volume_ratio"] - 1.0)
        sector["drawdown_60"] = (price / price.rolling(60, min_periods=60).max() - 1.0) * 100.0
        sector["opening_gap"] = bar_context["opening_gap"][symbol].to_numpy()
        sector["intraday_range"] = bar_context["intraday_range"][symbol].to_numpy()
        sector["close_location"] = bar_context["close_location"][symbol].to_numpy()
        for horizon in FORWARD_HORIZONS:
            sector[f"forward_return_{horizon}"] = (price.shift(-horizon) / price - 1.0) * 100.0
            sector[f"forward_relative_return_{horizon}"] = (
                relative_ratio.shift(-horizon) / relative_ratio - 1.0
            ) * 100.0
        rows.append(sector.reset_index())

    features = pd.concat(rows, ignore_index=True)
    features = features.sort_values(["date", "symbol"], kind="mergesort").reset_index(drop=True)
    score_component_source = {
        "relative_strength_5": "relative_strength_5",
        "relative_strength_20": "relative_strength_20",
        "relative_strength_60": "relative_strength_60",
        "momentum_acceleration": "momentum_acceleration",
        "trend": "trend",
        "volume_confirmation": "volume_confirmation",
        "drawdown_resilience": "drawdown_60",
    }
    percentile_columns: list[str] = []
    component_ready = features[list(score_component_source.values())].notna().all(axis=1)
    complete_cross_section = component_ready.groupby(features["date"], sort=False).transform("all")
    complete_cross_section &= features.groupby("date", sort=False)["symbol"].transform(
        "nunique"
    ) == len(SECTORS)
    for component, source_column in score_component_source.items():
        percentile_column = f"score_component_{component}"
        features[percentile_column] = features.groupby("date", sort=False)[source_column].transform(
            _cross_sectional_percentile
        )
        features.loc[~complete_cross_section, percentile_column] = np.nan
        percentile_columns.append(percentile_column)

    weighted_components = pd.DataFrame(index=features.index)
    for component, weight in SCORE_WEIGHTS.items():
        weighted_components[component] = features[f"score_component_{component}"] * weight
    features["rotation_score"] = weighted_components.sum(
        axis=1,
        min_count=len(SCORE_WEIGHTS),
    ) / sum(SCORE_WEIGHTS.values())
    features["rank"] = _assign_ranks(features)
    features["score_change_5"] = features.groupby("symbol", sort=False)["rotation_score"].diff(5)
    features["state"] = _assign_states(features)

    ordered_columns = [
        "date",
        "symbol",
        "adjusted_close",
        "benchmark_close",
        *(f"return_{horizon}" for horizon in LOOKBACKS),
        *(f"relative_strength_{horizon}" for horizon in LOOKBACKS),
        "momentum_acceleration",
        "trend",
        "volume_ratio",
        "volume_confirmation",
        "drawdown_60",
        "opening_gap",
        "intraday_range",
        "close_location",
        *percentile_columns,
        "rotation_score",
        "rank",
        "score_change_5",
        "state",
        *(f"forward_return_{horizon}" for horizon in FORWARD_HORIZONS),
        *(f"forward_relative_return_{horizon}" for horizon in FORWARD_HORIZONS),
    ]
    return features.loc[:, ordered_columns]


def _session_gap(dates: pd.Index, first: pd.Timestamp, second: pd.Timestamp) -> int:
    locations = {pd.Timestamp(date): index for index, date in enumerate(dates)}
    return locations[second] - locations[first]


def _episode_records(features: pd.DataFrame) -> list[dict[str, Any]]:
    dates = pd.Index(sorted(features["date"].unique()))
    episodes: list[dict[str, Any]] = []
    for symbol in SECTORS:
        subset = (
            features.loc[features["symbol"] == symbol].sort_values("date").reset_index(drop=True)
        )
        open_episode: dict[str, Any] | None = None
        for row_index, row in subset.iterrows():
            state = str(row["state"])
            prior_state = str(subset.iloc[row_index - 1]["state"]) if row_index else None
            if state == "NOT_EVALUATED" and open_episode is not None:
                prior_row = subset.iloc[row_index - 1]
                _close_episode(
                    open_episode,
                    prior_row,
                    dates,
                    termination_reason="DATA_INTERRUPTION",
                )
                open_episode = None
                continue
            if state == "LEADING" and prior_state not in {"LEADING", "WEAKENING"}:
                signal_index = row_index
                while signal_index > 0 and subset.iloc[signal_index - 1]["state"] == "EMERGING":
                    signal_index -= 1
                signal_row = subset.iloc[signal_index]
                open_episode = {
                    "symbol": symbol,
                    "name": SECTOR_NAMES[symbol],
                    "signal_start_date": pd.Timestamp(signal_row["date"]),
                    "confirmed_date": pd.Timestamp(row["date"]),
                    "end_date": None,
                    "duration_sessions": None,
                    "start_rank": int(row["rank"]),
                    "end_rank": None,
                    "sector_return": None,
                    "relative_return": None,
                    "termination_reason": "OPEN",
                    "_start_price": float(row["adjusted_close"]),
                    "_start_benchmark": float(row["benchmark_close"]),
                }
                episodes.append(open_episode)
            if state == "EXITED" and open_episode is not None:
                _close_episode(
                    open_episode,
                    row,
                    dates,
                    termination_reason="EXIT_RANK_PERSISTENCE",
                )
                open_episode = None
        if open_episode is not None:
            last_row = subset.iloc[-1]
            open_episode["duration_sessions"] = (
                _session_gap(
                    dates,
                    open_episode["confirmed_date"],
                    pd.Timestamp(last_row["date"]),
                )
                + 1
            )
            open_episode["end_rank"] = None if pd.isna(last_row["rank"]) else int(last_row["rank"])
            open_episode["sector_return"] = (
                float(last_row["adjusted_close"]) / open_episode["_start_price"] - 1.0
            ) * 100.0
            open_episode["relative_return"] = (
                (float(last_row["adjusted_close"]) / float(last_row["benchmark_close"]))
                / (open_episode["_start_price"] / open_episode["_start_benchmark"])
                - 1.0
            ) * 100.0
    for episode in episodes:
        episode.pop("_start_price", None)
        episode.pop("_start_benchmark", None)
    return episodes


def _close_episode(
    episode: dict[str, Any],
    row: pd.Series,
    dates: pd.Index,
    *,
    termination_reason: str,
) -> None:
    """Close one episode at the last usable row without inventing missing evidence."""
    end_date = pd.Timestamp(row["date"])
    episode["end_date"] = end_date
    episode["duration_sessions"] = _session_gap(dates, episode["confirmed_date"], end_date) + 1
    episode["end_rank"] = None if pd.isna(row["rank"]) else int(row["rank"])
    episode["sector_return"] = (
        float(row["adjusted_close"]) / episode["_start_price"] - 1.0
    ) * 100.0
    episode["relative_return"] = (
        (float(row["adjusted_close"]) / float(row["benchmark_close"]))
        / (episode["_start_price"] / episode["_start_benchmark"])
        - 1.0
    ) * 100.0
    episode["termination_reason"] = termination_reason


def _handoff_records(
    episodes: list[dict[str, Any]],
    dates: pd.Index,
) -> list[dict[str, Any]]:
    handoffs: list[dict[str, Any]] = []
    closed = [episode for episode in episodes if episode["end_date"] is not None]
    for predecessor in closed:
        candidates: list[tuple[int, pd.Timestamp, str, dict[str, Any]]] = []
        for successor in episodes:
            if successor["symbol"] == predecessor["symbol"]:
                continue
            if successor["confirmed_date"] <= predecessor["confirmed_date"]:
                continue
            if (
                successor["end_date"] is not None
                and successor["end_date"] < predecessor["end_date"]
            ):
                continue
            gap = _session_gap(
                dates,
                predecessor["end_date"],
                successor["confirmed_date"],
            )
            if abs(gap) <= HANDOFF_WINDOW:
                candidates.append(
                    (abs(gap), successor["confirmed_date"], successor["symbol"], successor)
                )
        if not candidates:
            continue
        _, _, _, successor = min(candidates, key=lambda item: item[:3])
        gap = _session_gap(
            dates,
            predecessor["end_date"],
            successor["confirmed_date"],
        )
        handoffs.append(
            {
                "predecessor_symbol": predecessor["symbol"],
                "successor_symbol": successor["symbol"],
                "predecessor_end_date": predecessor["end_date"],
                "successor_confirmed_date": successor["confirmed_date"],
                "gap_sessions": gap,
            }
        )
    return handoffs


def _score_bucket(score: float) -> str:
    if score >= 80.0:
        return "Leader"
    if score >= 65.0:
        return "Strong"
    if score >= 40.0:
        return "Middle"
    return "Weak"


def _forward_outcomes(features: pd.DataFrame) -> list[dict[str, Any]]:
    scored = features.loc[features["rotation_score"].notna()].copy()
    scored["bucket"] = scored["rotation_score"].map(_score_bucket)
    outcomes: list[dict[str, Any]] = []
    for bucket in _BUCKET_ORDER:
        bucket_rows = scored.loc[scored["bucket"] == bucket]
        for horizon in FORWARD_HORIZONS:
            absolute_values = bucket_rows[f"forward_return_{horizon}"].dropna()
            relative_values = bucket_rows[f"forward_relative_return_{horizon}"].dropna()
            outcomes.append(
                {
                    "bucket": bucket,
                    "horizon_sessions": horizon,
                    "sample_size": len(relative_values),
                    "absolute_win_rate": (
                        None
                        if absolute_values.empty
                        else float((absolute_values > 0).mean() * 100.0)
                    ),
                    "mean_absolute_return": (
                        None if absolute_values.empty else float(absolute_values.mean())
                    ),
                    "median_absolute_return": (
                        None if absolute_values.empty else float(absolute_values.median())
                    ),
                    "win_rate": (
                        None
                        if relative_values.empty
                        else float((relative_values > 0).mean() * 100.0)
                    ),
                    "relative_win_rate": (
                        None
                        if relative_values.empty
                        else float((relative_values > 0).mean() * 100.0)
                    ),
                    "mean_relative_return": (
                        None if relative_values.empty else float(relative_values.mean())
                    ),
                    "median_relative_return": (
                        None if relative_values.empty else float(relative_values.median())
                    ),
                }
            )
    return outcomes


def _json_value(value: object) -> object:
    if value is None or value is pd.NA or value is pd.NaT:
        return None
    if isinstance(value, pd.Timestamp):
        return value.date().isoformat()
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        if not np.isfinite(value):
            return None
        return round(float(value), 6)
    if isinstance(value, float):
        if not np.isfinite(value):
            return None
        return round(value, 6)
    if isinstance(value, np.bool_):
        return bool(value)
    if pd.isna(value):
        return None
    return value


def _json_records(records: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{key: _json_value(value) for key, value in record.items()} for record in records]


def _finite_float(value: object) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        result = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None
    return result if np.isfinite(result) else None


def _daily_conclusion(
    rankings: list[dict[str, Any]],
    prices: pd.DataFrame,
    precursor_backtest: Mapping[str, object],
) -> dict[str, object]:
    """Build a deterministic, plain-English decision-support conclusion."""

    def rank_key(row: Mapping[str, object]) -> tuple[float, str]:
        rank = _finite_float(row.get("rank"))
        return (rank if rank is not None else float("inf"), str(row.get("symbol", "")))

    def state(row: Mapping[str, object]) -> str:
        return str(row.get("state", "")).strip().upper().replace(" ", "_")

    def positive(row: Mapping[str, object], key: str) -> bool:
        value = _finite_float(row.get(key))
        return value is not None and value > 0.0

    def negative(row: Mapping[str, object], key: str) -> bool:
        value = _finite_float(row.get(key))
        return value is not None and value < 0.0

    ordered = sorted(rankings, key=rank_key)
    leaders = [row for row in ordered if state(row) == "LEADING"]
    rising = [
        row
        for row in ordered
        if state(row) != "LEADING"
        and (
            state(row) == "EMERGING"
            or (positive(row, "score_change_5") and positive(row, "momentum_acceleration"))
        )
    ]
    weakening = [
        row
        for row in ordered
        if state(row) in {"WEAKENING", "EXITED"} or negative(row, "score_change_5")
    ]

    confirmed_candidates = [
        row
        for row in leaders
        if positive(row, "return_20")
        and positive(row, "relative_strength_20")
        and positive(row, "momentum_acceleration")
        and positive(row, "trend")
    ]
    developing_candidates = [
        row
        for row in rising
        if (rank_key(row)[0] <= 5)
        and positive(row, "return_20")
        and positive(row, "relative_strength_20")
        and positive(row, "trend")
    ]

    benchmark = prices[BENCHMARK]
    spy_20 = float(benchmark.pct_change(20, fill_method=None).iloc[-1] * 100.0)
    spy_60 = float(benchmark.pct_change(60, fill_method=None).iloc[-1] * 100.0)
    if spy_20 > 0.0 and spy_60 > 0.0:
        regime = "RISK_ON"
        regime_text = "SPY is positive over both 20 and 60 sessions."
    elif spy_20 < 0.0 and spy_60 < 0.0:
        regime = "RISK_OFF"
        regime_text = "SPY is negative over both 20 and 60 sessions."
    else:
        regime = "MIXED"
        regime_text = "SPY's 20- and 60-session trends disagree."

    candidate: Mapping[str, object] | None
    if confirmed_candidates:
        candidate = confirmed_candidates[0]
        status = "CURRENT_LEADERSHIP_CANDIDATE"
        headline = (
            f"{candidate['symbol']} has the strongest current evidence, but the edge remains "
            "exploratory."
        )
        holding_window = (
            "Evaluate over 5-20 sessions while leadership remains confirmed; this is not a "
            "promised holding period."
        )
        invalidation = (
            "Invalidate the setup if top-three leadership is lost, relative strength turns "
            "negative, or momentum acceleration reverses."
        )
    elif developing_candidates:
        candidate = developing_candidates[0]
        status = "WATCHLIST_CANDIDATE"
        headline = f"{candidate['symbol']} is developing, but leadership is not yet confirmed."
        holding_window = "Watch for confirmation before applying a 5-20-session research window."
        invalidation = (
            "Drop the candidate if it fails to confirm leadership or if absolute and "
            "SPY-relative strength turn negative."
        )
    else:
        candidate = None
        status = "NO_CLEAR_SETUP"
        headline = "No sector currently passes the full short-term setup screen."
        holding_window = "No holding window is assigned because no setup currently qualifies."
        invalidation = (
            "Reassess when a sector combines positive absolute return, positive relative "
            "strength, a positive trend, and improving momentum."
        )

    leader_text = ", ".join(str(row["symbol"]) for row in leaders[:3]) or "none"
    rising_text = ", ".join(str(row["symbol"]) for row in rising[:3]) or "none"
    weakening_text = ", ".join(str(row["symbol"]) for row in weakening[:3]) or "none"
    summary = (
        f"{regime_text} Confirmed leaders: {leader_text}. "
        f"Rising: {rising_text}. Weakening: {weakening_text}. "
        "This conclusion uses end-of-day price and volume proxies; it cannot identify "
        "after-hours behavior or which investors caused the move."
    )

    backtest_summary = precursor_backtest.get("summary")
    if isinstance(backtest_summary, Mapping):
        eligible_events = int(_finite_float(backtest_summary.get("eligible_events")) or 0)
        matched_events = int(_finite_float(backtest_summary.get("matched_events")) or 0)
        eligible_alerts = int(_finite_float(backtest_summary.get("eligible_alerts")) or 0)
        matched_alerts = int(_finite_float(backtest_summary.get("matched_alerts")) or 0)
        precision = _finite_float(backtest_summary.get("precision"))
        recall = _finite_float(backtest_summary.get("recall"))
        sector_day_base = _finite_float(backtest_summary.get("sector_day_event_window_rate"))
        precision_lift = _finite_float(backtest_summary.get("precision_lift_vs_sector_day_base"))
        precision_text = "n/a" if precision is None else f"{precision * 100.0:.1f}%"
        recall_text = "n/a" if recall is None else f"{recall * 100.0:.1f}%"
        base_text = "n/a" if sector_day_base is None else f"{sector_day_base * 100.0:.1f}%"
        lift_text = "n/a" if precision_lift is None else f"{precision_lift:.2f}x"
        evidence_note = (
            f"Exploratory event test: {matched_events}/{eligible_events} realized rotations "
            f"were preceded by a matched Rising alert (recall {recall_text}); "
            f"{matched_alerts}/{eligible_alerts} eligible alerts matched an event "
            f"(precision {precision_text}) versus a {base_text} eligible sector-day base "
            f"({lift_text} lift)."
        )
    else:
        evidence_note = "Independent precursor-event evidence is not available for this snapshot."
    return {
        "status": status,
        "headline": headline,
        "summary": summary,
        "market_regime": regime,
        "candidate_symbol": None if candidate is None else candidate.get("symbol"),
        "candidate_name": None if candidate is None else candidate.get("name"),
        "holding_window": holding_window,
        "evidence_note": evidence_note,
        "invalidation": invalidation,
        "after_hours_status": "NOT_AVAILABLE_IN_CURRENT_EOD_SOURCE",
        "institution_identity_status": "NOT_OBSERVABLE_FROM_PRICE_AND_VOLUME",
    }


def _next_session_conclusion(next_day: Mapping[str, object]) -> dict[str, str]:
    """Return a plain-language, non-promotional summary of the T+1 paper view."""
    raw_target = next_day.get("target_session")
    target = raw_target if isinstance(raw_target, Mapping) else {}
    raw_headline = next_day.get("headline")
    headline = raw_headline if isinstance(raw_headline, Mapping) else {}
    target_date = str(target.get("session_date") or "the next XNYS session")
    early_close = bool(target.get("is_early_close"))
    session_note = " (early close)" if early_close else ""
    status = str(headline.get("status") or "NO_CLEAR_SETUP")
    symbol = headline.get("target_symbol")
    scenario = str(headline.get("scenario") or "MIXED_OR_FLAT")

    if status == "WORKING_HYPOTHESIS" and symbol:
        summary = (
            f"For {target_date}{session_note}, {symbol} is the selected {scenario.lower()} "
            "paper hypothesis. It remains unvalidated and is not a trade instruction."
        )
    else:
        raw_live = next_day.get("live_hypotheses")
        live = raw_live if isinstance(raw_live, list) else []
        exploratory = [
            f"{item.get('symbol')} {str(item.get('scenario', '')).lower()}"
            for item in live
            if isinstance(item, Mapping)
            and item.get("scenario") in {"BULLISH", "BEARISH"}
            and str(item.get("status", "")).startswith("EXPLORATORY")
        ][:3]
        lean_text = ", ".join(exploratory)
        suffix = f" Exploratory leans: {lean_text}." if lean_text else ""
        summary = (
            f"For {target_date}{session_note}, no sector passes the frozen next-session "
            f"evidence gate.{suffix} This is an explicit abstention, not a missed signal."
        )
    return {"status": status, "summary": summary}


def analyze_market(frame: pd.DataFrame) -> dict[str, Any]:
    """Return the complete dashboard-ready, JSON-serializable MVP analysis."""
    prices, _, candidate_sessions = _prepare_panel(frame)
    features = compute_features(frame)
    precursor_backtest = evaluate_rotation_precursors(features)
    as_of = pd.Timestamp(prices.index[-1])
    next_day_hypotheses = build_next_day_hypotheses(
        features,
        market_frame=frame,
        as_of=as_of,
    )
    latest = features.loc[features["date"] == as_of].sort_values("rank", na_position="last")

    ranking_fields = [
        "symbol",
        "rank",
        "rotation_score",
        "state",
        "return_5",
        "return_20",
        "return_60",
        "relative_strength_5",
        "relative_strength_20",
        "relative_strength_60",
        "momentum_acceleration",
        "trend",
        "volume_ratio",
        "volume_confirmation",
        "drawdown_60",
        "opening_gap",
        "intraday_range",
        "close_location",
        "score_change_5",
    ]
    ranking_records: list[dict[str, Any]] = []
    for row in latest.loc[:, ranking_fields].to_dict(orient="records"):
        row = {"symbol": row["symbol"], "name": SECTOR_NAMES[row["symbol"]], **row}
        ranking_records.append(row)

    history_dates = sorted(features["date"].unique())[-HISTORY_SESSIONS:]
    history = features.loc[
        features["date"].isin(history_dates),
        ["date", "symbol", "rotation_score", "rank", "state"],
    ].sort_values(["date", "rank", "symbol"], na_position="last")

    episodes = _episode_records(features)
    dates = pd.Index(sorted(features["date"].unique()))
    handoffs = _handoff_records(episodes, dates)
    cutoff = as_of - pd.DateOffset(months=6)
    relevant_episodes = [
        episode
        for episode in episodes
        if episode["end_date"] is None
        or episode["end_date"] >= cutoff
        or episode["confirmed_date"] >= cutoff
    ]
    relevant_handoffs = [
        handoff for handoff in handoffs if handoff["predecessor_end_date"] >= cutoff
    ]

    context_records: list[dict[str, Any]] = []
    for symbol in CONTEXT_SYMBOLS:
        price = prices[symbol]
        context_records.append(
            {
                "symbol": symbol,
                "name": CONTEXT_NAMES[symbol],
                "return_20": float(price.pct_change(20, fill_method=None).iloc[-1] * 100.0),
                "return_60": float(price.pct_change(60, fill_method=None).iloc[-1] * 100.0),
            }
        )

    score_ready = features.loc[features["rotation_score"].notna(), "date"].nunique()
    latest_coverage = int(latest["rotation_score"].notna().sum())
    dropped_sessions = candidate_sessions - len(prices)
    score_coverage = features.groupby("date", sort=False)["rotation_score"].count()
    post_warmup_coverage = score_coverage.iloc[max(LOOKBACKS) :]
    unevaluable_after_warmup = int((post_warmup_coverage != len(SECTORS)).sum())
    quality_status = (
        "INCOMPLETE"
        if latest_coverage != len(SECTORS)
        else "PASS_WITH_GAPS"
        if unevaluable_after_warmup
        else "PASS"
    )
    daily_conclusion = _daily_conclusion(
        ranking_records,
        prices,
        precursor_backtest,
    )
    next_session_conclusion = _next_session_conclusion(next_day_hypotheses)
    daily_conclusion["next_session_status"] = next_session_conclusion["status"]
    daily_conclusion["next_session_summary"] = next_session_conclusion["summary"]

    result = {
        "schema_version": SCHEMA_VERSION,
        "as_of_date": as_of.date().isoformat(),
        "current_rankings": _json_records(ranking_records),
        "score_history": _json_records(history.to_dict(orient="records")),
        "episodes": _json_records(relevant_episodes),
        "handoffs": _json_records(relevant_handoffs),
        "forward_outcomes": _json_records(_forward_outcomes(features)),
        "precursor_backtest": precursor_backtest,
        "next_day_hypotheses": next_day_hypotheses,
        "context": _json_records(context_records),
        "methodology": {
            "price_basis": PRICE_BASIS,
            "source": SOURCE_NAME,
            "score": (
                "Weighted mean of seven same-day cross-sector percentiles; "
                "all inputs are trailing-only."
            ),
            "percentiles": "0 is weakest and 100 is strongest among the 11 sectors.",
            "leadership_entry": (
                f"Rank {ENTRY_RANK_MAX} or better for {STATE_PERSISTENCE} sessions."
            ),
            "leadership_exit": (f"Rank {EXIT_RANK_MIN} or worse for {STATE_PERSISTENCE} sessions."),
            "states": list(_STATE_ORDER),
            "score_buckets": {
                "Leader": ">=80",
                "Strong": ">=65 and <80",
                "Middle": ">=40 and <65",
                "Weak": "<40",
            },
            "evaluation_labels": (
                "Forward relative returns are evaluation-only labels and never score inputs."
            ),
            "regular_session_ohlc": (
                "Opening gap, intraday range, and close location are adjusted regular-session "
                "context known at close T. They are not extended-hours measurements and are "
                "not Rotation Score inputs."
            ),
            "next_session_hypotheses": (
                "Deterministic close-T directional paper hypotheses for T+1, with separate "
                "non-capturable close-to-close labels and next-open-to-close execution proxies."
            ),
            "handoff_gap": (
                f"Signed trading-session gap within +/-{HANDOFF_WINDOW}; negative means overlap."
            ),
        },
        "weights": dict(SCORE_WEIGHTS),
        "claim_label": CLAIM_LABEL,
        "daily_conclusion": daily_conclusion,
        "data_quality": {
            "input_rows": len(frame),
            "required_symbols": len(ALL_SYMBOLS),
            "complete_sessions": len(prices),
            "dropped_incomplete_sessions": dropped_sessions,
            "first_session": prices.index[0].date().isoformat(),
            "last_session": prices.index[-1].date().isoformat(),
            "score_ready_sessions": score_ready,
            "unevaluable_sessions_after_warmup": unevaluable_after_warmup,
            "latest_sector_score_coverage": latest_coverage,
            "latest_sector_count": len(SECTORS),
            "status": quality_status,
        },
    }
    return result
