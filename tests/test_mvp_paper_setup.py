from __future__ import annotations

import json
import sys
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from typing import cast

import pandas as pd  # type: ignore[import-untyped]
import pytest

from mrie.mvp import paper_setup as paper_setup_module
from mrie.mvp.config import BENCHMARK, SECTOR_NAMES
from mrie.mvp.paper_setup import (
    PAPER_POLICY,
    PAPER_POLICY_SHA256,
    PAPER_POLICY_VERSION,
    PaperSetupError,
    build_paper_issuance,
    build_paper_operational_miss,
    build_paper_resolution,
    build_paper_scorecard,
    canonical_paper_issuance_bytes,
    canonical_paper_resolution_bytes,
    load_paper_ledger,
    paper_issuance_path,
    paper_resolution_path,
    publish_paper_issuance,
    publish_paper_resolution,
    validate_paper_issuance,
    validate_paper_resolution,
)
from mrie.sources.calendar import XNYSSession, xnys_sessions
from tests.support import create_governed_root


def _evidence(
    *, rank: float, votes: tuple[int, ...] = (1, 1, 1, 1, 1, 1)
) -> list[dict[str, object]]:
    factors = (
        "rank",
        "relative_strength_5",
        "momentum_acceleration",
        "trend",
        "volume_confirmation",
        "score_change_5",
    )
    values = (rank, 2.0, 0.5, 1.0, 0.2, 3.0)
    return [
        {
            "factor": factor,
            "value": value,
            "vote": vote,
            "interpretation": "Frozen source evidence.",
        }
        for factor, value, vote in zip(factors, values, votes, strict=True)
    ]


def _hypothesis(
    symbol: str, *, rank: float, votes: tuple[int, ...] = (1, 1, 1, 1, 1, 1)
) -> dict[str, object]:
    return {
        "symbol": symbol,
        "sector": SECTOR_NAMES[symbol],
        "status": "WORKING_HYPOTHESIS",
        "scenario": "BULLISH",
        "signal_votes": sum(votes),
        "evidence": _evidence(rank=rank, votes=votes),
    }


def _target(session: XNYSSession) -> dict[str, object]:
    return {
        "session_date": session.session_date.isoformat(),
        "open_utc": session.open_time.isoformat(),
        "close_utc": session.close_time.isoformat(),
        "is_early_close": session.is_early_close,
    }


def _source(
    session: XNYSSession,
    *,
    hypotheses: list[dict[str, object]] | None = None,
    suffix: str = "base",
) -> dict[str, object]:
    issued = session.open_time - timedelta(hours=1)
    return {
        "issuance_id": f"prospective-{session.session_date}-{suffix}",
        "issued_at_utc": issued.isoformat().replace("+00:00", "Z"),
        "target_session": _target(session),
        "hypotheses": hypotheses if hypotheses is not None else [_hypothesis("XLV", rank=1.0)],
    }


def _regular_sessions(start: str, end: str) -> list[XNYSSession]:
    return [
        session
        for session in xnys_sessions(pd.Timestamp(start).date(), pd.Timestamp(end).date())
        if not session.is_early_close
    ]


def _calendar_sessions(start: date, end: date) -> tuple[XNYSSession, ...]:
    return xnys_sessions(start, end)


def _market_frame(
    issuance: dict[str, object],
    *,
    winning: bool = True,
) -> tuple[pd.DataFrame, tuple[XNYSSession, ...]]:
    campaign = issuance["campaign"]
    assert isinstance(campaign, dict)
    selected = campaign["selected_candidate"]
    assert isinstance(selected, dict)
    symbol = str(selected["symbol"])
    entry = pd.Timestamp(str(campaign["entry_session"])).date()
    window = _calendar_sessions(entry, entry + timedelta(days=21))[:5]
    sector_exit = 102.1 if winning else 99.1
    sector_high = 103.5 if winning else 101.0
    rows: list[dict[str, object]] = []
    for index, session in enumerate(window):
        rows.extend(
            [
                {
                    "date": session.session_date,
                    "symbol": symbol,
                    "adjusted_open": 100.0,
                    "adjusted_high": sector_high,
                    "adjusted_close": sector_exit if index == 4 else 100.0,
                },
                {
                    "date": session.session_date,
                    "symbol": BENCHMARK,
                    "adjusted_open": 100.0,
                    "adjusted_high": 101.0,
                    "adjusted_close": 100.5 if index == 4 else 100.0,
                },
            ]
        )
    return pd.DataFrame(rows), window


