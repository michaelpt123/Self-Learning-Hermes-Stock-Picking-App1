"""Immutable weekly sector-rotation shadow study for the MRIE MVP.

The module has no network or brokerage surface.  It freezes one pre-week
FROM/INTO pair (or an explicit abstention/miss), resolves the pair from a later
caller-supplied adjusted-price frame, and derives a display-only scorecard from
the retained create-once artifacts.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import statistics
from collections.abc import Mapping, Sequence
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from typing import Any, Final, cast

import pandas as pd  # type: ignore[import-untyped]

from mrie.mvp.config import BENCHMARK, SECTOR_NAMES, SECTORS
from mrie.paths import (
    ensure_governed_directory,
    inspect_existing_components,
    inspect_regular_file,
    safe_read_bytes,
    safe_write_new_bytes,
)
from mrie.sources.calendar import (
    XNYS_CALENDAR_NAME,
    XNYS_CALENDAR_PACKAGE,
    XNYS_CALENDAR_PACKAGE_VERSION,
    XNYS_CALENDAR_VERSION_ID,
    XNYS_TIMEZONE,
    XNYSSession,
    xnys_sessions,
)

WEEKLY_ROTATION_POLICY_VERSION: Final = "mrie.weekly_rotation_policy.v1"
WEEKLY_ROTATION_ISSUANCE_SCHEMA_VERSION: Final = "mrie.weekly_rotation_issuance.v1"
WEEKLY_ROTATION_RESOLUTION_SCHEMA_VERSION: Final = "mrie.weekly_rotation_resolution.v1"
WEEKLY_ROTATION_VIEW_SCHEMA_VERSION: Final = "mrie.weekly_rotation_view.v1"
WEEKLY_ROTATION_ISSUANCE_DIRECTORY: Final = Path("data/mvp/weekly-rotation/issuances")
WEEKLY_ROTATION_RESOLUTION_DIRECTORY: Final = Path("data/mvp/weekly-rotation/resolutions")
WEEKLY_ROTATION_FIRST_TARGET_WEEK: Final = date(2026, 11, 30)

_EVIDENCE_FIELDS: Final = (
    "rank",
    "rotation_score",
    "state",
    "return_5",
    "return_20",
    "return_60",
    "relative_strength_5",
    "relative_strength_20",
    "relative_strength_60",
    "momentum_acceleration",
    "trend",
    "volume_confirmation",
    "drawdown_60",
    "score_change_5",
)
_VOTE_FIELDS: Final = (
    "rank",
    "relative_strength_5",
    "momentum_acceleration",
    "trend",
    "volume_confirmation",
    "score_change_5",
)
_OPERATIONAL_MISS_ID: Final = "NOT_AVAILABLE_OPERATIONAL_MISS"
_OPERATIONAL_MISS_SHA256: Final = "0" * 64
_CLAIM_BOUNDARY: Final = (
    "Prospective shadow research only. Price and volume are demand/flow proxies, not "
    "identified capital flows. No result authorizes cash, a recommendation, or an order."
)

WEEKLY_ROTATION_POLICY: Final[dict[str, object]] = {
    "version": WEEKLY_ROTATION_POLICY_VERSION,
    "frozen": True,
    "first_target_week": WEEKLY_ROTATION_FIRST_TARGET_WEEK.isoformat(),
    "cohort": "SEPARATE_FROM_DAILY_AND_A_PLUS",
    "calendar": {
        "cadence": "ONE_DECISION_PER_MONDAY_THROUGH_FRIDAY_TARGET_WEEK",
        "eligible_window": "EXACTLY_FIVE_NORMAL_XNYS_SESSIONS",
        "publication_deadline": ("22:00_AMERICA_NEW_YORK_ON_CALENDAR_DAY_BEFORE_FIRST_TARGET_OPEN"),
        "late_rule": "OPERATIONAL_MISS_NO_BACKFILL",
    },
    "selection": {
        "from_eligibility": [
            "BOTTOM_THREE_RANK",
            "NEGATIVE_RELATIVE_STRENGTH_5",
            "NEGATIVE_TREND",
            "NEGATIVE_VOLUME_CONFIRMATION",
        ],
        "from_order": (
            "LOWEST_ROTATION_SCORE_THEN_WORST_RANK_THEN_LOWEST_RELATIVE_STRENGTH_20_THEN_SYMBOL"
        ),
        "into_eligibility": [
            "TOP_FIVE_RANK",
            "POSITIVE_SCORE_CHANGE_5",
            "AT_LEAST_FIVE_OF_SIX_POSITIVE_VOTES",
            "NOT_SELECTED_FROM",
        ],
        "into_order": (
            "MOST_POSITIVE_VOTES_THEN_BEST_RANK_THEN_LARGEST_SCORE_CHANGE_5_THEN_SYMBOL"
        ),
        "corroboration": {
            "role": "UNSCORED_CONTEXT_ONLY",
            "eligibility": (
                "LEADING_OR_CO_LEADING_EXCLUDING_PAIR_WITH_POSITIVE_RS5_AND_POSITIVE_TREND"
            ),
            "order": "BEST_RANK_THEN_SYMBOL",
        },
    },
    "scoring": {
        "window": "FIRST_TARGET_ADJUSTED_OPEN_TO_FIFTH_TARGET_ADJUSTED_CLOSE",
        "missing_data": "REFUSE_NO_IMPUTATION_NO_ALTERNATE_DATES",
        "rotation_points": [
            "INTO_RETURN_STRICTLY_GREATER_THAN_SPY_RETURN",
            "FROM_RETURN_STRICTLY_LESS_THAN_SPY_RETURN",
            "INTO_RETURN_STRICTLY_GREATER_THAN_FROM_RETURN",
        ],
        "labels": {"3": "CONFIRMED_ROTATION", "2": "PARTIAL_MIXED", "0-1": "DISCONFIRMED"},
        "equality": "FAILS_RELEVANT_CONDITION",
        "trade_capture": {
            "round_trip_friction_bps": 10.0,
            "win_rule": "INTO_NET_RETURN_GT_ZERO_AND_INTO_GROSS_RETURN_GT_SPY_RETURN",
            "role": "SEPARATE_OBSERVATION_DOES_NOT_CHANGE_ROTATION_SCORE",
        },
    },
    "review": {
        "minimum_consecutive_scheduled_decisions_before_rule_change": 26,
        "cash_authority": False,
    },
    "claim_boundary": _CLAIM_BOUNDARY,
}


class WeeklyRotationError(ValueError):
    """Raised when a weekly artifact violates the frozen v1 contract."""


def _canonical_json_bytes(value: object) -> bytes:
    try:
        rendered = json.dumps(
            value,
            allow_nan=False,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        )
    except (TypeError, ValueError) as exc:
        raise WeeklyRotationError("weekly rotation content must be finite JSON data") from exc
    return (rendered + "\n").encode("utf-8")


def _sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest().upper()


WEEKLY_ROTATION_POLICY_SHA256: Final = _sha256(_canonical_json_bytes(WEEKLY_ROTATION_POLICY))


def _mapping(value: object, *, field: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping) or any(type(key) is not str for key in value):
        raise WeeklyRotationError(f"{field} must be an object with string keys")
    return cast(Mapping[str, Any], value)


def _sequence(value: object, *, field: str) -> Sequence[object]:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise WeeklyRotationError(f"{field} must be a list")
    return value


def _exact_keys(value: Mapping[str, Any], expected: set[str], *, field: str) -> None:
    actual = set(value)
    if actual != expected:
        raise WeeklyRotationError(
            f"{field} keys differ (missing={sorted(expected - actual)}, "
            f"extra={sorted(actual - expected)})"
        )


def _json_types_and_values_match(value: object, expected: object) -> bool:
    if isinstance(expected, Mapping):
        if not isinstance(value, Mapping) or set(value) != set(expected):
            return False
        return all(_json_types_and_values_match(value[key], expected[key]) for key in expected)
    if type(expected) is list:
        return (
            type(value) is list
            and len(value) == len(expected)
            and all(
                _json_types_and_values_match(observed, required)
                for observed, required in zip(value, expected, strict=True)
            )
        )
    return type(value) is type(expected) and value == expected


def _text(value: object, *, field: str) -> str:
    if type(value) is not str or not value.strip():
        raise WeeklyRotationError(f"{field} must be a non-empty string")
    return value.strip()


def _finite(value: object, *, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise WeeklyRotationError(f"{field} must be numeric")
    selected = float(value)
    if not math.isfinite(selected):
        raise WeeklyRotationError(f"{field} must be finite")
    return selected


def _float(value: object, *, field: str) -> float:
    if type(value) is not float or not math.isfinite(value):
        raise WeeklyRotationError(f"{field} must be a finite JSON float")
    return value


def _boolean(value: object, *, field: str) -> bool:
    if type(value) is not bool:
        raise WeeklyRotationError(f"{field} must be a boolean")
    return value


def _positive(value: object, *, field: str) -> float:
    selected = _finite(value, field=field)
    if selected <= 0.0:
        raise WeeklyRotationError(f"{field} must be positive")
    return selected


def _integer(value: object, *, field: str) -> int:
    if type(value) is not int:
        raise WeeklyRotationError(f"{field} must be an integer")
    return value


def _date(value: object, *, field: str) -> date:
    if type(value) is date:
        return value
    if type(value) is not str:
        raise WeeklyRotationError(f"{field} must be an ISO date")
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise WeeklyRotationError(f"{field} must be an ISO date") from None


def _utc(value: object, *, field: str) -> datetime:
    if type(value) is datetime:
        parsed = value
    elif type(value) is str:
        candidate = value[:-1] + "+00:00" if value.endswith("Z") else value
        try:
            parsed = datetime.fromisoformat(candidate)
        except ValueError:
            raise WeeklyRotationError(f"{field} must be a timezone-aware timestamp") from None
    else:
        raise WeeklyRotationError(f"{field} must be a timezone-aware timestamp")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise WeeklyRotationError(f"{field} must be timezone-aware")
    return parsed.astimezone(UTC)


def _sha_text(value: object, *, field: str) -> str:
    selected = _text(value, field=field).upper()
    if len(selected) != 64 or any(character not in "0123456789ABCDEF" for character in selected):
        raise WeeklyRotationError(f"{field} must be an uppercase SHA-256")
    return selected


def _monday(value: date | str, *, field: str = "target_week_start") -> date:
    selected = _date(value, field=field)
    if selected.weekday() != 0:
        raise WeeklyRotationError(f"{field} must be a Monday")
    if selected < WEEKLY_ROTATION_FIRST_TARGET_WEEK:
        raise WeeklyRotationError("target week precedes the frozen first target week")
    return selected


def next_week_start(as_of_session: date | str) -> date:
    """Return the first Monday strictly after the supplied completed session."""
    selected = _date(as_of_session, field="as_of_session")
    days = 7 - selected.weekday()
    return selected + timedelta(days=days)


def weekly_rotation_publication_deadline(target_week_start: date | str) -> datetime:
    """Return the frozen deadline based on the week's first actual XNYS session."""
    week_start = _monday(target_week_start)
    sessions = _week_sessions(week_start)
    return _deadline(sessions)


