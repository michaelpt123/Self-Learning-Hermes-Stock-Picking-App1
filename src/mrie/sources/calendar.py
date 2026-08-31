"""Versioned XNYS trading sessions and official-close timestamps."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, date, datetime, time
from importlib.metadata import PackageNotFoundError, version
from typing import Final, Protocol, cast
from zoneinfo import ZoneInfo

import pandas as pd  # type: ignore[import-untyped]

XNYS_CALENDAR_NAME: Final = "XNYS"
XNYS_CALENDAR_PACKAGE: Final = "exchange-calendars"
XNYS_CALENDAR_PACKAGE_VERSION: Final = "4.13.2"
XNYS_CALENDAR_VERSION_ID: Final = "mrie.calendar.xnys.exchange_calendars.4.13.2.v1"
XNYS_TIMEZONE: Final = ZoneInfo("America/New_York")
_REGULAR_CLOSE: Final = time(16, 0)


class TradingCalendarError(ValueError):
    """Raised when calendar input or output violates the governed XNYS contract."""


class CalendarDependencyError(RuntimeError):
    """Raised when the exact governed exchange-calendars build is unavailable."""


class _XNYSCalendar(Protocol):
    name: str

    def sessions_in_range(
        self,
        start: pd.Timestamp,
        end: pd.Timestamp,
    ) -> pd.DatetimeIndex: ...

    def session_open(self, session: pd.Timestamp) -> pd.Timestamp: ...

    def session_close(self, session: pd.Timestamp) -> pd.Timestamp: ...


@dataclass(frozen=True, slots=True)
class XNYSSession:
    """One official regular-session identity from the versioned XNYS calendar."""

    session_date: date
    open_time: datetime
    close_time: datetime
    is_early_close: bool
    calendar_version_id: str = XNYS_CALENDAR_VERSION_ID

    def __post_init__(self) -> None:
        if type(self.session_date) is not date:
            raise TradingCalendarError("XNYS session date must be an exact date.")
        for timestamp in (self.open_time, self.close_time):
            if type(timestamp) is not datetime:
                raise TradingCalendarError("XNYS session timestamps must be exact datetimes.")
            if timestamp.tzinfo is None or timestamp.utcoffset() is None:
                raise TradingCalendarError("XNYS session timestamps must be timezone-aware.")
            if timestamp.utcoffset() != UTC.utcoffset(timestamp):
                raise TradingCalendarError("XNYS session timestamps must be normalized to UTC.")
        if self.open_time >= self.close_time:
            raise TradingCalendarError("XNYS session open must precede its close.")
        if self.close_time.astimezone(XNYS_TIMEZONE).date() != self.session_date:
            raise TradingCalendarError("XNYS session close does not match its local session date.")
        if type(self.is_early_close) is not bool:
            raise TradingCalendarError("XNYS early-close state must be an exact boolean.")
        if self.calendar_version_id != XNYS_CALENDAR_VERSION_ID:
            raise TradingCalendarError("XNYS calendar version identity is invalid.")


def _load_xnys_calendar() -> _XNYSCalendar:
    try:
        installed = version(XNYS_CALENDAR_PACKAGE)
    except PackageNotFoundError:
        raise CalendarDependencyError(
            "The exact governed exchange-calendars dependency is not installed."
        ) from None
    if installed != XNYS_CALENDAR_PACKAGE_VERSION:
        raise CalendarDependencyError(
            "The installed exchange-calendars version does not match the governed version."
        )

    try:
        from exchange_calendars import get_calendar  # type: ignore[import-untyped]

        loaded = get_calendar(XNYS_CALENDAR_NAME)
    except Exception:
        raise CalendarDependencyError("The governed XNYS calendar could not be loaded.") from None
    if getattr(loaded, "name", None) != XNYS_CALENDAR_NAME:
        raise CalendarDependencyError("The loaded exchange calendar is not XNYS.")
    return cast(_XNYSCalendar, loaded)


def _require_date(value: object, *, field: str) -> date:
    if type(value) is not date:
        raise TradingCalendarError(f"{field} must be an exact date.")
    return value


def _as_utc_datetime(value: object, *, field: str) -> datetime:
    try:
        timestamp = pd.Timestamp(value)
    except (TypeError, ValueError):
        raise TradingCalendarError(f"XNYS {field} is not a valid timestamp.") from None
    if timestamp is pd.NaT or timestamp.tzinfo is None:
        raise TradingCalendarError(f"XNYS {field} must be timezone-aware.")
    converted = timestamp.tz_convert("UTC").to_pydatetime()
    if type(converted) is not datetime:
        raise TradingCalendarError(f"XNYS {field} did not produce an exact datetime.")
    return converted


def xnys_sessions(
    start: date,
    end: date,
    *,
    _calendar: _XNYSCalendar | None = None,
) -> tuple[XNYSSession, ...]:
    """Return inclusive XNYS sessions with exact official open and close instants."""
    validated_start = _require_date(start, field="start")
    validated_end = _require_date(end, field="end")
    if validated_start > validated_end:
        raise TradingCalendarError("XNYS calendar start must not follow its end.")
    calendar = _calendar if _calendar is not None else _load_xnys_calendar()
    if getattr(calendar, "name", None) != XNYS_CALENDAR_NAME:
        raise TradingCalendarError("The supplied exchange calendar is not XNYS.")
    try:
        labels = calendar.sessions_in_range(
            pd.Timestamp(validated_start),
            pd.Timestamp(validated_end),
        )
    except Exception:
        raise TradingCalendarError("XNYS sessions could not be resolved.") from None
    if type(labels) is not pd.DatetimeIndex:
        raise TradingCalendarError("XNYS session labels have an unexpected type.")

    resolved: list[XNYSSession] = []
    previous: date | None = None
    for raw_label in labels:
        label = pd.Timestamp(raw_label)
        session_date = label.date()
        if previous is not None and session_date <= previous:
            raise TradingCalendarError("XNYS session labels are not strictly ordered and unique.")
        try:
            open_time = _as_utc_datetime(calendar.session_open(label), field="open")
            close_time = _as_utc_datetime(calendar.session_close(label), field="close")
        except TradingCalendarError:
            raise
        except Exception:
            raise TradingCalendarError("XNYS session bounds could not be resolved.") from None
        local_close = close_time.astimezone(XNYS_TIMEZONE)
        resolved.append(
            XNYSSession(
                session_date=session_date,
                open_time=open_time,
                close_time=close_time,
                is_early_close=local_close.time() < _REGULAR_CLOSE,
            )
        )
        previous = session_date
    return tuple(resolved)


def validate_complete_xnys_history(
    observed_session_dates: object,
    *,
    start: date,
    end: date,
    minimum_sessions: int = 400,
    _calendar: _XNYSCalendar | None = None,
) -> tuple[XNYSSession, ...]:
    """Require exact, ordered coverage of every XNYS session in a declared window."""
    if type(observed_session_dates) is not tuple:
        raise TradingCalendarError("Observed session dates must be an exact tuple.")
    if any(type(item) is not date for item in observed_session_dates):
        raise TradingCalendarError("Every observed session date must be an exact date.")
    if type(minimum_sessions) is not int or minimum_sessions < 1:
        raise TradingCalendarError("Minimum session count must be a positive exact integer.")

    expected_sessions = xnys_sessions(start, end, _calendar=_calendar)
    expected_dates = tuple(session.session_date for session in expected_sessions)
    if len(expected_dates) < minimum_sessions:
        raise TradingCalendarError("The declared XNYS window contains too few valid sessions.")
    if observed_session_dates != expected_dates:
        observed = set(observed_session_dates)
        expected = set(expected_dates)
        missing = len(expected - observed)
        extra = len(observed - expected)
        raise TradingCalendarError(
            "Observed XNYS sessions do not match the declared window "
            f"(missing={missing}, extra={extra})."
        )
    return expected_sessions
