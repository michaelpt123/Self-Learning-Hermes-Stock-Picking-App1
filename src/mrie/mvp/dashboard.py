"""Portable, dependency-free HTML dashboard for the MRIE market-rotation MVP.

The renderer deliberately keeps presentation separate from data acquisition and
analysis.  It accepts reviewed dictionaries, escapes all visible values, and
embeds only JSON-safe data for the small amount of client-side interaction.
"""

from __future__ import annotations

import json
import math
from collections.abc import Mapping, Sequence
from datetime import date, datetime
from html import escape
from numbers import Real
from string import Template

type JsonValue = str | int | float | bool | list["JsonValue"] | dict[str, "JsonValue"] | None


_MISSING_STRINGS = {"", "N/A", "NA"}


def _is_missing(value: object) -> bool:
    return value is None or (isinstance(value, str) and value in _MISSING_STRINGS)


def _rows(value: object) -> list[Mapping[str, object]]:
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes, bytearray)):
        return []
    return [row for row in value if isinstance(row, Mapping)]


def _pick(row: Mapping[str, object], *keys: str, default: object = None) -> object:
    for key in keys:
        if key in row and not _is_missing(row[key]):
            return row[key]
    return default


def _number(value: object) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, Real):
        result = float(value)
    else:
        try:
            result = float(str(value))
        except (TypeError, ValueError):
            return None
    return result if math.isfinite(result) else None


def _text(value: object, *, fallback: str = "—") -> str:
    if _is_missing(value):
        return fallback
    return str(value)


def _html(value: object, *, fallback: str = "—") -> str:
    return escape(_text(value, fallback=fallback), quote=True)


def _fmt_number(value: object, digits: int = 1, *, signed: bool = False) -> str:
    number = _number(value)
    if number is None:
        return "—"
    spec = f"{'+' if signed else ''},.{digits}f"
    return format(number, spec)


def _fmt_percent(value: object, digits: int = 1, *, signed: bool = True) -> str:
    """Format percentage-point values (2.0 == 2%) without hiding missing values."""

    number = _number(value)
    if number is None:
        return "—"
    spec = f"{'+' if signed else ''}.{digits}f"
    return f"{format(number, spec)}%"


def _fmt_decimal_percent(value: object, digits: int = 1, *, signed: bool = True) -> str:
    """Format a decimal ratio such as 0.01 as 1.0%."""
    number = _number(value)
    return _fmt_percent(None if number is None else number * 100.0, digits, signed=signed)


def _sort_value(value: object) -> str:
    number = _number(value)
    return "" if number is None else format(number, ".12g")


def _state_class(state: object) -> str:
    normalized = _text(state, fallback="NOT_EVALUATED").upper().replace(" ", "_")
    if normalized in {"LEADING", "CO_LEADING"}:
        return "positive"
    if normalized in {
        "EMERGING",
        "RISING",
        "WATCH",
        "PAPER_ONLY",
        "PAPER_ONLY_NOT_REVIEW_ELIGIBLE",
        "CASH_REVIEW_ELIGIBLE",
        "REVIEW_ELIGIBLE_NOT_CASH_AUTHORITY",
    }:
        return "watch"
    if normalized in {"WEAKENING", "EXITED"}:
        return "negative"
    return "neutral"


def _json_safe(value: object) -> JsonValue:
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, Real):
        result = float(value)
        return result if math.isfinite(result) else None
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if isinstance(value, Mapping):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        return [_json_safe(item) for item in value]
    return str(value)


