from __future__ import annotations

import json
from copy import deepcopy
from datetime import UTC, date, datetime
from pathlib import Path

import pandas as pd  # type: ignore[import-untyped]
import pytest

from mrie.mvp import weekly_rotation as weekly_rotation_module
from mrie.mvp.config import SECTOR_NAMES
from mrie.mvp.weekly_rotation import (
    WEEKLY_ROTATION_ISSUANCE_SCHEMA_VERSION,
    WEEKLY_ROTATION_RESOLUTION_SCHEMA_VERSION,
    WeeklyRotationError,
    build_weekly_rotation_issuance,
    build_weekly_rotation_operational_miss,
    build_weekly_rotation_resolution,
    build_weekly_rotation_view,
    canonical_weekly_rotation_issuance_bytes,
    canonical_weekly_rotation_resolution_bytes,
    load_weekly_rotation_ledger,
    next_week_start,
    publish_weekly_rotation_issuance,
    publish_weekly_rotation_resolution,
    rebuild_weekly_rotation_candidate_table,
    validate_weekly_rotation_issuance,
    validate_weekly_rotation_resolution,
    weekly_rotation_publication_deadline,
)

TARGET_WEEK = date(2026, 11, 30)
ISSUED_AT = datetime(2026, 11, 30, 2, 0, tzinfo=UTC)
SOURCE_RETRIEVED_AT = datetime(2026, 11, 27, 18, 30, tzinfo=UTC)


def _rankings() -> list[dict[str, object]]:
    rows = [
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
    output: list[dict[str, object]] = []
    for symbol, rank, score, state, rs5, acceleration, trend, volume, score_change in rows:
        output.append(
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
                "score_change_5": score_change,
            }
        )
    return output


def _issuance(rankings: list[dict[str, object]] | None = None) -> dict[str, object]:
    return build_weekly_rotation_issuance(
        rankings or _rankings(),
        issued_at=ISSUED_AT,
        source_snapshot_id="mvp-eod-20261130T020000Z",
        source_snapshot_sha256="A" * 64,
        source_retrieved_at=SOURCE_RETRIEVED_AT,
        as_of_session=date(2026, 11, 27),
        target_week_start=TARGET_WEEK,
    )


def _market_frame(
    *,
    into_exit: float = 104.0,
    from_exit: float = 98.0,
    spy_exit: float = 101.0,
    corroboration_exit: float = 102.0,
) -> pd.DataFrame:
    exits = {"XLV": into_exit, "XLK": from_exit, "SPY": spy_exit, "XLP": corroboration_exit}
    dates = pd.date_range("2026-11-30", "2026-12-04", freq="B")
    rows: list[dict[str, object]] = []
    for symbol, exit_close in exits.items():
        for index, timestamp in enumerate(dates):
            rows.append(
                {
                    "date": timestamp.date(),
                    "symbol": symbol,
                    "adjusted_open": 100.0,
                    "adjusted_close": exit_close if index == 4 else 100.0 + index * 0.1,
                }
            )
    return pd.DataFrame(rows)


def _resolution(
    issuance: dict[str, object] | None = None,
    frame: pd.DataFrame | None = None,
) -> dict[str, object]:
    selected = issuance or _issuance()
    return build_weekly_rotation_resolution(
        selected,
        _market_frame() if frame is None else frame,
        resolved_at="2026-12-04T21:11:00Z",
        source_snapshot_id="mvp-eod-20261204T211000Z",
        source_snapshot_sha256="B" * 64,
        source_retrieved_at="2026-12-04T21:10:00Z",
    )


def test_next_week_start_is_the_next_monday() -> None:
    assert next_week_start(date(2026, 11, 27)) == TARGET_WEEK
    assert next_week_start(date(2026, 11, 30)) == date(2026, 12, 7)


