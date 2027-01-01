from __future__ import annotations

import json
from datetime import date, timedelta

import pandas as pd

from mrie.mvp.config import BENCHMARK, SECTORS
from mrie.mvp.next_day import NextDayPolicy, build_next_day_hypotheses
from mrie.mvp.validation import ValidationPolicy
from mrie.sources.calendar import xnys_sessions


def _feature_frame(*, periods: int = 45, end: str = "2026-11-23") -> pd.DataFrame:
    end_date = date.fromisoformat(end)
    sessions = xnys_sessions(end_date - timedelta(days=periods * 3), end_date)
    dates = pd.DatetimeIndex(session.session_date for session in sessions[-periods:])
    rows: list[dict[str, object]] = []
    prices = {symbol: 100.0 for symbol in SECTORS}
    benchmark = 100.0
    for session, session_date in enumerate(dates):
        for index, symbol in enumerate(SECTORS):
            if symbol == "XLV":
                directional = session % 4 != 3
                rank = 2 if directional else 6
                values = (2.0, 0.5, 1.0, 0.2, 3.0) if directional else (0.0,) * 5
            elif symbol == "XLK":
                directional = session % 4 != 3
                rank = 10 if directional else 6
                values = (-2.0, -0.5, -1.0, -0.2, -3.0) if directional else (0.0,) * 5
            else:
                rank = 4 + (index % 5)
                values = (0.0, 0.0, 0.0, 0.0, 0.0)
            rows.append(
                {
                    "date": session_date,
                    "symbol": symbol,
                    "adjusted_close": prices[symbol],
                    "benchmark_close": benchmark,
                    "rank": rank,
                    "relative_strength_5": values[0],
                    "momentum_acceleration": values[1],
                    "trend": values[2],
                    "volume_confirmation": values[3],
                    "score_change_5": values[4],
                    # Forward fields are deliberately ignored by the live engine.
                    "forward_return_3": 999.0,
                }
            )
        bullish_session = session % 4 != 3
        prices["XLV"] *= 1.01 if bullish_session else 0.99
        prices["XLK"] *= 0.99 if bullish_session else 1.01
        for symbol in SECTORS:
            if symbol not in {"XLV", "XLK"}:
                prices[symbol] *= 1.001
        benchmark *= 1.001
    return pd.DataFrame(rows)


def _ohlc_frame(features: pd.DataFrame, *, reverse_directional: bool = False) -> pd.DataFrame:
    dates = sorted(pd.to_datetime(features["date"]).unique())
    rows: list[dict[str, object]] = []
    for session_date in dates:
        rows.append(
            {
                "date": session_date,
                "symbol": BENCHMARK,
                "adjusted_open": 100.0,
                "adjusted_close": 100.1,
            }
        )
        for symbol in SECTORS:
            if reverse_directional:
                close = 99.0 if symbol == "XLV" else 101.0 if symbol == "XLK" else 100.1
            else:
                close = 101.0 if symbol == "XLV" else 99.0 if symbol == "XLK" else 100.1
            rows.append(
                {
                    "date": session_date,
                    "symbol": symbol,
                    "adjusted_open": 100.0,
                    "adjusted_close": close,
                }
            )
    return pd.DataFrame(rows)


def _hypothesis(result: dict[str, object], symbol: str) -> dict[str, object]:
    hypotheses = result["live_hypotheses"]
    assert isinstance(hypotheses, list)
    return next(item for item in hypotheses if item["symbol"] == symbol)


def test_names_exact_next_xnys_session_and_emits_json_safe_hypotheses() -> None:
    result = build_next_day_hypotheses(_feature_frame(end="2026-11-25"))

    # Thanksgiving 2026 is Thursday 26 November; the next XNYS session is Friday.
    assert result["target_session"]["session_date"] == "2026-11-27"
    assert result["target_session"]["is_early_close"] is True
    assert "reduced session hours" in result["target_session"]["comparability_warning"]
    assert result["headline"]["status"] == "NO_CLEAR_SETUP"
    assert result["headline"]["scenario"] == "MIXED_OR_FLAT"
    assert result["target_session"]["early_close_specific_validation"] == "NOT_AVAILABLE"
    assert result["historical_evaluation"]["status"] == ("RETROSPECTIVE_ONLY_NO_UNTOUCHED_HOLDOUT")
    assert all(
        item["status"] == "EXPLORATORY_EARLY_CLOSE"
        for item in result["live_hypotheses"]
        if item["scenario"] in {"BULLISH", "BEARISH"}
    )
    assert result["chronological_research"]["status"] == "INSUFFICIENT_HISTORY"
    assert result["chronological_research"]["used_to_alter_live_confidence"] is False
    json.dumps(result, allow_nan=False)


