from __future__ import annotations

import json
import re
from copy import deepcopy

from mrie.mvp.dashboard import render_dashboard

SECTORS = (
    ("XLK", "Technology"),
    ("XLF", "Financials"),
    ("XLI", "Industrials"),
    ("XLE", "Energy"),
    ("XLV", "Health Care"),
    ("XLY", "Consumer Discretionary"),
    ("XLP", "Consumer Staples"),
    ("XLU", "Utilities"),
    ("XLB", "Materials"),
    ("XLRE", "Real Estate"),
    ("XLC", "Communication Services"),
)


def _analysis() -> dict[str, object]:
    rankings: list[dict[str, object]] = []
    states = ("LEADING", "LEADING", "EMERGING", "NEUTRAL", "NEUTRAL", "WEAKENING")
    for index, (symbol, name) in enumerate(SECTORS, start=1):
        rankings.append(
            {
                "symbol": symbol,
                "name": name,
                "rank": index,
                "rotation_score": 92.0 - index * 4.5,
                "state": states[index - 1] if index <= len(states) else "NEUTRAL",
                "return_5": 0.2 * (7 - index),
                "return_20": 1.0 * (6 - index),
                "return_60": 1.5 * (7 - index),
                "relative_strength_5": 0.1 * (6 - index),
                "relative_strength_20": 0.4 * (6 - index),
                "relative_strength_60": 0.7 * (6 - index),
                "momentum_acceleration": 0.3 if index in {3, 4} else -0.1,
                "trend": 1.0 if index <= 5 else 0.0,
                "volume_ratio": 1.15 - index * 0.02,
                "volume_confirmation": -1.25 if index == 1 else 0.25,
                "drawdown_60": -0.5 * index,
                "opening_gap": 0.01 if index == 1 else -0.001,
                "intraday_range": 0.02,
                "close_location": 0.75,
                "score_change_5": 3.0 if index in {3, 4} else -1.0 if index >= 6 else 0.5,
            }
        )

    score_history = [
        {
            "date": date,
            "symbol": symbol,
            "rotation_score": 80 - sector_index * 3 + date_index,
            "rank": sector_index,
            "state": "LEADING" if sector_index <= 2 else "NEUTRAL",
        }
        for date_index, date in enumerate(("2026-11-20", "2026-11-21", "2026-11-24"))
        for sector_index, (symbol, _) in enumerate(SECTORS, start=1)
    ]
    return {
        "schema_version": "mrie.mvp.analysis.v1",
        "as_of_date": "2026-11-24",
        "current_rankings": rankings,
        "score_history": score_history,
        "episodes": [
            {
                "symbol": "XLK",
                "name": "Technology",
                "signal_start_date": "2026-09-01",
                "confirmed_date": "2026-09-05",
                "end_date": "2026-10-10",
                "duration_sessions": 25,
                "start_rank": 2,
                "end_rank": 7,
                "sector_return": 8.1,
                "relative_return": 3.2,
                "termination_reason": "Rank persistence exit",
            }
        ],
        "handoffs": [
            {
                "predecessor_symbol": "XLK",
                "successor_symbol": "XLF",
                "predecessor_end_date": "2026-10-10",
                "successor_confirmed_date": "2026-10-14",
                "gap_sessions": 2,
            }
        ],
        "forward_outcomes": [
            {
                "bucket": "Top 3",
                "horizon_sessions": horizon,
                "sample_size": 42,
                "win_rate": 57.0,
                "mean_relative_return": 1.2,
                "median_relative_return": 0.9,
            }
            for horizon in (5, 10, 20, 60)
        ],
        "context": [
            {"symbol": "QQQ", "name": "Nasdaq 100", "return_20": 3.1, "return_60": 7.4},
            {"symbol": "HYG", "name": "High Yield Credit", "return_20": -0.4, "return_60": 1.2},
        ],
        "methodology": {
            "Score": "Cross-sectional, deterministic 0-100 composite",
            "Confirmation": "Leadership requires persistence across sessions",
        },
        "weights": {"relative_strength": 45, "momentum": 25, "trend": 20, "volume": 10},
        "claim_label": "Demand/flow proxies — not actual ETF fund flows",
        "data_quality": "All 11 sectors have complete 60-session history.",
        "precursor_backtest": {
            "policy_version": "recent-eod-v1",
            "summary": "Strict next-session evaluation of independent rotation events.",
            "metrics": {
                "hit_rate": 62.5,
                "median_relative_return": 1.25,
                "precision": 0.229773,
                "recall": 0.392265,
                "precision_lift_vs_sector_day_base": 1.08614,
            },
            "counts": {
                "independent_event_count": 24,
                "qualified_signal_count": 8,
            },
        },
        "next_day_hypotheses": {
            "schema_version": "mrie.next_day_hypotheses.v1",
            "as_of_date": "2026-11-24",
            "target_session": {
                "session_date": "2026-11-27",
                "is_early_close": True,
                "comparability_warning": (
                    "Early-close session: reduced trading hours may make historical "
                    "full-session calibration less comparable."
                ),
            },
            "freshness": {"status": "LATEST_COMPLETED_SESSION_CONFIRMED"},
            "headline": {
                "status": "NO_CLEAR_SETUP",
                "scenario": "MIXED_OR_FLAT",
                "target_symbol": None,
                "target_sector": None,
                "confidence": {"label": "WEAK"},
            },
            "live_hypotheses": [
                {
                    "symbol": "XLV",
                    "sector": "Health Care",
                    "status": "EXPLORATORY_EARLY_CLOSE",
                    "scenario": "BULLISH",
                    "signal_votes": 4,
                    "confidence": {
                        "label": "UNVALIDATED",
                        "retrospective_hit_rate_pct": 35.7,
                        "raw_denominator": 154,
                    },
                }
            ],
        },
        "daily_conclusion": {
            "status": "WATCH",
            "headline": "Healthcare shows improving short-term evidence",
            "summary": "Leadership is developing, but confirmation remains incomplete.",
            "candidate_symbol": "XLV",
            "candidate_name": "Health Care",
            "holding_window": "5-15 sessions",
            "evidence_note": "Relative strength and breadth are improving.",
            "invalidation": "Relative strength breaks below SPY.",
            "next_session_summary": (
                "For 2026-11-27 (early close), no sector passes the frozen next-session "
                "evidence gate."
            ),
        },
    }


