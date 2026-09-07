"""Offline exact-decimal received-vintage comparison tests."""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal, localcontext
from fractions import Fraction
from typing import cast

import pytest
from pydantic import ValidationError

from mrie.revision import (
    CanonicalComparisonKey,
    ComparisonSide,
    ComparisonStatus,
    ComparisonWindow,
    ExactRatio,
    ExtensionRecord,
    InstrumentWindowStatusSummary,
    NotComparableReason,
    NumericAnnotation,
    NumericRevisionStats,
    NumericScope,
    RevisionComparisonError,
    RevisionComparisonRecord,
    RevisionComparisonResult,
    RevisionResultState,
    RevisionValue,
    SidePresence,
    SilverIdentityState,
    SnapshotLineage,
    StructuralChange,
    StructuralChangeKind,
    canonical_comparison_result_bytes,
    canonical_decimal_fraction,
    canonical_decimal_text,
    canonical_fraction_decimal_text,
    compare_revision_values,
    parse_comparison_result,
)

NOW = datetime(2026, 9, 7, 4, 0, tzinfo=UTC)
WINDOW = ComparisonWindow(
    first_session=date(2026, 8, 27),
    last_session=date(2026, 8, 28),
    session_count=2,
)


def _snapshot(letter: str) -> SnapshotLineage:
    return SnapshotLineage(
        raw_snapshot_id=f"raw-{letter}",
        raw_snapshot_manifest_sha256=letter * 64,
        silver_snapshot_id=f"silver-{letter}",
        silver_snapshot_manifest_sha256=letter * 64,
    )


PRIOR = _snapshot("A")
LATER = _snapshot("B")


def _key(
    *,
    session: date = date(2026, 8, 28),
    field: str = "price.adjusted_close",
    basis: str | None = "TOTAL_RETURN_ADJUSTED",
    unit: str = "currency_per_share",
    currency: str | None = "USD",
    instrument: str = "XLK:mrie.core19.v1",
) -> CanonicalComparisonKey:
    return CanonicalComparisonKey(
        instrument_version_id=instrument,
        session_date=session,
        field_name=field,
        price_basis=basis,
        unit=unit,
        currency=currency,
    )


def _value(
    snapshot: SnapshotLineage,
    value: Decimal | int | str,
    *,
    key: CanonicalComparisonKey | None = None,
    suffix: str = "one",
    eligible: bool = True,
) -> RevisionValue:
    return RevisionValue.create(
        key=key or _key(),
        value=value,
        snapshot=snapshot,
        observation_id=f"obs-{suffix}",
        revision_id=f"rev-{suffix}",
        source_record_id=f"src-{suffix}",
        source_manifest_id=f"source-{suffix}",
        raw_partition_sha256=("C" if snapshot == PRIOR else "D") * 64,
        retrieval_time=NOW,
        comparison_eligible=eligible,
        ineligibility_reason=None if eligible else "QUALITY_INVALID",
    )


def _raw_zero(
    snapshot: SnapshotLineage,
    *,
    suffix: str,
    key: CanonicalComparisonKey | None = None,
) -> RevisionValue:
    return RevisionValue.create(
        key=key
        or _key(
            field="distribution.cash_per_share",
            basis=None,
            unit="currency_per_share",
        ),
        value=0,
        snapshot=snapshot,
        silver_identity_state=SilverIdentityState.RAW_ONLY_REPORTED_ZERO,
        observation_id=None,
        revision_id=None,
        source_record_id=f"src-{suffix}",
        source_manifest_id=f"source-{suffix}",
        raw_partition_sha256=("C" if snapshot == PRIOR else "D") * 64,
        retrieval_time=NOW,
        comparison_eligible=False,
        ineligibility_reason="RAW_REPORTED_ZERO_WITHOUT_SILVER_OBSERVATION",
    )


def _compare(
    prior: list[RevisionValue],
    later: list[RevisionValue],
    *,
    structural: tuple[StructuralChange, ...] = (),
) -> RevisionComparisonResult:
    return compare_revision_values(
        prior,
        later,
        prior_snapshot=PRIOR,
        later_snapshot=LATER,
        comparison_window=WINDOW,
        structural_changes=structural,
    )


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (Decimal("1.2300"), "1.23"),
        ("1E+3", "1000"),
        ("-0.000", "0"),
        (7, "7"),
        ("0.0100", "0.01"),
    ],
)
def test_decimal_normalization_is_exact_and_canonical(
    value: Decimal | int | str, expected: str
) -> None:
    assert canonical_decimal_text(value) == expected


@pytest.mark.parametrize("value", [True, "", " 1", "NaN", "Infinity", object()])
def test_decimal_normalization_rejects_invalid_values(value: object) -> None:
    with pytest.raises(ValueError):
        canonical_decimal_text(value)  # type: ignore[arg-type]


def test_fraction_decimal_rendering_is_exact_and_rejects_repeating_values() -> None:
    assert canonical_fraction_decimal_text(Fraction(1, 8)) == "0.125"
    assert canonical_fraction_decimal_text(Fraction(-25, 2)) == "-12.5"
    with pytest.raises(ValueError, match="finite decimal"):
        canonical_fraction_decimal_text(Fraction(1, 3))


def test_comparison_arithmetic_ignores_hostile_decimal_context() -> None:
    prior_text = "123456789012345678901234567890.12345678901234567890123456789"
    later_text = "123456789012345678901234567890.12345678901234567890123456801"
    with localcontext() as context:
        context.prec = 2
        context.Emax = 9
        context.Emin = -9
        result = _compare(
            [_value(PRIOR, prior_text)],
            [_value(LATER, later_text)],
        )

    record = result.records[0]
    assert record.absolute_difference == "0.00000000000000000000000000012"
    assert record.absolute_revision_ratio is not None
    assert record.absolute_revision_ratio.as_fraction() == (
        Fraction("0.00000000000000000000000000012") / Fraction(prior_text)
    )
    payload = record.model_dump(mode="python")
    with localcontext() as context:
        context.prec = 1
        assert RevisionComparisonRecord.model_validate(payload, strict=True) == record


