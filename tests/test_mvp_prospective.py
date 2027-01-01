from __future__ import annotations

import json
import re
from dataclasses import asdict
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path

import pandas as pd
import pytest

from mrie.mvp.config import SECTOR_NAMES, SECTORS
from mrie.mvp.next_day import NEXT_DAY_SCHEMA_VERSION, NextDayPolicy, build_next_day_hypotheses
from mrie.mvp.prospective import (
    ACCEPTED_ISSUER_MODULE_SHA256S,
    FROZEN_NEXT_DAY_POLICY_SHA256,
    PROSPECTIVE_SCHEMA_SHA256,
    PROSPECTIVE_STUDY_PROTOCOL_SHA256,
    RETAINED_LEGACY_ISSUER_MODULE_SHA256,
    ProspectiveLedgerError,
    build_prospective_issuance,
    canonical_prospective_issuance_bytes,
    prospective_issuance_path,
    publish_prospective_issuance,
    validate_prospective_issuance,
)
from tests.support import create_governed_root


def _confidence() -> dict[str, object]:
    return {
        "label": "UNVALIDATED",
        "retrospective_hit_rate_pct": 55.0,
        "raw_successes": 22,
        "raw_denominator": 40,
        "reason": "Retrospective evidence is descriptive only.",
        "holdout_status": "NOT_PROVIDED",
        "calibration_basis": "CLOSE_TO_CLOSE_FORECAST_LABEL_ONLY",
    }


def _next_day_result() -> dict[str, object]:
    live: list[dict[str, object]] = []
    for symbol in SECTORS:
        if symbol == "XLV":
            live.append(
                {
                    "symbol": symbol,
                    "sector": SECTOR_NAMES[symbol],
                    "status": "EXPLORATORY_EARLY_CLOSE",
                    "scenario": "BULLISH",
                    "signal_votes": 5,
                    "signal_vote_threshold": 4,
                    "reference_adjusted_close": 151.25,
                    "reference_relative_ratio_vs_spy": 0.2125,
                    "evidence": [
                        {
                            "factor": "rank",
                            "value": 2,
                            "vote": 1,
                            "interpretation": "top-three leadership vote",
                        },
                        {
                            "factor": "relative_strength_5",
                            "value": 2.0,
                            "vote": 1,
                            "interpretation": "positive trailing evidence",
                        },
                        {
                            "factor": "momentum_acceleration",
                            "value": 0.5,
                            "vote": 1,
                            "interpretation": "positive trailing evidence",
                        },
                        {
                            "factor": "trend",
                            "value": 1.0,
                            "vote": 1,
                            "interpretation": "positive trailing evidence",
                        },
                        {
                            "factor": "volume_confirmation",
                            "value": 0.2,
                            "vote": 1,
                            "interpretation": "positive trailing evidence",
                        },
                        {
                            "factor": "score_change_5",
                            "value": 0.0,
                            "vote": 0,
                            "interpretation": "no directional vote",
                        },
                    ],
                    "confidence": _confidence(),
                    "target_session_override": (
                        "Ordinary full-session calibration cannot promote an early-close target; "
                        "no early-close-specific validated cohort is available."
                    ),
                    "invalidation_conditions": [
                        "Invalid if the target close is not above the reference close."
                    ],
                }
            )
        else:
            live.append(
                {
                    "symbol": symbol,
                    "sector": SECTOR_NAMES[symbol],
                    "status": "NO_CLEAR_SETUP",
                    "scenario": "MIXED_OR_FLAT",
                    "reason": "The frozen directional evidence gate was not satisfied.",
                    "evidence": [],
                    "confidence": {
                        "label": "WEAK",
                        "raw_successes": 0,
                        "raw_denominator": 0,
                        "reason": "No directional evidence gate was satisfied.",
                        "holdout_status": "NOT_PROVIDED",
                        "calibration_basis": "NONE",
                    },
                }
            )
    return {
        "schema_version": NEXT_DAY_SCHEMA_VERSION,
        "policy": asdict(NextDayPolicy()),
        "as_of_date": "2026-11-25",
        "information_cutoff": "Official close of XNYS session 2026-11-25",
        "target_session": {
            "session_date": "2026-11-27",
            "open_utc": "2026-11-27T14:30:00+00:00",
            "close_utc": "2026-11-27T18:00:00+00:00",
            "is_early_close": True,
            "comparability_warning": (
                "Early-close session: reduced session hours may make full-session "
                "calibration less comparable."
            ),
            "calendar_version": "mrie.calendar.xnys.exchange_calendars.4.13.2.v1",
        },
        "headline": {
            "status": "NO_CLEAR_SETUP",
            "scenario": "MIXED_OR_FLAT",
            "target_symbol": None,
            "target_sector": None,
            "confidence": {
                "label": "WEAK",
                "raw_successes": 0,
                "raw_denominator": 0,
                "reason": "No directional sector passed the deterministic evidence gate.",
                "holdout_status": "NOT_PROVIDED",
                "calibration_basis": "NONE",
            },
        },
        "live_hypotheses": live,
        # These are intentionally present only in the hashed input.  Issuance must not copy them.
        "historical_evaluation": {"status": "RETROSPECTIVE_ONLY"},
    }


