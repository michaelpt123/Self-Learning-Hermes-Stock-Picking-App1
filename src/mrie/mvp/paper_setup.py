"""Frozen A+ sector-ETF paper study for the MRIE market-rotation MVP.

The module deliberately has no network or brokerage surface.  It converts an
already-issued next-session prospective record into one create-once paper
campaign (or an explicit abstention), resolves eligible campaigns from a later
caller-supplied adjusted-OHLC frame, and builds a transparent promotion
scorecard.  Promotion means only that human review is warranted; it never
authorizes cash deployment or order creation.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import statistics
from collections.abc import Mapping, Sequence
from datetime import UTC, date, datetime, timedelta
from numbers import Real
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
from mrie.sources.calendar import XNYSSession, xnys_sessions

PAPER_POLICY_VERSION: Final = "mrie.a_plus_sector_paper_policy.v1"
PAPER_ISSUANCE_SCHEMA_VERSION: Final = "mrie.a_plus_sector_paper_issuance.v1"
PAPER_RESOLUTION_SCHEMA_VERSION: Final = "mrie.a_plus_sector_paper_resolution.v1"
PAPER_SCORECARD_SCHEMA_VERSION: Final = "mrie.a_plus_sector_paper_scorecard.v1"
PAPER_ISSUANCE_DIRECTORY: Final = Path("data/mvp/paper/issuances")
PAPER_RESOLUTION_DIRECTORY: Final = Path("data/mvp/paper/resolutions")
PAPER_FIRST_TARGET_SESSION: Final = date(2026, 11, 30)

_EVIDENCE_FACTORS: Final = (
    "rank",
    "relative_strength_5",
    "momentum_acceleration",
    "trend",
    "volume_confirmation",
    "score_change_5",
)
_ELIGIBLE_SOURCE_STATUSES: Final = frozenset({"WORKING_HYPOTHESIS", "EXPLORATORY_LEAN"})
_SHA256_PATTERN: Final = re.compile(r"^[0-9A-F]{64}$")
_Z_95: Final = 1.959963984540054
_FLOAT_TOLERANCE: Final = 1e-10
_OPERATIONAL_MISS_SOURCE_ID: Final = "NOT_AVAILABLE_OPERATIONAL_MISS"
_OPERATIONAL_MISS_SOURCE_SHA256: Final = "0" * 64

PAPER_POLICY: Final[dict[str, object]] = {
    "version": PAPER_POLICY_VERSION,
    "frozen": True,
    "instrument_scope": "LONG_ONLY_SP500_SECTOR_ETFS",
    "candidate_rule": {
        "target_session": "REGULAR_XNYS_SESSION_ONLY",
        "source_statuses": sorted(_ELIGIBLE_SOURCE_STATUSES),
        "scenario": "BULLISH",
        "required_evidence_factors": list(_EVIDENCE_FACTORS),
        "required_vote_for_every_factor": 1,
        "required_positive_votes": 6,
        "selection_order": "LOWEST_NUMERIC_RANK_THEN_SYMBOL_ASCENDING",
        "maximum_candidates_per_target": 1,
    },
    "paper_execution": {
        "entry": "NEXT_TARGET_SESSION_ADJUSTED_OPEN",
        "exit": "FIFTH_XNYS_SESSION_ADJUSTED_CLOSE_INCLUSIVE_OF_ENTRY_SESSION",
        "round_trip_friction_bps": 10.0,
        "intraday_target_or_stop": "NONE",
        "mfe_3pct": "DESCRIPTIVE_ONLY_NOT_AN_EXECUTION_ASSUMPTION",
    },
    "primary_sample": {
        "selection": "GREEDY_CHRONOLOGICAL_NON_OVERLAPPING_CAMPAIGNS",
        "overlap_rule": "ENTRY_MUST_FOLLOW_THE_PRIOR_PRIMARY_CAMPAIGN_EXIT_SESSION",
        "win_rule": (
            "NET_SECTOR_RETURN_AFTER_FRICTION_GT_ZERO_AND_GROSS_SECTOR_RETURN_GT_SPY_RETURN"
        ),
    },
    "review_gate": {
        "minimum_resolved_primary_campaigns": 50,
        "minimum_observed_win_rate_pct": 65.0,
        "minimum_wilson_95_lower_bound_pct_exclusive": 50.0,
        "minimum_mean_net_return_pct_exclusive": 0.0,
        "minimum_median_net_return_pct_exclusive": 0.0,
        "minimum_profit_factor": 1.25,
        "maximum_compounded_drawdown_pct": 10.0,
        "minimum_worst_trade_pct": -5.0,
        "minimum_consecutive_observed_target_sessions": 126,
        "minimum_operational_coverage_pct": 95.0,
        "unresolved_eligible_primary_campaigns": 0,
        "passing_status": "REVIEW_ELIGIBLE_NOT_CASH_AUTHORITY",
    },
    "claim_boundary": (
        "Paper research only. No setup is guaranteed, and no result authorizes a cash trade."
    ),
}


class PaperSetupError(ValueError):
    """Raised when a paper-study artifact violates the frozen v1 contract."""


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
        raise PaperSetupError("paper-study content must be finite JSON data") from exc
    return (rendered + "\n").encode("utf-8")


def _sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest().upper()


PAPER_POLICY_SHA256: Final = _sha256(_canonical_json_bytes(PAPER_POLICY))


def _mapping(value: object, *, field: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping) or any(type(key) is not str for key in value):
        raise PaperSetupError(f"{field} must be an object with string keys")
    return value


def _sequence(value: object, *, field: str) -> Sequence[object]:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise PaperSetupError(f"{field} must be a list")
    return value


def _text(value: object, *, field: str) -> str:
    if type(value) is not str or not value.strip():
        raise PaperSetupError(f"{field} must be a non-empty string")
    return value.strip()


def _sha_text(value: object, *, field: str) -> str:
    normalized = _text(value, field=field).upper()
    if _SHA256_PATTERN.fullmatch(normalized) is None:
        raise PaperSetupError(f"{field} must be a 64-character SHA-256")
    return normalized


def _date(value: object, *, field: str) -> date:
    if type(value) is not str:
        raise PaperSetupError(f"{field} must be an ISO date")
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise PaperSetupError(f"{field} must be an ISO date") from None


def _utc(value: object, *, field: str) -> datetime:
    if type(value) is datetime:
        parsed = value
    elif type(value) is str:
        candidate = value[:-1] + "+00:00" if value.endswith("Z") else value
        try:
            parsed = datetime.fromisoformat(candidate)
        except ValueError:
            raise PaperSetupError(f"{field} must be a timezone-aware timestamp") from None
    else:
        raise PaperSetupError(f"{field} must be a timezone-aware timestamp")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise PaperSetupError(f"{field} must be timezone-aware")
    return parsed.astimezone(UTC)


def _utc_text(value: object, *, field: str) -> str:
    return _utc(value, field=field).isoformat().replace("+00:00", "Z")


def _finite(value: object, *, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, Real) or not math.isfinite(float(value)):
        raise PaperSetupError(f"{field} must be finite numeric data")
    return float(value)


def _positive(value: object, *, field: str) -> float:
    number = _finite(value, field=field)
    if number <= 0.0:
        raise PaperSetupError(f"{field} must be positive")
    return number


def _integer(value: object, *, field: str, minimum: int = 0) -> int:
    if type(value) is not int or value < minimum:
        raise PaperSetupError(f"{field} must be an integer greater than or equal to {minimum}")
    return value


def _exact_keys(value: Mapping[str, Any], expected: set[str], *, field: str) -> None:
    if set(value) != expected:
        raise PaperSetupError(f"{field} has unexpected or missing fields")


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


def _float(value: object, *, field: str) -> float:
    if type(value) is not float or not math.isfinite(value):
        raise PaperSetupError(f"{field} must be a finite JSON float")
    return value


def _boolean(value: object, *, field: str) -> bool:
    if type(value) is not bool:
        raise PaperSetupError(f"{field} must be a boolean")
    return value


def _session_window(target_date: date) -> tuple[XNYSSession, ...]:
    sessions = xnys_sessions(target_date, target_date + timedelta(days=21))
    if len(sessions) < 5 or sessions[0].session_date != target_date:
        raise PaperSetupError("target date must be an exact XNYS session")
    return sessions[:5]


def _target_identity(value: object) -> tuple[dict[str, object], tuple[XNYSSession, ...]]:
    target = _mapping(value, field="target_session")
    target_date = _date(target.get("session_date"), field="target_session.session_date")
    window = _session_window(target_date)
    first = window[0]
    expected = {
        "session_date": first.session_date.isoformat(),
        "open_utc": first.open_time.isoformat(),
        "close_utc": first.close_time.isoformat(),
        "is_early_close": first.is_early_close,
    }
    for key, expected_value in expected.items():
        if not _json_types_and_values_match(target.get(key), expected_value):
            raise PaperSetupError(f"target_session.{key} conflicts with the XNYS calendar")
    return expected, window


def _candidate_sort_key(candidate: Mapping[str, Any]) -> tuple[float, str]:
    values = cast(Mapping[str, float], candidate["evidence_values"])
    return (values["rank"], str(candidate["symbol"]))


def _candidate_pool(source: Mapping[str, Any]) -> list[dict[str, object]]:
    raw_rows = source.get("hypotheses", source.get("live_hypotheses"))
    rows = _sequence(raw_rows, field="source hypotheses")
    candidates: list[dict[str, object]] = []
    seen: set[str] = set()
    for index, raw_row in enumerate(rows):
        row = _mapping(raw_row, field=f"source hypotheses[{index}]")
        symbol = _text(row.get("symbol"), field=f"source hypotheses[{index}].symbol")
        if symbol not in SECTORS or symbol in seen:
            raise PaperSetupError("source hypotheses must use unique official sector symbols")
        seen.add(symbol)
        status = _text(row.get("status"), field=f"{symbol}.status")
        scenario = _text(row.get("scenario"), field=f"{symbol}.scenario")
        if status not in _ELIGIBLE_SOURCE_STATUSES or scenario != "BULLISH":
            continue
        sector = _text(row.get("sector"), field=f"{symbol}.sector")
        if sector != SECTOR_NAMES[symbol]:
            raise PaperSetupError(f"{symbol}.sector does not match the official sector name")
        evidence = _sequence(row.get("evidence"), field=f"{symbol}.evidence")
        if len(evidence) != len(_EVIDENCE_FACTORS):
            continue
        values: dict[str, float] = {}
        eligible = True
        for position, raw_item in enumerate(evidence):
            item = _mapping(raw_item, field=f"{symbol}.evidence[{position}]")
            factor = _text(item.get("factor"), field=f"{symbol}.evidence[{position}].factor")
            if factor != _EVIDENCE_FACTORS[position]:
                raise PaperSetupError(f"{symbol}.evidence must use the exact six factors in order")
            vote = item.get("vote")
            if type(vote) is not int or vote not in {-1, 0, 1}:
                raise PaperSetupError(f"{symbol}.{factor}.vote must be -1, 0, or 1")
            values[factor] = _finite(item.get("value"), field=f"{symbol}.{factor}.value")
            eligible = eligible and vote == 1
        signal_votes = row.get("signal_votes")
        if type(signal_votes) is not int:
            raise PaperSetupError(f"{symbol}.signal_votes must be an integer")
        if not eligible or signal_votes != 6:
            continue
        candidates.append(
            {
                "symbol": symbol,
                "sector": sector,
                "source_status": status,
                "scenario": "BULLISH",
                "positive_votes": 6,
                "evidence_values": values,
            }
        )
    return sorted(candidates, key=_candidate_sort_key)


def _issuance_core(record: Mapping[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in record.items() if key != "issuance_id"}


def _issuance_id(record: Mapping[str, Any]) -> str:
    target = cast(Mapping[str, object], record["target_session"])
    digest = _sha256(_canonical_json_bytes(_issuance_core(record)))[:20].lower()
    return f"a-plus-{target['session_date']}-{digest}"


def _decision_target_date(value: Mapping[str, object]) -> date:
    target = _mapping(value["target_session"], field="target_session")
    return _date(target["session_date"], field="target_session.session_date")


def _validated_decision_chronology(
    decisions: Sequence[Mapping[str, object]],
) -> list[Mapping[str, object]]:
    """Validate explicit decision history without reconstructing omitted decisions."""

    records = list(decisions)
    for record in records:
        validate_paper_issuance(record)
    identifiers = [str(record["issuance_id"]) for record in records]
    if len(set(identifiers)) != len(identifiers):
        raise PaperSetupError("paper decision history contains duplicate issuance IDs")
    targets = [_decision_target_date(record) for record in records]
    if len(set(targets)) != len(targets):
        raise PaperSetupError("paper decision history contains multiple decisions for one target")

    ordered = sorted(
        records, key=lambda record: (_decision_target_date(record), str(record["issuance_id"]))
    )
    active_primary_exit: date | None = None
    for record in ordered:
        target_date = _decision_target_date(record)
        campaign = _mapping(record["campaign"], field="campaign")
        status = str(campaign["status"])
        if status == "ELIGIBLE":
            if active_primary_exit is not None and target_date <= active_primary_exit:
                raise PaperSetupError(
                    "overlapping qualifying signal must be retained as OVERLAP_ABSTENTION"
                )
            active_primary_exit = _date(campaign["exit_session"], field="campaign.exit_session")
        elif status == "OVERLAP_ABSTENTION":
            if active_primary_exit is None or target_date > active_primary_exit:
                raise PaperSetupError(
                    "OVERLAP_ABSTENTION must bind a target with an open primary campaign"
                )
    return ordered


def _active_primary_exit(
    prior_decisions: Sequence[Mapping[str, object]], target_date: date
) -> date | None:
    ordered = _validated_decision_chronology(prior_decisions)
    if any(_decision_target_date(record) >= target_date for record in ordered):
        raise PaperSetupError("prior_decisions must contain only earlier target decisions")
    active_exit: date | None = None
    for record in ordered:
        campaign = _mapping(record["campaign"], field="campaign")
        if campaign["status"] == "ELIGIBLE":
            active_exit = _date(campaign["exit_session"], field="campaign.exit_session")
    return active_exit if active_exit is not None and target_date <= active_exit else None


def build_paper_issuance(
    prospective_issuance: Mapping[str, object],
    *,
    issued_at: datetime | str | None = None,
    prior_decisions: Sequence[Mapping[str, object]] = (),
) -> dict[str, object]:
    """Build one immutable A+ paper campaign or explicit target-session abstention."""
    source = _mapping(prospective_issuance, field="prospective_issuance")
    source_id = _text(source.get("issuance_id"), field="prospective_issuance.issuance_id")
    source_issued = _utc(source.get("issued_at_utc"), field="prospective_issuance.issued_at_utc")
    publication_time = source_issued if issued_at is None else _utc(issued_at, field="issued_at")
    if publication_time < source_issued:
        raise PaperSetupError("paper issuance cannot precede its source issuance")

    target_identity, window = _target_identity(source.get("target_session"))
    if publication_time >= window[0].open_time:
        raise PaperSetupError("paper issuance must be created strictly before the target open")
    active_primary_exit = _active_primary_exit(prior_decisions, window[0].session_date)
    pool = [] if window[0].is_early_close else _candidate_pool(source)
    selected = pool[0] if pool else None
    if window[0].is_early_close:
        status = "ABSTAIN"
        reason = "TARGET_IS_NOT_A_REGULAR_XNYS_SESSION"
    elif selected is None:
        status = "ABSTAIN"
        reason = "NO_EXACT_SIX_OF_SIX_POSITIVE_SECTOR"
    elif active_primary_exit is not None:
        status = "OVERLAP_ABSTENTION"
        reason = "PRIMARY_CAMPAIGN_ALREADY_OPEN"
    else:
        status = "ELIGIBLE"
        reason = "EXACT_SIX_OF_SIX_POSITIVE_EVIDENCE"

    campaign: dict[str, object] = {
        "status": status,
        "reason": reason,
        "candidate_pool": pool,
        "selected_candidate": selected,
        "entry_session": window[0].session_date.isoformat(),
        "exit_session": window[4].session_date.isoformat(),
        "holding_sessions": 5,
        "round_trip_friction_bps": 10.0,
        "mfe_3pct_role": "DESCRIPTIVE_ONLY",
    }
    record: dict[str, object] = {
        "schema_version": PAPER_ISSUANCE_SCHEMA_VERSION,
        "policy_binding": {
            "version": PAPER_POLICY_VERSION,
            "sha256": PAPER_POLICY_SHA256,
            "policy": PAPER_POLICY,
        },
        "issued_at_utc": publication_time.isoformat().replace("+00:00", "Z"),
        "source_binding": {
            "prospective_issuance_id": source_id,
            "prospective_issuance_sha256": _sha256(_canonical_json_bytes(source)),
        },
        "target_session": target_identity,
        "campaign": campaign,
        "publication": "CREATE_ONCE_APPEND_ONLY",
        "claim_boundary": PAPER_POLICY["claim_boundary"],
    }
    record["issuance_id"] = _issuance_id(record)
    validate_paper_issuance(record)
    return record


def build_paper_operational_miss(
    target_session: date | str,
    *,
    recorded_at: datetime | str,
) -> dict[str, object]:
    """Retain an explicit missed-decision artifact after a target's deadline."""

    target_date = (
        target_session
        if type(target_session) is date
        else _date(target_session, field="target_session")
    )
    window = _session_window(target_date)
    publication_time = _utc(recorded_at, field="recorded_at")
    if publication_time < window[0].open_time:
        raise PaperSetupError("operational miss cannot be recorded before the target open")
    first = window[0]
    record: dict[str, object] = {
        "schema_version": PAPER_ISSUANCE_SCHEMA_VERSION,
        "policy_binding": {
            "version": PAPER_POLICY_VERSION,
            "sha256": PAPER_POLICY_SHA256,
            "policy": PAPER_POLICY,
        },
        "issued_at_utc": publication_time.isoformat().replace("+00:00", "Z"),
        "source_binding": {
            "prospective_issuance_id": _OPERATIONAL_MISS_SOURCE_ID,
            "prospective_issuance_sha256": _OPERATIONAL_MISS_SOURCE_SHA256,
        },
        "target_session": {
            "session_date": first.session_date.isoformat(),
            "open_utc": first.open_time.isoformat(),
            "close_utc": first.close_time.isoformat(),
            "is_early_close": first.is_early_close,
        },
        "campaign": {
            "status": "OPERATIONAL_MISS",
            "reason": "NO_RETAINED_TIMELY_DECISION_ARTIFACT",
            "candidate_pool": [],
            "selected_candidate": None,
            "entry_session": first.session_date.isoformat(),
            "exit_session": window[4].session_date.isoformat(),
            "holding_sessions": 5,
            "round_trip_friction_bps": 10.0,
            "mfe_3pct_role": "DESCRIPTIVE_ONLY",
        },
        "publication": "CREATE_ONCE_APPEND_ONLY",
        "claim_boundary": PAPER_POLICY["claim_boundary"],
    }
    record["issuance_id"] = _issuance_id(record)
    validate_paper_issuance(record)
    return record