def _resolution(
    issuance: dict[str, object], *, winning: bool = True, suffix: str = "A"
) -> dict[str, object]:
    frame, window = _market_frame(issuance, winning=winning)
    retrieved = window[-1].close_time + timedelta(minutes=1)
    return build_paper_resolution(
        issuance,
        frame,
        resolved_at=retrieved + timedelta(minutes=1),
        source_snapshot_id=f"snapshot-{suffix}",
        source_snapshot_sha256=suffix[0].upper() * 64,
        source_retrieved_at=retrieved,
    )


def test_frozen_six_of_six_rule_selects_one_candidate_deterministically() -> None:
    target_session = _regular_sessions("2026-11-30", "2026-12-04")[0]
    source = _source(
        target_session,
        hypotheses=[_hypothesis("XLV", rank=2.0), _hypothesis("XLP", rank=1.0)],
    )

    record = build_paper_issuance(source)
    campaign = record["campaign"]
    assert isinstance(campaign, dict)
    selected = campaign["selected_candidate"]
    assert isinstance(selected, dict)

    assert PAPER_POLICY["version"] == PAPER_POLICY_VERSION
    assert len(PAPER_POLICY_SHA256) == 64
    assert campaign["status"] == "ELIGIBLE"
    assert [item["symbol"] for item in campaign["candidate_pool"]] == ["XLP", "XLV"]
    assert selected["symbol"] == "XLP"
    assert selected["positive_votes"] == 6
    assert campaign["holding_sessions"] == 5
    assert campaign["round_trip_friction_bps"] == 10.0
    assert record["claim_boundary"] == PAPER_POLICY["claim_boundary"]
    validate_paper_issuance(record)
    json.loads(canonical_paper_issuance_bytes(record))


def test_early_close_and_less_than_six_votes_abstain() -> None:
    pre_cohort = xnys_sessions(
        pd.Timestamp("2026-11-27").date(), pd.Timestamp("2026-11-27").date()
    )[0]
    with pytest.raises(PaperSetupError, match="frozen first target"):
        build_paper_issuance(_source(pre_cohort))

    early = xnys_sessions(pd.Timestamp("2026-12-24").date(), pd.Timestamp("2026-12-24").date())[0]
    assert early.is_early_close
    early_record = build_paper_issuance(_source(early))
    early_campaign = early_record["campaign"]
    assert isinstance(early_campaign, dict)
    assert early_campaign["status"] == "ABSTAIN"
    assert early_campaign["reason"] == "TARGET_IS_NOT_A_REGULAR_XNYS_SESSION"

    regular = _regular_sessions("2026-11-30", "2026-12-04")[0]
    five_votes = (1, 1, 1, 1, 1, 0)
    weak_record = build_paper_issuance(
        _source(regular, hypotheses=[_hypothesis("XLV", rank=1.0, votes=five_votes)])
    )
    weak_campaign = weak_record["campaign"]
    assert isinstance(weak_campaign, dict)
    assert weak_campaign["status"] == "ABSTAIN"
    assert weak_campaign["reason"] == "NO_EXACT_SIX_OF_SIX_POSITIVE_SECTOR"
    with pytest.raises(PaperSetupError, match="abstention"):
        build_paper_resolution(
            weak_record,
            pd.DataFrame(),
            resolved_at="2026-12-10T21:01:00Z",
            source_snapshot_id="not-used",
            source_snapshot_sha256="A" * 64,
            source_retrieved_at="2026-12-10T21:00:00Z",
        )