def test_issuance_selects_xlk_to_xlv_with_unscored_xlp_corroboration() -> None:
    issuance = _issuance()

    assert issuance["schema_version"] == WEEKLY_ROTATION_ISSUANCE_SCHEMA_VERSION
    assert issuance["resolution_status"] == "PENDING"
    target = issuance["target_week"]
    assert isinstance(target, dict)
    assert target["session_dates"] == [
        "2026-11-30",
        "2026-12-01",
        "2026-12-02",
        "2026-12-03",
        "2026-12-04",
    ]
    assert target["calendar_eligible"] is True
    decision = issuance["decision"]
    assert isinstance(decision, dict)
    assert decision["status"] == "PAIR_ISSUED"
    assert decision["from_sector"]["symbol"] == "XLK"
    assert decision["into_sector"]["symbol"] == "XLV"
    assert decision["corroboration"]["symbol"] == "XLP"
    assert decision["corroboration"]["role"] == "UNSCORED_CONTEXT_ONLY"
    trail = issuance["tie_break_trail"]
    assert isinstance(trail, dict)
    assert trail["from_order"][:2] == ["XLK", "XLE"]
    assert trail["into_order"][:2] == ["XLV", "XLC"]
    assert len(issuance["candidate_table"]) == 11  # type: ignore[arg-type]
    validate_weekly_rotation_issuance(issuance)
    assert canonical_weekly_rotation_issuance_bytes(issuance).endswith(b"\n")


def test_pair_selection_and_canonical_bytes_are_deterministic() -> None:
    first = _issuance()
    second = _issuance(list(reversed(_rankings())))

    assert first == second
    assert canonical_weekly_rotation_issuance_bytes(
        first
    ) == canonical_weekly_rotation_issuance_bytes(second)


def test_candidate_table_rebuild_helper_matches_frozen_issuance() -> None:
    issuance = _issuance()

    assert rebuild_weekly_rotation_candidate_table(_rankings()) == issuance["candidate_table"]


def test_empty_from_pool_is_an_evidence_abstention() -> None:
    rankings = _rankings()
    for row in rankings:
        assert isinstance(row["rank"], int)
        if row["rank"] >= 9:
            row["volume_confirmation"] = 0.1
    issuance = _issuance(rankings)

    decision = issuance["decision"]
    assert isinstance(decision, dict)
    assert decision["status"] == "EVIDENCE_ABSTENTION"
    assert issuance["resolution_status"] == "NOT_SCORABLE"


def test_nonstandard_holiday_week_is_a_calendar_abstention() -> None:
    issuance = build_weekly_rotation_issuance(
        _rankings(),
        issued_at="2026-12-21T02:00:00Z",
        source_snapshot_id="mvp-eod-20261221T020000Z",
        source_snapshot_sha256="C" * 64,
        source_retrieved_at="2026-12-18T21:10:00Z",
        as_of_session="2026-12-18",
        target_week_start="2026-12-21",
    )

    decision = issuance["decision"]
    target = issuance["target_week"]
    assert isinstance(decision, dict) and isinstance(target, dict)
    assert decision["status"] == "CALENDAR_ABSTENTION"
    assert target["calendar_eligible"] is False
    assert target["session_count"] < 5 or target["contains_early_close"] is True


def test_holiday_monday_deadline_uses_first_actual_xnys_session() -> None:
    assert weekly_rotation_publication_deadline("2027-01-18") == datetime(
        2027,
        1,
        19,
        3,
        0,
        tzinfo=UTC,
    )


def test_late_pair_refuses_and_operational_miss_is_retained() -> None:
    with pytest.raises(WeeklyRotationError, match="10 PM deadline"):
        build_weekly_rotation_issuance(
            _rankings(),
            issued_at="2026-11-30T03:00:01Z",
            source_snapshot_id="late",
            source_snapshot_sha256="D" * 64,
            source_retrieved_at=SOURCE_RETRIEVED_AT,
            as_of_session="2026-11-27",
            target_week_start=TARGET_WEEK,
        )

    miss = build_weekly_rotation_operational_miss(
        TARGET_WEEK,
        recorded_at="2026-11-30T03:00:01Z",
    )
    decision = miss["decision"]
    assert isinstance(decision, dict)
    assert decision["status"] == "OPERATIONAL_MISS"
    assert miss["candidate_table"] == []
    validate_weekly_rotation_issuance(miss)


