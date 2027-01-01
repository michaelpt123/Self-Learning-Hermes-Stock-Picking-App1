from __future__ import annotations

import json

import numpy as np
import pandas as pd

from mrie.mvp.backtest import (
    DEFAULT_POLICY,
    build_precursor_alerts,
    evaluate_rotation_precursors,
    label_realized_rotation_events,
    match_alerts_to_events,
)
from mrie.mvp.config import EVENT_HORIZON, SECTORS


def _feature_frame(periods: int = 120) -> pd.DataFrame:
    dates = pd.bdate_range("2025-01-02", periods=periods)
    rows: list[dict[str, object]] = []
    for date_index, date_value in enumerate(dates):
        for symbol_index, symbol in enumerate(SECTORS):
            forward_value: float | None
            if date_index + EVENT_HORIZON >= periods:
                forward_value = None
            else:
                forward_value = -1.0 - symbol_index / 10.0
            rows.append(
                {
                    "date": date_value,
                    "symbol": symbol,
                    "state": "NEUTRAL",
                    "rank": symbol_index + 1,
                    "score_change_5": -1.0,
                    "momentum_acceleration": -1.0,
                    "relative_strength_5": -1.0,
                    "relative_strength_20": 10.0 - symbol_index,
                    "trend": -1.0,
                    "volume_confirmation": -1.0,
                    f"forward_relative_return_{EVENT_HORIZON}": forward_value,
                    f"forward_return_{EVENT_HORIZON}": forward_value,
                }
            )
    return pd.DataFrame(rows)


def _set_event(
    frame: pd.DataFrame,
    symbol: str,
    start_position: int,
    sessions: int = 3,
) -> None:
    dates = sorted(frame["date"].unique())
    selected_dates = set(dates[start_position : start_position + sessions])
    frame.loc[
        (frame["symbol"] == symbol) & frame["date"].isin(selected_dates),
        f"forward_relative_return_{EVENT_HORIZON}",
    ] = 5.0
    frame.loc[
        (frame["symbol"] == symbol) & frame["date"].isin(selected_dates),
        f"forward_return_{EVENT_HORIZON}",
    ] = 4.0


def _set_alert(frame: pd.DataFrame, symbol: str, positions: list[int]) -> None:
    dates = sorted(frame["date"].unique())
    selected_dates = {dates[position] for position in positions}
    mask = (frame["symbol"] == symbol) & frame["date"].isin(selected_dates)
    frame.loc[mask, "state"] = "EMERGING"
    frame.loc[mask, "rank"] = 4
    frame.loc[mask, "score_change_5"] = 3.0
    frame.loc[mask, "momentum_acceleration"] = 2.0


def _two_event_case() -> pd.DataFrame:
    frame = _feature_frame()
    _set_event(frame, "XLE", 40)
    _set_event(frame, "XLV", 65)
    _set_alert(frame, "XLE", [30, 31, 34])
    _set_alert(frame, "XLF", [50])
    _set_alert(frame, "XLI", [105])
    return frame


def test_event_metrics_recall_precision_false_alarms_and_lead_time() -> None:
    result = evaluate_rotation_precursors(_two_event_case())
    summary = result["summary"]

    assert summary["eligible_events"] == 2
    assert summary["matched_events"] == 1
    assert summary["missed_events"] == 1
    assert summary["recall"] == 0.5
    assert summary["eligible_alerts"] == 2
    assert summary["matched_alerts"] == 1
    assert summary["false_alarms"] == 1
    assert summary["precision"] == 0.5
    assert summary["false_alarm_rate"] == 0.5
    assert summary["tail_alerts_censored"] == 1
    assert summary["lead_time_sessions"] == {
        "sample_size": 1,
        "mean": 10.0,
        "median": 10.0,
        "minimum": 10,
        "maximum": 10,
    }
    assert len(result["matches"]) == 1
    assert result["matches"][0]["symbol"] == "XLE"
    assert result["matches"][0]["lead_time_sessions"] == 10
    json.dumps(result, allow_nan=False)


def test_event_labels_are_independent_of_score_state_and_precursors() -> None:
    frame = _two_event_case()
    expected = label_realized_rotation_events(frame)
    changed = frame.copy()
    changed["state"] = "LEADING"
    changed["rank"] = 11
    changed["score_change_5"] = 999.0
    changed["momentum_acceleration"] = -999.0

    assert label_realized_rotation_events(changed) == expected


def test_alerts_are_independent_of_forward_labels() -> None:
    frame = _two_event_case()
    expected = build_precursor_alerts(frame)
    changed = frame.copy()
    changed[f"forward_relative_return_{EVENT_HORIZON}"] = np.linspace(
        -100.0,
        100.0,
        len(changed),
    )

    assert build_precursor_alerts(changed) == expected