def _week_sessions(week_start: date) -> tuple[XNYSSession, ...]:
    return xnys_sessions(week_start, week_start + timedelta(days=4))


def _previous_session(week_start: date) -> XNYSSession:
    prior = xnys_sessions(week_start - timedelta(days=14), week_start - timedelta(days=1))
    if not prior:
        raise WeeklyRotationError("the prior completed XNYS session could not be resolved")
    return prior[-1]


def _deadline(sessions: Sequence[XNYSSession]) -> datetime:
    if not sessions:
        raise WeeklyRotationError("target week contains no XNYS session")
    local_deadline = datetime.combine(
        sessions[0].session_date - timedelta(days=1),
        time(22, 0),
        tzinfo=XNYS_TIMEZONE,
    )
    return local_deadline.astimezone(UTC)


def _calendar_eligible(sessions: Sequence[XNYSSession]) -> bool:
    return len(sessions) == 5 and not any(session.is_early_close for session in sessions)


def _target_week(week_start: date) -> dict[str, object]:
    sessions = _week_sessions(week_start)
    if not sessions:
        raise WeeklyRotationError("target week contains no XNYS session")
    deadline = _deadline(sessions)
    return {
        "calendar_name": XNYS_CALENDAR_NAME,
        "calendar_package": XNYS_CALENDAR_PACKAGE,
        "calendar_package_version": XNYS_CALENDAR_PACKAGE_VERSION,
        "calendar_version": XNYS_CALENDAR_VERSION_ID,
        "week_start": week_start.isoformat(),
        "week_end": (week_start + timedelta(days=4)).isoformat(),
        "session_dates": [session.session_date.isoformat() for session in sessions],
        "session_count": len(sessions),
        "contains_early_close": any(session.is_early_close for session in sessions),
        "calendar_eligible": _calendar_eligible(sessions),
        "entry_session": {
            "session_date": sessions[0].session_date.isoformat(),
            "open_utc": sessions[0].open_time.isoformat().replace("+00:00", "Z"),
        },
        "exit_session": {
            "session_date": sessions[-1].session_date.isoformat(),
            "close_utc": sessions[-1].close_time.isoformat().replace("+00:00", "Z"),
        },
        "publication_deadline_utc": deadline.isoformat().replace("+00:00", "Z"),
    }


def _sign_vote(value: float) -> int:
    return 1 if value > 0.0 else -1 if value < 0.0 else 0


def _candidate_table(rankings: Sequence[Mapping[str, object]]) -> list[dict[str, object]]:
    if len(rankings) != len(SECTORS):
        raise WeeklyRotationError("rankings must contain exactly the 11 sector ETFs")
    seen_symbols: set[str] = set()
    seen_ranks: set[int] = set()
    output: list[dict[str, object]] = []
    for raw in rankings:
        row = _mapping(raw, field="ranking")
        symbol = _text(row.get("symbol"), field="ranking.symbol")
        if symbol not in SECTORS or symbol in seen_symbols:
            raise WeeklyRotationError("rankings contain an invalid or duplicate sector symbol")
        name = _text(row.get("name"), field=f"{symbol}.name")
        if name != SECTOR_NAMES[symbol]:
            raise WeeklyRotationError(f"{symbol} does not use its official sector name")
        rank_raw = row.get("rank")
        if type(rank_raw) is not int or not 1 <= rank_raw <= len(SECTORS):
            raise WeeklyRotationError(f"{symbol}.rank must be an integer from 1 through 11")
        if rank_raw in seen_ranks:
            raise WeeklyRotationError("rankings contain a duplicate numeric rank")
        state = _text(row.get("state"), field=f"{symbol}.state").upper().replace(" ", "_")
        evidence: dict[str, object] = {"rank": rank_raw, "state": state}
        for field in _EVIDENCE_FIELDS:
            if field in {"rank", "state"}:
                continue
            evidence[field] = _finite(row.get(field), field=f"{symbol}.{field}")
        relative_strength_5 = cast(float, evidence["relative_strength_5"])
        momentum_acceleration = cast(float, evidence["momentum_acceleration"])
        trend = cast(float, evidence["trend"])
        volume_confirmation = cast(float, evidence["volume_confirmation"])
        score_change_5 = cast(float, evidence["score_change_5"])
        votes = {
            "rank": 1 if rank_raw <= 3 else -1 if rank_raw >= 9 else 0,
            "relative_strength_5": _sign_vote(relative_strength_5),
            "momentum_acceleration": _sign_vote(momentum_acceleration),
            "trend": _sign_vote(trend),
            "volume_confirmation": _sign_vote(volume_confirmation),
            "score_change_5": _sign_vote(score_change_5),
        }
        positive_votes = sum(vote == 1 for vote in votes.values())
        from_tests = {
            "bottom_three_rank": rank_raw >= 9,
            "negative_relative_strength_5": relative_strength_5 < 0.0,
            "negative_trend": trend < 0.0,
            "negative_volume_confirmation": volume_confirmation < 0.0,
        }
        into_tests = {
            "top_five_rank": rank_raw <= 5,
            "positive_score_change_5": score_change_5 > 0.0,
            "at_least_five_positive_votes": positive_votes >= 5,
        }
        output.append(
            {
                "symbol": symbol,
                "sector": name,
                "evidence": evidence,
                "votes": votes,
                "positive_votes": positive_votes,
                "from_eligibility": {"eligible": all(from_tests.values()), **from_tests},
                "into_eligibility": {"eligible": all(into_tests.values()), **into_tests},
                "from_selection_key": [
                    evidence["rotation_score"],
                    -rank_raw,
                    evidence["relative_strength_20"],
                    symbol,
                ],
                "into_selection_key": [
                    -positive_votes,
                    rank_raw,
                    -score_change_5,
                    symbol,
                ],
            }
        )
        seen_symbols.add(symbol)
        seen_ranks.add(rank_raw)
    if seen_symbols != set(SECTORS) or seen_ranks != set(range(1, len(SECTORS) + 1)):
        raise WeeklyRotationError("rankings do not form the complete sector/rank cross-section")
    return sorted(
        output,
        key=lambda item: (
            _integer(cast(Mapping[str, object], item["evidence"])["rank"], field="rank"),
            str(item["symbol"]),
        ),
    )