def _metadata() -> dict[str, object]:
    return {
        "source": "Yahoo Finance public end-of-day bars",
        "retrieved_at": "2026-11-25T18:00:00Z",
        "last_session": "2026-11-24",
        "row_count": 3771,
        "symbol_count": 19,
        "run_id": "mvp-eod-20261125T180000Z",
    }


def test_dashboard_is_deterministic_complete_and_portable() -> None:
    analysis = _analysis()
    metadata = _metadata()

    first = render_dashboard(analysis, metadata)
    second = render_dashboard(deepcopy(analysis), deepcopy(metadata))

    assert first == second
    assert first.startswith("<!doctype html>")
    assert first.rstrip().endswith("</html>")
    assert '<script id="mrie-data" type="application/json">' in first
    assert 'src="http' not in first.lower()
    assert 'href="http' not in first.lower()
    assert first.count('<tr data-symbol="') == 11


def test_next_session_panel_reads_retained_daily_view_without_mutating_source() -> None:
    analysis = _analysis()
    next_day = analysis["next_day_hypotheses"]
    assert isinstance(next_day, dict)
    assert "research_primary" not in next_day
    analysis["daily_hypothesis"] = {
        "current_hypothesis": {
            "target_session": "2026-11-27",
            "decision": {
                "from_sector": {"symbol": "XLP", "sector": "Consumer Staples"},
                "into_sector": {"symbol": "XLK", "sector": "Technology"},
                "expectation": "INTO_OUTPERFORMS_FROM_DURING_TARGET_OPEN_TO_CLOSE",
                "confidence": "MODERATE_EVIDENCE",
            },
        }
    }

    dashboard = render_dashboard(analysis, _metadata())
    section = dashboard.split('id="next-session-title"', 1)[1].split("</section>", 1)[0]

    assert "XLP" in section and "Consumer Staples" in section
    assert "XLK" in section and "Technology" in section
    assert "MODERATE_EVIDENCE" in section
    assert "Daily pair not issued yet" not in section
    assert "research_primary" not in next_day


def test_dashboard_contains_decision_sections_and_required_caveats() -> None:
    dashboard = render_dashboard(_analysis(), _metadata())

    for label in (
        "Current leaders",
        "Rising",
        "Weakening",
        "Possible next",
        "Daily hypothesis and result",
        "Weekly rotation research — history and next week",
        "Daily prospective ledger",
        "Tactical deployment plan",
        "Sector rotation table",
        "Rotation score history",
        "Six-month leadership history",
        "Historical forward outcomes",
        "Cross-asset context",
        "Methodology",
        "Limitations",
        "Precursor backtest evidence",
        "Next trading session",
        "Today's conclusion",
    ):
        assert label in dashboard

    assert "Demand/flow proxies — not actual ETF fund flows" in dashboard
    assert "Latest-revised-history caveat" in dashboard
    assert "not a forecast or trading recommendation" in dashboard
    assert "XLK" in dashboard
    assert "XLF" in dashboard
    assert "2026-11-24" in dashboard
    assert "+8.1%" in dashboard
    assert "+810.0%" not in dashboard


