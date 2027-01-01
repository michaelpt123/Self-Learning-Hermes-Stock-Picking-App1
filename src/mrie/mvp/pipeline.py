"""One-command orchestration for a durable market-rotation MVP refresh."""

from __future__ import annotations

import json
import os
import re
import sys
import uuid
from collections.abc import Collection, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import asdict, dataclass, is_dataclass, replace
from datetime import UTC, date, datetime, timedelta
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from typing import cast

import numpy as np
import pandas as pd  # type: ignore[import-untyped]

from mrie.mvp.analysis import analyze_market
from mrie.mvp.archived_sources import ARCHIVED_SOURCES
from mrie.mvp.config import (
    BENCHMARK,
    CLAIM_LABEL,
    NEXT_DAY_PROSPECTIVE_FIRST_TARGET,
    SECTOR_NAMES,
    SECTORS,
    SOURCE_NAME,
)
from mrie.mvp.daily_hypothesis import (
    DAILY_HYPOTHESIS_FIRST_TARGET,
    build_daily_hypothesis_issuance,
    build_daily_hypothesis_resolution,
    build_daily_hypothesis_view,
    canonical_daily_hypothesis_issuance_bytes,
    canonical_daily_hypothesis_resolution_bytes,
    daily_hypothesis_issuance_path,
    daily_hypothesis_resolution_path,
    load_daily_hypothesis_ledger,
    publish_daily_hypothesis_issuance,
    publish_daily_hypothesis_resolution,
)
from mrie.mvp.dashboard import render_dashboard, select_signal_groups
from mrie.mvp.data import (
    ADJUSTED_OHLC_COLUMNS,
    DERIVED_BAR_COLUMNS,
    download_public_eod,
    validate_market_frame,
)
from mrie.mvp.locking import exclusive_lock
from mrie.mvp.paper_setup import (
    PAPER_FIRST_TARGET_SESSION,
    build_paper_issuance,
    build_paper_operational_miss,
    build_paper_resolution,
    build_paper_scorecard,
    canonical_paper_issuance_bytes,
    canonical_paper_resolution_bytes,
    load_paper_ledger,
    publish_paper_issuance,
    publish_paper_resolution,
)
from mrie.mvp.paper_setup import (
    paper_issuance_path as paper_issuance_artifact_path,
)
from mrie.mvp.paper_setup import (
    paper_resolution_path as paper_resolution_artifact_path,
)
from mrie.mvp.prospective import (
    PROSPECTIVE_ISSUANCE_DIRECTORY,
    PROSPECTIVE_LEDGER_VERSION,
    RETAINED_LEGACY_ISSUER_MODULE_SHA256,
    build_prospective_issuance,
    canonical_prospective_issuance_bytes,
    publish_prospective_issuance,
    validate_prospective_issuance,
)
from mrie.mvp.prospective_resolution import (
    PROSPECTIVE_RESOLUTION_DIRECTORY,
    build_prospective_resolution,
    canonical_prospective_resolution_bytes,
    publish_prospective_resolution,
    validate_prospective_resolution,
)
from mrie.mvp.reporting import (
    build_daily_review_items,
    build_hypothesis_review,
    build_paper_review_item,
    build_weekly_review_item,
)
from mrie.mvp.weekly_rotation import (
    WEEKLY_ROTATION_FIRST_TARGET_WEEK,
    build_weekly_rotation_issuance,
    build_weekly_rotation_operational_miss,
    build_weekly_rotation_resolution,
    build_weekly_rotation_view,
    canonical_weekly_rotation_issuance_bytes,
    canonical_weekly_rotation_resolution_bytes,
    load_weekly_rotation_ledger,
    next_week_start,
    publish_weekly_rotation_issuance,
    publish_weekly_rotation_resolution,
    rebuild_weekly_rotation_candidate_table,
    weekly_rotation_issuance_path,
    weekly_rotation_publication_deadline,
    weekly_rotation_resolution_path,
)
from mrie.paths import (
    ensure_governed_directory,
    inspect_existing_components,
    inspect_regular_file,
    linux_directory_fd,
    safe_read_bytes,
    safe_read_text,
    safe_write_new_bytes,
)
from mrie.sources.calendar import XNYSSession, xnys_sessions


@dataclass(frozen=True, slots=True)
class RefreshResult:
    """Paths and identity of one completed MVP refresh."""

    run_id: str
    as_of: date
    snapshot_directory: Path
    report_directory: Path
    market_path: Path
    source_path: Path
    analysis_path: Path
    dashboard_path: Path
    summary_path: Path
    latest_dashboard_path: Path
    prospective_path: Path | None = None
    prospective_resolution_path: Path | None = None
    prospective_status_paths: tuple[Path, ...] = ()
    paper_issuance_path: Path | None = None
    paper_decision_paths: tuple[Path, ...] = ()
    paper_resolution_paths: tuple[Path, ...] = ()
    weekly_rotation_decision_paths: tuple[Path, ...] = ()
    weekly_rotation_resolution_paths: tuple[Path, ...] = ()
    daily_hypothesis_issuance_paths: tuple[Path, ...] = ()
    daily_hypothesis_resolution_paths: tuple[Path, ...] = ()


def _json_default(value: object) -> object:
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, Path):
        return value.as_posix()
    if isinstance(value, np.generic):
        return value.item()
    if is_dataclass(value) and not isinstance(value, type):
        return asdict(value)
    raise TypeError(f"Object of type {type(value).__name__} is not JSON serializable")


