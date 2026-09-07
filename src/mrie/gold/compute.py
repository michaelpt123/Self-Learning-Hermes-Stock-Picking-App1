"""Deterministic computation of measures, ranks, states, episodes, and handoffs."""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import UTC, date, datetime, time
from typing import Final
from zoneinfo import ZoneInfo

from mrie.gold.inputs import GoldInputs
from mrie.gold.measures import (
    DATA_INSUFFICIENT,
    OK,
    MeasureValue,
    composite,
    cross_sectional_z,
    log_return,
    rank_descending,
    relative_strength,
    sample_standard_deviation,
    volume_participation,
)
from mrie.gold.policy import Phase4Policy
from mrie.gold.states import (
    Episode,
    Handoff,
    SessionInput,
    StateEvaluation,
    evaluate_states,
)

AVAILABILITY_BASIS: Final[str] = "REVISED_HISTORY_SIMULATION"
CLAIM_LABEL: Final[str] = "INFERRED"
NOT_EVALUATED: Final[str] = "NOT_EVALUATED"


@dataclass(frozen=True, slots=True)
class BaselineTables:
    """Everything the baseline derives, ready for serialization."""

    measures: list[dict[str, object]]
    ranks: list[dict[str, object]]
    states: list[dict[str, object]]
    episodes: list[dict[str, object]]
    handoffs: list[dict[str, object]]
    evaluable_session_count: int
    first_evaluable_session_index: int


def decision_timestamp(session_date: date, policy: Phase4Policy) -> datetime:
    """The simulated decision instant: the policy's local decision time on the session date."""
    hour, minute, second = (int(part) for part in policy.calendar.decision_time_local.split(":"))
    local = datetime.combine(
        session_date, time(hour, minute, second), ZoneInfo(policy.calendar.decision_timezone)
    )
    return local.astimezone(UTC)


def _measure_row(
    *,
    session_index: int,
    session_date: date,
    symbol: str,
    measure: str,
    lookback: int | None,
    value: MeasureValue,
    formula_id: str,
    input_field: str,
    policy: Phase4Policy,
    sub_score: str,
) -> dict[str, object]:
    return {
        "session_index": session_index,
        "session_date": session_date,
        "symbol": symbol,
        "measure": measure,
        "lookback": lookback,
        "value": value.value,
        "status": value.status,
        "sub_score": sub_score,
        "evidence_category": "DEMAND_PROXY",
        "formula_id": formula_id,
        "input_field": input_field,
        "price_basis": policy.inputs.price_basis
        if input_field == policy.inputs.price_field
        else None,
        "history_basis": policy.inputs.history_basis,
        "availability_basis": AVAILABILITY_BASIS,
        "claim_label": CLAIM_LABEL,
        "admission_labels": list(policy.inputs.admission_labels),
        "lag_sessions": policy.calendar.feature_lag_sessions,
        "policy_version": policy.policy.id,
    }


