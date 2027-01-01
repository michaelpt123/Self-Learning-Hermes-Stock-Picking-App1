"""CLI coverage for the one-command market-rotation MVP refresh."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from types import SimpleNamespace

from typer.testing import CliRunner

from mrie.cli import app
from mrie.mvp.data import MarketDataDownloadError
from mrie.mvp.pipeline import RefreshResult

RUNNER = CliRunner()


def _result(root: Path) -> RefreshResult:
    run_id = "mvp-eod-20261125T200000Z"
    snapshot = root / "data/mvp/snapshots" / run_id
    report = root / "reports/mvp" / run_id
    return RefreshResult(
        run_id=run_id,
        as_of=date(2026, 11, 24),
        snapshot_directory=snapshot,
        report_directory=report,
        market_path=snapshot / "market.csv",
        source_path=snapshot / "source.json",
        analysis_path=snapshot / "analysis.json",
        dashboard_path=report / "dashboard.html",
        summary_path=report / "summary.md",
        latest_dashboard_path=root / "reports/mvp/market-rotation-dashboard.html",
    )


def test_mvp_refresh_cli_reports_human_and_json_results(monkeypatch: object) -> None:
    from pytest import MonkeyPatch

    assert isinstance(monkeypatch, MonkeyPatch)
    expected = _result(Path(r"C:\Projects\Market Rotation Intelligence Engine"))
    calls: list[tuple[Path, int]] = []

    def fake_refresh(root: Path, years: int = 3) -> RefreshResult:
        calls.append((root, years))
        return expected

    monkeypatch.setattr("mrie.mvp.pipeline.run_refresh", fake_refresh)
    human = RUNNER.invoke(app, ["mvp", "refresh", "--years", "4"])
    assert human.exit_code == 0, human.output
    assert "MVP refresh complete" in human.stdout
    assert "2026-11-24" in human.stdout
    assert str(expected.latest_dashboard_path) in human.stdout

    machine = RUNNER.invoke(app, ["mvp", "refresh", "--json"])
    assert machine.exit_code == 0, machine.output
    payload = json.loads(machine.stdout)
    assert payload["run_id"] == expected.run_id
    assert payload["as_of"] == "2026-11-24"
    assert calls[0][1] == 4 and calls[1][1] == 3


def test_mvp_refresh_cli_explains_data_failure(monkeypatch: object) -> None:
    from pytest import MonkeyPatch

    assert isinstance(monkeypatch, MonkeyPatch)

    def fail_refresh(_root: Path, years: int = 3) -> RefreshResult:
        del years
        raise MarketDataDownloadError("public provider unavailable")

    monkeypatch.setattr("mrie.mvp.pipeline.run_refresh", fail_refresh)
    failure_path = Path(r"C:\Projects\Market Rotation Intelligence Engine\reports\mvp\failures\test\failure-report.html")
    monkeypatch.setattr(
        "mrie.mvp.reporting.publish_refresh_failure_report",
        lambda *_args, **_kwargs: SimpleNamespace(html_path=failure_path),
    )
    result = RUNNER.invoke(app, ["mvp", "refresh"])
    assert result.exit_code == 2
    assert "public provider unavailable" in result.stderr
    assert f"Failure report: {failure_path}" in result.stderr