def test_dashboard_escapes_visible_values_and_json_script_breakout() -> None:
    analysis = _analysis()
    metadata = _metadata()
    attack = "</script><script>window.pwned=true</script><img src=x onerror=alert(1)>"
    analysis["current_rankings"][0]["name"] = attack  # type: ignore[index]
    analysis["methodology"] = {"Unsafe <key>": attack}
    metadata["source"] = attack

    dashboard = render_dashboard(analysis, metadata)

    assert attack not in dashboard
    assert "&lt;/script&gt;&lt;script&gt;window.pwned=true&lt;/script&gt;" in dashboard
    assert "\\u003c/script\\u003e\\u003cscript\\u003ewindow.pwned=true" in dashboard
    # Only the renderer's own JSON-data and application-script closing tags exist.
    assert len(re.findall(r"</script>", dashboard, flags=re.IGNORECASE)) == 2
    assert "<img src=x" not in dashboard


def test_dashboard_derives_signal_cards_from_rank_state_and_momentum() -> None:
    dashboard = render_dashboard(_analysis(), _metadata())

    leader_card = dashboard.split("Current leaders", 1)[1].split("</article>", 1)[0]
    rising_card = dashboard.split("Rising", 1)[1].split("</article>", 1)[0]
    next_card = dashboard.split("Possible next", 1)[1].split("</article>", 1)[0]

    assert "XLK" in leader_card and "XLF" in leader_card
    assert "XLI" in rising_card and "XLE" in rising_card
    assert "XLI" in next_card and "XLE" in next_card and "XLV" in next_card
    assert "XLK" not in next_card and "XLF" not in next_card


def test_dashboard_discloses_overlapping_outcomes_and_signed_volume_confirmation() -> None:
    dashboard = render_dashboard(_analysis(), _metadata())

    assert "observations overlap and are not statistically independent" in dashboard
    assert "Signed volume confirmation" in dashboard
    xlk_row = dashboard.split('data-symbol="XLK"', 1)[1].split("</tr>", 1)[0]
    assert "-1.25" in xlk_row
    assert "+1.0%" in xlk_row
    assert "2.0%" in xlk_row
    assert "75%" in xlk_row
    assert '<meta name="mrie-run-id" content="mvp-eod-20261125T180000Z">' in dashboard


def test_dashboard_adds_absolute_outcomes_when_supplied_and_preserves_relative_metrics() -> None:
    analysis = _analysis()
    outcomes = analysis["forward_outcomes"]
    outcomes[0].update(  # type: ignore[index,union-attr]
        {
            "absolute_win_rate": 61.9,
            "mean_absolute_return": 2.4,
            "median_absolute_return": -0.3,
        }
    )

    dashboard = render_dashboard(analysis, _metadata())
    outcome_section = dashboard.split('id="outcomes-title"', 1)[1].split("</section>", 1)[0]

    for label in (
        "Positive return",
        "Mean return",
        "Median return",
        "Beat SPY",
        "Mean vs SPY",
        "Median vs SPY",
    ):
        assert label in outcome_section
    assert "61.9%" in outcome_section
    assert "+2.4%" in outcome_section
    assert "-0.3%" in outcome_section

    rendered_rows = re.findall(
        r"<tr>(.*?)</tr>", outcome_section.split("<tbody>", 1)[1], flags=re.DOTALL
    )
    assert rendered_rows[1].count(">—<") == 3

    baseline = render_dashboard(_analysis(), _metadata())
    baseline_outcomes = baseline.split('id="outcomes-title"', 1)[1].split("</section>", 1)[0]
    assert "Positive return" not in baseline_outcomes


def test_dashboard_places_compact_backtest_and_conclusion_immediately_before_footer() -> None:
    dashboard = render_dashboard(_analysis(), _metadata())

    backtest_position = dashboard.index('id="precursor-backtest-title"')
    next_session_position = dashboard.index('id="next-session-title"')
    conclusion_position = dashboard.index('id="daily-conclusion-title"')
    footer_position = dashboard.index("<footer>")
    assert backtest_position < next_session_position < conclusion_position < footer_position
    assert "recent-eod-v1" in dashboard
    assert "62.5%" in dashboard
    assert "23.0%" in dashboard and "39.2%" in dashboard
    assert "1.09x" in dashboard
    assert "1.25" in dashboard
    assert "24" in dashboard and "8" in dashboard
    assert "XLV — Health Care" in dashboard
    assert "5-15 sessions" in dashboard
    assert "After-hours activity and investor identity are unavailable" in dashboard
    assert "not a trade recommendation" in dashboard