def test_revision_value_is_frozen_hash_bound_and_normalized() -> None:
    value = _value(PRIOR, "10.5000")
    assert value.canonical_decimal == "10.5"
    assert value.revision_value_id.startswith("revision-value-")
    with pytest.raises(ValidationError):
        value.canonical_decimal = "11"
    with pytest.raises(ValidationError, match="identity"):
        value.model_copy(update={"revision_value_id": "wrong"}).model_validate(
            value.model_copy(update={"revision_value_id": "wrong"}), strict=True
        )


def test_revision_value_rejects_noncanonical_text_and_bad_eligibility_pair() -> None:
    original = _value(PRIOR, "10")
    payload = original.model_dump(mode="python")
    payload["canonical_decimal"] = "10.0"
    with pytest.raises(ValidationError, match="canonical"):
        RevisionValue.model_validate(payload, strict=True)
    payload = original.model_dump(mode="python")
    payload["comparison_eligible"] = True
    payload["ineligibility_reason"] = "SHOULD_NOT_EXIST"
    with pytest.raises(ValidationError, match="ineligibility"):
        RevisionValue.model_validate(payload, strict=True)


@pytest.mark.parametrize(
    ("prior", "later", "reasons", "expected_difference"),
    (
        (
            [_raw_zero(PRIOR, suffix="prior-zero")],
            [_raw_zero(LATER, suffix="later-zero")],
            (NotComparableReason.LATER_INELIGIBLE, NotComparableReason.PRIOR_INELIGIBLE),
            "0",
        ),
        (
            [],
            [_raw_zero(LATER, suffix="later-only")],
            (NotComparableReason.LATER_INELIGIBLE,),
            None,
        ),
        (
            [_raw_zero(PRIOR, suffix="prior-only")],
            [],
            (NotComparableReason.PRIOR_INELIGIBLE,),
            None,
        ),
        (
            [_raw_zero(PRIOR, suffix="prior-to-positive")],
            [
                _value(
                    LATER,
                    "0.25",
                    key=_raw_zero(PRIOR, suffix="key").key,
                    suffix="later-positive",
                )
            ],
            (NotComparableReason.PRIOR_INELIGIBLE,),
            "0.25",
        ),
        (
            [
                _value(
                    PRIOR,
                    "0.25",
                    key=_raw_zero(LATER, suffix="key").key,
                    suffix="prior-positive",
                )
            ],
            [_raw_zero(LATER, suffix="later-from-positive")],
            (NotComparableReason.LATER_INELIGIBLE,),
            "0.25",
        ),
    ),
)
def test_raw_only_reported_zero_is_present_but_strictly_not_comparable(
    prior: list[RevisionValue],
    later: list[RevisionValue],
    reasons: tuple[NotComparableReason, ...],
    expected_difference: str | None,
) -> None:
    result = _compare(prior, later)
    record = result.records[0]

    assert record.status is ComparisonStatus.NOT_COMPARABLE
    assert record.not_comparable_reasons == reasons
    assert record.absolute_difference == expected_difference
    assert record.absolute_revision_ratio is None
    assert result.partial_input_fields == ("distribution.cash_per_share",)
    assert result.numeric_annotation is NumericAnnotation.USER_NUMERIC_TOLERANCE_NOT_EVALUABLE
    summary = result.instrument_window_status_summaries[0]
    assert summary.comparison_record_count == 1
    assert summary.not_comparable_count == 1
    assert summary.non_comparable_session_count == 1
    assert summary.extension_record_count == 0
    aggregate = next(
        stat for stat in result.numeric_statistics if stat.scope is NumericScope.AGGREGATE
    )
    assert aggregate.changed_count == 0
    assert aggregate.denominator_count == 0
    assert aggregate.not_comparable_excluded_count == 1
    assert aggregate.mean_absolute_revision_ratio is None
    raw_only_sides = tuple(
        side
        for side in (record.prior, record.later)
        if side.silver_identity_state is SilverIdentityState.RAW_ONLY_REPORTED_ZERO
    )
    assert raw_only_sides
    for present in raw_only_sides:
        assert present.presence is SidePresence.PRESENT
        assert present.canonical_decimal == "0"
        assert present.observation_id is None
        assert present.revision_id is None


def test_silver_reconciled_prior_zero_is_changed_but_excluded_from_ratio() -> None:
    key = _key(field="volume.shares", basis=None, unit="shares", currency=None)
    result = _compare(
        [_value(PRIOR, "0", key=key, suffix="prior-zero-volume")],
        [_value(LATER, "25", key=key, suffix="later-volume")],
    )
    record = result.records[0]
    aggregate = next(
        item for item in result.numeric_statistics if item.scope is NumericScope.AGGREGATE
    )

    assert record.status is ComparisonStatus.CHANGED_IN_LATER_VINTAGE
    assert record.absolute_difference == "25"
    assert record.absolute_revision_ratio is None
    assert aggregate.changed_count == 1
    assert aggregate.denominator_count == 0
    assert aggregate.prior_zero_excluded_count == 1


@pytest.mark.parametrize(
    "changes",
    (
        {"canonical_decimal": "1"},
        {"observation_id": "invented", "revision_id": "invented"},
        {"comparison_eligible": True, "ineligibility_reason": None},
    ),
)
def test_raw_only_zero_schema_rejects_tampered_semantics(changes: dict[str, object]) -> None:
    value = _raw_zero(PRIOR, suffix="tamper")
    payload = value.model_dump(mode="python")
    payload.update(changes)

    with pytest.raises(ValidationError, match="raw-only"):
        RevisionValue.model_validate(payload, strict=True)


def test_unchanged_values_emit_one_record_and_no_revision_state() -> None:
    result = _compare([_value(PRIOR, "10.00")], [_value(LATER, Decimal("10"))])
    assert result.result_state is RevisionResultState.NO_OBSERVED_REVISION
    assert result.numeric_annotation is NumericAnnotation.NOT_APPLICABLE
    assert result.records[0].status is ComparisonStatus.UNCHANGED
    assert result.records[0].absolute_difference == "0"
    assert result.extensions == ()


