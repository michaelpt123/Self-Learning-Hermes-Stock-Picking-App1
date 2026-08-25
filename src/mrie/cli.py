"""Checkpoint 1C engineering-foundation command-line interface."""

import json
from pathlib import Path
from typing import Annotated

import typer

from mrie import __version__
from mrie.doctor import render_human, run_doctor
from mrie.errors import DoctorError, MrieError
from mrie.settings import load_settings
from mrie.warehouse import WarehouseStatus, migrate_database, read_database_status

app = typer.Typer(
    add_completion=False,
    help="Market Rotation Intelligence Engine engineering-foundation CLI.",
    no_args_is_help=True,
)
warehouse_app = typer.Typer(
    help="Governed project-local DuckDB migration commands.",
    no_args_is_help=True,
)
app.add_typer(warehouse_app, name="warehouse")


@app.callback()
def root() -> None:
    """Run the MRIE engineering-foundation command group."""


@app.command()
def version() -> None:
    """Print the installed MRIE package version."""
    typer.echo(__version__)


def _warehouse_location() -> tuple[Path, Path]:
    settings = load_settings()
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


@app.command()
def doctor(
    json_output: Annotated[
        bool,
        typer.Option("--json", help="Emit the stable machine-readable report."),
    ] = False,
) -> None:
    """Run read-only engineering-foundation diagnostics."""
    try:
        report = run_doctor()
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
