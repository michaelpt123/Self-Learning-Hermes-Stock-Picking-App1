"""Deterministic Markdown rotation report from one verified Phase 4 gold run.

The report body depends only on the gold artifacts and the frozen policy, so regenerating
it from the same run reproduces the same bytes; generation time lives in the manifest.
"""

from __future__ import annotations

import hashlib
import json
import os
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Final

from mrie.errors import GovernedFileError, MrieError, PathContainmentError
from mrie.gold.manifests import GOLD_MANIFEST_NAME, MANIFEST_DIRECTORY_NAME, GoldRunManifest
from mrie.gold.manifests import load_gold_manifest as _load_gold_manifest
from mrie.gold.policy import PHASE4_POLICY_V1_SHA256, Phase4Policy, load_phase4_policy
from mrie.gold.publish import read_table, verify_gold_run
from mrie.paths import (
    ensure_governed_directory,
    resolve_project_path,
    safe_read_bytes,
    safe_write_new_bytes,
    validate_project_root,
)
from mrie.settings import Settings

REPORT_VERSION: Final[str] = "mrie.report.rotation.v1"
REPORT_MANIFEST_VERSION: Final[str] = "mrie.report_manifest.v1"
REPORT_FILE_NAME: Final[str] = "rotation_report.md"
REPORT_MANIFEST_NAME: Final[str] = "manifest.json"
COMMAND_PREFIX: Final[str] = "mrie report rotation"
RECENT_HANDOFF_SESSIONS: Final[int] = 20
SECTOR_NAMES: Final[dict[str, str]] = {
    "XLK": "Technology",
    "XLF": "Financials",
    "XLI": "Industrials",
    "XLE": "Energy",
    "XLV": "Health Care",
    "XLY": "Consumer Discretionary",
    "XLP": "Consumer Staples",
    "XLU": "Utilities",
    "XLB": "Materials",
    "XLRE": "Real Estate",
    "XLC": "Communication Services",
    "SPY": "Broad-market benchmark",
    "QQQ": "Growth and technology concentration",
    "IWM": "U.S. small-cap participation",
    "GDX": "Gold-miner equity behavior",
    "GLD": "Gold behavior",
    "TLT": "Long-duration U.S. Treasury behavior",
    "HYG": "High-yield credit behavior",
    "UUP": "U.S. dollar behavior",
}


class ReportError(MrieError):
    """Raised when the rotation report cannot be produced from verified inputs."""


@dataclass(frozen=True, slots=True)
class GoldRunData:
    """Verified gold artifacts loaded for rendering."""

    manifest: GoldRunManifest
    manifest_sha256: str
    measures: list[dict[str, object]]
    ranks: list[dict[str, object]]
    states: list[dict[str, object]]
    episodes: list[dict[str, object]]
    handoffs: list[dict[str, object]]


@dataclass(frozen=True, slots=True)
class ReportResult:
    """Identities of one published report run."""

    run_id: str
    directory: Path
    report_path: Path
    report_sha256: str
    report_byte_count: int
    manifest_path: Path
    manifest_sha256: str
    as_of_session: date
    gold_run_id: str


def load_gold_run(root: Path, gold_path: Path, run_id: str) -> GoldRunData:
    """Verify one gold run by hash and load its artifacts."""
    verification = verify_gold_run(root, gold_path, run_id)
    if verification.status != "PASS":
        raise ReportError(
            f"Gold run {run_id} failed verification: " + "; ".join(verification.findings)
        )
    directory = resolve_project_path(gold_path, root) / run_id
    manifest, manifest_sha256 = _load_gold_manifest(
        directory / MANIFEST_DIRECTORY_NAME / GOLD_MANIFEST_NAME, root
    )
    payloads: dict[str, bytes] = {}
    for artifact in manifest.artifacts:
        try:
            payloads[artifact.kind] = safe_read_bytes(
                resolve_project_path(artifact.path, root, require_exists=True), root
            )
        except (GovernedFileError, OSError, PathContainmentError) as exc:
            raise ReportError(f"Gold artifact {artifact.path} could not be read.") from exc
    return GoldRunData(
        manifest=manifest,
        manifest_sha256=manifest_sha256,
        measures=read_table(payloads["measures"]).to_pylist(),
        ranks=read_table(payloads["ranks"]).to_pylist(),
        states=read_table(payloads["states"]).to_pylist(),
        episodes=json.loads(payloads["episodes"].decode("utf-8")),
        handoffs=json.loads(payloads["handoffs"].decode("utf-8")),
    )