def test_empty_common_window_abstains_instead_of_claiming_no_revision() -> None:
    result = _compare([], [])
    assert result.result_state is RevisionResultState.DATA_INSUFFICIENT
    assert result.numeric_annotation is NumericAnnotation.USER_NUMERIC_TOLERANCE_NOT_EVALUABLE


def test_noncritical_incomplete_field_is_partial_without_global_data_insufficient() -> None:
    result = compare_revision_values(
        [_value(PRIOR, "100")],
        [_value(LATER, "100")],
        prior_snapshot=PRIOR,
        later_snapshot=LATER,
        comparison_window=WINDOW,
        structural_changes=(),
        incomplete_input_fields=("distribution.cash_per_share",),
    )

    assert result.result_state is RevisionResultState.NO_OBSERVED_REVISION
    assert result.partial_input_fields == ("distribution.cash_per_share",)
    assert result.numeric_annotation is NumericAnnotation.NOT_APPLICABLE


def test_critical_incomplete_field_forces_global_data_insufficient() -> None:
    result = compare_revision_values(
        [_value(PRIOR, "100")],
        [_value(LATER, "100")],
        prior_snapshot=PRIOR,
        later_snapshot=LATER,
        comparison_window=WINDOW,
        structural_changes=(),
        incomplete_input_fields=("price.adjusted_close",),
    )

    assert result.result_state is RevisionResultState.DATA_INSUFFICIENT
    assert result.partial_input_fields == ("price.adjusted_close",)
    assert result.numeric_annotation is NumericAnnotation.USER_NUMERIC_TOLERANCE_NOT_EVALUABLE


@pytest.mark.parametrize(
    ("later", "annotation"),
    [
        ("100.9", NumericAnnotation.USER_NUMERIC_TOLERANCE_MET),
        ("101", NumericAnnotation.USER_NUMERIC_REVIEW_REQUIRED),
        ("102", NumericAnnotation.USER_NUMERIC_REVIEW_REQUIRED),
    ],
)
def test_changed_record_threshold_is_strict_below_one_percent(
    later: str, annotation: NumericAnnotation
) -> None:
    result = _compare([_value(PRIOR, "100")], [_value(LATER, later)])
    record = result.records[0]
    assert record.status is ComparisonStatus.CHANGED_IN_LATER_VINTAGE
    assert record.absolute_revision_ratio is not None
    assert result.numeric_annotation is annotation
    assert result.result_state is RevisionResultState.REVISION_OBSERVED_OUTPUT_STABLE


@pytest.mark.parametrize(
    ("field", "basis", "unit", "currency"),
    [
        ("price.close", "RAW", "currency_per_share", "USD"),
        ("price.adjusted_close", "TOTAL_RETURN_ADJUSTED", "currency_per_share", "USD"),
        ("volume.shares", None, "shares", None),
        ("distribution.cash_per_share", None, "currency_per_share", "USD"),
        ("corporate_action.split_factor", None, "ratio", None),
    ],
)
def test_every_governed_revision_field_emits_an_exact_changed_record(
    field: str,
    basis: str | None,
    unit: str,
    currency: str | None,
) -> None:
    key = _key(field=field, basis=basis, unit=unit, currency=currency)
    result = _compare(
        [_value(PRIOR, "100", key=key, suffix="prior-field")],
        [_value(LATER, "100.5", key=key, suffix="later-field")],
    )

    assert len(result.records) == 1
    assert result.records[0].key == key
    assert result.records[0].status is ComparisonStatus.CHANGED_IN_LATER_VINTAGE
    assert result.records[0].absolute_difference == "0.5"
    assert result.records[0].absolute_revision_ratio == ExactRatio(numerator=1, denominator=200)


def test_unchanged_records_never_dilute_changed_record_mean() -> None:
    second = _key(field="price.close", basis="RAW")
    result = _compare(
        [_value(PRIOR, "100"), _value(PRIOR, "50", key=second, suffix="p2")],
        [_value(LATER, "102"), _value(LATER, "50", key=second, suffix="l2")],
    )
    aggregate = next(
        stat for stat in result.numeric_statistics if stat.scope is NumericScope.AGGREGATE
    )
    assert aggregate.denominator_count == 1
    assert aggregate.unchanged_count == 1
    assert aggregate.mean_absolute_revision_ratio == ExactRatio(numerator=1, denominator=50)
    assert result.numeric_annotation is NumericAnnotation.USER_NUMERIC_REVIEW_REQUIRED


def test_exact_unweighted_mean_and_subgroup_maxima() -> None:
    xlf = _key(instrument="XLF:mrie.core19.v1")
    result = _compare(
        [_value(PRIOR, "100"), _value(PRIOR, "100", key=xlf, suffix="p2")],
        [_value(LATER, "101", suffix="l1"), _value(LATER, "103", key=xlf, suffix="l2")],
    )
    aggregate = next(
        stat for stat in result.numeric_statistics if stat.scope is NumericScope.AGGREGATE
    )
    assert aggregate.mean_absolute_revision_ratio == ExactRatio(numerator=1, denominator=50)
    assert aggregate.max_absolute_revision_ratio == ExactRatio(numerator=3, denominator=100)
    instrument = next(
        stat
        for stat in result.numeric_statistics
        if stat.scope is NumericScope.INSTRUMENT and stat.group_value == "XLF:mrie.core19.v1"
    )
    assert instrument.mean_absolute_revision_ratio == ExactRatio(numerator=3, denominator=100)
    session = next(
        stat
        for stat in result.numeric_statistics
        if stat.scope is NumericScope.SESSION and stat.group_value == "2026-08-28"
    )
    assert session.record_count == 2
    assert session.changed_count == 2
    assert session.mean_absolute_revision_ratio == ExactRatio(numerator=1, denominator=50)


def test_prior_zero_is_excluded_and_empty_denominator_is_not_evaluable() -> None:
    result = _compare([_value(PRIOR, "0")], [_value(LATER, "0.01")])
    aggregate = next(
        stat for stat in result.numeric_statistics if stat.scope is NumericScope.AGGREGATE
    )
    assert aggregate.changed_count == 1
    assert aggregate.denominator_count == 0
    assert aggregate.prior_zero_excluded_count == 1
    assert aggregate.mean_absolute_revision_ratio is None
    assert result.numeric_annotation is NumericAnnotation.USER_NUMERIC_TOLERANCE_NOT_EVALUABLE


