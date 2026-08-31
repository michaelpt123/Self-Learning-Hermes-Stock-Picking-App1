"""Focused tests for versioned XNYS calendar behavior."""

from __future__ import annotations

import importlib.util
from datetime import UTC, date, datetime
from importlib.metadata import PackageNotFoundError
from typing import cast

import pandas as pd  # type: ignore[import-untyped]
import pytest

import mrie.sources.calendar as calendar_module
from mrie.sources.calendar import (
    XNYS_CALENDAR_NAME,
    XNYS_CALENDAR_PACKAGE_VERSION,
    XNYS_CALENDAR_VERSION_ID,
    CalendarDependencyError,
    TradingCalendarError,
    XNYSSession,
    validate_complete_xnys_history,
    xnys_sessions,
)


class FakeXNYSCalendar:
    name = XNYS_CALENDAR_NAME

    def __init__(self) -> None:
        self._bounds = {
            date(2026, 11, 25): (
                pd.Timestamp("2026-11-25T14:30:00Z"),
                pd.Timestamp("2026-11-25T21:00:00Z"),
            ),
            date(2026, 11, 27): (
                pd.Timestamp("2026-11-27T14:30:00Z"),
                pd.Timestamp("2026-11-27T18:00:00Z"),
            ),
        }

    def sessions_in_range(self, start: pd.Timestamp, end: pd.Timestamp) -> pd.DatetimeIndex:
        labels = [
            pd.Timestamp(session_date)
            for session_date in self._bounds
            if start.date() <= session_date <= end.date()
        ]
        return pd.DatetimeIndex(labels)

    def session_open(self, session: pd.Timestamp) -> pd.Timestamp:
        return self._bounds[session.date()][0]

    def session_close(self, session: pd.Timestamp) -> pd.Timestamp:
        return self._bounds[session.date()][1]


class RaisingSessionsCalendar(FakeXNYSCalendar):
    def sessions_in_range(self, start: pd.Timestamp, end: pd.Timestamp) -> pd.DatetimeIndex:
        raise RuntimeError("synthetic calendar failure")


class WrongLabelTypeCalendar(FakeXNYSCalendar):
    def sessions_in_range(self, start: pd.Timestamp, end: pd.Timestamp) -> pd.DatetimeIndex:
        return cast(pd.DatetimeIndex, [pd.Timestamp("2026-11-25")])


class UnorderedCalendar(FakeXNYSCalendar):
    def sessions_in_range(self, start: pd.Timestamp, end: pd.Timestamp) -> pd.DatetimeIndex:
        return pd.DatetimeIndex(["2026-11-27", "2026-11-25"])


class InvalidOpenCalendar(FakeXNYSCalendar):
    def session_open(self, session: pd.Timestamp) -> pd.Timestamp:
        return cast(pd.Timestamp, object())


class NaiveOpenCalendar(FakeXNYSCalendar):
    def session_open(self, session: pd.Timestamp) -> pd.Timestamp:
        return pd.Timestamp("2026-11-25T14:30:00")


class RaisingBoundsCalendar(FakeXNYSCalendar):
    def session_open(self, session: pd.Timestamp) -> pd.Timestamp:
        raise RuntimeError("synthetic bound failure")


def test_xnys_sessions_preserve_holiday_gap_and_early_close() -> None:
    sessions = xnys_sessions(
        date(2026, 11, 25),
        date(2026, 11, 27),
        _calendar=FakeXNYSCalendar(),
    )

    assert tuple(session.session_date for session in sessions) == (
        date(2026, 11, 25),
        date(2026, 11, 27),
    )
    assert sessions[0].is_early_close is False
    assert sessions[0].close_time == datetime(2026, 11, 25, 21, tzinfo=UTC)
    assert sessions[1].is_early_close is True
    assert sessions[1].close_time == datetime(2026, 11, 27, 18, tzinfo=UTC)
    assert all(session.calendar_version_id == XNYS_CALENDAR_VERSION_ID for session in sessions)


def test_complete_xnys_history_requires_exact_order_and_count() -> None:
    calendar = FakeXNYSCalendar()
    observed = (date(2026, 11, 25), date(2026, 11, 27))
    sessions = validate_complete_xnys_history(
        observed,
        start=date(2026, 11, 25),
        end=date(2026, 11, 27),
        minimum_sessions=2,
        _calendar=calendar,
    )
    assert tuple(session.session_date for session in sessions) == observed

    with pytest.raises(TradingCalendarError, match="too few"):
        validate_complete_xnys_history(
            observed,
            start=date(2026, 11, 25),
            end=date(2026, 11, 27),
            minimum_sessions=3,
            _calendar=calendar,
        )
    with pytest.raises(TradingCalendarError, match="missing=1, extra=0"):
        validate_complete_xnys_history(
            observed[:1],
            start=date(2026, 11, 25),
            end=date(2026, 11, 27),
            minimum_sessions=2,
            _calendar=calendar,
        )
    with pytest.raises(TradingCalendarError, match="missing=0, extra=0"):
        validate_complete_xnys_history(
            tuple(reversed(observed)),
            start=date(2026, 11, 25),
            end=date(2026, 11, 27),
            minimum_sessions=2,
            _calendar=calendar,
        )


