"""Tests for the separate prospective daily FROM-to-INTO research track."""

from __future__ import annotations

from copy import deepcopy
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd  # type: ignore[import-untyped]
import pytest

from mrie.mvp.config import SECTOR_NAMES, SECTORS
from mrie.mvp.daily_hypothesis import (
    DAILY_HYPOTHESIS_OUTCOME_DIAGNOSTIC_SCHEMA,
    DAILY_HYPOTHESIS_POLICY_VERSION,
    DailyHypothesisError,
    build_daily_hypothesis_issuance,
    build_daily_hypothesis_outcome_diagnostic,
    build_daily_hypothesis_resolution,
    build_daily_hypothesis_view,
    canonical_daily_hypothesis_issuance_bytes,
    canonical_daily_hypothesis_resolution_bytes,
    load_daily_hypothesis_ledger,
    publish_daily_hypothesis_issuance,
    publish_daily_hypothesis_resolution,
    validate_daily_hypothesis_issuance,
    validate_daily_hypothesis_resolution,
)


def _evidence(
    votes: int, rank: int, score_change: float, relative_strength: float
) -> list[dict[str, object]]:
    factors = [
        ("rank", rank),
        ("relative_strength_5", relative_strength),
        ("momentum_acceleration", 1.0 if votes >= 0 else -1.0),
        ("trend", 1.0 if votes >= 0 else -1.0),
        ("volume_confirmation", 1.0 if votes >= 0 else -1.0),
        ("score_change_5", score_change),
    ]
    sign = 1 if votes > 0 else -1 if votes < 0 else 0
    active = abs(votes)
    return [
        {
            "factor": factor,
            "value": value,
            "vote": sign if index < active else 0,
            "interpretation": "fixture",
        }
        for index, (factor, value) in enumerate(factors)
    ]


def _next_day_result(*, reverse: bool = False) -> dict[str, object]:
    votes = {
        "XLV": 5,
        "XLI": 5,
        "XLP": 2,
        "XLU": 1,
        "XLB": 0,
        "XLC": 0,
        "XLF": -1,
        "XLRE": -2,
        "XLE": -3,
        "XLY": -5,
        "XLK": -5,
    }
    ranks = {
        "XLV": 2,
        "XLI": 3,
        "XLP": 1,
        "XLU": 4,
        "XLB": 5,
        "XLC": 6,
        "XLF": 7,
        "XLRE": 8,
        "XLE": 9,
        "XLY": 9,
        "XLK": 10,
    }
    rows: list[dict[str, object]] = []
    for index, symbol in enumerate(SECTORS):
        vote = votes[symbol]
        rank = ranks[symbol]
        score_change = float(vote * 2 + index / 100.0)
        relative_strength = float(vote + index / 1000.0)
        rows.append(
            {
                "symbol": symbol,
                "sector": SECTOR_NAMES[symbol],
                "status": "EXPLORATORY_LEAN",
                "scenario": (
                    "BULLISH" if vote >= 4 else "BEARISH" if vote <= -4 else "MIXED_OR_FLAT"
                ),
                "signal_votes": vote,
                "evidence": _evidence(vote, rank, score_change, relative_strength),
            }
        )
    if reverse:
        rows.reverse()
    return {
        "schema_version": "mrie.next_day_hypotheses.v1",
        "as_of_date": "2026-12-11",
        "information_cutoff": "Official close of XNYS session 2026-12-11",
        "target_session": {
            "session_date": "2026-12-14",
            "open_utc": "2026-12-14T14:30:00+00:00",
            "close_utc": "2026-12-14T21:00:00+00:00",
            "is_early_close": False,
        },
        "headline": {
            "status": "NO_CLEAR_SETUP",
            "scenario": "MIXED_OR_FLAT",
            "target_symbol": None,
        },
        "live_hypotheses": rows,
    }


def _issuance(*, reverse: bool = False) -> dict[str, object]:
    return build_daily_hypothesis_issuance(
        _next_day_result(reverse=reverse),
        issued_at="2026-12-11T22:05:00Z",
        source_snapshot_id="mvp-eod-20261211T220400Z",
        source_snapshot_sha256="A" * 64,
        source_retrieved_at="2026-12-11T22:04:00Z",
    )


def _target_frame(*, into_close: float = 101.0, from_close: float = 100.0) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "date": "2026-12-14",
                "symbol": "XLV",
                "adjusted_open": 100.0,
                "adjusted_close": into_close,
            },
            {
                "date": "2026-12-14",
                "symbol": "XLK",
                "adjusted_open": 100.0,
                "adjusted_close": from_close,
            },
            {
                "date": "2026-12-14",
                "symbol": "SPY",
                "adjusted_open": 100.0,
                "adjusted_close": 100.5,
            },
        ]
    )