def test_added_and_omitted_values_preserve_nullable_side_lineage() -> None:
    added_key = _key(field="distribution.cash_per_share", basis=None)
    omitted_key = _key(
        field="corporate_action.split_factor", basis=None, unit="ratio", currency=None
    )
    result = _compare(
        [_value(PRIOR, "2", key=omitted_key, suffix="old-split")],
        [_value(LATER, ".25", key=added_key, suffix="new-dividend")],
    )
    by_status = {record.status: record for record in result.records}
    added = by_status[ComparisonStatus.ADDED_IN_LATER_VINTAGE]
    omitted = by_status[ComparisonStatus.OMITTED_IN_LATER_VINTAGE]
    assert added.prior.presence is SidePresence.ABSENT
    assert added.prior.revision_value_id is None
    assert added.prior.snapshot == PRIOR
    assert added.absolute_difference is None
    assert added.absolute_revision_ratio is None
    assert omitted.later.presence is SidePresence.ABSENT
    assert omitted.later.observation_id is None
    assert omitted.later.snapshot == LATER
    assert omitted.absolute_difference is None
    assert omitted.absolute_revision_ratio is None
    aggregate = next(
        stat for stat in result.numeric_statistics if stat.scope is NumericScope.AGGREGATE
    )
    assert (aggregate.added_excluded_count, aggregate.omitted_excluded_count) == (1, 1)
    assert result.numeric_annotation is NumericAnnotation.USER_NUMERIC_TOLERANCE_NOT_EVALUABLE


def test_duplicate_keys_are_quarantined_without_row_order_selection() -> None:
    p1 = _value(PRIOR, "100", suffix="p1")
    p2 = _value(PRIOR, "101", suffix="p2")
    later = _value(LATER, "100", suffix="later")
    first = _compare([p1, p2], [later])
    second = _compare([p2, p1], [later])
    record = first.records[0]
    assert record.status is ComparisonStatus.NOT_COMPARABLE
    assert record.prior.presence is SidePresence.AMBIGUOUS
    assert record.prior.canonical_decimal is None
    assert record.not_comparable_reasons == (NotComparableReason.DUPLICATE_PRIOR_KEY,)
    assert record.absolute_difference is None
    assert record.absolute_revision_ratio is None
    assert first == second
    assert first.result_state is RevisionResultState.DATA_INSUFFICIENT


def test_duplicate_later_and_ineligible_sides_accumulate_sorted_reasons() -> None:
    prior = _value(PRIOR, "100", eligible=False)
    later1 = _value(LATER, "100", suffix="l1")
    later2 = _value(LATER, "100", suffix="l2")
    record = _compare([prior], [later2, later1]).records[0]
    assert record.not_comparable_reasons == (
        NotComparableReason.DUPLICATE_LATER_KEY,
        NotComparableReason.PRIOR_INELIGIBLE,
    )
    assert record.absolute_difference is None
    assert record.absolute_revision_ratio is None


def test_ineligible_exact_pair_retains_difference_but_is_excluded_from_ratio() -> None:
    key = _key(field="price.close", basis="RAW")
    result = _compare(
        [_value(PRIOR, "100.125", key=key, eligible=False, suffix="ineligible-prior")],
        [_value(LATER, "101.375", key=key, suffix="eligible-later")],
    )
    record = result.records[0]
    aggregate = next(
        stat for stat in result.numeric_statistics if stat.scope is NumericScope.AGGREGATE
    )

    assert record.status is ComparisonStatus.NOT_COMPARABLE
    assert record.not_comparable_reasons == (NotComparableReason.PRIOR_INELIGIBLE,)
    assert record.absolute_difference == "1.25"
    assert record.absolute_revision_ratio is None
    assert aggregate.changed_count == 0
    assert aggregate.denominator_count == 0
    assert aggregate.not_comparable_excluded_count == 1
    assert aggregate.mean_absolute_revision_ratio is None


def test_semantic_drift_is_not_misclassified_as_added_and_omitted() -> None:
    prior_key = _key(basis="RAW")
    later_key = _key(basis="TOTAL_RETURN_ADJUSTED")
    result = _compare(
        [_value(PRIOR, "100", key=prior_key)],
        [_value(LATER, "100", key=later_key)],
    )
    assert len(result.records) == 2
    assert {record.status for record in result.records} == {ComparisonStatus.NOT_COMPARABLE}
    assert all(
        NotComparableReason.SEMANTIC_DRIFT in record.not_comparable_reasons
        for record in result.records
    )
    assert all(record.absolute_difference is None for record in result.records)
    assert all(record.absolute_revision_ratio is None for record in result.records)
    assert result.result_state is RevisionResultState.DATA_INSUFFICIENT


def test_semantic_drift_exact_pair_retains_difference_only_when_both_sides_present() -> None:
    raw_key = _key(field="price.close", basis="RAW")
    adjusted_key = _key(field="price.close", basis="TOTAL_RETURN_ADJUSTED")
    result = _compare(
        [
            _value(PRIOR, "100", key=raw_key, suffix="semantic-raw-prior"),
            _value(PRIOR, "99", key=adjusted_key, suffix="semantic-adjusted-prior"),
        ],
        [_value(LATER, "101", key=raw_key, suffix="semantic-raw-later")],
    )
    by_key = {record.key: record for record in result.records}
    exact_pair = by_key[raw_key]
    absent_pair = by_key[adjusted_key]
    aggregate = next(
        stat for stat in result.numeric_statistics if stat.scope is NumericScope.AGGREGATE
    )

    assert exact_pair.status is ComparisonStatus.NOT_COMPARABLE
    assert exact_pair.not_comparable_reasons == (NotComparableReason.SEMANTIC_DRIFT,)
    assert exact_pair.absolute_difference == "1"
    assert exact_pair.absolute_revision_ratio is None
    assert absent_pair.status is ComparisonStatus.NOT_COMPARABLE
    assert absent_pair.later.presence is SidePresence.ABSENT
    assert absent_pair.absolute_difference is None
    assert absent_pair.absolute_revision_ratio is None
    assert aggregate.denominator_count == 0
    assert aggregate.not_comparable_excluded_count == 2