def test_resolution_scores_three_rotation_legs_and_separate_trade_capture() -> None:
    issuance = _issuance()
    resolution = _resolution(issuance)

    assert resolution["schema_version"] == WEEKLY_ROTATION_RESOLUTION_SCHEMA_VERSION
    score = resolution["rotation_score"]
    trade = resolution["trade_capture_observation"]
    returns = resolution["returns"]
    assert isinstance(score, dict) and isinstance(trade, dict) and isinstance(returns, dict)
    assert score["total_points"] == 3
    assert score["primary_result"] == "CONFIRMED_ROTATION"
    assert [item["condition"] for item in score["point_results"]] == [
        "INTO_GT_SPY",
        "FROM_LT_SPY",
        "INTO_GT_FROM",
    ]
    assert trade["result"] == "TRADE_CAPTURE_WIN"
    assert trade["into_net_return_pct"] == pytest.approx(3.9)
    assert returns["corroboration"]["symbol"] == "XLP"
    validate_weekly_rotation_resolution(resolution, issuance=issuance)
    assert canonical_weekly_rotation_resolution_bytes(resolution, issuance=issuance).endswith(b"\n")


def test_strict_equality_fails_the_relevant_leg_and_yields_partial() -> None:
    resolution = _resolution(frame=_market_frame(into_exit=101.0, spy_exit=101.0))
    score = resolution["rotation_score"]
    assert isinstance(score, dict)
    assert score["total_points"] == 2
    assert score["primary_result"] == "PARTIAL_MIXED"
    points = score["point_results"]
    assert isinstance(points, list)
    assert points[0] == {"condition": "INTO_GT_SPY", "met": False, "points": 0}


def test_missing_weekly_bar_refuses_without_imputation() -> None:
    frame = _market_frame()
    frame = frame.loc[~((frame["symbol"] == "XLV") & (frame["date"] == date(2026, 12, 2)))]

    with pytest.raises(WeeklyRotationError, match="every target session exactly once"):
        _resolution(frame=frame)


def test_tampering_with_selected_pair_fails_closed() -> None:
    issuance = _issuance()
    tampered = deepcopy(issuance)
    decision = tampered["decision"]
    assert isinstance(decision, dict)
    into = decision["into_sector"]
    assert isinstance(into, dict)
    into["symbol"] = "XLC"

    with pytest.raises(WeeklyRotationError, match="pair selection"):
        validate_weekly_rotation_issuance(tampered)


def test_bool_false_is_not_a_valid_completed_session_lag() -> None:
    tampered = deepcopy(_issuance())
    source = tampered["source_binding"]
    assert isinstance(source, dict)
    source["completed_session_lag"] = False

    with pytest.raises(WeeklyRotationError, match="zero completed-session lag"):
        validate_weekly_rotation_issuance(tampered)


def test_resolution_publication_requires_exact_retained_issuance(tmp_path: Path) -> None:
    issuance = _issuance()
    resolution = _resolution(issuance)
    orphan_root = tmp_path / "orphan"
    orphan_root.mkdir()

    with pytest.raises(WeeklyRotationError, match="retained weekly issuance is required"):
        publish_weekly_rotation_resolution(
            orphan_root,
            resolution,
            issuance=issuance,
        )
    assert not (orphan_root / "data/mvp/weekly-rotation/resolutions").exists()

    mismatch_root = tmp_path / "mismatch"
    mismatch_root.mkdir()
    different_issuance = build_weekly_rotation_issuance(
        _rankings(),
        issued_at=ISSUED_AT,
        source_snapshot_id="mvp-eod-different-source",
        source_snapshot_sha256="F" * 64,
        source_retrieved_at=SOURCE_RETRIEVED_AT,
        as_of_session=date(2026, 11, 27),
        target_week_start=TARGET_WEEK,
    )
    publish_weekly_rotation_issuance(mismatch_root, different_issuance)

    with pytest.raises(WeeklyRotationError, match="does not match the retained weekly issuance"):
        publish_weekly_rotation_resolution(
            mismatch_root,
            resolution,
            issuance=issuance,
        )
    assert not (mismatch_root / "data/mvp/weekly-rotation/resolutions").exists()


