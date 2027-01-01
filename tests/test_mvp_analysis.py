from __future__ import annotations

import json
from collections.abc import Callable
from datetime import date as calendar_date

import numpy as np
import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from mrie.mvp import analysis as analysis_module
from mrie.mvp.analysis import analyze_market, compute_features
from mrie.mvp.config import ALL_SYMBOLS, FORWARD_HORIZONS, SECTORS
from mrie.sources.calendar import xnys_sessions


def _market_frame(*, periods: int = 260, transition: bool = False) -> pd.DataFrame:
    sessions = xnys_sessions(calendar_date(2025, 1, 2), calendar_date(2026, 12, 31))
    dates = pd.DatetimeIndex(pd.Timestamp(session.session_date) for session in sessions[:periods])
    rows: list[dict[str, object]] = []
    sector_rates = {symbol: 0.0018 - index * 0.00012 for index, symbol in enumerate(SECTORS)}
    for symbol_index, symbol in enumerate(ALL_SYMBOLS):
        price = 100.0 + symbol_index
        for session, date in enumerate(dates):
            if symbol == "SPY":
                daily_return = 0.0005
            elif symbol in SECTORS:
                daily_return = sector_rates[symbol]
                if transition and symbol == "XLK":
                    daily_return = 0.0035 if session < 130 else -0.0035
                if transition and symbol == "XLE":
                    daily_return = -0.0015 if session < 130 else 0.0045
            else:
                daily_return = 0.0003 + symbol_index * 0.00002
            price *= 1.0 + daily_return
            volume_wave = 1.0 + 0.08 * np.sin(session / 9.0 + symbol_index)
            rows.append(
                {
                    "date": date,
                    "symbol": symbol,
                    "adjusted_close": price,
                    "volume": (1_000_000 + symbol_index * 20_000) * volume_wave,
                }
            )
    return pd.DataFrame(rows)


def test_scores_are_bounded_ranked_and_json_serializable() -> None:
    frame = _market_frame()
    features = compute_features(frame)
    ready = features.dropna(subset=["rotation_score"])

    assert ready["rotation_score"].between(0.0, 100.0).all()
    latest = ready.loc[ready["date"] == ready["date"].max()].sort_values("rank")
    assert latest["rank"].tolist() == list(range(1, len(SECTORS) + 1))
    assert latest.iloc[0]["symbol"] == "XLK"

    result = analyze_market(frame)
    assert result["current_rankings"][0]["rank"] == 1
    assert result["data_quality"]["status"] == "PASS"
    assert len(result["context"]) == 7
    assert result["precursor_backtest"]["policy_version"]
    assert result["next_day_hypotheses"]["target_session"]["session_date"]
    assert result["daily_conclusion"]["next_session_summary"]
    assert "sector-day base" in result["daily_conclusion"]["evidence_note"]
    assert "lift" in result["daily_conclusion"]["evidence_note"]
    json.dumps(result, allow_nan=False)


def test_adjusted_ohlc_context_is_reported_but_not_used_as_a_score_input() -> None:
    frame = _market_frame()
    frame["adjusted_open"] = frame["adjusted_close"] * 0.99
    frame["adjusted_high"] = frame["adjusted_close"] * 1.01
    frame["adjusted_low"] = frame["adjusted_close"] * 0.98
    frame["opening_gap"] = 0.01
    frame["intraday_range"] = 0.03
    frame["close_location"] = 2.0 / 3.0

    result = analyze_market(frame)
    latest = result["current_rankings"][0]

    assert latest["opening_gap"] == pytest.approx(0.01)
    assert latest["intraday_range"] == pytest.approx(0.03)
    assert latest["close_location"] == pytest.approx(2.0 / 3.0)
    assert result["next_day_hypotheses"]["data_scope"]["ohlc"]["status"] == "AVAILABLE"
    features = compute_features(frame)
    assert not any(
        column.startswith("score_component_opening_gap")
        or column.startswith("score_component_intraday_range")
        or column.startswith("score_component_close_location")
        for column in features.columns
    )


def test_future_perturbation_cannot_change_past_features_or_states() -> None:
    frame = _market_frame(periods=220, transition=True)
    cutoff = pd.Timestamp(sorted(frame["date"].unique())[170])
    changed = frame.copy()
    future_xle = (changed["date"] > cutoff) & (changed["symbol"] == "XLE")
    changed.loc[future_xle, "adjusted_close"] *= 4.0
    changed.loc[future_xle, "volume"] *= 8.0

    base_features = compute_features(frame)
    changed_features = compute_features(changed)
    trailing_columns = [
        column for column in base_features.columns if not column.startswith("forward_")
    ]
    base_past = base_features.loc[
        base_features["date"] <= cutoff,
        trailing_columns,
    ].reset_index(drop=True)
    changed_past = changed_features.loc[
        changed_features["date"] <= cutoff,
        trailing_columns,
    ].reset_index(drop=True)
    assert_frame_equal(base_past, changed_past)