def test_calendar_boundaries_reject_ambiguous_or_invalid_values() -> None:
    calendar = FakeXNYSCalendar()
    with pytest.raises(TradingCalendarError, match="start must be an exact date"):
        xnys_sessions(
            datetime(2026, 11, 25, tzinfo=UTC),
            date(2026, 11, 27),
            _calendar=calendar,
        )
    with pytest.raises(TradingCalendarError, match="must not follow"):
        xnys_sessions(date(2026, 11, 28), date(2026, 11, 27), _calendar=calendar)
    with pytest.raises(TradingCalendarError, match="positive exact integer"):
        validate_complete_xnys_history(
            (),
            start=date(2026, 11, 25),
            end=date(2026, 11, 27),
            minimum_sessions=True,
            _calendar=calendar,
        )
    with pytest.raises(TradingCalendarError, match="exact tuple"):
        validate_complete_xnys_history(
            [date(2026, 11, 25)],
            start=date(2026, 11, 25),
            end=date(2026, 11, 27),
            minimum_sessions=1,
            _calendar=calendar,
        )


def test_xnys_session_model_rejects_non_utc_or_wrong_local_date() -> None:
    with pytest.raises(TradingCalendarError, match="normalized to UTC"):
        XNYSSession(
            session_date=date(2026, 11, 25),
            open_time=datetime.fromisoformat("2026-11-25T09:30:00-05:00"),
            close_time=datetime.fromisoformat("2026-11-25T16:00:00-05:00"),
            is_early_close=False,
        )
    with pytest.raises(TradingCalendarError, match="local session date"):
        XNYSSession(
            session_date=date(2026, 11, 24),
            open_time=datetime(2026, 11, 25, 14, 30, tzinfo=UTC),
            close_time=datetime(2026, 11, 25, 21, tzinfo=UTC),
            is_early_close=False,
        )


def test_xnys_session_model_rejects_exact_type_and_order_drift() -> None:
    valid_open = datetime(2026, 11, 25, 14, 30, tzinfo=UTC)
    valid_close = datetime(2026, 11, 25, 21, tzinfo=UTC)

    with pytest.raises(TradingCalendarError, match="session date must be an exact date"):
        XNYSSession(
            session_date=cast(date, valid_open),
            open_time=valid_open,
            close_time=valid_close,
            is_early_close=False,
        )
    with pytest.raises(TradingCalendarError, match="timestamps must be exact datetimes"):
        XNYSSession(
            session_date=date(2026, 11, 25),
            open_time=cast(datetime, date(2026, 11, 25)),
            close_time=valid_close,
            is_early_close=False,
        )
    with pytest.raises(TradingCalendarError, match="timezone-aware"):
        XNYSSession(
            session_date=date(2026, 11, 25),
            open_time=datetime(2026, 11, 25, 14, 30),
            close_time=valid_close,
            is_early_close=False,
        )
    with pytest.raises(TradingCalendarError, match="open must precede"):
        XNYSSession(
            session_date=date(2026, 11, 25),
            open_time=valid_close,
            close_time=valid_close,
            is_early_close=False,
        )
    with pytest.raises(TradingCalendarError, match="early-close state"):
        XNYSSession(
            session_date=date(2026, 11, 25),
            open_time=valid_open,
            close_time=valid_close,
            is_early_close=cast(bool, 0),
        )
    with pytest.raises(TradingCalendarError, match="version identity"):
        XNYSSession(
            session_date=date(2026, 11, 25),
            open_time=valid_open,
            close_time=valid_close,
            is_early_close=False,
            calendar_version_id="mrie.calendar.untrusted.v0",
        )


