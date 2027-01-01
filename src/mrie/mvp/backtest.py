"""Retrospective event-detection evaluation for MRIE rotation precursors.

This module evaluates whether the dashboard's historical ``Rising`` alerts
preceded independently labelled, forward-realized relative-leadership events.
It is not a portfolio simulation and does not calculate P&L.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass
from math import isfinite, sqrt

import numpy as np
import pandas as pd  # type: ignore[import-untyped]

from mrie.mvp.config import (
    ALERT_COOLDOWN,
    BACKTEST_POLICY_VERSION,
    EVENT_HORIZON,
    EVENT_MIN_RELATIVE_RETURN,
    EVENT_PERSISTENCE,
    EVENT_PRIOR_LOOKBACK,
    EVENT_TOP_K,
    PRECURSOR_DAILY_LIMIT,
    PRECURSOR_MAX_LEAD,
    PRECURSOR_MIN_LEAD,
    SECTORS,
)

_SESSIONS_PER_YEAR = 252.0
_Z_95 = 1.959963984540054
_ALERT_COLUMNS = frozenset(
    {"date", "symbol", "state", "rank", "score_change_5", "momentum_acceleration"}
)


@dataclass(frozen=True, slots=True)
class BacktestPolicy:
    """Frozen policy for one reproducible event-detection evaluation."""

    version: str = BACKTEST_POLICY_VERSION
    event_horizon: int = EVENT_HORIZON
    event_prior_lookback: int = EVENT_PRIOR_LOOKBACK
    event_top_k: int = EVENT_TOP_K
    event_min_relative_return: float = EVENT_MIN_RELATIVE_RETURN
    event_persistence: int = EVENT_PERSISTENCE
    precursor_min_lead: int = PRECURSOR_MIN_LEAD
    precursor_max_lead: int = PRECURSOR_MAX_LEAD
    precursor_daily_limit: int = PRECURSOR_DAILY_LIMIT
    alert_cooldown: int = ALERT_COOLDOWN

    def validate(self) -> None:
        """Reject internally inconsistent or unsupported policy values."""
        if not self.version:
            raise ValueError("policy version must be non-empty")
        if self.event_horizon < 1:
            raise ValueError("event_horizon must be positive")
        if self.event_prior_lookback < 1:
            raise ValueError("event_prior_lookback must be positive")
        if not 1 <= self.event_top_k <= len(SECTORS):
            raise ValueError("event_top_k must fit inside the sector universe")
        if not isfinite(self.event_min_relative_return):
            raise ValueError("event_min_relative_return must be finite")
        if self.event_persistence < 1:
            raise ValueError("event_persistence must be positive")
        if self.precursor_min_lead < 1:
            raise ValueError("precursor_min_lead must be at least one session")
        if self.precursor_max_lead < self.precursor_min_lead:
            raise ValueError("precursor_max_lead must not precede precursor_min_lead")
        if not 1 <= self.precursor_daily_limit <= len(SECTORS):
            raise ValueError("precursor_daily_limit must fit inside the sector universe")
        if self.alert_cooldown < 0:
            raise ValueError("alert_cooldown must be non-negative")


DEFAULT_POLICY = BacktestPolicy()


def _normalize_features(features: pd.DataFrame, required: frozenset[str]) -> pd.DataFrame:
    if not isinstance(features, pd.DataFrame):
        raise TypeError("features must be a pandas DataFrame")
    missing = sorted(required.difference(features.columns))
    if missing:
        raise ValueError(f"features are missing required columns: {', '.join(missing)}")
    if features.empty:
        raise ValueError("features are empty")

    data = features.copy()
    try:
        data["date"] = pd.to_datetime(data["date"], errors="raise", utc=True).dt.tz_localize(None)
    except (TypeError, ValueError) as exc:
        raise ValueError("feature dates must be valid timestamps") from exc
    data["date"] = data["date"].dt.normalize()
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
    return data.sort_values(["date", "symbol"], kind="mergesort").reset_index(drop=True)


def _session_dates(features: pd.DataFrame) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(sorted(pd.Timestamp(value) for value in features["date"].unique()))


def _event_label_table(
    features: pd.DataFrame,
    policy: BacktestPolicy,
) -> tuple[pd.DataFrame, pd.DatetimeIndex]:
    """Build future-only realized ranks and qualifications."""
    policy.validate()
    relative_column = f"forward_relative_return_{policy.event_horizon}"
    absolute_column = f"forward_return_{policy.event_horizon}"
    prior_column = f"relative_strength_{policy.event_prior_lookback}"
    required = frozenset({"date", "symbol", prior_column, relative_column, absolute_column})
    data = _normalize_features(features, required)
    for column in (prior_column, relative_column, absolute_column):
        try:
            data[column] = pd.to_numeric(data[column], errors="raise")
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{column} must be numeric when present") from exc
        finite_or_missing = data[column].isna() | np.isfinite(data[column].to_numpy(dtype=float))
        if not bool(finite_or_missing.all()):
            raise ValueError(f"{column} cannot contain infinite values")

    data["prior_relative_strength_rank"] = pd.Series(
        pd.NA,
        index=data.index,
        dtype="Int64",
    )
    data["realized_forward_rank"] = pd.Series(pd.NA, index=data.index, dtype="Int64")
    data["realized_event_qualified"] = False
    evaluable_dates: list[pd.Timestamp] = []
    expected = set(SECTORS)
    for date_value, group in data.groupby("date", sort=True):
        if len(group) != len(SECTORS) or set(group["symbol"]) != expected:
            continue
        if group[[prior_column, relative_column, absolute_column]].isna().any().any():
            continue
        prior_ordered = group.sort_values(
            [prior_column, "symbol"],
            ascending=[False, True],
            kind="mergesort",
        )
        prior_ranks = pd.Series(
            range(1, len(prior_ordered) + 1),
            index=prior_ordered.index,
            dtype="Int64",
        )
        data.loc[prior_ordered.index, "prior_relative_strength_rank"] = prior_ranks
        forward_ordered = group.sort_values(
            [relative_column, "symbol"],
            ascending=[False, True],
            kind="mergesort",
        )
        forward_ranks = pd.Series(
            range(1, len(forward_ordered) + 1),
            index=forward_ordered.index,
            dtype="Int64",
        )
        data.loc[forward_ordered.index, "realized_forward_rank"] = forward_ranks
        qualified = (
            (prior_ranks.reindex(forward_ordered.index) > policy.event_top_k)
            & (forward_ranks <= policy.event_top_k)
            & (forward_ordered[relative_column] > policy.event_min_relative_return)
            & (forward_ordered[absolute_column] > 0.0)
        )
        data.loc[forward_ordered.index, "realized_event_qualified"] = qualified.to_numpy()
        evaluable_dates.append(pd.Timestamp(date_value))
    return data, pd.DatetimeIndex(evaluable_dates)


def _append_event(
    events: list[dict[str, object]],
    run: list[pd.Series],
    session_positions: Mapping[pd.Timestamp, int],
    policy: BacktestPolicy,
) -> None:
    if len(run) < policy.event_persistence:
        return
    first = run[0]
    confirmation = run[policy.event_persistence - 1]
    last = run[-1]
    event_date = pd.Timestamp(first["date"])
    event_id = f"event:{first['symbol']}:{event_date.date().isoformat()}"
    events.append(
        {
            "event_id": event_id,
            "symbol": str(first["symbol"]),
            "event_date": event_date.date().isoformat(),
            "label_confirmation_date": pd.Timestamp(confirmation["date"]).date().isoformat(),
            "event_end_date": pd.Timestamp(last["date"]).date().isoformat(),
            "qualification_sessions": len(run),
            "prior_relative_strength_rank_at_onset": int(first["prior_relative_strength_rank"]),
            "realized_forward_rank_at_onset": int(first["realized_forward_rank"]),
            f"forward_relative_return_{policy.event_horizon}_at_onset": float(
                first[f"forward_relative_return_{policy.event_horizon}"]
            ),
            f"forward_return_{policy.event_horizon}_at_onset": float(
                first[f"forward_return_{policy.event_horizon}"]
            ),
            "eligible_for_recall": (session_positions[event_date] >= policy.precursor_max_lead),
        }
    )


def label_realized_rotation_events(
    features: pd.DataFrame,
    policy: BacktestPolicy = DEFAULT_POLICY,
) -> list[dict[str, object]]:
    """Label independent forward-realized rotation-event episodes.

    An event begins when a sector outside the trailing relative-strength top
    three enters the forward relative-return top three with positive absolute
    and relative forward returns for a persistent run.  Score, state, and
    precursor columns are not read here.
    """
    table, _ = _event_label_table(features, policy)
    dates = _session_dates(table)
    positions = {pd.Timestamp(value): index for index, value in enumerate(dates)}
    events: list[dict[str, object]] = []
    for symbol in SECTORS:
        symbol_rows = table.loc[table["symbol"] == symbol].set_index("date")
        run: list[pd.Series] = []
        for date_value in dates:
            if date_value not in symbol_rows.index:
                _append_event(events, run, positions, policy)
                run = []
                continue
            row = symbol_rows.loc[date_value]
            if bool(row["realized_event_qualified"]):
                run.append(pd.concat([pd.Series({"date": date_value}), row]))
            else:
                _append_event(events, run, positions, policy)
                run = []
        _append_event(events, run, positions, policy)
    return sorted(events, key=lambda row: (str(row["event_date"]), str(row["symbol"])))


def _number_or_default(value: object, default: float) -> float:
    if value is None or pd.isna(value):
        return default
    number = float(str(value))
    return number if isfinite(number) else default


def _daily_rising_symbols(group: pd.DataFrame, policy: BacktestPolicy) -> list[str]:
    if len(group) != len(SECTORS) or set(group["symbol"]) != set(SECTORS):
        return []
    candidates: list[tuple[float, float, str]] = []
    for _, row in group.iterrows():
        state = str(row["state"] or "").strip().upper().replace(" ", "_")
        if state in {"LEADING", "CO_LEADING"}:
            continue
        change = _number_or_default(row["score_change_5"], 0.0)
        acceleration = _number_or_default(row["momentum_acceleration"], 0.0)
        if state != "EMERGING" and not (change > 0.0 and acceleration > 0.0):
            continue
        rank = _number_or_default(row["rank"], float("inf"))
        candidates.append((-change, rank, str(row["symbol"])))
    candidates.sort()
    return [item[2] for item in candidates[: policy.precursor_daily_limit]]


def _append_alert(
    alerts: list[dict[str, object]],
    symbol: str,
    selected_dates: list[pd.Timestamp],
) -> None:
    if not selected_dates:
        return
    start = selected_dates[0]
    end = selected_dates[-1]
    alerts.append(
        {
            "alert_id": f"alert:{symbol}:{start.date().isoformat()}",
            "symbol": symbol,
            "alert_date": start.date().isoformat(),
            "alert_end_date": end.date().isoformat(),
            "signal_sessions": len(selected_dates),
            "rule_id": "dashboard_rising_v1",
        }
    )


def build_precursor_alerts(
    features: pd.DataFrame,
    policy: BacktestPolicy = DEFAULT_POLICY,
) -> list[dict[str, object]]:
    """Reconstruct and de-duplicate the dashboard's historical Rising alerts."""
    policy.validate()
    data = _normalize_features(features, _ALERT_COLUMNS)
    for column in ("rank", "score_change_5", "momentum_acceleration"):
        try:
            data[column] = pd.to_numeric(data[column], errors="raise")
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{column} must be numeric when present") from exc

    dates = _session_dates(data)
    positions = {pd.Timestamp(value): index for index, value in enumerate(dates)}
    selected: dict[str, list[pd.Timestamp]] = {symbol: [] for symbol in SECTORS}
    for date_value, group in data.groupby("date", sort=True):
        for symbol in _daily_rising_symbols(group, policy):
            selected[symbol].append(pd.Timestamp(date_value))

    alerts: list[dict[str, object]] = []
    maximum_position_gap = policy.alert_cooldown + 1
    for symbol in SECTORS:
        cluster: list[pd.Timestamp] = []
        for date_value in selected[symbol]:
            if cluster and positions[date_value] - positions[cluster[-1]] > maximum_position_gap:
                _append_alert(alerts, symbol, cluster)
                cluster = []
            cluster.append(date_value)
        _append_alert(alerts, symbol, cluster)
    return sorted(alerts, key=lambda row: (str(row["alert_date"]), str(row["symbol"])))