def _json_text(value: object) -> str:
    return (
        json.dumps(
            value,
            allow_nan=False,
            default=_json_default,
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )


def _write_text_new(path: Path, text: str, root: Path) -> None:
    safe_write_new_bytes(path, text.encode("utf-8"), root)


RUN_ID_PATTERN = re.compile(r"mvp-eod-\d{8}T\d{6}Z")
RUN_ID_META_PATTERN = re.compile(r'<meta name="mrie-run-id" content="(mvp-eod-\d{8}T\d{6}Z)">')


@contextmanager
def _latest_publication_lock(path: Path, root: Path) -> Iterator[None]:
    """Serialize latest-dashboard compare-and-replace across processes."""
    lock_path = path.with_name(f".{path.name}.lock")
    with exclusive_lock(lock_path, root, blocking=True):
        yield


def _write_latest_atomic(path: Path, text: str, root: Path, run_id: str) -> None:
    if RUN_ID_PATTERN.fullmatch(run_id) is None:
        raise ValueError("run_id must use the canonical MVP timestamp form")
    with _latest_publication_lock(path, root):
        current = safe_read_text(path, root, required=False)
        current_match = RUN_ID_META_PATTERN.search(current) if current is not None else None
        if current_match is not None and current_match.group(1) >= run_id:
            return

        inspect_regular_file(path, root, required=False)
        temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
        _write_text_new(temporary, text, root)
        if sys.platform == "linux":
            with linux_directory_fd(path.parent, root) as parent:
                try:
                    os.replace(temporary.name, path.name, src_dir_fd=parent, dst_dir_fd=parent)
                except OSError:
                    os.unlink(temporary.name, dir_fd=parent)
                    raise
                os.fsync(parent)
        else:
            try:
                os.replace(temporary, path)
            except OSError:
                temporary.unlink(missing_ok=True)
                raise


def _canonical_market_frame(frame: pd.DataFrame) -> pd.DataFrame:
    base_columns = ["date", "symbol", "adjusted_close", "volume"]
    extension_columns = [*ADJUSTED_OHLC_COLUMNS, *DERIVED_BAR_COLUMNS]
    present_extensions = [column for column in extension_columns if column in frame.columns]
    result = frame.loc[:, [*base_columns, *present_extensions]].copy()
    result["date"] = pd.to_datetime(result["date"], errors="raise").dt.normalize()
    result["symbol"] = result["symbol"].astype(str)
    for column in ["adjusted_close", "volume", *present_extensions]:
        result[column] = pd.to_numeric(result[column], errors="raise")
    return result.sort_values(["date", "symbol"], kind="mergesort").reset_index(drop=True)


def _source_metadata(
    frame: pd.DataFrame,
    *,
    years: int,
    run_time: datetime,
    supplied: Mapping[str, object] | None,
    downloaded: bool,
) -> dict[str, object]:
    as_of = pd.to_datetime(frame["date"]).max().date().isoformat()
    default_limitations = [
        "Latest-revised adjusted-price history; not point-in-time vintage data.",
        "Price and volume are demand/flow proxies, not actual ETF fund flows.",
        "Regular-session daily OHLC cannot observe extended-hours activity or investor identity.",
        "Research and decision support only; not a trade recommendation.",
    ]
    defaults: dict[str, object] = {
        "source": SOURCE_NAME if downloaded else "Caller-provided validated end-of-day frame",
        "retrieved_at_utc": run_time.isoformat(),
        "requested_years": years,
        "last_session": as_of,
        "last_completed_session": as_of,
        "in_progress_bar_excluded": False,
        "row_count": len(frame),
        "symbol_count": int(frame["symbol"].nunique()),
        "limitations": default_limitations,
    }
    metadata = defaults | dict(supplied or {})
    supplied_limitations = metadata.get("limitations")
    combined_limitations = list(default_limitations)
    if isinstance(supplied_limitations, list):
        combined_limitations.extend(
            item
            for item in supplied_limitations
            if isinstance(item, str) and item not in combined_limitations
        )
    metadata["limitations"] = combined_limitations
    # These describe the persisted frame and cannot be overridden by caller metadata.
    metadata["last_session"] = as_of
    metadata["row_count"] = len(frame)
    metadata["symbol_count"] = int(frame["symbol"].nunique())
    metadata["regular_session_ohlc"] = (
        "AVAILABLE"
        if all(
            column in frame.columns and frame[column].notna().all()
            for column in ADJUSTED_OHLC_COLUMNS
        )
        else "NOT_AVAILABLE"
    )
    metadata["extended_hours"] = "NOT_AVAILABLE"
    return metadata


def _state(value: object) -> str:
    return str(value or "").strip().upper().replace(" ", "_")


def _score_change(row: Mapping[str, object]) -> float:
    value = row.get("score_change_5")
    return float(value) if isinstance(value, (int, float)) else 0.0


def _ranking_line(row: Mapping[str, object]) -> str:
    symbol = str(row.get("symbol", "?"))
    rank = row.get("rank", "n/a")
    score = row.get("rotation_score")
    score_text = "n/a" if not isinstance(score, (int, float)) else f"{float(score):.1f}"
    change = row.get("score_change_5")
    change_text = "n/a" if not isinstance(change, (int, float)) else f"{float(change):+.1f}"
    return (
        f"- **{symbol}** — rank {rank}, Rotation Score {score_text}, "
        f"5-session change {change_text}, state {_state(row.get('state')) or 'N/A'}"
    )


def _hypothesis_review_markdown(
    value: object,
    *,
    studies: Collection[str] | None = None,
    heading: str = "Hypothesis vs what happened",
    empty_message: str | None = None,
) -> list[str]:
    """Render a named subset of retained comparisons without changing scoring."""

    if not isinstance(value, Mapping):
        return []
    raw_items = value.get("items")
    items = (
        [item for item in raw_items if isinstance(item, Mapping)]
        if isinstance(raw_items, list)
        else []
    )
    if studies is not None:
        allowed = {str(study) for study in studies}
        items = [item for item in items if str(item.get("study") or "") in allowed]
    if not items:
        return [f"## {heading}", "", empty_message, ""] if empty_message else []
    lines = [f"## {heading}", ""]
    for item in items:
        study = " ".join(str(item.get("study") or "Paper study").split())
        target = " ".join(str(item.get("target") or "n/a").split())
        diagnostic_value = item.get("outcome_diagnostic")
        diagnostic = diagnostic_value if isinstance(diagnostic_value, Mapping) else {}
        assessment_value = diagnostic.get("assessment")
        assessment = assessment_value if isinstance(assessment_value, Mapping) else {}
        diagnostic_lines: list[str] = []
        if diagnostic:
            diagnostic_lines.extend(
                [
                    f"- **Assessment:** {assessment.get('status') or 'NOT AVAILABLE'}",
                    "- **Mechanical explanation:** "
                    + " ".join(
                        str(
                            assessment.get("mechanical_reason")
                            or "No mechanical explanation is available."
                        ).split()
                    ),
                    "- **Pre-session evidence:** "
                    + " ".join(
                        str(
                            assessment.get("pre_session_evidence_summary")
                            or "No retained pre-session evidence summary is available."
                        ).split()
                    ),
                ]
            )
            raw_hints = diagnostic.get("testable_independent_variable_hints")
            hints = (
                [hint for hint in raw_hints if isinstance(hint, Mapping)]
                if isinstance(raw_hints, list)
                else []
            )
            if hints:
                diagnostic_lines.extend(
                    ["", "**Pre-session variables to test prospectively:**", ""]
                )
                for hint in hints:
                    hint_value = hint.get("value", "n/a")
                    variable = str(hint.get("variable") or "unnamed_variable")
                    hypothesis = " ".join(
                        str(hint.get("hypothesis_to_test") or "No test stated.").split()
                    )
                    diagnostic_lines.append(f"- `{variable}` = {hint_value}: {hypothesis}")
            raw_fixes = diagnostic.get("candidate_fix_tests")
            fixes = (
                [fix for fix in raw_fixes if isinstance(fix, Mapping)]
                if isinstance(raw_fixes, list)
                else []
            )
            if fixes:
                diagnostic_lines.extend(
                    ["", "**Candidate fixes to validate before changing policy:**", ""]
                )
                for fix in fixes:
                    diagnostic_lines.append(
                        "- "
                        + str(fix.get("test") or "UNNAMED_TEST")
                        + ": "
                        + " ".join(str(fix.get("proposal") or "No proposal stated.").split())
                    )
            diagnostic_lines.extend(
                [
                    "",
                    str(
                        diagnostic.get("method_boundary")
                        or "Derived diagnostic only; no causal or cash claim."
                    ),
                ]
            )
        lines.extend(
            [
                f"### {study} — {target}",
                "",
                f"- **What we expected:** {' '.join(str(item.get('hypothesis') or 'Not available.').split())}",
                f"- **Why:** {' '.join(str(item.get('why') or 'Not available.').split())}",
                f"- **What happened:** {' '.join(str(item.get('observed') or 'Not available.').split())}",
                f"- **Verdict:** {item.get('verdict') or 'NOT SCORED'}",
                f"- Measurement window: {item.get('measurement_window') or 'Not available.'}",
                f"- Issuance: `{item.get('issuance_id') or 'n/a'}`",
                f"- Resolution: `{item.get('resolution_id') or 'pending'}`",
                f"- Scoring rule: {item.get('scoring_note') or 'Not available.'}",
                *diagnostic_lines,
                "",
            ]
        )
    lines.extend(
        [
            str(value.get("claim_boundary") or "Paper research only; no result authorizes cash."),
            "",
        ]
    )
    return lines


def _summary_markdown(
    analysis: Mapping[str, object],
    metadata: Mapping[str, object],
) -> str:
    raw_rankings = analysis.get("current_rankings")
    rankings = (
        [row for row in raw_rankings if isinstance(row, Mapping)]
        if isinstance(raw_rankings, list)
        else []
    )
    leaders, rising, weakening, _possible_next = select_signal_groups(rankings)

    def section(title: str, rows: list[Mapping[str, object]]) -> list[str]:
        return [f"## {title}", "", *([_ranking_line(row) for row in rows] or ["- None."]), ""]

    limitations = metadata.get("limitations")
    limitation_lines = (
        [f"- {item}" for item in limitations]
        if isinstance(limitations, list)
        else ["- Latest-revised public price and volume data have provider and revision limits."]
    )
    raw_conclusion = analysis.get("daily_conclusion")
    conclusion = raw_conclusion if isinstance(raw_conclusion, Mapping) else {}
    conclusion_lines = [
        "## Today's conclusion",
        "",
        f"**{conclusion.get('headline', 'No conclusion is available for this snapshot.')}**",
        "",
        str(conclusion.get("summary", "The available evidence is insufficient for a conclusion.")),
        "",
        f"- Status: {conclusion.get('status', 'NOT_AVAILABLE')}",
        f"- Holding window: {conclusion.get('holding_window', 'Not assigned.')}",
        f"- Invalidation: {conclusion.get('invalidation', 'Not assigned.')}",
        f"- Evidence: {conclusion.get('evidence_note', 'Not available.')}",
        f"- Next session: {conclusion.get('next_session_summary', 'Not evaluated.')}",
        "",
    ]
    raw_next_day = analysis.get("next_day_hypotheses")
    next_day = raw_next_day if isinstance(raw_next_day, Mapping) else {}
    raw_target = next_day.get("target_session")
    target = raw_target if isinstance(raw_target, Mapping) else {}
    raw_headline = next_day.get("headline")
    headline = raw_headline if isinstance(raw_headline, Mapping) else {}
    raw_freshness = next_day.get("freshness")
    freshness = raw_freshness if isinstance(raw_freshness, Mapping) else {}
    raw_research = next_day.get("research_primary")
    research = raw_research if isinstance(raw_research, Mapping) else {}
    raw_research_decision = research.get("decision")
    research_decision = raw_research_decision if isinstance(raw_research_decision, Mapping) else {}
    if not research_decision:
        daily_value = analysis.get("daily_hypothesis")
        daily = daily_value if isinstance(daily_value, Mapping) else {}
        current_value = daily.get("current_hypothesis")
        current = current_value if isinstance(current_value, Mapping) else {}
        current_decision_value = current.get("decision")
        research_decision = (
            current_decision_value if isinstance(current_decision_value, Mapping) else {}
        )
    raw_into = research_decision.get("into_sector")
    into = raw_into if isinstance(raw_into, Mapping) else {}
    raw_from = research_decision.get("from_sector")
    from_sector = raw_from if isinstance(raw_from, Mapping) else {}
    next_session_lines = [
        "## Next trading session",
        "",
        (
            f"- Target: {target.get('session_date', 'Not resolved')}"
            + (" (early close)" if target.get("is_early_close") else "")
        ),
        (
            f"- Daily research hypothesis: FROM {from_sector.get('symbol', 'pending')} "
            f"({from_sector.get('sector', 'pending')}) INTO {into.get('symbol', 'pending')} "
            f"({into.get('sector', 'pending')})"
        ),
        f"- Daily evidence label: {research_decision.get('confidence', 'not issued')}",
        f"- Separate cash-quality gate: {headline.get('status', 'NO_CLEAR_SETUP')}",
        f"- Gate scenario: {headline.get('scenario', 'MIXED_OR_FLAT')}",
        f"- Gate sector: {headline.get('target_symbol') or 'None — no actionable setup'}",
        f"- Freshness: {freshness.get('status', 'NOT_BOUND_BY_CALLER')}",
        "- Evidence class: prospectively scored research; not a validated probability or instruction.",
        "",
    ]
    daily_review_lines = _hypothesis_review_markdown(
        analysis.get("hypothesis_review"),
        studies={"DAILY ROTATION", "DAILY NEXT-SESSION"},
        heading="Daily hypothesis and result",
        empty_message=(
            "No retained daily comparison is available yet. The first call will be issued "
            "prospectively after a complete eligible close; history will not be backfilled."
        ),
    )
    longer_horizon_lines = _hypothesis_review_markdown(
        analysis.get("hypothesis_review"),
        studies={"WEEKLY FROM / INTO ROTATION", "A+ FIVE-SESSION PAPER TEST"},
        heading="Longer-horizon paper research — historical and future",
    )
    return "\n".join(
        [
            f"# MRIE Market Rotation MVP — {analysis.get('as_of_date', metadata.get('last_session', 'n/a'))}",
            "",
            f"**{CLAIM_LABEL}. Research and decision support only; not a trade recommendation.**",
            "",
            *daily_review_lines,
            *section("Leaders", leaders),
            *section("Rising", rising),
            *section("Weakening", weakening),
            "## Limitations",
            "",
            *limitation_lines,
            "",
            f"Source: {metadata.get('source', 'n/a')}",
            "",
            *longer_horizon_lines,
            *next_session_lines,
            *conclusion_lines,
        ]
    )


def _bind_next_day_freshness(
    analysis: Mapping[str, object],
    metadata: Mapping[str, object],
    *,
    downloaded: bool,
) -> tuple[dict[str, object], bool]:
    """Bind wall-clock/source freshness and suppress stale prospective headlines."""
    result = dict(analysis)
    raw_next_day = result.get("next_day_hypotheses")
    if not isinstance(raw_next_day, Mapping):
        return result, False

    next_day = dict(raw_next_day)
    latest = str(metadata.get("last_session") or "")
    completed = str(metadata.get("last_completed_session") or "")
    lag_value = metadata.get("completed_session_lag")
    lag = lag_value if type(lag_value) is int else None
    eligible = downloaded and latest == completed and lag == 0
    if eligible:
        status = "LATEST_COMPLETED_SESSION_CONFIRMED"
        reason = "The latest bar equals the latest completed XNYS session with zero lag."
    elif not downloaded:
        status = "CALLER_PROVIDED_NOT_PROSPECTIVELY_ISSUED"
        reason = "Caller-provided frames are analyzable but are not issued to the live ledger."
    else:
        status = "STALE_OR_UNVERIFIED_NO_PROSPECTIVE_ISSUANCE"
        reason = "Latest-bar freshness does not satisfy the zero-lag prospective contract."
        raw_headline = next_day.get("headline")
        headline = dict(raw_headline) if isinstance(raw_headline, Mapping) else {}
        headline.update(
            {
                "status": "NO_CLEAR_SETUP",
                "scenario": "MIXED_OR_FLAT",
                "target_symbol": None,
                "target_sector": None,
            }
        )
        next_day["headline"] = headline
        raw_conclusion = result.get("daily_conclusion")
        conclusion = dict(raw_conclusion) if isinstance(raw_conclusion, Mapping) else {}
        conclusion["next_session_status"] = "NO_CLEAR_SETUP"
        conclusion["next_session_summary"] = (
            "No prospective next-session hypothesis was issued because the market snapshot "
            "did not satisfy the zero-lag freshness contract."
        )
        result["daily_conclusion"] = conclusion
    next_day["freshness"] = {
        "status": status,
        "reason": reason,
        "latest_bar_date": latest or None,
        "last_completed_session": completed or None,
        "completed_session_lag": lag,
    }
    result["next_day_hypotheses"] = next_day
    return result, eligible


def _require_run_time(now: datetime | None) -> datetime:
    value = _utc_now() if now is None else now
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("now must be timezone-aware")
    return value.astimezone(UTC)


def _utc_now() -> datetime:
    """Clock seam used to bind live issuance as close as possible to publication."""
    return datetime.now(UTC)


def _require_preopen_publication(
    record: Mapping[str, object],
    *,
    publication_time: datetime,
) -> None:
    raw_target = record.get("target_session")
    if not isinstance(raw_target, Mapping):
        raise ValueError("prospective record is missing its target session")
    raw_open = raw_target.get("open_utc")
    try:
        target_open = datetime.fromisoformat(str(raw_open).replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("prospective target open must be an ISO timestamp") from exc
    if target_open.tzinfo is None or target_open.utcoffset() is None:
        raise ValueError("prospective target open must be timezone-aware")
    if publication_time >= target_open.astimezone(UTC):
        raise ValueError("prospective issuance cannot be published at or after target open")


def _require_root(root: Path) -> Path:
    resolved = root.resolve()
    if not resolved.exists() or not resolved.is_dir():
        raise ValueError("root must be an existing project directory")
    inspect_existing_components(resolved, resolved)
    return resolved


def _read_json_mapping(path: Path, root: Path) -> dict[str, object]:
    raw = safe_read_bytes(path, root, required=True)
    return _json_mapping_from_bytes(raw, path=path)


def _json_mapping_from_bytes(raw: bytes, *, path: Path) -> dict[str, object]:
    try:
        value = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"invalid JSON artifact: {path}") from exc
    if not isinstance(value, dict) or any(not isinstance(key, str) for key in value):
        raise ValueError(f"JSON artifact must contain one object with string keys: {path}")
    return cast(dict[str, object], value)


PROSPECTIVE_STATUS_SCHEMA_VERSION = "mrie.prospective_operational_status.v1"
PROSPECTIVE_STATUS_DIRECTORY = Path("data/mvp/prospective/statuses")
PROSPECTIVE_SCORECARD_SCHEMA_VERSION = "mrie.prospective_scorecard.v1"
_PROSPECTIVE_STATUS_CODES = frozenset({"MISSED_ISSUANCE", "MISSED_PRIMARY_SOURCE_VINTAGE"})
_PROSPECTIVE_STATUS_REASONS = {
    "MISSED_ISSUANCE": (
        "No valid create-once issuance existed before the target open; no hypothesis "
        "or score may be backfilled."
    ),
    "MISSED_PRIMARY_SOURCE_VINTAGE": (
        "The first retained complete zero-lag source vintage is later than the target; "
        "frozen v1 prohibits a late primary score."
    ),
}
_PROSPECTIVE_STATUS_CLAIM_BOUNDARY = (
    "Operational evidence only. This record is not a hypothesis, result, win, loss, "
    "recommendation, or cash authority."
)
_PROSPECTIVE_STATUS_SOURCE_FIELDS = frozenset(
    {
        "snapshot_id",
        "snapshot_sha256",
        "retrieved_at_utc",
        "last_completed_session",
        "latest_bar_date",
        "completed_session_lag",
    }
)
_PROSPECTIVE_RESOLUTION_SOURCE_FIELDS = _PROSPECTIVE_STATUS_SOURCE_FIELDS | {"vintage_status"}
_PROSPECTIVE_RUN_ID_PATTERN = re.compile(r"mvp-eod-(\d{8}T\d{6}Z)")


def _prospective_target_date(record: Mapping[str, object]) -> date:
    target_value = record.get("target_session")
    if not isinstance(target_value, Mapping):
        raise ValueError("prospective ledger record is missing target_session")
    try:
        return date.fromisoformat(str(target_value["session_date"]))
    except (KeyError, ValueError) as exc:
        raise ValueError("prospective target session must contain an ISO date") from exc


def _prospective_status_bytes(record: Mapping[str, object]) -> bytes:
    _validate_prospective_status(record)
    return (
        json.dumps(
            record,
            allow_nan=False,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        )
        + "\n"
    ).encode("utf-8")


def _build_prospective_status(
    session: XNYSSession,
    *,
    code: str,
    recorded_at: datetime,
    run_id: str,
    market_sha256: str,
    metadata: Mapping[str, object],
    issuance: Mapping[str, object] | None,
) -> dict[str, object]:
    """Build one terminal, unscored daily-ledger operational status."""

    if code not in _PROSPECTIVE_STATUS_CODES:
        raise ValueError("unsupported prospective operational status")
    session_date = session.session_date
    open_time = session.open_time
    close_time = session.close_time
    is_early_close = session.is_early_close
    calendar_version = session.calendar_version_id
    issuance_binding: dict[str, object] | None = None
    if issuance is not None:
        validate_prospective_issuance(issuance)
        issuance_bytes = canonical_prospective_issuance_bytes(issuance)
        issuance_binding = {
            "issuance_id": str(issuance["issuance_id"]),
            "canonical_byte_count": len(issuance_bytes),
            "canonical_sha256": sha256(issuance_bytes).hexdigest().upper(),
        }
    record: dict[str, object] = {
        "schema_version": PROSPECTIVE_STATUS_SCHEMA_VERSION,
        "ledger_version": PROSPECTIVE_LEDGER_VERSION,
        "status_id": f"mrie-next-session-{session_date.isoformat()}.operational-status",
        "recorded_at_utc": recorded_at.astimezone(UTC).isoformat().replace("+00:00", "Z"),
        "publication": "CREATE_ONCE_APPEND_ONLY",
        "target_session": {
            "session_date": session_date.isoformat(),
            "open_utc": open_time.astimezone(UTC).isoformat(),
            "close_utc": close_time.astimezone(UTC).isoformat(),
            "is_early_close": is_early_close,
            "calendar_version": calendar_version,
        },
        "operational_status": {
            "code": code,
            "reason": _PROSPECTIVE_STATUS_REASONS[code],
            "terminal": True,
            "accuracy_eligible": False,
            "primary_resolution_created": False,
        },
        "issuance_binding": issuance_binding,
        "source_binding": {
            "snapshot_id": run_id,
            "snapshot_sha256": market_sha256,
            "retrieved_at_utc": str(metadata["retrieved_at_utc"]),
            "last_completed_session": str(metadata["last_completed_session"]),
            "latest_bar_date": str(metadata["last_session"]),
            "completed_session_lag": metadata["completed_session_lag"],
        },
        "claim_boundary": _PROSPECTIVE_STATUS_CLAIM_BOUNDARY,
    }
    _validate_prospective_status(record)
    return record


def _validate_prospective_status(record: Mapping[str, object]) -> None:
    expected = {
        "schema_version",
        "ledger_version",
        "status_id",
        "recorded_at_utc",
        "publication",
        "target_session",
        "operational_status",
        "issuance_binding",
        "source_binding",
        "claim_boundary",
    }
    if set(record) != expected:
        raise ValueError("prospective operational status fields differ from v1")
    if record.get("schema_version") != PROSPECTIVE_STATUS_SCHEMA_VERSION:
        raise ValueError("prospective operational status schema is invalid")
    if record.get("ledger_version") != PROSPECTIVE_LEDGER_VERSION:
        raise ValueError("prospective operational status ledger version is invalid")
    if record.get("publication") != "CREATE_ONCE_APPEND_ONLY":
        raise ValueError("prospective operational status must be create-once")
    target_date = _prospective_target_date(record)
    if record.get("status_id") != (
        f"mrie-next-session-{target_date.isoformat()}.operational-status"
    ):
        raise ValueError("prospective operational status identity is invalid")
    status_value = record.get("operational_status")
    source_value = record.get("source_binding")
    target_value = record.get("target_session")
    if not isinstance(status_value, Mapping) or not isinstance(source_value, Mapping):
        raise ValueError("prospective operational status sections must be objects")
    if not isinstance(target_value, Mapping):
        raise ValueError("prospective operational target must be an object")
    if set(status_value) != {
        "code",
        "reason",
        "terminal",
        "accuracy_eligible",
        "primary_resolution_created",
    }:
        raise ValueError("prospective operational status detail fields differ from v1")
    code = str(status_value.get("code"))
    if code not in _PROSPECTIVE_STATUS_CODES:
        raise ValueError("prospective operational status code is invalid")
    if status_value.get("reason") != _PROSPECTIVE_STATUS_REASONS[code]:
        raise ValueError("prospective operational status reason is invalid")
    if (
        status_value.get("terminal") is not True
        or status_value.get("accuracy_eligible") is not False
        or status_value.get("primary_resolution_created") is not False
    ):
        raise ValueError("prospective operational status must remain terminal and unscored")
    if record.get("claim_boundary") != _PROSPECTIVE_STATUS_CLAIM_BOUNDARY:
        raise ValueError("prospective operational status claim boundary is invalid")
    if set(target_value) != {
        "session_date",
        "open_utc",
        "close_utc",
        "is_early_close",
        "calendar_version",
    }:
        raise ValueError("prospective operational target fields differ from v1")
    sessions = xnys_sessions(target_date, target_date)
    if len(sessions) != 1:
        raise ValueError("prospective operational target is not an XNYS session")
    session = sessions[0]
    expected_target = {
        "session_date": session.session_date.isoformat(),
        "open_utc": session.open_time.astimezone(UTC).isoformat(),
        "close_utc": session.close_time.astimezone(UTC).isoformat(),
        "is_early_close": session.is_early_close,
        "calendar_version": session.calendar_version_id,
    }
    if dict(target_value) != expected_target:
        raise ValueError("prospective operational target differs from the exact XNYS session")
    if set(source_value) != _PROSPECTIVE_STATUS_SOURCE_FIELDS:
        raise ValueError("prospective operational source fields differ from v1")
    source_id = str(source_value.get("snapshot_id") or "")
    run_match = _PROSPECTIVE_RUN_ID_PATTERN.fullmatch(source_id)
    if run_match is None:
        raise ValueError("prospective operational source run identity is invalid")
    try:
        datetime.strptime(run_match.group(1), "%Y%m%dT%H%M%SZ")
    except ValueError as exc:
        raise ValueError("prospective operational source run timestamp is invalid") from exc
    try:
        target_close = datetime.fromisoformat(str(target_value["close_utc"]))
        recorded_at = datetime.fromisoformat(str(record["recorded_at_utc"]).replace("Z", "+00:00"))
        retrieved_at = datetime.fromisoformat(
            str(source_value["retrieved_at_utc"]).replace("Z", "+00:00")
        )
        latest = date.fromisoformat(str(source_value["latest_bar_date"]))
        completed = date.fromisoformat(str(source_value["last_completed_session"]))
    except (KeyError, ValueError) as exc:
        raise ValueError("prospective operational status time binding is invalid") from exc
    if any(
        value.tzinfo is None or value.utcoffset() is None
        for value in (target_close, recorded_at, retrieved_at)
    ):
        raise ValueError("prospective operational status timestamps must be timezone-aware")
    if retrieved_at < target_close or recorded_at < retrieved_at:
        raise ValueError("prospective operational status precedes eligible observation time")
    completed_session_lag = source_value.get("completed_session_lag")
    if type(completed_session_lag) is not int or completed_session_lag != 0 or latest != completed:
        raise ValueError("prospective operational status requires a complete zero-lag source")
    if latest < target_date:
        raise ValueError("prospective operational source cannot precede its target")
    binding = record.get("issuance_binding")
    if code == "MISSED_ISSUANCE":
        if binding is not None:
            raise ValueError("missed issuance status cannot bind a backfilled issuance")
    else:
        if latest <= target_date or not isinstance(binding, Mapping):
            raise ValueError("missed primary vintage requires a retained earlier issuance")
        if set(binding) != {"issuance_id", "canonical_byte_count", "canonical_sha256"}:
            raise ValueError("missed primary vintage issuance binding fields differ from v1")
        if binding.get("issuance_id") != f"mrie-next-session-{target_date.isoformat()}":
            raise ValueError("missed primary vintage issuance identity is invalid")
        if (
            type(binding.get("canonical_byte_count")) is not int
            or cast(int, binding["canonical_byte_count"]) <= 0
        ):
            raise ValueError("missed primary vintage issuance byte count is invalid")
        if re.fullmatch(r"[0-9A-F]{64}", str(binding.get("canonical_sha256"))) is None:
            raise ValueError("missed primary vintage issuance hash is invalid")
    if re.fullmatch(r"[0-9A-F]{64}", str(source_value.get("snapshot_sha256"))) is None:
        raise ValueError("prospective operational source hash is invalid")


def _prospective_ledger_entries(
    directory: Path,
    root: Path,
) -> list[tuple[Path, bytes, dict[str, object]]]:
    if not os.path.lexists(directory):
        return []
    inspect_existing_components(directory, root)
    if not directory.is_dir():
        raise ValueError(f"prospective ledger path must be a directory: {directory}")
    entries: list[tuple[Path, bytes, dict[str, object]]] = []
    for path in sorted(directory.glob("*.json"), key=lambda item: item.name):
        raw = safe_read_bytes(path, root, required=True)
        record = _json_mapping_from_bytes(raw, path=path)
        target = _prospective_target_date(record)
        if path.name != f"{target.isoformat()}.json":
            raise ValueError("prospective ledger filename does not match its target session")
        entries.append((path, raw, record))
    return entries


def _read_canonical_prospective_issuance(
    path: Path,
    root: Path,
    *,
    expected_target: date | None = None,
) -> dict[str, object]:
    raw = safe_read_bytes(path, root, required=True)
    record = _json_mapping_from_bytes(raw, path=path)
    target = _prospective_target_date(record)
    if path.name != f"{target.isoformat()}.json":
        raise ValueError("prospective issuance filename does not match its target session")
    if expected_target is not None and target != expected_target:
        raise ValueError("retained prospective issuance target differs from the current target")
    canonical = canonical_prospective_issuance_bytes(record)
    if raw != canonical:
        raise ValueError("retained prospective issuance bytes are not canonical")
    return record


def _read_canonical_prospective_issuances(
    root: Path,
) -> list[tuple[Path, dict[str, object]]]:
    entries: list[tuple[Path, dict[str, object]]] = []
    for path, raw, record in _prospective_ledger_entries(
        root / PROSPECTIVE_ISSUANCE_DIRECTORY,
        root,
    ):
        canonical = canonical_prospective_issuance_bytes(record)
        if raw != canonical:
            raise ValueError("retained prospective issuance bytes are not canonical")
        entries.append((path, record))
    return entries


def _read_canonical_prospective_resolutions(
    root: Path,
    issuance_by_target: Mapping[date, Mapping[str, object]],
) -> list[tuple[Path, dict[str, object]]]:
    entries: list[tuple[Path, dict[str, object]]] = []
    for path, raw, record in _prospective_ledger_entries(
        root / PROSPECTIVE_RESOLUTION_DIRECTORY,
        root,
    ):
        target = _prospective_target_date(record)
        issuance = issuance_by_target.get(target)
        if issuance is None:
            raise ValueError("prospective resolution lacks its retained issuance")
        canonical = canonical_prospective_resolution_bytes(record, issuance)
        if raw != canonical:
            raise ValueError("retained prospective resolution bytes are not canonical")
        entries.append((path, record))
    return entries


def _read_canonical_prospective_statuses(
    root: Path,
) -> list[tuple[Path, dict[str, object]]]:
    entries: list[tuple[Path, dict[str, object]]] = []
    for path, raw, record in _prospective_ledger_entries(
        root / PROSPECTIVE_STATUS_DIRECTORY,
        root,
    ):
        canonical = _prospective_status_bytes(record)
        if raw != canonical:
            raise ValueError("retained prospective operational status bytes are not canonical")
        entries.append((path, record))
    return entries


def _validate_prospective_source_binding(
    root: Path,
    source_value: object,
    *,
    expected_fields: Collection[str],
    artifact_label: str,
) -> date:
    """Prove that one claimed source is an exact, completed, in-root refresh."""

    if not isinstance(source_value, Mapping):
        raise ValueError(f"prospective {artifact_label} source must be an object")
    if set(source_value) != set(expected_fields):
        raise ValueError(f"prospective {artifact_label} source fields differ from v1")
    source_id = str(source_value.get("snapshot_id") or "")
    run_match = _PROSPECTIVE_RUN_ID_PATTERN.fullmatch(source_id)
    if run_match is None:
        raise ValueError(f"prospective {artifact_label} source run identity is invalid")
    try:
        datetime.strptime(run_match.group(1), "%Y%m%dT%H%M%SZ")
    except ValueError as exc:
        raise ValueError(f"prospective {artifact_label} source run timestamp is invalid") from exc
    lag = source_value.get("completed_session_lag")
    if type(lag) is not int or lag != 0:
        raise ValueError(
            f"prospective {artifact_label} source requires an integer zero completed-session lag"
        )
    if re.fullmatch(r"[0-9A-F]{64}", str(source_value.get("snapshot_sha256"))) is None:
        raise ValueError(f"prospective {artifact_label} source hash is invalid")
    try:
        completed = date.fromisoformat(str(source_value["last_completed_session"]))
        latest = date.fromisoformat(str(source_value["latest_bar_date"]))
    except (KeyError, ValueError) as exc:
        raise ValueError(f"prospective {artifact_label} source dates are invalid") from exc
    if latest != completed:
        raise ValueError(f"prospective {artifact_label} source is not complete and zero-lag")

    snapshot_directory = root / "data" / "mvp" / "snapshots" / source_id
    report_directory = root / "reports" / "mvp" / source_id
    snapshot_complete_path = snapshot_directory / "complete.json"
    report_complete_path = report_directory / "complete.json"
    snapshot_complete_raw = safe_read_bytes(snapshot_complete_path, root, required=True)
    source_path = snapshot_directory / "source.json"
    source_raw = safe_read_bytes(source_path, root)
    market_raw = safe_read_bytes(snapshot_directory / "market.csv", root)
    market_hash = sha256(market_raw)
    archived_digest = ARCHIVED_SOURCES.get(source_id)
    if archived_digest is not None:
        # The original Git import omitted reports. Verify the entire pinned
        # source bundle without fabricating a report or writing to the ledger.
        analysis_raw = safe_read_bytes(snapshot_directory / "analysis.json", root)
        digest = sha256(
            sha256(snapshot_complete_raw).digest()
            + sha256(source_raw).digest()
            + market_hash.digest()
            + sha256(analysis_raw).digest()
        )
        if digest.hexdigest() != archived_digest:
            raise ValueError("archived source bundle differs from the imported snapshot")
    require_report = archived_digest is None or os.path.lexists(report_directory)
    if require_report and safe_read_bytes(report_complete_path, root) != snapshot_complete_raw:
        raise ValueError(f"prospective {artifact_label} source completion markers differ")
    snapshot_complete = _json_mapping_from_bytes(
        snapshot_complete_raw,
        path=snapshot_complete_path,
    )
    if (
        snapshot_complete.get("run_id") != source_id
        or snapshot_complete.get("status") != "COMPLETE"
        or snapshot_complete.get("as_of") != completed.isoformat()
        or snapshot_complete.get("snapshot_artifacts")
        != ["market.csv", "source.json", "analysis.json"]
        or snapshot_complete.get("report_artifacts") != ["dashboard.html", "summary.md"]
    ):
        raise ValueError(f"prospective {artifact_label} source completion marker is invalid")

    if market_hash.hexdigest().upper() != source_value["snapshot_sha256"]:
        raise ValueError(f"prospective {artifact_label} source market hash does not match")
    source_document = _json_mapping_from_bytes(source_raw, path=source_path)
    expected_source_fields = {
        "run_id": source_id,
        "last_completed_session": source_value["last_completed_session"],
        "last_session": source_value["latest_bar_date"],
        "completed_session_lag": source_value["completed_session_lag"],
    }
    try:
        claimed_retrieved = datetime.fromisoformat(
            str(source_value["retrieved_at_utc"]).replace("Z", "+00:00")
        )
        documented_retrieved = datetime.fromisoformat(
            str(source_document.get("retrieved_at_utc")).replace("Z", "+00:00")
        )
    except ValueError as exc:
        raise ValueError(
            f"prospective {artifact_label} source retrieval metadata is invalid"
        ) from exc
    if (
        claimed_retrieved.tzinfo is None
        or claimed_retrieved.utcoffset() is None
        or documented_retrieved.tzinfo is None
        or documented_retrieved.utcoffset() is None
        or claimed_retrieved != documented_retrieved
        or type(source_document.get("completed_session_lag")) is not int
        or source_document.get("completed_session_lag") != 0
        or any(source_document.get(key) != value for key, value in expected_source_fields.items())
    ):
        raise ValueError(f"prospective {artifact_label} source metadata does not match source.json")
    return completed


def _validate_prospective_issuance_bindings(
    root: Path,
    record: Mapping[str, object],
    *,
    latest_completed_session: date | None,
) -> date:
    """Bind one issuance to its canonical path, bytes, identity, and source run."""

    validate_prospective_issuance(record)
    target = _prospective_target_date(record)
    issuance_path = root / PROSPECTIVE_ISSUANCE_DIRECTORY / f"{target.isoformat()}.json"
    disk_record = _read_canonical_prospective_issuance(
        issuance_path,
        root,
        expected_target=target,
    )
    expected_bytes = canonical_prospective_issuance_bytes(record)
    if canonical_prospective_issuance_bytes(disk_record) != expected_bytes:
        raise ValueError("prospective issuance differs from its canonical retained ledger file")
    if disk_record.get("issuance_id") != record.get("issuance_id"):
        raise ValueError("prospective issuance identity differs from its retained ledger file")
    source_completed = _validate_prospective_source_binding(
        root,
        record.get("source_binding"),
        expected_fields=_PROSPECTIVE_STATUS_SOURCE_FIELDS,
        artifact_label="issuance",
    )
    if latest_completed_session is not None and source_completed > latest_completed_session:
        raise ValueError("prospective issuance source is later than the scorecard cutoff")
    _validate_prospective_issuance_source_content(root, record)
    return source_completed


def _validate_prospective_resolution_bindings(
    root: Path,
    record: Mapping[str, object],
    *,
    issuance_by_target: Mapping[date, Mapping[str, object]],
    latest_completed_session: date | None,
) -> date:
    """Bind one resolution to exact retained issuance, bytes, and completed source."""

    target = _prospective_target_date(record)
    issuance = issuance_by_target.get(target)
    if issuance is None:
        raise ValueError("prospective resolution lacks its retained issuance")
    _validate_prospective_issuance_bindings(
        root,
        issuance,
        latest_completed_session=latest_completed_session,
    )
    validate_prospective_resolution(record, issuance)
    resolution_path = root / PROSPECTIVE_RESOLUTION_DIRECTORY / f"{target.isoformat()}.json"
    raw = safe_read_bytes(resolution_path, root, required=True)
    disk_record = _json_mapping_from_bytes(raw, path=resolution_path)
    if _prospective_target_date(disk_record) != target:
        raise ValueError("prospective resolution target differs from its retained ledger file")
    expected_bytes = canonical_prospective_resolution_bytes(record, issuance)
    if raw != expected_bytes:
        raise ValueError("prospective resolution differs from its canonical retained ledger file")
    if disk_record.get("resolution_id") != record.get("resolution_id"):
        raise ValueError("prospective resolution identity differs from its retained ledger file")
    source_completed = _validate_prospective_source_binding(
        root,
        record.get("source_binding"),
        expected_fields=_PROSPECTIVE_RESOLUTION_SOURCE_FIELDS,
        artifact_label="resolution",
    )
    if latest_completed_session is not None and source_completed > latest_completed_session:
        raise ValueError("prospective resolution source is later than the scorecard cutoff")
    _validate_prospective_resolution_source_content(root, record, issuance)
    return source_completed


def _validate_prospective_status_source(root: Path, record: Mapping[str, object]) -> date:
    return _validate_prospective_source_binding(
        root,
        record.get("source_binding"),
        expected_fields=_PROSPECTIVE_STATUS_SOURCE_FIELDS,
        artifact_label="status",
    )


def _validate_prospective_issuance_source_content(
    root: Path,
    record: Mapping[str, object],
) -> None:
    """Rebuild an issuance from the exact retained source analysis."""

    source_value = record.get("source_binding")
    if not isinstance(source_value, Mapping):
        raise ValueError("prospective issuance source must be an object")
    source_id = str(source_value["snapshot_id"])
    analysis_path = root / "data" / "mvp" / "snapshots" / source_id / "analysis.json"
    analysis = _read_json_mapping(analysis_path, root)
    next_day = analysis.get("next_day_hypotheses")
    if not isinstance(next_day, Mapping):
        raise ValueError("prospective issuance source analysis lacks next-day hypotheses")
    rebuilt = build_prospective_issuance(
        next_day,
        issued_at=str(record["issued_at_utc"]),
        source_snapshot_id=source_id,
        source_snapshot_sha256=str(source_value["snapshot_sha256"]),
        source_retrieved_at=str(source_value["retrieved_at_utc"]),
        last_completed_session=str(source_value["last_completed_session"]),
        latest_bar_date=str(source_value["latest_bar_date"]),
    )
    retained_artifact = record.get("artifact_binding")
    rebuilt_artifact = rebuilt.get("artifact_binding")
    if not isinstance(retained_artifact, Mapping) or not isinstance(rebuilt_artifact, dict):
        raise ValueError("prospective issuance artifact binding is invalid")
    if retained_artifact.get("issuer_module_sha256") == RETAINED_LEGACY_ISSUER_MODULE_SHA256:
        # The retained artifact already passed the exact frozen validator.  The
        # historical issuer byte identity is the sole compatibility delta:
        # normalize only that field on the rebuilt copy before comparison.
        rebuilt_artifact["issuer_module_sha256"] = RETAINED_LEGACY_ISSUER_MODULE_SHA256
    if canonical_prospective_issuance_bytes(rebuilt) != canonical_prospective_issuance_bytes(
        record
    ):
        raise ValueError("prospective issuance does not reproduce from its source analysis")


def _validate_prospective_resolution_source_content(
    root: Path,
    record: Mapping[str, object],
    issuance: Mapping[str, object],
) -> None:
    """Rebuild a resolution from the exact hash-bound retained market CSV."""

    source_value = record.get("source_binding")
    if not isinstance(source_value, Mapping):
        raise ValueError("prospective resolution source must be an object")
    source_id = str(source_value["snapshot_id"])
    market_path = root / "data" / "mvp" / "snapshots" / source_id / "market.csv"
    market_raw = safe_read_bytes(market_path, root, required=True)
    try:
        market_frame = pd.read_csv(BytesIO(market_raw), float_precision="round_trip")
    except (ValueError, pd.errors.ParserError) as exc:
        raise ValueError("prospective resolution source market CSV is invalid") from exc
    rebuilt = build_prospective_resolution(
        issuance,
        market_frame,
        resolved_at=str(record["resolved_at_utc"]),
        source_snapshot_id=source_id,
        source_snapshot_sha256=str(source_value["snapshot_sha256"]),
        source_retrieved_at=str(source_value["retrieved_at_utc"]),
        last_completed_session=str(source_value["last_completed_session"]),
        latest_bar_date=str(source_value["latest_bar_date"]),
    )
    if canonical_prospective_resolution_bytes(
        rebuilt,
        issuance,
    ) != canonical_prospective_resolution_bytes(record, issuance):
        raise ValueError("prospective resolution does not reproduce from its source market")


def _publish_bound_prospective_issuance(
    root: Path,
    record: Mapping[str, object],
    *,
    latest_completed_session: date,
) -> Path:
    """Publish only after its completed source is proved, then read it back exactly."""

    validate_prospective_issuance(record)
    source_completed = _validate_prospective_source_binding(
        root,
        record.get("source_binding"),
        expected_fields=_PROSPECTIVE_STATUS_SOURCE_FIELDS,
        artifact_label="issuance",
    )
    if source_completed > latest_completed_session:
        raise ValueError("prospective issuance source is later than the publication cutoff")
    _validate_prospective_issuance_source_content(root, record)
    path = publish_prospective_issuance(root, record)
    _validate_prospective_issuance_bindings(
        root,
        record,
        latest_completed_session=latest_completed_session,
    )
    return path


def _publish_bound_prospective_resolution(
    root: Path,
    record: Mapping[str, object],
    issuance: Mapping[str, object],
    *,
    latest_completed_session: date,
) -> Path:
    """Publish only after source and retained issuance proof, then read back exactly."""

    target = _prospective_target_date(record)
    if _prospective_target_date(issuance) != target:
        raise ValueError("prospective resolution target differs from its retained issuance")
    _validate_prospective_issuance_bindings(
        root,
        issuance,
        latest_completed_session=latest_completed_session,
    )
    validate_prospective_resolution(record, issuance)
    source_completed = _validate_prospective_source_binding(
        root,
        record.get("source_binding"),
        expected_fields=_PROSPECTIVE_RESOLUTION_SOURCE_FIELDS,
        artifact_label="resolution",
    )
    if source_completed > latest_completed_session:
        raise ValueError("prospective resolution source is later than the publication cutoff")
    _validate_prospective_resolution_source_content(root, record, issuance)
    path = publish_prospective_resolution(root, record, issuance)
    _validate_prospective_resolution_bindings(
        root,
        record,
        issuance_by_target={target: issuance},
        latest_completed_session=latest_completed_session,
    )
    return path


def _validate_prospective_status_bindings(
    root: Path,
    record: Mapping[str, object],
    *,
    issuance_by_target: Mapping[date, Mapping[str, object]],
    resolution_targets: Collection[date],
    latest_completed_session: date | None,
) -> None:
    _validate_prospective_status(record)
    target = _prospective_target_date(record)
    resolution_path = root / PROSPECTIVE_RESOLUTION_DIRECTORY / f"{target.isoformat()}.json"
    if target in resolution_targets or os.path.lexists(resolution_path):
        raise ValueError("prospective operational status conflicts with a target resolution")
    status_value = record["operational_status"]
    if not isinstance(status_value, Mapping):  # pragma: no cover - structural validator owns it
        raise ValueError("prospective operational status detail must be an object")
    code = str(status_value["code"])
    issuance_path = root / PROSPECTIVE_ISSUANCE_DIRECTORY / f"{target.isoformat()}.json"
    retained_issuance = issuance_by_target.get(target)
    if code == "MISSED_ISSUANCE":
        if retained_issuance is not None or os.path.lexists(issuance_path):
            raise ValueError("missed issuance status conflicts with a retained issuance")
    else:
        if retained_issuance is None or not os.path.lexists(issuance_path):
            raise ValueError("missed primary vintage status lacks its retained issuance")
        _validate_prospective_issuance_bindings(
            root,
            retained_issuance,
            latest_completed_session=latest_completed_session,
        )
        disk_issuance = _read_canonical_prospective_issuance(
            issuance_path,
            root,
            expected_target=target,
        )
        retained_bytes = canonical_prospective_issuance_bytes(retained_issuance)
        if canonical_prospective_issuance_bytes(disk_issuance) != retained_bytes:
            raise ValueError("prospective status issuance differs from the retained ledger")
        expected_binding = {
            "issuance_id": str(retained_issuance["issuance_id"]),
            "canonical_byte_count": len(retained_bytes),
            "canonical_sha256": sha256(retained_bytes).hexdigest().upper(),
        }
        if record.get("issuance_binding") != expected_binding:
            raise ValueError("prospective status issuance binding does not match the ledger")
    source_completed = _validate_prospective_status_source(root, record)
    if latest_completed_session is not None and source_completed > latest_completed_session:
        raise ValueError("prospective status source is later than the scorecard cutoff")


def _prospective_status_path(root: Path, record: Mapping[str, object]) -> Path:
    _validate_prospective_status(record)
    return root / PROSPECTIVE_STATUS_DIRECTORY / f"{_prospective_target_date(record)}.json"


def _publish_prospective_status(root: Path, record: Mapping[str, object]) -> Path:
    issuance_entries = _read_canonical_prospective_issuances(root)
    issuance_by_target = {
        _prospective_target_date(issuance): issuance for _path, issuance in issuance_entries
    }
    resolution_entries = _read_canonical_prospective_resolutions(root, issuance_by_target)
    _validate_prospective_status_bindings(
        root,
        record,
        issuance_by_target=issuance_by_target,
        resolution_targets={
            _prospective_target_date(resolution) for _path, resolution in resolution_entries
        },
        latest_completed_session=None,
    )
    payload = _prospective_status_bytes(record)
    ensure_governed_directory(root / PROSPECTIVE_STATUS_DIRECTORY, root)
    return safe_write_new_bytes(_prospective_status_path(root, record), payload, root)


def _plan_prospective_resolution(
    project_root: Path,
    market_frame: pd.DataFrame,
    metadata: Mapping[str, object],
    *,
    downloaded: bool,
    resolved_at: datetime,
    run_id: str,
    market_sha256: str,
) -> tuple[dict[str, object], dict[str, object]] | None:
    """Plan the exact zero-lag resolution for the just-completed target, if any."""

    completed_session_lag = metadata.get("completed_session_lag")
    if not downloaded or type(completed_session_lag) is not int or completed_session_lag != 0:
        return None
    target_date = str(metadata.get("last_completed_session") or "")
    if not target_date:
        return None
    issuance_path = project_root / PROSPECTIVE_ISSUANCE_DIRECTORY / f"{target_date}.json"
    resolution_path = project_root / PROSPECTIVE_RESOLUTION_DIRECTORY / f"{target_date}.json"
    if not os.path.lexists(issuance_path) or os.path.lexists(resolution_path):
        return None
    issuance = _read_canonical_prospective_issuance(
        issuance_path,
        project_root,
        expected_target=date.fromisoformat(target_date),
    )
    resolution = build_prospective_resolution(
        issuance,
        market_frame,
        resolved_at=resolved_at,
        source_snapshot_id=run_id,
        source_snapshot_sha256=market_sha256,
        source_retrieved_at=str(metadata["retrieved_at_utc"]),
        last_completed_session=target_date,
        latest_bar_date=str(metadata["last_session"]),
    )
    return issuance, resolution


def _build_prospective_scorecard(
    issuances: Sequence[Mapping[str, object]],
    resolutions: Sequence[Mapping[str, object]],
    statuses: Sequence[Mapping[str, object]],
    *,
    project_root: Path,
    latest_completed_session: date,
) -> dict[str, object]:
    """Summarize the immutable daily ledger without promoting missing data to outcomes."""

    issuance_by_target: dict[date, Mapping[str, object]] = {}
    issuance_by_id: dict[str, Mapping[str, object]] = {}
    for issuance in issuances:
        _validate_prospective_issuance_bindings(
            project_root,
            issuance,
            latest_completed_session=latest_completed_session,
        )
        target = _prospective_target_date(issuance)
        issuance_id = str(issuance.get("issuance_id") or "")
        if target in issuance_by_target or not issuance_id or issuance_id in issuance_by_id:
            raise ValueError("prospective issuance ledger contains a duplicate identity")
        issuance_by_target[target] = issuance
        issuance_by_id[issuance_id] = issuance

    resolution_by_target: dict[date, Mapping[str, object]] = {}
    directional_results: list[bool] = []
    abstention_resolutions = 0
    for resolution in resolutions:
        target = _prospective_target_date(resolution)
        if target in resolution_by_target or target not in issuance_by_target:
            raise ValueError("prospective resolution is duplicate or lacks its issuance")
        _validate_prospective_resolution_bindings(
            project_root,
            resolution,
            issuance_by_target=issuance_by_target,
            latest_completed_session=latest_completed_session,
        )
        resolution_by_target[target] = resolution
        evaluation = resolution.get("evaluation")
        if not isinstance(evaluation, Mapping):
            raise ValueError("prospective resolution evaluation must be an object")
        if evaluation.get("accuracy_eligible") is True:
            success = evaluation.get("success")
            if type(success) is not bool:
                raise ValueError("directional prospective result must be boolean")
            directional_results.append(success)
        else:
            abstention_resolutions += 1

    status_by_target: dict[date, Mapping[str, object]] = {}
    for status in statuses:
        _validate_prospective_status_bindings(
            project_root,
            status,
            issuance_by_target=issuance_by_target,
            resolution_targets=resolution_by_target,
            latest_completed_session=latest_completed_session,
        )
        target = _prospective_target_date(status)
        if target in status_by_target or target in resolution_by_target:
            raise ValueError("prospective status is duplicate or conflicts with a resolution")
        status_by_target[target] = status

    observed_targets = set(issuance_by_target) | set(status_by_target) | set(resolution_by_target)
    coverage_end = max(observed_targets | {latest_completed_session})
    first_target = date.fromisoformat(NEXT_DAY_PROSPECTIVE_FIRST_TARGET)
    scheduled = [session.session_date for session in xnys_sessions(first_target, coverage_end)]
    scheduled_set = set(scheduled)
    if not observed_targets.issubset(scheduled_set):
        raise ValueError("prospective ledger contains a non-XNYS target session")
    missed_issuance = 0
    missed_vintage = 0
    recent_statuses: list[dict[str, object]] = []
    for target, status in sorted(status_by_target.items()):
        operational = status.get("operational_status")
        if not isinstance(operational, Mapping):
            raise ValueError("prospective operational status detail must be an object")
        code = str(operational["code"])
        if code == "MISSED_ISSUANCE":
            missed_issuance += 1
        elif code == "MISSED_PRIMARY_SOURCE_VINTAGE":
            missed_vintage += 1
        recent_statuses.append(
            {
                "target_session": target.isoformat(),
                "code": code,
                "reason": str(operational["reason"]),
            }
        )
    pending_targets = sorted(
        target
        for target in issuance_by_target
        if target not in resolution_by_target and target not in status_by_target
    )
    wins = sum(directional_results)
    losses = len(directional_results) - wins
    scheduled_count = len(scheduled)
    timely_count = len(issuance_by_target)
    ledger_recorded_count = sum(
        target in issuance_by_target or target in status_by_target for target in scheduled
    )
    scorecard: dict[str, object] = {
        "schema_version": PROSPECTIVE_SCORECARD_SCHEMA_VERSION,
        "ledger_version": PROSPECTIVE_LEDGER_VERSION,
        "as_of_completed_session": latest_completed_session.isoformat(),
        "sample": {
            "scheduled_target_count": scheduled_count,
            "timely_issuance_count": timely_count,
            "missed_issuance_count": missed_issuance,
            "primary_resolution_count": len(resolution_by_target),
            "resolved_abstention_count": abstention_resolutions,
            "missed_primary_source_vintage_count": missed_vintage,
            "pending_target_count": len(pending_targets),
            "pending_targets": [target.isoformat() for target in pending_targets],
        },
        "coverage": {
            "operational_coverage_pct": (
                None if scheduled_count == 0 else 100.0 * timely_count / scheduled_count
            ),
            "ledger_completeness_pct": (
                None if scheduled_count == 0 else 100.0 * ledger_recorded_count / scheduled_count
            ),
            "definition": "TIMELY_PREOPEN_ISSUANCES_DIVIDED_BY_SCHEDULED_TARGETS",
        },
        "directional_accuracy": {
            "denominator": len(directional_results),
            "wins": wins,
            "losses": losses,
            "observed_accuracy_pct": (
                None if not directional_results else 100.0 * wins / len(directional_results)
            ),
            "excluded": (
                "Abstentions, missed issuances, missed primary source vintages, and pending "
                "targets are never wins or losses."
            ),
        },
        "operational_statuses": recent_statuses[-10:],
        "claim_boundary": (
            "Prospective paper evidence only. Operational statuses are unscored and no result "
            "authorizes cash."
        ),
    }
    _json_text(scorecard)
    return scorecard


def _descriptive_abstention_outcome(
    project_root: Path,
    resolution: Mapping[str, object],
) -> dict[str, object]:
    """Describe one abstained target from its exact retained resolution snapshot."""

    source = resolution.get("source_binding")
    if not isinstance(source, Mapping):
        raise ValueError("prospective resolution source must be an object")
    source_id = str(source.get("snapshot_id") or "")
    snapshot_directory = project_root / "data" / "mvp" / "snapshots" / source_id
    frame = _read_cohort_source_market(
        project_root,
        snapshot_directory,
        artifact_label="prospective abstention recap",
    ).copy()
    if not {"date", "symbol", "adjusted_close"}.issubset(frame.columns):
        raise ValueError("prospective abstention recap source is missing required columns")
    frame["date"] = pd.to_datetime(frame["date"], errors="raise").dt.date
    target = _prospective_target_date(resolution)
    prior_dates = sorted(value for value in frame["date"].unique() if value < target)
    if not prior_dates:
        return {
            "status": "UNAVAILABLE",
            "basis": "EXACT_RETAINED_RESOLUTION_SNAPSHOT__PRIOR_SESSION_NOT_RETAINED",
            "target_session": target.isoformat(),
            "reason": "The exact resolution snapshot does not retain a prior-session close.",
        }
    prior = prior_dates[-1]

    def session_return(symbol: str) -> float:
        prior_rows = frame.loc[(frame["date"] == prior) & (frame["symbol"] == symbol)]
        target_rows = frame.loc[(frame["date"] == target) & (frame["symbol"] == symbol)]
        if len(prior_rows) != 1 or len(target_rows) != 1:
            raise ValueError("prospective abstention recap requires one exact row per symbol")
        prior_close = float(prior_rows.iloc[0]["adjusted_close"])
        target_close = float(target_rows.iloc[0]["adjusted_close"])
        return 100.0 * (target_close / prior_close - 1.0)

    sector_returns = {symbol: session_return(symbol) for symbol in SECTORS}
    strongest = max(sector_returns, key=sector_returns.__getitem__)
    weakest = min(sector_returns, key=sector_returns.__getitem__)
    return {
        "status": "AVAILABLE",
        "basis": "EXACT_RETAINED_RESOLUTION_SNAPSHOT__DESCRIPTIVE_UNSCORED",
        "prior_session": prior.isoformat(),
        "target_session": target.isoformat(),
        "spy_return_pct": session_return(BENCHMARK),
        "strongest_sector": {
            "symbol": strongest,
            "sector": SECTOR_NAMES[strongest],
            "return_pct": sector_returns[strongest],
        },
        "weakest_sector": {
            "symbol": weakest,
            "sector": SECTOR_NAMES[weakest],
            "return_pct": sector_returns[weakest],
        },
    }


def _add_descriptive_abstention_outcomes(
    project_root: Path,
    comparisons: Sequence[Mapping[str, object]],
    resolutions: Sequence[Mapping[str, object]],
) -> list[dict[str, object]]:
    resolution_by_id = {
        str(item.get("resolution_id")): item for item in resolutions if item.get("resolution_id")
    }
    output: list[dict[str, object]] = []
    for comparison in comparisons:
        updated = dict(comparison)
        resolution_id = str(updated.get("resolution_id") or "")
        if updated.get("verdict") == "ABSTENTION — UNSCORED" and resolution_id:
            recap = _descriptive_abstention_outcome(
                project_root,
                resolution_by_id[resolution_id],
            )
            metrics = dict(cast(Mapping[str, object], updated.get("metrics", {})))
            metrics["descriptive_market_outcome"] = recap
            updated["metrics"] = metrics
            if recap.get("status") != "AVAILABLE":
                output.append(updated)
                continue
            strongest = cast(Mapping[str, object], recap["strongest_sector"])
            weakest = cast(Mapping[str, object], recap["weakest_sector"])
            updated["observed"] = (
                "Descriptive, unscored market outcome: SPY "
                f"{cast(float, recap['spy_return_pct']):+.2f}%; strongest sector "
                f"{strongest['symbol']} {cast(float, strongest['return_pct']):+.2f}%; weakest sector "
                f"{weakest['symbol']} {cast(float, weakest['return_pct']):+.2f}%. The declared abstention "
                "remained outside win/loss accuracy."
            )
        output.append(updated)
    return output


def _plan_prospective_ledger(
    project_root: Path,
    market_frame: pd.DataFrame,
    metadata: Mapping[str, object],
    *,
    downloaded: bool,
    artifact_time: datetime,
    run_id: str,
    market_sha256: str,
    prospective_record: Mapping[str, object] | None,
) -> tuple[
    tuple[dict[str, object], dict[str, object]] | None,
    list[dict[str, object]],
    dict[str, object] | None,
]:
    """Plan exact-vintage resolution, terminal misses, and the daily scorecard."""

    # A newly planned issuance is intentionally absent from this source run's
    # scorecard. It becomes visible only after post-completion publication and
    # the no-download successor reads it back from the canonical ledger.
    _ = prospective_record

    issuance_entries = _read_canonical_prospective_issuances(project_root)
    issuances = [record for _path, record in issuance_entries]
    issuance_by_retained_target = {_prospective_target_date(record): record for record in issuances}
    resolution_entries = _read_canonical_prospective_resolutions(
        project_root,
        issuance_by_retained_target,
    )
    resolutions = [record for _path, record in resolution_entries]
    status_entries = _read_canonical_prospective_statuses(project_root)
    statuses = [record for _path, record in status_entries]

    resolution_plan = _plan_prospective_resolution(
        project_root,
        market_frame,
        metadata,
        downloaded=downloaded,
        resolved_at=artifact_time,
        run_id=run_id,
        market_sha256=market_sha256,
    )

    status_plans: list[dict[str, object]] = []
    completed_session_lag = metadata.get("completed_session_lag")
    if downloaded and type(completed_session_lag) is int and completed_session_lag == 0:
        latest = date.fromisoformat(str(metadata["last_completed_session"]))
        if date.fromisoformat(str(metadata["last_session"])) != latest:
            raise ValueError("prospective ledger planning requires one complete latest session")
        issuance_by_target = {_prospective_target_date(item): item for item in issuances}
        resolved_targets = {_prospective_target_date(item) for item in resolutions}
        if resolution_plan is not None:
            resolved_targets.add(_prospective_target_date(resolution_plan[1]))
        status_targets = {_prospective_target_date(item) for item in statuses}
        first_target = date.fromisoformat(NEXT_DAY_PROSPECTIVE_FIRST_TARGET)
        sessions = () if latest < first_target else xnys_sessions(first_target, latest)
        for session in sessions:
            target = session.session_date
            if target in resolved_targets or target in status_targets:
                continue
            issuance = issuance_by_target.get(target)
            if issuance is None:
                status = _build_prospective_status(
                    session,
                    code="MISSED_ISSUANCE",
                    recorded_at=artifact_time,
                    run_id=run_id,
                    market_sha256=market_sha256,
                    metadata=metadata,
                    issuance=None,
                )
            elif target < latest:
                status = _build_prospective_status(
                    session,
                    code="MISSED_PRIMARY_SOURCE_VINTAGE",
                    recorded_at=artifact_time,
                    run_id=run_id,
                    market_sha256=market_sha256,
                    metadata=metadata,
                    issuance=issuance,
                )
            else:
                continue
            status_plans.append(status)
            status_targets.add(target)

    if not issuances and not statuses:
        return resolution_plan, status_plans, None
    latest_completed = date.fromisoformat(str(metadata["last_completed_session"]))
    scorecard = _build_prospective_scorecard(
        issuances,
        resolutions,
        statuses,
        project_root=project_root,
        latest_completed_session=latest_completed,
    )
    comparisons = _add_descriptive_abstention_outcomes(
        project_root,
        build_daily_review_items(issuances, resolutions),
        resolutions,
    )
    view = {
        "schema_version": "mrie.prospective_ledger_view.v1",
        "scorecard": scorecard,
        "comparisons": comparisons,
        "claim_boundary": scorecard["claim_boundary"],
    }
    return resolution_plan, status_plans, view


def _validate_cohort_source_snapshot(
    project_root: Path,
    source_value: object,
    *,
    latest_completed_session: date,
    artifact_label: str,
) -> tuple[date, Path]:
    """Prove one cohort source is an exact completed zero-lag snapshot."""

    if not isinstance(source_value, Mapping):
        raise ValueError(f"{artifact_label} source must be an object")
    source_id = str(source_value.get("snapshot_id") or "")
    if _PROSPECTIVE_RUN_ID_PATTERN.fullmatch(source_id) is None:
        raise ValueError(f"{artifact_label} source run identity is invalid")
    snapshot_directory = project_root / "data" / "mvp" / "snapshots" / source_id
    source_document = _read_json_mapping(snapshot_directory / "source.json", project_root)
    normalized_source = {
        "snapshot_id": source_id,
        "snapshot_sha256": source_value.get("snapshot_sha256"),
        "retrieved_at_utc": source_value.get("retrieved_at_utc"),
        "last_completed_session": source_document.get("last_completed_session"),
        "latest_bar_date": source_document.get("last_session"),
        "completed_session_lag": source_document.get("completed_session_lag"),
    }
    completed = _validate_prospective_source_binding(
        project_root,
        normalized_source,
        expected_fields=_PROSPECTIVE_STATUS_SOURCE_FIELDS,
        artifact_label=artifact_label,
    )
    if completed > latest_completed_session:
        raise ValueError(f"{artifact_label} source is later than the scorecard cutoff")
    return completed, snapshot_directory


def _read_cohort_source_market(
    project_root: Path,
    snapshot_directory: Path,
    *,
    artifact_label: str,
) -> pd.DataFrame:
    market_path = snapshot_directory / "market.csv"
    market_raw = safe_read_bytes(market_path, project_root, required=True)
    try:
        return pd.read_csv(BytesIO(market_raw), float_precision="round_trip")
    except (UnicodeDecodeError, pd.errors.ParserError, ValueError) as exc:
        raise ValueError(f"{artifact_label} source market CSV is invalid") from exc


def _validate_paper_artifacts(
    project_root: Path,
    issuances: Sequence[Mapping[str, object]],
    resolutions: Sequence[Mapping[str, object]],
    *,
    latest_completed_session: date,
) -> None:
    """Rebuild every paper artifact from its exact retained source."""

    prospective_entries = _read_canonical_prospective_issuances(project_root)
    prospective_by_id = {
        str(record["issuance_id"]): record for _path, record in prospective_entries
    }
    ordered = sorted(
        issuances,
        key=lambda item: str(
            cast(Mapping[str, object], item.get("target_session", {})).get("session_date", "")
        ),
    )
    earlier: list[Mapping[str, object]] = []
    issuance_by_id: dict[str, Mapping[str, object]] = {}
    for issuance in ordered:
        expected_bytes = canonical_paper_issuance_bytes(issuance)
        target = cast(Mapping[str, object], issuance["target_session"])
        campaign = cast(Mapping[str, object], issuance["campaign"])
        if campaign["status"] == "OPERATIONAL_MISS":
            rebuilt = build_paper_operational_miss(
                str(target["session_date"]),
                recorded_at=str(issuance["issued_at_utc"]),
            )
        else:
            source = cast(Mapping[str, object], issuance["source_binding"])
            source_id = str(source["prospective_issuance_id"])
            prospective = prospective_by_id.get(source_id)
            if prospective is None:
                raise ValueError("paper issuance lacks its exact retained prospective source")
            _validate_prospective_issuance_bindings(
                project_root,
                prospective,
                latest_completed_session=latest_completed_session,
            )
            prospective_bytes = canonical_prospective_issuance_bytes(prospective)
            if (
                source["prospective_issuance_sha256"]
                != sha256(prospective_bytes).hexdigest().upper()
            ):
                raise ValueError("paper issuance prospective source hash does not match")
            rebuilt = build_paper_issuance(
                prospective,
                issued_at=str(issuance["issued_at_utc"]),
                prior_decisions=earlier,
            )
        if canonical_paper_issuance_bytes(rebuilt) != expected_bytes:
            raise ValueError("paper issuance does not reproduce from its exact source")
        issuance_id = str(issuance["issuance_id"])
        if issuance_id in issuance_by_id:
            raise ValueError("paper issuance ledger contains a duplicate identity")
        issuance_by_id[issuance_id] = issuance
        earlier.append(issuance)

    resolved_ids: set[str] = set()
    for resolution in resolutions:
        issuance_id = str(resolution.get("paper_issuance_id") or "")
        resolved_issuance = issuance_by_id.get(issuance_id)
        if resolved_issuance is None or issuance_id in resolved_ids:
            raise ValueError("paper resolution is duplicate or lacks its retained issuance")
        expected_bytes = canonical_paper_resolution_bytes(
            resolution,
            issuance=resolved_issuance,
        )
        _completed, snapshot_directory = _validate_cohort_source_snapshot(
            project_root,
            resolution.get("source_binding"),
            latest_completed_session=latest_completed_session,
            artifact_label="paper resolution",
        )
        market_frame = _read_cohort_source_market(
            project_root,
            snapshot_directory,
            artifact_label="paper resolution",
        )
        source = cast(Mapping[str, object], resolution["source_binding"])
        rebuilt = build_paper_resolution(
            resolved_issuance,
            market_frame,
            resolved_at=str(resolution["resolved_at_utc"]),
            source_snapshot_id=str(source["snapshot_id"]),
            source_snapshot_sha256=str(source["snapshot_sha256"]),
            source_retrieved_at=str(source["retrieved_at_utc"]),
        )
        if canonical_paper_resolution_bytes(rebuilt, issuance=resolved_issuance) != expected_bytes:
            raise ValueError("paper resolution does not reproduce from its exact source market")
        resolved_ids.add(issuance_id)


def _validate_weekly_rotation_artifacts(
    project_root: Path,
    issuances: Sequence[Mapping[str, object]],
    resolutions: Sequence[Mapping[str, object]],
    *,
    latest_completed_session: date,
) -> None:
    """Rebuild every weekly artifact from its exact retained source."""

    ordered = sorted(
        issuances,
        key=lambda item: str(
            cast(Mapping[str, object], item.get("target_week", {})).get("week_start", "")
        ),
    )
    issuance_by_id: dict[str, Mapping[str, object]] = {}
    for issuance in ordered:
        expected_bytes = canonical_weekly_rotation_issuance_bytes(issuance)
        target = cast(Mapping[str, object], issuance["target_week"])
        decision = cast(Mapping[str, object], issuance["decision"])
        if decision["status"] == "OPERATIONAL_MISS":
            rebuilt = build_weekly_rotation_operational_miss(
                str(target["week_start"]),
                recorded_at=str(issuance["issued_at_utc"]),
            )
        else:
            source = cast(Mapping[str, object], issuance["source_binding"])
            completed, snapshot_directory = _validate_cohort_source_snapshot(
                project_root,
                source,
                latest_completed_session=latest_completed_session,
                artifact_label="weekly issuance",
            )
            if source["as_of_session"] != completed.isoformat():
                raise ValueError("weekly issuance cutoff differs from its completed source")
            analysis = _read_json_mapping(snapshot_directory / "analysis.json", project_root)
            raw_rankings = analysis.get("current_rankings")
            if not isinstance(raw_rankings, list) or not all(
                isinstance(item, Mapping) for item in raw_rankings
            ):
                raise ValueError("weekly issuance source analysis lacks complete rankings")
            rankings = cast(list[Mapping[str, object]], raw_rankings)
            rebuilt_table = rebuild_weekly_rotation_candidate_table(rankings)
            if rebuilt_table != issuance["candidate_table"]:
                raise ValueError("weekly issuance candidate table differs from source rankings")
            rebuilt = build_weekly_rotation_issuance(
                rankings,
                issued_at=str(issuance["issued_at_utc"]),
                source_snapshot_id=str(source["snapshot_id"]),
                source_snapshot_sha256=str(source["snapshot_sha256"]),
                source_retrieved_at=str(source["retrieved_at_utc"]),
                as_of_session=str(source["as_of_session"]),
                target_week_start=str(target["week_start"]),
            )
        if canonical_weekly_rotation_issuance_bytes(rebuilt) != expected_bytes:
            raise ValueError("weekly issuance does not reproduce from its exact source")
        issuance_id = str(issuance["issuance_id"])
        if issuance_id in issuance_by_id:
            raise ValueError("weekly issuance ledger contains a duplicate identity")
        issuance_by_id[issuance_id] = issuance

    resolved_ids: set[str] = set()
    for resolution in resolutions:
        issuance_id = str(resolution.get("weekly_issuance_id") or "")
        resolved_issuance = issuance_by_id.get(issuance_id)
        if resolved_issuance is None or issuance_id in resolved_ids:
            raise ValueError("weekly resolution is duplicate or lacks its retained issuance")
        expected_bytes = canonical_weekly_rotation_resolution_bytes(
            resolution,
            issuance=resolved_issuance,
        )
        _completed, snapshot_directory = _validate_cohort_source_snapshot(
            project_root,
            resolution.get("source_binding"),
            latest_completed_session=latest_completed_session,
            artifact_label="weekly resolution",
        )
        market_frame = _read_cohort_source_market(
            project_root,
            snapshot_directory,
            artifact_label="weekly resolution",
        )
        source = cast(Mapping[str, object], resolution["source_binding"])
        rebuilt = build_weekly_rotation_resolution(
            resolved_issuance,
            market_frame,
            resolved_at=str(resolution["resolved_at_utc"]),
            source_snapshot_id=str(source["snapshot_id"]),
            source_snapshot_sha256=str(source["snapshot_sha256"]),
            source_retrieved_at=str(source["retrieved_at_utc"]),
        )
        if (
            canonical_weekly_rotation_resolution_bytes(
                rebuilt,
                issuance=resolved_issuance,
            )
            != expected_bytes
        ):
            raise ValueError("weekly resolution does not reproduce from its exact source market")
        resolved_ids.add(issuance_id)


_SHADOW_FACTORS: tuple[dict[str, str], ...] = (
    {"name": "Regular-session relative momentum", "status": "SHADOW_ONLY"},
    {"name": "Overnight gap quality and first-hour retention", "status": "SHADOW_ONLY"},
    {"name": "Sector breadth", "status": "SHADOW_ONLY"},
    {"name": "ETF creation/redemption flow surprise", "status": "SHADOW_ONLY"},
    {"name": "Credit, volatility, and rates regime veto", "status": "SHADOW_ONLY"},
)


def _plan_paper_study(
    project_root: Path,
    market_frame: pd.DataFrame,
    metadata: Mapping[str, object],
    *,
    downloaded: bool,
    resolved_at: datetime,
    run_id: str,
    market_sha256: str,
    prospective_record: Mapping[str, object] | None,
) -> tuple[
    list[dict[str, object]],
    list[tuple[dict[str, object], dict[str, object]]],
    dict[str, object] | None,
]:
    """Plan create-once A+ artifacts and the dashboard view for this refresh."""

    latest_completed = date.fromisoformat(str(metadata["last_completed_session"]))
    retained_issuances, retained_resolutions = load_paper_ledger(project_root)
    _validate_paper_artifacts(
        project_root,
        retained_issuances,
        retained_resolutions,
        latest_completed_session=latest_completed,
    )
    current_refresh_target = None
    if prospective_record is not None:
        target_value = prospective_record.get("target_session")
        target = target_value if isinstance(target_value, Mapping) else {}
        current_refresh_target = date.fromisoformat(str(target["session_date"]))
    retained_view: dict[str, object] | None = None
    if retained_issuances:
        scorecard = build_paper_scorecard(
            retained_issuances,
            retained_resolutions,
            current_refresh_target_session=current_refresh_target,
        )
        current = max(
            retained_issuances,
            key=lambda record: str(
                cast(Mapping[str, object], record.get("target_session", {})).get("session_date", "")
            ),
        )
        retained_view = {
            "schema_version": "mrie.a_plus_paper_live_view.v1",
            "current_issuance": current,
            "scorecard": scorecard,
            "comparison": build_paper_review_item(
                retained_issuances,
                retained_resolutions,
            ),
            "shadow_factors": list(_SHADOW_FACTORS),
            "protocol_path": "docs/MVP_A_PLUS_PAPER_PROTOCOL.md",
            "claim_boundary": (
                "Paper research only. A+ is not perfect or guaranteed, and no result "
                "authorizes cash."
            ),
        }

    issuances = list(retained_issuances)
    resolutions = list(retained_resolutions)
    new_decisions: list[dict[str, object]] = []
    if prospective_record is not None:
        target_value = prospective_record.get("target_session")
        target = target_value if isinstance(target_value, Mapping) else {}
        target_date = date.fromisoformat(str(target["session_date"]))
        existing_targets = {
            date.fromisoformat(
                str(cast(Mapping[str, object], record["target_session"])["session_date"])
            )
            for record in issuances
        }
        if target_date >= PAPER_FIRST_TARGET_SESSION:
            for session in xnys_sessions(PAPER_FIRST_TARGET_SESSION, target_date):
                if session.session_date >= target_date:
                    break
                if session.session_date in existing_targets:
                    continue
                missed = build_paper_operational_miss(
                    session.session_date,
                    recorded_at=resolved_at,
                )
                issuances.append(missed)
                new_decisions.append(missed)
                existing_targets.add(session.session_date)
            if target_date not in existing_targets:
                current = build_paper_issuance(
                    prospective_record,
                    issued_at=resolved_at,
                    prior_decisions=issuances,
                )
                issuances.append(current)
                new_decisions.append(current)

    resolved_ids = {
        str(record.get("paper_issuance_id"))
        for record in resolutions
        if isinstance(record.get("paper_issuance_id"), str)
    }
    planned_resolutions: list[tuple[dict[str, object], dict[str, object]]] = []
    source_is_current = (
        downloaded
        and type(metadata.get("completed_session_lag")) is int
        and metadata.get("completed_session_lag") == 0
        and metadata.get("last_session") == metadata.get("last_completed_session")
    )
    latest_bar = latest_completed
    if source_is_current:
        for issuance in issuances:
            campaign_value = issuance.get("campaign")
            campaign = campaign_value if isinstance(campaign_value, Mapping) else {}
            issuance_id = str(issuance.get("issuance_id") or "")
            exit_value = campaign.get("exit_session")
            if (
                campaign.get("status") != "ELIGIBLE"
                or not issuance_id
                or issuance_id in resolved_ids
                or not isinstance(exit_value, str)
                or date.fromisoformat(exit_value) > latest_bar
            ):
                continue
            resolution = build_paper_resolution(
                issuance,
                market_frame,
                resolved_at=resolved_at,
                source_snapshot_id=run_id,
                source_snapshot_sha256=market_sha256,
                source_retrieved_at=str(metadata["retrieved_at_utc"]),
            )
            planned_resolutions.append((issuance, resolution))
            resolutions.append(resolution)
            resolved_ids.add(issuance_id)

    return new_decisions, planned_resolutions, retained_view


def _weekly_publication_deadline(week_start: date) -> datetime:
    return weekly_rotation_publication_deadline(week_start)


def _plan_daily_hypothesis(
    project_root: Path,
    market_frame: pd.DataFrame,
    metadata: Mapping[str, object],
    analysis: Mapping[str, object],
    *,
    downloaded: bool,
    artifact_time: datetime,
    run_id: str,
    market_sha256: str,
) -> tuple[
    list[dict[str, object]],
    list[tuple[dict[str, object], dict[str, object]]],
    dict[str, object] | None,
]:
    """Plan the separate daily FROM-to-INTO research ledger."""

    issuances, resolutions = load_daily_hypothesis_ledger(project_root)
    retained_view = build_daily_hypothesis_view(issuances, resolutions) if issuances else None
    new_issuances: list[dict[str, object]] = []
    planned_resolutions: list[tuple[dict[str, object], dict[str, object]]] = []
    source_is_current = (
        downloaded
        and type(metadata.get("completed_session_lag")) is int
        and metadata.get("completed_session_lag") == 0
        and metadata.get("last_session") == metadata.get("last_completed_session")
    )
    if not source_is_current:
        return new_issuances, planned_resolutions, retained_view

    latest_completed = date.fromisoformat(str(metadata["last_completed_session"]))
    resolved_ids = {
        str(item.get("daily_issuance_id"))
        for item in resolutions
        if isinstance(item.get("daily_issuance_id"), str)
    }
    for issuance in issuances:
        issuance_id = str(issuance.get("issuance_id") or "")
        target_value = issuance.get("target_session")
        target = target_value if isinstance(target_value, Mapping) else {}
        target_text = target.get("session_date")
        if (
            not issuance_id
            or issuance_id in resolved_ids
            or not isinstance(target_text, str)
            or date.fromisoformat(target_text) > latest_completed
        ):
            continue
        resolution = build_daily_hypothesis_resolution(
            issuance,
            market_frame,
            resolved_at=artifact_time,
            source_snapshot_id=run_id,
            source_snapshot_sha256=market_sha256,
            source_retrieved_at=str(metadata["retrieved_at_utc"]),
        )
        planned_resolutions.append((issuance, resolution))
        resolved_ids.add(issuance_id)

    next_day_value = analysis.get("next_day_hypotheses")
    if not isinstance(next_day_value, Mapping):
        return new_issuances, planned_resolutions, retained_view
    target_value = next_day_value.get("target_session")
    target = target_value if isinstance(target_value, Mapping) else {}
    target_text = target.get("session_date")
    open_text = target.get("open_utc")
    if not isinstance(target_text, str) or not isinstance(open_text, str):
        return new_issuances, planned_resolutions, retained_view
    existing_targets = {
        str(cast(Mapping[str, object], item["target_session"])["session_date"])
        for item in issuances
        if isinstance(item.get("target_session"), Mapping)
    }
    target_open = datetime.fromisoformat(open_text.replace("Z", "+00:00")).astimezone(UTC)
    target_date = date.fromisoformat(target_text)
    if (
        target_date >= DAILY_HYPOTHESIS_FIRST_TARGET
        and target_text not in existing_targets
        and artifact_time < target_open
    ):
        new_issuances.append(
            build_daily_hypothesis_issuance(
                next_day_value,
                issued_at=artifact_time,
                source_snapshot_id=run_id,
                source_snapshot_sha256=market_sha256,
                source_retrieved_at=str(metadata["retrieved_at_utc"]),
            )
        )
    return new_issuances, planned_resolutions, retained_view


def _publish_daily_hypothesis_plans(
    project_root: Path,
    issuances: Sequence[Mapping[str, object]],
    resolution_plans: Sequence[tuple[Mapping[str, object], Mapping[str, object]]],
) -> tuple[list[Path], list[Path]]:
    """Publish daily artifacts create-once and root-read every exact byte set."""

    retained_issuances, retained_resolutions = load_daily_hypothesis_ledger(project_root)
    planned_resolutions = [resolution for _issuance, resolution in resolution_plans]
    build_daily_hypothesis_view(
        [*retained_issuances, *issuances],
        [*retained_resolutions, *planned_resolutions],
    )
    issuance_paths: list[Path] = []
    resolution_paths: list[Path] = []
    for issuance in issuances:
        expected = canonical_daily_hypothesis_issuance_bytes(issuance)
        expected_path = daily_hypothesis_issuance_path(project_root, issuance)
        published = publish_daily_hypothesis_issuance(project_root, issuance)
        if published != expected_path:
            raise ValueError("daily issuance publisher returned an unexpected path")
        loaded, _ = load_daily_hypothesis_ledger(project_root)
        if not any(canonical_daily_hypothesis_issuance_bytes(item) == expected for item in loaded):
            raise ValueError("published daily issuance failed exact readback")
        issuance_paths.append(published)

    for supplied_issuance, resolution in resolution_plans:
        loaded, _ = load_daily_hypothesis_ledger(project_root)
        issuance_id = str(supplied_issuance["issuance_id"])
        retained = next(
            (item for item in loaded if item.get("issuance_id") == issuance_id),
            None,
        )
        if retained is None or canonical_daily_hypothesis_issuance_bytes(
            retained
        ) != canonical_daily_hypothesis_issuance_bytes(supplied_issuance):
            raise ValueError("daily resolution lacks its exact retained issuance")
        expected = canonical_daily_hypothesis_resolution_bytes(resolution, issuance=retained)
        expected_path = daily_hypothesis_resolution_path(
            project_root, resolution, issuance=retained
        )
        published = publish_daily_hypothesis_resolution(project_root, resolution, issuance=retained)
        if published != expected_path:
            raise ValueError("daily resolution publisher returned an unexpected path")
        _, loaded_resolutions = load_daily_hypothesis_ledger(project_root)
        if not any(
            canonical_daily_hypothesis_resolution_bytes(item, issuance=retained) == expected
            for item in loaded_resolutions
            if item.get("daily_issuance_id") == issuance_id
        ):
            raise ValueError("published daily resolution failed exact readback")
        resolution_paths.append(published)
    return issuance_paths, resolution_paths


def _plan_weekly_rotation_game(
    project_root: Path,
    market_frame: pd.DataFrame,
    metadata: Mapping[str, object],
    analysis: Mapping[str, object],
    *,
    downloaded: bool,
    artifact_time: datetime,
    run_id: str,
    market_sha256: str,
) -> tuple[
    list[dict[str, object]],
    list[tuple[dict[str, object], dict[str, object]]],
    dict[str, object] | None,
]:
    """Plan the separate create-once weekly FROM/INTO shadow cohort."""

    latest_completed = date.fromisoformat(str(metadata["last_completed_session"]))
    retained_issuances, retained_resolutions = load_weekly_rotation_ledger(project_root)
    _validate_weekly_rotation_artifacts(
        project_root,
        retained_issuances,
        retained_resolutions,
        latest_completed_session=latest_completed,
    )
    retained_view = (
        build_weekly_rotation_view(retained_issuances, retained_resolutions)
        if retained_issuances
        else None
    )
    if retained_view is not None:
        retained_view["comparison"] = build_weekly_review_item(retained_view)
    issuances = list(retained_issuances)
    resolutions = list(retained_resolutions)
    new_decisions: list[dict[str, object]] = []
    planned_resolutions: list[tuple[dict[str, object], dict[str, object]]] = []
    existing_weeks = {
        date.fromisoformat(str(cast(Mapping[str, object], item["target_week"])["week_start"]))
        for item in issuances
    }
    source_is_current = (
        downloaded
        and type(metadata.get("completed_session_lag")) is int
        and metadata.get("completed_session_lag") == 0
        and metadata.get("last_session") == metadata.get("last_completed_session")
    )
    latest_bar = latest_completed
    target_week = next_week_start(latest_bar)

    # Missing weeks are never backfilled with a hypothesis. Once their deadline
    # has passed they receive an explicit operational-miss record.
    if source_is_current:
        week = WEEKLY_ROTATION_FIRST_TARGET_WEEK
        while week <= target_week:
            if week not in existing_weeks and artifact_time > _weekly_publication_deadline(week):
                missed = build_weekly_rotation_operational_miss(
                    week,
                    recorded_at=artifact_time,
                )
                issuances.append(missed)
                new_decisions.append(missed)
                existing_weeks.add(week)
            week += timedelta(days=7)

    if source_is_current and target_week not in existing_weeks:
        sessions_after_cutoff = xnys_sessions(
            latest_bar + timedelta(days=1),
            target_week + timedelta(days=7),
        )
        cutoff_is_current = not any(
            session.session_date < target_week for session in sessions_after_cutoff
        )
        if cutoff_is_current:
            raw_rankings = analysis.get("current_rankings")
            rankings = (
                [row for row in raw_rankings if isinstance(row, Mapping)]
                if isinstance(raw_rankings, list)
                else []
            )
            current = build_weekly_rotation_issuance(
                rankings,
                issued_at=artifact_time,
                source_snapshot_id=run_id,
                source_snapshot_sha256=market_sha256,
                source_retrieved_at=str(metadata["retrieved_at_utc"]),
                as_of_session=latest_bar,
                target_week_start=target_week,
            )
            issuances.append(current)
            new_decisions.append(current)

    resolved_ids = {
        str(item.get("weekly_issuance_id"))
        for item in resolutions
        if isinstance(item.get("weekly_issuance_id"), str)
    }
    if source_is_current:
        for issuance in issuances:
            decision_value = issuance.get("decision")
            decision = decision_value if isinstance(decision_value, Mapping) else {}
            issuance_id = str(issuance.get("issuance_id") or "")
            target_value = issuance.get("target_week")
            target = target_value if isinstance(target_value, Mapping) else {}
            exit_value = target.get("exit_session")
            exit_session = exit_value if isinstance(exit_value, Mapping) else {}
            exit_date_value = exit_session.get("session_date")
            if (
                decision.get("status") != "PAIR_ISSUED"
                or not issuance_id
                or issuance_id in resolved_ids
                or not isinstance(exit_date_value, str)
                or date.fromisoformat(exit_date_value) > latest_bar
            ):
                continue
            resolution = build_weekly_rotation_resolution(
                issuance,
                market_frame,
                resolved_at=artifact_time,
                source_snapshot_id=run_id,
                source_snapshot_sha256=market_sha256,
                source_retrieved_at=str(metadata["retrieved_at_utc"]),
            )
            resolutions.append(resolution)
            planned_resolutions.append((issuance, resolution))
            resolved_ids.add(issuance_id)

    return new_decisions, planned_resolutions, retained_view


def _readback_paper_artifacts(
    project_root: Path,
    *,
    latest_completed_session: date,
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    issuances, resolutions = load_paper_ledger(project_root)
    _validate_paper_artifacts(
        project_root,
        issuances,
        resolutions,
        latest_completed_session=latest_completed_session,
    )
    return issuances, resolutions


def _readback_weekly_rotation_artifacts(
    project_root: Path,
    *,
    latest_completed_session: date,
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    issuances, resolutions = load_weekly_rotation_ledger(project_root)
    _validate_weekly_rotation_artifacts(
        project_root,
        issuances,
        resolutions,
        latest_completed_session=latest_completed_session,
    )
    return issuances, resolutions


def _publish_paper_plans(
    project_root: Path,
    decisions: Sequence[Mapping[str, object]],
    resolution_plans: Sequence[tuple[Mapping[str, object], Mapping[str, object]]],
    *,
    latest_completed_session: date,
) -> tuple[list[Path], list[Path], Path | None]:
    """Prevalidate, publish dependency-first, and root-read paper plans."""

    retained_issuances, retained_resolutions = _readback_paper_artifacts(
        project_root,
        latest_completed_session=latest_completed_session,
    )
    planned_resolutions = [resolution for _issuance, resolution in resolution_plans]
    _validate_paper_artifacts(
        project_root,
        [*retained_issuances, *decisions],
        [*retained_resolutions, *planned_resolutions],
        latest_completed_session=latest_completed_session,
    )

    decision_paths: list[Path] = []
    resolution_paths: list[Path] = []
    primary_path: Path | None = None
    for decision in decisions:
        expected_bytes = canonical_paper_issuance_bytes(decision)
        expected_path = paper_issuance_artifact_path(project_root, decision)
        published_path = publish_paper_issuance(project_root, decision)
        if published_path != expected_path:
            raise ValueError("paper issuance publisher returned an unexpected path")
        loaded_issuances, _loaded_resolutions = _readback_paper_artifacts(
            project_root,
            latest_completed_session=latest_completed_session,
        )
        if not any(
            canonical_paper_issuance_bytes(item) == expected_bytes for item in loaded_issuances
        ):
            raise ValueError("published paper issuance failed exact ledger readback")
        decision_paths.append(published_path)
        campaign = cast(Mapping[str, object], decision["campaign"])
        if campaign["status"] != "OPERATIONAL_MISS":
            primary_path = published_path

    for supplied_issuance, resolution in resolution_plans:
        loaded_issuances, _loaded_resolutions = _readback_paper_artifacts(
            project_root,
            latest_completed_session=latest_completed_session,
        )
        issuance_id = str(supplied_issuance["issuance_id"])
        retained_issuance = next(
            (item for item in loaded_issuances if item["issuance_id"] == issuance_id),
            None,
        )
        if retained_issuance is None or canonical_paper_issuance_bytes(
            retained_issuance
        ) != canonical_paper_issuance_bytes(supplied_issuance):
            raise ValueError("paper resolution lacks its exact retained issuance")
        expected_bytes = canonical_paper_resolution_bytes(
            resolution,
            issuance=retained_issuance,
        )
        expected_path = paper_resolution_artifact_path(project_root, resolution)
        published_path = publish_paper_resolution(
            project_root,
            resolution,
            issuance=retained_issuance,
        )
        if published_path != expected_path:
            raise ValueError("paper resolution publisher returned an unexpected path")
        _loaded_issuances, loaded_resolutions = _readback_paper_artifacts(
            project_root,
            latest_completed_session=latest_completed_session,
        )
        if not any(
            canonical_paper_resolution_bytes(item, issuance=retained_issuance) == expected_bytes
            for item in loaded_resolutions
            if item.get("paper_issuance_id") == issuance_id
        ):
            raise ValueError("published paper resolution failed exact ledger readback")
        resolution_paths.append(published_path)
    return decision_paths, resolution_paths, primary_path


def _publish_weekly_rotation_plans(
    project_root: Path,
    decisions: Sequence[Mapping[str, object]],
    resolution_plans: Sequence[tuple[Mapping[str, object], Mapping[str, object]]],
    *,
    latest_completed_session: date,
) -> tuple[list[Path], list[Path]]:
    """Prevalidate, publish dependency-first, and root-read weekly plans."""

    retained_issuances, retained_resolutions = _readback_weekly_rotation_artifacts(
        project_root,
        latest_completed_session=latest_completed_session,
    )
    planned_resolutions = [resolution for _issuance, resolution in resolution_plans]
    _validate_weekly_rotation_artifacts(
        project_root,
        [*retained_issuances, *decisions],
        [*retained_resolutions, *planned_resolutions],
        latest_completed_session=latest_completed_session,
    )

    decision_paths: list[Path] = []
    resolution_paths: list[Path] = []
    for decision in decisions:
        expected_bytes = canonical_weekly_rotation_issuance_bytes(decision)
        expected_path = weekly_rotation_issuance_path(project_root, decision)
        published_path = publish_weekly_rotation_issuance(project_root, decision)
        if published_path != expected_path:
            raise ValueError("weekly issuance publisher returned an unexpected path")
        loaded_issuances, _loaded_resolutions = _readback_weekly_rotation_artifacts(
            project_root,
            latest_completed_session=latest_completed_session,
        )
        if not any(
            canonical_weekly_rotation_issuance_bytes(item) == expected_bytes
            for item in loaded_issuances
        ):
            raise ValueError("published weekly issuance failed exact ledger readback")
        decision_paths.append(published_path)

    for supplied_issuance, resolution in resolution_plans:
        loaded_issuances, _loaded_resolutions = _readback_weekly_rotation_artifacts(
            project_root,
            latest_completed_session=latest_completed_session,
        )
        issuance_id = str(supplied_issuance["issuance_id"])
        retained_issuance = next(
            (item for item in loaded_issuances if item["issuance_id"] == issuance_id),
            None,
        )
        if retained_issuance is None or canonical_weekly_rotation_issuance_bytes(
            retained_issuance
        ) != canonical_weekly_rotation_issuance_bytes(supplied_issuance):
            raise ValueError("weekly resolution lacks its exact retained issuance")
        expected_bytes = canonical_weekly_rotation_resolution_bytes(
            resolution,
            issuance=retained_issuance,
        )
        expected_path = weekly_rotation_resolution_path(project_root, resolution)
        published_path = publish_weekly_rotation_resolution(
            project_root,
            resolution,
            issuance=retained_issuance,
        )
        if published_path != expected_path:
            raise ValueError("weekly resolution publisher returned an unexpected path")
        _loaded_issuances, loaded_resolutions = _readback_weekly_rotation_artifacts(
            project_root,
            latest_completed_session=latest_completed_session,
        )
        if not any(
            canonical_weekly_rotation_resolution_bytes(item, issuance=retained_issuance)
            == expected_bytes
            for item in loaded_resolutions
            if item.get("weekly_issuance_id") == issuance_id
        ):
            raise ValueError("published weekly resolution failed exact ledger readback")
        resolution_paths.append(published_path)
    return decision_paths, resolution_paths


def run_refresh(
    root: Path,
    years: int = 3,
    frame: pd.DataFrame | None = None,
    source_metadata: Mapping[str, object] | None = None,
    now: datetime | None = None,
) -> RefreshResult:
    """Fetch, analyze, render, and publish one create-once MVP refresh."""
    project_root = _require_root(root)
    downloaded = frame is None
    if frame is None:
        market_frame, downloaded_metadata = download_public_eod(years=years)
        supplied_metadata: Mapping[str, object] | None = downloaded_metadata
    else:
        market_frame = frame.copy()
        supplied_metadata = source_metadata
    # For a live fetch, capture issuance only after retrieval so the prospective
    # record can truthfully prove retrieved_at <= issued_at. Tests and callers may
    # inject an exact post-retrieval timestamp through ``now``.
    run_time = _require_run_time(now)
    run_id = f"mvp-eod-{run_time:%Y%m%dT%H%M%SZ}"
    market_frame = _canonical_market_frame(market_frame)
    validate_market_frame(market_frame)
    metadata = _source_metadata(
        market_frame,
        years=years,
        run_time=run_time,
        supplied=supplied_metadata,
        downloaded=downloaded,
    )
    metadata["run_id"] = run_id

    analysis_value = analyze_market(market_frame)
    if not isinstance(analysis_value, Mapping):
        raise TypeError("analyze_market must return a mapping")
    analysis, prospective_eligible = _bind_next_day_freshness(
        analysis_value,
        metadata,
        downloaded=downloaded,
    )
    as_of_raw = analysis.get("as_of_date")
    try:
        as_of = date.fromisoformat(str(as_of_raw))
    except ValueError as exc:
        raise ValueError("analysis as_of_date must be an ISO date") from exc
    market_as_of = pd.to_datetime(market_frame["date"]).max().date()
    if as_of != market_as_of:
        raise ValueError("analysis as_of_date does not match the persisted market frame")

    market_csv = market_frame.to_csv(
        index=False,
        date_format="%Y-%m-%d",
        # Seventeen significant digits preserve every finite IEEE-754 binary64
        # value across the canonical CSV write/read boundary.  Prospective
        # resolutions can therefore be reproduced exactly from the hash-bound
        # retained source rather than from an in-memory precursor.
        float_format="%.17g",
        lineterminator="\n",
    )
    market_sha256 = sha256(market_csv.encode("utf-8")).hexdigest().upper()
    prospective_record: dict[str, object] | None = None
    prospective_should_publish = False
    retained_prospective_path: Path | None = None
    artifact_time = run_time
    if prospective_eligible:
        raw_next_day = analysis.get("next_day_hypotheses")
        if isinstance(raw_next_day, Mapping):
            raw_target = raw_next_day.get("target_session")
            target_value = raw_target if isinstance(raw_target, Mapping) else {}
            target_text = str(target_value.get("session_date") or "")
            try:
                candidate_target = date.fromisoformat(target_text)
            except ValueError as exc:
                raise ValueError("prospective current target must be an ISO date") from exc
            if candidate_target.isoformat() != target_text:
                raise ValueError("prospective current target must be a canonical ISO date")
            candidate_path = (
                project_root
                / PROSPECTIVE_ISSUANCE_DIRECTORY
                / f"{candidate_target.isoformat()}.json"
            )
            issuance_time = _require_run_time(now)
            if os.path.lexists(candidate_path):
                retained = _read_canonical_prospective_issuance(
                    candidate_path,
                    project_root,
                    expected_target=candidate_target,
                )
                prospective_record = retained
                retained_prospective_path = candidate_path
            else:
                prospective_record = build_prospective_issuance(
                    raw_next_day,
                    issued_at=issuance_time,
                    source_snapshot_id=run_id,
                    source_snapshot_sha256=market_sha256,
                    source_retrieved_at=str(metadata["retrieved_at_utc"]),
                    last_completed_session=str(metadata["last_completed_session"]),
                    latest_bar_date=str(metadata["last_session"]),
                )
                prospective_should_publish = True
            artifact_time = _require_run_time(now)
            if prospective_should_publish:
                _require_preopen_publication(
                    prospective_record,
                    publication_time=artifact_time,
                )
    (
        prospective_resolution_plan,
        prospective_status_plans,
        prospective_ledger,
    ) = _plan_prospective_ledger(
        project_root,
        market_frame,
        metadata,
        downloaded=downloaded,
        artifact_time=artifact_time,
        run_id=run_id,
        market_sha256=market_sha256,
        prospective_record=prospective_record,
    )
    paper_decision_records, paper_resolution_plans, paper_live_test = _plan_paper_study(
        project_root,
        market_frame,
        metadata,
        downloaded=downloaded,
        resolved_at=artifact_time,
        run_id=run_id,
        market_sha256=market_sha256,
        prospective_record=prospective_record,
    )
    (
        daily_hypothesis_issuance_records,
        daily_hypothesis_resolution_plans,
        daily_hypothesis_view,
    ) = _plan_daily_hypothesis(
        project_root,
        market_frame,
        metadata,
        analysis,
        downloaded=downloaded,
        artifact_time=artifact_time,
        run_id=run_id,
        market_sha256=market_sha256,
    )
    (
        weekly_rotation_decision_records,
        weekly_rotation_resolution_plans,
        weekly_rotation_game,
    ) = _plan_weekly_rotation_game(
        project_root,
        market_frame,
        metadata,
        analysis,
        downloaded=downloaded,
        artifact_time=artifact_time,
        run_id=run_id,
        market_sha256=market_sha256,
    )
    if paper_live_test is not None:
        analysis = dict(analysis)
        analysis["paper_live_test"] = paper_live_test
    if prospective_ledger is not None:
        analysis = dict(analysis)
        analysis["prospective_ledger"] = prospective_ledger
    if weekly_rotation_game is not None:
        analysis = dict(analysis)
        analysis["weekly_rotation_game"] = weekly_rotation_game
    if daily_hypothesis_view is not None:
        analysis = dict(analysis)
        analysis["daily_hypothesis"] = daily_hypothesis_view
        current_value = daily_hypothesis_view.get("current_hypothesis")
        current = current_value if isinstance(current_value, Mapping) else None
        if current is not None:
            decision_value = current.get("decision")
            decision = decision_value if isinstance(decision_value, Mapping) else {}
            into_value = decision.get("into_sector")
            into = into_value if isinstance(into_value, Mapping) else {}
            from_value = decision.get("from_sector")
            from_sector = from_value if isinstance(from_value, Mapping) else {}
            target_text = str(current.get("target_session") or "the next session")
            pair_summary = (
                f"Daily research pair for {target_text}: FROM "
                f"{from_sector.get('symbol', 'n/a')} ({from_sector.get('sector', 'n/a')}) "
                f"INTO {into.get('symbol', 'n/a')} ({into.get('sector', 'n/a')}). "
                "This is scored research; the separate cash-quality gate still controls "
                "whether there is an actionable setup."
            )
            conclusion_value = analysis.get("daily_conclusion")
            if isinstance(conclusion_value, Mapping):
                conclusion = dict(conclusion_value)
                conclusion["next_session_summary"] = pair_summary
                analysis["daily_conclusion"] = conclusion
    daily_review_items: list[Mapping[str, object]] = []
    if daily_hypothesis_view is not None:
        raw_daily_reviews = daily_hypothesis_view.get("comparisons")
        if isinstance(raw_daily_reviews, list):
            daily_review_items = [item for item in raw_daily_reviews if isinstance(item, Mapping)]
    weekly_review = (
        weekly_rotation_game.get("comparison")
        if isinstance(weekly_rotation_game, Mapping)
        else None
    )
    paper_review = (
        paper_live_test.get("comparison") if isinstance(paper_live_test, Mapping) else None
    )
    hypothesis_review = build_hypothesis_review(
        daily_review_items,
        weekly_review if isinstance(weekly_review, Mapping) else None,
        paper_review if isinstance(paper_review, Mapping) else None,
    )
    if hypothesis_review is not None:
        analysis = dict(analysis)
        analysis["hypothesis_review"] = hypothesis_review

    dashboard = render_dashboard(analysis, metadata)
    if not isinstance(dashboard, str) or "<html" not in dashboard.lower():
        raise TypeError("render_dashboard must return a complete HTML string")
    summary = _summary_markdown(analysis, metadata)

    snapshots_root = project_root / "data" / "mvp" / "snapshots"
    reports_root = project_root / "reports" / "mvp"
    snapshot_directory = snapshots_root / run_id
    report_directory = reports_root / run_id
    ensure_governed_directory(snapshots_root, project_root)
    ensure_governed_directory(reports_root, project_root)
    if os.path.lexists(snapshot_directory) or os.path.lexists(report_directory):
        raise FileExistsError(f"MVP refresh {run_id} already exists")

    ensure_governed_directory(snapshot_directory, project_root)
    ensure_governed_directory(report_directory, project_root)

    market_path = snapshot_directory / "market.csv"
    source_path = snapshot_directory / "source.json"
    analysis_path = snapshot_directory / "analysis.json"
    dashboard_path = report_directory / "dashboard.html"
    summary_path = report_directory / "summary.md"
    latest_dashboard_path = reports_root / "market-rotation-dashboard.html"

    _write_text_new(market_path, market_csv, project_root)
    _write_text_new(source_path, _json_text(metadata), project_root)
    _write_text_new(analysis_path, _json_text(analysis), project_root)
    _write_text_new(dashboard_path, dashboard, project_root)
    _write_text_new(summary_path, summary, project_root)
    prospective_path: Path | None = retained_prospective_path
    prospective_resolution_path: Path | None = None
    prospective_status_paths: list[Path] = []
    paper_issuance_path: Path | None = None
    paper_decision_paths: list[Path] = []
    paper_resolution_paths: list[Path] = []
    weekly_rotation_decision_paths: list[Path] = []
    weekly_rotation_resolution_paths: list[Path] = []
    daily_hypothesis_issuance_paths: list[Path] = []
    daily_hypothesis_resolution_paths: list[Path] = []
    retained_issuance_entries = _read_canonical_prospective_issuances(project_root)
    retained_issuance_by_target = {
        _prospective_target_date(issuance): issuance
        for _issuance_path, issuance in retained_issuance_entries
    }
    retained_resolution_entries = _read_canonical_prospective_resolutions(
        project_root,
        retained_issuance_by_target,
    )
    retained_status_entries = _read_canonical_prospective_statuses(project_root)
    retained_paper_issuances, retained_paper_resolutions = _readback_paper_artifacts(
        project_root,
        latest_completed_session=as_of,
    )
    retained_weekly_issuances, retained_weekly_resolutions = _readback_weekly_rotation_artifacts(
        project_root,
        latest_completed_session=as_of,
    )
    retained_daily_issuances, retained_daily_resolutions = load_daily_hypothesis_ledger(
        project_root
    )
    completion = _json_text(
        {
            "run_id": run_id,
            "as_of": as_of.isoformat(),
            "status": "COMPLETE",
            "snapshot_artifacts": ["market.csv", "source.json", "analysis.json"],
            "report_artifacts": ["dashboard.html", "summary.md"],
            "prospective_issuance": None,
            "prospective_resolution": None,
            "prospective_legacy_single_path_semantics": (
                "ALWAYS_NULL__LEDGER_BINDINGS_ARE_AUTHORITATIVE"
            ),
            "prospective_issuance_ledger_bindings": [
                path.relative_to(project_root).as_posix()
                for path, _issuance in retained_issuance_entries
            ],
            "prospective_resolution_ledger_bindings": [
                path.relative_to(project_root).as_posix()
                for path, _resolution in retained_resolution_entries
            ],
            "prospective_issuance_publication_phase": "POST_COMPLETION_CREATE_ONCE",
            "prospective_issuance_planned_count": int(prospective_should_publish),
            "prospective_resolution_publication_phase": "POST_COMPLETION_CREATE_ONCE",
            "prospective_resolution_planned_count": int(prospective_resolution_plan is not None),
            "prospective_statuses": [],
            "prospective_status_ledger_bindings": [
                status_path.relative_to(project_root).as_posix()
                for status_path, _status in retained_status_entries
            ],
            "prospective_status_publication_phase": "POST_COMPLETION_CREATE_ONCE",
            "prospective_status_planned_count": len(prospective_status_plans),
            "paper_issuance": None,
            "paper_decisions": [],
            "paper_resolutions": [],
            "paper_issuance_ledger_bindings": [
                paper_issuance_artifact_path(project_root, issuance)
                .relative_to(project_root)
                .as_posix()
                for issuance in retained_paper_issuances
            ],
            "paper_resolution_ledger_bindings": [
                paper_resolution_artifact_path(project_root, resolution)
                .relative_to(project_root)
                .as_posix()
                for resolution in retained_paper_resolutions
            ],
            "paper_publication_phase": "POST_COMPLETION_CREATE_ONCE",
            "paper_decision_publication_phase": "POST_COMPLETION_CREATE_ONCE",
            "paper_resolution_publication_phase": "POST_COMPLETION_CREATE_ONCE",
            "paper_planned_decision_count": len(paper_decision_records),
            "paper_planned_resolution_count": len(paper_resolution_plans),
            "daily_hypothesis_issuances": [],
            "daily_hypothesis_resolutions": [],
            "daily_hypothesis_issuance_ledger_bindings": [
                daily_hypothesis_issuance_path(project_root, issuance)
                .relative_to(project_root)
                .as_posix()
                for issuance in retained_daily_issuances
            ],
            "daily_hypothesis_resolution_ledger_bindings": [
                daily_hypothesis_resolution_path(
                    project_root,
                    resolution,
                    issuance=next(
                        issuance
                        for issuance in retained_daily_issuances
                        if issuance["issuance_id"] == resolution["daily_issuance_id"]
                    ),
                )
                .relative_to(project_root)
                .as_posix()
                for resolution in retained_daily_resolutions
            ],
            "daily_hypothesis_publication_phase": "POST_COMPLETION_CREATE_ONCE",
            "daily_hypothesis_planned_issuance_count": len(daily_hypothesis_issuance_records),
            "daily_hypothesis_planned_resolution_count": len(daily_hypothesis_resolution_plans),
            "weekly_rotation_decisions": [],
            "weekly_rotation_resolutions": [],
            "weekly_rotation_issuance_ledger_bindings": [
                weekly_rotation_issuance_path(project_root, issuance)
                .relative_to(project_root)
                .as_posix()
                for issuance in retained_weekly_issuances
            ],
            "weekly_rotation_resolution_ledger_bindings": [
                weekly_rotation_resolution_path(project_root, resolution)
                .relative_to(project_root)
                .as_posix()
                for resolution in retained_weekly_resolutions
            ],
            "weekly_rotation_publication_phase": "POST_COMPLETION_CREATE_ONCE",
            "weekly_rotation_decision_publication_phase": "POST_COMPLETION_CREATE_ONCE",
            "weekly_rotation_resolution_publication_phase": "POST_COMPLETION_CREATE_ONCE",
            "weekly_rotation_planned_decision_count": len(weekly_rotation_decision_records),
            "weekly_rotation_planned_resolution_count": len(weekly_rotation_resolution_plans),
        }
    )
    _write_text_new(snapshot_directory / "complete.json", completion, project_root)
    _write_text_new(report_directory / "complete.json", completion, project_root)
    _write_latest_atomic(latest_dashboard_path, dashboard, project_root, run_id)

    completed_result = RefreshResult(
        run_id=run_id,
        as_of=as_of,
        snapshot_directory=snapshot_directory,
        report_directory=report_directory,
        market_path=market_path,
        source_path=source_path,
        analysis_path=analysis_path,
        dashboard_path=dashboard_path,
        summary_path=summary_path,
        latest_dashboard_path=latest_dashboard_path,
        prospective_path=prospective_path,
        prospective_resolution_path=prospective_resolution_path,
        prospective_status_paths=tuple(prospective_status_paths),
        paper_issuance_path=paper_issuance_path,
        paper_decision_paths=tuple(paper_decision_paths),
        paper_resolution_paths=tuple(paper_resolution_paths),
        weekly_rotation_decision_paths=tuple(weekly_rotation_decision_paths),
        weekly_rotation_resolution_paths=tuple(weekly_rotation_resolution_paths),
        daily_hypothesis_issuance_paths=tuple(daily_hypothesis_issuance_paths),
        daily_hypothesis_resolution_paths=tuple(daily_hypothesis_resolution_paths),
    )

    # Prospective, daily, paper, and weekly create-once records bind only to a fully
    # completed source run. Publish them after both completion markers and the
    # latest-dashboard write. The completion record above binds retained files
    # only; planned paths never masquerade as completed publications.
    # If publication succeeds, render one caller-frame successor so the friendly
    # dashboard immediately reflects the retained ledger without another live
    # source contact or a second cohort decision.
    prospective_publication_created = False
    if prospective_record is not None and prospective_should_publish:
        prospective_path = _publish_bound_prospective_issuance(
            project_root,
            prospective_record,
            latest_completed_session=as_of,
        )
        prospective_publication_created = True
    if prospective_resolution_plan is not None:
        resolution_issuance, prospective_resolution = prospective_resolution_plan
        prospective_resolution_path = _publish_bound_prospective_resolution(
            project_root,
            prospective_resolution,
            resolution_issuance,
            latest_completed_session=as_of,
        )
        prospective_publication_created = True
    for status in prospective_status_plans:
        prospective_status_paths.append(_publish_prospective_status(project_root, status))
    if paper_decision_records or paper_resolution_plans:
        (
            paper_decision_paths,
            paper_resolution_paths,
            paper_issuance_path,
        ) = _publish_paper_plans(
            project_root,
            paper_decision_records,
            paper_resolution_plans,
            latest_completed_session=as_of,
        )
    if daily_hypothesis_issuance_records or daily_hypothesis_resolution_plans:
        (
            daily_hypothesis_issuance_paths,
            daily_hypothesis_resolution_paths,
        ) = _publish_daily_hypothesis_plans(
            project_root,
            daily_hypothesis_issuance_records,
            daily_hypothesis_resolution_plans,
        )
    if weekly_rotation_decision_records or weekly_rotation_resolution_plans:
        (
            weekly_rotation_decision_paths,
            weekly_rotation_resolution_paths,
        ) = _publish_weekly_rotation_plans(
            project_root,
            weekly_rotation_decision_records,
            weekly_rotation_resolution_plans,
            latest_completed_session=as_of,
        )
    if (
        not prospective_publication_created
        and not prospective_status_paths
        and not paper_decision_paths
        and not paper_resolution_paths
        and not daily_hypothesis_issuance_paths
        and not daily_hypothesis_resolution_paths
        and not weekly_rotation_decision_paths
        and not weekly_rotation_resolution_paths
    ):
        return completed_result

    successor_metadata = dict(metadata)
    successor_metadata["derived_from_snapshot_id"] = run_id
    successor_metadata["derivation"] = "POST_COMPLETION_LEDGER_DISPLAY_SUCCESSOR"
    successor = run_refresh(
        project_root,
        years=years,
        frame=market_frame,
        source_metadata=successor_metadata,
        now=artifact_time + timedelta(seconds=1),
    )
    return replace(
        successor,
        prospective_path=prospective_path,
        prospective_resolution_path=prospective_resolution_path,
        prospective_status_paths=tuple(prospective_status_paths),
        paper_issuance_path=paper_issuance_path,
        paper_decision_paths=tuple(paper_decision_paths),
        paper_resolution_paths=tuple(paper_resolution_paths),
        weekly_rotation_decision_paths=tuple(weekly_rotation_decision_paths),
        weekly_rotation_resolution_paths=tuple(weekly_rotation_resolution_paths),
        daily_hypothesis_issuance_paths=tuple(daily_hypothesis_issuance_paths),
        daily_hypothesis_resolution_paths=tuple(daily_hypothesis_resolution_paths),
    )
