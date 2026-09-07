"""Property-based proofs for exact revision materiality arithmetic."""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal
from fractions import Fraction

from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from mrie.revision import (
    CanonicalComparisonKey,
    ComparisonWindow,
    NumericAnnotation,
    NumericScope,
    RevisionResultState,
    RevisionValue,
    SnapshotLineage,
    compare_revision_values,
)

SESSION = date(2026, 8, 28)
WINDOW = ComparisonWindow(first_session=SESSION, last_session=SESSION, session_count=1)
NOW = datetime(2026, 9, 7, 4, 0, tzinfo=UTC)
PRIOR = SnapshotLineage(
    raw_snapshot_id="raw-prior-property",
    raw_snapshot_manifest_sha256="A" * 64,
    silver_snapshot_id="silver-prior-property",
    silver_snapshot_manifest_sha256="B" * 64,
)
LATER = SnapshotLineage(
    raw_snapshot_id="raw-later-property",
    raw_snapshot_manifest_sha256="C" * 64,
    silver_snapshot_id="silver-later-property",
    silver_snapshot_manifest_sha256="D" * 64,
)
KEY = CanonicalComparisonKey(
    instrument_version_id="XLK:mrie.core19.v1",
    session_date=SESSION,
    field_name="price.adjusted_close",
    price_basis="TOTAL_RETURN_ADJUSTED",
    unit="currency_per_share",
    currency="USD",
)


def _value(snapshot: SnapshotLineage, value: Decimal, suffix: str) -> RevisionValue:
    return RevisionValue.create(
        key=KEY,
        value=value,
        snapshot=snapshot,
        observation_id=f"observation-{suffix}",
        revision_id=f"revision-{suffix}",
        source_record_id=f"source-record-{suffix}",
        source_manifest_id=f"source-manifest-{suffix}",
        raw_partition_sha256=("E" if snapshot == PRIOR else "F") * 64,
        retrieval_time=NOW,
        comparison_eligible=True,
    )


@settings(
    max_examples=75,
    deadline=None,
    suppress_health_check=(HealthCheck.too_slow,),
)
@given(
    prior_integer=st.integers(min_value=1, max_value=10**9),
    revision_basis_points=st.integers(min_value=1, max_value=250),
)
def test_changed_record_ratio_and_strict_one_percent_boundary_are_exact(
    prior_integer: int,
    revision_basis_points: int,
) -> None:
    prior = Decimal(prior_integer)
    later = prior * Decimal(10_000 + revision_basis_points) / Decimal(10_000)
    result = compare_revision_values(
        (_value(PRIOR, prior, "prior"),),
        (_value(LATER, later, "later"),),
        prior_snapshot=PRIOR,
        later_snapshot=LATER,
        comparison_window=WINDOW,
        structural_changes=(),
    )

    expected_ratio = Fraction(revision_basis_points, 10_000)
    record_ratio = result.records[0].absolute_revision_ratio
    assert record_ratio is not None
    assert record_ratio.as_fraction() == expected_ratio
    aggregate = next(
        item for item in result.numeric_statistics if item.scope is NumericScope.AGGREGATE
    )
    assert aggregate.denominator_count == 1
    assert aggregate.mean_absolute_revision_ratio is not None
    assert aggregate.mean_absolute_revision_ratio.as_fraction() == expected_ratio
    assert aggregate.max_absolute_revision_ratio == aggregate.mean_absolute_revision_ratio
    assert result.result_state is RevisionResultState.REVISION_OBSERVED_OUTPUT_STABLE
    assert result.numeric_annotation is (
        NumericAnnotation.USER_NUMERIC_TOLERANCE_MET
        if revision_basis_points < 100
        else NumericAnnotation.USER_NUMERIC_REVIEW_REQUIRED
    )
