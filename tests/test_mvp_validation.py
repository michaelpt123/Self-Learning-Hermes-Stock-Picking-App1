from __future__ import annotations

import json
from dataclasses import replace

import pandas as pd
import pytest

from mrie.mvp.validation import (
    DEFAULT_VALIDATION_POLICY,
    BinaryHypothesisOutcome,
    FrozenHoldoutBoundary,
    ValidationPolicy,
    aggregate_binary_hypothesis_performance,
    assert_temporal_integrity,
    build_chronological_validation_plan,
    summarize_binary_hypotheses,
    wilson_score_interval,
)


def _mvp_dates(periods: int = 773) -> pd.DatetimeIndex:
    return pd.bdate_range("2024-01-02", periods=periods)


def test_default_plan_reserves_recent_holdout_and_builds_expanding_folds() -> None:
    plan = build_chronological_validation_plan(_mvp_dates())

    assert plan.policy == DEFAULT_VALIDATION_POLICY
    assert plan.session_count == 773
    assert plan.eligible_forecast_origins == 772
    assert len(plan.folds) == 6
    assert plan.folds[0].train.sample_size == 252
    assert [fold.validation.sample_size for fold in plan.folds] == [63, 63, 63, 63, 63, 77]
    assert [fold.train.sample_size for fold in plan.folds] == [252, 315, 378, 441, 504, 567]
    assert plan.holdout_boundary_purge.start_position == 645
    assert plan.holdout.window.start_position == 646
    assert plan.holdout.window.stop_position == 772
    assert plan.holdout.window.sample_size == 126
    assert plan.terminal_label_censor.start_position == 772
    assert plan.terminal_label_censor.stop_position == 773
    assert plan.holdout.status == "RESERVED_FINAL_EVALUATION"
    assert plan.holdout.purpose == "NO_TUNING_TERMINAL_EVALUATION"
    assert plan.holdout.tuning_allowed is False
    plan.assert_no_leakage()


def test_fold_boundaries_are_dated_disjoint_and_target_safe() -> None:
    dates = _mvp_dates()
    plan = build_chronological_validation_plan(dates)

    for fold in plan.folds:
        assert fold.train.end_date < fold.train_validation_purge.start_date
        assert fold.train_validation_purge.end_date < fold.validation.start_date
        assert fold.max_train_target_position < fold.validation.start_position
        assert fold.train.index_slice == slice(0, fold.train.stop_position)
    final_validation = plan.folds[-1].validation
    max_development_target = final_validation.stop_position - 1 + plan.policy.forecast_horizon
    assert max_development_target < plan.holdout.window.start_position
    assert plan.holdout_boundary_purge.end_date < plan.holdout.window.start_date
    assert plan.holdout.window.start_date == dates[646].date().isoformat()
    assert plan.holdout.window.end_date == dates[771].date().isoformat()


def test_plan_metadata_is_json_serializable_and_exposes_policy() -> None:
    plan = build_chronological_validation_plan(_mvp_dates())
    payload = plan.as_dict()

    assert payload["policy"]["version"] == "mrie.chronological_validation.v1"
    assert payload["folds"][0]["fold_id"] == "development_fold_01"
    assert payload["holdout"]["tuning_allowed"] is False
    assert payload["frozen_holdout_boundary"] is None
    json.dumps(payload, allow_nan=False)


def test_exact_frozen_holdout_boundary_matches_computed_forecast_origins() -> None:
    dates = _mvp_dates()
    rolling_plan = build_chronological_validation_plan(dates)
    boundary = FrozenHoldoutBoundary(
        start_date=rolling_plan.holdout.window.start_date,
        end_date=rolling_plan.holdout.window.end_date,
    )

    frozen_plan = build_chronological_validation_plan(
        dates,
        frozen_holdout_boundary=boundary,
    )

    assert frozen_plan.frozen_holdout_boundary == boundary
    assert frozen_plan.holdout.window.start_date == boundary.start_date
    assert frozen_plan.holdout.window.end_date == boundary.end_date
    assert frozen_plan.as_dict()["frozen_holdout_boundary"] == {
        "start_date": boundary.start_date,
        "end_date": boundary.end_date,
    }
    frozen_plan.assert_no_leakage()


def test_frozen_holdout_refuses_one_session_slide_from_growing_dataset() -> None:
    original_dates = _mvp_dates()
    original_plan = build_chronological_validation_plan(original_dates)
    boundary = FrozenHoldoutBoundary(
        start_date=original_plan.holdout.window.start_date,
        end_date=original_plan.holdout.window.end_date,
    )
    grown_dates = pd.bdate_range(original_dates[0], periods=len(original_dates) + 1)

    with pytest.raises(ValueError, match="frozen holdout boundary mismatch"):
        build_chronological_validation_plan(
            grown_dates,
            frozen_holdout_boundary=boundary,
        )