def test_directional_rules_have_raw_denominators_and_unvalidated_confidence() -> None:
    result = build_next_day_hypotheses(_feature_frame())
    xlv = _hypothesis(result, "XLV")
    xlk = _hypothesis(result, "XLK")

    assert xlv["scenario"] == "BULLISH"
    assert xlv["status"] == "WORKING_HYPOTHESIS"
    assert xlv["confidence"]["label"] == "UNVALIDATED"
    assert xlv["confidence"]["raw_denominator"] == 33
    assert "estimated_probability_pct" not in xlv["confidence"]
    assert xlk["scenario"] == "BEARISH"
    assert xlk["status"] == "WORKING_HYPOTHESIS"
    bullish = xlv["historical_calibration_reference"]["close_to_close_pooled"]
    bearish = xlk["historical_calibration_reference"]["close_to_close_pooled"]
    assert bullish["raw_denominator"] == 33
    assert bullish["raw_successes"] == 33
    assert bearish["raw_denominator"] == 33
    assert bearish["raw_successes"] == 33


def test_missing_ohlc_is_safe_and_does_not_claim_capturable_return() -> None:
    result = build_next_day_hypotheses(_feature_frame())
    xlv = _hypothesis(result, "XLV")

    assert result["data_scope"]["ohlc"]["status"] == "NOT_AVAILABLE"
    assert result["historical_evaluation"]["eligible_open_to_close_sector_sessions"] == 0
    assert xlv["confidence"]["calibration_basis"] == "CLOSE_TO_CLOSE_FORECAST_LABEL_ONLY"
    assert "cannot capture" in result["claim_boundary"]["execution_boundary"]
    assert "do not identify after-hours" in result["claim_boundary"]["after_hours_boundary"]


def test_explicit_ohlc_adds_separate_implementable_proxy_calibration() -> None:
    features = _feature_frame()
    result = build_next_day_hypotheses(features, market_frame=_ohlc_frame(features))
    xlv = _hypothesis(result, "XLV")

    assert result["data_scope"]["ohlc"]["status"] == "AVAILABLE"
    assert result["historical_evaluation"]["eligible_open_to_close_sector_sessions"] > 0
    assert xlv["confidence"]["calibration_basis"] == "NEXT_SESSION_OPEN_TO_CLOSE_PROXY"
    calibration = xlv["historical_calibration_reference"]["open_to_close_pooled"]
    assert calibration["raw_denominator"] == 33
    assert calibration["raw_successes"] == 33
    assert xlv["confidence"]["raw_denominator"] == 33


def test_future_rows_and_forward_columns_cannot_change_an_as_of_hypothesis() -> None:
    features = _feature_frame(periods=60, end="2026-12-16")
    as_of = pd.Timestamp(sorted(features["date"].unique())[44])
    first = build_next_day_hypotheses(features, as_of=as_of)

    changed = features.copy()
    future = changed["date"] > as_of
    changed.loc[future, "adjusted_close"] *= 10.0
    changed.loc[future, "benchmark_close"] *= 0.1
    changed.loc[:, "forward_return_3"] = -123456.0
    second = build_next_day_hypotheses(changed, as_of=as_of)

    assert first == second


def test_mixed_or_flat_small_cohort_abstains_with_no_clear_setup() -> None:
    mixed = _feature_frame(periods=10)
    for column in (
        "relative_strength_5",
        "momentum_acceleration",
        "trend",
        "volume_confirmation",
        "score_change_5",
    ):
        mixed[column] = 0.0
    mixed["rank"] = 6

    result = build_next_day_hypotheses(
        mixed,
        policy=NextDayPolicy(minimum_calibration_observations=30),
    )

    assert result["headline"]["status"] == "NO_CLEAR_SETUP"
    assert all(item["status"] == "NO_CLEAR_SETUP" for item in result["live_hypotheses"])
    assert all(item["scenario"] == "MIXED_OR_FLAT" for item in result["live_hypotheses"])