def _actual_feature_frame() -> pd.DataFrame:
    dates = pd.bdate_range(end="2026-11-25", periods=45)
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


def _regular_multi_working_result() -> dict[str, object]:
    result = json.loads(json.dumps(_next_day_result()))
    result["as_of_date"] = "2026-11-27"
    result["information_cutoff"] = "Official close of XNYS session 2026-11-27"
    result["target_session"] = {
        "session_date": "2026-11-30",
        "open_utc": "2026-11-30T14:30:00+00:00",
        "close_utc": "2026-11-30T21:00:00+00:00",
        "is_early_close": False,
        "comparability_warning": None,
        "calendar_version": "mrie.calendar.xnys.exchange_calendars.4.13.2.v1",
    }
    xlv = next(item for item in result["live_hypotheses"] if item["symbol"] == "XLV")
    xlv["status"] = "WORKING_HYPOTHESIS"
    xlv.pop("target_session_override")
    xlk = next(item for item in result["live_hypotheses"] if item["symbol"] == "XLK")
    xlk.update(
        {
            "status": "WORKING_HYPOTHESIS",
            "scenario": "BEARISH",
            "signal_votes": -5,
            "signal_vote_threshold": 4,
            "reference_adjusted_close": 201.5,
            "reference_relative_ratio_vs_spy": 0.31,
            "evidence": [
                {
                    "factor": factor,
                    "value": 10 if factor == "rank" else -1.0 if vote == -1 else 0.0,
                    "vote": vote,
                    "interpretation": (
                        "bottom-three weakness vote"
                        if factor == "rank"
                        else "negative trailing evidence"
                        if vote == -1
                        else "no directional vote"
                    ),
                }
                for factor, vote in (
                    ("rank", -1),
                    ("relative_strength_5", -1),
                    ("momentum_acceleration", -1),
                    ("trend", -1),
                    ("volume_confirmation", -1),
                    ("score_change_5", 0),
                )
            ],
            "confidence": _confidence(),
            "invalidation_conditions": [
                "Invalid if the target close is not below the reference close."
            ],
        }
    )
    xlk.pop("reason")
    result["headline"] = {
        "status": "WORKING_HYPOTHESIS",
        "scenario": "BEARISH",
        "target_symbol": "XLK",
        "target_sector": "Technology",
        "confidence": _confidence(),
    }
    return result


def _issuance(**overrides: object) -> dict[str, object]:
    arguments: dict[str, object] = {
        "issued_at": "2026-11-26T15:40:00Z",
        "source_snapshot_id": "mvp-eod-20261126T001500Z",
        "source_snapshot_sha256": "A" * 64,
        "source_retrieved_at": "2026-11-25T21:05:00Z",
        "last_completed_session": "2026-11-25",
        "latest_bar_date": "2026-11-25",
    }
    arguments.update(overrides)
    return build_prospective_issuance(_next_day_result(), **arguments)  # type: ignore[arg-type]


def _keys(value: object) -> list[str]:
    if isinstance(value, dict):
        return [key for item in value.items() for key in (item[0], *_keys(item[1]))]
    if isinstance(value, list):
        return [key for item in value for key in _keys(item)]
    return []


