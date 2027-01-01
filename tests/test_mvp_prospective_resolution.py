from __future__ import annotations

import json
from copy import deepcopy
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
import pytest

from mrie.mvp.config import BENCHMARK, SECTORS
from mrie.mvp.prospective import (
    PROSPECTIVE_STUDY_PROTOCOL_SHA256,
    build_prospective_issuance,
    canonical_prospective_issuance_bytes,
)
from mrie.mvp.prospective_resolution import (
    PROSPECTIVE_RESOLUTION_SCHEMA_SHA256,
    ProspectiveResolutionError,
    build_prospective_resolution,
    canonical_prospective_resolution_bytes,
    prospective_resolution_path,
    publish_prospective_resolution,
    validate_prospective_resolution,
)
from tests.support import create_governed_root
from tests.test_mvp_prospective import _issuance, _regular_multi_working_result


def _directional_issuance() -> dict[str, object]:
    return build_prospective_issuance(
        _regular_multi_working_result(),
        issued_at="2026-11-27T18:10:00Z",
        source_snapshot_id="mvp-eod-20261127T180500Z",
        source_snapshot_sha256="B" * 64,
        source_retrieved_at="2026-11-27T18:05:00Z",
        last_completed_session="2026-11-27",
        latest_bar_date="2026-11-27",
    )


def _target_frame(
    target: str,
    *,
    xlk_close: float = 190.0,
    spy_close: float = 645.0,
) -> pd.DataFrame:
    rows = [
        {
            "date": target,
            "symbol": symbol,
            "adjusted_close": xlk_close if symbol == "XLK" else 100.0,
        }
        for symbol in SECTORS
    ]
    rows.append({"date": target, "symbol": BENCHMARK, "adjusted_close": spy_close})
    return pd.DataFrame(rows)


def _directional_resolution(
    issuance: dict[str, object] | None = None,
    frame: pd.DataFrame | None = None,
    **overrides: object,
) -> dict[str, object]:
    active_issuance = _directional_issuance() if issuance is None else issuance
    active_frame = _target_frame("2026-11-30") if frame is None else frame
    arguments: dict[str, object] = {
        "resolved_at": "2026-11-30T21:06:00Z",
        "source_snapshot_id": "mvp-eod-20261130T210500Z",
        "source_snapshot_sha256": "C" * 64,
        "source_retrieved_at": "2026-11-30T21:05:00Z",
        "last_completed_session": "2026-11-30",
        "latest_bar_date": "2026-11-30",
    }
    arguments.update(overrides)
    return build_prospective_resolution(  # type: ignore[arg-type]
        active_issuance,
        active_frame,
        **arguments,
    )


def _abstention_resolution() -> tuple[dict[str, object], dict[str, object]]:
    issuance = _issuance()
    record = build_prospective_resolution(
        issuance,
        _target_frame("2026-11-27"),
        resolved_at="2026-11-27T18:06:00Z",
        source_snapshot_id="mvp-eod-20261127T180500Z",
        source_snapshot_sha256="D" * 64,
        source_retrieved_at="2026-11-27T18:05:00Z",
        last_completed_session="2026-11-27",
        latest_bar_date="2026-11-27",
    )
    return issuance, record


def test_directional_resolution_is_deterministic_source_bound_and_headline_only() -> None:
    issuance = _directional_issuance()
    issuance_before = canonical_prospective_issuance_bytes(issuance)
    frame = _target_frame("2026-11-30")

    first = _directional_resolution(issuance, frame)
    second = _directional_resolution(
        issuance,
        frame.sample(frac=1.0, random_state=11).reset_index(drop=True),
    )

    assert first == second
    assert canonical_prospective_issuance_bytes(issuance) == issuance_before
    assert canonical_prospective_resolution_bytes(first, issuance) == (
        canonical_prospective_resolution_bytes(second, issuance)
    )
    assert first["resolution_status"] == "RESOLVED"
    binding = first["issuance_binding"]
    assert binding["canonical_byte_count"] == len(issuance_before)  # type: ignore[index]
    assert binding["study_protocol_sha256"] == (  # type: ignore[index]
        PROSPECTIVE_STUDY_PROTOCOL_SHA256
    )
    assert binding["resolution_schema_sha256"] == (  # type: ignore[index]
        PROSPECTIVE_RESOLUTION_SCHEMA_SHA256
    )
    assert first["source_binding"]["vintage_status"] == (  # type: ignore[index]
        "FIRST_ELIGIBLE_POST_CLOSE_ZERO_LAG_CREATE_ONCE_BINDING"
    )

    evaluation = first["evaluation"]
    assert evaluation["evaluation_role"] == "HEADLINE_PRIMARY"  # type: ignore[index]
    assert evaluation["accuracy_eligible"] is True  # type: ignore[index]
    assert evaluation["issued_scenario"] == "BEARISH"  # type: ignore[index]
    assert evaluation["observed_scenario"] == "BEARISH"  # type: ignore[index]
    assert evaluation["success"] is True  # type: ignore[index]
    assert evaluation["absolute_return_pct"] == pytest.approx(  # type: ignore[index]
        round(100.0 * (190.0 / 201.5 - 1.0), 10)
    )
    assert evaluation["relative_return_pct"] == pytest.approx(  # type: ignore[index]
        round(100.0 * ((190.0 / 645.0) / 0.31 - 1.0), 10)
    )


