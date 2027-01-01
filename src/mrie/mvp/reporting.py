"""Readable, source-bound reporting for MVP refreshes and paper hypotheses."""

from __future__ import annotations

import json
import re
import uuid
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from html import escape
from pathlib import Path

from mrie.errors import GovernedFileError
from mrie.mvp.data import (
    MarketDataAccessError,
    MarketDataDownloadError,
    MarketDataNormalizationError,
    MarketDataValidationError,
)
from mrie.paths import (
    ensure_governed_directory,
    inspect_regular_file,
    safe_read_text,
    safe_write_new_bytes,
)

FAILURE_REPORT_SCHEMA_VERSION = "mrie.mvp.refresh_failure_report.v1"
HYPOTHESIS_REVIEW_SCHEMA_VERSION = "mrie.mvp.hypothesis_review.v1"
_MAX_ERROR_TEXT = 1_000
_RUN_META_PATTERN = re.compile(r'<meta name="mrie-run-id" content="([^"]+)">')
_URL_PATTERN = re.compile(r"https?://\S+", flags=re.IGNORECASE)


@dataclass(frozen=True, slots=True)
class FailureReportResult:
    """Paths and identity of one immutable refresh-failure report."""

    failure_id: str
    directory: Path
    json_path: Path
    markdown_path: Path
    html_path: Path
    failure_code: str


def _mapping(value: object) -> Mapping[str, object]:
    return value if isinstance(value, Mapping) else {}


def _rows(value: object) -> list[Mapping[str, object]]:
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes, bytearray)):
        return []
    return [row for row in value if isinstance(row, Mapping)]


def _target_date(record: Mapping[str, object]) -> str:
    target = _mapping(record.get("target_session"))
    return str(target.get("session_date") or "")


def _number(value: object) -> float:
    if isinstance(value, bool) or value is None:
        return 0.0
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(str(value))
    except ValueError:
        return 0.0


def _bounded_error(exc: BaseException, root: Path) -> str:
    text = " ".join(str(exc).replace(str(root), "<PROJECT_ROOT>").split())
    text = _URL_PATTERN.sub("<redacted-url>", text)
    return text[:_MAX_ERROR_TEXT] or exc.__class__.__name__


