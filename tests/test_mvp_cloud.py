"""End-to-end Linux refresh with a replayed provider response in an isolated checkout."""

import json
import shutil
import sys
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd  # type: ignore[import-untyped]
import pytest
import yfinance as yf  # type: ignore[import-untyped]
from typer.testing import CliRunner

from mrie import paths
from mrie.cli import app
from mrie.errors import GovernedFileError
from mrie.mvp import data, pipeline
from mrie.mvp.archived_sources import ARCHIVED_SOURCES

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.skipif(sys.platform != "linux", reason="Linux checkout and dashboard publication")
def test_checkout_refresh_replays_provider_and_retains_ledger(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert paths.discover_project_root(ROOT) == ROOT
    for marker in paths.GOVERNED_MARKERS:
        destination = tmp_path / marker
        destination.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(ROOT / marker, destination)
    local = tmp_path / "data/mvp"
    cutoff = datetime(2026, 12, 31, 23, 0, tzinfo=UTC)
    for directory in ("paper", "prospective", "daily_hypotheses/v1", "weekly-rotation"):
        for record in (ROOT / "data/mvp" / directory).glob("*/*.json"):
            # Keep this replay fixed when later live runs append to the ledgers.
            document = json.loads(record.read_text(encoding="utf-8"))
            recorded = document.get("issued_at_utc") or document.get("resolved_at_utc")
            if datetime.fromisoformat(recorded or document["recorded_at_utc"]) > cutoff:
                continue
            copy = local / directory / record.parent.name / record.name
            copy.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(record, copy)
    for snapshot in ARCHIVED_SOURCES:
        shutil.copytree(ROOT / "data/mvp/snapshots" / snapshot, local / "snapshots" / snapshot)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(paths, "AUTHORIZED_ROOT", tmp_path)
    monkeypatch.setattr(data, "_utc_now", lambda: cutoff)
    monkeypatch.setattr(pipeline, "_utc_now", lambda: datetime(2026, 12, 31, 23, 1, tzinfo=UTC))
    frame = pd.read_csv(
        local / "snapshots/mvp-eod-20261231T223158Z/market.csv",
        parse_dates=["date"],
        float_precision="round_trip",
    )
    # Represent retained OHLC on a common adjusted scale, with a unit adjustment ratio.
    bars = frame.rename(
        columns={
            "adjusted_close": "Adj Close",
            "adjusted_open": "Open",
            "adjusted_high": "High",
            "adjusted_low": "Low",
            "volume": "Volume",
        }
    )
    bars["Close"] = bars["Adj Close"]
    response = bars.pivot(
        index="date",
        columns="symbol",
        values=["Adj Close", "Close", "Volume", "Open", "High", "Low"],
    )
    monkeypatch.setattr(yf, "download", lambda **kwargs: response)
    monkeypatch.setattr(yf, "set_tz_cache_location", lambda path: None)
    ledger = local / "prospective/issuances/2027-01-04.json"
    original = ledger.read_bytes()
    result = CliRunner().invoke(app, ["mvp", "refresh", "--json"])
    assert result.exit_code == 0, result.output
    output = json.loads(result.stdout)
    assert output["as_of"] == "2026-12-31"
    assert ledger.read_bytes() == original
    assert Path(output["prospective_issuance"]) == ledger
    assert Path(output["dashboard"]).read_bytes() == Path(output["latest_dashboard"]).read_bytes()
    assert len(json.loads(Path(output["analysis"]).read_text())["current_rankings"]) == 11
    assert (Path(output["dashboard"]).parent / "complete.json").read_bytes() == (
        Path(output["analysis"]).parent / "complete.json"
    ).read_bytes()


def test_archived_replay_rejects_changed_analysis_and_incomplete_report(tmp_path: Path) -> None:
    issuance = json.loads(
        (ROOT / "data/mvp/prospective/issuances/2026-11-27.json").read_text(encoding="utf-8")
    )
    source = issuance["source_binding"]
    run = source["snapshot_id"]
    target = tmp_path / "data/mvp/snapshots" / run
    shutil.copytree(ROOT / "data/mvp/snapshots" / run, target)

    def verify() -> None:
        pipeline._validate_prospective_source_binding(
            tmp_path, source, expected_fields=source.keys(), artifact_label="issuance"
        )

    verify()
    report = tmp_path / "reports/mvp" / run
    assert not report.exists()
    analysis = target / "analysis.json"
    original = analysis.read_bytes()
    analysis.write_bytes(b"{}")
    with pytest.raises(ValueError, match="archived source bundle"):
        verify()
    analysis.write_bytes(original)
    report.mkdir(parents=True)
    with pytest.raises(GovernedFileError, match="Unsafe governed file"):
        verify()