def _resolution(
    issuance: dict[str, object],
    *,
    into_close: float = 101.0,
    from_close: float = 100.0,
) -> dict[str, object]:
    return build_daily_hypothesis_resolution(
        issuance,
        _target_frame(into_close=into_close, from_close=from_close),
        resolved_at=datetime(2026, 12, 14, 22, 6, tzinfo=UTC),
        source_snapshot_id="mvp-eod-20261214T220500Z",
        source_snapshot_sha256="B" * 64,
        source_retrieved_at="2026-12-14T22:05:00Z",
    )


def test_daily_pair_is_always_selected_separately_from_action_gate() -> None:
    issuance = _issuance()
    decision = issuance["decision"]
    assert isinstance(decision, dict)
    assert decision["into_sector"]["symbol"] == "XLV"
    assert decision["from_sector"]["symbol"] == "XLK"
    assert decision["actionable"] is False
    assert issuance["actionability_gate"]["status"] == "NO_CLEAR_SETUP"
    assert issuance["policy_binding"]["version"] == DAILY_HYPOTHESIS_POLICY_VERSION


def test_daily_pair_is_input_order_invariant_and_create_once() -> None:
    first = _issuance()
    reverse = _issuance(reverse=True)
    assert canonical_daily_hypothesis_issuance_bytes(first) == (
        canonical_daily_hypothesis_issuance_bytes(reverse)
    )


def test_daily_pair_refuses_incomplete_universe_and_backfill() -> None:
    incomplete = _next_day_result()
    rows = incomplete["live_hypotheses"]
    assert isinstance(rows, list)
    rows.pop()
    with pytest.raises(DailyHypothesisError, match="incomplete"):
        build_daily_hypothesis_issuance(
            incomplete,
            issued_at="2026-12-11T22:05:00Z",
            source_snapshot_id="mvp-eod-20261211T220400Z",
            source_snapshot_sha256="A" * 64,
            source_retrieved_at="2026-12-11T22:04:00Z",
        )

    backfill = _next_day_result()
    target = backfill["target_session"]
    assert isinstance(target, dict)
    target.update(
        {
            "session_date": "2026-12-11",
            "open_utc": "2026-12-11T14:30:00+00:00",
            "close_utc": "2026-12-11T21:00:00+00:00",
        }
    )
    with pytest.raises(DailyHypothesisError, match="backfill"):
        build_daily_hypothesis_issuance(
            backfill,
            issued_at="2026-12-10T22:05:00Z",
            source_snapshot_id="mvp-eod-20261210T220400Z",
            source_snapshot_sha256="A" * 64,
            source_retrieved_at="2026-12-10T22:04:00Z",
        )


@pytest.mark.parametrize(
    ("into_close", "from_close", "expected"),
    [(101.0, 100.0, "WIN"), (99.0, 100.0, "LOSS"), (100.005, 100.0, "TIE")],
)
def test_daily_resolution_uses_pair_spread_and_fixed_tie_band(
    into_close: float,
    from_close: float,
    expected: str,
) -> None:
    issuance = _issuance()
    resolution = _resolution(issuance, into_close=into_close, from_close=from_close)
    validate_daily_hypothesis_resolution(resolution, issuance=issuance)
    assert resolution["evaluation"]["primary_result"] == expected
    assert resolution["evaluation"]["cost_diagnostic_changes_primary_result"] is False


def test_daily_ledger_round_trip_and_scorecard(tmp_path: Path) -> None:
    issuance = _issuance()
    issuance_path = publish_daily_hypothesis_issuance(tmp_path, issuance)
    assert issuance_path.name == "2026-12-14.json"
    resolution = _resolution(issuance)
    resolution_path = publish_daily_hypothesis_resolution(tmp_path, resolution, issuance=issuance)
    assert resolution_path.name == "2026-12-14.json"
    issuances, resolutions = load_daily_hypothesis_ledger(tmp_path)
    view = build_daily_hypothesis_view(issuances, resolutions)
    assert view["scorecard"] == {
        "issued_count": 1,
        "resolved_count": 1,
        "pending_count": 0,
        "wins": 1,
        "losses": 0,
        "ties": 0,
        "win_rate_pct": 100.0,
        "evaluation_target_pct": 65.0,
        "target_is_not_tuning_permission": True,
    }
    assert view["comparisons"][0]["study"] == "DAILY NEXT-SESSION"
    assert view["comparisons"][0]["verdict"] == "WIN"
    diagnostic = view["comparisons"][0]["outcome_diagnostic"]
    assert diagnostic["assessment"]["status"] == "SUPPORTED_ON_TARGET_SESSION"
    assert diagnostic["bindings"]["daily_issuance_id"] == issuance["issuance_id"]
    assert diagnostic["bindings"]["daily_resolution_id"] == resolution["resolution_id"]


def test_daily_issuance_tampering_is_rejected() -> None:
    issuance = _issuance()
    tampered = deepcopy(issuance)
    decision = tampered["decision"]
    assert isinstance(decision, dict)
    decision["actionable"] = True
    with pytest.raises(DailyHypothesisError):
        validate_daily_hypothesis_issuance(tampered)


