"""Phase 5 Markdown rotation report tests."""

from __future__ import annotations

import hashlib
import json
import shutil
from datetime import UTC, datetime
from pathlib import Path

import pytest
from typer.testing import CliRunner

from mrie.cli import app
from mrie.errors import MrieError
from mrie.gold.policy import PolicyError, load_phase4_policy
from mrie.gold.publish import build_gold_run
from mrie.report.rotation import (
    REPORT_MANIFEST_VERSION,
    REPORT_VERSION,
    GoldRunData,
    ReportError,
    _inclusive_window_start,
    build_rotation_report,
    load_gold_run,
    render_rotation_report,
)
from mrie.silver.publish import build_silver_snapshot
from mrie.sources.universe import CORE_UNIVERSE_SYMBOLS
from tests.support import create_governed_root
from tests.test_gold import GROWTH, _session_window, _write_synthetic_policy
from tests.test_silver import (
    RAW_SNAPSHOT_ID,
    Clock,
    chart_document,
    publish_synthetic_raw_snapshot,
    synthetic_settings,
)

RUNNER = CliRunner()


@pytest.fixture(scope="module")
def gold_root(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, str]:
    root = create_governed_root(tmp_path_factory.mktemp("report") / "project")
    (root / "requirements.lock").write_bytes(b"synthetic lock\n")
    session_dates = _session_window()
    documents = {
        symbol: chart_document(symbol, session_dates, growth=GROWTH[symbol])
        for symbol in CORE_UNIVERSE_SYMBOLS
    }
    publish_synthetic_raw_snapshot(
        root, symbols=CORE_UNIVERSE_SYMBOLS, session_dates=session_dates, documents=documents
    )
    _write_synthetic_policy(root, session_dates)
    settings = synthetic_settings(root)
    silver = build_silver_snapshot(settings, RAW_SNAPSHOT_ID, code_identity="s", clock=Clock())
    gold = build_gold_run(
        settings, silver.snapshot_id, code_identity="g", clock=Clock(), policy_sha256=None
    )
    return root, gold.run_id


def test_report_renders_every_mandatory_section_deterministically(
    gold_root: tuple[Path, str],
) -> None:
    root, gold_run_id = gold_root
    settings = synthetic_settings(root)
    first = build_rotation_report(
        settings, gold_run_id, code_identity="r", clock=Clock(), policy_sha256=None
    )
    assert first.run_id == "report-rotation-20260906t120000z"
    body = first.report_path.read_text(encoding="utf-8")
    assert hashlib.sha256(body.encode("utf-8")).hexdigest().upper() == first.report_sha256
    assert body.startswith(f"# MRIE Rotation Report — as of {first.as_of_session.isoformat()}")
    for heading in (
        "## Mandatory header",
        "## 1. Credible capital-outflow evidence",
        "## 2. Credible capital-inflow evidence",
        "## 3. Weakening Demand Proxies",
        "## 4. Strengthening Demand Proxies",
        "## 5. Possible contemporaneous transitions",
        "## Leadership table",
        "## Transition ledger",
        "## Cross-asset context",
        "## Breadth sub-score",
        "## Flow sub-score",
        "## Regime and narrative context",
        "## Methodology",
        "## Limitations",
    ):
        assert heading in body, heading
    for required in (
        "**Not a trade recommendation.**",
        "| Data health | `WARN` |",
        "| History basis | `LATEST_REVISED_HISTORY` |",
        "| Licensing | `UNKNOWN` (ADR 0008) |",
        "| Revision sensitivity | untested (single vintage) |",
        "| Claim ceiling | `INFERRED` |",
        "`REVISED_HISTORY_SIMULATION`",
        "`UNSEALED_HISTORICAL_EVIDENCE`",
        "`PUBLICATION_NOT_PROVEN_LINEARIZABLE`",
        "### Research lead: `XLK` (Technology)",
        "Conditions that would weaken or invalidate the thesis",
        "`DATA_INSUFFICIENT` — no governed Observed Flow",
        "`DATA_INSUFFICIENT` — no governed breadth source",
        "`NOT_EVALUATED` under policy v1.",
        "ep-mrie.phase4_baseline.v1-XLK-",
        "| `SPY` (Broad-market benchmark) |",
        "| `XLE` (Energy) |",
    ):
        assert required in body, required
    assert "Generated" not in body
    assert "Persistence run length" in body
    assert "persistence counter 0; zero means no entry or exit streak" in body
    manifest = json.loads(first.manifest_path.read_text(encoding="utf-8"))
    assert manifest["schema_version"] == REPORT_MANIFEST_VERSION
    assert manifest["report_version"] == REPORT_VERSION
    assert manifest["report_sha256"] == first.report_sha256
    assert manifest["gold_run_id"] == gold_run_id
    assert manifest["not_a_trade_recommendation"] is True
    assert manifest["data_health"] == "WARN"
    assert manifest["created_at"] == "2026-09-06T12:00:00+00:00"
    assert manifest["report_path"].startswith("reports/report-rotation-")
    assert hashlib.sha256(first.manifest_path.read_bytes()).hexdigest().upper() == (
        first.manifest_sha256
    )

    second = build_rotation_report(
        settings,
        gold_run_id,
        code_identity="r",
        clock=Clock(datetime(2026, 9, 7, tzinfo=UTC)),
        policy_sha256=None,
    )
    assert second.report_sha256 == first.report_sha256
    assert second.run_id != first.run_id
    with pytest.raises(ReportError, match="already exists"):
        build_rotation_report(
            settings, gold_run_id, code_identity="r", clock=Clock(), policy_sha256=None
        )
    with pytest.raises(ReportError, match="code identity"):
        build_rotation_report(settings, gold_run_id, code_identity="", policy_sha256=None)
    with pytest.raises(PolicyError, match="differ from the pre-registered"):
        build_rotation_report(
            settings, gold_run_id, code_identity="r", clock=Clock(datetime(2026, 9, 8, tzinfo=UTC))
        )
    shutil.rmtree(second.directory)