def test_dashboard_renders_manual_five_stage_deployment_policy_before_detail() -> None:
    dashboard = render_dashboard(_analysis(), _metadata())
    section = dashboard.split('id="deployment-plan-title"', 1)[1].split("</section>", 1)[0]

    labels = ("Cash", "Watch", "Initial Tranche", "Add", "Exit")
    positions = [section.index(f">{label}<") for label in labels]
    assert positions == sorted(positions)

    assert 'aria-current="step"' in section
    assert "MRIE research gate" in section and "User deployment stage" in section
    assert section.count(">CASH<") == 2
    assert section.count('aria-current="step"') == 1
    for amount in ("$85,000", "$8,500", "$12,750", "$34,000", "$51,000"):
        assert amount in section
    assert "$425 (0.5%) default" in section and "$850 (1.0%) absolute ceiling" in section
    assert "higher low" in section
    assert "signed-volume confirmation" in section
    assert "written invalidation" in section
    assert "MRIE may classify the research gate as Cash or Watch" in section
    assert "Only the user can enter Initial Tranche, Add, or Exit" in section
    assert "no order, brokerage instruction, or automatic execution" in section
    assert "NVDA, SNDK, AMD, INTC, LKQ" in section
    assert "does not assign these names a Rotation Score or entry state" in section
    assert "<form" not in section and "<input" not in section and "<button" not in section
    assert "href=" not in section

    signal_cards_position = dashboard.index('aria-label="Current rotation readout"')
    deployment_position = dashboard.index('id="deployment-plan-title"')
    ranking_position = dashboard.index('id="ranking-title"')
    conclusion_position = dashboard.index('id="daily-conclusion-title"')
    assert signal_cards_position < deployment_position < ranking_position < conclusion_position

    payload_match = re.search(
        r'<script id="mrie-data" type="application/json">(.*?)</script>',
        dashboard,
        flags=re.DOTALL,
    )
    assert payload_match is not None
    payload = json.loads(payload_match.group(1))
    policy = payload["deployment_policy"]
    assert policy["schema_version"] == "mrie.manual_deployment_policy.v1"
    assert policy["mode"] == "RESEARCH_ONLY_NO_AUTOMATION"
    assert policy["research_gate"] in {"CASH", "WATCH"}
    assert policy["current_stage"] == "CASH"
    assert (
        policy["maximum_staged_exposure_dollars"] + policy["retained_reserve_dollars"]
        == policy["tactical_sleeve_dollars"]
    )
    stage_amounts = policy["stages"]
    assert policy["maximum_staged_exposure_dollars"] == 8_500 + 2 * 12_750
    assert len(stage_amounts) == 5


def test_dashboard_watch_gate_does_not_advance_the_user_stage_or_eligible_capital() -> None:
    analysis = _analysis()
    next_day = analysis["next_day_hypotheses"]
    assert isinstance(next_day, dict)
    headline = next_day["headline"]
    assert isinstance(headline, dict)
    headline["status"] = "CANDIDATE"

    dashboard = render_dashboard(analysis, _metadata())
    section = dashboard.split('id="deployment-plan-title"', 1)[1].split("</section>", 1)[0]
    assert "MRIE research gate" in section and ">WATCH<" in section
    assert "User deployment stage" in section and ">CASH<" in section
    assert "Eligible now" in section and "<dd>$0</dd>" in section
    assert section.count('aria-current="step"') == 1

    payload_match = re.search(
        r'<script id="mrie-data" type="application/json">(.*?)</script>',
        dashboard,
        flags=re.DOTALL,
    )
    assert payload_match is not None
    policy = json.loads(payload_match.group(1))["deployment_policy"]
    assert policy["research_gate"] == "WATCH"
    assert policy["current_stage"] == "CASH"