def test_publish_load_and_view_use_only_retained_create_once_artifacts(tmp_path: Path) -> None:
    issuance = _issuance()
    resolution = _resolution(issuance)
    issuance_path = publish_weekly_rotation_issuance(tmp_path, issuance)
    resolution_path = publish_weekly_rotation_resolution(
        tmp_path,
        resolution,
        issuance=issuance,
    )

    assert issuance_path.name == "2026-11-30.json"
    assert resolution_path.name == "2026-11-30.json"
    with pytest.raises(FileExistsError):
        publish_weekly_rotation_issuance(tmp_path, issuance)

    issuances, resolutions = load_weekly_rotation_ledger(tmp_path)
    assert issuances == [issuance]
    assert resolutions == [resolution]
    view = build_weekly_rotation_view(issuances, resolutions)
    assert view["current_decision"]["outcome_status"] == "CONFIRMED_ROTATION"  # type: ignore[index]
    scorecard = view["scorecard"]
    assert isinstance(scorecard, dict)
    assert scorecard["resolved_pair_count"] == 1
    assert scorecard["confirmed_rotation_count"] == 1
    assert scorecard["full_confirmation_rate_pct"] == 100.0
    assert scorecard["mean_into_minus_from_pct"] == pytest.approx(6.0)
    assert scorecard["operational_coverage_pct"] == 100.0
    assert str(view["claim_boundary"]).startswith("Prospective shadow research only")


def test_loader_rejects_misnamed_issuance(tmp_path: Path) -> None:
    issuance = _issuance()
    directory = tmp_path / "data/mvp/weekly-rotation/issuances"
    directory.mkdir(parents=True)
    (directory / "2026-12-07.json").write_bytes(canonical_weekly_rotation_issuance_bytes(issuance))

    with pytest.raises(WeeklyRotationError, match="issuance filename"):
        load_weekly_rotation_ledger(tmp_path)


def test_loader_rejects_noncanonical_issuance_bytes(tmp_path: Path) -> None:
    issuance = _issuance()
    directory = tmp_path / "data/mvp/weekly-rotation/issuances"
    directory.mkdir(parents=True)
    pretty = json.dumps(issuance, indent=2, sort_keys=True).encode("utf-8") + b"\n"
    (directory / "2026-11-30.json").write_bytes(pretty)

    with pytest.raises(WeeklyRotationError, match="issuance bytes are not canonical"):
        load_weekly_rotation_ledger(tmp_path)


def test_loader_rejects_misnamed_resolution(tmp_path: Path) -> None:
    issuance = _issuance()
    resolution = _resolution(issuance)
    publish_weekly_rotation_issuance(tmp_path, issuance)
    directory = tmp_path / "data/mvp/weekly-rotation/resolutions"
    directory.mkdir(parents=True)
    (directory / "2026-12-07.json").write_bytes(
        canonical_weekly_rotation_resolution_bytes(resolution, issuance=issuance)
    )

    with pytest.raises(WeeklyRotationError, match="resolution filename"):
        load_weekly_rotation_ledger(tmp_path)


def test_loader_rejects_noncanonical_resolution_bytes(tmp_path: Path) -> None:
    issuance = _issuance()
    resolution = _resolution(issuance)
    publish_weekly_rotation_issuance(tmp_path, issuance)
    directory = tmp_path / "data/mvp/weekly-rotation/resolutions"
    directory.mkdir(parents=True)
    pretty = json.dumps(resolution, indent=2, sort_keys=True).encode("utf-8") + b"\n"
    (directory / "2026-11-30.json").write_bytes(pretty)

    with pytest.raises(WeeklyRotationError, match="resolution bytes are not canonical"):
        load_weekly_rotation_ledger(tmp_path)