def test_non_policy_not_comparable_field_is_partial_without_erasing_structural_result() -> None:
    key = _key(field="price.close", basis="RAW")
    result = _compare(
        [_value(PRIOR, "100", key=key, eligible=False)],
        [_value(LATER, "100", key=key)],
    )
    assert result.result_state is RevisionResultState.REVISION_OBSERVED_OUTPUT_STABLE
    assert result.partial_input_fields == ("price.close",)


def test_extension_sessions_are_isolated_from_revision_state_and_denominator() -> None:
    common_prior = _value(PRIOR, "100")
    common_later = _value(LATER, "100")
    extension_key = _key(session=date(2026, 8, 31))
    extension = _value(LATER, "101", key=extension_key, suffix="extension")
    result = _compare([common_prior], [extension, common_later])
    assert result.result_state is RevisionResultState.NO_OBSERVED_REVISION
    assert result.numeric_annotation is NumericAnnotation.NOT_APPLICABLE
    assert len(result.records) == 1
    assert len(result.extensions) == 1
    assert result.extensions[0].status == "NEW_SESSION_OBSERVATION"


def test_raw_only_zero_extension_is_retained_and_round_trips_without_effect() -> None:
    common_prior = _value(PRIOR, "100", suffix="prior-common")
    common_later = _value(LATER, "100", suffix="later-common")
    extension_key = _key(
        session=date(2026, 8, 31),
        field="distribution.cash_per_share",
        basis=None,
        unit="currency_per_share",
    )
    raw_zero_extension = _raw_zero(
        LATER,
        suffix="later-extension-zero",
        key=extension_key,
    )

    result = _compare([common_prior], [common_later, raw_zero_extension])

    assert result.result_state is RevisionResultState.NO_OBSERVED_REVISION
    assert result.numeric_annotation is NumericAnnotation.NOT_APPLICABLE
    assert result.partial_input_fields == ()
    assert len(result.records) == 1
    extension = result.extensions[0]
    assert extension.status == "NEW_SESSION_OBSERVATION"
    assert extension.key == extension_key
    assert extension.later.presence is SidePresence.PRESENT
    assert extension.later.canonical_decimal == "0"
    assert extension.later.silver_identity_state is SilverIdentityState.RAW_ONLY_REPORTED_ZERO
    assert extension.later.observation_id is None
    assert extension.later.revision_id is None
    assert extension.later.comparison_eligible is False
    assert extension.later.ineligibility_reason == "RAW_REPORTED_ZERO_WITHOUT_SILVER_OBSERVATION"
    summary = result.instrument_window_status_summaries[0]
    assert summary.comparison_record_count == 1
    assert summary.not_comparable_count == 0
    assert summary.extension_record_count == 1
    assert summary.extension_session_count == 1
    payload = canonical_comparison_result_bytes(result)
    assert parse_comparison_result(payload) == result


def test_sub_one_percent_structural_change_overrides_numeric_tolerance() -> None:
    structural = StructuralChange.create(
        kind=StructuralChangeKind.SECTOR_RANK,
        output_identity="rank-XLK-20260828",
        prior_value="2",
        later_value="3",
    )
    result = _compare(
        [_value(PRIOR, "100")],
        [_value(LATER, "100.5")],
        structural=(structural,),
    )
    assert result.numeric_annotation is NumericAnnotation.USER_NUMERIC_TOLERANCE_MET
    assert result.result_state is RevisionResultState.REVISION_SENSITIVE


def test_return_only_change_is_retained_without_structural_override() -> None:
    reported_return_change = StructuralChange.create(
        kind=StructuralChangeKind.ABSOLUTE_RETURN,
        output_identity="absolute-return-XLK-20260828",
        prior_value="0.125",
        later_value="0.126",
    )
    result = _compare(
        [_value(PRIOR, "100")],
        [_value(LATER, "100.5")],
        structural=(reported_return_change,),
    )

    assert result.numeric_annotation is NumericAnnotation.USER_NUMERIC_TOLERANCE_MET
    assert result.result_state is RevisionResultState.REVISION_OBSERVED_OUTPUT_STABLE
    assert result.structural_changes == (reported_return_change,)


def test_result_and_record_identities_are_independent_of_input_order() -> None:
    first_key = _key(session=date(2026, 8, 27))
    second_key = _key(
        session=date(2026, 8, 28), field="volume.shares", basis=None, unit="shares", currency=None
    )
    prior = [_value(PRIOR, "100", key=first_key), _value(PRIOR, 1000, key=second_key, suffix="p2")]
    later = [
        _value(LATER, "100.5", key=first_key),
        _value(LATER, 1000, key=second_key, suffix="l2"),
    ]
    forward = _compare(prior, later)
    reverse = _compare(list(reversed(prior)), list(reversed(later)))
    assert forward == reverse
    assert forward.comparison_id == reverse.comparison_id
    assert [record.key.sort_key for record in forward.records] == sorted(
        record.key.sort_key for record in forward.records
    )


def test_not_comparable_exact_difference_has_deterministic_identity() -> None:
    raw_key = _key(
        session=date(2026, 8, 27),
        field="distribution.cash_per_share",
        basis=None,
    )
    stable_key = _key(
        session=date(2026, 8, 28),
        field="volume.shares",
        basis=None,
        unit="shares",
        currency=None,
    )
    prior = [
        _raw_zero(PRIOR, key=raw_key, suffix="identity-raw-zero"),
        _value(PRIOR, "1000", key=stable_key, suffix="identity-stable-prior"),
    ]
    later = [
        _value(LATER, "0.25", key=raw_key, suffix="identity-positive"),
        _value(LATER, "1000", key=stable_key, suffix="identity-stable-later"),
    ]

    forward = _compare(prior, later)
    reverse = _compare(list(reversed(prior)), list(reversed(later)))
    exact_pair = next(
        record for record in forward.records if record.status is ComparisonStatus.NOT_COMPARABLE
    )

    assert exact_pair.absolute_difference == "0.25"
    assert forward == reverse
    assert forward.comparison_id == reverse.comparison_id
    assert tuple(record.comparison_record_id for record in forward.records) == tuple(
        record.comparison_record_id for record in reverse.records
    )


