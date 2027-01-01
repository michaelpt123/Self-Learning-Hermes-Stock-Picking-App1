from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd  # type: ignore[import-untyped]
import pytest

from mrie.mvp import pipeline as pipeline_module
from mrie.mvp.config import BENCHMARK, SECTORS
from mrie.mvp.data import MarketDataValidationError
from mrie.mvp.reporting import (
    build_daily_review_items,
    build_hypothesis_review,
    build_paper_review_item,
    build_weekly_review_item,
    publish_refresh_failure_report,
)


def test_failure_report_explains_incomplete_data_and_preserves_dashboard(tmp_path: Path) -> None:
    reports = tmp_path / "reports" / "mvp"
    reports.mkdir(parents=True)
    dashboard = reports / "market-rotation-dashboard.html"
    trusted = '<meta name="mrie-run-id" content="mvp-eod-20261202T220000Z">trusted'
    dashboard.write_text(trusted, encoding="utf-8")

    result = publish_refresh_failure_report(
        tmp_path,
        MarketDataValidationError(
            "Adjusted-close values must all be finite. <script>alert(1)</script> https://secret.test/x"
        ),
        failed_at=datetime(2026, 12, 3, 2, 30, tzinfo=UTC),
    )

    assert dashboard.read_text(encoding="utf-8") == trusted
    assert result.failure_code == "PUBLIC_DATA_INCOMPLETE"
    assert result.directory.is_relative_to(tmp_path)
    report = json.loads(result.json_path.read_text(encoding="utf-8"))
    assert report["status"] == "FAILED_NOT_SCORED"
    assert report["publication_state"] == "NONE_EXPECTED"
    assert report["last_trusted_analysis"]["run_id"] == "mvp-eod-20261202T220000Z"
    assert report["safeguards"]["directional_score_created"] is False
    assert "never fill missing closes" in report["recommended_fix"]
    assert "https://secret.test" not in report["message"]
    html = result.html_path.read_text(encoding="utf-8")
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html
    assert "The failure was not counted as a win or loss" in html
    assert "last trusted dashboard" in html


def test_failure_report_classifies_source_reproduction_invariant_without_blind_retry(
    tmp_path: Path,
) -> None:
    result = publish_refresh_failure_report(
        tmp_path,
        ValueError("prospective issuance does not reproduce from its source analysis"),
        failed_at=datetime(2026, 12, 21, 23, 17, tzinfo=UTC),
    )

    assert result.failure_code == "APPEND_ONLY_PUBLICATION_INVARIANT_FAILED"
    report = json.loads(result.json_path.read_text(encoding="utf-8"))
    assert report["publication_state"] == "APPEND_ONLY_RECORD_REFUSED"
    assert report["retry_guidance"] == "FIX_CODE_AND_VERIFY_BEFORE_FRESH_INVOCATION"
    assert "mutated or rebound" in report["likely_cause"]
    assert "Do not retry blindly" in report["recommended_fix"]
    assert "pass a regression test" in report["recommended_fix"]
    assert "do not overwrite or backfill" in report["recommended_fix"]


def test_unrelated_value_error_remains_unclassified(tmp_path: Path) -> None:
    result = publish_refresh_failure_report(
        tmp_path,
        ValueError("synthetic unrelated application failure"),
        failed_at=datetime(2026, 12, 21, 23, 18, tzinfo=UTC),
    )

    assert result.failure_code == "UNCLASSIFIED_REFRESH_FAILURE"
    report = json.loads(result.json_path.read_text(encoding="utf-8"))
    assert report["retry_guidance"] == "FIX_OR_REVIEW_BEFORE_RETRY"


def test_daily_review_keeps_abstention_unscored_and_newer_target_pending() -> None:
    settled = {
        "issuance_id": "daily-1",
        "target_session": {"session_date": "2026-12-02"},
        "headline": {
            "status": "NO_CLEAR_SETUP",
            "scenario": "MIXED_OR_FLAT",
            "target_symbol": None,
            "target_sector": None,
            "confidence": {"reason": "No directional sector passed the gate."},
        },
    }
    pending = {
        "issuance_id": "daily-2",
        "target_session": {"session_date": "2026-12-03"},
        "headline": {
            "status": "SETUP",
            "scenario": "BULLISH",
            "target_symbol": "XLV",
            "target_sector": "Health Care",
            "confidence": {"reason": "Six deterministic factors agreed."},
        },
    }
    resolution = {
        "resolution_id": "daily-1.resolution",
        "issuance_binding": {"issuance_id": "daily-1"},
        "evaluation": {
            "accuracy_eligible": False,
            "success": None,
            "observed_scenario": None,
        },
    }

    reviews = build_daily_review_items([settled, pending], [resolution])

    assert [item["verdict"] for item in reviews] == ["ABSTENTION — UNSCORED", "PENDING"]
    assert reviews[0]["resolution_id"] == "daily-1.resolution"
    assert reviews[1]["resolution_id"] is None


