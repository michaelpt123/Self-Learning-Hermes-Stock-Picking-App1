"""Artifact-publication tests for the market-rotation MVP refresh pipeline."""

from __future__ import annotations

import json
from copy import deepcopy
from datetime import UTC, date, datetime, timedelta
from hashlib import sha256
from pathlib import Path

import pandas as pd  # type: ignore[import-untyped]
import pytest

from mrie.errors import GovernedFileError
from mrie.mvp import pipeline as pipeline_module
from mrie.mvp.analysis import compute_features
from mrie.mvp.config import ALL_SYMBOLS, SECTOR_NAMES, SOURCE_NAME
from mrie.mvp.next_day import build_next_day_hypotheses
from mrie.mvp.paper_setup import (
    build_paper_issuance,
    build_paper_operational_miss,
    build_paper_resolution,
    publish_paper_issuance,
    publish_paper_resolution,
)
from mrie.mvp.pipeline import run_refresh
from mrie.mvp.prospective import (
    RETAINED_LEGACY_ISSUER_MODULE_SHA256,
    ProspectiveLedgerError,
    build_prospective_issuance,
    canonical_prospective_issuance_bytes,
    publish_prospective_issuance,
)
from mrie.mvp.prospective_resolution import (
    ProspectiveResolutionError,
    build_prospective_resolution,
    publish_prospective_resolution,
)
from mrie.mvp.weekly_rotation import (
    build_weekly_rotation_issuance,
    build_weekly_rotation_resolution,
    publish_weekly_rotation_issuance,
    publish_weekly_rotation_resolution,
)
from mrie.sources.calendar import xnys_sessions
from tests.test_mvp_prospective import _next_day_result, _regular_multi_working_result
from tests.test_mvp_prospective_resolution import (
    _abstention_resolution,
    _directional_issuance,
    _target_frame,
)

RUN_TIME = datetime(2026, 11, 25, 20, 30, tzinfo=UTC)
AS_OF = "2026-11-24"
FRESH_AS_OF = "2026-11-25"
SOURCE_RETRIEVED_AT = datetime(2026, 11, 26, 15, 39, tzinfo=UTC)
ISSUE_TIME = datetime(2026, 11, 26, 15, 40, tzinfo=UTC)


