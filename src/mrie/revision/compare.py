"""Pure, deterministic comparison of two complete received-vintage value sets."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Sequence

from mrie.revision.models import (
    CanonicalComparisonKey,
    ComparisonSide,
    ComparisonStatus,
    ComparisonWindow,
    ExactRatio,
    ExtensionRecord,
    NotComparableReason,
    RevisionComparisonError,
    RevisionComparisonRecord,
    RevisionComparisonResult,
    RevisionValue,
    SnapshotLineage,
    StructuralChange,
    canonical_decimal_fraction,
    canonical_fraction_decimal_text,
    derive_numeric_statistics,
)


def _group_values(
    values: Sequence[RevisionValue],
) -> dict[CanonicalComparisonKey, tuple[RevisionValue, ...]]:
    grouped: dict[CanonicalComparisonKey, list[RevisionValue]] = defaultdict(list)
    for value in values:
        grouped[value.key].append(value)
    return {
        key: tuple(sorted(items, key=lambda item: item.revision_value_id))
        for key, items in grouped.items()
    }


def _validate_inputs(
    values: Sequence[RevisionValue],
    *,
    expected: SnapshotLineage,
    window: ComparisonWindow,
    side: str,
) -> None:
    for value in values:
        if value.snapshot != expected:
            raise RevisionComparisonError(f"{side} value does not match its declared snapshot")
        if value.key.session_date < window.first_session:
            raise RevisionComparisonError(f"{side} value precedes the frozen comparison window")
        if side == "prior" and value.key.session_date > window.last_session:
            raise RevisionComparisonError("prior vintage cannot contain extension-window values")


def _side(values: tuple[RevisionValue, ...], expected: SnapshotLineage) -> ComparisonSide:
    if not values:
        return ComparisonSide.absent(expected)
    if len(values) == 1:
        return ComparisonSide.present(values[0], expected)
    return ComparisonSide.ambiguous(values, expected)


def _semantic_drift_keys(
    prior: dict[CanonicalComparisonKey, tuple[RevisionValue, ...]],
    later: dict[CanonicalComparisonKey, tuple[RevisionValue, ...]],
) -> frozenset[CanonicalComparisonKey]:
    prior_logical: dict[tuple[str, object, str], set[CanonicalComparisonKey]] = defaultdict(set)
    later_logical: dict[tuple[str, object, str], set[CanonicalComparisonKey]] = defaultdict(set)
    for key in prior:
        prior_logical[key.logical_key].add(key)
    for key in later:
        later_logical[key.logical_key].add(key)
    drift: set[CanonicalComparisonKey] = set()
    for logical_key in prior_logical.keys() & later_logical.keys():
        if prior_logical[logical_key] != later_logical[logical_key]:
            drift.update(prior_logical[logical_key])
            drift.update(later_logical[logical_key])
    return frozenset(drift)


def _not_comparable_reasons(
    prior: tuple[RevisionValue, ...],
    later: tuple[RevisionValue, ...],
    *,
    semantic_drift: bool,
) -> tuple[NotComparableReason, ...]:
    reasons: set[NotComparableReason] = set()
    if len(prior) > 1:
        reasons.add(NotComparableReason.DUPLICATE_PRIOR_KEY)
    if len(later) > 1:
        reasons.add(NotComparableReason.DUPLICATE_LATER_KEY)
    if semantic_drift:
        reasons.add(NotComparableReason.SEMANTIC_DRIFT)
    if len(prior) == 1 and not prior[0].comparison_eligible:
        reasons.add(NotComparableReason.PRIOR_INELIGIBLE)
    if len(later) == 1 and not later[0].comparison_eligible:
        reasons.add(NotComparableReason.LATER_INELIGIBLE)
    return tuple(sorted(reasons, key=str))


def _record_for_key(
    key: CanonicalComparisonKey,
    prior_values: tuple[RevisionValue, ...],
    later_values: tuple[RevisionValue, ...],
    *,
    prior_snapshot: SnapshotLineage,
    later_snapshot: SnapshotLineage,
    semantic_drift: bool,
) -> RevisionComparisonRecord:
    prior_side = _side(prior_values, prior_snapshot)
    later_side = _side(later_values, later_snapshot)
    absolute_difference = None
    if len(prior_values) == 1 and len(later_values) == 1:
        prior_fraction = canonical_decimal_fraction(prior_values[0].canonical_decimal)
        later_fraction = canonical_decimal_fraction(later_values[0].canonical_decimal)
        absolute_difference = canonical_fraction_decimal_text(abs(later_fraction - prior_fraction))
    reasons = _not_comparable_reasons(prior_values, later_values, semantic_drift=semantic_drift)
    if reasons:
        return RevisionComparisonRecord.create(
            key=key,
            status=ComparisonStatus.NOT_COMPARABLE,
            prior=prior_side,
            later=later_side,
            absolute_difference=absolute_difference,
            absolute_revision_ratio=None,
            not_comparable_reasons=reasons,
        )
    if not prior_values:
        return RevisionComparisonRecord.create(
            key=key,
            status=ComparisonStatus.ADDED_IN_LATER_VINTAGE,
            prior=prior_side,
            later=later_side,
            absolute_difference=None,
            absolute_revision_ratio=None,
            not_comparable_reasons=(),
        )
    if not later_values:
        return RevisionComparisonRecord.create(
            key=key,
            status=ComparisonStatus.OMITTED_IN_LATER_VINTAGE,
            prior=prior_side,
            later=later_side,
            absolute_difference=None,
            absolute_revision_ratio=None,
            not_comparable_reasons=(),
        )
    assert absolute_difference is not None
    prior_fraction = canonical_decimal_fraction(prior_values[0].canonical_decimal)
    later_fraction = canonical_decimal_fraction(later_values[0].canonical_decimal)
    if prior_fraction == later_fraction:
        return RevisionComparisonRecord.create(
            key=key,
            status=ComparisonStatus.UNCHANGED,
            prior=prior_side,
            later=later_side,
            absolute_difference="0",
            absolute_revision_ratio=None,
            not_comparable_reasons=(),
        )
    difference = abs(later_fraction - prior_fraction)
    ratio = None
    if prior_fraction != 0:
        ratio = ExactRatio.from_fraction(difference / abs(prior_fraction))
    return RevisionComparisonRecord.create(
        key=key,
        status=ComparisonStatus.CHANGED_IN_LATER_VINTAGE,
        prior=prior_side,
        later=later_side,
        absolute_difference=absolute_difference,
        absolute_revision_ratio=ratio,
        not_comparable_reasons=(),
    )


def _extension_records(
    later_values: Sequence[RevisionValue],
    *,
    later_snapshot: SnapshotLineage,
    window: ComparisonWindow,
) -> tuple[ExtensionRecord, ...]:
    extension = [value for value in later_values if value.key.session_date > window.last_session]
    grouped = _group_values(extension)
    logical: dict[tuple[str, object, str], set[CanonicalComparisonKey]] = defaultdict(set)
    for key in grouped:
        logical[key.logical_key].add(key)
    if any(len(keys) != 1 for keys in logical.values()):
        raise RevisionComparisonError("extension values contain ambiguous field semantics")
    if any(len(values) != 1 for values in grouped.values()):
        raise RevisionComparisonError("extension values contain a duplicate canonical key")
    try:
        return tuple(
            ExtensionRecord.create(
                key=key,
                later=ComparisonSide.present(grouped[key][0], later_snapshot),
            )
            for key in sorted(grouped, key=lambda item: item.sort_key)
        )
    except ValueError as exc:
        raise RevisionComparisonError("extension values contain ineligible evidence") from exc


def compare_revision_values(
    prior_values: Iterable[RevisionValue],
    later_values: Iterable[RevisionValue],
    *,
    prior_snapshot: SnapshotLineage,
    later_snapshot: SnapshotLineage,
    comparison_window: ComparisonWindow,
    structural_changes: Iterable[StructuralChange],
    incomplete_input_fields: Iterable[str] = (),
) -> RevisionComparisonResult:
    """Compare two immutable value sets over the common window and isolate extensions."""
    if prior_snapshot == later_snapshot:
        raise RevisionComparisonError("comparison requires two distinct received vintages")
    prior_sequence = tuple(prior_values)
    later_sequence = tuple(later_values)
    _validate_inputs(
        prior_sequence,
        expected=prior_snapshot,
        window=comparison_window,
        side="prior",
    )
    _validate_inputs(
        later_sequence,
        expected=later_snapshot,
        window=comparison_window,
        side="later",
    )
    prior_common = tuple(
        value for value in prior_sequence if comparison_window.contains(value.key.session_date)
    )
    later_common = tuple(
        value for value in later_sequence if comparison_window.contains(value.key.session_date)
    )
    prior_grouped = _group_values(prior_common)
    later_grouped = _group_values(later_common)
    drift_keys = _semantic_drift_keys(prior_grouped, later_grouped)
    union = sorted(prior_grouped.keys() | later_grouped.keys(), key=lambda key: key.sort_key)
    records = tuple(
        _record_for_key(
            key,
            prior_grouped.get(key, ()),
            later_grouped.get(key, ()),
            prior_snapshot=prior_snapshot,
            later_snapshot=later_snapshot,
            semantic_drift=key in drift_keys,
        )
        for key in union
    )
    extensions = _extension_records(
        later_sequence,
        later_snapshot=later_snapshot,
        window=comparison_window,
    )
    changes = tuple(sorted(tuple(structural_changes), key=lambda item: item.structural_change_id))
    if len({change.structural_change_id for change in changes}) != len(changes):
        raise RevisionComparisonError("structural change identities must be unique")
    numeric_statistics = derive_numeric_statistics(records)
    return RevisionComparisonResult.create(
        prior_snapshot=prior_snapshot,
        later_snapshot=later_snapshot,
        comparison_window=comparison_window,
        records=records,
        extensions=extensions,
        numeric_statistics=numeric_statistics,
        structural_changes=changes,
        incomplete_input_fields=tuple(incomplete_input_fields),
    )