def test_resolution_uses_next_open_fifth_close_friction_and_relative_win() -> None:
    target_session = _regular_sessions("2026-11-30", "2026-12-04")[0]
    issuance = build_paper_issuance(_source(target_session))
    resolution = _resolution(issuance, winning=True)
    outcome = resolution["outcome"]
    assert isinstance(outcome, dict)

    assert outcome["gross_return_pct"] == pytest.approx(2.1)
    assert outcome["net_return_pct"] == pytest.approx(2.0)
    assert outcome["spy_return_pct"] == pytest.approx(0.5)
    assert outcome["relative_gross_vs_spy_pct"] == pytest.approx(1.6)
    assert outcome["primary_result"] == "WIN"
    assert outcome["sector_maximum_adjusted_high"] == pytest.approx(103.5)
    assert outcome["maximum_favorable_excursion_pct"] == pytest.approx(3.5)
    assert outcome["mfe_3pct_hit"] is True
    assert outcome["intraday_sequence_assumption"] == "NONE"
    validate_paper_resolution(resolution, issuance=issuance)
    json.loads(canonical_paper_resolution_bytes(resolution, issuance=issuance))

    losing = _resolution(issuance, winning=False, suffix="B")
    losing_outcome = losing["outcome"]
    assert isinstance(losing_outcome, dict)
    assert losing_outcome["net_return_pct"] == pytest.approx(-1.0)
    assert losing_outcome["primary_result"] == "LOSS"
    assert losing_outcome["mfe_3pct_hit"] is False


