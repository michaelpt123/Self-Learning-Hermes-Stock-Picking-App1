"""Paired Phase 4 baseline recomputation over the frozen revision window.

This module deliberately accepts already verified, session-aligned silver inputs.  It
never selects a received vintage, merges vintages, reads raw evidence, or includes an
incremental-extension session.  Both sides are recomputed independently with the one
frozen Phase 4 analytical policy and then compared with deterministic machine-exact
representations.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import Final

from mrie.errors import MrieError
from mrie.gold.compute import BaselineTables, compute_baseline
from mrie.gold.inputs import GoldInputs
from mrie.gold.policy import Phase4Policy
from mrie.revision.compare import compare_revision_values
from mrie.revision.contract import (
    Phase4RevisionComparisonContract,
    validate_contract_against_policy,
)
from mrie.revision.models import (
    RevisionComparisonResult,
    RevisionValue,
    SilverIdentityState,
    SnapshotLineage,
    StructuralChange,
    StructuralChangeKind,
)
from mrie.revision.values import (
    REQUIRED_REVISION_FIELDS,
    SPARSE_REVISION_FIELDS,
    ReconciledRevisionValues,
    canonical_revision_field_semantics,
)
from mrie.silver.manifests import SilverSnapshotManifest, canonical_silver_manifest_bytes
from mrie.sources.calendar import xnys_sessions
from mrie.sources.universe import CORE_UNIVERSE_SYMBOLS

PAIRED_BASELINE_VERSION: Final[str] = "mrie.phase4_paired_baseline.v1"
_LEADER_STATES: Final[frozenset[str]] = frozenset({"LEADING", "CO_LEADING"})

_RANK_FIELDS: Final[tuple[str, ...]] = ("session_date", "symbol", "rank")
_STATE_FIELDS: Final[tuple[str, ...]] = (
    "session_index",
    "session_date",
    "symbol",
    "rank",
    "composite",
    "entry_condition",
    "exit_condition",
    "run_length",
    "underlying_state",
    "reported_state",
    "first_observed_session_date",
    "confirmed_session_date",
)
_THRESHOLD_FIELDS: Final[tuple[str, ...]] = (
    "session_date",
    "symbol",
    "measure",
    "lookback",
    "status",
    "value",
)
_EPISODE_FIELDS: Final[tuple[str, ...]] = (
    "episode_id",
    "symbol",
    "first_observed_session_date",
    "confirmed_session_date",
    "end_session_date",
    "duration_sessions",
    "termination_reason",
    "states",
    "mean_volume_participation",
    "sector_log_return",
    "benchmark_relative_log_return",
)
_HANDOFF_FIELDS: Final[tuple[str, ...]] = (
    "predecessor_episode_id",
    "successor_episode_id",
    "predecessor_symbol",
    "successor_symbol",
    "overlap_sessions",
    "lag_sessions",
    "predecessor_reference",
    "reference_gap_sessions",
)


class PairedBaselineError(MrieError):
    """Raised when paired structural analysis cannot make a complete comparison."""


def _require_row_fields(row: Mapping[str, object], fields: tuple[str, ...], *, label: str) -> None:
    missing = tuple(field for field in fields if field not in row)
    if missing:
        raise PairedBaselineError(f"{label} output lacks required field(s): {', '.join(missing)}.")


@dataclass(frozen=True, slots=True)
class PairedBaselineComparison:
    """Complete paired baseline tables and their deterministic output differences."""

    schema_version: str
    contract_id: str
    common_session_count: int
    prior: BaselineTables
    later: BaselineTables
    structural_changes: tuple[StructuralChange, ...]


@dataclass(frozen=True, slots=True)
class BoundRevisionComparison:
    """A revision comparison bound to its independently recomputed baselines."""

    paired: PairedBaselineComparison
    result: RevisionComparisonResult

    def __post_init__(self) -> None:
        if self.result.structural_changes != self.paired.structural_changes:
            raise PairedBaselineError(
                "Revision comparison structural evidence is not bound to its paired baseline."
            )


def _is_admitted_raw_only_reported_zero(value: RevisionValue) -> bool:
    """Recognize the sole ineligible value state that remains comparison evidence."""
    return (
        value.silver_identity_state is SilverIdentityState.RAW_ONLY_REPORTED_ZERO
        and value.key.field_name == "distribution.cash_per_share"
        and value.canonical_decimal == "0"
        and value.observation_id is None
        and value.revision_id is None
        and not value.comparison_eligible
        and value.ineligibility_reason == "RAW_REPORTED_ZERO_WITHOUT_SILVER_OBSERVATION"
    )


def _canonical_atom(value: object) -> object:
    """Return a JSON-safe, type-explicit, machine-exact representation."""
    if value is None:
        return {"type": "null"}
    if type(value) is bool:
        return {"type": "bool", "value": value}
    if type(value) is int:
        return {"type": "int", "value": str(value)}
    if type(value) is float:
        if not math.isfinite(value):
            raise PairedBaselineError("A governed output contains a non-finite float.")
        return {"type": "float64", "value": value.hex()}
    if type(value) is str:
        return {"type": "string", "value": value}
    if type(value) is date:
        return {"type": "date", "value": value.isoformat()}
    if type(value) is datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise PairedBaselineError("A governed output contains a naive datetime.")
        return {"type": "datetime", "value": value.isoformat()}
    if isinstance(value, Enum):
        return {"type": "enum", "value": str(value.value)}
    if isinstance(value, Mapping):
        return {
            "type": "mapping",
            "value": [
                [str(key), _canonical_atom(item)]
                for key, item in sorted(value.items(), key=lambda pair: str(pair[0]))
            ],
        }
    if isinstance(value, (tuple, list)):
        return {"type": "sequence", "value": [_canonical_atom(item) for item in value]}
    raise PairedBaselineError(
        f"A governed output has an unsupported canonical type: {type(value).__name__}."
    )


def canonical_output_value(value: object | None) -> str | None:
    """Serialize one output value canonically; preserve absence as a nullable side."""
    if value is None:
        return None
    return json.dumps(
        _canonical_atom(value),
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    )


def _change(
    kind: StructuralChangeKind,
    output_identity: str,
    prior: object | None,
    later: object | None,
) -> StructuralChange | None:
    prior_value = canonical_output_value(prior)
    later_value = canonical_output_value(later)
    if prior_value == later_value:
        return None
    return StructuralChange.create(
        kind=kind,
        output_identity=output_identity,
        prior_value=prior_value,
        later_value=later_value,
    )


def _index_rows(
    rows: Iterable[dict[str, object]],
    *,
    fields: tuple[str, ...],
    label: str,
) -> dict[tuple[object, ...], dict[str, object]]:
    indexed: dict[tuple[object, ...], dict[str, object]] = {}
    for row in rows:
        try:
            key = tuple(row[field] for field in fields)
        except KeyError as exc:
            raise PairedBaselineError(
                f"{label} output lacks required key field {exc.args[0]}."
            ) from exc
        if key in indexed:
            raise PairedBaselineError(f"{label} output contains a duplicate deterministic key.")
        indexed[key] = row
    return indexed


def _paired_keys[KeyT: tuple[object, ...]](
    prior: Mapping[KeyT, object],
    later: Mapping[KeyT, object],
) -> tuple[KeyT, ...]:
    return tuple(sorted(prior.keys() | later.keys(), key=lambda key: tuple(map(str, key))))


def _row_field_changes(
    *,
    prior_rows: Iterable[dict[str, object]],
    later_rows: Iterable[dict[str, object]],
    key_fields: tuple[str, ...],
    compared_fields: tuple[tuple[str, StructuralChangeKind], ...],
    identity_prefix: str,
) -> list[StructuralChange]:
    prior = _index_rows(prior_rows, fields=key_fields, label=f"prior {identity_prefix}")
    later = _index_rows(later_rows, fields=key_fields, label=f"later {identity_prefix}")
    changes: list[StructuralChange] = []
    for key in _paired_keys(prior, later):
        prior_row = prior.get(key)
        later_row = later.get(key)
        key_text = ".".join(str(item) for item in key)
        for field, kind in compared_fields:
            if prior_row is None or later_row is None:
                raise PairedBaselineError(
                    f"{identity_prefix} output lacks a paired row for {key_text}."
                )
            _require_row_fields(prior_row, (field,), label=f"prior {identity_prefix}")
            _require_row_fields(later_row, (field,), label=f"later {identity_prefix}")
            before = prior_row[field]
            after = later_row[field]
            change = _change(kind, f"{identity_prefix}.{key_text}.{field}", before, after)
            if change is not None:
                changes.append(change)
    return changes


def _episode_slots(rows: Sequence[dict[str, object]]) -> dict[tuple[str, int], dict[str, object]]:
    by_symbol: dict[str, list[dict[str, object]]] = defaultdict(list)
    for row in rows:
        _require_row_fields(row, _EPISODE_FIELDS, label="episode")
        try:
            symbol = str(row["symbol"])
            str(row["episode_id"])
            str(row["confirmed_session_date"])
        except KeyError as exc:
            raise PairedBaselineError(
                f"Episode output lacks required field {exc.args[0]}."
            ) from exc
        by_symbol[symbol].append(row)
    indexed: dict[tuple[str, int], dict[str, object]] = {}
    for symbol, items in by_symbol.items():
        ordered = sorted(
            items,
            key=lambda row: (
                str(row["confirmed_session_date"]),
                str(row["end_session_date"]),
                str(row["episode_id"]),
            ),
        )
        for ordinal, row in enumerate(ordered, start=1):
            indexed[(symbol, ordinal)] = row
    return indexed


def _episode_changes(
    prior_rows: Sequence[dict[str, object]], later_rows: Sequence[dict[str, object]]
) -> list[StructuralChange]:
    prior = _episode_slots(prior_rows)
    later = _episode_slots(later_rows)
    changes: list[StructuralChange] = []
    for symbol, ordinal in _paired_keys(prior, later):
        before = prior.get((str(symbol), int(ordinal)))
        after = later.get((str(symbol), int(ordinal)))
        prefix = f"episode.{symbol}.{ordinal}"
        if before is None or after is None:
            change = _change(StructuralChangeKind.EPISODE, prefix, before, after)
            assert change is not None
            changes.append(change)
            continue
        comparisons = (
            ("episode_id", StructuralChangeKind.EPISODE),
            ("first_observed_session_date", StructuralChangeKind.ENTRY_DATE),
            ("confirmed_session_date", StructuralChangeKind.ENTRY_DATE),
            ("end_session_date", StructuralChangeKind.EXIT_DATE),
            ("duration_sessions", StructuralChangeKind.DURATION),
            ("termination_reason", StructuralChangeKind.EPISODE),
            ("states", StructuralChangeKind.EPISODE),
            ("mean_volume_participation", StructuralChangeKind.REPORT_VALUE),
            ("sector_log_return", StructuralChangeKind.ABSOLUTE_RETURN),
            ("benchmark_relative_log_return", StructuralChangeKind.SPY_RELATIVE_RETURN),
        )
        for field, kind in comparisons:
            if field not in before or field not in after:
                raise PairedBaselineError(
                    f"A paired episode lacks required report field {field!r}."
                )
            change = _change(kind, f"{prefix}.{field}", before.get(field), after.get(field))
            if change is not None:
                changes.append(change)
    return changes


def _handoff_slots(
    rows: Sequence[dict[str, object]],
) -> dict[tuple[str, str, int], dict[str, object]]:
    grouped: dict[tuple[str, str], list[dict[str, object]]] = defaultdict(list)
    for row in rows:
        _require_row_fields(row, _HANDOFF_FIELDS, label="handoff")
        try:
            key = (str(row["predecessor_symbol"]), str(row["successor_symbol"]))
        except KeyError as exc:
            raise PairedBaselineError(
                f"Handoff output lacks required field {exc.args[0]}."
            ) from exc
        grouped[key].append(row)
    indexed: dict[tuple[str, str, int], dict[str, object]] = {}
    for (predecessor, successor), items in grouped.items():
        ordered = sorted(
            items,
            key=lambda row: (
                str(row.get("predecessor_episode_id")),
                str(row.get("successor_episode_id")),
                canonical_output_value(row) or "",
            ),
        )
        for ordinal, row in enumerate(ordered, start=1):
            indexed[(predecessor, successor, ordinal)] = row
    return indexed


def _handoff_changes(
    prior_rows: Sequence[dict[str, object]], later_rows: Sequence[dict[str, object]]
) -> list[StructuralChange]:
    prior = _handoff_slots(prior_rows)
    later = _handoff_slots(later_rows)
    changes: list[StructuralChange] = []
    for predecessor, successor, ordinal in _paired_keys(prior, later):
        before = prior.get((str(predecessor), str(successor), int(ordinal)))
        after = later.get((str(predecessor), str(successor), int(ordinal)))
        change = _change(
            StructuralChangeKind.HANDOFF,
            f"handoff.{predecessor}.{successor}.{ordinal}",
            before,
            after,
        )
        if change is not None:
            changes.append(change)
    return changes


def _as_of_states(
    rows: Sequence[dict[str, object]], policy: Phase4Policy, *, label: str
) -> tuple[date, dict[str, dict[str, object]]]:
    last_index = policy.calendar.session_count - 1
    selected = [row for row in rows if row["session_index"] == last_index]
    indexed = _index_rows(selected, fields=("symbol",), label=f"{label} as-of state")
    as_of = date.fromisoformat(policy.calendar.last_session)
    return as_of, {str(key[0]): row for key, row in indexed.items()}


def _report_classification(
    states: Mapping[str, dict[str, object]], policy: Phase4Policy
) -> dict[str, tuple[str, ...]]:
    strengthening: list[str] = []
    weakening: list[str] = []
    classification = policy.report_classification
    for symbol in policy.universe.ranked_sectors:
        state = states[symbol]
        rank_value = state.get("rank")
        rank = None if rank_value is None else int(str(rank_value))
        reported = str(state.get("reported_state"))
        if reported in classification.strengthening_states or (
            rank is not None and rank <= classification.strengthening_rank_max
        ):
            strengthening.append(symbol)
        if reported in classification.weakening_states or (
            rank is not None and rank >= classification.weakening_rank_min
        ):
            weakening.append(symbol)
    return {"strengthening": tuple(strengthening), "weakening": tuple(weakening)}


def _expected_policy_sessions(policy: Phase4Policy) -> tuple[date, ...]:
    sessions = tuple(
        item.session_date
        for item in xnys_sessions(
            date.fromisoformat(policy.calendar.first_session),
            date.fromisoformat(policy.calendar.last_session),
        )
    )
    if len(sessions) != policy.calendar.session_count:
        raise PairedBaselineError("The governed calendar no longer yields the frozen sessions.")
    return sessions


def _validate_baseline_output(
    tables: BaselineTables,
    policy: Phase4Policy,
    *,
    label: str,
) -> tuple[date, ...]:
    sessions = _expected_policy_sessions(policy)
    rank_index = _index_rows(
        tables.ranks,
        fields=("session_date", "symbol"),
        label=f"{label} rank",
    )
    state_index = _index_rows(
        tables.states,
        fields=("session_date", "symbol"),
        label=f"{label} state",
    )
    expected_ranked = {
        (session, symbol) for session in sessions for symbol in policy.universe.ranked_sectors
    }
    if set(rank_index) != expected_ranked or set(state_index) != expected_ranked:
        raise PairedBaselineError(
            f"{label} baseline is incomplete: it lacks per-session ranked-sector output."
        )
    for row in tables.ranks:
        _require_row_fields(row, _RANK_FIELDS, label=f"{label} rank")
    for row in tables.states:
        _require_row_fields(row, _STATE_FIELDS, label=f"{label} state")
    expected_indices = {session: index for index, session in enumerate(sessions)}
    for row in tables.states:
        session_date = row.get("session_date")
        session_index = row.get("session_index")
        if (
            type(session_date) is not date
            or type(session_index) is not int
            or expected_indices.get(session_date) != session_index
        ):
            raise PairedBaselineError(f"{label} baseline has an invalid session index.")
    confirmations = _index_rows(
        (row for row in tables.measures if row.get("measure") == "volume.participation_confirms"),
        fields=("session_date", "symbol", "lookback"),
        label=f"{label} volume confirmation",
    )
    expected_confirmations = {
        (session, symbol, policy.measures.volume_participation.numerator_sessions)
        for session in sessions
        for symbol in policy.all_symbols
    }
    if set(confirmations) != expected_confirmations:
        raise PairedBaselineError(f"{label} baseline lacks complete per-session threshold output.")
    for row in confirmations.values():
        _require_row_fields(row, _THRESHOLD_FIELDS, label=f"{label} volume confirmation")
    if (
        tables.first_evaluable_session_index
        != policy.measures.warm_up.first_evaluable_session_index
    ):
        raise PairedBaselineError(f"{label} baseline warm-up differs from the frozen policy.")
    expected_evaluable = len(sessions) - policy.measures.warm_up.first_evaluable_session_index
    if tables.evaluable_session_count != expected_evaluable:
        raise PairedBaselineError(
            f"{label} baseline evaluable-session count differs from the frozen policy."
        )
    return sessions


def _reported_return_changes(
    prior: BaselineTables,
    later: BaselineTables,
    policy: Phase4Policy,
    as_of: date,
) -> list[StructuralChange]:
    def is_reported_return(row: Mapping[str, object]) -> bool:
        measure = row.get("measure")
        symbol = str(row.get("symbol"))
        return row.get("session_date") == as_of and (
            measure == "return.log"
            or (measure == "relative_strength.log" and symbol in policy.universe.ranked_sectors)
        )

    prior_index = _index_rows(
        (row for row in prior.measures if is_reported_return(row)),
        fields=("session_date", "symbol", "measure", "lookback"),
        label="prior reported return",
    )
    later_index = _index_rows(
        (row for row in later.measures if is_reported_return(row)),
        fields=("session_date", "symbol", "measure", "lookback"),
        label="later reported return",
    )
    expected = {
        (as_of, symbol, measure, lookback)
        for measure, symbols in (
            ("return.log", policy.all_symbols),
            ("relative_strength.log", policy.universe.ranked_sectors),
        )
        for symbol in symbols
        for lookback in policy.measures.lookbacks_sessions
    }
    if set(prior_index) != expected or set(later_index) != expected:
        raise PairedBaselineError("A paired baseline lacks complete reported as-of returns.")
    changes: list[StructuralChange] = []
    for key in sorted(expected, key=lambda item: tuple(map(str, item))):
        before = prior_index[key]
        after = later_index[key]
        _require_row_fields(before, ("status", "value"), label="prior reported return")
        _require_row_fields(after, ("status", "value"), label="later reported return")
        measure = str(key[2])
        kind = (
            StructuralChangeKind.ABSOLUTE_RETURN
            if measure == "return.log"
            else StructuralChangeKind.SPY_RELATIVE_RETURN
        )
        change = _change(
            kind,
            f"reported-return.{key[0]}.{key[1]}.{measure}.{key[3]}",
            {"status": before["status"], "value": before["value"]},
            {"status": after["status"], "value": after["value"]},
        )
        if change is not None:
            changes.append(change)
    return changes


def _reported_display_value_changes(
    prior: BaselineTables,
    later: BaselineTables,
    policy: Phase4Policy,
    as_of: date,
) -> list[StructuralChange]:
    """Capture numeric values rendered by the Research Slice 1 report."""
    expected_state_keys = {(as_of, symbol) for symbol in policy.universe.ranked_sectors}
    prior_states = _index_rows(
        (
            row
            for row in prior.states
            if row.get("session_date") == as_of
            and str(row.get("symbol")) in policy.universe.ranked_sectors
        ),
        fields=("session_date", "symbol"),
        label="prior reported state value",
    )
    later_states = _index_rows(
        (
            row
            for row in later.states
            if row.get("session_date") == as_of
            and str(row.get("symbol")) in policy.universe.ranked_sectors
        ),
        fields=("session_date", "symbol"),
        label="later reported state value",
    )
    if set(prior_states) != expected_state_keys or set(later_states) != expected_state_keys:
        raise PairedBaselineError("A paired baseline lacks complete reported as-of state values.")

    changes: list[StructuralChange] = []
    for state_key in sorted(expected_state_keys, key=lambda item: tuple(map(str, item))):
        before = prior_states[state_key]
        after = later_states[state_key]
        if "composite" not in before or "composite" not in after:
            raise PairedBaselineError("A paired baseline lacks a reported as-of composite value.")
        change = _change(
            StructuralChangeKind.REPORT_VALUE,
            f"reported-value.{state_key[0]}.{state_key[1]}.composite",
            before["composite"],
            after["composite"],
        )
        if change is not None:
            changes.append(change)

    volume_lookback = policy.measures.volume_participation.numerator_sessions

    def is_reported_volume_participation(row: Mapping[str, object]) -> bool:
        return (
            row.get("session_date") == as_of
            and row.get("measure") == "volume.participation"
            and row.get("lookback") == volume_lookback
            and str(row.get("symbol")) in policy.all_symbols
        )

    prior_volume = _index_rows(
        (row for row in prior.measures if is_reported_volume_participation(row)),
        fields=("session_date", "symbol", "measure", "lookback"),
        label="prior reported volume participation",
    )
    later_volume = _index_rows(
        (row for row in later.measures if is_reported_volume_participation(row)),
        fields=("session_date", "symbol", "measure", "lookback"),
        label="later reported volume participation",
    )
    expected_volume_keys = {
        (as_of, symbol, "volume.participation", volume_lookback) for symbol in policy.all_symbols
    }
    if set(prior_volume) != expected_volume_keys or set(later_volume) != expected_volume_keys:
        raise PairedBaselineError(
            "A paired baseline lacks complete reported as-of volume participation."
        )
    for volume_key in sorted(expected_volume_keys, key=lambda item: tuple(map(str, item))):
        before = prior_volume[volume_key]
        after = later_volume[volume_key]
        if any(field not in before or field not in after for field in ("status", "value")):
            raise PairedBaselineError(
                "A paired baseline lacks a reported as-of volume participation value."
            )
        change = _change(
            StructuralChangeKind.REPORT_VALUE,
            (f"reported-value.{volume_key[0]}.{volume_key[1]}.{volume_key[2]}.{volume_key[3]}"),
            {"status": before["status"], "value": before["value"]},
            {"status": after["status"], "value": after["value"]},
        )
        if change is not None:
            changes.append(change)
    return changes


def derive_structural_changes(
    prior: BaselineTables,
    later: BaselineTables,
    policy: Phase4Policy,
) -> tuple[StructuralChange, ...]:
    """Compare every governed structural output over already common-window tables."""
    _validate_baseline_output(prior, policy, label="prior")
    _validate_baseline_output(later, policy, label="later")
    changes: list[StructuralChange] = []
    changes.extend(
        _row_field_changes(
            prior_rows=prior.ranks,
            later_rows=later.ranks,
            key_fields=("session_date", "symbol"),
            compared_fields=(("rank", StructuralChangeKind.SECTOR_RANK),),
            identity_prefix="rank",
        )
    )

    def confirmation(rows: Iterable[dict[str, object]]) -> Iterable[dict[str, object]]:
        return (row for row in rows if row.get("measure") == "volume.participation_confirms")

    changes.extend(
        _row_field_changes(
            prior_rows=confirmation(prior.measures),
            later_rows=confirmation(later.measures),
            key_fields=("session_date", "symbol", "lookback"),
            compared_fields=(
                ("status", StructuralChangeKind.THRESHOLD_RESULT),
                ("value", StructuralChangeKind.THRESHOLD_RESULT),
            ),
            identity_prefix="volume-confirmation",
        )
    )
    changes.extend(
        _row_field_changes(
            prior_rows=prior.states,
            later_rows=later.states,
            key_fields=("session_date", "symbol"),
            compared_fields=(
                ("entry_condition", StructuralChangeKind.THRESHOLD_RESULT),
                ("exit_condition", StructuralChangeKind.THRESHOLD_RESULT),
                ("run_length", StructuralChangeKind.THRESHOLD_RESULT),
                ("underlying_state", StructuralChangeKind.LEADERSHIP_STATE),
                ("reported_state", StructuralChangeKind.LEADERSHIP_STATE),
                ("first_observed_session_date", StructuralChangeKind.ENTRY_DATE),
                ("confirmed_session_date", StructuralChangeKind.ENTRY_DATE),
            ),
            identity_prefix="leadership",
        )
    )
    changes.extend(_episode_changes(prior.episodes, later.episodes))
    changes.extend(_handoff_changes(prior.handoffs, later.handoffs))

    prior_date, prior_as_of = _as_of_states(prior.states, policy, label="prior")
    later_date, later_as_of = _as_of_states(later.states, policy, label="later")
    assert prior_date == later_date
    prior_leaders = tuple(
        symbol
        for symbol in policy.universe.ranked_sectors
        if str(prior_as_of[symbol].get("reported_state")) in _LEADER_STATES
    )
    later_leaders = tuple(
        symbol
        for symbol in policy.universe.ranked_sectors
        if str(later_as_of[symbol].get("reported_state")) in _LEADER_STATES
    )
    leader_change = _change(
        StructuralChangeKind.AS_OF_LEADER_SET,
        f"as-of-leaders.{prior_date.isoformat()}",
        prior_leaders,
        later_leaders,
    )
    if leader_change is not None:
        changes.append(leader_change)
    report_change = _change(
        StructuralChangeKind.REPORT_CLASSIFICATION,
        f"report-classification.{prior_date.isoformat()}",
        _report_classification(prior_as_of, policy),
        _report_classification(later_as_of, policy),
    )
    if report_change is not None:
        changes.append(report_change)
    changes.extend(_reported_return_changes(prior, later, policy, prior_date))
    changes.extend(_reported_display_value_changes(prior, later, policy, prior_date))

    ordered = tuple(sorted(changes, key=lambda item: item.structural_change_id))
    if len({change.structural_change_id for change in ordered}) != len(ordered):
        raise PairedBaselineError("Paired comparison produced duplicate structural identities.")
    return ordered


def _validate_manifest_lineage(
    inputs: GoldInputs,
    expected: SnapshotLineage,
    policy: Phase4Policy,
    *,
    label: str,
) -> None:
    manifest = inputs.silver_manifest
    if not isinstance(manifest, SilverSnapshotManifest):
        raise PairedBaselineError(f"{label} silver manifest is not a validated manifest.")
    manifest_sha256 = hashlib.sha256(canonical_silver_manifest_bytes(manifest)).hexdigest().upper()
    if (
        inputs.silver_snapshot_id != expected.silver_snapshot_id
        or inputs.silver_manifest_sha256 != expected.silver_snapshot_manifest_sha256
        or inputs.silver_manifest_sha256 != manifest_sha256
        or manifest.snapshot_id != expected.silver_snapshot_id
        or manifest.parent_snapshot_id != expected.raw_snapshot_id
        or manifest.parent_snapshot_manifest_sha256 != expected.raw_snapshot_manifest_sha256
    ):
        raise PairedBaselineError(f"{label} input lineage differs from the comparison contract.")
    if (
        manifest.transformation_version != policy.inputs.silver_transformation_version
        or manifest.universe_version_id != policy.universe.version_id
        or manifest.admission_labels != policy.inputs.admission_labels
        or manifest.publication_status != "COMPLETE"
    ):
        raise PairedBaselineError(f"{label} silver semantics differ from the frozen policy.")
    manifest_max_availability = max(
        partition.max_availability_time for partition in manifest.partitions
    )
    if inputs.max_availability_time != manifest_max_availability:
        raise PairedBaselineError(
            f"{label} input availability does not reconcile to its silver manifest."
        )
    if manifest.decision_eligible_at < inputs.max_availability_time:
        raise PairedBaselineError(
            f"{label} decision eligibility precedes received input availability."
        )


def _prepare_common_input(
    inputs: GoldInputs,
    policy: Phase4Policy,
    expected_sessions: tuple[date, ...],
    *,
    label: str,
    allow_extension: bool,
) -> GoldInputs:
    common_count = len(expected_sessions)
    if (
        len(inputs.session_dates) < common_count
        or inputs.session_dates[:common_count] != expected_sessions
    ):
        raise PairedBaselineError(
            f"{label} input is not the exact frozen 400-session comparison window."
        )
    extension_sessions = inputs.session_dates[common_count:]
    if extension_sessions and not allow_extension:
        raise PairedBaselineError("The prior vintage cannot contain extension sessions.")
    if extension_sessions and (
        tuple(sorted(set(extension_sessions))) != extension_sessions
        or extension_sessions[0] <= expected_sessions[-1]
    ):
        raise PairedBaselineError(f"{label} input has an invalid extension-session sequence.")
    expected_symbols = set(CORE_UNIVERSE_SYMBOLS)
    if policy.all_symbols != CORE_UNIVERSE_SYMBOLS:
        raise PairedBaselineError("The frozen policy no longer binds the exact core-19 universe.")
    if set(inputs.prices) != expected_symbols or set(inputs.volumes) != expected_symbols:
        raise PairedBaselineError(f"{label} input lacks the exact core-19 field coverage.")
    for symbol in CORE_UNIVERSE_SYMBOLS:
        prices = inputs.prices[symbol]
        volumes = inputs.volumes[symbol]
        if len(prices) != len(inputs.session_dates) or len(volumes) != len(inputs.session_dates):
            raise PairedBaselineError(
                f"{label} input {symbol} is not aligned to every comparison session."
            )
        if any(
            type(value) is not float or not math.isfinite(value) or value <= 0 for value in prices
        ):
            raise PairedBaselineError(f"{label} input {symbol} has an invalid adjusted close.")
        if any(
            type(value) is not float or not math.isfinite(value) or value < 0 for value in volumes
        ):
            raise PairedBaselineError(f"{label} input {symbol} has an invalid volume.")
    availability = inputs.max_availability_time
    if availability.tzinfo is None or availability.utcoffset() is None:
        raise PairedBaselineError(f"{label} input has a naive availability time.")
    return replace(
        inputs,
        session_dates=expected_sessions,
        prices={symbol: inputs.prices[symbol][:common_count] for symbol in CORE_UNIVERSE_SYMBOLS},
        volumes={symbol: inputs.volumes[symbol][:common_count] for symbol in CORE_UNIVERSE_SYMBOLS},
    )


def _validate_revision_value_input_binding(
    inputs: GoldInputs,
    evidence: ReconciledRevisionValues,
    policy: Phase4Policy,
    expected_snapshot: SnapshotLineage,
    *,
    label: str,
) -> None:
    """Prove that paired float inputs came from the same exact revision companions."""
    if evidence.snapshot != expected_snapshot:
        raise PairedBaselineError(
            f"{label} revision evidence does not match the frozen contract snapshot."
        )
    if any(value.snapshot != evidence.snapshot for value in evidence.values):
        raise PairedBaselineError(f"{label} revision evidence contains a foreign snapshot lineage.")
    if len(inputs.silver_manifest.partitions) != 1:
        raise PairedBaselineError(
            f"{label} paired input must contain exactly one silver partition."
        )
    if evidence.silver_partition_sha256 != inputs.silver_manifest.partitions[0].sha256:
        raise PairedBaselineError(
            f"{label} revision evidence is bound to a different silver partition."
        )
    if evidence.instrument_symbols != CORE_UNIVERSE_SYMBOLS:
        raise PairedBaselineError(
            f"{label} revision evidence is not the exact ordered core-19 universe."
        )
    if evidence.session_dates != inputs.session_dates:
        raise PairedBaselineError(
            f"{label} revision evidence session metadata differs from its silver input."
        )
    if evidence.source_manifest_ids != inputs.silver_manifest.source_manifest_ids:
        raise PairedBaselineError(
            f"{label} revision evidence source manifests differ from its silver input."
        )
    if not evidence.sparse_presence_verified:
        raise PairedBaselineError(
            f"{label} revision evidence lacks exact raw sparse-event presence."
        )

    price_field = policy.inputs.price_field
    volume_field = policy.inputs.volume_field
    if (
        price_field != "price.adjusted_close"
        or policy.inputs.price_basis != "TOTAL_RETURN_ADJUSTED"
        or volume_field != "volume.shares"
    ):
        raise PairedBaselineError(
            "The paired revision binder does not recognize the frozen input semantics."
        )
    expected_semantics = canonical_revision_field_semantics()
    if tuple(field for field, semantics in expected_semantics.items() if semantics[3]) != (
        REQUIRED_REVISION_FIELDS
    ):
        raise PairedBaselineError("The canonical revision field registry is inconsistent.")

    indexed: dict[tuple[str, date, str], RevisionValue] = {}
    valid_instrument_ids = {
        f"{symbol}:{inputs.silver_manifest.universe_version_id}" for symbol in CORE_UNIVERSE_SYMBOLS
    }
    valid_sessions = set(inputs.session_dates)
    valid_sources = set(inputs.silver_manifest.source_manifest_ids)
    min_availability = min(
        partition.min_availability_time for partition in inputs.silver_manifest.partitions
    )
    max_availability = max(
        partition.max_availability_time for partition in inputs.silver_manifest.partitions
    )
    for value in evidence.values:
        key = value.key
        semantics = expected_semantics.get(key.field_name)
        if semantics is None:
            raise PairedBaselineError(f"{label} revision evidence contains an unknown field.")
        if key.instrument_version_id not in valid_instrument_ids:
            raise PairedBaselineError(f"{label} revision evidence contains a foreign instrument.")
        if key.session_date not in valid_sessions:
            raise PairedBaselineError(f"{label} revision evidence contains a foreign session.")
        identity = (key.instrument_version_id, key.session_date, key.field_name)
        if identity in indexed:
            raise PairedBaselineError(
                f"{label} revision evidence duplicates a required paired input."
            )
        expected_basis, expected_unit, expected_currency, _ = semantics
        if (
            key.price_basis != expected_basis
            or key.unit != expected_unit
            or key.currency != expected_currency
        ):
            raise PairedBaselineError(
                f"{label} revision evidence has invalid paired input semantics."
            )
        if not value.comparison_eligible and not _is_admitted_raw_only_reported_zero(value):
            raise PairedBaselineError(
                f"{label} revision evidence has invalid paired input semantics."
            )
        if value.source_manifest_id not in valid_sources:
            raise PairedBaselineError(
                f"{label} revision evidence contains a foreign source manifest."
            )
        if not min_availability <= value.retrieval_time <= max_availability:
            raise PairedBaselineError(
                f"{label} revision evidence retrieval time is outside silver availability."
            )
        indexed[identity] = value

    expected_required_identities = {
        (
            f"{symbol}:{inputs.silver_manifest.universe_version_id}",
            session_date,
            field_name,
        )
        for symbol in policy.all_symbols
        for session_date in inputs.session_dates
        for field_name in REQUIRED_REVISION_FIELDS
    }
    actual_required_identities = {
        identity for identity in indexed if identity[2] in REQUIRED_REVISION_FIELDS
    }
    if actual_required_identities != expected_required_identities:
        raise PairedBaselineError(
            f"{label} revision evidence lacks complete canonical core-19/session inputs."
        )
    if any(
        identity[2] not in SPARSE_REVISION_FIELDS
        for identity in set(indexed).difference(actual_required_identities)
    ):
        raise PairedBaselineError(f"{label} revision evidence contains a foreign canonical field.")

    series_by_field = {
        price_field: inputs.prices,
        volume_field: inputs.volumes,
    }
    for symbol in policy.all_symbols:
        instrument_version_id = f"{symbol}:{inputs.silver_manifest.universe_version_id}"
        for session_index, session_date in enumerate(inputs.session_dates):
            for field_name, series_by_symbol in series_by_field.items():
                try:
                    expected_value = float(series_by_symbol[symbol][session_index])
                except (IndexError, KeyError) as exc:
                    raise PairedBaselineError(
                        f"{label} paired input lacks a required {field_name} value."
                    ) from exc
                companion = indexed[(instrument_version_id, session_date, field_name)]
                companion_value = float(Decimal(companion.canonical_decimal))
                if expected_value.hex() != companion_value.hex():
                    raise PairedBaselineError(
                        f"{label} paired input is not bound to its revision companion."
                    )


def compare_paired_revision_values(
    prior_inputs: GoldInputs,
    later_inputs: GoldInputs,
    prior_evidence: ReconciledRevisionValues,
    later_evidence: ReconciledRevisionValues,
    policy: Phase4Policy,
    contract: Phase4RevisionComparisonContract,
) -> BoundRevisionComparison:
    """Recompute and compare through one contract-bound production boundary."""
    _validate_revision_value_input_binding(
        prior_inputs,
        prior_evidence,
        policy,
        contract.prior_snapshot,
        label="prior",
    )
    _validate_revision_value_input_binding(
        later_inputs,
        later_evidence,
        policy,
        contract.later_snapshot,
        label="later",
    )
    paired = recompute_paired_baselines(prior_inputs, later_inputs, policy, contract)
    result = compare_revision_values(
        prior_evidence.values,
        later_evidence.values,
        prior_snapshot=contract.prior_snapshot,
        later_snapshot=contract.later_snapshot,
        comparison_window=contract.comparison_window,
        structural_changes=paired.structural_changes,
        incomplete_input_fields=tuple(
            sorted(set(prior_evidence.incomplete_fields) | set(later_evidence.incomplete_fields))
        ),
    )
    return BoundRevisionComparison(paired=paired, result=result)


def recompute_paired_baselines(
    prior_inputs: GoldInputs,
    later_inputs: GoldInputs,
    policy: Phase4Policy,
    contract: Phase4RevisionComparisonContract,
) -> PairedBaselineComparison:
    """Validate, independently recompute, and structurally compare two received vintages."""
    validate_contract_against_policy(contract, policy, contract.baseline_policy_sha256)
    expected_sessions = _expected_policy_sessions(policy)
    prior_common = _prepare_common_input(
        prior_inputs,
        policy,
        expected_sessions,
        label="prior",
        allow_extension=False,
    )
    later_common = _prepare_common_input(
        later_inputs,
        policy,
        expected_sessions,
        label="later",
        allow_extension=True,
    )
    _validate_manifest_lineage(prior_inputs, contract.prior_snapshot, policy, label="prior")
    _validate_manifest_lineage(later_inputs, contract.later_snapshot, policy, label="later")
    if later_inputs.max_availability_time <= prior_inputs.max_availability_time:
        raise PairedBaselineError(
            "The later received vintage is not decision-eligible after the prior vintage."
        )
    if (
        later_inputs.silver_manifest.decision_eligible_at
        <= prior_inputs.silver_manifest.decision_eligible_at
    ):
        raise PairedBaselineError(
            "The later snapshot decision eligibility does not follow the prior snapshot."
        )

    prior = compute_baseline(prior_common, policy)
    later = compute_baseline(later_common, policy)
    structural_changes = derive_structural_changes(prior, later, policy)
    return PairedBaselineComparison(
        schema_version=PAIRED_BASELINE_VERSION,
        contract_id=contract.contract_id,
        common_session_count=len(expected_sessions),
        prior=prior,
        later=later,
        structural_changes=structural_changes,
    )