def _failure_guidance(exc: BaseException) -> dict[str, str]:
    """Classify one failure without weakening market-data completeness rules."""

    message = str(exc).lower()
    if isinstance(exc, MarketDataAccessError):
        return {
            "code": "PUBLIC_DATA_ACCESS_DENIED",
            "diagnosis": "The network proxy refused access to Yahoo Finance (HTTP 403).",
            "likely_cause": "The active network policy may exclude the public data hosts.",
            "recommended_fix": (
                "Check HTTPS access to fc.yahoo.com, query1.finance.yahoo.com and "
                "query2.finance.yahoo.com in the running environment before retrying."
            ),
            "retry_guidance": "MANUAL_REVIEW_REQUIRED",
            "publication_state": "NONE_EXPECTED",
        }
    if isinstance(exc, MarketDataDownloadError):
        return {
            "code": "PUBLIC_DATA_DOWNLOAD_FAILED",
            "diagnosis": "The public market-data request did not produce a usable response.",
            "likely_cause": "A transient provider, network, or upstream availability problem.",
            "recommended_fix": (
                "Wait briefly and run one bounded refresh again. If it still fails, retain this "
                "report and wait for the provider; do not substitute partial quotes."
            ),
            "retry_guidance": "BOUNDED_TRANSIENT_RETRY_ELIGIBLE",
            "publication_state": "NONE_EXPECTED",
        }
    if isinstance(exc, MarketDataValidationError) and any(
        token in message
        for token in ("finite", "incomplete", "missing", "latest", "required symbol", "blank")
    ):
        return {
            "code": "PUBLIC_DATA_INCOMPLETE",
            "diagnosis": (
                "The provider response was incomplete or internally inconsistent for the "
                "required same-session market cross-section."
            ),
            "likely_cause": (
                "The provider had not finished publishing or normalizing one or more daily bars."
            ),
            "recommended_fix": (
                "Wait for a complete cross-section and perform one bounded rerun. Keep every "
                "symbol on the same data vintage; never fill missing closes or merge partial runs."
            ),
            "retry_guidance": "WAIT_FOR_COMPLETE_PROVIDER_CROSS_SECTION",
            "publication_state": "NONE_EXPECTED",
        }
    if isinstance(exc, MarketDataNormalizationError):
        return {
            "code": "PUBLIC_DATA_FORMAT_CHANGED",
            "diagnosis": "The provider response no longer matched MRIE's reviewed daily-bar format.",
            "likely_cause": "An upstream schema or column-layout change.",
            "recommended_fix": (
                "Inspect the provider response and update the adapter with tests before rerunning. "
                "Do not relax the validation gate."
            ),
            "retry_guidance": "FIX_CODE_BEFORE_RETRY",
            "publication_state": "NONE_EXPECTED",
        }
    if isinstance(exc, MarketDataValidationError):
        return {
            "code": "DATA_VALIDATION_FAILED",
            "diagnosis": "Downloaded market data violated an MRIE quality requirement.",
            "likely_cause": "An incomplete, stale, duplicated, or structurally invalid daily dataset.",
            "recommended_fix": (
                "Review the named validation failure, preserve the prior trusted report, and "
                "rerun only after the complete dataset satisfies the existing checks."
            ),
            "retry_guidance": "MANUAL_REVIEW_REQUIRED",
            "publication_state": "NONE_EXPECTED",
        }
    if isinstance(exc, FileExistsError):
        return {
            "code": "RUN_ID_COLLISION",
            "diagnosis": "The refresh refused to overwrite an existing immutable run artifact.",
            "likely_cause": "A duplicate run identity or concurrent invocation.",
            "recommended_fix": "Confirm the other attempt finished, then start a fresh invocation.",
            "retry_guidance": "FRESH_INVOCATION_ONLY",
            "publication_state": "NONE_EXPECTED",
        }
    if isinstance(exc, (GovernedFileError, PermissionError)):
        return {
            "code": "PROJECT_BOUNDARY_OR_PUBLICATION_REFUSED",
            "diagnosis": "MRIE could not safely read or publish a required project-local artifact.",
            "likely_cause": "A path, permission, reparse-point, or atomic-publication safeguard refused.",
            "recommended_fix": (
                "Inspect the named project-local path and restore safe write access. Do not bypass "
                "the project boundary or overwrite immutable evidence."
            ),
            "retry_guidance": "MANUAL_REVIEW_REQUIRED",
            "publication_state": "UNCERTAIN",
        }
    if isinstance(exc, TimeoutError):
        return {
            "code": "REFRESH_TIMEOUT",
            "diagnosis": "The refresh exceeded its allowed completion window.",
            "likely_cause": "A stalled provider request or unusually slow local processing.",
            "recommended_fix": "Inspect the attempt log, then use one fresh bounded invocation.",
            "retry_guidance": "MANUAL_REVIEW_REQUIRED",
            "publication_state": "UNCERTAIN",
        }
    if isinstance(exc, ValueError) and "does not reproduce from its" in message:
        return {
            "code": "APPEND_ONLY_PUBLICATION_INVARIANT_FAILED",
            "diagnosis": (
                "MRIE refused to append a source-derived record because rebuilding it from its "
                "retained source did not produce identical canonical content."
            ),
            "likely_cause": (
                "Project code mutated or rebound a source-derived record between analysis and "
                "publication, or the deterministic builder no longer matches the retained source."
            ),
            "recommended_fix": (
                "Do not retry blindly. Repair the deterministic source-to-record path, reproduce "
                "the failure with retained project-local inputs, and pass a regression test before "
                "starting one fresh invocation. Preserve existing ledgers and failure material; do "
                "not overwrite or backfill append-only records."
            ),
            "retry_guidance": "FIX_CODE_AND_VERIFY_BEFORE_FRESH_INVOCATION",
            "publication_state": "APPEND_ONLY_RECORD_REFUSED",
        }
    return {
        "code": "UNCLASSIFIED_REFRESH_FAILURE",
        "diagnosis": "The refresh stopped before it could return a completed result.",
        "likely_cause": "The retained error does not map to a known operational category.",
        "recommended_fix": (
            "Review the technical evidence below, repair and test the cause, then use a fresh "
            "invocation. Preserve the last trusted dashboard until a complete run succeeds."
        ),
        "retry_guidance": "FIX_OR_REVIEW_BEFORE_RETRY",
        "publication_state": "UNCERTAIN",
    }