def compute_baseline(inputs: GoldInputs, policy: Phase4Policy) -> BaselineTables:
    """Compute every session strictly from values at or before that session."""
    sectors = policy.universe.ranked_sectors
    benchmark = policy.universe.benchmark
    lookbacks = policy.measures.lookbacks_sessions
    weights = policy.measures.composite.weights
    vp_policy = policy.measures.volume_participation
    warm_up = policy.measures.warm_up.first_evaluable_session_index
    measures: list[dict[str, object]] = []
    ranks_rows: list[dict[str, object]] = []
    session_inputs: list[SessionInput] = []
    evaluable = 0
    participation_by_session: dict[tuple[int, str], float | None] = {}

    for index, session_date in enumerate(inputs.session_dates):
        rs_by_sector: dict[str, dict[int, MeasureValue]] = {}
        for symbol in policy.all_symbols:
            prices = inputs.prices[symbol]
            for lookback in lookbacks:
                measures.append(
                    _measure_row(
                        session_index=index,
                        session_date=session_date,
                        symbol=symbol,
                        measure="return.log",
                        lookback=lookback,
                        value=log_return(prices, index, lookback),
                        formula_id="ln(P[T]) - ln(P[T-L])",
                        input_field=policy.inputs.price_field,
                        policy=policy,
                        sub_score="price",
                    )
                )
                if symbol != benchmark:
                    strength = relative_strength(prices, inputs.prices[benchmark], index, lookback)
                    rs_by_sector.setdefault(symbol, {})[lookback] = strength
                    measures.append(
                        _measure_row(
                            session_index=index,
                            session_date=session_date,
                            symbol=symbol,
                            measure="relative_strength.log",
                            lookback=lookback,
                            value=strength,
                            formula_id="ln(P[T]/B[T]) - ln(P[T-L]/B[T-L])",
                            input_field=policy.inputs.price_field,
                            policy=policy,
                            sub_score="price",
                        )
                    )
            participation = volume_participation(
                inputs.volumes[symbol],
                index,
                numerator_sessions=vp_policy.numerator_sessions,
                denominator_sessions=vp_policy.denominator_sessions,
            )
            participation_by_session[(index, symbol)] = participation.value
            measures.append(
                _measure_row(
                    session_index=index,
                    session_date=session_date,
                    symbol=symbol,
                    measure="volume.participation",
                    lookback=vp_policy.numerator_sessions,
                    value=participation,
                    formula_id="mean(V[T-19..T]) / median(V[T-119..T])",
                    input_field=policy.inputs.volume_field,
                    policy=policy,
                    sub_score="participation",
                )
            )
            confirms = (
                MeasureValue(None, DATA_INSUFFICIENT)
                if participation.value is None
                else MeasureValue(
                    1.0 if participation.value >= vp_policy.confirmation_threshold else 0.0, OK
                )
            )
            measures.append(
                _measure_row(
                    session_index=index,
                    session_date=session_date,
                    symbol=symbol,
                    measure="volume.participation_confirms",
                    lookback=vp_policy.numerator_sessions,
                    value=confirms,
                    formula_id=f"participation >= {vp_policy.confirmation_threshold}",
                    input_field=policy.inputs.volume_field,
                    policy=policy,
                    sub_score="participation",
                )
            )

        price_ready = all(
            rs_by_sector[symbol][lookback].value is not None
            for symbol in sectors
            for lookback in lookbacks
        )
        volume_ready = all(
            participation_by_session[(index, symbol)] is not None
            for symbol in (*sectors, benchmark)
        )
        rankable = index >= warm_up and price_ready and volume_ready
        composites: dict[str, float] = {}
        if rankable:
            z_by_lookback: dict[int, dict[str, float]] = {}
            for lookback in lookbacks:
                values = [rs_by_sector[symbol][lookback].value for symbol in sectors]
                z_scores = cross_sectional_z(
                    [float(value) for value in values if value is not None]
                )
                z_by_lookback[lookback] = dict(zip(sectors, z_scores, strict=True))
            for symbol in sectors:
                z_scores_for_symbol = [z_by_lookback[lookback][symbol] for lookback in lookbacks]
                for lookback, z_value in zip(lookbacks, z_scores_for_symbol, strict=True):
                    measures.append(
                        _measure_row(
                            session_index=index,
                            session_date=session_date,
                            symbol=symbol,
                            measure="relative_strength.z",
                            lookback=lookback,
                            value=MeasureValue(z_value, OK),
                            formula_id="(x - mean) / sample_sd across ranked sectors; sd=0 -> 0",
                            input_field=policy.inputs.price_field,
                            policy=policy,
                            sub_score="price",
                        )
                    )
                composites[symbol] = composite(z_scores_for_symbol, weights)
                measures.append(
                    _measure_row(
                        session_index=index,
                        session_date=session_date,
                        symbol=symbol,
                        measure="composite.rs",
                        lookback=None,
                        value=MeasureValue(composites[symbol], OK),
                        formula_id="mean(z20, z60, z120)",
                        input_field=policy.inputs.price_field,
                        policy=policy,
                        sub_score="price",
                    )
                )
            ranks = rank_descending([(symbol, composites[symbol]) for symbol in sectors], sectors)
            evaluable += 1
        else:
            ranks = None
            for symbol in sectors:
                status = NOT_EVALUATED if index < warm_up else DATA_INSUFFICIENT
                for lookback in lookbacks:
                    measures.append(
                        _measure_row(
                            session_index=index,
                            session_date=session_date,
                            symbol=symbol,
                            measure="relative_strength.z",
                            lookback=lookback,
                            value=MeasureValue(None, status),
                            formula_id="(x - mean) / sample_sd across ranked sectors; sd=0 -> 0",
                            input_field=policy.inputs.price_field,
                            policy=policy,
                            sub_score="price",
                        )
                    )
                measures.append(
                    _measure_row(
                        session_index=index,
                        session_date=session_date,
                        symbol=symbol,
                        measure="composite.rs",
                        lookback=None,
                        value=MeasureValue(None, status),
                        formula_id="mean(z20, z60, z120)",
                        input_field=policy.inputs.price_field,
                        policy=policy,
                        sub_score="price",
                    )
                )
        composite_sd = (
            sample_standard_deviation([composites[symbol] for symbol in sectors])
            if ranks is not None
            else None
        )
        for symbol in sectors:
            ranks_rows.append(
                {
                    "session_index": index,
                    "session_date": session_date,
                    "symbol": symbol,
                    "composite": composites.get(symbol),
                    "composite_cross_sectional_sd": composite_sd,
                    "rank": None if ranks is None else ranks[symbol],
                    "status": OK
                    if ranks is not None
                    else (NOT_EVALUATED if index < warm_up else DATA_INSUFFICIENT),
                    "tie_break": policy.universe.tie_break,
                    "availability_basis": AVAILABILITY_BASIS,
                    "claim_label": CLAIM_LABEL,
                    "admission_labels": list(policy.inputs.admission_labels),
                    "policy_version": policy.policy.id,
                }
            )
        session_inputs.append(SessionInput(index, session_date, ranks, composites))

    evaluation = evaluate_states(session_inputs, policy)
    return BaselineTables(
        measures=measures,
        ranks=ranks_rows,
        states=_state_rows(evaluation, policy),
        episodes=_episode_rows(evaluation, inputs, policy, participation_by_session),
        handoffs=_handoff_rows(evaluation, participation_by_session, policy),
        evaluable_session_count=evaluable,
        first_evaluable_session_index=warm_up,
    )