def test_issuance_bytes_are_deterministic_and_bind_all_frozen_identities() -> None:
    first = _issuance()
    second = _issuance(issued_at=datetime(2026, 11, 26, 15, 40, tzinfo=UTC))

    assert first == second
    assert canonical_prospective_issuance_bytes(first) == canonical_prospective_issuance_bytes(
        second
    )
    json.loads(canonical_prospective_issuance_bytes(first))
    assert first["policy_binding"]["canonical_sha256"] == FROZEN_NEXT_DAY_POLICY_SHA256
    assert first["artifact_binding"]["issuance_schema_sha256"] == PROSPECTIVE_SCHEMA_SHA256
    assert first["artifact_binding"]["study_protocol_sha256"] == (PROSPECTIVE_STUDY_PROTOCOL_SHA256)
    assert first["artifact_binding"]["input_snapshot_sha256"]
    assert first["artifact_binding"]["issuer_module_sha256"]
    assert first["artifact_binding"]["signal_module_sha256"]
    assert first["artifact_binding"]["config_module_sha256"]
    assert first["target_session"]["calendar_version"] == (
        "mrie.calendar.xnys.exchange_calendars.4.13.2.v1"
    )


def test_issuance_has_no_result_fields_and_retains_abstentions() -> None:
    record = _issuance()
    lowered_keys = [key.casefold() for key in _keys(record)]

    assert not any(
        fragment in key
        for key in lowered_keys
        for fragment in ("actual", "future", "outcome", "realized")
    )
    assert record["resolution_status"] == "PENDING"
    assert record["aggregate_validation_status"] == (
        "NO_AGGREGATE_CLAIM_BEFORE_DECLARED_CHECKPOINT"
    )
    assert len(record["hypotheses"]) == 1
    assert len(record["abstentions"]) == 10
    assert {item["symbol"] for item in record["hypotheses"] + record["abstentions"]} == set(SECTORS)
    protocol = record["study_protocol"]
    assert protocol["first_target_session"] == "2026-11-27"
    assert protocol["initial_review_after_consecutive_target_sessions"] == 63
    assert protocol["final_review_after_consecutive_target_sessions"] == 126
    assert protocol["counting_unit"] == (
        "ONE_CONSECUTIVE_TARGET_SESSION_HEADLINE_HYPOTHESIS_ABSTENTION_OR_OPERATIONAL_MISS"
    )
    assert protocol["tuning_status"] == "V1_FROZEN_NO_TUNING_THROUGH_FINAL_REVIEW"


def test_create_once_publication_refuses_collision_and_preserves_first_bytes(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    record = _issuance()
    expected = canonical_prospective_issuance_bytes(record)

    path = publish_prospective_issuance(root, record)
    assert path == prospective_issuance_path(root, record)
    assert path.read_bytes() == expected
    with pytest.raises(FileExistsError, match="already exists"):
        publish_prospective_issuance(root, record)
    assert path.read_bytes() == expected


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"issued_at": "2026-11-27T14:30:00Z"}, "strictly before"),
        ({"issued_at": "2026-11-27T15:00:00Z"}, "strictly before"),
        ({"issued_at": "2026-11-26T15:33:04Z"}, "frozen policy timestamp"),
        ({"latest_bar_date": "2026-11-24"}, "lag must be zero"),
        ({"last_completed_session": "2026-11-24"}, "last completed"),
        ({"source_retrieved_at": "2026-11-25T20:59:59Z"}, "official as-of close"),
        ({"source_retrieved_at": "2026-11-26T15:40:01Z"}, "follow issuance"),
    ],
)
def test_freshness_and_before_open_timing_fail_closed(
    overrides: dict[str, object], message: str
) -> None:
    with pytest.raises(ProspectiveLedgerError, match=message):
        _issuance(**overrides)


def test_policy_and_target_calendar_drift_are_rejected() -> None:
    changed_policy = _next_day_result()
    changed_policy["policy"] = {**changed_policy["policy"], "directional_vote_threshold": 3}
    with pytest.raises(ProspectiveLedgerError, match="frozen v1 policy"):
        build_prospective_issuance(
            changed_policy,
            issued_at="2026-11-26T15:40:00Z",
            source_snapshot_id="mvp-eod-20261126T001500Z",
            source_snapshot_sha256="A" * 64,
            source_retrieved_at="2026-11-25T21:05:00Z",
            last_completed_session="2026-11-25",
            latest_bar_date="2026-11-25",
        )

    wrong_calendar = _next_day_result()
    wrong_calendar["target_session"] = {
        **wrong_calendar["target_session"],
        "close_utc": "2026-11-27T21:00:00+00:00",
    }
    with pytest.raises(ProspectiveLedgerError, match="exact XNYS identity"):
        build_prospective_issuance(
            wrong_calendar,
            issued_at="2026-11-26T15:40:00Z",
            source_snapshot_id="mvp-eod-20261126T001500Z",
            source_snapshot_sha256="A" * 64,
            source_retrieved_at="2026-11-25T21:05:00Z",
            last_completed_session="2026-11-25",
            latest_bar_date="2026-11-25",
        )