def _embedded_json(
    analysis: Mapping[str, object],
    metadata: Mapping[str, object],
    deployment_policy: Mapping[str, object],
) -> str:
    payload = json.dumps(
        _json_safe(
            {
                "analysis": analysis,
                "metadata": metadata,
                "deployment_policy": deployment_policy,
            }
        ),
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )
    # A JSON script element is raw-text HTML. Escaping these characters prevents
    # an input such as ``</script>`` from terminating it early.
    return (
        payload.replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def _ranking_sort_key(row: Mapping[str, object]) -> tuple[float, str]:
    rank = _number(_pick(row, "rank"))
    return (rank if rank is not None else math.inf, _text(_pick(row, "symbol")))


def _score_change(row: Mapping[str, object]) -> float:
    return _number(_pick(row, "score_change_5", "score_change_5d")) or 0.0


def _momentum_acceleration(row: Mapping[str, object]) -> float:
    return _number(_pick(row, "momentum_acceleration", "acceleration")) or 0.0


def select_signal_groups(
    rankings: list[Mapping[str, object]],
) -> tuple[
    list[Mapping[str, object]],
    list[Mapping[str, object]],
    list[Mapping[str, object]],
    list[Mapping[str, object]],
]:
    """Return consistently selected leader, rising, weakening, and next groups."""
    ordered = sorted(rankings, key=_ranking_sort_key)
    leaders = [
        row
        for row in ordered
        if _text(_pick(row, "state")).upper().replace(" ", "_") in {"LEADING", "CO_LEADING"}
    ]
    rising = sorted(
        (
            row
            for row in ordered
            if row not in leaders
            and (
                _text(_pick(row, "state")).upper().replace(" ", "_") == "EMERGING"
                or (_score_change(row) > 0.0 and _momentum_acceleration(row) > 0.0)
            )
        ),
        key=lambda row: (-_score_change(row), *_ranking_sort_key(row)),
    )
    weakening = sorted(
        (
            row
            for row in ordered
            if _text(_pick(row, "state")).upper().replace(" ", "_") in {"WEAKENING", "EXITED"}
            or _score_change(row) < 0.0
        ),
        key=lambda row: (_score_change(row), *_ranking_sort_key(row)),
    )
    possible_next = [
        row
        for row in ordered
        if row not in leaders
        and (_number(_pick(row, "rank")) is not None)
        and (_number(_pick(row, "rank")) or math.inf) <= 5
    ]
    limit = 5
    return (
        leaders[:limit],
        rising[:limit],
        weakening[:limit],
        possible_next[:limit],
    )


def _signal_item(row: Mapping[str, object], detail: str) -> str:
    symbol = _html(_pick(row, "symbol"))
    name = _html(_pick(row, "name", "sector_name"), fallback="")
    score = _fmt_number(_pick(row, "rotation_score", "score"), 1)
    return (
        '<li class="signal-item">'
        f"<span><strong>{symbol}</strong><small>{name}</small></span>"
        f'<span class="signal-value">{escape(detail)}<b>{score}</b></span>'
        "</li>"
    )


def _signal_list(rows: list[Mapping[str, object]], detail: str) -> str:
    if not rows:
        return '<li class="signal-empty">No sector currently qualifies.</li>'
    return "".join(_signal_item(row, detail) for row in rows)


def _ranking_rows(rankings: list[Mapping[str, object]]) -> str:
    output: list[str] = []
    for row in rankings:
        symbol = _pick(row, "symbol")
        state = _pick(row, "state", default="NOT_EVALUATED")
        cells: list[tuple[object, str]] = [
            (_pick(row, "rank"), _fmt_number(_pick(row, "rank"), 0)),
            (
                _pick(row, "rotation_score", "score"),
                _fmt_number(_pick(row, "rotation_score", "score"), 1),
            ),
            (state, _text(state).replace("_", " ").title()),
            (
                _pick(row, "return_5", "return_5d"),
                _fmt_percent(_pick(row, "return_5", "return_5d")),
            ),
            (
                _pick(row, "return_20", "return_20d"),
                _fmt_percent(_pick(row, "return_20", "return_20d")),
            ),
            (
                _pick(row, "return_60", "return_60d"),
                _fmt_percent(_pick(row, "return_60", "return_60d")),
            ),
            (
                _pick(row, "relative_strength_5", "rs_5"),
                _fmt_percent(_pick(row, "relative_strength_5", "rs_5")),
            ),
            (
                _pick(row, "relative_strength_20", "rs_20"),
                _fmt_percent(_pick(row, "relative_strength_20", "rs_20")),
            ),
            (
                _pick(row, "relative_strength_60", "rs_60"),
                _fmt_percent(_pick(row, "relative_strength_60", "rs_60")),
            ),
            (
                _pick(row, "momentum_acceleration", "acceleration"),
                _fmt_percent(_pick(row, "momentum_acceleration", "acceleration")),
            ),
            (
                _pick(row, "volume_confirmation"),
                _fmt_number(_pick(row, "volume_confirmation"), 2),
            ),
            (
                _pick(row, "drawdown_60", "drawdown_60d", "drawdown"),
                _fmt_percent(_pick(row, "drawdown_60", "drawdown_60d", "drawdown")),
            ),
            (
                _pick(row, "opening_gap"),
                _fmt_decimal_percent(_pick(row, "opening_gap")),
            ),
            (
                _pick(row, "intraday_range"),
                _fmt_decimal_percent(_pick(row, "intraday_range"), signed=False),
            ),
            (
                _pick(row, "close_location"),
                _fmt_decimal_percent(_pick(row, "close_location"), 0, signed=False),
            ),
        ]
        output.append(
            f'<tr data-symbol="{_html(symbol)}">'
            + '<th scope="row"><strong>{}</strong><small>{}</small></th>'.format(
                _html(symbol), _html(_pick(row, "name", "sector_name"), fallback="")
            )
            + "".join(
                '<td data-value="{}"{}>{}</td>'.format(
                    escape(_sort_value(raw) if index != 2 else _text(raw), quote=True),
                    f' class="state {_state_class(raw)}"' if index == 2 else "",
                    escape(display),
                )
                for index, (raw, display) in enumerate(cells)
            )
            + "</tr>"
        )
    return (
        "".join(output)
        or '<tr><td colspan="16" class="empty-table">No ranked sector data available.</td></tr>'
    )


def _episode_rows(episodes: list[Mapping[str, object]]) -> str:
    output: list[str] = []
    for row in episodes:
        start = _pick(row, "confirmed_date", "signal_start_date", "start_date")
        end = _pick(row, "end_date", default="Open")
        output.append(
            "<tr>"
            f'<th scope="row"><strong>{_html(_pick(row, "symbol"))}</strong><small>{_html(_pick(row, "name"), fallback="")}</small></th>'
            f"<td>{_html(start)}</td><td>{_html(end)}</td>"
            f"<td>{escape(_fmt_number(_pick(row, 'duration_sessions', 'duration'), 0))}</td>"
            f"<td>{escape(_fmt_percent(_pick(row, 'sector_return', 'return')))}</td>"
            f"<td>{escape(_fmt_percent(_pick(row, 'relative_return', 'relative_strength')))}</td>"
            f"<td>{_html(_pick(row, 'termination_reason', 'status'), fallback='Active')}</td>"
            "</tr>"
        )
    return (
        "".join(output)
        or '<tr><td colspan="7" class="empty-table">No completed leadership episodes in this window.</td></tr>'
    )


def _handoff_items(handoffs: list[Mapping[str, object]]) -> str:
    output: list[str] = []
    for row in handoffs:
        predecessor = _html(_pick(row, "predecessor_symbol", "from_symbol"))
        successor = _html(_pick(row, "successor_symbol", "to_symbol"))
        date_value = _html(_pick(row, "successor_confirmed_date", "date"))
        gap = _fmt_number(_pick(row, "gap_sessions", "gap"), 0)
        output.append(
            f'<li class="handoff-item"><span class="handoff-date">{date_value}</span>'
            f'<span><strong>{predecessor}</strong><i aria-hidden="true">→</i>'
            f"<strong>{successor}</strong><small>{escape(gap)} session gap</small></span></li>"
        )
    return "".join(output) or '<li class="signal-empty">No confirmed handoffs in this window.</li>'


def _has_absolute_outcome_metrics(outcomes: list[Mapping[str, object]]) -> bool:
    keys = ("absolute_win_rate", "mean_absolute_return", "median_absolute_return")
    return any(any(key in row for key in keys) for row in outcomes)


def _outcome_rows(outcomes: list[Mapping[str, object]], *, include_absolute: bool = False) -> str:
    output: list[str] = []
    for row in sorted(
        outcomes,
        key=lambda item: (
            _text(_pick(item, "bucket", "signal_bucket")),
            _number(_pick(item, "horizon_sessions", "horizon")) or math.inf,
        ),
    ):
        absolute_cells = ""
        if include_absolute:
            absolute_cells = (
                f"<td>{escape(_fmt_percent(_pick(row, 'absolute_win_rate'), signed=False))}</td>"
                f"<td>{escape(_fmt_percent(_pick(row, 'mean_absolute_return')))}</td>"
                f"<td>{escape(_fmt_percent(_pick(row, 'median_absolute_return')))}</td>"
            )
        output.append(
            "<tr>"
            f'<th scope="row">{_html(_pick(row, "bucket", "signal_bucket"))}</th>'
            f"<td>{escape(_fmt_number(_pick(row, 'horizon_sessions', 'horizon'), 0))}</td>"
            f"<td>{escape(_fmt_number(_pick(row, 'sample_size', 'samples'), 0))}</td>"
            f"{absolute_cells}"
            f"<td>{escape(_fmt_percent(_pick(row, 'win_rate'), signed=False))}</td>"
            f"<td>{escape(_fmt_percent(_pick(row, 'mean_relative_return', 'mean_return')))}</td>"
            f"<td>{escape(_fmt_percent(_pick(row, 'median_relative_return', 'median_return')))}</td>"
            "</tr>"
        )
    column_count = 9 if include_absolute else 6
    return (
        "".join(output)
        or f'<tr><td colspan="{column_count}" class="empty-table">Not enough prior observations yet.</td></tr>'
    )


def _context_cards(context: list[Mapping[str, object]]) -> str:
    cards: list[str] = []
    for row in context:
        return_20 = _number(_pick(row, "return_20", "return_20d"))
        direction = (
            "up"
            if return_20 is not None and return_20 > 0
            else "down"
            if return_20 is not None and return_20 < 0
            else "flat"
        )
        cards.append(
            '<article class="context-card {}"><span>{}</span><strong>{}</strong>'
            "<dl><div><dt>20 day</dt><dd>{}</dd></div><div><dt>60 day</dt><dd>{}</dd></div></dl></article>".format(
                direction,
                _html(_pick(row, "symbol")),
                _html(_pick(row, "name"), fallback="Market context"),
                escape(_fmt_percent(_pick(row, "return_20", "return_20d"))),
                escape(_fmt_percent(_pick(row, "return_60", "return_60d"))),
            )
        )
    return "".join(cards) or '<p class="empty-table">No cross-asset context is available.</p>'


def _methodology_items(value: object) -> str:
    if isinstance(value, Mapping):
        return "".join(
            f"<li><strong>{_html(key)}</strong><span>{_html(value[key])}</span></li>"
            for key in sorted(value, key=lambda item: str(item))
        )
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        return "".join(f"<li><span>{_html(item)}</span></li>" for item in value)
    return f"<li><span>{_html(value, fallback='Deterministic price, relative-strength, trend, and volume signals.')}</span></li>"


def _weight_items(value: object) -> str:
    if not isinstance(value, Mapping):
        return "<li><span>Weights are recorded in the analysis snapshot.</span></li>"
    return "".join(
        "<li><span>{}</span><strong>{}</strong></li>".format(
            _html(key).replace("_", " ").title(),
            escape(_fmt_percent(value[key], signed=False)),
        )
        for key in sorted(value, key=lambda item: str(item))
    )


def _data_quality_text(value: object) -> str:
    fallback = "No material data-quality issue was reported."
    if isinstance(value, Mapping):
        if not value:
            return fallback
        return "; ".join(
            f"{_html(key)}: {_html(value[key])}"
            for key in sorted(value, key=lambda item: str(item))
        )
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        if not value:
            return fallback
        return "; ".join(_html(item) for item in value)
    return _html(value, fallback=fallback)


def _label(value: object) -> str:
    return _text(value, fallback="Metric").replace("_", " ").strip().title()


def _backtest_value(key: object, value: object) -> str:
    """Format one compact evidence value without inventing unavailable precision."""
    normalized = _text(key, fallback="").lower()
    if isinstance(value, bool):
        return "Yes" if value else "No"
    number = _number(value)
    if number is None:
        return _text(value)
    if "lift" in normalized:
        return f"{number:,.2f}x"
    if any(
        token in normalized for token in ("rate", "percent", "probability", "precision", "recall")
    ):
        percentage = number * 100.0 if -1.0 <= number <= 1.0 else number
        return f"{percentage:,.1f}%"
    if any(
        token in normalized for token in ("count", "sample", "event", "signal", "alert", "session")
    ):
        return f"{number:,.0f}"
    return f"{number:,.2f}"


def _backtest_metric_items(value: object) -> str:
    if not isinstance(value, Mapping):
        return ""
    items: list[str] = []
    for key, item in value.items():
        if isinstance(item, Mapping):
            for child_key, child_value in item.items():
                if isinstance(child_value, Mapping) or (
                    isinstance(child_value, Sequence)
                    and not isinstance(child_value, (str, bytes, bytearray))
                ):
                    continue
                items.append(
                    f"<div><dt>{_html(_label(child_key))}</dt>"
                    f"<dd>{_html(_backtest_value(child_key, child_value))}</dd></div>"
                )
        elif not (isinstance(item, Sequence) and not isinstance(item, (str, bytes, bytearray))):
            items.append(
                f"<div><dt>{_html(_label(key))}</dt>"
                f"<dd>{_html(_backtest_value(key, item))}</dd></div>"
            )
    return "".join(items[:12])


def _precursor_backtest_panel(value: object) -> str:
    if not isinstance(value, Mapping):
        return (
            '<div class="evidence-empty">No precursor backtest is attached to this run. '
            "Current historical outcomes remain descriptive rather than a validated trading edge.</div>"
        )

    policy = _pick(value, "policy_version", "version", default="Not supplied")
    summary = _pick(value, "summary")
    summary_text = (
        summary
        if isinstance(summary, str)
        else _pick(
            value,
            "evidence_note",
            "note",
            default="Compact results from the supplied precursor evaluation.",
        )
    )
    metric_sources: dict[str, object] = {}
    if isinstance(summary, Mapping):
        preferred_keys = (
            "eligible_events",
            "matched_events",
            "recall",
            "eligible_alerts",
            "matched_alerts",
            "precision",
            "false_alarm_rate",
            "sector_day_event_window_rate",
            "precision_lift_vs_sector_day_base",
            "false_alarms_per_sector_year",
        )
        preferred = {key: summary[key] for key in preferred_keys if key in summary}
        lead_times = summary.get("lead_time_sessions")
        if isinstance(lead_times, Mapping) and "median" in lead_times:
            preferred["median_lead_sessions"] = lead_times["median"]
        metric_sources["summary"] = preferred
    for key in ("metrics", "counts"):
        item = value.get(key)
        if isinstance(item, Mapping):
            metric_sources[key] = item
    metric_items = _backtest_metric_items(metric_sources)
    metrics = (
        f'<dl class="evidence-metrics">{metric_items}</dl>'
        if metric_items
        else '<div class="evidence-empty">No summary metrics were supplied.</div>'
    )
    return (
        '<div class="evidence-heading"><div><span>Policy</span>'
        f"<strong>{_html(policy)}</strong></div><p>{_html(summary_text)}</p></div>"
        f"{metrics}"
    )


def _next_session_panel(value: object, *, daily_view: object = None) -> str:
    if not isinstance(value, Mapping):
        return (
            '<div class="evidence-empty">No next-session hypothesis was supplied. '
            "The dashboard will not infer one from the ranking alone.</div>"
        )

    target = value.get("target_session")
    target = target if isinstance(target, Mapping) else {}
    headline = value.get("headline")
    headline = headline if isinstance(headline, Mapping) else {}
    confidence = headline.get("confidence")
    confidence = confidence if isinstance(confidence, Mapping) else {}
    session_date = _pick(target, "session_date", default="Not resolved")
    early_close = bool(target.get("is_early_close"))
    status = _pick(headline, "status", default="NO_CLEAR_SETUP")
    scenario = _pick(headline, "scenario", default="MIXED_OR_FLAT")
    symbol = _text(_pick(headline, "target_symbol"), fallback="").strip()
    sector = _text(_pick(headline, "target_sector"), fallback="").strip()
    target_text = " — ".join(item for item in (symbol, sector) if item) or "No primary call"
    confidence_label = _pick(confidence, "label", default="UNVALIDATED")
    raw_freshness = value.get("freshness")
    freshness = raw_freshness if isinstance(raw_freshness, Mapping) else {}
    freshness_status = _pick(freshness, "status", default="NOT_BOUND_BY_CALLER")
    warning = _pick(
        target,
        "comparability_warning",
        default="Normal full-session calendar treatment.",
    )
    research_value = value.get("research_primary")
    research = research_value if isinstance(research_value, Mapping) else {}
    research_decision_value = research.get("decision")
    research_decision = (
        research_decision_value if isinstance(research_decision_value, Mapping) else {}
    )
    if not research_decision and isinstance(daily_view, Mapping):
        current_value = daily_view.get("current_hypothesis")
        current = current_value if isinstance(current_value, Mapping) else {}
        current_decision_value = current.get("decision")
        research_decision = (
            current_decision_value if isinstance(current_decision_value, Mapping) else {}
        )
    into_value = research_decision.get("into_sector")
    into = into_value if isinstance(into_value, Mapping) else {}
    from_value = research_decision.get("from_sector")
    from_sector = from_value if isinstance(from_value, Mapping) else {}
    research_pair = (
        '<h3>Daily research pair</h3><dl class="evidence-metrics">'
        f"<div><dt>FROM</dt><dd>{_html(from_sector.get('symbol'), fallback='Pending')} — "
        f"{_html(from_sector.get('sector'), fallback='')}</dd></div>"
        f"<div><dt>INTO</dt><dd>{_html(into.get('symbol'), fallback='Pending')} — "
        f"{_html(into.get('sector'), fallback='')}</dd></div>"
        f"<div><dt>Expectation</dt><dd>{_html(research_decision.get('expectation'), fallback='Pending first prospective issuance')}</dd></div>"
        f"<div><dt>Evidence label</dt><dd>{_html(research_decision.get('confidence'), fallback='Not issued')}</dd></div>"
        "<div><dt>Cash authority</dt><dd>NONE — research-only pair</dd></div></dl>"
        if research_decision
        else (
            '<div class="evidence-empty"><strong>Daily pair not issued yet.</strong>'
            "<p>The first complete eligible close will create it prospectively; history will not be backfilled.</p></div>"
        )
    )

    raw_hypotheses = value.get("live_hypotheses")
    hypotheses = (
        [item for item in raw_hypotheses if isinstance(item, Mapping)]
        if isinstance(raw_hypotheses, Sequence)
        and not isinstance(raw_hypotheses, (str, bytes, bytearray))
        else []
    )
    directional = [
        item
        for item in hypotheses
        if str(item.get("scenario", "")) in {"BULLISH", "BEARISH"}
        and str(item.get("status", "")) != "NO_CLEAR_SETUP"
    ]
    directional.sort(
        key=lambda item: (
            0 if str(item.get("scenario")) == "BULLISH" else 1,
            -abs(_number(item.get("signal_votes")) or 0.0),
            str(item.get("symbol", "")),
        )
    )
    lean_items: list[str] = []
    for item in directional[:4]:
        item_confidence = item.get("confidence")
        item_confidence = item_confidence if isinstance(item_confidence, Mapping) else {}
        rate = _number(item_confidence.get("retrospective_hit_rate_pct"))
        denominator = _number(item_confidence.get("raw_denominator"))
        evidence = (
            "retrospective rate unavailable"
            if rate is None
            else f"{rate:.1f}% descriptive hit rate over {int(denominator or 0)} matching dates"
        )
        lean_items.append(
            '<li class="signal-item"><span>'
            f"<strong>{_html(item.get('symbol'))} — {_html(item.get('sector'))}</strong>"
            f"<small>{_html(item.get('status'))} · {_html(evidence)}</small></span>"
            f'<span class="signal-value"><b>{_html(item.get("scenario"))}</b>'
            f"{_html(item_confidence.get('label'), fallback='UNVALIDATED')}</span></li>"
        )
    leans = (
        '<ul class="hypothesis-list">' + "".join(lean_items) + "</ul>"
        if lean_items
        else '<div class="evidence-empty">No directional lean passed the display gate.</div>'
    )
    schedule_note = "Early close" if early_close else "Regular session"
    return (
        '<div class="evidence-heading"><div><span>Target session</span>'
        f"<strong>{_html(session_date)} · {_html(schedule_note)}</strong></div>"
        f"<p>{_html(warning)}</p></div>"
        f"{research_pair}"
        "<h3>Separate cash-quality gate</h3>"
        '<dl class="evidence-metrics">'
        f"<div><dt>Gate status</dt><dd>{_html(status)}</dd></div>"
        f"<div><dt>Scenario</dt><dd>{_html(scenario)}</dd></div>"
        f"<div><dt>Gate sector</dt><dd>{_html(target_text)}</dd></div>"
        f"<div><dt>Evidence label</dt><dd>{_html(confidence_label)}</dd></div>"
        f"<div><dt>Freshness</dt><dd>{_html(freshness_status)}</dd></div>"
        "</dl>"
        "<h3>Directional paper hypotheses</h3>"
        f"{leans}"
        '<p class="conclusion-caveat"><strong>Timing boundary:</strong> The daily pair is issued '
        "after close T and scored from the next session's adjusted open to adjusted close. "
        "The prior close-to-close move is not fully capturable after issuance, and daily bars "
        "do not reveal after-hours activity or investor identity.</p>"
    )


def _daily_conclusion_panel(value: object) -> str:
    if not isinstance(value, Mapping):
        return (
            '<div class="conclusion-copy"><span class="conclusion-status neutral">'
            "Not evaluated</span><h3>No validated short-term conclusion is available for this run.</h3>"
            "<p>The dashboard can describe current leadership, but no separate daily conclusion "
            "was supplied.</p></div>"
            '<dl class="conclusion-facts"><div><dt>Candidate</dt><dd>None identified</dd></div>'
            "<div><dt>Holding window</dt><dd>Not evaluated</dd></div>"
            "<div><dt>Evidence</dt><dd>Not supplied</dd></div>"
            "<div><dt>Invalidation</dt><dd>Not supplied</dd></div></dl>"
        )

    status = _pick(value, "status", default="Research only")
    status_class = _state_class(status)
    headline = _pick(
        value,
        "headline",
        default="No validated short-term opportunity is identified.",
    )
    summary = _pick(
        value,
        "summary",
        default="Use the evidence above as decision support, not as an instruction to trade.",
    )
    candidate_symbol = _text(_pick(value, "candidate_symbol"), fallback="").strip()
    candidate_name = _text(_pick(value, "candidate_name"), fallback="").strip()
    candidate = " — ".join(item for item in (candidate_symbol, candidate_name) if item)
    candidate = candidate or "None identified"
    holding_window = _pick(value, "holding_window", default="Not evaluated")
    evidence_note = _pick(value, "evidence_note", default="Not supplied")
    invalidation = _pick(value, "invalidation", default="Not supplied")
    next_session_summary = _pick(
        value,
        "next_session_summary",
        default="No separately frozen next-session paper hypothesis was supplied.",
    )
    return (
        '<div class="conclusion-copy">'
        f'<span class="conclusion-status {status_class}">{_html(status)}</span>'
        f"<h3>{_html(headline)}</h3><p>{_html(summary)}</p></div>"
        '<dl class="conclusion-facts">'
        f"<div><dt>Candidate</dt><dd>{_html(candidate)}</dd></div>"
        f"<div><dt>Holding window</dt><dd>{_html(holding_window)}</dd></div>"
        f"<div><dt>Evidence</dt><dd>{_html(evidence_note)}</dd></div>"
        f"<div><dt>Invalidation</dt><dd>{_html(invalidation)}</dd></div>"
        f"<div><dt>Next session</dt><dd>{_html(next_session_summary)}</dd></div>"
        "</dl>"
    )


def _weekly_sector_text(value: object, *, fallback: str = "Not selected") -> str:
    if not isinstance(value, Mapping):
        return _text(value, fallback=fallback)
    symbol = _text(_pick(value, "symbol", "ticker"), fallback="").strip()
    sector = _text(_pick(value, "sector", "name", "sector_name"), fallback="").strip()
    if symbol and sector and symbol.casefold() != sector.casefold():
        return f"{symbol} · {sector}"
    return symbol or sector or fallback


def _weekly_period_text(value: object, *, fallback: str) -> str:
    if not isinstance(value, Mapping):
        return _text(value, fallback=fallback)
    label = _text(_pick(value, "label", "week"), fallback="").strip()
    if label:
        return label
    start = _text(_pick(value, "start_session", "first_session", "start_date"), fallback="").strip()
    end = _text(_pick(value, "end_session", "last_session", "end_date"), fallback="").strip()
    if start and end:
        return f"{start} → {end}"
    return start or end or fallback


def _weekly_row_period(row: Mapping[str, object], *, fallback: str) -> str:
    supplied = _pick(row, "target_week", "week")
    if not _is_missing(supplied):
        return _weekly_period_text(supplied, fallback=fallback)
    return _weekly_period_text(
        {
            "start_session": _pick(row, "week_start", "target_week_start"),
            "end_session": _pick(row, "week_end", "target_week_end"),
        },
        fallback=fallback,
    )


def _weekly_compact_text(value: object, *, fallback: str = "Not supplied") -> str:
    if isinstance(value, Mapping):
        if not value:
            return fallback
        return "; ".join(
            f"{_text(key)}: {_text(value[key])}"
            for key in sorted(value, key=lambda item: str(item))
        )
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        rendered = "; ".join(_text(item, fallback="") for item in value).strip("; ")
        return rendered or fallback
    return _text(value, fallback=fallback)


def _weekly_returns_text(value: object) -> str:
    if not isinstance(value, Mapping):
        return _weekly_compact_text(value)
    rendered: list[str] = []
    for label, key in (("SPY", "spy"), ("FROM", "from_sector"), ("INTO", "into_sector")):
        leg_value = value.get(key)
        if not isinstance(leg_value, Mapping):
            continue
        symbol = _text(_pick(leg_value, "symbol"), fallback=label)
        result = _fmt_percent(_pick(leg_value, "gross_return_pct"), 2)
        rendered.append(f"{label} {symbol}: {result}")
    return "; ".join(rendered) or _weekly_compact_text(value)


def _weekly_rotation_score_text(value: object) -> str:
    if not isinstance(value, Mapping):
        return _weekly_compact_text(value)
    result = _text(_pick(value, "primary_result"), fallback="Not supplied")
    points = _fmt_number(_pick(value, "total_points"), 0)
    maximum = _fmt_number(_pick(value, "maximum_points"), 0)
    spread = _fmt_percent(_pick(value, "into_minus_from_pct"), 2)
    return f"{result} · {points}/{maximum} points · INTO-FROM {spread}"


def _weekly_trade_capture_text(value: object) -> str:
    if not isinstance(value, Mapping):
        return _weekly_compact_text(value)
    result = _text(_pick(value, "result"), fallback="Not supplied")
    net = _fmt_percent(_pick(value, "into_net_return_pct"), 2)
    friction = _fmt_number(_pick(value, "round_trip_friction_bps"), 1)
    return f"{result} · INTO net {net} · {friction} bps friction"


def _weekly_corroboration_items(value: object) -> str:
    items: list[tuple[object, object]] = []
    if isinstance(value, Mapping):
        if not _is_missing(_pick(value, "symbol", "sector", "name")):
            details = " · ".join(
                part
                for part in (
                    _text(_pick(value, "state"), fallback=""),
                    (
                        f"rank {_fmt_number(_pick(value, 'rank'), 0)}"
                        if _number(_pick(value, "rank")) is not None
                        else ""
                    ),
                    (
                        f"score {_fmt_number(_pick(value, 'rotation_score'), 1)}"
                        if _number(_pick(value, "rotation_score")) is not None
                        else ""
                    ),
                    (
                        f"{_fmt_number(_pick(value, 'positive_votes'), 0)} positive votes"
                        if _number(_pick(value, "positive_votes")) is not None
                        else ""
                    ),
                )
                if part
            )
            items = [(_weekly_sector_text(value), details or "Supplied")]
        else:
            items = [(key, value[key]) for key in sorted(value, key=lambda item: str(item))]
    elif isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        for index, item in enumerate(value, start=1):
            if isinstance(item, Mapping):
                label = _pick(
                    item, "name", "label", "factor", "symbol", default=f"Evidence {index}"
                )
                detail = _pick(item, "status", "value", "evidence", "detail", default="Supplied")
                items.append((label, detail))
            else:
                items.append((f"Evidence {index}", item))
    elif not _is_missing(value):
        items = [("Evidence", value)]
    if not items:
        return '<li class="weekly-empty">No corroborating evidence was supplied.</li>'
    return "".join(
        f"<li><strong>{_html(label)}</strong><span>{_html(detail)}</span></li>"
        for label, detail in items
    )


def _weekly_history_rows(value: object) -> str:
    output: list[str] = []
    for row in _rows(value)[-8:]:
        decision_value = row.get("decision")
        decision = decision_value if isinstance(decision_value, Mapping) else row
        resolution_value = row.get("resolution")
        resolution = resolution_value if isinstance(resolution_value, Mapping) else {}
        status = _pick(
            resolution,
            "status",
            "classification",
            default=_pick(
                row,
                "outcome_status",
                "status",
                default=_pick(decision, "decision_status", "status", default="UNRESOLVED"),
            ),
        )
        score = _pick(row, "points", "score", default=_pick(resolution, "score", "points"))
        score_text = "—" if _number(score) is None else f"{_fmt_number(score, 0)} / 3"
        output.append(
            "<tr>"
            f'<th scope="row">{_html(_weekly_row_period(row, fallback="Not supplied"))}</th>'
            f"<td>{_html(_weekly_sector_text(_pick(decision, 'from_sector', 'from'), fallback='—'))}</td>"
            f"<td>{_html(_weekly_sector_text(_pick(decision, 'into_sector', 'into'), fallback='—'))}</td>"
            f"<td>{_html(status)}</td><td>{escape(score_text)}</td>"
            "</tr>"
        )
    return (
        "".join(output)
        or '<tr><td colspan="5" class="empty-table">No frozen weekly records were supplied.</td></tr>'
    )


def _weekly_claim_text(value: object) -> str:
    if isinstance(value, Mapping):
        if not value:
            return "Price and volume are demand/flow proxies, not actual fund flows."
        return "; ".join(
            f"{_text(key)}: {_text(value[key])}"
            for key in sorted(value, key=lambda item: str(item))
        )
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        text = "; ".join(_text(item, fallback="") for item in value).strip("; ")
        return text or "Price and volume are demand/flow proxies, not actual fund flows."
    return _text(
        value,
        fallback="Price and volume are demand/flow proxies, not actual fund flows.",
    )


def _weekly_rotation_panel(value: object) -> str:
    """Render the isolated weekly FROM/INTO paper game without granting cash authority."""

    weekly = value if isinstance(value, Mapping) else {}
    current_value = weekly.get("current_decision")
    current = current_value if isinstance(current_value, Mapping) else {}
    decision_value = current.get("decision")
    decision = decision_value if isinstance(decision_value, Mapping) else current
    scorecard_value = weekly.get("scorecard")
    scorecard = scorecard_value if isinstance(scorecard_value, Mapping) else {}
    metrics_value = scorecard.get("metrics")
    metrics = metrics_value if isinstance(metrics_value, Mapping) else {}

    def metric(*keys: str) -> object:
        value_from_scorecard = _pick(scorecard, *keys)
        return _pick(metrics, *keys) if _is_missing(value_from_scorecard) else value_from_scorecard

    status = _pick(decision, "decision_status", "status", default="NOT ISSUED")
    status_text = _text(status).replace("_", " ")
    status_class = (
        "watch"
        if _text(status).upper() in {"PAIR_ISSUED", "PAIR_HYPOTHESIS", "EVIDENCE_ABSTENTION"}
        else _state_class(status)
    )
    reason = _pick(decision, "reason")
    if _is_missing(reason):
        reason = (
            "No frozen weekly rotation decision was supplied with this report."
            if not current
            else "The frozen rule selected this status from cutoff-known evidence."
        )
    elif reason == "FROZEN_V1_DETERMINISTIC_PAIR_SELECTION":
        from_value = decision.get("from_sector")
        from_data = from_value if isinstance(from_value, Mapping) else {}
        into_value = decision.get("into_sector")
        into_data = into_value if isinstance(into_value, Mapping) else {}
        reason = (
            f"{_weekly_sector_text(from_data)} was the lowest-scoring eligible FROM "
            f"(rank {_fmt_number(_pick(from_data, 'rank'), 0)}, score "
            f"{_fmt_number(_pick(from_data, 'rotation_score'), 1)}); "
            f"{_weekly_sector_text(into_data)} was the strongest eligible INTO "
            f"(rank {_fmt_number(_pick(into_data, 'rank'), 0)}, score "
            f"{_fmt_number(_pick(into_data, 'rotation_score'), 1)}, "
            f"{_fmt_number(_pick(into_data, 'positive_votes'), 0)} positive votes)."
        )
    cutoff = _weekly_period_text(
        current.get("information_cutoff"), fallback="Not supplied" if current else "Not issued"
    )
    target_week = _weekly_row_period(current, fallback="Not issued")
    from_sector = _weekly_sector_text(decision.get("from_sector"))
    into_sector = _weekly_sector_text(decision.get("into_sector"))

    scheduled = _fmt_number(metric("scheduled_decision_count"), 0)
    pair_issued = _fmt_number(metric("pair_issued_count"), 0)
    resolved = _fmt_number(metric("resolved_pair_count"), 0)
    confirmed = _fmt_number(metric("confirmed_rotation_count", "confirmed"), 0)
    partial = _fmt_number(metric("partial_mixed_count", "partial"), 0)
    disconfirmed = _fmt_number(metric("disconfirmed_count", "disconfirmed"), 0)
    unresolved = _fmt_number(metric("unresolved_pair_count", "unresolved"), 0)
    calendar_abstentions = _fmt_number(metric("calendar_abstention_count"), 0)
    evidence_abstentions = _fmt_number(metric("evidence_abstention_count"), 0)
    misses = _fmt_number(metric("operational_miss_count", "misses", "operational_misses"), 0)
    retained = _fmt_number(metric("retained_week_count"), 0)
    expected = _fmt_number(metric("expected_week_count"), 0)
    gaps = _fmt_number(metric("unrecorded_week_gap_count"), 0)
    full_confirmation_rate = _fmt_percent(metric("full_confirmation_rate_pct"), 1, signed=False)
    coverage_value = metric("operational_coverage_pct", "coverage", "coverage_pct")
    if isinstance(coverage_value, Mapping):
        coverage_value = _pick(
            coverage_value, "pct", "percentage", "coverage_pct", "operational_coverage_pct"
        )

    mean_spread = _fmt_percent(
        metric("mean_into_minus_from_pct", "mean_spread_pct", "mean_into_minus_from_spread_pct"),
        2,
    )
    median_spread = _fmt_percent(
        metric(
            "median_into_minus_from_pct",
            "median_spread_pct",
            "median_into_minus_from_spread_pct",
        ),
        2,
    )
    mean_into_relative = _fmt_percent(
        metric("mean_into_minus_spy_pct", "mean_into_vs_spy_pct", "into_relative_pct"),
        2,
    )
    median_into_relative = _fmt_percent(metric("median_into_minus_spy_pct"), 2)
    mean_from_relative = _fmt_percent(
        metric("mean_from_minus_spy_pct", "mean_from_vs_spy_pct", "from_relative_pct"),
        2,
    )
    median_from_relative = _fmt_percent(metric("median_from_minus_spy_pct"), 2)
    coverage = _fmt_percent(coverage_value, 1, signed=False)
    minimum_weeks = _fmt_number(metric("minimum_weeks_before_rule_change"), 0)
    schema_version = _pick(weekly, "schema_version", default="Not supplied")
    outcome_status = _pick(current, "outcome_status", default="UNRESOLVED")
    points_value = _pick(current, "points")
    points = "—" if _number(points_value) is None else f"{_fmt_number(points_value, 0)} / 3"
    issuance_id = _pick(current, "issuance_id", default="Not supplied")
    resolution_id = _pick(current, "resolution_id", default="Not supplied")
    returns = _weekly_returns_text(current.get("returns"))
    rotation_score = _weekly_rotation_score_text(current.get("rotation_score"))
    capture_observation = _weekly_trade_capture_text(current.get("trade_capture_observation"))

    return (
        '<div class="weekly-study-panel">'
        '<div class="weekly-study-hero"><div><span class="eyebrow">Separate historical and future research cohort</span>'
        "<h3>WEEKLY ROTATION RESEARCH</h3><p>One frozen FROM/INTO hypothesis per eligible week, "
        "scored only after the target week closes.</p></div>"
        '<div class="weekly-badges"><strong>PROVISIONAL/UNCALIBRATED</strong>'
        f"<span>Policy {_html(schema_version)}</span></div></div>"
        '<div class="weekly-study-grid"><article class="weekly-current">'
        '<div class="weekly-current-head"><span>Current frozen decision</span>'
        f'<strong class="conclusion-status {status_class}">{_html(status_text)}</strong></div>'
        '<dl class="weekly-dates">'
        f"<div><dt>Information cutoff</dt><dd>{_html(cutoff)}</dd></div>"
        f"<div><dt>Target week</dt><dd>{_html(target_week)}</dd></div>"
        f"<div><dt>Issuance</dt><dd>{_html(issuance_id)}</dd></div>"
        f"<div><dt>Resolution</dt><dd>{_html(resolution_id)}</dd></div></dl>"
        '<div class="weekly-pair">'
        f"<div><span>FROM · weakening</span><strong>{_html(from_sector)}</strong></div>"
        '<i aria-hidden="true">→</i>'
        f"<div><span>INTO · emerging</span><strong>{_html(into_sector)}</strong></div></div>"
        f'<p class="weekly-reason"><strong>Why:</strong> {_html(reason)}</p>'
        '<dl class="weekly-current-facts">'
        f"<div><dt>Outcome · points</dt><dd>{_html(outcome_status)} · {escape(points)}</dd></div>"
        f"<div><dt>Returns</dt><dd>{_html(returns)}</dd></div>"
        f"<div><dt>Rotation score</dt><dd>{_html(rotation_score)}</dd></div>"
        f"<div><dt>Trade-capture observation</dt><dd>{_html(capture_observation)}</dd></div>"
        "</dl></article>"
        '<aside class="weekly-corroboration"><h4>Cutoff-known corroboration</h4><ul>'
        f"{_weekly_corroboration_items(decision.get('corroboration'))}</ul></aside></div>"
        '<dl class="weekly-metrics">'
        f"<div><dt>Scheduled · pair issued</dt><dd>{escape(scheduled)} · {escape(pair_issued)}</dd></div>"
        f"<div><dt>Resolved · unresolved</dt><dd>{escape(resolved)} · {escape(unresolved)}</dd></div>"
        f"<div><dt>Confirmed</dt><dd>{escape(confirmed)}</dd></div>"
        f"<div><dt>Partial</dt><dd>{escape(partial)}</dd></div>"
        f"<div><dt>Disconfirmed</dt><dd>{escape(disconfirmed)}</dd></div>"
        f"<div><dt>Calendar · evidence abstentions</dt><dd>{escape(calendar_abstentions)} · {escape(evidence_abstentions)}</dd></div>"
        f"<div><dt>Operational misses</dt><dd>{escape(misses)}</dd></div>"
        f"<div><dt>Retained · expected · gaps</dt><dd>{escape(retained)} · {escape(expected)} · {escape(gaps)}</dd></div>"
        f"<div><dt>Coverage</dt><dd>{_html(coverage)}</dd></div>"
        f"<div><dt>Full confirmation rate</dt><dd>{_html(full_confirmation_rate)}</dd></div>"
        f"<div><dt>Mean · median spread</dt><dd>{_html(mean_spread)} · {_html(median_spread)}</dd></div>"
        f"<div><dt>INTO vs SPY mean · median</dt><dd>{_html(mean_into_relative)} · {_html(median_into_relative)}</dd></div>"
        f"<div><dt>FROM vs SPY mean · median</dt><dd>{_html(mean_from_relative)} · {_html(median_from_relative)}</dd></div>"
        f"<div><dt>Rule frozen for at least</dt><dd>{_html(minimum_weeks)} weeks</dd></div>"
        "</dl>"
        '<div class="weekly-score-grid"><div><h4>Three fixed score conditions</h4>'
        '<ol class="weekly-score-rules"><li><strong>INTO beats SPY</strong><span>R(INTO) &gt; R(SPY)</span></li>'
        "<li><strong>FROM trails SPY</strong><span>R(FROM) &lt; R(SPY)</span></li>"
        "<li><strong>INTO beats FROM</strong><span>R(INTO) &gt; R(FROM)</span></li></ol>"
        "<p>3/3 = Confirmed · 2/3 = Partial · 0-1/3 = Disconfirmed. Equality does not pass.</p></div>"
        '<div class="weekly-ledger"><h4>Recent frozen weeks</h4><div class="table-wrap"><table>'
        "<thead><tr><th>Target week</th><th>FROM</th><th>INTO</th><th>Status</th><th>Score</th></tr></thead>"
        f"<tbody>{_weekly_history_rows(weekly.get('weeks'))}</tbody></table></div></div></div>"
        '<p class="weekly-boundary"><strong>Demand/flow proxy — not actual ETF fund flows:</strong> '
        f"{_html(_weekly_claim_text(weekly.get('claim_boundary')))} "
        "Price and volume do not identify investors or institutional capital.</p>"
        '<p class="weekly-cash-boundary"><strong>Cash boundary:</strong> $0 is eligible from this '
        "weekly study. It cannot alter the A+ cohort, count toward its 65% gate, size a position, "
        "or authorize any trade. The user remains in cash unless a separate human decision is made.</p></div>"
    )


def _paper_live_test_panel(value: object) -> str:
    """Render the frozen A+ prospective paper-study status without implying cash authority."""

    if not isinstance(value, Mapping):
        return (
            '<div class="paper-study-empty"><strong>Paper cohort not active</strong>'
            "<p>No frozen A+ paper-study ledger was supplied with this report.</p></div>"
        )

    scorecard_value = value.get("scorecard")
    scorecard = scorecard_value if isinstance(scorecard_value, Mapping) else {}
    sample_value = scorecard.get("sample")
    sample = sample_value if isinstance(sample_value, Mapping) else {}
    metrics_value = scorecard.get("metrics")
    metrics = metrics_value if isinstance(metrics_value, Mapping) else {}
    coverage_value = scorecard.get("coverage")
    coverage = coverage_value if isinstance(coverage_value, Mapping) else {}
    promotion_value = scorecard.get("promotion")
    promotion = promotion_value if isinstance(promotion_value, Mapping) else {}
    criteria_value = promotion.get("criteria")
    criteria = criteria_value if isinstance(criteria_value, Mapping) else {}

    issuance_value = value.get("current_issuance")
    issuance = issuance_value if isinstance(issuance_value, Mapping) else {}
    campaign_value = issuance.get("campaign")
    campaign = campaign_value if isinstance(campaign_value, Mapping) else {}
    selected_value = campaign.get("selected_candidate")
    selected = selected_value if isinstance(selected_value, Mapping) else {}
    campaign_status = _text(campaign.get("status"), fallback="NOT YET ISSUED").upper()
    candidate = (
        f"{_text(selected.get('symbol'))} · {_text(selected.get('sector'))}"
        if selected
        else "No eligible A+ setup"
    )
    target_value = issuance.get("target_session")
    target = target_value if isinstance(target_value, Mapping) else {}
    target_session = _text(target.get("session_date"), fallback="Not issued")
    entry_session = _text(campaign.get("entry_session"), fallback="—")
    exit_session = _text(campaign.get("exit_session"), fallback="—")

    resolved = int(_number(sample.get("resolved_primary_count")) or 0)
    wins = int(_number(sample.get("win_count")) or 0)
    losses = int(_number(sample.get("loss_count")) or 0)
    pending = int(_number(sample.get("pending_primary_count")) or 0)
    decisions = int(_number(coverage.get("observed_target_sessions")) or 0)
    win_rate = _fmt_percent(metrics.get("observed_win_rate_pct"), 1, signed=False)
    wilson = _fmt_percent(metrics.get("wilson_95_lower_bound_pct"), 1, signed=False)
    mean_return = _fmt_percent(metrics.get("mean_net_return_pct"), 2)
    median_return = _fmt_percent(metrics.get("median_net_return_pct"), 2)
    drawdown = _fmt_percent(metrics.get("maximum_compounded_drawdown_pct"), 2, signed=False)
    worst_trade = _fmt_percent(metrics.get("worst_trade_pct"), 2)
    coverage_pct = _fmt_percent(coverage.get("operational_coverage_pct"), 1, signed=False)
    mfe_rate = _fmt_percent(metrics.get("mfe_3pct_hit_rate_pct"), 1, signed=False)
    profit_factor_value = _number(metrics.get("profit_factor"))
    profit_factor_status = _text(metrics.get("profit_factor_status"), fallback="UNAVAILABLE")
    profit_factor = (
        "∞ · no losses"
        if profit_factor_status == "POSITIVE_WITH_NO_LOSSES"
        else _fmt_number(profit_factor_value, 2, signed=False)
    )
    promotion_status = _text(
        promotion.get("status"), fallback="PAPER_ONLY_NOT_REVIEW_ELIGIBLE"
    ).upper()

    gate_rows = (
        ("Resolved primary setups", f"{resolved} / 50", criteria.get("resolved_primary_campaigns")),
        ("Observed win rate", f"{win_rate} / ≥65.0%", criteria.get("observed_win_rate")),
        ("95% Wilson lower bound", f"{wilson} / >50.0%", criteria.get("wilson_95_lower_bound")),
        (
            "Consecutive target decisions",
            f"{decisions} / 126",
            criteria.get("consecutive_observed_target_sessions"),
        ),
        ("Operational coverage", f"{coverage_pct} / ≥95.0%", criteria.get("operational_coverage")),
    )
    gates = "".join(
        '<li><span class="paper-gate-marker '
        + ("pass" if passed is True else "pending")
        + '">'
        + ("Pass" if passed is True else "Pending")
        + f"</span><div><strong>{_html(label)}</strong><small>{_html(readout)}</small></div></li>"
        for label, readout, passed in gate_rows
    )

    shadow_value = value.get("shadow_factors")
    shadow_rows = _rows(shadow_value)
    shadow_names = ", ".join(
        _text(row.get("name")) for row in shadow_rows if not _is_missing(row.get("name"))
    )
    if not shadow_names:
        shadow_names = "None supplied"

    return (
        '<div class="paper-study-panel">'
        '<div class="paper-study-hero"><div><span class="eyebrow">Frozen prospective cohort</span>'
        "<h3>A+ PAPER SETUP</h3><p>A+ is MRIE's strictest predeclared paper condition. "
        "It is not perfect, guaranteed, or a recommendation.</p></div>"
        f'<strong class="conclusion-status {_state_class(promotion_status)}">'
        f"{_html(promotion_status)}</strong></div>"
        '<div class="paper-study-grid"><article class="paper-current">'
        f'<span class="paper-label">Current target · {_html(target_session)}</span>'
        f"<h4>{_html(candidate)}</h4>"
        f'<strong class="paper-campaign-status">{_html(campaign_status)}</strong>'
        f"<p>Paper entry: adjusted open {_html(entry_session)} · fixed exit: adjusted close "
        f"{_html(exit_session)} · 10 bps round-trip research friction.</p>"
        '<p class="paper-rule">A WIN requires a positive return after friction and gross '
        "outperformance versus SPY over the identical five-session window.</p></article>"
        '<dl class="paper-metrics">'
        f"<div><dt>Resolved sample</dt><dd>{resolved} / 50</dd></div>"
        f"<div><dt>Wins · losses</dt><dd>{wins} · {losses}</dd></div>"
        f"<div><dt>Pending primary</dt><dd>{pending}</dd></div>"
        f"<div><dt>Win rate</dt><dd>{_html(win_rate)}</dd></div>"
        f"<div><dt>Wilson lower 95%</dt><dd>{_html(wilson)}</dd></div>"
        f"<div><dt>Profit factor</dt><dd>{_html(profit_factor)}</dd></div>"
        f"<div><dt>Mean · median net</dt><dd>{_html(mean_return)} · {_html(median_return)}</dd></div>"
        f"<div><dt>Drawdown · worst</dt><dd>{_html(drawdown)} · {_html(worst_trade)}</dd></div>"
        f"<div><dt>Reached +3% MFE</dt><dd>{_html(mfe_rate)} · descriptive only</dd></div>"
        f"<div><dt>Coverage</dt><dd>{_html(coverage_pct)}</dd></div>"
        "</dl></div>"
        f'<ul class="paper-gates">{gates}</ul>'
        '<div class="paper-shadow"><strong>Shadow research only</strong>'
        f"<p>{_html(shadow_names)}. These ideas cannot change A+ v1 while its cohort is running.</p>"
        "</div>"
        '<p class="paper-boundary"><strong>Cash gate:</strong> $0 is eligible now. Even a full '
        "pass changes the state only to REVIEW ELIGIBLE — NOT CASH AUTHORITY. Every trade decision "
        "remains manual and outside MRIE.</p></div>"
    )


def _prospective_ledger_panel(value: object) -> str:
    """Render the daily prospective ledger without scoring operational failures."""

    if not isinstance(value, Mapping):
        return (
            '<div class="evidence-empty"><strong>Daily ledger not active</strong>'
            "<p>No retained daily prospective scorecard was supplied with this report.</p></div>"
        )
    scorecard_value = value.get("scorecard")
    scorecard = scorecard_value if isinstance(scorecard_value, Mapping) else {}
    sample_value = scorecard.get("sample")
    sample = sample_value if isinstance(sample_value, Mapping) else {}
    coverage_value = scorecard.get("coverage")
    coverage = coverage_value if isinstance(coverage_value, Mapping) else {}
    accuracy_value = scorecard.get("directional_accuracy")
    accuracy = accuracy_value if isinstance(accuracy_value, Mapping) else {}

    scheduled = int(_number(sample.get("scheduled_target_count")) or 0)
    timely = int(_number(sample.get("timely_issuance_count")) or 0)
    missed = int(_number(sample.get("missed_issuance_count")) or 0)
    resolved = int(_number(sample.get("primary_resolution_count")) or 0)
    missed_vintage = int(_number(sample.get("missed_primary_source_vintage_count")) or 0)
    pending = int(_number(sample.get("pending_target_count")) or 0)
    denominator = int(_number(accuracy.get("denominator")) or 0)
    wins = int(_number(accuracy.get("wins")) or 0)
    losses = int(_number(accuracy.get("losses")) or 0)
    coverage_pct = _fmt_percent(coverage.get("operational_coverage_pct"), 1, signed=False)
    accuracy_pct = _fmt_percent(accuracy.get("observed_accuracy_pct"), 1, signed=False)

    status_rows = _rows(scorecard.get("operational_statuses"))
    statuses = "".join(
        "<li><strong>"
        + _html(row.get("target_session"))
        + " · "
        + _html(row.get("code"))
        + "</strong><span>"
        + _html(row.get("reason"))
        + "</span></li>"
        for row in status_rows
    )
    if not statuses:
        statuses = "<li><strong>No operational exceptions retained</strong></li>"
    return (
        '<div class="evidence-panel">'
        '<div class="evidence-heading"><div><span>Frozen daily paper cohort</span>'
        "<strong>DAILY PROSPECTIVE LEDGER</strong></div><p>Missed issuances and missed "
        "zero-lag source vintages remain explicit, immutable, and excluded from directional "
        "accuracy.</p></div>"
        '<dl class="evidence-metrics">'
        f"<div><dt>Scheduled targets</dt><dd>{scheduled}</dd></div>"
        f"<div><dt>Timely issuances</dt><dd>{timely}</dd></div>"
        f"<div><dt>Missed issuances</dt><dd>{missed}</dd></div>"
        f"<div><dt>Primary resolutions</dt><dd>{resolved}</dd></div>"
        f"<div><dt>Missed source vintages</dt><dd>{missed_vintage}</dd></div>"
        f"<div><dt>Pending targets</dt><dd>{pending}</dd></div>"
        f"<div><dt>Operational coverage</dt><dd>{_html(coverage_pct)}</dd></div>"
        f"<div><dt>Directional accuracy</dt><dd>{wins}-{losses} / {_html(accuracy_pct)} "
        f"(n={denominator})</dd></div></dl>"
        '<ul class="hypothesis-list">' + statuses + "</ul>"
        '<p class="chart-note">Abstentions and operational statuses are never counted as wins '
        "or losses. Research support only; no cash authority.</p></div>"
    )


def _diagnostic_identifier(value: object, *, fallback: str = "Not supplied") -> str:
    """Turn a retained machine identifier into a plain-language label."""

    text = _text(value, fallback=fallback).strip()
    if not text:
        return fallback
    return text.replace("_", " ").lower().capitalize()


def _diagnostic_value(value: object) -> str:
    if isinstance(value, bool):
        return "Yes" if value else "No"
    number = _number(value)
    if number is not None:
        return f"{number:+.4f}".rstrip("0").rstrip(".")
    return _text(value)


def _outcome_diagnostic_panel(value: object) -> str:
    """Render a derived explanation without changing the retained daily record."""

    if not isinstance(value, Mapping):
        return (
            '<div class="outcome-diagnostic pending"><h4>Assessment pending</h4>'
            "<p>The outcome diagnosis waits for an eligible target-session close. "
            "No result or explanation is inferred early.</p></div>"
        )

    assessment = value.get("assessment")
    assessment_map = assessment if isinstance(assessment, Mapping) else {}
    hints = _rows(value.get("testable_independent_variable_hints"))
    candidate_tests = _rows(value.get("candidate_fix_tests"))

    hint_items = "".join(
        "<li><strong>"
        + _html(_diagnostic_identifier(row.get("variable")))
        + " · "
        + _html(_diagnostic_value(row.get("value")))
        + "</strong><span>"
        + _html(row.get("hypothesis_to_test"), fallback="No test hypothesis supplied.")
        + "</span></li>"
        for row in hints
    )
    if not hint_items:
        hint_items = (
            "<li><strong>No retained predictor candidates</strong>"
            "<span>This diagnostic did not supply a pre-session variable test.</span></li>"
        )

    test_items = "".join(
        "<li><strong>"
        + _html(_diagnostic_identifier(row.get("test")))
        + "</strong><span>"
        + _html(row.get("proposal"), fallback="No walk-forward test proposal supplied.")
        + " · "
        + _html(_diagnostic_identifier(row.get("status")))
        + "</span></li>"
        for row in candidate_tests
    )
    if not test_items:
        test_items = (
            "<li><strong>No candidate change is proposed</strong>"
            "<span>The frozen policy remains unchanged.</span></li>"
        )

    return (
        '<div class="outcome-diagnostic"><h4>Daily outcome diagnosis</h4>'
        '<dl class="diagnostic-summary">'
        "<div><dt>Assessment</dt><dd>"
        + _html(_diagnostic_identifier(assessment_map.get("status")))
        + "</dd></div><div><dt>Mechanical reason</dt><dd>"
        + _html(
            assessment_map.get("mechanical_reason"),
            fallback="No mechanical outcome explanation was supplied.",
        )
        + "</dd></div><div><dt>Pre-session evidence</dt><dd>"
        + _html(
            assessment_map.get("pre_session_evidence_summary"),
            fallback="No frozen pre-session evidence summary was supplied.",
        )
        + "</dd></div></dl>"
        '<h5>Candidate variables to test</h5><ul class="diagnostic-list">'
        + hint_items
        + '</ul><h5>Possible fixes to test prospectively</h5><ul class="diagnostic-list">'
        + test_items
        + '</ul><p class="diagnostic-boundary">'
        + _html(
            value.get("method_boundary"),
            fallback=(
                "Derived descriptive review only; predictor candidates are not causal "
                "proof and do not authorize trading."
            ),
        )
        + " Predictor candidates are not proof of statistical independence or causation. "
        "Research support only; no cash authority.</p></div>"
    )


def _hypothesis_review_panel(value: object) -> str:
    """Render daily frozen hypotheses beside their retained outcomes."""

    if not isinstance(value, Mapping):
        return (
            '<div class="evidence-empty"><strong>No retained daily comparison is available yet.</strong>'
            "<p>The next completed eligible daily horizon will appear here without hindsight edits.</p></div>"
        )
    items = [
        item
        for item in _rows(value.get("items"))
        if _text(item.get("study"), fallback="").strip().upper() == "DAILY NEXT-SESSION"
    ]
    if not items:
        return (
            '<div class="evidence-empty"><strong>No retained daily comparison is available yet.</strong>'
            "<p>Pending and resolved daily paper hypotheses will appear here.</p></div>"
        )
    cards: list[str] = []
    for item in items:
        verdict = str(item.get("verdict") or "NOT SCORED")
        normalized = verdict.upper()
        tone = (
            "up"
            if normalized in {"WIN", "CONFIRMED ROTATION"}
            else "down"
            if normalized in {"LOSS", "DISCONFIRMED"}
            else ""
        )
        cards.append(
            f'<article class="context-card {tone}"><span>{_html(item.get("study"))}</span>'
            f"<strong>{_html(verdict)}</strong><dl>"
            f"<div><dt>Target</dt><dd>{_html(item.get('target'))}</dd></div>"
            f"<div><dt>Measurement</dt><dd>{_html(item.get('measurement_window'))}</dd></div>"
            f"<div><dt>What we expected</dt><dd>{_html(item.get('hypothesis'))}</dd></div>"
            f"<div><dt>What happened</dt><dd>{_html(item.get('observed'))}</dd></div>"
            f"<div><dt>Why</dt><dd>{_html(item.get('why'))}</dd></div>"
            f"<div><dt>Scoring rule</dt><dd>{_html(item.get('scoring_note'))}</dd></div>"
            "</dl>" + _outcome_diagnostic_panel(item.get("outcome_diagnostic")) + "</article>"
        )
    return (
        '<div class="evidence-panel"><div class="evidence-heading"><div>'
        "<span>Daily frozen expectations, retained outcomes</span><strong>NO HINDSIGHT REWRITES</strong>"
        "</div><p>Each daily verdict comes from the immutable paper ledger. Pending horizons remain "
        "unscored, and explicit abstentions never become wins.</p></div>"
        '<div class="context-grid" style="margin-top:16px">'
        + "".join(cards)
        + '</div><p class="chart-note">'
        + _html(value.get("claim_boundary"))
        + "</p></div>"
    )


def _deployment_policy(analysis: Mapping[str, object]) -> dict[str, object]:
    """Return the dated, manual capital-deployment planning snapshot.

    The market analysis may keep the framework at Cash or advance it to Watch,
    but it can never move the user into an invested state.  Initial Tranche,
    Add, and Exit are deliberately manual decisions outside the model.
    """

    next_day = analysis.get("next_day_hypotheses")
    headline: object = None
    if isinstance(next_day, Mapping):
        headline = next_day.get("headline")
    next_status = ""
    if isinstance(headline, Mapping):
        next_status = _text(headline.get("status"), fallback="").strip().upper()
    normalized_next_status = next_status.replace("-", "_").replace(" ", "_")

    daily_conclusion = analysis.get("daily_conclusion")
    daily_status = ""
    candidate_symbol = ""
    if isinstance(daily_conclusion, Mapping):
        daily_status = _text(daily_conclusion.get("status"), fallback="").strip().upper()
        candidate_symbol = _text(daily_conclusion.get("candidate_symbol"), fallback="").strip()

    paper_value = analysis.get("paper_live_test")
    paper = paper_value if isinstance(paper_value, Mapping) else None
    promotion_status = ""
    if paper is not None:
        scorecard_value = paper.get("scorecard")
        if isinstance(scorecard_value, Mapping):
            promotion_value = scorecard_value.get("promotion")
            if isinstance(promotion_value, Mapping):
                promotion_status = _text(promotion_value.get("status"), fallback="").upper()

    if promotion_status == "REVIEW_ELIGIBLE_NOT_CASH_AUTHORITY":
        research_gate = "CASH REVIEW ELIGIBLE"
        research_reason = (
            "The frozen paper cohort passed its evidence thresholds. This permits human cash "
            "review only; it does not authorize a transaction."
        )
    elif paper is not None:
        research_gate = "PAPER ONLY"
        research_reason = (
            "The A+ cohort is collecting prospective results. Real-cash eligibility remains $0."
        )
    elif "NO_CLEAR_SETUP" in normalized_next_status or "ABSTAIN" in normalized_next_status:
        research_gate = "CASH"
        research_reason = (
            "The frozen next-session policy reports no clear setup, so no capital stage "
            "is eligible."
        )
    elif candidate_symbol or "WATCH" in daily_status:
        research_gate = "WATCH"
        research_reason = (
            "A research candidate exists, but the user must confirm every entry gate before "
            "capital is committed."
        )
    else:
        research_gate = "CASH"
        research_reason = "No separately supported setup is available for staged deployment."

    return {
        "schema_version": "mrie.manual_deployment_policy.v1",
        "planning_as_of": "2026-11-28",
        "basis": "User-declared illustrative planning snapshot; not synced to an account.",
        "mode": "RESEARCH_ONLY_NO_AUTOMATION",
        "tactical_sleeve_dollars": 85_000,
        "research_gate": research_gate,
        "research_reason": research_reason,
        "current_stage": "CASH",
        "maximum_staged_exposure_dollars": 34_000,
        "retained_reserve_dollars": 51_000,
        "default_planned_loss_cap_dollars": 425,
        "absolute_planned_loss_ceiling_dollars": 850,
        "manual_watchlist": ["NVDA", "SNDK", "AMD", "INTC", "LKQ"],
        "stages": [
            {
                "id": "cash",
                "label": "Cash",
                "amount": "$85,000 available",
                "gate": "Stay uncommitted while the daily conclusion is NO SETUP, weak, or conflicting.",
            },
            {
                "id": "watch",
                "label": "Watch",
                "amount": "$0 committed",
                "gate": (
                    "Require a Rising or Possible next sector with improving 5-day and 20-day "
                    "relative strength."
                ),
            },
            {
                "id": "initial-tranche",
                "label": "Initial Tranche",
                "amount": "+$8,500 · 10%",
                "gate": (
                    "User-only step after a successful retest or higher low, positive signed-volume "
                    "confirmation, improving rank and score, and a written invalidation."
                ),
            },
            {
                "id": "add",
                "label": "Add",
                "amount": "Up to 2 x $12,750 · $34,000 maximum",
                "gate": (
                    "Each addition needs fresh confirmation: persistent relative strength and volume, "
                    "then top-three or confirmed sector leadership."
                ),
            },
            {
                "id": "exit",
                "label": "Exit",
                "amount": "Return proceeds to cash",
                "gate": (
                    "User-only step when the written invalidation breaks, leadership is lost, relative "
                    "strength reverses, or the research horizon ends."
                ),
            },
        ],
    }


def _deployment_panel(policy: Mapping[str, object]) -> str:
    research_gate = _text(policy.get("research_gate"), fallback="CASH").strip().upper()
    current_stage = _text(policy.get("current_stage"), fallback="CASH").strip().upper()
    stages = _rows(policy.get("stages"))
    step_items: list[str] = []
    for index, stage in enumerate(stages, start=1):
        stage_id = _text(stage.get("id"), fallback=f"stage-{index}").strip()
        label = _pick(stage, "label", default=f"Stage {index}")
        amount = _pick(stage, "amount", default="Not specified")
        gate = _pick(stage, "gate", default="Manual review required.")
        is_current = stage_id.replace("-", "_").upper() == current_stage.replace("-", "_")
        active_class = " active" if is_current else ""
        current_attribute = ' aria-current="step"' if is_current else ""
        status_label = "Current user stage" if is_current else f"Step {index}"
        step_items.append(
            f'<li class="deployment-step{active_class}"{current_attribute}>'
            f'<span class="deployment-step-number">{_html(status_label)}</span>'
            f"<h3>{_html(label)}</h3><strong>{_html(amount)}</strong>"
            f"<p>{_html(gate)}</p></li>"
        )

    watchlist_value = policy.get("manual_watchlist")
    watchlist_items = (
        watchlist_value
        if isinstance(watchlist_value, Sequence)
        and not isinstance(watchlist_value, (str, bytes, bytearray))
        else []
    )
    watchlist = ", ".join(_text(item) for item in watchlist_items if not _is_missing(item))
    sleeve = _fmt_number(policy.get("tactical_sleeve_dollars"), 0, signed=False)
    maximum_exposure = _fmt_number(policy.get("maximum_staged_exposure_dollars"), 0, signed=False)
    retained_reserve = _fmt_number(policy.get("retained_reserve_dollars"), 0, signed=False)
    default_loss_cap = _fmt_number(policy.get("default_planned_loss_cap_dollars"), 0, signed=False)
    absolute_loss_cap = _fmt_number(
        policy.get("absolute_planned_loss_ceiling_dollars"), 0, signed=False
    )
    return (
        '<div class="deployment-panel">'
        '<div class="deployment-summary">'
        '<div class="deployment-posture"><span>MRIE research gate</span>'
        f'<strong class="conclusion-status {_state_class(research_gate)}">'
        f"{_html(research_gate)}</strong><p>{_html(policy.get('research_reason'))}</p>"
        '<span class="deployment-user-stage">User deployment stage</span>'
        f'<strong class="conclusion-status {_state_class(current_stage)}">'
        f"{_html(current_stage)}</strong></div>"
        '<dl class="deployment-metrics">'
        f"<div><dt>Planning sleeve</dt><dd>${sleeve}</dd></div>"
        "<div><dt>Eligible now</dt><dd>$0</dd></div>"
        f"<div><dt>Maximum staged exposure</dt><dd>"
        f"${maximum_exposure}</dd></div>"
        f"<div><dt>Retained reserve</dt><dd>${retained_reserve}</dd></div>"
        "</dl></div>"
        '<ol class="deployment-steps">' + "".join(step_items) + "</ol>"
        '<div class="deployment-guardrails">'
        "<div><span>Risk budget per idea</span>"
        f"<strong>${default_loss_cap} (0.5%) default · ${absolute_loss_cap} (1.0%) absolute ceiling</strong>"
        "<p>Choose the loss cap before entry. Position size equals that cap divided by the "
        "distance to the written invalidation; breaching the invalidation never authorizes "
        "averaging down.</p></div>"
        "<div><span>Manual watchlist</span>"
        f"<strong>{_html(watchlist, fallback='None supplied')}</strong>"
        "<p>These stocks are user-selected observations only. The current MVP scores sector "
        "ETFs, so it does not assign these names a Rotation Score or entry state.</p></div></div>"
        '<p class="deployment-boundary"><strong>Manual control:</strong> '
        "MRIE may classify the research gate as Cash or Watch; during a frozen live study it may "
        "instead show Paper Only or Cash Review Eligible. It never deploys cash. "
        "Only the user can enter Initial Tranche, Add, or Exit. This display creates no order, "
        "brokerage instruction, or automatic execution. Dollar amounts are a user-declared planning "
        f"snapshot dated {_html(policy.get('planning_as_of'))}, not a live account balance.</p></div>"
    )


def render_dashboard(analysis: Mapping[str, object], metadata: Mapping[str, object]) -> str:
    """Return a complete, portable MRIE market-rotation dashboard.

    The function performs no file, network, clock, or environment access, so the
    same inputs always produce the same bytes.
    """

    rankings = sorted(_rows(analysis.get("current_rankings")), key=_ranking_sort_key)
    episodes = _rows(analysis.get("episodes"))
    handoffs = _rows(analysis.get("handoffs"))
    outcomes = _rows(analysis.get("forward_outcomes"))
    context = _rows(analysis.get("context"))
    include_absolute_outcomes = _has_absolute_outcome_metrics(outcomes)

    leaders, rising, weakening, possible_next = select_signal_groups(rankings)
    deployment_policy = _deployment_policy(analysis)

    source = _pick(metadata, "source", "provider", default="Public end-of-day market data")
    retrieved_at = _pick(metadata, "retrieved_at_utc", "retrieved_at", "generated_at")
    last_session = _pick(metadata, "last_session", default=analysis.get("as_of_date"))
    run_id = _pick(metadata, "run_id", default="local-mvp")
    row_count = _pick(metadata, "row_count")
    symbol_count = _pick(metadata, "symbol_count")
    claim_label = _pick(
        analysis,
        "claim_label",
        default="Demand/flow proxies — not actual ETF fund flows",
    )

    template = Template(_DASHBOARD_TEMPLATE)
    return template.substitute(
        as_of=_html(last_session),
        retrieved_at=_html(retrieved_at),
        source=_html(source),
        run_id=_html(run_id),
        row_count=_html(row_count),
        symbol_count=_html(symbol_count),
        claim_label=_html(claim_label),
        leader_items=_signal_list(leaders, "Score"),
        rising_items=_signal_list(rising, "Score"),
        weakening_items=_signal_list(weakening, "Score"),
        next_items=_signal_list(possible_next, "Score"),
        hypothesis_review_panel=_hypothesis_review_panel(analysis.get("hypothesis_review")),
        weekly_rotation_panel=_weekly_rotation_panel(
            analysis.get("weekly_rotation_game", analysis.get("weekly_rotation"))
        ),
        prospective_ledger_panel=_prospective_ledger_panel(analysis.get("prospective_ledger")),
        paper_live_test_panel=_paper_live_test_panel(analysis.get("paper_live_test")),
        deployment_panel=_deployment_panel(deployment_policy),
        ranking_rows=_ranking_rows(rankings),
        episode_rows=_episode_rows(episodes),
        handoff_items=_handoff_items(handoffs),
        outcome_absolute_headers=(
            "<th>Positive return</th><th>Mean return</th><th>Median return</th>"
            if include_absolute_outcomes
            else ""
        ),
        outcome_rows=_outcome_rows(outcomes, include_absolute=include_absolute_outcomes),
        context_cards=_context_cards(context),
        methodology_items=_methodology_items(analysis.get("methodology")),
        weight_items=_weight_items(analysis.get("weights")),
        data_quality=_data_quality_text(analysis.get("data_quality")),
        precursor_backtest_panel=_precursor_backtest_panel(analysis.get("precursor_backtest")),
        next_session_panel=_next_session_panel(
            analysis.get("next_day_hypotheses"),
            daily_view=analysis.get("daily_hypothesis"),
        ),
        daily_conclusion_panel=_daily_conclusion_panel(analysis.get("daily_conclusion")),
        embedded_json=_embedded_json(analysis, metadata, deployment_policy),
    )


_DASHBOARD_TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="color-scheme" content="dark">
  <meta name="mrie-run-id" content="$run_id">
  <title>MRIE — Market Rotation Dashboard</title>
  <style>
    :root { --bg:#071016;--panel:#0e1b23;--panel2:#11232d;--line:#203640;--ink:#e8f0ee;--muted:#91a7a8;--mint:#55e6ae;--cyan:#58c7dd;--amber:#f4c86b;--red:#f07e78;--shadow:0 18px 50px rgba(0,0,0,.22);font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif }
    * { box-sizing:border-box }
    body { margin:0;background:radial-gradient(circle at 78% -10%,rgba(34,112,116,.25),transparent 35%),var(--bg);color:var(--ink);font-variant-numeric:tabular-nums }
    a { color:inherit } button,select { font:inherit }
    .shell { width:min(1500px,calc(100% - 40px));margin:0 auto;padding:34px 0 72px }
    .masthead { display:flex;justify-content:space-between;gap:28px;align-items:flex-end;padding:20px 0 28px;border-bottom:1px solid var(--line) }
    .eyebrow { color:var(--mint);font-size:.73rem;font-weight:800;letter-spacing:.17em;text-transform:uppercase }
    h1 { max-width:780px;margin:10px 0 8px;font-family:Georgia,"Times New Roman",serif;font-size:clamp(2.15rem,4vw,4.5rem);font-weight:500;line-height:.98;letter-spacing:-.035em }
    .masthead p { max-width:760px;margin:0;color:var(--muted);font-size:1.02rem;line-height:1.55 }
    .as-of { min-width:190px;text-align:right }.as-of span { display:block;color:var(--muted);font-size:.73rem;letter-spacing:.12em;text-transform:uppercase }.as-of strong { display:block;margin-top:5px;font-family:Georgia,serif;font-size:1.5rem;font-weight:500 }
    .source-banner { display:grid;grid-template-columns:minmax(170px,1fr) minmax(170px,1.2fr) minmax(170px,1fr) minmax(260px,2.2fr);gap:1px;margin:24px 0;background:var(--line);border:1px solid var(--line);border-radius:12px;overflow:hidden;box-shadow:var(--shadow) }
    .source-banner div { padding:14px 16px;background:#0b171e }.source-banner span { display:block;color:var(--muted);font-size:.68rem;letter-spacing:.1em;text-transform:uppercase }.source-banner strong { display:block;margin-top:5px;font-size:.9rem;font-weight:650;white-space:nowrap;overflow:hidden;text-overflow:ellipsis }.source-banner .caveat { background:#142019 }.source-banner .caveat strong { color:#c9f6de;white-space:normal }
    .signal-grid { display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:18px 0 34px }.signal-card { min-height:240px;padding:20px;border:1px solid var(--line);border-radius:14px;background:linear-gradient(150deg,rgba(18,40,48,.96),rgba(10,24,31,.96));box-shadow:var(--shadow) }.signal-card header { display:flex;justify-content:space-between;align-items:baseline;margin-bottom:12px }.signal-card h2 { margin:0;font-size:1rem }.signal-card header span { color:var(--muted);font-size:.7rem;text-transform:uppercase;letter-spacing:.08em }.signal-card ul,.handoffs { margin:0;padding:0;list-style:none }.signal-item { display:flex;align-items:center;justify-content:space-between;gap:12px;padding:12px 0;border-top:1px solid rgba(145,167,168,.15) }.signal-item span:first-child { min-width:0 }.signal-item strong { font-size:1rem }.signal-item small { display:block;color:var(--muted);font-size:.7rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis }.signal-value { color:var(--muted);font-size:.68rem;text-align:right }.signal-value b { display:block;color:var(--ink);font-size:1.05rem }.signal-empty { padding:20px 0;color:var(--muted);font-size:.82rem;border-top:1px solid rgba(145,167,168,.15) }
    section { margin-top:42px }.section-head { display:flex;align-items:end;justify-content:space-between;gap:20px;margin-bottom:15px }.section-head h2 { margin:0;font-family:Georgia,serif;font-size:clamp(1.55rem,2.4vw,2.4rem);font-weight:500 }.section-head p { max-width:620px;margin:0;color:var(--muted);font-size:.84rem;line-height:1.5;text-align:right }
    .table-wrap { overflow:auto;border:1px solid var(--line);border-radius:14px;background:var(--panel);box-shadow:var(--shadow) } table { width:100%;border-collapse:collapse;font-size:.8rem } th,td { padding:12px 11px;text-align:right;white-space:nowrap;border-bottom:1px solid rgba(145,167,168,.13) } thead th { position:sticky;top:0;z-index:1;background:#13242d;color:var(--muted);font-size:.66rem;font-weight:750;letter-spacing:.06em;text-transform:uppercase } thead th:first-child,tbody th { text-align:left;position:sticky;left:0;background:#102029 } tbody th small { display:block;color:var(--muted);font-size:.64rem;font-weight:400 } tbody tr:hover td,tbody tr:hover th { background-color:#152932 }.sort-button { padding:0;border:0;background:none;color:inherit;text-transform:inherit;letter-spacing:inherit;font-weight:inherit;cursor:pointer }.sort-button::after { content:" ↕";opacity:.35 }.state { font-size:.68rem;font-weight:800;letter-spacing:.04em;text-transform:uppercase }.state.positive { color:var(--mint) }.state.watch { color:var(--cyan) }.state.negative { color:var(--red) }.state.neutral { color:var(--muted) }.empty-table { color:var(--muted);text-align:center!important;padding:28px!important }
    .chart-panel { padding:18px 20px 12px;border:1px solid var(--line);border-radius:14px;background:var(--panel);box-shadow:var(--shadow) }.chart-toolbar { display:flex;justify-content:space-between;align-items:center;gap:15px;margin-bottom:6px }.chart-toolbar label { color:var(--muted);font-size:.76rem }.chart-toolbar select { margin-left:8px;padding:7px 30px 7px 10px;color:var(--ink);background:#142832;border:1px solid #2a4652;border-radius:7px }.legend { display:flex;flex-wrap:wrap;justify-content:flex-end;gap:10px;color:var(--muted);font-size:.7rem }.legend i { display:inline-block;width:9px;height:9px;margin-right:4px;border-radius:50% }.chart-scroll { width:100%;overflow:hidden }.chart-scroll svg { width:100%;height:auto;min-height:280px }.chart-note { margin:5px 0 0;color:var(--muted);font-size:.72rem }
    .history-grid,.method-grid { display:grid;grid-template-columns:minmax(0,2fr) minmax(300px,1fr);gap:14px }.panel { padding:18px;border:1px solid var(--line);border-radius:14px;background:var(--panel);box-shadow:var(--shadow) }.panel h3 { margin:0 0 14px;font-family:Georgia,serif;font-size:1.35rem;font-weight:500 }.handoff-item { display:grid;grid-template-columns:100px 1fr;gap:14px;padding:14px 0;border-top:1px solid rgba(145,167,168,.15) }.handoff-date { color:var(--muted);font-size:.72rem }.handoff-item i { margin:0 8px;color:var(--mint);font-style:normal }.handoff-item small { display:block;margin-top:4px;color:var(--muted);font-size:.7rem }
    .context-grid { display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px }.context-card { position:relative;padding:16px;border:1px solid var(--line);border-radius:11px;background:var(--panel2);overflow:hidden }.context-card::before { content:"";position:absolute;top:0;left:0;width:100%;height:2px;background:var(--muted) }.context-card.up::before { background:var(--mint) }.context-card.down::before { background:var(--red) }.context-card>span { color:var(--muted);font-size:.7rem;font-weight:800;letter-spacing:.08em }.context-card>strong { display:block;min-height:32px;margin:5px 0 12px;font-size:.8rem }.context-card>dl { display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:0 }.context-card>dl div { padding-top:8px;border-top:1px solid rgba(145,167,168,.15) }.context-card dt { color:var(--muted);font-size:.62rem }.context-card dd { margin:3px 0 0;font-weight:700;font-size:.84rem }.outcome-diagnostic { margin-top:16px;padding:14px;border:1px solid rgba(145,167,168,.22);border-radius:9px;background:#0d1c24 }.outcome-diagnostic.pending { color:var(--muted) }.outcome-diagnostic h4 { margin:0 0 11px;font-size:.82rem }.outcome-diagnostic h5 { margin:14px 0 6px;color:var(--muted);font-size:.68rem;letter-spacing:.06em;text-transform:uppercase }.outcome-diagnostic p { margin:0;font-size:.76rem;line-height:1.55 }.diagnostic-summary { display:block!important;margin:0!important }.diagnostic-summary div { padding:8px 0;border-top:1px solid rgba(145,167,168,.15) }.diagnostic-summary dd { font-size:.78rem!important;line-height:1.5 }.diagnostic-list { margin:0;padding:0;list-style:none }.diagnostic-list li { padding:8px 0;border-top:1px solid rgba(145,167,168,.15) }.diagnostic-list strong,.diagnostic-list span { display:block }.diagnostic-list strong { font-size:.73rem }.diagnostic-list span { margin-top:3px;color:var(--muted);font-size:.72rem;line-height:1.45 }.diagnostic-boundary { margin-top:12px!important;padding-top:10px;border-top:1px solid rgba(145,167,168,.2);color:var(--muted) }
    .method-list,.weight-list { margin:0;padding:0;list-style:none }.method-list li,.weight-list li { display:flex;justify-content:space-between;gap:20px;padding:11px 0;border-top:1px solid rgba(145,167,168,.15);color:var(--muted);font-size:.78rem;line-height:1.45 }.method-list strong,.weight-list strong { color:var(--ink) }.method-list span { text-align:right }.quality-note { margin-top:16px;padding:14px;border-left:3px solid var(--amber);background:#211e16;color:#d8cba8;font-size:.78rem;line-height:1.5 }.limitations { margin:0;padding-left:19px;color:var(--muted);font-size:.8rem;line-height:1.65 }
    .evidence-panel { padding:18px 20px;border:1px solid var(--line);border-radius:14px;background:var(--panel);box-shadow:var(--shadow) }.evidence-heading { display:flex;align-items:start;justify-content:space-between;gap:22px }.evidence-heading span { display:block;color:var(--muted);font-size:.65rem;letter-spacing:.1em;text-transform:uppercase }.evidence-heading strong { display:block;margin-top:4px;font-size:.88rem }.evidence-heading p { max-width:700px;margin:0;color:var(--muted);font-size:.78rem;line-height:1.55;text-align:right }.evidence-metrics { display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:1px;margin:16px 0 0;background:var(--line);border:1px solid var(--line);border-radius:9px;overflow:hidden }.evidence-metrics div { padding:12px;background:#102029 }.evidence-metrics dt { color:var(--muted);font-size:.64rem;text-transform:uppercase;letter-spacing:.06em }.evidence-metrics dd { margin:5px 0 0;font-size:1rem;font-weight:750 }.evidence-empty { padding:13px 0;color:var(--muted);font-size:.78rem;line-height:1.55 }.hypothesis-list { margin:4px 0 0;padding:0;list-style:none }.hypothesis-list .signal-item { padding:11px 0 }
    .weekly-study-panel { border:1px solid #4a6f8b;border-radius:18px;background:linear-gradient(145deg,rgba(20,42,58,.99),rgba(8,25,34,.99));box-shadow:0 22px 64px rgba(0,0,0,.3);overflow:hidden }.weekly-study-hero { display:flex;align-items:flex-start;justify-content:space-between;gap:24px;padding:24px 26px;border-bottom:1px solid rgba(145,167,168,.18) }.weekly-study-hero h3 { margin:7px 0 5px;font-family:Georgia,serif;font-size:1.65rem;font-weight:500 }.weekly-study-hero p { max-width:720px;margin:0;color:#aec8d2;font-size:.8rem;line-height:1.55 }.weekly-badges { flex:none;text-align:right }.weekly-badges strong,.weekly-badges span { display:block }.weekly-badges strong { padding:6px 9px;border:1px solid var(--amber);border-radius:999px;color:var(--amber);font-size:.62rem;letter-spacing:.08em }.weekly-badges span { margin-top:7px;color:var(--muted);font-size:.64rem }.weekly-study-grid { display:grid;grid-template-columns:minmax(0,1.35fr) minmax(260px,.65fr);gap:1px;background:rgba(145,167,168,.16) }.weekly-current,.weekly-corroboration { padding:22px;background:rgba(8,27,37,.96) }.weekly-current-head { display:flex;align-items:center;justify-content:space-between;gap:14px }.weekly-current-head>span,.weekly-pair span { color:#8fabb7;font-size:.62rem;letter-spacing:.08em;text-transform:uppercase }.weekly-dates { display:grid;grid-template-columns:1fr 1fr;gap:1px;margin:15px 0;background:rgba(145,167,168,.16);border:1px solid rgba(145,167,168,.16);border-radius:9px;overflow:hidden }.weekly-dates div { padding:12px;background:#102632 }.weekly-dates dt,.weekly-metrics dt,.weekly-current-facts dt { color:#8fabb7;font-size:.59rem;letter-spacing:.06em;text-transform:uppercase }.weekly-dates dd,.weekly-metrics dd,.weekly-current-facts dd { margin:5px 0 0;font-weight:750 }.weekly-pair { display:grid;grid-template-columns:1fr auto 1fr;gap:14px;align-items:center }.weekly-pair>div { min-height:76px;padding:14px;border:1px solid rgba(88,199,221,.2);border-radius:10px;background:rgba(14,42,52,.75) }.weekly-pair strong { display:block;margin-top:7px;font-size:1rem }.weekly-pair i { color:var(--cyan);font-style:normal }.weekly-reason { margin:14px 0 0;color:#aec2c9;font-size:.75rem;line-height:1.55 }.weekly-current-facts { display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1px;margin:14px 0 0;background:rgba(145,167,168,.14);border:1px solid rgba(145,167,168,.14);border-radius:9px;overflow:hidden }.weekly-current-facts div { padding:10px;background:#0d222d }.weekly-current-facts dd { color:#c8d8dc;font-size:.68rem;line-height:1.45 }.weekly-corroboration h4,.weekly-score-grid h4 { margin:0 0 10px;font-family:Georgia,serif;font-size:1.05rem;font-weight:500 }.weekly-corroboration ul { margin:0;padding:0;list-style:none }.weekly-corroboration li { display:flex;justify-content:space-between;gap:12px;padding:10px 0;border-top:1px solid rgba(145,167,168,.15);font-size:.7rem }.weekly-corroboration li span { color:var(--muted);text-align:right }.weekly-empty { color:var(--muted) }.weekly-metrics { display:grid;grid-template-columns:repeat(auto-fit,minmax(125px,1fr));gap:1px;margin:0;background:rgba(145,167,168,.16) }.weekly-metrics div { padding:14px 12px;background:#0c222d }.weekly-metrics dd { color:#e4f0ed;font-family:Georgia,serif;font-size:.88rem }.weekly-score-grid { display:grid;grid-template-columns:minmax(300px,.8fr) minmax(0,1.2fr);gap:18px;padding:20px 22px;border-top:1px solid rgba(145,167,168,.16) }.weekly-score-rules { display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:0;padding:0;list-style:none }.weekly-score-rules li { padding:11px;border:1px solid rgba(88,199,221,.2);border-radius:9px;background:rgba(13,37,47,.8) }.weekly-score-rules strong,.weekly-score-rules span { display:block }.weekly-score-rules strong { font-size:.68rem }.weekly-score-rules span { margin-top:4px;color:var(--muted);font-size:.61rem }.weekly-score-grid p { margin:10px 0 0;color:var(--muted);font-size:.66rem;line-height:1.5 }.weekly-ledger h4 { margin-bottom:10px }.weekly-ledger .table-wrap { box-shadow:none }.weekly-ledger table { font-size:.68rem }.weekly-ledger th,.weekly-ledger td { padding:9px 8px }.weekly-boundary,.weekly-cash-boundary { margin:0;padding:13px 20px;border-top:1px solid rgba(145,167,168,.16);color:#a9c2ca;font-size:.7rem;line-height:1.55 }.weekly-cash-boundary { background:rgba(34,31,20,.72);color:#d5c898 }
    .paper-study-panel { border:1px solid #376857;border-radius:16px;background:linear-gradient(145deg,rgba(17,48,43,.98),rgba(8,25,30,.98));box-shadow:var(--shadow);overflow:hidden }.paper-study-empty { padding:22px;border:1px solid var(--line);border-radius:14px;background:var(--panel) }.paper-study-empty p { margin:6px 0 0;color:var(--muted) }.paper-study-hero { display:flex;align-items:flex-start;justify-content:space-between;gap:24px;padding:22px 24px;border-bottom:1px solid rgba(145,167,168,.17) }.paper-study-hero h3 { margin:7px 0 5px;font-family:Georgia,serif;font-size:1.5rem;font-weight:500 }.paper-study-hero p { max-width:720px;margin:0;color:#a9c7c0;font-size:.78rem;line-height:1.55 }.paper-study-grid { display:grid;grid-template-columns:minmax(300px,.85fr) minmax(520px,1.45fr);gap:1px;background:rgba(145,167,168,.16) }.paper-current,.paper-metrics { background:rgba(8,26,30,.95) }.paper-current { padding:22px }.paper-label { color:#83a99d;font-size:.62rem;letter-spacing:.08em;text-transform:uppercase }.paper-current h4 { margin:9px 0 7px;font-size:1.15rem }.paper-campaign-status { display:inline-block;color:var(--mint);font-size:.7rem;letter-spacing:.07em;text-transform:uppercase }.paper-current p { margin:12px 0 0;color:#9db6b1;font-size:.72rem;line-height:1.55 }.paper-current .paper-rule { color:#c4dcd6 }.paper-metrics { display:grid;grid-template-columns:repeat(5,minmax(0,1fr));margin:0 }.paper-metrics div { padding:17px 13px;border-left:1px solid rgba(145,167,168,.13);border-bottom:1px solid rgba(145,167,168,.13) }.paper-metrics dt { color:#83a99d;font-size:.57rem;letter-spacing:.06em;text-transform:uppercase }.paper-metrics dd { margin:6px 0 0;color:#e4f0ed;font-family:Georgia,serif;font-size:.88rem }.paper-gates { display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:1px;margin:0;padding:0;background:rgba(145,167,168,.16);list-style:none;border-top:1px solid rgba(145,167,168,.16) }.paper-gates li { display:flex;align-items:flex-start;gap:9px;padding:15px 13px;background:rgba(10,31,36,.96) }.paper-gate-marker { flex:none;padding:3px 5px;border:1px solid currentColor;border-radius:999px;font-size:.5rem;font-weight:800;letter-spacing:.05em;text-transform:uppercase }.paper-gate-marker.pass { color:var(--mint) }.paper-gate-marker.pending { color:var(--amber) }.paper-gates strong,.paper-gates small { display:block }.paper-gates strong { font-size:.69rem }.paper-gates small { margin-top:4px;color:#91aaa5;font-size:.62rem;line-height:1.4 }.paper-shadow { padding:15px 20px;border-top:1px solid rgba(145,167,168,.16);background:rgba(12,35,39,.9) }.paper-shadow strong { color:#cfe6df;font-size:.68rem;text-transform:uppercase;letter-spacing:.06em }.paper-shadow p { margin:5px 0 0;color:#8fa9a4;font-size:.68rem;line-height:1.5 }.paper-boundary { margin:0;padding:14px 20px;border-top:1px solid rgba(145,167,168,.16);color:#a9c2bc;font-size:.7rem;line-height:1.55 }
    .deployment-panel { padding:20px;border:1px solid #2b4b57;border-radius:16px;background:linear-gradient(145deg,rgba(16,39,48,.98),rgba(9,25,32,.98));box-shadow:var(--shadow) }.deployment-summary { display:grid;grid-template-columns:minmax(260px,.85fr) minmax(0,1.65fr);gap:18px;align-items:stretch }.deployment-posture { padding:16px;border:1px solid rgba(88,199,221,.3);border-radius:12px;background:rgba(12,34,42,.8) }.deployment-posture>span,.deployment-guardrails span { display:block;color:var(--muted);font-size:.64rem;letter-spacing:.09em;text-transform:uppercase }.deployment-posture>strong { margin-top:8px }.deployment-posture p { margin:11px 0 0;color:#b6c9c6;font-size:.78rem;line-height:1.55 }.deployment-metrics { display:grid;grid-template-columns:repeat(4,minmax(120px,1fr));gap:1px;margin:0;background:var(--line);border:1px solid var(--line);border-radius:12px;overflow:hidden }.deployment-metrics div { padding:15px;background:#102029 }.deployment-metrics dt { color:var(--muted);font-size:.62rem;letter-spacing:.06em;text-transform:uppercase }.deployment-metrics dd { margin:6px 0 0;font-size:1.08rem;font-weight:780 }.deployment-steps { display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px;margin:18px 0 0;padding:0;list-style:none }.deployment-step { position:relative;min-height:205px;padding:16px;border:1px solid var(--line);border-radius:12px;background:#0e1d25 }.deployment-step:not(:last-child)::after { content:"→";position:absolute;right:-10px;top:22px;z-index:2;color:var(--muted);font-size:.95rem }.deployment-step.active { border-color:var(--cyan);box-shadow:inset 0 0 0 1px rgba(88,199,221,.28);background:#102832 }.deployment-step-number { color:var(--muted);font-size:.61rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase }.deployment-step.active .deployment-step-number { color:var(--cyan) }.deployment-step h3 { margin:8px 0 4px;font-family:Georgia,serif;font-size:1.15rem;font-weight:500 }.deployment-step>strong { display:block;color:var(--ink);font-size:.8rem;line-height:1.4 }.deployment-step p { margin:11px 0 0;color:var(--muted);font-size:.72rem;line-height:1.55 }.deployment-guardrails { display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:10px }.deployment-guardrails>div { padding:15px;border:1px solid var(--line);border-radius:11px;background:rgba(10,28,35,.72) }.deployment-guardrails strong { display:block;margin-top:5px;font-size:.82rem }.deployment-guardrails p { margin:7px 0 0;color:var(--muted);font-size:.72rem;line-height:1.55 }.deployment-boundary { margin:14px 0 0;padding-top:13px;border-top:1px solid rgba(145,167,168,.18);color:#9fb7b5;font-size:.71rem;line-height:1.55 }
    .conclusion-section { padding:24px;border:1px solid #2c5a50;border-radius:16px;background:linear-gradient(145deg,rgba(19,55,52,.96),rgba(10,28,33,.98));box-shadow:var(--shadow) }.conclusion-head { display:flex;align-items:baseline;justify-content:space-between;gap:18px;margin-bottom:18px }.conclusion-head h2 { margin:0;font-family:Georgia,serif;font-size:clamp(1.65rem,2.5vw,2.5rem);font-weight:500 }.conclusion-head span { color:#b6d6cb;font-size:.7rem;letter-spacing:.09em;text-transform:uppercase }.conclusion-grid { display:grid;grid-template-columns:minmax(0,1.25fr) minmax(320px,1fr);gap:24px }.conclusion-copy h3 { margin:11px 0 8px;font-size:1.15rem }.conclusion-copy p { max-width:760px;margin:0;color:#b6c9c6;font-size:.88rem;line-height:1.62 }.conclusion-status { display:inline-block;padding:5px 8px;border:1px solid currentColor;border-radius:999px;font-size:.65rem;font-weight:800;letter-spacing:.07em;text-transform:uppercase }.conclusion-status.positive { color:var(--mint) }.conclusion-status.watch { color:var(--cyan) }.conclusion-status.negative { color:var(--red) }.conclusion-status.neutral { color:#b6c9c6 }.conclusion-facts { display:grid;grid-template-columns:1fr 1fr;gap:1px;margin:0;background:rgba(145,167,168,.18);border:1px solid rgba(145,167,168,.18);border-radius:10px;overflow:hidden }.conclusion-facts div { padding:12px;background:rgba(8,26,30,.72) }.conclusion-facts dt { color:#88aaa4;font-size:.63rem;letter-spacing:.06em;text-transform:uppercase }.conclusion-facts dd { margin:4px 0 0;font-size:.78rem;line-height:1.45 }.conclusion-caveat { margin:18px 0 0;padding-top:14px;border-top:1px solid rgba(145,167,168,.2);color:#a8c1bc;font-size:.72rem;line-height:1.55 }
    footer { display:flex;justify-content:space-between;gap:30px;margin-top:46px;padding-top:20px;border-top:1px solid var(--line);color:var(--muted);font-size:.7rem;line-height:1.55 } footer strong { color:var(--ink) }
    @media(max-width:1050px){.signal-grid{grid-template-columns:repeat(2,1fr)}.source-banner{grid-template-columns:1fr 1fr}.history-grid,.method-grid,.conclusion-grid,.deployment-summary,.paper-study-grid,.weekly-study-grid,.weekly-score-grid{grid-template-columns:1fr}.paper-metrics{grid-template-columns:repeat(3,1fr)}.paper-gates{grid-template-columns:repeat(2,1fr)}.deployment-steps{grid-template-columns:repeat(2,1fr)}.deployment-step:last-child{grid-column:1/-1;min-height:0}.deployment-step:nth-child(2n)::after,.deployment-step:last-child::after{display:none}.deployment-metrics{grid-template-columns:repeat(2,1fr)}}
    @media(max-width:650px){.shell{width:min(100% - 24px,1500px);padding-top:18px}.masthead{display:block}.as-of{text-align:left;margin-top:20px}.source-banner,.signal-grid,.deployment-steps,.deployment-guardrails,.deployment-metrics,.paper-metrics,.paper-gates,.weekly-metrics,.weekly-score-rules,.weekly-dates,.weekly-current-facts{grid-template-columns:1fr}.paper-study-hero,.weekly-study-hero{display:block}.paper-study-hero>.conclusion-status,.weekly-badges{margin-top:13px;text-align:left}.section-head,.evidence-heading,.conclusion-head{display:block}.section-head p,.evidence-heading p{text-align:left;margin-top:8px}.chart-toolbar,footer{display:block}.legend{justify-content:flex-start;margin-top:10px}.signal-card,.deployment-step{min-height:0}.deployment-step{padding-left:20px}.deployment-step::after{display:none!important}.deployment-step:last-child{grid-column:auto}.conclusion-facts{grid-template-columns:1fr}.weekly-pair{grid-template-columns:1fr}.weekly-pair i{transform:rotate(90deg);justify-self:center}}
    @media print { body{background:#fff;color:#111}.shell{width:100%;padding:0}.signal-card,.panel,.table-wrap,.chart-panel,.context-card,.deployment-panel,.deployment-step,.deployment-posture,.deployment-guardrails>div{box-shadow:none;background:#fff;border-color:#bbb}.source-banner{box-shadow:none}.source-banner div,.deployment-metrics div{background:#fff}.source-banner .caveat{background:#f3f3f3}.source-banner .caveat strong,.eyebrow{color:#075}.section-head p,.masthead p,.chart-note,footer,.method-list li,.limitations,.deployment-step p,.deployment-posture p,.deployment-guardrails p,.deployment-boundary{color:#444}thead th,thead th:first-child,tbody th{background:#eee;color:#222}.state.positive{color:#075}.state.negative{color:#900}}
  </style>
</head>
<body>
  <main class="shell">
    <header class="masthead">
      <div><span class="eyebrow">Market Rotation Intelligence Engine</span><h1>Where market leadership is moving</h1><p>An explainable view of sector strength, acceleration, fading leadership, and confirmed transitions.</p></div>
      <div class="as-of"><span>Market data through</span><strong>$as_of</strong></div>
    </header>

    <aside class="source-banner" aria-label="Data freshness and scope">
      <div><span>Source</span><strong title="$source">$source</strong></div>
      <div><span>Retrieved</span><strong>$retrieved_at</strong></div>
      <div><span>Coverage</span><strong>$symbol_count symbols · $row_count rows</strong></div>
      <div class="caveat"><span>Interpretation boundary</span><strong>$claim_label</strong></div>
    </aside>

    <section aria-labelledby="hypothesis-review-title">
      <div class="section-head"><h2 id="hypothesis-review-title">Daily hypothesis and result</h2><p>The original next-session paper call and its actual retained outcome, using the same frozen measurement window.</p></div>
      $hypothesis_review_panel
    </section>

    <div class="signal-grid" aria-label="Current rotation readout">
      <article class="signal-card"><header><h2>Current leaders</h2><span>Confirmed</span></header><ul>$leader_items</ul></article>
      <article class="signal-card"><header><h2>Rising</h2><span>Score + acceleration</span></header><ul>$rising_items</ul></article>
      <article class="signal-card"><header><h2>Weakening</h2><span>Fading evidence</span></header><ul>$weakening_items</ul></article>
      <article class="signal-card"><header><h2>Possible next</h2><span>Non-leaders · top 5</span></header><ul>$next_items</ul></article>
    </div>

    <section aria-labelledby="paper-live-test-title">
      <div class="section-head"><h2 id="paper-live-test-title">Live A+ paper test</h2><p>A frozen, prospective five-session study. Results are scored exactly as declared before entry; real-cash eligibility stays at $$0 during evidence collection.</p></div>
      $paper_live_test_panel
    </section>

    <section aria-labelledby="prospective-ledger-title">
      <div class="section-head"><h2 id="prospective-ledger-title">Daily prospective ledger</h2><p>One immutable record for every scheduled target, including operational misses that remain outside directional accuracy.</p></div>
      $prospective_ledger_panel
    </section>

    <section aria-labelledby="deployment-plan-title">
      <div class="section-head"><h2 id="deployment-plan-title">Tactical deployment plan</h2><p>A dated, user-declared planning snapshot. MRIE may classify research readiness, but only the user can commit, add, or exit capital.</p></div>
      $deployment_panel
    </section>

    <section aria-labelledby="ranking-title">
      <div class="section-head"><h2 id="ranking-title">Sector rotation table</h2><p>Click a column heading to sort all 11 S&amp;P 500 sectors. Relative strength is measured against SPY.</p></div>
      <div class="table-wrap"><table id="ranking-table"><thead><tr>
        <th scope="col"><button class="sort-button" data-column="0">Sector</button></th>
        <th scope="col"><button class="sort-button" data-column="1">Rank</button></th><th scope="col"><button class="sort-button" data-column="2">Score</button></th><th scope="col"><button class="sort-button" data-column="3">State</button></th>
        <th scope="col"><button class="sort-button" data-column="4">5d return</button></th><th scope="col"><button class="sort-button" data-column="5">20d</button></th><th scope="col"><button class="sort-button" data-column="6">60d</button></th>
        <th scope="col"><button class="sort-button" data-column="7">5d RS</button></th><th scope="col"><button class="sort-button" data-column="8">20d RS</button></th><th scope="col"><button class="sort-button" data-column="9">60d RS</button></th>
        <th scope="col"><button class="sort-button" data-column="10">Acceleration</button></th><th scope="col"><button class="sort-button" data-column="11">Signed volume confirmation</button></th><th scope="col"><button class="sort-button" data-column="12">60d drawdown</button></th>
        <th scope="col"><button class="sort-button" data-column="13">Open gap</button></th><th scope="col"><button class="sort-button" data-column="14">Intraday range</button></th><th scope="col"><button class="sort-button" data-column="15">Close location</button></th>
      </tr></thead><tbody>$ranking_rows</tbody></table></div>
    </section>

    <section aria-labelledby="history-chart-title">
      <div class="section-head"><h2 id="history-chart-title">Rotation score history</h2><p>Scores use only information available on each session. Select one sector for a clean inspection or compare today's top five.</p></div>
      <div class="chart-panel"><div class="chart-toolbar"><label for="history-selector">Show <select id="history-selector"><option value="__TOP5__">Current top five</option></select></label><div id="chart-legend" class="legend" aria-hidden="true"></div></div><div class="chart-scroll"><svg id="score-chart" viewBox="0 0 1000 320" role="img" aria-labelledby="chart-title chart-description"><title id="chart-title">Historical sector rotation scores</title><desc id="chart-description">Interactive line chart showing selected sector scores from zero to one hundred.</desc></svg></div><p id="chart-summary" class="chart-note" aria-live="polite"></p></div>
    </section>

    <section aria-labelledby="transitions-title">
      <div class="section-head"><h2 id="transitions-title">Six-month leadership history</h2><p>Episodes require persistence before confirmation. A handoff records the sequence between a departing and newly confirmed leader.</p></div>
      <div class="history-grid"><div class="table-wrap"><table><thead><tr><th>Sector</th><th>Confirmed</th><th>Ended</th><th>Sessions</th><th>Return</th><th>vs SPY</th><th>Exit</th></tr></thead><tbody>$episode_rows</tbody></table></div><aside class="panel"><h3>Confirmed handoffs</h3><ol class="handoffs">$handoff_items</ol></aside></div>
    </section>

    <section aria-labelledby="outcomes-title">
      <div class="section-head"><h2 id="outcomes-title">Historical forward outcomes</h2><p>Descriptive results after prior signal dates — not a forecast or trading recommendation. Sector-day observations overlap and are not statistically independent; shorter histories can produce small samples.</p></div>
      <div class="table-wrap"><table><thead><tr><th>Signal bucket</th><th>Horizon</th><th>Samples</th>$outcome_absolute_headers<th>Beat SPY</th><th>Mean vs SPY</th><th>Median vs SPY</th></tr></thead><tbody>$outcome_rows</tbody></table></div>
    </section>

    <section aria-labelledby="weekly-rotation-game-title">
      <div class="section-head"><h2 id="weekly-rotation-game-title">Weekly rotation research — history and next week</h2><p>Historical outcomes and the next frozen FROM/INTO paper hypothesis. This longer-horizon study is separate from today's daily call and is not a cash signal.</p></div>
      $weekly_rotation_panel
    </section>

    <section aria-labelledby="context-title"><div class="section-head"><h2 id="context-title">Cross-asset context</h2><p>Context instruments are not included in the 11-sector ranking; they help frame risk appetite, rates, credit, the dollar, and real assets.</p></div><div class="context-grid">$context_cards</div></section>

    <section aria-labelledby="method-title"><div class="section-head"><h2 id="method-title">How to read this</h2><p>Every score is deterministic and traceable to market data. Machine learning is intentionally outside this MVP.</p></div><div class="method-grid"><article class="panel"><h3>Methodology</h3><ul class="method-list">$methodology_items</ul><div class="quality-note"><strong>Data quality:</strong> $data_quality</div></article><article class="panel"><h3>Score weights</h3><ul class="weight-list">$weight_items</ul><h3 style="margin-top:24px">Limitations</h3><ul class="limitations"><li>Demand/flow proxies — not actual ETF fund flows.</li><li>Public market history may be revised by the source after this snapshot.</li><li>Price and volume signals do not reveal investor identity or causality.</li><li>Historical outcomes are descriptive and may not persist.</li><li>This is research support, not individualized investment advice.</li></ul></article></div></section>

    <section aria-labelledby="precursor-backtest-title">
      <div class="section-head"><h2 id="precursor-backtest-title">Precursor backtest evidence</h2><p>A compact readout of the supplied recent-history evaluation. Missing evidence is shown explicitly rather than inferred.</p></div>
      <div class="evidence-panel">$precursor_backtest_panel</div>
    </section>

    <section aria-labelledby="next-session-title">
      <div class="section-head"><h2 id="next-session-title">Next trading session</h2><p>Predeclared directional paper hypotheses, their evidence limits, and the exact session they target. This section may explicitly abstain.</p></div>
      <div class="evidence-panel">$next_session_panel</div>
    </section>

    <section class="conclusion-section" aria-labelledby="daily-conclusion-title">
      <div class="conclusion-head"><h2 id="daily-conclusion-title">Today's conclusion</h2><span>Plain-English research summary</span></div>
      <div class="conclusion-grid">$daily_conclusion_panel</div>
      <p class="conclusion-caveat"><strong>Evidence boundary:</strong> Current MVP data are end-of-day adjusted prices and volume. After-hours activity and investor identity are unavailable, so this report cannot confirm retail buying or institutional profit-taking. Research and decision support only; not a trade recommendation.</p>
    </section>

    <footer><span><strong>MRIE Market Rotation MVP</strong><br>Run $run_id · schema-backed local dashboard</span><span>Latest-revised-history caveat: the public source can adjust prior bars after retrieval. Preserve the run identifier when comparing snapshots.</span></footer>
  </main>

  <script id="mrie-data" type="application/json">$embedded_json</script>
  <script>
  (function () {
    "use strict";
    var payload = JSON.parse(document.getElementById("mrie-data").textContent);
    var rankings = Array.isArray(payload.analysis.current_rankings) ? payload.analysis.current_rankings : [];
    var history = Array.isArray(payload.analysis.score_history) ? payload.analysis.score_history : [];

    document.querySelectorAll(".sort-button").forEach(function (button) {
      button.addEventListener("click", function () {
        var table = document.getElementById("ranking-table");
        var body = table.tBodies[0];
        var column = Number(button.getAttribute("data-column"));
        var ascending = button.getAttribute("data-direction") !== "asc";
        document.querySelectorAll(".sort-button").forEach(function (item) { item.removeAttribute("data-direction"); });
        button.setAttribute("data-direction", ascending ? "asc" : "desc");
        var rows = Array.prototype.slice.call(body.rows);
        rows.sort(function (a, b) {
          var av = a.cells[column].getAttribute("data-value") || a.cells[column].textContent.trim();
          var bv = b.cells[column].getAttribute("data-value") || b.cells[column].textContent.trim();
          var an = Number(av), bn = Number(bv);
          var compared = Number.isFinite(an) && Number.isFinite(bn) ? an - bn : av.localeCompare(bv);
          return ascending ? compared : -compared;
        });
        rows.forEach(function (row) { body.appendChild(row); });
      });
    });

    var selector = document.getElementById("history-selector");
    rankings.slice().sort(function (a, b) { return Number(a.rank || 999) - Number(b.rank || 999); }).forEach(function (row) {
      if (!row.symbol) return;
      var option = document.createElement("option");
      option.value = String(row.symbol);
      option.textContent = String(row.symbol) + (row.name ? " — " + String(row.name) : "");
      selector.appendChild(option);
    });

    var colors = ["#55e6ae", "#58c7dd", "#f4c86b", "#f07e78", "#bd9cff"];
    var ns = "http://www.w3.org/2000/svg";
    function svgNode(name, attributes, text) {
      var node = document.createElementNS(ns, name);
      Object.keys(attributes || {}).forEach(function (key) { node.setAttribute(key, attributes[key]); });
      if (text !== undefined) node.textContent = text;
      return node;
    }
    function renderChart() {
      var svg = document.getElementById("score-chart");
      while (svg.lastChild) svg.removeChild(svg.lastChild);
      var selected = selector.value;
      var symbols = selected === "__TOP5__" ? rankings.slice().sort(function (a,b) { return Number(a.rank || 999)-Number(b.rank || 999); }).slice(0,5).map(function (row) { return String(row.symbol); }) : [selected];
      var filtered = history.filter(function (row) { return symbols.indexOf(String(row.symbol)) >= 0 && Number.isFinite(Number(row.rotation_score)); });
      var dates = Array.from(new Set(filtered.map(function (row) { return String(row.date); }))).sort();
      var left=52, right=982, top=16, bottom=278;
      [0,25,50,75,100].forEach(function (score) {
        var y = bottom - (score / 100) * (bottom-top);
        svg.appendChild(svgNode("line",{x1:left,y1:y,x2:right,y2:y,stroke:"#203640","stroke-width":"1"}));
        svg.appendChild(svgNode("text",{x:left-10,y:y+4,fill:"#91a7a8","font-size":"11","text-anchor":"end"},String(score)));
      });
      if (!dates.length) {
        svg.appendChild(svgNode("text",{x:"500",y:"145",fill:"#91a7a8","font-size":"15","text-anchor":"middle"},"No score history is available."));
        document.getElementById("chart-legend").textContent = "";
        document.getElementById("chart-summary").textContent = "No historical observations to chart.";
        return;
      }
      var legend = document.getElementById("chart-legend"); legend.textContent = "";
      symbols.forEach(function (symbol,index) {
        var byDate = {};
        filtered.filter(function (row) { return String(row.symbol) === symbol; }).forEach(function (row) { byDate[String(row.date)] = Number(row.rotation_score); });
        var points = dates.filter(function (day) { return Number.isFinite(byDate[day]); }).map(function (day) {
          var x = dates.length === 1 ? (left+right)/2 : left + dates.indexOf(day)/(dates.length-1)*(right-left);
          var y = bottom - byDate[day]/100*(bottom-top);
          return x.toFixed(1)+","+y.toFixed(1);
        });
        if (points.length) svg.appendChild(svgNode("polyline",{points:points.join(" "),fill:"none",stroke:colors[index%colors.length],"stroke-width":selected === "__TOP5__" ? "2.2" : "3","stroke-linejoin":"round","stroke-linecap":"round"}));
        var label = document.createElement("span"); var dot=document.createElement("i"); dot.style.backgroundColor=colors[index%colors.length]; label.appendChild(dot); label.appendChild(document.createTextNode(symbol)); legend.appendChild(label);
      });
      var tickCount=Math.min(6,dates.length); for(var i=0;i<tickCount;i+=1){var idx=tickCount===1?0:Math.round(i*(dates.length-1)/(tickCount-1));var x=dates.length===1?(left+right)/2:left+idx/(dates.length-1)*(right-left);svg.appendChild(svgNode("text",{x:x,y:306,fill:"#91a7a8","font-size":"10","text-anchor":"middle"},dates[idx]));}
      document.getElementById("chart-summary").textContent = "Showing " + symbols.join(", ") + " from " + dates[0] + " through " + dates[dates.length-1] + ".";
    }
    selector.addEventListener("change", renderChart); renderChart();
  }());
  </script>
</body>
</html>
"""