def test_incomplete_forward_cross_section_breaks_event_persistence() -> None:
    frame = _feature_frame()
    _set_event(frame, "XLE", 40)
    dates = sorted(frame["date"].unique())
    frame.loc[
        (frame["date"] == dates[41]) & (frame["symbol"] == "XLC"),
        f"forward_relative_return_{EVENT_HORIZON}",
    ] = np.nan

    events = label_realized_rotation_events(frame)
    assert not any(event["symbol"] == "XLE" for event in events)


def test_alert_streaks_and_cooldown_are_collapsed_deterministically() -> None:
    frame = _feature_frame()
    _set_alert(frame, "XLK", [30, 31, 34, 42])

    alerts = [alert for alert in build_precursor_alerts(frame) if alert["symbol"] == "XLK"]
    assert len(alerts) == 2
    assert alerts[0]["signal_sessions"] == 3
    assert alerts[1]["signal_sessions"] == 1


def test_matching_is_strictly_prior_same_symbol_and_one_to_one() -> None:
    dates = pd.bdate_range("2025-01-02", periods=100)
    alerts = [
        {
            "alert_id": "a1",
            "symbol": "XLK",
            "alert_date": dates[30].date().isoformat(),
        },
        {
            "alert_id": "a2",
            "symbol": "XLK",
            "alert_date": dates[35].date().isoformat(),
        },
        {
            "alert_id": "wrong-sector",
            "symbol": "XLF",
            "alert_date": dates[37].date().isoformat(),
        },
        {
            "alert_id": "same-day",
            "symbol": "XLK",
            "alert_date": dates[40].date().isoformat(),
        },
    ]
    events = [
        {
            "event_id": "e1",
            "symbol": "XLK",
            "event_date": dates[40].date().isoformat(),
        },
        {
            "event_id": "e2",
            "symbol": "XLK",
            "event_date": dates[45].date().isoformat(),
        },
    ]

    result = match_alerts_to_events(alerts, events, dates, dates[:80])
    assert [(match["alert_id"], match["event_id"]) for match in result["matches"]] == [
        ("a1", "e1"),
        ("a2", "e2"),
    ]
    assert all(match["lead_time_sessions"] == 10 for match in result["matches"])
    same_day = next(alert for alert in result["alerts"] if alert["alert_id"] == "same-day")
    assert same_day["match_status"] == "FALSE_ALARM"


def test_early_events_and_tail_alerts_are_not_scored_as_failures() -> None:
    dates = pd.bdate_range("2025-01-02", periods=100)
    events = [
        {"event_id": "early", "symbol": "XLK", "event_date": dates[5].date().isoformat()},
        {"event_id": "eligible", "symbol": "XLE", "event_date": dates[50].date().isoformat()},
    ]
    alerts = [
        {"alert_id": "warmup", "symbol": "XLK", "alert_date": dates[5].date().isoformat()},
        {"alert_id": "tail", "symbol": "XLI", "alert_date": dates[75].date().isoformat()},
    ]

    result = match_alerts_to_events(alerts, events, dates, dates[:80])
    assert result["events"][0]["eligibility"] == "EARLY_EVENT"
    assert result["events"][0]["match_status"] == "NOT_EVALUATED"
    assert result["alerts"][0]["eligibility"] == "WARMUP_EXCLUDED"
    assert result["alerts"][1]["eligibility"] == "TAIL_CENSORED"
    assert all(alert["match_status"] == "NOT_EVALUATED" for alert in result["alerts"])


def test_empty_denominators_are_none_and_yearly_counts_reconcile() -> None:
    empty_result = evaluate_rotation_precursors(_feature_frame())
    empty_summary = empty_result["summary"]
    assert empty_summary["recall"] is None
    assert empty_summary["precision"] is None
    assert empty_summary["false_alarm_rate"] is None
    assert empty_summary["recall_wilson_95"] is None
    assert empty_summary["precision_wilson_95"] is None
    json.dumps(empty_result, allow_nan=False)

    result = evaluate_rotation_precursors(_two_event_case())
    cohorts = result["yearly_cohorts"]
    summary = result["summary"]
    for key in (
        "eligible_events",
        "matched_events",
        "missed_events",
        "eligible_alerts",
        "matched_alerts",
        "false_alarms",
    ):
        assert sum(cohort[key] for cohort in cohorts) == summary[key]


def test_policy_and_records_are_inspectable() -> None:
    result = evaluate_rotation_precursors(_two_event_case())

    assert result["policy"]["version"] == DEFAULT_POLICY.version
    assert result["policy"]["event_horizon"] == EVENT_HORIZON
    assert all("eligibility" in event and "match_status" in event for event in result["events"])
    assert all("eligibility" in alert and "match_status" in alert for alert in result["alerts"])
    assert result["summary"]["recall_wilson_95"]["low"] < 0.5
    assert result["summary"]["recall_wilson_95"]["high"] > 0.5
    assert result["summary"]["eligible_sector_day_windows"] > 0
    assert result["summary"]["sector_day_windows_with_future_event"] > 0
    assert result["summary"]["sector_day_event_window_rate"] > 0.0
    assert result["summary"]["precision_lift_vs_sector_day_base"] > 0.0