def _fmt(value: object, digits: int = 4) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, float):
        return f"{value:.{digits}f}"
    return str(value)


def _table(headers: list[str], rows: Iterable[list[str]]) -> list[str]:
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    lines.extend("| " + " | ".join(row) + " |" for row in rows)
    return lines


def _measure_index(
    measures: list[dict[str, object]], session_index: int
) -> dict[tuple[str, str, int | None], dict[str, object]]:
    return {
        (str(row["symbol"]), str(row["measure"]), _as_optional_int(row["lookback"])): row
        for row in measures
        if row["session_index"] == session_index
    }


def _as_optional_int(value: object) -> int | None:
    return None if value is None else int(str(value))


def _measure_value(
    index: dict[tuple[str, str, int | None], dict[str, object]],
    symbol: str,
    measure: str,
    lookback: int | None,
) -> str:
    row = index.get((symbol, measure, lookback))
    if row is None:
        return "n/a"
    if row["status"] != "OK":
        return str(row["status"])
    if measure == "volume.participation_confirms":
        return "yes" if row["value"] == 1.0 else "no"
    return _fmt(row["value"])


def _sector_row(
    symbol: str,
    state: dict[str, object],
    index: dict[tuple[str, str, int | None], dict[str, object]],
    lookbacks: tuple[int, ...],
) -> list[str]:
    return [
        f"`{symbol}` ({SECTOR_NAMES.get(symbol, 'sector')})",
        _fmt(state["rank"]),
        _fmt(state["composite"]),
        *[
            _measure_value(index, symbol, "relative_strength.log", lookback)
            for lookback in lookbacks
        ],
        _measure_value(index, symbol, "volume.participation", 20),
        _measure_value(index, symbol, "volume.participation_confirms", 20),
        str(state["reported_state"]),
        _fmt(state["run_length"]),
        _fmt(state["confirmed_session_date"]),
        str(state["claim_label"]),
    ]


def _inclusive_window_start(last_index: int, session_count: int) -> int:
    """Return the first index in an inclusive trailing-session window."""
    if session_count < 1:
        raise ValueError("session count must be positive")
    return max(0, last_index - session_count + 1)


def _lead_block(
    symbol: str,
    state: dict[str, object],
    index: dict[tuple[str, str, int | None], dict[str, object]],
    policy: Phase4Policy,
    as_of: date,
) -> list[str]:
    participation = index.get((symbol, "volume.participation", 20))
    confirms = (
        participation is not None
        and participation["status"] == "OK"
        and (
            float(str(participation["value"]))
            >= policy.measures.volume_participation.confirmation_threshold
        )
    )
    conflicting = (
        "volume participation is at or above its trailing median (confirming)"
        if confirms
        else "volume participation is below its trailing median or unavailable (conflicting)"
    )
    reason = (
        f"composite relative-strength rank {state['rank']} at the as-of session with reported state "
        f"`{state['reported_state']}` (persistence counter {state['run_length']}; zero means no "
        "entry or exit streak is currently accumulating)"
    )
    return [
        f"### Research lead: `{symbol}` ({SECTOR_NAMES.get(symbol, 'sector')})",
        "",
        f"- Sector ETF and as-of session: `{symbol}`, {as_of.isoformat()} (decision 21:00 America/New_York).",
        "- Supporting components and lookbacks: relative strength versus `SPY` over 20, 60, and 120 "
        "sessions (equal-weighted composite of cross-sectional z-scores); volume participation "
        "(20-session mean ÷ 120-session median).",
        f"- Confirming and conflicting evidence: {conflicting}.",
        "- Data-quality status and missing components: data health `WARN`; breadth, Observed Flow, "
        "and Estimated Flow `DATA_INSUFFICIENT`; regime and narrative `NOT_EVALUATED`.",
        "- Confidence and governing claim label: `INFERRED` (single revised-history vintage; "
        "availability inferred).",
        f"- Why it merits research attention now: {reason}.",
        "- Conditions that would weaken or invalidate the thesis: composite rank falling to 6 or "
        "worse for five consecutive sessions triggers exit under the frozen policy; a second "
        "governed vintage that revises adjusted closes; any invalidation condition in "
        "`PHASE_4_SPECIFICATION.md` §10.",
        "- This is a research lead, not a trade recommendation and not a buy, sell, hold, sizing, "
        "entry, exit, target, or stop instruction.",
        "",
    ]