def validate_paper_issuance(value: Mapping[str, object]) -> None:
    """Fail closed if an issuance drifts from the frozen v1 paper contract."""
    record = _mapping(value, field="paper issuance")
    _exact_keys(
        record,
        {
            "schema_version",
            "policy_binding",
            "issuance_id",
            "issued_at_utc",
            "source_binding",
            "target_session",
            "campaign",
            "publication",
            "claim_boundary",
        },
        field="paper issuance",
    )
    if record["schema_version"] != PAPER_ISSUANCE_SCHEMA_VERSION:
        raise PaperSetupError("paper issuance schema version differs from frozen v1")
    policy = _mapping(record["policy_binding"], field="policy_binding")
    if not _json_types_and_values_match(
        policy,
        {
            "version": PAPER_POLICY_VERSION,
            "sha256": PAPER_POLICY_SHA256,
            "policy": PAPER_POLICY,
        },
    ):
        raise PaperSetupError("paper issuance policy binding differs from frozen v1")
    publication_time = _utc(record["issued_at_utc"], field="issued_at_utc")
    source = _mapping(record["source_binding"], field="source_binding")
    _exact_keys(
        source,
        {"prospective_issuance_id", "prospective_issuance_sha256"},
        field="source_binding",
    )
    _text(source["prospective_issuance_id"], field="source_binding.prospective_issuance_id")
    _sha_text(
        source["prospective_issuance_sha256"],
        field="source_binding.prospective_issuance_sha256",
    )
    target, window = _target_identity(record["target_session"])
    if window[0].session_date < PAPER_FIRST_TARGET_SESSION:
        raise PaperSetupError("paper decision precedes the frozen first target session")
    campaign = _mapping(record["campaign"], field="campaign")
    _exact_keys(
        campaign,
        {
            "status",
            "reason",
            "candidate_pool",
            "selected_candidate",
            "entry_session",
            "exit_session",
            "holding_sessions",
            "round_trip_friction_bps",
            "mfe_3pct_role",
        },
        field="campaign",
    )
    pool = [
        _mapping(item, field="campaign.candidate_pool")
        for item in _sequence(campaign["candidate_pool"], field="campaign.candidate_pool")
    ]
    for candidate in pool:
        _exact_keys(
            candidate,
            {
                "symbol",
                "sector",
                "source_status",
                "scenario",
                "positive_votes",
                "evidence_values",
            },
            field="candidate",
        )
        symbol = _text(candidate["symbol"], field="candidate.symbol")
        if symbol not in SECTORS or candidate["sector"] != SECTOR_NAMES[symbol]:
            raise PaperSetupError("candidate must use an official sector identity")
        if candidate["source_status"] not in _ELIGIBLE_SOURCE_STATUSES:
            raise PaperSetupError("candidate source status is not eligible")
        positive_votes = _integer(candidate["positive_votes"], field="candidate.positive_votes")
        if candidate["scenario"] != "BULLISH" or positive_votes != 6:
            raise PaperSetupError("candidate must bind an exact 6/6 bullish setup")
        evidence = _mapping(candidate["evidence_values"], field="candidate.evidence_values")
        _exact_keys(
            evidence,
            set(_EVIDENCE_FACTORS),
            field="candidate.evidence_values",
        )
        for factor in _EVIDENCE_FACTORS:
            _float(evidence[factor], field=f"candidate.{factor}")
    if pool != sorted(pool, key=_candidate_sort_key):
        raise PaperSetupError("candidate pool is not in the frozen deterministic order")
    status = campaign["status"]
    selected = campaign["selected_candidate"]
    operational_source = _json_types_and_values_match(
        source,
        {
            "prospective_issuance_id": _OPERATIONAL_MISS_SOURCE_ID,
            "prospective_issuance_sha256": _OPERATIONAL_MISS_SOURCE_SHA256,
        },
    )
    if status == "ELIGIBLE":
        if (
            window[0].is_early_close
            or not pool
            or not _json_types_and_values_match(selected, pool[0])
        ):
            raise PaperSetupError("eligible campaign does not bind the deterministic candidate")
        if campaign["reason"] != "EXACT_SIX_OF_SIX_POSITIVE_EVIDENCE":
            raise PaperSetupError("eligible campaign reason is inconsistent")
    elif status == "ABSTAIN":
        expected_reason = (
            "TARGET_IS_NOT_A_REGULAR_XNYS_SESSION"
            if window[0].is_early_close
            else "NO_EXACT_SIX_OF_SIX_POSITIVE_SECTOR"
        )
        if selected is not None or pool or campaign["reason"] != expected_reason:
            raise PaperSetupError("abstention is inconsistent with its target and candidate pool")
    elif status == "OVERLAP_ABSTENTION":
        if (
            window[0].is_early_close
            or not pool
            or not _json_types_and_values_match(selected, pool[0])
        ):
            raise PaperSetupError(
                "overlap abstention does not bind the deterministic qualifying candidate"
            )
        if campaign["reason"] != "PRIMARY_CAMPAIGN_ALREADY_OPEN":
            raise PaperSetupError("overlap abstention reason is inconsistent")
    elif status == "OPERATIONAL_MISS":
        if selected is not None or pool:
            raise PaperSetupError("operational miss cannot contain a candidate")
        if campaign["reason"] != "NO_RETAINED_TIMELY_DECISION_ARTIFACT":
            raise PaperSetupError("operational miss reason is inconsistent")
    else:
        raise PaperSetupError(
            "campaign.status must be ELIGIBLE, ABSTAIN, OVERLAP_ABSTENTION, or OPERATIONAL_MISS"
        )
    if status == "OPERATIONAL_MISS":
        if not operational_source or publication_time < window[0].open_time:
            raise PaperSetupError(
                "operational miss must use its exact sentinel binding after the target opens"
            )
    elif operational_source or publication_time >= window[0].open_time:
        raise PaperSetupError("timely paper decision must precede target open")
    if campaign["entry_session"] != target["session_date"]:
        raise PaperSetupError("campaign entry must equal the target session")
    if campaign["exit_session"] != window[4].session_date.isoformat():
        raise PaperSetupError("campaign exit must be the fixed fifth XNYS session")
    holding_sessions = _integer(campaign["holding_sessions"], field="campaign.holding_sessions")
    friction = _float(campaign["round_trip_friction_bps"], field="campaign.round_trip_friction_bps")
    if holding_sessions != 5 or friction != 10.0:
        raise PaperSetupError("campaign execution terms differ from frozen v1")
    if campaign["mfe_3pct_role"] != "DESCRIPTIVE_ONLY":
        raise PaperSetupError("MFE may only be descriptive")
    if record["publication"] != "CREATE_ONCE_APPEND_ONLY":
        raise PaperSetupError("paper issuance publication must be create-once")
    if record["claim_boundary"] != PAPER_POLICY["claim_boundary"]:
        raise PaperSetupError("paper issuance cash-authority boundary changed")
    if record["issuance_id"] != _issuance_id(record):
        raise PaperSetupError("paper issuance ID does not match its canonical content")


