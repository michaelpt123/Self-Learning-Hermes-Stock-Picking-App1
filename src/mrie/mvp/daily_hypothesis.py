"""Prospective daily FROM-to-INTO sector-rotation research ledger.

This track is intentionally separate from the frozen next-day action-quality
gate.  It always selects one best-available pair when the complete 11-sector
evidence set is available, while keeping ``actionable`` false and preserving
the existing gate's independent cash/no-cash conclusion.
"""

from __future__ import annotations

import json
import math
import os
from collections.abc import Mapping, Sequence
from datetime import UTC, date, datetime
from hashlib import sha256
from pathlib import Path
from typing import Any, Final, TypedDict, cast

import pandas as pd  # type: ignore[import-untyped]

from mrie.mvp.config import BENCHMARK, SECTOR_NAMES, SECTORS
from mrie.paths import (
    ensure_governed_directory,
    inspect_existing_components,
    inspect_regular_file,
    safe_read_bytes,
    safe_write_new_bytes,
)


class DailyHypothesisError(ValueError):
    """The daily research hypothesis violates its frozen v1 contract."""


DAILY_HYPOTHESIS_POLICY_VERSION: Final = "mrie.mvp.daily_from_into.v1"
DAILY_HYPOTHESIS_COHORT_ID: Final = "daily-from-into-v1-2026-12-14"
DAILY_HYPOTHESIS_FIRST_TARGET: Final = date(2026, 12, 14)
DAILY_HYPOTHESIS_ISSUANCE_SCHEMA: Final = "mrie.daily_hypothesis_issuance.v1"
DAILY_HYPOTHESIS_RESOLUTION_SCHEMA: Final = "mrie.daily_hypothesis_resolution.v1"
DAILY_HYPOTHESIS_OUTCOME_DIAGNOSTIC_SCHEMA: Final = "mrie.daily_hypothesis_outcome_diagnostic.v1"
DAILY_HYPOTHESIS_VIEW_SCHEMA: Final = "mrie.daily_hypothesis_view.v1"
DAILY_HYPOTHESIS_ISSUANCE_DIRECTORY: Final = Path("data/mvp/daily_hypotheses/v1/issuances")
DAILY_HYPOTHESIS_RESOLUTION_DIRECTORY: Final = Path("data/mvp/daily_hypotheses/v1/resolutions")
DAILY_HYPOTHESIS_TIE_EPSILON_PCT: Final = 0.01
DAILY_HYPOTHESIS_FRICTION_BPS: Final = 10.0

_EVIDENCE_FACTORS: Final = (
    "rank",
    "relative_strength_5",
    "momentum_acceleration",
    "trend",
    "volume_confirmation",
    "score_change_5",
)
_SECTOR_ORDER: Final = {symbol: index for index, symbol in enumerate(SECTORS)}
_CLAIM_BOUNDARY: Final = (
    "Research hypothesis only. Not investment advice, not a trade instruction, "
    "and not authority to deploy cash or place an order. Price and volume are "
    "demand/flow proxies, not observed institutional fund flows."
)
_POLICY: Final = {
    "version": DAILY_HYPOTHESIS_POLICY_VERSION,
    "cohort_id": DAILY_HYPOTHESIS_COHORT_ID,
    "first_target_session": DAILY_HYPOTHESIS_FIRST_TARGET.isoformat(),
    "universe": list(SECTORS),
    "benchmark": BENCHMARK,
    "selection": {
        "into_order": [
            "signal_votes descending",
            "rank ascending",
            "score_change_5 descending",
            "relative_strength_5 descending",
            "fixed sector order ascending",
        ],
        "from_order": [
            "signal_votes ascending",
            "rank descending",
            "score_change_5 ascending",
            "relative_strength_5 ascending",
            "fixed sector order ascending",
        ],
        "from_must_differ_from_into": True,
        "outcome_independent": True,
    },
    "horizon": "NEXT_VALID_XNYS_SESSION_OPEN_TO_CLOSE",
    "primary_score": "INTO_RETURN_PCT_MINUS_FROM_RETURN_PCT",
    "tie_epsilon_pct": DAILY_HYPOTHESIS_TIE_EPSILON_PCT,
    "into_round_trip_cost_diagnostic_bps": DAILY_HYPOTHESIS_FRICTION_BPS,
    "win_rate_target_pct": 65.0,
    "win_rate_target_is_not_adaptive_tuning": True,
    "publication": "CREATE_ONCE_APPEND_ONLY_NO_BACKFILL",
}


def _canonical_json_bytes(value: object) -> bytes:
    try:
        text = json.dumps(
            value,
            allow_nan=False,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        )
    except (TypeError, ValueError) as exc:
        raise DailyHypothesisError("daily hypothesis is not canonical JSON") from exc
    return (text + "\n").encode("utf-8")


def _sha256(value: bytes) -> str:
    return sha256(value).hexdigest().upper()


DAILY_HYPOTHESIS_POLICY_SHA256: Final = _sha256(_canonical_json_bytes(_POLICY))