@pytest.mark.parametrize(
    "substitution",
    ("rank_float", "vote_float", "positive_votes_float", "session_count_float", "bool_int"),
)
def test_loader_rejects_recomputed_issuance_id_type_substitutions(
    tmp_path: Path,
    substitution: str,
) -> None:
    tampered = deepcopy(_issuance())
    table = tampered["candidate_table"]
    target = tampered["target_week"]
    assert isinstance(table, list) and table and isinstance(table[0], dict)
    assert isinstance(target, dict)
    candidate = table[0]
    if substitution == "rank_float":
        evidence = candidate["evidence"]
        assert isinstance(evidence, dict)
        evidence["rank"] = float(evidence["rank"])
    elif substitution == "vote_float":
        votes = candidate["votes"]
        assert isinstance(votes, dict)
        votes["rank"] = float(votes["rank"])
    elif substitution == "positive_votes_float":
        candidate["positive_votes"] = float(candidate["positive_votes"])
    elif substitution == "session_count_float":
        target["session_count"] = float(target["session_count"])
    else:
        target["contains_early_close"] = 0
    tampered["issuance_id"] = weekly_rotation_module._issuance_id(tampered)
    directory = tmp_path / "data/mvp/weekly-rotation/issuances"
    directory.mkdir(parents=True)
    (directory / "2026-11-30.json").write_bytes(
        weekly_rotation_module._canonical_json_bytes(tampered)
    )

    with pytest.raises(WeeklyRotationError):
        load_weekly_rotation_ledger(tmp_path)


@pytest.mark.parametrize(
    "substitution",
    (
        "met_int",
        "points_float",
        "total_float",
        "maximum_float",
        "byte_count_float",
        "friction_int",
    ),
)
def test_loader_rejects_recomputed_resolution_id_type_substitutions(
    tmp_path: Path,
    substitution: str,
) -> None:
    issuance = _issuance()
    tampered = deepcopy(_resolution(issuance))
    score = tampered["rotation_score"]
    binding = tampered["target_week_binding"]
    trade = tampered["trade_capture_observation"]
    assert isinstance(score, dict) and isinstance(binding, dict) and isinstance(trade, dict)
    points = score["point_results"]
    assert isinstance(points, list) and points and isinstance(points[0], dict)
    if substitution == "met_int":
        points[0]["met"] = 1
    elif substitution == "points_float":
        points[0]["points"] = float(points[0]["points"])
    elif substitution == "total_float":
        score["total_points"] = float(score["total_points"])
    elif substitution == "maximum_float":
        score["maximum_points"] = float(score["maximum_points"])
    elif substitution == "byte_count_float":
        binding["issuance_canonical_byte_count"] = float(binding["issuance_canonical_byte_count"])
    else:
        trade["round_trip_friction_bps"] = 10
    tampered["resolution_id"] = weekly_rotation_module._resolution_id(tampered)
    publish_weekly_rotation_issuance(tmp_path, issuance)
    directory = tmp_path / "data/mvp/weekly-rotation/resolutions"
    directory.mkdir(parents=True)
    (directory / "2026-11-30.json").write_bytes(
        weekly_rotation_module._canonical_json_bytes(tampered)
    )

    with pytest.raises(WeeklyRotationError):
        load_weekly_rotation_ledger(tmp_path)


