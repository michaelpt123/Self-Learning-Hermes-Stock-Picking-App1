"""Checkpoint 1B command-line interface."""

from typing import Annotated

import typer

from mrie import __version__
from mrie.doctor import render_human, run_doctor
from mrie.errors import DoctorError

app = typer.Typer(
    add_completion=False,
    help="Market Rotation Intelligence Engine engineering-foundation CLI.",
    no_args_is_help=True,
)


@app.callback()
def root() -> None:
    """Run the MRIE engineering-foundation command group."""


@app.command()
def version() -> None:
    """Print the installed MRIE package version."""
    typer.echo(__version__)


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
