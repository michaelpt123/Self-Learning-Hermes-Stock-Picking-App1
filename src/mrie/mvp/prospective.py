"""Immutable prospective paper-hypothesis issuance for the MRIE MVP.

This module has no market-data retrieval and performs no target-session
resolution.  It freezes only information known after the source session close
and before the next XNYS open, then publishes one create-once issuance artifact.
Any later resolution belongs in a distinct append-only artifact.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from collections.abc import Mapping, Sequence
from dataclasses import asdict
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any, Final, cast

from mrie.mvp.config import (
    NEXT_DAY_POLICY_FROZEN_AT_UTC,
    NEXT_DAY_POLICY_VERSION,
    NEXT_DAY_PROSPECTIVE_FINAL_REVIEW,
    NEXT_DAY_PROSPECTIVE_FIRST_TARGET,
    NEXT_DAY_PROSPECTIVE_INITIAL_REVIEW,
    SECTOR_NAMES,
    SECTORS,
)
from mrie.mvp.next_day import NEXT_DAY_SCHEMA_VERSION, NextDayPolicy
from mrie.paths import ensure_governed_directory, safe_write_new_bytes
from mrie.sources.calendar import (
    XNYS_CALENDAR_NAME,
    XNYS_CALENDAR_PACKAGE,
    XNYS_CALENDAR_PACKAGE_VERSION,
    XNYS_CALENDAR_VERSION_ID,
    XNYSSession,
    xnys_sessions,
)

PROSPECTIVE_ISSUANCE_SCHEMA_VERSION: Final = "mrie.prospective_issuance.v1"
PROSPECTIVE_LEDGER_VERSION: Final = "mrie.prospective_ledger.v1"
PROSPECTIVE_ISSUANCE_DIRECTORY: Final = Path("data/mvp/prospective/issuances")

_SHA256_PATTERN: Final = re.compile(r"^[0-9A-F]{64}$")
_EXECUTION_DIRECTIVE_PATTERN: Final = re.compile(
    r"\b(?:trade|trades|traded|trading|order|orders|ordered|ordering)\b",
    re.IGNORECASE,
)
_FORBIDDEN_ISSUANCE_KEY_FRAGMENTS: Final = (
    "actual",
    "future",
    "outcome",
    "realized",
)
_LIVE_STATUSES: Final = frozenset(
    {
        "WORKING_HYPOTHESIS",
        "EXPLORATORY_LEAN",
        "EXPLORATORY_EARLY_CLOSE",
        "NO_CLEAR_SETUP",
    }
)
_CONFIDENCE_FIELDS: Final = (
    "label",
    "retrospective_hit_rate_pct",
    "raw_successes",
    "raw_denominator",
    "reason",
    "holdout_status",
    "calibration_basis",
)
_EVIDENCE_FACTORS: Final = (
    "rank",
    "relative_strength_5",
    "momentum_acceleration",
    "trend",
    "volume_confirmation",
    "score_change_5",
)
_STUDY_PROTOCOL: Final = {
    "first_target_session": NEXT_DAY_PROSPECTIVE_FIRST_TARGET,
    "initial_review_after_consecutive_target_sessions": NEXT_DAY_PROSPECTIVE_INITIAL_REVIEW,
    "final_review_after_consecutive_target_sessions": NEXT_DAY_PROSPECTIVE_FINAL_REVIEW,
    "counting_unit": (
        "ONE_CONSECUTIVE_TARGET_SESSION_HEADLINE_HYPOTHESIS_ABSTENTION_OR_OPERATIONAL_MISS"
    ),
    "development_history_status": "DEVELOPMENT_ONLY_NOT_UNTOUCHED",
    "tuning_status": "V1_FROZEN_NO_TUNING_THROUGH_FINAL_REVIEW",
    "version_change_rule": "A changed policy starts a new prospective cohort.",
    "target_sequence_rule": (
        "Every consecutive XNYS session beginning 2026-11-27 receives one immutable sequence "
        "position and enters the checkpoint-session and coverage denominators; no unavailable, "
        "early-close, or otherwise difficult session may be skipped."
    ),
    "missed_issuance_rule": (
        "If no valid create-once issuance exists before target open, append one operational-miss "
        "record for that target without backfill. It counts in checkpoint-session and coverage "
        "denominators and never in the accuracy denominator."
    ),
    "resolution_artifact_rule": (
        "A separate append-only resolution may be created only after target close "
        "and source availability."
    ),
    "primary_scoring": {
        "unit": "ONE_PREISSUED_TARGET_SESSION_HEADLINE_ONLY",
        "absolute_label_pct": "100 * (sector_adjusted_close_target / sector_adjusted_close_as_of - 1)",
        "relative_label_pct": (
            "100 * ((sector_adjusted_close_target / sector_adjusted_close_as_of) / "
            "(SPY_adjusted_close_target / SPY_adjusted_close_as_of) - 1)"
        ),
        "epsilon_pct": 1e-9,
        "bullish_success": "Both primary label values are strictly greater than epsilon_pct.",
        "bearish_success": "Both primary label values are strictly less than negative epsilon_pct.",
        "accuracy_denominator": "RESOLVED_DIRECTIONAL_HEADLINES_ONLY",
    },
    "regular_session_proxy": {
        "status": "SEPARATE_DESCRIPTIVE_MEASURE_NOT_PRIMARY_SCORING",
        "absolute_label_pct": (
            "100 * (sector_adjusted_close_target / sector_adjusted_open_target - 1)"
        ),
        "relative_label_pct": (
            "100 * ((sector_adjusted_close_target / sector_adjusted_open_target) / "
            "(SPY_adjusted_close_target / SPY_adjusted_open_target) - 1)"
        ),
    },
    "abstention_rule": (
        "A resolved headline abstention counts in coverage and never as a success or failure."
    ),
    "exploratory_row_rule": (
        "Non-headline exploratory sector rows are retained for context and never scored."
    ),
    "early_close_rule": (
        "An early-close target must have a headline abstention; it is retained in the "
        "early-close coverage bucket and never scored by the full-session rule."
    ),
    "missing_data_rule": (
        "Do not impute. A target-data outage is disclosed as an append-only operational status; "
        "the target still counts in checkpoint-session and coverage denominators but is excluded "
        "from the accuracy denominator until an eligible immutable primary score exists."
    ),
    "resolution_source_vintage_rule": (
        "Bind the first eligible source snapshot retrieved at or after the official target "
        "close with the target sector and SPY bars present, last-completed session and latest "
        "bar both equal to the target session, and completed-session lag equal to zero. Retain "
        "its snapshot identity, SHA-256, and retrieval timestamp in the append-only resolution."
    ),
    "corrected_data_rule": (
        "The first complete eligible post-close source snapshot binds the primary score. "
        "A later provider correction is retained only as a separate append-only observation "
        "and never silently recomputes, overwrites, or rescales the original primary score or "
        "checkpoint aggregate."
    ),
}
_REQUIRED_TOP_LEVEL_FIELDS: Final = frozenset(
    {
        "schema_version",
        "ledger_version",
        "issuance_id",
        "issued_at_utc",
        "resolution_status",
        "aggregate_validation_status",
        "policy_binding",
        "artifact_binding",
        "source_binding",
        "information_cutoff",
        "target_session",
        "study_protocol",
        "headline",
        "hypotheses",
        "abstentions",
    }
)
_SCHEMA_CONTRACT: Final = {
    "schema_version": PROSPECTIVE_ISSUANCE_SCHEMA_VERSION,
    "required_top_level_fields": sorted(_REQUIRED_TOP_LEVEL_FIELDS),
    "resolution_status": "PENDING",
    "publication": "CREATE_ONCE_APPEND_ONLY",
    "resolution_artifact": "SEPARATE_AFTER_TARGET_CLOSE_AND_SOURCE_AVAILABILITY",
    "forbidden_issuance_key_fragments": list(_FORBIDDEN_ISSUANCE_KEY_FRAGMENTS),
}


class ProspectiveLedgerError(ValueError):
    """Raised when an issuance would violate the frozen prospective contract."""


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
        raise ProspectiveLedgerError("prospective content must be finite JSON data") from exc
    return (rendered + "\n").encode("utf-8")


def _sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest().upper()


def _is_finite_number(value: object) -> bool:
    return type(value) in (int, float) and math.isfinite(float(cast(int | float, value)))


def _is_finite_positive(value: object) -> bool:
    return _is_finite_number(value) and float(cast(int | float, value)) > 0.0


PROSPECTIVE_SCHEMA_SHA256: Final = _sha256(_canonical_json_bytes(_SCHEMA_CONTRACT))
PROSPECTIVE_STUDY_PROTOCOL_SHA256: Final = _sha256(_canonical_json_bytes(_STUDY_PROTOCOL))
FROZEN_NEXT_DAY_POLICY: Final = asdict(NextDayPolicy())
FROZEN_NEXT_DAY_POLICY_SHA256: Final = _sha256(_canonical_json_bytes(FROZEN_NEXT_DAY_POLICY))


def _module_sha256(filename: str) -> str:
    return _sha256(Path(__file__).with_name(filename).read_bytes())


RETAINED_LEGACY_ISSUER_MODULE_SHA256: Final = (
    "F85CBC6A2A402EFEF196CBA58BA578D23A0A9DDEF156FDAC4BF42B3599E8C23D"
)
ACCEPTED_ISSUER_MODULE_SHA256S: Final[frozenset[str]] = frozenset(
    {
        RETAINED_LEGACY_ISSUER_MODULE_SHA256,
        _module_sha256("prospective.py"),
    }
)


def _require_mapping(value: object, *, field: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ProspectiveLedgerError(f"{field} must be an object")
    if any(type(key) is not str for key in value):
        raise ProspectiveLedgerError(f"{field} keys must be strings")
    return value


def _require_nonempty_string(value: object, *, field: str) -> str:
    if type(value) is not str or not value.strip():
        raise ProspectiveLedgerError(f"{field} must be a non-empty string")
    return value.strip()


def _require_sha256(value: object, *, field: str) -> str:
    normalized = _require_nonempty_string(value, field=field).upper()
    if _SHA256_PATTERN.fullmatch(normalized) is None:
        raise ProspectiveLedgerError(f"{field} must be a 64-character SHA-256")
    return normalized


def _parse_date(value: object, *, field: str) -> date:
    if type(value) is not str:
        raise ProspectiveLedgerError(f"{field} must be an ISO date")
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        raise ProspectiveLedgerError(f"{field} must be an ISO date") from None
    return parsed


def _parse_utc(value: object, *, field: str) -> datetime:
    if type(value) is datetime:
        parsed = value
    elif type(value) is str:
        candidate = value[:-1] + "+00:00" if value.endswith("Z") else value
        try:
            parsed = datetime.fromisoformat(candidate)
        except ValueError:
            raise ProspectiveLedgerError(f"{field} must be a timezone-aware timestamp") from None
    else:
        raise ProspectiveLedgerError(f"{field} must be a timezone-aware timestamp")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ProspectiveLedgerError(f"{field} must be timezone-aware")
    return parsed.astimezone(UTC)


def _utc_text(value: object, *, field: str) -> str:
    return _parse_utc(value, field=field).isoformat().replace("+00:00", "Z")


def _resolve_calendar_binding(
    *,
    as_of_date: date,
    target: Mapping[str, Any],
) -> tuple[XNYSSession, XNYSSession]:
    target_date = _parse_date(target.get("session_date"), field="target_session.session_date")
    first_target = date.fromisoformat(NEXT_DAY_PROSPECTIVE_FIRST_TARGET)
    if target_date < first_target:
        raise ProspectiveLedgerError(
            f"target session precedes frozen first target {NEXT_DAY_PROSPECTIVE_FIRST_TARGET}"
        )
    sessions = xnys_sessions(as_of_date, target_date)
    source_matches = [session for session in sessions if session.session_date == as_of_date]
    subsequent = [session for session in sessions if session.session_date > as_of_date]
    if len(source_matches) != 1:
        raise ProspectiveLedgerError("as-of date is not one exact XNYS session")
    if not subsequent or subsequent[0].session_date != target_date:
        raise ProspectiveLedgerError("target is not the first XNYS session after the as-of cutoff")
    target_session = subsequent[0]
    expected = {
        "session_date": target_session.session_date.isoformat(),
        "open_utc": target_session.open_time.isoformat(),
        "close_utc": target_session.close_time.isoformat(),
        "is_early_close": target_session.is_early_close,
        "calendar_version": target_session.calendar_version_id,
    }
    for key, expected_value in expected.items():
        if target.get(key) != expected_value:
            raise ProspectiveLedgerError(f"target_session.{key} conflicts with exact XNYS identity")
    warning = target.get("comparability_warning")
    if target_session.is_early_close:
        _require_nonempty_string(warning, field="target_session.comparability_warning")
    elif warning is not None:
        raise ProspectiveLedgerError(
            "a regular target session must not carry an early-close warning"
        )
    return source_matches[0], target_session


def _confidence(value: object) -> dict[str, Any]:
    source = _require_mapping(value, field="live_hypothesis.confidence")
    selected = {key: source[key] for key in _CONFIDENCE_FIELDS if key in source}
    for key in ("label", "reason", "holdout_status", "calibration_basis"):
        _require_nonempty_string(selected.get(key), field=f"confidence.{key}")
    for key in ("raw_successes", "raw_denominator"):
        count = selected.get(key)
        if type(count) is not int or count < 0:
            raise ProspectiveLedgerError(f"confidence.{key} must be a non-negative integer")
    if selected["raw_successes"] > selected["raw_denominator"]:
        raise ProspectiveLedgerError("confidence successes cannot exceed its denominator")
    rate = selected.get("retrospective_hit_rate_pct")
    if rate is not None and (
        not _is_finite_number(rate) or not 0.0 <= float(cast(int | float, rate)) <= 100.0
    ):
        raise ProspectiveLedgerError("confidence hit rate must be null or a finite percentage")
    _canonical_json_bytes(selected)
    return selected


def _string_list(value: object, *, field: str) -> list[str]:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise ProspectiveLedgerError(f"{field} must be a list of strings")
    result: list[str] = []
    for item in value:
        result.append(_require_nonempty_string(item, field=field))
    return result


def _evidence_list(value: object, *, field: str) -> list[dict[str, object]]:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise ProspectiveLedgerError(f"{field} must be a list of evidence objects")
    result: list[dict[str, object]] = []
    expected_keys = {"factor", "value", "vote", "interpretation"}
    for index, raw_item in enumerate(value):
        item = _require_mapping(raw_item, field=f"{field}[{index}]")
        if set(item) != expected_keys:
            raise ProspectiveLedgerError(f"{field}[{index}] has unexpected evidence fields")
        factor = _require_nonempty_string(item.get("factor"), field=f"{field}[{index}].factor")
        number = item.get("value")
        if not _is_finite_number(number):
            raise ProspectiveLedgerError(f"{field}[{index}].value must be finite numeric data")
        vote = item.get("vote")
        if type(vote) is not int or vote not in {-1, 0, 1}:
            raise ProspectiveLedgerError(f"{field}[{index}].vote must be -1, 0, or 1")
        interpretation = _require_nonempty_string(
            item.get("interpretation"), field=f"{field}[{index}].interpretation"
        )
        result.append(
            {
                "factor": factor,
                "value": number,
                "vote": vote,
                "interpretation": interpretation,
            }
        )
    factors = tuple(item["factor"] for item in result)
    if factors and factors != _EVIDENCE_FACTORS:
        raise ProspectiveLedgerError(f"{field} must contain the exact six factors in order")
    return result


def _partition_live_hypotheses(
    value: object,
    *,
    target_is_early_close: bool,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise ProspectiveLedgerError("live_hypotheses must be a list")
    hypotheses: list[dict[str, Any]] = []
    abstentions: list[dict[str, Any]] = []
    seen: set[str] = set()
    for raw_item in value:
        item = _require_mapping(raw_item, field="live_hypothesis")
        symbol = _require_nonempty_string(item.get("symbol"), field="live_hypothesis.symbol")
        if symbol not in SECTORS or symbol in seen:
            raise ProspectiveLedgerError("live hypotheses must contain each sector exactly once")
        seen.add(symbol)
        status = _require_nonempty_string(item.get("status"), field=f"{symbol}.status")
        if status not in _LIVE_STATUSES:
            raise ProspectiveLedgerError(f"{symbol} has an unsupported prospective status")
        scenario = _require_nonempty_string(item.get("scenario"), field=f"{symbol}.scenario")
        if status == "NO_CLEAR_SETUP" and scenario != "MIXED_OR_FLAT":
            raise ProspectiveLedgerError(f"{symbol} abstention must use MIXED_OR_FLAT")
        if status != "NO_CLEAR_SETUP" and scenario not in {"BULLISH", "BEARISH"}:
            raise ProspectiveLedgerError(f"{symbol} hypothesis must be directional")
        if target_is_early_close and status in {"WORKING_HYPOTHESIS", "EXPLORATORY_LEAN"}:
            raise ProspectiveLedgerError(
                f"{symbol} cannot be promoted by full-session evidence for an early close"
            )
        if status == "EXPLORATORY_EARLY_CLOSE" and not target_is_early_close:
            raise ProspectiveLedgerError(
                f"{symbol} early-close status requires an early-close target"
            )
        sector = _require_nonempty_string(item.get("sector"), field=f"{symbol}.sector")
        if sector != SECTOR_NAMES[symbol]:
            raise ProspectiveLedgerError(f"{symbol}.sector does not match the official sector name")
        evidence = _evidence_list(item.get("evidence", []), field=f"{symbol}.evidence")
        common: dict[str, Any] = {
            "symbol": symbol,
            "sector": sector,
            "status": status,
            "scenario": scenario,
            "confidence": _confidence(item.get("confidence", {})),
            "evidence": evidence,
        }
        signal_fields = (
            "signal_votes",
            "signal_vote_threshold",
            "reference_adjusted_close",
            "reference_relative_ratio_vs_spy",
        )
        if evidence:
            votes = item.get("signal_votes")
            threshold = item.get("signal_vote_threshold")
            if type(votes) is not int:
                raise ProspectiveLedgerError(f"{symbol}.signal_votes must be an integer")
            if type(threshold) is not int:
                raise ProspectiveLedgerError(f"{symbol}.signal_vote_threshold must be an integer")
            if threshold != FROZEN_NEXT_DAY_POLICY["directional_vote_threshold"]:
                raise ProspectiveLedgerError(
                    f"{symbol} signal threshold differs from frozen policy"
                )
            if sum(cast(int, entry["vote"]) for entry in evidence) != votes:
                raise ProspectiveLedgerError(f"{symbol} evidence votes do not sum to signal_votes")
            expected_scenario = (
                "BULLISH"
                if votes >= threshold
                else "BEARISH"
                if votes <= -threshold
                else "MIXED_OR_FLAT"
            )
            if scenario != expected_scenario:
                raise ProspectiveLedgerError(f"{symbol} scenario conflicts with its signal votes")
            close_reference = item.get("reference_adjusted_close")
            ratio_reference = item.get("reference_relative_ratio_vs_spy")
            for field, number in (
                ("reference_adjusted_close", close_reference),
                ("reference_relative_ratio_vs_spy", ratio_reference),
            ):
                if not _is_finite_positive(number):
                    raise ProspectiveLedgerError(f"{symbol}.{field} must be finite and positive")
            common.update(
                {
                    "signal_votes": votes,
                    "signal_vote_threshold": threshold,
                    "reference_adjusted_close": close_reference,
                    "reference_relative_ratio_vs_spy": ratio_reference,
                }
            )
        elif status != "NO_CLEAR_SETUP":
            raise ProspectiveLedgerError(f"{symbol} directional hypothesis requires six factors")
        elif any(field in item for field in signal_fields):
            raise ProspectiveLedgerError(f"{symbol} incomplete evidence cannot carry signal fields")
        if status == "NO_CLEAR_SETUP":
            common["reason"] = _require_nonempty_string(
                item.get("reason", "No directional evidence gate was satisfied."),
                field=f"{symbol}.reason",
            )
            if "invalidation_conditions" in item:
                common["invalidation_conditions"] = _string_list(
                    item.get("invalidation_conditions"),
                    field=f"{symbol}.invalidation_conditions",
                )
            abstentions.append(common)
            continue
        common["invalidation_conditions"] = _string_list(
            item.get("invalidation_conditions", []),
            field=f"{symbol}.invalidation_conditions",
        )
        if status == "EXPLORATORY_EARLY_CLOSE":
            common["target_session_override"] = _require_nonempty_string(
                item.get("target_session_override"),
                field=f"{symbol}.target_session_override",
            )
        hypotheses.append(common)
    if seen != set(SECTORS):
        raise ProspectiveLedgerError("live hypotheses must retain all eleven sector decisions")
    return hypotheses, abstentions


def _headline(value: object) -> dict[str, Any]:
    source = _require_mapping(value, field="headline")
    status = _require_nonempty_string(source.get("status"), field="headline.status")
    if status not in {"WORKING_HYPOTHESIS", "NO_CLEAR_SETUP"}:
        raise ProspectiveLedgerError("headline has an unsupported status")
    selected = {
        "status": status,
        "scenario": _require_nonempty_string(source.get("scenario"), field="headline.scenario"),
        "target_symbol": source.get("target_symbol"),
        "target_sector": source.get("target_sector"),
        "confidence": _confidence(source.get("confidence", {})),
    }
    if status == "WORKING_HYPOTHESIS":
        symbol = _require_nonempty_string(selected["target_symbol"], field="headline.target_symbol")
        if symbol not in SECTORS:
            raise ProspectiveLedgerError("headline target symbol is outside the sector universe")
        target_sector = _require_nonempty_string(
            selected["target_sector"], field="headline.target_sector"
        )
        if target_sector != SECTOR_NAMES[symbol]:
            raise ProspectiveLedgerError("headline target sector is not the official sector name")
    elif selected["target_symbol"] is not None or selected["target_sector"] is not None:
        raise ProspectiveLedgerError("an abstaining headline cannot name a target")
    return selected


def _walk(value: object, *, path: str = "$") -> None:
    if isinstance(value, Mapping):
        for key, child in value.items():
            if type(key) is not str:
                raise ProspectiveLedgerError(f"{path} contains a non-string key")
            lowered = key.casefold()
            if any(fragment in lowered for fragment in _FORBIDDEN_ISSUANCE_KEY_FRAGMENTS):
                raise ProspectiveLedgerError(f"issuance key {path}.{key} is prohibited")
            _walk(child, path=f"{path}.{key}")
        return
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        for index, child in enumerate(value):
            _walk(child, path=f"{path}[{index}]")
        return
    if type(value) is str and _EXECUTION_DIRECTIVE_PATTERN.search(value):
        raise ProspectiveLedgerError(f"{path} contains execution-directive language")


def build_prospective_issuance(
    next_day_result: Mapping[str, Any],
    *,
    issued_at: datetime | str,
    source_snapshot_id: str,
    source_snapshot_sha256: str,
    source_retrieved_at: datetime | str,
    last_completed_session: date | str,
    latest_bar_date: date | str,
) -> dict[str, Any]:
    """Build one JSON-safe issuance from information available before target open."""
    source = _require_mapping(next_day_result, field="next_day_result")
    if source.get("schema_version") != NEXT_DAY_SCHEMA_VERSION:
        raise ProspectiveLedgerError("next-day schema version does not match the frozen input")
    policy = _require_mapping(source.get("policy"), field="next_day_result.policy")
    if dict(policy) != FROZEN_NEXT_DAY_POLICY:
        raise ProspectiveLedgerError("next-day policy differs from the frozen v1 policy")
    policy_sha256 = _sha256(_canonical_json_bytes(policy))
    if policy_sha256 != FROZEN_NEXT_DAY_POLICY_SHA256:
        raise ProspectiveLedgerError("next-day policy hash differs from the frozen v1 policy")

    as_of_text = _require_nonempty_string(source.get("as_of_date"), field="as_of_date")
    as_of_date = _parse_date(as_of_text, field="as_of_date")
    target_input = _require_mapping(source.get("target_session"), field="target_session")
    source_session, target_session = _resolve_calendar_binding(
        as_of_date=as_of_date,
        target=target_input,
    )
    completed = (
        last_completed_session
        if isinstance(last_completed_session, str)
        else last_completed_session.isoformat()
    )
    latest = latest_bar_date if isinstance(latest_bar_date, str) else latest_bar_date.isoformat()
    if _parse_date(completed, field="last_completed_session") != as_of_date:
        raise ProspectiveLedgerError("last completed XNYS session must equal the as-of cutoff")
    if _parse_date(latest, field="latest_bar_date") != as_of_date:
        raise ProspectiveLedgerError(
            "latest bar date must equal the as-of cutoff; lag must be zero"
        )

    issued = _parse_utc(issued_at, field="issued_at")
    retrieved = _parse_utc(source_retrieved_at, field="source_retrieved_at")
    policy_frozen_at = _parse_utc(
        NEXT_DAY_POLICY_FROZEN_AT_UTC, field="NEXT_DAY_POLICY_FROZEN_AT_UTC"
    )
    if issued < policy_frozen_at:
        raise ProspectiveLedgerError("issuance cannot precede the frozen policy timestamp")
    if retrieved < source_session.close_time:
        raise ProspectiveLedgerError("source retrieval precedes the official as-of close")
    if retrieved > issued:
        raise ProspectiveLedgerError("source retrieval cannot follow issuance")
    if issued >= target_session.open_time:
        raise ProspectiveLedgerError("issuance must occur strictly before the target open")

    information_cutoff = _require_nonempty_string(
        source.get("information_cutoff"), field="information_cutoff"
    )
    expected_cutoff = f"Official close of XNYS session {as_of_text}"
    if information_cutoff != expected_cutoff:
        raise ProspectiveLedgerError("information cutoff conflicts with the as-of session")
    hypotheses, abstentions = _partition_live_hypotheses(
        source.get("live_hypotheses"),
        target_is_early_close=target_session.is_early_close,
    )
    headline = _headline(source.get("headline"))
    working = [item for item in hypotheses if item["status"] == "WORKING_HYPOTHESIS"]
    if target_session.is_early_close and headline["status"] != "NO_CLEAR_SETUP":
        raise ProspectiveLedgerError("an early-close target must retain an abstaining headline")
    if working:
        if headline["status"] != "WORKING_HYPOTHESIS":
            raise ProspectiveLedgerError("headline must identify one promoted hypothesis")
        expected_headline = sorted(
            working,
            key=lambda item: (-abs(int(item["signal_votes"])), str(item["symbol"])),
        )[0]
        if headline["target_symbol"] != expected_headline["symbol"]:
            raise ProspectiveLedgerError("headline target is not the deterministic promoted row")
        if headline["scenario"] != expected_headline["scenario"]:
            raise ProspectiveLedgerError("headline scenario does not match the promoted hypothesis")
    elif headline["status"] != "NO_CLEAR_SETUP" or headline["scenario"] != "MIXED_OR_FLAT":
        raise ProspectiveLedgerError("headline must abstain when no hypothesis is promoted")
    for item in hypotheses:
        item["evaluation_role"] = (
            "HEADLINE_PRIMARY"
            if headline["status"] == "WORKING_HYPOTHESIS"
            and item["symbol"] == headline["target_symbol"]
            else "SUPPORTING_UNSCORED"
        )
    for item in abstentions:
        item["evaluation_role"] = "SUPPORTING_UNSCORED"

    target_warning = target_input.get("comparability_warning")
    record: dict[str, Any] = {
        "schema_version": PROSPECTIVE_ISSUANCE_SCHEMA_VERSION,
        "ledger_version": PROSPECTIVE_LEDGER_VERSION,
        "issuance_id": f"mrie-next-session-{target_session.session_date.isoformat()}",
        "issued_at_utc": issued.isoformat().replace("+00:00", "Z"),
        "resolution_status": "PENDING",
        "aggregate_validation_status": "NO_AGGREGATE_CLAIM_BEFORE_DECLARED_CHECKPOINT",
        "policy_binding": {
            "version": NEXT_DAY_POLICY_VERSION,
            "frozen_at_utc": NEXT_DAY_POLICY_FROZEN_AT_UTC,
            "canonical_sha256": policy_sha256,
            "input_schema_version": NEXT_DAY_SCHEMA_VERSION,
        },
        "artifact_binding": {
            "issuance_schema_sha256": PROSPECTIVE_SCHEMA_SHA256,
            "study_protocol_sha256": PROSPECTIVE_STUDY_PROTOCOL_SHA256,
            "issuer_module_sha256": _module_sha256("prospective.py"),
            "signal_module_sha256": _module_sha256("next_day.py"),
            "config_module_sha256": _module_sha256("config.py"),
            "input_snapshot_sha256": _sha256(_canonical_json_bytes(source)),
        },
        "source_binding": {
            "snapshot_id": _require_nonempty_string(source_snapshot_id, field="source_snapshot_id"),
            "snapshot_sha256": _require_sha256(
                source_snapshot_sha256, field="source_snapshot_sha256"
            ),
            "retrieved_at_utc": retrieved.isoformat().replace("+00:00", "Z"),
            "last_completed_session": as_of_text,
            "latest_bar_date": as_of_text,
            "completed_session_lag": 0,
        },
        "information_cutoff": {
            "as_of_session": as_of_text,
            "official_close_utc": source_session.close_time.isoformat(),
            "description": information_cutoff,
        },
        "target_session": {
            "calendar_name": XNYS_CALENDAR_NAME,
            "calendar_package": XNYS_CALENDAR_PACKAGE,
            "calendar_package_version": XNYS_CALENDAR_PACKAGE_VERSION,
            "calendar_version": XNYS_CALENDAR_VERSION_ID,
            "session_date": target_session.session_date.isoformat(),
            "open_utc": target_session.open_time.isoformat(),
            "close_utc": target_session.close_time.isoformat(),
            "is_early_close": target_session.is_early_close,
            "review_bucket": "EARLY_CLOSE" if target_session.is_early_close else "REGULAR_CLOSE",
            "comparability_warning": target_warning,
        },
        "study_protocol": dict(_STUDY_PROTOCOL),
        "headline": headline,
        "hypotheses": hypotheses,
        "abstentions": abstentions,
    }
    validate_prospective_issuance(record)
    return record


def validate_prospective_issuance(record: Mapping[str, Any]) -> None:
    """Fail closed unless a record matches the exact frozen issuance contract."""
    document = _require_mapping(record, field="issuance")
    if frozenset(document) != _REQUIRED_TOP_LEVEL_FIELDS:
        raise ProspectiveLedgerError("issuance top-level fields do not match the schema")
    _canonical_json_bytes(document)
    _walk(document)
    if document["schema_version"] != PROSPECTIVE_ISSUANCE_SCHEMA_VERSION:
        raise ProspectiveLedgerError("issuance schema version is invalid")
    if document["ledger_version"] != PROSPECTIVE_LEDGER_VERSION:
        raise ProspectiveLedgerError("ledger version is invalid")
    if document["resolution_status"] != "PENDING":
        raise ProspectiveLedgerError("issuance resolution status must remain PENDING")
    if document["aggregate_validation_status"] != ("NO_AGGREGATE_CLAIM_BEFORE_DECLARED_CHECKPOINT"):
        raise ProspectiveLedgerError("issuance makes an unsupported aggregate claim")

    policy = _require_mapping(document["policy_binding"], field="policy_binding")
    if policy.get("version") != NEXT_DAY_POLICY_VERSION:
        raise ProspectiveLedgerError("policy version drift is prohibited")
    if policy.get("frozen_at_utc") != NEXT_DAY_POLICY_FROZEN_AT_UTC:
        raise ProspectiveLedgerError("policy freeze timestamp drift is prohibited")
    if policy.get("canonical_sha256") != FROZEN_NEXT_DAY_POLICY_SHA256:
        raise ProspectiveLedgerError("policy hash drift is prohibited")
    if policy.get("input_schema_version") != NEXT_DAY_SCHEMA_VERSION:
        raise ProspectiveLedgerError("input schema drift is prohibited")

    artifact = _require_mapping(document["artifact_binding"], field="artifact_binding")
    if artifact.get("issuance_schema_sha256") != PROSPECTIVE_SCHEMA_SHA256:
        raise ProspectiveLedgerError("issuance schema hash drift is prohibited")
    if artifact.get("study_protocol_sha256") != PROSPECTIVE_STUDY_PROTOCOL_SHA256:
        raise ProspectiveLedgerError("study protocol hash drift is prohibited")
    issuer_module_sha256 = _require_sha256(
        artifact.get("issuer_module_sha256"),
        field="issuer_module_sha256",
    )
    if issuer_module_sha256 not in ACCEPTED_ISSUER_MODULE_SHA256S:
        raise ProspectiveLedgerError("issuer module hash does not match the running code")
    if artifact.get("signal_module_sha256") != _module_sha256("next_day.py"):
        raise ProspectiveLedgerError("signal module hash does not match the running code")
    if artifact.get("config_module_sha256") != _module_sha256("config.py"):
        raise ProspectiveLedgerError("config module hash does not match the running code")
    _require_sha256(artifact.get("input_snapshot_sha256"), field="input_snapshot_sha256")

    source = _require_mapping(document["source_binding"], field="source_binding")
    _require_nonempty_string(source.get("snapshot_id"), field="source_binding.snapshot_id")
    _require_sha256(source.get("snapshot_sha256"), field="source_binding.snapshot_sha256")
    completed_session_lag = source.get("completed_session_lag")
    if type(completed_session_lag) is not int or completed_session_lag != 0:
        raise ProspectiveLedgerError("prospective issuance requires zero completed-session lag")
    as_of = _parse_date(source.get("last_completed_session"), field="last_completed_session")
    if _parse_date(source.get("latest_bar_date"), field="latest_bar_date") != as_of:
        raise ProspectiveLedgerError("latest bar date must equal the last completed session")

    cutoff = _require_mapping(document["information_cutoff"], field="information_cutoff")
    if _parse_date(cutoff.get("as_of_session"), field="as_of_session") != as_of:
        raise ProspectiveLedgerError("source and cutoff as-of sessions differ")
    sessions = xnys_sessions(as_of, as_of)
    if len(sessions) != 1 or cutoff.get("official_close_utc") != sessions[0].close_time.isoformat():
        raise ProspectiveLedgerError("official cutoff does not match exact XNYS close")

    target = _require_mapping(document["target_session"], field="target_session")
    calendar_input = {
        "session_date": target.get("session_date"),
        "open_utc": target.get("open_utc"),
        "close_utc": target.get("close_utc"),
        "is_early_close": target.get("is_early_close"),
        "calendar_version": target.get("calendar_version"),
        "comparability_warning": target.get("comparability_warning"),
    }
    _source_session, target_session = _resolve_calendar_binding(
        as_of_date=as_of,
        target=calendar_input,
    )
    if (
        target.get("calendar_name") != XNYS_CALENDAR_NAME
        or target.get("calendar_package") != XNYS_CALENDAR_PACKAGE
        or target.get("calendar_package_version") != XNYS_CALENDAR_PACKAGE_VERSION
    ):
        raise ProspectiveLedgerError("target calendar package identity is invalid")
    expected_bucket = "EARLY_CLOSE" if target_session.is_early_close else "REGULAR_CLOSE"
    if target.get("review_bucket") != expected_bucket:
        raise ProspectiveLedgerError("target review bucket conflicts with early-close state")

    issued = _parse_utc(document["issued_at_utc"], field="issued_at_utc")
    retrieved = _parse_utc(source.get("retrieved_at_utc"), field="retrieved_at_utc")
    if issued < _parse_utc(NEXT_DAY_POLICY_FROZEN_AT_UTC, field="NEXT_DAY_POLICY_FROZEN_AT_UTC"):
        raise ProspectiveLedgerError("issuance cannot precede the frozen policy timestamp")
    if retrieved < sessions[0].close_time or retrieved > issued:
        raise ProspectiveLedgerError("source retrieval time is inconsistent with issuance")
    if issued >= target_session.open_time:
        raise ProspectiveLedgerError("issuance must occur strictly before the target open")

    protocol = _require_mapping(document["study_protocol"], field="study_protocol")
    if dict(protocol) != _STUDY_PROTOCOL:
        raise ProspectiveLedgerError("study protocol drift is prohibited")

    hypotheses = document["hypotheses"]
    abstentions = document["abstentions"]
    if not isinstance(hypotheses, list) or not isinstance(abstentions, list):
        raise ProspectiveLedgerError("hypotheses and abstentions must be lists")
    for item in hypotheses:
        candidate = _require_mapping(item, field="hypothesis")
        symbol = _require_nonempty_string(candidate.get("symbol"), field="hypothesis.symbol")
        if symbol not in SECTORS or candidate.get("sector") != SECTOR_NAMES[symbol]:
            raise ProspectiveLedgerError("hypothesis sector identity is invalid")
        _confidence(candidate.get("confidence"))
        status = candidate.get("status")
        if status not in {
            "WORKING_HYPOTHESIS",
            "EXPLORATORY_LEAN",
            "EXPLORATORY_EARLY_CLOSE",
        }:
            raise ProspectiveLedgerError("hypothesis status is invalid")
        if candidate.get("scenario") not in {"BULLISH", "BEARISH"}:
            raise ProspectiveLedgerError("hypothesis scenario must be directional")
        if target_session.is_early_close and status != "EXPLORATORY_EARLY_CLOSE":
            raise ProspectiveLedgerError("early-close hypotheses must remain exploratory")
        if not target_session.is_early_close and status == "EXPLORATORY_EARLY_CLOSE":
            raise ProspectiveLedgerError("early-close hypothesis status requires an early close")
        evidence = _evidence_list(candidate.get("evidence"), field=f"{symbol}.evidence")
        votes = candidate.get("signal_votes")
        threshold = candidate.get("signal_vote_threshold")
        if type(votes) is not int or type(threshold) is not int:
            raise ProspectiveLedgerError("hypothesis votes and threshold must be integers")
        if threshold != FROZEN_NEXT_DAY_POLICY["directional_vote_threshold"]:
            raise ProspectiveLedgerError("hypothesis threshold differs from frozen policy")
        if sum(cast(int, entry["vote"]) for entry in evidence) != votes:
            raise ProspectiveLedgerError("hypothesis evidence does not sum to signal votes")
        expected_scenario = (
            "BULLISH"
            if votes >= threshold
            else "BEARISH"
            if votes <= -threshold
            else "MIXED_OR_FLAT"
        )
        if candidate.get("scenario") != expected_scenario:
            raise ProspectiveLedgerError("hypothesis scenario conflicts with signal votes")
        for field in ("reference_adjusted_close", "reference_relative_ratio_vs_spy"):
            number = candidate.get(field)
            if not _is_finite_positive(number):
                raise ProspectiveLedgerError("hypothesis references must be finite and positive")
    for item in abstentions:
        abstention = _require_mapping(item, field="abstention")
        symbol = _require_nonempty_string(abstention.get("symbol"), field="abstention.symbol")
        if symbol not in SECTORS or abstention.get("sector") != SECTOR_NAMES[symbol]:
            raise ProspectiveLedgerError("abstention sector identity is invalid")
        _confidence(abstention.get("confidence"))
        if (
            abstention.get("status") != "NO_CLEAR_SETUP"
            or abstention.get("scenario") != "MIXED_OR_FLAT"
        ):
            raise ProspectiveLedgerError("abstention status and scenario are inconsistent")
        evidence = _evidence_list(abstention.get("evidence"), field=f"{symbol}.evidence")
        if evidence:
            votes = abstention.get("signal_votes")
            threshold = abstention.get("signal_vote_threshold")
            if type(votes) is not int or type(threshold) is not int:
                raise ProspectiveLedgerError("abstention votes and threshold must be integers")
            if threshold != FROZEN_NEXT_DAY_POLICY["directional_vote_threshold"]:
                raise ProspectiveLedgerError("abstention threshold differs from frozen policy")
            if sum(cast(int, entry["vote"]) for entry in evidence) != votes:
                raise ProspectiveLedgerError("abstention evidence does not sum to signal votes")
            if -threshold >= votes or votes >= threshold:
                raise ProspectiveLedgerError("abstention votes must remain non-directional")
            for field in ("reference_adjusted_close", "reference_relative_ratio_vs_spy"):
                number = abstention.get(field)
                if not _is_finite_positive(number):
                    raise ProspectiveLedgerError(
                        "abstention references must be finite and positive"
                    )
        elif any(
            field in abstention
            for field in (
                "signal_votes",
                "signal_vote_threshold",
                "reference_adjusted_close",
                "reference_relative_ratio_vs_spy",
            )
        ):
            raise ProspectiveLedgerError("incomplete abstention evidence cannot carry signals")
    symbols = [item.get("symbol") for item in hypotheses + abstentions if isinstance(item, Mapping)]
    if len(symbols) != len(SECTORS) or set(symbols) != set(SECTORS):
        raise ProspectiveLedgerError("issuance must retain one decision for every sector")
    headline = _headline(document["headline"])
    working = [item for item in hypotheses if item.get("status") == "WORKING_HYPOTHESIS"]
    if target_session.is_early_close and headline["status"] != "NO_CLEAR_SETUP":
        raise ProspectiveLedgerError("an early-close target must retain an abstaining headline")
    if working:
        expected_headline = sorted(
            working,
            key=lambda item: (-abs(int(item["signal_votes"])), str(item["symbol"])),
        )[0]
        if (
            headline["status"] != "WORKING_HYPOTHESIS"
            or headline["target_symbol"] != expected_headline.get("symbol")
            or headline["scenario"] != expected_headline.get("scenario")
        ):
            raise ProspectiveLedgerError("headline does not match the promoted hypothesis")
    elif headline["status"] != "NO_CLEAR_SETUP" or headline["scenario"] != "MIXED_OR_FLAT":
        raise ProspectiveLedgerError("headline must abstain when no hypothesis is promoted")
    for item in hypotheses:
        expected_role = (
            "HEADLINE_PRIMARY"
            if headline["status"] == "WORKING_HYPOTHESIS"
            and item.get("symbol") == headline["target_symbol"]
            else "SUPPORTING_UNSCORED"
        )
        if item.get("evaluation_role") != expected_role:
            raise ProspectiveLedgerError("hypothesis evaluation role is inconsistent")
    if any(item.get("evaluation_role") != "SUPPORTING_UNSCORED" for item in abstentions):
        raise ProspectiveLedgerError("abstention evaluation role is inconsistent")
    target_date = _parse_date(target.get("session_date"), field="target_session.session_date")
    if document["issuance_id"] != f"mrie-next-session-{target_date.isoformat()}":
        raise ProspectiveLedgerError("issuance identity does not match the target session")


def canonical_prospective_issuance_bytes(record: Mapping[str, Any]) -> bytes:
    """Return deterministic canonical bytes after strict issuance validation."""
    validate_prospective_issuance(record)
    return _canonical_json_bytes(record)


def prospective_issuance_path(root: Path, record: Mapping[str, Any]) -> Path:
    """Return the sole target-keyed append-only path for one issuance."""
    validate_prospective_issuance(record)
    target = _require_mapping(record["target_session"], field="target_session")
    target_date = _parse_date(target.get("session_date"), field="target_session.session_date")
    return root / PROSPECTIVE_ISSUANCE_DIRECTORY / f"{target_date.isoformat()}.json"


def publish_prospective_issuance(root: Path, record: Mapping[str, Any]) -> Path:
    """Create one issuance atomically; an existing target path is never replaced."""
    payload = canonical_prospective_issuance_bytes(record)
    directory = root / PROSPECTIVE_ISSUANCE_DIRECTORY
    ensure_governed_directory(directory, root)
    path = prospective_issuance_path(root, record)
    return safe_write_new_bytes(path, payload, root)