def test_loader_rejects_duplicate_weekly_issuance_and_resolution(tmp_path: Path) -> None:
    issuance = _issuance()
    resolution = _resolution(issuance)
    issuance_payload = canonical_weekly_rotation_issuance_bytes(issuance)
    publish_weekly_rotation_issuance(tmp_path, issuance)
    issuance_directory = tmp_path / "data/mvp/weekly-rotation/issuances"
    (issuance_directory / "duplicate.json").write_bytes(issuance_payload)
    with pytest.raises(WeeklyRotationError, match="duplicate ID or week"):
        load_weekly_rotation_ledger(tmp_path)

    resolution_root = tmp_path / "resolution-duplicate"
    resolution_root.mkdir()
    publish_weekly_rotation_issuance(resolution_root, issuance)
    resolution_payload = canonical_weekly_rotation_resolution_bytes(
        resolution,
        issuance=issuance,
    )
    resolution_directory = resolution_root / "data/mvp/weekly-rotation/resolutions"
    resolution_directory.mkdir(parents=True)
    (resolution_directory / "2026-11-30.json").write_bytes(resolution_payload)
    (resolution_directory / "duplicate.json").write_bytes(resolution_payload)
    with pytest.raises(WeeklyRotationError, match="duplicate resolution"):
        load_weekly_rotation_ledger(resolution_root)


def test_loader_rejects_orphan_weekly_resolution(tmp_path: Path) -> None:
    issuance = _issuance()
    resolution = _resolution(issuance)
    directory = tmp_path / "data/mvp/weekly-rotation/resolutions"
    directory.mkdir(parents=True)
    (directory / "2026-11-30.json").write_bytes(
        canonical_weekly_rotation_resolution_bytes(resolution, issuance=issuance)
    )

    with pytest.raises(WeeklyRotationError, match="orphaned"):
        load_weekly_rotation_ledger(tmp_path)


def test_loader_cross_binds_weekly_resolution_to_exact_issuance(tmp_path: Path) -> None:
    original = _issuance()
    later = build_weekly_rotation_issuance(
        _rankings(),
        issued_at="2026-12-07T02:00:00Z",
        source_snapshot_id="mvp-eod-20261207T020000Z",
        source_snapshot_sha256="C" * 64,
        source_retrieved_at="2026-12-04T21:30:00Z",
        as_of_session="2026-12-04",
        target_week_start="2026-12-07",
    )
    publish_weekly_rotation_issuance(tmp_path, original)
    publish_weekly_rotation_issuance(tmp_path, later)
    misbound = deepcopy(_resolution(original))
    misbound["weekly_issuance_id"] = later["issuance_id"]
    misbound["resolution_id"] = weekly_rotation_module._resolution_id(misbound)
    directory = tmp_path / "data/mvp/weekly-rotation/resolutions"
    directory.mkdir(parents=True)
    (directory / "2026-11-30.json").write_bytes(
        weekly_rotation_module._canonical_json_bytes(misbound)
    )

    with pytest.raises(WeeklyRotationError, match="does not bind the supplied issuance"):
        load_weekly_rotation_ledger(tmp_path)


def test_live_weekly_ledger_is_compatible_and_read_only() -> None:
    root = Path(__file__).resolve().parents[1]
    issuance_paths = sorted((root / "data/mvp/weekly-rotation/issuances").glob("*.json"))
    resolution_paths = sorted((root / "data/mvp/weekly-rotation/resolutions").glob("*.json"))
    paths = issuance_paths + resolution_paths
    before = {path: path.read_bytes() for path in paths}

    issuances, resolutions = load_weekly_rotation_ledger(root)

    assert issuance_paths
    assert len(issuances) == len(issuance_paths)
    assert len(resolutions) == len(resolution_paths)
    assert {path: path.read_bytes() for path in paths} == before


def test_view_reports_pending_pair_without_claiming_an_outcome() -> None:
    issuance = _issuance()
    view = build_weekly_rotation_view([issuance], [])

    current = view["current_decision"]
    scorecard = view["scorecard"]
    assert isinstance(current, dict) and isinstance(scorecard, dict)
    assert current["information_cutoff"] == "2026-11-27"
    assert current["reason"] == "FROZEN_V1_DETERMINISTIC_PAIR_SELECTION"
    assert current["outcome_status"] == "PENDING"
    assert current["points"] is None
    assert scorecard["unresolved_pair_count"] == 1
    assert scorecard["full_confirmation_rate_pct"] is None
