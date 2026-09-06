"""Leadership state machine, co-leadership overlay, episodes, and handoffs (Blueprint 11-14).

States are computed session by session from ranks at or before each session; nothing is
rewritten retrospectively. Provisional (first-observed) and confirmed sessions are stored
separately.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import date

from mrie.gold.measures import sample_standard_deviation
from mrie.gold.policy import Phase4Policy

NOT_EVALUATED = "NOT_EVALUATED"
NEUTRAL = "NEUTRAL"
EMERGING = "EMERGING"
LEADING = "LEADING"
CO_LEADING = "CO_LEADING"
WEAKENING = "WEAKENING"
EXITED = "EXITED"


@dataclass(frozen=True, slots=True)
class SessionInput:
    """Ranks and composites for one session, or ``ranks=None`` when ranking was impossible."""

    session_index: int
    session_date: date
    ranks: Mapping[str, int] | None
    composites: Mapping[str, float]


@dataclass(frozen=True, slots=True)
class SectorSessionState:
    """The state of one sector at one session."""

    session_index: int
    session_date: date
    symbol: str
    rank: int | None
    composite: float | None
    entry_condition: bool | None
    exit_condition: bool | None
    underlying_state: str
    reported_state: str
    run_length: int
    first_observed_session_date: date | None
    confirmed_session_date: date | None
    episode_id: str | None


@dataclass(slots=True)
class _Tracker:
    symbol: str
    state: str = NEUTRAL
    run_length: int = 0
    run_start: date | None = None
    episode_id: str | None = None
    confirmed_index: int | None = None
    first_observed_index: int | None = None
    weakening_onset_index: int | None = None


@dataclass(frozen=True, slots=True)
class Episode:
    """One interval of ``LEADING`` / ``CO_LEADING`` leadership under the frozen policy."""

    episode_id: str
    symbol: str
    policy_version: str
    first_observed_index: int
    confirmed_index: int
    end_index: int
    first_observed_session_date: date
    confirmed_session_date: date
    end_session_date: date
    weakening_onset_index: int | None
    termination_reason: str
    states: tuple[tuple[date, str], ...] = field(default=())

    @property
    def duration_sessions(self) -> int:
        return self.end_index - self.confirmed_index + 1


@dataclass(frozen=True, slots=True)
class Handoff:
    """A predecessor episode weakening or exiting near a successor's confirmation."""

    predecessor_episode_id: str
    successor_episode_id: str
    predecessor_symbol: str
    successor_symbol: str
    overlap_sessions: int
    lag_sessions: int | None
    predecessor_reference: str
    reference_gap_sessions: int


@dataclass(frozen=True, slots=True)
class StateEvaluation:
    """All per-session states, episodes, and handoffs for one run."""

    states: tuple[SectorSessionState, ...]
    episodes: tuple[Episode, ...]
    handoffs: tuple[Handoff, ...]


def _episode_id(policy_id: str, symbol: str, confirmed: date) -> str:
    return f"ep-{policy_id}-{symbol}-{confirmed.isoformat()}"


def _underlying_step(
    tracker: _Tracker,
    rank: int,
    session: SessionInput,
    policy: Phase4Policy,
    open_episodes: dict[str, Episode],
    closed: list[Episode],
) -> None:
    entry = rank <= policy.leadership.entry_rank_max
    exit_ = rank >= policy.leadership.exit_rank_min
    persistence = policy.leadership.persistence_sessions
    if tracker.state in {NEUTRAL, EXITED}:
        if entry:
            tracker.state = EMERGING
            tracker.run_length = 1
            tracker.run_start = session.session_date
            tracker.first_observed_index = session.session_index
        else:
            tracker.state = NEUTRAL
            tracker.run_length = 0
            tracker.run_start = None
        return
    if tracker.state == EMERGING:
        if entry:
            tracker.run_length += 1
            if tracker.run_length >= persistence:
                tracker.state = LEADING
                tracker.run_length = 0
                tracker.confirmed_index = session.session_index
                tracker.episode_id = _episode_id(
                    policy.policy.id, tracker.symbol, session.session_date
                )
                tracker.weakening_onset_index = None
        else:
            tracker.state = NEUTRAL
            tracker.run_length = 0
            tracker.run_start = None
            tracker.first_observed_index = None
        return
    if tracker.state == LEADING:
        if exit_:
            tracker.state = WEAKENING
            tracker.run_length = 1
            tracker.weakening_onset_index = session.session_index
        return
    if tracker.state == WEAKENING:
        if exit_:
            tracker.run_length += 1
            if tracker.run_length >= persistence:
                tracker.state = EXITED
                tracker.run_length = 0
                _close_episode(tracker, session, policy, open_episodes, closed, EXITED)
        else:
            tracker.state = LEADING
            tracker.run_length = 0
            tracker.weakening_onset_index = None
        return
    raise AssertionError(f"unreachable state {tracker.state}")