def _mapping(value: object, *, field: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise DailyHypothesisError(f"{field} must be an object")
    return cast(Mapping[str, Any], value)


def _text(value: object, *, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise DailyHypothesisError(f"{field} must be a non-empty string")
    return value.strip()


def _finite(value: object, *, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DailyHypothesisError(f"{field} must be numeric")
    result = float(value)
    if not math.isfinite(result):
        raise DailyHypothesisError(f"{field} must be finite")
    return result


def _integer(value: object, *, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise DailyHypothesisError(f"{field} must be an integer")
    return value


def _date(value: object, *, field: str) -> date:
    text = _text(value, field=field)
    try:
        parsed = date.fromisoformat(text)
    except ValueError as exc:
        raise DailyHypothesisError(f"{field} must be an ISO date") from exc
    if parsed.isoformat() != text:
        raise DailyHypothesisError(f"{field} must use canonical ISO form")
    return parsed


def _utc(value: object, *, field: str) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    else:
        text = _text(value, field=field)
        try:
            parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError as exc:
            raise DailyHypothesisError(f"{field} must be an ISO timestamp") from exc
    if parsed.tzinfo is None:
        raise DailyHypothesisError(f"{field} must include a timezone")
    return parsed.astimezone(UTC)


def _utc_text(value: object, *, field: str) -> str:
    return _utc(value, field=field).isoformat().replace("+00:00", "Z")


def _sha_text(value: object, *, field: str) -> str:
    text = _text(value, field=field).upper()
    if len(text) != 64 or any(character not in "0123456789ABCDEF" for character in text):
        raise DailyHypothesisError(f"{field} must be an uppercase SHA-256")
    return text


def _evidence_values(row: Mapping[str, Any], *, symbol: str) -> dict[str, float]:
    raw = row.get("evidence")
    if not isinstance(raw, list):
        raise DailyHypothesisError(f"{symbol} evidence must be a list")
    evidence: dict[str, float] = {}
    vote_total = 0
    seen: set[str] = set()
    for item_value in raw:
        item = _mapping(item_value, field=f"{symbol}.evidence")
        factor = _text(item.get("factor"), field=f"{symbol}.factor")
        if factor not in _EVIDENCE_FACTORS or factor in seen:
            raise DailyHypothesisError(f"{symbol} evidence factors are incomplete or duplicated")
        seen.add(factor)
        evidence[factor] = _finite(item.get("value"), field=f"{symbol}.{factor}")
        vote = _integer(item.get("vote"), field=f"{symbol}.{factor}.vote")
        if vote not in {-1, 0, 1}:
            raise DailyHypothesisError(f"{symbol}.{factor}.vote is invalid")
        vote_total += vote
    if seen != set(_EVIDENCE_FACTORS):
        raise DailyHypothesisError(f"{symbol} is missing required evidence factors")
    declared_votes = _integer(row.get("signal_votes"), field=f"{symbol}.signal_votes")
    if declared_votes != vote_total:
        raise DailyHypothesisError(f"{symbol} signal votes do not match its evidence")
    evidence["signal_votes"] = float(vote_total)
    return evidence


class _Candidate(TypedDict):
    symbol: str
    sector: str
    scenario: object
    source_status: object
    signal_votes: int
    rank: int
    score_change_5: float
    relative_strength_5: float


def _candidate_table(next_day_result: Mapping[str, object]) -> list[_Candidate]:
    raw = next_day_result.get("live_hypotheses")
    if not isinstance(raw, list):
        raise DailyHypothesisError("live_hypotheses must be a list")
    by_symbol: dict[str, _Candidate] = {}
    for row_value in raw:
        row = _mapping(row_value, field="live hypothesis")
        symbol = _text(row.get("symbol"), field="live hypothesis.symbol").upper()
        if symbol not in _SECTOR_ORDER or symbol in by_symbol:
            raise DailyHypothesisError(
                "daily hypothesis requires each official sector exactly once"
            )
        evidence = _evidence_values(row, symbol=symbol)
        rank_value = evidence["rank"]
        if not rank_value.is_integer() or not 1 <= rank_value <= len(SECTORS):
            raise DailyHypothesisError(f"{symbol} rank is outside the official universe")
        by_symbol[symbol] = {
            "symbol": symbol,
            "sector": SECTOR_NAMES[symbol],
            "scenario": _text(row.get("scenario"), field=f"{symbol}.scenario"),
            "source_status": _text(row.get("status"), field=f"{symbol}.status"),
            "signal_votes": int(evidence["signal_votes"]),
            "rank": int(rank_value),
            "score_change_5": evidence["score_change_5"],
            "relative_strength_5": evidence["relative_strength_5"],
        }
    if set(by_symbol) != set(SECTORS):
        missing = ", ".join(symbol for symbol in SECTORS if symbol not in by_symbol)
        raise DailyHypothesisError(f"daily hypothesis sector universe is incomplete: {missing}")
    return [by_symbol[symbol] for symbol in SECTORS]


def _select_pair(candidates: Sequence[_Candidate]) -> tuple[_Candidate, _Candidate]:
    if len(candidates) != len(SECTORS):
        raise DailyHypothesisError("daily pair selection requires 11 sectors")

    def into_key(item: _Candidate) -> tuple[float, float, float, float, int]:
        return (
            -float(item["signal_votes"]),
            float(item["rank"]),
            -float(item["score_change_5"]),
            -float(item["relative_strength_5"]),
            _SECTOR_ORDER[item["symbol"]],
        )

    into = min(candidates, key=into_key)
    remaining = [item for item in candidates if item["symbol"] != into["symbol"]]

    def from_key(item: _Candidate) -> tuple[float, float, float, float, int]:
        return (
            float(item["signal_votes"]),
            -float(item["rank"]),
            float(item["score_change_5"]),
            float(item["relative_strength_5"]),
            _SECTOR_ORDER[item["symbol"]],
        )

    from_sector = min(remaining, key=from_key)
    return from_sector, into


def _sector_summary(value: Mapping[str, object]) -> dict[str, object]:
    return {
        "symbol": value["symbol"],
        "sector": value["sector"],
        "signal_votes": value["signal_votes"],
        "rank": value["rank"],
        "score_change_5": value["score_change_5"],
        "relative_strength_5": value["relative_strength_5"],
    }


def _issuance_core(record: Mapping[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in record.items() if key != "issuance_id"}


def _issuance_id(record: Mapping[str, Any]) -> str:
    target = _mapping(record["target_session"], field="target_session")["session_date"]
    digest = _sha256(_canonical_json_bytes(_issuance_core(record)))[:20].lower()
    return f"mrie-daily-rotation-{target}-{digest}"


def build_daily_hypothesis_issuance(
    next_day_result: Mapping[str, object],
    *,
    issued_at: datetime | str,
    source_snapshot_id: str,
    source_snapshot_sha256: str,
    source_retrieved_at: datetime | str,
) -> dict[str, object]:
    """Build one immutable daily pair using information known before target open."""
    source_session = _date(next_day_result.get("as_of_date"), field="as_of_date")
    target_value = _mapping(next_day_result.get("target_session"), field="target_session")
    target_date = _date(target_value.get("session_date"), field="target_session.session_date")
    target_open = _utc(target_value.get("open_utc"), field="target_session.open_utc")
    target_close = _utc(target_value.get("close_utc"), field="target_session.close_utc")
    issued = _utc(issued_at, field="issued_at")
    retrieved = _utc(source_retrieved_at, field="source_retrieved_at")
    if target_date < DAILY_HYPOTHESIS_FIRST_TARGET:
        raise DailyHypothesisError("daily v1 cannot backfill a pre-cohort target")
    if source_session >= target_date or issued >= target_open or retrieved > issued:
        raise DailyHypothesisError("daily issuance violates its source/target time boundary")
    if target_close <= target_open:
        raise DailyHypothesisError("target close must follow target open")

    candidates = _candidate_table(next_day_result)
    from_sector, into_sector = _select_pair(candidates)
    headline = _mapping(next_day_result.get("headline"), field="headline")
    headline_status = _text(headline.get("status"), field="headline.status")
    headline_symbol = headline.get("target_symbol")
    gate_matches_into = (
        headline_status == "WORKING_HYPOTHESIS"
        and isinstance(headline_symbol, str)
        and headline_symbol == into_sector["symbol"]
    )
    vote_spread = into_sector["signal_votes"] - from_sector["signal_votes"]
    confidence = "MODERATE_EVIDENCE" if vote_spread >= 6 else "LOW_BEST_AVAILABLE"
    if gate_matches_into:
        confidence = "ACTION_GATE_ALIGNED"
    reason = (
        f"{into_sector['symbol']} ranked strongest under the frozen daily order "
        f"({into_sector['signal_votes']:+d} votes, rank {into_sector['rank']}); "
        f"{from_sector['symbol']} ranked weakest ({from_sector['signal_votes']:+d} votes, "
        f"rank {from_sector['rank']})."
    )
    record: dict[str, Any] = {
        "schema_version": DAILY_HYPOTHESIS_ISSUANCE_SCHEMA,
        "policy_binding": {
            "version": DAILY_HYPOTHESIS_POLICY_VERSION,
            "sha256": DAILY_HYPOTHESIS_POLICY_SHA256,
        },
        "cohort_id": DAILY_HYPOTHESIS_COHORT_ID,
        "issuance_id": "PENDING",
        "issued_at_utc": issued.isoformat().replace("+00:00", "Z"),
        "knowledge_cutoff": {
            "source_session": source_session.isoformat(),
            "description": f"Official close of XNYS session {source_session.isoformat()}",
        },
        "source_binding": {
            "snapshot_id": _text(source_snapshot_id, field="source_snapshot_id"),
            "snapshot_sha256": _sha_text(source_snapshot_sha256, field="source_snapshot_sha256"),
            "retrieved_at_utc": retrieved.isoformat().replace("+00:00", "Z"),
        },
        "target_session": {
            "session_date": target_date.isoformat(),
            "open_utc": target_open.isoformat().replace("+00:00", "Z"),
            "close_utc": target_close.isoformat().replace("+00:00", "Z"),
            "is_early_close": bool(target_value.get("is_early_close")),
        },
        "universe": {"benchmark": BENCHMARK, "sectors": list(SECTORS)},
        "candidate_table": candidates,
        "decision": {
            "status": "PAIR_ISSUED",
            "from_sector": _sector_summary(from_sector),
            "into_sector": _sector_summary(into_sector),
            "expectation": "INTO_OUTPERFORMS_FROM_DURING_TARGET_OPEN_TO_CLOSE",
            "reason": reason,
            "confidence": confidence,
            "actionable": False,
        },
        "actionability_gate": {
            "policy": "mrie.next_day_policy.v1",
            "status": headline_status,
            "scenario": headline.get("scenario"),
            "target_symbol": headline_symbol,
            "aligned_with_into": gate_matches_into,
            "role": "SEPARATE_CASH_QUALITY_GATE_DOES_NOT_CHANGE_DAILY_PAIR",
        },
        "scoring": {
            "measurement_window": "TARGET_ADJUSTED_OPEN_TO_TARGET_ADJUSTED_CLOSE",
            "primary_metric": "INTO_RETURN_PCT_MINUS_FROM_RETURN_PCT",
            "tie_epsilon_pct": DAILY_HYPOTHESIS_TIE_EPSILON_PCT,
            "into_round_trip_cost_diagnostic_bps": DAILY_HYPOTHESIS_FRICTION_BPS,
            "spy_role": "SECONDARY_DIAGNOSTIC_ONLY",
        },
        "publication": "CREATE_ONCE_APPEND_ONLY",
        "claim_boundary": _CLAIM_BOUNDARY,
    }
    record["issuance_id"] = _issuance_id(record)
    validate_daily_hypothesis_issuance(record)
    return cast(dict[str, object], record)


_ISSUANCE_KEYS: Final = {
    "schema_version",
    "policy_binding",
    "cohort_id",
    "issuance_id",
    "issued_at_utc",
    "knowledge_cutoff",
    "source_binding",
    "target_session",
    "universe",
    "candidate_table",
    "decision",
    "actionability_gate",
    "scoring",
    "publication",
    "claim_boundary",
}


def validate_daily_hypothesis_issuance(record: Mapping[str, object]) -> None:
    """Fail closed unless an issuance matches the frozen daily v1 semantics."""
    value = _mapping(record, field="daily issuance")
    if set(value) != _ISSUANCE_KEYS:
        raise DailyHypothesisError("daily issuance top-level fields changed")
    _canonical_json_bytes(value)
    if value["schema_version"] != DAILY_HYPOTHESIS_ISSUANCE_SCHEMA:
        raise DailyHypothesisError("daily issuance schema changed")
    if (
        value["policy_binding"]
        != {
            "version": DAILY_HYPOTHESIS_POLICY_VERSION,
            "sha256": DAILY_HYPOTHESIS_POLICY_SHA256,
        }
        or value["cohort_id"] != DAILY_HYPOTHESIS_COHORT_ID
    ):
        raise DailyHypothesisError("daily policy binding changed")
    issued = _utc(value["issued_at_utc"], field="issued_at_utc")
    cutoff = _mapping(value["knowledge_cutoff"], field="knowledge_cutoff")
    source_date = _date(cutoff.get("source_session"), field="source_session")
    source = _mapping(value["source_binding"], field="source_binding")
    _text(source.get("snapshot_id"), field="source.snapshot_id")
    _sha_text(source.get("snapshot_sha256"), field="source.snapshot_sha256")
    retrieved = _utc(source.get("retrieved_at_utc"), field="source.retrieved_at_utc")
    target = _mapping(value["target_session"], field="target_session")
    target_date = _date(target.get("session_date"), field="target.session_date")
    target_open = _utc(target.get("open_utc"), field="target.open_utc")
    target_close = _utc(target.get("close_utc"), field="target.close_utc")
    if (
        target_date < DAILY_HYPOTHESIS_FIRST_TARGET
        or source_date >= target_date
        or retrieved > issued
        or issued >= target_open
        or target_close <= target_open
    ):
        raise DailyHypothesisError("daily issuance time boundary is invalid")
    if value["universe"] != {"benchmark": BENCHMARK, "sectors": list(SECTORS)}:
        raise DailyHypothesisError("daily issuance universe changed")
    candidates_value = value["candidate_table"]
    if not isinstance(candidates_value, list):
        raise DailyHypothesisError("candidate_table must be a list")
    candidates = [dict(_mapping(item, field="candidate")) for item in candidates_value]
    if [item.get("symbol") for item in candidates] != list(SECTORS):
        raise DailyHypothesisError("candidate table is not the complete fixed universe")
    for item in candidates:
        symbol = _text(item.get("symbol"), field="candidate.symbol")
        if (
            set(item)
            != {
                "symbol",
                "sector",
                "scenario",
                "source_status",
                "signal_votes",
                "rank",
                "score_change_5",
                "relative_strength_5",
            }
            or item.get("sector") != SECTOR_NAMES[symbol]
        ):
            raise DailyHypothesisError("candidate table shape or sector identity changed")
        _integer(item.get("signal_votes"), field=f"{symbol}.signal_votes")
        rank = _integer(item.get("rank"), field=f"{symbol}.rank")
        if not 1 <= rank <= len(SECTORS):
            raise DailyHypothesisError("candidate rank is invalid")
        _finite(item.get("score_change_5"), field=f"{symbol}.score_change_5")
        _finite(item.get("relative_strength_5"), field=f"{symbol}.relative_strength_5")
    expected_from, expected_into = _select_pair(cast(list[_Candidate], candidates))
    decision = _mapping(value["decision"], field="decision")
    if (
        decision.get("status") != "PAIR_ISSUED"
        or decision.get("from_sector") != _sector_summary(expected_from)
        or decision.get("into_sector") != _sector_summary(expected_into)
        or decision.get("expectation") != "INTO_OUTPERFORMS_FROM_DURING_TARGET_OPEN_TO_CLOSE"
        or decision.get("actionable") is not False
    ):
        raise DailyHypothesisError("daily pair conflicts with the frozen selector")
    _text(decision.get("reason"), field="decision.reason")
    _text(decision.get("confidence"), field="decision.confidence")
    gate = _mapping(value["actionability_gate"], field="actionability_gate")
    if gate.get("policy") != "mrie.next_day_policy.v1" or gate.get("role") != (
        "SEPARATE_CASH_QUALITY_GATE_DOES_NOT_CHANGE_DAILY_PAIR"
    ):
        raise DailyHypothesisError("daily actionability boundary changed")
    if value["scoring"] != {
        "measurement_window": "TARGET_ADJUSTED_OPEN_TO_TARGET_ADJUSTED_CLOSE",
        "primary_metric": "INTO_RETURN_PCT_MINUS_FROM_RETURN_PCT",
        "tie_epsilon_pct": DAILY_HYPOTHESIS_TIE_EPSILON_PCT,
        "into_round_trip_cost_diagnostic_bps": DAILY_HYPOTHESIS_FRICTION_BPS,
        "spy_role": "SECONDARY_DIAGNOSTIC_ONLY",
    }:
        raise DailyHypothesisError("daily scoring contract changed")
    if value["publication"] != "CREATE_ONCE_APPEND_ONLY" or value["claim_boundary"] != (
        _CLAIM_BOUNDARY
    ):
        raise DailyHypothesisError("daily publication or claim boundary changed")
    if value["issuance_id"] != _issuance_id(value):
        raise DailyHypothesisError("daily issuance ID does not match canonical content")


def canonical_daily_hypothesis_issuance_bytes(record: Mapping[str, object]) -> bytes:
    validate_daily_hypothesis_issuance(record)
    return _canonical_json_bytes(record)


def daily_hypothesis_issuance_path(root: Path, record: Mapping[str, object]) -> Path:
    validate_daily_hypothesis_issuance(record)
    target = _mapping(record["target_session"], field="target_session")["session_date"]
    return root / DAILY_HYPOTHESIS_ISSUANCE_DIRECTORY / f"{target}.json"


def publish_daily_hypothesis_issuance(root: Path, record: Mapping[str, object]) -> Path:
    payload = canonical_daily_hypothesis_issuance_bytes(record)
    directory = ensure_governed_directory(root / DAILY_HYPOTHESIS_ISSUANCE_DIRECTORY, root)
    target = _mapping(record["target_session"], field="target_session")["session_date"]
    return safe_write_new_bytes(directory / f"{target}.json", payload, root)


def _target_prices(
    frame: pd.DataFrame,
    *,
    target_date: date,
    symbols: Sequence[str],
) -> dict[str, dict[str, float]]:
    required = {"date", "symbol", "adjusted_open", "adjusted_close"}
    missing = required.difference(frame.columns)
    if missing:
        raise DailyHypothesisError(f"market frame is missing columns: {', '.join(sorted(missing))}")
    selected = frame.loc[:, sorted(required)].copy()
    try:
        selected["date"] = pd.to_datetime(selected["date"], errors="raise").dt.date
        selected["symbol"] = selected["symbol"].astype(str).str.upper()
        selected["adjusted_open"] = pd.to_numeric(selected["adjusted_open"], errors="raise")
        selected["adjusted_close"] = pd.to_numeric(selected["adjusted_close"], errors="raise")
    except (TypeError, ValueError):
        raise DailyHypothesisError("market frame contains invalid target prices") from None
    relevant = selected.loc[(selected["date"] == target_date) & selected["symbol"].isin(symbols)]
    if relevant.duplicated(["date", "symbol"]).any():
        raise DailyHypothesisError("market frame contains duplicate target rows")
    output: dict[str, dict[str, float]] = {}
    for symbol in symbols:
        match = relevant.loc[relevant["symbol"] == symbol]
        if len(match) != 1:
            raise DailyHypothesisError("market frame must contain every target symbol once")
        open_value = _finite(match.iloc[0]["adjusted_open"], field=f"{symbol}.open")
        close_value = _finite(match.iloc[0]["adjusted_close"], field=f"{symbol}.close")
        if open_value <= 0.0 or close_value <= 0.0:
            raise DailyHypothesisError("target adjusted prices must be positive")
        output[symbol] = {
            "adjusted_open": open_value,
            "adjusted_close": close_value,
            "open_to_close_return_pct": 100.0 * (close_value / open_value - 1.0),
        }
    return output


def _resolution_core(record: Mapping[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in record.items() if key != "resolution_id"}


def _resolution_id(record: Mapping[str, Any]) -> str:
    digest = _sha256(_canonical_json_bytes(_resolution_core(record)))[:20].lower()
    return f"{record['daily_issuance_id']}-resolution-{digest}"


def build_daily_hypothesis_resolution(
    issuance: Mapping[str, object],
    market_frame: pd.DataFrame,
    *,
    resolved_at: datetime | str,
    source_snapshot_id: str,
    source_snapshot_sha256: str,
    source_retrieved_at: datetime | str,
) -> dict[str, object]:
    """Resolve one daily pair after the complete target session close."""
    validate_daily_hypothesis_issuance(issuance)
    target = _mapping(issuance["target_session"], field="target_session")
    target_date = _date(target["session_date"], field="target.session_date")
    target_close = _utc(target["close_utc"], field="target.close_utc")
    retrieved = _utc(source_retrieved_at, field="source_retrieved_at")
    resolved = _utc(resolved_at, field="resolved_at")
    if retrieved < target_close or resolved < retrieved:
        raise DailyHypothesisError("daily resolution must follow the target close and retrieval")
    decision = _mapping(issuance["decision"], field="decision")
    from_sector = _mapping(decision["from_sector"], field="from_sector")
    into_sector = _mapping(decision["into_sector"], field="into_sector")
    from_symbol = _text(from_sector["symbol"], field="from.symbol")
    into_symbol = _text(into_sector["symbol"], field="into.symbol")
    prices = _target_prices(
        market_frame,
        target_date=target_date,
        symbols=[into_symbol, from_symbol, BENCHMARK],
    )
    into_return = prices[into_symbol]["open_to_close_return_pct"]
    from_return = prices[from_symbol]["open_to_close_return_pct"]
    spy_return = prices[BENCHMARK]["open_to_close_return_pct"]
    spread = into_return - from_return
    outcome = (
        "WIN"
        if spread > DAILY_HYPOTHESIS_TIE_EPSILON_PCT
        else "LOSS"
        if spread < -DAILY_HYPOTHESIS_TIE_EPSILON_PCT
        else "TIE"
    )
    issuance_bytes = canonical_daily_hypothesis_issuance_bytes(issuance)
    record: dict[str, Any] = {
        "schema_version": DAILY_HYPOTHESIS_RESOLUTION_SCHEMA,
        "policy_binding": {
            "version": DAILY_HYPOTHESIS_POLICY_VERSION,
            "sha256": DAILY_HYPOTHESIS_POLICY_SHA256,
        },
        "resolution_id": "PENDING",
        "daily_issuance_id": issuance["issuance_id"],
        "resolved_at_utc": resolved.isoformat().replace("+00:00", "Z"),
        "source_binding": {
            "snapshot_id": _text(source_snapshot_id, field="source_snapshot_id"),
            "snapshot_sha256": _sha_text(source_snapshot_sha256, field="source_snapshot_sha256"),
            "retrieved_at_utc": retrieved.isoformat().replace("+00:00", "Z"),
        },
        "issuance_binding": {
            "target_session": target_date.isoformat(),
            "canonical_byte_count": len(issuance_bytes),
            "canonical_sha256": _sha256(issuance_bytes),
        },
        "returns": {
            "return_unit": "percent",
            "calculation_basis": "TARGET_ADJUSTED_OPEN_TO_TARGET_ADJUSTED_CLOSE",
            "into_sector": {"symbol": into_symbol, **prices[into_symbol]},
            "from_sector": {"symbol": from_symbol, **prices[from_symbol]},
            "spy": {"symbol": BENCHMARK, **prices[BENCHMARK]},
        },
        "evaluation": {
            "primary_result": outcome,
            "into_minus_from_pct": spread,
            "tie_epsilon_pct": DAILY_HYPOTHESIS_TIE_EPSILON_PCT,
            "into_minus_spy_pct": into_return - spy_return,
            "from_minus_spy_pct": from_return - spy_return,
            "into_net_after_cost_diagnostic_pct": (
                into_return - DAILY_HYPOTHESIS_FRICTION_BPS / 100.0
            ),
            "cost_diagnostic_changes_primary_result": False,
        },
        "publication": "CREATE_ONCE_APPEND_ONLY",
        "claim_boundary": _CLAIM_BOUNDARY,
    }
    record["resolution_id"] = _resolution_id(record)
    validate_daily_hypothesis_resolution(record, issuance=issuance)
    return cast(dict[str, object], record)


_RESOLUTION_KEYS: Final = {
    "schema_version",
    "policy_binding",
    "resolution_id",
    "daily_issuance_id",
    "resolved_at_utc",
    "source_binding",
    "issuance_binding",
    "returns",
    "evaluation",
    "publication",
    "claim_boundary",
}


def validate_daily_hypothesis_resolution(
    record: Mapping[str, object],
    *,
    issuance: Mapping[str, object],
) -> None:
    """Fail closed unless a resolution binds and scores its exact issuance."""
    validate_daily_hypothesis_issuance(issuance)
    value = _mapping(record, field="daily resolution")
    if set(value) != _RESOLUTION_KEYS:
        raise DailyHypothesisError("daily resolution top-level fields changed")
    _canonical_json_bytes(value)
    if value["schema_version"] != DAILY_HYPOTHESIS_RESOLUTION_SCHEMA or value["policy_binding"] != {
        "version": DAILY_HYPOTHESIS_POLICY_VERSION,
        "sha256": DAILY_HYPOTHESIS_POLICY_SHA256,
    }:
        raise DailyHypothesisError("daily resolution schema or policy changed")
    issuance_bytes = canonical_daily_hypothesis_issuance_bytes(issuance)
    target = _mapping(issuance["target_session"], field="target_session")
    binding = _mapping(value["issuance_binding"], field="issuance_binding")
    if value["daily_issuance_id"] != issuance["issuance_id"] or binding != {
        "target_session": target["session_date"],
        "canonical_byte_count": len(issuance_bytes),
        "canonical_sha256": _sha256(issuance_bytes),
    }:
        raise DailyHypothesisError("daily resolution does not bind its issuance")
    resolved = _utc(value["resolved_at_utc"], field="resolved_at_utc")
    source = _mapping(value["source_binding"], field="source_binding")
    retrieved = _utc(source.get("retrieved_at_utc"), field="source.retrieved_at_utc")
    _text(source.get("snapshot_id"), field="source.snapshot_id")
    _sha_text(source.get("snapshot_sha256"), field="source.snapshot_sha256")
    if retrieved < _utc(target["close_utc"], field="target.close_utc") or resolved < retrieved:
        raise DailyHypothesisError("daily resolution time boundary is invalid")
    returns = _mapping(value["returns"], field="returns")
    into = _mapping(returns.get("into_sector"), field="returns.into_sector")
    from_sector = _mapping(returns.get("from_sector"), field="returns.from_sector")
    spy = _mapping(returns.get("spy"), field="returns.spy")
    decision = _mapping(issuance["decision"], field="decision")
    if (
        into.get("symbol") != _mapping(decision["into_sector"], field="decision.into")["symbol"]
        or from_sector.get("symbol")
        != _mapping(decision["from_sector"], field="decision.from")["symbol"]
        or spy.get("symbol") != BENCHMARK
    ):
        raise DailyHypothesisError("daily resolution symbols conflict with issuance")
    into_return = _finite(
        into.get("open_to_close_return_pct"), field="into.open_to_close_return_pct"
    )
    from_return = _finite(
        from_sector.get("open_to_close_return_pct"), field="from.open_to_close_return_pct"
    )
    spy_return = _finite(spy.get("open_to_close_return_pct"), field="spy.open_to_close_return_pct")
    for name, leg in (("into", into), ("from", from_sector), ("spy", spy)):
        open_value = _finite(leg.get("adjusted_open"), field=f"{name}.adjusted_open")
        close_value = _finite(leg.get("adjusted_close"), field=f"{name}.adjusted_close")
        expected = 100.0 * (close_value / open_value - 1.0)
        if (
            open_value <= 0.0
            or close_value <= 0.0
            or not math.isclose(
                expected,
                _finite(leg.get("open_to_close_return_pct"), field=f"{name}.return"),
                rel_tol=0.0,
                abs_tol=1e-12,
            )
        ):
            raise DailyHypothesisError("daily return arithmetic is inconsistent")
    spread = into_return - from_return
    expected_result = (
        "WIN"
        if spread > DAILY_HYPOTHESIS_TIE_EPSILON_PCT
        else "LOSS"
        if spread < -DAILY_HYPOTHESIS_TIE_EPSILON_PCT
        else "TIE"
    )
    evaluation = _mapping(value["evaluation"], field="evaluation")
    expected_evaluation = {
        "primary_result": expected_result,
        "into_minus_from_pct": spread,
        "tie_epsilon_pct": DAILY_HYPOTHESIS_TIE_EPSILON_PCT,
        "into_minus_spy_pct": into_return - spy_return,
        "from_minus_spy_pct": from_return - spy_return,
        "into_net_after_cost_diagnostic_pct": (into_return - DAILY_HYPOTHESIS_FRICTION_BPS / 100.0),
        "cost_diagnostic_changes_primary_result": False,
    }
    if evaluation != expected_evaluation:
        raise DailyHypothesisError("daily outcome conflicts with the frozen score")
    if value["publication"] != "CREATE_ONCE_APPEND_ONLY" or value["claim_boundary"] != (
        _CLAIM_BOUNDARY
    ):
        raise DailyHypothesisError("daily resolution publication boundary changed")
    if value["resolution_id"] != _resolution_id(value):
        raise DailyHypothesisError("daily resolution ID does not match canonical content")


def build_daily_hypothesis_outcome_diagnostic(
    issuance: Mapping[str, object],
    resolution: Mapping[str, object],
) -> dict[str, object]:
    """Derive an explanatory review without changing either append-only record.

    The diagnostic deliberately separates frozen pre-session selector evidence
    from target-session observations.  It describes whether the observed pair
    return supported the expectation, but it does not infer a cause or tune the
    policy from one outcome.
    """
    validate_daily_hypothesis_resolution(resolution, issuance=issuance)

    target = _mapping(issuance["target_session"], field="target_session")
    cutoff = _mapping(issuance["knowledge_cutoff"], field="knowledge_cutoff")
    decision = _mapping(issuance["decision"], field="decision")
    into = _mapping(decision["into_sector"], field="decision.into_sector")
    from_sector = _mapping(decision["from_sector"], field="decision.from_sector")
    gate = _mapping(issuance["actionability_gate"], field="actionability_gate")
    returns = _mapping(resolution["returns"], field="returns")
    into_return = _mapping(returns["into_sector"], field="returns.into_sector")
    from_return = _mapping(returns["from_sector"], field="returns.from_sector")
    spy_return = _mapping(returns["spy"], field="returns.spy")
    evaluation = _mapping(resolution["evaluation"], field="evaluation")

    into_symbol = str(into["symbol"])
    from_symbol = str(from_sector["symbol"])
    outcome = str(evaluation["primary_result"])
    assessment_status = {
        "WIN": "SUPPORTED_ON_TARGET_SESSION",
        "LOSS": "CONTRADICTED_ON_TARGET_SESSION",
        "TIE": "INCONCLUSIVE_WITHIN_TIE_BAND",
    }[outcome]

    into_pct = float(into_return["open_to_close_return_pct"])
    from_pct = float(from_return["open_to_close_return_pct"])
    spy_pct = float(spy_return["open_to_close_return_pct"])
    spread_pct = float(evaluation["into_minus_from_pct"])
    if outcome == "WIN":
        mechanical_reason = (
            f"The issued INTO leg {into_symbol} returned {into_pct:+.2f}% while "
            f"the FROM leg {from_symbol} returned {from_pct:+.2f}%, leaving a "
            f"{spread_pct:+.2f} percentage-point spread above the fixed win band."
        )
        failure_mode: object = None
        review_disposition = "NO_FAILURE_OBSERVED"
    elif outcome == "LOSS":
        mechanical_reason = (
            f"The issued INTO leg {into_symbol} returned {into_pct:+.2f}% while "
            f"the FROM leg {from_symbol} returned {from_pct:+.2f}%, leaving a "
            f"{spread_pct:+.2f} percentage-point spread below the fixed loss band."
        )
        failure_mode = "INTO_UNDERPERFORMED_FROM"
        review_disposition = "TEST_CANDIDATE_FILTERS_BEFORE_ANY_POLICY_CHANGE"
    else:
        mechanical_reason = (
            f"The issued INTO leg {into_symbol} returned {into_pct:+.2f}% while "
            f"the FROM leg {from_symbol} returned {from_pct:+.2f}%; the "
            f"{spread_pct:+.2f} percentage-point spread remained inside the "
            "fixed tie band."
        )
        failure_mode = "PAIR_SPREAD_WITHIN_TIE_BAND"
        review_disposition = "RETAIN_AS_TIE_AND_TEST_WITHOUT_RELABELING"

    vote_gap = int(into["signal_votes"]) - int(from_sector["signal_votes"])
    rank_advantage = int(from_sector["rank"]) - int(into["rank"])
    score_change_gap = float(into["score_change_5"]) - float(from_sector["score_change_5"])
    relative_strength_gap = float(into["relative_strength_5"]) - float(
        from_sector["relative_strength_5"]
    )
    evidence_summary = (
        f"Before the target open, the frozen selector favored {into_symbol} over "
        f"{from_symbol}: vote gap {vote_gap:+d}, rank advantage "
        f"{rank_advantage:+d}, five-session score-change gap "
        f"{score_change_gap:+.4f}, and five-session relative-strength gap "
        f"{relative_strength_gap:+.4f}. These conditions selected the pair; "
        "they do not establish why the target-session move occurred."
    )

    causal_status = "ASSOCIATION_CANDIDATE_ONLY_NOT_CAUSAL"
    common_guardrail = (
        "Predeclare the test on training history and evaluate it on later "
        "walk-forward sessions; do not choose a threshold from this outcome."
    )
    hints: list[dict[str, object]] = [
        {
            "variable": "pre_session_signal_vote_gap",
            "availability": "AVAILABLE_IN_ISSUANCE_V1",
            "value": vote_gap,
            "calculation": "INTO_SIGNAL_VOTES_MINUS_FROM_SIGNAL_VOTES",
            "hypothesis_to_test": (
                "Larger positive vote gaps may be associated with a higher "
                "probability of a positive next-session pair spread."
            ),
            "causal_status": causal_status,
            "test_guardrail": common_guardrail,
        },
        {
            "variable": "pre_session_rank_advantage",
            "availability": "AVAILABLE_IN_ISSUANCE_V1",
            "value": rank_advantage,
            "calculation": "FROM_RANK_MINUS_INTO_RANK",
            "hypothesis_to_test": (
                "A larger positive rank advantage may be associated with a "
                "higher probability of a positive next-session pair spread."
            ),
            "causal_status": causal_status,
            "test_guardrail": common_guardrail,
        },
        {
            "variable": "pre_session_score_change_gap_5",
            "availability": "AVAILABLE_IN_ISSUANCE_V1",
            "value": score_change_gap,
            "calculation": "INTO_SCORE_CHANGE_5_MINUS_FROM_SCORE_CHANGE_5",
            "hypothesis_to_test": (
                "A larger positive score-change gap may distinguish persistent "
                "rotation from a one-session reversal."
            ),
            "causal_status": causal_status,
            "test_guardrail": common_guardrail,
        },
        {
            "variable": "pre_session_relative_strength_gap_5",
            "availability": "AVAILABLE_IN_ISSUANCE_V1",
            "value": relative_strength_gap,
            "calculation": ("INTO_RELATIVE_STRENGTH_5_MINUS_FROM_RELATIVE_STRENGTH_5"),
            "hypothesis_to_test": (
                "A larger positive relative-strength gap may be associated with "
                "continuation rather than mean reversion."
            ),
            "causal_status": causal_status,
            "test_guardrail": common_guardrail,
        },
        {
            "variable": "pre_session_actionability_gate_alignment",
            "availability": "AVAILABLE_IN_ISSUANCE_V1",
            "value": bool(gate["aligned_with_into"]),
            "context": {"gate_status": gate["status"]},
            "hypothesis_to_test": (
                "Gate-aligned pairs may have a different win rate and coverage "
                "than best-available pairs issued when the gate is not aligned."
            ),
            "causal_status": causal_status,
            "test_guardrail": common_guardrail,
        },
        {
            "variable": "pre_session_confidence_class",
            "availability": "AVAILABLE_IN_ISSUANCE_V1",
            "value": decision["confidence"],
            "hypothesis_to_test": (
                "Predeclared confidence classes may separate outcome rates "
                "without changing the always-issued research pair."
            ),
            "causal_status": causal_status,
            "test_guardrail": common_guardrail,
        },
    ]

    diagnostic: dict[str, object] = {
        "schema_version": DAILY_HYPOTHESIS_OUTCOME_DIAGNOSTIC_SCHEMA,
        "record_role": "DERIVED_READ_ONLY_REVIEW_NOT_A_LEDGER_RECORD",
        "bindings": {
            "daily_issuance_id": issuance["issuance_id"],
            "daily_resolution_id": resolution["resolution_id"],
            "issuance_schema_version": issuance["schema_version"],
            "resolution_schema_version": resolution["schema_version"],
        },
        "target_session": target["session_date"],
        "hypothesis": {
            "expectation": decision["expectation"],
            "from_sector": dict(from_sector),
            "into_sector": dict(into),
            "confidence": decision["confidence"],
            "issued_at_utc": issuance["issued_at_utc"],
            "knowledge_cutoff": dict(cutoff),
            "actionability_gate": {
                "status": gate["status"],
                "aligned_with_into": gate["aligned_with_into"],
                "role": gate["role"],
            },
        },
        "what_happened": {
            "primary_result": outcome,
            "into_return_pct": into_pct,
            "from_return_pct": from_pct,
            "spy_return_pct": spy_pct,
            "into_minus_from_pct": spread_pct,
            "into_minus_spy_pct": evaluation["into_minus_spy_pct"],
            "from_minus_spy_pct": evaluation["from_minus_spy_pct"],
            "into_net_after_cost_diagnostic_pct": evaluation["into_net_after_cost_diagnostic_pct"],
            "measurement_window": returns["calculation_basis"],
            "volume_observation": {
                "status": "NOT_RETAINED_IN_DAILY_RESOLUTION_V1",
                "fields_used": [],
                "explanation": (
                    "The valid v1 resolution contains adjusted price returns but "
                    "no target-session volume field, so this review makes no "
                    "volume-based explanation."
                ),
            },
        },
        "assessment": {
            "status": assessment_status,
            "mechanical_reason": mechanical_reason,
            "pre_session_evidence_summary": evidence_summary,
            "failure_mode": failure_mode,
            "causal_explanation": "NOT_IDENTIFIABLE_FROM_V1_RECORDS",
            "review_disposition": review_disposition,
        },
        "testable_independent_variable_hints": hints,
        "candidate_fix_tests": [
            {
                "test": "MINIMUM_PRE_SESSION_PAIR_SEPARATION",
                "inputs": [
                    "pre_session_signal_vote_gap",
                    "pre_session_rank_advantage",
                    "pre_session_score_change_gap_5",
                    "pre_session_relative_strength_gap_5",
                ],
                "proposal": (
                    "Test whether predeclared minimum separation filters improve "
                    "walk-forward win rate enough to justify lower coverage."
                ),
                "status": "RESEARCH_CANDIDATE_NOT_A_POLICY_CHANGE",
                "guardrail": common_guardrail,
            },
            {
                "test": "ACTIONABILITY_GATE_AS_ABSTENTION_MODIFIER",
                "inputs": ["pre_session_actionability_gate_alignment"],
                "proposal": (
                    "Compare aligned and non-aligned cohorts before considering "
                    "whether the gate should affect live-test eligibility."
                ),
                "status": "RESEARCH_CANDIDATE_NOT_A_POLICY_CHANGE",
                "guardrail": common_guardrail,
            },
            {
                "test": "PROSPECTIVE_VOLUME_CONFIRMATION",
                "inputs": [],
                "proposal": (
                    "If volume is added later, retain a prospectively defined "
                    "pre-session volume feature for prediction and keep full "
                    "target-session volume as post-session diagnosis only."
                ),
                "status": "NOT_AVAILABLE_IN_V1_REQUIRES_FUTURE_VERSION",
                "guardrail": (
                    "Do not use full target-session volume to explain a decision "
                    "that was required before that session opened."
                ),
            },
        ],
        "method_boundary": (
            "Deterministic descriptive review of validated issuance and resolution "
            "records only. Outcome support is not causation, one observation is "
            "not validation, target-session observations are not fed back into "
            "the pre-session hypothesis, and no trading action is authorized."
        ),
    }
    _canonical_json_bytes(diagnostic)
    return diagnostic


def canonical_daily_hypothesis_resolution_bytes(
    record: Mapping[str, object],
    *,
    issuance: Mapping[str, object],
) -> bytes:
    validate_daily_hypothesis_resolution(record, issuance=issuance)
    return _canonical_json_bytes(record)


def daily_hypothesis_resolution_path(
    root: Path,
    record: Mapping[str, object],
    *,
    issuance: Mapping[str, object],
) -> Path:
    validate_daily_hypothesis_resolution(record, issuance=issuance)
    target = _mapping(issuance["target_session"], field="target_session")["session_date"]
    return root / DAILY_HYPOTHESIS_RESOLUTION_DIRECTORY / f"{target}.json"


def publish_daily_hypothesis_resolution(
    root: Path,
    record: Mapping[str, object],
    *,
    issuance: Mapping[str, object],
) -> Path:
    expected = canonical_daily_hypothesis_issuance_bytes(issuance)
    retained = safe_read_bytes(daily_hypothesis_issuance_path(root, issuance), root, required=False)
    if retained is None or retained != expected:
        raise DailyHypothesisError("exact retained daily issuance is required before resolution")
    payload = canonical_daily_hypothesis_resolution_bytes(record, issuance=issuance)
    directory = ensure_governed_directory(root / DAILY_HYPOTHESIS_RESOLUTION_DIRECTORY, root)
    target = _mapping(issuance["target_session"], field="target_session")["session_date"]
    return safe_write_new_bytes(directory / f"{target}.json", payload, root)


def _read_directory(directory: Path, root: Path) -> list[tuple[Path, bytes, dict[str, object]]]:
    if not os.path.lexists(directory):
        return []
    inspect_existing_components(directory, root)
    if not directory.is_dir():
        raise DailyHypothesisError(f"daily ledger path is not a directory: {directory}")
    output: list[tuple[Path, bytes, dict[str, object]]] = []
    for path in sorted(directory.glob("*.json"), key=lambda item: item.name):
        inspect_regular_file(path, root, required=True)
        raw = safe_read_bytes(path, root, required=True)
        if raw is None:  # pragma: no cover
            raise DailyHypothesisError(f"daily ledger file disappeared: {path}")
        try:
            parsed = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise DailyHypothesisError(f"daily ledger file is invalid: {path}") from exc
        output.append((path, raw, dict(_mapping(parsed, field=str(path)))))
    return output


def load_daily_hypothesis_ledger(
    root: Path,
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    """Load and cross-validate the complete separate daily v1 ledger."""
    issuance_entries = _read_directory(root / DAILY_HYPOTHESIS_ISSUANCE_DIRECTORY, root)
    resolution_entries = _read_directory(root / DAILY_HYPOTHESIS_RESOLUTION_DIRECTORY, root)
    issuances: list[dict[str, object]] = []
    by_id: dict[str, dict[str, object]] = {}
    targets: set[str] = set()
    for path, raw, issuance in issuance_entries:
        validate_daily_hypothesis_issuance(issuance)
        target = str(_mapping(issuance["target_session"], field="target")["session_date"])
        issuance_id = str(issuance["issuance_id"])
        if target in targets or issuance_id in by_id or path.name != f"{target}.json":
            raise DailyHypothesisError("daily issuance ledger contains a duplicate or bad path")
        if raw != canonical_daily_hypothesis_issuance_bytes(issuance):
            raise DailyHypothesisError("daily issuance bytes are not canonical")
        targets.add(target)
        by_id[issuance_id] = issuance
        issuances.append(issuance)
    resolutions: list[dict[str, object]] = []
    resolved_ids: set[str] = set()
    resolution_ids: set[str] = set()
    for path, raw, resolution in resolution_entries:
        issuance_id = str(resolution.get("daily_issuance_id") or "")
        if issuance_id not in by_id or issuance_id in resolved_ids:
            raise DailyHypothesisError("daily resolution is orphaned or duplicated")
        issuance = by_id[issuance_id]
        validate_daily_hypothesis_resolution(resolution, issuance=issuance)
        target = str(_mapping(issuance["target_session"], field="target")["session_date"])
        resolution_id = str(resolution["resolution_id"])
        if resolution_id in resolution_ids or path.name != f"{target}.json":
            raise DailyHypothesisError("daily resolution ledger contains a duplicate or bad path")
        if raw != canonical_daily_hypothesis_resolution_bytes(resolution, issuance=issuance):
            raise DailyHypothesisError("daily resolution bytes are not canonical")
        resolved_ids.add(issuance_id)
        resolution_ids.add(resolution_id)
        resolutions.append(resolution)
    return issuances, resolutions


def _comparison(
    issuance: Mapping[str, object],
    resolution: Mapping[str, object] | None,
) -> dict[str, object]:
    target = _mapping(issuance["target_session"], field="target")
    decision = _mapping(issuance["decision"], field="decision")
    into = _mapping(decision["into_sector"], field="into")
    from_sector = _mapping(decision["from_sector"], field="from")
    hypothesis = (
        f"Rotation FROM {from_sector['symbol']} ({from_sector['sector']}) INTO "
        f"{into['symbol']} ({into['sector']}): expect {into['symbol']} to outperform "
        f"{from_sector['symbol']} during the target session."
    )
    if resolution is None:
        verdict = "PENDING"
        observed = "The target close has not yet been retained as an eligible resolution."
        resolution_id: object = None
        metrics: dict[str, object] = {}
        outcome_diagnostic: object = None
    else:
        evaluation = _mapping(resolution["evaluation"], field="evaluation")
        returns = _mapping(resolution["returns"], field="returns")
        into_return = _mapping(returns["into_sector"], field="returns.into")
        from_return = _mapping(returns["from_sector"], field="returns.from")
        verdict = str(evaluation["primary_result"])
        observed = (
            f"{into['symbol']} returned {float(into_return['open_to_close_return_pct']):+.2f}% "
            f"and {from_sector['symbol']} returned "
            f"{float(from_return['open_to_close_return_pct']):+.2f}%; the pair spread was "
            f"{float(evaluation['into_minus_from_pct']):+.2f} percentage points."
        )
        resolution_id = resolution["resolution_id"]
        metrics = dict(evaluation)
        outcome_diagnostic = build_daily_hypothesis_outcome_diagnostic(issuance, resolution)
    return {
        "study": "DAILY NEXT-SESSION",
        "target": target["session_date"],
        "measurement_window": "Target-session adjusted open to adjusted close",
        "hypothesis": hypothesis,
        "why": decision["reason"],
        "observed": observed,
        "verdict": verdict,
        "metrics": metrics,
        "outcome_diagnostic": outcome_diagnostic,
        "issuance_id": issuance["issuance_id"],
        "resolution_id": resolution_id,
        "scoring_note": (
            "WIN if INTO-minus-FROM exceeds +0.01 percentage points; LOSS below -0.01; "
            "otherwise TIE. The 10 bp INTO cost diagnostic does not change the pair score."
        ),
    }


def build_daily_hypothesis_view(
    issuances: Sequence[Mapping[str, object]],
    resolutions: Sequence[Mapping[str, object]],
) -> dict[str, object]:
    """Build the dashboard/scorecard view from retained artifacts only."""
    ordered = sorted(
        issuances,
        key=lambda item: str(_mapping(item["target_session"], field="target")["session_date"]),
    )
    by_id: dict[str, Mapping[str, object]] = {}
    for issuance in ordered:
        validate_daily_hypothesis_issuance(issuance)
        issuance_id = str(issuance["issuance_id"])
        if issuance_id in by_id:
            raise DailyHypothesisError("daily view contains a duplicate issuance")
        by_id[issuance_id] = issuance
    resolution_by_id: dict[str, Mapping[str, object]] = {}
    for retained_resolution in resolutions:
        issuance_id = str(retained_resolution.get("daily_issuance_id") or "")
        if issuance_id not in by_id or issuance_id in resolution_by_id:
            raise DailyHypothesisError("daily view contains an unbound or duplicate resolution")
        validate_daily_hypothesis_resolution(retained_resolution, issuance=by_id[issuance_id])
        resolution_by_id[issuance_id] = retained_resolution
    rows: list[dict[str, object]] = []
    for issuance in ordered:
        issuance_id = str(issuance["issuance_id"])
        resolution = resolution_by_id.get(issuance_id)
        rows.append(
            {
                "target_session": _mapping(issuance["target_session"], field="target")[
                    "session_date"
                ],
                "issued_at_utc": issuance["issued_at_utc"],
                "decision": issuance["decision"],
                "actionability_gate": issuance["actionability_gate"],
                "outcome_status": (
                    "PENDING"
                    if resolution is None
                    else _mapping(resolution["evaluation"], field="evaluation")["primary_result"]
                ),
                "evaluation": (None if resolution is None else resolution["evaluation"]),
                "issuance_id": issuance_id,
                "resolution_id": (None if resolution is None else resolution["resolution_id"]),
            }
        )
    outcomes = [
        str(_mapping(item["evaluation"], field="evaluation")["primary_result"])
        for item in resolution_by_id.values()
    ]
    wins = outcomes.count("WIN")
    losses = outcomes.count("LOSS")
    ties = outcomes.count("TIE")
    directional = wins + losses
    settled = [item for item in ordered if str(item["issuance_id"]) in resolution_by_id]
    pending = [item for item in ordered if str(item["issuance_id"]) not in resolution_by_id]
    comparisons: list[dict[str, object]] = []
    if settled:
        issuance = settled[-1]
        comparisons.append(_comparison(issuance, resolution_by_id[str(issuance["issuance_id"])]))
    if pending:
        comparisons.append(_comparison(pending[-1], None))
    view: dict[str, object] = {
        "schema_version": DAILY_HYPOTHESIS_VIEW_SCHEMA,
        "policy_version": DAILY_HYPOTHESIS_POLICY_VERSION,
        "current_hypothesis": rows[-1] if rows else None,
        "hypotheses": rows,
        "scorecard": {
            "issued_count": len(ordered),
            "resolved_count": len(resolution_by_id),
            "pending_count": len(ordered) - len(resolution_by_id),
            "wins": wins,
            "losses": losses,
            "ties": ties,
            "win_rate_pct": None if directional == 0 else 100.0 * wins / directional,
            "evaluation_target_pct": 65.0,
            "target_is_not_tuning_permission": True,
        },
        "comparisons": comparisons,
        "claim_boundary": _CLAIM_BOUNDARY,
    }
    _canonical_json_bytes(view)
    return view