def test_issuance_contains_no_execution_directive_language() -> None:
    record = _issuance()
    rendered = canonical_prospective_issuance_bytes(record).decode("utf-8")
    forbidden = re.compile(
        r"\b(?:trade|trades|traded|trading|order|orders|ordered|ordering)\b",
        re.IGNORECASE,
    )
    assert forbidden.search(rendered) is None

    tampered = _issuance()
    tampered["source_binding"]["snapshot_id"] = "daily-order-file"
    with pytest.raises(ProspectiveLedgerError, match="execution-directive language"):
        validate_prospective_issuance(tampered)


def test_actual_early_close_result_issues_exploratory_hypotheses() -> None:
    next_day = build_next_day_hypotheses(_actual_feature_frame())

    assert next_day["target_session"]["session_date"] == "2026-11-27"
    assert next_day["target_session"]["is_early_close"] is True
    assert "reduced session hours" in next_day["target_session"]["comparability_warning"]
    assert next_day["headline"]["status"] == "NO_CLEAR_SETUP"
    assert next_day["headline"]["scenario"] == "MIXED_OR_FLAT"
    assert any(item["status"] == "EXPLORATORY_EARLY_CLOSE" for item in next_day["live_hypotheses"])

    record = build_prospective_issuance(
        next_day,
        issued_at="2026-11-26T15:40:00Z",
        source_snapshot_id="mvp-eod-20261126T001500Z",
        source_snapshot_sha256="B" * 64,
        source_retrieved_at="2026-11-25T21:05:00Z",
        last_completed_session="2026-11-25",
        latest_bar_date="2026-11-25",
    )

    assert record["headline"]["status"] == "NO_CLEAR_SETUP"
    assert any(item["status"] == "EXPLORATORY_EARLY_CLOSE" for item in record["hypotheses"])
    assert record["target_session"]["review_bucket"] == "EARLY_CLOSE"
    assert all(isinstance(item["evidence"], list) for item in record["hypotheses"])
    canonical_prospective_issuance_bytes(record)


def test_status_scenario_and_headline_consistency_fail_closed() -> None:
    promoted = json.loads(json.dumps(_issuance()))
    promoted["hypotheses"][0]["status"] = "WORKING_HYPOTHESIS"
    with pytest.raises(ProspectiveLedgerError, match="early-close hypotheses"):
        validate_prospective_issuance(promoted)

    wrong_abstention = json.loads(json.dumps(_issuance()))
    wrong_abstention["abstentions"][0]["scenario"] = "NEUTRAL"
    with pytest.raises(ProspectiveLedgerError, match="inconsistent"):
        validate_prospective_issuance(wrong_abstention)

    wrong_headline = json.loads(json.dumps(_issuance()))
    wrong_headline["headline"].update(
        {
            "status": "WORKING_HYPOTHESIS",
            "scenario": "BULLISH",
            "target_symbol": "XLV",
            "target_sector": "Health Care",
        }
    )
    with pytest.raises(ProspectiveLedgerError, match="abstaining headline"):
        validate_prospective_issuance(wrong_headline)


def test_multiple_working_rows_bind_one_deterministic_headline() -> None:
    record = build_prospective_issuance(
        _regular_multi_working_result(),
        issued_at="2026-11-27T19:00:00Z",
        source_snapshot_id="mvp-eod-20261127T180500Z",
        source_snapshot_sha256="C" * 64,
        source_retrieved_at="2026-11-27T18:05:00Z",
        last_completed_session="2026-11-27",
        latest_bar_date="2026-11-27",
    )

    working = [item for item in record["hypotheses"] if item["status"] == "WORKING_HYPOTHESIS"]
    assert len(working) == 2
    assert record["headline"]["target_symbol"] == "XLK"
    assert [
        item["symbol"] for item in working if item["evaluation_role"] == "HEADLINE_PRIMARY"
    ] == ["XLK"]
    assert next(item for item in working if item["symbol"] == "XLV")["evaluation_role"] == (
        "SUPPORTING_UNSCORED"
    )
    canonical_prospective_issuance_bytes(record)