def render_rotation_report(data: GoldRunData, policy: Phase4Policy) -> str:
    """Render the deterministic Markdown body for one gold run."""
    manifest = data.manifest
    if not data.states:
        raise ReportError("The gold run contains no states to report.")
    last_index = max(int(str(row["session_index"])) for row in data.states)
    as_of_states = {
        str(row["symbol"]): row for row in data.states if row["session_index"] == last_index
    }
    if not as_of_states:
        raise ReportError("The gold run contains no states to report.")
    as_of = next(iter(as_of_states.values()))["session_date"]
    if type(as_of) is not date:
        raise ReportError("The as-of session date is not an exact date.")
    decision_time = next(iter(as_of_states.values()))["decision_time"]
    index = _measure_index(data.measures, last_index)
    lookbacks = policy.measures.lookbacks_sessions
    sectors = policy.universe.ranked_sectors
    classification = policy.report_classification
    ordered_by_rank = sorted(
        sectors,
        key=lambda symbol: (int(str(as_of_states[symbol]["rank"] or 99)), sectors.index(symbol)),
    )
    strengthening = [
        symbol
        for symbol in ordered_by_rank
        if as_of_states[symbol]["reported_state"] in classification.strengthening_states
        or (
            as_of_states[symbol]["rank"] is not None
            and int(str(as_of_states[symbol]["rank"])) <= classification.strengthening_rank_max
        )
    ]
    weakening = [
        symbol
        for symbol in reversed(ordered_by_rank)
        if as_of_states[symbol]["reported_state"] in classification.weakening_states
        or (
            as_of_states[symbol]["rank"] is not None
            and int(str(as_of_states[symbol]["rank"])) >= classification.weakening_rank_min
        )
    ]
    columns = [
        "Sector",
        "Rank",
        "Composite",
        *[f"RS {lookback}" for lookback in lookbacks],
        "Vol. participation",
        "Vol. confirms",
        "State",
        "Persistence run length",
        "Confirmed",
        "Claim",
    ]
    labels = ", ".join(f"`{label}`" for label in manifest.admission_labels)

    lines: list[str] = [
        f"# MRIE Rotation Report — as of {as_of.isoformat()}",
        "",
        "**Not a trade recommendation.** Every item below is a governed research lead derived from "
        "price and volume Demand Proxies only. Nothing here is a buy, sell, hold, sizing, entry, "
        "exit, target, or stop instruction, and no statement claims that dollars moved between sectors.",
        "",
        "## Mandatory header",
        "",
        *_table(
            ["Field", "Value"],
            [
                ["Market date (as-of session)", as_of.isoformat()],
                ["Simulated decision time", _fmt(decision_time)],
                ["Data cutoff", manifest.data_cutoff_at.isoformat()],
                ["Decision-eligible", manifest.decision_eligible_at.isoformat()],
                ["Data health", "`WARN`"],
                ["History basis", "`LATEST_REVISED_HISTORY`"],
                ["Licensing", "`UNKNOWN` (ADR 0008)"],
                ["Revision sensitivity", "untested (single vintage)"],
                ["Availability basis", f"`{manifest.availability_basis}`"],
                ["Claim ceiling", f"`{manifest.claim_ceiling}`"],
                ["Admission labels", labels],
                ["Policy", f"`{manifest.policy_id}` (SHA-256 `{manifest.policy_sha256}`)"],
                ["Gold run", f"`{manifest.run_id}` (manifest SHA-256 `{data.manifest_sha256}`)"],
                [
                    "Silver snapshot",
                    f"`{manifest.silver_snapshot_id}` (`{manifest.silver_manifest_sha256}`)",
                ],
                [
                    "Raw snapshot",
                    f"`{manifest.raw_snapshot_id}` (`{manifest.raw_snapshot_manifest_sha256}`)",
                ],
                ["Code identity", f"`{manifest.code_identity}`"],
                [
                    "Sessions",
                    f"{manifest.session_count} ({manifest.evaluable_session_count} evaluable; warm-up {manifest.first_evaluable_session_index})",
                ],
                [
                    "Incomplete evidence",
                    "breadth `DATA_INSUFFICIENT`; Observed Flow `DATA_INSUFFICIENT`; Estimated Flow "
                    "`DATA_INSUFFICIENT`; regime context `NOT_EVALUATED`; narrative `NOT_EVALUATED`; "
                    "capital gains `CAPITAL_GAINS_DATA_INSUFFICIENT`",
                ],
                ["Report version", f"`{REPORT_VERSION}`"],
            ],
        ),
        "",
        "## 1. Credible capital-outflow evidence",
        "",
        "`DATA_INSUFFICIENT` — no governed Observed Flow or Estimated Flow source is admitted "
        "(Checkpoint 3C and any flow source remain unauthorized). Nothing in this report measures "
        "dollar flow.",
        "",
        "## 2. Credible capital-inflow evidence",
        "",
        "`DATA_INSUFFICIENT` — see section 1.",
        "",
        "## 3. Weakening Demand Proxies",
        "",
        f"Sectors whose reported state is one of {', '.join(f'`{s}`' for s in classification.weakening_states)} "
        f"or whose composite rank is {classification.weakening_rank_min} or worse at the as-of session, "
        "ordered from weakest rank.",
        "",
        *(
            _table(columns, [_sector_row(s, as_of_states[s], index, lookbacks) for s in weakening])
            if weakening
            else ["No sector meets the weakening rule at the as-of session."]
        ),
        "",
        "## 4. Strengthening Demand Proxies",
        "",
        f"Sectors whose reported state is one of {', '.join(f'`{s}`' for s in classification.strengthening_states)} "
        f"or whose composite rank is {classification.strengthening_rank_max} or better at the as-of session, "
        "ordered by rank.",
        "",
        *(
            _table(
                columns, [_sector_row(s, as_of_states[s], index, lookbacks) for s in strengthening]
            )
            if strengthening
            else ["No sector meets the strengthening rule at the as-of session."]
        ),
        "",
    ]
    for symbol in strengthening:
        lines.extend(_lead_block(symbol, as_of_states[symbol], index, policy, as_of))

    recent_cutoff = _inclusive_window_start(last_index, RECENT_HANDOFF_SESSIONS)
    episode_index = {str(item["episode_id"]): item for item in data.episodes}
    session_by_date = {
        str(row["session_date"]): int(str(row["session_index"]))
        for row in data.states
        if row["symbol"] == sectors[0]
    }
    recent = [
        item
        for item in data.handoffs
        if session_by_date.get(
            str(episode_index[str(item["successor_episode_id"])]["confirmed_session_date"]), -1
        )
        >= recent_cutoff
    ]
    lines += [
        "## 5. Possible contemporaneous transitions",
        "",
        f"Handoffs whose successor confirmed within the last {RECENT_HANDOFF_SESSIONS} sessions. A handoff "
        "records timing overlap and lag between one sector's weakening or exit and another's "
        "confirmation; it never asserts that the same dollars moved.",
        "",
        *(
            _table(
                [
                    "Predecessor",
                    "Successor",
                    "Reference",
                    "Gap (sessions)",
                    "Overlap",
                    "Lag",
                    "Successor VP at confirmation",
                    "Claim",
                ],
                [
                    [
                        f"`{item['predecessor_symbol']}` ({episode_index[str(item['predecessor_episode_id'])]['end_session_date']})",
                        f"`{item['successor_symbol']}` ({episode_index[str(item['successor_episode_id'])]['confirmed_session_date']})",
                        str(item["predecessor_reference"]),
                        _fmt(item["reference_gap_sessions"]),
                        _fmt(item["overlap_sessions"]),
                        _fmt(item["lag_sessions"]),
                        _fmt(item["successor_volume_participation_at_confirmation"]),
                        str(item["claim_label"]),
                    ]
                    for item in recent
                ],
            )
            if recent
            else ["No handoff confirmed within the recent window."]
        ),
        "",
        "## Leadership table (all ranked sectors at the as-of session)",
        "",
        *_table(
            columns, [_sector_row(s, as_of_states[s], index, lookbacks) for s in ordered_by_rank]
        ),
        "",
        "## Transition ledger (every leadership episode under the frozen policy)",
        "",
        *(
            _table(
                [
                    "Episode",
                    "Sector",
                    "First observed",
                    "Confirmed",
                    "End",
                    "Sessions",
                    "Termination",
                    "Sector log return",
                    "SPY-relative log return",
                    "Mean vol. participation",
                    "Claim",
                ],
                [
                    [
                        f"`{item['episode_id']}`",
                        f"`{item['symbol']}`",
                        str(item["first_observed_session_date"]),
                        str(item["confirmed_session_date"]),
                        str(item["end_session_date"]),
                        _fmt(item["duration_sessions"]),
                        str(item["termination_reason"]),
                        _fmt(item["sector_log_return"]),
                        _fmt(item["benchmark_relative_log_return"]),
                        _fmt(item["mean_volume_participation"]),
                        str(item["claim_label"]),
                    ]
                    for item in data.episodes
                ],
            )
            if data.episodes
            else ["No leadership episode was confirmed under the frozen policy."]
        ),
        "",
        f"All handoffs in the run: {len(data.handoffs)} (see `handoffs.json` in the gold run).",
        "",
        "## Cross-asset context (not ranked, no leadership state)",
        "",
        *_table(
            [
                "Instrument",
                *[f"Log return {lookback}" for lookback in lookbacks],
                "Vol. participation",
            ],
            [
                [
                    f"`{symbol}` ({SECTOR_NAMES.get(symbol, 'context')})",
                    *[
                        _measure_value(index, symbol, "return.log", lookback)
                        for lookback in lookbacks
                    ],
                    _measure_value(index, symbol, "volume.participation", 20),
                ]
                for symbol in (policy.universe.benchmark, *policy.universe.context_instruments)
            ],
        ),
        "",
        "## Breadth sub-score",
        "",
        "`DATA_INSUFFICIENT` — no governed breadth source is admitted; this is not converted to zero or neutral.",
        "",
        "## Flow sub-score",
        "",
        "`DATA_INSUFFICIENT` — Observed Flow and Estimated Flow are absent and are never substituted by Demand Proxies.",
        "",
        "## Regime and narrative context",
        "",
        "`NOT_EVALUATED` under policy v1.",
        "",
        "## Methodology (frozen policy `mrie.phase4_baseline.v1`)",
        "",
        "- Inputs: `price.adjusted_close` (`TOTAL_RETURN_ADJUSTED`, `LATEST_REVISED_HISTORY`) and `volume.shares` from the silver snapshot; feature lag zero; decision 21:00 America/New_York on each session using closes through that session.",
        f"- Log return over L sessions: ln(P[T]) - ln(P[T-L]); relative strength: sector log return minus `SPY` log return; lookbacks {', '.join(str(lookback) for lookback in lookbacks)}.",
        "- Cross-sectional z-scores across the 11 ranked sectors (sample standard deviation; zero dispersion → 0); composite = equal-weighted mean of the three z-scores; rank 1 = strongest; ties by universe order.",
        f"- Volume participation: mean volume over the last {policy.measures.volume_participation.numerator_sessions} sessions ÷ median over the last {policy.measures.volume_participation.denominator_sessions}; confirmation at {policy.measures.volume_participation.confirmation_threshold}; reported beside, never inside, the composite.",
        f"- Leadership: entry rank ≤ {policy.leadership.entry_rank_max} sustained {policy.leadership.persistence_sessions} sessions; exit rank ≥ {policy.leadership.exit_rank_min} sustained {policy.leadership.persistence_sessions} sessions; ranks between are a hysteresis band; co-leadership within {policy.leadership.co_leadership_band_standard_deviations} standard deviations of the top leading composite; warm-up `NOT_EVALUATED`; gaps reset persistence and never terminate an episode.",
        f"- Handoff window: {policy.handoffs.window_sessions} sessions. Episode performance is the sector's log return from confirmation close to end close and the same minus `SPY`.",
        "",
        "## Limitations",
        "",
        "- Single revised-history vintage: `availability_time` equals the one retrieval time, so every state is a revised-history simulation and no `VERIFIED` point-in-time claim is made; revision sensitivity is untested until a second governed vintage exists.",
        "- Provider licensing is `UNKNOWN` under ADR 0008; the report is project-local research and is not redistributed.",
        "- The raw snapshot was not proven linearizable at publication (`PUBLICATION_NOT_PROVEN_LINEARIZABLE`) and is `UNSEALED_HISTORICAL_EVIDENCE`.",
        "- Breadth and flow evidence are absent; price and volume are Demand Proxies and do not measure dollar flow.",
        "- Produced on demand from frozen inputs; the SHA-256 of this file is recorded in `manifest.json` beside it.",
        "",
    ]
    return "\n".join(lines)