def canonical_paper_issuance_bytes(value: Mapping[str, object]) -> bytes:
    """Return validated canonical JSON bytes for one paper issuance."""
    validate_paper_issuance(value)
    return _canonical_json_bytes(value)


def paper_issuance_path(root: Path, value: Mapping[str, object]) -> Path:
    """Return the create-once issuance path for a target session."""
    validate_paper_issuance(value)
    target = _mapping(value["target_session"], field="target_session")
    target_date = _date(target["session_date"], field="target_session.session_date")
    return root / PAPER_ISSUANCE_DIRECTORY / f"{target_date.isoformat()}.json"


def publish_paper_issuance(root: Path, value: Mapping[str, object]) -> Path:
    """Publish one create-once paper issuance under the project root."""
    payload = canonical_paper_issuance_bytes(value)
    directory = ensure_governed_directory(root / PAPER_ISSUANCE_DIRECTORY, root)
    path = (
        directory
        / f"{_mapping(value['target_session'], field='target_session')['session_date']}.json"
    )
    return safe_write_new_bytes(path, payload, root)


def _resolution_core(record: Mapping[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in record.items() if key != "resolution_id"}


def _resolution_id(record: Mapping[str, Any]) -> str:
    digest = _sha256(_canonical_json_bytes(_resolution_core(record)))[:20].lower()
    return f"{record['paper_issuance_id']}-resolution-{digest}"


def _market_window(
    market_frame: pd.DataFrame,
    *,
    symbol: str,
    window: tuple[XNYSSession, ...],
) -> dict[tuple[date, str], dict[str, float]]:
    required = {"date", "symbol", "adjusted_open", "adjusted_high", "adjusted_close"}
    missing = required.difference(market_frame.columns)
    if missing:
        raise PaperSetupError(f"market frame is missing columns: {', '.join(sorted(missing))}")
    frame = market_frame.loc[:, sorted(required)].copy()
    try:
        frame["date"] = pd.to_datetime(frame["date"], errors="raise").dt.date
        frame["symbol"] = frame["symbol"].astype(str)
        for column in ("adjusted_open", "adjusted_high", "adjusted_close"):
            frame[column] = pd.to_numeric(frame[column], errors="raise")
    except (TypeError, ValueError):
        raise PaperSetupError("market frame contains invalid adjusted OHLC data") from None
    dates = {session.session_date for session in window}
    relevant = frame.loc[frame["date"].isin(dates) & frame["symbol"].isin({symbol, BENCHMARK})]
    if relevant.duplicated(["date", "symbol"]).any():
        raise PaperSetupError("market frame has duplicate campaign date-symbol rows")
    rows: dict[tuple[date, str], dict[str, float]] = {}
    for session in window:
        for required_symbol in (symbol, BENCHMARK):
            match = relevant.loc[
                (relevant["date"] == session.session_date) & (relevant["symbol"] == required_symbol)
            ]
            if len(match) != 1:
                raise PaperSetupError(
                    "market frame must contain every campaign session exactly once"
                )
            raw = match.iloc[0]
            prices = {
                column: _positive(raw[column], field=f"{required_symbol}.{column}")
                for column in ("adjusted_open", "adjusted_high", "adjusted_close")
            }
            geometry_tolerance = 1e-7 * max(prices.values())
            if prices["adjusted_high"] + geometry_tolerance < max(
                prices["adjusted_open"], prices["adjusted_close"]
            ):
                raise PaperSetupError("adjusted high is below adjusted open or close")
            rows[(session.session_date, required_symbol)] = prices
    return rows


def build_paper_resolution(
    issuance: Mapping[str, object],
    market_frame: pd.DataFrame,
    *,
    resolved_at: datetime | str,
    source_snapshot_id: str,
    source_snapshot_sha256: str,
    source_retrieved_at: datetime | str,
) -> dict[str, object]:
    """Resolve one eligible campaign after its fixed fifth-session close."""
    validate_paper_issuance(issuance)
    campaign = _mapping(issuance["campaign"], field="campaign")
    if campaign["status"] != "ELIGIBLE":
        raise PaperSetupError("an abstention cannot receive a paper resolution")
    selected = _mapping(campaign["selected_candidate"], field="selected_candidate")
    symbol = _text(selected["symbol"], field="selected_candidate.symbol")
    entry_date = _date(campaign["entry_session"], field="campaign.entry_session")
    window = _session_window(entry_date)
    if campaign["exit_session"] != window[4].session_date.isoformat():
        raise PaperSetupError("issuance no longer binds the fixed fifth session")
    resolved_time = _utc(resolved_at, field="resolved_at")
    retrieved_time = _utc(source_retrieved_at, field="source_retrieved_at")
    if retrieved_time < window[4].close_time:
        raise PaperSetupError("resolution source must be retrieved after the fixed exit close")
    if resolved_time < retrieved_time:
        raise PaperSetupError("resolution cannot precede its source retrieval")
    rows = _market_window(market_frame, symbol=symbol, window=window)
    sector_entry = rows[(window[0].session_date, symbol)]["adjusted_open"]
    sector_exit = rows[(window[4].session_date, symbol)]["adjusted_close"]
    spy_entry = rows[(window[0].session_date, BENCHMARK)]["adjusted_open"]
    spy_exit = rows[(window[4].session_date, BENCHMARK)]["adjusted_close"]
    gross_return_pct = 100.0 * (sector_exit / sector_entry - 1.0)
    net_return_pct = gross_return_pct - 0.10
    spy_return_pct = 100.0 * (spy_exit / spy_entry - 1.0)
    relative_gross_vs_spy_pct = gross_return_pct - spy_return_pct
    maximum_high = max(rows[(session.session_date, symbol)]["adjusted_high"] for session in window)
    mfe_pct = 100.0 * (maximum_high / sector_entry - 1.0)
    result = (
        "WIN"
        if net_return_pct > _FLOAT_TOLERANCE and relative_gross_vs_spy_pct > _FLOAT_TOLERANCE
        else "LOSS"
    )
    record: dict[str, object] = {
        "schema_version": PAPER_RESOLUTION_SCHEMA_VERSION,
        "policy_binding": {"version": PAPER_POLICY_VERSION, "sha256": PAPER_POLICY_SHA256},
        "paper_issuance_id": issuance["issuance_id"],
        "resolved_at_utc": resolved_time.isoformat().replace("+00:00", "Z"),
        "source_binding": {
            "snapshot_id": _text(source_snapshot_id, field="source_snapshot_id"),
            "snapshot_sha256": _sha_text(source_snapshot_sha256, field="source_snapshot_sha256"),
            "retrieved_at_utc": retrieved_time.isoformat().replace("+00:00", "Z"),
        },
        "campaign_binding": {
            "symbol": symbol,
            "sector": selected["sector"],
            "entry_session": window[0].session_date.isoformat(),
            "exit_session": window[4].session_date.isoformat(),
            "holding_sessions": 5,
        },
        "outcome": {
            "sector_entry_adjusted_open": sector_entry,
            "sector_exit_adjusted_close": sector_exit,
            "sector_maximum_adjusted_high": maximum_high,
            "spy_entry_adjusted_open": spy_entry,
            "spy_exit_adjusted_close": spy_exit,
            "round_trip_friction_bps": 10.0,
            "gross_return_pct": gross_return_pct,
            "net_return_pct": net_return_pct,
            "spy_return_pct": spy_return_pct,
            "relative_gross_vs_spy_pct": relative_gross_vs_spy_pct,
            "maximum_favorable_excursion_pct": mfe_pct,
            "mfe_3pct_hit": mfe_pct >= 3.0,
            "primary_result": result,
            "intraday_sequence_assumption": "NONE",
        },
        "publication": "CREATE_ONCE_APPEND_ONLY",
        "claim_boundary": PAPER_POLICY["claim_boundary"],
    }
    record["resolution_id"] = _resolution_id(record)
    validate_paper_resolution(record, issuance=issuance)
    return record


def validate_paper_resolution(
    value: Mapping[str, object],
    *,
    issuance: Mapping[str, object] | None = None,
) -> None:
    """Fail closed if a resolution changes the fixed execution or scoring rule."""
    record = _mapping(value, field="paper resolution")
    _exact_keys(
        record,
        {
            "schema_version",
            "policy_binding",
            "resolution_id",
            "paper_issuance_id",
            "resolved_at_utc",
            "source_binding",
            "campaign_binding",
            "outcome",
            "publication",
            "claim_boundary",
        },
        field="paper resolution",
    )
    if record["schema_version"] != PAPER_RESOLUTION_SCHEMA_VERSION:
        raise PaperSetupError("paper resolution schema version differs from frozen v1")
    if record["policy_binding"] != {"version": PAPER_POLICY_VERSION, "sha256": PAPER_POLICY_SHA256}:
        raise PaperSetupError("paper resolution policy binding differs from frozen v1")
    _text(record["paper_issuance_id"], field="paper_issuance_id")
    resolved_time = _utc(record["resolved_at_utc"], field="resolved_at_utc")
    source = _mapping(record["source_binding"], field="source_binding")
    _exact_keys(
        source, {"snapshot_id", "snapshot_sha256", "retrieved_at_utc"}, field="source_binding"
    )
    _text(source["snapshot_id"], field="source_binding.snapshot_id")
    _sha_text(source["snapshot_sha256"], field="source_binding.snapshot_sha256")
    retrieved_time = _utc(source["retrieved_at_utc"], field="source_binding.retrieved_at_utc")
    if retrieved_time > resolved_time:
        raise PaperSetupError("resolution source retrieval cannot follow resolution")
    binding = _mapping(record["campaign_binding"], field="campaign_binding")
    _exact_keys(
        binding,
        {"symbol", "sector", "entry_session", "exit_session", "holding_sessions"},
        field="campaign_binding",
    )
    symbol = _text(binding["symbol"], field="campaign_binding.symbol")
    if symbol not in SECTORS or binding["sector"] != SECTOR_NAMES[symbol]:
        raise PaperSetupError("resolution campaign has an invalid sector identity")
    entry_date = _date(binding["entry_session"], field="campaign_binding.entry_session")
    window = _session_window(entry_date)
    holding_sessions = _integer(
        binding["holding_sessions"], field="campaign_binding.holding_sessions"
    )
    if binding["exit_session"] != window[4].session_date.isoformat() or holding_sessions != 5:
        raise PaperSetupError("resolution campaign does not use the fixed fifth-session exit")
    if retrieved_time < window[4].close_time:
        raise PaperSetupError("resolution source must follow the fixed exit close")
    outcome = _mapping(record["outcome"], field="outcome")
    _exact_keys(
        outcome,
        {
            "sector_entry_adjusted_open",
            "sector_exit_adjusted_close",
            "sector_maximum_adjusted_high",
            "spy_entry_adjusted_open",
            "spy_exit_adjusted_close",
            "round_trip_friction_bps",
            "gross_return_pct",
            "net_return_pct",
            "spy_return_pct",
            "relative_gross_vs_spy_pct",
            "maximum_favorable_excursion_pct",
            "mfe_3pct_hit",
            "primary_result",
            "intraday_sequence_assumption",
        },
        field="outcome",
    )
    sector_entry = _float(outcome["sector_entry_adjusted_open"], field="sector entry")
    sector_exit = _float(outcome["sector_exit_adjusted_close"], field="sector exit")
    maximum_high = _float(
        outcome["sector_maximum_adjusted_high"], field="sector maximum adjusted high"
    )
    spy_entry = _float(outcome["spy_entry_adjusted_open"], field="SPY entry")
    spy_exit = _float(outcome["spy_exit_adjusted_close"], field="SPY exit")
    if min(sector_entry, sector_exit, maximum_high, spy_entry, spy_exit) <= 0.0:
        raise PaperSetupError("paper resolution prices must be positive")
    if (
        _float(
            outcome["round_trip_friction_bps"],
            field="outcome.round_trip_friction_bps",
        )
        != 10.0
    ):
        raise PaperSetupError("resolution friction differs from frozen v1")
    expected = {
        "gross_return_pct": 100.0 * (sector_exit / sector_entry - 1.0),
        "spy_return_pct": 100.0 * (spy_exit / spy_entry - 1.0),
    }
    expected["net_return_pct"] = expected["gross_return_pct"] - 0.10
    expected["relative_gross_vs_spy_pct"] = (
        expected["gross_return_pct"] - expected["spy_return_pct"]
    )
    for field, expected_value in expected.items():
        observed = _float(outcome[field], field=f"outcome.{field}")
        if not math.isclose(observed, expected_value, rel_tol=1e-12, abs_tol=1e-12):
            raise PaperSetupError(f"outcome.{field} conflicts with embedded prices")
    mfe = _float(
        outcome["maximum_favorable_excursion_pct"],
        field="outcome.maximum_favorable_excursion_pct",
    )
    expected_mfe = 100.0 * (maximum_high / sector_entry - 1.0)
    geometry_tolerance = 1e-7 * max(sector_entry, sector_exit, maximum_high)
    if maximum_high + geometry_tolerance < max(sector_entry, sector_exit) or not math.isclose(
        mfe, expected_mfe, rel_tol=1e-12, abs_tol=1e-12
    ):
        raise PaperSetupError("descriptive MFE conflicts with embedded adjusted prices")
    if _boolean(outcome["mfe_3pct_hit"], field="outcome.mfe_3pct_hit") != (mfe >= 3.0):
        raise PaperSetupError("MFE 3% hit flag conflicts with descriptive MFE")
    expected_result = (
        "WIN"
        if expected["net_return_pct"] > _FLOAT_TOLERANCE
        and expected["relative_gross_vs_spy_pct"] > _FLOAT_TOLERANCE
        else "LOSS"
    )
    if outcome["primary_result"] != expected_result:
        raise PaperSetupError("primary result conflicts with the frozen win rule")
    if outcome["intraday_sequence_assumption"] != "NONE":
        raise PaperSetupError("resolution may not assume intraday target/stop sequencing")
    if (
        record["publication"] != "CREATE_ONCE_APPEND_ONLY"
        or record["claim_boundary"] != PAPER_POLICY["claim_boundary"]
    ):
        raise PaperSetupError("resolution publication or cash-authority boundary changed")
    if issuance is not None:
        validate_paper_issuance(issuance)
        campaign = _mapping(issuance["campaign"], field="issuance.campaign")
        selected = _mapping(campaign["selected_candidate"], field="selected_candidate")
        expected_binding = {
            "symbol": selected["symbol"],
            "sector": selected["sector"],
            "entry_session": campaign["entry_session"],
            "exit_session": campaign["exit_session"],
            "holding_sessions": 5,
        }
        if (
            campaign["status"] != "ELIGIBLE"
            or record["paper_issuance_id"] != issuance["issuance_id"]
        ):
            raise PaperSetupError("resolution does not bind one eligible issuance")
        if not _json_types_and_values_match(binding, expected_binding):
            raise PaperSetupError("resolution campaign binding differs from its issuance")
    if record["resolution_id"] != _resolution_id(record):
        raise PaperSetupError("paper resolution ID does not match its canonical content")


def canonical_paper_resolution_bytes(
    value: Mapping[str, object],
    *,
    issuance: Mapping[str, object] | None = None,
) -> bytes:
    """Return validated canonical JSON bytes for one resolution."""
    validate_paper_resolution(value, issuance=issuance)
    return _canonical_json_bytes(value)


def paper_resolution_path(root: Path, value: Mapping[str, object]) -> Path:
    """Return the create-once resolution path keyed by campaign entry session."""
    validate_paper_resolution(value)
    binding = _mapping(value["campaign_binding"], field="campaign_binding")
    entry_date = _date(binding["entry_session"], field="campaign_binding.entry_session")
    return root / PAPER_RESOLUTION_DIRECTORY / f"{entry_date.isoformat()}.json"


def publish_paper_resolution(
    root: Path,
    value: Mapping[str, object],
    *,
    issuance: Mapping[str, object] | None = None,
) -> Path:
    """Publish one create-once paper resolution under the project root."""
    payload = canonical_paper_resolution_bytes(value, issuance=issuance)
    directory = ensure_governed_directory(root / PAPER_RESOLUTION_DIRECTORY, root)
    binding = _mapping(value["campaign_binding"], field="campaign_binding")
    path = directory / f"{binding['entry_session']}.json"
    return safe_write_new_bytes(path, payload, root)


def _read_paper_json_mapping(path: Path, raw: bytes) -> dict[str, object]:
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise PaperSetupError(f"invalid paper ledger UTF-8: {path}") from exc
    try:
        value = json.loads(text)
    except json.JSONDecodeError as exc:
        raise PaperSetupError(f"invalid paper ledger JSON: {path}") from exc
    return dict(_mapping(value, field=str(path)))


def _read_paper_directory(
    directory: Path,
    root: Path,
) -> list[tuple[Path, bytes, dict[str, object]]]:
    if not os.path.lexists(directory):
        return []
    inspect_existing_components(directory, root)
    if not directory.is_dir():
        raise PaperSetupError(f"paper ledger path is not a directory: {directory}")
    output: list[tuple[Path, bytes, dict[str, object]]] = []
    for path in sorted(directory.glob("*.json"), key=lambda item: item.name):
        inspect_regular_file(path, root, required=True)
        raw = safe_read_bytes(path, root, required=True)
        if raw is None:  # pragma: no cover
            raise PaperSetupError(f"required paper ledger file is missing: {path}")
        output.append((path, raw, _read_paper_json_mapping(path, raw)))
    return output


def load_paper_ledger(
    root: Path,
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    """Load and cross-bind the complete create-once paper-study ledger."""
    issuance_entries = _read_paper_directory(root / PAPER_ISSUANCE_DIRECTORY, root)
    resolution_entries = _read_paper_directory(root / PAPER_RESOLUTION_DIRECTORY, root)
    issuances = [record for _, _, record in issuance_entries]
    resolutions = [record for _, _, record in resolution_entries]

    issuance_by_id: dict[str, dict[str, object]] = {}
    issuance_targets: set[date] = set()
    for path, raw, issuance in issuance_entries:
        validate_paper_issuance(issuance)
        issuance_id = _text(issuance["issuance_id"], field="issuance_id")
        target = _decision_target_date(issuance)
        if issuance_id in issuance_by_id or target in issuance_targets:
            raise PaperSetupError("paper issuance ledger contains a duplicate target or identity")
        if path.name != f"{target.isoformat()}.json":
            raise PaperSetupError("paper issuance filename does not match its target session")
        if raw != canonical_paper_issuance_bytes(issuance):
            raise PaperSetupError("paper issuance bytes are not canonical")
        issuance_by_id[issuance_id] = issuance
        issuance_targets.add(target)
    _validated_decision_chronology(issuances)

    resolution_ids: set[str] = set()
    resolved_issuance_ids: set[str] = set()
    resolution_targets: set[date] = set()
    for path, raw, resolution in resolution_entries:
        validate_paper_resolution(resolution)
        resolution_id = _text(resolution["resolution_id"], field="resolution_id")
        issuance_id = _text(resolution["paper_issuance_id"], field="paper_issuance_id")
        binding = _mapping(resolution["campaign_binding"], field="campaign_binding")
        target = _date(binding["entry_session"], field="campaign_binding.entry_session")
        if issuance_id not in issuance_by_id:
            raise PaperSetupError("paper resolution is orphaned from the retained issuance ledger")
        if (
            resolution_id in resolution_ids
            or issuance_id in resolved_issuance_ids
            or target in resolution_targets
        ):
            raise PaperSetupError("paper resolution ledger contains a duplicate resolution")
        if path.name != f"{target.isoformat()}.json":
            raise PaperSetupError("paper resolution filename does not match its target session")
        retained_issuance = issuance_by_id[issuance_id]
        validate_paper_resolution(resolution, issuance=retained_issuance)
        if raw != canonical_paper_resolution_bytes(
            resolution,
            issuance=retained_issuance,
        ):
            raise PaperSetupError("paper resolution bytes are not canonical")
        resolution_ids.add(resolution_id)
        resolved_issuance_ids.add(issuance_id)
        resolution_targets.add(target)
    return issuances, resolutions


def _wilson_lower(successes: int, total: int) -> float | None:
    if total == 0:
        return None
    proportion = successes / total
    denominator = 1.0 + _Z_95**2 / total
    centre = proportion + _Z_95**2 / (2.0 * total)
    margin = _Z_95 * math.sqrt(
        proportion * (1.0 - proportion) / total + _Z_95**2 / (4.0 * total**2)
    )
    return 100.0 * (centre - margin) / denominator


def _maximum_drawdown(returns_pct: Sequence[float]) -> float | None:
    if not returns_pct:
        return None
    equity = 1.0
    peak = 1.0
    maximum = 0.0
    for return_pct in returns_pct:
        factor = 1.0 + return_pct / 100.0
        if factor <= 0.0:
            return 100.0
        equity *= factor
        peak = max(peak, equity)
        maximum = max(maximum, 100.0 * (1.0 - equity / peak))
    return maximum


def _coverage(
    issuances: Sequence[Mapping[str, object]],
    *,
    current_refresh_target_session: date | None,
) -> dict[str, object]:
    ordered = _validated_decision_chronology(issuances)
    dates = [_decision_target_date(item) for item in ordered]
    latest_retained = dates[-1] if dates else None
    if current_refresh_target_session is not None and (
        latest_retained is None or current_refresh_target_session < latest_retained
    ):
        raise PaperSetupError(
            "current refresh target cannot precede the latest retained paper decision"
        )
    coverage_end = current_refresh_target_session or latest_retained
    if coverage_end is not None:
        expected_dates = [
            session.session_date
            for session in xnys_sessions(PAPER_FIRST_TARGET_SESSION, coverage_end)
        ]
        observed_set = set(dates)
        current = 0
        longest = 0
        for session_date in expected_dates:
            if session_date in observed_set:
                current += 1
                longest = max(longest, current)
            else:
                current = 0
        retained = len(dates)
        expected = len(expected_dates)
    else:
        retained = 0
        expected = 0
        longest = 0
    explicit_misses = sum(
        _mapping(item["campaign"], field="campaign")["status"] == "OPERATIONAL_MISS"
        for item in ordered
    )
    timely = retained - explicit_misses
    gaps = expected - retained
    coverage_pct = None if expected == 0 else 100.0 * timely / expected
    current_target_retained = (
        current_refresh_target_session is not None
        and latest_retained == current_refresh_target_session
    )
    return {
        "artifact_target_sessions": retained,
        "calendar_target_sessions_spanned": expected,
        "observed_target_sessions": retained,
        "expected_target_sessions": expected,
        "valid_timely_decision_records": timely,
        "operational_miss_count": explicit_misses,
        "unrecorded_target_gap_count": gaps,
        "operational_coverage_pct": coverage_pct,
        "consecutive_observed_target_sessions": longest,
        "consecutive_retained_target_decisions": longest,
        "current_refresh_target_session": (
            current_refresh_target_session.isoformat()
            if current_refresh_target_session is not None
            else None
        ),
        "current_refresh_target_retained": current_target_retained,
        "source": "RETAINED_IMMUTABLE_DECISION_ARTIFACTS_ONLY",
    }


def build_paper_scorecard(
    issuances: Sequence[Mapping[str, object]],
    resolutions: Sequence[Mapping[str, object]],
    *,
    current_refresh_target_session: date | None,
) -> dict[str, object]:
    """Build a scorecard from retained artifacts and the current refresh boundary.

    Review eligibility requires the production refresh to bind its current
    prospective target here.  An unbound or missing trailing target therefore
    cannot be mistaken for a complete cohort.
    """
    issuance_list = list(issuances)
    resolution_list = list(resolutions)
    ordered = _validated_decision_chronology(issuance_list)
    issuance_by_id = {str(item["issuance_id"]): item for item in issuance_list}
    resolution_by_issuance: dict[str, Mapping[str, object]] = {}
    for resolution in resolution_list:
        issuance_id = _text(
            _mapping(resolution, field="resolution").get("paper_issuance_id"),
            field="resolution.paper_issuance_id",
        )
        if issuance_id not in issuance_by_id or issuance_id in resolution_by_issuance:
            raise PaperSetupError("resolution is duplicate or does not bind a supplied issuance")
        validate_paper_resolution(resolution, issuance=issuance_by_id[issuance_id])
        resolution_by_issuance[issuance_id] = resolution

    eligible = [
        item
        for item in ordered
        if _mapping(item["campaign"], field="campaign")["status"] == "ELIGIBLE"
    ]
    overlap = [
        item
        for item in ordered
        if _mapping(item["campaign"], field="campaign")["status"] == "OVERLAP_ABSTENTION"
    ]
    operational_misses = [
        item
        for item in ordered
        if _mapping(item["campaign"], field="campaign")["status"] == "OPERATIONAL_MISS"
    ]
    abstentions = [
        item
        for item in ordered
        if _mapping(item["campaign"], field="campaign")["status"] == "ABSTAIN"
    ]
    primary = eligible

    resolved_primary = [
        resolution_by_issuance[str(item["issuance_id"])]
        for item in primary
        if str(item["issuance_id"]) in resolution_by_issuance
    ]
    outcomes = [_mapping(item["outcome"], field="outcome") for item in resolved_primary]
    wins = sum(item["primary_result"] == "WIN" for item in outcomes)
    losses = len(outcomes) - wins
    returns = [_finite(item["net_return_pct"], field="net_return_pct") for item in outcomes]
    mean_return = statistics.fmean(returns) if returns else None
    median_return = statistics.median(returns) if returns else None
    gross_profit = sum(value for value in returns if value > 0.0)
    gross_loss = abs(sum(value for value in returns if value < 0.0))
    profit_factor = gross_profit / gross_loss if gross_loss > 0.0 else None
    profit_factor_status = (
        "FINITE"
        if gross_loss > 0.0
        else "POSITIVE_WITH_NO_LOSSES"
        if gross_profit > 0.0
        else "UNAVAILABLE"
    )
    win_rate = None if not outcomes else 100.0 * wins / len(outcomes)
    wilson = _wilson_lower(wins, len(outcomes))
    mfe_hits = sum(item["mfe_3pct_hit"] is True for item in outcomes)
    mfe_hit_rate = None if not outcomes else 100.0 * mfe_hits / len(outcomes)
    coverage = _coverage(
        issuance_list,
        current_refresh_target_session=current_refresh_target_session,
    )
    pending_primary = len(primary) - len(resolved_primary)
    pending_eligible = pending_primary
    max_drawdown = _maximum_drawdown(returns)
    worst_trade = min(returns) if returns else None

    review = cast(Mapping[str, object], PAPER_POLICY["review_gate"])
    minimum_profit_factor = _finite(
        review["minimum_profit_factor"], field="review_gate.minimum_profit_factor"
    )
    minimum_resolved = _integer(
        review["minimum_resolved_primary_campaigns"],
        field="review_gate.minimum_resolved_primary_campaigns",
    )
    minimum_win_rate = _finite(
        review["minimum_observed_win_rate_pct"],
        field="review_gate.minimum_observed_win_rate_pct",
    )
    minimum_wilson = _finite(
        review["minimum_wilson_95_lower_bound_pct_exclusive"],
        field="review_gate.minimum_wilson_95_lower_bound_pct_exclusive",
    )
    maximum_drawdown = _finite(
        review["maximum_compounded_drawdown_pct"],
        field="review_gate.maximum_compounded_drawdown_pct",
    )
    minimum_worst_trade = _finite(
        review["minimum_worst_trade_pct"], field="review_gate.minimum_worst_trade_pct"
    )
    minimum_consecutive = _integer(
        review["minimum_consecutive_observed_target_sessions"],
        field="review_gate.minimum_consecutive_observed_target_sessions",
    )
    minimum_coverage = _finite(
        review["minimum_operational_coverage_pct"],
        field="review_gate.minimum_operational_coverage_pct",
    )
    observed_consecutive = _integer(
        coverage["consecutive_observed_target_sessions"],
        field="coverage.consecutive_observed_target_sessions",
    )
    raw_coverage_pct = coverage["operational_coverage_pct"]
    coverage_pct = (
        None
        if raw_coverage_pct is None
        else _finite(raw_coverage_pct, field="coverage.operational_coverage_pct")
    )
    profit_factor_pass = (
        profit_factor is not None and profit_factor >= minimum_profit_factor
    ) or profit_factor_status == "POSITIVE_WITH_NO_LOSSES"
    criteria: dict[str, bool] = {
        "resolved_primary_campaigns": len(outcomes) >= minimum_resolved,
        "observed_win_rate": win_rate is not None and win_rate >= minimum_win_rate,
        "wilson_95_lower_bound": wilson is not None and wilson > minimum_wilson,
        "positive_mean_net_return": mean_return is not None and mean_return > 0.0,
        "positive_median_net_return": median_return is not None and median_return > 0.0,
        "profit_factor": profit_factor_pass,
        "maximum_compounded_drawdown": max_drawdown is not None
        and max_drawdown <= maximum_drawdown,
        "worst_trade": worst_trade is not None and worst_trade >= minimum_worst_trade,
        "consecutive_observed_target_sessions": observed_consecutive >= minimum_consecutive,
        "operational_coverage": coverage_pct is not None and coverage_pct >= minimum_coverage,
        "complete_retained_target_ledger": _integer(
            coverage["unrecorded_target_gap_count"],
            field="coverage.unrecorded_target_gap_count",
        )
        == 0,
        "current_refresh_target_retained": coverage["current_refresh_target_retained"] is True,
        "no_unresolved_primary_campaigns": pending_primary == 0,
    }
    if all(criteria.values()):
        promotion_status = "REVIEW_ELIGIBLE_NOT_CASH_AUTHORITY"
    else:
        promotion_status = "PAPER_ONLY_NOT_REVIEW_ELIGIBLE"

    scorecard: dict[str, object] = {
        "schema_version": PAPER_SCORECARD_SCHEMA_VERSION,
        "policy_binding": {"version": PAPER_POLICY_VERSION, "sha256": PAPER_POLICY_SHA256},
        "sample": {
            "issuance_count": len(issuance_list),
            "eligible_campaign_count": len(eligible),
            "abstention_count": len(abstentions),
            "primary_non_overlapping_count": len(primary),
            "overlap_excluded_count": len(overlap),
            "operational_miss_count": len(operational_misses),
            "pending_eligible_count": pending_eligible,
            "pending_primary_count": pending_primary,
            "resolved_primary_count": len(outcomes),
            "win_count": wins,
            "loss_count": losses,
        },
        "metrics": {
            "observed_win_rate_pct": win_rate,
            "wilson_95_lower_bound_pct": wilson,
            "mean_net_return_pct": mean_return,
            "median_net_return_pct": median_return,
            "profit_factor": profit_factor,
            "profit_factor_status": profit_factor_status,
            "maximum_compounded_drawdown_pct": max_drawdown,
            "worst_trade_pct": worst_trade,
            "mfe_3pct_hit_rate_pct": mfe_hit_rate,
            "mfe_role": "DESCRIPTIVE_ONLY_NOT_AN_EXECUTION_ASSUMPTION",
        },
        "coverage": coverage,
        "promotion": {
            "status": promotion_status,
            "criteria": criteria,
            "cash_authority": False,
            "meaning": (
                "Passing warrants human review only; it does not authorize or recommend a trade."
            ),
        },
    }
    _canonical_json_bytes(scorecard)
    return scorecard


def canonical_paper_scorecard_bytes(value: Mapping[str, object]) -> bytes:
    """Return canonical JSON bytes for a scorecard built by this module."""
    record = _mapping(value, field="paper scorecard")
    if record.get("schema_version") != PAPER_SCORECARD_SCHEMA_VERSION:
        raise PaperSetupError("paper scorecard schema version differs from frozen v1")
    if record.get("policy_binding") != {
        "version": PAPER_POLICY_VERSION,
        "sha256": PAPER_POLICY_SHA256,
    }:
        raise PaperSetupError("paper scorecard policy binding differs from frozen v1")
    promotion = _mapping(record.get("promotion"), field="promotion")
    if promotion.get("cash_authority") is not False:
        raise PaperSetupError("paper scorecard can never confer cash authority")
    if promotion.get("status") not in {
        "PAPER_ONLY_NOT_REVIEW_ELIGIBLE",
        "REVIEW_ELIGIBLE_NOT_CASH_AUTHORITY",
    }:
        raise PaperSetupError("paper scorecard promotion status violates the frozen protocol")
    return _canonical_json_bytes(record)