def test_reconstructs_leadership_transition_episode_and_handoff() -> None:
    result = analyze_market(_market_frame(transition=True))
    episodes = result["episodes"]

    xlk_closed = [
        episode
        for episode in episodes
        if episode["symbol"] == "XLK" and episode["termination_reason"] == "EXIT_RANK_PERSISTENCE"
    ]
    xle_confirmed = [episode for episode in episodes if episode["symbol"] == "XLE"]
    assert xlk_closed
    assert xle_confirmed
    assert xlk_closed[-1]["signal_start_date"] <= xlk_closed[-1]["confirmed_date"]
    assert xlk_closed[-1]["duration_sessions"] > 0
    assert any(
        handoff["predecessor_symbol"] == "XLK" and handoff["successor_symbol"] == "XLE"
        for handoff in result["handoffs"]
    )


def test_forward_labels_are_separate_from_score_and_aggregated() -> None:
    frame = _market_frame(periods=220)
    features = compute_features(frame)
    score_inputs = {column for column in features.columns if column.startswith("score_component_")}
    assert score_inputs
    assert not any(column.startswith("forward_") for column in score_inputs)

    comparison_date = sorted(features["date"].unique())[-30]
    future_label = features.loc[
        (features["date"] == comparison_date) & (features["symbol"] == "XLK"),
        "forward_relative_return_20",
    ].iloc[0]
    assert pd.notna(future_label)

    outcomes = analyze_market(frame)["forward_outcomes"]
    assert len(outcomes) == 4 * len(FORWARD_HORIZONS)
    assert {outcome["horizon_sessions"] for outcome in outcomes} == set(FORWARD_HORIZONS)
    assert all(outcome["sample_size"] >= 0 for outcome in outcomes)


def test_incomplete_component_blocks_the_entire_cross_section_and_closes_episode() -> None:
    frame = _market_frame(periods=300, transition=True)
    dates = sorted(frame["date"].unique())
    frame.loc[
        (frame["symbol"] == "XLC") & (frame["date"] >= dates[200]),
        "volume",
    ] = 0.0

    features = compute_features(frame)
    latest = features.loc[features["date"] == features["date"].max()]
    assert latest["rotation_score"].isna().all()
    assert latest["rank"].isna().all()
    assert set(latest["state"]) == {"NOT_EVALUATED"}

    result = analyze_market(frame)
    assert result["data_quality"]["status"] == "INCOMPLETE"
    assert result["data_quality"]["latest_sector_score_coverage"] == 0
    assert any(
        episode["termination_reason"] == "DATA_INTERRUPTION" for episode in result["episodes"]
    )


def test_handoff_excludes_a_successor_that_exited_before_predecessor() -> None:
    dates = pd.Index(pd.bdate_range("2026-01-02", periods=12))
    episodes = [
        {
            "symbol": "XLK",
            "confirmed_date": dates[1],
            "end_date": dates[7],
        },
        {
            "symbol": "XLF",
            "confirmed_date": dates[3],
            "end_date": dates[6],
        },
        {
            "symbol": "XLE",
            "confirmed_date": dates[8],
            "end_date": None,
        },
    ]

    handoffs = analysis_module._handoff_records(episodes, dates)
    assert any(
        item["predecessor_symbol"] == "XLK" and item["successor_symbol"] == "XLE"
        for item in handoffs
    )
    assert not any(
        item["predecessor_symbol"] == "XLK" and item["successor_symbol"] == "XLF"
        for item in handoffs
    )


@pytest.mark.parametrize(
    ("mutator", "match"),
    [
        (
            lambda frame: frame.loc[frame["symbol"] != "UUP"].copy(),
            "missing required symbols",
        ),
        (
            lambda frame: frame.assign(
                adjusted_close=np.where(frame.index == 0, -1.0, frame["adjusted_close"])
            ),
            "adjusted_close values must be positive",
        ),
        (
            lambda frame: pd.concat([frame, frame.iloc[[0]]], ignore_index=True),
            "duplicate date/symbol",
        ),
    ],
)
def test_invalid_market_data_is_rejected(
    mutator: Callable[[pd.DataFrame], pd.DataFrame],
    match: str,
) -> None:
    frame = _market_frame(periods=80)
    invalid = mutator(frame)
    with pytest.raises(ValueError, match=match):
        compute_features(invalid)