def _close_episode(
    tracker: _Tracker,
    session: SessionInput,
    policy: Phase4Policy,
    open_episodes: dict[str, Episode],
    closed: list[Episode],
    reason_state: str,
) -> None:
    assert tracker.episode_id is not None
    assert tracker.confirmed_index is not None
    assert tracker.first_observed_index is not None
    partial = open_episodes.pop(tracker.symbol)
    reason = (
        policy.leadership.exit_termination_reason
        if reason_state == EXITED
        else policy.leadership.open_at_cutoff_termination_reason
    )
    closed.append(
        Episode(
            episode_id=partial.episode_id,
            symbol=partial.symbol,
            policy_version=partial.policy_version,
            first_observed_index=partial.first_observed_index,
            confirmed_index=partial.confirmed_index,
            end_index=session.session_index,
            first_observed_session_date=partial.first_observed_session_date,
            confirmed_session_date=partial.confirmed_session_date,
            end_session_date=session.session_date,
            weakening_onset_index=tracker.weakening_onset_index,
            termination_reason=reason,
            states=(*partial.states, (session.session_date, reason_state)),
        )
    )
    tracker.episode_id = None
    tracker.confirmed_index = None
    tracker.first_observed_index = None
    tracker.run_start = None


def evaluate_states(sessions: Sequence[SessionInput], policy: Phase4Policy) -> StateEvaluation:
    """Run the frozen state policy over sessions in order and derive episodes and handoffs."""
    sectors = policy.universe.ranked_sectors
    trackers = {symbol: _Tracker(symbol) for symbol in sectors}
    open_episodes: dict[str, Episode] = {}
    closed: list[Episode] = []
    states: list[SectorSessionState] = []
    last_session: SessionInput | None = None
    for session in sessions:
        if last_session is not None and session.session_index <= last_session.session_index:
            raise ValueError("state evaluation requires strictly increasing sessions")
        last_session = session
        if session.ranks is None:
            # A session without a ranking resets persistence and never closes an episode.
            for tracker in trackers.values():
                if tracker.state in {EMERGING, WEAKENING}:
                    was_emerging = tracker.state == EMERGING
                    tracker.state = LEADING if tracker.state == WEAKENING else NEUTRAL
                    tracker.weakening_onset_index = None
                    if was_emerging:
                        tracker.run_start = None
                        tracker.first_observed_index = None
                tracker.run_length = 0
                if tracker.state == EXITED:
                    tracker.state = NEUTRAL
                episode = open_episodes.get(tracker.symbol)
                if episode is not None:
                    open_episodes[tracker.symbol] = replace(
                        episode,
                        end_index=session.session_index,
                        end_session_date=session.session_date,
                        states=(*episode.states, (session.session_date, NOT_EVALUATED)),
                    )
                states.append(
                    SectorSessionState(
                        session.session_index,
                        session.session_date,
                        tracker.symbol,
                        None,
                        None,
                        None,
                        None,
                        tracker.state,
                        NOT_EVALUATED,
                        0,
                        None,
                        None,
                        tracker.episode_id,
                    )
                )
            continue
        for symbol in sectors:
            tracker = trackers[symbol]
            rank = session.ranks[symbol]
            was_open = tracker.episode_id
            _underlying_step(tracker, rank, session, policy, open_episodes, closed)
            if tracker.episode_id is not None and was_open is None:
                assert tracker.confirmed_index is not None
                assert tracker.first_observed_index is not None
                first_observed_date = sessions_date(sessions, tracker.first_observed_index)
                open_episodes[symbol] = Episode(
                    episode_id=tracker.episode_id,
                    symbol=symbol,
                    policy_version=policy.policy.id,
                    first_observed_index=tracker.first_observed_index,
                    confirmed_index=tracker.confirmed_index,
                    end_index=session.session_index,
                    first_observed_session_date=first_observed_date,
                    confirmed_session_date=session.session_date,
                    end_session_date=session.session_date,
                    weakening_onset_index=None,
                    termination_reason=policy.leadership.open_at_cutoff_termination_reason,
                )
        reported = _co_leadership_overlay(trackers, session, policy)
        for symbol in sectors:
            tracker = trackers[symbol]
            episode = open_episodes.get(symbol)
            if episode is not None:
                open_episodes[symbol] = replace(
                    episode,
                    end_index=session.session_index,
                    end_session_date=session.session_date,
                    states=(*episode.states, (session.session_date, reported[symbol])),
                )
            states.append(
                SectorSessionState(
                    session.session_index,
                    session.session_date,
                    symbol,
                    session.ranks[symbol],
                    session.composites.get(symbol),
                    session.ranks[symbol] <= policy.leadership.entry_rank_max,
                    session.ranks[symbol] >= policy.leadership.exit_rank_min,
                    tracker.state,
                    reported[symbol],
                    tracker.run_length,
                    tracker.run_start
                    if tracker.state == EMERGING
                    else (
                        sessions_date(sessions, tracker.first_observed_index)
                        if tracker.first_observed_index is not None
                        else None
                    ),
                    sessions_date(sessions, tracker.confirmed_index)
                    if tracker.confirmed_index is not None
                    else None,
                    tracker.episode_id,
                )
            )
    # Episodes still open at the cutoff are closed with OPEN_AT_CUTOFF.
    for symbol in sectors:
        if symbol in open_episodes:
            episode = open_episodes[symbol]
            closed.append(
                replace(
                    episode,
                    weakening_onset_index=trackers[symbol].weakening_onset_index,
                    termination_reason=policy.leadership.open_at_cutoff_termination_reason,
                )
            )
    episodes = tuple(
        sorted(closed, key=lambda item: (item.confirmed_index, sectors.index(item.symbol)))
    )
    return StateEvaluation(tuple(states), episodes, derive_handoffs(episodes, policy))


