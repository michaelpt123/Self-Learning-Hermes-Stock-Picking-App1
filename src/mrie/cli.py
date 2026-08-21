"""Checkpoint 1A command-line interface."""

import typer

from mrie import __version__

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


def main() -> None:
    """Invoke the MRIE CLI."""
    app()