def test_recent_handoff_window_is_exactly_inclusive() -> None:
    assert _inclusive_window_start(399, 20) == 380
    assert _inclusive_window_start(10, 20) == 0
    with pytest.raises(ValueError, match="positive"):
        _inclusive_window_start(399, 0)


def test_report_refuses_unverified_or_foreign_gold_runs(gold_root: tuple[Path, str]) -> None:
    root, gold_run_id = gold_root
    settings = synthetic_settings(root)
    with pytest.raises(ReportError, match="failed verification"):
        load_gold_run(root, Path("data/gold"), "gold-absent")
    policy, _ = load_phase4_policy(root, expected_sha256=None)
    data = load_gold_run(root, Path("data/gold"), gold_run_id)
    assert data.manifest.run_id == gold_run_id
    empty = GoldRunData(data.manifest, data.manifest_sha256, [], [], [], [], [])
    with pytest.raises(ReportError, match="no states"):
        render_rotation_report(empty, policy)
    escaped = settings.model_copy(
        update={"paths": settings.paths.model_copy(update={"reports": Path("../outside")})}
    )
    with pytest.raises(ReportError, match="reports path is unavailable"):
        build_rotation_report(escaped, gold_run_id, code_identity="r", policy_sha256=None)


def test_report_refuses_a_gold_run_from_another_policy(
    gold_root: tuple[Path, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    root, gold_run_id = gold_root
    settings = synthetic_settings(root)
    policy, _ = load_phase4_policy(root, expected_sha256=None)
    import mrie.report.rotation as rotation_module

    monkeypatch.setattr(
        rotation_module, "load_phase4_policy", lambda *_args, **_kwargs: (policy, "0" * 64)
    )
    with pytest.raises(ReportError, match="different policy identity"):
        build_rotation_report(
            settings,
            gold_run_id,
            code_identity="r",
            clock=Clock(datetime(2026, 9, 9, tzinfo=UTC)),
            policy_sha256=None,
        )


def test_cli_report_rotation(gold_root: tuple[Path, str], monkeypatch: pytest.MonkeyPatch) -> None:
    root, gold_run_id = gold_root
    settings = synthetic_settings(root)
    inspection_modes: list[bool] = []

    def synthetic_loader(
        *,
        explicit: dict[str, object] | None = None,
        inspect_source_storage: bool = True,
    ) -> object:
        inspection_modes.append(inspect_source_storage)
        return settings

    monkeypatch.setattr("mrie.cli.load_settings", synthetic_loader)
    monkeypatch.setattr("mrie.silver.publish.code_identity_from_git", lambda _root: "synthetic")
    import mrie.report.rotation as rotation_module

    real_build = rotation_module.build_rotation_report

    def unpinned_build(*args: object, **kwargs: object) -> object:
        kwargs["policy_sha256"] = None
        kwargs.setdefault("clock", Clock(datetime(2026, 9, 12, tzinfo=UTC)))
        return real_build(*args, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(rotation_module, "build_rotation_report", unpinned_build)
    result = RUNNER.invoke(app, ["report", "rotation", "--gold-run", gold_run_id])
    assert result.exit_code == 0, result.output
    assert "Rotation report complete: run=report-rotation-20260912t000000z" in result.stdout
    again = RUNNER.invoke(app, ["report", "rotation", "--gold-run", gold_run_id])
    assert again.exit_code == 2 and "already exists" in again.stderr
    assert inspection_modes == [False, False]

    def failing_loader(
        *,
        explicit: dict[str, object] | None = None,
        inspect_source_storage: bool = True,
    ) -> object:
        raise MrieError("injected settings failure")

    monkeypatch.setattr("mrie.cli.load_settings", failing_loader)
    assert RUNNER.invoke(app, ["report", "rotation", "--gold-run", "x"]).exit_code == 2
    shutil.rmtree(root / "reports" / "report-rotation-20260912t000000z")