def test_create_once_issuance_and_resolution_paths_are_separate(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    target_session = _regular_sessions("2026-11-30", "2026-12-04")[0]
    issuance = build_paper_issuance(_source(target_session))
    resolution = _resolution(issuance)

    issued_path = publish_paper_issuance(root, issuance)
    resolved_path = publish_paper_resolution(root, resolution, issuance=issuance)
    reloaded_issuance = json.loads(issued_path.read_text("utf-8"))
    reloaded_resolution = json.loads(resolved_path.read_text("utf-8"))
    validate_paper_issuance(reloaded_issuance)
    validate_paper_resolution(reloaded_resolution, issuance=reloaded_issuance)
    loaded_issuances, loaded_resolutions = load_paper_ledger(root)
    assert loaded_issuances == [issuance]
    assert loaded_resolutions == [resolution]
    assert issued_path == paper_issuance_path(root, issuance)
    assert resolved_path == paper_resolution_path(root, resolution)
    assert "issuances" in issued_path.parts
    assert "resolutions" in resolved_path.parts
    with pytest.raises(FileExistsError, match="already exists"):
        publish_paper_issuance(root, issuance)
    with pytest.raises(FileExistsError, match="already exists"):
        publish_paper_resolution(root, resolution, issuance=issuance)


def test_live_paper_ledger_is_compatible_and_read_only() -> None:
    root = Path(__file__).resolve().parents[1]
    issuance_paths = sorted((root / "data/mvp/paper/issuances").glob("*.json"))
    resolution_paths = sorted((root / "data/mvp/paper/resolutions").glob("*.json"))
    paths = issuance_paths + resolution_paths
    before = {path: path.read_bytes() for path in paths}

    issuances, resolutions = load_paper_ledger(root)

    assert issuance_paths
    assert len(issuances) == len(issuance_paths)
    assert len(resolutions) == len(resolution_paths)
    assert {path: path.read_bytes() for path in paths} == before


def test_loader_rejects_misnamed_issuance(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    target_session = _regular_sessions("2026-11-30", "2026-12-04")[0]
    issuance = build_paper_issuance(_source(target_session))
    directory = root / "data/mvp/paper/issuances"
    directory.mkdir(parents=True)
    (directory / "2026-12-01.json").write_bytes(canonical_paper_issuance_bytes(issuance))

    with pytest.raises(PaperSetupError, match="issuance filename"):
        load_paper_ledger(root)


def test_loader_rejects_noncanonical_issuance_bytes(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    target_session = _regular_sessions("2026-11-30", "2026-12-04")[0]
    issuance = build_paper_issuance(_source(target_session))
    directory = root / "data/mvp/paper/issuances"
    directory.mkdir(parents=True)
    pretty = json.dumps(issuance, indent=2, sort_keys=True).encode("utf-8") + b"\n"
    (directory / "2026-11-30.json").write_bytes(pretty)

    with pytest.raises(PaperSetupError, match="issuance bytes are not canonical"):
        load_paper_ledger(root)


def test_loader_rejects_duplicate_issuance_target_or_identity(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    target_session = _regular_sessions("2026-11-30", "2026-12-04")[0]
    issuance = build_paper_issuance(_source(target_session))
    payload = canonical_paper_issuance_bytes(issuance)
    publish_paper_issuance(root, issuance)
    (root / "data/mvp/paper/issuances/duplicate.json").write_bytes(payload)

    with pytest.raises(PaperSetupError, match="duplicate target or identity"):
        load_paper_ledger(root)


def test_loader_rejects_misnamed_resolution(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    target_session = _regular_sessions("2026-11-30", "2026-12-04")[0]
    issuance = build_paper_issuance(_source(target_session))
    resolution = _resolution(issuance)
    publish_paper_issuance(root, issuance)
    directory = root / "data/mvp/paper/resolutions"
    directory.mkdir(parents=True)
    (directory / "2026-12-01.json").write_bytes(
        canonical_paper_resolution_bytes(resolution, issuance=issuance)
    )

    with pytest.raises(PaperSetupError, match="resolution filename"):
        load_paper_ledger(root)


def test_loader_rejects_noncanonical_resolution_bytes(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    target_session = _regular_sessions("2026-11-30", "2026-12-04")[0]
    issuance = build_paper_issuance(_source(target_session))
    resolution = _resolution(issuance)
    publish_paper_issuance(root, issuance)
    directory = root / "data/mvp/paper/resolutions"
    directory.mkdir(parents=True)
    pretty = json.dumps(resolution, indent=2, sort_keys=True).encode("utf-8") + b"\n"
    (directory / "2026-11-30.json").write_bytes(pretty)

    with pytest.raises(PaperSetupError, match="resolution bytes are not canonical"):
        load_paper_ledger(root)


def test_loader_rejects_orphan_and_duplicate_resolutions(tmp_path: Path) -> None:
    target_session = _regular_sessions("2026-11-30", "2026-12-04")[0]
    issuance = build_paper_issuance(_source(target_session))
    resolution = _resolution(issuance)
    payload = canonical_paper_resolution_bytes(resolution, issuance=issuance)

    orphan_root = create_governed_root(tmp_path / "orphan")
    orphan_directory = orphan_root / "data/mvp/paper/resolutions"
    orphan_directory.mkdir(parents=True)
    (orphan_directory / "2026-11-30.json").write_bytes(payload)
    with pytest.raises(PaperSetupError, match="orphaned"):
        load_paper_ledger(orphan_root)

    duplicate_root = create_governed_root(tmp_path / "duplicate")
    publish_paper_issuance(duplicate_root, issuance)
    resolution_directory = duplicate_root / "data/mvp/paper/resolutions"
    resolution_directory.mkdir(parents=True)
    (resolution_directory / "2026-11-30.json").write_bytes(payload)
    (resolution_directory / "duplicate.json").write_bytes(payload)
    with pytest.raises(PaperSetupError, match="duplicate resolution"):
        load_paper_ledger(duplicate_root)


def test_loader_cross_binds_resolution_to_exact_retained_issuance(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    sessions = _regular_sessions("2026-11-30", "2026-12-15")
    original = build_paper_issuance(_source(sessions[0], suffix="original"))
    later = build_paper_issuance(_source(sessions[6], suffix="later"))
    publish_paper_issuance(root, original)
    publish_paper_issuance(root, later)
    misbound = json.loads(json.dumps(_resolution(original)))
    misbound["paper_issuance_id"] = later["issuance_id"]
    misbound["resolution_id"] = paper_setup_module._resolution_id(misbound)
    directory = root / "data/mvp/paper/resolutions"
    directory.mkdir(parents=True)
    (directory / "2026-11-30.json").write_bytes(canonical_paper_resolution_bytes(misbound))

    with pytest.raises(PaperSetupError, match="binding differs from its issuance"):
        load_paper_ledger(root)


@pytest.mark.parametrize(
    "substitution",
    ("early_close_int", "positive_votes_float", "rank_int", "holding_float", "friction_int"),
)
def test_loader_rejects_recomputed_paper_issuance_id_type_substitutions(
    tmp_path: Path,
    substitution: str,
) -> None:
    root = create_governed_root(tmp_path / "project")
    target_session = _regular_sessions("2026-11-30", "2026-12-04")[0]
    tampered = build_paper_issuance(_source(target_session))
    target = tampered["target_session"]
    campaign = tampered["campaign"]
    assert isinstance(target, dict) and isinstance(campaign, dict)
    pool = campaign["candidate_pool"]
    assert isinstance(pool, list) and pool and isinstance(pool[0], dict)
    candidate = pool[0]
    if substitution == "early_close_int":
        target["is_early_close"] = 0
    elif substitution == "positive_votes_float":
        candidate["positive_votes"] = float(candidate["positive_votes"])
    elif substitution == "rank_int":
        evidence = candidate["evidence_values"]
        assert isinstance(evidence, dict)
        evidence["rank"] = int(evidence["rank"])
    elif substitution == "holding_float":
        campaign["holding_sessions"] = float(campaign["holding_sessions"])
    else:
        campaign["round_trip_friction_bps"] = 10
    tampered["issuance_id"] = paper_setup_module._issuance_id(tampered)
    directory = root / "data/mvp/paper/issuances"
    directory.mkdir(parents=True)
    (directory / "2026-11-30.json").write_bytes(paper_setup_module._canonical_json_bytes(tampered))

    with pytest.raises(PaperSetupError):
        load_paper_ledger(root)


@pytest.mark.parametrize(
    "substitution",
    ("holding_float", "friction_int", "mfe_int", "price_int"),
)
def test_loader_rejects_recomputed_paper_resolution_id_type_substitutions(
    tmp_path: Path,
    substitution: str,
) -> None:
    root = create_governed_root(tmp_path / "project")
    target_session = _regular_sessions("2026-11-30", "2026-12-04")[0]
    issuance = build_paper_issuance(_source(target_session))
    tampered = _resolution(issuance)
    binding = tampered["campaign_binding"]
    outcome = tampered["outcome"]
    assert isinstance(binding, dict) and isinstance(outcome, dict)
    if substitution == "holding_float":
        binding["holding_sessions"] = float(binding["holding_sessions"])
    elif substitution == "friction_int":
        outcome["round_trip_friction_bps"] = 10
    elif substitution == "mfe_int":
        outcome["mfe_3pct_hit"] = 1
    else:
        outcome["sector_entry_adjusted_open"] = int(outcome["sector_entry_adjusted_open"])
    tampered["resolution_id"] = paper_setup_module._resolution_id(tampered)
    publish_paper_issuance(root, issuance)
    directory = root / "data/mvp/paper/resolutions"
    directory.mkdir(parents=True)
    (directory / "2026-11-30.json").write_bytes(paper_setup_module._canonical_json_bytes(tampered))

    with pytest.raises(PaperSetupError):
        load_paper_ledger(root)


def test_scorecard_excludes_overlapping_campaigns_before_outcomes() -> None:
    sessions = _regular_sessions("2026-11-30", "2026-12-15")
    first = build_paper_issuance(_source(sessions[0], suffix="first"))
    unmarked_overlap = build_paper_issuance(_source(sessions[1], suffix="unmarked"))
    second = build_paper_issuance(
        _source(sessions[1], suffix="second"),
        prior_decisions=[first],
    )
    resolved = _resolution(first)

    with pytest.raises(PaperSetupError, match="OVERLAP_ABSTENTION"):
        build_paper_scorecard(
            [first, unmarked_overlap],
            [],
            current_refresh_target_session=sessions[1].session_date,
        )

    second_campaign = second["campaign"]
    assert isinstance(second_campaign, dict)
    assert second_campaign["status"] == "OVERLAP_ABSTENTION"
    assert second_campaign["reason"] == "PRIMARY_CAMPAIGN_ALREADY_OPEN"

    scorecard = build_paper_scorecard(
        [second, first],
        [resolved],
        current_refresh_target_session=sessions[1].session_date,
    )
    sample = scorecard["sample"]
    promotion = scorecard["promotion"]
    assert isinstance(sample, dict)
    assert isinstance(promotion, dict)

    assert sample["eligible_campaign_count"] == 1
    assert sample["primary_non_overlapping_count"] == 1
    assert sample["overlap_excluded_count"] == 1
    assert sample["pending_primary_count"] == 0
    assert sample["pending_eligible_count"] == 0
    assert sample["win_count"] == 1
    assert promotion["status"] == "PAPER_ONLY_NOT_REVIEW_ELIGIBLE"
    assert promotion["cash_authority"] is False


def test_operational_coverage_is_derived_only_from_retained_decisions() -> None:
    sessions = _regular_sessions("2026-11-30", "2026-12-10")
    weak_votes = (1, 1, 1, 1, 1, 0)
    first = build_paper_issuance(
        _source(
            sessions[0],
            hypotheses=[_hypothesis("XLV", rank=1.0, votes=weak_votes)],
            suffix="first",
        )
    )
    missed = build_paper_operational_miss(
        sessions[1].session_date,
        recorded_at=sessions[1].close_time + timedelta(minutes=1),
    )
    fourth = build_paper_issuance(
        _source(
            sessions[3],
            hypotheses=[_hypothesis("XLV", rank=1.0, votes=weak_votes)],
            suffix="fourth",
        )
    )

    scorecard = build_paper_scorecard(
        [fourth, missed, first],
        [],
        current_refresh_target_session=sessions[3].session_date,
    )
    coverage = scorecard["coverage"]
    sample = scorecard["sample"]
    promotion = scorecard["promotion"]
    assert isinstance(coverage, dict)
    assert isinstance(sample, dict)
    assert isinstance(promotion, dict)
    assert coverage == {
        "artifact_target_sessions": 3,
        "calendar_target_sessions_spanned": 4,
        "observed_target_sessions": 3,
        "expected_target_sessions": 4,
        "valid_timely_decision_records": 2,
        "operational_miss_count": 1,
        "unrecorded_target_gap_count": 1,
        "operational_coverage_pct": 50.0,
        "consecutive_observed_target_sessions": 2,
        "consecutive_retained_target_decisions": 2,
        "current_refresh_target_session": sessions[3].session_date.isoformat(),
        "current_refresh_target_retained": True,
        "source": "RETAINED_IMMUTABLE_DECISION_ARTIFACTS_ONLY",
    }
    assert sample["operational_miss_count"] == 1
    assert promotion["status"] == "PAPER_ONLY_NOT_REVIEW_ELIGIBLE"


def test_lifetime_coverage_cannot_erase_gaps_before_first_retained_decision() -> None:
    session = _regular_sessions("2026-12-02", "2026-12-02")[0]
    weak_votes = (1, 1, 1, 1, 1, 0)
    decision = build_paper_issuance(
        _source(
            session,
            hypotheses=[_hypothesis("XLV", rank=1.0, votes=weak_votes)],
            suffix="late-start",
        )
    )

    coverage = build_paper_scorecard(
        [decision],
        [],
        current_refresh_target_session=session.session_date,
    )["coverage"]
    assert isinstance(coverage, dict)
    assert coverage["artifact_target_sessions"] == 1
    assert coverage["calendar_target_sessions_spanned"] == 3
    assert coverage["unrecorded_target_gap_count"] == 2
    assert coverage["operational_coverage_pct"] == pytest.approx(100.0 / 3.0)
    assert coverage["consecutive_retained_target_decisions"] == 1

    with pytest.raises(TypeError, match="unexpected keyword argument"):
        build_paper_scorecard(  # type: ignore[call-arg]
            [decision],
            [],
            current_refresh_target_session=session.session_date,
            expected_target_sessions=1,
        )


def test_full_gate_requires_quality_coverage_and_no_pending_campaigns(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    synthetic_dates = [timestamp.date() for timestamp in pd.bdate_range("2026-11-30", periods=260)]
    sessions = tuple(
        XNYSSession(
            session_date=session_date,
            open_time=datetime.combine(session_date, time(14, 30), tzinfo=UTC),
            close_time=datetime.combine(session_date, time(21, 0), tzinfo=UTC),
            is_early_close=False,
        )
        for session_date in synthetic_dates
    )

    def synthetic_xnys_sessions(
        start: date,
        end: date,
        *,
        _calendar: object | None = None,
    ) -> tuple[XNYSSession, ...]:
        del _calendar
        return tuple(session for session in sessions if start <= session.session_date <= end)

    monkeypatch.setattr(paper_setup_module, "xnys_sessions", synthetic_xnys_sessions)
    monkeypatch.setattr(sys.modules[__name__], "_calendar_sessions", synthetic_xnys_sessions)
    issuances: list[dict[str, object]] = []
    resolutions: list[dict[str, object]] = []
    last_primary: dict[str, object] | None = None
    active_exit: date | None = None
    weak_votes = (1, 1, 1, 1, 1, 0)
    for decision_index, session in enumerate(sessions):
        can_open = not session.is_early_close and (
            active_exit is None or session.session_date > active_exit
        )
        if can_open:
            prior = [] if last_primary is None else [last_primary]
            issuance = build_paper_issuance(
                _source(session, suffix=str(decision_index)),
                prior_decisions=prior,
            )
            campaign = issuance["campaign"]
            assert isinstance(campaign, dict)
            active_exit = pd.Timestamp(str(campaign["exit_session"])).date()
            primary_index = len(resolutions)
            # Exactly 33/50 wins, distributed so compounded drawdown stays controlled.
            winning = primary_index % 3 != 2 and primary_index != 49
            last_primary = issuance
            resolutions.append(
                _resolution(
                    issuance,
                    winning=winning,
                    suffix="A" if primary_index % 2 == 0 else "B",
                )
            )
        else:
            issuance = build_paper_issuance(
                _source(
                    session,
                    hypotheses=[_hypothesis("XLV", rank=1.0, votes=weak_votes)],
                    suffix=str(decision_index),
                )
            )
        issuances.append(issuance)
        if len(resolutions) == 50:
            break

    latest_target = max(
        str(cast(dict[str, object], decision["target_session"])["session_date"])
        for decision in issuances
    )
    scorecard = build_paper_scorecard(
        issuances,
        resolutions,
        current_refresh_target_session=date.fromisoformat(latest_target),
    )
    sample = scorecard["sample"]
    metrics = scorecard["metrics"]
    promotion = scorecard["promotion"]
    assert isinstance(sample, dict)
    assert isinstance(metrics, dict)
    assert isinstance(promotion, dict)

    assert sample["resolved_primary_count"] == 50
    assert sample["win_count"] == 33
    assert sample["loss_count"] == 17
    assert metrics["observed_win_rate_pct"] == pytest.approx(66.0)
    assert metrics["wilson_95_lower_bound_pct"] > 50.0
    assert metrics["mean_net_return_pct"] > 0.0
    assert metrics["median_net_return_pct"] > 0.0
    assert metrics["profit_factor"] >= 1.25
    assert metrics["maximum_compounded_drawdown_pct"] <= 10.0
    assert metrics["worst_trade_pct"] >= -5.0
    coverage = scorecard["coverage"]
    assert isinstance(coverage, dict)
    assert coverage["source"] == "RETAINED_IMMUTABLE_DECISION_ARTIFACTS_ONLY"
    assert coverage["consecutive_retained_target_decisions"] >= 126
    assert coverage["unrecorded_target_gap_count"] == 0
    assert coverage["current_refresh_target_retained"] is True
    assert promotion["status"] == "REVIEW_ELIGIBLE_NOT_CASH_AUTHORITY"
    assert all(promotion["criteria"].values())
    assert promotion["cash_authority"] is False


def test_review_gate_refuses_interior_and_trailing_unrecorded_target_gaps(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    synthetic_dates = [timestamp.date() for timestamp in pd.bdate_range("2026-11-30", periods=140)]
    sessions = tuple(
        XNYSSession(
            session_date=session_date,
            open_time=datetime.combine(session_date, time(14, 30), tzinfo=UTC),
            close_time=datetime.combine(session_date, time(21, 0), tzinfo=UTC),
            is_early_close=False,
        )
        for session_date in synthetic_dates
    )

    def synthetic_xnys_sessions(
        start: date,
        end: date,
        *,
        _calendar: object | None = None,
    ) -> tuple[XNYSSession, ...]:
        del _calendar
        return tuple(session for session in sessions if start <= session.session_date <= end)

    monkeypatch.setattr(paper_setup_module, "xnys_sessions", synthetic_xnys_sessions)
    weak_votes = (1, 1, 1, 1, 1, 0)
    retained = [
        build_paper_issuance(
            _source(
                session,
                hypotheses=[_hypothesis("XLV", rank=1.0, votes=weak_votes)],
                suffix=str(index),
            )
        )
        for index, session in enumerate(sessions[:129])
        if index != 50
    ]

    scorecard = build_paper_scorecard(
        retained,
        [],
        current_refresh_target_session=sessions[129].session_date,
    )
    coverage = scorecard["coverage"]
    promotion = scorecard["promotion"]
    assert isinstance(coverage, dict)
    assert isinstance(promotion, dict)
    criteria = promotion["criteria"]
    assert isinstance(criteria, dict)
    assert coverage["unrecorded_target_gap_count"] == 2
    assert coverage["current_refresh_target_retained"] is False
    assert criteria["complete_retained_target_ledger"] is False
    assert criteria["current_refresh_target_retained"] is False
    assert promotion["status"] == "PAPER_ONLY_NOT_REVIEW_ELIGIBLE"


def test_tampering_with_policy_result_or_identity_fails_closed() -> None:
    target_session = _regular_sessions("2026-11-30", "2026-12-04")[0]
    issuance = build_paper_issuance(_source(target_session))
    resolution = _resolution(issuance)

    changed_issuance = json.loads(json.dumps(issuance))
    changed_issuance["campaign"]["round_trip_friction_bps"] = 0.0
    with pytest.raises(PaperSetupError, match="execution terms"):
        validate_paper_issuance(changed_issuance)

    changed_resolution = json.loads(json.dumps(resolution))
    changed_resolution["outcome"]["primary_result"] = "LOSS"
    with pytest.raises(PaperSetupError, match="win rule"):
        validate_paper_resolution(changed_resolution, issuance=issuance)

    changed_policy = json.loads(json.dumps(issuance))
    changed_policy["policy_binding"]["policy"]["review_gate"]["minimum_observed_win_rate_pct"] = (
        60.0
    )
    with pytest.raises(PaperSetupError, match="frozen v1"):
        validate_paper_issuance(changed_policy)