def test_invalid_snapshot_window_and_extension_inputs_fail_closed() -> None:
    wrong = _value(_snapshot("E"), "1")
    with pytest.raises(RevisionComparisonError, match="snapshot"):
        _compare([wrong], [])
    before = _value(PRIOR, "1", key=_key(session=date(2026, 8, 26)))
    with pytest.raises(RevisionComparisonError, match="precedes"):
        _compare([before], [])
    prior_extension = _value(PRIOR, "1", key=_key(session=date(2026, 8, 31)))
    with pytest.raises(RevisionComparisonError, match="extension"):
        _compare([prior_extension], [])
    with pytest.raises(RevisionComparisonError, match="distinct"):
        compare_revision_values(
            [],
            [],
            prior_snapshot=PRIOR,
            later_snapshot=PRIOR,
            comparison_window=WINDOW,
            structural_changes=(),
        )


def test_ambiguous_and_ineligible_extensions_fail_closed() -> None:
    extension_key = _key(session=date(2026, 8, 31))
    e1 = _value(LATER, "1", key=extension_key, suffix="e1")
    e2 = _value(LATER, "2", key=extension_key, suffix="e2")
    with pytest.raises(RevisionComparisonError, match="duplicate"):
        _compare([], [e1, e2])
    ineligible = _value(LATER, "1", key=extension_key, eligible=False)
    with pytest.raises(RevisionComparisonError, match="ineligible"):
        _compare([], [ineligible])
    semantic = _value(
        LATER,
        "1",
        key=_key(session=date(2026, 8, 31), basis="RAW"),
        suffix="semantic",
    )
    with pytest.raises(RevisionComparisonError, match="semantics"):
        _compare([], [e1, semantic])


def test_exact_ratio_and_side_models_reject_noncanonical_states() -> None:
    assert ExactRatio.from_fraction(Fraction(2, 4)) == ExactRatio(numerator=1, denominator=2)
    assert ExactRatio(numerator=1, denominator=2).as_fraction() == Fraction(1, 2)
    with pytest.raises((ValueError, ValidationError), match="negative"):
        ExactRatio.from_fraction(Fraction(-1, 2))
    with pytest.raises(ValidationError, match="reduced"):
        ExactRatio(numerator=2, denominator=4)
    with pytest.raises(ValidationError, match="absent"):
        ComparisonSide(
            snapshot=PRIOR,
            presence=SidePresence.ABSENT,
            revision_value_id="invented",
        )
    with pytest.raises(ValidationError, match="ambiguous"):
        ComparisonSide(snapshot=PRIOR, presence=SidePresence.AMBIGUOUS)


def test_comparison_record_rejects_tampered_identity() -> None:
    result = _compare([_value(PRIOR, "1")], [_value(LATER, "1")])
    payload = result.records[0].model_dump(mode="python")
    payload["comparison_record_id"] = "tampered"
    with pytest.raises(ValidationError, match="identity"):
        RevisionComparisonRecord.model_validate(payload, strict=True)


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("absolute_difference", "0.4", "difference"),
        ("absolute_revision_ratio", ExactRatio(numerator=1, denominator=100), "ratio"),
        ("status", ComparisonStatus.UNCHANGED, "unchanged"),
    ],
)
def test_comparison_record_rederives_arithmetic_and_status_before_identity(
    field: str,
    value: object,
    message: str,
) -> None:
    record = _compare([_value(PRIOR, "100")], [_value(LATER, "100.5")]).records[0]
    payload = record.model_dump(mode="python")
    payload[field] = value

    with pytest.raises(ValidationError, match=message):
        RevisionComparisonRecord.model_validate(payload, strict=True)


def test_result_rederives_statistics_state_annotation_and_side_lineage() -> None:
    result = _compare([_value(PRIOR, "100")], [_value(LATER, "100.5")])

    statistics_payload = result.model_dump(mode="python")
    statistics_payload["numeric_statistics"][0]["record_count"] += 1
    with pytest.raises(ValidationError, match="statistics"):
        RevisionComparisonResult.model_validate(statistics_payload, strict=True)

    state_payload = result.model_dump(mode="python")
    state_payload["result_state"] = RevisionResultState.NO_OBSERVED_REVISION
    with pytest.raises(ValidationError, match="result state"):
        RevisionComparisonResult.model_validate(state_payload, strict=True)

    annotation_payload = result.model_dump(mode="python")
    annotation_payload["numeric_annotation"] = NumericAnnotation.NOT_APPLICABLE
    with pytest.raises(ValidationError, match="numeric annotation"):
        RevisionComparisonResult.model_validate(annotation_payload, strict=True)

    foreign_prior = _snapshot("E")
    foreign_result = compare_revision_values(
        [_value(foreign_prior, "100")],
        [_value(LATER, "100.5")],
        prior_snapshot=foreign_prior,
        later_snapshot=LATER,
        comparison_window=WINDOW,
        structural_changes=(),
    )
    with pytest.raises(ValidationError, match="foreign snapshot lineage"):
        RevisionComparisonResult.create(
            prior_snapshot=PRIOR,
            later_snapshot=LATER,
            comparison_window=WINDOW,
            records=foreign_result.records,
            extensions=foreign_result.extensions,
            numeric_statistics=foreign_result.numeric_statistics,
            structural_changes=(),
        )


def test_additional_exact_decimal_and_window_invariants_fail_closed() -> None:
    with pytest.raises(ValueError, match="valid decimal"):
        canonical_decimal_text("not-a-decimal")
    assert canonical_decimal_text("+1.500") == "1.5"
    with pytest.raises(ValueError, match="not canonical"):
        canonical_decimal_fraction("1.0")
    with pytest.raises(ValueError, match="exact Fraction"):
        canonical_fraction_decimal_text(cast(Fraction, 1))
    with pytest.raises(ValidationError, match="reversed"):
        ComparisonWindow(
            first_session=date(2026, 8, 28),
            last_session=date(2026, 8, 27),
            session_count=2,
        )