def test_dashboard_demotes_weekly_rotation_research_after_historical_outcomes() -> None:
    analysis = _analysis()
    analysis["weekly_rotation_game"] = {
        "schema_version": "mrie.weekly_rotation_game.v1",
        "current_decision": {
            "week_start": "2026-11-30",
            "week_end": "2026-12-04",
            "decision_status": "PAIR_ISSUED",
            "reason": "Technology is fading while Health Care is improving.",
            "from_sector": {"symbol": "XLK", "sector": "Technology"},
            "into_sector": {"symbol": "XLV", "sector": "Health Care"},
            "corroboration": {
                "Relative strength": "INTO improving",
                "Signed volume proxy": "Positive confirmation",
            },
            "outcome_status": "UNRESOLVED",
            "points": None,
            "returns": {"INTO": 1.2, "FROM": -0.4, "SPY": 0.3},
            "rotation_score": "PENDING",
            "trade_capture_observation": "Paper observation only",
            "issuance_id": "weekly-2026-11-30",
            "resolution_id": None,
        },
        "weeks": [
            {
                "week_start": "2026-11-16",
                "week_end": "2026-11-20",
                "decision_status": "PAIR_ISSUED",
                "from_sector": {"symbol": "XLY", "sector": "Consumer Discretionary"},
                "into_sector": {"symbol": "XLP", "sector": "Consumer Staples"},
                "outcome_status": "CONFIRMED",
                "points": 3,
            }
        ],
        "scorecard": {
            "scheduled_decision_count": 10,
            "pair_issued_count": 8,
            "resolved_pair_count": 7,
            "unresolved_pair_count": 1,
            "confirmed_rotation_count": 4,
            "partial_mixed_count": 2,
            "disconfirmed_count": 1,
            "full_confirmation_rate_pct": 57.1,
            "calendar_abstention_count": 1,
            "evidence_abstention_count": 1,
            "operational_miss_count": 0,
            "expected_week_count": 10,
            "retained_week_count": 10,
            "unrecorded_week_gap_count": 0,
            "operational_coverage_pct": 100.0,
            "mean_into_minus_from_pct": 1.42,
            "median_into_minus_from_pct": 0.91,
            "mean_into_minus_spy_pct": 0.73,
            "median_into_minus_spy_pct": 0.51,
            "mean_from_minus_spy_pct": -0.69,
            "median_from_minus_spy_pct": -0.40,
            "minimum_weeks_before_rule_change": 26,
        },
        "claim_boundary": "Price and volume are demand/flow proxies, not identified investors.",
    }

    dashboard = render_dashboard(analysis, _metadata())
    weekly_position = dashboard.index('id="weekly-rotation-game-title"')
    paper_position = dashboard.index('id="paper-live-test-title"')
    deployment_position = dashboard.index('id="deployment-plan-title"')
    outcomes_position = dashboard.index('id="outcomes-title"')
    context_position = dashboard.index('id="context-title"')
    assert (
        paper_position
        < deployment_position
        < outcomes_position
        < weekly_position
        < context_position
    )

    section = dashboard[weekly_position:context_position]
    for expected in (
        "Weekly rotation research — history and next week",
        "separate from today's daily call",
        "WEEKLY ROTATION RESEARCH",
        "PROVISIONAL/UNCALIBRATED",
        "mrie.weekly_rotation_game.v1",
        "PAIR ISSUED",
        "2026-11-30 → 2026-12-04",
        "weekly-2026-11-30",
        "XLK · Technology",
        "XLV · Health Care",
        "Technology is fading while Health Care is improving.",
        "INTO beats SPY",
        "FROM trails SPY",
        "INTO beats FROM",
        "3/3 = Confirmed",
        "+1.42% · +0.91%",
        "+0.73% · +0.51%",
        "-0.69% · -0.40%",
        "57.1%",
        "26 weeks",
        "Demand/flow proxy — not actual ETF fund flows",
        "$0 is eligible",
    ):
        assert expected in section
    assert "XLY · Consumer Discretionary" in section
    assert "XLP · Consumer Staples" in section
    assert "CONFIRMED" in section and "3 / 3" in section

    payload_match = re.search(
        r'<script id="mrie-data" type="application/json">(.*?)</script>',
        dashboard,
        flags=re.DOTALL,
    )
    assert payload_match is not None
    payload = json.loads(payload_match.group(1))
    assert payload["analysis"]["weekly_rotation_game"]["scorecard"]["confirmed_rotation_count"] == 4
    assert payload["deployment_policy"]["research_gate"] == "CASH"
    assert payload["deployment_policy"]["current_stage"] == "CASH"