def _state_rows(evaluation: StateEvaluation, policy: Phase4Policy) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for state in evaluation.states:
        rows.append(
            {
                "session_index": state.session_index,
                "session_date": state.session_date,
                "decision_time": decision_timestamp(state.session_date, policy),
                "symbol": state.symbol,
                "rank": state.rank,
                "composite": state.composite,
                "entry_condition": state.entry_condition,
                "exit_condition": state.exit_condition,
                "underlying_state": state.underlying_state,
                "reported_state": state.reported_state,
                "run_length": state.run_length,
                "first_observed_session_date": state.first_observed_session_date,
                "confirmed_session_date": state.confirmed_session_date,
                "episode_id": state.episode_id,
                "availability_basis": AVAILABILITY_BASIS,
                "claim_label": CLAIM_LABEL,
                "admission_labels": list(policy.inputs.admission_labels),
                "policy_version": policy.policy.id,
            }
        )
    return rows


def _mean(values: list[float]) -> float | None:
    return sum(values) / len(values) if values else None


def _episode_rows(
    evaluation: StateEvaluation,
    inputs: GoldInputs,
    policy: Phase4Policy,
    participation: dict[tuple[int, str], float | None],
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    benchmark = policy.universe.benchmark
    for episode in evaluation.episodes:
        rows.append(_episode_row(episode, inputs, policy, participation, benchmark))
    return rows


def _episode_row(
    episode: Episode,
    inputs: GoldInputs,
    policy: Phase4Policy,
    participation: dict[tuple[int, str], float | None],
    benchmark: str,
) -> dict[str, object]:
    prices = inputs.prices[episode.symbol]
    benchmark_prices = inputs.prices[benchmark]
    start, end = episode.confirmed_index, episode.end_index
    sector_return = math.log(prices[end]) - math.log(prices[start])
    benchmark_return = math.log(benchmark_prices[end]) - math.log(benchmark_prices[start])
    participation_values = [
        value
        for value in (participation.get((index, episode.symbol)) for index in range(start, end + 1))
        if value is not None
    ]
    return {
        "episode_id": episode.episode_id,
        "symbol": episode.symbol,
        "policy_version": episode.policy_version,
        "first_observed_session_date": episode.first_observed_session_date.isoformat(),
        "first_observed_decision_time": decision_timestamp(
            episode.first_observed_session_date, policy
        ).isoformat(),
        "confirmed_session_date": episode.confirmed_session_date.isoformat(),
        "confirmed_decision_time": decision_timestamp(
            episode.confirmed_session_date, policy
        ).isoformat(),
        "end_session_date": episode.end_session_date.isoformat(),
        "end_decision_time": decision_timestamp(episode.end_session_date, policy).isoformat(),
        "duration_sessions": episode.duration_sessions,
        "states": [
            {"session_date": session_date.isoformat(), "reported_state": state}
            for session_date, state in episode.states
        ],
        "sector_log_return": sector_return,
        "benchmark_log_return": benchmark_return,
        "benchmark_relative_log_return": sector_return - benchmark_return,
        "benchmark": benchmark,
        "mean_volume_participation": _mean(participation_values),
        "observed_flow": "DATA_INSUFFICIENT",
        "estimated_flow": "DATA_INSUFFICIENT",
        "breadth": "DATA_INSUFFICIENT",
        "regime_context": "NOT_EVALUATED",
        "narrative_context": "NOT_EVALUATED",
        "coverage_sessions": len(episode.states),
        "claim_label": CLAIM_LABEL,
        "availability_basis": AVAILABILITY_BASIS,
        "termination_reason": episode.termination_reason,
        "weakening_onset_session_date": (
            None
            if episode.weakening_onset_index is None
            else inputs.session_dates[episode.weakening_onset_index].isoformat()
        ),
        "admission_labels": list(policy.inputs.admission_labels),
    }


def _handoff_rows(
    evaluation: StateEvaluation,
    participation: dict[tuple[int, str], float | None],
    policy: Phase4Policy,
) -> list[dict[str, object]]:
    episodes = {episode.episode_id: episode for episode in evaluation.episodes}
    rows: list[dict[str, object]] = []
    for handoff in evaluation.handoffs:
        rows.append(
            _handoff_row(handoff, episodes[handoff.successor_episode_id], participation, policy)
        )
    return rows


def _handoff_row(
    handoff: Handoff,
    successor: Episode,
    participation: dict[tuple[int, str], float | None],
    policy: Phase4Policy,
) -> dict[str, object]:
    successor_participation = participation.get((successor.confirmed_index, successor.symbol))
    return {
        "predecessor_episode_id": handoff.predecessor_episode_id,
        "successor_episode_id": handoff.successor_episode_id,
        "predecessor_symbol": handoff.predecessor_symbol,
        "successor_symbol": handoff.successor_symbol,
        "overlap_sessions": handoff.overlap_sessions,
        "lag_sessions": handoff.lag_sessions,
        "predecessor_reference": handoff.predecessor_reference,
        "reference_gap_sessions": handoff.reference_gap_sessions,
        "successor_volume_participation_at_confirmation": successor_participation,
        "scope": "one predecessor sector to one successor sector under one frozen policy",
        "claim_label": CLAIM_LABEL,
        "availability_basis": AVAILABILITY_BASIS,
        "admission_labels": list(policy.inputs.admission_labels),
        "dollar_movement_claim": "NONE: contemporaneous Demand Proxy evidence only",
    }
