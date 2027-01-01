"""Checkpoint 1C engineering-foundation command-line interface."""

import json
import sys
from datetime import date
from pathlib import Path
from typing import Annotated

import typer

from mrie import __version__
from mrie.doctor import DoctorAccessMode, render_human, run_doctor
from mrie.errors import DoctorError, MrieError
from mrie.settings import load_settings
from mrie.sources.verification import render_verification, verify_current_raw_inventory
from mrie.warehouse import WarehouseStatus, migrate_database, read_database_status

app = typer.Typer(
    add_completion=False,
    help="Market Rotation Intelligence Engine research and dashboard CLI.",
    no_args_is_help=True,
)
warehouse_app = typer.Typer(
    help="Governed project-local DuckDB migration commands.",
    no_args_is_help=True,
)
source_app = typer.Typer(
    help="Explicit governed market-source acquisition commands.",
    no_args_is_help=True,
)
evidence_app = typer.Typer(
    help="Read-only verification of the admitted raw evidence.",
    no_args_is_help=True,
)
app.add_typer(warehouse_app, name="warehouse")
app.add_typer(source_app, name="source")
silver_app = typer.Typer(
    help="Checkpoint 3D-minimal silver normalization of the admitted raw snapshot.",
    no_args_is_help=True,
)
app.add_typer(evidence_app, name="evidence")
gold_app = typer.Typer(
    help="Phase 4 price/volume-only deterministic baseline (policy mrie.phase4_baseline.v1).",
    no_args_is_help=True,
)
app.add_typer(silver_app, name="silver")
report_app = typer.Typer(
    help="Phase 5 Markdown transition report produced on demand from one gold run.",
    no_args_is_help=True,
)
mvp_app = typer.Typer(
    help="Usable market-rotation MVP: refresh public EOD data and build the dashboard.",
    no_args_is_help=True,
)
app.add_typer(gold_app, name="gold")
app.add_typer(report_app, name="report")
app.add_typer(mvp_app, name="mvp")


@app.callback()
def root() -> None:
    """Run the MRIE engineering-foundation command group."""


@app.command()
def version() -> None:
    """Print the installed MRIE package version."""
    typer.echo(__version__)


def _warehouse_location() -> tuple[Path, Path]:
    settings = load_settings(inspect_source_storage=False)
    return settings.project.authorized_root, settings.paths.database


def _status_payload(status: WarehouseStatus) -> dict[str, object]:
    return {
        "database_path": str(status.database_path),
        "current_version": status.current_version,
        "latest_version": status.latest_version,
        "applied_versions": list(status.applied_versions),
        "pending_versions": list(status.pending_versions),
        "is_current": status.is_current,
    }


def _parse_cutoff(value: str) -> date:
    """Parse the command identity's strict ISO calendar-date representation."""
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise typer.BadParameter(
            "must be an exact YYYY-MM-DD calendar date",
            param_hint="--cutoff",
        ) from exc
    if parsed.isoformat() != value:
        raise typer.BadParameter(
            "must be an exact YYYY-MM-DD calendar date",
            param_hint="--cutoff",
        )
    return parsed


@warehouse_app.command("migrate")
def warehouse_migrate() -> None:
    """Apply pending governed migrations atomically."""
    try:
        root_path, database_path = _warehouse_location()
        applied = migrate_database(database_path, root_path)
        status = read_database_status(database_path, root_path)
    except MrieError as exc:
        typer.echo(f"MRIE warehouse migration failed: {exc}", err=True)
        raise typer.Exit(code=2) from exc
    applied_text = ", ".join(str(version) for version in applied) if applied else "none"
    typer.echo(
        f"Applied migrations: {applied_text}; current version: "
        f"{status.current_version}/{status.latest_version}."
    )