def test_paper_review_prefers_active_campaign_over_newer_abstention() -> None:
    active = {
        "issuance_id": "paper-active",
        "target_session": {"session_date": "2026-11-30"},
        "campaign": {
            "status": "ELIGIBLE",
            "entry_session": "2026-11-30",
            "exit_session": "2026-12-04",
            "reason": "EXACT_SIX_OF_SIX_POSITIVE_EVIDENCE",
            "selected_candidate": {"symbol": "XLV", "sector": "Health Care"},
        },
    }
    later_abstention = {
        "issuance_id": "paper-abstain",
        "target_session": {"session_date": "2026-12-03"},
        "campaign": {
            "status": "ABSTENTION",
            "entry_session": None,
            "exit_session": None,
            "reason": "NO_CANDIDATE",
            "selected_candidate": None,
        },
    }

    review = build_paper_review_item([active, later_abstention], [])

    assert review is not None
    assert review["issuance_id"] == "paper-active"
    assert review["verdict"] == "PENDING"
    assert "XLV" in str(review["hypothesis"])


def test_weekly_review_reproduces_returns_points_and_final_label() -> None:
    view = {
        "weeks": [
            {
                "week_start": "2026-11-30",
                "week_end": "2026-12-04",
                "decision_status": "PAIR_ISSUED",
                "outcome_status": "CONFIRMED_ROTATION",
                "reason": "FROZEN_V1_DETERMINISTIC_PAIR_SELECTION",
                "from_sector": {"symbol": "XLK", "sector": "Technology"},
                "into_sector": {"symbol": "XLV", "sector": "Health Care"},
                "returns": {
                    "into_sector": {"gross_return_pct": 2.5},
                    "from_sector": {"gross_return_pct": -1.0},
                    "spy": {"gross_return_pct": 0.5},
                },
                "rotation_score": {
                    "total_points": 3,
                    "maximum_points": 3,
                    "into_minus_from_pct": 3.5,
                    "into_minus_spy_pct": 2.0,
                    "from_minus_spy_pct": -1.5,
                    "point_results": [{"condition": "INTO_GT_SPY", "met": True, "points": 1}],
                },
                "issuance_id": "weekly-1",
                "resolution_id": "weekly-1.resolution",
            }
        ]
    }

    weekly = build_weekly_review_item(view)
    combined = build_hypothesis_review([], weekly, None)

    assert weekly is not None
    assert weekly["verdict"] == "CONFIRMED ROTATION"
    assert "INTO +2.50%" in str(weekly["observed"])
    assert weekly["metrics"]["points"] == 3
    assert combined is not None
    assert combined["items"][0]["resolution_id"] == "weekly-1.resolution"


def test_abstention_recap_uses_exact_retained_resolution_snapshot(tmp_path: Path) -> None:
    snapshot_id = "mvp-eod-20261203T023729Z"
    snapshot = tmp_path / "data" / "mvp" / "snapshots" / snapshot_id
    snapshot.mkdir(parents=True)
    target_closes = {symbol: 95.0 + index for index, symbol in enumerate((*SECTORS, BENCHMARK))}
    target_closes[BENCHMARK] = 99.0
    rows = [
        {"date": session, "symbol": symbol, "adjusted_close": close}
        for session, closes in (
            ("2026-12-01", {symbol: 100.0 for symbol in (*SECTORS, BENCHMARK)}),
            ("2026-12-02", target_closes),
        )
        for symbol, close in closes.items()
    ]
    pd.DataFrame(rows).to_csv(snapshot / "market.csv", index=False)
    resolution = {
        "target_session": {"session_date": "2026-12-02"},
        "source_binding": {"snapshot_id": snapshot_id},
    }

    recap = pipeline_module._descriptive_abstention_outcome(tmp_path, resolution)

    assert recap["basis"] == "EXACT_RETAINED_RESOLUTION_SNAPSHOT__DESCRIPTIVE_UNSCORED"
    assert recap["spy_return_pct"] == pytest.approx(-1.0)
    assert recap["strongest_sector"]["symbol"] == SECTORS[-1]
    assert recap["weakest_sector"]["symbol"] == SECTORS[0]