def build_rotation_report(
    settings: Settings,
    gold_run_id: str,
    *,
    code_identity: str,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
    policy_sha256: str | None = PHASE4_POLICY_V1_SHA256,
) -> ReportResult:
    """Render and publish one report run create-once under ``reports/<run_id>/``."""
    if not code_identity or len(code_identity) > 255:
        raise ReportError("Report code identity is invalid.")
    try:
        root = validate_project_root(settings.project.authorized_root)
        reports_root = resolve_project_path(settings.paths.reports, root)
    except MrieError as exc:
        raise ReportError("The governed reports path is unavailable.") from exc
    policy, policy_digest = load_phase4_policy(root, expected_sha256=policy_sha256)
    data = load_gold_run(root, settings.paths.gold, gold_run_id)
    if data.manifest.policy_sha256 != policy_digest or data.manifest.policy_id != policy.policy.id:
        raise ReportError("The gold run was computed under a different policy identity.")
    body = render_rotation_report(data, policy)
    started_at = clock().astimezone(UTC)
    run_id = f"report-rotation-{started_at:%Y%m%dt%H%M%S}z"
    directory = reports_root / run_id
    if os.path.lexists(directory):
        raise ReportError(f"Report run {run_id} already exists.")
    try:
        ensure_governed_directory(directory, root)
    except (GovernedFileError, OSError, PathContainmentError) as exc:
        raise ReportError("Cannot create the report directory.") from exc
    report_bytes = body.encode("utf-8")
    report_path = directory / REPORT_FILE_NAME
    try:
        safe_write_new_bytes(report_path, report_bytes, root)
    except (GovernedFileError, OSError, PathContainmentError) as exc:
        raise ReportError("Cannot write the rotation report.") from exc
    report_sha256 = hashlib.sha256(report_bytes).hexdigest().upper()
    as_of = max(row["session_date"] for row in data.states if type(row["session_date"]) is date)
    manifest = {
        "schema_version": REPORT_MANIFEST_VERSION,
        "report_version": REPORT_VERSION,
        "run_id": run_id,
        "command_identity": f"{COMMAND_PREFIX} --gold-run {gold_run_id}",
        "gold_run_id": gold_run_id,
        "gold_manifest_sha256": data.manifest_sha256,
        "silver_snapshot_id": data.manifest.silver_snapshot_id,
        "silver_manifest_sha256": data.manifest.silver_manifest_sha256,
        "raw_snapshot_id": data.manifest.raw_snapshot_id,
        "raw_snapshot_manifest_sha256": data.manifest.raw_snapshot_manifest_sha256,
        "policy_id": policy.policy.id,
        "policy_sha256": policy_digest,
        "experiment_id": policy.policy.experiment_id,
        "code_identity": code_identity,
        "configuration_fingerprint": settings.fingerprint(),
        "as_of_session": as_of.isoformat(),
        "data_cutoff_at": data.manifest.data_cutoff_at.isoformat(),
        "decision_eligible_at": data.manifest.decision_eligible_at.isoformat(),
        "data_health": "WARN",
        "admission_labels": list(data.manifest.admission_labels),
        "claim_ceiling": data.manifest.claim_ceiling,
        "availability_basis": data.manifest.availability_basis,
        "report_path": report_path.relative_to(root).as_posix(),
        "report_sha256": report_sha256,
        "report_byte_count": len(report_bytes),
        "not_a_trade_recommendation": True,
        "created_at": started_at.isoformat(),
    }
    manifest_bytes = json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=False).encode(
        "utf-8"
    )
    manifest_path = directory / REPORT_MANIFEST_NAME
    try:
        safe_write_new_bytes(manifest_path, manifest_bytes, root)
    except (GovernedFileError, OSError, PathContainmentError) as exc:
        raise ReportError("Cannot write the report manifest.") from exc
    return ReportResult(
        run_id=run_id,
        directory=directory,
        report_path=report_path,
        report_sha256=report_sha256,
        report_byte_count=len(report_bytes),
        manifest_path=manifest_path,
        manifest_sha256=hashlib.sha256(manifest_bytes).hexdigest().upper(),
        as_of_session=as_of,
        gold_run_id=gold_run_id,
    )