@warehouse_app.command("status")
def warehouse_status_command(
    json_output: Annotated[
        bool,
        typer.Option("--json", help="Emit stable machine-readable migration status."),
    ] = False,
) -> None:
    """Read migration status without creating or changing the warehouse."""
    try:
        root_path, database_path = _warehouse_location()
        status = read_database_status(database_path, root_path)
    except MrieError as exc:
        typer.echo(f"MRIE warehouse status failed: {exc}", err=True)
        raise typer.Exit(code=2) from exc
    payload = _status_payload(status)
    if json_output:
        typer.echo(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        typer.echo(
            f"Warehouse migration version: {status.current_version}/{status.latest_version}; "
            f"current: {'yes' if status.is_current else 'no'}."
        )


@source_app.command("acquire-core")
def source_acquire_core(
    cutoff: Annotated[
        str,
        typer.Option(
            "--cutoff",
            help="Legacy Checkpoint 3B cutoff identity; the command is permanently closed.",
        ),
    ],
    confirm_yahoo_risk: Annotated[
        bool,
        typer.Option(
            "--confirm-yahoo-risk",
            help="Legacy compatibility option; it cannot reopen the consumed command.",
        ),
    ] = False,
) -> None:
    """Refuse the permanently closed Checkpoint 3B acquisition path."""
    del cutoff, confirm_yahoo_risk
    typer.echo(
        "MRIE source acquisition refused: the Checkpoint 3B acquire-core command is "
        "permanently closed; any future live vintage requires its own exact reviewed "
        "launcher and authorization.",
        err=True,
    )
    raise typer.Exit(code=2)


@source_app.command("acquire-vintage")
def source_acquire_vintage(
    mode: Annotated[
        str,
        typer.Option(
            "--mode",
            help=(
                "Execution mode. REHEARSE is offline; RUN requires one exact frozen "
                "IR-R1 runtime authority."
            ),
        ),
    ],
    cutoff: Annotated[
        str,
        typer.Option(
            "--cutoff",
            help="Exact final XNYS session in the synthetic full-overlap window.",
        ),
    ],
    run_id: Annotated[
        str,
        typer.Option("--run-id", help="Stable synthetic acquisition run identity."),
    ],
    destination: Annotated[
        str,
        typer.Option(
            "--destination",
            help=("Initially absent leaf beneath data/synthetic/incremental-rehearsal/."),
        ),
    ],
    json_output: Annotated[
        bool,
        typer.Option("--json", help="Emit a stable secret-free JSON summary."),
    ] = False,
) -> None:
    """Exercise rehearsal or an exact separately frozen IR-R1 incremental vintage."""
    # The ordinary console entry point imports ``mrie.cli`` before command dispatch,
    # so it cannot be the root of trust for live execution.  IR-R1 RUN is available
    # only through the reviewed isolated source-only launcher.
    if mode == "RUN":
        typer.echo(
            "MRIE incremental vintage RUN refused: use the exact reviewed "
            "scripts/ir_r1_run.py source-only launcher.",
            err=True,
        )
        raise typer.Exit(code=2)
    if mode != "REHEARSE":
        typer.echo(
            "MRIE incremental vintage refused: mode must be exactly REHEARSE or RUN.",
            err=True,
        )
        raise typer.Exit(code=2)
    parsed_cutoff = _parse_cutoff(cutoff)
    try:
        settings = load_settings(inspect_source_storage=False)
        from mrie.sources.incremental_rehearsal import (
            IncrementalRehearsalPolicy,
            render_incremental_rehearsal,
            run_incremental_vintage,
        )

        policy = IncrementalRehearsalPolicy(
            read_timeout_seconds=settings.source.read_timeout_seconds,
            max_response_bytes=settings.source.max_response_bytes,
            max_requests_per_minute=settings.source.max_requests_per_minute,
            base_backoff_seconds=settings.source.retry.base_backoff_seconds,
            max_backoff_seconds=settings.source.retry.max_backoff_seconds,
            jitter_seconds=settings.source.retry.jitter_seconds,
        )
        rehearsal_result = run_incremental_vintage(
            mode=mode,
            root=settings.project.authorized_root,
            cutoff=parsed_cutoff,
            run_id=run_id,
            destination=destination,
            policy=policy,
        )
    except MrieError as exc:
        typer.echo(f"MRIE incremental vintage rehearsal failed: {exc}", err=True)
        raise typer.Exit(code=2) from exc
    typer.echo(
        rehearsal_result.to_json()
        if json_output
        else render_incremental_rehearsal(rehearsal_result)
    )


@evidence_app.command("verify")
def evidence_verify(
    json_output: Annotated[
        bool,
        typer.Option("--json", help="Emit the stable machine-readable verification report."),
    ] = False,
) -> None:
    """Re-hash the admitted raw-evidence inventory against its recorded identities."""
    try:
        settings = load_settings()
        report = verify_current_raw_inventory(
            settings.project.authorized_root, settings.source.raw_path
        )
    except MrieError as exc:
        typer.echo(f"MRIE evidence verification failed: {exc}", err=True)
        raise typer.Exit(code=2) from exc
    typer.echo(report.to_json() if json_output else render_verification(report))
    if report.status in {"FAIL", "ABSENT"}:
        raise typer.Exit(code=1)


@silver_app.command("build")
def silver_build(
    snapshot: Annotated[
        str,
        typer.Option("--snapshot", help="Raw snapshot identity to normalize once."),
    ],
) -> None:
    """Normalize one admitted raw snapshot into a create-once silver snapshot."""
    # Lazy import keeps help, version, doctor, and warehouse commands free of the
    # calendar, Parquet, and pandas dependencies that silver normalization needs.
    from mrie.silver.publish import build_silver_snapshot, code_identity_from_git

    try:
        settings = load_settings()
        code_identity = code_identity_from_git(settings.project.authorized_root)
        result = build_silver_snapshot(settings, snapshot, code_identity=code_identity)
    except MrieError as exc:
        typer.echo(f"MRIE silver build failed: {exc}", err=True)
        raise typer.Exit(code=2) from exc
    typer.echo(
        "Silver snapshot complete: "
        f"snapshot={result.snapshot_id}; parent={result.parent_snapshot_id}; "
        f"run={result.run_id}; records={result.record_count}; quality={result.quality_state}; "
        f"partition_sha256={result.partition_sha256}; "
        f"manifest_sha256={result.snapshot_manifest_sha256}."
    )


@silver_app.command("verify")
def silver_verify(
    snapshot: Annotated[
        str,
        typer.Option("--snapshot", help="Raw or silver snapshot identity to re-verify."),
    ],
    json_output: Annotated[
        bool,
        typer.Option("--json", help="Emit the stable machine-readable verification report."),
    ] = False,
) -> None:
    """Re-hash every partition of one silver snapshot against its manifest."""
    from mrie.silver.publish import silver_snapshot_id, verify_silver_snapshot

    try:
        settings = load_settings(inspect_source_storage=False)
    except MrieError as exc:
        typer.echo(f"MRIE silver verification failed: {exc}", err=True)
        raise typer.Exit(code=2) from exc
    identity = snapshot if snapshot.startswith("silver-") else silver_snapshot_id(snapshot)
    report = verify_silver_snapshot(
        settings.project.authorized_root, settings.paths.silver, identity
    )
    if json_output:
        typer.echo(json.dumps(report.as_dict(), indent=2, ensure_ascii=False))
    else:
        typer.echo(
            f"MRIE silver verify: {report.status}; snapshot={report.snapshot_id}; "
            f"partitions={report.partition_count}; records={report.record_count}."
        )
        for finding in report.findings:
            typer.echo(f"[FINDING] {finding}")
    if report.status != "PASS":
        raise typer.Exit(code=1)


@gold_app.command("build")
def gold_build(
    silver: Annotated[
        str,
        typer.Option("--silver", help="Silver snapshot identity to compute the baseline from."),
    ],
) -> None:
    """Compute the frozen Phase 4 baseline from one verified silver snapshot, once."""
    from mrie.gold.publish import build_gold_run
    from mrie.silver.publish import code_identity_from_git

    try:
        settings = load_settings(inspect_source_storage=False)
        code_identity = code_identity_from_git(settings.project.authorized_root)
        result = build_gold_run(settings, silver, code_identity=code_identity)
    except MrieError as exc:
        typer.echo(f"MRIE gold build failed: {exc}", err=True)
        raise typer.Exit(code=2) from exc
    typer.echo(
        "Gold run complete: "
        f"run={result.run_id}; silver={result.silver_snapshot_id}; policy={result.policy_id}; "
        f"sessions={result.session_count}; evaluable={result.evaluable_session_count}; "
        f"episodes={result.episode_count}; handoffs={result.handoff_count}; "
        f"manifest_sha256={result.manifest_sha256}."
    )


@gold_app.command("verify")
def gold_verify(
    run: Annotated[str, typer.Option("--run", help="Gold run identity to re-verify.")],
    json_output: Annotated[
        bool,
        typer.Option("--json", help="Emit the stable machine-readable verification report."),
    ] = False,
) -> None:
    """Re-hash every artifact of one gold run against its manifest."""
    from mrie.gold.publish import verify_gold_run

    try:
        settings = load_settings(inspect_source_storage=False)
    except MrieError as exc:
        typer.echo(f"MRIE gold verification failed: {exc}", err=True)
        raise typer.Exit(code=2) from exc
    report = verify_gold_run(settings.project.authorized_root, settings.paths.gold, run)
    if json_output:
        typer.echo(json.dumps(report.as_dict(), indent=2, ensure_ascii=False))
    else:
        typer.echo(
            f"MRIE gold verify: {report.status}; run={report.run_id}; "
            f"artifacts={report.artifact_count}."
        )
        for finding in report.findings:
            typer.echo(f"[FINDING] {finding}")
    if report.status != "PASS":
        raise typer.Exit(code=1)


@report_app.command("rotation")
def report_rotation(
    gold_run: Annotated[
        str,
        typer.Option("--gold-run", help="Gold run identity to report from."),
    ],
) -> None:
    """Render the Markdown rotation report for one verified gold run, once."""
    from mrie.report.rotation import build_rotation_report
    from mrie.silver.publish import code_identity_from_git

    try:
        settings = load_settings(inspect_source_storage=False)
        code_identity = code_identity_from_git(settings.project.authorized_root)
        result = build_rotation_report(settings, gold_run, code_identity=code_identity)
    except MrieError as exc:
        typer.echo(f"MRIE report failed: {exc}", err=True)
        raise typer.Exit(code=2) from exc
    typer.echo(
        "Rotation report complete: "
        f"run={result.run_id}; gold_run={result.gold_run_id}; as_of={result.as_of_session}; "
        f"report={result.report_path}; report_sha256={result.report_sha256}; "
        f"manifest_sha256={result.manifest_sha256}."
    )


@mvp_app.command("refresh")
def mvp_refresh(
    years: Annotated[
        int,
        typer.Option(
            "--years",
            min=2,
            max=10,
            help="Years of public daily history to retrieve; three is the MVP default.",
        ),
    ] = 3,
    json_output: Annotated[
        bool,
        typer.Option("--json", help="Emit machine-readable result paths."),
    ] = False,
) -> None:
    """Fetch current public EOD data and publish the complete local MVP dashboard."""
    from mrie.mvp.data import MarketDataError
    from mrie.mvp.pipeline import run_refresh
    from mrie.mvp.reporting import publish_refresh_failure_report
    from mrie.paths import discover_project_root, ensure_governed_directory

    try:
        project_root = discover_project_root()
    except MrieError as exc:
        typer.echo(f"MRIE project root unavailable: {exc}", err=True)
        raise typer.Exit(code=2) from exc

    try:
        if sys.platform == "linux":
            import yfinance as yf  # type: ignore[import-untyped]

            cache = project_root / "data/cache/yfinance"
            ensure_governed_directory(cache, project_root)
            yf.set_tz_cache_location(str(cache))
        result = run_refresh(project_root, years=years)
    except (MarketDataError, MrieError, OSError, TypeError, ValueError) as exc:
        typer.echo(f"MRIE MVP refresh failed: {exc}", err=True)
        try:
            failure_report = publish_refresh_failure_report(project_root, exc)
        except Exception as reporting_exc:
            typer.echo(
                "MRIE could not publish the readable failure report: "
                f"{reporting_exc.__class__.__name__}.",
                err=True,
            )
        else:
            typer.echo(f"Failure report: {failure_report.html_path}", err=True)
        raise typer.Exit(code=2) from exc

    payload = {
        "run_id": result.run_id,
        "as_of": result.as_of.isoformat(),
        "dashboard": str(result.dashboard_path),
        "latest_dashboard": str(result.latest_dashboard_path),
        "summary": str(result.summary_path),
        "analysis": str(result.analysis_path),
        "market_data": str(result.market_path),
        "prospective_issuance": (
            None if result.prospective_path is None else str(result.prospective_path)
        ),
    }
    if json_output:
        typer.echo(json.dumps(payload, indent=2, ensure_ascii=False))
        return
    typer.echo(
        "MRIE Market Rotation MVP refresh complete.\n"
        f"As of market session: {result.as_of.isoformat()}\n"
        f"Dashboard: {result.dashboard_path}\n"
        f"Convenient latest dashboard: {result.latest_dashboard_path}\n"
        f"Readable summary: {result.summary_path}\n"
        f"Machine-readable analysis: {result.analysis_path}\n"
        f"Normalized market data: {result.market_path}\n"
        "Prospective paper issuance: "
        + (
            str(result.prospective_path)
            if result.prospective_path is not None
            else "Not issued for this refresh."
        )
    )


@app.command()
def doctor(
    json_output: Annotated[
        bool,
        typer.Option("--json", help="Emit the stable machine-readable report."),
    ] = False,
    offline_no_protected_data: Annotated[
        bool,
        typer.Option(
            "--offline-no-protected-data",
            help=(
                "Do not inspect metadata or contents beneath raw/private evidence; report "
                "those checks as not evaluated."
            ),
        ),
    ] = False,
) -> None:
    """Run read-only engineering-foundation diagnostics."""
    try:
        access_mode = (
            DoctorAccessMode.OFFLINE_NO_PROTECTED_DATA
            if offline_no_protected_data
            else DoctorAccessMode.FULL
        )
        report = run_doctor(access_mode=access_mode)
    except DoctorError as exc:
        typer.echo(f"MRIE doctor internal failure: {exc}", err=True)
        raise typer.Exit(code=2) from exc
    except Exception as exc:
        typer.echo(
            f"MRIE doctor unexpected internal failure ({type(exc).__name__}): {exc}",
            err=True,
        )
        raise typer.Exit(code=2) from exc
    typer.echo(report.to_json() if json_output else render_human(report))
    if report.exit_code:
        raise typer.Exit(code=report.exit_code)


def main() -> None:
    """Invoke the MRIE CLI."""
    app()