def test_custom_policy_remains_deterministic_and_uses_all_safe_development_rows() -> None:
    dates = pd.bdate_range("2025-01-02", periods=90)
    policy = ValidationPolicy(
        version="test.policy.v1",
        forecast_horizon=2,
        min_train_sessions=20,
        validation_sessions=8,
        holdout_sessions=20,
        min_development_folds=3,
    )
    first = build_chronological_validation_plan(dates, policy)
    second = build_chronological_validation_plan(dates, policy)

    assert first == second
    assert [fold.validation.sample_size for fold in first.folds] == [8, 8, 8, 8, 12]
    assert first.holdout_boundary_purge.sample_size == 2
    assert first.terminal_label_censor.sample_size == 2
    assert first.folds[-1].validation.stop_position == first.holdout_boundary_purge.start_position


@pytest.mark.parametrize(
    "dates, message",
    [
        (list(reversed(_mvp_dates())), "strictly increasing"),
        ([*list(_mvp_dates()), _mvp_dates()[-1]], "unique"),
        (_mvp_dates(500), "insufficient sessions"),
    ],
)
def test_plan_rejects_unsorted_duplicate_and_undersized_histories(
    dates: object,
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        build_chronological_validation_plan(dates)  # type: ignore[arg-type]


def test_integrity_assertion_detects_holdout_tuning_or_boundary_drift() -> None:
    plan = build_chronological_validation_plan(_mvp_dates())
    tuning_plan = replace(plan, holdout=replace(plan.holdout, tuning_allowed=True))
    shifted_window = replace(
        plan.holdout.window,
        start_position=plan.holdout.window.start_position - 1,
        sample_size=plan.holdout.window.sample_size + 1,
    )
    shifted_plan = replace(plan, holdout=replace(plan.holdout, window=shifted_window))

    with pytest.raises(ValueError, match="cannot permit tuning"):
        assert_temporal_integrity(tuning_plan)
    with pytest.raises(ValueError, match="immediately precede"):
        assert_temporal_integrity(shifted_plan)


def test_binary_performance_counts_abstentions_and_uses_eligible_base_rate() -> None:
    summary = aggregate_binary_hypothesis_performance(
        actual=[1, 1, 0, 0, 1, 0, 1, 0],
        predictions=[1, 0, 1, 0, None, None, 1, None],
    )

    assert summary.eligible_count == 8
    assert summary.issued_count == 5
    assert summary.abstained_count == 3
    assert summary.actual_positive_count == 4
    assert summary.predicted_positive_count == 3
    assert (summary.true_positive, summary.false_positive) == (2, 1)
    assert (summary.true_negative, summary.false_negative) == (1, 1)
    assert summary.accuracy == pytest.approx(3 / 5)
    assert summary.precision == pytest.approx(2 / 3)
    assert summary.coverage == pytest.approx(5 / 8)
    assert summary.base_rate == pytest.approx(1 / 2)
    assert summary.precision_lift == pytest.approx(4 / 3)
    assert summary.accuracy_interval is not None
    assert summary.accuracy_interval.low < summary.accuracy < summary.accuracy_interval.high
    assert summary.precision_interval is not None
    assert summary.precision_interval.low < summary.precision < summary.precision_interval.high
    json.dumps(summary.as_dict(), allow_nan=False)


def test_all_abstentions_leave_accuracy_and_precision_undefined() -> None:
    summary = aggregate_binary_hypothesis_performance(
        actual=[True, False, True, False],
        predictions=[None, None, None, None],
    )

    assert summary.coverage == 0.0
    assert summary.accuracy is None
    assert summary.precision is None
    assert summary.precision_lift is None
    assert summary.accuracy_interval is None
    assert summary.precision_interval is None
    assert summary.coverage_interval.low == 0.0
    assert summary.base_rate == 0.5


def test_record_and_parallel_sequence_aggregation_are_equivalent() -> None:
    records = [
        BinaryHypothesisOutcome(actual=True, prediction=True),
        BinaryHypothesisOutcome(actual=False, prediction=False),
        BinaryHypothesisOutcome(actual=True, prediction=None),
    ]

    from_records = summarize_binary_hypotheses(records)
    from_sequences = aggregate_binary_hypothesis_performance(
        actual=[True, False, True],
        predictions=[True, False, None],
    )
    assert from_records == from_sequences


def test_wilson_and_binary_inputs_fail_closed_on_invalid_values() -> None:
    assert wilson_score_interval(0, 0) is None
    interval = wilson_score_interval(5, 10)
    assert interval is not None
    assert interval.low < 0.5 < interval.high

    with pytest.raises(ValueError, match="equal lengths"):
        aggregate_binary_hypothesis_performance([True], [])
    with pytest.raises(ValueError, match="at least one"):
        aggregate_binary_hypothesis_performance([], [])
    with pytest.raises(ValueError, match=r"actual\[0\]"):
        aggregate_binary_hypothesis_performance([2], [True])
    with pytest.raises(ValueError, match=r"predictions\[0\]"):
        aggregate_binary_hypothesis_performance([True], [2])
    with pytest.raises(ValueError, match="0 <= successes <= trials"):
        wilson_score_interval(2, 1)
    with pytest.raises(ValueError, match="between zero and one"):
        wilson_score_interval(1, 1, confidence=1.0)
