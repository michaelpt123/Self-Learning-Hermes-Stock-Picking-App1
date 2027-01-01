"""Verify XNYS refresh timing and the scheduler's post-launch freshness check."""

from __future__ import annotations

import json
from datetime import UTC, date, datetime
from pathlib import Path
from unittest.mock import Mock

import pytest

from mrie.mvp import schedule
from mrie.mvp.config import ALL_SYMBOLS


@pytest.mark.parametrize(
    ("now", "expected"),
    [
        # Spring DST changes the UTC deadline over the weekend.
        ("2026-03-06T20:30:00Z", None),
        ("2026-03-06T21:30:00Z", date(2026, 3, 6)),
        ("2026-03-09T20:29:59Z", None),
        ("2026-03-09T20:30:00Z", date(2026, 3, 9)),
        # The refresh window ends at midnight in New York.
        ("2026-07-16T03:59:59Z", date(2026, 7, 15)),
        ("2026-07-16T04:00:00Z", None),
        ("2026-11-25T21:29:59Z", None),
        ("2026-11-25T21:30:00Z", date(2026, 11, 25)),
        ("2026-11-26T04:59:59Z", date(2026, 11, 25)),
        ("2026-11-26T05:00:00Z", None),
        # Thanksgiving, Black Friday's early close, then Saturday.
        ("2026-11-26T22:00:00Z", None),
        ("2026-11-27T13:29:59-05:00", None),
        ("2026-11-27T13:30:00-05:00", date(2026, 11, 27)),
        ("2026-11-28T22:00:00Z", None),
    ],
)
def test_target_session_uses_exchange_clock(now: str, expected: date | None) -> None:
    assert schedule.target_session(datetime.fromisoformat(now)) == expected


@pytest.mark.parametrize(
    ("now", "expected"),
    [
        ("2026-11-26T22:00:00Z", date(2026, 11, 25)),
        ("2026-11-27T17:59:59Z", date(2026, 11, 25)),
        ("2026-11-27T18:01:00Z", date(2026, 11, 27)),
        ("2026-11-29T03:00:00Z", date(2026, 11, 27)),
    ],
)
def test_verify_now_uses_last_completed_session(now: str, expected: date) -> None:
    assert schedule.target_session(datetime.fromisoformat(now), verify_now=True) == expected


def test_rejects_naive_clock() -> None:
    with pytest.raises(ValueError):
        schedule.target_session(datetime(2026, 11, 25, 17))


DUE = datetime(2026, 11, 25, 22, tzinfo=UTC)
HOLIDAY = datetime(2026, 11, 26, 22, tzinfo=UTC)


@pytest.mark.parametrize("now", [HOLIDAY, DUE.replace(hour=19), DUE])
def test_run_skips_closed_early_or_current_session(
    monkeypatch: pytest.MonkeyPatch, now: datetime
) -> None:
    current = Mock(return_value=True)
    launch = Mock()
    monkeypatch.setattr(schedule, "_current", current)
    monkeypatch.setattr(schedule, "_launch", launch)

    assert schedule.run(now) == 0
    launch.assert_not_called()
    if now == DUE:
        current.assert_called_once_with(DUE.date())
    else:
        current.assert_not_called()


@pytest.mark.parametrize("verify_now", [False, True])
@pytest.mark.parametrize("fresh_after", [False, True])
def test_run_requires_current_report_after_launch(
    monkeypatch: pytest.MonkeyPatch, verify_now: bool, fresh_after: bool
) -> None:
    launch = Mock(return_value=0)
    checked_after: list[date] = []

    def current(target: date) -> bool:
        assert target == DUE.date()
        if launch.called:
            checked_after.append(target)
            return fresh_after
        # Force verification even when a holiday's latest report is current.
        return verify_now

    monkeypatch.setattr(schedule, "_current", current)
    monkeypatch.setattr(schedule, "_launch", launch)
    result = schedule.run(HOLIDAY if verify_now else DUE, verify_now=verify_now)

    launch.assert_called_once_with()
    assert checked_after == [DUE.date()]
    assert (result == 0) is fresh_after


def test_run_propagates_launcher_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    launch = Mock(return_value=75)
    monkeypatch.setattr(schedule, "_current", lambda _target: False)
    monkeypatch.setattr(schedule, "_launch", launch)

    assert schedule.run(DUE) == 75
    launch.assert_called_once_with()


@pytest.fixture
def published_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    """Build a minimal completed local report and its matching snapshot."""
    monkeypatch.setattr(schedule, "AUTHORIZED_ROOT", tmp_path)
    run_id = "mvp-eod-20261125T220000Z"
    day = DUE.date().isoformat()
    snapshot = tmp_path / "data/mvp/snapshots" / run_id
    report = tmp_path / "reports/mvp" / run_id
    snapshot.mkdir(parents=True)
    report.mkdir(parents=True)
    html = (
        f'<meta name="mrie-run-id" content="{run_id}">'
        f"<span>Market data through</span><strong>{day}</strong>"
    )
    (report / "dashboard.html").write_text(html, encoding="utf-8")
    (report.parent / "market-rotation-dashboard.html").write_text(html, encoding="utf-8")
    marker = json.dumps({"status": "COMPLETE", "run_id": run_id, "as_of": day})
    for folder in (snapshot, report):
        (folder / "complete.json").write_text(marker, encoding="utf-8")
    source = {
        "run_id": run_id,
        "last_completed_session": day,
        "last_session": day,
        "completed_session_lag": 0,
    }
    (snapshot / "source.json").write_text(json.dumps(source), encoding="utf-8")
    (snapshot / "analysis.json").write_text(json.dumps({"as_of_date": day}), encoding="utf-8")
    market = "date,symbol\n" + "".join(f"{day},{symbol}\n" for symbol in ALL_SYMBOLS)
    (snapshot / "market.csv").write_text(market, encoding="utf-8")
    return snapshot, report


def test_current_accepts_complete_run_only_for_its_session(
    published_run: tuple[Path, Path],
) -> None:
    assert schedule._current(DUE.date())
    assert not schedule._current(date(2026, 11, 27))


def test_current_rejects_mismatched_completion_markers(published_run: tuple[Path, Path]) -> None:
    _, report = published_run
    (report / "complete.json").write_text('{"status": "INCOMPLETE"}', encoding="utf-8")
    assert not schedule._current(DUE.date())


def test_current_requires_each_symbol_on_target_date(published_run: tuple[Path, Path]) -> None:
    snapshot, _ = published_run
    market = snapshot / "market.csv"
    # Historical coverage of the missing instrument cannot fill today's gap.
    rows = market.read_text(encoding="utf-8").splitlines()
    rows[-1] = f"2026-11-24,{ALL_SYMBOLS[-1]}"
    market.write_text("\n".join(rows) + "\n", encoding="utf-8")
    assert not schedule._current(DUE.date())


def test_current_rejects_stale_source_despite_current_dashboard(
    published_run: tuple[Path, Path],
) -> None:
    snapshot, _ = published_run
    path = snapshot / "source.json"
    source = json.loads(path.read_text(encoding="utf-8"))
    source.update(last_session="2026-11-24", completed_session_lag=1)
    path.write_text(json.dumps(source), encoding="utf-8")
    assert not schedule._current(DUE.date())