def _last_trusted_dashboard(root: Path) -> dict[str, object]:
    path = root / "reports" / "mvp" / "market-rotation-dashboard.html"
    if inspect_regular_file(path, root, required=False) is None:
        return {"available": False, "path": str(path), "run_id": None}
    text = safe_read_text(path, root, required=True) or ""
    match = _RUN_META_PATTERN.search(text)
    return {
        "available": True,
        "path": str(path),
        "run_id": None if match is None else match.group(1),
    }


def _failure_markdown(report: Mapping[str, object]) -> str:
    trusted = _mapping(report.get("last_trusted_analysis"))
    return "\n".join(
        [
            "# MRIE refresh failure report",
            "",
            f"**What happened:** {report['diagnosis']}",
            "",
            f"**Why it likely happened:** {report['likely_cause']}",
            "",
            "## What MRIE protected",
            "",
            "- The failed attempt was not scored as a market hypothesis.",
            "- Partial or mixed-vintage market data were not substituted or imputed.",
            "- No brokerage action, trade, or cash deployment was authorized.",
            "",
            "## Recommended fix",
            "",
            str(report["recommended_fix"]),
            "",
            f"- Retry classification: `{report['retry_guidance']}`",
            f"- Publication state: `{report['publication_state']}`",
            "",
            "## Last trusted analysis",
            "",
            f"- Available: {trusted.get('available')}",
            f"- Run: {trusted.get('run_id') or 'Not identified'}",
            f"- Dashboard: {trusted.get('path')}",
            "",
            "## Technical evidence",
            "",
            f"- Failure ID: `{report['failure_id']}`",
            f"- Failed at: `{report['failed_at_utc']}`",
            f"- Stage: `{report['stage']}`",
            f"- Code: `{report['failure_code']}`",
            f"- Exception: `{report['exception_type']}`",
            f"- Message: `{report['message']}`",
            "",
            "Research and decision support only. Demand/flow inferences remain proxies, not actual "
            "fund-flow measurements.",
            "",
        ]
    )


def _failure_html(report: Mapping[str, object]) -> str:
    trusted = _mapping(report.get("last_trusted_analysis"))
    trusted_link = (
        '<a href="../../market-rotation-dashboard.html">Open the last trusted dashboard</a>'
        if trusted.get("available")
        else "No trusted dashboard was found."
    )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>MRIE refresh failure</title><style>