def test_daily_outcome_diagnostic_is_deterministic_and_read_only() -> None:
    issuance = _issuance()
    resolution = _resolution(issuance)
    issuance_before = canonical_daily_hypothesis_issuance_bytes(issuance)
    resolution_before = canonical_daily_hypothesis_resolution_bytes(resolution, issuance=issuance)

    diagnostic = build_daily_hypothesis_outcome_diagnostic(issuance, resolution)

    assert diagnostic == build_daily_hypothesis_outcome_diagnostic(issuance, resolution)
    assert diagnostic["schema_version"] == (DAILY_HYPOTHESIS_OUTCOME_DIAGNOSTIC_SCHEMA)
    assert diagnostic["record_role"] == ("DERIVED_READ_ONLY_REVIEW_NOT_A_LEDGER_RECORD")
    assert diagnostic["assessment"]["status"] == "SUPPORTED_ON_TARGET_SESSION"
    assert diagnostic["assessment"]["failure_mode"] is None
    assert diagnostic["what_happened"] == {
        "primary_result": "WIN",
        "into_return_pct": pytest.approx(1.0),
        "from_return_pct": pytest.approx(0.0),
        "spy_return_pct": pytest.approx(0.5),
        "into_minus_from_pct": pytest.approx(1.0),
        "into_minus_spy_pct": pytest.approx(0.5),
        "from_minus_spy_pct": pytest.approx(-0.5),
        "into_net_after_cost_diagnostic_pct": pytest.approx(0.9),
        "measurement_window": "TARGET_ADJUSTED_OPEN_TO_TARGET_ADJUSTED_CLOSE",
        "volume_observation": {
            "status": "NOT_RETAINED_IN_DAILY_RESOLUTION_V1",
            "fields_used": [],
            "explanation": (
                "The valid v1 resolution contains adjusted price returns but no "
                "target-session volume field, so this review makes no "
                "volume-based explanation."
            ),
        },
    }
    hints = diagnostic["testable_independent_variable_hints"]
    assert [item["variable"] for item in hints] == [
        "pre_session_signal_vote_gap",
        "pre_session_rank_advantage",
        "pre_session_score_change_gap_5",
        "pre_session_relative_strength_gap_5",
        "pre_session_actionability_gate_alignment",
        "pre_session_confidence_class",
    ]
    assert hints[0]["value"] == 10
    assert hints[1]["value"] == 8
    assert all(item["causal_status"] == "ASSOCIATION_CANDIDATE_ONLY_NOT_CAUSAL" for item in hints)
    assert canonical_daily_hypothesis_issuance_bytes(issuance) == issuance_before
    assert (
        canonical_daily_hypothesis_resolution_bytes(resolution, issuance=issuance)
        == resolution_before
    )


@pytest.mark.parametrize(
    ("into_close", "expected_status", "expected_failure_mode", "disposition"),
    [
        (
            99.0,
            "CONTRADICTED_ON_TARGET_SESSION",
            "INTO_UNDERPERFORMED_FROM",
            "TEST_CANDIDATE_FILTERS_BEFORE_ANY_POLICY_CHANGE",
        ),
        (
            100.005,
            "INCONCLUSIVE_WITHIN_TIE_BAND",
            "PAIR_SPREAD_WITHIN_TIE_BAND",
            "RETAIN_AS_TIE_AND_TEST_WITHOUT_RELABELING",
        ),
    ],
)
def test_daily_outcome_diagnostic_explains_loss_or_tie_without_causal_claim(
    into_close: float,
    expected_status: str,
    expected_failure_mode: str,
    disposition: str,
) -> None:
    issuance = _issuance()
    diagnostic = build_daily_hypothesis_outcome_diagnostic(
        issuance,
        _resolution(issuance, into_close=into_close),
    )

    assessment = diagnostic["assessment"]
    assert assessment["status"] == expected_status
    assert assessment["failure_mode"] == expected_failure_mode
    assert assessment["causal_explanation"] == ("NOT_IDENTIFIABLE_FROM_V1_RECORDS")
    assert assessment["review_disposition"] == disposition
    assert all(
        item["status"]
        in {
            "RESEARCH_CANDIDATE_NOT_A_POLICY_CHANGE",
            "NOT_AVAILABLE_IN_V1_REQUIRES_FUTURE_VERSION",
        }
        for item in diagnostic["candidate_fix_tests"]
    )
    assert "one observation is not validation" in diagnostic["method_boundary"]


def test_daily_outcome_diagnostic_refuses_unbound_resolution() -> None:
    issuance = _issuance()
    resolution = _resolution(issuance)
    other_issuance = build_daily_hypothesis_issuance(
        _next_day_result(),
        issued_at="2026-12-11T22:06:00Z",
        source_snapshot_id="mvp-eod-20261211T220401Z",
        source_snapshot_sha256="C" * 64,
        source_retrieved_at="2026-12-11T22:04:00Z",
    )

    with pytest.raises(DailyHypothesisError, match="does not bind"):
        build_daily_hypothesis_outcome_diagnostic(other_issuance, resolution)