def _write_completed_prospective_status_source(
    root: Path,
    *,
    run_id: str,
    metadata: dict[str, object],
    market_bytes: bytes = b"date,symbol,adjusted_close,volume\n",
    analysis: dict[str, object] | None = None,
    write_report_completion: bool = True,
) -> str:
    snapshot = root / "data/mvp/snapshots" / run_id
    report = root / "reports/mvp" / run_id
    snapshot.mkdir(parents=True, exist_ok=True)
    report.mkdir(parents=True, exist_ok=True)
    (snapshot / "market.csv").write_bytes(market_bytes)
    (snapshot / "analysis.json").write_text(
        json.dumps(analysis or {}, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    source = {"run_id": run_id, **metadata}
    (snapshot / "source.json").write_text(
        json.dumps(source, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    completion = {
        "run_id": run_id,
        "as_of": metadata["last_completed_session"],
        "status": "COMPLETE",
        "snapshot_artifacts": ["market.csv", "source.json", "analysis.json"],
        "report_artifacts": ["dashboard.html", "summary.md"],
    }
    completion_bytes = (json.dumps(completion, sort_keys=True) + "\n").encode("utf-8")
    (snapshot / "complete.json").write_bytes(completion_bytes)
    if write_report_completion:
        (report / "complete.json").write_bytes(completion_bytes)
    return sha256(market_bytes).hexdigest().upper()


def _completed_source_issuance(
    root: Path,
    issuance: dict[str, object],
) -> dict[str, object]:
    retained = deepcopy(issuance)
    source_value = retained["source_binding"]
    assert isinstance(source_value, dict)
    metadata: dict[str, object] = {
        "retrieved_at_utc": source_value["retrieved_at_utc"],
        "last_session": source_value["latest_bar_date"],
        "last_completed_session": source_value["last_completed_session"],
        "completed_session_lag": source_value["completed_session_lag"],
    }
    target_value = retained["target_session"]
    assert isinstance(target_value, dict)
    target_session = str(target_value["session_date"])
    if target_session == "2026-11-27":
        next_day = _next_day_result()
    elif target_session == "2026-11-30":
        next_day = _regular_multi_working_result()
    else:  # pragma: no cover - focused fixtures use only these frozen targets
        raise AssertionError(f"unsupported completed-source target {target_session}")
    source_session = str(source_value["last_completed_session"])
    market_bytes = (
        _target_frame(source_session)
        .to_csv(
            index=False,
            date_format="%Y-%m-%d",
            float_format="%.17g",
            lineterminator="\n",
        )
        .encode("utf-8")
    )
    source_value["snapshot_sha256"] = _write_completed_prospective_status_source(
        root,
        run_id=str(source_value["snapshot_id"]),
        metadata=metadata,
        market_bytes=market_bytes,
        analysis={"next_day_hypotheses": next_day},
    )
    return retained


def _completed_directional_issuance(root: Path) -> dict[str, object]:
    return _completed_source_issuance(root, _directional_issuance())


def _completed_abstention_resolution(
    root: Path,
) -> tuple[dict[str, object], dict[str, object]]:
    issuance, _resolution = _abstention_resolution()
    retained_issuance = _completed_source_issuance(root, issuance)
    resolution_metadata: dict[str, object] = {
        "retrieved_at_utc": "2026-11-27T18:05:00Z",
        "last_session": "2026-11-27",
        "last_completed_session": "2026-11-27",
        "completed_session_lag": 0,
    }
    source_hash = _write_completed_prospective_status_source(
        root,
        run_id="mvp-eod-20261127T180500Z",
        metadata=resolution_metadata,
        market_bytes=_target_frame("2026-11-27")
        .to_csv(
            index=False,
            date_format="%Y-%m-%d",
            float_format="%.17g",
            lineterminator="\n",
        )
        .encode("utf-8"),
        analysis={"next_day_hypotheses": _regular_multi_working_result()},
    )
    resolution = build_prospective_resolution(
        retained_issuance,
        _target_frame("2026-11-27"),
        resolved_at="2026-11-27T18:06:00Z",
        source_snapshot_id="mvp-eod-20261127T180500Z",
        source_snapshot_sha256=source_hash,
        source_retrieved_at="2026-11-27T18:05:00Z",
        last_completed_session="2026-11-27",
        latest_bar_date="2026-11-27",
    )
    return retained_issuance, resolution


def _completed_directional_resolution(
    root: Path,
) -> tuple[dict[str, object], dict[str, object]]:
    issuance = _completed_directional_issuance(root)
    resolution_metadata: dict[str, object] = {
        "retrieved_at_utc": "2026-11-30T21:05:00Z",
        "last_session": "2026-11-30",
        "last_completed_session": "2026-11-30",
        "completed_session_lag": 0,
    }
    source_hash = _write_completed_prospective_status_source(
        root,
        run_id="mvp-eod-20261130T210500Z",
        metadata=resolution_metadata,
        market_bytes=_target_frame("2026-11-30")
        .to_csv(
            index=False,
            date_format="%Y-%m-%d",
            float_format="%.17g",
            lineterminator="\n",
        )
        .encode("utf-8"),
    )
    resolution = build_prospective_resolution(
        issuance,
        _target_frame("2026-11-30"),
        resolved_at="2026-11-30T21:06:00Z",
        source_snapshot_id="mvp-eod-20261130T210500Z",
        source_snapshot_sha256=source_hash,
        source_retrieved_at="2026-11-30T21:05:00Z",
        last_completed_session="2026-11-30",
        latest_bar_date="2026-11-30",
    )
    return issuance, resolution


def market_frame() -> pd.DataFrame:
    dates = pd.bdate_range(end=AS_OF, periods=320)
    rows: list[dict[str, object]] = []
    for symbol_index, symbol in enumerate(ALL_SYMBOLS):
        for session_index, session_date in enumerate(dates):
            rows.append(
                {
                    "date": session_date,
                    "symbol": symbol,
                    "adjusted_close": 100.0 + symbol_index + session_index * 0.1,
                    "volume": 1_000_000.0 + symbol_index * 1_000 + session_index,
                }
            )
    return pd.DataFrame(rows)


def fresh_xnys_market_frame() -> pd.DataFrame:
    sessions = xnys_sessions(date(2025, 1, 1), date.fromisoformat(FRESH_AS_OF))[-320:]
    rows: list[dict[str, object]] = []
    for symbol_index, symbol in enumerate(ALL_SYMBOLS):
        price = 90.0 + symbol_index
        for session_index, session in enumerate(sessions):
            daily_return = (
                0.0002
                + ((symbol_index % 7) - 3) * 0.00005
                + (((session_index + symbol_index) % 13) - 6) * 0.00008
            )
            price *= 1.0 + daily_return
            rows.append(
                {
                    "date": session.session_date,
                    "symbol": symbol,
                    "adjusted_close": price,
                    "volume": (1_000_000.0 + symbol_index * 10_000 + (session_index % 23) * 2_500),
                }
            )
    return pd.DataFrame(rows)


def analysis_document() -> dict[str, object]:
    return {
        "schema_version": "mrie.market_rotation_mvp.v1",
        "as_of_date": AS_OF,
        "current_rankings": [
            {
                "symbol": "XLK",
                "rank": 1,
                "rotation_score": 88.2,
                "score_change_5": 4.0,
                "state": "LEADING",
            },
            {
                "symbol": "XLF",
                "rank": 2,
                "rotation_score": 78.1,
                "score_change_5": 6.5,
                "state": "EMERGING",
            },
            {
                "symbol": "XLE",
                "rank": 11,
                "rotation_score": 20.4,
                "score_change_5": -7.0,
                "state": "WEAKENING",
            },
        ],
        "score_history": [],
        "episodes": [],
        "handoffs": [],
        "forward_outcomes": [],
        "context": [],
        "methodology": {},
        "weights": {},
        "claim_label": "Demand/flow proxies — not actual ETF fund flows",
        "data_quality": {},
    }


def _dashboard_for_run(run_id: str, label: str) -> str:
    return (
        "<html><head>"
        f'<meta name="mrie-run-id" content="{run_id}">'
        f"</head><body>{label}</body></html>"
    )


def source_document() -> dict[str, object]:
    return {
        "source": SOURCE_NAME,
        "retrieved_at_utc": "2026-11-25T20:29:00+00:00",
        "requested_years": 3,
        "last_session": AS_OF,
        "last_completed_session": AS_OF,
        "in_progress_bar_excluded": True,
        "row_count": 320 * 19,
        "symbol_count": 19,
        "limitations": [
            "Latest-revised history.",
            "Price and volume are demand/flow proxies, not actual ETF fund flows.",
        ],
    }


def fresh_source_document() -> dict[str, object]:
    return {
        "source": SOURCE_NAME,
        "retrieved_at_utc": SOURCE_RETRIEVED_AT.isoformat(),
        "requested_years": 3,
        "last_session": FRESH_AS_OF,
        "last_completed_session": FRESH_AS_OF,
        "completed_session_lag": 0,
        "in_progress_bar_excluded": True,
        "row_count": 320 * 19,
        "symbol_count": 19,
        "limitations": [
            "Latest-revised history.",
            "Price and volume are demand/flow proxies, not actual ETF fund flows.",
        ],
    }


def weekly_xnys_market_frame(end_session: date) -> pd.DataFrame:
    """Return a complete adjusted-OHLC frame through one weekly-game cutoff."""

    sessions = xnys_sessions(date(2025, 1, 1), end_session)[-320:]
    rows: list[dict[str, object]] = []
    for symbol_index, symbol in enumerate(ALL_SYMBOLS):
        previous_close: float | None = None
        for session_index, session in enumerate(sessions):
            adjusted_open = 90.0 + symbol_index if previous_close is None else previous_close
            daily_return = (
                0.0002
                + ((symbol_index % 7) - 3) * 0.00005
                + (((session_index + symbol_index) % 13) - 6) * 0.00008
            )
            adjusted_close = adjusted_open * (1.0 + daily_return)
            adjusted_high = max(adjusted_open, adjusted_close) * 1.001
            adjusted_low = min(adjusted_open, adjusted_close) * 0.999
            high_low = adjusted_high - adjusted_low
            rows.append(
                {
                    "date": session.session_date,
                    "symbol": symbol,
                    "adjusted_open": adjusted_open,
                    "adjusted_high": adjusted_high,
                    "adjusted_low": adjusted_low,
                    "adjusted_close": adjusted_close,
                    "volume": (1_000_000.0 + symbol_index * 10_000 + (session_index % 23) * 2_500),
                    "opening_gap": (
                        float("nan")
                        if previous_close is None
                        else adjusted_open / previous_close - 1.0
                    ),
                    "intraday_range": high_low / adjusted_open,
                    "close_location": (adjusted_close - adjusted_low) / high_low,
                }
            )
            previous_close = adjusted_close
    return pd.DataFrame(rows)


def weekly_rankings() -> list[dict[str, object]]:
    rows: list[tuple[str, int, float, str, float, float, float, float, float]] = [
        ("XLP", 1, 78.0, "LEADING", 1.4, -2.9, 4.5, 0.7, -5.0),
        ("XLV", 2, 72.5, "LEADING", 2.0, 2.1, 2.2, 0.5, 22.5),
        ("XLY", 3, 72.5, "LEADING", 1.8, 0.1, 3.2, 0.3, -3.5),
        ("XLC", 4, 63.5, "NEUTRAL", 2.8, 1.8, 0.7, 0.1, 29.5),
        ("XLRE", 5, 55.5, "NEUTRAL", 1.2, -1.1, 2.0, 0.2, -21.5),
        ("XLB", 6, 55.0, "NEUTRAL", 3.7, 3.9, 1.7, -0.2, 20.0),
        ("XLF", 7, 50.0, "NEUTRAL", 1.1, 0.1, 1.0, 0.4, -0.5),
        ("XLU", 8, 48.5, "WEAKENING", -0.1, -3.9, 2.2, 0.01, -34.5),
        ("XLI", 9, 29.0, "NEUTRAL", 0.8, 0.1, -0.8, -0.3, -1.5),
        ("XLE", 10, 15.0, "NEUTRAL", -0.5, -0.6, -3.2, -0.03, -16.0),
        ("XLK", 11, 10.5, "NEUTRAL", -2.0, 0.2, -8.1, -1.3, 10.5),
    ]
    rankings: list[dict[str, object]] = []
    for symbol, rank, score, state, rs5, acceleration, trend, volume, change in rows:
        rankings.append(
            {
                "symbol": symbol,
                "name": SECTOR_NAMES[symbol],
                "rank": rank,
                "rotation_score": score,
                "state": state,
                "return_5": rs5 + 1.0,
                "return_20": rs5 + 2.0,
                "return_60": rs5 + 3.0,
                "relative_strength_5": rs5,
                "relative_strength_20": rs5 - 0.25,
                "relative_strength_60": rs5 - 0.5,
                "momentum_acceleration": acceleration,
                "trend": trend,
                "volume_confirmation": volume,
                "drawdown_60": -float(rank),
                "score_change_5": change,
            }
        )
    return rankings


def weekly_analysis_document(as_of: date) -> dict[str, object]:
    result = analysis_document()
    result["as_of_date"] = as_of.isoformat()
    result["current_rankings"] = weekly_rankings()
    return result


def eligible_next_day_result() -> dict[str, object]:
    result = deepcopy(_regular_multi_working_result())
    hypothesis = result["live_hypotheses"][0]
    assert isinstance(hypothesis, dict)
    hypothesis["scenario"] = "BULLISH"
    hypothesis["signal_votes"] = 6
    evidence = hypothesis["evidence"]
    assert isinstance(evidence, list)
    for item in evidence:
        assert isinstance(item, dict)
        item["vote"] = 1
    headline = result["headline"]
    assert isinstance(headline, dict)
    headline["scenario"] = "BULLISH"
    return result


def completed_eligible_paper_source(root: Path) -> dict[str, object]:
    next_day = eligible_next_day_result()
    frame = weekly_xnys_market_frame(date(2026, 11, 27))
    source_hash = _write_completed_prospective_status_source(
        root,
        run_id="mvp-eod-20261129T115900Z",
        metadata={
            "retrieved_at_utc": "2026-11-29T11:59:00Z",
            "last_session": "2026-11-27",
            "last_completed_session": "2026-11-27",
            "completed_session_lag": 0,
        },
        market_bytes=frame.to_csv(
            index=False,
            date_format="%Y-%m-%d",
            float_format="%.17g",
            lineterminator="\n",
        ).encode("utf-8"),
        analysis={"next_day_hypotheses": next_day},
    )
    prospective = build_prospective_issuance(
        next_day,
        issued_at="2026-11-29T12:00:00Z",
        source_snapshot_id="mvp-eod-20261129T115900Z",
        source_snapshot_sha256=source_hash,
        source_retrieved_at="2026-11-29T11:59:00Z",
        last_completed_session="2026-11-27",
        latest_bar_date="2026-11-27",
    )
    publish_prospective_issuance(root, prospective)
    return prospective


def weekly_source_document(
    frame: pd.DataFrame,
    *,
    retrieved_at: datetime,
) -> dict[str, object]:
    as_of = pd.to_datetime(frame["date"]).max().date().isoformat()
    return {
        "source": SOURCE_NAME,
        "retrieved_at_utc": retrieved_at.isoformat(),
        "requested_years": 3,
        "last_session": as_of,
        "last_completed_session": as_of,
        "completed_session_lag": 0,
        "in_progress_bar_excluded": True,
        "row_count": len(frame),
        "symbol_count": len(ALL_SYMBOLS),
        "limitations": [
            "Latest-revised history.",
            "Price and volume are demand/flow proxies, not actual ETF fund flows.",
        ],
    }


def stub_weekly_refresh(
    monkeypatch: pytest.MonkeyPatch,
    frame: pd.DataFrame,
    *,
    retrieved_at: datetime,
) -> None:
    as_of = pd.to_datetime(frame["date"]).max().date()
    metadata = weekly_source_document(frame, retrieved_at=retrieved_at)

    def fake_download(years: int = 3) -> tuple[pd.DataFrame, dict[str, object]]:
        assert years == 3
        return frame.copy(), dict(metadata)

    monkeypatch.setattr(pipeline_module, "download_public_eod", fake_download)
    monkeypatch.setattr(
        pipeline_module,
        "analyze_market",
        lambda _frame: weekly_analysis_document(as_of),
    )
    monkeypatch.setattr(
        pipeline_module,
        "render_dashboard",
        lambda _analysis, rendered_metadata: _dashboard_for_run(
            str(rendered_metadata["run_id"]),
            "MRIE weekly-rotation dashboard",
        ),
    )


def existing_weekly_issuance(root: Path) -> dict[str, object]:
    frame = weekly_xnys_market_frame(date(2026, 11, 27))
    source_hash = _write_completed_prospective_status_source(
        root,
        run_id="mvp-eod-20261127T183500Z",
        metadata={
            "retrieved_at_utc": "2026-11-27T18:30:00Z",
            "last_session": "2026-11-27",
            "last_completed_session": "2026-11-27",
            "completed_session_lag": 0,
        },
        market_bytes=frame.to_csv(
            index=False,
            date_format="%Y-%m-%d",
            float_format="%.17g",
            lineterminator="\n",
        ).encode("utf-8"),
        analysis=weekly_analysis_document(date(2026, 11, 27)),
    )
    return build_weekly_rotation_issuance(
        weekly_rankings(),
        issued_at="2026-11-27T18:35:00Z",
        source_snapshot_id="mvp-eod-20261127T183500Z",
        source_snapshot_sha256=source_hash,
        source_retrieved_at="2026-11-27T18:30:00Z",
        as_of_session=date(2026, 11, 27),
        target_week_start=date(2026, 11, 30),
    )


def analysis_document_with_actual_next_day(frame: pd.DataFrame) -> dict[str, object]:
    result = analysis_document()
    result["as_of_date"] = FRESH_AS_OF
    features = compute_features(frame)
    result["next_day_hypotheses"] = build_next_day_hypotheses(
        features,
        market_frame=frame,
    )
    return result


def _paper_source(session_date: date, *, suffix: str) -> dict[str, object]:
    session = xnys_sessions(session_date, session_date)[0]
    factors = (
        "rank",
        "relative_strength_5",
        "momentum_acceleration",
        "trend",
        "volume_confirmation",
        "score_change_5",
    )
    return {
        "issuance_id": f"prospective-{session_date}-{suffix}",
        "issued_at_utc": (session.open_time - timedelta(hours=18))
        .isoformat()
        .replace("+00:00", "Z"),
        "target_session": {
            "session_date": session.session_date.isoformat(),
            "open_utc": session.open_time.isoformat(),
            "close_utc": session.close_time.isoformat(),
            "is_early_close": session.is_early_close,
        },
        "hypotheses": [
            {
                "symbol": "XLV",
                "sector": SECTOR_NAMES["XLV"],
                "status": "WORKING_HYPOTHESIS",
                "scenario": "BULLISH",
                "signal_votes": 6,
                "evidence": [
                    {
                        "factor": factor,
                        "value": float(index + 1),
                        "vote": 1,
                        "interpretation": "Frozen pipeline test evidence.",
                    }
                    for index, factor in enumerate(factors)
                ],
            }
        ],
    }


@pytest.fixture
def stubbed_pipeline(monkeypatch: pytest.MonkeyPatch) -> list[object]:
    calls: list[object] = []

    def fake_analyze(frame: pd.DataFrame) -> dict[str, object]:
        calls.append(("analyze", frame.copy()))
        return analysis_document()

    def fake_dashboard(analysis: dict[str, object], metadata: dict[str, object]) -> str:
        calls.append(("dashboard", analysis, metadata))
        return _dashboard_for_run(str(metadata["run_id"]), "MRIE dashboard")

    monkeypatch.setattr(pipeline_module, "analyze_market", fake_analyze)
    monkeypatch.setattr(pipeline_module, "render_dashboard", fake_dashboard)
    return calls


def test_summary_prioritizes_daily_result_and_demotes_longer_horizon_research() -> None:
    analysis = analysis_document()

    def review_item(study: str, target: str) -> dict[str, object]:
        return {
            "study": study,
            "target": target,
            "measurement_window": "Frozen test window",
            "hypothesis": f"Expected result for {study}.",
            "why": "Predeclared test evidence.",
            "observed": f"Observed result for {study}.",
            "verdict": "WIN",
            "issuance_id": f"{study}-issuance",
            "resolution_id": f"{study}-resolution",
            "scoring_note": "Scored only after the frozen horizon.",
        }

    daily_item = review_item("DAILY NEXT-SESSION", "2026-12-02")
    daily_item["outcome_diagnostic"] = {
        "assessment": {
            "status": "SUPPORTED_ON_TARGET_SESSION",
            "mechanical_reason": "The INTO leg outperformed the FROM leg.",
            "pre_session_evidence_summary": "The frozen selector favored the INTO leg.",
        },
        "testable_independent_variable_hints": [
            {
                "variable": "pre_session_signal_vote_gap",
                "value": 6,
                "hypothesis_to_test": "Larger vote gaps may improve separation.",
            }
        ],
        "candidate_fix_tests": [
            {
                "test": "MINIMUM_PRE_SESSION_PAIR_SEPARATION",
                "proposal": "Test a fixed separation filter walk-forward.",
            }
        ],
        "method_boundary": "Derived diagnostic only; no causal or cash claim.",
    }
    analysis["hypothesis_review"] = {
        "schema_version": "mrie.mvp.hypothesis_review.v1",
        "items": [
            review_item("WEEKLY FROM / INTO ROTATION", "2026-11-30 to 2026-12-04"),
            daily_item,
            review_item("A+ FIVE-SESSION PAPER TEST", "2026-11-30"),
        ],
        "claim_boundary": "Paper research only; no result authorizes cash.",
    }
    analysis["next_day_hypotheses"] = {
        "target_session": {"session_date": "2026-12-02", "is_early_close": False},
        "headline": {"status": "NO_CLEAR_SETUP", "scenario": "MIXED_OR_FLAT"},
        "freshness": {"status": "LATEST_COMPLETED_SESSION_CONFIRMED"},
    }
    next_day = analysis["next_day_hypotheses"]
    assert isinstance(next_day, dict)
    assert "research_primary" not in next_day
    analysis["daily_hypothesis"] = {
        "current_hypothesis": {
            "target_session": "2026-12-02",
            "decision": {
                "from_sector": {"symbol": "XLP", "sector": "Consumer Staples"},
                "into_sector": {"symbol": "XLK", "sector": "Technology"},
                "confidence": "MODERATE_EVIDENCE",
            },
        }
    }

    summary = pipeline_module._summary_markdown(analysis, source_document())

    daily_heading = summary.index("## Daily hypothesis and result")
    daily_study = summary.index("### DAILY NEXT-SESSION — 2026-12-02")
    leaders = summary.index("## Leaders")
    longer_heading = summary.index("## Longer-horizon paper research — historical and future")
    weekly_study = summary.index("### WEEKLY FROM / INTO ROTATION — 2026-11-30 to 2026-12-04")
    paper_study = summary.index("### A+ FIVE-SESSION PAPER TEST — 2026-11-30")
    next_session = summary.index("## Next trading session")
    conclusion = summary.index("## Today's conclusion")

    assert (
        daily_heading
        < daily_study
        < leaders
        < longer_heading
        < weekly_study
        < paper_study
        < next_session
        < conclusion
    )
    level_two_headings = [line for line in summary.splitlines() if line.startswith("## ")]
    assert level_two_headings[-1] == "## Today's conclusion"
    assert "**Assessment:** SUPPORTED_ON_TARGET_SESSION" in summary
    assert "`pre_session_signal_vote_gap` = 6" in summary
    assert "MINIMUM_PRE_SESSION_PAIR_SEPARATION" in summary
    assert "no causal or cash claim" in summary
    assert "Daily research hypothesis: FROM XLP" in summary
    assert "INTO XLK" in summary
    assert "Daily evidence label: MODERATE_EVIDENCE" in summary
    assert "research_primary" not in next_day


def test_run_refresh_creates_complete_run_and_latest_dashboard(
    tmp_path: Path,
    stubbed_pipeline: list[object],
) -> None:
    result = run_refresh(
        tmp_path,
        frame=market_frame(),
        source_metadata=source_document(),
        now=RUN_TIME,
    )

    assert result.run_id == "mvp-eod-20261125T203000Z"
    assert result.as_of.isoformat() == AS_OF
    assert result.snapshot_directory == tmp_path / "data/mvp/snapshots" / result.run_id
    assert result.report_directory == tmp_path / "reports/mvp" / result.run_id
    for path in (
        result.market_path,
        result.source_path,
        result.analysis_path,
        result.dashboard_path,
        result.summary_path,
        result.latest_dashboard_path,
    ):
        assert path.is_file(), path
    assert (
        json.loads((result.snapshot_directory / "complete.json").read_text("utf-8"))["status"]
        == "COMPLETE"
    )
    assert (
        json.loads((result.report_directory / "complete.json").read_text("utf-8"))["status"]
        == "COMPLETE"
    )

    persisted_market = pd.read_csv(result.market_path)
    assert list(persisted_market.columns) == ["date", "symbol", "adjusted_close", "volume"]
    assert len(persisted_market) == 320 * 19
    assert persisted_market.iloc[0]["symbol"] == "GDX"  # canonical date/symbol sort
    source = json.loads(result.source_path.read_text("utf-8"))
    assert source["source"] == SOURCE_NAME
    assert source["row_count"] == 320 * 19
    assert source["in_progress_bar_excluded"] is True
    assert json.loads(result.analysis_path.read_text("utf-8")) == analysis_document()
    assert result.latest_dashboard_path.read_bytes() == result.dashboard_path.read_bytes()

    summary = result.summary_path.read_text("utf-8")
    assert "## Leaders" in summary and "**XLK**" in summary
    assert "## Rising" in summary and "**XLF**" in summary
    assert "## Weakening" in summary and "**XLE**" in summary
    assert "not actual ETF fund flows" in summary
    assert "## Today's conclusion" in summary
    call_names: list[object] = []
    for call in stubbed_pipeline:
        assert isinstance(call, tuple)
        call_names.append(call[0])
    assert call_names == ["analyze", "dashboard"]


def test_run_refresh_is_deterministic_and_refuses_run_id_collision(
    tmp_path: Path,
    stubbed_pipeline: list[object],
) -> None:
    first_root = tmp_path / "first"
    second_root = tmp_path / "second"
    first_root.mkdir()
    second_root.mkdir()
    frame = market_frame()
    first = run_refresh(
        first_root,
        frame=frame,
        source_metadata=source_document(),
        now=RUN_TIME,
    )
    second = run_refresh(
        second_root,
        frame=frame.sample(frac=1.0, random_state=7),
        source_metadata=source_document(),
        now=RUN_TIME,
    )
    for first_path, second_path in (
        (first.market_path, second.market_path),
        (first.source_path, second.source_path),
        (first.analysis_path, second.analysis_path),
        (first.dashboard_path, second.dashboard_path),
        (first.summary_path, second.summary_path),
    ):
        assert first_path.read_bytes() == second_path.read_bytes()

    before = {
        path: path.read_bytes()
        for path in (
            first.market_path,
            first.source_path,
            first.analysis_path,
            first.dashboard_path,
            first.summary_path,
        )
    }
    with pytest.raises(FileExistsError, match="already exists"):
        run_refresh(
            first_root,
            frame=frame,
            source_metadata=source_document(),
            now=RUN_TIME,
        )
    assert all(path.read_bytes() == content for path, content in before.items())


def test_run_refresh_fetches_when_frame_is_absent(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    stubbed_pipeline: list[object],
) -> None:
    downloads: list[int] = []

    def fake_download(years: int = 3) -> tuple[pd.DataFrame, dict[str, object]]:
        downloads.append(years)
        return market_frame(), source_document()

    monkeypatch.setattr(pipeline_module, "download_public_eod", fake_download)
    result = run_refresh(tmp_path, years=4, now=RUN_TIME)
    assert downloads == [4]
    assert result.dashboard_path.is_file()


def test_run_refresh_rejects_naive_clock_before_writing(
    tmp_path: Path,
    stubbed_pipeline: list[object],
) -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        run_refresh(tmp_path, frame=market_frame(), now=datetime(2026, 11, 25, 20, 30))
    assert not (tmp_path / "data/mvp").exists()


def test_run_refresh_canonicalizes_before_duplicate_validation(
    tmp_path: Path,
    stubbed_pipeline: list[object],
) -> None:
    frame = market_frame()
    duplicate = frame.iloc[[0]].copy()
    duplicate["date"] = pd.to_datetime(duplicate["date"]) + pd.Timedelta(hours=6)
    frame = pd.concat([frame, duplicate], ignore_index=True)

    with pytest.raises(ValueError, match="duplicate date/symbol"):
        run_refresh(tmp_path, frame=frame, now=RUN_TIME)
    assert not (tmp_path / "data/mvp").exists()


def test_latest_dashboard_does_not_regress_to_an_older_run(tmp_path: Path) -> None:
    reports_root = tmp_path / "reports" / "mvp"
    reports_root.mkdir(parents=True)
    latest = reports_root / "market-rotation-dashboard.html"
    newer_run = "mvp-eod-20261125T210000Z"
    older_run = "mvp-eod-20261125T205900Z"

    pipeline_module._write_latest_atomic(
        latest,
        _dashboard_for_run(newer_run, "newer"),
        tmp_path,
        newer_run,
    )
    pipeline_module._write_latest_atomic(
        latest,
        _dashboard_for_run(older_run, "older"),
        tmp_path,
        older_run,
    )

    published = latest.read_text("utf-8")
    assert newer_run in published
    assert "newer" in published
    assert older_run not in published
    assert "older" not in published


def test_pre_cohort_early_close_publishes_only_prospective_issuance(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    frame = fresh_xnys_market_frame()

    def fake_download(years: int = 3) -> tuple[pd.DataFrame, dict[str, object]]:
        assert years == 3
        return frame.copy(), fresh_source_document()

    monkeypatch.setattr(pipeline_module, "download_public_eod", fake_download)
    monkeypatch.setattr(
        pipeline_module,
        "render_dashboard",
        lambda _analysis, metadata: _dashboard_for_run(
            str(metadata["run_id"]),
            "MRIE fresh-session dashboard",
        ),
    )

    result = run_refresh(tmp_path, years=3, now=ISSUE_TIME)

    assert result.prospective_path is not None
    assert result.prospective_path == (tmp_path / "data/mvp/prospective/issuances/2026-11-27.json")
    assert result.prospective_path.is_file()
    issuance = json.loads(result.prospective_path.read_text("utf-8"))
    assert issuance["resolution_status"] == "PENDING"
    assert issuance["target_session"]["session_date"] == "2026-11-27"
    assert issuance["target_session"]["is_early_close"] is True
    assert "reduced session hours" in issuance["target_session"]["comparability_warning"]
    assert issuance["headline"]["status"] == "NO_CLEAR_SETUP"
    assert issuance["headline"]["scenario"] == "MIXED_OR_FLAT"
    assert issuance["headline"]["target_symbol"] is None
    assert issuance["headline"]["target_sector"] is None
    assert result.paper_issuance_path is None
    assert result.paper_decision_paths == ()
    analysis = json.loads(result.analysis_path.read_text("utf-8"))
    assert "paper_live_test" not in analysis
    completion = json.loads((result.snapshot_directory / "complete.json").read_text("utf-8"))
    assert completion["prospective_issuance"] is None
    assert completion["prospective_issuance_ledger_bindings"] == [
        "data/mvp/prospective/issuances/2026-11-27.json"
    ]
    source_run = str(issuance["source_binding"]["snapshot_id"])
    source_completion = json.loads(
        (tmp_path / "data/mvp/snapshots" / source_run / "complete.json").read_text("utf-8")
    )
    assert source_completion["prospective_issuance"] is None
    assert source_completion["prospective_issuance_ledger_bindings"] == []
    assert source_completion["prospective_issuance_planned_count"] == 1
    assert completion["paper_issuance"] is None
    assert completion["paper_decisions"] == []


def test_daily_research_display_does_not_mutate_prospective_source_before_publication(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    frame = fresh_xnys_market_frame()
    source_analysis = analysis_document_with_actual_next_day(frame)
    current_hypothesis = {
        "target_session": "2026-11-27",
        "decision": {
            "confidence": "RESEARCH_ONLY",
            "from_sector": {"symbol": "XLK", "sector": "Technology"},
            "into_sector": {"symbol": "XLV", "sector": "Health Care"},
        },
    }
    daily_view: dict[str, object] = {
        "schema_version": "mrie.mvp.daily_hypothesis_view.v1",
        "current_hypothesis": current_hypothesis,
        "comparisons": [],
    }

    def fake_download(years: int = 3) -> tuple[pd.DataFrame, dict[str, object]]:
        assert years == 3
        return frame.copy(), fresh_source_document()

    monkeypatch.setattr(pipeline_module, "download_public_eod", fake_download)
    monkeypatch.setattr(
        pipeline_module,
        "analyze_market",
        lambda _frame: deepcopy(source_analysis),
    )
    monkeypatch.setattr(
        pipeline_module,
        "render_dashboard",
        lambda _analysis, metadata: _dashboard_for_run(
            str(metadata["run_id"]),
            "MRIE immutable prospective-source dashboard",
        ),
    )
    monkeypatch.setattr(
        pipeline_module,
        "_plan_daily_hypothesis",
        lambda *_args, **_kwargs: ([], [], deepcopy(daily_view)),
    )

    result = run_refresh(tmp_path, years=3, now=ISSUE_TIME)

    assert result.prospective_path is not None
    issuance = json.loads(result.prospective_path.read_text("utf-8"))
    source_binding = issuance["source_binding"]
    assert isinstance(source_binding, dict)
    source_snapshot = (
        tmp_path / "data/mvp/snapshots" / str(source_binding["snapshot_id"]) / "analysis.json"
    )
    persisted = json.loads(source_snapshot.read_text("utf-8"))
    assert persisted["daily_hypothesis"] == daily_view
    next_day = persisted["next_day_hypotheses"]
    assert isinstance(next_day, dict)
    assert "research_primary" not in next_day
    pipeline_module._validate_prospective_issuance_source_content(tmp_path, issuance)


def test_daily_ledger_records_missed_vintage_and_missed_issuance_without_backfill(
    tmp_path: Path,
) -> None:
    first_issuance, first_resolution = _completed_abstention_resolution(tmp_path)
    publish_prospective_issuance(tmp_path, first_issuance)
    publish_prospective_resolution(tmp_path, first_resolution, first_issuance)
    november_30_issuance = _completed_directional_issuance(tmp_path)
    publish_prospective_issuance(tmp_path, november_30_issuance)
    metadata: dict[str, object] = {
        "retrieved_at_utc": "2026-12-02T12:50:00Z",
        "last_session": "2026-12-01",
        "last_completed_session": "2026-12-01",
        "completed_session_lag": 0,
    }
    market_sha256 = _write_completed_prospective_status_source(
        tmp_path,
        run_id="mvp-eod-20261202T125500Z",
        metadata=metadata,
    )

    resolution, status_plans, view = pipeline_module._plan_prospective_ledger(
        tmp_path,
        pd.DataFrame(),
        metadata,
        downloaded=True,
        artifact_time=datetime(2026, 12, 2, 12, 55, tzinfo=UTC),
        run_id="mvp-eod-20261202T125500Z",
        market_sha256=market_sha256,
        prospective_record=None,
    )

    assert resolution is None
    assert [
        cast_status["operational_status"]["code"]  # type: ignore[index]
        for cast_status in status_plans
    ] == ["MISSED_PRIMARY_SOURCE_VINTAGE", "MISSED_ISSUANCE"]
    assert [_prospective_target(item) for item in status_plans] == [
        "2026-11-30",
        "2026-12-01",
    ]
    assert not (tmp_path / "data/mvp/prospective/resolutions/2026-11-30.json").exists()
    assert view is not None
    scorecard = view["scorecard"]
    assert isinstance(scorecard, dict)
    sample = scorecard["sample"]
    accuracy = scorecard["directional_accuracy"]
    coverage = scorecard["coverage"]
    assert isinstance(sample, dict)
    assert isinstance(accuracy, dict)
    assert isinstance(coverage, dict)
    assert sample == {
        "scheduled_target_count": 3,
        "timely_issuance_count": 2,
        "missed_issuance_count": 0,
        "primary_resolution_count": 1,
        "resolved_abstention_count": 1,
        "missed_primary_source_vintage_count": 0,
        "pending_target_count": 1,
        "pending_targets": ["2026-11-30"],
    }
    assert accuracy["denominator"] == 0
    assert accuracy["wins"] == 0
    assert accuracy["losses"] == 0
    assert accuracy["observed_accuracy_pct"] is None
    assert coverage["operational_coverage_pct"] == pytest.approx(200.0 / 3.0)
    assert scorecard["operational_statuses"] == []

    published = [
        pipeline_module._publish_prospective_status(tmp_path, item) for item in status_plans
    ]
    before = {path: path.read_bytes() for path in published}
    _, second_plans, second_view = pipeline_module._plan_prospective_ledger(
        tmp_path,
        pd.DataFrame(),
        metadata,
        downloaded=True,
        artifact_time=datetime(2026, 12, 2, 12, 56, tzinfo=UTC),
        run_id="mvp-eod-20261202T125600Z",
        market_sha256="F" * 64,
        prospective_record=None,
    )
    assert second_plans == []
    assert {path: path.read_bytes() for path in published} == before
    assert second_view is not None
    second_scorecard = second_view["scorecard"]
    assert isinstance(second_scorecard, dict)
    second_sample = second_scorecard["sample"]
    assert isinstance(second_sample, dict)
    assert second_sample["missed_issuance_count"] == 1
    assert second_sample["missed_primary_source_vintage_count"] == 1
    assert second_sample["pending_target_count"] == 0


def _prospective_target(record: dict[str, object]) -> str:
    target = record["target_session"]
    assert isinstance(target, dict)
    return str(target["session_date"])


def _prospective_status_fixture(
    root: Path,
    *,
    code: str,
    target: date,
    issuance: dict[str, object] | None,
    run_id: str = "mvp-eod-20261202T125500Z",
) -> tuple[dict[str, object], dict[str, object]]:
    metadata: dict[str, object] = {
        "retrieved_at_utc": "2026-12-02T12:50:00Z",
        "last_session": "2026-12-01",
        "last_completed_session": "2026-12-01",
        "completed_session_lag": 0,
    }
    market_sha256 = _write_completed_prospective_status_source(
        root,
        run_id=run_id,
        metadata=metadata,
    )
    session = xnys_sessions(target, target)[0]
    status = pipeline_module._build_prospective_status(
        session,
        code=code,
        recorded_at=datetime(2026, 12, 2, 12, 55, tzinfo=UTC),
        run_id=run_id,
        market_sha256=market_sha256,
        metadata=metadata,
        issuance=issuance,
    )
    return status, metadata


def test_refresh_publishes_daily_misses_only_after_source_completion(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    first_issuance, first_resolution = _completed_abstention_resolution(tmp_path)
    publish_prospective_issuance(tmp_path, first_issuance)
    publish_prospective_resolution(tmp_path, first_resolution, first_issuance)
    publish_prospective_issuance(tmp_path, _completed_directional_issuance(tmp_path))
    frame = weekly_xnys_market_frame(date(2026, 12, 1))
    stub_weekly_refresh(
        monkeypatch,
        frame,
        retrieved_at=datetime(2026, 12, 2, 12, 50, tzinfo=UTC),
    )
    delegated_download = pipeline_module.download_public_eod
    download_count = 0

    def counted_download(years: int = 3) -> tuple[pd.DataFrame, dict[str, object]]:
        nonlocal download_count
        download_count += 1
        return delegated_download(years=years)

    monkeypatch.setattr(pipeline_module, "download_public_eod", counted_download)
    monkeypatch.setattr(
        pipeline_module,
        "_plan_paper_study",
        lambda *_args, **_kwargs: ([], [], None),
    )
    monkeypatch.setattr(
        pipeline_module,
        "_plan_weekly_rotation_game",
        lambda *_args, **_kwargs: ([], [], None),
    )
    original_publish = pipeline_module._publish_prospective_status
    completed_sources: list[str] = []

    def checked_publish(root: Path, value: dict[str, object]) -> Path:
        source = value["source_binding"]
        assert isinstance(source, dict)
        source_id = str(source["snapshot_id"])
        snapshot_complete = root / "data/mvp/snapshots" / source_id / "complete.json"
        report_complete = root / "reports/mvp" / source_id / "complete.json"
        assert json.loads(snapshot_complete.read_text("utf-8"))["status"] == "COMPLETE"
        assert json.loads(report_complete.read_text("utf-8"))["status"] == "COMPLETE"
        completed_sources.append(source_id)
        return original_publish(root, value)

    monkeypatch.setattr(pipeline_module, "_publish_prospective_status", checked_publish)

    result = run_refresh(
        tmp_path,
        now=datetime(2026, 12, 2, 12, 55, tzinfo=UTC),
    )

    assert [path.name for path in result.prospective_status_paths] == [
        "2026-11-30.json",
        "2026-12-01.json",
    ]
    assert completed_sources == ["mvp-eod-20261202T125500Z"] * 2
    assert download_count == 1
    assert not (tmp_path / "data/mvp/prospective/resolutions/2026-11-30.json").exists()
    completion = json.loads((result.snapshot_directory / "complete.json").read_text("utf-8"))
    assert completion["prospective_status_ledger_bindings"] == [
        "data/mvp/prospective/statuses/2026-11-30.json",
        "data/mvp/prospective/statuses/2026-12-01.json",
    ]
    analysis = json.loads(result.analysis_path.read_text("utf-8"))
    scorecard = analysis["prospective_ledger"]["scorecard"]
    assert scorecard["sample"]["missed_issuance_count"] == 1
    assert scorecard["sample"]["missed_primary_source_vintage_count"] == 1
    assert scorecard["directional_accuracy"]["denominator"] == 0


def test_failed_daily_status_publication_leaves_source_analysis_retained_only(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    first_issuance, first_resolution = _completed_abstention_resolution(tmp_path)
    publish_prospective_issuance(tmp_path, first_issuance)
    publish_prospective_resolution(tmp_path, first_resolution, first_issuance)
    publish_prospective_issuance(tmp_path, _completed_directional_issuance(tmp_path))
    frame = weekly_xnys_market_frame(date(2026, 12, 1))
    stub_weekly_refresh(
        monkeypatch,
        frame,
        retrieved_at=datetime(2026, 12, 2, 12, 50, tzinfo=UTC),
    )
    monkeypatch.setattr(
        pipeline_module,
        "_plan_paper_study",
        lambda *_args, **_kwargs: ([], [], None),
    )
    monkeypatch.setattr(
        pipeline_module,
        "_plan_weekly_rotation_game",
        lambda *_args, **_kwargs: ([], [], None),
    )

    def refuse_publication(_root: Path, _value: dict[str, object]) -> Path:
        raise FileExistsError("simulated create-once refusal")

    monkeypatch.setattr(
        pipeline_module,
        "_publish_prospective_status",
        refuse_publication,
    )

    with pytest.raises(FileExistsError, match="simulated create-once refusal"):
        run_refresh(
            tmp_path,
            now=datetime(2026, 12, 2, 12, 55, tzinfo=UTC),
        )

    source_id = "mvp-eod-20261202T125500Z"
    snapshot = tmp_path / "data/mvp/snapshots" / source_id
    report = tmp_path / "reports/mvp" / source_id
    completion = json.loads((snapshot / "complete.json").read_text("utf-8"))
    assert completion["status"] == "COMPLETE"
    assert completion["prospective_status_planned_count"] == 2
    assert completion["prospective_statuses"] == []
    analysis = json.loads((snapshot / "analysis.json").read_text("utf-8"))
    scorecard = analysis["prospective_ledger"]["scorecard"]
    assert scorecard["sample"]["missed_issuance_count"] == 0
    assert scorecard["sample"]["missed_primary_source_vintage_count"] == 0
    assert scorecard["operational_statuses"] == []
    dashboard = (report / "dashboard.html").read_text("utf-8")
    assert "MISSED_ISSUANCE" not in dashboard
    assert "MISSED_PRIMARY_SOURCE_VINTAGE" not in dashboard
    latest_dashboard = (tmp_path / "reports/mvp/market-rotation-dashboard.html").read_text("utf-8")
    assert "MISSED_ISSUANCE" not in latest_dashboard
    assert "MISSED_PRIMARY_SOURCE_VINTAGE" not in latest_dashboard
    assert not (tmp_path / "data/mvp/prospective/statuses").exists()


def test_partial_daily_status_batch_failure_does_not_redownload_or_synthesize_bindings(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    first_issuance, first_resolution = _completed_abstention_resolution(tmp_path)
    publish_prospective_issuance(tmp_path, first_issuance)
    publish_prospective_resolution(tmp_path, first_resolution, first_issuance)
    publish_prospective_issuance(tmp_path, _completed_directional_issuance(tmp_path))
    frame = weekly_xnys_market_frame(date(2026, 12, 1))
    stub_weekly_refresh(
        monkeypatch,
        frame,
        retrieved_at=datetime(2026, 12, 2, 12, 50, tzinfo=UTC),
    )
    delegated_download = pipeline_module.download_public_eod
    download_count = 0

    def counted_download(years: int = 3) -> tuple[pd.DataFrame, dict[str, object]]:
        nonlocal download_count
        download_count += 1
        return delegated_download(years=years)

    monkeypatch.setattr(pipeline_module, "download_public_eod", counted_download)
    monkeypatch.setattr(
        pipeline_module,
        "_plan_paper_study",
        lambda *_args, **_kwargs: ([], [], None),
    )
    monkeypatch.setattr(
        pipeline_module,
        "_plan_weekly_rotation_game",
        lambda *_args, **_kwargs: ([], [], None),
    )
    original_publish = pipeline_module._publish_prospective_status
    publication_count = 0

    def fail_second(root: Path, value: dict[str, object]) -> Path:
        nonlocal publication_count
        publication_count += 1
        if publication_count == 2:
            raise FileExistsError("simulated second create-once refusal")
        return original_publish(root, value)

    monkeypatch.setattr(pipeline_module, "_publish_prospective_status", fail_second)

    with pytest.raises(FileExistsError, match="second create-once refusal"):
        run_refresh(
            tmp_path,
            now=datetime(2026, 12, 2, 12, 55, tzinfo=UTC),
        )

    assert download_count == 1
    status_directory = tmp_path / "data/mvp/prospective/statuses"
    assert [path.name for path in status_directory.glob("*.json")] == ["2026-11-30.json"]
    source_id = "mvp-eod-20261202T125500Z"
    snapshot = tmp_path / "data/mvp/snapshots" / source_id
    completion = json.loads((snapshot / "complete.json").read_text("utf-8"))
    assert completion["prospective_status_planned_count"] == 2
    assert completion["prospective_status_ledger_bindings"] == []
    analysis = json.loads((snapshot / "analysis.json").read_text("utf-8"))
    scorecard = analysis["prospective_ledger"]["scorecard"]
    assert scorecard["operational_statuses"] == []


def test_resolution_publishes_only_after_completion_and_no_download_successor(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    first_issuance, first_resolution = _completed_abstention_resolution(tmp_path)
    publish_prospective_issuance(tmp_path, first_issuance)
    publish_prospective_resolution(tmp_path, first_resolution, first_issuance)
    directional = _completed_directional_issuance(tmp_path)
    publish_prospective_issuance(tmp_path, directional)
    frame = weekly_xnys_market_frame(date(2026, 11, 30))
    stub_weekly_refresh(
        monkeypatch,
        frame,
        retrieved_at=datetime(2026, 11, 30, 21, 5, tzinfo=UTC),
    )
    delegated_download = pipeline_module.download_public_eod
    download_count = 0

    def counted_download(years: int = 3) -> tuple[pd.DataFrame, dict[str, object]]:
        nonlocal download_count
        download_count += 1
        return delegated_download(years=years)

    monkeypatch.setattr(pipeline_module, "download_public_eod", counted_download)
    monkeypatch.setattr(
        pipeline_module,
        "_plan_paper_study",
        lambda *_args, **_kwargs: ([], [], None),
    )
    monkeypatch.setattr(
        pipeline_module,
        "_plan_weekly_rotation_game",
        lambda *_args, **_kwargs: ([], [], None),
    )
    original_publish = pipeline_module._publish_bound_prospective_resolution
    completed_sources: list[str] = []

    def checked_publish(
        root: Path,
        value: dict[str, object],
        issuance: dict[str, object],
        *,
        latest_completed_session: date,
    ) -> Path:
        source = value["source_binding"]
        assert isinstance(source, dict)
        source_id = str(source["snapshot_id"])
        snapshot = root / "data/mvp/snapshots" / source_id
        report = root / "reports/mvp" / source_id
        assert json.loads((snapshot / "complete.json").read_text("utf-8"))["status"] == ("COMPLETE")
        assert json.loads((report / "complete.json").read_text("utf-8"))["status"] == ("COMPLETE")
        assert (root / "reports/mvp/market-rotation-dashboard.html").is_file()
        source_analysis = json.loads((snapshot / "analysis.json").read_text("utf-8"))
        source_sample = source_analysis["prospective_ledger"]["scorecard"]["sample"]
        assert source_sample["primary_resolution_count"] == 1
        assert source_sample["pending_targets"] == ["2026-11-30"]
        completed_sources.append(source_id)
        return original_publish(
            root,
            value,
            issuance,
            latest_completed_session=latest_completed_session,
        )

    monkeypatch.setattr(
        pipeline_module,
        "_publish_bound_prospective_resolution",
        checked_publish,
    )

    result = run_refresh(
        tmp_path,
        now=datetime(2026, 11, 30, 21, 6, tzinfo=UTC),
    )

    source_id = "mvp-eod-20261130T210600Z"
    assert completed_sources == [source_id]
    assert download_count == 1
    assert result.prospective_resolution_path == (
        tmp_path / "data/mvp/prospective/resolutions/2026-11-30.json"
    )
    source_completion = json.loads(
        (tmp_path / "data/mvp/snapshots" / source_id / "complete.json").read_text("utf-8")
    )
    assert source_completion["prospective_resolution"] is None
    assert source_completion["prospective_resolution_ledger_bindings"] == [
        "data/mvp/prospective/resolutions/2026-11-27.json"
    ]
    assert source_completion["prospective_resolution_planned_count"] == 1
    final_analysis = json.loads(result.analysis_path.read_text("utf-8"))
    final_sample = final_analysis["prospective_ledger"]["scorecard"]["sample"]
    assert final_sample["primary_resolution_count"] == 2
    assert final_sample["pending_targets"] == []


def test_resolution_post_completion_failure_retains_actual_file_without_redownload(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    first_issuance, first_resolution = _completed_abstention_resolution(tmp_path)
    publish_prospective_issuance(tmp_path, first_issuance)
    publish_prospective_resolution(tmp_path, first_resolution, first_issuance)
    directional = _completed_directional_issuance(tmp_path)
    publish_prospective_issuance(tmp_path, directional)
    frame = weekly_xnys_market_frame(date(2026, 11, 30))
    stub_weekly_refresh(
        monkeypatch,
        frame,
        retrieved_at=datetime(2026, 11, 30, 21, 5, tzinfo=UTC),
    )
    delegated_download = pipeline_module.download_public_eod
    download_count = 0

    def counted_download(years: int = 3) -> tuple[pd.DataFrame, dict[str, object]]:
        nonlocal download_count
        download_count += 1
        return delegated_download(years=years)

    monkeypatch.setattr(pipeline_module, "download_public_eod", counted_download)
    monkeypatch.setattr(
        pipeline_module,
        "_plan_paper_study",
        lambda *_args, **_kwargs: ([], [], None),
    )
    monkeypatch.setattr(
        pipeline_module,
        "_plan_weekly_rotation_game",
        lambda *_args, **_kwargs: ([], [], None),
    )
    original_publish = pipeline_module._publish_bound_prospective_resolution

    def publish_then_fail(
        root: Path,
        value: dict[str, object],
        issuance: dict[str, object],
        *,
        latest_completed_session: date,
    ) -> Path:
        path = original_publish(
            root,
            value,
            issuance,
            latest_completed_session=latest_completed_session,
        )
        assert path.is_file()
        raise RuntimeError("simulated post-publication failure")

    monkeypatch.setattr(
        pipeline_module,
        "_publish_bound_prospective_resolution",
        publish_then_fail,
    )

    with pytest.raises(RuntimeError, match="post-publication failure"):
        run_refresh(
            tmp_path,
            now=datetime(2026, 11, 30, 21, 6, tzinfo=UTC),
        )

    assert download_count == 1
    assert (tmp_path / "data/mvp/prospective/resolutions/2026-11-30.json").is_file()
    source_id = "mvp-eod-20261130T210600Z"
    snapshot = tmp_path / "data/mvp/snapshots" / source_id
    completion = json.loads((snapshot / "complete.json").read_text("utf-8"))
    assert completion["prospective_resolution"] is None
    assert completion["prospective_resolution_ledger_bindings"] == [
        "data/mvp/prospective/resolutions/2026-11-27.json"
    ]
    assert completion["prospective_resolution_planned_count"] == 1
    source_analysis = json.loads((snapshot / "analysis.json").read_text("utf-8"))
    source_sample = source_analysis["prospective_ledger"]["scorecard"]["sample"]
    assert source_sample["primary_resolution_count"] == 1
    assert source_sample["pending_targets"] == ["2026-11-30"]


def test_status_publication_rejects_forged_or_orphaned_issuance_bindings(
    tmp_path: Path,
) -> None:
    issuance = _directional_issuance()
    orphan_root = tmp_path / "orphan"
    orphan_root.mkdir()
    orphan, _ = _prospective_status_fixture(
        orphan_root,
        code="MISSED_PRIMARY_SOURCE_VINTAGE",
        target=date(2026, 11, 30),
        issuance=issuance,
    )
    with pytest.raises(ValueError, match="lacks its retained issuance"):
        pipeline_module._publish_prospective_status(orphan_root, orphan)

    mismatch_root = tmp_path / "mismatch"
    mismatch_root.mkdir()
    issuance = _completed_directional_issuance(mismatch_root)
    publish_prospective_issuance(mismatch_root, issuance)
    mismatched, _ = _prospective_status_fixture(
        mismatch_root,
        code="MISSED_PRIMARY_SOURCE_VINTAGE",
        target=date(2026, 11, 30),
        issuance=issuance,
    )
    binding = mismatched["issuance_binding"]
    assert isinstance(binding, dict)
    binding["canonical_sha256"] = "A" * 64
    with pytest.raises(ValueError, match="binding does not match"):
        pipeline_module._publish_prospective_status(mismatch_root, mismatched)

    forged = deepcopy(mismatched)
    forged_status = forged["operational_status"]
    assert isinstance(forged_status, dict)
    forged_status["reason"] = "forged reason"
    with pytest.raises(ValueError, match="reason is invalid"):
        pipeline_module._publish_prospective_status(mismatch_root, forged)

    conflicting, _ = _prospective_status_fixture(
        mismatch_root,
        code="MISSED_ISSUANCE",
        target=date(2026, 11, 30),
        issuance=None,
        run_id="mvp-eod-20261202T125501Z",
    )
    with pytest.raises(ValueError, match="conflicts with a retained issuance"):
        pipeline_module._publish_prospective_status(mismatch_root, conflicting)


@pytest.mark.parametrize("failure", ["missing_report", "market_hash", "source_metadata"])
def test_status_publication_rejects_incomplete_or_mismatched_source(
    tmp_path: Path,
    failure: str,
) -> None:
    issuance = _completed_directional_issuance(tmp_path)
    publish_prospective_issuance(tmp_path, issuance)
    status, _ = _prospective_status_fixture(
        tmp_path,
        code="MISSED_PRIMARY_SOURCE_VINTAGE",
        target=date(2026, 11, 30),
        issuance=issuance,
    )
    source_id = "mvp-eod-20261202T125500Z"
    snapshot = tmp_path / "data/mvp/snapshots" / source_id
    report = tmp_path / "reports/mvp" / source_id
    if failure == "missing_report":
        (report / "complete.json").unlink()
        expected = "Unsafe governed file"
    elif failure == "market_hash":
        (snapshot / "market.csv").write_bytes(b"different market bytes\n")
        expected = "market hash does not match"
    else:
        source_path = snapshot / "source.json"
        source = json.loads(source_path.read_text("utf-8"))
        source["last_session"] = "2026-11-30"
        source_path.write_text(json.dumps(source) + "\n", encoding="utf-8")
        expected = "metadata does not match"
    with pytest.raises((ValueError, GovernedFileError), match=expected):
        pipeline_module._publish_prospective_status(tmp_path, status)


def test_scorecard_rejects_retained_status_that_conflicts_with_issuance(
    tmp_path: Path,
) -> None:
    issuance = _completed_directional_issuance(tmp_path)
    publish_prospective_issuance(tmp_path, issuance)
    status, metadata = _prospective_status_fixture(
        tmp_path,
        code="MISSED_ISSUANCE",
        target=date(2026, 11, 30),
        issuance=None,
    )
    status_path = tmp_path / "data/mvp/prospective/statuses/2026-11-30.json"
    status_path.parent.mkdir(parents=True)
    status_path.write_bytes(pipeline_module._prospective_status_bytes(status))

    with pytest.raises(ValueError, match="conflicts with a retained issuance"):
        pipeline_module._plan_prospective_ledger(
            tmp_path,
            pd.DataFrame(),
            metadata,
            downloaded=False,
            artifact_time=datetime(2026, 12, 2, 12, 55, tzinfo=UTC),
            run_id="mvp-eod-20261202T125500Z",
            market_sha256="A" * 64,
            prospective_record=None,
        )


def test_scorecard_rejects_resolution_and_status_source_lookahead(
    tmp_path: Path,
) -> None:
    resolution_root = tmp_path / "resolution"
    resolution_root.mkdir()
    issuance, resolution = _completed_abstention_resolution(resolution_root)
    publish_prospective_issuance(resolution_root, issuance)
    publish_prospective_resolution(resolution_root, resolution, issuance)
    historical_metadata: dict[str, object] = {
        "retrieved_at_utc": "2026-11-26T22:00:00Z",
        "last_session": "2026-11-25",
        "last_completed_session": "2026-11-25",
        "completed_session_lag": 0,
    }
    with pytest.raises(ValueError, match="resolution source is later"):
        pipeline_module._plan_prospective_ledger(
            resolution_root,
            pd.DataFrame(),
            historical_metadata,
            downloaded=False,
            artifact_time=datetime(2026, 11, 26, 22, 1, tzinfo=UTC),
            run_id="mvp-eod-20261126T220100Z",
            market_sha256="A" * 64,
            prospective_record=None,
        )

    status_root = tmp_path / "status"
    status_root.mkdir()
    retained = _completed_directional_issuance(status_root)
    publish_prospective_issuance(status_root, retained)
    status, _ = _prospective_status_fixture(
        status_root,
        code="MISSED_PRIMARY_SOURCE_VINTAGE",
        target=date(2026, 11, 30),
        issuance=retained,
    )
    pipeline_module._publish_prospective_status(status_root, status)
    cutoff_metadata = dict(historical_metadata)
    cutoff_metadata["last_session"] = "2026-11-30"
    cutoff_metadata["last_completed_session"] = "2026-11-30"
    with pytest.raises(ValueError, match="status source is later"):
        pipeline_module._plan_prospective_ledger(
            status_root,
            pd.DataFrame(),
            cutoff_metadata,
            downloaded=False,
            artifact_time=datetime(2026, 11, 30, 22, 1, tzinfo=UTC),
            run_id="mvp-eod-20261130T220100Z",
            market_sha256="A" * 64,
            prospective_record=None,
        )


def test_scorecard_rejects_issuance_source_lookahead(tmp_path: Path) -> None:
    issuance = _completed_directional_issuance(tmp_path)
    publish_prospective_issuance(tmp_path, issuance)
    metadata: dict[str, object] = {
        "retrieved_at_utc": "2026-11-26T22:00:00Z",
        "last_session": "2026-11-25",
        "last_completed_session": "2026-11-25",
        "completed_session_lag": 0,
    }

    with pytest.raises(ValueError, match="issuance source is later"):
        pipeline_module._plan_prospective_ledger(
            tmp_path,
            pd.DataFrame(),
            metadata,
            downloaded=False,
            artifact_time=datetime(2026, 11, 26, 22, 1, tzinfo=UTC),
            run_id="mvp-eod-20261126T220100Z",
            market_sha256="A" * 64,
            prospective_record=None,
        )


def test_scorecard_rejects_nonexistent_issuance_source(tmp_path: Path) -> None:
    publish_prospective_issuance(tmp_path, _directional_issuance())
    metadata: dict[str, object] = {
        "retrieved_at_utc": "2026-12-01T21:05:00Z",
        "last_session": "2026-12-01",
        "last_completed_session": "2026-12-01",
        "completed_session_lag": 0,
    }

    with pytest.raises(GovernedFileError, match="Unsafe governed file"):
        pipeline_module._plan_prospective_ledger(
            tmp_path,
            pd.DataFrame(),
            metadata,
            downloaded=False,
            artifact_time=datetime(2026, 12, 1, 21, 6, tzinfo=UTC),
            run_id="mvp-eod-20261201T210600Z",
            market_sha256="A" * 64,
            prospective_record=None,
        )


def test_scorecard_rejects_nonexistent_resolution_source(tmp_path: Path) -> None:
    issuance = _completed_directional_issuance(tmp_path)
    publish_prospective_issuance(tmp_path, issuance)
    resolution = build_prospective_resolution(
        issuance,
        _target_frame("2026-11-30"),
        resolved_at="2026-11-30T21:06:00Z",
        source_snapshot_id="mvp-eod-20261130T210500Z",
        source_snapshot_sha256="E" * 64,
        source_retrieved_at="2026-11-30T21:05:00Z",
        last_completed_session="2026-11-30",
        latest_bar_date="2026-11-30",
    )
    publish_prospective_resolution(tmp_path, resolution, issuance)
    metadata: dict[str, object] = {
        "retrieved_at_utc": "2026-11-30T21:05:00Z",
        "last_session": "2026-11-30",
        "last_completed_session": "2026-11-30",
        "completed_session_lag": 0,
    }

    with pytest.raises(GovernedFileError, match="Unsafe governed file"):
        pipeline_module._plan_prospective_ledger(
            tmp_path,
            pd.DataFrame(),
            metadata,
            downloaded=False,
            artifact_time=datetime(2026, 11, 30, 21, 6, tzinfo=UTC),
            run_id="mvp-eod-20261130T210600Z",
            market_sha256="A" * 64,
            prospective_record=None,
        )


def test_bound_publishers_refuse_fake_sources_before_create_once_write(
    tmp_path: Path,
) -> None:
    issuance_root = tmp_path / "issuance"
    issuance_root.mkdir()
    fake_issuance = _directional_issuance()
    with pytest.raises(GovernedFileError, match="Unsafe governed file"):
        pipeline_module._publish_bound_prospective_issuance(
            issuance_root,
            fake_issuance,
            latest_completed_session=date(2026, 11, 30),
        )
    assert not (issuance_root / "data/mvp/prospective/issuances/2026-11-30.json").exists()

    resolution_root = tmp_path / "resolution"
    resolution_root.mkdir()
    issuance = _completed_directional_issuance(resolution_root)
    publish_prospective_issuance(resolution_root, issuance)
    fake_resolution = build_prospective_resolution(
        issuance,
        _target_frame("2026-11-30"),
        resolved_at="2026-11-30T21:06:00Z",
        source_snapshot_id="mvp-eod-20261130T210500Z",
        source_snapshot_sha256="E" * 64,
        source_retrieved_at="2026-11-30T21:05:00Z",
        last_completed_session="2026-11-30",
        latest_bar_date="2026-11-30",
    )
    with pytest.raises(GovernedFileError, match="Unsafe governed file"):
        pipeline_module._publish_bound_prospective_resolution(
            resolution_root,
            fake_resolution,
            issuance,
            latest_completed_session=date(2026, 11, 30),
        )
    assert not (resolution_root / "data/mvp/prospective/resolutions/2026-11-30.json").exists()


def test_scorecard_rejects_issuance_that_does_not_replay_from_source_analysis(
    tmp_path: Path,
) -> None:
    retained = _completed_directional_issuance(tmp_path)
    source = retained["source_binding"]
    assert isinstance(source, dict)
    fabricated_input = deepcopy(_regular_multi_working_result())
    live = fabricated_input["live_hypotheses"]
    assert isinstance(live, list)
    xlk = next(item for item in live if item["symbol"] == "XLK")
    evidence = xlk["evidence"]
    assert isinstance(evidence, list)
    evidence[0]["interpretation"] = "fabricated but structurally valid interpretation"
    fabricated = build_prospective_issuance(
        fabricated_input,
        issued_at=str(retained["issued_at_utc"]),
        source_snapshot_id=str(source["snapshot_id"]),
        source_snapshot_sha256=str(source["snapshot_sha256"]),
        source_retrieved_at=str(source["retrieved_at_utc"]),
        last_completed_session=str(source["last_completed_session"]),
        latest_bar_date=str(source["latest_bar_date"]),
    )
    fabricated_artifact = fabricated["artifact_binding"]
    assert isinstance(fabricated_artifact, dict)
    fabricated_artifact["issuer_module_sha256"] = RETAINED_LEGACY_ISSUER_MODULE_SHA256
    publish_prospective_issuance(tmp_path, fabricated)
    metadata: dict[str, object] = {
        "retrieved_at_utc": "2026-12-01T21:05:00Z",
        "last_session": "2026-12-01",
        "last_completed_session": "2026-12-01",
        "completed_session_lag": 0,
    }

    with pytest.raises(ValueError, match="does not reproduce from its source analysis"):
        pipeline_module._plan_prospective_ledger(
            tmp_path,
            pd.DataFrame(),
            metadata,
            downloaded=False,
            artifact_time=datetime(2026, 12, 1, 21, 6, tzinfo=UTC),
            run_id="mvp-eod-20261201T210600Z",
            market_sha256="A" * 64,
            prospective_record=None,
        )


def test_actual_retained_daily_issuances_and_resolution_replay_read_only() -> None:
    root = Path(__file__).resolve().parents[1]
    issuance_by_target: dict[date, dict[str, object]] = {}
    for target in (date(2026, 11, 27), date(2026, 11, 30), date(2026, 12, 2)):
        path = root / "data/mvp/prospective/issuances" / f"{target.isoformat()}.json"
        issuance = json.loads(path.read_text(encoding="utf-8"))
        assert isinstance(issuance, dict)
        artifact = issuance["artifact_binding"]
        assert isinstance(artifact, dict)
        assert artifact["issuer_module_sha256"] == RETAINED_LEGACY_ISSUER_MODULE_SHA256
        pipeline_module._validate_prospective_issuance_bindings(
            root,
            issuance,
            latest_completed_session=date(2026, 12, 1),
        )
        issuance_by_target[target] = issuance

    resolution_path = root / "data/mvp/prospective/resolutions/2026-11-27.json"
    resolution = json.loads(resolution_path.read_text(encoding="utf-8"))
    assert isinstance(resolution, dict)
    pipeline_module._validate_prospective_resolution_bindings(
        root,
        resolution,
        issuance_by_target=issuance_by_target,
        latest_completed_session=date(2026, 12, 1),
    )


def test_scorecard_rejects_resolution_prices_not_present_in_bound_source(
    tmp_path: Path,
) -> None:
    issuance, legitimate = _completed_directional_resolution(tmp_path)
    source = legitimate["source_binding"]
    assert isinstance(source, dict)
    publish_prospective_issuance(tmp_path, issuance)
    fabricated = build_prospective_resolution(
        issuance,
        _target_frame("2026-11-30", xlk_close=180.0, spy_close=630.0),
        resolved_at=str(legitimate["resolved_at_utc"]),
        source_snapshot_id=str(source["snapshot_id"]),
        source_snapshot_sha256=str(source["snapshot_sha256"]),
        source_retrieved_at=str(source["retrieved_at_utc"]),
        last_completed_session=str(source["last_completed_session"]),
        latest_bar_date=str(source["latest_bar_date"]),
    )
    publish_prospective_resolution(tmp_path, fabricated, issuance)
    metadata: dict[str, object] = {
        "retrieved_at_utc": "2026-11-30T21:05:00Z",
        "last_session": "2026-11-30",
        "last_completed_session": "2026-11-30",
        "completed_session_lag": 0,
    }

    with pytest.raises(ValueError, match="does not reproduce from its source market"):
        pipeline_module._plan_prospective_ledger(
            tmp_path,
            pd.DataFrame(),
            metadata,
            downloaded=False,
            artifact_time=datetime(2026, 11, 30, 21, 7, tzinfo=UTC),
            run_id="mvp-eod-20261130T210700Z",
            market_sha256="A" * 64,
            prospective_record=None,
        )


def test_future_directional_resolution_replays_exactly_across_market_csv(
    tmp_path: Path,
) -> None:
    issuance = _completed_directional_issuance(tmp_path)
    publish_prospective_issuance(tmp_path, issuance)
    market = _target_frame(
        "2026-11-30",
        xlk_close=190.12345678901234,
        spy_close=645.9876543210987,
    )
    market_bytes = market.to_csv(
        index=False,
        date_format="%Y-%m-%d",
        float_format="%.17g",
        lineterminator="\n",
    ).encode("utf-8")
    metadata: dict[str, object] = {
        "retrieved_at_utc": "2026-11-30T21:05:00Z",
        "last_session": "2026-11-30",
        "last_completed_session": "2026-11-30",
        "completed_session_lag": 0,
    }
    market_sha256 = _write_completed_prospective_status_source(
        tmp_path,
        run_id="mvp-eod-20261130T210500Z",
        metadata=metadata,
        market_bytes=market_bytes,
    )
    resolution = build_prospective_resolution(
        issuance,
        market,
        resolved_at="2026-11-30T21:06:00Z",
        source_snapshot_id="mvp-eod-20261130T210500Z",
        source_snapshot_sha256=market_sha256,
        source_retrieved_at="2026-11-30T21:05:00Z",
        last_completed_session="2026-11-30",
        latest_bar_date="2026-11-30",
    )
    publish_prospective_resolution(tmp_path, resolution, issuance)

    resolution_plan, status_plans, view = pipeline_module._plan_prospective_ledger(
        tmp_path,
        pd.DataFrame(),
        metadata,
        downloaded=False,
        artifact_time=datetime(2026, 11, 30, 21, 7, tzinfo=UTC),
        run_id="mvp-eod-20261130T210700Z",
        market_sha256="A" * 64,
        prospective_record=None,
    )

    assert resolution_plan is None
    assert status_plans == []
    assert view is not None


def test_legacy_ten_digit_market_csv_remains_compatible_for_abstention(
    tmp_path: Path,
) -> None:
    issuance, _ = _abstention_resolution()
    issuance = _completed_source_issuance(tmp_path, issuance)
    publish_prospective_issuance(tmp_path, issuance)
    market = _target_frame(
        "2026-11-27",
        xlk_close=190.12345678901234,
        spy_close=645.9876543210987,
    )
    market_bytes = market.to_csv(
        index=False,
        date_format="%Y-%m-%d",
        float_format="%.10g",
        lineterminator="\n",
    ).encode("utf-8")
    metadata: dict[str, object] = {
        "retrieved_at_utc": "2026-11-27T18:05:00Z",
        "last_session": "2026-11-27",
        "last_completed_session": "2026-11-27",
        "completed_session_lag": 0,
    }
    market_sha256 = _write_completed_prospective_status_source(
        tmp_path,
        run_id="mvp-eod-20261127T180500Z",
        metadata=metadata,
        market_bytes=market_bytes,
        analysis={"next_day_hypotheses": _regular_multi_working_result()},
    )
    resolution = build_prospective_resolution(
        issuance,
        market,
        resolved_at="2026-11-27T18:06:00Z",
        source_snapshot_id="mvp-eod-20261127T180500Z",
        source_snapshot_sha256=market_sha256,
        source_retrieved_at="2026-11-27T18:05:00Z",
        last_completed_session="2026-11-27",
        latest_bar_date="2026-11-27",
    )
    publish_prospective_resolution(tmp_path, resolution, issuance)

    resolution_plan, status_plans, view = pipeline_module._plan_prospective_ledger(
        tmp_path,
        pd.DataFrame(),
        metadata,
        downloaded=False,
        artifact_time=datetime(2026, 11, 27, 18, 7, tzinfo=UTC),
        run_id="mvp-eod-20261127T180700Z",
        market_sha256="A" * 64,
        prospective_record=None,
    )

    assert resolution_plan is None
    assert status_plans == []
    assert view is not None


def test_all_daily_artifact_validators_reject_boolean_lag(
    tmp_path: Path,
) -> None:
    issuance_root = tmp_path / "issuance"
    issuance_root.mkdir()
    issuance = _completed_directional_issuance(issuance_root)
    issuance_source = issuance["source_binding"]
    assert isinstance(issuance_source, dict)
    issuance_source["completed_session_lag"] = False
    with pytest.raises(ProspectiveLedgerError, match="requires zero completed-session lag"):
        publish_prospective_issuance(issuance_root, issuance)

    resolution_root = tmp_path / "resolution"
    resolution_root.mkdir()
    resolution_issuance, resolution = _completed_directional_resolution(resolution_root)
    publish_prospective_issuance(resolution_root, resolution_issuance)
    resolution_source = resolution["source_binding"]
    assert isinstance(resolution_source, dict)
    resolution_source["completed_session_lag"] = False
    with pytest.raises(ProspectiveResolutionError, match="must have zero completed-session lag"):
        publish_prospective_resolution(resolution_root, resolution, resolution_issuance)

    status_root = tmp_path / "status"
    status_root.mkdir()
    status, _metadata = _prospective_status_fixture(
        status_root,
        code="MISSED_ISSUANCE",
        target=date(2026, 12, 1),
        issuance=None,
    )
    status_source = status["source_binding"]
    assert isinstance(status_source, dict)
    status_source["completed_session_lag"] = False
    with pytest.raises(ValueError, match="requires a complete zero-lag source"):
        pipeline_module._publish_prospective_status(status_root, status)


def test_downloaded_rerun_reuses_existing_current_target_issuance_byte_for_byte(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    frame = fresh_xnys_market_frame()

    def fake_download(years: int = 3) -> tuple[pd.DataFrame, dict[str, object]]:
        return frame.copy(), fresh_source_document()

    monkeypatch.setattr(pipeline_module, "download_public_eod", fake_download)
    monkeypatch.setattr(
        pipeline_module,
        "render_dashboard",
        lambda _analysis, metadata: _dashboard_for_run(
            str(metadata["run_id"]),
            "MRIE duplicate-safe dashboard",
        ),
    )
    first = run_refresh(tmp_path, now=ISSUE_TIME)
    assert first.prospective_path is not None
    before = first.prospective_path.read_bytes()

    second = run_refresh(tmp_path, now=ISSUE_TIME + timedelta(minutes=1))

    assert second.prospective_path == first.prospective_path
    assert second.prospective_path.read_bytes() == before
    assert list(first.prospective_path.parent.glob("2026-11-27.json")) == [first.prospective_path]
    completion = json.loads((second.snapshot_directory / "complete.json").read_text("utf-8"))
    assert completion["prospective_issuance"] is None
    assert completion["prospective_legacy_single_path_semantics"] == (
        "ALWAYS_NULL__LEDGER_BINDINGS_ARE_AUTHORITATIVE"
    )
    assert completion["prospective_issuance_ledger_bindings"] == [
        "data/mvp/prospective/issuances/2026-11-27.json"
    ]


def test_current_target_reuse_rejects_noncanonical_bytes_and_target_mismatch(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    frame = fresh_xnys_market_frame()

    def fake_download(years: int = 3) -> tuple[pd.DataFrame, dict[str, object]]:
        return frame.copy(), fresh_source_document()

    monkeypatch.setattr(pipeline_module, "download_public_eod", fake_download)
    monkeypatch.setattr(
        pipeline_module,
        "render_dashboard",
        lambda _analysis, metadata: _dashboard_for_run(
            str(metadata["run_id"]),
            "MRIE canonical-reuse dashboard",
        ),
    )
    first = run_refresh(tmp_path, now=ISSUE_TIME)
    assert first.prospective_path is not None
    retained = json.loads(first.prospective_path.read_text("utf-8"))
    first.prospective_path.write_text(
        json.dumps(retained, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="bytes are not canonical"):
        run_refresh(tmp_path, now=ISSUE_TIME + timedelta(minutes=1))

    mismatch_root = tmp_path / "target-mismatch"
    mismatch_root.mkdir()
    mismatch_path = mismatch_root / "data/mvp/prospective/issuances/2026-11-27.json"
    mismatch_path.parent.mkdir(parents=True)
    mismatch_path.write_bytes(canonical_prospective_issuance_bytes(_directional_issuance()))
    with pytest.raises(ValueError, match="filename does not match"):
        run_refresh(mismatch_root, now=ISSUE_TIME + timedelta(minutes=2))


def test_paper_planner_retains_gap_and_overlap_as_explicit_decisions(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    first_target = date(2026, 11, 30)
    current_target = date(2026, 12, 2)
    first = build_paper_issuance(_paper_source(first_target, suffix="first"))
    publish_paper_issuance(tmp_path, first)
    monkeypatch.setattr(
        pipeline_module,
        "_validate_paper_artifacts",
        lambda *_args, **_kwargs: None,
    )

    new_decisions, resolutions, view = pipeline_module._plan_paper_study(
        tmp_path,
        pd.DataFrame(),
        {
            "last_session": "2026-12-01",
            "last_completed_session": "2026-12-01",
            "completed_session_lag": 0,
            "retrieved_at_utc": "2026-12-01T21:01:00Z",
        },
        downloaded=False,
        resolved_at=datetime(2026, 12, 1, 21, 5, tzinfo=UTC),
        run_id="mvp-eod-20261201T210500Z",
        market_sha256="A" * 64,
        prospective_record=_paper_source(current_target, suffix="current"),
    )

    assert resolutions == []
    target_dates: list[object] = []
    statuses: list[object] = []
    for decision in new_decisions:
        target = decision["target_session"]
        campaign = decision["campaign"]
        assert isinstance(target, dict)
        assert isinstance(campaign, dict)
        target_dates.append(target["session_date"])
        statuses.append(campaign["status"])
    assert target_dates == ["2026-12-01", "2026-12-02"]
    assert statuses == ["OPERATIONAL_MISS", "OVERLAP_ABSTENTION"]
    assert view is not None
    scorecard = view["scorecard"]
    assert isinstance(scorecard, dict)
    sample = scorecard["sample"]
    promotion = scorecard["promotion"]
    assert isinstance(sample, dict)
    assert isinstance(promotion, dict)
    assert sample["operational_miss_count"] == 0
    assert sample["overlap_excluded_count"] == 0
    assert promotion["status"] == "PAPER_ONLY_NOT_REVIEW_ELIGIBLE"


def test_paper_replay_rejects_fabricated_prospective_content(tmp_path: Path) -> None:
    prospective = completed_eligible_paper_source(tmp_path)
    fake_source = _paper_source(date(2026, 11, 30), suffix="fabricated")
    fake_source["issuance_id"] = prospective["issuance_id"]
    paper = build_paper_issuance(fake_source)
    publish_paper_issuance(tmp_path, paper)

    with pytest.raises(ValueError, match="source hash does not match"):
        pipeline_module._readback_paper_artifacts(
            tmp_path,
            latest_completed_session=date(2026, 11, 27),
        )


def test_paper_resolution_replay_rejects_fabricated_prices(tmp_path: Path) -> None:
    prospective = completed_eligible_paper_source(tmp_path)
    paper = build_paper_issuance(prospective)
    publish_paper_issuance(tmp_path, paper)
    real_frame = weekly_xnys_market_frame(date(2026, 12, 4))
    source_hash = _write_completed_prospective_status_source(
        tmp_path,
        run_id="mvp-eod-20261204T211000Z",
        metadata={
            "retrieved_at_utc": "2026-12-04T21:10:00Z",
            "last_session": "2026-12-04",
            "last_completed_session": "2026-12-04",
            "completed_session_lag": 0,
        },
        market_bytes=real_frame.to_csv(
            index=False,
            date_format="%Y-%m-%d",
            float_format="%.17g",
            lineterminator="\n",
        ).encode("utf-8"),
    )
    fake_frame = real_frame.copy()
    campaign = paper["campaign"]
    assert isinstance(campaign, dict)
    selected = campaign["selected_candidate"]
    assert isinstance(selected, dict)
    mask = (fake_frame["date"] == date(2026, 11, 30)) & (fake_frame["symbol"] == selected["symbol"])
    fake_frame.loc[
        mask,
        ["adjusted_open", "adjusted_high", "adjusted_close"],
    ] *= 1.05
    resolution = build_paper_resolution(
        paper,
        fake_frame,
        resolved_at="2026-12-04T21:11:00Z",
        source_snapshot_id="mvp-eod-20261204T211000Z",
        source_snapshot_sha256=source_hash,
        source_retrieved_at="2026-12-04T21:10:00Z",
    )
    publish_paper_resolution(tmp_path, resolution, issuance=paper)

    with pytest.raises(ValueError, match="does not reproduce from its exact source market"):
        pipeline_module._readback_paper_artifacts(
            tmp_path,
            latest_completed_session=date(2026, 12, 4),
        )


def test_weekly_replay_rejects_fabricated_candidate_evidence(tmp_path: Path) -> None:
    valid = existing_weekly_issuance(tmp_path)
    source = valid["source_binding"]
    assert isinstance(source, dict)
    altered_rankings = deepcopy(weekly_rankings())
    altered_rankings[0]["rotation_score"] = 79.0
    fabricated = build_weekly_rotation_issuance(
        altered_rankings,
        issued_at=str(valid["issued_at_utc"]),
        source_snapshot_id=str(source["snapshot_id"]),
        source_snapshot_sha256=str(source["snapshot_sha256"]),
        source_retrieved_at=str(source["retrieved_at_utc"]),
        as_of_session=str(source["as_of_session"]),
        target_week_start="2026-11-30",
    )
    publish_weekly_rotation_issuance(tmp_path, fabricated)

    with pytest.raises(ValueError, match="candidate table differs from source rankings"):
        pipeline_module._readback_weekly_rotation_artifacts(
            tmp_path,
            latest_completed_session=date(2026, 11, 27),
        )


def test_weekly_resolution_replay_rejects_fabricated_prices(tmp_path: Path) -> None:
    issuance = existing_weekly_issuance(tmp_path)
    publish_weekly_rotation_issuance(tmp_path, issuance)
    real_frame = weekly_xnys_market_frame(date(2026, 12, 4))
    source_hash = _write_completed_prospective_status_source(
        tmp_path,
        run_id="mvp-eod-20261204T211000Z",
        metadata={
            "retrieved_at_utc": "2026-12-04T21:10:00Z",
            "last_session": "2026-12-04",
            "last_completed_session": "2026-12-04",
            "completed_session_lag": 0,
        },
        market_bytes=real_frame.to_csv(
            index=False,
            date_format="%Y-%m-%d",
            float_format="%.17g",
            lineterminator="\n",
        ).encode("utf-8"),
    )
    fake_frame = real_frame.copy()
    decision = issuance["decision"]
    assert isinstance(decision, dict)
    into_sector = decision["into_sector"]
    assert isinstance(into_sector, dict)
    mask = (fake_frame["date"] == date(2026, 11, 30)) & (
        fake_frame["symbol"] == into_sector["symbol"]
    )
    fake_frame.loc[mask, "adjusted_open"] *= 1.05
    resolution = build_weekly_rotation_resolution(
        issuance,
        fake_frame,
        resolved_at="2026-12-04T21:11:00Z",
        source_snapshot_id="mvp-eod-20261204T211000Z",
        source_snapshot_sha256=source_hash,
        source_retrieved_at="2026-12-04T21:10:00Z",
    )
    publish_weekly_rotation_resolution(tmp_path, resolution, issuance=issuance)

    with pytest.raises(ValueError, match="does not reproduce from its exact source market"):
        pipeline_module._readback_weekly_rotation_artifacts(
            tmp_path,
            latest_completed_session=date(2026, 12, 4),
        )


def test_cohort_sources_reject_future_cutoff_and_boolean_lag(tmp_path: Path) -> None:
    issuance = existing_weekly_issuance(tmp_path)
    publish_weekly_rotation_issuance(tmp_path, issuance)
    with pytest.raises(ValueError, match="later than the scorecard cutoff"):
        pipeline_module._readback_weekly_rotation_artifacts(
            tmp_path,
            latest_completed_session=date(2026, 11, 26),
        )

    bool_root = tmp_path / "bool-lag"
    bool_root.mkdir()
    market_bytes = b"date,symbol,adjusted_close,volume\n"
    source_hash = _write_completed_prospective_status_source(
        bool_root,
        run_id="mvp-eod-20261201T210000Z",
        metadata={
            "retrieved_at_utc": "2026-12-01T21:00:00Z",
            "last_session": "2026-12-01",
            "last_completed_session": "2026-12-01",
            "completed_session_lag": True,
        },
        market_bytes=market_bytes,
    )
    with pytest.raises(ValueError, match="integer zero"):
        pipeline_module._validate_cohort_source_snapshot(
            bool_root,
            {
                "snapshot_id": "mvp-eod-20261201T210000Z",
                "snapshot_sha256": source_hash,
                "retrieved_at_utc": "2026-12-01T21:00:00Z",
            },
            latest_completed_session=date(2026, 12, 1),
            artifact_label="cohort fixture",
        )


def test_partial_paper_publication_failure_retains_first_record(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    decisions = [
        build_paper_operational_miss(
            target,
            recorded_at="2026-12-03T21:05:00Z",
        )
        for target in (date(2026, 12, 1), date(2026, 12, 2))
    ]
    original_publish = pipeline_module.publish_paper_issuance
    calls = 0

    def fail_second(root: Path, value: dict[str, object]) -> Path:
        nonlocal calls
        calls += 1
        if calls == 2:
            raise FileExistsError("simulated second paper publication refusal")
        return original_publish(root, value)

    monkeypatch.setattr(pipeline_module, "publish_paper_issuance", fail_second)
    with pytest.raises(FileExistsError, match="second paper publication refusal"):
        pipeline_module._publish_paper_plans(
            tmp_path,
            decisions,
            [],
            latest_completed_session=date(2026, 12, 2),
        )
    assert (tmp_path / "data/mvp/paper/issuances/2026-12-01.json").is_file()
    assert not (tmp_path / "data/mvp/paper/issuances/2026-12-02.json").exists()


def test_paper_publication_is_post_completion_and_uses_one_download(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    frame = weekly_xnys_market_frame(date(2026, 11, 27))
    metadata = weekly_source_document(
        frame,
        retrieved_at=datetime(2026, 11, 27, 21, 5, tzinfo=UTC),
    )
    analysis = weekly_analysis_document(date(2026, 11, 27))
    analysis["next_day_hypotheses"] = eligible_next_day_result()
    download_count = 0

    def fake_download(years: int = 3) -> tuple[pd.DataFrame, dict[str, object]]:
        nonlocal download_count
        assert years == 3
        download_count += 1
        return frame.copy(), dict(metadata)

    monkeypatch.setattr(pipeline_module, "download_public_eod", fake_download)
    monkeypatch.setattr(pipeline_module, "analyze_market", lambda _frame: deepcopy(analysis))
    monkeypatch.setattr(
        pipeline_module,
        "render_dashboard",
        lambda _analysis, rendered_metadata: _dashboard_for_run(
            str(rendered_metadata["run_id"]),
            "MRIE paper post-completion dashboard",
        ),
    )
    monkeypatch.setattr(
        pipeline_module,
        "_plan_weekly_rotation_game",
        lambda *_args, **_kwargs: ([], [], None),
    )
    original_publish = pipeline_module.publish_paper_issuance
    completed_sources: list[str] = []

    def checked_publish(root: Path, value: dict[str, object]) -> Path:
        prospective_path = root / "data/mvp/prospective/issuances/2026-11-30.json"
        prospective = json.loads(prospective_path.read_text("utf-8"))
        source = prospective["source_binding"]
        assert isinstance(source, dict)
        source_id = str(source["snapshot_id"])
        snapshot = root / "data/mvp/snapshots" / source_id
        report = root / "reports/mvp" / source_id
        snapshot_completion = json.loads((snapshot / "complete.json").read_text("utf-8"))
        report_completion = json.loads((report / "complete.json").read_text("utf-8"))
        assert snapshot_completion["status"] == "COMPLETE"
        assert report_completion["status"] == "COMPLETE"
        assert (snapshot / "complete.json").read_bytes() == (report / "complete.json").read_bytes()
        assert "paper_live_test" not in json.loads((snapshot / "analysis.json").read_text("utf-8"))
        assert (root / "reports/mvp/market-rotation-dashboard.html").is_file()
        completed_sources.append(source_id)
        return original_publish(root, value)

    monkeypatch.setattr(pipeline_module, "publish_paper_issuance", checked_publish)
    result = run_refresh(
        tmp_path,
        now=datetime(2026, 11, 27, 21, 6, tzinfo=UTC),
    )

    assert download_count == 1
    assert len(result.paper_decision_paths) == 1
    assert result.paper_issuance_path == result.paper_decision_paths[0]
    assert completed_sources == ["mvp-eod-20261127T210600Z"]
    assert result.run_id == "mvp-eod-20261127T210601Z"
    successor_source = json.loads(result.source_path.read_text("utf-8"))
    assert successor_source["derived_from_snapshot_id"] == "mvp-eod-20261127T210600Z"
    assert successor_source["derivation"] == "POST_COMPLETION_LEDGER_DISPLAY_SUCCESSOR"
    source_completion = json.loads(
        (tmp_path / "data/mvp/snapshots/mvp-eod-20261127T210600Z/complete.json").read_text("utf-8")
    )
    assert source_completion["paper_decisions"] == []
    assert source_completion["paper_issuance_ledger_bindings"] == []
    assert source_completion["paper_planned_decision_count"] == 1
    assert source_completion["paper_publication_phase"] == "POST_COMPLETION_CREATE_ONCE"
    successor_analysis = json.loads(result.analysis_path.read_text("utf-8"))
    assert (
        successor_analysis["paper_live_test"]["scorecard"]["coverage"]["artifact_target_sessions"]
        == 1
    )
    assert [path.name for path in result.paper_decision_paths[0].parent.glob("*.json")] == [
        "2026-11-30.json"
    ]


def test_actual_live_cohort_ledgers_replay_read_only() -> None:
    root = Path(__file__).resolve().parents[1]
    paper_issuances = sorted((root / "data/mvp/paper/issuances").glob("*.json"))
    paper_resolutions = sorted((root / "data/mvp/paper/resolutions").glob("*.json"))
    weekly_issuances = sorted((root / "data/mvp/weekly-rotation/issuances").glob("*.json"))
    weekly_resolutions = sorted((root / "data/mvp/weekly-rotation/resolutions").glob("*.json"))
    paths = paper_issuances + paper_resolutions + weekly_issuances + weekly_resolutions
    before = {path: path.read_bytes() for path in paths}
    paper = pipeline_module._readback_paper_artifacts(
        root,
        latest_completed_session=date.max,
    )
    weekly = pipeline_module._readback_weekly_rotation_artifacts(
        root,
        latest_completed_session=date.max,
    )
    assert tuple(map(len, paper)) == (len(paper_issuances), len(paper_resolutions))
    assert tuple(map(len, weekly)) == (len(weekly_issuances), len(weekly_resolutions))
    assert {path: path.read_bytes() for path in paths} == before


def test_live_clock_follows_retrieval_and_earlier_injected_time_fails_closed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    frame = fresh_xnys_market_frame()
    actual_next_day_analysis = analysis_document_with_actual_next_day(frame)
    events: list[str] = []

    def fake_download(years: int = 3) -> tuple[pd.DataFrame, dict[str, object]]:
        events.append("download")
        return frame.copy(), fresh_source_document()

    def fake_clock() -> datetime:
        events.append("clock")
        return ISSUE_TIME

    def fake_analyze(_frame: pd.DataFrame) -> dict[str, object]:
        return actual_next_day_analysis

    monkeypatch.setattr(pipeline_module, "download_public_eod", fake_download)
    monkeypatch.setattr(pipeline_module, "_utc_now", fake_clock)
    monkeypatch.setattr(pipeline_module, "analyze_market", fake_analyze)
    monkeypatch.setattr(
        pipeline_module,
        "render_dashboard",
        lambda _analysis, metadata: _dashboard_for_run(
            str(metadata["run_id"]),
            "MRIE ordered-clock dashboard",
        ),
    )

    live_root = tmp_path / "live"
    live_root.mkdir()
    result = run_refresh(live_root, now=None)

    assert events == ["download", "clock", "clock", "clock"]
    assert result.prospective_path is not None
    issuance = json.loads(result.prospective_path.read_text("utf-8"))
    retrieved_at = datetime.fromisoformat(
        issuance["source_binding"]["retrieved_at_utc"].replace("Z", "+00:00")
    )
    issued_at = datetime.fromisoformat(issuance["issued_at_utc"].replace("Z", "+00:00"))
    assert retrieved_at == SOURCE_RETRIEVED_AT
    assert issued_at == ISSUE_TIME
    assert retrieved_at <= issued_at

    earlier_root = tmp_path / "earlier"
    earlier_root.mkdir()
    earlier_issue_time = datetime(2026, 11, 26, 15, 33, 30, tzinfo=UTC)
    with pytest.raises(
        ProspectiveLedgerError,
        match="source retrieval cannot follow issuance",
    ):
        run_refresh(earlier_root, now=earlier_issue_time)
    assert not (earlier_root / "data/mvp/prospective/issuances/2026-11-27.json").exists()


def test_downloaded_refresh_publishes_one_weekly_decision_and_injects_view(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    frame = weekly_xnys_market_frame(date(2026, 11, 27))
    stub_weekly_refresh(
        monkeypatch,
        frame,
        retrieved_at=datetime(2026, 11, 27, 18, 30, tzinfo=UTC),
    )
    original_publish = pipeline_module.publish_weekly_rotation_issuance
    completed_sources: list[str] = []

    def checked_publish(root: Path, value: dict[str, object]) -> Path:
        binding = value["source_binding"]
        assert isinstance(binding, dict)
        source_id = str(binding["snapshot_id"])
        snapshot_completion = root / "data" / "mvp" / "snapshots" / source_id / "complete.json"
        report_completion = root / "reports" / "mvp" / source_id / "complete.json"
        assert json.loads(snapshot_completion.read_text("utf-8"))["status"] == "COMPLETE"
        assert json.loads(report_completion.read_text("utf-8"))["status"] == "COMPLETE"
        completed_sources.append(source_id)
        return original_publish(root, value)

    monkeypatch.setattr(pipeline_module, "publish_weekly_rotation_issuance", checked_publish)

    result = run_refresh(
        tmp_path,
        now=datetime(2026, 11, 27, 18, 35, tzinfo=UTC),
    )

    assert len(result.weekly_rotation_decision_paths) == 1
    assert result.weekly_rotation_resolution_paths == ()
    decision_path = result.weekly_rotation_decision_paths[0]
    assert decision_path == (tmp_path / "data/mvp/weekly-rotation/issuances/2026-11-30.json")
    decision = json.loads(decision_path.read_text("utf-8"))
    assert decision["decision"]["status"] == "PAIR_ISSUED"
    assert decision["decision"]["from_sector"]["symbol"] == "XLK"
    assert decision["decision"]["into_sector"]["symbol"] == "XLV"
    source_id = decision["source_binding"]["snapshot_id"]
    assert completed_sources == [source_id]
    assert result.run_id != source_id

    analysis = json.loads(result.analysis_path.read_text("utf-8"))
    game = analysis["weekly_rotation_game"]
    assert game["current_decision"]["issuance_id"] == decision["issuance_id"]
    assert game["current_decision"]["outcome_status"] == "PENDING"

    snapshot_completion = json.loads(
        (result.snapshot_directory / "complete.json").read_text("utf-8")
    )
    report_completion = json.loads((result.report_directory / "complete.json").read_text("utf-8"))
    assert snapshot_completion["weekly_rotation_decisions"] == []
    assert snapshot_completion["weekly_rotation_resolutions"] == []
    assert snapshot_completion["weekly_rotation_planned_decision_count"] == 0
    source_completion = json.loads(
        (tmp_path / "data" / "mvp" / "snapshots" / source_id / "complete.json").read_text("utf-8")
    )
    assert source_completion["weekly_rotation_decisions"] == []
    assert source_completion["weekly_rotation_planned_decision_count"] == 1
    assert source_completion["weekly_rotation_publication_phase"] == ("POST_COMPLETION_CREATE_ONCE")
    assert report_completion == snapshot_completion


def test_holiday_monday_window_publishes_calendar_abstention_not_early_miss(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    target_week = date(2027, 1, 18)
    frame = weekly_xnys_market_frame(date(2027, 1, 15))
    stub_weekly_refresh(
        monkeypatch,
        frame,
        retrieved_at=datetime(2027, 1, 18, 23, 10, tzinfo=UTC),
    )
    monkeypatch.setattr(pipeline_module, "WEEKLY_ROTATION_FIRST_TARGET_WEEK", target_week)

    result = run_refresh(
        tmp_path,
        now=datetime(2027, 1, 18, 23, 15, tzinfo=UTC),
    )

    assert len(result.weekly_rotation_decision_paths) == 1
    decision = json.loads(result.weekly_rotation_decision_paths[0].read_text("utf-8"))
    assert decision["decision"]["status"] == "CALENDAR_ABSTENTION"
    assert decision["target_week"]["publication_deadline_utc"] == "2027-01-19T03:00:00Z"


def test_caller_provided_frames_neither_issue_nor_resolve_weekly_game(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    issuance_frame = weekly_xnys_market_frame(date(2026, 11, 27))
    issuance_root = tmp_path / "issuance-refusal"
    issuance_root.mkdir()
    stub_weekly_refresh(
        monkeypatch,
        issuance_frame,
        retrieved_at=datetime(2026, 11, 27, 18, 30, tzinfo=UTC),
    )

    issuance_result = run_refresh(
        issuance_root,
        frame=issuance_frame,
        source_metadata=weekly_source_document(
            issuance_frame,
            retrieved_at=datetime(2026, 11, 27, 18, 30, tzinfo=UTC),
        ),
        now=datetime(2026, 11, 27, 18, 35, tzinfo=UTC),
    )

    assert issuance_result.weekly_rotation_decision_paths == ()
    assert issuance_result.weekly_rotation_resolution_paths == ()
    issuance_analysis = json.loads(issuance_result.analysis_path.read_text("utf-8"))
    assert "weekly_rotation_game" not in issuance_analysis

    resolution_root = tmp_path / "resolution-refusal"
    resolution_root.mkdir()
    retained_path = publish_weekly_rotation_issuance(
        resolution_root,
        existing_weekly_issuance(resolution_root),
    )
    resolution_frame = weekly_xnys_market_frame(date(2026, 12, 4))
    stub_weekly_refresh(
        monkeypatch,
        resolution_frame,
        retrieved_at=datetime(2026, 12, 4, 21, 10, tzinfo=UTC),
    )

    resolution_result = run_refresh(
        resolution_root,
        frame=resolution_frame,
        source_metadata=weekly_source_document(
            resolution_frame,
            retrieved_at=datetime(2026, 12, 4, 21, 10, tzinfo=UTC),
        ),
        now=datetime(2026, 12, 4, 21, 11, tzinfo=UTC),
    )

    assert resolution_result.weekly_rotation_decision_paths == ()
    assert resolution_result.weekly_rotation_resolution_paths == ()
    assert retained_path.is_file()
    assert not (resolution_root / "data/mvp/weekly-rotation/resolutions").exists()
    completion = json.loads(
        (resolution_result.snapshot_directory / "complete.json").read_text("utf-8")
    )
    assert completion["weekly_rotation_decisions"] == []
    assert completion["weekly_rotation_resolutions"] == []

    late_root = tmp_path / "late-caller-refusal"
    late_root.mkdir()
    late_result = run_refresh(
        late_root,
        frame=resolution_frame,
        source_metadata=weekly_source_document(
            resolution_frame,
            retrieved_at=datetime(2026, 12, 4, 21, 10, tzinfo=UTC),
        ),
        now=datetime(2026, 12, 4, 21, 12, tzinfo=UTC),
    )

    assert late_result.weekly_rotation_decision_paths == ()
    assert late_result.weekly_rotation_resolution_paths == ()
    assert not (late_root / "data/mvp/weekly-rotation").exists()
    late_analysis = json.loads(late_result.analysis_path.read_text("utf-8"))
    assert "weekly_rotation_game" not in late_analysis


def test_downloaded_refresh_does_not_duplicate_existing_weekly_issuance(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    retained = existing_weekly_issuance(tmp_path)
    retained_path = publish_weekly_rotation_issuance(tmp_path, retained)
    before = retained_path.read_bytes()
    frame = weekly_xnys_market_frame(date(2026, 11, 27))
    stub_weekly_refresh(
        monkeypatch,
        frame,
        retrieved_at=datetime(2026, 11, 27, 18, 30, tzinfo=UTC),
    )

    result = run_refresh(
        tmp_path,
        now=datetime(2026, 11, 27, 18, 36, tzinfo=UTC),
    )

    assert result.weekly_rotation_decision_paths == ()
    assert result.weekly_rotation_resolution_paths == ()
    assert retained_path.read_bytes() == before
    assert list(retained_path.parent.glob("*.json")) == [retained_path]
    analysis = json.loads(result.analysis_path.read_text("utf-8"))
    assert (
        analysis["weekly_rotation_game"]["current_decision"]["issuance_id"]
        == (retained["issuance_id"])
    )


def test_downloaded_refresh_resolves_weekly_pair_after_fifth_close(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    issuance = existing_weekly_issuance(tmp_path)
    publish_weekly_rotation_issuance(tmp_path, issuance)
    frame = weekly_xnys_market_frame(date(2026, 12, 4))
    stub_weekly_refresh(
        monkeypatch,
        frame,
        retrieved_at=datetime(2026, 12, 4, 21, 10, tzinfo=UTC),
    )

    result = run_refresh(
        tmp_path,
        now=datetime(2026, 12, 4, 21, 11, tzinfo=UTC),
    )

    assert len(result.weekly_rotation_resolution_paths) == 1
    resolution_path = result.weekly_rotation_resolution_paths[0]
    assert resolution_path == (tmp_path / "data/mvp/weekly-rotation/resolutions/2026-11-30.json")
    resolution = json.loads(resolution_path.read_text("utf-8"))
    assert resolution["weekly_issuance_id"] == issuance["issuance_id"]
    assert resolution["target_week_binding"]["entry_session"] == "2026-11-30"
    assert resolution["target_week_binding"]["exit_session"] == "2026-12-04"
    assert resolution["rotation_score"]["total_points"] in {0, 1, 2, 3}

    analysis = json.loads(result.analysis_path.read_text("utf-8"))
    scorecard = analysis["weekly_rotation_game"]["scorecard"]
    assert scorecard["resolved_pair_count"] == 1
    completion = json.loads((result.snapshot_directory / "complete.json").read_text("utf-8"))
    assert completion["weekly_rotation_resolutions"] == []
    assert completion["weekly_rotation_planned_resolution_count"] == 0
    source_id = resolution["source_binding"]["snapshot_id"]
    source_completion = json.loads(
        (tmp_path / "data" / "mvp" / "snapshots" / source_id / "complete.json").read_text("utf-8")
    )
    assert source_completion["status"] == "COMPLETE"
    assert source_completion["weekly_rotation_planned_resolution_count"] == 1