def _iso_date(value: object, field: str) -> pd.Timestamp:
    try:
        timestamp = pd.Timestamp(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be date-like") from exc
    if pd.isna(timestamp):
        raise ValueError(f"{field} must be date-like")
    if timestamp.tzinfo is not None:
        timestamp = timestamp.tz_convert(None)
    return timestamp.normalize()


def match_alerts_to_events(
    alerts: Sequence[Mapping[str, object]],
    events: Sequence[Mapping[str, object]],
    session_dates: Iterable[object],
    label_evaluable_dates: Iterable[object],
    policy: BacktestPolicy = DEFAULT_POLICY,
) -> dict[str, list[dict[str, object]]]:
    """One-to-one match eligible prior alerts to same-sector realized events."""
    policy.validate()
    dates = pd.DatetimeIndex(sorted({_iso_date(value, "session date") for value in session_dates}))
    if dates.empty:
        raise ValueError("session_dates must not be empty")
    positions = {pd.Timestamp(value): index for index, value in enumerate(dates)}
    evaluable = pd.DatetimeIndex(
        sorted({_iso_date(value, "label evaluable date") for value in label_evaluable_dates})
    )
    if evaluable.empty:
        last_evaluable_position = -1
    else:
        unknown = set(evaluable).difference(positions)
        if unknown:
            raise ValueError("label_evaluable_dates must be session dates")
        last_evaluable_position = max(positions[pd.Timestamp(value)] for value in evaluable)

    event_rows = [dict(row) for row in events]
    alert_rows = [dict(row) for row in alerts]
    for event in event_rows:
        event_date = _iso_date(event.get("event_date"), "event_date")
        if event_date not in positions:
            raise ValueError("every event_date must be a session date")
        position = positions[event_date]
        event["eligibility"] = (
            "ELIGIBLE" if position >= policy.precursor_max_lead else "EARLY_EVENT"
        )
        event["match_status"] = "MISSED" if event["eligibility"] == "ELIGIBLE" else "NOT_EVALUATED"
        event["matched_alert_id"] = None
        event["lead_time_sessions"] = None

    for alert in alert_rows:
        alert_date = _iso_date(alert.get("alert_date"), "alert_date")
        if alert_date not in positions:
            raise ValueError("every alert_date must be a session date")
        position = positions[alert_date]
        if position < policy.precursor_max_lead:
            eligibility = "WARMUP_EXCLUDED"
        elif position + policy.precursor_max_lead > last_evaluable_position:
            eligibility = "TAIL_CENSORED"
        else:
            eligibility = "ELIGIBLE"
        alert["eligibility"] = eligibility
        alert["match_status"] = "FALSE_ALARM" if eligibility == "ELIGIBLE" else "NOT_EVALUATED"
        alert["matched_event_id"] = None
        alert["lead_time_sessions"] = None

    used_alerts: set[str] = set()
    matches: list[dict[str, object]] = []
    eligible_events = sorted(
        (row for row in event_rows if row["eligibility"] == "ELIGIBLE"),
        key=lambda row: (str(row["event_date"]), str(row["symbol"])),
    )
    for event in eligible_events:
        event_date = _iso_date(event["event_date"], "event_date")
        event_position = positions[event_date]
        candidates: list[tuple[int, str, dict[str, object]]] = []
        for alert in alert_rows:
            alert_id = str(alert.get("alert_id"))
            if alert["eligibility"] != "ELIGIBLE" or alert_id in used_alerts:
                continue
            if str(alert.get("symbol")) != str(event.get("symbol")):
                continue
            alert_date = _iso_date(alert["alert_date"], "alert_date")
            lead = event_position - positions[alert_date]
            if policy.precursor_min_lead <= lead <= policy.precursor_max_lead:
                # Earliest warning wins; the ID gives a deterministic final tie break.
                candidates.append((-lead, alert_id, alert))
        if not candidates:
            continue
        negative_lead, alert_id, alert = min(candidates, key=lambda item: (item[0], item[1]))
        lead = -negative_lead
        used_alerts.add(alert_id)
        event["match_status"] = "MATCHED"
        event["matched_alert_id"] = alert_id
        event["lead_time_sessions"] = lead
        alert["match_status"] = "MATCHED"
        alert["matched_event_id"] = event.get("event_id")
        alert["lead_time_sessions"] = lead
        matches.append(
            {
                "match_id": f"match:{alert_id}:{event.get('event_id')}",
                "symbol": str(event.get("symbol")),
                "alert_id": alert_id,
                "event_id": str(event.get("event_id")),
                "alert_date": str(alert["alert_date"]),
                "event_date": str(event["event_date"]),
                "lead_time_sessions": lead,
            }
        )
    event_rows.sort(key=lambda row: (str(row["event_date"]), str(row["symbol"])))
    alert_rows.sort(key=lambda row: (str(row["alert_date"]), str(row["symbol"])))
    matches.sort(key=lambda row: (str(row["event_date"]), str(row["symbol"])))
    return {"events": event_rows, "alerts": alert_rows, "matches": matches}


def _rate(numerator: int, denominator: int) -> float | None:
    return None if denominator == 0 else round(numerator / denominator, 6)


def _wilson_interval(successes: int, trials: int) -> dict[str, float] | None:
    if trials == 0:
        return None
    proportion = successes / trials
    z_squared = _Z_95**2
    denominator = 1.0 + z_squared / trials
    center = (proportion + z_squared / (2.0 * trials)) / denominator
    margin = (
        _Z_95
        * sqrt(proportion * (1.0 - proportion) / trials + z_squared / (4.0 * trials**2))
        / denominator
    )
    return {"low": round(max(0.0, center - margin), 6), "high": round(min(1.0, center + margin), 6)}


def _lead_summary(leads: list[int]) -> dict[str, float | int | None]:
    if not leads:
        return {"sample_size": 0, "mean": None, "median": None, "minimum": None, "maximum": None}
    values = np.asarray(leads, dtype=float)
    return {
        "sample_size": len(leads),
        "mean": round(float(values.mean()), 6),
        "median": round(float(np.median(values)), 6),
        "minimum": int(values.min()),
        "maximum": int(values.max()),
    }


def _metric_block(
    events: list[dict[str, object]], alerts: list[dict[str, object]]
) -> dict[str, object]:
    eligible_events = [row for row in events if row["eligibility"] == "ELIGIBLE"]
    matched_events = [row for row in eligible_events if row["match_status"] == "MATCHED"]
    eligible_alerts = [row for row in alerts if row["eligibility"] == "ELIGIBLE"]
    matched_alerts = [row for row in eligible_alerts if row["match_status"] == "MATCHED"]
    false_alerts = [row for row in eligible_alerts if row["match_status"] == "FALSE_ALARM"]
    leads = [int(float(str(row["lead_time_sessions"]))) for row in matched_events]
    return {
        "eligible_events": len(eligible_events),
        "matched_events": len(matched_events),
        "missed_events": len(eligible_events) - len(matched_events),
        "eligible_alerts": len(eligible_alerts),
        "matched_alerts": len(matched_alerts),
        "false_alarms": len(false_alerts),
        "recall": _rate(len(matched_events), len(eligible_events)),
        "recall_wilson_95": _wilson_interval(len(matched_events), len(eligible_events)),
        "precision": _rate(len(matched_alerts), len(eligible_alerts)),
        "precision_wilson_95": _wilson_interval(len(matched_alerts), len(eligible_alerts)),
        "false_alarm_rate": _rate(len(false_alerts), len(eligible_alerts)),
        "lead_time_sessions": _lead_summary(leads),
    }


def _yearly_cohorts(
    events: list[dict[str, object]],
    alerts: list[dict[str, object]],
) -> list[dict[str, object]]:
    event_years = {
        _iso_date(row["event_date"], "event_date").year
        for row in events
        if row["eligibility"] == "ELIGIBLE"
    }
    alert_years = {
        _iso_date(row["alert_date"], "alert_date").year
        for row in alerts
        if row["eligibility"] == "ELIGIBLE"
    }
    cohorts: list[dict[str, object]] = []
    for year in sorted(event_years | alert_years):
        year_events = [
            row
            for row in events
            if row["eligibility"] == "ELIGIBLE"
            and _iso_date(row["event_date"], "event_date").year == year
        ]
        year_alerts = [
            row
            for row in alerts
            if row["eligibility"] == "ELIGIBLE"
            and _iso_date(row["alert_date"], "alert_date").year == year
        ]
        cohorts.append({"year": year, **_metric_block(year_events, year_alerts)})
    return cohorts


def evaluate_one_session_precursor_flags(
    features: pd.DataFrame,
    events: Sequence[Mapping[str, object]],
    label_evaluable_dates: Iterable[object],
) -> list[dict[str, object]]:
    """Report fixed one-session-lead diagnostics for correlated candidate flags."""
    flag_columns = (
        "relative_strength_5",
        "relative_strength_20",
        "momentum_acceleration",
        "trend",
        "volume_confirmation",
        "score_change_5",
    )
    required = frozenset({"date", "symbol", *flag_columns})
    data = _normalize_features(features, required)
    for column in flag_columns:
        try:
            data[column] = pd.to_numeric(data[column], errors="raise")
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{column} must be numeric when present") from exc

    dates = _session_dates(data)
    positions = {pd.Timestamp(value): index for index, value in enumerate(dates)}
    evaluable = {_iso_date(value, "label evaluable date") for value in label_evaluable_dates}
    event_keys = {
        (str(event.get("symbol")), _iso_date(event.get("event_date"), "event_date"))
        for event in events
    }
    diagnostics: list[dict[str, object]] = []
    for column in flag_columns:
        eligible_rows = 0
        event_rows = 0
        flagged_rows = 0
        flagged_events = 0
        for _, row in data.loc[data[column].notna()].iterrows():
            date_value = pd.Timestamp(row["date"])
            next_position = positions[date_value] + 1
            if next_position >= len(dates):
                continue
            next_date = pd.Timestamp(dates[next_position])
            if next_date not in evaluable:
                continue
            eligible_rows += 1
            is_event = (str(row["symbol"]), next_date) in event_keys
            is_flagged = float(row[column]) > 0.0
            event_rows += int(is_event)
            flagged_rows += int(is_flagged)
            flagged_events += int(is_event and is_flagged)
        base_rate = _rate(event_rows, eligible_rows)
        precision = _rate(flagged_events, flagged_rows)
        lift = (
            None
            if precision is None or base_rate is None or base_rate == 0.0
            else round(precision / base_rate, 6)
        )
        diagnostics.append(
            {
                "flag": f"{column}>0",
                "lead_sessions": 1,
                "eligible_rows": eligible_rows,
                "event_rows": event_rows,
                "flagged_rows": flagged_rows,
                "flagged_events": flagged_events,
                "event_coverage": _rate(flagged_events, event_rows),
                "precision": precision,
                "base_event_rate": base_rate,
                "lift_vs_base": lift,
                "false_alarms": flagged_rows - flagged_events,
            }
        )
    return diagnostics


def evaluate_rotation_precursors(
    features: pd.DataFrame,
    policy: BacktestPolicy = DEFAULT_POLICY,
) -> dict[str, object]:
    """Evaluate the frozen Rising alert as an event detector, not a strategy."""
    policy.validate()
    event_table, evaluable_dates = _event_label_table(features, policy)
    events = label_realized_rotation_events(features, policy)
    alerts = build_precursor_alerts(features, policy)
    dates = _session_dates(event_table)
    matched = match_alerts_to_events(alerts, events, dates, evaluable_dates, policy)
    event_rows = matched["events"]
    alert_rows = matched["alerts"]
    summary = _metric_block(event_rows, alert_rows)

    warmup_alerts = sum(row["eligibility"] == "WARMUP_EXCLUDED" for row in alert_rows)
    censored_alerts = sum(row["eligibility"] == "TAIL_CENSORED" for row in alert_rows)
    early_events = sum(row["eligibility"] == "EARLY_EVENT" for row in event_rows)
    last_evaluable_position = (
        max(dates.get_loc(date_value) for date_value in evaluable_dates)
        if not evaluable_dates.empty
        else -1
    )
    evaluation_sessions = max(
        0,
        last_evaluable_position - 2 * policy.precursor_max_lead + 1,
    )
    eligible_start_positions = range(
        policy.precursor_max_lead,
        max(policy.precursor_max_lead, last_evaluable_position - policy.precursor_max_lead + 1),
    )
    event_positions_by_symbol: dict[str, set[int]] = {symbol: set() for symbol in SECTORS}
    for event in event_rows:
        event_date = _iso_date(event["event_date"], "event_date")
        event_positions_by_symbol[str(event["symbol"])].add(dates.get_loc(event_date))
    eligible_sector_day_windows = 0
    sector_day_windows_with_future_event = 0
    for start_position in eligible_start_positions:
        for symbol in SECTORS:
            eligible_sector_day_windows += 1
            if any(
                policy.precursor_min_lead
                <= event_position - start_position
                <= policy.precursor_max_lead
                for event_position in event_positions_by_symbol[symbol]
            ):
                sector_day_windows_with_future_event += 1
    sector_day_event_window_rate = _rate(
        sector_day_windows_with_future_event,
        eligible_sector_day_windows,
    )
    precision_value = summary["precision"]
    precision_lift_vs_sector_day_base = (
        None
        if precision_value is None
        or sector_day_event_window_rate is None
        or sector_day_event_window_rate == 0.0
        else round(float(str(precision_value)) / sector_day_event_window_rate, 6)
    )
    sector_years = evaluation_sessions * len(SECTORS) / _SESSIONS_PER_YEAR
    false_alarms = int(float(str(summary["false_alarms"])))
    summary.update(
        {
            "total_events": len(event_rows),
            "early_events_excluded": early_events,
            "total_alerts": len(alert_rows),
            "warmup_alerts_excluded": warmup_alerts,
            "tail_alerts_censored": censored_alerts,
            "evaluation_sessions": evaluation_sessions,
            "eligible_sector_day_windows": eligible_sector_day_windows,
            "sector_day_windows_with_future_event": sector_day_windows_with_future_event,
            "sector_day_event_window_rate": sector_day_event_window_rate,
            "precision_lift_vs_sector_day_base": precision_lift_vs_sector_day_base,
            "sector_years_observed": round(sector_years, 6),
            "false_alarms_per_sector_year": (
                None if sector_years == 0.0 else round(false_alarms / sector_years, 6)
            ),
        }
    )

    return {
        "schema_version": "mrie.rotation_event_backtest_result.v1",
        "policy_version": policy.version,
        "policy": asdict(policy),
        "definitions": {
            "event": (
                f"Outside the trailing-{policy.event_prior_lookback}-session relative-strength "
                f"top-{policy.event_top_k}, then inside the {policy.event_horizon}-session "
                f"forward relative-return top-{policy.event_top_k}, with positive absolute and "
                f"relative forward returns, sustained for {policy.event_persistence} starts."
            ),
            "alert": (
                "Historical dashboard Rising rule: non-leader in EMERGING state or with both "
                "positive 5-session score change and positive momentum acceleration; top five "
                "daily candidates, de-duplicated with the frozen cooldown."
            ),
            "match": (
                f"One-to-one same-sector alert strictly {policy.precursor_min_lead} to "
                f"{policy.precursor_max_lead} sessions before event onset."
            ),
        },
        "summary": summary,
        "yearly_cohorts": _yearly_cohorts(event_rows, alert_rows),
        "one_session_precursor_diagnostics": {
            "label": (
                "Correlated candidate indicators; rows and flags are not statistically "
                "independent variables."
            ),
            "rows": evaluate_one_session_precursor_flags(
                features,
                events,
                evaluable_dates,
            ),
        },
        "events": event_rows,
        "alerts": alert_rows,
        "matches": matched["matches"],
        "limitations": [
            "Event-detection evaluation only; no positions, turnover, costs, or P&L.",
            "Forward labels are retrospective and never feed alerts or the Rotation Score.",
            "Latest-revised public adjusted-price history is not point-in-time vintage data.",
            "Rates can be unstable when event or alert counts are small.",
        ],
    }