def rebuild_weekly_rotation_candidate_table(
    rankings: Sequence[Mapping[str, object]],
) -> list[dict[str, object]]:
    """Rebuild the frozen deterministic candidate table from sector rankings."""
    return _candidate_table(rankings)


def _candidate_summary(row: Mapping[str, object], *, role: str | None = None) -> dict[str, object]:
    evidence = _mapping(row["evidence"], field="candidate.evidence")
    summary: dict[str, object] = {
        "symbol": row["symbol"],
        "sector": row["sector"],
        "rank": evidence["rank"],
        "rotation_score": evidence["rotation_score"],
        "state": evidence["state"],
        "positive_votes": row["positive_votes"],
    }
    if role is not None:
        summary["role"] = role
    return summary


def _selection(
    table: Sequence[Mapping[str, object]], *, calendar_eligible: bool
) -> tuple[dict[str, object], dict[str, object]]:
    from_pool = sorted(
        (row for row in table if _mapping(row["from_eligibility"], field="from")["eligible"]),
        key=lambda row: tuple(cast(Sequence[object], row["from_selection_key"])),
    )
    selected_from = from_pool[0] if from_pool else None
    into_pool = sorted(
        (
            row
            for row in table
            if _mapping(row["into_eligibility"], field="into")["eligible"]
            and (selected_from is None or row["symbol"] != selected_from["symbol"])
        ),
        key=lambda row: tuple(cast(Sequence[object], row["into_selection_key"])),
    )
    selected_into = into_pool[0] if into_pool else None
    excluded = {str(item["symbol"]) for item in (selected_from, selected_into) if item is not None}
    corroboration_pool = sorted(
        (
            row
            for row in table
            if row["symbol"] not in excluded
            and str(_mapping(row["evidence"], field="evidence")["state"])
            in {"LEADING", "CO_LEADING"}
            and float(_mapping(row["evidence"], field="evidence")["relative_strength_5"]) > 0.0
            and float(_mapping(row["evidence"], field="evidence")["trend"]) > 0.0
        ),
        key=lambda row: (
            int(_mapping(row["evidence"], field="evidence")["rank"]),
            str(row["symbol"]),
        ),
    )
    corroboration = corroboration_pool[0] if corroboration_pool else None
    trail = {
        "from_order": [row["symbol"] for row in from_pool],
        "into_order": [row["symbol"] for row in into_pool],
        "corroboration_order": [row["symbol"] for row in corroboration_pool],
        "selected_from": None if selected_from is None else selected_from["symbol"],
        "selected_into": None if selected_into is None else selected_into["symbol"],
        "selected_corroboration": None if corroboration is None else corroboration["symbol"],
    }
    decision: dict[str, object]
    if not calendar_eligible:
        decision = {
            "status": "CALENDAR_ABSTENTION",
            "reason": "TARGET_WEEK_IS_NOT_EXACTLY_FIVE_NORMAL_XNYS_SESSIONS",
            "from_sector": None,
            "into_sector": None,
            "corroboration": None,
        }
    elif selected_from is None or selected_into is None:
        decision = {
            "status": "EVIDENCE_ABSTENTION",
            "reason": "FROM_OR_INTO_POOL_IS_EMPTY",
            "from_sector": None,
            "into_sector": None,
            "corroboration": None,
        }
    else:
        decision = {
            "status": "PAIR_ISSUED",
            "reason": "FROZEN_V1_DETERMINISTIC_PAIR_SELECTION",
            "from_sector": _candidate_summary(selected_from),
            "into_sector": _candidate_summary(selected_into),
            "corroboration": (
                None
                if corroboration is None
                else _candidate_summary(corroboration, role="UNSCORED_CONTEXT_ONLY")
            ),
        }
    return trail, decision


def _scoring_contract() -> dict[str, object]:
    return cast(dict[str, object], WEEKLY_ROTATION_POLICY["scoring"])