@pytest.mark.parametrize(
    ("changes", "message"),
    (
        ({"canonical_decimal": "1.0"}, "canonical"),
        ({"revision_value_id": None}, "exact lineage"),
        ({"observation_id": None}, "silver identities"),
        (
            {"comparison_eligible": False, "ineligibility_reason": None},
            "ineligibility reason",
        ),
    ),
)
def test_present_comparison_side_rejects_incomplete_or_noncanonical_lineage(
    changes: dict[str, object],
    message: str,
) -> None:
    present = ComparisonSide.present(_value(PRIOR, "1"), PRIOR)
    payload = present.model_dump(mode="python")
    payload.update(changes)

    with pytest.raises(ValidationError, match=message):
        ComparisonSide.model_validate(payload, strict=True)


def test_raw_only_and_ambiguous_comparison_sides_reject_invented_selection() -> None:
    raw_only = ComparisonSide.present(_raw_zero(PRIOR, suffix="raw-side"), PRIOR)
    payload = raw_only.model_dump(mode="python")
    payload["observation_id"] = "invented-observation"
    payload["revision_id"] = "invented-revision"
    with pytest.raises(ValidationError, match="cannot invent"):
        ComparisonSide.model_validate(payload, strict=True)

    payload = raw_only.model_dump(mode="python")
    payload["canonical_decimal"] = "1"
    with pytest.raises(ValidationError, match="reported zero distribution"):
        ComparisonSide.model_validate(payload, strict=True)

    first = _value(PRIOR, "1", suffix="duplicate-a")
    second = _value(PRIOR, "2", suffix="duplicate-b")
    ambiguous = ComparisonSide.ambiguous((first, second), PRIOR)
    selected = ambiguous.model_dump(mode="python")
    selected["revision_value_id"] = first.revision_value_id
    with pytest.raises(ValidationError, match="cannot select"):
        ComparisonSide.model_validate(selected, strict=True)

    for candidates, message in (
        ((first.revision_value_id,), "every duplicate"),
        ((first.revision_value_id, first.revision_value_id), "unique"),
        (("revision-value-z", "revision-value-a"), "sorted"),
    ):
        candidate_payload = ambiguous.model_dump(mode="python")
        candidate_payload["candidate_revision_value_ids"] = candidates
        with pytest.raises(ValidationError, match=message):
            ComparisonSide.model_validate(candidate_payload, strict=True)

    with pytest.raises(RevisionComparisonError, match="expected snapshot"):
        ComparisonSide.present(first, LATER)
    with pytest.raises(RevisionComparisonError, match="expected snapshot"):
        ComparisonSide.ambiguous((first, second), LATER)


@pytest.mark.parametrize(
    ("kind", "message"),
    (
        ("noncanonical_difference", "canonical"),
        ("prior_key", "prior-side"),
        ("later_key", "later-side"),
        ("not_comparable_without_reason", "require a reason"),
        ("presence_conflict", "side presence"),
        ("comparable_reason", "cannot carry"),
        ("ineligible_comparable", "ineligible evidence"),
        ("duplicate_reasons", "sorted and unique"),
        ("omitted_reason", "omits a side-derived reason"),
        ("unsupported_reason", "unsupported by its sides"),
        ("changed_without_difference", "requires an exact absolute difference"),
        ("changed_equal_values", "distinct canonical values"),
        ("unchanged_different_values", "identical canonical values"),
        ("not_comparable_missing_difference", "requires an exact absolute difference"),
        ("not_comparable_wrong_difference", "not derived from its sides"),
        ("not_comparable_noncanonical_difference", "canonical"),
        ("not_comparable_ratio", "cannot carry a revision ratio"),
        ("not_comparable_unpaired_difference", "without an exact pair"),
        ("nonpaired_difference", "without an exact pair"),
    ),
)
def test_comparison_record_rejects_internally_inconsistent_states(
    kind: str,
    message: str,
) -> None:
    changed = _compare([_value(PRIOR, "100")], [_value(LATER, "101")]).records[0]
    unchanged = _compare([_value(PRIOR, "100")], [_value(LATER, "100")]).records[0]
    raw_both = _compare(
        [_raw_zero(PRIOR, suffix="record-prior")],
        [_raw_zero(LATER, suffix="record-later")],
    ).records[0]
    raw_positive = _compare(
        [_raw_zero(PRIOR, suffix="record-prior-positive-pair")],
        [
            _value(
                LATER,
                "0.25",
                key=_raw_zero(PRIOR, suffix="record-positive-key").key,
                suffix="record-later-positive-pair",
            )
        ],
    ).records[0]
    raw_unpaired = _compare([], [_raw_zero(LATER, suffix="record-unpaired")]).records[0]
    added = _compare([], [_value(LATER, "100")]).records[0]
    payload = changed.model_dump(mode="python")

    if kind == "noncanonical_difference":
        payload["absolute_difference"] = "1.0"
    elif kind == "prior_key":
        payload["prior"]["comparison_key"] = _key(field="price.close").model_dump(mode="python")
    elif kind == "later_key":
        payload["later"]["comparison_key"] = _key(field="price.close").model_dump(mode="python")
    elif kind == "not_comparable_without_reason":
        payload = raw_both.model_dump(mode="python")
        payload["not_comparable_reasons"] = ()
    elif kind == "presence_conflict":
        payload["status"] = ComparisonStatus.ADDED_IN_LATER_VINTAGE
    elif kind == "comparable_reason":
        payload = unchanged.model_dump(mode="python")
        payload["not_comparable_reasons"] = (NotComparableReason.SEMANTIC_DRIFT,)
    elif kind == "ineligible_comparable":
        payload = raw_both.model_dump(mode="python")
        payload["status"] = ComparisonStatus.UNCHANGED
        payload["not_comparable_reasons"] = ()
        payload["absolute_difference"] = "0"
    elif kind == "duplicate_reasons":
        payload = raw_both.model_dump(mode="python")
        payload["not_comparable_reasons"] = (
            NotComparableReason.LATER_INELIGIBLE,
            NotComparableReason.PRIOR_INELIGIBLE,
            NotComparableReason.PRIOR_INELIGIBLE,
        )
    elif kind == "omitted_reason":
        payload = raw_both.model_dump(mode="python")
        payload["not_comparable_reasons"] = (NotComparableReason.PRIOR_INELIGIBLE,)
    elif kind == "unsupported_reason":
        payload = unchanged.model_dump(mode="python")
        payload["status"] = ComparisonStatus.NOT_COMPARABLE
        payload["not_comparable_reasons"] = (NotComparableReason.DUPLICATE_PRIOR_KEY,)
    elif kind == "changed_without_difference":
        payload["absolute_difference"] = None
    elif kind == "changed_equal_values":
        payload["later"]["canonical_decimal"] = "100"
    elif kind == "unchanged_different_values":
        payload["status"] = ComparisonStatus.UNCHANGED
        payload["absolute_difference"] = "0"
        payload["absolute_revision_ratio"] = None
    elif kind == "not_comparable_missing_difference":
        payload = raw_positive.model_dump(mode="python")
        payload["absolute_difference"] = None
    elif kind == "not_comparable_wrong_difference":
        payload = raw_positive.model_dump(mode="python")
        payload["absolute_difference"] = "0.5"
    elif kind == "not_comparable_noncanonical_difference":
        payload = raw_positive.model_dump(mode="python")
        payload["absolute_difference"] = "0.250"
    elif kind == "not_comparable_ratio":
        payload = raw_positive.model_dump(mode="python")
        payload["absolute_revision_ratio"] = ExactRatio(numerator=1, denominator=4)
    elif kind == "not_comparable_unpaired_difference":
        payload = raw_unpaired.model_dump(mode="python")
        payload["absolute_difference"] = "0"
    elif kind == "nonpaired_difference":
        payload = added.model_dump(mode="python")
        payload["absolute_difference"] = "1"
    else:
        raise AssertionError(kind)

    with pytest.raises(ValidationError, match=message):
        RevisionComparisonRecord.model_validate(payload, strict=True)