def test_dashboard_weekly_rotation_fallbacks_and_escapes_every_visible_value() -> None:
    analysis = _analysis()
    attack = "</section><script>window.weeklyPwned=true</script><img src=x onerror=alert(1)>"
    analysis["weekly_rotation_game"] = {
        "schema_version": attack,
        "current_decision": {
            "information_cutoff": attack,
            "week_start": attack,
            "week_end": attack,
            "decision_status": attack,
            "reason": attack,
            "from_sector": {"symbol": attack, "sector": attack},
            "into_sector": {"symbol": attack, "sector": attack},
            "corroboration": {attack: attack},
            "outcome_status": attack,
            "returns": {attack: attack},
            "rotation_score": attack,
            "trade_capture_observation": attack,
            "issuance_id": attack,
            "resolution_id": attack,
        },
        "weeks": [
            {
                "week_start": attack,
                "week_end": attack,
                "from_sector": attack,
                "into_sector": attack,
                "outcome_status": attack,
                "points": 2,
            }
        ],
        "scorecard": {
            "confirmed_rotation_count": float("nan"),
            "operational_coverage_pct": float("inf"),
        },
        "claim_boundary": attack,
    }

    dashboard = render_dashboard(analysis, _metadata())
    weekly_position = dashboard.index('id="weekly-rotation-game-title"')
    context_position = dashboard.index('id="context-title"')
    section = dashboard[weekly_position:context_position]
    assert attack not in dashboard
    assert "&lt;/section&gt;&lt;script&gt;window.weeklyPwned=true&lt;/script&gt;" in section
    assert "<img src=x" not in dashboard
    assert len(re.findall(r"</script>", dashboard, flags=re.IGNORECASE)) == 2
    assert ">—<" in section

    malformed = _analysis()
    malformed["weekly_rotation_game"] = {
        "current_decision": "not a mapping",
        "weeks": "not a sequence of records",
        "scorecard": "not a mapping",
        "claim_boundary": [],
    }
    fallback = render_dashboard(malformed, _metadata())
    fallback_section = fallback.split('id="weekly-rotation-game-title"', 1)[1].split(
        'id="context-title"', 1
    )[0]
    assert "No frozen weekly rotation decision was supplied" in fallback_section
    assert "No frozen weekly records were supplied" in fallback_section
    assert "Not selected" in fallback_section
    assert "PROVISIONAL/UNCALIBRATED" in fallback_section


def test_dashboard_shows_frozen_a_plus_paper_cohort_and_keeps_cash_locked() -> None:
    analysis = _analysis()
    analysis["paper_live_test"] = {
        "schema_version": "mrie.a_plus_paper_live_view.v1",
        "current_issuance": {
            "target_session": {"session_date": "2026-11-30"},
            "campaign": {
                "status": "ELIGIBLE",
                "selected_candidate": {"symbol": "XLV", "sector": "Health Care"},
                "entry_session": "2026-11-30",
                "exit_session": "2026-12-04",
            },
        },
        "scorecard": {
            "sample": {
                "resolved_primary_count": 0,
                "win_count": 0,
                "loss_count": 0,
                "pending_primary_count": 1,
            },
            "metrics": {
                "observed_win_rate_pct": None,
                "wilson_95_lower_bound_pct": None,
                "mean_net_return_pct": None,
                "median_net_return_pct": None,
                "profit_factor": None,
                "profit_factor_status": "UNAVAILABLE",
                "maximum_compounded_drawdown_pct": None,
                "worst_trade_pct": None,
                "mfe_3pct_hit_rate_pct": None,
            },
            "coverage": {
                "observed_target_sessions": 1,
                "operational_coverage_pct": 100.0,
            },
            "promotion": {
                "status": "PAPER_ONLY_NOT_REVIEW_ELIGIBLE",
                "cash_authority": False,
                "criteria": {
                    "resolved_primary_campaigns": False,
                    "observed_win_rate": False,
                    "wilson_95_lower_bound": False,
                    "consecutive_observed_target_sessions": False,
                    "operational_coverage": True,
                },
            },
        },
        "shadow_factors": [
            {"name": "Sector breadth", "status": "SHADOW_ONLY"},
            {"name": "ETF flow <untrusted>", "status": "SHADOW_ONLY"},
        ],
    }

    dashboard = render_dashboard(analysis, _metadata())
    paper_position = dashboard.index('id="paper-live-test-title"')
    deployment_position = dashboard.index('id="deployment-plan-title"')
    assert paper_position < deployment_position
    section = dashboard[paper_position:deployment_position]
    assert "A+ PAPER SETUP" in section
    assert "XLV · Health Care" in section
    assert "0 / 50" in section and "1 / 126" in section
    assert "Sector breadth" in section
    assert "ETF flow &lt;untrusted&gt;" in section
    assert "not perfect, guaranteed, or a recommendation" in section

    deployment = dashboard[deployment_position:].split("</section>", 1)[0]
    assert ">PAPER ONLY<" in deployment
    assert "Eligible now" in deployment and "<dd>$0</dd>" in deployment
    payload = json.loads(
        re.search(
            r'<script id="mrie-data" type="application/json">(.*?)</script>',
            dashboard,
            flags=re.DOTALL,
        ).group(1)  # type: ignore[union-attr]
    )
    assert payload["deployment_policy"]["research_gate"] == "PAPER ONLY"
    assert payload["deployment_policy"]["current_stage"] == "CASH"