def _issuance_core(record: Mapping[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in record.items() if key != "issuance_id"}


def _issuance_id(record: Mapping[str, Any]) -> str:
    week = _mapping(record["target_week"], field="target_week")["week_start"]
    digest = _sha256(_canonical_json_bytes(_issuance_core(record)))[:20].lower()
    return f"weekly-rotation-{week}-{digest}"


def build_weekly_rotation_issuance(
    rankings: Sequence[Mapping[str, object]],
    *,
    issued_at: datetime | str,
    source_snapshot_id: str,
    source_snapshot_sha256: str,
    source_retrieved_at: datetime | str,
    as_of_session: date | str,
    target_week_start: date | str | None = None,
) -> dict[str, object]:
    """Build one pre-week create-once pair decision or explicit abstention."""
    cutoff_date = _date(as_of_session, field="as_of_session")
    week_start = _monday(
        next_week_start(cutoff_date) if target_week_start is None else target_week_start
    )
    expected_cutoff = _previous_session(week_start)
    if cutoff_date != expected_cutoff.session_date:
        raise WeeklyRotationError("as_of_session is not the final XNYS session before target week")
    target = _target_week(week_start)
    issued = _utc(issued_at, field="issued_at")
    retrieved = _utc(source_retrieved_at, field="source_retrieved_at")
    if retrieved < expected_cutoff.close_time or retrieved > issued:
        raise WeeklyRotationError("source retrieval must follow cutoff close and precede issuance")
    deadline = _utc(target["publication_deadline_utc"], field="publication_deadline_utc")
    entry = _utc(_mapping(target["entry_session"], field="entry_session")["open_utc"], field="open")
    if issued > deadline or issued >= entry:
        raise WeeklyRotationError("timely issuance must meet the 10 PM deadline and precede open")
    table = _candidate_table(rankings)
    trail, decision = _selection(table, calendar_eligible=bool(target["calendar_eligible"]))
    record: dict[str, Any] = {
        "schema_version": WEEKLY_ROTATION_ISSUANCE_SCHEMA_VERSION,
        "policy_binding": {
            "version": WEEKLY_ROTATION_POLICY_VERSION,
            "sha256": WEEKLY_ROTATION_POLICY_SHA256,
            "policy": WEEKLY_ROTATION_POLICY,
        },
        "issued_at_utc": issued.isoformat().replace("+00:00", "Z"),
        "resolution_status": ("PENDING" if decision["status"] == "PAIR_ISSUED" else "NOT_SCORABLE"),
        "source_binding": {
            "snapshot_id": _text(source_snapshot_id, field="source_snapshot_id"),
            "snapshot_sha256": _sha_text(source_snapshot_sha256, field="source_snapshot_sha256"),
            "retrieved_at_utc": retrieved.isoformat().replace("+00:00", "Z"),
            "as_of_session": cutoff_date.isoformat(),
            "latest_bar_date": cutoff_date.isoformat(),
            "completed_session_lag": 0,
            "evidence_sha256": _sha256(_canonical_json_bytes(table)),
        },
        "information_cutoff": {
            "session_date": cutoff_date.isoformat(),
            "official_close_utc": expected_cutoff.close_time.isoformat().replace("+00:00", "Z"),
            "description": f"Official close of XNYS session {cutoff_date.isoformat()}",
        },
        "target_week": target,
        "candidate_table": table,
        "tie_break_trail": trail,
        "decision": decision,
        "scoring": _scoring_contract(),
        "publication": "CREATE_ONCE_APPEND_ONLY",
        "claim_boundary": _CLAIM_BOUNDARY,
    }
    record["issuance_id"] = _issuance_id(record)
    validate_weekly_rotation_issuance(record)
    return cast(dict[str, object], record)


def build_weekly_rotation_operational_miss(
    target_week_start: date | str,
    *,
    recorded_at: datetime | str,
) -> dict[str, object]:
    """Retain one explicit weekly miss after its 10 PM publication deadline."""
    week_start = _monday(target_week_start)
    target = _target_week(week_start)
    recorded = _utc(recorded_at, field="recorded_at")
    deadline = _utc(target["publication_deadline_utc"], field="publication_deadline_utc")
    if recorded <= deadline:
        raise WeeklyRotationError("operational miss cannot be recorded before the deadline passes")
    cutoff = _previous_session(week_start)
    record: dict[str, Any] = {
        "schema_version": WEEKLY_ROTATION_ISSUANCE_SCHEMA_VERSION,
        "policy_binding": {
            "version": WEEKLY_ROTATION_POLICY_VERSION,
            "sha256": WEEKLY_ROTATION_POLICY_SHA256,
            "policy": WEEKLY_ROTATION_POLICY,
        },
        "issued_at_utc": recorded.isoformat().replace("+00:00", "Z"),
        "resolution_status": "NOT_SCORABLE",
        "source_binding": {
            "snapshot_id": _OPERATIONAL_MISS_ID,
            "snapshot_sha256": _OPERATIONAL_MISS_SHA256,
            "retrieved_at_utc": None,
            "as_of_session": cutoff.session_date.isoformat(),
            "latest_bar_date": None,
            "completed_session_lag": None,
            "evidence_sha256": _OPERATIONAL_MISS_SHA256,
        },
        "information_cutoff": {
            "session_date": cutoff.session_date.isoformat(),
            "official_close_utc": cutoff.close_time.isoformat().replace("+00:00", "Z"),
            "description": "No timely evidence-bound decision was retained.",
        },
        "target_week": target,
        "candidate_table": [],
        "tie_break_trail": {
            "from_order": [],
            "into_order": [],
            "corroboration_order": [],
            "selected_from": None,
            "selected_into": None,
            "selected_corroboration": None,
        },
        "decision": {
            "status": "OPERATIONAL_MISS",
            "reason": "NO_RETAINED_TIMELY_WEEKLY_DECISION",
            "from_sector": None,
            "into_sector": None,
            "corroboration": None,
        },
        "scoring": _scoring_contract(),
        "publication": "CREATE_ONCE_APPEND_ONLY",
        "claim_boundary": _CLAIM_BOUNDARY,
    }
    record["issuance_id"] = _issuance_id(record)
    validate_weekly_rotation_issuance(record)
    return cast(dict[str, object], record)


_ISSUANCE_KEYS: Final = {
    "schema_version",
    "policy_binding",
    "issuance_id",
    "issued_at_utc",
    "resolution_status",
    "source_binding",
    "information_cutoff",
    "target_week",
    "candidate_table",
    "tie_break_trail",
    "decision",
    "scoring",
    "publication",
    "claim_boundary",
}


def validate_weekly_rotation_issuance(value: Mapping[str, object]) -> None:
    """Fail closed unless an issuance matches the exact frozen v1 policy."""
    record = _mapping(value, field="weekly issuance")
    _exact_keys(record, _ISSUANCE_KEYS, field="weekly issuance")
    _canonical_json_bytes(record)
    if record["schema_version"] != WEEKLY_ROTATION_ISSUANCE_SCHEMA_VERSION:
        raise WeeklyRotationError("weekly issuance schema differs from frozen v1")
    if not _json_types_and_values_match(
        record["policy_binding"],
        {
            "version": WEEKLY_ROTATION_POLICY_VERSION,
            "sha256": WEEKLY_ROTATION_POLICY_SHA256,
            "policy": WEEKLY_ROTATION_POLICY,
        },
    ):
        raise WeeklyRotationError("weekly issuance policy binding differs from frozen v1")
    week_start = _monday(
        _date(
            _mapping(record["target_week"], field="target_week").get("week_start"),
            field="target_week.week_start",
        ),
        field="target_week.week_start",
    )
    expected_target = _target_week(week_start)
    if not _json_types_and_values_match(record["target_week"], expected_target):
        raise WeeklyRotationError("target week differs from the governed XNYS calendar")
    decision = _mapping(record["decision"], field="decision")
    _exact_keys(
        decision,
        {"status", "reason", "from_sector", "into_sector", "corroboration"},
        field="decision",
    )
    issued = _utc(record["issued_at_utc"], field="issued_at_utc")
    deadline = _utc(expected_target["publication_deadline_utc"], field="deadline")
    source = _mapping(record["source_binding"], field="source_binding")
    _exact_keys(
        source,
        {
            "snapshot_id",
            "snapshot_sha256",
            "retrieved_at_utc",
            "as_of_session",
            "latest_bar_date",
            "completed_session_lag",
            "evidence_sha256",
        },
        field="source_binding",
    )
    cutoff = _previous_session(week_start)
    if source.get("as_of_session") != cutoff.session_date.isoformat():
        raise WeeklyRotationError("source cutoff is not the final session before target week")
    table_raw = _sequence(record["candidate_table"], field="candidate_table")
    trail = _mapping(record["tie_break_trail"], field="tie_break_trail")
    _exact_keys(
        trail,
        {
            "from_order",
            "into_order",
            "corroboration_order",
            "selected_from",
            "selected_into",
            "selected_corroboration",
        },
        field="tie_break_trail",
    )
    if decision.get("status") == "OPERATIONAL_MISS":
        if (
            issued <= deadline
            or table_raw
            or not _json_types_and_values_match(
                source,
                {
                    "snapshot_id": _OPERATIONAL_MISS_ID,
                    "snapshot_sha256": _OPERATIONAL_MISS_SHA256,
                    "retrieved_at_utc": None,
                    "as_of_session": cutoff.session_date.isoformat(),
                    "latest_bar_date": None,
                    "completed_session_lag": None,
                    "evidence_sha256": _OPERATIONAL_MISS_SHA256,
                },
            )
        ):
            raise WeeklyRotationError("operational miss has inconsistent timing or source")
        expected_trail: dict[str, object] = {
            "from_order": [],
            "into_order": [],
            "corroboration_order": [],
            "selected_from": None,
            "selected_into": None,
            "selected_corroboration": None,
        }
        expected_decision: dict[str, object] = {
            "status": "OPERATIONAL_MISS",
            "reason": "NO_RETAINED_TIMELY_WEEKLY_DECISION",
            "from_sector": None,
            "into_sector": None,
            "corroboration": None,
        }
        if not _json_types_and_values_match(
            trail, expected_trail
        ) or not _json_types_and_values_match(decision, expected_decision):
            raise WeeklyRotationError("operational miss content is inconsistent")
    else:
        if issued > deadline:
            raise WeeklyRotationError("weekly decision missed its 10 PM publication deadline")
        entry_open = _utc(
            _mapping(expected_target["entry_session"], field="entry_session")["open_utc"],
            field="entry_open",
        )
        if issued >= entry_open:
            raise WeeklyRotationError("weekly decision must precede the target open")
        _text(source.get("snapshot_id"), field="source.snapshot_id")
        _sha_text(source.get("snapshot_sha256"), field="source.snapshot_sha256")
        retrieved = _utc(source.get("retrieved_at_utc"), field="source.retrieved_at_utc")
        if retrieved < cutoff.close_time or retrieved > issued:
            raise WeeklyRotationError("weekly source retrieval timing is invalid")
        if source.get("latest_bar_date") != cutoff.session_date.isoformat():
            raise WeeklyRotationError("weekly latest bar must equal the cutoff session")
        if (
            type(source.get("completed_session_lag")) is not int
            or source.get("completed_session_lag") != 0
        ):
            raise WeeklyRotationError("weekly source must have zero completed-session lag")
        reconstructed_rows: list[dict[str, object]] = []
        for item in table_raw:
            candidate = _mapping(item, field="candidate")
            evidence = _mapping(candidate.get("evidence"), field="candidate.evidence")
            reconstructed_rows.append(
                {
                    "symbol": candidate.get("symbol"),
                    "name": candidate.get("sector"),
                    **dict(evidence),
                }
            )
        expected_table = _candidate_table(reconstructed_rows)
        if not _json_types_and_values_match(list(table_raw), expected_table):
            raise WeeklyRotationError("candidate table conflicts with its frozen evidence")
        if source.get("evidence_sha256") != _sha256(_canonical_json_bytes(expected_table)):
            raise WeeklyRotationError("candidate evidence hash is invalid")
        expected_trail, expected_decision = _selection(
            expected_table,
            calendar_eligible=bool(expected_target["calendar_eligible"]),
        )
        if not _json_types_and_values_match(
            trail, expected_trail
        ) or not _json_types_and_values_match(decision, expected_decision):
            raise WeeklyRotationError("pair selection conflicts with frozen v1")
    expected_resolution = "PENDING" if decision["status"] == "PAIR_ISSUED" else "NOT_SCORABLE"
    if record["resolution_status"] != expected_resolution:
        raise WeeklyRotationError("issuance resolution status is inconsistent")
    cutoff_record = _mapping(record["information_cutoff"], field="information_cutoff")
    if not _json_types_and_values_match(
        cutoff_record,
        {
            "session_date": cutoff.session_date.isoformat(),
            "official_close_utc": cutoff.close_time.isoformat().replace("+00:00", "Z"),
            "description": (
                "No timely evidence-bound decision was retained."
                if decision["status"] == "OPERATIONAL_MISS"
                else f"Official close of XNYS session {cutoff.session_date.isoformat()}"
            ),
        },
    ):
        raise WeeklyRotationError("information cutoff is inconsistent")
    if not _json_types_and_values_match(record["scoring"], _scoring_contract()):
        raise WeeklyRotationError("weekly scoring contract differs from frozen v1")
    if record["publication"] != "CREATE_ONCE_APPEND_ONLY":
        raise WeeklyRotationError("weekly issuance publication is not create-once")
    if record["claim_boundary"] != _CLAIM_BOUNDARY:
        raise WeeklyRotationError("weekly claim boundary changed")
    if record["issuance_id"] != _issuance_id(record):
        raise WeeklyRotationError("weekly issuance ID does not match its canonical content")


def canonical_weekly_rotation_issuance_bytes(value: Mapping[str, object]) -> bytes:
    validate_weekly_rotation_issuance(value)
    return _canonical_json_bytes(value)


def weekly_rotation_issuance_path(root: Path, value: Mapping[str, object]) -> Path:
    validate_weekly_rotation_issuance(value)
    week = _mapping(value["target_week"], field="target_week")["week_start"]
    return root / WEEKLY_ROTATION_ISSUANCE_DIRECTORY / f"{week}.json"


def publish_weekly_rotation_issuance(root: Path, value: Mapping[str, object]) -> Path:
    payload = canonical_weekly_rotation_issuance_bytes(value)
    directory = ensure_governed_directory(root / WEEKLY_ROTATION_ISSUANCE_DIRECTORY, root)
    week = _mapping(value["target_week"], field="target_week")["week_start"]
    return safe_write_new_bytes(directory / f"{week}.json", payload, root)


def _resolution_core(record: Mapping[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in record.items() if key != "resolution_id"}


def _resolution_id(record: Mapping[str, Any]) -> str:
    digest = _sha256(_canonical_json_bytes(_resolution_core(record)))[:20].lower()
    return f"{record['weekly_issuance_id']}-resolution-{digest}"


def _window_prices(
    frame: pd.DataFrame,
    *,
    sessions: Sequence[XNYSSession],
    symbols: Sequence[str],
) -> dict[str, dict[str, float]]:
    required = {"date", "symbol", "adjusted_open", "adjusted_close"}
    missing = required.difference(frame.columns)
    if missing:
        raise WeeklyRotationError(f"market frame is missing columns: {', '.join(sorted(missing))}")
    selected = frame.loc[:, sorted(required)].copy()
    try:
        selected["date"] = pd.to_datetime(selected["date"], errors="raise").dt.date
        selected["symbol"] = selected["symbol"].astype(str)
        selected["adjusted_open"] = pd.to_numeric(selected["adjusted_open"], errors="raise")
        selected["adjusted_close"] = pd.to_numeric(selected["adjusted_close"], errors="raise")
    except (TypeError, ValueError):
        raise WeeklyRotationError("market frame contains invalid adjusted prices") from None
    dates = {session.session_date for session in sessions}
    relevant = selected.loc[selected["date"].isin(dates) & selected["symbol"].isin(symbols)]
    if relevant.duplicated(["date", "symbol"]).any():
        raise WeeklyRotationError("market frame contains duplicate weekly date-symbol rows")
    output: dict[str, dict[str, float]] = {}
    for symbol in symbols:
        for session in sessions:
            match = relevant.loc[
                (relevant["date"] == session.session_date) & (relevant["symbol"] == symbol)
            ]
            if len(match) != 1:
                raise WeeklyRotationError(
                    "market frame must contain every target session exactly once"
                )
            _positive(match.iloc[0]["adjusted_open"], field=f"{symbol}.adjusted_open")
            _positive(match.iloc[0]["adjusted_close"], field=f"{symbol}.adjusted_close")
        entry = relevant.loc[
            (relevant["date"] == sessions[0].session_date) & (relevant["symbol"] == symbol)
        ].iloc[0]
        exit_row = relevant.loc[
            (relevant["date"] == sessions[-1].session_date) & (relevant["symbol"] == symbol)
        ].iloc[0]
        entry_open = _positive(entry["adjusted_open"], field=f"{symbol}.entry_open")
        exit_close = _positive(exit_row["adjusted_close"], field=f"{symbol}.exit_close")
        output[symbol] = {
            "entry_adjusted_open": entry_open,
            "exit_adjusted_close": exit_close,
            "gross_return_pct": 100.0 * (exit_close / entry_open - 1.0),
        }
    return output


def build_weekly_rotation_resolution(
    issuance: Mapping[str, object],
    market_frame: pd.DataFrame,
    *,
    resolved_at: datetime | str,
    source_snapshot_id: str,
    source_snapshot_sha256: str,
    source_retrieved_at: datetime | str,
) -> dict[str, object]:
    """Resolve one eligible pair after the fifth target-session close."""
    validate_weekly_rotation_issuance(issuance)
    decision = _mapping(issuance["decision"], field="decision")
    if decision["status"] != "PAIR_ISSUED":
        raise WeeklyRotationError("only a PAIR_ISSUED decision can be resolved")
    target = _mapping(issuance["target_week"], field="target_week")
    week_start = _monday(target["week_start"], field="target_week.week_start")
    sessions = _week_sessions(week_start)
    if not _calendar_eligible(sessions):
        raise WeeklyRotationError("a nonstandard target week cannot be resolved")
    retrieved = _utc(source_retrieved_at, field="source_retrieved_at")
    resolved = _utc(resolved_at, field="resolved_at")
    if retrieved < sessions[-1].close_time or resolved < retrieved:
        raise WeeklyRotationError("resolution source and publication must follow target close")
    from_sector = _mapping(decision["from_sector"], field="from_sector")
    into_sector = _mapping(decision["into_sector"], field="into_sector")
    corroboration_value = decision.get("corroboration")
    corroboration = (
        _mapping(corroboration_value, field="corroboration")
        if isinstance(corroboration_value, Mapping)
        else None
    )
    from_symbol = _text(from_sector["symbol"], field="from.symbol")
    into_symbol = _text(into_sector["symbol"], field="into.symbol")
    symbols = [BENCHMARK, from_symbol, into_symbol]
    if corroboration is not None:
        symbols.append(_text(corroboration["symbol"], field="corroboration.symbol"))
    prices = _window_prices(market_frame, sessions=sessions, symbols=symbols)
    into_return = prices[into_symbol]["gross_return_pct"]
    from_return = prices[from_symbol]["gross_return_pct"]
    spy_return = prices[BENCHMARK]["gross_return_pct"]
    conditions = [
        ("INTO_GT_SPY", into_return > spy_return),
        ("FROM_LT_SPY", from_return < spy_return),
        ("INTO_GT_FROM", into_return > from_return),
    ]
    total_points = sum(met for _, met in conditions)
    primary_result = (
        "CONFIRMED_ROTATION"
        if total_points == 3
        else "PARTIAL_MIXED"
        if total_points == 2
        else "DISCONFIRMED"
    )
    net_into = into_return - 0.10
    trade_result = (
        "TRADE_CAPTURE_WIN" if net_into > 0.0 and into_return > spy_return else "TRADE_CAPTURE_LOSS"
    )
    returns: dict[str, object] = {
        "return_unit": "percent",
        "calculation_basis": "FIRST_ADJUSTED_OPEN_TO_FIFTH_ADJUSTED_CLOSE",
        "spy": {"symbol": BENCHMARK, **prices[BENCHMARK]},
        "from_sector": {"symbol": from_symbol, **prices[from_symbol]},
        "into_sector": {"symbol": into_symbol, **prices[into_symbol]},
        "corroboration": (
            None
            if corroboration is None
            else {"symbol": corroboration["symbol"], **prices[str(corroboration["symbol"])]}
        ),
    }
    issuance_bytes = canonical_weekly_rotation_issuance_bytes(issuance)
    record: dict[str, Any] = {
        "schema_version": WEEKLY_ROTATION_RESOLUTION_SCHEMA_VERSION,
        "policy_binding": {
            "version": WEEKLY_ROTATION_POLICY_VERSION,
            "sha256": WEEKLY_ROTATION_POLICY_SHA256,
        },
        "weekly_issuance_id": issuance["issuance_id"],
        "resolved_at_utc": resolved.isoformat().replace("+00:00", "Z"),
        "source_binding": {
            "snapshot_id": _text(source_snapshot_id, field="source_snapshot_id"),
            "snapshot_sha256": _sha_text(source_snapshot_sha256, field="source_snapshot_sha256"),
            "retrieved_at_utc": retrieved.isoformat().replace("+00:00", "Z"),
        },
        "target_week_binding": {
            "week_start": target["week_start"],
            "entry_session": _mapping(target["entry_session"], field="entry")["session_date"],
            "exit_session": _mapping(target["exit_session"], field="exit")["session_date"],
            "issuance_canonical_byte_count": len(issuance_bytes),
            "issuance_canonical_sha256": _sha256(issuance_bytes),
        },
        "returns": returns,
        "rotation_score": {
            "point_results": [
                {"condition": condition, "met": met, "points": 1 if met else 0}
                for condition, met in conditions
            ],
            "total_points": total_points,
            "maximum_points": 3,
            "primary_result": primary_result,
            "into_minus_from_pct": into_return - from_return,
            "into_minus_spy_pct": into_return - spy_return,
            "from_minus_spy_pct": from_return - spy_return,
        },
        "trade_capture_observation": {
            "round_trip_friction_bps": 10.0,
            "into_gross_return_pct": into_return,
            "into_net_return_pct": net_into,
            "spy_gross_return_pct": spy_return,
            "result": trade_result,
            "role": "SEPARATE_OBSERVATION_DOES_NOT_CHANGE_ROTATION_SCORE",
        },
        "publication": "CREATE_ONCE_APPEND_ONLY",
        "claim_boundary": _CLAIM_BOUNDARY,
    }
    record["resolution_id"] = _resolution_id(record)
    validate_weekly_rotation_resolution(record, issuance=issuance)
    return cast(dict[str, object], record)


_RESOLUTION_KEYS: Final = {
    "schema_version",
    "policy_binding",
    "resolution_id",
    "weekly_issuance_id",
    "resolved_at_utc",
    "source_binding",
    "target_week_binding",
    "returns",
    "rotation_score",
    "trade_capture_observation",
    "publication",
    "claim_boundary",
}


def validate_weekly_rotation_resolution(
    value: Mapping[str, object],
    *,
    issuance: Mapping[str, object] | None = None,
) -> None:
    """Fail closed unless a result exactly implements the frozen point rules."""
    record = _mapping(value, field="weekly resolution")
    _exact_keys(record, _RESOLUTION_KEYS, field="weekly resolution")
    _canonical_json_bytes(record)
    if record["schema_version"] != WEEKLY_ROTATION_RESOLUTION_SCHEMA_VERSION:
        raise WeeklyRotationError("weekly resolution schema differs from frozen v1")
    if record["policy_binding"] != {
        "version": WEEKLY_ROTATION_POLICY_VERSION,
        "sha256": WEEKLY_ROTATION_POLICY_SHA256,
    }:
        raise WeeklyRotationError("weekly resolution policy binding differs from frozen v1")
    resolved = _utc(record["resolved_at_utc"], field="resolved_at_utc")
    source = _mapping(record["source_binding"], field="source_binding")
    _exact_keys(source, {"snapshot_id", "snapshot_sha256", "retrieved_at_utc"}, field="source")
    _text(source["snapshot_id"], field="source.snapshot_id")
    _sha_text(source["snapshot_sha256"], field="source.snapshot_sha256")
    retrieved = _utc(source["retrieved_at_utc"], field="source.retrieved_at_utc")
    if retrieved > resolved:
        raise WeeklyRotationError("resolution precedes its source retrieval")
    binding = _mapping(record["target_week_binding"], field="target_week_binding")
    _exact_keys(
        binding,
        {
            "week_start",
            "entry_session",
            "exit_session",
            "issuance_canonical_byte_count",
            "issuance_canonical_sha256",
        },
        field="target_week_binding",
    )
    week_start = _monday(binding["week_start"], field="target_week_binding.week_start")
    _integer(
        binding["issuance_canonical_byte_count"],
        field="target_week_binding.issuance_canonical_byte_count",
    )
    _sha_text(
        binding["issuance_canonical_sha256"],
        field="target_week_binding.issuance_canonical_sha256",
    )
    sessions = _week_sessions(week_start)
    if not _calendar_eligible(sessions) or retrieved < sessions[-1].close_time:
        raise WeeklyRotationError("resolution does not follow an eligible target week")
    if (
        binding["entry_session"] != sessions[0].session_date.isoformat()
        or binding["exit_session"] != sessions[-1].session_date.isoformat()
    ):
        raise WeeklyRotationError("resolution target sessions are invalid")
    returns = _mapping(record["returns"], field="returns")
    _exact_keys(
        returns,
        {"return_unit", "calculation_basis", "spy", "from_sector", "into_sector", "corroboration"},
        field="returns",
    )
    if (
        returns["return_unit"] != "percent"
        or returns["calculation_basis"] != "FIRST_ADJUSTED_OPEN_TO_FIFTH_ADJUSTED_CLOSE"
    ):
        raise WeeklyRotationError("weekly return basis is invalid")

    def validate_leg(raw: object, *, field: str) -> tuple[str, float]:
        leg = _mapping(raw, field=field)
        _exact_keys(
            leg,
            {"symbol", "entry_adjusted_open", "exit_adjusted_close", "gross_return_pct"},
            field=field,
        )
        symbol = _text(leg["symbol"], field=f"{field}.symbol")
        entry = _float(leg["entry_adjusted_open"], field=f"{field}.entry")
        exit_close = _float(leg["exit_adjusted_close"], field=f"{field}.exit")
        if entry <= 0.0 or exit_close <= 0.0:
            raise WeeklyRotationError(f"{field} prices must be positive")
        expected = 100.0 * (exit_close / entry - 1.0)
        observed = _float(leg["gross_return_pct"], field=f"{field}.return")
        if not math.isclose(observed, expected, rel_tol=1e-12, abs_tol=1e-12):
            raise WeeklyRotationError(f"{field} return conflicts with embedded prices")
        return symbol, observed

    spy_symbol, spy_return = validate_leg(returns["spy"], field="returns.spy")
    from_symbol, from_return = validate_leg(returns["from_sector"], field="returns.from")
    into_symbol, into_return = validate_leg(returns["into_sector"], field="returns.into")
    if spy_symbol != BENCHMARK or from_symbol not in SECTORS or into_symbol not in SECTORS:
        raise WeeklyRotationError("resolution leg symbols are invalid")
    corroboration = returns["corroboration"]
    corroboration_symbol = None
    if corroboration is not None:
        corroboration_symbol, _ = validate_leg(corroboration, field="returns.corroboration")
        if corroboration_symbol not in SECTORS:
            raise WeeklyRotationError("corroboration symbol is invalid")
    score = _mapping(record["rotation_score"], field="rotation_score")
    _exact_keys(
        score,
        {
            "point_results",
            "total_points",
            "maximum_points",
            "primary_result",
            "into_minus_from_pct",
            "into_minus_spy_pct",
            "from_minus_spy_pct",
        },
        field="rotation_score",
    )
    expected_conditions = [
        ("INTO_GT_SPY", into_return > spy_return),
        ("FROM_LT_SPY", from_return < spy_return),
        ("INTO_GT_FROM", into_return > from_return),
    ]
    expected_points = [
        {"condition": condition, "met": met, "points": 1 if met else 0}
        for condition, met in expected_conditions
    ]
    point_results = _sequence(score["point_results"], field="rotation_score.point_results")
    for index, raw_point in enumerate(point_results):
        point = _mapping(raw_point, field=f"rotation_score.point_results[{index}]")
        _exact_keys(point, {"condition", "met", "points"}, field="rotation_score.point")
        _text(point["condition"], field=f"rotation_score.point_results[{index}].condition")
        _boolean(point["met"], field=f"rotation_score.point_results[{index}].met")
        _integer(point["points"], field=f"rotation_score.point_results[{index}].points")
    total_points = _integer(score["total_points"], field="rotation_score.total_points")
    maximum_points = _integer(score["maximum_points"], field="rotation_score.maximum_points")
    total = sum(met for _, met in expected_conditions)
    label = (
        "CONFIRMED_ROTATION" if total == 3 else "PARTIAL_MIXED" if total == 2 else "DISCONFIRMED"
    )
    if (
        not _json_types_and_values_match(list(point_results), expected_points)
        or total_points != total
        or maximum_points != 3
        or score["primary_result"] != label
    ):
        raise WeeklyRotationError("weekly point score conflicts with frozen rules")
    expected_spreads = {
        "into_minus_from_pct": into_return - from_return,
        "into_minus_spy_pct": into_return - spy_return,
        "from_minus_spy_pct": from_return - spy_return,
    }
    for field, expected in expected_spreads.items():
        if not math.isclose(
            _float(score[field], field=f"rotation_score.{field}"),
            expected,
            rel_tol=1e-12,
            abs_tol=1e-12,
        ):
            raise WeeklyRotationError(f"rotation_score.{field} is invalid")
    trade = _mapping(record["trade_capture_observation"], field="trade_capture")
    _exact_keys(
        trade,
        {
            "round_trip_friction_bps",
            "into_gross_return_pct",
            "into_net_return_pct",
            "spy_gross_return_pct",
            "result",
            "role",
        },
        field="trade_capture",
    )
    expected_net = into_return - 0.10
    expected_trade = (
        "TRADE_CAPTURE_WIN"
        if expected_net > 0.0 and into_return > spy_return
        else "TRADE_CAPTURE_LOSS"
    )
    if (
        _float(trade["round_trip_friction_bps"], field="trade.round_trip_friction_bps") != 10.0
        or not math.isclose(
            _float(trade["into_gross_return_pct"], field="trade.gross"), into_return
        )
        or not math.isclose(_float(trade["into_net_return_pct"], field="trade.net"), expected_net)
        or not math.isclose(_float(trade["spy_gross_return_pct"], field="trade.spy"), spy_return)
        or trade["result"] != expected_trade
        or trade["role"] != "SEPARATE_OBSERVATION_DOES_NOT_CHANGE_ROTATION_SCORE"
    ):
        raise WeeklyRotationError("trade-capture observation conflicts with frozen rules")
    if (
        record["publication"] != "CREATE_ONCE_APPEND_ONLY"
        or record["claim_boundary"] != _CLAIM_BOUNDARY
    ):
        raise WeeklyRotationError("resolution publication or claim boundary changed")
    if issuance is not None:
        validate_weekly_rotation_issuance(issuance)
        decision = _mapping(issuance["decision"], field="issuance.decision")
        target = _mapping(issuance["target_week"], field="issuance.target_week")
        issuance_bytes = canonical_weekly_rotation_issuance_bytes(issuance)
        expected_binding = {
            "week_start": target["week_start"],
            "entry_session": _mapping(target["entry_session"], field="entry")["session_date"],
            "exit_session": _mapping(target["exit_session"], field="exit")["session_date"],
            "issuance_canonical_byte_count": len(issuance_bytes),
            "issuance_canonical_sha256": _sha256(issuance_bytes),
        }
        expected_from = _mapping(decision["from_sector"], field="from")["symbol"]
        expected_into = _mapping(decision["into_sector"], field="into")["symbol"]
        expected_corroboration = decision.get("corroboration")
        expected_corroboration_symbol = (
            None
            if expected_corroboration is None
            else _mapping(expected_corroboration, field="corroboration")["symbol"]
        )
        if (
            decision["status"] != "PAIR_ISSUED"
            or record["weekly_issuance_id"] != issuance["issuance_id"]
            or not _json_types_and_values_match(binding, expected_binding)
            or from_symbol != expected_from
            or into_symbol != expected_into
            or corroboration_symbol != expected_corroboration_symbol
        ):
            raise WeeklyRotationError("resolution does not bind the supplied issuance")
    if record["resolution_id"] != _resolution_id(record):
        raise WeeklyRotationError("weekly resolution ID does not match canonical content")


def canonical_weekly_rotation_resolution_bytes(
    value: Mapping[str, object],
    *,
    issuance: Mapping[str, object] | None = None,
) -> bytes:
    validate_weekly_rotation_resolution(value, issuance=issuance)
    return _canonical_json_bytes(value)


def weekly_rotation_resolution_path(root: Path, value: Mapping[str, object]) -> Path:
    validate_weekly_rotation_resolution(value)
    week = _mapping(value["target_week_binding"], field="target_week_binding")["week_start"]
    return root / WEEKLY_ROTATION_RESOLUTION_DIRECTORY / f"{week}.json"


def publish_weekly_rotation_resolution(
    root: Path,
    value: Mapping[str, object],
    *,
    issuance: Mapping[str, object],
) -> Path:
    expected_issuance = canonical_weekly_rotation_issuance_bytes(issuance)
    retained_path = weekly_rotation_issuance_path(root, issuance)
    retained_issuance = safe_read_bytes(retained_path, root, required=False)
    if retained_issuance is None:
        raise WeeklyRotationError(
            "retained weekly issuance is required before resolution publication"
        )
    if retained_issuance != expected_issuance:
        raise WeeklyRotationError("supplied issuance does not match the retained weekly issuance")
    payload = canonical_weekly_rotation_resolution_bytes(value, issuance=issuance)
    directory = ensure_governed_directory(root / WEEKLY_ROTATION_RESOLUTION_DIRECTORY, root)
    week = _mapping(value["target_week_binding"], field="target_week_binding")["week_start"]
    return safe_write_new_bytes(directory / f"{week}.json", payload, root)


def _read_json_mapping(path: Path, raw: bytes) -> dict[str, object]:
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise WeeklyRotationError(f"invalid weekly ledger UTF-8: {path}") from exc
    try:
        value = json.loads(text)
    except json.JSONDecodeError as exc:
        raise WeeklyRotationError(f"invalid weekly ledger JSON: {path}") from exc
    return dict(_mapping(value, field=str(path)))


def _read_directory(
    directory: Path,
    root: Path,
) -> list[tuple[Path, bytes, dict[str, object]]]:
    if not os.path.lexists(directory):
        return []
    inspect_existing_components(directory, root)
    if not directory.is_dir():
        raise WeeklyRotationError(f"weekly ledger path is not a directory: {directory}")
    output: list[tuple[Path, bytes, dict[str, object]]] = []
    for path in sorted(directory.glob("*.json"), key=lambda item: item.name):
        inspect_regular_file(path, root, required=True)
        raw = safe_read_bytes(path, root, required=True)
        if raw is None:  # pragma: no cover
            raise WeeklyRotationError(f"required ledger file is missing: {path}")
        output.append((path, raw, _read_json_mapping(path, raw)))
    return output


def load_weekly_rotation_ledger(
    root: Path,
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    """Load and validate the complete create-once weekly ledger."""
    issuance_entries = _read_directory(root / WEEKLY_ROTATION_ISSUANCE_DIRECTORY, root)
    resolution_entries = _read_directory(root / WEEKLY_ROTATION_RESOLUTION_DIRECTORY, root)
    issuances = [record for _, _, record in issuance_entries]
    resolutions = [record for _, _, record in resolution_entries]
    by_id: dict[str, dict[str, object]] = {}
    weeks: set[str] = set()
    for path, raw, issuance in issuance_entries:
        validate_weekly_rotation_issuance(issuance)
        issuance_id = _text(issuance["issuance_id"], field="issuance_id")
        week = str(_mapping(issuance["target_week"], field="target_week")["week_start"])
        if issuance_id in by_id or week in weeks:
            raise WeeklyRotationError("weekly issuance ledger contains a duplicate ID or week")
        if path.name != f"{week}.json":
            raise WeeklyRotationError("weekly issuance filename does not match its target week")
        if raw != canonical_weekly_rotation_issuance_bytes(issuance):
            raise WeeklyRotationError("weekly issuance bytes are not canonical")
        by_id[issuance_id] = issuance
        weeks.add(week)
    resolved_ids: set[str] = set()
    resolution_ids: set[str] = set()
    resolution_weeks: set[str] = set()
    for path, raw, resolution in resolution_entries:
        validate_weekly_rotation_resolution(resolution)
        issuance_id = _text(resolution.get("weekly_issuance_id"), field="weekly_issuance_id")
        if issuance_id not in by_id:
            raise WeeklyRotationError("weekly resolution is orphaned from the issuance ledger")
        resolution_id = _text(resolution.get("resolution_id"), field="resolution_id")
        week = str(
            _mapping(resolution["target_week_binding"], field="target_week_binding")["week_start"]
        )
        if (
            issuance_id in resolved_ids
            or resolution_id in resolution_ids
            or week in resolution_weeks
        ):
            raise WeeklyRotationError("weekly resolution ledger contains a duplicate resolution")
        issuance = by_id[issuance_id]
        validate_weekly_rotation_resolution(resolution, issuance=issuance)
        if path.name != f"{week}.json":
            raise WeeklyRotationError("weekly resolution filename does not match its target week")
        if raw != canonical_weekly_rotation_resolution_bytes(resolution, issuance=issuance):
            raise WeeklyRotationError("weekly resolution bytes are not canonical")
        resolved_ids.add(issuance_id)
        resolution_ids.add(resolution_id)
        resolution_weeks.add(week)
    return issuances, resolutions


def build_weekly_rotation_view(
    issuances: Sequence[Mapping[str, object]],
    resolutions: Sequence[Mapping[str, object]],
) -> dict[str, object]:
    """Build a deterministic dashboard-ready view from immutable artifacts only."""
    ordered = sorted(
        issuances,
        key=lambda item: str(_mapping(item["target_week"], field="target_week")["week_start"]),
    )
    by_id: dict[str, Mapping[str, object]] = {}
    retained_weeks: list[date] = []
    for issuance in ordered:
        validate_weekly_rotation_issuance(issuance)
        issuance_id = _text(issuance["issuance_id"], field="issuance_id")
        week = _date(
            _mapping(issuance["target_week"], field="target_week")["week_start"],
            field="week_start",
        )
        if issuance_id in by_id or week in retained_weeks:
            raise WeeklyRotationError("weekly view received duplicate issuance data")
        by_id[issuance_id] = issuance
        retained_weeks.append(week)
    resolution_by_id: dict[str, Mapping[str, object]] = {}
    for resolution in resolutions:
        issuance_id = _text(resolution.get("weekly_issuance_id"), field="weekly_issuance_id")
        if issuance_id not in by_id or issuance_id in resolution_by_id:
            raise WeeklyRotationError("weekly view received a duplicate or unbound resolution")
        validate_weekly_rotation_resolution(resolution, issuance=by_id[issuance_id])
        resolution_by_id[issuance_id] = resolution
    rows: list[dict[str, object]] = []
    for issuance in ordered:
        decision = _mapping(issuance["decision"], field="decision")
        target = _mapping(issuance["target_week"], field="target_week")
        cutoff = _mapping(issuance["information_cutoff"], field="information_cutoff")
        issuance_id = str(issuance["issuance_id"])
        resolved_record = resolution_by_id.get(issuance_id)
        score = (
            _mapping(resolved_record["rotation_score"], field="rotation_score")
            if resolved_record is not None
            else None
        )
        returns = (
            _mapping(resolved_record["returns"], field="returns")
            if resolved_record is not None
            else None
        )
        trade = (
            _mapping(resolved_record["trade_capture_observation"], field="trade")
            if resolved_record is not None
            else None
        )
        rows.append(
            {
                "week_start": target["week_start"],
                "week_end": target["week_end"],
                "information_cutoff": cutoff["session_date"],
                "issued_at_utc": issuance["issued_at_utc"],
                "decision_status": decision["status"],
                "reason": decision["reason"],
                "from_sector": decision["from_sector"],
                "into_sector": decision["into_sector"],
                "corroboration": decision["corroboration"],
                "outcome_status": (
                    score["primary_result"]
                    if score is not None
                    else "PENDING"
                    if decision["status"] == "PAIR_ISSUED"
                    else "NOT_SCORABLE"
                ),
                "points": None if score is None else score["total_points"],
                "returns": returns,
                "rotation_score": score,
                "trade_capture_observation": trade,
                "issuance_id": issuance_id,
                "resolution_id": (
                    None if resolved_record is None else resolved_record["resolution_id"]
                ),
            }
        )
    resolved_scores = [
        _mapping(resolution["rotation_score"], field="rotation_score")
        for resolution in resolution_by_id.values()
    ]
    confirmed = sum(item["primary_result"] == "CONFIRMED_ROTATION" for item in resolved_scores)
    partial = sum(item["primary_result"] == "PARTIAL_MIXED" for item in resolved_scores)
    disconfirmed = sum(item["primary_result"] == "DISCONFIRMED" for item in resolved_scores)
    spreads = [float(item["into_minus_from_pct"]) for item in resolved_scores]
    into_spy = [float(item["into_minus_spy_pct"]) for item in resolved_scores]
    from_spy = [float(item["from_minus_spy_pct"]) for item in resolved_scores]
    statuses = [str(_mapping(item["decision"], field="decision")["status"]) for item in ordered]
    expected = 0
    gaps = 0
    if retained_weeks:
        expected = ((retained_weeks[-1] - WEEKLY_ROTATION_FIRST_TARGET_WEEK).days // 7) + 1
        expected_set = {
            WEEKLY_ROTATION_FIRST_TARGET_WEEK + timedelta(days=7 * index)
            for index in range(expected)
        }
        gaps = len(expected_set.difference(retained_weeks))
    misses = statuses.count("OPERATIONAL_MISS")
    timely = len(ordered) - misses
    coverage_pct = None if expected == 0 else 100.0 * timely / expected

    def mean(values: Sequence[float]) -> float | None:
        return statistics.fmean(values) if values else None

    def median(values: Sequence[float]) -> float | None:
        return statistics.median(values) if values else None

    view: dict[str, object] = {
        "schema_version": WEEKLY_ROTATION_VIEW_SCHEMA_VERSION,
        "current_decision": rows[-1] if rows else None,
        "weeks": rows,
        "scorecard": {
            "scheduled_decision_count": len(ordered),
            "pair_issued_count": statuses.count("PAIR_ISSUED"),
            "resolved_pair_count": len(resolved_scores),
            "unresolved_pair_count": statuses.count("PAIR_ISSUED") - len(resolved_scores),
            "confirmed_rotation_count": confirmed,
            "partial_mixed_count": partial,
            "disconfirmed_count": disconfirmed,
            "full_confirmation_rate_pct": (
                None if not resolved_scores else 100.0 * confirmed / len(resolved_scores)
            ),
            "calendar_abstention_count": statuses.count("CALENDAR_ABSTENTION"),
            "evidence_abstention_count": statuses.count("EVIDENCE_ABSTENTION"),
            "operational_miss_count": misses,
            "expected_week_count": expected,
            "retained_week_count": len(ordered),
            "unrecorded_week_gap_count": gaps,
            "operational_coverage_pct": coverage_pct,
            "mean_into_minus_from_pct": mean(spreads),
            "median_into_minus_from_pct": median(spreads),
            "mean_into_minus_spy_pct": mean(into_spy),
            "median_into_minus_spy_pct": median(into_spy),
            "mean_from_minus_spy_pct": mean(from_spy),
            "median_from_minus_spy_pct": median(from_spy),
            "minimum_weeks_before_rule_change": 26,
        },
        "claim_boundary": _CLAIM_BOUNDARY,
    }
    _canonical_json_bytes(view)
    return view