def test_directional_mixed_outcome_is_a_failure_without_changing_the_issuance() -> None:
    issuance = _directional_issuance()
    record = _directional_resolution(
        issuance,
        _target_frame("2026-11-30", xlk_close=201.5, spy_close=645.0),
    )

    evaluation = record["evaluation"]
    assert evaluation["observed_scenario"] == "MIXED_OR_FLAT"  # type: ignore[index]
    assert evaluation["success"] is False  # type: ignore[index]
    assert evaluation["accuracy_eligible"] is True  # type: ignore[index]
    validate_prospective_resolution(record, issuance)


def test_resolved_abstention_is_excluded_from_directional_accuracy() -> None:
    issuance, record = _abstention_resolution()
    evaluation = record["evaluation"]

    assert record["headline"]["status"] == "NO_CLEAR_SETUP"  # type: ignore[index]
    assert evaluation == {
        "evaluation_role": "HEADLINE_ABSTENTION",
        "accuracy_eligible": False,
        "issued_scenario": "MIXED_OR_FLAT",
        "observed_scenario": None,
        "success": None,
        "calculation_basis": "RESOLVED_ABSTENTION_NOT_SCORED",
    }
    assert "absolute_return_pct" not in evaluation
    assert "relative_return_pct" not in evaluation
    validate_prospective_resolution(record, issuance)


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"source_retrieved_at": "2026-11-30T20:59:59Z"}, "precedes the target close"),
        ({"resolved_at": "2026-11-30T21:04:59Z"}, "cannot precede source retrieval"),
        ({"last_completed_session": "2026-11-27"}, "must equal the target session"),
        ({"latest_bar_date": "2026-11-27"}, "must equal the target session"),
        ({"source_snapshot_sha256": "c" * 64}, "uppercase SHA-256"),
    ],
)
def test_source_vintage_eligibility_fails_closed(
    overrides: dict[str, object],
    message: str,
) -> None:
    with pytest.raises(ProspectiveResolutionError, match=message):
        _directional_resolution(**overrides)


def test_target_frame_requires_zero_lag_complete_unique_positive_cross_section() -> None:
    missing = _target_frame("2026-11-30").query("symbol != 'XLV'")
    with pytest.raises(ProspectiveResolutionError, match="missing required resolution symbols"):
        _directional_resolution(frame=missing)

    duplicate = pd.concat(
        [_target_frame("2026-11-30"), _target_frame("2026-11-30").iloc[[0]]],
        ignore_index=True,
    )
    with pytest.raises(ProspectiveResolutionError, match="duplicate date/symbol"):
        _directional_resolution(frame=duplicate)

    invalid = _target_frame("2026-11-30")
    invalid.loc[invalid["symbol"] == "XLK", "adjusted_close"] = 0.0
    with pytest.raises(ProspectiveResolutionError, match="finite and positive"):
        _directional_resolution(frame=invalid)

    stale = _target_frame("2026-11-27")
    with pytest.raises(ProspectiveResolutionError, match="latest date must equal"):
        _directional_resolution(frame=stale)


def test_strict_validation_rejects_unknown_fields_and_score_tampering() -> None:
    issuance = _directional_issuance()
    record = _directional_resolution(issuance)

    unknown = deepcopy(record)
    unknown["unexpected"] = True
    with pytest.raises(ProspectiveResolutionError, match="unexpected unexpected"):
        validate_prospective_resolution(unknown, issuance)

    changed_result = deepcopy(record)
    changed_result["evaluation"]["success"] = False  # type: ignore[index]
    with pytest.raises(ProspectiveResolutionError, match="success is inconsistent"):
        validate_prospective_resolution(changed_result, issuance)

    changed_return = deepcopy(record)
    changed_return["evaluation"]["relative_return_pct"] = 99.0  # type: ignore[index]
    with pytest.raises(ProspectiveResolutionError, match="relative return is inconsistent"):
        validate_prospective_resolution(changed_return, issuance)

    abstention_issuance, abstention = _abstention_resolution()
    scored_abstention = deepcopy(abstention)
    scored_abstention["evaluation"]["success"] = True  # type: ignore[index]
    with pytest.raises(ProspectiveResolutionError, match="abstention resolution is inconsistent"):
        validate_prospective_resolution(scored_abstention, abstention_issuance)


def test_create_once_publication_refuses_collision_and_preserves_first_bytes(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    issuance = _directional_issuance()
    record = _directional_resolution(issuance)
    expected = canonical_prospective_resolution_bytes(record, issuance)

    path = publish_prospective_resolution(root, record, issuance)

    assert path == prospective_resolution_path(root, record, issuance)
    assert path == root / "data/mvp/prospective/resolutions/2026-11-30.json"
    assert path.read_bytes() == expected
    assert json.loads(path.read_text("utf-8"))["evaluation"]["success"] is True
    with pytest.raises(FileExistsError, match="already exists"):
        publish_prospective_resolution(root, record, issuance)
    assert path.read_bytes() == expected


def test_datetime_inputs_are_normalized_to_canonical_utc() -> None:
    issuance = _directional_issuance()
    record = _directional_resolution(
        issuance,
        resolved_at=datetime(2026, 11, 30, 21, 6, tzinfo=UTC),
        source_retrieved_at=datetime(2026, 11, 30, 21, 5, tzinfo=UTC),
    )

    assert record["resolved_at_utc"] == "2026-11-30T21:06:00Z"
    assert record["source_binding"]["retrieved_at_utc"] == "2026-11-30T21:05:00Z"  # type: ignore[index]


def test_boolean_completed_session_lag_is_not_accepted_as_zero() -> None:
    issuance = _directional_issuance()
    record = deepcopy(_directional_resolution(issuance))
    record["source_binding"]["completed_session_lag"] = False  # type: ignore[index]

    with pytest.raises(
        ProspectiveResolutionError,
        match="must have zero completed-session lag",
    ):
        validate_prospective_resolution(record, issuance)