def test_dashboard_shows_daily_ledger_misses_outside_directional_accuracy() -> None:
    analysis = _analysis()
    analysis["prospective_ledger"] = {
        "schema_version": "mrie.prospective_ledger_view.v1",
        "scorecard": {
            "sample": {
                "scheduled_target_count": 4,
                "timely_issuance_count": 3,
                "missed_issuance_count": 1,
                "primary_resolution_count": 1,
                "resolved_abstention_count": 1,
                "missed_primary_source_vintage_count": 1,
                "pending_target_count": 1,
            },
            "coverage": {"operational_coverage_pct": 75.0},
            "directional_accuracy": {
                "denominator": 0,
                "wins": 0,
                "losses": 0,
                "observed_accuracy_pct": None,
            },
            "operational_statuses": [
                {
                    "target_session": "2026-11-30",
                    "code": "MISSED_PRIMARY_SOURCE_VINTAGE",
                    "reason": "Frozen v1 forbids a late primary score.",
                },
                {
                    "target_session": "2026-12-01",
                    "code": "MISSED_ISSUANCE",
                    "reason": "No hypothesis may be backfilled.",
                },
            ],
        },
    }

    dashboard = render_dashboard(analysis, _metadata())
    start = dashboard.index('id="prospective-ledger-title"')
    end = dashboard.index('id="deployment-plan-title"')
    section = dashboard[start:end]
    for expected in (
        "DAILY PROSPECTIVE LEDGER",
        "Scheduled targets</dt><dd>4",
        "Timely issuances</dt><dd>3",
        "Missed issuances</dt><dd>1",
        "Primary resolutions</dt><dd>1",
        "Missed source vintages</dt><dd>1",
        "Pending targets</dt><dd>1",
        "75.0%",
        "0-0 / — (n=0)",
        "2026-11-30 · MISSED_PRIMARY_SOURCE_VINTAGE",
        "2026-12-01 · MISSED_ISSUANCE",
        "never counted as wins or losses",
    ):
        assert expected in section
    assert "100.0%" not in section


def test_dashboard_labels_next_session_as_early_close_unvalidated_paper_research() -> None:
    dashboard = render_dashboard(_analysis(), _metadata())
    section = dashboard.split('id="next-session-title"', 1)[1].split("</section>", 1)[0]

    assert "2026-11-27" in section
    assert "Early close" in section
    assert "NO_CLEAR_SETUP" in section
    assert "EXPLORATORY_EARLY_CLOSE" in section
    assert "XLV" in section and "BULLISH" in section
    assert "35.7% descriptive hit rate over 154 matching dates" in section
    assert "LATEST_COMPLETED_SESSION_CONFIRMED" in section
    assert "paper hypotheses" in section
    assert "not fully capturable" in section


def test_dashboard_prioritizes_backtest_base_rate_and_lift() -> None:
    analysis = _analysis()
    analysis["precursor_backtest"] = {
        "policy_version": "event-v1",
        "summary": {
            "eligible_events": 181,
            "matched_events": 71,
            "recall": 0.392265,
            "eligible_alerts": 309,
            "matched_alerts": 71,
            "precision": 0.229773,
            "false_alarm_rate": 0.770227,
            "sector_day_event_window_rate": 0.21155,
            "precision_lift_vs_sector_day_base": 1.08614,
            "false_alarms_per_sector_year": 7.4,
            "lead_time_sessions": {"median": 6},
        },
    }

    dashboard = render_dashboard(analysis, _metadata())
    section = dashboard.split('id="precursor-backtest-title"', 1)[1].split("</section>", 1)[0]
    assert "39.2%" in section and "23.0%" in section and "77.0%" in section
    assert "21.2%" in section and "1.09x" in section
    assert "Median Lead Sessions" in section and ">6<" in section


def test_dashboard_conclusion_and_backtest_escape_values_and_handle_missing_keys() -> None:
    analysis = _analysis()
    attack = "</section><script>window.conclusionPwned=true</script><img src=x onerror=alert(1)>"
    analysis["daily_conclusion"] = {
        "status": attack,
        "candidate_symbol": "XLV",
    }
    analysis["precursor_backtest"] = {
        "policy_version": attack,
        "metrics": {"event_count": 3},
    }

    dashboard = render_dashboard(analysis, _metadata())
    assert attack not in dashboard
    assert "<script>window.conclusionPwned=true</script>" not in dashboard
    assert "&lt;/section&gt;&lt;script&gt;window.conclusionPwned=true&lt;/script&gt;" in dashboard
    assert "<img src=x" not in dashboard
    assert "No summary metrics were supplied." not in dashboard
    assert "No validated short-term opportunity is identified." in dashboard
    assert "Not evaluated" in dashboard

    missing = _analysis()
    missing.pop("daily_conclusion")
    missing.pop("precursor_backtest")
    missing.pop("next_day_hypotheses")
    fallback = render_dashboard(missing, _metadata())
    assert "No precursor backtest is attached to this run." in fallback
    assert "No next-session hypothesis was supplied." in fallback
    assert "No validated short-term conclusion is available for this run." in fallback