def test_xnys_sessions_rejects_calendar_and_schedule_drift() -> None:
    wrong_name = FakeXNYSCalendar()
    wrong_name.name = "XLON"
    with pytest.raises(TradingCalendarError, match="supplied exchange calendar is not XNYS"):
        xnys_sessions(date(2026, 11, 25), date(2026, 11, 27), _calendar=wrong_name)

    with pytest.raises(TradingCalendarError, match="sessions could not be resolved"):
        xnys_sessions(
            date(2026, 11, 25),
            date(2026, 11, 27),
            _calendar=RaisingSessionsCalendar(),
        )
    with pytest.raises(TradingCalendarError, match="labels have an unexpected type"):
        xnys_sessions(
            date(2026, 11, 25),
            date(2026, 11, 27),
            _calendar=WrongLabelTypeCalendar(),
        )
    with pytest.raises(TradingCalendarError, match="not strictly ordered and unique"):
        xnys_sessions(
            date(2026, 11, 25),
            date(2026, 11, 27),
            _calendar=UnorderedCalendar(),
        )


def test_xnys_sessions_rejects_invalid_or_unresolvable_bounds() -> None:
    with pytest.raises(TradingCalendarError, match="open is not a valid timestamp"):
        xnys_sessions(
            date(2026, 11, 25),
            date(2026, 11, 25),
            _calendar=InvalidOpenCalendar(),
        )
    with pytest.raises(TradingCalendarError, match="open must be timezone-aware"):
        xnys_sessions(
            date(2026, 11, 25),
            date(2026, 11, 25),
            _calendar=NaiveOpenCalendar(),
        )
    with pytest.raises(TradingCalendarError, match="bounds could not be resolved"):
        xnys_sessions(
            date(2026, 11, 25),
            date(2026, 11, 25),
            _calendar=RaisingBoundsCalendar(),
        )


def test_complete_history_rejects_item_type_and_nonpositive_minimum() -> None:
    with pytest.raises(TradingCalendarError, match="Every observed session date"):
        validate_complete_xnys_history(
            (cast(date, datetime(2026, 11, 25, tzinfo=UTC)),),
            start=date(2026, 11, 25),
            end=date(2026, 11, 25),
            minimum_sessions=1,
            _calendar=FakeXNYSCalendar(),
        )
    with pytest.raises(TradingCalendarError, match="positive exact integer"):
        validate_complete_xnys_history(
            (),
            start=date(2026, 11, 25),
            end=date(2026, 11, 25),
            minimum_sessions=0,
            _calendar=FakeXNYSCalendar(),
        )


def test_calendar_dependency_loader_fails_closed(monkeypatch: pytest.MonkeyPatch) -> None:
    def missing_version(_distribution: str) -> str:
        raise PackageNotFoundError("synthetic missing dependency")

    monkeypatch.setattr(calendar_module, "version", missing_version)
    with pytest.raises(CalendarDependencyError, match="not installed"):
        xnys_sessions(date(2026, 11, 25), date(2026, 11, 25))

    monkeypatch.setattr(calendar_module, "version", lambda _distribution: "0.0.0")
    with pytest.raises(CalendarDependencyError, match="does not match"):
        xnys_sessions(date(2026, 11, 25), date(2026, 11, 25))


def test_calendar_dependency_loader_rejects_load_failure_and_identity(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import exchange_calendars  # type: ignore[import-untyped]

    monkeypatch.setattr(
        calendar_module,
        "version",
        lambda _distribution: XNYS_CALENDAR_PACKAGE_VERSION,
    )

    def raise_load(_name: str) -> object:
        raise RuntimeError("synthetic load failure")

    monkeypatch.setattr(exchange_calendars, "get_calendar", raise_load)
    with pytest.raises(CalendarDependencyError, match="could not be loaded"):
        xnys_sessions(date(2026, 11, 25), date(2026, 11, 25))

    wrong_calendar = FakeXNYSCalendar()
    wrong_calendar.name = "XLON"
    monkeypatch.setattr(exchange_calendars, "get_calendar", lambda _name: wrong_calendar)
    with pytest.raises(CalendarDependencyError, match="not XNYS"):
        xnys_sessions(date(2026, 11, 25), date(2026, 11, 25))


@pytest.mark.skipif(
    importlib.util.find_spec("exchange_calendars") is None,
    reason="exact exchange-calendars dependency is not installed yet",
)
def test_installed_xnys_calendar_has_known_holiday_and_early_close() -> None:
    sessions = xnys_sessions(date(2025, 11, 27), date(2025, 11, 28))
    assert len(sessions) == 1
    assert sessions[0].session_date == date(2025, 11, 28)
    assert sessions[0].close_time == datetime(2025, 11, 28, 18, tzinfo=UTC)
    assert sessions[0].is_early_close is True


def test_missing_exact_calendar_dependency_fails_typed() -> None:
    if importlib.util.find_spec("exchange_calendars") is not None:
        pytest.skip("exact exchange-calendars dependency is installed")
    with pytest.raises(CalendarDependencyError, match="not installed"):
        xnys_sessions(date(2026, 1, 1), date(2026, 1, 2))