def test_extension_and_structural_records_rederive_semantics_and_identity() -> None:
    extension_value = _value(
        LATER,
        "1",
        key=_key(session=date(2026, 8, 31)),
        suffix="extension-model",
    )
    extension = ExtensionRecord.create(
        key=extension_value.key,
        later=ComparisonSide.present(extension_value, LATER),
    )
    absent_payload = extension.model_dump(mode="python")
    absent_payload["later"] = ComparisonSide.absent(LATER).model_dump(mode="python")
    with pytest.raises(ValidationError, match="exact later-side"):
        ExtensionRecord.model_validate(absent_payload, strict=True)

    mismatched_payload = extension.model_dump(mode="python")
    mismatched_payload["later"]["comparison_key"] = _key(session=date(2026, 9, 1)).model_dump(
        mode="python"
    )
    with pytest.raises(ValidationError, match="canonical key"):
        ExtensionRecord.model_validate(mismatched_payload, strict=True)

    ineligible = _value(
        LATER,
        "1",
        key=extension_value.key,
        suffix="extension-ineligible",
        eligible=False,
    )
    with pytest.raises(ValidationError, match="unsupported ineligible"):
        ExtensionRecord.create(
            key=ineligible.key,
            later=ComparisonSide.present(ineligible, LATER),
        )

    identity_payload = extension.model_dump(mode="python")
    identity_payload["extension_record_id"] = "tampered"
    with pytest.raises(ValidationError, match="identity"):
        ExtensionRecord.model_validate(identity_payload, strict=True)

    change = StructuralChange.create(
        kind=StructuralChangeKind.LEADERSHIP_STATE,
        output_identity="leader:2026-08-28",
        prior_value="XLK",
        later_value="XLF",
    )
    equal_payload = change.model_dump(mode="python")
    equal_payload["later_value"] = "XLK"
    with pytest.raises(ValidationError, match="must differ"):
        StructuralChange.model_validate(equal_payload, strict=True)
    identity_payload = change.model_dump(mode="python")
    identity_payload["structural_change_id"] = "tampered"
    with pytest.raises(ValidationError, match="identity"):
        StructuralChange.model_validate(identity_payload, strict=True)


@pytest.mark.parametrize(
    ("changes", "message"),
    (
        ({"scope": NumericScope.FIELD, "group_value": None}, "aggregate"),
        ({"denominator_count": 2}, "cannot exceed"),
        ({"prior_zero_excluded_count": 1}, "reconcile to the numeric denominator"),
        (
            {
                "changed_count": 0,
                "denominator_count": 0,
                "mean_absolute_revision_ratio": ExactRatio(numerator=1, denominator=100),
            },
            "empty denominator",
        ),
        ({"mean_absolute_revision_ratio": None}, "nonempty denominator"),
        (
            {
                "mean_absolute_revision_ratio": ExactRatio(numerator=1, denominator=50),
            },
            "mean cannot exceed",
        ),
        ({"record_count": 2}, "counts do not reconcile"),
    ),
)
def test_numeric_statistics_reject_inconsistent_denominators_and_classification(
    changes: dict[str, object],
    message: str,
) -> None:
    stats = next(
        item
        for item in _compare([_value(PRIOR, "100")], [_value(LATER, "101")]).numeric_statistics
        if item.scope is NumericScope.AGGREGATE
    )
    payload = stats.model_dump(mode="python")
    payload.update(changes)

    with pytest.raises(ValidationError, match=message):
        NumericRevisionStats.model_validate(payload, strict=True)


@pytest.mark.parametrize(
    ("changes", "message"),
    (
        ({"comparison_record_count": 2}, "status counts"),
        ({"overlap_session_count": 2}, "overlap sessions"),
        ({"non_comparable_session_count": 2}, "non-comparable sessions"),
    ),
)
def test_instrument_window_summary_rejects_impossible_counts(
    changes: dict[str, object],
    message: str,
) -> None:
    summary = _compare(
        [_value(PRIOR, "100")], [_value(LATER, "101")]
    ).instrument_window_status_summaries[0]
    payload = summary.model_dump(mode="python")
    payload.update(changes)

    with pytest.raises(ValidationError, match=message):
        InstrumentWindowStatusSummary.model_validate(payload, strict=True)
