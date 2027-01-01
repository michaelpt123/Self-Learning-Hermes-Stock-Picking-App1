"""Append-only resolution artifacts for the frozen MRIE prospective ledger.

The issuance remains immutable.  This module binds that issuance to the first
eligible post-close, zero-lag source snapshot presented to the resolver and
publishes a separate create-once result.  It performs no source retrieval and
does not aggregate, tune, or promote the frozen policy.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from collections.abc import Mapping
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any, Final, cast

import pandas as pd  # type: ignore[import-untyped]

from mrie.mvp.config import BENCHMARK, SECTORS
from mrie.mvp.prospective import (
    PROSPECTIVE_LEDGER_VERSION,
    PROSPECTIVE_STUDY_PROTOCOL_SHA256,
    canonical_prospective_issuance_bytes,
    validate_prospective_issuance,
)
from mrie.paths import ensure_governed_directory, safe_write_new_bytes

PROSPECTIVE_RESOLUTION_SCHEMA_VERSION: Final = "mrie.prospective_resolution.v1"
PROSPECTIVE_RESOLUTION_DIRECTORY: Final = Path("data/mvp/prospective/resolutions")

_SHA256_PATTERN: Final = re.compile(r"^[0-9A-F]{64}$")
_SOURCE_VINTAGE_STATUS: Final = "FIRST_ELIGIBLE_POST_CLOSE_ZERO_LAG_CREATE_ONCE_BINDING"
_DIRECTIONAL_EVALUATION_FIELDS: Final = frozenset(
    {
        "evaluation_role",
        "accuracy_eligible",
        "issued_scenario",
        "reference_adjusted_close",
        "reference_relative_ratio_vs_spy",
        "derived_reference_spy_adjusted_close",
        "target_adjusted_close",
        "target_spy_adjusted_close",
        "absolute_return_pct",
        "relative_return_pct",
        "directional_epsilon_pct",
        "observed_scenario",
        "success",
        "return_unit",
        "calculation_basis",
    }
)
_ABSTENTION_EVALUATION_FIELDS: Final = frozenset(
    {
        "evaluation_role",
        "accuracy_eligible",
        "issued_scenario",
        "observed_scenario",
        "success",
        "calculation_basis",
    }
)
_REQUIRED_TOP_LEVEL_FIELDS: Final = frozenset(
    {
        "schema_version",
        "ledger_version",
        "resolution_id",
        "resolved_at_utc",
        "resolution_status",
        "issuance_binding",
        "source_binding",
        "target_session",
        "headline",
        "evaluation",
    }
)
_SCHEMA_CONTRACT: Final = {
    "schema_version": PROSPECTIVE_RESOLUTION_SCHEMA_VERSION,
    "required_top_level_fields": sorted(_REQUIRED_TOP_LEVEL_FIELDS),
    "publication": "CREATE_ONCE_APPEND_ONLY",
    "issuance_mutation": "PROHIBITED",
    "source_vintage": _SOURCE_VINTAGE_STATUS,
    "accuracy_unit": "ONE_PREISSUED_DIRECTIONAL_HEADLINE_ONLY",
    "abstentions": "RESOLVED_BUT_EXCLUDED_FROM_ACCURACY",
}


class ProspectiveResolutionError(ValueError):
    """Raised when a resolution violates the frozen prospective contract."""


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
        raise ProspectiveResolutionError("resolution content must be finite JSON data") from exc
    return (rendered + "\n").encode("utf-8")


def _sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest().upper()


PROSPECTIVE_RESOLUTION_SCHEMA_SHA256: Final = _sha256(_canonical_json_bytes(_SCHEMA_CONTRACT))


def _require_exact_fields(
    value: Mapping[str, Any], expected: frozenset[str], *, field: str
) -> None:
    actual = frozenset(value)
    if actual != expected:
        missing = sorted(expected.difference(actual))
        extra = sorted(actual.difference(expected))
        detail = []
        if missing:
            detail.append(f"missing {', '.join(missing)}")
        if extra:
            detail.append(f"unexpected {', '.join(extra)}")
        raise ProspectiveResolutionError(f"{field} fields are invalid: {'; '.join(detail)}")


def _require_mapping(value: object, *, field: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ProspectiveResolutionError(f"{field} must be an object")
    if any(type(key) is not str for key in value):
        raise ProspectiveResolutionError(f"{field} keys must be strings")
    return cast(Mapping[str, Any], value)


def _require_nonempty_string(value: object, *, field: str) -> str:
    if type(value) is not str or not value.strip():
        raise ProspectiveResolutionError(f"{field} must be a non-empty string")
    return value


def _require_sha256(value: object, *, field: str) -> str:
    text = _require_nonempty_string(value, field=field)
    if not _SHA256_PATTERN.fullmatch(text):
        raise ProspectiveResolutionError(f"{field} must be an uppercase SHA-256")
    return text


def _parse_date(value: object, *, field: str) -> date:
    text = _require_nonempty_string(value, field=field)
    try:
        parsed = date.fromisoformat(text)
    except ValueError as exc:
        raise ProspectiveResolutionError(f"{field} must be an ISO date") from exc
    if parsed.isoformat() != text:
        raise ProspectiveResolutionError(f"{field} must use canonical ISO date form")
    return parsed


def _parse_utc(value: object, *, field: str) -> datetime:
    text = _require_nonempty_string(value, field=field)
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ProspectiveResolutionError(f"{field} must be an ISO timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ProspectiveResolutionError(f"{field} must be timezone-aware")
    return parsed.astimezone(UTC)


def _utc_text(value: datetime | str, *, field: str) -> str:
    parsed = _parse_utc(value.isoformat() if isinstance(value, datetime) else value, field=field)
    return parsed.isoformat().replace("+00:00", "Z")


def _finite_positive(value: object, *, field: str) -> float:
    if type(value) not in (int, float) or not math.isfinite(float(cast(int | float, value))):
        raise ProspectiveResolutionError(f"{field} must be a finite number")
    number = float(cast(int | float, value))
    if number <= 0.0:
        raise ProspectiveResolutionError(f"{field} must be positive")
    return number


def _finite_number(value: object, *, field: str) -> float:
    if type(value) not in (int, float) or not math.isfinite(float(cast(int | float, value))):
        raise ProspectiveResolutionError(f"{field} must be a finite number")
    return float(cast(int | float, value))


def _round_return(value: float) -> float:
    return round(value, 10)


def _observed_scenario(
    absolute_return_pct: float,
    relative_return_pct: float,
    *,
    epsilon_pct: float,
) -> str:
    if absolute_return_pct > epsilon_pct and relative_return_pct > epsilon_pct:
        return "BULLISH"
    if absolute_return_pct < -epsilon_pct and relative_return_pct < -epsilon_pct:
        return "BEARISH"
    return "MIXED_OR_FLAT"


def _target_closes(
    market_frame: pd.DataFrame,
    *,
    target_date: date,
) -> dict[str, float]:
    if not isinstance(market_frame, pd.DataFrame):
        raise TypeError("market_frame must be a pandas DataFrame")
    required_columns = {"date", "symbol", "adjusted_close"}
    missing_columns = sorted(required_columns.difference(market_frame.columns))
    if missing_columns:
        raise ProspectiveResolutionError(
            f"market_frame is missing required columns: {', '.join(missing_columns)}"
        )
    if market_frame.empty:
        raise ProspectiveResolutionError("market_frame is empty")

    data = market_frame.loc[:, ["date", "symbol", "adjusted_close"]].copy()
    try:
        parsed_dates = pd.to_datetime(data["date"], errors="raise", utc=True)
    except (TypeError, ValueError):
        raise ProspectiveResolutionError("market_frame dates must be valid") from None
    data["date"] = parsed_dates.dt.tz_localize(None).dt.normalize()
    if data["date"].max().date() != target_date:
        raise ProspectiveResolutionError(
            "market_frame latest date must equal the target session for zero-lag resolution"
        )
    if data["symbol"].isna().any():
        raise ProspectiveResolutionError("market_frame symbols must be non-empty")
    data["symbol"] = data["symbol"].astype(str).str.strip().str.upper()
    if (data["symbol"] == "").any():
        raise ProspectiveResolutionError("market_frame symbols must be non-empty")
    try:
        data["adjusted_close"] = pd.to_numeric(data["adjusted_close"], errors="raise").astype(float)
    except (TypeError, ValueError):
        raise ProspectiveResolutionError("adjusted_close must be numeric") from None
    values = data["adjusted_close"].to_numpy(dtype=float)
    if not all(math.isfinite(float(value)) and float(value) > 0.0 for value in values):
        raise ProspectiveResolutionError("adjusted_close must be finite and positive")
    if data.duplicated(["date", "symbol"]).any():
        raise ProspectiveResolutionError("market_frame contains duplicate date/symbol rows")

    target = data.loc[data["date"].dt.date == target_date]
    required_symbols = {*SECTORS, BENCHMARK}
    present = set(target["symbol"])
    missing_symbols = sorted(required_symbols.difference(present))
    if missing_symbols:
        raise ProspectiveResolutionError(
            "target session is missing required resolution symbols: " + ", ".join(missing_symbols)
        )
    return {
        symbol: float(target.loc[target["symbol"] == symbol, "adjusted_close"].iloc[0])
        for symbol in required_symbols
    }


def _issuance_parts(
    issuance: Mapping[str, Any],
) -> tuple[Mapping[str, Any], Mapping[str, Any], Mapping[str, Any], Mapping[str, Any]]:
    try:
        validate_prospective_issuance(issuance)
    except ValueError as exc:
        raise ProspectiveResolutionError("issuance does not satisfy the frozen contract") from exc
    target = _require_mapping(issuance.get("target_session"), field="issuance.target_session")
    headline = _require_mapping(issuance.get("headline"), field="issuance.headline")
    policy = _require_mapping(issuance.get("policy_binding"), field="issuance.policy_binding")
    artifact = _require_mapping(issuance.get("artifact_binding"), field="issuance.artifact_binding")
    return target, headline, policy, artifact


def _headline_hypothesis(
    issuance: Mapping[str, Any],
    headline: Mapping[str, Any],
) -> Mapping[str, Any] | None:
    if headline.get("status") == "NO_CLEAR_SETUP":
        return None
    hypotheses = issuance.get("hypotheses")
    if not isinstance(hypotheses, list):
        raise ProspectiveResolutionError("issuance hypotheses must be a list")
    matches = [
        _require_mapping(item, field="issuance.hypothesis")
        for item in hypotheses
        if isinstance(item, Mapping)
        and item.get("evaluation_role") == "HEADLINE_PRIMARY"
        and item.get("symbol") == headline.get("target_symbol")
    ]
    if len(matches) != 1:
        raise ProspectiveResolutionError("issuance must contain exactly one headline hypothesis")
    return matches[0]


def build_prospective_resolution(
    issuance: Mapping[str, Any],
    market_frame: pd.DataFrame,
    *,
    resolved_at: datetime | str,
    source_snapshot_id: str,
    source_snapshot_sha256: str,
    source_retrieved_at: datetime | str,
    last_completed_session: date | str,
    latest_bar_date: date | str,
) -> dict[str, Any]:
    """Build one immutable resolution from the first eligible source snapshot.

    The caller supplies an already validated source frame.  Eligibility is
    rechecked here: the snapshot must be retrieved at or after the target close,
    its latest and last-completed sessions must both equal the target, and the
    complete sector-plus-SPY target cross-section must be present.
    """

    target, headline, policy, artifact = _issuance_parts(issuance)
    target_date = _parse_date(target.get("session_date"), field="target_session.session_date")
    target_close = _parse_utc(target.get("close_utc"), field="target_session.close_utc")
    resolved = _parse_utc(
        resolved_at.isoformat() if isinstance(resolved_at, datetime) else resolved_at,
        field="resolved_at",
    )
    retrieved = _parse_utc(
        source_retrieved_at.isoformat()
        if isinstance(source_retrieved_at, datetime)
        else source_retrieved_at,
        field="source_retrieved_at",
    )
    completed_text = (
        last_completed_session.isoformat()
        if isinstance(last_completed_session, date)
        else last_completed_session
    )
    latest_text = (
        latest_bar_date.isoformat() if isinstance(latest_bar_date, date) else latest_bar_date
    )
    if _parse_date(completed_text, field="last_completed_session") != target_date:
        raise ProspectiveResolutionError("last completed session must equal the target session")
    if _parse_date(latest_text, field="latest_bar_date") != target_date:
        raise ProspectiveResolutionError("latest bar date must equal the target session")
    if retrieved < target_close:
        raise ProspectiveResolutionError("resolution source retrieval precedes the target close")
    if resolved < retrieved:
        raise ProspectiveResolutionError("resolution time cannot precede source retrieval")

    closes = _target_closes(market_frame, target_date=target_date)
    issuance_bytes = canonical_prospective_issuance_bytes(issuance)
    headline_status = _require_nonempty_string(headline.get("status"), field="headline.status")
    issued_scenario = _require_nonempty_string(headline.get("scenario"), field="headline.scenario")
    hypothesis = _headline_hypothesis(issuance, headline)

    if headline_status == "NO_CLEAR_SETUP":
        evaluation: dict[str, Any] = {
            "evaluation_role": "HEADLINE_ABSTENTION",
            "accuracy_eligible": False,
            "issued_scenario": issued_scenario,
            "observed_scenario": None,
            "success": None,
            "calculation_basis": "RESOLVED_ABSTENTION_NOT_SCORED",
        }
    else:
        if hypothesis is None:
            raise ProspectiveResolutionError("directional headline is missing its hypothesis")
        symbol = _require_nonempty_string(
            headline.get("target_symbol"), field="headline.target_symbol"
        )
        reference_close = _finite_positive(
            hypothesis.get("reference_adjusted_close"), field="reference_adjusted_close"
        )
        reference_ratio = _finite_positive(
            hypothesis.get("reference_relative_ratio_vs_spy"),
            field="reference_relative_ratio_vs_spy",
        )
        target_sector_close = closes[symbol]
        target_spy_close = closes[BENCHMARK]
        absolute_raw = 100.0 * (target_sector_close / reference_close - 1.0)
        relative_raw = 100.0 * ((target_sector_close / target_spy_close) / reference_ratio - 1.0)
        protocol = _require_mapping(issuance.get("study_protocol"), field="study_protocol")
        scoring = _require_mapping(protocol.get("primary_scoring"), field="primary_scoring")
        epsilon = _finite_number(scoring.get("epsilon_pct"), field="epsilon_pct")
        if epsilon < 0.0:
            raise ProspectiveResolutionError("epsilon_pct must be non-negative")
        observed = _observed_scenario(
            absolute_raw,
            relative_raw,
            epsilon_pct=epsilon,
        )
        evaluation = {
            "evaluation_role": "HEADLINE_PRIMARY",
            "accuracy_eligible": True,
            "issued_scenario": issued_scenario,
            "reference_adjusted_close": reference_close,
            "reference_relative_ratio_vs_spy": reference_ratio,
            "derived_reference_spy_adjusted_close": round(reference_close / reference_ratio, 10),
            "target_adjusted_close": target_sector_close,
            "target_spy_adjusted_close": target_spy_close,
            "absolute_return_pct": _round_return(absolute_raw),
            "relative_return_pct": _round_return(relative_raw),
            "directional_epsilon_pct": epsilon,
            "observed_scenario": observed,
            "success": observed == issued_scenario,
            "return_unit": "percent",
            "calculation_basis": "ISSUANCE_FROZEN_REFERENCE_TO_TARGET_ADJUSTED_CLOSE",
        }

    issuance_id = _require_nonempty_string(issuance.get("issuance_id"), field="issuance_id")
    record: dict[str, Any] = {
        "schema_version": PROSPECTIVE_RESOLUTION_SCHEMA_VERSION,
        "ledger_version": PROSPECTIVE_LEDGER_VERSION,
        "resolution_id": f"{issuance_id}.resolution",
        "resolved_at_utc": resolved.isoformat().replace("+00:00", "Z"),
        "resolution_status": "RESOLVED",
        "issuance_binding": {
            "issuance_id": issuance_id,
            "canonical_byte_count": len(issuance_bytes),
            "canonical_sha256": _sha256(issuance_bytes),
            "policy_version": policy.get("version"),
            "policy_sha256": policy.get("canonical_sha256"),
            "study_protocol_sha256": artifact.get("study_protocol_sha256"),
            "resolution_schema_sha256": PROSPECTIVE_RESOLUTION_SCHEMA_SHA256,
        },
        "source_binding": {
            "snapshot_id": _require_nonempty_string(source_snapshot_id, field="source_snapshot_id"),
            "snapshot_sha256": _require_sha256(
                source_snapshot_sha256, field="source_snapshot_sha256"
            ),
            "retrieved_at_utc": retrieved.isoformat().replace("+00:00", "Z"),
            "last_completed_session": target_date.isoformat(),
            "latest_bar_date": target_date.isoformat(),
            "completed_session_lag": 0,
            "vintage_status": _SOURCE_VINTAGE_STATUS,
        },
        "target_session": {
            "session_date": target_date.isoformat(),
            "close_utc": target_close.isoformat().replace("+00:00", "Z"),
            "is_early_close": target.get("is_early_close"),
        },
        "headline": {
            "status": headline_status,
            "scenario": issued_scenario,
            "target_symbol": headline.get("target_symbol"),
            "target_sector": headline.get("target_sector"),
        },
        "evaluation": evaluation,
    }
    validate_prospective_resolution(record, issuance)
    return record


def validate_prospective_resolution(
    record: Mapping[str, Any],
    issuance: Mapping[str, Any],
) -> None:
    """Fail closed unless ``record`` exactly resolves ``issuance``."""

    document = _require_mapping(record, field="resolution")
    _require_exact_fields(document, _REQUIRED_TOP_LEVEL_FIELDS, field="resolution")
    _canonical_json_bytes(document)
    target, issued_headline, policy, artifact = _issuance_parts(issuance)
    issuance_bytes = canonical_prospective_issuance_bytes(issuance)
    issuance_id = _require_nonempty_string(issuance.get("issuance_id"), field="issuance_id")
    if document.get("schema_version") != PROSPECTIVE_RESOLUTION_SCHEMA_VERSION:
        raise ProspectiveResolutionError("resolution schema version is invalid")
    if document.get("ledger_version") != PROSPECTIVE_LEDGER_VERSION:
        raise ProspectiveResolutionError("resolution ledger version is invalid")
    if document.get("resolution_id") != f"{issuance_id}.resolution":
        raise ProspectiveResolutionError("resolution identity does not match the issuance")
    if document.get("resolution_status") != "RESOLVED":
        raise ProspectiveResolutionError("resolution status must be RESOLVED")

    binding = _require_mapping(document.get("issuance_binding"), field="issuance_binding")
    _require_exact_fields(
        binding,
        frozenset(
            {
                "issuance_id",
                "canonical_byte_count",
                "canonical_sha256",
                "policy_version",
                "policy_sha256",
                "study_protocol_sha256",
                "resolution_schema_sha256",
            }
        ),
        field="issuance_binding",
    )
    if binding.get("issuance_id") != issuance_id:
        raise ProspectiveResolutionError("issuance binding identity is invalid")
    if binding.get("canonical_byte_count") != len(issuance_bytes):
        raise ProspectiveResolutionError("issuance binding byte count is invalid")
    if binding.get("canonical_sha256") != _sha256(issuance_bytes):
        raise ProspectiveResolutionError("issuance binding hash is invalid")
    if binding.get("policy_version") != policy.get("version"):
        raise ProspectiveResolutionError("issuance policy version binding is invalid")
    if binding.get("policy_sha256") != policy.get("canonical_sha256"):
        raise ProspectiveResolutionError("issuance policy hash binding is invalid")
    if binding.get("study_protocol_sha256") != PROSPECTIVE_STUDY_PROTOCOL_SHA256:
        raise ProspectiveResolutionError("study protocol hash binding is invalid")
    if binding.get("study_protocol_sha256") != artifact.get("study_protocol_sha256"):
        raise ProspectiveResolutionError("resolution and issuance protocol bindings differ")
    if binding.get("resolution_schema_sha256") != PROSPECTIVE_RESOLUTION_SCHEMA_SHA256:
        raise ProspectiveResolutionError("resolution schema hash binding is invalid")

    target_date = _parse_date(target.get("session_date"), field="target_session.session_date")
    target_close = _parse_utc(target.get("close_utc"), field="target_session.close_utc")
    resolved_at = _parse_utc(document.get("resolved_at_utc"), field="resolved_at_utc")
    source = _require_mapping(document.get("source_binding"), field="source_binding")
    _require_exact_fields(
        source,
        frozenset(
            {
                "snapshot_id",
                "snapshot_sha256",
                "retrieved_at_utc",
                "last_completed_session",
                "latest_bar_date",
                "completed_session_lag",
                "vintage_status",
            }
        ),
        field="source_binding",
    )
    _require_nonempty_string(source.get("snapshot_id"), field="source_binding.snapshot_id")
    _require_sha256(source.get("snapshot_sha256"), field="source_binding.snapshot_sha256")
    retrieved_at = _parse_utc(
        source.get("retrieved_at_utc"), field="source_binding.retrieved_at_utc"
    )
    if retrieved_at < target_close:
        raise ProspectiveResolutionError("resolution source retrieval precedes target close")
    if resolved_at < retrieved_at:
        raise ProspectiveResolutionError("resolution time precedes source retrieval")
    if (
        _parse_date(source.get("last_completed_session"), field="last_completed_session")
        != target_date
    ):
        raise ProspectiveResolutionError("source last-completed session is not the target")
    if _parse_date(source.get("latest_bar_date"), field="latest_bar_date") != target_date:
        raise ProspectiveResolutionError("source latest bar date is not the target")
    completed_session_lag = source.get("completed_session_lag")
    if type(completed_session_lag) is not int or completed_session_lag != 0:
        raise ProspectiveResolutionError("resolution source must have zero completed-session lag")
    if source.get("vintage_status") != _SOURCE_VINTAGE_STATUS:
        raise ProspectiveResolutionError("resolution source vintage status is invalid")

    resolved_target = _require_mapping(document.get("target_session"), field="target_session")
    _require_exact_fields(
        resolved_target,
        frozenset({"session_date", "close_utc", "is_early_close"}),
        field="target_session",
    )
    expected_close = target_close.isoformat().replace("+00:00", "Z")
    if (
        resolved_target.get("session_date") != target_date.isoformat()
        or resolved_target.get("close_utc") != expected_close
        or resolved_target.get("is_early_close") is not target.get("is_early_close")
    ):
        raise ProspectiveResolutionError("resolved target session differs from the issuance")

    headline = _require_mapping(document.get("headline"), field="headline")
    _require_exact_fields(
        headline,
        frozenset({"status", "scenario", "target_symbol", "target_sector"}),
        field="headline",
    )
    for field in ("status", "scenario", "target_symbol", "target_sector"):
        if headline.get(field) != issued_headline.get(field):
            raise ProspectiveResolutionError(f"resolved headline {field} differs from the issuance")

    evaluation = _require_mapping(document.get("evaluation"), field="evaluation")
    if issued_headline.get("status") == "NO_CLEAR_SETUP":
        _require_exact_fields(
            evaluation,
            _ABSTENTION_EVALUATION_FIELDS,
            field="evaluation",
        )
        if (
            evaluation.get("evaluation_role") != "HEADLINE_ABSTENTION"
            or evaluation.get("accuracy_eligible") is not False
            or evaluation.get("issued_scenario") != "MIXED_OR_FLAT"
            or evaluation.get("observed_scenario") is not None
            or evaluation.get("success") is not None
            or evaluation.get("calculation_basis") != "RESOLVED_ABSTENTION_NOT_SCORED"
        ):
            raise ProspectiveResolutionError("abstention resolution is inconsistent")
        return

    _require_exact_fields(
        evaluation,
        _DIRECTIONAL_EVALUATION_FIELDS,
        field="evaluation",
    )
    if (
        evaluation.get("evaluation_role") != "HEADLINE_PRIMARY"
        or evaluation.get("accuracy_eligible") is not True
        or evaluation.get("issued_scenario") != issued_headline.get("scenario")
        or evaluation.get("return_unit") != "percent"
        or evaluation.get("calculation_basis")
        != "ISSUANCE_FROZEN_REFERENCE_TO_TARGET_ADJUSTED_CLOSE"
    ):
        raise ProspectiveResolutionError("directional resolution role is inconsistent")
    if type(evaluation.get("success")) is not bool:
        raise ProspectiveResolutionError("directional success must be boolean")

    reference_close = _finite_positive(
        evaluation.get("reference_adjusted_close"), field="reference_adjusted_close"
    )
    reference_ratio = _finite_positive(
        evaluation.get("reference_relative_ratio_vs_spy"),
        field="reference_relative_ratio_vs_spy",
    )
    derived_spy = _finite_positive(
        evaluation.get("derived_reference_spy_adjusted_close"),
        field="derived_reference_spy_adjusted_close",
    )
    target_sector_close = _finite_positive(
        evaluation.get("target_adjusted_close"), field="target_adjusted_close"
    )
    target_spy_close = _finite_positive(
        evaluation.get("target_spy_adjusted_close"), field="target_spy_adjusted_close"
    )
    epsilon = _finite_number(
        evaluation.get("directional_epsilon_pct"), field="directional_epsilon_pct"
    )
    if epsilon < 0.0:
        raise ProspectiveResolutionError("directional epsilon must be non-negative")
    hypothesis = _headline_hypothesis(issuance, issued_headline)
    if hypothesis is None:
        raise ProspectiveResolutionError("directional issuance is missing its hypothesis")
    if reference_close != _finite_positive(
        hypothesis.get("reference_adjusted_close"), field="issuance.reference_adjusted_close"
    ):
        raise ProspectiveResolutionError("resolution reference close differs from the issuance")
    if reference_ratio != _finite_positive(
        hypothesis.get("reference_relative_ratio_vs_spy"),
        field="issuance.reference_relative_ratio_vs_spy",
    ):
        raise ProspectiveResolutionError("resolution reference ratio differs from the issuance")
    protocol = _require_mapping(issuance.get("study_protocol"), field="study_protocol")
    scoring = _require_mapping(protocol.get("primary_scoring"), field="primary_scoring")
    if epsilon != _finite_number(scoring.get("epsilon_pct"), field="issuance.epsilon_pct"):
        raise ProspectiveResolutionError("resolution epsilon differs from the issuance protocol")

    absolute_raw = 100.0 * (target_sector_close / reference_close - 1.0)
    relative_raw = 100.0 * ((target_sector_close / target_spy_close) / reference_ratio - 1.0)
    expected_absolute = _round_return(absolute_raw)
    expected_relative = _round_return(relative_raw)
    if derived_spy != round(reference_close / reference_ratio, 10):
        raise ProspectiveResolutionError("derived SPY reference is inconsistent")
    if _finite_number(evaluation.get("absolute_return_pct"), field="absolute_return_pct") != (
        expected_absolute
    ):
        raise ProspectiveResolutionError("absolute return is inconsistent")
    if _finite_number(evaluation.get("relative_return_pct"), field="relative_return_pct") != (
        expected_relative
    ):
        raise ProspectiveResolutionError("relative return is inconsistent")
    observed = _observed_scenario(absolute_raw, relative_raw, epsilon_pct=epsilon)
    if evaluation.get("observed_scenario") != observed:
        raise ProspectiveResolutionError("observed scenario is inconsistent")
    expected_success = observed == issued_headline.get("scenario")
    if evaluation.get("success") is not expected_success:
        raise ProspectiveResolutionError("directional success is inconsistent")


def canonical_prospective_resolution_bytes(
    record: Mapping[str, Any],
    issuance: Mapping[str, Any],
) -> bytes:
    """Return deterministic canonical bytes after strict cross-validation."""

    validate_prospective_resolution(record, issuance)
    return _canonical_json_bytes(record)


def prospective_resolution_path(
    root: Path,
    record: Mapping[str, Any],
    issuance: Mapping[str, Any],
) -> Path:
    """Return the exact target-keyed append-only resolution path."""

    validate_prospective_resolution(record, issuance)
    target = _require_mapping(record.get("target_session"), field="target_session")
    target_date = _parse_date(target.get("session_date"), field="target_session.session_date")
    return root / PROSPECTIVE_RESOLUTION_DIRECTORY / f"{target_date.isoformat()}.json"


def publish_prospective_resolution(
    root: Path,
    record: Mapping[str, Any],
    issuance: Mapping[str, Any],
) -> Path:
    """Publish one resolution atomically without replacing an existing target."""

    payload = canonical_prospective_resolution_bytes(record, issuance)
    directory = root / PROSPECTIVE_RESOLUTION_DIRECTORY
    ensure_governed_directory(directory, root)
    path = prospective_resolution_path(root, record, issuance)
    return safe_write_new_bytes(path, payload, root)