def sessions_date(sessions: Sequence[SessionInput], index: int) -> date:
    """Return the session date for a session index (sessions are contiguous from index 0)."""
    for session in sessions:
        if session.session_index == index:
            return session.session_date
    raise ValueError(f"unknown session index {index}")


def _co_leadership_overlay(
    trackers: Mapping[str, _Tracker],
    session: SessionInput,
    policy: Phase4Policy,
) -> dict[str, str]:
    """Report ``CO_LEADING`` for leading sectors within the band of the top leading composite."""
    reported = {symbol: tracker.state for symbol, tracker in trackers.items()}
    leading = [symbol for symbol, tracker in trackers.items() if tracker.state == LEADING]
    if len(leading) < 2:
        return reported
    composites = [session.composites[symbol] for symbol in policy.universe.ranked_sectors]
    deviation = sample_standard_deviation(composites)
    top = max(session.composites[symbol] for symbol in leading)
    band = top - policy.leadership.co_leadership_band_standard_deviations * deviation
    in_band = [symbol for symbol in leading if session.composites[symbol] >= band]
    if len(in_band) >= 2:
        for symbol in in_band:
            reported[symbol] = CO_LEADING
    return reported


def derive_handoffs(episodes: Sequence[Episode], policy: Phase4Policy) -> tuple[Handoff, ...]:
    """Relate predecessor weakening/exit to successor confirmation within the handoff window."""
    window = policy.handoffs.window_sessions
    handoffs: list[Handoff] = []
    for predecessor in episodes:
        references: list[tuple[str, int]] = []
        if predecessor.termination_reason == policy.leadership.exit_termination_reason:
            references.append(("EXIT_CONFIRMED", predecessor.end_index))
        if predecessor.weakening_onset_index is not None:
            references.append(("WEAKENING_ONSET", predecessor.weakening_onset_index))
        for successor in episodes:
            if successor.symbol == predecessor.symbol or successor is predecessor:
                continue
            best: tuple[str, int] | None = None
            for label, reference_index in references:
                gap = successor.confirmed_index - reference_index
                if abs(gap) <= window and (best is None or abs(gap) < abs(best[1])):
                    best = (label, gap)
            if best is None:
                continue
            predecessor_leading_dates = {
                session_date
                for session_date, state in predecessor.states
                if state in {LEADING, CO_LEADING}
            }
            successor_leading_dates = {
                session_date
                for session_date, state in successor.states
                if state in {LEADING, CO_LEADING}
            }
            overlap = len(predecessor_leading_dates & successor_leading_dates)
            lag = (
                successor.confirmed_index - predecessor.end_index
                if predecessor.termination_reason == policy.leadership.exit_termination_reason
                else None
            )
            handoffs.append(
                Handoff(
                    predecessor_episode_id=predecessor.episode_id,
                    successor_episode_id=successor.episode_id,
                    predecessor_symbol=predecessor.symbol,
                    successor_symbol=successor.symbol,
                    overlap_sessions=overlap,
                    lag_sessions=lag,
                    predecessor_reference=best[0],
                    reference_gap_sessions=best[1],
                )
            )
    return tuple(handoffs)