def test_identity_signal_and_confidence_tampering_fail_closed() -> None:
    mutations = (
        (lambda value: value["hypotheses"][0].update({"sector": "Healthcare"}), "sector identity"),
        (
            lambda value: value["hypotheses"][0]["evidence"].reverse(),
            "exact six factors in order",
        ),
        (
            lambda value: value["hypotheses"][0].update({"signal_votes": 5.0}),
            "must be integers",
        ),
        (
            lambda value: value["hypotheses"][0].update({"signal_votes": 4}),
            "does not sum",
        ),
        (
            lambda value: value["hypotheses"][0].update({"scenario": "BEARISH"}),
            "conflicts with signal votes",
        ),
        (
            lambda value: value["hypotheses"][0].update({"reference_adjusted_close": 0.0}),
            "finite and positive",
        ),
        (lambda value: value["hypotheses"][0].update({"confidence": {}}), "non-empty string"),
    )
    for mutate, message in mutations:
        tampered = json.loads(json.dumps(_issuance()))
        mutate(tampered)
        with pytest.raises(ProspectiveLedgerError, match=message):
            validate_prospective_issuance(tampered)

    wrong_headline_sector = build_prospective_issuance(
        _regular_multi_working_result(),
        issued_at="2026-11-27T19:00:00Z",
        source_snapshot_id="mvp-eod-20261127T180500Z",
        source_snapshot_sha256="C" * 64,
        source_retrieved_at="2026-11-27T18:05:00Z",
        last_completed_session="2026-11-27",
        latest_bar_date="2026-11-27",
    )
    wrong_headline_sector["headline"]["target_sector"] = "Information Technology"
    with pytest.raises(ProspectiveLedgerError, match="official sector name"):
        validate_prospective_issuance(wrong_headline_sector)


def test_hashed_protocol_freezes_scoring_coverage_and_source_vintage() -> None:
    record = _issuance()
    protocol = record["study_protocol"]

    assert protocol["primary_scoring"]["unit"] == "ONE_PREISSUED_TARGET_SESSION_HEADLINE_ONLY"
    assert protocol["primary_scoring"]["accuracy_denominator"] == (
        "RESOLVED_DIRECTIONAL_HEADLINES_ONLY"
    )
    assert "coverage" in protocol["abstention_rule"]
    assert "never scored" in protocol["exploratory_row_rule"]
    assert "headline abstention" in protocol["early_close_rule"]
    assert "Every consecutive XNYS session" in protocol["target_sequence_rule"]
    assert "without backfill" in protocol["missed_issuance_rule"]
    assert "Do not impute" in protocol["missing_data_rule"]
    assert "still counts" in protocol["missing_data_rule"]
    assert "completed-session lag equal to zero" in protocol["resolution_source_vintage_rule"]
    assert "never silently recomputes" in protocol["corrected_data_rule"]
    assert record["artifact_binding"]["study_protocol_sha256"] == (
        PROSPECTIVE_STUDY_PROTOCOL_SHA256
    )


def test_boolean_completed_session_lag_is_not_accepted_as_zero() -> None:
    record = json.loads(json.dumps(_issuance()))
    record["source_binding"]["completed_session_lag"] = False

    with pytest.raises(ProspectiveLedgerError, match="requires zero completed-session lag"):
        validate_prospective_issuance(record)


def test_issuer_hash_allowlist_accepts_exact_legacy_and_current_only() -> None:
    current_hash = (
        sha256((Path(__file__).parents[1] / "src/mrie/mvp/prospective.py").read_bytes())
        .hexdigest()
        .upper()
    )
    assert (
        frozenset({RETAINED_LEGACY_ISSUER_MODULE_SHA256, current_hash})
        == ACCEPTED_ISSUER_MODULE_SHA256S
    )

    current = _issuance()
    assert current["artifact_binding"]["issuer_module_sha256"] == current_hash

    legacy = json.loads(json.dumps(current))
    legacy["artifact_binding"]["issuer_module_sha256"] = RETAINED_LEGACY_ISSUER_MODULE_SHA256
    validate_prospective_issuance(legacy)

    unknown = json.loads(json.dumps(current))
    unknown["artifact_binding"]["issuer_module_sha256"] = "A" * 64
    with pytest.raises(ProspectiveLedgerError, match="does not match the running code"):
        validate_prospective_issuance(unknown)