body{{margin:0;background:#08171d;color:#e6f0ed;font:16px/1.55 system-ui,sans-serif}}
main{{width:min(900px,calc(100% - 32px));margin:32px auto 64px}}h1,h2{{font-family:Georgia,serif}}
.status{{display:inline-block;padding:6px 10px;border:1px solid #f07d73;border-radius:999px;color:#ff9d94;font-weight:700}}
.card{{margin:18px 0;padding:20px;border:1px solid #29434a;border-radius:14px;background:#10252c}}
dt{{color:#92aaa7}}dd{{margin:4px 0 12px}}a{{color:#65d8e8}}code{{color:#ffc66d;overflow-wrap:anywhere}}
</style></head><body><main><span class="status">REFRESH FAILED — NOT SCORED</span>
<h1>MRIE stopped safely</h1><section class="card"><h2>What happened</h2><p>{escape(str(report["diagnosis"]))}</p>
<h2>Why it likely happened</h2><p>{escape(str(report["likely_cause"]))}</p></section>
<section class="card"><h2>Recommended fix</h2><p>{escape(str(report["recommended_fix"]))}</p>
<p><strong>Retry:</strong> {escape(str(report["retry_guidance"]))}</p></section>
<section class="card"><h2>What MRIE protected</h2><ul><li>No partial or mixed-vintage dataset was scored.</li>
<li>The failure was not counted as a win or loss.</li><li>No trade or cash action was authorized.</li></ul></section>
<section class="card"><h2>Last trusted analysis</h2><p>{trusted_link}</p>
<p>Trusted run: <code>{escape(str(trusted.get("run_id") or "Not identified"))}</code></p></section>
<section class="card"><h2>Technical evidence</h2><dl><dt>Failure ID</dt><dd><code>{escape(str(report["failure_id"]))}</code></dd>
<dt>Time</dt><dd>{escape(str(report["failed_at_utc"]))}</dd><dt>Stage</dt><dd>{escape(str(report["stage"]))}</dd>
<dt>Code</dt><dd><code>{escape(str(report["failure_code"]))}</code></dd><dt>Exception</dt><dd>{escape(str(report["exception_type"]))}</dd>
<dt>Message</dt><dd>{escape(str(report["message"]))}</dd><dt>Publication state</dt><dd>{escape(str(report["publication_state"]))}</dd></dl></section>
<p>Research and decision support only. Demand/flow inferences are proxies, not actual fund flows.</p>
</main></body></html>"""


def publish_refresh_failure_report(
    root: Path,
    exc: BaseException,
    *,
    stage: str = "MVP_REFRESH",
    failed_at: datetime | None = None,
) -> FailureReportResult:
    """Publish one immutable JSON, Markdown, and HTML failure report."""

    instant = failed_at or datetime.now(UTC)
    if instant.tzinfo is None:
        raise ValueError("failed_at must be timezone-aware")
    instant = instant.astimezone(UTC)
    suffix = uuid.uuid4().hex[:8]
    failure_id = f"mvp-failure-{instant:%Y%m%dT%H%M%S%fZ}-{suffix}"
    guidance = _failure_guidance(exc)
    report: dict[str, object] = {
        "schema_version": FAILURE_REPORT_SCHEMA_VERSION,
        "failure_id": failure_id,
        "failed_at_utc": instant.isoformat().replace("+00:00", "Z"),
        "stage": stage,
        "status": "FAILED_NOT_SCORED",
        "failure_code": guidance["code"],
        "exception_type": exc.__class__.__name__,
        "message": _bounded_error(exc, root),
        "diagnosis": guidance["diagnosis"],
        "likely_cause": guidance["likely_cause"],
        "recommended_fix": guidance["recommended_fix"],
        "retry_guidance": guidance["retry_guidance"],
        "publication_state": guidance["publication_state"],
        "last_trusted_analysis": _last_trusted_dashboard(root),
        "safeguards": {
            "partial_data_imputation": False,
            "mixed_vintage_merge": False,
            "directional_score_created": False,
            "brokerage_or_trade_action": False,
        },
        "claim_boundary": (
            "Operational diagnosis only. This failure is not a market outcome, trade signal, or "
            "cash authorization."
        ),
    }
    json_payload = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode("utf-8")
    markdown_payload = _failure_markdown(report).encode("utf-8")
    html_payload = _failure_html(report).encode("utf-8")
    directory = ensure_governed_directory(
        root / "reports" / "mvp" / "failures" / failure_id,
        root,
    )
    json_path = safe_write_new_bytes(directory / "failure-report.json", json_payload, root)
    markdown_path = safe_write_new_bytes(directory / "failure-report.md", markdown_payload, root)
    html_path = safe_write_new_bytes(directory / "failure-report.html", html_payload, root)
    return FailureReportResult(
        failure_id=failure_id,
        directory=directory,
        json_path=json_path,
        markdown_path=markdown_path,
        html_path=html_path,
        failure_code=guidance["code"],
    )


def _daily_item(
    issuance: Mapping[str, object],
    resolution: Mapping[str, object] | None,
) -> dict[str, object]:
    headline = _mapping(issuance.get("headline"))
    confidence = _mapping(headline.get("confidence"))
    symbol = headline.get("target_symbol")
    sector = headline.get("target_sector")
    scenario = str(headline.get("scenario") or "MIXED_OR_FLAT")
    target = _target_date(issuance)
    directional = str(headline.get("status")) != "NO_CLEAR_SETUP"
    expected = (
        f"{symbol} ({sector}) would resolve {scenario.lower().replace('_', ' ')} versus its "
        "frozen reference and SPY."
        if directional
        else "No sector passed the evidence gate, so MRIE explicitly abstained."
    )
    evaluation = _mapping(None if resolution is None else resolution.get("evaluation"))
    if resolution is None:
        verdict = "PENDING"
        observed = f"The {target} close has not been retained as an eligible resolution yet."
    elif not evaluation.get("accuracy_eligible"):
        verdict = "ABSTENTION — UNSCORED"
        observed = "The target session completed; the declared abstention remained unscored."
    else:
        verdict = "WIN" if evaluation.get("success") is True else "LOSS"
        observed = (
            f"Observed {str(evaluation.get('observed_scenario') or 'unknown').lower().replace('_', ' ')}; "
            f"sector return {_number(evaluation.get('absolute_return_pct')):+.2f}% and "
            f"relative return vs SPY {_number(evaluation.get('relative_return_pct')):+.2f}%."
        )
    return {
        "study": "DAILY NEXT-SESSION",
        "target": target,
        "measurement_window": f"Prior completed close to {target} adjusted close",
        "hypothesis": expected,
        "why": confidence.get("reason") or "Deterministic evidence gate.",
        "observed": observed,
        "verdict": verdict,
        "metrics": {
            "issued_scenario": scenario,
            "observed_scenario": evaluation.get("observed_scenario"),
            "absolute_return_pct": evaluation.get("absolute_return_pct"),
            "relative_return_pct": evaluation.get("relative_return_pct"),
        },
        "issuance_id": issuance.get("issuance_id"),
        "resolution_id": None if resolution is None else resolution.get("resolution_id"),
        "scoring_note": ("Abstentions and operational misses never enter directional accuracy."),
    }


def build_daily_review_items(
    issuances: Sequence[Mapping[str, object]],
    resolutions: Sequence[Mapping[str, object]],
) -> list[dict[str, object]]:
    """Join retained daily issuances to retained resolutions without hindsight."""

    if not issuances:
        return []
    issuance_by_id = {str(item.get("issuance_id")): item for item in issuances}
    resolution_by_id: dict[str, Mapping[str, object]] = {}
    for resolution in resolutions:
        binding = _mapping(resolution.get("issuance_binding"))
        issuance_id = str(binding.get("issuance_id") or "")
        if issuance_id in issuance_by_id:
            resolution_by_id[issuance_id] = resolution
    ordered = sorted(issuances, key=_target_date)
    settled = [item for item in ordered if str(item.get("issuance_id")) in resolution_by_id]
    pending = [item for item in ordered if str(item.get("issuance_id")) not in resolution_by_id]
    result: list[dict[str, object]] = []
    if settled:
        item = settled[-1]
        result.append(_daily_item(item, resolution_by_id[str(item.get("issuance_id"))]))
    if pending:
        result.append(_daily_item(pending[-1], None))
    return result


def build_paper_review_item(
    issuances: Sequence[Mapping[str, object]],
    resolutions: Sequence[Mapping[str, object]],
) -> dict[str, object] | None:
    """Choose the active eligible A+ campaign before a newer abstention."""

    if not issuances:
        return None
    resolution_by_id = {
        str(item.get("paper_issuance_id")): item
        for item in resolutions
        if item.get("paper_issuance_id")
    }

    def target(item: Mapping[str, object]) -> str:
        return _target_date(item)

    eligible = [
        item for item in issuances if _mapping(item.get("campaign")).get("status") == "ELIGIBLE"
    ]
    unresolved = [item for item in eligible if str(item.get("issuance_id")) not in resolution_by_id]
    selected_issuance = max(unresolved or eligible or list(issuances), key=target)
    campaign = _mapping(selected_issuance.get("campaign"))
    candidate = _mapping(campaign.get("selected_candidate"))
    issuance_id = str(selected_issuance.get("issuance_id") or "")
    resolution = resolution_by_id.get(issuance_id)
    symbol = candidate.get("symbol")
    sector = candidate.get("sector")
    if campaign.get("status") != "ELIGIBLE":
        hypothesis = "No six-of-six A+ candidate qualified; the paper protocol abstained."
        observed = "No paper position was opened and no win or loss is scored."
        verdict = "ABSTENTION — UNSCORED"
    elif resolution is None:
        hypothesis = f"Paper-test {symbol} ({sector}) for the fixed five-session window."
        observed = f"Pending the declared exit-session close on {campaign.get('exit_session')}."
        verdict = "PENDING"
    else:
        outcome = _mapping(resolution.get("outcome"))
        hypothesis = f"Paper-test {symbol} ({sector}) for the fixed five-session window."
        observed = (
            f"Gross {_number(outcome.get('gross_return_pct')):+.2f}%, net after assumed "
            f"friction {_number(outcome.get('net_return_pct')):+.2f}%, SPY "
            f"{_number(outcome.get('spy_return_pct')):+.2f}%, relative "
            f"{_number(outcome.get('relative_gross_vs_spy_pct')):+.2f}%."
        )
        verdict = str(outcome.get("primary_result") or "NOT SCORED")
    outcome = _mapping(None if resolution is None else resolution.get("outcome"))
    return {
        "study": "A+ FIVE-SESSION PAPER TEST",
        "target": campaign.get("entry_session") or target(selected_issuance),
        "measurement_window": (
            f"{campaign.get('entry_session') or 'n/a'} open to "
            f"{campaign.get('exit_session') or 'n/a'} close"
        ),
        "hypothesis": hypothesis,
        "why": campaign.get("reason") or "Frozen A+ evidence protocol.",
        "observed": observed,
        "verdict": verdict,
        "metrics": {
            "gross_return_pct": outcome.get("gross_return_pct"),
            "net_return_pct": outcome.get("net_return_pct"),
            "spy_return_pct": outcome.get("spy_return_pct"),
            "relative_gross_vs_spy_pct": outcome.get("relative_gross_vs_spy_pct"),
            "maximum_favorable_excursion_pct": outcome.get("maximum_favorable_excursion_pct"),
        },
        "issuance_id": selected_issuance.get("issuance_id"),
        "resolution_id": None if resolution is None else resolution.get("resolution_id"),
        "scoring_note": "A pending campaign receives no interim score; an abstention is not a win.",
    }


def build_weekly_review_item(view: Mapping[str, object] | None) -> dict[str, object] | None:
    """Select the active weekly pair, otherwise the latest retained weekly result."""

    if not isinstance(view, Mapping):
        return None
    weeks = _rows(view.get("weeks"))
    if not weeks:
        return None
    pending = [
        row
        for row in weeks
        if row.get("decision_status") == "PAIR_ISSUED" and row.get("outcome_status") == "PENDING"
    ]
    row = max(pending or weeks, key=lambda item: str(item.get("week_start") or ""))
    from_sector = _mapping(row.get("from_sector"))
    into_sector = _mapping(row.get("into_sector"))
    verdict = str(row.get("outcome_status") or "NOT SCORABLE").replace("_", " ")
    returns = _mapping(row.get("returns"))
    score = _mapping(row.get("rotation_score"))
    if verdict == "PENDING":
        observed = f"Pending the declared week-end close on {row.get('week_end')}."
    elif returns:
        into_return = _mapping(returns.get("into_sector")).get("gross_return_pct")
        from_return = _mapping(returns.get("from_sector")).get("gross_return_pct")
        spy_return = _mapping(returns.get("spy")).get("gross_return_pct")
        observed = (
            f"INTO {_number(into_return):+.2f}%, FROM {_number(from_return):+.2f}%, "
            f"SPY {_number(spy_return):+.2f}%; {score.get('total_points')} of 3 conditions met."
        )
    else:
        observed = "No eligible weekly pair was available to score."
    return {
        "study": "WEEKLY FROM / INTO ROTATION",
        "target": f"{row.get('week_start')} to {row.get('week_end')}",
        "measurement_window": "First adjusted open to fifth adjusted close",
        "hypothesis": (
            f"Rotation from {from_sector.get('symbol') or 'n/a'} "
            f"({from_sector.get('sector') or 'n/a'}) into {into_sector.get('symbol') or 'n/a'} "
            f"({into_sector.get('sector') or 'n/a'})."
        ),
        "why": row.get("reason") or "Frozen weekly deterministic pair selection.",
        "observed": observed,
        "verdict": verdict,
        "metrics": {
            "points": score.get("total_points"),
            "maximum_points": score.get("maximum_points"),
            "into_minus_from_pct": score.get("into_minus_from_pct"),
            "into_minus_spy_pct": score.get("into_minus_spy_pct"),
            "from_minus_spy_pct": score.get("from_minus_spy_pct"),
            "point_results": score.get("point_results"),
        },
        "issuance_id": row.get("issuance_id"),
        "resolution_id": row.get("resolution_id"),
        "scoring_note": "The weekly result is not scored until the frozen horizon is complete.",
    }


def build_hypothesis_review(
    daily_items: Sequence[Mapping[str, object]],
    weekly_item: Mapping[str, object] | None,
    paper_item: Mapping[str, object] | None,
) -> dict[str, object] | None:
    """Combine source-bound study comparisons for the readable success report."""

    items = [dict(item) for item in daily_items]
    if weekly_item is not None:
        items.append(dict(weekly_item))
    if paper_item is not None:
        items.append(dict(paper_item))
    if not items:
        return None
    return {
        "schema_version": HYPOTHESIS_REVIEW_SCHEMA_VERSION,
        "title": "Hypothesis vs what happened",
        "items": items,
        "claim_boundary": (
            "Results reproduce immutable paper records. Pending items are unscored; abstentions and "
            "operational misses are never wins. Demand/flow language remains a proxy."
        ),
    }