def test_dashboard_renders_hypothesis_comparison_and_escapes_visible_values() -> None:
    analysis = _analysis()
    analysis["hypothesis_review"] = {
        "schema_version": "mrie.mvp.hypothesis_review.v1",
        "items": [
            {
                "study": "DAILY NEXT-SESSION",
                "target": "2026-12-02 <script>",
                "measurement_window": "Prior close to target close",
                "hypothesis": "XLV would outperform SPY.",
                "why": "The frozen gate passed.",
                "observed": "XLV gained 1.25% versus SPY.",
                "verdict": "WIN",
                "issuance_id": "daily-1",
                "resolution_id": "daily-1.resolution",
                "scoring_note": "Scored only after the target close.",
                "outcome_diagnostic": {
                    "schema_version": "mrie.daily_hypothesis_outcome_diagnostic.v1",
                    "assessment": {
                        "status": "SUPPORTED_ON_TARGET_SESSION",
                        "mechanical_reason": ("XLV beat XLK by +1.25 percentage points."),
                        "pre_session_evidence_summary": (
                            "The frozen vote gap was +2 before the open."
                        ),
                    },
                    "testable_independent_variable_hints": [
                        {
                            "variable": "pre_session_signal_vote_gap",
                            "value": 2,
                            "hypothesis_to_test": (
                                "Larger gaps may be associated with a positive spread."
                            ),
                        }
                    ],
                    "candidate_fix_tests": [
                        {
                            "test": "MINIMUM_PRE_SESSION_PAIR_SEPARATION",
                            "proposal": ("Test minimum separation on later walk-forward sessions."),
                            "status": "RESEARCH_CANDIDATE_NOT_A_POLICY_CHANGE",
                        }
                    ],
                    "method_boundary": (
                        "Outcome support is not causation; no trading action is authorized."
                    ),
                },
            },
            {
                "study": "DAILY NEXT-SESSION",
                "target": "2026-12-03",
                "measurement_window": "Target-session adjusted open to adjusted close",
                "hypothesis": "Rotation from XLK into XLV.",
                "why": "Frozen pair selection.",
                "observed": "The target close is not retained yet.",
                "verdict": "PENDING",
                "issuance_id": "daily-2",
                "resolution_id": None,
                "scoring_note": "No interim score.",
                "outcome_diagnostic": None,
            },
            {
                "study": "WEEKLY FROM / INTO ROTATION",
                "target": "2026-11-30 to 2026-12-04",
                "measurement_window": "First open to fifth close",
                "hypothesis": "Rotation from XLK into XLV.",
                "why": "Frozen pair selection.",
                "observed": "Pending the declared week-end close.",
                "verdict": "PENDING",
                "issuance_id": "weekly-1",
                "resolution_id": None,
                "scoring_note": "No interim score.",
            },
        ],
        "claim_boundary": "Paper research only; no result authorizes cash.",
    }

    dashboard = render_dashboard(analysis, _metadata())

    daily_position = dashboard.index('id="hypothesis-review-title"')
    signal_position = dashboard.index('class="signal-grid"')
    daily_section = dashboard[daily_position:signal_position]
    assert "Daily hypothesis and result" in daily_section
    assert "What we expected" in dashboard
    assert "What happened" in dashboard
    assert "XLV gained 1.25% versus SPY." in daily_section
    assert "Daily outcome diagnosis" in daily_section
    assert "Supported on target session" in daily_section
    assert "XLV beat XLK by +1.25 percentage points." in daily_section
    assert "The frozen vote gap was +2 before the open." in daily_section
    assert "Candidate variables to test" in daily_section
    assert "Pre session signal vote gap · +2" in daily_section
    assert "Larger gaps may be associated with a positive spread." in daily_section
    assert "Possible fixes to test prospectively" in daily_section
    assert "Minimum pre session pair separation" in daily_section
    assert "Research candidate not a policy change" in daily_section
    assert "Outcome support is not causation; no trading action is authorized." in daily_section
    assert "not proof of statistical independence or causation" in daily_section
    assert "Research support only; no cash authority." in daily_section
    assert "Assessment pending" in daily_section
    assert "No result or explanation is inferred early." in daily_section
    assert "Pending the declared week-end close." not in daily_section
    assert "2026-12-02 &lt;script&gt;" in daily_section
    assert "2026-12-02 <script>" not in dashboard
    assert daily_position < dashboard.index("Current leaders")
    assert dashboard.index("Historical forward outcomes") < dashboard.index(
        "Weekly rotation research — history and next week"
    )
    assert "Pending the declared week-end close." in dashboard