def test_missing_whole_xnys_session_censors_t2_transition() -> None:
    complete = _feature_frame()
    complete_result = build_next_day_hypotheses(complete)
    dates = sorted(pd.to_datetime(complete["date"]).unique())
    missing_date = dates[len(dates) // 2]
    with_gap = complete.loc[complete["date"] != missing_date].copy()

    gap_result = build_next_day_hypotheses(with_gap)
    complete_eligible = complete_result["historical_evaluation"][
        "eligible_close_to_close_sector_sessions"
    ]
    gap_evaluation = gap_result["historical_evaluation"]

    assert gap_evaluation["calendar_gap_censoring"]["status"] == (
        "CENSORED_NONCONSECUTIVE_TRANSITIONS"
    )
    assert gap_evaluation["calendar_gap_censoring"]["censored_sector_transitions"] == len(SECTORS)
    assert gap_evaluation["eligible_close_to_close_sector_sessions"] == (
        complete_eligible - 2 * len(SECTORS)
    )


def test_executes_purged_chronological_folds_and_exposed_terminal_window() -> None:
    features = _feature_frame(periods=90)
    validation_policy = ValidationPolicy(
        forecast_horizon=1,
        min_train_sessions=20,
        validation_sessions=10,
        holdout_sessions=20,
        min_development_folds=3,
    )

    result = build_next_day_hypotheses(
        features,
        policy=NextDayPolicy(minimum_calibration_observations=10),
        validation_policy=validation_policy,
    )
    research = result["chronological_research"]

    assert research["status"] == "EXECUTED"
    assert research["epistemic_label"] == "RETROSPECTIVE_RESEARCH_ONLY"
    assert research["used_to_alter_live_confidence"] is False
    serialized_research = json.dumps(research, allow_nan=False)
    assert "LOCKED_UNTOUCHED" not in serialized_research
    assert research["plan"]["holdout"]["status"] == ("TERMINAL_WINDOW_EXPOSED_NOT_UNTOUCHED")
    assert len(research["development_folds"]) == 4
    assert all(
        fold["epistemic_label"] == "RETROSPECTIVE_RESEARCH_ONLY"
        and fold["one_session_purge"]["sample_size"] == 1
        and fold["metrics"]["forecast_close_to_close"]["status"] == "AVAILABLE"
        and fold["metrics"]["forecast_close_to_close"]["outcomes_available"] > 0
        and fold["metrics"]["forecast_close_to_close"]["lift_vs_training_symbol_specific_baseline"]
        is not None
        for fold in research["development_folds"]
    )
    terminal = research["terminal_window"]
    assert terminal["epistemic_label"] == "TERMINAL_WINDOW_EXPOSED_NOT_UNTOUCHED"
    assert terminal["one_session_boundary_purge"]["sample_size"] == 1
    terminal_metrics = terminal["metrics"]["forecast_close_to_close"]
    assert terminal_metrics["selected_days"] > 0
    assert terminal_metrics["outcomes_available"] > 0
    assert terminal_metrics["hit_rate_pct"] is not None
    assert terminal_metrics["lift_vs_training_symbol_specific_baseline"] is not None
    assert terminal_metrics["symbol_specific_breakdown"]


def test_chronological_fold_uses_open_proxy_gate_when_ohlc_exists() -> None:
    features = _feature_frame(periods=90)
    validation_policy = ValidationPolicy(
        forecast_horizon=1,
        min_train_sessions=20,
        validation_sessions=10,
        holdout_sessions=20,
        min_development_folds=3,
    )

    result = build_next_day_hypotheses(
        features,
        market_frame=_ohlc_frame(features, reverse_directional=True),
        policy=NextDayPolicy(minimum_calibration_observations=10),
        validation_policy=validation_policy,
    )
    research = result["chronological_research"]

    assert result["headline"]["status"] == "NO_CLEAR_SETUP"
    assert all(
        fold["metrics"]["selected_headline_days"] == 0
        and fold["metrics"]["evidence_gate_abstention_days"] > 0
        for fold in research["development_folds"]
    )
    assert research["terminal_window"]["metrics"]["selected_headline_days"] == 0


def test_pooled_success_cannot_promote_a_failing_target_symbol() -> None:
    features = _feature_frame()
    dates = sorted(pd.to_datetime(features["date"]).unique())
    for session, session_date in enumerate(dates):
        xlv = (features["date"] == session_date) & (features["symbol"] == "XLV")
        features.loc[xlv, "adjusted_close"] = 100.0 * 0.99**session

        xly = (features["date"] == session_date) & (features["symbol"] == "XLY")
        features.loc[xly, "adjusted_close"] = 100.0 * 1.02**session
        features.loc[xly, "rank"] = 3
        features.loc[xly, "relative_strength_5"] = 2.0
        features.loc[xly, "momentum_acceleration"] = 0.5
        features.loc[xly, "trend"] = 1.0
        features.loc[xly, "volume_confirmation"] = 0.2
        features.loc[xly, "score_change_5"] = 3.0

    result = build_next_day_hypotheses(features)
    xlv_hypothesis = _hypothesis(result, "XLV")
    pooled = xlv_hypothesis["historical_calibration_reference"]["close_to_close_pooled"]
    symbol_only = xlv_hypothesis["historical_calibration_reference"]["close_to_close_symbol_only"]

    assert pooled["raw_successes"] > 0
    assert symbol_only["raw_successes"] == 0
    assert xlv_hypothesis["status"] == "EXPLORATORY_LEAN"
    assert xlv_hypothesis["confidence"]["label"] == "WEAK"
